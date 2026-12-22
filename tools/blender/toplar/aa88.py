# 8,8 cm Flak 36 (Kreuzlafette 36, kalkanlı): ayrıntılı model, öteki toplara kalite çıtası (2026-12-19).
# Düzen ABD TM E9-369A'dan (1943; Lone Sentry kopyası, şekil 10, 19, 20, 26, 29, 30, 39, 100, 101): muylular üst kundağın arka
# tepesinde (kaidenin ~0,55 m arkasında), yükseliş yayı beşiğin altında muylunun arkasında, iki yaylı denge silindiri kundağın
# önündeki çatallardan beşiğe muylunun arkasından ve altından bağlanır (bağlantı parçaları la/lb), geri getirici namlunun üstünde,
# fren silindiri altında beşiğin içinde; dönüş ve yükseliş el çarkları ile iki izleyici ibreli alıcı sağda, tapa ayar makinesi
# solda önde, kama sağa açılır, doldurma oluğu ve otomatik itici beşiğin sol arkasında, panoramik dürbün yuvası geri getiricinin
# üstünde kaide ekseninde; veri kablosu arka kolun ucundaki 104 iğneli prizden içi boş pivottan üst kundağa.
# Parçalar (oyun ekseni: +x nişancının solu, y yukarı, z namlu):
#   base: artı platform (ortada sekizgen gövde, boyuna kiriş ve katlanır yan kollar, kol uçlarında tesviye krikoları), kaide
#         (konik sütun, dönüş dişlisi, su terazisi, tesviye el çarkları), arka kolda veri prizi ve yerdeki kablo, hazır mermi
#         rafı, hasır sepetler, boş kovanlar, temizleme sırığı
#   yaw: üst kundak (kutu gövde, boynuzlu yan levhalar, muylu yatakları, yükseliş kadranı), denge silindiri çatalları, yükseliş
#        pinyonu ve dişli kutusu, dönüş tahriki, sağda iki el çarkı, iki alıcı, iki koltuk; solda tapa ayar makinesi ve zil;
#        önde priz kutusu; kalkan
#   pitch: beşik (arkada U oluk, önde kovan ve alt kiriş), muylu milleri, geri getirici ve fren silindiri, yükseliş yayı,
#          doldurma oluğu, otomatik itici, kama açma kamı, ateşleme kolu ve yardımcı tetik, sağda doğrudan atış dürbünü,
#          panoramik dürbün
#   recoil: kama bloğu (sağa açılan yatay sürgülü kama, kurma kolu), namlu, miller, kılavuzlar
#   la0/lb0, la1/lb1: denge silindirleri (gövde kundakta döner, kol beşikle gider)
# Namlu: kama arkası muylunun 0,45 m arkasında, ağız 4,69 m önünde (L/56); muylu ekseni yerden 1,90 m.
import random
from toplar_kit import *

# Bu top kitin eski hexnut'uyla (somun +z boyunca, yarı gömük) pişti ve öyle denetlendi: yeniden pişince aynı kalsın
HEXNUT_LEGACY = True

BOYA = 0x4A4F51        # RAL 7021 Dunkelgrau (oyun ışığında bir derece açık; structures.ts GUN_PAINT)
PRIMER = 0x5C3A2E      # kırmızı-kahve astar (RAL 8012)
PITCH = (0.0, 1.90, -0.55)
TIP = (0.0, 0.0, 4.69)
ELEV = (-3.0, 85.0)     # TM E9-369A: yükseliş kadranı -3…+85
BEVEL = 0.01
SOOT = 0.75
LOD_TRIS = (18000, 2800)
D = 0x2E3133           # koyu çelik (mekanizma)
CUP = 0x1E1F20
PROJ = 0x3A3D3F        # mermi gövdesi (boyası belirsiz: koyu çelik, structures.ts gibi)
FUZE = 0xA89A72        # saatli tapa (pirinç-alüminyum)

CEN = 0.6              # orta gövdenin yarı genişliği
ARM_L = 2.9            # kol ucu
FR0, FR1 = 0.36, 0.395  # yanak iç ve dış yüzü
TY, TZ = PITCH[1], PITCH[2]


def lerp(a, b, t):
    return a + (b - a) * t


def ellipse(cz, cy, rz, ry, n=24):
    return [(cz + rz * math.cos(2 * math.pi * k / n), cy + ry * math.sin(2 * math.pi * k / n)) for k in range(n)]


def edge_band(g, pts, xa, xb, t, lvl=1):
    """Levha kenarının kıvrık flanşı: (z, y) çizgisi boyunca x'te xa..xb."""
    for (za, ya), (zb, yb) in zip(pts[:-1], pts[1:]):
        L = math.hypot(zb - za, yb - ya)
        if L < 1e-4:
            continue
        phi = math.atan2(yb - ya, zb - za)
        box(g, ((xa + xb) / 2, (ya + yb) / 2, (za + zb) / 2), (abs(xb - xa), t, L + t), M=Rx(-phi), bev=0.003, lvl=lvl)


def build(g):
    base(g)
    yaw(g)
    pitch(g)
    recoil(g)


# ================================================================ taban (artı platform)
def jack88(g, zj):
    """Kol ucunda tesviye krikosu: kaburgalı döküm tabla, mafsal, dişli mil, gövde kovanı, yatay el çarkı."""
    with g.at(Tr(0, 0, zj)):
        lathe(g, (0, 0, 0), 'y', [(0.0, 0.0), (0.245, 0.0), (0.245, 0.022), (0.226, 0.034), (0.085, 0.062), (0.068, 0.086), (0.0, 0.086)], n=40)
        with g.lvl(1):
            for i in range(8):
                a = 2 * math.pi * i / 8 + math.pi / 8
                with g.at(Ry(a)):
                    hexa(g, [(-0.007, 0.03, 0.075), (0.007, 0.03, 0.075), (0.007, 0.082, 0.075), (-0.007, 0.082, 0.075),
                             (-0.007, 0.03, 0.222), (0.007, 0.03, 0.222), (0.007, 0.038, 0.222), (-0.007, 0.038, 0.222)])
        sphere(g, (0, 0.1, 0), 0.05, STEEL_C, STEEL, n=16, m=8)
        cyl(g, (0, 0.13, 0), 0.034, 0.07, 'y', BRIGHT_C, BRIGHT, n=14, pat=P_THREAD)
        lathe(g, (0, 0, 0), 'y', [(0.0, 0.16), (0.125, 0.16), (0.125, 0.182), (0.088, 0.19), (0.088, 0.42), (0.076, 0.43), (0.076, 0.46), (0.0, 0.46)], n=28)
        cyl(g, (0, 0.5, 0), 0.03, 0.08, 'y', BRIGHT_C, BRIGHT, n=12, pat=P_THREAD)
        with g.lvl(1):
            handwheel(g, (0, 0.555, 0), (0, 1, 0), 0.115, spokes=3, rim=0.011)
        with g.lvl(2):
            for k in range(6):
                a = math.pi / 6 + k * math.pi / 3
                hexnut(g, (0.107 * math.cos(a), 0.182, 0.107 * math.sin(a)), (0, 1, 0), 0.016, washer=False)
            grease(g, (0.088, 0.33, 0.0), (1, 0, 0))


def arm(g, k):
    """Kollardan biri (yerel +z dışa): kutu kiriş, üst ve alt başlık levhaları, berkitme kaburgaları, perçinler, krikolar ve
    kol ucuna göre kulak, çeki halkası, menteşe, tutamak."""
    side = k % 2 == 1
    z0, z1 = CEN - 0.03, ARM_L - 0.06
    w0, w1, b0, b1, t0, t1 = 0.42, 0.30, 0.09, 0.13, 0.385, 0.30

    def at(z):
        t = (z - z0) / (z1 - z0)
        return lerp(w0, w1, t), lerp(b0, b1, t), lerp(t0, t1, t)

    hexa(g, [(-w0 / 2, b0, z0), (w0 / 2, b0, z0), (w0 / 2, t0, z0), (-w0 / 2, t0, z0),
             (-w1 / 2, b1, z1), (w1 / 2, b1, z1), (w1 / 2, t1, z1), (-w1 / 2, t1, z1)], bev=0.008)

    def flange(za, zb, top, pat=None):
        wa, ba, ta = at(za)
        wb, bb, tb = at(zb)
        ya, yb = (ta, tb) if top else (ba - 0.014, bb - 0.014)
        wa += 0.05
        wb += 0.05
        hexa(g, [(-wa / 2, ya, za), (wa / 2, ya, za), (wa / 2, ya + 0.016, za), (-wa / 2, ya + 0.016, za),
                 (-wb / 2, yb, zb), (wb / 2, yb, zb), (wb / 2, yb + 0.016, zb), (-wb / 2, yb + 0.016, zb)], bev=0.004, pat=pat)

    zm = z0 + 1.0
    flange(z0, zm, True, P_TREAD)
    flange(zm, z1 + 0.02, True)
    flange(z0, z1 + 0.02, False)
    # Berkitme kaburgaları ve perçin sıraları
    with g.lvl(1):
        zr = z0 + 0.42
        while zr < z1 - 0.25:
            w, b_, t_ = at(zr)
            for sx in (-1, 1):
                box(g, (sx * (w / 2 + 0.009), (b_ + t_) / 2, zr), (0.018, t_ - b_ - 0.01, 0.012), bev=0.002)
            zr += 0.46
    with g.lvl(2):
        zr = z0 + 0.05
        while zr < z1 - 0.02:
            w, b_, t_ = at(zr)
            for sx in (-1, 1):
                rivet(g, (sx * (w / 2 + 0.012), t_ + 0.016, zr), (0, 1, 0), 0.0075)
            zr += 0.095
    jack88(g, ARM_L - 0.02)
    w, b_, t_ = at(z1)
    if side:
        # Katlanır yan kol: kökte menteşe ve kilit pimi, uçta tutamak
        hinge(g, (0, 0.395, CEN + 0.01), (1, 0, 0), 0.05, 0.46, knuckles=5)
        with g.lvl(2):
            pin_chain(g, (0.209, 0.3, CEN + 0.1), (1, 0, 0))
        with g.lvl(1):
            zh = ARM_L - 0.62
            wh, bh, th = at(zh)
            tube(g, [(-0.11, th + 0.016, zh), (-0.11, th + 0.085, zh + 0.02), (0.11, th + 0.085, zh + 0.02), (0.11, th + 0.016, zh)], 0.012, STEEL_C, STEEL, n=8)
    else:
        # Boyuna kiriş: römork (Sonderanhänger) bağlantı kulakları ve pimi
        with g.lvl(1):
            for sx in (-1, 1):
                box(g, (sx * 0.172, 0.27, ARM_L - 0.38), (0.028, 0.24, 0.3), bev=0.006)
            cyl(g, (0, 0.3, ARM_L - 0.38), 0.03, 0.44, 'x', BRIGHT_C, BRIGHT, n=12)
            for sx in (-1, 1):
                cyl(g, (sx * 0.222, 0.3, ARM_L - 0.38), 0.042, 0.016, 'x', STEEL_C, STEEL, n=12)
        with g.lvl(2):
            pin_chain(g, (0.23, 0.3, ARM_L - 0.38), (1, 0, 0))
        if k == 2:
            # Katlanmış yürüyüş kilidi (namlu dayanağı): iki bacak, çapraz çubuk, lastik yastıklı eyer
            with g.lvl(1):
                zb0, zb1 = z0 + 0.5, z0 + 1.6
                ya = at(zb0)[2] + 0.05
                yb = at(zb1)[2] + 0.05
                for sx in (-1, 1):
                    cylp(g, (sx * 0.13, yb, zb1), (sx * 0.05, ya, zb0), 0.02, None, PAINT, n=10)
                    box(g, (sx * 0.13, yb - 0.02, zb1 + 0.02), (0.03, 0.06, 0.08), bev=0.006)
                cylp(g, (-0.1, lerp(ya, yb, 0.6), lerp(zb0, zb1, 0.6)), (0.1, lerp(ya, yb, 0.6), lerp(zb0, zb1, 0.6)), 0.014, None, PAINT, n=8)
                box(g, (0, ya + 0.012, zb0 - 0.04), (0.2, 0.05, 0.09), bev=0.012)
                box(g, (0, ya + 0.045, zb0 - 0.04), (0.16, 0.018, 0.07), RUBBER_C, RUBBER, bev=0.005)
                hinge(g, (0, yb - 0.01, zb1 + 0.02), (1, 0, 0), 0.022, 0.3, knuckles=3)


KORB = 0x9C8554        # hasır
KORB_L, KORB_W, KORB_H = 1.0, 0.4, 0.15


def korb(g, c, ry, open_=False):
    """Üç fişeklik hasır sepet (8,8 cm Flak fişekleri böyle taşınırdı): örgü gövde, kapak, iki deri kayış, uçlarda ip
    tutamak. open_: kapak yanda ters yatar, içinde üç fişek."""
    L, W, H, t = KORB_L, KORB_W, KORB_H, 0.018
    with g.at(Tr(*c) @ Ry(ry)):
        if open_:
            box(g, (0, t / 2, 0), (L, t, W), KORB, ROPE, bev=0.006, pat=P_WEAVE)
            for sz in (-1, 1):
                box(g, (0, H / 2, sz * (W / 2 - t / 2)), (L, H, t), KORB, ROPE, bev=0.006, pat=P_WEAVE)
            for sx in (-1, 1):
                box(g, (sx * (L / 2 - t / 2), H / 2, 0), (t, H, W - 2 * t), KORB, ROPE, bev=0.006, pat=P_WEAVE)
            for i in range(3):
                shell(g, (-0.47, t + 0.054, (i - 1) * 0.115), (1, 0, 0), 88, 0.571, 0.36, PROJ, neck=0.12, fuze_col=FUZE, n=18, lvl=1)
            with g.at(Tr(0.02, 0, -W - 0.06) @ Ry(0.06)):
                box(g, (0, 0.022, 0), (L + 0.01, 0.044, W + 0.01), KORB, ROPE, bev=0.01, pat=P_WEAVE, lvl=1)
        else:
            box(g, (0, (H - 0.035) / 2, 0), (L, H - 0.035, W), KORB, ROPE, bev=0.012, seg=2, pat=P_WEAVE)
            box(g, (0, H - 0.02, 0), (L + 0.012, 0.042, W + 0.012), KORB, ROPE, bev=0.012, seg=2, pat=P_WEAVE)
            with g.lvl(1):
                for sx in (-1, 1):
                    # Deri kayış ve tokası
                    box(g, (sx * 0.3, H / 2 + 0.002, 0), (0.035, H + 0.01, W + 0.014), LEATHER_C, LEATHER, bev=0.003)
                    box(g, (sx * 0.3, H + 0.004, 0), (0.04, 0.008, W + 0.016), LEATHER_C, LEATHER, bev=0.002)
                    box(g, (sx * 0.3, H * 0.6, W / 2 + 0.012), (0.045, 0.035, 0.006), BRIGHT_C, BRIGHT, bev=0.001, lvl=2)
                    # İp tutamak
                    tube(g, [(sx * (L / 2 + 0.004), H * 0.62, -0.07), (sx * (L / 2 + 0.035), H * 0.5, -0.04), (sx * (L / 2 + 0.035), H * 0.5, 0.04),
                             (sx * (L / 2 + 0.004), H * 0.62, 0.07)], 0.009, ROPE_C, ROPE, n=6, lvl=2)


def spent(g, p, yaw_, tilt=0.0):
    """Atılmış boş kovan (88 × 571 R): yan yatmış, ağzı açık."""
    with g.at(Tr(p[0], 0.056, p[1]) @ Ry(yaw_) @ Rx(0.017 + tilt)):
        prof = [(0.0, 0.0), (0.056, 0.0), (0.056, 0.01), (0.0495, 0.014), (0.0495, 0.02), (0.0485, 0.44), (0.0462, 0.5), (0.0461, 0.571),
                (0.0441, 0.571), (0.0442, 0.5), (0.0465, 0.44), (0.0475, 0.04), (0.0, 0.04)]
        lathe(g, (0, 0, 0), 'z', prof, BRASS_C, BRASS, n=18)
        cyl(g, (0, 0, -0.001), 0.012, 0.003, 'z', COPPER_C, COPPER, n=10, lvl=2)


def base(g):
    with g.part('base'):
        R8 = CEN / math.cos(math.pi / 8)
        octo = [(R8 * math.cos(math.pi / 8 + k * math.pi / 4), R8 * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)]
        plate(g, octo, [], 0.08, 0.40, 'xz', bev=0.012)
        plate(g, [(p[0] * 1.03, p[1] * 1.03) for p in octo], [], 0.40, 0.425, 'xz', bev=0.005)
        prism(g, [(p[0] * 1.03, p[1] * 1.03) for p in octo], 0.064, 0.084, 'xz', bev=0.004)
        pedestal(g)
        # Köşegen yüzler: önde iki tesviye el çarkı (kaidenin altındaki mafsalı çevirir), arkada muayene kapakları, künye
        for k in range(4):
            a = math.pi / 4 + k * math.pi / 2
            nrm = (math.cos(a), 0.0, math.sin(a))
            c = (CEN * math.cos(a), 0.24, CEN * math.sin(a))
            with g.at(basis(c, nrm, (0, 1, 0))):
                if k in (0, 1):
                    cyl(g, (0, 0, 0.03), 0.07, 0.06, 'z', bev=0.01)
                    cyl(g, (0, 0, 0.075), 0.03, 0.05, 'z', BRIGHT_C, BRIGHT, n=12)
                    with g.lvl(1):
                        handwheel(g, (0, 0, 0.115), (0, 0, 1), 0.105, spokes=3, rim=0.011)
                    with g.lvl(2):
                        for j in range(4):
                            aa = math.pi / 4 + j * math.pi / 2
                            hexnut(g, (0.052 * math.cos(aa), 0.052 * math.sin(aa), 0.06), (0, 0, 1), 0.012, washer=False)
                else:
                    box(g, (0, 0, 0.006), (0.3, 0.18, 0.012), bev=0.003, lvl=1)
                    with g.lvl(2):
                        for sx in (-1, 1):
                            for sy in (-1, 1):
                                hexnut(g, (sx * 0.125, sy * 0.068, 0.012), (0, 0, 1), 0.018, washer=False)
                    if k == 3:
                        tag(g, (0, 0.0, 0.0125), (0, 0, 1), (0, 1, 0), 0.13, 0.07)
        for k in range(4):
            with g.at(Ry(k * math.pi / 2)):
                arm(g, k)
        # Su terazileri (kol köklerinde)
        with g.lvl(2):
            for k in (0, 1):
                with g.at(Ry(k * math.pi / 2)):
                    box(g, (0.13, 0.395, CEN + 0.32), (0.035, 0.03, 0.13), BRASS_C, BRASS, bev=0.006)
                    box(g, (0.13, 0.411, CEN + 0.32), (0.016, 0.004, 0.08), 0x5A8A4A, GLASS)
        # Veri prizi (104 iğne) arka kolun ucunda, sol yanda: kutu, kapaklı yuva, takılı fiş; kablo yerde komuta aletine
        # uzaklaşır; içteki kablo kol boyunca kaideye
        zr = -(ARM_L - 0.68)
        xs = 0.166
        with g.at(Tr(xs, 0.235, zr)):
            box(g, (0.07, 0.0, 0.0), (0.14, 0.15, 0.18), D, STEEL, bev=0.012)
            box(g, (0.004, 0.0, 0.0), (0.008, 0.2, 0.24), bev=0.003)
            cyl(g, (0.155, 0.0, 0.0), 0.055, 0.03, 'x', D, STEEL, n=20, bev=0.004)
            with g.lvl(1):
                cylp(g, (0.17, 0.0, 0.0), (0.25, 0.0, 0.0), 0.048, BLACK_C, RUBBER, n=18)
                lathe(g, (0, 0, 0), 'x', [(0.048, 0.25), (0.036, 0.29), (0.026, 0.31), (0.026, 0.33), (0.0, 0.33)], BLACK_C, RUBBER, n=14)
                hinge(g, (0.17, 0.062, 0.0), (0, 0, 1), 0.007, 0.07, knuckles=2)
                box(g, (0.19, 0.1, 0.0), (0.008, 0.075, 0.11), D, STEEL, bev=0.002, M=Rz(0.5))
            with g.lvl(2):
                for sz in (-1, 1):
                    for sy in (-1, 1):
                        hexnut(g, (0.008, sy * 0.085, sz * 0.105), (1, 0, 0), 0.012, washer=False)
                tag(g, (0.07, 0.076, 0.0), (0, 1, 0), (1, 0, 0), 0.09, 0.05)
        with g.lvl(1):
            tube(g, [(xs + 0.33, 0.235, zr), (xs + 0.42, 0.16, zr - 0.05), (xs + 0.5, 0.03, zr - 0.2), (xs + 0.62, 0.026, zr - 0.7),
                     (xs + 0.7, 0.026, zr - 1.4), (xs + 1.0, 0.026, zr - 2.1), (xs + 1.5, 0.026, zr - 2.6)], 0.026, BLACK_C, RUBBER, n=10)
            tube(g, [(xs + 0.02, 0.28, zr + 0.1), (0.2, 0.3, zr + 0.5), (0.215, 0.3, -1.0), (0.24, 0.33, -0.80), (0.29, 0.43, -0.66), (0.30, 0.455, -0.54)],
                 0.016, BLACK_C, RUBBER, n=8)
        with g.lvl(2):
            for zc in (zr + 0.6, -1.3):
                box(g, (0.205, 0.3, zc), (0.03, 0.05, 0.035), STEEL_C, STEEL, bev=0.002)
        # Hazır mermi rafı (gövdeye bakar): taban tahtası, ön çentikli çıta, arka dayanak, altı fişek
        cx, cz = 1.85, -1.75
        with g.at(Tr(cx, 0, cz) @ Ry(math.atan2(-cx, -cz))):
            box(g, (0, 0.025, 0), (1.04, 0.05, 0.3), WOOD_C, WOOD, bev=0.006, pat=P_PLANK)
            box(g, (0, 0.075, 0.1), (1.04, 0.05, 0.05), WOOD_C, WOOD, bev=0.006)
            for sx in (-1, 1):
                box(g, (sx * 0.5, 0.36, -0.18), (0.05, 0.62, 0.05), WOOD_C, WOOD, bev=0.006)
                box(g, (sx * 0.5, 0.2, -0.04), (0.04, 0.04, 0.3), WOOD_C, WOOD, bev=0.004, M=Rx(-0.6))
            box(g, (0, 0.62, -0.18), (1.06, 0.05, 0.06), WOOD_C, WOOD, bev=0.006)
            with g.lvl(2):
                for sx in (-1, 1):
                    for yy in (0.08, 0.62):
                        hexnut(g, (sx * 0.5, yy, -0.15), (0, 0, 1), 0.014, washer=False)
            lean = math.radians(12)
            for i in range(6):
                shell(g, (-0.4 + i * 0.16, 0.05, 0.02), (0, math.cos(lean), -math.sin(lean)), 88, 0.571, 0.36, PROJ, neck=0.12, fuze_col=FUZE,
                      n=20, lvl=0 if i % 2 == 0 else 1)
        # Üçlü hasır mermi sepetleri: iki kapalı (üst üste) ve kapağı yanında açık sepet, içinde üç fişek
        korb(g, (-1.78, 0.0, -2.0), 0.55)
        korb(g, (-1.76, KORB_H + 0.002, -1.97), 0.47)
        korb(g, (-2.1, 0.0, -1.05), -0.28, open_=True)
        # Boş kovanlar: arkada ve yanlarda saçılmış
        rnd = random.Random(88)
        placed = 0
        tries = 0
        while placed < 15 and tries < 500:
            tries += 1
            a = rnd.uniform(0.55 * math.pi, 1.45 * math.pi)
            r = rnd.uniform(1.25, 3.3)
            px, pz = r * math.sin(a), r * math.cos(a)
            if abs(px) < 0.42 or abs(pz) < 0.42:
                continue
            if math.hypot(px - cx, pz - cz) < 0.85 or math.hypot(px + 1.78, pz + 2.0) < 0.85 or math.hypot(px + 2.1, pz + 1.05) < 0.8:
                continue
            with g.lvl(1):
                spent(g, (px, pz), rnd.uniform(0, 2 * math.pi), rnd.uniform(-0.05, 0.05))
            placed += 1
        # Namlu temizleme sırığı: ahşap sap, fırça başı, T tutamak
        with g.lvl(1):
            cylp(g, (-2.35, 0.024, 0.45), (-2.35, 0.024, 2.9), 0.02, WOOD_C, WOOD, n=10)
            cylp(g, (-2.35, 0.05, 2.88), (-2.35, 0.05, 3.15), 0.05, 0x3A3026, CANVAS, n=14)
            cylp(g, (-2.45, 0.024, 0.45), (-2.25, 0.024, 0.45), 0.018, WOOD_C, WOOD, n=8)
        g.oil.append(((0.3, 0.9, 0.0), 0.22))
        g.oil.append(((-0.3, 0.9, 0.0), 0.22))


# ================================================================ kaide (artı platformun ortasında)
def pedestal(g):
    """Kaide (TM şekil 18): flanşla gövdeye cıvatalı konik sütun, kaynaklı kaburgalar, üstte dışa dişli dönüş çemberi ve
    rulman bileziği; sütunda dairesel su terazisi, dipte veri kablosunun rakoru."""
    lathe(g, (0, 0, 0), 'y', [(0.30, 0.425), (0.465, 0.425), (0.465, 0.45), (0.30, 0.45)], n=48, closed=True)
    with g.lvl(2):
        bolt_ring(g, (0, 0.45, 0), 'y', 0.43, 16, 0.02, a0=math.pi / 16)
    lathe(g, (0, 0, 0), 'y', [(0.36, 0.45), (0.355, 0.47), (0.275, 0.85), (0.29, 0.86), (0.29, 0.88), (0.0, 0.88)], n=48)
    with g.lvl(1):
        torus(g, (0, 0.456, 0), 'y', 0.36, 0.01, n=48, m=6, pat=P_WELD)
        for k in range(8):
            with g.at(Ry((k + 0.5) * math.pi / 4)):
                plate(g, [(0.345, 0.45), (0.455, 0.45), (0.455, 0.474), (0.30, 0.70)], [], -0.009, 0.009, 'zy', bev=0.003)
    # Dönüş çemberi (dişler dışa; üst kundağın pinyonu çevresinde döner) ve alt rulman bileziği
    gear_ring(g, (0, 0.905, 0), 'y', 0.33, 0.05, 72, 0.014, inner=0.24)
    lathe(g, (0, 0, 0), 'y', [(0.25, 0.93), (0.335, 0.93), (0.335, 0.94), (0.25, 0.94)], STEEL_C, STEEL, n=48, closed=True)
    # Dairesel su terazisi (sol önde, sütuna kaynaklı dirsekte)
    with g.lvl(1):
        with g.at(Ry(math.pi / 4)):
            box(g, (0, 0.712, 0.325), (0.075, 0.016, 0.075), bev=0.004)
            box(g, (0, 0.67, 0.302), (0.02, 0.08, 0.03), bev=0.004)
            cyl(g, (0, 0.73, 0.33), 0.03, 0.022, 'y', BRASS_C, BRASS, n=18, bev=0.003)
            cyl(g, (0, 0.742, 0.33), 0.022, 0.003, 'y', 0x6E9A6A, GLASS, n=18)
    # Veri kablosunun rakoru (kol boyunca gelen kablo burada sütuna girer)
    with g.lvl(1):
        box(g, (0.30, 0.455, -0.50), (0.075, 0.06, 0.075), D, STEEL, bev=0.008)
        tube(g, [(0.29, 0.47, -0.46), (0.255, 0.495, -0.38), (0.205, 0.52, -0.28)], 0.014, D, STEEL, n=8)
    with g.lvl(2):
        hexnut(g, (0.30, 0.487, -0.50), (0, 1, 0), 0.032, washer=False)
        hexnut(g, (0.30, 0.455, -0.5385), (0, 0, -1), 0.028, washer=False)


# ================================================================ dönen kısım (üst kundak)
def _frame_outline():
    """Yan levhanın dış çizgisi (z, y): önde dik kenar, yükselen üst kenar, arkada muylu boynuzu, içbükey arka kenar."""
    pts = [(0.62, 0.95), (0.62, 1.54)]
    zh = TZ + 0.19 * math.cos(math.radians(48))
    for i in range(1, 8):
        t = i / 8
        pts.append((lerp(0.62, zh, t), 1.54 + 0.50 * math.sin(t * math.pi / 2)))
    for i in range(13):
        a = math.radians(48 + i * (218 - 48) / 12)
        pts.append((TZ + 0.19 * math.cos(a), TY + 0.19 * math.sin(a)))
    pts += [(-0.67, 1.70), (-0.58, 1.61), (-0.49, 1.52), (-0.42, 1.41), (-0.37, 1.27), (-0.345, 1.12), (-0.335, 0.95)]
    return pts


FRAME = _frame_outline()
HOLE = ellipse(0.03, 1.56, 0.13, 0.10, n=20)
TRUN_HOLE = circle(TZ, TY, 0.078, n=20)
FORK_Z, FORK_Y, FORK_X = 0.50, 1.30, 0.28     # denge silindiri çatalı (mil ekseni)
EQ_B = (TY - 0.40, TZ - 0.10)                 # beşikteki bağlantı pimi (y, z; dinlenme duruşu)
SZ = 0.80                                     # kalkanın arka yüzü


def frame_side(g, s):
    """Yan levha: hafifletme deliği ve dudağı, dış kenarlarda flanş, dipte köşebent, kaynak dikişleri; muylu yatağı (iç ve
    dış göbek, ikiye bölünmüş kapağın kulakları, cıvatalar, gres nipeli)."""
    x0, x1 = s * FR0, s * FR1
    plate(g, FRAME, [HOLE, TRUN_HOLE], x0, x1, 'zy', bev=0.004)
    with g.lvl(1):
        plate(g, ellipse(0.03, 1.56, 0.155, 0.125, n=20), [HOLE], x1, s * (FR1 + 0.018), 'zy', bev=0.003)
        edge_band(g, FRAME[0:2], x0, s * (FR1 + 0.04), 0.012)
        edge_band(g, FRAME[1:10], x0, s * (FR1 + 0.04), 0.012)
        edge_band(g, FRAME[21:], x0, s * (FR1 + 0.04), 0.012)
        boxr(g, x1, s * (FR1 + 0.05), 0.95, 0.964, -0.335, 0.62, bev=0.003)
        boxr(g, x1, s * (FR1 + 0.012), 0.964, 1.01, -0.335, 0.62, bev=0.002)
        tube(g, [(s * (FR0 - 0.004), 0.976, -0.31), (s * (FR0 - 0.004), 0.976, 0.595)], 0.007, None, PAINT, n=6, pat=P_WELD)
    with g.lvl(2):
        rivet_line(g, (s * (FR1 + 0.012), 0.99, -0.31), (s * (FR1 + 0.012), 0.99, 0.6), 12, (s, 0, 0), 0.008)
        bolt_line(g, (s * (FR1 + 0.032), 0.964, -0.27), (s * (FR1 + 0.032), 0.964, 0.56), 8, (0, 1, 0), 0.018)
        rivet_line(g, (s * FR1, 1.04, 0.595), (s * FR1, 1.38, 0.595), 5, (s, 0, 0), 0.007)
    # Muylu yatağı
    lathe(g, (s * 0.432, TY, TZ), 'x', [(0.078, -0.037), (0.13, -0.037), (0.13, 0.037), (0.078, 0.037)], n=36, closed=True)
    lathe(g, (s * 0.345, TY, TZ), 'x', [(0.078, -0.015), (0.115, -0.015), (0.115, 0.015), (0.078, 0.015)], n=32, closed=True)
    with g.lvl(1):
        for dz in (-0.155, 0.155):
            box(g, (s * 0.432, TY, TZ + dz), (0.074, 0.07, 0.07), bev=0.008)
        torus(g, (s * 0.432, TY, TZ), 'x', 0.13, 0.006, n=36, m=5, a0=0.0, a1=math.pi)
    with g.lvl(2):
        for dz in (-0.155, 0.155):
            hexnut(g, (s * 0.432, TY + 0.035, TZ + dz), (0, 1, 0), 0.024)
            hexnut(g, (s * 0.432, TY - 0.035, TZ + dz), (0, -1, 0), 0.024)
        grease(g, (s * 0.432, TY + 0.13, TZ), (0, 1, 0))


def indicator(g, c, needles, lvl=0):
    """Yön ya da yükseliş alıcısı (Empfänger; TM şekil 100, ikisi aynı): silindir gövde, siyah yüzde üç halka lamba yuvası,
    üç ibre (komuta aletinin elektrikli ibresi ve nişancının mekanik ibreleri), on kollu örümcek kapak; altta kablo rakoru.
    c: yüzün ortası; yüz -x'e (sağa, nişancılara) bakar."""
    with g.lvl(lvl):
        with g.at(basis(c, (-1, 0, 0), (0, 1, 0))):
            cyl(g, (0, 0, -0.06), 0.125, 0.115, 'z', D, STEEL, n=40, bev=0.01)
            cyl(g, (0, 0, -0.12), 0.1, 0.012, 'z', D, STEEL, n=28)
            torus(g, (0, 0, 0.0), 'z', 0.12, 0.009, BRIGHT_C, BRIGHT, n=40, m=6)
            cyl(g, (0, 0, -0.004), 0.114, 0.006, 'z', BLACK_C, BLACK, n=40)
            with g.lvl(1):
                for rr in (0.042, 0.068, 0.094):
                    torus(g, (0, 0, -0.0005), 'z', rr, 0.0042, 0xB8A878, GLASS, n=32, m=5)
                for k, a in enumerate(needles):
                    L = (0.1, 0.085, 0.07)[k % 3]
                    box(g, (L / 2 * math.cos(a), L / 2 * math.sin(a), 0.003), (L, 0.007 if k == 0 else 0.005, 0.003),
                        0xD8D2C0 if k == 0 else 0xC9A23A, DIAL, M=Rz(a))
                cyl(g, (0, 0, 0.004), 0.012, 0.008, 'z', STEEL_C, STEEL, n=12)
                for k in range(10):
                    a = 2 * math.pi * (k + 0.5) / 10
                    box(g, (0.064 * math.cos(a), 0.064 * math.sin(a), 0.014), (0.104, 0.006, 0.005), D, STEEL, M=Rz(a), bev=0.001)
                torus(g, (0, 0, 0.014), 'z', 0.03, 0.004, D, STEEL, n=20, m=5)
                cyl(g, (0, 0, 0.014), 0.014, 0.01, 'z', D, STEEL, n=12)
                cylp(g, (0, -0.118, -0.06), (0, -0.16, -0.06), 0.022, D, STEEL, n=12)
            with g.lvl(2):
                hexnut(g, (0, -0.165, -0.06), (0, -1, 0), 0.03, washer=False)
                for k in range(4):
                    a = math.pi / 4 + k * math.pi / 2
                    hexnut(g, (0.106 * math.cos(a), 0.106 * math.sin(a), -0.118), (0, 0, -1), 0.013, washer=False)


def fuze_setter(g):
    """Tapa ayar makinesi (TM şekil 39, 101, 102): üst kundağın sol önünde, alçakta. Döküm gövde, üstte arkaya eğik iki tapa
    kabı, aralarında lamba halkalı izleyici kadran, önde ayar krankı, dışta volanlı güç krankı, bırakma kolu, kablo; üstte zil."""
    x0, x1, y0, y1, z0, z1 = 0.42, 0.74, 0.90, 1.30, 0.24, 0.60
    cx, cz = (x0 + x1) / 2, (z0 + z1) / 2
    box(g, (cx, (y0 + y1) / 2, cz), (x1 - x0, y1 - y0, z1 - z0), bev=0.03, seg=2)
    with g.lvl(1):
        boxr(g, FR1, x0 + 0.02, 1.0, 1.24, 0.28, 0.56, bev=0.01)
        box(g, (cx, y1 + 0.012, cz), (x1 - x0 - 0.04, 0.024, z1 - z0 - 0.04), bev=0.008)
        # Volan muhafazası (dış yanda yuvarlak çıkıntı)
        cyl(g, (x1 + 0.02, 1.08, 0.40), 0.11, 0.04, 'x', bev=0.008)
    # İki tapa kabı: mermi ucu aşağıda takılır; ağızlar yukarı ve arkaya
    ax = Vector((0.0, math.cos(math.radians(28)), -math.sin(math.radians(28))))
    for xx in (0.51, 0.65):
        with g.at(Tr(xx, y1 + 0.02, 0.43) @ frame(ax)):
            lathe(g, (0, 0, 0), 'z', [(0.0, -0.02), (0.072, -0.02), (0.074, 0.11), (0.08, 0.118), (0.08, 0.13), (0.061, 0.13),
                                      (0.059, 0.01), (0.0, 0.01)], n=28)
            cyl(g, (0, 0, 0.012), 0.058, 0.003, 'z', CUP, STEEL, n=24)
            with g.lvl(1):
                torus(g, (0, 0, 0.04), 'z', 0.0585, 0.004, BRASS_C, BRASS, n=24, m=5)
    # Lamba halkalı izleyici kadran (kabların arasında, öne bakar)
    with g.lvl(1):
        with g.at(basis((0.58, y1 + 0.09, 0.575), (0, 0.42, 0.91), (0, 0.91, -0.42))):
            cyl(g, (0, 0, -0.03), 0.062, 0.06, 'z', D, STEEL, n=28, bev=0.006)
            cyl(g, (0, 0, -0.002), 0.054, 0.004, 'z', BLACK_C, BLACK, n=28)
            for rr in (0.022, 0.038):
                torus(g, (0, 0, 0.0), 'z', rr, 0.003, 0xB8A878, GLASS, n=24, m=4)
            box(g, (0.022, 0.0, 0.003), (0.044, 0.005, 0.003), 0xD8D2C0, DIAL)
            box(g, (-0.012, 0.016, 0.003), (0.004, 0.036, 0.003), 0xC9A23A, DIAL, M=Rz(0.6))
            torus(g, (0, 0, 0.002), 'z', 0.058, 0.005, BRIGHT_C, BRIGHT, n=28, m=5)
        box(g, (0.58, y1 + 0.03, 0.56), (0.1, 0.07, 0.06), bev=0.01)
    # Önde ayar krankı, dışta volanlı güç krankı, bırakma kolu
    with g.lvl(1):
        cylp(g, (0.66, 1.06, z1), (0.66, 1.06, z1 + 0.035), 0.02, STEEL_C, STEEL, n=10)
        crank(g, (0.66, 1.06, z1 + 0.04), (0, 0, 1), 0.1, ang=-0.7)
        cylp(g, (x1 + 0.04, 1.08, 0.40), (x1 + 0.07, 1.08, 0.40), 0.022, STEEL_C, STEEL, n=10)
        handwheel(g, (x1 + 0.08, 1.08, 0.40), (1, 0, 0), 0.125, spokes=5, rim=0.022)
        lever(g, (x0 + 0.03, y1 + 0.01, z0 + 0.05), (x0 + 0.05, y1 + 0.1, z0 - 0.03), 0.009, knob=0.017)
        lever(g, (x1 - 0.02, 0.98, z1 - 0.02), (x1 + 0.04, 0.9, z1 + 0.04), 0.008, knob=0.015)
    with g.lvl(2):
        tag(g, (cx, 1.0, z1 + 0.0005), (0, 0, 1), (0, 1, 0), 0.12, 0.06)
        for (yy, zz) in ((0.94, 0.27), (0.94, 0.57), (1.26, 0.27), (1.26, 0.57)):
            hexnut(g, (x1 + 0.001, yy, zz), (1, 0, 0), 0.016, washer=False)
        bolt_line(g, (x0 + 0.04, y1 + 0.025, z0 + 0.035), (x1 - 0.04, y1 + 0.025, z0 + 0.035), 4, (0, 1, 0), 0.014)
    # Zil (tapa ayar makinesinin üstünde, sol levhada)
    with g.lvl(1):
        box(g, (FR1 + 0.008, 1.53, 0.42), (0.016, 0.15, 0.13), bev=0.004)
        lathe(g, (FR1 + 0.016, 1.53, 0.42), 'x', [(0.0, 0.0), (0.058, 0.0), (0.057, 0.018), (0.05, 0.036), (0.034, 0.05), (0.0, 0.056)],
              BRIGHT_C, BRIGHT, n=24)
        box(g, (FR1 + 0.03, 1.465, 0.42), (0.03, 0.02, 0.03), D, STEEL, bev=0.004)
    with g.lvl(2):
        for dy in (-0.06, 0.06):
            hexnut(g, (FR1 + 0.016, 1.53 + dy, 0.47), (1, 0, 0), 0.012, washer=False)


def yaw(g):
    with g.part('yaw'):
        # Dönüş rulmanının üst bileziği
        lathe(g, (0, 0, 0), 'y', [(0.26, 0.94), (0.345, 0.94), (0.348, 0.945), (0.345, 0.95), (0.26, 0.95)], STEEL_C, STEEL, n=48, closed=True)
        # Kaynaklı kutu gövde: taban, ön levha, alçak arka levha, iki yan levha
        boxr(g, -FR0, FR0, 0.95, 0.972, -0.335, 0.62, bev=0.004)
        boxr(g, -FR0, FR0, 0.972, 1.33, 0.598, 0.62, bev=0.004)
        boxr(g, -FR0, FR0, 0.972, 1.12, -0.335, -0.313, bev=0.004)
        for s in (-1, 1):
            frame_side(g, s)
        with g.lvl(1):
            boxr(g, -FR0, FR0, 1.31, 1.345, 0.585, 0.62, bev=0.004)
            boxr(g, -FR0, FR0, 1.10, 1.13, -0.335, -0.30, bev=0.004)
            for s in (-1, 1):
                tube(g, [(s * (FR0 - 0.004), 0.985, 0.594), (s * (FR0 - 0.004), 1.32, 0.594)], 0.007, None, PAINT, n=6, pat=P_WELD)
        with g.lvl(2):
            rivet_line(g, (-0.32, 1.30, 0.6205), (0.32, 1.30, 0.6205), 9, (0, 0, 1), 0.008)
            rivet_line(g, (-0.32, 0.99, 0.6205), (0.32, 0.99, 0.6205), 9, (0, 0, 1), 0.008)
            rivet_line(g, (-0.32, 1.08, -0.3355), (0.32, 1.08, -0.3355), 9, (0, 0, -1), 0.008)
        # Denge silindiri çatalları (TM şekil 26): dökme ayak, iki ağız, mil yuvası
        for s in (-1, 1):
            xc = s * FORK_X
            boxr(g, xc - 0.08, xc + 0.08, 0.972, 1.17, FORK_Z - 0.06, FORK_Z + 0.06, bev=0.014)
            for d in (-1, 1):
                xa, xb = xc + d * 0.064, xc + d * 0.08
                prong = [(FORK_Z - 0.055, 1.16), (FORK_Z + 0.055, 1.16), (FORK_Z + 0.055, FORK_Y)]
                prong += [(FORK_Z + 0.055 * math.cos(math.radians(a)), FORK_Y + 0.055 * math.sin(math.radians(a))) for a in range(15, 180, 15)]
                prong += [(FORK_Z - 0.055, FORK_Y)]
                plate(g, prong, [circle(FORK_Z, FORK_Y, 0.02, n=12)], min(xa, xb), max(xa, xb), 'zy', bev=0.004)
            with g.lvl(1):
                tube(g, [(xc - 0.08, 0.978, FORK_Z - 0.062), (xc + 0.08, 0.978, FORK_Z - 0.062)], 0.006, None, PAINT, n=6, pat=P_WELD)
            with g.lvl(2):
                hexnut(g, (xc - s * 0.086, FORK_Y, FORK_Z), (-s, 0, 0), 0.022)
                grease(g, (xc - s * 0.072, FORK_Y + 0.05, FORK_Z), (0, 1, 0))
        # Yükseliş pinyonu (yayın dişleriyle), mili, sol yataktaki kapak; sağda kavramalı dişli kutusu ve el çarkı E
        PY, PZ = 1.237, -0.282
        gear_ring(g, (0, PY, PZ), 'x', 0.0725, 0.05, 14, 0.016, inner=0.02)
        cylp(g, (FR0, PY, PZ), (-0.53, PY, PZ), 0.024, BRIGHT_C, BRIGHT, n=12)
        with g.lvl(1):
            box(g, (0.33, PY, PZ), (0.06, 0.1, 0.1), bev=0.01)
            cyl(g, (0.0, PY, PZ), 0.034, 0.075, 'x', STEEL_C, STEEL, n=12)
        box(g, (-0.465, 1.165, PZ), (0.13, 0.27, 0.16), D, STEEL, bev=0.018)
        with g.lvl(1):
            cyl(g, (-0.555, PY, PZ), 0.055, 0.05, 'x', D, STEEL, n=20, bev=0.006)
            cylp(g, (-0.53, 1.08, PZ), (-0.64, 1.08, PZ), 0.022, BRIGHT_C, BRIGHT, n=10)
            handwheel(g, (-0.66, 1.08, PZ), (-1, 0, 0), 0.20, spokes=4, rim=0.016)
            lever(g, (-0.535, 1.24, PZ - 0.06), (-0.6, 1.33, PZ - 0.13), 0.009, knob=0.016)
        with g.lvl(2):
            for (yy, zz) in ((1.06, PZ - 0.06), (1.06, PZ + 0.06), (1.27, PZ - 0.06), (1.27, PZ + 0.06)):
                hexnut(g, (-0.531, yy, zz), (-1, 0, 0), 0.014, washer=False)
            tag(g, (-0.531, 1.16, PZ), (-1, 0, 0), (0, 1, 0), 0.08, 0.04)
        # Dönüş tahriki: sağda dişli kutusu ve el çarkı F, kutunun içine giden mil, tabanın altında çembere geçen pinyon
        box(g, (-0.468, 1.10, 0.40), (0.13, 0.22, 0.18), D, STEEL, bev=0.018)
        gear_ring(g, (-0.30, 0.905, 0.24), 'y', 0.055, 0.045, 12, 0.014, inner=0.016)
        with g.lvl(1):
            cylp(g, (-0.30, 0.95, 0.24), (-0.30, 0.875, 0.24), 0.018, BRIGHT_C, BRIGHT, n=10)
            cyl(g, (-0.30, 0.945, 0.24), 0.045, 0.01, 'y', D, STEEL, n=20)
            cylp(g, (-0.53, 1.06, 0.40), (-0.645, 1.06, 0.40), 0.022, BRIGHT_C, BRIGHT, n=10)
            handwheel(g, (-0.66, 1.06, 0.40), (-1, 0, 0), 0.20, spokes=4, rim=0.016)
            lever(g, (-0.535, 1.17, 0.46), (-0.6, 1.25, 0.53), 0.009, knob=0.016)
        with g.lvl(2):
            for (yy, zz) in ((1.0, 0.33), (1.0, 0.47), (1.2, 0.33), (1.2, 0.47)):
                hexnut(g, (-0.534, yy, zz), (-1, 0, 0), 0.014, washer=False)
        # Alıcılar (sağ levhada): yükseliş arkada, yön önde
        indicator(g, (-0.52, 1.60, -0.26), [2.2, 2.45, 1.7])
        indicator(g, (-0.52, 1.52, 0.36), [0.9, 1.15, 0.4])
        with g.lvl(1):
            for (yy, zz) in ((1.60, -0.26), (1.52, 0.36)):
                cyl(g, (-0.402, yy, zz), 0.1, 0.014, 'x', D, STEEL, n=24)
        # Yükseliş kadranı (sağda, muylu ekseni merkezli; ibresi beşikte): çerçeve yay, üç kol, göbek, çentikler
        a0, a1 = math.radians(248), math.radians(342)
        QX = -0.495
        lathe(g, (QX, TY, TZ), (1, 0, 0), [(0.38, -0.01), (0.47, -0.01), (0.47, 0.01), (0.38, 0.01)], closed=True, n=26, a0=a0, a1=a1)
        lathe(g, (QX, TY, TZ), (1, 0, 0), [(0.13, -0.01), (0.165, -0.01), (0.165, 0.01), (0.13, 0.01)], closed=True, n=36)
        lathe(g, (-0.477, TY, TZ), (1, 0, 0), [(0.135, -0.009), (0.16, -0.009), (0.16, 0.009), (0.135, 0.009)], closed=True, n=36)
        with g.at(Tr(QX, TY, TZ)):
            for ph in (262.0, 295.0, 328.0):
                p_ = math.radians(ph)
                box(g, (0, 0.27 * math.sin(p_), -0.27 * math.cos(p_)), (0.018, 0.24, 0.024), M=Rx(math.radians(ph - 90)), bev=0.004)
            with g.lvl(2):
                for k in range(19):
                    p_ = a0 + (a1 - a0) * (k + 0.5) / 19
                    L = 0.03 if k % 5 == 0 else 0.016
                    box(g, (-0.012, (0.47 - L / 2) * math.sin(p_), -(0.47 - L / 2) * math.cos(p_)), (0.004, L, 0.004), DIAL_C, DIAL,
                        M=Rx(p_ - math.radians(90)))
        # Koltuklar (sağda, nişancılar gövdeye bakar): taşıyıcı borular, ayaklık
        for zs in (PZ, 0.40):
            seat(g, (-1.02, 0.78, zs), yaw=math.pi / 2, w=0.34, d=0.30)
            for dz in (-0.07, 0.07):
                tube(g, [(-FR0, 0.952, zs + dz * 0.8), (-0.62, 0.84, zs + dz), (-0.86, 0.72, zs + dz), (-0.99, 0.755, zs + dz)], 0.019, None, PAINT, n=10)
            with g.lvl(1):
                tube(g, [(-0.74, 0.78, zs), (-0.74, 0.545, zs)], 0.014, None, PAINT, n=8)
                box(g, (-0.78, 0.536, zs), (0.2, 0.016, 0.24), bev=0.004, pat=P_TREAD)
                cylp(g, (-1.02, 0.762, zs), (-1.02, 0.70, zs), 0.022, None, PAINT, n=10)
        # Tapa ayar makinesi ve zil (sol önde)
        fuze_setter(g)
        # Priz kutusu (önde): kapak, menteşe, kablolar alıcılara ve tapa ayar makinesine
        box(g, (0.0, 1.15, 0.665), (0.3, 0.22, 0.09), D, STEEL, bev=0.012)
        with g.lvl(1):
            box(g, (0.0, 1.15, 0.713), (0.27, 0.19, 0.008), D, STEEL, bev=0.003)
            hinge(g, (0.0, 1.256, 0.705), (1, 0, 0), 0.008, 0.2, knuckles=3, col=D, cls=STEEL)
            for xx in (-0.1, 0.1):
                cylp(g, (xx, 1.04, 0.665), (xx, 1.0, 0.665), 0.016, D, STEEL, n=10)
            tube(g, [(-0.1, 1.0, 0.665), (-0.16, 0.985, 0.66), (-0.34, 0.995, 0.648), (-0.41, 1.06, 0.645), (-0.45, 1.2, 0.56), (-0.46, 1.30, 0.42),
                     (-0.46, 1.345, 0.36)], 0.011, BLACK_C, RUBBER, n=8)
            tube(g, [(-0.46, 1.30, 0.42), (-0.43, 1.33, 0.10), (-0.44, 1.36, -0.10), (-0.46, 1.43, -0.26)], 0.011, BLACK_C, RUBBER, n=8)
            tube(g, [(0.1, 1.0, 0.665), (0.18, 0.985, 0.66), (0.33, 0.995, 0.648), (0.41, 1.06, 0.645), (0.45, 1.1, 0.612)], 0.011, BLACK_C, RUBBER, n=8)
        with g.lvl(2):
            for sx in (-1, 1):
                for sy in (-1, 1):
                    hexnut(g, (sx * 0.12, 1.15 + sy * 0.08, 0.717), (0, 0, 1), 0.012, washer=False)
            tag(g, (0.0, 1.15, 0.7172), (0, 0, 1), (0, 1, 0), 0.1, 0.05)
            for (xx, yy, zz) in ((-0.3, 0.993, 0.648), (0.3, 0.993, 0.648), (-0.435, 1.345, 0.0)):
                box(g, (xx, yy, zz), (0.03, 0.03, 0.028), STEEL_C, STEEL, bev=0.002)
        # Kalkan: orta yarıklı ana levha, katlanır yan kanatlar, arkada köşebentler, payandalar, tutamaklar
        outer = [(-1.1, 0.52), (1.1, 0.52), (1.1, 2.02), (0.95, 2.1), (0.64, 2.1), (0.64, 1.32), (-0.64, 1.32), (-0.64, 2.1), (-0.95, 2.1), (-1.1, 2.02)]
        plate(g, outer, [], SZ, SZ + 0.012, 'xy', bev=0.003)
        for s in (-1, 1):
            d = Vector((s * 0.26, 0.0, -0.46)).normalized()
            n_ = Vector((-d.z, 0.0, d.x)) * s
            fr = Vector((s * 1.1, 0.0, SZ + 0.006))
            bk = fr + d * 0.53
            t2 = n_ * 0.006
            hexa(g, [tuple(fr - t2 + Vector((0, 0.58, 0))), tuple(fr + t2 + Vector((0, 0.58, 0))), tuple(fr + t2 + Vector((0, 1.98, 0))), tuple(fr - t2 + Vector((0, 1.98, 0))),
                     tuple(bk - t2 + Vector((0, 0.66, 0))), tuple(bk + t2 + Vector((0, 0.66, 0))), tuple(bk + t2 + Vector((0, 1.86, 0))), tuple(bk - t2 + Vector((0, 1.86, 0)))], bev=0.003)
            with g.lvl(1):
                boxr(g, s * 0.62, s * 0.66, 1.32, 2.09, SZ - 0.045, SZ, bev=0.004)
                hinge(g, (s * 1.1, 1.28, SZ - 0.01), (0, 1, 0), 0.016, 1.3, knuckles=7)
                cylp(g, (s * 0.82, 1.27, SZ - 0.01), (s * FR1, 1.45, 0.58), 0.024, None, PAINT, n=10)
                cylp(g, (s * 0.9, 0.62, SZ - 0.01), (s * FR1, 0.97, 0.61), 0.02, None, PAINT, n=10)
                for (pa, pb) in (((s * 0.82, 1.27, SZ - 0.01), (s * FR1, 1.45, 0.58)), ((s * 0.9, 0.62, SZ - 0.01), (s * FR1, 0.97, 0.61))):
                    box(g, pb, (0.03, 0.07, 0.07), bev=0.006)
                tube(g, [(s * 0.86, 1.62, SZ - 0.005), (s * 0.86, 1.62, SZ - 0.06), (s * 0.86, 1.8, SZ - 0.06), (s * 0.86, 1.8, SZ - 0.005)], 0.011, STEEL_C, STEEL, n=8)
            with g.lvl(2):
                for i in range(6):
                    hexnut(g, (s * 0.63, 1.38 + i * 0.13, SZ + 0.012), (0, 0, 1), 0.02, washer=False)
                for i in range(7):
                    hexnut(g, (s * (0.75 + i * 0.05), 1.29, SZ + 0.012), (0, 0, 1), 0.02, washer=False)
                pin_chain(g, (s * 1.04, 1.9, SZ - 0.02), (0, 0, -1))
        with g.lvl(1):
            boxr(g, -1.1, 1.1, 1.27, 1.31, SZ - 0.045, SZ, bev=0.004)
            boxr(g, -1.1, 1.1, 0.54, 0.58, SZ - 0.04, SZ, bev=0.004)
        with g.lvl(2):
            for i in range(9):
                hexnut(g, (-0.56 + i * 0.14, 1.29, SZ + 0.012), (0, 0, 1), 0.02, washer=False)
            for i in range(15):
                hexnut(g, (-1.0 + i * 0.143, 0.56, SZ + 0.012), (0, 0, 1), 0.02, washer=False)
        g.oil.append(((0.0, 1.0, PZ), 0.14))
        g.oil.append(((-0.47, 1.0, 0.40), 0.1))
    equilibrators(g)


def equilibrators(g):
    """İki yaylı denge silindiri (TM şekil 30; çekme tipi: alçak yükselişte en uzun, yay en çok sıkışık): gövde kundağın önündeki
    çatalda yan millerle asılı (la), kol beşiğe muylunun arkasından ve altından çatal pimle bağlı (lb). Teleskop kılıf, ayar vidası,
    kilit somunu, gres nipeli, künye."""
    for s in (-1, 1):
        A = Vector((s * FORK_X, FORK_Y, FORK_Z))
        B = Vector((s * FORK_X, EQ_B[0], EQ_B[1]))
        la, lb, info = strut(g, tuple(A), tuple(B), 0.058, 0.02, eye=0.045, sleeve=(0.05, 0.85), bands=2, n=24)
        u = (B - A).normalized()
        nrm = (Vector((0, 1, 0)) - u * u.y).normalized()
        with g.part(la):
            cyl(g, tuple(A), 0.018, 0.16, 'x', BRIGHT_C, BRIGHT, n=10)
            with g.lvl(2):
                grease(g, tuple(A + u * 0.34 + nrm * 0.058), tuple(nrm))
                tag(g, tuple(A + u * 0.56 + nrm * 0.0585), tuple(nrm), tuple(u), 0.035, 0.07)
        with g.part(lb):
            with g.lvl(1):
                hexnut(g, tuple(B - u * 0.052), tuple(-u), 0.03, lvl=1)
                cylp(g, tuple(B - u * 0.0645), tuple(B - u * 0.078), 0.055, STEEL_C, STEEL, n=24)
        print(f'denge {s}: {info}')


# ================================================================ beşik (muylu ekseninde)
def cradle_band(g, z):
    """Önde kılıfı, geri getiriciyi ve fren silindirini saran kelepçe: üç halka, yan levhalar, cıvatalar."""
    with g.lvl(1):
        torus(g, (0, 0, z), 'z', 0.172, 0.011, n=40, m=6)
        torus(g, (0, 0.305, z), 'z', 0.093, 0.01, n=28, m=6)
        torus(g, (0, -0.24, z), 'z', 0.075, 0.009, n=24, m=6)
        for sx in (-1, 1):
            box(g, (sx * 0.035, 0.205, z), (0.02, 0.1, 0.045), bev=0.004)
    with g.lvl(2):
        for sx in (-1, 1):
            hexnut(g, (sx * 0.046, 0.205, z), (sx, 0, 0), 0.014, washer=False)


def cradle_saddle(g, z):
    """Oluk üstünde geri getiriciyi taşıyan eyer: oluğun flanşlarından kalkan iki yanak, üstte kelepçe, cıvatalar."""
    with g.lvl(1):
        for sx in (-1, 1):
            hexa(g, [(sx * 0.19, 0.13, z - 0.03), (sx * 0.215, 0.13, z - 0.03), (sx * 0.215, 0.13, z + 0.03), (sx * 0.19, 0.13, z + 0.03),
                     (sx * 0.07, 0.27, z - 0.025), (sx * 0.09, 0.27, z - 0.025), (sx * 0.09, 0.27, z + 0.025), (sx * 0.07, 0.27, z + 0.025)], bev=0.003)
        torus(g, (0, 0.305, z), 'z', 0.094, 0.011, n=28, m=6)
    with g.lvl(2):
        for sx in (-1, 1):
            hexnut(g, (sx * 0.2025, 0.145, z), (0, 1, 0), 0.016, washer=False)


def pitch(g):
    with g.part('pitch'):
        # Arka kısım: açık üstlü U oluk (sağ yanakta kamanın açıldığı yerde alçak), taban, flanşlar, kılavuz şeritleri, perçinler
        boxr(g, 0.19, 0.21, -0.38, 0.13, -0.50, 1.10, bev=0.004)
        plate(g, [(-0.50, -0.38), (1.10, -0.38), (1.10, 0.13), (-0.17, 0.13), (-0.20, 0.10), (-0.20, -0.13), (-0.23, -0.16), (-0.50, -0.16)],
              [], -0.21, -0.19, 'zy', bev=0.004)
        boxr(g, -0.21, 0.21, -0.40, -0.38, -0.50, 1.10, bev=0.004)
        with g.lvl(1):
            boxr(g, 0.19, 0.24, 0.13, 0.145, -0.50, 1.10, bev=0.003)
            boxr(g, -0.24, -0.19, 0.13, 0.145, -0.17, 1.10, bev=0.003)
            for s in (-1, 1):
                boxr(g, s * 0.15, s * 0.19, -0.03, 0.03, 0.08, 1.10, STEEL_C, STEEL, bev=0.003)
            # Fren silindirini oluk tabanına bağlayan iki eyer
            for zz in (0.3, 0.9):
                boxr(g, -0.05, 0.05, -0.38, -0.29, zz - 0.03, zz + 0.03, bev=0.006)
        with g.lvl(2):
            for s in (-1, 1):
                rivet_line(g, (s * 0.21, -0.36, -0.47), (s * 0.21, -0.36, 1.07), 16, (s, 0, 0), 0.007)
            rivet_line(g, (0.21, 0.10, -0.47), (0.21, 0.10, 1.07), 16, (1, 0, 0), 0.007)
            rivet_line(g, (-0.21, 0.10, -0.12), (-0.21, 0.10, 1.07), 12, (-1, 0, 0), 0.007)
            tag(g, (0.2105, -0.2, 0.55), (1, 0, 0), (0, 1, 0), 0.1, 0.05)
        # Muylu milleri (yatakların içine), yanak göbekleri, mil kapakları
        for s in (-1, 1):
            cyl(g, (s * 0.345, 0, 0), 0.075, 0.27, 'x', STEEL_C, STEEL, n=28)
            cyl(g, (s * 0.225, 0, 0), 0.11, 0.03, 'x', bev=0.006, n=32)
            cyl(g, (s * 0.478, 0, 0), 0.092, 0.016, 'x', STEEL_C, STEEL, n=28, bev=0.004)
            with g.lvl(2):
                bolt_ring(g, (s * 0.486, 0, 0), (s, 0, 0), 0.062, 4, 0.016, a0=0.4)
        # Ara levha (oluk ile kılıf arasında; namlu ve fren silindiri için delikli), yuvarlak kılıf, ön bilezik, keçe
        plate(g, [(-0.21, -0.40), (0.21, -0.40), (0.21, 0.13), (-0.21, 0.13)], [circle(0, 0, 0.125, n=36), circle(0, -0.24, 0.072, n=20)],
              1.10, 1.124, 'xy', bev=0.004)
        lathe(g, (0, 0, 0), 'z', [(0.125, 1.124), (0.168, 1.124), (0.168, 1.95), (0.125, 1.95)], n=44, closed=True)
        lathe(g, (0, 0, 0), 'z', [(0.125, 1.95), (0.185, 1.95), (0.185, 2.03), (0.125, 2.03)], STEEL_C, STEEL, n=44, closed=True)
        with g.lvl(1):
            torus(g, (0, 0, 2.034), 'z', 0.124, 0.008, 0x3A3530, LEATHER, n=36, m=6)
            torus(g, (0, 0, 1.13), 'z', 0.17, 0.008, n=40, m=5, pat=P_WELD)
        with g.lvl(2):
            bolt_ring(g, (0, 0, 2.03), 'z', 0.158, 12, 0.016)
        # Alt kutu kiriş ve kılıfa kaynaklı iki gövde levhası (öndeki delikli, fren silindiri içinden geçer)
        boxr(g, -0.10, 0.10, -0.47, -0.35, 1.10, 2.10, bev=0.008)
        plate(g, [(-0.10, -0.35), (0.10, -0.35), (0.10, -0.155), (-0.10, -0.155)], [circle(0, -0.24, 0.072, n=20)], 1.49, 1.51, 'xy', bev=0.003)
        plate(g, [(-0.10, -0.35), (0.10, -0.35), (0.10, -0.16), (-0.10, -0.16)], [], 1.99, 2.01, 'xy', bev=0.003)
        with g.lvl(2):
            for s in (-1, 1):
                rivet_line(g, (s * 0.10, -0.41, 1.14), (s * 0.10, -0.41, 2.06), 9, (s, 0, 0), 0.007)
        # Geri getirici (namlunun üstünde) ve fren silindiri (altında, beşiğin içinde)
        cyl(g, (0, 0.305, 0.86), 0.088, 1.92, 'z', n=36)
        lathe(g, (0, 0.305, 0), 'z', [(0.0, -0.162), (0.05, -0.157), (0.078, -0.135), (0.088, -0.1)], n=36)
        lathe(g, (0, 0.305, 0), 'z', [(0.088, 1.82), (0.08, 1.87), (0.05, 1.9), (0.0, 1.906)], n=36)
        cyl(g, (0, -0.24, 0.875), 0.07, 1.75, 'z', n=32)
        lathe(g, (0, -0.24, 0), 'z', [(0.0, -0.04), (0.04, -0.036), (0.062, -0.02), (0.07, 0.0)], n=32)
        lathe(g, (0, -0.24, 0), 'z', [(0.07, 1.75), (0.064, 1.77), (0.04, 1.785), (0.0, 1.79)], n=32)
        for zb in (1.30, 1.70):
            cradle_band(g, zb)
        for zb in (0.25, 0.80):
            cradle_saddle(g, zb)
        with g.lvl(2):
            cylp(g, (0, 0.39, 0.02), (0, 0.41, 0.02), 0.012, STEEL_C, STEEL, n=8)
            gauge(g, (0.0, 0.425, 0.02), (0, 0.55, -0.83), (0, 0.83, 0.55), 0.032, needle=2.1)
            cylp(g, (0, 0.305, 1.906), (0, 0.305, 1.94), 0.016, BRASS_C, BRASS, n=10)
            cyl(g, (0, 0.305, 1.948), 0.02, 0.016, 'z', BRASS_C, BRASS, n=6)
            cylp(g, (0.045, -0.29, 0.15), (0.06, -0.305, 0.15), 0.012, BRASS_C, BRASS, n=6)
            cylp(g, (0, -0.31, 1.55), (0, -0.335, 1.55), 0.014, STEEL_C, STEEL, n=6)
        # Yükseliş yayı (beşiğin altında, muylu ekseni merkezli; pinyon dönen kısımda), gövde levhası, bağlantı pimleri
        a0, a1 = math.radians(245), math.radians(335)
        gear_sector(g, (0, 0, 0), (1, 0, 0), 0.66, 0.05, a0, a1, 46, 0.02, web=0.60)
        rim = [(-0.60 * math.cos(math.radians(p)), 0.60 * math.sin(math.radians(p))) for p in [318.8 - (318.8 - 245.0) * k / 14 for k in range(15)]]
        web = [(0.20, -0.395), (-0.4515, -0.395)] + rim[1:]
        plate(g, web, [circle(-0.25, -0.475, 0.045, n=16), circle(0.03, -0.49, 0.045, n=16)], -0.013, 0.013, 'zy', bev=0.003)
        with g.lvl(1):
            plate(g, [(0.20, -0.395), (-0.4515, -0.395), (-0.4515, -0.41), (0.20, -0.41)], [], -0.03, 0.03, 'zy', bev=0.003)
            for (zz, yy) in ((-0.25, -0.475), (0.03, -0.49)):
                torus(g, (0.0, yy, zz), 'x', 0.05, 0.006, n=20, m=5)
        with g.lvl(2):
            for ph in (255.0, 280.0, 305.0, 328.0):
                p_ = math.radians(ph)
                for sx in (-1, 1):
                    hexnut(g, (sx * 0.026, 0.62 * math.sin(p_), -0.62 * math.cos(p_)), (sx, 0, 0), 0.013, washer=False)
        # Denge silindirlerinin çatal pimi (muylunun arkasında ve altında) ve kulakları; yayın ön pimi
        by, bz = EQ_B[0] - TY, EQ_B[1] - TZ
        cyl(g, (0, by, bz), 0.02, 0.66, 'x', BRIGHT_C, BRIGHT, n=12)
        for sx in (-1, 1):
            for xa in (0.214, 0.318):
                lug = [(bz - 0.045, -0.34), (bz + 0.045, -0.34), (bz + 0.045, by)]
                lug += [(bz + 0.045 * math.cos(math.radians(-a)), by + 0.045 * math.sin(math.radians(-a))) for a in range(20, 180, 20)]
                lug += [(bz - 0.045, by)]
                plate(g, lug, [], sx * xa, sx * (xa + 0.02), 'zy', bev=0.003)
            boxr(g, sx * 0.21, sx * 0.338, -0.358, -0.338, bz - 0.045, bz + 0.045, bev=0.003)
        with g.lvl(2):
            for sx in (-1, 1):
                hexnut(g, (sx * 0.344, by, bz), (sx, 0, 0), 0.026)
            cyl(g, (0, -0.39, 0.16), 0.016, 0.1, 'x', BRIGHT_C, BRIGHT, n=10)
            for sx in (-1, 1):
                hexnut(g, (sx * 0.05, -0.39, 0.16), (sx, 0, 0), 0.02, washer=False)
        # Doldurma oluğu (solda, iki kulakta menteşeli; yanda bekler) ve otomatik itici (sol üstte)
        with g.lvl(1):
            for zz in (-0.45, -0.35):
                boxr(g, 0.21, 0.24, -0.1, -0.05, zz - 0.02, zz + 0.02, bev=0.004)
            cyl(g, (0.235, -0.075, -0.4), 0.012, 0.16, 'z', BRIGHT_C, BRIGHT, n=8)
            boxr(g, 0.225, 0.345, -0.115, -0.10, -1.15, -0.32, bev=0.004)
            for xa in (0.225, 0.335):
                boxr(g, xa, xa + 0.01, -0.10, -0.045, -1.15, -0.32, bev=0.002)
            boxr(g, 0.225, 0.345, -0.115, -0.02, -1.16, -1.145, bev=0.003)
            box(g, (0.285, -0.08, -0.33), (0.13, 0.04, 0.025), bev=0.004)
            tube(g, [(0.345, -0.08, -0.9), (0.385, -0.08, -0.88), (0.385, -0.08, -0.72), (0.345, -0.08, -0.7)], 0.009, STEEL_C, STEEL, n=6)
        cyl(g, (0.16, 0.28, -0.51), 0.058, 1.38, 'z', n=28)
        with g.lvl(1):
            lathe(g, (0.16, 0.28, 0), 'z', [(0.058, -1.2), (0.05, -1.225), (0.03, -1.24), (0.0, -1.243)], n=28)
            lathe(g, (0.16, 0.28, 0), 'z', [(0.058, 0.18), (0.05, 0.195), (0.0, 0.2)], n=28)
            cyl(g, (0.16, 0.28, -0.03), 0.064, 0.03, 'z', n=28, bev=0.004)
            for zz in (0.04, 0.16):
                hexa(g, [(0.19, 0.145, zz - 0.025), (0.235, 0.145, zz - 0.025), (0.235, 0.145, zz + 0.025), (0.19, 0.145, zz + 0.025),
                         (0.13, 0.232, zz - 0.02), (0.19, 0.232, zz - 0.02), (0.19, 0.232, zz + 0.02), (0.13, 0.232, zz + 0.02)], bev=0.003)
            for zz in (-0.4, -0.8):
                torus(g, (0.16, 0.28, zz), 'z', 0.06, 0.007, n=24, m=5)
            lever(g, (0.22, 0.28, -0.9), (0.27, 0.36, -1.0), 0.01, knob=0.018)
        with g.lvl(2):
            tag(g, (0.16, 0.338, -0.62), (0, 1, 0), (0, 0, 1), 0.09, 0.04)
        # Kama açma kamı (sağ arkada) ve yardımcı tetik; ateşleme kolu (solda)
        with g.lvl(1):
            hexa(g, [(-0.21, -0.02, -0.17), (-0.235, -0.02, -0.17), (-0.235, 0.05, -0.17), (-0.21, 0.05, -0.17),
                     (-0.21, 0.0, 0.08), (-0.235, 0.0, 0.08), (-0.235, 0.09, 0.08), (-0.21, 0.09, 0.08)], STEEL_C, STEEL, bev=0.004)
            lever(g, (-0.215, -0.12, 0.2), (-0.26, -0.2, 0.06), 0.009, knob=0.015)
            lever(g, (0.215, -0.15, -0.05), (0.27, -0.32, -0.28), 0.011, knob=0.02)
        # Yükseliş kadranının ibresi ve doğrudan atış dürbünü (ZF.20E; sağda, muylu milinin ucunda dönen kol)
        with g.lvl(1):
            cyl(g, (-0.508, 0, 0), 0.062, 0.028, 'x', bev=0.005, n=24)
            pa = math.radians(335)
            cylp(g, (-0.516, 0.0, 0.0), (-0.516, 0.455 * math.sin(pa), -0.455 * math.cos(pa)), 0.008, STEEL_C, STEEL, n=6)
            box(g, (-0.516, 0.475 * math.sin(pa), -0.475 * math.cos(pa)), (0.006, 0.045, 0.012), BRIGHT_C, BRIGHT, M=Rx(pa - math.radians(90)))
            boxr(g, -0.56, -0.522, -0.03, 0.2, -0.035, 0.035, bev=0.008)
            boxr(g, -0.585, -0.56, 0.17, 0.23, -0.08, 0.08, bev=0.006)
            scope(g, (-0.605, 0.2, -0.32), (-0.605, 0.2, 0.08), 0.028)
            cyl(g, (-0.605, 0.2, 0.125), 0.036, 0.07, 'z', BLACK_C, BLACK, n=16)
            cyl(g, (-0.605, 0.2, -0.06), 0.038, 0.05, 'z', BLACK_C, BLACK, n=16)
            cylp(g, (-0.605, 0.238, -0.06), (-0.605, 0.27, -0.06), 0.012, BLACK_C, BLACK, n=8)
        # Panoramik dürbün (Rbl.F.32) yuvası ve dürbün: geri getiricinin üstünde, kaide ekseninde
        zp = -TZ
        with g.lvl(1):
            boxr(g, -0.045, 0.045, 0.384, 0.425, zp - 0.06, zp + 0.06, bev=0.006)
            cyl(g, (0, 0.455, zp), 0.034, 0.06, 'y', D, STEEL, n=16)
            cyl(g, (0, 0.545, zp), 0.03, 0.12, 'y', BLACK_C, BLACK, n=16)
            box(g, (0, 0.64, zp), (0.072, 0.07, 0.085), BLACK_C, BLACK, bev=0.01)
            box(g, (0, 0.645, zp + 0.043), (0.05, 0.035, 0.004), GLASS_C, GLASS)
            scope(g, (0, 0.52, zp - 0.14), (0, 0.52, zp - 0.03), 0.019)
            cyl(g, (0.045, 0.51, zp), 0.026, 0.02, 'x', BLACK_C, BLACK, n=16, pat=P_KNURL)
        with g.lvl(2):
            hexnut(g, (0, 0.425, zp + 0.045), (0, 1, 0), 0.014, washer=False)
        g.oil.append(((0.0, TY + 0.305, TZ - 0.13), 0.13))
        g.oil.append(((0.0, TY - 0.24, TZ + 0.02), 0.11))
        g.oil.append(((FORK_X, TY + EQ_B[0] - TY, EQ_B[1]), 0.08))


# ================================================================ geri tepen kısım (muylu ekseninde)
def barrel_r(z):
    """İç namlunun dış yarıçapı (dış kovanın önünden ağza doğrusal daralma)."""
    return lerp(0.098, 0.085, (z - 2.36) / (4.58 - 2.36))


def recoil(g):
    with g.part('recoil'):
        # Kama halkası (dikdörtgen, sökülebilir): ön gövde, kama yuvasının üst ve alt yanakları, sağa açılan yatay sürgülü kama
        boxr(g, -0.17, 0.17, -0.18, 0.18, -0.25, -0.01, bev=0.018)
        boxr(g, -0.17, 0.17, 0.108, 0.18, -0.45, -0.25, bev=0.014)
        boxr(g, -0.17, 0.17, -0.18, -0.108, -0.45, -0.25, bev=0.014)
        boxr(g, -0.198, 0.165, -0.107, 0.107, -0.441, -0.252, D, STEEL, bev=0.006)
        cyl(g, (0, 0, -0.447), 0.028, 0.012, 'z', STEEL_C, STEEL, n=16)
        with g.lvl(1):
            lathe(g, (0, 0, 0), 'z', [(0.118, -0.012), (0.136, -0.012), (0.136, 0.06), (0.118, 0.06)], STEEL_C, STEEL, n=40, closed=True)
            for (yy, zz) in ((0.06, -0.3), (-0.06, -0.3), (0.06, -0.4), (-0.06, -0.4)):
                cyl(g, (0.171, yy, zz), 0.012, 0.004, 'x', STEEL_C, STEEL, n=8)
        # Geri getirici ve fren milleri için kulaklar, miller
        boxr(g, -0.05, 0.05, 0.18, 0.35, -0.31, -0.19, bev=0.01)
        boxr(g, -0.05, 0.05, -0.31, -0.18, -0.31, -0.19, bev=0.01)
        with g.lvl(1):
            cylp(g, (0, 0.305, -0.25), (0, 0.305, 0.80), 0.028, BRIGHT_C, BRIGHT, n=14)
            cylp(g, (0, -0.24, -0.25), (0, -0.24, 0.95), 0.026, BRIGHT_C, BRIGHT, n=14)
            # Kama krankı (sağ yanakta; geri dönüşte beşiğin kamına binen makaralı kol), kurma kolu (üstte)
            cyl(g, (-0.182, 0.14, -0.33), 0.032, 0.026, 'x', STEEL_C, STEEL, n=16)
            lever(g, (-0.195, 0.14, -0.33), (-0.215, 0.02, -0.52), 0.014)
            cyl(g, (-0.222, 0.02, -0.52), 0.02, 0.02, 'x', STEEL_C, STEEL, n=12)
            lever(g, (-0.09, 0.18, -0.36), (-0.12, 0.235, -0.46), 0.009, knob=0.016)
            for s in (-1, 1):
                boxr(g, s * 0.112, s * 0.15, -0.03, 0.03, 0.0, 0.40, STEEL_C, STEEL, bev=0.004)
        with g.lvl(2):
            for (yy, zz) in ((0.06, -0.3), (-0.06, -0.3), (0.06, -0.4), (-0.06, -0.4)):
                hexnut(g, (-0.171, yy, zz), (-1, 0, 0), 0.016, washer=False)
            hexnut(g, (-0.197, 0.14, -0.33), (-1, 0, 0), 0.02)
            tag(g, (0.0, 0.1805, -0.12), (0, 1, 0), (0, 0, 1), 0.1, 0.05)
        # Namlu: yarım boy dış kovan, iç namlu, ek bileziği, ağız halkası; iç karanlık ayrı
        zj = 2.98
        prof = [(0.0, -0.012), (0.118, -0.012), (0.118, 2.30), (0.112, 2.33), (0.098, 2.36),
                (barrel_r(zj), zj), (barrel_r(zj) + 0.006, zj + 0.006), (barrel_r(zj) + 0.006, zj + 0.04), (barrel_r(zj + 0.046), zj + 0.046),
                (0.085, 4.58), (0.0905, 4.598), (0.0905, 4.676), (0.085, 4.69), (0.044, 4.69)]
        lathe(g, (0, 0, 0), 'z', prof, n=44)
        lathe(g, (0, 0, 0), 'z', [(0.044, 4.69), (0.0438, 4.3), (0.0, 4.3)], D, STEEL, n=32)
        g.oil.append(((0.0, TY, TZ - 0.42), 0.16))
