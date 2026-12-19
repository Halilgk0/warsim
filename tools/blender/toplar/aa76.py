# 76,2 mm zenit topu obr. 1931 (3-K), sabit bataryada artı platform (tekerlekler sökülmüş): ayrıntılı model (2026-12-19).
# Kaynaklar: Traube 1946 (yükseliş -3…+82, değişken geri tepme 950–1150 / 600–700 mm, itme tipi dengeleyici, fren beşikte,
# geri getirici namlunun üstünde kelepçelerde, kalkan ve ağız freni yok), 1943 atış cetveli (ateş hattı 1.555 mm, platform
# 5.357 × 5.357 mm), Boyevoy ustav; fotoğraflar: Tuulimäki (Espoo) 76 ItK/31, Kempele, SA-kuva 127586 (ref/aa76, _is/ek).
# Düzen: muylular üst kundağın arka tepesinde, kaide ekseninin 0,40 m arkasında; yanaklar muyludan öne ve aşağı inen perçinli
# levhalar, muylu yatakları ayrık kapaklı (önde ve arkada dik cıvatalı kulak). Yükseliş yayı beşiğin altında, dişleri dışta,
# arkada boynuz; pinyon ortada, mili sol yanaktaki dişli kutusuna.
# İki itme tipi dengeleyici sütun yayın iki yanında, birbirine yakın (x ±0,125; arkadan ve önden fotoğraflar): alt pimleri
# döner tablanın arkasından sarkan çatallarda, üst pimleri beşiğin altında muylunun önünde (dikte en uzun, çıplak mil görünür);
# gövdenin tepesinde altıgen bilezik. 82°'de tam geri tepmede kama halkası kaidenin arkasında güverteye 10 cm'ye dek iner:
# sütunlar ve çatallar onun önünde kalır, döner tablanın arkasında sütunlar ve kamanın alt kulağı için oyuk var; azimut limbi
# eğik yüzlü ve sütunların içinde kalacak kadar küçük.
#   Sağ (-x, No.1 yön nişancısı): davul biçimli yön alıcısı ve kelepçeli kablosu, nişan dürbünü kolonu ve açık dürbün yuvası,
#   iki küçük disk çark (yer açısı, yan öndelik) ve dişli kutusu, oval delikli eğik dönüş çarkı ve dişli kutusu, katlanır ayak
#   dayanağı, vidalı direkli delikli oturak (makaralı ayak, iki kol), yatağın altında yuvarlak uçlu kol, limbin önünde sürgülü
#   (tamburlu) azimut ibresi.
#   Sol (+x, No.4 yükseliş nişancısı): yükseliş dişli kutusu (pinyon milinin ucunda), eğik mil kovanı, 5 kollu el çarkı;
#   yanaktaki dirsekte dik direkli yatay halka çark (tanımı belirsiz: düzeltici ya da tapa ayarı) ve kavisli destek kolu; açık
#   alet kutusu; yana uzanan kapaklı boru; muylu ucunda bölmeli yükseliş diski (ibresi yatakta); beşiğin solunda yükseliş ve
#   tapa alıcıları, fren gövdesinde geri tepme ölçeği.
# Parçalar (oyun ekseni: +x nişancının solu, y yukarı, z namlu):
#   base: artı platform (sekizgen orta gövde, baklava sac güverte, dört kutu kol; yan kollarda katlama menteşesi, kilit ve
#         ters U tırabzanlar, kol uçlarında vidalı kriko ve taban çerçevesi, toprak kazıkları, arka kolun ucunda yerde çeki oku),
#         kaide (flanş, hafif içbükey gövde, eğik limb, arkada menteşe, önde kıskaç, tesviye el çarkı, su terazileri, künye,
#         muayene kapağı), veri prizi ve kablosu, mermi sandıkları, boş kovanlar, balyoz
#   yaw: döner tabla (oyuklu), gövde, iki yanak, muylu yatakları, pinyon, sağ ve sol düzenekler, oturak, dengeleyici çatalları
#   pitch: muylu bloğu ve milleri, fren gövdesi (omurga), geri getirici ve iki kelepçe, ön kılavuz, yükseliş yayı ve göbeği,
#          dengeleyici üst çatalları, alıcılar, geri tepme ölçeği, sağda kılavuzlu çubuk, zincir, solda merdiven ray
#   recoil: kama halkası (dik sürgülü kama, U doldurma yuvası), silindir üst kulak ve alt kulak, miller, kollar, açma kolu, namlu
#   la0/lb0, la1/lb1: dengeleyici sütunlar (gövde altta, mil üstte)
# Namlu: kama arkası muylunun 0,48 m arkasında, ağız 3,83 m önünde (L/55, 4,19 m); muylu ekseni yerden 1,555 m.
# Boya: 3-K'ya özgü belge yok; GAU KA 16.08.1941 yazısı (TsAMO 81-12104-327) toplar için 4BO koruyucu yeşil.
# Somun ve perçinler kendi işlevlerimizle (nut, rv): kitin hexnut'u somunu normal yerine üst eksenin +z'si boyunca kaydırıyor.
import random
from toplar_kit import *

BOYA = 0x4E5B33        # 4BO koruyucu yeşil (oyunun Sovyet topları: structures.ts GUN_PAINT aa61k/aa85)
PRIMER = 0x6A3A2A      # demir oksitli kırmızı-kahve astar (železnyj surik; 3-K'ya özgü belge yok)
WEAR = 1.0             # cephede yıpranmış
DUST = 0x8E836C        # Doğu cephesi balçık toprağının gri-kahve tozu
MUD = 0x4A3F31         # kara topraklı çamur
PITCH = (0.0, 1.555, -0.40)
TIP = (0.0, 0.0, 3.83)
ELEV = (-3.0, 82.0)     # Traube 1946
BEVEL = 0.009
SOOT = 0.7
LOD_TRIS = (16000, 3000)
D = 0x2E3133           # koyu çelik (mekanizma)
PROJ = 0x5E6264        # mermi: gri
FUZE = 0x2A2B2C        # T-5 tapa başı: siyah
LIMB = 0x8E7448        # bölmeli halkalar (bronz)
INKC = 0x1E1C18        # kazınmış çizgi

TY, TZ = PITCH[1], PITCH[2]
DECK = 0.31            # orta güvertenin üstü (tahmin)
CH0, CH1 = 0.245, 0.265  # yanak iç ve dış yüzü
JR = 2.55              # kriko ekseni (kol ucu; dış kenar 2,68)
EQX = 0.125            # dengeleyici sütunların x'i
EQA = (0.46, -0.33)    # alt pim (y, z): döner kundakta
EQB = (TY - 0.30, TZ + 0.30)  # üst pim (y, z): beşikte, dinlenme duruşunda
PY, PZ = 1.134, -0.008  # yükseliş pinyonu (muylu çevresinde 227°, dişleri yayın dişlerine uç uca)
LIMB_Y = (0.728, 0.768)
LIMB_R = (0.215, 0.200)  # limbin eğik dış yüzü: altta, üstte
TT = (0.772, 0.825)    # döner tabla
TT_R = 0.37
KEEL_TOP = -0.098      # fren gövdesinin üstü (namlunun en kalın yeri 0,092)


def lerp(a, b, t):
    return a + (b - a) * t


def ellipse(cz, cy, rz, ry, n=24):
    return [(cz + rz * math.cos(2 * math.pi * k / n), cy + ry * math.sin(2 * math.pi * k / n)) for k in range(n)]


def nut(g, c, normal, s, h=None, col=None, cls=PAINT, washer=True, lvl=2):
    """Altıgen somun ya da cıvata başı: c yüzeyde, normal dışa; s anahtar ağzı. Pul ve somun normal boyunca yüzeyden başlar.
    Gövdedeki somunlar topla birlikte boyalı (PAINT); mekanizmadakiler STEEL verilir."""
    h = h or s * 0.55
    base = h * 0.24 if washer else 0.0
    with g.at(Tr(*c) @ frame(normal)):
        if washer:
            cyl(g, (0, 0, base / 2), s * 0.82, base, 'z', col, cls, n=12, lvl=lvl)
        cyl(g, (0, 0, base + h / 2), s / math.sqrt(3), h, 'z', col, cls, n=6, lvl=lvl, bev=s * 0.06)


def nut_ring(g, c, axis, R, n, s, col=None, cls=PAINT, a0=0.0, lvl=2, washer=False):
    """Flanş cıvataları: c merkezli, axis normalli halkada n somun."""
    M = Tr(*c) @ frame(axis)
    nrm = tuple(M.to_3x3() @ Vector((0, 0, 1)))
    for k in range(n):
        a = a0 + 2 * math.pi * k / n
        nut(g, tuple(M @ Vector((R * math.cos(a), R * math.sin(a), 0))), nrm, s, col=col, cls=cls, washer=washer, lvl=lvl)


def nut_line(g, p0, p1, n, normal, s, col=None, cls=PAINT, lvl=2):
    p0, p1 = Vector(p0), Vector(p1)
    for k in range(n):
        nut(g, tuple(p0.lerp(p1, k / max(1, n - 1))), normal, s, col=col, cls=cls, washer=False, lvl=lvl)


def rv(g, c, normal, r, col=None, cls=PAINT, lvl=2):
    """Yuvarlak başlı perçin (hafif: 6 kenar)."""
    lathe(g, (0, 0, 0), 'z', [(r, 0.0), (r * 0.8, r * 0.38), (0.0, r * 0.62)], col, cls, n=6, M=Tr(*c) @ frame(normal), lvl=lvl)


def rv_line(g, p0, p1, n, normal, r, col=None, cls=PAINT, lvl=2):
    p0, p1 = Vector(p0), Vector(p1)
    for k in range(n):
        rv(g, tuple(p0.lerp(p1, k / max(1, n - 1))), normal, r, col, cls, lvl)


class Drop:
    """Kitin biçimini kurar, verilen yönlere bakan düz yüzlerini atarak ekler. İnce levhanın oturduğu gövdenin gizli üst yüzü ve
    levhanın gizli alt yüzü için: AO'su kara bu yüzler uzak görünüşte seyreltme ince levhayı çökertince açığa çıkıyordu
    (ilk pişirmede kol üstleri, güverte, sandık kapakları). Gizli yüzler yalnız arkalarından görünür (kamera hep üstte)."""

    def __init__(self, g, *dirs):
        self._g, self._dirs = g, [Vector(d) for d in dirs]

    def __getattr__(self, name):
        return getattr(self._g, name)

    def put(self, bm, *a, **k):
        bm.normal_update()
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if any(f.normal.dot(d) > 0.95 for d in self._dirs)], context='FACES')
        self._g.put(bm, *a, **k)


UP, DOWN = (0, 1, 0), (0, -1, 0)


def band(g, pts, y0, y1, col=None, cls=PAINT, lvl=None):
    """Tek yüzlü dik etek: (x, z) çizgisi boyunca y0..y1, yüzler dışa bakar (iç yüzü yok: seyreltmede ters dönemez)."""
    bm = bmesh.new()
    lo = [bm.verts.new((p[0], y0, p[1])) for p in pts]
    hi = [bm.verts.new((p[0], y1, p[1])) for p in pts]
    n = len(pts)
    for i in range(n):
        j = (i + 1) % n
        f = bm.faces.new((lo[i], lo[j], hi[j], hi[i]))
        f.normal_update()
        c = f.calc_center_median()
        if f.normal.x * c.x + f.normal.z * c.z < 0:
            f.normal_flip()
    g.put(bm, col, cls, lvl=lvl)


def open_box(g, x0, x1, y0, y1, z0, z1, t, col=None, cls=PAINT, pat=None, lvl=None):
    """Üstü açık ince duvarlı kutu: dış kabuk (dışa bakan dip ve yanlar, üstte duvar kalınlığında kenar) ile iç astar (içe
    bakan dip ve yanlar) iki ayrı ada. Kapalı ince levhada seyreltme iki yüzü birleştirip birini rastgele atıyor (dış yüz
    içe dönüp arka yüz olarak kayboluyordu); ayrı adalar birleşemez."""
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
        """Dip (ya'da) ve dört yan; s = 1 dışa, -1 içe."""
        return [([(a0, ya, b0), (a1, ya, b0), (a1, ya, b1), (a0, ya, b1)], (0, -s, 0)),
                ([(a0, ya, b0), (a0, yb_, b0), (a0, yb_, b1), (a0, ya, b1)], (-s, 0, 0)),
                ([(a1, ya, b0), (a1, yb_, b0), (a1, yb_, b1), (a1, ya, b1)], (s, 0, 0)),
                ([(a0, ya, b0), (a1, ya, b0), (a1, yb_, b0), (a0, yb_, b0)], (0, 0, -s)),
                ([(a0, ya, b1), (a1, ya, b1), (a1, yb_, b1), (a0, yb_, b1)], (0, 0, s))]

    rim = [([(p[0], y1, p[1]) for p in ps], (0, 1, 0)) for ps in (
        ((x0, z0), (x1, z0), (X1, Z0), (X0, Z0)), ((x1, z0), (x1, z1), (X1, Z1), (X1, Z0)),
        ((x1, z1), (x0, z1), (X0, Z1), (X1, Z1)), ((x0, z1), (x0, z0), (X0, Z0), (X0, Z1)))]
    shell_(sides(x0, x1, z0, z1, y0, y1, 1) + rim)      # dış kabuk ve kenar: tek ada
    shell_(sides(X0, X1, Z0, Z1, yb, y1, -1))           # iç astar: ayrı ada


def tag1(g, c, normal, up, w, h, col=0xA8AAA6, cls=BRIGHT):
    """Künye: levha düzey 1 (düzey 2'de orta görünüşte silinince altındaki AO izi kara leke kalıyordu), köşelerinde hafif
    perçinler (düzey 2; kitinkiler künye başına ~250 üçgen)."""
    tag(g, c, normal, up, w, h, col=col, cls=cls, rivets=False, lvl=1)
    with g.at(basis(c, normal, up)), g.lvl(2):
        for sx in (-1, 1):
            for sy in (-1, 1):
                rv(g, (sx * (w / 2 - 0.008), sy * (h / 2 - 0.008), 0.003), (0, 0, 1), 0.0035, col, cls)


def edge_band(g, pts, xa, xb, t, lvl=1, col=None, cls=PAINT):
    """Levha kenarının kıvrık flanşı: (z, y) çizgisi boyunca x'te xa..xb."""
    for (za, ya), (zb, yb) in zip(pts[:-1], pts[1:]):
        L = math.hypot(zb - za, yb - ya)
        if L < 1e-4:
            continue
        phi = math.atan2(yb - ya, zb - za)
        box(g, ((xa + xb) / 2, (ya + yb) / 2, (za + zb) / 2), (abs(xb - xa), t, L + t), col, cls, M=Rx(-phi), bev=0.003, lvl=lvl)


def at_phi(R, ph):
    """Muylu ekseni çevresinde açı (derece; 0 arka, 90 üst, 180 ön, 270 alt) → (z, y) göreli."""
    p = math.radians(ph)
    return (-R * math.cos(p), R * math.sin(p))


def dial(g, c, normal, up, r, needle):
    """Pişirmede çizilecek kadran (parçanın ekseninde verilen nokta dünyaya çevrilir)."""
    g.dials.append((tuple(g.world(c)), tuple(g.wdir(normal)), tuple(g.wdir(up)), r, needle))


def build(g):
    base(g)
    yaw(g)
    pitch(g)
    recoil(g)


# ================================================================ taban (artı platform)
def deck_outline():
    """Orta güverte: kaide çevresinde daire, kol köklerinde dil; birleşim yuvarlatılmış (x, z)."""
    pts = []
    n = 144
    for k in range(n):
        a = 2 * math.pi * k / n
        r_c = 1.0
        b = (a + math.pi / 4) % (math.pi / 2) - math.pi / 4
        w, L = 0.33, 1.12
        if abs(math.tan(b)) * L <= w:
            r_r = L / math.cos(b)
        else:
            r_r = w / abs(math.sin(b))
        p = 10.0
        r = (r_c ** p + r_r ** p) ** (1 / p)
        pts.append((r * math.sin(a), r * math.cos(a)))
    return pts


DECK_PTS = deck_outline()


def jack76(g, z):
    """Kol ucunda vidalı kriko (ref 08, 15, 03): perçinli silindir kovan, üst flanş, delikli kare direk ve topuz, yan krank;
    altta dikdörtgen taban çerçevesi (köşebent kenar, kaburga, taşıma borusu), göbek ve vida."""
    with g.at(Tr(0, 0, z)):
        box(Drop(g, DOWN), (0, 0.008, 0), (0.40, 0.016, 0.34), bev=0.004)
        for sx in (-1, 1):
            box(g, (sx * 0.19, 0.035, 0), (0.02, 0.05, 0.34), bev=0.003)
        for sz in (-1, 1):
            box(g, (0, 0.035, sz * 0.16), (0.36, 0.05, 0.02), bev=0.003)
        with g.lvl(1):
            for a in range(4):
                with g.at(Ry(a * math.pi / 2 + math.pi / 4)):
                    hexa(g, [(-0.006, 0.016, 0.07), (0.006, 0.016, 0.07), (0.006, 0.07, 0.07), (-0.006, 0.07, 0.07),
                             (-0.006, 0.016, 0.21), (0.006, 0.016, 0.21), (0.006, 0.026, 0.21), (-0.006, 0.026, 0.21)])
            tube(g, [(-0.12, 0.05, 0.17), (-0.10, 0.08, 0.235), (0.10, 0.08, 0.235), (0.12, 0.05, 0.17)], 0.012, None, PAINT, n=8)
        cyl(g, (0, 0.04, 0), 0.075, 0.05, 'y', bev=0.008, n=24)
        cyl(g, (0, 0.075, 0), 0.042, 0.04, 'y', STEEL_C, STEEL, n=14, pat=P_THREAD)
        lathe(g, (0, 0, 0), 'y', [(0.0, 0.088), (0.128, 0.088), (0.128, 0.11), (0.115, 0.116), (0.115, 0.43), (0.135, 0.435),
                                  (0.135, 0.458), (0.07, 0.462), (0.0, 0.462)], n=32)
        box(g, (0, 0.62, 0), (0.07, 0.32, 0.06), bev=0.008)
        box(Drop(g, DOWN), (0, 0.474, 0), (0.11, 0.024, 0.10), bev=0.006)   # yaka: düzey 0 (yoksa uzak görünüşte kapakta kara iz)
        with g.lvl(1):
            for yy in (0.53, 0.62, 0.71):
                cyl(g, (0, yy, 0), 0.014, 0.062, 'z', BLACK_C, BLACK, n=10)
        sphere(g, (0, 0.80, 0), 0.036, n=14, m=7)
        cyl(g, (0, 0.775, 0), 0.026, 0.02, 'y', n=12)
        with g.lvl(1):
            cylp(g, (0.11, 0.40, 0), (0.20, 0.40, 0), 0.016, STEEL_C, STEEL, n=10)
            cyl(g, (0.13, 0.40, 0), 0.03, 0.03, 'x', n=14, bev=0.004)
            crank(g, (0.205, 0.40, 0), (1, 0, 0), 0.11, ang=1.3)
        with g.lvl(2):
            rv_line(g, (-0.116, 0.13, 0.0), (-0.116, 0.41, 0.0), 6, (-1, 0, 0), 0.007)
            for k in range(8):
                a = 2 * math.pi * k / 8 + 0.2
                rv(g, (0.12 * math.cos(a), 0.10, 0.12 * math.sin(a)), (math.cos(a), 0, math.sin(a)), 0.007)
                nut(g, (0.122 * math.cos(a + 0.4), 0.458, 0.122 * math.sin(a + 0.4)), (0, 1, 0), 0.014, washer=False)
            grease(g, (0.0, 0.44, -0.12), (0, 0, -1))


def spike(g, x, z):
    """Toprak kazığı: kolun yanındaki iki kulaktan geçen çelik çubuk, ezik başlı (balyozla çakılır)."""
    cylp(g, (x, -0.02, z), (x, 0.36, z), 0.016, STEEL_C, STEEL, n=8)
    lathe(g, (x, 0.36, z), 'y', [(0.0, 0.0), (0.03, 0.0), (0.034, 0.012), (0.026, 0.026), (0.0, 0.03)], STEEL_C, STEEL, n=12)
    s = 1 if x > 0 else -1
    for yy in (0.10, 0.24):
        box(g, (x - s * 0.02, yy, z), (0.06, 0.02, 0.05), bev=0.004)


def arm(g, k):
    """Kollardan biri (yerel +z dışa): daralan kutu kiriş, üst ve alt başlık levhaları, kaburgalar, perçinler; uçta geniş
    perçinli uç kutusu, kriko, kazıklar; yan kollarda kökte katlama menteşesi ve kilit, iki ters U tırabzan, tutamak; arka
    kolun ucunda yerde çeki oku (A çerçeve, halka)."""
    side = k in (1, 3)
    z0, z1, ze = 0.70, 2.36, 2.68
    w0, w1, b0, b1, top = 0.34, 0.26, 0.05, 0.08, 0.29

    def at(z):
        t = (z - z0) / (z1 - z0)
        return lerp(w0, w1, t), lerp(b0, b1, t)

    # Kiriş gövdesi üstten ve alttan açık: üstünü kökte güverte, dışta baklava sac, altını alt başlık levhası kapatır
    hexa(Drop(g, UP, DOWN), [(-w0 / 2, b0, z0), (w0 / 2, b0, z0), (w0 / 2, top, z0), (-w0 / 2, top, z0),
                             (-w1 / 2, b1, z1), (w1 / 2, b1, z1), (w1 / 2, top, z1), (-w1 / 2, top, z1)], bev=0.006)
    zt0 = 1.155 if side else 1.12      # yan kolda katlama çizgisinden (güvertenin dili ~1,15'e dek uzanır)
    wt = at(zt0)[0]
    hexa(Drop(g, DOWN), [(-wt / 2 - 0.02, top, zt0), (wt / 2 + 0.02, top, zt0), (wt / 2 + 0.02, top + 0.012, zt0), (-wt / 2 - 0.02, top + 0.012, zt0),
                         (-w1 / 2 - 0.02, top, z1), (w1 / 2 + 0.02, top, z1), (w1 / 2 + 0.02, top + 0.012, z1), (-w1 / 2 - 0.02, top + 0.012, z1)],
         bev=0.003, pat=P_TREAD)
    hexa(Drop(g, DOWN), [(-w0 / 2 - 0.02, b0 - 0.012, z0), (w0 / 2 + 0.02, b0 - 0.012, z0), (w0 / 2 + 0.02, b0, z0), (-w0 / 2 - 0.02, b0, z0),
             (-w1 / 2 - 0.02, b1 - 0.012, z1), (w1 / 2 + 0.02, b1 - 0.012, z1), (w1 / 2 + 0.02, b1, z1), (-w1 / 2 - 0.02, b1, z1)], bev=0.003)
    with g.lvl(1):
        zr = 1.30
        while zr < z1 - 0.1:
            w, b_ = at(zr)
            for sx in (-1, 1):
                box(g, (sx * (w / 2 + 0.008), (b_ + top) / 2, zr), (0.016, top - b_ - 0.01, 0.012), bev=0.002)
            zr += 0.36
    with g.lvl(2):
        zr = zt0 + 0.04
        while zr < z1 - 0.02:
            w, b_ = at(zr)
            for sx in (-1, 1):
                rv(g, (sx * (w / 2 + 0.008), top + 0.012, zr), (0, 1, 0), 0.0065)
                rv(g, (sx * (w / 2 + 0.002), b_ + 0.03, zr), (sx, 0, 0), 0.0065)
            zr += 0.09
    # Uç kutusu (ref 08, 15): geniş perçinli üst levha, yan levhalar
    boxr(Drop(g, UP), -0.21, 0.21, 0.07, 0.29, z1, ze, bev=0.008)
    boxr(Drop(g, DOWN), -0.225, 0.225, 0.29, 0.304, z1 - 0.01, ze + 0.005, bev=0.004)
    with g.lvl(2):
        for sx in (-1, 1):
            rv_line(g, (sx * 0.205, 0.304, z1 + 0.02), (sx * 0.205, 0.304, ze - 0.02), 5, (0, 1, 0), 0.007)
            rv_line(g, (sx * 0.21, 0.26, z1 + 0.03), (sx * 0.21, 0.26, ze - 0.03), 5, (sx, 0, 0), 0.0065)
        rv_line(g, (-0.16, 0.304, z1 + 0.012), (0.16, 0.304, z1 + 0.012), 6, (0, 1, 0), 0.007)
    jack76(g, JR)
    for sx in (-1, 1):
        spike(g, sx * 0.25, z1 + 0.06)
    if side:
        # Katlama menteşesi (kökte, üst kenarda), alt kilit cıvatası, ayrım çizgisi
        hinge(g, (0, top + 0.03, 1.15), (1, 0, 0), 0.032, 0.30, knuckles=5)
        w, b_ = at(1.15)
        with g.lvl(1):
            boxr(g, -w / 2 - 0.004, w / 2 + 0.004, b_ - 0.03, b_ + 0.02, 1.13, 1.17, bev=0.004)
            cylp(g, (-w / 2 - 0.03, b_ - 0.005, 1.15), (w / 2 + 0.03, b_ - 0.005, 1.15), 0.014, STEEL_C, STEEL, n=10)
            box(g, (0, (b_ + top) / 2, 1.15), (w + 0.006, top - b_ - 0.02, 0.006), 0x1E1F20, BLACK)
        with g.lvl(2):
            pin_chain(g, (w / 2 + 0.03, b_ - 0.005, 1.15), (1, 0, 0))
        # İki ters U tırabzan (kolun iki kenarında) ve yan tutamak boruları
        for sx in (-1, 1):
            xb = sx * 0.105
            za, zb = 1.90, 2.08
            sweep(g, [(xb, top + 0.012, za), (xb, top + 0.24, za + 0.01), (xb, top + 0.26, za + 0.04), (xb, top + 0.26, zb - 0.04),
                      (xb, top + 0.24, zb - 0.01), (xb, top + 0.012, zb)], [(-0.006, -0.017), (0.006, -0.017), (0.006, 0.017), (-0.006, 0.017)],
                  up=(1, 0, 0))
            with g.lvl(2):
                nut(g, (xb, top + 0.012, za + 0.025), (0, 1, 0), 0.014, washer=False)
                nut(g, (xb, top + 0.012, zb - 0.025), (0, 1, 0), 0.014, washer=False)
            with g.lvl(1):
                w, b_ = at(1.6)
                tube(g, [(sx * (w / 2 + 0.002), 0.20, 1.45), (sx * (w / 2 + 0.05), 0.20, 1.48), (sx * (w / 2 + 0.05), 0.20, 1.72),
                         (sx * (w / 2 + 0.002), 0.20, 1.75)], 0.013, None, PAINT, n=8)
        # Kilit levhası ve sürgü (ref 08)
        with g.lvl(1):
            w, b_ = at(2.2)
            box(g, (w / 2 + 0.006, 0.19, 2.2), (0.012, 0.12, 0.16), bev=0.003)
            cylp(g, (w / 2 + 0.012, 0.21, 2.12), (w / 2 + 0.012, 0.21, 2.30), 0.012, STEEL_C, STEEL, n=8)
            lever(g, (w / 2 + 0.03, 0.21, 2.24), (w / 2 + 0.06, 0.27, 2.24), 0.008, knob=0.014)
    if k == 2:
        # Çeki oku (A çerçeve; arka kolun ucunda menteşeli, yerde yatar), çeki halkası, ara çubuk
        lunette = Vector((0.0, 0.07, ze + 1.02))
        for sx in (-1, 1):
            p0 = Vector((sx * 0.17, 0.15, ze - 0.03))
            box(g, tuple(p0), (0.06, 0.09, 0.08), bev=0.01)
            cylp(g, (sx * 0.14, 0.15, ze - 0.03), (sx * 0.20, 0.15, ze - 0.03), 0.02, STEEL_C, STEEL, n=10)
            mid = p0.lerp(lunette, 0.82) + Vector((0, -0.04, 0))
            tube(g, [p0 + Vector((0, 0, 0.04)), mid, lunette + Vector((sx * 0.06, 0.0, -0.07))], 0.03, None, PAINT, n=12)
        cylp(g, (-0.115, 0.115, ze + 0.48), (0.115, 0.115, ze + 0.48), 0.018, None, PAINT, n=8)
        box(g, (0, 0.07, ze + 0.97), (0.16, 0.07, 0.12), bev=0.012)
        torus(g, (0, 0.07, ze + 1.08), 'y', 0.075, 0.022, n=24, m=8)
        with g.lvl(2):
            for sx in (-1, 1):
                nut(g, (sx * 0.20, 0.15, ze - 0.03), (sx, 0, 0), 0.022)
            nut(g, (0.0, 0.105, ze + 0.97), (0, 1, 0), 0.024)


def pedestal(g):
    """Kaide (ref 07, 13, 14, 09): güverteye cıvatalı flanş, hafif içbükey gövde, tepede eğik yüzlü bölmeli limb ve yatak
    halkası; arkada iki menteşe kulağı, önde iki kıskaç vidası, sağ önde tesviye el çarkı ve dişli kutusu, flanşta iki su
    terazisi, künye, kapak. Dönen kısmın sarkan parçaları (dengeleyici çatalları, kama) yüzünden flanşın üstündeki her şey alçak."""
    lathe(Drop(g, DOWN), (0, 0, 0), 'y', [(0.22, DECK), (0.33, DECK), (0.33, DECK + 0.03), (0.30, DECK + 0.034)], n=48)
    lathe(g, (0, 0, 0), 'y', [(0.30, DECK + 0.034), (0.288, DECK + 0.05), (0.27, 0.42), (0.245, 0.53), (0.228, 0.64), (0.22, 0.70),
                              (LIMB_R[0], 0.712), (LIMB_R[0], LIMB_Y[0]), (0.0, LIMB_Y[0])], n=48)
    lathe(g, (0, 0, 0), 'y', [(0.15, LIMB_Y[0]), (LIMB_R[0], LIMB_Y[0]), (LIMB_R[1], LIMB_Y[1]), (0.15, LIMB_Y[1])], LIMB, BRASS, n=64,
          closed=True)
    lathe(g, (0, 0, 0), 'y', [(0.10, LIMB_Y[1]), (0.145, LIMB_Y[1]), (0.145, TT[0] - 0.001), (0.10, TT[0] - 0.001)], STEEL_C, STEEL, n=32, closed=True)
    with g.lvl(1):
        torus(g, (0, DECK + 0.05, 0), 'y', 0.29, 0.008, n=48, m=5, pat=P_WELD)
        torus(g, (0, 0.706, 0), 'y', 0.219, 0.006, n=48, m=5)
    with g.lvl(2):
        nut_ring(g, (0, DECK + 0.03, 0), 'y', 0.315, 16, 0.02, a0=math.pi / 16)
        # Limb çizgileri (eğik yüzde; her 5°, her 30°'de uzun)
        beta = math.atan2(LIMB_R[0] - LIMB_R[1], LIMB_Y[1] - LIMB_Y[0])
        for i in range(72):
            a = 2 * math.pi * i / 72
            L = 0.024 if i % 6 == 0 else 0.012
            yc = LIMB_Y[1] - 0.004 - L / 2 * math.cos(beta)
            rc = LIMB_R[0] - (LIMB_R[0] - LIMB_R[1]) * (yc - LIMB_Y[0]) / (LIMB_Y[1] - LIMB_Y[0]) + 0.0006
            box(g, (rc * math.sin(a), yc, rc * math.cos(a)), (0.0025, L, 0.002), INKC, BLACK, M=Ry(a) @ Rx(-beta))
    # Muayene kapağı (sağ arkada, alçakta) ve künye (sağda). Gövdeye yatık ince parçalar düzey 0/1: düzey 2 orta görünüşte
    # silinince altındaki AO izi kara leke kalıyordu; kapağın arka yüzü yok (seyreltmede ters dönmesin)
    with g.at(Ry(math.radians(-110))):
        with g.at(Tr(0, 0.385, 0.286) @ Rx(-0.17)):
            box(Drop(g, (0, 0, -1)), (0, 0, 0.004), (0.12, 0.065, 0.008), bev=0.003)
            with g.lvl(2):
                for sx in (-1, 1):
                    for sy in (-1, 1):
                        nut(g, (sx * 0.048, sy * 0.022, 0.008), (0, 0, 1), 0.011, washer=False)
    with g.lvl(1):
        with g.at(Ry(math.radians(-80))):
            with g.at(Tr(0, 0.56, 0.2485) @ Rx(-0.15)):
                tag1(g, (0, 0, 0.0), (0, 0, 1), (0, 1, 0), 0.12, 0.06, col=0x3A3426, cls=BLACK)
    # Arkada menteşe kulakları (kaide platforma menteşeli), önde kıskaç vidaları
    for a_deg, hinge_ in ((150, True), (210, True), (35, False), (-35, False)):
        with g.at(Ry(math.radians(a_deg))):
            if hinge_:
                for dx in (-0.045, 0.045):
                    plate(g, [(0.29, DECK), (0.375, DECK), (0.375, 0.352), (0.35, 0.37), (0.31, 0.362), (0.29, 0.346)], [], dx - 0.012, dx + 0.012,
                          'zy', bev=0.004)
                cylp(g, (-0.062, 0.345, 0.345), (0.062, 0.345, 0.345), 0.013, STEEL_C, STEEL, n=10)
                with g.lvl(2):
                    nut(g, (0.057, 0.345, 0.345), (1, 0, 0), 0.016)
            else:
                box(g, (0, DECK + 0.02, 0.345), (0.08, 0.04, 0.06), bev=0.008)
                cylp(g, (0, DECK + 0.02, 0.345), (0, 0.372, 0.345), 0.014, STEEL_C, STEEL, n=10, pat=P_THREAD)
                with g.lvl(1):
                    nut(g, (0, DECK + 0.04, 0.345), (0, 1, 0), 0.03, col=STEEL_C, cls=STEEL, washer=False, lvl=1)
                    cylp(g, (-0.04, 0.364, 0.345), (0.04, 0.364, 0.345), 0.007, STEEL_C, STEEL, n=6)
    # Tesviye el çarkı (sağ önde, flanşın kenarında) ve dişli kutusu
    with g.at(Ry(math.radians(-55))):
        box(g, (0, 0.355, 0.305), (0.07, 0.05, 0.05), None, PAINT, bev=0.008)
        cylp(g, (0, 0.355, 0.33), (0, 0.355, 0.346), 0.009, STEEL_C, STEEL, n=8)
        handwheel(g, (0, 0.355, 0.35), (0, 0, 1), 0.03, spokes=3, rim=0.006, handle=False)
        with g.lvl(2):
            for sx in (-1, 1):
                nut(g, (sx * 0.024, 0.372, 0.33), (0, 0, 1), 0.009, washer=False)
    # Su terazileri (flanşta: önde ve solda)
    with g.lvl(1):
        for a_deg in (0, 90):
            with g.at(Ry(math.radians(a_deg))):
                box(g, (0, DECK + 0.042, 0.316), (0.05, 0.016, 0.026), bev=0.003)
                cylp(g, (-0.022, DECK + 0.057, 0.316), (0.022, DECK + 0.057, 0.316), 0.007, BRASS_C, BRASS, n=10)
                box(g, (0, DECK + 0.0645, 0.316), (0.018, 0.002, 0.006), 0x6E9A6A, GLASS)


def base(g):
    with g.part('base'):
        # Orta gövde (sekizgen kutu), güverte ve kenar eteği
        R8 = 0.78 / math.cos(math.pi / 8)
        octo = [(R8 * math.cos(math.pi / 8 + k * math.pi / 4), R8 * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)]
        prism(Drop(g, UP), octo, 0.05, DECK - 0.012, 'xz', bev=0.01)
        plate(Drop(g, DOWN), DECK_PTS, [], DECK - 0.012, DECK, 'xz', bev=0.004, pat=P_TREAD)
        band(g, DECK_PTS, DECK - 0.06, DECK - 0.012)
        with g.lvl(2):
            for k in range(0, 144, 4):
                p = DECK_PTS[k]
                rv(g, (p[0] * 0.975, DECK, p[1] * 0.975), (0, 1, 0), 0.006)
            for k in range(4):
                a = math.pi / 4 + k * math.pi / 2
                for r in (0.47, 0.85):
                    nut(g, (r * math.sin(a), DECK, r * math.cos(a)), (0, 1, 0), 0.02, washer=False)
        pedestal(g)
        for k in range(4):
            with g.at(Ry(k * math.pi / 2)):
                arm(g, k)
        # Veri prizi kutusu (sağ kolun yanında) ve yerde komuta aletine giden kablo
        with g.at(Tr(-1.30, 0.0, -0.21)):
            box(g, (0, 0.20, 0.0), (0.16, 0.16, 0.10), None, PAINT, bev=0.012)
            with g.lvl(1):
                cyl(g, (0, 0.20, -0.06), 0.04, 0.03, 'z', D, STEEL, n=16, bev=0.003)
                cylp(g, (0, 0.20, -0.075), (0, 0.20, -0.12), 0.032, BLACK_C, RUBBER, n=14)
                hinge(g, (0, 0.285, 0.0), (1, 0, 0), 0.007, 0.12, knuckles=2)
            with g.lvl(1):
                tag1(g, (0, 0.26, -0.0505), (0, 0, -1), (0, 1, 0), 0.08, 0.025)
        with g.lvl(1):
            tube(g, [(-1.30, 0.20, -0.33), (-1.31, 0.13, -0.38), (-1.38, 0.025, -0.52), (-1.75, 0.022, -0.9), (-2.2, 0.022, -1.2),
                     (-2.9, 0.022, -1.45), (-3.6, 0.022, -1.4)], 0.022, BLACK_C, RUBBER, n=8)
        ammo(g)
        # Balyoz (kazıklar için): sağ ön çeyrekte yerde
        with g.lvl(1):
            with g.at(Tr(-1.15, 0.0, 1.35) @ Ry(0.6)):
                cylp(g, (0, 0.03, -0.45), (0, 0.03, 0.30), 0.017, WOOD_C, WOOD, n=8)
                box(g, (0, 0.05, 0.36), (0.09, 0.09, 0.17), STEEL_C, STEEL, bev=0.012)
        g.oil.append(((0.0, DECK, 0.0), 0.45))
        for k in range(4):
            a = k * math.pi / 2
            g.oil.append(((JR * math.sin(a), 0.46, JR * math.cos(a)), 0.1))


CABLE = [(-1.30, -0.33), (-1.38, -0.52), (-1.75, -0.9), (-2.2, -1.2), (-2.9, -1.45), (-3.6, -1.4)]


def _near_cable(px, pz, d):
    for (xa, za), (xb, zb) in zip(CABLE[:-1], CABLE[1:]):
        vx, vz = xb - xa, zb - za
        t = max(0.0, min(1.0, ((px - xa) * vx + (pz - za) * vz) / (vx * vx + vz * vz)))
        if math.hypot(px - xa - vx * t, pz - za - vz * t) < d:
            return True
    return False


def spent(g, p, yaw_, tilt=0.0):
    """Atılmış boş kovan (76,2 × 558 R): yan yatmış, ağzı açık."""
    with g.at(Tr(p[0], 0.05, p[1]) @ Ry(yaw_) @ Rx(0.017 + tilt)):
        prof = [(0.0, 0.0), (0.050, 0.0), (0.050, 0.009), (0.0435, 0.013), (0.0435, 0.02), (0.0425, 0.40), (0.0400, 0.46), (0.0398, 0.558),
                (0.0378, 0.558), (0.038, 0.46), (0.0405, 0.40), (0.0415, 0.04), (0.0, 0.04)]
        lathe(g, (0, 0, 0), 'z', prof, BRASS_C, BRASS, n=16)
        cyl(g, (0, 0, -0.001), 0.011, 0.003, 'z', COPPER_C, COPPER, n=10, lvl=2)


def crate76(g, c, s, ry=0.0):
    """Kapalı ahşap mermi sandığı (kitin crate'i gibi: kalaslar, çelik köşeler ve kuşaklar, ip tutamaklar, üstte kapak); gövdenin
    kapak altındaki üstü ve dibi ile kapağın altı yok (gizli yüz, bkz. Drop)."""
    sx, sy, sz = s
    with g.at(Tr(*c) @ Ry(ry)):
        box(Drop(g, UP, DOWN), (0, sy / 2, 0), (sx, sy, sz), WOOD_C, WOOD, bev=0.006, pat=P_PLANK)
        box(Drop(g, DOWN), (0, sy + 0.008, 0), (sx + 0.012, 0.016, sz + 0.012), WOOD_C, WOOD, bev=0.004, pat=P_PLANK)
        with g.lvl(1):
            for x in (-1, 1):
                for z in (-1, 1):
                    box(Drop(g, UP), (x * (sx / 2 - 0.01), sy / 2, z * (sz / 2 - 0.01)), (0.028, sy * 0.98, 0.028), STEEL_C, STEEL, bev=0.003)
            for z in (-1, 1):
                for yy in (0.25, 0.78):
                    box(g, (0, sy * yy, z * (sz / 2 + 0.003)), (sx, 0.03, 0.006), STEEL_C, STEEL)
            for x in (-1, 1):
                tube(g, [(x * (sx / 2 + 0.005), sy * 0.6, -sz * 0.18), (x * (sx / 2 + 0.03), sy * 0.52, -sz * 0.1), (x * (sx / 2 + 0.03), sy * 0.52, sz * 0.1),
                         (x * (sx / 2 + 0.005), sy * 0.6, sz * 0.18)], 0.008, ROPE_C, ROPE, n=6, lvl=2)


def ammo(g):
    """Hazır mermi: iki kapalı sandık üst üste, kapağı yanında açık sandıkta iki fişek (76,2 mm, gri tahrip mermisi, siyah T-5
    tapası, pirinç kovan); arkada saçılmış boş kovanlar."""
    L, H, W = 1.0, 0.19, 0.30
    cx, cz, ry = 1.55, -1.45, 0.75
    crate76(g, (cx, 0.0, cz), (L, H, W), ry=ry)
    crate76(g, (cx + 0.02, H + 0.018, cz - 0.03), (L, H, W), ry=ry - 0.06)
    ox, oz, oy = 2.1, -0.75, 1.05
    with g.at(Tr(ox, 0.0, oz) @ Ry(oy)):
        t = 0.018
        open_box(g, -L / 2, L / 2, 0.0, H, -W / 2, W / 2, t, WOOD_C, WOOD, pat=P_PLANK)
        with g.lvl(1):
            for xx in (-0.30, 0.0, 0.30):
                box(g, (xx, t + 0.015, 0), (0.025, 0.03, W - 2 * t), WOOD_C, WOOD, bev=0.003)
        for i, zz in enumerate((-0.07, 0.07)):
            shell(g, (-0.46, t + 0.03 + 0.0466, zz), (1, 0, 0), 76.2, 0.558, 0.33, PROJ, neck=0.12, fuze_col=FUZE, n=18, lvl=0 if i == 0 else 1)
        with g.at(Tr(0.03, 0, -W - 0.07) @ Ry(0.05)):
            box(Drop(g, DOWN), (0, 0.009, 0), (L + 0.012, 0.018, W + 0.012), WOOD_C, WOOD, bev=0.004, pat=P_PLANK, lvl=1)
            with g.lvl(1):
                for xx in (-0.35, 0.35):
                    box(g, (xx, 0.024, 0), (0.05, 0.012, W), WOOD_C, WOOD, bev=0.002)
    # Boş kovanlar: her biri dip-ağız doğru parçası; kollara, sandıklara, kabloya ve birbirine değmez
    lid = (ox - 0.307, oz - 0.209)
    rnd = random.Random(76)
    placed, tries = [], 0
    while len(placed) < 13 and tries < 6000:
        tries += 1
        a = rnd.uniform(0.6 * math.pi, 1.5 * math.pi)
        r = rnd.uniform(1.2, 3.4)
        yw, tl = rnd.uniform(0, 2 * math.pi), rnd.uniform(-0.05, 0.05)
        px, pz = r * math.sin(a), r * math.cos(a)
        qx, qz = px + 0.56 * math.sin(yw), pz + 0.56 * math.cos(yw)
        pts = [(lerp(px, qx, t), lerp(pz, qz, t)) for t in (0.0, 0.2, 0.4, 0.6, 0.8, 1.0)]
        if any(abs(x) < 0.42 or abs(z) < 0.42 or math.hypot(x - cx, z - cz) < 0.78 or math.hypot(x - ox, z - oz) < 0.62
               or math.hypot(x - lid[0], z - lid[1]) < 0.6 or math.hypot(x + 1.3, z + 0.21) < 0.4 or _near_cable(x, z, 0.3)
               for x, z in pts):
            continue
        if any(min(math.hypot(x - u, z - v) for x, z in pts for u, v in q) < 0.14 for q in placed):
            continue
        with g.lvl(1):
            spent(g, (px, pz), yw, tl)
        placed.append(pts)


# ================================================================ dönen kısım (üst kundak)
def _cheek():
    """Yan levhanın çizgisi (z, y): önde dik kenar, öne inen üst kenar, muylu göbeği, öne inen arka kenar."""
    pts = [(0.20, TT[1]), (0.20, 1.11), (0.188, 1.165), (0.16, 1.205), (0.13, 1.225)]
    R = 0.115
    zb, yb = TZ + R * math.cos(math.radians(40)), TY + R * math.sin(math.radians(40))
    for t in (0.33, 0.66):
        pts.append((lerp(0.13, zb, t), lerp(1.225, yb, t)))
    for i in range(17):
        a = math.radians(40 + i * 240 / 16)
        pts.append((TZ + R * math.cos(a), TY + R * math.sin(a)))
    pts += [(-0.33, 1.34), (-0.28, 1.23), (-0.245, 1.10), (-0.215, 0.96), (-0.20, TT[1])]
    return pts


CHEEK = _cheek()
TRUN_HOLE = circle(TZ, TY, 0.074, n=24)
CHEEK_HOLES = [circle(-0.06, 1.09, 0.035, n=16), circle(0.08, 0.98, 0.022, n=12)]


def tt_outline():
    """Döner tabla (x, z): r 0,37 daire; arkada sütunların geçtiği iki oyuk ve ortada kamanın alt kulağı için geri çekilmiş dil."""
    R, xn, zn = TT_R, 0.182, -0.150
    zr = -math.sqrt(R * R - xn * xn)
    a_end = math.atan2(xn, zr)
    pts = []
    n = 44
    for k in range(n + 1):
        a = -a_end + 2 * a_end * k / n
        pts.append((R * math.sin(a), R * math.cos(a)))
    pts += [(xn, zn), (0.068, zn), (0.068, -0.32), (0.055, -0.32), (0.055, -0.28), (-0.055, -0.28), (-0.055, -0.32),
            (-0.068, -0.32), (-0.068, zn), (-xn, zn)]
    return pts


def cheek(g, s):
    """Yanak levhası: kenarlarda kıvrık flanş ve perçin sıraları, dipte cıvatalı köşebent, delikler; muylu yatağı (halka, ayrık
    kapak: önde ve arkada dik cıvatalı kulak, cıvatalar, gres)."""
    x0, x1 = s * CH0, s * CH1
    holes = [TRUN_HOLE] + CHEEK_HOLES + ([circle(PZ, PY, 0.021, n=12)] if s > 0 else [])
    plate(g, CHEEK, holes, min(x0, x1), max(x0, x1), 'zy', bev=0.004)
    with g.lvl(1):
        edge_band(g, CHEEK[4:8], x1, s * (CH1 + 0.035), 0.012)
        edge_band(g, CHEEK[0:5], x1, s * (CH1 + 0.03), 0.012)
        edge_band(g, CHEEK[-5:], x1, s * (CH1 + 0.03), 0.012)
        boxr(g, x1, s * (CH1 + 0.045), TT[1], TT[1] + 0.014, -0.195, 0.20, bev=0.003)
        for (zc, yc, r) in ((-0.06, 1.09, 0.035), (0.08, 0.98, 0.022)):
            torus(g, (x1 + s * 0.003, yc, zc), 'x', r + 0.006, 0.005, n=16, m=5)
    with g.lvl(2):
        # Üst kenarın altında yüzde iki perçin sırası (ref 07, h13a), ön ve arka kenar perçinleri, dip köşebent cıvataları
        (za, ya), (zb_, yb_) = CHEEK[4], CHEEK[7]
        L_ = math.hypot(zb_ - za, yb_ - ya)
        dz_, dy_ = (zb_ - za) / L_, (yb_ - ya) / L_
        nz_, ny_ = (-dy_, dz_) if dz_ < 0 else (dy_, -dz_)      # kenardan levhanın içine (aşağı)
        for off, n_, e0, e1 in ((0.028, 11, 0.02, 0.09), (0.062, 9, 0.05, 0.12)):
            p0 = (x1, ya + ny_ * off + dy_ * e0, za + nz_ * off + dz_ * e0)
            p1 = (x1, yb_ + ny_ * off - dy_ * e1, zb_ + nz_ * off - dz_ * e1)
            rv_line(g, p0, p1, n_, (s, 0, 0), 0.0075)
        rv_line(g, (x1, 0.87, 0.178), (x1, 1.09, 0.178), 6, (s, 0, 0), 0.0075)
        for (za_, ya_), (zb2, yb2) in zip(CHEEK[-5:-1], CHEEK[-4:]):
            for k in range(3):
                t = (k + 0.5) / 3
                yy, zz = lerp(ya_, yb2, t), lerp(za_, zb2, t) + 0.022
                if yy > 0.865:
                    rv(g, (x1, yy, zz), (s, 0, 0), 0.0075)
        nut_line(g, (s * (CH1 + 0.03), TT[1] + 0.014, -0.17), (s * (CH1 + 0.03), TT[1] + 0.014, 0.17), 6, (0, 1, 0), 0.018)
        # Yüzdeki cıvatalar; üstüne bir şey takılı olanlar yok (sol: boru ve alet kutusu; sağ: dişli kutusu ve kablo kelepçeleri)
        if s > 0:
            busy = lambda zz, yy: math.hypot(zz + 0.08, yy - 0.985) < 0.06 or (-0.18 < zz < -0.04 and 0.85 < yy < 0.96)
        else:
            busy = lambda zz, yy: ((-0.03 < zz < 0.19 and 0.845 < yy < 1.015) or math.hypot(zz + 0.105, yy - 0.975) < 0.035
                                   or math.hypot(zz + 0.127, yy - 0.905) < 0.035)
        for (zz, yy) in ((-0.12, 0.92), (-0.05, 0.92), (0.02, 0.92), (0.09, 0.92), (-0.09, 0.99), (0.0, 0.99), (0.11, 1.03)):
            if not busy(zz, yy):
                nut(g, (x1, yy, zz), (s, 0, 0), 0.02)
    # Muylu yatağı (halka, 5 cıvata; tepede kadran ibresi için boş), gres
    lathe(g, (s * 0.2875, TY, TZ), 'x', [(0.074, -0.0225), (0.125, -0.0225), (0.125, 0.0225), (0.074, 0.0225)], n=36, closed=True)
    with g.lvl(1):
        torus(g, (s * 0.2875, TY, TZ), 'x', 0.125, 0.005, n=36, m=5)
    # Ayrık kapak kulakları (ref 05: önde ve arkada, dik cıvatalı)
    for ph in (20.0, 200.0):
        zz, yy = at_phi(0.145, ph)
        with g.at(Tr(s * 0.2865, TY + yy, TZ + zz) @ Rx(math.radians(ph - 90))):
            box(g, (0, 0, 0), (0.037, 0.04, 0.05), bev=0.004)
            with g.lvl(1):
                cylp(g, (0, 0, -0.034), (0, 0, 0.034), 0.0075, STEEL_C, STEEL, n=8)
            with g.lvl(2):
                nut(g, (0, 0, 0.025), (0, 0, 1), 0.02, washer=True)
                nut(g, (0, 0, -0.025), (0, 0, -1), 0.02, washer=False)
    with g.lvl(2):
        for ph in (30, 150, 210, 270, 330):
            zz, yy = at_phi(0.112, ph)
            nut(g, (s * 0.31, TY + yy, TZ + zz), (s, 0, 0), 0.014, washer=False)
        zz, yy = at_phi(0.125, 60)
        grease(g, (s * 0.2875, TY + yy, TZ + zz), (0, 0.87, -0.5))


def eq_clevis(g, s):
    """Dengeleyici alt çatalı: döner tablanın arkasından sarkan iki levha (sütunun iki yanında), alt pim ve somun. Arka kenarı
    82°'de geri tepen kamanın önünde kalır."""
    za, ya = EQA[1], EQA[0]
    R = 0.045
    poly = [(-0.25, TT[0] + 0.004), (-0.25, 0.62), (-0.283, 0.48)]
    for i in range(12):
        a = math.radians(-25 - i * 155 / 11)
        poly.append((za + R * math.cos(a), ya + R * math.sin(a)))
    poly += [(-0.372, 0.52), (-0.32, TT[0] + 0.004)]
    for xa in (EQX - 0.069, EQX + 0.057):
        x0, x1 = s * xa, s * (xa + 0.012)
        plate(g, poly, [circle(za, ya, 0.018, n=12)], min(x0, x1), max(x0, x1), 'zy', bev=0.003)
    cylp(g, (s * (EQX - 0.069), ya, za), (s * (EQX + 0.072), ya, za), 0.017, STEEL_C, STEEL, n=12)
    with g.lvl(2):
        nut(g, (s * (EQX + 0.069), ya, za), (s, 0, 0), 0.026)
        grease(g, (s * (EQX + 0.069), ya + 0.07, za + 0.02), (s, 0, 0))


def handwheel_disc(g, c, axis, R, holes=5, col=None, lvl=None):
    """Oval delikli disk el çarkı (ref 04, 13): kalın jant, delikli gövde, göbek, döner tutamak."""
    rim = max(0.006, R * 0.11)
    with g.lvl(lvl or 0):
        with g.at(Tr(*c) @ frame(axis)):
            torus(g, (0, 0, 0), 'z', R - rim, rim, col, PAINT, n=32, m=8)
            outer = circle(0, 0, R - rim * 0.8, n=32)
            hs = []
            for k in range(holes):
                a = 2 * math.pi * k / holes
                cxh, cyh = (R * 0.52) * math.cos(a), (R * 0.52) * math.sin(a)
                ra, rt = R * 0.15, R * 0.10
                hs.append([(cxh + ra * math.cos(t) * math.cos(a) - rt * math.sin(t) * math.sin(a),
                            cyh + ra * math.cos(t) * math.sin(a) + rt * math.sin(t) * math.cos(a)) for t in
                           [2 * math.pi * j / 12 for j in range(12)]])
            plate(g, outer, hs, -0.005, 0.005, 'xy', col, PAINT, bev=0.002)
            cyl(g, (0, 0, 0.0), R * 0.2, 0.04, 'z', col, PAINT, n=14, bev=0.004)
            cyl(g, (0, 0, 0.026), R * 0.11, 0.016, 'z', STEEL_C, STEEL, n=10)
            hp = ((R - rim) * math.cos(0.5), (R - rim) * math.sin(0.5), 0.0)
            cylp(g, hp, (hp[0], hp[1], 0.03), 0.006, STEEL_C, STEEL, n=8)
            cylp(g, (hp[0], hp[1], 0.028), (hp[0], hp[1], 0.028 + R * 0.6), 0.012, BLACK_C, BLACK, n=10, r2=0.010)


def right_side(g):
    """Sağ (No.1 yön nişancısı): davul alıcı ve kablosu, dişli kutusu ve oval delikli dönüş çarkı, ayak dayanağı, dürbün
    kolonu ve açık yuva, iki disk çark, oturak, yatağın altında kol, azimut ibresi."""
    # Davul biçimli yön alıcısı (yanakta, cıvatalı flanş; ref 07, 13)
    zc, yc = 0.02, 1.20
    lathe(g, (-CH1 - 0.007, yc, zc), 'x', [(0.0, -0.007), (0.118, -0.007), (0.118, 0.007), (0.0, 0.007)], n=40)
    lathe(g, (-CH1 - 0.014, yc, zc), (-1, 0, 0), [(0.0, 0.0), (0.098, 0.0), (0.098, 0.09), (0.092, 0.10), (0.06, 0.104), (0.0, 0.104)], None, PAINT, n=36)
    with g.lvl(1):
        torus(g, (-CH1 - 0.014 - 0.09, yc, zc), 'x', 0.098, 0.005, None, PAINT, n=32, m=5)
        cyl(g, (-CH1 - 0.121, yc, zc), 0.05, 0.006, 'x', BLACK_C, BLACK, n=24)
        cyl(g, (-CH1 - 0.1245, yc, zc), 0.044, 0.002, 'x', DIAL_C, DIAL, n=24)
        dial(g, (-CH1 - 0.1258, yc, zc), (-1, 0, 0), (0, 1, 0), 0.042, 1.2)
        cylp(g, (-0.32, yc - 0.095, zc), (-0.32, yc - 0.125, zc), 0.018, None, PAINT, n=10)
    with g.lvl(2):
        nut_ring(g, (-CH1 - 0.014, yc, zc), (-1, 0, 0), 0.108, 10, 0.016)
        nut(g, (-0.32, yc - 0.125, zc), (0, -1, 0), 0.026, washer=False)
    # Alıcının kablosu: yanağın dış yüzünde geriye ve aşağı, iki kelepçeyle, dipteki köşebentte rakorla gövdeye
    with g.lvl(1):
        tube(g, [(-0.32, yc - 0.135, zc), (-0.31, 1.045, -0.03), (-0.29, 1.0, -0.09), (-0.29, 0.92, -0.125), (-0.29, 0.86, -0.13)], 0.011,
             BLACK_C, RUBBER, n=8)
        box(g, (-0.29, 0.85, -0.13), (0.03, 0.022, 0.04), None, PAINT, bev=0.003)
        for (yy, zz) in ((0.975, -0.105), (0.905, -0.127)):
            boxr(g, -0.304, -CH1, yy - 0.007, yy + 0.007, zz - 0.016, zz + 0.016, None, PAINT, bev=0.002)
    # Dişli kutusu (dönüş): yanağın sağ ön altında, dönüş çarkının mili eğik
    box(g, (-0.335, 0.93, 0.08), (0.14, 0.15, 0.20), None, PAINT, bev=0.015)
    with g.lvl(1):
        box(g, (-0.335, 1.012, 0.08), (0.12, 0.016, 0.17), None, PAINT, bev=0.004)
    with g.lvl(2):
        for (zz, yy) in ((0.0, 0.88), (0.16, 0.88), (0.0, 0.98), (0.16, 0.98)):
            nut(g, (-0.405, yy, zz), (-1, 0, 0), 0.012, washer=False)
    tag1(g, (-0.4055, 0.93, 0.08), (-1, 0, 0), (0, 1, 0), 0.07, 0.035)
    ax = Vector((-0.55, 0.62, -0.56)).normalized()
    hw = Vector((-0.50, 0.98, 0.02)) + ax * 0.10
    cylp(g, (-0.43, 0.95, 0.05), tuple(hw - ax * 0.03), 0.02, STEEL_C, STEEL, n=10)
    cyl(g, (-0.445, 0.958, 0.048), 0.035, 0.05, tuple(ax), None, PAINT, n=14, bev=0.004)
    handwheel_disc(g, tuple(hw), tuple(ax), 0.115, holes=5)
    # Ayak dayanağı (katlanır bükük boru, ucu tapalı; ref 07, 13)
    hinge(g, (-0.405, 0.87, 0.17), (0, 0, 1), 0.016, 0.06, knuckles=2)
    tube(g, [(-0.41, 0.87, 0.17), (-0.50, 0.83, 0.18), (-0.60, 0.72, 0.19), (-0.64, 0.55, 0.20), (-0.645, 0.46, 0.21),
             (-0.65, 0.425, 0.25), (-0.67, 0.42, 0.34), (-0.70, 0.42, 0.44)], 0.017, None, PAINT, n=10)
    cylp(g, (-0.698, 0.42, 0.435), (-0.705, 0.42, 0.47), 0.022, None, PAINT, n=12, bev=0.004)
    # Nişan dürbünü kolonu: dişli kutusunun üstündeki dirsekte (köşe levhası), üstte açık yuva ve dürbün (ref 07, 13)
    xk, zk = -0.40, 0.275
    boxr(g, -0.47, -0.30, 1.045, 1.075, 0.16, 0.34, bev=0.005)
    boxr(g, -0.40, -0.31, 1.0, 1.046, 0.16, 0.175, bev=0.003)
    with g.lvl(1):
        plate(g, [(0.175, 1.0), (0.30, 1.046), (0.175, 1.046)], [], -0.33, -0.32, 'zy')
    lathe(g, (xk, 0, zk), 'y', [(0.0, 1.075), (0.058, 1.075), (0.058, 1.09), (0.036, 1.10), (0.034, 1.30), (0.045, 1.305), (0.045, 1.33),
                                (0.0, 1.33)], None, PAINT, n=24)
    with g.lvl(2):
        nut_ring(g, (xk, 1.09, zk), 'y', 0.048, 4, 0.012, a0=math.pi / 4)
    # Açık yuva (dışa açık C kelepçeler) ve dürbün
    boxr(g, xk - 0.03, xk + 0.03, 1.33, 1.36, zk - 0.13, zk + 0.13, None, PAINT, bev=0.006)
    for dz in (-0.10, 0.10):
        boxr(g, xk - 0.012, xk + 0.012, 1.355, 1.375, zk + dz - 0.015, zk + dz + 0.015, None, PAINT)
        with g.at(Tr(xk - 0.04, 1.39, zk + dz)):
            lathe(g, (0, 0, 0), (0, 0, 1), [(0.031, -0.02), (0.045, -0.02), (0.045, 0.02), (0.031, 0.02)], None, PAINT, n=12, closed=True,
                  a0=math.radians(-120), a1=math.radians(150))
        with g.lvl(1):
            cylp(g, (xk + 0.006, 1.39, zk + dz + 0.03), (xk + 0.006, 1.39, zk + dz + 0.05), 0.008, STEEL_C, STEEL, n=8)
    with g.lvl(1):
        scope(g, (xk - 0.04, 1.39, zk - 0.20), (xk - 0.04, 1.39, zk + 0.19), 0.029)
        cyl(g, (xk - 0.04, 1.39, zk + 0.22), 0.036, 0.05, 'z', BLACK_C, BLACK, n=16)
        cylp(g, (xk - 0.04, 1.42, zk - 0.04), (xk - 0.04, 1.44, zk - 0.04), 0.012, BLACK_C, BLACK, n=10, pat=P_KNURL)
    # Küçük dişli kutusu kolonun önünde, iki disk çark (yer açısı, yan öndelik; ref 07, 09)
    box(g, (-0.42, 1.16, 0.33), (0.10, 0.10, 0.08), None, PAINT, bev=0.012)
    cylp(g, (-0.47, 1.16, 0.33), (-0.50, 1.16, 0.33), 0.012, STEEL_C, STEEL, n=8)
    with g.lvl(1):
        handwheel_disc(g, (-0.505, 1.16, 0.33), (-1, 0, 0), 0.062, holes=4)
        cylp(g, (-0.42, 1.14, 0.37), (-0.42, 1.14, 0.39), 0.011, STEEL_C, STEEL, n=8)
        handwheel_disc(g, (-0.42, 1.14, 0.395), (0, 0, 1), 0.05, holes=4)
        lever(g, (-0.42, 1.21, 0.31), (-0.45, 1.27, 0.29), 0.008, knob=0.014)
    tag1(g, (-0.4705, 1.19, 0.33), (-1, 0, 0), (0, 1, 0), 0.05, 0.03)
    # Yatağın altında, yanağın arka kenarına yakın yuvarlak uçlu kol (ref 05, 04)
    cylp(g, (-CH1, 1.36, -0.30), (-0.292, 1.36, -0.30), 0.02, None, PAINT, n=12)
    p0, p1 = Vector((-0.29, 1.36, -0.30)), Vector((-0.35, 1.08, -0.33))
    sweep(g, [tuple(p0), tuple(p0.lerp(p1, 0.5) + Vector((-0.01, 0, 0))), tuple(p1)],
          [(-0.009, -0.014), (0.009, -0.014), (0.009, 0.014), (-0.009, 0.014)], up=(1, 0, 0))
    uL = (p1 - p0).normalized()
    cylp(g, tuple(p1 - uL * 0.004), tuple(p1 + uL * 0.010), 0.03, None, PAINT, n=16, bev=0.003)
    with g.lvl(2):
        nut(g, (-0.292, 1.36, -0.30), (-1, 0, 0), 0.018, washer=False)
    # Oturak: vidalı direk, yuva borusu, makaralı ayak; iki kol (çatala ve tablanın altına)
    sx_, sz_ = -0.52, -0.22
    seat(g, (sx_, 0.76, sz_), yaw=0.15, w=0.40, d=0.33)
    cylp(g, (sx_, 0.745, sz_), (sx_, 0.63, sz_), 0.02, STEEL_C, STEEL, n=10, pat=P_THREAD)
    cylp(g, (sx_, 0.64, sz_), (sx_, 0.44, sz_), 0.03, None, PAINT, n=12)
    with g.lvl(1):
        nut(g, (sx_, 0.64, sz_), (0, 1, 0), 0.05, col=STEEL_C, cls=STEEL, lvl=1)
        lever(g, (sx_ + 0.03, 0.60, sz_), (sx_ + 0.09, 0.60, sz_ - 0.03), 0.007, knob=0.013)
    with g.at(Tr(sx_, 0.0, sz_) @ Ry(math.atan2(sx_, sz_))):
        for dz in (-0.03, 0.03):
            box(g, (0, 0.40, dz), (0.07, 0.09, 0.01), bev=0.003)
        boxr(g, -0.04, 0.04, 0.44, 0.452, -0.036, 0.036, bev=0.003)
        cyl(g, (0, 0.354, 0), 0.04, 0.04, 'z', D, STEEL, n=16, bev=0.004)
        cylp(g, (0, 0.354, -0.04), (0, 0.354, 0.04), 0.009, STEEL_C, STEEL, n=8)
    tube(g, [(sx_ + 0.02, 0.53, sz_ - 0.02), (-0.35, 0.57, -0.27), (-EQX - 0.069, 0.60, -0.29)], 0.02, None, PAINT, n=10)
    tube(g, [(sx_ + 0.02, 0.63, sz_ + 0.01), (-0.40, 0.71, -0.15), (-0.28, 0.765, -0.11)], 0.018, None, PAINT, n=10)
    with g.lvl(1):
        box(g, (-0.28, 0.768, -0.11), (0.06, 0.008, 0.06), bev=0.002)
    # Azimut ibresi (limbin önünde, tablanın altından sarkan levhada tamburlu sürgü; ref 14)
    with g.at(Ry(math.radians(-40))):
        box(g, (0, 0.753, 0.241), (0.034, 0.038, 0.008), bev=0.002)
        with g.lvl(1):
            cylp(g, (-0.026, 0.738, 0.226), (0.026, 0.738, 0.226), 0.009, BLACK_C, BLACK, n=14)
            cylp(g, (0.026, 0.738, 0.226), (0.034, 0.738, 0.226), 0.005, COPPER_C, COPPER, n=8)
            box(g, (0, 0.738, 0.2365), (0.008, 0.008, 0.009), bev=0.001)
        with g.lvl(2):
            box(g, (0, 0.749, 0.2135), (0.003, 0.014, 0.004), DIAL_C, DIAL, M=Rx(-0.36))


def left_side(g):
    """Sol (No.4 yükseliş nişancısı): yükseliş dişli kutusu (pinyon milinin ucunda), eğik mil kovanı, 5 kollu el çarkı;
    yanaktaki dirsekte dik direkli yatay halka çark ve kavisli destek kolu; açık alet kutusu; yana uzanan kapaklı boru;
    muylu yatağında kadran ibresi."""
    lathe(g, (CH1, PY, PZ), 'x', [(0.0, 0.0), (0.095, 0.0), (0.095, 0.075), (0.085, 0.09), (0.04, 0.095), (0.0, 0.095)], None, PAINT, n=32)
    with g.lvl(1):
        torus(g, (CH1 + 0.075, PY, PZ), 'x', 0.093, 0.006, None, PAINT, n=32, m=5)
        cyl(g, (CH1 + 0.10, PY, PZ), 0.028, 0.02, 'x', STEEL_C, STEEL, n=12)
    with g.lvl(2):
        nut_ring(g, (CH1 + 0.075, PY, PZ), (1, 0, 0), 0.075, 8, 0.012, a0=0.2)
    wc = Vector((0.47, 0.96, 0.26))
    cylp(g, (0.335, PY - 0.06, PZ + 0.04), (0.35, 0.97, 0.215), 0.035, None, PAINT, n=14)
    box(g, (0.37, 0.96, 0.235), (0.08, 0.09, 0.09), None, PAINT, bev=0.012)
    cylp(g, (0.41, 0.96, 0.26), (0.455, 0.96, 0.26), 0.018, STEEL_C, STEEL, n=10)
    handwheel(g, tuple(wc), (1, 0, 0), 0.17, spokes=5, rim=0.016)
    with g.lvl(2):
        for (yy, zz) in ((0.925, 0.20), (0.995, 0.20), (0.925, 0.27), (0.995, 0.27)):
            nut(g, (0.41, yy, zz), (1, 0, 0), 0.011, washer=False)
    # Dik direkli yatay halka çark (ref 01, h01a, 06): yanaktaki dirseğe oturan direk, jant siyah; önde kavisli kol jantın
    # önüne. Çark, dengeleyici sütunun üst çatalının taradığı yerin dışında kalacak kadar dışarıda (iç kenarı x ≥ 0,2).
    rx, rz, rR = 0.42, 0.13, 0.22
    boxr(g, CH1 - 0.002, rx + 0.03, 1.14, 1.175, rz - 0.03, rz + 0.03, bev=0.006)
    plate(g, [(rz - 0.03, 1.14), (rz + 0.03, 1.14), (rz + 0.03, 1.09), (rz - 0.03, 1.12)], [], CH1, CH1 + 0.012, 'zy', bev=0.002)
    with g.lvl(2):
        for xx in (0.30, 0.36):
            nut(g, (xx, 1.175, rz), (0, 1, 0), 0.014, washer=False)
    lathe(g, (rx, 0, rz), 'y', [(0.0, 1.175), (0.032, 1.175), (0.032, 1.195), (0.024, 1.205), (0.021, 1.36), (0.028, 1.37),
                                (0.028, 1.40), (0.0, 1.40)], n=16)
    handwheel(g, (rx, 1.40, rz), (0, 1, 0), rR, spokes=3, rim=0.012, dished=-0.03, rim_col=BLACK_C)
    ah = math.radians(25)
    tube(g, [(rx + 0.02, 1.175, rz + 0.03), (rx + 0.06, 1.24, rz + 0.12), (rx + 0.085, 1.31, rz + 0.18),
             (rx + rR * math.sin(ah), 1.36, rz + rR * math.cos(ah))], 0.012, None, PAINT, n=8)
    # Yana uzanan açık uçlu boru (ref 01, h01a; işlevi belirsiz): yanağın dibinde flanşla, dışa ve hafif öne
    b0, b1 = Vector((CH1 + 0.012, 0.875, -0.02)), Vector((0.43, 0.875, 0.03))
    cyl(g, (CH1 + 0.006, 0.875, -0.02), 0.03, 0.012, 'x', n=16, bev=0.002)
    lathe(g, (0, 0, 0), 'z', [(0.0215, -0.005), (0.0215, 0.13), (0.0235, 0.135), (0.0235, 0.168), (0.016, 0.168), (0.016, 0.14),
                              (0.0, 0.14)], n=14, M=Tr(*b0) @ frame(tuple((b1 - b0).normalized())))
    with g.lvl(2):
        for ph in (45, 135, 225, 315):
            a = math.radians(ph)
            nut(g, (CH1 + 0.012, 0.875 + 0.022 * math.sin(a), -0.02 + 0.022 * math.cos(a)), (1, 0, 0), 0.008, washer=False)
    # Açık alet kutusu (ref 01, h01a): döner tablanın kenarından kayışlarla sarkar, 5 kollu çarkın arkasında ve altında
    with g.lvl(1):
        bx0, bx1, by0, by1, bz0, bz1 = 0.385, 0.50, 0.585, 0.765, -0.16, 0.06
        open_box(g, bx0, bx1, by0, by1, bz0, bz1, 0.006)
        boxr(Drop(g, (-1, 0, 0)), bx1, bx1 + 0.004, by1 - 0.02, by1, bz0, bz1, bev=0.0015)     # dış duvarın üst kenarında kat
        for zz in (bz0 + 0.04, bz1 - 0.04):
            # Kayış: tabla eteğinin dış yüzünden dışa kıvrılıp kutunun iç duvarına iner
            xs = math.sqrt(0.365 ** 2 - zz ** 2) - 0.004
            sweep(g, [(xs, 0.762, zz), (0.383, 0.762, zz), (0.383, by1 - 0.06, zz)],
                  [(-0.004, -0.015), (0.004, -0.015), (0.004, 0.015), (-0.004, 0.015)], up=(0, 0, 1))
        with g.lvl(2):
            for zz in (bz0 + 0.04, bz1 - 0.04):
                rv(g, (0.391, 0.735, zz), (1, 0, 0), 0.006)
                rv(g, (0.391, by1 - 0.075, zz), (1, 0, 0), 0.006)
    # Kadran ibresi (sol muylu yatağının tepesinden muylu ucundaki bölmeli diskin kenarına)
    with g.lvl(1):
        boxr(g, 0.305, 0.334, TY + 0.106, TY + 0.118, TZ - 0.006, TZ + 0.006, BLACK_C, BLACK)
        boxr(g, 0.326, 0.334, TY + 0.088, TY + 0.11, TZ - 0.002, TZ + 0.002, BRIGHT_C, BRIGHT)


def yaw(g):
    with g.part('yaw'):
        # Döner tabla (oyuklu) ve etek (arkası açık)
        plate(g, tt_outline(), [], TT[0], TT[1], 'xz', bev=0.006)
        lathe(g, (0, 0, 0), 'y', [(0.345, 0.745), (0.365, 0.745), (0.365, TT[0] + 0.001), (0.345, TT[0] + 0.001)], n=48, closed=True,
              a0=math.radians(125), a1=math.radians(415))
        with g.lvl(2):
            for k in range(22):
                a = 2 * math.pi * (k + 0.5) / 22
                x_, z_ = 0.345 * math.sin(a), 0.345 * math.cos(a)
                if z_ < -0.13 and abs(x_) < 0.21:
                    continue
                nut(g, (x_, TT[1], z_), (0, 1, 0), 0.018, washer=False)
        # Gövde (yanaklar arasında): taban kutusu, ön levha, pinyon yatakları
        boxr(Drop(g, (1, 0, 0), (-1, 0, 0), DOWN), -CH0, CH0, TT[1], 0.97, -0.09, 0.20, bev=0.01)   # yanları yanak, dibi tabla altında
        boxr(Drop(g, (1, 0, 0), (-1, 0, 0)), -CH0, CH0, 0.97, 1.10, 0.185, 0.20, bev=0.004)
        with g.lvl(1):
            boxr(g, -CH0, CH0, 1.10, 1.12, 0.17, 0.205, bev=0.003)
            for s in (-1, 1):
                tube(g, [(s * (CH0 - 0.004), 0.975, 0.18), (s * (CH0 - 0.004), 1.09, 0.18)], 0.006, None, PAINT, n=6, pat=P_WELD)
        for s in (-1, 1):
            xa, xb = s * 0.045, s * 0.068
            plate(g, [(PZ - 0.06, 0.97), (PZ + 0.055, 0.97), (PZ + 0.055, PY)] + [(PZ + 0.055 * math.cos(math.radians(a)), PY + 0.055 * math.sin(math.radians(a)))
                                                                                  for a in range(20, 180, 20)] + [(PZ - 0.06, PY)],
                  [circle(PZ, PY, 0.021, n=12)], min(xa, xb), max(xa, xb), 'zy', bev=0.003)
        gear_ring(g, (0, PY, PZ), 'x', 0.044, 0.056, 11, 0.016, inner=0.02)
        cylp(g, (-0.075, PY, PZ), (CH1 + 0.10, PY, PZ), 0.02, STEEL_C, STEEL, n=12)
        with g.lvl(2):
            for s in (-1, 1):
                nut(g, (s * 0.068, PY + 0.045, PZ), (s, 0, 0), 0.012, washer=False)
            rv_line(g, (-0.22, 1.08, 0.2005), (0.22, 1.08, 0.2005), 9, (0, 0, 1), 0.0075)
            rv_line(g, (-0.22, 0.99, 0.2005), (0.22, 0.99, 0.2005), 9, (0, 0, 1), 0.0075)
            rv_line(g, (-0.22, 0.90, 0.2005), (0.22, 0.90, 0.2005), 9, (0, 0, 1), 0.0075)
        tag1(g, (0.0, 1.035, 0.2005), (0, 0, 1), (0, 1, 0), 0.12, 0.05)
        for s in (-1, 1):
            cheek(g, s)
            eq_clevis(g, s)
        right_side(g)
        left_side(g)
        g.oil.append(((0.0, PY, PZ), 0.1))
        g.oil.append(((0.0, TT[1], 0.0), 0.3))
    equilibrators(g)


def equilibrators(g):
    """İki itme tipi dengeleyici sütun (Traube 1946; ref 02, 04, 05, 07, h06a): gövde alttaki çatalda (la), çıplak mil üstte
    beşiğin altındaki çatala (lb); gövdenin tepesinde altıgen bilezik, milin üst ucunda başlık ve altıgen. Gövde iki kuşaklı,
    gres nipeli, künye."""
    for s in (-1, 1):
        A = Vector((s * EQX, EQA[0], EQA[1]))
        B = Vector((s * EQX, EQB[0], EQB[1]))
        la, lb, info = strut(g, tuple(A), tuple(B), 0.042, 0.028, eye=0.04, bands=2, n=20)
        u = (B - A).normalized()
        nrm = Vector((0, u.z, -u.y))
        with g.part(la):
            nut(g, tuple(A + u * (info['Lc'] - 0.036)), tuple(u), 0.09, h=0.024, washer=False, lvl=1)
            with g.lvl(2):
                grease(g, tuple(A + u * 0.12 + nrm * 0.042), tuple(nrm))
            tag(g, tuple(A + u * 0.40 + nrm * 0.0422), tuple(nrm), tuple(u), 0.02, 0.06, rivets=False, lvl=1)
        with g.part(lb):
            cylp(g, tuple(B - u * 0.022), tuple(B - u * 0.046), 0.034, None, PAINT, n=16, bev=0.003)
            nut(g, tuple(B - u * 0.046), tuple(-u), 0.064, h=0.009, washer=False, lvl=0)
        print(f'denge {s}: {info}')


# ================================================================ beşik (muylu ekseninde)
def cradle_band(g, z):
    """Geri getiriciyi saran ve fren gövdesine inen kelepçe: halka, namlunun dışından inen iki yan levha, ayak, cıvatalar."""
    torus(g, (0, 0.215, z), 'z', 0.079, 0.009, n=28, m=6)
    for sx in (-1, 1):
        hexa(g, [(sx * 0.078, 0.215, z - 0.02), (sx * 0.096, 0.215, z - 0.02), (sx * 0.096, 0.215, z + 0.02), (sx * 0.078, 0.215, z + 0.02),
                 (sx * 0.088, -0.10, z - 0.022), (sx * 0.102, -0.10, z - 0.022), (sx * 0.102, -0.10, z + 0.022), (sx * 0.088, -0.10, z + 0.022)],
             bev=0.003)
        boxr(g, sx * 0.077, sx * 0.102, -0.122, -0.10, z - 0.022, z + 0.022, bev=0.003)
    with g.lvl(2):
        for sx in (-1, 1):
            nut(g, (sx * 0.1015, -0.07, z), (sx, 0, 0), 0.016, washer=False)
            nut(g, (sx * 0.0965, 0.17, z), (sx, 0, 0), 0.014, washer=False)


def pitch(g):
    with g.part('pitch'):
        # Muylu bloğu: namlunun çevresinde kutu kovan (dört levha) ve ön bilezik; üstte geri getirici yatağı
        boxr(g, -0.13, 0.13, 0.095, 0.125, -0.295, 0.25, bev=0.008)
        boxr(g, -0.13, 0.13, -0.125, -0.095, -0.295, 0.25, bev=0.008)
        for s in (-1, 1):
            boxr(g, s * 0.097, s * 0.13, -0.095, 0.095, -0.295, 0.25, bev=0.006)
        plate(g, rrect(-0.13, -0.125, 0.13, 0.125, 0.02), [circle(0, 0, 0.096, n=32)], 0.25, 0.27, 'xy', bev=0.004)
        boxr(g, -0.05, 0.05, 0.12, 0.16, 0.0, 0.20, bev=0.006)
        with g.lvl(2):
            for s in (-1, 1):
                rv_line(g, (s * 0.13, 0.11, -0.265), (s * 0.13, 0.11, 0.22), 7, (s, 0, 0), 0.007)
                rv_line(g, (s * 0.13, -0.11, -0.265), (s * 0.13, -0.11, 0.22), 7, (s, 0, 0), 0.007)
            nut_ring(g, (0, 0, 0.27), 'z', 0.112, 8, 0.014, a0=math.pi / 8)
        # Muylu milleri; sağ uçta basamaklı kovan ve büyük somun, sol uçta bölmeli yükseliş diski ve kapak
        for s in (-1, 1):
            cylp(g, (s * 0.13, 0, 0), (s * 0.312, 0, 0), 0.068, STEEL_C, STEEL, n=28)
            cylp(g, (s * 0.13, 0, 0), (s * 0.20, 0, 0), 0.10, None, PAINT, n=28, bev=0.006)
        cylp(g, (-0.312, 0, 0), (-0.33, 0, 0), 0.085, None, PAINT, n=28, bev=0.004)
        nut(g, (-0.33, 0, 0), (-1, 0, 0), 0.10, h=0.04, washer=False, lvl=0)
        with g.lvl(2):
            nut_ring(g, (-0.33, 0, 0), (-1, 0, 0), 0.07, 6, 0.012, a0=0.3)
        cylp(g, (0.312, 0, 0), (0.322, 0, 0), 0.095, LIMB, BRASS, n=40)
        cylp(g, (0.322, 0, 0), (0.345, 0, 0), 0.06, None, PAINT, n=24, bev=0.004)
        with g.lvl(1):
            torus(g, (0.345, 0, 0), 'x', 0.045, 0.006, None, PAINT, n=24, m=5)
        with g.lvl(2):
            nut(g, (0.345, 0, 0), (1, 0, 0), 0.03, washer=False)
            for i in range(19):
                ph = 85 + 5 * i
                L = 0.018 if i % 2 == 0 else 0.010
                zz, yy = at_phi(0.092 - L / 2, ph)
                box(g, (0.3225, yy, zz), (0.002, L, 0.0025), INKC, BLACK, M=Rx(math.radians(ph) - math.radians(90)))
        # Fren gövdesi (omurga; namlunun altında, içinde hidrolik fren): kutu kiriş, ortada perçinli yan levhalarla 8 mm kalın
        # kuşak (ayrı levha olunca altındaki gizli yan yüz orta görünüşte kara şerit çıkarıyordu), ön kapak
        boxr(Drop(g, (0, 0, 1)), -0.08, 0.08, -0.225, KEEL_TOP, -0.295, 0.30, bev=0.012)
        boxr(g, -0.088, 0.088, -0.225, KEEL_TOP, 0.30, 1.40, bev=0.005)
        boxr(Drop(g, (0, 0, -1)), -0.08, 0.08, -0.225, KEEL_TOP, 1.40, 1.55, bev=0.012)
        with g.lvl(1):
            # Fren milinin girdiği salmastra (arka yüzde)
            lathe(g, (0, -0.155, 0), 'z', [(0.019, -0.302), (0.03, -0.302), (0.034, -0.299), (0.034, -0.294), (0.019, -0.294)], STEEL_C, STEEL,
                  n=16, closed=True)
        lathe(g, (0, -0.155, 0), 'z', [(0.0, 1.55), (0.06, 1.55), (0.062, 1.575), (0.05, 1.60), (0.0, 1.605)], n=24)
        with g.lvl(2):
            for s in (-1, 1):
                rv_line(g, (s * 0.088, -0.20, 0.33), (s * 0.088, -0.20, 1.37), 12, (s, 0, 0), 0.007)
                rv_line(g, (s * 0.088, -0.12, 0.33), (s * 0.088, -0.12, 1.37), 12, (s, 0, 0), 0.007)
            cylp(g, (0, -0.225, 1.45), (0, -0.245, 1.45), 0.014, BRASS_C, BRASS, n=6)
            cyl(g, (0, -0.25, 1.45), 0.018, 0.012, 'y', BRASS_C, BRASS, n=6)
        tag1(g, (-0.0805, -0.16, 0.22), (-1, 0, 0), (0, 1, 0), 0.1, 0.045)
        # Ön kılavuz (namluyu taşıyan bilezik, fren gövdesinin ucunda)
        lathe(g, (0, 0, 0), 'z', [(0.079, 1.46), (0.104, 1.46), (0.104, 1.56), (0.079, 1.56)], n=36, closed=True)
        boxr(g, -0.06, 0.06, -0.10, -0.086, 1.46, 1.56, bev=0.003)
        with g.lvl(1):
            torus(g, (0, 0, 1.562), 'z', 0.082, 0.004, 0x3A3530, LEATHER, n=32, m=5)
        with g.lvl(2):
            nut_ring(g, (0, 0, 1.56), 'z', 0.093, 8, 0.012, a0=0.2)
        # Geri getirici (namlunun üstünde): silindir, ön kubbe, arka kapak (milin geçtiği salmastra), kapaklı hava valfi
        cyl(g, (0, 0.215, 0.635), 0.072, 1.39, 'z', n=36)
        lathe(g, (0, 0.215, 0), 'z', [(0.072, 1.33), (0.068, 1.36), (0.05, 1.385), (0.0, 1.392)], n=36)
        lathe(g, (0, 0.215, 0), 'z', [(0.024, -0.085), (0.064, -0.085), (0.078, -0.075), (0.078, -0.045), (0.072, -0.045)], n=36)
        with g.lvl(1):
            torus(g, (0, 0.215, -0.086), 'z', 0.03, 0.006, STEEL_C, STEEL, n=16, m=5)
            cylp(g, (0, 0.275, -0.075), (0, 0.275, -0.10), 0.014, BRASS_C, BRASS, n=10)
            lathe(g, (0, 0.275, 0), 'z', [(0.0, -0.10), (0.019, -0.10), (0.019, -0.122), (0.0, -0.127)], STEEL_C, STEEL, n=12)
        with g.lvl(2):
            for k in range(8):
                a = 2 * math.pi * (k + 0.5) / 8
                if math.sin(a) > 0.8:
                    continue
                nut(g, (0.058 * math.cos(a), 0.215 + 0.058 * math.sin(a), -0.085), (0, 0, -1), 0.012, washer=False)
            stencil(g, (0.0, 0.287, 0.70), (0, 1, 0), (0, 0, 1), 0.3, 0.05, rows=1)
        for zb in (0.42, 1.12):
            cradle_band(g, zb)
        # Yükseliş yayı: dişli yay (dişler dışta), gövde levhası (hafifletme delikleri), arka boynuz, cıvatalı göbek levhaları
        a0, a1 = math.radians(222), math.radians(312)
        gear_sector(g, (0, 0, 0), (1, 0, 0), 0.53, 0.07, a0, a1, 38, 0.022, web=0.47)
        lathe(g, (0, 0, 0), (1, 0, 0), [(0.47, -0.035), (0.508, -0.035), (0.508, 0.035), (0.47, 0.035)], closed=True, n=3,
              a0=math.radians(312), a1=math.radians(318))
        horn = [at_phi(0.47, 318), at_phi(0.53, 318), at_phi(0.505, 328), at_phi(0.475, 323)]
        plate(g, horn, [], -0.03, 0.03, 'zy', bev=0.004)
        rim = [at_phi(0.48, 320 - (320 - 222) * k / 20) for k in range(21)]
        web = [(0.30, -0.215), (-0.33, -0.215)] + rim
        hole = ellipse(-0.02, -0.365, 0.16, 0.048, n=24)
        holes = [hole, circle(-0.27, -0.33, 0.025, n=12), circle(0.24, -0.33, 0.025, n=12)]
        plate(g, web, holes, -0.015, 0.015, 'zy', bev=0.003)
        with g.lvl(1):
            edge_band(g, hole + [hole[0]], -0.021, 0.021, 0.007)
        for s in (-1, 1):
            plate(g, [(-0.22, -0.215), (0.14, -0.215), (0.14, -0.27), (0.10, -0.30), (-0.18, -0.30), (-0.22, -0.27)], [], s * 0.015, s * 0.03,
                  'zy', bev=0.003)
        with g.lvl(2):
            for (zz, yy) in ((-0.17, -0.235), (-0.05, -0.235), (0.07, -0.235), (-0.15, -0.28), (-0.03, -0.28), (0.09, -0.28)):
                for s in (-1, 1):
                    nut(g, (s * 0.03, yy, zz), (s, 0, 0), 0.014, washer=False)
            for ph in (240.0, 270.0, 300.0):
                zz, yy = at_phi(0.455, ph)
                for s in (-1, 1):
                    rv(g, (s * 0.015, yy, zz), (s, 0, 0), 0.007)
        # Dengeleyici üst çatalları (fren gövdesinin altında, muylunun önünde)
        by, bz = EQB[0] - TY, EQB[1] - TZ
        for s in (-1, 1):
            boxr(g, s * 0.06, s * (EQX + 0.055), -0.24, -0.225, bz - 0.05, bz + 0.05, bev=0.003)
            for xa in (EQX - 0.05, EQX + 0.038):
                lug = [(bz - 0.04, -0.24), (bz + 0.04, -0.24), (bz + 0.035, by)]
                lug += [(bz + 0.035 * math.cos(math.radians(-a)), by + 0.035 * math.sin(math.radians(-a))) for a in range(20, 180, 20)]
                lug += [(bz - 0.035, by)]
                x0, x1 = s * xa, s * (xa + 0.012)
                plate(g, lug, [circle(bz, by, 0.0148, n=10)], min(x0, x1), max(x0, x1), 'zy', bev=0.003)
            cylp(g, (s * (EQX - 0.05), by, bz), (s * (EQX + 0.056), by, bz), 0.0145, STEEL_C, STEEL, n=10)
            with g.lvl(2):
                nut(g, (s * (EQX + 0.05), by, bz), (s, 0, 0), 0.022, washer=False)
        # Yükseliş ve tapa alıcıları (beşiğin solunda, muylu bloğuna cıvatalı; ref 01)
        dial_box(g, (0.21, 0.02, -0.215), (1, 0, 0), (0, 1, 0), 0.15, 0.20, 0.082, n=2, col=None, cls=PAINT, needles=[0.9, 2.1])
        with g.lvl(1):
            cylp(g, (0.17, -0.08, -0.215), (0.17, -0.11, -0.215), 0.012, BLACK_C, RUBBER, n=8)
        tag1(g, (0.21, -0.055, -0.215), (1, 0, 0), (0, 1, 0), 0.07, 0.03)
        # Geri tepme ölçeği (fren gövdesinin solunda, iki kelepçe arasında) ve sağda kılavuzlu çubuk
        with g.lvl(1):
            boxr(g, 0.088, 0.096, -0.118, -0.103, 0.46, 1.08, BRIGHT_C, BRIGHT)
            box(g, (0.1, -0.1105, 0.50), (0.008, 0.025, 0.02), STEEL_C, STEEL, bev=0.002)
            for zz in (0.55, 0.85):
                boxr(g, -0.108, -0.088, -0.125, -0.092, zz - 0.02, zz + 0.02, bev=0.003)
            cylp(g, (-0.098, -0.1085, 0.50), (-0.098, -0.1085, 0.95), 0.008, BRIGHT_C, BRIGHT, n=8)
        with g.lvl(2):
            for k in range(12):
                zz = 0.48 + k * 0.05
                box(g, (0.0965, -0.1105 + (0.003 if k % 2 else 0), zz), (0.002, 0.009 if k % 2 else 0.015, 0.002), INKC, BLACK)
            pin_chain(g, (-0.088, -0.17, 0.95), (-1, 0, 0))
        # Beşiğin solunda merdiven biçimli çift ray (ref 01, 03/c03a, 06; işlevi belirsiz): kelepçelere ve muylu bloğunun ön
        # levhasına dirseklerle bağlı iki boru, aralarında basamaklar
        with g.lvl(1):
            for xr in (0.12, 0.215):
                cylp(g, (xr, 0.105, 0.29), (xr, 0.105, 1.38), 0.009, None, PAINT, n=8)
                cyl(g, (xr, 0.105, 1.383), 0.011, 0.008, 'z', None, PAINT, n=8)
            for zr in (0.36, 0.62, 0.88, 1.24):
                cylp(g, (0.12, 0.105, zr), (0.215, 0.105, zr), 0.006, None, PAINT, n=6)
            for zr in (0.42, 1.12):
                boxr(g, 0.094, 0.122, 0.095, 0.115, zr - 0.016, zr + 0.016, bev=0.002)
            boxr(g, 0.11, 0.13, 0.095, 0.115, 0.27, 0.30, bev=0.002)
        g.oil.append(((0.0, 0.215, -0.08), 0.1))
        g.oil.append(((0.0, -0.16, 1.55), 0.09))
        g.oil.append(((0.0, 0.0, 1.56), 0.1))


# ================================================================ geri tepen kısım (muylu ekseninde)
def barrel_prof():
    """Namlu dış çizgisi (r, z): kama halkasının önünde kalın gövde, muylu bloğunda inceler, ağza doğru daralır, ağızda hafif
    şişkinlik; ağız freni yok."""
    return [(0.0, -0.31), (0.092, -0.31), (0.092, -0.22), (0.088, -0.20), (0.088, 0.18), (0.082, 0.21), (0.080, 0.30),
            (0.0745, 1.60), (0.0712, 2.50), (0.075, 2.505), (0.075, 2.56), (0.0675, 2.575), (0.059, 3.68), (0.0615, 3.73),
            (0.0615, 3.80), (0.0595, 3.83), (0.040, 3.83)]


def recoil(g):
    with g.part('recoil'):
        # Kama halkası: alt gövde, iki çene (aralarında U doldurma yuvası), kapalı dik sürgülü kama (koyu)
        boxr(g, -0.125, 0.125, -0.15, -0.02, -0.48, -0.305, bev=0.016)
        for s in (-1, 1):
            boxr(g, s * 0.052, s * 0.125, -0.025, 0.13, -0.48, -0.305, bev=0.014)
        boxr(g, -0.052, 0.052, 0.045, 0.13, -0.40, -0.305, bev=0.006)
        boxr(g, -0.052, 0.052, -0.148, 0.045, -0.472, -0.40, D, STEEL, bev=0.006)
        with g.lvl(1):
            lathe(g, (0, 0.045, 0), 'z', [(0.044, -0.48), (0.044, -0.40)], BRIGHT_C, BRIGHT, n=12, a0=math.radians(180), a1=math.radians(360))
            for s in (-1, 1):
                cyl(g, (s * 0.09, -0.12, -0.482), 0.014, 0.004, 'z', STEEL_C, STEEL, n=12)
                box(g, (s * 0.09, -0.12, -0.4845), (0.016, 0.003, 0.002), 0x1A1B1C, STEEL)
            cyl(g, (0.0, -0.13, -0.474), 0.016, 0.006, 'z', STEEL_C, STEEL, n=12)
            # Çenelerin işlenmiş arka yüzleri (boyasız, yağlı)
            for s in (-1, 1):
                boxr(g, s * 0.066, s * 0.111, -0.134, 0.116, -0.4815, -0.4798, BRIGHT_C, BRIGHT)
        # Üst kulak (silindir; geri getirici milinin ucu, ref 05) ve alt kulak (fren mili), miller
        boxr(g, -0.03, 0.03, 0.125, 0.19, -0.44, -0.345, bev=0.006)
        lathe(g, (0, 0.215, 0), 'z', [(0.0, -0.452), (0.036, -0.452), (0.045, -0.444), (0.045, -0.34), (0.036, -0.33), (0.0, -0.33)], n=24)
        boxr(g, -0.045, 0.045, -0.205, -0.15, -0.44, -0.33, bev=0.01)
        cylp(g, (0, 0.215, -0.34), (0, 0.215, 1.25), 0.02, BRIGHT_C, BRIGHT, n=12)
        cylp(g, (0, -0.155, -0.34), (0, -0.155, 1.25), 0.018, BRIGHT_C, BRIGHT, n=12)
        with g.lvl(1):
            nut(g, (0, 0.215, -0.452), (0, 0, -1), 0.032, col=STEEL_C, cls=STEEL, washer=False, lvl=1)
            nut(g, (0, -0.155, -0.44), (0, 0, -1), 0.034, col=STEEL_C, cls=STEEL, lvl=1)
        # Üstte iki yassı kol (ref 05); sağda dışa ve aşağı uzanan açma kolu (ref 04, 05); solda öne bakan ateşleme kolu
        with g.lvl(1):
            for s in (-1, 1):
                plate(g, [(-0.43, 0.13), (-0.40, 0.13), (-0.44, 0.205), (-0.462, 0.215), (-0.47, 0.20)], [], s * 0.07, s * 0.082, 'zy', STEEL_C, STEEL,
                      bev=0.003)
                cylp(g, (s * 0.062, 0.135, -0.415), (s * 0.09, 0.135, -0.415), 0.012, STEEL_C, STEEL, n=10)
            cyl(g, (-0.131, 0.0, -0.44), 0.03, 0.012, 'x', STEEL_C, STEEL, n=14)
            hexa(g, [(-0.131, -0.012, -0.452), (-0.131, -0.012, -0.428), (-0.131, 0.012, -0.428), (-0.131, 0.012, -0.452),
                     (-0.23, -0.15, -0.455), (-0.23, -0.15, -0.435), (-0.23, -0.13, -0.435), (-0.23, -0.13, -0.455)], STEEL_C, STEEL, bev=0.003)
            cylp(g, (-0.225, -0.14, -0.445), (-0.27, -0.14, -0.445), 0.012, BLACK_C, BLACK, n=10, r2=0.011)
            lever(g, (0.128, -0.06, -0.42), (0.133, -0.13, -0.38), 0.007, knob=0.012)
        with g.lvl(2):
            for s in (-1, 1):
                nut(g, (s * 0.125, 0.08, -0.36), (s, 0, 0), 0.014, washer=False)
                nut(g, (s * 0.125, -0.08, -0.36), (s, 0, 0), 0.014, washer=False)
            nut(g, (-0.137, 0.0, -0.44), (-1, 0, 0), 0.016, col=STEEL_C, cls=STEEL, washer=False)
            stencil(g, (0.1255, 0.0, -0.42), (1, 0, 0), (0, 1, 0), 0.08, 0.03, rows=2)
        # Namlu (dış çizgi, ek bileziği, ağızda şişkinlik) ve iç karanlık
        lathe(g, (0, 0, 0), 'z', barrel_prof(), n=40)
        lathe(g, (0, 0, 0), 'z', [(0.040, 3.83), (0.0381, 3.82), (0.0381, 3.45), (0.0, 3.45)], BRIGHT_C, BRIGHT, n=28)
        with g.lvl(2):
            stencil(g, (0.0, 0.08, 0.10), (0, 1, 0), (0, 0, 1), 0.1, 0.03, rows=1)
        g.oil.append(((0.0, 0.0, -0.36), 0.14))
