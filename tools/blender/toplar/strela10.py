# Strela-10M (MT-LB üstünde dönen direkte dört fırlatma kabı, radar çanağı, nişancı penceresi), Doğu Alman (NVA) hizmetinde (2027-01-02).
# Gövde ve yürüyüş takımı _mtlb.py'de (Sovyet sürümü başka boyayla kullanabilir); burada fırlatıcı, kap kapakları, amblem ve boya.
#
# Kaynaklar: kullanıcının beş görseli (yerleşim, biçim, renk havası), St. Petersburg Topçu Müzesi ve Ürdün Kraliyet Tank Müzesi'ndeki
# araçların fotoğrafları (Wikimedia Commons; ref/strela10/ek), yayımlanmış MT-LB ölçüleri (gövde 6,45 × 2,85 m, palet 0,35 m). Fırlatıcının
# ölçüleri görsellerden kamera çözülerek okundu (±3 cm). Eksenler: x yan (+x sol), y yukarı, z ileri; köken fırlatıcının dönüş ekseni.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bmesh
from mathutils import Vector, Matrix
from toplar_kit import *
from _sovpalet import *
from _sovpalet import _side_frame, _lerp_prof
import _mtlb
from _mtlb import *
from _mtlb import X, sheet, plane_frame, beam_, smooth, rod, plate_on, box_on, on_side, on_slope, on_cheek, side_pt, WELDS
from _abbot import kes

BOYA = 0x50533C                         # koyu zeytin yeşili (RAL 6003'e yakın; kullanıcının görsellerinde güneşteki ve gölgedeki yan levhadan)
KAP = 0x616A47                          # fırlatma kapları: biraz daha zeytin
PRIMER = 0x553F30
DUST = 0x5C5943                         # koşucunun tozu gövdeyi açmasın diye koyu; fırlatıcının eski açık tozu TOZ ile kancada eklenir
TOZ = 0x8E846C
MUD = 0x453C2E
RUST = 0x553A28
WEAR = 1.0
SOOT = 0.001
LOD_TRIS = (26000, 4700)
ZSH = 0.070                             # gövde ölçülerinin dönüş eksenine göre kayması

# Yükseliş ekseni direğin başında, kapların ekseninin 2 cm altında (arkadan bakınca direk kapakla arasında dar bir boşluk bırakıyor; 80°'de
# kapların arkası halkanın ve çatı donanımının üstünden geçer). Fırlatıcının ölçüleri çizim çerçevesinde verilir: kökü (y 2,740; z -0,030).
PITCH = (0.0, 2.860, -0.080)
DY, DZF = 2.740 - PITCH[1], -0.030 - PITCH[2]
ELEV = (-5.0, 80.0)
RECOIL = (0.0, 0.0)
CY = 0.140                              # kap ekseninin çizim kökünden yüksekliği
CW = 0.158                              # kabın yarı eni
CXO, CXI = 0.835, 0.510                 # dış ve iç kabın ortası
ZB, ZF = -0.985, 1.322                  # arka ve ön çerçeve (çizim kökünden)
RIBS = (-0.715, -0.4925, -0.2015, 0.0635, 0.357, 0.6485, 0.988)
TIPS = [(x, CY + DY, ZF + 0.02 + DZF) for x in (CXO, -CXO, CXI, -CXI)]
TIP = (0.0, CY + DY, ZF + 0.02 + DZF)

T = dict(twins(BOYA))
T.update(bar=BOYA + 2, box=BOYA + 0x200, door=BOYA - 0x100, fuel=BOYA + 0x20000, vane=0x575B45, ammo=0x737B48, bag=0x4C4836)
K_ = dict(hand=KAP + 1, rib=KAP + 0x100, cover=0x676D4B, lid=0x74795A, cap=KAP - 0x100, bore=0x1B1D19, orange=0x9A6C40, bulb=0xABA88E, wire=0x7E8484, big=0x67685A)
COL = 0x5A6047                          # direk ve pencere gövdesi: gövdenin yeşili, bir ton açık (direk hep kapların gölgesinde)
COLT = dict(hand=COL + 1, panel=COL + 0x100, dark=0x171A1B, hose=0x4A4F4C)
PANE = 0x5F5F6B                         # nişancı penceresi: koyu, soluk çivit moru, düz (resimlerde yansımasız)
EMB = []                                # amblemlerin yerel çerçeveleri (boya kancası için)
GEO = []                                # kurulan geometri (boya kancası düşen parçaların altını bulsun diye)


# ================================================================ fırlatma kabı
def rib_ring(g, z, a, f, e, h, col, sides, w=0.027, web=0.005):
    """Kabın çerçeve kaburgası: her yüzde çukur tabandan dış kenara perde ve T başlık (sides: çizilen yüzler, çeyrek dönüş sırası)."""
    for k in sides:
        with g.at(Rz(k * math.pi / 2)):
            for o in (1, -1):
                quad(g, [(px, py, z + o * web / 2) for (px, py) in ((h, -e), (h, e), (h - 0.003, e), (a, f), (a, -f), (h - 0.003, -e))], (0, 0, o), col)
            # T başlık: dış yüz ve hemen arkasında iç yüz (yakın düzeyde; 5 mm'lik kenar şeritleri yok: dokuyu yiyordu)
            for (s_, o, lv) in ((h, 1, None), (h - 0.0008, -1, 2)):
                quad(g, [(s_, -s_, z - w / 2), (s_, s_, z - w / 2), (s_, s_, z + w / 2), (s_, -s_, z + w / 2)], (o, 0, 0), col, PAINT, lvl=lv)


def container(g, cx, s, outer):
    """Fırlatma kabı: her yüzünde ortası çukur, kenarları çerçeveye yükselen sac taban, kare kaburgalar, dört köşebent, ön çerçeve ve açık boru ağzı,
    arka kapak. Komşu kaba bakan (9 mm aralıklı) yüz görünmez, çizilmez."""
    c, rb = KAP, K_['rib']
    free = s if outer else -s                               # serbest yan
    with g.at(Tr(cx, CY, 0)):
        leg, h = 0.030, CW
        a, f, e = 0.128, 0.076, h - leg + 0.004             # tabanın derinliği, düz kısmının yarı eni, eğik kenarların bittiği yer (köşebendin altına girer)
        sides = [1, 3, 0 if free > 0 else 2]
        for k in sides:
            with g.at(Rz(k * math.pi / 2)):
                surf(Split(g, 20), [[(h - 0.003, -e, z), (a, -f, z), (a, f, z), (h - 0.003, e, z)] for z in (ZB, ZF - 0.02)], c, out=(None, (1, 0, 0)))   # kat yerleri keskin
        for z in RIBS:
            rib_ring(g, z, a, f, e, h - 0.003, rb, sides)
        # köşebentler: iki dış yüz ve hemen arkalarında iç yüzler (yakın düzeyde)
        for (sx, sy) in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
            for (d, o, lv) in ((0.0, 1, None), (0.0008, -1, 2)):
                if sx == free:
                    quad(g, [(sx * (h - d), sy * p, zz) for (p, zz) in ((h - leg, ZB), (h, ZB), (h, ZF - 0.030), (h - leg, ZF - 0.030))], (sx * o, 0, 0), rb, PAINT, lvl=lv)
                quad(g, [(sx * p, sy * (h - d), zz) for (p, zz) in ((h - leg, ZB), (h, ZB), (h, ZF - 0.030), (h - leg, ZF - 0.030))], (0, sy * o, 0), rb, PAINT, lvl=lv)
        with g.lvl(2):
            for zz in [(p + q) / 2 for p, q in zip((ZB,) + RIBS, RIBS + (ZF,))]:
                for (sx, sy) in ((1, 1), (1, -1), (-1, 1), (-1, -1)):                    # komşu kaba bakan dar aralıkta perçin yok
                    if sx == free:
                        rv(g, (sx * CW, sy * (CW - 0.014), zz), (sx, 0, 0), 0.0045, rb)
                    rv(g, (sx * (CW - 0.014), sy * CW, zz), (0, sy, 0), 0.0045, rb)
        # ön çerçeve ve boru ağzı
        sq = [(-CW, -CW), (CW, -CW), (CW, CW), (-CW, CW)]
        plate(g, sq, [circle(0, 0, 0.121, 24)], ZF - 0.030, ZF, 'xy', rb, bev=0.002)
        ring = lambda r, z, n=24: [(r * math.cos(2 * math.pi * k / n), r * math.sin(2 * math.pi * k / n), z) for k in range(n)]
        lathe(g, (0, 0, 0), 'z', [(0.121, ZF - 0.030), (0.121, ZF + 0.003), (0.109, ZF + 0.003), (0.108, ZF - 0.030)], c, n=24)
        surf(g, [ring(0.108, ZF - 0.030), ring(0.100, ZF - 0.34)], K_['bore'], closed_u=True, out=lambda q: Vector((-q.x, -q.y, 0)), lvl=1)
        quad(g, ring(0.100, ZF - 0.34), (0, 0, 1), 0x101210, BLACK, lvl=1)
        rear_cap(g)
        # üstte ve altta orta çubuk
        boxr(Drop(g, (0, -1, 0)), -0.012, 0.012, 0.126, CW - 0.006, 0.640, ZF - 0.030, rb, bev=0.002)
        for z in (0.672, 0.945, 1.015, ZF - 0.060):
            with g.lvl(1):
                box(g, (0, CW - 0.020, z), (0.052, 0.020, 0.030), rb, bev=0.003)
        with g.lvl(1):
            boxr(g, -0.008, 0.008, 0.126, 0.146, RIBS[0], 0.62, rb)
            # bölme tabanlarında cıvata yatakları
            for z in (-0.343, -0.069, 0.208):
                lathe(g, (s * 0.030, 0.128, z), 'y', [(0.022, 0.0), (0.021, 0.012), (0.011, 0.020), (0.0, 0.021)], c, n=10)


def rear_cap(g):
    """Arka kapak: dört kabarık yamuk, ortada halkalı disk ve siyah kablo ilmeği."""
    c = K_['cap']
    with g.at(Tr(0, 0, ZB) @ Ry(math.pi)):                 # yerel z geriye; yerel x = -x
        box(g, (0, 0, 0.007), (2 * CW, 2 * CW, 0.014), c, bev=0.003)
        for k in range(4):
            with g.at(Rz(k * math.pi / 2)):
                poly = [(-0.112, 0.150), (-0.050, 0.088), (-0.022, 0.082), (-0.018, 0.050), (0.018, 0.050), (0.022, 0.082), (0.050, 0.088), (0.112, 0.150)]
                plate(Drop(g, (0, 0, -1)), poly[::-1], [], 0.013, 0.028, 'xy', c, bev=0.0035)
                with g.lvl(2):
                    for x in (-0.050, 0.050):
                        nut(g, (x, 0.132, 0.028), (0, 0, 1), 0.014)
                    if k == 0:
                        for x in (-0.014, 0.014):
                            lathe(g, (x, 0.120, 0.028), 'z', [(0.009, 0.0), (0.009, 0.010), (0.0, 0.012)], K_['orange'], n=10)
                    else:
                        nut(g, (0.0, 0.112, 0.028), (0, 0, 1), 0.016)
        lathe(g, (0, 0, 0), 'z', [(0.066, 0.012), (0.066, 0.030), (0.061, 0.034), (0.055, 0.032), (0.053, 0.0295), (0.0, 0.031)], c, n=24)
        # kablo ilmeği: diskten dışa, geriye kabarık; fişi kenarda
        tube(g, smooth([(0.008, 0.004, 0.028), (0.006, 0.006, 0.040), (-0.030, 0.014, 0.054), (-0.080, 0.012, 0.054), (-0.114, -0.002, 0.042), (-0.122, -0.006, 0.022)], 3), 0.0075,
             BLACK_C, RUBBER, n=7, lvl=2)
        with g.lvl(1):
            cyl(g, (-0.122, -0.006, 0.024), 0.014, 0.030, 'z', BLACK_C, BLACK, n=10)
            for (sx, sy) in ((1, 1), (-1, 1), (1, -1), (-1, -1)):
                cyl(g, (sx * 0.145, sy * 0.145, 0.018), 0.008, 0.012, 'z', c, n=8)


def front_lid(g, cx):
    """Ön kapak (atışta açılıp kaybolur): basık piramit sac, ortada kubbe, dört köşegen takviye, üstte mandal, altta menteşe şeridi."""
    c = K_['lid']
    n = 24
    h = CW - 0.001
    with g.at(Tr(cx, CY + DY, ZF + DZF)):
        sqp = []
        for k in range(n):
            a = 2 * math.pi * k / n
            m = max(abs(math.cos(a)), abs(math.sin(a)))
            sqp.append((math.cos(a) / m, math.sin(a) / m))
        R_ = lambda r, z: [(r * math.cos(2 * math.pi * k / n), r * math.sin(2 * math.pi * k / n), z) for k in range(n)]
        S_ = lambda hh, z: [(p[0] * hh, p[1] * hh, z) for p in sqp]
        rows = [S_(h, 0.0045), S_(h, 0.015), S_(h - 0.003, 0.018), R_(0.112, 0.029), R_(0.100, 0.0335), R_(0.088, 0.0315), R_(0.068, 0.0360), R_(0.060, 0.046), R_(0.049, 0.066),
                R_(0.033, 0.082), R_(0.016, 0.090)]
        surf(g, rows, c, closed_u=True, out=lambda q: Vector((q.x, q.y, 0.12 if q.z > 0.0152 else 0.0)) if q.z < 0.0152 else Vector((q.x * 0.5, q.y * 0.5, 1.0)))
        quad(g, R_(0.016, 0.090), (0, 0, 1), c)
        quad(g, S_(h, 0.0045), (0, 0, -1), c)
        for k in range(4):
            a = math.pi / 4 + k * math.pi / 2
            u = Vector((math.cos(a), math.sin(a), 0))
            pts = [u * 0.052 + Vector((0, 0, 0.056)), u * 0.066 + Vector((0, 0, 0.0465)), u * 0.115 + Vector((0, 0, 0.0375)), u * 0.186 + Vector((0, 0, 0.0285)), u * 0.197 + Vector((0, 0, 0.0200))]
            tube(g, pts, 0.0105, c, PAINT, n=7)
        with g.lvl(1):
            # üst mandal
            box(Drop(g, (0, 0, -1)), (0, 0.137, 0.0255), (0.044, 0.024, 0.014), c, bev=0.003)
            for x in (-0.013, 0.013):
                lathe(g, (x, 0.139, 0.0325), 'z', [(0.0075, 0.0), (0.0070, 0.005), (0.0, 0.007)], STEEL_C, STEEL, n=8)
            box(g, (0, 0.128, 0.034), (0.018, 0.014, 0.008), STEEL_C, STEEL, bev=0.002)
            # alt şerit
            boxr(Drop(g, (0, 0, -1)), -0.0045, 0.0045, -0.156, -0.108, 0.018, 0.0325, K_['cover'], bev=0.001)
            # alt kenarda açık renk menteşe çıtası
            cyl(g, (0, -CW - 0.001, 0.010), 0.0055, 2 * CW - 0.03, 'x', K_['cover'], PAINT, n=7)
            for x in (-0.128, 0.128):
                box(Drop(g, (0, 0, -1)), (x, -0.140, 0.0215), (0.018, 0.016, 0.009), c, bev=0.002)


# ================================================================ kapların üst ve yan donanımı
def top_kit(g, cx, s, outer, latch=True):
    """Kabın üstü: kilit kutusu, iki küçük sürgü levhası, boyuna ince boru ve lambalar, arka bölmede yuvarlak yataklar, turuncu takoz."""
    c, rb = KAP, K_['rib']
    yt = CW
    with g.at(Tr(cx, CY, 0)):
        if latch:
            box(Drop(g, (0, -1, 0)), (0.010 * s, yt + 0.003, 0.800), (0.118, 0.006, 0.255), rb, bev=0.002, lvl=1)
            box(Drop(g, (0, -1, 0)), (0.012 * s, yt + 0.036, 0.785), (0.074, 0.062, 0.195), rb, bev=0.010)
            box(g, (0.012 * s, yt + 0.030, 0.905), (0.040, 0.030, 0.040), rb, bev=0.005, lvl=1)
            with g.lvl(1):
                for z in (0.715, 0.850):
                    for sx in (-1, 1):
                        box(g, (0.012 * s + sx * 0.045, yt + 0.016, z), (0.018, 0.022, 0.040), rb, bev=0.003)
                box(g, (0.012 * s, yt + 0.069, 0.785), (0.050, 0.006, 0.150), rb, bev=0.002)
                tube(g, smooth([(0.030 * s, yt + 0.030, 0.685), (0.034 * s, yt + 0.030, 0.650), (0.050 * s, yt + 0.014, 0.600), (0.056 * s, yt - 0.010, 0.520), (0.052 * s, yt - 0.030, 0.440)], 3),
                     0.005, K_['wire'], RUBBER, n=5)
        # sürgü levhaları (eğik) ve dilleri
        for z in (0.292, -0.005):
            with g.at(Tr(0.045 * s, yt - 0.004, z) @ Rx(-0.30)):
                box(g, (0, 0, 0), (0.128, 0.012, 0.078), COLT['panel'], bev=0.003)
                with g.lvl(2):
                    for sx in (-1, 1):
                        nut(g, (sx * 0.052, 0.006, 0.022), (0, 1, 0), 0.012)
            with g.lvl(1):
                plate(g, [(-0.016, 0.0), (0.016, 0.0), (0.020, -0.050), (0.018, -0.075), (0.009, -0.090), (-0.009, -0.090), (-0.018, -0.075), (-0.020, -0.050)][::-1], [], yt - 0.030, yt - 0.018, 'xz', rb, bev=0.002,
                      M=Tr(0.045 * s, 0, z - 0.030))
        # boyuna ince boru ve lambalar
        xp = 0.118 * s
        tube(g, [(xp, yt + 0.020, 0.590), (xp, yt + 0.020, -0.700)], 0.0065, rb, PAINT, n=6)
        for z in (0.440, 0.135):
            with g.at(Tr(xp, yt + 0.022, z)):
                lathe(g, (0, 0, 0), 'z', [(0.0, -0.030), (0.010, -0.028), (0.013, -0.014), (0.019, -0.004), (0.0205, 0.008), (0.018, 0.019), (0.010, 0.025), (0.0, 0.026)], K_['bulb'], PAINT, n=12)
                cyl(g, (0, 0, 0.036), 0.0125, 0.024, 'z', rb, n=10, lvl=1)
        for z in (0.540, -0.10, -0.420, -0.660):
            box(g, (xp, yt + 0.010, z), (0.018, 0.024, 0.020), rb, bev=0.003, lvl=1)
        # arka iki bölmede yuvarlak yataklar
        for z in (-0.850, -0.605):
            for sx in (-1, 1):
                lathe(g, (sx * 0.070, 0.092, z), 'y', [(0.039, 0.0), (0.039, 0.054), (0.035, 0.0595), (0.027, 0.0600), (0.024, 0.0575), (0.0, 0.0585)], c, n=18)
        # turuncu takoz ve kelepçesi
        with g.at(Tr(0.020 * s, yt + 0.030, -0.735)):
            cyl(g, (0, 0, 0), 0.022, 0.098, 'x', K_['orange'], PAINT, n=12, bev=0.004)
            box(g, (0, -0.004, -0.058), (0.072, 0.038, 0.040), rb, bev=0.006)
            sphere(g, (0, 0.018, -0.078), 0.015, 0x86645A, PAINT, n=10, m=7)
            with g.lvl(1):
                for sx in (-1, 1):
                    cyl(g, (sx * 0.027, 0.010, -0.082), 0.009, 0.026, 'z', STEEL_C, STEEL, n=8)
                box(g, (0, 0.0, 0.0), (0.016, 0.052, 0.050), STEEL_C, STEEL, bev=0.004)
        # arka kenarda menteşe ve sürgüler
        with g.lvl(1):
            for x in (-0.100, 0.0, 0.100):
                box(g, (x, yt + 0.003, ZB + 0.014), (0.040, 0.014, 0.036), rb, bev=0.003)
                cyl(g, (x, yt + 0.006, ZB - 0.010), 0.008, 0.042, 'x', STEEL_C, STEEL, n=8)


def outer_right(g):
    """Sağ dış kabın yanı: uzun düz kapak levhası, yuvarlak vidalı tapa, önünde küçük blok."""
    M = Tr(-CXO - CW, CY, 0) @ Matrix(((0, 0, -1, 0), (0, 1, 0, 0), (1, 0, 0, 0), (0, 0, 0, 1)))   # yerel x = z, z dışa (-x)
    with g.at(M):
        box(Drop(g, (0, 0, -1)), (0.510, 0.006, 0.004), (1.028, 0.132, 0.008), K_['cover'], bev=0.002)
        torus(g, (0.908, 0.006, 0.008), 'z', 0.017, 0.0045, K_['cover'], n=18, m=6, lvl=1)
        cyl(g, (0.908, 0.006, 0.009), 0.009, 0.006, 'z', BLACK_C, BLACK, n=10, lvl=1)
        box(g, (1.082, 0.010, -0.031), (0.066, 0.050, 0.050), K_['rib'], bev=0.004)
        with g.lvl(2):
            for x in (0.012, 0.345, 0.66, 0.990):
                for y in (-0.052, 0.064):
                    nut(g, (x + 0.012, y, 0.008), (0, 0, 1), 0.010)
            for y in (-0.030, 0.006, 0.042):
                box(g, (-0.009, y, 0.000), (0.014, 0.012, 0.006), K_['rib'])


def outer_left(g):
    """Sol dış kabın yanı: bağlantı kutuları, siyah fişler, arkada mandal ve siyah tapa."""
    M = Tr(CXO + CW, CY, 0) @ Matrix(((0, 0, 1, 0), (0, 1, 0, 0), (-1, 0, 0, 0), (0, 0, 0, 1)))   # yerel x = -z, z dışa (+x)
    c = K_['rib']
    with g.at(M):
        y = 0.006
        box(g, (-1.133, y, -0.025), (0.132, 0.092, 0.062), c, bev=0.005)
        box(g, (-1.133, y, 0.008), (0.112, 0.074, 0.006), c, bev=0.002, lvl=1)
        box(g, (-0.926, y, -0.028), (0.165, 0.044, 0.056), c, bev=0.004)
        box(g, (-0.740, y, -0.024), (0.085, 0.086, 0.066), c, bev=0.004)
        torus(g, (-0.738, y, 0.010), 'z', 0.026, 0.006, c, n=16, m=6, lvl=1)
        box(g, (-0.613, y, -0.030), (0.100, 0.030, 0.052), c, bev=0.003)
        box(g, (-0.455, y, -0.024), (0.090, 0.062, 0.064), c, bev=0.004)
        cyl(g, (-0.400, y, -0.008), 0.015, 0.024, 'x', c, n=10, lvl=1)
        for x in (-1.036, -0.812, -0.534):
            cyl(g, (x, y, -0.014), 0.013, 0.050, 'x', BLACK_C, BLACK, n=10)
        # arka mandal
        box(g, (0.765, y, -0.030), (0.090, 0.040, 0.052), c, bev=0.004)
        cyl(g, (0.880, y, -0.014), 0.019, 0.145, 'x', c, n=12)
        for x in (0.832, 0.854):
            box(g, (x, y, -0.010), (0.012, 0.072, 0.044), c, bev=0.003, lvl=1)
        lathe(g, (0.958, y, -0.014), 'x', [(0.016, 0.0), (0.017, 0.030), (0.012, 0.052), (0.0, 0.060)], BLACK_C, RUBBER, n=10)


# ================================================================ yükselen kısım
def launcher(g):
    """Yükselen kısım: mil, dört kap, iki beşik levhası, orta gövde (X kaburgalı kapak), yıldız kaburgalı kutu, çanak ve besleme, üst borular."""
    rb, hand = K_['rib'], K_['hand']
    cyl(g, (0, 0, 0), 0.040, 0.60, 'x', STEEL_C, STEEL, n=18)
    for s in (1, -1):                                       # mil flanşları: kökü yükseliş ekseninde
        cyl(g, (s * 0.293, 0, 0), 0.086, 0.024, 'x', COLT['hand'], n=26, bev=0.004)
        cyl(g, (s * 0.332, 0, 0), 0.056, 0.020, 'x', COLT['hand'], n=20, bev=0.004)
        nut_ring(g, (s * 0.342, 0, 0), (s, 0, 0), 0.040, 6, 0.016)
    with g.at(Tr(0, DY, DZF)):
        for (cx, outer) in ((CXO, True), (CXI, False)):
            for s in (1, -1):
                container(g, s * cx, s, outer)
                top_kit(g, s * cx, s, outer, latch=not (s < 0 and not outer))
        outer_right(g)
        outer_left(g)
        yb = CY + CW + 0.036
        for s in (1, -1):
            # iki kabı bağlayan alt ve üst şerit
            xm = s * (CXO + CXI) / 2
            for yy in (CY - CW - 0.003, CY + CW + 0.003):
                boxr(g, xm - 0.0347, xm + 0.0347, yy - 0.003, yy + 0.003, ZB + 0.001, ZF - 0.0305, rb, bev=0.001)          # köşebentlerin bütün boyunu örter
            # beşik levhası: milden kaplara
            xa, xb = X(s, 0.306, 0.326)
            prism(g, [(-0.480, 0.275), (-0.480, 0.205), (-0.225, 0.065), (-0.140, 0.032), (0.040, 0.032), (0.130, 0.046), (0.600, 0.060), (0.600, 0.284), (0.10, 0.294)], xa, xb, 'zy', COL, bev=0.004)
            for (y, z) in ((0.100, 0.540), (0.240, 0.540), (0.100, 0.150), (0.240, 0.0), (0.230, -0.420)):
                box(g, (s * 0.340, y, z), (0.034, 0.055, 0.075), rb, bev=0.004)
            # üst borular: ön enine, köşegenler, arka enine ve kısa ayaklar
            tube(g, [(s * 0.300, yb, 0.585), (s * 1.060, yb, 0.585)], 0.0145, hand, PAINT, n=8)
            cylp(g, (s * 0.962, yb + 0.008, 0.522), (s * 0.302, yb + 0.008, 0.098), 0.0195, hand, PAINT, n=10)
            cylp(g, (s * 0.985, yb + 0.008, -0.655), (s * 0.302, yb + 0.008, -0.232), 0.0195, hand, PAINT, n=10)
            for (x, z) in ((0.966, 0.525), (0.990, -0.658)):
                box(g, (s * x, CY + CW + 0.022, z), (0.034, 0.044, 0.046), rb, bev=0.004)
            for z in (0.098, -0.232):
                box(g, (s * 0.300, yb, z), (0.030, 0.036, 0.060), rb, bev=0.004)
            for x in (0.395, 0.672, 0.960):
                box(g, (s * x, CY + CW + 0.016, 0.585), (0.030, 0.034, 0.034), rb, bev=0.004, lvl=1)
            tube(g, [(s * 0.378, yb - 0.004, -0.772), (s * 1.050, yb - 0.004, -0.772)], 0.0150, hand, PAINT, n=8)
            for x in (0.640, 0.985):
                box(g, (s * x, CY + CW + 0.014, -0.772), (0.028, 0.030, 0.032), rb, bev=0.004, lvl=1)
            tube(g, smooth([(s * 0.458, yb + 0.042, -0.597), (s * 0.458, yb + 0.036, -0.640), (s * 0.458, yb + 0.008, -0.735), (s * 0.458, yb - 0.004, -0.772)], 2), 0.0140, hand, PAINT, n=8)
            # enine borunun T bağlantısı, kalın bileziği ve açık renkli dikmesi
            cyl(g, (s * 0.458, yb + 0.044, -0.597), 0.0235, 0.056, 'x', hand, n=10, bev=0.003)
            cyl(g, (s * 0.258, yb + 0.044, -0.597), 0.0230, 0.120, 'x', hand, n=10, bev=0.003)
            cyl(g, (s * 0.440, CY + CW + 0.036, -0.597), 0.0135, 0.074, 'y', STEEL_C, STEEL, n=10)
            # boyuna ray: yıldız kutunun iki yanında
            boxr(g, *X(s, 0.262, 0.292), 0.300, 0.345, 0.080, 0.600, rb, bev=0.004)
            boxr(g, *X(s, 0.228, 0.262), 0.130, 0.170, 0.100, 0.580, COL, bev=0.004, lvl=1)
        tube(g, [(-0.525, yb + 0.044, -0.597), (0.525, yb + 0.044, -0.597)], 0.0175, hand, PAINT, n=10)
        housing(g)
        dish(g)
        right_boxes(g)
        cables(g)


def bead(g, pts, r, col, lvl=None, n=6):
    """Kabartma kaburga: yüzeye yarı gömük ince boru."""
    tube(g, pts, r, col, PAINT, n=n, caps=True, lvl=lvl)


def housing(g):
    """Orta gövde: üstte çerçeveli X kaburgalı kapak, arkada aşağı sarkan eğik düz levha; önünde yıldız kaburgalı kutu. Altı direğin başına açık."""
    c, rb = COLT['panel'], K_['hand']
    # yan kesit: altı, 80°'de direğin arkasından geçecek kadar yukarıda
    prism(g, [(0.085, 0.190), (0.085, 0.352), (-0.522, 0.352), (-0.522, 0.300), (-0.412, 0.188)], -0.288, 0.288, 'zy', KAP, bev=0.006)
    # öndeki dik duvar (direğin başının önünde)
    boxr(g, -0.286, 0.286, 0.076, 0.192, 0.060, 0.086, KAP, bev=0.004)
    with g.lvl(1):
        for s in (-1, 1):
            boxr(g, *X(s, 0.272, 0.2845), 0.140, 0.195, -0.380, 0.070, KAP, bev=0.003)      # alt kenarda dar yanaklar
    # kapak: taşan kenarlı, üst yüzü pahlı
    y0 = 0.352
    hexa(g, [(-0.300, y0, -0.560), (0.300, y0, -0.560), (0.300, y0, 0.092), (-0.300, y0, 0.092),
             (-0.280, y0 + 0.030, -0.514), (0.280, y0 + 0.030, -0.514), (0.280, y0 + 0.030, 0.076), (-0.280, y0 + 0.030, 0.076)], K_['big'], bev=0.005)
    yt = y0 + 0.030
    fr = rrect(-0.205, -0.446, 0.205, -0.030, 0.028, 3)
    bead(g, [(p[0], yt + 0.001, p[1]) for p in fr + fr[:2]], 0.0125, K_['big'])
    for (sx) in (-1, 1):
        bead(g, [(sx * 0.196, yt + 0.001, -0.435), (sx * 0.010, yt + 0.001, -0.245)], 0.0120, K_['big'])
        bead(g, [(sx * 0.196, yt + 0.001, -0.041), (sx * 0.010, yt + 0.001, -0.231)], 0.0120, K_['big'])
    lathe(g, (0, yt - 0.001, -0.238), 'y', [(0.028, 0.0), (0.026, 0.011), (0.012, 0.016), (0.0, 0.0165)], K_['big'], n=12, lvl=1)
    # saçak (arkada ince levha) ve mandallar
    boxr(g, -0.294, 0.294, y0 + 0.003, y0 + 0.010, -0.590, -0.545, K_['big'], bev=0.002)
    with g.lvl(1):
        cyl(g, (0, y0 - 0.006, -0.592), 0.016, 0.034, 'z', STEEL_C, STEEL, n=10)
        box(g, (0, y0 - 0.020, -0.536), (0.050, 0.044, 0.026), STEEL_C, STEEL, bev=0.004)
        box(g, (0.0, y0 + 0.012, 0.104), (0.060, 0.050, 0.044), STEEL_C, STEEL, bev=0.006)
        box(g, (0.075, yt + 0.002, 0.112), (0.100, 0.014, 0.020), rb, bev=0.003)
        for sx in (-1, 1):
            for z in (-0.46, -0.05):
                box(g, (sx * 0.300, y0 - 0.018, z), (0.020, 0.050, 0.040), rb, bev=0.004)
            for z in (-0.36, -0.13):
                box(g, (sx * 0.292, 0.265, z), (0.012, 0.100, 0.150), c, bev=0.003)
    # yıldız kaburgalı kutu (çanağın arkası); arka alt kenarı direğin önünden kurtulur
    prism(g, [(-0.221, 0.557), (-0.221, 0.198), (0.221, 0.198), (0.221, 0.557)], 0.000, 0.345, 'xz', KAP, bev=0.008)
    prism(g, [(-0.221, 0.206), (-0.221, 0.180), (-0.172, 0.126), (0.172, 0.126), (0.221, 0.180), (0.221, 0.206)], 0.070, 0.345, 'xz', KAP, bev=0.005)
    ys = 0.345
    prism(g, [(-0.228, 0.560), (-0.228, 0.178), (-0.176, 0.119), (0.176, 0.119), (0.228, 0.178), (0.228, 0.560)], ys - 0.030, ys + 0.012, 'xz', K_['big'], bev=0.006)
    yy = ys + 0.012
    hubs = ((0.072, 0.352), (-0.072, 0.346))
    bead(g, [(hubs[0][0], yy, hubs[0][1]), (hubs[1][0], yy, hubs[1][1])], 0.0110, K_['big'])
    for (hx, hz), ends in zip(hubs, (((0.160, 0.235), (0.105, 0.480), (0.165, 0.435)), ((-0.160, 0.230), (-0.100, 0.480), (-0.165, 0.430)))):
        lathe(g, (hx, yy - 0.001, hz), 'y', [(0.018, 0.0), (0.016, 0.010), (0.0, 0.013)], K_['big'], n=12)
        for e in ends:
            bead(g, [(hx, yy, hz), (e[0], yy, e[1])], 0.0105, K_['big'])
    with g.lvl(2):
        for sx in (-1, 1):
            nut_line(g, (sx * 0.214, yy, 0.205), (sx * 0.214, yy, 0.540), 5, (0, 1, 0), 0.011, K_['big'])


def dish(g):
    """Uzaklık radarının çanağı: sığ parabol, kıvrık kenar, arkada üç kaburga ve yatak; önde dört ayaklı besleme."""
    c = (0.0, 0.250, 0.715)
    R = 0.326
    d = 0.100
    f = lambda r: -d * (1 - (r / R) ** 2)
    n = 40
    with g.at(Tr(*c)):
        rr = (0.326, 0.294, 0.242, 0.180, 0.113, 0.045)
        lathe(g, (0, 0, 0), 'z', [(R + 0.004, -0.010), (R + 0.006, 0.004), (R + 0.001, 0.008), (R - 0.006, 0.004)], K_['lid'], n=n)
        ring = lambda r, z: [(r * math.cos(2 * math.pi * k / n), r * math.sin(2 * math.pi * k / n), z) for k in range(n)]
        front = [ring(R - 0.006, 0.004)] + [ring(r, f(r) + 0.001) for r in rr[1:]]
        surf(g, front, K_['lid'], closed_u=True, out=(None, (0, 0, 1)))
        quad(g, ring(0.045, f(0.045) + 0.001), (0, 0, 1), K_['lid'])
        back = [ring(R + 0.004, -0.010)] + [ring(r, f(r) - 0.007) for r in rr[1:]]
        surf(g, back, KAP, closed_u=True, out=(None, (0, 0, -1)))
        # arka kaburgalar (yelpaze)
        for a in (math.pi / 2, math.pi / 2 + 1.00, math.pi / 2 - 1.00, -math.pi / 2 + 0.75, -math.pi / 2 - 0.75):
            u = Vector((math.cos(a), math.sin(a), 0))
            bead(g, [u * r + Vector((0, 0, f(r) - 0.010)) for r in (0.06, 0.16, 0.24, 0.310)], 0.0085, KAP, lvl=1, n=5)
        cyl(g, (0, 0, -d - 0.030), 0.085, 0.060, 'z', KAP, n=20, bev=0.005)
        # besleme: dört ince ayak ve küçük halka
        zf = 0.385
        for k in range(4):
            a = math.pi / 4 + k * math.pi / 2
            u = Vector((math.cos(a), math.sin(a), 0))
            cylp(g, u * (R - 0.004) + Vector((0, 0, 0.004)), u * 0.020 + Vector((0, 0, zf)), 0.0058, K_['lid'], PAINT, n=6)
            with g.lvl(1):
                cyl(g, u * (R + 0.002) + Vector((0, 0, 0.006)), 0.011, 0.018, 'z', K_['lid'], n=8)
        lathe(g, (0, 0, zf), 'z', [(0.014, -0.030), (0.026, -0.026), (0.028, 0.0), (0.026, 0.012), (0.016, 0.014), (0.014, 0.004), (0.0, 0.004)], K_['lid'], n=16)
        # alt yanda yatak kulağı
        prism(g, [(0.110, -0.318), (0.262, -0.306), (0.300, -0.276), (0.312, -0.110), (0.286, -0.090), (0.140, -0.240)], -0.032, -0.014, 'xy', KAP, bev=0.003)
        lathe(g, (0.262, -0.262, -0.014), 'z', [(0.026, 0.0), (0.026, 0.006), (0.020, 0.008), (0.018, 0.022), (0.0, 0.024)], K_['lid'], n=14)
        box(g, (0.232, 0.232, -0.002), (0.034, 0.034, 0.020), K_['lid'], bev=0.004, lvl=1)


def right_boxes(g):
    """Sağ kapların üstündeki iki elektronik kutusu: büyük yassı kutu (kenarı aşınmış açık gri-yeşil) ve kapaklı küçük kutu."""
    c = K_['big']
    yb = CY + CW + 0.006
    # büyük kutu: altında dört ayak
    x0, x1, z0, z1 = -0.850, -0.400, 0.336, 0.806
    boxr(g, x0, x1, yb + 0.020, yb + 0.112, z0, z1, c, bev=0.012, seg=2)
    boxr(g, x0 - 0.004, x1 + 0.004, yb + 0.072, yb + 0.078, z0 - 0.004, z1 + 0.004, c, bev=0.002, lvl=1)
    for x in (x0 + 0.05, x1 - 0.05):
        for z in (z0 + 0.05, z1 - 0.05):
            box(g, (x, yb + 0.010, z), (0.045, 0.026, 0.045), K_['rib'], bev=0.003, lvl=1)
    with g.lvl(1):
        for (x, r) in ((-0.500, 0.0125), (-0.612, 0.021), (-0.705, 0.0125)):
            cyl(g, (x, yb + 0.060, z0 - 0.014), r, 0.034, 'z', STEEL_C, STEEL, n=12, bev=0.002)
        for x in (x0 + 0.03, x1 - 0.03):
            box(g, (x, yb + 0.085, z1 + 0.004), (0.030, 0.030, 0.012), c, bev=0.003)
    with g.lvl(2):
        for z in (z0 + 0.03, (z0 + z1) / 2, z1 - 0.03):
            for x in (x0, x1):
                nut(g, (x, yb + 0.056, z), (-1 if x == x0 else 1, 0, 0), 0.012, col=c)
    # küçük kutu: öndeki kapak bölmesi, yanında alçak levha
    x0, x1, z0, z1 = -0.812, -0.645, -0.342, -0.040
    boxr(g, x0, x1, yb + 0.012, yb + 0.102, z0, z1 - 0.082, c, bev=0.008)
    boxr(g, x0 + 0.004, x1 - 0.004, yb + 0.012, yb + 0.096, z1 - 0.080, z1, c, bev=0.008)
    boxr(g, x0 - 0.122, x0 + 0.004, yb + 0.022, yb + 0.034, -0.320, -0.110, c, bev=0.003)
    with g.lvl(1):
        for x in (x0 - 0.03, x0 - 0.10):
            box(g, (x, yb + 0.010, -0.20), (0.026, 0.026, 0.12), K_['rib'], bev=0.003)
        box(g, ((x0 + x1) / 2, yb + 0.060, z0 - 0.006), (0.050, 0.030, 0.014), STEEL_C, STEEL, bev=0.003)
        hinge(g, ((x0 + x1) / 2, yb + 0.100, z1 - 0.081), 'x', 0.007, 0.14, knuckles=5, col=c)


def cables(g):
    """Kapların üstünde dolaşan ince kablolar."""
    w = K_['wire']
    yb = CY + CW
    R = lambda pts, r=0.0048: tube(g, smooth(pts, 3), r, w, RUBBER, n=5, caps=False, lvl=1)
    # büyük kutudan küçük kutuya iki kablo
    R([(-0.500, yb + 0.066, 0.312), (-0.505, yb + 0.060, 0.262), (-0.560, yb + 0.030, 0.185), (-0.640, yb + 0.020, 0.105), (-0.690, yb + 0.030, 0.040), (-0.700, yb + 0.070, -0.020), (-0.701, yb + 0.080, -0.042)])
    R([(-0.705, yb + 0.066, 0.312), (-0.708, yb + 0.056, 0.262), (-0.726, yb + 0.022, 0.190), (-0.738, yb + 0.015, 0.110), (-0.732, yb + 0.028, 0.040), (-0.730, yb + 0.070, -0.022), (-0.730, yb + 0.080, -0.042)])
    # sürgülerden orta gövdeye
    for s in (1, -1):
        R([(s * 0.885, yb + 0.006, 0.270), (s * 0.800, yb + 0.016, 0.300), (s * 0.690, yb + 0.014, 0.322), (s * 0.560, yb + 0.016, 0.300), (s * 0.470, yb + 0.018, 0.210), (s * 0.390, yb + 0.014, 0.110), (s * 0.315, yb - 0.012, 0.050)])
        R([(s * 0.885, yb + 0.006, -0.018), (s * 0.790, yb + 0.022, 0.020), (s * 0.700, yb + 0.016, 0.046), (s * 0.600, yb + 0.014, 0.020), (s * 0.500, yb + 0.018, -0.010), (s * 0.390, yb + 0.020, 0.006), (s * 0.315, yb - 0.006, 0.0)])
        R([(s * 0.550, yb + 0.006, 0.265), (s * 0.490, yb + 0.022, 0.230), (s * 0.440, yb + 0.018, 0.140), (s * 0.400, yb + 0.012, 0.060), (s * 0.315, yb - 0.030, 0.010)], 0.0042)


# ================================================================ dönen kısım
WP0, WP1 = (0.755, 1.772), (0.225, 2.306)                 # pencerenin dibi ve tepesi (z, y)
fzp = lambda y: 0.073 + (y - 2.250) * 0.1150              # direğin ön yüzü (z)
rzp = lambda y: -0.236 + (y - 2.340) * 0.2360             # direğin arka yüzü (z)
def column(g):
    """Dönen kısım: halka, kama gövde, 45° eğik zırh camlı pencere, direk (yan kollar, X kaburgalı arka levha, makaralar), hortum, kutular."""
    c, hand, pn = COL, COLT['hand'], COLT['panel']
    yr = 1.712
    lathe(g, (0, 0, 0), 'y', [(0.518, 1.690), (0.518, 1.706), (0.511, yr), (0.0, yr)], c, n=56)
    # kama gövde
    side = [(-0.400, yr), (0.700, yr), (0.755, 1.766), (0.222, 2.304), (0.150, 2.268), (0.050, 2.258), (-0.110, 2.258), (-0.130, 2.060), (-0.400, 1.800)]
    prism(Split(g, 50), side, -0.255, 0.255, 'zy', c, bev=0.006)
    rear = [(-0.499, yr), (-0.250, yr), (-0.250, 2.206), (-0.284, 2.206), (-0.499, 1.850)]
    prism(Split(g, 50), rear, -0.217, 0.217, 'zy', c, bev=0.006)
    window(g)
    mast(g)
    # yan kaburgalar ve levhalar (iki yan)
    for s in (-1, 1):
        o = Drop(g, (-s, 0, 0))

        def strip(a, b, w=0.016, t=0.010, lvl=1):
            A_, B_ = Vector((a[0], a[1])), Vector((b[0], b[1]))
            d = (B_ - A_).normalized() * 0.5
            n_ = Vector((-d.y, d.x)) * w
            prism(o, [tuple(A_ - n_), tuple(B_ - n_), tuple(B_ + n_), tuple(A_ + n_)], *X(s, 0.255, 0.255 + t), 'zy', c, bev=0.002, lvl=lvl)
        strip((-0.075, 2.066), (0.225, 2.128))
        strip((0.225, 2.128), (0.110, 1.960), t=0.0112)           # kalınlıklar biraz farklı: birleşimde yüzler aynı düzleme düşmesin
        strip((0.045, 2.092), (0.110, 1.960), t=0.0124)
        strip((0.110, 1.960), (0.000, 1.800), t=0.0136)
        strip((0.420, 1.760), (0.320, 2.170))
        # alt kapak: üstü düz, köşeleri yuvarlak sac
        arc = [(0.276, yr), (0.262, 1.744), (0.238, 1.775), (0.205, 1.800), (0.165, 1.812), (0.040, 1.813), (-0.012, 1.806), (-0.052, 1.787), (-0.088, 1.752), (-0.109, yr)]
        prism(o, arc, *X(s, 0.250, 0.300), 'zy', hand, bev=0.006)
        # pencerenin dip köşesindeki üçgen levha
        prism(g, [(0.320, 2.225), (0.440, 2.110), (0.350, 2.010), (0.290, 2.080)], *X(s, 0.258, 0.272), 'zy', hand, bev=0.003, lvl=1)
    left_side(g)
    right_side(g)


def window(g):
    """Nişancı penceresi: kalın çerçeveli, mavi kaplamalı zırh camı, iki ince dikme; üst köşeleri yuvarlak."""
    M, L = plane_frame(WP0, WP1)
    hand = COLT['hand']
    hw = 0.318
    with g.at(M):
        def outl(w, y0, y1, r, n=5):
            pts = [(-w, y0), (w, y0)]
            for k in range(n + 1):
                a = math.pi / 2 * k / n
                pts.append((w - r + r * math.cos(a), y1 - r + r * math.sin(a)))
            for k in range(n + 1):
                a = math.pi / 2 + math.pi / 2 * k / n
                pts.append((-w + r + r * math.cos(a), y1 - r + r * math.sin(a)))
            return pts
        y0, y1 = 0.000, L + 0.012
        O_ = outl(hw, y0, y1, 0.098)
        I_ = outl(hw - 0.020, y0 + 0.020, y1 - 0.022, 0.080)
        plate(g, O_, [I_[::-1]], -0.030, 0.034, 'xy', hand, bev=0.004)
        quad(g, [(p[0], p[1], 0.022) for p in I_], (0, 0, 1), PANE, GLASS)
        for x in (-0.100, 0.100):
            boxr(Drop(g, (0, 0, -1)), x - 0.0055, x + 0.0055, y0 + 0.018, y1 - 0.020, 0.022, 0.033, hand, bev=0.0015)
        # kat kat cam kenarı: çerçevenin altında ikinci ve üçüncü levha (yandan görünür)
        prism(g, outl(hw - 0.012, y0 + 0.006, y1 - 0.010, 0.088), -0.046, -0.031, 'xy', BRIGHT_C, BRIGHT, lvl=1)
        prism(g, outl(hw - 0.020, y0 + 0.004, y1 - 0.016, 0.082), -0.066, -0.047, 'xy', hand, bev=0.002)
        with g.lvl(1):
            # sol kenarda boru ve kelepçeler; altta silecek motoru ve kolu
            tube(g, smooth([(hw + 0.016, 0.050, 0.030), (hw + 0.018, 0.10, 0.034), (hw + 0.018, L - 0.10, 0.034), (hw + 0.010, L - 0.030, 0.026)], 2), 0.0085, hand, PAINT, n=7)
            for y in (0.12, 0.36, 0.60):
                box(g, (hw + 0.010, y, 0.022), (0.030, 0.034, 0.030), hand, bev=0.003)
                box(g, (-hw - 0.006, y, 0.010), (0.022, 0.040, 0.040), hand, bev=0.003)
            for x in (-0.255, -0.155, 0.155, 0.255):
                box(g, (x, 0.000, 0.016), (0.040, 0.026, 0.050), hand, bev=0.004)
            cyl(g, (0.245, 0.050, 0.042), 0.016, 0.020, 'z', BLACK_C, BLACK, n=10)
            rod(g, [(0.245, 0.050, 0.052), (0.232, 0.190, 0.046)], 0.0042, BLACK_C, n=5, cls=BLACK)
            torus(g, (0.235, 0.110, 0.026), 'z', 0.042, 0.0035, hand, n=16, m=4)
            # dipteki siyah kavisli kol
            rod(g, smooth([(0.10, 0.030, 0.034), (0.10, 0.006, 0.066), (0.10, -0.034, 0.066), (0.10, -0.052, 0.030)], 3), 0.0075, BLACK_C, n=6, cls=BLACK)
        with g.lvl(2):
            for s in (-1, 1):
                nut_line(g, (s * (hw - 0.010), 0.06, 0.034), (s * (hw - 0.010), L - 0.11, 0.034), 7, (0, 0, 1), 0.012, hand)
            nut_line(g, (-0.20, y1 - 0.011, 0.034), (0.20, y1 - 0.011, 0.034), 5, (0, 0, 1), 0.012, hand)
    # sağdaki alet kutusundan öne kıvrılan ince siyah çubuk
    with g.lvl(1):
        rod(g, smooth([(-0.398, 2.146, 0.330), (-0.382, 2.136, 0.396), (-0.380, 2.115, 0.480), (-0.380, 2.055, 0.587), (-0.380, 2.010, 0.618), (-0.380, 1.960, 0.606), (-0.384, 1.905, 0.560), (-0.398, 1.880, 0.504)], 4), 0.0065, BLACK_C, n=6, cls=BLACK)


def mast(g):
    """Direk: iki yan kol (kutu kesit), önde cıvatalı kapak, arkada X kaburgalı levha, açıklık, makaralı eğik levha; yan bağlantı kolları."""
    c, hand, pn = COL, COLT['hand'], COLT['panel']
    py, pz = PITCH[1], PITCH[2]
    for s in (-1, 1):
        post = [(fzp(2.785) - 0.020, 2.785), (fzp(2.235) - 0.020, 2.235), (-0.020, 2.190), (-0.225, 1.930), (-0.270, 1.806), (-0.350, 1.806), (-0.352, 1.870), (-0.300, 2.120),
                (rzp(2.34), 2.340), (rzp(2.828), 2.828)]
        prism(Split(g, 50), post, *X(s, 0.212, 0.266), 'zy', c, bev=0.006)
        # yatak kulağı: milin çevresinde yarım daire
        arc = [(pz + 0.060 * math.cos(a), py + 0.060 * math.sin(a)) for a in [(-0.10 + (math.pi + 0.20) * k / 12) for k in range(13)]]
        prism(Split(g, 50), [(0.000, 2.780)] + arc + [(-0.136, 2.780)], *X(s, 0.216, 0.262), 'zy', c, bev=0.004)
        # arka kenar boyunca kalın şerit
        rim = [(rzp(2.820), 2.820), (rzp(2.34), 2.340), (-0.300, 2.120), (-0.348, 1.892), (-0.300, 1.892), (-0.254, 2.114), (rzp(2.34) + 0.045, 2.340), (rzp(2.820) + 0.042, 2.820)]
        prism(Drop(g, (-s, 0, 0)), rim, *X(s, 0.266, 0.275), 'zy', c, bev=0.002, lvl=1)
        # yan bağlantı kolu: flanşlı
        A, B = Vector((0.023, 2.268)), Vector((-0.306, 1.873))
        d = (B - A).normalized()
        n_ = Vector((-d.y, d.x))
        for (w, xa, xb) in ((0.034, 0.268, 0.292), (0.012, 0.290, 0.312)):
            prism(g, [tuple(A + n_ * w), tuple(B + n_ * w), tuple(B - n_ * w), tuple(A - n_ * w)], *X(s, xa, xb), 'zy', hand if w < 0.02 else c, bev=0.003)
        discs = [(A, 0.054, 0.314), (B, 0.058, 0.318)]
        if s < 0:
            discs.append((Vector((0.025, 1.873)), 0.055, 0.312))
        for (p, r, xe) in discs:
            cyl(g, (s * (0.255 + (xe - 0.255) / 2), p.y, p.x), r, xe - 0.255, 'x', hand, n=22, bev=0.005)
            lathe(g, (s * xe, p.y, p.x), 'x', [(r * 0.86, 0.0), (r * 0.84, s * 0.005), (r * 0.55, s * 0.006), (r * 0.42, s * 0.002), (r * 0.36, s * 0.008), (0.0, s * 0.009)], hand, n=18, lvl=1)
            if p is A or p.x > 0:
                nut_ring(g, (s * xe, p.y, p.x), (s, 0, 0), r * 0.80, 8, 0.013)
        if s < 0:                                           # sağda ikinci yatağa giden kısa kol ve köşebent
            prism(g, [(-0.170, 2.000), (-0.148, 1.950), (0.020, 1.905), (0.015, 1.850), (-0.150, 1.905), (-0.196, 1.955)], *X(s, 0.276, 0.296), 'zy', c, bev=0.003, lvl=1)
            prism(g, [(-0.212, 2.060), (-0.186, 2.072), (-0.136, 1.972), (-0.160, 1.950)], *X(s, 0.292, 0.306), 'zy', hand, bev=0.003, lvl=1)
            with g.lvl(1):                                  # sağ yüzde kapak ve dikey çıtalar
                box(g, (s * 0.268, 2.593, -0.016), (0.008, 0.117, 0.134), pn, bev=0.003)
                boxr(g, *X(s, 0.265, 0.277), 2.300, 2.780, 0.030, 0.052, c, bev=0.003)
            tube(g, smooth([(s * 0.284, 2.730, -0.142), (s * 0.284, 2.480, -0.202), (s * 0.284, 2.330, -0.232), (s * 0.290, 2.140, -0.268), (s * 0.300, 2.080, -0.240), (s * 0.303, 2.040, -0.200)], 3), 0.0095, BLACK_C, RUBBER, n=6, lvl=1)
        else:                                               # solda U biçimli yatak levhası, iki göbek, dar kutu, gergi teli
            U_ = [(-0.037 + 0.060 * math.cos(a), 2.628 - 0.060 * math.sin(a)) for a in [math.pi * k / 10 for k in range(11)]]
            prism(Drop(g, (-1, 0, 0)), [(0.060, 2.780), (0.060, 2.632)] + U_ + [(-0.130, 2.632), (-0.118, 2.780)], 0.264, 0.276, 'zy', c, bev=0.003)
            for (zb_, yb_, rb_) in ((-0.005, 2.700, 0.034), (-0.140, 2.672, 0.028)):
                lathe(g, (0.275, yb_, zb_), 'x', [(rb_, 0.0), (rb_, 0.016), (rb_ * 0.74, 0.022), (rb_ * 0.66, 0.036), (0.0, 0.038)], hand, n=16)
            box(g, (0.271, 2.600, 0.050), (0.022, 0.165, 0.040), hand, bev=0.006, lvl=1)
            tube(g, [(0.306, 2.672, -0.140), (0.322, 2.268, 0.023)], 0.0036, STEEL_C, STEEL, n=5, lvl=1)
        with g.lvl(1):
            box(g, (s * 0.276, 2.395, 0.045), (0.024, 0.102, 0.072), hand, bev=0.005)
        # küçük siyah bloklar
        box(g, (s * 0.330, 2.370, 0.182), (0.050, 0.090, 0.034), BLACK_C, BLACK, bev=0.004)
        rod(g, [(s * 0.262, 2.350, 0.080), (s * 0.292, 2.352, 0.130), (s * 0.322, 2.362, 0.170)], 0.0075, hand, n=6)
    # ön kapak: direğin önünü kaplayan levha, içinde cıvatalı girintili kapak
    Mf, Lf = plane_frame((fzp(2.370), 2.370), (fzp(2.785), 2.785))
    with g.at(Mf):
        hw = 0.268
        O_ = [(-hw, 0.0), (hw, 0.0), (hw, Lf), (-hw, Lf)]
        I_ = rrect(-0.184, 0.046, 0.184, Lf - 0.034, 0.030, 3)
        plate(g, O_, [I_[::-1]], -0.040, 0.0, 'xy', c, bev=0.004)
        quad(g, [(p[0], p[1], -0.010) for p in I_], (0, 0, 1), pn)
        P_ = rrect(-0.212, 0.016, 0.212, Lf - 0.010, 0.014, 2)
        plate(Drop(g, (0, 0, -1)), P_, [I_[::-1]], 0.0, 0.007, 'xy', c, bev=0.002)
        fr = rrect(-0.168, 0.062, 0.168, Lf - 0.050, 0.022, 3)
        bead(g, [(p[0], p[1], -0.009) for p in fr + fr[:2]], 0.005, pn, lvl=1)
        with g.lvl(2):
            for y in (0.030, Lf - 0.022):
                nut_line(g, (-0.19, y, 0.007), (0.19, y, 0.007), 6, (0, 0, 1), 0.013, hand)
            for s in (-1, 1):
                nut_line(g, (s * 0.198, 0.10, 0.007), (s * 0.198, Lf - 0.09, 0.007), 3, (0, 0, 1), 0.013, hand)
        # küçük üçgen kanca
        tube(g, [(0.060, -0.014, 0.010), (0.080, 0.036, 0.014), (0.100, -0.014, 0.010)], 0.0038, STEEL_C, STEEL, n=5, lvl=1)
    # kapağın altındaki dar levha (pencerenin arkasında kalan boşluk)
    Ma, La = plane_frame((fzp(2.235) - 0.014, 2.235), (fzp(2.372) - 0.014, 2.372))
    with g.at(Ma):
        box(g, (0, La / 2, -0.012), (0.436, La, 0.018), pn, bev=0.002)
        with g.lvl(1):
            for x in (-0.15, 0.02, 0.16):
                box(g, (x, La * 0.55, 0.006), (0.050, 0.045, 0.022), hand, bev=0.004)
    # direğin tepesi ve içindeki kablo kangalı
    hexa(g, [(-0.214, 2.808, rzp(2.808) + 0.01), (0.214, 2.808, rzp(2.808) + 0.01), (0.214, 2.764, 0.112), (-0.214, 2.764, 0.112),
             (-0.214, 2.822, rzp(2.822) + 0.01), (0.214, 2.822, rzp(2.822) + 0.01), (0.214, 2.778, 0.112), (-0.214, 2.778, 0.112)], c, bev=0.003)
    with g.lvl(1):
        for k in range(6):
            torus(g, (-0.030 + 0.016 * k, 2.852, -0.060), 'x', 0.032, 0.0070, COLT['hose'], RUBBER, n=14, m=5)
        tube(g, smooth([(-0.035, 2.845, -0.085), (-0.070, 2.866, -0.096), (-0.105, 2.856, -0.092), (-0.150, 2.872, -0.070), (-0.190, 2.850, -0.050)], 3), 0.0060, K_['wire'], RUBBER, n=5)
        box(g, (-0.130, 2.846, -0.020), (0.110, 0.050, 0.060), hand, bev=0.004)
        box(g, (0.130, 2.842, -0.030), (0.090, 0.044, 0.050), hand, bev=0.004)
    # arka levha: X kaburga, üstte açık renk çıta ve üç menteşe, altta cıvatalı kenar
    Mr, Lr = plane_frame((rzp(2.376), 2.376), (rzp(2.816), 2.816), flip=True)
    with g.at(Mr):
        # dış normal geriye: yerel z dışa (geriye) bakar
        box(g, (0, Lr / 2, -0.010), (0.424, Lr, 0.016), pn, bev=0.003)
        for s in (-1, 1):
            bead(g, [(s * 0.168, 0.052, -0.0015), (0.0, Lr / 2, -0.001)], 0.0050, pn, lvl=1)
            bead(g, [(s * 0.168, Lr - 0.060, -0.0015), (0.0, Lr / 2, -0.001)], 0.0050, pn, lvl=1)
            boxr(g, s * 0.203 - 0.008, s * 0.203 + 0.008, 0.0, Lr, -0.006, 0.006, c, bev=0.002, lvl=1)
        boxr(g, -0.218, 0.218, -0.014, 0.014, -0.014, 0.008, c, bev=0.003)
        boxr(g, -0.240, 0.240, Lr - 0.006, Lr + 0.018, -0.020, 0.010, hand, bev=0.004)
        for x in (-0.158, 0.0, 0.158):
            box(g, (x, Lr - 0.030, 0.002), (0.086, 0.014, 0.012), hand, bev=0.003, lvl=1)
        with g.lvl(2):
            nut_line(g, (-0.195, 0.0, 0.008), (0.195, 0.0, 0.008), 4, (0, 0, 1), 0.012, hand)
    # açıklık: koyu iç duvar, altında çıta, içinde kablo çatalı
    boxr(g, -0.212, 0.212, 2.203, 2.380, -0.130, -0.120, COLT['dark'], BLACK)
    boxr(g, -0.212, 0.212, 2.200, 2.214, -0.285, -0.122, c, bev=0.002, lvl=1)
    boxr(g, -0.214, 0.214, 2.206, 2.232, -0.292, -0.270, hand, bev=0.004)
    with g.lvl(1):
        for (x0, x1) in ((0.048, 0.024), (0.008, 0.012), (-0.030, -0.014)):
            rod(g, [(x0, 2.300, -0.170), (x1, 2.222, -0.250)], 0.006, hand, n=5)
    # makaralı eğik levha: orta şerit, iki yanda alt alta ikişer makara ve topuk
    Ms, Ls = plane_frame((-0.499, 1.850), (-0.284, 2.206), flip=True)
    with g.at(Ms):
        boxr(Drop(g, (0, 0, -1)), -0.030, 0.030, 0.006, Ls - 0.020, 0.0, 0.014, hand, bev=0.003)
        box(Drop(g, (0, 0, -1)), (0, 0.040, 0.020), (0.056, 0.060, 0.014), hand, bev=0.003, lvl=1)
        box(Drop(g, (0, 0, -1)), (0, Ls - 0.052, 0.020), (0.062, 0.056, 0.014), hand, bev=0.003, lvl=1)
        for s in (-1, 1):
            px = s * 0.160
            for (py_, r) in ((0.158, 0.046), (0.300, 0.042)):
                for dx in (-0.019, 0.019):                  # kanat biçimli kulaklar
                    prism(g, [(0.050, 0.000), (-0.046, 0.000), (-0.010, 0.058), (0.010, 0.058)], px + dx - 0.003, px + dx + 0.003, 'zy', hand, bev=0.002, lvl=1,
                          M=Tr(0, py_, 0) @ Rx(math.pi / 2))         # düz dönme: aynalama yüzleri ters bırakıyordu
                    hexa(g, [(px + dx * 1.1, py_ - 0.040, 0.0), (px + dx * 2.5, py_ - 0.040, 0.0), (px + dx * 2.5, py_ - 0.032, 0.0), (px + dx * 1.1, py_ - 0.032, 0.0),
                             (px + dx * 1.1, py_ - 0.030, 0.040), (px + dx * 1.3, py_ - 0.030, 0.040), (px + dx * 1.3, py_ - 0.024, 0.040), (px + dx * 1.1, py_ - 0.024, 0.040)], hand, bev=0.0015, lvl=1)
                lathe(g, (px, py_, 0.036), 'x', [(r * 0.62, -0.012), (r, -0.012), (r + 0.002, -0.008), (r * 0.82, 0.0), (r + 0.002, 0.008), (r, 0.012), (r * 0.62, 0.012)], STEEL_C, STEEL, n=20)
                cyl(g, (px, py_, 0.036), 0.011, 0.058, 'x', BRIGHT_C, BRIGHT, n=10)
            box(g, (px, 0.076, 0.012), (0.040, 0.030, 0.024), hand, bev=0.004)
            lathe(g, (px, 0.046, 0.0), 'z', [(0.030, 0.0), (0.029, 0.014), (0.018, 0.022), (0.0, 0.025)], hand, n=14)
            tube(g, [(px, 0.076, 0.030), (px, 0.158, 0.068), (px, 0.300, 0.068), (px, Ls + 0.010, 0.046), (px * 0.95, Ls + 0.060, 0.010)], 0.0045, STEEL_C, STEEL, n=5, lvl=1)


def left_side(g):
    """Sol yan: zırhlı hortum ve kutusu, köşesi pahlı eğik kutu, boru korkuluk, raf ve alt kutu."""
    hand = COLT['hand']
    prism(Drop(g, (-1, 0, 0)), [(0.012, 2.416), (-0.066, 2.474), (-0.162, 2.332), (-0.080, 2.274)], 0.264, 0.274, 'zy', hand, bev=0.003)      # dirsek tabanı
    with g.lvl(2):
        for (z, y) in ((-0.004, 2.410), (-0.066, 2.456), (-0.146, 2.334), (-0.080, 2.290)):
            nut(g, (0.274, y, z), (1, 0, 0), 0.015, None, hand)
    H = smooth([(0.276, 2.420, -0.030), (0.300, 2.395, -0.058), (0.306, 2.350, -0.090), (0.308, 2.276, -0.140), (0.308, 2.145, -0.187), (0.308, 2.030, -0.220), (0.306, 1.940, -0.231), (0.306, 1.850, -0.234)], 4)
    tube(g, H, 0.031, COLT['hose'], RUBBER, n=10, pat=P_THREAD)
    tube(g, smooth([(0.270, 2.424, -0.022), (0.298, 2.402, -0.050), (0.306, 2.352, -0.088), (0.308, 2.286, -0.134)], 3), 0.041, hand, PAINT, n=12)
    boxr(g, 0.256, 0.345, 1.712, 1.856, -0.337, -0.183, hand, bev=0.008)
    with g.lvl(1):
        torus(g, (0.308, 2.029, -0.220), 'y', 0.034, 0.006, hand, n=16, m=6)
        rod(g, [(0.310, 2.036, -0.186), (0.300, 2.020, -0.262)], 0.0075, hand, n=6)
        box(g, (0.285, 2.090, -0.200), (0.050, 0.018, 0.060), hand, bev=0.004)
    # eğik kutu: dış ön köşesi geniş pahlı, üstü arkaya alçalır
    pl = [(0.462, 0.377), (0.626, 0.322), (0.796, 0.172), (0.796, 0.130), (0.462, 0.130)]
    yT = lambda z: 2.140 - (0.330 - z) * 0.235
    n = len(pl)
    lo = [(x, 1.908, z + 0.014) for (x, z) in pl]
    hi = [(x, yT(z), z - 0.014) for (x, z) in pl]
    cn = Vector((0.640, 2.02, 0.230))
    bm = bmesh.new()
    L_, H_ = [bm.verts.new(p) for p in lo], [bm.verts.new(p) for p in hi]
    for k in range(n):
        bm.faces.new((L_[k], L_[(k + 1) % n], H_[(k + 1) % n], H_[k]))
    bm.faces.new(L_)
    bm.faces.new(H_)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bmesh.ops.bevel(bm, geom=bm.edges[:], offset=0.016, segments=2, profile=0.5, affect='EDGES')
    g.put(bm, T['box'], PAINT)
    with g.lvl(1):
        for z in (0.150, 0.165):
            prism(g, [(z - 0.008, 1.900), (z + 0.008, 1.900), (z, 1.950)], 0.793, 0.803, 'zy', hand, bev=0.002)
    # korkuluk: iki yanda dik boru, köşegen, taban; üstte ve altta bağ
    for x in (0.446, 0.822):
        rod(g, smooth([(x, 2.110, 0.275), (x, 2.122, 0.200), (x, 2.118, 0.166), (x, 2.040, 0.160), (x, 1.862, 0.150)], 2), 0.0110, hand, n=8)
        rod(g, [(x, 2.124, 0.170), (x, 1.892, 0.305)], 0.0100, hand, n=8)
        rod(g, [(x, 1.905, 0.440), (x, 1.856, 0.136)], 0.0125, hand, n=8)
        cyl(g, (x, 2.108, 0.283), 0.013, 0.030, 'z', BRIGHT_C, BRIGHT, n=10, lvl=1)
        cyl(g, (x, 1.908, 0.448), 0.015, 0.030, 'z', hand, n=10, lvl=1)
    rod(g, [(0.446, 1.856, 0.140), (0.822, 1.856, 0.140)], 0.0110, hand, n=8)
    rod(g, [(0.446, 1.903, 0.425), (0.822, 1.903, 0.425)], 0.0110, hand, n=8)
    rod(g, [(0.255, 2.140, 0.166), (0.455, 2.120, 0.166)], 0.0105, hand, n=8)
    hexa(g, [(0.255, 1.712, 0.110), (0.255, 1.712, 0.190), (0.255, 1.860, 0.180), (0.255, 1.860, 0.125), (0.500, 1.840, 0.120), (0.500, 1.840, 0.175), (0.500, 1.858, 0.175), (0.500, 1.858, 0.120)], COL, bev=0.004)
    # alt kutu: üstte ve altta taşan kuşak, gövdeye bitişik
    boxr(g, 0.256, 0.744, 1.716, 1.866, 0.284, 0.560, hand, bev=0.006)
    boxr(g, 0.256, 0.752, 1.836, 1.872, 0.278, 0.568, hand, bev=0.004)
    boxr(g, 0.256, 0.752, 1.714, 1.754, 0.205, 0.566, hand, bev=0.004)
    with g.lvl(2):
        nut_line(g, (0.735, 1.872, 0.300), (0.735, 1.872, 0.550), 5, (0, 1, 0), 0.013, hand)
        nut_line(g, (0.300, 1.872, 0.552), (0.700, 1.872, 0.552), 5, (0, 1, 0), 0.013, hand)
    with g.lvl(1):
        for z in (0.34, 0.50):
            box(g, (0.660, 1.706, z), (0.060, 0.020, 0.044), hand, bev=0.003)
        tube(g, smooth([(0.700, 1.800, 0.284), (0.700, 1.790, 0.210), (0.560, 1.775, 0.060), (0.400, 1.770, 0.000), (0.262, 1.780, -0.020)], 3), 0.011, BLACK_C, RUBBER, n=6)


def right_side(g):
    """Sağ önde alet kutusu: siyah ayak üstünde açık yeşil gövde, eğik ön yüzünde pencere, üstünde öne açılan siper; yanında halka tutamak."""
    hand = COLT['hand']
    x0, x1 = -0.554, -0.402
    kt = 0x646C50
    prism(g, [(0.328, 1.792), (0.500, 1.792), (0.500, 1.935), (0.458, 2.030), (0.328, 2.043)], x0, x1, 'zy', kt, bev=0.006)
    boxr(g, x0 + 0.010, x1 - 0.006, 1.714, 1.796, 0.336, 0.490, BLACK_C, BLACK, bev=0.004)
    # siper: iki yanak, sırt ve üst levha; içi siyah, öne açık
    for (xa, xb) in ((x0, x0 + 0.007), (x1 - 0.007, x1)):
        prism(g, [(0.336, 2.040), (0.424, 2.216), (0.288, 2.152)], xa, xb, 'zy', COLT['hand'], bev=0.0015)
    xa_, xb_ = x0 + 0.0015, x1 - 0.0015
    hexa(g, [(xa_, 2.040, 0.336), (xb_, 2.040, 0.336), (xb_, 2.044, 0.343), (xa_, 2.044, 0.343), (xa_, 2.150, 0.286), (xb_, 2.150, 0.286), (xb_, 2.154, 0.293), (xa_, 2.154, 0.293)], BLACK_C, BLACK)
    xa_, xb_ = x0 - 0.001, x1 + 0.001
    hexa(g, [(xa_, 2.149, 0.288), (xb_, 2.149, 0.288), (xb_, 2.213, 0.424), (xa_, 2.213, 0.424), (xa_, 2.156, 0.285), (xb_, 2.156, 0.285), (xb_, 2.220, 0.422), (xa_, 2.220, 0.422)], COLT['hand'], bev=0.001)
    M, L = plane_frame((0.500, 1.938), (0.460, 2.028))      # eğik ön yüz: küçük pencere ve açık renkli levha
    with g.at(Tr((x0 + x1) / 2, 0, 0) @ M):
        box(Drop(g, (0, 0, -1)), (-0.032, L / 2, 0.004), (0.070, 0.078, 0.008), BRIGHT_C, BRIGHT, bev=0.002)
        box(Drop(g, (0, 0, -1)), (-0.032, L / 2, 0.009), (0.050, 0.058, 0.003), 0x46507A, GLASS)
        box(Drop(g, (0, 0, -1)), (0.042, L / 2, 0.003), (0.052, 0.074, 0.006), K_['cover'], bev=0.002)
    with g.lvl(1):
        # yan yüzde halka tutamak ve mandallar
        torus(g, (x0 - 0.014, 1.827, 0.411), 'x', 0.034, 0.0065, hand, n=18, m=6)
        box(g, (x0 - 0.006, 1.797, 0.411), (0.014, 0.022, 0.030), hand, bev=0.003)
        for y in (1.830, 1.980):
            box(g, (x0 - 0.004, y, 0.346), (0.010, 0.040, 0.022), hand, bev=0.002)
        prism(g, [(0.500, 1.740), (0.548, 1.726), (0.556, 1.760), (0.520, 1.900), (0.500, 1.908)], x0 + 0.030, x0 + 0.042, 'zy', kt, bev=0.002)
        cyl(g, (x0 + 0.060, 1.830, 0.548), 0.020, 0.044, 'z', hand, n=12, bev=0.003)
    # taşıyıcı konsol
    hexa(g, [(-0.255, 1.742, 0.330), (-0.255, 1.742, 0.480), (-0.255, 1.800, 0.480), (-0.255, 1.800, 0.330), (x1 - 0.002, 1.742, 0.345), (x1 - 0.002, 1.742, 0.470), (x1 - 0.002, 1.786, 0.470), (x1 - 0.002, 1.786, 0.345)],
         COL, bev=0.004)
    with g.lvl(1):
        tube(g, smooth([(-0.298, 1.806, 0.130), (-0.330, 1.800, 0.150), (-0.338, 1.770, 0.190), (-0.336, 1.726, 0.235)], 3), 0.0135, hand, PAINT, n=8)
        cyl(g, (-0.304, 1.806, 0.128), 0.020, 0.020, 'x', hand, n=10)


def turntable(g):
    """Çatıda sabit halka: kalın, kenarı yuvarlatılmış; içte cıvata sırası, öne bakan küçük kutu."""
    lathe(g, (0, 0, 0), 'y', [(0.648, 1.644), (0.657, 1.658), (0.655, 1.681), (0.641, 1.694), (0.616, 1.698), (0.531, 1.698), (0.524, 1.692), (0.524, 1.650)], None, n=60)
    nut_ring(g, (0, 1.698, 0), (0, 1, 0), 0.565, 24, 0.020)
    box(Drop(g, (0, -1, 0)), (0.245, 1.676, 0.715), (0.120, 0.046, 0.080), T['hand'], bev=0.005, lvl=1)


# ================================================================ kuruluş
def build(g):
    TRACK_LINKS.clear()
    WELDS.clear()
    EMB.clear()
    T_HOOK[0] = BOYA + 3                                    # kancalar boya kancasında çıplak çeliğe döner
    HS = Tr(0, 0, ZSH)                                      # gövdenin ölçüleri kendi çerçevesinde; dönüş eksenine göre 7 cm önde
    with g.part('base'):
        with g.at(HS):
            hull(g, T)
            running_gear(g)
            fenders(g, T)
            front(g, T)
            for s in (1, -1):
                headlight(g, s, T)
                antenna(g, s, T)
                EMB.append(HS @ emblem_plate(g, s, z=2.636 if s > 0 else 2.776))
            left_lamp(g, T)
            roof_deck(g, T)
            side_racks(g, T)
            side_left(g, T)
            side_right(g, T)
            rear(g, T)
            pkm(g, T)
        turntable(g)
    TRACK_LINKS[:] = [(a[0], a[1], (a[2][0] + ZSH, a[2][1]), (a[3][0] + ZSH, a[3][1])) + tuple(a[4:]) for a in TRACK_LINKS]
    with g.part('yaw'):
        column(g)
    with g.part('pitch'):
        launcher(g)
    for cx in (CXO, -CXO, CXI, -CXI):
        nm = g.store()
        with g.part(nm):
            front_lid(g, cx)
    gy = cull_hidden(g)
    GEO[:] = [g]
    if any('toplar.py' in a for a in sys.argv) and not any(a.startswith('--sekil') for a in sys.argv):
        kes(g)                                              # yalnız UV açılırken: boşluklu adaları (halka, uzun kıvrık şerit) böler, biçim değişmez
    print('GIZLI YUZ', gy, 'UCGEN', g.tris(), {n: sum(len(f) - 2 for f, p in zip(g.F, g.fpart) if g.parts[p] == n) for n in g.parts if n != 'recoil'},
          'duzey', [sum(len(f) - 2 for f, l in zip(g.F, g.flvl) if l == k) for k in (0, 1, 2)])


def rnd_segs(seed, n, x0, x1, z0, z1, y, ln=(0.015, 0.07), r=(0.0016, 0.0036)):
    """Yatay yüzde rastgele kısa çizikler (dünya uzayı)."""
    import random
    R_ = random.Random(seed)
    out = []
    for _ in range(n):
        cx, cz, a, L = R_.uniform(x0, x1), R_.uniform(z0, z1), R_.uniform(0, math.pi), R_.uniform(*ln)
        dx, dz = L / 2 * math.cos(a), L / 2 * math.sin(a)
        out.append(((cx - dx, y, cz - dz), (cx + dx, y, cz + dz), R_.uniform(*r)))
    return out


def launcher_paint(P, C, C0, near):
    """Yükselen kısmın ve kapakların lekeleri (kullanıcının görsellerinden): bölmelerin üstünde ve köşelerinde kahve kir, açık yontuk kaburga kenarları,
    kapak levhasında soluk dikey akıntı, ön kapakların kıvrımlarında kahve toz ve daha yeşil kubbe, çanakta çizik ve noktalı aşınma, kabartma kaburgaların
    parlak sırtı, üst kutuda beyaz çizikler, aşınmış borular, turuncu takozların altında pas lekesi."""
    import numpy as np
    L_, f, mix = P.lin_hex, P.fbm, P.mix
    x, y, z, ny = P.x, P.y, P.z, P.ny
    cov = P.cover
    clip = lambda v: np.clip(v, 0, 1)
    pit = cov & (P.pid == P.PID['pitch'])
    lids = cov & (P.pid != P.PID['pitch']) & (P.pid != P.PID['yaw']) & (P.pid != P.PID['base'])

    def put(m, col, k):
        nonlocal C
        C = mix(C, (L_(col) if isinstance(col, int) else col), (k * m).astype(np.float32))

    vary = (0.82 + 0.36 * P.hi)[..., None]
    yl, zl = y - 2.740, z + 0.030                           # çizim çerçevesi
    hx = np.abs(x)
    cx_ = np.where(hx > (CXO + CXI) / 2, CXO, CXI)
    xc, yc = hx - cx_, yl - CY                              # kabın eksenine göre
    n3 = f(x * 2.6 + 1.5, y * 2.6 + 4.2, z * 2.6 + 0.7, 3)
    n9 = f(x * 10 + 3.4, y * 10 + 1.7, z * 10 + 6.1, 3)
    n22 = f(x * 23 + 2.1, y * 23 + 5.3, z * 23 + 0.4, 3)
    n45 = f(x * 47 + 1.9, y * 47 + 3.3, z * 47 + 7.4, 2)
    drip = f(x * 9 + 2.1, y * 0.6 + 1.9, z * 9 + 4.2, 3)
    drip2 = f(x * 26 + 6.1, y * 1.1 + 2.9, z * 26 + 3.2, 2)
    cav = clip((0.92 - P.AO) / 0.40)
    cs = clip((0.92 - P.AOS) / 0.35)                        # dar kıvrımlar
    up, dn = clip((ny - 0.35) / 0.4), clip((-ny - 0.35) / 0.4)
    side = clip(1 - np.abs(ny) * 1.6)
    # genel: güneş görmüş boya kahveye çalar
    pa = (pit | lids) & (P.cls == PAINT)
    put(pa, L_(0x6C664C) * vary, 0.14 * clip(0.3 + 1.2 * (n3 - 0.3)))
    # kap bölmeleri: üstte kahve kir ve gölge, köşelerde birikinti, dikey soluk akıntı; alt pah daha yeşil
    core = pit & near(KAP) & (hx > 0.34) & (np.abs(yc) < 0.157)
    put(core, L_(0x483B2A) * vary, 0.24 * clip((yc - 0.040) / 0.075) * clip(0.45 + 0.8 * n9) * (1 - 0.35 * up))
    put(core, L_(0x3E3325) * vary, 0.50 * cav * clip(0.35 + 0.9 * n9))
    put(core, L_(0x6B4A33) * vary, 0.08 * up * clip((n9 - 0.44) / 0.16))
    put(pit & (near(KAP) | near(K_['rib'])) & (hx > 0.34), L_(0x6A6A3C) * vary, 0.45 * up)               # üstten bakınca sarımsı yeşil (üst görselde ölçüldü)
    put(core, L_(0x4A402C) * vary, 0.24 * side * clip((drip - 0.50) / 0.08))
    put(core, L_(0x3A3422) * vary, side * np.clip(0.35 + 1.4 * yc, 0.18, 0.56))                          # yan çukurlar: çerçevenin gölgesinde, yukarı doğru koyu kahve
    put(core, L_(0x566048) * vary, 0.25 * clip((-yc - 0.074) / 0.03) * (1 - dn))
    put(core, L_(0x2C2B20) * vary, 0.30 * dn)
    # sol dış kabın dördüncü bölmesinde iki paslı perçin yeri (sol yan görselde)
    for (py, pz) in ((2.922, 0.184), (2.854, 0.184)):
        d = np.hypot(y - py, z - pz)
        put(core & (x > 0.90), L_(0x6E3F2A) * vary, 0.75 * clip((0.0125 - d) / 0.004) + 0.25 * clip(1 - np.abs(z - pz) / 0.008) * clip((py - y) / 0.01) * clip(1 - (py - y) / 0.06))
    # kaburgalar ve köşebentler: kenarlarında açık yontuk, üst yüzlerde toz, altta koyu
    rib = pit & near(K_['rib'])
    put(rib, L_(0x939480) * vary, 0.46 * clip((n22 - 0.55) / 0.05) * clip((n9 - 0.40) / 0.10) * (1 - 0.7 * dn))
    put(rib, L_(0x6A4630) * vary, 0.55 * clip((n22 - 0.66) / 0.03) * clip((n3 - 0.45) / 0.1))
    put(rib, L_(0x2F2D22) * vary, 0.26 * dn)
    put(rib | core, L_(TOZ) * vary, 0.04 * up * clip(0.4 + n3))
    # sağ yandaki uzun kapak: soluk dikey akıntılar, cıvata çevresi koyu
    cvp = pit & near(K_['cover']) & (x < -0.95)
    put(cvp, L_(0x8B8765) * vary, 0.26 * clip((drip2 - 0.50) / 0.12))
    put(cvp, L_(0x4E4C34) * vary, 0.24 * clip((drip - 0.50) / 0.10))
    put(cvp, L_(0x3E3828), 0.35 * cs)
    # ön kapaklar: kıvrımlarda kahve toz, halkanın çevresi koyu, kubbe daha yeşil, kenarlar ve takviyelerin sırtı açık
    ld = lids & near(K_['lid'])
    rr = np.hypot(hx - cx_, yc)
    hh = np.maximum(np.abs(hx - cx_), np.abs(yc))
    zk = zl - ZF                                            # kapağın kendi kalınlığı boyunca
    put(ld, L_(0x8E8A68) * vary, 0.22 * clip(0.4 + n3))
    put(ld & (rr < 0.056), L_(0x5E6A3E) * vary, 0.42)
    put(ld & (rr >= 0.056), L_(0x5C4833) * vary, 0.62 * clip(1.2 * cs) * clip(0.5 + 0.9 * n9))
    put(ld & (rr > 0.054) & (rr < 0.112), L_(0x5A4632) * vary, 0.34 * clip((n9 - 0.34) / 0.2) * clip(1 - np.abs(rr - 0.082) / 0.030))
    put(ld & (rr > 0.112) & (hh < 0.150), L_(0x6A563E) * vary, 0.28 * clip((n9 - 0.44) / 0.16))
    put(ld & (hh > 0.1515), L_(0xA8A48A) * vary, 0.50 * clip((n22 - 0.40) / 0.12))
    diag = np.abs(np.abs(hx - cx_) - np.abs(yc)) / 1.4142
    ridge = ld & (rr > 0.060) & (diag < 0.0060) & (P.nz > 0.55) & (zk > 0.030)
    put(ridge, L_(0xABA88C) * vary, 0.42 * clip((n22 - 0.38) / 0.14))
    put(ld & (rr < 0.05), L_(0x9DA07E) * vary, 0.30 * clip((n22 - 0.60) / 0.05))
    # çanak: kahveye çalan gri yeşil, sol üstten sağ alta çizik, dibinde koyu küme, iki noktalı aşınma şeridi, sönük halka izleri
    dv = yl - 0.250
    ds = pit & near(K_['lid'])
    rd = np.hypot(x, dv)
    face = ds & (rd < 0.319) & (P.nz > 0.3) & (zl < 0.735)
    put(ds, L_(0x6A6852) * vary, 0.42)
    line = np.full(x.shape, 9.0, np.float32)
    pts = ((-0.182, 0.160), (-0.103, 0.080), (-0.046, -0.011), (0.046, -0.125), (0.148, -0.194))
    for p, q in zip(pts, pts[1:]):
        line = np.minimum(line, seg_d(x, dv, p, q))
    sp = f(x * 120 + 2.0, dv * 120 + 1.0, 0 * z, 2)
    put(face, L_(0x2F3127), 0.70 * clip((0.0095 - line) / 0.004) * clip((sp - 0.34) / 0.12))
    put(face, L_(0x2C2E26), 0.62 * clip(1 - np.hypot(x - 0.148, dv + 0.190) / 0.060) ** 0.6 * clip((sp - 0.36) / 0.10))
    th = np.degrees(np.arctan2(dv, x))
    for (ra, rb_, ta, tb) in ((0.168, 0.262, -6.0, 46.0), (0.212, 0.288, -136.0, -62.0)):
        band = clip((rd - ra) / 0.012) * clip((rb_ - rd) / 0.012) * clip((th - ta) / 6) * clip((tb - th) / 6)
        put(face, L_(0x34362B), 0.55 * band * clip((sp - 0.50) / 0.06) * clip(0.5 + n9))
    put(face, L_(0x8D8B73) * vary, 0.16 * clip((f(rd * 46, th * 0.02, 0 * z, 2) - 0.50) / 0.1))
    put(ds & (rd > 0.322), L_(0x9A977F) * vary, 0.45 * clip((n22 - 0.42) / 0.12))
    # kabartma kaburgalar (orta kapak ve yıldız kutu): sırtları parlamış, açık
    bg = pit & near(K_['big'])
    rg = bg & (((y > 3.1275) & (hx < 0.222) & (zl < 0.0) & (zl > -0.470)) | ((y > 3.1020) & (hx < 0.215) & (zl > 0.205)))
    C = (C * np.where((bg & (ny > 0.5))[..., None], np.array([1.10, 1.06, 0.95], np.float32), 1.0)).astype(C.dtype)      # üst kutular: güneşte biraz açık ve sıcak
    put(rg, L_(0xB0B1A2) * vary, 0.66 * clip((n22 - 0.34) / 0.12))
    put(bg & ~rg, L_(0x5A4E3A) * vary, 0.30 * clip((n9 - 0.48) / 0.14) * up)
    # sağ kutular: üstünde ve kenarında beyaz çizikler, yontuklar
    bt = bg & (x < -0.38)
    idx = np.nonzero(bt & (ny > 0.7) & (y > 3.13))
    if len(idx[0]):
        C = scratches(P, C, idx, rnd_segs(5, 14, -0.84, -0.41, 0.32, 0.76, 3.157) + rnd_segs(9, 5, -0.81, -0.65, -0.36, -0.08, 3.146), 0xC4C2B4, 0.50)
    e = np.minimum(np.minimum(np.abs(x + 0.850), np.abs(x + 0.400)), np.minimum(np.abs(z - 0.306), np.abs(z - 0.776)))
    put(bt & (y > 3.145) & (e < 0.016), L_(0xB0AE9C) * vary, 0.40 * clip((n22 - 0.46) / 0.08))
    # borular ve elle tutulan parçalar: boyası incelmiş, yer yer çelik
    hand = pit & near(K_['hand'])
    wr = clip((n22 - 0.50) / 0.07) * clip((n9 - 0.36) / 0.12)
    put(hand, L_(0x8E918A) * vary, 0.58 * wr * clip(0.45 + 0.6 * ny + 0.3))
    P.GL = (P.GL + 0.16 * hand * wr).astype(np.float32)
    # lambalar, turuncu takozlar ve altlarındaki pas lekesi
    put(pit & near(K_['bulb']), L_(0x6A6450), 0.35 * clip((0.060 - np.abs(yl - 0.32)) / 0.06) * clip((n22 - 0.40) / 0.2) + 0.30 * cs)
    org = pit & near(K_['orange'])
    put(org, L_(0x5E3C24) * vary, 0.50 * clip((n22 - 0.46) / 0.12) + 0.3 * cs)
    for s in (-1, 1):
        for c_ in (CXO, CXI):
            d = np.hypot((x - s * (c_ + 0.02)) * 0.9, z + 0.765)
            put(pit & (rib | core) & (yl > 0.20), L_(0x6B4630) * vary, 0.42 * clip(1 - d / 0.135) * clip((n9 - 0.36) / 0.2))
    # arka kapaklar: yarıklarda koyu kir, cıvataların altında kısa pas akıntısı, açık kenar
    cap = pit & near(K_['cap'])
    put(cap, L_(0x3E3526) * vary, 0.58 * clip(1.2 * cs) * clip(0.5 + n9))
    put(cap, L_(0x5C4834) * vary, 0.28 * clip((drip2 - 0.54) / 0.08))
    put(cap, L_(0x8D8E77) * vary, 0.34 * clip((n22 - 0.60) / 0.05) * (P.nz < -0.5))
    put(cap & (hh > 0.150), L_(0x939480) * vary, 0.40 * clip((n22 - 0.46) / 0.10))
    return C


def column_paint(P, C, C0, near):
    """Dönen kısmın lekeleri: direkte soluk dikey akıntı, aşınmış kapaklar, halkada yağ, pencere camının kenarında kahve toz, açık renkli sağ dikme."""
    import numpy as np
    L_, f, mix = P.lin_hex, P.fbm, P.mix
    x, y, z, ny = P.x, P.y, P.z, P.ny
    cov = P.cover
    clip = lambda v: np.clip(v, 0, 1)
    yaw = cov & (P.pid == P.PID['yaw'])

    def put(m, col, k):
        nonlocal C
        C = mix(C, (L_(col) if isinstance(col, int) else col), (k * m).astype(np.float32))

    vary = (0.82 + 0.36 * P.hi)[..., None]
    n3 = f(x * 2.6 + 7.5, y * 2.6 + 1.2, z * 2.6 + 3.7, 3)
    n9 = f(x * 10 + 5.4, y * 10 + 2.7, z * 10 + 1.1, 3)
    n22 = f(x * 23 + 8.1, y * 23 + 0.3, z * 23 + 5.4, 3)
    drip = f(x * 10 + 1.1, y * 0.5 + 3.9, z * 10 + 2.2, 3)
    drip2 = f(x * 27 + 3.1, y * 0.9 + 0.9, z * 27 + 8.2, 2)
    cs = clip((0.92 - P.AOS) / 0.35)
    side = clip(1 - np.abs(ny) * 1.6)
    up = clip((ny - 0.35) / 0.4)
    pa = yaw & (P.cls == PAINT)
    put(pa, L_(0x57543D) * vary, 0.14 * clip(0.3 + 1.2 * (n3 - 0.3)))
    put(pa, L_(0x2E2C21) * vary, 0.22 * side * clip((drip - 0.51) / 0.08))
    put(pa, L_(0x6C6A55) * vary, 0.10 * side * clip((0.45 - drip) / 0.06) * clip((drip2 - 0.44) / 0.15))
    put(pa, L_(0x2C271D) * vary, 0.28 * clip(1.1 * cs) * clip(0.5 + n9))
    put(pa, L_(DUST) * vary, 0.10 * up * clip(0.4 + n3))
    hand = yaw & near(COLT['hand'])
    put(hand, L_(0x7C7D6B) * vary, 0.14 * clip((n22 - 0.56) / 0.05) * clip((n9 - 0.42) / 0.10))
    put(pa, L_(0x3A2E22) * vary, 0.50 * clip((n22 - 0.675) / 0.025) * clip((n9 - 0.45) / 0.10))
    # dipte pas ve toz; halkanın üstünde yağlı koyu iz
    put(pa & (y < 1.86), L_(0x4E4433) * vary, 0.20 * clip((1.86 - y) / 0.14) * clip(0.3 + n9))
    ring = yaw & (y < 1.716) & (ny > 0.8)
    put(ring, L_(0x2A261C), 0.45 * clip(0.2 + 1.1 * n9))
    P.GL = (P.GL + 0.10 * ring * n9).astype(np.float32)
    # direğin ön kapağı: yatay soluk silme izleri ve ortada açık aşınma beneği
    fp = yaw & near(COLT['panel']) & (z > -0.02) & (y > 2.37) & (y < 2.79) & (np.abs(x) < 0.19)
    put(fp, L_(0x6E7262) * vary, 0.20 * clip((f(x * 3.0, y * 24 + 1.0, 0 * z, 2) - 0.52) / 0.1))
    put(fp, L_(0x9DA092) * vary, 0.75 * clip(1.25 - np.hypot((x + 0.046) / 0.030, (y - 2.613) / 0.014)) * clip((n22 - 0.30) / 0.2))
    # pencere camı düz ve koyu: yalnız kenarında ince toz, parlaklığı kısık; üst kenarda açık çizgi; sağ dikme (aracın solu) boyası gitmiş açık kahve
    M, Lw = plane_frame(WP0, WP1)
    I = np.array(M.inverted(), np.float32)
    v = I[1, 0] * x + I[1, 1] * y + I[1, 2] * z + I[1, 3]
    w = I[2, 0] * x + I[2, 1] * y + I[2, 2] * z + I[2, 3]
    gls = yaw & near(PANE)
    if gls.any():
        e = np.minimum(np.minimum(0.298 - np.abs(x), v - 0.020), Lw - 0.010 - v)
        e = np.minimum(e, np.minimum(np.abs(np.abs(x) - 0.100), 1.0) + 0.006)
        du = 0.42 * clip(1 - e / 0.016) * clip(0.35 + 0.9 * n9) + 0.10 * clip(1 - v / 0.10) * clip(0.3 + n3)
        C = np.where(gls[..., None], C * 0.86, C).astype(C.dtype)          # koyu: güneşte açık leylak duruyordu
        put(gls, L_(0x4E4A40) * vary, clip(du))
        P.GL = (P.GL - 0.42 * gls - 0.30 * gls * clip(du)).astype(np.float32)
    bar = hand & (np.abs(np.abs(x) - 0.100) < 0.0075) & (w > 0.018) & (w < 0.0345) & (v > 0.01) & (v < Lw)
    put(bar & (x > 0), L_(0x9A8A6E) * vary, 0.80 * clip((n22 - 0.30) / 0.12))
    put(bar & (x < 0), L_(0x1E211C), 0.72)
    fr = hand & (w > 0.0300) & (w < 0.0362) & (v > -0.01) & (v < Lw + 0.02) & (np.abs(x) < 0.325)
    put(fr & (v > Lw - 0.06), L_(0x9A8B72) * vary, 0.55 * clip((n22 - 0.38) / 0.1))
    put(fr & ~bar & (x > 0.28), L_(0x8F907C) * vary, 0.50 * clip((n22 - 0.36) / 0.12))
    put(fr & (v < 0.03), L_(0x7A5C40) * vary, 0.55 * clip((n9 - 0.36) / 0.14))
    # sol eğik kutu: ön köşesinde açık çizikler, üstten inen koyu akıntı
    bx = yaw & near(T['box'])
    put(bx, L_(0x66654F) * vary, 0.22 * clip(0.4 + n3))
    put(bx & (x > 0.66), L_(0x23261F), 0.55 * clip((x - 0.66) / 0.06) * clip((y - 1.98) / 0.08) * clip(0.4 + n9) * clip((z - 0.14) / 0.02))
    put(bx, L_(0x8C8A76) * vary, 0.12 * clip((n22 - 0.59) / 0.05) * clip((n9 - 0.43) / 0.1))
    return C


def emblem_paint(P, C):
    """NVA'nın yuvarlak amblemi (kullanıcının iki yan görselinden ölçüldü): siyah, kırmızı, altın dikey alan; ortada başak çelengi içinde çekiç ve pergel;
    ince açık çerçeve. Yanaktaki diskin yerel koordinatında çizilir, sonra boya sınıfına geçer ve hafif solar."""
    import numpy as np
    L_, f = P.lin_hex, P.fbm
    ii = np.nonzero(P.cover & (P.cls == DIAL) & (P.pid == P.PID['base']))
    if not len(ii[0]):
        return C
    C = C.copy()
    x, y, z = P.x[ii], P.y[ii], P.z[ii]
    R0 = 0.115
    n9 = f(x * 12 + 1.0, y * 12 + 2.0, z * 12 + 3.0, 3)
    n40 = f(x * 46 + 4.0, y * 46 + 1.0, z * 46 + 2.0, 2)
    col = C[ii].copy()
    done = np.zeros(len(x), bool)

    def mx(a, b, t):
        t = np.clip(t, 0, 1).astype(np.float32)[:, None]
        return a * (1 - t) + b * t

    sm = lambda d, e=0.018: np.clip(0.5 + d / (2 * e), 0, 1)
    for M in EMB:
        I = np.array(M.inverted(), np.float32)
        u = (I[0, 0] * x + I[0, 1] * y + I[0, 2] * z + I[0, 3]) / R0
        v = (I[1, 0] * x + I[1, 1] * y + I[1, 2] * z + I[1, 3]) / R0
        w = I[2, 0] * x + I[2, 1] * y + I[2, 2] * z + I[2, 3]
        r = np.hypot(u, v)
        m = (np.abs(w) < 0.02) & (r < 1.05)
        if not m.any():
            continue
        a = L_(0x1E1F1E) * np.ones((len(u), 3), np.float32)
        a = mx(a, L_(0xB0332C), sm(u + 0.345))
        a = mx(a, L_(0xD9B53A), sm(u - 0.345))
        gold, deep = L_(0xCFA040), L_(0x7A5320)
        # çelenk: başak dişli dış kenar, içinde koyu damarlar, üstte aralık
        rho = np.hypot(u, v - 0.02)
        th = np.degrees(np.arctan2(u, v - 0.02))            # 0 tepede
        leaf = np.abs(np.sin(np.radians(th) * 9.0))
        ring = sm(np.minimum(rho - (0.375 + 0.02 * leaf), (0.560 - 0.045 * (1 - leaf)) - rho)) * sm((np.abs(th) - 9.0) / 60.0, 0.02)
        a = mx(a, gold, ring)
        a = mx(a, deep, 0.50 * ring * np.clip((0.35 - leaf) / 0.2, 0, 1) + 0.35 * ring * np.clip(1 - np.abs(rho - 0.465) / 0.022, 0, 1))
        # çelengi saran şeritler
        for (ua, ub, vv, hw) in ((-0.56, -0.35, -0.20, 0.030), (0.30, 0.51, -0.20, 0.030), (-0.29, 0.29, -0.435, 0.028)):
            a = mx(a, L_(0x2A1C16), 0.85 * sm(np.minimum(np.minimum(u - ua, ub - u), hw - np.abs(v - vv))))
        a = mx(a, gold, sm(np.minimum(0.27 - np.abs(u), 0.050 - np.abs(v + 0.515))))
        # pergel ve çekiç
        for s in (-1, 1):
            a = mx(a, gold, sm(0.030 - seg_d(u, v, (s * 0.022, 0.16), (s * 0.235, -0.18))))
        a = mx(a, gold, sm(np.minimum(0.175 - np.abs(u), 0.022 - np.abs(v + 0.08))))
        a = mx(a, deep, 0.35 * sm(0.014 - np.abs(np.abs(u) - 0.058)) * (v < 0.16) * (v > -0.30))
        a = mx(a, gold, sm(np.minimum(0.042 - np.abs(u), np.minimum(0.24 - v, v + 0.36))))
        a = mx(a, gold, sm(np.minimum(0.168 - np.abs(u), 0.048 - np.abs(v - 0.25))))
        a = mx(a, L_(0xC9C7BC), sm(r - 0.950))
        col = np.where(m[:, None], a, col)
        done |= m
    # solma, ince toz, küçük yontuklar
    col = np.where(done[:, None], mx(col, L_(TOZ), 0.10 + 0.10 * n9), col)
    col = np.where((done & (n40 > 0.735))[:, None], mx(col, L_(0x5B634D), 0.75 * np.ones(len(x))), col)
    C[ii] = col
    P.cls[ii] = PAINT
    return C


def paint(P):
    """Boya kancası: önce gövde (_mtlb.hull_paint), sonra fırlatıcı, direk ve amblem."""
    import numpy as np
    if GEO:
        uncover(P, GEO[0])
    C0 = P.C.copy()
    near = lambda h: np.all(np.abs(C0 - P.lin_hex(h)) < 0.0004, axis=-1)
    C = hull_paint(P, P.C, C0, near, T, BOYA, zs=ZSH, dust=DUST, mud=MUD, rust=0x4C392B, wear=WEAR)
    C = launcher_paint(P, C, C0, near)
    C = column_paint(P, C, C0, near)
    yaw = P.cover & (P.pid == P.PID['yaw'])
    lau = P.cover & (P.pid != P.PID['base'])
    C = soften_streaks(P, C, WEAR, keep=0.35, mask=lau)
    C = rain_streaks(P, C, lau & ~yaw & (P.cls == PAINT), k=0.12, wash=0.07, dust=TOZ)
    C = rain_streaks(P, C, yaw & (P.cls == PAINT), k=0.10, wash=0.03, dust=DUST)
    C = unfade(P, C, yaw & (P.cls == PAINT), WEAR, keep=0.25)
    C = unfade(P, C, lau & ~yaw & (P.cls == PAINT), WEAR, keep=0.30)
    kp = near(KAP) | near(K_['rib']) | near(K_['hand']) | near(K_['cover']) | near(K_['cap'])            # kaplarda açık toz yalnız yanlarda
    C = old_dust(P, C, (lau & ~yaw & (P.cls != GLASS) & (P.cls != DIAL)) * (1 - 0.85 * kp * np.clip((P.ny - 0.25) / 0.35, 0, 1)), WEAR, DUST, TOZ)
    P.GL = (P.GL + 0.10 * (yaw & (P.cls == PAINT))).astype(np.float32)
    kn = (P.pid == P.PID['pitch']) & P.cover & (near(KAP) | near(K_['rib']))                          # kapların kaburgaları: ince olduğu için kenar
    C = (C * np.where(kn[..., None], np.array([1.04, 1.0, 0.94], np.float32), 1.0)).astype(C.dtype)      # aşınması bütün yüzü çıplak çeliğe çeviriyordu,
    P.AOS[kn] = np.minimum(P.AOS[kn], 0.84)                                                              # koşucunun aşınması burada kısılır
    P.C = emblem_paint(P, C)


def old_dust(P, C, mask, wear, new, old):
    """Koşucunun tozu (DUST) gövde için koyulaştırıldı; fırlatma kaplarının rengi aynı kalsın diye aradaki fark burada önceden eklenir."""
    import numpy as np
    x, y, z = P.x, P.y, P.z
    up = np.clip((P.ny - 0.25) / 0.6, 0, 1)
    side = 1 - np.clip((np.abs(P.ny) - 0.35) / 0.35, 0, 1)
    cav = np.clip((0.92 - P.AOS) / 0.5, 0, 1)
    dn = P.fbm(x * 2.3 + 3.3, y * 2.3, z * 2.3 + 9.1, 3)
    stk2 = P.fbm(x * 8 + 1.0, y * 0.4 + 3.0, z * 8 + 2.0, 3)
    a = np.clip(0.6 * up ** 1.3 * (0.3 + 0.7 * dn) * (0.65 + 0.35 * cav) + 0.25 * side * np.clip((stk2 - 0.58) / 0.2, 0, 1) * 0.5, 0, 0.88) * wear * mask
    d = (P.lin_hex(old) - P.lin_hex(new)) * (0.82 + 0.36 * P.n2)[..., None]
    return (C + d * (a / (1 - a))[..., None]).astype(C.dtype)
