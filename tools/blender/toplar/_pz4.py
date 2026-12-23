# Panzer IV gövdesi ve yürüyüş takımı (2026-12-22): Flakpanzer IV Wirbelwind (wirbelwind), Kugelblitz (kugelblitz) ve
# Ostwind II (ostwind2) bu modülü alır:
#     import os, sys
#     sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
#     import _pz4 as H
# Eksenler aracın: x yan (+x aracın solu), y yukarı, z ileri; yer y=0 paletin tırnak uçları; köken taretin dönüş ekseni.
# Ölçüler CFB Borden'daki Wirbelwind'in yan görünüşünden (borden_7, 272 px/m: 470 mm yürüyüş tekeri, 120 mm palet adımı,
# 3,52 m yer teması), ön ve arka görünüşlerden (perspektif taret ölçüsüyle çözüldü) ve belgelenmiş Pz IV değerlerinden;
# ayrıntı S/arac/cikti/wirbelwind/plan.md.
#   - Alt gövde (tekne) x ±0.945, karın y 0.40; burun levhası, eğik ön üst levha (iki fren kapağı, havalandırma kubbeleri),
#     arka alt levha z −2.125.
#   - Üst gövde (savaş bölmesi) x ±0.99, ön levha 10° yatık, tavan y 1.67 (kule yuvası R 0.80; tavan levhası yuvayı taşımak
#     için yan levhaların 0.15 m gerisine uzanır); motor bölmesi güverte y 1.64, yanlar ±1.12'de dik, altta aşağı bakan eğik
#     levha (soğutma havası aralığı) ±0.975'e iner; arka üst levha eğik.
#   - Palet Kgs 61/400/120: 380 mm bakla (pim 400 mm), 120 mm adım, yanda 99 bakla; düzey 0 sürekli kuşak, 1 tırnak,
#     kılavuz dişi, menteşe boğumları, pencereler; 2 pim başları.
#   - 8 çift yürüyüş tekeri (470 mm, lastik bandajlı, 8 kaburgalı pres disk), 4 yaprak yaylı boji, dönüş makaraları (H: 4 lastik,
#     J: 3 çelik), 20 dişli 8 kollu döküm zincir dişlisi (önde, son tahrik gövdesiyle), avara (G/H: 8 kollu döküm; J: borulu
#     kaynak) eksantrik kolu ve gerdiricisiyle.
#   - Çamurluklar (baklava sac), ön menteşeli kanat, payandalar.
import math
import numpy as np
import bmesh
from mathutils import Vector, Matrix
from mathutils.geometry import tessellate_polygon
from toplar_kit import *

UP, DOWN, FWD, BACK, LEFT, RIGHT = (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1), (1, 0, 0), (-1, 0, 0)

# ---------------------------------------------------------------- renkler (sRGB) ve işaret renkleri (paint kancası tanır)
DGELB = 0xA89668        # RAL 7028 Dunkelgelb (oyunun paleti: structures.ts GUN_PAINT wirbelwind/ostwind2/kugelblitz)
OLIV = 0x4F5838         # RAL 6003 Olivgrün (1944 tonu)
ROTB = 0x5C3B2B         # RAL 8017 Rotbraun
ZIM_C = 0x9E9468        # işaret: zırh levhası (Zimmerit sürülmüşse kancada macun kabartması; kamuflaj her zaman); renk kancada Dunkelgelb olur
INT_C = 0xB09060        # işaret: açık taretin iç yüzleri ve silah düzeni (kamuflajsız Dunkelgelb); renk kancada Dunkelgelb olur
TRACK_C = 0x4A3D30      # işaret: palet baklası (boyasız manganlı çelik, paslı)
TRACKW_C = 0x5D5043     # işaret: paletin sürtünen yüzleri (tırnak, kılavuz dişi ucu: parlamış çelik)
WIN_C = 0x17130F        # bakla penceresi (koyu)
MUF_C = 0x5B4030        # işaret: susturucu ve egzoz borusu (ısıdan yanmış boya, pas)
WOOD2_C = 0x7A6446      # alet sapı
LENS_C = 0xC9CBC4       # far camı
RED_C = 0x8E1C14        # stop camı
TYRE_C = 0x1E1F1F       # lastik bandaj
CABLE_C = 0x3E3A33      # çelik halat (yağlı, paslı)

# ---------------------------------------------------------------- ölçüler (Ausf. H; plan.md)
TRACK_X = 1.225
TRACK_W = 0.38          # bakla eni (pim 0.40)
PIN_L = 0.40
T_IN, T_OUT = 0.0125, 0.0125   # pim çizgisinden levha yüzlerine; tırnak ucu y 0, dış yüz 0.012, pim 0.0245, iç yüz 0.037
GROUSER = 0.012
HORN = (0.068, 0.046, 0.086)    # kılavuz dişi: yükseklik, en, taban boyu
WHEEL_R, WHEEL_Y = 0.235, 0.272
BOGIES = (-1.228, -0.222, 0.789, 1.799)
WHEEL_DZ = 0.248
SPROCKET = (2.636, 0.713)
SPROCKET_TEETH = 20
IDLER = (-2.18, 0.57)
IDLER_R = 0.305
ROLLER_Y, ROLLER_R = 0.90, 0.125
HULL_X = 0.945
SUP_X = 0.99
ENG_X = 1.12
ENG_XB = 0.975
BELLY = 0.40
FENDER_Y = 1.225
FENDER_X = 1.44
FENDER_Z = (-2.25, 2.62)
FLAP = (2.95, 1.12)
ROOF_Y = 1.67
DECK_Y = 1.64
ENG_BEND = 1.44
Z_BULK = -0.75          # üst gövde yan levhalarının arka kenarı
Z_ROOF_REAR = -0.90     # tavan levhasının arka kenarı (kule yuvasını taşır)
Z_REAR = -2.125         # arka alt levha
Z_REAR_TOP = -2.00      # arka üst levhanın üst kenarı
Z_FRONT_TOP = 1.95      # ön levhanın üst kenarı (tavan)
Z_FRONT_BOT = 2.03      # ön levhanın alt kenarı (eğik ön üst levhayla birleşir)
NOSE = [(2.48, BELLY), (2.88, 0.56), (2.78, 1.00)]   # karın ucu, burun levhasının altı (en önde), üstü (12° geriye yatık)
RING_R = 0.80

PROF_TUB = [(Z_REAR, FENDER_Y), (Z_REAR, 0.56), (Z_REAR + 0.20, BELLY)] + NOSE + [(Z_FRONT_BOT, FENDER_Y)]


class Spec:
    """Pz IV gövde seçenekleri.
    ausf: 'H' ya da 'J'. zimmerit: dik/eğik zırh levhalarında macun (fabrikada Eylül 1944'e dek).
    rollers: dönüş makarası sayısı (4 lastik bandajlı ya da 3 çelik). idler: 'cast' (8 kollu döküm) ya da 'tube' (borulu).
    exhaust: 'muffler' (yatay ana susturucu) ya da 'flame' (iki dik alev söndürücü). aux: DKW yardımcı motorun susturucusu.
    drum: sol üst gövde yanındaki yarım davul takıntı (Borden'daki Wirbelwind'de görülür). spare: burundaki yedek bakla sayısı.
    tools: alet düzeni ('wirbelwind', 'kugelblitz', 'ostwind2').
    ring_z: kule ekseninin Pz IV kule yuvasının önündeki uzaklığı (gövde bu kadar geride kurulur; köken kule ekseni). Tavanın
    kule deliği bu eksende (ring_r yarıçaplı). race: 'std' (cıvatalı bilezik) ya da 'narrow' (taretin tabanının altında kalan
    dar bilezik). hatches: 'std' ya da 'corner' (sürücü ve telsizci kapakları tavanın ön köşelerinde 45° döndürülmüş).
    headlight: (x, gövde z'si, ayağın ek boyu). rear_flap: çamurlukların arkasında aşağı eğik uzun kapak."""

    def __init__(self, ausf='H', zimmerit=True, rollers=4, idler='cast', exhaust='muffler', aux=True, drum=False, spare=10,
                 tools='wirbelwind', ring_r=RING_R, vents=True, glacis_links=7, ring_z=0.0, race='std', hatches='std',
                 headlight=(1.17, 2.32, 0.0), rear_flap=False):
        self.ausf, self.zimmerit, self.rollers, self.idler = ausf, zimmerit, rollers, idler
        self.exhaust, self.aux, self.drum, self.spare, self.tools, self.ring_r, self.vents = exhaust, aux, drum, spare, tools, ring_r, vents
        self.glacis_links = glacis_links
        self.ring_z, self.race, self.hatches, self.headlight, self.rear_flap = ring_z, race, hatches, headlight, rear_flap

    @property
    def roller_z(self):
        if self.rollers == 4:
            return (1.71, 0.78, -0.24, -1.26)
        return (1.45, 0.27, -0.92)

    @property
    def steel_rollers(self):
        return self.rollers != 4


# ================================================================ bağlantı elemanları ve yardımcılar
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


def sprocket_pitch_r():
    return 0.12 / (2 * math.sin(math.pi / SPROCKET_TEETH))


WHEELS_Z = sorted(b + d for b in BOGIES for d in (-WHEEL_DZ, WHEEL_DZ))


def track_nodes(spec, idler_z):
    nodes = [((z, WHEEL_Y), WHEEL_R + T_IN, 0.0) for z in WHEELS_Z]
    nodes.append((SPROCKET, sprocket_pitch_r(), 0.003))
    rz = spec.roller_z
    for i, z in enumerate(rz):
        nodes.append(((z, ROLLER_Y), ROLLER_R + T_IN, 0.016 if i < len(rz) - 1 else 0.022))
    nodes.append(((idler_z, IDLER[1]), IDLER_R + T_IN, 0.0))
    return nodes


_PINS = {}


def track_pins(spec, N=99, pitch=0.12):
    """Pim noktaları ve avara z'si: avara (gerdirici) yeri 99 bakla × 120 mm'lik boya göre ayarlanır."""
    key = (spec.rollers,)
    if key in _PINS:
        return _PINS[key]
    iz = IDLER[0]
    for _ in range(40):
        L = loop_len(track_loop(track_nodes(spec, iz)))
        err = L - N * pitch
        if abs(err) < 0.0003:
            break
        iz += err * 0.5
    pts = track_loop(track_nodes(spec, iz))
    pins = resample(pts, N, 0.31)
    print('PZ4 palet: avara z %.3f (ölçü %.3f), çevre %.3f' % (iz, IDLER[0], loop_len(pts)))
    _PINS[key] = (pins, iz)
    return pins, iz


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
    half = [(W2, he), (0.162, he), (0.150, hb), (0.092, hb), (0.080, 0.0), (0.035, 0.0), (0.023, ha)]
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


def spare_link(g, M, lvl=1):
    """Yedek bakla: M bakla çerçevesi (x enine, y boyuna, z dış yüz = tırnaklı yüz); kuşakla aynı kesit (iki ucu kapalı),
    iki uçta menteşe boğumları, iç yüzde kılavuz dişi."""
    L = 0.12
    # Kuşak kurucusunun (x, y, z) = (a, b yönü, boyuna) → bakla çerçevesi (x, z, y): p (z, y) = (boyuna, 0), normal +y → +z
    S = Matrix(((1, 0, 0, 0), (0, 0, 1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
    p0, p1 = Vector((L / 2, 0.0)), Vector((-L / 2, 0.0))   # u = −z → nn = (u.y, −u.x) = (0, +1): b yönü +y
    nn = Vector((0.0, 1.0))
    with g.at(M @ S), g.lvl(lvl):
        rings = _belt_rings(p0, p1, nn, nn, 0.0, end=True)
        _belt_put(g, rings, TRACK_C, PAINT, caps=True)
    _register(g, M, L, 'spare')
    with g.at(M), g.lvl(max(lvl, 1)):
        _horn(g)
        for (xa, xb) in ((0.07, 0.15), (-0.15, -0.07)):
            cylp(g, (xa, -L / 2, 0), (xb, -L / 2, 0), 0.0165, TRACK_C, PAINT, n=8)
        for (xa, xb) in ((0.034, 0.19), (-0.19, -0.034)):
            cylp(g, (xa, L / 2, 0), (xb, L / 2, 0), 0.0165, TRACK_C, PAINT, n=8)


# ================================================================ yürüyüş takımı (sol taraf; sağ taraf ayna)
def road_wheel(g, z):
    """Çift diskli yürüyüş tekeri (470 mm): iki lastik bandaj, 8 kaburgalı çanak pres disk, göbek kapağı (8 somun)."""
    c = (0.0, WHEEL_Y, z)
    xc = TRACK_X
    R, rr = WHEEL_R, 0.180
    for sgn in (1, -1):
        t0 = xc + sgn * 0.0825
        prof = [(rr, t0 - 0.0375), (R - 0.014, t0 - 0.0375), (R, t0 - 0.026), (R, t0 + 0.026), (R - 0.014, t0 + 0.0375), (rr, t0 + 0.0375)]
        lathe_s(g, c, 'x', prof, 'prof', TYRE_C, RUBBER, n=24 if sgn > 0 else 20, sectors=4, closed=True, lvl=None if sgn > 0 else 1)
        # İki diskin birbirine bakan yüzleri (lastiklerin arasından görünür)
        tin = t0 - sgn * 0.0375
        lathe_s(g, c, 'x', [(rr + 0.001, tin), (0.105, tin)], 'ax-' if sgn > 0 else 'ax+', None, PAINT, n=16, sectors=4, lvl=1)
    lathe_o(g, c, 'x', [(0.105, xc - 0.045), (0.105, xc + 0.045)], 'rad', None, PAINT, n=14, lvl=1)
    # Dış disk: çanak pres disk, göbek kapağı
    to = xc + 0.0825 + 0.0375
    prof = [(rr + 0.002, to - 0.001), (0.150, to - 0.012), (0.108, to - 0.016), (0.090, to - 0.006), (0.078, to + 0.010),
            (0.060, to + 0.016), (0.046, to + 0.030), (0.030, to + 0.034), (0.0, to + 0.035)]
    lathe_s(g, c, 'x', prof, 'ax+', None, PAINT, n=24, sectors=4)
    with g.lvl(1):
        # 8 kaburga (pres çıkıntı): göbekten jantın içine doğru incelen kama
        for k in range(8):
            a = 2 * math.pi * (k + 0.5) / 8
            ca, sa = math.cos(a), math.sin(a)
            P = []
            for (u, rad) in ((-0.013, 0.090), (0.013, 0.090), (0.006, 0.168), (-0.006, 0.168)):
                P.append((z + rad * ca - u * sa, WHEEL_Y + rad * sa + u * ca))
            prism(g, P, to - 0.017, to - 0.005, 'zy', None, PAINT)
        nut_ring(g, (to + 0.016, WHEEL_Y, z), (1, 0, 0), 0.068, 8, 0.017, lvl=2)
    # İç disk (gövdeye bakan yüz)
    ti = xc - 0.0825 - 0.0375
    lathe_s(g, c, 'x', [(rr + 0.002, ti + 0.001), (0.15, ti + 0.010), (0.10, ti + 0.012), (0.08, ti - 0.004), (0.0, ti - 0.006)],
            'ax-', None, PAINT, n=16, sectors=4, lvl=1)


def bogie(g, zc):
    """Yaprak yaylı boji: gövdeye cıvatalı döküm taşıyıcı, iki salıncak kol, yarı eliptik yaprak yay, yay bağlantıları,
    tamponlar."""
    x0 = HULL_X
    gd = Drop(g, (-1, 0, 0))
    # Bağlantı levhası ve cıvatalar
    box(gd, (x0 + 0.009, 0.535, zc), (0.018, 0.25, 0.42), None, PAINT, bev=0.006)
    for yb in (0.43, 0.64):
        nut_line(g, (x0 + 0.018, yb, zc - 0.18), (x0 + 0.018, yb, zc + 0.18), 4, (1, 0, 0), 0.026)
    # Döküm taşıyıcı (yandan yamuk, üstü kavisli)
    prism(gd, [(zc - 0.16, 0.42), (zc + 0.16, 0.42), (zc + 0.12, 0.56), (zc + 0.06, 0.615), (zc - 0.06, 0.615), (zc - 0.12, 0.56)],
          x0 + 0.018, x0 + 0.090, 'zy', None, PAINT, bev=0.012, seg=2)
    # Salıncak kolları, mil yatakları ve teker aksları
    xa = x0 + 0.112
    for sz in (-1, 1):
        piv = Vector((xa, 0.47, zc + sz * 0.075))
        hub = Vector((xa, WHEEL_Y, zc + sz * WHEEL_DZ))
        sweep(g, [piv, hub], [(-0.034, -0.019), (0.034, -0.019), (0.034, 0.019), (-0.034, 0.019)], None, PAINT, up=(1, 0, 0))
        cylp(g, (x0 + 0.085, piv.y, piv.z), (xa + 0.026, piv.y, piv.z), 0.044, None, PAINT, n=14)
        cylp(g, (xa - 0.016, hub.y, hub.z), (TRACK_X - 0.12, hub.y, hub.z), 0.042, None, PAINT, n=14)
        with g.lvl(2):
            cylp(g, (xa + 0.026, piv.y, piv.z), (xa + 0.034, piv.y, piv.z), 0.024, None, PAINT, n=6)
            grease(g, (xa + 0.034, piv.y, piv.z), (1, 0, 0), 0.007)
        # Tampon: gövdeye kaynaklı dayanak ve lastik takoz (kolun üstünde)
        with g.lvl(1):
            box(Drop(g, (-1, 0, 0)), (x0 + 0.06, 0.585, zc + sz * 0.20), (0.12, 0.05, 0.07), None, PAINT, bev=0.006)
            box(g, (xa, 0.548, zc + sz * 0.20), (0.05, 0.028, 0.05), RUBBER_C, RUBBER, bev=0.006)
    # Yarı eliptik yaprak yay (taşıyıcının üstünde): kesit 56 mm en, 7,6 mm kalınlık
    for i in range(7):
        half = 0.215 - 0.024 * i
        pts = []
        for k in range(9):
            t = -1 + 2 * k / 8
            dz = half * t
            y = 0.660 + 0.040 * (1 - (dz / 0.215) ** 2) - 0.0085 * i
            pts.append(Vector((x0 + 0.054, y, zc + dz)))
        sweep(g, pts, [(-0.0038, -0.028), (0.0038, -0.028), (0.0038, 0.028), (-0.0038, 0.028)], STEEL_C, STEEL, up=(1, 0, 0),
              lvl=0 if i < 3 else 1)
    box(g, (x0 + 0.054, 0.672, zc), (0.072, 0.07, 0.07), None, PAINT, bev=0.008)
    nut(g, (x0 + 0.054, 0.707, zc - 0.022), UP, 0.02)
    nut(g, (x0 + 0.054, 0.707, zc + 0.022), UP, 0.02)
    for sz in (-1, 1):
        top = Vector((x0 + 0.054, 0.662, zc + sz * 0.210))
        arm = Vector((xa, 0.47 - (0.47 - WHEEL_Y) * (0.135 / (WHEEL_DZ - 0.075)), zc + sz * (0.075 + 0.135)))
        with g.lvl(1):
            sweep(g, [top + Vector((0.03, 0, 0)), arm], [(-0.012, -0.010), (0.012, -0.010), (0.012, 0.010), (-0.012, 0.010)], None, PAINT,
                  up=(1, 0, 0))
            cylp(g, (x0 + 0.020, top.y, top.z), (x0 + 0.092, top.y, top.z), 0.016, STEEL_C, STEEL, n=8)


def return_roller(g, z, steel=False):
    """Dönüş makarası: gövdeden çıkan döküm kol, çift disk (lastik bandajlı ya da çelik), göbek kapağı."""
    y, R = ROLLER_Y, ROLLER_R
    c = (0.0, y, z)
    prism(Drop(g, (-1, 0, 0)), [(z - 0.075, y - 0.11), (z + 0.075, y - 0.11), (z + 0.05, y + 0.055), (z - 0.05, y + 0.055)], HULL_X, HULL_X + 0.032,
          'zy', None, PAINT, bev=0.006)
    nut_ring(g, (HULL_X + 0.032, y - 0.025, z), (1, 0, 0), 0.058, 6, 0.018)
    cylp(g, (HULL_X + 0.02, y, z), (TRACK_X - 0.09, y, z), 0.05, None, PAINT, n=14)
    rin = 0.076 if steel else 0.098
    for sgn in (1, -1):
        t0 = TRACK_X + sgn * 0.062
        prof = [(rin, t0 - 0.026), (R - 0.008, t0 - 0.026), (R, t0 - 0.018), (R, t0 + 0.018), (R - 0.008, t0 + 0.026), (rin, t0 + 0.026)]
        lathe_s(g, c, 'x', prof, 'prof', None if steel else TYRE_C, PAINT if steel else RUBBER, n=20, sectors=4, closed=True)
        tside = t0 + sgn * 0.026
        lathe_s(g, c, 'x', [(rin + 0.001, tside), (0.05, tside + sgn * 0.004)], 'ax+' if sgn > 0 else 'ax-', None, PAINT, n=16, sectors=4)
    lathe_o(g, c, 'x', [(0.05, TRACK_X - 0.04), (0.05, TRACK_X + 0.04)], 'rad', None, PAINT, n=12, lvl=1)
    to = TRACK_X + 0.092
    lathe_o(g, c, 'x', [(0.052, to - 0.004), (0.048, to + 0.012), (0.034, to + 0.022), (0.0, to + 0.024)], 'prof', None, PAINT, n=14)
    nut_ring(g, (to + 0.006, y, z), (1, 0, 0), 0.040, 6, 0.011)


def sprocket(g, pins):
    """Zincir dişlisi (önde): son tahrik gövdesi (gövdeye flanşlı), iki dişli çember (20 diş), 8 kollu döküm göbek,
    göbek kapağı (12 cıvata)."""
    zc, yc = SPROCKET
    c = (0.0, yc, zc)
    # Son tahrik gövdesi
    lathe_s(g, c, 'x', [(0.262, HULL_X), (0.262, HULL_X + 0.018), (0.232, HULL_X + 0.022), (0.222, HULL_X + 0.085),
                        (0.188, HULL_X + 0.118), (0.13, HULL_X + 0.142), (0.13, 1.13)], 'prof', None, PAINT, n=28, sectors=4)
    nut_ring(g, (HULL_X + 0.018, yc, zc), (1, 0, 0), 0.246, 16, 0.022)
    # Dişler pimlerin arasında: dişliyi saran pimlerden birinin açısından yarım adım
    Rp = sprocket_pitch_r()
    best = None
    for p in pins:
        d = (p - Vector((zc, yc))).length
        if abs(d - Rp) < 0.006:
            a = math.atan2(p.y - yc, p.x - zc)
            if best is None or abs(a - math.pi / 3) < abs(best - math.pi / 3):
                best = a
    ph = (best if best is not None else 0.0) + math.pi / SPROCKET_TEETH
    for (x0, x1, xs) in ((1.150, 1.196, 1.150), (1.254, 1.300, 1.282)):
        lathe_s(g, c, 'x', [(0.285, x0), (0.352, x0), (0.352, x1), (0.285, x1)], 'prof', None, PAINT, n=40, sectors=4, closed=True)
        with g.lvl(1):
            for k in range(SPROCKET_TEETH):
                a = ph + 2 * math.pi * k / SPROCKET_TEETH
                ca, sa = math.cos(a), math.sin(a)
                pts = []
                for (u, rad) in ((-0.034, 0.348), (0.034, 0.348), (0.017, 0.414), (0.008, 0.428), (-0.008, 0.428), (-0.017, 0.414)):
                    pts.append((zc + rad * ca - u * sa, yc + rad * sa + u * ca))
                prism(g, pts, x0 + 0.004, x1 - 0.004, 'zy', None, PAINT)
        # 8 kol (göbekten çembere, hafif eğik)
        for k in range(8):
            a = 2 * math.pi * k / 8 + 0.2
            b = a + math.radians(9)
            p0 = (zc + 0.125 * math.cos(a), yc + 0.125 * math.sin(a))
            p1 = (zc + 0.29 * math.cos(b), yc + 0.29 * math.sin(b))
            dz, dy = p1[0] - p0[0], p1[1] - p0[1]
            L = math.hypot(dz, dy)
            nz, ny = -dy / L * 0.019, dz / L * 0.019
            prism(g, [(p0[0] - nz * 1.3, p0[1] - ny * 1.3), (p0[0] + nz * 1.3, p0[1] + ny * 1.3), (p1[0] + nz, p1[1] + ny), (p1[0] - nz, p1[1] - ny)],
                  xs, xs + 0.024, 'zy', None, PAINT)
    # Göbek ve kapağı
    lathe_o(g, c, 'x', [(0.13, 1.13), (0.13, 1.306)], 'rad', None, PAINT, n=20)
    lathe_s(g, c, 'x', [(0.135, 1.306), (0.135, 1.318), (0.112, 1.326), (0.078, 1.344), (0.032, 1.350), (0.0, 1.351)], 'prof', None, PAINT, n=24,
            sectors=4)
    nut_ring(g, (1.324, yc, zc), (1, 0, 0), 0.118, 12, 0.018)
    with g.lvl(2):
        cyl(g, (1.354, yc, zc), 0.024, 0.01, 'x', None, PAINT, n=6)
    g.oil.append((wpt(g, (1.33, yc, zc)), 0.07))
    return ph


def idler(g, iz, kind='cast'):
    """Avara (arkada): 8 kollu döküm çift çember (G/H) ya da borulu kaynak (J); eksantrik kol gövdedeki mil yatağına."""
    yc = IDLER[1]
    c = (0.0, yc, iz)
    R = IDLER_R
    for (x0, x1) in ((1.128, 1.176), (1.274, 1.322)):
        xm = (x0 + x1) / 2
        rim_in = R - (0.042 if kind == 'cast' else 0.036)
        lathe_s(g, c, 'x', [(rim_in, x0), (R - 0.004, x0), (R, x0 + 0.006), (R, x1 - 0.006), (R - 0.004, x1), (rim_in, x1)], 'prof', None,
                PAINT, n=36, sectors=4, closed=True)
        if kind == 'cast':
            for k in range(8):
                a = 2 * math.pi * k / 8 + 0.2
                p0 = (iz + 0.07 * math.cos(a), yc + 0.07 * math.sin(a))
                p1 = (iz + (R - 0.036) * math.cos(a), yc + (R - 0.036) * math.sin(a))
                dz, dy = p1[0] - p0[0], p1[1] - p0[1]
                L = math.hypot(dz, dy)
                nz, ny = -dy / L * 0.017, dz / L * 0.017
                prism(g, [(p0[0] - nz * 1.4, p0[1] - ny * 1.4), (p0[0] + nz * 1.4, p0[1] + ny * 1.4), (p1[0] + nz, p1[1] + ny), (p1[0] - nz, p1[1] - ny)],
                      xm - 0.013, xm + 0.013, 'zy', None, PAINT)
        else:
            # Borulu: çemberin içinde halka boru, göbeğe 6 boru kol
            torus(g, (xm, yc, iz), 'x', R - 0.058, 0.022, None, PAINT, n=28, m=8)
            for k in range(6):
                a = 2 * math.pi * k / 6 + 0.3
                p0 = Vector((xm, yc + 0.075 * math.sin(a), iz + 0.075 * math.cos(a)))
                p1 = Vector((xm, yc + (R - 0.058) * math.sin(a), iz + (R - 0.058) * math.cos(a)))
                tube(g, [p0, p1], 0.019, None, PAINT, n=8)
        lathe_o(g, c, 'x', [(0.085, x0 - 0.004), (0.085, x1 + 0.004)], 'rad', None, PAINT, n=16)
        disc(g, (x1 + 0.004, yc, iz), 'x', 0.085, n=16, lvl=1)
        disc(g, (x0 - 0.004, yc, iz), 'x', 0.085, n=16, lvl=1, out=False)
    lathe_o(g, c, 'x', [(0.07, 1.09), (0.07, 1.33)], 'rad', None, PAINT, n=14)
    lathe_s(g, c, 'x', [(0.092, 1.326), (0.088, 1.342), (0.058, 1.352), (0.0, 1.355)], 'prof', None, PAINT, n=16, sectors=4)
    nut_ring(g, (1.346, yc, iz), (1, 0, 0), 0.068, 6, 0.016)
    g.oil.append((wpt(g, (1.35, yc, iz)), 0.06))
    # Eksantrik kol: gövdedeki mil yatağından avara aksına
    piv = Vector((0.0, 0.655, Z_REAR + 0.10))
    lathe_s(g, (0.0, piv.y, piv.z), 'x', [(0.095, HULL_X), (0.095, HULL_X + 0.03), (0.07, HULL_X + 0.04), (0.07, HULL_X + 0.115)],
            'prof', None, PAINT, n=16, sectors=4)
    disc(g, (HULL_X + 0.115, piv.y, piv.z), 'x', 0.07, n=16)
    nut_ring(g, (HULL_X + 0.03, piv.y, piv.z), (1, 0, 0), 0.08, 8, 0.016)
    sweep(g, [Vector((HULL_X + 0.09, piv.y, piv.z)), Vector((HULL_X + 0.09, yc, iz))],
          [(-0.052, -0.022), (0.052, -0.022), (0.052, 0.022), (-0.052, 0.022)], None, PAINT, up=(1, 0, 0))
    cylp(g, (HULL_X + 0.065, yc, iz), (1.09, yc, iz), 0.055, None, PAINT, n=14)


def running_gear(g, spec):
    """Bir yanın yürüyüş takımı (sol taraf geometrisi; sağ için çağıran Sc(-1,1,1) altında çağırır)."""
    pins, iz = track_pins(spec)
    track(g, TRACK_X, pins)
    for zc in BOGIES:
        with g.lvl(1):
            bogie(g, zc)
        for sz in (-1, 1):
            road_wheel(g, zc + sz * WHEEL_DZ)
    with g.lvl(1):
        for z in spec.roller_z:
            return_roller(g, z, spec.steel_rollers)
    sprocket(g, pins)
    idler(g, iz, spec.idler)
    return iz


# ================================================================ gövde kabuğu
def zr(y):
    """Arka üst levhanın y yüksekliğindeki z'si."""
    return Z_REAR_TOP + (Z_REAR - Z_REAR_TOP) * (DECK_Y - y) / (DECK_Y - FENDER_Y)


ENG_SEC = [(-ENG_XB, FENDER_Y), (ENG_XB, FENDER_Y), (ENG_X, ENG_BEND), (ENG_X, DECK_Y), (-ENG_X, DECK_Y), (-ENG_X, ENG_BEND)]


def hull_body(g, spec):
    """Alt gövde (tekne), üst gövde, tavan (kule yuvalı), motor bölmesi, arka üst levha."""
    A = ZIM_C
    # Alt gövde: üst yüzü üst gövdenin ve motor bölmesinin altında kalır
    prism(Drop(g, UP), PROF_TUB, -HULL_X, HULL_X, 'zy', A, PAINT)
    # Üst gövde (savaş bölmesi): tavan ayrı; alt yüz çamurluğa oturur, arka yüz motor bölmesinin içinde
    prism(Drop(g, UP, DOWN, BACK), [(Z_BULK, FENDER_Y), (Z_FRONT_BOT, FENDER_Y), (Z_FRONT_TOP, ROOF_Y), (Z_BULK, ROOF_Y)], -SUP_X, SUP_X, 'zy',
          A, PAINT)
    # Tavan levhası (16 mm): kule yuvası delikli üst yüz, yuvanın kenarı; arkada yan levhaların gerisine uzanır. Delik kule
    # ekseninde (gövde z'si ring_z)
    T = 0.016
    zc = spec.ring_z
    roof = [(-SUP_X, Z_ROOF_REAR - zc), (SUP_X, Z_ROOF_REAR - zc), (SUP_X, Z_FRONT_TOP - zc), (-SUP_X, Z_FRONT_TOP - zc)]
    Mr = Matrix(((1, 0, 0, 0), (0, 0, 1, ROOF_Y), (0, 1, 0, zc), (0, 0, 0, 1)))
    ring_flat(g, roof, spec.ring_r, Mr, False, None, PAINT, n=64 if spec.ring_r > RING_R else 56, sectors=4, a0=math.pi / 4)
    lathe_o(g, (0, ROOF_Y - T, zc), 'y', [(spec.ring_r, 0.0), (spec.ring_r, T)], 'rad-', None, PAINT, n=64 if spec.ring_r > RING_R else 56)
    for s in (1, -1):
        face(g, [(s * SUP_X, DECK_Y, Z_ROOF_REAR), (s * SUP_X, ROOF_Y, Z_ROOF_REAR), (s * SUP_X, ROOF_Y, Z_BULK), (s * SUP_X, DECK_Y, Z_BULK)],
             (s, 0, 0), A, PAINT)
    face(g, [(-SUP_X, DECK_Y, Z_ROOF_REAR), (SUP_X, DECK_Y, Z_ROOF_REAR), (SUP_X, ROOF_Y, Z_ROOF_REAR), (-SUP_X, ROOF_Y, Z_ROOF_REAR)], BACK, A, PAINT)
    # Motor bölmesi: kesit önde z = Z_BULK, arkada eğik arka üst levha (kapak); alt yüz yok
    Aq = [Vector((x, y, Z_BULK)) for (x, y) in ENG_SEC]
    Bq = [Vector((x, y, zr(y))) for (x, y) in ENG_SEC]
    loft(g, Aq, Bq, A, PAINT, caps=(False, True), drop=(DOWN,))
    # Motor bölmesinin üst gövdeden taşan ön yüzleri (iki kanat)
    y0 = FENDER_Y + (SUP_X - ENG_XB) / (ENG_X - ENG_XB) * (ENG_BEND - FENDER_Y)
    for s in (1, -1):
        face(g, [(s * SUP_X, y0, Z_BULK), (s * ENG_X, ENG_BEND, Z_BULK), (s * ENG_X, DECK_Y, Z_BULK), (s * SUP_X, DECK_Y, Z_BULK)], FWD, A, PAINT)
    hull_welds(g)


def hull_welds(g):
    """Levha birleşimlerinde kaynak dikişleri (yakın ve orta görünüş)."""
    for s in (1, -1):
        x = s * SUP_X
        weld(g, [(x, FENDER_Y + 0.01, Z_FRONT_BOT - 0.004), (x, ROOF_Y - 0.004, Z_FRONT_TOP - 0.004)])
        weld(g, [(x, ROOF_Y - 0.002, Z_FRONT_TOP - 0.01), (x, ROOF_Y - 0.002, Z_BULK + 0.01)])
        xe = s * ENG_X
        weld(g, [(xe, DECK_Y - 0.002, Z_BULK - 0.01), (xe, DECK_Y - 0.002, zr(DECK_Y) + 0.01)])
        weld(g, [(xe, ENG_BEND, Z_BULK - 0.01), (xe, ENG_BEND, zr(ENG_BEND) + 0.01)])
        xh = s * HULL_X
        weld(g, [(xh, NOSE[2][1] - 0.01, NOSE[2][0] - 0.003), (xh, NOSE[1][1] + 0.01, NOSE[1][0] - 0.003)])
        weld(g, [(xh, NOSE[2][1] + 0.003, NOSE[2][0] - 0.01), (xh, FENDER_Y - 0.004, Z_FRONT_BOT + 0.01)])
        weld(g, [(xh, 0.57, Z_REAR + 0.003), (xh, FENDER_Y - 0.01, Z_REAR + 0.003)])
    weld(g, [(-HULL_X + 0.01, NOSE[2][1] + 0.002, NOSE[2][0] - 0.004), (HULL_X - 0.01, NOSE[2][1] + 0.002, NOSE[2][0] - 0.004)])
    weld(g, [(-SUP_X + 0.01, FENDER_Y + 0.003, Z_FRONT_BOT + 0.004), (SUP_X - 0.01, FENDER_Y + 0.003, Z_FRONT_BOT + 0.004)])
    weld(g, [(-SUP_X + 0.01, ROOF_Y, Z_FRONT_TOP + 0.002), (SUP_X - 0.01, ROOF_Y, Z_FRONT_TOP + 0.002)])
    weld(g, [(-ENG_X + 0.01, DECK_Y, Z_REAR_TOP - 0.002), (ENG_X - 0.01, DECK_Y, Z_REAR_TOP - 0.002)])


# ================================================================ çamurluklar
def fender(g, s, spec):
    """Bir yanın çamurluğu: baklava sac üst, aşağı bükük dış kenar, ön menteşeli kanat, alt payandalar, arka çamur kapağı."""
    with g.at(Sc(s, 1, 1)):
        z0, z1 = FENDER_Z
        t = 0.004
        lip = 0.035
        M = Matrix(((1, 0, 0, 0), (0, 0, 1, FENDER_Y - t / 2), (0, 1, 0, 0), (0, 0, 0, 1)))
        sheet(g, [[(HULL_X, z0), (FENDER_X, z0), (FENDER_X, z1), (HULL_X, z1)]], M, t, None, PAINT, pat=P_TREAD, edges=False)
        face(g, [(FENDER_X, FENDER_Y, z0), (FENDER_X, FENDER_Y - lip, z0), (FENDER_X, FENDER_Y - lip, z1), (FENDER_X, FENDER_Y, z1)], (1, 0, 0))
        face(g, [(FENDER_X - 0.004, FENDER_Y - t, z0), (FENDER_X - 0.004, FENDER_Y - lip, z0), (FENDER_X - 0.004, FENDER_Y - lip, z1),
                 (FENDER_X - 0.004, FENDER_Y - t, z1)], (-1, 0, 0))
        # Ön kanat (menteşeli, öne doğru aşağı eğik)
        fz, fy = FLAP
        ang = math.atan2(fy - FENDER_Y, fz - z1)
        L = math.hypot(fz - z1, fy - FENDER_Y)
        sa, ca = math.sin(ang), math.cos(ang)
        Mf = Matrix(((1, 0, 0, 0), (0, sa, ca, FENDER_Y - t / 2), (0, ca, -sa, z1), (0, 0, 0, 1)))
        sheet(g, [[(HULL_X + 0.03, 0.0), (FENDER_X, 0.0), (FENDER_X, L), (HULL_X + 0.03, L)]], Mf, t, None, PAINT, pat=P_TREAD, edges=False)
        cz, cy = z1 + L * ca, FENDER_Y + L * sa
        face(g, [(FENDER_X, FENDER_Y, z1), (FENDER_X, FENDER_Y - lip, z1), (FENDER_X, cy - lip, cz), (FENDER_X, cy, cz)], (1, 0, 0))
        face(g, [(FENDER_X - 0.004, FENDER_Y - t, z1), (FENDER_X - 0.004, FENDER_Y - lip, z1), (FENDER_X - 0.004, cy - lip, cz),
                 (FENDER_X - 0.004, cy - t, cz)], (-1, 0, 0))
        face(g, [(HULL_X + 0.03, cy, cz), (FENDER_X, cy, cz), (FENDER_X, cy - lip, cz + 0.004), (HULL_X + 0.03, cy - lip * 0.4, cz + 0.004)], FWD)
        with g.lvl(1):
            hinge(g, ((HULL_X + FENDER_X) / 2 + 0.015, FENDER_Y + 0.008, z1), (1, 0, 0), 0.011, 0.42, knuckles=5)
        if spec.rear_flap:
            # Arka kapak (Berlin 1945 fotoğrafı: çamurluğun arka ucundan aşağı ve geriye eğik, avarayı arkadan örter)
            ab, Lb = math.radians(38.0), 0.40
            sb, cb = math.sin(ab), math.cos(ab)
            Mb = plane_M((0.0, FENDER_Y - t / 2, z0), (1, 0, 0), (0, -sb, -cb))
            sheet(g, [[(HULL_X + 0.03, 0.0), (FENDER_X, 0.0), (FENDER_X, Lb), (HULL_X + 0.03, Lb)]], Mb, t, None, PAINT, pat=P_TREAD, edges=False)
            ez_, ey_ = z0 - Lb * cb, FENDER_Y - Lb * sb
            face(g, [(FENDER_X, FENDER_Y, z0), (FENDER_X, FENDER_Y - lip, z0), (FENDER_X, ey_ - lip, ez_ + 0.01), (FENDER_X, ey_, ez_)], (1, 0, 0))
            face(g, [(FENDER_X - 0.004, FENDER_Y - t, z0), (FENDER_X - 0.004, FENDER_Y - lip, z0), (FENDER_X - 0.004, ey_ - lip, ez_ + 0.01),
                     (FENDER_X - 0.004, ey_ - t, ez_)], (-1, 0, 0))
            face(g, [(HULL_X + 0.03, ey_, ez_), (FENDER_X, ey_, ez_), (FENDER_X, ey_ - lip * 0.5, ez_ + 0.03), (HULL_X + 0.03, ey_ - lip * 0.3, ez_ + 0.03)],
                 (0, -0.6, -0.8))
            with g.lvl(1):
                hinge(g, ((HULL_X + FENDER_X) / 2 + 0.015, FENDER_Y + 0.006, z0 - 0.005), (1, 0, 0), 0.011, 0.40, knuckles=5)
        else:
            # Arka çamur kapağı (aşağı)
            face(g, [(HULL_X + 0.02, FENDER_Y, z0), (FENDER_X, FENDER_Y, z0), (FENDER_X, FENDER_Y - 0.12, z0 - 0.01), (HULL_X + 0.02, FENDER_Y - 0.12, z0 - 0.01)],
                 BACK)
            face(g, [(HULL_X + 0.02, FENDER_Y - 0.004, z0 + 0.004), (FENDER_X - 0.004, FENDER_Y - 0.004, z0 + 0.004),
                     (FENDER_X - 0.004, FENDER_Y - 0.12, z0 - 0.006), (HULL_X + 0.02, FENDER_Y - 0.12, z0 - 0.006)], FWD)
        # Alt payandalar (gövde yanına cıvatalı çapraz lama ve çamurluk altındaki çubuk)
        for zb in (-1.75, -0.73, 0.28, 1.29, 2.30):
            with g.lvl(1):
                sweep(Drop(g, (-1, 0, 0)), [Vector((HULL_X, FENDER_Y - 0.17, zb)), Vector((FENDER_X - 0.03, FENDER_Y - 0.006, zb))],
                      [(-0.003, -0.022), (0.003, -0.022), (0.003, 0.022), (-0.003, 0.022)], None, PAINT, up=(0, 0, 1))
                box(Drop(g, UP), (HULL_X + 0.20, FENDER_Y - 0.012, zb), (0.40, 0.016, 0.045), None, PAINT)
            nut(g, (HULL_X + 0.006, FENDER_Y - 0.15, zb), (1, 0, 0), 0.018)
        # Çamurluğun gövdeye bağlandığı köşebent (boydan boya) ve cıvatalar
        with g.lvl(1):
            box(Drop(g, (-1, 0, 0), DOWN), (HULL_X + 0.012, FENDER_Y + 0.012, (z0 + z1) / 2), (0.024, 0.024, z1 - z0), None, PAINT)
        nut_line(g, (HULL_X + 0.024, FENDER_Y + 0.018, z0 + 0.2), (HULL_X + 0.024, FENDER_Y + 0.018, z1 - 0.2), 12, (1, 0, 0), 0.016)


# ================================================================ levha çerçeveleri (yerel a yan, b levha boyunca yukarı, c dışa)
V_FP = Vector((0.0, ROOF_Y - FENDER_Y, Z_FRONT_TOP - Z_FRONT_BOT)).normalized()      # üst gövde ön levhası
V_GL = Vector((0.0, FENDER_Y - NOSE[2][1], Z_FRONT_BOT - NOSE[2][0])).normalized()  # eğik ön üst levha (burundan geriye)
V_NO = Vector((0.0, NOSE[2][1] - NOSE[1][1], NOSE[2][0] - NOSE[1][0])).normalized() # burun levhası (alttan yukarı)
V_RU = Vector((0.0, DECK_Y - FENDER_Y, Z_REAR_TOP - Z_REAR)).normalized()           # arka üst levha (alttan yukarı)
# Yedek bakla çerçevesi: bakla eni levha boyunca (b), boyu yana (a), tırnaklı dış yüzü levhaya (−c), kılavuz dişi dışa
RL = Matrix(((0, 1, 0, 0), (1, 0, 0, 0), (0, 0, -1, 0), (0, 0, 0, 1)))


def M_fp(x, y):
    z = Z_FRONT_BOT + (Z_FRONT_TOP - Z_FRONT_BOT) * (y - FENDER_Y) / (ROOF_Y - FENDER_Y)
    return plane_M((x, y, z), (1, 0, 0), V_FP)


def M_gl(x, s):
    return plane_M(Vector((x, NOSE[2][1], NOSE[2][0])) + V_GL * s, (1, 0, 0), V_GL)


def M_no(x, s):
    return plane_M(Vector((x, NOSE[1][1], NOSE[1][0])) + V_NO * s, (1, 0, 0), V_NO)


def M_ru(x, s):
    """Arka üst levha: a aracın sağına (−x), c geriye ve yukarı."""
    return plane_M(Vector((x, FENDER_Y, Z_REAR)) + V_RU * s, (-1, 0, 0), V_RU)


def M_rl(x, y):
    """Arka alt levha (dik): a aracın sağına (−x), c geriye."""
    return plane_M((x, y, Z_REAR), (-1, 0, 0), (0, 1, 0))


def u_handle(g, c, along, up, w, h, r=0.008, col=None, cls=PAINT, lvl=1):
    """U tutamak: c taban ortası, along boyu, up yüzey normali."""
    c, a, u = Vector(c), Vector(along).normalized(), Vector(up).normalized()
    tube(g, [c - a * w / 2, c - a * w / 2 + u * h, c + a * w / 2 + u * h, c + a * w / 2], r, col, cls, n=6, lvl=lvl)


# ================================================================ gövde takıntıları
def front_plate(g, spec):
    """Ön levha: sürücünün görüş kapağı (Fahrersehklappe 80, aracın solunda) ve telsizcinin bilyeli yuvası (Kugelblende 50,
    sağda) MG 34'üyle. Yerler ve boylar Borden'daki aracın ve savaş fotoğrafının önden görünüşünden (aralarındaki uzaklık
    iki fotoğrafta da ~0,96 m)."""
    with g.at(M_fp(0.41, 1.47)):
        box(Drop(g, (0, 0, -1)), (0, 0, 0.03), (0.42, 0.17, 0.06), None, PAINT, bev=0.012)
        box(g, (0, -0.014, 0.07), (0.36, 0.085, 0.022), None, PAINT, bev=0.006)
        with g.lvl(1):
            face(g, [(-0.11, 0.032, 0.0605), (0.11, 0.032, 0.0605), (0.11, 0.046, 0.0605), (-0.11, 0.046, 0.0605)], (0, 0, 1), WIN_C, BLACK)
            box(g, (0, 0.094, 0.07), (0.50, 0.014, 0.05), None, PAINT, bev=0.003)
            for sx in (-1, 1):
                cylp(g, (sx * 0.17, 0.035, 0.07), (sx * 0.205, 0.035, 0.07), 0.012, None, PAINT, n=8)
        for (a, b) in ((-0.185, -0.065), (0.185, -0.065), (-0.185, 0.065), (0.185, 0.065)):
            nut(g, (a, b, 0.06), (0, 0, 1), 0.022)
    with g.at(M_fp(-0.55, 1.45)):
        lathe_o(g, (0, 0, 0), 'z', [(0.158, -0.004), (0.158, 0.012), (0.150, 0.028), (0.132, 0.038), (0.112, 0.038)], 'prof', None, PAINT, n=28)
        sphere(g, (0, 0, -0.02), 0.112, None, PAINT, n=24, m=12)
        cylp(g, (0, 0, 0.06), (0, 0, 0.27), 0.021, BLACK_C, BLACK, n=10, pat=P_PERF)
        cylp(g, (0, 0, 0.27), (0, 0, 0.32), 0.015, STEEL_C, STEEL, n=8)
        with g.lvl(1):
            lathe_o(g, (0, 0, 0.32), 'z', [(0.015, 0.0), (0.018, 0.004), (0.018, 0.03), (0.008, 0.034), (0.0, 0.034)], 'prof', STEEL_C, STEEL, n=8)
            box(g, (0, 0.024, 0.24), (0.006, 0.012, 0.014), BLACK_C, BLACK)


def roof_hatches(g, spec):
    """Sürücü ve telsizci kapakları (tavanın ön köşelerinde, dış kenardan menteşeli). 'corner': büyük taret tabanına yer açmak
    için 45° döndürülmüş, menteşe köşeye bakan kenarda (Kugelblitz tasarım maketi)."""
    if spec.hatches == 'corner':
        for s in (1, -1):
            xc, zc = s * 0.62, 1.60
            eu = (s * 0.7071, 0.0, 0.7071)
            ev = (0.7071, 0.0, -s * 0.7071)
            with g.at(plane_M((xc, ROOF_Y, zc), eu, ev)):
                prism(Drop(g, (0, 0, -1)), rrect(-0.25, -0.21, 0.25, 0.21, 0.05, 3), 0.0, 0.024, 'xy', None, PAINT, bev=0.006)
                with g.lvl(1):
                    box(Drop(g, (0, 0, -1)), (0.25, 0.0, 0.006), (0.05, 0.36, 0.012), None, PAINT)
                    hinge(g, (0.265, 0.0, 0.017), (0, 1, 0), 0.016, 0.34, knuckles=3)
                    u_handle(g, (-0.12, 0.0, 0.024), (0, 1, 0), (0, 0, 1), 0.12, 0.03)
                    box(g, (-0.20, 0.12, 0.03), (0.05, 0.03, 0.012), STEEL_C, STEEL)
        return
    for s in (1, -1):
        xc, zc = s * 0.55, 1.60
        poly = [(xc + p[0], zc + p[1]) for p in rrect(-0.25, -0.21, 0.25, 0.21, 0.05, 3)]
        prism(Drop(g, DOWN), poly, ROOF_Y, ROOF_Y + 0.024, 'xz', None, PAINT, bev=0.006)
        with g.lvl(1):
            box(Drop(g, DOWN), (s * 0.80, ROOF_Y + 0.006, zc), (0.05, 0.012, 0.36), None, PAINT)
            hinge(g, (s * 0.815, ROOF_Y + 0.017, zc), (0, 0, 1), 0.016, 0.34, knuckles=3)
            u_handle(g, (xc - s * 0.12, ROOF_Y + 0.024, zc), (0, 0, 1), UP, 0.12, 0.03)
            box(g, (xc - s * 0.20, ROOF_Y + 0.03, zc + 0.12), (0.05, 0.012, 0.03), STEEL_C, STEEL)


def glacis(g, spec):
    """Eğik ön üst levha (Borden'daki araçtan): iki yanda alt kenarından menteşeli fren kapakları (üst uçlarında ağzı geriye
    bakan döküm soğutma havası kubbesi, alt kenarda üç boğumlu döküm menteşe), ortada çevresi cıvatalı büyük kapak (aracın
    sağına kayık), üst yarıda yedek baklalar (savaş fotoğrafında 7 bakla, kılavuz dişleri dışa)."""
    for s in (1, -1):
        with g.at(M_gl(s * 0.70, 0.365)):
            hw, hl = 0.19, 0.295
            prism(Drop(g, (0, 0, -1)), rrect(-hw, -hl, hw, hl, 0.05, 3), 0.0, 0.022, 'xy', None, PAINT, bev=0.005)
            if spec.vents:
                cb, R, L = 0.17, 0.082, 0.09
                lathe_o(g, (0, cb, 0.022), 'y', [(R, -L / 2), (R, L / 2)], 'rad', None, PAINT, n=14, a0=math.pi, a1=2 * math.pi)
                lathe_o(g, (0, cb, 0.022), 'y', [(0.0, -L / 2 - R * 0.95), (R * 0.72, -L / 2 - R * 0.66), (R, -L / 2)], 'prof', None, PAINT, n=14,
                        a0=math.pi, a1=2 * math.pi)
                face(g, [(R * math.cos(math.pi + math.pi * k / 10), cb + L / 2, 0.022 - R * math.sin(math.pi + math.pi * k / 10)) for k in range(11)],
                     (0, 1, 0), WIN_C, BLACK)
            with g.lvl(1):
                box(Drop(g, (0, 0, -1)), (0, -hl + 0.02, 0.026), (0.22, 0.075, 0.028), None, PAINT, bev=0.006)
                hinge(g, (0, -hl - 0.014, 0.03), (1, 0, 0), 0.018, 0.21, knuckles=3)
            for dx in (-0.075, 0.0, 0.075):
                nut(g, (dx, -hl + 0.035, 0.040), (0, 0, 1), 0.018)
    with g.at(M_gl(-0.15, 0.385)):
        hw, hl = 0.36, 0.345
        prism(Drop(g, (0, 0, -1)), rrect(-hw, -hl, hw, hl, 0.05, 3), 0.0, 0.012, 'xy', None, PAINT, bev=0.004)
        for k in range(7):
            for sy in (-1, 1):
                nut(g, (-0.30 + k * 0.10, sy * (hl - 0.03), 0.012), (0, 0, 1), 0.02)
        for k in range(1, 6):
            for sx in (-1, 1):
                nut(g, (sx * (hw - 0.03), -0.30 + k * 0.10, 0.012), (0, 0, 1), 0.02)
    n = spec.glacis_links
    for k in range(n):
        spare_link(g, M_gl((k - (n - 1) / 2) * 0.124, 0.57) @ Tr(0, 0, 0.0365) @ RL)
    if n:
        w = 0.124 * n + 0.04
        with g.at(M_gl(0.0, 0.766)):
            box(Drop(g, (0, 0, -1)), (0, 0, 0.032), (w, 0.028, 0.064), None, PAINT, bev=0.003)
        with g.at(M_gl(0.0, 0.372)), g.lvl(1):
            cylp(g, (-w / 2, 0, 0.05), (w / 2, 0, 0.05), 0.01, None, PAINT, n=8)
            for sx in (-1, 1):
                prism(Drop(g, (0, 0, -1)), [(0.0, -0.02), (0.0, 0.02), (0.064, 0.012), (0.064, -0.012)], sx * w / 2 - 0.004, sx * w / 2 + 0.004,
                      'zy', None, PAINT)


def nose(g, spec):
    """Burun levhası: iki yanda çekme kulakları (Borden: kaynaklı taban levhası, iki dik kulak, pim, büyük U kilit), ortada
    yedek bakla askısı (savaş fotoğrafında 10 dik bakla, kılavuz dişleri dışa)."""
    for s in (1, -1):
        with g.at(Sc(s, 1, 1)):
            with g.at(M_no(0.76, 0.24)):
                box(Drop(g, (0, 0, -1)), (0, 0, 0.01), (0.28, 0.24, 0.02), None, PAINT, bev=0.005)
            prof = [(2.80, 0.66), (2.975, 0.665), (3.015, 0.705), (3.015, 0.77), (2.96, 0.85), (2.81, 0.91)]
            hole = list(reversed(circle(2.965, 0.725, 0.026, 12)))
            for (xa, xb) in ((0.665, 0.705), (0.815, 0.855)):
                plate(g, prof, [hole], xa, xb, 'zy', None, PAINT, bev=0.005)
            with g.lvl(1):
                cylp(g, (0.645, 0.725, 2.965), (0.875, 0.725, 2.965), 0.02, STEEL_C, STEEL, n=10)
                for xh in (0.645, 0.875):
                    cyl(g, (xh, 0.725, 2.965), 0.03, 0.012, 'x', STEEL_C, STEEL, n=10)
                tube(g, [(0.725, 0.725, 2.965), (0.725, 0.645, 3.0), (0.738, 0.605, 3.014), (0.76, 0.594, 3.018), (0.782, 0.605, 3.014),
                         (0.795, 0.645, 3.0), (0.795, 0.725, 2.965)], 0.014, STEEL_C, STEEL, n=6)
    n = spec.spare
    for k in range(n):
        spare_link(g, M_no((k - (n - 1) / 2) * 0.124, 0.225) @ Tr(0, 0, 0.0265) @ RL)
    if n:
        w = 0.124 * n + 0.06
        with g.at(M_no(0.0, 0.432)):
            box(Drop(g, (0, 0, -1)), (0, 0, 0.022), (w, 0.034, 0.044), None, PAINT, bev=0.003)
        with g.at(M_no(0.0, 0.035)):
            cylp(g, (-w / 2, 0, 0.052), (w / 2, 0, 0.052), 0.011, None, PAINT, n=8, lvl=1)
            for s in (1, -1):
                box(Drop(g, (0, 0, -1)), (s * (w / 2 - 0.01), 0, 0.03), (0.02, 0.045, 0.06), None, PAINT, lvl=1)


def headlight(g, spec):
    """Bosch farı (sol çamurlukta, karartma başlıklı) ve kablosu; yeri spec.headlight."""
    x, z, dy = spec.headlight
    yb = FENDER_Y + 0.002
    yc = yb + 0.19 + dy
    box(Drop(g, DOWN), (x, yb + 0.004, z), (0.08, 0.008, 0.08), None, PAINT)
    cylp(g, (x, yb + 0.008, z), (x, yb + 0.11 + dy, z), 0.02, None, PAINT, n=10)
    lathe_o(g, (x, yc, z), 'z', [(0.0, -0.10), (0.045, -0.096), (0.075, -0.07), (0.088, -0.03), (0.088, 0.045), (0.094, 0.05), (0.094, 0.062),
                                 (0.086, 0.068), (0.0, 0.070)], 'prof', None, PAINT, n=20)
    with g.lvl(1):
        face(g, [(x - 0.045, yc - 0.004, z + 0.0705), (x + 0.045, yc - 0.004, z + 0.0705), (x + 0.045, yc + 0.006, z + 0.0705),
                 (x - 0.045, yc + 0.006, z + 0.0705)], FWD, LENS_C, GLASS)
        box(g, (x, yc + 0.02, z + 0.072), (0.11, 0.006, 0.024), None, PAINT)
        box(g, (x, yb + 0.125 + dy, z), (0.05, 0.05, 0.035), None, PAINT, bev=0.004)
    with g.lvl(2):
        cable(g, (x - 0.03, yc - 0.02, z - 0.09), (HULL_X + 0.04, FENDER_Y + 0.12, z - 0.30), 0.03, 0.006, BLACK_C, RUBBER, steps=6)


def engine_deck(g, spec):
    """Motor güvertesi: iki büyük motor kapağı, yakıt dolum kapakları, sol arka köşede anten ayağı."""
    for s in (1, -1):
        xc, zc, w, L = s * 0.37, -1.42, 0.56, 0.74
        box(Drop(g, DOWN), (xc, DECK_Y + 0.009, zc), (w, 0.018, L), None, PAINT, bev=0.005)
        with g.lvl(1):
            hinge(g, (xc, DECK_Y + 0.02, zc + L / 2 + 0.013), (1, 0, 0), 0.015, 0.40, knuckles=3)
            for dx in (-0.15, 0.15):
                u_handle(g, (xc + dx, DECK_Y + 0.018, zc - L / 2 + 0.07), (1, 0, 0), UP, 0.09, 0.026)
            box(g, (xc, DECK_Y + 0.022, zc - L / 2 + 0.03), (0.06, 0.008, 0.035), STEEL_C, STEEL)
        lathe_o(g, (s * 0.86, DECK_Y, -0.98), 'y', [(0.06, 0.0), (0.06, 0.014), (0.05, 0.022), (0.0, 0.024)], 'prof', None, PAINT, n=14)
        with g.lvl(2):
            box(g, (s * 0.86, DECK_Y + 0.03, -0.98), (0.07, 0.012, 0.014), None, PAINT)
        # Dolum kapağının çevresinde dökülmüş yakıt, motor kapağının arka kenarında yağ
        g.oil.append((wpt(g, (s * 0.86, DECK_Y, -0.98)), 0.16))
        g.oil.append((wpt(g, (xc + s * 0.08, DECK_Y + 0.018, zc - L / 2 + 0.02)), 0.10))
    with g.lvl(1):
        x, z = 0.95, -1.86
        box(Drop(g, DOWN), (x, DECK_Y + 0.01, z), (0.10, 0.02, 0.10), None, PAINT)
        cylp(g, (x, DECK_Y + 0.02, z), (x, DECK_Y + 0.12, z), 0.04, None, PAINT, n=12)
        cylp(g, (x, DECK_Y + 0.12, z), (x, DECK_Y + 0.17, z), 0.022, BLACK_C, BLACK, n=10)
        cylp(g, (x, DECK_Y + 0.17, z), (x, DECK_Y + 0.34, z), 0.006, STEEL_C, STEEL, n=6)
    # Güvertenin cıvatalı kenarları
    for s in (1, -1):
        nut_line(g, (s * (ENG_X - 0.03), DECK_Y, Z_BULK - 0.08), (s * (ENG_X - 0.03), DECK_Y, Z_REAR_TOP + 0.06), 8, UP, 0.02)


def _cut_pipe(g, c, R, yt, tilt, n=16, t=0.004, depth=0.11):
    """Dik boru, üst ucu eğik kesik (kesik düzlemi y = yt + tilt·(z − c.z): öne doğru yükselir, ağız yukarı ve geriye
    bakar): dış yüz, kesik halka, 4 mm et, içinde koyu dip. Alt ucu açık (kutunun içinde)."""
    cx, cy, cz = c
    bm = bmesh.new()
    ang = [2 * math.pi * k / n for k in range(n)]
    P = [(cx + R * math.sin(a), cz + R * math.cos(a)) for a in ang]
    Pi = [(cx + (R - t) * math.sin(a), cz + (R - t) * math.cos(a)) for a in ang]
    top = lambda z: yt + tilt * (z - cz)
    B = [bm.verts.new((x, cy, z)) for (x, z) in P]
    T = [bm.verts.new((x, top(z), z)) for (x, z) in P]
    Ti = [bm.verts.new((x, top(z), z)) for (x, z) in Pi]
    D = [bm.verts.new((x, top(z) - depth, z)) for (x, z) in Pi]
    nt = Vector((0.0, 1.0, -tilt)).normalized()
    for k in range(n):
        k2 = (k + 1) % n
        am = (ang[k] + ang[k2] + (2 * math.pi if k2 == 0 else 0.0)) / 2
        rad = Vector((math.sin(am), 0.0, math.cos(am)))
        for (q, want) in (((B[k], B[k2], T[k2], T[k]), rad), ((T[k], T[k2], Ti[k2], Ti[k]), nt), ((Ti[k], Ti[k2], D[k2], D[k]), -rad)):
            f = bm.faces.new(q)
            f.normal_update()
            if f.normal.dot(want) < 0:
                f.normal_flip()
    g.put(bm, MUF_C, PAINT)
    # İçteki koyu dip (kurum)
    bm = bmesh.new()
    vs = [bm.verts.new((x, top(z) - depth, z)) for (x, z) in Pi]
    f = bm.faces.new(vs)
    f.normal_update()
    if f.normal.y < 0:
        f.normal_flip()
    g.put(bm, SOOT_C, BLACK)
    return Vector((cx, yt, cz)), nt


def flame_traps(g, zr0):
    """İki dik alev söndürücü (Flammentöter; Pz IV'te 1944 sonbaharından): Berlin'deki tareti atılmış Kugelblitz'in arkasından
    (kg.jpg; ölçek avara gerdiricilerinin iç uçlarından, 1,28 m): arka alt levhanın üst yarısında x ±0.40, levhaya flanşlı
    dirsek kutusundan kalkan Ø ~0,15 m borular, üst uçları ~1,45 m'de, geriye bakan eğik kesik; üstte borunun arka üst
    levhaya kelepçesi."""
    R = 0.075
    zp = zr0 - 0.135
    yb, yt, tilt = 0.985, 1.45, 0.33
    for s in (1, -1):
        xp = s * 0.40
        # Dirsek kutusu (levhaya flanşlı, dört cıvata); boru üstünden çıkar
        box(Drop(g, FWD), (xp, 0.905, zr0 - 0.115), (0.22, 0.16, 0.23), MUF_C, PAINT, bev=0.012)
        with g.lvl(1):
            box(Drop(g, FWD), (xp, 0.905, zr0 - 0.008), (0.27, 0.20, 0.016), MUF_C, PAINT, bev=0.003)
            lathe_o(g, (xp, yb - 0.002, zp), 'y', [(R + 0.022, 0.0), (R + 0.022, 0.014), (R + 0.004, 0.018)], 'prof', MUF_C, PAINT, n=16)
        for (a, b) in ((-0.115, -0.08), (0.115, -0.08), (-0.115, 0.08), (0.115, 0.08)):
            nut(g, (xp + a, 0.905 + b, zr0 - 0.016), BACK, 0.016, col=MUF_C)
        o, nt = _cut_pipe(g, (xp, yb, zp), R, yt, tilt)
        EXHAUST_OUT.append((wpt(g, tuple(o)), tuple(g.wdir(tuple(nt))), R))
        # İs: ağzın üstündeki arka üst levha, dirsek kutusunun ek yeri
        for (sx, sy, wx_, hy, kk) in ((xp, yt - 0.04, 0.17, 0.32, 0.85), (xp, yb, 0.13, 0.30, 0.50)):
            p_ = wpt(g, (sx, sy, zr0))
            REAR_SOOT.append((p_[0], p_[1], wx_, hy, kk))
        # Üst kelepçe ve arka üst levhaya giden lama
        yc = 1.335
        zf = zr(yc)
        with g.lvl(1):
            torus(g, (xp, yc, zp), 'y', R + 0.005, 0.0075, MUF_C, PAINT, n=16, m=4)
            box(g, (xp, yc, (zp + R + zf) / 2 + 0.004), (0.045, 0.012, zf - zp - R + 0.016), MUF_C, PAINT)
            box(g, (xp, yc + 0.02, zr(yc + 0.02) - 0.006), (0.08, 0.06, 0.012), MUF_C, PAINT, M=Rx(math.atan2(V_RU.z, V_RU.y)))


def rear(g, spec):
    """Arka alt levha (Borden'daki aracın arkasından; susturucusu sökülmüş, flanşları yerinde): boydan boya susturucu rafı,
    ana susturucu (aracın sağına kayık, iki egzoz flanşından beslenir) ve yardımcı motorun küçük susturucusu (solda, dirsekli
    borudan), dış uçlarda avara gerdiricileri (altıgen uçları içe), altta çekme kancası ve kafes çubuklar, solda cıvatalı kapak,
    sağda marş krankı ağzı, üst köşelerde halat tutucuları, Notek ışığı, sol çamurlukta stop lambası, çamurlukların arka
    payandaları, arka üst levhanın cıvataları."""
    zr0 = Z_REAR
    box(Drop(g, FWD), (0.0, 0.87, zr0 - 0.025), (2 * HULL_X - 0.02, 0.04, 0.05), None, PAINT, bev=0.004)
    if spec.exhaust == 'muffler':
        cx, cy, cz, L, R = -0.25, 1.045, zr0 - 0.235, 0.92, 0.165
        lathe_o(g, (cx, cy, cz), 'x', [(0.0, -L / 2), (0.10, -L / 2 + 0.005), (R - 0.013, -L / 2 + 0.025), (R, -L / 2 + 0.05), (R, L / 2 - 0.05),
                                       (R - 0.013, L / 2 - 0.025), (0.10, L / 2 - 0.005), (0.0, L / 2)], 'prof', MUF_C, PAINT, n=24)
        for dx in (-0.30, 0.30):
            box(Drop(g, FWD), (cx + dx, cy - 0.02, zr0 - 0.04), (0.05, 0.07, 0.08), MUF_C, PAINT)
            with g.lvl(1):
                torus(g, (cx + dx, cy, cz), 'x', R + 0.003, 0.008, MUF_C, PAINT, n=24, m=5)
                nut(g, (cx + dx, cy + R + 0.008, cz), UP, 0.016, col=MUF_C)
        for xp in (-0.58, 0.08):
            cylp(g, (xp, 0.96, zr0), (xp, 0.96, zr0 - 0.11), 0.04, MUF_C, PAINT, n=12, caps=False)
            lathe_o(g, (xp, 0.96, zr0), 'z', [(0.04, 0.0), (0.068, 0.0), (0.068, -0.014), (0.04, -0.014)], 'auto', MUF_C, PAINT, n=12, closed=True,
                    lvl=1)
            nut_ring(g, (xp, 0.96, zr0 - 0.014), BACK, 0.056, 4, 0.016, col=MUF_C, a0=math.pi / 4)
        # Ana susturucunun çıkışı (sağ uçta, aşağı)
        tube(g, [(cx - L / 2 + 0.02, cy - 0.06, cz), (cx - L / 2 - 0.06, cy - 0.10, cz - 0.01), (cx - L / 2 - 0.10, cy - 0.18, cz - 0.02)], 0.036, MUF_C,
             PAINT, n=10, caps=False)
        disc(g, (cx - L / 2 - 0.10, cy - 0.18, cz - 0.02), (-0.45, -0.89, -0.1), 0.035, WIN_C, BLACK, n=10)
        EXHAUST_OUT.append((wpt(g, (cx - L / 2 - 0.10, cy - 0.18, cz - 0.02)), tuple(g.wdir((-0.45, -0.89, -0.1))), 0.035))
        # Is: çıkışın ve susturucunun sıcak ucunun üstü, iki egzoz flanşı, sol uç, bütün susturucunun üstü (yükselen gaz)
        for (sx, sy, wx_, hy, kk) in ((cx - L / 2 - 0.10, cy - 0.18, 0.13, 0.45, 1.0), (cx - L / 2 + 0.02, cy - 0.10, 0.15, 0.75, 0.95),
                                      (-0.58, 0.96, 0.09, 0.60, 0.7), (0.08, 0.96, 0.09, 0.55, 0.6), (cx + L / 2, cy - 0.05, 0.11, 0.50, 0.55),
                                      (cx, cy + R + 0.01, 0.42, 0.55, 0.80), (cx - 0.10, cy - 0.05, 0.75, 0.55, 0.18)):
            p_ = wpt(g, (sx, sy, zr0))
            REAR_SOOT.append((p_[0], p_[1], wx_, hy, kk))
        if spec.aux:
            ax, ay, az, la = 0.42, 1.045, zr0 - 0.12, 0.30
            lathe_o(g, (ax, ay, az), 'x', [(0.0, -la / 2), (0.05, -la / 2 + 0.005), (0.066, -la / 2 + 0.02), (0.066, la / 2 - 0.02),
                                           (0.05, la / 2 - 0.005), (0.0, la / 2)], 'prof', MUF_C, PAINT, n=16)
            tube(g, [(0.21, 0.96, zr0), (0.21, 0.96, zr0 - 0.07), (0.235, 1.01, az), (ax - la / 2 + 0.01, ay, az)], 0.022, MUF_C, PAINT, n=8, caps=False)
            lathe_o(g, (0.21, 0.96, zr0), 'z', [(0.022, 0.0), (0.045, 0.0), (0.045, -0.012), (0.022, -0.012)], 'auto', MUF_C, PAINT, n=10,
                    closed=True, lvl=1)
            tube(g, [(ax + la / 2 - 0.01, ay - 0.02, az), (ax + la / 2 + 0.05, ay - 0.06, az - 0.01), (ax + la / 2 + 0.07, ay - 0.12, az - 0.02)], 0.018,
                 MUF_C, PAINT, n=8, caps=False, lvl=1)
            disc(g, (ax + la / 2 + 0.07, ay - 0.12, az - 0.02), (0.3, -0.95, -0.1), 0.017, WIN_C, BLACK, n=8, lvl=1)
            EXHAUST_OUT.append((wpt(g, (ax + la / 2 + 0.07, ay - 0.12, az - 0.02)), tuple(g.wdir((0.3, -0.95, -0.1))), 0.017))
            for (sx, sy, wx_, hy, kk) in ((ax + la / 2 + 0.07, ay - 0.12, 0.08, 0.40, 0.7), (ax, ay, 0.12, 0.35, 0.3)):
                p_ = wpt(g, (sx, sy, zr0))
                REAR_SOOT.append((p_[0], p_[1], wx_, hy, kk))
            for dx in (-0.09, 0.09):
                box(Drop(g, FWD), (ax + dx, ay - 0.03, zr0 - 0.028), (0.03, 0.05, 0.056), MUF_C, PAINT, lvl=1)
    elif spec.exhaust == 'flame':
        flame_traps(g, zr0)
    # Avara gerdiricileri (dış uçlarda, yatay vida gövdesi, altıgen ayar ucu içe bakar)
    for s in (1, -1):
        with g.at(Sc(s, 1, 1)):
            yt = 0.70
            cylp(g, (0.66, yt, zr0 - 0.06), (0.93, yt, zr0 - 0.06), 0.045, None, PAINT, n=12)
            box(Drop(g, FWD), (0.86, yt, zr0 - 0.035), (0.13, 0.13, 0.07), None, PAINT, bev=0.008)
            cyl(g, (0.64, yt, zr0 - 0.06), 0.052, 0.045, 'x', None, PAINT, n=6)
            with g.lvl(1):
                cylp(g, (0.58, yt, zr0 - 0.06), (0.62, yt, zr0 - 0.06), 0.022, STEEL_C, STEEL, n=8, pat=P_THREAD)
                cylp(g, (0.70, yt, zr0 - 0.06), (0.70, yt, zr0 - 0.11), 0.05, None, PAINT, n=12)
            for yy in (yt + 0.045, yt - 0.045):
                nut(g, (0.90, yy, zr0 - 0.07), BACK, 0.02)
                nut(g, (0.82, yy, zr0 - 0.07), BACK, 0.02)
            # Üst köşede halat tutucusu
            with g.at(M_rl(0.86, 1.10)), g.lvl(1):
                box(Drop(g, (0, 0, -1)), (0, 0, 0.012), (0.07, 0.12, 0.024), None, PAINT, bev=0.004)
                box(g, (0, 0.03, 0.05), (0.05, 0.03, 0.06), None, PAINT, bev=0.004)
                nut(g, (0, -0.04, 0.024), (0, 0, 1), 0.018)
    # Çekme kancası ve altındaki kafes çubuklar (alt ortada)
    with g.at(M_rl(0.0, 0.70)):
        box(Drop(g, (0, 0, -1)), (0, 0, 0.015), (0.30, 0.16, 0.03), None, PAINT, bev=0.004)
        prism(g, [(0.0, -0.045), (0.0, 0.045), (0.11, 0.03), (0.13, 0.0), (0.11, -0.03)], -0.06, 0.06, 'zy', None, PAINT, bev=0.006)
        with g.lvl(1):
            cylp(g, (0, 0.06, 0.09), (0, -0.075, 0.09), 0.018, STEEL_C, STEEL, n=8)
            torus(g, (0, 0.075, 0.09), 'y', 0.026, 0.008, STEEL_C, STEEL, n=10, m=5)
            for yb in (-0.06, -0.10):
                box(Drop(g, (0, 0, -1)), (0, yb, 0.03), (0.66, 0.016, 0.06), None, PAINT)
            for k in range(7):
                box(Drop(g, (0, 0, -1)), (-0.30 + 0.10 * k, -0.08, 0.03), (0.012, 0.055, 0.06), None, PAINT)
        for s in (1, -1):
            nut(g, (s * 0.12, 0.05, 0.03), (0, 0, 1), 0.022)
            nut(g, (s * 0.12, -0.05, 0.03), (0, 0, 1), 0.022)
    # Kapak (solda) ve marş krankı ağzı (sağda)
    with g.at(M_rl(0.27, 0.76)):
        box(Drop(g, (0, 0, -1)), (0, 0, 0.008), (0.12, 0.12, 0.016), None, PAINT, bev=0.004)
        for (a, b) in ((-0.045, -0.045), (0.045, -0.045), (-0.045, 0.045), (0.045, 0.045)):
            nut(g, (a, b, 0.016), (0, 0, 1), 0.015)
    with g.at(M_rl(-0.16, 0.78)):
        lathe_o(g, (0, 0, 0), 'z', [(0.06, 0.0), (0.06, 0.014), (0.048, 0.02), (0.03, 0.022)], 'prof', None, PAINT, n=16)
        disc(g, (0, 0, 0.012), 'z', 0.03, WIN_C, BLACK, n=6)
    # Notek konvoy ışığı (sol üst)
    with g.at(M_rl(0.70, 1.15)), g.lvl(1):
        box(Drop(g, (0, 0, -1)), (0, 0, 0.04), (0.11, 0.07, 0.08), None, PAINT, bev=0.006)
        box(g, (0, 0.042, 0.05), (0.13, 0.012, 0.10), None, PAINT, bev=0.003)
        face(g, [(-0.04, -0.012, 0.0805), (0.04, -0.012, 0.0805), (0.04, 0.012, 0.0805), (-0.04, 0.012, 0.0805)], (0, 0, 1), LENS_C, GLASS)
    # Stop lambası (sol çamurluğun arka ucu)
    with g.lvl(1):
        box(Drop(g, DOWN), (1.30, FENDER_Y + 0.035, FENDER_Z[0] + 0.07), (0.08, 0.06, 0.06), None, PAINT, bev=0.006)
        face(g, [(1.27, FENDER_Y + 0.02, FENDER_Z[0] + 0.0395), (1.33, FENDER_Y + 0.02, FENDER_Z[0] + 0.0395), (1.33, FENDER_Y + 0.05, FENDER_Z[0] + 0.0395),
                 (1.27, FENDER_Y + 0.05, FENDER_Z[0] + 0.0395)], BACK, RED_C, GLASS)
    # Arka üst levhanın cıvataları, çamurluk payandaları
    nrm = tuple(V_RU.cross(Vector((1, 0, 0))))
    for s in (1, -1):
        with g.at(Sc(s, 1, 1)):
            nut_line(g, (ENG_X - 0.05, DECK_Y - 0.03, zr(DECK_Y - 0.03)), (ENG_XB - 0.03, FENDER_Y + 0.05, zr(FENDER_Y + 0.05)), 4, nrm, 0.022)
            with g.lvl(1):
                tube(g, [(1.08, DECK_Y - 0.03, Z_REAR_TOP - 0.03), (FENDER_X - 0.04, FENDER_Y + 0.012, FENDER_Z[0] + 0.05)], 0.011, None, PAINT, n=6)
    nut_line(g, (-0.85, DECK_Y - 0.03, zr(DECK_Y - 0.03)), (0.85, DECK_Y - 0.03, zr(DECK_Y - 0.03)), 8, nrm, 0.022)


def fender_tools(g, spec):
    """Çamurluktaki aletler (Ausf. H düzeni): solda yangın söndürücü, kürek, tel makası, kriko; sağda balta, levye, 2 cm yedek
    namlu kutusu."""
    yt = FENDER_Y + 0.002
    HW, TL = WOOD2_C, BLACK_C
    # Yangın söndürücü (sol, yatık, iki kelepçe)
    xe, ze, re = 1.33, 1.46, 0.06
    ye = yt + re + 0.014
    lathe_o(g, (xe, ye, ze), 'z', [(0.0, -0.26), (0.04, -0.255), (0.058, -0.23), (0.06, -0.20), (0.06, 0.20), (0.055, 0.23), (0.035, 0.25),
                                   (0.0, 0.255)], 'prof', None, PAINT, n=16)
    with g.lvl(1):
        cylp(g, (xe, ye, ze + 0.25), (xe, ye, ze + 0.30), 0.016, BRASS_C, BRASS, n=8)
        box(g, (xe, ye + 0.02, ze + 0.29), (0.02, 0.04, 0.03), BLACK_C, BLACK)
        for dz in (-0.13, 0.13):
            torus(g, (xe, ye, ze + dz), 'z', re + 0.004, 0.006, STEEL_C, STEEL, n=16, m=4, a0=math.radians(-20), a1=math.radians(200))
            box(Drop(g, DOWN), (xe, yt + 0.01, ze + dz), (0.15, 0.02, 0.03), None, PAINT)
    # Kürek (sol): ağız önde, sap arkaya
    xs = 1.09
    with g.lvl(0):
        box(g, (xs, yt + 0.012, 1.18), (0.22, 0.01, 0.27), TL, BLACK, bev=0.003)
        cylp(g, (xs, yt + 0.024, 1.04), (xs, yt + 0.024, 0.34), 0.017, HW, WOOD, n=8)
    with g.lvl(1):
        cylp(g, (xs, yt + 0.02, 1.07), (xs, yt + 0.024, 1.02), 0.022, TL, BLACK, n=8)
        torus(g, (xs, yt + 0.024, 0.28), 'y', 0.05, 0.012, TL, BLACK, n=12, m=5)
        for zz in (0.55, 1.12):
            box(Drop(g, DOWN), (xs, yt + 0.02, zz), (0.07, 0.04, 0.025), None, PAINT)
    # Tel makası (sol, arkada)
    xw = 1.32
    with g.lvl(1):
        for dx in (-0.012, 0.012):
            cylp(g, (xw + dx, yt + 0.02, -0.38), (xw + dx * 2.5, yt + 0.02, 0.10), 0.011, TL, BLACK, n=6)
        box(g, (xw, yt + 0.022, 0.20), (0.05, 0.022, 0.20), TL, BLACK, bev=0.004)
        box(Drop(g, DOWN), (xw, yt + 0.02, -0.10), (0.09, 0.04, 0.025), None, PAINT)
    # Kriko (sol, arka uçta)
    xj, zj = 1.20, -1.98
    cylp(g, (xj, yt + 0.06, zj - 0.17), (xj, yt + 0.06, zj + 0.17), 0.05, None, PAINT, n=12)
    with g.lvl(1):
        box(g, (xj, yt + 0.06, zj - 0.19), (0.13, 0.12, 0.02), None, PAINT, bev=0.004)
        cylp(g, (xj, yt + 0.06, zj + 0.17), (xj, yt + 0.06, zj + 0.22), 0.022, STEEL_C, STEEL, n=8, pat=P_THREAD)
        for dz in (-0.08, 0.08):
            box(Drop(g, DOWN), (xj, yt + 0.02, zj + dz), (0.13, 0.04, 0.025), None, PAINT)
    # Balta (sağ)
    xa = -1.10
    cylp(g, (xa, yt + 0.022, 1.05), (xa, yt + 0.022, 1.74), 0.017, HW, WOOD, n=8)
    box(g, (xa - 0.03, yt + 0.022, 1.76), (0.19, 0.028, 0.07), TL, BLACK, bev=0.004)
    with g.lvl(1):
        prism(g, [(xa - 0.125, 1.725), (xa - 0.175, 1.70), (xa - 0.175, 1.82), (xa - 0.125, 1.795)], yt + 0.012, yt + 0.032, 'xz', TL, BLACK)
        for zz in (1.20, 1.62):
            box(Drop(g, DOWN), (xa, yt + 0.02, zz), (0.07, 0.04, 0.025), None, PAINT)
    # Levye (sağ dış kenar)
    xc = -1.34
    tube(g, [(xc, yt + 0.02, -0.22), (xc, yt + 0.02, 1.02), (xc + 0.02, yt + 0.035, 1.08)], 0.015, TL, BLACK, n=6)
    with g.lvl(1):
        for zz in (0.05, 0.80):
            box(Drop(g, DOWN), (xc, yt + 0.02, zz), (0.06, 0.04, 0.025), None, PAINT)
    # 2 cm yedek namlu kutusu (sağ, iki boru yan yana, kapaklı uçlar)
    if spec.tools == 'wirbelwind':
        for xb in (-1.17, -1.29):
            cylp(g, (xb, yt + 0.058, -1.68), (xb, yt + 0.058, -0.58), 0.052, None, PAINT, n=14)
            with g.lvl(1):
                for (zz, d) in ((-1.68, -1), (-0.58, 1)):
                    lathe_o(g, (xb, yt + 0.058, zz), 'z', [(0.0, 0.0), (0.056, 0.0), (0.056, d * 0.035), (0.045, d * 0.045), (0.0, d * 0.047)][::d],
                            'prof' if d > 0 else 'prof-', None, PAINT, n=14)
        with g.lvl(1):
            for zz in (-1.45, -0.80):
                box(g, (-1.23, yt + 0.06, zz), (0.27, 0.12, 0.03), None, PAINT, bev=0.006)
                box(g, (-1.23, yt + 0.122, zz - 0.02), (0.05, 0.02, 0.025), STEEL_C, STEEL)


def tow_cables(g):
    """Çekme halatları: motor bölmesinin dik yan levhalarında, uçlarında göz, iki tutucu."""
    for s in (1, -1):
        with g.at(Sc(s, 1, 1)):
            x = ENG_X + 0.014
            z0, z1, y = -0.84, -1.92, 1.555
            cable(g, (x, y, z0), (x, y, z1), 0.02, 0.012, CABLE_C, STEEL, n=7, steps=14)
            with g.lvl(1):
                torus(g, (x, y, z0 + 0.045), 'x', 0.036, 0.011, CABLE_C, STEEL, n=12, m=5)
                torus(g, (x, y, z1 - 0.045), 'x', 0.036, 0.011, CABLE_C, STEEL, n=12, m=5)
                for zz in (z0 + 0.1, z1 - 0.1):
                    box(Drop(g, (-1, 0, 0)), (ENG_X + 0.012, y - 0.02, zz), (0.024, 0.05, 0.03), None, PAINT)


def turret_race(g, spec):
    """Kule yuvasının sabit bilezik halkası (taban parçası) ve tavana cıvataları; 'narrow': taretin tabanının altında kalan
    dar bilezik (cıvataları görünmez)."""
    R, zc = spec.ring_r, spec.ring_z
    if spec.race == 'narrow':
        lathe_s(Drop(g, DOWN), (0, ROOF_Y, zc), 'y', [(R, 0.0), (R + 0.06, 0.0), (R + 0.06, 0.025), (R, 0.025)], 'prof', None,
                PAINT, n=64, sectors=8, closed=True)
        return
    lathe_s(Drop(g, DOWN), (0, ROOF_Y, zc), 'y', [(R + 0.03, 0.0), (R + 0.12, 0.0), (R + 0.12, 0.03), (R + 0.03, 0.03)], 'prof', None,
            PAINT, n=64, sectors=8, closed=True)
    nut_ring(g, (0, ROOF_Y, zc), (0, 1, 0), R + 0.16, 24, 0.022)


def fittings(g, spec):
    front_plate(g, spec)
    roof_hatches(g, spec)
    glacis(g, spec)
    nose(g, spec)
    headlight(g, spec)
    engine_deck(g, spec)
    rear(g, spec)
    fender_tools(g, spec)
    tow_cables(g)
    turret_race(g, spec)


# ================================================================ dışa açılan işlevler (araç modülleri çağırır)
def hull(g, spec):
    """Bütün gövde (taban parçası): kabuk, çamurluklar, yürüyüş takımı (iki yan), takıntılar."""
    TRACK_LINKS.clear()
    EXHAUST_OUT.clear()
    REAR_SOOT.clear()
    with g.at(Tr(0.0, 0.0, -spec.ring_z)):
        hull_body(g, spec)
        for s in (1, -1):
            fender(g, s, spec)
            with g.at(Sc(s, 1, 1)):
                running_gear(g, spec)
        fittings(g, spec)


def wheels_of(spec):
    """Yürüyüş takımının tekerleri (|x|, z, y, R) oyun ekseninde (gövde ring_z kadar geride): çamur kancası için."""
    iz = track_pins(spec)[1]
    w = [(TRACK_X, z, WHEEL_Y, WHEEL_R) for z in WHEELS_Z]
    w += [(TRACK_X, z, ROLLER_Y, ROLLER_R) for z in spec.roller_z]
    w += [(TRACK_X, SPROCKET[0], SPROCKET[1], 0.43), (TRACK_X, iz, IDLER[1], IDLER_R)]
    return [(x, z - spec.ring_z, y, R) for (x, z, y, R) in w]


# ================================================================ boya katmanları (araç modülünün paint kancası çağırır)
# 1944–45 sahası: Dunkelgelb üstüne Olivgrün ve Rotbraun (püskürtme, yumuşak kenar), Zimmerit, Balkenkreuz; çamur, toz, is, pas.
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
    def camo(self, ii, cov=(0.30, 0.25), w=0.018, q=None, seed=0.0):
        """Üç renk kamuflajın katsayıları (ii dokularında): Olivgrün (ao) ve Rotbraun (ar). Alanı çarpıtılmış, eğik ve
        uzamış lekeler (0,5–1,2 m; araca püskürtülmüş gibi yüzden yüze sürer); kenar yumuşak (~3–5 cm) ve zerrecikli,
        boya yer yer ince. Eşikler örtme oranından (cov) ya da q'dan."""
        P = self.P
        x, y, z = self.x[ii], self.y[ii], self.z[ii]
        wx = x + 0.55 * (P.fbm(x * 0.5 + 3.1 + seed, y * 0.5, z * 0.5 + 1.3, 2) - 0.5)
        wy = y + 0.40 * (P.fbm(x * 0.5 + 7.7, y * 0.5 + 2.2 + seed, z * 0.5, 2) - 0.5)
        wz = z + 0.55 * (P.fbm(x * 0.5, y * 0.5 + 5.5, z * 0.5 + 4.4 + seed, 2) - 0.5)
        fo = P.fbm(wx * 0.95 + 11.0 + seed, wy * 1.5 + 0.45 * wz + 0.25 * wx, wz * 0.8 + 3.0, 3)
        fr = P.fbm(wx * 1.05 + 23.0 + seed, wy * 1.6 - 0.40 * wz + 5.0, wz * 0.9 + 17.0, 3)
        sp = P.fbm(x * 150 + 1.3, y * 150 + 7.1, z * 150 + 3.3, 1)
        jit = 0.030 * (0.55 * (self.hi[ii] - 0.5) + 0.45 * (sp - 0.5))
        if q is None:
            qo = float(np.quantile(fo, 1 - cov[0]))
            rest = fo < qo
            qr = float(np.quantile(fr[rest], max(0.0, 1 - cov[1] / max(1e-3, 1 - cov[0])))) if rest.any() else 2.0
        else:
            qo, qr = q
        dens = 0.86 + 0.14 * P.fbm(x * 3 + 5.0, y * 3 + 1.0, z * 3 + 2.0, 2)
        ao = _ss(-w, w, fo - qo + jit) * dens
        ar = _ss(-w, w, fr - qr + jit) * (1 - ao) * dens
        return ao.astype(np.float32), ar.astype(np.float32), (qo, qr)

    def paint_camo(self, ii, k, ao, ar, base=DGELB, olive=OLIV, red=ROTB):
        b, o, r = self.lin(base), self.lin(olive), self.lin(red)
        col = b[None] * (1 - ao - ar)[:, None] + o[None] * ao[:, None] + r[None] * ar[:, None]
        self.C[ii] = col * k[:, None]

    def recolor(self, ii, k, col=DGELB):
        self.C[ii] = self.lin(col)[None] * k[:, None]

    # ---- Zimmerit
    def zimmerit(self, ii, rows=0.10, pitch=0.032, amp=0.0022, stroke=0.13, base=0.0035, seed=0.0, chip=0.74):
        """Zimmerit macunu (H'ye): yatay sıralar (~10 cm, sıradan sıraya biraz farklı) halinde mala dişi izleri (dik sırtlar;
        her mala vuruşunda başka boy, evre ve eğim), sıraların arasında ince oluk, macunun pürüzü. Kopmuş yerler küçük (3–8 cm),
        altta daha çok: çoğu yeniden boyamadan önce kopmuş (düz levha, kamuflaj rengi), azı sahada (astar ve pas, ince kırık
        kenar). Sırt aralığı gerçekte ~1 cm; doku yoğunluğunda (≈ 90 px/m) okunsun diye 3,2 cm.
        Döner (gölge 0..1, eski kopuk, yeni kopuk, kırık kenar)."""
        P = self.P
        x, y, z = self.x[ii], self.y[ii], self.z[ii]
        nx, nz = self.nx[ii], self.nz[ii]
        hl = np.sqrt(nx * nx + nz * nz)
        ok = hl > 0.25
        tx = np.where(ok, nz / np.maximum(hl, 1e-6), 1.0)
        tz = np.where(ok, -nx / np.maximum(hl, 1e-6), 0.0)
        u = x * tx + z * tz
        wob = 0.026 * (P.fbm(u * 1.3 + 3.0 + seed, y * 1.6 + 1.0, (x + z) * 0.4, 2) - 0.5)
        rv = (y + wob) / rows
        row = np.floor(rv)
        fv = rv - row
        stk = stroke * (0.62 + 0.76 * _hash(row, 8.3 + seed))
        sidx = np.floor((u + _hash(row, 3.1 + seed) * stk) / stk)
        ph = _hash(row * 7.0 + sidx * 1.37, 1.7 + seed)
        sl = (_hash(row * 3.0 + sidx * 0.73, 5.3 + seed) - 0.5) * 0.6
        t = u / pitch + ph * 9.0 + sl * (fv - 0.5) * 3.0 + 0.3 * (self.hi[ii] - 0.5)
        ridge = (0.5 + 0.5 * np.sin(2 * np.pi * t)) ** 1.3
        band = _ss(0.0, 0.12, fv) * (1 - _ss(0.88, 1.0, fv))
        rough = P.fbm(x * 60 + 1.0, y * 60 + 2.0, z * 60 + 3.0, 2) - 0.5
        hgt = base + amp * (0.25 + 0.75 * ridge) * (0.45 + 0.55 * band) + 0.0006 * rough - 0.0012 * (1 - band)
        cn = P.fbm(x * 13.0 + 2.0 + seed, y * 13.0 + 4.0, z * 13.0 + 1.0, 3)
        thr = chip - 0.06 * np.clip((1.05 - y) / 0.6, 0, 1)
        kop = cn > thr
        new = P.fbm(x * 3.0 + 9.0 + seed, y * 3.0 + 1.0, z * 3.0 + 6.0, 2) > 0.60
        kop_new = kop & new
        kop_old = kop & ~new
        edge = (cn > thr - 0.010) & ~kop & new
        self.H[ii] += np.where(kop, 0.0, hgt).astype(np.float32)
        shade = np.clip(0.55 * ridge * (0.5 + 0.5 * band) + 0.45 * band, 0, 1).astype(np.float32)
        return shade, kop_old, kop_new, edge

    def zim_colour(self, ii, shade, kop_old, kop_new, edge):
        """Zimmerit'in rengi (kamuflajdan sonra): sırtlar açık, oluklar koyu; eski kopukta düz boya, yeni kopukta astar ve pas,
        ince kırık kenarda boyasız macun."""
        self.C[ii] = self.C[ii] * (0.88 + 0.15 * shade)[:, None]
        jo = ii[kop_old]
        if len(jo):
            self.C[jo] = self.C[jo] * 0.94
        jj = ii[kop_new]
        if len(jj):
            r = self.nz_(jj, 25.0, (1.0, 2.0, 3.0), 2)
            col = self.lin(PRIMER_C)[None] * (1 - 0.5 * r)[:, None] + self.lin(0x4A4642)[None] * (0.5 * r)[:, None]
            self.C[jj] = col * (0.8 + 0.4 * self.hi[jj])[:, None]
        self.mixc(ii[edge], self.lin(ZIM_RAW), 0.35)

    # ---- işaretler
    def cross(self, ii, c, n, span, up=(0.0, 1.0, 0.0), arm=0.22, white=0.053, seed=0.0):
        """Balkenkreuz (1943 sonrası): siyah haç, kollarının kenarında beyaz L şeritler, kol uçları açık; şablon kenarı hafif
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
        win = (outer | inner) & (aa > 0.034) & (aa < 0.081) & (sa < 0.026)
        gap = (sa > L2 - 0.0028) & ~horn & ~pinh
        lugd = np.minimum(np.minimum(np.abs(aa - 0.034), np.abs(aa - 0.07)), np.abs(aa - 0.15))
        lug = (sa > L2 - 0.022) & (outer | side) & (lugd < 0.0025)
        path = inner & (aa > 0.045) & (aa < 0.125)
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
        up_ = Ly > 0.75
        fac = np.where(low, 1.0, np.where(up_, 0.72, 0.85)) * mudk
        mn = self.nz_(ii, 5.0, (2.0, 7.0 + seed, 3.0), 3)
        amt = (0.95 * rec + 0.55 * (win & outer) + 0.55 * side + 0.7 * (inner & (aa > 0.13)) + 0.22 * outer + 0.15 * horn)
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
        low = _ss(0.80, 0.05, y)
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
        sot = 0.45 * _ss(1.10, 0.90, y)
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


def weather_pz4(Q, spec, base_mask, mud=1.0, dust=1.0, seed=0.0):
    """Ortak gövde kirlenmesi (kamuflajdan sonra): palet, yürüyüş takımı ve alt gövdede çamur, çamurluk altında kabuk, lastik
    bandajlarda toz ve çamur, susturucu pası, egzoz isi, toz, ayak izleri. base_mask: taban parçası dokuları. Gövde ölçüleriyle
    yapılan seçimler gövde z'siyle (zh = z + ring_z)."""
    pnt = Q.cls == PAINT
    zh = Q.z + np.float32(spec.ring_z)
    trk = base_mask & Q.mark(TRACK_C)
    Q.tracks(np.flatnonzero(trk), mudk=mud, seed=seed)
    mufm = base_mask & Q.mark(MUF_C)
    Q.muffler(np.flatnonzero(mufm), outs=[(o, r) for (o, d, r) in EXHAUST_OUT], seed=seed)
    tyre = base_mask & Q.mark(TYRE_C) & (Q.cls == RUBBER)
    ti = np.flatnonzero(tyre)
    # Lastik: koyu kauçuk görünür kalır; yanlarda ince toz, üste bakan yüzde biraz çok (koşucunun tozu lastiğe gelmesin diye
    # aşağıda EARTH yapılır: tozu ve çamuru burada verilir)
    Q.mixc(ti, Q.lin(0x8A857B)[None] * (0.8 + 0.4 * Q.hi[ti])[:, None],
           0.10 + 0.20 * Q.nz_(ti, 6.0, (3.0, 1.0, 2.0), 2) + 0.18 * np.clip(Q.ny[ti], 0, 1))
    rest = base_mask & ~trk & ~mufm & Q.cover
    # Alt gövdenin kiri (yan, burun, arka; çamurluk çizgisinin altı): yağlı, tozlu, girintide koyu
    lo = rest & pnt & (Q.y < 1.22)
    li = np.flatnonzero(lo & ((np.abs(Q.x) > HULL_X - 0.03) | (zh > 2.2) | (zh < Z_REAR + 0.05)))
    onw = np.zeros(len(li), bool)
    for (xc, zc, yc, R) in wheels_of(spec):
        onw |= (np.abs(np.abs(Q.x[li]) - xc) < 0.26) & ((Q.z[li] - zc) ** 2 + (Q.y[li] - yc) ** 2 < (R * 1.04) ** 2)
    Q.grime(li[~onw], top=1.18, k=0.58 * mud, seed=seed)
    Q.grime(li[onw], top=1.18, k=0.22 * mud, seed=seed + 3.0)
    gi = np.flatnonzero(rest & (Q.y < 1.3) & ((np.abs(Q.x) > HULL_X - 0.02) | (Q.y < 0.8)))
    amt = Q.gear_mud(gi, wheels_of(spec), k=mud, seed=seed)
    Q.apply_mud(gi, amt, film=0.18, cake=0.60, dry=MUD_MID)
    # Lastik bandajların altı: çamur
    tl = np.flatnonzero(tyre & (Q.y < 0.24))
    Q.apply_mud(tl, np.clip(_ss(0.24, 0.02, Q.y[tl]) * (0.4 + 0.8 * Q.nz_(tl, 9.0, (1.0, 5.0, 3.0), 2)), 0, 1) * mud, film=0.25, cake=0.7,
                dry=MUD_MID)
    Q.set_cls(ti, EARTH)
    Q.GL[ti] += 0.06
    # Çamur benekleri: dik yüzlerde (alt gövde, yürüyüş takımı, burun ve arka levha, çamurluk kenarı)
    Q.spatter(np.flatnonzero(rest & (Q.cls == PAINT) & (np.abs(Q.ny) < 0.55) & (Q.y < 1.30)), k=mud, top=1.25, seed=seed)
    # Çamurluğun altı ve iç kenarı: tekerlerin attığı çamur kabuk bağlar
    fu = rest & (Q.ny < -0.5) & (np.abs(Q.x) > HULL_X) & (np.abs(Q.x) < FENDER_X + 0.01) & (Q.y > 1.05) & (Q.y < 1.24)
    fi = np.flatnonzero(fu)
    Q.apply_mud(fi, np.clip(0.5 + 0.55 * Q.nz_(fi, 5.0, (4.0, 1.0, 6.0), 3), 0, 1) * mud, wet=0.35)
    # Çamurluk uçları: paletin ön ve arkadan attığı çamur (üst yüzde ve dış kenarda, uca doğru artan)
    fe = rest & (Q.cls == PAINT) & (np.abs(Q.x) > HULL_X + 0.02) & (Q.y > 1.05) & (Q.y < 1.30) & ((zh > 1.9) | (zh < -1.6))
    fj = np.flatnonzero(fe)
    ze = np.where(zh[fj] > 0, _ss(1.9, 2.75, zh[fj]), _ss(-1.6, -2.3, zh[fj]))
    Q.apply_mud(fj, np.clip(ze * (0.35 + 0.8 * Q.nz_(fj, 6.0, (2.0, 9.0, 4.0), 3)), 0, 1) * mud, wet=0.25)
    # Burnun alt levhası ve çeki kancaları; arka levhanın altı: paletin ve tekerlerin attığı çamur (aşağı ve yanlara doğru artar)
    for (zm_, sg) in ((2.2, 1), (Z_REAR + 0.05, -1)):
        no = rest & (Q.cls == PAINT) & (sg * (zh - zm_) > 0) & (Q.y < 1.12) & (sg * Q.nz > 0.2)
        nj = np.flatnonzero(no)
        if len(nj):
            na = _ss(1.12, 0.50, Q.y[nj]) * (0.20 + 0.95 * Q.nz_(nj, 5.0, (3.0, 7.0, 1.0 + sg), 3)) + 0.30 * _ss(0.45, 0.85, np.abs(Q.x[nj]))
            Q.apply_mud(nj, np.clip(na, 0, 1) * mud * (1.0 if sg > 0 else 0.7), wet=_ss(0.9, 0.4, Q.y[nj]) * 0.6, dry=MUD_MID)
    # Toz (boyalı yüzler)
    di = np.flatnonzero(rest & pnt & (Q.cls == PAINT))
    dw = np.zeros(len(di), bool)
    for (xc, zc, yc, R) in wheels_of(spec):
        dw |= (np.abs(np.abs(Q.x[di]) - xc) < 0.26) & ((Q.z[di] - zc) ** 2 + (Q.y[di] - yc) ** 2 < (R * 1.04) ** 2)
    Q.dust(di[~dw], k=0.32 * dust)
    Q.dust(di[dw], k=0.10 * dust)      # tekerlerde çamurun rengi kalsın (koşucu da yere yakın her yüzü tozlar)
    # Egzoz isi: arka levhada (susturucunun ek yerlerinden yükselen) ve çıkışın çevresinde (alt arka, avara)
    ri = np.flatnonzero(base_mask & ~mufm & (zh < Z_REAR_TOP + 0.02) & (Q.nz < -0.45))
    Q.rear_soot(ri, REAR_SOOT, seed=seed)
    bi = np.flatnonzero(base_mask & ~mufm & (zh < Z_REAR + 0.1))
    for (o, d, r) in EXHAUST_OUT:
        c = Vector(o) + Vector(d) * 0.04
        Q.soot(bi, tuple(c), 0.45 if r > 0.025 else 0.22, up=1.9, k=0.85)
    # Ayak basılan yerler (çamurluk üstü, gövde yanına yakın ve önde)
    wi = np.flatnonzero(base_mask & (Q.pat == P_TREAD) & (Q.ny > 0.8))
    Q.walkway(wi)
