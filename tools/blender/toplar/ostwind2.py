# Flakpanzer IV "Ostwind II" (1945, deneme aracı; 3,7 cm Flakzwilling 44): ayrıntılı model (2026-12-23). Kaynaklar ve ölçüler
# S/arac/cikti/ostwind2/plan.md, veriler S/arac/veri/ostwind2.md.
# Ostwind II'nin fotoğrafı ve çizimi bilinmiyor: model belgeli Ostwind I tareti (Saranga çizimi; prototip, Duisburg ve Ostbau
# fotoğrafları), belgeli Flak 43 mekanizması ve yan yana iki silah için Flakvierling düzeninden kuruldu (plan.md).
# Gövde ve yürüyüş takımı ortak modülden (_pz4.py, salt okunur): onarımdan geçmiş Pz IV Ausf. H gövdesi (Zimmerit, dört lastik
# bandajlı dönüş makarası, döküm avara, arkada iki dik Flammentöter, eğik ön levhada 7 ve burunda 10 yedek bakla).
#   - Gövdeye eklenenler (base): sol üst gövde yanında iki yedek yürüyüş tekeri (prototip ve Ostbau aracı), sağda çamurluk üstünde
#     ayaklı, kapaklı uzun yedek namlu sandığı.
#   - Taret (yaw): büyütülmüş altı köşeli açık taret, 25 mm levhalar; köşeler önde ve arkada, her yüz iki dilim (alt dilim yukarı
#     açılır, üst dilim kapanır); önde köşenin üstünde iki namlu için geniş yarık (kesit yüzleriyle), sağ ön üst levhada menteşeli
#     küçük kapak, köşe, kırık ve taban kaynakları, branda kancaları; taşan taban levhası, dönen halka, sepet duvarı ve tabanı.
#     İçinde Flakzwilling 44'ün üst kundağı: kaide ve tabla, iki orta yanak (iç muylu yatakları), dişli kutusu ve nişancının iki el
#     çarkı, oturak, ayak tetikleri; iki dış muylu davulu ayaklarıyla, yatay besleme tablaları ve 8'lik şarjörleri (Flak 43 muylu
#     ekseninden beslenir: tabla silah yükselirken yatay kalır); dört iç yüzde şarjör rafları (10 şarjör).
#   - Beşik (pitch): muylu borusu, dişli yay ve pinyonu; iki Flak 43 (sol silah solda, sağ silah aynalı sağda beslenir): alıcı,
#     arka tampon kapağı, üst kapak, besleme ağzı ve muylu göbeği, kurma kolu, kovan oluğu, ön kılavuz kovanı ve bileziği, üstte
#     geri tepme tamponu, altta getirici; namluların altında yarığı kapatan kavisli kalkan ve kolları; halka nişangâh ve arka gez.
#   - Geri tepen (recoil): iki namlu ve delikli alev gizleyiciler.
# Boya: Dunkelgelb üstüne Olivgrün ve Rotbraun (püskürtme kenarlı), Zimmerit kabartması, Balkenkreuz (üst gövdenin iki yanı
# ve arka üst levha; tarette haç yok), açık taretin içi kamuflajsız; palet, çamur, toz, egzoz ve namlu isi, el ile aşınmış boya.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from mathutils import Vector, Matrix
from toplar_kit import *
import _pz4 as H

SPEC = H.Spec(ausf='H', zimmerit=True, rollers=4, idler='cast', exhaust='flame', aux=False, drum=False, spare=10,
              tools='ostwind2', ring_r=H.RING_R, vents=True, glacis_links=7, ring_z=0.0, race='std', hatches='std',
              headlight=(1.17, 2.32, 0.0), rear_flap=False)
BOYA = H.DGELB             # RAL 7028 Dunkelgelb (18.2.1943'ten temel renk)
PRIMER = 0x5C3A2E          # RAL 8012 kırmızı-kahve astar
WEAR = 1.0
DUST = 0x9A8A6E
MUD = 0x4C3E2E
RUST = 0x6B3B1F
BEVEL = 0.008
SOOT = 0.001               # koşucunun tek namlu isi kapalı: iki namlunun isi paint kancasında
SOOT_R = 0.34
LOD_TRIS = (26000, 4600)
UV_SHAPE = 'AABB'          # paketleme: 23,2 % (CONCAVE 22,6, CONVEX 23,0); ortak gövdenin binlerce küçük adası belirliyor


PITCH = (0.0, 2.30, 0.0)   # muylu ekseni (tahmin: yarığın dibi ve nişancının göz yüksekliğinden)
GX, MZ = 0.28, 2.45        # namlu eksenleri 560 mm yan yana (tahmin); alev gizleyicinin ucu muylunun 2,45 m önünde
TIP = (GX, 0.0, MZ)
TIPS = [(GX, 0.0, MZ), (-GX, 0.0, MZ)]
ELEV = (-10.0, 90.0)       # Ostwind I: −10…+90 (en.wiki, tanks-encyclopedia); yarığın dibi ve kalkan −10°'ye izin verir
RECOIL = (0.08, 0.08)      # tahmin (Flak 43'ün geri tepme boyu belgelenmiş değil)

UP, DOWN, FWD, BACK = H.UP, H.DOWN, H.FWD, H.BACK
IN = H.INT_C               # iç yüzler ve silah düzeni (kamuflajsız)
D = 0x2E3133               # koyu çelik
PROJ = 0x3E413C            # mermi gövdesi (koyu gri boya; tahmin)
FUZE = 0xA9A59A            # tapa (alüminyum)
TY, TZ = PITCH[1], PITCH[2]

# ---------------------------------------------------------------- taret ölçüleri (plan.md)
ZF, XS, ZS = 1.60, 1.42, 0.60      # kırık çizgisinde ön/arka köşe, yan yüzler, yan yüzün yarı boyu
KINK = [(0.0, ZF), (XS, ZS), (XS, -ZS), (0.0, -ZF), (-XS, -ZS), (-XS, ZS)]
NF = 6
YB, YK, YR = 1.765, 2.295, 2.815   # duvarın altı (taban levhasının üstü), kırık çizgisi, üst kenar
DB, DT = 0.29, 0.24                # tabanda ve üst kenarda yüzlerin kırık çizgisine göre içe kayması
IB, IK, IT = 0.0285, 0.028, 0.0275 # iç yüzün yatay kayması (25 mm levha, eğik dilimler)
SXS, SY, SRC = 0.38, 1.99, 0.09    # yarık: yarı en, dip, dip köşelerinin yarıçapı
BP0, LIP = 1.74, 0.06              # taban levhasının altı; duvardan taşması
BASK, FLOOR = 0.79, 1.22           # sepet duvarı, sepet tabanı
PLAT = 1.38                        # üst kundak tablasının üstü


def _lines():
    out = []
    for k in range(NF):
        (x0, z0), (x1, z1) = KINK[k], KINK[(k + 1) % NF]
        ex, ez = x1 - x0, z1 - z0
        L = math.hypot(ex, ez)
        n = (-ez / L, ex / L)
        out.append((n, n[0] * x0 + n[1] * z0))
    return out


NRM = _lines()


def poly(d):
    """Kırık çokgeninin yüzleri d kadar içe kaydırılmış hâli [(x, z)]; köşe k yüz k−1 ile yüz k'nın kesişimi."""
    pts = []
    for k in range(NF):
        (n0, c0), (n1, c1) = NRM[k - 1], NRM[k]
        c0, c1 = c0 - d, c1 - d
        det = n0[0] * n1[1] - n0[1] * n1[0]
        pts.append(((c0 * n1[1] - c1 * n0[1]) / det, (n0[0] * c1 - n1[0] * c0) / det))
    return pts


def dout(y):
    if y <= YK:
        return DB * (YK - y) / (YK - YB)
    return DT * (y - YK) / (YR - YK)


def din(y):
    if y <= YK:
        t = (YK - y) / (YK - YB)
        return IK + (IB - IK) * t + DB * t
    t = (y - YK) / (YR - YK)
    return IK + (IT - IK) * t + DT * t


def vtx(k, y, inner=False):
    p = poly(din(y) if inner else dout(y))[k % NF]
    return Vector((p[0], y, p[1]))


def fpt(k, sx, y, inner=False):
    """Yüz k üstünde dünya x'i sx olan nokta (y yüksekliğinde)."""
    A, B = vtx(k, y, inner), vtx(k + 1, y, inner)
    return A.lerp(B, (sx - A.x) / (B.x - A.x))


def slot_arc(k, n=6):
    """Yarığın dip köşesi (dünya x, y): yüz 0'da kenardan (SXS) dibe, yüz 5'te dipten kenara (−SXS)."""
    if k == 0:
        cx, cy = SXS - SRC, SY + SRC
        return [(cx + SRC * math.cos(-math.pi / 2 * i / n), cy + SRC * math.sin(-math.pi / 2 * i / n)) for i in range(n + 1)]
    cx, cy = -(SXS - SRC), SY + SRC
    return [(cx + SRC * math.cos(-math.pi / 2 - math.pi / 2 * i / n), cy + SRC * math.sin(-math.pi / 2 - math.pi / 2 * i / n))
            for i in range(n + 1)]


def face_frame(k, ya, yb, inner=False):
    A, B, D_ = vtx(k, ya, inner), vtx(k + 1, ya, inner), vtx(k, yb, inner)
    u = (B - A).normalized()
    v = D_ - A
    v = (v - u * v.dot(u)).normalized()
    return A, u, v


def wall_loop(k, ya, yb, inner):
    A, B = vtx(k, ya, inner), vtx(k + 1, ya, inner)
    C, D_ = vtx(k + 1, yb, inner), vtx(k, yb, inner)
    if k not in (0, 5):
        return [A, B, C, D_]
    f = lambda x, y: fpt(k, x, y, inner)
    if ya < YK:
        if k == 0:
            return [A, B, C, f(SXS, yb)] + [f(x, y) for (x, y) in slot_arc(0)] + [f(0.0, SY)]
        return [A, B, f(0.0, SY)] + [f(x, y) for (x, y) in slot_arc(5)] + [f(-SXS, yb), D_]
    if k == 0:
        return [f(SXS, ya), B, C, f(SXS, yb)]
    return [A, f(-SXS, ya), f(-SXS, yb), D_]


def wall_surface(g, inner, col):
    for k in range(NF):
        for (ya, yb) in ((YB, YK), (YK, YR)):
            o, u, v = face_frame(k, ya, yb, inner)
            M = H.plane_M(o, u, v)
            lp = wall_loop(k, ya, yb, inner)
            H.flat(g, [[((p - o).dot(u), (p - o).dot(v)) for p in lp]], M, inner, col, PAINT)


def turret(g):
    # Dış yüzler (kamuflajlı) ve iç astar (kamuflajsız): levhanın iki yüzü ayrı adalar
    wall_surface(g, False, None)
    wall_surface(g, True, IN)
    # Yarığın kesit yüzleri: iki dik kenar (iki dilimde), dip ve dip köşeleri
    for (k, ex, sd) in ((0, SXS, -1), (5, -SXS, 1)):
        for (ya, yb) in ((SY + SRC, YK), (YK, YR)):
            H.face(g, [fpt(k, ex, ya), fpt(k, ex, yb), fpt(k, ex, yb, True), fpt(k, ex, ya, True)], (sd, 0, 0))
        arc = slot_arc(k)
        cx, cy = (SXS - SRC) * (1 if k == 0 else -1), SY + SRC
        for (p0, p1) in zip(arc, arc[1:]):
            out = (cx - (p0[0] + p1[0]) / 2, cy - (p0[1] + p1[1]) / 2, 0.0)
            H.face(g, [fpt(k, *p0), fpt(k, *p1), fpt(k, *p1, True), fpt(k, *p0, True)], out)
        xb = (SXS - SRC) * (1 if k == 0 else -1)
        H.face(g, [fpt(k, 0.0, SY), fpt(k, xb, SY), fpt(k, xb, SY, True), fpt(k, 0.0, SY, True)], UP)
    # Üst kenar
    for k in range(NF):
        if k == 0:
            q = [fpt(0, SXS, YR), vtx(1, YR), vtx(1, YR, True), fpt(0, SXS, YR, True)]
        elif k == 5:
            q = [vtx(5, YR), fpt(5, -SXS, YR), fpt(5, -SXS, YR, True), vtx(5, YR, True)]
        else:
            q = [vtx(k, YR), vtx(k + 1, YR), vtx(k + 1, YR, True), vtx(k, YR, True)]
        H.face(g, q, UP)
    turret_welds(g)
    # Taban levhası (duvardan taşar; ortası sepet açıklığı): üst ve alt yüz altı dilim, dış kenar yüzleri
    bp = poly(DB - LIP)
    for (yy, fl) in ((YB, False), (BP0, True)):
        Mp = Matrix(((1, 0, 0, 0), (0, 0, 1, yy), (0, 1, 0, 0), (0, 0, 0, 1)))
        H.ring_flat(g, bp, BASK, Mp, fl, None, PAINT, n=54, sectors=NF, a0=math.radians(30))
    for k in range(NF):
        (x0, z0), (x1, z1) = bp[k], bp[(k + 1) % NF]
        H.face(g, [(x0, BP0, z0), (x1, BP0, z1), (x1, YB, z1), (x0, YB, z0)], (x0 + x1, 0, z0 + z1))
    # Taban levhasının dış kenarında cıvatalar (duvarın dibinde, taşan payda)
    with g.lvl(2):
        for k in range(NF):
            A, B = Vector((bp[k][0], 0, bp[k][1])), Vector((bp[(k + 1) % NF][0], 0, bp[(k + 1) % NF][1]))
            n_ = Vector((NRM[k][0][0], 0, NRM[k][0][1]))
            L = (B - A).length
            m = max(2, int(L / 0.30))
            for i in range(m):
                p = A.lerp(B, (i + 0.5) / m) - n_ * 0.028
                H.nut(g, (p.x, YB, p.z), UP, 0.018)
    # Dönen halka (taban levhasının altında, gövdenin bileziği üstünde)
    H.lathe_s(H.Drop(g, UP, DOWN), (0, 0, 0), 'y', [(0.83, 1.70), (0.92, 1.70), (0.92, BP0), (0.83, BP0)], 'prof', None, PAINT, n=56,
              sectors=8, closed=True)
    # Sepet duvarı (içe bakar) ve baklava sac taban
    H.lathe_o(g, (0, 0, 0), 'y', [(BASK, FLOOR), (BASK, BP0)], 'rad-', IN, PAINT, n=54)
    H.lathe_o(g, (0, FLOOR, 0), 'y', [(BASK, 0.0), (0.0, 0.0)], 'ax+', IN, PAINT, n=54, pat=P_TREAD)
    hooks(g)
    hatch(g)


def weld(g, pts, r=0.0065, col=None, lvl=1):
    """Kaynak dikişi (P_WELD): 7 yüzlü yarı gömük boncuk; yüzler arası 51° olduğu için UV'de tek ada (5 yüzlüsü 5 ince ada)."""
    tube(g, pts, r, col, PAINT, n=7, caps=False, lvl=lvl, pat=P_WELD)


def turret_welds(g):
    """Köşe kaynakları (öndeki köşe yalnız yarığın dibine dek), kırık çizgisi ve taban kaynakları."""
    for k in range(NF):
        tops = (YB + 0.006, YK, YR - 0.004) if k != 0 else (YB + 0.006, SY - 0.01)
        pts = []
        for yy in tops:
            p = vtx(k, yy)
            n = Vector((p.x, 0.0, p.z)).normalized()
            pts.append(tuple(p + n * 0.0015))
        weld(g, pts, r=0.0075)
    for k in range(NF):
        A, B = vtx(k, YK), vtx(k + 1, YK)
        if k == 0:
            runs = [(fpt(0, SXS + 0.006, YK), B)]
        elif k == 5:
            runs = [(A, fpt(5, -SXS - 0.006, YK))]
        else:
            runs = [(A, B)]
        for (p, q) in runs:
            weld(g, [tuple(p), tuple(q)], r=0.007)
    for k in range(NF):
        A, B = vtx(k, YB), vtx(k + 1, YB)
        nA = Vector((A.x, 0.0, A.z)).normalized()
        nB = Vector((B.x, 0.0, B.z)).normalized()
        weld(g, [tuple(A + nA * 0.004 + Vector((0, 0.004, 0))), tuple(B + nB * 0.004 + Vector((0, 0.004, 0)))], r=0.008)


def upper_frame(k, y, sx=None):
    """Üst dilimde yüz k'ya oturan çerçeve (ortasında ya da dünya x'i sx olan yerde): a yüz boyunca, b yukarı, c dışa."""
    A, B = vtx(k, y), vtx(k + 1, y)
    u = (B - A).normalized()
    v = vtx(k, YR) - vtx(k, YK)
    v = (v - u * v.dot(u)).normalized()
    c = (A + B) / 2 if sx is None else fpt(k, sx, y)
    return c, u, v


def hooks(g):
    """Branda kancaları: üst dilimlerde, kaynaklı taban levhası ve yana açık bükük çubuk."""
    spots = [(0, 1.05), (1, None), (2, 1.00), (2, 0.42), (3, -0.42), (3, -1.00), (4, None), (5, -1.05)]
    for (k, sx) in spots:
        if sx is not None and k in (2, 3):
            A, B = vtx(k, 2.66), vtx(k + 1, 2.66)
            c = A.lerp(B, (sx - A.x) / (B.x - A.x))
            u = (B - A).normalized()
            v = vtx(k, YR) - vtx(k, YK)
            v = (v - u * v.dot(u)).normalized()
        else:
            c, u, v = upper_frame(k, 2.66, sx)
        with g.at(H.plane_M(c, u, v)), g.lvl(1):
            box(H.Drop(g, (0, 0, -1)), (0, 0, 0.003), (0.052, 0.026, 0.006))
            tube(g, [(-0.014, 0.0, 0.005), (-0.014, 0.0, 0.024), (0.012, 0.0, 0.024), (0.018, -0.008, 0.021)], 0.0042, None, PAINT, n=8)


def hatch(g):
    """Sağ ön üst levhada (yüz 5) yer hedefleri için küçük kapak: üstten menteşeli, tutamaklı, iki mandal (Ostwind I prototipi)."""
    c, u, v = upper_frame(5, 2.52, -0.88)
    with g.at(H.plane_M(c, u, v)):
        prism(H.Drop(g, (0, 0, -1)), rrect(-0.15, -0.12, 0.15, 0.12, 0.025, 3), 0.0, 0.016, 'xy', None, PAINT, bev=0.004)
        with g.lvl(1):
            hinge(g, (0.0, 0.136, 0.012), (1, 0, 0), 0.012, 0.24, knuckles=3)
            box(H.Drop(g, (0, 0, -1)), (0.0, 0.132, 0.004), (0.26, 0.03, 0.008), None, PAINT)
            H.u_handle(g, (0.0, -0.07, 0.016), (1, 0, 0), (0, 0, 1), 0.10, 0.026)
            for sx in (-0.12, 0.12):
                box(g, (sx, -0.095, 0.02), (0.03, 0.02, 0.008), STEEL_C, STEEL)
        with g.lvl(2):
            for (a, b) in ((-0.12, 0.09), (0.12, 0.09)):
                H.nut(g, (a, b, 0.016), (0, 0, 1), 0.012)


# ================================================================ üst kundak (yaw)
CF = [(-0.42, PLAT), (0.30, PLAT), (0.27, 1.70), (0.16, 2.21), (0.09, 2.37), (-0.05, 2.385), (-0.15, 2.31), (-0.31, 2.02),
      (-0.42, 1.66)]
CX0, CX1 = 0.055, 0.071            # orta yanakların iç ve dış yüzü (|x|)
DX0, DX1, DR = 0.395, 0.515, 0.25  # dış muylu davulu (|x|) ve yarıçapı
TRX = 0.97                         # besleme tablasının dış ucu (|x|)
PIN_A = -70.0                      # yükseliş pinyonu (kit açısı: 0 arka, 90 üst); dişli yay −88…+28°
PIN = (TY + 0.233 * math.sin(math.radians(PIN_A)), TZ - 0.233 * math.cos(math.radians(PIN_A)))


def mount(g):
    # Kaide: tabana cıvatalı flanşlı konik sütun, üstünde dairesel tabla (baklava sac)
    H.lathe_o(H.Drop(g, DOWN), (0, FLOOR, 0), 'y', [(0.26, 0.0), (0.40, 0.0), (0.40, 0.018), (0.31, 0.03), (0.28, PLAT - 0.02 - FLOOR),
                                                     (0.24, PLAT - 0.02 - FLOOR)], 'auto', IN, PAINT, n=40, closed=True)
    H.nut_ring(g, (0, FLOOR + 0.018, 0), (0, 1, 0), 0.36, 12, 0.016, col=IN)
    plate(H.Drop(g, DOWN), circle(0.0, 0.0, 0.70, 44), [], PLAT - 0.02, PLAT, 'xz', IN, pat=P_TREAD)
    with g.lvl(2):
        for k in range(10):
            a = 2 * math.pi * (k + 0.5) / 10
            H.nut(g, (0.64 * math.sin(a), PLAT, 0.64 * math.cos(a)), UP, 0.016, col=IN)
    for s in (1, -1):
        cheek(g, s)
        outer_frame(g, s)
        feed_tray(g, s)
    # Yanakları altta bağlayan ön kiriş ve arkada dişli kutusu (nişancının iki el çarkı arka yüzünde)
    box(H.Drop(g, DOWN), (0, PLAT + 0.07, 0.16), (2 * CX0, 0.14, 0.12), IN, bev=0.006)
    box(g, (0, 1.95, -0.41), (0.26, 0.18, 0.18), IN, bev=0.012)
    box(g, (0, 1.95, -0.31), (2 * CX0, 0.12, 0.04), IN, bev=0.004)
    with g.lvl(2):
        for (xx, yy) in ((-0.10, 1.88), (0.10, 1.88), (-0.10, 2.02), (0.10, 2.02)):
            H.nut(g, (xx, yy, -0.50), (0, 0, -1), 0.012, col=IN)
    for s in (1, -1):
        cylp(g, (s * 0.085, 1.95, -0.50), (s * 0.085, 1.95, -0.53), 0.016, D, STEEL, n=10)
        handwheel(g, (s * 0.085, 1.95, -0.545), (0, 0, -1), 0.068, spokes=3, col=IN)
    # Yatay dönüş: dişli kutusundan tablaya inen mil, kardan mafsalı, tabladaki açı dişli kutusu
    cylp(g, (0.10, 1.86, -0.44), (0.10, PLAT + 0.07, -0.44), 0.014, D, STEEL, n=10)
    with g.lvl(1):
        cyl(g, (0.10, 1.66, -0.44), 0.022, 0.03, 'y', D, STEEL, n=10)
        # yükseliş pinyonunun mili (yanakların arasında) ve zinciri kutuya
        cyl(g, (0, PIN[0], PIN[1]), 0.014, 2 * CX0, 'x', D, STEEL, n=10)
        dv = Vector((0, 1.95 - PIN[0], -0.33 - PIN[1]))
        with g.at(H.plane_M((0, (PIN[0] + 1.95) / 2, (PIN[1] - 0.33) / 2), Vector((1, 0, 0)), dv.normalized())):
            box(g, (0, 0, 0), (0.03, dv.length, 0.07), D, STEEL, bev=0.006)
    box(g, (0.10, PLAT + 0.035, -0.44), (0.08, 0.07, 0.09), IN, bev=0.008)
    with g.lvl(1):
        seat_(g)
        pedals(g)


def cheek(g, s):
    xa, xb = s * CX0, s * CX1
    holes = [list(reversed(circle(TZ, TY, 0.047, 26))), list(reversed(circle(0.06, 1.72, 0.085, 22))),
             list(reversed(circle(-0.22, 1.74, 0.06, 18)))]
    plate(H.Drop(H.Split(g), DOWN), CF, holes, xa, xb, 'zy', IN, bev=0.003)
    # Dış yüzde iç muylu yatağının göbeği ve somunları
    H.lathe_o(g, (xb, TY, TZ), 'x', [(0.047, 0.0), (0.080, 0.0), (0.080, s * 0.016), (0.047, s * 0.016)], 'auto', IN, PAINT, n=26,
              closed=True)
    H.nut_ring(g, (s * (CX1 + 0.016), TY, TZ), (s, 0, 0), 0.066, 6, 0.011, col=IN)
    # Ön ve arka kenarda bükülmüş flanş
    with g.lvl(1):
        for i in (1, 2, 6, 7):
            p, q = CF[i], CF[i + 1]
            d = Vector((0, q[1] - p[1], q[0] - p[0]))
            L = d.length
            d.normalize()
            c = Vector((s * (CX0 + CX1) / 2, (p[1] + q[1]) / 2, (p[0] + q[0]) / 2))
            with g.at(H.plane_M(c, Vector((1, 0, 0)), d)):
                box(g, (0, 0, 0), (0.045, L + 0.006, 0.012), IN, bev=0.002)


def outer_frame(g, s):
    """Dış muylu davulu (Flak 43'ün besleme muylusu: şarjör tabladan muylu ekseninden geçer) ve onu taşıyan ayak levhası."""
    xc = s * (DX0 + DX1) / 2
    W = DX1 - DX0
    H.lathe_s(g, (xc, TY, TZ), 'x', [(0.0, -W / 2), (DR - 0.015, -W / 2), (DR, -W / 2 + 0.015), (DR, W / 2 - 0.015), (DR - 0.015, W / 2),
                                    (0.0, W / 2)], 'prof', IN, PAINT, n=40, sectors=4)
    # Dış yüzde cıvatalı kapak halkası, ortada yatak kapağı
    xo = s * DX1
    H.lathe_o(g, (xo, TY, TZ), 'x', [(0.0, 0.0), (0.09, 0.0), (0.09, s * 0.018), (0.06, s * 0.026), (0.0, s * 0.028)], 'auto', IN, PAINT,
              n=24, closed=True)
    with g.lvl(2):
        H.nut_ring(g, (xo, TY, TZ), (s, 0, 0), 0.19, 10, 0.013, col=IN)
        H.nut_ring(g, (xo + s * 0.018, TY, TZ), (s, 0, 0), 0.07, 6, 0.010, col=IN)
    # Ayak levhası (davulun ortasında, tablaya iner) ve dış yüzünde dikme
    xa, xb = s * 0.447, s * 0.463
    fr = [(-0.36, PLAT), (0.36, PLAT), (0.13, 2.13), (-0.13, 2.13)]
    plate(H.Drop(g, DOWN), fr, [list(reversed(circle(0.0, 1.70, 0.09, 20)))], xa, xb, 'zy', IN, bev=0.003)
    with g.lvl(1):
        for (z0, z1) in ((-0.36, -0.13), (0.36, 0.13)):
            p0, p1 = Vector((0, PLAT, z0)), Vector((0, 2.13, z1))
            d = (p1 - p0)
            L = d.length
            with g.at(H.plane_M((s * 0.455, (PLAT + 2.13) / 2, (z0 + z1) / 2), Vector((1, 0, 0)), d.normalized())):
                box(g, (0, 0, 0), (0.05, L, 0.012), IN, bev=0.002)
        box(H.Drop(g, DOWN), (s * 0.455, PLAT + 0.012, 0.0), (0.12, 0.024, 0.78), IN, bev=0.004)
    with g.lvl(2):
        for zz in (-0.30, -0.10, 0.10, 0.30):
            H.nut(g, (s * 0.50, PLAT + 0.024, zz), UP, 0.012, col=IN)
            H.nut(g, (s * 0.41, PLAT + 0.024, zz), UP, 0.012, col=IN)


def feed_tray(g, s):
    """Yatay besleme tablası: davulun dışından TRX'e, taban, ön ve arka kenar, dış uçta dayanak; içinde dolu 8'lik şarjör;
    altında tablayı ayağa bağlayan payanda."""
    x0, x1 = s * DX1, s * TRX
    xm, L = (x0 + x1) / 2, abs(x1 - x0)
    yb = TY - 0.026
    box(H.Drop(g, (-s, 0, 0)), (xm, yb - 0.004, TZ - 0.02), (L, 0.008, 0.42), IN, bev=0.002, pat=P_TREAD)
    for (zz, h) in ((TZ + 0.19, 0.05), (TZ - 0.23, 0.07)):
        box(H.Drop(g, (-s, 0, 0)), (xm, yb + h / 2 - 0.008, zz), (L, h, 0.008), IN, bev=0.002)
    box(g, (x1 + s * 0.006, yb + 0.03, TZ - 0.02), (0.012, 0.075, 0.42), IN, bev=0.003)
    with g.lvl(1):
        # besleme tırnaklarının rayı (şarjörü içe iter) ve tutamağı
        box(g, (xm, yb + 0.062, TZ - 0.23), (L - 0.04, 0.012, 0.03), D, STEEL)
        lever(g, (x1 - s * 0.05, yb + 0.07, TZ - 0.23), (x1 - s * 0.03, yb + 0.12, TZ - 0.30), 0.007, knob=0.015)
        tube(g, [(x1 - s * 0.04, yb - 0.01, TZ - 0.15), (s * 0.47, 1.86, TZ - 0.12)], 0.013, IN, PAINT, n=8)
        tube(g, [(x1 - s * 0.04, yb - 0.01, TZ + 0.12), (s * 0.47, 1.86, TZ + 0.08)], 0.013, IN, PAINT, n=8)
    # Dolu şarjör (fişekler x boyunca yan yana, uçları ileri)
    clip37(g, Tr(xm + s * 0.02, TY, TZ - 0.205), s, lvl_full=2)


# ---------------------------------------------------------------- fişek ve şarjör
RCASE = [(0.0, 0.0), (0.0235, 0.0), (0.0235, 0.010), (0.0218, 0.014), (0.0218, 0.205), (0.0196, 0.232), (0.0192, 0.263), (0.0, 0.263)]
RPROJ = [(0.0, 0.258), (0.0187, 0.258), (0.0187, 0.300), (0.0150, 0.330), (0.0085, 0.352), (0.0, 0.362)]


def round37(g, M, lvl=2, n=8):
    """3,7 cm fişek (37×263 mm kovan, toplam ~0,36 m): yerel +z ileri, dip kökte."""
    with g.at(M):
        lathe(g, (0, 0, 0), 'z', RCASE, BRASS_C, BRASS, n=n, lvl=lvl)
        lathe(g, (0, 0, 0), 'z', RPROJ[:4] + [(0.0, 0.330)], PROJ, PAINT, n=n, lvl=lvl)
        lathe(g, (0, 0, 0), 'z', [(0.0, 0.330), (0.0151, 0.330)] + RPROJ[4:], FUZE, BRIGHT, n=n, lvl=lvl)


def clip37(g, M, s=1, lvl_full=2, upright=False):
    """8'lik şarjör: fişekler yerel x boyunca 0,052 aralıkla (s yönünde), dipleri yerel z=0'da, uçları +z; dip halkalarını tutan
    sac şerit. Düzey 0/1'de fişeklerin içinde kalan pirinç renkli blok (uzak görünüş)."""
    with g.at(M):
        xs = [s * (-0.182 + 0.052 * i) for i in range(8)]
        for x in xs:
            round37(g, Tr(x, 0, 0), lvl=lvl_full)
        box(g, (0, 0, 0.13), (0.40, 0.034, 0.24), BRASS_C, BRASS, lvl=0)
        box(g, (0, 0, 0.30), (0.39, 0.024, 0.06), PROJ, PAINT, lvl=0)
        box(g, (0, 0, 0.006), (0.43, 0.052, 0.012), D, STEEL, bev=0.002)


def seat_(g):
    seat(g, (0, 1.815, -0.80), 0.0, w=0.32, d=0.28, back=0.28, col=IN, cushion=True)
    cylp(g, (0, 1.80, -0.80), (0, PLAT + 0.01, -0.58), 0.024, STEEL_C, STEEL, n=10)
    cylp(g, (0, 1.70, -0.70), (0, 1.70, -0.52), 0.012, STEEL_C, STEEL, n=8)
    box(H.Drop(g, DOWN), (0, PLAT + 0.012, -0.58), (0.10, 0.024, 0.10), IN, bev=0.004)


def pedals(g):
    """İki ayak tetiği (sol ve sağ silah): tablada mafsal yatakları ve öne eğik basma levhaları."""
    for s in (1, -1):
        box(H.Drop(g, DOWN), (s * 0.085, PLAT + 0.015, -0.40), (0.06, 0.03, 0.04), IN, bev=0.004)
        cyl(g, (s * 0.085, PLAT + 0.02, -0.40), 0.008, 0.07, 'x', D, STEEL, n=8)
        box(g, (s * 0.085, PLAT + 0.05, -0.335), (0.075, 0.014, 0.13), IN, bev=0.004, M=Rx(math.radians(-24)), pat=P_TREAD)


# ================================================================ şarjör rafları (yaw)
def racks(g):
    """Dört iç yüzde (iki yan, iki arka) şarjör rafları: duvara kaynaklı kenar demiri, üstünde dik duran şarjörler (uçları yukarı),
    önlerinde dikmelere cıvatalı tutma laması."""
    for (k, n) in ((1, 2), (2, 3), (3, 3), (4, 2)):
        o, u, v = face_frame(k, YB, YK, True)
        L = (vtx(k + 1, YB, True) - o).length
        M = H.plane_M(o + u * (L / 2), u, v)
        w = Vector(u).cross(Vector(v))
        with g.at(M):
            box(H.Drop(g, (0, 0, 1)), (0, 0.02, -0.034), (L - 0.06, 0.04, 0.068), IN, bev=0.004)
            pitch = 0.44
            for j in range(n):
                a = (j - (n - 1) / 2) * pitch
                # şarjörü duvara yaslı dik koy: fişeklerin ekseni yerel +y (yüz boyunca yukarı), dizi yerel x boyunca
                clip37(g, Tr(a, 0.045, -0.034) @ Matrix(((1, 0, 0, 0), (0, 0, 1, 0), (0, -1, 0, 0), (0, 0, 0, 1))), 1, lvl_full=2)
            with g.lvl(1):
                box(g, (0, 0.30, -0.069), (L - 0.10, 0.026, 0.008), IN, bev=0.002)
                for j in range(n + 1):
                    a = (j - n / 2) * pitch
                    box(H.Drop(g, (0, 0, 1)), (a, 0.20, -0.036), (0.012, 0.34, 0.07), IN)
            with g.lvl(2):
                for j in range(n + 1):
                    a = (j - n / 2) * pitch
                    H.nut(g, (a, 0.30, -0.073), (0, 0, -1), 0.011, col=IN)


# ================================================================ beşik ve silahlar (pitch, muyluya göre)
def flak43(g, s):
    """Bir 3,7 cm Flak 43 (namlu ekseni x = s·GX); yerel +x dışa (besleme yanı): s = 1 sol silah, −1 sağ (aynalı)."""
    with g.at(Tr(s * GX, 0.0, 0.0) @ Sc(s, 1, 1)):
        # Alıcı (mekanizma kutusu) ve üst kapak
        box(g, (0, -0.005, -0.33), (0.17, 0.25, 0.94), bev=0.012)
        box(H.Drop(g, DOWN), (0, 0.126, -0.36), (0.13, 0.012, 0.80), bev=0.003)
        with g.lvl(1):
            for zz in (-0.70, -0.42, -0.14):
                box(H.Drop(g, DOWN), (0, 0.137, zz), (0.14, 0.008, 0.03), bev=0.002)
            box(g, (0, 0.142, -0.05), (0.05, 0.016, 0.10), D, STEEL, bev=0.003)
        # Arka tampon kapağı
        lathe(g, (0, -0.005, -0.80), 'z', [(0.0, 0.0), (0.07, 0.0), (0.07, -0.035), (0.058, -0.055), (0.03, -0.065), (0.0, -0.067)],
              n=20)
        # Dış yanda besleme ağzı ve muylu göbeği (davulun yatağına girer)
        H.lathe_o(g, (0.085, 0, 0), 'x', [(0.0, 0.0), (0.13, 0.0), (0.13, 0.03), (0.0, 0.03)], 'auto', None, PAINT, n=28, closed=True)
        box(g, (0.10, 0.0, -0.02), (0.03, 0.07, 0.36), D, STEEL, bev=0.004)
        # İç yanda muylu borusunun girdiği göbek ve kurma kolu
        cyl(g, (-0.092, 0, 0), 0.062, 0.014, 'x', n=20)
        with g.lvl(1):
            box(g, (-0.090, 0.05, -0.50), (0.012, 0.04, 0.30), D, STEEL, bev=0.002)
            lever(g, (-0.096, 0.05, -0.62), (-0.14, 0.13, -0.66), 0.008, knob=0.017)
        # Kovan oluğu (alıcının altında, aşağı açık)
        for xx in (-0.062, 0.062):
            box(g, (xx, -0.195, -0.31), (0.006, 0.13, 0.26), bev=0.002)
        box(g, (0, -0.195, -0.443), (0.13, 0.13, 0.006), bev=0.002)
        box(g, (0, -0.195, -0.177), (0.13, 0.13, 0.006), bev=0.002)
        H.face(g, [(-0.06, -0.26, -0.44), (0.06, -0.26, -0.44), (0.06, -0.26, -0.18), (-0.06, -0.26, -0.18)], DOWN, 0x141516, BLACK)
        # Tetik kutusu
        box(g, (0, -0.15, -0.62), (0.08, 0.05, 0.10), bev=0.006)
        with g.lvl(2):
            bolt_line(g, (0.086, 0.06, -0.72), (0.086, 0.06, -0.16), 5, (1, 0, 0), 0.010, col=None, cls=PAINT)
            bolt_line(g, (-0.086, -0.08, -0.72), (-0.086, -0.08, -0.16), 5, (-1, 0, 0), 0.010, col=None, cls=PAINT)
        # Ön kılavuz kovanı (namlu içinden geçer), ön bileziği; üstte geri tepme tamponu, altta getirici
        box(g, (0, 0, 0.495), (0.12, 0.12, 0.71), bev=0.016)
        cyl(g, (0, 0, 0.863), 0.064, 0.026, 'z', n=22, bev=0.004)
        cylp(g, (0, 0.094, 0.14), (0, 0.094, 0.72), 0.032, n=16)
        cylp(g, (0, 0.094, 0.72), (0, 0.094, 0.745), 0.024, D, STEEL, n=12)
        cylp(g, (0, -0.088, 0.14), (0, -0.088, 0.58), 0.026, n=14)
        with g.lvl(1):
            for zz in (0.30, 0.55):
                box(g, (0, 0.075, zz), (0.07, 0.03, 0.03), bev=0.003)
        # Kalkanın kolu (kılavuzun altından kalkanın arka yüzüne)
        with g.at(H.plane_M((0, -0.135, 0.93), (1, 0, 0), Vector((0, -0.09, 0.15)).normalized())):
            box(g, (0, 0, 0), (0.016, 0.20, 0.05), bev=0.003)


def shield(g):
    """Yarığı kapatan kavisli kalkan: muylu ekseni çevresinde R 1,04–1,06, namluların altında 16°, x ±0,34; üst kenarı öne
    kıvrık (Ostwind I'in namluyla yükselen kalkanı, iki namlu için geniş)."""
    a0, a1 = math.radians(180 + 3), math.radians(180 + 19)
    for (r, out) in ((1.06, 'rad'), (1.04, 'rad-')):
        H.lathe_o(g, (0, 0, 0), 'x', [(r, -0.34), (r, 0.34)], out, None, PAINT, n=8, a0=a0, a1=a1)
    for a in (a0, a1):
        ca, sa = math.cos(a), math.sin(a)
        P = [(-0.34, 1.04 * sa, -1.04 * ca), (0.34, 1.04 * sa, -1.04 * ca), (0.34, 1.06 * sa, -1.06 * ca), (-0.34, 1.06 * sa, -1.06 * ca)]
        e = 0.01 if a == a1 else -0.01
        H.face(g, P, (0, math.sin(a + e) - sa, -math.cos(a + e) + ca))
    for sx in (-1, 1):
        phs = [math.radians(-3 - 16 * t / 4) for t in range(5)]
        for (p0, p1) in zip(phs, phs[1:]):
            H.face(g, [(sx * 0.34, 1.04 * math.sin(p0), 1.04 * math.cos(p0)), (sx * 0.34, 1.04 * math.sin(p1), 1.04 * math.cos(p1)),
                       (sx * 0.34, 1.06 * math.sin(p1), 1.06 * math.cos(p1)), (sx * 0.34, 1.06 * math.sin(p0), 1.06 * math.cos(p0))], (sx, 0, 0))
    # Üst kenarda öne kıvrık dudak
    ph = math.radians(-3)
    with g.at(H.plane_M((0, 1.05 * math.sin(ph) - 0.004, 1.05 * math.cos(ph)), (1, 0, 0), Vector((0, -0.2, 0.98)))):
        box(g, (0, 0.02, 0), (0.68, 0.04, 0.012), bev=0.003)
    with g.lvl(2):
        for sx in (-0.28, 0.28):
            for t in (0.35, 0.75):
                ph2 = math.radians(-3 - 16 * t)
                H.nut(g, (sx, 1.06 * math.sin(ph2), 1.06 * math.cos(ph2)), (0, math.sin(ph2), math.cos(ph2)), 0.014)


def sights(g):
    # Muylu borusu (iki silahı birleştirir, orta yanakların yataklarından geçer) ve dişli yay
    cylp(g, (-(GX - 0.085), 0, 0), (GX - 0.085, 0, 0), 0.045, n=20)
    gear_sector(g, (0, 0, 0), 'x', 0.20, 0.018, math.radians(-88), math.radians(28), 26, 0.012, web=0.10)
    # Pinyon (yanakların arasında, dişli yayın dişlerine geçer)
    pr = 0.035
    pa = math.radians(PIN_A)
    pc = (0.233 * math.sin(pa), -0.233 * math.cos(pa))
    with g.lvl(1):
        cyl(g, (0, pc[0], pc[1]), pr - 0.006, 0.016, 'x', D, STEEL, n=14)
        for k in range(12):
            a = 2 * math.pi * k / 12
            box(g, (0, pc[0] + (pr - 0.004) * math.sin(a), pc[1] - (pr - 0.004) * math.cos(a)), (0.016, 0.008, 0.008), D, STEEL, M=Rx(-a))
    # Ön halka nişangâh: iki kılavuz kovanını birleştiren köprü, ortada dikme ve halka; arka gez muylu borusunun üstünde
    box(g, (0, 0.07, 0.62), (2 * GX - 0.12, 0.02, 0.05), bev=0.004)
    cylp(g, (0, 0.08, 0.62), (0, 0.21, 0.62), 0.009, n=8)
    ring_sight(g, (0, 0.30, 0.62), 0.09, rings=2, spokes=4, axis='z')
    box(g, (0, 0.06, -0.06), (0.06, 0.03, 0.08), bev=0.006)
    cylp(g, (0, 0.07, -0.06), (0, 0.27, -0.08), 0.012, n=10)
    with g.lvl(1):
        box(g, (0, 0.285, -0.08), (0.05, 0.03, 0.03), BLACK_C, BLACK, bev=0.004)
        cylp(g, (0, 0.30, -0.08), (0, 0.325, -0.08), 0.004, BLACK_C, BLACK, n=8)
        sphere(g, (0, 0.329, -0.08), 0.006, BRIGHT_C, BRIGHT, n=8, m=4)
        cyl(g, (0.035, 0.285, -0.08), 0.012, 0.012, 'x', D, STEEL, n=10)


def barrels(g):
    for (tx, ty, tz) in TIPS:
        cylp(g, (tx, ty, 0.78), (tx, ty, 2.17), 0.043, r2=0.034, n=18)
        c0 = (tx, ty, 2.17)
        lathe(g, c0, 'z', [(0.034, 0.0), (0.040, 0.004), (0.040, 0.020), (0.046, 0.024), (0.048, 0.03), (0.048, 0.05)], D, STEEL, n=18)
        lathe(g, c0, 'z', [(0.048, 0.05), (0.048, 0.24)], 0x26282A, STEEL, n=18, pat=P_PERF)
        lathe(g, c0, 'z', [(0.048, 0.24), (0.048, 0.262), (0.044, 0.272), (0.024, 0.28), (0.024, 0.27), (0.0, 0.27)], D, STEEL, n=18)
        with g.lvl(1):
            for k in range(6):
                a = 2 * math.pi * k / 6
                disc(g, (tx + 0.034 * math.cos(a), ty + 0.034 * math.sin(a), tz - 0.002), 'z', 0.007, 0x111213, BLACK, n=6)
            cyl(g, (tx, ty, 0.92), 0.047, 0.03, 'z', D, STEEL, n=18, bev=0.003)


def disc(g, c, axis, r, col=None, cls=PAINT, n=16):
    H.disc(g, c, axis, r, col, cls, n=n)


# ================================================================ gövdeye eklenenler (base)
def spare_wheel(g, z, y=1.465):
    """Yedek yürüyüş tekeri (tek disk, lastik bandajlı, 8 kaburgalı pres disk) sol üst gövde yanında, ortadaki saplamayla."""
    x0 = H.SUP_X + 0.004
    c = (0.0, y, z)
    R, rr = H.WHEEL_R, 0.180
    t0, t1 = x0 + 0.012, x0 + 0.087
    H.lathe_s(g, c, 'x', [(rr, t0), (R - 0.014, t0), (R, t0 + 0.011), (R, t1 - 0.011), (R - 0.014, t1), (rr, t1)], 'prof', H.TYRE_C, RUBBER,
              n=24, sectors=4, closed=True)
    to = t1
    prof = [(rr + 0.002, to - 0.001), (0.150, to - 0.012), (0.108, to - 0.016), (0.090, to - 0.006), (0.078, to + 0.010),
            (0.060, to + 0.016), (0.046, to + 0.030), (0.030, to + 0.034), (0.0, to + 0.035)]
    H.lathe_s(g, c, 'x', prof, 'ax+', None, PAINT, n=24, sectors=4)
    H.lathe_s(g, c, 'x', [(rr + 0.002, t0 + 0.001), (0.15, t0 + 0.010), (0.10, t0 + 0.012), (0.0, t0 + 0.014)], 'ax-', None, PAINT, n=16,
              sectors=4, lvl=1)
    with g.lvl(1):
        for k in range(8):
            a = 2 * math.pi * (k + 0.5) / 8
            ca, sa = math.cos(a), math.sin(a)
            P = []
            for (u, rad) in ((-0.013, 0.090), (0.013, 0.090), (0.006, 0.168), (-0.006, 0.168)):
                P.append((z + rad * ca - u * sa, y + rad * sa + u * ca))
            prism(g, P, to - 0.017, to - 0.005, 'zy', None, PAINT)
        H.nut_ring(g, (to + 0.016, y, z), (1, 0, 0), 0.068, 8, 0.017, lvl=2)
        # Saplama (gövdeye kaynaklı), kelebek somun
        cylp(g, (H.SUP_X, y, z), (to + 0.07, y, z), 0.016, STEEL_C, STEEL, n=8, pat=P_THREAD)
        box(g, (to + 0.055, y, z), (0.02, 0.10, 0.025), STEEL_C, STEEL, bev=0.004)
    box(H.Drop(g, (-1, 0, 0)), (H.SUP_X + 0.006, y, z), (0.012, 0.09, 0.09), None, PAINT, bev=0.003)


def barrel_case(g):
    """Sağ çamurluğun üstünde ayaklı yedek namlu sandığı (3,7 cm namlu, 2,3 m): sac kutu, üstte iç kenardan menteşeli kapak, üç
    mandal, iki uçta kapak; üç ayak çamurluğa cıvatalı."""
    x0, x1, y0, y1, z0, z1 = -1.39, -1.19, 1.29, 1.45, -1.95, 0.35
    xc, zc = (x0 + x1) / 2, (z0 + z1) / 2
    # Gövde kapağın üstüne dek tek kutu: ayrı kapak levhası altında kara ortam gölgeli gizli yüz bırakıyordu, orta ve uzak
    # görünüşte (seyreltmede ince kapak çökünce) kara şerit olarak açığa çıkıyordu (lod_ao + fark). Kapağın taşan kenarı
    # yalnız yakında: gövdeye yaslı dört ince lama (düzey 2)
    yt = y1 + 0.012
    box(g, (xc, (y0 + yt) / 2, zc), (x1 - x0, yt - y0, z1 - z0), None, PAINT, bev=0.006)
    with g.lvl(2):
        for sx in (x0 - 0.003, x1 + 0.003):
            box(g, (sx, y1 + 0.006, zc), (0.006, 0.012, z1 - z0 + 0.012), None, PAINT, bev=0.002)
        for sz in (z0 - 0.003, z1 + 0.003):
            box(g, (xc, y1 + 0.006, sz), (x1 - x0, 0.012, 0.006), None, PAINT, bev=0.002)
    with g.lvl(1):
        for zz in (z0 + 0.35, zc, z1 - 0.35):
            hinge(g, (x1 + 0.004, y1 + 0.006, zz), (0, 0, 1), 0.01, 0.14, knuckles=3)
            box(g, (x0 - 0.008, y1 - 0.03, zz), (0.014, 0.06, 0.05), STEEL_C, STEEL, bev=0.003)
            box(g, (x0 - 0.016, y1 - 0.055, zz), (0.012, 0.02, 0.025), STEEL_C, STEEL)
        for zz in (z0 - 0.0015, z1 + 0.0015):
            box(g, (xc, (y0 + y1) / 2, zz), (x1 - x0 - 0.04, y1 - y0 - 0.04, 0.003), None, PAINT, bev=0.001)
    for zz in (z0 + 0.18, zc, z1 - 0.18):
        box(H.Drop(g, DOWN), (xc, (H.FENDER_Y + y0) / 2 + 0.001, zz), (x1 - x0 - 0.02, y0 - H.FENDER_Y, 0.05), None, PAINT, bev=0.003)
        with g.lvl(2):
            for xx in (x0 + 0.03, x1 - 0.03):
                H.nut(g, (xx, H.FENDER_Y + 0.002, zz + 0.04), UP, 0.012)


def stowage(g):
    for z in (-0.02, -0.50):
        spare_wheel(g, z)
    barrel_case(g)


def build(g):
    with g.part('base'):
        H.hull(g, SPEC)
        stowage(g)
    with g.part('yaw'):
        turret(g)
        mount(g)
        racks(g)
    with g.part('pitch'):
        for s in (1, -1):
            flak43(g, s)
        shield(g)
        sights(g)
    with g.part('recoil'):
        barrels(g)


# ================================================================ boya (paint kancası)
# Kamuflaj: 1944–45 sahası, Dunkelgelb üstüne Olivgrün ve Rotbraun püskürtme lekeler; açık taretin içi ve silah düzeni kamuflajsız
# Dunkelgelb, üst kenardan içe biraz püskürtme taşar. Balkenkreuz (1943 sonrası biçim: siyah haç, beyaz kenar şeritleri): üst gövdenin
# iki yanında (yedek tekerlerin önünde; Pz IV'te haçın olağan yeri) ve arka üst levhanın ortasında (iki Flammentöter'in arasında);
# tarette haç yok (Ostwind fotoğraflarında ve Saranga çiziminde tarette işaret görünmüyor). Zimmerit yalnız gövdede (taret 1945 yapımı).
CROSSES_T = []
CROSSES_H = [((0.0, 1.432, -2.062), (0, 0.288, -0.958), 0.24), ((H.SUP_X, 1.45, 0.98), (1, 0, 0), 0.30),
             ((-H.SUP_X, 1.45, 0.98), (-1, 0, 0), 0.30)]
HANDWEAR = [((s * 0.43, H.ROOF_Y + 0.03, 1.60), 0.10, 1.0) for s in (1, -1)] + \
           [((s * 0.30, H.ROOF_Y + 0.02, 1.60), 0.13, 0.7) for s in (1, -1)] + \
           [((s * 0.815, H.ROOF_Y + 0.02, 1.60), 0.07, 0.6) for s in (1, -1)] + \
           [((s * 0.37 + d, H.DECK_Y + 0.02, -1.72), 0.08, 0.9) for s in (1, -1) for d in (-0.15, 0.15)]


def paint(P):
    print('GIZLI doku (AO dolduruldu)', H.unhide_ao(P))
    Q = H.Paint(P)
    base, yaw = Q.part('base'), Q.part('yaw')
    gun = Q.part('pitch', 'recoil')
    pnt = Q.cls == PAINT
    boya = Q.mark(H.DGELB) & pnt
    zim = Q.mark(H.ZIM_C) & pnt
    inn = Q.mark(H.INT_C) & pnt
    x, y, z = Q.x, Q.y, Q.z
    # Açık taretin içi: altı yüzün o yükseklikteki dış yüz uzaklığına göre (dış yüzün 10 mm içi)
    dy = np.where(y <= YK, DB * (YK - y) / (YK - YB), DT * (y - YK) / (YR - YK))
    worst = np.full(len(x), -9.0, np.float64)
    for (n_, c_) in NRM:
        worst = np.maximum(worst, x * n_[0] + z * n_[1] - (c_ - dy))
    inside = yaw & (y > BP0 - 0.002) & (y < YR - 0.003) & (worst < -0.010)
    interior = inn | (boya & inside)
    # Dış yüzler: kamuflaj, Zimmerit, haçlar (silahlar ve kalkan düz Dunkelgelb)
    ei = np.flatnonzero((base | yaw) & (boya | zim) & ~interior)
    zsum, bsum = float(Q.lin(H.ZIM_C).sum()), float(Q.lin(H.DGELB).sum())
    k = (Q.s[ei] / np.where(zim[ei], zsum, bsum)).astype(np.float32)
    ao, ar, q = Q.camo(ei, cov=(0.30, 0.25), w=0.018)
    zm = zim[ei] & base[ei] & (Q.ny[ei] < 0.97) & (Q.ny[ei] > -0.75) & bool(SPEC.zimmerit)
    zi = ei[zm]
    if len(zi):
        shade, kop_o, kop_n, edge = Q.zimmerit(zi)
        f = np.ones(len(ei), np.float32)
        f[zm] = 0.8 + 0.2 * shade
        ao, ar = ao * f, ar * f
    Q.paint_camo(ei, k, ao, ar)
    hb = ei[base[ei]]
    for (c, n, span) in CROSSES_H:
        Q.cross(hb, c, n, span)
    ty_ = ei[yaw[ei]]
    for (c, n, span) in CROSSES_T:
        Q.cross(ty_, c, n, span)
    if len(zi):
        Q.zim_colour(zi, shade, kop_o, kop_n, edge)
    # İç yüzler: düz Dunkelgelb, üst kenardan taşan püskürtme
    ii = np.flatnonzero(interior)
    ki = (Q.s[ii] / np.where(inn[ii], float(Q.lin(H.INT_C).sum()), bsum)).astype(np.float32)
    Q.recolor(ii, ki)
    top = yaw[ii] & (y[ii] > YR - 0.16)
    bi = ii[top]
    if len(bi):
        a2, r2, _ = Q.camo(bi, q=q)
        f = (H._ss(YR - 0.16, YR, y[bi]) * 0.55).astype(np.float32)
        Q.paint_camo(bi, ki[top], a2 * f, r2 * f)
    # Sepet tabanı, tabla ve rafların üstü: ayakkabıyla taşınan toz ve kir
    fi = ii[(Q.ny[ii] > 0.7) & yaw[ii]]
    if len(fi):
        fn = Q.nz_(fi, 5.0, (3.0, 1.0, 8.0), 3)
        Q.mixc(fi, Q.lin(H.DUST_C)[None] * (0.85 + 0.3 * Q.hi[fi])[:, None], 0.25 + 0.30 * fn)
        Q.mixc(fi, Q.lin(H.GRIME_C)[None] * np.ones((len(fi), 1), np.float32), 0.10 + 0.25 * Q.nz_(fi, 14.0, (6.0, 2.0, 1.0), 2))
        Q.walkway(fi, 0.9)
    wl = ii[(np.abs(Q.ny[ii]) < 0.4) & (y[ii] < BP0 + 0.25) & yaw[ii]]
    Q.mixc(wl, Q.lin(H.DUST_C)[None] * np.ones((len(wl), 1), np.float32), 0.35 * H._ss(BP0 + 0.25, BP0, y[wl]))
    # Gövdenin kirlenmesi (palet, çamur, toz, alev söndürücüler, egzoz isi, çamurluk üstü)
    H.weather_pz4(Q, SPEC, base)
    # Taretin dibinde toz (gövdeden sıçrayan), taban levhasının taşan kenarı
    yi = np.flatnonzero(yaw & pnt & ~interior & ~inn & (y < YB + 0.18))
    Q.mixc(yi, Q.lin(H.DUST_C)[None] * (0.85 + 0.3 * Q.hi[yi])[:, None], 0.30 * H._ss(YB + 0.18, YB - 0.02, y[yi]))
    # Kapak kenarları ve tutamaklar; taretin arka üst kenarı (yükleyiciler oradan tırmanır)
    pi = np.flatnonzero(base & pnt)
    for (c, r, kk) in HANDWEAR:
        Q.handwear(pi, c, r, k=kk)
    ti = np.flatnonzero(yaw & pnt & (y > YR - 0.05))
    for (kk, a) in ((0.9, math.pi), (0.7, math.radians(125)), (0.7, -math.radians(125))):
        rr = 1.30
        Q.handwear(ti, (rr * math.sin(a), YR, rr * math.cos(a)), 0.30, k=kk, seed=a)
    hc, _, _ = upper_frame(5, 2.52, -0.88)
    Q.handwear(np.flatnonzero(yaw & pnt), (hc.x, hc.y - 0.07, hc.z), 0.09, k=1.0)
    Q.walkway(np.flatnonzero(yaw & (Q.pat == P_TREAD) & (Q.ny > 0.8)), 0.8)
    # İki namlunun ağzında is
    gi = np.flatnonzero(gun)
    for t in TIPS:
        Q.soot(gi, (PITCH[0] + t[0], PITCH[1] + t[1], PITCH[2] + t[2]), SOOT_R, up=1.0, k=0.85)
