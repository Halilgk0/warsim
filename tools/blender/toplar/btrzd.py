# BTR-ZD "Skrejet" (БТР-ЗД «Скрежет»): BTR-D hava indirme zırhlı taşıyıcısının (BMD-1'in uzatılmış gövdesi: yanda altı yürüyüş
# tekeri, beş dönüş makarası, arkada zincir dişlisi) tavanına sabitlenmiş ZU-23-2 (iki 23 mm 2A14 topu, ZAP-23 nişangâhı).
# ZU kendi alt arabasıyla (tekerleksiz) üç krikoyla tavandaki ayaklara oturur, gergi çubuklarıyla gövdeye bağlanır.
# Ölçüler, yerleşim ve kararlar: S/arac/cikti/btrzd/plan.md, veri/btrzd.md. Ortak parçalar (palet, lambalar, aletler, 23 mm
# namlu, boya yardımcıları): _sovpalet.py.
# Eksenler: x yan (+x aracın solu), y yukarı, z ileri; y=0 paletin altı; köken ZU'nun dönüş ekseni (burnun 3,65 m gerisi).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bmesh
from mathutils import Vector, Matrix
from toplar_kit import *
from _sovpalet import *
from _sovpalet import _side_frame, _lerp_prof

BOYA = 0x5A643C        # koruyucu yeşil ("защитный", ХВ-518 ailesi): 1980'lerin Sovyet zırhlıları; ZU da araçla birlikte boyalı
                       # (gerçek BTR-ZD fotoğrafları); sayısal renk ölçünü bulunamadı (veri/btrzd.md)
PRIMER = 0x6A3B2B      # kırmızı-kahve astar
DUST = 0x8E846C        # kuru toprak tozu
MUD = 0x4E4234         # çamur (kuruyunca açılır)
RUST = 0x6B3A1E
WEAR = 1.1
SOOT = 0.5
LOD_TRIS = (28000, 4500)

GX, GDY = 0.11, 0.08                   # namluların yanal yeri ve muylunun üstündeki yüksekliği (ZU-23-2 çizimleri, pvo.guns.ru)
PITCH = (0.0, 2.35, 0.12)              # muylu: dönüş ekseninin 0,12 m önünde
TIPS = [(GX, GDY, 2.12), (-GX, GDY, 2.12)]
TIP = TIPS[0]
ELEV = (-10.0, 90.0)                   # ZU-23-2: -10° … +90° (ru.wiki, pvo.guns.ru)
RECOIL = (0.03, 0.03)                  # gaz işlemeli 2A14: kısa namlu geri tepmesi (değer bulunamadı, tahmin)
ZB0 = 0.42                             # namlu kökü (kama kutusunun önü), yerel z

# ---------------------------------------------------------------- gövde ölçüleri (plan.md)
HX, HXL = 1.315, 1.04                  # üst gövde (sponson) yanı, alt gövde yanı
YB, YSP, YR, YV = 0.36, 1.06, 1.68, 1.58   # gövde altı, sponson altı, tavan, yan levhanın üst kenarı (tavan pahı)
XR = 1.215                             # tavanın düz kısmı
YFD, YFV, XG = 1.47, 1.37, 1.175       # ön güverte (sürücü bölmesi), ön yan levhaların üstü, güvertenin düz kısmı
ZN, YN, XN = 3.65, 1.18, 1.085         # burun sırtı
ZLB, YLB, ZBB = 3.03, 0.62, 2.33       # alt ön levhanın altı, karın ön levhasının arkası
ZS1, XS1 = 3.517, 1.146                # sponson altının ön köşesi
ZCH, YCH = 3.15, 1.30                  # yan levhanın önü (burun yanağının arkası)
ZGT, ZSF, ZST = 2.90, 2.15, 2.07       # glasinin üstü, basamağın altı ve üstü
ZSTX, ZSTR = 2.188, 2.108              # basamağın yan levhadaki altı ve üstü
ZR, YRB, ZRT, ZRV, ZRB = -2.233, 1.14, -1.81, -1.888, -2.11
ZRS = ZRB + (ZR - ZRB) * (YSP - YB) / (YRB - YB)   # alt arka levhanın sponson altı yüksekliğindeki z'si (-2,220)

# ---------------------------------------------------------------- yürüyüş takımı
TXC = 1.19             # palet ortası
SPEC = TrackSpec(pitch=0.12, width=0.25, ein=0.010, eout=0.011, grouser=0.016, horn=(0.058, 0.036, 0.066), knuckle=0.015,
                 window=True, gw=0.022, paths=(0.025, 0.105))
RW = 0.27
YW = SPEC.grouser + SPEC.eout + SPEC.ein + RW        # 0,307
ZW = (2.32, 1.63, 0.94, 0.24, -0.45, -1.14)
TW0, TW1 = 0.022, 0.105                              # tekerin yarı aralığı ve dış yüzü (palet ortasından)
ZI, YI, RI = 2.98, 0.60, 0.215
ZS, YS = -1.85, 0.69
TEETH = 12
ZRR = (1.97, 1.27, 0.59, -0.13, -0.85)
YRR, RRR = 0.775, 0.085

# ---------------------------------------------------------------- ZU-23-2
YPF = 1.95             # alt araba çerçevesinin üstü
YTT = 2.04             # döner tablanın üstü
JS = (0.755, -0.91)    # yan krikolar (|x|, z)
JF = 0.81              # ön kriko (z)
ZAX = -0.19            # teker aksı (tekerler sökülü)

D = 0x2E3133           # koyu çelik (mekanizma)
HAND = 0x5A643D        # BOYA'nın eşi: elle aşınan tutamaklar, kapak kenarları
FUEL = 0x5A653C        # BOYA'nın eşi: yakıt dolum kapağı
GRILLE_C = 0x5B643C    # BOYA'nın eşi: ızgara çubukları
PERF_C = 0x5A633C      # BOYA'nın eşi: arka eğik levhadaki delikli egzoz levhaları
SEAT_C = 0x5A653D      # BOYA'nın eşi: oturaklar (aşınır)


def X(s, a, b):
    """s yanında |x| a..b aralığı (küçükten büyüğe)."""
    return (a, b) if s > 0 else (-b, -a)


def plane_frame(A, B, flip=False):
    """(z, y) kesitinde A→B eğik levhanın çerçevesi: köken A'da (x=0), yerel x yan (flip: -x), y levha boyunca A'dan B'ye, z dış
    normal."""
    A, B = Vector(A), Vector(B)
    d = (B - A).normalized()
    v = Vector((0, d.y, d.x))
    xa = Vector((-1, 0, 0)) if flip else Vector((1, 0, 0))
    w = xa.cross(v)
    M = Matrix.Identity(4)
    for r_ in range(3):
        M[r_][0], M[r_][1], M[r_][2] = xa[r_], v[r_], w[r_]
    return Tr(0, A.y, A.x) @ M, (B - A).length


def beam(g, p0, p1, w0, w1, h0, h1, col=None, cls=PAINT, lvl=None, up=(0, 1, 0)):
    """p0'dan p1'e daralan kutu kiriş (kesit: yatayda w, dikeyde h)."""
    a, b = Vector(p0), Vector(p1)
    d = (b - a).normalized()
    side = d.cross(Vector(up))
    if side.length < 1e-6:
        side = d.cross(Vector((1, 0, 0)))
    side.normalize()
    upv = side.cross(d).normalized()
    P = []
    for (c, w, h) in ((a, w0, h0), (b, w1, h1)):
        for (sx, sy) in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            P.append(tuple(c + side * (sx * w / 2) + upv * (sy * h / 2)))
    hexa(g, P, col, cls, lvl=lvl)


def shackle(g, c, normal, up=(0, 1, 0), R=0.040, r=0.012):
    """U çeki gözü: levhaya kaynaklı iki kulak arasında pimli U demir."""
    M = basis(c, normal, up)
    with g.at(M):
        for sx in (-1, 1):
            box(g, (sx * R, 0.02, 0.022), (0.022, 0.06, 0.044), bev=0.005)
        cyl(g, (0, 0.03, 0.026), 0.009, 2 * R + 0.04, 'x', STEEL_C, STEEL, n=8)
        torus(g, (0, 0.03, 0.026), 'z', R, r, STEEL_C, STEEL, n=14, m=6, a0=math.pi, a1=2 * math.pi, M=Sc(1, 1.2, 1))


def tow_hook(g, c, normal, up=(0, 1, 0)):
    """Çeki kancası: kaynaklı taban, kanca ve kilit dili."""
    M = basis(c, normal, up)
    with g.at(M):
        box(g, (0, 0, 0.025), (0.11, 0.13, 0.05), bev=0.010)
        torus(g, (0, -0.01, 0.075), 'x', 0.05, 0.020, n=14, m=6, a0=-math.pi * 0.95, a1=math.pi * 0.4)
        with g.lvl(1):
            box(g, (0, 0.045, 0.085), (0.044, 0.026, 0.044), STEEL_C, STEEL, bev=0.005)
            cyl(g, (0, 0.045, 0.085), 0.010, 0.13, 'x', STEEL_C, STEEL, n=8)


def lift_eye(g, c, normal=(0, 1, 0), along=(0, 0, 1)):
    """Kaldırma gözü: kaynaklı taban ve yarım halka."""
    with g.at(basis(c, normal, along)):
        box(g, (0, 0, 0.006), (0.06, 0.12, 0.012), bev=0.003)
        torus(g, (0, 0, 0.012), 'x', 0.038, 0.012, n=12, m=6, a0=0, a1=math.pi)


def turnbuckle(g, p0, p1, r=0.010):
    """Gergi çubuğu: iki uçta çatal ve pim, ortada gerdirme somunu (gövdesi açık çerçeve)."""
    a, b = Vector(p0), Vector(p1)
    u = (b - a).normalized()
    L = (b - a).length
    m = (a + b) / 2
    cylp(g, a + u * 0.05, m - u * 0.085, r, STEEL_C, STEEL, n=8, pat=P_THREAD)
    cylp(g, m + u * 0.085, b - u * 0.05, r, STEEL_C, STEEL, n=8, pat=P_THREAD)
    side = u.cross(Vector((0, 1, 0)))
    if side.length < 0.2:
        side = u.cross(Vector((1, 0, 0)))
    side.normalize()
    with g.at(basis(m, side, u)):
        for sx in (-1, 1):
            box(g, (sx * 0.016, 0, 0), (0.008, 0.15, 0.022), bev=0.002)
        for sy in (-1, 1):
            cyl(g, (0, sy * 0.075, 0), 0.016, 0.022, 'y', n=8)
    for (e, d_) in ((a, u), (b, -u)):
        with g.at(basis(e + d_ * 0.028, side, d_)):
            for sx in (-1, 1):
                box(g, (sx * 0.012, 0, 0), (0.006, 0.05, 0.03), bev=0.002)
            cyl(g, (0, 0.02, 0), 0.012, 0.03, 'y', n=8)
        with g.lvl(2):
            cyl(g, e + d_ * 0.012, 0.006, 0.04, side, STEEL_C, STEEL, n=6)


def lug(g, c, along=(0, 0, 1), up=(0, 1, 0)):
    """Kaynaklı bağlama kulağı (tavanda): taban levhası, yukarı daralan iki yan levha ve pim."""
    M = basis(c, up, along)
    with g.at(M):
        box(g, (0, 0, 0.006), (0.08, 0.10, 0.012), bev=0.003)
        for sx in (-1, 1):
            hexa(g, [(sx * 0.018, -0.035, 0.012), (sx * 0.028, -0.035, 0.012), (sx * 0.028, 0.035, 0.012), (sx * 0.018, 0.035, 0.012),
                     (sx * 0.018, -0.018, 0.06), (sx * 0.028, -0.018, 0.06), (sx * 0.028, 0.018, 0.06), (sx * 0.018, 0.018, 0.06)])
        cyl(g, (0, 0, 0.042), 0.008, 0.07, 'x', STEEL_C, STEEL, n=8, lvl=1)


def round_hatch(g, c, r, hdir=(0, 0, -1), up=(0, 1, 0), periscope=False, lock=True):
    """Yuvarlak kapak: kaynaklı çerçeve halkası, hafif kubbeli kapak, menteşe (hdir yönünde), tutamak ve kilit."""
    M = basis(c, up, hdir)
    with g.at(M):
        lathe(g, (0, 0, 0), 'z', [(r + 0.002, 0.0), (r + 0.034, 0.0), (r + 0.034, 0.010), (r + 0.024, 0.016), (r + 0.004, 0.016)], n=28)
        lathe(g, (0, 0, 0), 'z', [(r, 0.004), (r, 0.022), (r * 0.92, 0.032), (r * 0.55, 0.040), (0.0, 0.042)], HAND, n=28)
        hinge(g, (0, r + 0.022, 0.030), 'x', 0.020, 0.20, knuckles=3, lvl=1)
        with g.lvl(1):
            box(g, (0, r - 0.03, 0.035), (0.16, 0.06, 0.012), HAND, bev=0.004)
            # tutamak (menteşenin karşısında)
            tube(g, [(-0.06, -r * 0.62, 0.038), (-0.06, -r * 0.62, 0.07), (0.06, -r * 0.62, 0.07), (0.06, -r * 0.62, 0.038)], 0.009,
                 HAND, PAINT, n=6)
            if lock:
                box(g, (0, -r + 0.02, 0.03), (0.06, 0.03, 0.016), D, STEEL, bev=0.003)
        if periscope:
            box(g, (0, 0.02, 0.07), (0.15, 0.06, 0.06), bev=0.008)
            with g.lvl(1):
                quad(g, [(-0.055, 0.051, 0.05), (0.055, 0.051, 0.05), (0.055, 0.051, 0.09), (-0.055, 0.051, 0.09)], (0, 1, 0), GLASS_C, GLASS)
        with g.lvl(2):
            nut_ring(g, (0, 0, 0.016), (0, 0, 1), r + 0.019, 10, 0.012)


# ================================================================ gövde
def hull(g):
    """Kaynaklı alüminyum zırh gövde (BTR-D: BMD-1'in uzatılmışı), tek yüzlü kapalı kabuk; levha birleşimlerinde kaynak."""
    for s in (-1, 1):
        quad(g, [(s * HXL, y, z) for (z, y) in ((ZRB, YB), (ZBB, YB), (ZLB, YLB), (ZS1, YSP), (ZRS, YSP))], (s, 0, 0))
        quad(g, [(s * HXL, YSP, ZRS), (s * HX, YSP, ZRS), (s * HX, YSP, ZCH), (s * XS1, YSP, ZS1), (s * HXL, YSP, ZS1)], (0, -1, 0))
        quad(g, [(s * HX, y, z) for (z, y) in ((ZRS, YSP), (ZSTX, YSP), (ZSTX, YFV), (ZSTR, YV), (ZRV, YV), (ZR, YRB))], (s, 0, 0))
        quad(g, [(s * HX, y, z) for (z, y) in ((ZSTX, YSP), (ZCH, YSP), (ZCH, YCH), (ZGT, YFV), (ZSTX, YFV))], (s, 0, 0))
        quad(g, [(s * HX, YSP, ZCH), (s * XS1, YSP, ZS1), (s * XN, YN, ZN), (s * HX, YCH, ZCH)], (s * 0.908, 0, 0.418))
        S0, S1, S2, G0 = (s * HX, YFV, ZGT), (s * HX, YCH, ZCH), (s * XN, YN, ZN), (s * XG, YFD, ZGT)
        quad(g, [S0, S1, G0], (s * 0.5, 1, 0.2))
        quad(g, [S1, S2, G0], (s * 0.5, 1, 0.3))
        quad(g, [(s * HX, YFV, ZSTX), (s * HX, YFV, ZGT), (s * XG, YFD, ZGT), (s * XG, YFD, ZSF)], (s * 0.58, 0.81, 0))
        quad(g, [(s * XR, YR, ZST), (s * HX, YV, ZSTR), (s * HX, YFV, ZSTX), (s * XG, YFD, ZSF)], (0, 0.36, 0.93))
        quad(g, [(s * HX, YV, ZRV), (s * HX, YV, ZSTR), (s * XR, YR, ZST), (s * XR, YR, ZRT)], (s, 1, 0))
        quad(g, [(s * HXL, YSP, ZRS), (s * HX, YSP, ZRS), (s * HX, YRB, ZR), (s * HXL, YRB, ZR)], (0, -0.16, -0.99))
    quad(g, [(-HXL, YB, ZRB), (HXL, YB, ZRB), (HXL, YB, ZBB), (-HXL, YB, ZBB)], (0, -1, 0))
    quad(g, [(-HXL, YB, ZBB), (HXL, YB, ZBB), (HXL, YLB, ZLB), (-HXL, YLB, ZLB)], (0, -0.94, 0.34))
    quad(g, [(-HXL, YLB, ZLB), (HXL, YLB, ZLB), (HXL, YSP, ZS1), (-HXL, YSP, ZS1)], (0, -0.74, 0.67))
    quad(g, [(-XS1, YSP, ZS1), (XS1, YSP, ZS1), (XN, YN, ZN), (-XN, YN, ZN)], (0, -0.74, 0.67))
    quad(g, [(-XG, YFD, ZGT), (XG, YFD, ZGT), (XN, YN, ZN), (-XN, YN, ZN)], (0, 0.93, 0.36))
    quad(g, [(-XG, YFD, ZSF), (XG, YFD, ZSF), (XG, YFD, ZGT), (-XG, YFD, ZGT)], (0, 1, 0))
    quad(g, [(-XG, YFD, ZSF), (XG, YFD, ZSF), (XR, YR, ZST), (-XR, YR, ZST)], (0, 0.36, 0.93))
    quad(g, [(-XR, YR, ZRT), (XR, YR, ZRT), (XR, YR, ZST), (-XR, YR, ZST)], (0, 1, 0))
    quad(g, [(-HX, YRB, ZR), (HX, YRB, ZR), (HX, YV, ZRV), (XR, YR, ZRT), (-XR, YR, ZRT), (-HX, YV, ZRV)], (0, 0.62, -0.79))
    quad(g, [(-HXL, YB, ZRB), (HXL, YB, ZRB), (HXL, YRB, ZR), (-HXL, YRB, ZR)], (0, -0.16, -0.99))
    # kaynaklar
    with g.lvl(1):
        weld(g, [(-XN, YN, ZN), (XN, YN, ZN)], r=0.008)
        weld(g, [(-XG, YFD, ZGT), (XG, YFD, ZGT)])
        weld(g, [(-XR, YR, ZST), (XR, YR, ZST)])
        weld(g, [(-XG, YFD, ZSF), (XG, YFD, ZSF)])
        weld(g, [(-HX, YRB, ZR), (HX, YRB, ZR)])
        weld(g, [(-XR, YR, ZRT), (XR, YR, ZRT)])
        weld(g, [(-HXL, YLB, ZLB), (HXL, YLB, ZLB)])
        weld(g, [(-HXL, YB, ZBB), (HXL, YB, ZBB)])
        for s in (-1, 1):
            weld(g, [(s * HX, YV, ZRV), (s * HX, YV, ZSTR)])
            weld(g, [(s * XR, YR, ZRT), (s * XR, YR, ZST)])
            weld(g, [(s * HX, YSP, ZRS), (s * HX, YSP, ZCH)])
            weld(g, [(s * HX, YSP, ZRS), (s * HX, YRB, ZR)])
            weld(g, [(s * HX, YFV, ZSTX), (s * HX, YFV, ZGT), (s * HX, YCH, ZCH)])
            weld(g, [(s * XG, YFD, ZSF), (s * XG, YFD, ZGT), (s * XN, YN, ZN)])
            weld(g, [(s * HX, YSP, ZCH), (s * HX, YCH, ZCH)])
            weld(g, [(s * XS1, YSP, ZS1), (s * XN, YN, ZN)])
            weld(g, [(s * HX, YRB, ZR), (s * HX, YV, ZRV), (s * XR, YR, ZRT)])
            weld(g, [(s * HXL, YSP, ZRS), (s * HXL, YSP, ZS1)], r=0.006)
            # yan levhaların ek yerleri (kullanıcının görselleri ve fotoğraflar)
            weld(g, [(s * HX, YSP, -0.98), (s * HX, YV, -0.98)])
            weld(g, [(s * HX, YSP, ZSTX), (s * HX, YFV, ZSTX)])
            weld(g, [(s * XR, YR, -0.98), (s * HX, YV, -0.98)])


# ================================================================ yürüyüş takımı
def roadwheel_bmd(g, xc, side, c, R=RW, gap=TW0, w=TW1 - TW0, holes=10, lvl_inner=2):
    """BMD-1/BTR-D yürüyüş tekeri: çift pres çanak disk (kılavuz dişi aradan geçer), her birinde lastik bandaj; dış diskte göbeğe
    doğru içe çukurlaşan çanak, halka hâlinde on hafifletme deliği, altı kollu yıldız göbek, altı somun, kubbe kapak (fotoğraflar:
    BTR-D, Kubinka). İç disk sade (düzey 2)."""
    t0, t1 = gap, gap + w
    RT = R - 0.040
    with g.at(_side_frame(xc, side, c)):
        for sgn in (1, -1):
            a, b = sgn * t0, sgn * t1
            tyre = [(RT, a), (R - 0.012, a), (R - 0.003, a + sgn * 0.007), (R, a + sgn * 0.016), (R, b - sgn * 0.016),
                    (R - 0.003, b - sgn * 0.007), (R - 0.012, b), (RT, b)]
            lathe_s(g, (0, 0, 0), 'x', tyre, RUBBER_C, RUBBER, n=32, sectors=4, lvl=None if sgn > 0 else lvl_inner)
        D_ = [(RT - 0.020, t1 + 0.002), (0.16, t1 - 0.020), (0.10, t1 - 0.028)]
        prof = [(0.0, t0 + 0.004), (RT - 0.002, t0 + 0.004), (RT, t1 - 0.006), (RT - 0.003, t1 + 0.004)] + D_ + \
               [(0.094, t1 - 0.024), (0.062, t1 - 0.024)]
        lathe(g, (0, 0, 0), 'x', prof, n=32)
        lathe(g, (0, 0, 0), 'x', [(0.062, t1 - 0.024), (0.060, t1 + 0.002), (0.048, t1 + 0.010), (0.026, t1 + 0.015),
                                  (0.0, t1 + 0.016)], n=16)
        with g.lvl(1):
            rr = 0.172
            tt = _lerp_prof(D_, rr) + 0.0012
            for k in range(holes):
                ang = 2 * math.pi * (k + 0.5) / holes
                cyl(g, (tt, rr * math.sin(ang), rr * math.cos(ang)), 0.019, 0.003, 'x', WIN_C, BLACK, n=10,
                    M=Matrix.Rotation(0.43, 4, Vector((0, math.cos(ang), -math.sin(ang)))))
            for k in range(6):
                ang = 2 * math.pi * k / 6
                cs, sn = math.cos(ang), math.sin(ang)
                secs = []
                for (rr2, hw, hh) in ((0.064, 0.010, 0.010), (0.097, 0.008, 0.008), (0.138, 0.005, 0.004)):
                    tt2 = (t1 - 0.024 if rr2 < 0.095 else _lerp_prof(D_, rr2)) - 0.002
                    secs.append([(tt2 + ht, rr2 * sn + hx * cs, rr2 * cs - hx * sn)
                                 for (hx, ht) in ((-hw, 0.0), (hw, 0.0), (hw * 0.6, hh), (-hw * 0.6, hh))])
                loft(g, secs)
        with g.lvl(2):
            nut_ring(g, (t1 - 0.024, 0, 0), (1, 0, 0), 0.079, 6, 0.014, a0=math.pi / 6)
        lathe(g, (0, 0, 0), 'x', [(0.0, -t0 - 0.004), (RT - 0.002, -t0 - 0.004), (RT, -t1 + 0.006), (RT - 0.003, -t1 - 0.004),
                                  (0.19, -t1 + 0.008), (0.11, -t1 + 0.016), (0.0, -t1 + 0.016)], n=28, lvl=lvl_inner)
        cyl(g, (0, 0, 0), 0.062, 2 * t0 + 0.012, 'x', n=16, lvl=max(1, lvl_inner))


def idler_bmd(g, xc, side, c, R=RI, gap=TW0, w=TW1 - TW0, windows=6, phase=0.3, lvl_inner=2):
    """Avara (önde): iki jant (kılavuz dişleri aradan geçer), dış diskte altı geniş pencere ve aralarında kaburgalı geniş kollar,
    cıvatalı göbek ve kapak (fotoğraflar: BTR-D). İç yarı düzey 2."""
    t0, t1 = gap, gap + w
    with g.at(_side_frame(xc, side, c)):
        for sgn in (1, -1):
            a, b = sgn * t0, sgn * t1
            rim = [(R - 0.030, a), (R - 0.004, a), (R, a + sgn * 0.008), (R, b - sgn * 0.008), (R - 0.004, b), (R - 0.030, b)]
            lathe_s(g, (0, 0, 0), 'x', rim, n=32, sectors=4, closed=True, lvl=None if sgn > 0 else lvl_inner)
        ax = t1 - 0.018
        lathe(g, (0, 0, 0), 'x', [(R - 0.030, t1 - 0.004), (0.170, ax), (0.072, ax), (0.064, t1 - 0.010), (0.052, t1 - 0.010)], n=28)
        lathe(g, (0, 0, 0), 'x', [(0.052, t1 - 0.010), (0.050, t1 + 0.010), (0.036, t1 + 0.018), (0.0, t1 + 0.020)], n=16)
        with g.lvl(1):
            dA = 2 * math.pi / windows
            for k in range(windows):
                a0 = phase + k * dA + 0.16
                a1 = phase + (k + 1) * dA - 0.16
                poly = []
                for j in range(5):          # dış yay (a0 → a1)
                    a = a0 + (a1 - a0) * j / 4
                    poly.append((0.158 * math.cos(a), 0.158 * math.sin(a)))
                for j in range(3):          # iç yay geri (kol eni sabit kalsın diye kenar payı büyük)
                    a = a1 - 0.08 - (a1 - a0 - 0.16) * j / 2
                    poly.append((0.088 * math.cos(a), 0.088 * math.sin(a)))
                prism(g, poly, ax + 0.0006, ax + 0.0026, 'zy', WIN_C, BLACK)
                ang = phase + k * dA
                cs, sn = math.cos(ang), math.sin(ang)
                secs = []
                for (rr2, hw, hh) in ((0.07, 0.010, 0.008), (0.12, 0.012, 0.008), (0.170, 0.014, 0.006)):
                    secs.append([(ax - 0.002 + ht, rr2 * sn + hx * cs, rr2 * cs - hx * sn)
                                 for (hx, ht) in ((-hw, 0.0), (hw, 0.0), (hw * 0.6, hh), (-hw * 0.6, hh))])
                loft(g, secs)
        with g.lvl(2):
            nut_ring(g, (t1 - 0.010, 0, 0), (1, 0, 0), 0.062, 6, 0.013)
        lathe(g, (0, 0, 0), 'x', [(0.0, -t0 - 0.004), (R - 0.030, -t0 - 0.004), (R - 0.030, -t1 + 0.004), (0.15, -t1 + 0.020),
                                  (0.0, -t1 + 0.026)], n=24, lvl=lvl_inner)
        cyl(g, (0, 0, 0), 0.06, 2 * t0 + 0.012, 'x', n=16, lvl=max(1, lvl_inner))


def sprocket_bmd(g, xc, side, c, Rp, teeth=TEETH, phase=0.0, xo=0.052, th=0.024, hub_x=HXL, holes=8):
    """Zincir dişlisi (arkada): kılavuz dişinin iki yanında iki dişli çember (pimler dişlerin dibine oturur), dışta cıvatalı çember
    bağlantısı, delikli çanak disk ve göbek somunu; içte son dişli kutusu. 12 diş (kullanıcının yan görünüşünden sayıldı)."""
    z, y = c
    Rt = Rp + 0.032
    dA = 2 * math.pi / teeth
    k_ = 0.27 / Rp
    pts = []
    for k in range(teeth):
        th_ = phase + k * dA
        for (rr, da) in ((Rp - 0.022, 0.0), (Rp - 0.010, 0.075 * k_), (Rp + 0.004, 0.112 * k_), (Rt - 0.010, dA / 2 - 0.060 * k_),
                         (Rt, dA / 2 - 0.034 * k_), (Rt, dA / 2 + 0.034 * k_), (Rt - 0.010, dA / 2 + 0.060 * k_),
                         (Rp + 0.004, dA - 0.112 * k_), (Rp - 0.010, dA - 0.075 * k_)):
            pts.append((z + rr * math.cos(th_ + da), y + rr * math.sin(th_ + da)))
    per = len(pts) // teeth
    RI_ = Rp - 0.068
    halves = []
    for (k0, k1) in ((0, teeth // 2), (teeth // 2, teeth)):
        outer = pts[k0 * per:k1 * per] + [pts[(k1 * per) % len(pts)]]
        a_s, a_e = phase + k0 * dA, phase + k1 * dA
        inner = [(z + RI_ * math.cos(a_s + (a_e - a_s) * j / 14), y + RI_ * math.sin(a_s + (a_e - a_s) * j / 14)) for j in range(15)]
        halves.append(outer + inner[::-1])
    for sgn in (1, -1):
        x0 = xc + side * sgn * xo - th / 2
        for hp in halves:
            plate(Split(g, 50), hp, [], x0, x0 + th, 'zy', bev=0.004, lvl=None if sgn > 0 else 1)
    xf = xo + th / 2
    with g.at(_side_frame(xc, side, c)):
        lathe(g, (0, 0, 0), 'x', [(0.0, -xo + th / 2), (RI_ + 0.004, -xo + th / 2), (RI_ + 0.004, xo - th / 2), (0.0, xo - th / 2)],
              n=28, lvl=1)
        D_ = [(RI_ + 0.004, xf), (RI_ - 0.006, xf + 0.008), (0.10, xf + 0.024), (0.072, xf + 0.036)]
        lathe(g, (0, 0, 0), 'x', D_ + [(0.06, xf + 0.042), (0.0, xf + 0.042)], n=28)
        with g.lvl(1):
            for k in range(holes):
                ang = 2 * math.pi * (k + 0.5) / holes + 0.2
                rr = 0.128
                tt = _lerp_prof(D_, rr) + 0.0012
                cyl(g, (tt, rr * math.sin(ang), rr * math.cos(ang)), 0.021, 0.004, 'x', WIN_C, BLACK, n=12,
                    M=Matrix.Rotation(-0.27, 4, Vector((0, math.cos(ang), -math.sin(ang)))))
            nut(g, (xf + 0.042, 0, 0), (1, 0, 0), 0.06, h=0.03, lvl=1)
        with g.lvl(2):
            nut_ring(g, (xf + 0.004, 0, 0), (1, 0, 0), RI_ + 0.012, 12, 0.013)
            nut_ring(g, (xf + 0.040, 0, 0), (1, 0, 0), 0.05, 6, 0.011, a0=math.pi / 6)
        L_ = abs(xc - side * (xo + th / 2) - hub_x)
        cyl(g, (-xo - th / 2 - L_ / 2, 0, 0), 0.14, L_, 'x', n=24, bev=0.008)
        with g.lvl(2):
            nut_ring(g, (-xo - th / 2 - 0.004, 0, 0), (1, 0, 0), 0.12, 8, 0.013)


def roller_bmd(g, xc, side, c, R=RRR, hull_x=HXL):
    """Dönüş makarası: kılavuz dişinin iki yanında lastik bandajlı iki disk, göbek kapağı; gövde yanında cıvatalı yatak."""
    t0, t1 = 0.020, 0.072
    with g.at(_side_frame(xc, side, c)):
        for sgn in (1, -1):
            a, b = sgn * t0, sgn * t1
            lathe_s(g, (0, 0, 0), 'x', [(R - 0.018, a), (R - 0.004, a), (R, a + sgn * 0.006), (R, b - sgn * 0.006), (R - 0.004, b),
                                        (R - 0.018, b)], RUBBER_C, RUBBER, n=20, sectors=2, closed=True, lvl=None if sgn > 0 else 2)
        lathe(g, (0, 0, 0), 'x', [(R - 0.018, t1 - 0.003), (0.046, t1 - 0.010), (0.034, t1 + 0.004), (0.022, t1 + 0.012),
                                  (0.0, t1 + 0.013)], n=18)
        with g.lvl(2):
            nut_ring(g, (t1 - 0.006, 0, 0), (1, 0, 0), 0.054, 4, 0.010, a0=math.pi / 4)
        lathe(g, (0, 0, 0), 'x', [(0.0, -t0 - 0.002), (R - 0.018, -t0 - 0.002), (R - 0.018, -t1 + 0.003), (0.0, -t1 + 0.010)], n=18,
              lvl=2)
        cyl(g, (0, 0, 0), R - 0.018, 2 * t0 + 0.004, 'x', n=18, lvl=1)
    xi = xc - side * (t1 - 0.004)
    cylp(g, (hull_x, c[1], c[0]), (xi, c[1], c[0]), 0.026, n=10)
    with g.lvl(1):
        box(g, (hull_x + side * 0.011, c[1], c[0]), (0.022, 0.10, 0.11), bev=0.006)
    with g.lvl(2):
        for (dy, dz) in ((0.035, 0.038), (0.035, -0.038), (-0.035, 0.038), (-0.035, -0.038)):
            nut(g, (hull_x + side * 0.022, c[1] + dy, c[0] + dz), (side, 0, 0), 0.012)


def running_gear(g):
    """İki yanda altı yürüyüş tekeri ve kolları (hidropnömatik süspansiyon: kollar gövde içindeki birimlere bağlı), teker durdurucu
    takozlar, beş dönüş makarası, avara, krankı ve gergisi, zincir dişlisi ve son dişli kutusu, palet (üst yolda makaralar arası
    sarkma)."""
    nodes = [((ZS, YS), ('S', TEETH), 0.0)]
    for z in ZW[::-1]:
        nodes.append(((z, YW), RW + SPEC.ein, 0.0))
    nodes.append(((ZI, YI), RI + SPEC.ein, 0.014))
    for k, z in enumerate(ZRR):
        nodes.append(((z, YRR), RRR + SPEC.ein, 0.012 if k < len(ZRR) - 1 else 0.016))
    pins, pitch, nd = track_pins(nodes, SPEC)
    Rp = nd[0][1]
    phase = sprocket_phase(pins, (ZS, YS), Rp)
    for s in (-1, 1):
        xc = s * TXC
        xi = xc - s * (TW1 + 0.004)
        for i, z in enumerate(ZW):
            roadwheel_bmd(g, xc, s, (z, YW))
            arm_gm(g, xc, s, (z, YW), s * HXL, xi, piv=(0.30, 0.28))
            bumpstop_gm(g, s, z - 0.05, 0.74, s * HXL)
        for z in ZRR:
            roller_bmd(g, xc, s, (z, YRR))
        idler_bmd(g, xc, s, (ZI, YI))
        idler_crank_gm(g, xc, s, (ZI, YI), (ZI - 0.13, YI + 0.05), s * HXL, xi, tens_to=(ZI - 0.40, YI + 0.15))
        sprocket_bmd(g, xc, s, (ZS, YS), Rp, TEETH, phase)
        # son dişli kutusunun gövdedeki kapağı
        cyl(g, (s * (HXL + 0.008), YS, ZS), 0.18, 0.016, 'x', n=24, bev=0.004)
        with g.lvl(2):
            nut_ring(g, (s * (HXL + 0.016), YS, ZS), (s, 0, 0), 0.165, 10, 0.013)
        track(g, xc, s, pins, SPEC)
    return len(pins), pitch, Rp


# ================================================================ ön
def louvre_panel(g, x0, x1, y0, y1, n=9):
    """Glasi çerçevesinde (x yan, y glasi boyunca, z dışa) hava ızgarası: koyu taban, eğik çubuklar, çerçeve."""
    quad(g, [(x0, y0, 0.003), (x1, y0, 0.003), (x1, y1, 0.003), (x0, y1, 0.003)], (0, 0, 1), WIN_C, BLACK)
    h = (y1 - y0) / n
    with g.lvl(1):
        for k in range(n):
            yc = y0 + h * (k + 0.5)
            box(g, ((x0 + x1) / 2, yc, 0.012), (x1 - x0 - 0.006, h * 0.95, 0.005), GRILLE_C, M=Rx(-0.75))
    for (a, b, c_, d_) in ((x0 - 0.02, x1 + 0.02, y0 - 0.02, y0), (x0 - 0.02, x1 + 0.02, y1, y1 + 0.02),
                           (x0 - 0.02, x0, y0, y1), (x1, x1 + 0.02, y0, y1)):
        boxr(g, a, b, c_, d_, 0.0, 0.022, bev=0.003)
    with g.lvl(2):
        for (px, py) in ((x0 - 0.01, y0 - 0.01), (x1 + 0.01, y0 - 0.01), (x0 - 0.01, y1 + 0.01), (x1 + 0.01, y1 + 0.01),
                         ((x0 + x1) / 2, y0 - 0.01), ((x0 + x1) / 2, y1 + 0.01)):
            nut(g, (px, py, 0.022), (0, 0, 1), 0.012)


def periscope(g, c, w=0.16):
    """Gözetleme periskobu (güvertenin ön kenarında): zırh başlık, öne bakan koyu cam, üstte yağmur siperi."""
    x, y, z = c
    boxr(g, x - w / 2, x + w / 2, y - 0.01, y + 0.07, z - 0.10, z, bev=0.008)
    with g.lvl(1):
        quad(g, [(x - w / 2 + 0.02, y + 0.012, z + 0.0012), (x + w / 2 - 0.02, y + 0.012, z + 0.0012),
                 (x + w / 2 - 0.02, y + 0.052, z + 0.0012), (x - w / 2 + 0.02, y + 0.052, z + 0.0012)], (0, 0, 1), GLASS_C, GLASS)
        boxr(g, x - w / 2 - 0.005, x + w / 2 + 0.005, y + 0.068, y + 0.078, z - 0.02, z + 0.035, bev=0.003)
    with g.lvl(2):
        for sx in (-1, 1):
            nut(g, (x + sx * (w / 2 - 0.02), y + 0.07, z - 0.06), (0, 1, 0), 0.012)


def ball_mount(g, s):
    """Pruva makineli tüfeğinin bilyalı yuvası (glasi ile burun yanağının köşesinde): zırh bilezik, bilya, kapalı ağız tıpası."""
    M, _ = plane_frame((ZN, YN), (ZGT, YFD))
    c = M @ Vector((s * 0.90, 0.16, 0.0))
    nrm = (M.to_3x3() @ Vector((0, 0, 1))).normalized()
    with g.at(basis(tuple(c), tuple(nrm), (0, 0, 1) if abs(nrm.z) < 0.9 else (0, 1, 0))):
        lathe(g, (0, 0, 0), 'z', [(0.13, -0.004), (0.13, 0.010), (0.118, 0.024), (0.096, 0.030)], n=24)
        sphere(g, (0, 0, 0.0), 0.088, n=20, m=10, M=Rx(math.pi / 2))
        with g.lvl(2):
            nut_ring(g, (0, 0, 0.014), (0, 0, 1), 0.118, 8, 0.012)
    # ağız: ileri bakan kısa kovan ve tıpa (MG sökülü, ağız kapalı)
    q = Vector(c) + nrm * 0.03
    cylp(g, tuple(q), tuple(q + Vector((0, 0, 0.09))), 0.034, n=12)
    lathe(g, tuple(q + Vector((0, 0, 0.09))), 'z', [(0.040, 0.0), (0.040, 0.025), (0.020, 0.032), (0.0, 0.033)], n=12)


def front(g):
    """Burun: katlanmış yüzdürme siperi, ikiz hava ızgarası, periskoplar, sürücü ve iki nişancı kapağı, pruva yuvaları, farlar ve
    korna, ön çamurluklar, çeki çubuğu ve kancaları, aletler (sağda kürek, solda balyoz ve levye)."""
    Mg, Lg = plane_frame((ZN, YN), (ZGT, YFD))
    with g.at(Mg):
        # yüzdürme siperi (glasiye katlanmış), alt kenarında menteşeler
        boxr(g, -0.74, 0.74, 0.025, 0.215, 0.002, 0.026, bev=0.005)
        with g.lvl(1):
            for hx in (-0.58, 0.0, 0.58):
                hinge(g, (hx, 0.018, 0.016), 'x', 0.016, 0.16, knuckles=3)
            for hx in (-0.62, 0.62):
                box(g, (hx, 0.225, 0.02), (0.07, 0.03, 0.03), bev=0.004)
        with g.lvl(2):
            for k in range(9):
                nut(g, (-0.72 + 0.18 * k, 0.20, 0.026), (0, 0, 1), 0.012)
        louvre_panel(g, -0.32, -0.025, 0.34, 0.62)
        louvre_panel(g, 0.025, 0.32, 0.34, 0.62)
        # kaldırma gözleri (glasinin üst köşelerinde)
        with g.lvl(1):
            for sx in (-1, 1):
                lift_eye(g, (sx * 0.92, 0.70, 0.0), (0, 0, 1), (0, 1, 0))
    for s in (-1, 1):
        ball_mount(g, s)
    # periskoplar ve kapaklar
    for x in (0.0, 0.22, -0.22, 0.61, -0.61):
        periscope(g, (x, YFD, ZGT - 0.03), w=0.15 if abs(x) < 0.3 else 0.16)
    round_hatch(g, (0.0, YFD, 2.47), 0.24, hdir=(0, 0, -1), lock=True)
    for s in (-1, 1):
        round_hatch(g, (s * 0.62, YFD, 2.50), 0.22, hdir=(s, 0, -0.6), lock=True)
    # farlar (yanak köşelerinde, koruyuculu), korna (sağda)
    for s in (-1, 1):
        headlamp(g, (s * 1.215, 1.49, 3.06), (0, 0, 1), r=0.072, L=0.11, stalk=0.035, cover=(s < 0))
        lamp_cage(g, (s * 1.215, 1.49, 3.085), (0, 0, 1), 0.19, 0.19, 0.16, r=0.007)
    with g.at(basis((-1.20, 1.50, 2.84), (0, 0, 1), (0, 1, 0))):
        lathe(g, (0, 0, 0), 'z', [(0.0, -0.06), (0.03, -0.06), (0.035, -0.02), (0.045, 0.0), (0.05, 0.015), (0.042, 0.016),
                                  (0.02, -0.01), (0.0, -0.012)], n=16)
        cylp(g, (0, -0.03, -0.04), (0, -0.07, -0.04), 0.010, n=8)
    # ön çamurluklar (sponsonun önünün altında, paletin önünü örter) ve lastik etekler
    for s in (-1, 1):
        x0, x1 = X(s, 1.07, 1.315)
        boxr(g, x0, x1, 1.050, 1.072, 3.02, 3.32, bev=0.004)
        boxr(g, x0, x1, 0.82, 1.06, 3.298, 3.32, bev=0.004)
        for xx in (x0, x1 - 0.022):
            prism(g, [(3.08, 1.06), (3.32, 1.06), (3.32, 0.82)], xx, xx + 0.022, 'zy')
        boxr(g, x0 + 0.01, x1 - 0.01, 0.70, 0.82, 3.302, 3.316, RUBBER_C, RUBBER, bev=0.003)
        with g.lvl(2):
            for k in range(3):
                nut(g, ((x0 + x1) / 2 + (k - 1) * 0.08, 0.80, 3.32), (0, 0, 1), 0.012)
    # çeki çubuğu (alt ön levhanın dibinde), orta kanca ve yan gözler
    cylp(g, (-0.92, 0.60, 3.08), (0.92, 0.60, 3.08), 0.024, n=12)
    for x in (-0.86, -0.30, 0.30, 0.86):
        boxr(g, x - 0.03, x + 0.03, 0.56, 0.64, 3.02, 3.09, bev=0.006)
    tow_hook(g, (0.0, 0.58, 3.10), (0, 0, 1))
    for s in (-1, 1):
        shackle(g, (s * 0.66, 0.78, 3.20), (0, -0.742, 0.670), up=(0, 0.670, 0.742))
    # kürek (sağ yanın önünde), balyoz ve levye (solda; kullanıcının görseli ve BTRD-zu23 fotoğrafı)
    shovel(g, (-HX - 0.028, 1.13, 3.06), tuple(Vector((0, 0.17, -0.80)).normalized()), (-1, 0, 0), L=0.95)
    for (zz, yy) in ((2.95, 1.155), (2.55, 1.235)):
        boxr(g, -HX - 0.05, -HX, yy - 0.025, yy + 0.025, zz - 0.02, zz + 0.02, bev=0.004, lvl=1)
    sledge(g, (HX + 0.03, 1.27, 2.95), (0, 0, -1), (1, 0, 0), L=0.60)
    crowbar(g, (HX + 0.024, 1.11, 3.10), (HX + 0.024, 1.14, 2.12), r=0.015)
    for (zz, yy) in ((2.55, 1.27), (2.88, 1.27), (2.40, 1.137), (2.95, 1.115)):
        boxr(g, HX, HX + 0.05, yy - 0.022, yy + 0.022, zz - 0.02, zz + 0.02, bev=0.004, lvl=1)


# ================================================================ yanlar
def firing_port(g, s, z, y=1.37):
    """Atış deliği kapağı (yan levhada): yuvarlak zırh tıpa, üstte menteşe kolu ve kilit dili."""
    with g.at(basis((s * HX, y, z), (s, 0, 0), (0, 1, 0))):
        lathe(g, (0, 0, 0), 'z', [(0.0, 0.03), (0.05, 0.028), (0.075, 0.018), (0.085, 0.006), (0.088, 0.0)], n=20)
        with g.lvl(1):
            hexa(g, [(-0.02, 0.06, 0.0), (0.02, 0.06, 0.0), (0.02, 0.06, 0.018), (-0.02, 0.06, 0.018),
                     (-0.014, 0.17, 0.0), (0.014, 0.17, 0.0), (0.014, 0.17, 0.014), (-0.014, 0.17, 0.014)])
            cyl(g, (0, 0.17, 0.012), 0.016, 0.05, 'x', n=10)
            box(g, (0.09, -0.02, 0.008), (0.03, 0.05, 0.016), bev=0.003)
        with g.lvl(2):
            nut(g, (0, 0, 0.03), (0, 0, 1), 0.016)


def side_details(g):
    """Yanlar: atış delikleri, tavan pahında gözetleme blokları, kaldırma kulakları, tutamaklar, sponson altı ve arkasında çamur
    sacları."""
    for s in (-1, 1):
        for z in (0.55, 1.90):
            firing_port(g, s, z)
        # tavan pahındaki gözetleme blokları
        nrm = Vector((s * 0.707, 0.707, 0))
        for z in (0.37, 1.65):
            c = Vector((s * (HX + XR) / 2, (YV + YR) / 2, z))
            with g.at(basis(tuple(c), tuple(nrm), (0, 0, 1))):
                box(g, (0, 0, 0.018), (0.07, 0.15, 0.036), bev=0.006)
                with g.lvl(1):
                    quad(g, [(-0.025, -0.06, 0.0365), (0.025, -0.06, 0.0365), (0.025, 0.06, 0.0365), (-0.025, 0.06, 0.0365)],
                         (0, 0, 1), GLASS_C, GLASS)
        # kaldırma kulakları (çift dilli, yan levhanın üstünde)
        for z in (-0.30, 1.20):
            with g.at(basis((s * HX, 1.50, z), (s, 0, 0), (0, 1, 0))):
                box(g, (0, 0, 0.008), (0.16, 0.10, 0.016), bev=0.004)
                for sx in (-1, 1):
                    hexa(g, [(sx * 0.045 - 0.008, -0.04, 0.016), (sx * 0.045 + 0.008, -0.04, 0.016), (sx * 0.045 + 0.008, 0.04, 0.016),
                             (sx * 0.045 - 0.008, 0.04, 0.016), (sx * 0.045 - 0.008, -0.02, 0.07), (sx * 0.045 + 0.008, -0.02, 0.07),
                             (sx * 0.045 + 0.008, 0.03, 0.07), (sx * 0.045 - 0.008, 0.03, 0.07)])
                cyl(g, (0, 0.005, 0.05), 0.011, 0.12, 'x', STEEL_C, STEEL, n=8, lvl=1)
        # tavan kenarında tutamak
        xr = s * 1.12
        tube(g, [(xr, YR + 0.004, 0.07), (xr, YR + 0.10, 0.10), (xr, YR + 0.10, 1.65), (xr, YR + 0.004, 1.68)], 0.012, HAND, PAINT, n=8)
        for z in (0.62, 1.15):
            cylp(g, (xr, YR, z), (xr, YR + 0.10, z), 0.011, HAND, PAINT, n=6)
        with g.lvl(1):
            for z in (0.07, 0.62, 1.15, 1.68):
                cyl(g, (xr, YR + 0.004, z), 0.022, 0.008, 'y', n=10)
        # sponsonun arka ucunda lastik çamur sacı
        x0, x1 = X(s, 1.08, 1.31)
        boxr(g, x0, x1, 0.86, 1.06, ZRS - 0.012, ZRS, RUBBER_C, RUBBER, bev=0.003)
        boxr(g, x0, x1, 1.02, 1.065, ZRS - 0.022, ZRS + 0.002, bev=0.004)
        with g.lvl(2):
            for k in range(3):
                nut(g, ((x0 + x1) / 2 + (k - 1) * 0.08, 1.04, ZRS - 0.022), (0, 0, -1), 0.012)


# ================================================================ tavan
def roof(g):
    """Tavan: komutan kubbesi ve ışıldak, yan periskop kubbeleri, arkada büyük çıkış kapağı, motor ızgaraları, yakıt kapağı,
    anten, istif borusu, ZU'nun gergi kulakları, kaynak dikişli taban levhası."""
    # komutan kubbesi (tavanın önünde ortada)
    c = (0.0, YR, 1.70)
    lathe(g, c, 'y', [(0.0, 0.10), (0.20, 0.098), (0.29, 0.085), (0.335, 0.06), (0.345, 0.03), (0.345, 0.0)], n=32)
    with g.lvl(1):
        torus(g, (0, YR + 0.004, 1.70), 'y', 0.345, 0.012, n=32, m=6)
        for k in range(4):
            a = math.pi / 4 + k * math.pi / 2 + (0.0 if k != 1 else 0.0)
            px, pz = 0.27 * math.sin(a), 1.70 + 0.27 * math.cos(a)
            with g.at(basis((px, YR + 0.07, pz), (math.sin(a), 0.35, math.cos(a)), (0, 1, 0))):
                box(g, (0, 0, 0.0), (0.10, 0.045, 0.05), bev=0.006)
                quad(g, [(-0.035, -0.015, 0.0252), (0.035, -0.015, 0.0252), (0.035, 0.015, 0.0252), (-0.035, 0.015, 0.0252)],
                     (0, 0, 1), GLASS_C, GLASS)
    round_hatch(g, (0.0, YR + 0.10, 1.66), 0.20, hdir=(0, 0, -1), lock=False)
    # ışıldak (kubbenin önünde, ayaklı)
    with g.at(basis((0.0, YR + 0.205, 2.01), (0, 0, 1), (0, 1, 0))):
        lathe(g, (0, 0, 0), 'z', [(0.0, -0.13), (0.05, -0.125), (0.085, -0.09), (0.095, -0.04), (0.095, -0.004), (0.102, 0.0),
                                  (0.102, 0.012), (0.09, 0.016)], n=20)
        lathe(g, (0, 0, 0), 'z', [(0.09, 0.016), (0.05, 0.02), (0.0, 0.021)], LENS_C, GLASS, n=20)
        cylp(g, (0, -0.09, -0.06), (0, -0.20, -0.06), 0.018, n=10)
        with g.lvl(1):
            lathe(g, (0, 0, -0.06), 'y', [(0.06, -0.20), (0.06, -0.185), (0.02, -0.18)], n=12)
            lever(g, (0, -0.02, -0.13), (0, -0.02, -0.25), 0.008, knob=0.016)
    # yan periskop kubbeleri
    for s in (-1, 1):
        cc = (s * 0.78, YR, 1.05)
        lathe(g, cc, 'y', [(0.0, 0.085), (0.08, 0.08), (0.125, 0.055), (0.142, 0.02), (0.145, 0.0)], n=24)
        with g.at(basis((s * 0.78 + s * 0.07, YR + 0.06, 1.05), (s, 0.4, 0), (0, 1, 0))):
            box(g, (0, 0, 0.0), (0.12, 0.04, 0.04), bev=0.005)
            with g.lvl(1):
                quad(g, [(-0.045, -0.012, 0.0205), (0.045, -0.012, 0.0205), (0.045, 0.012, 0.0205), (-0.045, 0.012, 0.0205)],
                     (0, 0, 1), GLASS_C, GLASS)
        with g.lvl(2):
            nut_ring(g, (s * 0.78, YR + 0.004, 1.05), (0, 1, 0), 0.152, 8, 0.012)
    # arkadaki büyük çıkış kapağı (öndeki menteşeden açılır)
    boxr(g, -0.40, 0.40, YR, YR + 0.018, -1.80, -1.22, bev=0.006)
    boxr(g, -0.37, 0.37, YR + 0.018, YR + 0.040, -1.77, -1.25, HAND, bev=0.008)
    with g.lvl(1):
        for sx in (-0.24, 0.24):
            hinge(g, (sx, YR + 0.035, -1.235), 'x', 0.022, 0.18, knuckles=3)
        for sx in (-0.18, 0.18):
            tube(g, [(sx - 0.05, YR + 0.04, -1.70), (sx - 0.05, YR + 0.075, -1.70), (sx + 0.05, YR + 0.075, -1.70),
                     (sx + 0.05, YR + 0.04, -1.70)], 0.009, HAND, PAINT, n=6)
        boxr(g, -0.20, 0.20, YR + 0.04, YR + 0.052, -1.50, -1.46, bev=0.003)
        boxr(g, -0.04, 0.04, YR + 0.04, YR + 0.06, -1.76, -1.72, D, STEEL, bev=0.003)
    with g.lvl(2):
        for k in range(8):
            nut(g, (-0.36 + 0.72 * k / 7, YR + 0.018, -1.79), (0, 1, 0), 0.011)
    # motor ızgaraları (iki yanda): çerçeve, koyu taban, eğik çubuklar
    for s in (-1, 1):
        x0, x1 = X(s, 0.48, 1.02)
        boxr(g, x0 - 0.025, x1 + 0.025, YR, YR + 0.020, -1.76, -1.17, bev=0.004)
        quad(g, [(x0, YR + 0.021, -1.74), (x1, YR + 0.021, -1.74), (x1, YR + 0.021, -1.19), (x0, YR + 0.021, -1.19)], (0, 1, 0),
             WIN_C, BLACK)
        with g.lvl(1):
            n_ = 12
            for k in range(n_):
                zz = -1.74 + 0.55 * (k + 0.5) / n_
                box(g, ((x0 + x1) / 2, YR + 0.03, zz), (x1 - x0, 0.004, 0.042), GRILLE_C, M=Rx(0.7))
            for xx in (x0 + (x1 - x0) / 3, x0 + 2 * (x1 - x0) / 3):
                boxr(g, xx - 0.008, xx + 0.008, YR + 0.020, YR + 0.044, -1.74, -1.19, GRILLE_C)
        with g.lvl(2):
            for (px, pz) in ((x0 - 0.012, -1.75), (x1 + 0.012, -1.75), (x0 - 0.012, -1.18), (x1 + 0.012, -1.18),
                             (x0 - 0.012, -1.465), (x1 + 0.012, -1.465)):
                nut(g, (px, YR + 0.02, pz), (0, 1, 0), 0.012)
    # yakıt dolum kapağı (sağda)
    lathe(g, (-1.00, YR, -0.62), 'y', [(0.0, 0.034), (0.06, 0.032), (0.075, 0.02), (0.078, 0.0)], FUEL, n=20)
    with g.lvl(1):
        hinge(g, (-1.00, YR + 0.016, -0.52), 'x', 0.013, 0.08, knuckles=2)
        lever(g, (-1.00, YR + 0.04, -0.64), (-1.00, YR + 0.05, -0.70), 0.007, col=D)
    # anten (sol arkada; kırbacı katlı tutulur: ZU arkaya döndüğünde çarpmasın)
    lathe(g, (1.13, YR, -1.55), 'y', [(0.0, 0.0), (0.06, 0.0), (0.06, 0.02), (0.035, 0.03), (0.035, 0.12), (0.022, 0.13), (0.0, 0.13)],
          n=14)
    cylp(g, (1.13, YR + 0.13, -1.55), (1.13, YR + 0.36, -1.55), 0.006, BLACK_C, BLACK, n=6, r2=0.004)
    with g.lvl(2):
        nut_ring(g, (1.13, YR + 0.02, -1.55), (0, 1, 0), 0.047, 4, 0.010)
    # istif borusu (sol tavan kenarında, iki beşikte, kayışlı)
    cylp(g, (1.08, YR + 0.075, -1.25), (1.08, YR + 0.075, -0.25), 0.062, n=16)
    for z in (-1.25, -0.25):
        lathe(g, (1.08, YR + 0.075, z), 'z', [(0.0, 0.0), (0.066, 0.0), (0.066, 0.02), (0.0, 0.02)] if z > -1 else
              [(0.0, 0.0), (0.066, 0.0), (0.066, -0.02), (0.0, -0.02)], n=16)
    for z in (-1.05, -0.45):
        boxr(g, 1.01, 1.15, YR, YR + 0.03, z - 0.03, z + 0.03, bev=0.005)
        with g.lvl(1):
            torus(g, (1.08, YR + 0.075, z), 'z', 0.066, 0.006, D, STEEL, n=16, m=4)
    # ZU'nun gergi kulakları
    for s in (-1, 1):
        lug(g, (s * 1.15, YR, -1.76))
        lug(g, (s * 1.05, YR, 1.45))
    # ZU'nun oturduğu taban levhaları (tavana cıvatalı)
    for s in (-1, 1):
        lathe(g, (s * JS[0], YR, JS[1]), 'y', [(0.0, 0.014), (0.17, 0.014), (0.18, 0.006), (0.18, 0.0)], n=20)
        with g.lvl(2):
            nut_ring(g, (s * JS[0], YR + 0.014, JS[1]), (0, 1, 0), 0.15, 6, 0.012)
    lathe(g, (0.0, YR, JF), 'y', [(0.0, 0.014), (0.13, 0.014), (0.14, 0.006), (0.14, 0.0)], n=20)
    with g.lvl(2):
        nut_ring(g, (0.0, YR + 0.014, JF), (0, 1, 0), 0.115, 6, 0.012)


# ================================================================ arka
def rear(g):
    """Arka: üst eğik levhada iki yanda X kaburgalı dik bloklar, ortada delikli egzoz levhaları, dış kısımlarda soğutma yarıkları,
    köşelerde stop lambaları; alt levhada iki su jeti kapağı (kollu), çeki kancası ve gözleri, kaldırma kulakları."""
    Mr, Lr = plane_frame((ZR, YRB), (ZRT, YR), flip=True)
    # X kaburgalı dik bloklar (tavandan alt levhaya)
    for s in (-1, 1):
        x0, x1 = X(s, 0.27, 0.62)
        prism(g, [(ZR - 0.01, YRB), (ZR + 0.02, YRB), (ZRT + 0.02, YR), (ZR - 0.01, YR)], x0, x1, 'zy', bev=0.006)
        with g.lvl(1):
            # arka yüzde çerçeve ve X kaburgaları
            for (a, b) in (((x0 + 0.03, YRB + 0.06), (x1 - 0.03, YR - 0.06)), ((x1 - 0.03, YRB + 0.06), (x0 + 0.03, YR - 0.06))):
                tube(g, [(a[0], a[1], ZR - 0.014), (b[0], b[1], ZR - 0.014)], 0.010, None, PAINT, n=4)
            for (xa, xb, ya, yb) in ((x0 + 0.02, x1 - 0.02, YRB + 0.03, YRB + 0.05), (x0 + 0.02, x1 - 0.02, YR - 0.05, YR - 0.03),
                                     (x0 + 0.02, x0 + 0.04, YRB + 0.03, YR - 0.03), (x1 - 0.04, x1 - 0.02, YRB + 0.03, YR - 0.03)):
                boxr(g, xa, xb, ya, yb, ZR - 0.022, ZR - 0.008, bev=0.002)
            # üstte kapak, menteşe ve tutamak
            boxr(g, x0 + 0.02, x1 - 0.02, YR, YR + 0.016, ZR - 0.005, ZRT, HAND, bev=0.004)
            hinge(g, ((x0 + x1) / 2, YR + 0.012, ZRT - 0.02), 'x', 0.014, 0.16, knuckles=3)
            tube(g, [((x0 + x1) / 2 - 0.05, YR - 0.06, ZR - 0.012), ((x0 + x1) / 2 - 0.05, YR - 0.06, ZR - 0.05),
                     ((x0 + x1) / 2 + 0.05, YR - 0.06, ZR - 0.05), ((x0 + x1) / 2 + 0.05, YR - 0.06, ZR - 0.012)], 0.008, HAND, PAINT, n=6)
    with g.at(Mr):
        # delikli egzoz levhaları (ortada, iki tane)
        for (a, b) in ((-0.25, -0.015), (0.015, 0.25)):
            boxr(g, a, b, 0.10, 0.44, 0.0, 0.016, bev=0.004)
            boxr(g, a + 0.015, b - 0.015, 0.115, 0.425, 0.016, 0.019, PERF_C, PAINT, pat=P_PERF)
            with g.lvl(2):
                for (px, py) in ((a + 0.008, 0.108), (b - 0.008, 0.108), (a + 0.008, 0.432), (b - 0.008, 0.432)):
                    nut(g, (px, py, 0.016), (0, 0, 1), 0.011)
        # dış kısımlarda alt kenarda soğutma yarıkları (siperli)
        for s in (-1, 1):
            for k in range(4):
                xa = s * (0.70 + 0.145 * k)
                xb = xa + s * 0.11
                xa, xb = min(xa, xb), max(xa, xb)
                quad(g, [(xa, 0.025, 0.0015), (xb, 0.025, 0.0015), (xb, 0.085, 0.0015), (xa, 0.085, 0.0015)], (0, 0, 1), WIN_C, BLACK)
                with g.lvl(1):
                    boxr(g, xa - 0.01, xb + 0.01, 0.085, 0.095, 0.0, 0.04, bev=0.003)
        # stop lambaları (üst dış köşelerde)
        for s in (-1, 1):
            taillight(g, (s * 1.18, 0.56, 0.04), (0, 0, 1))
    # alt arka levha: su jeti kapakları (kollu), çeki kancası, gözler
    Ml, Ll = plane_frame((ZRB, YB), (ZR, YRB), flip=True)
    with g.at(Ml):
        for s in (-1, 1):
            cx = s * 0.73
            lathe(g, (cx, 0.40, 0.0), 'z', [(0.0, 0.05), (0.10, 0.048), (0.16, 0.035), (0.175, 0.012), (0.178, 0.0)], n=28)
            with g.lvl(1):
                cyl(g, (cx, 0.40, 0.058), 0.035, 0.02, 'z', n=12)
                hexa(g, [(cx - 0.018, 0.40, 0.06), (cx + 0.018, 0.40, 0.06), (cx + 0.018, 0.40, 0.08), (cx - 0.018, 0.40, 0.08),
                         (cx - 0.012, 0.17, 0.035), (cx + 0.012, 0.17, 0.035), (cx + 0.012, 0.17, 0.05), (cx - 0.012, 0.17, 0.05)])
                box(g, (cx, 0.15, 0.02), (0.06, 0.04, 0.04), bev=0.004)
            with g.lvl(2):
                nut_ring(g, (cx, 0.40, 0.0), (0, 0, 1), 0.192, 10, 0.012)
        # çeki kancası levhası, kanca ve iki yan göz
        boxr(g, -0.10, 0.10, 0.06, 0.24, 0.0, 0.03, bev=0.006)
        tow_hook(g, (0.0, 0.165, 0.03), (0, 0, 1))
        for s in (-1, 1):
            shackle(g, (s * 0.42, 0.09, 0.0), (0, 0, 1))
    # sponsonların arka ucunda soğutma yarığı (koyu; eğik yüze oturur)
    zs = lambda y: ZRS + (ZR - ZRS) * (y - YSP) / (YRB - YSP) - 0.0015
    for s in (-1, 1):
        x0, x1 = X(s, 1.06, 1.30)
        ya, yb = YSP + 0.012, YRB - 0.012
        quad(g, [(x0, ya, zs(ya)), (x1, ya, zs(ya)), (x1, yb, zs(yb)), (x0, yb, zs(yb))], (0, -0.16, -0.99), WIN_C, BLACK)


# ================================================================ ZU-23-2 alt araba (sabit; base)
def zu_platform(g):
    """ZU-23-2'nin alt arabası (tekerleri sökülü): ortada döner tablanın yatağını taşıyan dökme gövde, yan krikolara giden iki kol
    ve ön krikoya giden kol (krikolar tavandaki yeşil ayaklara ve taban levhalarına oturur), teker aksı ve yukarı kalkık teker
    kolları (uçlarında kırmızı lambalar), arkaya uzanan çeki oku ve gözü, dört gergi çubuğu (gerdirme somunlu)."""
    # orta gövde ve yatak
    prism(g, rrect(-0.40, -0.46, 0.40, 0.40, 0.10, 3), YPF - 0.10, YPF, 'xz', bev=0.01)
    lathe(g, (0, YPF, 0), 'y', [(0.29, 0.0), (0.46, 0.0), (0.46, 0.03), (0.445, 0.045), (0.30, 0.045)], n=40)
    with g.lvl(2):
        nut_ring(g, (0, YPF + 0.045, 0), (0, 1, 0), 0.425, 16, 0.012)
    with g.lvl(1):
        for s in (-1, 1):
            boxr(g, s * 0.40 - 0.01, s * 0.40 + 0.01, YPF - 0.09, YPF - 0.01, -0.36, 0.30, bev=0.003)
    # kollar: yan krikolara (arkaya ve dışa), ön krikoya
    for s in (-1, 1):
        beam(g, (s * 0.28, YPF - 0.05, -0.30), (s * JS[0], YPF - 0.035, JS[1]), 0.14, 0.09, 0.10, 0.07)
        with g.lvl(1):
            beam(g, (s * 0.28, YPF + 0.002, -0.30), (s * JS[0], YPF + 0.002, JS[1]), 0.03, 0.02, 0.012, 0.012)
    beam(g, (0.0, YPF - 0.05, 0.36), (0.0, YPF - 0.04, JF), 0.16, 0.10, 0.10, 0.08)
    # yan krikolar: ayak (yeşil boru gövde, flanşlı), tabla, vida, gövde, T kol
    for s in (-1, 1):
        x, z = s * JS[0], JS[1]
        cyl(g, (x, YR + 0.014 + 0.06, z), 0.10, 0.12, 'y', n=20)
        lathe(g, (x, YR + 0.134, z), 'y', [(0.0, 0.0), (0.13, 0.0), (0.13, 0.016), (0.0, 0.016)], n=20)
        with g.lvl(2):
            nut_ring(g, (x, YR + 0.15, z), (0, 1, 0), 0.115, 6, 0.012)
        with g.lvl(1):
            for k in range(4):
                a = k * math.pi / 2 + math.pi / 4
                prism(g, [(0.10, 0.0), (0.125, 0.0), (0.10, 0.08)], -0.006, 0.006, 'xy',
                      M=Tr(x, YR + 0.014, z) @ Ry(a))
        jack(g, (x, YR + 0.15, z), 0.085, YPF + 0.07 - (YR + 0.15), col=D, cls=STEEL)
        cyl(g, (x, YPF - 0.035, z), 0.058, 0.08, 'y', n=16)
    # ön kriko (pirinç renkli vida kovanı)
    x, z = 0.0, JF
    cyl(g, (x, YR + 0.014 + 0.025, z), 0.08, 0.05, 'y', n=18)
    jack(g, (x, YR + 0.064, z), 0.075, YPF + 0.06 - (YR + 0.064), col=BRASS_C, cls=BRASS)
    cyl(g, (x, YPF - 0.03, z), 0.055, 0.07, 'y', n=16)
    # teker aksı ve kalkık teker kolları (tekerler sökülü; uçta göbek kapağı ve kırmızı lamba). Göbekler oturakların süpürdüğü
    # yüksekliğin altında kalır (oturak altı 2,18 m).
    cylp(g, (-0.72, YPF - 0.07, ZAX), (0.72, YPF - 0.07, ZAX), 0.045, n=16)
    for s in (-1, 1):
        a = Vector((s * 0.72, YPF - 0.07, ZAX))
        b = Vector((s * 0.93, YPF + 0.07, ZAX - 0.04))
        beam(g, tuple(a), tuple(b), 0.09, 0.07, 0.08, 0.07)
        cylp(g, tuple(b + Vector((-s * 0.03, 0, 0))), tuple(b + Vector((s * 0.09, 0, 0))), 0.05, n=14)
        lathe(g, tuple(b + Vector((s * 0.09, 0, 0))), (s, 0, 0), [(0.0, 0.035), (0.04, 0.032), (0.05, 0.0)], n=14)
        with g.lvl(1):
            # kırmızı lamba (göbeğin üstünde, öne ve arkaya bakan)
            lp = b + Vector((s * 0.02, 0.0715, 0.0))
            box(g, tuple(lp), (0.05, 0.045, 0.06), bev=0.008)
            for d_ in (1, -1):
                box(g, tuple(lp + Vector((0, 0.002, d_ * 0.031))), (0.036, 0.028, 0.004), RED_C, GLASS)
    # çeki oku (arkaya, hafif yukarı), göz ve emniyet zinciri halkası
    p0, p1 = Vector((0.0, YPF - 0.04, -0.44)), Vector((0.0, YPF + 0.05, -1.58))
    for sx in (-1, 1):
        beam(g, (sx * 0.15, p0.y, p0.z), (sx * 0.035, p1.y, p1.z + 0.10), 0.05, 0.035, 0.08, 0.05)
    with g.lvl(1):
        for t in (0.25, 0.6):
            q = p0.lerp(p1, t)
            w_ = 0.30 * (1 - t) + 0.07 * t
            boxr(g, -w_ / 2, w_ / 2, q.y - 0.02, q.y + 0.02, q.z - 0.02, q.z + 0.02, bev=0.004)
        # elle taşıma kolu (U)
        q = p0.lerp(p1, 0.45)
        tube(g, [(-0.10, q.y + 0.02, q.z + 0.08), (-0.10, q.y + 0.09, q.z + 0.04), (-0.10, q.y + 0.09, q.z - 0.10),
                 (0.10, q.y + 0.09, q.z - 0.10), (0.10, q.y + 0.09, q.z + 0.04), (0.10, q.y + 0.02, q.z + 0.08)], 0.011, HAND, PAINT, n=6)
    cylp(g, (0, p1.y, p1.z + 0.12), (0, p1.y, p1.z - 0.02), 0.035, n=12)
    torus(g, (0, p1.y, p1.z - 0.07), 'y', 0.05, 0.016, STEEL_C, STEEL, n=18, m=6)
    # gergi çubukları
    for s in (-1, 1):
        turnbuckle(g, (s * JS[0], YPF - 0.04, JS[1] - 0.02), (s * 1.15, YR + 0.042, -1.76))
        turnbuckle(g, (s * 0.70, YPF - 0.08, ZAX + 0.03), (s * 1.05, YR + 0.042, 1.45))


# ================================================================ ZU-23-2 üst araba (döner; yaw)
def seat_hoop(g, c, w=0.36):
    """Oturak arkalığı: boru çember, enine boru ve iki dikey çubuk (ZU-23-2'nin oturakları)."""
    x, y, z = c
    tube(g, [(x - w * 0.42, y, z - 0.10), (x - w * 0.46, y + 0.16, z - 0.17), (x - w * 0.40, y + 0.28, z - 0.20),
             (x + w * 0.40, y + 0.28, z - 0.20), (x + w * 0.46, y + 0.16, z - 0.17), (x + w * 0.42, y, z - 0.10)], 0.013, SEAT_C, PAINT, n=8)
    with g.lvl(1):
        tube(g, [(x - w * 0.43, y + 0.15, z - 0.17), (x + w * 0.43, y + 0.15, z - 0.17)], 0.010, SEAT_C, PAINT, n=6)
        for fx in (-0.15, 0.15):
            tube(g, [(x + w * fx, y, z - 0.10), (x + w * fx, y + 0.15, z - 0.17), (x + w * fx, y + 0.28, z - 0.20)], 0.008, SEAT_C,
                 PAINT, n=6)


def zu_carriage(g):
    """Üst araba: döner tabla, iki yan blok ve muylu yatakları, ortada kuyu (90°'de kama kutularının arkası iner), iki oturak
    (boru arkalıklı, ayaklıklı), el çarkları (solda yükseliş, sağda dönüş) ve dişli kutuları, ateşleme pedalı, ZAP-23 nişangâhı
    (koruma çerçevesinden asılı; kolimatör başlığı sol direğin dışında, toplarla aynı açıyla döner: lp0)."""
    lathe(g, (0, YPF + 0.045, 0), 'y', [(0.20, 0.0), (0.39, 0.0), (0.39, 0.035), (0.37, 0.045), (0.20, 0.045)], n=36)
    with g.lvl(2):
        nut_ring(g, (0, YTT, 0), (0, 1, 0), 0.36, 12, 0.012)
    # arkada iki yan blok (oturak kolları ve el çarkı sütunları), önde alçak taban (çember yan çerçeveler bunun dışında döner)
    for s in (-1, 1):
        x0, x1 = X(s, 0.205, 0.345)
        boxr(g, x0, x1, YTT, YTT + 0.08, -0.42, -0.20, bev=0.012)
        # muylu yatağı: tabandan yukarı uzanan levha, yuvarlak başlı
        xa, xb = X(s, 0.17, 0.205)
        prism(g, [(-0.20, YTT + 0.03), (0.30, YTT + 0.03), (PITCH[2] + 0.07, PITCH[1]), (PITCH[2] - 0.07, PITCH[1])], xa, xb, 'zy',
              bev=0.004)
        cyl(g, (s * 0.1875, PITCH[1], PITCH[2]), 0.068, 0.035, 'x', n=20, bev=0.004)
        with g.lvl(2):
            nut_ring(g, (s * 0.205, PITCH[1], PITCH[2]), (s, 0, 0), 0.052, 6, 0.011)
    boxr(g, -0.205, 0.205, YTT, YTT + 0.03, -0.42, 0.30, bev=0.006)
    # oturakların kolları, oturaklar, arkalıklar, ayaklıklar
    for s in (-1, 1):
        sx = s * 0.40
        beam(g, (s * 0.26, YTT + 0.05, -0.40), (sx, YTT + 0.06, -0.80), 0.07, 0.06, 0.06, 0.05)
        cylp(g, (sx, YTT + 0.06, -0.80), (sx, YTT + 0.13, -0.80), 0.025, n=10)
        seat(g, (sx, YTT + 0.15, -0.80), 0.0, w=0.34, d=0.30, col=SEAT_C)
        seat_hoop(g, (sx, YTT + 0.16, -0.80))
        boxr(g, sx - 0.12, sx + 0.12, YTT + 0.0, YTT + 0.012, -0.18, -0.02, pat=P_TREAD, bev=0.003)
        beam(g, (s * 0.30, YTT + 0.03, -0.21), (sx, YTT + 0.006, -0.10), 0.04, 0.04, 0.03, 0.02)
    # ateşleme pedalı (solda, nişancının ayağında)
    with g.lvl(1):
        box(g, (0.33, YTT + 0.04, -0.14), (0.07, 0.012, 0.12), D, STEEL, M=Rx(-0.35), bev=0.003)
        cylp(g, (0.30, YTT + 0.03, -0.08), (0.36, YTT + 0.03, -0.08), 0.010, STEEL_C, STEEL, n=8)
    # el çarkları ve dişli kutuları
    for (s, yy) in ((1, YTT + 0.27), (-1, YTT + 0.25)):
        hx = s * 0.31
        cylp(g, (hx, YTT + 0.08, -0.36), (hx, yy - 0.04, -0.36), 0.03, n=10)
        box(g, (hx, yy - 0.02, -0.34), (0.08, 0.09, 0.10), bev=0.01)
        cylp(g, (hx, yy, -0.38), (hx, yy, -0.42), 0.012, STEEL_C, STEEL, n=8)
        handwheel(g, (hx, yy, -0.43), (0, 0.25, -1), 0.10, spokes=3, rim=0.010, lvl=None)
    # ZAP-23 nişangâhı (pvo.guns.ru çizimleri zu23_s_02/04/05): ana gövde (hesaplayıcı; arkasında iki ayar kadranı) koruma
    # çerçevesinin orta borusundan asılı, altında sol yan bloktan yükselen bağlantı sütunu; sol direğin dışında kolimatör başlığı
    # (üstünde dışa doğru yükselen eğik cam), arkasında Т-3 yer dürbününün göz merceği
    cylp(g, (0.24, YTT + 0.08, -0.27), (0.14, 2.665, -0.47), 0.026, n=12)
    bx, by, bz = 0.13, 2.77, -0.50
    box(g, (bx, by, bz), (0.15, 0.22, 0.22), bev=0.012)
    box(g, (bx, by - 0.125, bz + 0.02), (0.10, 0.04, 0.14), bev=0.008)
    cylp(g, (bx, by + 0.10, bz), (bx, 3.03, bz), 0.014, n=8)
    cylp(g, (bx + 0.07, by + 0.09, bz), (0.29, by + 0.09, bz), 0.018, n=10)
    kx, ky, kz = 0.33, 2.875, -0.53
    with g.lvl(1):
        for (dx, dy) in ((-0.035, 0.035), (0.035, -0.04)):
            cyl(g, (bx + dx, by + dy, bz - 0.116), 0.03, 0.012, 'z', n=14)
            cyl(g, (bx + dx, by + dy, bz - 0.123), 0.024, 0.002, 'z', DIAL_C, DIAL, n=14)
    # kolimatör başlığı ve T-3: ZAP-23 toplara bağlı, onlarla aynı açıyla yükselir; burada kolun ucunda, kolun ekseninde döner
    # (lp0, mutlak koordinat). 90°'de başlığın alt arkası 2,74 m'ye iner: fişek kutularının (en çok 2,51 m) ve oturak
    # arkalıklarının üstünde kalır; x 0,28–0,38 çerçeve direklerinin (x 0,27'ye dek) dışında.
    lp = g.parallel((kx, by + 0.09, bz))
    with g.part(lp):
        box(g, (kx, ky, kz), (0.10, 0.11, 0.18), bev=0.010)
        with g.lvl(1):
            ga, gb = (0.285, 2.935), (0.43, 3.05)
            za, zb = kz - 0.085, kz + 0.085
            G = [(ga[0], ga[1], za), (gb[0], gb[1], za), (gb[0], gb[1], zb), (ga[0], ga[1], zb)]
            quad(g, G, (-0.62, 0.78, 0.0), GLASS_C, GLASS)
            quad(g, [(p[0] + 0.0016, p[1] - 0.002, p[2]) for p in G], (0.62, -0.78, 0.0), GLASS_C, GLASS)
            tube(g, G + [G[0]], 0.006, D, STEEL, n=6)
            for zz in (za, zb):
                cylp(g, (kx + 0.045, ky + 0.05, zz), (gb[0] - 0.012, gb[1] - 0.01, zz), 0.006, D, STEEL, n=6)
            scope(g, (kx + 0.01, ky - 0.02, kz - 0.13), (kx + 0.01, ky - 0.02, kz - 0.04), 0.02)
    # koruma çerçevesi (boru): iki yan döngü (önde dikme, üstte geriye uzanan çubuk, arkada aşağı kıvrık uç), içte çapraz destek;
    # önde, ortada (nişangâh asılı) ve arka uçta üç enine boru
    for s in (-1, 1):
        x = s * 0.25
        tube(g, [(x, YTT + 0.08, -0.24), (x, 2.90, -0.25), (x, 3.00, -0.31), (x, 3.03, -0.40), (x, 3.03, -0.76), (x, 2.99, -0.83),
                 (x, 2.88, -0.86)], 0.020, None, PAINT, n=10)
        cylp(g, (x, 2.55, -0.245), (x, 3.02, -0.50), 0.014, n=8)
    for (yy, zz) in ((2.96, -0.27), (3.03, -0.50), (2.88, -0.86)):
        cylp(g, (-0.25, yy, zz), (0.25, yy, zz), 0.016, n=8)


# ================================================================ ZU-23-2 beşik (yükselen; pitch) — PITCH'e göre
def ammo_box(g, s):
    """50 mermilik fişek kutusu (beşiğin dış yanında, tutucusunda; pvo.guns.ru çizimleri): ön yüzde X kaburga ve yıldız kabartma,
    menteşeli kapak, kilit dilleri, dış ucunda taşıma tutamağı. Tutucu: altta tava, dış uçta iki dikme ve kapağın üstünden geçen
    kilit çubuğu; çembere iki takozla, muylu ucuna bir blokla bağlı."""
    x0, x1 = X(s, 0.31, 0.76)
    y0, y1, z0, z1 = 0.03, 0.33, -0.15, 0.15
    boxr(g, x0, x1, y0, y1, z0, z1, bev=0.012)
    boxr(g, x0 - 0.006, x1 + 0.006, y1, y1 + 0.022, z0 - 0.006, z1 + 0.006, bev=0.006)
    xe = s * 0.76
    xm, ym = (x0 + x1) / 2, (y0 + y1) / 2
    with g.lvl(1):
        for (a, b) in (((x0 + 0.03, y0 + 0.03), (x1 - 0.03, y1 - 0.03)), ((x1 - 0.03, y0 + 0.03), (x0 + 0.03, y1 - 0.03))):
            tube(g, [(a[0], a[1], z1 + 0.004), (b[0], b[1], z1 + 0.004)], 0.009, None, PAINT, n=4)
        star = []
        for k in range(10):
            a = math.pi / 2 + k * math.pi / 5
            rr = 0.055 if k % 2 == 0 else 0.022
            star.append((xm + rr * math.cos(a), ym + rr * math.sin(a)))
        if s < 0:
            star = [(2 * xm - p[0], p[1]) for p in star]
        prism(g, star, z1 + 0.004, z1 + 0.012, 'xy')
        for xx in (x0 + 0.06, x1 - 0.06):
            boxr(g, xx - 0.02, xx + 0.02, y1 - 0.05, y1 + 0.01, z1, z1 + 0.018, D, STEEL, bev=0.003)
        hinge(g, (xm, y1 + 0.012, z0 - 0.012), 'x', 0.011, 0.30, knuckles=3)
        # taşıma tutamağı (dış uç yüzünde)
        tube(g, [(xe, ym - 0.02, -0.07), (xe + s * 0.035, ym - 0.02, -0.06), (xe + s * 0.035, ym - 0.02, 0.06),
                 (xe, ym - 0.02, 0.07)], 0.009, D, STEEL, n=6)
    # tutucu (boyalı; pvo.guns.ru: karartılmış parçalar dışında her şey koruyucu yeşil): tava, dış uçta iki dikme ve üst bağı,
    # kapağın üstünden geçen kilit çubuğu (elle aşınır), muylu ucunda blok, çembere iki takoz
    xa, xb = X(s, 0.29, 0.785)
    boxr(g, xa, xb, y0 - 0.024, y0, z0 - 0.02, z1 + 0.02, bev=0.004)
    xu = s * 0.773
    for zz in (-0.11, 0.11):
        boxr(g, xu - 0.009, xu + 0.009, y0 - 0.02, y1 + 0.03, zz - 0.016, zz + 0.016, bev=0.003)
    boxr(g, xu - 0.009, xu + 0.009, y1 + 0.022, y1 + 0.04, -0.126, 0.126, bev=0.003)
    with g.lvl(1):
        xc0, xc1 = X(s, 0.42, 0.765)
        boxr(g, xc0, xc1, y1 + 0.022, y1 + 0.036, -0.014, 0.014, HAND, bev=0.003)
        box(g, (s * 0.43, y1 + 0.04, 0.0), (0.03, 0.02, 0.05), D, STEEL, bev=0.004)
    boxr(g, *X(s, 0.28, 0.33), -0.04, y0 - 0.02, -0.05, 0.05, bev=0.004)
    for zz in (-0.10, 0.10):
        boxr(g, *X(s, 0.262, 0.312), 0.235, 0.285, zz - 0.025, zz + 0.025, bev=0.004)


def zu_cradle(g):
    """Beşik: kama kutularını taşıyan gövde, muylu milleri, iki yanda çember yan çerçeveler (yuvarlak: dönüşte biçimi değişmez),
    kama kutuları (üstte kaburgalı, kurma kolu), besleme olukları (çemberin içinden), boş kovan olukları, fişek kutuları."""
    boxr(g, -0.165, 0.165, -0.12, 0.02, -0.22, 0.36, bev=0.012)
    boxr(g, -0.165, 0.165, -0.04, 0.10, 0.30, 0.38, bev=0.008)
    for s in (-1, 1):
        cylp(g, (s * 0.16, 0, 0), (s * 0.29, 0, 0), 0.036, n=16)
        # çember yan çerçeve
        lathe(g, (s * 0.215, 0, 0), (s, 0, 0), [(0.235, 0.0), (0.30, 0.0), (0.30, 0.05), (0.235, 0.05)], n=40, closed=True)
        with g.lvl(1):
            cyl(g, (s * 0.245, 0, 0), 0.07, 0.05, 'x', n=20, bev=0.004)
            for k in range(3):
                a = math.pi / 2 + k * 2 * math.pi / 3 + 0.35
                cs, sn = math.cos(a), math.sin(a)
                hexa(g, [(s * 0.225, 0.06 * sn - 0.014 * cs, 0.06 * cs + 0.014 * sn), (s * 0.265, 0.06 * sn - 0.014 * cs, 0.06 * cs + 0.014 * sn),
                         (s * 0.265, 0.06 * sn + 0.014 * cs, 0.06 * cs - 0.014 * sn), (s * 0.225, 0.06 * sn + 0.014 * cs, 0.06 * cs - 0.014 * sn),
                         (s * 0.225, 0.24 * sn - 0.018 * cs, 0.24 * cs + 0.018 * sn), (s * 0.265, 0.24 * sn - 0.018 * cs, 0.24 * cs + 0.018 * sn),
                         (s * 0.265, 0.24 * sn + 0.018 * cs, 0.24 * cs - 0.018 * sn), (s * 0.225, 0.24 * sn + 0.018 * cs, 0.24 * cs - 0.018 * sn)])
        with g.lvl(2):
            nut_ring(g, (s * 0.265, 0, 0), (s, 0, 0), 0.268, 14, 0.012)
            nut_ring(g, (s * 0.27, 0, 0), (s, 0, 0), 0.05, 6, 0.011)
        # kama kutusu
        gx = s * GX
        boxr(g, gx - 0.05, gx + 0.05, -0.03, 0.17, -0.22, ZB0, D, STEEL, bev=0.010)
        with g.lvl(1):
            for dx in (-0.025, 0.0, 0.025):
                boxr(g, gx + dx - 0.004, gx + dx + 0.004, 0.17, 0.185, -0.18, 0.36, D, STEEL)
            boxr(g, gx - 0.035, gx + 0.035, 0.17, 0.19, -0.21, -0.14, D, STEEL, bev=0.004)
            # kurma kolu (dış yanda)
            lever(g, (gx + s * 0.05, 0.08, 0.05), (gx + s * 0.10, 0.06, -0.05), 0.009, knob=0.018)
            # gaz silindiri (namlunun üstünde, kama kutusunun önünde)
            cylp(g, (gx, GDY + 0.055, ZB0 - 0.02), (gx, GDY + 0.055, ZB0 + 0.40), 0.016, D, STEEL, n=10)
            box(g, (gx, GDY + 0.035, ZB0 + 0.40), (0.03, 0.04, 0.04), D, STEEL, bev=0.004)
            # boş kovan oluğu (aşağı)
            sweep(g, [(gx, -0.03, 0.06), (gx, -0.20, 0.10)], [(-0.035, -0.02), (0.035, -0.02), (0.035, 0.02), (-0.035, 0.02)], D, STEEL,
                  up=(0, 0, 1))
        # besleme oluğu: kutunun iç üst kenarından çemberin içinden kama kutusunun yanına
        xa = s * 0.32
        sweep(g, [(xa, 0.24, 0.0), (s * 0.27, 0.21, 0.02), (s * 0.20, 0.16, 0.04), (gx + s * 0.055, 0.13, 0.05)],
              [(-0.03, -0.012), (0.03, -0.012), (0.03, 0.012), (-0.03, 0.012)], D, STEEL, up=(0, 0, 1))
        ammo_box(g, s)
    # beşiğin önünde namlu yuvaları (kelepçeli)
    for s in (-1, 1):
        lathe(g, (s * GX, GDY, ZB0 - 0.03), 'z', [(0.0, 0.0), (0.05, 0.0), (0.052, 0.012), (0.052, 0.05), (0.045, 0.06), (0.0, 0.06)],
              D, STEEL, n=16)


# ================================================================ ZU-23-2 namlular (geri teper; recoil) — PITCH'e göre
def zu_barrels(g):
    """İki 2A14 namlusu: kökte kalın, ağza doğru incelen, uçta uzun silindir alev gizleyici; iki köprü levhası (namluları
    birbirine bağlar) ve namlu değiştirme kolları (U)."""
    for s in (-1, 1):
        barrel_23(g, (s * GX, GDY, ZB0), (0, 0, 1), (0, 1, 0), TIPS[0][2] - ZB0, r0=0.036, r1=0.028, fh=(0.28, 0.044, 0.046))
    for zz in (0.87, 1.52):
        boxr(g, -GX + 0.03, GX - 0.03, GDY - 0.022, GDY + 0.022, zz - 0.014, zz + 0.014, D, STEEL, bev=0.004)
        for s in (-1, 1):
            lathe(g, (s * GX, GDY, zz - 0.022), 'z', [(0.0, 0.0), (0.042, 0.0), (0.042, 0.044), (0.0, 0.044)], D, STEEL, n=14)
    with g.lvl(1):
        for s in (-1, 1):
            for (za, zb) in ((0.66, 0.84), (1.26, 1.48)):
                tube(g, [(s * GX, GDY + 0.03, za), (s * (GX + 0.035), GDY + 0.09, za + 0.02), (s * (GX + 0.035), GDY + 0.09, zb - 0.02),
                         (s * GX, GDY + 0.03, zb)], 0.009, D, STEEL, n=6)


def build(g):
    TRACK_LINKS.clear()
    with g.part('base'):
        hull(g)
        npins, pitch, Rp = running_gear(g)
        front(g)
        side_details(g)
        roof(g)
        rear(g)
        zu_platform(g)
    with g.part('yaw'):
        zu_carriage(g)
    with g.part('pitch'):
        zu_cradle(g)
    with g.part('recoil'):
        zu_barrels(g)
    print('PALET bakla', npins, 'adim', round(pitch, 4), 'Rp', round(Rp, 4))
    print('GIZLI YUZ', cull_hidden(g))


def paint(P):
    """Aracın kendi lekeleri (koşucunun eskitmesinden önce): palet (paslı, parlamış dişler, çamur), yürüyüş takımında ve gövdenin
    altında çamur, lastik bandajlar, toz eğimi, arka eğik levhadaki egzoz isi, öbür namlunun isi, yakıt lekesi, elle aşınan
    tutamaklar ve oturaklar, ızgara çubukları, seyrek yağmur akıntıları."""
    import numpy as np
    x, y, z = P.x, P.y, P.z
    cov = P.cover
    C = P.C
    C0 = P.C.copy()
    near = lambda h: np.all(np.abs(C0 - P.lin_hex(h)) < 0.0004, axis=-1)
    base = P.pid == P.PID['base']
    yaw = (P.pid == P.PID['yaw']) | (P.pid == P.PID.get('lp0', -99))
    gun = cov & ((P.pid == P.PID['pitch']) | (P.pid == P.PID['recoil']))
    trk = cov & near(TRACK_C)
    C = track_paint(P, C, near, mud=MUD, dried=0x5E5446, dust=0x7A7262, rust=0x58341F)
    Rt = 0.12 / (2 * math.sin(math.pi / TEETH)) + 0.032
    wheels = []
    for s in (-1, 1):
        wheels += [(s * TXC, zw, YW, RW, 'w') for zw in ZW] + [(s * TXC, ZI, YI, RI + 0.006, 'i'), (s * TXC, ZS, YS, Rt, 's')]
        wheels += [(s * TXC, zr, YRR, RRR + 0.004, 'i') for zr in ZRR]
    C = wheel_paint(P, C, wheels, dust=DUST, mud=MUD, dried=0x6E6452, kd=1.0, km=1.0)
    C = tyre_paint(P, C, near, [w[:4] for w in wheels if abs(w[3] - RW) < 1e-6], dust=DUST, mud=MUD, kd=0.35)
    # toz eğimi (gövdenin ve ZU'nun boyalı yüzleri; aşağı doğru artar)
    gearz = base & (np.abs(np.abs(x) - TXC) < 0.20) & (y < 0.98)
    pb = cov & (base | yaw | gun) & ~trk & ~gearz & (P.cls == PAINT)
    dg = np.clip((1.75 - y) / 1.45, 0, 1) ** 1.3 * (0.55 + 0.45 * P.fbm(x * 2.1 + 5.5, y * 2.1, z * 2.1 + 1.2, 3))
    C = np.where(pb[..., None], P.mix(C, P.lin_hex(DUST) * (0.9 + 0.2 * P.n2)[..., None], 0.34 * dg), C)
    up_ = pb & (P.ny > 0.75)
    cav = np.clip((0.92 - P.AO) / 0.35, 0, 1)
    dt = (0.10 + 0.22 * cav) * (0.6 + 0.4 * P.fbm(x * 3.3 + 2.0, y * 3.3, z * 3.3 + 7.0, 3))
    C = np.where(up_[..., None], P.mix(C, P.lin_hex(DUST) * (0.92 + 0.16 * P.n2)[..., None], dt), C)
    # gövdenin alt yanları, sponson altı, burun, arka, çamurluklar
    low = cov & base & ~trk
    sidep = low & (np.abs(x) > HX - 0.03) & (np.abs(x) < HX + 0.07) & (np.abs(P.nx) > 0.6) & (y < 1.36)
    C = mud_band(P, C, sidep, YSP - 0.02, 1.34, k=0.8, mud=MUD)
    lowside = low & (np.abs(np.abs(x) - HXL) < 0.03) & (y < YSP + 0.01)
    C = mud_band(P, C, lowside, YB, YSP, k=0.9, mud=MUD)
    under = low & (P.ny < -0.5) & (np.abs(x) > HXL - 0.02) & (y > YSP - 0.06) & (y < YSP + 0.02)
    C = mud_band(P, C, under, 0.0, 3.0, k=0.85, mud=MUD)
    nose = low & (z > 2.95) & (y < 1.20) & (np.abs(x) < HX + 0.02)
    C = mud_band(P, C, nose, YB, 1.20, k=0.65, mud=MUD)
    guards = low & (z > 3.0) & (np.abs(x) > 1.06) & (y < 1.08) & (y > 0.68)
    C = mud_band(P, C, guards, 0.70, 1.08, k=0.6, mud=MUD)
    tail = low & (z < ZR + 0.14) & (y < 1.16) & (np.abs(x) < HX + 0.02)
    C = mud_band(P, C, tail, YB, 1.16, k=0.7, mud=MUD)
    flap = low & near(RUBBER_C) & ((z > 3.2) | (z < ZR + 0.02))
    C = mud_band(P, C, flap, 0.68, 1.06, k=0.9, mud=MUD)
    # egzoz isi: arka eğik levhadaki delikli levhalardan yukarı ve yanlara yayılan; yarıklardan hafif
    soot_c = P.lin_hex(0x16130F)
    Mr, _ = plane_frame((ZR, YRB), (ZRT, YR), flip=True)
    for (lx, ly, sc, k_) in ((-0.13, 0.27, 0.34, 1.0), (0.13, 0.27, 0.34, 1.0), (0.92, 0.055, 0.22, 0.55), (-0.92, 0.055, 0.22, 0.55)):
        e = Mr @ Vector((lx, ly, 0.0))
        dx_, dy_, dz_ = x - e.x, y - e.y, z - e.z
        m = base & cov & (z < ZRT + 0.35) & (dy_ > -0.40)
        r_ = np.sqrt(dx_ ** 2 + (np.minimum(dy_, 0) * 1.8 + np.maximum(dy_, 0) * 0.6) ** 2 + (dz_ * 0.6) ** 2)
        st = np.exp(-(r_ / sc) ** 2) * (0.65 + 0.35 * P.fbm(x * 7, y * 7, z * 7, 3)) * k_
        C = np.where(m[..., None], P.mix(C, soot_c, np.clip(st * 1.5, 0, 0.9)), C)
    # öbür namlunun ağız isi (koşucu yalnız TIP'i isler)
    for tp in TIPS[1:]:
        tw = np.array(PITCH) + np.array(tp)
        d2 = np.sqrt((x - tw[0]) ** 2 + (y - tw[1]) ** 2 + (z - tw[2]) ** 2)
        s2 = np.clip(1 - d2 / SOOT, 0, 1) ** 1.5 * gun
        C = P.mix(C, P.lin_hex(0x17150F), (0.85 * s2)[..., None] * np.ones((1, 1, 3), np.float32))
    # kama kutularında yağ: koyu, parlak
    oil = gun & near(D) & (z < PITCH[2] + ZB0 + 0.05)
    if oil.any():
        amt = np.clip((P.fbm(x * 12, y * 12, z * 12, 3) - 0.4) / 0.3, 0, 1) * oil
        C = C * (1 - 0.25 * amt)[..., None]
        P.GL = (P.GL + 0.22 * amt).astype(np.float32)
    # yakıt lekesi (dolum kapağının çevresinde, tavanda)
    dd = np.sqrt((x + 1.00) ** 2 + (z + 0.62) ** 2)
    m = base & cov & (np.abs(y - YR) < 0.05)
    amt = np.clip(1 - dd / 0.28, 0, 1) ** 0.8 * (P.fbm(x * 9, y * 9, z * 9, 3) > 0.42) * m
    C = C * (1 - 0.32 * amt)[..., None]
    P.GL = (P.GL + 0.18 * amt).astype(np.float32)
    # ızgara çubukları ve delikli levhalar: koyu, tozlu
    gr = cov & (near(GRILLE_C) | near(PERF_C))
    if gr.any():
        C = np.where(gr[..., None], P.mix(C * 0.62, P.lin_hex(DUST) * 0.8, 0.25 * P.fbm(x * 20, y * 20, z * 20, 2)[..., None]), C)
    # elle aşınan tutamaklar, kapak kenarları ve oturaklar. Kapakların üstü bütünüyle aşınmaz (bütün yüzde benekler alaca
    # desen gibi duruyordu): kenarında, menteşe ve kilit yanında yontuk, ortada seyrek ayak ve el izi.
    hand = cov & (near(HAND) | near(SEAT_C))
    if hand.any():
        lid = np.zeros(x.shape, bool)
        rim = np.zeros(x.shape, np.float32)
        for (cx, cy, cz, r) in ((0.0, YFD, 2.47, 0.24), (0.62, YFD, 2.50, 0.22), (-0.62, YFD, 2.50, 0.22),
                                (0.0, YR + 0.10, 1.66, 0.20)):
            d = np.sqrt((x - cx) ** 2 + (z - cz) ** 2)
            m = (d < r + 0.006) & (y > cy - 0.005) & (y < cy + 0.05) & (P.ny > 0.8)
            lid |= m
            rim = np.where(m, np.clip((d / r - 0.80) / 0.18, 0, 1), rim)
        for (xa, xb, ya, za, zb) in ((-0.37, 0.37, YR + 0.040, -1.77, -1.25), (0.29, 0.60, YR + 0.016, ZR - 0.005, ZRT),
                                     (-0.60, -0.29, YR + 0.016, ZR - 0.005, ZRT)):
            m = (x > xa - 0.006) & (x < xb + 0.006) & (z > za - 0.006) & (z < zb + 0.006) & (np.abs(y - ya) < 0.006) & (P.ny > 0.8)
            e = np.minimum(np.minimum(x - xa, xb - x), np.minimum(z - za, zb - z))
            lid |= m
            rim = np.where(m, np.clip(1 - e / 0.05, 0, 1), rim)
        lid &= hand
        w = np.clip((P.fbm(x * 30, y * 30, z * 30, 2) - 0.45) / 0.2, 0, 1)
        chip = rim * np.clip((P.fbm(x * 42 + 3.1, y * 42, z * 42 + 8.7, 2) - 0.38) / 0.22, 0, 1)
        scuff = 0.55 * np.clip((P.fbm(x * 24 + 6.3, y * 24, z * 24 + 1.9, 2) - 0.64) / 0.10, 0, 1)
        w = np.where(lid, np.maximum(chip, scuff), w).astype(np.float32)
        k = np.where(lid, 0.45, 0.55)[..., None]
        C = np.where(hand[..., None], P.mix(C * 1.12, P.lin_hex(0x7E8084) * (0.8 + 0.4 * P.hi)[..., None], k * w[..., None]), C)
        P.GL = P.GL + 0.25 * hand * w
    # yağmur izi
    flat = cov & (base | yaw | gun) & ~gr
    C = soften_streaks(P, C, WEAR, keep=0.3, mask=flat)
    C = rain_streaks(P, C, flat & (P.cls == PAINT), k=0.16, wash=0.10, dust=DUST)
    P.C = C
