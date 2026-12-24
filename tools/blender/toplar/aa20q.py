# 2 cm Flakvierling 38 üçgen zemin platformunda (Lafettendreieck, Sd.Ah. 52 çıkarılmış), ateş duruşunda, kalkansız: ayrıntılı
# model (2026-12-23). Düzen TM E9-228'in (1943) ölçülü çiziminden (şekil 4: S/hava/cikti/aa20q/_kirp/f4_side.png, f4_top.png) ve
# numaralı fotoğraflarından (şekil 8, 9, 10, 11, 12, 13, 14, 15, 16, 24; S/hava/ref/aa20q ve ek/), müze fotoğrafları yalnız
# görünüş için; plan ve tahminler S/hava/cikti/aa20q/plan.md, rapor RAPOR.md.
#   - Alt şase (base): yuvarlatılmış üçgen sac kapak (Deckblech, ortada açıklık), altında kutu kirişler, arkada daralan kol
#     (Aufnahmearm, kılavuz pimi, taşıma pimi, kalkık çeki ucu), öne yana iki taşıyıcı (Träger: çerçeveli lastik yastık, çentik)
#     ucunda ve arkada üç tesviye krikosu (kaburgalı tabla, vida, kovan, T tutamak), dönen halkanın sabit dış bileziği ve azimut
#     ölçeği, 12 kelepçe ve emniyet sacları, sağ yanda kırmızı açı halkası (TM: tanıma için kırmızı), su terazisi, destekler,
#     kilit dilinin önündeki kaynaklı takozlar, kilit işaretleri, arka koldaki lafet sandığı.
#   - Üst şase (yaw): tekerlek biçimli mil diski, taban levhası (sağ kenarında siyah ibreli beyaz levha), iki dış duvar (büyük
#     yuvarlak açıklık, koruma halkası), duvarların üstünü kapatan kaput (yanlarında cıvatalı flanş, yükseliş durdurucusu), ön ve
#     arka duvar (çerçeveli açıklık ve menteşeli kapak), kayma sacı kutusu, kovan kutusu (kapağı yarı açık, kanatlı somun), yay
#     dengeleyici gövdesi, önde ters U koruma borusu; yanlarda ateşleme milleri ve yatakları, platform dirsekleri; arkada yükseliş
#     ve yatay dönüş mekanizmaları (dolu çanak el çarkları, el mandalları, kelepçe kolu, mil gövdesi), iki takometre dinamosu,
#     anahtar kutusu, akü kutusu (top numaraları), nişangâh taşıyıcısı (kol, göbek silindiri, tutma kolu, tutma gözü), nişancı
#     oturağı (oturak kolu, salıncak kolları, kol, kızak, dayak, dişli yay, kavisli arkalık), çıkarılır kapak sacı ve iki ayak
#     pedalı, arka koruma sacları; iki platform yarısı (çerçeve, ahşap çıtalar, menteşe, ayak dayanağı, sağ yarının arka taşıyıcı
#     dirseğinde kırmızı işaret), şarjör rafları (dışı açık tarak: dik yamuk levhalar, sekiz gözde ahşap oturak ve başlık, eğik
#     dip, eğik çubuk borusu, önde ağzı açık ikinci boru; altı şarjör), iki doldurucu oturağı.
#   - Beşik (pitch): iki beşik kapağı (cıvata çemberi, göbek, kovan ağızları; solda kilit pimleri, emniyet mandalı ve kumanda
#     çubuğunun yatağı, sağda krank kolu ve kilit), her yanda kızak taşıyan levha, perçinli kavisli kuşak (ceketlerin arka
#     bilezikleri), dört kızak ve geri tepme tamponları, dört 2 cm Flak 38 (sağdakiler kendi ekseninde ters: şarjörler dışta,
#     kovanlar içte; TM E9-228 par. 27c), dört 20'lik şarjör.
#   - Geri tepen kısım (recoil): dört namlu ve alev gizleyici. Geri tepme 85 mm (TM E9-228 n8), her yükselişte aynı.
#   - Kumanda çubuğu (Steuerstange, la0/lb0): gerçekte paralelkenarın dönmeden kayan kenarı. Kitte kayan parça yok: bağlantının
#     A ucu çubuğun kendi ekseninde 150 m uzakta, çubuk (lb0) B ile gider ve en çok 0,2° döner; la0 çubuğun içinde gizli küçük
#     takozdur (plan.md).
#   - Nişangâh kolu (lp0, Schwenkarm): taşıyıcı göbeğinde beşikle aynı açıyla döner; üstünde Flakvisier 40 başlığı (yağmur
#     kapağı, dürbün, düzeltme düğmeleri, baskı vidası, çeyrek daire kapağı, kablo).
# Boya RAL 7021 Dunkelgrau (A.H.M. 1940 Nr. 864, 31.7.1940'tan; oyunun Alman topları: structures.ts GUN_PAINT 'ger'). İşaretler
# yalnız belgeli olanlar (TM E9-228 n17, n19, n37, n48, n18/n21).
import os
import sys
import math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
from mathutils import Vector, Matrix  # noqa: E402
from toplar_kit import *  # noqa: E402,F401,F403
from _ek41q import *  # noqa: E402,F401,F403
import _ek41q as H  # noqa: E402

BOYA = 0x4A4F51        # RAL 7021 Dunkelgrau
PRIMER = 0x5C3A2E      # RAL 8012 kırmızı-kahve astar
WEAR = 0.8
DUST = 0x857D6D        # Orta Avrupa lös toprağının gri-kahve tozu (koyu tonu)
MUD = 0x55493A
RUST = 0x6B3B1F
PITCH = (0.0, 0.996, 0.0)          # muylu ekseni: yerden 996 mm, dönüş ekseninde (TM şekil 4)
GX, GY, MZ = 0.337, 0.14, 1.71     # namlu eksenleri 674 mm yanal, 280 mm dikey aralık; alev gizleyicinin ön yüzü
TIPS = [(GX, GY, MZ), (GX, -GY, MZ), (-GX, GY, MZ), (-GX, -GY, MZ)]   # sol üst, sol alt, sağ üst, sağ alt
TIP = TIPS[0]
ELEV = (-10.0, 100.0)              # TM E9-228
RECOIL = (0.085, 0.085)            # 85 mm (TM E9-228 n8); kısa geri tepme her yükselişte aynı
BEVEL = 0.006
SOOT = 0.001                       # tek uç isi kapalı: dört namlunun isi boya kancasında
LOD_TRIS = (18000, 3200)
D = 0x2E3133           # koyu çelik (mekanizma)
MAG = 0x232527         # siyah boyalı şarjör
WHITE = 0xD8D4C8       # beyaz levha (azimut göstergesi)
TY = PITCH[1]
CT = 0.196             # alt şasenin üstü (996 − 800 mm)
BP0, BP1 = 0.232, 0.247            # üst şase taban levhası
OX0, OX1 = 0.185, 0.197            # dış duvarlar |x|
OR = 0.355             # dış duvarın yarım dairesi, ön ve arka kenarı (z)
CV0, CV1 = 0.207, 0.226            # beşik kapağı |x| (dudak 0.231'e dek)
CVR = 0.31
PX, PYY, PZ = 0.03, 1.496, -1.03   # nişangâh kolunun göbeği: muylunun 500 mm üstü, 1.030 mm arkası (şekil 4)
ARM = (0.237, 0.424)               # paralelkenarın kolu (dy, dz): kumanda çubuğunun alt ucu B = muylu + ARM
RODX = 0.215                       # kumanda çubuğunun ekseni |x| (kaput flanşı 0.203'te, taşıyıcı levha 0.228'de)
WEB0, WEB1 = 0.228, 0.238          # beşik kapağının dışındaki taşıyıcı levha |x|


# ================================================================ yardımcılar
def offset_poly(poly, d):
    """Çokgeni d kadar içe (d > 0) kaydırır (köşe açıortayı boyunca)."""
    m = len(poly)
    area = sum(poly[i][0] * poly[(i + 1) % m][1] - poly[(i + 1) % m][0] * poly[i][1] for i in range(m))
    sgn = 1.0 if area > 0 else -1.0
    out = []
    for i in range(m):
        p0, p1, p2 = Vector((*poly[i - 1], 0)), Vector((*poly[i], 0)), Vector((*poly[(i + 1) % m], 0))
        e0, e1 = (p1 - p0).normalized(), (p2 - p1).normalized()
        n0 = Vector((-e0.y, e0.x, 0)) * sgn
        n1 = Vector((-e1.y, e1.x, 0)) * sgn
        b = (n0 + n1)
        if b.length < 1e-6:
            b = n0
        b.normalize()
        k = d / max(0.3, b.dot(n0))
        q = p1 + b * k
        out.append((q.x, q.y))
    return out


def along(poly, step, inset):
    """Kapalı çokgenin kenarları boyunca step aralıkla, içe inset kaydırılmış noktalar (x, z)."""
    inner = offset_poly(poly, inset)
    pts = []
    L = 0.0
    m = len(inner)
    segs = []
    for i in range(m):
        a, b = Vector(inner[i]), Vector(inner[(i + 1) % m])
        segs.append((a, b, (b - a).length))
        L += (b - a).length
    n = max(3, int(L / step))
    for k in range(n):
        s = L * k / n
        for (a, b, l) in segs:
            if s <= l:
                q = a.lerp(b, s / max(l, 1e-9))
                pts.append((q.x, q.y))
                break
            s -= l
    return pts


def sector_zy(R0, R1, f0, f1, n, cy=0.0, cz=0.0):
    """x ekseni çevresinde halka dilimi (z, y) çokgeni: yarıçap R0..R1, açı f0..f1 (0 arka, 90 üst, 180 ön)."""
    out = []
    for k in range(n + 1):
        y, z = phi_at(R1, f0 + (f1 - f0) * k / n, cy, cz)
        out.append((z, y))
    for k in range(n, -1, -1):
        y, z = phi_at(R0, f0 + (f1 - f0) * k / n, cy, cz)
        out.append((z, y))
    return out


def pan_seat(g, c, yaw=0.0, w=0.36, d=0.32, col=None, cls=PAINT, lvl=None):
    """Pres sac oturak çanağı (kıvrık kenarlı, deliksiz); c çanağın ortası."""
    with g.at(Tr(*c) @ Ry(yaw)):
        prof = [(0.0, -0.014), (w * 0.3, -0.012), (w * 0.43, -0.004), (w * 0.49, 0.014), (w * 0.53, 0.03), (w * 0.51, 0.036),
                (w * 0.47, 0.022), (w * 0.41, 0.004), (w * 0.28, -0.003), (0.0, -0.005)]
        lathe(g, (0, 0, 0), 'y', prof, col, cls, n=28, M=Sc(1, 1, d / w), lvl=lvl)


def dished_wheel(g, c, axis, R, dish=0.016, ka=0.0, lvl=None):
    """Dolu döküm çanak el çarkı: göbek, çanak gövde, tırtıllı kalın jant, dışa bakan döner topuz (ka: topuzun açısı)."""
    with g.at(Tr(*c) @ frame(axis)):
        prof = [(0.0, 0.036), (0.026, 0.036), (0.032, 0.030), (0.036, 0.014), (0.05, 0.006), (R * 0.7, -dish * 0.55), (R - 0.012, -dish),
                (R - 0.014, -dish - 0.012), (R * 0.7, -dish - 0.008), (0.05, -0.004), (0.04, -0.012), (0.0, -0.012)]
        lathe(g, (0, 0, 0), 'z', prof, n=36, lvl=lvl)
        torus(g, (0, 0, -dish - 0.004), 'z', R - 0.004, 0.0105, n=40, m=8, pat=P_KNURL, lvl=lvl)
        cyl(g, (0, 0, 0.040), 0.016, 0.008, 'z', STEEL_C, STEEL, n=10, lvl=lvl)
        kx, ky = R * 0.74 * math.cos(ka), R * 0.74 * math.sin(ka)
        z0 = -dish * 0.6
        cyl(g, (kx, ky, z0 + 0.012), 0.012, 0.016, 'z', n=10, lvl=lvl)
        cylp(g, (kx, ky, z0 + 0.016), (kx, ky, z0 + 0.034), 0.006, STEEL_C, STEEL, n=8, lvl=lvl)
        cylp(g, (kx, ky, z0 + 0.03), (kx, ky, z0 + 0.10), 0.0135, BLACK_C, BLACK, n=12, r2=0.012, lvl=lvl)
        sphere(g, (kx, ky, z0 + 0.10), 0.012, BLACK_C, BLACK, n=10, m=5, lvl=lvl)


def round_box(g, c, axis, R, h, lvl=None, ribs=6):
    """Yuvarlak yassı kutu (takometre dinamosu): kapak bileziği, kaburgalı kapak, kablo rakoru."""
    with g.at(Tr(*c) @ frame(axis)):
        lathe(g, (0, 0, 0), 'z', [(0.0, 0.0), (R, 0.0), (R, h * 0.7), (R + 0.004, h * 0.72), (R + 0.004, h * 0.86), (R - 0.006, h),
                                  (R * 0.35, h + 0.004), (0.0, h + 0.004)], n=28, lvl=lvl)
        with g.lvl(1):
            for k in range(ribs):
                a = 2 * math.pi * k / ribs
                box(g, (R * 0.6 * math.cos(a), R * 0.6 * math.sin(a), h + 0.002), (R * 0.5, 0.006, 0.006), M=Rz(a))
        bolt_ring(g, (0, 0, h * 0.86), (0, 0, 1), R - 0.004, 4, 0.008, a0=0.4)


def pin_x(g, c, L, r, lvl=1):
    """x yönünde parlak pim, iki ucunda somun."""
    cyl(g, c, r, L, 'x', BRIGHT_C, BRIGHT, n=10, lvl=lvl)
    for s in (-1, 1):
        hexnut(g, (c[0] + s * L / 2, c[1], c[2]), (s, 0, 0), r * 2.4, col=STEEL_C, cls=STEEL, washer=False)


# ================================================================ alt şase (base)
BASE_OUT = fillet_poly([(0.60, 0.66), (-0.60, 0.66), (-0.665, 0.55), (-0.645, 0.10), (-0.56, -0.38), (-0.32, -0.78), (-0.13, -0.93),
                        (0.13, -0.93), (0.32, -0.78), (0.56, -0.38), (0.645, 0.10), (0.665, 0.55)], 0.085, 3)


def lower_carriage(g):
    # Kapak sacı (Deckblech): yuvarlatılmış üçgen, ortada dönen halkanın açıklığı; altı gizli (silinir)
    plate(Drop(Split(g), (0, -1, 0)), BASE_OUT, [circle(0, 0, 0.34, 48)], CT - 0.008, CT, 'xz', bev=0.0025)
    # Kutu kirişlerin dış yüzü (etek): üst ve alt yüz yok
    plate(Drop(g, (0, 1, 0), (0, -1, 0)), offset_poly(BASE_OUT, 0.004), [], 0.07, CT - 0.008, 'xz')
    # Etek altında köşebent kenar (kirişin alt flanşı)
    with g.lvl(1):
        lp = offset_poly(BASE_OUT, -0.002)
        m0 = len(lp) // 2
        pts = [Vector((p[0], 0.07, p[1])) for p in lp[m0:] + lp[:m0 + 1]]
        sweep(g, pts, [(-0.004, 0.0), (0.014, 0.0), (0.014, 0.006), (-0.004, 0.006)], caps=False)
    # Kapak sacının kenar cıvataları (kirişlere)
    for (x, z) in along(BASE_OUT, 0.16, 0.035):
        hexnut(g, (x, CT, z), (0, 1, 0), 0.016, washer=False)
    # Ön kirişin önünde kilit dilinin kaynaklı takozları (TM par. 15c)
    for s in (-1, 1):
        box(g, (s * 0.045, 0.15, 0.672), (0.03, 0.06, 0.024), bev=0.003)
    # Arka kol: daralan kutu kiriş (altı ve önü gizli)
    hexa(Drop(g, (0, -1, 0), (0, 0, 1)), [(-0.10, 0.07, -0.86), (0.10, 0.07, -0.86), (0.10, CT, -0.86), (-0.10, CT, -0.86),
                                          (-0.062, 0.07, -1.78), (0.062, 0.07, -1.78), (0.062, 0.168, -1.78), (-0.062, 0.168, -1.78)], bev=0.004)
    with g.lvl(1):
        for s in (-1, 1):
            sweep(g, [Vector((s * 0.10, CT, -0.90)), Vector((s * 0.062, 0.168, -1.76))], [(-0.004, -0.004), (0.004, -0.004), (0.004, 0.004), (-0.004, 0.004)],
                  caps=True, pat=P_WELD)
    # Kabul kolu (Aufnahmearm): kalkık çeki ucu, taşıma pimi (Tragzapfen), kılavuz pimi (Führungszapfen) ve 4 cıvatası
    poly = [(-1.76, 0.07), (-1.93, 0.07), (-1.985, 0.11), (-2.0, 0.24), (-1.975, 0.258), (-1.95, 0.24), (-1.94, 0.172), (-1.90, 0.15), (-1.76, 0.162)]
    prism(Drop(g, (0, -1, 0)), poly, -0.058, 0.058, 'zy', bev=0.006)
    cyl(g, (0, 0.112, -1.885), 0.024, 0.20, 'x', BRIGHT_C, BRIGHT, n=14)
    for s in (-1, 1):
        cyl(g, (s * 0.106, 0.112, -1.885), 0.034, 0.012, 'x', n=14, bev=0.002)
        hexnut(g, (s * 0.112, 0.112, -1.885), (s, 0, 0), 0.03, col=STEEL_C, cls=STEEL, washer=False)
    cyl(g, (0, 0.17, -1.83), 0.045, 0.012, 'y', n=18, bev=0.002)
    lathe(g, (0, 0.176, -1.83), 'y', [(0.028, 0.0), (0.028, 0.05), (0.022, 0.062), (0.0, 0.064)], BRIGHT_C, BRIGHT, n=14)
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2
        hexnut(g, (0.034 * math.cos(a), 0.176, -1.83 + 0.034 * math.sin(a)), (0, 1, 0), 0.012, col=STEEL_C, cls=STEEL, washer=False)
    g.oil.append(((0, 0.18, -1.83), 0.05))
    # Lafet sandığı (Lafettenkasten): arka kolun üstünde, eğik önlü, menteşeli kapak ve iki mandal. Ön yüzü r 1,085'te: top 180°
    # dönünce kovan kutusunun açık kapağı (r 1,05'e, y 0,27'ye iner) üstünden geçer (süpürme denetimi)
    zt = -1.29
    box(Drop(g, (0, -1, 0)), (0, 0.23, zt), (0.27, 0.10, 0.40), bev=0.006)
    box(Drop(g, (0, -1, 0)), (0, 0.283, zt), (0.28, 0.008, 0.41), bev=0.003)
    with g.lvl(1):
        for s in (-1, 1):
            hinge(g, (s * 0.07, 0.283, zt - 0.203), 'x', 0.007, 0.06, knuckles=3)
            box(g, (s * 0.08, 0.262, zt + 0.203), (0.03, 0.03, 0.008), D, STEEL, bev=0.002)
        for s in (-1, 1):
            box(g, (s * 0.10, 0.185, zt), (0.04, 0.02, 0.30), bev=0.002)
    # Su terazisi (Dosenlibelle, şekil 10 no 15, şekil 15 no 5): ön kirişin ön yüzünde, sol taşıyıcının kökünde, dirsek üstünde
    # gövde, cam, arkaya açık menteşeli kapak
    with g.at(Tr(0.50, 0.152, 0.70)):
        box(g, (0, -0.006, -0.02), (0.08, 0.012, 0.072), bev=0.003)
        prism(g, [(-0.036, -0.012), (-0.036, -0.05), (-0.006, -0.012)], -0.004, 0.004, 'zy', bev=0.001)
        cyl(g, (0, 0.012, 0), 0.032, 0.024, 'y', n=18, bev=0.003)
        cyl(g, (0, 0.0245, 0), 0.025, 0.002, 'y', GLASS_C, GLASS, n=18)
        with g.lvl(1):
            hinge(g, (0, 0.027, -0.034), 'x', 0.005, 0.03, knuckles=2)
            with g.at(Tr(0, 0.027, -0.034) @ Rx(math.radians(-80))):
                cyl(g, (0, 0.004, 0.034), 0.034, 0.006, 'y', n=18, bev=0.002)
    # Destekler (Böckchen)
    for (x, z) in ((0.44, 0.24), (-0.44, 0.24), (0.0, -0.50)):
        with g.at(Tr(x, CT, z) @ Ry(math.atan2(x, z))):
            box(g, (0, 0.013, 0), (0.07, 0.026, 0.04), bev=0.004)
            cyl(g, (0, 0.017, 0), 0.008, 0.072, 'x', BRIGHT_C, BRIGHT, n=8, lvl=1)
    # Köşebent (Winkel) ve kilit işaretleri (Zurrmarken)
    with g.lvl(1):
        prism(g, [(0, 0), (0.05, 0), (0.05, 0.006), (0.006, 0.006), (0.006, 0.028), (0, 0.028)], 0.36, 0.40, 'xy', M=Tr(0.40, CT, 0) @ Ry(0.6))
        prism(g, [(-0.012, 0.0), (0.012, 0.0), (0.0, 0.02)], CT, CT + 0.003, 'xz', M=Tr(0, 0, 0.455))


def rotating_ring(g):
    """Dönen halkanın sabit dış bileziği (azimut ölçekli), alt flanş, 12 kelepçe ve emniyet sacları; sağda kırmızı açı halkası."""
    lathe_arcs(g, (0, 0, 0), 'y', [(0.36, CT), (0.45, CT), (0.45, 0.204), (0.42, 0.206), (0.42, 0.222), (0.385, 0.224), (0.362, 0.224),
                                   (0.36, 0.222)], n=64, k=8, closed=True)
    g.oil.append(((0.0, 0.226, 0.0), 0.40))
    for k in range(12):
        a = math.radians(15 + 30 * k)
        with g.at(Ry(-a)):
            box(g, (0.442, 0.211, 0), (0.055, 0.014, 0.065), bev=0.003)
            with g.lvl(1):
                box(g, (0.452, 0.2185, 0), (0.03, 0.0015, 0.058), 0x55595B, STEEL)
                box(g, (0.4675, 0.214, 0), (0.0015, 0.01, 0.058), 0x55595B, STEEL)
            for dz in (-0.018, 0.018):
                hexnut(g, (0.452, 0.219, dz), (0, 1, 0), 0.013, col=STEEL_C, cls=STEEL, washer=False)
    # Açı halkası (Winkelring): kapak sacının sağ yanında, tanıma için kırmızı (TM E9-228 n17)
    lathe(g, (0, 0, 0), 'y', [(0.552, CT), (0.582, CT), (0.582, CT + 0.005), (0.558, CT + 0.005), (0.558, CT + 0.022), (0.552, CT + 0.022)],
          RED, PAINT, n=24, closed=True, a0=math.radians(180 - 62), a1=math.radians(180 + 62))
    with g.lvl(2):
        for k in range(5):
            a = math.radians(180 - 50 + 25 * k)
            hexnut(g, (0.574 * math.cos(a), CT + 0.005, -0.574 * math.sin(a)), (0, 1, 0), 0.011, col=RED, cls=PAINT, washer=False)


def leveller(g, x, z, y_top, tang):
    """Tesviye krikosu (Horizontierungsvorrichtung): kaburgalı tabla, parlak vida, kovan, başlık, teğet T tutamak."""
    with g.at(Tr(x, 0, z)):
        lathe(Drop(g, (0, -1, 0)), (0, 0, 0), 'y', [(0.0, 0.0), (0.125, 0.0), (0.125, 0.02), (0.118, 0.028), (0.05, 0.052), (0.041, 0.06),
                                                    (0.0, 0.06)], n=28)
        with g.lvl(1):
            for k in range(8):
                a = 2 * math.pi * k / 8 + 0.2
                box(g, (0.083 * math.cos(a), 0.038, 0.083 * math.sin(a)), (0.075, 0.022, 0.011), M=Ry(-a), bev=0.002)
        cyl(g, (0, 0.10, 0), 0.021, 0.09, 'y', BRIGHT_C, BRIGHT, n=14, pat=P_THREAD)
        lathe(g, (0, 0, 0), 'y', [(0.0, 0.13), (0.03, 0.13), (0.05, 0.142), (0.05, y_top - 0.034), (0.056, y_top - 0.03), (0.056, y_top - 0.018),
                                  (0.04, y_top - 0.012), (0.036, y_top), (0.0, y_top)], n=22)
        g.oil.append(((x, 0.11, z), 0.06))
        t = Vector(tang).normalized()
        yy = y_top - 0.024
        cylp(g, -t * 0.12 + Vector((0, yy, 0)), t * 0.12 + Vector((0, yy, 0)), 0.0085, STEEL_C, STEEL, n=8)
        for s in (-1, 1):
            sphere(g, t * (s * 0.125) + Vector((0, yy, 0)), 0.014, BLACK_C, BLACK, n=10, m=5)
        hexnut(g, (0, y_top, 0), (0, 1, 0), 0.02, col=STEEL_C, cls=STEEL, washer=False)


def carriers(g):
    """Ön taşıyıcılar (Träger): yanlardan krikolara daralan kutu kol, çerçeveli lastik yastık, çentik, taşıma pimi, kancalar."""
    for s in (-1, 1):
        hexa(Drop(g, (0, -1, 0)), [(s * 0.62, 0.075, 0.30), (s * 0.62, 0.075, 0.60), (s * 0.62, 0.19, 0.60), (s * 0.62, 0.19, 0.30),
                                   (s * 0.98, 0.12, 0.60), (s * 0.98, 0.12, 0.70), (s * 0.98, 0.19, 0.70), (s * 0.98, 0.19, 0.60)], bev=0.004)
        # krikonun bileziği
        cyl(g, (s * 1.015, 0.16, 0.65), 0.066, 0.06, 'y', n=22, bev=0.004)
        # çerçeve (Rahmen) ve lastik yastık (Gummiplatte), 5 cıvata
        cx, cz = s * 0.80, 0.555
        with g.at(Tr(cx, 0.19, cz) @ Ry(s * 0.30)):
            for (bx, bz, sx, sz) in ((0, 0.055, 0.17, 0.012), (0, -0.055, 0.17, 0.012), (0.079, 0, 0.012, 0.11), (-0.079, 0, 0.012, 0.11)):
                box(g, (bx, 0.011, bz), (sx, 0.022, sz), bev=0.002)
            box(g, (0, 0.009, 0), (0.146, 0.018, 0.098), RUBBER_C, RUBBER, bev=0.004)
            for (bx, bz) in ((-0.055, -0.03), (0.055, -0.03), (-0.055, 0.03), (0.055, 0.03), (0, 0)):
                hexnut(g, (bx, 0.018, bz), (0, 1, 0), 0.011, col=STEEL_C, cls=STEEL, washer=False)
        # çentik (Raste)
        with g.at(Tr(s * 0.95, 0.19, 0.655)):
            prism(g, [(-0.03, 0.0), (0.03, 0.0), (0.03, 0.03), (0.01, 0.03), (0.0, 0.016), (-0.01, 0.03), (-0.03, 0.03)], -0.006, 0.006, 'zy',
                  bev=0.0015)
        # taşıma pimi (Tragzapfen): ön yüzden öne
        cyl(g, (s * 0.50, 0.12, 0.69), 0.026, 0.06, 'z', BRIGHT_C, BRIGHT, n=14)
        cyl(g, (s * 0.50, 0.12, 0.666), 0.04, 0.012, 'z', n=16, bev=0.002)
        cyl(g, (s * 0.50, 0.12, 0.722), 0.032, 0.008, 'z', n=14, bev=0.002)
        g.oil.append(((s * 0.50, 0.12, 0.70), 0.04))
        # askı kancası (Aufhängehaken) ve kilit üzengisi (Sperrbügel), kriko kovanında
        with g.lvl(1):
            tube_segs(g, [(s * 0.965, 0.22, 0.62), (s * 0.935, 0.22, 0.60), (s * 0.925, 0.25, 0.60), (s * 0.935, 0.27, 0.612)], 0.008, cls=PAINT, n=8)
            tube_segs(g, [(s * 1.06, 0.17, 0.62), (s * 1.09, 0.17, 0.62), (s * 1.09, 0.17, 0.68), (s * 1.06, 0.17, 0.68)], 0.007, cls=PAINT, n=8)
    leveller(g, 1.015, 0.65, 0.338, (0.54, 0, -0.84))
    leveller(g, -1.015, 0.65, 0.338, (0.54, 0, 0.84))
    leveller(g, 0.0, -1.60, 0.30, (1, 0, 0))
    # arka krikonun arka koldaki bileziği
    cyl(g, (0, 0.12, -1.60), 0.07, 0.10, 'y', n=22, bev=0.004)


# ================================================================ üst şase (yaw)
def wall_poly():
    pts = [(-OR, BP1), (OR, BP1), (OR, TY)]
    for k in range(1, 36):
        y, z = phi_at(OR, 180 - 180 * k / 36, TY, 0.0)
        pts.append((z, y))
    pts.append((-OR, TY))
    return pts


def upper_carriage(g):
    # Tekerlek biçimli mil diski (alt yüzü açıklıkta gizli) ve kilit halkası cıvataları
    lathe(Drop(g, (0, -1, 0)), (0, 0, 0), 'y', [(0.0, 0.200), (0.355, 0.200), (0.359, 0.203), (0.359, 0.229), (0.355, 0.232), (0.0, 0.232)], n=56)
    for s in (-1, 1):
        for a in (-40, -20, 0, 20, 40):
            r = math.radians(a)
            hexnut(g, (s * 0.33 * math.cos(r), 0.232, 0.33 * math.sin(r)), (0, 1, 0), 0.013, washer=False)
    # Taban levhası (Grundplatte)
    plate(Drop(Split(g), (0, -1, 0)), rrect(-0.215, -0.40, 0.215, 0.46, 0.05), [], BP0, BP1, 'xz', bev=0.002)
    # Sağ kenarında siyah ibreli beyaz levha: azimut ölçeğinin göstergesi (TM E9-228 n19)
    box(g, (-0.3085, 0.2335, 0.0), (0.193, 0.003, 0.05), WHITE, PAINT, bev=0.001)
    prism(g, [(-0.215, -0.006), (-0.39, -0.002), (-0.402, 0.0), (-0.39, 0.002), (-0.215, 0.006)], 0.2352, 0.2364, 'xz', BLACK_C, BLACK)
    with g.lvl(2):
        for dz in (-0.017, 0.017):
            rivet(g, (-0.232, 0.235, dz), (0, 1, 0), 0.004)
    # kilit işareti (Zurrmarke): taban levhasının ön kenarında
    with g.lvl(1):
        prism(g, [(-0.01, 0.0), (0.01, 0.0), (0.0, -0.016)], BP0 - 0.004, BP1, 'xz', M=Tr(0, 0, 0.475))
    # Dış duvarlar: büyük yuvarlak açıklık; kenarlarında taban köşebendi ve ön/arka kenar cıvataları
    wp = wall_poly()
    for s in (-1, 1):
        plate(Split(g), wp, [list(reversed([(0.285 * math.cos(a), TY + 0.285 * math.sin(a)) for a in
                                            [2 * math.pi * k / 40 for k in range(40)]]))], s * OX0, s * OX1, 'zy', bev=0.002)
        # koruma halkası (Schutzring), 12 cıvata
        lathe_arcs(g, (0, TY, 0), 'x', [(0.29, s * OX1), (0.322, s * OX1), (0.322, s * 0.2045), (0.29, s * 0.2045)], n=48, k=8, closed=True)
        bolt_ring(g, (s * 0.2045, TY, 0), (s, 0, 0), 0.306, 12, 0.011, a0=0.13)
        # taban köşebendi
        sweep(g, [Vector((s * OX1, BP1, -OR)), Vector((s * OX1, BP1, OR))], [(0.0, 0.0), (0.0, 0.03), (0.005, 0.03), (0.005, 0.005), (0.03, 0.005), (0.03, 0.0)]
              if s > 0 else [(0.0, 0.0), (-0.03, 0.0), (-0.03, 0.005), (-0.005, 0.005), (-0.005, 0.03), (0.0, 0.03)], up=(0, 1, 0))
        for zz in (-0.30, -0.15, 0.0, 0.15, 0.30):
            hexnut(g, (s * (OX1 + 0.005), BP1 + 0.018, zz), (s, 0, 0), 0.012, washer=False)
            hexnut(g, (s * (OX1 + 0.018), BP1 + 0.005, zz), (0, 1, 0), 0.012, washer=False)
        for zz in (-OR + 0.016, OR - 0.016):
            bolt_line(g, (s * OX1, 0.34, zz), (s * OX1, 0.90, zz), 5, (s, 0, 0), 0.011)
        red_fitting(g, (s * OX1, TY - 0.33, 0.06), (s, 0, 0))
    # Kaput: dış duvarların üstünü kapatır; yanlarda cıvatalı flanş
    xarc(Split(g), TY, 0.0, OR, OR + 0.006, -0.203, 0.203, 0, 180, n=40)
    for s in (-1, 1):
        xarc(Split(g), TY, 0.0, 0.333, OR, s * OX1, s * 0.203, 0, 180, n=40)
        for k in range(9):
            y, z = phi_at(0.344, 10 + 160 * k / 8, TY, 0.0)
            hexnut(g, (s * 0.203, y, z), (s, 0, 0), 0.010, washer=False)
    # kaputun orta kaynak dikişi
    with g.lvl(1):
        xarc(g, TY, 0.0, OR + 0.006, OR + 0.009, -0.004, 0.004, 4, 176, n=32, pat=P_WELD)
    # Yükseliş durdurucusu: sağ flanşa cıvatalı (TM par. 4(9))
    with g.at(Tr(0, TY, 0) @ Rx(math.radians(-8))):
        box(g, (-0.209, 0.343, 0.0), (0.012, 0.036, 0.06), bev=0.003)
        for dz in (-0.018, 0.018):
            hexnut(g, (-0.215, 0.343, dz), (-1, 0, 0), 0.010, washer=False)
    # Görüş kalkanı bağlantıları (şekil 8 no 8) kaputun üstünde
    with g.lvl(1):
        for (xx, f) in ((0.15, 112), (-0.15, 112), (0.0, 60)):
            y, z = phi_at(OR + 0.006, f, TY, 0.0)
            with g.at(Tr(xx, y, z) @ Rx(math.radians(-(90 - f)))):
                box(g, (0, 0.012, 0), (0.03, 0.024, 0.04), bev=0.003)
                cyl(g, (0, 0.018, 0), 0.006, 0.034, 'x', BRIGHT_C, BRIGHT, n=8)
    # Ön duvar (çerçeveli pencere: cıvatalı muayene kapağı) ve arka duvar (çerçeveli açıklık, menteşeli kapak, mandal)
    box(g, (0, (BP1 + TY) / 2, OR - 0.003), (2 * OX0, TY - BP1, 0.006))
    box(g, (0, (BP1 + TY) / 2, -OR + 0.003), (2 * OX0, TY - BP1, 0.006))
    # (ön duvarın penceresi dengeleyici gövdesinin flanşı altında kalır)
    with g.lvl(1):
        for (bx, by, sx, sy) in ((0, 0.415, 0.15, 0.012), (0, 0.605, 0.15, 0.012), (-0.069, 0.51, 0.012, 0.20), (0.069, 0.51, 0.012, 0.20)):
            box(g, (bx, by, -OR - 0.004), (sx, sy, 0.008), bev=0.002)
        box(g, (0, 0.51, -OR - 0.006), (0.124, 0.178, 0.005), bev=0.0015)
        hinge(g, (0, 0.602, -OR - 0.012), 'x', 0.006, 0.08, knuckles=3)
        box(g, (0, 0.43, -OR - 0.012), (0.03, 0.02, 0.012), D, STEEL, bev=0.002)
        cyl(g, (0, 0.43, -OR - 0.02), 0.005, 0.03, 'x', STEEL_C, STEEL, n=8)
    # Kayma sacı kutusu (Rutschblech): ön duvarla kovan kutusu arasında, dengeleyici gövdesinin altına dek; altta kilit dili için
    # oyuk, kovan kutusuyla birleşim çizgisinde dik çıta
    box(Drop(g, (0, 0, -1)), (0, 0.405, 0.4065), (0.30, 0.31, 0.103), bev=0.004)
    box(g, (0, 0.272, 0.4585), (0.07, 0.04, 0.003), 0x141516, STEEL)
    with g.lvl(1):
        for s in (-1, 1):
            box(g, (s * 0.151, 0.43, 0.459), (0.006, 0.24, 0.012), bev=0.0015)


def deflector(g):
    """Kovan kutusu (Hülsenkasten, şekil 12 no 14): önü açık, ağzı boncuklu; alttan menteşeli kapak (Klappe, no 15) ateşte
    tam açık: yanlarındaki üçgen yanaklarla öne eğik oluk olur, kovanlar yere kayar (ref 03); kanatlı somun kapalıyken tutar."""
    x0, x1, y0, y1, z0, z1 = -0.15, 0.15, 0.30, 0.56, 0.46, 0.80
    # önü açık ince duvarlı kutu (dış kabuk ve iç astar ayrı): yerel y dünyada +z, yerel z dünyada -y
    with g.at(Rx(math.pi / 2)):
        open_box(g, x0, x1, z0, z1, -y1, -y0, 0.004)
    # ağız çevresinde kıvrık kenar (boncuk), yanlarda iki pres kaburgası
    for (p0, p1) in (((x0, y1, z1), (x1, y1, z1)), ((x0, y0, z1), (x0, y1, z1)), ((x1, y0, z1), (x1, y1, z1))):
        cylp(g, p0, p1, 0.0055, n=8, lvl=1)
    with g.lvl(1):
        for s in (-1, 1):
            for yy in (y0 + 0.07, y1 - 0.07):
                sweep(g, [Vector((s * x1, yy, z0 + 0.04)), Vector((s * x1, yy, z1 - 0.04))], [(0.0, -0.007), (s * 0.004, 0.0), (0.0, 0.007)],
                      up=(0, 1, 0))
    # kapak: alt ön kenarından menteşeli, 95° açık (ucu hafif aşağıda); iç yüzünde kenar çıtaları ve iki üçgen yanak
    LID = 0.25
    with g.at(Tr(0, y0, z1) @ Rx(math.radians(95))):
        box(Split(g), (0, LID / 2, 0.004), (0.29, LID, 0.008), bev=0.002)
        for s in (-1, 1):
            prism(Split(g), [(0.0, 0.006), (0.0, LID - 0.03), (-0.13, 0.006)], min(s * 0.133, s * 0.141), max(s * 0.133, s * 0.141), 'zy',
                  bev=0.001)
        with g.lvl(1):
            box(g, (0, LID - 0.006, -0.008), (0.25, 0.008, 0.016), bev=0.002)
            box(g, (0.105, LID - 0.03, 0.0095), (0.03, 0.03, 0.003), STEEL_C, STEEL, bev=0.001)
            # kapak kapanınca kanatlı somuna geçen kulak
            box(g, (0.10, LID - 0.012, -0.012), (0.03, 0.018, 0.024), bev=0.002)
    hinge(g, (0, y0, z1 + 0.004), 'x', 0.008, 0.24, knuckles=5)
    # kanatlı somun (Flügelmutter): kapağı kapalıyken tutan cıvata, kutunun ön üst kenarında
    with g.at(Tr(0.10, y1, z1 - 0.022)):
        cyl(g, (0, 0.008, 0), 0.012, 0.016, 'y', n=10, bev=0.002)
        cyl(g, (0, 0.03, 0), 0.0045, 0.03, 'y', BRIGHT_C, BRIGHT, n=8, lvl=1)
        with g.lvl(1):
            box(g, (0, 0.04, 0), (0.046, 0.014, 0.004), STEEL_C, STEEL, bev=0.0015)
            cyl(g, (0, 0.032, 0), 0.008, 0.012, 'y', STEEL_C, STEEL, n=8)
    g.oil.append(((0, y0, z1), 0.05))


def equilibrator(g):
    """Dengeleyici (Ausgleicher, şekil 12 no 13): ön duvara cıvatalı, ön üstü büyük yarıçapla dönen sac gövde (ref 01, 03, 05);
    içindeki yay davulunun sağ yanda altı cıvatalı düz kapağı, sol yanda dışa çıkan üç kollu kaburgalı kep; alt ön köşelerde kovan
    kutusuna üç cıvatalı kulak; üstte yağlama nipeli."""
    xw, zr, zf, yb, yt, Rf = 0.145, OR + 0.003, 0.765, 0.56, 0.87, 0.18
    prof = [(zr, yb), (zf, yb), (zf, yt - Rf)]
    for k in range(1, 9):
        a = math.pi / 2 * k / 8
        prof.append((zf - Rf + Rf * math.cos(a), yt - Rf + Rf * math.sin(a)))
    prof.append((zr, yt))
    plate(Drop(Split(g), (0, 0, -1), (0, -1, 0)), prof, [], -xw, xw, 'zy', bev=0.006)
    # arka flanş: ön duvara (penceresinin çerçevesine) cıvatalı
    with g.lvl(1):
        box(g, (0, yt + 0.008, zr + 0.004), (2 * xw + 0.03, 0.016, 0.008), bev=0.002)
        for s in (-1, 1):
            box(g, (s * (xw + 0.008), (yb + yt) / 2 + 0.004, zr + 0.004), (0.016, yt - yb + 0.008, 0.008), bev=0.002)
    for xx in (-0.10, 0.0, 0.10):
        hexnut(g, (xx, yt + 0.016, zr + 0.004), (0, 1, 0), 0.011, washer=False)
    for s in (-1, 1):
        for yy in (0.62, 0.74, 0.85):
            hexnut(g, (s * (xw + 0.016), yy, zr + 0.004), (s, 0, 0), 0.011, washer=False)
    cy, cz = 0.715, 0.508
    # sağ (-x): yay davulunun düz kapağı, altı cıvata
    cyl(Drop(g, (1, 0, 0)), (-xw - 0.004, cy, cz), 0.148, 0.008, 'x', n=40, bev=0.002)
    bolt_ring(g, (-xw - 0.008, cy, cz), (-1, 0, 0), 0.13, 6, 0.012, a0=0.5)
    # sol (+x): dışa çıkan kep, flanşı ve altı cıvatası; yüzünde üç kol ve halka
    cyl(Drop(g, (-1, 0, 0)), (xw + 0.004, cy, cz), 0.105, 0.008, 'x', n=32, bev=0.002)
    bolt_ring(g, (xw + 0.008, cy, cz), (1, 0, 0), 0.094, 6, 0.010, a0=0.2)
    lathe(g, (0, cy, cz), 'x', [(0.08, xw + 0.008), (0.08, xw + 0.046), (0.076, xw + 0.052), (0.0, xw + 0.052)], n=28)
    with g.lvl(1):
        lathe(g, (0, cy, cz), 'x', [(0.052, xw + 0.052), (0.058, xw + 0.052), (0.058, xw + 0.057), (0.052, xw + 0.057)], n=24, closed=True)
        for k in range(3):
            a = 2 * math.pi * k / 3 + math.pi / 2
            with g.at(Tr(xw + 0.052, cy, cz) @ Rx(a)):
                box(g, (0.0035, 0.0, 0.036), (0.007, 0.011, 0.07), bev=0.0015)
    cyl(g, (xw + 0.058, cy, cz), 0.018, 0.012, 'x', n=12, bev=0.002)
    # alt ön köşelerde kovan kutusuna kulak (3 cıvata, ref 03)
    for s in (-1, 1):
        box(g, (s * (xw + 0.006), yb + 0.03, zf - 0.035), (0.012, 0.05, 0.06), bev=0.002)
        for (dy, dz) in ((0.015, -0.05), (0.015, -0.02), (0.04, -0.035)):
            hexnut(g, (s * (xw + 0.012), yb + dy, zf + dz), (s, 0, 0), 0.010, washer=False)
    red_fitting(g, (0.0, yt, 0.50), (0, 1, 0))
    g.oil.append(((0, yt, 0.50), 0.05))


def round_path(pts, rb, k=3):
    """Kırık çizginin köşelerini rb yarıçaplı yaylarla yuvarlar (her köşede k ara nokta, ikinci derece Bezier)."""
    P = [Vector(p) for p in pts]
    out = [P[0]]
    for i in range(1, len(P) - 1):
        a, b, c = P[i - 1], P[i], P[i + 1]
        u, v = (a - b), (c - b)
        th = u.angle(v)
        d = min(rb / max(math.tan(th / 2), 1e-3), u.length * 0.45, v.length * 0.45)
        t1, t2 = b + u.normalized() * d, b + v.normalized() * d
        for j in range(k + 2):
            t = j / (k + 1)
            out.append(t1 * (1 - t) ** 2 + b * 2 * t * (1 - t) + t2 * t * t)
    out.append(P[-1])
    return out


def front_guard(g):
    """Koruma çerçevesi (Abweiser, şekil 12 no 12): önde üst çapraz boru, iki bacak aşağı ve geriye kovan kutusunun yanlarına
    (şekil 12, ref 03, 05). Kilit çerçevesi (Zurrung, şekil 15 no 2): dış duvarların ön alt köşesinde mafsallı iki kol, ateşte
    öne yatık, üst çapraz borusu koruma çerçevesinin üstüne dayanır (ref 01, 03); alt çapraz borusu kovan kutusunun altında
    kalır, modellenmedi."""
    r = 0.016
    pts = [(0.182, 0.335, 0.70), (0.168, 0.74, 0.975), (-0.168, 0.74, 0.975), (-0.182, 0.335, 0.70)]
    tube_segs(g, round_path(pts, 0.05, 3), r, cls=PAINT, n=10)
    for s in (-1, 1):
        # ayak: kovan kutusunun yanına cıvatalı kulak
        box(g, (s * 0.166, 0.335, 0.70), (0.032, 0.03, 0.05), bev=0.003)
        hexnut(g, (s * 0.182, 0.335, 0.675), (s, 0, 0), 0.011, washer=False)
    # kilit çerçevesi
    rz = 0.014
    zp, yp, zt, yt = 0.33, 0.30, 0.945, 0.775
    for s in (-1, 1):
        x = s * 0.207
        cylp(g, (x, yp, zp), (x, yt, zt), rz, n=10)
        # mafsal: dış duvarın ön alt köşesine kulak, pim, somun
        box(g, (s * 0.199, yp, zp + 0.012), (0.006, 0.07, 0.07), bev=0.002)
        cyl(g, (x, yp, zp), 0.022, 0.03, 'x', n=14, bev=0.002)
        cyl(g, (s * 0.226, yp, zp), 0.007, 0.016, 'x', BRIGHT_C, BRIGHT, n=8, lvl=1)
        hexnut(g, (s * 0.222, yp, zp), (s, 0, 0), 0.014, col=STEEL_C, cls=STEEL, washer=False)
        g.oil.append(((x, yp, zp), 0.03))
        # kolun üst ucunda çapraz borunun yuvası
        cyl(g, (x, yt, zt), 0.021, 0.026, 'x', n=12, bev=0.002)
    cylp(g, (-0.22, yt, zt), (0.22, yt, zt), rz, n=10)
    for s in (-1, 1):
        cyl(g, (s * 0.222, yt, zt), rz + 0.002, 0.006, 'x', n=10, bev=0.001, lvl=1)


def firing_shafts(g):
    """Ateşleme milleri (Abzugswellen): dış duvarların dışında, iki yatakta; önde dik kol, arkada pedallara giden ara mil."""
    for s in (-1, 1):
        x = s * 0.212
        cylp(g, (x, 0.345, -0.43), (x, 0.345, 0.12), 0.0095, STEEL_C, STEEL, n=10)
        for zz in (-0.30, 0.02):
            box(g, (s * 0.209, 0.345, zz), (0.024, 0.034, 0.04), bev=0.004)
            hexnut(g, (s * 0.209, 0.366, zz), (0, 1, 0), 0.010, washer=False)
        with g.lvl(1):
            cylp(g, (x, 0.345, 0.11), (x, 0.56, 0.11), 0.008, STEEL_C, STEEL, n=8)
            box(g, (x, 0.345, 0.11), (0.026, 0.03, 0.03), STEEL_C, STEEL, bev=0.003)
            sphere(g, (x, 0.565, 0.11), 0.011, STEEL_C, STEEL, n=8, m=4)
        g.oil.append(((x, 0.345, -0.30), 0.03))
        g.oil.append(((x, 0.345, 0.02), 0.03))


def platform_brackets(g):
    """Platform dirsekleri: dış duvarın altından platforma (ön) ve arka güverteden platforma (arka); sağ yarının arka taşıyıcı
    dirseğinde kırmızı işaret (TM E9-228 n37)."""
    for s in (-1, 1):
        # ön dirsek: dış duvarın altından platformun iç kenarına üçgen kulak (yan yüzü eğik)
        prism(g, [(-0.18, 0.252), (-0.31, 0.252), (-0.31, 0.27), (-0.26, 0.315), (-0.18, 0.315)], s * OX1, s * 0.335, 'zy', bev=0.003)
        for zz in (-0.20, -0.29):
            hexnut(g, (s * 0.31, 0.315, zz), (0, 1, 0), 0.012, washer=False)
        hexnut(g, (s * 0.255, 0.30, -0.18), (0, 0, 1), 0.011, washer=False)
        # arka taşıyıcı dirsek (güvertenin yanından platformun arka kenarına)
        box(g, (s * 0.305, 0.285, -0.76), (0.07, 0.03, 0.07), bev=0.003)
        hexnut(g, (s * 0.305, 0.30, -0.735), (0, 1, 0), 0.011, washer=False)
        if s < 0:
            # sağ yarının arka taşıyıcı dirseğinde kırmızı işaret (TM E9-228 n37): dirseğin arka yüzü boyalı
            box(g, (-0.305, 0.285, -0.7955), (0.06, 0.024, 0.0016), RED, PAINT, lvl=1)


def rear_deck(g):
    """Arka güverte: çıkarılır kapak sacı (Abdeckblech), iki ayak pedalı (Fusshebel) ve üzengileri, durdurma tutamağı."""
    # güverte kutusu: önü arka duvara dayanır, altı tabandaki sabit parçaların (su terazisi, destekler) üstünden geçer
    box(Drop(g, (0, -1, 0), (0, 0, 1)), (0, 0.336, -0.60), (0.56, 0.148, 0.48), bev=0.006)
    plate(Split(g), rrect(-0.24, -0.82, 0.24, -0.42, 0.03), [], 0.41, 0.416, 'xz', bev=0.0015)
    for (xx, zz) in ((-0.21, -0.45), (0.21, -0.45), (-0.21, -0.79), (0.21, -0.79), (-0.21, -0.62), (0.21, -0.62)):
        hexnut(g, (xx, 0.416, zz), (0, 1, 0), 0.012, washer=False)
    for s in (-1, 1):
        x = s * 0.075
        with g.lvl(1):
            for dx in (-0.038, 0.038):
                box(g, (x + dx, 0.43, -0.74), (0.008, 0.028, 0.04), bev=0.002)
        cyl(g, (x, 0.432, -0.74), 0.006, 0.09, 'x', BRIGHT_C, BRIGHT, n=8, lvl=1)
        a = math.atan2(0.14, 0.21)
        with g.at(Tr(x, 0.432, -0.74) @ Rx(-a)):
            box(g, (0, 0, 0.13), (0.05, 0.012, 0.26), bev=0.003)
            box(g, (0, 0.011, 0.235), (0.085, 0.012, 0.09), cls=PAINT, bev=0.003, pat=P_TREAD)
    # durdurma tutamağı (Rastgriff)
    with g.lvl(1):
        cylp(g, (0.18, 0.416, -0.58), (0.18, 0.50, -0.58), 0.008, STEEL_C, STEEL, n=8)
        cylp(g, (0.15, 0.50, -0.58), (0.21, 0.50, -0.58), 0.011, BLACK_C, BLACK, n=10)


def rear_guards(g):
    """Arka koruma sacları (Abweiser, şekil 9 no 20): nişancının iki yanında, platformun iç arka köşesinde."""
    for s in (-1, 1):
        with g.at(Tr(s * 0.335, 0, -0.645) @ Ry(s * 0.10)):
            # 40°'de bölünür: pahlı kutunun 45° pahları da kopar, iki yüz ayrı ada kalır (orta görünüşte levha kaybolmuyordu)
            box(Split(g, 40.0), (0, 0.69, 0), (0.17, 0.54, 0.006), bev=0.002)
            with g.lvl(1):
                for yy in (0.43, 0.95):
                    box(g, (0, yy, 0.0), (0.17, 0.016, 0.014), bev=0.003)
                box(g, (s * 0.086, 0.69, 0), (0.012, 0.54, 0.014), bev=0.003)
        cylp(g, (s * 0.262, 0.43, -0.64), (s * 0.262, 0.41, -0.60), 0.01, n=8)
        box(g, (s * 0.262, 0.412, -0.60), (0.03, 0.006, 0.03), bev=0.002)
        hexnut(g, (s * 0.262, 0.415, -0.60), (0, 1, 0), 0.012, washer=False)


def elevating_gear(g):
    """Yükseliş mekanizması (Höhenrichtmaschine): arka duvarın sağında gövde ve dişli başı, dolu çanak el çarkı (sağda dik),
    el mandalı, dişli kutusu ve üstünde takometre dinamosu."""
    box(g, (-0.1325, 0.80, -0.4275), (0.105, 0.36, 0.145), bev=0.01)
    box(g, (-0.135, 1.04, -0.515), (0.11, 0.12, 0.32), bev=0.012)
    with g.lvl(1):
        box(g, (-0.0795, 0.80, -0.43), (0.003, 0.20, 0.10), bev=0.001)
        for (yy, zz) in ((0.71, -0.39), (0.71, -0.47), (0.89, -0.39), (0.89, -0.47)):
            hexnut(g, (-0.078, yy, zz), (1, 0, 0), 0.010, washer=False)
    for (yy, zz) in ((0.985, -0.37), (0.985, -0.66), (1.095, -0.37), (1.095, -0.66)):
        hexnut(g, (-0.19, yy, zz), (-1, 0, 0), 0.011, washer=False)
    cylp(g, (-0.19, 1.04, -0.62), (-0.207, 1.04, -0.62), 0.024, n=14)
    dished_wheel(g, (-0.222, 1.04, -0.62), (-1, 0, 0), 0.15, dish=0.014, ka=math.radians(225))
    g.oil.append(((-0.20, 1.04, -0.62), 0.05))
    red_fitting(g, (-0.135, 1.10, -0.42), (0, 1, 0))
    # el mandalı (Handfalle)
    with g.lvl(1):
        lever(g, (-0.10, 1.10, -0.60), (-0.08, 1.17, -0.64), 0.006, knob=0.012)
    # bağlantı dişlisi ve takometre dinamosu (Tachokasten 1)
    box(g, (-0.05, 1.045, -0.47), (0.06, 0.10, 0.18), bev=0.008)
    round_box(g, (-0.035, 1.095, -0.47), (0, 1, 0), 0.05, 0.045)


def traverse_gear(g):
    """Yatay dönüş mekanizması (Seitenrichtmaschine): gövde, nişancıya eğik dolu çanak el çarkı, mil gövdesi (Gelenkwelle ve
    Gehäuse des Seitentriebes) güverteye iner, el mandalı, kelepçe kolu, sol yanda takometre dinamosu (Tachokasten 2)."""
    box(g, (0.085, 0.81, -0.4775), (0.17, 0.22, 0.245), bev=0.012)
    with g.lvl(1):
        box(g, (0.085, 0.81, -0.601), (0.10, 0.12, 0.003), bev=0.001)
        for (xx, yy) in ((0.04, 0.76), (0.13, 0.76), (0.04, 0.86), (0.13, 0.86)):
            hexnut(g, (xx, yy, -0.602), (0, 0, -1), 0.010, washer=False)
        for (xx, zz) in ((0.02, -0.38), (0.15, -0.38), (0.02, -0.58), (0.15, -0.58)):
            hexnut(g, (xx, 0.92, zz), (0, 1, 0), 0.010, washer=False)
    n = Vector((0, 0.55, -0.835)).normalized()
    c = Vector((0.07, 1.00, -0.70))
    cylp(g, c - n * 0.13, c - n * 0.01, 0.022, n=14)
    box(g, (0.07, 0.925, -0.585), (0.06, 0.05, 0.05), bev=0.006)
    dished_wheel(g, tuple(c), tuple(n), 0.13, dish=0.012, ka=math.pi)
    g.oil.append(((0.07, 0.96, -0.64), 0.05))
    # mil gövdesi (Gelenkwelle): kutunun altından güverteye, mafsal bileziği, dişli gövdesi
    cylp(g, (0.125, 0.70, -0.385), (0.125, 0.45, -0.385), 0.022, n=14)
    cyl(g, (0.125, 0.64, -0.385), 0.03, 0.04, 'y', n=14, bev=0.004)
    box(g, (0.125, 0.44, -0.40), (0.10, 0.06, 0.08), bev=0.006)
    for (xx, zz) in ((0.085, -0.37), (0.165, -0.37), (0.085, -0.43), (0.165, -0.43)):
        hexnut(g, (xx, 0.47, zz), (0, 1, 0), 0.010, washer=False)
    red_fitting(g, (0.125, 0.45, -0.44), (0, 0, -1))
    with g.lvl(1):
        # el mandalı (Handfalle) ve kelepçe kolu (Handgriff für Klemmvorrichtung)
        lever(g, (0.15, 0.92, -0.45), (0.17, 0.99, -0.47), 0.006, knob=0.012)
        lever(g, (0.165, 0.86, -0.58), (0.205, 0.935, -0.65), 0.007, knob=0.015)
    round_box(g, (0.17, 0.81, -0.48), (1, 0, 0), 0.055, 0.045)


def electrics(g):
    """Akü kutusu (Batteriekasten 4 S. NC 10: yükseliş dişlisinin üstünde, top numaralarıyla: TM E9-228 n18, n21), anahtar kutusu
    (Schaltkasten, taşıyıcı kutunun altında) ve kablolar."""
    box(g, (-0.14, 1.175, -0.45), (0.10, 0.15, 0.18), bev=0.006)
    box(g, (-0.14, 1.254, -0.45), (0.108, 0.012, 0.188), bev=0.003)
    with g.lvl(1):
        for zz in (-0.40, -0.50):
            box(g, (-0.0885, 1.21, zz), (0.004, 0.03, 0.022), D, STEEL, bev=0.001)
        hinge(g, (-0.19, 1.254, -0.45), 'z', 0.005, 0.12, knuckles=3)
        for zz in (-0.39, -0.51):
            box(g, (-0.14, 1.12, zz), (0.12, 0.012, 0.012), bev=0.002)
    # top numaraları (ateş sırası): nişancıya bakan yüzde beyaz şablon
    stencil(g, (-0.14, 1.175, -0.5405), (0, 0, -1), (0, 1, 0), 0.085, 0.05, rows=2)
    # anahtar kutusu ve bükük kol: taşıyıcı kutunun altına cıvatalı, kapağı nişancıya bakar
    box(g, (0.075, 1.115, -0.43), (0.08, 0.09, 0.09), bev=0.005)
    box(g, (0.075, 1.115, -0.481), (0.06, 0.06, 0.012), bev=0.003)
    with g.lvl(1):
        tube_segs(g, [(0.115, 1.115, -0.45), (0.14, 1.115, -0.45), (0.15, 1.075, -0.49), (0.15, 1.035, -0.49)], 0.005, STEEL_C, STEEL, n=6)
        sphere(g, (0.15, 1.03, -0.49), 0.009, BLACK_C, BLACK, n=8, m=4)
        cable(g, (0.035, 1.10, -0.44), (-0.035, 1.12, -0.47), 0.02, 0.006, lvl=1)
        cable(g, (0.10, 1.09, -0.46), (0.19, 0.81, -0.48), 0.05, 0.006, lvl=1)
        cable(g, (0.035, 1.13, -0.41), (-0.088, 1.18, -0.41), 0.02, 0.006, lvl=1)


def sight_bracket(g):
    """Nişangâh taşıyıcısı (Visierträger, şekil 8 no 7; şekil 16 no 1, 12; foto 01, 02): kaputun arka üstünden göbeğe daralan kutu
    gövde (Anschlussgetriebe: yanlarda beş pres kaburgası ve kabarık kapak, üstte boru çerçeve), göbek silindiri (Träger) ve
    cıvatalı uç flanşları, tutma kolu (Haltegriff), tutma gözü (Halteöse), sol yüzünde kablo."""
    # kaputa oturan eyer: kutunun iki yanında cıvatalı
    xarc(g, TY, 0.0, OR + 0.006, OR + 0.016, 0.005, 0.145, 18, 52, n=8)
    for f in (25, 45):
        y, z = phi_at(OR + 0.016, f, TY, 0.0)
        for xx in (0.012, 0.138):
            hexnut(g, (xx, y, z), Vector((0, math.sin(math.radians(f)), -math.cos(math.radians(f)))), 0.011, washer=False)
    # kutu gövde (yan kesit z, y): ön ucu kaputun içinde, arka ucu göbeğin içinde
    FB, FT, RT, RB = (-0.30, 1.10), (-0.22, 1.32), (-1.00, 1.535), (-1.02, 1.445)
    XL, XR = 0.13, 0.02
    plate(Split(g), [FB, FT, RT, RB], [], XR, XL, 'zy', bev=0.006)
    tt = (RT[1] - FT[1]) / (FT[0] - RT[0])
    th = math.atan(tt)

    def ytop(z):
        return FT[1] + (FT[0] - z) * tt

    def ybot(z):
        return FB[1] + (FB[0] - z) * (RB[1] - FB[1]) / (FB[0] - RB[0])

    def mid(z):
        return (ytop(z) + ybot(z)) / 2
    for xf, sx in ((XL, 1), (XR, -1)):
        with g.lvl(2):
            # ön yarıda beş pres kaburgası (foto 01, 02)
            for k in range(5):
                box(g, (xf + sx * 0.0015, mid(-0.37) + 0.025 + (k - 2) * 0.026, -0.37), (0.003, 0.009, 0.19), bev=0.0012, M=Rx(th))
        with g.lvl(1):
            # arka yarıda kabarık kapak, dört perçin
            zc = -0.67
            box(g, (xf + sx * 0.0015, mid(zc), zc), (0.003, 0.085, 0.15), bev=0.002, M=Rx(th))
        with g.lvl(2):
            for (dz, dy) in ((-0.06, -0.03), (0.06, -0.03), (-0.06, 0.03), (0.06, 0.03)):
                rivet(g, (xf + sx * 0.003, mid(zc + dz) + dy, zc + dz), (sx, 0, 0), 0.0045)
    # üstte boru çerçeve (şekil 16): dört kısa ayak, dikdörtgen halka ve orta çubuk
    with g.lvl(1):
        h = 0.034
        for xx in (0.035, 0.115):
            for zz in (-0.27, -0.53):
                cylp(g, (xx, ytop(zz) - 0.004, zz), (xx, ytop(zz) + h, zz), 0.0065, n=8)
        ring = [(0.035, -0.27), (0.115, -0.27), (0.115, -0.53), (0.035, -0.53), (0.035, -0.27)]
        tube_segs(g, [(xx, ytop(zz) + h, zz) for (xx, zz) in ring], 0.0065, cls=PAINT, n=8)
        cylp(g, (0.035, ytop(-0.40) + h, -0.40), (0.115, ytop(-0.40) + h, -0.40), 0.0055, n=8)
    # göbek silindiri (Träger) ve cıvatalı uç flanşları
    cyl(g, (0.04, PYY, PZ), 0.055, 0.24, 'x', n=28, bev=0.004)
    for s in (-1, 1):
        cyl(g, (0.04 + s * 0.121, PYY, PZ), 0.066, 0.012, 'x', n=28, bev=0.002)
    with g.lvl(2):
        bolt_ring(g, (-0.087, PYY, PZ), (-1, 0, 0), 0.054, 8, 0.009, a0=0.2)
    cyl(g, (-0.087, PYY, PZ), 0.03, 0.006, 'x', n=16, bev=0.0015)
    # kolun döndüğü parlak mil ucu (kapak ile kol bileziği arasında görünür)
    cyl(g, (0.1705, PYY, PZ), 0.03, 0.015, 'x', BRIGHT_C, BRIGHT, n=16)
    red_fitting(g, (0.04, PYY + 0.055, PZ), (0, 1, 0))
    # tutma kolu (Haltegriff): kutunun sağ yüzünde bükük boru
    with g.lvl(1):
        za, zb = -0.485, -0.785
        p0, p1 = Vector((XR, mid(za), za)), Vector((XR, mid(zb), zb))
        d = (p1 - p0).normalized()
        out = Vector((-0.07, 0, 0))
        tube_segs(g, [p0 + Vector((0.004, 0, 0)), p0 + out + d * 0.03, p1 + out - d * 0.03, p1 + Vector((0.004, 0, 0))], 0.011, cls=PAINT, n=10)
        # tutma gözü (Halteöse): göbeğin sağ ucunda
        torus(g, (-0.09, PYY - 0.085, PZ - 0.02), 'x', 0.022, 0.006, n=16, m=6)
        box(g, (-0.084, PYY - 0.058, PZ - 0.02), (0.012, 0.03, 0.02))
        # sol yüzde kablo (nişangâhtan anahtar kutusuna)
        cable(g, (XL + 0.0095, mid(-0.93) + 0.01, -0.93), (XL + 0.0095, ybot(-0.42) + 0.03, -0.42), 0.012, 0.006, lvl=1)


def layer_seat(g):
    """Nişancı oturağı (Richtsitz): oturak kolu (Sitzarm), salıncak kolları (Schwenkarme), kol (Hebel), kızak (Führung),
    dayak (Anschlag), dişli yay (Zahnbogen des Sitzlagers), çanak ve kavisli arkalık (Rückenlehne)."""
    # oturak kolu: arka duvardan arkaya (alt yüzü yerden 635 mm: şekil 4)
    box(g, (0, 0.66, -0.67), (0.06, 0.05, 0.62), bev=0.006)
    box(g, (0, 0.66, -0.38), (0.16, 0.07, 0.04), bev=0.006)
    for s in (-1, 1):
        hexnut(g, (s * 0.06, 0.68, -0.40), (0, 0, -1), 0.011, washer=False)
    # kızak (Führung) ve dayak (Anschlag)
    box(g, (0, 0.66, -0.84), (0.075, 0.064, 0.08), bev=0.005)
    with g.lvl(1):
        box(g, (0, 0.698, -0.90), (0.04, 0.016, 0.016), D, STEEL, bev=0.002)
        hexnut(g, (0.0375, 0.66, -0.84), (1, 0, 0), 0.012, washer=False)
    # mafsal bloğu, pimi
    box(g, (0, 0.665, -0.97), (0.12, 0.06, 0.06), bev=0.006)
    cyl(g, (0, 0.675, -0.97), 0.008, 0.16, 'x', BRIGHT_C, BRIGHT, n=8, lvl=1)
    # salıncak kolları
    for s in (-1, 1):
        box(g, (s * 0.068, 0.715, -0.99), (0.012, 0.10, 0.03), bev=0.003, M=Rx(math.radians(-14)))
    # dişli yay (altta, arkaya) ve kol
    gear_sector(g, (0.07, 0.675, -0.97), (1, 0, 0), 0.10, 0.008, math.radians(-120), math.radians(-30), 12, 0.008, col=STEEL_C, cls=STEEL,
                web=0.07, lvl=1)
    with g.lvl(1):
        lever(g, (0.08, 0.68, -0.94), (0.13, 0.66, -0.86), 0.006, knob=0.012)
    # oturak çanağı
    box(g, (0, 0.755, -1.00), (0.16, 0.02, 0.14), bev=0.004)
    pan_seat(g, (0, 0.785, -1.00), w=0.34, d=0.31)
    # arkalık: iki dikme sacın arkasında (dış yüzüne değer), kavisli sac, üstte kıvrık kenar; cıvata başları sacın iç yüzünde
    zb = -0.95 - math.sqrt(0.289 ** 2 - 0.12 ** 2)
    for s in (-1, 1):
        tube_segs(g, [(s * 0.075, 0.755, -1.06), (s * 0.12, 0.80, -1.17), (s * 0.12, 0.85, zb), (s * 0.12, 1.035, zb)], 0.011,
                  cls=PAINT, n=8)
    lathe(Split(g), (0, 0, -0.95), 'y', [(0.272, 0.86), (0.278, 0.86), (0.278, 1.04), (0.272, 1.04)], n=20, closed=True,
          a0=math.radians(44), a1=math.radians(136))
    torus(g, (0, 1.043, -0.95), 'y', 0.275, 0.007, n=20, m=6, a0=math.radians(44), a1=math.radians(136))
    with g.lvl(2):
        zi = -0.95 - math.sqrt(0.272 ** 2 - 0.12 ** 2)
        for s in (-1, 1):
            nin = Vector((-s * 0.12, 0, -(zi + 0.95))).normalized()     # sacın iç yüzünden eksene doğru
            for yy in (0.90, 1.00):
                hexnut(g, (s * 0.12, yy, zi), tuple(nin), 0.010, washer=False)


def platform(g, s):
    """Platform yarısı: çerçeve, alt kirişler, dört ahşap çıta (dış yarısı menteşeyle kalkar: TM şekil 8 no 3), menteşeler, iç
    kenarda cıvatalar (platform yarısı vidalı: şekil 8 no 18)."""
    out = fillet_poly([(0.32, -0.24), (0.815, -0.24), (0.815, -0.655), (0.665, -0.81), (0.32, -0.81)], 0.05, 3)
    out = [(s * x, z) for (x, z) in out]
    if s < 0:
        out = out[::-1]
    pts = [Vector((x, 0.30, z)) for (x, z) in out] + [Vector((out[0][0], 0.30, out[0][1]))]
    sweep(g, pts, [(-0.022, 0.0), (0.022, 0.0), (0.022, 0.03), (-0.022, 0.03)], up=(0, 1, 0), caps=False)
    for zz in (-0.45, -0.66):
        box(Drop(g, (0, -1, 0)), (s * 0.565, 0.31, zz), (0.47, 0.02, 0.03))
    box(Drop(g, (0, -1, 0)), (s * 0.56, 0.31, -0.525), (0.03, 0.02, 0.55))
    # çıtalar: iç yarıda iki, menteşeli dış yarıda iki
    for (xa, xb, zb) in ((0.345, 0.437, -0.785), (0.447, 0.539, -0.785), (0.583, 0.675, -0.775), (0.685, 0.777, -0.69)):
        # altı silinir, kenarları 40°'de kopar: uzak görünüşte çıta düzleşip ters yüzü kalmasın (güverte delik görünüyordu)
        box(Split(Drop(g, (0, -1, 0)), 40.0), (s * (xa + xb) / 2, 0.3425, (-0.262 + zb) / 2), (xb - xa, 0.025, -0.262 - zb), WOOD_C, WOOD,
            bev=0.004, pat=P_PLANK)
        for zz in (-0.29, -0.52, zb + 0.03):
            for dx in (-0.025, 0.025):
                hexnut(g, (s * ((xa + xb) / 2 + dx), 0.355, zz), (0, 1, 0), 0.011, col=STEEL_C, cls=STEEL, washer=False)
    with g.lvl(1):
        for zz in (-0.31, -0.70):
            hinge(g, (s * 0.561, 0.338, zz), 'z', 0.009, 0.07, knuckles=3)
    # iç kenarda cıvatalar
    for zz in (-0.28, -0.42, -0.56, -0.70, -0.79):
        hexnut(g, (s * 0.32, 0.33, zz), (0, 1, 0), 0.012, washer=False)


MAG_IN_RACK = Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
RACK_EMPTY = {1, 4}


def rack(g, s):
    """Şarjör rafı (Magazinlager, TM şekil 9 no 24): dışı açık tarak (foto 01, 02, 03, 12; şekil 9 ve 14). İç duvar dik; ön, arka
    duvar ve yedi ara levha dik yamuk (dış kenarı eğik: üstü içte, altı dışta; şekil 9, foto 03), uç duvarların eğik kenarı kıvrık
    ve perçinli; her gözün dibinde ahşap oturak (Holzfutter, şekil 14 no 16), üst iç köşede ağzı oyuk ahşap başlık (foto 01, 02);
    eğik dip, dış altta bağlama şeridi. Arka iç köşede eğik çubuğun borusu (Aufnahme für Winkelstock, şekil 9 no 23), ön duvarın
    önünde ağzı açık ikinci boru (foto 01, 02, 03, 12; adı belgesiz). Altı şarjör dik durur (ikisi toplarda), üst dış köşeleri
    eğik kenardan taşar (foto 03, 12). Ön altında menteşeli ayak dayanağı (Fussstütze, şekil 14 no 17)."""
    xa, xb, xe = 0.405, 0.645, 0.535
    zf, zr = 0.338, -0.233
    yf, yr, yt = 0.335, 0.365, 0.62
    foot = 0.045
    pitch = (zf - zr) / 8
    tn = (yr - yf) / (zf - zr)
    slope = math.atan(tn)

    def yb_at(z):
        return yf + (zf - z) * tn

    def trap(z):
        yb = yb_at(z)
        return [(s * xa, yb), (s * xb, yb), (s * xb, yb + foot), (s * xe, yt), (s * xa, yt)]
    # iç duvar ve eğik dip
    plate(Split(g), [(zf, yf), (zr, yr), (zr, yt), (zf, yt)], [], s * xa, s * (xa - 0.004), 'zy', bev=0.001)
    with g.at(Tr(s * (xa + xb) / 2, 0, 0)):
        bot = [(-(xb - xa) / 2, zr), ((xb - xa) / 2, zr), ((xb - xa) / 2, zf), (-(xb - xa) / 2, zf)]
        plate(Split(g), bot, [], 0.0, 0.004, 'xz', M=Tr(0, yf, zf) @ Rx(slope) @ Tr(0, 0, -zf))
    # ön, arka duvar ve ara levhalar (dik yamuk)
    for k in range(9):
        zc = zf - k * pitch
        end = k in (0, 8)
        t = 0.002 if end else 0.0025
        plate(Split(g), trap(zc), [], zc - t, zc + t, 'xy', bev=0.0012, lvl=None if end else 1)
    # uç duvarların eğik kenarı dışa kıvrık, üstünde üç perçin
    for (zz, dz) in ((zf, 1.0), (zr, -1.0)):
        p1, p2 = Vector((s * xb, yb_at(zz) + foot)), Vector((s * xe, yt))
        e = (p2 - p1)
        L = e.length
        e.normalize()
        nrm = Vector((e.y, -e.x))
        if nrm.x * s < 0:
            nrm = -nrm
        mid = (p1 + p2) / 2 + nrm * 0.0015
        box(g, (mid.x, mid.y, zz + dz * 0.008), (L, 0.003, 0.016), M=Rz(math.atan2(e.y, e.x)))
        with g.lvl(2):
            for f in (0.22, 0.5, 0.78):
                q = p1 + e * (L * f) - nrm * 0.012
                rivet(g, (q.x, q.y, zz + dz * 0.002), (0, 0, dz), 0.004)
    # gözler: dipte ahşap oturak, üst iç köşede ağzı oyuk ahşap başlık
    gap = pitch - 0.005
    with g.lvl(1):
        for k in range(8):
            zc = zf - (k + 0.5) * pitch
            yb = yb_at(zc) + 0.004
            box(g, (s * (xa + xb) / 2, yb + 0.014, zc), (xb - xa - 0.004, 0.028, gap - 0.003), WOOD_C, WOOD, bev=0.002)
            box(g, (s * (xa + 0.021), yt - 0.012, zc), (0.038, 0.034, gap - 0.004), WOOD_C, WOOD, bev=0.002)
            with g.lvl(2):
                box(Drop(g, (-s, 0, 0)), (s * (xa + 0.0405), yt - 0.012, zc), (0.002, 0.016, gap * 0.45), 0x1A1712, WOOD)
    # dış altta bağlama şeridi (levha ayaklarını tutar)
    box(g, (s * (xb + 0.0025), (yf + yr) / 2 + 0.022, (zf + zr) / 2), (0.005, 0.040, zf - zr + 0.006), bev=0.0012, M=Rx(slope))
    with g.lvl(1):
        cylp(g, (s * xa, yt, zr), (s * xa, yt, zf), 0.005, n=8)
    # şarjörler: besleme ağzı aşağıda (oturakta), eni yanal, ağız tarafı geride
    with g.lvl(1):
        for k in range(8):
            if k in RACK_EMPTY:
                continue
            zc = zf - (k + 0.5) * pitch
            mag20(g, Tr(s * (xa + xb) / 2, yb_at(zc) + 0.032, zc) @ MAG_IN_RACK, ribs=False)
    # arka iç köşede eğik çubuğun borusu ve çubuk (şekil 9 no 23)
    xw = s * (xa + 0.026)
    cylp(g, (xw, 0.35, zr - 0.02), (xw, 0.665, zr - 0.02), 0.016, n=12)
    for yy in (0.40, 0.58):
        box(g, (xw, yy, zr - 0.006), (0.03, 0.02, 0.012))
    with g.lvl(1):
        tube_segs(g, [(xw, 0.64, zr - 0.02), (xw, 0.70, zr - 0.02), (xw, 0.715, zr - 0.04), (xw, 0.715, zr - 0.10)], 0.0065, STEEL_C, STEEL, n=8)
    # ön duvarın önünde ağzı açık boru (foto 01, 02, 03, 12), iki kelepçeyle duvara bağlı
    xq, zq = s * 0.50, zf + 0.026
    lathe(g, (xq, 0.0, zq), 'y', [(0.0, 0.322), (0.019, 0.322), (0.019, 0.60), (0.0155, 0.60), (0.0155, 0.42), (0.0, 0.42)], n=14)
    with g.lvl(1):
        for yy in (0.40, 0.555):
            box(g, (xq, yy, zf + 0.009), (0.03, 0.018, 0.018), bev=0.002)
            with g.lvl(2):
                hexnut(g, (xq, yy, zf + 0.018), (0, 0, 1), 0.011, washer=False)
    # rafın ön desteği: iç duvarın altından dış duvara köşebent (kesit basit L: eskiden iç köşe yanlış sıradaydı, kesit kendini
    # kesiyor, iki kanattan biri içe dönük çıkıyordu; kesit41.py denetimi)
    with g.lvl(1):
        sweep(g, [Vector((s * (xa + 0.02), yf - 0.002, 0.30)), Vector((s * 0.199, 0.27, 0.30))], [(0.0, 0.004), (0.025, 0.004), (0.025, 0.0), (0.004, 0.0),
                                                                                                (0.004, -0.025), (0.0, -0.025)], up=(0, 1, 0))
    # ayak dayanağı (Fussstütze): rafın ön altında iki menteşe, öne açık U boru
    tube_segs(g, [(s * 0.45, 0.335, zf + 0.004), (s * 0.45, 0.312, 0.50), (s * 0.62, 0.312, 0.50), (s * 0.62, 0.335, zf + 0.004)], 0.0115, cls=PAINT,
              n=8)
    with g.lvl(1):
        for xx in (0.45, 0.62):
            hinge(g, (s * xx, 0.335, zf + 0.006), 'x', 0.013, 0.03, knuckles=2)
        cylp(g, (s * 0.45, 0.312, 0.44), (s * 0.62, 0.312, 0.44), 0.008, n=8)


def loader_seat(g, s):
    """Doldurucu oturağı (Ladesitz): menteşeli boru ayak, tutamak, çanak ve alçak kavisli arkalık (dış yanda)."""
    c = (s * 0.985, 0.585, -0.25)
    pan_seat(g, c, yaw=-s * math.pi / 2, w=0.26, d=0.30)
    box(g, (s * 0.985, 0.56, -0.25), (0.09, 0.018, 0.12), bev=0.003)
    tube_segs(g, [(s * 0.79, 0.335, -0.27), (s * 0.88, 0.40, -0.265), (s * 0.95, 0.50, -0.255), (s * 0.975, 0.556, -0.25)], 0.016, cls=PAINT, n=10)
    hinge(g, (s * 0.79, 0.335, -0.27), 'z', 0.018, 0.08, knuckles=3)
    with g.lvl(1):
        tube_segs(g, [(s * 0.87, 0.40, -0.25), (s * 0.87, 0.42, -0.21), (s * 0.91, 0.47, -0.21), (s * 0.925, 0.48, -0.245)], 0.0065, cls=PAINT, n=6)
    # alçak arkalık: dış yanda kavisli sac
    with g.at(Tr(s * 0.985, 0.0, -0.25)):
        a0, a1 = (math.radians(-38), math.radians(38)) if s > 0 else (math.radians(180 - 38), math.radians(180 + 38))
        lathe(Split(g), (0, 0, 0), 'y', [(0.118, 0.61), (0.124, 0.61), (0.124, 0.70), (0.118, 0.70)], n=10, closed=True, a0=a0, a1=a1)
        torus(g, (0, 0.703, 0), 'y', 0.121, 0.006, n=10, m=6, a0=a0, a1=a1)
        cylp(g, (s * 0.10, 0.575, 0.0), (s * 0.121, 0.64, 0.0), 0.009, n=8)


# ================================================================ beşik (pitch, muyluya göre)
def mag20(g, M, lvl=None, ribs=True, rib_lvl=1):
    """20 fişeklik yassı şarjör (siyah boyalı, oluklu): yerel x besleme ucundan dışa (0..0.32), z en (±0.115), y kalınlık (aa20).
    Gövdeye değen gizli yüzler silinir."""
    with g.at(M):
        box(g, (0.17, 0, 0), (0.30, 0.058, 0.23), MAG, BLACK, bev=0.006, lvl=lvl)
        box(Drop(g, (1, 0, 0)), (0.011, 0, 0.0), (0.022, 0.046, 0.21), MAG, BLACK, bev=0.003, lvl=lvl)
        box(Drop(g, (-1, 0, 0)), (0.316, 0, 0), (0.012, 0.064, 0.236), MAG, BLACK, bev=0.003, lvl=lvl)
        if ribs:
            with g.lvl(max(rib_lvl, lvl or 0)):
                for sy in (-1, 1):
                    for k in range(5):
                        box(Drop(g, (0, -sy, 0)), (0.17, sy * 0.0305, -0.08 + 0.04 * k), (0.26, 0.004, 0.009), MAG, BLACK)
            with g.lvl(1):
                box(Drop(g, (-1, 0, 0)), (0.325, 0, 0), (0.012, 0.02, 0.06), MAG, BLACK, bev=0.002)


def gun(g, sx, gy):
    """Bir 2 cm Flak 38 (aa20.py'nin kovanı, namlu eksenine göre, 8 cm öne): sx = 1 sol çift, −1 sağ çift (kendi ekseninde ters)."""
    M = Tr(sx * GX, gy, 0.0) @ (Rz(math.pi) if sx < 0 else Matrix.Identity(4))
    with g.at(M):
        lathe(g, (0, 0, 0), 'z', [(0.0, 0.38), (0.046, 0.38), (0.046, 0.3035), (0.050, 0.2995), (0.050, 0.2805), (0.046, 0.2765),
                                  (0.046, 0.24)], n=20)
        lathe(g, (0, 0, 0), 'z', [(0.046, 0.24), (0.046, -0.2665), (0.050, -0.2705), (0.050, -0.2895), (0.046, -0.2935), (0.046, -0.35)], n=12,
              a0=math.radians(-16), a1=math.radians(196))
        lathe(g, (0, 0, 0), 'z', [(0.046, -0.35), (0.046, -0.48)], n=20)
        # kovan kutusu: dış yüzü yerel x 0,06'da (100°'de sağ üst topun kutusu rafın iç duvarının 4 mm yanından geçer)
        box(g, (0.0, -0.055, -0.055), (0.12, 0.09, 0.61), bev=0.008)
        box(g, (0.079, -0.044, 0.08), (0.038, 0.076, 0.26), bev=0.004)
        box(g, (-0.079, -0.045, 0.085), (0.038, 0.06, 0.12), D, STEEL, bev=0.004)
        lathe(g, (0, 0, -0.48), 'z', [(0.046, 0.0), (0.050, -0.006), (0.050, -0.040), (0.044, -0.052), (0.026, -0.060), (0.0, -0.062)], n=20)
        box(Drop(g, (0, -1, 0)), (0, 0.050, -0.08), (0.022, 0.012, 0.62), bev=0.003)
        with g.lvl(1):
            lever(g, (0, 0.046, -0.465), (0, 0.105, -0.505), 0.006, knob=0.013)
            box(g, (0.0815, -0.004, 0.14), (0.02, 0.008, 0.05), D, STEEL)
        bolt_line(g, (0.061, -0.025, -0.32), (0.061, -0.025, -0.12), 3, (1, 0, 0), 0.010)
        bolt_line(g, (-0.061, -0.025, -0.32), (-0.061, -0.025, -0.12), 3, (-1, 0, 0), 0.010)
        # namlu ceketi ve ön bileziği (arka bilezik kuşağın göbeğinde)
        cyl(g, (0, 0, 0.57), 0.0425, 0.42, 'z', n=20)
        cyl(g, (0, 0, 0.758), 0.048, 0.044, 'z', n=20, bev=0.004)
        with g.lvl(1):
            box(g, (-0.05, 0, 0.72), (0.014, 0.02, 0.04), D, STEEL, bev=0.002)
            cylp(g, (-0.056, 0, 0.72), (-0.075, -0.02, 0.72), 0.005, D, STEEL, n=6)
        mag20(g, Tr(0.08, -0.045, 0.08), rib_lvl=1)
        # kovan ağzından kapağın oyuğuna kısa oluk
        box(g, (-0.105, -0.045, 0.085), (0.014, 0.05, 0.10), D, STEEL)
    g.oil.append(((sx * GX + TY * 0, TY + gy, -0.42), 0.06))


def cradle_covers(g):
    """Beşik kapakları (Deckel der Wiege): dış duvarların dışında; cıvata çemberi, göbek, kırmızı yağlama nipelleri; solda kilit
    pimleri (Zurrbolzen) ve emniyet mandalı (Rasthebel), sağda krank kolu (Kurbelarm) ve kilit (Sperre)."""
    for s in (-1, 1):
        prof = [(0.0, CV0), (CVR, CV0), (CVR, 0.222), (0.303, 0.231), (0.288, 0.231), (0.283, CV1), (0.11, CV1), (0.104, 0.231), (0.098, 0.240),
                (0.085, 0.244), (0.0, 0.244)]
        lathe(Drop(g, (-s, 0, 0)), (0, 0, 0), 'x', [(r, s * t) for (r, t) in prof], n=56)
        bolt_ring(g, (s * 0.231, 0, 0), (s, 0, 0), 0.296, 12, 0.012, a0=0.26)
        bolt_ring(g, (s * CV1, 0, 0), (s, 0, 0), 0.14, 8, 0.011, a0=0.2)
        hexnut(g, (s * 0.244, 0, 0), (s, 0, 0), 0.04, washer=False)
        red_fitting(g, (s * 0.2485, 0.03, 0.03), (s, 0, 0))
        g.oil.append(((s * 0.215, TY + 0.0, 0.0), 0.34))
    # sol kapak: kilit pimleri (Zurrbolzen), emniyet mandalı (Rasthebel)
    for f in (200, 214):
        y, z = phi_at(0.19, f)
        cyl(g, (CV1 + 0.012, y, z), 0.016, 0.024, 'x', n=12, bev=0.002)
        knob(g, (CV1 + 0.024, y, z), (1, 0, 0), 0.012, 0.014, lvl=1)
    y, z = phi_at(0.15, 182)
    with g.lvl(1):
        cyl(g, (CV1 + 0.006, y, z), 0.012, 0.012, 'x', n=10)
        lever(g, (CV1 + 0.012, y, z), (CV1 + 0.03, y - 0.05, z + 0.025), 0.006, knob=0.011)
    # sağ kapak: krank kolu (Kurbelarm, ön üstte) ve kilit (Sperre, altta)
    ya, za = phi_at(0.06, 135)
    y1, z1 = phi_at(0.20, 135)
    sweep(g, [Vector((-CV1 - 0.008, ya, za)), Vector((-CV1 - 0.008, y1, z1))], [(-0.022, -0.008), (0.022, -0.008), (0.022, 0.008), (-0.022, 0.008)],
          up=(1, 0, 0))
    cyl(g, (-CV1 - 0.013, y1, z1), 0.022, 0.026, 'x', n=14, bev=0.002)
    cyl(g, (-CV1 - 0.03, y1, z1), 0.007, 0.03, 'x', BRIGHT_C, BRIGHT, n=8, lvl=1)
    hexnut(g, (-CV1 - 0.026, y1, z1), (-1, 0, 0), 0.016, col=STEEL_C, cls=STEEL, washer=False)
    y2, z2 = phi_at(0.255, 252)
    box(g, (-CV1 - 0.012, y2, z2), (0.024, 0.03, 0.05), bev=0.004)
    with g.lvl(1):
        lever(g, (-CV1 - 0.024, y2, z2), (-CV1 - 0.03, y2 - 0.05, z2 + 0.03), 0.006, knob=0.011)


def lagerbock(g):
    """Kumanda çubuğunun yatağı (Lagerbock): sol taşıyıcı levhada dışa uzanan kulak, göbek, parlak pim, somun ve kopilya."""
    f, R = 150.8, math.hypot(*ARM)
    q = [phi_at(0.27, f - 9), phi_at(0.27, f + 9), phi_at(R + 0.024, f + 4.5), phi_at(R + 0.024, f - 4.5)]
    plate(Split(g), [(z, y) for (y, z) in q], [], WEB1, WEB1 + 0.009, 'zy', bev=0.002)
    y, z = ARM
    cyl(g, (WEB1 + 0.008, y, z), 0.024, 0.017, 'x', n=16, bev=0.002)
    cyl(g, (0.2205, y, z), 0.0065, 0.069, 'x', BRIGHT_C, BRIGHT, n=10)
    hexnut(g, (0.198, y, z), (-1, 0, 0), 0.016, col=STEEL_C, cls=STEEL, washer=False)
    with g.lvl(1):
        cyl(g, (0.1875, y, z), 0.0016, 0.03, 'y', BRIGHT_C, BRIGHT, n=6)
    g.oil.append(((RODX, TY + y, z), 0.04))


def gun_carriers(g):
    """Her yanda kapağın dışında kızak taşıyan levha, perçinli kavisli kuşak ve ceketlerin arka bilezikleri, dört kızak (Schlitten)
    ve üstlerinde geri tepme tamponları (Rücklaufeinrichtung, TM şekil 8 no 9)."""
    fu = 180 - math.degrees(math.asin(GY / 0.409))
    fl = 180 + math.degrees(math.asin(GY / 0.409))
    pieces = [(92, fu - 9.0), (fu + 8.4, fl - 8.4), (fl + 9.0, 226)]
    for s in (-1, 1):
        # taşıyıcı levha
        plate(Split(g), sector_zy(0.24, 0.41, 92, 226, 20), [], s * WEB0, s * WEB1, 'zy', bev=0.002)
        for f in (100, 128, 172, 200, 220):
            y, z = phi_at(0.27, f)
            hexnut(g, (s * WEB1, y, z), (s, 0, 0), 0.011, washer=False)
        # kuşak ve iç flanşı
        for (a, b) in pieces:
            xarc(Split(g), 0, 0, 0.405, 0.413, s * 0.268, s * 0.406, a, b, n=max(3, int((b - a) / 5)))
            xarc(Split(g), 0, 0, 0.395, 0.413, s * WEB1, s * 0.268, a, b, n=max(3, int((b - a) / 5)))
            with g.lvl(2):
                for xx in (0.278, 0.396):
                    nr = max(2, int((b - a) / 9))
                    for k in range(nr):
                        y, z = phi_at(0.413, a + 3 + (b - a - 6) * k / max(1, nr - 1))
                        rivet(g, (s * xx, y, z), (0, y / 0.413, z / 0.413), 0.0045)
        # kuşağın uç kulakları (levhaya)
        for f in (92, 226):
            plate(g, sector_zy(0.30, 0.413, f - 1.5 if f == 92 else f - 0.5, f + 0.5 if f == 92 else f + 1.5, 1), [], s * WEB1, s * 0.30, 'zy')
        # ceketlerin arka bilezikleri (kuşağın göbekleri)
        for gy in (GY, -GY):
            cyl(g, (s * GX, gy, 0.384), 0.060, 0.046, 'z', n=22, bev=0.004)
            red_fitting(g, (s * GX, gy + 0.060, 0.384), (0, 1, 0))
        # kızaklar: kovan ağzının karşı yanında (sol çiftte namlunun üstü, sağda altı); tamponlar her topun üstünde
        for gy in (GY, -GY):
            y0 = gy + 0.005 if s > 0 else gy - 0.065
            box(g, (s * 0.28, y0 + 0.03, 0.015), (0.05, 0.06, 0.97), bev=0.004)
            red_fitting(g, (s * 0.268, y0 + (0.06 if s > 0 else 0.0), 0.30), (0, 1 if s > 0 else -1, 0))
            g.oil.append(((s * 0.28, TY + y0 + 0.03, 0.0), 0.12))
            yb = gy + 0.075
            cylp(g, (s * 0.262, yb, -0.32), (s * 0.262, yb, -0.04), 0.016, n=12)
            with g.lvl(1):
                for zz in (-0.32, -0.04):
                    cyl(g, (s * 0.262, yb, zz), 0.019, 0.012, 'z', n=12, bev=0.002)
                cyl(g, (s * 0.262, yb, -0.18), 0.018, 0.02, 'z', n=12, bev=0.002)
            g.oil.append(((s * 0.262, TY + yb, -0.30), 0.04))


def cradle(g):
    with g.part('pitch'):
        counted(g, cradle_covers)
        counted(g, lagerbock)
        counted(g, gun_carriers)
        for (sx, gy) in ((1, GY), (1, -GY), (-1, GY), (-1, -GY)):
            counted(g, gun, sx, gy)
    with g.part('recoil'):
        for (tx, ty, tz) in TIPS:
            cylp(g, (tx, ty, 0.74), (tx, ty, 1.535), 0.0235, r2=0.0207, n=16)
            # alev gizleyici (Mündungsfeuerdämpfer, ref 01, 05): arkada kilit bileziği, öne genişleyen delikli koni, ince ağız, içi
            # namluya daralan koni (ön yüzü TIPS'te, 1,71)
            lathe(g, (tx, ty, 1.53), 'z', [(0.0207, 0.0), (0.0256, 0.003), (0.026, 0.036), (0.0238, 0.041), (0.0236, 0.047), (0.0302, 0.174),
                                           (0.0312, 0.177), (0.0312, 0.18), (0.0272, 0.18), (0.0222, 0.125), (0.0108, 0.06), (0.0, 0.06)],
                  D, STEEL, n=16)
            with g.lvl(1):
                # süngü kilidinin iki kulağı
                for a in (0.0, math.pi):
                    box(g, (tx + 0.0272 * math.cos(a), ty + 0.0272 * math.sin(a), 1.549), (0.004, 0.012, 0.03), D, STEEL, M=Rz(a), bev=0.001)
            with g.lvl(2):
                # üç sıra gaz deliği (ref 05: koni boyunca sıra sıra küçük delik)
                for a in (math.pi / 2, math.pi / 2 + 2.0944, math.pi / 2 - 2.0944):
                    for k in range(5):
                        t = 0.07 + 0.022 * k
                        rr = 0.0236 + (0.0302 - 0.0236) * (t - 0.047) / 0.127 - 0.0006
                        box(Drop(g, (-math.cos(a), -math.sin(a), 0)), (tx + rr * math.cos(a), ty + rr * math.sin(a), 1.53 + t),
                            (0.002, 0.0055, 0.0055), 0x0E0F10, STEEL, M=Rz(a))


# ================================================================ kumanda çubuğu (la0/lb0) ve nişangâh kolu (lp0)
def rod(g):
    yb, zb = TY + ARM[0], ARM[1]
    B = Vector((RODX, yb, zb))
    u = Vector((0.0, PYY - TY, PZ)).normalized()          # B'den E'ye (paralelkenar: T→P'ye paralel)
    L = math.hypot(PYY - TY, PZ)
    E = B + u * L
    A = B + u * 150.0
    la, lb = g.link(tuple(A), tuple(B))
    with g.part(lb):
        # çubuk: iki uçta göz, ortada boru, gerdirme somunu
        cylp(g, B + u * 0.03, E - u * 0.03, 0.0105, n=12)
        for (P0, sgn) in ((B, 1), (E, -1)):
            cyl(g, tuple(P0), 0.019, 0.02, 'x', n=16, bev=0.002)
            cylp(g, P0 + u * (0.012 * sgn), P0 + u * (0.045 * sgn), 0.012, n=12, r2=0.0105)
        with g.lvl(1):
            cyl(g, tuple(B + u * 0.55), 0.015, 0.05, u, n=6)
            for t in (0.52, 0.58):
                hexnut(g, tuple(B + u * t), tuple(u if t > 0.55 else -u), 0.02, washer=False)
    with g.part(la):
        # gizli takoz: çubuğun içinde (B'den 0,90 m); A 150 m uzakta olduğundan yükselişle çubuk boyunca 0,74..1,06 m arasında kayar
        box(g, tuple(B + u * 0.90), (0.008, 0.008, 0.02), M=frame(u))
    return E


def sight_arm(g, E):
    lp = g.parallel((PX, PYY, PZ))
    with g.part(lp):
        # göbek bileziği taşıyıcının sol ucunda
        cyl(g, (0.187, PYY, PZ), 0.072, 0.03, 'x', n=28, bev=0.004)
        bolt_ring(g, (0.202, PYY, PZ), (1, 0, 0), 0.055, 6, 0.010, a0=0.3)
        # kol (Schwenkarm, şekil 16 no 11; foto 02): göbekten göze daralan geniş sac (alt ön köşesinde nişangâh başlığı), kenarları
        # flanşlı
        dz, dy = ARM[1], ARM[0]
        lo = [(PZ + 0.10, PYY - 0.07), (PZ + 0.30, PYY + 0.025), (PZ + dz, PYY + dy - 0.065)]
        poly = [(PZ - 0.07, PYY - 0.03), (PZ, PYY - 0.075)] + lo + [
                (PZ + dz + 0.03, PYY + dy - 0.03), (PZ + dz + 0.03, PYY + dy + 0.03), (PZ + dz - 0.02, PYY + dy + 0.035),
                (PZ + 0.12, PYY + 0.10), (PZ, PYY + 0.075), (PZ - 0.07, PYY + 0.03)]
        poly = fillet_poly(poly, 0.03, 2)
        plate(Split(g), poly, [], 0.178, 0.194, 'zy', bev=0.002)
        with g.lvl(1):
            edge_band(g, lo, 0.174, 0.198, 0.008, poly=poly, px=(0.178, 0.194))
            edge_band(g, [(PZ + 0.12, PYY + 0.10), (PZ + dz - 0.02, PYY + dy + 0.035)], 0.174, 0.198, 0.008, poly=poly, px=(0.178, 0.194))
        # göz ve çubuğa pim
        cyl(g, (0.186, PYY + dy, PZ + dz), 0.026, 0.024, 'x', n=16, bev=0.002)
        cyl(g, (0.2025, PYY + dy, PZ + dz), 0.0065, 0.066, 'x', BRIGHT_C, BRIGHT, n=10)
        hexnut(g, (0.2355, PYY + dy, PZ + dz), (1, 0, 0), 0.016, col=STEEL_C, cls=STEEL, washer=False)
        sight_head(g)


def sight_head(g):
    """Flakvisier 40 başlığı (Visierkopf 38/40, şekil 16): kolun sağ yüzünde gövde, üstte yağmur kapağı (Regenschutzkappe),
    arkaya nişancıya uzanan dürbün (Zielfernrohr) ve lastik göz kapağı, yan ve yükseliş düzeltme düğmeleri, baskı vidası, çeyrek
    daire yüzeyinin koruma kapağı, kablo."""
    hc = Vector((0.109, PYY + 0.127, PZ + 0.339))
    hx, hy, hz = 0.138, 0.16, 0.13
    box(Split(g), tuple(hc), (hx, hy, hz), bev=0.012, seg=2)
    box(Drop(g, (0, -1, 0)), (hc.x - 0.005, hc.y + hy / 2 + 0.03, hc.z + 0.005), (0.15, 0.06, 0.15), bev=0.008)
    with g.lvl(1):
        box(g, (hc.x - 0.005, hc.y + hy / 2 + 0.002, hc.z + 0.005), (0.156, 0.006, 0.156), bev=0.002)
    # dürbün: başlığın arkasından nişancıya
    e0 = Vector((hc.x - 0.02, hc.y - 0.035, hc.z - hz / 2))
    scope(g, e0 + Vector((0, 0, -0.26)), e0 + Vector((0, 0, 0.004)), 0.02)
    box(g, tuple(e0 + Vector((0, 0, -0.012))), (0.05, 0.05, 0.024), bev=0.004)
    # düğmeler: kolun yanında (yan düzeltme, yükseliş düzeltme), baskı vidası üstte
    knob(g, (hc.x - hx / 2, hc.y + 0.03, hc.z - 0.02), (-1, 0, 0), 0.016, 0.018)
    knob(g, (hc.x - hx / 2, hc.y - 0.035, hc.z + 0.03), (-1, 0, 0), 0.013, 0.016)
    with g.lvl(1):
        cylp(g, (hc.x + 0.03, hc.y + hy / 2 + 0.06, hc.z - 0.03), (hc.x + 0.03, hc.y + hy / 2 + 0.085, hc.z - 0.03), 0.006, STEEL_C, STEEL, n=8)
        box(g, (hc.x + 0.03, hc.y + hy / 2 + 0.09, hc.z - 0.03), (0.03, 0.008, 0.008), STEEL_C, STEEL)
    # çeyrek daire kapağı: başlığın önünde kavisli
    lathe(Split(g), (hc.x, hc.y - 0.02, hc.z + hz / 2), 'x', [(0.06, -0.05), (0.068, -0.05), (0.068, 0.05), (0.06, 0.05)], n=8, closed=True,
          a0=math.radians(100), a1=math.radians(175))
    tag1(g, (hc.x - hx / 2 - 0.0005, hc.y - 0.035, hc.z - 0.03), (-1, 0, 0), (0, 1, 0), 0.04, 0.03, rivets=False)
    for (yy, zz) in ((hc.y - hy / 2 + 0.012, hc.z - hz / 2 + 0.012), (hc.y - hy / 2 + 0.012, hc.z + hz / 2 - 0.012),
                     (hc.y + hy / 2 - 0.012, hc.z - hz / 2 + 0.012), (hc.y + hy / 2 - 0.012, hc.z + hz / 2 - 0.012)):
        hexnut(g, (hc.x + hx / 2, yy, zz), (1, 0, 0), 0.009, washer=False)
    with g.lvl(1):
        tube_segs(g, [(hc.x + 0.05, hc.y - hy / 2, hc.z - 0.03), (0.17, PYY + 0.06, PZ + 0.20), (0.17, PYY + 0.02, PZ + 0.09),
                      (0.17, PYY - 0.03, PZ + 0.03)], 0.006, BLACK_C, RUBBER, n=6)


# ================================================================ kurulum
def build(g):
    H.TRI.clear()
    H.COUNT.clear()
    H.FITS.clear()
    with g.part('base'):
        counted(g, lower_carriage)
        counted(g, rotating_ring)
        counted(g, carriers)
    with g.part('yaw'):
        counted(g, upper_carriage)
        counted(g, deflector)
        counted(g, equilibrator)
        counted(g, front_guard)
        counted(g, firing_shafts)
        counted(g, platform_brackets)
        counted(g, rear_deck)
        counted(g, rear_guards)
        counted(g, elevating_gear)
        counted(g, traverse_gear)
        counted(g, electrics)
        counted(g, sight_bracket)
        counted(g, layer_seat)
        for s in (1, -1):
            counted(g, platform, s)
            counted(g, rack, s)
            counted(g, loader_seat, s)
    cradle(g)
    E = rod(g)
    sight_arm(g, E)
    print('DOKUM ' + ' '.join(f'{n}={t}' for n, t in sorted(H.TRI, key=lambda x: -x[1])))
    print('SAY ' + ' '.join(f'{k}={v}' for k, v in sorted(H.COUNT.items())))


# ================================================================ boya kancası
def _h01(k):
    """Tohumlu 0..1 (şarjör başına ton)."""
    v = math.sin(k * 12.9898 + 78.233) * 43758.5453
    return v - math.floor(v)


def paint(P):
    """Topun kendi geçişleri (koşucunun genel eskitmesinden önce): takım tonları, şarjörlerin yaşı, dört namlunun isi, kovan
    oluğu, el ve ayak aşınması, parlamış çelik, basılan yerler, kriko tablalarında toprak, toz, pas, gres ve yağ."""
    print('GIZLI doku (AO dolduruldu)', unhide_ao(P))
    Q = Pnt(P)
    x, y, z, ny = Q.x, Q.y, Q.z, Q.ny
    cov = Q.cover
    nz = np.nonzero
    base, yaw = Q.part('base'), Q.part('yaw')
    gun = Q.part('pitch', 'recoil')
    pnt, blk, wood, stl = Q.cls == PAINT, Q.cls == BLACK, Q.cls == WOOD, Q.cls == STEEL
    boya = Q.mark(BOYA) & pnt
    guns = ((1, GY), (1, -GY), (-1, GY), (-1, -GY))
    zf, zr = 0.338, -0.233
    pitch_r = (zf - zr) / 8
    tn = (0.365 - 0.335) / (zf - zr)

    # 1) Takım tonları: aynı RAL 7021, başka boyama. Toplar fabrika işi (koyu, satine); platform yarıları ve raflar sahada
    #    rötuşlanmış (biraz açık ve sıcak).
    rec = np.zeros(cov.shape, bool)
    for (sx, gy) in guns:
        rec |= (np.hypot(x - sx * GX, y - (TY + gy)) < 0.085) & (z > -0.56) & (z < 0.40)
    jj = nz(boya & gun & rec)[0]
    Q.C[jj] *= 0.93
    Q.GL[jj] += 0.05
    plat = yaw & (np.abs(x) > 0.30) & (y < 0.36) & (z < -0.22) & (z > -0.83)
    racks = yaw & (np.abs(x) > 0.398) & (np.abs(x) < 0.66) & (y > 0.30) & (y < 0.63) & (z > -0.26) & (z < 0.40)
    for (m, f) in ((plat, (1.04, 1.03, 1.0)), (racks, (1.025, 1.02, 1.01))):
        jj = nz(boya & m)[0]
        Q.C[jj] *= np.array(f, np.float32)[None]

    # 2) Şarjörler: her biri başka yaşta (siyah boyanın tonu ve parlaklığı); dolduranın tuttuğu dış uçta boya incelir, köşede
    #    çelik görünür (astar yok)
    mags, magm, k = [], np.zeros(cov.shape, bool), 0
    for s in (1, -1):
        for kk in range(8):
            if kk in RACK_EMPTY:
                continue
            zc = zf - (kk + 0.5) * pitch_r
            ytop = 0.335 + (zf - zc) * tn + 0.032 + 0.322
            m = cov & blk & yaw & (s * x > 0.40) & (s * x < 0.65) & (np.abs(z - zc) < 0.034) & (y > 0.33) & (y < ytop + 0.01)
            mags.append((m, (s * 0.525, ytop, zc), k))
            k += 1
    for (sx, gy) in guns:
        yc = TY + gy - sx * 0.045
        m = cov & blk & gun & (sx * x > 0.40) & (sx * x < 0.77) & (np.abs(y - yc) < 0.04) & (z > -0.05) & (z < 0.21)
        mags.append((m, (sx * 0.737, yc, 0.08), k))
        k += 1
    for (m, top, kk) in mags:
        magm |= m
        jj = nz(m)[0]
        h = _h01(kk + 3)
        Q.C[jj] *= 0.86 + 0.3 * h
        Q.GL[jj] += 0.08 * (h - 0.5)
        Q.handwear(jj, top, 0.13, k=0.55 + 0.5 * _h01(kk + 11), seed=kk, primer=False)

    # 3) Dört namlunun isi (alev gizleyicinin delikleri ve ağzı en koyu); kovan çıkış ağızlarında barut isi
    gi = nz(gun)[0]
    for (tx, ty, tz) in TIPS:
        Q.muzzle_soot(gi, (tx + PITCH[0], ty + PITCH[1], tz + PITCH[2]), (0, 0, 1), L=0.55, r0=0.028, spread=0.40, k=0.9)

    def blot(ii, c, r, col, kk, f=30.0, seed=0.0):
        d = Q.dist(ii, c)
        m = d < r
        jj = ii[m]
        if len(jj):
            n = Q.nz_(jj, f, (seed + 1.0, 2.0, 5.0), 2)
            Q.mixc(jj, Q.lin(col), np.clip((1 - d[m] / r) ** 1.2 * (0.5 + 0.7 * n) * kk, 0, 0.9))
            Q.GL[jj] -= 0.1
    for (sx, gy) in guns:
        blot(gi, (sx * (GX - 0.105), TY + gy - sx * 0.045, 0.085), 0.07, SOOT_C, 0.65, seed=sx + gy)

    # 4) Kovan kutusu ve açık kapağı (oluk): kayan boş kovanların yönlü sürtünme izleri, barut isi
    ch = cov & yaw & (np.abs(x) < 0.148) & (ny > 0.6) & (((y > 0.295) & (y < 0.32) & (z > 0.46) & (z < 0.80))
                                                         | ((y > 0.26) & (y < 0.31) & (z > 0.80) & (z < 1.06)))
    jj = nz(ch & (pnt | stl))[0]
    Q.scuff(jj, (0, 0, 1), k=0.9, seed=3.0)
    Q.mixc(jj, Q.lin(SOOT_C), 0.16 + 0.22 * Q.nz_(jj, 12.0, (2.0, 5.0, 1.0), 2))
    jj = nz(cov & yaw & pnt & (np.abs(x) < 0.153) & (y > 0.30) & (y < 0.566) & (z > 0.455) & (z < 0.806))[0]
    Q.mixc(jj, Q.lin(SOOT_C), 0.22 * Q.nz_(jj, 8.0, (4.0, 1.0, 3.0), 2))

    # 5) El ve ayak aşınması (boyalı yüzler)
    pi = nz(cov & (pnt | blk) & ~wood & ~magm)[0]
    bi = nz(cov & blk & ~magm)[0]

    def shine(c, r, kk=1.0):
        """El değen siyah topuz ve tutamak: cilalanmış, açık ve parlak."""
        d = Q.dist(bi, c)
        m = d < r
        jj = bi[m]
        a = (1 - d[m] / r) * kk
        Q.C[jj] *= (1 + 0.3 * a)[:, None]
        Q.GL[jj] += (0.2 * a).astype(np.float32)
    # el çarkları: tırtıllı jant, topuzun dibi ve topuz
    Q.ringwear(pi, (-0.204, 1.04, -0.62), (1, 0, 0), 0.146, 0.04, k=1.15, seed=1.0)
    Q.handwear(pi, (-0.2256, 0.9615, -0.6985), 0.03, k=1.0, seed=2.0)
    shine((-0.27, 0.9615, -0.6985), 0.06)
    n_t = Vector((0, 0.55, -0.835)).normalized()
    ct = Vector((0.07, 1.00, -0.70)) - n_t * 0.016
    Q.ringwear(pi, tuple(ct), tuple(n_t), 0.126, 0.04, k=1.15, seed=3.0)
    Q.handwear(pi, (0.166, 1.003, -0.704), 0.03, k=1.0, seed=4.0)
    shine((0.166, 1.03, -0.745), 0.06)
    # el mandalları, kelepçe kolu, oturak kolu, durdurma tutamağı, kurma kolları
    for c in ((0.17, 0.99, -0.47), (0.205, 0.935, -0.65), (-0.08, 1.17, -0.64), (0.13, 0.66, -0.86)):
        shine(c, 0.025)
    shine((0.18, 0.50, -0.58), 0.045, 0.8)
    for (sx, gy) in guns:
        shine((sx * GX, TY + gy + sx * 0.105, -0.505), 0.025)
    # nişancı oturağı: çanağın ön kenarı ve yanları, arkalığın üst kenarı (tırmanırken tutulur)
    Q.handwear(pi, (0.0, 0.815, -0.845), 0.11, k=1.1, seed=5.0)
    for s in (-1, 1):
        Q.handwear(pi, (s * 0.17, 0.815, -1.0), 0.07, k=0.7, seed=6.0 + s)
    bk = nz(cov & (pnt | blk) & ~wood & (z < -1.05) & (y > 1.0))[0]
    Q.ringwear(bk, (0.0, 1.043, -0.95), (0, 1, 0), 0.275, 0.05, k=1.1, seed=7.0)
    seat = nz(cov & yaw & pnt & (np.hypot(x, z + 1.0) < 0.15) & (y > 0.77) & (y < 0.80) & (ny > 0.7))[0]
    sn = Q.nz_(seat, 9.0, (3.0, 7.0, 1.0), 2)
    Q.C[seat] *= (1.0 + 0.16 * sn)[:, None]
    Q.GL[seat] += (0.10 * sn).astype(np.float32)
    for s in (-1, 1):
        # doldurucu oturakları, ayak dayanakları, ayak pedalları
        Q.handwear(pi, (s * 0.86, 0.613, -0.25), 0.09, k=1.0, seed=8.0 + s)
        Q.handwear(pi, (s * 1.106, 0.703, -0.25), 0.08, k=0.9, seed=9.0 + s)
        Q.linewear(pi, (s * 0.45, 0.312, 0.50), (s * 0.62, 0.312, 0.50), 0.03, k=1.2, seed=10.0 + s)
        Q.linewear(pi, (s * 0.45, 0.312, 0.44), (s * 0.62, 0.312, 0.44), 0.025, k=0.9, seed=11.0 + s)
        Q.handwear(pi, (s * 0.075, 0.5765, -0.554), 0.06, k=1.25, seed=12.0 + s)
    # nişangâh taşıyıcısının tutma kolu ve tutma gözü; kilit çerçevesinin çapraz borusu, koruma çerçevesi
    Q.linewear(pi, (-0.05, 1.3014, -0.5131), (-0.05, 1.3935, -0.7569), 0.03, k=1.1, seed=13.0)
    Q.handwear(pi, (-0.09, 1.411, -1.05), 0.035, k=0.9, seed=14.0)
    Q.linewear(pi, (-0.12, 0.775, 0.945), (0.12, 0.775, 0.945), 0.04, k=0.7, seed=15.0)
    Q.handwear(pi, (0.0, 0.74, 0.975), 0.10, k=0.45, seed=16.0)
    # kovanlar: şarjör yuvasının çevresi (dolduranın eli), kurma kolunun dibi
    for (sx, gy) in guns:
        Q.handwear(pi, (sx * (GX + 0.079), TY + gy - sx * 0.044, 0.08), 0.10, k=0.85, seed=17.0 + 3 * sx + gy)
        Q.handwear(pi, (sx * GX, TY + gy + sx * 0.06, -0.47), 0.05, k=0.7, seed=19.0 + sx + gy)
    # raf: şarjör takıp çıkarırken ara levhaların eğik dış kenarı sıyrılır
    ri = nz(cov & racks & pnt)[0]
    for s in (1, -1):
        for kk in range(9):
            zc = zf - kk * pitch_r
            yb = 0.335 + (zf - zc) * tn
            Q.linewear(ri, (s * 0.645, yb + 0.045, zc), (s * 0.535, 0.62, zc), 0.022, k=0.85, seed=20.0 + kk + 9 * s)

    # 6) Parlamış çelik: krikoların T kolları (topuzların yanı), kızaklar (yağlı çıplak çelik)
    si = nz(cov & stl & base)[0]
    for (lx, lz, yt, tg) in ((1.015, 0.65, 0.338, (0.54, 0, -0.84)), (-1.015, 0.65, 0.338, (0.54, 0, 0.84)), (0.0, -1.60, 0.30, (1, 0, 0))):
        t = Vector(tg).normalized()
        for sgn in (-1, 1):
            c = Vector((lx, yt - 0.024, lz)) + t * (sgn * 0.10)
            d = Q.dist(si, tuple(c))
            m = d < 0.06
            Q.polish(si[m], 1 - d[m] / 0.06, k=1.0)
            shine(tuple(Vector((lx, yt - 0.024, lz)) + t * (sgn * 0.125)), 0.02)
    for s in (-1, 1):
        for gy in (GY, -GY):
            y0 = TY + (gy + 0.005 if s > 0 else gy - 0.065)
            m = cov & gun & boya & (s * x > 0.2535) & (s * x < 0.3065) & (y > y0 - 0.0015) & (y < y0 + 0.0615) & (z > -0.472) & (z < 0.502)
            jj = nz(m)[0]
            Q.set_cls(jj, STEEL)
            Q.C[jj] = Q.lin(BARE_C)[None] * (0.8 + 0.4 * Q.hi[jj])[:, None]
            Q.polish(jj, 0.55 * np.ones(len(jj), np.float32))

    # 7) Basılan yerler: platform çıtaları ve çerçeveleri, kapak sacı (nişancının ayakları), alt şasenin arkası
    top = cov & (ny > 0.8)
    Q.walkway(nz(top & yaw & wood)[0], k=1.0, seed=1.0)
    Q.walkway(nz(top & plat & pnt)[0], k=0.8, seed=2.0)
    Q.walkway(nz(top & yaw & pnt & (np.abs(x) < 0.25) & (y > 0.40) & (y < 0.42) & (z < -0.41) & (z > -0.83))[0], k=1.0, seed=3.0)
    Q.walkway(nz(top & base & pnt & (y > CT - 0.004) & (z < -0.35))[0], k=0.6, seed=4.0)

    # 8) Toprak ve çamur: kriko tablaları (toprağa oturur), vidaların dibi, kirişlerin alt kenarı, taşıyıcı uçları, arka kolun
    #    çeki ucu; platform çıtalarında postalla gelen ince toprak
    bb = nz(base)[0]
    xb_, yb_, zb_ = x[bb], y[bb], z[bb]
    n1 = Q.nz_(bb, 7.0, (2.0, 9.0, 4.0), 3)
    amt = ss(0.13, 0.065, yb_) * (0.35 + 0.6 * n1)
    for (lx, lz) in ((1.015, 0.65), (-1.015, 0.65), (0.0, -1.60)):
        r = np.hypot(xb_ - lx, zb_ - lz)
        amt = np.maximum(amt, np.clip(1 - r / 0.19, 0, 1) ** 0.5 * ss(0.16, 0.0, yb_) * (0.55 + 0.75 * n1))
    ends = (np.abs(xb_) > 0.9) & (yb_ < 0.2)
    amt = np.where(ends, np.maximum(amt, ss(0.2, 0.08, yb_) * (0.4 + 0.6 * n1)), amt)
    tow = (zb_ < -1.74) & (yb_ < 0.22)
    amt = np.where(tow, np.maximum(amt, ss(0.22, 0.07, yb_) * (0.45 + 0.6 * n1)), amt)
    m = amt > 0.05
    Q.mud(bb[m], amt[m].astype(np.float32), cake=0.62, film=0.14, earth=0.34)
    pw = nz(top & yaw & wood)[0]
    n2 = Q.nz_(pw, 5.0, (7.0, 1.0, 3.0), 3)
    Q.mud(pw, ((0.10 + 0.45 * n2) * (0.6 + 0.4 * ss(0.4, 0.9, np.abs(x[pw])))).astype(np.float32), cake=0.9, film=0.12)

    # 9) Toz ve kir: alt şasenin üstü (kuytuda birikinti); raf gözlerinin dibi, güverte köşeleri
    Q.dust(nz(base & cov)[0], DUST, k=0.30, top=0.35)
    Q.grime(nz(cov & racks & (ny > 0.5))[0], k=0.6, seed=2.0)
    Q.grime(nz(cov & yaw & (y < 0.45) & (np.abs(x) < 0.30) & (z < -0.35))[0], k=0.4, seed=5.0)

    # 10) Pas: alt şasede (ıslak toprağa yakın) kuytu ve kenarlarda; her yerde cıvata dibinde küçük benekler
    Q.rust(nz(base & cov & (pnt | stl))[0], k=0.6, f=24.0, seed=1.0, thr=0.6)
    Q.rust(nz(cov & (pnt | stl) & ~base)[0], k=0.35, f=40.0, seed=5.0, thr=0.68)

    # 11) Gres ve yağ: yağlama nipellerinin çevresi (dik yüzde aşağı akıntı), kızaklar boyunca, kovanların arkası
    oi = nz(cov)[0]
    for (c, n) in H.FITS:
        d = Q.dist(oi, c)
        m = d < 0.09
        Q.oil(oi[m], c, 0.035, k=1.0, run=0.05, seed=c[0] * 7 + c[2] * 3)
    for s in (-1, 1):
        for gy in (GY, -GY):
            y0 = gy + 0.005 if s > 0 else gy - 0.065
            for zz in np.arange(-0.42, 0.50, 0.14):
                c = (s * 0.28, TY + y0 + 0.03, float(zz))
                d = Q.dist(oi, c)
                m = d < 0.1
                Q.oil(oi[m], c, 0.075, k=0.55, seed=float(zz) * 5 + s)
    for (sx, gy) in guns:
        c = (sx * GX, TY + gy + sx * 0.05, -0.47)
        d = Q.dist(oi, c)
        m = d < 0.1
        Q.oil(oi[m], c, 0.08, k=0.7, run=0.06, seed=sx * 3 + gy)
    print('BOYA kanca: nipel', len(H.FITS), 'sarjor', len(mags))
