"""aa128: 12,8 cm Flak 40 tek namlu, sabit kaide (Sockellafette) üzerinde: beton mevzinin yuvasına oturmuş çelik yatak levhası
(Bettungsplatte), kavisli etekli kaide, üst kundak, beşik, namlu (ayrıntılı model, 2026-12-23).

Kaynaklar (ayrıntılar S/hava/veri/mevcut_aa128.md, S/hava/cikti/aa128/plan.md ve RAPOR.md):
- COEOM (Catalog of Enemy Ordnance Materiel, 1945): muylu yüksekliği 2,324 m, namlu 7,835 m (L/61), geri tepme 36–51 in,
  −3…+88°, geri getirici namlunun üstünde, fren altında, denge silindirleri muylunun hemen önünden yağ motorlarının kutusunun ön
  kenarına, yükseliş ve dönüş sağda (nişancılar topa dönük oturur), tapa makinesi ve doldurma düzeni 10,5 cm Flak ile aynı.
- TM-E 30-451 (1945): yatay sürgülü kama sağa açılır, elektrikle ateşleme, namlu girişinde iki yatay lastik makaralı motorlu sürme.
- RB307 (Luftwaffe): yatak levhası, kaide cıvata çemberi 880 mm, nişan dürbünü yüksekliği levhanın üstünden 1,72 m.
- Koblenz müze levhası: "Flachkeilverschluss für elektrische Abfeuerung mit Schubkurbelantrieb", 12 atım/dk, Flakzielfernrohr 20.
- Fotoğraflar S/hava/ref/aa128/01–12: 05 yandan profil 0°'de (72 px/m; kama yüzü 254 px, ağız 818 px), 07 ve 12 sağ yan, 08 sağ
  arka üst, 10 ve 11 arka ve kaide, 02 kule mevzisi (yuvadaki yatak levhası), 04 kalaslı çukur, 06 yüksek açıda alttan.
Düzen (oyun ekseni: +x nişancının solu, z namlu): sağda arka (yükseliş) ve ön (dönüş) mevzi: dişli kutusu, motor, üç el çarkı, iki
  kadranlı alıcı, kollu oturak, iki ayak pedalı; ön mevzide siyah dürbün gövdesi ve doğrudan atış dürbünü; sağda dişli yükseliş
  yayı, beşiğin sağ arkasında yüksek kutu; solda tapa makinesi ve korkuluklu arka platform; iki yanda kutu kesitli denge silindiri
  (ref 09 solda da gösterir).
Tahminler: muylu dönüş ekseninin 1,20 m arkasında, kama yüzü muylunun 0,30 m arkasında, oluk ve tapa makinesi 88°'de yere değmesin
  diye kısa (kama yüzünün 1,66 m arkasına dek; demiryolu topunda ~2,9 m), silindirlerin ve sürme makaralarının namluyla geri
  teptiği, denge silindiri noktaları, mevzilerin yerleri ve boyları, yatak levhası ve beton boyları.
Boya: RAL 7021 dunkelgrau (Heeresmitteilungen 1940 Nr. 864; oyunun Alman rengi). Topa özgü belge yok; müzedeki kum rengi sonradan.
"""
import math
import os
import random
from toplar_kit import *
import toplar_kit as _K

# Küçük pahlar geometride kurulmaz (her pah şeridi UV'de ayrı ada; pişirmenin Bevel düğümü kenarı yuvarlar). Yalnız bu süreçte.
BEV_MIN = 0.006
_bevel_bm = _K.bevel_bm


def _bevel_min(bm, off, *a, **k):
    if off < BEV_MIN:
        return
    return _bevel_bm(bm, off, *a, **k)


_K.bevel_bm = _bevel_min

# ---------------------------------------------------------------- sabitler
BOYA = 0x4A4F51        # RAL 7021 dunkelgrau: oyunun Alman topu rengi (GUN_PAINT 'ger')
PRIMER = 0x5C3A2E      # kırmızı-kahve astar (aa88 gibi)
RUST = 0x6B3B1F
DUST = 0x8E877A        # gri-kahve beton ve toprak tozu
MUD = 0x55493A
WEAR = 0.85            # sabit mevzide bakımlı ama kullanılmış
BEVEL = 0.01
SOOT = 0.9
SHARP = 38
UV_SHAPE = 'CONCAVE'
LOD_TRIS = (18000, 3200)

TY, TZ = 2.324, -1.20                      # muylu ekseni: yerden yükseklik (COEOM 91,5 in), dönüş ekseninin arkasında (tahmin)
PITCH = (0.0, TY, TZ)
BF = -0.30                                 # kama yüzü (muyludan; tahmin: "almost in line with the breechblock")
MZ = 7.535                                 # ağız: 7,835 − 0,30 (ref 05 ölçeğinde 818 px ile uyuşur)
TIP = (0.0, 0.0, MZ)
ELEV = (-3.0, 88.0)                        # COEOM, TM-E, levha
RECOIL = (1.295, 0.914)                    # COEOM 36–51 in (açılar yazmıyor: uzunu 0°'de, kısası 88°'de)

RU_Y, RU_R, RU_Z1 = 0.41, 0.157, 2.18      # geri getirici (üstte): eksen, yarıçap, ön ucu (ref 05)
BU_Y, BU_R, BU_Z1 = -0.43, 0.135, 2.70     # fren (altta)
CY0 = -0.25                                # silindirlerin arka ucu
CK0, CK1 = 0.24, 0.27                      # beşik yanakları |x|
CBH = 0.66                                 # beşik kutusunun yarı yüksekliği
CZ0, CZ1 = -0.42, 0.40                     # beşik kutusu (önde kılavuz levhası)
TR1 = -1.96                                # oluğun arka ucu
TRF = (-0.27, -0.24)                       # oluk tabanı
BM = (-0.38, -0.25, -0.50, -0.10)          # sağ kutu kiriş (geri tepme ölçeği üstünde)
BRG = (-1.80, -1.92)                       # arka köprü (piston çubuklarının bağlandığı)
FS_X, FS_Y, FS_R = 0.425, -0.04, 0.12      # tapa makinesi (solda)
ARC_X = (-0.47, -0.42)                     # yükseliş yayı (sağda)
ARC_R, ARC_A = 0.97, (244.0, 341.0)
PIN_PHI, PIN_D = 250.0, 1.02               # yükseliş pinyonu: dünyadaki açısı, muyludan uzaklığı
TP = (-0.4172, 0.4172)                     # dönüş pinyonu (x, z): kaide dişlisinden 0,59 m
EQ_X = 0.74                                # denge silindirleri |x|
EQ_A = (1.92, 0.42)                        # A (kundak, ön kutunun üstündeki mafsal kutusu): y, z
EQ_B = (0.0, 0.48)                         # B (beşik krankı): muyludan dy, dz (refs 07, 01: muylunun hemen önü)
FB = (-0.53, 0.53, 1.10, 1.30, -0.55, 0.95)   # alt kundak kutusu (önde sağ mevzinin kutusuna dek)
CS = (-0.53, 0.53, 1.30, 1.60, -0.25, 0.95)   # yağ motorlarının kutusu ve ön kutu
FR0, FR1 = 0.505, 0.53                     # yan levhalar |x|
EB = (-0.78, -0.53, 1.16, 1.60, -0.78, -0.22)   # arka (yükseliş) dişli kutusu
FG = (-0.78, -0.53, 1.16, 1.60, 0.56, 0.98)     # ön (dönüş) dişli kutusu
SC = (-0.83, 1.92, 0.80)                   # dürbün mili (ön mevzide; RB307: levhanın 1,72 m üstü)

G0, GR = 0.05, 0.02                        # beton üstü, yuva tabanı
BP0, BP1, BPR = 0.02, 0.20, 0.96           # yatak levhası (ref 02: kalın halka, üst kenarında saplamalar)
PAD_R, REC_R = 1.75, 1.00
PF = BP1 + 0.045                           # kaide flanşının üstü
STUD_R = 0.885                             # ankraj saplamaları

# renkler
CONC = 0x9C978C
HAND = 0x4D5254        # elle aşınan yerler (jant, korkuluk, tutamak): boya kancası bulur
D = 0x2E3133           # koyu çelik
RUBC = 0x1B1C1D        # lastik kablo ve hortum
PROJ = 0x3A3D3F        # mermi gövdesi (boyası belirsiz: koyu çelik, aa88 gibi)
FUZE = 0xA9A391
BRONZE = 0x8C6A3A      # kılavuz burçları

rnd = random.Random(12840)
UP, DOWN = (0, 1, 0), (0, -1, 0)
FRONT, REAR = (0, 0, 1), (0, 0, -1)
LEFT, RIGHT = (1, 0, 0), (-1, 0, 0)


def pinion_c():
    a = math.radians(PIN_PHI)
    return (-0.445, TY + PIN_D * math.sin(a), TZ - PIN_D * math.cos(a))


# ================================================================ yardımcılar (mg4, aa120 ile aynı yollar)
def lerp(a, b, t):
    return a + (b - a) * t


def at_phi(R, deg):
    """Beşikte muyluya göre (z, y): 0 arka, 90 yukarı, 180 ön, 270 aşağı."""
    a = math.radians(deg)
    return (-R * math.cos(a), R * math.sin(a))


_kit_hexnut = hexnut


def hexnut(g, c, normal, s, h=None, col=None, cls=PAINT, washer=True, lvl=2):
    _kit_hexnut(g, c, normal, s, h=h, col=col, cls=cls, washer=washer, lvl=lvl)


def nut(g, c, normal, s, h=None, col=None, cls=PAINT, washer=False, lvl=2):
    """Hafif altıgen somun (altı açık, yüzeye oturur)."""
    h = h or s * 0.55
    base = h * 0.24 if washer else 0.0
    R = s / math.sqrt(3)
    with g.at(Tr(*c) @ frame(normal)):
        if washer:
            lathe(g, (0, 0, 0), 'z', [(s * 0.82, 0.0), (s * 0.82, base), (0.0, base)], col, cls, n=10, lvl=lvl)
        lathe(g, (0, 0, 0), 'z', [(R, base), (R, base + h * 0.88), (R * 0.72, base + h), (0.0, base + h)], col, cls, n=6, lvl=lvl,
              a0=math.pi / 6)


def nut_ring(g, c, axis, R, n, s, col=None, cls=PAINT, a0=0.0, lvl=2, washer=False):
    M = Tr(*c) @ frame(axis)
    nrm = tuple(M.to_3x3() @ Vector((0, 0, 1)))
    for k in range(n):
        a = a0 + 2 * math.pi * k / n
        nut(g, tuple(M @ Vector((R * math.cos(a), R * math.sin(a), 0))), nrm, s, col=col, cls=cls, washer=washer, lvl=lvl)


def nut_line(g, p0, p1, n, normal, s, col=None, cls=PAINT, lvl=2, washer=False):
    p0, p1 = Vector(p0), Vector(p1)
    for k in range(n):
        nut(g, tuple(p0.lerp(p1, k / max(1, n - 1))), normal, s, col=col, cls=cls, lvl=lvl, washer=washer)


def rv(g, c, normal, r, col=None, cls=PAINT, lvl=2):
    lathe(g, (0, 0, 0), 'z', [(r, 0.0), (r * 0.5, r * 0.25), (0.0, r * 0.33)], col, cls, n=6, M=Tr(*c) @ frame(normal), lvl=lvl)


def rv_line(g, p0, p1, n, normal, r=0.007, col=None, cls=PAINT, lvl=2):
    p0, p1 = Vector(p0), Vector(p1)
    for k in range(n):
        rv(g, tuple(p0.lerp(p1, k / max(1, n - 1))), normal, r, col, cls, lvl)


class Drop:
    """Kitin biçimini verilen yönlere bakan düz yüzleri silinmiş olarak ekler (gizli yüz pişirmede kara kalır)."""

    def __init__(self, g, *dirs):
        self._g, self._dirs = g, [Vector(d).normalized() for d in dirs]

    def __getattr__(self, name):
        return getattr(self._g, name)

    def put(self, bm, *a, **k):
        bm.normal_update()
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if any(f.normal.dot(d) > 0.95 for d in self._dirs)], context='FACES')
        self._g.put(bm, *a, **k)


def tag1(g, c, normal, up, w, h, rivets=True, lvl=1):
    """Künye levhası düzey 1'de, arka yüzü silinmiş; perçinleri düzey 2'de."""
    old = g._lvl
    g._lvl = min(old, lvl)
    try:
        tag(Drop(g, (0, 0, -1)), c, normal, up, w, h, rivets=False, lvl=lvl)
    finally:
        g._lvl = old
    if rivets:
        with g.at(basis(c, normal, up)):
            for sx in (-1, 1):
                for sy in (-1, 1):
                    rivet(g, (sx * (w / 2 - 0.007), sy * (h / 2 - 0.007), 0.003), (0, 0, 1), 0.003, 0xA8AAA6, BRIGHT, lvl=2)


def quad_strip(g, rows, col=None, cls=PAINT, pat=None, lvl=None, closed=False, out=None):
    bm = bmesh.new()
    V = [[bm.verts.new(tuple(p)) for p in r] for r in rows]
    for i in range(len(V) - 1):
        A, B = V[i], V[i + 1]
        m = len(A)
        for j in range(m if closed else m - 1):
            j2 = (j + 1) % m
            try:
                bm.faces.new((A[j], A[j2], B[j2], B[j]))
            except ValueError:
                pass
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
    """İnce levha iki ayrı ada: a1 yüzü ve kenarları (dış), a0 yüzü (iç)."""
    ax = _AX[plane] * (1.0 if a1 > a0 else -1.0)
    loops = [list(outer)] + [list(h) for h in holes]
    tris = tessellate_polygon([[Vector((p[0], p[1], 0)) for p in lp] for lp in loops])
    allp = [p for lp in loops for p in lp]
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
                    nx, ny = (dy, -dx) if (ccw == (li == 0)) else (-dy, dx)
                    try:
                        want.append((bm.faces.new((vs[off + i], vs[off + j], ws[off + j], ws[off + i])), Vector(pl3(plane, (nx, ny), 0.0))))
                    except ValueError:
                        pass
                off += k
        for f, d in want:
            f.normal_update()
            if f.normal.dot(d) < 0:
                f.normal_flip()
        g.put(bm, col, cls, pat, lvl=lvl)


def disc(g, c, axis, r1, r0=0.0, n=24, col=None, cls=PAINT, pat=None, lvl=None, a0=0.0, a1=None):
    """Tek yüzlü düz disk ya da halka; yüzü axis yönüne bakar."""
    M = Tr(*c) @ frame(axis)
    full = a1 is None
    a1 = 2 * math.pi if full else a1
    cnt = n if full else n + 1
    bm = bmesh.new()

    def ring_(r):
        return [bm.verts.new(tuple(M @ Vector((r * math.cos(a0 + (a1 - a0) * k / n), r * math.sin(a0 + (a1 - a0) * k / n), 0.0))))
                for k in range(cnt)]

    O = ring_(r1)
    if r0 > 1e-6:
        I = ring_(r0)
        for k in range(n):
            k2 = (k + 1) % cnt
            bm.faces.new((O[k], O[k2], I[k2], I[k]))
    else:
        cc = bm.verts.new(tuple(M @ Vector((0, 0, 0))))
        for k in range(n):
            bm.faces.new((cc, O[k], O[(k + 1) % cnt]))
    want = M.to_3x3() @ Vector((0, 0, 1))
    for f in bm.faces:
        f.normal_update()
        if f.normal.dot(want) < 0:
            f.normal_flip()
    g.put(bm, col, cls, pat, lvl=lvl)


def bore(g, r, z0, z1, n=24, lvl=None):
    """Namlu ağzının içi: içe bakan boru ve dipte koyu disk (arka yüzü görünmesin)."""
    rows = [[(r * math.cos(2 * math.pi * k / n), r * math.sin(2 * math.pi * k / n), zz) for k in range(n)] for zz in (z0, z1)]
    quad_strip(g, rows, STEEL_C, STEEL, lvl=lvl, closed=True, out=lambda p: (-p.x, -p.y, 0.0))
    disc(g, (0, 0, z0), FRONT, r, n=n, col=0x111213, cls=BLACK, lvl=lvl)


def smooth(pts, k=4):
    P = [Vector(p) for p in pts]
    out = []
    for i in range(len(P) - 1):
        p0 = P[i - 1] if i > 0 else P[i] * 2 - P[i + 1]
        p1, p2 = P[i], P[i + 1]
        p3 = P[i + 2] if i + 2 < len(P) else P[i + 1] * 2 - P[i]
        for s in range(k):
            t = s / k
            t2, t3 = t * t, t * t * t
            out.append(0.5 * ((p1 * 2) + (p2 - p0) * t + (p0 * 2 - p1 * 5 + p2 * 4 - p3) * t2 + (p1 * 3 - p0 - p2 * 3 + p3) * t3))
    out.append(P[-1])
    return out


def rcable(g, pts, r=0.012, clips=(), lvl=1, col=RUBC, k=4):
    """Lastik kablo ya da hortum; clips: kelepçe noktaları (nokta indisi)."""
    P = smooth(pts, k)
    tube(g, P, r, col, RUBBER, n=7, lvl=lvl)
    for i in clips:
        i = min(len(P) - 2, max(1, i * k))
        d = (P[i + 1] - P[i - 1]).normalized()
        with g.at(Tr(*P[i]) @ frame(d)):
            torus(g, (0, 0, 0), 'z', r + 0.003, 0.0025, STEEL_C, STEEL, n=8, m=4, lvl=2)


def hull2(c0, r0, c1, r1, n0=14, n1=8):
    """İki daireyi saran çokgen (krank kolu, kulak) 2B düzlemde."""
    dz, dy = c1[0] - c0[0], c1[1] - c0[1]
    d = math.hypot(dz, dy)
    al = math.atan2(dy, dz)
    be = math.acos(max(-1.0, min(1.0, (r0 - r1) / d)))
    pts = [(c1[0] + r1 * math.cos(al - be + 2 * be * k / n1), c1[1] + r1 * math.sin(al - be + 2 * be * k / n1)) for k in range(n1 + 1)]
    pts += [(c0[0] + r0 * math.cos(al + be + (2 * math.pi - 2 * be) * k / n0), c0[1] + r0 * math.sin(al + be + (2 * math.pi - 2 * be) * k / n0))
            for k in range(1, n0)]
    return pts


def ring(g, c, axis, r0, r1, t0, t1, col=None, cls=PAINT, n=32, lvl=None):
    lathe(g, c, axis, [(r0, t0), (r1, t0), (r1, t1), (r0, t1)], col, cls, n=n, closed=True, lvl=lvl)


# ================================================================ TABAN: beton yastık, yatak levhası, kaide, kablolar, mermi
def base(g):
    # beton yastık: çevresi toprağa gömülü; ortada yatak levhasının yuvası
    lathe(g, (0, 0, 0), 'y', [(REC_R, GR), (REC_R, G0), (PAD_R - 0.04, G0), (PAD_R, G0 - 0.03), (PAD_R + 0.01, -0.03)], CONC, CONCRETE, n=72)
    disc(g, (0, GR, 0), UP, REC_R, r0=BPR - 0.02, n=72, col=CONC, cls=CONCRETE)
    # yatak levhası: pahlı kenar, 20 ankraj saplaması ve somunu
    lathe(g, (0, 0, 0), 'y', [(0.50, BP1), (BPR - 0.015, BP1), (BPR, BP1 - 0.015), (BPR, BP1 - 0.05), (BPR + 0.012, BP1 - 0.062),
                              (BPR + 0.012, BP0)], n=72)
    with g.lvl(2):
        for k in range(20):
            a = 2 * math.pi * (k + 0.5) / 20
            c = (STUD_R * math.sin(a), BP1, STUD_R * math.cos(a))
            nut(g, c, UP, 0.05, washer=True)
            cyl(g, (c[0], c[1] + 0.046, c[2]), 0.014, 0.026, 'y', STEEL_C, STEEL, n=6)
    pedestal(g)
    base_cables(g)
    ready_rack(g)
    for (p, d) in (((-0.62, 0.0, -3.55), (0.30, 0.0, -1.0)), ((0.42, 0.0, -3.90), (1.0, 0.0, 0.22))):
        spent_case(g, p, d)


def pedestal(g):
    """Kaide: 880 mm çemberde 16 cıvatalı flanş, kavisli etek ve 8 kaburga, gövde, bilezik, sabit yatak ve dönüş dişlisi (ref 10)."""
    prof = [(0.522, BP1), (0.522, PF - 0.01), (0.512, PF), (0.392, PF), (0.372, PF + 0.008), (0.352, PF + 0.03), (0.340, PF + 0.07),
            (0.333, PF + 0.13), (0.330, PF + 0.20), (0.330, 0.835), (0.345, 0.845), (0.383, 0.850), (0.388, 0.857), (0.388, 0.938),
            (0.380, 0.946), (0.430, 0.950), (0.430, 1.012), (0.424, 1.020)]
    lathe(g, (0, 0, 0), 'y', prof, n=64)
    gear_ring(g, (0, 0.975, 0), 'y', 0.53, 0.04, 110, 0.022, inner=0.425, lvl=0)
    for k in range(8):
        a = math.radians(11.25 + 45 * k)
        prism(g, [(0.326, PF), (0.50, PF), (0.50, PF + 0.025), (0.345, PF + 0.30), (0.326, PF + 0.30)], -0.014, 0.014, 'zy', M=Ry(a), bev=0.006)
    with g.lvl(2):
        for k in range(16):
            a = math.radians(22.5 * k)
            nut(g, (0.44 * math.sin(a), PF, 0.44 * math.cos(a)), UP, 0.042, washer=True)
    # muayene kapağı (önde, gövdeye uyan eğri levha) ve cıvataları
    ac = -math.pi / 2
    lathe(g, (0, 0, 0), 'y', [(0.326, 0.53), (0.343, 0.535), (0.343, 0.795), (0.326, 0.80)], n=8, a0=ac - 0.36, a1=ac + 0.36, closed=True)
    with g.lvl(2):
        for aa in (ac - 0.30, ac, ac + 0.30):
            d = (math.cos(aa), 0.0, -math.sin(aa))
            for yy in (0.555, 0.775):
                nut(g, (0.343 * d[0], yy, 0.343 * d[2]), d, 0.022)
    # kablo kutusu (sağda) ve rakorları
    boxr(Drop(g, (1, 0, 0)), -0.44, -0.31, 0.52, 0.74, -0.10, 0.10, bev=0.01)
    with g.lvl(1):
        for zz in (-0.045, 0.045):
            cyl(g, (-0.395, 0.505, zz), 0.024, 0.03, 'y', STEEL_C, STEEL, n=10)
        tag1(g, (-0.441, 0.66, 0.0), RIGHT, UP, 0.10, 0.05)
    with g.lvl(2):
        for yy in (0.535, 0.725):
            for zz in (-0.085, 0.085):
                rv(g, (-0.44, yy, zz), RIGHT, 0.007)
        grease(g, (0.0, 0.90, 0.388), FRONT, 0.008)


def base_cables(g):
    """Kaideden iki lastik kablo (güç ve veri; RB307: halka kablo): flanşın ve levhanın üstünden, kenardan yuvaya, betondaki kanal
    kutusuna."""
    for zz in (-0.072, 0.072):
        z0 = zz * 0.63
        zf = zz * 1.07
        pts = [(-0.395, 0.49, z0), (-0.40, 0.40, z0), (-0.43, PF + 0.04, zz), (-0.55, PF - 0.005, zz), (-0.63, BP1 + 0.017, zz),
               (-0.80, BP1 + 0.016, zf), (-0.92, BP1 + 0.016, zf), (-0.985, BP1 - 0.05, zf), (-0.99, 0.085, zf), (-1.04, G0 + 0.017, zf),
               (-1.20, G0 + 0.017, zf)]
        rcable(g, pts, r=0.016, clips=(5, 7), lvl=0)
    boxr(Drop(g, DOWN), -1.36, -1.20, G0, G0 + 0.10, -0.14, 0.14, bev=0.012)
    with g.lvl(2):
        for xx in (-1.34, -1.22):
            for zz in (-0.12, 0.12):
                rv(g, (xx, G0 + 0.10, zz), UP, 0.008)


def ready_rack(g):
    """Hazır mermi sehpası (sol arkada, çukurun içinde; ref 04'te duvar nişleri): iki ahşap beşik kiriş, çelik ayaklar, dört fişek
    (128 × 958 R kovan, toplam boy 1,488 m)."""
    cx, cz = 3.30, -2.95
    for (dz, top) in ((-0.42, 0.46), (0.40, 0.473)):
        z0 = cz + dz
        boxr(g, cx - 0.42, cx + 0.42, top - 0.08, top, z0 - 0.05, z0 + 0.05, WOOD_C, WOOD, bev=0.006, pat=P_PLANK)
        for sx in (-1, 1):
            for dd in (-1, 1):
                cylp(g, (cx + sx * 0.36, top - 0.08, z0 + dd * 0.03), (cx + sx * 0.44, 0.0, z0 + dd * 0.10), 0.016, STEEL_C, STEEL, n=6)
        cylp(g, (cx - 0.40, 0.16, z0), (cx + 0.40, 0.16, z0), 0.012, STEEL_C, STEEL, n=6)
        with g.lvl(1):
            for i in range(5):
                xx = cx - 0.40 + 0.20 * i
                prism(g, [(xx - 0.03, top), (xx + 0.03, top), (xx, top + 0.04)], z0 - 0.05, z0 + 0.05, 'xy', WOOD_C, WOOD)
    for i in range(4):
        x = cx - 0.30 + 0.20 * i
        shell(g, (x, 0.46 + 0.0776, cz - 0.75), (0, 0, 1), 128, 0.958, 0.53, col_proj=PROJ, neck=0.14, fuze_col=FUZE, n=18, lvl=0)


def spent_case(g, p, d):
    """Boş kovan yerde (ağzı açık, içi koyu; kovanın en kalın yeri dip halkası)."""
    rr, rb, rs, rn = 0.078, 0.0774, 0.074, 0.0653
    p = (p[0], rr, p[2])
    M, _ = look(p, Vector(p) + Vector(d))
    with g.at(M):
        lathe(g, (0, 0, 0), 'z', [(0.0, 0.0), (rr, 0.0), (rr, 0.01), (rb, 0.012), (rb * 0.985, 0.016), (rs, 0.67), (rn, 0.77),
                                  (rn, 0.958), (rn - 0.006, 0.958), (rn - 0.006, 0.90)], BRASS_C, BRASS, n=18)
        disc(g, (0, 0, 0.90), (0, 0, 1), rn - 0.006, n=18, col=0x141310, cls=BLACK)
        with g.lvl(1):
            cyl(g, (0, 0, -0.002), 0.012, 0.004, 'z', COPPER_C, COPPER, n=8)


# ================================================================ DÖNEN KISIM (üst kundak)
def yaw(g):
    carriage(g)
    for s in (1, -1):
        side_frame(g, s)
        bearing(g, s)
        a_box(g, s)
    tr = elev_station(g)
    tf = trav_station(g)
    trav_pinion(g)
    platform(g)
    left_items(g)
    yaw_cables(g, tr, tf)


def carriage(g):
    """Dönen yatak, alt kutu, yağ motorlarının kutusu ve ön kutu (COEOM: frenin altında, yükseliş yayının önünde): sağ yüzde büyük
    yuvarlak kapak ve ortasında kubbeli göbek (refs 07, 01), önde dönüş mevzisinin kutusuna dek uzanır (refs 01, 07)."""
    lathe(g, (0, 0, 0), 'y', [(0.43, 1.02), (0.50, 1.02), (0.50, 1.10)], n=64)
    boxr(g, *FB, bev=0.02)
    with g.lvl(2):
        for k in range(24):
            a = 2 * math.pi * (k + 0.5) / 24
            nut(g, (0.512 * math.sin(a), 1.10, 0.512 * math.cos(a)), DOWN, 0.03)
    # alt kutunun sol yanında kaburgalar, arka kapak
    for zz in (-0.35, 0.08, 0.46, 0.80):
        boxr(Drop(g, RIGHT), 0.53, 0.555, 1.12, 1.30, zz - 0.012, zz + 0.012)
    with g.lvl(1):
        plate(Drop(g, FRONT), rrect(-0.30, 1.14, 0.30, 1.27, 0.03, n=3), [], -0.556, -0.55, 'xy')
    with g.lvl(2):
        nut_line(g, (-0.27, 1.255, -0.556), (0.27, 1.255, -0.556), 6, REAR, 0.018)
        nut_line(g, (-0.27, 1.155, -0.556), (0.27, 1.155, -0.556), 6, REAR, 0.018)
    # yağ motorlarının kutusu ve ön kutu
    boxr(Drop(g, DOWN), *CS, bev=0.025, seg=2)
    # sağ yüzde büyük yuvarlak kapak (ref 07), ortasında kubbeli göbek
    cyl(g, (-0.5475, 1.43, 0.0), 0.21, 0.035, 'x', n=44, bev=0.008)
    lathe(g, (-0.565, 1.43, 0.0), 'x', [(0.0, 0.0), (0.095, 0.0), (0.095, -0.012), (0.085, -0.03), (0.05, -0.045), (0.0, -0.05)], n=28)
    with g.lvl(2):
        nut_ring(g, (-0.565, 1.43, 0.0), RIGHT, 0.185, 14, 0.018, a0=math.pi / 14)
    # sol yüzde dikdörtgen kapak ve künye
    with g.lvl(1):
        plate(Drop(g, RIGHT), rrect(-0.20, 1.36, 0.22, 1.54, 0.03, n=3), [], 0.53, 0.538, 'zy')
        tag1(g, (0.539, 1.45, 0.72), LEFT, UP, 0.13, 0.07)
    with g.lvl(2):
        for zz in (-0.17, 0.01, 0.19):
            for yy in (1.375, 1.525):
                nut(g, (0.538, yy, zz), LEFT, 0.016)
    # üstte dolum tapası, havalandırma, iki kaldırma kulağı, ön kutunun cıvatalı üst kapağı; ön yüzde cıvata sıraları
    with g.lvl(1):
        cyl(g, (0.30, 1.615, -0.12), 0.035, 0.03, 'y', STEEL_C, STEEL, n=6)
        cyl(g, (-0.32, 1.612, 0.40), 0.022, 0.024, 'y', n=10)
        cyl(g, (-0.32, 1.632, 0.40), 0.03, 0.012, 'y', n=10)
        for xs in (-0.36, 0.36):
            torus(g, (xs, 1.60, 0.86), 'x', 0.04, 0.011, n=14, m=6, a0=0.0, a1=math.pi)
        plate(Drop(g, DOWN), rrect(-0.26, 0.60, 0.26, 0.82, 0.03, n=3), [], 1.60, 1.608, 'xz')
    with g.lvl(2):
        nut_line(g, (-0.46, 1.565, 0.95), (0.46, 1.565, 0.95), 9, FRONT, 0.016)
        nut_line(g, (-0.46, 1.345, 0.95), (0.46, 1.345, 0.95), 9, FRONT, 0.016)
        for xx in (-0.23, 0.0, 0.23):
            for zz in (0.625, 0.795):
                nut(g, (xx, 1.608, zz), UP, 0.016)


def frame_outline(s):
    pts = [(0.40, 1.60), (-0.25, 1.60), (-0.25, 1.30)]
    if s < 0:
        pts += [(-1.00, 1.30), (-1.40, 2.10)]
        arc = (228.2, 205, 180, 155, 130, 105, 80, 55)
    else:   # sol: tapa makinesi 88°'e dek muylunun arkasından aşağı iner (levha orada kesik)
        pts += [(-0.98, 1.30), (-0.98, 2.12)]
        arc = (317.2, 295, 270, 245, 220, 195, 170, 145, 120, 95, 70, 55)
    pts += [(TZ + 0.30 * math.cos(math.radians(a)), TY + 0.30 * math.sin(math.radians(a))) for a in arc]
    pts += [(-0.75, 2.50), (-0.30, 2.22), (0.10, 1.92), (0.40, 1.76)]
    return pts


TOP_EDGE = [(0.40, 1.76), (0.10, 1.92), (-0.30, 2.22), (-0.75, 2.50), (TZ + 0.30 * math.cos(math.radians(55)), TY + 0.30 * math.sin(math.radians(55)))]


def top_y(z):
    """Yan levhanın üst kenarının yüksekliği (önde)."""
    for (z0, y0), (z1, y1) in zip(TOP_EDGE, TOP_EDGE[1:]):
        if z1 <= z <= z0:
            return lerp(y0, y1, (z0 - z) / (z0 - z1))
    return TOP_EDGE[-1][1]


def side_frame(g, s):
    """Yan levha (büyük pencereli, ref 06), üst kenar flanşı, dikmeler, perçinler, kaldırma kulağı."""
    xa, xb = sorted((s * FR0, s * FR1))
    plate(g, frame_outline(s), [rrect(-0.85, 1.62, -0.35, 2.02, 0.08, n=4), circle(TZ, TY, 0.235, n=32)], xa, xb, 'zy', bev=0.006)
    v0, v1 = (FR0 - 0.035, FR1 + 0.035) if s > 0 else (-FR1 - 0.035, -FR0 + 0.035)
    sweep(g, [(0.0, y, z) for (z, y) in TOP_EDGE], [(0.0, v0), (0.016, v0), (0.016, v1), (0.0, v1)], up=(1, 0, 0))
    xo = s * (FR1 + 0.006)
    with g.lvl(1):
        # pencerenin çevresinde kenar bandı (dış yüzde)
        out = rrect(-0.89, 1.58, -0.31, 2.06, 0.10, n=4)
        inn = rrect(-0.85, 1.62, -0.35, 2.02, 0.08, n=4)
        plate(Drop(g, (-s, 0, 0)), out, [inn], *sorted((s * FR1, xo)), 'zy')
        # dikmeler (dış yüzde)
        for zz in (-0.10, 0.25):
            boxr(Drop(g, (-s, 0, 0)), *sorted((s * FR1, s * (FR1 + 0.03))), 1.61, top_y(zz) - 0.02, zz - 0.012, zz + 0.012)
    with g.lvl(2):
        rv_line(g, (s * FR1, 1.66, -0.22), (s * FR1, 1.66, 0.36), 7, (s, 0, 0), 0.008)
        rv_line(g, (s * FR1, 2.17, -0.25), (s * FR1, 2.43, -0.68), 5, (s, 0, 0), 0.008)
    # kaldırma kulağı (üst flanşta)
    with g.lvl(1):
        torus(g, (s * (FR0 + FR1) / 2, top_y(-0.45) + 0.016, -0.45), 'x', 0.045, 0.012, n=14, m=6, a0=0.0, a1=math.pi)


def bearing(g, s):
    """Muylu yatağı: göbek, yarım kapak (iki yanda flanş ve somun), gres memesi."""
    prof = [(0.10, s * 0.47), (0.215, s * 0.47), (0.24, s * 0.49), (0.24, s * 0.58), (0.215, s * 0.60), (0.10, s * 0.60)]
    lathe(g, (0, TY, TZ), 'x', prof, n=40)
    for dz in (-0.27, 0.27):
        boxr(g, *sorted((s * 0.535, s * 0.60)), TY - 0.03, TY + 0.035, TZ + dz - 0.035, TZ + dz + 0.035, bev=0.006)
    with g.lvl(1):
        ring(g, (0, TY, TZ), 'x', 0.236, 0.245, s * 0.55, s * 0.556, n=40)
    with g.lvl(2):
        for dz in (-0.27, 0.27):
            for xx in (0.55, 0.585):
                nut(g, (s * xx, TY + 0.035, TZ + dz), UP, 0.024, washer=True)
        grease(g, (s * 0.535, TY + 0.24, TZ), UP, 0.009)


def a_box(g, s):
    """Denge silindirinin alt mafsal kutusu (COEOM: yağ motorlarının kutusunun ön kenarı; refs 07, 12: eğik gövde bu kutuya girer):
    yan yüze cıvatalı ayak levhası, kutu, iki yanda pim göbeği ve somunu."""
    xa, xb = sorted((s * 0.53, s * 0.578))
    boxr(g, xa, xb, 1.40, 1.80, 0.30, 0.56, bev=0.008)
    x0, x1 = sorted((s * 0.578, s * 0.90))
    boxr(g, x0, x1, 1.78, 2.11, 0.30, 0.56, bev=0.014, seg=2)
    ya, za = EQ_A
    cyl(g, (s * 0.912, ya, za), 0.05, 0.024, 'x', n=18, bev=0.004)
    cyl(g, (s * 0.566, ya, za), 0.05, 0.024, 'x', n=18, bev=0.004)
    with g.lvl(2):
        nut(g, (s * 0.924, ya, za), (s, 0, 0), 0.036, washer=True, col=STEEL_C, cls=STEEL)
        nut(g, (s * 0.554, ya, za), (-s, 0, 0), 0.036, washer=True, col=STEEL_C, cls=STEEL)
        for yy in (1.81, 2.08):
            for zz in (0.33, 0.53):
                nut(g, (s * 0.90, yy, zz), (s, 0, 0), 0.016)
        nut_line(g, (s * 0.578, 1.44, 0.33), (s * 0.578, 1.74, 0.33), 3, (s, 0, 0), 0.018)
        nut_line(g, (s * 0.578, 1.44, 0.53), (s * 0.578, 1.74, 0.53), 3, (s, 0, 0), 0.018)
        grease(g, (s * 0.74, 2.11, 0.47), UP, 0.008)


# ---------------------------------------------------------------- sağ arka: yükseliş mevzisi
def _motor(g, mx, my, z0, z1, r, box_at):
    """Elektrik motoru, ekseni z, uç kapağı arkada (refs 07, 12, 04): gövde, önde cıvatalı flanş, arkada kubbeli kapak ve göbek,
    soğutma kaburgası, bağlantı kutusu (box_at: gövde üstünde açı, derece) ve rakoru. Döndürür (rakor ucu, yönü)."""
    cyl(g, (mx, my, (z0 + z1) / 2), r, z1 - z0, 'z', n=32, bev=0.01)
    cyl(g, (mx, my, z1 + 0.011), r + 0.016, 0.022, 'z', n=32, bev=0.004)
    lathe(g, (mx, my, z0), 'z', [(r, 0.0), (r * 0.96, -0.02), (r * 0.78, -0.045), (r * 0.42, -0.06), (r * 0.40, -0.075), (0.0, -0.078)], n=32)
    with g.lvl(1):
        ring(g, (mx, my, 0), 'z', r, r + 0.008, z0 + 0.03, z0 + 0.05, n=32)
    with g.lvl(2):
        nut_ring(g, (mx, my, z1), REAR, r + 0.008, 10, 0.016, a0=math.pi / 10)
        nut_ring(g, (mx, my, z0 - 0.06), REAR, r * 0.6, 4, 0.012, a0=math.pi / 4)
    a = math.radians(box_at)
    d = Vector((math.cos(a), math.sin(a), 0.0))
    c = Vector((mx, my, z1 - 0.10)) + d * (r - 0.01)
    with g.at(Tr(*c) @ frame(d)):
        box(g, (0, 0, 0.03), (0.13, 0.11, 0.07), bev=0.008)
        cyl(g, (0.0, 0.0, 0.068), 0.016, 0.02, 'z', STEEL_C, STEEL, n=8)
        with g.lvl(2):
            for sx in (-1, 1):
                for sy in (-1, 1):
                    nut(g, (sx * 0.05, sy * 0.04, 0.065), (0, 0, 1), 0.010)
    return (c + d * 0.078, d)


def _pedals(g, zc):
    """İki ayak pedalı (ref 07: kaidenin yanında iki siyah lastik taban): alttaki kutudan inen askı, mil, iki kol, lastik taban."""
    tube(g, [(-0.67, 0.98, zc), (-0.70, 0.86, zc), (-0.74, 0.735, zc)], 0.016, None, PAINT, n=8)
    cylp(g, (-0.74, 0.72, zc - 0.13), (-0.74, 0.72, zc + 0.13), 0.018, STEEL_C, STEEL, n=8)
    for zz in (zc - 0.08, zc + 0.08):
        cylp(g, (-0.74, 0.72, zz), (-0.86, 0.685, zz), 0.012, None, PAINT, n=6)
        boxr(g, -0.95, -0.80, 0.66, 0.685, zz - 0.045, zz + 0.045, RUBC, RUBBER, bev=0.01)


def elev_station(g):
    """Yükseliş mevzisi (sağ arka; COEOM: nişancı topa dönük oturur; refs 07, 12, 04): yan levhanın dışında pinyon kutusu, büyük
    dişli kutusu ve arkasında elektrik motoru, dışa bakan büyük el çarkı, alttaki kutuda öne ve arkaya bakan iki el çarkı, üstte iki
    kadranlı alıcı (Übertragungsgerät 37), kollu oturak ve iki ayak pedalı."""
    pc = pinion_c()
    gear_ring(g, pc, 'x', 0.065, 0.05, 20, 0.016, inner=0.02, lvl=0)
    cyl(g, (-0.4875, pc[1], pc[2]), 0.026, 0.085, 'x', STEEL_C, STEEL, n=12)
    cyl(g, (-0.495, pc[1], pc[2]), 0.05, 0.02, 'x', n=16)
    boxr(g, -0.70, -0.53, 1.27, 1.47, -0.98, -0.76, bev=0.015)
    x0, x1, y0, y1, z0, z1 = EB
    boxr(g, x0, x1, y0, y1, z0, z1, bev=0.02, seg=2)
    with g.lvl(1):
        plate(Drop(g, LEFT), rrect(z0 + 0.04, y0 + 0.04, z1 - 0.04, y1 - 0.04, 0.03, n=3), [], x0 - 0.008, x0, 'zy')
        tag1(g, (x0 - 0.009, 1.50, -0.64), RIGHT, UP, 0.10, 0.05)
    with g.lvl(2):
        for zz in (z0 + 0.06, (z0 + z1) / 2, z1 - 0.06):
            for yy in (y0 + 0.06, y1 - 0.06):
                nut(g, (x0 - 0.008, yy, zz), RIGHT, 0.016)
        grease(g, (-0.66, y1, z1 - 0.05), UP, 0.008)
        for zz in (-0.94, -0.80):
            nut(g, (-0.70, 1.44, zz), RIGHT, 0.014)
    cyl(g, (x0 - 0.024, 1.30, -0.42), 0.035, 0.032, 'x', STEEL_C, STEEL, n=12)
    handwheel(g, (x0 - 0.056, 1.30, -0.42), RIGHT, 0.15, spokes=4, rim_col=HAND, dished=0.015)
    # alttaki kutu ve öne-arkaya bakan iki el çarkı (ref 07: yandan elips görünür)
    boxr(g, -0.76, -0.58, 0.98, 1.16, -0.70, -0.30, bev=0.012)
    for (zz, ax) in ((-0.70, REAR), (-0.30, FRONT)):
        d = ax[2]
        cyl(g, (-0.67, 1.05, zz + d * 0.012), 0.016, 0.024, 'z', STEEL_C, STEEL, n=8)
        handwheel(g, (-0.67, 1.05, zz + d * 0.042), ax, 0.115, spokes=3, rim_col=HAND)
    # motor: dişli kutusunun arkasında, kutunun üst kenarından taşar; bağlantı kutusu üstte
    term = _motor(g, -0.69, 1.62, -1.13, -0.80, 0.15, 90.0)
    # alıcı: dişli kutusunun üstünde ayak ve iki kadranlı kutu; kablosu kutuya
    boxr(g, -0.74, -0.62, y1, 1.755, -0.56, -0.36, bev=0.008)
    dial_box(g, (-0.80, 1.86, -0.46), RIGHT, UP, 0.30, 0.22, 0.22, n=2)
    rcable(g, [(-0.70, 1.86, -0.31), (-0.70, 1.80, -0.27), (-0.70, 1.66, -0.255), (-0.70, 1.60, -0.25)], r=0.010, clips=(1,))
    # kollu oturak: pinyon kutusunun altındaki mafsaldan
    boxr(g, -0.66, -0.56, 1.15, 1.27, -0.96, -0.86, bev=0.006)
    tube(g, [(-0.61, 1.19, -0.91), (-0.70, 1.10, -0.92), (-0.95, 0.97, -0.94), (-1.15, 0.94, -0.95), (-1.18, 0.94, -0.95)], 0.022, None, PAINT, n=10)
    seat(g, (-1.18, 1.06, -0.95), yaw=math.pi / 2, w=0.38, d=0.34, back=0.30, post=0.12)
    _pedals(g, -0.50)
    return term


def telescope(g, P):
    """Düz nişan dürbünü (Flakzielfernrohr 20, doğrudan atış): gövde z boyunca, arkada dışa dönük göz merceği ve lastik kapağı,
    önde güneşlik; mil göbeği (tahmin: biçim ve yer)."""
    x, y, z = P
    cylp(g, (x, y, z - 0.14), (x, y, z + 0.18), 0.038, BLACK_C, BLACK, n=18)
    cylp(g, (x, y, z + 0.18), (x, y, z + 0.23), 0.046, BLACK_C, BLACK, n=18)
    disc(g, (x, y, z + 0.215), FRONT, 0.040, n=18, col=GLASS_C, cls=GLASS)
    boxr(g, x - 0.045, x + 0.045, y - 0.045, y + 0.045, z - 0.20, z - 0.13, BLACK_C, BLACK, bev=0.008)
    cylp(g, (x - 0.045, y, z - 0.165), (x - 0.135, y, z - 0.165), 0.022, BLACK_C, BLACK, n=14)
    lathe(g, (x - 0.135, y, z - 0.165), 'x', [(0.018, 0.0), (0.026, -0.012), (0.034, -0.035), (0.030, -0.038), (0.022, -0.015), (0.015, 0.0)],
          RUBBER_C, RUBBER, n=14, closed=True)
    cyl(g, (x + 0.044, y, z), 0.026, 0.024, 'x', BLACK_C, BLACK, n=12)
    with g.lvl(1):
        for zz in (-0.08, 0.10):
            ring(g, (x, y, 0), 'z', 0.038, 0.042, z + zz - 0.01, z + zz + 0.01, BLACK_C, BLACK, n=18)


# ---------------------------------------------------------------- sağ ön: dönüş mevzisi
def trav_station(g):
    """Dönüş mevzisi (sağ ön; refs 07, 01, 04): ön kutunun yanında dişli kutusu, arkasında elektrik motoru (uç kapağı arkada), dışa
    bakan el çarkı, alttaki kutuda öne ve arkaya bakan iki el çarkı, üstte siyah dürbün gövdesi ve milindeki doğrudan atış dürbünü
    (RB307: levhanın 1,72 m üstü; Flakzielfernrohr 20, yükselişle döner), önde iki kadranlı alıcı, kollu oturak, iki ayak pedalı."""
    x0, x1, y0, y1, z0, z1 = FG
    boxr(g, x0, x1, y0, y1, z0, z1, bev=0.02, seg=2)
    with g.lvl(1):
        plate(Drop(g, LEFT), rrect(z0 + 0.04, y0 + 0.04, z1 - 0.04, y1 - 0.04, 0.03, n=3), [], x0 - 0.008, x0, 'zy')
    with g.lvl(2):
        for zz in (z0 + 0.06, z1 - 0.06):
            for yy in (y0 + 0.06, y1 - 0.06):
                nut(g, (x0 - 0.008, yy, zz), RIGHT, 0.016)
        grease(g, (-0.66, y1, z0 + 0.05), UP, 0.008)
    cyl(g, (x0 - 0.024, 1.33, 0.86), 0.032, 0.032, 'x', STEEL_C, STEEL, n=12)
    handwheel(g, (x0 - 0.054, 1.33, 0.86), RIGHT, 0.12, spokes=4, rim_col=HAND, dished=0.012)
    boxr(g, -0.76, -0.58, 0.98, 1.16, 0.62, 1.00, bev=0.012)
    for (zz, ax) in ((0.62, REAR), (1.00, FRONT)):
        d = ax[2]
        cyl(g, (-0.67, 1.05, zz + d * 0.012), 0.016, 0.024, 'z', STEEL_C, STEEL, n=8)
        handwheel(g, (-0.67, 1.05, zz + d * 0.042), ax, 0.105, spokes=3, rim_col=HAND)
    term = _motor(g, -0.725, 1.60, 0.26, 0.538, 0.14, 200.0)
    # siyah dürbün gövdesi (ref 07: ön mevzinin üstünde siyah alet) ve mili
    boxr(g, -0.76, -0.60, y1, 1.99, 0.64, 0.92, BLACK_C, BLACK, bev=0.014, seg=2)
    with g.lvl(1):
        for yy in (1.70, 1.86):
            cyl(g, (-0.766, yy, 0.69), 0.018, 0.012, 'x', BLACK_C, BLACK, n=10)
    cylp(g, (-0.76, SC[1], SC[2]), (-0.79, SC[1], SC[2]), 0.022, STEEL_C, STEEL, n=12)
    lp = g.parallel(SC)
    with g.part(lp):
        telescope(g, SC)
    # önde alıcı (ref 07: dürbünün önünde) ve kablosu
    boxr(g, -0.74, -0.62, y1, 1.645, 0.92, 0.98, bev=0.006)
    dial_box(g, (-0.79, 1.745, 1.04), RIGHT, UP, 0.22, 0.20, 0.20, n=2)
    rcable(g, [(-0.66, 1.70, 1.14), (-0.66, 1.66, 1.18), (-0.66, 1.56, 1.16), (-0.66, 1.48, 1.04), (-0.66, 1.45, 0.98)], r=0.010, clips=(2,))
    # kollu oturak: ön kutunun önündeki mafsaldan, el çarklarının önünden geçer
    boxr(g, -0.52, -0.44, 1.13, 1.25, 0.95, 1.03, bev=0.006)
    tube(g, [(-0.48, 1.17, 0.99), (-0.52, 1.03, 1.15), (-0.80, 0.96, 1.21), (-1.17, 0.94, 1.20), (-1.20, 0.94, 1.20)], 0.022, None, PAINT, n=10)
    seat(g, (-1.20, 1.06, 1.20), yaw=math.pi / 2, w=0.38, d=0.34, back=0.30, post=0.12)
    _pedals(g, 0.83)
    return term


def trav_pinion(g):
    """Dönüş pinyonu: kaidenin dişli çemberine dıştan geçer, mili alt kutuya girer."""
    px, pz = TP
    gear_ring(g, (px, 0.975, pz), 'y', 0.075, 0.04, 15, 0.016, inner=0.02, lvl=0)
    cyl(g, (px, 1.035, pz), 0.032, 0.08, 'y', STEEL_C, STEEL, n=12)
    cyl(g, (px, 1.085, pz), 0.05, 0.03, 'y', n=16)


# ---------------------------------------------------------------- sol: arka platform, el çarkı
def platform(g):
    """Sol arkada doldurucuların platformu (COEOM; refs 09, 10, 11): baklava sac döşeme, alt kundağa bağlı çapraz kiriş ve ondan
    çıkan iki konik kutu kiriş, korkuluk (üst ve orta parmaklık, etek levhası), asma merdiven."""
    boxr(g, 0.42, 1.62, 0.98, 1.10, -0.55, -0.43, bev=0.008)
    for xb in (0.72, 1.52):
        prism(g, [(-0.43, 1.00), (-2.72, 1.00), (-2.72, 0.92), (-0.55, 0.80), (-0.43, 0.80)], xb - 0.04, xb + 0.04, 'zy', bev=0.006)
    # döşeme: üst yüz ve kenarlar baklavalı, alt yüz düz, ayrı adalar (uzak görünüşte kapalı ince kutu kayboluyordu)
    deck = [(0.66, -2.70), (1.60, -2.70), (1.60, -1.05), (0.66, -1.05)]
    slab(g, deck, [], 1.00, 1.04, 'xz', pat=P_TREAD, inner=False)
    slab(g, deck, [], 1.04, 1.00, 'xz', inner=False, edges=False)
    for zz in (-1.07, -2.68):
        boxr(g, 0.68, 1.56, 0.94, 1.00, zz - 0.02, zz + 0.02, bev=0.004)
    # korkuluk
    posts = [(1.57, -1.10), (1.57, -1.62), (1.57, -2.14), (1.57, -2.66), (1.13, -2.66), (0.70, -2.66)]
    for (px, pz) in posts:
        cylp(g, (px, 1.04, pz), (px, 2.04, pz), 0.022, HAND, PAINT, n=10)
        with g.lvl(2):
            nut(g, (px, 1.04, pz), UP, 0.04)
    tube(g, [(1.57, 2.04, -1.10), (1.57, 2.04, -2.66), (0.70, 2.04, -2.66), (0.70, 2.04, -2.20)], 0.024, HAND, PAINT, n=10)
    tube(g, [(1.57, 1.55, -1.10), (1.57, 1.55, -2.66), (0.70, 1.55, -2.66), (0.70, 1.55, -2.20)], 0.018, None, PAINT, n=8)
    cylp(g, (0.70, 1.04, -2.20), (0.70, 2.04, -2.20), 0.022, HAND, PAINT, n=10)
    with g.lvl(2):
        nut(g, (0.70, 1.04, -2.20), UP, 0.04)
    slab(g, [(-1.10, 1.04), (-2.66, 1.04), (-2.66, 1.14), (-1.10, 1.14)], [], 1.565, 1.575, 'zy')
    slab(g, [(0.70, 1.04), (1.57, 1.04), (1.57, 1.14), (0.70, 1.14)], [], -2.655, -2.665, 'xy')
    # asma merdiven (önde dış köşede, iki basamak)
    for xs in (1.24, 1.56):
        boxr(g, xs - 0.015, xs + 0.015, 0.30, 1.00, -1.10, -1.06)
    for yy in (0.40, 0.70):
        boxr(g, 1.24, 1.56, yy - 0.015, yy + 0.015, -1.13, -1.03, pat=P_TREAD)


def left_items(g):
    """Sol yan levhada tek el çarkı (ref 09; görevi belirsiz) ve yatağı, künye."""
    boxr(g, 0.53, 0.58, 1.62, 1.78, -0.28, -0.12, bev=0.008)
    cyl(g, (0.59, 1.70, -0.20), 0.018, 0.025, 'x', STEEL_C, STEEL, n=8)
    handwheel(g, (0.61, 1.70, -0.20), LEFT, 0.10, spokes=3, rim_col=HAND)
    with g.lvl(1):
        tag1(g, (0.531, 1.82, 0.08), LEFT, UP, 0.11, 0.06)


def yaw_cables(g, tr, tf):
    """Alt kutunun sağındaki bağlantı kutusundan iki motorun bağlantı kutusuna lastik kablolar (kelepçeli)."""
    boxr(g, -0.62, -0.53, 1.14, 1.30, 0.24, 0.40, bev=0.01)
    with g.lvl(1):
        tag1(g, (-0.621, 1.25, 0.32), RIGHT, UP, 0.07, 0.04, rivets=False)
        for zz in (0.27, 0.37):
            cyl(g, (-0.632, 1.17, zz), 0.013, 0.024, 'x', STEEL_C, STEEL, n=8)
    (pf, df), (pr, dr) = tf, tr
    # ön motora: bağlantı kutusundan dışa ve yukarı, rakora dışarıdan girer
    rcable(g, [(-0.644, 1.17, 0.37), (-0.70, 1.19, 0.39), (-0.88, 1.30, 0.42), (-0.99, 1.44, pf.z - 0.005),
               tuple(pf + df * 0.05), tuple(pf)], r=0.012, clips=(2,))
    # arka motora: alt kutunun yanı boyunca (dişli kutusunun altından), pinyon kutusunun altından dışa, motorun dışından üste
    rcable(g, [(-0.644, 1.17, 0.27), (-0.66, 1.16, 0.20), (-0.60, 1.14, 0.10), (-0.545, 1.135, 0.0), (-0.545, 1.135, -0.40),
               (-0.548, 1.135, -0.66), (-0.57, 1.13, -0.80), (-0.62, 1.21, -0.81), (-0.74, 1.24, -0.81), (-0.86, 1.40, -0.82),
               (-0.89, 1.62, -0.86), (-0.86, 1.85, -0.92), (-0.76, 1.93, -0.93), tuple(pr + dr * 0.07), tuple(pr)],
           r=0.012, clips=(4, 5, 9))


# ================================================================ DENGE SİLİNDİRLERİ (bağlantılar)
def equilibrators(g):
    """İki hidropnömatik denge silindiri (TM-E; COEOM: muylunun hemen önünden yağ motorlarının kutusunun ön kenarına; refs 07, 12, 01:
    yan levhanın üst kenarı boyunca eğik, perçinli kutu kesitli gövde, üst ucunda yuvarlak başlık, başlığın üstünde kutu ve kablo;
    ref 09: solda da aynısı): gövde ve başlık A'daki mafsal kutusunda döner, parlak kol B'de muylu krankında."""
    for s in (1, -1):
        A = Vector((s * EQ_X, EQ_A[0], EQ_A[1]))
        B = Vector((s * EQ_X, TY + EQ_B[0], TZ + EQ_B[1]))
        la, lb = g.link(tuple(A), tuple(B))
        i = len(g.links) - 1
        dmin, dmax = g.link_span(i)
        cb = 0.11
        Lc = dmin - cb
        Lr = dmin - 0.22
        ov = Lc + Lr - dmax
        print(f'denge {s}: dmin {dmin:.3f} dmax {dmax:.3f} Lc {Lc:.3f} Lr {Lr:.3f} ortusme {ov:.3f}')
        if ov < 0.15:
            raise ValueError('denge silindiri: yetersiz örtüşme')
        u = (B - A).normalized()
        nrm = (Vector((0, 1, 0)) - u * u.y).normalized()
        M, _ = look(A, B)
        Lh = Lc - 0.30
        so = -s
        with g.part(la):
            with g.at(M):
                box(g, (0, 0, Lh / 2), (0.16, 0.17, Lh), bev=0.012)
                for sy in (-1, 1):
                    box(g, (0, sy * 0.0935, Lh / 2 + 0.03), (0.19, 0.017, Lh - 0.10), bev=0.004)
                cyl(g, (0, 0, Lh + 0.15), 0.088, 0.30, 'z', n=28, bev=0.01)
                lathe(g, (0, 0, Lh + 0.30), 'z', [(0.088, -0.002), (0.096, -0.002), (0.096, 0.016), (0.056, 0.016), (0.05, 0.022), (0.05, 0.012)],
                      n=28)
                cyl(g, (0, 0, Lh + 0.012), 0.096, 0.024, 'z', n=28, bev=0.004)
                box(g, (0, 0.112, Lh + 0.17), (0.10, 0.06, 0.13), bev=0.008)
                cyl(g, (0.0, 0.148, Lh + 0.17), 0.016, 0.026, 'y', STEEL_C, STEEL, n=8)
                cyl(g, (so * 0.03, 0.108, 0.12), 0.014, 0.012, 'y', STEEL_C, STEEL, n=8)
                rcable(g, [(0.0, 0.161, Lh + 0.17), (0.0, 0.19, Lh + 0.10), (so * 0.03, 0.125, Lh - 0.10), (so * 0.04, 0.118, Lh * 0.5),
                           (so * 0.04, 0.115, 0.20), (so * 0.03, 0.114, 0.12)], r=0.011, clips=(2, 4))
                with g.lvl(2):
                    for sy in (-1, 1):
                        rv_line(g, (so * 0.08, sy * 0.068, 0.10), (so * 0.08, sy * 0.068, Lh - 0.06), 9, (so, 0, 0), 0.007)
                        nut_line(g, (so * 0.07, sy * 0.103, 0.12), (so * 0.07, sy * 0.103, Lh - 0.10), 6, (0, sy, 0), 0.014)
                    nut_ring(g, (0, 0, Lh + 0.30 + 0.016), (0, 0, 1), 0.075, 6, 0.012, a0=math.pi / 6)
                    nut_ring(g, (0, 0, Lh + 0.024), (0, 0, 1), 0.092, 8, 0.012, a0=math.pi / 8)
                    grease(g, (0.0, -0.088, Lh + 0.24), (0, -1, 0), 0.008)
        with g.part(lb):
            cylp(g, tuple(B - u * Lr), tuple(B - u * 0.06), 0.042, BRIGHT_C, BRIGHT, n=14)
            cylp(g, tuple(B - u * 0.08), tuple(B - u * 0.02), 0.03, n=12)
            cyl(g, tuple(B), 0.05, 0.08, 'x', n=18, bev=0.006)
            with g.lvl(2):
                grease(g, tuple(B + nrm * 0.05), tuple(nrm), 0.007)


# ================================================================ BEŞİK (muylu ekseninde)
def pitch(g):
    cradle(g)
    journals(g)
    arc(g)
    rear_ext(g)
    rods(g)
    fuze_setter(g)
    top_housing(g)
    rear_housing(g)


def cradle(g):
    """Beşik kutusu: iki yanak, üst ve alt levha, önde üç kılavuz delikli levha ve bronz burçları (namlu ve iki silindir geri teper);
    arkası açık (kama halkası oluğa geri gelir)."""
    # yanaklar, üst ve alt levha: iç ve dış yüz ayrı ada (uzak görünüşte kapalı ince kutu çöküyor, içi kara görünüyordu)
    for s in (1, -1):
        slab(g, [(CZ0, -CBH), (CZ1, -CBH), (CZ1, CBH), (CZ0, CBH)], [], s * CK0, s * CK1, 'zy')
        with g.lvl(1):
            for zz in (-0.20, 0.22):
                boxr(Drop(g, (-s, 0, 0)), *sorted((s * CK1, s * (CK1 + 0.025))), -CBH + 0.03, CBH - 0.03, zz - 0.012, zz + 0.012)
        with g.lvl(2):
            for yy in (-CBH + 0.025, CBH - 0.025):
                nut_line(g, (s * CK1, yy, -0.36), (s * CK1, yy, 0.34), 7, (s, 0, 0), 0.018)
    tb = [(-CK0, CZ0), (CK0, CZ0), (CK0, CZ1 - 0.04), (-CK0, CZ1 - 0.04)]
    slab(g, tb, [], CBH - 0.04, CBH, 'xz')
    slab(g, tb, [], -CBH + 0.04, -CBH, 'xz')
    holes = [circle(0, 0, 0.192, 40), circle(0, RU_Y, 0.165, 32), circle(0, BU_Y, 0.143, 28)]
    plate(g, [(-CK0, -CBH), (CK0, -CBH), (CK0, CBH), (-CK0, CBH)], holes, CZ1 - 0.04, CZ1, 'xy', bev=0.004)
    # kılavuz burçları: cıvatalı tutucu flanş boyalı, içteki burç yüzü bronz (yalnız aralıktan görünür)
    for (cy, rb, rh) in ((0.0, 0.188, 0.192), (RU_Y, 0.160, 0.165), (BU_Y, 0.138, 0.143)):
        lathe(g, (0, cy, 0), 'z', [(rb, CZ1 - 0.045), (rb, CZ1 + 0.03)], BRONZE, BRASS, n=32)
        lathe(g, (0, cy, 0), 'z', [(rb, CZ1 + 0.03), (rh + 0.022, CZ1 + 0.03), (rh + 0.022, CZ1)], n=32)
        with g.lvl(2):
            nut_ring(g, (0, cy, CZ1 + 0.03), FRONT, rh + 0.011, 8, 0.014, a0=math.pi / 8)
    with g.lvl(1):
        tag1(g, (0.12, CBH + 0.001, -0.30), UP, FRONT, 0.10, 0.05)
    with g.lvl(2):
        for s in (1, -1):
            grease(g, (s * 0.10, CBH, 0.25), UP, 0.008)


def journals(g):
    """Muylular: yanaktaki göbek, yatağın içinden geçen mil, dışta denge krankı (B), ara burç, pim ve somun."""
    zB, yB = EQ_B[1], EQ_B[0]
    for s in (1, -1):
        prof = [(0.16, s * CK1), (0.16, s * 0.30), (0.13, s * 0.31), (0.10, s * 0.31), (0.10, s * 0.615), (0.07, s * 0.615),
                (0.07, s * 0.645), (0.0, s * 0.645)]
        lathe(g, (0, 0, 0), 'x', prof, n=36)
        plate(g, hull2((0.0, 0.0), 0.128, (zB, yB), 0.055), [], *sorted((s * 0.607, s * 0.623)), 'zy', bev=0.006)
        cyl(g, (s * 0.71, yB, zB), 0.02, 0.18, 'x', STEEL_C, STEEL, n=10)
        cyl(g, (s * 0.664, yB, zB), 0.03, 0.082, 'x', n=14)
        with g.lvl(2):
            nut(g, (s * 0.78, yB, zB), (s, 0, 0), 0.03, washer=True, col=STEEL_C, cls=STEEL)
            nut(g, (s * 0.645, 0.0, 0.0), (s, 0, 0), 0.11, col=STEEL_C, cls=STEEL)


def arc(g):
    """Yükseliş yayı (sağda): dişli çember, hafifletme delikli gövde levhası, iç flanş, uç kaburgaları, beşiğe ve kirişe üç bağlantı."""
    a0, a1 = math.radians(ARC_A[0]), math.radians(ARC_A[1])
    xc = (ARC_X[0] + ARC_X[1]) / 2
    gear_sector(g, (xc, 0, 0), 'x', ARC_R, 0.05, a0, a1, 84, 0.022, web=0.86)
    outer = [at_phi(0.865, ARC_A[0] + (ARC_A[1] - ARC_A[0]) * k / 24) for k in range(25)]
    inner = [at_phi(0.62, ARC_A[1] - (ARC_A[1] - ARC_A[0]) * k / 24) for k in range(25)]
    holes = [circle(*at_phi(0.745, a), 0.068, n=16) for a in (262, 290, 318)]
    plate(g, outer + inner, holes, xc - 0.011, xc + 0.011, 'zy', bev=0.004)
    lathe(g, (xc, 0, 0), 'x', [(0.60, -0.025), (0.625, -0.025), (0.625, 0.025), (0.60, 0.025)], n=24, a0=a0, a1=a1, closed=True)
    for a in ARC_A:
        z0, y0 = at_phi(0.61, a)
        z1, y1 = at_phi(0.87, a)
        sweep(g, [(xc, y0, z0), (xc, y1, z1)], [(-0.025, -0.012), (0.025, -0.012), (0.025, 0.012), (-0.025, 0.012)], up=(0, 0, 1))
    # bağlantılar: beşik yanağına iki, kirişe bir
    for a in (258.0, 300.0):
        zz, yy = at_phi(0.60, a)
        boxr(g, xc, -CK1, yy - 0.06, yy + 0.05, zz - 0.05, zz + 0.05, bev=0.006)
    zz, yy = at_phi(0.63, 335.0)
    boxr(g, xc, BM[0], yy - 0.05, yy + 0.06, zz - 0.06, zz + 0.06, bev=0.006)
    with g.lvl(2):
        for a in range(250, 340, 12):
            zz, yy = at_phi(0.71, a)
            for k in (1, -1):
                rv(g, (xc + k * 0.011, yy, zz), (k, 0, 0), 0.007)


def rear_ext(g):
    """Beşiğin arka uzantısı: sağda perçinli kutu kiriş ve geri tepme ölçeği (900–1150 mm, ref 12), ortada yarıklı oluk tabanı, solda
    delikli duvar, arka uç bloğu, piston çubuklarının bağlandığı arka köprü (ref 08)."""
    boxr(g, BM[0], BM[1], BM[2], BM[3], TR1, CZ0, bev=0.012)
    with g.lvl(2):
        for yy in (BM[2] + 0.03, BM[3] - 0.03):
            rv_line(g, (BM[0], yy, CZ0 - 0.08), (BM[0], yy, TR1 + 0.08), 16, RIGHT, 0.008)
    with g.lvl(1):
        box(g, (-0.32, BM[3] + 0.002, -1.495), (0.08, 0.004, 0.39), BRIGHT_C, BRIGHT)
    with g.lvl(2):
        for k in range(11):
            zt = -0.47 - 0.900 - 0.025 * k
            big = k % 4 == 0
            box(g, (-0.30 - (0.01 if big else 0.0), BM[3] + 0.0045, zt), (0.05 if big else 0.03, 0.001, 0.0035), 0x1A1B1C, BLACK)
    for (xa, xb) in ((BM[1], -0.05), (0.05, 0.245)):
        slab(g, [(xa, TR1), (xb, TR1), (xb, CZ0), (xa, CZ0)], [], TRF[0], TRF[1], 'xz')
    slab(g, [(CZ0, TRF[0]), (TR1, TRF[0]), (TR1, 0.20), (CZ0, 0.20)], [], 0.245, 0.258, 'zy', pat=P_PERF)
    cylp(g, (0.2515, 0.212, CZ0), (0.2515, 0.212, TR1), 0.012, n=8)
    boxr(g, BM[1], 0.258, TRF[0], -0.05, TR1 - 0.04, TR1, bev=0.006)
    with g.lvl(2):
        hexnut(g, (0.0, -0.16, TR1 - 0.04), REAR, 0.04, washer=True)
    # arka köprü: ters U, ortadan geri getirici çubuğunun bağlantı bloğu sarkar; altta fren çubuğunun bağlantısı
    z0, z1 = BRG[1], BRG[0]
    portal = [(-0.37, BM[3]), (-0.27, BM[3]), (-0.27, 0.55), (-0.08, 0.55), (-0.08, 0.33), (0.08, 0.33), (0.08, 0.55), (0.245, 0.55),
              (0.245, TRF[0]), (0.29, TRF[0]), (0.29, 0.665), (-0.37, 0.665)]
    prism(g, portal, z0, z1, 'xy', bev=0.008)
    boxr(g, -0.10, 0.10, -0.52, TRF[0], z0, z1, bev=0.006)
    with g.lvl(2):
        for cy in (RU_Y, BU_Y):
            hexnut(g, (0.0, cy, z0), REAR, 0.06, washer=True)
        for xx in (-0.32, 0.27):
            nut_line(g, (xx, 0.10, z0), (xx, 0.58, z0), 3, REAR, 0.018)


def rods(g):
    """Piston çubukları (parlak): arka köprüye bağlı, öndeki silindirlere salmastradan girer (silindirler namluyla geri teper)."""
    cylp(g, (0.0, RU_Y, BRG[0]), (0.0, RU_Y, CY0 - 0.05), 0.040, BRIGHT_C, BRIGHT, n=16)
    cylp(g, (0.0, BU_Y, BRG[0]), (0.0, BU_Y, CY0 - 0.05), 0.035, BRIGHT_C, BRIGHT, n=16)


def fuze_setter(g):
    """Tapa makinesi (solda, oluğun yanında; COEOM: 10,5 cm Flak ile aynı, TM-E şekil 63'te solda; refs 07, 09, 11): yanaktaki göbekten
    kollu, bantlı uzun silindir gövde, önde dişli başlık ve motoru, ayar kadranı, arkada cıvatalı kapak, oluk duvarına iki destek
    (yer ve biçim çıkarım)."""
    x, y = FS_X, FS_Y
    cyl(g, (CK1 + 0.015, y, -0.34), 0.07, 0.03, 'x', n=20, bev=0.006)
    sweep(g, [(CK1 + 0.02, y, -0.34), (0.35, y, -0.40), (x, y, -0.47)], [(-0.025, -0.05), (0.025, -0.05), (0.025, 0.05), (-0.025, 0.05)],
          up=(0, 1, 0))
    prof = [(0.0, -0.44), (0.10, -0.44), (0.132, -0.452), (0.14, -0.47), (0.14, -0.60), (FS_R, -0.625), (FS_R, -1.86), (0.112, -1.885),
            (0.085, -1.90), (0.0, -1.905)]
    lathe(g, (x, y, 0), 'z', prof, n=32)
    with g.lvl(1):
        for zz in (-0.85, -1.25, -1.65):
            ring(g, (x, y, 0), 'z', FS_R - 0.004, FS_R + 0.008, zz - 0.02, zz + 0.02, n=32)
    boxr(g, x - 0.055, x + 0.055, y + 0.12, y + 0.22, -0.60, -0.47, bev=0.01)
    with g.lvl(1):
        gauge(g, (x, y + 0.222, -0.535), UP, FRONT, 0.032)
    cyl(g, (x, y + 0.165, -0.80), 0.045, 0.26, 'z', n=18, bev=0.005)
    cyl(g, (x, y + 0.165, -0.94), 0.048, 0.02, 'z', n=18)
    for zz in (-0.72, -0.88):
        boxr(g, x - 0.03, x + 0.03, y + 0.10, y + 0.125, zz - 0.02, zz + 0.02)
    with g.lvl(2):
        nut_ring(g, (x, y, -1.90), REAR, 0.096, 8, 0.016)
        nut_ring(g, (x, y, -0.44), FRONT, 0.085, 6, 0.014)
    for zz in (-0.95, -1.55):
        boxr(g, 0.258, x - 0.06, y - 0.16, y - 0.08, zz - 0.03, zz + 0.03, bev=0.006)
    rcable(g, [(x, y + 0.21, -0.92), (x - 0.04, y + 0.23, -1.05), (x - 0.10, y + 0.18, -1.20), (0.30, 0.22, -1.40), (0.27, 0.22, -1.55)],
           r=0.009, clips=(3,))


def top_housing(g):
    """Beşiğin üstünde delikli trapez kutu (önünde yuvarlak delik; refs 05, 07, 08) ve arka köprüye uzanan boru (ref 05; ikisinin
    görevi belirsiz)."""
    poly = [(-0.20, CBH), (0.20, CBH), (0.13, 0.89), (-0.13, 0.89)]
    prism(Drop(g, DOWN), poly, -0.10, CZ1, 'xy', pat=P_PERF, bev=0.008)
    disc(g, (0.0, 0.775, CZ1 + 0.0015), FRONT, 0.06, n=20, col=0x151617, cls=BLACK)
    with g.lvl(1):
        torus(g, (0.0, 0.775, CZ1 + 0.002), 'z', 0.064, 0.007, n=20, m=5)
    with g.lvl(2):
        for zz in (-0.05, 0.17, 0.36):
            for k in (1, -1):
                nut(g, (k * 0.205, CBH, zz), UP, 0.016)
    cylp(g, (0.0, 0.74, -0.08), (0.0, 0.74, BRG[1] - 0.01), 0.075, n=20)
    cyl(g, (0.0, 0.74, BRG[1] - 0.03), 0.083, 0.04, 'z', BLACK_C, BLACK, n=20)
    with g.lvl(1):
        torus(g, (0.0, 0.74, (BRG[0] + BRG[1]) / 2), 'z', 0.079, 0.008, n=16, m=5, a0=0.0, a1=math.pi)
        torus(g, (0.0, 0.74, -0.30), 'z', 0.079, 0.008, n=16, m=5, a0=0.0, a1=math.pi)


def rear_housing(g):
    """Beşiğin sağ arkasında, kirişin üstünde yüksek kutu, üstünde eğik boru, dirsek ve siyah başlıklı kısa boru (refs 07, 12, 11;
    görevi belirsiz, görüldüğü gibi)."""
    x0, x1, by0, by1, bz0, bz1 = -0.42, -0.318, -0.10, 0.30, -0.88, -0.43
    boxr(g, x0, x1, by0, by1, bz0, bz1, bev=0.014, seg=2)
    with g.lvl(1):
        plate(Drop(g, LEFT), rrect(bz0 + 0.07, by0 + 0.08, bz1 - 0.07, by1 - 0.06, 0.02, n=3), [], x0 - 0.006, x0, 'zy',
              col=0x26292B, cls=BLACK)
        tag1(g, (x0 - 0.007, by1 - 0.035, (bz0 + bz1) / 2), RIGHT, UP, 0.09, 0.04)
    with g.lvl(2):
        for zz in (bz0 + 0.04, bz1 - 0.04):
            for yy in (by0 + 0.05, (by0 + by1) / 2, by1 - 0.05):
                nut(g, (x0, yy, zz), RIGHT, 0.014)
    # eğik boru, dirsek, kısa boru ve siyah başlık
    xc = (x0 + x1) / 2
    cylp(g, (xc, by1 - 0.01, -0.72), (xc, 0.47, -0.68), 0.038, n=16)
    cyl(g, (xc, by1 + 0.012, -0.72), 0.052, 0.024, 'y', n=16, bev=0.004)
    boxr(g, xc - 0.055, xc + 0.055, 0.45, 0.56, -0.74, -0.62, bev=0.012)
    cylp(g, (xc, 0.505, -0.62), (xc, 0.505, -0.54), 0.032, n=14)
    lathe(g, (xc, 0.505, -0.54), 'z', [(0.0, 0.0), (0.036, 0.0), (0.040, 0.01), (0.036, 0.022), (0.040, 0.034), (0.036, 0.046),
                                       (0.040, 0.058), (0.034, 0.07), (0.0, 0.074)], BLACK_C, RUBBER, n=14)
    with g.lvl(2):
        nut_ring(g, (xc, by1 + 0.024, -0.72), UP, 0.044, 4, 0.012, a0=math.pi / 4)
        for zz in (-0.72, -0.64):
            nut(g, (xc - 0.055, 0.505, zz), RIGHT, 0.012)


# ================================================================ GERİ TEPEN KISIM
def recoil(g):
    L = float(os.environ.get('AA128_GERI', '0') or 0)
    with g.at(Tr(0, 0, -L)):
        barrel(g)
        breech(g)
        cylinders(g)
        claw(g)
        rollers(g)
        pointer(g)


def barrel(g):
    """Namlu: ceket (kama halkasından 3,5 m'ye), bilezik, konik namlu ucu ve hafif ağız kalınlaşması (ref 05)."""
    prof = [(0.185, 0.05), (0.185, 3.49), (0.190, 3.505), (0.192, 3.52), (0.192, 4.00), (0.188, 4.03), (0.150, 4.045), (0.132, 4.06),
            (0.118, 5.70), (0.100, 7.36), (0.106, 7.40), (0.106, 7.51), (0.101, 7.535), (0.064, 7.535)]
    lathe(g, (0, 0, 0), 'z', prof, n=48)
    bore(g, 0.064, 7.10, MZ, n=24)


def breech(g):
    """Kama halkası, sağa sürülen yassı kama (sağ yüzde ucu, arka yüzde kapanış levhası ve ateşleme iğnesi yuvası), sağ yüzde sürgü
    krankı ve kolu, solda elektrikli ateşleme kutusu, üstte ve altta silindir kelepçeleri."""
    boxr(g, -0.21, 0.21, -0.19, 0.21, BF, 0.25, bev=0.025, seg=2)
    boxr(Drop(g, LEFT), -0.218, -0.209, -0.13, 0.13, -0.26, -0.04, STEEL_C, STEEL, bev=0.003)
    boxr(Drop(g, FRONT), -0.205, 0.16, -0.13, 0.13, BF - 0.006, BF + 0.002, STEEL_C, STEEL)
    cyl(g, (0.0, 0.0, BF - 0.018), 0.03, 0.026, 'z', STEEL_C, STEEL, n=14)
    with g.lvl(1):
        cyl(g, (-0.217, 0.13, 0.10), 0.032, 0.018, 'x', STEEL_C, STEEL, n=14)
        boxr(g, -0.232, -0.214, 0.115, 0.145, -0.15, 0.10, STEEL_C, STEEL)
        cyl(g, (-0.224, 0.13, -0.15), 0.014, 0.024, 'x', BRIGHT_C, BRIGHT, n=8)
        cyl(g, (-0.224, 0.13, 0.10), 0.014, 0.024, 'x', BRIGHT_C, BRIGHT, n=8)
        boxr(g, 0.21, 0.232, 0.0, 0.10, -0.22, -0.10, D, STEEL, bev=0.004)
        cyl(g, (0.221, 0.11, -0.16), 0.01, 0.02, 'y', STEEL_C, STEEL, n=8)
        tag1(g, (0.15, 0.2105, 0.10), UP, FRONT, 0.08, 0.05)
    with g.lvl(2):
        for zz in (-0.25, 0.20):
            for xx in (-0.16, 0.16):
                nut(g, (xx, 0.21, zz), UP, 0.02)
    # kelepçeler
    boxr(g, -0.07, 0.07, 0.20, 0.262, -0.22, -0.06, bev=0.006)
    ring(g, (0, RU_Y, 0), 'z', RU_R, RU_R + 0.02, -0.22, -0.06, n=36)
    boxr(g, -0.035, 0.035, -0.30, -0.18, -0.22, -0.06, bev=0.006)
    ring(g, (0, BU_Y, 0), 'z', BU_R, BU_R + 0.017, -0.22, -0.06, n=32)
    with g.lvl(2):
        for (cy, r) in ((RU_Y, RU_R + 0.02), (BU_Y, BU_R + 0.017)):
            for k in (1, -1):
                nut(g, (k * r * 0.72, cy + r * 0.69, -0.14), (k * 0.72, 0.69, 0), 0.016)


def cylinders(g):
    """Geri getirici (üstte) ve fren (altta) silindirleri: arkada salmastra ve somunu, önde yuvarlak uç; dolum tapaları (pirinç)."""
    lathe(g, (0, RU_Y, 0), 'z', [(0.045, -0.33), (0.075, -0.33), (0.08, -0.305), (0.125, -0.295), (0.150, -0.272), (RU_R, CY0),
                                 (RU_R, RU_Z1 - 0.09), (0.150, RU_Z1 - 0.05), (0.125, RU_Z1 - 0.02), (0.07, RU_Z1), (0.0, RU_Z1 + 0.005)], n=40)
    lathe(g, (0, BU_Y, 0), 'z', [(0.040, -0.33), (0.068, -0.33), (0.072, -0.305), (0.108, -0.295), (0.128, -0.272), (BU_R, CY0),
                                 (BU_R, BU_Z1 - 0.12), (0.128, BU_Z1 - 0.06), (0.108, BU_Z1 - 0.025), (0.065, BU_Z1 - 0.005), (0.0, BU_Z1)], n=36)
    with g.lvl(1):
        cyl(g, (0.0, RU_Y + RU_R + 0.006, RU_Z1 - 0.25), 0.016, 0.016, 'y', BRASS_C, BRASS, n=10)
        cyl(g, (0.0, BU_Y - BU_R - 0.006, BU_Z1 - 0.30), 0.014, 0.016, 'y', BRASS_C, BRASS, n=10)
        cyl(g, (-RU_R - 0.006, RU_Y, RU_Z1 - 0.40), 0.014, 0.016, 'x', BRASS_C, BRASS, n=10)
    with g.lvl(2):
        nut_ring(g, (0, RU_Y, -0.33), REAR, 0.06, 6, 0.016)
        nut_ring(g, (0, BU_Y, -0.33), REAR, 0.055, 6, 0.014)


def claw(g):
    """Namlu kelepçesi (Rohrklaue): ceket bandı, geri getiriciye ve frene bantlar, sağda dikme (ref 05), altta frene uzanan kutu."""
    z0, z1 = 2.00, 2.08
    ring(g, (0, 0, 0), 'z', 0.185, 0.215, z0, z1, n=48)
    ring(g, (0, RU_Y, 0), 'z', RU_R, RU_R + 0.022, z0, z1, n=36)
    ring(g, (0, BU_Y, 0), 'z', BU_R, BU_R + 0.02, z0, z1 + 0.30, n=32)
    boxr(g, -0.07, 0.07, 0.205, 0.245, z0, z1)
    boxr(g, -0.075, 0.075, -0.285, -0.205, z0, z1 + 0.30, bev=0.008)
    zc = (z0 + z1) / 2
    boxr(g, -0.245, -0.222, BU_Y - 0.02, RU_Y + 0.02, z0 + 0.008, z1 - 0.008)
    boxr(g, -0.245, RU_R * -0.95, RU_Y - 0.02, RU_Y + 0.02, z0 + 0.01, z1 - 0.01)
    boxr(g, -0.245, BU_R * -0.95, BU_Y - 0.02, BU_Y + 0.02, z0 + 0.01, z1 - 0.01)
    with g.lvl(2):
        for (cy, r) in ((0.0, 0.215), (RU_Y, RU_R + 0.022), (BU_Y, BU_R + 0.02)):
            for k in (1, -1):
                nut(g, (k * r * 0.70, cy - r * 0.714, zc), (k * 0.70, -0.714, 0), 0.018)


def rollers(g):
    """Sürme makaraları (TM-E: namlu girişinde iki yatay lastik makara): kama halkasının arkasında iki yan levha, makaralar ve
    tahrik kutusu (namluyla geri teper; tahmin)."""
    for s in (1, -1):
        xa, xb = sorted((s * 0.087, s * 0.099))
        plate(g, rrect(-0.445, -0.20, BF + 0.01, 0.20, 0.03, n=3), [], xa, xb, 'zy', bev=0.003)
    for yy in (-0.135, 0.135):
        cyl(g, (0.0, yy, -0.385), 0.045, 0.172, 'x', RUBBER_C, RUBBER, n=20)
        cyl(g, (0.0, yy, -0.385), 0.012, 0.21, 'x', STEEL_C, STEEL, n=8)
    boxr(g, -0.155, -0.099, -0.06, 0.06, -0.43, -0.33, D, STEEL, bev=0.006)


def pointer(g):
    """Geri tepme göstergesinin ibresi: kama halkasının sağ altından kirişin üstündeki ölçeğe."""
    boxr(g, -0.212, -0.200, -0.085, -0.065, -0.475, -0.28, STEEL_C, STEEL)
    boxr(g, -0.31, -0.200, -0.085, -0.065, -0.475, -0.463, STEEL_C, STEEL)
    prism(g, [(-0.31, -0.085), (-0.29, -0.085), (-0.30, -0.097)], -0.475, -0.463, 'xy', BRIGHT_C, BRIGHT)


# ================================================================ doku kancası
_SH8 = ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1))


def _np():
    import numpy
    return numpy


def _dil(m):
    out = m.copy()
    for sh in _SH8:
        out |= _np().roll(m, sh, (0, 1))
    return out


def _spread(src, A, B, region, iters):
    np = _np()
    A, B, ok = A.copy(), B.copy(), src.copy()
    todo = region & ~src
    for _ in range(iters):
        if not todo.any():
            break
        okf = ok.astype(np.float32)
        a1, a2 = A * okf, B * okf
        s1, s2, cnt = np.zeros_like(A), np.zeros_like(A), np.zeros_like(A)
        for sh in _SH8:
            s1 += np.roll(a1, sh, (0, 1))
            s2 += np.roll(a2, sh, (0, 1))
            cnt += np.roll(okf, sh, (0, 1))
        f = todo & (cnt > 0)
        A[f] = s1[f] / cnt[f]
        B[f] = s2[f] / cnt[f]
        ok |= f
        todo &= ~f
    return A, B, ok


def unhide_ao(AO, AOS, cover, k=4, iters=48):
    """Gizli dokunun ortam gölgesi (aa120): temas eden gizli yüzler parça yokmuş gibi doldurulur (geri tepmede açığa çıkan çubuk ve
    silindir yüzleri, seyreltmede açılan levha altları kara kalmasın)."""
    np = _np()
    hid = cover & (AOS < 0.06) & (AO < 0.12)
    vis = cover & ~hid
    edge1 = hid & _dil(vis)
    near = hid.copy()
    for _ in range(k + 1):
        near = _dil(near) & cover
    far = cover & ~near
    An, Bn, okn = _spread(vis, AO, AOS, hid, iters)
    Af, Bf, okf = _spread(far, AO, AOS, cover, iters)
    inner = hid & ~edge1
    use_f = inner & okf
    use_n = hid & ~use_f & okn
    AO[use_f], AOS[use_f] = Af[use_f], Bf[use_f]
    AO[use_n], AOS[use_n] = An[use_n], Bn[use_n]
    rest = hid & ~use_f & ~use_n
    AO[rest], AOS[rest] = 0.72, 0.85


def paint(P):
    """Sabit mevzide yıpranmış RAL 7021 (koşucunun genel eskitmesinden önce): gizli yüzlerin ortam gölgesi; yatak levhasında toz,
    saplamalardan pas akıntısı ve kenar pası; betonda yağ ve pas lekeleri, kaide dibinde toz; kaidenin bileziğinden inen yağ izleri;
    elle aşınan yerler (jantlar, korkuluk, ayaklık, merdiven); platform sacında postal izi; oluk tabanında mermi sürtünmesiyle açılmış
    çelik ve pas; kama yüzünde ve makaralarda barut isi; namlu ucunda ısı rengi; dişlilerde gres; yatak kapaklarından inen pas; dik
    yüzlerde üst kenardan inen izler; en sonda koşucunun dikey akıntısının yarısı geri alınır."""
    import numpy as np
    f32 = np.float32
    unhide_ao(P.AO, P.AOS, P.cover)
    x, y, z = P.x, P.y, P.z
    ax = np.abs(x)
    cov = P.cover
    C = P.C
    L = lambda h: np.array(P.lin_hex(h), f32)
    near = lambda h: np.all(np.abs(C - L(h)) < 0.0004, axis=-1)
    base = cov & (P.pid == P.PID['base'])
    yawp = cov & (P.pid == P.PID['yaw'])
    links = cov & np.isin(P.pid, [v for k_, v in P.PID.items() if k_[:2] in ('la', 'lb', 'lp')])
    gun = cov & ((P.pid == P.PID['pitch']) | (P.pid == P.PID['recoil']))
    rec = cov & (P.pid == P.PID['recoil'])
    pc = cov & (P.cls == P.K.PAINT)
    conc = cov & (P.cls == P.K.CONCRETE)
    steel = cov & (P.cls == P.K.STEEL)
    bright = cov & (P.cls == P.K.BRIGHT)
    hand = cov & near(HAND)
    nA = P.fbm(x * 5.3 + 1.7, y * 5.3 + 3.1, z * 5.3 + 5.3, 3)
    nB = P.fbm(x * 17 + 4.1, y * 17 + 1.9, z * 17 + 7.7, 3)
    nC = P.fbm(x * 1.3 + 9.1, y * 1.3 + 4.4, z * 1.3 + 2.2, 2)
    nD = P.fbm(x * 9.0 + 6.2, y * 9.0 + 2.8, z * 9.0 + 3.9, 3)
    up = np.clip((P.ny - 0.3) / 0.5, 0, 1)
    r = np.hypot(x, z)
    DUSTc = L(DUST)
    bz, by = z - TZ, y - TY          # beşikte (dinlenme duruşu)

    # 1. ince toz örtüsü: taban çok, kundak orta, beşik ve namlu az; üst yüzlerde kalın
    veil = pc & base
    C = np.where(veil[..., None], P.mix(C, DUSTc, np.clip(0.06 + 0.06 * nC + 0.14 * up, 0, 0.24)), C)
    veilY = pc & (yawp | links)
    C = np.where(veilY[..., None], P.mix(C, DUSTc, np.clip(0.02 + 0.04 * nC + 0.08 * up, 0, 0.13)), C)
    veilG = pc & gun
    C = np.where(veilG[..., None], P.mix(C, DUSTc, np.clip(0.015 + 0.03 * nC + 0.05 * up, 0, 0.09)), C)

    # 2. yatak levhası: üstte toz lekeleri, saplamaların dibinden dışa pas akıntısı, pahlı kenarda pas
    plate_ = base & pc & (y > BP0 - 0.001) & (y < BP1 + 0.002) & (r > 0.52) & (r < BPR + 0.004)
    topP = plate_ & (P.ny > 0.8)
    dA = np.clip(0.10 + 0.25 * nC + 0.25 * np.clip((nB - 0.5) / 0.3, 0, 1), 0, 0.5)
    C = np.where(topP[..., None], P.mix(C, DUSTc * (0.92 + 0.16 * nB)[..., None], dA), C)
    ang = np.arctan2(x, z)
    st = np.zeros_like(x)
    for k in range(20):
        a = 2 * math.pi * (k + 0.5) / 20
        da = np.angle(np.exp(1j * (ang - a)))
        w = (np.exp(-(da * r / (0.012 + 0.02 * P.n1)) ** 2) * np.clip(1 - np.abs(r - (STUD_R + 0.035)) / (0.035 + 0.03 * P.n2), 0, 1)
             * (r > STUD_R + 0.01))
        st = np.maximum(st, w)
    rustP = plate_ & (st > 0.05)
    C = np.where(rustP[..., None], P.mix(C, L(RUST) * (0.8 + 0.4 * nB)[..., None], np.clip(0.7 * st, 0, 0.7)), C)
    edgeP = plate_ & (r > BPR - 0.03)
    C = np.where(edgeP[..., None], P.mix(C, L(RUST) * (0.75 + 0.5 * nD)[..., None], np.clip(0.25 + 0.4 * nB, 0, 0.6)), C)
    studs = base & pc & (r > STUD_R - 0.05) & (r < STUD_R + 0.05) & (y > BP1 + 0.001) & (y < BP1 + 0.07)
    C = np.where(studs[..., None], P.mix(C, L(RUST), np.clip(0.30 + 0.35 * nB, 0, 0.6)), C)

    # 3. beton: kundağın altında yağ damlası lekeleri, yuva kenarında pas, genel kir; kaide dibinde toz
    if conc.any():
        oil = conc & (r < 1.55) & (P.ny > 0.8) & ((nA * 0.7 + nB * 0.5) > 0.78)
        C = np.where(oil[..., None], P.mix(C, L(0x2E2A24), np.clip((nA * 0.7 + nB * 0.5 - 0.78) * 3.0, 0, 0.55)), C)
        rimR = conc & (r < REC_R + 0.10)
        tR = np.clip(0.18 + 0.2 * nB, 0, 0.35) * np.clip((REC_R + 0.10 - r) / 0.10, 0, 1)
        C = np.where(rimR[..., None], P.mix(C, L(0x7A5A3E), tR), C)
        grime = conc & (P.ny > 0.8)
        C = np.where(grime[..., None], P.mix(C, L(0x7E786C), np.clip(0.15 + 0.35 * nC * nA, 0, 0.4)), C)
        P.GL = P.GL + 0.15 * oil
    ped = base & pc & (r < 0.53) & (y < 0.60)
    C = np.where(ped[..., None], P.mix(C, DUSTc, np.clip((0.60 - y) / 0.40, 0, 1) ** 1.3 * (0.25 + 0.3 * nA)), C)

    # 4. kaidenin bileziğinden ve dişli çemberinden inen yağ izleri
    sk = P.fbm(x * 9.0 + 2.0, y * 0.6, z * 9.0 + 5.0, 3)
    runs = base & (r < 0.45) & (r > 0.32) & (y < 0.95) & (y > 0.25) & (np.abs(P.ny) < 0.4) & (sk > 0.60)
    fall = np.clip(1 - (0.95 - y) / (0.45 + 0.3 * P.n2), 0, 1)
    C = np.where(runs[..., None], P.mix(C, L(0x27241E), np.clip(0.55 * fall, 0, 0.55)), C)
    P.GL = P.GL + 0.2 * runs * fall
    gearB = base & steel & (y > 0.95) & (y < 1.0) & (r > 0.42)
    C = np.where(gearB[..., None], P.mix(C, L(0x2A2720), np.clip(0.45 + 0.3 * nB, 0, 0.75)), C)
    P.OIL = np.maximum(P.OIL, 0.6 * gearB)

    # 5. elle aşınan yerler: işaretli boya (HAND) incelmiş, yer yer çıplak çelik; oturaklar, ayaklıklar, basamaklar
    if hand.any():
        w = np.clip((P.fbm(x * 30, y * 30, z * 30, 2) - 0.40) / 0.2, 0, 1)
        C = np.where(hand[..., None], P.mix(C * 1.06, L(0x76787A) * (0.8 + 0.4 * P.hi)[..., None], 0.6 * w), C)
        P.GL = P.GL + 0.25 * hand * w
    worn = [(-1.18, 1.06, -0.95, 0.22), (-1.20, 1.06, 1.20, 0.22), (-0.80, 1.30, -0.42, 0.12), (-0.80, 1.33, 0.86, 0.10),
            (-0.67, 1.05, -0.76, 0.07), (-0.67, 1.05, -0.24, 0.07), (-0.67, 1.05, 0.56, 0.07), (-0.67, 1.05, 1.06, 0.07),
            (-0.80, 1.92, 0.70, 0.10), (1.40, 0.40, -1.08, 0.18), (1.40, 0.70, -1.08, 0.18), (1.10, 1.04, -1.30, 0.30)]
    for (cx, cy, cz, rr) in worn:
        d = np.sqrt((x - cx) ** 2 + (y - cy) ** 2 + (z - cz) ** 2)
        hw = pc & (d < rr) & (nB > 0.48 + 0.35 * d / rr)
        C = np.where(hw[..., None], P.mix(C, L(0x6E7072), 0.55), C)

    # 6. platform döşemesi, basamaklar: postal izi, köşelerde toz, baklava tepelerinde açılmış çelik
    deck = (yawp & pc & (P.pat == P.K.P_TREAD) & (P.ny > 0.8))
    if deck.any():
        corner = np.clip((0.92 - P.AOS) / 0.35, 0, 1)
        C = np.where(deck[..., None], P.mix(C, DUSTc * (0.9 + 0.2 * nB)[..., None], np.clip(corner * (0.4 + 0.5 * nB) + 0.15 * nC, 0, 0.6)), C)
        boot = deck & (nB > 0.52) & (nA > 0.42)
        C = np.where(boot[..., None], P.mix(C, L(0x6A6C6E), np.clip((nB - 0.52) / 0.2, 0, 1) * 0.6), C)
        P.GL = P.GL + 0.12 * boot

    # 7. oluk tabanı: mermi kızağı boyunca açılmış çelik (iki şerit), kenarlarda pas
    tr = gun & (by > TRF[1] - 0.004) & (by < TRF[1] + 0.004) & (P.ny > 0.8) & (bz < CZ0) & (bz > TR1) & (ax < 0.25)
    if tr.any():
        lane = np.exp(-((ax - 0.10) / (0.025 + 0.02 * P.n1)) ** 2)
        C = np.where(tr[..., None], P.mix(C, L(0x7C7F82) * (0.8 + 0.4 * P.hi)[..., None], np.clip(lane * (0.5 + 0.5 * nB), 0, 0.85)), C)
        P.GL = P.GL + 0.30 * tr * lane
        edge = tr & (ax > 0.20)
        C = np.where(edge[..., None], P.mix(C, L(RUST) * (0.8 + 0.4 * nD)[..., None], np.clip(0.3 + 0.4 * nB, 0, 0.65)), C)

    # 8. barut isi: kama yüzünün çevresi, makaralar, oluğun ön ucu
    bfz = TZ + BF
    dd = np.sqrt(x ** 2 + ((y - TY) * 1.2) ** 2 + ((z - bfz) * 0.9) ** 2)
    sootB = gun & (dd < 0.45) & (z < bfz + 0.05)
    C = np.where(sootB[..., None], P.mix(C, L(0x1A1815), np.clip((1 - dd / 0.45) ** 1.4 * (0.55 + 0.4 * nB), 0, 0.75)), C)

    # 9. namlu ucunda ısı rengi ve incelmiş boya (koşucu ağzı isler)
    chase = rec & pc & (bz > 5.6) & (bz < MZ - 0.01) & (np.hypot(x, y - TY) < 0.14)
    ht = np.clip((bz - 5.6) / 1.6, 0, 1)
    C = np.where(chase[..., None], P.mix(C, L(0x3B3530), np.clip(0.35 * ht * (0.6 + 0.5 * nA), 0, 0.4)), C)

    # 10. dişliler ve muylular: koyu gres (OIL koşucuda koyulaştırır ve parlatır)
    rD = np.hypot(by, bz)
    pcx, pcy, pcz = pinion_c()
    arcT = gun & steel & (x < -0.41) & (x > -0.48) & (rD > 0.93) & (rD < 0.98)
    pinE = yawp & steel & (np.abs(x - pcx) < 0.035) & (np.hypot(y - pcy, z - pcz) < 0.075)
    pinT = yawp & steel & (np.hypot(x - TP[0], z - TP[1]) < 0.085) & (y < 1.0)
    jr = gun & (rD < 0.105) & (ax > 0.30) & (ax < 0.61)
    gm = arcT | pinE | pinT | jr
    C = np.where(gm[..., None], P.mix(C, L(0x2A2720), np.clip(0.45 + 0.3 * nB, 0, 0.75)), C)
    P.OIL = np.maximum(P.OIL, 0.6 * gm * np.clip(0.5 + nA, 0, 1))
    rodsM = gun & bright & (ax < 0.05) & (bz < CY0) & (bz > BRG[0])
    P.OIL = np.maximum(P.OIL, 0.35 * rodsM)

    # 11. yatak kapaklarından ve dişli kutusunun kapağından inen pas akıntısı
    def drips(mask, u, top, n_, u0, u1, length):
        st_ = np.zeros_like(x)
        for k in range(n_):
            uk = u0 + (u1 - u0) * (k + 0.5) / n_
            g_ = np.exp(-((u - uk) / (0.008 + 0.010 * P.n1)) ** 2) * np.clip(1 - (top - y) / (length * (0.6 + 0.8 * P.n2)), 0, 1)
            st_ = np.maximum(st_, g_ * (y < top))
        return mask * st_
    rr_ = np.zeros_like(x)
    for s in (1, -1):
        m = pc & yawp & (np.abs(x - s * FR1) < 0.004) & (z > TZ - 0.30) & (z < TZ + 0.30)
        rr_ = np.maximum(rr_, drips(m, z, TY - 0.22, 4, TZ - 0.20, TZ + 0.20, 0.30))
    for bx in (EB, FG):
        m = pc & yawp & (P.nx < -0.8) & ((np.abs(x - bx[0]) < 0.004) | (np.abs(x - bx[0] + 0.008) < 0.004))
        rr_ = np.maximum(rr_, drips(m, z, bx[3] - 0.02, 4, bx[4] + 0.04, bx[5] - 0.04, 0.22))
    C = P.mix(C, L(RUST) * (0.75 + 0.5 * P.hi)[..., None], np.clip(0.6 * rr_, 0, 0.65))

    # 12. dik yüzlerde üst kenardan inen ince pas ve kir izleri
    vert = pc & (np.abs(P.ny) < 0.3) & (yawp | gun | links)
    stk = P.fbm(x * 26 + 1.3, y * 0.45 + 2.2, z * 26 + 4.1, 3)
    thinS = np.clip((stk - 0.60) / 0.1, 0, 1)
    sA = vert * thinS * (0.5 + 0.5 * nC)
    rustS = sA * (nA > 0.50)
    C = P.mix(C, L(RUST) * (0.85 + 0.3 * nB)[..., None], np.clip(0.45 * rustS, 0, 0.45))
    C = P.mix(C, L(0x34322C), np.clip(0.25 * sA * (nA <= 0.50), 0, 0.25))

    # 13. koşucunun dikey akıntısının yarısı geri alınır (uzun düz levhada oluklu sac gibi duruyordu)
    painted = cov & ((P.cls == P.K.PAINT) | (P.cls == P.K.BLACK))
    sd = 1 - np.clip((np.abs(P.ny) - 0.35) / 0.35, 0, 1)
    stk0 = P.fbm(x * 13 + 5.0, y * 0.55, z * 13, 3)
    dark = 0.26 * WEAR * sd * np.clip((stk0 - 0.47) / 0.22, 0, 1) * painted
    C = C / (1 - 0.5 * dark)[..., None]
    P.C = C


def oil_spots(g):
    """Yağ ve gres (dünya koordinatı, dinlenme duruşu)."""
    for s in (1, -1):
        g.oil.append(((s * 0.53, TY, TZ), 0.14))
        g.oil.append(((s * 0.40, TY, TZ), 0.10))
        g.oil.append(((s * EQ_X, EQ_A[0], EQ_A[1]), 0.07))
        g.oil.append(((s * EQ_X, TY + EQ_B[0], TZ + EQ_B[1]), 0.07))
    pcx, pcy, pcz = pinion_c()
    g.oil += [((pcx, pcy, pcz), 0.10), ((TP[0], 0.975, TP[1]), 0.09), ((0.0, TY, TZ + BF), 0.14),
              ((0.0, TY, TZ + CZ1), 0.14), ((0.0, TY + RU_Y, TZ + CZ1), 0.10), ((0.0, TY + BU_Y, TZ + CZ1), 0.10),
              ((FS_X, TY + FS_Y, TZ - 0.53), 0.09), ((0.0, TY + RU_Y, TZ - 0.32), 0.07), ((0.0, TY + BU_Y, TZ - 0.32), 0.07)]
    for k in range(8):
        a = 2 * math.pi * (k + 0.3) / 8
        g.oil.append(((0.48 * math.sin(a), 1.00, 0.48 * math.cos(a)), 0.07))
    for a in (255.0, 290.0, 325.0):
        zz, yy = at_phi(0.96, a)
        g.oil.append(((-0.445, TY + yy, TZ + zz), 0.09))


def build(g):
    oil_spots(g)
    with g.part('base'):
        base(g)
    with g.part('yaw'):
        yaw(g)
    equilibrators(g)
    with g.part('pitch'):
        pitch(g)
    with g.part('recoil'):
        recoil(g)
