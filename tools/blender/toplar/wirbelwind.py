# Flakpanzer IV (2 cm Flakvierling 38) "Wirbelwind" (1944-45): ayrıntılı model (2026-12-23). Kaynaklar ve ölçüler
# S/arac/cikti/wirbelwind/plan.md, veriler S/arac/veri/wirbelwind.md.
# Gövde ve yürüyüş takımı ortak modülden (_pz4.py): onarımdan geçmiş Pz IV Ausf. H gövdesi (Zimmerit, dört lastik bandajlı dönüş
# makarası, döküm avara, yatay ana susturucu ve DKW yardımcı motorunun susturucusu, eğik ön levhada 7 ve burunda 10 yedek bakla).
#   - Taret (yaw): üstü açık dokuz köşeli, 16 mm levhalar; iki dilim (alt dilim yukarı doğru açılır, üst dilim kapanır), öndeki iki
#     yüzde namlu yarıkları (16 mm kesit yüzleriyle), köşelerde, kırık çizgisinde ve tabanda kaynak dikişleri, üst yüzlerde branda
#     kancaları, sol ön yüzde çift tutamak (Borden ve prototip fotoğrafları). Taban levhası (dokuz köşe), dönüş halkası, sepet duvarı
#     ve baklava sac taban. İçinde 2 cm Flakvierling 38'in üst kundağı: kaide ve tabla, iki yan çerçeve (muylu yatağı göbekleri,
#     hafifletme delikleri, ön kiriş, arka boru), nişancı oturağı (deri minderli), sağda yükseliş el çarkı, dişli kutusu ve pinyonu,
#     solda yatay dönüş el çarkı ve dişli kutusu (mili tablaya iner), iki ayak tetiği; arka ve yan iç duvarlarda şarjör rafları
#     (beş yüzde ikişer şarjör: kenar demiri, dikmeler, tutma laması).
#   - Beşik (pitch): iki silah çifti; her çiftin iç yanağı, muylu göbeği, ön köprü levhası (ceketler içinden geçer), arka destekler;
#     sağ çiftin yanağında yükseliş dişli yayı; çiftleri birleştiren muylu borusu; ortada yansıtmalı nişangâh (Flakvisier türü,
#     sütunlu), önde halka nişangâh. Her silahta (2 cm Flak 38) kovan: üst gövde borusu bilezikleriyle, alt gövde, dış yanda şarjör
#     yuvası ve mandalı, iç yanda kovan atma ağzı ve saptırıcı, kurma kolu rayı ve kolu, arka kapak; namlu ceketi bilezikleriyle;
#     dış yanda 20'lik şarjör (sol çiftin şarjörleri solda, sağ çiftinki sağda).
#   - Geri tepen kısım (recoil): dört namlu ve altı yarıklı alev gizleyiciler.
# Boya ve işaretler paint kancasında (ortak katmanlar H.Paint ve H.weather_pz4): Dunkelgelb üstüne Olivgrün ve Rotbraun
# (püskürtme kenarlı), Zimmerit kabartması, Balkenkreuz (siyah, beyaz kenarlı; üst gövde yanlarının arkasında ve arka üst
# levhanın solunda), açık taretin içi kamuflajsız, palet çeliği, çamur, toz, egzoz ve namlu isi, el ile aşınmış boya.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from mathutils import Vector, Matrix
from toplar_kit import *
import _pz4 as H

SPEC = H.Spec()            # Ausf. H gövde; varsayılanlar Wirbelwind'in (plan.md)
BOYA = H.DGELB             # RAL 7028 Dunkelgelb (18.2.1943'ten temel renk)
PRIMER = 0x5C3A2E          # RAL 8012 kırmızı-kahve astar
WEAR = 1.0
DUST = 0x9A8A6E            # Orta Avrupa yollarının sıcak, açık toprak tozu (koşucunun toz katmanı; ortak katmanlar H.DUST_C)
MUD = 0x4C3E2E             # balçık (koşucunun dipteki sıçraması)
RUST = 0x6B3B1F
BEVEL = 0.008
SOOT = 0.001               # koşucunun tek namlu isi kapalı: dört namlunun isi paint kancasında (SOOT_R)
SOOT_R = 0.40
LOD_TRIS = (26000, 4600)

PITCH = (0.0, 2.10, 0.28)
GX, GY, MZ = 0.337, 0.14, 1.66    # namlu eksenleri 674 mm yan yana, 280 mm üst üste (TM E9-228 res. 4); namlu ağzı muylunun 1.66 m önünde
TIP = (GX, GY, MZ)
TIPS = [(GX, GY, MZ), (GX, -GY, MZ), (-GX, GY, MZ), (-GX, -GY, MZ)]
ELEV = (-4.0, 90.0)        # +90 (tank-afv.com); alt sınır taretteki yarıkların dibinden (Borden: tabandan ~0,1 m; Flakvierling kendi
                           # lafetinde -10, taretin içinde alt namlular -4,5°'de yarığın dibine değer)
RECOIL = (0.085, 0.085)    # Flakvierling 38: geri tepme 85 mm (TM E9-228 s. n8; tek Flak 38 için de.wiki 53 mm)

IN = H.INT_C               # iç yüzler ve silah düzeni (kamuflajsız)
MAG = 0x232527             # siyah boyalı şarjör
D = 0x2E3133               # koyu çelik
UP, DOWN, FWD, BACK = H.UP, H.DOWN, H.FWD, H.BACK

# ---------------------------------------------------------------- taret ölçüleri (plan.md)
NF = 9
DA = 2 * math.pi / NF
T20 = math.tan(DA / 2)
YB, YK, YR = 1.765, 2.17, 2.70     # duvarın altı, kırık çizgisi, üst kenar
RB, RK, RR = 1.04, 1.22, 0.995     # köşe yarıçapları
INS = 0.0185                       # iç yüzün köşe yarıçapı farkı (16 mm levha, eğik yüz)
SX1, SX2 = 0.285, 0.389            # namlu yarıklarının kenarları (|x|)
SY = 1.86                          # yarıkların yuvarlak dibi (Borden önden: taban levhasından ~0,1 m yukarıda)
SR = (SX2 - SX1) / 2               # dibin yarıçapı
SC = SY + SR                       # düz kenarların başladığı yükseklik
BP0 = 1.74                         # taban levhasının altı (üstü YB)
BPR = 1.06                         # taban levhasının köşe yarıçapı
FLOOR = 1.40                       # sepet tabanı
BASK = 0.79                        # sepet duvarı
PLAT = 1.465                       # üst kundak tablasının üstü


def Rv(y):
    if y <= YK:
        return RB + (RK - RB) * (y - YB) / (YK - YB)
    return RK + (RR - RK) * (y - YK) / (YR - YK)


def vtx(k, y, ins=0.0):
    r = Rv(y) - ins
    a = DA * (k % NF)
    return Vector((r * math.sin(a), y, r * math.cos(a)))


def spt(sx, y, ins=0.0):
    """Öndeki iki yüzde (0: x > 0, 8: x < 0) dünya x'i sx olan nokta."""
    return Vector((sx, y, Rv(y) - ins - abs(sx) * T20))


def slot_x(k):
    return (SX1, SX2) if k == 0 else (-SX2, -SX1)


def face_frame(k, ya, yb, ins=0.0):
    A, B, D_ = vtx(k, ya, ins), vtx(k + 1, ya, ins), vtx(k, yb, ins)
    u = (B - A).normalized()
    v = D_ - A
    v = (v - u * v.dot(u)).normalized()
    return A, u, v


def slot_arc(k, n=8):
    """Yarığın yuvarlak dibi: e2 kenarından (SC'de) en alt noktadan (SY) geçip e1 kenarına (x, y) noktaları."""
    e1, e2 = slot_x(k)
    mid = (e1 + e2) / 2
    return [(mid + SR * math.cos(-math.pi * i / n), SC + SR * math.sin(-math.pi * i / n)) for i in range(n + 1)]


def wall_loops(k, ya, yb, ins):
    """Yüz k'nın ya..yb dilimi: yarıksız tek çokgen, ya da yarıkla çentilmiş çokgen(ler) (3B noktalar, yüz boyunca sırayla)."""
    A, B, C, D_ = vtx(k, ya, ins), vtx(k + 1, ya, ins), vtx(k + 1, yb, ins), vtx(k, yb, ins)
    if k not in (0, 8) or yb <= SY:
        return [[A, B, C, D_]]
    e1, e2 = slot_x(k)
    if ya >= SC:
        return [[A, spt(e1, ya, ins), spt(e1, yb, ins), D_], [spt(e2, ya, ins), B, C, spt(e2, yb, ins)]]
    return [[A, B, C, spt(e2, yb, ins)] + [spt(px, py, ins) for (px, py) in slot_arc(k)] + [spt(e1, yb, ins), D_]]


def wall_surface(g, ins, flip, col):
    for k in range(NF):
        for (ya, yb) in ((YB, YK), (YK, YR)):
            o, u, v = face_frame(k, ya, yb, ins)
            M = H.plane_M(o, u, v)
            for lp in wall_loops(k, ya, yb, ins):
                H.flat(g, [[((p - o).dot(u), (p - o).dot(v)) for p in lp]], M, flip, col, PAINT)


def turret(g):
    # Dış yüzler (kamuflajlı) ve iç astar (kamuflajsız): 16 mm levhanın iki yüzü ayrı adalar (aa76 dersi)
    wall_surface(g, 0.0, False, None)
    wall_surface(g, INS, True, IN)
    # Namlu yarıklarının kesit yüzleri ve dipleri
    for k in (0, 8):
        e1, e2 = slot_x(k)
        for (ya, yb) in ((SC, YK), (YK, YR)):
            for (ex, sd) in ((e1, 1), (e2, -1)):
                H.face(g, [spt(ex, ya), spt(ex, yb), spt(ex, yb, INS), spt(ex, ya, INS)], (sd, 0, 0))
        arc = slot_arc(k)
        mid = (e1 + e2) / 2
        for (p0, p1) in zip(arc, arc[1:]):
            out = (mid - (p0[0] + p1[0]) / 2, SC - (p0[1] + p1[1]) / 2, 0.0)
            H.face(g, [spt(*p0), spt(*p1), spt(*p1, INS), spt(*p0, INS)], out)
    # Üst kenar
    for k in range(NF):
        if k in (0, 8):
            e1, e2 = slot_x(k)
            segs = [(vtx(k, YR), spt(e1, YR), spt(e1, YR, INS), vtx(k, YR, INS)),
                    (spt(e2, YR), vtx(k + 1, YR), vtx(k + 1, YR, INS), spt(e2, YR, INS))]
        else:
            segs = [(vtx(k, YR), vtx(k + 1, YR), vtx(k + 1, YR, INS), vtx(k, YR, INS))]
        for q in segs:
            H.face(g, list(q), UP)
    turret_welds(g)
    # Taban levhası (dokuz köşe, ortası sepet açıklığı) ve altında dönüş halkası
    # Üst ve alt yüz dokuz dilim (delikli tek yüz UV'de ortası boş ada oluyordu), dış kenar yüzleri
    non = [(BPR * math.sin(DA * k), BPR * math.cos(DA * k)) for k in range(NF)]
    for (yy, fl) in ((YB, False), (BP0, True)):
        Mp = Matrix(((1, 0, 0, 0), (0, 0, 1, yy), (0, 1, 0, 0), (0, 0, 0, 1)))
        H.ring_flat(g, non, BASK, Mp, fl, None, PAINT, n=54, sectors=NF, a0=math.pi / 2)
    for k in range(NF):
        (x0, z0), (x1, z1) = non[k], non[(k + 1) % NF]
        H.face(g, [(x0, BP0, z0), (x1, BP0, z1), (x1, YB, z1), (x0, YB, z0)], (x0 + x1, 0, z0 + z1))
    H.lathe_s(H.Drop(g, UP, DOWN), (0, 0, 0), 'y', [(0.83, 1.70), (0.92, 1.70), (0.92, BP0), (0.83, BP0)], 'prof', None, PAINT, n=56,
              sectors=8, closed=True)
    # Sepet duvarı (içe bakar; taban levhasının iç kenarına dek) ve baklava sac taban
    H.lathe_o(g, (0, 0, 0), 'y', [(BASK, FLOOR), (BASK, YB)], 'rad-', IN, PAINT, n=54)
    H.lathe_o(g, (0, FLOOR, 0), 'y', [(BASK, 0.0), (0.0, 0.0)], 'ax+', IN, PAINT, n=54, pat=P_TREAD)
    hooks(g)
    front_bracket(g)


def turret_welds(g):
    """Köşe, kırık ve taban kaynak dikişleri (Borden'daki ayrı taret: kalın, düzensiz boncuklar)."""
    for k in range(NF):
        pts = []
        for yy in (YB + 0.006, YK, YR - 0.004):
            p = vtx(k, yy)
            n = Vector((p.x, 0.0, p.z)).normalized()
            pts.append(tuple(p + n * 0.0015))
        H.weld(g, pts, r=0.0075)
    for k in range(NF):
        A, B = vtx(k, YK), vtx(k + 1, YK)
        if k in (0, 8):
            e1, e2 = slot_x(k)
            runs = [(A, spt(e1 - 0.006, YK)), (spt(e2 + 0.006, YK), B)]
        else:
            runs = [(A, B)]
        for (p, q) in runs:
            H.weld(g, [tuple(p), tuple(q)], r=0.007)
    for k in range(NF):
        A, B = vtx(k, YB), vtx(k + 1, YB)
        nA = Vector((A.x, 0.0, A.z)).normalized()
        nB = Vector((B.x, 0.0, B.z)).normalized()
        H.weld(g, [tuple(A + nA * 0.004 + Vector((0, 0.004, 0))), tuple(B + nB * 0.004 + Vector((0, 0.004, 0)))], r=0.008)


def upper_frame(k, y):
    """Üst dilimde yüz k'nın ortasında (y yüksekliğinde) yüze oturan çerçeve: a yüz boyunca, b yukarı, c dışa."""
    A, B = vtx(k, y), vtx(k + 1, y)
    u = (B - A).normalized()
    v = vtx(k, YR) - vtx(k, YK)
    v = (v - u * v.dot(u)).normalized()
    return (A + B) / 2, u, v


def hooks(g):
    """Branda kancaları: üst yüzlerin ortasında, kaynaklı taban levhası ve yana açık bükük çubuk (Borden ayrı taret)."""
    for k in range(1, 8):
        c, u, v = upper_frame(k, 2.44)
        with g.at(H.plane_M(c, u, v)), g.lvl(1):
            box(H.Drop(g, (0, 0, -1)), (0, 0, 0.003), (0.052, 0.026, 0.006))
            tube(g, [(-0.014, 0.0, 0.005), (-0.014, 0.0, 0.024), (0.012, 0.0, 0.024), (0.018, -0.008, 0.021)], 0.0042, None, PAINT, n=6)


def front_bracket(g):
    """Sol ön yüzde (yüz 0, köşe ile yarık arasında) üst üste iki yatay tutamak (Borden B1, prototip fotoğrafı)."""
    c = spt(0.15, 2.44)
    u = (vtx(1, 2.44) - vtx(0, 2.44)).normalized()
    v = vtx(0, YR) - vtx(0, YK)
    v = (v - u * v.dot(u)).normalized()
    with g.at(H.plane_M(c, u, v)), g.lvl(1):
        for b in (-0.035, 0.035):
            cylp(g, (-0.05, b, 0.028), (0.05, b, 0.028), 0.0075, n=8)
            for a in (-0.05, 0.05):
                box(H.Drop(g, (0, 0, -1)), (a, b, 0.016), (0.012, 0.018, 0.032))


# ================================================================ üst kundak (yaw)
FR = [(-0.38, PLAT), (0.52, PLAT), (0.50, 1.60), (0.42, 2.00), (0.37, 2.16), (0.33, 2.20), (0.23, 2.20), (0.12, 2.12), (-0.20, 1.98),
      (-0.33, 1.78), (-0.38, 1.62)]
FX0, FX1 = 0.200, 0.216            # yan çerçevelerin iç ve dış yüzü (|x|)
TY, TZ = PITCH[1], PITCH[2]


def mount(g):
    # Kaide: tabana cıvatalı flanşlı halka, üstünde tabla (baklava sac)
    H.lathe_o(H.Drop(g, DOWN), (0, FLOOR, 0), 'y', [(0.26, 0.0), (0.40, 0.0), (0.40, 0.018), (0.31, 0.03), (0.29, PLAT - 0.02 - FLOOR),
                                                     (0.26, PLAT - 0.02 - FLOOR)], 'auto', IN, PAINT, n=40, closed=True)
    H.nut_ring(g, (0, FLOOR + 0.018, 0), (0, 1, 0), 0.36, 12, 0.016, col=IN)
    plate(H.Drop(g, DOWN), rrect(-0.26, -0.62, 0.26, 0.58, 0.05), [], PLAT - 0.02, PLAT, 'xz', IN, pat=P_TREAD)
    with g.lvl(2):
        for (xx, zz) in ((-0.22, -0.58), (0.22, -0.58), (-0.22, 0.54), (0.22, 0.54), (-0.22, -0.02), (0.22, -0.02)):
            H.nut(g, (xx, PLAT, zz), UP, 0.016, col=IN)
    for s in (1, -1):
        side_frame(g, s)
    # Ön kiriş (iki çerçeveyi altta bağlar) ve arka boru
    box(H.Drop(g, DOWN), (0, PLAT + 0.06, 0.47), (2 * FX0, 0.12, 0.06), IN, bev=0.006)
    cylp(g, (-FX0, 1.62, -0.29), (FX0, 1.62, -0.29), 0.022, IN, PAINT, n=12)
    with g.lvl(1):            # uzak görünüşte taretin içi: yalnız çerçeveler ve silahlar
        seat_(g)
        elev_drive(g)
        trav_drive(g)
        pedals(g)


def side_frame(g, s):
    xa, xb = s * FX0, s * FX1
    holes = [list(reversed(circle(TZ, TY, 0.066, 28))), list(reversed(circle(0.16, 1.70, 0.08, 22))),
             list(reversed(circle(-0.15, 1.67, 0.06, 18)))]
    plate(H.Drop(H.Split(g), DOWN), FR, holes, xa, xb, 'zy', IN, bev=0.003)
    # Dış yüzde muylu yatağı göbeği ve somunları
    H.lathe_o(g, (xb, TY, TZ), 'x', [(0.066, 0.0), (0.095, 0.0), (0.095, s * 0.016), (0.066, s * 0.016)], 'auto', IN, PAINT, n=28,
              closed=True)
    H.nut_ring(g, (s * (FX1 + 0.016), TY, TZ), (s, 0, 0), 0.081, 6, 0.012, col=IN)
    # Çerçevenin ön ve arka kenarında bükülmüş flanş (kenar boyunca, levhanın iki yanına taşar)
    with g.lvl(1):
        for i in (1, 2, 8, 9):
            p, q = FR[i], FR[i + 1]
            d = Vector((0, q[1] - p[1], q[0] - p[0]))
            L = d.length
            d.normalize()
            c = Vector((s * (FX0 + FX1) / 2, (p[1] + q[1]) / 2, (p[0] + q[0]) / 2))
            ex = Vector((1, 0, 0))
            M = H.plane_M(c, ex, d)
            with g.at(M):
                box(g, (0, 0, 0), (0.05, L + 0.006, 0.012), IN, bev=0.002)


def seat_(g):
    seat(g, (0, 1.78, -0.47), 0.0, w=0.36, d=0.30, back=0.30, col=IN, post=1.78 - PLAT, cushion=True)


def elev_drive(g):
    """Sağda (−x): yükseliş el çarkı, dişli kutusu (çerçevenin iç yüzünde) ve çerçevenin dışında dişli yaya geçen pinyon."""
    x0 = -FX0
    box(H.Drop(g, (-1, 0, 0)), (x0 + 0.011, 1.90, -0.05), (0.022, 0.16, 0.44), IN, bev=0.008)
    box(g, (x0 + 0.026, 1.90, -0.05), (0.008, 0.12, 0.36), IN, bev=0.003)
    with g.lvl(2):
        for (yy, zz) in ((1.85, -0.22), (1.95, -0.22), (1.85, 0.12), (1.95, 0.12)):
            H.nut(g, (x0 + 0.030, yy, zz), (1, 0, 0), 0.012, col=IN)
    cylp(g, (x0 + 0.03, 1.89, -0.16), (x0 + 0.048, 1.89, -0.16), 0.016, D, STEEL, n=10)
    handwheel(g, (x0 + 0.062, 1.89, -0.16), (1, 0, 0), 0.10, spokes=4, col=IN)
    # Pinyon (çerçevenin dışında, dişli yayın dişlerine geçer)
    pr = 0.035
    pa = math.radians(315.0)
    pc = (TY + 0.233 * math.sin(pa), TZ - 0.233 * math.cos(pa))
    cyl(g, (-0.2285, pc[0], pc[1]), pr - 0.006, 0.015, 'x', D, STEEL, n=14)
    with g.lvl(1):
        for k in range(12):
            a = 2 * math.pi * k / 12
            box(g, (-0.2285, pc[0] + (pr - 0.004) * math.sin(a), pc[1] - (pr - 0.004) * math.cos(a)), (0.015, 0.008, 0.008), D, STEEL,
                M=Rx(-a))
    cyl(g, (-(FX1 + 0.002), pc[0], pc[1]), 0.016, 0.01, 'x', D, STEEL, n=10)


def trav_drive(g):
    """Solda (+x): yatay dönüş el çarkı, dişli kutusu ve tablaya inen mil (taretin dönüş düzenine)."""
    x0 = FX0
    box(H.Drop(g, (1, 0, 0)), (x0 - 0.011, 1.90, -0.09), (0.022, 0.16, 0.30), IN, bev=0.008)
    box(g, (x0 - 0.026, 1.90, -0.09), (0.008, 0.12, 0.22), IN, bev=0.003)
    with g.lvl(2):
        for (yy, zz) in ((1.85, -0.18), (1.95, -0.18), (1.85, 0.0), (1.95, 0.0)):
            H.nut(g, (x0 - 0.030, yy, zz), (-1, 0, 0), 0.012, col=IN)
    cylp(g, (x0 - 0.03, 1.89, -0.16), (x0 - 0.048, 1.89, -0.16), 0.016, D, STEEL, n=10)
    handwheel(g, (x0 - 0.062, 1.89, -0.16), (-1, 0, 0), 0.10, spokes=4, col=IN)
    # Kutunun altından tablaya inen mil, kardan mafsalı ve tabladaki açı dişli kutusu
    cylp(g, (x0 - 0.012, 1.82, 0.0), (x0 - 0.012, PLAT + 0.07, 0.0), 0.014, D, STEEL, n=10)
    with g.lvl(1):
        cyl(g, (x0 - 0.012, 1.70, 0.0), 0.022, 0.03, 'y', D, STEEL, n=10)
    box(g, (x0 - 0.02, PLAT + 0.035, 0.0), (0.06, 0.07, 0.08), IN, bev=0.008)


def pedals(g):
    """İki ayak tetiği (çapraz iki silahı ateşler): tablada mafsal yatakları ve öne eğik basma levhaları."""
    for s in (1, -1):
        with g.lvl(1):
            box(H.Drop(g, DOWN), (s * 0.085, PLAT + 0.015, -0.06), (0.06, 0.03, 0.04), IN, bev=0.004)
            cyl(g, (s * 0.085, PLAT + 0.02, -0.06), 0.008, 0.07, 'x', D, STEEL, n=8)
        box(g, (s * 0.085, PLAT + 0.05, 0.005), (0.075, 0.014, 0.13), IN, bev=0.004, M=Rx(math.radians(-24)), pat=P_TREAD)


# ================================================================ şarjör rafları (yaw)
def mag20(g, M, lvl=None, ribs=True):
    """20 fişeklik yassı şarjör (siyah boyalı, oluklu): yerel x besleme ucundan dışa (0..0.32), z en (±0.115), y kalınlık
    (aa20). Gövdeye değen gizli yüzler silinir (ince kapalı parçalar orta görünüşte çöküp kara yüzlerini gösteriyordu)."""
    with g.at(M):
        box(g, (0.17, 0, 0), (0.30, 0.058, 0.23), MAG, BLACK, bev=0.006, lvl=lvl)
        box(H.Drop(g, (1, 0, 0)), (0.011, 0, 0.0), (0.022, 0.046, 0.21), MAG, BLACK, bev=0.003, lvl=lvl)
        box(H.Drop(g, (-1, 0, 0)), (0.316, 0, 0), (0.012, 0.064, 0.236), MAG, BLACK, bev=0.003, lvl=lvl)
        if ribs:
            with g.lvl(1 if lvl is None else max(1, lvl)):
                for sy in (-1, 1):
                    for k in range(5):
                        box(H.Drop(g, (0, -sy, 0)), (0.17, sy * 0.0305, -0.08 + 0.04 * k), (0.26, 0.004, 0.009), MAG, BLACK)
            with g.lvl(1):
                box(H.Drop(g, (-1, 0, 0)), (0.325, 0, 0), (0.012, 0.02, 0.06), MAG, BLACK, bev=0.002)


# Rafın yerel ekseninde şarjör: uzunluğu yüz boyunca yukarı (b), kalınlığı dışa (c), eni yüz boyunca (a)
MAG_IN_RACK = Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))


def racks(g):
    """Arka ve yan iç duvarlarda (yüz 2..6) şarjör rafları: duvara kaynaklı kenar demiri, üstünde duvara yaslı iki şarjör
    (yüzün alt eni 0.70 m: üçü köşelerde komşu yüzünkilere girerdi), ortada ve iki yanda duvara kaynaklı dikmeler, önlerinde
    dikmelere cıvatalı tutma laması."""
    for k in (2, 3, 4, 5, 6):
        o, u, v = face_frame(k, YB, YK, INS)
        L = (vtx(k + 1, YB, INS) - o).length
        M = H.plane_M(o + u * (L / 2), u, v)
        with g.at(M):
            box(H.Drop(g, (0, 0, 1)), (0, 0.0, -0.034), (L - 0.03, 0.048, 0.068), IN, bev=0.004)
            for j in (-1, 1):
                mag20(g, Tr(j * 0.128, 0.026, -0.032) @ MAG_IN_RACK, lvl=1, ribs=False)   # raftakilerin oluğu dokuda
            with g.lvl(1):
                box(g, (0, 0.235, -0.069), (0.60, 0.026, 0.008), IN, bev=0.002)
                for a in (-0.28, 0.0, 0.28):
                    box(H.Drop(g, (0, 0, 1)), (a, 0.17, -0.036), (0.012, 0.30, 0.07), IN)
            with g.lvl(2):
                for a in (-0.28, 0.0, 0.28):
                    H.nut(g, (a, 0.235, -0.073), (0, 0, -1), 0.011, col=IN)


# ================================================================ beşik ve silahlar (pitch, muyluya göre)
def gun20(g, s, gy):
    """Bir 2 cm Flak 38 (namlu ekseni (s·GX, gy)); s = 1 sol çift (şarjör +x'te, dışta), −1 sağ çift (aynalı)."""
    with g.at(Tr(s * GX, gy, 0.0) @ Sc(s, 1, 1)):
        # Üst gövde borusu: ön (tam) bilezikle, orta (alt gövdenin üstünde kalan yay) bilezikle, arka (tam), arka kapak
        lathe(g, (0, 0, 0), 'z', [(0.0, 0.43), (0.046, 0.43), (0.046, 0.3535), (0.050, 0.3495), (0.050, 0.3305), (0.046, 0.3265),
                                  (0.046, 0.29)], n=20)
        lathe(g, (0, 0, 0), 'z', [(0.046, 0.29), (0.046, -0.29), (0.050, -0.294), (0.050, -0.313), (0.046, -0.317), (0.046, -0.36)], n=12,
              a0=math.radians(-16), a1=math.radians(196))
        lathe(g, (0, 0, 0), 'z', [(0.046, -0.36), (0.046, -0.53)], n=20)
        lathe(g, (0, 0, -0.53), 'z', [(0.046, 0.0), (0.050, -0.006), (0.050, -0.040), (0.044, -0.052), (0.026, -0.060), (0.0, -0.062)], n=20)
        # Alt gövde, şarjör yuvası (dışta), kovan atma ağzı (içte), kurma kolu rayı
        box(g, (0.0025, -0.055, -0.035), (0.125, 0.09, 0.67), bev=0.008)
        box(g, (0.0815, -0.044, 0.13), (0.033, 0.076, 0.26), bev=0.004)
        # kovan atma ağzı: iç yanda sığ çerçeve (beşik yanağına 6 mm kalır) ve koyu açıklık
        box(g, (-0.0675, -0.045, 0.135), (0.015, 0.06, 0.12), D, STEEL, bev=0.003)
        box(H.Drop(g, DOWN), (0, 0.050, -0.03), (0.022, 0.012, 0.62), bev=0.003)
        with g.lvl(1):
            lever(g, (0, 0.046, -0.415), (0, 0.105, -0.455), 0.006, knob=0.013)
            box(g, (0.0815, -0.004, 0.19), (0.02, 0.008, 0.05), D, STEEL)
            box(g, (-0.0752, -0.045, 0.135), (0.0012, 0.036, 0.085), 0x141516, STEEL)
        bolt_line(g, (0.066, -0.025, -0.27), (0.066, -0.025, -0.07), 3, (1, 0, 0), 0.010, col=None, cls=PAINT)
        bolt_line(g, (-0.061, -0.025, -0.27), (-0.061, -0.025, -0.07), 3, (-1, 0, 0), 0.010, col=None, cls=PAINT)
        # Namlu ceketi ve bilezikleri (öndeki bilezik yarıkta: yarığın yarı eni 0.052)
        cyl(g, (0, 0, 0.62), 0.0425, 0.42, 'z', n=20)
        cyl(g, (0, 0, 0.4225), 0.049, 0.025, 'z', n=20, bev=0.003)
        cyl(g, (0, 0, 0.808), 0.046, 0.044, 'z', n=20, bev=0.004)
        with g.lvl(1):
            box(g, (-0.05, 0, 0.77), (0.014, 0.02, 0.04), D, STEEL, bev=0.002)
            cylp(g, (-0.056, 0, 0.77), (-0.075, -0.02, 0.77), 0.005, D, STEEL, n=6)
        mag20(g, Tr(0.08, -0.045, 0.13))


def cradle(g, s):
    xa, xb = s * 0.238, s * 0.254
    plate(H.Split(g), [(-0.42, -0.215), (0.30, -0.215), (0.33, -0.185), (0.33, 0.175), (0.30, 0.205), (-0.36, 0.205), (-0.42, 0.145)], [], xa, xb,
          'zy', bev=0.003)
    cyl(g, (s * 0.2345, 0, 0), 0.058, 0.039, 'x', n=22)
    with g.lvl(2):
        H.nut_ring(g, (xb, 0, 0), (s, 0, 0), 0.075, 6, 0.012, a0=0.3)
    # Ön köprü levhası: iki ceket içinden geçer
    x0, x1 = sorted((s * 0.244, s * 0.428))
    holes = [list(reversed(circle(s * GX, yy, 0.0466, 22))) for yy in (GY, -GY)]
    plate(H.Split(g), rrect(x0, -0.215, x1, 0.205, 0.02), holes, 0.300, 0.318, 'xy', bev=0.002)
    # Arka destekler (yanakla alt gövdeler arasında)
    for yy in (GY, -GY):
        box(g, (s * 0.2645, yy - 0.055, -0.30), (0.021, 0.07, 0.05), bev=0.003)
        with g.lvl(2):
            H.nut(g, (xa, yy - 0.055, -0.30), (-s, 0, 0), 0.012)
    # Sağ çiftin yanağında yükseliş dişli yayı (pinyon çerçevenin dışında, 315°'de)
    if s < 0:
        gear_sector(g, (-0.229, 0, 0), 'x', 0.20, 0.018, math.radians(-62), math.radians(52), 24, 0.012, web=0.105)


def sights(g):
    # Muylu borusu (iki çifti birleştirir, yan çerçevelerin yataklarından geçer)
    cylp(g, (-0.238, 0, 0), (0.238, 0, 0), 0.035, n=20)
    # Yansıtmalı nişangâh: borudan kalkan sütun, gövde, öne eğik yansıtıcı cam ve çerçevesi, lamba kutusu, ayar düğmesi
    cylp(g, (0, 0.03, -0.01), (0, 0.17, -0.06), 0.017, n=12)
    box(g, (0, 0.178, -0.07), (0.075, 0.018, 0.09), bev=0.004)
    box(H.Split(g), (0, 0.228, -0.085), (0.10, 0.08, 0.16), bev=0.012, seg=2)
    # yansıtıcı cam: çerçeve (halka levha), cam ve gövdeden kalkan iki ayak
    with g.at(Tr(0, 0.302, -0.05) @ Rx(math.radians(-48))):
        plate(g, [(-0.043, -0.035), (0.043, -0.035), (0.043, 0.035), (-0.043, 0.035)],
              [[(-0.035, -0.028), (-0.035, 0.028), (0.035, 0.028), (0.035, -0.028)]], -0.003, 0.003, 'xy', BLACK_C, BLACK)
        box(g, (0, 0, 0), (0.072, 0.058, 0.0016), GLASS_C, GLASS)
    for sx in (-1, 1):
        box(g, (sx * 0.046, 0.276, -0.05), (0.006, 0.024, 0.026), BLACK_C, BLACK)
    cyl(g, (0.058, 0.228, -0.11), 0.022, 0.03, 'x', D, STEEL, n=12)
    with g.lvl(1):
        cyl(g, (-0.055, 0.21, -0.06), 0.011, 0.012, 'x', BLACK_C, BLACK, n=10)
        tube(g, [(0.058 + 0.015, 0.228, -0.11), (0.09, 0.20, -0.12), (0.10, 0.06, -0.05), (0.06, 0.03, -0.02)], 0.005, BLACK_C, RUBBER, n=6)
    # Önde halka nişangâh: iki köprü levhasının üst iç köşelerini birleştiren çubuk, dikme, halka
    cylp(g, (-0.244, 0.15, 0.309), (0.244, 0.15, 0.309), 0.011, n=10)
    cylp(g, (0, 0.15, 0.309), (0, 0.225, 0.309), 0.008, n=8)
    ring_sight(g, (0, 0.295, 0.309), 0.07, rings=2, spokes=4, axis='z')


def barrels(g):
    for (tx, ty, tz) in TIPS:
        cylp(g, (tx, ty, 0.79), (tx, ty, 1.52), 0.0235, r2=0.0205, n=16)
        lathe(g, (tx, ty, 1.52), 'z', [(0.0205, 0.0), (0.0245, 0.004), (0.026, 0.012), (0.026, 0.128), (0.0245, 0.136), (0.020, 0.14),
                                       (0.011, 0.14), (0.011, 0.126), (0.0, 0.126)], D, STEEL, n=16)
        with g.lvl(1):
            for k in range(6):
                a = 2 * math.pi * k / 6
                box(g, (tx + 0.0262 * math.cos(a), ty + 0.0262 * math.sin(a), 1.585), (0.003, 0.003, 0.09), 0x1B1C1D, STEEL, M=Rz(a))


def build(g):
    with g.part('base'):
        H.hull(g, SPEC)
    with g.part('yaw'):
        turret(g)
        mount(g)
        racks(g)
    with g.part('pitch'):
        for s in (1, -1):
            cradle(g, s)
            for gy in (GY, -GY):
                gun20(g, s, gy)
        with g.lvl(1):
            sights(g)
    with g.part('recoil'):
        barrels(g)


# ================================================================ boya (paint kancası)
# Kamuflaj: 1944 yazından sonra fabrikada ve birlikte püskürtme tabancasıyla Dunkelgelb üstüne Olivgrün ve Rotbraun lekeler
# (yumuşak, zerrecikli kenar; Metz Aralık 1944 fotoğrafında taret ve gövdede); açık taretin içi ve silah düzeni kamuflajsız
# Dunkelgelb, üst kenardan içe biraz püskürtme taşar. Pusu noktaları (Hinterhalt-Tarnung) Wirbelwind'de belgeli değil: yok.
# Balkenkreuz (1943 sonrası biçim: siyah haç, beyaz kenar şeritleri): üst gövde yanlarının arka ucunda (Metz fotoğrafı, sağ
# yan; sol yan simetrik varsayıldı) ve arka üst levhanın solunda (Compogne, Ocak 1945 fotoğrafı). Zimmerit yalnız gövdede.
CROSSES = [((H.SUP_X, 1.445, -0.38), (1, 0, 0), 0.34), ((-H.SUP_X, 1.445, -0.38), (-1, 0, 0), 0.34),
           ((0.50, 1.432, -2.062), (0, 0.288, -0.958), 0.26)]
# El ve ayakla aşınan yerler (merkez, yarıçap, güç): sürücü ve telsizci kapaklarının tutamağı, iç kenarı ve menteşesi,
# motor kapaklarının tutamakları; taretin tırmanılan arka kenarı ayrıca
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
    # Açık taretin içi: dokuz köşenin o yükseklikteki yüz uzaklığına göre (dış yüzün 6 mm içi)
    th = np.arctan2(x, z)
    mid = (np.floor(th / DA) + 0.5) * DA
    d = x * np.sin(mid) + z * np.cos(mid)
    rv = np.where(y <= YK, RB + (RK - RB) * (y - YB) / (YK - YB), RK + (RR - RK) * (y - YK) / (YR - YK))
    rv = np.clip(rv, RR, RK)
    inside = yaw & (y > BP0 - 0.002) & (y < YR - 0.003) & (d < rv * math.cos(DA / 2) - 0.006)
    interior = inn | (boya & inside)
    # Dış yüzler: kamuflaj, Zimmerit, haçlar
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
    for (c, n, span) in CROSSES:
        Q.cross(hb, c, n, span)
    if len(zi):
        Q.zim_colour(zi, shade, kop_o, kop_n, edge)
    # İç yüzler: düz Dunkelgelb, üst kenardan taşan püskürtme
    ii = np.flatnonzero(interior)
    ki = (Q.s[ii] / np.where(inn[ii], float(Q.lin(H.INT_C).sum()), bsum)).astype(np.float32)
    Q.recolor(ii, ki)
    top = y[ii] > YR - 0.16
    bi = ii[top]
    if len(bi):
        a2, r2, _ = Q.camo(bi, q=q)
        f = (H._ss(YR - 0.16, YR, y[bi]) * 0.55).astype(np.float32)
        Q.paint_camo(bi, ki[top], a2 * f, r2 * f)
    # Taret tabanı ve rafların üstü: ayakkabıyla taşınan toz ve kir, boş kovanların bıraktığı koyu izler
    fi = ii[Q.ny[ii] > 0.7]
    if len(fi):
        fn = Q.nz_(fi, 5.0, (3.0, 1.0, 8.0), 3)
        Q.mixc(fi, Q.lin(H.DUST_C)[None] * (0.85 + 0.3 * Q.hi[fi])[:, None], 0.25 + 0.30 * fn)
        Q.mixc(fi, Q.lin(H.GRIME_C)[None] * np.ones((len(fi), 1), np.float32), 0.10 + 0.25 * Q.nz_(fi, 14.0, (6.0, 2.0, 1.0), 2))
        Q.walkway(fi, 0.9)
    # İç duvarların dibi: toz
    wl = ii[(np.abs(Q.ny[ii]) < 0.4) & (y[ii] < BP0 + 0.25)]
    Q.mixc(wl, Q.lin(H.DUST_C)[None] * np.ones((len(wl), 1), np.float32), 0.35 * H._ss(BP0 + 0.25, BP0, y[wl]))
    # Gövdenin kirlenmesi (palet, çamur, toz, susturucu, egzoz isi, çamurluk üstü)
    H.weather_pz4(Q, SPEC, base)
    # Kapak kenarları ve tutamaklar; taretin arka üst kenarı (yükleyiciler oradan tırmanır)
    pi = np.flatnonzero(base & (Q.cls == PAINT))
    for (c, r, kk) in HANDWEAR:
        Q.handwear(pi, c, r, k=kk)
    ti = np.flatnonzero(yaw & (Q.cls == PAINT) & (y > YR - 0.05))
    for kk in (3, 4, 5):
        a = DA * (kk + 0.5)
        Q.handwear(ti, (RR * math.cos(DA / 2) * math.sin(a), YR, RR * math.cos(DA / 2) * math.cos(a)), 0.26, k=0.9, seed=kk)
    Q.walkway(np.flatnonzero(yaw & (Q.pat == P_TREAD) & (Q.ny > 0.8)), 0.8)
    # Dört namlunun ağzında is (koşucu yalnız TIP'i isliyordu)
    gi = np.flatnonzero(gun)
    for t in TIPS:
        Q.soot(gi, (PITCH[0] + t[0], PITCH[1] + t[1], PITCH[2] + t[2]), SOOT_R, up=1.0, k=0.85)
