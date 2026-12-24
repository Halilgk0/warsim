# Type 98 (1938) 20 mm uçaksavar makineli topu (九八式高射機関砲), atış duruşunda: tekerlekler sökülmüş ve yanda yerde, top ön ayak ve
# iki kuyruk üstünde. Ayrıntılı model (2026-12-24). Düzen: S/hava/ref/aa20j (kaynak.txt), en çok ref 01 (atış duruşu), ref 05 (yan ve üst
# görünüş, ölçek), Pekin askerî müzesi (ayrıntı), ref 04 (sağ yan), ref 09 (yerdeki tekerlekler, nişangâhın iki çubuğu), SS18 şekil 112.
# Plan, ölçekler ve tahminler: S/hava/cikti/aa20j/plan.md.
#   - Taban (base): konik döner kaide gövdesi, taban tablası, ön ayak (kaldırma gözü, iki tutamak, yuvarlak pabuç), 120° açılmış iki kuyruk
#     (bilezik, çeki kolu yuvası, tesviye krikosu, bel pabucu, eğri kol), üç boru destek (dişli bilezik, küre ayak, T pim), yaylı dingil
#     (kolları yukarı çevrili, tekerleksiz muylu uçları). Yerde: iki ahşap tekerlek, 70'lik fişek sandıkları, brandada yedek şarjörler
#     ve fişekler, nişangâh sandığı, çeki kolları, boş kovanlar.
#   - Dönen kısım (yaw): tabla, dönüş kilidi, sol yan levha (cıvatalı takviye, oval künye, arkaya nişangâh sütunu ve omuz dayanağı braketi),
#     sağ yan levha, muylu kapakları, yükseliş sonsuz vida kutusu, uzun mil, üç kollu el çarkı, nişangâh sütunu ve masası, omuz dayanağı,
#     ateşleme kolu, S kollu yelpaze oturak, esnek mil.
#   - Beşik (pitch): kızak, silindirlerin kılavuz bilezikleri, arka yaylar ve somunlar, dişli yay, öne katlı yol kilidi, soldaki ray kutusu.
#   - Geri tepen kısım (recoil): bütün silah kızakta 51–64 mm kayar (SS18): ağız freni, namlu, gaz bloğu, boyunduruk ve iki silindir,
#     gövde, şarjör, kurma kolu.
#   - Nişangâh paralelkenarı: lp0 kutu (sütunun tepesinde, namluya paralel), lp1 alt çubuk, lb0 eğik kol (açısı değişmeden öteler: bağlantının
#     A ucu 100 m ötede; 'la' yalnız sol levhanın içinde gizli 3 mm'lik bir işaret, aa75j'deki yol).
import random
import sys
import os
from toplar_kit import *

BOYA = 0x83724E        # Japon Kara Kuvvetleri topçu haki-kahvesi (tsuchi kusa iro; S/hava/cikti/aa75j/ref_ek/kaynak_ek.txt); aa75j ile aynı
PRIMER = 0x5A3A2C
WEAR = 0.9
DUST = 0x8E8061        # kuru toprak tozu (boyadan az açık: altındaki çamur ve aşınma geçişleri okunsun)
MUD = 0x5E4B36
RUST = 0x6E3E22
PITCH = (0.0, 1.0, -0.30)
BY = 0.015             # namlu ekseni muylunun üstünde (ref 04, SS18 şekil 112)
TIP = (0.0, BY, 1.80)
ELEV = (-5.0, 85.0)    # ja.wiki; SS18 −10…+85,7 (−10'da da denendi)
RECOIL = (0.0575, 0.0575)   # SS18: 2–2,5 in, ayarlı; yükselişle değiştiği yazmıyor
BEVEL = 0.0045
SOOT = 0.12            # koşucunun isi yalnız ağızda; namlu boyunca sönen is ve kül paint kancasında
LOD_TRIS = (17000, 3400)
TY, TZ = PITCH[1], PITCH[2]
D = 0x2F3235           # mavilenmiş koyu çelik (silah)
DB = 0x282B2F          # namlu, gaz tertibatı
SM = 0x43464A          # işlenmiş koyu çelik (diş, mil)
MAGC = 0x33373B        # şarjör (mavilenmiş sac)
HOLE = 0x070809        # delik
SGT = 0x26282A         # nişangâh kutusu (siyah boya)
WHC = 0x7C6B48         # tekerlek (aynı boya, hafif koyu: ahşapta emilmiş)
HAND = 0x7F6F4C        # elle tutulan boyalı yerler (paint kancası yıpratır)
WOODG = 0x4A3524       # ateşleme kolunun ahşap kabzası
CRATE = 0x8C7A55       # sandık ahşabı
CARD = 0xA08D66        # mukavva fişek kovası
TYRE = 0x5A4A3A        # tekerleğin demir çemberi
TARP = 0x7A7252        # branda
POLE = 0x7A6442        # çeki kollarının ahşabı
SPR = 0x80704B         # dingil yayının sarımları (aynı boya; paint kancası pulları ve gresi işler)
GLYPH = 0x9DA1A3       # kazınmış yazı (dibi açık çelik)
R_PIN = (0.020, 0.330)      # nişangâh kolunun kızaktaki pimi (muyluya göre y, z)
OFF = (0.185, -0.235)       # paralelkenar kenarı: muyludan kutunun eksenine (y, z)
MID = 0.60                  # alt çubuğun kol üstündeki yeri
FAR = 100.0
LEG = 120.0                 # kuyrukların ön ayaktan açısı
rnd = random.Random(98)


# ================================================================ yardımcılar
class Drop:
    """Verilen (yerel) yönlere bakan düz yüzleri silerek ekler: başka parçanın içinde ya da yerde kalan gizli yüzler (aa76)."""

    def __init__(self, g, *dirs, tol=0.95):
        self._g, self._dirs, self._tol = g, [Vector(d).normalized() for d in dirs], tol

    def __getattr__(self, name):
        return getattr(self._g, name)

    def put(self, bm, *a, **k):
        bm.normal_update()
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if any(f.normal.dot(d) > self._tol for d in self._dirs)], context='FACES')
        self._g.put(bm, *a, **k)


class Keep(Drop):
    """Drop'un tersi: yalnız verilen yönlere bakan düz yüzleri ekler (uzak görünüşte kalan tek yüz)."""

    def put(self, bm, *a, **k):
        bm.normal_update()
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if not any(f.normal.dot(d) > self._tol for d in self._dirs)], context='FACES')
        self._g.put(bm, *a, **k)


class Flip(Drop):
    """Yüzleri ters çevirerek ekler: açık döndürmede kitin yön tahmini içe düşünce (oturağın altındaki çanak)."""

    def __init__(self, g):
        super().__init__(g)

    def put(self, bm, *a, **k):
        bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
        self._g.put(bm, *a, **k)


def nut(g, c, normal, s, h=None, col=None, cls=PAINT, washer=False, lvl=2):
    """Boyalı somun/cıvata başı (yapıyla birlikte boyanmış): pahlı altı köşe, altı açık."""
    h = h or s * 0.55
    R = s / math.sqrt(3)
    with g.at(Tr(*c) @ frame(normal)):
        b = 0.0
        if washer:
            b = h * 0.24
            lathe(g, (0, 0, 0), 'z', [(s * 0.80, 0.0), (s * 0.80, b), (R * 0.7, b)], col, cls, n=12, lvl=lvl)
        lathe(g, (0, 0, 0), 'z', [(R, b), (R, b + h * 0.84), (R * 0.86, b + h), (0.0, b + h)], col, cls, n=6, lvl=lvl)


def rivet(g, c, normal, r, col=None, cls=PAINT, lvl=2):
    """Yuvarlak başlı perçin (alçak kubbe)."""
    lathe(g, (0, 0, 0), 'z', [(r, 0.0), (r * 0.80, r * 0.42), (0.0, r * 0.62)], col, cls, n=8, M=Tr(*c) @ frame(normal), lvl=lvl)


def coil(g, p0, p1, prof, turns, col=STEEL_C, cls=STEEL, per=14, lvl=None):
    """Helezon yay p0→p1: [(yarıçap, eksen boyunca kayma)] açık kesiti helis boyunca süpürür (yalnız dıştan görünen yüzler; uçlar yuvada)."""
    M, L = look(p0, p1)
    k = int(round(turns * per))
    bm = bmesh.new()
    rows = []
    for i in range(k + 1):
        a = 2 * math.pi * turns * i / k
        rows.append([bm.verts.new((q * math.cos(a), q * math.sin(a), L * i / k + d)) for (q, d) in prof])
    for A, B in zip(rows, rows[1:]):
        for j in range(len(prof) - 1):
            bm.faces.new((A[j], A[j + 1], B[j + 1], B[j]))
    bm.normal_update()
    out = sum(f.normal.dot(Vector((f.calc_center_median().x, f.calc_center_median().y, 0.0))) * f.calc_area() for f in bm.faces)
    if out < 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
    bmesh.ops.transform(bm, matrix=M, verts=bm.verts)
    g.put(bm, col, cls, None, lvl=lvl)


def wire_(R, w, n=5):
    """Yuvarlak telin dış yarısı (coil kesiti): 36 derecelik yüzler yumuşak gölgelenir."""
    return [(R + w * math.cos(math.radians(-90 + 180 * j / n)), w * math.sin(math.radians(-90 + 180 * j / n))) for j in range(n + 1)]


def nring(g, c, axis, R, n, s, a0=0.0, lvl=2, col=None, cls=PAINT, washer=False):
    M = Tr(*c) @ frame(axis)
    for k in range(n):
        a = a0 + 2 * math.pi * k / n
        nut(g, tuple(M @ Vector((R * math.cos(a), R * math.sin(a), 0))), tuple(M.to_3x3() @ Vector((0, 0, 1))), s, col=col, cls=cls, washer=washer, lvl=lvl)


def screw(g, c, normal, r, h=0.003, col=None, cls=PAINT, lvl=2):
    """Yarıklı yuvarlak başlı vida."""
    with g.at(Tr(*c) @ frame(normal)):
        lathe(g, (0, 0, 0), 'z', [(r, 0.0), (r, h * 0.7), (r * 0.86, h), (0.0, h)], col, cls, n=8, lvl=lvl)
        bm = bmesh.new()
        a, b = r * 0.80, r * 0.13
        bm.faces.new([bm.verts.new((x, y, h + 0.0003)) for (x, y) in ((-a, -b), (a, -b), (a, b), (-a, b))])
        g.put(bm, HOLE, STEEL, None, lvl=lvl)


def smooth(P, k):
    """Catmull-Rom: noktalar arasına k'şer ara adım."""
    P = [Vector(p) for p in P]
    out = []
    for i in range(len(P) - 1):
        p0, p1, p2, p3 = P[max(i - 1, 0)], P[i], P[i + 1], P[min(i + 2, len(P) - 1)]
        for j in range(k):
            t = j / k
            out.append(0.5 * ((2 * p1) + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3))
    return out + [P[-1]]


def hole(g, c, normal, r, lvl=1, n=10):
    """Delik görüntüsü: yüzeyin hemen üstünde koyu disk (tek yüz)."""
    bm = bmesh.new()
    vs = [bm.verts.new((r * math.cos(2 * math.pi * k / n), r * math.sin(2 * math.pi * k / n), 0.0004)) for k in range(n)]
    bm.faces.new(vs)
    with g.at(Tr(*c) @ frame(normal)):
        g.put(bm, HOLE, STEEL, None, lvl=lvl)


def disc(g, c, normal, r, col, cls, lvl=2, n=8):
    """Tek yüzlü yuvarlak pul (kapsül)."""
    bm = bmesh.new()
    bm.faces.new([bm.verts.new((r * math.cos(2 * math.pi * k / n), r * math.sin(2 * math.pi * k / n), 0.0)) for k in range(n)])
    with g.at(Tr(*c) @ frame(normal)):
        g.put(bm, col, cls, None, lvl=lvl)


def chull(pts):
    pts = sorted(set((round(p[0], 6), round(p[1], 6)) for p in pts))
    if len(pts) < 3:
        return pts

    def half(ps):
        out = []
        for p in ps:
            while len(out) >= 2 and (out[-1][0] - out[-2][0]) * (p[1] - out[-2][1]) - (out[-1][1] - out[-2][1]) * (p[0] - out[-2][0]) <= 0:
                out.pop()
            out.append(p)
        return out
    lo, hi = half(pts), half(pts[::-1])
    return lo[:-1] + hi[:-1]


def hulln(circles, n=20):
    """Dairelerin [(cx, cy, r)] dış bükey sarımı."""
    pts = []
    for (cx, cy, r) in circles:
        pts += circle(cx, cy, r, n)
    return chull(pts)


def fillet_poly(poly, r, n=3):
    """Çokgenin köşelerini yuvarlar; r sayı ya da köşe başına liste."""
    out = []
    m = len(poly)
    for i in range(m):
        ri = r[i] if isinstance(r, (list, tuple)) else r
        p1 = Vector(poly[i])
        if ri <= 0:
            out.append((p1.x, p1.y))
            continue
        a, b = Vector(poly[i - 1]) - p1, Vector(poly[(i + 1) % m]) - p1
        d = min(ri, a.length * 0.45, b.length * 0.45)
        A, B = p1 + a.normalized() * d, p1 + b.normalized() * d
        for k in range(n + 1):
            t = k / n
            q = A * ((1 - t) ** 2) + p1 * (2 * (1 - t) * t) + B * (t * t)
            out.append((q.x, q.y))
    return out


def arc(R, a0, a1, n, cz=0.0, cy=0.0):
    """(z, y) yay noktaları: φ 0 arka, 90 üst, 180 ön, 270 alt."""
    return [(cz - R * math.cos(math.radians(a0 + (a1 - a0) * k / n)), cy + R * math.sin(math.radians(a0 + (a1 - a0) * k / n))) for k in range(n + 1)]


def edge(g, pts, xa, xb, t, lvl=1, col=None, cls=PAINT):
    """Levha kenarında başlık (flanş): (z, y) çizgisi boyunca, x'te xa..xb, kalınlığı t; her düz kenar ayrı parça."""
    xm, hw = (xa + xb) / 2, abs(xb - xa) / 2
    P = [Vector((xm, y, z)) for (z, y) in pts]
    prof = [(-t / 2, -hw), (t / 2, -hw), (t / 2, hw), (-t / 2, hw)]
    run = [P[0]]
    for i in range(1, len(P)):
        run.append(P[i])
        if i == len(P) - 1 or math.degrees((P[i] - P[i - 1]).angle(P[i + 1] - P[i])) > 25.0:
            sweep(g, run, prof, col, cls, caps=True, lvl=lvl, up=(1, 0, 0))
            run = [P[i]]


def bar(g, p0, p1, w, t, col=None, cls=PAINT, up=(0, 1, 0), bev=0.0, lvl=None):
    """p0→p1 yassı çubuk: w eni (yana), t kalınlığı (up yönünde)."""
    M, L = look(p0, p1)
    d = (Vector(p1) - Vector(p0)).normalized()
    with g.at(basis((Vector(p0) + Vector(p1)) / 2, d, up)):
        box(g, (0, 0, 0), (w, t, L), col, cls, bev=bev, lvl=lvl)


def knob(g, c, axis, r, h, col=BLACK_C, cls=BLACK, lvl=None):
    """Tırtıllı düğme: c tabanın ortası, axis dışa."""
    with g.at(Tr(*c) @ frame(axis)):
        cyl(g, (0, 0, h * 0.5), r, h, 'z', col, cls, n=14, pat=P_KNURL, lvl=lvl, bev=r * 0.12)
        cyl(g, (0, 0, h + 0.0015), r * 0.55, 0.003, 'z', col, cls, n=10, lvl=2)


def open_box(g, x0, x1, y0, y1, z0, z1, t, col=None, cls=PAINT, pat=None, lvl=None):
    """Üstü açık ince duvarlı kutu: dış kabuk + kenar bir ada, iç astar ayrı ada (aa76)."""
    X0, X1, Z0, Z1, yb = x0 + t, x1 - t, z0 + t, z1 - t, y0 + t

    def shell_(quads):
        bm = bmesh.new()
        for ps, out in quads:
            f = bm.faces.new([bm.verts.new(p) for p in ps])
            f.normal_update()
            if f.normal.dot(Vector(out)) < 0:
                f.normal_flip()
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
        g.put(bm, col, cls, pat, lvl=lvl)

    def sides(a0, a1, b0, b1, ya, yb_, s, bottom=True):
        q = [([(a0, ya, b0), (a1, ya, b0), (a1, ya, b1), (a0, ya, b1)], (0, -s, 0))] if bottom else []
        return q + [([(a0, ya, b0), (a0, yb_, b0), (a0, yb_, b1), (a0, ya, b1)], (-s, 0, 0)),
                    ([(a1, ya, b0), (a1, yb_, b0), (a1, yb_, b1), (a1, ya, b1)], (s, 0, 0)),
                    ([(a0, ya, b0), (a1, ya, b0), (a1, yb_, b0), (a0, yb_, b0)], (0, 0, -s)),
                    ([(a0, ya, b1), (a1, ya, b1), (a1, yb_, b1), (a0, yb_, b1)], (0, 0, s))]

    rim = [([(p[0], y1, p[1]) for p in ps], (0, 1, 0)) for ps in (
        ((x0, z0), (x1, z0), (X1, Z0), (X0, Z0)), ((x1, z0), (x1, z1), (X1, Z1), (X1, Z0)),
        ((x1, z1), (x0, z1), (X0, Z1), (X1, Z1)), ((x0, z1), (x0, z0), (X0, Z0), (X0, Z1)))]
    shell_(sides(x0, x1, z0, z1, y0, y1, 1, bottom=False) + rim)
    shell_(sides(X0, X1, Z0, Z1, yb, y1, -1))


def rim_under(g, o, i, y, col=None, cls=PAINT, lvl=None):
    """Taşan kapağın altındaki ince çerçeve: yarı boylar o (x, z) dış, i iç; aşağı bakar."""
    bm = bmesh.new()
    q = lambda h: [bm.verts.new((sx_ * h[0], y, sz_ * h[1])) for (sx_, sz_) in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    A, B = q(o), q(i)
    for k in range(4):
        f = bm.faces.new((A[k], A[(k + 1) % 4], B[(k + 1) % 4], B[k]))
        f.normal_update()
        if f.normal.y > 0:
            f.normal_flip()
    g.put(bm, col, cls, None, lvl=lvl)


def lathe_arcs(g, c, axis, prof, col=None, cls=PAINT, n=40, k=4, closed=False, pat=None, lvl=None, wc=None, M=None):
    """Döner yüzey k ayrı yay parçası (UV'de içi boş halka adaları olmasın; aa57)."""
    if closed:
        prof = list(prof) + [prof[0]]
    for i in range(k):
        lathe(g, c, axis, prof, col, cls, n=max(1, n // k), pat=pat, lvl=lvl, wc=wc, M=M, a0=2 * math.pi * i / k, a1=2 * math.pi * (i + 1) / k)


def eyebar(g, A, B, x0, x1, ra, rb, w, bev=0.002, lvl=None, col=None, cls=PAINT):
    """İki gözlü düz kol (zy düzleminde, A ve B (y, z)): gözler ve daralan gövde tek levha."""
    a, b = Vector((A[1], A[0])), Vector((B[1], B[0]))
    d = (b - a).normalized()
    n = Vector((-d.y, d.x))
    # gövde: iki daire ve arada dar bel, üç ayrı dış bükey parçanın birleşimi yerine tek çokgen
    P = []
    ha = math.asin(min(0.95, w / 2 / ra))
    hb = math.asin(min(0.95, w / 2 / rb))
    for k in range(15):
        t = ha + (2 * math.pi - 2 * ha) * k / 14
        q = a + d * (ra * math.cos(t)) + n * (ra * math.sin(t))
        P.append((q.x, q.y))
    for k in range(15):
        t = math.pi + hb + (2 * math.pi - 2 * hb) * k / 14
        q = b + d * (rb * math.cos(t)) + n * (rb * math.sin(t))
        P.append((q.x, q.y))
    plate(g, P, [], x0, x1, 'zy', col, cls, bev=bev, lvl=lvl)


# ================================================================ kurulum
def build(g):
    base(g)
    with g.part('yaw'):
        yaw(g)
    with g.part('pitch'):
        pitch(g)
    with g.part('recoil'):
        with g.at(Tr(0, BY, 0)):
            weapon(g)
    linkage(g)


# ================================================================ taban
def base(g):
    with g.part('base'):
        housing(g)
        leg_front(g)
        for s in (1, -1):
            leg_trail(g, s)
        axle(g)
        ground(g)


def housing(g):
    # Basamaklı bilezikler ve konik gövde (ref 04, Pekin): üstte dönen tablanın bileziği, altta taban tablası
    lathe(g, (0, 0, 0), 'y', [(0.130, 0.649), (0.186, 0.649), (0.191, 0.644), (0.191, 0.626), (0.183, 0.621), (0.183, 0.609), (0.192, 0.604),
                              (0.192, 0.584), (0.186, 0.577), (0.170, 0.572), (0.166, 0.556), (0.158, 0.50), (0.142, 0.40), (0.124, 0.30),
                              (0.116, 0.245), (0.124, 0.236), (0.124, 0.206), (0.132, 0.199)], n=40)
    lathe(g, (0, 0, 0), 'y', [(0.120, 0.198), (0.188, 0.190), (0.203, 0.180), (0.207, 0.164), (0.207, 0.100), (0.198, 0.084), (0.160, 0.076),
                              (0.06, 0.074)], n=40)
    with g.lvl(1):
        lathe(g, (0, 0, 0), 'y', [(0.060, 0.074), (0.060, 0.040), (0.045, 0.034), (0.0, 0.034)], n=20)
        # Gövdenin dikey kaburgaları (destek kulaklarının arasında)
        for a in (30, 90, 150, 210, 270, 330):
            with g.at(Ry(math.radians(a))):
                hexa(Drop(g, (0, 0, -1)), [(-0.006, 0.245, 0.110), (0.006, 0.245, 0.110), (0.006, 0.245, 0.134), (-0.006, 0.245, 0.134),
                                           (-0.006, 0.560, 0.155), (0.006, 0.560, 0.155), (0.006, 0.560, 0.180), (-0.006, 0.560, 0.180)], bev=0.002)
    for a in range(0, 360, 30):
        r = math.radians(a + 15)
        nut(g, (0.172 * math.sin(r), 0.1915, 0.172 * math.cos(r)), (0, 1, 0), 0.016)
    for a in range(0, 360, 45):
        r = math.radians(a + 10)
        screw(g, (0.1915 * math.sin(r), 0.594, 0.1915 * math.cos(r)), (math.sin(r), 0, math.cos(r)), 0.006)
    # Künye levhası (ref 01: gövdede açık renkli levha) ve gres nipelleri
    a = math.radians(180)
    with g.lvl(1):
        tag(Drop(g, (0, 0, -1)), (0, 0.46, -0.1535), (0, 0.17, -1), (0, 1, 0), 0.046, 0.075, col=0xB9B29A, rivets=False, lvl=1)
    for a in (75, 195, 285):
        r = math.radians(a)
        grease(g, (0.166 * math.sin(r), 0.556, 0.166 * math.cos(r)), (math.sin(r), 0.1, math.cos(r)), s=0.009)
        g.oil.append(((0.17 * math.sin(r), 0.55, 0.17 * math.cos(r)), 0.05))


def brace(g, r0, y0, r1, y1):
    """Boru destek (Pekin, ref 01): gövdedeki kulaktan bacağın üstüne; üst boru, dişli bilezik, ince alt boru, küre ayak, T pim."""
    A, B = Vector((0, y0, r0)), Vector((0, y1, r1))
    u = (B - A).normalized()
    L = (B - A).length
    # Kulak: gövdeden dışa iki yanak
    for s in (-1, 1):
        prism(g, hulln([(r0, y0, 0.021), (0.150, y0 + 0.020, 0.014), (0.146, y0 - 0.045, 0.014)], 14), s * 0.026 - 0.005, s * 0.026 + 0.005, 'zy', bev=0.002)
    cyl(g, tuple(A), 0.0095, 0.078, 'x', SM, STEEL, n=12, bev=0.0015, lvl=1)
    nut(g, (0.039, A.y, A.z), (1, 0, 0), 0.018, col=SM, cls=STEEL, lvl=1)
    cyl(g, tuple(A), 0.020, 0.040, 'x', n=18, bev=0.002)
    lathe_seg(g, A + u * 0.012, A + u * (L * 0.66), [(0.017, 0.0), (0.0205, 0.10), (0.0205, 0.93), (0.0225, 0.94), (0.0225, 1.0), (0.015, 1.0)], n=18)
    # Dişli ayar bileziği ve kilit somunu
    cylp(g, A + u * (L * 0.655), A + u * (L * 0.76), 0.0172, BRIGHT_C, BRIGHT, n=16, pat=P_THREAD, lvl=1)
    cylp(g, A + u * (L * 0.725), A + u * (L * 0.755), 0.0235, n=6, bev=0.002, lvl=1)
    cylp(g, A + u * (L * 0.63), B - u * 0.012, 0.0145, n=16)
    sphere(g, tuple(B), 0.021, n=12, m=6)
    cyl(g, (0, B.y - 0.017, B.z), 0.030, 0.020, 'y', n=18, bev=0.004)
    with g.lvl(1):
        M = A + u * (L * 0.36)
        cyl(g, tuple(M), 0.0055, 0.17, 'x', BRIGHT_C, BRIGHT, n=10)
        for s in (-1, 1):
            sphere(g, (s * 0.087, M.y, M.z), 0.0105, SM, STEEL, n=8, m=5)
        lathe_seg(g, M - u * 0.014, M + u * 0.014, [(0.0195, 0.0), (0.0245, 0.05), (0.0245, 0.95), (0.0195, 1.0)], n=18)
    g.oil.append((tuple(g.world(A)), 0.035))
    g.oil.append((tuple(g.world(A + u * (L * 0.7))), 0.045))


def beam_top(r):
    """Bacağın üst yüzü (gövdeden r uzaklıkta)."""
    return 0.268 - 0.012 * (r - 0.19) / 0.33 if r < 0.52 else 0.246 - 0.098 * (r - 0.52) / 0.74


def beam(g, r1, w1):
    """Bacak kirişi (kutu kesit): kökte derin kısım, sonra daralan ince kısım; ek yerinde basamak ve perçinli bilezik."""
    # Kök menteşesi: taban tablasından iki yanak, yatay pim
    for s in (-1, 1):
        prism(g, hulln([(0.232, 0.214, 0.034), (0.186, 0.155, 0.022), (0.186, 0.232, 0.010)], 14), s * 0.052 - 0.006, s * 0.052 + 0.006, 'zy', bev=0.002)
    cyl(g, (0, 0.214, 0.232), 0.0145, 0.112, 'x', SM, STEEL, n=14, caps=False)
    for s in (-1, 1):
        nut(g, (s * 0.058, 0.214, 0.232), (s, 0, 0), 0.030, h=0.014, lvl=1)
    hexa(g, [(-0.042, 0.150, 0.215), (0.042, 0.150, 0.215), (0.042, 0.268, 0.215), (-0.042, 0.268, 0.215),
             (-0.036, 0.158, 0.52), (0.036, 0.158, 0.52), (0.036, 0.256, 0.52), (-0.036, 0.256, 0.52)], bev=0.006)
    hexa(Drop(g, (0, 0, -1), (0, 0, 1)), [(-0.031, 0.166, 0.50), (0.031, 0.166, 0.50), (0.031, 0.2486, 0.50), (-0.031, 0.2486, 0.50),
                                          (-w1, 0.086, r1), (w1, 0.086, r1), (w1, beam_top(r1), r1), (-w1, beam_top(r1), r1)], bev=0.005)
    with g.lvl(1):
        # Ek yerinde sac bilezik ve alttaki bağlama kulakları (Pekin b6: kirişin altında iki çıkıntı)
        for s in (-1, 1):
            box(Drop(g, (-s, 0, 0)), (s * 0.0385, 0.207, 0.490), (0.006, 0.090, 0.050), bev=0.0015)
        box(Drop(g, (0, -1, 0)), (0, 0.2585, 0.490), (0.070, 0.006, 0.050), bev=0.0015)
        for z in (0.40, 0.46):
            box(Drop(g, (0, 1, 0)), (0, 0.150, z), (0.030, 0.018, 0.022), bev=0.003)
    for s in (-1, 1):
        for y in (0.178, 0.236):
            for z in (0.475, 0.505):
                rivet(g, (s * 0.0415, y, z), (s, 0, 0), 0.0055)
        for z in (0.27, 0.31):
            nut(g, (s * 0.0405, 0.19, z), (s, 0, 0), 0.015)


def leg_front(g):
    """Ön ayak (Pekin b6): bilezikli uç, üstte kaldırma gözü, iki kıvrık tutamak, yuvarlak düz pabuç."""
    beam(g, 1.20, 0.024)
    brace(g, 0.232, 0.520, 0.425, 0.2855)
    # Kaldırma gözü
    plate(g, fillet_poly([(0.700, 0.200), (0.700, 0.262), (0.717, 0.286), (0.743, 0.286), (0.760, 0.262), (0.760, 0.200)], 0.012), [circle(0.730, 0.258, 0.013, 14)],
          -0.0075, 0.0075, 'zy', bev=0.002, lvl=1)
    # Uç bileziği ve pabuca inen döküm
    hexa(Drop(g, (0, 0, 1)), [(-0.030, 0.091, 1.10), (0.030, 0.091, 1.10), (0.030, beam_top(1.10) + 0.006, 1.10), (-0.030, beam_top(1.10) + 0.006, 1.10),
                              (-0.029, 0.066, 1.245), (0.029, 0.066, 1.245), (0.029, 0.146, 1.245), (-0.029, 0.146, 1.245)], bev=0.005)
    hexa(Drop(g, (0, 0, -1), (0, -1, 0)), [(-0.029, 0.066, 1.243), (0.029, 0.066, 1.243), (0.029, 0.146, 1.243), (-0.029, 0.146, 1.243),
                                           (-0.024, 0.014, 1.325), (0.024, 0.014, 1.325), (0.024, 0.040, 1.325), (-0.024, 0.040, 1.325)], bev=0.004)
    prism(Drop(g, (0, 1, 0)), [(-0.034, 1.235), (0.034, 1.235), (0.030, 1.300), (-0.030, 1.300)], 0.012, 0.075, 'xz', bev=0.004)
    # Yuvarlak pabuç (kenarı kıvrık), ortada kaburga
    lathe(g, (0, 0, 1.335), 'y', [(0.0, 0.0165), (0.070, 0.0150), (0.079, 0.0125), (0.082, 0.007), (0.080, 0.001)], n=28)
    hexa(Drop(g, (0, -1, 0)), [(-0.006, 0.014, 1.320), (0.006, 0.014, 1.320), (0.006, 0.038, 1.320), (-0.006, 0.038, 1.320),
                               (-0.004, 0.014, 1.408), (0.004, 0.014, 1.408), (0.004, 0.0195, 1.408), (-0.004, 0.0195, 1.408)], lvl=1)
    for s in (-1, 1):
        tube(g, smooth([(s * 0.024, 0.128, 1.165), (s * 0.038, 0.176, 1.172), (s * 0.044, 0.198, 1.190), (s * 0.052, 0.199, 1.275), (s * 0.054, 0.186, 1.305),
                 (s * 0.052, 0.120, 1.330), (s * 0.048, 0.016, 1.342)], 2), 0.0085, HAND, PAINT, n=10, lvl=1)
        box(Drop(g, (0, -1, 0)), (s * 0.048, 0.019, 1.345), (0.030, 0.008, 0.040), bev=0.002, lvl=1)
        nut(g, (s * 0.048, 0.023, 1.362), (0, 1, 0), 0.010)
        for y in (0.110, 0.140):
            rivet(g, (s * 0.0305, y, 1.135), (s, 0, 0), 0.005)


def leg_trail(g, s):
    """Kuyruk (Pekin b7, ref 01): bilezik, dik çeki kolu yuvası, içte tesviye krikosu, yuvarlak uçlu yatay bel pabucu, çeki gözü levhası,
    krikonun başından gözün ucuna inen eğri kol. s +1 sol, −1 sağ."""
    with g.at(Ry(math.radians(s * LEG))):
        beam(g, 1.12, 0.0265)
        brace(g, 0.232, 0.520, 0.425, 0.2855)
        # iç yan: iki kuyruğun arası (yerel x'te −s'nin tersi: sol kuyrukta iç taraf +x döndürülünce arkaya bakar)
        q = s
        hexa(Drop(g, (0, 0, 1)), [(-0.031, 0.098, 1.04), (0.031, 0.098, 1.04), (0.031, beam_top(1.04) + 0.006, 1.04), (-0.031, beam_top(1.04) + 0.006, 1.04),
                                  (-0.029, 0.066, 1.335), (0.029, 0.066, 1.335), (0.029, 0.134, 1.335), (-0.029, 0.134, 1.335)], bev=0.005)
        # Çeki kolu yuvası (dik, üstü açık boru)
        lathe(g, (0, 0, 1.352), 'y', [(0.034, 0.050), (0.034, 0.140), (0.036, 0.143), (0.036, 0.154), (0.034, 0.156), (0.0245, 0.156), (0.0235, 0.150),
                                      (0.0235, 0.062), (0.0, 0.062)], n=18)
        # Yuvarlak uçlu pabuç
        arcp = [(0.076 * math.cos(math.radians(a)), 1.430 + 0.076 * math.sin(math.radians(a))) for a in range(0, 181, 15)]
        prism(Drop(g, (0, -1, 0)), arcp + [(-0.076, 1.290), (-0.040, 1.235), (0.040, 1.235), (0.076, 1.290)], 0.001, 0.016, 'xz', bev=0.003)
        prism(Drop(g, (0, -1, 0)), [(-0.030, 1.24), (0.030, 1.24), (0.024, 1.40), (-0.024, 1.40)], 0.014, 0.0785, 'xz', bev=0.004)
        # Çeki gözü levhası: yuvadan dışa
        plate(g, hulln([(0.0, 1.372, 0.026), (0.0, 1.520, 0.018)], 18), [circle(0.0, 1.520, 0.009, 12)], 0.094, 0.112, 'xz', bev=0.003, lvl=1)
        cyl(g, (0, 0.103, 1.520), 0.0085, 0.050, 'y', SM, STEEL, n=10, bev=0.001, lvl=1)
        sphere(g, (0, 0.130, 1.520), 0.0125, SM, STEEL, n=10, m=6, lvl=1)
        # Tesviye krikosu: kuyruğun iç yanında döküm kovan, vida, topuz, yuvarlak ayak
        jx, jz = q * 0.082, 1.405
        hexa(g, [(q * 0.024, 0.078, 1.370), (q * 0.060, 0.078, 1.380), (q * 0.060, 0.124, 1.380), (q * 0.024, 0.124, 1.370),
                 (q * 0.024, 0.078, 1.425), (q * 0.060, 0.078, 1.430), (q * 0.060, 0.124, 1.430), (q * 0.024, 0.124, 1.425)], bev=0.002)
        lathe(g, (jx, 0, jz), 'y', [(0.016, 0.040), (0.036, 0.042), (0.040, 0.050), (0.040, 0.150), (0.044, 0.153), (0.044, 0.170), (0.040, 0.174),
                                    (0.020, 0.178), (0.018, 0.188), (0.0, 0.188)], n=18)
        with g.lvl(1):
            for k in range(4):
                a = math.pi / 4 + k * math.pi / 2
                with g.at(Tr(jx, 0, jz) @ Ry(a)):
                    box(Drop(g, (0, 0, -1)), (0, 0.108, 0.043), (0.014, 0.070, 0.012), bev=0.003)
        cyl(g, (jx, 0.030, jz), 0.0125, 0.050, 'y', BRIGHT_C, BRIGHT, n=14, pat=P_THREAD, lvl=1)
        cyl(g, (jx, 0.205, jz), 0.0095, 0.036, 'y', BRIGHT_C, BRIGHT, n=12, pat=P_THREAD, lvl=1)
        lathe(g, (jx, 0, jz), 'y', [(0.0, 0.221), (0.013, 0.221), (0.017, 0.225), (0.017, 0.232), (0.013, 0.236), (0.0, 0.237)], SM, STEEL, n=14, lvl=1)
        lathe(g, (jx, 0, jz), 'y', [(0.054, 0.0005), (0.056, 0.006), (0.048, 0.013), (0.022, 0.019), (0.018, 0.026), (0.010, 0.027)], n=20)
        # Eğri kol (Pekin b7): krikonun başından dışa ve aşağı kıvrılır, çeki gözünün ucunda biter; ucunda topuz
        tube(g, smooth([(jx, 0.180, jz + 0.010), (jx - q * 0.004, 0.189, jz + 0.040), (jx - q * 0.016, 0.176, jz + 0.085), (jx - q * 0.034, 0.142, jz + 0.128),
                        (jx - q * 0.050, 0.112, jz + 0.158), (jx - q * 0.064, 0.104, jz + 0.150)], 2), 0.0105, HAND, PAINT, n=8, lvl=1)
        lathe(g, (jx - q * 0.050, 0, jz + 0.158), 'y', [(0.0, 0.147), (0.0100, 0.145), (0.0130, 0.140), (0.0130, 0.134), (0.0080, 0.130), (0.0080, 0.112)], SM, STEEL, n=12, lvl=1)
        with g.lvl(1):
            # Kiriş üstünde küçük mandal pimi ve yan kanca
            cyl(g, (0, beam_top(0.98) + 0.002, 0.98), 0.012, 0.006, 'y', n=12)
            cyl(g, (0, beam_top(0.98) + 0.016, 0.98), 0.0045, 0.030, 'y', BRIGHT_C, BRIGHT, n=8)
            tube(g, [(-q * 0.031, 0.20, 0.62), (-q * 0.052, 0.198, 0.625), (-q * 0.056, 0.206, 0.645), (-q * 0.052, 0.216, 0.660)], 0.0055, None, PAINT, n=8)
        for y in (0.115, 0.150):
            for z in (1.06, 1.30):
                for t in (-1, 1):
                    rivet(g, (t * 0.0315 if z < 1.2 else t * 0.0298, y - (0.02 if z > 1.2 else 0), z), (t, 0, 0), 0.005)
        g.oil.append((tuple(g.world((jx, 0.19, jz))), 0.05))
        if s > 0:
            # Sol kuyruğun üstünde bağlı manivela (ref 05 üst görünüş): iki kelepçe
            ytop = lambda r: beam_top(r) + 0.012
            cylp(g, (0, ytop(0.60) + 0.004, 0.60), (0, ytop(0.94) + 0.004, 0.94), 0.0105, SM, STEEL, n=12, lvl=1)
            for r in (0.65, 0.88):
                box(Drop(g, (0, -1, 0)), (0, beam_top(r) + 0.010, r), (0.036, 0.024, 0.016), bev=0.003, lvl=1)


def axle(g):
    """Yaylı krank dingil (SS18: 'eccentric, crank-shaped axle'): gövdenin önünde enine boru, iki yanda toz halkalı yay kovanları, kollar
    öne yukarı çevrilmiş (ref 01, 09), uçlarda tekerleksiz parlak muylular."""
    ay, az = 0.415, 0.172
    sy, sz = 0.555, 0.262
    for s in (-1, 1):
        # Gövdedeki yatak
        hexa(g, [(s * 0.050, 0.372, 0.110), (s * 0.110, 0.372, 0.096), (s * 0.110, 0.458, 0.096), (s * 0.050, 0.458, 0.110),
                 (s * 0.050, 0.382, 0.200), (s * 0.110, 0.382, 0.200), (s * 0.110, 0.448, 0.200), (s * 0.050, 0.448, 0.200)], bev=0.005)
        for y in (0.3985, 0.4315):
            nut(g, (s * 0.080, y, 0.200), (0, 0, 1), 0.015)
        # Basamaklı yay kovanı: üç halka ve arada yassı sarımlar
        lathe(g, (0, ay, az), 'x', [(0.030, s * 0.110), (0.050, s * 0.112), (0.053, s * 0.118), (0.053, s * 0.146), (0.049, s * 0.150),
                                    (0.0455, s * 0.151), (0.0285, s * 0.1495)], n=26)
        coil(g, (s * 0.146, ay, az), (s * 0.240, ay, az), [(0.0330, -0.0080), (0.0410, -0.0080), (0.0428, -0.0062), (0.0428, 0.0062), (0.0410, 0.0080), (0.0330, 0.0080)],
             4.3, SPR, PAINT, per=16, lvl=1)
        cyl(g, (s * 0.192, ay, az), 0.0326, 0.092, 'x', n=20, caps=False)
        lathe(g, (0, ay, az), 'x', [(0.0285, s * 0.2345), (0.045, s * 0.236), (0.047, s * 0.240), (0.047, s * 0.262), (0.041, s * 0.268), (0.041, s * 0.290),
                                    (0.033, s * 0.296), (0.0300, s * 0.296), (0.0290, s * 0.2915), (0.0225, s * 0.2912)], n=26)
        cyl(g, (s * 0.3145, ay, az), 0.023, 0.053, 'x', n=18, caps=False)
        # Krank kolu
        A, B = Vector((s * 0.352, ay, az)), Vector((s * 0.352, sy, sz))
        plate(g, hulln([(az, ay, 0.034), (sz, sy, 0.027)], 20), [], s * 0.338, s * 0.366, 'zy', bev=0.004)
        nut(g, (s * 0.366, ay, az), (s, 0, 0), 0.030, h=0.012, lvl=1)
        # Muylu ucu: bilezik, konik parlak mil, kilit yuvası
        lathe(g, (0, sy, sz), 'x', [(0.024, s * 0.364), (0.0245, s * 0.374), (0.0200, s * 0.378), (0.0185, s * 0.462), (0.0150, s * 0.465), (0.0150, s * 0.473),
                                    (0.0185, s * 0.476), (0.0185, s * 0.486), (0.0165, s * 0.489), (0.0, s * 0.489)], 0x77736A, STEEL, n=16)
        g.oil.append(((s * 0.42, sy, sz), 0.06))
        g.oil.append(((s * 0.19, ay, az), 0.06))
        with g.lvl(1):
            # Kolu yukarıda tutan mandal
            tube(g, [(s * 0.352, sy + 0.030, sz - 0.006), (s * 0.352, sy + 0.052, sz - 0.010), (s * 0.352, sy + 0.060, sz - 0.030)], 0.0055, SM, STEEL, n=8)
    cyl(g, (0, ay, az), 0.021, 0.12, 'x', n=16)


# ================================================================ yerdekiler
CASE_L = 0.142
CASE_PROF = [(0.0, 0.0), (0.0141, 0.0), (0.0141, 0.0032), (0.0122, 0.0046), (0.0122, 0.0060), (0.0141, 0.0076), (0.0138, 0.112), (0.0109, 0.122),
             (0.0107, 0.142), (0.0094, 0.142), (0.0, 0.130)]


def case20(g, M, lvl=1, n=10):
    """Boş 20×142 kovan (çentikli dip, omuz, boyun): yerel z boyunca, ortası sıfırda."""
    with g.at(M):
        lathe(g, (0, 0, -CASE_L / 2), 'z', CASE_PROF, BRASS_C, BRASS, n=n, lvl=lvl)
        disc(g, (0, 0, -CASE_L / 2 - 0.0002), (0, 0, -1), 0.0042, COPPER_C, COPPER, lvl=2)


def round20(g, M, lvl=1, n=10):
    """Tam mermi (SS18 s.183, TM 9-1985-5): pirinç kovan, siyah gövde, bakır sevk çemberi, yeşil-sarı ve kırmızı kuşak, pirinç tapa.
    Yerel z boyunca, dip z=0'da (boy 0,208)."""
    with g.at(M):
        lathe(g, (0, 0, 0), 'z', CASE_PROF[:-2], BRASS_C, BRASS, n=n, lvl=lvl)
        lathe(g, (0, 0, 0), 'z', [(0.0097, 0.141), (0.0098, 0.1907)], 0x1C1D1F, BLACK, n=n, lvl=lvl)
        lathe(g, (0, 0, 0), 'z', [(0.0092, 0.1906), (0.0052, 0.2070), (0.0, 0.2080)], 0xC39A48, BRASS, n=n, lvl=lvl)
        for (z0, z1, r, c, k) in ((0.1440, 0.1490, 0.01035, COPPER_C, COPPER), (0.1530, 0.1575, 0.01005, 0x3E6A3C, PAINT), (0.1580, 0.1625, 0.01005, 0xC9A23A, PAINT),
                                  (0.1820, 0.1870, 0.01005, 0x9E2B22, PAINT)):
            lathe(g, (0, 0, 0), 'z', [(r, z0), (r, z1)], c, k, n=n, lvl=2 if r < 0.0103 else lvl)


MAG_R = 1.30


def mag(g, seg=9, ribs=True, lvl=None, col=MAGC, L=0.462):
    """20'lik kutu şarjör (ref 05, 03): yerel y yukarı (besleme ucu y=0), z ileri; R 1,30 yayla öne kıvrık; iki yanında beşer pres kaburga.
    Eni (z) 0,222, kalınlığı (x) 0,055."""
    MAGS.append(g.Ms[-1].copy())
    hz, hx = 0.111, 0.0262
    rb = 0.0032
    sec = []

    def side(sg):
        # kenar boyunca z −hz → +hz (sg=+1: +x yüzü), kaburgalarla
        out = []
        zs = [-0.088, -0.044, 0.0, 0.044, 0.088] if ribs else []
        out.append((-hz + 0.006, sg * hx))
        for zc in zs:
            out += [(zc - 0.0085, sg * hx), (zc - 0.0050, sg * (hx + rb)), (zc + 0.0050, sg * (hx + rb)), (zc + 0.0085, sg * hx)]
        out.append((hz - 0.006, sg * hx))
        return out
    a = side(1)
    b = side(-1)[::-1]
    sec = a + [(hz, hx - 0.006), (hz, -hx + 0.006)] + b + [(-hz, -hx + 0.006), (-hz, hx - 0.006)]
    pts = []
    for k in range(seg + 1):
        t = L * k / seg / MAG_R
        pts.append((0.0, MAG_R * math.sin(t), MAG_R * (1 - math.cos(t))))
    # Yay uçlarındaki kesit teğete dik kalsın diye uçlara kısa düz parça
    sweep(g, pts, sec, col, STEEL, caps=True, lvl=lvl, up=(1, 0, 0))
    t = L / MAG_R
    with g.at(Tr(0, MAG_R * math.sin(t), MAG_R * (1 - math.cos(t))) @ Rx(t)):
        box(Drop(g, (0, -1, 0)), (0, 0.004, 0), (0.062, 0.010, 0.230), col, STEEL, bev=0.0025, lvl=lvl)
        rim_under(g, (0.0286, 0.1126), (0.0245, 0.1085), -0.0010, col, STEEL, lvl=lvl)
        with g.lvl(1):
            box(Drop(g, (0, -1, 0)), (0, 0.011, 0.0), (0.022, 0.006, 0.050), col, STEEL, bev=0.0015)
        for z in (-0.095, 0.095):
            rivet(g, (0, 0.009, z), (0, 1, 0), 0.005, col, STEEL)


def mag_lips(g, full=True):
    """Yerdeki şarjörün besleme ağzı: iki dudak ve en üstteki fişek."""
    for s in (-1, 1):
        box(g, (s * 0.021, -0.006, -0.02), (0.008, 0.018, 0.150), MAGC, STEEL, bev=0.002, lvl=1)
    if full:
        round20(g, Tr(0, -0.004, -0.104), lvl=1, n=8)


def ground(g):
    del MOUTHS[:], MAGS[:], WHEELS[:], CRATES[:]
    wheels(g)
    # Fişek sandıkları (SS18: 70 fişek mukavva kovalarda bir ahşap sandıkta): sağ arkada (doldurucunun yanı), biri açık
    crate20(g, (-1.62, 0.0, -1.10), math.radians(24), True)
    crate20(g, (-1.40, 0.0, -1.62), math.radians(-12), False)
    crate20(g, (-1.41, 0.302, -1.615), math.radians(3), False)
    sheet(g)
    sight_case(g, (1.46, 0.0, -1.22), math.radians(-38))
    towbars(g)
    # Boş kovanlar: topun sağında ve altında saçılmış
    pts = [(-0.62, -0.42, 0.3), (-0.70, -0.56, 1.7), (-0.52, -0.62, 2.9), (-0.81, -0.33, 4.4), (-0.93, -0.58, 5.3), (-0.57, -0.80, 0.9), (-0.88, -0.74, 2.2),
           (-0.42, -0.74, 3.6), (-1.02, -0.30, 1.2), (-0.72, -0.15, 5.9), (-0.95, -0.05, 0.1), (-1.12, -0.46, 3.1), (-0.30, -0.88, 4.9),
           (0.34, -0.72, 1.0)]
    for (x, z, a) in pts:
        case20(Drop(g, (0, -1, 0)), Tr(x, 0.0141, z) @ Ry(a) @ Rx(-0.012))
    MOUTHS.extend([(x + 0.071 * math.sin(a), 0.0141, z + 0.071 * math.cos(a)) for (x, z, a) in pts])


MOUTHS = []                   # boş kovan ağızları (paint kancası: is)
MAGS, WHEELS, SHEET, CRATES = [], [], [], []   # şarjörlerin, tekerleklerin, brandanın ve sandıkların mutlak dönüşümleri (paint kancası)


def wheel98(g):
    """Ahşap tekerlek (Pekin b8, ref 05): çap 0,88 m, 10 kol, demir çember, kol diplerinde sac pabuçlar, cıvatalı göbek flanşı. Yerel mil z,
    dış yüz +z."""
    WHEELS.append(g.Ms[-1].copy())
    R = 0.440
    lathe(g, (0, 0, 0), 'z', [(R - 0.0075, -0.0262), (R, -0.0225), (R, 0.0225), (R - 0.0075, 0.0262)], TYRE, STEEL, n=48)
    lathe(g, (0, 0, 0), 'z', [(R - 0.0075, 0.0262), (R - 0.058, 0.0285), (R - 0.062, 0.024), (R - 0.062, -0.024), (R - 0.058, -0.0285), (R - 0.0075, -0.0262)],
          WHC, PAINT, n=48)
    # Göbek: dış ve iç flanş, somunlu baş, içte uzun kovan
    lathe(g, (0, 0, 0), 'z', [(0.0, 0.078), (0.020, 0.078), (0.0235, 0.074), (0.0235, 0.058), (0.034, 0.056), (0.038, 0.050), (0.040, 0.036), (0.079, 0.034), (0.083, 0.030),
                              (0.083, 0.020)], WHC, PAINT, n=18)
    lathe(g, (0, 0, 0), 'z', [(0.083, -0.020), (0.083, -0.030), (0.079, -0.034), (0.046, -0.036), (0.042, -0.074), (0.036, -0.078), (0.022, -0.078), (0.021, -0.040),
                              (0.0, -0.040)], WHC, PAINT, n=18)
    cyl(g, (0, 0, 0), 0.080, 0.042, 'z', WHC, PAINT, n=18, caps=False)
    for k in range(10):
        a = 2 * math.pi * k / 10 + 0.314
        with g.at(Rz(a)):
            # Kol: göbekte geniş ve yassı, ortada oval, çembere doğru biraz kalın
            prof = [(-0.0125, -0.0165), (0.0125, -0.0165), (0.0165, -0.0085), (0.0165, 0.0085), (0.0125, 0.0165), (-0.0125, 0.0165), (-0.0165, 0.0085), (-0.0165, -0.0085)]
            sweep(g, [(0.074, 0, 0), (0.135, 0, 0), (0.230, 0, 0), (0.370, 0, 0)], prof, WHC, PAINT, caps=False, up=(0, 0, 1),
                  scale=[1.42, 1.05, 0.90, 1.0])
            # Sac pabuç ve çemberdeki kelepçe
            box(Drop(g, (1, 0, 0)), (0.374, 0, 0), (0.014, 0.046, 0.044), WHC, PAINT)
            with g.lvl(1):
                for sz in (-1, 1):
                    box(Drop(g, (0, 0, -sz)), (0.405, 0, sz * 0.0285), (0.050, 0.056, 0.0035), WHC, PAINT)
            for sz in (1,):
                for dy in (-0.016, 0.016):
                    rivet(g, (0.404, dy, sz * 0.030), (0, 0, sz), 0.0055, WHC, PAINT)
        b = a + math.pi / 10
        nut(g, (0.066 * math.cos(b), 0.066 * math.sin(b), 0.0345), (0, 0, 1), 0.015, col=WHC, washer=True, lvl=1)
        if k % 2 == 0:
            with g.lvl(2):
                c, s_ = math.cos(b), math.sin(b)
                cylp(g, (c * (R - 0.063), s_ * (R - 0.063), 0), (c * (R - 0.078), s_ * (R - 0.078), 0), 0.007, WHC, PAINT, n=8)
                nut(g, (c * (R - 0.066), s_ * (R - 0.066), 0), (-c, -s_, 0), 0.016, col=WHC)
    with g.lvl(1):
        # Mil kapağının mandal halkası (Pekin: göbekten sarkar, bir somunu çevreler) ve gresörlük
        torus(g, (0.0645 * math.cos(math.radians(288)), 0.0645 * math.sin(math.radians(288)), 0.0389), 'z', 0.0205, 0.0044, SM, STEEL, n=16, m=5)
        cyl(g, (0, 0, 0.080), 0.0135, 0.005, 'z', SM, STEEL, n=14)


def wheels(g):
    # Birinci tekerlek yerde, iç kovanı altta: göbeğe yaslanıp hafif eğik; ikincisi kenarından birincinin üstüne dayalı
    t1 = math.radians(6.4)
    with g.at(Tr(-1.98, 0.080, 0.36) @ Ry(math.radians(35)) @ Rz(t1) @ Rx(-math.pi / 2)):
        wheel98(g)
    # İkinci: birincinin çemberine (y ~0,10–0,13) yaslanır, öbür kenarı yerde
    with g.at(Tr(-1.70, 0.187, -0.34) @ Ry(math.radians(-68)) @ Rz(math.radians(17.5)) @ Rx(-math.pi / 2)):
        wheel98(g)


def crate20(g, c, ry, open_):
    """70 fişeklik ahşap sandık: çatkılı yanlar, kapak kuşakları, ip kulplar; açıkta mukavva kovalar."""
    sx, sy, sz = 0.430, 0.285, 0.330
    with g.at(Tr(*c) @ Ry(ry)):
        CRATES.append(g.Ms[-1].copy())
        if open_:
            open_box(g, -sx / 2, sx / 2, 0.0, sy, -sz / 2, sz / 2, 0.016, CRATE, WOOD, pat=P_PLANK)
            # Kovalar: 9 × 7 sıra; birkaçı alınmış
            for i in range(9):
                for j in range(7):
                    if (i, j) in ((0, 0), (1, 0), (2, 0), (0, 1), (1, 1), (0, 2), (4, 6)):
                        continue
                    x, z = -0.172 + 0.043 * i, -0.129 + 0.043 * j
                    lathe(g, (x, 0, z), 'y', [(0.0195, 0.200), (0.0195, 0.236 + 0.004 * ((i * 7 + j * 3) % 3)), (0.0, 0.2365 + 0.004 * ((i * 7 + j * 3) % 3))],
                          CARD, CANVAS, n=10, lvl=1)
            box(Drop(g, (0, -1, 0)), (0, 0.205, 0), (sx - 0.034, 0.004, sz - 0.034), 0x3A3226, WOOD)
            # Kapak yere konmuş, sandığa dayalı
            with g.at(Tr(0, 0.003, sz / 2 + 0.028) @ Rx(math.radians(-68)) @ Tr(0, 0.0, 0)):
                box(g, (0, 0.012, 0.165), (sx + 0.010, 0.016, sz + 0.006), CRATE, WOOD, bev=0.003, pat=P_PLANK)
                for x in (-0.14, 0.14):
                    box(Drop(g, (0, -1, 0)), (x, 0.026, 0.165), (0.045, 0.012, sz - 0.02), CRATE, WOOD, lvl=1)
        else:
            box(Drop(g, (0, -1, 0), (0, 1, 0)), (0, sy / 2, 0), (sx, sy, sz), CRATE, WOOD, bev=0.004, pat=P_PLANK)
            box(Drop(g, (0, -1, 0)), (0, sy + 0.008, 0), (sx + 0.010, 0.016, sz + 0.006), CRATE, WOOD, bev=0.003, pat=P_PLANK)
        for z in (-1, 1):
            for x in (-0.14, 0.14):
                box(Drop(g, (0, 0, -z)), (x, sy / 2, z * (sz / 2 + 0.006)), (0.045, sy - 0.012, 0.012), CRATE, WOOD, lvl=1)
                for y in (0.04, sy - 0.04):
                    if open_ and z > 0 and y < 0.1:
                        continue                        # önünde kapak duruyor
                    rivet(g, (x, y, z * (sz / 2 + 0.012)), (0, 0, z), 0.005, STEEL_C, STEEL)
        for x in (-1, 1):
            box(Drop(g, (-x, 0, 0)), (x * (sx / 2 + 0.006), sy * 0.72, 0), (0.012, 0.050, sz - 0.03), CRATE, WOOD, lvl=1)
            with g.lvl(1):
                tube(g, smooth([(x * (sx / 2 + 0.010), sy * 0.72, -0.060), (x * (sx / 2 + 0.028), sy * 0.655, -0.052), (x * (sx / 2 + 0.034), sy * 0.575, -0.026),
                                (x * (sx / 2 + 0.034), sy * 0.575, 0.026), (x * (sx / 2 + 0.028), sy * 0.655, 0.052), (x * (sx / 2 + 0.010), sy * 0.72, 0.060)], 2),
                     0.0080, ROPE_C, ROPE, n=10)


def sheet(g):
    """Branda: üstünde üç yedek şarjör ve birkaç fişek (doldurma yeri)."""
    cx, cz, ry = 1.72, -0.42, math.radians(18)
    with g.at(Tr(cx, 0, cz) @ Ry(ry)):
        nx_, nz_ = 14, 12
        w, d = 0.98, 0.80
        bm = bmesh.new()
        rr = random.Random(5)

        def H(u, v):
            e = min(u, 1 - u, v, 1 - v)
            wav = 0.0045 * math.sin(u * 9 + v * 3) + 0.0035 * math.sin(v * 13 - u * 5) + 0.003 * math.sin((u + v) * 21)
            return max(0.006, 0.013 + wav * (0.30 + 1.0 * max(0.0, 0.22 - e) / 0.22))
        V_ = [[bm.verts.new((w * (i / nx_ - 0.5) + 0.018 * math.sin(j * 1.1), H(i / nx_, j / nz_) if 0 < i < nx_ and 0 < j < nz_ else 0.003,
                             d * (j / nz_ - 0.5) + 0.015 * math.sin(i * 0.9 + 1))) for i in range(nx_ + 1)] for j in range(nz_ + 1)]
        for j in range(nz_):
            for i in range(nx_):
                f = bm.faces.new((V_[j][i], V_[j + 1][i], V_[j + 1][i + 1], V_[j][i + 1]))
                f.normal_update()
                if f.normal.y < 0:
                    f.normal_flip()
        g.put(bm, TARP, CANVAS, P_WEAVE)
        SHEET[:] = [g.Ms[-1].copy()]
        # Yatık şarjörler: yan yüzü altta (yerel x yukarı)
        for (x, z, a) in ((-0.26, 0.05, 0.10), (0.03, 0.02, 0.02)):
            with g.at(Tr(x, 0.0445, z + 0.16) @ Ry(a) @ Rz(math.pi / 2) @ Rx(math.pi / 2) @ Rx(math.pi)):
                mag(Drop(g, (-1, 0, 0), tol=0.72), seg=6)       # alt yüzü brandada
                mag_lips(g)
        for (x, z, a) in ((0.24, -0.14, 0.12), (0.275, -0.13, 0.05), (0.318, -0.14, -0.03), (0.352, -0.10, 0.03), (0.394, -0.12, 0.12), (0.33, 0.16, 1.2)):
            round20(Drop(g, (0, -1, 0)), Tr(x, 0.026, z) @ Ry(a))
        with g.lvl(1):
            # Şarjör doldurma kolu (küçük el aleti)
            box(g, (0.33, 0.026, 0.26), (0.150, 0.014, 0.030), SM, STEEL, bev=0.003)
            cylp(g, (0.40, 0.030, 0.26), (0.40, 0.030, 0.34), 0.008, SM, STEEL, n=10)


def sight_case(g, c, ry):
    """Nişangâh sandığı: boyalı ahşap, deri kayış, metal köşeler."""
    sx, sy, sz = 0.46, 0.20, 0.24
    with g.at(Tr(*c) @ Ry(ry)):
        box(Drop(g, (0, -1, 0), (0, 1, 0)), (0, 0.079, 0), (sx, 0.158, sz), 0x6A5C3E, PAINT, bev=0.004)
        box(Drop(g, (0, -1, 0)), (0, 0.177, 0), (sx + 0.004, 0.050, sz + 0.004), 0x6A5C3E, PAINT, bev=0.006)
        for x in (-0.14, 0.14):
            box(Drop(g, (0, 0, -1)), (x, 0.145, sz / 2 + 0.004), (0.026, 0.050, 0.008), BRASS_C, BRASS, bev=0.002, lvl=1)
        with g.lvl(1):
            for x in (-0.09, 0.09):
                sweep(g, [(x, 0.002, sz / 2 + 0.003), (x, 0.203, sz / 2 + 0.004), (x, 0.205, 0), (x, 0.203, -sz / 2 - 0.004), (x, 0.002, -sz / 2 - 0.003)],
                      [(-0.0015, -0.011), (0.0015, -0.011), (0.0015, 0.011), (-0.0015, 0.011)], LEATHER_C, LEATHER, up=(1, 0, 0))
            tube(g, smooth([(-0.078, 0.202, 0), (-0.066, 0.224, 0), (-0.036, 0.234, 0), (0.036, 0.234, 0), (0.066, 0.224, 0), (0.078, 0.202, 0)], 2), 0.0078, LEATHER_C, LEATHER, n=8)
        for x in (-1, 1):
            for z in (-1, 1):
                box(g, (x * (sx / 2 - 0.012), 0.020, z * (sz / 2 - 0.012)), (0.030, 0.036, 0.030), SM, STEEL, lvl=1)


def towbars(g):
    """İki çeki kolu (SS18: 'towing shafts are inserted in slots at the end of the trails'): ahşap sırık, ucunda demir kanca; yerde yan yana."""
    for k, (x0, z0, x1, z1) in enumerate(((-0.42, 1.98, 1.28, 1.52), (-0.34, 2.10, 1.40, 1.72))):
        A, B = Vector((x0, 0.024, z0)), Vector((x1, 0.024, z1))
        u = (B - A).normalized()
        cylp(g, A, B, 0.0205, POLE, WOOD, n=12, r2=0.0165)
        cylp(g, A - u * 0.004, A + u * 0.11, 0.0235, SM, STEEL, n=12)
        cylp(g, B - u * 0.10, B + u * 0.02, 0.0215, SM, STEEL, n=12)
        with g.lvl(1):
            n = Vector((-u.z, 0, u.x))
            tube(g, [B + u * 0.015, B + u * 0.05, B + u * 0.075 + n * 0.02, B + u * 0.062 + n * 0.048, B + u * 0.035 + n * 0.05], 0.008, SM, STEEL, n=8)
            tube(g, [A + u * 0.42 + Vector((0, 0.021, 0)), A + u * 0.44 + Vector((0, 0.046, 0)), A + u * 0.55 + Vector((0, 0.046, 0)), A + u * 0.57 + Vector((0, 0.021, 0))],
                 0.006, SM, STEEL, n=8)


# ================================================================ dönen kısım
def yaw(g):
    turntable(g)
    arm_left(g)
    arm_right(g)
    for s in (1, -1):
        trunnion_cap(g, s)
    elev_gear(g)
    sight_column(g)
    shoulder(g)
    seat98(g)
    flex(g)


def turntable(g):
    lathe(g, (0, 0, 0), 'y', [(0.150, 0.6525), (0.186, 0.6525), (0.1945, 0.657), (0.1945, 0.681), (0.189, 0.687), (0.120, 0.6885), (0.0, 0.6885)], n=40)
    for a in range(0, 360, 30):
        r = math.radians(a + 7)
        if (abs(math.sin(r)) * 0.165 < 0.045 and math.cos(r) < 0) or a == 0:
            continue                                    # sol levhanın ayağı ve ön blok örtüyor
        nut(g, (0.170 * math.sin(r), 0.6880, 0.170 * math.cos(r)), (0, 1, 0), 0.014, h=0.005)
    # Ön blok: dönüş freni ve yol kilidinin yuvası (Pekin b4): döküm kutu, üstünde yıldız topuzlu sıkma vidası
    prism(Drop(g, (0, -1, 0)), fillet_poly([(-0.052, 0.092), (0.075, 0.092), (0.086, 0.125), (0.070, 0.205), (-0.046, 0.205), (-0.062, 0.125)], 0.012), 0.687, 0.745, 'xz', bev=0.005)
    prism(Drop(g, (0, -1, 0)), fillet_poly([(-0.030, 0.110), (0.048, 0.110), (0.044, 0.182), (-0.026, 0.182)], 0.008), 0.744, 0.760, 'xz', bev=0.003)
    for (x, z) in ((-0.045, 0.115), (0.068, 0.112), (-0.036, 0.192), (0.060, 0.192)):
        nut(g, (x, 0.745, z), (0, 1, 0), 0.014)
    with g.lvl(1):
        cyl(g, (0.012, 0.775, 0.146), 0.0085, 0.036, 'y', BRIGHT_C, BRIGHT, n=12, pat=P_THREAD)
        cyl(g, (0.012, 0.767, 0.146), 0.017, 0.014, 'y', n=6, bev=0.002)
        for k in range(5):
            with g.at(Tr(0.012, 0.794, 0.146) @ Ry(2 * math.pi * k / 5)):
                box(g, (0, 0, 0.013), (0.013, 0.014, 0.018), HAND, PAINT, bev=0.004)
        cyl(g, (0.012, 0.795, 0.146), 0.014, 0.018, 'y', HAND, PAINT, n=14, bev=0.003)
        # Dönüş kilidi kolu, öne
        lever(g, (-0.045, 0.728, 0.200), (-0.075, 0.735, 0.285), 0.0065, knob=0.0125)
        # Dönen silindirde su terazisi (SS18: tesviye için): pirinç kovan, cam pencere
        cylp(g, (0.055, 0.770, 0.118), (0.055, 0.770, 0.180), 0.0095, BRASS_C, BRASS, n=14)
        box(Drop(g, (0, -1, 0)), (0.055, 0.7785, 0.149), (0.009, 0.003, 0.034), 0x9CB86A, GLASS)
        for z in (0.122, 0.176):
            box(g, (0.055, 0.759, z), (0.010, 0.022, 0.009), bev=0.001)
    g.oil.append(((0.012, 0.77, 0.146), 0.04))
    # Ön bilezik kulakları (ref 04: tablada yan yana iki göz)
    for s in (-1, 1):
        cyl(g, (s * 0.140, 0.668, 0.140), 0.019, 0.030, 'y', n=16, bev=0.003)


XL0, XL1 = 0.0945, 0.1065        # yan levhaların iç ve dış yüzü (|x|)
ARM_L = [(0.126, 0.687), (0.126, 0.748), (0.070, 0.822), (0.0, 0.884), (-0.212, 0.965), (-0.252, 0.972), (-0.352, 0.972), (-0.364, 0.960), (-0.480, 0.960),
         (-0.480, 1.040), (-0.612, 1.040), (-0.628, 0.965), (-0.640, 0.955), (-0.735, 0.935), (-0.735, 0.800), (-0.650, 0.776), (-0.500, 0.776), (-0.455, 0.858),
         (-0.292, 0.836), (-0.138, 0.744), (-0.138, 0.687)]
ARM_R = [(0.100, 0.687), (0.100, 0.752), (-0.246, 0.972), (-0.350, 0.972), (-0.358, 0.945), (-0.100, 0.687)]


def arm_left(g):
    """Sol yan levha: tabladan muyluya yükselir, muylunun arkasında cıvatalı takviye levhalı kol, sütun levhası (iki yuvarlak delik) ve omuz
    dayanağının braketi (Pekin b3, b4)."""
    holes = [circle(-0.515, 1.006, 0.0215, 20), circle(-0.572, 1.002, 0.0235, 20)]
    plate(g, fillet_poly(ARM_L, [0, 0.01, 0.02, 0.02, 0.02, 0.01, 0.01, 0.0, 0.012, 0.0, 0.0, 0.012, 0.012, 0.01, 0.02, 0.03, 0.03, 0.03, 0.04, 0.03, 0]), holes,
          XL0, XL1, 'zy', bev=0.002)
    # Kenar başlıkları: ön üst kenar, arka alt kenar, sütunun ön ve arka kenarı
    edge(g, [(0.126, 0.700), (0.126, 0.748), (0.070, 0.822), (0.0, 0.884), (-0.205, 0.962)], XL0 - 0.002, XL1 + 0.013, 0.009)
    edge(g, [(-0.138, 0.700), (-0.138, 0.744), (-0.292, 0.836), (-0.440, 0.856)], XL0 - 0.002, XL1 + 0.011, 0.008)
    edge(g, [(-0.480, 0.862), (-0.480, 1.040)], XL0 - 0.002, XL1 + 0.022, 0.009)
    edge(g, [(-0.612, 1.040), (-0.628, 0.965), (-0.640, 0.955)], XL0 - 0.002, XL1 + 0.022, 0.009)
    edge(g, [(-0.735, 0.800), (-0.650, 0.776), (-0.500, 0.776)], XL0 - 0.002, XL1 + 0.012, 0.008)
    # Tablaya oturan ayak
    box(Drop(g, (0, -1, 0)), (0.1115, 0.694, -0.006), (0.050, 0.013, 0.262), bev=0.003)
    for z in (-0.105, -0.040, 0.030, 0.095):
        nut(g, (0.1245, 0.7005, z), (0, 1, 0), 0.015, lvl=1 if z in (-0.105, 0.095) else 2)
    # Takviye levhası, altı büyük cıvata, oval künye
    plate(Drop(g, (-1, 0, 0)), fillet_poly([(-0.238, 0.846), (-0.238, 0.950), (-0.258, 0.958), (-0.474, 0.954), (-0.474, 0.868), (-0.300, 0.848)], 0.006), [],
          XL1 - 0.001, XL1 + 0.008, 'zy', bev=0.002)
    for (z, y) in ((-0.258, 0.938), (-0.356, 0.934), (-0.258, 0.862), (-0.372, 0.874), (-0.458, 0.938), (-0.458, 0.882)):
        nut(g, (XL1 + 0.008, y, z), (1, 0, 0), 0.024, h=0.009, lvl=1)
    screw(g, (XL1 + 0.008, 0.905, -0.250), (1, 0, 0), 0.005)
    screw(g, (XL1 + 0.008, 0.902, -0.415), (1, 0, 0), 0.007)
    with g.lvl(1):
        prism(Drop(g, (-1, 0, 0)), [(-0.310 + 0.036 * math.cos(2 * math.pi * k / 20), 0.899 + 0.0165 * math.sin(2 * math.pi * k / 20)) for k in range(20)],
              XL1 + 0.0075, XL1 + 0.0100, 'zy', 0xA08648, BRIGHT)
    g.marks.append(('plate', tuple(g.world((XL1 + 0.0100, 0.899, -0.310))), (1.0, 0.0, 0.0), (0.0, 1.0, 0.0), 0.050, 0.022))
    # Muylu yatağının altındaki pabuç (sırt)
    box(Drop(g, (0, -1, 0)), ((XL0 + XL1) / 2 + 0.004, 0.974, -0.300), (0.034, 0.016, 0.122), bev=0.003)
    # İki levhayı arkada bağlayan yatak kirişi yok; önde tablanın üstünde enine bağ
    box(Drop(g, (1, 0, 0), (-1, 0, 0)), (0, 0.718, 0.072), (0.190, 0.034, 0.014), bev=0.002)


def arm_right(g):
    """Sağ yan levha (ref 04): sade yamuk levha, üst kenarında dar başlık, altta iki yuvarlak cıvata ve kilit yuvası."""
    plate(g, fillet_poly(ARM_R, [0, 0.012, 0.015, 0.010, 0.015, 0]), [], -XL1, -XL0, 'zy', bev=0.002)
    edge(g, [(0.100, 0.700), (0.100, 0.752), (-0.240, 0.968)], -XL1 - 0.013, -XL0 + 0.002, 0.009)
    edge(g, [(-0.100, 0.700), (-0.352, 0.938)], -XL1 - 0.009, -XL0 + 0.002, 0.008)
    box(Drop(g, (0, -1, 0)), (-0.1115, 0.694, 0.0), (0.050, 0.013, 0.196), bev=0.003)
    for z in (-0.072, 0.0, 0.072):
        nut(g, (-0.1245, 0.7005, z), (0, 1, 0), 0.015, lvl=1 if z else 2)
    for (z, y) in ((0.028, 0.738), (-0.040, 0.755)):
        lathe(g, (0, y, z), 'x', [(0.020, -XL1 + 0.001), (0.020, -XL1 - 0.007), (0.017, -XL1 - 0.010), (0.0, -XL1 - 0.0105)][::1], n=18)
        hole(g, (-XL1 - 0.0106, y, z), (-1, 0, 0), 0.0065)
    box(Drop(g, (0, -1, 0)), (-(XL0 + XL1) / 2 - 0.004, 0.974, -0.300), (0.034, 0.016, 0.110), bev=0.003)
    # Yol bağı pimi ve zinciri
    with g.lvl(1):
        cyl(g, (-XL1 - 0.012, 0.862, -0.150), 0.010, 0.026, 'x', n=14, bev=0.002)
    pin_chain(g, (-XL1 - 0.022, 0.862, -0.150), (-1, 0, 0), L=0.040, r=0.0055, chain=0.075, lvl=1)


def trunnion_cap(g, s):
    """Muylu kapağı (Pekin b3): kemerli dış kapak, içte kabartma kapı biçimli göz, üstte yağ tapası, önde eksantrik kilit kolu."""
    x0, x1 = s * 0.090, s * 0.1185
    K = [(TZ - 0.050, TY - 0.019), (TZ + 0.050, TY - 0.019)] + arc(0.046, 172, 8, 14, TZ, TY)
    plate(g, K, [], x0, x1, 'zy', bev=0.003)
    door = [(TZ - 0.031, TY - 0.017), (TZ + 0.031, TY - 0.017)] + arc(0.031, 180, 0, 12, TZ, TY + 0.002)
    prism(Drop(g, (-s, 0, 0)), door, s * 0.1175, s * 0.1245, 'zy', bev=0.0025)
    hole(g, (s * 0.1247, TY + 0.002, TZ), (s, 0, 0), 0.0055)
    with g.lvl(1):
        torus(g, (s * 0.1245, TY + 0.002, TZ), 'x', 0.0085, 0.0022, None, PAINT, n=12, m=5)
        cyl(g, (s * 0.104, TY + 0.049, TZ), 0.0065, 0.010, 'y', SM, STEEL, n=6)
        # Kilit: öndeki pim ve eğik kol
        lathe(g, (0, TY - 0.004, TZ + 0.060), 'x', [(0.0, s * 0.092), (0.016, s * 0.092), (0.016, s * 0.116), (0.013, s * 0.119), (0.0, s * 0.1195)], n=16)
        bar(g, (s * 0.1225, TY - 0.004, TZ + 0.060), (s * 0.1225, TY - 0.050, TZ + 0.074), 0.010, 0.006, up=(1, 0, 0), bev=0.0015)
        cylp(g, (s * 0.1225, TY - 0.044, TZ + 0.072), (s * 0.1225, TY - 0.066, TZ + 0.079), 0.0048, SM, STEEL, n=8)
    g.oil.append(((s * 0.12, TY, TZ), 0.055))


GX, GY, GZ = 0.150, 0.800, -0.077            # dişli kutusunun kapağı (pinyon ekseni)


def elev_gear(g):
    """Yükseliş düzeni (Pekin b4, ref 01): sol levhada sonsuz vida kutusu (boyuna silindir, yuvarlak kapak, önde kubbe), içte pinyon, arkaya
    uzun mil, el çarkının arkasında konik dişli kutusu, üç kollu döküm el çarkı."""
    # Yuvarlak kutu ve kapağı
    lathe(g, (0, GY, GZ), 'x', [(0.053, 0.105), (0.057, 0.110), (0.057, 0.160), (0.0605, 0.163), (0.0605, 0.172), (0.056, 0.177), (0.030, 0.1795), (0.028, 0.1775),
                                (0.0, 0.1775)], n=28)
    for k in range(8):
        a = 2 * math.pi * k / 8 + 0.2
        screw(g, (0.1772, GY + 0.0505 * math.sin(a), GZ + 0.0505 * math.cos(a)), (1, 0, 0), 0.0048)
    # Sonsuz vida kovanı (z boyunca) ve arkadaki kare kavrama
    with g.at(Tr(0.150, 0.862, 0)):
        lathe(g, (0, 0, 0), 'z', [(0.0, 0.0140), (0.0085, 0.0140), (0.0100, 0.0120), (0.0265, 0.0100), (0.0285, 0.0060), (0.0285, -0.1100), (0.0265, -0.1140), (0.0130, -0.1150)], n=22)
        box(g, (0, 0, -0.140), (0.034, 0.034, 0.052), bev=0.004)
        for k in (-1, 1):
            nut(g, (0.017, 0, -0.140 + k * 0.016), (1, 0, 0), 0.010)
    # Öndeki kubbe yatak ve gresör
    sphere(g, (0.138, 0.822, 0.030), 0.028, n=16, m=8)
    cyl(g, (0.120, 0.822, 0.030), 0.030, 0.026, 'x', n=20, bev=0.002)
    with g.lvl(1):
        lathe(g, (0.138, 0, 0.030), 'y', [(0.008, 0.846), (0.008, 0.858), (0.013, 0.860), (0.013, 0.866), (0.0, 0.868)], n=14)
    g.oil.append(((0.15, 0.862, -0.05), 0.07))
    g.oil.append(((0.17, 0.80, -0.077), 0.05))
    # Pinyon: levhanın içinden yayın altına (diş ucu yayın diş dibine değer)
    cyl(g, (0.062, GY, GZ), 0.0105, 0.088, 'x', SM, STEEL, n=14, lvl=1)
    teeth = []
    for k in range(12):
        for (rr, da) in ((0.0165, -0.5), (0.0165, -0.28), (0.0225, -0.14), (0.0225, 0.14), (0.0165, 0.28)):
            a = 2 * math.pi * (k + da) / 12
            teeth.append((GZ + 0.001 + rr * math.cos(a), GY - 0.001 + rr * math.sin(a)))
    prism(g, teeth, 0.007, 0.033, 'zy', SM, STEEL, lvl=1)
    # Uzun mil: kavramadan konik kutuya
    P0, P1 = Vector((0.150, 0.863, -0.164)), Vector((0.158, 0.884, -0.586))
    cylp(g, P0, P1, 0.0115, n=14)
    cylp(g, P0, P0 + (P1 - P0).normalized() * 0.040, 0.0150, n=14, bev=0.002)
    with g.lvl(1):
        q = P0.lerp(P1, 0.70)
        d = (P1 - P0).normalized()
        cylp(g, q - d * 0.014, q + d * 0.014, 0.0175, n=16, bev=0.002)
        box(g, (0.128, q.y, q.z), (0.040, 0.016, 0.018), bev=0.002)
    # Konik dişli kutusu ve sütun levhasına bağlantı flanşı
    HC = Vector((0.0, 0.885, -0.620))
    lathe(g, (0, HC.y, HC.z), 'x', [(0.050, 0.105), (0.050, 0.114), (0.040, 0.118), (0.036, 0.130), (0.036, 0.178), (0.031, 0.183), (0.018, 0.185), (0.0165, 0.200)], n=22)
    for k in range(6):
        a = 2 * math.pi * k / 6 + 0.5
        nut(g, (0.114, HC.y + 0.0435 * math.sin(a), HC.z + 0.0435 * math.cos(a)), (1, 0, 0), 0.010)
    # El çarkı: döküm jant, üç kol, göbek, dönen tutamak
    hw = Tr(0.214, HC.y, HC.z) @ frame('x')
    with g.at(hw):
        torus(g, (0, 0, 0.002), 'z', 0.1010, 0.0088, HAND, PAINT, n=40, m=10)
        lathe(g, (0, 0, 0), 'z', [(0.0165, -0.015), (0.024, -0.012), (0.024, 0.010), (0.020, 0.013), (0.011, 0.014), (0.0, 0.014)], n=20)
        nut(g, (0, 0, 0.0135), (0, 0, 1), 0.019, col=SM, cls=STEEL, lvl=1)
        for k in range(3):
            a = math.radians(90 + 120 * k)
            c, s_ = math.cos(a), math.sin(a)
            sweep(g, [(c * 0.018, s_ * 0.018, -0.001), (c * 0.045, s_ * 0.045, -0.001), (c * 0.096, s_ * 0.096, 0.002)],
                  [(-0.0085, -0.0045), (0.0085, -0.0045), (0.0085, 0.0015), (0.003, 0.0055), (-0.003, 0.0055), (-0.0085, 0.0015)], HAND, PAINT, caps=False, up=(0, 0, 1),
                  scale=[1.35, 1.0, 1.0])
        a = math.radians(210)
        c, s_ = math.cos(a), math.sin(a)
        lathe(g, (c * 0.095, s_ * 0.095, 0), 'z', [(0.0125, 0.003), (0.0125, 0.012), (0.007, 0.014), (0.0062, 0.017)], HAND, PAINT, n=14, lvl=1)
        lathe(g, (c * 0.095, s_ * 0.095, 0), 'z', [(0.0065, 0.017), (0.0098, 0.021), (0.0115, 0.040), (0.0105, 0.062), (0.0120, 0.074), (0.0095, 0.083), (0.0, 0.085)],
              BLACK_C, BLACK, n=14, lvl=1)


CX = 0.171                                    # nişangâh kutusunun ortası (x)


def sight_column(g):
    """Nişangâh sütunu (Pekin b3): sol levhanın arka üst parçasında döküm kafa, yatay kızak, yuvarlak derece masası, kolun çatalı; önde alt
    çubuğun kulağı."""
    # Kafa bloğu: iki kademe, önü oyuk
    prism(g, fillet_poly([(-0.468, 1.034), (-0.468, 1.052), (-0.482, 1.060), (-0.490, 1.082), (-0.480, 1.108), (-0.484, 1.116), (-0.598, 1.116), (-0.604, 1.060), (-0.622, 1.052),
                          (-0.622, 1.034)], 0.005), 0.0935, 0.150, 'zy', bev=0.003)
    box(g, (0.122, 1.046, -0.545), (0.066, 0.017, 0.166), bev=0.003)
    # Yan sıkma düzeni: dişli pabuç, dik cıvata
    box(g, (0.160, 1.078, -0.540), (0.026, 0.052, 0.046), bev=0.004)
    box(g, (0.166, 1.047, -0.540), (0.030, 0.014, 0.060), bev=0.004)
    with g.lvl(1):
        for z in (-0.556, -0.524):
            cyl(g, (0.1745, 1.078, z), 0.0075, 0.012, 'x', n=12, bev=0.0015)
    nut(g, (0.168, 1.0405, -0.540), (0, -1, 0), 0.013)
    for z in (-0.485, -0.606):
        nut(g, (0.150, 1.046, z), (1, 0, 0), 0.012)
    # Derece masası: tırtıllı kenar, üstte ayar tamburu
    lathe(g, (0.150, 0, -0.545), 'y', [(0.030, 1.112), (0.060, 1.116), (0.071, 1.120), (0.0725, 1.124), (0.0725, 1.137), (0.069, 1.141), (0.040, 1.1415), (0.0, 1.1415)], n=34,
          pat=P_KNURL)
    for k in range(3):
        a = 2 * math.pi * k / 3 + 0.9
        screw(g, (0.150 + 0.058 * math.sin(a), 1.1412, -0.545 + 0.058 * math.cos(a)), (0, 1, 0), 0.005)
    knob(g, (0.108, 1.129, -0.482), (-0.4, 0, 1), 0.0125, 0.020, lvl=1)
    with g.lvl(1):
        # Çatalın yanındaki mercekli küçük tambur (Pekin: kırmızı kapaklı)
        lathe(g, (0.128, 0, -0.583), 'y', [(0.019, 1.141), (0.019, 1.158), (0.021, 1.160), (0.021, 1.166), (0.012, 1.171), (0.0, 1.172)], SGT, BLACK, n=18)
    # Çatal: kutunun ekseni C (0,185; −0,235) muyludan
    cy, cz = TY + OFF[0], TZ + OFF[1]
    for x in (0.140, 0.202):
        prism(g, hulln([(cz, cy, 0.020), (cz - 0.012, 1.150, 0.018), (cz + 0.012, 1.150, 0.018)], 14), x - 0.004, x + 0.004, 'zy', SGT, BLACK, bev=0.0015)
    box(Drop(g, (0, -1, 0)), (0.171, 1.1425, cz), (0.066, 0.004, 0.058), SGT, BLACK, bev=0.001)
    cyl(g, (0.171, cy, cz), 0.0095, 0.082, 'x', SM, STEEL, n=14, bev=0.001)
    # Alt çubuğun kulağı: kafadan öne; pim x 0,108–0,130
    c2y, c2z = TY + OFF[0] * MID, TZ + OFF[1] * MID
    plate(g, hulln([(c2z, c2y, 0.017), (-0.490, 1.098, 0.016), (-0.490, 1.072, 0.014)], 16), [], 0.0955, 0.1085, 'zy', bev=0.002)
    cyl(g, (0.1185, c2y, c2z), 0.0075, 0.030, 'x', SM, STEEL, n=12)
    nut(g, (0.1275, c2y, c2z), (1, 0, 0), 0.013, col=SM, cls=STEEL, lvl=1)
    g.oil.append(((0.12, c2y, c2z), 0.03))
    g.oil.append(((0.17, cy, cz), 0.03))


def shoulder(g):
    """Omuz dayanağı ve ateşleme kolu (Pekin b3): sol levhanın arkasındaki kutu, iki mafsallı kol, eğri yastık; arkasında ahşap kabzalı dik kol."""
    X = 0.128
    # Kutu (tetik düzeni) ve levhaya bağlantısı
    box(g, (X, 0.866, -0.768), (0.046, 0.088, 0.066), bev=0.004)
    box(g, (0.114, 0.868, -0.715), (0.016, 0.110, 0.060), bev=0.003)
    for (z, y) in ((-0.697, 0.905), (-0.697, 0.834), (-0.725, 0.834)):
        nut(g, (0.122, y, z), (1, 0, 0), 0.013, lvl=1)
    screw(g, (X + 0.023, 0.888, -0.780), (1, 0, 0), 0.0075, lvl=1)
    nut(g, (X + 0.023, 0.842, -0.752), (1, 0, 0), 0.011, lvl=1)
    cyl(g, (X, 0.818, -0.782), 0.007, 0.014, 'y', SM, STEEL, n=10, lvl=1)
    # Alt kol: kanal kesit, tepede mafsal
    A, B = Vector((X, 0.856, -0.742)), Vector((X, 1.080, -0.762))
    hexa(g, [(X - 0.014, A.y, A.z + 0.017), (X + 0.014, A.y, A.z + 0.017), (X + 0.014, A.y, A.z - 0.014), (X - 0.014, A.y, A.z - 0.014),
             (X - 0.012, B.y, B.z + 0.015), (X + 0.012, B.y, B.z + 0.015), (X + 0.012, B.y, B.z - 0.013), (X - 0.012, B.y, B.z - 0.013)], bev=0.002)
    hexa(Drop(g, (-1, 0, 0)), [(X + 0.0135, A.y + 0.05, A.z + 0.008), (X + 0.0165, A.y + 0.05, A.z + 0.008), (X + 0.0165, A.y + 0.05, A.z - 0.009), (X + 0.0135, A.y + 0.05, A.z - 0.009),
                               (X + 0.0115, B.y - 0.02, B.z + 0.008), (X + 0.0145, B.y - 0.02, B.z + 0.008), (X + 0.0145, B.y - 0.02, B.z - 0.007), (X + 0.0115, B.y - 0.02, B.z - 0.007)], lvl=1)
    lathe(g, (0, 1.092, -0.768), 'x', [(0.0, X - 0.022), (0.017, X - 0.021), (0.0205, X - 0.017), (0.0205, X + 0.017), (0.017, X + 0.021), (0.0, X + 0.022)], n=20)
    box(g, (X + 0.0222, 1.092, -0.768), (0.0012, 0.004, 0.028), HOLE, STEEL, lvl=2)
    # Üst kol ve yastık mafsalı
    C = Vector((X, 1.195, -0.752))
    hexa(g, [(X - 0.0125, 1.098, -0.754), (X + 0.0125, 1.098, -0.754), (X + 0.0125, 1.098, -0.782), (X - 0.0125, 1.098, -0.782),
             (X - 0.011, C.y, C.z + 0.010), (X + 0.011, C.y, C.z + 0.010), (X + 0.011, C.y, C.z - 0.018), (X - 0.011, C.y, C.z - 0.018)], bev=0.002)
    lathe(g, (0, 1.200, -0.760), 'x', [(0.0, X - 0.020), (0.015, X - 0.019), (0.0175, X - 0.016), (0.0175, X + 0.016), (0.015, X + 0.019), (0.0, X + 0.020)], n=18)
    nut(g, (X + 0.0195, 1.200, -0.760), (1, 0, 0), 0.013, col=SM, cls=STEEL, lvl=1)
    # Yastığı kola bağlayan döküm kulak
    box(g, (X, 1.196, -0.7815), (0.024, 0.032, 0.026), bev=0.003)
    # Yastık: eğri sac kaşık; alt ucu kolun arkasında, üst ucu arkaya yatık
    P_ = [Vector((0, y, z)) for (y, z) in ((1.118, -0.794), (1.152, -0.792), (1.190, -0.791), (1.222, -0.802), (1.250, -0.832), (1.274, -0.872))]
    path = [(q.y, q.z) for q in smooth(P_, 2)]
    bm = bmesh.new()
    rings = []
    for i, (y, z) in enumerate(path):
        t = i / (len(path) - 1)
        w = (0.026 + 0.020 * math.sin(math.pi * (0.16 + 0.70 * t))) * (0.80 if i in (0, len(path) - 1) else 1.0)
        a = Vector(path[min(i + 1, len(path) - 1)]) - Vector(path[max(i - 1, 0)])
        a.normalize()
        n = Vector((a.y, -a.x))               # (y, z): kolun tarafından nişancıya (arkaya) bakan yön
        if n.y > 0:
            n = -n
        prof = [(-1.0, 0.0065), (-0.92, 0.0125), (-0.55, 0.0080), (0.0, 0.0062), (0.55, 0.0080), (0.92, 0.0125), (1.0, 0.0065), (0.6, -0.0010), (0.0, -0.0035), (-0.6, -0.0010)]
        rings.append([bm.verts.new((X + w * p, y + n.x * q, z + n.y * q)) for p, q in prof])
    m = len(rings[0])
    for i in range(len(rings) - 1):
        for k in range(m):
            k2 = (k + 1) % m
            bm.faces.new((rings[i][k], rings[i][k2], rings[i + 1][k2], rings[i + 1][k]))
    bm.faces.new(rings[0])
    bm.faces.new(rings[-1][::-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    g.put(bm, HAND, PAINT)
    # Ateşleme kolu: ahşap kabza, tepede kilit düğmesi
    with g.at(Tr(X, 0.908, -0.786) @ Rx(math.radians(-7))):
        lathe(g, (0, 0, 0), 'y', [(0.010, 0.0), (0.0135, 0.004), (0.0125, 0.020), (0.0150, 0.036), (0.0125, 0.054), (0.0150, 0.074), (0.0135, 0.094), (0.0155, 0.112), (0.0150, 0.122),
                                  (0.0100, 0.128), (0.0, 0.129)], WOODG, WOOD, n=16)
        cyl(g, (0, 0.130, 0), 0.0055, 0.010, 'y', BRIGHT_C, BRIGHT, n=10, lvl=1)
    # Tetik çubuğu: kutudan öne, muylunun altından
    with g.lvl(1):
        cylp(g, (0.120, 0.850, -0.735), (0.120, 0.846, -0.500), 0.0048, SM, STEEL, n=8)


SEAT = [(0.196, 0.6705, 0.045), (0.206, 0.6705, -0.010), (0.212, 0.670, -0.140), (0.216, 0.666, -0.320), (0.220, 0.656, -0.440), (0.226, 0.632, -0.540), (0.232, 0.594, -0.630),
        (0.238, 0.553, -0.715), (0.243, 0.518, -0.800), (0.246, 0.498, -0.890), (0.247, 0.490, -1.000)]


def seat98(g):
    """Oturak (ref 05 üst görünüş, ref 01): tabladan arkaya S kıvrımlı boru, ucunda kelepçe ve dik mil, 8 delikli yelpaze sac."""
    pts = smooth(SEAT, 2)
    tube(g, pts, 0.0165, None, PAINT, n=12)
    # Tabladaki kelepçe
    box(g, (0.188, 0.6705, 0.010), (0.052, 0.036, 0.080), bev=0.004)
    for z in (-0.018, 0.038):
        nut(g, (0.200, 0.6885, z), (0, 1, 0), 0.013, lvl=1)
    # Uç kovanı, dik mil, T sıkma vidası
    x, z = 0.247, -1.012
    lathe(g, (x, 0, z), 'y', [(0.0155, 0.452), (0.0235, 0.454), (0.025, 0.460), (0.025, 0.516), (0.0235, 0.522), (0.0155, 0.524)], n=20)
    cyl(g, (x, 0.498, z), 0.0145, 0.170, 'y', SM, STEEL, n=14, bev=0.001)
    with g.lvl(1):
        cylp(g, (x, 0.488, z - 0.022), (x, 0.488, z - 0.052), 0.0065, BRIGHT_C, BRIGHT, n=10)
        cylp(g, (x - 0.034, 0.488, z - 0.052), (x + 0.034, 0.488, z - 0.052), 0.0050, SM, STEEL, n=10)
    # Yelpaze sac: önde dar, arkada geniş yay; kenarı kıvrık, arka kenarda 8 delik
    Rf, a = 0.300, math.radians(39)
    cz0 = z + 0.150                          # yelpazenin tepesi
    outer = [(x - 0.034, cz0 + 0.004), (x + 0.034, cz0 + 0.004)]
    arcp = [(x + Rf * math.sin(t), cz0 - Rf * math.cos(t)) for t in [a - 2 * a * k / 22 for k in range(23)]]
    poly = fillet_poly(outer + arcp, [0.02, 0.02, 0.018] + [0.0] * 21 + [0.018])
    holes = []
    for k in range(8):
        t = a * 0.86 - 2 * a * 0.86 * k / 7
        holes.append(circle(x + 0.268 * math.sin(t), cz0 - 0.268 * math.cos(t), 0.0125, 12))
    plate(Keep(g, (0, 1, 0)), poly, holes, 0.584, 0.5885, 'xz', HAND, PAINT)
    plate(Drop(g, (0, 1, 0)), poly, holes, 0.584, 0.5885, 'xz', HAND, PAINT, lvl=1)
    with g.lvl(1):
        # Alt göbek ve üç destek kaburgası
        lathe(Flip(g), (x, 0, z), 'y', [(0.0140, 0.545), (0.030, 0.575), (0.042, 0.5842)], n=18)
        for t in (-0.62, 0.0, 0.62):
            d = Vector((math.sin(t), 0, -math.cos(t)))
            n = Vector((d.z, 0, -d.x)) * 0.0025
            p, q = Vector((x, 0, z)) + d * 0.020, Vector((x, 0, z)) + d * 0.110
            hexa(Drop(g, (0, 1, 0)), [tuple(p - n + Vector((0, 0.556, 0))), tuple(p + n + Vector((0, 0.556, 0))), tuple(p + n + Vector((0, 0.585, 0))), tuple(p - n + Vector((0, 0.585, 0))),
                                      tuple(q - n + Vector((0, 0.576, 0))), tuple(q + n + Vector((0, 0.576, 0))), tuple(q + n + Vector((0, 0.585, 0))), tuple(q - n + Vector((0, 0.585, 0)))])
    # Kıvrık kenar
    rim = [Vector((p[0], 0.5865, p[1])) for p in poly]
    tube(g, rim + [rim[0]], 0.0042, HAND, PAINT, n=6, caps=False, lvl=1)


def flex(g):
    """Esnek mil (ref 01, 05): tablanın sol önünden yukarı ve dışa kavis yapıp nişangâh kafasına gider (dönüş hızını nişangâha verir)."""
    P = [Vector(p) for p in ((0.140, 0.744, 0.140), (0.1415, 0.792, 0.1455), (0.174, 0.890, 0.164), (0.236, 0.985, 0.108), (0.290, 1.058, 0.000), (0.312, 1.098, -0.130),
                             (0.300, 1.112, -0.260), (0.262, 1.108, -0.380), (0.215, 1.098, -0.470), (0.180, 1.090, -0.515))]
    pts = smooth(P, 3)
    tube(g, pts, 0.0062, 0x2A2826, RUBBER, n=10, pat=P_THREAD, lvl=1)
    # Uç rakorları
    lathe(g, (0.140, 0, 0.140), 'y', [(0.0145, 0.6825), (0.0145, 0.710), (0.011, 0.714), (0.011, 0.752), (0.0075, 0.756), (0.0, 0.7562)], BRASS_C, BRASS, n=14, lvl=1)
    d = (P[-1] - P[-2]).normalized()
    cylp(g, P[-1] - d * 0.030, P[-1] + d * 0.010, 0.0105, BRASS_C, BRASS, n=12, bev=0.001, lvl=1)
    with g.lvl(1):
        cylp(g, P[-1] - d * 0.012, P[-1] + d * 0.004, 0.0135, BRASS_C, BRASS, n=6)


# ================================================================ beşik (muylu ekseninde)
def pitch(g):
    sleigh(g)
    guides(g)
    arc98(g)
    travel_lock(g)
    rail_box(g)


PW0, PW1 = 0.046, 0.0545          # kızak yan levhaları (|x|)


def sleigh(g):
    """Kızak (Pekin r1): iki yan levha (önde silindir bileziklerini taşır, arkada muylunun üstünde kemer yapar), taban, arka blok."""
    top = [(0.672, -0.016), (0.604, -0.016), (0.594, -0.036), (0.240, -0.036), (0.200, -0.042), (0.160, -0.044), (0.120, -0.034), (0.086, -0.010), (0.064, 0.020)]
    top += arc(0.0555, 150, 30, 8)
    top += [(-0.062, 0.018), (-0.074, -0.010), (-0.100, -0.016), (-0.235, -0.016)]
    bot = [(-0.240, -0.022), (-0.240, -0.092), (0.385, -0.098), (0.395, -0.087), (0.540, -0.085), (0.600, -0.080), (0.612, -0.068), (0.672, -0.068)]
    for s in (-1, 1):
        plate(g, top + bot, [], s * PW0, s * PW1, 'zy', bev=0.0015)
        # Muylu göbeği ve mili
        lathe(g, (0, 0, 0), 'x', [(0.040, s * PW1 - s * 0.0005), (0.038, s * 0.064), (0.0215, s * 0.068), (0.0205, s * 0.100)], n=22)
        # Yan levhada perçin ve cıvatalar
        for z in (0.16, 0.44, 0.52):
            screw(g, (s * PW1, -0.066, z), (s, 0, 0), 0.0075)
        # Üst kenarda kayma rayı (parlak: silah burada kayar)
        box(g, (s * 0.0445, -0.036, 0.42), (0.005, 0.008, 0.33), BRIGHT_C, BRIGHT)
    # Taban sacı, önde U ağızlı alın, arkada kapak bloğu
    box(g, (0, -0.0925, 0.145), (0.094, 0.006, 0.76), bev=0.001)
    U = [(-0.047, -0.075), (0.047, -0.075), (0.047, -0.020), (0.026, -0.020)] + [(0.0225 * math.cos(math.radians(a)), -0.048 + 0.0225 * math.sin(math.radians(a))) for a in range(0, -181, -20)] + \
        [(-0.026, -0.020), (-0.047, -0.020)]
    prism(g, U, 0.645, 0.662, 'xy', bev=0.0015)
    # Arka blok (ref 05 üst: arka 0,17 m geniş): iki yana taşan döküm, tırtıklı ateş seçici kolu sağda
    for s in (-1, 1):
        box(Drop(g, (-s, 0, 0)), (s * 0.0615, -0.056, -0.155), (0.016, 0.070, 0.150), bev=0.004)
        for z in (-0.10, -0.205):
            nut(g, (s * 0.0695, -0.056, z), (s, 0, 0), 0.015, lvl=1)
    prism(g, [(-0.232, -0.094), (-0.232, -0.030), (-0.250, -0.038), (-0.254, -0.060), (-0.250, -0.086)], -0.068, 0.068, 'zy', bev=0.003)
    with g.lvl(1):
        cyl(g, (-0.074, -0.052, -0.170), 0.013, 0.010, 'x', SM, STEEL, n=16, bev=0.001)
        lever(g, (-0.079, -0.052, -0.170), (-0.083, -0.028, -0.205), 0.0048, knob=0.0085)
    g.oil.append(((0.0, TY - 0.03, TZ + 0.40), 0.10))
    g.oil.append(((0.0, TY - 0.03, TZ + 0.55), 0.08))
    g.oil.append(((0.06, TY - 0.02, TZ - 0.15), 0.05))


CXC = 0.080                       # geri itme silindirlerinin ekseni (|x|)


def guides(g):
    """Silindirlerin kızaktaki kılavuz bilezikleri ve arkadaki yay, tırtıklı ayar somunu, uç kapağı (Pekin r1)."""
    for s in (-1, 1):
        x = s * CXC
        with g.at(Tr(x, BY, 0)):
            lathe(g, (0, 0, 0), 'z', [(0.0282, 0.605), (0.0310, 0.605), (0.0335, 0.608), (0.0335, 0.669), (0.0310, 0.672), (0.0282, 0.672)], n=22)
            coil(g, (0, 0, 0.255), (0, 0, 0.322), wire_(0.0190, 0.0030), 5.5, BRIGHT_C, BRIGHT, per=13, lvl=1)
            cyl(g, (0, 0, 0.294), 0.0158, 0.092, 'z', SM, STEEL, n=14, caps=False)
            # Ayar somunu (altı dişli yıldız) ve pahlı uç kapağı
            cyl(g, (0, 0, 0.2475), 0.0290, 0.0150, 'z', n=8, bev=0.0015)
            lathe(g, (0, 0, 0), 'z', [(0.024, 0.241), (0.0265, 0.239), (0.0265, 0.211), (0.0235, 0.203), (0.0, 0.2025)], n=18)
            cyl(g, (0, 0, 0.2005), 0.0125, 0.006, 'z', n=6, lvl=1)
        # Bileziği levhaya bağlayan köprü ve arka kulak
        box(g, (s * 0.053, -0.016, 0.6385), (0.014, 0.016, 0.052), bev=0.002)
        box(g, (s * 0.063, -0.020, 0.2260), (0.020, 0.036, 0.022), bev=0.002)
        with g.lvl(1):
            nut(g, (x + s * 0.0333, BY, 0.638), (s, 0, 0), 0.010, lvl=1)
        g.oil.append(((x, TY + BY, TZ + 0.29), 0.04))


ARC_R = 0.280


def arc98(g):
    """Yükseliş dişli yayı (Pekin, ref 03): muylu merkezli, geniş dişli jant, ince levhada üçgen ve uzun boşluklar; kızağın altında."""
    x0, x1 = 0.0135, 0.0255
    ro = ARC_R - 0.034
    outer = arc(ro + 0.004, 207, 317, 22) + [(-0.190, -0.0905), (0.236, -0.0905)]
    inn = ro - 0.012

    def pk(a0, a1, top_y):
        """İki kol arası boşluk: dışta yay, üstte kızağın altına paralel kenar."""
        ps = arc(inn, a0, a1, 8)
        zf, zr = ps[0][0], ps[-1][0]
        return ps, zf, zr
    h1 = arc(inn, 214, 236, 5) + [(0.060, -0.112), (0.170, -0.112)]
    h2 = arc(inn, 243, 268, 6) + [(-0.004, -0.112), (0.042, -0.112)]
    h3 = arc(inn, 275, 311, 8) + [(-0.140, -0.112), (-0.024, -0.112)]
    plate(g, outer, [fillet_poly(h, 0.010, 2) for h in (h1, h2, h3)], x0, x1, 'zy', bev=0.0015)
    M = frame('x')
    a0, a1 = math.radians(207), math.radians(317)
    lathe(g, (0.0195, 0, 0), 'x', [(ro, -0.0125), (ARC_R - 0.006, -0.0125), (ARC_R - 0.006, 0.0125), (ro, 0.0125)], n=26, closed=True, a0=a0, a1=a1)
    with g.at(Tr(0.0195, 0, 0) @ M):
        n = 76
        for k in range(n):
            a = a0 + (a1 - a0) * (k + 0.5) / n
            with g.at(Rz(a)):
                hexa(Drop(g, (-1, 0, 0)), [(ARC_R - 0.0065, -0.0036, -0.0125), (ARC_R - 0.0065, 0.0036, -0.0125), (ARC_R - 0.0065, 0.0036, 0.0125), (ARC_R - 0.0065, -0.0036, 0.0125),
                                           (ARC_R, -0.0018, -0.0125), (ARC_R, 0.0018, -0.0125), (ARC_R, 0.0018, 0.0125), (ARC_R, -0.0018, 0.0125)], SM, STEEL, lvl=1)
    # Kızağa bağlayan köşebent ve cıvatalar
    for s in (-1, 1):
        box(Drop(g, (0, 1, 0)), (0.0195 + s * 0.013, -0.101, 0.02), (0.014, 0.011, 0.40), bev=0.0015)
        for z in (-0.13, -0.03, 0.07, 0.17):
            nut(g, (0.0195 + s * 0.014, -0.1065, z), (0, -1, 0), 0.010)
    # Uç dayanakları
    for a in (208.0, 316.0):
        z, y = arc(ARC_R - 0.020, a, a, 1)[0]
        box(g, (0.0195, y, z), (0.036, 0.022, 0.016), bev=0.002, M=Rx(math.radians(a - 90)), lvl=1)
    g.oil.append(((0.02, TY - 0.19, TZ + 0.20), 0.08))


LOCK_Z, LOCK_Y = 0.566, -0.093


def travel_lock(g):
    """Yol kilidi (SS18 şekil 112, ref 05): kızağın ön altındaki pimden öne katlanmış I kesitli kol, ucunda göz; ince telden kilit çubuğu
    kolun altında sarkar."""
    for s in (-1, 1):
        prism(g, hulln([(LOCK_Z, LOCK_Y, 0.0185), (LOCK_Z - 0.018, -0.076, 0.012), (LOCK_Z + 0.018, -0.076, 0.012)], 16), s * 0.031 - 0.0045, s * 0.031 + 0.0045, 'zy', bev=0.0015)
        screw(g, (s * 0.0355, LOCK_Y, LOCK_Z), (s, 0, 0), 0.0155, h=0.004, lvl=1)
    cyl(g, (0, LOCK_Y, LOCK_Z), 0.0095, 0.066, 'x', SM, STEEL, n=12, lvl=1)
    P0, P1 = Vector((0, LOCK_Y, LOCK_Z)), Vector((0, LOCK_Y - 0.030, 1.005))
    d = (P1 - P0).normalized()
    M = basis(P0, d, (0, 1, 0))
    L = (P1 - P0).length
    with g.at(M):
        cyl(g, (0, 0, 0), 0.0165, 0.050, 'x', n=18, bev=0.002)
        # I kesit: gövde ve iki başlık (uca doğru daralır)
        for (y0, y1) in ((-0.0165, -0.0125), (0.0125, 0.0165)):
            t = 0.72
            hexa(g, [(-0.0215, y0, 0.010), (0.0215, y0, 0.010), (0.0215, y1, 0.010), (-0.0215, y1, 0.010),
                     (-0.0120, y0 * t, L - 0.012), (0.0120, y0 * t, L - 0.012), (0.0120, y1 * t, L - 0.012), (-0.0120, y1 * t, L - 0.012)], bev=0.001)
        hexa(Drop(g, (0, 1, 0), (0, -1, 0)), [(-0.0040, -0.0130, 0.010), (0.0040, -0.0130, 0.010), (0.0040, 0.0130, 0.010), (-0.0040, 0.0130, 0.010),
                                              (-0.0040, -0.0095, L - 0.012), (0.0040, -0.0095, L - 0.012), (0.0040, 0.0095, L - 0.012), (-0.0040, 0.0095, L - 0.012)])
        # Uç gözü (tablanın önündeki yuvaya geçer)
        lathe(g, (0, 0, L), 'x', [(0.0085, -0.0130), (0.0165, -0.0130), (0.0175, -0.0115), (0.0175, 0.0115), (0.0165, 0.0130), (0.0085, 0.0130)], n=20, closed=True, lvl=1)
        with g.lvl(1):
            # Yaylı kancalar (Pekin r1: pimin az ötesinde iki tırnak)
            for s in (-1, 1):
                tube(g, [(s * 0.016, 0.014, 0.085), (s * 0.030, 0.018, 0.080), (s * 0.037, 0.024, 0.090), (s * 0.034, 0.032, 0.103)], 0.0042, SM, STEEL, n=8)
                hole(g, (s * 0.0042, 0, 0.115), (s, 0, 0), 0.0055)
    # Tel kilit çubuğu: kolun ortasından kızağın altına kırık çizgi (ref 05, Pekin)
    with g.lvl(1):
        for s in (-1, 1):
            tube(g, [(s * 0.0105, -0.128, 0.790), (s * 0.0105, -0.160, 0.755), (s * 0.0105, -0.176, 0.700), (s * 0.0105, -0.150, 0.655), (s * 0.0105, -0.126, 0.600),
                     (s * 0.0105, -0.112, 0.500), (s * 0.0105, -0.098, 0.470)], 0.0034, SM, STEEL, n=7)
        cylp(g, (-0.0105, -0.128, 0.790), (0.0105, -0.128, 0.790), 0.0034, SM, STEEL, n=7)
        cylp(g, (-0.0105, -0.176, 0.700), (0.0105, -0.176, 0.700), 0.0030, SM, STEEL, n=6)


def rail_box(g):
    """Soldaki kırlangıç kuyruğu ray (Pekin r1: yivli kutu, arkasında sıkma kolu): nişangâh kolunun ayağını taşır; ayak silindirin altından
    dışa çıkar, dik kulağı kolun pimini tutar."""
    box(g, (0.0655, -0.081, 0.318), (0.024, 0.058, 0.140), bev=0.0025)
    for y in (-0.057, -0.074):
        box(Drop(g, (-1, 0, 0)), (0.0785, y, 0.318), (0.004, 0.009, 0.138), BRIGHT_C, BRIGHT, lvl=1)
    box(Drop(g, (-1, 0, 0)), (0.0785, -0.098, 0.318), (0.004, 0.018, 0.134), bev=0.001, lvl=1)
    with g.lvl(1):
        cylp(g, (0.071, -0.060, 0.248), (0.071, -0.060, 0.226), 0.0065, BRIGHT_C, BRIGHT, n=12, pat=P_THREAD)
        cylp(g, (0.071, -0.060, 0.229), (0.071, -0.060, 0.219), 0.0105, SM, STEEL, n=6)
        lever(g, (0.076, -0.060, 0.224), (0.082, -0.088, 0.200), 0.0045, knob=0.0082)
    # Ayak: raydan dışa yatay kol, uçta dik kulak
    ry, rz = R_PIN
    box(g, (0.100, -0.043, rz), (0.050, 0.017, 0.060), bev=0.003)
    box(Drop(g, (-1, 0, 0)), (0.0815, -0.056, rz), (0.012, 0.040, 0.066), bev=0.002)
    prism(g, hulln([(rz, ry, 0.0175), (rz - 0.018, -0.042, 0.011), (rz + 0.018, -0.042, 0.011)], 16), 0.1125, 0.1235, 'zy', bev=0.002)
    cyl(g, (0.127, ry, rz), 0.0078, 0.034, 'x', SM, STEEL, n=12)
    nut(g, (0.1405, ry, rz), (1, 0, 0), 0.015, col=SM, cls=STEEL, lvl=1)
    for z in (-0.018, 0.018):
        nut(g, (0.100, -0.0345, rz + z), (0, 1, 0), 0.011)


# ================================================================ silah (namlu ekseninde; bütünü geri teper)
def weapon(g):
    muzzle(g)
    barrel(g)
    cylinders(g)
    receiver(g)
    with g.at(Tr(0, 0.0555, 0.1435)):
        mag(g, seg=10)


def muzzle(g):
    """Ağız freni (Pekin r2, TTT 9: 'a large, flat ring … tube extension has holes'): boru ucu, ince geniş disk, kaburgalı boğaz, ikinci küçük
    flanş, delikli kovan, bilezik."""
    lathe(g, (0, 0, 0), 'z', [(0.0, 1.735), (0.0104, 1.735), (0.0104, 1.7985), (0.0122, 1.80), (0.0172, 1.80), (0.0187, 1.7985), (0.0187, 1.7750), (0.0460, 1.7745),
                              (0.0480, 1.7730), (0.0480, 1.7695), (0.0460, 1.7680), (0.0195, 1.7675), (0.0195, 1.7510), (0.0335, 1.7505), (0.0355, 1.7490), (0.0355, 1.7445),
                              (0.0335, 1.7430), (0.0262, 1.7425), (0.0262, 1.7120), (0.0295, 1.7110), (0.0295, 1.7000), (0.0275, 1.6985), (0.0195, 1.6985)], DB, STEEL, n=32)
    for k in range(8):
        with g.at(Rz(2 * math.pi * k / 8 + 0.2)):
            box(Drop(g, (0, 0, 1), (0, 0, -1), (0, -1, 0)), (0, 0.0245, 1.7592), (0.0055, 0.0140, 0.0180), DB, STEEL, lvl=1)
    for k in range(6):
        a = 2 * math.pi * k / 6 + 0.5
        hole(g, (0.0262 * math.cos(a), 0.0262 * math.sin(a), 1.7270), (math.cos(a), math.sin(a), 0), 0.0052)
        a += math.pi / 6
        hole(g, (0.0335 * math.cos(a), 0.0335 * math.sin(a), 1.7745), (0, 0, 1), 0.0042)
    with g.lvl(2):
        cyl(g, (0, 0.0300, 1.7055), 0.0032, 0.004, 'y', SM, STEEL, n=8)


def barrel(g):
    lathe(g, (0, 0, 0), 'z', [(0.0193, 1.702), (0.0196, 1.60), (0.0205, 1.42), (0.0214, 1.227), (0.0216, 1.17), (0.0232, 0.98), (0.0242, 0.862), (0.0242, 0.800)], DB, STEEL, n=26)
    # Gaz bloğu: bilezik, köprü, silindir, altı köşe ön tapa, arka rakor (Pekin r2)
    lathe(g, (0, 0, 0), 'z', [(0.0215, 1.1745), (0.0312, 1.1745), (0.0327, 1.1765), (0.0327, 1.2225), (0.0312, 1.2245), (0.0210, 1.2245)], DB, STEEL, n=26)
    cyl(g, (0, 0.0332, 1.2150), 0.0042, 0.004, 'y', SM, STEEL, n=10, lvl=1)
    cy = -0.0500
    box(Drop(g, (0, 1, 0), (0, -1, 0)), (0, -0.034, 1.1995), (0.030, 0.026, 0.046), DB, STEEL, bev=0.002)
    lathe(g, (0, cy, 0), 'z', [(0.0, 1.2760), (0.0125, 1.2760), (0.0140, 1.2745), (0.0140, 1.2600), (0.0150, 1.2590), (0.0150, 1.2420), (0.0178, 1.2410), (0.0190, 1.2395),
                               (0.0190, 1.1730), (0.0175, 1.1710), (0.0125, 1.1705)], DB, STEEL, n=22)
    cyl(g, (0, cy, 1.2515), 0.0205, 0.0135, 'z', DB, STEEL, n=6, bev=0.0012, lvl=1)
    box(g, (0, cy, 1.2762), (0.018, 0.0032, 0.0008), HOLE, STEEL, lvl=2)
    for z in (1.160, 1.150):
        cyl(g, (0, cy, z), 0.0160 if z > 1.155 else 0.0135, 0.0125, 'z', DB, STEEL, n=6 if z > 1.155 else 14, bev=0.001, lvl=1)
    cylp(g, (0, cy, 1.172), (0, cy, 0.900), 0.0094, DB, STEEL, n=14)
    # Boyunduruk: namluyu, gaz silindirini ve iki geri itme silindirini tutan döküm
    out = hulln([(0.0, 0.0, 0.0365), (0.048, -0.002, 0.0195), (-0.048, -0.002, 0.0195), (0.0, -0.058, 0.0225)], 22)
    prism(g, out, 0.8115, 0.8590, 'xy', D, STEEL, bev=0.003)
    cyl(g, (0, 0.0375, 0.8480), 0.0050, 0.005, 'y', SM, STEEL, n=10, lvl=1)
    for s in (-1, 1):
        cyl(g, (s * 0.066, 0, 0.8120), 0.0085, 0.020, 'z', SM, STEEL, n=12, lvl=1)
        screw(g, (s * 0.048, -0.002, 0.8590), (0, 0, 1), 0.0095, col=SM, cls=STEEL, lvl=1)
    # Gaz silindiri: ön somun, gövde, kaburga, kızağın içine giren ince boru
    gy = -0.0610
    cyl(g, (0, gy, 0.8985), 0.0225, 0.0150, 'z', D, STEEL, n=8, bev=0.0015)
    lathe(g, (0, gy, 0), 'z', [(0.0100, 0.9085), (0.0165, 0.9080), (0.0180, 0.9060), (0.0180, 0.8915), (0.0212, 0.8905), (0.0220, 0.8885), (0.0220, 0.8020), (0.0235, 0.8010),
                               (0.0235, 0.7910), (0.0220, 0.7890), (0.0176, 0.7860), (0.0176, 0.5600)], D, STEEL, n=24)
    with g.lvl(1):
        cyl(g, (0, gy + 0.0232, 0.8790), 0.0055, 0.006, 'y', SM, STEEL, n=10)
    g.oil.append(((0.0, TY - 0.05, TZ + 0.80), 0.06))


def cylinders(g):
    """Geri itme silindirleri (boyundurukla birlikte geri gider, kızağın bileziğinden geçer): önde hava valfli kalın baş, bel, gövde."""
    for s in (-1, 1):
        with g.at(Tr(s * CXC, 0, 0)):
            lathe(g, (0, 0, 0), 'z', [(0.0, 0.8055), (0.0190, 0.8055), (0.0205, 0.8040), (0.0215, 0.8060), (0.0245, 0.8060), (0.0280, 0.8020), (0.0288, 0.7980), (0.0288, 0.7480),
                                      (0.0272, 0.7440), (0.0255, 0.7400), (0.0255, 0.7340), (0.0272, 0.7300), (0.0272, 0.3240), (0.0255, 0.3205), (0.0232, 0.3200), (0.0232, 0.4100), (0.0, 0.4100)],
                  n=22)
            cyl(g, (0, 0, 0.8065), 0.0078, 0.003, 'z', BRASS_C, BRASS, n=12, lvl=1)
            hole(g, (0, 0, 0.8081), (0, 0, 1), 0.0032, lvl=2)
            for k in range(4):
                a = math.pi / 4 + k * math.pi / 2
                hole(g, (0.0145 * math.cos(a), 0.0145 * math.sin(a), 0.8056), (0, 0, 1), 0.0022, lvl=2)


RX_ = 0.0415                      # gövde yarı eni


# 九八式 (SS18, TTT 9: gövdenin üstünde): birim karede (sağa u, yukarı v) kazınmış çizgiler
JI = ([[(-0.40, 0.20), (0.16, 0.24), (0.14, -0.28), (0.22, -0.40), (0.42, -0.40), (0.46, -0.20)], [(-0.08, 0.46), (-0.10, 0.10), (-0.20, -0.20), (-0.44, -0.44)]],
      [[(-0.12, 0.30), (-0.18, 0.00), (-0.44, -0.38)], [(0.04, 0.40), (0.12, 0.08), (0.24, -0.18), (0.46, -0.38)]],
      [[(-0.46, 0.18), (0.46, 0.24)], [(0.10, 0.48), (0.14, 0.12), (0.24, -0.20), (0.40, -0.44), (0.47, -0.22)], [(0.28, 0.46), (0.40, 0.36)],
       [(-0.38, -0.04), (0.06, -0.02)], [(-0.16, -0.03), (-0.16, -0.34)], [(-0.44, -0.40), (0.10, -0.30)]])


def glyphs(g, ytop):
    """Gövdenin üstündeki 九八式 (üst uç namluya): ince açık çizgiler, yüzeyin hemen üstünde."""
    for k, strokes in enumerate(JI):
        zc = -0.0770 - 0.0290 * k
        for st in strokes:
            bm = bmesh.new()
            P = [Vector((-u * 0.0235, zc + v * 0.0235)) for (u, v) in st]
            hw = 0.00115
            L = []
            for i, p in enumerate(P):
                d = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized()
                n = Vector((-d.y, d.x)) * (hw if i < len(P) - 1 else hw * 0.55)
                L.append((bm.verts.new((p.x + n.x, ytop + 0.0003, p.y + n.y)), bm.verts.new((p.x - n.x, ytop + 0.0003, p.y - n.y))))
            for (a, b), (c, d_) in zip(L, L[1:]):
                f = bm.faces.new((a, b, d_, c))
                f.normal_update()
                if f.normal.y < 0:
                    f.normal_flip()
            g.put(bm, GLYPH, STEEL, None, lvl=2)


def receiver(g):
    """Gövde (Pekin r1): namlu bileziği ve mandalı, dönel ön gövde, dört köşe gövde (yan cep, pencere, oval kabartma), üstte şarjör ağzı,
    arkada mandal ve kapak; sağda kurma kolu."""
    lathe(g, (0, 0, 0), 'z', [(0.0240, 0.8120), (0.0300, 0.8110), (0.0300, 0.7840), (0.0350, 0.7810), (0.0362, 0.7790), (0.0362, 0.7350), (0.0345, 0.7320), (0.0325, 0.7300),
                              (0.0325, 0.6720), (0.0362, 0.6690), (0.0370, 0.6100), (0.0440, 0.6080), (0.0455, 0.6050), (0.0455, 0.4650), (0.0440, 0.4610), (0.0425, 0.4600),
                              (0.0425, 0.3000)], D, STEEL, n=28)
    # Namlu bileziği mandalı (SS18: 'barrel bushing latch'): taban, pim, yukarı kıvrık dil
    box(Drop(g, (0, -1, 0)), (0, 0.0480, 0.5680), (0.030, 0.0120, 0.0560), D, STEEL, bev=0.002)
    for s in (-1, 1):
        box(Drop(g, (0, -1, 0)), (s * 0.0125, 0.0580, 0.5900), (0.0060, 0.0240, 0.0210), D, STEEL, bev=0.002, lvl=1)
    cyl(g, (0, 0.0600, 0.5900), 0.0068, 0.0340, 'x', SM, STEEL, n=12, lvl=1)
    for (z0, y0, z1, y1) in ((0.594, 0.0600, 0.568, 0.0640), (0.569, 0.0635, 0.5630, 0.0940)):
        bar(g, (0, y0, z0), (0, y1, z1), 0.0130, 0.0055, D, STEEL, up=(0, 1, 0.3), bev=0.001, lvl=1)
    # Dört köşe gövde
    box(g, (0, 0.0045, 0.2850), (0.0870, 0.1010, 0.0420), D, STEEL, bev=0.0035)
    box(Drop(g, (0, 0, 1), (0, 0, -1)), (0, 0.0022, 0.0280), (2 * RX_, 0.0955, 0.4720), D, STEEL, bev=0.0030)
    # Arka kapak: yuvarlatılmış
    prism(g, fillet_poly([(-RX_ - 0.002, -0.206), (RX_ + 0.002, -0.206), (RX_ - 0.004, -0.222), (-RX_ + 0.004, -0.222)], 0.008), -0.044, 0.0535, 'xz', D, STEEL, bev=0.003)
    with g.lvl(1):
        cyl(g, (0.0, 0.006, -0.2225), 0.0190, 0.006, 'z', SM, STEEL, n=18, bev=0.0015)
        # Emniyet kolu: arkada sağ üstte (SS18)
        cyl(g, (-RX_ - 0.003, 0.030, -0.170), 0.0105, 0.010, 'x', SM, STEEL, n=14, bev=0.001)
        lever(g, (-RX_ - 0.008, 0.030, -0.170), (-RX_ - 0.012, 0.043, -0.196), 0.0038, knob=0.0065)
    # Üst raylar ve şarjör ağzı (çerçeve)
    for s in (-1, 1):
        box(Drop(g, (0, -1, 0)), (s * 0.0352, 0.0545, 0.1435), (0.0110, 0.0150, 0.2520), D, STEEL, bev=0.002)
        for z in (0.045, 0.200):
            box(Drop(g, (-s, 0, 0)), (s * 0.0425, 0.0530, z), (0.0060, 0.0160, 0.0400), D, STEEL, bev=0.0015, lvl=1)
        # Yan cep: kabartma çerçeve
        with g.lvl(1):
            plate(Drop(g, (-s, 0, 0)), fillet_poly([(0.232, -0.030), (0.232, 0.036), (0.072, 0.036), (0.044, 0.004), (0.080, -0.030)], 0.010),
                  [fillet_poly([(0.226, -0.025), (0.226, 0.031), (0.075, 0.031), (0.050, 0.004), (0.082, -0.025)], 0.008)], s * (RX_ - 0.0005), s * (RX_ + 0.0018), 'zy', D, STEEL)
            # Oval kabartma
            prism(Drop(g, (-s, 0, 0)), [(0.098 + 0.024 * math.cos(2 * math.pi * k / 18), -0.004 + 0.015 * math.sin(2 * math.pi * k / 18)) for k in range(18)],
                  s * (RX_ - 0.0005), s * (RX_ + 0.0024), 'zy', D, STEEL, bev=0.0008)
    box(Drop(g, (0, -1, 0)), (0, 0.0545, 0.2660), (0.0600, 0.0150, 0.0110), D, STEEL, bev=0.002)
    box(Drop(g, (0, -1, 0)), (0, 0.0545, 0.0200), (0.0600, 0.0150, 0.0110), D, STEEL, bev=0.002)
    # Pencere (içinde sürgü ve pirinç parıltısı): sol yanda; sağda uzun kurma yarığı
    box(Drop(g, (-1, 0, 0)), (RX_ + 0.0004, 0.004, 0.1950), (0.0016, 0.0270, 0.0420), HOLE, STEEL, lvl=1)
    with g.lvl(1):
        cylp(g, (RX_ + 0.0002, 0.004, 0.1770), (RX_ + 0.0002, 0.004, 0.2130), 0.0045, BRASS_C, BRASS, n=8)
        prism(Drop(g, (0, -1, 0)), [(0.1720, 0.0185), (0.2180, 0.0185), (0.2180, 0.0215), (0.1720, 0.0215)], RX_ - 0.001, RX_ + 0.0050, 'zy', D, STEEL)
    box(Drop(g, (1, 0, 0)), (-RX_ - 0.0004, 0.017, 0.0450), (0.0016, 0.0115, 0.2500), HOLE, STEEL, lvl=1)
    # Kurma kolu: sağda, muylu kapağının önünden dışa (geri tepmede kapağa değmesin diye 0,135 m önde)
    box(g, (-RX_ - 0.0030, 0.017, 0.1350), (0.0100, 0.0150, 0.0300), SM, STEEL, bev=0.002, lvl=1)
    cylp(g, (-RX_ - 0.004, 0.017, 0.1350), (-0.150, 0.019, 0.1350), 0.0062, BRIGHT_C, BRIGHT, n=12, lvl=1)
    lathe(g, (0, 0.0188, 0.1350), 'x', [(0.0, -0.176), (0.0078, -0.1745), (0.0110, -0.169), (0.0118, -0.158), (0.0095, -0.147), (0.0062, -0.145)], BLACK_C, BLACK, n=16, lvl=1)
    # Şarjör mandalı: ağzın arkasında, geriye yatık dil (Pekin r1)
    cyl(g, (0, 0.0640, 0.0040), 0.0078, 0.0440, 'x', SM, STEEL, n=12, lvl=1)
    for s in (-1, 1):
        box(Drop(g, (0, -1, 0)), (s * 0.0165, 0.0580, 0.0030), (0.0080, 0.0220, 0.0220), D, STEEL, bev=0.002, lvl=1)
    bar(g, (0, 0.0660, 0.0020), (0, 0.0690, -0.0300), 0.0180, 0.0055, SM, STEEL, up=(0, 1, 0), bev=0.001, lvl=1)
    bar(g, (0, 0.0685, -0.0290), (0, 0.0990, -0.0620), 0.0180, 0.0045, SM, STEEL, up=(0, 1, 0), bev=0.001, lvl=1)
    # Arka üst kapak ve perçinleri
    box(Drop(g, (0, -1, 0)), (0, 0.0520, -0.1100), (0.0700, 0.0070, 0.1700), D, STEEL, bev=0.0025)
    glyphs(g, 0.0555)
    for s in (-1, 1):
        for z in (-0.045, -0.175):
            screw(g, (s * 0.027, 0.0555, z), (0, 1, 0), 0.0045, col=D, cls=STEEL)
        for (z, y) in ((-0.075, 0.020), (-0.150, 0.020), (0.255, -0.030)):
            screw(g, (s * RX_, y, z), (s, 0, 0), 0.0058, col=D, cls=STEEL)
    g.oil.append(((0.04, TY + BY, TZ + 0.20), 0.05))
    g.oil.append(((-0.05, TY + BY, TZ + 0.12), 0.05))


# ================================================================ nişangâh paralelkenarı
def linkage(g):
    ry, rz = R_PIN
    T = Vector((0.0, TY, TZ))
    C = Vector((CX, TY + OFF[0], TZ + OFF[1]))
    # 1) Kutu: sütunun tepesinde, namluya paralel (ön kulağı P1'de kola bağlı)
    lp0 = g.parallel(tuple(C))
    with g.part(lp0):
        with g.at(Tr(*C)):
            sight_box(g)
    # 2) Alt çubuk: C2 pimi çevresinde beşikle aynı açı
    C2 = Vector((0.1205, TY + OFF[0] * MID, TZ + OFF[1] * MID))
    lp1 = g.parallel(tuple(C2))
    with g.part(lp1):
        with g.at(Tr(*C2)):
            d = Vector((0, ry, rz)).normalized()
            L = Vector((0, ry, rz)).length
            for k in (0.0, L):
                p = d * k
                cyl(g, tuple(p), 0.0135, 0.0105, 'x', n=16, bev=0.0015)
            cylp(g, d * 0.010, d * (L - 0.010), 0.0062, n=12)
            with g.lvl(1):
                cylp(g, d * 0.050, d * 0.072, 0.0092, SM, STEEL, n=6)
                cylp(g, d * (L - 0.072), d * (L - 0.050), 0.0092, SM, STEEL, n=6)
                cylp(g, d * 0.072, d * 0.090, 0.0076, BRIGHT_C, BRIGHT, n=10, pat=P_THREAD)
    # 3) Eğik kol: kızaktaki pimden kutunun ön kulağına; açısı değişmez, B ile öteler
    B = Vector((0.1335, TY + ry, TZ + rz))
    P1 = Vector((0.1335, TY + ry + OFF[0], TZ + rz + OFF[1]))
    M = Vector((0.1335, TY + ry + OFF[0] * MID, TZ + rz + OFF[1] * MID))
    dch = Vector((0.0, math.sin(math.radians(135)), math.cos(math.radians(135))))     # pimin yolunun kirişi: yukarı arkaya
    la, lb = g.link(tuple(B + dch * FAR), tuple(B))
    with g.part(lb):
        eyebar(g, (B.y, B.z), (P1.y, P1.z), 0.1285, 0.1385, 0.0165, 0.0165, 0.019)
        # Ortada alt çubuğun pimi: kola kaynaklı göbek ve pim
        cyl(g, (0.1335, M.y, M.z), 0.0165, 0.0135, 'x', n=18, bev=0.0015)
        cyl(g, (0.1255, M.y, M.z), 0.0072, 0.030, 'x', SM, STEEL, n=12)
        nut(g, (0.1405, M.y, M.z), (1, 0, 0), 0.013, col=SM, cls=STEEL, lvl=1)
        nut(g, (0.1130, M.y, M.z), (-1, 0, 0), 0.012, col=SM, cls=STEEL, lvl=2)
        # Uç pimi: kutunun kulağından geçer
        cyl(g, (0.1530, P1.y, P1.z), 0.0072, 0.050, 'x', SM, STEEL, n=12)
        nut(g, (0.1770, P1.y, P1.z), (1, 0, 0), 0.013, col=SM, cls=STEEL, lvl=1)
        with g.lvl(1):
            # Kolun dış yüzünde takviye kaburgası
            a, b = B.lerp(P1, 0.14), B.lerp(P1, 0.50)
            bar(g, (0.1395, a.y, a.z), (0.1395, b.y, b.z), 0.0060, 0.0035, up=(1, 0, 0))
            a, b = B.lerp(P1, 0.70), B.lerp(P1, 0.88)
            bar(g, (0.1395, a.y, a.z), (0.1395, b.y, b.z), 0.0060, 0.0035, up=(1, 0, 0))
    # Gizli işaret (oyun 'la' düğümünü de ister): B'nin yolunun kirişine dik ~9,7 cm'lik doğru üzerinde kayar, hep sol yan levhanın içinde
    m = Vector(((XL0 + XL1) / 2, 0.797, -0.153))
    with g.part(la):
        box(g, tuple(m), (0.003, 0.003, 0.003), STEEL_C, STEEL)


def sight_box(g):
    """Hesaplayıcı nişangâhın taşıyıcısı (Pekin b3): uzun kutu, önde göz, üstte iki sıkma saplaması, altta pencereli çark kutusu ve küçük el
    çarkı, dış yanda teleskop çubuk, arkada tambur. Yerel z ileri, C sıfırda."""
    ry, rz = R_PIN
    # Tambur (eksende) ve gövdeye boyun
    lathe(g, (0, 0, 0), 'x', [(0.0, -0.0225), (0.024, -0.0225), (0.0265, -0.020), (0.0265, 0.018), (0.0365, 0.019), (0.0385, 0.0205), (0.0385, 0.0245), (0.036, 0.026), (0.0, 0.026)][:9],
          SGT, BLACK, n=22)
    box(g, (0, 0.006, 0.040), (0.036, 0.048, 0.050), SGT, BLACK, bev=0.003)
    # Gövde: arkada alçak, önde yüksek (alt kenarı kırık)
    prism(g, [(0.046, 0.040), (0.278, 0.046), (0.278, -0.018), (0.236, -0.024), (0.140, -0.024), (0.128, -0.016), (0.046, -0.014)], -0.024, 0.024, 'zy', SGT, BLACK, bev=0.003)
    box(g, (0, 0.047, 0.162), (0.030, 0.006, 0.225), SGT, BLACK, bev=0.0015)
    # Ön kulak: iki kademe, göz P1'de
    box(g, (0, 0.016, 0.288), (0.038, 0.048, 0.024), SGT, BLACK, bev=0.003)
    plate(g, hulln([(rz, ry, 0.0165), (0.294, 0.030, 0.012), (0.294, 0.004, 0.012)], 18), [], -0.012, 0.004, 'zy', SGT, BLACK, bev=0.002)
    # Üstte iki sıkma pabucu ve saplama
    for z in (0.246, 0.100):
        box(g, (0, 0.056, z), (0.040, 0.013, 0.052), SGT, BLACK, bev=0.002)
        with g.lvl(1):
            cyl(g, (0, 0.074, z + 0.004), 0.0035, 0.026, 'y', BRIGHT_C, BRIGHT, n=8, pat=P_THREAD)
            cyl(g, (0, 0.069, z + 0.004), 0.0085, 0.0055, 'y', SM, STEEL, n=12, pat=P_KNURL)
    # Alttaki çark kutusu: pencere, yan vidalar, düşey milde küçük el çarkı ve sarkık tutamak
    box(g, (0.002, -0.047, 0.184), (0.044, 0.052, 0.120), SGT, BLACK, bev=0.003)
    for s in (-1, 1):
        plate(Drop(g, (-s, 0, 0)), rrect(0.138, -0.062, 0.224, -0.031, 0.004), [rrect(0.143, -0.057, 0.219, -0.036, 0.003)], 0.002 + s * 0.0215, 0.002 + s * 0.0245, 'zy', SGT, BLACK,
              lvl=1)
        box(Drop(g, (-s, 0, 0)), (0.002 + s * 0.0221, -0.0465, 0.181), (0.0012, 0.0200, 0.0750), GLASS_C, GLASS, lvl=1)
    for z in (0.1235, 0.2445):
        for x in (-0.012, 0.016):
            knob(g, (x, -0.050, z), (0, 0, 1 if z > 0.2 else -1), 0.0075, 0.006, SGT, BLACK, lvl=1)
    cyl(g, (0.002, -0.080, 0.206), 0.0065, 0.018, 'y', SM, STEEL, n=10, lvl=1)
    lathe(g, (0.002, 0, 0.206), 'y', [(0.0, -0.097), (0.012, -0.097), (0.014, -0.0965), (0.030, -0.0955), (0.0355, -0.0975), (0.0380, -0.0945), (0.0380, -0.0885), (0.0355, -0.0860),
                                      (0.030, -0.0880), (0.012, -0.0865), (0.0, -0.0865)], SGT, BLACK, n=20, lvl=1)
    lathe(g, (0.002, 0, 0.236), 'y', [(0.0042, -0.095), (0.0042, -0.101), (0.0062, -0.103), (0.0078, -0.118), (0.0060, -0.127), (0.0, -0.129)], BLACK_C, BLACK, n=12, lvl=1)
    # Dış yanda teleskop çubuk ve pencereli kıskacı
    A, B_ = Vector((0.036, 0.0055, 0.036)), Vector((0.036, 0.022, 0.176))
    cylp(g, A, B_, 0.0062, SM, STEEL, n=12, lvl=1)
    cylp(g, A.lerp(B_, 0.50), B_, 0.0082, SGT, BLACK, n=14, lvl=1)
    q = A.lerp(B_, 0.62)
    box(g, (0.0345, q.y, q.z), (0.022, 0.026, 0.038), SGT, BLACK, bev=0.002, lvl=1)
    with g.lvl(1):
        for dy in (-0.004, 0.004):
            box(Drop(g, (-1, 0, 0)), (0.0459, q.y + dy, q.z), (0.0012, 0.0035, 0.024), HOLE, STEEL)
        # Yuvarlak kapak
        cyl(g, (0.0245, 0.016, 0.222), 0.0135, 0.003, 'x', SGT, BLACK, n=18, bev=0.0008)
        # Açık V nişangâh (TTT 9): kutunun üst arka ucunda gez, önde arpacık
        for s in (-1, 1):
            hexa(g, [(s * 0.0015, 0.052, 0.060), (s * 0.0100, 0.052, 0.060), (s * 0.0100, 0.052, 0.063), (s * 0.0015, 0.052, 0.063),
                     (s * 0.0060, 0.066, 0.060), (s * 0.0100, 0.066, 0.060), (s * 0.0100, 0.066, 0.063), (s * 0.0060, 0.066, 0.063)], SM, STEEL)
        cylp(g, (0, 0.062, 0.272), (0, 0.082, 0.272), 0.0018, SM, STEEL, n=6)
    g.oil.append((tuple(g.world((0, 0, 0))), 0.03))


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
    """src dokularının değerini region içindeki öbür dokulara halka halka, komşu ortalamasıyla yayar (aa120)."""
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
    """Gizli dokunun ortam gölgesi (aa120): başka parçanın altında kalan yüz pişirmede kara çıkar, orta ve uzak görünüşte üstteki
    ince parça çökünce açığa çıkar; parça yokmuş gibi doldurulur."""
    hid = cover & (((AOS < 0.06) & (AO < 0.12)) | ((AOS < 0.14) & (AO < 0.02)))     # AOS 32 örnek: 1/32'lik gürültü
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


def mend_normals(G):
    """Pişen kenar normali birkaç ince şeritte yüzeyin arkasına bakıyor (Bevel düğümü üst üste binen yüzlerde şaşıyor; şarjör kaburgası
    siyah çizgi gibi görünüyordu): arkaya bakanlar düzlenir, 53 dereceden çok yatanlar 53 dereceye kısılır. Harita ve kenar maskesi
    koşucunun kendi dizileridir, yerinde değişir."""
    np = _np()
    NT, ed = G.get('NT'), G.get('edge')
    if NT is None:
        return
    z = NT[..., 2]
    bad, steep = z < 0.2, (z >= 0.2) & (z < 0.6)
    k = 0.8 / np.maximum(np.hypot(NT[..., 0], NT[..., 1])[steep], 1e-4)
    NT[steep] = np.stack([NT[..., 0][steep] * k, NT[..., 1][steep] * k, np.full(k.shape, 0.6, np.float32)], -1)
    NT[bad] = (0, 0, 1)
    if ed is not None:
        ed[bad] = 0
    print('NORMAL ONARIM', int(bad.sum()), int(steep.sum()), flush=True)


def paint(P):
    """Boyadan önce: gizli dokuların ortam gölgesi; elle tutulan ve oturulan yerlerde incelen boya; namlu boyunca ve ağız freninde is;
    şarjör kaburgalarında, sürgü yarığında ve ağızda sürtünme parlaması; tekerlek kollarında boyası kalkmış ahşap, çember kenarında çamur,
    demir çemberde pas ve yerde sürtünme; pabuçlarda ve ayak uçlarında çamur, bacakların üstünde bot izi; pim ve somunlarda pas; brandada
    katlama izi ve yağ; sandıkta el kiri; kovan ağzında is; dökümde ince pütür; koşucunun dikey akıntısının yarısı geri alınır."""
    np = _np()
    unhide_ao(P.AO, P.AOS, P.cover)
    mend_normals(sys._getframe(1).f_globals)
    f0, cv = P.fbm, P.cover

    def fbm_(a, b, c, o):
        """Gürültü yalnız dolu dokuda (3 kat hızlı)."""
        out = np.zeros(cv.shape, np.float32)
        out[cv] = f0(*(np.broadcast_to(np.asarray(t, np.float32), cv.shape)[cv] for t in (a, b, c)), o)
        return out
    P.fbm = fbm_
    x, y, z = P.x, P.y, P.z
    cov, K = P.cover, P.K
    C = P.C
    lin = P.lin_hex
    near = lambda h: np.all(np.abs(C - lin(h)) < 0.0004, axis=-1)
    one = np.ones((1, 1, 3), np.float32)
    # delikler ve namlunun içi: çelik sınıfı rengi griye çekip parlatıyor, toz da örtüyor; tozlanmayan kadran sınıfı koyu bırakır
    dark = cov & near(HOLE) & (P.cls == K.STEEL)
    bore = cov & (P.pid == P.PID['recoil']) & (z - TZ > 1.73) & (z - TZ < 1.7984) & (np.hypot(x, y - (TY + BY)) < 0.01045)
    dark |= bore
    P.cls[dark] = K.DIAL
    base, yaw_, pit, rec = (cov & (P.pid == P.PID[k]) for k in ('base', 'yaw', 'pitch', 'recoil'))
    pnt = cov & (P.cls == K.PAINT)

    def blend(m, col, a):
        """m maskesinde renge a oranında karışım (a dizi ya da sayı)."""
        nonlocal C
        a = np.broadcast_to(np.asarray(a, np.float32), x.shape)
        C = np.where(m[..., None], P.mix(C, col, a[..., None] * one), C)

    def loc(M):
        """Mutlak (dinlenme) koordinattan M'nin yereline."""
        Mi = M.inverted()
        return [Mi[i][0] * x + Mi[i][1] * y + Mi[i][2] * z + Mi[i][3] for i in range(3)]

    # Koşucunun toz payı (toplar.py ile aynı): 'over' ile sürülen renk tozun altında kaybolmaz
    up = np.clip((P.ny - 0.25) / 0.6, 0, 1)
    side = 1 - np.clip((np.abs(P.ny) - 0.35) / 0.35, 0, 1)
    dn = P.fbm(x * 2.3 + 3.3, y * 2.3, z * 2.3 + 9.1, 3)
    stk2 = P.fbm(x * 8 + 1.0, y * 0.4 + 3.0, z * 8 + 2.0, 3)
    dA = np.clip(0.6 * up ** 1.3 * (0.3 + 0.7 * dn) * (0.65 + 0.35 * np.clip((0.92 - P.AOS) / 0.5, 0, 1))
                 + 0.55 * np.clip(1 - y / 1.1, 0, 1) ** 1.6 * (0.4 + 0.6 * P.fbm(x * 3.1 + 2, y * 3.1, z * 3.1 + 5, 3))
                 + 0.125 * side * np.clip((stk2 - 0.58) / 0.2, 0, 1), 0, 0.88) * WEAR * np.where(P.cls == K.WOOD, 0.55, 1.0)
    dA = np.clip(dA, 0, 0.8).astype(np.float32)[..., None]
    DD = lin(DUST) * (0.82 + 0.36 * P.n2)[..., None]

    def over(m, col, a):
        """m maskesinde, koşucunun tozundan sonra a oranında görünecek renk."""
        nonlocal C
        a = np.broadcast_to(np.asarray(a, np.float32), x.shape)[..., None]
        est = C * (1 - dA) + DD * dA
        new = np.clip((est * (1 - a) + col * a - DD * dA) / (1 - dA), 0.0015, 1)
        C = np.where(m[..., None], new, C)

    hand = cov & near(HAND)
    whl = cov & near(WHC)
    mags = cov & near(MAGC)
    tyre = cov & near(TYRE)

    # 0. ahşap: koşucu tahta aralığını dünya ekseninde çiziyor; eğik sırıkta, kabzada ve dönük sandığın üstünde çapraz kesik çizgi olur.
    #    Oralarda geri alınır (renk çarpanı ve oluk), sandığın üstünde kendi ekseninde yeniden çizilir
    wd = cov & (P.cls == K.WOOD)
    flat_ = wd & (np.abs(P.ny) >= 0.6)
    gp = wd & (np.mod(np.where(np.abs(P.ny) < 0.6, y, z), 0.12) < 0.006) & (flat_ | near(POLE) | near(WOODG))
    kg = 0.35 * np.clip((P.n1 - 0.4) / 0.3, 0, 1)
    C = np.where(gp[..., None], C * ((0.95 * (1 - kg) + 1.1 * kg) / (0.475 * (1 - kg) + 1.1 * kg))[..., None], C)
    P.H = P.H + 0.003 * gp
    for M in CRATES:
        lx, ly, lz = loc(M)
        top_ = flat_ & near(CRATE) & (np.abs(lx) < 0.222) & (np.abs(lz) < 0.170) & (ly > 0.286) & (ly < 0.306)
        ln = top_ & (np.abs(np.abs(lz) - 0.056) < 0.0026)
        C = np.where(ln[..., None], C * 0.45, C)
        P.H = P.H - 0.003 * ln

    # 1. elle ve botla aşınan boya: kabartılı yerde çelik, çevresinde açılmış boya; ter ve yağ parlaklığı
    w1 = np.clip((P.fbm(x * 26, y * 26, z * 26, 3) - 0.42) / 0.16, 0, 1)
    seat = hand & (y > 0.575) & (y < 0.60) & (z < -0.80)
    hand = hand & ~seat
    if hand.any():
        # elin parlattığı boya koyulaşır (ter), topaklar hâlinde çeliğe iner; geçişte astar kahvesi
        w2 = np.clip((P.fbm(x * 21 + 6, y * 21, z * 21, 3) - 0.50) / 0.07, 0, 1) * np.clip((P.AOS - 0.55) / 0.3, 0, 1)
        blend(hand, C * 0.86, 0.35 + 0.5 * w1)
        blend(hand, lin(PRIMER), 0.55 * np.clip(w2 * 3, 0, 1) * (1 - np.clip(w2 * 1.6 - 0.6, 0, 1)))
        over(hand & (w2 > 0.35), lin(0x6A6966) * (0.75 + 0.5 * P.hi)[..., None], 0.80 * np.clip(w2 * 1.6 - 0.6, 0, 1))
        P.GL = P.GL + hand * (0.08 + 0.24 * w2)
    # oturak: oturulan yerde boya incelip çeliğe iner (kenarında astar), çevresinde yalnız küçük pullar; delik ağızları ve kıvrık kenar parlak
    if seat.any():
        d = np.hypot(x - 0.247, (z + 1.035) * 1.15)
        sit = np.clip(1.15 - d / 0.125, 0, 1)
        wn = P.fbm(x * 34 + 2, y * 34, z * 34 + 5, 3)
        wf = np.clip((P.fbm(x * 95 + 7, y * 95, z * 95, 2) - 0.64) / 0.05, 0, 1) * np.clip((P.fbm(x * 9 + 3, y * 9, z * 9 + 8, 2) - 0.44) / 0.14, 0, 1)
        a_ = np.clip((sit * 0.95 + (wn - 0.5) * 1.1 - 0.42) / 0.16, 0, 1)
        over(seat, lin(0x6B5B3D) * (0.85 + 0.3 * P.hi)[..., None], 0.55 * np.clip(sit * 1.4, 0, 1))
        over(seat, lin(PRIMER), 0.62 * np.clip(a_ * 3, 0, 1) * (1 - np.clip(a_ * 1.7 - 0.6, 0, 1)))
        over(seat, lin(0x74736E) * (0.78 + 0.45 * P.hi)[..., None], 0.80 * np.clip(a_ * 1.7 - 0.6, 0, 1))
        over(seat, lin(PRIMER) * 0.9, 0.50 * wf * (1 - np.clip(a_ * 2, 0, 1)))
        rim_ = seat & (np.abs(np.hypot(x - 0.247, z + 0.862) - 0.268) < 0.018)
        over(rim_, lin(0x74736E), 0.45 * np.clip((wn - 0.44) / 0.12, 0, 1))
        P.GL = P.GL + seat * (0.08 + 0.20 * np.clip(a_, 0, 1))
    # ahşap kabza: elin koyulttuğu orta, açılmış uçlar
    grip = cov & near(WOODG)
    if grip.any():
        blend(grip, C * 1.35, 0.55 * w1)
        P.GL = P.GL + 0.22 * grip

    # 2. silah: is ağızdan geriye söner, gaz bloğunda ikinci is; ağız freninin yüzünde kül
    s = z - TZ
    rr = np.hypot(x, y - (TY + BY))
    brl = rec & (s > 0.86)
    if brl.any():
        sa = np.clip(1 - (1.80 - s) / 0.42, 0, 1) ** 1.6 * (0.6 + 0.4 * P.fbm(x * 18, y * 18, z * 5, 3))
        blend(brl, lin(0x15130F), 0.72 * sa)
        ash = brl & (s > 1.70) & (P.nz > 0.6)
        blend(ash, lin(0x4B463C), 0.45 * P.fbm(x * 60, y * 60, z * 60, 2))
        gz = np.clip(1 - np.abs(s - 1.255) / 0.05, 0, 1) * (0.5 + 0.5 * P.n2)
        blend(brl & (y < TY - 0.015), lin(0x17140F), 0.55 * gz)
        # ısınan namluda mavi-kahve menevişi, boyunca hafif
        hot = brl & (rr < 0.03) & (s > 1.28) & (s < 1.70)
        blend(hot, lin(0x33302C), 0.35 * P.fbm(x * 4, y * 4, z * 5, 2))
    # ağız freninin diski: ağızdan dışa açılan kül halkası, dışında is
    dsk = rec & (s > 1.755) & (P.nz > 0.6)
    if dsk.any():
        over(dsk, lin(0x6B6255), 0.55 * np.clip(1 - np.abs(rr - 0.024) / 0.012, 0, 1) * (0.4 + 0.8 * P.fbm(x * 90, y * 90, z * 90, 2)))
        over(dsk, lin(0x15120E), 0.6 * np.clip((rr - 0.034) / 0.010, 0, 1) * (0.5 + 0.6 * P.n2))
    # silahın yüzünde parlamış kenarlar ve silme izleri (boyuna)
    gunst = rec & (P.cls == K.STEEL) & ~mags
    if gunst.any():
        # mavi kaplama yer yer kahveye dönmüş (ince pas ve yağ)
        pat_ = np.clip((P.fbm(x * 6 + 1, y * 6 + 4, z * 6, 3) - 0.47) / 0.16, 0, 1)
        blend(gunst, lin(0x3B2F25), 0.42 * pat_)
        lng = np.clip((P.fbm(x * 70 + 3, y * 70, z * 5, 3) - 0.56) / 0.12, 0, 1)
        blend(gunst, lin(0x6E7378), 0.22 * lng)
        P.GL = P.GL + 0.10 * gunst * lng
        slot = rec & (x < -0.040) & (x > -0.0475) & (np.abs(y - (TY + BY + 0.017)) < 0.016) & (s > -0.10) & (s < 0.19)
        blend(slot & (np.abs(y - (TY + BY + 0.017)) > 0.006), lin(0x8A8E92), 0.45 * w1)

    # 3. şarjörler: kaburga sırtları ve kenarlar sürtünmeden parlak, ağza yakın boyuna çizik, dipte el teri lekesi
    for M in MAGS:
        lx, ly, lz = loc(M)
        m = mags & (np.abs(lx) < 0.034) & (ly > -0.02) & (ly < 0.49) & (np.abs(lz - ly * ly / (2 * MAG_R)) < 0.13)
        if not m.any():
            continue
        rib = m & (np.abs(lx) > 0.0283)
        blend(rib, lin(0x77787A) * (0.8 + 0.4 * P.hi)[..., None], 0.40 * np.clip((P.fbm(x * 16, y * 11, z * 40, 3) - 0.47) / 0.14, 0, 1))
        P.GL = P.GL + 0.14 * rib
        blend(m, lin(0x3D3025), 0.38 * np.clip((P.fbm(x * 5 + 2, y * 5 + 7, z * 5, 3) - 0.46) / 0.16, 0, 1))
        sc = np.clip((P.fbm(lx * 9, ly * 3, lz * 95, 2) - 0.58) / 0.08, 0, 1) * np.clip(1 - (ly - 0.02) / 0.22, 0, 1)
        blend(m & ~rib, lin(0x7C8186), 0.5 * sc)
        st = np.clip((P.fbm(x * 9 + 4, y * 9, z * 9, 3) - 0.52) / 0.12, 0, 1)
        blend(m & ~rib, lin(0x4A3B2C), 0.30 * st)
        if lx[m].size and float(np.median(y[m])) < 0.2:
            # yerdeki yedekler: brandaya yatık, toz ince
            over(m, lin(MAGC) * (0.85 + 0.3 * P.hi)[..., None], 0.62)
            over(rib, lin(0x6F6E6B), 0.35 * np.clip((P.fbm(x * 16, y * 16, z * 16, 3) - 0.44) / 0.14, 0, 1))

    # 4. tekerlekler: kollarda boyuna kalkmış boya (altında kuru ahşap), çemberin kenarında çamur ve toz, demir çemberde pas ve cila
    for M in WHEELS:
        lx, ly, lz = loc(M)
        r = np.hypot(lx, ly)
        m = whl & (r < 0.46) & (np.abs(lz) < 0.09)
        if not m.any():
            continue
        a = np.arctan2(ly, lx) - 0.314
        k = np.round(a / (math.pi / 5)) * (math.pi / 5)
        dl = np.sin(a - k) * r
        spoke = m & (r > 0.115) & (r < 0.372) & (np.abs(dl) < 0.024)
        gr = P.fbm(r * 6 + k * 3.7, dl * 130, lz * 130, 3)
        chip = np.clip((gr + 0.10 * P.n2 - 0.60) / 0.05, 0, 1)
        over(spoke, lin(0x7E6640) * (0.70 + 0.6 * P.fbm(r * 4, dl * 260, lz * 260, 2))[..., None], 0.85 * chip)
        over(spoke, lin(0x65573A), 0.45 * np.clip((P.fbm(r * 3 + k, dl * 30, lz * 30, 3) - 0.50) / 0.12, 0, 1) * (1 - chip))
        P.H = P.H - 0.00025 * spoke * chip
        rimw = m & (r > 0.375)
        gr2 = np.clip((P.fbm(np.arctan2(ly, lx) * 7, r * 60, lz * 60, 3) - 0.60) / 0.06, 0, 1)
        blend(rimw, lin(0x927A52), 0.7 * gr2)
        mudr = np.clip((r - 0.372) / 0.055, 0, 1) * (0.25 + 0.75 * np.clip((P.fbm(x * 9, y * 9, z * 9, 3) - 0.40) / 0.2, 0, 1))
        over(rimw, lin(0x55432E) * (0.85 + 0.4 * P.hi)[..., None], 0.78 * np.clip(mudr * 1.2, 0, 1))
        # ek yerleri: jantın beş parçası (ref: ahşap ispitler)
        seam = rimw & (np.abs(np.sin((np.arctan2(ly, lx) - 0.05) * 2.5)) * r / 2.5 * 1.0 < 0.0016)
        blend(seam, lin(0x1E1810), 0.7)
        hub = m & (r < 0.045) & (lz > 0.05)
        blend(hub, lin(0x3A3327), 0.45 * P.n2)
    if tyre.any():
        rs = P.fbm(x * 14, y * 14, z * 14, 3)
        blend(tyre, lin(RUST) * (0.8 + 0.5 * P.hi)[..., None], 0.35 + 0.45 * np.clip((rs - 0.4) / 0.25, 0, 1))
        blend(tyre, lin(0x8B8780), 0.45 * np.clip((P.fbm(x * 30 + 7, y * 30, z * 30, 2) - 0.52) / 0.1, 0, 1))
        blend(tyre, lin(MUD), 0.45 * np.clip((P.fbm(x * 7 + 1, y * 7, z * 7 + 4, 3) - 0.48) / 0.12, 0, 1))

    # 5. çamur ve toz: pabuçlar, kriko ayağı, bacakların ucu ve altı; bacağın üstünde bot sürtmesi
    rad = np.hypot(x, z)
    ang = np.arctan2(x, z)
    legs = base & (rad > 0.24) & (rad < 1.62) & (y < 0.30) & ~whl & ~tyre
    dleg = np.full_like(x, 9.0)
    for a0 in (0.0, math.radians(LEG), -math.radians(LEG)):
        dl = np.abs(np.sin(ang - a0)) * rad
        dleg = np.where(np.cos(ang - a0) > 0, np.minimum(dleg, dl), dleg)
    # yalnız bacağın kendi parçaları: ayağın yanındaki branda, şarjör, kovan ve sandık da maskeye girip sert sınırla boyanıyordu
    legs &= (dleg < 0.20) & ((P.cls == K.PAINT) | (P.cls == K.STEEL) | (P.cls == K.BRIGHT)) & ~mags
    if legs.any():
        nm = P.fbm(x * 7 + 1, y * 7, z * 7 + 3, 3)
        end = np.clip((rad - 1.02) / 0.30, 0, 1)
        low = np.clip(1 - y / (0.05 + 0.10 * end), 0, 1)
        amt = np.clip(low * (0.55 + 0.9 * nm) + 0.45 * end * np.clip((nm - 0.42) / 0.14, 0, 1), 0, 0.92)
        blend(legs, lin(MUD) * (0.80 + 0.45 * P.hi)[..., None], amt)
        # taze çamur: ayak uçlarında ve pabuçlarda, benekli sınırla; tozun üstünde koyu kalır
        nz_ = P.fbm(x * 16 + 3, y * 16, z * 16 + 8, 3)
        wet = np.clip((low * (0.35 + 0.65 * end) + 0.55 * end + 0.9 * (nz_ - 0.5) - 0.42) / 0.22, 0, 1)
        over(legs, lin(0x4E3D2A) * (0.80 + 0.45 * P.hi)[..., None], 0.80 * wet)
        P.H = P.H + 0.0009 * legs * wet * P.n2
        P.H = P.H + 0.0006 * legs * (amt > 0.45) * P.n2
        P.GL = P.GL - 0.10 * legs * amt
        dry = np.clip((P.fbm(x * 5 + 8, y * 5, z * 5, 3) - 0.46) / 0.14, 0, 1) * (0.30 + 0.35 * end)
        blend(legs & (y > 0.03), lin(DUST) * (0.85 + 0.3 * P.hi)[..., None], 0.7 * dry * (1 - amt))
        boot = legs & (P.ny > 0.7) & (rad > 0.44) & (rad < 1.10) & (dleg < 0.045)
        bw = np.clip((P.fbm(x * 44, y * 44, z * 44, 3) - 0.53) / 0.05, 0, 1) * np.clip((P.fbm(x * 6 + 4, y * 6, z * 6 + 1, 2) - 0.36) / 0.16, 0, 1)
        over(boot, lin(PRIMER), 0.5 * np.clip(bw * 3, 0, 1))
        over(boot, lin(0x66645F) * (0.75 + 0.5 * P.hi)[..., None], 0.62 * np.clip(bw * 2 - 1, 0, 1))
        P.GL = P.GL + 0.15 * boot * bw
    plate_ = base & (rad < 0.24) & (y < 0.30)
    if plate_.any():
        nm = P.fbm(x * 9 + 2, y * 9, z * 9 + 1, 3)
        blend(plate_, lin(MUD) * (0.85 + 0.35 * P.hi)[..., None], np.clip(1 - (y - 0.03) / 0.13, 0, 1) * (0.25 + 0.75 * nm))
        # yağmurun yıkadığı dik şeritler: tozun altından taze boya; altta sıçramış çamur
        ws = np.clip((P.fbm(x * 11 + 2, y * 0.5, z * 11 + 6, 3) - 0.48) / 0.12, 0, 1) * side
        over(plate_, lin(0x4E3D2A), 0.65 * np.clip((0.17 - y) / 0.13 + 1.4 * (P.fbm(x * 18, y * 18, z * 18 + 3, 3) - 0.5), 0, 1))
        top = plate_ & (P.ny > 0.6) & (y > 0.15)
        blend(top, lin(DUST), 0.45 * (0.4 + 0.8 * nm))

    # konik gövde ve tabla: tozun içinde yıkanmış koyu şeritler ve yağlı döner halka
    cone = pnt & (rad < 0.26) & (y > 0.13) & (y < 0.70)
    if cone.any():
        ws = np.clip((P.fbm(x * 12 + 2, y * 0.45, z * 12 + 6, 3) - 0.46) / 0.13, 0, 1) * side
        over(cone, lin(0x5C4D33), 0.62 * ws)
        rg = np.clip(1 - np.abs(y - 0.655) / 0.022, 0, 1) * side
        over(cone & (rad > 0.17), lin(0x30281B), 0.75 * rg * (0.35 + 0.9 * P.fbm(x * 14, y * 14, z * 14 + 2, 3)))
        P.GL = P.GL + 0.18 * cone * rg
        # halkadan aşağı sızan yağ: birkaç dar akıntı
        run = np.clip((P.fbm(x * 34 + 9, y * 0.8, z * 34 + 2, 2) - 0.66) / 0.05, 0, 1) * np.clip((y - 0.30) / 0.30, 0, 1) * side
        over(cone & (y < 0.645), lin(0x33291B), 0.60 * run)
        P.GL = P.GL + 0.15 * cone * run
    # beşik, kollar, silindirler: güneşin ağarttığı üst yüzler, yağmurun yıkadığı dik yüzler, kaynak ve cıvata diplerinde kir
    upp = pnt & ~cone & ~hand & ~whl & (y > 0.30)
    if upp.any():
        f1 = P.fbm(x * 4.5 + 3, y * 4.5, z * 4.5 + 7, 3)
        over(upp, lin(0x9A8A66), 0.38 * up * np.clip((f1 - 0.42) / 0.16, 0, 1))
        over(upp, lin(0x64553A), 0.40 * side * np.clip((P.fbm(x * 15 + 4, y * 0.9, z * 15 + 1, 3) - 0.50) / 0.12, 0, 1))
        over(upp, lin(0x3D3222), 0.45 * np.clip((0.80 - P.AOS) / 0.45, 0, 1) * (0.4 + 0.8 * P.fbm(x * 30, y * 30, z * 30, 2)))
    # dingil muyluları: gresli çelik, gresin sıyrıldığı yerde parlak
    stub = base & (P.cls == K.STEEL) & (np.abs(x) > 0.372) & (np.abs(x) < 0.50) & (y > 0.50) & (rad < 0.62)
    if stub.any():
        gs = np.clip((P.fbm(x * 30, y * 12, z * 12, 3) - 0.38) / 0.16, 0, 1)
        over(stub, lin(0x2A2419), 0.25 + 0.65 * gs)
        P.GL = P.GL + stub * (0.22 - 0.10 * gs)

    # 6. pas: kök pimleri, destek kulakları, kriko, dingil yayları; dik yüzde kısa akıntı
    rust = np.zeros_like(x)
    P_R = [(0.232, 0.214, 0.075), (0.232, 0.520, 0.045), (0.425, 0.285, 0.045)]
    for a0 in (0.0, math.radians(LEG), -math.radians(LEG)):
        for (r0, y0, h) in P_R:
            d = np.sqrt((x - r0 * math.sin(a0)) ** 2 + (z - r0 * math.cos(a0)) ** 2 + (y - y0) ** 2)
            rust = np.maximum(rust, base * np.clip(1 - d / h, 0, 1) ** 1.1 * 0.75)
            dh = np.hypot(x - r0 * math.sin(a0), z - r0 * math.cos(a0))
            rust = np.maximum(rust, base * np.clip(1 - dh / 0.045, 0, 1) * np.clip(1 - (y0 - y) / 0.10, 0, 1) * (y < y0) * 0.45)
    spr = base & near(SPR)
    if spr.any():
        rs_ = np.hypot(y - 0.415, z - 0.172)
        back_ = spr & (rs_ > 0.0412)
        fl = np.clip((P.fbm(x * 40 + 3, y * 26, z * 26 + 4, 3) - 0.50) / 0.05, 0, 1)
        over(spr & ~back_, lin(0x2B2418), 0.60 * (0.5 + 0.7 * P.fbm(x * 30, y * 30, z * 30, 2)))
        over(back_, lin(PRIMER), 0.60 * np.clip(fl * 3, 0, 1) * (1 - np.clip(fl * 1.6 - 0.6, 0, 1)))
        over(back_, lin(0x5F5C57) * (0.75 + 0.5 * P.hi)[..., None], 0.78 * np.clip(fl * 1.6 - 0.6, 0, 1))
        P.GL = P.GL + 0.16 * (spr & ~back_)
        rust = np.maximum(rust, back_ * 0.40)
    rust = rust * np.clip((P.fbm(x * 24 + 2, y * 24, z * 24 + 5, 3) - 0.34) / 0.22, 0, 1.15)
    over(rust > 0.02, lin(RUST) * (0.7 + 0.5 * P.hi)[..., None], np.clip(rust, 0, 0.85))
    P.GL = P.GL - 0.12 * np.clip(rust, 0, 1)

    # 7. dişli yay: diş yüzü yağlı ve koyu, kızak rayı parlak
    pz, py = z - TZ, y - TY
    ra = np.hypot(pz, py)
    teeth = pit & (ra > ARC_R - 0.010) & (ra < ARC_R + 0.004) & (py < -0.05)
    blend(teeth, lin(0x2A261E), 0.45 * (0.4 + 0.6 * P.n2))
    P.GL = P.GL + 0.22 * teeth
    rimf = pit & (ra > ARC_R - 0.040) & (ra <= ARC_R - 0.010) & (py < -0.09)
    blend(rimf, C * 0.55, 0.7 * np.clip((P.fbm(x * 22, y * 22, z * 22, 3) - 0.42) / 0.2, 0, 1))
    # geri itme silindirleri: bileziğin arkasında kayan yağlı bant
    cylb = rec & (P.cls == K.PAINT) & (s > 0.52) & (s < 0.625)
    blend(cylb, lin(0x5E5A4C), 0.35)
    P.GL = P.GL + 0.25 * cylb

    # 8. branda, sandık, kayış
    can = base & (P.pat == P_WEAVE)              # renkle seçilemez: dokuma deseni rengi önceden değiştiriyor
    if can.any():
        lx, ly, lz = loc(SHEET[0])
        fold = np.minimum(np.abs(lx - 0.16), np.minimum(np.abs(lx + 0.16), np.abs(lz)))
        blend(can, C * 0.72, 0.7 * np.clip(1 - fold / 0.007, 0, 1))
        blend(can, C * 1.25, 0.5 * np.clip(1 - np.abs(fold - 0.012) / 0.008, 0, 1))
        P.H = P.H - 0.0008 * can * np.clip(1 - fold / 0.008, 0, 1)
        over(can, lin(0x3A3424), 0.40 * np.clip((P.fbm(x * 6 + 2, y, z * 6 + 9, 3) - 0.56) / 0.07, 0, 1))
        over(can, lin(MUD), 0.34 * np.clip((P.fbm(x * 4 + 5, y, z * 4 + 1, 3) - 0.50) / 0.10, 0, 1))
        over(can, lin(0x57503A), 0.45 * np.clip(1 - fold / 0.010, 0, 1))
        # sol kuyruğun pabucu brandanın köşesine basıyor: çevresinde dışa doğru sönen, benekli çamur
        fd = np.hypot(x - 1.42 * math.sin(math.radians(LEG)), z - 1.42 * math.cos(math.radians(LEG)))
        fa = np.clip(1 - (fd - 0.13) / 0.26, 0, 1) ** 0.8 * (0.35 + 1.1 * np.clip((P.fbm(x * 13 + 4, y, z * 13 + 2, 3) - 0.36) / 0.3, 0, 1))
        over(can, lin(0x4E3D2A), 0.85 * np.clip(fa, 0, 1))
        hem = np.minimum(0.49 - np.abs(lx), 0.40 - np.abs(lz))
        blend(can, C * 0.80, 0.6 * np.clip(1 - np.abs(hem - 0.028) / 0.003, 0, 1))
        blend(can, lin(DUST), 0.55 * np.clip(1 - hem / 0.05, 0, 1) * P.n2 * 1.4)
        # yatay ve yerde olduğu için en kalın tozu branda alıyor, boyadaki lekeler altında kalıyor: tozdan sonra gelen yağ katıyla da
        # koyulaşır (nemli toprak, el ve yağ lekesi, kat izi); parlaklığı geri alınır
        spot = np.clip((P.fbm(x * 7 + 2, y, z * 7 + 9, 3) - 0.53) / 0.09, 0, 1) * np.clip((P.fbm(x * 2.2 + 6, y, z * 2.2 + 3, 2) - 0.36) / 0.2, 0, 1)
        oily = np.clip(1 - np.hypot(lx - 0.33, lz - 0.17) / 0.20, 0, 1) ** 0.7 * np.clip((P.fbm(x * 11 + 1, y, z * 11 + 5, 3) - 0.42) / 0.16, 0, 1)
        dk_ = np.maximum.reduce([0.60 * np.clip(fa, 0, 1), 0.28 * spot, 0.50 * oily, 0.40 * np.clip(1 - fold / 0.006, 0, 1),
                                 0.30 * np.clip(1 - np.abs(hem - 0.028) / 0.003, 0, 1)]) * can
        P.OIL = np.maximum(P.OIL, dk_)
        P.GL = P.GL - 0.55 * dk_
    crt = base & near(CRATE)
    if crt.any():
        # dipte rutubet, köşede el kiri, tahtaların tonu ayrı
        brd = P.fbm(np.floor(y / 0.095) * 3.1 + 7, np.floor((x + z) / 0.6) * 1.7, y * 0, 1)
        blend(crt, C * 0.72, 0.8 * np.clip((brd - 0.45) / 0.3, 0, 1))
        over(crt, lin(0x4A4030), 0.75 * np.clip(1 - y / 0.09 + 0.9 * (P.fbm(x * 12, y * 5, z * 12, 3) - 0.5), 0, 1))
        over(crt, lin(0x5A4C36), 0.45 * np.clip((P.fbm(x * 8 + 1, y * 8, z * 8, 3) - 0.52) / 0.12, 0, 1))
    pol = base & near(POLE)
    if pol.any():
        blend(pol, lin(0x9A8052), 0.6 * np.clip((P.fbm(x * 5, y * 90, z * 40, 3) - 0.50) / 0.12, 0, 1))

    # 9. kovanlar: ağızda is, gövdede ısı lekesi
    br = base & (P.cls == K.BRASS)
    for (mx, my, mz) in MOUTHS:
        dd = np.sqrt((x - mx) ** 2 + (y - my) ** 2 + (z - mz) ** 2)
        m_ = br & (dd < 0.055)
        if m_.any():
            blend(m_, lin(0x1E1A14), 0.85 * np.clip(1 - dd / 0.028, 0, 1))
            blend(m_, lin(0x6B4A2E), 0.45 * np.clip(1 - np.abs(dd - 0.036) / 0.016, 0, 1))

    # 10. döküm yüzeyler: ince pütür (gövde konisi, bacak uçları, dişli kutusu); koşucunun dikey akıntısının yarısı geri alınır
    cast = pnt & ((base & (rad < 0.26)) | (yaw_ & (y < 0.78)))
    P.H = P.H + 0.00018 * cast * (P.fbm(x * 240, y * 240, z * 240, 2) - 0.5) * 2
    sd = 1 - np.clip((np.abs(P.ny) - 0.35) / 0.35, 0, 1)
    stk = P.fbm(x * 13 + 5.0, y * 0.55, z * 13, 3)
    dk = 0.26 * WEAR * sd * np.clip((stk - 0.47) / 0.22, 0, 1) * (pnt | (rec & (P.cls == K.STEEL)))
    C = C / (1 - 0.5 * dk)[..., None]
    C = np.where(dark[..., None], lin(0x0B0A09), C)
    P.GL = P.GL - 0.3 * dark
    P.C = C
