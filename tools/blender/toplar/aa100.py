# 100 mm KS-19M (1951; 100-мм зенитная пушка КС-19М, ГСП-100 ile) KZU-16 dört tekerlekli platformda, ateş duruşunda: ayrıntılı
# model (2026-12-19). Düzen müze fotoğraflarından (St Petersburg, Saratov, Verkhnyaya Pyshma, Batey ha-Osef, Skarżysko, Kołobrzeg,
# Varşova MPTW, Kecel; 1989 Camp Lejeune) ve S/hava/veri/aa100.md'den. Tahminler: S/hava/cikti/aa100/plan.md.
#   - Platform: iki boyuna kutu kiriş, ortada döner tabla kutusu (iç dişli dönüş çemberi, büyük bilyalı yatak, kama kuyusu); dört
#     tek teker salıncak kollarda (torsiyon boruları), ateşte yerden 4 cm kalkık; dört vidalı kriko: önde ve arkada eksen üstünde
#     (üstte krank kutusu), iki yanda açılmış kolların ucunda (kollar orta platformdan, yuvarlak hafifletme delikli). Önde A
#     biçimli yürüyüş kilidi (tepesinde namlu kelepçesi) öne yatırılmış, kelepçe yerde (ayakta dururken namlu +2°'nin altına
#     inemezdi). Arkada çeki oku 45° kaldırılmış, zincirle tutulur.
#   - Üst kundak: iki yanak levhası (muylu yatakları), arası arkada açık (kama 30–85°'de geri teperken buradan iner); önde iki
#     yatay yaylı denge silindiri kalkanın alt iç köşelerinden öne uzanır; iki kalkan levhası (sağdakinin dış üst kısmı önden
#     menteşeli kapak, kapakta nişan deliği; soldakinin üstü dalgalı; ikisi de yatay ek yerinden iki parça).
#   - Sağda (-x): arka köşede iki katlı kutu; önünden çıkan, öne hafif inen boyuna mil üstünde arka arkaya iki el çarkı (arada
#     borulu ayaklı tambur), parlak kamalı mil ve yanağa cıvatalı dişli kutusu; altında yatay eksenli hidrolik motor ve dönüş
#     pinyonu kutusu; üstte dikdörtgen pencereli iki alıcı ve tabana inen kardanlı mil; boru rayda öne bakan traktör koltuğu,
#     önünde sütun üstünde eğik el çarkı.
#   - Solda (+x): yükseliş pinyonu (yanağın içinde konsolda), yanak dışında dişli kutusu ve hidrolik motor; muylu ekseninde açı
#     kutusu, ondan dişli kutusuna inen teleskopik kardanlı nişan mili; boru çerçeveli koltuk ve T ayaklık, kalkanın arkasında ve
#     kundağın yanında GSP-100 kutuları, kalkan payandası.
#   - Arkada: eğri kenarlı delikli basamak sacı, boru ayaklı koltuk ve U dayanak.
#   - Beşik: kılıf, muylu bloğu; namlunun altında büyük geri getirici (önü kubbe kapaklı), üstte fren silindiri (solda, kalın) ve
#     ince silindir (sağda), üç kuşak levhası; solda dişli yükseliş yayı (pinyon altta); kama arkasının üstünde doldurma oluğu
#     (geri tepme yolunun üstünde); sol üstte nişan düzeneği (gövde, yan tambur ve kubbe, arkada lastik göz yuvalı mercek, üstte
#     dürbün ve güneşlik; fotoğraf 05 ve 20), muylu göbeğine üçgen levhayla bağlı; yükseliş yayında iki yuvarlatılmış üçgen delik.
#   - Namlu: yatay sürgülü kama (sağa açılır; yalnız USAREUR 1973), basamaklı namlu, yedi sıra yan delikli uzun namlu freni.
# Ölçüler: muylu ekseni yerden 2,05 m, döner eksenin 0,10 m arkasında; namlu ağzı muylunun 5,60 m önünde (85°'de 7,65 m
# yükseklikten); kama arkası 0,45 m arkada; geri tepme 0°'de 1,05 m, 85°'de 0,80 m (NVA). Parçalar: base, yaw, pitch, recoil.
import random
from toplar_kit import *

# Bu top kitin eski hexnut'uyla (somun +z boyunca, yarı gömük) pişti ve öyle denetlendi: yeniden pişince aynı kalsın
HEXNUT_LEGACY = True

# Yüzey sınıfları (2026-12-19 doku v2): boyalı her şey PAINT (cıvata ve somunlar boyanın altında kalır: kitin STEEL varsayılanı
# burada PAINT); BRIGHT işlenmiş çıplak çelik (kama, piston milleri, namlunun kılıfta kayan yüzü, iç yiv, kamalı mil, kriko
# vidası); STEEL koyu yağlı çelik (dişliler, miller, kardan, zincir, pimler, mafsallar); BRASS/COPPER kovan, tapa, borular.
_kit_hexnut, _kit_bolt_ring, _kit_bolt_line = hexnut, bolt_ring, bolt_line


def hexnut(g, c, normal, s, h=None, col=None, cls=PAINT, washer=True, lvl=2):
    _kit_hexnut(g, c, normal, s, h=h, col=col, cls=cls, washer=washer, lvl=lvl)


def bolt_ring(g, c, axis, R, n, s, col=None, cls=PAINT, a0=0.0, lvl=2, washer=False):
    _kit_bolt_ring(g, c, axis, R, n, s, col=col, cls=cls, a0=a0, lvl=lvl, washer=washer)


def bolt_line(g, p0, p1, n, normal, s, col=None, cls=PAINT, lvl=2):
    _kit_bolt_line(g, p0, p1, n, normal, s, col=col, cls=cls, lvl=lvl)


BOYA = 0x4E5B33        # 4BO koruma yeşili (oyunun Sovyet topları; structures.ts GUN_PAINT sov)
PRIMER = 0x6A3B2B      # kırmızı-kahve astar
PITCH = (0.0, 2.05, -0.10)
TIP = (0.0, 0.0, 5.60)
ELEV = (-3.0, 85.0)
RECOIL = (1.05, 0.80)  # geri tepme 0°'de ve 85°'de (denetim betiği okur)
BEVEL = 0.01
SOOT = 0.9
LOD_TRIS = (18000, 3000)
D = 0x2E3133          # koyu çelik (mekanizma)
PROJ = 0x50544F        # mermi gövdesi (gri)
FUZE = 0xA89A72        # saatli tapa
CASE = 0xB08A44        # pirinç kovan
TY, TZ = PITCH[1], PITCH[2]

FLOOR = 0.87                    # üst kundak tabanının üstü
GT = 0.72                       # platform kirişlerinin üstü
WR, WX, WZ, WY = 0.55, 1.02, 2.30, 0.59   # teker yarıçapı, ekseni (x), dingiller (z), merkez yüksekliği (yerden 4 cm kalkık)
JX, JZ = 2.15, 0.15             # yan krikolar
CH0, CH1 = 0.40, 0.425          # yanak levhası iç ve dış yüzü
SZ0, SZ1 = 0.968, 0.98          # kalkan levhasının arka ve ön yüzü
SEAM = 1.51                     # kalkanın yatay ek yeri
SLOT = 0.25                     # taban levhasında yanaklar arası açıklığın yarı eni (geri tepen kama)
EQX, EQY, EQR = 0.22, 1.27, 0.112   # denge silindirleri
EQZ0, EQZ1 = 0.38, 2.02
SX0, SX1 = 0.305, 0.355         # yükseliş yayı (beşiğin solunda)
SEC_R = 0.78                    # yay diş ucu
SEC_A = (265.0, 358.0)          # beşik açısı (0 arka, 90 yukarı, 180 ön, 270 aşağı)
PIN_R = 0.06
PIN_Y = TY - (SEC_R + PIN_R - 0.015)
RACE0, RACE1 = 0.84, 1.00       # döner yatak bileziği
RING_TIP, RING_ROOT = 0.70, 0.72   # iç dişli çember
TPX, TPZ = -0.65, -0.10         # dönüş pinyonu (çemberin içinde; dişli kutusunun altında)
RR, RY = 0.13, -0.30            # geri getirici (namlunun altında)
CYL_L = (0.09, 0.272, 0.075)    # fren silindiri (sol üst)
CYL_R = (-0.095, 0.247, 0.05)   # ince silindir (sağ üst)


def lerp(a, b, t):
    return a + (b - a) * t


def ellipse(cz, cy, rz, ry, n=24):
    return [(cz + rz * math.cos(2 * math.pi * k / n), cy + ry * math.sin(2 * math.pi * k / n)) for k in range(n)]


def arc(cx, cy, r, a0, a1, n):
    """Yay noktaları (derece; a0'dan a1'e, n+1 nokta)."""
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * k / n)), cy + r * math.sin(math.radians(a0 + (a1 - a0) * k / n))) for k in range(n + 1)]


def zy(phi, r):
    """Beşik açısından (derece) muyluya göre (z, y): 0 arka, 90 yukarı, 180 ön, 270 aşağı."""
    a = math.radians(phi)
    return (-r * math.cos(a), r * math.sin(a))


def teeth_xy(cx, cy, r_root, r_tip, n, a0, a1):
    """Dişli kenarı (düzlemde, radyan a0→a1): her dişte dört nokta (dip, uç, uç, dip)."""
    pts = []
    p = (a1 - a0) / n
    for k in range(n):
        a = a0 + k * p
        for (f, r) in ((0.0, r_root), (0.22, r_tip), (0.55, r_tip), (0.77, r_root)):
            pts.append((cx + r * math.cos(a + f * p), cy + r * math.sin(a + f * p)))
    return pts


def edge_band(g, pts, xa, xb, t, lvl=1):
    """Levha kenarının kıvrık flanşı: (z, y) çizgisi boyunca x'te xa..xb."""
    for (za, ya), (zb, yb) in zip(pts[:-1], pts[1:]):
        L = math.hypot(zb - za, yb - ya)
        if L < 1e-4:
            continue
        phi = math.atan2(yb - ya, zb - za)
        box(g, ((xa + xb) / 2, (ya + yb) / 2, (za + zb) / 2), (abs(xb - xa), t, L + t), M=Rx(-phi), bev=0.003, lvl=lvl)


def rod(g, p0, p1, r, col=None, cls=PAINT, n=10, lvl=None):
    cylp(g, p0, p1, r, col, cls, n=n, lvl=lvl)


def build(g):
    base(g)
    yaw(g)
    pitch(g)
    recoil(g)


# ================================================================ taban: KZU-16 platformu
def wheel19(g, s, zc):
    """11.00-20 lastikli teker: desenli lastik, çember ve kenarları, kabartma halkalı pres disk (deliksiz), sekiz somunlu göbek
    ve kubbe kapak, içte fren kampanası; dış yüzü s·x'e bakar."""
    cx = s * WX
    wc = (cx, WY, zc, WR)
    with g.at(Tr(cx, 0, 0) @ Sc(s, 1, 1) @ Tr(-cx, 0, 0)):
        c = Vector((cx, WY, zc))
        tyre = [(0.262, -0.118), (0.30, -0.136), (0.40, -0.142), (0.47, -0.135), (0.515, -0.118), (0.540, -0.090), (0.550, -0.045),
                (0.551, 0.0), (0.550, 0.045), (0.540, 0.090), (0.515, 0.118), (0.47, 0.135), (0.40, 0.142), (0.30, 0.136), (0.262, 0.118)]
        lathe(g, c, 'x', tyre, RUBBER_C, RUBBER, n=40, pat=P_TYRE, wc=wc, closed=True)
        lathe(g, c, 'x', [(0.232, -0.112), (0.268, -0.124), (0.274, -0.106), (0.256, -0.096), (0.256, 0.096), (0.274, 0.106), (0.268, 0.124),
                          (0.232, 0.112)], n=32, closed=True)
        disc = [(0.259, 0.012), (0.205, 0.016), (0.182, 0.032), (0.162, 0.037), (0.142, 0.030), (0.118, 0.044), (0.104, 0.058),
                (0.104, 0.048), (0.116, 0.034), (0.142, 0.021), (0.162, 0.028), (0.182, 0.023), (0.205, 0.006), (0.259, 0.002)]
        lathe(g, c, 'x', disc, n=32, closed=True)
        lathe(g, c, 'x', [(0.104, 0.058), (0.104, 0.064), (0.092, 0.07), (0.07, 0.074), (0.066, 0.10), (0.052, 0.128), (0.03, 0.14),
                          (0.0, 0.142)], n=24)
        lathe(g, c, 'x', [(0.104, 0.048), (0.09, -0.06), (0.07, -0.10), (0.062, -0.14), (0.0, -0.14)], n=20)
        # İçte fren kampanası ve sırt
        lathe(g, c, 'x', [(0.0, -0.13), (0.205, -0.13), (0.21, -0.125), (0.21, -0.175), (0.19, -0.19), (0.06, -0.19), (0.0, -0.19)], n=28)
        with g.lvl(1):
            torus(g, c + Vector((0.074, 0, 0)), 'x', 0.084, 0.005, n=20, m=4)
        with g.lvl(2):
            for k in range(8):
                a = 2 * math.pi * k / 8 + math.pi / 8
                hexnut(g, (cx + 0.066, WY + 0.088 * math.sin(a), zc + 0.088 * math.cos(a)), (1, 0, 0), 0.026, washer=False)
            p = Vector((cx + 0.011, WY + 0.21 * math.sin(0.4), zc + 0.21 * math.cos(0.4)))
            cylp(g, p, p + Vector((0.044, 0.0, 0.0)), 0.005, BRASS_C, BRASS, n=6)


def jack19(g, x, z, top, hb, pad_r=0.20, handle='T', hang=0.0):
    """Vidalı kriko: yerde dökme yuvarlak taban (sekiz kaburga, dört delik), mafsal küresi, dişli mil, yakalı gövde kovanı; üstte
    T tutamak ya da kovanın üstünde krank kutusu. top: kovan üstü, hb: kovan boyu."""
    with g.at(Tr(x, 0, z)):
        lathe(g, (0, 0, 0), 'y', [(0.0, 0.0), (pad_r, 0.0), (pad_r, 0.022), (pad_r * 0.96, 0.032), (0.08, 0.058), (0.062, 0.085), (0.0, 0.085)], n=32)
        with g.lvl(1):
            for i in range(8):
                a = 2 * math.pi * i / 8 + math.pi / 8
                with g.at(Ry(a)):
                    hexa(g, [(-0.008, 0.028, 0.07), (0.008, 0.028, 0.07), (0.008, 0.078, 0.07), (-0.008, 0.078, 0.07),
                             (-0.008, 0.028, pad_r - 0.02), (0.008, 0.028, pad_r - 0.02), (0.008, 0.034, pad_r - 0.02), (-0.008, 0.034, pad_r - 0.02)])
        sphere(g, (0, 0.1, 0), 0.045, STEEL_C, STEEL, n=14, m=7)
        yb = top - hb
        cyl(g, (0, (0.12 + yb) / 2, 0), 0.034, yb - 0.12 + 0.02, 'y', BRIGHT_C, BRIGHT, n=12, pat=P_THREAD)
        lathe(g, (0, 0, 0), 'y', [(0.0, yb), (0.085, yb), (0.085, yb + 0.03), (0.066, yb + 0.04), (0.066, top - 0.03), (0.078, top - 0.02),
                                  (0.078, top), (0.0, top)], n=24)
        with g.lvl(2):
            for k in range(4):
                a = math.pi / 4 + k * math.pi / 2
                hexnut(g, (0.074 * math.cos(a), yb + 0.03, 0.074 * math.sin(a)), (0, 1, 0), 0.014, washer=False)
            grease(g, (0.066, (yb + top) / 2, 0.0), (1, 0, 0))
        if handle == 'T':
            cyl(g, (0, top + 0.04, 0), 0.03, 0.08, 'y', STEEL_C, STEEL, n=12)
            with g.lvl(1):
                with g.at(Ry(hang)):
                    cylp(g, (-0.2, top + 0.06, 0), (0.2, top + 0.06, 0), 0.013, STEEL_C, STEEL, n=8)
                    for sx in (-1, 1):
                        sphere(g, (sx * 0.205, top + 0.06, 0), 0.02, STEEL_C, STEEL, n=8, m=4)
        else:
            # Kovanın üstünde konik dişli kutusu, yana çıkan mil ve yatay krank
            with g.at(Ry(hang)):
                box(g, (0.0, top + 0.045, 0.0), (0.11, 0.09, 0.11), bev=0.012)
                cylp(g, (0.0, top + 0.045, 0.055), (0.0, top + 0.045, 0.10), 0.015, STEEL_C, STEEL, n=8)
                with g.lvl(1):
                    crank(g, (0.0, top + 0.045, 0.105), (0, 0, 1), 0.11, ang=0.0)


def girder(g, s):
    """Boyuna kutu kiriş: delikli dış ve iç gövde levhaları (yuvarlak hafifletme delikleri, dudaklı), üst ve alt başlık, uç
    kapakları, berkitmeler, kaynak dikişi ve perçinler; ortada derin, uçlara doğru sığ."""
    xo, xi = s * 0.50, s * 0.34
    out = [(-2.70, 0.50), (-1.0, 0.38), (1.0, 0.38), (2.70, 0.50), (2.70, GT - 0.012), (-2.70, GT - 0.012)]
    hz = (-2.36, -1.42, 1.42, 2.36)
    holes = [circle(z, 0.585, 0.05, n=16) for z in hz]
    plate(g, out, holes, xo - s * 0.01, xo, 'zy', bev=0.003)
    plate(g, out, holes, xi, xi + s * 0.01, 'zy', bev=0.003)
    boxr(g, s * 0.33, s * 0.51, GT - 0.012, GT, -2.70, 2.70, bev=0.003)
    for (za, zb) in ((-2.70, -1.0), (-1.0, 1.0), (1.0, 2.70)):
        ya, yb = (0.50 if za < -1.5 else 0.38), (0.50 if zb > 1.5 else 0.38)
        hexa(g, [(s * 0.33, ya - 0.012, za), (s * 0.51, ya - 0.012, za), (s * 0.51, ya, za), (s * 0.33, ya, za),
                 (s * 0.33, yb - 0.012, zb), (s * 0.51, yb - 0.012, zb), (s * 0.51, yb, zb), (s * 0.33, yb, zb)], bev=0.002)
    for z in (-2.70, 2.70):
        boxr(g, s * 0.34, s * 0.50, 0.50, GT - 0.012, z - 0.006, z + 0.006, bev=0.002)
    with g.lvl(1):
        for z in hz:
            for x in (xo, xi):
                torus(g, (x, 0.585, z), 'x', 0.056, 0.007, n=16, m=4)
        for z in (-2.0, -1.2, 1.2, 2.0):
            yb = 0.38 if abs(z) <= 1.0 else lerp(0.38, 0.50, (abs(z) - 1.0) / 1.7)
            boxr(g, xo, s * 0.512, yb, GT - 0.012, z - 0.006, z + 0.006, bev=0.002)
    with g.lvl(2):
        for (za, zb) in ((-2.6, -1.0), (1.0, 2.6)):
            rivet_line(g, (s * 0.4995, GT - 0.03, za), (s * 0.4995, GT - 0.03, zb), 7, (s, 0, 0), 0.006)
        tube(g, [(xo + s * 0.003, GT - 0.016, -2.66), (xo + s * 0.003, GT - 0.016, -0.92)], 0.005, None, PAINT, n=5, pat=P_WELD)
        tube(g, [(xo + s * 0.003, GT - 0.016, 0.92), (xo + s * 0.003, GT - 0.016, 2.66)], 0.005, None, PAINT, n=5, pat=P_WELD)
        if s > 0:
            tag(g, (s * 0.5012, 0.6, -1.7), (s, 0, 0), (0, 1, 0), 0.12, 0.06)


def center_box(g):
    """Döner tabla kutusu: üst levha (ortası açık), yan duvarlar, taban; ortada kama kuyusu (85°'de geri tepen kama buraya iner) ve
    pim göbeği; üstte iç dişli dönüş çemberi ve dışında bilyalı alt yatak bileziği; iki su terazisi."""
    plate(g, [(-0.62, -0.90), (0.62, -0.90), (0.62, 0.90), (-0.62, 0.90)], [circle(0, 0, 0.60, n=48)], 0.70, 0.726, 'xz', bev=0.004)
    for s in (-1, 1):
        boxr(g, s * 0.60, s * 0.62, 0.40, 0.70, -0.90, 0.90, bev=0.003)
        boxr(g, -0.60, 0.60, 0.40, 0.70, s * 0.88, s * 0.90, bev=0.003)
    boxr(g, -0.62, 0.62, 0.385, 0.40, -0.90, 0.90, bev=0.003)
    lathe(g, (0, 0, 0), 'y', [(0.585, 0.56), (0.60, 0.56), (0.60, 0.70), (0.585, 0.70)], n=48, closed=True)
    cyl(g, (0, 0.565, 0), 0.59, 0.01, 'y', n=48)
    lathe(g, (0, 0, 0), 'y', [(0.0, 0.57), (0.14, 0.57), (0.14, 0.60), (0.11, 0.61), (0.11, 0.65), (0.08, 0.665), (0.0, 0.665)], n=24)
    with g.lvl(1):
        for s in (-1, 1):
            for z in (-0.62, -0.30, 0.45, 0.70):
                prism(g, [(s * 0.62, 0.50), (s * 0.62, GT), (s * 0.80, GT)], z - 0.008, z + 0.008, 'xy', bev=0.002)
        for k in range(6):
            a = 2 * math.pi * k / 6 + 0.3
            box(g, (0.3 * math.cos(a), 0.6, 0.3 * math.sin(a)), (0.02, 0.06, 0.48), M=Ry(-a), bev=0.003)
    # İç dişli dönüş çemberi (dişler içe) ve bilyalı alt yatak bileziği (dış flanşı cıvatalı)
    plate(g, circle(0, 0, RACE0, n=64), [teeth_xy(0, 0, RING_ROOT, RING_TIP, 110, 0.0, 2 * math.pi)], GT, 0.766, 'xz', STEEL_C, STEEL)
    lathe(g, (0, 0, 0), 'y', [(RACE0, GT), (1.06, GT), (1.06, GT + 0.018), (1.02, GT + 0.025), (1.02, 0.79), (RACE0, 0.79)],
          n=64, closed=True)
    with g.lvl(2):
        bolt_ring(g, (0, GT + 0.018, 0), (0, 1, 0), 1.04, 24, 0.018)
        for (x, z, ry) in ((0.36, 0.78, 0.0), (-0.36, 0.78, math.pi / 2)):
            with g.at(Tr(x, 0.726, z) @ Ry(ry)):
                box(g, (0, 0.016, 0), (0.12, 0.032, 0.04), BRASS_C, BRASS, bev=0.004)
                box(g, (0, 0.033, 0), (0.07, 0.004, 0.018), 0x5A8A4A, GLASS)
        grease(g, (0.11, 0.63, 0.0), (1, 0, 0))


def end_beam(g, zs):
    """Uç traversi (kriko kovanı içinden geçer), ara travers, torsiyon borusu, salıncak kolları, tamponlar ve teker milleri."""
    z = zs * 2.62
    boxr(g, -0.50, 0.50, 0.52, GT, z - 0.07, z + 0.07, bev=0.006)
    with g.lvl(1):
        boxr(g, -0.50, 0.50, GT - 0.012, GT, z - 0.085, z + 0.085, bev=0.003)
        boxr(g, -0.50, 0.50, 0.508, 0.52, z - 0.085, z + 0.085, bev=0.003)
    zm = zs * 1.36
    boxr(g, -0.34, 0.34, 0.56, GT - 0.01, zm - 0.05, zm + 0.05, bev=0.004)
    zt = zs * 1.90
    cyl(g, (0, 0.50, zt), 0.062, 1.64, 'x', n=18)
    for s in (-1, 1):
        cyl(g, (s * 0.74, 0.50, zt), 0.085, 0.1, 'x', bev=0.008, n=18)
        hexa(g, [(s * 0.76, 0.44, zt), (s * 0.84, 0.44, zt), (s * 0.84, 0.56, zt), (s * 0.76, 0.56, zt),
                 (s * 0.76, WY - 0.05, zs * WZ), (s * 0.84, WY - 0.05, zs * WZ), (s * 0.84, WY + 0.05, zs * WZ), (s * 0.76, WY + 0.05, zs * WZ)], bev=0.01)
        cyl(g, (s * 0.80, WY, zs * WZ), 0.07, 0.1, 'x', bev=0.008, n=18)
        cylp(g, (s * 0.84, WY, zs * WZ), (s * 0.885, WY, zs * WZ), 0.05, n=16)
        # Torsiyon borusunu kirişe bağlayan yatak
        boxr(g, s * 0.50, s * 0.62, 0.44, 0.56, zt - 0.07, zt + 0.07, bev=0.008)
        with g.lvl(1):
            box(g, (s * 0.80, 0.615, zs * 2.05), (0.07, 0.05, 0.07), RUBBER_C, RUBBER, bev=0.01)
            box(g, (s * 0.80, 0.655, zs * 2.05), (0.09, 0.03, 0.09), bev=0.005)
            boxr(g, s * 0.50, s * 0.84, 0.655, 0.675, zs * 2.0, zs * 2.1, bev=0.003)
        with g.lvl(2):
            grease(g, (s * 0.74, 0.584, zt), (0, 1, 0))
            for dz in (-0.04, 0.04):
                hexnut(g, (s * 0.839, 0.505 + dz, zt + zs * 0.05), (s, 0, 0), 0.02, washer=False)
        wheel19(g, s, zs * WZ)


def outrigger(g, s):
    """Yan destek kolu (açık): menteşeli kök, delikli kutu kiriş, üstte baklava sac ve tutamak, kilit pimleri; uçta T tutamaklı
    kriko."""
    zc = JZ
    x0, x1 = 0.66, JX - 0.07
    with g.at(Sc(s, 1, 1)):
        web = [(x0, 0.50), (x1, 0.48), (x1, 0.66), (x0, 0.70)]
        holes = [circle(x, lerp(0.60, 0.57, (x - x0) / (x1 - x0)), 0.045, n=14) for x in (1.05, 1.42, 1.79)]
        for (za, zb) in ((zc - 0.075, zc - 0.067), (zc + 0.067, zc + 0.075)):
            plate(g, web, holes, za, zb, 'xy', bev=0.002)
        hexa(g, [(x0, 0.70, zc - 0.085), (x0, 0.70, zc + 0.085), (x0, 0.714, zc + 0.085), (x0, 0.714, zc - 0.085),
                 (x1, 0.66, zc - 0.085), (x1, 0.66, zc + 0.085), (x1, 0.674, zc + 0.085), (x1, 0.674, zc - 0.085)], bev=0.003, pat=P_TREAD)
        hexa(g, [(x0, 0.488, zc - 0.08), (x0, 0.488, zc + 0.08), (x0, 0.50, zc + 0.08), (x0, 0.50, zc - 0.08),
                 (x1, 0.468, zc - 0.08), (x1, 0.468, zc + 0.08), (x1, 0.48, zc + 0.08), (x1, 0.48, zc - 0.08)], bev=0.003)
        lathe(g, (JX, 0, zc), 'y', [(0.066, 0.50), (0.10, 0.50), (0.10, 0.69), (0.066, 0.69)], n=24, closed=True)
        boxr(g, x1 - 0.01, JX - 0.06, 0.49, 0.67, zc - 0.075, zc + 0.075, bev=0.004)
        jack19(g, JX, zc, 0.86, 0.36, handle='T', hang=0.5)
        hinge(g, (x0 - 0.005, 0.585, zc), (0, 1, 0), 0.05, 0.20, knuckles=5)
        boxr(g, x0 - 0.04, x0 + 0.06, 0.48, 0.71, zc - 0.1, zc + 0.1, bev=0.006)
        with g.lvl(1):
            for zz in (zc - 0.17, zc + 0.17):
                boxr(g, 0.62, 0.70, 0.62, 0.66, zz - 0.02, zz + 0.02, bev=0.004)
                cyl(g, (0.69, 0.65, zz), 0.016, 0.10, 'y', STEEL_C, STEEL, n=8)
                torus(g, (0.69, 0.707, zz), 'z', 0.012, 0.004, STEEL_C, STEEL, n=10, m=4)
            tube(g, [(1.55, 0.668, zc - 0.05), (1.56, 0.73, zc - 0.03), (1.56, 0.73, zc + 0.03), (1.55, 0.668, zc + 0.05)], 0.012, None, PAINT, n=8)
            for x in (0.95, 1.65):
                boxr(g, x - 0.006, x + 0.006, 0.49, 0.69, zc - 0.081, zc + 0.081, bev=0.002)
        with g.lvl(2):
            rivet_line(g, (x0 + 0.08, 0.683, zc + 0.0745), (x1 - 0.08, 0.647, zc + 0.0745), 8, (0, 0, 1), 0.006)
            rivet_line(g, (x0 + 0.08, 0.683, zc - 0.0745), (x1 - 0.08, 0.647, zc - 0.0745), 8, (0, 0, -1), 0.006)


def aframe(g):
    """Yürüyüş kilidi (A biçimli merdiven, tepede iki parçalı namlu kelepçesi): ön traversin kulaklarında menteşeli, ateş için öne
    yatırılmış, kelepçe halkasının ucu yerde. Merdivende basamaklar, ortada dişli tutma çubuğu, iki çapraz payanda."""
    hy, hz = 0.62, 2.78
    L = 1.42
    far = L + 0.06 + 0.138
    alpha = 0.37
    for _ in range(6):
        alpha = math.asin(max(0.0, (hy - 0.002 - 0.034 * math.cos(alpha)) / far))
    with g.at(Tr(0, hy, hz) @ Rx(math.pi / 2 + alpha)):
        # yerel +y: merdivenin tepesine (öne ve aşağı), yerel z: merdiven düzleminin dik yönü
        for s in (-1, 1):
            hexa(g, [(s * 0.19, 0.0, -0.025), (s * 0.25, 0.0, -0.025), (s * 0.25, 0.0, 0.025), (s * 0.19, 0.0, 0.025),
                     (s * 0.085, L - 0.06, -0.022), (s * 0.135, L - 0.06, -0.022), (s * 0.135, L - 0.06, 0.022), (s * 0.085, L - 0.06, 0.022)], bev=0.006)
        for t in (0.16, 0.40, 0.66, 0.84):
            w = lerp(0.22, 0.11, t)
            box(g, (0, t * L, 0.0), (2 * w, 0.04, 0.03), bev=0.005)
        with g.lvl(1):
            box(g, (0, 0.53 * L, -0.002), (0.32, 0.05, 0.03), bev=0.004)
            for k in range(4):
                cyl(g, ((k - 1.5) * 0.06, 0.53 * L + 0.04, 0.0), 0.011, 0.05, 'y', r2=0.004, n=8)
        # Kelepçe: alt yarım halka (sabit) ve açık duran üst yarım halka, mandal vidası
        yc = L + 0.06
        lathe(g, (0, yc, 0), 'z', [(0.112, -0.034), (0.138, -0.034), (0.138, 0.034), (0.112, 0.034)], n=24, closed=True,
              a0=math.pi, a1=2 * math.pi)
        boxr(g, -0.15, 0.15, L - 0.09, L - 0.02, -0.03, 0.03, bev=0.006)
        boxr(g, -0.12, 0.12, L - 0.06, yc - 0.10, -0.025, 0.025, bev=0.004)
        with g.at(Tr(-0.138, yc, 0) @ Rz(math.radians(150)) @ Tr(0.138, -yc, 0)):
            lathe(g, (0, yc, 0), 'z', [(0.112, -0.03), (0.132, -0.03), (0.132, 0.03), (0.112, 0.03)], n=20, closed=True, a0=0.0, a1=math.pi)
        with g.lvl(1):
            hinge(g, (-0.138, yc, 0), (0, 0, 1), 0.018, 0.068, knuckles=3)
            torus(g, (0, yc, 0), 'z', 0.111, 0.005, 0x2A2A26, LEATHER, n=24, m=4, a0=math.pi, a1=2 * math.pi)
            cylp(g, (0.138, yc - 0.01, 0), (0.138, yc + 0.10, 0), 0.012, STEEL_C, STEEL, n=8, pat=P_THREAD)
            sphere(g, (0.138, yc + 0.11, 0), 0.018, STEEL_C, STEEL, n=8, m=4)
            boxr(g, 0.128, 0.16, yc - 0.04, yc - 0.005, -0.03, 0.03, bev=0.004)
        # Kök menteşesi ve çapraz payandalar
        for s in (-1, 1):
            cyl(g, (s * 0.22, 0.0, 0.0), 0.034, 0.10, 'x', n=14, bev=0.004)
        cyl(g, (0, 0, 0), 0.016, 0.56, 'x', STEEL_C, STEEL, n=8)
        with g.lvl(1):
            for s in (-1, 1):
                rod(g, (s * 0.20, 0.12, 0.024), (-s * 0.115, 0.70, 0.024), 0.012, n=8)
    # Ön traversteki kulaklar (menteşe yatağı)
    for s in (-1, 1):
        boxr(g, s * 0.155, s * 0.165, 0.55, 0.67, 2.684, 2.81, bev=0.004)
        boxr(g, s * 0.275, s * 0.285, 0.55, 0.67, 2.684, 2.81, bev=0.004)
    with g.lvl(2):
        for s in (-1, 1):
            hexnut(g, (s * 0.288, hy, hz), (s, 0, 0), 0.026, washer=False)
            hexnut(g, (s * 0.152, hy, hz), (-s, 0, 0), 0.026, washer=False)


def drawbar(g):
    """Çeki oku: arka traversin kulaklarında menteşeli, 45° kaldırılmış; daralan kutu kiriş, çeki gözü, tutamak; traverse gergin
    emniyet zinciri."""
    hy, hz = 0.60, -2.77
    a = math.radians(45)
    L = 1.25
    d = Vector((0, math.sin(a), -math.cos(a)))
    for s in (-1, 1):
        boxr(g, s * 0.075, s * 0.095, hy - 0.08, hy + 0.06, -2.83, -2.69, bev=0.005)
    cyl(g, (0, hy, hz), 0.02, 0.23, 'x', STEEL_C, STEEL, n=10)
    with g.at(Tr(0, hy, hz) @ frame(d)):
        hexa(g, [(-0.06, -0.055, 0.0), (0.06, -0.055, 0.0), (0.06, 0.055, 0.0), (-0.06, 0.055, 0.0),
                 (-0.04, -0.035, L - 0.06), (0.04, -0.035, L - 0.06), (0.04, 0.035, L - 0.06), (-0.04, 0.035, L - 0.06)], bev=0.008)
        cyl(g, (0, 0, 0.0), 0.045, 0.14, 'x', n=16, bev=0.006)
        torus(g, (0, 0, L), 'x', 0.07, 0.024, n=24, m=8)
        boxr(g, -0.03, 0.03, -0.03, 0.03, L - 0.08, L - 0.045, bev=0.004)
        with g.lvl(1):
            tube(g, [(0.045, 0.0, L * 0.55), (0.1, 0.0, L * 0.6), (0.1, 0.0, L * 0.75), (0.043, 0.0, L * 0.8)], 0.012, None, PAINT, n=8)
        with g.lvl(2):
            grease(g, (0, 0.035, L - 0.1), (0, 1, 0))
    # Emniyet zinciri: travers üstündeki gözden okun yanındaki göze
    p0 = Vector((0.25, GT + 0.045, -2.60))
    p1 = Vector((0.0, hy, hz)) + d * (L * 0.45) + Vector((0.062, 0.0, 0.0))
    with g.lvl(1):
        cylp(g, (0.25, GT, -2.60), (0.25, GT + 0.035, -2.60), 0.014, STEEL_C, STEEL, n=8)
        torus(g, tuple(p0), 'z', 0.014, 0.0045, STEEL_C, STEEL, n=10, m=4)
        cyl(g, tuple(p1 - Vector((0.008, 0, 0))), 0.016, 0.016, 'x', STEEL_C, STEEL, n=10)
        u = (p1 - p0).normalized()
        n = 12
        for k in range(n):
            t = (k + 0.5) / n
            p = p0.lerp(p1, t)
            with g.at(Tr(*p) @ frame(u) @ (Rz(math.pi / 2) if k % 2 else ID)):
                torus(g, (0, 0, 0), 'x', 0.016, 0.0045, STEEL_C, STEEL, n=10, m=4, M=Sc(1.0, 1.0, 2.0))


def crate19(g, c, ry, open_=False):
    """İki fişeklik ahşap sandık (Sovyet 100 mm): kalaslar, çelik köşe ve kayışlar, ip tutamaklar; açık sandıkta iki fişek tahta
    yuvalarında, kapak sandığa dayalı."""
    sx, sy, sz = 1.24, 0.22, 0.36
    if not open_:
        crate(g, c, (sx, sy, sz), ry=ry)
        with g.lvl(2):
            with g.at(Tr(*c) @ Ry(ry)):
                stencil(g, (0.0, sy * 0.55, sz / 2 + 0.002), (0, 0, 1), (0, 1, 0), 0.5, 0.09, rows=2)
        return
    t = 0.022
    with g.at(Tr(*c) @ Ry(ry)):
        box(g, (0, t / 2, 0), (sx, t, sz), WOOD_C, WOOD, bev=0.004, pat=P_PLANK)
        for zz in (-1, 1):
            box(g, (0, sy / 2, zz * (sz / 2 - t / 2)), (sx, sy, t), WOOD_C, WOOD, bev=0.004, pat=P_PLANK)
        for xx in (-1, 1):
            box(g, (xx * (sx / 2 - t / 2), sy / 2, 0), (t, sy, sz - 2 * t), WOOD_C, WOOD, bev=0.004, pat=P_PLANK)
        with g.lvl(1):
            for xx in (-0.35, 0.3):
                box(g, (xx, t + 0.03, 0), (0.03, 0.06, sz - 2 * t), WOOD_C, WOOD, bev=0.003)
            for x in (-1, 1):
                for z in (-1, 1):
                    box(g, (x * (sx / 2 - 0.01), sy / 2, z * (sz / 2 - 0.01)), (0.028, sy * 0.98, 0.028), STEEL_C, STEEL, bev=0.003)
            for z in (-1, 1):
                box(g, (0, sy * 0.25, z * (sz / 2 + 0.003)), (sx, 0.03, 0.006), STEEL_C, STEEL)
                box(g, (0, sy * 0.78, z * (sz / 2 + 0.003)), (sx, 0.03, 0.006), STEEL_C, STEEL)
            for x in (-1, 1):
                tube(g, [(x * (sx / 2 + 0.005), sy * 0.6, -sz * 0.18), (x * (sx / 2 + 0.03), sy * 0.52, -sz * 0.1),
                         (x * (sx / 2 + 0.03), sy * 0.52, sz * 0.1), (x * (sx / 2 + 0.005), sy * 0.6, sz * 0.18)], 0.008, ROPE_C, ROPE, n=6, lvl=2)
        for zz in (-0.083, 0.083):
            shell(g, (-0.585, t + 0.0605, zz), (1, 0, 0), 100, 0.695, 0.41, PROJ, neck=0.17, fuze_col=FUZE, n=16, case_col=CASE)
        # Kapak: arka kenarındaki menteşeden açılmış, sandığın arkasına yaslı
        with g.at(Tr(0, sy, -sz / 2) @ Rx(-1.95)):
            box(g, (0, 0.009, sz / 2), (sx + 0.012, 0.018, sz + 0.012), WOOD_C, WOOD, bev=0.004, pat=P_PLANK)
            with g.lvl(1):
                for xx in (-0.4, 0.4):
                    box(g, (xx, 0.024, sz / 2), (0.06, 0.014, sz - 0.03), WOOD_C, WOOD, bev=0.003)


def spent(g, p, yaw_):
    """Atılmış boş kovan (100 × 695 R, pirinç): yan yatmış, ağzı açık."""
    with g.lvl(1):
        with g.at(Tr(p[0], 0.0605, p[1]) @ Ry(yaw_) @ Rx(0.012)):
            prof = [(0.0, 0.0), (0.0605, 0.0), (0.0605, 0.011), (0.0585, 0.016), (0.0565, 0.52), (0.0525, 0.58), (0.0515, 0.695),
                    (0.0495, 0.695), (0.0505, 0.58), (0.0545, 0.52), (0.0555, 0.04), (0.0, 0.04)]
            lathe(g, (0, 0, 0), 'z', prof, CASE, BRASS, n=12)
            cyl(g, (0, 0, -0.001), 0.013, 0.003, 'z', COPPER_C, COPPER, n=8, lvl=2)


def base(g):
    with g.part('base'):
        for s in (-1, 1):
            girder(g, s)
        center_box(g)
        for zs in (-1, 1):
            end_beam(g, zs)
        jack19(g, 0.0, 2.62, GT + 0.02, 0.34, pad_r=0.21, handle='crank', hang=math.pi / 2)
        jack19(g, 0.0, -2.62, GT + 0.02, 0.34, pad_r=0.21, handle='crank', hang=-math.pi / 2)
        for s in (-1, 1):
            outrigger(g, s)
        aframe(g)
        drawbar(g)
        # Hazır mermiler (sol arkada): üç kapalı sandık (ikisi üst üste), bir açık sandık
        crate19(g, (2.75, 0.0, -2.05), 0.32)
        crate19(g, (2.95, 0.0, -2.62), 0.26)
        crate19(g, (2.95, 0.22 + 0.016, -2.62), 0.30)
        crate19(g, (2.30, 0.0, -3.40), 0.55, open_=True)
        rnd = random.Random(100)
        for (x, z) in ((-1.55, -3.05), (-2.05, -3.45), (-1.05, -3.75), (0.75, -4.15), (-2.55, -2.9), (-0.55, -4.55)):
            spent(g, (x + rnd.uniform(-0.1, 0.1), z + rnd.uniform(-0.1, 0.1)), rnd.uniform(0, 2 * math.pi))


# ================================================================ üst kundak
def _cheek_outline():
    pts = [(0.80, FLOOR), (0.80, 1.42), (0.62, 1.60), (0.40, 1.80), (0.18, 1.98)]
    for i in range(13):
        a = math.radians(35 + i * (200 - 35) / 12)
        pts.append((TZ + 0.20 * math.cos(a), TY + 0.20 * math.sin(a)))
    pts += [(-0.48, 1.80), (-0.75, 1.52), (-0.95, 1.34), (-0.95, FLOOR)]
    return pts


CHEEK = _cheek_outline()
CH_HOLE = ellipse(0.32, 1.30, 0.21, 0.13, n=20)


def cheek(g, s):
    """Yanak levhası: hafifletme deliği ve dudağı, ön ve arka kenarda flanş, dipte köşebent ve kaynak; muylu yatağı (göbek, kapak
    kulakları, cıvatalar, gres nipeli)."""
    x0, x1 = s * CH0, s * CH1
    plate(g, CHEEK, [CH_HOLE, circle(TZ, TY, 0.07, n=18)], x0, x1, 'zy', bev=0.004)
    with g.lvl(1):
        plate(g, ellipse(0.32, 1.30, 0.245, 0.16, n=20), [CH_HOLE], x1, s * (CH1 + 0.016), 'zy', bev=0.003)
        edge_band(g, CHEEK[0:5], x0, s * (CH1 + 0.035), 0.012)
        edge_band(g, CHEEK[-4:], x0, s * (CH1 + 0.035), 0.012)
        boxr(g, x1, s * (CH1 + 0.05), FLOOR, FLOOR + 0.014, -0.95, 0.80, bev=0.003)
        boxr(g, x1, s * (CH1 + 0.012), FLOOR + 0.014, FLOOR + 0.06, -0.95, 0.80, bev=0.002)
        tube(g, [(s * (CH0 - 0.004), FLOOR + 0.006, -0.92), (s * (CH0 - 0.004), FLOOR + 0.006, 0.77)], 0.007, None, PAINT, n=6, pat=P_WELD)
    with g.lvl(2):
        rivet_line(g, (s * (CH1 + 0.012), FLOOR + 0.04, -0.92), (s * (CH1 + 0.012), FLOOR + 0.04, 0.77), 12, (s, 0, 0), 0.008)
        bolt_line(g, (s * (CH1 + 0.034), FLOOR + 0.014, -0.88), (s * (CH1 + 0.034), FLOOR + 0.014, 0.74), 6, (0, 1, 0), 0.018)
    lathe(g, (s * 0.455, TY, TZ), 'x', [(0.068, -0.03), (0.135, -0.03), (0.135, 0.03), (0.068, 0.03)], n=32, closed=True)
    lathe(g, (s * 0.39, TY, TZ), 'x', [(0.068, -0.012), (0.12, -0.012), (0.12, 0.012), (0.068, 0.012)], n=28, closed=True)
    with g.lvl(1):
        for dz in (-0.16, 0.16):
            box(g, (s * 0.455, TY, TZ + dz), (0.06, 0.07, 0.07), bev=0.008)
        torus(g, (s * 0.455, TY, TZ), 'x', 0.135, 0.006, n=32, m=4, a0=0.0, a1=math.pi)
    with g.lvl(2):
        for dz in (-0.16, 0.16):
            hexnut(g, (s * 0.455, TY + 0.035, TZ + dz), (0, 1, 0), 0.024)
            hexnut(g, (s * 0.455, TY - 0.035, TZ + dz), (0, -1, 0), 0.024)
        grease(g, (s * 0.455, TY + 0.135, TZ), (0, 1, 0))


def gbox(g, c, normal, w, h, d, latches=2, gland=True, lvl=0, ribs=False, nuts=True):
    """GSP-100 elektrik kutusu: kenarı yuvarlatılmış gövde, cıvatalı kapak (c'de, normal yönüne bakar; gövde arkasında), mandallar,
    kablo rakoru, künye."""
    with g.lvl(lvl):
        with g.at(basis(c, normal, (0, 1, 0))):
            box(g, (0, 0, -d / 2), (w, h, d), bev=min(w, h, d) * 0.08)
            box(g, (0, 0, 0.008), (w - 0.02, h - 0.02, 0.016), bev=0.006)
            with g.lvl(1):
                for k in range(latches):
                    xx = (k - (latches - 1) / 2) * w * 0.5
                    box(g, (xx, -h / 2 + 0.008, 0.01), (0.03, 0.04, 0.02), bev=0.003)
                    cyl(g, (xx, -h / 2 + 0.02, 0.022), 0.006, 0.03, 'x', STEEL_C, STEEL, n=6)
                if ribs:
                    for k in range(3):
                        box(g, ((k - 1) * w * 0.3, 0, 0.02), (0.014, h * 0.8, 0.008), bev=0.002)
                if gland:
                    cylp(g, (w * 0.25, -h / 2 + 0.01, -d / 2), (w * 0.25, -h / 2 - 0.035, -d / 2), 0.018, n=10)
            with g.lvl(2):
                if nuts:
                    for sx in (-1, 1):
                        for sy in (-1, 1):
                            hexnut(g, (sx * (w / 2 - 0.022), sy * (h / 2 - 0.022), 0.015), (0, 0, 1), 0.012, washer=False)
                if not ribs:
                    tag(g, (0, h * 0.18, 0.0155), (0, 0, 1), (0, 1, 0), min(0.1, w * 0.5), 0.045)


def receiver(g, c, normal, up, w=0.25, h=0.22, d=0.16, needles=(0.5, 2.0)):
    """GSP-100 alıcısı (dikdörtgen pencereli): döküm gövde, yuvarlatılmış kare çerçeve ve cam, içinde kaba ve ince kadran; kapak
    vidaları, arkada kablo rakoru."""
    with g.at(basis(c, normal, up)):
        box(g, (0, 0, -d / 2), (w, h, d), bev=0.02, seg=2)
        frame_o = rrect(-w / 2 + 0.006, -h / 2 + 0.006, w / 2 - 0.006, h / 2 - 0.006, 0.04, n=4)
        frame_i = rrect(-w / 2 + 0.03, -h / 2 + 0.03, w / 2 - 0.03, h / 2 - 0.03, 0.03, n=4)
        plate(g, frame_o, [frame_i[::-1]], 0.0, 0.022, 'xy', bev=0.004)
        box(g, (0, 0, 0.004), (w - 0.07, h - 0.07, 0.004), DIAL_C, DIAL)
        for k, xx in enumerate((-0.048, 0.048)):
            g.dials.append((tuple(g.world((xx, 0.0, 0.0065))), tuple(g.wdir((0, 0, 1))), tuple(g.wdir((0, 1, 0))), 0.04, needles[k]))
        box(g, (0, 0, 0.014), (w - 0.06, h - 0.06, 0.003), GLASS_C, GLASS)
        with g.lvl(1):
            box(g, (-w / 2 - 0.02, 0, -d / 2), (0.04, h * 0.5, d * 0.6), bev=0.008)
            cylp(g, (0, -h / 2 + 0.01, -d * 0.6), (0, -h / 2 - 0.04, -d * 0.6), 0.02, n=10)
        with g.lvl(2):
            for sx in (-1, 1):
                for sy in (-1, 1):
                    hexnut(g, (sx * (w / 2 - 0.018), sy * (h / 2 - 0.018), 0.022), (0, 0, 1), 0.011, washer=False)
            hexnut(g, (0, -h / 2 - 0.045, -d * 0.6), (0, -1, 0), 0.03, washer=False)


def shield(g):
    """İki kalkan levhası (12 mm), her biri yatay ek yerinden iki parça (önde perçinli bindirme şeridi). Sağ levhanın dış üst kısmı
    önden menteşeli kapak (iki menteşe, alt kenarında mandal sürgüsü, kapakta nişan deliği); iç kısmı kapak boyunca yükselir. Sol
    levhanın üstü dalgalı, dış üst köşe yuvarlak. Alt iç köşelerde denge silindirleri için açıklık. Arkada köşebentler, kundağa
    kulaklar ve ayaklar."""
    # Sağ levha (−x)
    lowR = [(-0.355, 0.875), (-1.18, 0.875), (-1.18, SEAM), (-0.355, SEAM)]
    upR = [(-0.22, SEAM), (-1.18, SEAM), (-1.18, 1.72), (-0.48, 1.72), (-0.48, 2.30)] + arc(-0.42, 2.30, 0.06, 180, 90, 3)[1:] + [(-0.22, 2.36)]
    flap = [(-0.47, 1.70), (-1.18, 1.70), (-1.18, 2.31)] + arc(-1.07, 2.31, 0.11, 180, 90, 5)[1:] + [(-0.47, 2.42)]
    # Sol levha (+x): üstü dalgalı
    lowL = [(0.355, 0.875), (1.18, 0.875), (1.18, SEAM), (0.355, SEAM)]
    upL = [(0.22, SEAM), (1.18, SEAM), (1.18, 2.18)] + arc(1.06, 2.18, 0.12, 0, 90, 5)[1:] + \
        [(0.96, 2.31), (0.87, 2.32), (0.75, 2.30), (0.63, 2.29), (0.53, 2.32), (0.44, 2.37), (0.36, 2.385), (0.28, 2.375), (0.22, 2.36)]
    for poly in (lowR, upR, lowL, upL):
        plate(g, poly, [], SZ0, SZ1, 'xy', bev=0.004)
    plate(g, flap, [circle(-0.83, 1.80, 0.034, n=14)], SZ1 + 0.004, SZ1 + 0.016, 'xy', bev=0.004)
    with g.lvl(1):
        # Önde: ek yerinde bindirme şeritleri, kapak menteşeleri ve mandal sürgüsü
        for s in (-1, 1):
            boxr(g, s * 0.36, s * 1.17, SEAM - 0.035, SEAM + 0.035, SZ1, SZ1 + 0.008, bev=0.002)
        for x in (-0.55, -1.08):
            hinge(g, (x, 1.712, SZ1 + 0.022), (1, 0, 0), 0.015, 0.12, knuckles=3)
            boxr(g, x - 0.055, x + 0.055, 1.64, 1.705, SZ1, SZ1 + 0.008, bev=0.002)
            boxr(g, x - 0.055, x + 0.055, 1.72, 1.78, SZ1 + 0.016, SZ1 + 0.024, bev=0.002)
        boxr(g, -0.86, -0.80, 1.55, 1.69, SZ1 + 0.008, SZ1 + 0.02, STEEL_C, STEEL, bev=0.005)
        for yy in (1.57, 1.66):
            boxr(g, -0.875, -0.785, yy - 0.015, yy + 0.015, SZ1, SZ1 + 0.026, bev=0.003)
        torus(g, (-0.83, 1.80, SZ1 + 0.016), 'z', 0.04, 0.005, n=16, m=4)
        # Arkada köşebentler (dış kenarlar, alt kenar, ek yeri, iç kenar)
        for s in (-1, 1):
            boxr(g, s * 1.12, s * 1.17, 0.89, 2.12 if s > 0 else 1.70, SZ0 - 0.045, SZ0, bev=0.003)
            boxr(g, s * 0.37, s * 1.17, 0.885, 0.93, SZ0 - 0.045, SZ0, bev=0.003)
            boxr(g, s * 0.24, s * 1.12, SEAM - 0.02, SEAM + 0.02, SZ0 - 0.045, SZ0, bev=0.003)
            boxr(g, s * 0.235, s * 0.275, SEAM + 0.02, 2.33, SZ0 - 0.045, SZ0, bev=0.003)
            boxr(g, s * 0.365, s * 0.405, 0.93, SEAM - 0.02, SZ0 - 0.045, SZ0, bev=0.003)
    with g.lvl(2):
        for s in (-1, 1):
            rivet_line(g, (s * 1.15, 0.92, SZ1), (s * 1.15, 1.46, SZ1), 6, (0, 0, 1), 0.008)
            rivet_line(g, (s * 0.40, 0.905, SZ1), (s * 1.13, 0.905, SZ1), 8, (0, 0, 1), 0.008)
            rivet_line(g, (s * 0.255, SEAM + 0.06, SZ1), (s * 0.255, 2.30, SZ1), 9, (0, 0, 1), 0.008)
            rivet_line(g, (s * 0.385, 0.95, SZ1), (s * 0.385, SEAM - 0.05, SZ1), 5, (0, 0, 1), 0.008)
            rivet_line(g, (s * 0.38, SEAM - 0.02, SZ1 + 0.008), (s * 1.15, SEAM - 0.02, SZ1 + 0.008), 9, (0, 0, 1), 0.007)
            rivet_line(g, (s * 0.38, SEAM + 0.02, SZ1 + 0.008), (s * 1.15, SEAM + 0.02, SZ1 + 0.008), 9, (0, 0, 1), 0.007)
        rivet_line(g, (1.15, SEAM + 0.06, SZ1), (1.15, 2.12, SZ1), 7, (0, 0, 1), 0.008)
        rivet_line(g, (-1.15, SEAM + 0.06, SZ1), (-1.15, 1.67, SZ1), 2, (0, 0, 1), 0.008)
        for x in (-0.55, -1.08):
            for dx in (-0.035, 0.035):
                rivet(g, (x + dx, 1.665, SZ1 + 0.008), (0, 0, 1), 0.007)
                rivet(g, (x + dx, 1.755, SZ1 + 0.024), (0, 0, 1), 0.007)
        for (x, y) in ((0.62, 1.18), (0.90, 1.92), (0.48, 2.08), (-0.62, 1.20), (-0.35, 1.95), (-0.35, 2.15)):
            hexnut(g, (x, y, SZ1 - 0.0015), (0, 0, 1), 0.02, washer=True)
        # Arkadaki kutuların bağlantı cıvataları (önde başları)
        for (cx, cy, dx, dy) in ((-0.91, 1.08, 0.12, 0.13), (0.72, 2.07, 0.13, 0.08), (0.84, 1.28, 0.13, 0.14)):
            for sx in (-1, 1):
                for sy in (-1, 1):
                    hexnut(g, (cx + sx * dx, cy + sy * dy, SZ1 - 0.0015), (0, 0, 1), 0.018, washer=True)
    # Bağlantı: yanak ön kenarından levhalara kulaklar, tabandan ayaklar
    for s in (-1, 1):
        boxr(g, s * CH1, s * (CH1 + 0.02), 1.05, 1.32, 0.80, SZ0, bev=0.004)
        boxr(g, s * CH1, s * (CH1 + 0.02), 1.58, 1.66, 0.55, SZ0, bev=0.004)
        boxr(g, s * 0.98, s * 1.0, FLOOR, 1.12, 0.80, SZ0, bev=0.004)
        boxr(g, s * 0.60, s * 0.62, FLOOR, 1.00, 0.80, SZ0, bev=0.004)


def equilibrator(g, s):
    """Yaylı denge silindiri (yatay, kundakta sabit; işlevi 52-K düzeninden çıkarım): gövde, arka flanş (ara traverse cıvatalı), iki
    kuşak, önde kalın kapak bileziği ve kubbe kapak, ortada göbek ve ayar somunu; gres nipeli, künye."""
    x, y, r = s * EQX, EQY, EQR
    lathe(g, (x, y, 0), 'z', [(0.0, EQZ0), (0.135, EQZ0), (0.135, EQZ0 + 0.026), (r + 0.004, EQZ0 + 0.032), (r, EQZ0 + 0.04), (r, EQZ1 - 0.16),
                              (r + 0.012, EQZ1 - 0.155), (r + 0.012, EQZ1 - 0.10), (r + 0.002, EQZ1 - 0.095), (0.10, EQZ1 - 0.06),
                              (0.085, EQZ1 - 0.03), (0.06, EQZ1 - 0.01), (0.032, EQZ1), (0.0, EQZ1)], n=32)
    cyl(g, (x, y, EQZ1 + 0.012), 0.032, 0.024, 'z', n=16, bev=0.004)
    with g.lvl(1):
        for z in (0.95, 1.45):
            torus(g, (x, y, z), 'z', r + 0.002, 0.008, n=32, m=4)
        cyl(g, (x, y, EQZ1 + 0.03), 0.022, 0.02, 'z', STEEL_C, STEEL, n=6, bev=0.003)
    with g.lvl(2):
        bolt_ring(g, (x, y, EQZ0 + 0.026), (0, 0, 1), 0.124, 8, 0.016, a0=0.2)
        bolt_ring(g, (x, y, EQZ1 - 0.10), (0, 0, 1), r + 0.006, 6, 0.014, a0=0.5)
        grease(g, (x, y + r, 1.20), (0, 1, 0))
        tag(g, (x + s * (r + 0.001), y, 1.20), (s, 0, 0), (0, 1, 0), 0.07, 0.04)


def motor(g, c, tubes):
    """GSP-100 hidrolik yürütme motoru: z boyunca silindir gövde, iki flanş, kaburgalar, tabana ayak; bakır borular."""
    mx, my, mz = c
    cyl(g, (mx, my, mz), 0.085, 0.30, 'z', n=24, bev=0.008)
    for dz in (-0.162, 0.162):
        cyl(g, (mx, my, mz + dz), 0.10, 0.024, 'z', n=24, bev=0.004)
    boxr(g, mx - 0.06, mx + 0.06, FLOOR, my - 0.07, mz - 0.13, mz + 0.13, bev=0.008)
    with g.lvl(1):
        for k in range(6):
            a = 2 * math.pi * k / 6 + 0.5
            box(g, (mx + 0.088 * math.cos(a), my + 0.088 * math.sin(a), mz), (0.012, 0.012, 0.27), M=Rz(a))
        for pts in tubes:
            tube(g, pts, 0.009, COPPER_C, COPPER, n=6)
    with g.lvl(2):
        bolt_ring(g, (mx, my, mz + 0.174), (0, 0, 1), 0.085, 6, 0.012)


HW_P0 = Vector((-0.80, 1.48, -0.66))            # dönüş el çarklarının mili: arka kutunun ön yüzünden çıkar
HW_D = Vector((0.0, -0.16, 1.0)).normalized()   # boyuna, öne doğru ~9° iner (fotoğraf 07: çarklar yandan ince elips, üstleri öne yatık)


def hw(t):
    return tuple(HW_P0 + HW_D * t)


def wheel_rot(g, c, axis, R, ang, **kw):
    """El çarkı kendi ekseni çevresinde ang (radyan) döndürülmüş: tutamak 60° + ang'da (yerel x, y düzleminde)."""
    c = Vector(c)
    with g.at(Tr(*c) @ Matrix.Rotation(ang, 4, Vector(axis)) @ Tr(*(-c))):
        handwheel(g, tuple(c), tuple(axis), R, **kw)


def traverse_drive(g):
    """Dönüş tahriki (sağda; fotoğraf 07, 06, 10, 02): arka sağ köşede iki katlı GSP-100 kutusu (üstü baklava sac kapak, arkada uzun
    kilit kolu, dışında kol yuvası). Ön yüzünden boyuna mil çıkar ve öne doğru hafifçe iner: yatak flanşı, kavrama ve kolu, iki el
    çarkı (arkadakinin tutamağı arkaya, öndekinin öne bakar), aralarında sabit tambur (altından borulu ayakla tabana); parlak kamalı
    mil yanağa cıvatalı dişli kutusuna girer. Kutunun altında yatay eksenli hidrolik motor (yuvarlak kapağı dışa bakar; bakır borular
    arka kutuya), altında pinyon kutusu; pinyon taban levhasının altında iç dişli çembere girer. Üstte küçük yuvarlak kapaklı gövde."""
    # Arka sağ köşede iki katlı kutu
    gbox(g, (-1.12, 1.035, -0.86), (-1, 0, 0), 0.40, 0.33, 0.50, latches=1, gland=False)
    gbox(g, (-1.12, 1.41, -0.86), (-1, 0, 0), 0.40, 0.42, 0.50, latches=2, gland=False)
    boxr(g, -1.112, -0.628, 1.62, 1.634, -1.052, -0.668, bev=0.004, pat=P_TREAD)
    with g.lvl(1):
        boxr(g, -0.90, -0.86, 1.00, 1.50, -1.074, -1.058, bev=0.004)                       # arkada kilit kolu
        cyl(g, (-0.88, 1.515, -1.07), 0.016, 0.07, 'x', n=10)
        boxr(g, -0.91, -0.85, 0.955, 1.00, -1.082, -1.058, bev=0.003)
        cyl(g, (-1.152, 1.44, -0.86), 0.045, 0.036, 'x', n=20, bev=0.004)                   # dışta kol yuvası
        cyl(g, (-1.171, 1.44, -0.86), 0.02, 0.004, 'x', BLACK_C, BLACK, n=12)
        cylp(g, (-0.66, 1.628, -0.78), (-0.66, 1.668, -0.78), 0.022, n=10)                  # üstte kablo rakoru
    # Mil: yatak flanşı, kavrama, çarklar, tambur
    cylp(g, hw(-0.012), hw(0.035), 0.065, n=24, bev=0.006)
    cylp(g, hw(0.035), hw(0.095), 0.042, STEEL_C, STEEL, n=20, bev=0.004)
    cylp(g, hw(0.09), hw(0.33), 0.022, STEEL_C, STEEL, n=12)
    cylp(g, hw(0.15), hw(0.27), 0.11, n=28, bev=0.008)
    wheel_rot(g, hw(0.12), tuple(HW_D), 0.20, math.pi, spokes=3, rim=0.015)
    wheel_rot(g, hw(0.30), tuple(HW_D), 0.19, 2 * math.pi / 3, spokes=3, rim=0.014)
    with g.lvl(1):
        for t in (0.153, 0.267):
            torus(g, hw(t), tuple(HW_D), 0.11, 0.007, n=28, m=4)
        torus(g, hw(0.065), tuple(HW_D), 0.042, 0.006, STEEL_C, STEEL, n=20, m=4)
        # Kavrama kolu: kutunun ön yüzünde mafsal, kavramanın bileziğine çatal, yukarıda tutamak
        cyl(g, (-0.93, 1.50, -0.645), 0.024, 0.03, 'z', n=12)
        tube(g, [(-0.93, 1.50, -0.63), (-0.865, 1.475, -0.60), (-0.846, 1.47, -0.596)], 0.009, None, PAINT, n=6)
        tube(g, [(-0.93, 1.50, -0.63), (-0.99, 1.58, -0.625), (-1.01, 1.64, -0.62)], 0.009, None, PAINT, n=6)
        sphere(g, (-1.012, 1.655, -0.62), 0.018, BLACK_C, BLACK, n=10, m=5)
    with g.lvl(2):
        bolt_ring(g, hw(0.035), tuple(HW_D), 0.052, 6, 0.012)
        up_d = Vector((0.0, HW_D.z, -HW_D.y))
        grease(g, tuple(Vector(hw(0.21)) + up_d * 0.1085), tuple(up_d))
    # Tambur ayağı: altında eyer, borulu ayak tabana (fotoğraf 07)
    box(g, (-0.80, 1.322, -0.47), (0.07, 0.05, 0.09), bev=0.008)
    tube(g, [(-0.80, 1.30, -0.47), (-0.80, 1.10, -0.47), (-0.83, 0.95, -0.48), (-0.83, FLOOR + 0.012, -0.48)], 0.022, None, PAINT, n=10)
    lathe(g, (-0.83, 0, -0.48), 'y', [(0.0, FLOOR), (0.06, FLOOR), (0.06, FLOOR + 0.012), (0.03, FLOOR + 0.03), (0.0, FLOOR + 0.03)], n=16)
    # Kamalı mil (parlak) ve dişli kutusu (yanağa cıvatalı levha üstünde)
    M, L = look(hw(0.315), hw(0.418))
    with g.at(M):
        star = [((0.024 if k % 2 == 0 else 0.0195) * math.cos(math.pi * k / 12), (0.024 if k % 2 == 0 else 0.0195) * math.sin(math.pi * k / 12))
                for k in range(24)]
        plate(g, star, [], 0.0, L, 'xy', BRIGHT_C, BRIGHT)
    cylp(g, hw(0.395), hw(0.425), 0.048, n=20, bev=0.004)
    boxr(g, -0.88, -0.46, 1.28, 1.50, -0.25, -0.01, bev=0.02, seg=2)
    boxr(g, -0.46, -0.424, 1.06, 1.52, -0.27, 0.01, bev=0.004)
    cyl(g, (-0.66, 1.17, -0.13), 0.12, 0.40, 'x', n=28, bev=0.01)
    cyl(g, (-0.87, 1.17, -0.13), 0.085, 0.022, 'x', n=24, bev=0.004)
    with g.lvl(1):
        cyl(g, (-0.886, 1.17, -0.13), 0.03, 0.012, 'x', n=12, bev=0.002)
        for xx in (-0.79, -0.53):
            torus(g, (xx, 1.17, -0.13), 'x', 0.121, 0.006, n=28, m=4)
        boxr(g, -0.88, -0.46, 1.495, 1.505, -0.24, -0.02, bev=0.002)
        for xx in (-0.68, -0.72):
            tube(g, [(xx, 1.10, -0.225), (xx, 0.97, -0.33), (xx, 0.935, -0.45), (xx, 0.935, -0.62), (xx, 0.95, -0.665)], 0.009, COPPER_C, COPPER, n=6)
    # Pinyon kutusu, mili ve pinyon (taban levhasının altında, iç dişli çemberde)
    cyl(g, (TPX, 1.04, TPZ), 0.04, 0.03, 'y', D, STEEL, n=12)
    box(g, (TPX, 0.95, TPZ), (0.14, 0.16, 0.16), bev=0.015)
    cylp(g, (TPX, 0.88, TPZ), (TPX, 0.762, TPZ), 0.02, STEEL_C, STEEL, n=10)
    plate(g, teeth_xy(TPX, TPZ, 0.044, 0.058, 14, 0.0, 2 * math.pi), [], 0.728, 0.764, 'xz', STEEL_C, STEEL)
    # Üstte küçük yuvarlak kapaklı gövde (fotoğraf 07: kamalı milin üstünde, arka alıcının altında)
    cyl(g, (-0.545, 1.545, -0.13), 0.065, 0.23, 'x', n=20, bev=0.006)
    cyl(g, (-0.668, 1.545, -0.13), 0.055, 0.016, 'x', n=20, bev=0.003)
    with g.lvl(2):
        for (yy, zz) in ((1.09, -0.25), (1.49, -0.25), (1.09, 0.0), (1.49, 0.0)):
            hexnut(g, (-0.46, yy, zz + (0.0 if zz < -0.1 else -0.004)), (-1, 0, 0), 0.016, washer=False)
        bolt_ring(g, (-0.881, 1.17, -0.13), (-1, 0, 0), 0.068, 8, 0.012)
        hexnut(g, (-0.675, 1.545, -0.13), (-1, 0, 0), 0.016, washer=False)
        tag(g, (-0.6, 1.40, -0.0095), (0, 0, 1), (0, 1, 0), 0.09, 0.05)
        grease(g, (TPX, 0.95, TPZ - 0.0795), (0, 0, -1))
    g.oil.append(((-0.80, 1.40, -0.45), 0.10))


def column_seat(g):
    """Sağda sütun üstünde eğik el çarkı (işlevi doğrulanmadı) ve arkasında öne bakan traktör koltuğu (fotoğraf 07, 10): flanşlı sütun,
    bilezik, üstte konik dişli kutusu, eğik mil ve çark; koltuk boyuna boru rayda, ray önde sütuna, arkada tambur ayağına bağlı,
    ray üstünde basamak sacı."""
    x, z = -1.10, 0.30
    lathe(g, (x, 0, z), 'y', [(0.0, FLOOR), (0.08, FLOOR), (0.08, FLOOR + 0.02), (0.045, FLOOR + 0.035), (0.04, 1.25), (0.0, 1.25)], n=20)
    box(g, (x, 1.30, z), (0.12, 0.12, 0.12), bev=0.015)
    nrm = Vector((-0.12, 0.80, -0.58)).normalized()
    c = Vector((x, 1.30, z)) + nrm * 0.115
    cylp(g, (x, 1.30, z), tuple(c), 0.02, STEEL_C, STEEL, n=10)
    handwheel(g, tuple(c), tuple(nrm), 0.15, spokes=3, rim=0.012)
    with g.lvl(1):
        cyl(g, (x, 1.13, z), 0.05, 0.05, 'y', n=16, bev=0.004)
        cyl(g, (x, 1.0, z), 0.055, 0.06, 'y', n=16, bev=0.004)
        cylp(g, (x - 0.06, 1.33, z), (x - 0.13, 1.37, z + 0.03), 0.008, STEEL_C, STEEL, n=6)
        sphere(g, (x - 0.135, 1.373, z + 0.032), 0.014, BLACK_C, BLACK, n=8, m=4)
    with g.lvl(2):
        bolt_ring(g, (x, FLOOR + 0.02, z), (0, 1, 0), 0.065, 4, 0.014)
    # Ray: tambur ayağından dışa ve öne, sütunun bileziğine
    tube(g, [(-0.84, 1.0, -0.476), (-1.02, 1.0, -0.42), (-1.10, 1.0, -0.30), (-1.10, 1.0, 0.27)], 0.02, None, PAINT, n=10)
    with g.lvl(1):
        boxr(g, -1.07, -0.93, 1.019, 1.029, -0.47, -0.40, pat=P_TREAD, bev=0.003)
    seat(g, (-1.10, 1.21, -0.06), yaw=0.0, w=0.36, d=0.30, post=0.19)
    with g.lvl(1):
        spring(g, (-1.10, 1.045, -0.06), (-1.10, 1.17, -0.06), 0.034, 0.005, 5)
        cyl(g, (-1.10, 1.0, -0.06), 0.03, 0.07, 'z', n=12, bev=0.003)


def elev_drive(g):
    """Yükseliş tahriki (solda): yayın altında pinyon, sol yanağın içine cıvatalı konsolda iki yatak; yanaktan geçen mil, yanak
    dışında dişli kutusu ve GSP-100 hidrolik motoru."""
    pz = TZ
    plate(g, teeth_xy(pz, PIN_Y, PIN_R - 0.016, PIN_R, 14, 0.0, 2 * math.pi), [], SX0 - 0.005, SX1 + 0.005, 'zy', STEEL_C, STEEL)
    cylp(g, (0.262, PIN_Y, pz), (0.62, PIN_Y, pz), 0.024, STEEL_C, STEEL, n=12)
    # Konsol: yanağın iç yüzünden yayın altına uzanan yatay kol, iki yatak kulağı
    boxr(g, 0.255, CH0, 1.10, 1.155, pz - 0.075, pz + 0.075, bev=0.008)
    for (xa, xb) in ((0.258, 0.284), (0.368, CH0)):
        boxr(g, xa, xb, 1.10, PIN_Y + 0.005, pz - 0.05, pz + 0.05, bev=0.004)
        cyl(g, ((xa + xb) / 2, PIN_Y, pz), 0.042, xb - xa, 'x', n=16, bev=0.003)
    with g.lvl(1):
        boxr(g, 0.30, CH0, 1.02, 1.10, pz - 0.008, pz + 0.008, bev=0.002)
    # Yanak dışında dişli kutusu ve motor
    boxr(g, CH1, 0.60, 1.08, 1.36, -0.30, 0.06, bev=0.02)
    with g.lvl(1):
        boxr(g, 0.60, 0.614, 1.10, 1.34, -0.28, 0.04, bev=0.004)
        cyl(g, (0.62, PIN_Y, pz), 0.05, 0.03, 'x', n=16, bev=0.004)
    mx, my, mz = 0.53, 1.20, -0.47
    motor(g, (mx, my, mz), [[(mx, my + 0.08, mz - 0.08), (mx, my + 0.14, mz - 0.08), (0.66, 1.34, -0.55), (0.66, 1.34, -0.10),
                              (0.66, 1.10, 0.20), (0.64, 1.0, 0.33)]])
    with g.lvl(2):
        for (yy, zz) in ((1.12, -0.26), (1.32, -0.26), (1.12, 0.02), (1.32, 0.02)):
            hexnut(g, (0.60, yy, zz), (1, 0, 0), 0.014, washer=False)
        tag(g, (0.615, 1.22, -0.12), (1, 0, 0), (0, 1, 0), 0.09, 0.05)
        grease(g, (0.38, PIN_Y + 0.042, pz), (0, 1, 0))
        for zz in (pz - 0.05, pz + 0.05):
            hexnut(g, (CH1, 1.127, zz), (1, 0, 0), 0.016, washer=False)
    g.oil.append(((0.33, PIN_Y, pz), 0.12))


def sight_drive(g):
    """Solda muylu ekseninde açı kutusu: beşikteki nişan bağlantısının göbeğine eş eksenli kısa milden açıyı alır; yatağın altına
    köşebent ve dikmeyle bağlı. Altından iki kardanlı (üstte kalın kovanlı) eğik mil yükseliş dişli kutusuna iner (fotoğraf 05, 20:
    nişan düzeneğinin altından inen kardanlı mil; bağlantı noktası tahmin)."""
    cyl(g, (0.565, TY, TZ), 0.016, 0.014, 'x', STEEL_C, STEEL, n=12)
    box(g, (0.60, TY, TZ), (0.06, 0.09, 0.09), bev=0.01)
    boxr(g, 0.484, 0.59, TY - 0.135, TY - 0.10, TZ - 0.03, TZ + 0.03, bev=0.004)
    boxr(g, 0.57, 0.59, TY - 0.135, TY - 0.044, TZ - 0.03, TZ + 0.03, bev=0.003)
    j0, j1, j2 = Vector((0.61, TY - 0.075, TZ)), Vector((0.60, 1.66, TZ)), Vector((0.578, 1.42, TZ - 0.02))
    with g.lvl(1):
        cylp(g, (0.61, TY - 0.04, TZ), tuple(j0), 0.012, STEEL_C, STEEL, n=8)
        for p in (j0, j1, j2):
            sphere(g, tuple(p), 0.018, STEEL_C, STEEL, n=10, m=5)
        cylp(g, tuple(j0), tuple(j0.lerp(j1, 0.55)), 0.016, n=10)
        cylp(g, tuple(j0.lerp(j1, 0.5)), tuple(j1), 0.011, BRIGHT_C, BRIGHT, n=8)
        cylp(g, tuple(j1), tuple(j2), 0.011, n=8)
        cylp(g, tuple(j2), (0.578, 1.355, TZ - 0.02), 0.012, n=8)
        cyl(g, (0.578, 1.37, TZ - 0.02), 0.03, 0.02, 'y', n=14, bev=0.003)
    with g.lvl(2):
        for zz in (TZ - 0.03, TZ + 0.03):
            hexnut(g, (0.63, TY + 0.025, zz), (1, 0, 0), 0.012, washer=False)
        grease(g, (0.60, TY + 0.045, TZ), (0, 1, 0))


def floor_outline():
    """Taban levhası: dış dikdörtgen, ortada dairesel açıklık, arkada yanaklar arası yarık (kama geri teperken buradan iner)."""
    R = 0.58
    zc = -math.sqrt(R * R - SLOT * SLOT)
    a0 = math.degrees(math.atan2(zc, -SLOT)) % 360.0
    a1 = math.degrees(math.atan2(zc, SLOT)) - 360.0 * 0
    a1 = a1 if a1 < 0 else a1 - 360.0
    pts = [(-0.86, -0.98), (-SLOT, -0.98)]
    n = 40
    for k in range(n + 1):
        a = math.radians(a0 + (a1 - a0) * k / n)
        pts.append((R * math.cos(a), R * math.sin(a)))
    pts += [(SLOT, -0.98), (0.86, -0.98), (0.86, 0.86), (-0.86, 0.86)]
    return pts


def yaw(g):
    with g.part('yaw'):
        # Üst yatak bileziği, taban levhası (ortası ve arkası açık), yanaklar, traversler
        lathe(g, (0, 0, 0), 'y', [(RACE0, 0.791), (RACE1, 0.791), (RACE1, 0.845), (RACE0, 0.845)], n=64, closed=True)
        plate(g, floor_outline(), [], 0.845, FLOOR, 'xz', bev=0.004)
        with g.lvl(2):
            for k in range(24):
                a = 2 * math.pi * k / 24 + 0.13
                x, z = 0.92 * math.cos(a), 0.92 * math.sin(a)
                if abs(x) > 0.83 or z < -0.95 or z > 0.83 or (z < 0 and abs(x) < SLOT + 0.06):
                    continue
                hexnut(g, (x, FLOOR, z), (0, 1, 0), 0.018, washer=False)
        for s in (-1, 1):
            cheek(g, s)
        # Ön travers (silindir delikleri), ara travers (silindir flanşları), arkada tabanda alçak köşebent
        plate(g, [(-CH0, FLOOR), (CH0, FLOOR), (CH0, 1.50), (-CH0, 1.50)], [circle(-EQX, EQY, EQR + 0.004, n=24), circle(EQX, EQY, EQR + 0.004, n=24)],
              0.78, 0.80, 'xy', bev=0.004)
        plate(g, [(-CH0, FLOOR), (CH0, FLOOR), (CH0, 1.33), (0.29, 1.33), (0.29, 1.40), (-CH0, 1.40)], [], EQZ0 - 0.02, EQZ0, 'xy', bev=0.004)
        boxr(g, -CH0, CH0, 0.845, 0.90, -0.98, -0.966, bev=0.003)
        with g.lvl(1):
            boxr(g, -CH0, CH0, 1.50, 1.52, 0.76, 0.82, bev=0.003)
            for s in (-1, 1):
                boxr(g, s * SLOT, s * (SLOT + 0.012), 0.82, 0.845, -0.98, -0.50, bev=0.002)
        # Basamak sacları: yanlarda ve arkada delikli, önde baklava; kenar pervazları, altta taşıyıcı köşebentler
        decks = [((-1.40, -0.86), (-1.20, 0.40), P_PERF), ((0.86, 1.32), (-1.05, 0.40), P_PERF), ((-1.18, 1.18), (0.86, 0.968), P_TREAD),
                 ((-1.18, -0.86), (0.40, 0.86), P_TREAD), ((0.86, 1.18), (0.40, 0.86), P_TREAD)]
        for (xa, xb), (za, zb), pt in decks:
            boxr(g, xa, xb, 0.855, FLOOR, za, zb, bev=0.003, pat=pt)
        rear = [(-0.86, -0.98), (0.86, -0.98), (0.86, -1.30)] + [(0.86 * math.cos(math.radians(t)), -1.30 - 0.14 * math.sin(math.radians(t)))
                                                                for t in range(20, 180, 20)] + [(-0.86, -1.30)]
        plate(g, rear, [], 0.855, FLOOR, 'xz', bev=0.003, pat=P_PERF)
        with g.lvl(1):
            for (xa, xb), (za, zb), pt in decks[:2]:
                xo = xa if xa < 0 else xb
                xi = -0.84 if xa < 0 else 0.84
                boxr(g, xo - 0.006, xo + 0.006, FLOOR, FLOOR + 0.04, za, zb, bev=0.002)
                for zz in (za + 0.08, (za + zb) / 2, zb - 0.08):
                    boxr(g, min(xo, xi), max(xo, xi), 0.815, 0.858, zz - 0.02, zz + 0.02, bev=0.002)
            edge = [(0.86, -1.30)] + [(0.86 * math.cos(math.radians(t)), -1.30 - 0.14 * math.sin(math.radians(t))) for t in range(20, 180, 20)] + [(-0.86, -1.30)]
            for (xa, za), (xb, zb) in zip(edge[:-1], edge[1:]):
                L = math.hypot(xb - xa, zb - za)
                box(g, ((xa + xb) / 2, FLOOR + 0.02, (za + zb) / 2), (L + 0.006, 0.04, 0.012), M=Ry(math.atan2(-(zb - za), xb - xa)), bev=0.002)
            for xx in (-0.5, 0.0, 0.5):
                boxr(g, xx - 0.02, xx + 0.02, 0.815, 0.858, -1.40, -0.962, bev=0.002)
        for s in (-1, 1):
            equilibrator(g, s)
        shield(g)
        elev_drive(g)
        sight_drive(g)
        # Sağ taraf: dönüş tahriki, alıcılar, sütunlu çark ve koltuk, kutular
        traverse_drive(g)
        column_seat(g)
        nr = Vector((-0.92, 0.38, 0.0)).normalized()
        for zz, nd in ((-0.24, (0.4, 2.3)), (0.13, (1.1, 4.0))):
            receiver(g, (-0.60, 1.82, zz), tuple(nr), (0, 1, 0), needles=nd)
            boxr(g, -0.575, -CH1, 1.70, 1.74, zz - 0.07, zz + 0.07, bev=0.004)
            boxr(g, -0.575, -0.555, 1.68, 1.76, zz - 0.10, zz + 0.10, bev=0.003)
        # Ön alıcının altından tabana iki kardanlı eğik mil ve tabanda küçük dişli kutusu (fotoğraf 07)
        u0, u1 = (-0.578, 1.615, 0.04), (-0.645, 1.045, 0.04)
        with g.lvl(1):
            boxr(g, -0.60, -0.555, 1.636, 1.682, 0.015, 0.065, bev=0.004)
            for p in (u0, u1):
                sphere(g, p, 0.019, STEEL_C, STEEL, n=10, m=5)
            cylp(g, (-0.578, 1.64, 0.04), u0, 0.011, n=8)
            cylp(g, u0, u1, 0.011, n=8)
            cylp(g, u1, (-0.645, 1.02, 0.04), 0.011, n=8)
        box(g, (-0.645, 0.95, 0.04), (0.10, 0.16, 0.10), bev=0.012)
        gbox(g, (-0.91, 1.08, SZ0 - 0.20), (0, 0, -1), 0.32, 0.40, 0.20, latches=2)
        with g.lvl(1):
            # Alıcı kabloları: arkadaki kutu kapağının üstünden rakora, öndeki yanak yüzünden ön kutuya; kelepçeli
            tube(g, [(-0.572, 1.632, -0.24), (-0.575, 1.63, -0.34), (-0.585, 1.66, -0.52), (-0.64, 1.648, -0.70), (-0.66, 1.648, -0.78)], 0.012,
                 BLACK_C, RUBBER, n=6)
            tube(g, [(-0.572, 1.632, 0.13), (-0.50, 1.625, 0.24), (-0.452, 1.615, 0.36), (-0.452, 1.58, 0.52), (-0.47, 1.50, 0.64),
                     (-0.62, 1.38, 0.74), (-0.80, 1.27, 0.82)], 0.012, BLACK_C, RUBBER, n=6)
            boxr(g, -0.672, -0.628, 1.634, 1.666, -0.75, -0.73, bev=0.003)
            for zz, yy in ((0.40, 1.604), (0.50, 1.585)):
                boxr(g, -0.468, -0.425, yy - 0.016, yy + 0.016, zz - 0.01, zz + 0.01, bev=0.003)
        # Sol taraf: boru çerçeveli koltuk ve T ayaklık, kutular, kalkan payandası
        seat(g, (1.02, 1.30, -0.42), yaw=-math.pi / 2, w=0.36, d=0.3)
        tube(g, [(1.02, 1.285, -0.42), (1.03, 1.16, -0.48), (1.00, 1.02, -0.62), (0.97, FLOOR + 0.01, -0.70)], 0.022, None, PAINT, n=10)
        tube(g, [(0.93, FLOOR + 0.01, -0.12), (0.93, 1.10, -0.12)], 0.02, None, PAINT, n=10)
        tube(g, [(0.93, FLOOR + 0.01, -0.80), (0.93, 1.10, -0.80)], 0.02, None, PAINT, n=10)
        tube(g, [(0.93, 1.10, -0.05), (0.93, 1.10, -0.87)], 0.018, None, PAINT, n=10)
        tube(g, [(0.93, 1.10, -0.46), (1.14, 1.10, -0.46)], 0.018, None, PAINT, n=10)
        tube(g, [(0.92, 1.10, -0.12), (0.80, 1.40, 0.0), (0.64, 1.42, 0.10), (CH1 + 0.005, 1.42, 0.16)], 0.018, None, PAINT, n=10)
        gbox(g, (0.72, 2.07, SZ0 - 0.14), (0, 0, -1), 0.34, 0.24, 0.14, latches=2)
        gbox(g, (0.84, 1.28, SZ0 - 0.16), (0, 0, -1), 0.34, 0.36, 0.16, latches=2, ribs=True)
        gbox(g, (CH1 + 0.17, 1.60, 0.30), (1, 0, 0), 0.30, 0.30, 0.17, latches=2)
        gbox(g, (0.70, 1.02, 0.45), (1, 0, 0), 0.28, 0.30, 0.26, latches=1)
        gbox(g, (CH1 + 0.10, 1.47, -0.62), (1, 0, 0), 0.28, 0.30, 0.10, latches=1)
        with g.lvl(1):
            cable(g, (0.72, 1.95, SZ0 - 0.10), (CH1 + 0.02, 1.70, 0.40), 0.05, 0.012)
            cable(g, (0.84, 1.12, SZ0 - 0.12), (0.66, 0.95, 0.55), 0.03, 0.012)
            cable(g, (CH1 + 0.15, 1.47, 0.30), (CH1 + 0.10, 1.35, -0.25), 0.03, 0.012)
            # Kalkan payandası: sol levhanın dış kenar köşebendinden yanağa
            a, b = Vector((1.14, 2.05, SZ0 - 0.045)), Vector((CH1 + 0.01, 1.58, 0.55))
            u = (b - a).normalized()
            rod(g, a + u * 0.02, b - u * 0.02, 0.016, n=10)
            for p in (a + u * 0.02, b - u * 0.02):
                box(g, tuple(p), (0.04, 0.05, 0.05), bev=0.006)
        # Arka: boru ayaklı koltuk (sol arkada, öne bakar), U dayanak
        seat(g, (0.62, 1.30, -1.22), yaw=0.0, w=0.34, d=0.28)
        tube(g, [(0.62, 1.285, -1.22), (0.61, 1.12, -1.18), (0.56, 1.00, -1.12), (0.50, FLOOR + 0.01, -1.10)], 0.02, None, PAINT, n=10)
        tube(g, [(0.38, FLOOR + 0.01, -1.10), (0.38, 1.16, -1.10)], 0.02, None, PAINT, n=10)
        with g.lvl(1):
            tube(g, [(0.30, 1.24, -1.10), (0.32, 1.18, -1.10), (0.38, 1.16, -1.10), (0.44, 1.18, -1.10), (0.46, 1.24, -1.10)], 0.016, None, PAINT, n=8)
            for x in (0.50, 0.38):
                lathe(g, (x, 0, -1.10), 'y', [(0.0, FLOOR), (0.05, FLOOR), (0.05, FLOOR + 0.012), (0.025, FLOOR + 0.024), (0.0, FLOOR + 0.024)], n=12)
        g.oil.append(((TPX, 0.80, TPZ), 0.14))


# ================================================================ beşik (muylu ekseninde)
def collar(g, z0, z1):
    """Kuşak levhası: kılıfı, üstteki iki silindiri ve alttaki geri getiriciyi bir arada tutar."""
    out = [(0.19, -0.05), (0.20, 0.31), (0.17, 0.37), (0.0, 0.375), (-0.16, 0.32), (-0.19, 0.29), (-0.19, -0.05)] + arc(0.0, RY, 0.15, 180, 360, 10)
    holes = [circle(0, 0, 0.170, n=32), circle(CYL_L[0], CYL_L[1], CYL_L[2] - 0.003, n=20), circle(CYL_R[0], CYL_R[1], CYL_R[2] - 0.002, n=16),
             circle(0, RY, RR - 0.005, n=28)]
    plate(g, out, holes, z0, z1, 'xy', bev=0.004)


def sector_rim():
    """Yayın dişli kenarı (dış), a0 → a1."""
    n = 60
    a0, a1 = SEC_A
    p = (a1 - a0) / n
    rim = []
    for k in range(n):
        a = a0 + k * p
        for (f, r) in ((0.0, SEC_R - 0.02), (0.22, SEC_R), (0.55, SEC_R), (0.77, SEC_R - 0.02)):
            rim.append(zy(a + f * p, r))
    rim.append(zy(a1, SEC_R - 0.02))
    return rim


def rtri(a, b, c, rc, grow=0.0, n=6):
    """Köşeleri yuvarlatılmış üçgen (düzlemde, saat yönünün tersi): köşeler rc kadar içe çekilir, her köşede rc + grow yarıçaplı
    yay; grow > 0 aynı deliğin dışa ötelenmiş kenarıdır (dudak)."""
    P = [Vector((p[0], p[1], 0.0)) for p in (a, b, c)]
    if (P[1] - P[0]).cross(P[2] - P[0]).z < 0:
        P = [P[0], P[2], P[1]]
    la, lb, lc = (P[1] - P[2]).length, (P[2] - P[0]).length, (P[0] - P[1]).length
    s = (la + lb + lc) / 2
    rho = (P[1] - P[0]).cross(P[2] - P[0]).z / 2 / s
    I = (P[0] * la + P[1] * lb + P[2] * lc) / (2 * s)
    Q = [I + (p - I) * ((rho - rc) / rho) for p in P]
    out = []
    for i in range(3):
        p0, p1, p2 = Q[i - 1], Q[i], Q[(i + 1) % 3]
        e0, e1 = p1 - p0, p2 - p1
        t0 = math.atan2(-e0.x, e0.y)          # önceki kenarın dış normali
        t1 = math.atan2(-e1.x, e1.y)
        if t1 < t0:
            t1 += 2 * math.pi
        for k in range(n + 1):
            t = t0 + (t1 - t0) * k / n
            out.append((p1.x + (rc + grow) * math.cos(t), p1.y + (rc + grow) * math.sin(t)))
    return out


def band(pts, w):
    """2B çizgiyi w enli kapalı şeride çevirir (uçlar düz)."""
    L, R = [], []
    for i, (u, v) in enumerate(pts):
        a = pts[max(i - 1, 0)]
        b = pts[min(i + 1, len(pts) - 1)]
        du, dv = b[0] - a[0], b[1] - a[1]
        n = math.hypot(du, dv)
        nu, nv = -dv / n * w / 2, du / n * w / 2
        L.append((u + nu, v + nv))
        R.append((u - nu, v - nv))
    return L + R[::-1]


TRY, TRI, TRT = 0.43, 0.075, 0.006     # doldurma oluğu: mermi ekseni yüksekliği, iç yarıçap, sac kalınlığı
TRW, TRF = 0.05, (0.055, 0.075)        # düz yan duvar boyu, ağız genişlemesi (yana, yukarı)


def tray_section(grow=0.0):
    """Oluğun U kesiti (x, y): içte TRI yarıçaplı dip, düz duvarlar, yukarıda dışa açılan ağız; grow dış yüzü kalınlaştırır."""
    t = TRT + grow
    yw, (fx, fy) = TRY + TRW, TRF
    inner = [(TRI + fx, yw + fy), (TRI, yw)] + arc(0.0, TRY, TRI, 0, -180, 18) + [(-TRI, yw), (-TRI - fx, yw + fy)]
    outer = [(-TRI - fx - t, yw + fy), (-TRI - t, yw)] + arc(0.0, TRY, TRI + t, -180, 0, 18) + [(TRI + t, yw), (TRI + fx + t, yw + fy)]
    return inner + outer


def pitch(g):
    with g.part('pitch'):
        # Kılıf (namlunun kayan yatağı), arka flanş, ön bilezik ve keçe
        lathe(g, (0, 0, 0), 'z', [(0.125, 0.02), (0.19, 0.02), (0.19, 0.06), (0.175, 0.07), (0.175, 1.40), (0.198, 1.40), (0.198, 1.48),
                                  (0.125, 1.48)], n=40, closed=True)
        with g.lvl(1):
            torus(g, (0, 0, 1.484), 'z', 0.1265, 0.007, 0x3A3530, LEATHER, n=32, m=4)
        with g.lvl(2):
            bolt_ring(g, (0, 0, 1.48), 'z', 0.185, 10, 0.016, a0=0.15)
            bolt_ring(g, (0, 0, 0.06), 'z', 0.182, 8, 0.016, a0=0.3)
        # Muylu bloğu: iki yan levha, kılıfa dolgu, muylu milleri ve göbekleri, mil kapakları
        for s in (-1, 1):
            plate(g, [(-0.16, -0.20), (0.42, -0.20), (0.42, 0.10), (0.30, 0.21), (-0.16, 0.21)], [], s * 0.20, s * 0.235, 'zy', bev=0.005)
            boxr(g, s * 0.168, s * 0.20, -0.16, 0.16, 0.06, 0.42, bev=0.004)
            cyl(g, (s * 0.35, 0, 0), 0.066, 0.28, 'x', STEEL_C, STEEL, n=24)
            cyl(g, (s * 0.25, 0, 0), 0.1, 0.03, 'x', bev=0.006, n=28)
            cyl(g, (s * 0.495, 0, 0), 0.08, 0.016, 'x', n=24, bev=0.004)
            with g.lvl(2):
                bolt_ring(g, (s * 0.503, 0, 0), (s, 0, 0), 0.055, 4, 0.016, a0=0.4)
        with g.lvl(2):
            tag(g, (0.236, 0.05, 0.25), (1, 0, 0), (0, 1, 0), 0.09, 0.05)
        # Geri getirici (namlunun altında, büyük): arka kapak (milin geçtiği salmastra), gövde, önde kalın bilezik ve kubbe kapak
        lathe(g, (0, RY, 0), 'z', [(0.038, 0.03), (0.10, 0.03), (0.122, 0.04), (RR + 0.006, 0.058), (RR + 0.006, 0.08), (RR, 0.085),
                                   (RR, 1.50), (RR + 0.01, 1.505), (RR + 0.01, 1.56), (RR, 1.565), (0.118, 1.60), (0.095, 1.63), (0.06, 1.65),
                                   (0.0, 1.655)], n=32)
        cyl(g, (0, RY, 1.665), 0.04, 0.024, 'z', n=16, bev=0.004)
        with g.lvl(1):
            cyl(g, (0, RY, 1.685), 0.025, 0.02, 'z', STEEL_C, STEEL, n=6, bev=0.003)
            lathe(g, (0, RY, 0), 'z', [(0.033, 0.0), (0.05, 0.0), (0.05, 0.03), (0.033, 0.03)], STEEL_C, STEEL, n=16, closed=True)
        with g.lvl(2):
            bolt_ring(g, (0, RY, 1.56), (0, 0, 1), RR + 0.005, 8, 0.012, a0=0.2)
            grease(g, (0.0, RY - RR, 0.8), (0, -1, 0))
            tag(g, (RR + 0.001, RY, 0.7), (1, 0, 0), (0, 1, 0), 0.08, 0.04)
            gauge(g, (RR + 0.002, RY, 0.58), (1, 0, 0), (0, 1, 0), 0.028, needle=1.7)
        # Üstte fren silindiri (solda, kalın) ve ince silindir (sağda): açık gövde, arkada salmastralı kapak, önde kubbe
        (lx, ly, lr), (rx, ry, rr) = CYL_L, CYL_R
        cyl(g, (lx, ly, 0.78), lr, 2.16, 'z', n=28, caps=False)
        lathe(g, (lx, ly, 0), 'z', [(lr, 1.86), (lr - 0.007, 1.89), (0.045, 1.91), (0.0, 1.915)], n=28)
        lathe(g, (lx, ly, 0), 'z', [(0.03, -0.315), (lr + 0.005, -0.315), (lr + 0.005, -0.29), (lr, -0.28)], n=28)
        cyl(g, (rx, ry, 0.86), rr, 2.32, 'z', n=20, caps=False)
        lathe(g, (rx, ry, 0), 'z', [(rr, 2.02), (rr - 0.005, 2.045), (0.03, 2.06), (0.0, 2.065)], n=20)
        lathe(g, (rx, ry, 0), 'z', [(0.024, -0.315), (rr + 0.006, -0.315), (rr + 0.006, -0.29), (rr, -0.28)], n=20)
        with g.lvl(1):
            for (x, y, r) in (CYL_L, CYL_R):
                torus(g, (x, y, -0.29), 'z', r + 0.004, 0.006, n=24, m=4)
            cylp(g, (lx, ly, 1.915), (lx, ly, 1.945), 0.016, BRASS_C, BRASS, n=10)
            cyl(g, (lx, ly, 1.953), 0.02, 0.016, 'z', BRASS_C, BRASS, n=6)
        # Arka kelepçe (silindirleri muylu bloğuna bağlar), üç kuşak, ön kelepçe
        plate(g, [(0.20, 0.05), (0.20, 0.31), (0.17, 0.37), (0.0, 0.375), (-0.16, 0.32), (-0.20, 0.29), (-0.20, 0.05)] +
              arc(0.0, 0.0, 0.18, 164, 16, 18),
              [circle(lx, ly, lr - 0.003, n=20), circle(rx, ry, rr - 0.002, n=16)], 0.07, 0.11, 'xy', bev=0.004)
        for (z0, z1) in ((0.46, 0.50), (0.93, 0.97), (1.36, 1.40)):
            collar(g, z0, z1)
        plate(g, [(-0.165, 0.17), (0.185, 0.17), (0.185, 0.36), (0.0, 0.375), (-0.165, 0.32)],
              [circle(lx, ly, lr - 0.003, n=20), circle(rx, ry, rr - 0.002, n=16)], 1.80, 1.83, 'xy', bev=0.003)
        with g.lvl(2):
            for (z0, z1) in ((0.46, 0.50), (0.93, 0.97), (1.36, 1.40)):
                for (x, y) in ((0.175, 0.0), (-0.175, 0.0), (0.0, 0.355), (0.097, -0.397), (-0.097, -0.397)):
                    hexnut(g, (x, y, z1), (0, 0, 1), 0.016, washer=False)
            for z in (0.6, 1.2):
                grease(g, (0.0, 0.175, z), (0, 1, 0))
        # Yükseliş yayı (solda): boyalı gövde levhası (hafifletme delikleri dudaklı), çelik dişli çember (dişler dış kenarda), kalın
        # kenar, göbek, kılıfa bağlantı
        a0s, a1s = SEC_A
        tris = [(zy(ph, 0.24), zy(ph - 14.0, 0.64), zy(ph + 14.0, 0.64)) for ph in (290.0, 333.0)]
        holes = [rtri(*t, 0.035) for t in tris]
        web = [zy(a0s + (a1s - a0s) * k / 30, 0.74) for k in range(31)] + [zy(a1s + (360.0 - (a1s - a0s)) * k / 18, 0.15) for k in range(19)]
        plate(g, web, holes, SX0, SX1, 'zy', bev=0.003)
        plate(g, sector_rim() + [zy(a1s - (a1s - a0s) * k / 30, 0.73) for k in range(31)], [], SX0 + 0.003, SX1 - 0.003, 'zy', STEEL_C, STEEL)
        lathe(g, (0, 0, 0), 'x', [(0.066, SX0 - 0.015), (0.17, SX0 - 0.015), (0.17, SX1 + 0.015), (0.066, SX1 + 0.015)], n=28, closed=True)
        lathe(g, (0, 0, 0), 'x', [(0.70, SX0 - 0.008), (0.755, SX0 - 0.008), (0.755, SX1 + 0.008), (0.70, SX1 + 0.008)],
              n=30, closed=True, a0=math.radians(a0s), a1=math.radians(a1s))
        boxr(g, 0.235, SX0, -0.20, -0.08, -0.22, 0.10, bev=0.006)
        with g.lvl(1):
            # Üçgen hafifletme deliklerinin iki yüzde dudakları
            for t in tris:
                for (xa, xb) in ((SX0 - 0.006, SX0), (SX1, SX1 + 0.006)):
                    plate(g, rtri(*t, 0.035, grow=0.024), [rtri(*t, 0.035)], xa, xb, 'zy', bev=0.002)
        with g.lvl(2):
            for ph in (272.0, 311.5, 352.0):
                zz, yy = zy(ph, 0.205)
                hexnut(g, (SX1, yy, zz), (1, 0, 0), 0.014, washer=False)
        # Doldurma oluğu (elle doldurma; geri tepme yolunun üstüne kaldırılmış duruşta): U kesitli sac oluk, kıvrık ağız kenarları, arkada
        # kalın ağız çerçevesi, yan berkitmeler. Solda muylu bloğuna bağlı taşıyıcı boru; arkasında yatay eksenli tambur (oluğun
        # döndüğü mafsal), tambura pimli dövme kanca kol ve arkaya uzanan kol; önde ikinci kol.
        za, zb = -0.46, -1.12
        yw, (fx, fy) = TRY + TRW, TRF
        plate(g, tray_section(), [], zb, za, 'xy', bev=0.002)
        plate(g, tray_section(0.016), [], zb - 0.012, zb + 0.004, 'xy', bev=0.003)
        with g.lvl(1):
            plate(g, tray_section(0.008), [], za - 0.004, za + 0.006, 'xy', bev=0.002)
            for s in (-1, 1):
                tube(g, [(s * (TRI + fx + TRT * 0.5), yw + fy + 0.004, za), (s * (TRI + fx + TRT * 0.5), yw + fy + 0.004, zb)], 0.0075,
                     None, PAINT, n=8)
                boxr(g, s * (TRI + TRT - 0.001), s * (TRI + TRT + 0.011), TRY, TRY + 0.035, zb, za, bev=0.002)
        cx_, cy_, zd = 0.222, 0.10, -0.92
        boxr(g, 0.188, 0.245, 0.05, 0.155, -0.215, -0.13, bev=0.008)
        cylp(g, (cx_, cy_, -0.15), (cx_, cy_, zd + 0.05), 0.032, n=16)
        with g.lvl(1):
            for zz in (-0.30, -0.70):
                cyl(g, (cx_, cy_, zz), 0.037, 0.03, 'z', n=16, bev=0.004)
        cyl(g, (cx_, cy_, zd), 0.07, 0.07, 'x', n=24, bev=0.006)
        cyl(g, (0.272, cy_, zd), 0.036, 0.03, 'x', n=16, bev=0.004)
        plate(g, band([(zd, cy_), (-0.975, 0.20), (-1.03, 0.31), (-1.065, 0.40), (-1.08, 0.455)], 0.05), [], 0.262, 0.284, 'zy', bev=0.005)
        boxr(g, TRI + TRT - 0.003, 0.284, 0.435, 0.476, -1.105, -1.055, bev=0.005)
        plate(g, [(-0.585, 0.09), (-0.535, 0.09), (-0.535, 0.476), (-0.585, 0.476)], [], 0.20, 0.23, 'zy', bev=0.005)
        boxr(g, TRI + TRT - 0.003, 0.23, 0.435, 0.476, -0.585, -0.535, bev=0.005)
        cylp(g, (cx_, cy_, zd - 0.06), (cx_, cy_, -1.10), 0.017, STEEL_C, STEEL, n=10)
        sphere(g, (cx_, cy_, -1.112), 0.024, BLACK_C, BLACK, n=12, m=6)
        with g.lvl(2):
            hexnut(g, (0.287, cy_, zd), (1, 0, 0), 0.02, washer=True)
            for (yy, zz) in ((0.075, -0.15), (0.13, -0.15), (0.075, -0.195), (0.13, -0.195)):
                hexnut(g, (0.245, yy, zz), (1, 0, 0), 0.012, washer=False)
            grease(g, (cx_, cy_ + 0.07, zd), (0, 1, 0))
        # Nişan düzeneği (sol üstte, muylunun üstünde; fotoğraf 05, 20): kılıf bloğuna oturan ayak, döküm gövde, dışa bakan kubbe
        # kapaklı yanal tambur (sekiz cıvata), arkada büyük göz merceği kovanı (lastik siper), öne uzanan dürbün ve güneşlik, önde
        # pimli kovan, üstte kısa dikey kovan, ayar topuzları ve kadran. Dışta muylu ekseninde göbek ve ona inen bağlantı levhası
        # (açı buradan kundaktaki kardanlı mile geçer; düzen tahmin).
        boxr(g, 0.17, 0.30, 0.205, 0.255, -0.14, 0.28, bev=0.006)
        box(g, (0.245, 0.345, 0.07), (0.15, 0.19, 0.40), bev=0.03, seg=2)
        cyl(g, (0.35, 0.37, 0.02), 0.105, 0.06, 'x', n=28, bev=0.006)
        lathe(g, (0.38, 0.37, 0.02), 'x', [(0.085, 0.0), (0.083, 0.008), (0.072, 0.018), (0.048, 0.026), (0.0, 0.029)], n=28)
        cylp(g, (0.25, 0.36, -0.12), (0.25, 0.36, -0.235), 0.062, n=24, bev=0.006)
        lathe(g, (0.25, 0.36, 0.0), 'z', [(0.044, -0.232), (0.06, -0.232), (0.064, -0.262), (0.056, -0.276), (0.046, -0.268)], BLACK_C, RUBBER,
              n=20, closed=True)
        cyl(g, (0.25, 0.36, -0.237), 0.045, 0.004, 'z', 0x1E262C, GLASS, n=20)
        scope(g, (0.25, 0.40, 0.27), (0.25, 0.40, 0.58), 0.032, eyecup=False)
        cyl(g, (0.25, 0.40, 0.63), 0.042, 0.07, 'z', BLACK_C, BLACK, n=16)
        cylp(g, (0.26, 0.30, 0.26), (0.26, 0.30, 0.40), 0.05, n=20, bev=0.005)
        cyl(g, (0.23, 0.455, 0.0), 0.032, 0.05, 'y', n=16, bev=0.004)
        # Bağlantı: tamburun altından dışa yatay kol, muylu eksenine inen levha ve göbek
        boxr(g, 0.33, 0.536, 0.235, 0.27, -0.02, 0.06, bev=0.004)
        plate(g, [(0.06, 0.27), (-0.02, 0.27), (-0.03, 0.02), (0.03, 0.02)], [], 0.524, 0.536, 'zy', bev=0.003)
        cyl(g, (0.535, 0.0, 0.0), 0.035, 0.04, 'x', n=20, bev=0.004)
        with g.lvl(1):
            cyl(g, (0.335, 0.295, 0.19), 0.03, 0.03, 'x', BLACK_C, BLACK, n=16, pat=P_KNURL)
            cyl(g, (0.335, 0.29, -0.09), 0.026, 0.03, 'x', BLACK_C, BLACK, n=16, pat=P_KNURL)
            cyl(g, (0.23, 0.49, 0.0), 0.034, 0.022, 'y', BLACK_C, BLACK, n=16, pat=P_KNURL)
            box(g, (0.3205, 0.40, 0.20), (0.004, 0.05, 0.07), 0xC8C2B0, DIAL)
            cylp(g, (0.26, 0.355, 0.30), (0.26, 0.355, 0.44), 0.007, BRIGHT_C, BRIGHT, n=8)
            for zz in (0.29, 0.43):
                box(g, (0.26, 0.351, zz), (0.022, 0.012, 0.018), bev=0.003)
        with g.lvl(2):
            bolt_ring(g, (0.38, 0.37, 0.02), (1, 0, 0), 0.095, 8, 0.012, a0=0.2)
            for (xx, zz) in ((0.19, -0.11), (0.28, -0.11), (0.19, 0.25), (0.28, 0.25)):
                hexnut(g, (xx, 0.255, zz), (0, 1, 0), 0.014, washer=False)
            tag(g, (0.245, 0.4405, 0.17), (0, 1, 0), (0, 0, 1), 0.08, 0.04)
        g.oil.append(((0.0, TY + 0.25, TZ - 0.30), 0.12))
        g.oil.append(((0.0, TY - 0.30, TZ + 1.6), 0.1))


# ================================================================ geri tepen kısım (muylu ekseninde)
def barrel_r(z):
    """Namlunun dış yarıçapı (kılıftan sonra basamağa dek, basamaktan ağza doğrusal daralma)."""
    if z < 2.90:
        return lerp(0.118, 0.104, (z - 1.55) / (2.90 - 1.55)) if z > 1.55 else 0.118
    return lerp(0.096, 0.087, (z - 2.93) / (4.76 - 2.93))


def recoil(g):
    with g.part('recoil'):
        # Kama halkası: ön gövde, yuvanın üst ve alt yanakları; sağa açılan yatay sürgülü kama (kapalı, sağdan taşar)
        boxr(g, -0.165, 0.165, -0.185, 0.185, -0.24, 0.0, bev=0.018)
        boxr(g, -0.165, 0.165, 0.105, 0.185, -0.45, -0.24, bev=0.014)
        boxr(g, -0.165, 0.165, -0.185, -0.105, -0.45, -0.24, bev=0.014)
        boxr(g, -0.19, 0.16, -0.103, 0.103, -0.44, -0.25, BRIGHT_C, BRIGHT, bev=0.006)
        cyl(g, (0, 0, -0.446), 0.03, 0.012, 'z', STEEL_C, STEEL, n=16)
        with g.lvl(1):
            lathe(g, (0, 0, 0), 'z', [(0.118, -0.012), (0.13, -0.012), (0.13, 0.012), (0.118, 0.012)], STEEL_C, STEEL, n=36, closed=True)
            box(g, (-0.06, 0.0, -0.4435), (0.05, 0.03, 0.01), STEEL_C, STEEL, bev=0.002)
        # Üstte silindir milleri için kulak, altta geri getirici kulağı; miller
        (lx, ly, _), (rx, ry, _) = CYL_L, CYL_R
        boxr(g, -0.14, 0.14, 0.185, 0.31, -0.42, -0.335, bev=0.01)
        boxr(g, -0.06, 0.06, -0.33, -0.185, -0.42, -0.32, bev=0.01)
        cylp(g, (lx, ly, -0.36), (lx, ly, 0.85), 0.026, BRIGHT_C, BRIGHT, n=12)
        cylp(g, (rx, ry, -0.36), (rx, ry, 0.85), 0.02, BRIGHT_C, BRIGHT, n=12)
        cylp(g, (0.0, RY, -0.36), (0.0, RY, 1.05), 0.03, BRIGHT_C, BRIGHT, n=14)
        with g.lvl(1):
            # Kama krankı (sağ yanakta) ve kolu
            cyl(g, (-0.177, 0.13, -0.33), 0.034, 0.024, 'x', STEEL_C, STEEL, n=16)
            lever(g, (-0.19, 0.13, -0.33), (-0.20, 0.02, -0.43), 0.014, knob=0.02)
            for (x, y) in ((lx, ly), (rx, ry), (0.0, RY)):
                cyl(g, (x, y, -0.43), 0.036, 0.024, 'z', STEEL_C, STEEL, n=6, bev=0.003)
        with g.lvl(2):
            for (yy, zz) in ((0.07, -0.3), (-0.07, -0.3), (0.07, -0.4), (-0.07, -0.4)):
                hexnut(g, (0.164, yy, zz), (1, 0, 0), 0.016, washer=False)
            hexnut(g, (-0.19, 0.13, -0.33), (-1, 0, 0), 0.02, col=STEEL_C, cls=STEEL)
            tag(g, (0.0, 0.1843, -0.14), (0, 1, 0), (0, 0, 1), 0.1, 0.05)
            for x in (-0.1, 0.1):
                hexnut(g, (x, 0.31, -0.38), (0, 1, 0), 0.016, washer=False)
        # Namlu: kılıftaki düz kısım, daralma, basamak (dış gömlek sonu), ağız; fren kilit bileziği, boyun
        zs = 2.90
        # Kılıfta kayan kısım işlenmiş çıplak çelik (yalnız geri tepmede kılıfın arkasında görünür; ek yeri hep kılıfın içinde)
        lathe(g, (0, 0, 0), 'z', [(0.0, -0.012), (0.118, -0.012), (0.118, 1.46)], BRIGHT_C, BRIGHT, n=40)
        prof = [(0.118, 1.46), (0.118, 1.55)]
        for k in range(1, 6):
            z = 1.55 + (zs - 1.55) * k / 5
            prof.append((barrel_r(z), z))
        prof += [(0.104, zs), (0.108, zs + 0.006), (0.108, zs + 0.04), (0.098, zs + 0.046), (0.096, 2.93), (barrel_r(4.0), 4.0), (0.087, 4.76),
                 (0.106, 4.765), (0.106, 4.86), (0.096, 4.865), (0.096, 4.90), (0.06, 4.90), (0.0, 4.90)]
        lathe(g, (0, 0, 0), 'z', prof, n=40)
        with g.lvl(1):
            for s in (-1, 1):
                boxr(g, s * 0.10, s * 0.13, -0.025, 0.025, 4.775, 4.85, bev=0.006)
        with g.lvl(2):
            for s in (-1, 1):
                hexnut(g, (s * 0.13, 0.0, 4.81), (s, 0, 0), 0.02, washer=False)
        # Namlu freni: kalın gövde, yedi sıra iki yan delik (arada üst ve alt köprü), yuvarlatılmış ön kapak, büyük ağız
        z0, z1 = 4.90, 5.50
        ro, ri = 0.132, 0.062
        rows = [(5.00 + k * 0.07, 5.00 + k * 0.07 + 0.038) for k in range(7)]
        solid = [(z0, rows[0][0])] + [(rows[k][1], rows[k + 1][0]) for k in range(6)] + [(rows[-1][1], z1)]
        for (za, zb) in solid:
            lathe(g, (0, 0, 0), 'z', [(ri, za), (ro, za), (ro, zb), (ri, zb)], n=36, closed=True)
        for (za, zb) in rows:
            for (b0, b1) in ((55, 125), (235, 305)):
                lathe(g, (0, 0, 0), 'z', [(ri, za), (ro, za), (ro, zb), (ri, zb)], n=8, closed=True, a0=math.radians(b0), a1=math.radians(b1))
        lathe(g, (0, 0, 0), 'z', [(0.096, z0 - 0.02), (0.112, z0 - 0.02), (ro - 0.004, z0 - 0.004), (ro, z0)], n=36)
        lathe(g, (0, 0, 0), 'z', [(ro, z1), (0.128, 5.54), (0.116, 5.575), (0.098, 5.595), (0.072, 5.60), (0.064, 5.597), (0.062, z1)], n=36)
        # İç karanlık: delik içi ve namlu ağzı
        lathe(g, (0, 0, 0), 'z', [(0.0, 4.92), (0.06, 4.92), (0.06, 5.598)], BRIGHT_C, BRIGHT, n=20)
        g.oil.append(((0.0, TY, TZ - 0.42), 0.16))
