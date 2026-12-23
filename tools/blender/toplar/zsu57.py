# ZSU-57-2 (1955) kundağı motorlu uçaksavar: T-54'ten türetilmiş şasi (yanda dört yürüyüş tekeri, dönüş makarası yok), büyük
# açık üstlü taret, iki 57 mm S-68 topu (S-60 otomatiği), arkada boş kovan sepeti. Ölçüler, yerleşim ve kararlar:
# S/arac/cikti/zsu57/plan.md; gerçek veriler ve kaynaklar S/arac/veri/zsu57.md. Ortak parçalar (palet, T-54 yürüyüş takımı,
# lambalar, aletler): _sovpalet.py.
# Eksenler: x yan (+x aracın solu), y yukarı, z ileri; y=0 paletin altı; köken taretin dönüş ekseni.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bmesh
from mathutils import Vector, Matrix
from toplar_kit import *
from _sovpalet import *

BOYA = 0x4E5B33        # 4BO haki yeşil (ABTU 1939'da tank fabrikalarına getirdi, yansıtma katsayısı 0,10–0,13: tankarchives.com,
                       # Pasholok; AMMO "Russian Greens": 1956'ya dek); ZSU-57-2 1955–60 yapımı, geçiş döneminde (veri/zsu57.md)
PRIMER = 0x6A3B2B      # kırmızı-kahve astar
DUST = 0x8E836C        # kuru toprak tozu
MUD = 0x4A3F31         # yaş çamur
RUST = 0x6B3A1E
WEAR = 1.15                        # sahada yıllarca kullanılmış (ilk pişirme fazla temiz duruyordu)
SOOT = 0.75
LOD_TRIS = (28000, 4500)              # orta ayrıntı bütçenin üst ucunda: 26 binde tekerlerin dış yüzü bozuluyordu

GX = 0.27                          # topların yanal yeri
PITCH = (0.0, 1.86, 0.66)          # muylu ekseni (85°'de kama gövdeleri taret sepetine sığar)
TIP = (GX, 0.0, 4.58)
TIPS = [(GX, 0.0, 4.58), (-GX, 0.0, 4.58)]
ELEV = (-5.0, 85.0)
RECOIL = (0.35, 0.35)              # S-60: 325–370 mm

# ---------------------------------------------------------------- ölçüler (plan.md)
HX = 0.99                          # gövde yan levhalarının dış yüzü
YR = 1.48                          # gövde tavanı
YB = 0.425                         # gövde altı (yerden yükseklik)
HPROF = [(3.05, 0.86), (2.05, YR), (-2.96, YR), (-3.17, 0.86), (-2.95, YB), (2.45, YB)]   # (z, y) saat yönü tersi
FY = 1.14                          # çamurluk üstü
FX = 1.635                         # çamurluk dış kenarı
RING = 0.96                        # tavandaki taret deliği
TXC = 1.32                         # palet ortası
SPEC = TrackSpec()
RW = 0.415
YW = SPEC.grouser + SPEC.eout + SPEC.ein + RW      # 0,46
ZW = (1.82, 0.60, -0.64, -1.78)
ZI, YI, RI = 2.63, 0.74, 0.28
ZS, YS = -2.58, 0.59
Y0T, Y1T, TW = 1.51, 2.38, 0.013   # taret dibi, üstü, sac
BASK = 0.94                        # taret sepeti dış yarıçapı
YBF = 0.755                        # sepet tabanı
YTF = 1.525                        # taret döşemesi üstü

INT = INT_C                        # iç yüzlerin beyaz emayesi
SW = 0xD6D0BA                      # nişangâh düzeninin beyaz boyası
D = 0x2E3133                       # koyu çelik (mekanizma)
CASE = BRASS_C
PROJ = 0x3A3D3F
FUZE = 0xA9A49A
TARP = 0x5E5A40                    # brezent
HAND = 0x4E5B34                    # BOYA'nın bir eşi: elle aşınan tutamaklar (paint kancası tanır)
FUEL = 0x4E5C33                    # BOYA'nın eşi: yakıt deposu (dolum çevresinde yakıt lekesi)
MESH_C = 0x4F5B33                  # BOYA'nın eşi: sepetin tel örgüsü (paint kancası baklava örgü çizer)
GRILLES = ((-2.08, -1.58, 9), (-2.90, -2.46, 8))   # güverte ızgaraları: (z0, z1, kanat sayısı)
GW = 0.045                         # ızgara çerçevesinin lama eni


def mir(s, p):
    return (s * p[0], p[1], p[2])


def zy_inward(a, b):
    """Saat yönü tersi gövde kesitinde a→b kenarının içe bakan birim normali (z, y)."""
    d = Vector((b[0] - a[0], b[1] - a[1])).normalized()
    return Vector((-d.y, d.x))


def slab(g, a, b, t, x0, x1, col=None, cls=PAINT, lvl=None, pat=None):
    """Gövde kesitinin a→b kenarında, x0..x1 boyunca t kalınlığında levha (dış yüz kenarın üstünde, kalınlık içe)."""
    n = zy_inward(a, b)
    a2 = (a[0] + n.x * t, a[1] + n.y * t)
    b2 = (b[0] + n.x * t, b[1] + n.y * t)
    P = [(x0, a[1], a[0]), (x1, a[1], a[0]), (x1, a2[1], a2[0]), (x0, a2[1], a2[0]),
         (x0, b[1], b[0]), (x1, b[1], b[0]), (x1, b2[1], b2[0]), (x0, b2[1], b2[0])]
    hexa(g, P, col, cls, lvl=lvl, pat=pat)


def on_glacis(t):
    """Üst glasi üstünde nokta (t=0 burun, 1 tavan önü) ve dış normal."""
    a, b = Vector(HPROF[0]), Vector(HPROF[1])
    p = a.lerp(b, t)
    n = -zy_inward(HPROF[0], HPROF[1])
    return p, n


# ================================================================ gövde
def hull(g):
    # yan levhalar (13 mm), glasi, tavan (taret deliği), arka levhalar, alt
    for s in (-1, 1):
        x0, x1 = (HX - 0.015, HX) if s > 0 else (-HX, -HX + 0.015)
        prism(g, HPROF, x0, x1, 'zy')
    n = len(HPROF)
    for i in range(n):
        a, b = HPROF[i], HPROF[(i + 1) % n]
        if i == 1:
            continue                                   # tavan ayrı (taret deliği)
        slab(g, a, b, 0.02, -HX + 0.015, HX - 0.015)
    for sz in (1, -1):
        arc_ = [(RING * math.cos(math.pi * k / 28), sz * RING * math.sin(math.pi * k / 28)) for k in range(29)]
        zend = 2.05 if sz > 0 else -2.96
        plate(g, [(HX, 0.0)] + arc_ + [(-HX, 0.0), (-HX, zend), (HX, zend)], [], YR - 0.016, YR, 'xz')
    # burun: üst ve alt glasinin birleştiği kalın kiriş (döküm burun)
    cyl(g, (0, 0.86, 3.03), 0.03, 2 * HX - 0.01, 'x', n=10)
    # taret yatağı bileziği (tavanda) ve iç kenarı
    lathe_s(g, (0, 0, 0), 'y', [(RING, YR - 0.10), (RING, YR + 0.012), (RING + 0.012, YR + 0.02), (RING + 0.075, YR + 0.02),
                                (RING + 0.085, YR + 0.008), (RING + 0.085, YR)], n=56, sectors=8)
    with g.lvl(2):
        for k in range(24):
            a = 2 * math.pi * (k + 0.5) / 24
            nut(g, ((RING + 0.06) * math.sin(a), YR + 0.02, (RING + 0.06) * math.cos(a)), (0, 1, 0), 0.02)
    # kaynak dikişleri: tavan kenarları, glasi kenarları, yan levha üst kenarı
    with g.lvl(1):
        for s in (-1, 1):
            weld(g, [(s * HX, YR, 2.05), (s * HX, YR, -2.96)])
            weld(g, [(s * HX, 0.86, 3.05), (s * HX, YR, 2.05)])
            weld(g, [(s * HX, YR, -2.96), (s * HX, 0.86, -3.17)])
        weld(g, [(-HX, YR, 2.05), (HX, YR, 2.05)])
        weld(g, [(-HX, YR, -2.96), (HX, YR, -2.96)])


def fenders(g):
    for s in (-1, 1):
        xa, xb = (HX, FX) if s > 0 else (-FX, -HX)
        boxr(g, xa, xb, FY - 0.006, FY, -2.80, 2.06)
        # dış kenarda aşağı kıvrık şerit
        boxr(g, s * (FX - 0.004), s * FX, FY - 0.06, FY, -2.80, 2.06)
        # ön çamurluk: 2,40'tan öne doğru eliptik iniş (0,72 m'de 0,34 m), üç pres kaburga ve dışta aşağı kıvrık kenar kesitin
        # içinde (eğimde de yüzeyi izler)
        path = [(0.0, FY - 0.003, 2.05), (0.0, FY - 0.003, 2.25)]
        for k in range(17):
            th = math.radians(80.0) * k / 16
            path.append((0.0, FY - 0.003 - 0.41 * (1 - math.cos(th)), 2.40 + 0.731 * math.sin(th)))
        top_ = [(0.0, 0.0)]
        for xr in (0.16, 0.32, 0.48):
            top_ += [(xr - 0.032, 0.0), (xr - 0.016, 0.011), (xr + 0.016, 0.011), (xr + 0.032, 0.0)]
        top_ += [(0.585, 0.0), (0.618, -0.009), (0.637, -0.028), (0.645, -0.052), (0.645, -0.06)]
        bot_ = [((x - 0.005) if x > 0.63 else x, y - 0.005) for (x, y) in top_]
        sec = [(s * x, y) for (x, y) in top_ + bot_[::-1]]
        if s < 0:
            sec = sec[::-1]
        with g.at(Tr(s * HX, 0, 0)):
            sweep(g, path, sec, up=(0, 1, 0))
        # arka: çamurluk 2,80'den sonra çeyrek elipsle aşağı kıvrılır (0,36 m'de 0,24 m), ucunda piyano menteşeli büyük çamur sacı
        # zincir dişlisinin ortasının altına dek sarkar (w_zsu02)
        rpath = [(0.0, FY - 0.003, -2.70), (0.0, FY - 0.003, -2.80)]
        for k in range(1, 11):
            th = math.radians(90.0) * k / 10
            rpath.append((0.0, FY - 0.003 - 0.24 * (1 - math.cos(th)), -2.80 - 0.36 * math.sin(th)))
        rt_ = [(0.0, 0.0), (0.585, 0.0), (0.618, -0.009), (0.637, -0.028), (0.645, -0.052), (0.645, -0.06)]
        rb_ = [((x - 0.005) if x > 0.63 else x, y - 0.005) for (x, y) in rt_]
        # yol −z yönünde: kesitin yerel u'su −x'e düşer (öndekinin tersi), bu yüzden yan işareti ters
        rsec = [(-s * x, y) for (x, y) in rt_ + rb_[::-1]]
        if s > 0:
            rsec = rsec[::-1]
        with g.at(Tr(s * HX, 0, 0)):
            sweep(g, rpath, rsec, up=(0, 1, 0))
        yh, zh = FY - 0.003 - 0.24, -3.16
        boxr(g, s * (HX + 0.025), s * (FX - 0.012), 0.34, yh - 0.012, zh - 0.006, zh)
        with g.lvl(1):
            hinge(g, (s * (HX + FX) / 2, yh - 0.01, zh - 0.008), (1, 0, 0), 0.011, FX - HX - 0.07, knuckles=6)
            # sacın alt kenarında katlanmış pervaz, ortada dikey kaburga
            boxr(g, s * (HX + 0.025), s * (FX - 0.012), 0.34, 0.37, zh - 0.012, zh - 0.006)
            boxr(g, s * ((HX + FX) / 2 - 0.02), s * ((HX + FX) / 2 + 0.02), 0.37, yh - 0.03, zh - 0.010, zh - 0.006)
        # çamurluk taşıyıcıları (üçgen kulaklar)
        with g.lvl(1):
            for z in (1.35, 0.15, -1.05, -2.25):
                prism(g, [(s * HX, FY - 0.006), (s * (HX + 0.36), FY - 0.006), (s * HX, FY - 0.20)], z - 0.004, z + 0.004, 'xy')


def running_gear(g):
    """İki yanda: dört yürüyüş tekeri ve burulma kolları, ön ve arka amortisörler, tamponlar, avara ve gergi krankı, zincir
    dişlisi ve son dişli kutusu, palet."""
    # alt yol: zincir dişlisi → tekerlerin altı → avara; üst yol tekerlerin tepesine oturur, aralarında sarkar (dönüş makarası yok)
    nodes = [((ZS, YS), ('S', 14), 0.0)]
    for z in ZW[::-1]:
        nodes.append(((z, YW), RW + SPEC.ein, 0.0))
    nodes.append(((ZI, YI), RI + SPEC.ein, 0.0))
    top = [((z, YW + RW + SPEC.ein), sg) for z, sg in zip(ZW, (0.010, 0.030, 0.034, 0.030))] + [(None, 0.008)]
    pins, pitch, nd = track_pins(nodes, SPEC, top=top)
    Rp = nd[0][1]
    phase = sprocket_phase(pins, (ZS, YS), Rp)
    for s in (-1, 1):
        xc = s * TXC
        for i, z in enumerate(ZW):
            # iç disk, iç bandaj ve delikler düzey 2: orta ayrıntıda görünmezler, kalan üçgenler dış diske kalır (düzey 0+1
            # 94 bindi, 26 bine indirirken tekerlerin dış yüzü bozuluyordu)
            roadwheel_t54(g, xc, s, (z, YW), R=RW, lvl_inner=2, lvl_holes=2)
            arm_t54(g, xc, s, (z, YW), s * HX)
            if i in (0, 3):
                shock_t54(g, xc, s, (z, YW), s * HX)
            bumpstop(g, s, z + 0.30, YW + 0.33, s * HX)
        idler_t54(g, xc, s, (ZI, YI), R=RI, crank_to=(ZI + 0.25, YI + 0.10), lvl_inner=2)
        sprocket_t54(g, xc, s, (ZS, YS), Rp, 14, phase, hub_x=s * HX)
        track(g, xc, s, pins, SPEC)
    return len(pins), pitch


# ================================================================ önde, tavanda ve arkada ayrıntılar
def glacis_frame():
    """Üst glasi çerçevesi: köken burun (x=0), yerel x yan, y glasi boyunca yukarı (tavana), z dış normal."""
    A, B = Vector(HPROF[0]), Vector(HPROF[1])
    d = (B - A).normalized()
    v = Vector((0, d.y, d.x))
    w = Vector((1, 0, 0)).cross(v)
    M = Matrix.Identity(4)
    for r_ in range(3):
        M[r_][0], M[r_][1], M[r_][2] = (1, 0, 0)[r_], v[r_], w[r_]
    return Tr(0, A.y, A.x) @ M, (B - A).length


def front(g):
    """Glasi: sürücü kapağı (önde solda, üstten menteşeli) ve periskobu, sağda kafesli far, solda karartma lambası, alt glaside
    yedek bakla (kılavuz dişi dışta), çeki kancaları, sağ kancadan çamurluğa uzanan çeki halatı, tavan köşelerinde kaldırma
    halkaları (Kubinka, Parola ve Polonya örnekleri; dalga kıranı yok)."""
    MG, LG = glacis_frame()
    with g.at(MG):
        # sürücü kapağı: kenarı kalın levha, iki menteşe, tutamak, kilit; üstünde periskop başlığı
        plate(g, rrect(0.27, 0.68, 0.87, 1.10, 0.04, 3), [], 0.0, 0.022, 'xy', bev=0.005)
        with g.lvl(1):
            plate(g, rrect(0.31, 0.72, 0.83, 1.06, 0.03, 2), [], 0.022, 0.028, 'xy', bev=0.003)
            for x in (0.33, 0.68):
                hinge(g, (x + 0.05, 1.115, 0.018), (1, 0, 0), 0.016, 0.10, knuckles=3)
                box(g, (x + 0.05, 1.075, 0.026), (0.07, 0.07, 0.012))
            tube(g, [(0.49, 0.78, 0.022), (0.50, 0.78, 0.07), (0.64, 0.78, 0.07), (0.65, 0.78, 0.022)], 0.009, HAND, PAINT, n=6)
            box(g, (0.79, 0.89, 0.034), (0.05, 0.08, 0.02), D, STEEL)
            # periskop başlığı (kapağın üst kenarı ile tavan arasında, camı öne)
            box(g, (0.525, LG - 0.045, 0.045), (0.20, 0.09, 0.09), bev=0.012)
            box(g, (0.525, LG - 0.045 - 0.046, 0.05), (0.15, 0.004, 0.05), GLASS_C, GLASS)
            box(g, (0.525, LG - 0.07, 0.095), (0.23, 0.13, 0.006), bev=0.002)
        with g.lvl(2):
            for (x, y) in ((0.30, 0.71), (0.84, 0.71), (0.30, 1.07), (0.84, 1.07), (0.57, 0.70)):
                nut(g, (x, y, 0.022), (0, 0, 1), 0.016)
        # glasi ortasında küçük kaldırma halkası
        with g.lvl(1):
            box(g, (0.0, 0.92, 0.012), (0.06, 0.08, 0.024), bev=0.006)
            torus(g, (0.0, 0.92, 0.024), 'x', 0.03, 0.010, n=12, m=6, a0=math.pi / 2, a1=math.pi * 1.5)
    # alt glasi: ortada yedek bakla (kılavuz dişi dışa bakar), kelepçe ve cıvata
    A, Cb = Vector(HPROF[0]), Vector(HPROF[5])
    al = (A - Cb).normalized()                        # alttan buruna
    out_l = Vector((al.y, -al.x))                     # (z, y) dış normal: öne-aşağı
    p = A.lerp(Cb, 0.27)
    nrm3 = Vector((0, out_l.y, out_l.x))
    M = Matrix.Identity(4)
    X, A_, N_ = Vector((-1, 0, 0)), Vector((0, al.y, al.x)), -nrm3
    for r_ in range(3):
        M[r_][0], M[r_][1], M[r_][2] = X[r_], A_[r_], N_[r_]
    c = Vector((0, p.y, p.x)) + nrm3 * 0.0335
    spare_link(g, Tr(*c) @ M, SPEC, lvl=0)
    with g.lvl(1):
        cb = c + nrm3 * 0.06
        with g.at(Tr(*cb) @ M):
            box(g, (0, 0, 0), (0.34, 0.035, 0.016), D, STEEL)
        cylp(g, tuple(Vector((0, p.y, p.x)) + nrm3 * 0.005), tuple(cb + nrm3 * 0.02), 0.012, STEEL_C, STEEL, n=6)
        with g.lvl(2):
            nut(g, tuple(cb + nrm3 * 0.008), tuple(nrm3), 0.03)
    # çeki kancaları (burnun iki yanında)
    for s in (-1, 1):
        c = (s * 0.72, 0.80, 3.05)
        box(g, (c[0], c[1], c[2] + 0.02), (0.14, 0.16, 0.10), bev=0.015)
        with g.at(Tr(c[0], c[1] - 0.02, c[2] + 0.10)):
            torus(g, (0, 0, 0), 'x', 0.065, 0.024, n=16, m=6, a0=-math.pi * 0.95, a1=math.pi * 0.35)
        with g.lvl(1):
            cylp(g, (c[0] - 0.05, c[1] + 0.05, c[2] + 0.075), (c[0] + 0.05, c[1] + 0.05, c[2] + 0.075), 0.012, STEEL_C, STEEL, n=8)
    # çeki halatı: sağ kancadan glasinin sağ kenarından yukarı, sağ çamurluğa
    pts = [(-0.72, 0.72, 3.16), (-0.80, 0.86, 3.12), (-0.93, 1.10, 2.72), (-0.97, 1.28, 2.45), (-1.10, FY + 0.03, 2.30),
           (-1.25, FY + 0.02, 2.06), (-1.30, FY + 0.02, 1.90)]
    tow_cable(g, pts, eyes=True)
    with g.lvl(1):
        for (x, y, z) in ((-0.93, 1.08, 2.70), (-1.25, FY + 0.01, 2.06)):
            box(g, (x, y, z), (0.07, 0.04, 0.05), D, STEEL)
    # sağ ön far (glasinin üst köşesinde, kafesli) ve sol karartma lambası
    yg = lambda z: 0.86 + (3.05 - z) * 0.62
    headlamp(g, (-0.84, 1.52, 2.24), (0, 0, 1), r=0.085, L=0.12, stalk=0.04, cover=False)
    boxr(g, -0.90, -0.78, yg(2.26) - 0.01, 1.44, 2.12, 2.26, bev=0.008)
    lamp_cage(g, (-0.84, 1.52, 2.26), (0, 0, 1), 0.24, 0.22, 0.20)
    with g.lvl(1):
        headlamp(g, (0.93, 1.50, 2.13), (0, 0, 1), r=0.045, L=0.07, stalk=0.03, cover=True)
        boxr(g, 0.89, 0.97, yg(2.17) - 0.01, 1.455, 2.08, 2.17, bev=0.006)
        cable(g, (-0.84, 1.42, 2.13), (-0.70, YR + 0.004, 1.95), 0.01, 0.006)
    # kaldırma halkaları (arka tavan köşeleri; öndekiler sepetin süpürdüğü alanda olurdu, glasidekiyle yetinildi)
    with g.lvl(1):
        for (x, z) in ((-0.86, -2.70), (0.86, -2.70)):
            box(g, (x, YR + 0.015, z), (0.05, 0.03, 0.08), bev=0.006)
            torus(g, (x, YR + 0.03, z), 'x', 0.03, 0.010, n=12, m=6, a0=0, a1=math.pi)


def deck(g):
    """Motor güvertesi: iki enine panjurlu ızgara (hava girişi ve çıkışı), aralarında cıvatalı şanzıman kapağı, dolum kapakları,
    soldaki hava süzgeci kapağı."""
    for (z0, z1, nsl) in GRILLES:
        # çerçeve: dört lama (eskiden dolu levhaydı: kanatlar üstünden taşıyor, orta ayrıntıda kara dikdörtgen oluyordu); içinde
        # kara dip ve 17° eğik, birbirinin üstüne binen panjur kanatları (her kanadın kenarı bir sonrakine gölge düşer). Üstteki
        # ince tel örgü çizilmedi: 25 mm göz 80 px/m dokuda çözülmüyor, bulanık şerit oluyordu. Taret ve sepet tavası üstünden
        # geçer (tepe < 1,505).
        for (xa, xb, za, zb) in ((-0.86, 0.86, z0, z0 + GW), (-0.86, 0.86, z1 - GW, z1), (-0.86, -0.86 + GW, z0 + GW, z1 - GW),
                                 (0.86 - GW, 0.86, z0 + GW, z1 - GW)):
            boxr(g, xa, xb, YR, YR + 0.022, za, zb)
        boxr(g, -0.86 + GW, 0.86 - GW, YR, YR + 0.003, z0 + GW, z1 - GW, WIN_C, BLACK)
        pz = (z1 - z0 - 2 * GW) / nsl
        with g.lvl(1):
            for k in range(nsl):
                z = z0 + GW + pz * (k + 0.5)
                box(g, (0, YR + 0.0115, z), (1.72 - 2 * GW, 0.005, pz * 1.06), None, PAINT, M=Rx(-0.30))
        with g.lvl(2):
            for x in (-0.82, -0.41, 0.0, 0.41, 0.82):
                for z in (z0 + GW / 2, z1 - GW / 2):
                    nut(g, (x, YR + 0.022, z), (0, 1, 0), 0.016)
    # şanzıman kapağı ve tutamakları
    plate(g, rrect(-0.75, -2.42, 0.75, -2.12, 0.03, 2), [], YR, YR + 0.012, 'xz', bev=0.003)
    with g.lvl(1):
        for x in (-0.45, 0.45):
            tube(g, [(x - 0.07, YR + 0.012, -2.27), (x - 0.06, YR + 0.05, -2.27), (x + 0.06, YR + 0.05, -2.27), (x + 0.07, YR + 0.012, -2.27)],
                 0.008, HAND, PAINT, n=6)
    with g.lvl(2):
        for k in range(10):
            x = -0.72 + 1.44 * k / 9
            nut(g, (x, YR + 0.012, -2.40), (0, 1, 0), 0.016)
            nut(g, (x, YR + 0.012, -2.14), (0, 1, 0), 0.016)
    # dolum kapakları (sağda yakıt ve yağ, solda su), hava süzgeci kapağı (sol)
    for (x, z, r) in ((-0.72, -1.30, 0.07), (-0.72, -2.27, 0.06), (0.72, -2.27, 0.06)):
        cyl(g, (x, YR + 0.005, z), r + 0.02, 0.010, 'y', n=16)
        cyl(g, (x, YR + 0.013, z), r, 0.010, 'y', FUEL if x < 0 else None, n=16)
        with g.lvl(1):
            box(g, (x, YR + 0.021, z), (r * 1.6, 0.006, 0.02), bev=0.002)
        g.oil.append(((x, YR + 0.02, z), 0.22 if x < 0 else 0.12))
    with g.lvl(1):
        lathe(g, (0.55, YR, -1.30), 'y', [(0.14, 0.0), (0.14, 0.012), (0.12, 0.020), (0.0, 0.024)], n=20)
        with g.lvl(2):
            nut_ring(g, (0.55, YR + 0.012, -1.30), (0, 1, 0), 0.12, 8, 0.016)


def rear(g):
    """Arka levha: cıvatalı şanzıman erişim kapağı, iki stop lambası, iki çeki kancası, çeki halatı, levye ve kazma sapı."""
    a, b = HPROF[2], HPROF[3]
    n = -zy_inward(a, b)                                    # dış normal (z, y)
    up = Vector((a[0] - b[0], a[1] - b[1])).normalized()   # levha boyunca yukarı
    c0 = Vector(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2))
    nrm = (0, n.y, n.x)
    upv = (0, up.y, up.x)
    with g.at(basis((0, c0.y, c0.x), nrm, upv)):
        # basis: yerel x = y × z; dış normal −z'ye bakarken yerel +x aracın SAĞI: kapak aracın solunda (yerel −x)
        cx_, w_, h_ = -0.18, 0.27, 0.22
        bell = [(cx_ - w_, -h_), (cx_ + w_, -h_)]
        for k in range(9):
            t = math.pi * k / 8
            bell.append((cx_ + w_ * math.cos(t), h_ * 0.35 + (h_ * 0.65) * math.sin(t)))
        plate(g, bell, [], 0.0, 0.014, 'xy', bev=0.004)
        with g.lvl(1):
            box(g, (cx_, -h_ + 0.06, 0.03), (0.10, 0.02, 0.03), HAND, PAINT)
        with g.lvl(2):
            for (bx, by) in bell[::1]:
                ux, uy = bx - cx_, by
                L_ = math.hypot(ux, uy) or 1.0
                nut(g, (bx - 0.03 * ux / L_, by - 0.03 * uy / L_, 0.014), (0, 0, 1), 0.016)
        with g.lvl(1):
            taillight(g, (0.80, 0.22, 0.0), (0, 0, 1))
            taillight(g, (-0.80, 0.22, 0.0), (0, 0, 1))
            # konvoy lambası (aracın sağ üst köşesi): yuvarlak beyaz camlı küçük lamba, kulaklı ayak
            cylp(g, (0.66, 0.24, 0.0), (0.66, 0.24, 0.07), 0.028, D, PAINT, n=12)
            cyl(g, (0.66, 0.24, 0.071), 0.02, 0.004, 'z', LENS_C, GLASS, n=12)
            box(g, (0.66, 0.24 - 0.04, 0.02), (0.03, 0.05, 0.04), None, PAINT)
    for s in (-1, 1):
        c = (s * 0.70, 0.78, -3.13)
        box(g, (c[0], c[1], c[2] - 0.02), (0.14, 0.16, 0.10), bev=0.015)
        with g.at(Tr(c[0], c[1] - 0.02, c[2] - 0.10)):
            torus(g, (0, 0, 0), 'x', 0.065, 0.024, n=16, m=6, a0=math.pi * 0.05, a1=math.pi * 1.35)
    tow_cable(g, [(-0.70, 0.70, -3.25), (-0.40, 0.66, -3.25), (0.0, 0.64, -3.24), (0.40, 0.66, -3.25), (0.70, 0.70, -3.25)])
    # levye ve kazma (arka levhanın üst kısmında, kelepçeli)
    with g.lvl(1):
        p0 = Vector((-0.85, 1.36, -3.015))
        crowbar(g, (-0.85, 1.36, -3.02), (0.60, 1.36, -3.02), r=0.016)
        for x in (-0.55, 0.30):
            box(g, (x, 1.36, -3.01), (0.05, 0.05, 0.04), D, STEEL)


def stowage(g):
    """Çamurluklardaki yükler: sağda üç yakıt deposu ve küçük kutu; solda iki uzun alet kutusu, küçük kutu, egzoz çıkışı, kürek ve
    balta."""
    # sağ çamurluk: yakıt depoları (yuvarlak kenarlı, ortada pres kuşak, üstte dolum kapağı, iki kayış)
    for (z0, z1) in ((-2.72, -1.85), (-1.80, -0.95), (0.67, 1.80)):
        zc, L = (z0 + z1) / 2, z1 - z0
        box(g, (-1.32, FY + 0.135, zc), (0.47, 0.27, L), FUEL, bev=0.04, seg=2)
        with g.lvl(1):
            box(g, (-1.32, FY + 0.135, zc), (0.478, 0.03, L - 0.06), FUEL)
            cyl(g, (-1.32, FY + 0.278, zc + L / 2 - 0.16), 0.055, 0.03, 'y', FUEL, n=14)
            box(g, (-1.32, FY + 0.297, zc + L / 2 - 0.16), (0.07, 0.012, 0.016), FUEL)
            for dz in (-L / 2 + 0.16, L / 2 - 0.32):
                sweep(g, [(-1.565, FY, zc + dz), (-1.565, FY + 0.275, zc + dz), (-1.075, FY + 0.275, zc + dz), (-1.075, FY, zc + dz)],
                      [(-0.02, -0.002), (0.02, -0.002), (0.02, 0.004), (-0.02, 0.004)], D, STEEL, up=(0, 0, 1))
            tube(g, [(-1.10, FY + 0.04, z0 + 0.03), (-1.06, FY + 0.03, z0 - 0.02)], 0.012, STEEL_C, STEEL, n=6)
        g.oil.append(((-1.32, FY + 0.29, zc + L / 2 - 0.16), 0.20))
    box(g, (-1.32, FY + 0.10, 0.0), (0.46, 0.20, 0.40), bev=0.01)
    with g.lvl(1):
        hinge(g, (-1.55, FY + 0.20, 0.0), (0, 0, 1), 0.012, 0.36, knuckles=3)
        for dz in (-0.12, 0.12):
            box(g, (-1.095, FY + 0.15, dz), (0.012, 0.05, 0.03), HAND)
    # sol çamurluk: alet kutuları (kapak menteşesi dışta, iki mandal içte)
    for (z0, z1, h) in ((0.73, 1.92, 0.22), (-0.55, 0.71, 0.22), (-1.10, -0.58, 0.20), (-2.85, -1.80, 0.20)):
        zc, L = (z0 + z1) / 2, z1 - z0
        # gövde ve kapak tek kutu (kapak düzey 1'de ayrı levhayken orta ayrıntıda çöküyor, gövdenin ayıklanmış tepesi açılıp
        # kara görünüyordu); kapağın taşan kenarı dört ince lama
        boxr(g, 1.07, 1.58, FY, FY + h + 0.012, z0, z1, bev=0.003)
        with g.lvl(1):
            for (xa, xb, za, zb) in ((1.06, 1.07, z0 - 0.008, z1 + 0.008), (1.58, 1.59, z0 - 0.008, z1 + 0.008),
                                     (1.07, 1.58, z0 - 0.008, z0), (1.07, 1.58, z1, z1 + 0.008)):
                boxr(g, xa, xb, FY + h - 0.002, FY + h + 0.012, za, zb)
            hinge(g, (1.59, FY + h + 0.004, zc), (0, 0, 1), 0.011, L - 0.1, knuckles=3)
            for dz in (-L / 4, L / 4):
                box(g, (1.065, FY + h - 0.03, zc + dz), (0.012, 0.06, 0.04), HAND)
                cylp(g, (1.055, FY + h - 0.02, zc + dz - 0.02), (1.055, FY + h - 0.02, zc + dz + 0.02), 0.006, HAND, PAINT, n=6)
        with g.lvl(2):
            for dz in (-L / 2 + 0.05, L / 2 - 0.05):
                nut(g, (1.325, FY + h + 0.012, zc + dz), (0, 1, 0), 0.014)
    # egzoz çıkışı: gövde yanında panjurlu dikdörtgen ağız, çerçeve, altında çamurlukta ısı kalkanı
    ez0, ez1 = -1.75, -1.22
    boxr(g, HX, HX + 0.05, FY + 0.03, FY + 0.20, ez0, ez1, bev=0.008)
    boxr(g, HX + 0.05, HX + 0.052, FY + 0.05, FY + 0.18, ez0 + 0.02, ez1 - 0.02, 0x1A1714, BLACK)
    with g.lvl(1):
        for k in range(4):
            y = FY + 0.07 + 0.035 * k
            box(g, (HX + 0.05, y, (ez0 + ez1) / 2), (0.03, 0.006, ez1 - ez0 - 0.05), D, PAINT, M=Rz(0.5))
        boxr(g, HX + 0.05, HX + 0.40, FY, FY + 0.004, ez0 - 0.05, ez1 + 0.05, 0x3A3631, STEEL)
    # kürek ve balta (sol çamurlukta, kutuların dış yanında kelepçeli)
    with g.lvl(1):
        shovel(g, (1.61, FY + 0.06, -0.50), (0, 0, 1), (1, 0, 0), L=1.05)
        axe(g, (1.61, FY + 0.05, -2.80), (0, 0, 1), (1, 0, 0), L=0.62)
        for z in (-0.30, 0.30, -2.70, -2.35):
            box(g, (1.61, FY + 0.06, z), (0.05, 0.06, 0.03), D, STEEL)


# ================================================================ taret
def _smooth(u):
    u = min(1.0, max(0.0, u))
    return u * u * (3 - 2 * u)


XN, ZN, ZF, XS, ZR = 0.42, 1.02, 1.32, 1.30, -1.32      # oluk yarı eni, oluk dibi, ön, yan, arka
RCI, RCF, RCR = 0.12, 0.52, 0.50                       # planda köşe yarıçapları: oluk içi, ön, arka (köşeler 4 ve 3 yüzlü)


def tcontour():
    """Taret planı (açık şerit): sol oluk duvarının arka ucundan başlar, sol yanak, sol yan, arka, sağ yan, sağ yanak, sağ oluk
    duvarının arka ucunda biter (yukarıdan saat yönü). Döndürür [(x, z, nx, nz, r)]: içe bakan birim normal ve omuz yarıçapı
    (Kubinka önden: dikey yan duvar yüksekliğin ~%50'si, omuz ~0,4 m; yanaklar oluğa doğru dikleşir; arka omuz daha dar)."""
    P = []

    def line(p0, p1, step=0.10):
        n = max(1, int(math.dist(p0, p1) / step))
        for k in range(n):
            t = k / n
            P.append((p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t))

    def arc(c, R, a0, a1, step=0.05, n=None):
        n = n or max(2, int(abs(a1 - a0) * R / step))
        for k in range(n):
            a = a0 + (a1 - a0) * k / n
            P.append((c[0] + R * math.cos(a), c[1] + R * math.sin(a)))

    d = math.radians
    line((XN, ZN), (XN, ZF - RCI), 0.06)
    arc((XN + RCI, ZF - RCI), RCI, d(180), d(90), 0.03)
    line((XN + RCI, ZF), (XS - RCF, ZF))
    arc((XS - RCF, ZF - RCF), RCF, d(90), d(0), n=4)
    line((XS, ZF - RCF), (XS, ZR + RCR))
    arc((XS - RCR, ZR + RCR), RCR, d(0), d(-90), n=3)
    line((XS - RCR, ZR), (-XS + RCR, ZR))
    arc((-XS + RCR, ZR + RCR), RCR, d(-90), d(-180), n=3)
    line((-XS, ZR + RCR), (-XS, ZF - RCF))
    arc((-XS + RCF, ZF - RCF), RCF, d(180), d(90), n=4)
    line((-XS + RCF, ZF), (-XN - RCI, ZF))
    arc((-XN - RCI, ZF - RCI), RCI, d(90), d(0), 0.03)
    line((-XN, ZF - RCI), (-XN, ZN), 0.06)
    P.append((-XN, ZN))
    out = []
    for i, (x, z) in enumerate(P):
        a = P[max(0, i - 1)]
        b = P[min(len(P) - 1, i + 1)]
        tx, tz = b[0] - a[0], b[1] - a[1]
        L = math.hypot(tx, tz)
        tx, tz = tx / L, tz / L
        nx, nz = tz, -tx
        out.append((x, z, nx, nz, shoulder_r(x, z)))
    return out


def shoulder_r(x, z):
    if abs(abs(x) - XN) < 1e-6 and z < ZF - RCI + 1e-6:
        return 0.09
    if z > ZF - RCF - 1e-6:
        return 0.10 + 0.30 * _smooth((abs(x) - 0.56) / 0.45)
    return 0.40 - 0.10 * _smooth((ZR + RCR - z) / RCR)


SH_A = math.radians(40.0)              # omzun üst levhasının dikeyle açısı (Kubinka, Polonya: belirgin kırım çizgisi)


def shoulder_prof(r):
    """Taret duvarının dikey kesiti (o içe uzaklık, y): dikey duvar, küçük kırım (rb), 40° içe eğik düz levha, üstte kıvrık
    dudak (rt), açıklığın kenarı o=r'de. Döndürür [(o, y, no, ny)]: dış yüz noktası ve dış normali."""
    a = SH_A
    rb, rt = min(0.10, 0.25 * r), min(0.07, 0.18 * r)
    S = (r - rb * (1 - math.cos(a)) - rt * math.cos(a)) / math.sin(a)
    H = rb * math.sin(a) + S * math.cos(a) + rt * (1 - math.sin(a))
    y0 = Y1T - H
    pts = [(0.0, Y0T, -1.0, 0.0), (0.0, y0, -1.0, 0.0)]
    for k in (1, 2):
        f = a * k / 2
        pts.append((rb * (1 - math.cos(f)), y0 + rb * math.sin(f), -math.cos(f), math.sin(f)))
    o2 = rb * (1 - math.cos(a)) + S * math.sin(a)
    y2 = y0 + rb * math.sin(a) + S * math.cos(a)
    co, cy = o2 + rt * math.cos(a), y2 - rt * math.sin(a)
    for k in range(4):
        f = a + (math.pi / 2 - a) * k / 3
        pts.append((co - rt * math.cos(f), cy + rt * math.sin(f), -math.cos(f), math.sin(f)))
    return pts


def wall_o(r, y, inner=False):
    """Duvarın y yüksekliğindeki içe uzaklığı (dış ya da iç yüz)."""
    t = TW if inner else 0.0
    P = [(o - t * no, yy - t * ny) for (o, yy, no, ny) in shoulder_prof(r)]
    for (o0, y0), (o1, y1) in zip(P, P[1:]):
        if y0 <= y <= y1 and y1 > y0:
            return o0 + (o1 - o0) * (y - y0) / (y1 - y0)
    return P[-1][0] if y > P[-1][1] else P[0][0]


def shell_rows(c, inner):
    """Bir kontur noktasının dikey kesiti: [(x, y, z)] alttan üste."""
    x, z, nx, nz, r = c
    t = TW if inner else 0.0
    return [(x + nx * (o - t * no), yy - t * ny, z + nz * (o - t * no)) for (o, yy, no, ny) in shoulder_prof(r)]


def on_shell(C, x, z, lift=0.0):
    """Dış kabuk üstünde (x, z)'ye en yakın nokta: kontura içe uzaklık d omzun içindeyse eğik yüzey. Döndürür (nokta, dış normal)."""
    best = min(C, key=lambda c: (c[0] - x) ** 2 + (c[1] - z) ** 2)
    cx, cz, nx, nz, r = best
    dd = (x - cx) * nx + (z - cz) * nz
    pr = shoulder_prof(r)
    dd = min(max(dd, 0.0), r)
    y, no, ny = pr[-1][1], pr[-1][2], pr[-1][3]
    for (o0, y0, a0, b0), (o1, y1, a1, b1) in zip(pr[1:], pr[2:]):
        if o0 <= dd <= o1 and o1 > o0:
            t = (dd - o0) / (o1 - o0)
            y, no, ny = y0 + (y1 - y0) * t, a0 + (a1 - a0) * t, b0 + (b1 - b0) * t
            break
    nrm = Vector((nx * no, ny, nz * no)).normalized()
    p = Vector((cx + nx * dd, y, cz + nz * dd)) + nrm * lift
    return p, nrm


def turret_shell(g):
    C = tcontour()
    VO = [shell_rows(c, False) for c in C]
    VI = [shell_rows(c, True) for c in C]
    N, K = len(C), len(VO[0])

    def mk(quads, col, expect):
        bm = bmesh.new()
        for q, e in quads:
            f = bm.faces.new([bm.verts.new(p) for p in q])
            f.normal_update()
            if e is not None and f.normal.dot(Vector(e)) < 0:
                f.normal_flip()
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
        g.put(bm, col, PAINT)

    def nrm_out(i):
        return (-C[i][2], 0.0, -C[i][3])

    outer, inner, edge = [], [], []
    for i in range(N - 1):
        for k in range(K - 1):
            q = (VO[i][k], VO[i + 1][k], VO[i + 1][k + 1], VO[i][k + 1])
            ex, ez = nrm_out(i)[0] + nrm_out(i + 1)[0], nrm_out(i)[2] + nrm_out(i + 1)[2]
            frac = k / (K - 1)
            outer.append((q, (ex * (1 - frac), frac * 1.0 if k >= 2 else 0.0, ez * (1 - frac))))
            qi = (VI[i][k], VI[i][k + 1], VI[i + 1][k + 1], VI[i + 1][k])
            inner.append((qi, (-ex * (1 - frac), -frac if k >= 2 else 0.0, -ez * (1 - frac))))
        edge.append(((VO[i][0], VI[i][0], VI[i + 1][0], VO[i + 1][0]), (0, -1, 0)))
        ex, ez = C[i][2], C[i][3]
        edge.append(((VO[i][K - 1], VO[i + 1][K - 1], VI[i + 1][K - 1], VI[i][K - 1]), (ex, 0, ez)))
    for i in (0, N - 1):
        for k in range(K - 1):
            edge.append(((VO[i][k], VO[i][k + 1], VI[i][k + 1], VI[i][k]), (0, 0, -1)))
    mk(outer, None, None)
    mk(inner, INT, None)
    mk(edge, None, None)
    # Normal yönleri: dış yüzler (ilk kontur kenarından) dışa bakmalı
    return C, VO, VI


def turret(g):
    C, VO, VI = turret_shell(g)
    # döşeme (içten), oluk alt levhası
    # döşeme önde ve arkada iki parça (ortası delik tek levha UV'de içi boş ada olur): kontur sırasıyla iki yarıya bölünür
    floor = [(v[0][0], v[0][2]) for v in VI]
    nf = len(floor)
    ir = min((i for i in range(nf) if floor[i][0] > 0), key=lambda i: abs(floor[i][1]))
    il = min((i for i in range(nf) if floor[i][0] < 0), key=lambda i: abs(floor[i][1]))
    pa = [floor[(ir + k) % nf] for k in range((il - ir) % nf + 1)]
    pb = [floor[(il + k) % nf] for k in range((ir - il) % nf + 1)]
    for ch_ in (pa, pb):
        sz = 1.0 if sum(p[1] for p in ch_) > 0 else -1.0
        a0_, a1_ = math.atan2(ch_[-1][1], ch_[-1][0]), math.atan2(ch_[0][1], ch_[0][0])
        # yay iç çemberde zincirle aynı yarıdan dönmeli: ortası sz yönünde olan aday
        a1_ = min((a1_ + d for d in (-2 * math.pi, 0.0, 2 * math.pi) if abs(a1_ + d - a0_) < 2 * math.pi - 1e-6),
                  key=lambda a: -sz * math.sin((a0_ + a) / 2))
        arc_ = [(BASK * math.cos(a0_ + (a1_ - a0_) * k / 28), BASK * math.sin(a0_ + (a1_ - a0_) * k / 28)) for k in range(29)]
        plate(g, ch_ + arc_, [], Y0T, YTF, 'xz', INT)
    poly = [(-0.42, Y0T), (0.42, Y0T), (0.42, 1.70)]
    for sx in (1, -1):
        cx = sx * GX
        poly += [(cx + 0.075, 1.70), (cx + 0.075, 1.66)]
        for k in range(1, 8):
            a = -math.pi * k / 8
            poly.append((cx + 0.075 * math.cos(a), 1.66 + 0.075 * math.sin(a)))
        poly += [(cx - 0.075, 1.66), (cx - 0.075, 1.70)]
    poly.append((-0.42, 1.70))
    prism(g, poly, 1.007, 1.02, 'xy')
    with g.lvl(2):
        for x in (-0.39, -0.13, 0.13, 0.39):
            nut(g, (x, 1.545, 1.02), (0, 0, 1), 0.016)
        for sx in (-1, 1):
            for y in (1.58, 1.665):
                nut(g, (sx * 0.395, y, 1.02), (0, 0, 1), 0.016)
            for y in (1.62, 1.68):
                for dx in (-0.105, 0.105):
                    nut(g, (sx * GX + dx, y, 1.02), (0, 0, 1), 0.014)
    # taret sepeti (dönüş yatağının içinde, gövdeye iner)
    lathe(g, (0, 0, 0), 'y', [(0.0, YBF - 0.005), (BASK, YBF - 0.005), (BASK, Y0T), (BASK - 0.01, Y0T), (BASK - 0.01, YBF + 0.005),
                              (0.0, YBF + 0.005)], INT, n=48)
    with g.lvl(1):
        torus(g, (0, Y0T + 0.006, 0), 'y', BASK + 0.008, 0.012, INT, n=48, m=6)
    # üst kenarın kıvrık dudağı
    with g.lvl(1):
        top = [VO[i][-1] for i in range(len(VO))]
        tube(g, [(p[0], p[1] - TW / 2, p[2]) for p in top], 0.011, None, PAINT, n=6)
    # kaynak dikişleri: omuz başlangıcı, yanlarda dikey
    with g.lvl(1):
        seam = [VO[i][1] for i in range(len(VO)) if abs(C[i][0]) > 0.6]
        for s in (-1, 1):
            pts = [p for p in seam if p[0] * s > 0.6 and p[2] < 0.9]
            pts.sort(key=lambda p: -p[2])
            if pts:
                weld(g, [(p[0] + s * 0.004, p[1], p[2]) for p in pts])
            for z in (0.78, -0.82):
                weld(g, [(s * 1.304, Y0T + 0.02, z), (s * 1.304, shoulder_prof(0.40)[1][1] - 0.01, z)])
    turret_outside(g, C, VO)
    turret_inside(g)
    basket(g)


def turret_outside(g, C, VO):
    """Yan tutamaklar (ön köşeyi dolanan ve arka köşeye uzanan iki parça), üstte U tutamaklar, kaldırma halkaları, anten, arka
    duvarın cıvatalı levhası."""
    yb = 1.88
    for s in (-1, 1):
        idx = [i for i, c in enumerate(C) if c[0] * s > 0]
        for pick in (lambda c: abs(c[0]) >= 1.14 and c[1] >= 0.02, lambda c: abs(c[0]) >= 1.22 and c[1] <= -0.12):
            seg = [i for i in idx if pick(C[i])]
            if len(seg) < 2:
                continue
            pts = []
            for k, i in enumerate(seg):
                x, z, nx, nz, r = C[i]
                off = 0.0 if k in (0, len(seg) - 1) else 0.055
                pts.append((x - nx * off, yb, z - nz * off))
            # uçlar duvara dik kıvrılır
            x, z, nx, nz, r = C[seg[0]]
            pts[0] = (x - nx * 0.004, yb, z - nz * 0.004)
            pts.insert(1, (x - nx * 0.055, yb, z - nz * 0.055))
            x, z, nx, nz, r = C[seg[-1]]
            pts[-1] = (x - nx * 0.055, yb, z - nz * 0.055)
            pts.append((x - nx * 0.004, yb, z - nz * 0.004))
            tube(g, pts, 0.011, HAND, PAINT, n=6)
        with g.lvl(1):
            # üstteki U tutamak (arka yarıda, omzun üstünde)
            p0, n0 = on_shell(C, s * 1.08, -0.13)
            p1, n1 = on_shell(C, s * 1.08, -0.95)
            yu = p0.y
            tube(g, [(p0.x, yu - 0.01, -0.13), (p0.x, yu + 0.14, -0.15), (p0.x, yu + 0.16, -0.25), (p0.x, yu + 0.16, -0.83),
                     (p0.x, yu + 0.14, -0.93), (p0.x, yu - 0.01, -0.95)], 0.012, HAND, PAINT, n=6)
            for q, nq in ((p0, n0), (p1, n1)):
                with g.at(basis(tuple(q), tuple(nq), (0, 0, 1))):
                    box(g, (0, 0, 0.004), (0.05, 0.06, 0.012))
            # kaldırma halkaları (omuzda)
            for (x, z) in ((s * 0.86, 1.10), (s * 1.12, -1.06)):
                q, nq = on_shell(C, x, z)
                fw = (Vector((0, 0, 1)) - nq * nq.z).normalized()
                with g.at(basis(tuple(q), tuple(fw), tuple(nq))):      # yerel y yüzey normali, z ileri
                    box(g, (0, 0.012, 0), (0.06, 0.03, 0.10), bev=0.008)
                    torus(g, (0, 0.04, 0), 'x', 0.035, 0.012, n=12, m=6, a0=0, a1=math.pi)
    # anten (sağ omuzda, ortanın biraz önünde) ve yay tabanı
    q, nq = on_shell(C, -1.12, 0.30)
    with g.at(basis(tuple(q), (0, 1, 0), (0, 0, 1))):
        cyl(g, (0, 0, 0.03), 0.04, 0.08, 'z', n=12)
        with g.lvl(1):
            cyl(g, (0, 0, 0.09), 0.024, 0.05, 'z', RUBBER_C, RUBBER, n=10)
            cylp(g, (0, 0, 0.11), (0, -0.04, 1.70), 0.007, BLACK_C, BLACK, n=6, r2=0.003)
        with g.lvl(2):
            nut_ring(g, (0, 0, 0.0), (0, 0, 1), 0.052, 4, 0.014)
    # arka duvar: cıvatalı sökülebilir levha
    with g.lvl(2):
        for k in range(9):
            x = -0.68 + 1.36 * k / 8
            for y in (1.58, 1.94):
                nut(g, (x, y, ZR), (0, 0, -1), 0.018)
        for y in (1.70, 1.82):
            for x in (-0.68, 0.68):
                nut(g, (x, y, ZR), (0, 0, -1), 0.018)


def clip_round(g, p, d, n=8):
    """Basit 57 mm fişek (raf ve besleme için; yakından görünmeyen yerler): kovan, mermi, tapa."""
    M, _ = look(p, Vector(p) + Vector(d))
    with g.at(M):
        lathe(g, (0, 0, 0), 'z', [(0.0, 0.0), (0.0386, 0.0), (0.0374, 0.016), (0.0369, 0.272), (0.0312, 0.300), (0.0308, 0.348)],
              CASE, BRASS, n=n)
        lathe(g, (0, 0, 0), 'z', [(0.0308, 0.348), (0.0284, 0.43), (0.0255, 0.478), (0.0195, 0.508)], PROJ, PAINT, n=n)
        lathe(g, (0, 0, 0), 'z', [(0.0195, 0.508), (0.012, 0.535), (0.0, 0.548)], FUZE, BRIGHT, n=n)


def turret_inside(g):
    """Taretin içi: yan duvarlarda şarjör rafları, nişangâh kulesi ve paralelkenar çubukları, kovan oluğu, oturaklar, muylu
    yatakları, yükseliş dişli kutusu."""
    # muylu yatakları (yanakların içinde, döşemeden ve ön duvardan)
    for s in (-1, 1):
        x0, x1 = s * 0.615, s * 0.665
        prism(g, [(1.30, YTF), (0.70, YTF), (0.55, 1.78), (0.56, 1.95), (0.76, 1.98), (1.30, 1.76)], min(x0, x1), max(x0, x1), 'zy', bev=0.006)
        cyl(g, (s * 0.64, PITCH[1], PITCH[2]), 0.085, 0.11, 'x', n=20, bev=0.008)
        with g.lvl(2):
            nut_ring(g, (s * 0.696, PITCH[1], PITCH[2]), (s, 0, 0), 0.062, 6, 0.016)
    # yükseliş dişli kutusu ve el çarkı (sağ yatağın dışında)
    box(g, (-0.76, 1.70, 0.50), (0.16, 0.22, 0.26), D, PAINT, bev=0.01)
    with g.lvl(1):
        handwheel(g, (-0.86, 1.66, 0.40), (-1, 0, 0.3), 0.11, spokes=3)
        box(g, (0.76, 1.68, 0.55), (0.16, 0.24, 0.30), D, PAINT, bev=0.012)          # sol: dönüş-yükseliş güç ünitesi
        cyl(g, (0.76, 1.68, 0.36), 0.09, 0.10, 'z', D, PAINT, n=16)
    # kovan oluğu (topların arkasından sepete) ve taşıyıcı direği
    zf, zr = 0.26, -1.28
    open_box(g, -0.10, 0.10, 1.56, 1.70, zr, zf, 0.008, None, PAINT)
    with g.lvl(1):
        cylp(g, (0, 1.56, -0.40), (0, YBF, -0.40), 0.035, D, PAINT, n=10)
        cylp(g, (0, 1.56, 0.10), (0, YBF, 0.10), 0.03, D, PAINT, n=10)
    # nişangâh kulesi (beyaz), başı, enine paralelkenar çubukları
    box(g, (0, 1.89, -0.32), (0.13, 0.34, 0.13), SW, bev=0.01)
    box(g, (0, 2.12, -0.30), (0.26, 0.14, 0.22), SW, bev=0.02)
    with g.lvl(1):
        for sx in (-1, 1):
            cyl(g, (sx * 0.085, 2.10, -0.43), 0.075, 0.05, 'z', SW, n=20)
            for k in range(4):
                a = 2 * math.pi * k / 4 + 0.4
                cyl(g, (sx * 0.085 + 0.035 * math.cos(a), 2.10 + 0.035 * math.sin(a), -0.456), 0.016, 0.004, 'z', 0x2A2A28, BLACK, n=8)
        handwheel(g, (0.17, 2.08, -0.30), (1, 0, 0), 0.07, spokes=3, col=SW)
        handwheel(g, (-0.17, 2.08, -0.30), (-1, 0, 0), 0.07, spokes=3, col=SW)
    # paralelkenar çubukları (iki enine boru): nişangâh kulesinden iki nişancının nişangâh başlarına; uçları omzun eğik
    # duvarındaki kulaklara bağlı (Parola: krem beyazı boyalı)
    yc = (2.07, 2.13)
    xw = XS - wall_o(0.40, yc[1] + 0.03, inner=True)            # iç duvar (üst borunun biraz üstünde)
    for y in yc:
        cylp(g, (-(xw - 0.09), y, -0.12), (xw - 0.09, y, -0.12), 0.016, SW, PAINT, n=8)
    with g.lvl(1):
        for sx in (-1, 1):
            # nişancı nişangâh başı (göz merceği arkaya) ve duvar kulağı
            box(g, (sx * (xw - 0.13), 2.10, -0.12), (0.08, 0.13, 0.10), SW, bev=0.008)
            cyl(g, (sx * (xw - 0.13), 2.12, -0.19), 0.022, 0.05, 'z', 0x2A2A28, RUBBER, n=10)
            xo = XS - wall_o(0.40, 2.10, inner=True)
            box(g, (sx * (xo - 0.035), 2.10, -0.12), (0.07, 0.05, 0.05), SW)
        for x in (-0.55, 0.0, 0.55):
            cylp(g, (x, yc[0], -0.12), (x, yc[1], -0.12), 0.012, SW, PAINT, n=6)
        cylp(g, (0, 2.19, -0.30), (0, yc[1], -0.13), 0.02, SW, PAINT, n=8)
    # oturaklar: iki nişancı (arka köşeler), komutan (arka orta)
    with g.lvl(1):
        for sx in (-1, 1):
            seat(g, (sx * 0.62, 1.93, -0.74), yaw=0.0, w=0.34, d=0.30, back=0.25, post=0.40, cushion=True)
        seat(g, (0.0, 2.00, -1.06), yaw=0.0, w=0.34, d=0.30, back=0.0, post=0.47, cushion=True)
    # şarjör rafları (yan duvarlarda): beyaz çerçeve, 4'lü klipsler (mermi yukarı); duvarın eğik üst levhasına uymak için
    # tepeleri 12° içe yatık
    th = math.radians(12)
    for s in (-1, 1):
        with g.at(Tr(s * 1.135, YTF, 0.0) @ Rz(s * th)):
            for row, xr in enumerate((-0.055, 0.055)):
                for k in range(4):
                    z0 = -0.78 + 0.38 * k + (0.04 if row else 0.0)
                    for j in range(4):
                        clip_round(g, (s * xr, 0.02, z0 + 0.075 * j), (0, 1, 0))
                    with g.lvl(1):
                        boxr(g, s * xr - 0.045, s * xr + 0.045, 0.09, 0.11, z0 - 0.045, z0 + 0.27, SW)
                        boxr(g, s * xr - 0.045, s * xr + 0.045, 0.36, 0.375, z0 - 0.045, z0 + 0.27, SW)
            with g.lvl(1):
                for k in range(5):
                    z = -0.84 + 0.38 * k
                    boxr(g, -0.115, 0.115, 0.0, 0.42, z - 0.012, z + 0.012, SW)


def basket(g):
    """Arkadaki boş kovan sepeti (Polonya örneği w_zsu02, yakın kesit _is/k_sepet.png): taretin arka dibinden geriye uzanan sığ
    tava (köşebent çerçeve, altı tel örgü), üstünde tel örgü kafes: arkası dik, arka üst köşesi geniş yuvarlak, üstü taretin arka
    duvarının tepesine dek. İki yanda C biçimli boru çerçeve, arada üç yassı lama, yan panellerin lama çerçevesi, üst ön kenarda
    menteşe kulakları, tavanın arka kenarında mandallar. Tel örgü dokuda (paint: MESH_C, baklava örgü); üstte sarılı tente."""
    x0 = 0.90
    zt, yt0, yt1 = -1.93, 1.515, 1.60          # tava: arka kenar, dip, kenar üstü
    zr, yr, rc = -1.88, 1.96, 0.30            # kafesin arka yüzü, köşenin başladığı yükseklik, köşe yarıçapı
    ytop = yr + rc
    zfront = ZR + wall_o(0.30, ytop) - 0.012  # üstün öne vardığı yer (taretin eğik arka duvarı)
    prof = [(zr, yt1), (zr - 0.01, yr)]
    for k in range(1, 7):
        f = math.pi / 2 * k / 7
        prof.append((zr + rc - rc * math.cos(f), yr + rc * math.sin(f)))
    prof += [(zr + rc, ytop), (zfront, ytop)]
    # tava: köşebent çerçeve (arka ve yanlar, arka köşeleri pahlı: taret dönerken köşe sürücünün periskobuna değmesin,
    # süpürme yarıçapı 2,14 → 2,09 m), dipte örgü
    xe = x0 + 0.02
    outline = [(xe, ZR - 0.005), (xe, zt + 0.09), (xe - 0.12, zt), (-xe + 0.12, zt), (-xe, zt + 0.09), (-xe, ZR - 0.005)]
    with g.lvl(0):
        prism(g, [(x, z) for (x, z) in outline], yt0, yt0 + 0.004, 'xz', MESH_C)
        sweep(g, [(x, yt0 - 0.004, z) for (x, z) in outline], [(-0.003, 0.0), (0.035, 0.0), (0.035, 0.004), (0.003, 0.004),
                                                               (0.003, yt1 - yt0 + 0.004), (-0.003, yt1 - yt0 + 0.004)], None,
              PAINT, up=(0, 1, 0))
        # kafes örgüsü: arka, köşe ve üst tek levha; yanlar ayrı
        sweep(g, [(0.0, y, z) for (z, y) in prof], [(-0.0015, -x0), (0.0015, -x0), (0.0015, x0), (-0.0015, x0)], MESH_C, PAINT,
              up=(1, 0, 0))
        side = prof + [(ZR + wall_o(0.30, 2.10) - 0.012, 2.10), (ZR + 0.006, 1.98), (ZR + 0.006, yt1)]
        for sx in (-1, 1):
            prism(g, [(z, y) for (z, y) in side], sx * x0 - 0.0015, sx * x0 + 0.0015, 'zy', MESH_C)
    # yanlarda C borusu, arada yassı lamalar; yan panellerin lama çerçevesi
    for sx in (-1, 1):
        tube(g, [(sx * (x0 + 0.004), y, z) for (z, y) in prof], 0.016, None, PAINT, n=8, caps=True)
        sweep(g, [(sx * (x0 + 0.003), y, z) for (z, y) in side[len(prof) - 1:]], [(-0.02, -0.004), (0.02, -0.004), (0.02, 0.004),
                                                                                 (-0.02, 0.004)], None, PAINT, up=(1, 0, 0))
    for x in (-0.45, 0.0, 0.45):
        sweep(g, [(x, y, z) for (z, y) in prof], [(-0.0075, -0.016), (-0.0015, -0.016), (-0.0015, 0.016), (-0.0075, 0.016)], None,
              PAINT, up=(1, 0, 0))
    with g.lvl(1):
        # tavanın arka kenarında enine lama, üst ön kenarda menteşe kulakları
        sweep(g, [(-x0, yt1 + 0.03, zr - 0.002), (x0, yt1 + 0.03, zr - 0.002)], [(0.0, -0.02), (0.006, -0.02), (0.006, 0.02),
                                                                                  (0.0, 0.02)], None, PAINT, up=(0, 1, 0))
        for x in (-0.62, 0.0, 0.62):
            box(g, (x, ytop + 0.012, zfront + 0.03), (0.06, 0.024, 0.07), None, PAINT)
            cylp(g, (x - 0.035, ytop + 0.016, zfront + 0.055), (x + 0.035, ytop + 0.016, zfront + 0.055), 0.008, None, PAINT, n=8)
        # mandallar: ortada toplu kol, yanlarda kanca
        cylp(g, (0.0, yt1 + 0.005, zr - 0.02), (0.0, yt1 + 0.17, zr - 0.06), 0.008, STEEL_C, STEEL, n=6)
        cyl(g, (0.0, yt1 + 0.18, zr - 0.065), 0.018, 0.02, 'y', D, STEEL, n=10)
        for sx in (-1, 1):
            box(g, (sx * 0.62, yt1 - 0.02, zt - 0.012), (0.05, 0.05, 0.018), D, STEEL)
            cylp(g, (sx * 0.62, yt1 + 0.005, zt - 0.012), (sx * 0.62, yt1 + 0.11, zr - 0.012), 0.006, STEEL_C, STEEL, n=6)
        # taret arka duvarına bağlantı kulakları (tavanın önü)
        for sx in (-1, 1):
            box(g, (sx * x0, yt0 + 0.035, ZR - 0.02), (0.06, 0.05, 0.04), None, PAINT)
    # brezent rulosu (kafesin üst önünde, taretin eğik arka duvarına yaslanır) ve kayışları
    cz, cy = -1.40, ytop + 0.115
    lathe(g, (0, cy, cz), 'x', [(0.0, -0.80), (0.10, -0.81), (0.14, -0.78), (0.15, -0.55), (0.155, 0.0), (0.15, 0.55), (0.14, 0.78),
                                 (0.10, 0.81), (0.0, 0.80)], TARP, CANVAS, n=14, M=Sc(1, 0.78, 1.25), pat=P_WEAVE)
    with g.lvl(1):
        for x in (-0.42, 0.42):
            torus(g, (x, cy, cz), 'x', 0.165, 0.006, 0x3A3022, LEATHER, n=16, m=4, M=Sc(1, 0.80, 1.27))


# ================================================================ toplar
def gun_pitch(g, gx):
    """Bir topun beşik kovanı, muylu bloğu, toplayıcı, besleme masası ve üstündeki tarak (beşik ekseninde)."""
    s = 1 if gx > 0 else -1
    lathe(g, (gx, 0, 0), 'z', [(0.064, -0.05), (0.110, -0.05), (0.115, -0.03), (0.115, 0.96), (0.125, 0.975), (0.135, 0.98), (0.135, 1.04),
                              (0.125, 1.06), (0.105, 1.10), (0.064, 1.10), (0.064, 1.00)], n=28)
    box(g, (gx, 0.0, 0.07), (0.28, 0.27, 0.26), bev=0.02)
    # toplayıcı (namlunun altında, yarıktan geçer)
    cylp(g, (gx, -0.175, 0.20), (gx, -0.175, 0.98), 0.055, n=18)
    lathe(g, (gx, -0.175, 0), 'z', [(0.055, 0.98), (0.062, 0.985), (0.062, 1.01), (0.05, 1.025), (0.0, 1.03)], n=18)
    with g.lvl(1):
        for zz in (0.42, 0.80):
            boxr(g, gx - 0.05, gx + 0.05, -0.175 + 0.03, -0.085, zz - 0.025, zz + 0.025)
        cyl(g, (gx, -0.175, 1.04), 0.02, 0.02, 'z', D, STEEL, n=6)
    with g.lvl(2):
        bolt_ring(g, (gx, 0, 1.102), (0, 0, 1), 0.12, 8, 0.016)
        for zz in (0.42, 0.80):
            for sx in (-1, 1):
                hexnut(g, (gx + sx * 0.05, -0.12, zz), (sx, 0, 0), 0.014, washer=False)
    # besleme masası: alıcının üst dış kenarından dışa ve yukarı (60°), iki yan dudak ve dip dayanağı; üstünde 4'lü tarak
    a = math.radians(60)
    u = Vector((s * math.cos(a), math.sin(a), 0))      # masa boyunca (dışa-yukarı)
    nn = Vector((-s * math.sin(a), math.cos(a), 0))    # masanın üst yüz normali
    o = Vector((gx + s * 0.15, 0.16, 0))
    z0, z1 = -0.60, -0.10
    P = []
    for zz in (z0, z1):
        for (t, h) in ((0.0, 0.0), (0.30, 0.0), (0.30, -0.008), (0.0, -0.008)):
            q = o + u * t + nn * h
            P.append((q.x, q.y, zz))
    hexa(g, [P[0], P[1], P[2], P[3], P[4], P[5], P[6], P[7]])
    with g.lvl(1):
        for zz in (z0 + 0.03, z1 - 0.01):
            q0, q1 = o, o + u * 0.30
            P = []
            for (zq, d) in ((zz - 0.01, 0), (zz + 0.01, 0)):
                pass
            boxr(g, min(q0.x, q1.x), max(q0.x, q1.x), min(q0.y, q1.y), max(q0.y, q1.y) + 0.0, zz - 0.006, zz + 0.006)
        q = o + u * 0.30
        cylp(g, (q.x, q.y, z0), (q.x, q.y, z1), 0.012, n=8)
        for k in range(4):
            c = o + u * (0.045 + 0.08 * k) + nn * 0.04
            clip_round(g, (c.x, c.y, z0 + 0.03), (0, 0, 1), n=8)


def gun_recoil(g, gx):
    s = 1 if gx > 0 else -1
    # namlu (beşiğin içinden), namlu freni, ağız
    lathe(g, (gx, 0, 0), 'z', [(0.0, -0.10), (0.057, -0.10), (0.057, 1.43), (0.053, 2.38), (0.049, 3.38), (0.0465, 4.08), (0.050, 4.085),
                              (0.050, 4.165)], n=20)
    lathe(g, (gx, 0, 0), 'z', [(0.050, 4.165), (0.064, 4.17), (0.068, 4.19), (0.068, 4.555), (0.062, 4.575), (0.040, 4.58), (0.0285, 4.578),
                              (0.0285, 4.45), (0.0, 4.45)], n=20)
    with g.lvl(1):
        for j in range(5):
            for k in range(8):
                a = 2 * math.pi * (k + 0.5 * (j % 2)) / 8
                zz = 4.24 + 0.07 * j
                cyl(g, (gx + 0.0675 * math.cos(a), 0.0675 * math.sin(a), zz), 0.0115, 0.006, Vector((math.cos(a), math.sin(a), 0)),
                    0x15140F, BLACK, n=8)
    # alıcı kutusu (kama gövdesi)
    box(g, (gx, -0.005, -0.36), (0.30, 0.34, 0.60), bev=0.016)
    lathe(g, (gx, 0, 0), 'z', [(0.0, -0.735), (0.06, -0.735), (0.08, -0.72), (0.085, -0.70), (0.085, -0.66)], n=20)
    with g.lvl(1):
        boxr(g, gx - 0.135, gx + 0.135, 0.165, 0.178, -0.64, -0.10)
        hinge(g, (gx, 0.18, -0.09), (1, 0, 0), 0.011, 0.20, knuckles=3)
        boxr(g, gx + s * 0.150, gx + s * 0.153, 0.02, 0.10, -0.58, -0.14, BLACK_C, BLACK)
        boxr(g, gx - s * 0.153, gx - s * 0.150, -0.01, 0.08, -0.50, -0.18, BLACK_C, BLACK)
        cyl(g, (gx - s * 0.16, 0.02, -0.60), 0.022, 0.02, 'x', D, STEEL, n=10)
        lever(g, (gx - s * 0.17, 0.02, -0.60), (gx - s * 0.185, -0.07, -0.68), 0.011, knob=0.02)
    with g.lvl(2):
        for sx in (-1, 1):
            for (y, z) in ((-0.14, -0.60), (-0.14, -0.40), (-0.05, -0.60), (-0.05, -0.40)):
                hexnut(g, (gx + sx * 0.151, y, z), (sx, 0, 0), 0.016, washer=False)
        bolt_ring(g, (gx, 0, -0.735), (0, 0, -1), 0.045, 6, 0.014)


def guns(g):
    with g.part('pitch'):
        cyl(g, (0, 0, 0), 0.05, 1.52, 'x', D, PAINT, n=14)
        for gx in (GX, -GX):
            gun_pitch(g, gx)
        # ön köprü (iki beşik kovanının ağzı arasında "papyon")
        prism(g, [(-0.16, -0.07), (-0.05, -0.035), (0.05, -0.035), (0.16, -0.07), (0.16, 0.06), (0.05, 0.03), (-0.05, 0.03), (-0.16, 0.06)],
              0.99, 1.05, 'xy', bev=0.006)
        # yükseliş dişli yayı (sağ yatağın dışında)
        gear_sector(g, (-0.72, 0, 0), 'x', 0.30, 0.04, math.radians(-58), math.radians(48), 22, 0.02, D, PAINT, web=0.06)
        with g.lvl(1):
            cyl(g, (-0.72, 0, 0), 0.07, 0.07, 'x', D, PAINT, n=14)
    with g.part('recoil'):
        for gx in (GX, -GX):
            gun_recoil(g, gx)
    # nişangâhın yükselen başı: beşikle aynı açıyla döner
    lp = g.parallel((0.0, 2.15, -0.30))
    with g.part(lp):
        box(g, (0.0, 2.19, -0.30), (0.10, 0.08, 0.24), SW, bev=0.012)
        with g.lvl(1):
            cylp(g, (0.0, 2.19, -0.42), (0.0, 2.19, -0.47), 0.02, BLACK_C, BLACK, n=10)
            cylp(g, (0.0, 2.19, -0.18), (0.0, 2.19, -0.12), 0.026, BLACK_C, BLACK, n=10)


# ================================================================ kurulum
def build(g):
    TRACK_LINKS.clear()
    with g.part('base'):
        hull(g)
        fenders(g)
        npins, pitch = running_gear(g)
        front(g)
        deck(g)
        rear(g)
        stowage(g)
    with g.part('yaw'):
        turret(g)
    guns(g)
    print('PALET bakla', npins, 'adim', round(pitch, 4))
    print('GIZLI YUZ', cull_hidden(g))


def paint(P):
    """Aracın kendi lekeleri (koşucunun eskitmesinden önce): palet (bölge bölge pas, parlama, çamur), yürüyüş takımında ve
    gövdenin altında çamur, egzoz isi, ikinci namlunun isi, elle aşınan tutamaklar, tel örgü delikleri."""
    import numpy as np
    x, y, z = P.x, P.y, P.z
    cov = P.cover
    C = P.C
    C0 = P.C.copy()        # işaret renkleri boyamadan önceki köşe renginden tanınır (is ve çamur onları değiştirir)
    near = lambda h: np.all(np.abs(C0 - P.lin_hex(h)) < 0.0004, axis=-1)
    base = P.pid == P.PID['base']
    # tel örgü (sepet, güverte ızgaraları): 32 mm baklava örgü; teller boyalı (yer yer paslı), aralıklar içerinin karanlığı
    msh = cov & near(MESH_C)
    if msh.any():
        pm = 0.032
        a_ = (P.SA + P.SB) / pm
        b_ = (P.SA - P.SB) / pm
        da = np.abs(a_ - np.round(a_))
        db = np.abs(b_ - np.round(b_))
        wire = np.clip((0.17 + 0.07 - np.minimum(da, db)) / 0.14, 0, 1)
        dark = P.lin_hex(0x141611) * (0.85 + 0.3 * P.hi)[..., None]
        rustw = P.lin_hex(0x5E3A20) * (0.8 + 0.4 * P.hi)[..., None]
        wc = P.mix(C, rustw, 0.35 * np.clip((P.fbm(x * 11, y * 11 + 4, z * 11, 3) - 0.5) / 0.25, 0, 1))
        C = np.where(msh[..., None], P.mix(dark, wc, wire), C)
        P.H = P.H + msh * (0.0010 * wire - 0.0018 * (1 - wire))
        P.GL = P.GL - 0.15 * msh * (1 - wire)
    # palet: bölge bölge paslı çelik, parlamış tırnak ve teker yolu, dolmuş çamur (sınıflar yerinde: EARTH / STEEL)
    trk = cov & near(TRACK_C)
    C = track_paint(P, C, near, mud=MUD, dust=DUST, rust=RUST)
    # yürüyüş takımı: tekerlerde, avarada ve dişlide alt yarıda ve jantta kalın çamur
    wheels = []
    for s in (-1, 1):
        wheels += [(s * TXC, zw, YW, RW) for zw in ZW] + [(s * TXC, ZI, YI, RI + 0.01), (s * TXC, ZS, YS, 0.335)]
    C = gear_mud(P, C, wheels, mud=MUD, k=1.4)
    # lastik bandajlar: koyu kauçuk, sırtta toz, alt yarıda çamur (koşucunun tozu onları bej yapıyordu)
    C = tyre_paint(P, C, near, [w for w in wheels if abs(w[3] - RW) < 1e-6], dust=DUST, mud=MUD)
    # toz eğimi: gövdenin boyalı yüzleri aşağı doğru tozlanır (koşucunun yere yakın tozunun üstüne, 1,7 m'den başlar)
    pb = cov & base & ~trk & (P.cls == PAINT)
    dg = np.clip((1.7 - y) / 1.5, 0, 1) ** 1.3 * (0.55 + 0.45 * P.fbm(x * 2.1 + 5.5, y * 2.1, z * 2.1 + 1.2, 3))
    C = np.where(pb[..., None], P.mix(C, P.lin_hex(DUST) * (0.9 + 0.2 * P.n2)[..., None], 0.32 * dg), C)
    # gövdenin alt yanları (çamurluğun altında), çamurluk altı, alt glasi, arka levhanın altı, sarkan çamur sacları
    low = cov & base & ~trk
    sidep = low & (np.abs(x) > HX - 0.03) & (np.abs(x) < HX + 0.07) & (np.abs(P.nx) > 0.6) & (y < FY)
    C = mud_band(P, C, sidep, YB, FY - 0.02, k=0.95, mud=MUD)
    under = low & (P.ny < -0.5) & (np.abs(x) > HX) & (y > FY - 0.30) & (y < FY + 0.01)
    C = mud_band(P, C, under, 0.0, 3.0, k=0.8, mud=MUD)
    nose = low & (z > 2.35) & (y < 0.95) & (np.abs(x) < HX + 0.02)
    C = mud_band(P, C, nose, YB, 0.95, k=0.6, mud=MUD)
    tail = low & (z < -2.90) & (y < 1.0) & (np.abs(x) < HX + 0.02)
    C = mud_band(P, C, tail, YB, 1.0, k=0.7, mud=MUD)
    flap = low & (z < -3.10) & (np.abs(x) > HX) & (y < FY - 0.2)
    C = mud_band(P, C, flap, 0.30, FY - 0.24, k=0.85, mud=MUD)
    # egzoz isi: sol yandaki ağızdan dışa ve geriye yelpaze (gövde yanı, çamurluk, ısı kalkanı, kutuların ön ve yan yüzleri);
    # ilk pişirmede ağzın arkası yalnız %15 kararmıştı
    ex = np.array([0.99, 1.25, -1.48])
    dx_, dy_, dz_ = x - ex[0], y - ex[1], z - ex[2]
    fan = base & cov & (dx_ > -0.05) & (dz_ < 0.40)
    along = np.clip(-dz_ + 0.3, 0, None)
    width = 0.22 + 0.40 * along
    soot = np.exp(-((dy_ + 0.06 * along) / width) ** 2) * np.exp(-along / 1.7) * np.clip(1 - np.abs(dx_) / 1.6, 0, 1)
    soot *= 0.7 + 0.3 * P.fbm(x * 6, y * 6, z * 6, 3)
    C = np.where(fan[..., None], P.mix(C, P.lin_hex(0x16130F), np.clip(soot * 2.6, 0, 0.95)), C)
    # ikinci namlunun ağız isi (koşucu yalnız TIP'i isler)
    tw = np.array(PITCH) + np.array(TIPS[1])
    d2 = np.sqrt((x - tw[0]) ** 2 + (y - tw[1]) ** 2 + (z - tw[2]) ** 2)
    gun = cov & ((P.pid == P.PID['pitch']) | (P.pid == P.PID['recoil']))
    s2 = np.clip(1 - d2 / SOOT, 0, 1) ** 1.5 * gun
    C = P.mix(C, P.lin_hex(0x17150F), (0.85 * s2)[..., None] * np.ones((1, 1, 3), np.float32))
    # elle aşınan tutamaklar: boya incelmiş, yer yer çıplak çelik, parlak
    hand = cov & near(HAND)
    if hand.any():
        w = np.clip((P.fbm(x * 30, y * 30, z * 30, 2) - 0.45) / 0.2, 0, 1)
        C = np.where(hand[..., None], P.mix(C * 1.12, P.lin_hex(0x7E8084) * (0.8 + 0.4 * P.hi)[..., None], 0.55 * w), C)
        P.GL = P.GL + 0.25 * hand * w
    # yağmur izi: koşucunun sık şeridi geniş düz zırhta oluklu sac gibiydi; üçte biri kalır, yerine seyrek geniş akıntılar
    flat = cov & ((P.pid == P.PID['base']) | (P.pid == P.PID['yaw'])) & ~msh
    C = soften_streaks(P, C, WEAR, keep=0.3, mask=flat)
    C = rain_streaks(P, C, flat & (P.cls == PAINT), k=0.16, wash=0.10, dust=DUST)
    P.C = C
