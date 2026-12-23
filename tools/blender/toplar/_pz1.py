# Panzer I Ausf. A gövdesi ve yürüyüş takımı, 2 cm Flak 38 taşıyan sürümüyle (2026-12-23): Flakpanzer I (flakpz1) bu modülü
# alır:
#     import os, sys
#     sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
#     import _pz1 as H
# Eksenler aracın: x yan (+x aracın solu), y yukarı, z ileri; yer y=0 paletin tırnak uçları; köken topun dönüş ekseni.
# s: ön çamurluk ucundan geriye uzaklık; z = S_AX − s. Ölçüler Pz.Kpfw. I Ausf. A'nın dört görünüşlü çiziminden (r_25,
# 253 px/m), Munster'deki Ausf. A fotoğraflarından (r_14 … r_19) ve Flakpanzer I dönem fotoğraflarından (r_01 … r_08);
# ayrıntı S/arac/cikti/flakpz1/plan.md, kaynaklar S/arac/ref/flakpz1/kaynak.txt.
#   - Alt gövde (tekne) x ±0.625, karın y 0.30; burun: dik alt levha, az eğik burun kapağı, 17,6° eğik ön üst levha.
#   - Dönüşüm: tank kulesi ve üst gövdesi yok; ön levha (sürücü gözetleme deliğiyle) 0.26 m öne alınmış [TAFV: 20 cm], üstüne
#     18 cm'lik levha kaynaklı [TE], açılı köşe levhaları ve aradaki üçgen levhalar; düz savaş tabanı, ortada kare top tablası
#     (tank kulesinin yerinde [TE]); iki yanda yere indirilmiş katlanır yan levhalar (r_05: ateş mevziinde platform).
#   - Palet: 280 mm bakla, centre guide horn; 89 bakla [COE-PZ]; adım çizimin döngüsüne göre (≈ 91 mm; 94 mm'lik belgelenen
#     değer çizimin teker yerleriyle tutmuyor: plan.md). Düzey 0 sürekli kuşak, 1 dış kabartma ve kılavuz dişi, 2 pim uçları.
#   - 4 çift tel kollu (6 kol) lastik bandajlı yürüyüş tekeri (530 mm); 1. teker helezon yay ve amortisörlü salıncak kolda,
#     2.–4. teker ve avara dış kirişte, iki çeyrek eliptik yaprak yayla; 3 çift dönüş makarası; önde 18 dişli tahrik dişlisi,
#     arkada yere değen 6 kollu avara ve gerdirici vidası.
#   - Çamurluklar (baklava sac), önde aşağı kıvrılan kapak, arkada eğik çamurluk kanadı, payandalar; arka çamurluklarda iki
#     susturucu delikli korumalarıyla.
# Kod yardımcıları ve palet kuşağı _pz4.py'den (Panzer IV modülü; 2026-12-22, başka modelcinin) kopyalandı ve ölçüleri bu
# palete uyarlandı; o dosyaya dokunulmadı.
import math
import numpy as np
import bmesh
from mathutils import Vector, Matrix
from mathutils.geometry import tessellate_polygon
from toplar_kit import *

UP, DOWN, FWD, BACK, LEFT, RIGHT = (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1), (1, 0, 0), (-1, 0, 0)

# ---------------------------------------------------------------- renkler (sRGB) ve işaret renkleri (paint kancası tanır)
DGRAU = 0x4A4F51       # RAL 7021 Dunkelgrau (31.7.1940 H.M. 1940 Nr. 864; oyunun Alman topları: structures.ts GUN_PAINT 'ger')
TRACK_C = 0x4A3D30     # işaret: palet baklası (boyasız manganlı çelik, paslı)
TRACKW_C = 0x5D5043    # işaret: paletin sürtünen yüzleri
WIN_C = 0x17130F       # bakla penceresi (koyu)
MUF_C = 0x5B4030       # işaret: susturucu ve egzoz borusu (ısıdan yanmış boya, pas)
WOOD2_C = 0x7A6446     # alet sapı
LENS_C = 0xC9CBC4      # far camı
RED_C = 0x8E1C14       # stop camı
TYRE_C = 0x1E1F1F      # lastik bandaj
CABLE_C = 0x3E3A33     # çelik halat (yağlı, paslı)
FLOOR_C = None         # savaş tabanı ve top tablası: aracın boyası (baklava sac deseniyle ayrılır)

# ---------------------------------------------------------------- ölçüler (plan.md)
S_AX = 2.45            # dönüş ekseni çamurluk ucundan 2,45 m geride (tank kulesinin ekseni 2,41 m: [TE] "kulenin yerinde")


def Zs(s):
    return S_AX - s


TRACK_X = 0.825        # palet ortası (paletler arası 1,65 m)
TRACK_W = 0.28
PIN_L = 0.29
T_IN, T_OUT = 0.009, 0.009     # pim çizgisinden levha yüzlerine
GROUSER = 0.008
HORN = (0.050, 0.030, 0.056)   # kılavuz dişi: yükseklik, en, taban boyu
N_LINKS = 89
WHEEL_R, WHEEL_Y = 0.265, 0.291
WHEEL_HW = 0.036               # bir bandajın yarı eni
WHEEL_DX = 0.059               # bandaj ortasının palet ortasından uzaklığı (aradan kılavuz dişi geçer)
WHEELS_Z = tuple(sorted(Zs(s) for s in (1.01, 1.56, 2.20, 2.76)))
SPROCKET = (Zs(0.44), 0.50)
SPROCKET_TEETH = 18
IDLER = (Zs(3.47), 0.326)      # avara yere değer (Ausf. A)
IDLER_R = 0.30
ROLLER_Y, ROLLER_R = 0.70, 0.095
ROLLERS_Z = tuple(Zs(s) for s in (1.27, 1.90, 2.51))
SAGS = (0.020, 0.026, 0.026, 0.030)   # üst kolun sarkması: dişliden makaraya, makaralar arası, son makaradan avaraya

HULL_X = 0.625
BELLY = 0.30
FENDER_Y = 0.93
FENDER_X = 1.03
FENDER_T = 0.004
FLOOR_Y = 0.96
FLOOR_X = 0.935
FP_X = 0.62                    # ön levhanın yarı eni
FP_Z = Zs(1.22)                # ön levhanın alt kenarı (dış yüz)
FP_Y = (1.00, 1.26, 1.44)      # alt kenar, eski üst kenar, eklenen levhanın üstü
FP_T = math.tan(math.radians(22.0))
FP_TH = 0.013                  # 13 mm
CORNER_DX, CORNER_DZ = FLOOR_X - FP_X, 0.34
CORNER_Y = 1.30
Z_BULK = Zs(2.83)              # motor bölmesinin ön duvarı
Z_REAR = Zs(3.95)              # arka levha
DECK_Y = (1.02, 0.98)          # motor güvertesi (önde, arkada)
GL_S0, GL_Y0 = 0.46, 0.76      # ön üst levhanın alt kenarı (burun kapağıyla birleşir)
GL_T = math.tan(math.radians(17.6))
PLAT = 0.65                    # top tablasının yarı eni (1,30 m kare)
PLAT_Y = 1.05
SIDE_L = (Zs(1.62), Zs(2.80))  # katlanır yan levhaların ön ve arka kenarı
SIDE_W = 0.50
MUF_X, MUF_Y, MUF_R = 0.865, 1.04, 0.085
MUF_Z = (Zs(3.23), Zs(3.82))


def zfp(y, inner=False):
    """Ön levhanın dış (inner: iç) yüzünün z'si, y yüksekliğinde."""
    z = FP_Z - (y - FP_Y[0]) * FP_T
    return z - (FP_TH / math.cos(math.radians(22.0)) if inner else 0.0)


def glacis_y(z):
    """Ön üst levhanın yüksekliği (z'de)."""
    s = S_AX - z
    return GL_Y0 + (s - GL_S0) * GL_T


def nut(g, c, normal, s, h=None, col=None, cls=PAINT, washer=False, lvl=2):
    """Altıgen somun ya da cıvata başı (aracın boyasında): c yüzeyde, normal dışa, s anahtar ağzı. Basık kesik piramit
    (üstü yarı boyda, alt yüzü yok): dik altıgen prizma UV'de 7 ada oluyordu, bu tek ada (_sovpalet dersi)."""
    h = h or s * 0.40
    with g.lvl(lvl), g.at(Tr(*c) @ frame(normal)):
        b = 0.0
        if washer:
            cyl(Drop(g, (0, 0, -1)), (0, 0, h * 0.12), s * 0.82, h * 0.24, 'z', col, cls, n=10, r2=s * 0.74)
            b = h * 0.24
        cyl(Drop(g, (0, 0, -1)), (0, 0, b + h / 2), s / math.sqrt(3), h, 'z', col, cls, n=6, r2=0.5 * s / math.sqrt(3))


def nut_line(g, p0, p1, n, normal, s, col=None, cls=PAINT, lvl=2, washer=False):
    p0, p1 = Vector(p0), Vector(p1)
    for k in range(n):
        nut(g, tuple(p0.lerp(p1, k / max(1, n - 1))), normal, s, col=col, cls=cls, lvl=lvl, washer=washer)


def nut_ring(g, c, axis, R, n, s, col=None, cls=PAINT, a0=0.0, lvl=2):
    M = Tr(*c) @ frame(axis)
    nn = M.to_3x3() @ Vector((0, 0, 1))
    for k in range(n):
        a = a0 + 2 * math.pi * k / n
        nut(g, tuple(M @ Vector((R * math.cos(a), R * math.sin(a), 0))), tuple(nn), s, col=col, cls=cls, lvl=lvl)


def rv(g, c, normal, r, col=None, cls=PAINT, lvl=2):
    """Yassı başlı perçin ya da kaynaklı tapa."""
    with g.lvl(lvl), g.at(Tr(*c) @ frame(normal)):
        lathe(g, (0, 0, 0), 'z', [(r, 0.0), (r * 0.8, r * 0.38), (0.0, r * 0.6)], col, cls, n=6)


def weld(g, pts, r=0.0065, col=None, lvl=1):
    """Kaynak dikişi: levha birleşiminde yarı gömük tırtıklı boncuk (P_WELD)."""
    tube(g, pts, r, col, PAINT, n=5, caps=False, lvl=lvl, pat=P_WELD)


def wpt(g, p):
    return tuple(g.world(p))


class Drop:
    """Kitin biçimini verilen yönlere bakan yüzleri atılmış olarak ekler (başka bir yüzeye oturan gizli taban).
    th: normal ile yön arasındaki kosinüs eşiği."""

    def __init__(self, g, *dirs, th=0.999):
        self._g, self._dirs, self._th = g, [Vector(d).normalized() for d in dirs], th

    def __getattr__(self, name):
        return getattr(self._g, name)

    def put(self, bm, *a, **k):
        bm.normal_update()
        dead = [f for f in bm.faces if any(f.normal.dot(d) > self._th for d in self._dirs)]
        if dead:
            bmesh.ops.delete(bm, geom=dead, context='FACES')
        self._g.put(bm, *a, **k)


class Split:
    """Kitin biçimini keskin kenarlarından kopuk adalar olarak ekler: ince kapalı levhada (yan çerçeve, beşik yanağı) orta ve
    uzak görünüşün seyreltmesi iki yüzü birleştirip birini atmasın (aa57 / aa20 dersi)."""

    def __init__(self, g, deg=60.0):
        self._g, self._c = g, math.cos(math.radians(deg))

    def __getattr__(self, name):
        return getattr(self._g, name)

    def put(self, bm, *a, **k):
        bm.normal_update()
        cut = [e for e in bm.edges if len(e.link_faces) == 2 and e.link_faces[0].normal.dot(e.link_faces[1].normal) < self._c]
        if cut:
            bmesh.ops.split_edges(bm, edges=cut)
        self._g.put(bm, *a, **k)


class Weld:
    """Bir bloğun put çağrılarını (renk, sınıf, desen ve düzey başına) tek bmesh'te toplar, çakışan köşeleri kaynatır (done()):
    ayrı dörtgen adalar uzak görünüşün seyreltmesinde üçgen kırıklarına dönüyordu (Wirbelwind tareti, 2026-12-23)."""

    def __init__(self, g, dist=2e-5):
        self._g, self._dist, self._grp = g, dist, {}

    def __getattr__(self, name):
        return getattr(self._g, name)

    def put(self, bm, col=None, cls=PAINT, pat=None, wc=None, lvl=None):
        g = self._g
        M = g.Ms[-1]
        bmesh.ops.transform(bm, matrix=M, verts=bm.verts)
        if M.determinant() < 0:
            bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
        key = (col, cls, g._pat if pat is None else pat, wc, g._lvl if lvl is None else max(g._lvl, lvl))
        dst = self._grp.setdefault(key, bmesh.new())
        vm = {v: dst.verts.new(v.co) for v in bm.verts}
        for f in bm.faces:
            try:
                dst.faces.new([vm[v] for v in f.verts])
            except ValueError:
                pass
        bm.free()

    def done(self):
        g = self._g
        g.Ms.append(Matrix.Identity(4))
        try:
            for (col, cls, pat, wc, lv), bm in self._grp.items():
                bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=self._dist)
                g.put(bm, col, cls, pat, wc=wc, lvl=lv)
        finally:
            g.Ms.pop()
        self._grp = {}


def _orient(bm, want):
    bm.normal_update()
    for f in bm.faces:
        d = want(f.calc_center_median(), f.normal)
        if d is not None and f.normal.dot(Vector(d)) < 0:
            f.normal_flip()


def face(g, pts, out, col=None, cls=PAINT, pat=None, lvl=None):
    """Tek yüzlü dışbükey çokgen, out yönüne bakar."""
    bm = bmesh.new()
    f = bm.faces.new([bm.verts.new(tuple(p)) for p in pts])
    f.normal_update()
    if f.normal.dot(Vector(out)) < 0:
        f.normal_flip()
    g.put(bm, col, cls, pat, lvl=lvl)


def flat(g, loops, M, flip=False, col=None, cls=PAINT, pat=None, lvl=None, z=0.0):
    """Tek yüzlü düz levha yüzü: loops[0] dış çokgen, ötekiler delik (yerel (u, v)); M yerel (u, v, z) → dünya; yüz yerel
    +z'ye (flip: −z) bakar."""
    bm = bmesh.new()
    flat_ = [[Vector((p[0], p[1], 0)) for p in lp] for lp in loops]
    tris = tessellate_polygon(flat_)
    allp = [p for lp in loops for p in lp]
    vs = [bm.verts.new(tuple(M @ Vector((p[0], p[1], z)))) for p in allp]
    nrm = (M.to_3x3() @ Vector((0, 0, -1 if flip else 1))).normalized()
    for t in tris:
        try:
            f = bm.faces.new((vs[t[0]], vs[t[1]], vs[t[2]]))
        except ValueError:
            continue
        f.normal_update()
        if f.normal.dot(nrm) < 0:
            f.normal_flip()
    loose = [v for v in bm.verts if not v.link_faces]
    if loose:
        bmesh.ops.delete(bm, geom=loose, context='VERTS')
    g.put(bm, col, cls, pat, lvl=lvl)


def sheet(g, loops, M, t, col=None, cls=PAINT, pat=None, lvl=None, under_col=None, under_pat=None, edges=True):
    """İnce sac (çamurluk, kapak): üst ve alt yüz ayrı adalar (kapalı ince levha seyreltmede çöker), isteğe bağlı kenar
    şeridi; M yerel +z üst yüz yönü."""
    flat(g, loops, M, False, col, cls, pat, lvl, z=t / 2)
    flat(g, loops, M, True, col if under_col is None else under_col, cls, under_pat, lvl, z=-t / 2)
    if edges:
        lp = loops[0]
        bm = bmesh.new()
        n = len(lp)
        A = [bm.verts.new(tuple(M @ Vector((p[0], p[1], -t / 2)))) for p in lp]
        B = [bm.verts.new(tuple(M @ Vector((p[0], p[1], t / 2)))) for p in lp]
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((A[i], A[j], B[j], B[i]))
        cen = sum((M @ Vector((p[0], p[1], 0)) for p in lp), Vector()) / n
        _orient(bm, lambda p, nn: p - cen)
        g.put(bm, col, cls, None, lvl=lvl)


def loft(g, A, B, col=None, cls=PAINT, caps=(True, True), pat=None, lvl=None, drop=(), th=0.999):
    """İki kesitten dışbükey gövde (aynı sayıda nokta, aynı sırada); drop: atılacak yüz yönleri."""
    bm = bmesh.new()
    va = [bm.verts.new(tuple(p)) for p in A]
    vb = [bm.verts.new(tuple(p)) for p in B]
    n = len(A)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((va[i], va[j], vb[j], vb[i]))
    if caps[0]:
        bm.faces.new(va[::-1])
    if caps[1]:
        bm.faces.new(vb)
    cen = (sum((Vector(p) for p in A), Vector()) + sum((Vector(p) for p in B), Vector())) / (2 * n)
    _orient(bm, lambda p, nn: p - cen)
    if drop:
        bm.normal_update()
        dead = [f for f in bm.faces if any(f.normal.dot(Vector(d).normalized()) > th for d in drop)]
        if dead:
            bmesh.ops.delete(bm, geom=dead, context='FACES')
    g.put(bm, col, cls, pat, lvl=lvl)


def lathe_o(g, c, axis, prof, out, col=None, cls=PAINT, n=24, lvl=None, pat=None, closed=False, a0=0.0, a1=None):
    """Kitin lathe'i, yüzleri belli yöne çevrilmiş. out: 'prof' (profil yönünün sağı: (r, t) düzleminde (dt, −dr); eksen
    boyunca büyüyen t ile dışa doğru giden profilde dış yüz), 'prof-' tersi, 'ax+' / 'ax-' (eksen yönüne), 'rad' / 'rad-'
    (eksenden dışa / içe), 'auto' (kapalı profil). a0..a1: yalnız bir yay (radyan)."""
    bm = bmesh.new()
    full = a1 is None
    a1_ = 2 * math.pi if full else a1
    rings = []
    for (r, t) in prof:
        if r < 1e-7:
            rings.append([bm.verts.new((0, 0, t))])
        else:
            cnt = n if full else n + 1
            rings.append([bm.verts.new((r * math.cos(a0 + (a1_ - a0) * k / n), r * math.sin(a0 + (a1_ - a0) * k / n), t)) for k in range(cnt)])
    pairs = [(i, i + 1) for i in range(len(prof) - 1)] + ([(len(prof) - 1, 0)] if closed else [])
    for i, j in pairs:
        A, B = rings[i], rings[j]
        if len(A) == 1 and len(B) == 1:
            continue
        nr_, nt_ = prof[j][1] - prof[i][1], -(prof[j][0] - prof[i][0])
        if out == 'prof-':
            nr_, nt_ = -nr_, -nt_
        m = len(A) if len(A) > 1 else len(B)
        steps = m if full else m - 1
        for k in range(steps):
            k2 = (k + 1) % m
            if len(A) == 1:
                f = bm.faces.new((A[0], B[k2], B[k]))
            elif len(B) == 1:
                f = bm.faces.new((A[k], A[k2], B[0]))
            else:
                f = bm.faces.new((A[k], A[k2], B[k2], B[k]))
            if out in ('prof', 'prof-'):
                f.normal_update()
                cc = f.calc_center_median()
                rad = Vector((cc.x, cc.y, 0))
                if rad.length > 1e-9:
                    rad.normalize()
                if f.normal.dot(rad * nr_ + Vector((0, 0, nt_))) < 0:
                    f.normal_flip()
    if out == 'ax+':
        _orient(bm, lambda p, nn: (0, 0, 1))
    elif out == 'ax-':
        _orient(bm, lambda p, nn: (0, 0, -1))
    elif out == 'rad':
        _orient(bm, lambda p, nn: (p.x, p.y, 0))
    elif out == 'rad-':
        _orient(bm, lambda p, nn: (-p.x, -p.y, 0))
    elif out == 'auto':
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    M = Tr(*c) @ (AXIS[axis] if isinstance(axis, str) else frame(axis))
    bmesh.ops.transform(bm, matrix=M, verts=bm.verts)
    g.put(bm, col, cls, pat, lvl=lvl)


def disc(g, c, axis, r, col=None, cls=PAINT, n=16, lvl=None, out=True):
    """Tek yüzlü daire (eksen yönüne bakar; out False: tersine)."""
    lathe_o(g, c, axis, [(r, 0.0), (0.0, 0.0)], 'ax+' if out else 'ax-', col, cls, n=n, lvl=lvl)


def lathe_s(g, c, axis, prof, out, col=None, cls=PAINT, n=24, sectors=4, lvl=None, pat=None, closed=False, a0=0.0):
    """lathe_o dilimlere bölünmüş: halka yüzler (lastik yanağı, dişli çemberi, bilezik) UV'de ortası boş tek ada olmasın
    (paketleyici deliği doldurmuyor); her dilim ayrı ada. Kapalı profilde out 'prof' (profil (r, t) düzleminde saat yönünün
    tersine): açık dilimde 'auto' güvenilmez."""
    m = max(1, int(round(n / sectors)))
    for s in range(sectors):
        a = a0 + 2 * math.pi * s / sectors
        lathe_o(g, c, axis, prof, out, col, cls, n=m, lvl=lvl, pat=pat, closed=closed, a0=a, a1=a + 2 * math.pi / sectors)


def _ray_poly(poly, d):
    """Kökten d yönündeki ışının kökü içeren dışbükey çokgenle kesiştiği uzaklık."""
    # mathutils tek duyarlıklı: köşeden geçen ışında s 1e-7 kadar taşıyordu; hesap Python sayılarıyla, pay 1e-6
    best = None
    n = len(poly)
    dx, dy = float(d[0]), float(d[1])
    for i in range(n):
        ax, ay = float(poly[i][0]), float(poly[i][1])
        ex, ey = float(poly[(i + 1) % n][0]) - ax, float(poly[(i + 1) % n][1]) - ay
        det = ex * dy - dx * ey
        if abs(det) < 1e-12:
            continue
        t = (ex * ay - ax * ey) / det
        s = (dx * ay - dy * ax) / det
        if -1e-6 <= s <= 1 + 1e-6 and t > 0 and (best is None or t < best):
            best = t
    return best


def ring_flat(g, outer, r_in, M, flip=False, col=None, cls=PAINT, pat=None, lvl=None, z=0.0, n=56, sectors=4, a0=0.0):
    """flat() gibi, ortası daire delikli düz yüz, ama açı dilimleriyle: her dilim ayrı UV adası (delikli tek ada
    paketlenirken deliği boş kalıyordu). outer: kökü içeren dışbükey çokgen (u, v); delik kökte, r_in yarıçaplı."""
    va = [math.atan2(p[1], p[0]) for p in outer]
    nrm = (M.to_3x3() @ Vector((0, 0, -1 if flip else 1))).normalized()
    for s in range(sectors):
        t0 = a0 + 2 * math.pi * s / sectors
        t1 = t0 + 2 * math.pi / sectors
        m = max(2, int(round(n / sectors)))
        angs = [t0 + (t1 - t0) * k / m for k in range(m + 1)]
        for a in va:
            v = t0 + ((a - t0) % (2 * math.pi))
            if t0 + 1e-6 < v < t1 - 1e-6:
                angs.append(v)
        angs.sort()
        bm = bmesh.new()
        inn, out = [], []
        for a in angs:
            d = Vector((math.cos(a), math.sin(a)))
            ro = _ray_poly(outer, d)
            inn.append(bm.verts.new(tuple(M @ Vector((r_in * d.x, r_in * d.y, z)))))
            out.append(bm.verts.new(tuple(M @ Vector((ro * d.x, ro * d.y, z)))))
        for k in range(len(angs) - 1):
            f = bm.faces.new((inn[k], out[k], out[k + 1], inn[k + 1]))
            f.normal_update()
            if f.normal.dot(nrm) < 0:
                f.normal_flip()
        g.put(bm, col, cls, pat, lvl=lvl)


def plane_M(o, u, v):
    """Yerel (a, b, c) → o + a·u + b·v + c·(u × v)."""
    o, u, v = Vector(o), Vector(u).normalized(), Vector(v).normalized()
    w = u.cross(v).normalized()
    M = Matrix.Identity(4)
    for r_ in range(3):
        M[r_][0], M[r_][1], M[r_][2], M[r_][3] = u[r_], v[r_], w[r_], o[r_]
    return M


# ================================================================ palet
def _tan(c1, r1, c2, r2):
    d = c2 - c1
    L = d.length
    dh = d / L
    s = max(-1.0, min(1.0, (r1 - r2) / L))
    cp = math.sqrt(1 - s * s)
    right = Vector((dh.y, -dh.x))
    nrm = right * cp + dh * s
    return c1 + nrm * r1, c2 + nrm * r2


def track_loop(nodes, step=0.005):
    """Pim çizgisi (z, y): nodes [((z, y), yarıçap, sarkma)] saat yönünün tersine (altta öne, üstte arkaya)."""
    n = len(nodes)
    N_ = [(Vector(c), r, s) for (c, r, s) in nodes]
    tans = [_tan(N_[i][0], N_[i][1], N_[(i + 1) % n][0], N_[(i + 1) % n][1]) for i in range(n)]
    pts = []
    for i in range(n):
        c, r, sag = N_[i]
        pin, pout = tans[i - 1][1], tans[i][0]
        a0 = math.atan2(pin.y - c.y, pin.x - c.x)
        a1 = math.atan2(pout.y - c.y, pout.x - c.x)
        da = (a1 - a0) % (2 * math.pi)
        if da > math.pi:
            # İç bükey düğüm (üst koldaki makaranın üstünden sarkarak geçen palet): sarılmaz, palet makaranın tepesine değer
            da = 0.0
        m = max(1, int(da * r / step))
        for k in range(m):
            a = a0 + da * k / m
            pts.append(Vector((c.x + r * math.cos(a), c.y + r * math.sin(a))))
        q0, q1 = tans[i]
        L = (q1 - q0).length
        m = max(1, int(L / step))
        for k in range(m):
            t = k / m
            p = q0.lerp(q1, t)
            p.y -= sag * math.sin(math.pi * t) ** 2
            pts.append(p)
    return pts


def loop_len(pts):
    return sum((pts[(i + 1) % len(pts)] - pts[i]).length for i in range(len(pts)))


def resample(pts, N, phase=0.0):
    seg = [(pts[(i + 1) % len(pts)] - pts[i]).length for i in range(len(pts))]
    total = sum(seg)
    step = total / N
    out = []
    i, acc = 0, 0.0
    for k in range(N):
        s = (k + phase) * step
        while acc + seg[i] < s and i < len(pts) - 1:
            acc += seg[i]
            i += 1
        t = (s - acc) / seg[i] if seg[i] > 1e-9 else 0.0
        out.append(pts[i].lerp(pts[(i + 1) % len(pts)], min(1.0, max(0.0, t))))
    return out




# ================================================================ palet döngüsü (Pz I)
def sprocket_pitch_r(pitch):
    return pitch / (2 * math.sin(math.pi / SPROCKET_TEETH))


def track_nodes(pitch):
    nodes = [((z, WHEEL_Y), WHEEL_R + T_IN, 0.0) for z in WHEELS_Z]
    nodes.append((SPROCKET, sprocket_pitch_r(pitch), SAGS[0]))
    for i, z in enumerate(ROLLERS_Z):
        nodes.append(((z, ROLLER_Y), ROLLER_R + T_IN, SAGS[min(i + 1, 3)]))
    nodes.append((IDLER, IDLER_R + T_IN, 0.0))
    return nodes


_PINS = {}


def track_pins():
    """Pim noktaları ve adım: avara çizimdeki yerinde (yere değer); 89 bakla döngüye eşit adımla dizilir (dişlinin bölüm
    dairesi adımla birlikte yinelenir)."""
    if 'p' in _PINS:
        return _PINS['p']
    pitch = 0.092
    for _ in range(8):
        L = loop_len(track_loop(track_nodes(pitch)))
        pitch = L / N_LINKS
    pts = track_loop(track_nodes(pitch))
    pins = resample(pts, N_LINKS, 0.31)
    print('PZ1 palet: adım %.4f, çevre %.3f, dişli bölüm yarıçapı %.4f' % (pitch, loop_len(pts), sprocket_pitch_r(pitch)))
    _PINS['p'] = (pins, pitch)
    return pins, pitch


def _link_frame(xc, p0, p1):
    u = p1 - p0
    u.normalize()
    nn = Vector((u.y, -u.x))
    c = (p0 + p1) / 2
    M = Matrix.Identity(4)
    X, A_, N_ = Vector((1, 0, 0)), Vector((0, u.y, u.x)), Vector((0, nn.y, nn.x))
    for r_ in range(3):
        M[r_][0], M[r_][1], M[r_][2] = X[r_], A_[r_], N_[r_]
    return Tr(xc, c.y, c.x) @ M


_MH = Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))   # prism 'xy' → (boyuna, normal) düzlemi, en boyunca

# Kurulan baklalar: (O merkez (pim çizgisinde), ex enine, ey boyuna (p0 → p1), ez dışa (tırnaklı yüz), boy, tür) dünya
# çerçevesinde; tür 'run' yürüyen palet, 'spare' yedek bakla. Paint kancası pencereleri, ek yerlerini, pim başlarını ve
# aşınmayı bunlardan çizer (hull() her kurulumda boşaltır).
TRACK_LINKS = []
# Egzoz çıkışları (dünya): (ağız, yön, yarıçap); paint kancası çevresine is çizer (hull() boşaltır)
EXHAUST_OUT = []
# Arka levhanın is kaynakları (dünya x, y; yatay yayılma, düşey boy, güç): susturucu ve egzoz ek yerleri (hull() boşaltır)
REAR_SOOT = []
# Bakla dış yüzünün bölgeleri (|a|): kenar tırnağı 0,162–0,19 (menteşe altında: yandan bakınca kemerin ayakları), kollar
# 0,092–0,150, pencereler 0,035–0,080 (taban), orta kaburga < 0,023; geçişler 1,2 cm (45°). İstasyonlar: (t, (kenar, kol, orta))
_BELT_T = ((0.0, (1, 0, 0)), (0.25, (0, 0, 0)), (0.40, (0, 1, 1)), (0.60, (0, 1, 1)), (0.75, (0, 0, 0)))


def _belt_section(he, hb, ha):
    """Bakla kesiti (a enine, b dışa; pim çizgisi b=0), saat yönünde: dış yüz −a'dan +a'ya, sonra iç yüzün iki köşesi."""
    e, W2 = T_OUT, TRACK_W / 2
    half = [(W2, he), (0.119, he), (0.110, hb), (0.068, hb), (0.059, 0.0), (0.026, 0.0), (0.017, ha)]   # Pz I: 280 mm bakla
    out = [(-a, e + h) for (a, h) in half] + [(a, e + h) for (a, h) in reversed(half)]
    return out + [(W2, -T_IN), (-W2, -T_IN)]


def _sec_normals(sec):
    """Saat yönündeki kesitin kenar normalleri (dışa): k → k+1 kenarı için (−db, da)."""
    m = len(sec)
    return [(-(sec[(k + 1) % m][1] - sec[k][1]), sec[(k + 1) % m][0] - sec[k][0]) for k in range(m)]


def _belt_rings(p0, p1, n0, n1, xc, end=False):
    """Bir baklanın kesit halkaları [(noktalar, b yönü, kesit)]: pimlerde n0 / n1 (komşu baklaların ortalama normali),
    içeride baklanın kendi normali; end: p1'deki pim halkası da (tek bakla). Noktalar (x, y, z) = (xc + a, q.y + b·n.y,
    q.x + b·n.x); p (z, y)."""
    L = (p1 - p0).length
    u = (p1 - p0) / L
    nn = Vector((u.y, -u.x))
    G = GROUSER
    st = list(_BELT_T) + ([(1.0, (1, 0, 0))] if end else [])
    rings = []
    for (t, (he, hb, ha)) in st:
        q = p0 + (p1 - p0) * t
        nrm = n0 if t == 0.0 else (n1 if t == 1.0 else nn)
        sec = _belt_section(he * G, hb * G, ha * G)
        rings.append(([(xc + a_, q.y + b_ * nrm.y, q.x + b_ * nrm.x) for (a_, b_) in sec], Vector((0.0, nrm.y, nrm.x)), sec))
    return rings


def _belt_put(g, rings, col, cls, caps=False, edges=None):
    """Halkalardan kuşak parçası; her yüz kesitin dış normaline çevrilir (açık boru: recalc güvenilmez). edges: yalnız bu
    kesit kenarlarının yüzleri (yoksa hepsi)."""
    bm = bmesh.new()
    R_ = [[bm.verts.new(p) for p in r[0]] for r in rings]
    N2 = [_sec_normals(r[2]) for r in rings]
    m = len(R_[0])
    for i in range(len(R_) - 1):
        A, B = R_[i], R_[i + 1]
        bd = rings[i][1] + rings[i + 1][1]
        for k in (range(m) if edges is None else edges):
            k2 = (k + 1) % m
            f = bm.faces.new((A[k], A[k2], B[k2], B[k]))
            na = N2[i][k][0] + N2[i + 1][k][0]
            nb = N2[i][k][1] + N2[i + 1][k][1]
            f.normal_update()
            if f.normal.dot(Vector((na, 0.0, 0.0)) + bd * nb) < 0:
                f.normal_flip()
    if caps:
        c0 = sum((v.co for v in R_[0]), Vector()) / m
        c1 = sum((v.co for v in R_[-1]), Vector()) / m
        for R0, td in ((R_[0], c0 - c1), (R_[-1], c1 - c0)):
            for t in tessellate_polygon([[Vector(v.co) for v in R0]]):
                try:
                    f = bm.faces.new((R0[t[0]], R0[t[1]], R0[t[2]]))
                except ValueError:
                    continue
                f.normal_update()
                if f.normal.dot(td) < 0:
                    f.normal_flip()
    loose = [v for v in bm.verts if not v.link_faces]
    if loose:
        bmesh.ops.delete(bm, geom=loose, context='VERTS')
    g.put(bm, col, cls)


def _register(g, M, L, kind):
    """Bakla çerçevesini (yerel x enine, y boyuna, z dışa) dünyaya çevirip TRACK_LINKS'e yazar."""
    W = g.Ms[-1] @ M
    O = W @ Vector((0, 0, 0))
    ex = (W.to_3x3() @ Vector((1, 0, 0))).normalized()
    ey = (W.to_3x3() @ Vector((0, 1, 0))).normalized()
    ez = (W.to_3x3() @ Vector((0, 0, 1))).normalized()
    TRACK_LINKS.append((tuple(O), tuple(ex), tuple(ey), tuple(ez), L, kind))


def _horn(g):
    """Kılavuz dişi (iç yüzde, ortada; bakla çerçevesinde): uca doğru daralan."""
    hh, hw, hl = HORN
    with g.lvl(1):
        prism(g, [(-hl / 2, -T_IN + 0.002), (hl / 2, -T_IN + 0.002), (hl * 0.22, -T_IN - hh), (-hl * 0.22, -T_IN - hh)],
              -hw / 2, hw / 2, 'xy', TRACK_C, PAINT, M=_MH)


def _pin_head(g, L):
    """Dış yanda pim ucu ve tespit bileziği (bakla çerçevesinde, ön uçta): basık koni, tek UV adası."""
    with g.lvl(2):
        cylp(Drop(g, (-1, 0, 0)), (TRACK_W / 2 - 0.001, L / 2, 0), (TRACK_W / 2 + 0.006, L / 2, 0), 0.0112, TRACK_C, PAINT,
             n=8, r2=0.0062)


def track(g, xc, pins):
    """Palet (Kgs 61/400/120, 99 bakla): düzey 0 sürekli kuşak, dış yüzün kabartması kuşağın kesitinde (kenar tırnakları
    menteşe altında, kollar ve orta kaburga ortada; yanları 45°: UV'de kuşağın adasına katılır). Ayrı kutu tırnaklar, pencere
    yüzleri ve pimler binlerce küçük UV adası olup dokunun doluluğunu %12'ye düşürüyordu: pencereler ve ek yerleri dokuda
    (TRACK_LINKS). Kuşak on bir baklalık parçalar (kapalı döngünün yan yüzü UV'de içi boş dev halka ada olurdu).
    Düzey 0 yalnız iç yüz ve iki yan (kesitin son üç kenarı): uzak görünüşün seyreltmesi bütün aracın düzey 0'ına tek oran
    uygular, kabartmalı kuşak (31 bin üçgen) taretin levhalarını üçgen kırıklarına çeviriyordu (2026-12-23). Düzey 1: dış yüzün
    kabartması (yakın ve orta görünüşte aynı yüzler), kılavuz dişleri; düzey 2: dış yandaki pim uçları. Sol taraf için kurulur
    (sağ taraf ayna)."""
    n = len(pins)
    nrm = []
    for i in range(n):
        ua = (pins[(i + 1) % n] - pins[i - 1]).normalized()
        nrm.append(Vector((ua.y, -ua.x)))
    rings = []
    for i in range(n):
        p0, p1 = pins[i], pins[(i + 1) % n]
        rings.append(_belt_rings(p0, p1, nrm[i], nrm[(i + 1) % n], xc))
    step = 11
    for i0 in range(0, n, step):
        rr = []
        for i in range(i0, min(n, i0 + step)):
            rr += rings[i]
        rr.append(rings[min(n, i0 + step) % n][0])
        m = len(rr[0][0])
        _belt_put(g, rr, TRACK_C, PAINT, edges=(m - 3, m - 2, m - 1))
        with g.lvl(1):
            _belt_put(g, rr, TRACK_C, PAINT, edges=range(m - 3))
    _cover_band(g, xc, pins, nrm)
    for i in range(n):
        p0, p1 = pins[i], pins[(i + 1) % n]
        F = _link_frame(xc, p0, p1)
        L = (p1 - p0).length
        _register(g, F, L, 'run')
        with g.at(F):
            _horn(g)
            _pin_head(g, L)


def _cover_band(g, xc, pins, nrm):
    """Uzak görünüş için düz örtü (düzey 0): kabartmanın tabanının 4 mm altında, bakla başına tek dörtgen; yalnız aşağı
    bakmayan baklalarda (üst kol ve iki kıvrım). Yakında ve ortada kabartmanın altında kalır; uzakta kabartma (düzey 1)
    silinince üst kolun yerinde boşluk kalıp arkası görünüyordu (alçak bakış, 2026-12-23)."""
    n = len(pins)
    W2, b = TRACK_W / 2, T_OUT - 0.004
    keep = [(nrm[i] + nrm[(i + 1) % n]).y > -0.9 for i in range(n)]
    if all(keep):
        runs = [list(range(n)) + [0]]
    else:
        s = next(i for i in range(n) if not keep[i])
        runs, cur = [], []
        for k in range(1, n + 1):
            i = (s + k) % n
            if keep[i]:
                if not cur:
                    cur = [i]
                cur.append((i + 1) % n)
            elif cur:
                runs.append(cur)
                cur = []
        if cur:
            runs.append(cur)
    for run in runs:
        bm = bmesh.new()
        R = []
        for i in run:
            q, nn = pins[i], nrm[i]
            R.append([bm.verts.new((xc + a, q.y + b * nn.y, q.x + b * nn.x)) for a in (-W2, W2)])
        for j in range(len(R) - 1):
            f = bm.faces.new((R[j][0], R[j][1], R[j + 1][1], R[j + 1][0]))
            f.normal_update()
            ni = nrm[run[j]] + nrm[run[j + 1]]
            if f.normal.dot(Vector((0.0, ni.y, ni.x))) < 0:
                f.normal_flip()
        g.put(bm, TRACK_C, PAINT)




def spare_link(g, M, L, lvl=1):
    """Yedek bakla: M bakla çerçevesi (x enine, y boyuna, z dış yüz = tırnaklı yüz); kuşakla aynı kesit (iki ucu kapalı),
    iki uçta menteşe boğumları, iç yüzde kılavuz dişi."""
    S = Matrix(((1, 0, 0, 0), (0, 0, 1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
    p0, p1 = Vector((L / 2, 0.0)), Vector((-L / 2, 0.0))
    nn = Vector((0.0, 1.0))
    with g.at(M @ S), g.lvl(lvl):
        rings = _belt_rings(p0, p1, nn, nn, 0.0, end=True)
        _belt_put(g, rings, TRACK_C, PAINT, caps=True)
    _register(g, M, L, 'spare')
    with g.at(M), g.lvl(max(lvl, 1)):
        _horn(g)
        for (xa, xb) in ((0.052, 0.11), (-0.11, -0.052)):
            cylp(g, (xa, -L / 2, 0), (xb, -L / 2, 0), 0.0125, TRACK_C, PAINT, n=8)
        for (xa, xb) in ((0.025, 0.14), (-0.14, -0.025)):
            cylp(g, (xa, L / 2, 0), (xb, L / 2, 0), 0.0125, TRACK_C, PAINT, n=8)


# ================================================================ yürüyüş takımı (sol taraf; sağ taraf Sc(-1,1,1) altında)
def spokes(g, c, x0, x1, n, r0, r1, w0, w1, ph=0.0):
    """Teker kolları: göbekten (r0, w0 genişlik) janta (r1, w1) incelen n kol, x0…x1 kalınlıkta (yan yüzleri ayrı ada)."""
    zc, yc = c
    for k in range(n):
        a = ph + 2 * math.pi * k / n
        ca, sa = math.cos(a), math.sin(a)
        P = []
        for (u, rad) in ((-w0 / 2, r0), (w0 / 2, r0), (w1 / 2, r1), (-w1 / 2, r1)):
            P.append((zc + rad * ca - u * sa, yc + rad * sa + u * ca))
        prism(Split(g, 50), P, x0, x1, 'zy', None, PAINT)


def road_wheel(g, z):
    """Çift yürüyüş tekeri (530 mm): iki lastik bandaj, dar çelik jant, 6 kollu döküm teker, ortak göbek, dış göbek kapağı
    (6 somun). Kılavuz dişi iki tekerin arasından geçer."""
    c = (0.0, WHEEL_Y, z)
    xc, R, hw = TRACK_X, WHEEL_R, WHEEL_HW
    rr, rj = 0.222, 0.196
    for sgn in (1, -1):
        t0 = xc + sgn * WHEEL_DX
        inner = sgn < 0
        prof = [(rr, t0 - hw), (R - 0.012, t0 - hw), (R, t0 - hw + 0.010), (R, t0 + hw - 0.010), (R - 0.012, t0 + hw), (rr, t0 + hw)]
        lathe_s(g, c, 'x', prof, 'prof', TYRE_C, RUBBER, n=26 if not inner else 20, sectors=4, closed=True, lvl=1 if inner else None)
        prof = [(rj, t0 - 0.031), (rr + 0.001, t0 - 0.031), (rr + 0.001, t0 + 0.031), (rj, t0 + 0.031)]
        lathe_s(g, c, 'x', prof, 'prof', None, PAINT, n=26 if not inner else 18, sectors=4, closed=True, lvl=1 if inner else None)
        with g.lvl(1 if inner else 0):
            spokes(g, (z, WHEEL_Y), t0 - 0.012 + sgn * 0.004, t0 + 0.012 + sgn * 0.004, 6, 0.062, rj + 0.004, 0.050, 0.030, ph=0.26)
    # Ortak göbek ve dış kapak
    lathe_o(g, c, 'x', [(0.066, xc - WHEEL_DX - 0.02), (0.066, xc + WHEEL_DX + 0.02)], 'rad', None, PAINT, n=16)
    to = xc + WHEEL_DX + 0.02
    lathe_s(g, c, 'x', [(0.068, to), (0.066, to + 0.012), (0.050, to + 0.022), (0.030, to + 0.030), (0.0, to + 0.032)], 'prof', None, PAINT,
            n=18, sectors=3)
    nut_ring(g, (to + 0.015, WHEEL_Y, z), (1, 0, 0), 0.055, 6, 0.014, lvl=2)
    with g.lvl(1):
        disc(g, (xc - WHEEL_DX - 0.02, WHEEL_Y, z), 'x', 0.066, n=16, out=False)
    g.oil.append((wpt(g, (to + 0.03, WHEEL_Y, z)), 0.05))


def return_roller(g, z):
    """Dönüş makarası: gövdeye cıvatalı kulak, mil, iki lastik bandajlı makara, göbek kapağı."""
    y, R = ROLLER_Y, ROLLER_R
    c = (0.0, y, z)
    prism(Drop(g, (-1, 0, 0)), [(z - 0.06, y - 0.09), (z + 0.06, y - 0.09), (z + 0.04, y + 0.045), (z - 0.04, y + 0.045)], HULL_X, HULL_X + 0.022,
          'zy', None, PAINT, bev=0.004)
    nut_ring(g, (HULL_X + 0.022, y - 0.02, z), (1, 0, 0), 0.042, 4, 0.014, a0=0.785)
    cylp(g, (HULL_X + 0.015, y, z), (TRACK_X - 0.06, y, z), 0.032, None, PAINT, n=12)
    for sgn in (1, -1):
        t0 = TRACK_X + sgn * 0.046
        prof = [(0.060, t0 - 0.022), (R - 0.008, t0 - 0.022), (R, t0 - 0.014), (R, t0 + 0.014), (R - 0.008, t0 + 0.022), (0.060, t0 + 0.022)]
        lathe_s(g, c, 'x', prof, 'prof', TYRE_C, RUBBER, n=18, sectors=4, closed=True)
        ts = t0 + sgn * 0.022
        lathe_s(g, c, 'x', [(0.0605, ts), (0.034, ts + sgn * 0.004)], 'ax+' if sgn > 0 else 'ax-', None, PAINT, n=14, sectors=3)
    lathe_o(g, c, 'x', [(0.034, TRACK_X - 0.03), (0.034, TRACK_X + 0.03)], 'rad', None, PAINT, n=10, lvl=1)
    to = TRACK_X + 0.072
    lathe_o(g, c, 'x', [(0.036, to - 0.004), (0.032, to + 0.010), (0.020, to + 0.018), (0.0, to + 0.020)], 'prof', None, PAINT, n=12)


def sprocket(g, pins, pitch):
    """Tahrik dişlisi (önde): son tahrik gövdesi (gövdeye flanşlı), iki dişli çember (18 diş, kılavuz dişi aradan geçer),
    dışta çanak disk ve jant cıvataları, göbek kapağı."""
    zc, yc = SPROCKET
    c = (0.0, yc, zc)
    Rp = sprocket_pitch_r(pitch)
    # Son tahrik gövdesi
    lathe_s(g, c, 'x', [(0.215, HULL_X), (0.215, HULL_X + 0.014), (0.190, HULL_X + 0.020), (0.180, HULL_X + 0.070),
                        (0.150, HULL_X + 0.095), (0.11, HULL_X + 0.110), (0.11, TRACK_X - 0.05)], 'prof', None, PAINT, n=26, sectors=4)
    nut_ring(g, (HULL_X + 0.014, yc, zc), (1, 0, 0), 0.200, 14, 0.018)
    best = None
    for p in pins:
        d = (p - Vector((zc, yc))).length
        if abs(d - Rp) < 0.006:
            a = math.atan2(p.y - yc, p.x - zc)
            if best is None or abs(a - math.pi / 3) < abs(best - math.pi / 3):
                best = a
    ph = (best if best is not None else 0.0) + math.pi / SPROCKET_TEETH
    r_root = Rp - 0.026
    for (x0, x1) in ((TRACK_X - 0.056, TRACK_X - 0.022), (TRACK_X + 0.022, TRACK_X + 0.056)):
        lathe_s(g, c, 'x', [(0.17, x0), (r_root, x0), (r_root, x1), (0.17, x1)], 'prof', None, PAINT, n=36, sectors=4, closed=True)
        with g.lvl(1):
            for k in range(SPROCKET_TEETH):
                a = ph + 2 * math.pi * k / SPROCKET_TEETH
                ca, sa = math.cos(a), math.sin(a)
                pts = []
                for (u, rad) in ((-0.025, r_root - 0.004), (0.025, r_root - 0.004), (0.012, Rp + 0.026), (0.005, Rp + 0.036), (-0.005, Rp + 0.036),
                                 (-0.012, Rp + 0.026)):
                    pts.append((zc + rad * ca - u * sa, yc + rad * sa + u * ca))
                prism(g, pts, x0 + 0.003, x1 - 0.003, 'zy', None, PAINT)
    # Çemberlerin arası (kılavuz dişinin geçtiği oluk) ve dış çanak disk
    lathe_o(g, c, 'x', [(0.17, TRACK_X - 0.022), (0.17, TRACK_X + 0.022)], 'rad', None, PAINT, n=24, lvl=1)
    to = TRACK_X + 0.056
    lathe_s(g, c, 'x', [(r_root - 0.002, to), (0.205, to + 0.004), (0.15, to + 0.022), (0.10, to + 0.040), (0.085, to + 0.048)], 'prof', None, PAINT,
            n=28, sectors=4)
    nut_ring(g, (to + 0.005, yc, zc), (1, 0, 0), 0.212, 12, 0.016, a0=0.13)
    lathe_s(g, c, 'x', [(0.086, to + 0.048), (0.082, to + 0.064), (0.062, to + 0.074), (0.028, to + 0.080), (0.0, to + 0.081)], 'prof', None, PAINT,
            n=20, sectors=4)
    nut_ring(g, (to + 0.070, yc, zc), (1, 0, 0), 0.050, 8, 0.013)
    g.oil.append((wpt(g, (to + 0.07, yc, zc)), 0.07))
    return ph


def idler(g):
    """Avara (arkada, yere değer): 6 kollu çift çelik jant, göbek, dış kapak."""
    iz, yc = IDLER
    c = (0.0, yc, iz)
    R = IDLER_R
    for sgn in (1, -1):
        t0 = TRACK_X + sgn * 0.056
        inner = sgn < 0
        lathe_s(g, c, 'x', [(R - 0.040, t0 - 0.030), (R - 0.004, t0 - 0.030), (R, t0 - 0.024), (R, t0 + 0.024), (R - 0.004, t0 + 0.030),
                            (R - 0.040, t0 + 0.030)], 'prof', None, PAINT, n=34, sectors=4, closed=True, lvl=1 if inner else None)
        with g.lvl(1 if inner else 0):
            spokes(g, (iz, yc), t0 - 0.013 + sgn * 0.004, t0 + 0.013 + sgn * 0.004, 6, 0.068, R - 0.036, 0.058, 0.036, ph=0.0)
    lathe_o(g, c, 'x', [(0.072, TRACK_X - 0.08), (0.072, TRACK_X + 0.08)], 'rad', None, PAINT, n=16)
    to = TRACK_X + 0.08
    lathe_s(g, c, 'x', [(0.074, to), (0.070, to + 0.014), (0.050, to + 0.024), (0.0, to + 0.028)], 'prof', None, PAINT, n=16, sectors=3)
    nut_ring(g, (to + 0.016, yc, iz), (1, 0, 0), 0.056, 6, 0.014)
    with g.lvl(1):
        disc(g, (TRACK_X - 0.08, yc, iz), 'x', 0.072, n=16, out=False)
    g.oil.append((wpt(g, (to + 0.025, yc, iz)), 0.06))


GX0, GX1 = 0.958, 0.992       # dış kirişin iç ve dış yüzü
GY0, GY1 = 0.312, 0.398
GZ0, GZ1 = Zs(1.79), Zs(3.20)


def leaf_spring(g, pts, x0, x1, n=4, t=0.011):
    """Çeyrek eliptik yaprak yay: kökte kalın (n yaprak), uca doğru yapraklar kısalır; pts kökten uca (z, y)."""
    P = [Vector((0.0, y, z)) for (z, y) in pts]
    L = [0.0]
    for i in range(1, len(P)):
        L.append(L[-1] + (P[i] - P[i - 1]).length)
    for k in range(n):
        keep = 1.0 - 0.18 * k
        Q = []
        for i, p in enumerate(P):
            if L[i] <= L[-1] * keep + 1e-6:
                Q.append(p + Vector((0, k * t, 0)))
        if len(Q) < 2:
            break
        w2 = (x1 - x0) / 2
        sweep(g, [Vector(((x0 + x1) / 2, q.y, q.z)) for q in Q], [(-t / 2, -w2), (t / 2, -w2), (t / 2, w2), (-t / 2, w2)], STEEL_C, STEEL,
              up=(1, 0, 0))


def suspension(g):
    """1. teker: gövdedeki yataktan öne uzanan salıncak kol, helezon yay ve amortisör (r_16, çizim). 2.–4. teker ve avara: dış
    kiriş (ortasında gövdeden çıkan yatak kolu), iki ucunda çeyrek eliptik yaprak yay; 2. teker ve avara kirişin uçlarındaki
    kollarda, 3. ve 4. teker kirişin altındaki yataklarda."""
    xa = HULL_X + 0.06
    # 1. teker salıncak kolu (gövde ile iç bandaj arasında)
    z1 = WHEELS_Z[3]
    piv = (Zs(1.37), 0.46)
    lathe_s(g, (0.0, piv[1], piv[0]), 'x', [(0.075, HULL_X), (0.075, HULL_X + 0.02), (0.055, HULL_X + 0.03), (0.055, xa + 0.03)], 'prof', None,
            PAINT, n=16, sectors=4)
    nut_ring(g, (HULL_X + 0.02, piv[1], piv[0]), (1, 0, 0), 0.062, 6, 0.014)
    sweep(g, [Vector((xa + 0.012, piv[1], piv[0])), Vector((xa + 0.012, WHEEL_Y, z1))], [(-0.04, -0.016), (0.04, -0.016), (0.04, 0.016),
                                                                                       (-0.04, 0.016)], None, PAINT, up=(1, 0, 0))
    cylp(g, (xa - 0.004, WHEEL_Y, z1), (TRACK_X - WHEEL_DX - 0.02, WHEEL_Y, z1), 0.05, None, PAINT, n=12)
    # Helezon yay ve amortisör: koldan çamurluğun altındaki yatağa
    zs = Zs(1.13)
    ya = WHEEL_Y + (piv[1] - WHEEL_Y) * (z1 - zs) / (z1 - piv[0]) + 0.02
    with g.lvl(1):
        spring(g, (xa - 0.012, ya, zs), (xa - 0.012, 0.79, zs), 0.040, 0.008, 7, STEEL_C, STEEL, n=6)
        cylp(g, (xa - 0.012, ya - 0.02, zs), (xa - 0.012, ya + 0.02, zs), 0.05, None, PAINT, n=12)
    box(Drop(g, (-1, 0, 0)), (HULL_X + 0.045, 0.815, zs), (0.09, 0.05, 0.13), bev=0.006)
    nut_line(g, (HULL_X + 0.09, 0.815, zs - 0.045), (HULL_X + 0.09, 0.815, zs + 0.045), 2, (1, 0, 0), 0.014)
    zd = Zs(1.23)
    yd = WHEEL_Y + (piv[1] - WHEEL_Y) * (z1 - zd) / (z1 - piv[0]) + 0.02
    with g.lvl(1):
        static_strut(g, (xa - 0.01, yd, zd), (xa - 0.01, 0.76, zd - 0.04), 0.021, 0.010, eye=0.017)
    # Dış kiriş: kutu kesit, uçlarda kapalı
    gm = (GZ0 + GZ1) / 2
    box(Split(g, 50), ((GX0 + GX1) / 2, (GY0 + GY1) / 2, gm), (GX1 - GX0, GY1 - GY0, GZ0 - GZ1), bev=0.006)
    nut_line(g, (GX1, GY1 - 0.022, GZ0 - 0.05), (GX1, GY1 - 0.022, GZ0 - 0.16), 3, (1, 0, 0), 0.016)
    nut_line(g, (GX1, GY1 - 0.022, GZ1 + 0.05), (GX1, GY1 - 0.022, GZ1 + 0.16), 3, (1, 0, 0), 0.016)
    # Kirişin ortası: gövdeden çıkan yatak kolu (3. ve 4. tekerin arasından)
    zm = (WHEELS_Z[1] + WHEELS_Z[0]) / 2
    lathe_s(g, (0.0, 0.505, zm), 'x', [(0.07, HULL_X), (0.07, HULL_X + 0.02), (0.042, HULL_X + 0.03), (0.042, GX1)], 'prof', None, PAINT, n=14,
            sectors=4)
    nut_ring(g, (HULL_X + 0.02, 0.505, zm), (1, 0, 0), 0.056, 6, 0.014)
    box(g, ((GX0 + GX1) / 2, (0.505 + GY1) / 2, zm), (GX1 - GX0 + 0.006, 0.505 - GY1 + 0.04, 0.09), bev=0.006)
    disc(g, (GX1 + 0.0035, 0.505, zm), 'x', 0.042, n=14)
    # 3. ve 4. teker: kirişin altındaki yataklar
    for zw in (WHEELS_Z[1], WHEELS_Z[0]):
        box(Drop(g, (0, 1, 0)), ((GX0 + GX1) / 2, GY0 - 0.012, zw), (GX1 - GX0, 0.03, 0.15), bev=0.005)
        cylp(g, (TRACK_X + WHEEL_DX + 0.05, WHEEL_Y, zw), (GX1, WHEEL_Y, zw), 0.048, None, PAINT, n=14)
        disc(g, (GX1, WHEEL_Y, zw), 'x', 0.048, n=14)
        nut_ring(g, (GX1, WHEEL_Y, zw), (1, 0, 0), 0.032, 4, 0.012, a0=0.785)
    # 2. teker ve avara: kirişin uçlarından kollar
    for (zw, yw, zr, sg) in ((WHEELS_Z[2], WHEEL_Y, GZ0, 1), (IDLER[0], IDLER[1], GZ1, -1)):
        pv = (zr - sg * 0.04, (GY0 + GY1) / 2)
        cylp(g, (GX0 - 0.01, pv[1], pv[0]), (GX1 + 0.012, pv[1], pv[0]), 0.034, None, PAINT, n=12)
        sweep(g, [Vector((GX0 + 0.017, pv[1], pv[0])), Vector((GX0 + 0.017, yw, zw))], [(-0.026, -0.017), (0.026, -0.017), (0.026, 0.017),
                                                                                   (-0.026, 0.017)], None, PAINT, up=(1, 0, 0))
        cylp(g, (TRACK_X + 0.08 if sg < 0 else TRACK_X + WHEEL_DX + 0.05, yw, zw), (GX0, yw, zw), 0.046, None, PAINT, n=12)
        disc(g, (GX1 - 0.012, yw, zw), 'x', 0.040, n=12)
        # Çeyrek eliptik yaprak yay: kökü kirişin üstünde (iki U cıvatalı kelepçe), ucu kolun üstünde
        z0 = zr - sg * 0.32
        ze = zw - sg * 0.06
        pts = [(z0, GY1 + 0.012), (z0 + sg * 0.10, GY1 + 0.024), (zr + sg * 0.02, GY1 + 0.036), ((zr + ze) / 2 + sg * 0.03, (GY1 + yw) / 2 + 0.065),
               (ze, yw + 0.055)]
        with g.lvl(1):
            leaf_spring(g, pts, GX0 + 0.003, GX1 - 0.003, n=5)
            for dz in (0.03, 0.13):
                box(g, ((GX0 + GX1) / 2, GY1 + 0.025, z0 + sg * dz), (GX1 - GX0 + 0.012, 0.06, 0.018), STEEL_C, STEEL)
    # Avara gerdiricisi: arka köşedeki yataktan avara koluna vidalı çubuk ve somun
    with g.lvl(1):
        a = Vector((HULL_X + 0.05, 0.56, Z_REAR + 0.06))
        b = Vector((GX0 - 0.012, 0.40, IDLER[0] + 0.06))
        box(Drop(g, (-1, 0, 0)), (HULL_X + 0.03, 0.56, Z_REAR + 0.08), (0.06, 0.10, 0.12), bev=0.006)
        cylp(g, tuple(a), tuple(b), 0.016, BRIGHT_C, BRIGHT, n=8, pat=P_THREAD)
        cylp(g, tuple(a.lerp(b, 0.35)), tuple(a.lerp(b, 0.43)), 0.026, None, PAINT, n=6)


def running_gear(g):
    """Bir yanın yürüyüş takımı (sol taraf geometrisi; sağ için çağıran Sc(-1,1,1) altında çağırır)."""
    pins, pitch = track_pins()
    track(g, TRACK_X, pins)
    for z in WHEELS_Z:
        road_wheel(g, z)
    with g.lvl(1):
        for z in ROLLERS_Z:
            return_roller(g, z)
    sprocket(g, pins, pitch)
    idler(g)
    suspension(g)


def wheels_of():
    """Yürüyüş takımının tekerleri (|x|, z, y, R): çamur kancası için."""
    w = [(TRACK_X, z, WHEEL_Y, WHEEL_R) for z in WHEELS_Z]
    w += [(TRACK_X, z, ROLLER_Y, ROLLER_R) for z in ROLLERS_Z]
    w += [(TRACK_X, SPROCKET[0], SPROCKET[1], 0.31), (TRACK_X, IDLER[0], IDLER[1], IDLER_R)]
    return w


def static_strut(g, A, B, rc, rr, eye, col=None, cls=PAINT, n=14):
    """Sabit amortisör ya da payanda (kitin strut'ı yükselişle oynayan bağlantı kurar; bu hareketsiz): A'da gövde, B'de parlak
    kol, iki uçta yanal pimli göz (pim ekseni x)."""
    A, B = Vector(A), Vector(B)
    u = (B - A).normalized()
    L = (B - A).length
    lathe_seg(g, A + u * (eye * 1.2), A + u * (0.62 * L), [(0.0, 0.0), (rc * 0.8, 0.0), (rc, 0.03), (rc, 0.97), (rc * 0.8, 1.0), (0.0, 1.0)],
              col, cls, n=n)
    cylp(g, A + u * (0.60 * L), B - u * (eye * 1.2), rr, BRIGHT_C, BRIGHT, n=max(8, n // 2))
    for (P_, d_) in ((A, u), (B, -u)):
        cylp(g, P_ + d_ * (eye * 0.6), P_ + d_ * (eye * 1.4), rr * 1.3, col, cls, n=8)
        cyl(g, tuple(P_), eye, eye * 1.3, 'x', col, cls, n=10)
        cyl(g, tuple(P_), eye * 0.42, eye * 1.3 + 0.012, 'x', STEEL_C, STEEL, n=8, lvl=1)


# ================================================================ gövde: yardımcılar
def slab(g, P, out, t, col=None, cls=PAINT, pat=None, lvl=None, drop=()):
    """Dörtgen zırh levhası: P dış yüzün dört köşesi (sırayla), out dış normal, t kalınlık (içe). Yüzler ayrı adalar (Split);
    drop: atılacak yüz yönleri (başka yüzeye oturan kenar)."""
    o = Vector(out).normalized()
    A = [Vector(p) for p in P]
    B = [p - o * t for p in A]
    bm = bmesh.new()
    va = [bm.verts.new(tuple(p)) for p in A]
    vb = [bm.verts.new(tuple(p)) for p in B]
    bm.faces.new(va)
    bm.faces.new(vb[::-1])
    for k in range(4):
        k2 = (k + 1) % 4
        bm.faces.new((va[k], vb[k], vb[k2], va[k2]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    gg = Split(g, 50)
    if drop:
        gg = Drop(gg, *drop, th=0.995)
    gg.put(bm, col, cls, pat, lvl=lvl)


def bent_sheet(g, prof, x0, x1, t, col=None, cls=PAINT, pat=None, lvl=None, under_pat=None):
    """Kıvrık sac (çamurluk ucu): prof (z, y) noktaları boyunca x0…x1 eninde; dış (üst) ve iç yüz ayrı adalar, kenar şeritleri."""
    n = len(prof)
    nr = []
    for i in range(n):
        a = Vector(prof[max(0, i - 1)])
        b = Vector(prof[min(n - 1, i + 1)])
        d = (b - a).normalized()
        nr.append(Vector((-d.y, d.x)))     # (z, y) düzleminde sola: profil önden arkaya giderken yukarı
    for side in (1, -1):
        bm = bmesh.new()
        R = []
        for i in range(n):
            p = Vector(prof[i]) + nr[i] * (t / 2) * side
            R.append([bm.verts.new((x, p.y, p.x)) for x in (x0, x1)])
        for i in range(n - 1):
            f = bm.faces.new((R[i][0], R[i][1], R[i + 1][1], R[i + 1][0]))
            f.normal_update()
            m = (nr[i] + nr[i + 1]) * side
            if f.normal.dot(Vector((0.0, m.y, m.x))) < 0:
                f.normal_flip()
        g.put(bm, col, cls, pat if side > 0 else under_pat, lvl=lvl)
    # Kenar şeritleri (iki yan)
    for x, sx in ((x0, -1), (x1, 1)):
        bm = bmesh.new()
        R = []
        for i in range(n):
            p0 = Vector(prof[i]) + nr[i] * (t / 2)
            p1 = Vector(prof[i]) - nr[i] * (t / 2)
            R.append((bm.verts.new((x, p0.y, p0.x)), bm.verts.new((x, p1.y, p1.x))))
        for i in range(n - 1):
            f = bm.faces.new((R[i][0], R[i][1], R[i + 1][1], R[i + 1][0]))
            f.normal_update()
            if f.normal.x * sx < 0:
                f.normal_flip()
        g.put(bm, col, cls, lvl=max(1, lvl or 0))


def ell_arc(c, rz, ry, a0, a1, n):
    """(z, y) elips yayı: açı a (derece) 0'da +y, 90'da +z."""
    out = []
    for k in range(n + 1):
        a = math.radians(a0 + (a1 - a0) * k / n)
        out.append((c[0] + rz * math.sin(a), c[1] + ry * math.cos(a)))
    return out


# ================================================================ gövde kabuğu
# Yan kesit (s, y): karın, burun (dik alt levha, burun kapağı), ön üst levha, savaş tabanının altı, motor bölmesi, arka levha
PROF_S = [(3.74, BELLY), (0.36, BELLY), (0.18, 0.34), (0.10, 0.42), (0.08, 0.55), (0.09, 0.62), (GL_S0, GL_Y0), (1.22, FP_Y[0]),
          (1.24, 0.935), (2.83, 0.935), (2.83, DECK_Y[0]), (3.95, DECK_Y[1]), (3.95, 0.55)]


def hull_body(g):
    """Alt gövde: kesit x ±0.625 boyunca; savaş tabanının altında kalan üst yüz ve karın atılır."""
    poly = [(Zs(s), y) for (s, y) in PROF_S]
    prism(Drop(Split(g, 40), DOWN, UP, th=0.99999), poly, -HULL_X, HULL_X, 'zy', None, PAINT)
    # Burnun yan köşeleri (çizimin üst görünüşünde pahlı): üçgen dolgular yerine yandan cıvatalı köşe levhaları
    with g.lvl(1):
        for sx in (1, -1):
            nut_line(g, (sx * HULL_X, 0.60, Zs(0.14)), (sx * HULL_X, 0.60, Zs(0.42)), 3, (sx, 0, 0), 0.016)
            nut_line(g, (sx * HULL_X, 0.885, Zs(1.30)), (sx * HULL_X, 0.885, Zs(2.75)), 7, (sx, 0, 0), 0.016)
            nut_line(g, (sx * HULL_X, 0.95, Zs(2.95)), (sx * HULL_X, 0.95, Zs(3.85)), 5, (sx, 0, 0), 0.016)


def hull_welds(g):
    """Burun levhalarının birleşim dikişleri ve ön üst levhanın kenarları."""
    for (s0, y0, s1, y1) in ((0.08, 0.55, 0.09, 0.62), (0.09, 0.62, GL_S0, GL_Y0)):
        for sx in (1, -1):
            weld(g, [(sx * (HULL_X - 0.002), y0, Zs(s0)), (sx * (HULL_X - 0.002), y1, Zs(s1))], r=0.006)
    weld(g, [(-HULL_X + 0.01, GL_Y0 + 0.004, Zs(GL_S0)), (HULL_X - 0.01, GL_Y0 + 0.004, Zs(GL_S0))], r=0.007)
    weld(g, [(-HULL_X + 0.01, 0.622, Zs(0.09)), (HULL_X - 0.01, 0.622, Zs(0.09))], r=0.007)


def fender(g):
    """Sol çamurluk (sağ ayna): baklava sac, önde aşağı kıvrılan kapak (tahrik dişlisinin önünü örter), arkada eğik kanat,
    dış kenarda aşağı kıvrık şerit, gövdeye payandalar."""
    x0, x1, t = HULL_X, FENDER_X, FENDER_T
    zf, zr = Zs(0.40), Zs(3.80)
    M = plane_M((0, FENDER_Y - t / 2, 0), (0, 0, 1), (1, 0, 0))      # yerel (z, x), +z yukarı
    sheet(g, [[(zr, x0), (zf, x0), (zf, x1), (zr, x1)]], M, t, pat=P_TREAD)
    # Dış kenar şeridi (aşağı kıvrık)
    slab(g, [(x1, FENDER_Y, zf), (x1, FENDER_Y, zr), (x1, FENDER_Y - 0.03, zr), (x1, FENDER_Y - 0.03, zf)], LEFT, 0.004)
    # Ön kıvrık kapak: çamurluğun önünden aşağı (tahrik dişlisinin önü)
    arc = ell_arc((Zs(0.40), FENDER_Y - 0.40), 0.37, 0.40, 0, 90, 10)
    bent_sheet(g, arc, 0.70, x1, t, pat=P_TREAD)
    with g.lvl(1):
        hinge(g, (0.86, FENDER_Y + 0.006, zf - 0.005), 'x', 0.009, 0.30, knuckles=4)
    # Arka kanat: çamurluğun sonundan aşağı ve geriye eğik
    rear = [(Zs(4.04), 0.42), (zr - 0.06, FENDER_Y - 0.05), (zr, FENDER_Y)]     # önden arkaya değil: dış yüz arkaya-yukarı
    bent_sheet(g, rear, 0.66, x1, t)
    with g.lvl(1):
        hinge(g, (0.85, FENDER_Y - 0.004, zr + 0.004), 'x', 0.009, 0.28, knuckles=3)
    # Payandalar (gövde yanından çamurluğun altına, üst kolun üstünde)
    with g.lvl(1):
        for s in (0.62, 1.45, 2.32, 3.05, 3.62):
            z = Zs(s)
            prism(Drop(g, (-1, 0, 0), UP, th=0.995), [(x0 + 0.001, FENDER_Y - 0.075), (x0 + 0.001, FENDER_Y - t), (x0 + 0.17, FENDER_Y - t)],
                  z - 0.004, z + 0.004, 'xy', None, PAINT)


def front_plate(g):
    """Ön levha (savaş bölmesinin önü): 22° yatık, sürücünün gözetleme kapağı solda; üstüne kaynaklı 18 cm'lik levha [TE];
    açılı köşe levhaları (yan gözetleme yarıklarıyla) ve aradaki üçgen dolgular."""
    y0, ym, y1 = FLOOR_Y, FP_Y[1], FP_Y[2]
    n = Vector((0.0, math.sin(math.radians(22.0)), math.cos(math.radians(22.0))))
    yb = FP_Y[0]
    slab(g, [(FP_X, yb, zfp(yb)), (-FP_X, yb, zfp(yb)), (-FP_X, ym, zfp(ym)), (FP_X, ym, zfp(ym))], n, FP_TH, drop=(DOWN,))
    slab(g, [(FP_X, ym, zfp(ym)), (-FP_X, ym, zfp(ym)), (-FP_X, y1, zfp(y1)), (FP_X, y1, zfp(y1))], n, FP_TH)
    weld(g, [(-FP_X + 0.01, ym + 0.002, zfp(ym) + 0.004), (FP_X - 0.01, ym + 0.002, zfp(ym) + 0.004)], r=0.006)
    weld(g, [(-FP_X + 0.01, ym - 0.004, zfp(ym, True) - 0.002), (FP_X - 0.01, ym - 0.004, zfp(ym, True) - 0.002)], r=0.006)
    # Köşe levhaları: alt kenar tabanda, üst kenar CORNER_Y'de; ön levhayla aynı eğimle geriye yatık
    for sx in (1, -1):
        A = Vector((sx * FP_X, y0, zfp(y0)))
        Bv = Vector((sx * FLOOR_X, y0, zfp(y0) - CORNER_DZ))
        up = Vector((0.0, CORNER_Y - y0, -(CORNER_Y - y0) * FP_T))
        e = (Bv - A).normalized()
        nn = e.cross(up.normalized()) * (-sx)
        nn = Vector((nn.x, nn.y, nn.z)).normalized()
        if nn.z < 0:
            nn = -nn
        slab(g, [tuple(A), tuple(Bv), tuple(Bv + up), tuple(A + up)], nn, 0.012, drop=(DOWN,))
        # Üçgen dolgu: ön levhanın kenarı ile köşe levhasının üst kenarı arasında (CORNER_Y → y1)
        P1 = A + up
        P2 = Vector((sx * FP_X, y1, zfp(y1)))
        P3 = A + up + (Bv - A) * 0.42
        n3 = (P2 - P1).cross(P3 - P1).normalized()
        if n3.dot(nn + n) < 0:
            n3 = -n3
        bm = bmesh.new()
        v = [bm.verts.new(tuple(p)) for p in (P1, P2, P3)]
        w = [bm.verts.new(tuple(p - n3 * 0.010)) for p in (P1, P2, P3)]
        bm.faces.new(v)
        bm.faces.new(w[::-1])
        for k in range(3):
            bm.faces.new((v[k], w[k], w[(k + 1) % 3], v[(k + 1) % 3]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        Split(g, 50).put(bm, None, PAINT)
        weld(g, [tuple(P1 + n3 * 0.003), tuple(P2 + n3 * 0.003)], r=0.005)
        weld(g, [tuple(P2 + n3 * 0.003), tuple(P3 + n3 * 0.003)], r=0.005)
        # Yan gözetleme yarığı (köşe levhasının ortasında): kalın zırh bloğu, yatay yarık
        c = A + (Bv - A) * 0.5 + up * 0.62
        with g.at(Matrix.Translation(c) @ basis_m(nn, up.normalized())):
            visor(g, 0.20, 0.075)
        nut_line(g, tuple(A + up * 0.15 + nn * 0.002 + e * 0.03), tuple(A + up * 0.88 + nn * 0.002 + e * 0.03), 3, tuple(nn), 0.014)
    # Sürücünün gözetleme kapağı (solda) ve ön levhanın cıvataları
    with g.at(Matrix.Translation(Vector((0.30, 1.15, zfp(1.15)))) @ basis_m(n, Vector((0, math.cos(math.radians(22.0)), -math.sin(math.radians(22.0)))))):
        visor(g, 0.27, 0.10, drv=True)
    for y in (yb + 0.04, ym - 0.03):
        nut_line(g, (-FP_X + 0.04, y, zfp(y) + 0.001), (FP_X - 0.04, y, zfp(y) + 0.001), 6, tuple(n), 0.015)


def basis_m(normal, up):
    """Yerel x yana, y yukarı (up), z dışa (normal)."""
    nz = Vector(normal).normalized()
    uy = Vector(up)
    uy = (uy - nz * uy.dot(nz)).normalized()
    ux = uy.cross(nz).normalized()
    M = Matrix.Identity(4)
    for r_ in range(3):
        M[r_][0], M[r_][1], M[r_][2] = ux[r_], uy[r_], nz[r_]
    return M


def visor(g, w, h, drv=False):
    """Zırhlı gözetleme kapağı (yerel: x yana, y yukarı, z dışa; levha yüzü z=0): kalın blok, pahlı kenarlar, yatay yarık,
    iki yanda menteşe ve kilit cıvatası."""
    box(Drop(g, (0, 0, -1)), (0, 0, 0.018), (w, h, 0.036), bev=0.008)
    with g.lvl(1):
        box(Drop(g, (0, 0, -1)), (0, 0.004, 0.0365), (w * 0.72, 0.012, 0.003), WIN_C, BLACK)
        box(Drop(g, (0, 0, -1)), (0, -h * 0.30, 0.040), (w * 0.86, 0.010, 0.008), bev=0.002)
    for sx in (1, -1):
        nut(g, (sx * (w / 2 - 0.022), h * 0.25, 0.036), (0, 0, 1), 0.014)
        nut(g, (sx * (w / 2 - 0.022), -h * 0.25, 0.036), (0, 0, 1), 0.014)
    if drv:
        with g.lvl(1):
            for sx in (1, -1):
                hinge(g, (sx * (w / 2 + 0.012), h * 0.5 - 0.012, 0.022), 'x', 0.008, 0.05, knuckles=2)


def floor_deck(g):
    """Savaş tabanı (baklava sac, yük kasasının tabanı): ön levhanın arkasından motor bölmesinin ön duvarına, x ±0.935
    (çamurlukların üstüne taşar: [TE] sabit yan platformlar); sürücü ve telsizci kapakları; top tablası."""
    zi = zfp(FLOOR_Y, True)
    poly = [(FLOOR_X, zi - CORNER_DZ + 0.006), (FP_X - 0.006, zi), (-FP_X + 0.006, zi), (-FLOOR_X, zi - CORNER_DZ + 0.006),
            (-FLOOR_X, Z_BULK), (FLOOR_X, Z_BULK)]
    plate(Drop(Split(g, 50), DOWN, th=0.995), [(x, z) for (x, z) in poly], [], 0.935, FLOOR_Y, 'xz', FLOOR_C, pat=P_TREAD)
    # Kapaklar (tabanda, ön levhanın hemen arkasında): sol sürücü, sağ telsizci
    for sx in (1, -1):
        x0, x1 = sx * 0.08, sx * 0.52
        za, zb = zi - 0.06, zi - 0.46
        plate(Drop(g, DOWN), rrect(min(x0, x1), zb, max(x0, x1), za, 0.03), [], FLOOR_Y, FLOOR_Y + 0.010, 'xz', None, bev=0.003)
        with g.lvl(1):
            hinge(g, ((x0 + x1) / 2, FLOOR_Y + 0.012, za - 0.008), 'x', 0.010, 0.26, knuckles=3)
            u_handle(g, ((x0 + x1) / 2, FLOOR_Y + 0.010, zb + 0.05), (1, 0, 0), (0, 1, 0), 0.10, 0.03)
        nut(g, ((x0 + x1) / 2, FLOOR_Y + 0.010, (za + zb) / 2), UP, 0.030)
    # Top tablası: kare, 9 cm yüksek (kenarları kalın sac), üstünde dönme yatağının bileziği
    plate(Drop(Split(g, 50), DOWN, th=0.995), rrect(-PLAT, -PLAT, PLAT, PLAT, 0.03), [], FLOOR_Y, PLAT_Y, 'xz', FLOOR_C, pat=P_TREAD, bev=0.004)
    for sx in (1, -1):
        for sz in (1, -1):
            nut(g, (sx * (PLAT - 0.05), PLAT_Y, sz * (PLAT - 0.05)), UP, 0.022)
    with g.lvl(1):
        for k in range(4):
            a = math.pi / 2 * k
            ca, sa = math.cos(a), math.sin(a)
            for d in (-0.35, 0.35):
                p = (PLAT * sa + d * ca, (FLOOR_Y + PLAT_Y) / 2, PLAT * ca - d * sa)
                weld(g, [(p[0], FLOOR_Y + 0.004, p[2]), (p[0], PLAT_Y - 0.01, p[2])], r=0.005)
    lathe_s(Drop(g, DOWN), (0, PLAT_Y, 0), 'y', [(0.60, 0.0), (0.60, 0.012), (0.592, 0.018), (0.50, 0.018), (0.50, 0.0)], 'prof', None, PAINT,
            n=64, sectors=8)
    nut_ring(g, (0, PLAT_Y + 0.018, 0), (0, 1, 0), 0.575, 20, 0.018)
    g.oil.append((wpt(g, (0.0, PLAT_Y + 0.02, 0.55)), 0.10))


def side_plates(g):
    """Katlanır yan levhalar (sac): savaş tabanının kenarındaki menteşelerden dışa indirilmiş, yatay platform (r_05, ateş
    mevzii). Dış yüzleri (haç burada) aşağı bakar; çamurluğun üstünde takozlara, dışta iki katlanır payandaya oturur."""
    za, zb = SIDE_L
    for sx in (1, -1):
        xa, xb = sx * (FLOOR_X + 0.004), sx * (FLOOR_X + 0.004 + SIDE_W)
        M = plane_M((0, FLOOR_Y + 0.003, 0), (0, 0, 1), (1, 0, 0))
        sheet(g, [[(zb, xa), (za, xa), (za, xb), (zb, xb)]], M, 0.005)
        # Kenar şeritleri (levhanın kıvrık kenarı: dış kenarda ve uçlarda 3 cm aşağı)
        xo = xb
        slab(g, [(xo, FLOOR_Y + 0.0055, za), (xo, FLOOR_Y + 0.0055, zb), (xo, FLOOR_Y - 0.025, zb), (xo, FLOOR_Y - 0.025, za)], (sx, 0, 0), 0.004)
        for (zz, sz) in ((za, 1), (zb, -1)):
            slab(g, [(xa, FLOOR_Y + 0.0055, zz), (xb, FLOOR_Y + 0.0055, zz), (xb, FLOOR_Y - 0.025, zz), (xa, FLOOR_Y - 0.025, zz)], (0, 0, sz), 0.004)
        with g.lvl(1):
            for zc in (za - 0.16, (za + zb) / 2, zb + 0.16):
                hinge(g, (sx * (FLOOR_X + 0.002), FLOOR_Y + 0.008, zc), 'z', 0.009, 0.16, knuckles=3)
            # Çamurluğun üstünde takozlar ve dışta katlanır payandalar (çamurluğun dış kenarına)
            for zc in (za - 0.20, zb + 0.20):
                box(g, (sx * 0.99, (FENDER_Y + FLOOR_Y) / 2, zc), (0.05, FLOOR_Y - FENDER_Y - 0.002, 0.06), bev=0.003)
                p0 = Vector((sx * (FLOOR_X + SIDE_W - 0.06), FLOOR_Y - 0.004, zc))
                p1 = Vector((sx * (FENDER_X - 0.004), FENDER_Y - 0.05, zc))
                sweep(g, [p0, p1], [(-0.004, -0.02), (0.004, -0.02), (0.004, 0.02), (-0.004, 0.02)], None, PAINT, up=(0, 0, 1))
                cyl(g, tuple(p1), 0.010, 0.05, 'z', STEEL_C, STEEL, n=8)
            # Levhanın alt yüzünde iki boyuna kayış (eski dış yüzün dikmeleri)
            for d in (0.16, 0.36):
                x = sx * (FLOOR_X + d)
                box(Drop(g, UP, th=0.995), (x, FLOOR_Y - 0.004, (za + zb) / 2), (0.04, 0.008, za - zb - 0.02))


def engine_deck(g):
    """Motor güvertesi: tablanın arkasında iki büyük kapak (arka kenarda menteşe), arka ızgara, iki yakıt dolum kapağı."""
    def dy(z):
        return DECK_Y[0] + (DECK_Y[1] - DECK_Y[0]) * (Z_BULK - z) / (Z_BULK - Z_REAR)
    za, zb = Zs(3.11), Zs(3.52)
    for sx in (1, -1):
        x0, x1 = sx * 0.07, sx * 0.56
        y = dy((za + zb) / 2)
        plate(Drop(g, DOWN), rrect(min(x0, x1), zb, max(x0, x1), za, 0.035), [], y, y + 0.010, 'xz', None, bev=0.003)
        with g.lvl(1):
            for xh in (x0 + sx * 0.08, x1 - sx * 0.08):
                box(g, (xh, y + 0.022, zb - 0.006), (0.05, 0.026, 0.05), bev=0.004)
                cyl(g, (xh, y + 0.022, zb - 0.02), 0.010, 0.056, 'x', None, PAINT, n=8)
            u_handle(g, ((x0 + x1) / 2, y + 0.010, za - 0.05), (1, 0, 0), (0, 1, 0), 0.11, 0.035)
        nut_line(g, (x0 + sx * 0.03, y + 0.010, za - 0.03), (x1 - sx * 0.03, y + 0.010, za - 0.03), 4, (0, 1, 0), 0.014)
    # Arka ızgara (havalandırma) ortada, çerçeveli
    zg0, zg1 = Zs(3.70), Zs(3.93)
    y = dy((zg0 + zg1) / 2)
    plate(Drop(g, DOWN), rrect(-0.25, zg1, 0.25, zg0, 0.02), [rrect(-0.22, zg1 + 0.025, 0.22, zg0 - 0.025, 0.01)], y, y + 0.012, 'xz', None, bev=0.002)
    plate(Drop(g, DOWN), rrect(-0.22, zg1 + 0.025, 0.22, zg0 - 0.025, 0.01), [], y + 0.001, y + 0.005, 'xz', 0x2A2C2D, STEEL, pat=P_PERF)
    # Yakıt dolum kapakları
    for sx in (1, -1):
        c = (sx * 0.45, dy(Zs(3.78)), Zs(3.78))
        lathe_o(Drop(g, DOWN), c, 'y', [(0.105, 0.0), (0.105, 0.008), (0.098, 0.012), (0.0, 0.012)], 'prof', None, PAINT, n=24)
        lathe_o(Drop(g, DOWN), (c[0], c[1] + 0.012, c[2]), 'y', [(0.045, 0.0), (0.045, 0.016), (0.040, 0.022), (0.0, 0.024)], 'prof', None, PAINT, n=16)
        with g.lvl(1):
            box(g, (c[0], c[1] + 0.03, c[2]), (0.06, 0.012, 0.012), None, PAINT, bev=0.003)
        nut_ring(g, (c[0], c[1] + 0.012, c[2]), (0, 1, 0), 0.08, 6, 0.012)
        g.oil.append((wpt(g, (c[0], c[1] + 0.02, c[2])), 0.09))


def muffler(g):
    """Sol arka çamurluktaki susturucu (sağ ayna): silindir, delikli koruma kafesi, kelepçeler, gövde yanından gelen S boru,
    geriye ve dışa bakan çıkış borusu."""
    z0, z1 = MUF_Z
    c = (MUF_X, MUF_Y, (z0 + z1) / 2)
    L = z0 - z1
    lathe_o(g, (MUF_X, MUF_Y, z0), 'z', [(0.0, 0.0), (0.05, 0.0), (0.075, -0.012), (MUF_R, -0.035), (MUF_R, -L + 0.035), (0.075, -L + 0.012),
                                          (0.05, -L), (0.0, -L)], 'prof-', MUF_C, PAINT, n=20)
    # Koruma kafesi: alt 70°'si açık delikli sac, iki uçta bilezik
    R = 0.112
    a0, a1 = math.radians(-55), math.radians(235)
    lathe_o(g, (MUF_X, MUF_Y, z0 + 0.01), 'z', [(R, 0.0), (R, -L - 0.02)], 'rad', None, PAINT, n=26, pat=P_PERF, a0=a0, a1=a1)
    lathe_o(g, (MUF_X, MUF_Y, z0 + 0.01), 'z', [(R - 0.003, -L - 0.02), (R - 0.003, 0.0)], 'rad-', None, PAINT, n=26, pat=P_PERF, a0=a0, a1=a1,
            lvl=1)
    for zz in (z0 + 0.01, z1 - 0.01):
        torus(g, (MUF_X, MUF_Y, zz), 'z', R, 0.006, None, PAINT, n=24, m=6, a0=a0, a1=a1)
    with g.lvl(1):
        for zz in (z0 - 0.12, z1 + 0.12):
            torus(g, (MUF_X, MUF_Y, zz), 'z', R + 0.004, 0.005, None, PAINT, n=24, m=6, a0=a0, a1=a1)
            for sx in (-1, 1):
                p = Vector((MUF_X + sx * 0.098, FENDER_Y + 0.004, zz))
                box(g, tuple(p + Vector((0, 0.02, 0))), (0.022, 0.04, 0.03), None, PAINT, bev=0.003)
    # S boru: güverte yanından çıkar, dışa ve geriye kıvrılıp susturucunun önüne girer
    pts = [Vector((HULL_X - 0.02, 0.985, Zs(3.02))), Vector((HULL_X + 0.05, 0.995, Zs(3.04))), Vector((HULL_X + 0.15, 1.02, Zs(3.09))),
           Vector((MUF_X - 0.03, 1.035, Zs(3.15))), Vector((MUF_X, MUF_Y, z0 + 0.02))]
    tube(g, pts, 0.030, MUF_C, PAINT, n=10, caps=False)
    lathe_o(g, (HULL_X - 0.005, 0.985, Zs(3.02)), 'x', [(0.045, 0.0), (0.045, 0.012)], 'rad', None, PAINT, n=12)
    # Çıkış borusu
    q = [Vector((MUF_X, MUF_Y, z1 + 0.01)), Vector((MUF_X + 0.02, MUF_Y - 0.01, z1 - 0.08)), Vector((MUF_X + 0.07, MUF_Y - 0.03, z1 - 0.16))]
    tube(g, q, 0.026, MUF_C, PAINT, n=10, caps=False)
    d = (q[2] - q[1]).normalized()
    _pipe_mouth(g, q[2], 0.026, d)
    EXHAUST_OUT.append((wpt(g, tuple(q[2])), tuple(g.wdir(tuple(d))), 0.026))


def _pipe_mouth(g, c, R, d, n=12, t=0.004, depth=0.06):
    """Boru ağzı: et kalınlığı halkası ve içe doğru kararan iç yüz."""
    M = Matrix.Translation(c) @ look_m(d)
    with g.at(M):
        lathe_o(g, (0, 0, 0), 'z', [(R, 0.0), (R - t, 0.0)], 'ax+', MUF_C, PAINT, n=n)
        lathe_o(g, (0, 0, 0), 'z', [(R - t, 0.0), (R - t, -depth)], 'rad-', SOOT_C, EARTH, n=n)


def look_m(d):
    d = Vector(d).normalized()
    up = Vector((0, 1, 0)) if abs(d.y) < 0.9 else Vector((1, 0, 0))
    x = up.cross(d).normalized()
    y = d.cross(x).normalized()
    M = Matrix.Identity(4)
    for r_ in range(3):
        M[r_][0], M[r_][1], M[r_][2] = x[r_], y[r_], d[r_]
    return M


def u_handle(g, c, along, up, w, h, r=0.008, col=None, cls=PAINT, lvl=1):
    a, u = Vector(along).normalized(), Vector(up).normalized()
    C = Vector(c)
    pts = [C - a * w / 2, C - a * w / 2 + u * h, C + a * w / 2 + u * h, C + a * w / 2]
    with g.lvl(lvl):
        tube(g, pts, r, col, cls, n=6)


def headlight(g, c, hood=True, lvl=0):
    """Far: gövde (kase), cam, karartma başlığı (kapalı yarık), ayak ve kablo."""
    x, y, z = c
    with g.lvl(lvl):
        lathe_o(g, (x, y, z), 'z', [(0.0, -0.09), (0.045, -0.085), (0.075, -0.055), (0.085, -0.02), (0.085, 0.0)], 'prof', None, PAINT, n=18)
        lathe_o(g, (x, y, z), 'z', [(0.085, 0.0), (0.078, 0.006)], 'prof', BRIGHT_C, BRIGHT, n=18)
        disc(g, (x, y, z + 0.004), 'z', 0.078, LENS_C, GLASS, n=18)
        if hood:
            lathe_o(g, (x, y, z + 0.006), 'z', [(0.088, 0.0), (0.088, 0.03), (0.0, 0.034)], 'prof', None, PAINT, n=18)
            box(g, (x, y - 0.012, z + 0.0405), (0.07, 0.008, 0.002), WIN_C, BLACK)
        cylp(g, (x, y - 0.06, z - 0.05), (x, y - 0.14, z - 0.05), 0.012, None, PAINT, n=8)
    with g.lvl(max(lvl, 1)):
        cable(g, (x + 0.03, y - 0.06, z - 0.08), (x + 0.03, y - 0.14, z - 0.15), 0.02, 0.005, BLACK_C, RUBBER, n=5, steps=5)


def notek(g, c):
    """Notek karartma farı (1941'den, sol çamurlukta): eğik gövde, alt yarık, ayak."""
    x, y, z = c
    with g.lvl(1):
        cylp(g, (x, y, z), (x, y + 0.08, z), 0.012, None, PAINT, n=8)
        lathe_o(g, (x, y + 0.13, z), 'z', [(0.0, -0.05), (0.045, -0.04), (0.055, 0.0), (0.050, 0.03), (0.0, 0.035)], 'prof', None, PAINT, n=14)
        box(g, (x, y + 0.105, z + 0.034), (0.05, 0.008, 0.006), 0x6F5A2A, GLASS)


def nose(g):
    """Burun: iki çeki kulağı (pimli), plaka yuvası (numarasız), ön üst levhanın ortasında ayaklı far, burun kapağının
    menteşeleri."""
    for sx in (1, -1):
        x = sx * 0.31
        c = (x, 0.585, Zs(0.085))
        with g.at(Tr(*c)):
            # kulak: dikey levha (z, y), deliği yanlamasına
            plate(Drop(g, (0, 0, -1)), rrect(0.0, -0.07, 0.09, 0.05, 0.02), [circle(0.050, -0.025, 0.018, 12)], -0.02, 0.02, 'zy', None, bev=0.004)
        with g.lvl(1):
            cyl(g, (x, 0.56, Zs(0.085) + 0.050), 0.012, 0.11, 'x', BRIGHT_C, BRIGHT, n=8)
            for sx_ in (1, -1):
                cyl(g, (x + sx_ * 0.056, 0.56, Zs(0.085) + 0.050), 0.019, 0.008, 'x', STEEL_C, STEEL, n=10)
    # Plaka yuvası (numarasız): burnun alt levhasının önünde, çerçeveli
    with g.lvl(1):
        box(Drop(g, (0, 0, -1)), (0.0, 0.50, Zs(0.09) + 0.006), (0.34, 0.11, 0.012), bev=0.003)
        nut_line(g, (-0.15, 0.50, Zs(0.09) + 0.012), (0.15, 0.50, Zs(0.09) + 0.012), 2, (0, 0, 1), 0.012)
    # Burun kapağı (fren muayene kapağı): burun levhasının üstünde, iki menteşe, iki tutamak
    ny = Vector((0.0, 1.0, -(GL_Y0 - 0.62) / (Zs(0.09) - Zs(GL_S0)))).normalized()
    s0, s1 = 0.14, 0.42
    for (xa, xb) in ((-0.56, -0.04), (0.04, 0.56)):
        P = []
        for (xx, ss) in ((xa, s1), (xb, s1), (xb, s0), (xa, s0)):
            yy = 0.62 + (ss - 0.09) * (GL_Y0 - 0.62) / (GL_S0 - 0.09)
            P.append((xx, yy + 0.002, Zs(ss)))
        slab(g, P, ny, 0.010)
        with g.lvl(1):
            hinge(g, ((xa + xb) / 2, 0.62 + (s1 + 0.02 - 0.09) * (GL_Y0 - 0.62) / (GL_S0 - 0.09) + 0.01, Zs(s1 + 0.02)), 'x', 0.010, 0.18, knuckles=3)
            yy = 0.62 + (s0 + 0.06 - 0.09) * (GL_Y0 - 0.62) / (GL_S0 - 0.09)
            u_handle(g, ((xa + xb) / 2, yy + 0.012, Zs(s0 + 0.06)), (1, 0, 0), tuple(ny), 0.10, 0.03)
    # Ön üst levhanın ortasında ayaklı far (r_15, r_19)
    zc = Zs(1.04)
    yc = glacis_y(zc)
    cylp(g, (0.0, yc, zc), (0.0, yc + 0.17, zc + 0.02), 0.016, None, PAINT, n=10)
    lathe_o(Drop(g, DOWN), (0.0, yc, zc), 'y', [(0.05, 0.0), (0.05, 0.01), (0.03, 0.02), (0.0, 0.02)], 'prof', None, PAINT, n=12)
    headlight(g, (0.0, yc + 0.21, zc + 0.05), hood=True)


def glacis_stowage(g):
    """Ön üst levhada yedek baklalar (12, levhanın eninde yan yana; tırnaklı yüz dışa, kılavuz dişi levhaya) ve onları tutan
    çubuk; üstlerine gevşekçe atılmış çeki halatı (r_02, r_04)."""
    pins, pitch = track_pins()
    zc = Zs(0.74)
    nrm = Vector((0.0, 1.0, GL_T)).normalized()       # ön üst levhanın normali (yukarı ve öne)
    up_s = Vector((0.0, -GL_T, 1.0)).normalized()     # levha boyunca öne-aşağı
    n_l = 12
    for k in range(n_l):
        x = (k - (n_l - 1) / 2) * (pitch + 0.004)
        c = Vector((x, glacis_y(zc), zc))
        ex, ey = up_s, Vector((1.0, 0.0, 0.0))
        ez = ex.cross(ey).normalized()
        if ez.dot(nrm) < 0:
            ey = -ey
            ez = -ez
        M = Matrix.Identity(4)
        for r_ in range(3):
            M[r_][0], M[r_][1], M[r_][2] = ex[r_], ey[r_], ez[r_]
        M = Matrix.Translation(c + nrm * (T_IN + HORN[0] - 0.003)) @ M
        spare_link(g, M, pitch, lvl=1)
    # Tutma çubuğu (baklaların dış yüzünün üstünden) ve iki ucunda levhaya kaynaklı kulak
    h_out = T_IN + HORN[0] - 0.003 + T_OUT + GROUSER
    a = Vector((-0.60, glacis_y(zc), zc)) + nrm * (h_out + 0.010)
    b = Vector((0.60, glacis_y(zc), zc)) + nrm * (h_out + 0.010)
    with g.lvl(1):
        cylp(g, tuple(a), tuple(b), 0.009, BRIGHT_C, BRIGHT, n=8)
        for p in (a, b):
            q0 = Vector((p.x, glacis_y(zc), zc))
            sweep(Drop(g, DOWN, th=0.9), [q0 - nrm * 0.004, p + nrm * 0.012], [(-0.03, -0.006), (0.03, -0.006), (0.03, 0.006), (-0.03, 0.006)],
                  None, PAINT, up=(1, 0, 0))
    # Çeki halatı: baklaların üstünde iki gevşek tur, uçlarda göz (sol uç çamurluğa sarkar)
    with g.lvl(1):
        pts = []
        N = 60
        for k in range(N + 1):
            t = k / N
            a_ = 2 * math.pi * 1.85 * t + 0.4
            x = 0.50 * math.cos(a_) * (0.85 + 0.15 * t)
            z = zc + 0.075 * math.sin(a_) + 0.03 * math.sin(3.1 * a_)
            pts.append(Vector((x, glacis_y(z), z)) + nrm * (h_out + 0.028 + 0.006 * math.sin(5 * a_)))
        tube(g, pts, 0.011, CABLE_C, STEEL, n=6)
        for p_, d_ in ((pts[0], pts[0] - pts[2]), (pts[-1], pts[-1] - pts[-3])):
            d_ = d_.normalized()
            torus(g, tuple(p_ + d_ * 0.04), tuple(nrm), 0.032, 0.010, CABLE_C, STEEL, n=12, m=5)


def fender_tools(g):
    """Ön çamurluklardaki teçhizat (r_18; ön levhanın önünde: çamurluğun geri kalanı savaş tabanının ve yere indirilmiş yan
    levhaların altında). Solda yangın söndürücü (kelepçeli) ve ahşap saplı kazma, sağda kriko."""
    yt = FENDER_Y
    # Yangın söndürücü (sol, dış yanda, boyuna yatık)
    c = Vector((0.925, yt + 0.068, Zs(0.98)))
    cylp(g, tuple(c + Vector((0, 0, 0.20))), tuple(c - Vector((0, 0, 0.20))), 0.055, RED_C, PAINT, n=14)
    with g.lvl(1):
        lathe_o(g, tuple(c + Vector((0, 0, 0.20))), 'z', [(0.055, 0.0), (0.03, 0.03), (0.02, 0.06), (0.0, 0.065)], 'prof', BRIGHT_C, BRIGHT, n=12)
        disc(g, tuple(c - Vector((0, 0, 0.20))), 'z', 0.055, RED_C, PAINT, n=14, out=False)
        for dz in (-0.12, 0.12):
            torus(g, tuple(c + Vector((0, 0, dz))), 'z', 0.058, 0.006, STEEL_C, STEEL, n=14, m=5, a0=math.radians(-25), a1=math.radians(205))
            box(Drop(g, DOWN), tuple(c + Vector((0, -0.060, dz))), (0.13, 0.010, 0.03), None, PAINT, bev=0.002)
    # Kazma (sol, iç yanda): ahşap sap boyuna, çelik baş enine; iki kelepçe
    with g.lvl(1):
        x, z0, z1 = 0.735, Zs(0.48), Zs(1.22)
        cylp(g, (x, yt + 0.020, z0), (x, yt + 0.020, z1), 0.017, WOOD2_C, WOOD, n=8, r2=0.014)
        cylp(g, (x - 0.06, yt + 0.022, z0 - 0.02), (x + 0.085, yt + 0.022, z0 - 0.02), 0.016, STEEL_C, STEEL, n=6, r2=0.007)
        cylp(g, (x - 0.06, yt + 0.022, z0 - 0.02), (x - 0.10, yt + 0.022, z0 - 0.02), 0.016, STEEL_C, STEEL, n=6, r2=0.010)
        for zz in (z0 - 0.10, z1 + 0.12):
            box(Drop(g, DOWN), (x, yt + 0.021, zz), (0.05, 0.042, 0.022), None, PAINT, bev=0.003)
    # Kriko (sağ, boyuna, kelepçeli)
    c = Vector((-0.80, yt + 0.052, Zs(0.98)))
    cylp(g, tuple(c + Vector((0, 0, 0.16))), tuple(c - Vector((0, 0, 0.16))), 0.046, None, PAINT, n=12)
    with g.lvl(1):
        cylp(g, tuple(c + Vector((0, 0, 0.16))), tuple(c + Vector((0, 0, 0.23))), 0.02, BRIGHT_C, BRIGHT, n=8)
        box(g, tuple(c - Vector((0, 0.02, 0.19))), (0.13, 0.025, 0.06), None, PAINT, bev=0.004)
        for dz in (-0.09, 0.09):
            torus(g, tuple(c + Vector((0, 0, dz))), 'z', 0.049, 0.006, STEEL_C, STEEL, n=12, m=5, a0=math.radians(-25), a1=math.radians(205))
            box(Drop(g, DOWN), tuple(c + Vector((0, -0.050, dz))), (0.12, 0.010, 0.03), None, PAINT, bev=0.002)


def lights(g):
    """Farlar: sol çamurlukta Notek (1941), sağ çamurlukta karartma başlıklı far; arkada solda stop lambası."""
    headlight(g, (-0.86, FENDER_Y + 0.17, Zs(0.55)), hood=True)
    cylp(g, (-0.86, FENDER_Y, Zs(0.60)), (-0.86, FENDER_Y + 0.08, Zs(0.60)), 0.014, None, PAINT, n=8)
    lathe_o(Drop(g, DOWN), (-0.86, FENDER_Y, Zs(0.60)), 'y', [(0.04, 0.0), (0.04, 0.008), (0.0, 0.01)], 'prof', None, PAINT, n=10)
    notek(g, (0.86, FENDER_Y, Zs(0.56)))
    # Stop lambası (arka levhanın solunda)
    with g.lvl(1):
        box(Drop(g, (0, 0, 1)), (0.48, 0.88, Z_REAR - 0.04), (0.10, 0.07, 0.08), None, PAINT, bev=0.006)
        box(g, (0.48, 0.88, Z_REAR - 0.081), (0.07, 0.04, 0.004), RED_C, GLASS)


def rear(g):
    """Arka levha: ortada çeki kancası (pimli), iki çeki kulağı, cıvatalı muayene kapağı, kapaklar arasında dikiş."""
    zr = Z_REAR
    # Çeki kancası (Sd.Ah. 51 römorku için; römork modellenmedi)
    box(Drop(g, (0, 0, 1)), (0.0, 0.62, zr - 0.04), (0.16, 0.12, 0.08), None, PAINT, bev=0.008)
    with g.lvl(1):
        lathe_o(g, (0.0, 0.62, zr - 0.08), 'z', [(0.0, 0.0), (0.035, 0.0), (0.035, -0.06), (0.0, -0.07)], 'prof-', None, PAINT, n=12)
        torus(g, (0.0, 0.62, zr - 0.16), 'y', 0.04, 0.012, STEEL_C, STEEL, n=12, m=6)
        cylp(g, (0.0, 0.70, zr - 0.15), (0.0, 0.55, zr - 0.15), 0.008, BRIGHT_C, BRIGHT, n=6)
    for sx in (1, -1):
        with g.at(Tr(sx * 0.42, 0.62, zr)):
            plate(Drop(g, (0, 0, 1)), rrect(-0.08, -0.06, 0.0, 0.05, 0.02), [circle(-0.045, -0.02, 0.017, 12)], -0.02, 0.02, 'zy', None, bev=0.004)
    # Muayene kapağı
    plate(Drop(g, (0, 0, 1)), rrect(-0.30, 0.68, 0.30, 0.90, 0.03), [], zr - 0.008, zr, 'xy', None, bev=0.002)
    nut_line(g, (-0.27, 0.70, zr - 0.008), (0.27, 0.70, zr - 0.008), 5, (0, 0, -1), 0.014)
    nut_line(g, (-0.27, 0.88, zr - 0.008), (0.27, 0.88, zr - 0.008), 5, (0, 0, -1), 0.014)
    REAR_SOOT.extend([(0.93, 0.93, 0.11, 0.40, 0.75), (-0.93, 0.93, 0.11, 0.40, 0.75)])     # arka çamurluk kanatları (çıkış boruları)


def hull(g):
    """Bütün gövde (base parçasının içinde çağrılır)."""
    TRACK_LINKS.clear()
    EXHAUST_OUT.clear()
    REAR_SOOT.clear()
    hull_body(g)
    hull_welds(g)
    front_plate(g)
    floor_deck(g)
    side_plates(g)
    engine_deck(g)
    rear(g)
    nose(g)
    glacis_stowage(g)
    lights(g)
    for sx in (1, -1):
        with g.at(Sc(sx, 1, 1)):
            fender(g)
            running_gear(g)
            muffler(g)
    fender_tools(g)


MUD_WET = 0x4A3B2B       # yaş balçık
MUD_DRY = 0x86704F       # kurumuş çamur (açık kahve)
MUD_MID = 0x66543F       # yürüyüş takımında yarı kuru çamur
DUST_C = 0x988A70
GRIME_C = 0x3A3127       # alt gövdenin yağlı kiri
SOOT_C = 0x17150F
PRIMER_C = 0x5C3A2E      # RAL 8012 astar (kopmuş Zimmerit'in altı)
RUST_C = 0x6B3B1F
CROSS_K = 0x1E1E1C       # Balkenkreuz siyahı
CROSS_W = 0xD8D6CC       # beyaz kenar (kirli beyaz)
ZIM_RAW = 0xA49B84       # kırık Zimmerit kenarı (boyasız macun)


def _ss(e0, e1, v):
    t = np.clip((v - e0) / (e1 - e0), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def _hash(a, b=0.0):
    v = np.sin(np.asarray(a, np.float64) * 12.9898 + np.asarray(b, np.float64) * 78.233 + 0.31) * 43758.5453
    return (v - np.floor(v)).astype(np.float32)


class Paint:
    """Paint kancasının ortak katmanları: P'nin dizilerinin düz görünüşleri ve dizin listeleriyle çalışır. Renk (C), kabartma
    (H) ve parlaklık (GL) yerinde yazılır; sınıf set_cls ile P.cls'e yerinde (toplar.py kancadan sonra kendi cls dizisini
    okur)."""

    def __init__(self, P):
        for k in ('C', 'H', 'GL'):
            a = getattr(P, k)
            if not a.flags['C_CONTIGUOUS']:
                setattr(P, k, np.ascontiguousarray(a))
        self.P = P
        self.T = P.cover.shape
        self.C = P.C.reshape(-1, 3)
        self.H = P.H.reshape(-1)
        self.GL = P.GL.reshape(-1)
        self.cls = np.array(P.cls).reshape(-1)
        self.cover = np.asarray(P.cover).reshape(-1)
        self.pid = np.asarray(P.pid).reshape(-1)
        self.pat = np.asarray(P.pat).reshape(-1)
        self.x, self.y, self.z = (np.asarray(a, np.float32).reshape(-1) for a in (P.x, P.y, P.z))
        self.nx, self.ny, self.nz = (np.asarray(a, np.float32).reshape(-1) for a in (P.nx, P.ny, P.nz))
        self.hi = np.asarray(P.hi, np.float32).reshape(-1)
        self.AO = np.asarray(P.AO, np.float32).reshape(-1)
        self.AOS = np.asarray(P.AOS, np.float32).reshape(-1)
        self.s = self.C.sum(-1).copy()
        self.ch = self.C / np.maximum(self.s, 1e-7)[:, None]

    # ---- yardımcılar
    def lin(self, h):
        return np.asarray(self.P.lin_hex(h), np.float32)

    def mark(self, h, tol=0.004, cls=None):
        """Yüz rengi h olan dokular (ton eşleşmesi: desen çarpanları tonu değiştirmez)."""
        t = self.lin(h)
        t = t / float(t.sum())
        m = self.cover & (np.abs(self.ch - t).max(-1) < tol)
        if cls is not None:
            m &= self.cls == cls
        return m

    def part(self, *names):
        m = np.zeros(self.cover.shape, bool)
        for n in names:
            if n in self.P.PID:
                m |= self.pid == self.P.PID[n]
        return m & self.cover

    def kf(self, ii, h):
        """Desen çarpanı (baklava sacın parlayan sırtı gibi): dokunun parlaklığının işaret renginkine oranı."""
        return (self.s[ii] / float(self.lin(h).sum())).astype(np.float32)

    def nz_(self, ii, f, o=(0.0, 0.0, 0.0), oct=3, fy=None):
        fy = f if fy is None else fy
        return np.asarray(self.P.fbm(self.x[ii] * f + o[0], self.y[ii] * fy + o[1], self.z[ii] * f + o[2], oct), np.float32)

    def mixc(self, ii, col, a):
        if not len(ii):
            return
        a = np.clip(np.asarray(a, np.float32), 0, 1)
        a = a[:, None] if a.ndim else a
        self.C[ii] = self.C[ii] * (1 - a) + np.asarray(col, np.float32) * a

    def set_cls(self, ii, c):
        if len(ii):
            self.P.cls[np.unravel_index(ii, self.T)] = c
            self.cls[ii] = c

    def set_ao(self, ii, ao, aos):
        """Ortam gölgesini yerinde yazar (koşucunun dizileri: sonraki eskitme ve _aos dokusu bunları okur)."""
        if len(ii):
            k = np.unravel_index(ii, self.T)
            self.P.AO[k] = ao
            self.P.AOS[k] = aos
            self.AO[ii] = ao
            self.AOS[ii] = aos

    # ---- kamuflaj

    def cross(self, ii, c, n, span, up=(0.0, 1.0, 0.0), arm=0.25, white=0.07, seed=0.0):
        """Balkenkreuz (1940–41 biçimi: geniş beyaz kenar): siyah haç, kollarının kenarında beyaz L şeritler, kol uçları açık; şablon kenarı hafif
        düzensiz, yer yer aşınmış. c merkez, n yüzey normali, span haçın boyu."""
        c = np.asarray(c, np.float32)
        n = np.asarray(n, np.float32)
        n = n / np.linalg.norm(n)
        u = np.asarray(up, np.float32)
        u = u - n * float(u.dot(n))
        u = u / np.linalg.norm(u)
        sd = np.cross(u, n)
        dx, dy, dz = self.x[ii] - c[0], self.y[ii] - c[1], self.z[ii] - c[2]
        off = dx * n[0] + dy * n[1] + dz * n[2]
        U = dx * sd[0] + dy * sd[1] + dz * sd[2]
        V = dx * u[0] + dy * u[1] + dz * u[2]
        fac = self.nx[ii] * n[0] + self.ny[ii] * n[1] + self.nz[ii] * n[2]
        h = span / 2
        m = (np.abs(off) < 0.04) & (fac > 0.8) & (np.abs(U) < h + 0.01) & (np.abs(V) < h + 0.01)
        jj = ii[m]
        if not len(jj):
            return 0
        U, V = U[m], V[m]
        e = 0.005 * (self.nz_(jj, 70.0, (1.0 + seed, 2.0, 3.0), 2) - 0.5)
        aU, aV = np.abs(U) + e, np.abs(V) - e
        w = arm * span / 2
        ws = white * span
        blk = ((aU <= h) & (aV <= w)) | ((aV <= h) & (aU <= w))
        wht = ~blk & (((aV <= w + ws) & (aU <= h)) | ((aU <= w + ws) & (aV <= h)))
        wr = self.nz_(jj, 24.0, (3.0 + seed, 1.0, 7.0), 3)
        kk = jj[blk & (wr < 0.80)]
        self.mixc(kk, self.lin(CROSS_K)[None] * (0.9 + 0.2 * self.hi[kk])[:, None], 0.96)
        ww = jj[wht & (wr < 0.74)]
        self.mixc(ww, self.lin(CROSS_W)[None] * (0.88 + 0.16 * self.hi[ww])[:, None], 0.93)
        return len(kk) + len(ww)

    # ---- palet
    def tracks(self, ii, mudk=1.0, seed=0.0):
        """Palet baklaları: dokular en yakın baklanın çerçevesinde (a enine, s boyuna, b dışa). Paslı manganlı çelik; tırnak
        uçları, kılavuz dişinin yanları ve pim başları parlamış; pencereler ve ek yerleri koyu; girintilerde çamur (alt kolda
        yaş, üst kolda kuru); iç yüzde tekerlerin yolu düzgün koyu çelik. Yedek baklalar paslı ve tozlu, yer yer boya sıçramış."""
        if not TRACK_LINKS or not len(ii):
            return
        O = np.array([l_[0] for l_ in TRACK_LINKS], np.float32)
        EX = np.array([l_[1] for l_ in TRACK_LINKS], np.float32)
        EY = np.array([l_[2] for l_ in TRACK_LINKS], np.float32)
        EZ = np.array([l_[3] for l_ in TRACK_LINKS], np.float32)
        LL = np.array([l_[4] for l_ in TRACK_LINKS], np.float32)
        SP = np.array([l_[5] == 'spare' for l_ in TRACK_LINKS])
        p = np.stack([self.x[ii], self.y[ii], self.z[ii]], -1).astype(np.float32)
        idx = np.empty(len(ii), np.int64)
        o2 = (O * O).sum(-1)
        for c0 in range(0, len(ii), 40000):
            q_ = p[c0:c0 + 40000]
            d2 = (q_ * q_).sum(-1)[:, None] + o2[None, :] - 2.0 * (q_ @ O.T)
            idx[c0:c0 + 40000] = np.argmin(d2, 1)
        dp = p - O[idx]
        a = (dp * EX[idx]).sum(-1)
        s = (dp * EY[idx]).sum(-1)
        b = (dp * EZ[idx]).sum(-1)
        aa, sa, L2 = np.abs(a), np.abs(s), LL[idx] / 2
        spare = SP[idx]
        Ly = O[idx, 1]
        G = GROUSER
        outer = b > T_OUT - 0.002
        horn = b < -T_IN - 0.003
        inner = ~horn & (b < -T_IN + 0.003)
        side = aa > TRACK_W / 2 - 0.0015
        pinh = aa > TRACK_W / 2 + 0.0012
        tops = outer & (b > T_OUT + 0.62 * G)
        rec = outer & (b < T_OUT + 0.3 * G) & ~side
        win = (outer | inner) & (aa > 0.025) & (aa < 0.060) & (sa < 0.020)
        gap = (sa > L2 - 0.0028) & ~horn & ~pinh
        lugd = np.minimum(np.minimum(np.abs(aa - 0.025), np.abs(aa - 0.052)), np.abs(aa - 0.111))
        lug = (sa > L2 - 0.017) & (outer | side) & (lugd < 0.0025)
        path = inner & (aa > 0.033) & (aa < 0.092)
        rn = self.nz_(ii, 9.0, (1.0 + seed, 4.0, 2.0), 3)
        fn = self.nz_(ii, 31.0, (5.0, 1.0 + seed, 8.0), 2)
        ru = 0.10 + 0.50 * rn
        col = self.lin(0x36302B)[None] * (1 - ru)[:, None] + self.lin(0x5C4230)[None] * ru[:, None]
        col *= (0.82 + 0.36 * self.hi[ii])[:, None]
        pol = np.clip(0.45 + 0.6 * (fn - 0.5) + 0.35, 0, 1)
        bright = (tops & ~spare) | (horn & ~spare & (rn < 0.62)) | (pinh & (fn > 0.45))
        col = np.where(bright[:, None], col * (1 - 0.75 * pol)[:, None] + self.lin(0x8C8882)[None] * (0.75 * pol)[:, None], col)
        col = np.where(path[:, None], col * 0.35 + self.lin(0x45403A)[None] * 0.65, col)
        col = np.where(win[:, None], self.lin(0x120F0C)[None] * np.ones((len(ii), 1), np.float32), col)
        col = np.where((gap | lug)[:, None], col * 0.42, col)
        # Çamur (yürüyen palette): girintiler, pencereler, yanlar, iç yüzün kenarları; alt kolda yaş, üst kolda kuru
        low = Ly < 0.12
        up_ = Ly > 0.60
        fac = np.where(low, 1.0, np.where(up_, 0.72, 0.85)) * mudk
        mn = self.nz_(ii, 5.0, (2.0, 7.0 + seed, 3.0), 3)
        amt = (0.95 * rec + 0.55 * (win & outer) + 0.55 * side + 0.7 * (inner & (aa > 0.096)) + 0.22 * outer + 0.15 * horn)
        amt = amt * (0.45 + 0.75 * mn) * fac * ~spare
        wet = np.where(low, 0.85, np.where(up_, 0.15, 0.45)).astype(np.float32)
        mcol = self.lin(MUD_DRY)[None] * (1 - wet)[:, None] + self.lin(MUD_WET)[None] * wet[:, None]
        mcol = mcol * (0.82 + 0.36 * fn)[:, None]
        ma = np.clip(1.15 * amt, 0, 0.95)
        col = col * (1 - ma)[:, None] + mcol * ma[:, None]
        # Yedek baklalar: toz ve yer yer Dunkelgelb sıçraması
        dn = self.nz_(ii, 4.0, (9.0, 2.0 + seed, 4.0), 3)
        ov = np.where(spare & (outer | side), 0.28 * _ss(0.50, 0.76, dn), 0.0).astype(np.float32)   # boyanırken üstüne gelen püskürtme
        col = col * (1 - ov)[:, None] + (self.lin(0x8C7C58)[None] * (0.8 + 0.3 * self.hi[ii])[:, None]) * ov[:, None]
        col = np.where(spare[:, None], col * 0.78 + self.lin(0x887F6B)[None] * 0.22, col)
        # Uzak görünüşün örtüsü (_cover_band): yakında kabartmanın 4 mm altında gizli (pişirmede kapkara); uzakta kabartmanın
        # yerine görünür: kabartmanın dış yüzünün ortalama rengini ve ortam gölgesini alır
        fe = self.nx[ii] * EZ[idx, 0] + self.ny[ii] * EZ[idx, 1] + self.nz[ii] * EZ[idx, 2]
        band = (np.abs(b - (T_OUT - 0.004)) < 0.0013) & (fe > 0.8) & ~spare
        ref = outer & ~spare & ~band & (Ly > 0.5)
        bj = np.flatnonzero(band)
        if len(bj) and ref.any():
            mc = col[ref].mean(0)
            col[bj] = mc[None] * (0.80 + 0.30 * self.hi[ii[bj]] + 0.25 * (rn[bj] - 0.5))[:, None]
            ma[bj] = float(ma[ref].mean())
            self.set_ao(ii[bj], float(self.AO[ii[ref]].mean()), float(self.AOS[ii[ref]].mean()))
        self.C[ii] = col
        self.H[ii] += (0.0004 * (rn - 0.5) + 0.0012 * ma * (mn - 0.3)).astype(np.float32)
        self.GL[ii] += (0.10 * ma * wet + 0.12 * path).astype(np.float32)
        steel = bright & (ma < 0.35) & (pol > 0.45)
        self.set_cls(ii[~steel], EARTH)
        self.set_cls(ii[steel], STEEL)

    # ---- çamur, toz, is
    def gear_mud(self, ii, wheels, k=1.0, seed=0.0):
        """Yürüyüş takımının çamur miktarı (0..1): tekerlerin dış halkasında ve alt yarısında, yere yakın her yüzde."""
        x, y, z = self.x[ii], self.y[ii], self.z[ii]
        ax_ = np.abs(x)
        mw = np.zeros(len(ii), np.float32)
        for (xc, zc, yc, R) in wheels:
            dz, dy = z - zc, y - yc
            r = np.sqrt(dz * dz + dy * dy)
            near = ((np.abs(ax_ - xc) < 0.26) & (r < R * 1.06)).astype(np.float32)
            ring = _ss(0.30 * R, 0.92 * R, r)
            below = np.clip(0.5 - 0.5 * dy / R, 0, 1)
            dish = _ss(0.22 * R, 0.34 * R, r) * (1 - _ss(0.52 * R, 0.64 * R, r))      # göbeğin çevresindeki çanak: çamur birikir
            mw = np.maximum(mw, near * (ring * (0.12 + 0.88 * below ** 1.4) + 0.55 * below ** 1.3 + 0.30 * dish * (0.4 + 0.6 * below)))
        low = _ss(0.64, 0.04, y)
        pn = self.nz_(ii, 4.0, (2.0 + seed, 1.0, 5.0), 3)
        fine = self.nz_(ii, 22.0, (7.0, 3.0 + seed, 1.0), 2)
        amt = np.clip(0.75 * mw + 0.55 * low ** 1.5, 0, 1) * (0.45 + 0.75 * pn) * (0.8 + 0.4 * fine) * k
        return amt.astype(np.float32)

    def apply_mud(self, ii, amt, wet=None, cake=0.62, film=0.16, bump=0.0025, dry=MUD_DRY, wetc=MUD_WET):
        """Çamur: ince tabakada renk karışır, kalın yerde (cake) kabuklu toprak (EARTH: aşınma ve toz almaz, kabartmalı)."""
        if not len(ii):
            return
        y = self.y[ii]
        if wet is None:
            wet = _ss(0.55, 0.05, y)
        wet = np.broadcast_to(np.asarray(wet, np.float32), y.shape)
        mn = self.nz_(ii, 13.0, (4.0, 2.0, 9.0), 2)
        col = self.lin(dry)[None] * (1 - wet)[:, None] + self.lin(wetc)[None] * wet[:, None]
        col = col * (0.82 + 0.36 * mn)[:, None]
        self.mixc(ii, col, 0.85 * _ss(film, cake, amt))
        ck = amt > cake
        jj = ii[ck]
        if len(jj):
            self.C[jj] = col[ck] * (0.9 + 0.2 * self.hi[jj])[:, None]
            self.H[jj] += (bump * (0.4 + 0.6 * mn[ck])).astype(np.float32)
            self.set_cls(jj, EARTH)
            self.GL[jj] += (0.10 * wet[ck]).astype(np.float32)

    def dust(self, ii, k=0.35, top=1.5):
        """Toz: alt gövdede yukarı doğru azalan açık tabaka (dik yüzlerde), yatay yüzlerde birikinti."""
        if not len(ii):
            return
        y, ny = self.y[ii], self.ny[ii]
        side = 1 - np.clip((np.abs(ny) - 0.35) / 0.35, 0, 1)
        dn = self.nz_(ii, 2.6, (3.3, 0.0, 9.1), 3)
        a = k * (side * _ss(top, 0.35, y) * (0.45 + 0.55 * dn) + 0.45 * np.clip((ny - 0.6) / 0.4, 0, 1) * (0.25 + 0.75 * dn))
        self.mixc(ii, self.lin(DUST_C)[None] * (0.85 + 0.3 * self.hi[ii])[:, None], a)
        self.GL[ii] -= (0.5 * a).astype(np.float32)

    def soot(self, ii, c, r, up=1.8, k=0.85, col=SOOT_C, gl=0.3):
        """İs: c çevresinde r yarıçapında, yukarı doğru uzamış (sıcak gaz yükselir)."""
        if not len(ii):
            return
        c = np.asarray(c, np.float32)
        dx, dy, dz = self.x[ii] - c[0], self.y[ii] - c[1], self.z[ii] - c[2]
        dyy = np.where(dy > 0, dy / up, dy * 1.4)
        d = np.sqrt(dx * dx + dyy * dyy + dz * dz)
        a = np.clip(1 - d / r, 0, 1) ** 1.4 * (0.65 + 0.35 * self.nz_(ii, 18.0, (1.0, 5.0, 2.0), 2))
        m = a > 0.01
        jj = ii[m]
        self.mixc(jj, self.lin(col), k * a[m])
        self.GL[jj] -= (gl * a[m]).astype(np.float32)

    def muffler(self, ii, outs=(), seed=0.0):
        """Susturucu ve egzoz boruları: ısıdan yanmış boya (koyu, yer yer küllü gri), ince taneli koyu ve kızıl pas, sıcak
        uçta ve altta is (mat; EARTH). outs: (çıkış noktası, yarıçap); çıkışa yakın yer daha koyu ve islidir."""
        if not len(ii):
            return
        n1 = self.nz_(ii, 7.0, (2.0 + seed, 3.0, 1.0), 3)
        n2 = self.nz_(ii, 24.0, (5.0, 1.0, 4.0 + seed), 2)
        n3 = self.nz_(ii, 55.0, (8.0 + seed, 6.0, 2.0), 2)
        # Isıdan kararmış boya (koyu kahve-siyah), üstünde kızıl pas adaları; pas kabuğu yer yer turuncuya kaçar
        col = self.lin(0x211B17)[None] * (1 - n1)[:, None] + self.lin(0x46301F)[None] * n1[:, None]
        rust = np.clip((n2 - 0.50) / 0.20, 0, 1) * (0.50 + 0.50 * n3)
        col = col * (1 - 0.72 * rust)[:, None] + self.lin(0x66361D)[None] * (0.72 * rust)[:, None]
        hot = np.clip((n3 - 0.70) / 0.12, 0, 1) * rust
        col = col * (1 - 0.5 * hot)[:, None] + self.lin(0x8A4A22)[None] * (0.5 * hot)[:, None]   # taze pas pulu
        ash = np.clip((0.30 - n1) / 0.12, 0, 1) * (n3 > 0.42)
        col = col * (1 - 0.55 * ash)[:, None] + self.lin(0x6A625A)[None] * (0.55 * ash)[:, None]   # küllü yanık boya
        y = self.y[ii]
        sot = 0.45 * _ss(MUF_Y - 0.01, MUF_Y - MUF_R, y)       # Pz I: çamurluktaki susturucunun alt yarısı
        for (o, r) in outs:
            d = np.sqrt((self.x[ii] - o[0]) ** 2 + (y - o[1]) ** 2 + (self.z[ii] - o[2]) ** 2)
            sot = np.maximum(sot, np.clip(1 - d / (r * 11.0), 0, 1) ** 0.7)
        col = col * (1 - 0.8 * sot)[:, None] + self.lin(SOOT_C)[None] * (0.8 * sot)[:, None]
        self.C[ii] = col * (0.92 + 0.16 * self.hi[ii])[:, None]
        self.H[ii] += (0.0007 * (n2 - 0.5) + 0.0004 * rust).astype(np.float32)
        self.set_cls(ii, EARTH)

    def rear_soot(self, ii, srcs, k=1.25, seed=0.0):
        """Arka levhanın isi: susturucunun çıkış ve ek yerlerinden (srcs: x, y, yatay yayılma, düşey boy, güç) yükselen,
        yukarı doğru seyrelen, dikey çizgili is (yağmur ve sıcak gaz)."""
        if not len(ii):
            return
        x, y = self.x[ii], self.y[ii]
        st = self.nz_(ii, 30.0, (seed + 3.0, 0.0, 1.0), 2, fy=2.5)
        st2 = self.nz_(ii, 11.0, (seed + 1.0, 5.0, 3.0), 2, fy=0.9)
        bl_ = self.nz_(ii, 6.0, (seed + 7.0, 2.0, 5.0), 3)
        a = np.zeros(len(ii), np.float32)
        for (sx, sy, wx, hy, kk) in srcs:
            gx = np.exp(-((x - sx) / wx) ** 2)
            gy = np.where(y > sy, np.clip(1 - (y - sy) / hy, 0, 1) ** 1.1, np.clip(1 + (y - sy) / (0.4 * hy), 0, 1))
            a = np.maximum(a, kk * gx * gy)
        a = np.clip(a * k, 0, 1)
        a = 1 - (1 - a) ** 2                                                   # koyu çekirdek, yumuşak kenar
        a = a * (0.55 + 0.45 * st) * (0.80 + 0.35 * st2) * (0.85 + 0.3 * bl_)   # yükselen gazın dikey çizgileri
        m = a > 0.01
        jj = ii[m]
        self.mixc(jj, self.lin(SOOT_C)[None] * (0.9 + 0.3 * self.hi[jj])[:, None], np.clip(a[m], 0, 0.95))
        self.GL[jj] -= (0.3 * a[m]).astype(np.float32)

    def grime(self, ii, top=1.15, k=0.5, seed=0.0):
        """Alt gövdenin yağlı, tozla karışık kiri: yukarı doğru seyrelir, girintide ve altta koyu."""
        if not len(ii):
            return
        y = self.y[ii]
        gn = self.nz_(ii, 3.0, (seed + 1.0, 6.0, 2.0), 3)
        fn = self.nz_(ii, 17.0, (4.0, seed + 2.0, 8.0), 2)
        a = k * _ss(top, 0.30, y) ** 0.8 * (0.55 + 0.45 * gn) * (0.8 + 0.4 * fn) * (1.15 - 0.3 * self.AOS[ii])
        self.mixc(ii, self.lin(GRIME_C)[None] * (0.85 + 0.3 * self.hi[ii])[:, None], np.clip(a, 0, 0.8))
        self.GL[ii] += (0.05 * a).astype(np.float32)

    def spatter(self, ii, k=1.0, top=1.0, f=34.0, seed=0.0):
        """Tekerlerin attığı çamur benekleri (dik yüzlerde, aşağı doğru sıklaşan, keskin kenarlı küçük lekeler)."""
        if not len(ii):
            return
        y = self.y[ii]
        sp = self.nz_(ii, f, (seed + 5.0, 3.0, 9.0), 2)
        cl = self.nz_(ii, 4.0, (seed + 2.0, 8.0, 1.0), 2)
        dens = _ss(top, 0.25, y) * (0.5 + 0.8 * cl) * k
        thr = 0.80 - 0.22 * dens
        m = sp > thr
        jj = ii[m]
        if not len(jj):
            return
        w = np.clip((sp[m] - thr[m]) / 0.05, 0, 1)
        wet = _ss(0.45, 0.15, y[m])
        col = self.lin(MUD_DRY)[None] * (1 - wet)[:, None] + self.lin(MUD_WET)[None] * wet[:, None]
        self.mixc(jj, col * (0.85 + 0.3 * self.hi[jj])[:, None], 0.92 * w)
        self.H[jj] += (0.0009 * w).astype(np.float32)

    def handwear(self, ii, c, r, k=1.0, seed=0.0):
        """El ve ayakla aşınmış boya (kapak kenarı, tutamak, tırmanılan kenar): c çevresinde r içinde kümeler halinde boya
        incelir (açılır), altından astar ve en çok sürtünen yerde çıplak çelik (STEEL: parlak, metal) çıkar."""
        if not len(ii):
            return
        c = np.asarray(c, np.float32)
        d = np.sqrt((self.x[ii] - c[0]) ** 2 + (self.y[ii] - c[1]) ** 2 + (self.z[ii] - c[2]) ** 2)
        a = np.clip(1 - d / r, 0, 1) ** 0.8 * k
        n1 = self.nz_(ii, 30.0, (seed + 1.0, 3.0, 7.0), 3)
        n2 = self.nz_(ii, 75.0, (2.0, seed + 5.0, 1.0), 2)
        w = a * (0.40 + 0.80 * n1) * (0.8 + 0.4 * n2)
        thin = (w > 0.30) & (w <= 0.72)
        prim = (w > 0.72) & (w <= 0.86)
        bare = w > 0.86
        jt = ii[thin]
        self.C[jt] = self.C[jt] * (1.0 + 0.10 * np.clip((w[thin] - 0.30) / 0.4, 0, 1))[:, None]
        self.GL[jt] += 0.06
        jp = ii[prim]
        self.mixc(jp, self.lin(PRIMER_C)[None] * (0.85 + 0.3 * self.hi[jp])[:, None], 0.55)
        jb = ii[bare]
        self.C[jb] = self.lin(0x5E5C58)[None] * (0.8 + 0.4 * self.hi[jb])[:, None]
        self.GL[jb] += 0.2
        self.set_cls(jb, STEEL)

    def walkway(self, ii, k=1.0):
        """Ayak basılan yerler (baklava sac üstü): boya incelmiş ve aşınmış, sırtlarda çıplak çelik parıltısı."""
        if not len(ii):
            return
        wn = self.nz_(ii, 3.5, (1.0, 8.0, 3.0), 3)
        a = np.clip((wn - 0.42) / 0.3, 0, 1) * k
        self.C[ii] = self.C[ii] * (1 - 0.28 * a)[:, None] + self.lin(0x6A665E)[None] * (0.28 * a)[:, None]
        self.GL[ii] += (0.18 * a).astype(np.float32)


_N8 = ((-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1))


def _grow(m):
    o = m.copy()
    for s_ in _N8:
        o |= np.roll(m, s_, (0, 1))
    return o


def _fill(src, A, B, region, iters):
    """src dokularının değerini region içinde halka halka (8 komşu ortalaması) yayar; döner (A, B, dolan)."""
    A, B, ok = A.copy(), B.copy(), src.copy()
    todo = region & ~src
    for _ in range(iters):
        if not todo.any():
            break
        w = ok.astype(np.float32)
        a1, b1 = A * w, B * w
        s1, s2, n = np.zeros_like(A), np.zeros_like(A), np.zeros_like(A)
        for s_ in _N8:
            s1 += np.roll(a1, s_, (0, 1))
            s2 += np.roll(b1, s_, (0, 1))
            n += np.roll(w, s_, (0, 1))
        f = todo & (n > 0)
        A[f] = s1[f] / n[f]
        B[f] = s2[f] / n[f]
        ok |= f
        todo &= ~f
    return A, B, ok


def unhide_ao(P, k=4, iters=48):
    """Gizli dokuların ortam gölgesi (fikir aa120.py ve _m3ht.py'den; kod burada ayrı): başka parçanın altında kalan yüz
    pişirmede kapkara çıkar (AO ve kısa menzilli AOS ~0). Uzak görünüşte üstteki düzey 1 parça (alet, menteşe, kapak, ızgara)
    silinince bu kara iz açığa çıkıyordu (lod_ao + fark, 2026-12-23). Görünen dokuya bitişik ilk halka komşu ortalamasını alır
    (temas çizgisi sürer), içerisi gizli bölgeden k+1 doku ötedeki açık yüzden doldurulur, kaynağı olmayan ada nötr değer alır.
    Yerinde (P.AO, P.AOS); boyamadan önce çağrılır. Döner: gizli doku sayısı."""
    AO, AOS, cov = P.AO, P.AOS, np.asarray(P.cover, bool)
    hid = cov & (AOS < 0.06) & (AO < 0.12)
    if not hid.any():
        return 0
    vis = cov & ~hid
    ring = hid & _grow(vis)
    near = hid.copy()
    for _ in range(k + 1):
        near = _grow(near) & cov
    far = cov & ~near
    An, Bn, okn = _fill(vis, AO, AOS, hid, iters)
    Af, Bf, okf = _fill(far, AO, AOS, cov, iters)
    use_f = hid & ~ring & okf
    use_n = hid & ~use_f & okn
    AO[use_f], AOS[use_f] = Af[use_f], Bf[use_f]
    AO[use_n], AOS[use_n] = An[use_n], Bn[use_n]
    rest = hid & ~use_f & ~use_n
    AO[rest], AOS[rest] = 0.72, 0.85
    return int(hid.sum())




# ================================================================ Panzer I gövdesinin kirlenmesi (weather_pz4'ün sırasıyla, bu gövdenin ölçüleri)
def _on_wheels(Q, ii):
    m = np.zeros(len(ii), bool)
    for (xc, zc, yc, R) in wheels_of():
        m |= (np.abs(np.abs(Q.x[ii]) - xc) < 0.15) & ((Q.z[ii] - zc) ** 2 + (Q.y[ii] - yc) ** 2 < (R * 1.04) ** 2)
    return m


def weather_pz1(Q, base_mask, mud=1.0, dust=1.0, seed=0.0):
    """Palet, yürüyüş takımı ve alt gövdede çamur, çamurluk altında kabuk, lastik bandajlarda toz ve çamur, susturucu pası,
    egzoz isi (arka çamurluk kanatları), toz, ayak izleri. base_mask: taban parçasının dokuları."""
    pnt = Q.cls == PAINT
    x, y, z = Q.x, Q.y, Q.z
    trk = base_mask & Q.mark(TRACK_C)
    Q.tracks(np.flatnonzero(trk), mudk=mud, seed=seed)
    mufm = base_mask & Q.mark(MUF_C)
    Q.muffler(np.flatnonzero(mufm), outs=[(o, r) for (o, d, r) in EXHAUST_OUT], seed=seed)
    tyre = base_mask & Q.mark(TYRE_C) & (Q.cls == RUBBER)
    ti = np.flatnonzero(tyre)
    Q.mixc(ti, Q.lin(0x8A857B)[None] * (0.8 + 0.4 * Q.hi[ti])[:, None],
           0.10 + 0.20 * Q.nz_(ti, 6.0, (3.0, 1.0, 2.0), 2) + 0.18 * np.clip(Q.ny[ti], 0, 1))
    rest = base_mask & ~trk & ~mufm & Q.cover
    # Alt gövdenin kiri (yan, burun, arka; çamurluk çizgisinin altı)
    lo = rest & pnt & (y < FENDER_Y + 0.02)
    li = np.flatnonzero(lo & ((np.abs(x) > HULL_X - 0.03) | (z > Zs(0.35)) | (z < Z_REAR + 0.05)))
    onw = _on_wheels(Q, li)
    Q.grime(li[~onw], top=FENDER_Y, k=0.58 * mud, seed=seed)
    Q.grime(li[onw], top=FENDER_Y, k=0.22 * mud, seed=seed + 3.0)
    gi = np.flatnonzero(rest & (y < FENDER_Y + 0.05) & ((np.abs(x) > HULL_X - 0.02) | (y < 0.62)))
    amt = Q.gear_mud(gi, wheels_of(), k=mud, seed=seed)
    Q.apply_mud(gi, amt, film=0.18, cake=0.60, dry=MUD_MID)
    # Lastik bandajların altı: çamur
    tl = np.flatnonzero(tyre & (y < 0.22))
    Q.apply_mud(tl, np.clip(_ss(0.22, 0.02, y[tl]) * (0.4 + 0.8 * Q.nz_(tl, 9.0, (1.0, 5.0, 3.0), 2)), 0, 1) * mud, film=0.25, cake=0.7,
                dry=MUD_MID)
    Q.set_cls(ti, EARTH)
    Q.GL[ti] += 0.06
    # Çamur benekleri: dik yüzlerde (alt gövde, yürüyüş takımı, burun ve arka levha, çamurluk kenarı)
    Q.spatter(np.flatnonzero(rest & (Q.cls == PAINT) & (np.abs(Q.ny) < 0.55) & (y < FENDER_Y + 0.08)), k=mud, top=FENDER_Y + 0.05, seed=seed)
    # Çamurluğun altı: tekerlerin attığı çamur kabuk bağlar
    fu = rest & (Q.ny < -0.5) & (np.abs(x) > HULL_X) & (np.abs(x) < FENDER_X + 0.01) & (y > 0.84) & (y < FENDER_Y + 0.004)
    fi = np.flatnonzero(fu)
    Q.apply_mud(fi, np.clip(0.5 + 0.55 * Q.nz_(fi, 5.0, (4.0, 1.0, 6.0), 3), 0, 1) * mud, wet=0.35)
    # Çamurluk uçları (önde kıvrık kapak, arkada kanat): paletin attığı çamur, uca doğru artan
    fe = rest & (Q.cls == PAINT) & (np.abs(x) > HULL_X + 0.02) & (y > 0.38) & (y < FENDER_Y + 0.05) & ((z > Zs(0.75)) | (z < Zs(3.55)))
    fj = np.flatnonzero(fe)
    ze = np.where(z[fj] > 0, _ss(Zs(0.75), Zs(0.10), z[fj]), _ss(Zs(3.55), Zs(4.00), z[fj]))
    # (ilk pişirmede ön kapakların burnu düz açık kahve bir leke gibiydi: daha az, daha ıslak, kurusu orta ton)
    Q.apply_mud(fj, np.clip(ze * (0.18 + 0.62 * Q.nz_(fj, 6.0, (2.0, 9.0, 4.0), 3)), 0, 0.85) * mud, wet=0.45, dry=MUD_MID)
    # Burnun alt levhası ve çeki kulakları; arka levhanın altı
    for (zm_, sg) in ((Zs(0.32), 1), (Z_REAR + 0.05, -1)):
        no = rest & (Q.cls == PAINT) & (sg * (z - zm_) > 0) & (y < 0.80) & (sg * Q.nz > 0.2)
        nj = np.flatnonzero(no)
        if len(nj):
            na = _ss(0.80, 0.32, y[nj]) * (0.20 + 0.95 * Q.nz_(nj, 5.0, (3.0, 7.0, 1.0 + sg), 3)) + 0.30 * _ss(0.40, 0.62, np.abs(x[nj]))
            Q.apply_mud(nj, np.clip(na, 0, 1) * mud * (1.0 if sg > 0 else 0.7), wet=_ss(0.62, 0.32, y[nj]) * 0.6, dry=MUD_MID)
    # Toz (boyalı yüzler; tekerlerde az)
    di = np.flatnonzero(rest & pnt & (Q.cls == PAINT))
    dw = _on_wheels(Q, di)
    Q.dust(di[~dw], k=0.32 * dust, top=1.15)
    Q.dust(di[dw], k=0.10 * dust, top=1.15)
    # Egzoz isi: arka çamurluk kanatlarında (çıkış borularının önü) ve çıkışın çevresinde
    ri = np.flatnonzero(base_mask & ~mufm & (z < Zs(3.78)) & (np.abs(x) > HULL_X) & (Q.nz < -0.3))
    Q.rear_soot(ri, REAR_SOOT, k=1.0, seed=seed)
    bi = np.flatnonzero(base_mask & ~mufm & (z < Zs(3.45)))
    for (o, d, r) in EXHAUST_OUT:
        c = Vector(o) + Vector(d) * 0.04
        Q.soot(bi, tuple(c), 0.30, up=1.6, k=0.80)
    # Ayak basılan yerler (baklava sac: savaş tabanı, top tablası, çamurluklar)
    wi = np.flatnonzero(base_mask & (Q.pat == P_TREAD) & (Q.ny > 0.8))
    Q.walkway(wi)
