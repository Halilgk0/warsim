# Tip 88 (1928) 75 mm seyyar uçaksavar topu (Japon Kara Kuvvetleri, 八八式七糎野戦高射砲): ayrıntılı model (2026-12-19).
# Atış düzeni: tekerlekler sökülmüş, beş menteşeli kol ve kol uçlarında vidalı tesviye krikoları üstünde (ABD Ordusu fotoğrafı,
# Moskova Zafer Parkı, Buna 1942). Düzen JFA 1944'ten (Japanese Field Artillery: şekil 18-22, 107-109) ve fotoğraflardan (Sumatra 1948
# sağdan 0°, Yasukuni sağ ön, Moskova sağ arka, Iwo Jima, Attu); ölçüler, tahminler ve kaynaklar hava/cikti/aa75j/plan.md.
#   Taban: sekizgen perçinli gövde, beş kol (önde 0°, yanlarda ±60°, arkada ±148°; kriko eksenine 2,40 / 2,10 / 2,70 m), kol kökünde
#   dikey menteşe pimi, kol ucunda kaburgalı ayaklı açık vidalı kriko ve T kol, iki yanda tekerlek aks uçları; yerde açık sandık,
#   hazır fişekler, boş kovanlar, temizleme sırığı, tapa anahtarı.
#   Dönen kısım: tabla (oturak payandaları, dönüş pinyonu, kilit, su terazileri), konik sütun (sağda alçakta el deliği kapağı,
#   üstte 8 yarık), eyer, iki kafes yanak (dökme, cepli); muylular yanakların arka üst köşesinde, yükseliş pinyonlarının mili altta.
#   Sağda: büyük dikey dönüş el çarkı (çan dişli kutusu, tablaya inen tahrik mili), önde yelpaze levha ve yükseliş ibresi, yatay
#   sapma tamburu (önde tırtıllı dişli), altında yatay tapa ayar çarkı, üstte D biçimli halka yuvası (Yasukuni).
#   Solda: yükseliş el çarkı ve dişli kutusu, yelpaze levha ve ibre, dikey sapma tamburu (önde çatallı ayakta tırtıllı düğme), üstünde
#   rota açısı aleti. Arkada iki yanda delikli sac oturak.
#   Beşik: namlunun altında dar tekne (namlu üstünde durur; ceketin alt yanlarındaki kızak pabuçları yanların parlak üst yüzünde kayar),
#   yanlarda muylu kulakları, altta iki dişli yay, ortada fren silindiri (önden taşar; önünde D biçimli değişken geri tepme göstergesi),
#   iki yanda alçakta geri getiriciler (arka uçlarında seviye tapası kovanları), önde hava doldurma valfi; arkada derin beşik uzantısı
#   rayları (uçta göz, dışta kilit pimi; yürüyüşte namlu bunun üstüne çekilir). Kama halkası (köşeli, sol üstü yuvarlak; şekil 109)
#   pabuçlarıyla raylarda kayar, çenesi raylar arasına iner, üç mil ona bağlı. Namlu kama halkası dahil 3,315 m (44,2 kalibre); yatay
#   sürgülü kama sağa açılır.
# Somunlar: pulsuz somunlar yüzeye oturur (nut(); kitin hexnut'u pulsuz somunu pul kalınlığı kadar ayrık bırakıyor).
# Uzak görünüş: ince levhalar değdikleri yüzü atarak eklenir (Drop), kol kirişi başlıklarıyla tek gövde (lip_beam), sandık açık kutu
# (open_box): kapalı ince levha seyreltmede çöküp altındaki kara (AO) yüzü açıyordu (ilk pişirmede kol üstleri kapkaraydı).
# Yüzeyler (doku v2): bütün gövde boyalı (PAINT; Japon topçusunda silindirler, çubuklar ve yapı cıvataları da boyalı); dişliler,
# pimler, miller, kama, ateşleme düzeni STEEL; kızak yüzleri, piston milleri, kriko vidaları, namlu içi BRIGHT.
# Paralelkenar (yelpaze ibresini süren iki çubuk, iki yanda): arka kol muylunun ucunda (beşikle döner), ön kol yelpazenin göbeğinde
# (lp: beşikle aynı açıyla döner), çubuklar dönmeden öteler. Takımın bağlantısı (link) A çevresinde döndüğü için çubuk 'lb'de kurulur ve
# A çubuk doğrultusunda 100 m öteye konur: dönüş açısı binde birkaç radyana iner, çubuk B ile birlikte öteler (ön ucu en çok ~2 mm kayar).
# 'la' parçası yalnız çubuğun içinde gizli küçük bir küptür (görünmez; parça boş kalmasın diye).
import random
from toplar_kit import *

BOYA = 0x83724E        # Japon Kara Kuvvetleri topçu haki-kahvesi (tsuchi kusa iro; ABD istihbaratında "Japanese artillery brown");
                       # kaynaklar hava/cikti/aa75j/ref_ek/kaynak_ek.txt
PITCH = (0.0, 1.66, -0.50)
HB = 0.065             # namlu ekseni muylunun üstünde (Sumatra 1948 ve Yasukuni yan görünüşleri: 0,03–0,09)
TIP = (0.0, HB, 2.765)
ELEV = (0.0, 85.0)     # TM-E 30-480 ve JFA: 0…+85
BEVEL = 0.01
SOOT = 0.7
LOD_TRIS = (16000, 3000)
D = 0x2E3133           # koyu çelik (mekanizma)
DARK = 0x131415        # yarık, aralık
PROJ = 0x3B3E3A        # mermi gövdesi (boyası belgesiz: koyu)
FUZE = 0xA89A72        # Tip 89 saatli tapa (pirinç)

TY, TZ = PITCH[1], PITCH[2]
# Beşik (dar tekne; Sumatra, Yasukuni, Moskova fotoğrafları ve şekil 20): yanların iç/dış yüzü, dişli yaylar hemen dışta
CW0, CW1 = 0.084, 0.108
GX = CW1 + 0.018       # dişli yayların ortası
RC_Y, RC_R = -0.056, 0.031               # fren silindiri: ortada, geri getiricilerin üstünde (JFA s.103)
RP_X, RP_Y, RP_R = 0.054, -0.0955, 0.029 # geri getiriciler: iki yanda, altta
YT = -0.024            # beşik yanlarının üstü: namlu beşiğin üstünde durur, tam çapı görünür (Yasukuni, Sumatra)
# Kama halkası (JFA şekil 109; Sumatra ve Yasukuni yan görünüşleri): köşeli blok, sol üst köşesi büyük yuvarlak
XR, YTOP, YLEG = 0.15, 0.158, -0.104     # yarı genişlik, üst, bacak altı (bacaklar raylara pabuçla basar)
# Beşik uzantısı rayları (yürüyüşte namlu bunun üstüne çekilir): kesit ve arka uç
RAIL_T, RAIL_B, RAIL_Z = -0.12, -0.24, -1.12
LEGS = ((0.0, 2.40), (60.0, 2.10), (-60.0, 2.10), (148.0, 2.70), (-148.0, 2.70))
ROOT = 0.70            # kol menteşe pimi
# Yükseliş dişlisi: yay muylu merkezli (diş ucu R 0,435), pinyon 227,5°'de (0°'de yayın ön, 85°'de arka ucunda kavrar)
ARC_R, PIN_RAD, PIN_PHI = 0.435, 0.032, 227.5
# Paralelkenar: arka kol pimleri (muyluya göre) ve ön kol göbeği F (yelpaze göbeği); çubuklar x ±0,31 düzleminde
F_Z, F_Y = 0.13, 1.51
# (yarıçap, 0°'deki açı): üst ve alt pim. Alt pim Sumatra fotoğrafından; üst pim, iki pim arasındaki doğru çubuk doğrultusuyla
# 0°'de 69°, 85°'de 154° açı yapacak yerde (paralelkenar ölü noktadan uzak: çubuklar arası en az 6 cm; fotoğraftaki yer 81°'de ölü
# noktaya düşüyor, çubuklar üst üste biniyordu)
PINS = ((0.235, 141.5), (0.11, 164.0))
RX = 0.31
FAN_R = 0.30
FAR = 100.0            # bağlantının A ucu çubuk doğrultusunda bu kadar ötede (çubuk ötelensin diye)


def pol(R, phi, cz=0.0, cy=0.0):
    """Muylu düzlemi (z, y): phi 0 arka, 90 yukarı, 180 ön, 270 aşağı."""
    a = math.radians(phi)
    return (cz - R * math.cos(a), cy + R * math.sin(a))


PZ, PY = pol(ARC_R + PIN_RAD - 0.008, PIN_PHI, TZ, TY)


def lerp(a, b, t):
    return a + (b - a) * t


def ellipse(cx, cy, rx, ry, n=20):
    return [(cx + rx * math.cos(2 * math.pi * k / n), cy + ry * math.sin(2 * math.pi * k / n)) for k in range(n)]


def chull(pts):
    """Dış bükey zarf (iki boyut)."""
    pts = sorted(set((round(p[0], 6), round(p[1], 6)) for p in pts))

    def cr(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, hi = [], []
    for p in pts:
        while len(lo) >= 2 and cr(lo[-2], lo[-1], p) <= 0:
            lo.pop()
        lo.append(p)
    for p in reversed(pts):
        while len(hi) >= 2 and cr(hi[-2], hi[-1], p) <= 0:
            hi.pop()
        hi.append(p)
    return lo[:-1] + hi[:-1]


def hulln(circles, n=20):
    pts = []
    for (c, r) in circles:
        pts += circle(c[0], c[1], r, n)
    return chull(pts)


def xr(s, a, b):
    """Yana göre x aralığı (küçük, büyük)."""
    return (min(s * a, s * b), max(s * a, s * b))


def col_r(y):
    """Sütunun yarıçapı (konik gövde)."""
    return 0.236 - (y - 0.478) * (0.030 / 0.484)


def nut(g, c, normal, s, h=None, col=STEEL_C, cls=STEEL, washer=True, lvl=2):
    """Kitin hexnut'u; pulsuz somun yüzeye oturur (kit pulsuz somunu pul kalınlığı, 0,24h, kadar yüzeyden ayrık bırakıyor)."""
    if not washer:
        c = tuple(Vector(c) - Vector(normal).normalized() * ((h or s * 0.55) * 0.24))
    hexnut(g, c, normal, s, h=h, col=col, cls=cls, washer=washer, lvl=lvl)


# Boyalı bağlantı elemanları: topla birlikte boyanmış yapı cıvataları ve somunları (pim, mil ve ayar somunları STEEL kalır)
def pnut(g, c, normal, s, washer=False, lvl=2):
    nut(g, c, normal, s, col=None, cls=PAINT, washer=washer, lvl=lvl)


def pbolt_line(g, p0, p1, n, normal, s, lvl=2):
    p0, p1 = Vector(p0), Vector(p1)
    for k in range(n):
        pnut(g, tuple(p0.lerp(p1, k / max(1, n - 1))), normal, s, lvl=lvl)


def pbolt_ring(g, c, axis, R, n, s, a0=0.0, lvl=2, washer=False):
    M = Tr(*c) @ frame(axis)
    nrm = M.to_3x3() @ Vector((0, 0, 1))
    for k in range(n):
        a = a0 + 2 * math.pi * k / n
        pnut(g, tuple(M @ Vector((R * math.cos(a), R * math.sin(a), 0))), tuple(nrm), s, washer=washer, lvl=lvl)


def fillet(poly, radii, n=6):
    """Çokgen köşelerini yuvarlar (iç ve dış köşe); radii köşe başına yarıçap (0: keskin)."""
    out = []
    N = len(poly)
    for i in range(N):
        r = radii[i]
        P = Vector(poly[i])
        if not r:
            out.append((P.x, P.y))
            continue
        u1 = (Vector(poly[i - 1]) - P).normalized()
        u2 = (Vector(poly[(i + 1) % N]) - P).normalized()
        ang = u1.angle(u2)
        T1 = P + u1 * (r / math.tan(ang / 2))
        C = P + (u1 + u2).normalized() * (r / math.sin(ang / 2))
        a1 = math.atan2(T1.y - C.y, T1.x - C.x)
        T2 = P + u2 * (r / math.tan(ang / 2))
        da = (math.atan2(T2.y - C.y, T2.x - C.x) - a1 + math.pi) % (2 * math.pi) - math.pi
        for k in range(n + 1):
            a = a1 + da * k / n
            out.append((C.x + r * math.cos(a), C.y + r * math.sin(a)))
    return out


def mirror_x(poly):
    """(x, y) çokgeninin x aynası (dönüş yönü korunur)."""
    return [(-x, y) for (x, y) in reversed(poly)]


# ---------------------------------------------------------------- uzak görünüş (seyreltme) için gizli yüz atma
class Drop:
    """Kitin biçimini kurar, verilen yönlere (geçerli yerel eksende) bakan düz yüzlerini atarak ekler (aa76.py'deki gibi). İnce
    levhanın gövdeye değen gizli yüzü ve levhanın tam örttüğü gövde yüzü için: AO'su kara bu yüzler orta görünüşte seyreltme ince
    levhayı çökertince açığa çıkıyordu (ilk pişirmede kol üstleri, ön traves levhası, oturak payandası ayağı). Yüzü atılan levha
    kapalı değildir: çöküp ters dönemez."""

    def __init__(self, g, *dirs):
        self._g, self._dirs = g, [Vector(d) for d in dirs]

    def __getattr__(self, name):
        return getattr(self._g, name)

    def put(self, bm, *a, **k):
        bm.normal_update()
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if any(f.normal.dot(d) > 0.95 for d in self._dirs)], context='FACES')
        self._g.put(bm, *a, **k)


UP, DOWN = (0, 1, 0), (0, -1, 0)


def open_box(g, x0, x1, y0, y1, z0, z1, t, col=None, cls=PAINT, pat=None, lvl=None):
    """Üstü açık ince duvarlı kutu (aa76.py): dış kabuk (dışa bakan dip ve yanlar, üstte duvar kalınlığında kenar) ve iç astar (içe
    bakan dip ve yanlar) iki ayrı ada; kapalı ince levhalar gibi seyreltmede birleşip ters dönemez."""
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

    def sides(a0, a1, b0, b1, ya, yb_, s):
        return [([(a0, ya, b0), (a1, ya, b0), (a1, ya, b1), (a0, ya, b1)], (0, -s, 0)),
                ([(a0, ya, b0), (a0, yb_, b0), (a0, yb_, b1), (a0, ya, b1)], (-s, 0, 0)),
                ([(a1, ya, b0), (a1, yb_, b0), (a1, yb_, b1), (a1, ya, b1)], (s, 0, 0)),
                ([(a0, ya, b0), (a1, ya, b0), (a1, yb_, b0), (a0, yb_, b0)], (0, 0, -s)),
                ([(a0, ya, b1), (a1, ya, b1), (a1, yb_, b1), (a0, yb_, b1)], (0, 0, s))]

    rim = [([(p[0], y1, p[1]) for p in ps], (0, 1, 0)) for ps in (
        ((x0, z0), (x1, z0), (X1, Z0), (X0, Z0)), ((x1, z0), (x1, z1), (X1, Z1), (X1, Z0)),
        ((x1, z1), (x0, z1), (X0, Z1), (X1, Z1)), ((x0, z1), (x0, z0), (X0, Z0), (X0, Z1)))]
    shell_(sides(x0, x1, z0, z1, y0, y1, 1) + rim)
    shell_(sides(X0, X1, Z0, Z1, yb, y1, -1))


def lip_beam(g, z0, z1, sec0, sec1, e=0.012, f=0.01, bev=0.003):
    """Kol kirişi: kutu ve üst/alt başlık levhaları tek kapalı gövde (12 köşeli kesit, z0'dan z1'e daralır). sec = (w, b, t): kutunun
    yarı genişliği, altı, üstü; başlıklar e kadar taşar, f kalınlığında. Başlık levhaları kutunun üstüne ayrı ince levha olarak
    konunca orta görünüşte çöküyor, altlarındaki kara (AO) kutu yüzü açığa çıkıyordu."""
    def ring(w, b, t):
        return [(-w - e, b - f), (w + e, b - f), (w + e, b), (w, b), (w, t), (w + e, t), (w + e, t + f), (-w - e, t + f), (-w - e, t),
                (-w, t), (-w, b), (-w - e, b)]
    bm = bmesh.new()
    r0 = [bm.verts.new((x, y, z0)) for x, y in ring(*sec0)]
    r1 = [bm.verts.new((x, y, z1)) for x, y in ring(*sec1)]
    n = len(r0)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((r0[i], r0[j], r1[j], r1[i]))
    bm.faces.new(list(reversed(r0)))
    bm.faces.new(r1)
    bm.normal_update()
    bevel_bm(bm, bev, 1)
    g.put(bm)


def build(g):
    base(g)
    yaw(g)
    pitch(g)
    recoil(g)
    linkage(g)


# ================================================================ taban
def base(g):
    with g.part('base'):
        body(g)
        for k, (a, L) in enumerate(LEGS):
            with g.at(Ry(math.radians(a))):
                leg(g, k, L)
        for s in (-1, 1):
            axle_stub(g, s)
        ground(g)


def body(g):
    R = 0.56
    octo = [(R * math.cos(math.radians(22.5 + 45 * k)), R * math.sin(math.radians(22.5 + 45 * k))) for k in range(8)]
    # Gövde, üst levha (tablanın altında) ve alt levha: levhaların gövdeye değen ve gövdenin levhaca örtülen yüzleri atılır
    prism(Drop(g, UP, DOWN), octo, 0.10, 0.335, 'xz', bev=0.01)
    prism(Drop(g, DOWN), [(x * 1.035, z * 1.035) for x, z in octo], 0.335, 0.346, 'xz', bev=0.004)
    prism(Drop(g, DOWN), [(x * 1.045, z * 1.045) for x, z in octo], 0.10, 0.113, 'xz', bev=0.004)
    # Sabit yatak bileziği (tablanın altında)
    lathe(g, (0, 0, 0), 'y', [(0.50, 0.346), (0.585, 0.346), (0.585, 0.362), (0.50, 0.362)], STEEL_C, STEEL, n=64, closed=True)
    # Köşe perçinleri
    fd = R * math.cos(math.radians(22.5))
    half = R * math.sin(math.radians(22.5))
    for k in range(8):
        m = math.radians(45 * k)
        nrm = (math.cos(m), 0, math.sin(m))
        tan = (-math.sin(m), 0, math.cos(m))
        for side in (-1, 1):
            off = side * (half - 0.035)
            px, pz = fd * nrm[0] + off * tan[0] + nrm[0] * 0.001, fd * nrm[2] + off * tan[2] + nrm[2] * 0.001
            rivet_line(g, (px, 0.14, pz), (px, 0.30, pz), 4, nrm, 0.0075)


def leg(g, k, L):
    """Kol (yerel +z dışa): kök çatalı ve pimi, kutu kiriş, başlık levhaları, perçinler, ek levhası, uçta kriko yuvası ve kriko."""
    arc = [(0.11 * math.cos(math.pi * i / 10), ROOT + 0.11 * math.sin(math.pi * i / 10)) for i in range(11)]
    clev = [(-0.11, 0.42), (0.11, 0.42)] + arc
    for (y0, y1) in ((0.262, 0.280), (0.100, 0.118)):
        prism(g, clev, y0, y1, 'xz', bev=0.004)
    cyl(g, (0, 0.19, ROOT), 0.026, 0.24, 'y', STEEL_C, STEEL, n=12)
    cyl(g, (0, 0.19, ROOT), 0.058, 0.142, 'y', n=20, bev=0.004)
    hexnut(g, (0, 0.280, ROOT), (0, 1, 0), 0.05, lvl=1)
    nut(g, (0, 0.100, ROOT), (0, -1, 0), 0.042, washer=False)
    pin_chain(g, (0.052, 0.28, ROOT), (0, 1, 0), L=0.04, r=0.006, chain=0.09)
    # Kutu kiriş (kökte çatal levhalarının arasından başlar)
    z0, z1 = ROOT + 0.04, L - 0.06
    w0, w1, b0, b1, t0, t1 = 0.075, 0.06, 0.121, 0.10, 0.259, 0.24

    def at(z):
        t = (z - z0) / (z1 - z0)
        return lerp(w0, w1, t), lerp(b0, b1, t), lerp(t0, t1, t)
    # Kutu ve başlık levhaları tek gövde (başlıklar kökte çatal levhalarının arasına girer)
    lip_beam(g, z0, z1, (w0, b0, t0), (w1, b1, t1))
    za, zb = 0.82, L - 0.07
    # Perçinler (üst başlığın iki kenarı)
    z = za + 0.04
    while z < zb - 0.02:
        w, b_, t_ = at(z)
        for sx in (-1, 1):
            rivet(g, (sx * (w + 0.005), t_ + 0.01, z), (0, 1, 0), 0.0065)
        z += 0.1
    # Ek levhası (ortada) ve dikmeler (ek levhasının dışında)
    zm = (za + zb) / 2 + 0.08
    wm, bm_, tm = at(zm)
    with g.lvl(1):
        z = 1.05
        while z < L - 0.3:
            if abs(z - zm) > 0.17:
                w, b_, t_ = at(z)
                for sx in (-1, 1):
                    box(Drop(g, (-sx, 0, 0)), (sx * (w + 0.006), (b_ + t_) / 2, z), (0.012, t_ - b_ - 0.01, 0.014), bev=0.002)
            z += 0.42
        for sx in (-1, 1):
            box(Drop(g, (-sx, 0, 0)), (sx * (wm + 0.005), (bm_ + tm) / 2, zm), (0.008, (tm - bm_) * 0.78, 0.26), bev=0.002)
    for sx in (-1, 1):
        for dz in (-0.09, 0.0, 0.09):
            for dy in (-0.04, 0.04):
                pnut(g, (sx * (wm + 0.009), (bm_ + tm) / 2 + dy, zm + dz), (sx, 0, 0), 0.02)
    # Uç: kriko yuvası (vida içinden geçer), köşebentler, kilit kolu
    lathe(g, (0, 0, L), 'y', [(0.036, 0.088), (0.062, 0.088), (0.069, 0.095), (0.069, 0.268), (0.077, 0.274), (0.077, 0.292), (0.036, 0.292)],
          n=24, closed=True)
    with g.lvl(1):
        for sx in (-1, 1):
            prism(g, [(L - 0.24, 0.236), (L - 0.045, 0.236), (L - 0.045, 0.29), (L - 0.12, 0.29)], sx * w1 - 0.004, sx * w1 + 0.004, 'zy')
        lever(g, (0.069, 0.20, L), (0.15, 0.20, L + 0.05), 0.009, knob=0.016)
    jack75(g, L, k)
    # Yan kollarda taşıma kulpu, arka kollarda yürüyüş bağlama kulağı (beşik uzantısı buraya bağlanır)
    with g.lvl(1):
        w, b_, t_ = at(L - 0.45)
        if k in (1, 2):
            tube(g, [(-0.05, t_ + 0.005, L - 0.52), (-0.05, t_ + 0.07, L - 0.5), (0.05, t_ + 0.07, L - 0.5), (0.05, t_ + 0.005, L - 0.52)], 0.009,
                 None, PAINT, n=8)
        if k in (3, 4):
            prism(g, [(L - 0.52, t_ + 0.005), (L - 0.38, t_ + 0.005), (L - 0.40, t_ + 0.09), (L - 0.50, t_ + 0.09)], -0.012, 0.012, 'zy', bev=0.003)
            cyl(g, (0, t_ + 0.06, L - 0.45), 0.012, 0.05, 'x', STEEL_C, STEEL, n=10)
    g.oil.append((tuple(g.world((0, 0.3, L))), 0.08))


def jack75(g, L, k):
    """Tesviye krikosu: kaburgalı ayak tablası, mafsal, kolun ucundaki yuvadan geçen açık vida, tepede T kol."""
    with g.at(Tr(0, 0, L)):
        lathe(g, (0, 0, 0), 'y', [(0.0, 0.0), (0.125, 0.0), (0.125, 0.017), (0.116, 0.027), (0.052, 0.05), (0.044, 0.064), (0.0, 0.064)], n=32)
        with g.lvl(1):
            for i in range(6):
                with g.at(Ry(2 * math.pi * i / 6 + 0.3)):
                    hexa(g, [(-0.006, 0.02, 0.04), (0.006, 0.02, 0.04), (0.006, 0.075, 0.04), (-0.006, 0.075, 0.04),
                             (-0.006, 0.02, 0.117), (0.006, 0.02, 0.117), (0.006, 0.033, 0.117), (-0.006, 0.033, 0.117)])
        sphere(g, (0, 0.074, 0), 0.032, STEEL_C, STEEL, n=14, m=7)
        cyl(g, (0, 0.36, 0), 0.033, 0.56, 'y', BRIGHT_C, BRIGHT, n=14, pat=P_THREAD)
        cyl(g, (0, 0.64, 0), 0.042, 0.05, 'y', STEEL_C, STEEL, n=14, bev=0.005)
        with g.at(Ry(0.4 + 0.9 * k)):
            cylp(g, (-0.16, 0.645, 0), (0.16, 0.645, 0), 0.011, STEEL_C, STEEL, n=8)
            for sx in (-1, 1):
                sphere(g, (sx * 0.165, 0.645, 0), 0.018, STEEL_C, STEEL, n=10, m=5)
        grease(g, (0.069, 0.24, 0.0), (1, 0, 0))


def axle_stub(g, s):
    """Tekerlek aks ucu (tekerlekler atışta sökülür): bağlantı levhası, flanş, mil, vida, taç somun."""
    fd = 0.56 * math.cos(math.radians(22.5))
    box(Drop(g, (-s, 0, 0)), (s * (fd + 0.006), 0.215, 0), (0.012, 0.17, 0.22), bev=0.003)
    x0 = fd + 0.012
    cyl(Drop(g, (-s, 0, 0)), (s * (x0 + 0.014), 0.215, 0), 0.078, 0.028, 'x', n=20, bev=0.004)
    lathe(g, (s * (x0 + 0.028), 0.215, 0), (s, 0, 0), [(0.0, 0.0), (0.056, 0.0), (0.056, 0.09), (0.046, 0.096), (0.046, 0.152), (0.0, 0.152)],
          STEEL_C, STEEL, n=20)
    cyl(g, (s * (x0 + 0.152), 0.215, 0), 0.0465, 0.05, 'x', BRIGHT_C, BRIGHT, n=14, pat=P_THREAD, lvl=1)
    hexnut(g, (s * (x0 + 0.18), 0.215, 0), (s, 0, 0), 0.07, washer=True, lvl=1)
    for dy in (-0.055, 0.055):
        for dz in (-0.075, 0.075):
            pnut(g, (s * (fd + 0.012), 0.215 + dy, dz), (s, 0, 0), 0.024)


# ---------------------------------------------------------------- yerdeki takım
def rnd_case(g, p, yaw, lvl=1):
    """Boş kovan, yanına yatmış: dip halkası ve omuz yere değer."""
    d = Vector((math.sin(yaw), -0.0062, math.cos(yaw))).normalized()
    M, _ = look(Vector(p), Vector(p) + d)
    prof = [(0.0, 0.0), (0.0458, 0.0), (0.0458, 0.010), (0.0437, 0.012), (0.0437, 0.348), (0.0386, 0.398), (0.0382, 0.497), (0.0352, 0.497),
            (0.0352, 0.40), (0.0400, 0.35), (0.0400, 0.03), (0.0, 0.03)]
    with g.at(M):
        lathe(g, (0, 0, 0), 'z', prof, BRASS_C, BRASS, n=14, lvl=lvl)
        cyl(g, (0, 0, -0.0005), 0.009, 0.002, 'z', COPPER_C, COPPER, n=10, lvl=2)


def open_crate(g, size, col=WOOD_C):
    """Açık mermi sandığı (geçerli dönüşümde): taban, dört yan, köşe sacları, ip tutamaklar."""
    sx, sy, sz = size
    t = 0.02
    # Dış kabuk ve iç astar ayrı adalar (kapalı ince tahtalar orta görünüşte çöküp ters dönüyordu)
    open_box(g, -sx / 2, sx / 2, 0.0, sy, -sz / 2, sz / 2, t, col, WOOD, pat=P_PLANK)
    with g.lvl(1):
        for x in (-1, 1):
            for z in (-1, 1):
                box(g, (x * (sx / 2 - 0.008), sy / 2, z * (sz / 2 - 0.008)), (0.026, sy * 0.98, 0.026), STEEL_C, STEEL, bev=0.003)
        for z in (-1, 1):
            tube(g, [(-0.07, sy * 0.62, z * (sz / 2 + 0.002)), (-0.05, sy * 0.48, z * (sz / 2 + 0.03)), (0.05, sy * 0.48, z * (sz / 2 + 0.03)),
                     (0.07, sy * 0.62, z * (sz / 2 + 0.002))], 0.008, ROPE_C, ROPE, n=6)


def ground(g):
    rnd = random.Random(75)
    # Açık sandık (sağ arka çeyrekte, kollar arasında), içinde üç fişek (dördüncüsü alınmış); kapağı yanında, tapa anahtarı öbür yanda
    ac = -125.0
    cx, cz = 1.95 * math.sin(math.radians(ac)), 1.95 * math.cos(math.radians(ac))
    with g.at(Tr(cx, 0, cz) @ Ry(math.radians(ac))):
        open_crate(g, (0.42, 0.20, 0.92))
        for x in (-0.14, -0.045, 0.05):
            shell(g, (x, 0.066, 0.405), (0, 0, -1), 75, 0.497, 0.31, col_proj=PROJ, fuze_col=FUZE, neck=0.12, n=14, ogive=0.5, lvl=1)
        with g.at(Tr(0.62, 0, 0.05) @ Ry(0.17)):
            box(Drop(g, DOWN), (0, 0.009, 0), (0.44, 0.018, 0.94), WOOD_C, WOOD, bev=0.003, pat=P_PLANK)
            with g.lvl(1):
                for z in (-0.32, 0.32):
                    box(Drop(g, DOWN), (0, 0.026, z), (0.40, 0.016, 0.05), WOOD_C, WOOD, bev=0.002)
        with g.lvl(1):
            cylp(g, (-0.33, 0.009, -0.20), (-0.33, 0.009, 0.02), 0.009, STEEL_C, STEEL, n=8)
            cyl(g, (-0.33, 0.01, 0.045), 0.028, 0.02, 'y', STEEL_C, STEEL, n=12)
    # Ayakta iki hazır fişek (arka sağda, yükleyicinin yanında)
    stand = [(-0.48, -2.25), (-0.36, -2.32)]
    for (x, z) in stand:
        shell(g, (x, 0.0, z), (0, 1, 0), 75, 0.497, 0.31, col_proj=PROJ, fuze_col=FUZE, neck=0.12, n=16, ogive=0.5)
    # Boş kovanlar (arkada, kollardan ve fişeklerden uzak)
    placed = list(stand)
    tries = 0
    while len(placed) < 12 and tries < 400:
        tries += 1
        a = math.radians(rnd.uniform(152, 208))
        r = rnd.uniform(1.25, 2.6)
        x, z = r * math.sin(a), r * math.cos(a)
        ok = all(math.hypot(x - px, z - pz) > 0.32 for px, pz in placed)
        for (la, L) in LEGS:
            ux, uz = math.sin(math.radians(la)), math.cos(math.radians(la))
            if x * ux + z * uz > 0.4 and abs(x * uz - z * ux) < 0.3:
                ok = False
        if not ok:
            continue
        placed.append((x, z))
        rnd_case(g, (x, 0.0458, z), rnd.uniform(0, 2 * math.pi))
    # Temizleme sırığı (sol yanda yerde): ağaç sap, çelik bilezik, fırça
    p0, p1 = Vector((1.36, 0.019, 0.30)), Vector((1.58, 0.044, -1.62))
    u = (p1 - p0).normalized()
    q = p1 - u * 0.26
    cylp(g, p0, q, 0.019, WOOD_C, WOOD, n=10)
    with g.lvl(1):
        cylp(g, q - u * 0.03, q + u * 0.02, 0.023, STEEL_C, STEEL, n=10)
    cylp(g, q + u * 0.02, p1, 0.044, 0x3A332A, CANVAS, n=12, pat=P_WEAVE)


# ================================================================ dönen kısım
def yaw(g):
    with g.part('yaw'):
        turntable(g)
        column(g)
        saddle(g)
        for s in (-1, 1):
            side_frame(g, s)
        pinion_shaft(g)
        elev_drive(g)
        trav_drive(g)
        for s in (-1, 1):
            fan_unit(g, s)
            seat_arm(g, s)
        right_instruments(g)
        left_instruments(g)


def turntable(g):
    lathe(g, (0, 0, 0), 'y', [(0.0, 0.366), (0.600, 0.366), (0.622, 0.371), (0.626, 0.38), (0.626, 0.397), (0.616, 0.408), (0.0, 0.408)], n=72)
    lathe(g, (0, 0, 0), 'y', [(0.594, 0.350), (0.606, 0.350), (0.606, 0.367), (0.594, 0.367)], n=72, closed=True)
    for k in range(36):
        a = 2 * math.pi * (k + 0.5) / 36
        rivet(g, (0.598 * math.sin(a), 0.408, 0.598 * math.cos(a)), (0, 1, 0), 0.007)
    # İki yuvarlak muayene kapağı (arkada)
    for ad in (165.0, 195.0):
        a = math.radians(ad)
        c = (0.47 * math.sin(a), 0.408, 0.47 * math.cos(a))
        cyl(Drop(g, DOWN), (c[0], 0.4125, c[2]), 0.075, 0.009, 'y', n=24, bev=0.003)
        for i in range(6):
            b = 2 * math.pi * i / 6
            pnut(g, (c[0] + 0.058 * math.sin(b), 0.417, c[2] + 0.058 * math.cos(b)), (0, 1, 0), 0.016)
    # Dönüş kilidi (önde solda): yuva ve kollu dil
    a = math.radians(25.0)
    with g.at(Tr(0.50 * math.sin(a), 0.408, 0.50 * math.cos(a)) @ Ry(a)):
        box(g, (0, 0.03, 0), (0.07, 0.06, 0.09), bev=0.006)
        with g.lvl(1):
            cyl(g, (0, 0.03, 0.06), 0.014, 0.05, 'z', BRIGHT_C, BRIGHT, n=10)
            lever(g, (0, 0.065, 0.0), (0.0, 0.15, -0.05), 0.009, knob=0.016)
    # Su terazileri (önde sağda, çapraz iki tüp): tesviye krikolarıyla tabanı düzlemek için
    a = math.radians(-28.0)
    with g.at(Tr(0.46 * math.sin(a), 0.408, 0.46 * math.cos(a)) @ Ry(a)):
        for (dx, L, ry) in ((0.0, 0.11, 0.0), (0.075, 0.08, math.pi / 2)):
            with g.at(Tr(dx, 0, 0) @ Ry(ry)):
                box(g, (0, 0.012, 0), (0.028, 0.024, L), bev=0.004)
                with g.lvl(1):
                    box(g, (0, 0.0245, 0), (0.012, 0.002, L * 0.62), GLASS_C, GLASS)
                for dz in (-1, 1):
                    pnut(g, (0, 0.024, dz * (L / 2 - 0.008)), (0, 1, 0), 0.01)


def column(g):
    lathe(g, (0, 0, 0), 'y', [(0.0, 0.408), (0.335, 0.408), (0.335, 0.430), (0.318, 0.440), (0.258, 0.446), (0.240, 0.458), (0.236, 0.478),
                              (0.206, 0.962), (0.213, 0.970), (0.213, 0.995), (0.0, 0.995)], n=56)
    pbolt_ring(g, (0, 0.4426, 0), (0, 1, 0), 0.292, 16, 0.026, a0=0.1, washer=True)
    # Üst bilezik (eyerin altında): basamaklı, 12 cıvata
    lathe(g, (0, 0, 0), 'y', [(0.0, 0.995), (0.228, 0.995), (0.250, 1.004), (0.250, 1.040), (0.222, 1.040), (0.222, 1.075), (0.0, 1.075)], n=56)
    for i in range(12):
        a = 2 * math.pi * (i + 0.5) / 12
        pnut(g, (0.236 * math.sin(a), 1.040, 0.236 * math.cos(a)), (0, 1, 0), 0.018)
    # Sekiz yarık (üstte)
    with g.lvl(1):
        r = col_r(0.84)
        for i in range(8):
            a = 2 * math.pi * i / 8 + math.pi / 8
            box(g, ((r - 0.006) * math.sin(a), 0.84, (r - 0.006) * math.cos(a)), (0.024, 0.056, 0.014), DARK, BLACK, M=Ry(a))
    # El deliği kapağı (sağda, alçakta)
    yc = 0.60
    nrm = Vector((-1.0, 0.062, 0.0)).normalized()
    with g.at(basis((-col_r(yc) + 0.001, yc, 0.0), nrm, (0, 1, 0))):
        prism(g, ellipse(0, 0, 0.056, 0.076, 24), -0.012, 0.006, 'xy', bev=0.002)
        prism(Drop(g, (0, 0, -1)), ellipse(0, 0, 0.046, 0.066, 24), 0.006, 0.013, 'xy', bev=0.003)
        with g.lvl(1):
            cyl(g, (0, 0, 0.018), 0.012, 0.012, 'z', n=10)
        for dy in (-0.055, 0.055):
            pnut(g, (0, dy, 0.013), (0, 0, 1), 0.016)
    for a in (0.9, 2.6, 4.2):
        grease(g, (0.250 * math.sin(a), 1.02, 0.250 * math.cos(a)), (math.sin(a), 0, math.cos(a)))


def saddle(g):
    # Arkada ortada oyuk: dik atışta beşik uzantısı rayları buradan geçer
    sd = [(-0.27, -0.33), (-0.13, -0.33), (-0.13, -0.255), (0.13, -0.255), (0.13, -0.33), (0.27, -0.33), (0.27, 0.33), (-0.27, 0.33)]
    prism(g, fillet(sd, [0.06, 0.01, 0.015, 0.015, 0.01, 0.06, 0.06, 0.06], 4), 1.075, 1.18, 'xz', bev=0.008)
    # Pinyon milinin orta yatağı
    boxr(g, -0.04, 0.04, 1.18, PY - 0.005, PZ - 0.034, PZ + 0.034, bev=0.004)
    lathe(g, (0, PY, PZ), 'x', [(0.023, -0.04), (0.042, -0.04), (0.042, 0.04), (0.023, 0.04)], n=20, closed=True)
    pnut(g, (0.0, PY + 0.042, PZ), (0, 1, 0), 0.016)
    # Ön traves (yanaklar arasında)
    boxr(g, -0.215, 0.215, 1.18, 1.34, 0.245, 0.265, bev=0.004)
    with g.lvl(1):
        boxr(Drop(g, (0, 0, -1)), -0.17, 0.17, 1.20, 1.32, 0.265, 0.272, bev=0.003)
    pbolt_line(g, (-0.15, 1.30, 0.272), (0.15, 1.30, 0.272), 5, (0, 0, 1), 0.016)
    pbolt_line(g, (-0.15, 1.22, 0.272), (0.15, 1.22, 0.272), 5, (0, 0, 1), 0.016)


def frame_outline():
    pts = [(-0.30, 1.18), (0.30, 1.18), (0.245, 1.585), (0.20, 1.60), (-0.30, 1.625)]
    for i in range(17):
        pts.append(pol(0.125, 118 - 160 * i / 16, TZ, TY))
    return pts


POCKETS = [(-0.10, 1.22, 0.04, 1.355), (0.08, 1.22, 0.165, 1.355), (-0.27, 1.40, -0.13, 1.545), (-0.09, 1.40, 0.05, 1.545),
           (0.09, 1.40, 0.165, 1.53), (-0.44, 1.43, -0.32, 1.55)]


def side_frame(g, s):
    """Kafes yanak (döküm): iç levha ve dışta cepli kaburga katmanı; arka üst köşede muylu yatağı, altta pinyon mili yuvası."""
    out = frame_outline()
    th = circle(TZ, TY, 0.057, 24)
    sh = circle(PZ, PY, 0.023, 14)
    plate(g, out, [th, sh], *xr(s, 0.215, 0.224), 'zy', bev=0.004)
    plate(g, out, [rrect(*p, 0.014, 2) for p in POCKETS] + [th, sh], *xr(s, 0.224, 0.245), 'zy', bev=0.005)
    with g.lvl(1):
        for (z, y) in ((0.06, 1.3775), (-0.11, 1.3775), (0.07, 1.57), (-0.11, 1.575), (0.235, 1.375), (-0.30, 1.40), (0.06, 1.20), (-0.20, 1.20)):
            cyl(g, (s * 0.2485, y, z), 0.014, 0.007, 'x', n=12)
    # Muylu yatağı: iç göbek, dış yuva (alçak: arka kol dışında döner), kapak cıvataları, gres
    lathe(g, (s * 0.2075, TY, TZ), 'x', [(0.057, -0.0075), (0.088, -0.0075), (0.088, 0.0075), (0.057, 0.0075)], n=28, closed=True)
    lathe(g, (s * 0.2515, TY, TZ), 'x', [(0.057, -0.0065), (0.105, -0.0065), (0.105, 0.0035), (0.098, 0.0065), (0.057, 0.0065)], n=32, closed=True)
    for i in range(6):
        zz, yy = pol(0.08, 30 + 60 * i, TZ, TY)
        pnut(g, (s * 0.258, yy, zz), (s, 0, 0), 0.016)
    grease(g, (s * 0.2515, TY + 0.105, TZ), (0, 1, 0))
    # Pinyon mili yatak göbekleri
    lathe(g, (s * 0.2075, PY, PZ), 'x', [(0.0225, -0.0075), (0.046, -0.0075), (0.046, 0.0075), (0.0225, 0.0075)], n=20, closed=True)
    if s < 0:
        lathe(g, (-0.2535, PY, PZ), 'x', [(0.0, -0.0085), (0.047, -0.0085), (0.047, 0.006), (0.04, 0.0085), (0.0, 0.0085)], n=20)
        nut(g, (-0.262, PY, PZ), (-1, 0, 0), 0.03, washer=False, lvl=1)
        grease(g, (-0.2535, PY + 0.047, PZ), (0, 1, 0))
    # Eyere oturan alt flanş ve cıvataları
    boxr(Drop(g, DOWN), *xr(s, 0.245, 0.27), 1.18, 1.196, -0.30, 0.30, bev=0.003)
    pbolt_line(g, (s * 0.258, 1.196, -0.27), (s * 0.258, 1.196, 0.27), 7, (0, 1, 0), 0.02)


def pinion_shaft(g):
    cyl(g, (0.02, PY, PZ), 0.021, 0.564, 'x', STEEL_C, STEEL, n=14)
    for s in (-1, 1):
        gear_ring(g, (s * GX, PY, PZ), (1, 0, 0), PIN_RAD, 0.04, 11, 0.008, inner=0.019)
        with g.lvl(1):
            cyl(g, (s * (GX + 0.026), PY, PZ), 0.026, 0.012, 'x', STEEL_C, STEEL, n=14)
    for s in (-1, 1):
        g.oil.append(((s * GX, PY + 0.02, PZ - 0.02), 0.06))


def elev_drive(g):
    """Sol: yükseliş dişli kutusu (yanağın dışında, pinyon milinden el çarkı miline) ve el çarkı."""
    C2 = (-0.35, 1.335)
    plate(g, hulln([((PZ, PY), 0.064), (C2, 0.072)], 24), [], 0.245, 0.318, 'zy', bev=0.008)
    plate(Drop(g, (-1, 0, 0)), hulln([((PZ, PY), 0.052), (C2, 0.06)], 24), [], 0.318, 0.326, 'zy', bev=0.003)
    for (z, y) in hulln([((PZ, PY), 0.042), (C2, 0.05)], 24)[::3]:
        pnut(g, (0.326, y, z), (1, 0, 0), 0.014)
    pnut(g, (0.29, C2[1] + 0.071, C2[0]), (0, 1, 0), 0.02)
    cyl(g, (0.338, C2[1], C2[0]), 0.032, 0.024, 'x', n=18, bev=0.004)
    cyl(g, (0.375, C2[1], C2[0]), 0.016, 0.05, 'x', STEEL_C, STEEL, n=12)
    handwheel(g, (0.415, C2[1], C2[0]), (1, 0, 0), 0.145, spokes=4, rim=0.012, hub=0.03)
    grease(g, (0.30, C2[1] - 0.072, C2[0]), (0, -1, 0))
    g.oil.append(((0.30, PY - 0.05, PZ - 0.05), 0.05))


def trav_drive(g):
    """Sağ: dönüş el çarkı, çan dişli kutusu ve tabladaki pinyona inen tahrik mili."""
    yb, zb = 1.24, -0.41
    prism(g, [(-0.25, 1.34), (-0.25, 1.15), (-0.30, 1.09), (-0.50, 1.09), (-0.53, 1.13), (-0.53, 1.33), (-0.49, 1.37), (-0.32, 1.37)],
          -0.285, -0.27, 'zy', bev=0.004)
    pbolt_line(g, (-0.285, 1.33, -0.29), (-0.285, 1.12, -0.29), 3, (-1, 0, 0), 0.016)
    lathe(g, (-0.285, yb, zb), (-1, 0, 0), [(0.0, 0.0), (0.095, 0.0), (0.095, 0.014), (0.076, 0.014), (0.074, 0.03), (0.062, 0.055),
                                            (0.05, 0.076), (0.046, 0.094), (0.036, 0.104), (0.0, 0.104)], n=28)
    for i in range(6):
        a = 2 * math.pi * i / 6 + 0.3
        pnut(g, (-0.299, yb + 0.0855 * math.sin(a), zb + 0.0855 * math.cos(a)), (-1, 0, 0), 0.014)
    cyl(g, (-0.405, yb, zb), 0.016, 0.04, 'x', STEEL_C, STEEL, n=12)
    handwheel(g, (-0.43, yb, zb), (-1, 0, 0), 0.15, spokes=4, rim=0.013, hub=0.032)
    grease(g, (-0.33, yb + 0.066, zb), (0, 1, 0))
    # Tahrik mili: çanın altından tablanın sağ arkasındaki pinyon yuvasına (iki kardan mafsalı)
    a = math.radians(-135.0)
    hp = Vector((0.53 * math.sin(a), 0.408, 0.53 * math.cos(a)))
    lathe(g, (-0.33, yb - 0.12, zb), 'y', [(0.0, 0.0), (0.028, 0.0), (0.028, 0.07), (0.0, 0.07)], n=14)
    j0 = Vector((-0.33, yb - 0.135, zb))
    j1 = hp + Vector((0, 0.115, 0))
    for j in (j0, j1):
        sphere(g, j, 0.024, STEEL_C, STEEL, n=12, m=6)
    u = (j1 - j0).normalized()
    cylp(g, j0 + u * 0.02, j1 - u * 0.02, 0.017, n=12)
    with g.lvl(1):
        for t in (0.12, 0.88):
            q = j0.lerp(j1, t)
            cylp(g, q - u * 0.025, q + u * 0.025, 0.024, n=12)
    # Pinyon yuvası (tabla üstünde)
    lathe(g, (hp.x, hp.y, hp.z), 'y', [(0.0, 0.0), (0.075, 0.0), (0.075, 0.012), (0.056, 0.016), (0.056, 0.07), (0.04, 0.09), (0.022, 0.095),
                                       (0.0, 0.095)], n=24)
    for i in range(4):
        b = 2 * math.pi * i / 4 + 0.4
        pnut(g, (hp.x + 0.066 * math.sin(b), 0.42, hp.z + 0.066 * math.cos(b)), (0, 1, 0), 0.016)
    g.oil.append(((hp.x, 0.43, hp.z), 0.09))


def fan_outline():
    pts = [(F_Z + 0.045, F_Y + 0.03), (F_Z, F_Y + 0.04)]
    for i in range(21):
        pts.append(pol(FAN_R, 6 - 102 * i / 20, F_Z, F_Y))
    pts += [(F_Z + 0.045, F_Y - 0.24), (F_Z + 0.045, F_Y)]
    return pts


def fan_unit(g, s):
    """Yelpaze levha (yükseliş bölüntüsü), göbek yatağı ve taşıyıcı levha (yanağa köşebentle cıvatalı)."""
    # Taşıyıcı levha: ön kolun süpürdüğü yerde alçak, dışta yüksek (sapma tamburu buna bağlı)
    xo = 0.53 if s < 0 else 0.49
    pl = [(0.245, 1.14), (xo, 1.14), (xo, 1.56), (0.356, 1.56), (0.356, 1.44), (0.245, 1.44)]
    plate(g, [(s * x, y) for x, y in pl], [ellipse(s * 0.30, 1.29, 0.03, 0.06, 14)], 0.175, 0.195, 'xy', bev=0.004)
    boxr(Drop(g, (-s, 0, 0)), *xr(s, 0.245, 0.255), 1.19, 1.43, 0.195, 0.235, bev=0.003)
    pbolt_line(g, (s * 0.255, 1.22, 0.215), (s * 0.255, 1.40, 0.215), 4, (s, 0, 0), 0.016)
    # Yelpaze levha, göbek, beyaz bölüntü şeridi (çizgiler pişirmede)
    plate(g, fan_outline(), [circle(F_Z, F_Y, 0.015, 16)], *xr(s, 0.364, 0.372), 'zy', bev=0.002)
    band = [pol(0.285, -ph, F_Z, F_Y) for ph in range(0, 91, 5)] + [pol(0.205, -ph, F_Z, F_Y) for ph in range(90, -1, -5)]
    plate(Drop(g, (-s, 0, 0)), band, [], *xr(s, 0.372, 0.3732), 'zy', DIAL_C, DIAL)
    g.dials.append(((s * 0.3732, F_Y, F_Z), (s, 0.0, 0.0), (0.0, 1.0, 0.0), 0.29, 0.0))
    lathe(g, (s * 0.363, F_Y, F_Z), 'x', [(0.015, -0.012), (0.038, -0.012), (0.038, 0.012), (0.015, 0.012)], n=24, closed=True)
    rivet_line(g, (s * 0.372, F_Y - 0.03, F_Z + 0.035), (s * 0.372, F_Y - 0.22, F_Z + 0.035), 5, (s, 0, 0), 0.0055)


def drum_carrier(g, s, xc, yc, rr, z0, z1, top=0.0):
    """Tambur taşıyıcısı: iki uç levhası, alt kiriş (taşıyıcı levhaya bağlı)."""
    for (a0, a1) in ((z0 - 0.015, z0), (z1, z1 + 0.01)):
        plate(g, rrect(min(s * (xc - rr - 0.012), s * (xc + rr + 0.012)), yc - rr - 0.012,
                       max(s * (xc - rr - 0.012), s * (xc + rr + 0.012)), yc + rr + 0.012 + top, 0.02, 2), [], a0, a1, 'xy', bev=0.002)
    boxr(g, *xr(s, xc - rr + 0.01, xc + rr - 0.01), yc - rr - 0.02, yc - rr - 0.006, z0 - 0.015, z1 + 0.01, bev=0.003)


def right_instruments(g):
    """Sağ: yatay sapma tamburu (önde tırtıllı dişli), bölüntü cetveli, tapa ayar çarkı, D biçimli halka yuvası."""
    s = -1
    xc, yc, rr = 0.45, 1.35, 0.075
    z0, z1 = 0.21, 0.59
    drum_carrier(g, s, xc, yc, rr, z0, z1)
    cyl(g, (-xc, yc, (z0 + z1) / 2), rr, z1 - z0, 'z', n=32)
    cyl(g, (-xc, yc, 0.45), rr + 0.0025, 0.14, 'z', BRIGHT_C, BRIGHT, n=32)
    cyl(g, (-xc, yc, 0.56), rr + 0.002, 0.018, 'z', STEEL_C, STEEL, n=32, pat=P_KNURL)
    cyl(g, (-xc, yc, 0.615), 0.018, 0.05, 'z', STEEL_C, STEEL, n=12)
    gear_ring(g, (-xc, yc, 0.625), (0, 0, 1), 0.05, 0.034, 18, 0.008, inner=0.015)
    # Bölüntü cetveli (üstte) ve ibresi
    boxr(g, -xc - 0.04, -xc + 0.04, yc + rr + 0.02, yc + rr + 0.04, z0 - 0.01, z1, BRIGHT_C, BRIGHT, bev=0.002)
    for z in (z0 + 0.005, z1 - 0.005):
        boxr(g, -xc - 0.03, -xc + 0.03, yc + rr + 0.008, yc + rr + 0.021, z - 0.008, z + 0.008, bev=0.002)
    with g.lvl(1):
        box(g, (-xc, yc + rr + 0.044, 0.45), (0.012, 0.008, 0.006), BLACK_C, BLACK)
    with g.lvl(2):
        for k in range(13):
            box(g, (-xc - 0.02, yc + rr + 0.0405, 0.25 + k * 0.025), (0.03, 0.001, 0.002), BLACK_C, BLACK)
    # Tapa ayar çarkı (yatay): tamburun arka ucunun altında, dikey mil ve küçük açılı dişli kutusu
    fz = 0.24
    boxr(g, -xc - 0.03, -xc + 0.03, yc - rr - 0.07, yc - rr - 0.018, fz - 0.03, fz + 0.03, bev=0.004)
    cyl(g, (-xc, (1.06 + yc - rr - 0.07) / 2, fz), 0.012, yc - rr - 0.07 - 1.06, 'y', STEEL_C, STEEL, n=10)
    handwheel(g, (-xc, 1.05, fz), (0, 1, 0), 0.11, spokes=3, rim=0.011, hub=0.026)
    grease(g, (-xc - 0.03, yc - rr - 0.045, fz), (-1, 0, 0))
    # D biçimli halka yuvası (iç dişli; Yasukuni topunda sağ önde, işlevi belgesiz): cetvelin üstünde kaide
    cz, cy = 0.465, 1.60
    dpts = [(cz + 0.105 * math.cos(math.radians(t)), cy + 0.105 * math.sin(math.radians(t))) for t in range(-90, 91, 10)]
    dpts = chull(dpts + [(0.385, cy - 0.105), (0.385, cy + 0.105)])
    plate(g, dpts, [circle(cz, cy, 0.072, 28)], -0.40, -0.378, 'zy', bev=0.004)
    with g.lvl(1):
        for i in range(28):
            a = 2 * math.pi * i / 28
            box(g, (-0.389, cy + 0.068 * math.sin(a), cz + 0.068 * math.cos(a)), (0.018, 0.006, 0.01), STEEL_C, STEEL, M=Rx(-a))
    boxr(g, -0.43, -0.378, yc + rr + 0.04, cy - 0.095, 0.42, 0.52, bev=0.004)
    for dz in (-0.04, 0.04):
        pnut(g, (-0.40, cy - 0.06, cz + dz), (-1, 0, 0), 0.014)


def left_instruments(g):
    """Sol: dikey sapma tamburu, önde çatallı ayakta tırtıllı düğme, üstte rota açısı aleti ve tırtıllı ayar tekeri."""
    s = 1
    xc, yc, rr = 0.43, 1.45, 0.055
    z0, z1 = 0.21, 0.475
    drum_carrier(g, s, xc, yc, rr, z0, z1)
    cyl(g, (xc, yc, (z0 + z1) / 2), rr, z1 - z0, 'z', n=28)
    cyl(g, (xc, yc, 0.36), rr + 0.0025, 0.10, 'z', BRIGHT_C, BRIGHT, n=28)
    # Önde çatallı ayak ve tırtıllı düğme
    for dy in (-0.045, 0.045):
        boxr(g, xc - 0.012, xc + 0.012, yc + dy - 0.008, yc + dy + 0.008, z1 + 0.01, 0.585, bev=0.003)
    boxr(g, xc - 0.02, xc + 0.02, yc - 0.053, yc + 0.053, 0.575, 0.587, bev=0.003)
    cyl(g, (xc, yc, 0.597), 0.008, 0.024, 'z', STEEL_C, STEEL, n=8)
    cyl(g, (xc, yc, 0.622), 0.032, 0.03, 'z', STEEL_C, STEEL, n=20, pat=P_KNURL, bev=0.004)
    # Rota açısı aleti (tamburun üstünde)
    boxr(g, xc - 0.055, xc + 0.055, yc + rr + 0.01, yc + rr + 0.052, z0, z1 - 0.01, bev=0.006)
    gauge(g, (xc + 0.055, yc + rr + 0.031, 0.40), (1, 0, 0), (0, 1, 0), 0.016, col=None, cls=PAINT, needle=1.1)
    # Tırtıllı ayar tekeri (aletin arka üstünde)
    cyl(g, (xc, yc + rr + 0.084, z0 + 0.04), 0.03, 0.022, 'x', STEEL_C, STEEL, n=20, pat=P_KNURL)
    boxr(g, xc - 0.016, xc + 0.016, yc + rr + 0.05, yc + rr + 0.07, z0 + 0.02, z0 + 0.06, bev=0.003)


def seat_arm(g, s):
    """Oturak: sütuna kelepçeli yatay kol, tablaya payanda, delikli sac oturak."""
    sx, sy, sz = s * 0.72, 0.80, -0.38
    d = math.hypot(sx, sz)
    ux, uz = sx / d, sz / d
    r0 = col_r(sy)
    cylp(g, (ux * (r0 - 0.005), sy, uz * (r0 - 0.005)), (sx, sy, sz), 0.021, n=12)
    lathe(g, (0, 0, 0), 'y', [(r0 - 0.001, sy - 0.022), (r0 + 0.009, sy - 0.022), (r0 + 0.009, sy + 0.022), (r0 - 0.001, sy + 0.022)], n=48,
          closed=True)
    box(g, (ux * (r0 + 0.025), sy, uz * (r0 + 0.025)), (0.05, 0.05, 0.05), M=Ry(math.atan2(ux, uz)), bev=0.004)
    pnut(g, (ux * (r0 + 0.025) - uz * 0.025, sy, uz * (r0 + 0.025) + ux * 0.025), (-uz, 0, ux), 0.016, washer=True)
    pnut(g, (ux * (r0 + 0.025) + uz * 0.025, sy, uz * (r0 + 0.025) - ux * 0.025), (uz, 0, -ux), 0.016, washer=True)
    b0 = Vector((sx * 0.84, sy - 0.012, sz * 0.84))
    b1 = Vector((ux * 0.548, 0.414, uz * 0.548))
    cylp(g, b0, b1, 0.014, n=10)
    with g.at(Tr(b1.x, 0.408, b1.z) @ Ry(math.atan2(ux, uz))):
        box(Drop(g, DOWN), (0, 0.005, 0), (0.06, 0.01, 0.08), bev=0.002)
        for dz in (-0.028, 0.028):
            pnut(g, (0, 0.01, dz), (0, 1, 0), 0.014)
    seat(g, (sx, sy + 0.05, sz), yaw=-s * math.pi / 2, w=0.34, d=0.31, post=0.032)


# ================================================================ beşik (muylu ekseninde)
def pitch(g):
    with g.part('pitch'):
        cradle(g)
        cylinders(g)
        for s in (-1, 1):
            elev_arc(g, s)
            rail(g, s)
            trunnion(g, s)
        # Ray bağları (rayların altında; kama halkasının çenesi geri tepmede üstlerinden geçer)
        for zt in (-0.62, -1.06):
            boxr(g, -CW1, CW1, RAIL_B, RAIL_B + 0.014, zt - 0.025, zt + 0.025, bev=0.003)


def cradle(g):
    """Dar tekne (namlu üstünde durur): kalın yanlar, üstlerinde parlak kızak yüzü (namlunun kızak pabuçları üstünde kayar), taban
    ve eğik ön alt, arkada U oyuklu levha (fren silindiri oyukta, geri getiriciler deliklerde), altta raylara geçen köşebentler,
    önde kapak (fren silindiri delikli), hava doldurma valfi."""
    wall = [(-0.17, -0.137), (1.30, -0.137), (1.45, -0.10), (1.45, YT - 0.010), (-0.17, YT - 0.010)]
    for s in (-1, 1):
        plate(Drop(g, UP), wall, [], *xr(s, CW0, CW1), 'zy', bev=0.004)        # üst yüzü kızak yüzünün altında
        boxr(Drop(g, DOWN), *xr(s, CW0 - 0.004, CW1), YT - 0.010, YT + 0.004, -0.17, 1.45, BRIGHT_C, BRIGHT, bev=0.0015)
        rivet_line(g, (s * CW1, YT - 0.026, 0.16), (s * CW1, YT - 0.026, 1.40), 12, (s, 0, 0), 0.0055)
        rivet_line(g, (s * CW1, -0.128, 0.44), (s * CW1, -0.128, 1.26), 8, (s, 0, 0), 0.0055)
        # Köşebent: yanın altından rayın altına
        prism(g, [(-0.17, -0.137), (0.06, -0.137), (-0.17, RAIL_B)], *xr(s, CW0, CW1), 'zy', bev=0.003)
    boxr(g, -CW0, CW0, -0.137, -0.125, -0.17, 1.30, bev=0.002)
    hexa(g, [(-CW0, -0.137, 1.30), (CW0, -0.137, 1.30), (CW0, -0.125, 1.30), (-CW0, -0.125, 1.30),
             (-CW0, -0.10, 1.45), (CW0, -0.10, 1.45), (CW0, -0.088, 1.45), (-CW0, -0.088, 1.45)], bev=0.002)
    # Arka levha: rayların önü; üstte fren silindirini taşıyan U oyuk (namlunun arka bileziği geri tepmede üstünden geçer)
    a0 = math.degrees(math.atan2(0.026, 0.0195))
    span = 360 - (180 - 2 * a0)
    notch = [(0.0325 * math.cos(math.radians(a0 - span * i / 18)), RC_Y + 0.0325 * math.sin(math.radians(a0 - span * i / 18)))
             for i in range(19)]
    rp = [(-CW1, RAIL_B), (CW1, RAIL_B), (CW1, -0.03)] + notch + [(-CW1, -0.03)]
    plate(g, rp, [circle(RP_X, RP_Y, RP_R + 0.0015, 16), circle(-RP_X, RP_Y, RP_R + 0.0015, 16)], -0.185, -0.17, 'xy', bev=0.003)
    # Ön kapak (fren silindiri delikli), cıvatalar
    plate(g, rrect(-CW1, -0.10, CW1, YT + 0.004, 0.006, 2), [circle(0, RC_Y, RC_R + 0.0015, 20)], 1.45, 1.47, 'xy', bev=0.003)
    for s in (-1, 1):
        for yy in (-0.088, YT - 0.014):
            pnut(g, (s * 0.094, yy, 1.47), (0, 0, 1), 0.013)
    # Hava doldurma valfi (önde, fren silindirinin solunda yukarıda; JFA şekil 107)
    nut(g, (0.058, -0.040, 1.47), (0, 0, 1), 0.02, washer=False, lvl=1)
    with g.lvl(1):
        cyl(g, (0.058, -0.040, 1.488), 0.009, 0.016, 'z', STEEL_C, STEEL, n=10)
        cyl(g, (0.058, -0.040, 1.501), 0.0065, 0.012, 'z', BRASS_C, BRASS, n=8)


def cylinders(g):
    # Fren silindiri (ortada, üstte; teknenin önünden taşar, arka ucu muylunun ~0,3 m arkasında): mil keçesi, arındırma tapası,
    # ön flanş, kapak ve D biçimli değişken geri tepme göstergesi
    lathe(g, (0, RC_Y, 0), 'z', [(0.0175, -0.332), (0.024, -0.332), (0.024, -0.327), (RC_R, -0.327), (RC_R, 1.58), (0.039, 1.58),
                                 (0.039, 1.592), (0.030, 1.594), (0.030, 1.606), (0.0, 1.606)], n=28)
    nut(g, (RC_R * 0.707, RC_Y + RC_R * 0.707, -0.30), (0.707, 0.707, 0), 0.014, washer=False, lvl=1)
    for i in range(6):
        a = 2 * math.pi * i / 6 + 0.3
        pnut(g, (0.0355 * math.cos(a), RC_Y + 0.0355 * math.sin(a), 1.592), (0, 0, 1), 0.007)
    dc = (-0.004, RC_Y)
    dp = [(-0.017, RC_Y - 0.020), (-0.004, RC_Y - 0.020)] + [(dc[0] + 0.021 * math.cos(math.radians(t)), dc[1] + 0.021 * math.sin(math.radians(t)))
                                                         for t in range(-70, 71, 14)] + [(-0.004, RC_Y + 0.020), (-0.017, RC_Y + 0.020)]
    plate(Drop(g, (0, 0, -1)), dp, [], 1.606, 1.609, 'xy', DIAL_C, DIAL)
    with g.lvl(2):
        for t in range(-60, 61, 20):
            a = math.radians(t)
            box(g, (dc[0] + 0.016 * math.cos(a), dc[1] + 0.016 * math.sin(a), 1.6093), (0.0012, 0.005, 0.0006), BLACK_C, BLACK,
                M=Rz(a - math.pi / 2))
    with g.lvl(1):
        box(g, (dc[0] + 0.0065 * math.cos(0.35), dc[1] + 0.0065 * math.sin(0.35), 1.6097), (0.0026, 0.015, 0.0016), BLACK_C, BLACK,
            M=Rz(0.35 - math.pi / 2))
        cyl(g, (dc[0], dc[1], 1.6102), 0.003, 0.0025, 'z', BLACK_C, BLACK, n=8)
    # Geri getiriciler (iki yanda, altta; içi yüzer pistonlu): arka uçlarda seviye tapası kovanları ve tapalar (şekil 108)
    for s in (-1, 1):
        x = s * RP_X
        lathe(g, (x, RP_Y, 0), 'z', [(0.0165, -0.185), (RP_R, -0.185), (RP_R, 1.385), (RP_R - 0.005, 1.40), (0.0, 1.40)], n=24)
        lathe(g, (x, RP_Y, 0), 'z', [(0.0165, -0.40), (0.024, -0.40), (0.024, -0.19), (0.021, -0.185), (0.0165, -0.185)], STEEL_C, STEEL,
              n=16, closed=True)
        with g.lvl(1):
            for z in (-0.35, -0.30, -0.25):
                lathe(g, (x, RP_Y, 0), 'z', [(0.024, z - 0.0015), (0.0243, z - 0.0015), (0.0243, z + 0.0015), (0.024, z + 0.0015)], BLACK_C,
                      BLACK, n=16, closed=True)
        hexnut(g, (x, RP_Y - 0.024, -0.37), (0, -1, 0), 0.014, lvl=1)
    g.oil.append((tuple(g.world((0, RC_Y, -0.30))), 0.06))
    g.oil.append((tuple(g.world((0, RC_Y, 1.59))), 0.05))


def elev_arc(g, s):
    """Dişli yay: teknenin yan yüzüne cıvatalı gövde levhası (şekil 20: tekneye bitişik), muylu merkezli (diş ucu R 0,435)."""
    web = [pol(0.405, ph) for ph in [195 + 135 * i / 27 for i in range(28)]] + [(-0.15, -0.095)]
    plate(g, web, [], *xr(s, CW1, CW1 + 0.036), 'zy', bev=0.003)
    gear_sector(g, (s * GX, 0, 0), (1, 0, 0), ARC_R, 0.036, math.radians(221.5), math.radians(318.5), 40, 0.016, web=0.40)
    with g.lvl(1):
        for ph in (240, 270, 300):
            zz, yy = pol(0.33, ph)
            cyl(g, (s * GX, yy, zz), 0.016, 0.044, 'x', n=10)
    for zz in (-0.11, 0.03, 0.17, 0.31):
        pnut(g, (s * (CW1 + 0.036), -0.116, zz), (s, 0, 0), 0.016)


def rail(g, s):
    """Beşik uzantısı rayı (derin kiriş; yürüyüşte namlu bunun üstüne çekilir, uç gözleri arka kollara bağlanır): üstte parlak kızak
    yüzü (kama halkasının pabuçları üstünde kayar), iki kilit pimi deliği, yuvarlak uçta göz ve dış yüzde kilit pimi."""
    zc, yc = RAIL_Z, (RAIL_T + RAIL_B) / 2
    rr = (RAIL_T - RAIL_B) / 2
    out = [(-0.185, RAIL_B), (-0.185, RAIL_T)] + [pol(rr, 90 - 180 * i / 12, zc, yc) for i in range(13)]
    holes = [circle(zc, yc, 0.018, 14)] + [circle(-0.57, y, 0.011, 12) for y in (-0.148, -0.212)]
    plate(g, out, holes, *xr(s, CW0, CW1), 'zy', bev=0.004)
    boxr(Drop(g, DOWN), *xr(s, CW0 + 0.002, CW1 - 0.002), RAIL_T, RAIL_T + 0.003, zc + 0.01, -0.19, BRIGHT_C, BRIGHT)
    # Uç gözünün dış göbeği
    lathe(g, (s * CW1, yc, zc), (s, 0, 0), [(0.018, -0.001), (0.042, -0.001), (0.042, 0.004), (0.038, 0.007), (0.018, 0.007)], n=20,
          closed=True)
    with g.lvl(1):
        # Yürüyüş kilidi pimi (dışta, T kollu)
        cylp(g, (s * (CW1 - 0.002), RAIL_B + 0.075, -1.035), (s * (CW1 + 0.034), RAIL_B + 0.075, -1.035), 0.0075, STEEL_C, STEEL, n=8)
        cylp(g, (s * (CW1 + 0.034), RAIL_B + 0.075, -1.062), (s * (CW1 + 0.034), RAIL_B + 0.075, -1.008), 0.0055, STEEL_C, STEEL, n=8)
        cyl(g, (s * (CW1 + 0.004), RAIL_B + 0.075, -1.035), 0.016, 0.008, 'x', n=14, bev=0.002)
    for z in (-0.33, -0.80):
        rivet(g, (s * (CW0 + CW1) / 2, RAIL_B, z), (0, -1, 0), 0.0055)


def trunnion(g, s):
    """Muylu: teknenin yanında dökme muylu kulağı (yanın üstüne taşar), mil (yanak yataklarından geçer), uçta paralelkenar kolu
    (iki pim)."""
    lug = hulln([((0.0, 0.0), 0.066), ((-0.07, -0.115), 0.012), ((0.07, -0.115), 0.012)], 24)
    plate(g, lug, [], *xr(s, CW1, CW1 + 0.018), 'zy', bev=0.005)   # iç yüzü yanın üstünde açıkta: atılmaz
    cyl(g, (s * 0.198, 0, 0), 0.055, 0.144, 'x', STEEL_C, STEEL, n=24)
    pu, pl = pol(*PINS[0]), pol(*PINS[1])
    plate(g, hulln([((0.0, 0.0), 0.05), (pu, 0.024), (pl, 0.022)], 18), [], *xr(s, 0.270, 0.286), 'zy', bev=0.003)
    cyl(g, (s * 0.283, 0, 0), 0.05, 0.026, 'x', n=24, bev=0.004)
    hexnut(g, (s * 0.296, 0, 0), (s, 0, 0), 0.03, washer=True, lvl=1)
    for (zz, yy) in (pu, pl):
        cyl(g, (s * 0.310, yy, zz), 0.0065, 0.048, 'x', STEEL_C, STEEL, n=8)
        nut(g, (s * 0.321, yy, zz), (s, 0, 0), 0.014, washer=False)
        cyl(g, (s * 0.2925, yy, zz), 0.012, 0.013, 'x', STEEL_C, STEEL, n=12)


# ================================================================ geri tepen kısım (muylu ekseninde)
def recoil(g):
    with g.part('recoil'):
        breech(g)
        barrel(g)


def breech(g):
    """Kama halkası (JFA şekil 109): köşeli blok, sol üst köşesi büyük yuvarlak; arka kısmı dolu ve altta raylar arasına inen çene
    (mil tutucu somunu), ön kısmının altında silindirlerin geçtiği oyuk; iki yanda raylara basan bacaklar ve çelik pabuçlar. Yatay
    sürgülü kama (sağa açılır, sağdan taşar), ateşleme düzeni, kama açma kolu (sağda), kurma kolu (tepede sağda), solda mantar topuz,
    sol üstte iki saplama."""
    rear = [(-XR, YLEG), (-0.08, YLEG), (-0.08, -0.165), (0.08, -0.165), (0.08, YLEG), (XR, YLEG), (XR, YTOP), (-XR, YTOP)]
    plate(g, fillet(rear, [0.008, 0.006, 0.012, 0.012, 0.006, 0.008, 0.07, 0.02], 5), [], -0.55, -0.45, 'xy', bev=0.008)
    nr = 0.044
    ta = math.degrees(math.atan2(-0.010, math.sqrt(nr * nr - 0.0001)))
    arch = [(nr * math.cos(math.radians(t)), RC_Y + nr * math.sin(math.radians(t))) for t in [180 - ta - (180 - 2 * ta) * i / 14
                                                                                              for i in range(15)]]
    front = [(-XR, YLEG), (-0.086, YLEG), (-0.086, -0.066)] + arch + [(0.086, -0.066), (0.086, YLEG), (XR, YLEG), (XR, YTOP), (-XR, YTOP)]
    rad = [0.008, 0.004, 0.004] + [0] * len(arch) + [0.004, 0.004, 0.008, 0.07, 0.02]
    plate(g, fillet(front, rad, 5), [], -0.45, -0.19, 'xy', bev=0.008)
    # Kama (sağa açılır; sağdan taşan ucu) ve yuvasının çizgileri (arka yüz)
    wy0, wy1 = HB - 0.085, HB + 0.075
    boxr(g, -0.172, 0.12, wy0, wy1, -0.553, -0.43, D, STEEL, bev=0.004)
    with g.lvl(1):
        for yy in (wy1 + 0.0015, wy0 - 0.0015):
            boxr(g, -XR + 0.004, 0.122, yy - 0.0015, yy + 0.0015, -0.5535, -0.5505, DARK, BLACK)
        boxr(g, 0.1205, 0.1235, wy0 - 0.003, wy1 + 0.003, -0.5535, -0.5505, DARK, BLACK)
    # Ateşleme düzeni (kamanın arka yüzünde yuvarlak gövde) ve çekme ateşleme kolu
    cyl(g, (0, HB, -0.5565), 0.055, 0.007, 'z', D, STEEL, n=28, bev=0.002)
    cyl(g, (0, HB, -0.574), 0.03, 0.028, 'z', D, STEEL, n=18, bev=0.004)
    cyl(g, (0, HB, -0.594), 0.021, 0.014, 'z', STEEL_C, STEEL, n=14, bev=0.003)
    with g.lvl(1):
        lever(g, (0.03, HB, -0.582), (0.095, HB - 0.06, -0.61), 0.008, knob=0.013)
    # Kama açma kolu (sağda; halkanın yanındaki göbekten arkaya) ve tepedeki kurma kolu (sağda)
    cyl(g, (-0.1675, HB + 0.02, -0.30), 0.024, 0.045, 'x', D, STEEL, n=16, bev=0.003)
    lever(g, (-0.19, HB + 0.02, -0.30), (-0.19, HB - 0.02, -0.62), 0.010, knob=0.02)
    boxr(g, -0.095, -0.065, YTOP - 0.002, YTOP + 0.018, -0.53, -0.47, D, STEEL, bev=0.003)
    lever(g, (-0.08, YTOP + 0.018, -0.50), (-0.08, YTOP + 0.08, -0.535), 0.008, knob=0.014, lvl=1)
    # Solda mantar topuz, sol üstte iki saplama
    with g.lvl(1):
        cyl(g, (XR + 0.01, HB + 0.035, -0.51), 0.008, 0.022, 'x', STEEL_C, STEEL, n=10)
        sphere(g, (XR + 0.024, HB + 0.035, -0.51), 0.016, STEEL_C, STEEL, n=14, m=6)
    with g.lvl(2):
        for xx in (0.03, 0.068):
            cyl(g, (xx, YTOP + 0.003, -0.53), 0.007, 0.008, 'y', STEEL_C, STEEL, n=10, bev=0.0015)
    # Pabuçlar (bacakların altında; rayların parlak üst yüzünde kayar)
    for s in (-1, 1):
        boxr(g, *xr(s, 0.088, 0.106), -0.1155, YLEG + 0.002, -0.54, -0.20, STEEL_C, STEEL, bev=0.002)
    # Fren silindiri mili tutucu somunu (arka yüzde, çenenin üstünde); geri getirici milleri çenenin önünde bileziklerle biter
    hexnut(g, (0, RC_Y, -0.55), (0, 0, -1), 0.042, lvl=1)
    with g.lvl(1):
        cylp(g, (0, RC_Y, -0.452), (0, RC_Y, 1.30), 0.017, BRIGHT_C, BRIGHT, n=12)
        for s in (-1, 1):
            cylp(g, (s * RP_X, RP_Y, -0.452), (s * RP_X, RP_Y, 1.28), 0.015, BRIGHT_C, BRIGHT, n=12)
            cyl(g, (s * RP_X, RP_Y, -0.444), 0.021, 0.012, 'z', STEEL_C, STEEL, n=12, bev=0.002)
        cyl(g, (0, RC_Y, -0.444), 0.024, 0.012, 'z', STEEL_C, STEEL, n=12, bev=0.002)
    g.oil.append((tuple(g.world((0, RC_Y, -0.50))), 0.07))
    g.oil.append((tuple(g.world((0.0, HB, -0.56))), 0.06))


def barrel(g):
    """Namlu: arka bilezik, ceket (konik), ceket ucu bileziği ve kilit yarıkları, ince uç (konik), ağız kalınlaşması; ceketin alt
    yanlarında iki kızak pabucu (ceketten inen dik levha ve beşiğin parlak üst yüzünde kayan taban; Sumatra fotoğrafı)."""
    prof = [(0.0, -0.19), (0.086, -0.19), (0.086, -0.15), (0.083, -0.145), (0.069, 1.62), (0.073, 1.625), (0.073, 1.658), (0.066, 1.665),
            (0.053, 1.672), (0.0525, 1.69), (0.049, 2.69), (0.053, 2.715), (0.053, 2.755), (0.051, 2.765), (0.0375, 2.765)]
    lathe(g, (0, HB, 0), 'z', prof, n=36)
    lathe(g, (0, HB, 0), 'z', [(0.0375, 2.765), (0.0375, 2.50), (0.0, 2.50)], BRIGHT_C, BRIGHT, n=24)
    with g.lvl(1):
        for i in range(8):
            a = 2 * math.pi * i / 8
            box(g, (0.0725 * math.cos(a), HB + 0.0725 * math.sin(a), 1.641), (0.003, 0.012, 0.03), DARK, BLACK, M=Rz(a))
    clip = [(0.055, YT + 0.005), (0.104, YT + 0.005), (0.104, YT + 0.017), (0.078, YT + 0.021), (0.070, 0.050), (0.055, 0.050)]
    for s in (-1, 1):
        plate(g, clip if s > 0 else mirror_x(clip), [], 1.12, 1.34, 'xy', bev=0.003)
        with g.lvl(2):
            for z in (1.15, 1.31):
                pnut(g, (s * 0.091, YT + 0.0187, z), (0, 1, 0), 0.011)


# ================================================================ paralelkenar: çubuklar (öteler) ve ön kollar (lp)
def rod(g, A, B):
    """Çubuk: arka ve ön gözler (pim ekseni x), yuvarlak gövde, ön uçta ayar somunu."""
    u = (A - B).normalized()
    for P, k in ((B, 1), (A, -1)):
        cyl(g, P, 0.018, 0.022, 'x', n=16, bev=0.003)
        cylp(g, P + u * k * 0.012, P + u * k * 0.04, 0.012, n=10)
    cylp(g, B + u * 0.038, A - u * 0.038, 0.0095, n=10)
    with g.lvl(1):
        q = A - u * 0.11
        cylp(g, q - u * 0.012, q + u * 0.012, 0.0125, STEEL_C, STEEL, n=6)
    g.oil.append((tuple(B), 0.03))


def front_lever(g, s):
    """Ön kol (yelpaze göbeğinde, beşikle aynı açıyla döner): iki pim, mil, dışta yükseliş ibresi."""
    F = (F_Z, F_Y)
    au, al = pol(*PINS[0], F_Z, F_Y), pol(*PINS[1], F_Z, F_Y)
    plate(g, hulln([(F, 0.034), (au, 0.022), (al, 0.02)], 18), [], *xr(s, 0.334, 0.350), 'zy', bev=0.003)
    for (zz, yy) in (au, al):
        cyl(g, (s * 0.313, yy, zz), 0.0065, 0.046, 'x', STEEL_C, STEEL, n=8)
        nut(g, (s * 0.299, yy, zz), (-s, 0, 0), 0.014, washer=False)
        cyl(g, (s * 0.3275, yy, zz), 0.012, 0.013, 'x', STEEL_C, STEEL, n=12)
    # Mil (göbek yatağından geçer) ve kol göbekleri
    cyl(g, (s * 0.368, F_Y, F_Z), 0.014, 0.068, 'x', STEEL_C, STEEL, n=12)
    cyl(g, (s * 0.3415, F_Y, F_Z), 0.03, 0.019, 'x', n=20, bev=0.003)
    cyl(g, (s * 0.385, F_Y, F_Z), 0.026, 0.014, 'x', n=20, bev=0.003)
    nut(g, (s * 0.392, F_Y, F_Z), (s, 0, 0), 0.02, washer=False, lvl=1)
    # İbre: göbekten arkaya (0°'de yatay), ucunda parlak gösterge dili; önde kısa karşı kol
    x0, x1 = xr(s, 0.379, 0.386)
    hexa(g, [(x0, F_Y - 0.013, F_Z), (x1, F_Y - 0.013, F_Z), (x1, F_Y + 0.013, F_Z), (x0, F_Y + 0.013, F_Z),
             (x0, F_Y - 0.007, F_Z - 0.255), (x1, F_Y - 0.007, F_Z - 0.255), (x1, F_Y + 0.007, F_Z - 0.255), (x0, F_Y + 0.007, F_Z - 0.255)],
         bev=0.0015)
    hexa(g, [(x0, F_Y - 0.007, F_Z - 0.255), (x1, F_Y - 0.007, F_Z - 0.255), (x1, F_Y + 0.007, F_Z - 0.255), (x0, F_Y + 0.007, F_Z - 0.255),
             (x0, F_Y - 0.0008, F_Z - 0.284), (x1, F_Y - 0.0008, F_Z - 0.284), (x1, F_Y + 0.0008, F_Z - 0.284), (x0, F_Y + 0.0008, F_Z - 0.284)],
         BRIGHT_C, BRIGHT)
    hexa(g, [(x0, F_Y - 0.011, F_Z), (x1, F_Y - 0.011, F_Z), (x1, F_Y + 0.011, F_Z), (x0, F_Y + 0.011, F_Z),
             (x0, F_Y - 0.014, F_Z + 0.035), (x1, F_Y - 0.014, F_Z + 0.035), (x1, F_Y + 0.014, F_Z + 0.035), (x0, F_Y + 0.014, F_Z + 0.035)],
         bev=0.0015)


def linkage(g):
    for s in (-1, 1):
        for (r_, ph) in PINS:
            bz, by = pol(r_, ph, TZ, TY)
            az, ay = pol(r_, ph, F_Z, F_Y)
            B = Vector((s * RX, by, bz))
            A = Vector((s * RX, ay, az))
            u = (A - B).normalized()
            L = (A - B).length
            la, lb = g.link(tuple(B + u * FAR), tuple(B))
            with g.part(lb):
                rod(g, A, B)
            # Gizli işaret: çubuk B ile ötelenirken 'la' yalnız dik yönde kayar; çubuk boyunca göreli kayma dlo…dhi, işaret
            # bu aralığın ortasına göre konur, hep çubuğun içinde kalır.
            ds = []
            for k in range(86):
                bzk, byk = pol(r_, ph - k, TZ, TY)
                ds.append((bzk - bz) * u.z + (byk - by) * u.y)
            dlo, dhi = min(ds), max(ds)
            m = B + u * ((L + dlo + dhi) * 0.5)
            with g.part(la):
                box(g, tuple(m), (0.003, 0.003, 0.003), STEEL_C, STEEL)
            print(f'cubuk {s:+d} R{r_}: boy {L:.3f}, gorece kayma {dlo:.3f}..{dhi:.3f}')
    for s in (-1, 1):
        lp = g.parallel((s * 0.35, F_Y, F_Z))
        with g.part(lp):
            front_lever(g, s)
