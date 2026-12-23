# ZSU-23-4M2 "Şilka": GM-575 şasisi (yanda altı çift diskli yürüyüş tekeri, dönüş makarası yok, arkada zincir dişlisi),
# kapalı kaynaklı taret, dört 23 mm 2A7 topu (AZP-23). M2 Afganistan'daki dağ savaşı için değiştirilmiş sürüm: radar sökülmüş,
# yerinde yuvarlak kapak (veri/zsu234.md). Ölçüler, yerleşim ve kararlar: S/arac/cikti/zsu234/plan.md. Ortak parçalar (palet,
# GM-575 yürüyüş takımı, lambalar, aletler, 23 mm namlu): _sovpalet.py.
# Eksenler: x yan (+x aracın solu), y yukarı, z ileri; y=0 paletin altı; köken taretin dönüş ekseni.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bmesh
from mathutils import Vector, Matrix
from toplar_kit import *
from _sovpalet import *

BOYA = 0x5A643C        # ХВ-518 koruyucu yeşil ("защитный"): 1956'dan 1980'lerin ortasına dek Sovyet zırhlılarının standart boyası
                       # (A.MIG "Russian Greens"); sayısal renk ölçünü bulunamadı, ton dönem fotoğraflarından (veri/zsu234.md)
PRIMER = 0x6A3B2B      # kırmızı-kahve astar (ГФ-021)
DUST = 0x948A70        # lös tozu (Afganistan; ilk pişirmede 0xA09276 tekerleri baştan sona bej yapıyordu, yeşil görünmüyordu)
MUD = 0x5C4E3C         # çamur (kuruyunca açılır)
RUST = 0x6B3A1E
WEAR = 1.1
SOOT = 0.55
LOD_TRIS = (28000, 4500)

GXU, GXL, GDY = 0.135, 0.21, 0.16      # üst ve alt namlu çiftinin yanal yeri, muyludan dikey uzaklık (ön ve yan görünüş)
PITCH = (0.0, 2.09, 1.30)
TIPS = [(GXL, -GDY, 1.63), (-GXL, -GDY, 1.63), (GXU, GDY, 1.34), (-GXU, GDY, 1.34)]
TIP = TIPS[0]
ELEV = (-4.0, 85.0)
RECOIL = (0.02, 0.02)                  # gaz işlemeli 2A7: namlu kısa geri teper (değer bulunamadı, tahmin)
Z0B = 0.40                             # namluların (soğutma gömleğinin) kökü, beşiğin ön levhasının önünde (yerel z)

# ---------------------------------------------------------------- ölçüler (plan.md)
HXS = 1.50             # üst gövde (sponson) yan levhalarının dış yüzü
HXL = 1.10             # alt gövde yanları
YD = 1.66              # güverte
YSP = 1.00             # sponson altı
YB = 0.40              # gövde altı (yerden yükseklik 400 mm)
ZN, YN = 3.12, 1.00    # burun: üst ve alt glasinin birleştiği yer
ZGT = 2.20             # glasinin üstü (ortada)
ZC = 2.40              # köşelerde sponsonun ön yüzü (far yuvasının arka duvarı)
ZR = -3.245            # arka levha
ZLB = 2.92             # alt ön levhanın altı
ZRB = -3.10            # alt arka levhanın altı
YFB = 1.19             # ön çamurluk kutularının üstü
TXC = 1.345            # palet ortası
SPEC = gm_track_spec()
RW = 0.335
YW = SPEC.grouser + SPEC.eout + SPEC.ein + RW        # 0,38
ZW = (2.09, 1.18, 0.42, -0.34, -1.10, -1.86)
ZI, YI, RI = 2.64, 0.63, 0.258
ZS, YS = -2.69, 0.61
TEETH = 13
TW0, TW1 = 0.035, 0.145                               # tekerin iki diski palet ortasından bu aralıkta
# taret
TXS, YCH, TYR, TXR = 1.30, 2.17, 2.42, 1.14           # yan yüz, yan yüzün kırıldığı yer (eğik omuz), tavan, tavanın kenarı
TY0 = 1.745            # taretin altı
TZF = 1.69             # yanak kutularının düz önü
TZB = -1.84            # arka duvar
ZSTEP = 0.45           # tavanın önündeki basamak (yanak kutularının arkası)
SLOT = 0.30            # top yuvasının yarı eni
CX, CZ = 0.64, -0.455  # komutan kubbesi (solda)
LX, LZ, LY, LR = 1.68, -3.47, 1.16, 0.13              # kurtarma kütüğü (yarı boy, yeri, yarıçap)
YEX = 1.465            # egzoz ağızlarının yüksekliği

D = 0x2E3133           # koyu çelik (mekanizma)
HAND = 0x5A643D        # BOYA'nın eşi: elle aşınan tutamaklar ve kapak kenarları
FUEL = 0x5A653C        # BOYA'nın eşi: yakıt ve yağ dolum kapakları
LOG_C = 0x4E3D2C       # kurtarma kütüğü (kabuk)
EXT_C = 0x9E2418       # yangın söndürücü (kırmızı)
GRILLE_C = 0x5B643C    # BOYA'nın eşi: motor ızgarasının çubukları (kanca kirletir)
HEAT_C = 0x6E4A2E      # egzoz korkuluğu (ısıdan kararmış çelik)
GREEN_L = 0x2F6B3C     # konum lambası camı (yeşil)
HOSE_C = 0x2A2B2A      # soğutma hortumu (örgülü, koyu)


def X(s, a, b):
    """s yanında |x| a..b aralığı (küçükten büyüğe)."""
    return (a, b) if s > 0 else (-b, -a)


def slab(g, a, b, t, x0, x1, col=None, cls=PAINT, lvl=None, pat=None):
    """(z, y) kesitinde a→b kenarında, x0..x1 boyunca t kalınlığında levha (dış yüz kenarda, kalınlık içe: kesit saat yönü
    tersine sarılı)."""
    d = Vector((b[0] - a[0], b[1] - a[1])).normalized()
    n = Vector((-d.y, d.x))
    a2 = (a[0] + n.x * t, a[1] + n.y * t)
    b2 = (b[0] + n.x * t, b[1] + n.y * t)
    P = [(x0, a[1], a[0]), (x1, a[1], a[0]), (x1, a2[1], a2[0]), (x0, a2[1], a2[0]),
         (x0, b[1], b[0]), (x1, b[1], b[0]), (x1, b2[1], b2[0]), (x0, b2[1], b2[0])]
    hexa(g, P, col, cls, lvl=lvl, pat=pat)


def glacis_frame():
    """Üst glasi çerçevesi: köken burun (x=0), yerel x yan, y glasi boyunca yukarı, z dış normal."""
    A, B = Vector((ZN, YN)), Vector((ZGT, YD))
    d = (B - A).normalized()
    v = Vector((0, d.y, d.x))
    w = Vector((1, 0, 0)).cross(v)
    M = Matrix.Identity(4)
    for r_ in range(3):
        M[r_][0], M[r_][1], M[r_][2] = (1, 0, 0)[r_], v[r_], w[r_]
    return Tr(0, A.y, A.x) @ M, (B - A).length


def side_frame(s, z, y, x=None):
    """Gövde yan yüzü (x = s*HXS): yerel z dışa, y yukarı (yerel x araç boyunca; simetrik parçalar için)."""
    x = s * HXS if x is None else x
    return basis((x, y, z), (s, 0, 0), (0, 1, 0))


def chain(g, pts, r=0.006, L=0.034, lvl=1):
    """Zincir: noktalar boyunca sıra sıra uzun halkalar (birbirine dik)."""
    P = [Vector(p) for p in pts]
    with g.lvl(lvl):
        for a, b in zip(P, P[1:]):
            seg = (b - a).length
            n = max(1, int(seg / (L * 0.78)))
            u = (b - a).normalized()
            side = u.cross(Vector((0, 1, 0)))
            if side.length < 0.2:
                side = u.cross(Vector((1, 0, 0)))
            side.normalize()
            for k in range(n):
                c = a + u * (seg * (k + 0.5) / n)
                sd = side if k % 2 == 0 else u.cross(side).normalized()
                with g.at(basis(c, sd, u)):
                    torus(g, (0, 0, 0), 'z', L * 0.32, r, STEEL_C, STEEL, n=10, m=5, M=Sc(0.7, 1.35, 1))


def shackle(g, c, normal, up=(0, 1, 0), R=0.045, r=0.014):
    """U çeki gözü (levhaya kaynaklı iki kulak arasında pimli U demir)."""
    M = basis(c, normal, up)
    with g.at(M):
        for sx in (-1, 1):
            box(g, (sx * R, 0.02, 0.025), (0.026, 0.07, 0.05), bev=0.006)
        cyl(g, (0, 0.035, 0.03), 0.010, 2 * R + 0.05, 'x', STEEL_C, STEEL, n=8)
        torus(g, (0, 0.035, 0.03), 'z', R, r, STEEL_C, STEEL, n=16, m=6, a0=math.pi, a1=2 * math.pi, M=Sc(1, 1.2, 1))


def tow_hook(g, c, normal):
    """Büyük çeki kancası (köşelerde): kaynaklı taban, kanca ve kilit dili."""
    M = basis(c, normal, (0, 1, 0))
    with g.at(M):
        box(g, (0, 0, 0.03), (0.13, 0.15, 0.06), bev=0.012)
        torus(g, (0, -0.01, 0.09), 'x', 0.06, 0.024, n=16, m=6, a0=-math.pi * 0.95, a1=math.pi * 0.4)
        with g.lvl(1):
            box(g, (0, 0.05, 0.10), (0.05, 0.03, 0.05), STEEL_C, STEEL, bev=0.006)
            cyl(g, (0, 0.05, 0.10), 0.012, 0.15, 'x', STEEL_C, STEEL, n=8)


def marker(g, c, d=(0, 0, 1), stalk=0.04, lens=GREEN_L):
    """Konum lambası: küçük silindir gövde, renkli cam, kısa siper, altında ayak."""
    M, _ = look(c, Vector(c) + Vector(d))
    with g.at(M):
        lathe(g, (0, 0, 0), 'z', [(0.0, -0.05), (0.024, -0.048), (0.03, -0.03), (0.03, 0.0), (0.034, 0.002), (0.034, 0.008)], n=14)
        cyl(g, (0, 0, 0.006), 0.026, 0.006, 'z', lens, GLASS, n=14)
        with g.lvl(1):
            box(g, (0, 0.036, 0.0), (0.075, 0.006, 0.05))
        cylp(g, (0, -0.02, -0.025), (0, -0.03 - stalk, -0.025), 0.010, n=8)


# ================================================================ gövde
def hull(g):
    """Kaynaklı gövde: alt gövde (paletlerin arasında), iki yanda paletlerin üstüne taşan sponsonlar, burunda 54° üst glasi
    ve alt levha, güverte (taret deliği), arka levha ve eğik alt arka levha. Sağ önde sponson yanı far kutusunun dış duvarı
    olarak öne uzanır (kullanıcının sağ yan ve ön görünüşü); solda far yuvası açık."""
    T = 0.015
    yg = YN + (ZN - ZC) * (YD - YN) / (ZN - ZGT)        # glasinin z=ZC'deki yüksekliği (1,517)
    for s in (-1, 1):
        prism(g, [(ZLB, YB), (ZN, YN), (ZR, YSP), (ZRB, YB)], *X(s, HXL - T, HXL), 'zy')
        if s < 0:
            poly = [(ZR, YSP), (ZC, YSP), (ZC, YFB), (2.605, YFB), (2.715, 1.617), (2.60, YD), (ZR, YD)]
        else:
            poly = [(ZR, YSP), (ZC, YSP), (ZC, YD), (ZR, YD)]
        prism(g, poly, *X(s, HXS - T, HXS), 'zy')
        boxr(g, *X(s, HXL, HXS - T), YSP, YSP + 0.012, ZR + T, ZC)
        boxr(g, *X(s, HXL, HXS - T), YFB, YD - 0.016, ZC - T, ZC)
        # glasinin yan levhası (köşede): kutunun üstünden glasiye üçgen ve glasi ile güverte arasındaki basamak
        prism(g, [(ZC, YN), (ZN, YN), (ZC, yg)], *X(s, HXL - T, HXL), 'zy')
        prism(g, [(ZC, yg), (ZC, YD), (ZGT, YD)], *X(s, HXL - T, HXL), 'zy')
    # glasi, alt ön levha, alt, alt arka levha (alt gövde eninde)
    slab(g, (ZN, YN), (ZGT, YD), 0.02, -HXL + T, HXL - T)
    slab(g, (ZLB, YB), (ZN, YN), 0.02, -HXL + T, HXL - T)
    slab(g, (ZRB, YB), (ZLB, YB), 0.02, -HXL + T, HXL - T)
    slab(g, (ZR, YSP), (ZRB, YB), 0.02, -HXL + T, HXL - T)
    # arka levha (tam en)
    boxr(g, -HXS, HXS, YSP, YD, ZR, ZR + T)
    # güverte: taret deliği iki yarıda (UV adaları küçük kalsın)
    RG = 0.92
    for sz in (1, -1):
        arc_ = [(RG * math.cos(math.pi * k / 32), sz * RG * math.sin(math.pi * k / 32)) for k in range(33)]
        if sz > 0:
            poly = [(HXS, 0.0)] + arc_ + [(-HXS, 0.0), (-HXS, ZC), (-HXL, ZC), (-HXL, ZGT), (HXL, ZGT), (HXL, ZC), (HXS, ZC)]
        else:
            poly = [(HXS, 0.0)] + arc_ + [(-HXS, 0.0), (-HXS, ZR), (HXS, ZR)]
        plate(g, poly, [], YD - 0.016, YD, 'xz')
    # taret yatağı bileziği (taretin eteğinin altında, alçak)
    lathe_s(g, (0, 0, 0), 'y', [(RG, YD - 0.06), (RG, YD + 0.01), (RG + 0.01, YD + 0.018), (RG + 0.09, YD + 0.018),
                                (RG + 0.10, YD + 0.006), (RG + 0.10, YD)], n=48, sectors=6)
    # kaynak dikişleri
    with g.lvl(1):
        for s in (-1, 1):
            weld(g, [(s * HXS, YD, ZC), (s * HXS, YD, ZR)])
            weld(g, [(s * HXS, YSP, ZC), (s * HXS, YSP, ZR)])
            weld(g, [(s * HXS, YD, ZR), (s * HXS, YSP, ZR)])
            weld(g, [(s * HXL, YN, ZN), (s * HXL, YD, ZGT)])
            weld(g, [(s * HXL, YB, ZLB), (s * HXL, YN, ZN)])
            weld(g, [(s * HXL, YSP, ZR), (s * HXL, YB, ZRB)])
        weld(g, [(-HXL, YD, ZGT), (HXL, YD, ZGT)])
        weld(g, [(-HXL, YN, ZN), (HXL, YN, ZN)])
        weld(g, [(-HXS, YD, ZR), (HXS, YD, ZR)])
        weld(g, [(-HXL, YB, ZLB), (HXL, YB, ZLB)])


def running_gear(g):
    """İki yanda: altı yürüyüş tekeri ve burulma kolları, amortisörler (en.wiki: sol 1. ve 5., sağ 1. ve 6.), yaylı tamponlar
    (TPU t_9.2: sol 1, 3, 4, 5, 6; sağ 1, 3, 4, 6), avara, krankı ve gergisi, zincir dişlisi ve son dişli kutusu, palet. Üst yol
    normal gerginlikte yalnız 3. ve 4. tekere yaslanır (TPU t_9.2)."""
    nodes = [((ZS, YS), ('S', TEETH), 0.0)]
    for z in ZW[::-1]:
        nodes.append(((z, YW), RW + SPEC.ein, 0.0))
    nodes.append(((ZI, YI), RI + SPEC.ein, 0.0))
    yt = YW + RW + SPEC.ein
    top = [((ZW[2], yt), 0.030), ((ZW[3], yt), 0.004), (None, 0.026)]
    pins, pitch, nd = track_pins(nodes, SPEC, top=top)
    Rp = nd[0][1]
    phase = sprocket_phase(pins, (ZS, YS), Rp)
    for s in (-1, 1):
        xc = s * TXC
        xi = xc - s * (TW1 + 0.004)
        for i, z in enumerate(ZW):
            roadwheel_gm(g, xc, s, (z, YW), R=RW, gap=TW0, w=TW1 - TW0)
            piv = arm_gm(g, xc, s, (z, YW), s * HXL, xi)
            if (s > 0 and i in (0, 4)) or (s < 0 and i in (0, 5)):
                shock_gm(g, s, (z, YW), piv, s * HXL)
            if (s > 0 and i in (0, 2, 3, 4, 5)) or (s < 0 and i in (0, 2, 3, 5)):
                bumpstop_gm(g, s, z + 0.13, YW + 0.20, s * HXL)
        idler_gm(g, xc, s, (ZI, YI), R=RI, gap=TW0, w=TW1 - TW0)
        idler_crank_gm(g, xc, s, (ZI, YI), (ZI + 0.17, YI - 0.11), s * HXL, xi, tens_to=(ZI + 0.31, YB + 0.08))
        sprocket_gm(g, xc, s, (ZS, YS), Rp, TEETH, phase, hub_x=s * HXL)
        track(g, xc, s, pins, SPEC)
    return len(pins), pitch


# ================================================================ ön
def front(g):
    """Ön: glaside sürücü kapağı (SOLDA), önünde gözetleme blokları; SAĞDA yedek bakla rafı ve kürek; ortada korna ve çeki
    halatı kangalı; köşelerde siper altında ikişer far ve konum lambası (sağda kapalı far kutusu, solda geride açık yuva);
    ön kutular, lastik çamur sacları; burun kirişi, alt levhada köşe kancaları, üç U göz, iki dikey diş, tapa; kancalar arasında
    çeki halatı."""
    MG, LG = glacis_frame()
    with g.at(MG):
        # sürücü kapağı: kalın levha, V kaburga, iki menteşe (üstte), tutamak, kilit
        plate(g, rrect(0.20, 0.36, 0.92, 0.96, 0.06, 3), [], 0.0, 0.024, 'xy', bev=0.006)
        with g.lvl(1):
            for (a, b) in (((0.27, 0.90), (0.56, 0.44)), ((0.85, 0.90), (0.56, 0.44))):
                d = Vector(b) - Vector(a)
                L = d.length
                c = (Vector(a) + Vector(b)) / 2
                box(g, (c.x, c.y, 0.032), (0.03, L, 0.016), M=Rz(math.atan2(d.x, d.y) * -1), bev=0.004)
            for x in (0.33, 0.79):
                hinge(g, (x, 0.975, 0.02), (1, 0, 0), 0.018, 0.12, knuckles=3)
                box(g, (x, 0.93, 0.03), (0.09, 0.08, 0.012))
            tube(g, [(0.47, 0.43, 0.024), (0.48, 0.43, 0.075), (0.64, 0.43, 0.075), (0.65, 0.43, 0.024)], 0.009, HAND, PAINT, n=6)
            box(g, (0.88, 0.48, 0.034), (0.05, 0.09, 0.02), D, STEEL)
        with g.lvl(2):
            for (x, y) in ((0.24, 0.40), (0.88, 0.40), (0.24, 0.92), (0.88, 0.92)):
                nut(g, (x, y, 0.024), (0, 0, 1), 0.016, lvl=2)
        # yedek baklalar (SAĞDA): beş bakla yan yana, kılavuz dişi dışta, iki lama kelepçe
        for k in range(5):
            x = -0.50 - 0.128 * k
            M = Matrix.Identity(4)
            for r_ in range(3):
                M[r_][0], M[r_][1], M[r_][2] = (0, 1, 0)[r_], (1, 0, 0)[r_], (0, 0, -1)[r_]
            spare_link(g, Tr(x, 0.40, 0.0125 + SPEC.grouser) @ M, SPEC, lvl=0)
        with g.lvl(1):
            for v in (0.27, 0.53):
                box(g, (-0.756, v, 0.051), (0.72, 0.035, 0.012), D, STEEL)
                for x in (-0.40, -1.11):
                    box(g, (x, v, 0.028), (0.03, 0.035, 0.046), D, STEEL)
            for v in (0.27, 0.53):
                for x in (-0.40, -1.11):
                    nut(g, (x, v, 0.057), (0, 0, 1), 0.016, lvl=2)
        # kürek (yedek baklaların üstünde, ağzı sağa ve aşağı) ve iki kelepçesi
        shovel(g, (-0.12, 1.02, 0.022), (-0.86, -0.36, 0.0), (0, 0, 1), L=1.02)
        with g.lvl(1):
            for (x, y) in ((-0.30, 0.94), (-0.62, 0.79)):
                box(g, (x, y, 0.025), (0.05, 0.06, 0.05), D, STEEL)
        # korna (ortada) ve siperi
        with g.lvl(1):
            box(g, (0.02, 0.68, 0.02), (0.10, 0.06, 0.04), D, STEEL)
            cylp(g, (0.02, 0.70, 0.04), (0.02, 0.76, 0.10), 0.045, D, STEEL, n=12, r2=0.055)
            box(g, (0.02, 0.80, 0.09), (0.16, 0.012, 0.12), bev=0.003)
        # çeki halatı kangalı (glasinin ortasında, burundan yukarı uzun ilmik)
        tow_cable(g, [(-0.10, 0.06, 0.03), (-0.12, 0.40, 0.03), (-0.16, 0.74, 0.03), (-0.24, 0.80, 0.03), (-0.31, 0.72, 0.03),
                      (-0.34, 0.40, 0.03), (-0.30, 0.10, 0.03), (-0.20, -0.04, 0.06)], eyes=True)
    # gözetleme blokları (sürücünün önünde, glasinin üst kenarında, öne taşan kutu) ve siperi
    boxr(g, 0.32, 0.68, 1.62, 1.72, 2.12, 2.30, bev=0.008)
    with g.lvl(1):
        for x in (0.40, 0.50, 0.60):
            boxr(g, x - 0.04, x + 0.04, 1.655, 1.69, 2.30, 2.303, GLASS_C, GLASS)
        boxr(g, 0.30, 0.70, 1.72, 1.728, 2.16, 2.34, bev=0.002)
    # köşeler: üst siper (güvertede, önünde ve yanlarında dudak); sağda far kutusunun iç duvarı ve farlar önde, solda geride
    for s in (-1, 1):
        zf = 2.975 if s < 0 else 2.775
        xa, xb = X(s, 0.84, HXS + 0.012)
        boxr(g, xa, xb, YD, YD + 0.022, ZGT, zf, bev=0.002)     # 22 mm: ince levha orta görünüşte delikleniyordu
        boxr(g, xa, xb, YD - 0.09, YD, zf - 0.012, zf, bev=0.003)
        boxr(g, *X(s, HXS, HXS + 0.012), YD - 0.09, YD, ZC, zf - 0.012)
        boxr(g, *X(s, 0.84, 0.852), YD - 0.09, YD, 2.33, zf - 0.012)
        with g.lvl(2):
            for z in (2.50, 2.66, 2.82) if s < 0 else (2.50, 2.66):
                for xx in (0.90, 1.44):
                    nut(g, (s * xx, YD + 0.022, z), (0, 1, 0), 0.013, lvl=2)
        if s < 0:
            # far kutusunun iç duvarı (glasiye kaynaklı) ve far rafı, rafın altında dikme
            prism(g, [(ZGT, YD), (2.715, YD), (2.618, 1.36)], -0.872, -0.86, 'zy')
            boxr(g, -1.46, -0.95, 1.36, 1.375, 2.62, 2.76, bev=0.003)
            boxr(g, -1.21, -1.19, YFB, 1.36, 2.64, 2.74)
            for xl in (1.32, 1.10):
                headlamp(g, (-xl, 1.46, 2.79), (0, 0, 1), r=0.068, L=0.10, stalk=0.017)
            marker(g, (-1.43, 1.28, 2.72), stalk=0.025)
            with g.lvl(1):
                cable(g, (-1.32, 1.40, 2.70), (-1.45, 1.37, ZC + 0.002), 0.02, 0.006)
                cable(g, (-1.10, 1.40, 2.70), (-1.20, 1.37, ZC + 0.002), 0.02, 0.006)
        else:
            # açık yuva: far rafı arka duvardan çıkar, farlar geride
            boxr(g, 1.12, 1.48, 1.36, 1.375, ZC, 2.60, bev=0.003)
            for xl in (1.19, 1.38):
                headlamp(g, (xl, 1.46, 2.56), (0, 0, 1), r=0.068, L=0.10, stalk=0.017)
            marker(g, (1.45, 1.27, 2.52), stalk=0.02)
            with g.lvl(1):
                for xl in (1.19, 1.38):
                    cable(g, (xl, 1.40, 2.47), (xl + 0.04, 1.42, ZC + 0.002), 0.01, 0.006)
        # ön kutu: gövde ve kapak, menteşe, iki kilit, tutamak; altında lastik çamur sacı
        xa, xb = X(s, 1.08, 1.55)
        boxr(g, xa, xb, 0.985, YFB - 0.015, ZC, 3.25, bev=0.008)
        boxr(g, xa - 0.006, xb + 0.006, YFB - 0.015, YFB, 2.72, 3.255, bev=0.004)
        with g.lvl(1):
            hinge(g, ((xa + xb) / 2, YFB - 0.004, 2.71), (1, 0, 0), 0.011, 0.40, knuckles=4)
            for xl in (1.23, 1.47):
                boxr(g, *X(s, xl - 0.025, xl + 0.025), YFB - 0.06, YFB + 0.004, 3.25, 3.262, D, STEEL)
                boxr(g, *X(s, xl - 0.012, xl + 0.012), YFB - 0.085, YFB - 0.055, 3.25, 3.266, D, STEEL)
            tube(g, [(s * 1.30, YFB - 0.10, 3.25), (s * 1.30, YFB - 0.10, 3.285), (s * 1.40, YFB - 0.10, 3.285),
                     (s * 1.40, YFB - 0.10, 3.25)], 0.008, HAND, PAINT, n=6)
            boxr(g, xa + 0.02, xb - 0.02, 0.965, 0.985, 3.16, 3.22, D, STEEL)
        boxr(g, *X(s, 1.12, 1.54), 0.66, 0.975, 3.20, 3.215, RUBBER_C, RUBBER, bev=0.004)
        for xx in (1.18, 1.31, 1.44):
            nut(g, (s * xx, 0.94, 3.222), (0, 0, 1), 0.014, lvl=2)
    # burun kirişi (kutuların arasında)
    boxr(g, -1.08, 1.08, 0.94, 1.06, ZN - 0.01, ZN + 0.10, bev=0.01)
    with g.lvl(1):
        weld(g, [(-1.08, 0.94, ZN + 0.10), (1.08, 0.94, ZN + 0.10)])
    # alt ön levha: köşe kancaları, üç U göz, iki dikey diş, tapa; kancalar arasında halat
    nrm = Vector((0, -0.316, 0.949))
    pz = lambda y: ZLB + (y - YB) * (ZN - ZLB) / (YN - YB)
    for s in (-1, 1):
        tow_hook(g, (s * 0.90, 0.78, pz(0.78)), nrm)
    for x in (-0.70, 0.0, 0.72):
        shackle(g, (x, 0.56, pz(0.56)), nrm)
    for x in (-0.37, 0.37):
        prism(g, [(pz(0.46), 0.46), (pz(0.46) + 0.05, 0.46), (pz(0.86) + 0.07, 0.86), (pz(0.86), 0.86)], x - 0.025, x + 0.025, 'zy',
              bev=0.006)
    with g.lvl(1):
        cyl(g, (0.18, 0.50, pz(0.50) + 0.004), 0.05, 0.012, Vector(nrm), n=14)
        nut(g, (0.18, 0.50, pz(0.50) + 0.012), tuple(nrm), 0.03, lvl=2)
    pts = [(-0.90, 0.72, pz(0.72) + 0.10), (-0.60, 0.66, pz(0.66) + 0.07), (-0.20, 0.63, pz(0.63) + 0.06),
           (0.20, 0.63, pz(0.63) + 0.06), (0.60, 0.66, pz(0.66) + 0.07), (0.90, 0.72, pz(0.72) + 0.10)]
    tow_cable(g, pts, eyes=True)


# ================================================================ yanlar
def side_hatch(g, s, z0, z1, y0, y1, r=0.05, window=None, knob=False):
    """Gövde yan kapağı: yuvarlak köşeli kalın levha, önde iki menteşe (dikey), arkada kilit; window: üstünde çerçeveli küçük
    cıvatalı kapak (z0, z1, y0, y1)."""
    x = s * HXS
    prism(g, rrect(z0, y0, z1, y1, r, 3), *X(s, HXS, HXS + 0.016), 'zy', bev=0.005)
    with g.lvl(1):
        for y in (y0 + 0.09, y1 - 0.09):
            hinge(g, (x + s * 0.024, y, z1 + 0.018), (0, 1, 0), 0.016, 0.10, knuckles=3)
            boxr(g, *X(s, HXS, HXS + 0.02), y - 0.04, y + 0.04, z1 - 0.05, z1 + 0.01)
        ym = (y0 + y1) / 2
        if knob:
            cylp(g, (x + s * 0.016, ym, z0 + 0.06), (x + s * 0.05, ym, z0 + 0.06), 0.018, HAND, PAINT, n=10)
        else:
            boxr(g, *X(s, HXS + 0.016, HXS + 0.034), ym - 0.05, ym + 0.05, z0 + 0.03, z0 + 0.09, D, STEEL)
            cylp(g, (x + s * 0.034, ym, z0 + 0.06), (x + s * 0.05, ym, z0 + 0.06), 0.02, D, STEEL, n=10)
        if window is not None:
            wz0, wz1, wy0, wy1 = window
            prism(g, rrect(wz0, wy0, wz1, wy1, 0.015, 2), *X(s, HXS + 0.016, HXS + 0.028), 'zy', bev=0.003)
            for (zz, yy) in ((wz0 + 0.025, wy0 + 0.025), (wz1 - 0.025, wy0 + 0.025), (wz0 + 0.025, wy1 - 0.025),
                             (wz1 - 0.025, wy1 - 0.025)):
                nut(g, (x + s * 0.028, yy, zz), (s, 0, 0), 0.013, lvl=2)


def sides(g):
    """Sol yan: üç küçük kapak, uzun yatay oluk ve iki T kelepçe, iki oval kapak, kelepçeli çeki halatı. Sağ yan: pencereli
    iki büyük kapak, arkada bir kapak daha, cıvatalı yuvarlak kapak (kullanıcının yan görünüşleri)."""
    for (z0, z1) in ((1.72, 2.13), (0.79, 1.20), (-0.66, -0.23)):
        side_hatch(g, 1, z0, z1, 1.14, 1.51)
    x = HXS
    with g.lvl(1):
        boxr(g, x - 0.004, x + 0.002, 1.38, 1.47, -1.90, -0.75, WIN_C, BLACK)
        boxr(g, x, x + 0.03, 1.47, 1.485, -1.92, -0.73, bev=0.003)
        boxr(g, x, x + 0.02, 1.365, 1.38, -1.92, -0.73, bev=0.003)
        for z in (-0.86, -1.79):
            boxr(g, x, x + 0.03, 1.50, 1.58, z - 0.012, z + 0.012, D, STEEL)
            boxr(g, x, x + 0.03, 1.555, 1.58, z - 0.05, z + 0.05, D, STEEL)
        for z in (-0.82, -1.80):
            with g.at(side_frame(1, z, 1.18)):
                cyl(g, (0, 0, 0.006), 0.07, 0.012, 'z', n=16, M=Sc(1.0, 0.65, 1))
                for xx in (-0.05, 0.05):
                    nut(g, (xx, 0, 0.012), (0, 0, 1), 0.012, lvl=2)
    # sol yanda çeki halatı (önde gözü, kelepçeler, arka köşeden arka levhaya)
    xo = HXS + 0.024
    pts = [(xo, 1.14, 0.22), (xo, 1.12, -0.10), (xo, 1.13, -0.50), (xo, 1.20, -0.95), (xo, 1.30, -1.40), (xo, 1.38, -1.90),
           (xo, 1.45, -2.35), (xo, 1.53, -2.80), (xo, 1.57, -3.12), (HXS - 0.05, 1.52, ZR - 0.03), (1.30, 1.36, ZR - 0.03)]
    tow_cable(g, pts, eyes=True)
    with g.lvl(1):
        for (z, y) in ((-0.50, 1.13), (-1.90, 1.38), (-2.80, 1.53)):
            boxr(g, HXS, HXS + 0.05, y - 0.03, y + 0.03, z - 0.03, z + 0.03, D, STEEL)
    # sağ (x < 0)
    side_hatch(g, -1, 0.75, 2.07, 1.04, 1.55, r=0.06, window=(1.58, 1.86, 1.13, 1.45))
    side_hatch(g, -1, -1.74, -0.82, 1.04, 1.55, r=0.06, window=(-1.52, -1.12, 1.12, 1.45))
    side_hatch(g, -1, -2.84, -2.01, 1.09, 1.60, r=0.05, knob=True)
    with g.at(side_frame(-1, 0.62, 1.43)):
        cyl(g, (0, 0, 0.008), 0.078, 0.016, 'z', n=18)
        with g.lvl(1):
            cyl(g, (0, 0, 0.022), 0.05, 0.012, 'z', FUEL, PAINT, n=16)
        nut_ring(g, (0, 0, 0.016), (0, 0, 1), 0.064, 6, 0.012, lvl=2)
    # levye (sağ yanda, arka kapağın üstünde iki kelepçede)
    crowbar(g, (-HXS - 0.03, 1.62, -1.95), (-HXS - 0.03, 1.62, -0.95))
    with g.lvl(1):
        for z in (-1.80, -1.10):
            boxr(g, -HXS - 0.05, -HXS, 1.595, 1.645, z - 0.02, z + 0.02, D, STEEL)


# ================================================================ güverte
def deck(g):
    """Motor güvertesi: sol ortada büyük tel ızgara (cıvatalı çerçevede, altı koyu), solda uzun dar kapak, sağda havalandırma
    kubbesi ve iki kapak, yakıt dolum kapağı; önde sağda küçük hava giriş ızgarası."""
    x0, x1, z0, z1 = -0.45, 1.25, -2.62, -1.95
    W = 0.05
    # çerçeve levhası 20 mm (10 mm'lik levha orta görünüşte bir kenarda kararıyordu)
    boxr(g, x0 - 0.08, x1 + 0.08, YD, YD + 0.020, z0 - 0.08, z0, bev=0.002)
    boxr(g, x0 - 0.08, x1 + 0.08, YD, YD + 0.020, z1, z1 + 0.08, bev=0.002)
    boxr(g, x0 - 0.08, x0, YD, YD + 0.020, z0, z1, bev=0.002)
    boxr(g, x1, x1 + 0.08, YD, YD + 0.020, z0, z1, bev=0.002)
    for (xa, xb, za, zb) in ((x0, x1, z0, z0 + W), (x0, x1, z1 - W, z1), (x0, x0 + W, z0 + W, z1 - W), (x1 - W, x1, z0 + W, z1 - W)):
        boxr(g, xa, xb, YD + 0.020, YD + 0.038, za, zb, bev=0.002)
    boxr(g, x0 + W, x1 - W, YD - 0.04, YD - 0.035, z0 + W, z1 - W, WIN_C, BLACK)
    with g.lvl(1):
        n_z = 10
        for k in range(1, n_z):
            z = z0 + W + (z1 - z0 - 2 * W) * k / n_z
            boxr(g, x0 + W, x1 - W, YD + 0.012, YD + 0.026, z - 0.006, z + 0.006, GRILLE_C, PAINT)
        n_x = 27
        for k in range(1, n_x):
            x = x0 + W + (x1 - x0 - 2 * W) * k / n_x
            boxr(g, x - 0.005, x + 0.005, YD + 0.008, YD + 0.022, z0 + W, z1 - W, GRILLE_C, PAINT)
    for x in (x0 - 0.04, (x0 + x1) / 2, x1 + 0.04):
        for z in (z0 - 0.04, z1 + 0.04):
            nut(g, (x, YD + 0.020, z), (0, 1, 0), 0.016, lvl=2)
    for x in (x0 - 0.04, x1 + 0.04):
        nut(g, (x, YD + 0.020, (z0 + z1) / 2), (0, 1, 0), 0.016, lvl=2)
    # solda uzun dar kapak
    prism(g, rrect(1.30, -2.70, 1.44, -1.95, 0.06, 3), YD, YD + 0.014, 'xz', bev=0.004)
    with g.lvl(1):
        for z in (-2.10, -2.55):
            box(g, (1.37, YD + 0.018, z), (0.06, 0.008, 0.03), HAND, PAINT)
    # sağda havalandırma kubbesi, iki kapak, yakıt dolum kapağı
    lathe(g, (-1.05, YD, -2.06), 'y', [(0.17, 0.0), (0.17, 0.02), (0.15, 0.06), (0.10, 0.095), (0.0, 0.105)], n=24)
    with g.lvl(1):
        for k in range(8):
            a = 2 * math.pi * k / 8
            box(g, (-1.05 + 0.165 * math.sin(a), YD + 0.012, -2.06 + 0.165 * math.cos(a)), (0.03, 0.02, 0.03), D, STEEL)
    for (za, zb, handles) in ((-2.48, -2.24, 2), (-3.02, -2.56, 1)):
        prism(g, rrect(-1.40, za, -0.55, zb, 0.04, 2), YD, YD + 0.014, 'xz', bev=0.004)
        with g.lvl(1):
            for k in range(handles):
                xh = -0.97 + (0.24 * (k - (handles - 1) / 2) * 2 if handles > 1 else 0.0)
                tube(g, [(xh - 0.07, YD + 0.014, (za + zb) / 2), (xh - 0.06, YD + 0.05, (za + zb) / 2), (xh + 0.06, YD + 0.05, (za + zb) / 2),
                         (xh + 0.07, YD + 0.014, (za + zb) / 2)], 0.008, HAND, PAINT, n=6)
        for (xx, zz) in ((-1.36, za + 0.03), (-0.59, za + 0.03), (-1.36, zb - 0.03), (-0.59, zb - 0.03)):
            nut(g, (xx, YD + 0.014, zz), (0, 1, 0), 0.014, lvl=2)
    with g.lvl(1):
        hinge(g, (-0.97, YD + 0.016, -3.04), (1, 0, 0), 0.014, 0.50, knuckles=4)
    cyl(g, (-0.30, YD + 0.012, -2.98), 0.075, 0.024, 'y', FUEL, PAINT, n=18)
    with g.lvl(1):
        cyl(g, (-0.30, YD + 0.03, -2.98), 0.05, 0.016, 'y', FUEL, PAINT, n=16)
        box(g, (-0.30, YD + 0.042, -2.98), (0.08, 0.012, 0.016), FUEL, PAINT)
    # önde sağda hava giriş ızgarası (taretin önünde, yassı)
    boxr(g, -0.62, -0.24, YD, YD + 0.012, 1.90, 2.14, bev=0.003)
    with g.lvl(1):
        for k in range(6):
            z = 1.93 + 0.036 * k
            boxr(g, -0.59, -0.27, YD + 0.012, YD + 0.016, z, z + 0.016, WIN_C, BLACK)


# ================================================================ arka
def rear(g):
    """Arka levha: üstte köpek kemiği egzoz panosu (iki ağız, önünde iki korkuluk), altında yatay dudak, sağda gaz türbini
    jeneratörünün egzoz kapağı, solda cıvatalı kapak, köşelerde stop lambaları, altta çeki kancaları ve gözleri, alt arka
    levhada cıvatalı kapak; zincirlerle asılı kurtarma kütüğü ve tutucuları; arka lastik çamur sacları (arka görünüş)."""
    zb = ZR - 0.004
    # egzoz panosu
    boxr(g, -0.46, 0.96, YEX - 0.135, YEX + 0.135, zb - 0.018, zb, bev=0.006)
    for xc in (-0.20, 0.80):
        cyl(g, (xc, YEX, zb - 0.020), 0.12, 0.006, 'z', WIN_C, BLACK, n=24)
        torus(g, (xc, YEX, zb - 0.022), 'z', 0.12, 0.010, n=24, m=6)
    boxr(g, -0.20, 0.80, YEX - 0.055, YEX + 0.055, zb - 0.023, zb - 0.017, WIN_C, BLACK)
    with g.lvl(1):
        for y in (YEX - 0.03, YEX + 0.03):
            cylp(g, (-0.33, y, zb - 0.07), (0.93, y, zb - 0.07), 0.016, HEAT_C, STEEL, n=8)
        for x in (-0.33, 0.30, 0.93):
            boxr(g, x - 0.012, x + 0.012, YEX - 0.065, YEX + 0.065, zb - 0.08, zb - 0.018, HEAT_C, STEEL)
    for x in (-0.42, 0.0, 0.40, 0.92):
        for y in (YEX - 0.115, YEX + 0.115):
            nut(g, (x, y, zb - 0.018), (0, 0, -1), 0.014, lvl=2)
    # egzozun altında yatay dudak (yağmur siperi)
    boxr(g, -0.55, 1.02, 1.300, 1.312, zb - 0.07, zb, bev=0.002)
    # gaz türbini jeneratörünün egzozu (sağda): kısa boru ve kubbe kapak
    cyl(g, (-1.15, 1.40, zb - 0.045), 0.13, 0.09, 'z', n=24)
    lathe(g, (-1.15, 1.40, zb - 0.09), 'z', [(0.145, 0.0), (0.145, -0.012), (0.12, -0.035), (0.065, -0.05), (0.0, -0.053)], n=24)
    with g.lvl(1):
        hinge(g, (-1.15, 1.55, zb - 0.10), (1, 0, 0), 0.012, 0.12, knuckles=3)
    # solda cıvatalı kapak, iki menteşe
    prism(g, rrect(1.00, 1.30, 1.46, 1.60, 0.05, 3), zb - 0.016, zb, 'xy', bev=0.004)
    with g.lvl(1):
        for y in (1.36, 1.54):
            hinge(g, (1.47, y, zb - 0.02), (0, 1, 0), 0.014, 0.08, knuckles=3)
    for (x, y) in ((1.05, 1.34), (1.41, 1.34), (1.05, 1.56), (1.41, 1.56)):
        nut(g, (x, y, zb - 0.016), (0, 0, -1), 0.013, lvl=2)
    # stop lambaları (üst köşeler)
    for s in (-1, 1):
        taillight(g, (s * 1.40, 1.60, zb), (0, 0, -1))
    # alt arka levha: cıvatalı büyük kapak, iki U göz, köşe kancaları
    pz = lambda y: ZRB + (y - YB) * (ZR - ZRB) / (YSP - YB)
    nrm = Vector((0, -0.235, -0.972))
    for x in (-0.12, 0.12):
        shackle(g, (x, 0.62, pz(0.62) - 0.006), nrm)
    for s in (-1, 1):
        tow_hook(g, (s * 0.92, 0.76, pz(0.76) - 0.004), nrm)
    pts = [(-0.73, 0.46), (0.73, 0.46), (0.73, 0.92), (-0.73, 0.92)]
    hexa(g, [(xx, yy, pz(yy) - 0.004) for (xx, yy) in pts] + [(xx, yy, pz(yy) - 0.018) for (xx, yy) in pts], bev=0.004)
    for xx in (-0.69, -0.35, 0.0, 0.35, 0.69):
        for yy in (0.49, 0.89):
            nut(g, (xx, yy, pz(yy) - 0.018), tuple(nrm), 0.014, lvl=2)
    # kütük: kabuklu, uçları kesik; iki tutucu ve iki zincir (arka görünüşte solda köşede, sağda ortaya yakın)
    cyl(g, (0, LY, LZ), LR, 2 * LX, 'x', LOG_C, WOOD, n=18)
    with g.lvl(1):
        for (x, z, y, r) in ((-0.62, LZ + 0.02, LY + LR - 0.01, 0.03), (0.85, LZ - 0.10, LY + 0.06, 0.025),
                             (0.2, LZ - 0.11, LY - 0.07, 0.022), (-1.30, LZ + 0.06, LY - 0.09, 0.024)):
            sphere(g, (x, y, z), r, LOG_C, WOOD, n=8, m=4)
    for xc in (1.19, -0.60):
        boxr(g, xc - 0.04, xc + 0.04, LY - 0.10, LY - 0.07, LZ - 0.02, zb, D, STEEL)
        boxr(g, xc - 0.04, xc + 0.04, LY - 0.10, LY + 0.04, LZ - LR - 0.03, LZ - LR, D, STEEL)
        chain(g, [(xc, YD + 0.01, ZR + 0.06), (xc, YD - 0.04, ZR - 0.04), (xc, LY + LR + 0.01, LZ + 0.04),
                  (xc, LY + LR * 0.7, LZ - LR * 0.75), (xc, LY - 0.02, LZ - LR - 0.012),
                  (xc, LY - LR * 0.75, LZ - LR * 0.7), (xc, LY - LR - 0.012, LZ - 0.02)])
        with g.lvl(1):
            boxr(g, xc - 0.03, xc + 0.03, YD, YD + 0.03, ZR + 0.03, ZR + 0.09, D, STEEL)
    # arka lastik çamur sacları (sponsonun arka altında)
    for s in (-1, 1):
        boxr(g, *X(s, 1.16, 1.53), 0.70, YSP, ZR + 0.03, ZR + 0.045, RUBBER_C, RUBBER, bev=0.004)
        for x in (1.22, 1.35, 1.48):
            nut(g, (s * x, 0.97, ZR + 0.025), (0, 0, -1), 0.013, lvl=2)


# ================================================================ taret
TBODY = [(-1.84, 1.17, 2.10, 1.02, 2.33), (-1.81, 1.25, 2.13, 1.09, 2.40), (-1.76, 1.29, 2.16, 1.13, 2.42),
         (-1.66, 1.30, 2.17, 1.14, 2.42), (ZSTEP, 1.30, 2.17, 1.14, 2.42)]
CHEEK = [(ZSTEP, 1.745, 2.33, 1.30), (1.44, 1.745, 2.33, 1.30), (1.52, 1.745, 2.30, 1.29), (1.58, 1.76, 2.25, 1.27),
         (1.64, 1.80, 2.16, 1.24), (1.68, 1.86, 2.06, 1.20), (1.69, 1.88, 2.03, 1.19)]
HOOD = [(0.86, 0.80, 1.995, 2.285, 1.33, 0.035), (0.92, 0.76, 1.97, 2.31, 1.35, 0.045), (1.58, 0.76, 1.97, 2.31, 1.35, 0.045),
        (1.66, 0.77, 1.98, 2.28, 1.34, 0.045), (1.71, 0.79, 2.00, 2.23, 1.32, 0.04), (1.735, 0.81, 2.02, 2.18, 1.30, 0.03)]
NS = Vector((0.842, 0.539, 0.0))       # eğik omzun dış normali (sol yan; sağda x işareti döner)


def slope_x(y):
    """Taretin yan yüzünün y yüksekliğindeki |x|'i: 2,17'ye dek dik, üstünde tavanın kenarına (1,14; 2,42) eğik omuz."""
    return TXS - max(0.0, y - YCH) * 0.64


def tframe(s, y, z, slope=False):
    """Taretin yan yüzünde çerçeve: köken yüzeyde, yerel z dışa, y yüzey boyunca yukarı (yerel x araç boyunca)."""
    if not slope:
        return basis((s * TXS, y, z), (s, 0, 0), (0, 1, 0))
    return basis((s * slope_x(y), y, z), (s * NS.x, NS.y, 0), (-s * NS.y, NS.x, 0))


def tpanel(g, s, z0, z1, y0, y1, slope=False, t=0.012, xbrace=False, bolts=0.09, col=None):
    """Taret yanında cıvatalı kapak levhası (dik yüzde ya da eğik omuzda); xbrace: üstünde çapraz iki kaburga."""
    ym, zm, w = (y0 + y1) / 2, (z0 + z1) / 2, z1 - z0
    h = (y1 - y0) / (NS.x if slope else 1.0)
    with g.at(tframe(s, ym, zm, slope)):
        prism(g, rrect(-w / 2, -h / 2, w / 2, h / 2, 0.025, 2), 0.0, t, 'xy', col, bev=0.003)
        if xbrace:
            with g.lvl(1):
                a = math.atan2(h - 0.07, w - 0.07)
                L = math.hypot(w - 0.07, h - 0.07)
                for sg in (-1, 1):
                    box(g, (0, 0, t + 0.005), (L, 0.024, 0.010), col, M=Rz(sg * a), bev=0.003)
        if bolts:
            nx_, ny_ = max(2, round(w / bolts)), max(1, round(h / bolts))
            pts = []
            for k in range(nx_ + 1):
                xx = -w / 2 + 0.022 + (w - 0.044) * k / nx_
                pts += [(xx, -h / 2 + 0.022), (xx, h / 2 - 0.022)]
            for k in range(1, ny_):
                yy = -h / 2 + 0.022 + (h - 0.044) * k / ny_
                pts += [(-w / 2 + 0.022, yy), (w / 2 - 0.022, yy)]
            for (xx, yy) in pts:
                nut(g, (xx, yy, t), (0, 0, 1), 0.011, lvl=2)


def louvre(g, s, z0, z1, y, h=0.024):
    """Yatay havalandırma yarığı (dik yüzde): koyu yarık, üstünde ince siper."""
    with g.lvl(1):
        boxr(g, *X(s, TXS - 0.004, TXS + 0.002), y - h / 2, y + h / 2, z0, z1, WIN_C, BLACK)
        boxr(g, *X(s, TXS, TXS + 0.02), y + h / 2, y + h / 2 + 0.009, z0 - 0.012, z1 + 0.012, bev=0.003)
        boxr(g, *X(s, TXS, TXS + 0.008), y - h / 2 - 0.006, y - h / 2, z0 - 0.012, z1 + 0.012, bev=0.002)


def lift_eye(g, c, along=(0, 0, 1)):
    """Kaldırma gözü: kaynaklı taban ve yarım halka."""
    M = basis(c, (0, 1, 0), along)
    with g.at(M):
        box(g, (0, 0, 0.006), (0.06, 0.12, 0.012), bev=0.003)
        torus(g, (0, 0, 0.012), 'x', 0.038, 0.012, n=12, m=6, a0=0, a1=math.pi)


def turret_shell(g):
    """Kabuk: arka gövde (köşeleri yuvarlatılmış, omuzlu kesit), iki yanak kutusu (önleri yuvarlak), yanakların dış üst
    önünde başlıklar, aralarında top yuvası (arka duvar, taban, sabit üst kapak), alt etek."""
    secs = []
    for (z, xs, yc, xr, yr) in TBODY:
        secs.append([(xs, TY0, z), (xs, yc, z), (xr, yr, z), (-xr, yr, z), (-xs, yc, z), (-xs, TY0, z)])
    loft(g, secs)
    for s in (-1, 1):
        secs = []
        for (z, yb, yt, xo) in CHEEK:
            yc = min(YCH, yt - 0.01)
            xt = min(slope_x(yt), xo)
            secs.append([(s * px, py, z) for (px, py) in ((SLOT, yb), (xo, yb), (xo, yc), (xt, yt), (SLOT, yt))])
        loft(g, secs)
        secs = []
        for (z, xi, yb, yt, xo, r) in HOOD:
            secs.append([(s * px, py, z) for (px, py) in ((xi, yb), (xo - r, yb), (xo, yb + r), (xo, yt - 2 * r), (xo - 2 * r, yt),
                                                          (xi, yt))])
        loft(g, secs)
    # top yuvası: arka duvar (ortadaki blok), taban, sabit kaburgalı üst kapak
    boxr(g, -SLOT, SLOT, TY0, 2.33, ZSTEP, 0.88)
    boxr(g, -SLOT, SLOT, 1.70, 1.715, 0.88, 1.50)
    boxr(g, -0.33, 0.33, 2.33, 2.345, ZSTEP, 0.98, bev=0.003)
    with g.lvl(1):
        for k in range(6):
            z = 0.52 + 0.08 * k
            boxr(g, -0.30, 0.30, 2.345, 2.358, z - 0.01, z + 0.01, bev=0.002)
        boxr(g, -0.06, 0.06, 2.345, 2.36, 0.88, 0.95, D, STEEL)
    # etek (taretin altında koyu çerçeve, dikey kaburgalı)
    plate(g, rrect(-1.24, -1.62, 1.24, 1.52, 0.30, 4), [rrect(-1.12, -1.48, 1.12, 1.40, 0.24, 4)], 1.69, TY0, 'xz', D)
    with g.lvl(1):
        for s in (-1, 1):
            n = 30
            for k in range(n):
                z = -1.30 + 2.62 * (k + 0.5) / n
                boxr(g, *X(s, 1.24, 1.252), 1.70, 1.735, z - 0.012, z + 0.012, D, PAINT)
        for z0_ in (1.52, -1.62):
            for k in range(16):
                x = -0.90 + 1.80 * (k + 0.5) / 16
                zz = z0_ + (0.012 if z0_ > 0 else -0.012)
                boxr(g, x - 0.012, x + 0.012, 1.70, 1.735, min(z0_, zz), max(z0_, zz), D, PAINT)
    # kaynak dikişleri: omuz, tavanın kenarı, yanakların üstü ve önü
    with g.lvl(1):
        for s in (-1, 1):
            weld(g, [(s * TXS, YCH, -1.66), (s * TXS, YCH, 1.44)])
            weld(g, [(s * TXR, TYR, -1.76), (s * TXR, TYR, ZSTEP)])
            weld(g, [(s * SLOT, 2.33, ZSTEP), (s * SLOT, 2.33, 1.44)])
            weld(g, [(s * 1.198, 2.33, ZSTEP), (s * 1.198, 2.33, 1.44)])
            weld(g, [(s * TXR, TYR, ZSTEP), (-s * TXR, TYR, ZSTEP)])


def turret_front(g):
    """Yanakların önü: iç kenarda cıvata sırası, tutamaklar; üstlerinde menteşeli mermi kapakları."""
    prof = [(1.44, 2.33), (1.52, 2.30), (1.58, 2.25), (1.64, 2.16), (1.68, 2.06), (1.69, 2.03), (1.69, 1.88), (1.68, 1.86),
            (1.64, 1.80), (1.58, 1.76), (1.52, 1.745)]
    for s in (-1, 1):
        for a, b in zip(prof, prof[1:]):
            d = Vector((b[0] - a[0], b[1] - a[1]))
            L = d.length
            n_ = Vector((d.y, -d.x)).normalized()
            if n_.x < 0:
                n_ = -n_
            k = max(1, round(L / 0.07))
            for j in range(k):
                t = (j + 0.5) / k
                z, y = a[0] + d.x * t, a[1] + d.y * t
                nut(g, (s * 0.335, y, z), (0, n_.y, n_.x), 0.012, lvl=2)
        with g.lvl(1):
            tube(g, [(s * 0.63, 1.90, TZF), (s * 0.63, 1.90, TZF + 0.05), (s * 0.63, 2.02, TZF + 0.05), (s * 0.63, 2.02, TZF)],
                 0.011, HAND, PAINT, n=6)
        # mermi kapakları (yanakların üstü): pahlı ön köşe, içte iki menteşe, dışta kilit
        poly = [(0.34, 0.50), (1.10, 0.50), (1.10, 1.16), (0.90, 1.40), (0.34, 1.40)]
        plate(g, [(s * px, pz_) for (px, pz_) in poly], [], 2.33, 2.344, 'xz', bev=0.003)
        with g.lvl(1):
            for z in (0.62, 1.28):
                hinge(g, (s * 0.36, 2.352, z), (0, 0, 1), 0.011, 0.12, knuckles=3)
            boxr(g, *X(s, 1.03, 1.08), 2.344, 2.356, 0.80, 0.86, D, STEEL)
            tube(g, [(s * 0.72, 2.344, 1.33), (s * 0.72, 2.37, 1.33), (s * 0.85, 2.37, 1.27), (s * 0.85, 2.344, 1.27)], 0.008, HAND,
                 PAINT, n=6)
        for (xx, zz) in ((0.40, 0.56), (1.04, 0.56), (1.04, 1.12), (0.40, 1.34), (0.86, 1.34)):
            nut(g, (s * xx, 2.344, zz), (0, 1, 0), 0.011, lvl=2)


def turret_sides(g):
    """Yan yüzler (kullanıcının yan görünüşleri): çapraz kaburgalı kapaklar, yatay havalandırma yarıkları, tutamaklar, büyük
    bükük kapak (sağ), küçük kapaklar."""
    # sol (x > 0)
    tpanel(g, 1, 1.08, 1.41, 1.80, 1.99, xbrace=True)
    tpanel(g, 1, 0.52, 0.87, 2.18, 2.33, slope=True, xbrace=True)
    tpanel(g, 1, -0.21, 0.33, 1.80, 2.15, xbrace=True)
    for y in (2.08, 1.98, 1.88):
        louvre(g, 1, -1.31, -0.28, y)
    for y in (2.06, 1.95, 1.84):
        louvre(g, 1, 0.45, 0.95, y)
    with g.at(tframe(1, 2.27, -1.64, slope=True)):
        cyl(g, (0, 0, 0.02), 0.032, 0.04, 'z', n=14, bev=0.004)
        with g.lvl(1):
            cyl(g, (0, 0, 0.045), 0.02, 0.012, 'z', D, STEEL, n=12)
    # sağ (x < 0)
    tpanel(g, -1, 0.92, 1.26, 1.75, 1.94, xbrace=True)
    tpanel(g, -1, 0.39, 0.75, 2.18, 2.26, slope=True, xbrace=True)
    with g.lvl(1):
        for y in (2.04, 1.83):
            tube(g, [(-TXS, y, 0.17), (-TXS - 0.05, y, 0.20), (-TXS - 0.05, y, 0.78), (-TXS, y, 0.81)], 0.012, HAND, PAINT, n=6)
            boxr(g, -TXS - 0.06, -TXS, y - 0.012, y + 0.012, 0.485, 0.505, D, PAINT)
    # büyük bükük kapak (omzun üstünden aşağı)
    zb0, zb1 = -0.52, 0.03
    xin = lambda y: slope_x(y)
    sec_in = [(1.30, 1.96), (1.30, YCH), (xin(2.38), 2.38)]
    sec_out = [(1.35, 1.96), (1.35, YCH + 0.05 * (1 - NS.x) / NS.y), (xin(2.38) + 0.05 * NS.x, 2.38 + 0.05 * NS.y)]
    ring = sec_out + sec_in[::-1]
    loft(g, [[(-px, py, z) for (px, py) in ring] for z in (zb0, zb1)])
    for z in (zb0 + 0.03, (zb0 + zb1) / 2, zb1 - 0.03):
        nut(g, (-1.35, 1.99, z), (-1, 0, 0), 0.011, lvl=2)
        p = Vector((-(xin(2.35) + 0.05 * NS.x), 2.35 + 0.05 * NS.y, z))
        nut(g, tuple(p), (-NS.x, NS.y, 0), 0.011, lvl=2)
    for y in (2.06, 2.14):
        for z in (zb0 + 0.03, zb1 - 0.03):
            nut(g, (-1.35, y, z), (-1, 0, 0), 0.011, lvl=2)
    tpanel(g, -1, -0.28, 0.03, 1.77, 1.94)
    with g.lvl(1):
        boxr(g, -TXS - 0.002, -TXS + 0.004, 1.84, 1.865, -0.50, -0.36, WIN_C, BLACK)
        boxr(g, -TXS - 0.018, -TXS, 1.865, 1.874, -0.51, -0.35, bev=0.002)
    tpanel(g, -1, -1.23, -0.67, 2.18, 2.30, slope=True)
    tpanel(g, -1, -1.21, -0.67, 1.83, 2.04)


def turret_rear(g):
    """Arka duvar (kullanıcının arka görünüşü): ortada yuvarlak köşeli kapı (altta iki menteşe, ortada kabartma levha), solda
    kutu, sağda dış kenarından menteşeli kapaklı kutu, solda köşede yangın söndürücü."""
    zb = TZB
    prism(g, rrect(-0.31, 1.83, 0.31, 2.31, 0.08, 3), zb - 0.014, zb, 'xy', bev=0.004)
    prism(g, [(-0.18, 1.90), (0.18, 1.90), (0.24, 1.96), (0.24, 2.18), (0.18, 2.24), (-0.18, 2.24), (-0.24, 2.18), (-0.24, 1.96)],
          zb - 0.030, zb - 0.014, 'xy', bev=0.005)
    with g.lvl(1):
        for x in (-0.18, 0.18):
            hinge(g, (x, 1.83, zb - 0.02), (1, 0, 0), 0.014, 0.10, knuckles=3)
            boxr(g, x - 0.04, x + 0.04, 1.84, 1.90, zb - 0.026, zb - 0.014)
        tube(g, [(-0.06, 2.27, zb - 0.014), (-0.05, 2.27, zb - 0.05), (0.05, 2.27, zb - 0.05), (0.06, 2.27, zb - 0.014)], 0.009,
             HAND, PAINT, n=6)
    for (xx, yy) in ((-0.27, 1.87), (0.27, 1.87), (-0.27, 2.27), (0.27, 2.27)):
        nut(g, (xx, yy, zb - 0.014), (0, 0, -1), 0.011, lvl=2)
    # sol kutu
    boxr(g, 0.63, 1.02, 1.80, 2.30, -2.09, zb, bev=0.01)
    boxr(g, 0.625, 1.025, 2.27, 2.31, -2.095, zb - 0.02, bev=0.004)
    with g.lvl(1):
        for x in (0.70, 0.95):
            boxr(g, x - 0.02, x + 0.02, 2.17, 2.26, -2.10, -2.09, D, STEEL)
        hinge(g, (0.825, 2.312, zb - 0.03), (1, 0, 0), 0.01, 0.30, knuckles=3)
    # sağ kutu: dış kenarından menteşeli kapak
    boxr(g, -1.02, -0.43, 1.82, 2.28, -1.96, zb, bev=0.01)
    prism(g, rrect(-0.98, 1.86, -0.47, 2.24, 0.03, 2), -1.972, -1.96, 'xy', bev=0.003)
    with g.lvl(1):
        for y in (1.92, 2.20):
            hinge(g, (-1.005, y, -1.975), (0, 1, 0), 0.012, 0.08, knuckles=3)
        boxr(g, -0.52, -0.48, 2.02, 2.10, -1.985, -1.972, D, STEEL)
    # yangın söndürücü (kırmızı, siyah başlık, iki kelepçe)
    ex, ez = 1.10, zb - 0.068
    lathe(g, (ex, 1.76, ez), 'y', [(0.0, 0.0), (0.058, 0.0), (0.062, 0.01), (0.062, 0.32), (0.05, 0.355), (0.022, 0.37)], EXT_C, PAINT,
          n=18)
    with g.lvl(1):
        cyl(g, (ex, 2.15, ez), 0.022, 0.03, 'y', BLACK_C, BLACK, n=10)
        box(g, (ex, 2.175, ez - 0.03), (0.03, 0.02, 0.07), BLACK_C, BLACK)
        cable(g, (ex, 2.17, ez - 0.06), (ex + 0.05, 1.86, ez - 0.064), 0.04, 0.007)
        for y in (1.84, 2.03):
            torus(g, (ex, y, ez), 'y', 0.064, 0.006, D, STEEL, n=18, m=4)
            boxr(g, ex - 0.02, ex + 0.02, y - 0.015, y + 0.015, ez + 0.05, zb, D, STEEL)


def cupola(g):
    """Komutan kubbesi (solda): taban flanşı, gövde, yedi gözetleme bloğu, kubbeli kapak (arkadan menteşeli), üstünde ön
    tarafta projektör."""
    lathe(g, (CX, TYR, CZ), 'y', [(0.43, 0.0), (0.43, 0.022), (0.395, 0.03), (0.385, 0.04), (0.375, 0.17), (0.36, 0.18), (0.32, 0.18)],
          n=40)
    lathe(g, (CX, TYR, CZ), 'y', [(0.32, 0.18), (0.31, 0.19), (0.28, 0.225), (0.20, 0.243), (0.0, 0.25)], n=36)
    nut_ring(g, (CX, TYR + 0.022, CZ), (0, 1, 0), 0.41, 18, 0.011, lvl=2)
    for a_ in (-70, -35, 0, 35, 70, 110, 150):
        a = math.radians(a_)
        n_ = (math.sin(a), 0.0, math.cos(a))
        c = (CX + 0.37 * n_[0], TYR + 0.105, CZ + 0.37 * n_[2])
        with g.at(basis(c, n_, (0, 1, 0))):
            box(g, (0, 0, 0.02), (0.11, 0.07, 0.05), bev=0.006)
            with g.lvl(1):
                box(g, (0, -0.004, 0.0455), (0.08, 0.035, 0.002), GLASS_C, GLASS)
                box(g, (0, 0.04, 0.03), (0.12, 0.01, 0.06), bev=0.002)
    with g.lvl(1):
        hinge(g, (CX, TYR + 0.20, CZ - 0.30), (1, 0, 0), 0.016, 0.18, knuckles=3)
        tube(g, [(CX - 0.07, TYR + 0.245, CZ + 0.10), (CX - 0.06, TYR + 0.29, CZ + 0.10), (CX + 0.06, TYR + 0.29, CZ + 0.10),
                 (CX + 0.07, TYR + 0.245, CZ + 0.10)], 0.01, HAND, PAINT, n=6)
        box(g, (CX + 0.20, TYR + 0.225, CZ - 0.05), (0.06, 0.03, 0.05), D, STEEL)
    # projektör (kubbenin ön kenarında, ayaklı) ve kablosu
    box(g, (CX - 0.06, TYR + 0.19, CZ + 0.34), (0.09, 0.02, 0.10), bev=0.004)
    headlamp(g, (CX - 0.06, TYR + 0.31, CZ + 0.40), (0, 0, 1), r=0.09, L=0.14, stalk=0.03)
    with g.lvl(1):
        cable(g, (CX - 0.06, TYR + 0.27, CZ + 0.28), (CX + 0.15, TYR + 0.19, CZ + 0.22), 0.04, 0.007)


def turret_roof(g):
    """Tavan (kullanıcının tepe görünüşü): solda komutan kubbesi; önde iki nişangâh başlığı (açık kapaklı) ve iki periskop
    başı; sağda kubbeli büyük kapak; ortada dikdörtgen kapak; arkada radarın yerine cıvatalı yuvarlak kapak (M2), iki
    köşe kutusu, oval kapsül, küçük kutular; anten, kaldırma gözleri."""
    cupola(g)
    # nişangâh başlıkları: taban, öne ve yukarı bakan silindir, ağızda koyu cam, üstte açık zırh kapağı
    for x in (0.20, -0.11):
        cyl(g, (x, TYR + 0.025, 0.20), 0.085, 0.05, 'y', n=18, bev=0.006)
        cylp(g, (x, TYR + 0.08, 0.14), (x, TYR + 0.16, 0.30), 0.07, n=16)
        with g.lvl(1):
            cylp(g, (x, TYR + 0.158, 0.296), (x, TYR + 0.163, 0.306), 0.052, WIN_C, BLACK, n=14)
        hp = Vector((x, TYR + 0.16 + 0.07 * 0.894, 0.30 - 0.07 * 0.447))
        up = Vector((0, 0.94, -0.34))
        with g.at(basis(hp + up * 0.07, (0, 0.34, 0.94), up)):
            box(g, (0, 0, 0), (0.15, 0.14, 0.012), bev=0.003)
        with g.lvl(1):
            hinge(g, tuple(hp), (1, 0, 0), 0.01, 0.10, knuckles=2)
    for x in (0.46, -0.35):
        cyl(g, (x, TYR + 0.02, 0.13), 0.06, 0.04, 'y', n=16, bev=0.004)
        with g.lvl(1):
            box(g, (x, TYR + 0.055, 0.17), (0.07, 0.03, 0.02), GLASS_C, GLASS)
            box(g, (x, TYR + 0.075, 0.15), (0.09, 0.012, 0.06))
    # sağda kubbeli büyük kapak: yuvarlak köşeli taban, flanş, kubbe, tutamak
    x0, x1, z0, z1 = -1.10, -0.62, -1.10, 0.20
    secs = []
    for (dy, ins) in ((0.0, 0.0), (0.03, 0.0), (0.035, 0.012), (0.12, 0.03), (0.17, 0.075), (0.20, 0.16)):
        poly = rrect(x0 + ins, z0 + ins, x1 - ins, z1 - ins, max(0.02, 0.16 - ins * 0.6), 3)
        secs.append([(px, TYR + dy, pz_) for (px, pz_) in poly])
    loft(g, secs)
    for k in range(10):
        t = k / 10
        z = z0 + 0.06 + (z1 - z0 - 0.12) * t
        for xx in (x0 + 0.03, x1 - 0.03):
            nut(g, (xx, TYR + 0.03, z), (0, 1, 0), 0.01, lvl=2)
    with g.lvl(1):
        tube(g, [(-0.86, TYR + 0.20, z0 + 0.12), (-0.86, TYR + 0.20, z0 + 0.05), (-0.80, TYR + 0.17, z0 + 0.03)], 0.01, HAND, PAINT, n=6)
    # ortada dikdörtgen kapak, arkada iki menteşe, tutamak
    prism(g, rrect(-0.56, -0.80, 0.18, -0.08, 0.06, 3), TYR, TYR + 0.022, 'xz', bev=0.005)
    with g.lvl(1):
        for x in (-0.40, 0.02):
            hinge(g, (x, TYR + 0.03, -0.80), (1, 0, 0), 0.013, 0.12, knuckles=3)
        tube(g, [(-0.25, TYR + 0.022, -0.16), (-0.24, TYR + 0.06, -0.16), (-0.12, TYR + 0.06, -0.16), (-0.11, TYR + 0.022, -0.16)], 0.009,
             HAND, PAINT, n=6)
    for (xx, zz) in ((-0.52, -0.12), (0.14, -0.12), (-0.52, -0.76), (0.14, -0.76)):
        nut(g, (xx, TYR + 0.022, zz), (0, 1, 0), 0.011, lvl=2)
    # küçük kutular, oval kapsül
    boxr(g, -0.51, -0.33, TYR, TYR + 0.14, 0.24, 0.42, bev=0.012)
    boxr(g, -0.53, -0.31, TYR, TYR + 0.12, -1.15, -0.85, bev=0.03)
    with g.at(Tr(0.58, TYR + 0.065, -1.40)):
        sphere(g, (0, 0, 0), 0.07, n=16, m=8, M=Sc(1.0, 0.9, 2.4))
    # radarın yerine cıvatalı yuvarlak kapak (M2)
    cyl(g, (0.05, TYR + 0.009, -1.30), 0.27, 0.018, 'y', n=40, bev=0.004)
    with g.lvl(1):
        cyl(g, (0.05, TYR + 0.022, -1.30), 0.19, 0.01, 'y', n=32, bev=0.003)
    nut_ring(g, (0.05, TYR + 0.018, -1.30), (0, 1, 0), 0.245, 16, 0.012, lvl=2)
    # arka köşe kutuları: kaburgalı kapak, kilitler
    for (xa, xb, za, zb_, yt) in ((0.68, 1.12, -1.72, -1.28, 2.61), (-1.12, -0.48, -1.70, -1.26, 2.60)):
        boxr(g, xa, xb, TYR, yt - 0.02, za, zb_, bev=0.01)
        boxr(g, xa - 0.006, xb + 0.006, yt - 0.025, yt, za - 0.006, zb_ + 0.006, bev=0.004)
        with g.lvl(1):
            for k in range(3):
                z = za + (zb_ - za) * (k + 1) / 4
                boxr(g, xa + 0.04, xb - 0.04, yt, yt + 0.008, z - 0.008, z + 0.008, bev=0.002)
            for xx in (xa + 0.08, xb - 0.08):
                boxr(g, xx - 0.02, xx + 0.02, yt - 0.09, yt - 0.01, zb_ + 0.006, zb_ + 0.016, D, STEEL)
    # anten (sol arkada): taban ve kamçı
    cyl(g, (0.66, TYR + 0.03, -1.00), 0.04, 0.06, 'y', D, PAINT, n=12)
    with g.lvl(1):
        cyl(g, (0.66, TYR + 0.075, -1.00), 0.022, 0.03, 'y', BLACK_C, BLACK, n=10)
        cylp(g, (0.66, TYR + 0.09, -1.00), (0.66, TYR + 1.43, -1.00), 0.006, BLACK_C, BLACK, n=6, r2=0.003)
    # kaldırma gözleri
    for s in (-1, 1):
        lift_eye(g, (s * 1.02, TYR, 0.38))
        lift_eye(g, (s * 0.38, TYR, -1.62), (1, 0, 0))


def turret(g):
    turret_shell(g)
    turret_front(g)
    turret_sides(g)
    turret_rear(g)
    turret_roof(g)


# ================================================================ toplar (beşik muylu ekseninde, namlular PITCH'e göre)
GUNS = [(GXL, -GDY, TIPS[0][2], 0.99), (-GXL, -GDY, TIPS[1][2], 0.99), (GXU, GDY, TIPS[2][2], 0.72), (-GXU, GDY, TIPS[3][2], 0.72)]


def gun_pitch(g):
    """Dört toplu blok (AZP-23): beşik kutusu, ön levha, dört namlu kökü (flanşlı, kulaklı), orta dikme, alt bağ, üst
    köprü, soğutma boruları, üst kapak levhası (yuvanın tavanı), aşağı bakan dört boş kovan oluğu."""
    boxr(g, -0.285, 0.285, -0.20, 0.24, -0.28, 0.32, bev=0.012)
    boxr(g, -0.27, 0.27, -0.19, 0.23, 0.32, 0.34, D, STEEL, bev=0.004)
    for (gx, gy, _, _) in GUNS:
        cyl(g, (gx, gy, 0.37), 0.058, 0.06, 'z', D, STEEL, n=16)
        cyl(g, (gx, gy, 0.345), 0.075, 0.012, 'z', D, STEEL, n=18, bev=0.002)
        with g.lvl(1):
            for k in range(3):
                a = 2 * math.pi * k / 3 + 0.5
                box(g, (gx + 0.07 * math.cos(a), gy + 0.07 * math.sin(a), 0.36), (0.026, 0.026, 0.03), D, STEEL)
    boxr(g, -0.03, 0.03, -0.20, 0.20, 0.32, 0.37, D, STEEL)
    boxr(g, -0.27, 0.27, -0.19, -0.13, 0.32, 0.36, D, STEEL)
    boxr(g, -0.19, 0.19, 0.12, 0.18, 0.32, 0.355, D, STEEL)
    with g.lvl(1):
        for s in (-1, 1):
            tube(g, [(s * 0.27, 0.08, 0.20), (s * 0.30, 0.06, 0.28), (s * 0.29, -0.02, 0.35), (s * 0.25, -0.08, 0.385)], 0.016, D, STEEL,
                 n=8)
            tube(g, [(s * 0.27, -0.02, 0.10), (s * 0.30, -0.10, 0.20), (s * 0.27, -0.17, 0.30)], 0.014, D, STEEL, n=8)
    # üst kapak levhası (yuvanın tavanı olur), ön dudağı, iki koyu delik
    # (35 mm: 17 mm'lik levhada orta görünüşün seyreltmesi üst yüzü alt yüzün üstüne katlıyor, levha kararıyordu)
    boxr(g, -0.292, 0.292, 0.245, 0.28, -0.24, 0.44, bev=0.002)
    boxr(g, -0.292, 0.292, 0.215, 0.28, 0.425, 0.44, bev=0.002)
    with g.lvl(1):
        for x in (-0.12, 0.12):
            cyl(g, (x, 0.281, 0.05), 0.035, 0.003, 'y', WIN_C, BLACK, n=14)
    for z in (-0.20, 0.0, 0.20, 0.40):
        for x in (-0.27, 0.27):
            nut(g, (x, 0.28, z), (0, 1, 0), 0.011, lvl=2)
    # boş kovan olukları (ön altta, aşağı ve öne)
    for x in (-0.24, -0.08, 0.08, 0.24):
        tube(g, [(x, -0.19, 0.18), (x, -0.25, 0.25), (x, -0.29, 0.34)], 0.028, D, STEEL, n=10)


def gun_recoil(g):
    """Dört 2A7 namlusu: kökte sıvı soğutma gömleği, ucunda kelepçe; ince namlu ve konik alev gizleyici; gömleğin üstünde
    örgülü soğutma hortumu; iki yanda üst ve alt namluları bağlayan delikli levha, üst namluların arasında köprü ve orta
    çubuk."""
    for (gx, gy, zt, zj) in GUNS:
        barrel_23(g, (gx, gy, Z0B), (0, 0, 1), (0, 1, 0), zt - Z0B, r0=0.031, r1=0.028, fh=(0.30, 0.034, 0.052),
                  jacket=(zj - Z0B, 0.046))
        lathe(g, (gx, gy, zj - 0.03), 'z', [(0.047, 0.0), (0.054, 0.006), (0.054, 0.030), (0.047, 0.036)], D, STEEL, n=16)
        with g.lvl(1):
            tube(g, [(gx, gy + 0.050, Z0B + 0.03), (gx, gy + 0.060, Z0B + 0.10), (gx, gy + 0.060, zj - 0.10), (gx, gy + 0.056, zj - 0.04)],
                 0.011, HOSE_C, STEEL, n=8, pat=P_THREAD)
    for s in (-1, 1):
        p0 = Vector((s * 0.1725, GDY, 0.72))
        p1 = Vector((s * 0.1725, -GDY, 0.99))
        d = p1 - p0
        up = d.normalized()
        with g.at(basis((p0 + p1) / 2, (s, 0, 0), up)):
            plate(g, rrect(-0.04, -d.length / 2 - 0.03, 0.04, d.length / 2 + 0.03, 0.03, 3),
                  [circle(0.0, -d.length / 4, 0.022, 12), circle(0.0, d.length / 4, 0.022, 12)], -0.006, 0.006, 'xy', bev=0.002)
    cylp(g, (-GXU + 0.05, GDY, 0.72), (GXU - 0.05, GDY, 0.72), 0.014, D, STEEL, n=8)
    cylp(g, (0, GDY, 0.345), (0, GDY, 0.72), 0.012, D, STEEL, n=8)


def guns(g):
    with g.part('pitch'):
        gun_pitch(g)
    with g.part('recoil'):
        gun_recoil(g)


def build(g):
    TRACK_LINKS.clear()
    with g.part('base'):
        hull(g)
        npins, pitch = running_gear(g)
        front(g)
        sides(g)
        deck(g)
        rear(g)
    with g.part('yaw'):
        turret(g)
    guns(g)
    print('PALET bakla', npins, 'adim', round(pitch, 4))
    print('GIZLI YUZ', cull_hidden(g))


def paint(P):
    """Aracın kendi lekeleri (koşucunun eskitmesinden önce): palet (bölge bölge pas, parlama, çamur), yürüyüş takımında ve
    gövdenin altında çamur, lastik bandajlar, lös tozu eğimi, egzoz ve jeneratör isi, öbür üç namlunun isi, yakıt lekeleri,
    elle aşınan tutamaklar, ızgara çubukları, kütüğün kabuğu ve kesik uçları, söndürücü, seyrek yağmur akıntıları."""
    import numpy as np
    x, y, z = P.x, P.y, P.z
    cov = P.cover
    C = P.C
    C0 = P.C.copy()
    near = lambda h: np.all(np.abs(C0 - P.lin_hex(h)) < 0.0004, axis=-1)
    base = P.pid == P.PID['base']
    yaw = P.pid == P.PID['yaw']
    # palet
    trk = cov & near(TRACK_C)
    C = track_paint(P, C, near, mud=MUD, dried=0x585045, dust=0x7A7262, rust=0x4E3222)   # koyu çelik, koyu kahve pas (ilk
    # pişirmede palet turuncu-bej, tahta gibi duruyordu)
    # yürüyüş takımı
    wheels = []
    for s in (-1, 1):
        wheels += [(s * TXC, zw, YW, RW, 'w') for zw in ZW] + [(s * TXC, ZI, YI, RI + 0.01, 'i'), (s * TXC, ZS, YS, 0.30, 's')]
    # tekerler kendi boyasıyla (EARTH): koşucunun yere yakın tozu kaburgalı diskleri baştan sona bej yapıyordu
    C = wheel_paint(P, C, wheels, dust=DUST, mud=MUD, dried=0x6E6352, kd=1.0, km=1.0)
    C = tyre_paint(P, C, near, [w[:4] for w in wheels if abs(w[3] - RW) < 1e-6], dust=DUST, mud=MUD, kd=0.35)
    # lös tozu eğimi (gövde ve taretin boyalı yüzleri; aşağı doğru artar, 1,9 m'den başlar)
    gearz = base & (np.abs(np.abs(x) - TXC) < 0.24) & (y < 0.98)     # yürüyüş takımı: tozunu koşucu ve gear_mud verir
    pb = cov & (base | yaw) & ~trk & ~gearz & (P.cls == PAINT)
    dg = np.clip((1.9 - y) / 1.6, 0, 1) ** 1.3 * (0.55 + 0.45 * P.fbm(x * 2.1 + 5.5, y * 2.1, z * 2.1 + 1.2, 3))
    C = np.where(pb[..., None], P.mix(C, P.lin_hex(DUST) * (0.9 + 0.2 * P.n2)[..., None], 0.34 * dg), C)
    # üst yüzlerde ince toz tabakası (taretin tavanı, güverte): kuytularda kalın
    up_ = pb & (P.ny > 0.75)
    cav = np.clip((0.92 - P.AO) / 0.35, 0, 1)
    dt = (0.10 + 0.22 * cav) * (0.6 + 0.4 * P.fbm(x * 3.3 + 2.0, y * 3.3, z * 3.3 + 7.0, 3))
    C = np.where(up_[..., None], P.mix(C, P.lin_hex(DUST) * (0.92 + 0.16 * P.n2)[..., None], dt), C)
    # gövdenin alt yanları, sponson altı, burun, arka, çamur sacları
    low = cov & base & ~trk
    sidep = low & (np.abs(x) > HXS - 0.03) & (np.abs(x) < HXS + 0.07) & (np.abs(P.nx) > 0.6) & (y < 1.32)
    C = mud_band(P, C, sidep, YSP - 0.02, 1.30, k=0.85, mud=MUD)
    lowside = low & (np.abs(np.abs(x) - HXL) < 0.03) & (y < YSP + 0.01)
    C = mud_band(P, C, lowside, YB, YSP, k=0.9, mud=MUD)
    under = low & (P.ny < -0.5) & (np.abs(x) > HXL - 0.02) & (y > YSP - 0.06) & (y < YSP + 0.02)
    C = mud_band(P, C, under, 0.0, 3.0, k=0.8, mud=MUD)
    nose = low & (z > 2.85) & (y < 1.07) & (np.abs(x) < HXL + 0.02)
    C = mud_band(P, C, nose, YB, 1.07, k=0.6, mud=MUD)
    boxes = low & (z > ZC - 0.01) & (np.abs(x) > 1.07) & (y < YFB + 0.02) & (y > 0.97)
    C = mud_band(P, C, boxes, 0.97, YFB, k=0.55, mud=MUD)
    tail = low & (z < -3.05) & (y < 1.05) & (np.abs(x) < HXL + 0.02)
    C = mud_band(P, C, tail, YB, 1.05, k=0.7, mud=MUD)
    flap = low & near(RUBBER_C) & ((z > 3.1) | (z < -3.1))
    C = mud_band(P, C, flap, 0.62, 1.0, k=0.9, mud=MUD)
    # egzoz isi: iki ağızdan arka levhaya yayılan (sıcak gaz yukarı ve yanlara), kütüğün üstü ve güvertenin arka kenarı
    soot_c = P.lin_hex(0x16130F)
    for (ex, ey, ez, sc, k_) in ((-0.20, YEX, ZR - 0.02, 0.40, 1.0), (0.80, YEX, ZR - 0.02, 0.40, 1.0),
                                 (-1.15, 1.40, ZR - 0.13, 0.22, 0.8)):
        dx_, dy_, dz_ = x - ex, y - ey, z - ez
        m = base & cov & (z < ZR + 0.12) & (z > LZ - LR - 0.05) & (dy_ > -0.55)
        r_ = np.sqrt(dx_ ** 2 + (np.minimum(dy_, 0) * 1.6 + np.maximum(dy_, 0) * 0.7) ** 2)
        st = np.exp(-(r_ / sc) ** 2) * (0.65 + 0.35 * P.fbm(x * 7, y * 7, z * 7, 3)) * k_
        C = np.where(m[..., None], P.mix(C, soot_c, np.clip(st * 1.6, 0, 0.92)), C)
    # öbür üç namlunun ağız isi (koşucu yalnız TIP'i isler)
    gun = cov & ((P.pid == P.PID['pitch']) | (P.pid == P.PID['recoil']))
    for tp in TIPS[1:]:
        tw = np.array(PITCH) + np.array(tp)
        d2 = np.sqrt((x - tw[0]) ** 2 + (y - tw[1]) ** 2 + (z - tw[2]) ** 2)
        s2 = np.clip(1 - d2 / SOOT, 0, 1) ** 1.5 * gun
        C = P.mix(C, P.lin_hex(0x17150F), (0.85 * s2)[..., None] * np.ones((1, 1, 3), np.float32))
    # yakıt ve yağ lekeleri: dolum kapaklarının çevresinde koyu, parlak, aşağı süzülen
    for (fx, fy, fz, side_) in ((-0.30, YD, -2.98, False), (-HXS, 1.43, 0.62, True)):
        if side_:
            dd = np.sqrt((y - fy) ** 2 + (z - fz) ** 2)
            m = base & cov & (np.abs(x - fx) < 0.05)
            drip = np.clip((fy + 0.05 - y) / 0.4, 0, 1) * np.clip(1 - np.abs(z - fz) / 0.08, 0, 1)
            amt = np.clip(1 - dd / 0.16, 0, 1) + 0.6 * drip * (P.fbm(x * 3, y * 0.8, z * 40, 2) > 0.5)
        else:
            dd = np.sqrt((x - fx) ** 2 + (z - fz) ** 2)
            m = base & cov & (np.abs(y - fy) < 0.06)
            amt = np.clip(1 - dd / 0.30, 0, 1) ** 0.8 * (P.fbm(x * 9, y * 9, z * 9, 3) > 0.42)
        amt = np.clip(amt, 0, 1) * m
        C = C * (1 - 0.35 * amt)[..., None]
        P.GL = (P.GL + 0.18 * amt).astype(np.float32)
    # ızgara çubukları: koyu, tozlu
    gr = cov & near(GRILLE_C)
    if gr.any():
        C = np.where(gr[..., None], P.mix(C * 0.62, P.lin_hex(DUST) * 0.8, 0.25 * P.fbm(x * 20, y * 20, z * 20, 2)[..., None]), C)
    # kütük: kabuk çatlakları, kesik uçlarda açık ağaç ve halkalar
    lg = cov & near(LOG_C)
    if lg.any():
        rr = np.sqrt((y - LY) ** 2 + (z - LZ) ** 2)
        endf = lg & (np.abs(P.nx) > 0.9)
        crack = np.clip((P.fbm(x * 2.0, y * 22, z * 22, 3) - 0.55) / 0.1, 0, 1)
        bark = P.lin_hex(LOG_C) * (0.75 + 0.5 * P.fbm(x * 5, y * 30, z * 30, 3))[..., None]
        bark = P.mix(bark, P.lin_hex(0x2A2018), (0.7 * crack)[..., None] * np.ones((1, 1, 3), np.float32))
        ring = 0.5 + 0.5 * np.sin(2 * math.pi * rr / 0.011 + 3 * P.fbm(x * 9, y * 9, z * 9, 2))
        wood = P.mix(P.lin_hex(0xB49A72), P.lin_hex(0x8A6E4C), (0.55 * ring)[..., None] * np.ones((1, 1, 3), np.float32))
        wood = P.mix(wood, P.lin_hex(0x5A4630), np.clip((rr - LR + 0.018) / 0.018, 0, 1)[..., None] * np.ones((1, 1, 3), np.float32))
        C = np.where(lg[..., None], np.where(endf[..., None], wood, bark), C)
        P.GL = np.where(lg, 0.05, P.GL).astype(np.float32)
    # söndürücü: kırmızı boya, tozlu ve yer yer çizik
    exm = cov & near(EXT_C)
    if exm.any():
        sc_ = np.clip((P.fbm(x * 40, y * 40, z * 40, 2) - 0.6) / 0.15, 0, 1)
        C = np.where(exm[..., None], P.mix(C, P.lin_hex(0x5A1A12), 0.3 * sc_[..., None]), C)
    # elle aşınan tutamaklar
    hand = cov & near(HAND)
    if hand.any():
        w = np.clip((P.fbm(x * 30, y * 30, z * 30, 2) - 0.45) / 0.2, 0, 1)
        C = np.where(hand[..., None], P.mix(C * 1.12, P.lin_hex(0x7E8084) * (0.8 + 0.4 * P.hi)[..., None], 0.55 * w), C)
        P.GL = P.GL + 0.25 * hand * w
    # yağmur izi
    flat = cov & (base | yaw) & ~gr
    C = soften_streaks(P, C, WEAR, keep=0.3, mask=flat)
    C = rain_streaks(P, C, flat & (P.cls == PAINT), k=0.16, wash=0.10, dust=DUST)
    P.C = C
