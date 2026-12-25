# falcon: Vickers/BMARC Falcon (1970), İngiliz kendi yürür uçaksavar prototipi: FV433 Abbot ön üretim gövdesinde kapalı kaynaklı
# taret, iki yanda 30 mm Hispano-Suiza HSS 831L (tek prototip, hizmete girmedi). Yalnız dış görünüş ve hareketli parçalar.
# Kaynaklar ve ölçüler: scratchpad arac/veri/falcon.md, arac/cikti/falcon/plan.md. Ölçüler kullanıcının beş görselinden çözülen
# kameralarla okundu, gerçek fotoğraflarla (üç fotoğraf ve üreticinin çizimi) denetlendi.
#   - base: alt gövde, eteksi sac (flanş) ve üstündeki güverte kutusu, tel örgülü yan gözler, çamurluk şeridi ve yan etekler,
#     yürüyüş takımı ve palet (_abbot.py), motor ızgaraları, sürücü kapağı ve görüş kutusu, susturucu, lambalar, kaldırma
#     kulakları ve çekme halatı, yedek baklalar, arka kapı, taret halkası.
#   - yaw: yassı yüzlü kaynaklı taret, topların arasındaki orta gövde, iki periskop başlığı, tavan kapakları, anten kutuları,
#     boş kovan deliklerinin kaynaklı çerçevesi.
#   - pitch: top kutuları, yarığı kapatan delikli kavisli sac, muylu diskleri (boş kovan kapakları topla birlikte döner).
#   - recoil: kaburgalı kovanlı, yivli iki namlu.
# Eksenler: +x aracın solu, y yukarı, z ileri; yer y = 0; köken taretin dönüş ekseni.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _abbot as A
from _abbot import *  # noqa: F401,F403

BOYA = 0x3D4630                              # parlak Deep Bronze Green, BS 381C No. 224
PITCH = (0.0, 2.175, 0.555)
GX = 0.484                                   # namluların yandan uzaklığı
TIPS = [(-GX, 0.0, 2.942), (GX, 0.0, 2.942)]
BARREL = [(1.000, 0.0412), (1.430, 0.0380), (1.785, 0.0347), (2.140, 0.0318), (2.485, 0.0282), (2.513, 0.0268)]     # yivli gövde: z, yarıçap


TIP = TIPS[0]
RECOIL = (0.055, 0.055)
ELEV = (-10.0, 85.0)
LOD_TRIS = (26000, 4600)
BEVEL = 0.008
SHARP = 38
WEAR = 0.66
SOOT = 0.45
PRIMER = 0x574334
RUST = 0x50361F
DUST = 0x7D715B                              # koşucunun üst yüz tozu: ince, sıcak film (asıl toz ve çamur boya kancasında, altta)
MUD = 0x4C4030

DUST_C = 0x7C6F57                            # alt gövdedeki toz


FADE_C = 0x5A4E37                            # solmuş, ısınmış üst ton: altındaki yeşille birlikte boz zeytin (~0x4F4A34)


MESH_C = 0x39412D                            # genleştirilmiş tel örgü (deseni boya kancası çizer)
GUARD_C = 0x3B432F                           # far koruyucusunun kare teli
WHITE_C = 0xC8C6BA                           # genişlik çubukları
AMBER_C = 0xB4501E
GLASS_L = 0x5A6068                           # periskop camı
IN_C = 0x1B1D18                              # içerisi (karanlık boşluk)
FX, BX = 1.325, 1.204                        # flanş ve güverte kutusu yarı eni
ROPE_C = 0x2B2723                            # çekme halatı (yağlı, koyu)


RUSTY_C = 0x4A3226                           # paslı mandallar
LINK_C = 0x2B2B2C                            # güvertedeki yedek baklalar: koyu çelik
WIND_C = 0x6A666C                            # sürücünün görüş penceresi
HINGE_C = 0x46412F                           # tavan kapaklarının koyulmuş menteşeleri
PIPE_C = 0x3A3026                            # egzoz dirseği (arkadaki boru 0x2C2723)


ZB = 2.36                                    # güvertenin öne eğildiği yer
TH = math.atan(0.2)


XN = 1.045                                   # güverte kutusunun sol ön duvarı (susturucunun arkası)


GF = [(-0.230, 3.600), (-0.230, 3.150), (-0.170, 3.050), (1.020, 3.050), (1.020, 3.600)]     # ön ızgara (x, z)


GR = [[(-0.110, 1.245), (0.310, 1.245), (0.310, 1.800), (-0.110, 1.800)], [(0.350, 1.245), (1.020, 1.245), (1.020, 1.800), (0.350, 1.800)]]


def yf(z):
    """Flanş sacının üst yüzü (arkaya doğru yükselir)."""
    return 1.133 + (3.78 - z) * 0.0541


def yd(z):
    return 1.52 if z <= ZB else 1.52 - 0.2 * (z - ZB)


def D(x, z, h=0.0):
    """Güverteye oturan çerçeve: yerel y güvertenin normali, yerel z ileri (eğim boyunca)."""
    return Tr(x, yd(z), z) @ (Rx(TH) if z > ZB else ID) @ Tr(0, h, 0)


def facet(g, pts, holes=(), ref=(0.0, 2.05, -0.1), out=None, **k):
    """Düz çokgen; dışa yönü Newell normalinden, ref noktasından uzağa."""
    P = [Vector(p) for p in pts]
    n = Vector((0, 0, 0))
    for i in range(len(P)):
        a, b = P[i], P[(i + 1) % len(P)]
        n += Vector(((a.y - b.y) * (a.z + b.z), (a.z - b.z) * (a.x + b.x), (a.x - b.x) * (a.y + b.y)))
    n.normalize()
    c = sum(P, Vector((0, 0, 0))) / len(P)
    d = Vector(out) if out is not None else c - Vector(ref)
    if n.dot(d) < 0:
        n = -n
    poly(g, [pts] + list(holes), n, **k)
    return n


def mx(p):
    return (-p[0], p[1], p[2])


def bump(g, M, hx, hz, h, inset, col=None, cls=PAINT, lvl=None):
    """Alçak kesik piramit kabartma (tek UV adası): yerel x, z tabanı, y yukarı."""
    bm = bmesh.new()
    B = [bm.verts.new(v) for v in ((-hx, 0, -hz), (hx, 0, -hz), (hx, 0, hz), (-hx, 0, hz))]
    ix, iz = min(inset, hx * 0.8), min(inset, hz * 0.8)
    T = [bm.verts.new(v) for v in ((-hx + ix, h, -hz + iz), (hx - ix, h, -hz + iz), (hx - ix, h, hz - iz), (-hx + ix, h, hz - iz))]
    fs = [bm.faces.new(T)] + [bm.faces.new((B[i], B[(i + 1) % 4], T[(i + 1) % 4], T[i])) for i in range(4)]
    for f in fs:
        f.normal_update()
        if f.normal.dot(f.calc_center_median() - Vector((0, -1, 0))) < 0:
            f.normal_flip()
    with g.at(M):
        g.put(bm, col, cls, lvl=lvl)


def dbox(g, x0, x1, y0, y1, z0, z1, col=None, cls=PAINT, bev=0.0, lvl=None, down=(0, -1, 0), pat=None):
    """Tabanı (yerel down yönü) atılmış kutu: bir yüzeye oturan parça."""
    w = [tuple(g.wdir(d)) for d in ([down] if not isinstance(down[0], tuple) else down)]
    boxr(Drop(g, *w), x0, x1, y0, y1, z0, z1, col, cls, bev, pat=pat, lvl=lvl)


def zyM(x, s=1):
    """Yerel (x, y) → (z, y) düzlemi x sabitinde; yerel z dışa (s: +1 sola bakar)."""
    return basis((x, 0, 0), (s, 0, 0), (0, 1, 0))


def zyp(pts, s=1):
    """(z, y) noktaları zyM çerçevesinin yerel (x, y)'sine."""
    return [(-s * z, y) for (z, y) in pts]


def lid(g, at, q, inner, t, n):
    """İnce sac: görünen yüzü ayrı tek levha, kenarı düzey 1, arkası düzey 2 (kapalı ince levha orta görünüşte yüzünü yitiriyor).
    at(q, h): düzlemdeki noktayı h yüksekliğinde verir; inner: arkada bir parçaya oturan yer (orada arka yüz yok)."""
    c = sum((Vector(at(p, 0.0)) for p in q), Vector()) / len(q)
    poly(g, [[at(p, t) for p in q]], n)
    e = q + [q[0]]
    strip(g, [at(p, 0.0) for p in e], [at(p, t) for p in e], lambda p: (p - c) - Vector(n) * (p - c).dot(Vector(n)), lvl=1)
    poly(g, [[at(p, 0.0) for p in q]] + ([[at(p, 0.0) for p in inner]] if inner else []), tuple(-v for v in n), lvl=2)


def side_poly(g, pts, x, s, holes=(), **k):
    poly(g, [[(x, y, z) for (z, y) in lp] for lp in [pts] + list(holes)], (s, 0, 0), **k)


# ================================================================ gövde
def hull(g):
    """Alt gövde, yan göz tabanı, flanş ve güverte kutusu (sol önde susturucu girintisi buruna kadar sürer)."""
    zr, zf, zn = -1.26, 3.62, 3.45
    P = lambda pts, out, **k: poly(g, [pts], out, **k)
    # karın, alt ön levha, dik ön levha
    P([(-0.70, 0.40, zr), (0.70, 0.40, zr), (0.70, 0.40, zn), (-0.70, 0.40, zn)], (0, -1, 0))
    P([(-0.70, 0.40, zn), (0.70, 0.40, zn), (0.80, 0.72, zf), (-0.80, 0.72, zf)], (0, -0.4, 1))
    P([(-0.90, 0.80, zf), (-0.80, 0.72, zf), (0.80, 0.72, zf), (0.90, 0.80, zf), (0.90, 1.13, zf), (-0.90, 1.13, zf)], (0, 0, 1))
    for s in A.sides(g):
        P([(0.70, 0.40, zr), (0.70, 0.40, zn), (0.759, 0.72, zf), (0.81, 1.0, zf), (0.81, 1.0, zr)], (1, -0.18, 0))
        # burun yanı (zincir dişlisinin üstünde genişler)
        P([(0.90, 0.80, zf), (0.90, 1.0, zf), (0.90, 1.0, 3.52), (0.90, 0.80, 3.52)], (1, 0, 0))
        P([(0.759, 0.72, zf), (0.80, 0.72, zf), (0.90, 0.80, zf), (0.90, 0.80, 3.52), (0.759, 0.72, 3.52)], (0.3, -1, 0))
        # yan gözün tabanı ve iç duvarı (tel örgünün arkası), ön ve arka kapağı
        P([(0.81, 1.0, zr), (1.312, 1.0, zr), (1.312, 1.0, 3.70), (0.90, 1.0, 3.70), (0.90, 1.0, zf), (0.81, 1.0, zf)], (0, -1, 0))
        side_poly(g, [(zr + 0.06, 1.095), (3.62, 1.095), (3.62, yf(3.62)), (zr + 0.06, yf(zr + 0.06))], 1.235, 1, col=IN_C, cls=BLACK, lvl=1)
        P([(0.90, 0.99, zf), (1.312, 0.99, zf), (1.312, 1.13, zf), (0.90, 1.13, zf)], (0, 0, 1))
    # arka levha
    P([(-1.15, 1.41, zr), (1.15, 1.41, zr), (1.15, 1.0, zr), (0.81, 1.0, zr), (0.70, 0.40, zr), (-0.70, 0.40, zr), (-0.81, 1.0, zr), (-1.15, 1.0, zr)],
      (0, 0, -1))
    for s in A.sides(g):                        # arka köşe: yan gözün arka ucu
        P([(1.15, 1.0, zr), (1.312, 1.0, zr), (1.312, 1.095, -1.18), (1.312, yf(-1.12), -1.12), (1.15, yf(-1.20), zr)], (0.3, 0, -1))
    # flanş sacı: üst yüz (kutunun ayak izi delik), kenar, çıkıntıların altı
    zF, zR = 3.785, -1.435
    z0 = 1.23
    o = [(-FX, yf(zR), zR), (FX, yf(zR), zR), (FX, yf(zF), zF), (-FX, yf(zF), zF)]
    fz = [(-BX, -1.23), (BX, -1.23), (BX, z0), (XN, z0), (XN, 3.63), (-1.13, 3.63), (-BX, 3.48)]
    poly(g, [o, [(x, yf(z), z) for x, z in fz]], (0, 1, 0.054))
    t = 0.010
    ed = o + [o[0]]
    strip(g, ed, [(x, y - t, z) for (x, y, z) in ed], lambda c: (c.x if abs(c.x) > 1.3 else 0, 0, (c.z - 1.2) if abs(c.x) < 1.3 else 0))
    dn = (0, -1, -0.054)
    for a, b in ((3.62, zF), (zR, -1.26)):
        P([(-FX, yf(a) - t, a), (FX, yf(a) - t, a), (FX, yf(b) - t, b), (-FX, yf(b) - t, b)], dn)
    # güverte kutusu: üst sac (arkada taret halkasının altındaki ikinci sac 6 mm yüksek; ızgaraların yeri delik)
    zr, zc = -1.23, 1.21
    P([(-BX, 1.526, zr), (BX, 1.526, zr), (BX, 1.526, zc), (-BX, 1.526, zc)], (0, 1, 0))
    P([(-BX, 1.52, zc), (BX, 1.52, zc), (BX, 1.526, zc), (-BX, 1.526, zc)], (0, 0, 1), lvl=1)
    flat = [(-BX, 1.52, zc), (BX, 1.52, zc), (BX, 1.52, z0), (XN + 0.015, 1.52, z0), (XN + 0.015, 1.52, ZB), (-BX, 1.52, ZB)]
    poly(g, [flat] + [[(x, 1.52, z) for x, z in q] for q in GR], (0, 1, 0))
    Y = lambda x, z, h=0.0: (x, yd(z) + h, z)
    XE = XN + 0.015                             # güverte sacının kenarı duvardan 15 mm taşar
    poly(g, [[Y(-BX, ZB), Y(XE, ZB), Y(XE, 3.63), Y(-1.13, 3.63), Y(-BX, 3.48)], [Y(x, z) for x, z in GF]], (0, 1, 0.2))
    side_poly(g, [(zr, yf(zr)), (zr, 1.526), (zc, 1.526), (zc, 1.52), (ZB, 1.52), (3.48, yd(3.48)), (3.48, yf(3.48))], -BX, -1)
    side_poly(g, [(zr, yf(zr)), (zr, 1.526), (zc, 1.526), (zc, 1.52), (z0, 1.52), (z0, yf(z0))], BX, 1)
    P([(-BX, yf(3.48), 3.48), (-1.13, yf(3.63), 3.63), (-1.13, yd(3.63), 3.63), (-BX, yd(3.48), 3.48)], (-1, 0, 0.5))
    P([(-1.13, yf(3.63), 3.63), (XN, yf(3.63), 3.63), (XN, yd(3.63) - 0.002, 3.63), (XE, yd(3.63), 3.63), (-1.13, yd(3.63), 3.63)], (0, 0, 1))
    P([(-BX, yf(zr), zr), (BX, yf(zr), zr), (BX, 1.526, zr), (-BX, 1.526, zr)], (0, 0, -1))
    # sol ön duvar: üstte güverte sacının kenarı (35 mm), altta duvar; girintinin arka yüzü
    zw = [z0, ZB, 3.63]
    strip(g, [(XE, yd(z), z) for z in zw], [(XE, yd(z) - 0.035, z) for z in zw], (1, 0, 0))
    strip(g, [(XE, yd(z) - 0.035, z) for z in zw], [(XN, yd(z) - 0.035, z) for z in zw], (0, -1, 0), lvl=1)
    side_poly(g, [(z0, yf(z0)), (3.63, yf(3.63)), (3.63, yd(3.63) - 0.035), (ZB, 1.52 - 0.035), (z0, 1.52 - 0.035)], XN, 1)
    P([(XN, yf(z0), z0), (BX, yf(z0), z0), (BX, 1.52, z0), (XN, 1.52, z0)], (0, 0, 1))
    # kaynak dikişleri: kutunun dibi, ön kenarlar
    weld(g, [(-BX - 0.001, yf(3.48) + 0.002, 3.48), (-BX - 0.001, yf(zr) + 0.002, zr)], 0.007)
    weld(g, [(BX + 0.001, yf(z0) + 0.002, z0 - 0.01), (BX + 0.001, yf(zr) + 0.002, zr)], 0.007)
    weld(g, [(XN + 0.001, yf(2.74) + 0.002, 2.74), (XN + 0.001, yf(3.63) + 0.002, 3.631), (-1.131, yf(3.63) + 0.002, 3.631), (-BX - 0.001, yf(3.48) + 0.002, 3.48)], 0.007)
    weld(g, [Y(XN, 3.632), Y(-1.13, 3.632), Y(-BX - 0.002, 3.48)], 0.007)


def silencer(g):
    """Sol öndeki susturucu gömleği: üstü yuvarlak yatık sac, V kuşaklar; önde flanşlı egzoz dirseği."""
    z0, z1, zm = 1.232, 2.60, 1.905
    top = [(XN + 0.006, 1.452), (1.070, 1.478), (1.095, 1.489), (1.120, 1.487), (1.140, 1.474), (1.152, 1.452)]
    prof = lambda z: top + [(1.203, yf(z) + 0.012), (1.203, yf(z))]
    for a, b in ((z0, zm - 0.004), (zm + 0.004, z1)):
        strip(g, [(x, y, a) for x, y in prof(a)], [(x, y, b) for x, y in prof(b)], lambda c: (c.x - 1.06, max(0.0, c.y - 1.44) * 3, 0))
    strip(g, [(x - 0.004, y - 0.004, zm - 0.005) for x, y in prof(zm)], [(x - 0.004, y - 0.004, zm + 0.005) for x, y in prof(zm)],
          lambda c: (c.x - 1.06, max(0.0, c.y - 1.44) * 3, 0), col=IN_C, cls=BLACK, lvl=1)
    poly(g, [[(x, y, z1) for x, y in prof(z1)] + [(XN + 0.006, yf(z1), z1)]], (0, 0, 1))
    # dış yüz çerçevesi: yerel x geri (−z), y eğik yüz boyunca yukarı
    p0, p1 = Vector((1.203, yf(1.9) + 0.012, 1.9)), Vector((1.152, 1.452, 1.9))
    up = (p1 - p0).normalized()
    n = Vector((up.y, -up.x, 0))
    H_ = (p1 - p0).length
    M = basis(tuple(p0 + n * 0.0005), n, up)
    with g.at(M):
        for zc_ in ((z0 + zm) / 2, (zm + z1) / 2):
            xc = -(zc_ - 1.9)
            for sx in (1, -1):
                a, b = Vector((xc + sx * 0.265, H_ * 0.88, 0)), Vector((xc + sx * 0.012, H_ * 0.18, 0))
                d = (b - a).normalized()
                q = Vector((-d.y, d.x, 0))
                pts = [a - d * 0.02 + q * 0.014, a - d * 0.02 - q * 0.014, b + d * 0.02 - q * 0.014, b + d * 0.02 + q * 0.014]
                plate(Drop(g, tuple(g.wdir((0, 0, -1)))), [(p.x, p.y) for p in pts], [], 0.0, 0.006, 'xy', lvl=1)
                for p in (a, b):
                    nut(g, (p.x, p.y, 0.006), (0, 0, 1), 0.022)
    # egzoz dirseği: flanş ve motor bölmesine dönen kalın boru
    c = (1.122, 1.330)
    with g.lvl(1):
        prism(g, [(c[0] + 0.066 * math.cos(a), c[1] + 0.066 * math.sin(a)) for a in [math.pi * k / 7 for k in range(14)]], 2.602, 2.620, 'xy')
        prism(g, [(c[0] + 0.066 * math.cos(a), c[1] + 0.066 * math.sin(a)) for a in [math.pi * k / 7 for k in range(14)]], 2.624, 2.638, 'xy')
    tube(g, rounded([(c[0], c[1], 2.62), (c[0], c[1], 2.720), (1.035, c[1] + 0.012, 2.755)], 0.075), 0.050, PIPE_C, STEEL, n=16, caps=False)
    with g.lvl(2):
        for a in (0.5, 1.75, 3.0, 4.25, 5.5):
            nut(g, (c[0] + 0.057 * math.cos(a), c[1] + 0.057 * math.sin(a), 2.638), (0, 0, 1), 0.017)


def bays(g):
    """Yan gözler: flanşla çamurluk şeridi arasındaki tel örgülü çerçeveler; şerit, etek sacları, kabartmalar, cıvatalar."""
    XM, XF = 1.306, 1.318
    zs = -1.14
    for s in A.sides(g):
        right = s < 0
        posts = [2.09, 1.58, 1.05, 0.54, -0.03, -0.60]
        # üst ve alt çerçeve çubuğu, dikmeler (z 2.09 ve 0.54'te ikili)
        zf_ = 3.58 if right else 2.80
        hexa(g, [(1.300, yf(z) - 0.034, z) if k == 0 else (XF, yf(z) - 0.034, z) if k == 1 else (XF, yf(z) - 0.0145, z) if k == 2 else (1.300, yf(z) - 0.0145, z)
                 for z in (-1.13, zf_) for k in range(4)])
        boxr(g, 1.300, XF, 1.095, 1.112, -1.16, zf_)
        for z in posts:
            w = 0.034 if z in (2.09, 0.54) else 0.020
            dbox(g, 1.300, XF + 0.002, 1.108, yf(z) - 0.030, z - w / 2, z + w / 2, down=((0, -1, 0), (0, 1, 0)))
        hexa(g, [(x, y, z) for (y, z) in ((1.108, -1.172), (yf(-1.13) - 0.030, -1.135)) for (x, z) in ((1.300, z), (XF, z), (XF, z + 0.022), (1.300, z + 0.022))])
        # tel örgü
        for za, zb in zip([-1.15] + posts[::-1], posts[::-1] + [zf_]):
            if not right and za > 2.0:
                continue
            m = [(XM, 1.105, za), (XM, 1.105, zb), (XM, yf(zb) - 0.022, zb), (XM, yf(za) - 0.022, za)]
            poly(g, [m], (1, 0, 0), col=MESH_C)
        if not right:                          # solda önde: kapalı sac ve gömülü göz
            side_poly(g, [(2.10, 1.105), (2.79, 1.105), (2.79, yf(2.79) - 0.02), (2.10, yf(2.10) - 0.02)], 1.262, 1, lvl=1)
            side_poly(g, [(2.79, 1.095), (3.62, 1.095), (3.62, yf(3.62) - 0.012), (2.79, yf(2.79) - 0.012)], 1.290, 1)
        # çamurluk şeridi: üst yüz, dış yüz (altı eteğe biner)
        poly(g, [[(1.235, 1.095, -1.20), (1.324, 1.095, -1.14), (1.324, 1.095, 3.68), (1.235, 1.095, 3.68)]], (0, 1, 0))
        side_poly(g, [(-1.14, 1.012), (3.68, 1.012), (3.68, 1.095), (-1.14, 1.095)], 1.324, 1)
        poly(g, [[(1.316, 1.012, -1.14), (1.324, 1.012, -1.14), (1.324, 1.012, 3.68), (1.316, 1.012, 3.68)]], (0, -1, 0), lvl=1)
        with g.lvl(2):
            for k in range(15):
                nut(g, (1.324, 1.052, -1.02 + k * 0.330), (1, 0, 0), 0.019)
            for k in range(9):                 # döner tutucular ve flanş altı kulakları
                z = -0.85 + k * 0.46
                dbox(g, 1.300, 1.330, 1.095, 1.106, z - 0.026, z + 0.026)
                if yf(z + 0.12) > 1.16:
                    boxr(g, 1.312, 1.327, yf(z + 0.12) - 0.030, yf(z + 0.12) - 0.012, z + 0.108, z + 0.132)
        # etek sacları (ince: ön yüz ve kenarları bir ada, arka yüz ayrı)
        M = zyM(XF)
        T_ = 0.006
        for a, b in ((-1.137, 0.219), (0.225, 1.587), (1.593, 2.972)):
            plate2s(g, zyp([(a, 0.768), (b, 0.768), (b, 1.02), (a, 1.02)]), [], T_, M)
        plate2s(g, zyp([(2.978, 0.768), (3.200, 0.715), (3.520, 0.590), (3.855, 0.830), (3.716, 1.000), (3.700, 1.02), (2.978, 1.02)]), [], T_, M)
        plate2s(g, zyp([(-1.143, 0.768), (-1.143, 1.015), (-1.168, 1.013), (-1.247, 0.995), (-1.342, 0.889), (-1.405, 0.770)]), [], T_, M)
        # yatay pres kabartmalar (arka dört öbek, iki sıra)
        for (a, b) in ((-1.06, -0.52), (-0.43, 0.18), (0.27, 0.87), (0.95, 1.53)):
            for y in (0.945, 0.866):
                bump(g, basis((XF + T_ / 2, y, (a + b) / 2), (0, 0, 1), (1, 0, 0)), 0.018, (b - a) / 2, 0.007, 0.011, lvl=1)
        with g.lvl(2):
            for z in (2.975, 1.59, 0.222, -1.14):
                for y in (0.985, 0.895, 0.800):
                    for dz in ((-0.022,) if z > 0 else (0.022,)):
                        nut(g, (XF + T_ / 2, y, z + dz), (1, 0, 0), 0.017)
        if right:                              # basamak: iki lama ve alt çubuk
            for z in (2.53, 2.69):
                boxr(g, 1.326, 1.333, 0.720, 1.050, z - 0.014, z + 0.014, bev=0)
                hexa(g, [(x, 0.720, zz) for (x, zz) in ((1.326, z - 0.014), (1.333, z - 0.014), (1.333, z + 0.014), (1.326, z + 0.014))]
                     + [(x + 0.024, 0.665, zz) for (x, zz) in ((1.326, z - 0.008), (1.333, z - 0.008), (1.333, z + 0.008), (1.326, z + 0.008))])
                with g.lvl(2):
                    nut(g, (1.333, 1.030, z), (1, 0, 0), 0.014)
                    nut(g, (1.333, 0.80, z), (1, 0, 0), 0.014)
            cylp(g, (1.353, 0.662, 2.515), (1.353, 0.662, 2.705), 0.009, n=8)


# ================================================================ ön yüz
def front(g):
    """Ön yüz: ince tampon rafı ve köşe levhaları, lamba kutuları, tel koruyuculu farlar, korna ve boruları, kısa ön çamurluk,
    kaldırma kulakları, köşe tapaları ve beyaz genişlik çubukları."""
    zb, yt, yb = 3.84, 1.044, 1.036
    # tampon rafı: ince sac (üst, ön kenar, alt)
    poly(g, [[(-1.324, yt, 3.50), (-1.0, yt, 3.50), (-1.0, yt, 3.62), (1.0, yt, 3.62), (1.0, yt, 3.50), (1.324, yt, 3.50), (1.324, yt, zb), (-1.324, yt, zb)]], (0, 1, 0))
    poly(g, [[(-1.33, yb, zb), (1.33, yb, zb), (1.33, yt, zb), (-1.33, yt, zb)]], (0, 0, 1))
    poly(g, [[(-1.324, yb, 3.62), (1.324, yb, 3.62), (1.324, yb, zb), (-1.324, yb, zb)]], (0, -1, 0))
    for s in A.sides(g):
        # köşe levhası: rafla flanş arasında
        plate2s(g, zyp([(3.685, yb), (zb, yb), (zb, 1.090), (3.735, yf(3.735) - 0.011), (3.585, yf(3.585) - 0.011), (3.585, 1.097), (3.685, 1.097)]), [], 0.006, zyM(1.327))
        # lamba kutusu (park beyaz, sinyal turuncu)
        x0, x1 = 1.151, 1.328
        A.open_box(_Rot(g), x0, x1, 0, 0.10, 0.943, 1.032, 0.006)
        for x, col, cl in ((1.289, 0xD6D8D2, GLASS), (1.204, AMBER_C, GLASS)):
            lathe(g, (x, 0.988, 3.738), 'z', [(0.036, 0.0), (0.034, 0.040), (0.026, 0.060), (0.012, 0.070), (0.0, 0.072)], col, cl, n=14)
            with g.lvl(2):
                for a in (0.4, 2.0, 3.55, 5.1):
                    dbox(g, x + 0.034 * math.cos(a) - 0.004, x + 0.034 * math.cos(a) + 0.004, 0.988 + 0.034 * math.sin(a) - 0.004,
                         0.988 + 0.034 * math.sin(a) + 0.004, 3.735, 3.782, STEEL_C, STEEL, down=(0, 0, -1))
        # kısa ön çamurluk (gerçek araçta uzun lastik paçalık yok)
        Mm = basis((1.106, 0.915, 3.7855), (0, 0.139, 0.17), (0, 0.17, -0.139))
        hL = math.hypot(0.139, 0.17) / 2
        plate2s(g, [(-0.212, -hL), (0.212, -hL), (0.212, hL), (-0.212, hL)], [], 0.006, Mm)
        poly(g, [[(0.894, 1.0, 3.70), (0.894, 1.03, 3.70), (0.894, 1.03, 3.62), (0.894, 0.80, 3.62), (0.894, 0.83, 3.852)]], (-1, 0, 0), lvl=1)
        with g.lvl(2):
            for x in (0.94, 1.27):
                nut(g, tuple(Mm @ Vector((1.106 - x, hL * 0.62, 0.003))), (0, 0.139, 0.17), 0.018)
        # rafın önüne sarkan levhacıklar (üstte kıvrık)
        for x in (1.055, 0.635):
            boxr(g, x - 0.055, x + 0.055, 0.984, yt + 0.006, zb - 0.002, zb + 0.008)
            dbox(g, x - 0.055, x + 0.055, yt, yt + 0.006, zb - 0.030, zb, lvl=1)
        # farlar ve boruları
        headlight(g, 0.434, 0.885)
        with g.lvl(1):
            tube(g, rounded([(0.80, 1.036, 3.632), (0.80, 0.800, 3.632), (0.560, 0.775, 3.632)], 0.05), 0.009, cls=PAINT, n=6)
            tube(g, rounded([(0.640, 0.785, 3.632), (0.640, 0.935, 3.632), (0.556, 0.935, 3.650)], 0.03), 0.009, cls=PAINT, n=6)
            for (x, y) in ((0.80, 0.90), (0.70, 0.7905)):
                dbox(g, x - 0.014, x + 0.014, y - 0.012, y + 0.012, 3.62, 3.645, down=(0, 0, -1))
        # çekme kulağı (alt ön levhada)
        A.lug(g, (0.69, 0.455, 3.545), (1, 0, 0), (0, 0.45, -0.9), 0.038, 0.017, 0.030, 0.12)
        boxr(g, 0.675, 0.705, 0.42, 0.63, 3.46, 3.575)
        # köşe tapası (genişlik çubuğunun yuvası) ve içeri yatırılmış beyaz çubuk
        q0, q1 = Vector((1.271, yf(3.575) + 0.026, 3.575)), Vector((1.251, yf(3.68) + 0.024, 3.681))
        u = (q1 - q0).normalized()
        cylp(g, q0, q1, 0.030, n=12, r2=0.024, bev=0.003)
        cylp(g, q1, q1 + u * 0.016, 0.012, STEEL_C, STEEL, n=8, lvl=1)
        cylp(g, q0.lerp(q1, 0.75) + Vector((-0.012, 0.012, 0)), Vector((0.890, yf(3.72) + 0.044, 3.722)), 0.0068, WHITE_C, PAINT, n=6)
    with g.lvl(1):
        cylp(g, (-0.58, 0.775, 3.632), (0.58, 0.775, 3.632), 0.009, cls=PAINT, n=6)
        dbox(g, -0.80, 0.80, 0.735, 0.752, 3.62, 3.632, down=(0, 0, -1))      # alt kenarın takviye laması
    # korna (ortada), askısı ve boruları
    lathe(g, (0, 0.918, 3.70), 'z', [(0.0, 0.0), (0.050, 0.0), (0.066, 0.030), (0.066, 0.062), (0.056, 0.074), (0.024, 0.078), (0.020, 0.090), (0.0, 0.092)], n=20)
    boxr(g, -0.022, 0.022, 0.965, 1.038, 3.70, 3.76)
    boxr(g, -0.012, 0.012, 0.79, 0.87, 3.62, 3.73, lvl=1)
    with g.lvl(2):
        cylp(g, (0.06, 0.930, 3.715), (0.315, 0.930, 3.715), 0.007, cls=PAINT, n=6)
        A.nut_ring(g, (0, 0.918, 3.7765), (0, 0, 1), 0.044, 6, 0.010)
    # flanştan rafa inen iki kıvrık lama, aralıktaki küçük dikmeler, halat kelepçeleri
    for x in (-0.105, 0.723):
        y1 = yf(3.785)
        sweep(g, rounded([(x, 1.030, zb + 0.005), (x, 1.085, zb + 0.005), (x, y1 + 0.004, 3.803), (x, y1 + 0.004, 3.735)], 0.03),
              [(-0.015, -0.003), (0.015, -0.003), (0.015, 0.003), (-0.015, 0.003)], up=(1, 0, 0))
    with g.lvl(1):
        for x in (-0.95, -0.55, 0.30, 0.95):
            dbox(g, x - 0.004, x + 0.004, yt, yf(3.7) - 0.013, 3.62, 3.770, down=((0, -1, 0), (0, 1, 0), (0, 0, -1)))
    with g.lvl(2):
        for x, z in ((-0.43, 3.751), (0.43, 3.806)):
            A.staple(g, (x, yt, z), (0, 0, 1), (0, 1, 0), 0.042, 0.027, 0.0040)
    # kaldırma kulakları: solda flanşın üstünde dikilen yuvarlak başlı levha, sağda güverteye kaynaklı üçgen kulak
    a = [math.radians(v) for v in (0, 30, 60, 90, 120, 150, 180)]
    hole = lambda z, y, r: zyp([(z + r * math.cos(t), y + r * math.sin(t)) for t in [2 * math.pi * k / 12 for k in range(12)]])
    yq = yf(3.585) - 0.002
    out = [(3.525, yq), (3.642, yq)] + [(3.5835 + 0.0585 * math.cos(t), 1.3545 + 0.0585 * math.sin(t)) for t in a]
    plate2s(g, zyp(out), [hole(3.585, 1.357, 0.024)], 0.040, zyM(1.070))
    out = [(3.300, yd(3.300) - 0.004), (3.617, yd(3.617) - 0.004), (3.617, 1.354), (3.602, 1.381), (3.578, 1.399), (3.550, 1.402)]
    plate2s(g, zyp(out, -1), [[(-a_, b_) for a_, b_ in hole(3.561, 1.347, 0.024)]], 0.026, zyM(-1.110, -1))
    # solda flanşın üstündeki çift levhalı mafsal: sekizgen pullu cıvata
    out = [(3.506, yf(3.506) - 0.002), (3.508, 1.278), (3.472, 1.302), (3.385, 1.303), (3.356, 1.280), (3.357, yf(3.357) - 0.002)]
    plate2s(g, zyp(out), [], 0.015, zyM(1.1325))
    plate2s(g, zyp(out), [], 0.015, zyM(1.0535))
    c = (1.140, 1.248, 3.422)
    with g.lvl(1):
        cyl(g, (1.094, c[1], c[2]), 0.018, 0.070, 'x', STEEL_C, STEEL, n=10)
        prism(Drop(g, (-1, 0, 0)), [(c[2] + 0.053 * math.cos(t), c[1] + 0.053 * math.sin(t)) for t in [math.pi * (k + 0.5) / 4 for k in range(8)]], 1.140, 1.149, 'zy')
        nut(g, (1.149, c[1], c[2]), (1, 0, 0), 0.034, h=0.016, lvl=1)


class _Rot:
    """open_box'ı öne açık kutuya çevirir: yerel (x, y, z) → (x, 1.032-…): y derinlik (z = 3.722 + y), z yükseklik."""

    def __init__(self, g):
        self._g = g

    def __getattr__(self, name):
        return getattr(self._g, name)

    def put(self, bm, *a, **k):
        with self._g.at(Matrix(((1, 0, 0, 0), (0, 0, 1, 0), (0, 1, 0, 3.722), (0, 0, 0, 1)))):
            self._g.put(bm, *a, **k)


def headlight(g, x, y):
    """Far: üstü siperlikli kutu, önünde ince kare tel koruyucu, içinde yuvarlak far."""
    w, h, z0, z1 = 0.125, 0.130, 3.640, 3.800
    F = [(-w, -h), (w, -h), (w, h), (-w, h)]
    # kutunun yanları (içi görünür): dış ve iç yüz
    for sg, k in ((1, 1.0), (-1, 0.955)):
        ring_ = [(x + a * k, y + b * k) for (a, b) in F]
        ring_.append(ring_[0])
        strip(g, [(a, b, z0) for (a, b) in ring_], [(a, b, z1) for (a, b) in ring_],
              (lambda c, sg=sg: ((c.x - x) * sg if abs(c.x - x) > abs(c.y - y) * 0.95 else 0, (c.y - y) * sg if abs(c.x - x) <= abs(c.y - y) * 0.95 else 0, 0)),
              lvl=None if sg > 0 else 1)
    poly(g, [[(x + a, y + b, z0 + 0.002) for (a, b) in F]], (0, 0, 1), col=IN_C, cls=BLACK, lvl=1)
    # ön çerçeve ve üst siperlik
    out, inn = [(x + a, y + b, z1) for (a, b) in F], [(x + a * 0.92, y + b * 0.92, z1) for (a, b) in F]
    poly(g, [out, inn], (0, 0, 1))
    boxr(g, x - w - 0.003, x + w + 0.003, y + h, y + h + 0.006, z1 - 0.012, z1 + 0.026, lvl=1)
    # far
    lathe(g, (x, y, z0), 'z', [(0.060, 0.0), (0.088, 0.040), (0.092, 0.080), (0.086, 0.090)], n=20, lvl=1)
    lathe(g, (x, y, z0), 'z', [(0.086, 0.090), (0.060, 0.106), (0.030, 0.113), (0.0, 0.115)], A.SP.LENS_C, GLASS, n=20)
    # tel koruyucu: ince kare örgü (gerçek teller)
    with g.lvl(1):
        n = 12
        for k in range(1, n):
            a = lerp(-w * 0.93, w * 0.93, k / n)
            b = lerp(-h * 0.93, h * 0.93, k / n)
            _wire(g, (x + a, y - h * 0.93, z1 - 0.003), (x + a, y + h * 0.93, z1 - 0.003), 0.0021)
            _wire(g, (x - w * 0.93, y + b, z1 + 0.001), (x + w * 0.93, y + b, z1 + 0.001), 0.0021)
    boxr(g, x - 0.10, x + 0.10, y + h, 1.036, z0 + 0.02, z0 + 0.10, lvl=1)      # tutturma ayağı (rafa)


def _wire(g, a, b, r, col=None):
    """Üç yüzlü ince tel (öne bakan; tek UV adası)."""
    a, b = Vector(a), Vector(b)
    d = (b - a).normalized()
    n = Vector((0, 0, 1))
    q = d.cross(n)
    A_ = [a + q * r, a + n * r, a - q * r]
    B_ = [b + q * r, b + n * r, b - q * r]
    strip(g, A_, B_, (0, 0, 1), col=col)


# ================================================================ güverte
def pit(g, q, y, depth, col=0x12130F):
    """Izgara çukuru: yerel (x, z) dışbükey çokgenin iç duvarları ve koyu tabanı."""
    c = (sum(p[0] for p in q) / len(q), sum(p[1] for p in q) / len(q))
    q2 = q + [q[0]]
    strip(g, [(x, y, z) for x, z in q2], [(x, y - depth, z) for x, z in q2], lambda p: (c[0] - p.x, 0, c[1] - p.z))
    poly(g, [[(x, y - depth, z) for x, z in q]], (0, 1, 0), col=col, cls=BLACK)


def rods(g, segs, y, w, h, seed=1, bend=0.0, col=None, cls=PAINT, lvl=1):
    """İnce ızgara çubukları: segs [((x0, z0), (x1, z1))] yerel güverte düzleminde; üç yüzlü sırt, ortası biraz bükük (kullanılmış)."""
    r_ = seed
    for (p, q) in segs:
        p, q = Vector(p), Vector(q)
        d = (q - p).normalized()
        n = Vector((-d.y, d.x))
        r_ = (r_ * 1103515245 + 12345) % 2147483648
        k = r_ / 2147483648.0
        o = bend * (2 * k - 1) * (1.0 if (r_ >> 7) % 3 == 0 else 0.25)
        m = p.lerp(q, 0.35 + 0.3 * k) + n * o
        pr = ((-w / 2 - w * 0.45, -h), (-w / 2, 0.0), (w / 2, 0.0), (w / 2 + w * 0.45, -h))
        R = [[(c.x + n.x * a, y + b, c.y + n.y * a) for a, b in pr] for c in ((p, m, q) if bend else (p, q))]
        for A_, B_ in zip(R, R[1:]):
            mid = (Vector(A_[1]) + Vector(B_[1])) / 2
            strip(g, A_, B_, lambda c_, mid=mid: ((c_.x - mid.x) * 3 * abs(n.x), 1.2 * (h * 0.35 + c_.y - mid.y + 0.002), (c_.z - mid.z) * 3 * abs(n.y)),
                  col=col, cls=cls, lvl=lvl)


def seam(g, pts, w=0.0055, lvl=2):
    """Güvertedeki sac ek yeri: ince koyu şerit; pts (x, z)."""
    P = []
    for a, b in zip(pts, pts[1:]):
        P.append(a)
        if (a[1] - ZB) * (b[1] - ZB) < 0:
            t = (ZB - a[1]) / (b[1] - a[1])
            P.append((lerp(a[0], b[0], t), ZB))
    P.append(pts[-1])
    L, R = [], []
    for i, p in enumerate(P):
        a, b = Vector(P[max(0, i - 1)]), Vector(P[min(len(P) - 1, i + 1)])
        d = (b - a).normalized()
        n = Vector((-d.y, d.x)) * w / 2
        L.append((p[0] + n.x, yd(p[1]) + 0.0013, p[1] + n.y))
        R.append((p[0] - n.x, yd(p[1]) + 0.0013, p[1] - n.y))
    strip(g, L, R, (0, 1, 0), col=0x20231B, cls=PAINT, lvl=lvl)


def hinge_strap(g, x, z, L=0.19, side=0, w=0.032):
    """Güverte menteşesi (x menteşe ortası). side ±1: ızgaranın menteşesi; iki yuvarlak yanak, mili saran ve çerçeveye inen dil,
    o yandaki lama kendi boğumuyla. side 0: sağ panelinki; iki eğimli ayak, mil, ortada lama."""
    with g.at(D(x, z)):
        dn = tuple(g.wdir((0, -1, 0)))
        X4 = lambda c, h, y0, y1, zz: [(c - h, y0, zz), (c + h, y0, zz), (c + h, y1, zz), (c - h, y1, zz)]
        if side:
            for dx in (-0.035, 0.035):
                cyl(g, (dx, 0.030, 0), 0.0265, 0.034, 'x', n=12, lvl=1, bev=0.003)
                dbox(g, dx - 0.0165, dx + 0.0165, 0.0, 0.028, -0.022, 0.022, lvl=1)
                nut(g, (dx, 0.0555, 0.0), (0, 1, 0), 0.017)
            cyl(g, (0, 0.030, 0), 0.012, 0.040, 'x', STEEL_C, STEEL, n=8, lvl=1)
            loft(Drop(g, dn), [X4(0, 0.0145, 0.030, 0.041, -0.014), X4(0, 0.0145, 0.036, 0.047, 0.002), X4(0, 0.0145, 0.020, 0.031, 0.026), X4(0, 0.0145, 0.0, 0.009, 0.050)], lvl=1)
            xs = side * 0.066
            cyl(g, (xs, 0.024, 0), 0.0215, w, 'x', n=12, lvl=1)
            h0 = 0.046
        else:
            for dx in (-0.038, 0.038):
                loft(Drop(g, dn), [[(dx + a, 0.0, b) for a, b in ((-0.015, -0.020), (0.015, -0.020), (0.015, 0.018), (-0.015, 0.018))],
                                   [(dx + a, 0.044, b) for a, b in ((-0.009, -0.010), (0.009, -0.010), (0.009, 0.010), (-0.009, 0.010))]], lvl=1)
            cyl(g, (0, 0.032, 0), 0.0085, 0.100, 'x', 0x2A2A28, STEEL, n=8, lvl=1)
            xs = 0.0
            cyl(g, (0, 0.028, 0), 0.0175, 0.034, 'x', n=12, lvl=1)
            h0 = 0.043
        loft(Drop(g, dn), [X4(xs, w / 2, 0.0, h0, 0.004), X4(xs, w / 2, 0.0, 0.008, -L)])


def handle(g, x, z, ang=0.0, L=0.130, h=0.052, r=0.0068, lvl=1):
    """Kaldırma tutamağı (yana yatık tel halka, iki kelepçe): güvertede, ang yerel y çevresinde."""
    with g.at(D(x, z) @ Ry(ang)):
        dn = tuple(g.wdir((0, -1, 0)))
        tube(g, rounded([(-L * 0.24, 0.012, 0), (-L / 2, 0.012, 0), (-L / 2, 0.014, h), (L / 2, 0.014, h), (L / 2, 0.012, 0), (L * 0.24, 0.012, 0)], 0.018), r, cls=PAINT,
             n=6, lvl=lvl)
        for sx in (-1, 1):
            boxr(Drop(g, dn), sx * L * 0.25 - 0.011, sx * L * 0.25 + 0.011, 0.0, 0.023, -0.013, 0.013, bev=0.004, lvl=2)
            nut(g, (sx * L * 0.25, 0.0, -0.024), (0, 1, 0), 0.015, lvl=2)


def deck(g):
    """Güverte takımı: ızgaralar, panjurlu panel, menteşeler, tutamaklar, sac ek yerleri; sürücü kapağı, sağ yan, taret halkası."""
    # --- ön motor ızgarası (sol yarı): çukur, ince çubuklar, iki bölme laması, çerçeve, altı menteşe
    c0 = math.cos(TH)
    loc = lambda q: [(x, (z - 3.05) / c0) for x, z in q]          # güverte düzlemi: yerel z eğim boyunca
    q = loc(GF)
    L = (3.60 - 3.05) / c0
    with g.at(D(0, 3.05)):
        pit(g, q, 0.0, 0.050)
        n = 16
        segs = []
        for k in range(n):
            z = L * (k + 0.5) / n
            zc = (3.15 - 3.05) / c0
            xa = -0.230 if z > zc else -0.170 - 0.060 * z / zc
            cuts = [xa, 0.258, 0.645, 1.020]
            segs += [((a, z), (b, z)) for a, b in zip(cuts, cuts[1:])]
        rods(g, segs, 0.002, 0.0068, 0.010, seed=7, bend=0.013)
        for x in (0.258, 0.645):
            boxr(g, x - 0.009, x + 0.009, -0.022, 0.005, 0.0, L, lvl=1)
        # kaynaklı çerçeve laması (sacın üstünde)
        o2 = [(-0.254, L + 0.008), (-0.254, zc - 0.006), (-0.188, -0.022), (1.044, -0.022), (1.044, L + 0.008)]
        poly(g, [[(x, 0.006, z) for x, z in o2], [(x, 0.006, z) for x, z in q]], (0, 1, 0))
        e2 = o2 + [o2[0]]
        strip(g, [(x, 0.0, z) for x, z in e2], [(x, 0.006, z) for x, z in e2], lambda p: (p.x - 0.4, 0, p.z - 0.28), lvl=1)
        cyl(g, (0.847, 0.030, 0.125), 0.013, 0.062, 'y', n=10, lvl=1)
        boxr(g, 0.827, 0.867, 0.002, 0.010, 0.105, 0.150, lvl=1)
    for x, sd in ((0.965, 1), (0.754, 1), (0.573, 1), (0.341, -1), (0.159, -1), (-0.058, -1)):
        hinge_strap(g, x, 2.985, L=0.425 if x == 0.573 else 0.265, side=sd)
    # ön kenarda sarkan üç tutamak
    for x in (-0.02, 0.475, 0.86):
        z = 3.632
        y = yd(3.63)
        tube(g, rounded([(x - 0.058, y + 0.006, z + 0.004), (x - 0.058, y - 0.070, z + 0.016), (x + 0.058, y - 0.070, z + 0.016), (x + 0.058, y + 0.006, z + 0.004)], 0.024),
             0.0066, cls=PAINT, n=6, lvl=1)
        cylp(g, (x - 0.058, y + 0.006, z + 0.004), (x + 0.058, y + 0.006, z + 0.004), 0.0066, n=6, lvl=1)
        for sx in (-1, 1):
            boxr(g, x + sx * 0.027 - 0.011, x + sx * 0.027 + 0.011, y - 0.022, y + 0.020, z - 0.016, z + 0.017, bev=0.004, lvl=2)
    # --- panjurlu yüksek panel (düz; önü eğimli güvertenin üstünde kalkık; iki ucu genişler)
    yt = 1.560
    o = [(0.545, 1.800), (0.790, 1.800), (0.790, 1.885), (0.754, 1.925), (0.754, 2.430), (0.784, 2.475), (0.784, 2.560), (0.545, 2.560)]
    e = o + [o[0]]
    E = []
    for a, b in zip(e, e[1:]):                  # güvertenin kırığında kenarı böl
        E.append(a)
        if (a[1] - ZB) * (b[1] - ZB) < 0:
            E.append((lerp(a[0], b[0], (ZB - a[1]) / (b[1] - a[1])), ZB))
    E.append(o[0])
    strip(g, [(x, yd(z), z) for x, z in E], [(x, yt, z) for x, z in E], lambda p: (p.x - 0.66, 0, (p.z - 2.18) * 0.25))
    inn = [(0.562, 1.822), (0.738, 1.822), (0.738, 2.538), (0.562, 2.538)]
    poly(g, [[(x, yt, z) for x, z in o], [(x, yt, z) for x, z in inn]], (0, 1, 0))
    poly(g, [[(x, yt - 0.016, z) for x, z in inn]], (0, 1, 0), col=0x12130F, cls=BLACK)
    n = 20
    segs = [((0.562, 1.822 + 0.716 * (k + 0.5) / n), (0.738, 1.822 + 0.716 * (k + 0.5) / n)) for k in range(n)]
    rods(g, segs, yt + 0.002, 0.012, 0.017, seed=3)
    # panelin yanında, güvertenin kırığından inen ince sac; ön ızgaranın sağ ön köşesinde cıvatalı küçük levha
    with g.at(D(0.9225, 2.431)):
        dbox(g, -0.1225, 0.1225, 0.0, 0.005, -0.060, 0.061, down=tuple(g.wdir((0, -1, 0))), lvl=1)
    with g.at(D(-0.200, 3.5675)):
        boxr(Drop(g, tuple(g.wdir((0, -1, 0)))), -0.035, 0.035, 0.0, 0.013, -0.032, 0.032, lvl=1)
        nut(g, (0.004, 0.013, 0.0), (0, 1, 0), 0.020)
    # --- ikinci ızgara (taretin önünde): iki göz, z boyunca çubuklar
    for q, n, sd in ((GR[0], 12, 5), (GR[1], 19, 11)):
        with g.at(Tr(0, 1.52, 0)):
            pit(g, q, 0.0, 0.045)
            x0, x1, z0, z1 = q[0][0], q[1][0], q[0][1], q[2][1]
            rods(g, [((x0 + (x1 - x0) * (k + 0.5) / n, z0), (x0 + (x1 - x0) * (k + 0.5) / n, z1)) for k in range(n)], 0.004, 0.009, 0.016, seed=sd, bend=0.016)
            boxr(g, x0, x1, -0.018, 0.004, 1.51, 1.53, lvl=1)
    with g.at(Tr(0, 1.52, 0)):
        o2 = [(-0.128, 1.2275), (1.038, 1.2275), (1.038, 1.818), (-0.128, 1.818)]
        poly(g, [[(x, 0.006, z) for x, z in o2]] + [[(x, 0.006, z) for x, z in q] for q in GR], (0, 1, 0))
        e2 = o2 + [o2[0]]
        strip(g, [(x, 0.0, z) for x, z in e2], [(x, 0.006, z) for x, z in e2], lambda p: (p.x - 0.45, 0, (p.z - 1.52) * 2), lvl=1)
    # --- sac ek yerleri
    seam(g, [(0.192, 1.822), (0.193, 2.960)])
    seam(g, [(0.463, 1.822), (0.471, 2.700)])
    seam(g, [(-0.271, 3.160), (-0.267, 2.991), (-0.150, 2.847), (-0.150, 2.180), (-0.194, 2.064), (-0.700, 2.060), (-0.700, 1.250)])
    seam(g, [(-0.128, 1.840), (-0.560, 1.840)])
    seam(g, [(1.040, 2.700), (-0.150, 2.700)], w=0.005)
    # --- tutamaklar
    for x, z, a in ((0.950, 1.800, 0.0), (1.030, 1.725, math.pi / 2), (0.430, 1.868, -math.pi / 2), (0.334, 1.856, 0.0), (0.085, 1.862, 0.0),
                    (-0.255, 2.040, math.pi), (-1.018, 2.108, 0.0), (1.030, 1.400, math.pi / 2)):
        handle(g, x, z, a)
    # kapak kilidi ve küçük kulp tabanları
    with g.at(D(0.040, 2.066)):
        dn = tuple(g.wdir((0, -1, 0)))
        bump(g, ID, 0.030, 0.026, 0.008, 0.004, lvl=1)
        with g.lvl(1):
            for sx in (-1, 1):
                boxr(Drop(g, dn), sx * 0.015 - 0.004, sx * 0.015 + 0.004, 0.006, 0.040, -0.014, 0.014, bev=0.002)
            cyl(g, (0, 0.030, 0), 0.0065, 0.052, 'x', 0x34342F, STEEL, n=8)
            loft(g, [[(sx * 0.008, y + e, zz) for sx, e in ((-1, 0.0), (1, 0.0), (1, 0.010), (-1, 0.010))] for y, zz in ((0.024, 0.030), (0.027, 0.0), (0.050, -0.022), (0.058, -0.040))])
    for x, z in ((0.842, 1.830), (-0.485, 2.809), (-0.598, 2.988)):
        with g.at(D(x, z)):
            bump(g, ID, 0.028, 0.017, 0.007, 0.005, lvl=1)
            with g.lvl(2):
                A.staple(g, (0, 0.006, 0), (1, 0, 0), (0, 1, 0), 0.034, 0.019, 0.0045, feet=False)
    driver(g)
    right_side(g)
    ring(g)


def driver(g):
    """Sürücünün iki kanatlı kapağı (yatay, eğimli güverteden yükselen ağızlıkta), yan menteşeleri, kolları; önünde siperlikli
    görüş penceresi, iki silecek."""
    oct_ = [(-0.198, 2.625), (-0.198, 2.185), (-0.246, 2.078), (-0.730, 2.078), (-0.787, 2.180), (-0.787, 2.625)]
    yt, top, xm = 1.550, 1.568, -0.4925
    o2 = oct_ + [oct_[0]]
    E = []
    for a, b in zip(o2, o2[1:]):
        E.append(a)
        if (a[1] - ZB) * (b[1] - ZB) < 0:
            E.append((lerp(a[0], b[0], (ZB - a[1]) / (b[1] - a[1])), ZB))
    E.append(oct_[0])
    out = lambda q: (q.x - xm, 0, (q.z - 2.35) * 1.2)
    strip(g, [(x, yd(z) - 0.003, z) for x, z in E], [(x, yt, z) for x, z in E], out)
    # ağızlığın üst kenarı ve iki kanat (ek yeri z boyunca)
    k = lambda p, d: (xm + (p[0] - xm) * (1 - d / 0.295), 2.352 + (p[1] - 2.352) * (1 - d / 0.273))
    inn = [k(p, 0.008) for p in oct_]
    poly(g, [[(x, yt, z) for x, z in oct_], [(x, yt, z) for x, z in inn]], (0, 1, 0), lvl=1)
    i2 = inn + [inn[0]]
    strip(g, [(x, yt, z) for x, z in i2], [(x, top, z) for x, z in i2], out)
    for s, idx in ((1, (0, 1, 2)), (-1, (3, 4, 5))):
        side = [inn[i] for i in idx]
        q = side + [(xm + s * 0.002, side[-1][1]), (xm + s * 0.002, side[0][1])] if s > 0 else side + [(xm + s * 0.002, side[-1][1]), (xm + s * 0.002, side[0][1])]
        poly(g, [[(x, top, z) for x, z in q]], (0, 1, 0))
    strip(g, [(xm - 0.002, top - 0.003, 2.09), (xm + 0.002, top - 0.003, 2.09)], [(xm - 0.002, top - 0.003, 2.615), (xm + 0.002, top - 0.003, 2.615)], (0, 1, 0),
          col=IN_C, cls=BLACK, lvl=1)
    with g.lvl(1):
        for sx in (1, -1):                      # dört menteşe: yanda boğumlar, kapakta yuvarlak uçlu lama
            for z in (2.478, 2.288):
                xh = xm + sx * 0.318
                cyl(g, (xh, 1.546, z), 0.0125, 0.112, 'z', n=8)
                for dz in (-0.046, 0.046):
                    cyl(g, (xh, 1.546, z + dz), 0.0165, 0.024, 'z', n=8)
                for dz in (-0.046, 0.046):
                    boxr(Drop(g, (-sx, 0, 0)), min(xh, xh - sx * 0.022), max(xh, xh - sx * 0.022), 1.520, 1.552, z + dz - 0.014, z + dz + 0.014)
                a, b = xh, xm + sx * 0.186
                ar = [(b - sx * 0.018 * math.cos(t) + sx * 0.018, z + 0.0185 * math.sin(t)) for t in [math.pi / 2 - math.pi * j / 6 for j in range(7)]]
                pts = [(a, z + 0.0185)] + ar + [(a, z - 0.0185)]
                plate(Drop(g, (0, -1, 0)), pts, [], top - 0.002, top + 0.007, 'xz')
        for (x, z, a) in ((-0.436, 2.531, math.pi), (-0.443, 2.160, 0.0)):    # kapak kolları: göbek, kol, topuz
            lathe(g, (x, top, z), 'y', [(0.026, 0.0), (0.026, 0.006), (0.018, 0.010), (0.016, 0.018), (0.0, 0.020)], n=12)
            with g.at(Tr(x, top + 0.020, z) @ Ry(a - 0.12)):
                loft(g, [[(sx * 0.009, y, zz) for sx, y in ((-1, 0.0), (1, 0.0), (1, 0.008), (-1, 0.008))] for zz in (-0.012, 0.085)])
                cyl(g, (0, 0.006, 0.088), 0.0115, 0.022, 'y', n=8)
        lathe(g, (-0.330, top, 2.111), 'y', [(0.030, 0.0), (0.028, 0.008), (0.018, 0.013), (0.0, 0.014)], n=12)
        lathe(g, (-0.635, top, 2.585), 'y', [(0.024, 0.0), (0.024, 0.008), (0.012, 0.012), (0.012, 0.022), (0.0, 0.024)], n=12)
        # ağızlığın ön köşe takviyeleri
        for x in (-0.203, -0.781):
            prism(g, [(2.624, yd(2.624) - 0.004), (2.624, 1.500), (2.742, yd(2.742) + 0.001), (2.742, yd(2.742) - 0.004)], x - 0.004, x + 0.004, 'zy')
    # görüş siperliği: üst sac (öne ve yana taşar), yan saclar, arka yüz, pencere çerçevesi ve cam
    X0, X1 = -0.622, -0.346
    zb, zf = 2.655, 2.752
    y1 = 1.598
    top_ = [(X0 - 0.018, 2.630), (X1 + 0.012, 2.630), (X1 + 0.012, 2.792), (X0 - 0.018, 2.792)]
    lid(g, lambda q, h: (q[0], y1 + h, q[1]), top_, None, 0.009, (0, 1, 0))
    for x, s in ((X0, -1), (X1, 1)):
        side_poly(g, [(zb, yd(zb) - 0.003), (zf, yd(zf) - 0.003), (zf, y1), (zb, y1)], x, s)
    poly(g, [[(X0, yd(zb) - 0.003, zb), (X1, yd(zb) - 0.003, zb), (X1, y1, zb), (X0, y1, zb)]], (0, 0, -1))
    f0 = yd(zf) - 0.003
    fr = [(X0, f0, zf), (X1, f0, zf), (X1, y1, zf), (X0, y1, zf)]
    gl = [(-0.606, 1.478, zf), (-0.356, 1.478, zf), (-0.356, 1.580, zf), (-0.606, 1.580, zf)]
    poly(g, [fr, gl], (0, 0, 1))
    gg = [(x, y, z - 0.014) for x, y, z in gl]
    strip(g, gl + [gl[0]], gg + [gg[0]], lambda p: (-(p.x + 0.481) if abs(p.x + 0.481) > 0.1 else 0, -(p.y - 1.529) if abs(p.x + 0.481) <= 0.1 else 0, 0), lvl=1)
    poly(g, [gg], (0, 0, 1), col=WIND_C, cls=GLASS)
    with g.lvl(1):
        for x in (-0.622, -0.341):              # yan dikmeler
            cylp(g, (x, yd(2.764) - 0.002, 2.764), (x, y1, 2.764), 0.0075, n=8)
        # pencerenin önündeki çıta (uçları yuvarlak başlı), silecekler
        with g.at(D(-0.480, 2.775)):
            boxr(Drop(g, tuple(g.wdir((0, -1, 0)))), -0.185, 0.185, 0.0, 0.016, -0.010, 0.012, bev=0.003)
            for sx in (-1, 1):
                lathe(g, (sx * 0.187, 0.0, 0.001), 'y', [(0.019, 0.0), (0.019, 0.016), (0.012, 0.024), (0.0, 0.026)], n=10)
            for x in (-0.054, 0.035):
                cyl(g, (x, 0.021, 0.004), 0.0135, 0.040, 'z', n=10)
        for x, xe in ((-0.534, -0.437), (-0.445, -0.352)):
            cylp(g, (x, yd(2.775) + 0.021, 2.782), (xe, 1.512, 2.769), 0.0045, STEEL_C, STEEL, n=5)
            cylp(g, (x + 0.030, 1.488, 2.767), (xe + 0.004, 1.518, 2.767), 0.0055, BLACK_C, RUBBER, n=4)
    lathe(g, (-0.677, yd(2.790) - 0.004, 2.790), 'y', [(0.027, 0.0), (0.025, 0.012), (0.017, 0.036), (0.012, 0.042), (0.0, 0.043)], n=12, lvl=1)


def right_side(g):
    """Sağ yarı: iki erişim paneli, mercek biçimli kapak, yuvarlak depo kapağı, dikmeler, yangın söndürücü, yedek baklalar."""
    # ön panel (güvertenin kırığında bükülü, dış kenarı kıvrık)
    xa, xb, z0, z1 = -1.216, -0.844, 2.096, 2.852
    h = 0.009
    up = lambda x, z: (x, yd(z) + h, z)
    poly(g, [[up(xa, z0), up(xb, z0), up(xb, ZB), up(xa, ZB)]], (0, 1, 0))
    poly(g, [[up(xa, ZB), up(xb, ZB), up(xb, z1), up(xa, z1)]], (0, 1, 0.2))
    edge = [(xb, z0), (xb, ZB), (xb, z1)]
    strip(g, [(x, yd(z), z) for x, z in edge], [up(x, z) for x, z in edge], (1, 0, 0), lvl=1)
    for z, sg in ((z1, 1), (z0, -1)):
        poly(g, [[(xa, yd(z), z), (xb, yd(z), z), up(xb, z), up(xa, z)]], (0, 0, sg), lvl=1)
    lip = [z0, ZB, z1]
    strip(g, [up(xa, z) for z in lip], [(xa, yd(z) - 0.034, z) for z in lip], (-1, 0, 0))
    strip(g, [(xa, yd(z) - 0.034, z) for z in lip], [(-BX, yd(z) - 0.034, z) for z in lip], (0, -1, 0), lvl=1)
    for z, sg in ((z1, 1), (z0, -1)):
        poly(g, [[(xa, yd(z) + h, z), (-BX, yd(z) + h, z), (-BX, yd(z) - 0.034, z), (xa, yd(z) - 0.034, z)]], (0, 0, sg), lvl=2)
    for x in (-0.908, -1.130):
        hinge_strap(g, x, 2.888, L=0.19)
    with g.at(D(-1.012, 2.445, h)):             # mercek kapak: yanları pahlı alçak kubbe, üstünde tırnak
        rows = []
        for (w, d, y) in ((0.146, 0.056, 0.0), (0.143, 0.054, 0.010), (0.116, 0.030, 0.044), (0.110, 0.016, 0.050)):
            rows.append([(-w, y, -d), (w, y, -d), (w, y, d), (-w, y, d)])
        loft(Drop(g, tuple(g.wdir((0, -1, 0)))), rows)
        prism(Drop(g, tuple(g.wdir((0, -1, 0)))), [(-0.024, 0.044), (0.024, 0.046), (0.013, 0.070), (-0.003, 0.070)], -0.026, 0.026, 'zy', lvl=1)
    # arka panel
    with g.at(D(-0.952, 1.700)):
        out = rrect(-0.216, -0.322, 0.216, 0.312, 0.050, 4)
        plate(Drop(g, (0, -1, 0)), out, [], 0.0, 0.010, 'xz', bev=0)
        with g.lvl(1):                          # kilit kolu: iki topuzlu
            for (x, z) in ((0.070, -0.180), (-0.050, -0.130)):
                lathe(g, (x, 0.010, z), 'y', [(0.016, 0.0), (0.016, 0.004), (0.010, 0.008), (0.010, 0.026), (0.014, 0.030), (0.010, 0.038), (0.0, 0.039)], n=10)
            tube(g, rounded([(0.070, 0.032, -0.180), (0.020, 0.040, -0.150), (0.010, 0.040, -0.125), (-0.050, 0.032, -0.130)], 0.015), 0.0062, 0x2F3126, n=6)
    for x in (-0.826, -1.085):
        hinge_strap(g, x, 2.040, L=0.195)
    # yuvarlak kapak: menteşe ve mandal
    c = (-0.555, 1.692)
    lathe(g, (c[0], 1.52, c[1]), 'y', [(0.136, 0.0), (0.136, 0.006), (0.131, 0.010), (0.131, 0.036), (0.124, 0.044), (0.0, 0.047)], n=28)
    with g.lvl(1):
        prism(g, [(1.492, 1.52), (1.558, 1.52), (1.590, 1.560), (1.562, 1.586), (1.524, 1.582)], c[0] - 0.024, c[0] + 0.024, 'zy')
        cyl(g, (c[0], 1.570, 1.543), 0.015, 0.100, 'x', n=8)
        for dx in (-0.042, 0.042):
            boxr(Drop(g, (0, -1, 0)), c[0] + dx - 0.008, c[0] + dx + 0.008, 1.52, 1.572, 1.526, 1.562)
        for dx in (-0.017, 0.017):
            boxr(Drop(g, (0, -1, 0)), c[0] + dx - 0.006, c[0] + dx + 0.006, 1.52, 1.580, 1.834, 1.862)
        cylp(g, (c[0], 1.566, 1.848), (c[0], 1.632, 1.840), 0.0085, STEEL_C, STEEL, n=8)
        A.staple(g, (c[0], 1.628, 1.840), (1, 0, 0), (0, 0.4, 1), 0.040, 0.012, 0.0045, STEEL_C, STEEL, feet=False)
    # dikmeler (kapaklı silindirler)
    for (x, z, hh) in ((-0.945, 1.283, 0.100), (-0.350, 1.787, 0.092)):
        lathe(g, (x, 1.52, z), 'y', [(0.046, 0.0), (0.046, 0.004), (0.039, 0.008), (0.039, hh - 0.012), (0.0415, hh - 0.010), (0.0415, hh - 0.002), (0.036, hh), (0.0, hh + 0.001)], n=18)
    # yangın söndürücü (yatık, iki kelepçeli ayakta; ucunda vana)
    y, z = 1.606, 1.930
    a, b = -0.316, -0.604
    lathe(g, (0, y, z), 'x', [(0.0, b), (0.020, b + 0.001), (0.034, b + 0.010), (0.045, b + 0.030), (0.049, b + 0.050), (0.049, a - 0.050), (0.045, a - 0.030), (0.034, a - 0.010),
                              (0.020, a - 0.001), (0.0, a)], 0x2B2F22, n=18)
    for x in (b + 0.075, a - 0.075):
        lathe(g, (x, y, z), 'x', [(0.0515, -0.012), (0.0525, -0.010), (0.0525, 0.010), (0.0515, 0.012)], n=18, lvl=1)
        with g.lvl(1):
            for dz in (-0.046, 0.046):          # ayaklar
                loft(Drop(g, (0, -1, 0)), [[(x - 0.011, 1.520, z + dz * 1.35 - 0.004), (x + 0.011, 1.520, z + dz * 1.35 - 0.004), (x + 0.011, 1.520, z + dz * 1.35 + 0.004), (x - 0.011, 1.520, z + dz * 1.35 + 0.004)],
                                           [(x - 0.011, y, z + dz * 1.1 - 0.004), (x + 0.011, y, z + dz * 1.1 - 0.004), (x + 0.011, y, z + dz * 1.1 + 0.004), (x - 0.011, y, z + dz * 1.1 + 0.004)]])
            nut(g, (x, y + 0.050, z), (0, 1, 0), 0.018)
    with g.lvl(1):
        cylp(g, (b, y, z), (b - 0.030, y, z), 0.014, 0x3A3A34, STEEL, n=10)
        boxr(g, b - 0.052, b - 0.026, y - 0.016, y + 0.020, z - 0.014, z + 0.014, STEEL_C, STEEL, bev=0.003)
        tube(g, rounded([(b - 0.039, y - 0.010, z), (b - 0.039, 1.545, z), (b - 0.039, 1.535, z + 0.060), (b - 0.039, 1.522, z + 0.075)], 0.02), 0.007, cls=PAINT, n=6)
        # yanındaki açık çerçeve
        for dz in (-0.035, 0.035):
            boxr(Drop(g, (0, -1, 0)), b - 0.066, b - 0.058, 1.520, 1.650, z + dz - 0.005, z + dz + 0.005)
        boxr(g, b - 0.066, b - 0.058, 1.642, 1.652, z - 0.040, z + 0.040)
    # yedek baklalar
    for x in (-0.515, -0.900):
        spare(g, x, 3.415)
    # arka sağ köşedeki kapatılmış ağız (yükseltilmiş sac)
    dbox(g, -1.16, -0.83, 1.526, 1.546, -1.21, -0.83)


def spare(g, x, z):
    """Güverteye bağlı iki baklalık yedek palet (iç yüzü üstte): kılavuz dişleri U kelepçenin yarığından çıkar; önde iki ayak."""
    p = 0.1175
    T_ = (LINK_C, STEEL)
    with g.at(D(x, z)):
        dn = tuple(g.wdir((0, -1, 0)))
        for k in (-0.5, 0.5):
            c = k * p
            for sx in (-1, 1):
                xa, xb = sorted((sx * 0.022, sx * 0.098))
                boxr(Drop(g, dn), xa, xb, 0.010, 0.052, c - p * 0.44, c + p * 0.44, *T_, bev=0.008)
                with g.lvl(1):                  # dış pencere çerçevesi
                    xa, xb = sorted((sx * 0.098, sx * 0.140))
                    for dz in (-1, 1):
                        boxr(g, xa, xb, 0.018, 0.046, c + dz * p * 0.40 - 0.006, c + dz * p * 0.40 + 0.006, *T_)
                    xa, xb = sorted((sx * 0.136, sx * 0.147))
                    boxr(g, xa, xb, 0.016, 0.054, c - p * 0.43, c + p * 0.43, *T_)
            loft(Drop(g, dn), [[(sx * 0.015, 0.050, c + dz) for sx, dz in ((-1, -0.026), (1, -0.026), (1, 0.026), (-1, 0.026))],
                               [(sx * 0.011, 0.112, c + dz) for sx, dz in ((-1, -0.014), (1, -0.014), (1, 0.014), (-1, 0.014))],
                               [(sx * 0.007, 0.120, c + dz) for sx, dz in ((-1, -0.009), (1, -0.009), (1, 0.009), (-1, 0.009))]], *T_)
        for k in (-1, 0, 1):                    # pim yuvaları
            for sx in (-1, 1):
                a, b = (0.100, 0.150) if k else (0.108, 0.158)
                cylp(g, (sx * a, 0.030, k * p), (sx * b, 0.030, k * p), 0.0195, *T_, n=10, lvl=1, bev=0.002)
                cylp(g, (sx * b, 0.030, k * p), (sx * (b + 0.014), 0.030, k * p), 0.011, *T_, n=8, lvl=1)
        # kelepçe: ortası yarıklı lama, önde iki ayak, arkada geniş ayak ve gözlü cıvata
        plate(g, [(-0.040, -0.165), (0.040, -0.165), (0.040, 0.165), (-0.040, 0.165)], [[(-0.020, -0.100), (0.020, -0.100), (0.020, 0.112), (-0.020, 0.112)]], 0.055, 0.063, 'xz')
        with g.lvl(1):
            for sx in (-1, 1):
                loft(Drop(g, dn), [[(sx * 0.031 + dx, 0.0, 0.176 + dz) for dx, dz in ((-0.007, -0.004), (0.007, -0.004), (0.007, 0.004), (-0.007, 0.004))],
                                   [(sx * 0.031 + dx, 0.060, 0.163 + dz) for dx, dz in ((-0.007, -0.004), (0.007, -0.004), (0.007, 0.004), (-0.007, 0.004))]])
                boxr(Drop(g, dn), sx * 0.031 - 0.013, sx * 0.031 + 0.013, 0.0, 0.006, 0.168, 0.192)
            cylp(g, (-0.052, 0.050, 0.163), (0.052, 0.050, 0.163), 0.006, STEEL_C, STEEL, n=6)
            loft(Drop(g, dn), [[(dx, 0.0, -0.182 + dz) for dx, dz in ((-0.034, -0.004), (0.034, -0.004), (0.034, 0.004), (-0.034, 0.004))],
                               [(dx, 0.060, -0.163 + dz) for dx, dz in ((-0.038, -0.004), (0.038, -0.004), (0.038, 0.004), (-0.038, 0.004))]])
            cylp(g, (0.0, 0.063, -0.135), (0.0, 0.092, -0.135), 0.0075, STEEL_C, STEEL, n=8)
            torus(g, (0.0, 0.101, -0.135), 'x', 0.0105, 0.0042, STEEL_C, STEEL, n=10, m=5)


def ear(g, x, a, b, c, R, r, t, lvl=None):
    """Kökü yüzeye gömülü delikli kulak levhası, x düzleminde: a ön dip, b arka dip, c delik ve uç yayının ortası (hepsi (z, y)),
    R uç yarıçapı, r delik yarıçapı (0: deliksiz), t kalınlık."""
    def ang(p, sg):
        d = math.hypot(p[0] - c[0], p[1] - c[1])
        return math.atan2(p[1] - c[1], p[0] - c[0]) + sg * math.acos(min(1.0, R / d))
    a0, a1 = ang(a, 1), ang(b, -1)
    while a1 < a0:
        a1 += 2 * math.pi
    out = [(a[0], a[1] - 0.012), a] + [(c[0] + R * math.cos(a0 + (a1 - a0) * k / 7), c[1] + R * math.sin(a0 + (a1 - a0) * k / 7)) for k in range(8)] + [b, (b[0], b[1] - 0.012)]
    plate2s(g, zyp(out), [zyp(circle(c[0], c[1], r, 14))] if r else [], t, zyM(x), lvl=lvl)


def ring(g):
    """Taret halkası: cıvatalı flanş ve bilezik (gövdede)."""
    y = 1.526
    lathe_sec(g, (0, y, 0), 'y', [(1.165, 0.0), (1.165, 0.010), (1.158, 0.014), (1.030, 0.014), (1.022, 0.034), (0.992, 0.040), (0.985, 0.052), (0.985, 0.150)], 64)
    with g.lvl(2):
        for k in range(28):
            a = 2 * math.pi * (k + 0.5) / 28
            nut(g, (1.120 * math.cos(a), y + 0.014, 1.120 * math.sin(a)), (0, 1, 0), 0.038)


# ================================================================ çekme halatı ve kilitler
def cable_run(g):
    """Öndeki çekme halatları: iki ucu kaldırma kulaklarındaki kilitlere ilmekli; biri flanşın üstünden sarkıp rafa iner, öbürü
    rafın üstünde kıvrık lamaların arkasından geçer."""
    r, rb = 0.0110, 0.0155
    La, Lb, Le = Vector((1.154, 1.351, 3.603)), Vector((0.997, 1.369, 3.549)), Vector((1.057, 1.269, 3.747))
    Ra, Rb, Re = Vector((-1.176, 1.318, 3.547)), Vector((-1.059, 1.391, 3.570)), Vector((-1.084, 1.242, 3.713))
    A.shackle(g, La, Lb, Le, rb, col=0x57513F)
    A.shackle(g, Ra, Rb, Re, rb, col=0x57513F)
    yl = lambda z: yf(z) + r + 0.001
    ys = 1.044 + r + 0.001
    # yüksükler: (orta, bağlı kilit, yay üstünde kayma)
    F = {'L1': ((0.971, 1.241, 3.856), Le, (Lb - La), 0.022), 'L2': ((0.999, 1.187, 3.812), Le, (Lb - La), -0.020),
         'R1': ((-0.985, 1.172, 3.794), Re, (Rb - Ra), -0.018), 'R2': ((-0.870, 1.230, 3.680), Re, (Rb - Ra), 0.024)}
    far = {}
    for k, (c, e, ax, off) in F.items():
        ax = ax.normalized()
        e = e + ax * off - (e - (La + Lb) / 2 if e is Le else e - (Ra + Rb) / 2).normalized() * 0.004
        c = Vector(c)
        d = (e - c).normalized()
        a, b = c + d * 0.050, c - d * 0.050
        cylp(g, a, b, 0.0225, 0x6A6354, STEEL, n=14, r2=0.0200, bev=0.003)
        rope_eye(g, a - d * 0.004, e, ax, r, rb)
        far[k] = (b, -d)
    b, d = far['R2']
    c1 = [b - d * 0.004, b + d * 0.040, (-0.725, 1.196, 3.662), (-0.645, yl(3.67) + 0.004, 3.670), (-0.479, yl(3.69), 3.690), (-0.325, yl(3.655), 3.655), (-0.073, yl(3.648), 3.648),
          (0.266, yl(3.751), 3.751), (0.500, yl(3.775) + 0.002, 3.776), (0.565, 1.133, 3.799), (0.627, 1.102, 3.808), (0.700, 1.081, 3.818), (0.775, 1.081, 3.830), (0.855, 1.086, 3.855)]
    b, d = far['L2']
    c1 += [b + d * 0.045, b - d * 0.004]
    b, d = far['R1']
    c2 = [b - d * 0.004, b + d * 0.040, (-0.885, ys + 0.022, 3.800), (-0.790, ys, 3.770), (-0.697, ys, 3.788), (-0.430, ys, 3.751), (-0.322, ys, 3.722), (-0.098, ys, 3.783), (0.262, ys, 3.812),
          (0.430, ys, 3.806), (0.616, ys, 3.777), (0.740, ys, 3.800), (0.812, 1.060, 3.872), (0.850, 1.105, 3.925), (0.880, 1.175, 3.945)]
    b, d = far['L1']
    c2 += [b + d * 0.045, b - d * 0.004]
    for pts in (c1, c2):
        tube(g, _smooth(pts, 4), r, ROPE_C, STEEL, n=7, pat=P_THREAD, caps=False)


def rope_eye(g, F, E, ax, r, rb):
    """Halat gözü: yüksükten (F) çıkıp kilidin yayını (tel ortası E, tel yönü ax, yarıçapı rb) dolanan ilmek."""
    F, E, ax = Vector(F), Vector(E), Vector(ax).normalized()
    d = E - F
    L = d.length
    d.normalize()
    n = d.cross(ax).normalized()
    w = rb + r * 1.15
    pts = [F + n * r * 0.95, F + d * L * 0.30 + n * w * 1.15, F + d * L * 0.72 + n * w * 1.35]
    pts += [E + d * (w * 1.05 * math.sin(t)) + n * (w * 1.25 * math.cos(t)) for t in (0.45, 1.05, 1.57, 2.09, 2.69)]
    pts += [F + d * L * 0.72 - n * w * 1.35, F + d * L * 0.30 - n * w * 1.15, F - n * r * 0.95]
    tube(g, _smooth(pts, 2), r, ROPE_C, STEEL, n=7, caps=False, pat=P_THREAD)


def _smooth(pts, n):
    """Catmull-Rom ile yumuşatılmış çizgi."""
    P = [Vector(p) for p in pts]
    P = [P[0] * 2 - P[1]] + P + [P[-1] * 2 - P[-2]]
    out = []
    for i in range(1, len(P) - 2):
        a, b, c, d = P[i - 1], P[i], P[i + 1], P[i + 2]
        for k in range(n):
            t = k / n
            out.append(0.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    out.append(P[-2])
    return out


# ================================================================ arka yüz
def rear(g):
    """Arka yüz: köşeleri kesik kapı (menteşe barları, yaylı lama, sandık, kare kapak), soketler, çekme gözleri, tahta kol,
    çamurluklar ve lamba kutuları, delikli çekme levhaları, egzoz borusu."""
    zr = -1.26
    Zm = basis((0, 0, zr), (0, 0, -1), (0, 1, 0))       # yerel x = −x (arkadan bakışta sağ), y yukarı, z geri
    X = lambda x: -x
    x, y0, y1 = 0.415, 0.520, 1.287
    door = [(-x + 0.09, y0), (x - 0.09, y0), (x, y0 + 0.12), (x, y1 - 0.09), (x - 0.10, y1), (-x + 0.10, y1), (-x, y1 - 0.09), (-x, y0 + 0.12)]
    with g.at(Zm):
        back = (0, 0, 1)                                 # dünya yönü: gövdeye bakan yüz atılır
        bx = lambda a, b, c, d, z0, z1, **k: dbox(g, X(b), X(a), c, d, z0, z1, down=(0, 0, -1), **k)     # araç x'iyle
        rod = lambda p, q, d, r, **k: cylp(g, (X(p[0]), p[1], d), (X(q[0]), q[1], d if len(q) < 3 else q[2]), r, **k)
        fr = [(px * 1.045, 0.9035 + (py - 0.9035) * 1.045) for px, py in door]
        poly(g, [[(p[0], p[1], 0.006) for p in fr], [(p[0], p[1], 0.006) for p in door]], (0, 0, 1), lvl=1)
        f2 = fr + [fr[0]]
        strip(g, [(p[0], p[1], 0.0) for p in f2], [(p[0], p[1], 0.006) for p in f2], lambda c: (c.x, c.y - 0.9035, 0), lvl=1)
        plate(Drop(g, back), door, [], 0.0, 0.022, 'xy', bev=0.004)
        # menteşeler: vidalı iki levha, dik mil ve başlığı, gövdedeki takoz; kapı boyunca kaynaklı barlar
        for ya, yb, bars in ((1.018, 1.168, ((-0.005, 1.194, 1.177), (-0.005, 1.071, 1.071))), (0.591, 0.741, ((-0.181, 0.766, 0.744), (-0.181, 0.655, 0.625)))):
            bx(-0.424, -0.381, ya, yb, 0.0, 0.034)
            bx(-0.466, -0.428, ya, yb, 0.0, 0.030)
            cyl(g, (X(-0.474), (ya + yb) / 2 + 0.004, 0.026), 0.0175, yb - ya + 0.008, 'y', n=10)
            lathe(g, (X(-0.474), yb + 0.008, 0.026), 'y', [(0.0225, 0.0), (0.0225, 0.007), (0.015, 0.013), (0.0, 0.014)], n=12)
            for (xb, p, q) in bars:
                rod((xb, p), (-0.384, q), 0.025, 0.0095, n=8)
                weld(g, [(X(xb), p + 0.010, 0.0235), (X(-0.37), q + 0.010, 0.0235)], 0.0035, lvl=2)
            hexa(g, [(X(-0.492), ya + 0.055, 0.0), (X(-0.590), ya + 0.105, 0.0), (X(-0.590), ya + 0.125, 0.0), (X(-0.492), ya + 0.130, 0.0),
                     (X(-0.492), ya + 0.055, 0.030), (X(-0.590), ya + 0.105, 0.004), (X(-0.590), ya + 0.125, 0.004), (X(-0.492), ya + 0.130, 0.030)], lvl=1)
            with g.lvl(2):
                for yy in (ya + 0.018, yb - 0.018):
                    for px, dd in ((-0.392, 0.034), (-0.413, 0.034), (-0.440, 0.030)):
                        nut(g, (X(px), yy, dd), (0, 0, 1), 0.0135)
        # kilit göbeği ve kolu
        lathe(g, (X(0.336), 1.091, 0.022), 'z', [(0.029, 0.0), (0.029, 0.007), (0.023, 0.011), (0.023, 0.030), (0.0, 0.031)], n=14)
        with g.lvl(1):
            bx(0.356, 0.392, 1.096, 1.120, 0.022, 0.036)
            loft(g, [[(X(px) + a, py + b, dd) for a, b, dd in ((-0.0075, -0.003, 0.040), (0.0075, 0.003, 0.040), (0.0075, 0.003, 0.047), (-0.0075, -0.003, 0.047))]
                     for px, py in ((0.330, 1.076), (0.287, 0.966))])
            with g.at(Tr(X(0.336), 1.091, 0.0532) @ Rz(0.5)):
                quad(g, [(-0.009, -0.009, 0), (0.009, -0.009, 0), (0.009, 0.009, 0), (-0.009, 0.009, 0)], (0, 0, 1), WIN_C, BLACK)
        # yaylı lama, ucundaki U demiri, kıskaç levhası ve asma kilit
        sec = lambda px, py, h: [(X(px), py - h, 0.028), (X(px), py + h, 0.028), (X(px), py + h * 0.8, 0.040), (X(px), py - h * 0.8, 0.040)]
        loft(g, [sec(0.166, 1.130, 0.009), sec(0.020, 1.127, 0.010), sec(-0.055, 1.125, 0.012), sec(-0.080, 1.125, 0.021), sec(-0.130, 1.123, 0.021), sec(-0.155, 1.122, 0.012),
                 sec(-0.250, 1.121, 0.009), sec(-0.366, 1.119, 0.004)])
        with g.lvl(1):
            A.staple(g, (X(0.170), 1.130, 0.022), (0, 1, 0), (0, 0, 1), 0.060, 0.030, 0.0050, feet=False)
            bx(-0.127, -0.084, 1.026, 1.184, 0.041, 0.050)
            bx(-0.120, -0.091, 1.030, 1.180, 0.022, 0.041)
            nut(g, (X(-0.105), 1.165, 0.050), (0, 0, 1), 0.016)
            boxr(g, X(-0.092), X(-0.118), 1.030, 1.052, 0.052, 0.068, STEEL_C, STEEL, bev=0.003)
            tube(g, [(X(-0.105) + 0.008 * math.cos(t), 1.052 + 0.014 * math.sin(t), 0.060) for t in [math.pi * k / 5 for k in range(6)]], 0.0028, BRIGHT_C, BRIGHT, n=5, caps=False, lvl=2)
        # kare kapak (tabanı kaynaklı)
        bx(-0.147, 0.138, 0.752, 1.030, 0.022, 0.029)
        bx(-0.123, 0.114, 0.751, 1.009, 0.029, 0.052, bev=0.004)
        with g.lvl(2):
            for px in (0.118, -0.127):
                weld(g, [(X(px), 0.757, 0.030), (X(px), 1.010, 0.030)], 0.0045)
        # sandık: kapağı taşkın, iki paslı mandal
        bx(-0.174, 0.313, 0.507, 0.724, 0.022, 0.078, bev=0.004)
        bx(-0.178, 0.317, 0.722, 0.742, 0.022, 0.083, bev=0.003)
        with g.lvl(1):
            for px in (0.1935, -0.0795):
                bx(px - 0.0175, px + 0.0175, 0.742, 0.800, 0.022, 0.027, col=RUSTY_C, cls=STEEL)
                bx(px - 0.0175, px + 0.0175, 0.7415, 0.7465, 0.022, 0.0885, col=RUSTY_C, cls=STEEL)
                boxr(g, X(px + 0.0175), X(px - 0.0175), 0.658, 0.744, 0.0835, 0.0885, RUSTY_C, STEEL)
                torus(g, (X(px), 0.680, 0.090), 'y', 0.008, 0.0028, STEEL_C, STEEL, n=8, m=5)
            bx(0.143, 0.219, 0.752, 0.785, 0.022, 0.040)
            rod((0.050, 0.760), (0.045, 0.655, 0.0815), 0.0865, 0.0045, col=RUSTY_C, cls=STEEL, n=6)
            A.lug(g, (X(-0.333), 0.567, 0.028), (0, 0, 1), (0.25, 0.97, 0), 0.020, 0.009, 0.010, 0.030)
        # tahta kol: kelebek somunlu kıskaçta
        cyl(g, (X(-0.075), 1.336, 0.026), 0.0195, 0.798, 'x', A.SP.WOOD2_C, WOOD, n=10)
        for px in (0.312, -0.4045):
            w = 0.0325 if px < 0 else 0.012
            bx(px - w, px + w, 1.289, 1.362, 0.0, 0.020, lvl=1)
            loft(g, [[(X(px) + a, 1.336 + 0.0225 * math.sin(t), 0.026 + 0.0225 * math.cos(t)) for a in (-w, w)] + [(X(px) + a, 1.336 + 0.0265 * math.sin(t), 0.026 + 0.0265 * math.cos(t)) for a in (w, -w)]
                     for t in [math.radians(v) for v in (-100, -60, -20, 20, 60, 100)]], lvl=1)
        with g.lvl(2):
            cylp(g, (X(-0.4045), 1.300, 0.020), (X(-0.4045), 1.300, 0.048), 0.005, STEEL_C, STEEL, n=6)
            for sg in (1, -1):
                boxr(g, X(-0.4045) + min(0, sg * 0.018), X(-0.4045) + max(0, sg * 0.018), 1.294, 1.306, 0.036, 0.041, STEEL_C, STEEL)
        # yuvarlak köşeli kılıf (sağ üstte)
        plate(Drop(g, back), rrect(X(-0.494), 1.182, X(-0.572), 1.362, 0.020, 3), [], 0.0, 0.040, 'xy', bev=0.006)
        bx(-0.574, -0.492, 1.205, 1.213, 0.0, 0.043, lvl=1)
        # sağ levha: siperli kutu, soket, tokmaklı kutu, kol ve kablo
        hexa(g, [(X(-0.467), 0.954, 0.0), (X(-0.600), 0.954, 0.0), (X(-0.600), 1.036, 0.0), (X(-0.467), 1.036, 0.0),
                 (X(-0.467), 0.954, 0.072), (X(-0.600), 0.954, 0.072), (X(-0.600), 1.030, 0.030), (X(-0.467), 1.030, 0.030)])
        bx(-0.609, -0.466, 0.747, 0.902, 0.0, 0.020)
        bx(-0.560, -0.484, 0.777, 0.862, 0.020, 0.030, lvl=1)
        lathe(g, (X(-0.522), 0.820, 0.030), 'z', [(0.030, 0.0), (0.030, 0.008), (0.024, 0.012), (0.024, 0.040), (0.020, 0.044), (0.0, 0.044)], n=14)
        bx(-0.683, -0.577, 0.619, 0.747, 0.0, 0.044)
        lathe(g, (X(-0.630), 0.676, 0.044), 'z', [(0.038, 0.0), (0.037, 0.018), (0.031, 0.024), (0.0, 0.025)], n=16)
        with g.lvl(2):
            boxr(g, X(-0.630) - 0.004, X(-0.630) + 0.004, 0.646, 0.706, 0.066, 0.075, bev=0)
            for (px, py) in ((-0.490, 0.783), (-0.554, 0.783), (-0.490, 0.856), (-0.554, 0.856)):
                nut(g, (X(px), py, 0.030), (0, 0, 1), 0.011)
            tube(g, _smooth([(X(-0.535), 0.805, 0.055), (X(-0.556), 0.770, 0.050), (X(-0.590), 0.762, 0.036), (X(-0.600), 0.800, 0.024)], 3), 0.0038, STEEL_C, STEEL, n=5, caps=False)
        with g.lvl(1):
            rod((-0.446, 0.458), (-0.607, 0.604), 0.018, 0.0065, col=STEEL_C, cls=STEEL, n=6)
            for (px, py) in ((-0.446, 0.458), (-0.607, 0.604)):
                cyl(g, (X(px), py, 0.012), 0.016, 0.024, 'z', n=10)
            tube(g, _smooth([(X(-0.536), 0.930, 0.030), (X(-0.560), 0.915, 0.040), (X(-0.640), 0.958, 0.030), (X(-0.729), 1.013, 0.022), (X(-0.760), 1.070, 0.014)], 3), 0.0095, BLACK_C, RUBBER, n=7, caps=False)
        # sol levha: siperli kutu, yuvarlak kapaklı ağız, raf, küçük kutu
        hexa(g, [(X(0.582), 0.936, 0.0), (X(0.455), 0.936, 0.0), (X(0.455), 1.011, 0.0), (X(0.582), 1.011, 0.0),
                 (X(0.582), 0.936, 0.066), (X(0.455), 0.936, 0.066), (X(0.455), 1.005, 0.030), (X(0.582), 1.005, 0.030)])
        bx(0.462, 0.594, 0.779, 0.932, 0.0, 0.016)
        lathe(g, (X(0.528), 0.856, 0.016), 'z', [(0.047, 0.0), (0.047, 0.038), (0.053, 0.041), (0.053, 0.054), (0.046, 0.060), (0.0, 0.061)], n=20)
        with g.lvl(1):
            hexa(g, [(X(0.616), 0.750, 0.0), (X(0.487), 0.750, 0.0), (X(0.487), 0.777, 0.0), (X(0.616), 0.777, 0.0),
                     (X(0.616), 0.750, 0.070), (X(0.487), 0.750, 0.070), (X(0.487), 0.757, 0.070), (X(0.616), 0.757, 0.070)])
            bx(0.624, 0.749, 0.762, 0.862, 0.0, 0.040, bev=0.003)
            bx(0.516, 0.540, 0.900, 0.934, 0.016, 0.050)
            boxr(g, X(0.532), X(0.524), 0.820, 0.892, 0.074, 0.084)
        with g.lvl(2):
            for (px, py) in ((0.472, 0.790), (0.584, 0.790), (0.472, 0.921), (0.584, 0.921)):
                nut(g, (X(px), py, 0.016), (0, 0, 1), 0.013)
            for (px, py) in ((0.636, 0.774), (0.737, 0.774), (0.636, 0.850), (0.737, 0.850)):
                nut(g, (X(px), py, 0.040), (0, 0, 1), 0.012)
        # çekme gözleri: oval halka ve üçgen tabanı
        for px, sg in ((0.705, -1), (-0.705, 1)):
            with g.at(Tr(X(px), 0.941, 0.0) @ Rz(sg * 0.44)):
                bump(g, Rx(math.pi / 2), 0.080, 0.056, 0.016, 0.016)
                torus(g, (0, 0, 0.030), 'z', 0.0445, 0.0155, n=20, m=8, M=Sc(1.22, 0.70, 1.0))
    # basamak sacları (hafif eğik), arkasındaki zikzak kenarlı lama
    for (a, b, zig) in ((0.430, 1.160, [(0.435, 1.151), (0.552, 1.151), (0.574, 1.117), (0.709, 1.117), (0.735, 1.151), (0.829, 1.151), (0.851, 1.117), (1.007, 1.117), (1.032, 1.151), (1.140, 1.151)]),
                        (-1.139, -0.586, [(-1.140, 1.117), (-1.070, 1.117), (-1.045, 1.151), (-0.900, 1.151), (-0.870, 1.117), (-0.710, 1.117), (-0.680, 1.151), (-0.540, 1.151)])):
        P = lambda pts, out, **k: poly(g, [pts], out, **k)
        P([(a, 1.078, zr), (b, 1.078, zr), (b, 1.090, -1.450), (a, 1.090, -1.450)], (0, 1, 0))
        P([(a, 1.071, zr), (b, 1.071, zr), (b, 1.083, -1.450), (a, 1.083, -1.450)], (0, -1, 0))
        P([(a, 1.083, -1.450), (b, 1.083, -1.450), (b, 1.090, -1.450), (a, 1.090, -1.450)], (0, 0, -1))
        for q, sg in ((a, -1), (b, 1)):
            side_poly(g, [(zr, 1.071), (zr, 1.078), (-1.450, 1.090), (-1.450, 1.083)], q, sg, lvl=1)
        plate(Drop(g, (0, 0, 1), (0, -1, 0)), [(zig[0][0], 1.079)] + zig + [(zig[-1][0], 1.079)], [], zr - 0.010, zr, 'xy')
    for x in (1.145, 0.57, 0.0, -0.57, -1.145):          # flanşın altındaki beş takviye
        yb = yf(-1.35)
        prism(Drop(g, (0, 0, 1)), [(-1.23, yf(-1.23)), (-1.23, 1.510), (-1.268, 1.500), (-1.360, yb)], x - 0.007, x + 0.007, 'zy')
    for s in A.sides(g):
        # arka çamurluk: paletin arkasında dik sac (iç alt köşesi kesik), içeride dar dönüş
        o = [(0.860, 0.893), (0.939, 0.795), (1.160, 0.790), (1.160, 1.084), (0.860, 1.084)]
        plate2s(g, [(-px, py) for px, py in o], [], 0.006, basis((0, 0, -1.447), (0, 0, -1), (0, 1, 0)))
        for sg, d in ((-1, 0.0), (1, 0.005)):
            side_poly(g, [(-1.449, 0.893), (-1.449, 1.084), (-1.395, 1.082), (-1.395, 0.965)], 0.860 + d, sg, lvl=1 if sg > 0 else None)
        # lamba kutusu: düz üst, eğik siper, dik yüz; iki küçük, bir büyük kırmızı lamba
        x0, x1 = 1.160, 1.330
        P = lambda pts, out, **k: poly(g, [pts], out, **k)
        P([(x0, 1.031, zr), (x1, 1.031, zr + 0.06), (x1, 1.031, -1.367), (x0, 1.031, -1.367)], (0, 1, 0))
        P([(x0, 1.031, -1.367), (x1, 1.031, -1.367), (x1 + 0.018, 0.985, -1.470), (x0, 0.985, -1.470)], (0, 1, -0.5))
        P([(x0, 0.985, -1.470), (x1 + 0.018, 0.985, -1.470), (x1 + 0.018, 0.978, -1.470), (x0, 0.978, -1.470)], (0, 0, -1), lvl=1)
        P([(x0, 0.978, -1.470), (x1 + 0.018, 0.978, -1.470), (x1, 1.000, -1.420), (x0, 1.000, -1.420)], (0, -1, 0), lvl=1)
        zf = -1.452
        P([(x0, 0.995, zf), (x1 - 0.004, 0.995, zf), (x1 - 0.004, 0.875, zf), (1.291, 0.795, zf), (x0, 0.790, zf)], (0, 0, -1))
        side_poly(g, [(zr + 0.06, 1.004), (zr + 0.06, 1.031), (-1.367, 1.031), (-1.462, 0.989), (zf, 0.984), (zf, 0.875), (-1.372, 0.875), (-1.342, 0.893), (-1.247, 0.998)], x1 - 0.002, 1)
        P([(x1 - 0.004, 0.875, zf), (1.291, 0.795, zf), (1.291, 0.795, -1.405), (x1 - 0.004, 0.875, -1.405)], (0.8, -0.6, 0), lvl=1)
        P([(1.291, 0.795, zf), (x0, 0.790, zf), (x0, 0.790, -1.405), (1.291, 0.795, -1.405)], (0, -1, 0), lvl=1)
        side_poly(g, [(zf, 0.790), (zf, 0.995), (-1.405, 0.995), (-1.405, 0.790)], x0, -1, lvl=1)
        P([(x0, 0.995, -1.405), (x1 - 0.004, 0.995, -1.405), (x1 - 0.004, 0.875, -1.405), (1.291, 0.795, -1.405), (x0, 0.790, -1.405)], (0, 0, 1), lvl=1)
        for (px, py, r) in ((1.211, 0.950, 0.029), (1.291, 0.950, 0.029), (1.250, 0.856, 0.050)):
            with g.at(basis((px, py, zf), (0, 0, -1), (0, 1, 0))):
                lathe(g, (0, 0, 0), 'z', [(r * 1.16, 0.0), (r * 1.16, 0.012), (r * 1.02, 0.015)], n=16, lvl=1)
                lathe(g, (0, 0, 0), 'z', [(r * 1.02, 0.0), (r * 1.02, 0.015), (r * 0.72, 0.022), (0.0, 0.025)], A.SP.RED_C, GLASS, n=16)
        # kaldırma ve çekme levhası: gövdenin arka köşesinden yükselen pencereli kol, ucunda göz
        out = [(-1.262, 1.08), (-1.464, 1.266), (-1.559, 1.356), (-1.577, 1.419)]
        out += [(-1.524 + 0.058 * math.cos(a), 1.525 + 0.058 * math.sin(a)) for a in [math.radians(v) for v in (180, 150, 120, 90, 60, 30, 0)]]
        out += [(-1.460, 1.437), (-1.448, 1.362), (-1.262, 1.372)]
        win = [(-1.275, 1.322), (-1.380, 1.323), (-1.400, 1.300), (-1.275, 1.155)]
        plate2s(g, zyp(out), [zyp([(-1.524 + 0.025 * math.cos(a), 1.525 + 0.025 * math.sin(a)) for a in [2 * math.pi * k / 12 for k in range(12)]]), zyp(win)], 0.030, zyM(1.185))
    # egzoz: sol yan gözün arkasından çıkıp yukarı kıvrılan boru, açık ağız
    p = _smooth([(1.245, 1.060, -1.170), (1.247, 1.100, -1.225), (1.250, 1.155, -1.293), (1.258, 1.235, -1.352), (1.267, 1.280, -1.405), (1.272, 1.296, -1.455)], 3)
    tube(g, p, 0.045, 0x2C2723, STEEL, n=16, caps=False)
    u = (p[-1] - p[-2]).normalized()
    M, _ = look(p[-1], p[-1] + u)
    with g.at(M):
        lathe_sec(g, (0, 0, 0), 'z', [(0.045, -0.01), (0.0475, 0.0), (0.0475, 0.008), (0.0405, 0.008), (0.0405, -0.07), (0.0, -0.07)], 16, col=0x1C1A18, cls=BLACK, lvl=1)


# ================================================================ taret
A_ = (0.760, 2.494, 0.645)
AP = (0.740, 2.451, 0.728)
B_ = (0.764, 1.680, 1.211)
V1 = (0.510, 1.683, 1.3503)                  # ön levhanın alt kenarındaki köşe
C_ = (1.120, 1.671, 0.325)
D_ = (1.136, 1.673, -0.188)
E_ = (0.755, 2.4825, -0.535)
F_ = (0.402, 2.371, -1.411)
G_ = (0.524, 1.914, -1.394)
J_ = (0.811, 1.919, -0.759)
H_ = (0.957, 1.663, -0.577)
K_ = (0.455, 1.659, -1.151)
SX0, SX1 = 0.350, 0.600                      # top yarığı (yandan)
SZ0 = 0.445                                  # yarığın tavandaki arka kenarı
SYB = 2.000                                  # yarığın altı
HXS = 0.345                                  # orta gövdenin yan sacları
TY, TZ = PITCH[1], PITCH[2]
PR = 0.190                                   # boş kovan deliğinin yarıçapı
XK = 0.390                                   # ön levhanın iç ucundaki büküm
YQ = 2.391                                   # ön levhanın yarık kenarındaki üst köşesi


def yr(z):
    """Tavanın üst yüzü."""
    return 2.4825 + (z + 0.535) * 0.00975


def zfp(x, y):
    """Ön levhanın düzlemi (AP ve B_ üstünde); XK'dan içeride levha bükülüp öne bakar."""
    return 0.728 - 0.555 * (max(x, XK) - 0.740) - 0.644 * (y - 2.451) + 0.06 * max(0.0, XK - x)


def _plane(p, q, r):
    p, q, r = Vector(p), Vector(q), Vector(r)
    n = (q - p).cross(r - p).normalized()
    if n.x < 0:
        n = -n
    return p, n


def _on(pl, y, z):
    p, n = pl
    return (p.x - (n.y * (y - p.y) + n.z * (z - p.z)) / n.x, y, z)


def turret(g):
    t1, t2 = _plane(A_, B_, C_), _plane(A_, C_, D_)
    # A–C kırığının boş kovan deliğini kestiği açılar (z-y düzleminde, delik merkezi muyluda)
    (za, ya), (zc, yc) = (A_[2] - TZ, A_[1] - TY), (C_[2] - TZ, C_[1] - TY)
    dz, dy = zc - za, yc - ya
    a, b, c = dz * dz + dy * dy, 2 * (za * dz + ya * dy), za * za + ya * ya - PR * PR
    q = math.sqrt(b * b - 4 * a * c)
    ang = []
    for t in ((-b - q) / (2 * a), (-b + q) / (2 * a)):
        ang.append(math.atan2(ya + dy * t, za + dz * t))
    at, ab = ang                                # üst ve alt kesişme açısı
    pt = lambda pl, th: _on(pl, TY + PR * math.sin(th), TZ + PR * math.cos(th))
    n = 14
    arc1 = [pt(t1, at + (ab - at) * k / n) for k in range(n + 1)]                       # ön yarım (üstten alta, önden)
    ab2 = ab + 2 * math.pi if ab < at else ab
    arc2 = [pt(t2, ab2 + (at - ab2) * k / n) for k in range(n + 1)]                     # arka yarım (alttan üste)
    crease = lambda th: tuple(Vector(A_).lerp(Vector(C_), ((TY + PR * math.sin(th)) - A_[1]) / (C_[1] - A_[1])))
    arc1[0], arc1[-1] = crease(at), crease(ab)
    arc2[0], arc2[-1] = crease(ab), crease(at)
    hole = arc1 + arc2[1:]
    for s in A.sides(g):
        # yan yüzler
        facet(g, [A_] + arc1 + [C_, B_, AP])
        facet(g, [A_, E_, D_, C_] + arc2)
        facet(g, [E_, D_, H_, J_, G_, F_])
        # delik ağzının iç duvarı ve kaynaklı çerçevesi
        inner = [(min(p[0] - 0.02, 0.800), p[1], p[2]) for p in hole]
        strip(g, hole, inner, lambda c: (0, TY - c.y, TZ - c.z), lvl=1)
        weld(g, [tuple(Vector(p) + Vector((0.002, 0, 0))) for p in hole], 0.0115, lvl=None)
        # tavanla ön levha arasındaki dar pah
        fp = lambda x_, y_: (x_, y_, zfp(x_, y_))
        facet(g, [A_, AP, fp(SX1, YQ), (SX1, yr(0.645), 0.645)], out=(0, 1, 1))
        # ön levha (yarığın dışı ve altı; yarığın dış alt köşesi yuvarlak) ve öne bükülen iç ucu (altta orta gövdenin dar alnını örter)
        rc = 0.032
        cor = [(SX1 - rc + rc * math.cos(t), SYB + rc + rc * math.sin(t)) for t in (0.0, -math.pi / 6, -math.pi / 3, -math.pi / 2)]
        facet(g, [AP, B_, V1, fp(XK, 1.708), fp(XK, SYB)] + [fp(*c_) for c_ in cor[::-1]] + [fp(SX1, YQ)], out=(0.4, 0.5, 0.8))
        cut = [(HXS, 1.795), (0.341, 1.752), (0.330, 1.724), (0.307, 1.709)]
        facet(g, [fp(XK, SYB), fp(XK, 1.708)] + [fp(*c_) for c_ in cut[::-1]] + [fp(HXS, SYB)], out=(0, 0.5, 1))
        strip(g, [fp(*c_) for c_ in cut], [(x_, y_, 1.354) for x_, y_ in cut], (-1, 0.4, 0), lvl=1)
        # yarığın dış duvarı, altı, arka kenarı
        side_poly(g, [(SZ0, yr(SZ0)), (0.645, yr(0.645)), (zfp(SX1, YQ), YQ), (zfp(SX1, SYB + rc), SYB + rc), (SZ0, SYB + rc)], SX1, -1)
        strip(g, [(x_, y_, SZ0) for x_, y_ in cor], [fp(*c_) for c_ in cor], (-1, 1, 0))
        poly(g, [[(HXS, SYB, SZ0), (SX1 - rc, SYB, SZ0), fp(SX1 - rc, SYB), fp(XK, SYB), fp(HXS, SYB)]], (0, 1, 0))
        poly(g, [[(SX0, 2.40, SZ0), (SX1, 2.40, SZ0), (SX1, yr(SZ0), SZ0), (SX0, yr(SZ0), SZ0)]], (0, 0, 1))
        # arka alt gövde (kıç çıkıntısının altında)
        facet(g, [H_, K_, (K_[0], 1.917, K_[2]), J_])
        # kaldırma kulakları
        yc = lambda z_: 2.494 - 0.518 * (z_ - 0.645)
        ear(g, 0.627, (0.776, yc(0.776)), (0.652, yc(0.652)), (0.7455, 2.4760), 0.027, 0.0160, 0.014)
        ear(g, 0.728, (-0.350, yr(-0.350)), (-0.530, yr(-0.530)), (-0.447, 2.527), 0.025, 0.0160, 0.011)
        with g.lvl(2):
            for x_, za_, zb_, f_ in ((0.627, 0.652, 0.776, yc), (0.728, -0.350, -0.530, yr)):
                for sx in (-0.0085, 0.0085):
                    weld(g, [(x_ + sx, f_(za_) + 0.001, za_), (x_ + sx, f_(zb_) + 0.001, zb_)], 0.0050, lvl=2)
    M_ = lambda pts: pts + [mx(p) for p in pts[::-1]]
    # tavan (yarıklar için çentikli) ve arkaya eğilen kısmı
    zt = 0.680
    half = [(0.0, yr(zt), zt), (SX0, yr(zt), zt), (SX0, yr(SZ0), SZ0), (SX1, yr(SZ0), SZ0), (SX1, yr(0.645), 0.645), A_, E_]
    facet(g, half + [mx(p) for p in half[:0:-1]], out=(0, 1, 0))
    facet(g, M_([E_, F_]), out=(0, 1, 0))
    facet(g, M_([F_, G_]), out=(0, 0, -1))
    facet(g, M_([(K_[0], 1.917, K_[2]), K_]), out=(0, 0, -1))
    # kıç çıkıntısının altı ve taretin altı
    facet(g, [J_, G_, mx(G_), mx(J_), (-K_[0], 1.917, K_[2]), (K_[0], 1.917, K_[2])], out=(0, -1, 0))
    bot = [(0.307, 1.709, zfp(0.307, 1.709)), (XK, 1.708, zfp(XK, 1.708)), V1, B_, C_, D_, H_, K_]
    facet(g, bot + [mx(p) for p in bot[::-1]], out=(0, -1, 0))
    housing(g)
    roof(g)
    for s in A.sides(g):
        aerial(g, s)
    # kaynak dikişleri: ana levha birleşimleri
    with g.lvl(2):
        for s in A.sides(g):
            for (p, q) in ((AP, B_), (E_, D_), (E_, F_), (F_, G_)):
                weld(g, [p, q], 0.0055, lvl=2)


def housing(g):
    """Topların arasındaki orta gövde: eğik sac bütün genişlikte iner, önde iki yanda dar dik alınla biter; ortasına ayrı bir
    burun sacı kaynaklı (üst kenarı 5 mm yükseklikte ek yeri), kavisle taretin altına döner. Yan saclar ve iri cıvatalar."""
    zt, x, xn, sl, zs = 0.680, HXS, 0.305, 0.56, 1.355
    ys = lambda z: yr(zt) - sl * (z - zt)
    h, zn, yb = 0.005, 1.212, 1.700
    cz, cy, R = 1.2695, 1.897, 0.2395
    arc = [(cz + R * math.cos(math.radians(54 - 106.8 * k / 12)), cy + R * math.sin(math.radians(54 - 106.8 * k / 12))) for k in range(13)]
    for s in A.sides(g):
        side_poly(g, [(SZ0, yb), (zs, yb), (zs, ys(zs)), (zt, yr(zt)), (SZ0, yr(SZ0))], x, 1)
        poly(g, [[(xn, yb, zs), (x, yb, zs), (x, ys(zs), zs), (xn, ys(zs), zs)]], (0, 0, 1))          # dar alın
        side_poly(g, [(zs, 1.708), (1.400, 1.708)] + arc[::-1] + [(zs, ys(zs) + h)], xn, 1)              # burnun yanı
        side_poly(g, [(zn, ys(zn)), (zs, ys(zs)), (zs, ys(zs) + h), (zn, ys(zn) + h)], xn, 1, lvl=1)
        with g.lvl(1):
            for (y, z) in ((2.023, 1.220), (1.890, 1.289)):
                lathe(g, (x, y, z), 'x', [(0.030, 0.0), (0.030, 0.006), (0.024, 0.012), (0.0, 0.013)], n=16)
        weld(g, [(xn + 0.002, ys(zs) - 0.004, zs + 0.002), (xn + 0.002, 1.74, zs + 0.002)], 0.0055, lvl=2)
    # eğik sac (burnun altında kalan yeri kesik)
    q = [(-x, zt), (x, zt), (x, zs), (xn, zs), (xn, zn), (-xn, zn), (-xn, zs), (-x, zs)]
    poly(g, [[(a, ys(b), b) for a, b in q]], (0, 1, 0.56))
    # burun sacı: üst kenarı, düz yeri, yayı
    poly(g, [[(-xn, ys(zn), zn), (xn, ys(zn), zn), (xn, ys(zn) + h, zn), (-xn, ys(zn) + h, zn)]], (0, 0.4, -1), lvl=1)
    prof = [(zn, ys(zn) + h)] + arc + [(1.400, 1.708)]
    strip(g, [(-xn, y, z) for z, y in prof], [(xn, y, z) for z, y in prof], lambda c: (0, c.y - cy + 0.25 * max(0.0, cz - c.z), max(0.05, c.z - cz)))
    # taret altı sacının öne taşan dudağı
    lip = [(-0.512, 1.330), (-0.512, 1.356), (-0.395, 1.417), (0.395, 1.417), (0.512, 1.356), (0.512, 1.330)]
    plate(Drop(g, (0, 0, -1)), lip, [], 1.690, 1.7055, 'xz')
    # tavandaki kapak: kırıkta bükülü, arkada iki menteşe, eğik yüzünde telden kulp
    k0, k1, w, t = 0.468, 0.850, 0.270, 0.010
    pts = [(k0, yr(k0)), (zt, yr(zt)), (k1, ys(k1))]
    strip(g, [(-w, y + t, z) for z, y in pts], [(w, y + t, z) for z, y in pts], (0, 1, 0.2))
    for sx in (1, -1):
        strip(g, [(sx * w, y, z) for z, y in pts], [(sx * w, y + t, z) for z, y in pts], (sx, 0, 0), lvl=1)
    z, y = pts[-1]
    poly(g, [[(-w, y, z), (w, y, z), (w, y + t, z), (-w, y + t, z)]], (0, 0, 1), lvl=1)
    poly(g, [[(-w, yr(k0), k0), (w, yr(k0), k0), (w, yr(k0) + t, k0), (-w, yr(k0) + t, k0)]], (0, 0, -1), lvl=1)
    y0 = yr(k0)
    for sx in (1, -1):
        c = sx * 0.1535
        X4 = lambda a, b, ya, yb_, zz: [(a, ya, zz), (b, ya, zz), (b, yb_, zz), (a, yb_, zz)]
        for dx in (-0.021, 0.021):              # kapağın arkasında tavana basan iki bacak
            loft(Drop(g, (0, -1, 0)), [X4(c + dx - 0.010, c + dx + 0.010, y0 - 0.002, y0 + 0.006, 0.382), X4(c + dx - 0.010, c + dx + 0.010, y0 - 0.002, y0 + 0.012, 0.440),
                                       X4(c + dx - 0.010, c + dx + 0.010, y0 - 0.002, y0 + 0.030, 0.470)], lvl=1)
        cyl(g, (c, y0 + 0.019, 0.468), 0.0135, 0.062, 'x', n=10, lvl=1)
        loft(Drop(g, (0, -1, 0)), [X4(c - 0.010, c + 0.010, y0 + 0.008, y0 + 0.034, 0.462), X4(c - 0.018, c + 0.018, y0 + t - 0.001, y0 + 0.026, 0.484),
                                   X4(c - 0.018, c + 0.018, y0 + t - 0.001, y0 + 0.017, 0.508)], lvl=1)
    zc = 0.7685
    A.staple(g, (0, ys(zc) + t, zc), (0, -sl, 1.0), (0, 1.0, sl), 0.1685, 0.042, 0.0062)


def roof(g):
    """Tavan takımı: ortadaki yamuk kabarıklık, iki periskop başlığı ve arkalarındaki koruma çubuğu, iki kapak, havalandırma."""
    # yamuk kabarıklık: önü uzun ve yatık, tepesi dar, arkası dik
    z0, z1, zt0, zt1 = 0.175, -0.307, -0.150, -0.228
    b0 = [(-0.249, yr(z0), z0), (0.249, yr(z0), z0), (0.229, yr(z1), z1), (-0.229, yr(z1), z1)]
    t0 = [(-0.172, 2.550, zt0), (0.172, 2.550, zt0), (0.168, 2.553, zt1), (-0.168, 2.553, zt1)]
    loft(Drop(g, (0, -1, 0)), [b0, t0])
    weld(g, [Vector((p[0] * 1.012, p[1] + 0.002, p[2])) for p in b0 + [b0[0]]], 0.0100, lvl=1)
    for sx in (1, -1):
        with g.at(Tr(sx * 0.532, yr(0.08), 0.08)):
            bump(g, ID, 0.034, 0.046, 0.008, 0.006, lvl=1)
            bump(g, Tr(0, 0.008, 0), 0.020, 0.034, 0.030, 0.008, lvl=1)
    for sx in (1, -1):
        sight(g, sx * 0.3155)
    # koruma çubuğu: iki üçgen ayakta
    yb, zb = 2.643, -0.577
    cylp(g, (-0.500, yb, zb), (0.500, yb, zb), 0.0095, n=8)
    for sx in (1, -1):
        ear(g, sx * 0.488, (-0.518, yr(-0.518)), (-0.591, yrr(-0.591)), (zb, yb), 0.0150, 0.0, 0.013)
        with g.lvl(2):
            weld(g, [(sx * 0.4965, yrr(z_) + 0.001, z_) for z_ in (-0.517, -0.592)], 0.0055, lvl=2)
            A.rv(g, (sx * 0.500, yb, zb), (sx, 0, 0), 0.019)
    # tavan kapakları (eğik arka tavanda)
    ta = math.atan2(E_[1] - F_[1], E_[2] - F_[2])
    M = lambda x, z: Tr(x, yrr(z), z) @ Rx(-ta)
    for sx in (1, -1):
        with g.at(M(sx * 0.285, -0.802)):
            dn = tuple(g.wdir((0, -1, 0)))
            out = rrect(-0.252, -0.198, 0.252, 0.198, 0.045, 3)
            plate(Drop(g, dn), out, [], 0.0, 0.010, 'xz')
            for dx in (-0.1195, 0.1195):        # yassı lamadan kemerli tutamak: önde cıvatalı
                arc = [(0.128, 0.0125), (0.106, 0.0125), (0.092, 0.024), (0.072, 0.037), (0.048, 0.040), (0.028, 0.032), (0.016, 0.012)]
                q = [[(dx + sg * 0.018, y - e, z) for sg, e in ((-1, 0.005), (1, 0.005), (1, 0.0), (-1, 0.0))] for z, y in arc]
                loft(g, q, lvl=1)
                nut(g, (dx, 0.0125, 0.116), (0, 1, 0), 0.017)
            # arka menteşe: iki sarma ayak arasında kalın yaylı boğum
            cyl(g, (0, 0.029, -0.187), 0.0245, 0.118, 'x', HINGE_C, n=14)
            loft(Drop(g, dn), [[(sx * 0.034, y, zz) for sx, y in ((-1, 0.004), (1, 0.004), (1, h1_), (-1, h1_))] for zz, h1_ in ((-0.190, 0.056), (-0.170, 0.053), (-0.142, 0.022))], HINGE_C)
            weld(g, [(-0.035, 0.011, -0.160), (-0.035, 0.011, -0.140), (0.035, 0.011, -0.140), (0.035, 0.011, -0.160)], 0.0045, lvl=2)
            pz = [(-0.160, 0.012), (-0.160, 0.036), (-0.170, 0.050), (-0.187, 0.057), (-0.204, 0.054), (-0.222, 0.045), (-0.280, 0.026), (-0.288, 0.022), (-0.288, 0.0),
                  (-0.202, 0.0), (-0.202, 0.012)]
            for dx in (-0.0865, 0.0865):
                prism(Drop(g, dn), pz, dx - 0.0265, dx + 0.0265, 'zy', HINGE_C)
                cyl(g, (dx * 1.35, 0.029, -0.187), 0.0125, 0.012, 'x', STEEL_C, STEEL, n=8, lvl=2)
                weld(g, [(dx - 0.029, 0.002, -0.232), (dx - 0.029, 0.002, -0.289), (dx + 0.029, 0.002, -0.289), (dx + 0.029, 0.002, -0.232)], 0.0045, lvl=2)
    # havalandırma silindiri (sağ), kapaklı, oval
    with g.at(Tr(-0.590, yrr(-0.613) - 0.012, -0.613) @ Sc(1.0, 1.0, 1.185)):
        lathe(g, (0, 0, 0), 'y', [(0.072, 0.0), (0.072, 0.016), (0.063, 0.020), (0.063, 0.140), (0.066, 0.143), (0.066, 0.158), (0.059, 0.166), (0.0, 0.168)], n=22)


def yrr(z):
    """Arkaya eğilen tavanın yüzü."""
    return lerp(E_[1], F_[1], (z - E_[2]) / (F_[2] - E_[2])) if z < E_[2] else yr(z)


def _kolon(d=0.0):
    """Periskop gövdesinin üstten görünüşü (x, z): önde kavisli, arkada köşeleri yuvarlak; d dışa pay. Ön ortadan +x yana, arkadan
    dolanıp öne döner."""
    hw, zb, rc = 0.0925 + d, -0.522 - d, 0.018 + d
    h = [(0.0, -0.351 + d), (0.030 + 0.2 * d, -0.354 + d), (0.057 + 0.55 * d, -0.366 + 0.85 * d), (0.078 + 0.85 * d, -0.385 + 0.5 * d), (hw, -0.407 + 0.1 * d), (hw, -0.4565)]
    h += [(hw - rc + rc * math.cos(t), zb + rc - rc * math.sin(t)) for t in (0.0, math.pi / 6, math.pi / 3, math.pi / 2)]
    return h + [(-a, b) for a, b in h[:0:-1]]


def sight(g, x):
    """Periskop başlığı: kavisli bileziğe oturan, önü kavisli dikey gövde; üstüne 60° yatık pencere kutusu (altı U biçimli kalın
    dudak, arkasında oluk ve bant); altında ayar tokmağı."""
    y0 = yr(-0.44)
    yb = 2.531
    loop, col = _kolon(), _kolon(0.0185)
    c2 = lambda q: q + [q[0]]
    out = lambda c: (c.x - x, 0, c.z + 0.44)
    # bilezik ve dibindeki kaynak
    strip(g, [(x + a, y0 - 0.004, z) for a, z in c2(col)], [(x + a, yb, z) for a, z in c2(col)], out)
    poly(g, [[(x + a, yb, z) for a, z in col], [(x + a, yb, z) for a, z in loop]], (0, 1, 0), lvl=1)
    weld(g, [(x + a * 1.02, yr(z) + 0.001, z + (0.002 if z > -0.44 else -0.002)) for a, z in c2(col)], 0.0065, lvl=2)
    # gövde duvarı: üstü pencere kutusunun arka düzleminde kesik
    y2 = lambda z: 2.6024 + (-0.3589 - z) * 1.718
    strip(g, [(x + a, yb, z) for a, z in c2(loop)], [(x + a, min(2.770, y2(z)), z) for a, z in c2(loop)], out)
    # üstü: arkaya ve yanlara yuvarlanan sırt
    secs = []
    for (y, hw, zf, zb, rc) in ((2.770, 0.0925, -0.4565, -0.522, 0.018), (2.793, 0.0905, -0.4699, -0.5185, 0.017), (2.808, 0.0835, -0.4786, -0.5085, 0.012), (2.8165, 0.0690, -0.4836, -0.4880, 0.002)):
        h = [(hw, zf)] + [(hw - rc + rc * math.cos(t), zb + rc - rc * math.sin(t)) for t in (0.0, math.pi / 6, math.pi / 3, math.pi / 2)]
        secs.append([(x + a, y, z) for a, z in h + [(-a, b) for a, b in h[::-1]]])
    loft(g, secs, caps=False)
    # pencere kutusu: yerel z dışa (öne-yukarı), y yukarı eğik
    n = Vector((0, 0.5046, 0.8634))
    M = basis((x, 2.7315, -0.3820), tuple(n), (0, 0.8634, -0.5046))
    hh = 0.1233
    band, lip = _win(0.0935, hh, 0.027, 0.066), _win(0.0905, hh - 0.003, 0.025, 0.064)
    inn = _win(0.0735, hh - 0.0195, 0.013, 0.050)
    R3 = lambda o, z: [(a, b, z) for a, b in o]
    od = lambda c: (c.x, c.y, 0)
    with g.at(M):
        strip(g, R3(c2(band), -0.045), R3(c2(band), -0.015), od)
        poly(g, [R3(band, -0.015), R3(lip, -0.015)], (0, 0, 1), col=0x2A2D22, lvl=1)
        strip(g, R3(c2(lip), -0.015), R3(c2(lip), 0.0), od)
        poly(g, [R3(lip, 0.0), R3(inn, 0.0)], (0, 0, 1))
        strip(g, R3(c2(inn), -0.005), R3(c2(inn), 0.0), lambda c: (-c.x, -c.y, 0), col=0x5B4438, cls=RUBBER, lvl=1)
        poly(g, [R3(inn, -0.005)], (0, 0, 1), col=GLASS_L, cls=GLASS)
        poly(g, [R3(band, -0.045)], (0, 0, -1), lvl=1)
        with g.lvl(2):                          # bandın vidaları
            for (a, b, nx_) in ((0.0935, 0.055, 1), (0.0935, -0.010, 1), (-0.0935, 0.055, -1), (-0.0935, -0.010, -1)):
                A.rv(g, (a, b, -0.030), (nx_, 0, 0), 0.010)
    # ayar tokmağı: eğik kutu, önünde öne açık U lama, tırnaklar ve topuz (yerel z öne-yukarı 27°)
    ca, sa = math.cos(math.radians(27)), math.sin(math.radians(27))
    with g.at(basis((x, 2.5755, -0.3035), (0, sa, ca), (0, ca, -sa))):
        boxr(g, -0.064, 0.064, -0.0215, 0.0215, -0.052, -0.001, lvl=1, bev=0.002)
        with g.lvl(1):
            boxr(g, -0.075, 0.075, -0.0215, 0.0215, 0.000, 0.006)
            for sy in (1, -1):
                boxr(Drop(g, tuple(g.wdir((0, 0, -1)))), -0.075, 0.075, min(sy * 0.0165, sy * 0.0215), max(sy * 0.0165, sy * 0.0215), 0.006, 0.042)
            cyl(g, (0, 0.001, 0.026), 0.0115, 0.040, 'z', 0x33352F, STEEL, n=10)
        with g.lvl(2):
            for a in (-0.045, 0.045):
                for b in (0.004, 0.028):
                    with g.at(Tr(a, 0.0215, b) @ Rx(-0.30)):
                        boxr(Drop(g, tuple(g.wdir((0, -1, 0)))), -0.011, 0.011, -0.002, 0.022, -0.002, 0.002)
    dbox(g, x - 0.058, x + 0.058, yb, 2.561, -0.382, -0.340, lvl=1)


def _win(hw, hh, rt, rb):
    """Pencere biçimi: üst köşeleri az, alt köşeleri çok yuvarlak."""
    pts = []
    for (cx, cy, r, a) in ((hw - rb, -hh + rb, rb, -90), (hw - rt, hh - rt, rt, 0), (-hw + rt, hh - rt, rt, 90), (-hw + rb, -hh + rb, rb, 180)):
        for k in range(5):
            t = math.radians(a + 90 * k / 4)
            pts.append((cx + r * math.cos(t), cy + r * math.sin(t)))
    return pts


def aerial(g, s):
    """Anten kabı: yan arka yüze kaynaklı, burnu yuvarlak, altı içeri kesik sac kap; üstünde boğumlu lastik yalıtkan ve ince çubuk."""
    pl = _plane(E_, D_, F_)
    yt = lambda z: 2.466 + (z + 0.617) * 0.10
    P1, P2 = _on(pl, yt(-0.617), -0.617), _on(pl, yt(-0.745), -0.745)
    c, r = (0.790, -0.715), 0.045
    nose = [(c[0] + r * math.cos(t), c[1] + r * math.sin(t)) for t in [math.radians(v) for v in (51.8, 15, -22, -60, -97.6)]]
    T = [(P1[0], P1[2])] + nose + [(P2[0], P2[2])]
    e = Vector((T[-1][0] - T[0][0], T[-1][1] - T[0][1])).normalized()
    nn = Vector((-e.y, e.x))
    nn = nn if nn.x > 0 else -nn
    dist = [max(0.0, (Vector(p) - Vector(T[0])).dot(nn)) for p in T]
    dm = max(dist)
    yb = [2.256 + 0.066 * d / dm for d in dist]
    top = [(a, yt(z), z) for a, z in T]
    bot = []
    for (a, z), d, y in zip(T, dist, yb):
        w = _on(pl, y, z)[0] - _on(pl, yt(z), z)[0]              # duvarın bu yükseklikteki yanı
        bot.append((a + w * max(0.0, 1 - 1.4 * d / dm), y, z))
    strip(g, bot, top, lambda q: (q.x - 0.70, 0, q.z + 0.69))
    poly(g, [top], (0, 1, 0))
    poly(g, [bot], (0.4, -1, 0), lvl=1)
    with g.lvl(2):
        weld(g, [bot[-1], top[-1]], 0.0055, lvl=2)
        weld(g, [bot[0], top[0]], 0.0055, lvl=2)
    y1 = yt(c[1])
    prof = [(0.040, 0.0), (0.040, 0.009), (0.030, 0.013)]
    y = 0.013
    for q in (0.0275, 0.0230, 0.0185, 0.0135):
        prof += [(q * 0.62, y), (q, y + 0.006), (q, y + 0.015), (q * 0.62, y + 0.0215)]
        y += 0.0215
    prof += [(0.0, y)]
    lathe(g, (c[0], y1, c[1]), 'y', prof, 0x47453E, RUBBER, n=14, lvl=1)
    pts = [(c[0] + 0.050 * t * t, y1 + 0.09 + 1.46 * t, c[1] - 0.110 * t * t) for t in (0.0, 0.2, 0.4, 0.6, 0.8, 1.0)]
    tube(g, pts, 0.0052, BLACK_C, BLACK, n=5, lvl=1, r1=0.0026)


# ================================================================ toplar
def guns(g):
    R = 0.310
    t2 = _plane(A_, C_, D_)
    for s in A.sides(g):
        xa, xb = SX0 + 0.004, SX1 - 0.006
        # yarığı kapatan kavisli sac: üstte boyalı, altta (topun altındaki karanlık boşlukta) koyu
        th = lambda a: (R * math.sin(a), R * math.cos(a))
        a0, a1 = math.radians(20.0), math.radians(152)
        seg = [a0 + (a1 - a0) * k / 16 for k in range(17)]
        strip(g, [(xa, *th(a)) for a in seg], [(xb, *th(a)) for a in seg], lambda c: (0, c.y, c.z))
        a0, a1 = math.radians(-15.0), math.radians(-128)
        seg = [a0 + (a1 - a0) * k / 10 for k in range(11)]
        strip(g, [(xa, *th(a)) for a in seg], [(xb, *th(a)) for a in seg], lambda c: (0, c.y, c.z), col=IN_C, cls=BLACK, lvl=1)
        with g.lvl(2):                          # sacdaki iki çift delik
            for x in (0.391, 0.438, 0.504, 0.555):
                a = math.radians(33)
                cyl(g, (x, (R + 0.0008) * math.sin(a), (R + 0.0008) * math.cos(a)), 0.0085, 0.002, (0, math.sin(a), math.cos(a)), IN_C, BLACK, n=10)
        # top kutusu, ön levhası, üstünde menteşe mili, namlu kökünün bileziği
        bx0, bx1, y0, y1, zf = 0.356, 0.592, -0.087, 0.103, 0.470
        dbox(g, bx0, bx1, y0, y1, 0.215, zf, down=((0, 0, -1), (0, 0, 1)))
        rim = lambda e, f: [(bx0 - e, y0 - f), (bx1 + e, y0 - f), (bx1 + e, y1 + f), (bx0 - e, y1 + f)]
        lid(g, lambda q, h: (q[0], q[1], zf + h), rim(0.004, 0.006), rim(0.0, 0.0), 0.013, (0, 0, 1))
        cyl(g, (0.474, y1 + 0.012, zf - 0.010), 0.0115, 0.205, 'x', n=10)
        for dx in (-0.099, 0.0, 0.099):
            cyl(g, (0.474 + dx, y1 + 0.012, zf - 0.010), 0.0135, 0.012 if dx else 0.004, 'x', n=10, lvl=2)
        lathe_sec(g, (GX, 0, zf + 0.013), 'z', [(0.080, 0.0), (0.080, 0.007), (0.075, 0.012), (0.0665, 0.012), (0.0665, 0.0)], 24)
        with g.lvl(2):
            for (x, y) in ((bx0 + 0.022, y0 + 0.022), (bx1 - 0.022, y0 + 0.022), (bx0 + 0.022, y1 - 0.022), (bx1 - 0.022, y1 - 0.022)):
                A.rv(g, (x, y, zf + 0.013), (0, 0, 1), 0.020)
        port(g, t2)


def port(g, pl):
    """Muylu diski: boş kovan ve bakla deliği, yaylı kapağıyla; topla birlikte döner (0°'de taret yanağıyla aynı düzlemde)."""
    r = 0.178
    P = Vector(PITCH)
    c = Vector(_on(pl, TY, TZ)) - P + Vector((0.004, 0, 0))
    n = Vector((0.930, 0.330, 0.160)).normalized()
    M = basis(tuple(c), tuple(n), (0, 1, 0))
    N = 28
    X = lambda y, z, d=0.0: ((c.x * n.x - n.y * (y - c.y) - n.z * (z - c.z)) / n.x + d, y, z)
    rim = [X(r * math.sin(2 * math.pi * k / N), r * math.cos(2 * math.pi * k / N)) for k in range(N)]
    rr = rim + [rim[0]]
    strip(g, rr, [(0.660, y, z) for (_, y, z) in rr], lambda q: (0, q.y, q.z), lvl=1)
    # çerçeve halkası, 14 mm içeride taban
    k = 0.925
    inn = [X(p[1] * k, p[2] * k) for p in rim]
    i2 = inn + [inn[0]]
    poly(g, [rim, inn], n)
    dp = 0.014
    strip(g, i2, [(q[0] - dp, q[1], q[2]) for q in i2], lambda q: (0, -q.y, -q.z), lvl=1)
    poly(g, [[(q[0] - dp, q[1], q[2]) for q in inn]], n)
    # kapak: üstü ve altı kiriş kesik daire, yaylı menteşe
    ri = r * k - 0.004
    yt, yb = 0.092, -0.134
    at, ab = math.asin(yt / ri), math.asin(yb / ri)
    pts = [(ri * math.cos(a), ri * math.sin(a)) for a in [ab + (at - ab) * j / 7 for j in range(8)]]
    pts += [(-px, py) for (px, py) in pts[::-1]]
    face = [X(y, z, -0.003) for (z, y) in pts]
    poly(g, [face], n)
    f2 = face + [face[0]]
    strip(g, f2, [(q[0] - 0.011, q[1], q[2]) for q in f2], lambda q: (0, q.y + 0.02, q.z), lvl=1)
    h0, h1 = Vector(X(0.128, -0.062, 0.012)), Vector(X(0.128, 0.062, 0.012))
    cylp(g, h0, h1, 0.029, n=14)
    with g.lvl(1):
        for (a, b) in ((h0, h1), (h1, h0)):
            u = (Vector(b) - Vector(a)).normalized()
            cylp(g, Vector(a) - u * 0.012, Vector(a) - u * 0.001, 0.017, n=10)
        q0, q1 = Vector(X(0.075, -0.030, 0.004)), Vector(X(0.110, -0.030, 0.012))
        for dz in (0.0, 0.060):
            cylp(g, q0 + Vector((0, 0, dz)), q1 + Vector((0, 0, dz)), 0.010, n=6)


def barrels(g):
    """HSS 831L namluları: ince kaburgalı kovan, önü basamaklı düz bilezik, koyu silindir, uçları yuvarlak sekiz yivli incelen
    gövde, düz uç; fıçı biçimli, üç delikli alev gizleyen (kökleri kutunun içinde)."""
    tz = TIPS[0][2]
    for s in (1, -1):
        x = s * GX
        z0 = 0.483
        L0, L1 = z0 + 0.020, 0.833
        lathe(g, (x, 0, 0), 'z', [(0.0, z0 - 0.06), (0.0605, z0 - 0.06), (0.0605, L1), (0.0580, L1 + 0.002), (0.0580, 0.871), (0.0560, 0.879), (0.0472, 0.880), (0.0465, 0.930),
                                  (0.0428, 0.980), (0.0412, 1.000)], 0x34342F, STEEL, n=24)
        n = 25
        prof = []
        p = (L1 - L0) / n
        for k in range(n):
            a = L0 + p * k
            prof += [(0.0612, a), (0.0655, a + p * 0.30), (0.0655, a + p * 0.62)]
        prof += [(0.0612, L1)]
        lathe(g, (x, 0, 0), 'z', prof, 0x3A3A34, STEEL, n=20, lvl=1)
        # yivli gövde: sekiz oluk
        N = 32
        ri = lambda a, r, d: r - d * (0.5 - 0.5 * math.cos(8 * a)) ** 1.5
        secs = []
        for (z, r, d) in ((1.000, 0.0412, 0.0), (1.006, 0.0411, 0.0042), (1.022, 0.0410, 0.0086), (1.430, 0.0380, 0.0078), (1.785, 0.0347, 0.0070), (2.140, 0.0318, 0.0062),
                          (2.485, 0.0282, 0.0052), (2.504, 0.0275, 0.0030), (2.513, 0.0268, 0.0)):
            secs.append([(x + ri(2 * math.pi * k / N, r, d) * math.cos(2 * math.pi * k / N), ri(2 * math.pi * k / N, r, d) * math.sin(2 * math.pi * k / N), z) for k in range(N)])
        loft(g, secs, 0x33342F, STEEL, caps=False)
        tail = [(0.0268, 2.513), (0.0262, 2.526), (0.0262, tz - 0.2380), (0.0285, tz - 0.2370), (0.0295, tz - 0.2280), (0.0272, tz - 0.2265), (0.0272, tz - 0.2225), (0.0300, tz - 0.2205),
                (0.0325, tz - 0.190), (0.0338, tz - 0.150), (0.0338, tz - 0.066), (0.0329, tz - 0.062), (0.0292, tz - 0.015), (0.0264, tz - 0.003), (0.0225, tz)]
        lathe(g, (x, 0, 0), 'z', tail, 0x2B2B29, STEEL, n=20)
        lathe_sec(g, (x, 0, 0), 'z', [(0.0225, tz), (0.0205, tz - 0.006), (0.0172, tz - 0.030), (0.0155, tz - 0.090), (0.0, tz - 0.092)], 16, col=0x141413, cls=BLACK, lvl=1)
        with g.lvl(1):                          # alev gizleyenin üç deliği (yüzeyi izleyen daireler)
            rh, R = 0.0118, 0.0345
            for a in (math.pi / 2, math.pi * 7 / 6, math.pi * 11 / 6):
                rows = [(-rh * math.cos(math.pi * j / 6), math.asin(max(0.0008, rh * math.sin(math.pi * j / 6)) / R)) for j in range(7)]
                for k0, k1 in ((-1, 0), (0, 1)):
                    q = lambda k: [(x + R * math.cos(a + k * w), R * math.sin(a + k * w), tz - 0.083 + dz) for dz, w in rows]
                    strip(g, q(k0), q(k1), (math.cos(a), math.sin(a), 0), col=WIN_C, cls=BLACK)


# ================================================================ kurulum
def _edges():
    """Boyanın aşındığı kenarlar: (parça, noktalar, güç, tür). Tür 'c' kesik kesik boya atığı, 'p' ovulup parlamış sırt, 'l' çamurluk,
    etek ve flanş dudağı (düzensiz enli, kısmen çıplak, hafif paslı)."""
    XE = XN + 0.015
    out = []
    cp = Vector(_on(_plane(A_, C_, D_), TY, TZ)) + Vector((0.004, 0, 0))
    n = Vector((0.930, 0.330, 0.160)).normalized()
    disk = [(cp.x - (n.y * (0.178 * math.sin(t)) + n.z * (0.178 * math.cos(t))) / n.x, TY + 0.178 * math.sin(t), TZ + 0.178 * math.cos(t)) for t in [2 * math.pi * k / 24 for k in range(25)]]
    for s in (1, -1):
        m = lambda *pts: [(s * p[0], p[1], p[2]) for p in pts]
        slot = lambda y: (SX1, y, zfp(SX1, y))
        kn = lambda x_, y_: (x_, y_, zfp(x_, y_))
        out += [('yaw', m(AP, B_), 1.0, 'p'), ('yaw', m(B_, V1, kn(XK, 1.708), kn(0.307, 1.709)), 0.8, 'c'), ('yaw', m(A_, AP), 0.9, 'c'),
                ('yaw', m(AP, slot(YQ), slot(SYB + 0.03), kn(SX1 - 0.03, SYB), kn(XK, SYB), kn(HXS, SYB)), 0.8, 'c'),
                ('yaw', m(A_, E_), 0.75, 'c'), ('yaw', m(E_, D_), 0.55, 'c'), ('yaw', m(E_, F_, G_, J_), 0.70, 'c'), ('yaw', m(A_, C_), 0.35, 'c'),
                ('yaw', m(B_, C_, D_, H_, J_), 0.70, 'c'), ('yaw', m((HXS, yr(0.68), 0.68), (HXS, yr(0.68) - 0.56 * 0.675, 1.355)), 0.8, 'c'),
                ('yaw', m((0.270, yr(0.468) + 0.01, 0.468), (0.270, yr(0.68) + 0.01, 0.68), (0.270, yr(0.68) - 0.56 * 0.17 + 0.01, 0.850), (0.0, yr(0.68) - 0.56 * 0.17 + 0.01, 0.850)), 0.6, 'c'),
                ('yaw', m((0.0, 2.550, -0.150), (0.172, 2.550, -0.150), (0.168, 2.553, -0.228), (0.0, 2.553, -0.228)), 0.8, 'c'),
                ('yaw', m((0.172, 2.550, -0.150), (0.249, yr(0.175), 0.175)), 0.5, 'c'),
                ('yaw', m((0.0, yr(0.68) - 0.56 * 0.532 + 0.005, 1.212), (0.305, yr(0.68) - 0.56 * 0.532 + 0.005, 1.212)), 0.7, 'c'),
                ('pitch', m(*disk), 0.55, 'c'),
                ('pitch', m((0.352, TY - 0.093, TZ + 0.483), (0.596, TY - 0.093, TZ + 0.483), (0.596, TY + 0.109, TZ + 0.483), (0.352, TY + 0.109, TZ + 0.483), (0.352, TY - 0.093, TZ + 0.483)), 0.6, 'c')]
        out += [('base', m((FX, yf(-1.435), -1.435), (FX, yf(3.785), 3.785)), 0.75, 'l'), ('base', m((1.324, 1.095, -1.14), (1.324, 1.095, 3.68)), 0.5, 'c'),
                ('base', m((1.318, 0.995, -1.247), (1.318, 0.889, -1.342), (1.318, 0.770, -1.405), (1.318, 0.768, 2.978), (1.318, 0.715, 3.20), (1.318, 0.590, 3.52), (1.318, 0.830, 3.855), (1.318, 1.0, 3.716)), 1.0, 'l'),
                ('base', m((0.894, 0.830, 3.855), (1.318, 0.830, 3.855)), 1.0, 'l'),
                ('base', m((0.860, 0.893, -1.447), (0.939, 0.795, -1.447), (1.160, 0.790, -1.447)), 1.0, 'l'),
                ('base', m((1.160, 0.790, -1.452), (1.291, 0.795, -1.452), (1.326, 0.875, -1.452), (1.326, 0.995, -1.452)), 0.6, 'c'),
                ('base', m((1.160, 0.985, -1.470), (1.348, 0.985, -1.470)), 0.9, 'c')]
    ring_ = [(1.165 * math.cos(t), 1.536, 1.165 * math.sin(t)) for t in [2 * math.pi * k / 48 for k in range(49)]]
    pan = [(0.545, 1.560, 1.800), (0.790, 1.560, 1.800), (0.790, 1.560, 1.885), (0.754, 1.560, 1.925), (0.754, 1.560, 2.430), (0.784, 1.560, 2.475), (0.784, 1.560, 2.560), (0.545, 1.560, 2.560), (0.545, 1.560, 1.800)]
    hat = [(-0.206, 1.568, 2.617), (-0.206, 1.568, 2.190), (-0.253, 1.568, 2.085), (-0.724, 1.568, 2.085), (-0.779, 1.568, 2.186), (-0.779, 1.568, 2.617), (-0.206, 1.568, 2.617)]
    vis = [(-0.640, 1.607, 2.630), (-0.334, 1.607, 2.630), (-0.334, 1.607, 2.792), (-0.640, 1.607, 2.792), (-0.640, 1.607, 2.630)]
    p1 = [(-1.216, yd(2.096) + 0.009, 2.096), (-0.844, yd(2.096) + 0.009, 2.096), (-0.844, yd(ZB) + 0.009, ZB), (-0.844, yd(2.852) + 0.009, 2.852), (-1.216, yd(2.852) + 0.009, 2.852),
          (-1.216, yd(ZB) + 0.009, ZB), (-1.216, yd(2.096) + 0.009, 2.096)]
    p2 = [(-1.168, 1.530, 1.378), (-0.736, 1.530, 1.378), (-0.736, 1.530, 2.012), (-1.168, 1.530, 2.012), (-1.168, 1.530, 1.378)]
    kp = [(-1.16, 1.546, -1.21), (-0.83, 1.546, -1.21), (-0.83, 1.546, -0.83), (-1.16, 1.546, -0.83), (-1.16, 1.546, -1.21)]
    out += [('base', [(-BX, 1.526, -1.23), (-BX, 1.52, ZB), (-BX, yd(3.48), 3.48)], 0.8, 'p'),
            ('base', [(-BX, yd(3.48), 3.48), (-1.13, yd(3.63), 3.63), (XE, yd(3.63), 3.63), (XE, 1.52, ZB), (XE, 1.52, 1.23), (BX, 1.52, 1.23), (BX, 1.526, -1.23), (-BX, 1.526, -1.23)], 0.9, 'c'),
            ('base', [(-FX, yf(3.785), 3.785), (FX, yf(3.785), 3.785)], 0.65, 'l'), ('base', [(-FX, yf(-1.435), -1.435), (FX, yf(-1.435), -1.435)], 0.9, 'l'),
            ('base', [(-1.33, 1.044, 3.84), (1.33, 1.044, 3.84)], 0.9, 'c'), ('base', [(0.430, 1.087, -1.450), (1.160, 1.087, -1.450)], 0.7, 'l'),
            ('base', [(-1.139, 1.087, -1.450), (-0.586, 1.087, -1.450)], 0.7, 'l'), ('base', ring_, 0.6, 'c'), ('base', pan, 0.7, 'c'), ('base', hat, 0.8, 'c'),
            ('base', vis, 0.8, 'c'), ('base', p1, 0.55, 'c'), ('base', p2, 0.7, 'c'), ('base', kp, 1.0, 'c'),
            ('yaw', [F_, mx(F_)], 0.7, 'c'), ('yaw', [G_, mx(G_)], 0.6, 'c'), ('yaw', [K_, mx(K_)], 0.6, 'c')]
    return out


def unhide_ao(P, m, ring=1, iters=90):
    """Başka parçanın altında kalan (pişirmede kapkara çıkan) dokuların ortam gölgesini aynı adadaki açık komşudan doldurur: orta ve uzak
    görünüşte ince kapak, sac ve kaburgalar çökünce ya da silinince altları kara leke kalıyordu. Görünen yüze bitişik `ring` doku olduğu
    gibi kalır (temas çizgisi); yakın görünüş değişmez. m: bakılacak dokular. Döner: doldurulan dokuların maskesi."""
    import numpy as np
    N8 = ((-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1))
    AO, AOS, cov = P.AO, P.AOS, np.asarray(P.cover, bool)

    def grow(q):
        o = q.copy()
        for s_ in N8:
            o |= np.roll(q, s_, (0, 1))
        return o

    hid = cov & m & (AO < 0.12) & (AOS < 0.17)
    vis = cov & ~hid
    for _ in range(ring):
        vis = grow(vis)
    core = hid & ~vis
    if not core.any():
        return core
    dim = grow(grow(hid))
    ok = cov & ~dim & (AO > 0.25)
    A_, B_ = AO.copy(), AOS.copy()
    todo = cov & ~ok
    for _ in range(iters):
        w = ok.astype(np.float32)
        a1, b1 = A_ * w, B_ * w
        s1, s2, n = np.zeros_like(A_), np.zeros_like(A_), np.zeros_like(A_)
        for s_ in N8:
            s1 += np.roll(a1, s_, (0, 1))
            s2 += np.roll(b1, s_, (0, 1))
            n += np.roll(w, s_, (0, 1))
        f = todo & (n > 0)
        if not f.any():
            break
        A_[f], B_[f] = s1[f] / n[f], s2[f] / n[f]
        ok |= f
        todo &= ~f
        if not (todo & core).any():
            break
    q = core & ok
    AO[q], AOS[q] = np.maximum(A_[q], 0.55), np.maximum(B_[q], 0.70)
    q = core & ~ok
    AO[q], AOS[q] = 0.72, 0.85
    return core


def drop_rims(hmax=0.026):
    """Uzak görünüş için: ince sacların (iki yönde de 5 cm'den geniş, en çok 26 mm kalın) düzeyi 0 olan kenarlarını düzey 1 yapar; uzak
    görünüşte kenar silinir, sacın yüzü açık kenarlı kalıp yerinde durur. Kenar kalınca seyreltme önce onu sıfıra indiriyor, yüz oturduğu
    güverteyle aynı düzleme çöküyordu (oyunda titreme, önizlemede kara leke). Boyadan sonra Blender ağında çalışır: yakın ve orta görünüş,
    UV ve dokular aynı kalır. Döner: düzeyi değişen yüz sayısı."""
    import bpy
    import bmesh
    total = 0
    for nm in ('base', 'yaw', 'pitch', 'recoil'):
        o = bpy.data.objects.get(nm)
        if o is None or o.type != 'MESH':
            continue
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bm.normal_update()
        bm.faces.index_update()
        up = list(range(len(bm.faces)))         # aynı düzlemde bitişik yüz öbekleri

        def root(i):
            while up[i] != i:
                up[i] = up[up[i]]
                i = up[i]
            return i

        for e in bm.edges:
            q = e.link_faces
            for a, b in zip(q, q[1:]):
                if a.normal.dot(b.normal) > 0.9998:
                    up[root(a.index)] = root(b.index)
        grp = {}
        for f in bm.faces:
            grp.setdefault(root(f.index), set()).update(f.verts)
        lay = bm.faces.layers.int.get('lvl')
        rim = []
        for f in bm.faces:
            if len(f.verts) != 4 or lay is None or f[lay] != 0:
                continue
            es = [l.edge for l in f.loops]
            mid = [(e.verts[0].co + e.verts[1].co) / 2 for e in es]
            hit = False
            for k in (0, 1):
                h = (mid[k] - mid[k + 2]).length
                if h > hmax:
                    continue
                for e in (es[k], es[k + 2]):
                    d = e.verts[1].co - e.verts[0].co
                    if hit or d.length < 1e-6:
                        continue
                    for j in e.link_faces:
                        if j is f or abs(f.normal.dot(j.normal)) > 0.35:
                            continue
                        w, d_ = j.normal.cross(d).normalized(), d.normalized()
                        gv = [v.co for v in grp[root(j.index)]]
                        if min(max(t) - min(t) for t in ([c.dot(w) for c in gv], [c.dot(d_) for c in gv])) > max(0.05, 3 * h):
                            hit = True          # iki yönde de geniş: çıta, kuşak ve kaburga bütün kalır
                            break
            if hit:
                rim.append(f)
        if rim:
            for f in rim:
                f[lay] = 1
            bm.to_mesh(o.data)
            o.data.update()
        bm.free()
        total += len(rim)
    return total


def paint(P):
    """Altta belgelenen Deep Bronze Green (kuytuda ve gölgede görünür), üstünde solmuş ve ısınmış boz zeytin; levhalarda kir lekesi, düz
    inen ince akıntı, yatay sürtünme atıkları; kenarlarda düzensiz boya atığı, çamurluk ve eteklerde çıplak, paslı dudak; cıvata,
    menteşe ve kapakların altında pas akıntısı; halkanın çevresinde, donanım dibinde kir. Toz ve çamur etekte, alt gövdede ve
    yürüyüş takımında. Kaynak: kullanıcının beş görseli."""
    import numpy as np
    K_ = P.K
    f, L, mix = P.fbm, P.lin_hex, P.mix
    x, y, z, nx, ny, nz = P.x, P.y, P.z, P.nx, P.ny, P.nz
    cov = P.cover
    C = P.C.copy()
    C0 = P.C.copy()                            # işaret renkleri boyamadan önceki köşe renginden tanınır
    near = lambda h: np.all(np.abs(C0 - L(h)) < 0.0004, axis=-1)
    PT = {k: cov & (P.pid == P.PID[k]) for k in ('base', 'yaw', 'pitch', 'recoil')}
    base, yaw, pit_ = PT['base'], PT['yaw'], PT['pitch']
    pnt = P.cls == K_.PAINT
    body = cov & pnt & (near(BOYA) | near(GUARD_C))
    msh = cov & near(MESH_C)
    trk = cov & (near(A.TRACK_C) | near(A.PAD_C))
    H, G = P.H.copy(), P.GL.copy()
    sat = lambda v: np.clip(v, 0, 1)

    def put(ii, col, a):
        """C[ii] ← col, a payında (dizin dizisi üstünde; col tek renk ya da nokta başına)."""
        a = np.broadcast_to(np.asarray(sat(a), np.float32), (len(ii[0]),))[:, None]
        C[ii] = C[ii] * (1 - a) + col * a

    def at(m):
        ii = np.nonzero(m)
        return ii, x[ii], y[ii], z[ii]

    def shade(h, ii, lo=0.8, d=0.4):
        return L(h)[None] * (lo + d * P.hi[ii])[:, None]

    # ---- orta ve uzak görünüş: kapakların, sacların ve kaburgaların altı (yakında görünmez) çevresi gibi boyanır
    solid = ~np.isin(P.cls, [K_.BLACK, K_.GLASS, K_.DIAL])
    unhide_ao(P, solid & ((base & (y > 1.02)) | yaw | pit_))
    under_rib = unhide_ao(P, PT['recoil'], ring=0)

    # ---- boya: 224 altta; görünen ton solmuş, ısınmış boz zeytin. Kuytuda özgün koyuluğu, levhada kir ve ovulma lekeleri
    ii, a, b, c = at(body)
    up = sat((ny[ii] - 0.25) / 0.6)
    m1 = f(a * 0.9 + 3.1, b * 0.9 + 1.2, c * 0.9 + 7.4, 3)
    m2 = f(a * 4.3 + 5.2, b * 4.3 + 0.7, c * 4.3 + 2.9, 3)
    ao = sat((0.92 - P.AO[ii]) / 0.5)
    fa = 0.64 + 0.55 * (m1 - 0.5) + 0.50 * (m2 - 0.5) + 0.10 * up - 0.42 * ao
    put(ii, L(FADE_C)[None] * (0.95 + 0.10 * P.n2[ii])[:, None], np.clip(fa, 0.14, 0.90))
    m3 = f(a * 2.1 + 1.9, b * 2.1 + 6.6, c * 2.1 + 0.8, 4)
    put(ii, shade(0x3A3126, ii), 0.36 * sat((m3 - 0.50) / 0.15) * (0.5 + m2))
    m4 = f(a * 3.3 + 7.3, b * 3.3 + 2.8, c * 3.3 + 4.9, 4)
    put(ii, shade(0x6C614A, ii, 0.9, 0.2), 0.22 * sat((m4 - 0.55) / 0.12))
    G[ii] += 0.075 + 0.06 * (m2 - 0.5) - 0.03 * sat((m3 - 0.50) / 0.15)

    # ---- dik levhalar: 1–3 cm'lik düz akıntı (en çok %8), üst kenardan inen damla izleri, yatay sürtünme atıkları
    side = body & (np.abs(ny) < 0.93) & (y > 0.40) & (base | yaw | pit_)
    ii, a, b, c = at(side)
    n_ = np.stack([nx[ii], ny[ii], nz[ii]], -1)
    h_ = np.hypot(n_[:, 0], n_[:, 2]) + 1e-6
    u = (a * n_[:, 2] - c * n_[:, 0]) / h_
    q = np.round(n_[:, 0] * 4) * 13.7 + np.round(n_[:, 2] * 4) * 7.3 + np.round(n_[:, 1] * 4) * 3.1
    w = sat((0.93 - np.abs(n_[:, 1])) / 0.12)
    s1 = f(u * 24 + q, b * 0.55 + q * 0.3, q * 1.7, 2)
    s2 = f(u * 47 + 3.3 + q, b * 0.8 + 5.1, q * 0.9, 2)
    c1 = f(u * 3.1 + 1.7 + q, b * 1.6 + 2.2, q, 2)
    st = np.maximum(sat((s1 - 0.58) / 0.08), 0.7 * sat((s2 - 0.60) / 0.08)) * sat((c1 - 0.38) / 0.2) * w
    lt = sat((0.40 - s1) / 0.06) * sat((c1 - 0.48) / 0.2) * w
    C[ii] = C[ii] * (1 - 0.085 * st + 0.045 * lt)[:, None]
    ytop = np.where(c > E_[2], 2.4825 + (c - E_[2]) * 0.00975, 2.4825 + (c - E_[2]) / (F_[2] - E_[2]) * (F_[1] - E_[1]))
    Ld = 0.04 + 0.26 * sat((f(u * 7 + q, q * 0.3, q + 1.0, 2) - 0.35) / 0.4) ** 1.5
    dr = sat((s2 - 0.48) / 0.10) * sat(1 - (ytop - b) / Ld) ** 0.6 * (np.abs(n_[:, 0]) > 0.45) * yaw[ii] * (c < 0.70)
    C[ii] = C[ii] * (1 - 0.14 * dr)[:, None]
    # sürtünme atıkları: kümeler halinde, boyu enine göre uzun koyu lekeler ve benekler; oran nicelikle tutulur
    cl = f(u * 2.0 + q, b * 2.6 + q * 0.7 + 4.0, q * 1.3, 3)
    d1 = f(u * 11 + q * 2, b * 74 + q, q * 0.7, 2) + 1.0 * cl
    d2 = f(a * 46 + 2, b * 46 + 5, c * 46 + 8, 2) + 0.8 * cl
    old = f(a * 6 + 4, b * 6 + 1, c * 6 + 9, 2)
    for d_, pay in ((d1, 0.040), (d2, 0.026)):
        t0, t1 = np.quantile(d_, 1 - pay), np.quantile(d_, 1 - pay * 1.7)
        put(ii, C[ii] * 1.14 + 0.002, 0.8 * ((d_ > t1) & (d_ <= t0)))
        m_ = d_ > t0
        put(ii, np.where((old > 0.55)[:, None], shade(0x4E3B2B, ii), shade(0x33302B, ii)), 0.74 * m_)
        G[ii] += 0.05 * m_
    # taret yanlarında uzun kesik çizikler (z, y): görselin sağ yanından; sol yan kaydırılmış
    cz = [(-0.576, 2.390, -0.300, 2.393), (-0.052, 2.006, 0.058, 1.945), (0.093, 2.060, 0.307, 2.120), (-0.024, 1.823, 0.190, 1.842), (0.190, 1.842, 0.320, 1.918),
          (-0.680, 2.060, -0.590, 2.121), (-0.520, 1.797, -0.380, 1.790), (0.445, 2.162, 0.596, 2.100), (-0.95, 2.13, -0.85, 2.15), (0.62, 1.86, 0.86, 1.79), (-1.20, 2.20, -1.05, 2.16)]
    sd = cov & (yaw | pit_) & pnt & (np.abs(nx) > 0.5) & (np.abs(x) > 0.42)
    ii, a, b, c = at(sd)
    for k_, (z0, y0, z1, y1) in enumerate(cz):
        for s in (1, -1):
            oz, oy = (0.0, 0.0) if s < 0 else (0.17 - 0.05 * (k_ % 5), 0.05 * ((k_ * 3) % 5) - 0.11)
            p0, d0 = np.array([z0 + oz, y0 + oy]), np.array([z1 - z0, y1 - y0])
            ln = float(np.hypot(*d0))
            t = ((c - p0[0]) * d0[0] + (b - p0[1]) * d0[1]) / ln ** 2
            dist = np.abs((c - p0[0]) * d0[1] - (b - p0[1]) * d0[0]) / ln
            on = (a * s > 0) & (t > 0) & (t < 1) & (dist < 0.0062)
            if on.any():
                j = np.nonzero(on)[0]
                v = f(t[j] * ln * 42 + k_ * 3.1, np.full(len(j), k_ * 1.7), np.full(len(j), s * 2.0 + 5), 2) > 0.44
                I_ = (ii[0][j], ii[1][j])
                put(I_, shade(0x2F2B26, I_), 0.72 * v)

    # ---- güverte ve tavan: seyrek yuvarlak boya atıkları; sacın kırığında ayakla ovulmuş açık iz
    flat = body & (ny > 0.55) & (y > 1.2)
    ii, a, b, c = at(flat)
    cl = f(a * 1.7 + 6.1, b, c * 1.7 + 2.3, 3)
    d1 = f(a * 26 + 1.5, b * 5, c * 26 + 3.5, 2) + 0.7 * cl
    t0, t1 = np.quantile(d1, 0.982), np.quantile(d1, 0.965)
    put(ii, C[ii] * 1.12 + 0.002, 0.8 * ((d1 > t1) & (d1 <= t0)))
    put(ii, shade(0x39342D, ii), 0.70 * (d1 > t0))
    n = f(a * 9 + 2, b, c * 4 + 1, 3)
    wd = (0.006 + 0.040 * sat((n - 0.42) / 0.25)) * np.exp(-((a - 0.24) / 0.26) ** 2)
    ov = sat(1.3 - np.abs(c - ZB) / np.maximum(wd, 1e-4)) * (a > -0.15) * (a < 0.545)
    ov = np.maximum(ov, 0.8 * sat(1.3 - np.abs(a - 0.192) / 0.010) * sat((n - 0.45) / 0.15) * (c > 2.12) * (c < 2.62)) * (b < 1.53)
    put(ii, shade(0x8E8776, ii), 0.62 * ov * (0.4 + 0.9 * P.hi[ii]))

    # ---- tel örgü: 30 mm'lik baklava gözler; teller boyalı ve yer yer paslı, araları içerinin karanlığı
    if msh.any():
        ii, a, b, c = at(msh)
        pm = 0.030
        a_, b_ = (P.SA[ii] + P.SB[ii]) / pm, (P.SA[ii] - P.SB[ii]) / pm
        da, db = np.abs(a_ - np.round(a_)), np.abs(b_ - np.round(b_))
        wire = sat((0.25 - np.minimum(da, db)) / 0.14)
        wn = f(a * 9, b * 9 + 4, c * 9, 3)
        wc = (L(BOYA) * 0.40 + L(FADE_C) * 0.60)[None] * (0.7 + 0.4 * P.hi[ii])[:, None]
        r_ = (0.45 * sat((wn - 0.50) / 0.2))[:, None]
        wc = wc * (1 - r_) + shade(0x503A28, ii) * r_
        dk = L(0x11100D)[None] * (0.8 + 0.4 * P.hi[ii])[:, None]
        C[ii] = dk * (1 - wire)[:, None] + wc * wire[:, None]
        H[ii] += 0.0011 * wire - 0.0020 * (1 - wire)
        G[ii] -= 0.16 * (1 - wire)

    # ---- kuytuda kir: donanımın, menteşenin, kabarıklığın dibi (küçük ve büyük ortam gölgesi)
    ii, a, b, c = at(body & ((y > 1.05) | (z > 3.5) | (z < -1.24)))
    g_ = sat(1.15 * sat((0.92 - P.AOS[ii]) / 0.45) + 0.75 * sat((0.90 - P.AO[ii]) / 0.45))
    n = f(a * 8 + 1.2, b * 8 + 3.4, c * 8 + 5.6, 3)
    put(ii, shade(0x2A2219, ii), 0.60 * g_ * (0.40 + 1.2 * sat((n - 0.30) / 0.4)))

    def leke(m, d_, w_, k_, col, seed=0.0):
        """Uzaklık alanı d_ (dizi) çevresinde w_ yarıçaplı, düzensiz kenarlı leke."""
        jj = np.nonzero(m & (d_ < w_ * 1.5))
        if len(jj[0]):
            n_ = f(x[jj] * 13 + seed, y[jj] * 13 + 2 * seed, z[jj] * 13 + 1.7, 3)
            put(jj, shade(col, jj), k_ * sat(1.35 - d_[jj] / w_ * (0.65 + 0.9 * n_)) * (0.45 + 0.8 * n_))

    # boş kovan deliğinin kaynaklı çerçevesi: paslı kahverengi dikiş, çevresinde kir
    r1 = np.hypot(y - TY, z - TZ)
    sdp = yaw & pnt & (np.abs(x) > 0.70)
    leke(sdp, np.abs(r1 - PR - 0.012), 0.050, 0.46, 0x382B1E, 1.0)
    leke(sdp, np.abs(r1 - PR - 0.002), 0.012, 0.75, 0x4A3323, 4.0)
    leke(pit_ & pnt & (np.abs(x) > 0.60), np.abs(r1 - 0.172), 0.014, 0.45, 0x33291E, 2.5)
    # tavandaki kabarıklığın kaynağı, periskop bilezikleri, kapak menteşeleri; tavanın ortasındaki el ve yağ lekeleri
    bx_, bz_ = np.maximum(np.abs(x) - 0.249, 0), np.maximum(np.abs(z + 0.066) - 0.241, 0)
    rf = yaw & pnt & (y > 2.36) & (y < 2.56)
    leke(rf, np.hypot(bx_, bz_), 0.030, 0.62, 0x48321F, 2.0)
    leke(rf, np.hypot(bx_, bz_), 0.085, 0.36, 0x382C1F, 3.0)
    for (cx, cz_, r_, k_) in ((-0.20, 0.31, 0.15, 0.42), (0.16, 0.36, 0.09, 0.40), (-0.42, 0.22, 0.07, 0.35), (0.40, -0.10, 0.06, 0.30), (0.1535, 0.42, 0.07, 0.42), (-0.1535, 0.42, 0.07, 0.42),
                              (0.532, 0.08, 0.075, 0.45), (-0.532, 0.08, 0.075, 0.45), (0.3155, -0.44, 0.15, 0.40), (-0.3155, -0.44, 0.15, 0.40), (0.285, -0.99, 0.15, 0.50), (-0.285, -0.99, 0.15, 0.50)):
        leke(rf, np.hypot(x - cx, z - cz_), r_, k_, 0x372B1F, cx * 7 + 1)
    # güverte donanımı: kilitler, dikmeler, menteşeler, kapak lamaları, yedek baklaların altı
    dk_ = base & pnt & (ny > 0.5) & (y > 1.24) & (y < 1.60)
    for (cx, cz_, r_, k_) in ((0.040, 2.066, 0.085, 0.60), (0.842, 1.830, 0.075, 0.45), (-0.485, 2.809, 0.07, 0.45), (-0.598, 2.988, 0.07, 0.45), (-0.555, 1.692, 0.19, 0.42), (-0.945, 1.283, 0.085, 0.45),
                              (-0.350, 1.787, 0.085, 0.45), (-0.515, 3.415, 0.23, 0.45), (-0.900, 3.415, 0.23, 0.45), (-1.012, 2.445, 0.18, 0.32), (-0.460, 1.930, 0.18, 0.38), (-0.480, 2.70, 0.20, 0.30),
                              (-0.205, 2.478, 0.075, 0.45), (-0.205, 2.288, 0.075, 0.45), (-0.780, 2.478, 0.075, 0.45), (-0.780, 2.288, 0.075, 0.45), (-1.110, 3.45, 0.16, 0.40), (0.847, 3.175, 0.07, 0.40)):
        leke(dk_, np.hypot(x - cx, z - cz_), r_, k_, 0x33281C, cx * 7)
    for (cx, cz_) in ((0.965, 2.985), (0.754, 2.985), (0.573, 2.985), (0.341, 2.985), (0.159, 2.985), (-0.058, 2.985), (-0.908, 2.888), (-1.130, 2.888), (-0.826, 2.040), (-1.085, 2.040)):
        leke(dk_, np.hypot((x - cx) * 0.9, z - cz_), 0.080, 0.55, 0x3B2A1C, cx * 5 + 2)
    # taret halkası: bileziğin dibinde ve flanşın kenarında kir; cıvata başına pas halesi ve dışa akan iz
    rr = np.hypot(x, z)
    rg = base & pnt & (y > 1.515) & (y < 1.70) & (rr > 0.975) & (rr < 1.36)
    ii, a, b, c = at(rg)
    r_ = rr[ii]
    n = f(a * 7 + 0.4, b * 7, c * 7 + 6.2, 3)
    v = 0.62 * np.exp(-((r_ - 1.025) / 0.050) ** 2) + 0.42 * np.exp(-((r_ - 1.180) / 0.032) ** 2) + 0.30 * sat((1.36 - r_) / 0.19) * (r_ > 1.165)
    put(ii, shade(0x2B241A, ii), v * (0.35 + 1.25 * sat((n - 0.30) / 0.4)))
    th = np.arctan2(c, a) / (2 * np.pi) * 28 - 0.5
    kb = np.round(th)
    da = (th - kb) * 2 * np.pi / 28 * r_
    hb = np.hypot(da, r_ - 1.120)
    nk = f(kb * 1.7 + 0.3, kb * 0.9, np.full(len(kb), 3.3), 2)
    put(ii, shade(0x54381F, ii), (0.55 * sat(1.4 - hb / 0.032) + 0.50 * sat(1.2 - np.abs(da) / 0.013) * sat(1 - (r_ - 1.125) / (0.05 + 0.13 * nk)) * (r_ > 1.12)) * (0.5 + 0.8 * n))

    # ---- pas akıntıları: dik yüzde (yatay konum, üst uç, boy, en, güç)
    def runs(m, ax, lst, col=0x5B3D26):
        jj = np.nonzero(m)
        if not len(jj[0]):
            return
        a_, b_ = ax[jj], y[jj]
        for k_, (a0, b0, ln, w_, g__) in enumerate(lst):
            sel = np.nonzero((np.abs(a_ - a0) < w_ * 1.6) & (b_ < b0) & (b_ > b0 - ln))[0]
            if not len(sel):
                continue
            t = (b0 - b_[sel]) / ln
            wob = f(b_[sel] * 9 + k_ * 2.3, np.full(len(sel), k_ * 1.1), np.full(len(sel), 0.7), 2)
            fib = f(a_[sel] * 70 + k_, b_[sel] * 1.2, np.full(len(sel), 2.2), 2)
            hw = w_ * (1 - 0.5 * t) * (0.6 + 0.8 * wob)
            I_ = (jj[0][sel], jj[1][sel])
            put(I_, shade(col, I_), g__ * (1 - t) ** 0.8 * sat(1.3 - np.abs(a_[sel] - a0) / hw) * (0.45 + 0.9 * fib))

    bk = base & pnt & (nz < -0.6) & (z < -1.22)
    # arka levha: flanşın altında geniş paslı kahverengi lekeler; kapı menteşeleri, mandallar, kutular
    ii, a, b, c = at(bk & (np.abs(x) > 0.42) & (np.abs(x) < 1.17) & (y > 1.06) & (y < 1.43) & (z > -1.29))
    s1 = f(a * 8 + 2.7, b * 1.1 + 0.4, np.full(len(a), 1.9), 3)
    s2 = f(a * 5 + 7.7, b * 6 + 1.4, np.full(len(a), 4.9), 3)
    put(ii, shade(0x5C422F, ii), 0.62 * sat((s1 - 0.36) / 0.26) * sat(0.35 + 1.1 * s2))
    put(ii, shade(0x2B231A, ii), 0.45 * sat((s2 - 0.52) / 0.16))
    ii, a, b, c = at(bk & (np.abs(x) < 0.41) & (y > 0.80) & (y < 1.29) & (z > -1.30))
    s1 = f(a * 11 + 5.7, b * 0.9 + 2.4, np.full(len(a), 6.1), 3)
    put(ii, shade(0x5C422F, ii), 0.40 * sat((s1 - 0.48) / 0.18) * sat((b - 0.80) / 0.45))
    runs(bk, x, [(-0.392, 1.018, 0.24, 0.020, 0.55), (-0.440, 1.018, 0.20, 0.018, 0.50), (-0.474, 1.014, 0.26, 0.016, 0.45), (-0.392, 0.591, 0.12, 0.020, 0.50), (-0.440, 0.591, 0.14, 0.018, 0.50),
                 (-0.474, 0.587, 0.15, 0.016, 0.45), (0.1935, 0.658, 0.13, 0.016, 0.60), (-0.0795, 0.658, 0.14, 0.016, 0.60), (0.045, 0.655, 0.10, 0.008, 0.55), (0.336, 1.062, 0.20, 0.014, 0.45),
                 (-0.105, 1.026, 0.10, 0.014, 0.45), (-0.705, 0.900, 0.24, 0.035, 0.45), (0.705, 0.900, 0.24, 0.035, 0.45), (0.528, 0.800, 0.16, 0.022, 0.45), (-0.630, 0.640, 0.14, 0.020, 0.45),
                 (-0.522, 0.790, 0.14, 0.018, 0.40), (0.686, 0.762, 0.14, 0.020, 0.40), (0.0, 1.40, 0.10, 0.015, 0.4)])
    # yan yüzler: susturucu gömleğinin cıvataları, çamurluk şeridinin cıvataları, dikmeler; eteklerde geniş turuncu-kahve iz
    sl = base & pnt & (np.abs(nx) > 0.55) & (np.abs(x) > 1.0)
    zb_ = [-1.02 + k * 0.330 for k in range(15)]
    for s in (1, -1):
        m_ = sl & (x * s > 0) & (y < 1.30)
        runs(m_ & (np.abs(x) > 1.31), z, [(v, 1.045, 0.10 + 0.07 * ((i * 7) % 5) / 4, 0.012, 0.38) for i, v in enumerate(zb_)])
        runs(m_ & (np.abs(x) > 1.31), z, [(v, 0.800, 0.05, 0.010, 0.35) for v in (2.953, 1.568, 0.200, -1.118)])
    runs(sl & (x > 0) & (y > 1.2), z, [(zc + sx * 0.265, 1.425, 0.17, 0.014, 0.50) for zc in (1.5685, 2.2525) for sx in (1, -1)] + [(zc + sx * 0.012, 1.283, 0.05, 0.016, 0.45) for zc in (1.5685, 2.2525) for sx in (1, -1)])
    runs(sl & (np.abs(x) > 1.19) & (np.abs(x) < 1.215), z, [(v, 1.46 + 0.02 * ((i * 5) % 3), 0.14, 0.012, 0.28) for i, v in enumerate((-1.10, -0.62, -0.18, 0.41, 0.93, 1.66, 2.31, 2.84))])
    # kutunun dibindeki kaynak: paslı ince çizgi
    wl_ = base & pnt & (np.abs(x) > 1.03) & (np.abs(x) < 1.235) & (y < yf(z) + 0.022) & (y > yf(z) - 0.002) & (z > -1.24) & (z < 3.65)
    ii, a, b, c = at(wl_)
    n = f(a * 5, b * 5, c * 14 + 2.2, 3)
    put(ii, shade(0x5A3E2C, ii), 0.55 * sat((n - 0.36) / 0.25))

    # ---- ön yüz ve ön çamurluklar: kahverengi toz filmi, cıvataların çevresinde çıplak kuşak ve ondan inen açık damlalar, pas izi
    fr_ = base & pnt & (z > 3.60) & (y < 1.12)
    ii, a, b, c = at(fr_)
    n = f(a * 5 + 3.3, b * 5 + 1.1, c * 5 + 0.9, 3)
    put(ii, shade(0x64563F, ii, 0.9, 0.2), 0.30 * sat((n - 0.30) / 0.35))
    ii, a, b, c = at(fr_ & (z > 3.70) & (np.abs(x) > 0.885) & (y < 1.01) & (nz > 0.4))
    n = f(a * 13 + 3.3, b * 13 + 1.1, c * 13 + 0.9, 3)
    s1 = f(a * 34 + 1.3, b * 2.0, np.full(len(a), 5.5), 2)
    s2 = f(a * 9 + 4.4, b * 0.9, np.full(len(a), 2.5), 2)
    put(ii, shade(0x6B5B42, ii), 0.34 + 0.25 * (n - 0.5))
    put(ii, shade(0x74482A, ii), 0.40 * sat((s2 - 0.56) / 0.10) * sat((0.96 - b) / 0.05))
    bnd = sat((b - 0.935 + 0.05 * (n - 0.5)) / 0.02) * sat((n - 0.36) / 0.12)
    drp = sat((s1 - 0.56) / 0.08) * sat((b - 0.875) / 0.06)
    put(ii, shade(0x938C7C, ii), 0.66 * np.maximum(bnd, 0.6 * drp))
    G[ii] += 0.08 * bnd
    # iri cıvata başları: ovulmuş
    for s in (1, -1):
        for v in zb_:
            jj = np.nonzero(sl & (x * s > 0) & (np.hypot(y - 1.052, z - v) < 0.0115) & (np.abs(x) > 1.3245))
            if len(jj[0]):
                put(jj, shade(0x7B7262, jj), 0.62)

    # ---- kenarlar: düzensiz boya atığı (altında koyu kenarlı çelik), parlamış sırt, paslı dudak
    idx = {k: np.nonzero(PT[k] & pnt & ~msh & ~trk) for k in ('base', 'yaw', 'pitch')}
    co = {k: np.stack([x[v], y[v], z[v]], -1) for k, v in idx.items()}
    for part, pts, k, kind in _edges():
        Q, I = co[part], idx[part]
        R_ = {'c': 0.036, 'p': 0.030, 'l': 0.115}[kind]
        D_min = np.full(len(Q), 9.0, np.float32)
        for p, r in zip(pts, pts[1:]):
            p, r = np.array(p, np.float32), np.array(r, np.float32)
            lo, hi_ = np.minimum(p, r) - R_, np.maximum(p, r) + R_
            sel = np.nonzero(np.all((Q > lo) & (Q < hi_), axis=1))[0]
            if not len(sel):
                continue
            q_ = Q[sel]
            d = r - p
            t = sat((q_ - p) @ d / max(float(d @ d), 1e-9))
            D_min[sel] = np.minimum(D_min[sel], np.linalg.norm(q_ - p - t[:, None] * d, axis=1))
        sel = np.nonzero(D_min < R_)[0]
        if not len(sel):
            continue
        dist, q_ = D_min[sel], Q[sel]
        I_ = (I[0][sel], I[1][sel])
        n1 = f(q_[:, 0] * 19 + 1.3, q_[:, 1] * 19 + 4.1, q_[:, 2] * 19 + 2.7, 3)
        n0 = f(q_[:, 0] * 2.6 + 8.3, q_[:, 1] * 2.6 + 1.1, q_[:, 2] * 2.6 + 6.7, 2)
        hi__ = P.hi[I_]
        met = L(0x57544D)[None] * (1 - sat((hi__ - 0.30) / 0.4))[:, None] + L(0x8D887B)[None] * sat((hi__ - 0.30) / 0.4)[:, None]
        if kind == 'l':
            n2_ = f(q_[:, 0] * 7.5 + 2.2, q_[:, 1] * 7.5 + 0.6, q_[:, 2] * 7.5 + 5.1, 3)
            n3 = f(q_[:, 0] * 37 + 0.8, q_[:, 1] * 37 + 6.3, q_[:, 2] * 37 + 3.9, 2)
            wd = k * (0.009 + 0.052 * sat((n2_ - 0.38) / 0.30) * (0.35 + 1.2 * sat((n0 - 0.32) / 0.3)))
            e_ = dist / wd
            put(I_, shade(0x5B4330, I_), 0.55 * sat(1.9 - e_) * (0.5 + 0.8 * n1))
            put(I_, shade(0x59391F, I_), 0.70 * (e_ < 1.0) * (n3 < 0.47))
            put(I_, met, 0.80 * (e_ < 0.72) * (n3 >= 0.45))
            put(I_, shade(0x938B7B, I_), 0.60 * sat(1.2 - dist / 0.005) * (n1 > 0.42))
            G[I_] += 0.10 * (e_ < 0.72) * (n3 >= 0.45)
        elif kind == 'p':
            wd = k * (0.0045 + 0.010 * sat((n1 - 0.32) / 0.35)) * sat((n0 - 0.27) / 0.10)
            put(I_, C[I_] * 1.18 + 0.003, 0.75 * (dist < wd + 0.007) * (n1 > 0.38))
            put(I_, shade(0x4A3E32, I_), 0.55 * (dist < wd + 0.003))
            put(I_, L(0x9D978A)[None] * (0.80 + 0.35 * hi__)[:, None], 0.84 * (dist < wd))
            G[I_] += 0.20 * (dist < wd)
        else:
            wd = k * (0.0012 + 0.026 * sat((n1 - 0.46) / 0.25) ** 1.5 * (0.30 + 1.3 * sat((n0 - 0.30) / 0.4)))
            put(I_, C[I_] * 1.16 + 0.003, 0.75 * (dist < wd + 0.006) * (n1 > 0.44))
            put(I_, shade(0x3F3327, I_), 0.72 * (dist < wd))
            put(I_, met, 0.84 * (dist < wd * 0.66))
            G[I_] += 0.14 * (dist < wd * 0.66)

    # ---- ızgara çubukları ve panjurlar: yanları kirli, sırtı ayak ve el değdikçe açılmış
    inG = base & pnt & (((z > 3.045) & (z < 3.605) & (x > -0.235) & (x < 1.022) & (y < yd(3.045) + 0.004)) | ((z > 1.243) & (z < 1.802) & (x > -0.112) & (x < 1.022) & (y > 1.47) & (y < 1.5255)) |
                        ((z > 1.82) & (z < 2.54) & (x > 0.56) & (x < 0.74) & (y > 1.54) & (y < 1.5635)))
    ii, a, b, c = at(inG & (ny <= 0.55))
    put(ii, shade(0x1D1912, ii), 0.62)
    ii, a, b, c = at(inG & (ny > 0.55))
    n = f(a * 7 + 2.2, b * 7, c * 7 + 4.4, 3)
    put(ii, shade(0x33291D, ii), 0.40 * sat((0.55 - n) / 0.2))
    put(ii, shade(0x7A725F, ii), 0.12 + 0.78 * sat((n - 0.44) / 0.25))
    G[ii] += 0.12

    # çukurların tabanı: ince çubuklar orta görünüşte çöküyor, taban kara dikdörtgen gibi kalıyordu; her çubuğun altına sönük izi (alt sıra)
    M_ = np.array(D(0, 3.05).inverted(), np.float32)
    ly, lz = (M_[r, 0] * x + M_[r, 1] * y + M_[r, 2] * z + M_[r, 3] for r in (1, 2))
    flr = cov & base & (P.cls == K_.BLACK) & (ny > 0.9)
    bars = [(flr & (np.abs(ly + 0.050) < 0.004) & (np.abs(x - 0.395) < 0.63) & (z > 3.03) & (z < 3.63), lz / ((3.60 - 3.05) / math.cos(TH)) * 16)]
    for q, n in zip(GR, (12, 19)):
        x0, x1 = q[0][0], q[1][0]
        bars.append((flr & (np.abs(y - 1.475) < 0.004) & (x > x0 - 0.002) & (x < x1 + 0.002) & (z > 1.24) & (z < 1.81), (x - x0) / (x1 - x0) * n))
    bars.append((flr & (np.abs(y - 1.544) < 0.004) & (x > 0.56) & (x < 0.74) & (z > 1.82) & (z < 2.54), (z - 1.822) / 0.716 * 20))
    for m_, ph in bars:
        ii = np.nonzero(m_)
        s_ = (0.5 - 0.5 * np.cos(2 * np.pi * ph[ii])) ** 1.4
        n = f(x[ii] * 9 + 2.2, y[ii] * 9, z[ii] * 9 + 4.4, 3)
        put(ii, shade(0x605641, ii), (0.07 + 0.55 * s_) * (0.55 + 0.75 * n))
        P.AO[ii] = np.maximum(P.AO[ii], 0.30 + 0.32 * s_)
        P.AOS[ii] = np.maximum(P.AOS[ii], 0.55 + 0.35 * s_)

    # ---- topun kavisli sacı: dönerken ovulan yüz boyunca fırçalanmış açık iz
    sh = pit_ & pnt & (np.abs(np.hypot(y - TY, z - TZ) - 0.310) < 0.005) & (np.abs(x) > 0.345) & (np.abs(x) < 0.605)
    ii, a, b, c = at(sh)
    br = f(a * 95 + 1.1, np.arctan2(b - TY, c - TZ) * 1.6, np.sign(a) * 3.3, 2)
    put(ii, shade(0x6F6656, ii), 0.30 + 0.75 * (br - 0.5))
    G[ii] += 0.09

    # ---- yürüyüş takımı: palet koyu çelik-kahve, kenarları parlamış; tekerler kirli koyu kahve, göbek ve jant dudağı ovulmuş
    P.H, P.GL = H, G
    C = A.track_paint(P, C, near, mud=0x3B3126, dried=0x5D503F, dust=0x73664F, rust=0x49301F, rust2=0x573A25, steel=0x37312A, polish=0x938B7D, kr=0.60, kd=0.45, edge=0.75)
    wl = A.wheels_list()
    WR_, WD_ = np.full(x.shape, 9.0, np.float32), np.zeros(x.shape, np.float32)
    wm = base & pnt & (np.abs(x) > 0.9) & (np.abs(x) < 1.31) & (y < 1.02)
    for (xc, zc, yc, R_, kd_) in wl:
        jj = np.nonzero(wm & (np.abs(x - xc) < 0.20) & (np.abs(z - zc) < R_ * 1.03) & (np.abs(y - yc) < R_ * 1.03))
        r_ = np.hypot(z[jj] - zc, y[jj] - yc) / R_
        ok = r_ < 1.03
        jj = (jj[0][ok], jj[1][ok])
        WR_[jj] = r_[ok]
        WD_[jj] = sat(0.5 - 0.5 * (y[jj] - yc) / R_)
    ii, a, b, c = at(WR_ < 2)
    n = f(a * 7 + 1.9, b * 7 + 0.4, c * 7 + 3.8, 3)
    put(ii, shade(0x2B231A, ii), 0.52 + 0.55 * (n - 0.5))
    C = A.SP.wheel_paint(P, C, wl, dust=0x7A6C54, mud=0x382E23, dried=0x5A4D3B, kd=0.34, km=0.62, steel=0x7C776B, rust=0x4A3120)
    ii, a, b, c = at((WR_ < 2) & (P.cls == K_.EARTH))
    r_, lo_ = WR_[ii], WD_[ii]
    en = np.maximum(0.72 + 0.56 * f(a * 7, b * 7, c * 7, 3), 0.3)
    n = f(a * 21 + 0.9, b * 21 + 4.4, c * 21 + 7.1, 3)
    out_ = np.abs(nx[ii]) > 0.5
    put(ii, shade(0x776C57, ii) / en[:, None], 0.62 * (r_ < 0.17) * out_ * sat((n - 0.34) / 0.2))
    put(ii, shade(0x7D705A, ii) / en[:, None], 0.60 * np.exp(-((r_ - 0.845) / 0.032) ** 2) * (0.35 + 0.9 * lo_) * sat((n - 0.30) / 0.3))
    put(ii, shade(0x5E4C38, ii) / en[:, None], 0.40 * np.exp(-((r_ - 0.66) / 0.13) ** 2) * lo_ * sat((n - 0.38) / 0.25))
    C = A.SP.tyre_paint(P, C, near, [w_[:4] for w_ in wl if w_[4] != 's'], rubber=0x1F1D1B, dust=0x6E624E, mud=0x382E23, dried=0x574B3A, k=0.60, kd=0.28)
    H, G = P.H.copy(), P.GL.copy()

    # ---- toz ve çamur: alt gövde, etekler, arka çamurluklar
    low = cov & base & ~trk & (P.cls == K_.PAINT) & pnt
    P.H, P.GL = H, G
    dg = sat((1.06 - y) / 0.55) ** 1.2 * (0.35 + 0.65 * f(x * 2.7 + 5.5, y * 2.7, z * 2.7 + 1.2, 3))
    C = np.where(low[..., None], mix(C, L(DUST_C) * (0.85 + 0.25 * P.n2)[..., None], 0.16 * dg), C)
    hullp = low & (np.abs(x) < 0.89) & (y < 1.0) & (np.abs(ny) < 0.9)
    C = A.SP.mud_band(P, C, hullp & (z < 3.3) & (z > -1.2), 0.40, 1.0, k=0.80, mud=0x3E3428, dried=0x5F523F)
    C = A.SP.mud_band(P, C, hullp & ((z >= 3.3) | (z <= -1.2)), 0.38, 0.92, k=0.45, mud=0x3E3428, dried=0x63553F)
    skirt = low & (np.abs(x) > 1.29) & (y < 1.03)
    ii, a, b, c = at(skirt)
    n = f(a * 2 + 1.2, b * 7 + 3.6, c * 4.5 + 2.8, 4)
    dn = sat((1.02 - b) / 0.25)
    put(ii, shade(0x71624A, ii, 0.88, 0.24), sat(0.14 + 0.46 * dn) * sat((n - 0.26) / 0.34) * 0.85)
    s1 = f(c * 5.2 + np.sign(a) * 3.7, b * 0.7, np.full(len(a), 8.8), 3)
    s2 = f(c * 31 + 2.0, b * 1.4, np.full(len(a), 1.8), 2)
    put(ii, shade(0x74492A, ii), 0.40 * sat((s1 - 0.57) / 0.08) * (0.35 + 0.9 * s2))
    put(ii, shade(0x2F271D, ii), 0.36 * sat((f(a, b * 9 + 1.0, c * 6 + 4.0, 3) - 0.56) / 0.12))
    C = A.SP.mud_band(P, C, skirt, 0.60, 0.98, k=0.30, mud=0x43382A, dried=0x6B5D46)
    fend = low & (z < -1.38) & (np.abs(x) > 0.85) & (y < 1.0)
    C = A.SP.mud_band(P, C, fend, 0.78, 1.02, k=0.50, mud=0x43382A, dried=0x6B5D46)
    under = low & (ny < -0.5) & (y < 1.06)
    C = A.SP.mud_band(P, C, under, 0.0, 2.2, k=0.75, mud=0x3E3428, dried=0x5F523F)

    # ---- egzoz: koyu kahverengi boru, ağzı isli; is flanşın altına ve arka köşeye sinmiş
    pipe = cov & (near(0x2C2723) | near(PIPE_C))
    ii, a, b, c = at(pipe)
    n = f(a * 16, b * 16, c * 16, 3)
    C[ii] = shade(0x33291F, ii) * 1.05
    put(ii, shade(0x4C3626, ii), 0.62 * sat((n - 0.46) / 0.22))
    P.cls[ii] = K_.EARTH
    G[ii] -= 0.02
    E = np.array([1.272, 1.296, -1.455])
    dx_, dy_, dz_ = x - E[0], y - E[1], E[2] - z
    d_ = np.sqrt(dx_ ** 2 + dy_ ** 2 + dz_ ** 2)
    so = (0.95 * np.exp(-(d_ / 0.13) ** 2) + 0.42 * np.exp(-(d_ / 0.34) ** 2)) * base * (np.abs(P.cls - K_.BLACK) > 0)
    so = so * (0.65 + 0.35 * f(x * 7, y * 7, z * 7, 3))
    C = mix(C, L(0x15120E) * (0.85 + 0.3 * P.n2)[..., None], sat(so))
    G -= 0.10 * so

    # ---- yedek baklalar: koyu çelik, yalnız hafif pas; pabuç yüzü ovulmuş
    lk = cov & near(LINK_C)
    ii, a, b, c = at(lk)
    n = f(a * 24 + 3, b * 24, c * 24 + 1, 3)
    put(ii, shade(0x47331F, ii), 0.30 * sat((n - 0.52) / 0.18))
    put(ii, shade(0x7F7A70, ii), 0.40 * (ny[ii] > 0.8) * sat((n - 0.42) / 0.2))

    # ---- silah çeliği: fosfatlı, sıcak koyu gri; yiv sırtları ovulmuş; ikinci ağızda is (koşucu yalnız TIP'i işler)
    gun = PT['recoil'] & (P.cls == K_.STEEL)
    ii, a, b, c = at(gun)
    r_ = np.hypot(np.abs(a) - GX, b - PITCH[1])
    zl = c - PITCH[2]
    R0 = np.interp(zl, [v[0] for v in BARREL], [v[1] for v in BARREL])
    n = f(a * 26, b * 26, c * 9, 3)
    en = np.maximum(0.72 + 0.56 * f(a * 7, b * 7, c * 7, 3), 0.3)
    col = shade(0x3A352D, ii, 0.82, 0.36)
    rib = (zl < 0.834) & (r_ > 0.0644)
    col = np.where(((zl < 0.834) & ~rib & ~under_rib[ii])[:, None], shade(0x241F18, ii), col)
    col = col + (shade(0x4A3828, ii) - col) * (0.45 * sat((n - 0.50) / 0.2) * (zl < 1.0))[:, None]
    rid = (zl > 1.012) & (zl < 2.497)
    gr = rid & (r_ < R0 - 0.0035)
    col = np.where(gr[:, None], shade(0x25211B, ii), col)
    C[ii] = col / en[:, None]
    wr = (rid & (r_ > R0 - 0.0012) & (n > 0.47)) | (rib & (n > 0.54)) | ((zl > 2.70) & (n > 0.62))
    P.cls[ii] = np.where(wr, K_.STEEL, K_.EARTH).astype(P.cls.dtype)
    I_ = (ii[0][wr], ii[1][wr])
    C[I_] = L(0x7E786B)[None] * (0.75 + 0.45 * P.hi[I_])[:, None]
    G[ii] += np.where(wr, 0.0, 0.26)
    t2 = np.array(PITCH) + np.array(TIPS[1])
    d2 = np.sqrt((a - t2[0]) ** 2 + (b - t2[1]) ** 2 + (c - t2[2]) ** 2)
    put(ii, L(0x17150F)[None], 0.85 * sat(1 - d2 / SOOT) ** 1.5)

    # ---- koşucunun 7 cm aralıklı dikey şeridi geniş düz levhada oluklu sac gibi duruyor: yalnız izi kalır
    P.H, P.GL = H, G
    P.C = A.SP.soften_streaks(P, C, WEAR, keep=0.12, mask=cov & (P.cls == K_.PAINT))
    print('KENAR duzeyi 1 olan yuz', drop_rims(), flush=True)   # yalnız uzak görünüş: saclar yerinde kalsın


def build(g):
    with g.part('base'):
        hull(g)
        silencer(g)
        bays(g)
        front(g)
        deck(g)
        cable_run(g)
        rear(g)
        A.running_gear(g)
    with g.part('yaw'):
        turret(g)
    with g.part('pitch'):
        guns(g)
    with g.part('recoil'):
        barrels(g)
    cull_hidden(g)
    if any('toplar.py' in a for a in sys.argv) and not any(a.startswith('--sekil') for a in sys.argv):
        A.kes(g)                                 # yalnız UV açılırken: boşluklu adaları böler, biçim değişmez
