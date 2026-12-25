# SUB I-2: 73 式 zırhlı personel taşıyıcının Mitsubishi denemeliği (alüminyum gövde), üstünde 20 mm Rheinmetall Rh 202
# denemesi (2026-12-25, subi2 modelcisi). Kimlik ve kaynaklar: S/arac/veri/subi2.md.
# Düzen (plan.md; kullanıcının beş resminden kamera çözümü, SUB I-1 fotoğrafları):
#   ön: eğik ön levhada denge kanadı, üstünde cıvatalı erişim kapağı, aracın solunda bilyeli makineli tüfek kabarcığı; iki
#       yanda tel koruyuculu far takımı, solda korna, sağda ek far
#   tavan: sağ önde sürücü kapağı (üç periskop), sol önde ön makineli tüfekçi kapağı, ortada komutan kupolası, solda motor
#       panjuru, fan ve egzoz (tel kafesli susturucu), ortada 20 mm halkası; sağ kenarda aletler, solda palet takımı; arka
#       köşelerde üçlü sis atıcılar ve iki kırbaç anten
#   arka: kabartmalı büyük kapı ve içindeki küçük kapı, stop lambaları, kriko, çamurluklar
# Parçalar: base gövde ve halka eteği; yaw halka, güverte, yanaklar, mühimmat kutuları, şeritlerin alt yarısı; pitch beşik,
# besleme olukları, şeritlerin üst yarısı, halkalı nişangâh; recoil Rh 202; la/lb denge kolunun körüğü ve çubuğu.
import os
import sys
import math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bmesh  # noqa: E402
from mathutils import Vector, Matrix  # noqa: E402
import _type73 as H  # noqa: E402
from _type73 import *  # noqa: E402,F401,F403
from _type73 import T, SIDE, frust, frame2, sheet, bent, handle, mir, inset, nt, rvt, cull_enclosed  # noqa: E402
from _m113 import frame_of, poly, strip, Drop, DropIf, lathe_sec, plate2s, weld, rounded, cull_hidden, open_box  # noqa: E402

OD_NDS = 0x4B4A42      # OD色'nin belgeli değeri (NDS Z 8201 No. 2314, Munsell 7.5Y 3/1; _jgsdf.OD ile aynı)
BOYA = 0x6C6651        # gösterilen ton: aynı boyanın kullanıcının resimlerindeki güneşli, sıcak hâli (bitmiş boyada boyalı yüzeylerin tonu 45°)
BOYA_2 = 0x6D6352      # ikinci pişirmenin ara dosyasındaki taban tonu: yalnız boyama kancası bu parçaları tanısın diye
PRIMER = 0x6A634C      # atık boyanın dibi: soluk (parlak astar lekesi resimlerde yok)
RUST = 0x463C30        # alüminyum gövdede pas yok: kuytudaki leke yalnız koyu kir (çeliğin pası boya kancasında)
DUST = 0x7C7156        # üst yüzlerde ince, sıcak toz
MUD = 0x4A3F30
WEAR = 0.6
BEVEL = 0.008
SOOT = 0.35
PITCH = (0.0, 2.40, 0.315)
TIP = (0.0, 0.0, 2.578)
TIPS = [TIP]
ELEV = (-10.0, 60.0)
RECOIL = (0.03, 0.03)
LOD_TRIS = (26000, 4800)

DARK_C = 0x23241F      # iç boşluk, fan altı
INNER_C = 0x2E302B     # gövde içi (kuyu)
CREAM_C = 0x9F9A80     # kapağın iç yüzü (resimde açık bej; tahmin)
LINK_C = 0x23262B      # şerit baklası (koyu çelik)
STRIP_C = 0x6A6E70     # şerit kenar bandı
CASE_C = 0xB58A3C
PROJ_C = 0xBE9846      # mermi (resimdeki sarımsı)
EXH_C = 0x4C443C       # susturucu ve boru sacı (gri kahve; pas boyada)
WIRE_C = 0x6E6A5C      # kafes teli
RED_C = 0x7A1A14
AMBER_C = 0xA06A28
LENS_C = 0x565855         # far camı (koyu gri, ampul halkası boyada)
DLENS_C = 0x4E4B45        # iç far ve küçük lamba camı (kahverengimsi gri)
PGLASS_C = 0x7D8A90    # periskop camı (resimde açık mavimsi gri)
WOOD_H = 0x5E4933
WORN_C = 0x7C7E7A       # aşınmış çıplak çelik (menteşe, kol, mandal)
JACK_C = 0x1C1E1F       # kriko gövdesi
ROPE_C = 0x1B1A18       # kapak contası (siyah örgü)

GM = frame_of(Vector((1, 0, 0)), Vector((0, 0.6209, -0.7839)), Vector((0, 0.7839, 0.6209)), (0, 1.602, 3.444))   # buzağı: (x, −s, dışa)
SHN = Vector((0.2065, 0.9785, 0.0))     # sol omuz yüzünün normali


def gl(x, s, off=0.0):
    """Buzağı levhasında nokta: s üst kenardan aşağı, off dışa."""
    return tuple(GM @ Vector((x, -s, off)))


def ry(x):
    """Tavanın yüksekliği (omuz eğimi dahil)."""
    return 1.70 - max(0.0, abs(x) - 1.04) * 0.211


def RM(y):
    """Yatay düzlem çerçevesi: yerel (x, −z, yukarı)."""
    return frame_of(Vector((1, 0, 0)), Vector((0, 0, -1)), Vector((0, 1, 0)), (0, y, 0))


def rp(pts):
    return [(p[0], -p[1]) for p in pts]


def shm(x, z, side=1):
    """Omuz yüzü çerçevesi: orijin (x, z)'de yüzeyde, yerel (dışa, −z, normal)."""
    n = Vector((0.2065 * side, 0.9785, 0.0))
    if abs(x) <= 1.04:
        n = Vector((0, 1, 0))
    zz = Vector((0, 0, -1))
    return frame_of(zz.cross(n).normalized(), zz, n, (x, ry(x), z))


def rod(g, a, b, r=0.006, col=None, cls=PAINT, n=6, lvl=None):
    cylp(g, a, b, r, col, cls, n=n, caps=False, lvl=lvl)


def lamp(g, c, r, L, rim, lr, lcol, screws=0, n=20, d=(0, 0, 1), col=None, lcls=GLASS):
    """Yumurta biçimli far: arkası kubbe, vidalı çerçeve, cam. c cam merkezi, d ileri."""
    M, _ = look(c, Vector(c) + Vector(d))
    with g.at(M):
        lathe_sec(g, (0, 0, 0), 'z', [(0.0, -L), (r * 0.42, -L + 0.010), (r * 0.74, -L * 0.74), (r * 0.94, -L * 0.42), (r, -0.020), (rim, -0.018),
                                      (rim, -0.002), (rim - 0.004, 0.002), (lr + 0.003, 0.003), (lr, -0.002)], n, 1, col)
        lathe_sec(g, (0, 0, 0), 'z', [(lr, -0.002), (lr * 0.6, 0.006), (0.0, 0.009)], n, 1, lcol, lcls)
        with g.lvl(2):
            for k in range(screws):
                a = 2 * math.pi * (k + 0.5) / screws
                rr = (rim + lr) / 2
                rvt(g, (rr * math.cos(a), rr * math.sin(a), 0.0022), (0, 0, 1), 0.0062)


# ================================================================ ÖN
def glacis(g):
    with g.at(GM):
        # erişim kapağı (vites kutusu): altı kanadın altında kalır
        ot = rrect(-0.625, -0.856, 0.392, -0.024, 0.105, 4)
        frust(g, ot, 0.0, 0.009, 0.0035)
        with g.lvl(1):
            lp = inset(ot, -0.012)
            tube(g, [(q[0], q[1], 0.002) for q in lp if q[1] > -0.50] + [], 0.0055, None, PAINT, n=6, caps=False)
        with g.lvl(2):
            for (x, s) in ((-0.526, 0.056), (-0.596, 0.127), (-0.322, 0.056), (-0.118, 0.056), (0.084, 0.056), (0.289, 0.056), (0.359, 0.127),
                           (-0.596, 0.27), (0.359, 0.27)):
                nt(g, (x, -s, 0.009), (0, 0, 1), 0.030, 0.015)
            for k in range(6):
                nt(g, (-0.50 + 0.155 * k, -0.905, 0.0), (0, 0, 1), 0.024, 0.013)
    # denge kanadı: buzağıdan 5 cm önde, makineli tüfek için oyuklu sac; kenar şeritleri, oluklu alt ray
    out = [(-1.005, -0.80), (1.005, -0.80), (1.005, -0.342), (0.80, -0.342), (0.80, -0.534), (0.431, -0.534), (0.431, -0.342), (-1.005, -0.342)]
    with g.at(GM):
        sheet(g, out, (), Tr(0, 0, 0.062), 0.016, back=[[(-1.005, -0.46), (0.431, -0.46), (0.431, -0.342), (-1.005, -0.342)],
                                                        [(0.80, -0.46), (1.005, -0.46), (1.005, -0.342), (0.80, -0.342)]])
        prism(g, [(0.046, -0.874), (0.072, -0.874), (0.076, -0.868), (0.076, -0.848), (0.066, -0.843), (0.066, -0.829), (0.076, -0.824), (0.076, -0.802),
                  (0.072, -0.796), (0.046, -0.796)], -1.005, 1.005, 'zy')
        with g.lvl(1):
            st = 0.028
            for (x0, s0, x1, s1) in ((-1.005, 0.342, 0.431, 0.342 + st), (0.80, 0.342, 1.005, 0.342 + st), (-1.005, 0.342 + st, -1.005 + st, 0.796),
                                     (1.005 - st, 0.342 + st, 1.005, 0.796), (0.431 - st, 0.342 + st, 0.431, 0.534), (0.80, 0.342 + st, 0.80 + st, 0.534),
                                     (0.431 - st, 0.534, 0.80 + st, 0.534 + st)):
                frust(g, [(x0, -s1), (x1, -s1), (x1, -s0), (x0, -s0)], 0.0622, 0.0692, 0.0030)
        with g.lvl(2):
            for (x, s) in ((-0.984, 0.363), (-0.65, 0.363), (0.02, 0.363), (0.41, 0.363), (0.82, 0.363), (0.984, 0.363), (-0.984, 0.50), (-0.984, 0.64),
                           (-0.984, 0.77), (0.984, 0.50), (0.984, 0.64), (0.984, 0.77), (0.41, 0.555), (0.615, 0.555), (0.82, 0.555)):
                rvt(g, (x, -s, 0.0672), (0, 0, 1), 0.0085)
            for k in range(9):
                rvt(g, (-0.92 + 0.23 * k, -0.813, 0.0755), (0, 0, 1), 0.008)
        # kanadın kolları: ayakta kutu, iki yassı çatal kol, arada pistonlu kısa kol, dışta boru kol ve mafsalı; üstte çapraz mil
        with g.lvl(1):
            for x, sx in ((-0.312, -1), (0.260, 1)):
                fc, xo = x - sx * 0.025, x + sx * 0.046
                frust(g, [(x - 0.052, -0.418), (x + 0.052, -0.418), (x + 0.052, -0.358), (x - 0.052, -0.358)], 0.062, 0.073, 0.003)
                T.loft(g, [[(x - 0.027, -0.404, 0.064), (x + 0.027, -0.404, 0.064), (x + 0.027, -0.272, 0.064), (x - 0.027, -0.272, 0.064)],
                           [(x - 0.027, -0.400, 0.096), (x + 0.027, -0.400, 0.096), (x + 0.027, -0.272, 0.106), (x - 0.027, -0.272, 0.106)]])
                cylp(g, (x - 0.047, -0.289, 0.088), (x + 0.050, -0.289, 0.088), 0.0068, STEEL_C, STEEL, n=8)
                for q in (-0.022, 0.022):
                    boxr(g, fc + q - 0.0035, fc + q + 0.0035, -0.297, -0.057, 0.074, 0.096)
                    cyl(g, (fc + q, -0.067, 0.084), 0.0150, 0.014, 'x', n=10)
                cylp(g, (fc - 0.032, -0.173, 0.086), (fc + 0.032, -0.173, 0.086), 0.0085, n=8)
                cylp(g, (x + sx * 0.001, -0.275, 0.090), (fc, -0.176, 0.087), 0.0125, n=10)
                cyl(g, (fc, -0.173, 0.086), 0.0150, 0.022, 'x', n=10)
                cylp(g, (xo, -0.067, 0.084), (xo, -0.224, 0.076), 0.0125, n=10)
                cyl(g, (xo + sx * 0.004, -0.228, 0.076), 0.0160, 0.036, 'x', n=10)
                cyl(g, (xo - sx * 0.024, -0.228, 0.076), 0.0225, 0.010, 'x', n=14)
                prism(g, [(-0.238, 0.066), (-0.222, 0.086), (-0.284, 0.096), (-0.297, 0.080)], xo - sx * 0.024 - 0.004, xo - sx * 0.024 + 0.004, 'yz') if False else boxr(g, xo - sx * 0.026 - 0.004, xo - sx * 0.026 + 0.004, -0.294, -0.230, 0.070, 0.090)
                with g.lvl(2):
                    for (dx, sv) in ((-0.040, 0.408), (0.040, 0.408), (-0.040, 0.368), (0.040, 0.368)):
                        nt(g, (x + dx, -sv, 0.073), (0, 0, 1), 0.016, 0.008)
                    for e in (x - 0.049, x + 0.052):
                        cyl(g, (e, -0.289, 0.088), 0.0115, 0.010, 'x', n=8)
                    for e in (fc - 0.034, fc + 0.034):
                        cyl(g, (e, -0.173, 0.086), 0.0120, 0.009, 'x', n=8)
            rod(g, (-0.370, -0.067, 0.084), (0.318, -0.067, 0.084), 0.0105, n=8)
            tube(g, [(-0.262, -0.084, 0.070), (0.212, -0.084, 0.070)], 0.0060, 0x2A2B28, STEEL, n=6, caps=False)
            for x in (-0.215, 0.165):          # mil yatakları
                boxr(g, x - 0.007, x + 0.007, -0.090, -0.056, 0.0, 0.092)
            boxr(g, -0.020, 0.006, -0.094, -0.058, 0.060, 0.092)
        # kaldırma gözleri
        with g.lvl(1):
            for x in (-0.812, 0.812):
                tube(g, bent([(x, -0.166, -0.004), (x, -0.164, 0.050), (x, -0.036, 0.050), (x, -0.034, -0.004)], 0.042), 0.0112, None, PAINT, n=8, caps=False, lvl=0)
                with g.lvl(2):
                    for q in (-0.165, -0.035):
                        lathe_sec(g, (x, q, 0.0), 'z', [(0.0215, 0.0), (0.0185, 0.005), (0.0110, 0.011)], 10, pat=P_WELD)


def bow_gun(g):
    """Ön makineli tüfek kabarcığı: buzağıdan öne yatay çıkan yumurta gövde, ağzında halkalı bilye ve kısa namlu ucu."""
    n = 26
    cA, cC = Vector(gl(0.602, 0.2585, -0.004)), Vector((0.603, 1.424, 3.905))
    uA, vA = Vector((1, 0, 0)), Vector((0, 0.6209, -0.7839))
    rows = []
    for j in range(9):
        t = j / 8
        k = math.sqrt(1 - (0.875 * t) ** 2)
        row = []
        for i in range(n):
            a = 2 * math.pi * i / n
            dA = uA * math.sin(a) + vA * math.cos(a)
            dC = uA * math.sin(a) + Vector((0, 1, 0)) * math.cos(a)
            row.append(cA.lerp(cC, t) + dA.lerp(dC, t ** 0.8).normalized() * (0.190 * k))
        rows.append(row)
    ctr = Vector((0.603, 1.43, 3.72))
    T.surf(g, rows, closed_u=True, out=lambda c: c - ctr)
    weld(g, [gl(0.602 + 0.192 * math.sin(2 * math.pi * k / 20), 0.2585 - 0.192 * math.cos(2 * math.pi * k / 20), 0.001) for k in range(21)], 0.005)
    with g.at(Tr(0.603, 1.424, 3.905)):
        lathe_sec(g, (0, 0, 0), 'z', [(0.0925, -0.012), (0.0965, 0.000), (0.0955, 0.016), (0.0890, 0.024), (0.0800, 0.025), (0.0770, 0.020)], n)
        lathe_sec(g, (0, 0, 0), 'z', [(0.0780, 0.016), (0.0740, 0.036), (0.0660, 0.043), (0.0540, 0.043), (0.0470, 0.034)], 24, 1, 0x26241F, RUBBER)
        lathe_sec(g, (0, 0, 0), 'z', [(0.0480, 0.032), (0.0450, 0.046), (0.0400, 0.050), (0.0270, 0.050), (0.0250, 0.044)], 20)
        d = Vector((0.004, -0.006, 0.150))
        lathe_seg(g, Vector((0, 0, 0.030)), d, [(0.0245, 0.0), (0.0245, 0.32), (0.0215, 0.34), (0.0215, 0.62), (0.0235, 0.64), (0.0235, 0.72), (0.0205, 0.74), (0.0205, 1.0), (0.0070, 1.0), (0.0070, 0.84), (0.0, 0.84)],
                  STEEL_C, STEEL, n=14)
        with g.lvl(2):
            for k in range(4):
                a = math.pi / 4 + k * math.pi / 2
                nt(g, (0.0345 * math.cos(a), 0.0345 * math.sin(a), 0.050), (0, 0, 1), 0.0095, 0.005)


def lamp_group(g):
    """Sol far takımı (sağ aynası): önde ve arkada büyük boru çerçeve, üstte üç bağ çubuğu; dış far (açık cam), iç far
    (karartma süzgeçli), altta karartma lambası; ayaklı kutular ve taban levhası."""
    zf, zr = 4.158, 3.985
    r = 0.0085
    tube(g, bent([(1.366, 1.088, 4.112), (1.383, 1.150, zf - 0.004), (1.383, 1.477, zf), (0.985, 1.477, zf), (0.985, 1.150, zf - 0.004), (1.006, 1.090, 4.130)], 0.055),
         r, None, PAINT, n=8, caps=False)
    gy = lambda z: H.glacis_y(z)
    tube(g, bent([(1.383, gy(zr) - 0.004, zr), (1.383, 1.476, zr), (1.008, 1.476, zr), (1.008, gy(zr) - 0.004, zr)], 0.055), r, None, PAINT, n=8, caps=False, lvl=1)
    with g.lvl(1):
        for x in (1.045, 1.195, 1.345):
            rod(g, (x, 1.477, zr), (x, 1.477, zf), r * 0.9)
        rod(g, (0.985, 1.225, zf - 0.001), (1.383, 1.225, zf - 0.001), r * 0.9)
        for x in (1.087, 1.174, 1.264):
            rod(g, (x, 1.225, zf), (x, 1.477, zf), r * 0.8)
        # menteşe kulakları
        for x in (1.372, 1.007):
            prism(g, [(4.085, 1.060), (4.150, 1.060), (4.146, 1.098), (4.124, 1.110), (4.102, 1.098)], x - 0.011, x + 0.011, 'zy')
    # dış far
    lamp(g, (1.290, 1.365, 4.132), 0.074, 0.172, 0.0855, 0.066, LENS_C, 8)
    # iç far: karartma süzgeçli
    lamp(g, (1.100, 1.360, 4.080), 0.062, 0.134, 0.0715, 0.056, DLENS_C, 6)
    with g.lvl(2):
        for k in range(3):
            a = 0.5 + k * 2.0944
            box(g, (1.100 + 0.072 * math.cos(a), 1.360 + 0.072 * math.sin(a), 4.072), (0.016, 0.016, 0.030), None, PAINT, M=Rz(a))
    with g.lvl(1):
        lamp(g, (1.187, 1.248, 4.045), 0.030, 0.075, 0.037, 0.026, DLENS_C, 0, n=14)
        box(g, (1.187, 1.248, 4.056), (0.044, 0.010, 0.008), 0x151614, BLACK, lvl=2)
        # ayaklı kutular ve bağ gövdeleri
        for (x0, x1, y1, zc, ys) in ((1.065, 1.122, 1.247, 4.030, 1.300), (1.262, 1.322, 1.236, 4.050, 1.290)):
            boxr(g, x0, x1, gy(zc) - 0.03, y1, zc - 0.036, zc + 0.036, bev=0.006)
            cylp(g, ((x0 + x1) / 2, y1 - 0.004, zc), ((x0 + x1) / 2, ys + 0.012, zc), 0.019, n=10, caps=False)
    with g.lvl(1), g.at(GM):
        s0, s1 = 0.700, 0.845
        frust(g, [(1.050, -s1), (1.325, -s1), (1.325, -s0), (1.050, -s0)], 0.0, 0.012, 0.004)
        with g.lvl(2):
            for (x, s) in ((1.070, s1 - 0.022), (1.200, s1 - 0.022), (1.306, s1 - 0.022)):
                nt(g, (x, -s, 0.012), (0, 0, 1), 0.022, 0.012, washer=True)
    with g.lvl(2):      # kablolar: lamba arkasından buzağıdaki rakora
        for (p, q) in (((1.285, 1.372, 3.968), 1.255), ((1.098, 1.361, 3.952), 1.150)):
            zz = 3.905
            tube(g, bent([p, (p[0] - 0.004, p[1] - 0.02, 3.925), (q, gy(zz) + 0.05, zz), (q, gy(zz) + 0.004, zz)], 0.04), 0.0062, BLACK_C, RUBBER, n=6, caps=False)
            cylp(g, (q, gy(zz) - 0.004, zz), (q, gy(zz) + 0.022, zz), 0.013, n=8)


def corner_plates(g):
    """Çamurluğun ön köşe levhası: beşgen yan sac ve cıvatalı ön yüz; altında gövdeyle birleşen kaynaklı köşe."""
    pts = [(3.913, 1.027), (3.954, 1.072), (4.114, 1.072), (4.157, 1.034), (4.068, 0.862)]
    side = Tr(1.430, 0, 0) @ H.SIDE_M
    sheet(g, [(-p[0], p[1]) for p in pts], (), side, 0.010, back=[[(-p[0], p[1]) for p in pts]])
    # ön yüz ve üst yüz: gövde köşesinden yan sac kenarına
    poly(g, [[(0.930, 1.030, 4.160), (1.430, 1.034, 4.157), (1.430, 0.862, 4.068), (0.930, 0.862, 4.068)]], (0, -0.45, 1))
    poly(g, [[(0.930, 1.030, 4.150), (1.420, 1.034, 4.147), (1.420, 0.862, 4.058), (0.930, 0.862, 4.058)]], (0, 0.45, -1), lvl=1)
    for (y0, z0, y1, z1, o) in ((1.030, 4.160, 1.034, 4.157, 1), (0.862, 4.068, 0.862, 4.068, -1)):
        strip(g, [(0.930, y0, z0), (1.430, y1, z1)], [(0.930, y0, z0 - 0.010), (1.420, y1, z1 - 0.010)], (0, o, 0), lvl=1)
    poly(g, [[(1.386, 1.050, 4.130), (1.430, 1.072, 4.114), (1.430, 1.034, 4.157), (1.386, 1.036, 4.160)]], (0, 1, 0.8), lvl=1)
    with g.lvl(2):
        for (z, y) in ((3.985, 1.040), (4.085, 1.040)):
            nt(g, (1.430, y, z), (1, 0, 0), 0.026, 0.014, washer=True)
        nrm = Vector((0, -0.47, 0.88))
        for (x, t) in ((1.02, 0.20), (1.34, 0.20), (1.02, 0.75), (1.34, 0.75)):
            y = 1.032 - 0.170 * t
            nt(g, (x, y, 4.1585 - 0.091 * t), nrm, 0.024, 0.013)


def tow(g):
    """Çekme mapası (alt ön levhanın dibinde): iki iri cıvatayla karna bağlı yatay taban, düşey kulak, ucu sivrilen çatal ve pimler;
    yanında cer dişlisi muhafazasına giden üçgen takviye."""
    cx, z = 0.605, 3.962
    with g.lvl(1), g.at(Tr(cx, 0, 0)):
        boxr(g, -0.076, 0.076, 0.614, 0.643, 3.895, 4.004, bev=0.006)
        T.loft(g, [[(-0.0225, y, z - d), (0.0225, y, z - d), (0.0225, y, z + d), (-0.0225, y, z + d)] for (y, d) in ((0.620, 0.034), (0.545, 0.030), (0.512, 0.024), (0.500, 0.012))])
        body = [(-0.0435, 0.506), (-0.0250, 0.506), (-0.0215, 0.494), (0.0, 0.489), (0.0215, 0.494), (0.0250, 0.506), (0.0435, 0.506), (0.0420, 0.486), (0.0230, 0.440), (0.0110, 0.421),
                (-0.0110, 0.421), (-0.0230, 0.440), (-0.0420, 0.486)]
        prism(g, body, z - 0.021, z + 0.021, 'xy')
        for sx in (1, -1):
            arm = [(sx * 0.0250, 0.504), (sx * 0.0435, 0.504), (sx * 0.0440, 0.556), (sx * 0.0400, 0.568), (sx * 0.0340, 0.572), (sx * 0.0270, 0.566)]
            prism(g, arm, z - 0.021, z + 0.021, 'xy')
            cyl(g, (sx * 0.0500, 0.540, z), 0.0150, 0.013, 'x', n=10)
        cylp(g, (-0.0400, 0.4375, z + 0.004), (0.0440, 0.4400, z - 0.010), 0.0105, WORN_C, STEEL, n=10)
        prism(g, [(0.086, 0.645), (0.168, 0.645), (0.168, 0.528)], z - 0.024, z - 0.004, 'xy')
        with g.lvl(2):
            for sx in (1, -1):
                for zz in (3.976, 3.922):
                    lathe_sec(g, (sx * 0.0510, 0.614, zz), 'y', [(0.0, -0.036), (0.0190, -0.036), (0.0225, -0.032), (0.0225, -0.006), (0.0255, -0.005), (0.0255, 0.0)], 6)


def extra_lamp(g):
    """Sağ takımın üstündeki ek far: boyalı kapaklı, yarım ay siperli; üstünde tel kemer."""
    c = Vector((-1.188, 1.539, 3.800))
    lamp(g, c, 0.066, 0.140, 0.076, 0.062, None, 6, lcls=PAINT, d=(0.02, 0.03, 1))
    with g.at(Tr(*c)):
        # yarım ay siper
        A = [(0.050 * math.cos(a), 0.050 * math.sin(a), 0.004) for a in [math.pi * k / 10 for k in range(11)]]
        B = [(0.052 * math.cos(a), 0.052 * math.sin(a), 0.040) for a in [math.pi * k / 10 for k in range(11)]]
        strip(g, A, B, lambda q: Vector((q.x, q.y, 0)), lvl=1)
        strip(g, [(p[0] * 0.95, p[1] * 0.95, p[2]) for p in A], [(p[0] * 0.95, p[1] * 0.95, p[2]) for p in B], lambda q: Vector((-q.x, -q.y, 0)), lvl=1)
        box(g, (0, -0.012, 0.012), (0.080, 0.010, 0.006), 0x151614, BLACK, lvl=2)
    gy = lambda z: H.glacis_y(z)
    with g.lvl(1):
        tube(g, bent([(-1.278, gy(3.870) - 0.004, 3.870), (-1.278, 1.629, 3.882), (-1.110, 1.629, 3.882), (-1.110, gy(3.870) - 0.004, 3.870)], 0.05), 0.0085, None, PAINT, n=8, caps=False)
        rod(g, (-1.258, 1.622, 3.880), (-1.262, 1.575, 3.610), 0.0075)
        rod(g, (-1.135, 1.629, 3.880), (-1.262, 1.578, 3.620), 0.0075)
        cylp(g, (-1.262, 1.590, 3.612), (-1.262, gy(3.60) - 0.01, 3.612), 0.0085, n=8, caps=False)
        cylp(g, (-1.195, 1.482, 3.730), (-1.195, gy(3.73) - 0.02, 3.730), 0.020, n=10, caps=False)
        with g.at(GM):
            s = (1.602 - gy(3.73)) / 0.6209
            frust(g, rrect(-1.250, -s - 0.045, -1.140, -s + 0.045, 0.015, 1), 0.0, 0.010, 0.003)
    with g.lvl(2):
        tube(g, bent([(-1.215, 1.527, 3.668), (-1.216, 1.500, 3.640), (-1.212, gy(3.66) + 0.004, 3.660)], 0.03), 0.006, BLACK_C, RUBBER, n=6, caps=False)


def horn(g):
    """Korna: yuvarlak gövde, yarıklı ön kapak; ayaklı çember bağ, farlara inen kablo."""
    c = (1.202, 1.670, 3.511)
    with g.at(Tr(*c)):
        lathe_sec(g, (0, 0, 0), 'z', [(0.0, -0.075), (0.030, -0.075), (0.034, -0.060), (0.054, -0.048), (0.062, -0.030), (0.062, -0.010), (0.058, 0.004),
                                      (0.050, 0.008), (0.047, 0.002), (0.0, 0.004)], 20)
        with g.lvl(2):
            for k in range(-3, 4):
                w = math.sqrt(max(0, 0.044 ** 2 - (k * 0.0115) ** 2))
                box(g, (0, k * 0.0115, 0.0045), (2 * w, 0.0048, 0.004), 0x1B1C19, BLACK)
            for k in range(4):
                a = math.pi / 4 + k * math.pi / 2
                nt(g, (0.0545 * math.cos(a), 0.0545 * math.sin(a), 0.006), (0, 0, 1), 0.011, 0.006)
        with g.lvl(1):
            arc = [(0.068 * math.cos(a), 0.068 * math.sin(a), -0.020) for a in [math.radians(-30 + 240 * k / 12) for k in range(13)]]
            ft = 1.546 - c[1]
            pts = [(0.086, ft, -0.020), (0.076, ft + 0.03, -0.020)] + arc + [(-0.076, ft + 0.03, -0.020), (-0.086, ft, -0.020)]
            sweep(g, pts, [(-0.014, -0.0025), (0.014, -0.0025), (0.014, 0.0025), (-0.014, 0.0025)], None, PAINT, caps=False, up=(0, 0, 1))
            for s in (1, -1):
                boxr(g, s * 0.064, s * 0.094, ft - 0.002, ft + 0.010, -0.044, 0.006)
            box(g, (0, -0.070, -0.025), (0.128, 0.018, 0.010))
    with g.lvl(2):
        for x in (1.117, 1.287):
            nt(g, (x, 1.556, 3.492), (0, 1, 0), 0.020, 0.012, washer=True)
        tube(g, bent([(1.202, 1.662, 3.436), (1.196, 1.640, 3.395), gl(1.170, 0.05, 0.012), gl(1.150, 0.30, 0.010), gl(1.180, 0.52, 0.010)], 0.05), 0.0058,
             BLACK_C, RUBBER, n=6, caps=False)
        for s in (0.12, 0.36):
            with g.at(GM):
                box(g, (1.164 - 0.02 * s, -s, 0.008), (0.046, 0.014, 0.016))


def front(g):
    glacis(g)
    bow_gun(g)
    for M in (ID, SIDE):
        with g.at(M):
            lamp_group(g)
            corner_plates(g)
            tow(g)
    extra_lamp(g)
    horn(g)


# ================================================================ TAVAN
def peri(g, x, z, y0, y1, w, d, ang=0.0):
    """Periskop kutusu: kenarları yuvarlak dökme kapak, önü çerçeveli geniş cam."""
    h, r = y1 - y0, 0.014
    with g.at(Tr(x, y0, z) @ Ry(ang)):
        def sec(q, k):
            a, t = w / 2 - k, h - k
            return [(-a, 0, q), (-a, t - r, q), (-a + r * 0.3, t - r * 0.3, q), (-a + r, t, q), (a - r, t, q), (a - r * 0.3, t - r * 0.3, q), (a, t - r, q), (a, 0, q)]
        T.loft(g, [sec(-d / 2, 0.011), sec(-d / 2 + 0.010, 0.0), sec(d / 2 - 0.004, 0.0), sec(d / 2, 0.004)])
        pglass(g, Tr(0, h * 0.475, d / 2), w / 2 - 0.007, h * 0.44)


def pglass(g, gm, a, b):
    """Periskop camı ve ince kabarık çerçevesi (gm: ön yüzün ortası)."""
    poly(g, [[tuple(gm @ Vector(p)) for p in ((-a + 0.012, -b + 0.010, 0.0015), (a - 0.012, -b + 0.010, 0.0015), (a - 0.012, b - 0.010, 0.0015), (-a + 0.012, b - 0.010, 0.0015))]], (0, 0, 1), PGLASS_C, GLASS, lvl=1)
    with g.lvl(2):
        frame2(g, rrect(-a, -b, a, b, 0.010, 2), rrect(-a + 0.013, -b + 0.011, a - 0.013, b - 0.011, 0.004, 1), 0.006, 0.004, M=gm, back=False)


def driver_hatch(g):
    """Sürücü kapağı (sağ ön): yüksek bilezik, kalın yassı kapak, önde ikinci yuvarlak kapak, arkada sürgülü kollu mafsal babası."""
    x, z = -0.574, 3.078
    with g.at(Tr(x, 1.700, z) @ Rx(math.radians(1.3))):
        lathe_sec(g, (0, 0, 0), 'y', [(0.262, -0.105), (0.262, 0.019)], 36, 1)
        lathe_sec(g, (0, 0, 0), 'y', [(0.258, 0.019), (0.270, 0.019), (0.2740, 0.023), (0.2745, 0.045), (0.2710, 0.053), (0.2620, 0.0565), (0.150, 0.0645), (0.0, 0.0665)], 40)
        lathe_sec(g, (0.0035, 0, 0.081), 'y', [(0.1365, 0.052), (0.1365, 0.0700), (0.1330, 0.0750), (0.1240, 0.0765), (0.0, 0.0775)], 28)
        with g.lvl(2):
            lathe_sec(g, (0.0035, 0, 0.081), 'y', [(0.1455, 0.0590), (0.1435, 0.0655), (0.1360, 0.0670)], 28)
    # baba ve sürgülü kol
    px, pz = -0.773, 2.768
    lathe_sec(g, (px, 0, pz), 'y', [(0.0780, 1.694), (0.0780, 1.716), (0.0735, 1.718), (0.0735, 1.722), (0.0830, 1.728), (0.0845, 1.736), (0.0840, 1.762), (0.0790, 1.774), (0.0580, 1.803), (0.0530, 1.806), (0.0, 1.807)], 22)
    a, b = Vector((px, 1.794, pz)), Vector((-0.614, 1.774, 2.996))
    L = (b - a).length
    with g.lvl(1), g.at(basis(tuple(a), tuple((b - a).normalized()), (0, 1, 0))):
        for q in (-1, 1):
            boxr(g, min(q * 0.0275, q * 0.0350), max(q * 0.0275, q * 0.0350), -0.012, 0.012, 0.045, L, bev=0.002)
        boxr(g, -0.0275, 0.0275, -0.012, -0.007, 0.045, L - 0.014)
        with g.lvl(2):
            for q in (0.115, 0.170, L - 0.035):
                nt(g, (0, -0.007, q), (0, 1, 0), 0.016, 0.009)
    with g.lvl(1):
        peri(g, -0.577, 3.355, 1.612, 1.7335, 0.248, 0.080)
        peri(g, -0.900, 3.250, 1.628, 1.7360, 0.204, 0.078, math.radians(-24))
        peri(g, -0.256, 3.250, 1.632, 1.7370, 0.208, 0.078, math.radians(24))
        for x in (-0.753, -0.417):
            tube(g, bent([(x, 1.622, 3.302), (x, 1.757, 3.314), (x, 1.757, 3.388), (x, 1.606, 3.398)], 0.03), 0.0065, None, PAINT, n=6, caps=False)


def gunner_hatch(g):
    """Ön makineli tüfekçinin kapağı (sol ön): ince yassı kapak, üstünde arkası yuvarlak iri periskop kutusu, dışta çift pençeli menteşe."""
    x, z, R = 0.615, 2.9035, 0.2765
    lathe_sec(g, (x, 0, z), 'y', [(R + 0.0225, 1.640), (R + 0.022, 1.694), (R + 0.020, 1.7045), (R + 0.013, 1.7070), (R - 0.006, 1.7062)], 40, pat=None)
    lathe_sec(g, (x, 0, z), 'y', [(R - 0.007, 1.704), (R - 0.004, 1.7095), (R, 1.7110), (R + 0.0005, 1.7205), (R - 0.0035, 1.7260), (R - 0.0130, 1.7278), (0.0, 1.7300)], 40)
    with g.lvl(2):
        torus(g, (x, 1.7000, z), 'y', R + 0.0245, 0.0045, None, PAINT, n=40, m=5)
    def sec(q, k):
        return [(q, 1.722, 2.9250 + k), (q, 1.798, 2.9250 + k), (q, 1.8140, 2.9310 + k), (q, 1.8280, 2.9450 + k * 0.7), (q, 1.8385 - k, 2.9680), (q, 1.8425 - k, 2.9950), (q, 1.8425 - k, 3.0660 - k * 0.5), (q, 1.8370 - k, 3.0735 - k), (q, 1.722, 3.0735 - k)]
    T.loft(g, [sec(0.5010, 0.016), sec(0.5055, 0.006), sec(0.5150, 0.0), sec(0.7310, 0.0), sec(0.7405, 0.006), sec(0.7450, 0.016)])
    pglass(g, Tr(0.623, 1.7830, 3.0735), 0.107, 0.0530)
    with g.lvl(1):
        rod(g, (0.925, 1.749, 2.800), (0.925, 1.749, 3.012), 0.0165, WORN_C, STEEL, n=12)
        br = [(1.000, 1.697), (0.897, 1.697), (0.895, 1.750), (0.904, 1.771), (0.922, 1.779), (0.941, 1.772)]
        cl = [(0.944, 1.760), (0.936, 1.776), (0.920, 1.783), (0.902, 1.779), (0.826, 1.747), (0.821, 1.738), (0.823, 1.7285), (0.890, 1.7285), (0.930, 1.732)]
        for (a, b, c, d) in ((2.803, 2.829, 2.832, 2.858), (2.985, 3.011, 2.956, 2.982)):
            prism(g, br, a, b, 'xy')
            prism(g, cl, c, d, 'xy')
        with g.lvl(2):
            for (q, sg) in ((2.800, -1), (3.013, 1)):
                nt(g, (0.925, 1.749, q), (0, 0, sg), 0.026, 0.010)
            for (a, b, c, d) in ((2.803, 2.829, 2.832, 2.858), (2.985, 3.011, 2.956, 2.982)):
                nt(g, (0.850, 1.755, (c + d) / 2), (-0.42, 1, 0), 0.014, 0.007)


def bosses(g, cx, cz):
    """Komutan kupolasının altı görüş bloğu: konik tabandan çıkan hap biçimli yatık yuva, kabarık çerçeve ve cam."""
    for i, az in enumerate((0, 60, 120, 180, -120, -60)):
        a = math.radians(az)
        n = Vector((math.sin(a) * 0.66, 0.75, math.cos(a) * 0.66)).normalized()
        c = Vector((cx + 0.331 * math.sin(a), 1.8035, cz + 0.331 * math.cos(a)))
        with g.at(basis(tuple(c), tuple(n), (0, 1, 0))), g.lvl(1):
            frust(g, rrect(-0.130, -0.0440, 0.130, 0.0440, 0.0425, 4), -0.082, 0.0, 0.007)
            poly(g, [[(p[0], p[1], 0.0016) for p in rrect(-0.111, -0.0245, 0.111, 0.0245, 0.0235, 3)]], (0, 0, 1), PGLASS_C, GLASS)
            with g.lvl(2):
                frame2(g, rrect(-0.1225, -0.0360, 0.1225, 0.0360, 0.0345, 4), rrect(-0.1115, -0.0250, 0.1115, 0.0250, 0.0240, 4), 0.0065, 0.004, back=False)


def cupola(g):
    """Komutan kupolası: konik halka, altı görüş bloğu, küre kapak; arkada iki dikme, burulma yaylı mil ve iki bükük kol."""
    cx, cz = 0.010, 2.700
    lathe_sec(g, (cx, 0, cz), 'y', [(0.367, 1.655), (0.366, 1.694), (0.364, 1.711), (0.351, 1.715), (0.348, 1.727), (0.300, 1.819), (0.284, 1.836), (0.262, 1.8455), (0.246, 1.8470), (0.236, 1.8420)], 40)
    kub = [(0.234, 1.840), (0.2410, 1.843), (0.2415, 1.852)] + [(r, 1.853 + 0.081 * math.sqrt(1 - (r / 0.2420) ** 2)) for r in (0.2385, 0.2290, 0.2100, 0.1800, 0.1400, 0.0950, 0.0480)] + [(0.0, 1.934)]
    lathe_sec(g, (cx, 0, cz), 'y', kub, 36)
    bosses(g, cx, cz)
    by, bz = 1.867, 2.392
    with g.lvl(1):
        tube(g, bent([(-0.142, 1.842, 2.914), (-0.142, 1.899, 2.926), (-0.028, 1.899, 2.930), (-0.028, 1.846, 2.918)], 0.012), 0.0062, None, PAINT, n=6, caps=False)
        rod(g, (-0.236, by, bz), (0.258, by, bz), 0.0145, WORN_C, STEEL, n=12)
        kol = [(2.366, 1.860), (2.372, 1.890), (2.396, 1.914), (2.424, 1.925), (2.512, 1.929), (2.570, 1.938), (2.592, 1.930), (2.590, 1.908), (2.518, 1.890), (2.448, 1.886), (2.426, 1.868), (2.416, 1.846), (2.392, 1.838), (2.372, 1.844)]
        dik = [(2.345, 1.697), (2.452, 1.697), (2.442, 1.850), (2.428, 1.908), (2.402, 1.934), (2.372, 1.934), (2.348, 1.908), (2.340, 1.860)]
        for x in (0.110, -0.086):
            prism(g, kol, x - 0.0135, x + 0.0135, 'zy')
        for (a, b) in ((0.157, 0.197), (-0.173, -0.134)):
            prism(g, dik, a, b, 'zy')
    with g.lvl(2):
        for (a, b, e, sg) in ((0.200, 0.246, 0.258, 1), (-0.176, -0.224, -0.236, -1)):
            spring(g, (a, by, bz), (b, by, bz), 0.0195, 0.0036, 6, STEEL_C, STEEL, n=6)
            cyl(g, (e, by, bz), 0.0220, 0.010, 'x', WORN_C, STEEL, n=10)
        for x in (0.177, -0.1535):          # dikme başındaki emniyet pimi
            cylp(g, (x, 1.928, 2.386), (x + 0.004, 1.958, 2.372), 0.0038, WORN_C, STEEL, n=5)
            nt(g, (x, 1.9345, 2.396), (0, 1, 0), 0.020, 0.006)
        for k in range(12):
            a = 2 * math.pi * (k + 0.5) / 12
            nt(g, (cx + 0.3575 * math.sin(a), 1.7135, cz + 0.3575 * math.cos(a)), (0, 1, 0), 0.015, 0.008)


def louvre(g, x0, x1, z0, z1, y, n, along='x', h=0.016, t=0.0035, col=None, lvl=1, cov=(0.42, 0.34)):
    """Panjur: eğik ince kanatlar (altı koyu)."""
    for k in range(n):
        if along == 'x':
            z = z0 + (z1 - z0) * (k + 0.5) / n
            w = (z1 - z0) / n
            prism(DropIf(g, lambda q, c: abs(q.x) > 0.9 or q.y < -0.9), [(z - w * cov[0], y), (z - w * cov[0] + t * 1.6, y), (z + w * cov[1], y + h), (z + w * cov[1] - t * 1.6, y + h)], x0, x1, 'zy', col, lvl=lvl)
        else:
            x = x0 + (x1 - x0) * (k + 0.5) / n
            w = (x1 - x0) / n
            prism(DropIf(g, lambda q, c: abs(q.z) > 0.9 or q.y < -0.9), [(x - w * cov[0], y), (x - w * cov[0] + t * 1.6, y), (x + w * cov[1], y + h), (x + w * cov[1] - t * 1.6, y + h)], z0, z1, 'xy', col, lvl=lvl)


def engine_deck(g):
    """Motor güvertesi (sol): ince yükselti levha, panjur kutusu, büyük fan ızgarası, kare ızgara, yan kutu kapağı."""
    yd = 1.7045
    flat = [(1.04, 0.862), (1.04, 2.466), (0.431, 2.464), (0.114, 2.232), (-0.157, 2.207), (-0.240, 2.120), (-0.240, 0.862)]
    sheet(g, rp(flat)[::-1], (), RM(yd), 0.006)
    sl = [(1.04, 0.862), (1.392, 0.862), (1.392, 2.431), (1.04, 2.466)]
    A = [(1.04, yd, 0.862), (1.04, yd, 2.466)]
    B = [(1.392, ry(1.392) + 0.0045, 0.862), (1.392, ry(1.392) + 0.0045, 2.431)]
    strip(g, A, B, (0.2, 1, 0))
    strip(g, B, [(p[0], p[1] - 0.006, p[2]) for p in B], (1, 0, 0), lvl=2)
    with g.lvl(2):
        strip(g, [A[1], B[1]], [(A[1][0], A[1][1] - 0.006, A[1][2]), (B[1][0], B[1][1] - 0.006, B[1][2])], (0, 0, 1))
        for (x, z) in ((1.371, 2.408), (1.130, 2.432), (0.985, 2.440), (0.47, 2.425), (0.12, 2.18), (-0.14, 2.165), (-0.20, 2.08), (-0.20, 1.60), (-0.20, 1.10), (-0.20, 0.90),
                       (0.18, 0.90), (0.62, 0.90), (1.0, 0.90), (1.355, 1.30), (1.355, 2.20)):
            nt(g, (x, ry(x) + 0.0045, z), (0.2 if x > 1.04 else 0, 1, 0), 0.022, 0.012, washer=True)
    # panjur kutusu
    x0, x1, z0, z1, yt = 0.471, 0.943, 2.180, 2.475, 1.757
    t = 0.016
    for q, d in (([(x0, z0), (x1, z0), (x1, z0 + t), (x0, z0 + t)], 0), ([(x0, z1 - t), (x1, z1 - t), (x1, z1), (x0, z1)], 0), ([(x0, z0 + t), (x0 + t, z0 + t), (x0 + t, z1 - t), (x0, z1 - t)], 0),
                 ([(x1 - t, z0 + t), (x1, z0 + t), (x1, z1 - t), (x1 - t, z1 - t)], 0)):
        xs, zs = [p[0] for p in q], [p[1] for p in q]
        boxr(Drop(g, (0, -1, 0)), min(xs), max(xs), 1.700, yt, min(zs), max(zs))
    poly(g, [[(x0 + t, 1.7065, z0 + t), (x1 - t, 1.7065, z0 + t), (x1 - t, 1.7065, z1 - t), (x0 + t, 1.7065, z1 - t)]], (0, 1, 0), DARK_C, BLACK)
    louvre(g, x0 + t, x1 - t, z0 + t, z1 - t, 1.712, 7, 'x', 0.040, 0.0045, cov=(0.24, 0.12))
    # fan ızgarası
    fx, fz, R = 0.533, 1.850, 0.343
    lathe_sec(g, (fx, 0, fz), 'y', [(R, 1.700), (R, 1.724), (R - 0.004, 1.7275), (R - 0.016, 1.7275), (R - 0.018, 1.724), (R - 0.018, 1.7065)], 40)
    poly(g, [[(x, 1.7068, z) for (x, z) in circle(fx, fz, R - 0.018, 40)]], (0, 1, 0), DARK_C, BLACK)
    ns = 24
    for k in range(ns):
        x = -R + 0.018 + (2 * R - 0.036) * (k + 0.5) / ns
        w = math.sqrt(max(0.0, (R - 0.018) ** 2 - x * x))
        if w < 0.03:
            continue
        s = (2 * R - 0.036) / ns
        pr = [(fx + x - s * 0.24, 1.708), (fx + x - s * 0.24 + 0.006, 1.708), (fx + x + s * 0.18, 1.7245), (fx + x + s * 0.18 - 0.006, 1.7245)]
        wi = math.sqrt(max(0.0, 0.150 ** 2 - x * x))
        spans = [(-w, w)] if wi < 0.01 else [(-w, -wi * 0.96), (wi * 0.96, w)]
        for (a, b) in spans:
            prism(DropIf(g, lambda q, c: abs(q.z) > 0.9 or q.y < -0.9), pr, fz + a, fz + b, 'xy', lvl=1)
    lathe_sec(g, (fx, 0, fz), 'y', [(0.150, 1.708), (0.150, 1.7255), (0.146, 1.729), (0.0, 1.7295)], 28)
    # kare ızgara (susturucu havası): enine kanatlar
    x0, x1, z0, z1 = -0.178, 0.136, 1.880, 2.120
    for (a, b, c, d) in ((x0, x1, z0, z0 + 0.014), (x0, x1, z1 - 0.014, z1), (x0, x0 + 0.014, z0 + 0.014, z1 - 0.014), (x1 - 0.014, x1, z0 + 0.014, z1 - 0.014)):
        boxr(Drop(g, (0, -1, 0)), a, b, 1.704, 1.726, c, d, lvl=1)
    poly(g, [[(x0 + 0.014, 1.7066, z0 + 0.014), (x1 - 0.014, 1.7066, z0 + 0.014), (x1 - 0.014, 1.7066, z1 - 0.014), (x0 + 0.014, 1.7066, z1 - 0.014)]], (0, 1, 0), DARK_C, BLACK, lvl=1)
    louvre(g, x0 + 0.014, x1 - 0.014, z0 + 0.014, z1 - 0.014, 1.708, 9, 'x', 0.015, 0.0040, cov=(0.24, 0.14))
    # yan kutu kapağı (hava filtresi çıkışı): içe eğik üst
    prism(Drop(g, (0, -1, 0)), [(1.013, 1.703), (1.293, 1.767), (1.327, 1.767), (1.333, 1.760), (1.333, 1.630), (1.10, 1.680)], 1.430, 2.070, 'xy')
    with g.lvl(2):
        nn = Vector((-0.223, 0.975, 0)).normalized()
        for z in (1.460, 1.750, 2.040):
            for x in (1.060, 1.265):
                nt(g, (x, 1.703 + (x - 1.013) * 0.2286, z), nn, 0.020, 0.011)


EXC = (1.214, 1.772)       # susturucu ekseni (x, y)


def exhaust(g):
    """Egzoz: kafesi dolduran oval susturucu ve iki boyalı kuşağı, dört yassı çember, köşe rayları, sık baklava tel (gerçek şeritler),
    önde orta kaburgalı tel kubbe, arkada bilezik ve eğik kesik boru."""
    ex, ey = EXC
    ax_, ay_ = 0.120, 0.090
    ell = lambda k, z, n=22: [(ex + ax_ * k * math.cos(2 * math.pi * i / n), ey + ay_ * k * math.sin(2 * math.pi * i / n), z) for i in range(n)]
    rows = [ell(k, z) for (z, k) in ((0.112, 0.02), (0.112, 0.70), (0.120, 0.92), (0.136, 1.0), (0.868, 1.0), (0.900, 0.93), (0.925, 0.66), (0.930, 0.02))]
    T.surf(g, rows, EXH_C, STEEL, closed_u=True, out=lambda c: Vector((c.x - ex, c.y - ey, (c.z - 0.5) * 0.12)))
    for z in (0.190, 0.812):
        T.surf(g, [ell(1.0, z - 0.017), ell(1.045, z - 0.017), ell(1.045, z + 0.017), ell(1.0, z + 0.017)], closed_u=True, lvl=1,
               out=lambda c, z=z: Vector((c.x - ex, c.y - ey, 0)) if abs(c.z - z) < 0.016 else Vector((0, 0, c.z - z)))
    arch = [(1.077, 1.690), (1.077, 1.798), (1.090, 1.838), (1.118, 1.865), (1.158, 1.877), (1.272, 1.877), (1.312, 1.865), (1.338, 1.838), (1.352, 1.798), (1.352, 1.634)]
    L = [0.0]
    for a, b in zip(arch, arch[1:]):
        L.append(L[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))

    def at(s, z, off=0.0):
        s = max(0.0, min(L[-1], s))
        i = max(j for j in range(len(L) - 1) if L[j] <= s + 1e-9)
        t = (s - L[i]) / (L[i + 1] - L[i])
        a, b = arch[i], arch[i + 1]
        ux, uy = (b[0] - a[0]), (b[1] - a[1])
        q = math.hypot(ux, uy)
        return Vector((a[0] + ux * t - uy / q * off, a[1] + uy * t + ux / q * off, z)), Vector((-uy / q, ux / q, 0))

    hoops = (0.155, 0.377, 0.605, 0.838)
    for z in hoops:
        sweep(g, [(p[0], p[1], z) for p in arch], [(-0.019, -0.004), (0.019, -0.004), (0.019, 0.005), (-0.019, 0.005)], None, PAINT, caps=False, up=(0, 0, 1))
    # köşe rayları ve taban çerçevesi
    for s in (L[2] + 0.018, L[7] - 0.018):
        (p, n), (q, _) = at(s, hoops[0]), at(s, hoops[-1])
        M = frame_of(n.cross(Vector((0, 0, 1))) * -1, n, Vector((0, 0, 1)) if (n.cross(Vector((0, 0, 1))) * -1).cross(n).z > 0 else Vector((0, 0, -1)), tuple((p + q) / 2))
        with g.at(M):
            box(g, (0, 0, 0), (0.021, 0.009, abs(q.z - p.z)), None, PAINT, lvl=1)
    boxr(Drop(g, (0, -1, 0)), 1.062, 1.090, 1.684, 1.712, 0.120, 0.872, lvl=1)
    boxr(Drop(g, (0, -1, 0)), 1.340, 1.368, 1.628, 1.672, 0.120, 0.872, lvl=1)

    def ribbon(P, w=0.0044):
        """Tel şeridi: P = [(nokta, dış normal), ...]; dışa bakan ince dörtgenler."""
        A_, B_ = [], []
        for i, (p, n) in enumerate(P):
            d = (P[min(i + 1, len(P) - 1)][0] - P[max(i - 1, 0)][0]).normalized()
            u = d.cross(n).normalized() * (w / 2)
            A_.append(tuple(p + u))
            B_.append(tuple(p - u))
        c = [q[0] for q in P]
        strip(g, A_, B_, lambda m: P[min(range(len(c)), key=lambda i: (c[i] - m).length)][1], WIRE_C, STEEL, lvl=2)

    # baklava tel: 32 mm boyunda, 24 mm eninde gözler
    az, as_ = 0.0320, 0.0240
    for z0, z1 in zip(hoops, hoops[1:]):
        za, zb = z0 + 0.019, z1 - 0.019
        dS = (zb - za) * as_ / az
        k0, k1 = -int(dS / as_) - 1, int(L[-1] / as_) + 1
        for sg in (1, -1):
            for k in range(k0, k1 + 1):
                s0 = k * as_ + 0.004
                # köşe noktalarında kırılan düz şeritler
                cuts = sorted({max(0.0, s0), min(L[-1], s0 + dS)} | {s for s in L if s0 < s < s0 + dS})
                if len(cuts) < 2 or cuts[-1] - cuts[0] < 0.004 or s0 > L[-1] or s0 + dS < 0:
                    continue
                P = []
                for s in cuts:
                    t = (s - s0) / dS
                    z = za + (zb - za) * t if sg > 0 else zb - (zb - za) * t
                    P.append(at(s, z, 0.0012 * sg))
                ribbon(P)
    # önde tel kubbe: ön çemberden aşağı inen kabuk, orta kaburga
    def dome(f, u):
        """f 0–1 yay boyunca, u 0 (çember) – 1 (uç): önce düz ilerler, sonra yuvarlanıp iner."""
        (p, n) = at(L[-1] * f, 0.858)
        a = u * math.pi / 2
        k = math.cos(a) ** 0.62
        cx, cy = ex, 1.735
        yk = cy + (p.y - cy) * k * 0.985
        q = Vector((cx + (p.x - cx) * k, yk, 0.858 + 0.222 * math.sin(a) ** 0.92))
        q.y = max(q.y, ry(max(1.04, min(1.40, q.x))) + 0.003)
        nn = Vector(((p.x - cx) * k, max(0.0, yk - cy) * 1.3 + 0.01, 0.16 * math.sin(a) ** 2)).normalized()
        return q, nn
    nk = 18
    for sg in (1, -1):
        for k in range(-7, nk + 7):
            P = []
            for j in range(8):
                u = j / 7
                f = (k + 0.5) / nk + sg * u * 0.36
                if 0.0 <= f <= 1.0:
                    P.append(dome(f, u))
            if len(P) >= 2:
                ribbon(P, 0.0042)
    rib = [dome(0.5, u / 8) for u in range(9)]
    poly_strap(g, [tuple(p + n * 0.003) for p, n in rib], (1, 0, 0), 0.009, 0.005, lvl=1)
    arc_ = [dome(0.5 + 0.5 * k / 8, 0.52) for k in range(9)]
    poly_strap(g, [tuple(p + n * 0.003) for p, n in arc_], (0, 0, 1), 0.009, 0.005, lvl=1)
    # susturucuya önden giren dirsek: güverteden çıkıp geriye döner
    tube(g, bent([(ex, 1.665, 1.000), (ex, 1.768, 1.000), (ex, 1.772, 0.930)], 0.055), 0.054, EXH_C, STEEL, n=14, caps=False, lvl=1)
    # arka bilezik ve eğik ağızlı boru
    c0 = Vector((1.286, 1.782, 0.116))
    lathe_sec(g, tuple(c0), 'z', [(0.066, -0.045), (0.073, -0.043), (0.073, 0.030), (0.066, 0.032)], 18)
    with g.lvl(2):
        box(g, (1.286, 1.782 - 0.080, 0.100), (0.030, 0.016, 0.036))
        nt(g, (1.301, 1.782 - 0.080, 0.100), (1, 0, 0), 0.016, 0.009)
        wing_nut(g, (1.271, 1.782 - 0.080, 0.100), (-1, 0, 0), 0.8)
    path = [(1.240, 1.776, 0.170), (1.286, 1.782, 0.116), (1.296, 1.782, 0.020), (1.312, 1.778, -0.080), (1.342, 1.768, -0.160), (1.376, 1.757, -0.246)]
    R = 0.066
    nrm = Vector((0.80, 0.0, -0.60)).normalized()       # ağzın eğik kesimi dışa bakar
    P = [Vector(p) for p in path]
    n = 16
    for rr, inner in ((R, False), (R - 0.006, True)):
        rings = []
        for i, p in enumerate(P):
            t = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized()
            u = Vector((0, 1, 0))
            u = (u - t * u.dot(t)).normalized()
            w = t.cross(u)
            ring = []
            for k in range(n):
                a = 2 * math.pi * k / n
                q = p + rr * (math.cos(a) * u + math.sin(a) * w)
                if i == len(P) - 1:
                    q = q + t * (-(q - p).dot(nrm) / max(0.2, t.dot(nrm)))
                ring.append(q)
            rings.append(ring)
        if inner:
            T.surf(g, rings[2:], 0x1C1814, STEEL, closed_u=True, out=lambda c: -(c - min(P, key=lambda q: (q - c).length)), lvl=1)
            T.surf(g, [list(outer_last), rings[-1]], EXH_C, STEEL, closed_u=True, out=lambda c: nrm)
        else:
            T.surf(g, rings, EXH_C, STEEL, closed_u=True, out=lambda c: c - min(P, key=lambda q: (q - c).length))
            outer_last = rings[-1]


def spotlight(g):
    """Tavandaki küçük projektör: davul gövde, çatal, ayak ve önündeki kutu."""
    c = (0.896, 1.800, 0.736)
    with g.lvl(1):
        lathe_sec(g, c, 'z', [(0.0, -0.062), (0.052, -0.062), (0.062, -0.050), (0.062, 0.040), (0.067, 0.042), (0.067, 0.056), (0.058, 0.058), (0.055, 0.052)], 18)
        lathe_sec(g, c, 'z', [(0.055, 0.052), (0.030, 0.056), (0.0, 0.057)], 18, 1, DLENS_C, GLASS)
        tube(g, bent([(0.826, 1.800, 0.736), (0.826, 1.735, 0.736), (0.966, 1.735, 0.736), (0.966, 1.800, 0.736)], 0.025), 0.007, None, PAINT, n=6)
        cylp(g, (0.896, 1.700, 0.736), (0.896, 1.738, 0.736), 0.018, n=10, caps=False)
        frust(g, rrect(0.846, -0.790, 0.946, -0.682, 0.012, 1), 0.0, 0.010, 0.003, M=RM(1.700))
        boxr(Drop(g, (0, -1, 0)), 0.850, 0.940, 1.700, 1.752, 0.835, 0.905, bev=0.006)
    with g.lvl(2):
        for s in (1, -1):
            nt(g, (0.896 + s * 0.074, 1.800, 0.736), (s, 0, 0), 0.020, 0.012)
            nt(g, (0.896 + s * 0.036, 1.710, 0.700), (0, 1, 0), 0.014, 0.008)
        tube(g, bent([(0.896, 1.795, 0.676), (0.890, 1.745, 0.640), (0.870, 1.706, 0.660)], 0.03), 0.005, BLACK_C, RUBBER, n=6, caps=False)


def wing_nut(g, c, n, k=1.0, col=BRIGHT_C, cls=BRIGHT):
    """Kelebek somun: konik göbek ve iki kulak."""
    M = Tr(*c) @ frame(n)
    with g.at(M):
        cyl(g, (0, 0, 0.007 * k), 0.010 * k, 0.014 * k, 'z', col, cls, n=6, r2=0.006 * k)
        for s in (1, -1):
            o = [(s * 0.005 * k, 0.004 * k), (s * 0.016 * k, 0.010 * k), (s * 0.026 * k, 0.026 * k), (s * 0.019 * k, 0.031 * k), (s * 0.010 * k, 0.018 * k), (s * 0.004 * k, 0.013 * k)]
            prism(g, o, -0.0018 * k, 0.0018 * k, 'xz', col, cls)


def so(x, z, h=0.0):
    """Tavanda ya da omuzda nokta; h yüzeyden yükseklik."""
    s = 1.0 if x > 0 else -1.0
    n = Vector((0.2065 * s, 0.9785, 0.0)) if abs(x) > 1.04 else Vector((0.0, 1.0, 0.0))
    return Vector((x, ry(x), z)) + n * h


def cap(g, c, R, hinge, latch):
    """Dolum kapağı: yüzeyle bir, ince kabarık kenarlı disk; ortada kısa çubuk tutamak, menteşe mili, L biçimli mandal teli."""
    side = 1 if c[0] > 0 else -1
    with g.at(shm(c[0], c[1], side)), g.lvl(1):
        lathe_sec(g, (0, 0, 0), 'z', [(R + 0.010, 0.0), (R + 0.009, 0.008), (R + 0.002, 0.012), (R - 0.006, 0.010), (R - 0.009, 0.005), (R * 0.55, 0.0065), (0.0, 0.007)], 26)
        handle(g, (0.0, -0.034, 0.006), (0.0, 0.034, 0.006), (0, 0, 1), 0.020, 0.0055, WORN_C, STEEL)
    d = Vector((hinge[0] - c[0], hinge[1] - c[1])).normalized()
    t = Vector((-d.y, d.x))
    p = Vector(hinge)
    with g.lvl(1):
        a, b = p - t * 0.032, p + t * 0.032
        cylp(g, so(a.x, a.y, 0.012), so(b.x, b.y, 0.012), 0.0105, n=10)
        q0, q1 = p - d * 0.004, p - d * 0.030
        for s in (-0.018, 0.018):
            u0, u1 = q0 + t * s, q1 + t * s
            cylp(g, so(u0.x, u0.y, 0.012), so(u1.x, u1.y, 0.009), 0.0070, n=6)
        tube(g, bent([so(latch[0][0], latch[0][1], 0.012), so(latch[1][0], latch[1][1], 0.012), so(latch[2][0], latch[2][1], 0.010)], 0.012), 0.0062, WORN_C, STEEL, n=6)
        with g.lvl(2):
            nt(g, so(latch[1][0], latch[1][1], 0.016), so(latch[1][0], latch[1][1], 1.0) - so(latch[1][0], latch[1][1], 0.0), 0.018, 0.010)
            nt(g, so(latch[0][0], latch[0][1], 0.010), so(latch[0][0], latch[0][1], 1.0) - so(latch[0][0], latch[0][1], 0.0), 0.018, 0.010, washer=True)


def clamp(g, c, ax, r, h, wing=False, w=0.026):
    """Alet kelepçesi: c (x, z) aletin altındaki yer, ax aletin yönü (dx, dz), r alet yarıçapı, h ekseninin yüksekliği. Üstten geçen
    sac, iki ayak; bir yanında kelebek ya da T başlı vida, ötekinde somun."""
    side = 1 if c[0] > 0 else -1
    a = Vector((ax[0] / 0.9785, -ax[1], 0)).normalized()
    M = shm(c[0], c[1], side) @ frame_of(Vector((a.y, -a.x, 0)), a, Vector((0, 0, 1)), (0, 0, 0))
    R = r + 0.0035
    pts = [(-R - 0.036, 0, 0.003), (-R - 0.004, 0, 0.003), (-R, 0, 0.010)]
    pts += [(-R * math.cos(math.pi * k / 6), 0, h + R * math.sin(math.pi * k / 6)) for k in range(7)]
    pts += [(R, 0, 0.010), (R + 0.004, 0, 0.003), (R + 0.036, 0, 0.003)]
    with g.at(M), g.lvl(1):
        poly_strap(g, pts, (0, 1, 0), w / 2, 0.0036)
        with g.lvl(2):
            x = R + 0.021
            if wing:
                cylp(g, (x, 0, 0.004), (x, 0, 0.026), 0.0055, STEEL_C, STEEL, n=6)
                wing_nut(g, (x, 0, 0.010), (0, 0, 1), 0.8)
            else:
                cylp(g, (x, 0, 0.004), (x, 0, 0.034), 0.0070, STEEL_C, STEEL, n=8)
                cylp(g, (x, -0.022, 0.033), (x, 0.022, 0.033), 0.0052, WORN_C, STEEL, n=6)
            nt(g, (-x, 0, 0.004), (0, 0, 1), 0.017, 0.009)


def octsec(c, u, v, a, b, k=0.32):
    """Pahlı dikdörtgen kesit: c merkez, u ve v yarı eksen yönleri, a ve b yarı boylar."""
    m = min(a, b) * k
    return [tuple(c + u * p + v * q) for (p, q) in ((a, -b + m), (a, b - m), (a - m, b), (-a + m, b), (-a, b - m), (-a, -b + m), (-a + m, -b), (a - m, -b))]


def tools_right(g):
    """Sağ omuzda aletler: balyoz, balta, kazma başı, kürek, levye; her birinin kendi kelepçesi."""
    N = Vector((-0.2065, 0.9785, 0.0))
    U = Vector((0.9785, 0.2065, 0.0))           # içe (aracın soluna)
    Z = Vector((0, 0, 1))
    with g.lvl(1):
        # balyoz: ortası boğumlu pahlı kafa, sap
        T.loft(g, [octsec(so(x, 0.238, 0.033), Z, N, r, r) for (x, r) in ((-1.290, 0.0245), (-1.284, 0.0290), (-1.258, 0.0290), (-1.238, 0.0240), (-1.170, 0.0240), (-1.150, 0.0290), (-1.124, 0.0290),
                                                                      (-1.118, 0.0245))], STEEL_C, STEEL)
        cylp(g, so(-1.2085, 0.262, 0.033), so(-1.196, -0.657, 0.026), 0.0165, WOOD_H, WOOD, n=10)
        # balta: kamadan ağza açılan baş, sap
        cylp(g, so(-1.131, -0.031, 0.026), so(-1.1115, -0.892, 0.030), 0.0150, WOOD_H, WOOD, n=10)
        T.loft(g, [[tuple(so(x, za, 0.030 - t)), tuple(so(x, zb, 0.030 - t)), tuple(so(x, zb, 0.030 + t)), tuple(so(x, za, 0.030 + t))] for (x, za, zb, t) in
                   ((-1.076, -0.838, -0.890, 0.0140), (-1.132, -0.836, -0.888, 0.0165), (-1.176, -0.826, -0.904, 0.0095), (-1.222, -0.812, -0.926, 0.0045), (-1.244, -0.808, -0.936, 0.0010))], STEEL_C, STEEL)
        # kazma başı: önde sivri uç, sap gözü, arkada yassı çapa ağzı
        T.loft(g, [octsec(so(x, z, h), U, N, a, b) for (x, z, h, a, b) in ((-1.313, 0.230, 0.016, 0.0040, 0.0040), (-1.315, 0.180, 0.024, 0.0100, 0.0090), (-1.318, 0.120, 0.030, 0.0140, 0.0125),
                                                                     (-1.317, 0.088, 0.032, 0.0170, 0.0170))], STEEL_C, STEEL)
        cylp(g, so(-1.316, 0.064, 0.008), so(-1.316, 0.064, 0.058), 0.0285, STEEL_C, STEEL, n=14)
        cylp(g, so(-1.316, 0.064, 0.0582), so(-1.316, 0.064, 0.0588), 0.0190, 0x15110E, BLACK, n=12, lvl=2)
        T.loft(g, [octsec(so(x, z, h), U, N, a, b) for (x, z, h, a, b) in ((-1.317, 0.040, 0.032, 0.0160, 0.0160), (-1.318, 0.018, 0.031, 0.0145, 0.0130), (-1.3125, -0.006, 0.028, 0.0335, 0.0085),
                                                                     (-1.300, -0.085, 0.022, 0.0370, 0.0055), (-1.288, -0.163, 0.014, 0.0400, 0.0025))], STEEL_C, STEEL)
        # kürek: D tutamak, sap, iki kovan, çukur ağız
        a, b, y_ = so(-1.239, -0.335, 0.036), so(-1.339, -0.319, 0.036), so(-1.2935, -0.432, 0.030)
        cylp(g, a, b, 0.0135, WOOD_H, WOOD, n=10)
        for k in (0.10, 0.90):
            tube(g, bent([tuple(a.lerp(b, k)), tuple(a.lerp(b, k) + Vector((0, -0.002, -0.034))), tuple(y_)], 0.02), 0.0078, None, PAINT, n=6)
        cylp(g, y_ + Vector((0, 0, 0.012)), so(-1.292, -0.502, 0.030), 0.0180, None, PAINT, n=10)
        cylp(g, so(-1.292, -0.500, 0.030), so(-1.303, -0.926, 0.030), 0.0155, WOOD_H, WOOD, n=10)
        cylp(g, so(-1.303, -0.922, 0.030), so(-1.309, -1.062, 0.026), 0.0180, None, PAINT, n=10, r2=0.0230)
        rows = []
        for (z, hw, lift, dip) in ((-1.030, 0.074, 0.026, 0.004), (-1.044, 0.092, 0.026, 0.007), (-1.130, 0.095, 0.024, 0.013), (-1.200, 0.086, 0.021, 0.011), (-1.240, 0.056, 0.017, 0.006), (-1.262, 0.018, 0.013, 0.001)):
            rows.append([tuple(so(-1.3095 + hw * q, z, lift - dip * (1 - q * q) + 0.004)) for q in (-1, -0.6, -0.2, 0.2, 0.6, 1)])
        T.surf(g, rows, out=lambda c: N)
        T.surf(g, [[tuple(Vector(p) - N * 0.004) for p in r] for r in rows], out=lambda c: -N, lvl=2)
        edge = [r[0] for r in rows] + [r[-1] for r in rows[::-1]]
        strip(g, edge, [tuple(Vector(p) - N * 0.004) for p in edge], lambda c: c - so(-1.3095, -1.13, 0.02), lvl=2)
        # levye
        lathe_seg(g, so(-1.381, 0.034, 0.026), so(-1.380, -1.030, 0.026), [(0.0, 0.0), (0.0170, 0.0), (0.0205, 0.004), (0.0205, 0.996), (0.0170, 1.0), (0.0, 1.0)], STEEL_C, STEEL, n=12)
    clamp(g, (-1.2075, 0.190), (0.012, 0.88), 0.0165, 0.033)
    clamp(g, (-1.2045, -0.060), (0.012, 0.88), 0.0165, 0.031, True)
    clamp(g, (-1.1190, -0.570), (0.02, 0.86), 0.0150, 0.028)
    clamp(g, (-1.3805, -0.620), (0.0, 1.0), 0.0205, 0.026, True)
    clamp(g, (-1.3155, 0.165), (0.0, 1.0), 0.0120, 0.026, True)
    clamp(g, (-1.2980, -0.700), (0.02, 1.0), 0.0155, 0.030)
    clamp(g, (-1.2890, -0.327), (1.0, -0.16), 0.0135, 0.036)
    with g.lvl(1):
        # çapa ağzının şerit bağı, baltanın ağız kılıfı, küreğin ucundaki bant
        poly_strap(g, [so(-1.234, -0.176, 0.002), so(-1.242, -0.176, 0.022), so(-1.344, -0.180, 0.022), so(-1.352, -0.180, 0.002)], (0, 0, 1), 0.022, 0.0036)
        poly_strap(g, [so(-1.247, -0.950, 0.002), so(-1.249, -0.938, 0.040), so(-1.247, -0.806, 0.040), so(-1.245, -0.794, 0.002)], U, 0.014, 0.0036)
        poly_strap(g, [so(-1.232, -1.242, 0.002), so(-1.240, -1.242, 0.026), so(-1.380, -1.242, 0.026), so(-1.388, -1.242, 0.002)], (0, 0, 1), 0.012, 0.0036)
        with g.lvl(2):
            for (x, z) in ((-1.226, -0.176), (-1.360, -0.180), (-1.224, -1.242), (-1.396, -1.242)):
                nt(g, so(x, z, 0.001), N, 0.016, 0.010, washer=True)


def spare_shoe(g, x):
    """Omuzda yedek palet baklası: pabucu altta, kılavuz dişi yukarıda, eni aracın boyunca; kenarlarında L kıskaçlar."""
    n = Vector((0.2065, 0.9785, 0.0))
    M = frame_of(Vector((0, 0, 1)), (-n).cross(Vector((0, 0, 1))), -n, tuple(so(x, -1.070, 0.034)))
    with g.at(M), g.lvl(1):
        H.shoe(g)
        prism(g, inset(H._TRAY, 0.001), -0.0094, 0.0118, 'xy', H.TRACK_C, STEEL)
        cyl(g, (0, -H.PITCH_T / 2, 0), 0.0205, 0.386, 'x', H.TRACK_C, STEEL, n=8)
        with g.lvl(2):
            for s in (1, -1):
                with g.at(Matrix.Diagonal((s, 1, 1, 1))):
                    lathe_sec(g, (0, -H.PITCH_T / 2, 0), 'x', [(0.0215, 0.128), (0.0252, 0.133), (0.0252, 0.194), (0.0215, 0.198), (0.0130, 0.198), (0.0115, 0.1935), (0.0, 0.1935)], 8, 1, H.TRACK_C, STEEL)
            nt(g, (0.058, 0.0, -0.0155), (0, 0, -1), 0.028, 0.012, H.TRACK_C, STEEL)
    with g.lvl(1):
        for dx in (-0.052, 0.052):
            for z, s in ((-0.862, 1), (-1.278, -1)):
                boxr(g, x + dx - 0.012, x + dx + 0.012, ry(x + dx) - 0.003, ry(x + dx) + 0.052, z - 0.003, z + 0.003)
                boxr(g, x + dx - 0.012, x + dx + 0.012, ry(x + dx) + 0.046, ry(x + dx) + 0.052, min(z, z - s * 0.030), max(z, z - s * 0.030))
                boxr(g, x + dx - 0.012, x + dx + 0.012, ry(x + dx) - 0.004, ry(x + dx) + 0.005, min(z, z + s * 0.034), max(z, z + s * 0.034))
                with g.lvl(2):
                    nt(g, (x + dx, ry(x + dx) + 0.005, z + s * 0.021), (0.2, 1, 0), 0.016, 0.009)


def track_tool(g, x, h):
    """Palet bağlama takımı: iki ucunda kovan ve dışa bakan kavisli yassı çene, ortada vidalı çubuk."""
    with g.at(shm(x, 0.0, 1)), g.lvl(1):
        for a, b in ((0.330, 0.470), (0.700, 0.840)):
            cylp(g, (0, a, h), (0, b, h), 0.0220, None, PAINT, n=12)
        cylp(g, (0, 0.468, h), (0, 0.702, h), 0.0125, STEEL_C, STEEL, n=8)
        for v in (0.320, 0.850):
            sphere(g, (0, v, h), 0.0145, STEEL_C, STEEL, n=10, m=6)
        claw = [(0.008, 0.338), (0.046, 0.329), (0.084, 0.338), (0.106, 0.360), (0.110, 0.392), (0.097, 0.392), (0.088, 0.374), (0.062, 0.364), (0.036, 0.374), (0.024, 0.408), (0.008, 0.410)]
        prism(g, claw, h - 0.007, h + 0.007, 'xy')
        prism(g, [(p[0], 1.170 - p[1]) for p in claw], h - 0.007, h + 0.007, 'xy')
        for v in (0.383, 0.775):
            for u in (0.076, -0.064):
                boxr(Drop(g, (-0.2065, -0.9785, 0)), u - 0.014, u + 0.014, v - 0.014, v + 0.014, 0.0, h - 0.004)
    clamp(g, (x, -0.585), (0.0, 1.0), 0.0125, h, True)


def left_gear(g):
    """Sol arka omuz: iki palet bağlama takımı, yan yana iki yedek bakla."""
    track_tool(g, 1.263, 0.036)
    track_tool(g, 1.131, 0.036)
    for x in (1.312, 1.165):
        spare_shoe(g, x)


def smoke(g):
    """Sol arka köşe sis atıcısı (sağ için aynala): iki ayaklı kutu, üç boru; borular öne-dışa ve yukarı bakar."""
    x0, x1 = 0.795, 1.250
    # kutu: yan görünüşü üst arkası yuvarlak, üst önü eğik
    prof = [(-1.530, 1.759), (-1.500, 1.800), (-1.500, 1.900), (-1.545, 1.962), (-1.590, 1.968), (-1.625, 1.950), (-1.640, 1.915), (-1.640, 1.759)]
    prism(g, prof, x0, x1, 'zy')
    with g.lvl(1):
        boxr(g, x0 + 0.004, x1 - 0.004, 1.751, 1.759, -1.500, -1.305)
        for x in (0.832, 1.222):
            prism(g, [(-1.500, 1.759), (-1.310, 1.759), (-1.500, 1.862)], x - 0.004, x + 0.004, 'zy')
        for x in (0.860, 1.190):
            for z in (-1.482, -1.420):
                cylp(g, (x, ry(x) - 0.006, z), (x, 1.752, z), 0.0135, n=10, caps=False)
                with g.lvl(2):
                    lathe_sec(g, (x, ry(x), z), 'y', [(0.0240, -0.004), (0.0220, 0.005), (0.0135, 0.010)], 10, pat=P_WELD)
                    if z > -1.45:
                        nt(g, (x, 1.759, z), (0, 1, 0), 0.022, 0.012)
        # yan kapak şeritleri
        for x in (x0 + 0.004, x1 - 0.004):
            prism(g, inset(prof, 0.012), x - 0.007, x + 0.007, 'zy', lvl=2)
    tubes = (((1.211, 1.936, -1.446), (1.361, 2.043, -1.235)), ((1.059, 1.906, -1.419), (1.164, 2.031, -1.176)), ((0.907, 1.912, -1.399), (0.950, 2.032, -1.156)))
    for (a, b) in tubes:
        a, b = Vector(a), Vector(b)
        u = (b - a).normalized()
        back = a - u * 0.110
        L = (b - back).length
        t = lambda d: d / L
        r = 0.038
        M, _ = look(back, b)
        with g.at(M):
            lathe_sec(g, (0, 0, 0), 'z', [(0.030, 0.0), (0.043, 0.030), (0.047, 0.055), (0.047, 0.075), (0.042, 0.078), (0.042, 0.086), (0.047, 0.089), (0.047, 0.108),
                                          (0.040, 0.113), (r, 0.118), (r, L - 0.002), (r - 0.002, L), (r - 0.0055, L), (r - 0.0065, L - 0.004)], 16)
            lathe_sec(g, (0, 0, 0), 'z', [(r - 0.0065, L - 0.004), (r - 0.0065, L - 0.14), (0.0, L - 0.14)], 16, 1, 0x1D1D1A, BLACK)
            with g.lvl(2):
                box(g, (0, 0.047, 0.082), (0.024, 0.014, 0.034))
                nt(g, (0.0, 0.054, 0.082), (0, 1, 0), 0.016, 0.009)
        with g.lvl(2):
            # ateşleme kablosu: borunun dibinden kutuya
            tube(g, bent([tuple(back + u * 0.03 - Vector((0, 0.040, 0))), (back.x - 0.02, back.y - 0.06, back.z + 0.03), (back.x - 0.03, 1.790, -1.500)], 0.03), 0.005, BLACK_C, RUBBER, n=6, caps=False)
    with g.lvl(2):
        for x in (0.900, 1.022, 1.145):
            nt(g, (x, 1.800, -1.640), (0, 0, -1), 0.020, 0.011)
        for x in (0.815, 0.885, 1.160, 1.230):
            nt(g, (x, ry(x) + 0.010, -1.425), (0, 1, 0), 0.018, 0.010)


def antenna(g):
    """Sol anten (sağ için aynala): arkaya 31° yatık; yatık kovan ve bilezik, siyah oluklu izolatör, uzun ince kırbaç; içte yuvarlak
    tepeli ayak levhası ve mili."""
    d = Vector((0, 1, -0.609)).normalized()
    c = Vector((0.727, 1.800, -1.330))
    M, _ = look(c, c + d)
    with g.at(M):
        lathe_sec(g, (0, 0, 0), 'z', [(0.0, -0.062), (0.050, -0.062), (0.055, -0.056), (0.055, 0.040), (0.051, 0.045), (0.042, 0.046), (0.042, 0.070), (0.038, 0.075), (0.024, 0.075)], 18)
        prof = [(0.024, 0.074)]
        n = 9
        for k in range(n):
            z = 0.082 + k * 0.0245
            r = 0.0215 - 0.0055 * k / (n - 1)
            prof += [(r, z), (r + 0.0050, z + 0.006), (r + 0.0050, z + 0.0125), (r, z + 0.0185)]
        prof += [(0.0155, 0.306), (0.0150, 0.316)]
        lathe_sec(g, (0, 0, 0), 'z', prof, 12, 1, BLACK_C, RUBBER, lvl=1)
        lathe_sec(g, (0, 0, 0), 'z', [(0.0125, 0.315), (0.0125, 0.336), (0.0080, 0.340)], 10, 1, WORN_C, STEEL, lvl=1)
        with g.lvl(2):
            for k in range(3):
                a = 0.5 + k * 2.0944
                nt(g, (0.055 * math.cos(a), 0.055 * math.sin(a), 0.020), (math.cos(a), math.sin(a), 0), 0.015, 0.008)
    tip = c + d * 2.315
    tube(g, [tuple(c + d * 0.300), tuple(c + d * 1.25 + Vector((0.003, 0.006, 0.004))), tuple(tip + Vector((0.008, 0, 0)))], 0.0062, 0x3A3A34, STEEL, n=5, r1=0.0034)
    # ayak: yuvarlak tepeli levha, göbek, mil
    zc, yc, R = -1.315, 1.797, 0.070
    o = [(zc - R, 1.699), (zc + R, 1.699)] + [(zc + R * math.cos(math.pi * k / 10), yc + R * math.sin(math.pi * k / 10)) for k in range(11)]
    prism(Drop(g, (0, -1, 0)), o, 0.606, 0.630, 'zy')
    band = [(0.6195, q[1], q[0]) for q in [(zc + R, 1.699)] + o[2:] + [(zc - R, 1.699)]]
    poly_strap(g, band, (1, 0, 0), 0.0205, 0.013, STEEL_C, STEEL)
    with g.lvl(1):
        lathe_sec(g, (0, yc, zc), 'x', [(0.066, 0.630), (0.066, 0.639), (0.050, 0.639), (0.048, 0.634), (0.030, 0.634), (0.028, 0.645), (0.0, 0.646)], 20)
        lathe_sec(g, (0, yc, zc), 'x', [(0.0, 0.598), (0.030, 0.598), (0.034, 0.603), (0.034, 0.610)], 16)
        cylp(g, (0.640, yc, zc - 0.004), (0.690, yc + 0.002, zc - 0.012), 0.0185, STEEL_C, STEEL, n=10)
        boxr(Drop(g, (0, -1, 0)), 0.585, 0.660, 1.699, 1.709, zc - 0.082, zc + 0.082)
        with g.lvl(2):
            for (z, y) in ((zc - 0.050, 1.722), (zc + 0.050, 1.722)):
                nt(g, (0.630, y, z), (1, 0, 0), 0.018, 0.010)
            for k in range(6):
                a = 2 * math.pi * (k + 0.5) / 6
                nt(g, (0.639, yc + 0.058 * math.sin(a), zc + 0.058 * math.cos(a)), (1, 0, 0), 0.012, 0.006)


def rear_roof(g):
    """Tavanın arka kenarı: ayaklı eğik kutu, sac askı, iki kelepçeli çatallı uzun çubuk."""
    with g.lvl(1):
        # eğik kutu: ince lama ayak üstünde
        a = math.radians(25)
        with g.at(Tr(0.385, 1.855, -1.290) @ Rz(a)):
            boxr(g, -0.0935, 0.0935, -0.035, 0.035, -0.035, 0.035, bev=0.007)
            with g.lvl(2):
                boxr(g, -0.099, -0.0935, -0.030, 0.030, -0.030, 0.030)
                for s in (1, -1):
                    nt(g, (s * 0.070, 0.035, 0.0), (0, 1, 0), 0.014, 0.008)
        poly_strap(g, [(0.411, 1.699, -1.300), (0.411, 1.703, -1.318), (0.399, 1.884, -1.326)], (1, 0, 0), 0.019, 0.005)
        # sac askı
        poly_strap(g, [(-0.397, 1.702, -1.245), (-0.397, 1.705, -1.268), (-0.402, 1.870, -1.272), (-0.404, 1.876, -1.280), (-0.432, 1.705, -1.368), (-0.432, 1.702, -1.392)], (1, 0, 0), 0.013, 0.0045)
        # uzun çubuk: solda sivri çatal, sağda yassı geniş çatal
        yb, z = 1.741, -1.445
        cylp(g, (0.402, yb, z), (-0.545, yb, z), 0.0135, STEEL_C, STEEL, n=8)
        for s in (1, -1):
            T.loft(g, [[(x, yb - hy, z + s * c - w), (x, yb - hy, z + s * c + w), (x, yb + hy, z + s * c + w), (x, yb + hy, z + s * c - w)] for (x, c, w, hy) in
                       ((0.400, 0.007, 0.0070, 0.0110), (0.460, 0.010, 0.0075, 0.0085), (0.530, 0.012, 0.0055, 0.0060), (0.596, 0.010, 0.0015, 0.0020))], STEEL_C, STEEL)
            T.loft(g, [[(x, yb - hy, z + s * c - w), (x, yb - hy, z + s * c + w), (x, yb + hy, z + s * c + w), (x, yb + hy, z + s * c - w)] for (x, c, w, hy) in
                       ((-0.540, 0.008, 0.0080, 0.0115), (-0.580, 0.017, 0.0120, 0.0075), (-0.650, 0.021, 0.0110, 0.0050), (-0.702, 0.022, 0.0070, 0.0020))], STEEL_C, STEEL)
        for x in (0.410, -0.465):
            boxr(Drop(g, (0, -1, 0)), x - 0.017, x + 0.017, 1.699, 1.734, z - 0.030, z + 0.030, bev=0.004)
            boxr(g, x - 0.015, x + 0.015, 1.745, 1.763, z - 0.028, z + 0.028, bev=0.004)
            for s in (1, -1):
                boxr(g, x - 0.013, x + 0.013, 1.730, 1.748, z + s * 0.024 - 0.005, z + s * 0.024 + 0.005, lvl=2)
            with g.lvl(2):
                cylp(g, (x, 1.762, z + 0.020), (x, 1.786, z + 0.020), 0.0055, STEEL_C, STEEL, n=6)
                cylp(g, (x - 0.022, 1.784, z + 0.020), (x + 0.022, 1.784, z + 0.020), 0.0048, WORN_C, STEEL, n=6)


def elbow(g):
    """Omuzda, sis atıcının altında ağzı arkaya bakan dirsekli kablo rakoru (sol)."""
    with g.lvl(1):
        x, z = 1.262, -1.388
        tube(g, bent([(x, ry(x) - 0.006, z), (x, 1.716, z), (x, 1.722, z - 0.046)], 0.03), 0.0170, None, PAINT, n=10, caps=False)
        lathe_sec(g, (x, 1.722, z - 0.044), 'z', [(0.0115, -0.004), (0.0125, -0.014), (0.0215, -0.014), (0.0215, 0.002), (0.0170, 0.004)], 12)
        lathe_sec(g, (x, 1.722, z - 0.044), 'z', [(0.0, -0.005), (0.0120, -0.005)], 10, 1, 0x141412, BLACK)
        lathe_sec(g, (x, ry(x), z), 'y', [(0.030, -0.008), (0.028, 0.006), (0.017, 0.012)], 12, pat=P_WELD)


def roof(g):
    driver_hatch(g)
    gunner_hatch(g)
    cupola(g)
    engine_deck(g)
    exhaust(g)
    spotlight(g)
    # yuvarlak erişim kapağı (sağ)
    lathe_sec(g, (-0.740, 0, 1.430), 'y', [(0.480, 1.697), (0.480, 1.734), (0.473, 1.742), (0.440, 1.744), (0.0, 1.746)], 48)
    torus(g, (-0.740, 1.7125, 1.430), 'y', 0.4875, 0.0105, ROPE_C, RUBBER, n=48, m=6, lvl=1)
    # ufak tefek: halkalar, tutamaklar, dolum kapakları
    with g.lvl(1):
        yk = ry(1.157)
        poly_strap(g, bent([(1.157, yk - 0.006, 2.621), (1.157, 1.7885, 2.621), (1.157, 1.7885, 2.673), (1.157, yk - 0.006, 2.673)], 0.012), (1, 0, 0), 0.0235, 0.0135)
        nt(g, (1.157, 1.795, 2.640), (0, 1, 0), 0.026, 0.012, lvl=2)
        lathe_sec(g, (-1.317, ry(1.317), 2.674), 'y', [(0.0205, -0.008), (0.0205, 0.052), (0.0185, 0.056), (0.0122, 0.058), (0.0117, 0.112), (0.0095, 0.117), (0.0, 0.118)], 12)
        tube(g, bent([(1.180, ry(1.18) - 0.002, 2.400), (1.182, ry(1.18) + 0.062, 2.380), (1.082, ry(1.08) + 0.050, 2.398), (1.066, ry(1.066) - 0.002, 2.414)], 0.02), 0.0068, None, PAINT, n=6, caps=False)
        handle(g, (0.480, 1.704, 1.206), (0.585, 1.704, 1.206), (0, 1, 0), 0.036, 0.007)
        handle(g, (-1.394, ry(1.394), 0.365), (-1.394, ry(1.394), 0.492), (-0.25, 1, 0), 0.034, 0.0065)
        handle(g, (1.394, ry(1.394), 0.350), (1.394, ry(1.394), 0.470), (0.25, 1, 0), 0.034, 0.0065)
        handle(g, (-0.620, 1.704, 0.760), (-0.500, 1.704, 0.760), (0, 1, 0), 0.036, 0.007)
    cap(g, (-1.194, 0.856), 0.085, (-1.289, 0.856), ((-1.097, 0.876), (-1.101, 0.806), (-1.057, 0.802)))
    cap(g, (1.165, -0.209), 0.082, (1.077, -0.189), ((1.263, -0.198), (1.261, -0.255), (1.310, -0.278)))
    # ayaklı alet kutusu (sağ)
    with g.lvl(1):
        boxr(g, -1.262, -1.146, 1.812, 1.866, 0.415, 0.523, bev=0.006)
        for x, xf in ((-1.156, -1.138), (-1.252, -1.296)):
            poly_strap(g, [tuple(so(xf - 0.022 * (1 if xf < -1.2 else -1), 0.480, 0.002)), tuple(so(xf, 0.480, 0.003)), (x, 1.812, 0.480), (x, 1.850, 0.480)], (0, 0, 1), 0.012, 0.005)
            nt(g, so(xf - 0.014 * (1 if xf < -1.2 else -1), 0.480, 0.004), (-0.2, 1, 0), 0.014, 0.008, lvl=2)
    # 20 mm halkasının oturduğu cıvatalı geniş tavan levhası (yalnız kenar yükseltisi; ortası etek flanşının altında)
    out = rrect(-0.925, -0.590, 0.925, 1.128, 0.09, 4)
    sheet(g, out, [circle(0, 0, 0.56, 40)], RM(1.7045), 0.006)
    with g.lvl(2):
        m = inset(out, 0.030)
        P = [Vector(p) for p in m]
        per = [0.0]
        for i in range(len(P)):
            per.append(per[-1] + (P[(i + 1) % len(P)] - P[i]).length)
        N = 38
        for k in range(N):
            d = per[-1] * k / N
            i = max(j for j in range(len(P)) if per[j] <= d)
            q = P[i].lerp(P[(i + 1) % len(P)], (d - per[i]) / max(1e-6, per[i + 1] - per[i]))
            if abs(q.y) < 0.62 and abs(q.x) < 0.62:
                continue
            nt(g, (q.x, 1.7045, -q.y), (0, 1, 0), 0.021, 0.012)
    tools_right(g)
    left_gear(g)
    rear_roof(g)
    for M in (ID, SIDE):
        with g.at(M):
            smoke(g)
            antenna(g)
            elbow(g)


# ================================================================ ARKA
rz = H.rz
ARKA_IN = (0, 0.153, 0.988)            # arka levhanın içe bakan yönü (Drop için)
ZB, ZS = 0.042, 0.080                  # büyük ve küçük kapının yüz yüksekliği


def RP(y0=1.10):
    """Arka levha çerçevesi: yerel x = dünya −x (arkadan bakınca sağ), y levha boyunca yukarı, z dışa."""
    return frame_of(Vector((-1, 0, 0)), Vector((0, 0.98820, -0.15317)), Vector((0, -0.15317, -0.98820)), (0, y0, rz(y0)))


def ry_(y):
    return (y - 1.10) / 0.9882


def rpoly(pts, rad, n=4):
    """Köşeleri yay olan çokgen (rad tek sayı ya da köşe başına)."""
    out = []
    N = len(pts)
    for i in range(N):
        p0, p1, p2 = Vector(pts[i - 1]), Vector(pts[i]), Vector(pts[(i + 1) % N])
        r = rad[i] if isinstance(rad, (list, tuple)) else rad
        if r <= 0:
            out.append(tuple(p1))
            continue
        u, v = (p0 - p1).normalized(), (p2 - p1).normalized()
        an = u.angle(v)
        d = r / math.tan(an / 2)
        c = p1 + (u + v).normalized() * (r / math.sin(an / 2))
        va, vb = p1 + u * d - c, p1 + v * d - c
        A, B = math.atan2(va.y, va.x), math.atan2(vb.y, vb.x)
        dA = (B - A + math.pi) % (2 * math.pi) - math.pi
        out += [(c.x + r * math.cos(A + dA * k / n), c.y + r * math.sin(A + dA * k / n)) for k in range(n + 1)]
    return out


def dish(g, out, z0, z1, d, hole=None, lvl=None):
    """Kabartmalı kapı: geniş pahlı kenar ve düz yüz (hole: üstüne gelen küçük kapının yeri)."""
    inn = inset(out, d)
    lp, li = out + out[:1], inn + inn[:1]
    cx, cy = sum(p[0] for p in out) / len(out), sum(p[1] for p in out) / len(out)
    strip(g, [(p[0], p[1], z0) for p in lp], [(p[0], p[1], z1) for p in li], lambda c: Vector((c.x - cx, c.y - cy, 0.5)), lvl=lvl)
    poly(g, [[(p[0], p[1], z1) for p in inn]] + ([[(p[0], p[1], z1) for p in hole]] if hole else []), (0, 0, 1), lvl=lvl)
    return inn


BIG = rpoly([(-0.854, ry_(1.694)), (0.854, ry_(1.694)), (0.848, ry_(0.517)), (-0.848, ry_(0.517))], 0.150, 5)
SMALL = rpoly([(0.024, ry_(1.592)), (0.692, ry_(1.592)), (0.684, ry_(0.575)), (0.335, ry_(0.575)), (0.024, ry_(0.893))], [0.090, 0.090, 0.095, 0.110, 0.110], 4)


def stop_lamp(g, x, y, cover=False):
    """Stop lambası: yuvarlak derin gövde, kalın çerçeve; yüzünde iki yarık ve kırmızı pencere (cover: kapaklı düz yuvarlak lamba)."""
    r = 0.080 if cover else 0.087
    with g.at(RP() @ Tr(-x, ry_(y), 0)):
        lathe_sec(g, (0, 0, 0), 'z', [(r + 0.008, 0.0), (r + 0.007, 0.005), (r + 0.001, 0.007), (r, 0.050), (r - 0.004, 0.055), (r - 0.017, 0.055), (r - 0.021, 0.046)], 24)
        if cover:
            lathe_sec(g, (0, 0, 0), 'z', [(r - 0.021, 0.046), (0.040, 0.046), (0.037, 0.050), (0.028, 0.050), (0.025, 0.046), (0.014, 0.047), (0.012, 0.050), (0.0, 0.050)], 20)
        else:
            lathe_sec(g, (0, 0, 0), 'z', [(r - 0.021, 0.046), (0.0, 0.046)], 20)
            with g.lvl(1):
                boxr(g, -0.028, 0.028, 0.027, 0.040, 0.0445, 0.0475, 0x121211, BLACK)
                boxr(g, -0.045, 0.045, -0.004, 0.011, 0.0445, 0.0475, 0x121211, BLACK)
                boxr(g, -0.041, 0.041, 0.0095, 0.0135, 0.0445, 0.0482, AMBER_C, GLASS, lvl=2)
                pr = [(-0.032, -0.018), (0.032, -0.018), (0.026, -0.029), (0.014, -0.036), (-0.014, -0.036), (-0.026, -0.029)]
                poly(g, [[(p[0], p[1], 0.0474) for p in pr]], (0, 0, 1), RED_C, GLASS)
        with g.lvl(2):
            for k in range(4):
                a = math.pi / 4 + k * math.pi / 2
                nt(g, ((r + 0.004) * math.cos(a), (r + 0.004) * math.sin(a), 0.0), (0, 0, 1), 0.013, 0.009)


def door_hinge(g, y):
    """Küçük kapının menteşesi: parlak dik mil, uca incelen kol."""
    with g.at(RP() @ Tr(0, ry_(y), 0)), g.lvl(1):
        cylp(g, (-0.0095, -0.060, ZB + 0.024), (-0.0095, 0.060, ZB + 0.024), 0.0235, WORN_C, STEEL, n=14)
        cylp(g, (-0.0095, 0.060, ZB + 0.024), (-0.0095, 0.068, ZB + 0.024), 0.0165, WORN_C, STEEL, n=8)
        boxr(Drop(g, ARKA_IN), -0.046, 0.004, -0.066, 0.052, ZB, ZB + 0.012, lvl=2)
        T.loft(g, [[(-0.004, -0.018, ZB + 0.018), (-0.004, 0.026, ZB + 0.018), (-0.004, 0.026, ZB + 0.046), (-0.004, -0.018, ZB + 0.046)],
                   [(0.040, -0.020, ZB + 0.024), (0.040, 0.014, ZB + 0.024), (0.040, 0.014, ZB + 0.052), (0.040, -0.020, ZB + 0.052)],
                   [(0.104, -0.022, ZS - 0.002), (0.104, -0.004, ZS - 0.002), (0.104, -0.004, ZS + 0.011), (0.104, -0.022, ZS + 0.011)]], WORN_C, STEEL)
        with g.lvl(2):
            nt(g, (0.078, -0.012, ZS + 0.014), (0, 0, 1), 0.016, 0.009)


def jack(g):
    """Şişe kriko: taban, koyu gövde, omuz ve parlak boyun, çember kelepçe, pompa kovanı ve kolu; gövdede silik etiket (boya)."""
    jx, y0 = 0.9955, 1.145
    z0 = rz(1.20) - 0.056
    boxr(g, 0.889, 1.053, y0 - 0.012, y0, rz(y0) - 0.114, rz(y0) + 0.004, bev=0.004)
    lathe_sec(g, (jx, 0, z0), 'y', [(0.048, y0), (0.048, y0 + 0.010), (0.043, y0 + 0.014), (0.043, y0 + 0.136), (0.040, y0 + 0.150), (0.030, y0 + 0.172), (0.022, y0 + 0.182),
                                    (0.0205, y0 + 0.186)], 18, 1, JACK_C, STEEL)
    lathe_sec(g, (jx, 0, z0), 'y', [(0.0205, y0 + 0.184), (0.0205, y0 + 0.200), (0.026, y0 + 0.203), (0.026, y0 + 0.217), (0.022, y0 + 0.220), (0.0, y0 + 0.220)], 14, 1, WORN_C, STEEL)
    with g.lvl(1):
        lathe_sec(g, (jx, 0, z0), 'y', [(0.0435, y0 + 0.100), (0.0470, y0 + 0.100), (0.0470, y0 + 0.132), (0.0435, y0 + 0.132)], 18)
        for s in (1, -1):                # kelepçe kulakları
            boxr(g, jx + s * 0.055 - 0.012, jx + s * 0.055 + 0.012, y0 + 0.101, y0 + 0.131, z0 - 0.006, z0 + 0.006)
            boxr(g, jx + s * 0.057 - 0.005, jx + s * 0.057 + 0.005, y0 + 0.104, y0 + 0.128, z0 + 0.006, rz(1.26) + 0.004)
        # pompa: dik silindir, eğik kol yuvası
        cylp(g, (0.917, y0, z0 - 0.012), (0.917, y0 + 0.058, z0 - 0.012), 0.0145, JACK_C, STEEL, n=10)
        cylp(g, (0.948, y0 + 0.052, z0 - 0.018), (0.886, y0 + 0.086, z0 - 0.018), 0.0175, JACK_C, STEEL, n=12)
        cylp(g, (0.8875, y0 + 0.0855, z0 - 0.018), (0.8850, y0 + 0.0868, z0 - 0.018), 0.0125, 0x0E0F10, BLACK, n=10)
        cylp(g, (0.958, y0 + 0.012, z0 - 0.014), (0.917, y0 + 0.012, z0 - 0.014), 0.013, JACK_C, STEEL, n=8)
        tube(g, bent([(0.962, y0 + 0.150, z0 - 0.012), (0.938, y0 + 0.160, z0 - 0.020), (0.920, y0 + 0.196, z0 - 0.020)], 0.02), 0.0055, WORN_C, STEEL, n=6)
        with g.lvl(2):
            wing_nut(g, (jx - 0.056, y0 + 0.116, z0 - 0.006), (0, 0, -1), 0.8)
            nt(g, (jx + 0.056, y0 + 0.116, z0 - 0.006), (0, 0, -1), 0.016, 0.009)


def poly_strap(g, pts, w, hw, t, col=None, cls=PAINT, lvl=None):
    """Yassı şerit: pts boyunca, w yönünde genişliği 2·hw, t kalınlığı (iki yüz ve iki kenar)."""
    w = Vector(w).normalized()
    P = [Vector(p) for p in pts]
    N = []
    for i in range(len(P)):
        d = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized()
        N.append(d.cross(w).normalized())
    f = lambda i, a, b: tuple(P[i] + w * (a * hw) + N[i] * (b * t / 2))
    R = range(len(P))
    seg = [((P[i] + P[i + 1]) / 2, (P[i + 1] - P[i]).cross(w).normalized()) for i in range(len(P) - 1)]
    for b in (1, -1):
        strip(g, [f(i, -1, b) for i in R], [f(i, 1, b) for i in R], lambda c, b=b: min(seg, key=lambda q: (q[0] - c).length)[1] * b, col, cls, lvl=lvl)
    for a in (1, -1):
        strip(g, [f(i, a, -1) for i in R], [f(i, a, 1) for i in R], w * a, col, cls, lvl=lvl)


def fender(g):
    """Sol arka çamurluk (sağ için aynala): gövdeye cıvatalı flanş, pencereli eğik sac, dudak, iç yan duvar, dışta dar dönüş."""
    zt = -1.402
    n = Vector((0, 0.7709, -0.6370))           # eğik yüzün dışı
    u = Vector((0, -0.6370, -0.7709))          # aşağı-arkaya
    x0, x1 = 0.910, 1.436
    top = Vector((0, 0.967, zt))
    L = 0.2985
    P = lambda x, s, o=0.0: tuple(Vector((x, 0, 0)) + top + u * s + n * o)
    sheet(g, [(-1.394, ry_(0.964)), (-0.906, ry_(0.964)), (-0.906, ry_(1.038)), (-1.394, ry_(1.038))], (), RP() @ Tr(0, 0, 0.009), 0.009, back=[[(-1.394, ry_(0.964)), (-0.906, ry_(0.964)), (-0.906, ry_(1.002)), (-1.394, ry_(1.002))]])
    rc = [(1.383, 0.108), (0.967, 0.108), (0.967, 0.219), (1.383, 0.219)]
    poly(g, [[P(x0, 0), P(x1, 0), P(x1, L), P(x0, L)], [P(x, s) for (x, s) in rc]], n)
    lp = rc + rc[:1]
    mid = Vector((1.175, 0, 0)) + top + u * 0.1635
    strip(g, [P(x, s) for (x, s) in lp], [P(x, s, -0.008) for (x, s) in lp], lambda c: mid - c, lvl=1)
    poly(g, [[P(x, s, -0.008) for (x, s) in rc]], n)
    poly(g, [[P(x0, 0, -0.012), P(x1, 0, -0.012), P(x1, L, -0.012), P(x0, L, -0.012)]], -n)
    strip(g, [P(x0, 0), P(x1, 0)], [P(x0, 0, -0.012), P(x1, 0, -0.012)], -u, lvl=1)
    # dudak
    a, b = [P(x0, L), P(x1, L)], [(x0, 0.713, -1.628), (x1, 0.713, -1.628)]
    strip(g, a, b, (0, 0.05, -1))
    ai, bi = [(p[0], p[1] - 0.004, p[2] + 0.009) for p in a], [(p[0], p[1], p[2] + 0.009) for p in b]
    strip(g, ai, bi, (0, 0, 1), lvl=1)
    strip(g, b, bi, (0, -1, 0), lvl=1)
    # iç yan duvar (gövde tarafı)
    w = [(-1.376, 0.966), (-1.402, 0.967), (-1.632, 0.777), (-1.628, 0.713), (-1.336, 0.706)]
    for xx, o in ((x0, -1), (x0 + 0.008, 1)):
        poly(g, [[(xx, p[1], p[0]) for p in w]], (o, 0, 0))
    strip(g, [(x0, w[3][1], w[3][0]), (x0, w[4][1], w[4][0])], [(x0 + 0.008, w[3][1], w[3][0]), (x0 + 0.008, w[4][1], w[4][0])], (0, -1, 0), lvl=1)
    # dışta dar dönüş (4 cm)
    v = [(-1.357, 0.966), (-1.402, 0.967), (-1.632, 0.777), (-1.628, 0.713), (-1.604, 0.716), (-1.498, 0.846), (-1.400, 0.931), (-1.352, 0.928)]
    poly(g, [[(x1, p[1], p[0]) for p in v]], (1, 0, 0))
    poly(g, [[(x1 - 0.008, p[1], p[0]) for p in v]], (-1, 0, 0), lvl=1)
    for (a, b, o) in ((v[0], v[1], (0, 1, 0)), (v[7], v[0], (0, 0, 1))):          # üst köşenin kalınlığı
        strip(g, [(x1, a[1], a[0]), (x1, b[1], b[0])], [(x1 - 0.008, a[1], a[0]), (x1 - 0.008, b[1], b[0])], o, lvl=1)
    q = [v[3], v[4], v[5], v[6], v[7]]
    strip(g, [(x1, p[1], p[0]) for p in q], [(x1 - 0.008, p[1], p[0]) for p in q], (0, -1, 0.6), lvl=1)
    with g.lvl(1):
        for x in (1.0935, 1.2605):              # kaburgalar
            T.loft(g, [[P(x - 0.0055, s, 0.0), P(x + 0.0055, s, 0.0), P(x + 0.0055, s, h), P(x - 0.0055, s, h)] for (s, h) in ((0.004, 0.004), (0.016, 0.013), (0.272, 0.013), (0.286, 0.003))])
            boxr(g, x - 0.0055, x + 0.0055, 0.968, 1.022, rz(1.0) - 0.022, rz(1.0) - 0.008)
        poly_strap(g, [P(1.045, 0.156, 0.002), P(1.050, 0.156, 0.018), P(1.064, 0.156, 0.021), P(1.276, 0.156, 0.021), P(1.290, 0.156, 0.018), P(1.295, 0.156, 0.002)], u, 0.0155, 0.0045)
    with g.lvl(2):
        for x in (1.0935, 1.2605):
            nt(g, P(x, 0.156, 0.0235), n, 0.014, 0.007)
        for x in (1.146, 1.359):
            nt(g, (x, 1.002, rz(1.002) - 0.009), (0, -0.153, -0.988), 0.026, 0.012)
        for (z, y) in ((-1.408, 0.934), (-1.592, 0.768)):
            cylp(g, (x1 - 0.002, y, z), (x1 + 0.020, y, z), 0.0085, STEEL_C, STEEL, n=8)
        for (z, y) in ((-1.420, 0.900), (-1.590, 0.745)):
            nt(g, (x0, y, z), (-1, 0, 0), 0.020, 0.012)


def rear(g):
    # büyük kapı ve içindeki küçük kapı
    with g.at(RP()):
        dish(g, BIG, 0.0, ZB, 0.055, hole=inset(SMALL, 0.004))
        dish(g, SMALL, ZB - 0.001, ZS, 0.055)
        with g.lvl(2):
            lp = inset(BIG, -0.002)
            weld(g, [(p[0], p[1], 0.0015) for p in lp + lp[:1]], 0.0035)
        # iç tutamak
        handle(g, (0.582, ry_(1.279), ZS), (0.582, ry_(1.422), ZS), (0, 0, 1), 0.040, 0.0085, WORN_C, STEEL, n=8, rho=0.012, lvl=1)
        with g.lvl(1):
            # uzun mandal kolu: dipte cıvatalı çatal, ucunda yassı çubuk
            o = [(0.695, ry_(1.158)), (0.749, ry_(1.158)), (0.749, ry_(1.086)), (0.742, ry_(1.072)), (0.728, ry_(1.064)), (0.714, ry_(1.066)), (0.702, ry_(1.076)), (0.695, ry_(1.090))]
            prism(Drop(g, ARKA_IN), o, ZB, ZB + 0.036, 'xy')
            boxr(g, 0.7095, 0.7355, ry_(1.140), ry_(1.398), ZB + 0.036, ZB + 0.048, WORN_C, STEEL, bev=0.003)
            boxr(g, 0.662, 0.700, ry_(1.108), ry_(1.150), ZS - 0.024, ZS + 0.006)
            boxr(g, 0.658, 0.670, ry_(1.104), ry_(1.190), ZS - 0.030, ZS + 0.002)
            with g.lvl(2):
                nt(g, (0.722, ry_(1.090), ZB + 0.036), (0, 0, 1), 0.030, 0.012, washer=True)
            # sol yarıdaki kilit levhası: alt ucu dışa kıvrık parlak sac, küçük kol
            sweep(g, [(-0.479, ry_(1.399), ZB + 0.005), (-0.479, ry_(1.200), ZB + 0.005), (-0.479, ry_(1.178), ZB + 0.009), (-0.479, ry_(1.164), ZB + 0.018)],
                  [(-0.037, -0.004), (0.037, -0.004), (0.037, 0.004), (-0.037, 0.004)], WORN_C, STEEL, up=(0, 0, 1))
            cylp(g, (-0.481, ry_(1.314), ZB + 0.008), (-0.481, ry_(1.314), ZB + 0.026), 0.0135, WORN_C, STEEL, n=12)
            T.loft(g, [[(-0.487, ry_(1.312), ZB + 0.018), (-0.475, ry_(1.312), ZB + 0.018), (-0.475, ry_(1.312), ZB + 0.026), (-0.487, ry_(1.312), ZB + 0.026)],
                       [(-0.4925, ry_(1.222), ZB + 0.024), (-0.4835, ry_(1.222), ZB + 0.024), (-0.4835, ry_(1.222), ZB + 0.031), (-0.4925, ry_(1.222), ZB + 0.031)],
                       [(-0.494, ry_(1.210), ZB + 0.024), (-0.4835, ry_(1.210), ZB + 0.024), (-0.4835, ry_(1.210), ZB + 0.033), (-0.494, ry_(1.210), ZB + 0.033)]], WORN_C, STEEL)
            with g.lvl(2):
                for (dx, y) in ((-0.024, 1.386), (0.024, 1.386), (-0.024, 1.212), (0.024, 1.212)):
                    rvt(g, (-0.479 + dx, ry_(y), ZB + 0.009), (0, 0, 1), 0.007)
    for y in (1.425, 0.966):
        door_hinge(g, y)
    # lambalar
    for x in (1.074, -1.074):
        stop_lamp(g, x, 1.563)
    stop_lamp(g, -1.257, 1.561, True)
    with g.at(RP()), g.lvl(1):
        # solda kaideli kutu lamba
        frust(g, rpoly([(-1.287, ry_(1.488)), (-1.184, ry_(1.488)), (-1.184, ry_(1.628)), (-1.287, ry_(1.628))], [0.006, 0.006, 0.024, 0.024], 2), 0.0, 0.007, 0.002)
        T.loft(g, [[(-1.282, ry_(1.484), 0.006), (-1.211, ry_(1.484), 0.006), (-1.211, ry_(1.605), 0.006), (-1.282, ry_(1.605), 0.006)],
                   [(-1.282, ry_(1.484), 0.050), (-1.211, ry_(1.484), 0.050), (-1.211, ry_(1.605), 0.058), (-1.282, ry_(1.605), 0.058)],
                   [(-1.277, ry_(1.490), 0.056), (-1.216, ry_(1.490), 0.056), (-1.216, ry_(1.599), 0.064), (-1.277, ry_(1.599), 0.064)]])
        boxr(g, -1.244, -1.222, ry_(1.474), ry_(1.485), 0.020, 0.046)
        with g.lvl(2):
            for (x, y) in ((-1.195, 1.612), (-1.195, 1.500)):
                rvt(g, (x, ry_(y), 0.007), (0, 0, 1), 0.008)
    jack(g)
    for M in (ID, SIDE):
        with g.at(M):
            fender(g)
    # alt menteşe kulakları ve iki basamak kancası
    with g.lvl(1):
        zb = rz(0.52)
        for x in (0.579, 0.0, -0.579):
            for s in (1, -1):
                prism(g, [(zb - 0.002, 0.548), (zb - 0.046, 0.540), (zb - 0.082, 0.500), (zb - 0.082, 0.452), (zb - 0.066, 0.436), (zb + 0.012, 0.436), (zb + 0.012, 0.490)],
                      x + s * 0.033 - 0.014, x + s * 0.033 + 0.014, 'zy')
            cylp(g, (x - 0.058, 0.470, zb - 0.052), (x + 0.058, 0.470, zb - 0.052), 0.0165, STEEL_C, STEEL, n=10)
            boxr(g, x - 0.019, x + 0.019, 0.446, 0.500, zb - 0.070, zb + 0.012)
        zc = rz(0.60)
        for x in (0.638, 0.281):
            boxr(g, x - 0.032, x + 0.032, 0.596, 0.604, zc - 0.148, zc)
            for s in (1, -1):
                prism(g, [(zc, 0.597), (zc - 0.148, 0.597), (zc - 0.148, 0.545), (zc - 0.130, 0.536), (zc, 0.545)], x + s * 0.0285 - 0.0035, x + s * 0.0285 + 0.0035, 'zy')


# ================================================================ 20 mm HALKASI (sabit etek)
def skirt_r(y):
    return 0.583 - (y - 1.730) * 0.337


def ring_base(g):
    lathe_sec(g, (0, 0, 0), 'y', [(0.622, 1.702), (0.622, 1.714), (0.618, 1.718), (0.588, 1.719), (0.583, 1.730), (0.4975, 1.980), (0.492, 1.984), (0.470, 1.984)], 64)
    lathe_sec(g, (0, 0, 0), 'y', [(0.470, 1.984), (0.545, 1.712), (0.500, 1.700), (0.500, 1.420), (0.0, 1.420)], 32, 1, INNER_C)
    with g.lvl(2):
        for k in range(21):
            a = 2 * math.pi * (k + 0.5) / 21
            nt(g, (0.603 * math.sin(a), 1.7185, 0.603 * math.cos(a)), (0, 1, 0), 0.025, 0.014, washer=True)
        weld(g, [(0.5855 * math.sin(2 * math.pi * k / 48), 1.7205, 0.5855 * math.cos(2 * math.pi * k / 48)) for k in range(49)], 0.0045)
    for az in (47, 135, -47, -135):
        a = math.radians(az)
        d = Vector((math.sin(a), 0, math.cos(a)))
        lo, hi = d * skirt_r(1.890) + Vector((0, 1.890, 0)), d * skirt_r(1.975) + Vector((0, 1.975, 0))
        handle(g, lo, hi, d + Vector((0, 0.30, 0)), 0.045, 0.0085, n=8, lvl=1)
    # kelebek somunlu iki kilit
    for s in (1, -1):
        a = math.radians(29 * s)
        d = Vector((math.sin(a), 0, math.cos(a)))
        tg = Vector((math.cos(a), 0, -math.sin(a))) * s         # dışa doğru teğet
        c = d * (skirt_r(1.934) + 0.022) + Vector((0, 1.934, 0))
        with g.at(basis(tuple(c), tuple(d), (0, 1, 0))), g.lvl(1):
            boxr(g, -0.028, 0.028, -0.034, 0.034, -0.030, 0.022, bev=0.005)
        cylp(g, c - tg * 0.036, c + tg * 0.080, 0.0085, STEEL_C, STEEL, n=8, lvl=1)
        with g.lvl(1):
            cylp(g, c + tg * 0.030, c + tg * 0.060, 0.015, None, PAINT, n=10)
        wing_nut2(g, c + tg * 0.062, tg)
    # önde yarıklı kulaklar
    with g.lvl(1):
        for az in (-9, 9):
            a = math.radians(az)
            d = Vector((math.sin(a), 0, math.cos(a)))
            c = d * (skirt_r(1.940) + 0.010) + Vector((0, 1.940, 0))
            with g.at(basis(tuple(c), tuple(d), (0, 1, 0))):
                boxr(g, -0.010, 0.010, -0.026, 0.020, -0.020, 0.030)
        rod(g, (-0.10, 1.942, 0.525), (0.10, 1.942, 0.525), 0.0065)


def wing_nut2(g, c, n):
    """Eteğin büyük kelebek somunları (parlak)."""
    M = Tr(*c) @ frame(tuple(n))
    with g.at(M), g.lvl(1):
        cyl(g, (0, 0, 0.012), 0.016, 0.024, 'z', BRIGHT_C, BRIGHT, n=10, r2=0.010)
        for s in (1, -1):
            o = [(s * 0.008, 0.004), (s * 0.026, 0.012), (s * 0.044, 0.036), (s * 0.040, 0.050), (s * 0.028, 0.050), (s * 0.014, 0.026), (s * 0.006, 0.020)]
            pts = [(p[0], p[1]) for p in o]
            bm_plate(g, pts, 0.003, BRIGHT_C, BRIGHT)


def bm_plate(g, pts, t, col, cls):
    """Yerel (x, z) düzleminde ince levha (kalınlık y'de)."""
    prism(g, pts, -t, t, 'xz', col, cls)


# ================================================================ DÖNEN KISIM
HOLE = [(-0.320, 0.114), (0.320, 0.114), (0.320, -0.114), (0.262, -0.188), (0.140, -0.290), (-0.140, -0.290), (-0.262, -0.188), (-0.320, -0.114)]
DECK = 2.102


def deck_outline():
    R, cz = 0.492, 0.0
    a0 = math.asin(0.41 / R)
    zr = -0.454
    pts = []
    n = 40
    ar = math.atan2(0.41, -(zr))      # arka kirişin yarı açısı (−z'den)
    for k in range(n + 1):
        a = -math.pi + ar + (2 * math.pi - 2 * ar) * k / n
        pts.append((0.50 * math.sin(a), 0.50 * math.cos(a)))
    pts[0] = (-0.41, zr)
    pts[-1] = (0.41, zr)
    return pts


def ring_yaw(g):
    """Dönen bilezik: altı görüş bloğu, kaburgalar, güverte, kapak ağzı ve arkaya açık kapak."""
    lathe_sec(g, (0, 0, 0), 'y', [(0.480, 1.988), (0.487, 1.990), (0.487, DECK - 0.0125)], 48)
    lathe_sec(g, (0, 0, 0), 'y', [(0.487, DECK - 0.0125), (0.468, DECK - 0.0125), (0.468, 1.988), (0.480, 1.988)], 32, 1, INNER_C, lvl=1)
    pts = deck_outline()
    sheet(g, rp(pts)[::-1], [rp(HOLE)], RM(DECK), 0.012)
    # güvertenin altı (delikten ve dışarıdan görünen kenar)
    poly(g, [[(p[0], DECK - 0.012, p[1]) for p in pts], [(p[0], DECK - 0.012, p[1]) for p in HOLE]], (0, -1, 0), INNER_C, lvl=1)
    for az, w in ((0, 0.108), (71, 0.112), (114, 0.118), (180, 0.108), (-71, 0.112), (-114, 0.118)):
        a = math.radians(az)
        d = Vector((math.sin(a), 0, math.cos(a)))
        with g.at(basis(tuple(d * 0.478 + Vector((0, 2.041, 0))), tuple(d), (0, 1, 0))):
            frust(g, rrect(-w, -0.050, w, 0.047, 0.013, 2), 0.0, 0.024, 0.004, lvl=1)
            poly(g, [[(p[0], p[1], 0.0252) for p in rrect(-w + 0.016, -0.033, w - 0.016, 0.031, 0.007, 1)]], (0, 0, 1), PGLASS_C, GLASS, lvl=1)
            with g.lvl(2):
                frame2(g, rrect(-w + 0.004, -0.046, w - 0.004, 0.043, 0.011, 2), rrect(-w + 0.017, -0.034, w - 0.017, 0.032, 0.007, 2), 0.007, 0.0045, M=Tr(0, 0, 0.024), back=False)
    with g.lvl(1):
        for az in (-134, -161, -90, -50, -29, -18.5, 18.5, 29, 50, 90, 134, 161):
            a = math.radians(az)
            d = Vector((math.sin(a), 0, math.cos(a)))
            with g.at(basis(tuple(d * 0.487 + Vector((0, 2.038, 0))), tuple(d), (0, 1, 0))):
                boxr(Drop(g, tuple(-d)), -0.005, 0.005, -0.046, 0.050, 0.0, 0.016)
    # kapak ağzı: alçak bilezik ve kuyu duvarı
    o, i = inset(HOLE, -0.016), HOLE
    sheet(g, rp(o)[::-1], [rp(i)], RM(DECK + 0.014), 0.014)
    lp = HOLE + HOLE[:1]
    strip(g, [(p[0], DECK + 0.014, p[1]) for p in lp], [(p[0], DECK - 0.075, p[1]) for p in lp], lambda c: Vector((-c.x, 0, -0.05 - c.z)), INNER_C, lvl=1)
    # açık kapak: menteşe arkada, üst kenarı arkaya yatık; iç yüzü açık renk
    y0, z0 = 2.150, -0.318
    u = Vector((0, 0.622, -0.783))
    n = Vector((0, 0.783, 0.622))                  # iç yüz (öne-yukarı bakar)
    M = frame_of(Vector((1, 0, 0)), u, Vector((1, 0, 0)).cross(u), (0, y0, z0))
    out = [(-0.150, 0.0), (0.150, 0.0), (0.285, 0.110), (0.336, 0.185), (0.336, 0.464), (-0.336, 0.464), (-0.336, 0.185), (-0.285, 0.110)]
    sg = 1 if (M.to_3x3() @ Vector((0, 0, 1))).dot(n) > 0 else -1
    with g.at(M):
        flip = Matrix.Diagonal((1, 1, sg, 1))
        with g.at(flip):
            sheet(g, out, (), Tr(0, 0, 0.0), 0.022, back=[out])
            with g.lvl(1):
                frust(g, inset(out, 0.030), 0.0, 0.007, 0.006, CREAM_C)
                frame2(g, inset(out, 0.004), inset(out, 0.026), 0.008, 0.005, 0x26261F, RUBBER, M=Tr(0, 0, 0.0005), back=False)
                # iç yüzde tutamak ve mandal; dış yüzde tutamak
                handle(g, (-0.050, 0.385, 0.007), (0.050, 0.385, 0.007), (0, 0, 1), 0.030, 0.006)
                handle(g, (-0.058, 0.430, -0.022), (0.058, 0.430, -0.022), (0, 0.5, -1), 0.045, 0.0075)
            for x in (-0.085, 0.085):
                with g.lvl(1):
                    boxr(g, x - 0.024, x + 0.024, -0.030, 0.110, -0.036, -0.020)
    with g.lvl(1):
        for x in (-0.085, 0.085):
            prism(g, [(-0.300, DECK - 0.002), (-0.380, DECK - 0.002), (-0.352, 2.145), (-0.335, 2.158), (-0.316, 2.150)], x - 0.040, x - 0.026, 'zy')
            prism(g, [(-0.300, DECK - 0.002), (-0.380, DECK - 0.002), (-0.352, 2.145), (-0.335, 2.158), (-0.316, 2.150)], x + 0.026, x + 0.040, 'zy')
            cylp(g, (x - 0.050, 2.140, -0.336), (x + 0.050, 2.140, -0.336), 0.011, STEEL_C, STEEL, n=8)
    # içeride görünen donanım: pano, telsiz, dürbün yuvası
    with g.lvl(2):
        boxr(g, 0.110, 0.300, 1.880, 1.985, 0.155, 0.215, 0x3E4038)
        for k, x in enumerate((0.140, 0.172, 0.204)):
            cylp(g, (x, 1.930, 0.157), (x, 1.930, 0.146), 0.011, 0x8A8E88, BRIGHT, n=8)
        cylp(g, (0.262, 1.935, 0.157), (0.262, 1.935, 0.138), 0.030, 0x1E1F1C, BLACK, n=12)
        boxr(g, -0.290, -0.120, 1.870, 1.990, 0.120, 0.230, 0x3E4038)
        cylp(g, (-0.215, 1.930, 0.120), (-0.215, 1.930, 0.085), 0.034, 0x26272A, BLACK, n=12)
        boxr(g, -0.060, 0.070, 2.000, 2.050, 0.125, 0.185, 0x2F312C)


def cheeks(g):
    """Yanaklar: iki boyuna levha, dışta köşe takviyeleri, muylu tamburları, taban kaynakları."""
    o = [(0.410, DECK), (0.410, 2.395), (0.378, 2.450), (0.330, 2.468), (0.280, 2.458), (0.236, 2.415), (0.222, 2.367), (0.213, 2.298), (0.150, DECK)]
    for s in (1, -1):
        x0, x1 = s * 0.126, s * 0.138
        plate(Drop(g, (0, -1, 0)), o, [], min(x0, x1), max(x0, x1), 'zy')
        for z in (0.398, 0.262):
            gp = [(s * 0.138, 2.345), (s * 0.207, 2.215), (s * 0.207, DECK), (s * 0.138, DECK)]
            prism(Drop(g, (0, -1, 0), (-s, 0, 0)), gp, z - 0.006, z + 0.006, 'xy', lvl=0 if z > 0.3 else 1)
        with g.lvl(2):
            weld(g, [(s * 0.140, DECK + 0.002, 0.405), (s * 0.140, DECK + 0.002, 0.155)], 0.0045)
            weld(g, [(s * 0.140, DECK + 0.002, 0.406), (s * 0.206, DECK + 0.002, 0.406)], 0.0045)
        # muylu yatağı ve tambur
        lathe_sec(g, (0, 2.400, 0.315), 'x', [(0.046, 0.138), (0.046, 0.160)] if s > 0 else [(0.046, -0.160), (0.046, -0.138)], 16, lvl=1)
        a, b = (0.158, 0.235) if s > 0 else (-0.290, -0.149)
        lathe_sec(g, (0, 2.406, 0.312), 'x', [(0.0, a), (0.098, a), (0.105, a + 0.007), (0.105, b - 0.007), (0.098, b), (0.0, b)], 30)
        with g.lvl(2):
            for k in range(6):
                an = 2 * math.pi * (k + 0.5) / 6
                xx = b if s > 0 else a
                nt(g, (xx, 2.406 + 0.078 * math.sin(an), 0.312 + 0.078 * math.cos(an)), (s, 0, 0), 0.016, 0.009)
    with g.lvl(1):
        cylp(g, (0.197, 2.470, 0.395), (0.197, 2.500, 0.450), 0.017, n=10)
        boxr(g, 0.176, 0.216, 2.440, 2.486, 0.375, 0.412)
        # ön bağ levhası (yanakların arasında, güvertenin ön ucunda)
        boxr(Drop(g, (0, -1, 0)), -0.126, 0.126, DECK, 2.165, 0.392, 0.404)
    # yön kilidi: iki yanda yarıklı kol ve topuz
    for s in (1, -1):
        with g.lvl(1):
            boxr(Drop(g, (0, -1, 0)), s * 0.395, s * 0.445, DECK, DECK + 0.055, 0.050, 0.140, bev=0.005)
            prism(g, [(0.070, 2.150), (0.128, 2.150), (0.124, 2.258), (0.106, 2.282), (0.088, 2.280), (0.074, 2.256)], s * 0.424, s * 0.434, 'zy')
            cylp(g, (s * 0.418, 2.200, 0.100), (s * 0.460, 2.200, 0.100), 0.010, STEEL_C, STEEL, n=8)
            sphere(g, (s * 0.438, 2.148, 0.176), 0.017, BLACK_C, BLACK, n=10, m=6)
            cylp(g, (s * 0.429, 2.196, 0.106), (s * 0.438, 2.150, 0.172), 0.006, STEEL_C, STEEL, n=6)
    with g.lvl(1):      # güvertedeki kablo
        tube(g, bent([(0.075, 2.180, 0.250), (0.045, 2.128, 0.190), (-0.120, 2.118, 0.160), (-0.250, 2.118, 0.140), (-0.262, 2.118, 0.092), (-0.225, 2.118, 0.080)], 0.05), 0.0095, BLACK_C, RUBBER, n=8, caps=False)
        cylp(g, (-0.232, 2.118, 0.081), (-0.180, 2.118, 0.079), 0.013, n=8)
        boxr(Drop(g, (0, -1, 0)), -0.210, -0.180, DECK, 2.120, 0.066, 0.094)


def ammo_box(g):
    """Sol mühimmat kutusu (sağ için aynala): ağzı öne bakan dar uzun kutu, taşan menteşeli kapak, besleme dudağı, makara ve
    kolu, dış yüzde iki bükük bağ, güverteye üçgen kanatlar."""
    xi, xo = 0.424, 0.662
    # gövde: yan görünüşü önde dudağa uzanır
    side = [(-0.498, 2.156), (0.022, 2.131), (0.022, 2.296), (0.050, 2.330), (0.066, 2.372), (-0.064, 2.372), (-0.064, 2.398), (-0.512, 2.398)]
    prism(g, side, xi, xo, 'zy')
    # kapak: kenarı taşan ince sac, önde eğik dudak, arkada iki menteşe
    prism(g, [(-0.524, 2.384), (-0.524, 2.404), (-0.058, 2.411), (-0.050, 2.400), (-0.050, 2.392), (-0.500, 2.386)], xi - 0.010, xo + 0.010, 'zy')
    with g.lvl(1):
        for x in (xi + 0.045, xo - 0.045):
            cylp(g, (x - 0.026, 2.398, -0.527), (x + 0.026, 2.398, -0.527), 0.009, n=8)
            boxr(g, x - 0.026, x + 0.026, 2.340, 2.394, -0.520, -0.509)
            prism(g, [(-0.120, 2.410), (-0.036, 2.411), (-0.026, 2.402), (-0.026, 2.398), (-0.040, 2.4045), (-0.120, 2.404)], x - 0.013, x + 0.013, 'zy', BRIGHT_C, BRIGHT)
        # besleme dudağı: iki yan yanak ve makara
        for x in (xi + 0.004, xo - 0.004):
            prism(g, [(-0.062, 2.330), (0.070, 2.336), (0.070, 2.374), (0.044, 2.376), (0.041, 2.420), (0.028, 2.440), (0.009, 2.447), (-0.010, 2.440), (-0.023, 2.420), (-0.026, 2.376), (-0.062, 2.374)],
                  x - 0.006, x + 0.006, 'zy')
            with g.lvl(2):
                for (z, y) in ((-0.040, 2.352), (0.002, 2.352)):
                    nt(g, (x + (0.006 if x > 0.5 else -0.006), y, z), (1 if x > 0.5 else -1, 0, 0), 0.015, 0.009)
        cylp(g, (xi - 0.004, 2.416, 0.009), (xo + 0.004, 2.416, 0.009), 0.0075, STEEL_C, STEEL, n=8)
        for x in (xi + 0.042, xo - 0.042):
            cylp(g, (x - 0.003, 2.416, 0.009), (x + 0.003, 2.416, 0.009), 0.026, STEEL_C, STEEL, n=14)
        for (z0, z1) in ((-0.062, -0.026), (0.046, 0.070)):
            boxr(g, xi + 0.004, xo - 0.004, 2.366, 2.376, z0, z1)
        # dudağın altındaki kıvrık kılavuzlar
        for x in (xi + 0.030, xo - 0.030):
            tube(g, bent([(x, 2.300, 0.018), (x, 2.312, 0.060), (x, 2.345, 0.110), (x, 2.330, 0.150), (x, 2.300, 0.146)], 0.04), 0.0065, None, PAINT, n=6)
        # el kolu (iç yanda)
        tube(g, bent([(xi, 2.416, 0.009), (0.392, 2.418, 0.006), (0.392, 2.352, -0.040), (0.372, 2.350, -0.042)], 0.012), 0.0065, STEEL_C, STEEL, n=6)
        cylp(g, (0.380, 2.350, -0.042), (0.325, 2.348, -0.044), 0.0115, BLACK_C, BLACK, n=8)
        # dış yüzde iki bükük bağ: kutunun altından güverteye
        for (za, zb) in ((-0.047, -0.004), (-0.461, -0.385)):
            sweep(g, bent([(xo + 0.004, 2.176, za), (xo + 0.004, 2.142, za), (0.560, 2.090, zb), (0.470, 2.084, zb)], 0.03), [(-0.0035, -0.020), (0.0035, -0.020), (0.0035, 0.020), (-0.0035, 0.020)],
                  None, PAINT, up=(0, 0, 1))
        # güverteye üçgen kanatlar: yatay sac ve altındaki dikme
        prism(g, [(0.450, 0.060), (0.450, -0.400), (0.520, -0.440), (0.600, -0.430), (0.600, 0.010)], 2.118, 2.127, 'xz')
        for z in (-0.050, -0.330):
            prism(g, [(0.470, 2.020), (0.480, 2.120), (0.600, 2.120)], z - 0.005, z + 0.005, 'xy')
        # iç yanda köşebentler
        for z in (-0.130, -0.440):
            prism(g, [(xi, DECK), (xi, 2.200), (0.345, DECK)], z - 0.005, z + 0.005, 'xy')
            boxr(Drop(g, (0, -1, 0)), 0.345, xi, DECK, DECK + 0.007, z - 0.020, z + 0.020)
    with g.lvl(2):
        for z in (-0.047, -0.461):
            nt(g, (xo + 0.0085, 2.162, z), (1, 0, 0), 0.018, 0.010)


# ---------------------------------------------------------------- şerit
# k. merminin dip ve sivri uç yeri (sol yan; üst ve yan resimden uç uca üçgenlendi, bkz. _arac/q12.py, q13.py)
BELT = [(.655, 2.392, .045, .431, 2.396, .045), (.656, 2.390, .075, .431, 2.394, .075), (.656, 2.387, .107, .432, 2.391, .109), (.657, 2.381, .139, .432, 2.385, .145),
        (.658, 2.372, .169, .432, 2.375, .178), (.661, 2.361, .199, .434, 2.360, .212), (.664, 2.352, .227, .439, 2.341, .249), (.668, 2.348, .255, .446, 2.322, .288),
        (.672, 2.349, .283, .455, 2.306, .330), (.676, 2.354, .311, .466, 2.294, .374), (.681, 2.363, .337, .480, 2.288, .419), (.688, 2.376, .362, .496, 2.286, .461),
        (.693, 2.391, .385, .512, 2.291, .498), (.696, 2.409, .406, .524, 2.303, .530), (.695, 2.429, .424, .537, 2.318, .561), (.691, 2.451, .440, .553, 2.336, .591),
        (.683, 2.476, .453, .570, 2.357, .619), (.672, 2.502, .463, .584, 2.383, .646), (.661, 2.529, .471, .594, 2.414, .667), (.646, 2.557, .477, .601, 2.449, .684),
        (.628, 2.586, .481, .605, 2.487, .698), (.609, 2.613, .481, .604, 2.526, .708), (.588, 2.637, .479, .597, 2.563, .714), (.565, 2.656, .475, .584, 2.598, .717),
        (.540, 2.670, .471, .565, 2.629, .719), (.511, 2.679, .467, .538, 2.654, .719), (.480, 2.683, .464, .506, 2.671, .719), (.448, 2.683, .463, .472, 2.678, .719),
        (.415, 2.677, .463, .437, 2.674, .719), (.382, 2.666, .464, .403, 2.664, .718), (.350, 2.652, .465, .370, 2.651, .717), (.319, 2.637, .465, .338, 2.636, .716),
        (.289, 2.621, .465, .307, 2.620, .715), (.259, 2.605, .465, .276, 2.604, .715), (.229, 2.589, .465, .245, 2.588, .715), (.199, 2.573, .465, .214, 2.572, .715),
        (.169, 2.559, .465, .183, 2.558, .715), (.139, 2.549, .465, .151, 2.548, .715), (.109, 2.543, .465, .119, 2.542, .715)]
HINGE_K = 9.0            # şeridin mafsalı: muylu ekseninin hizası (alt yarısı kutuyla döner, üst yarısı beşikle yükselir)
_belt = None


def belt_rows():
    """Eşit adımlı mermi dizisi: (dip, sivri uç, ilerleme yönü, yüz normali, sıra)."""
    global _belt
    if _belt is None:
        import numpy as np
        P = np.array(BELT)
        # hafif yumuşatma (uçlar sabit)
        for _ in range(3):
            Q = P.copy()
            Q[1:-1] = 0.25 * P[:-2] + 0.5 * P[1:-1] + 0.25 * P[2:]
            P = Q
        C = (P[:, :3] + P[:, 3:]) / 2
        s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))])
        N = int(round(s[-1] / 0.0328))
        out = []
        for i in range(N + 1):
            q = s[-1] * i / N
            f = lambda t: np.array([np.interp(t, s, P[:, j]) for j in range(6)])
            v, a, b = f(q), f(max(0, q - 0.012)), f(min(s[-1], q + 0.012))
            B, T_ = Vector(v[:3]), Vector(v[3:])
            t = Vector((b[:3] + b[3:] - a[:3] - a[3:]) / 2)
            ax = (T_ - B).normalized()
            t = (t - ax * t.dot(ax)).normalized()
            k = float(np.interp(q, s, np.arange(len(P))))
            out.append((B, T_, ax, t, ax.cross(t), k))
        _belt = out
    return _belt


def belt(g, lo, hi):
    """Sol şeridin lo ≤ k < hi arasındaki mermileri ve baklaları (sağ için aynala). Mermi 20 × 139: kovan, boyun, mermi; baklalar:
    dipte kalın kıskaç, ince çubuk, ortada klips, uçta küçük kıskaç; iki kenarda sac bant. Düzey 0'da ince çekirdek şerit."""
    R = belt_rows()
    idx = [i for i, r in enumerate(R) if lo <= r[5] < hi]
    # çekirdek (uzak görünüş ve boşlukların koyusu)
    rows = []
    n00 = len(g.F)
    ext = idx + ([idx[-1] + 1] if idx[-1] + 1 < len(R) else [])
    for i in ext:
        B, T_, ax, t, n, k = R[i]
        rows.append([B + ax * 0.018 + n * 0.0050, T_ - ax * 0.045 + n * 0.0040, T_ - ax * 0.045 - n * 0.0040, B + ax * 0.018 - n * 0.0050])
    for a, b, s in ((0, 1, 1), (2, 3, -1)):
        nn = [R[i][4] for i in ext]
        bm = bmesh.new()
        va = [bm.verts.new(r[a]) for r in rows]
        vb = [bm.verts.new(r[b]) for r in rows]
        for i in range(len(rows) - 1):
            f = bm.faces.new((va[i], va[i + 1], vb[i + 1], vb[i]))
            f.normal_update()
            if f.normal.dot(nn[i] * s) < 0:
                f.normal_flip()
        g.put(bm, 0x7A5C28, BRASS)
    for a, b, s in ((1, 2, 1), (3, 0, -1)):              # çekirdeğin iki kenarı
        bm = bmesh.new()
        va = [bm.verts.new(r[a]) for r in rows]
        vb = [bm.verts.new(r[b]) for r in rows]
        for i in range(len(rows) - 1):
            f = bm.faces.new((va[i], va[i + 1], vb[i + 1], vb[i]))
            f.normal_update()
            if f.normal.dot(R[ext[i]][2] * s) < 0:
                f.normal_flip()
        g.put(bm, 0x3A3020, STEEL, lvl=1)
    for r, i, s in ((rows[0], ext[0], -1), (rows[-1], ext[-1], 1)):       # kesik uçları (yükselince görünür)
        T.quad(g, [tuple(p) for p in r], R[i][3] * s, 0x3A3020, STEEL)
    g.koru = getattr(g, 'koru', set()) | {tuple(f) for f in g.F[n00:]}
    for i in idx:
        B, T_, ax, t, n, k = R[i]
        M = frame_of(t, n * -1 if t.cross(n * -1).dot(ax) > 0 else n, ax, tuple(B))
        with g.at(M), g.lvl(1):
            # kovan ve mermi tek gövde (az UV adası); boynun önündeki yüzler mermi renginde
            n0 = len(g.F)
            lathe_sec(g, (0, 0, 0.012), 'z', [(0.0, 0.0), (0.0140, 0.0), (0.0133, 0.094), (0.0106, 0.108), (0.0104, 0.139), (0.0098, 0.172), (0.0078, 0.193), (0.0044, 0.209), (0.0, 0.212)], 7, 1, CASE_C, BRASS)
            Mi = g.Ms[-1].inverted()
            for q in range(n0, len(g.F)):
                c = Mi @ (sum((Vector(g.V[v]) for v in g.F[q]), Vector((0, 0, 0))) / len(g.F[q]))
                if c.z > 0.152:
                    g.fcol[q] = PROJ_C
    FP = frame_of(Vector((1, 0, 0)), Vector((0, 0, -1)), Vector((0, 1, 0)), (0, 0, 0))       # yerel (t, −boy, +yüz)
    FN = frame_of(Vector((1, 0, 0)), Vector((0, 0, 1)), Vector((0, -1, 0)), (0, 0, 0))       # yerel (t, +boy, −yüz)
    for i in idx:
        if i + 1 >= len(R):
            continue
        a, b = R[i], R[i + 1]
        B, T_ = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        ax = (T_ - B).normalized()
        t = (a[3] + b[3]).normalized()
        t = (t - ax * t.dot(ax)).normalized()
        L = (T_ - B).length
        n = ax.cross(t)
        yy = n if t.cross(n).dot(ax) > 0 else -n
        with g.at(frame_of(t, yy, ax, tuple(B))), g.lvl(1):
            # baklalar: iki yüzde, kovanların arasındaki oluğa oturan sırtlar (dipte tabanı aşan kıskaç, uçta küçüğü; ortada klips, arada tel)
            for F, sg in ((FP, -1), (FN, 1)):
                def sirt(z0, z1, hw, h0, h1, d, lv=None):
                    q0, q1 = sorted((sg * z0, sg * z1))
                    frust(g, [(-hw, q0), (hw, q0), (hw, q1), (-hw, q1)], h0, h1, d, LINK_C, STEEL, M=F, lvl=lv)
                    if lv is None:
                        T.quad(g, [tuple(F @ Vector(p)) for p in ((-hw, q0, h0), (hw, q0, h0), (hw, q1, h0), (-hw, q1, h0))], F.to_3x3() @ Vector((0, 0, -1)), LINK_C, STEEL)
                sirt(-0.0095, 0.061, 0.0080, 0.0132, 0.0194, 0.0073)
                sirt(L - 0.054, L + 0.0045, 0.0062, 0.0060, 0.0108, 0.0056)
                sirt(0.105, 0.122, 0.0078, 0.0112, 0.0160, 0.0057, 2)
                y0, y1 = -sg * 0.0142, -sg * 0.0096
                T.quad(g, [(-0.0022, y0, 0.058), (0.0022, y0, 0.058), (0.0022, y1, L - 0.050), (-0.0022, y1, L - 0.050)], (0, -sg, 0), STEEL_C, STEEL, lvl=2)
    # kenar bantları
    for e in (0, 1):
        pts = []
        for i in ext:
            B, T_, ax, t, n, k = R[i]
            p = (B - ax * 0.005) if e == 0 else (T_ + ax * 0.004)
            pts.append((p, n))
        w = 0.0125 if e == 0 else 0.0075
        for sg in (1, -1):
            A = [p + (R[i][2] * (-0.0002 if e == 0 else 0.0002)) * sg + n * w for (p, n), i in zip(pts, ext)]
            C = [p + (R[i][2] * (-0.0002 if e == 0 else 0.0002)) * sg - n * w for (p, n), i in zip(pts, ext)]
            axs = {j: R[i][2] for j, i in enumerate(ext)}
            bm = bmesh.new()
            va = [bm.verts.new(p) for p in A]
            vb = [bm.verts.new(p) for p in C]
            for j in range(len(A) - 1):
                f = bm.faces.new((va[j], va[j + 1], vb[j + 1], vb[j]))
                f.normal_update()
                if f.normal.dot(axs[j] * (-1 if e == 0 else 1) * sg) < 0:
                    f.normal_flip()
            g.put(bm, STRIP_C, STEEL, lvl=1)


# ================================================================ BEŞİK VE TOP
def cradle(g):
    """Beşik: iki yan levha ve basamaklı dudaklar, alt levha, ön çerçeve, üstte besleyici tablası, altta boş kovan kutusu, arkada iki
    kol ve cıvatalı bloklar, muylu mili ve denge kolları."""
    z0, z1 = 0.409, 0.960
    for s in (1, -1):
        a, b = (0.112, 0.124) if s > 0 else (-0.124, -0.112)
        prism(g, [(z0, 2.268), (0.487, 2.268), (0.487, 2.219), (z1 - 0.014, 2.219), (z1 - 0.014, 2.505), (0.747, 2.505), (0.747, 2.462), (z0, 2.462)], a, b, 'zy')
        xo = s * 0.124
        for (ya, yb, za, zb) in ((2.424, 2.438, z0, z1), (2.268, 2.282, 0.487, z1)):
            boxr(Drop(g, (-s, 0, 0)), min(xo, xo + s * 0.013), max(xo, xo + s * 0.013), ya, yb, za, zb, lvl=1)
    boxr(g, -0.112, 0.112, 2.219, 2.229, 0.487, z1 - 0.004)          # alt levha
    boxr(g, -0.112, 0.112, 2.262, 2.272, z0, 0.487, lvl=1)
    # ön çerçeve: namlu deliği, iki koyu pencere
    fr = [(-0.124, 2.219), (0.124, 2.219), (0.124, 2.505), (-0.124, 2.505)]
    holes = [circle(0, 2.400, 0.0585, 20), [(-0.098, 2.330), (-0.060, 2.330), (-0.060, 2.462), (-0.098, 2.462)], [(0.060, 2.330), (0.098, 2.330), (0.098, 2.462), (0.060, 2.462)],
             [(-0.095, 2.238), (0.095, 2.238), (0.095, 2.292), (-0.095, 2.292)]]
    sheet(g, fr, holes, Tr(0, 0, z1), 0.014, col=None)
    for h in holes:
        hc = Vector((sum(p[0] for p in h) / len(h), sum(p[1] for p in h) / len(h), 0))
        strip(g, [(p[0], p[1], z1 - 0.014) for p in h + h[:1]], [(p[0], p[1], z1 - 0.050) for p in h + h[:1]], lambda c, hc=hc: Vector((hc.x - c.x, hc.y - c.y, 0)), DARK_C, BLACK, lvl=1)
    for zq, nq in ((z1 - 0.050, 1), (z1 - 0.052, -1)):
        poly(g, [[(-0.112, 2.229, zq), (0.112, 2.229, zq), (0.112, 2.500, zq), (-0.112, 2.500, zq)]], (0, 0, nq), DARK_C, BLACK)
    # tetik/emniyet kolu (önde sarkan)
    with g.lvl(1):
        prism(g, [(-0.062, 2.290), (-0.050, 2.290), (-0.050, 2.166), (-0.062, 2.160)], z1 + 0.002, z1 + 0.010, 'xy', STEEL_C, STEEL)
        boxr(g, -0.110, 0.110, 2.288, 2.300, z1, z1 + 0.016)
    # üst tabla ve kambur: enine kalın çubuk
    prism(g, [(0.962, 2.505), (0.874, 2.560), (0.835, 2.560), (0.760, 2.510), (0.760, 2.490), (0.962, 2.490)], -0.110, 0.110, 'zy')
    boxr(g, -0.146, 0.146, 2.530, 2.566, 0.800, 0.872, bev=0.006)
    boxr(g, -0.112, 0.112, 2.462, 2.500, z0, 0.760, lvl=1)
    # boş kovan kutusu ve kısa kovan dizisi
    boxr(g, -0.110, 0.110, 2.101, 2.222, 0.549, 0.826, bev=0.006)
    with g.lvl(1):
        boxr(g, -0.120, 0.120, 2.212, 2.224, 0.505, 0.845)
        for s in (1, -1):
            boxr(g, s * 0.110, s * 0.122, 2.228, 2.250, 0.52, 0.82)
        for k in range(5):
            z = 0.532 - k * 0.029
            y = 2.170 + 0.006 * k
            cylp(g, (-0.085, y, z), (0.085, y + 0.004, z), 0.0135, LINK_C, STEEL, n=6)
            boxr(g, -0.060, -0.035, y - 0.018, y + 0.018, z - 0.018, z + 0.010, LINK_C, STEEL, lvl=2)
            boxr(g, 0.035, 0.060, y - 0.018, y + 0.018, z - 0.018, z + 0.010, LINK_C, STEEL, lvl=2)
    # arka kollar: muyluya giden iki kalın ray, üstte cıvatalı bloklar, alt bağ levhası
    for s in (1, -1):
        a, b = (0.050, 0.108) if s > 0 else (-0.108, -0.050)
        prism(g, [(z0 + 0.02, 2.300), (z0 + 0.02, 2.470), (0.300, 2.470), (0.262, 2.452), (0.250, 2.420), (0.250, 2.330), (0.290, 2.300)], a, b, 'zy')
        with g.lvl(1):
            boxr(g, a + 0.004, b - 0.004, 2.440, 2.486, 0.268, 0.330, bev=0.005)
        with g.lvl(2):
            nt(g, ((a + b) / 2, 2.486, 0.300), (0, 1, 0), 0.020, 0.012)
            for y in (2.415, 2.375):
                nt(g, ((a + b) / 2, y, 0.250), (0, 0, -1), 0.018, 0.011)
    boxr(g, -0.108, 0.108, 2.284, 2.296, 0.180, 0.430)
    boxr(g, -0.050, 0.050, 2.296, 2.330, 0.300, 0.420, lvl=1)
    # muylu mili ve denge kolları
    cylp(g, (-0.132, 2.400, 0.315), (-0.104, 2.400, 0.315), 0.040, n=14, lvl=1)
    cylp(g, (0.104, 2.400, 0.315), (0.132, 2.400, 0.315), 0.040, n=14, lvl=1)
    for s in (1, -1):
        xa = 0.235 if s > 0 else 0.290
        cylp(g, (s * (xa - 0.004), 2.400, 0.315), (s * 0.318, 2.400, 0.315), 0.027, n=12, lvl=1)
        A, B = Vector((0, 2.400, 0.315)), Vector((0, 2.500, 0.185))
        u = (B - A).normalized()
        w = Vector((0, u.z, -u.y))
        o = []
        for k in range(7):
            an = math.pi / 2 + math.pi * k / 6
            q = A + (u * math.cos(an) + w * math.sin(an)) * 0.034
            o.append((q.z, q.y))
        for k in range(7):
            an = -math.pi / 2 + math.pi * k / 6
            q = B + (u * math.cos(an) + w * math.sin(an)) * 0.027
            o.append((q.z, q.y))
        prism(g, o, s * 0.297, s * 0.323, 'zy', bev=0.005)
        with g.lvl(2):
            nt(g, (s * 0.323, 2.500, 0.185), (s, 0, 0), 0.034, 0.016)
            nt(g, (s * 0.323, 2.400, 0.315), (s, 0, 0), 0.036, 0.018, washer=True)
    # siyah kurma kolu (sağda)
    with g.lvl(1):
        cylp(g, (-0.124, 2.470, 0.440), (-0.150, 2.470, 0.440), 0.009, STEEL_C, STEEL, n=8)
        cylp(g, (-0.146, 2.470, 0.440), (-0.222, 2.470, 0.440), 0.0105, BLACK_C, BLACK, n=8)
        boxr(g, 0.124, 0.150, 2.440, 2.500, 0.420, 0.462, bev=0.005)
        boxr(g, -0.150, -0.124, 2.440, 2.500, 0.420, 0.462, bev=0.005)


def feeder(g):
    """Çift yönlü besleyici: ortada kaburgalı kapak, iki yanda yıldız çarklı miller, arkada mandal çubuğu ve siyah topuz, kapak halkası."""
    # orta kapak: silindirik sırt ve boyuna yarık
    prism(g, [(-0.047, 2.496), (0.047, 2.496), (0.047, 2.545), (0.034, 2.566), (0.012, 2.574), (-0.012, 2.574), (-0.034, 2.566), (-0.047, 2.545)], 0.470, 0.795, 'xy')
    with g.lvl(2):
        for k in range(14):
            z = 0.490 + k * 0.021
            prism(DropIf(g, lambda n, c: n.y < -0.5), [(-0.047, 2.548), (-0.034, 2.569), (-0.012, 2.577), (-0.012, 2.572), (-0.034, 2.563), (-0.044, 2.545)][::-1], z, z + 0.008, 'xy', STEEL_C, STEEL)
        boxr(g, 0.008, 0.026, 2.570, 2.576, 0.500, 0.700, BRIGHT_C, BRIGHT)
        for z in (0.520, 0.600, 0.680):
            rvt(g, (0.017, 2.576, z), (0, 1, 0), 0.006, STEEL_C, STEEL)
    for s in (1, -1):
        x = s * 0.092
        yc = 2.548
        with g.lvl(1):
            cylp(g, (x, yc, 0.462), (x, yc, 0.760), 0.0095, BRIGHT_C, BRIGHT, n=8)
            for z in (0.535, 0.690):
                pts = []
                for k in range(12):
                    an = 2 * math.pi * k / 12
                    r = 0.034 if k % 2 == 0 else 0.021
                    pts.append((x + r * math.cos(an), yc + r * math.sin(an)))
                prism(g, pts, z - 0.0035, z + 0.0035, 'xy', STEEL_C, STEEL)
            cylp(g, (x, yc, 0.455), (x, yc, 0.480), 0.016, STEEL_C, STEEL, n=10)
        # koyu alıcı ağzı
        poly(g, [[(s * 0.050, 2.501, 0.480), (s * 0.110, 2.501, 0.480), (s * 0.110, 2.501, 0.755), (s * 0.050, 2.501, 0.755)]], (0, 1, 0), 0x1E1F1E, STEEL, lvl=1)
        # tablada bekleyen mermi
        with g.at(Tr(s * 0.071, 2.518, 0.466)), g.lvl(2):
            lathe_sec(g, (0, 0, 0.012), 'z', [(0.0, 0.0), (0.0142, 0.0), (0.0142, 0.094), (0.0106, 0.108), (0.0104, 0.139)], 7, 1, CASE_C, BRASS)
            lathe_sec(g, (0, 0, 0.012), 'z', [(0.0104, 0.139), (0.0098, 0.140), (0.0098, 0.172), (0.0078, 0.193), (0.0, 0.212)], 7, 1, PROJ_C, BRASS)
    # arka mandal çubuğu, siyah topuz, tel mandal
    with g.lvl(1):
        boxr(g, -0.088, 0.088, 2.508, 2.540, 0.436, 0.458, bev=0.005)
        lathe_sec(g, (0, 2.548, 0.432), 'z', [(0.0, -0.022), (0.022, -0.020), (0.026, -0.008), (0.024, 0.010), (0.0, 0.012)], 14, 1, BLACK_C, BLACK)
        tube(g, bent([(-0.044, 2.500, 0.440), (-0.046, 2.492, 0.352), (0.046, 2.492, 0.352), (0.044, 2.500, 0.440)], 0.02), 0.0055, STEEL_C, STEEL, n=6)
    with g.lvl(2):
        box(g, (0, 2.548, 0.409), (0.005, 0.044, 0.006), 0x0F0F0E, BLACK)


TRAY_F = [(0.124, 2.452), (0.300, 2.538), (0.325, 2.552), (0.372, 2.598), (0.402, 2.615), (0.432, 2.596), (0.446, 2.606), (0.424, 2.640), (0.394, 2.650), (0.358, 2.638), (0.300, 2.606), (0.124, 2.514)]


def tray(g):
    """Sol besleme oluğu (sağ için aynala): önde ve arkada yanak sacı, şeridin altında taban, uçta çengel, önde yarıklı kıskaç."""
    prism(g, TRAY_F, 0.764, 0.772, 'xy')
    rear_ = [(0.124, 2.436), (0.290, 2.516), (0.330, 2.548), (0.402, 2.590), (0.436, 2.590), (0.442, 2.604), (0.420, 2.636), (0.390, 2.640), (0.124, 2.508)]
    prism(g, rear_, 0.446, 0.453, 'xy')
    prism(g, [(0.124, 2.508), (0.360, 2.633), (0.412, 2.650), (0.412, 2.645), (0.362, 2.627), (0.124, 2.502)], 0.453, 0.764, 'xy')
    with g.lvl(1):
        # yarıklı kıskaç kutusu
        M = Tr(0.268, 2.592, 0.772) @ Rz(math.radians(28))
        with g.at(M):
            boxr(g, -0.034, 0.034, -0.036, 0.040, 0.0, 0.022, bev=0.004)
            boxr(g, -0.018, 0.018, -0.022, 0.000, 0.0205, 0.0235, 0x1D1E1B, BLACK, lvl=2)
            prism(g, [(-0.034, 0.030), (0.034, 0.030), (0.030, 0.058), (-0.030, 0.058)], -0.060, 0.022, 'xy')
        # uç kancanın pimi
        rod(g, (0.420, 2.604, 0.446), (0.420, 2.604, 0.772), 0.0065, STEEL_C, STEEL)
        rod(g, (0.150, 2.580, 0.846), (0.262, 2.618, 0.782), 0.0045, STEEL_C, STEEL)      # nişangâh bağ çubuğu
    with g.lvl(2):
        for (x, y) in ((0.150, 2.490), (0.205, 2.516), (0.360, 2.606)):
            nt(g, (x, y, 0.772), (0, 0, 1), 0.014, 0.008)
            nt(g, (x, y - 0.006, 0.446), (0, 0, -1), 0.014, 0.008)


def ringsight(g):
    """Halkalı nişangâh: iki yan ayak, üç halka, artı ve kısa çapraz teller (arkaya hafif yatık)."""
    up = Vector((0, 0.896, -0.443))
    nz = Vector((0, 0.443, 0.896))
    C = Vector((0, 2.708, 0.807))
    M = frame_of(Vector((1, 0, 0)), up, nz, tuple(C))
    with g.at(M):
        for r, w, lv in ((0.122, 0.0032, 0), (0.081, 0.0026, 1), (0.040, 0.0024, 1)):
            torus(g, (0, 0, 0), 'z', r, w, BLACK_C, BLACK, n=30 if r > 0.1 else 22, m=5, lvl=lv)
        for a in (0, math.pi / 2):
            d = Vector((math.cos(a), math.sin(a), 0))
            e = 0.136 if a == 0 else 0.122
            rod(g, d * -e, d * e, 0.0023, BLACK_C, BLACK, n=5, lvl=1)
        with g.lvl(2):
            for k in range(4):
                a = math.pi / 4 + k * math.pi / 2
                d = Vector((math.cos(a), math.sin(a), 0))
                rod(g, d * 0.040, d * 0.081, 0.0019, BLACK_C, BLACK, n=4)
            for s in (1, -1):
                sphere(g, (s * 0.136, 0, 0), 0.0065, STEEL_C, STEEL, n=8, m=5)
            sphere(g, (0, 0, 0), 0.0045, BLACK_C, BLACK, n=6, m=4)
    with g.lvl(1):
        for s in (1, -1):
            b = Vector((s * 0.128, 2.566, 0.852))
            t = C + Vector((s * 0.134, 0, 0))
            rod(g, b, t + up * 0.004, 0.0045, BLACK_C, BLACK, n=6)
            boxr(g, s * 0.128 - 0.014, s * 0.128 + 0.014, 2.560, 2.592, 0.838, 0.866, bev=0.004)
            cylp(g, (s * 0.112, 2.578, 0.852), (s * 0.158, 2.578, 0.852), 0.0055, STEEL_C, STEEL, n=8)


def gun(g):
    """Rh 202: namlu, bilezikler, yarıklı alev gizleyen, parlak mekanizma gövdesi ve arka tampon (beşik ekseninde, geri teper)."""
    ax = 'z'
    L = TIP[2]
    z = lambda w: w - PITCH[2]
    # namlu: arkada kalın bilezikler, hafif konik boru, uçta yarıklı ve ağzı açılan alev gizleyen
    lathe_sec(g, (0, 0, 0), ax, [(0.030, z(0.90)), (0.0500, z(0.938)), (0.0540, z(0.950)), (0.0540, z(1.010)), (0.0495, z(1.014)), (0.0495, z(1.022)), (0.0555, z(1.026)), (0.0555, z(1.056)),
                                 (0.0520, z(1.060)), (0.0520, z(1.066)), (0.0555, z(1.070)), (0.0555, z(1.092)), (0.0500, z(1.098)), (0.0405, z(1.100)), (0.0405, z(1.240)), (0.0465, z(1.244)),
                                 (0.0465, z(1.300)), (0.0400, z(1.308)), (0.0275, z(1.316)), (0.0255, z(1.360)), (0.0245, z(1.60)), (0.0222, z(2.20)), (0.0215, z(2.665))], 20, 1, STEEL_C, STEEL)
    lathe_sec(g, (0, 0, 0), ax, [(0.0215, z(2.665)), (0.0265, z(2.670)), (0.0265, z(2.700)), (0.0245, z(2.704)), (0.0245, z(2.735)), (0.0300, z(2.800)), (0.0365, z(2.888)),
                                 (0.0365, L), (0.0325, L), (0.0310, L - 0.006)], 20, 1, STEEL_C, STEEL)
    lathe_sec(g, (0, 0, 0), ax, [(0.0310, L - 0.006), (0.0190, L - 0.150), (0.0102, L - 0.170), (0.0102, L - 0.300), (0.0, L - 0.300)], 14, 1, 0x141413, BLACK, lvl=1)
    with g.lvl(2):
        for k in range(6):           # alev gizleyenin boyuna yarıkları
            a = 2 * math.pi * (k + 0.5) / 6
            with g.at(Rz(a)):
                poly(g, [[(0.0262, -0.0032, z(2.750)), (0.0262, 0.0032, z(2.750)), (0.0352, 0.0036, z(2.862)), (0.0352, -0.0036, z(2.862))]], (1, 0, -0.08), 0x121211, BLACK)
        nut_n = 6
        for k in range(nut_n):
            a = 2 * math.pi * k / nut_n
            nt(g, (0.0465 * math.cos(a), 0.0465 * math.sin(a), z(1.272)), (math.cos(a), math.sin(a), 0), 0.013, 0.006, STEEL_C, STEEL)
    # mekanizma gövdesi: üstü pahlı kutu, arkada boyun ve tampon
    prism(g, [(-0.045, -0.050), (0.045, -0.050), (0.045, 0.030), (0.030, 0.052), (-0.030, 0.052), (-0.045, 0.030)], z(0.360), z(0.910), 'xy', 0x5C6064, STEEL)
    prism(g, [(-0.034, -0.030), (0.034, -0.030), (0.034, 0.022), (0.020, 0.040), (-0.020, 0.040), (-0.034, 0.022)], z(0.318), z(0.360), 'xy', 0x6E7276, BRIGHT)
    lathe_sec(g, (0, 0.002, 0), ax, [(0.0, z(0.276)), (0.012, z(0.276)), (0.014, z(0.270)), (0.024, z(0.270)), (0.029, z(0.276)), (0.029, z(0.318))], 18, 1, 0x7A7E82, BRIGHT)
    with g.lvl(2):
        for s in (1, -1):
            nt(g, (s * 0.034, 0.0, z(0.340)), (s, 0, 0), 0.016, 0.008, STEEL_C, STEEL)
        boxr(g, -0.012, 0.012, 0.040, 0.050, z(0.322), z(0.372), 0x7A7E82, BRIGHT)


def balance(g):
    """Denge kolları: güvertede lastik körük (la), kolun ucundan inen çubuk (lb)."""
    for s in (1, -1):
        A = (s * 0.275, DECK, 0.205)
        B = (s * 0.285, 2.500, 0.185)
        la, lb = g.link(A, B)
        a, b = Vector(A), Vector(B)
        M, L = look(a, b)
        with g.part(la), g.at(M):
            prof = [(0.044, 0.004), (0.044, 0.014), (0.036, 0.016)]
            for k in range(6):
                t = 0.020 + k * 0.027
                prof += [(0.0285, t), (0.0375, t + 0.010), (0.0375, t + 0.015), (0.0285, t + 0.025)]
            prof += [(0.034, 0.184), (0.034, 0.190), (0.014, 0.194), (0.0125, 0.196)]
            lathe_sec(g, (0, 0, 0), 'z', prof, 16, 1, BLACK_C, RUBBER)
        with g.part('yaw'), g.lvl(1):
            lathe_sec(g, (A[0], DECK, A[2]), 'y', [(0.053, 0.0), (0.051, 0.012), (0.040, 0.014)], 18)
        with g.part(lb):
            u = (b - a).normalized()
            cylp(g, b - u * 0.022, b - u * 0.262, 0.0085, BRIGHT_C, BRIGHT, n=10)
            with g.lvl(1):
                cylp(g, b - u * 0.020, b - u * 0.092, 0.0125, None, PAINT, n=10)
                sphere(g, tuple(b), 0.026, None, PAINT, n=14, m=8)
                cylp(g, b - Vector((s * 0.012, 0, 0)), b + Vector((s * 0.020, 0, 0)), 0.013, STEEL_C, STEEL, n=10)


# ================================================================ KURULUŞ
def gizli_yuzler(g):
    """cull_hidden'ı düzey düzey çalıştırır: bir yüzü yalnız kendi düzeyindeki ya da daha kaba düzeydeki yüz örtebilir (orta ve uzak
    görünüşte cıvatanın altı delik kalmasın). Korunan yüzler (gövde yanı, boşluk kapakları, şerit çekirdeği) kalır."""
    nm = [k for k in ('F', 'fcol', 'fcls', 'flvl', 'fpart', 'fpat', 'fwc', 'ftag') if hasattr(g, k)]
    tam = {k: list(getattr(g, k)) for k in nm}
    kr = getattr(g, 'koru', set())
    lv = [min(v, 2) for v in tam['flvl']]
    olu = set()
    for L in (0, 1, 2):
        ids = [i for i, v in enumerate(lv) if v <= L]
        for k in nm:
            setattr(g, k, [tam[k][i] for i in ids])
        cull_hidden(g)
        kalan = {tuple(f) for f in g.F}
        olu |= {i for i in ids if lv[i] == L and tuple(tam['F'][i]) not in kalan and tuple(tam['F'][i]) not in kr}
    for k in nm:
        setattr(g, k, [v for i, v in enumerate(tam[k]) if i not in olu])
    return len(olu)


def build(g):
    with g.part('base'):
        # tavanın üst levhalarla örtülen yerleri boş: 20 mm halkasının levhası ve motor güvertesi
        H.hull(g, [[(q[0], -q[1]) for q in inset(rrect(-0.925, -0.590, 0.925, 1.128, 0.09, 3), 0.025)],
                   inset([(1.04, 0.862), (1.04, 2.466), (0.431, 2.464), (0.114, 2.232), (-0.157, 2.207), (-0.240, 2.120), (-0.240, 0.862)], 0.022)])
        H.hull_welds(g)
        for M in (ID, SIDE):
            with g.at(M):
                H.side_panel(g)
        H.running_gear(g)
        front(g)
        roof(g)
        rear(g)
        ring_base(g)
    with g.part('yaw'):
        ring_yaw(g)
        cheeks(g)
        for M in (ID, SIDE):
            with g.at(M):
                ammo_box(g)
                belt(g, 0.0, HINGE_K + 2.6)
    with g.part('pitch'), g.at(Tr(-PITCH[0], -PITCH[1], -PITCH[2])):
        cradle(g)
        feeder(g)
        ringsight(g)
        for M in (ID, SIDE):
            with g.at(M):
                tray(g)
                belt(g, HINGE_K, 99)
    with g.part('recoil'):
        gun(g)
    balance(g)
    n = gizli_yuzler(g)
    print('subi2: gizli yuz atildi', n, 'kapali yuz (sayi, m2)', cull_enclosed(g), 'ucgen', g.tris())


# ================================================================ BOYA
def paint(P):
    """Kullanıcının beş resmindeki görünüm: sıcak zeytin grisi, neredeyse çiziksiz. Yan levhada alttan yükselen kahve leke haritası; yarık ve
    pencerelerin altından, raydan eteğe ve arka kapının üst kenarından inen ince koyu kir; çatı kenarının altında yumuşak koyu bant; etekte ve alt
    levhalarda küçük koyu benek; kenar, ray sırtı ve jantta ince açık aşınma çizgisi; tozlu alt gövde; koyu kahve palet, siyah pabuç; egzoz isi.
    Alüminyum gövdede pas yok."""
    import numpy as np
    f32 = np.float32
    x, y, z, nx, ny, nz = P.x, P.y, P.z, P.nx, P.ny, P.nz
    K_, fbm, cov, cls = P.K, P.fbm, P.cover, P.cls
    L = lambda h: np.array(P.lin_hex(h), f32)
    part = lambda n: cov & (P.pid == P.PID[n])
    base, yaw, pit, rec = part('base'), part('yaw'), part('pitch'), part('recoil')
    pr = pit | rec
    Y = np.where(pr, y + PITCH[1], y)
    Z = np.where(pr, z + PITCH[2], z)
    C0 = P.C
    C = P.C.copy()
    P.C = C
    painted, steel, rubber = cls == K_.PAINT, cls == K_.STEEL, cls == K_.RUBBER
    renk = lambda h: cov & (np.abs(C0 - L(h)).max(-1) < 0.0035)
    olive = painted & (renk(BOYA) | renk(BOYA_2) | renk(OD_NDS))
    C[olive] = L(BOYA)
    ax = np.abs(x)
    SA, SB = P.SA, P.SB
    # dışbükey kenar payı (koşucunun kenar haritası): ince açık aşınma çizgisi bununla çizilir
    kg = getattr(P, 'edge', None)
    if kg is None:
        kg = sys._getframe(1).f_globals.get('edge', np.zeros_like(x))
    disb = (kg * np.clip((P.AOS - 0.72) / 0.2, 0, 1)).astype(f32)

    # ---- yardımcılar: hepsi seçili noktalarda (i: maske) çalışır
    def N(i, f, o=3, s=(0.0, 0.0, 0.0)):
        fx, fy, fz = (f, f, f) if np.isscalar(f) else f
        return fbm(x[i] * fx + s[0], Y[i] * fy + s[1], Z[i] * fz + s[2], o)

    kay = L(BOYA) / L(BOYA_2)

    def ad(i, c, k):
        """c rengini k oranında sürer (c: 0x… ya da (n, 3)). Boyanın üstündeki kahve leke (tonu 40°'nin altında) tabanla birlikte zeytine kayar;
        toz, açık aşınma ve boyasız parçalar olduğu gibi."""
        if np.isscalar(c):
            r_, g_, b_ = c >> 16, c >> 8 & 255, c & 255
            c = np.where(olive[i][:, None], L(c) * kay, L(c)) if r_ >= g_ >= b_ and 60 * (g_ - b_) < 40 * (r_ - b_) else L(c)
        k = np.broadcast_to(np.clip(k, 0, 1), (int(i.sum()),)).astype(f32)[:, None]
        C[i] = C[i] * (1 - k) + c * k

    def carp(i, k):
        C[i] = C[i] * np.broadcast_to(np.asarray(k, f32), (int(i.sum()),))[:, None]

    def rmp(v, a, b):
        return np.clip((v - a) / (b - a), 0, 1)

    def can(v, c, w):
        return np.exp(-((v - c) / w) ** 2)

    def H_(a, b, c):
        h = (a * 73856093) ^ (b * 19349663) ^ (np.int64(c) * 83492791)
        h = (h ^ (h >> 13)) * 1274126177
        return ((h ^ (h >> 16)) & 0xFFFF).astype(f32) / 65535.0

    def leke(i, boy, p, r0, r1, seed, warp=0.30, soft=0.25, uv=None):
        """Yuvarlağımsı lekeler: boy metre aralıklı hücrelerin p oranında bir leke; yarıçap r0–r1 (hücre birimi). 1 içeride."""
        u0, v0 = (SA[i], SB[i]) if uv is None else uv
        u, v = u0 / boy + seed * 3.71, v0 / boy + seed * 1.37
        w0 = np.full_like(u, seed * 0.77)
        u, v = u + warp * (fbm(u * 2.3, v * 2.3, w0, 2) - 0.5) * 2, v + warp * (fbm(u * 2.3 + 9.1, v * 2.3 + 4.7, w0, 2) - 0.5) * 2
        iu, iv = np.floor(u).astype(np.int64), np.floor(v).astype(np.int64)
        out = np.zeros_like(u)
        for du in (-1, 0, 1):
            for dv in (-1, 0, 1):
                a, b = iu + du, iv + dv
                on = H_(a, b, seed + 1) < p
                r = r0 + (r1 - r0) * H_(a, b, seed + 2) ** 2
                d = np.hypot(u - (a + 0.2 + 0.6 * H_(a, b, seed + 3)), v - (b + 0.2 + 0.6 * H_(a, b, seed + 4))) / r
                out = np.maximum(out, on * np.clip((1 - d) / soft, 0, 1))
        return out

    def harita(n, esik, kes=0.035):
        """Gürültüden sınırı belli leke haritası: (içi, ince sınır çizgisi)."""
        return np.clip((n - esik) / kes, 0, 1), can(n, esik + 0.5 * kes, 0.7 * kes)

    def akinti(u, d, boy, seed, f=46.0, esik=0.46):
        """Kaynağın altından inen ince kir: u yatay yer, d kaynaktan aşağı uzaklık (m); her şeridin boyu ayrı."""
        w = np.full_like(u, seed * 0.77)
        a = fbm(u * f + seed, d * 1.8, w, 3)
        b = 0.30 + 1.4 * fbm(u * f * 0.45 + seed * 3, w, w + 2, 2)
        return np.clip((a - esik) / 0.16, 0, 1) * np.clip(1 - d / (boy * b), 0, 1) * (d > -0.004)

    def cizikler(i, u, v, seg, c, k, w=0.011):
        """Tek tek kısa çizikler: seg = [(u0, v0, u1, v1, büküm)]; her biri iki parçalı kırık çizgi, uçlara doğru söner."""
        u_, v_ = u[i], v[i]
        out = np.zeros_like(u_)
        for (u0, v0, u1, v1, b) in seg:
            um, vm = (u0 + u1) / 2 - (v1 - v0) * b, (v0 + v1) / 2 + (u1 - u0) * b
            q = np.nonzero((np.abs(u_ - um) < 0.10) & (np.abs(v_ - vm) < 0.10))[0]
            if not len(q):
                continue
            uu, vv = u_[q], v_[q]
            for (a0, b0, a1, b1, s0) in ((u0, v0, um, vm, 0.0), (um, vm, u1, v1, 1.0)):
                du, dv = a1 - a0, b1 - b0
                t = np.clip(((uu - a0) * du + (vv - b0) * dv) / (du * du + dv * dv + 1e-9), 0, 1)
                s = (t + s0) / 2
                out[q] = np.maximum(out[q], np.clip(1 - np.hypot(uu - a0 - t * du, vv - b0 - t * dv) / w, 0, 1) * np.clip(3.2 * s * (1 - s) + 0.2, 0, 1))
        ad(i, c, k * out)

    # ---- taban: geniş, yumuşak ton kayması; solgun, yeşile kaçan ve koyu yamalar; ince tane
    i = olive
    t = N(i, 1.1, 3, (2.0, 5.0, 1.0)) - 0.5
    C[i] = C[i] * (1 + t[:, None] * np.array([0.10, 0.02, -0.10], f32))
    ad(i, 0x776E57, 0.26 * rmp(N(i, 2.1, 3, (7, 1, 3)), 0.50, 0.72))
    ad(i, 0x5E6148, 0.34 * rmp(N(i, 2.8, 3, (4, 8, 2)), 0.52, 0.70))
    ad(i, 0x433C2E, 0.20 * rmp(N(i, 3.2, 3, (1, 9, 4)), 0.54, 0.76))
    carp(i, 0.94 + 0.12 * P.hi[i])
    # kenarlarda ince açık aşınma çizgisi (kopuk değil, incelmiş boya)
    ad(i, 0x9A9176, 0.42 * rmp(disb[i], 0.35, 0.95) * rmp(N(i, 5.0, 3, (6, 2, 9)), 0.36, 0.60))

    # ---- yan levha
    kir_, toz_ = 0x2C261E, 0x7B7056
    pan = base & olive & (ax > 1.4515) & (ax < 1.4570) & (np.abs(nx) > 0.6) & (y > 1.200) & (z < 4.06)
    i = pan
    yy, zz = y[i], z[i]
    dt = np.where(zz < -1.284, 1.606 + (zz + 1.284) * 0.3047, 1.608 - np.maximum(0, zz - 2.668) * 0.2304) - yy    # üst kenardan aşağı uzaklık
    dip = rmp(yy, 1.42, 1.215)
    # çatı kenarının altında yumuşak koyu bant, hemen altı temiz; en üst dudakta parlak çizgi
    ad(i, 0x373026, (0.46 * can(dt, 0.058, 0.020) + 0.20 * rmp(dt, 0.15, 0.05)) * (0.50 + 1.0 * N(i, (3, 3, 6))))
    ad(i, 0x373026, 0.34 * akinti(zz, dt - 0.055, 0.10, 2.0, 40.0, 0.50))
    ad(i, 0x8E866C, 0.50 * can(dt, 0.005, 0.006) * rmp(N(i, (9, 9, 5)), 0.34, 0.58))
    carp(i, 1 + 0.07 * rmp(dt, 0.10, 0.16) * rmp(yy, 1.36, 1.46))
    # alttan yükselen kahve leke haritası: sınırı belli, bölge bölge
    arka = rmp(zz, 0.70, -0.30)
    bol = 0.30 + 0.70 * np.maximum(rmp(N(i, 0.95, 2, (6, 2, 2)), 0.40, 0.60), 0.85 * arka)
    ad(i, 0x54483A, 0.40 * rmp(yy, 1.40, 1.215) * (0.35 + 0.65 * rmp(N(i, 2.2, 3, (1, 1, 7)), 0.36, 0.60)))
    m_, s_ = harita(N(i, (4.4, 5.4, 4.4), 5, (3, 3, 8)) + 0.26 * dip + 0.045 * arka, 0.640, 0.018)
    ad(i, 0x4A3D30, 0.60 * m_ * (0.45 + 0.55 * dip) * bol)
    ad(i, 0x352C23, 0.30 * s_ * rmp(dip, 0.05, 0.5) * bol)
    m_, s_ = harita(N(i, (9.0, 11.0, 9.0), 4, (9, 1, 5)) + 0.20 * dip + 0.030 * arka, 0.650, 0.018)
    ad(i, 0x3F3529, 0.50 * m_ * rmp(dip, 0.0, 0.5))
    ad(i, 0x5C4E3C, 0.36 * rmp(yy, 1.31, 1.212) * rmp(N(i, 3.0), 0.34, 0.60))
    # seyrek damla izi, tek tük koyu nokta, dipte küçük benek
    ad(i, 0x474433, 0.42 * leke(i, 0.150, 0.30, 0.12, 0.28, 11, 0.18, 0.10))
    ad(i, kir_, 0.75 * leke(i, 0.090, 0.12, 0.05, 0.12, 21, 0.2, 0.5))
    ad(i, kir_, 0.66 * leke(i, 0.032, 0.26, 0.16, 0.36, 31, 0.2, 0.4) * rmp(dip, 0.15, 0.80))
    # beşgen pencerelerin altından inen kir
    for (a, b) in H.PENTA:
        zm = (a + b) / 2
        d = 1.402 + 0.072 * np.clip((np.abs(zz - zm) - 0.040) / ((b - a) / 2 - 0.040), 0, 1) - yy
        k = np.abs(zz - zm) < (b - a) / 2 + 0.004
        ad(i, kir_, 0.72 * k * akinti(zz, d, 0.17, 5 + zm, 44.0, 0.42))
        ad(i, 0x3A3328, 0.50 * k * np.exp(-np.clip(d, 0, None) / 0.020) * (d > -0.003))
    # yarık ve pencere çevresi: koyu gölge kiri, alt ve yan ağızda parlamış ince çizgi
    for (z0, z1, y0, y1) in SLOTS + [(a, b, 1.402, 1.532) for (a, b) in H.PENTA]:
        ua, ub = np.maximum(z0 - zz, zz - z1), np.maximum(y0 - yy, yy - y1)
        d = np.hypot(np.maximum(ua, 0), np.maximum(ub, 0))
        q = (d < 0.09) & ((y0 < 1.3) | (yy > 1.47))
        ad(i, 0x373026, 0.40 * q * np.exp(-d / 0.022) * rmp(N(i, 8.0), 0.30, 0.60))
        ad(i, 0x9A9176, 0.42 * q * can(d, 0.002, 0.007) * rmp(N(i, (7, 7, 7), 3, (2, 2, 2)), 0.40, 0.62) * np.where(yy > y1 - 0.01, 0.3, 1.0))
    # levhanın dibi boyunca (rayın üstü) toplanan toz ve kir
    ad(i, 0x3A3226, 0.40 * can(yy, 1.211, 0.007))
    # birkaç kısa, ince, değişik yönlü çizik (yarık ve pencere kenarında)
    cizikler(pan & (x > 0), z, y, [(1.742, 1.398, 1.806, 1.424, 0.08), (2.312, 1.318, 2.342, 1.254, -0.10), (2.672, 1.424, 2.722, 1.404, 0.14), (-0.822, 1.436, -0.762, 1.462, 0.10), (0.330, 1.392, 0.392, 1.372, -0.12)], 0x9E967C, 0.36, 0.0085)
    cizikler(pan & (x < 0), z, y, [(1.572, 1.380, 1.516, 1.346, 0.10), (2.150, 1.484, 2.118, 1.432, -0.08), (3.450, 1.300, 3.512, 1.316, 0.08), (-0.250, 1.504, -0.196, 1.474, 0.12), (0.900, 1.322, 0.934, 1.366, -0.08)], 0x9E967C, 0.36, 0.0085)

    # yarık ve pencerelerin arkasındaki gövde duvarı: koyu, dibe doğru tozlu
    i = base & olive & (ax > 1.385) & (ax < 1.4120) & (np.abs(nx) > 0.6) & (y > 1.200) & (y < 1.60) & (z < 3.60)
    ad(i, 0x3B3A2F, 0.52)
    dibi = np.zeros(int(i.sum()), f32)
    for (z0, z1, y0, y1) in SLOTS + [(a, b, 1.402, 1.532) for (a, b) in H.PENTA]:
        q = (z[i] > z0 - 0.05) & (z[i] < z1 + 0.05)
        dibi = np.where(q, rmp(y[i], y0 + 0.13, y0), dibi)
    ad(i, toz_, 0.50 * dibi * rmp(N(i, 6.0), 0.28, 0.60))

    # ---- ray: sırtta parlamış çizgi, altında koyu oluk; yarıkların hizasında aşağı akan kir
    def yarik(zz):
        o = np.zeros_like(zz)
        for (z0, z1, y0, y1) in SLOTS:
            o = np.maximum(o, rmp(np.maximum(z0 - zz, zz - z1), 0.030, 0.0))
        return o
    i = base & olive & (ax > 1.4530) & (y > 1.110) & (y < 1.209)
    yy, zz = y[i], z[i]
    ad(i, 0x2E281F, (0.55 * can(yy, 1.151, 0.010) + 0.30 * can(yy, 1.196, 0.007)) * rmp(N(i, (4, 4, 5)), 0.25, 0.60))
    ad(i, kir_, (0.30 + 0.45 * yarik(zz)) * akinti(zz, 1.209 - yy, 0.17, 7.0, 42.0, 0.44))
    ad(i, 0xA0977C, 0.62 * (can(yy, 1.1775, 0.0060) + 0.55 * can(yy, 1.2060, 0.0045)) * rmp(N(i, (4, 4, 7), 3), 0.30, 0.52))

    # ---- etek: koyu, sık küçük siyah ve seyrek gri benek, raydan inen kir, alt kenarı tozlu açık
    i = base & olive & (ax > 1.42) & (ax < 1.4505) & (y > 0.985) & (y < 1.126) & (np.abs(nx) > 0.5)
    yy, zz = y[i], z[i]
    carp(i, 0.56 + 0.12 * rmp(N(i, 3.0), 0.3, 0.7))
    ad(i, 0x3A3227, 0.36 * rmp(N(i, (5, 9, 5), 3, (4, 4, 4)), 0.40, 0.66))
    kum = 0.35 + 0.65 * rmp(N(i, 1.7, 3, (5, 2, 6)), 0.38, 0.60)
    ad(i, 0x1D1812, 0.84 * leke(i, 0.044, 0.58, 0.14, 0.40, 51, 0.45, 0.25) * kum)
    ad(i, 0x1D1812, 0.76 * leke(i, 0.024, 0.50, 0.20, 0.46, 61, 0.35, 0.35) * kum)
    ad(i, 0x7F7862, 0.40 * leke(i, 0.026, 0.13, 0.14, 0.30, 65, 0.3, 0.4))
    ad(i, kir_, (0.35 + 0.40 * yarik(zz)) * akinti(zz, 1.112 - yy, 0.11, 9.0, 40.0, 0.44))
    ad(i, toz_, 0.46 * rmp(yy, 1.032, 0.996) * rmp(N(i, 6.0), 0.30, 0.58))

    # ---- alt gövde: koyu kahve kir üstünde sınırı belli kuru toz
    i = base & painted & (ax < 1.40) & (y < 1.02) & (z < 3.98) & (nz > -0.45) & ~((ax > 1.0) & (y < 0.80))
    d = rmp(y[i], 1.02, 0.40)
    ad(i, 0x372F23, 0.52 + 0.14 * d)
    m_, s_ = harita(N(i, 4.2, 4, (2, 6, 2)) + 0.10 * d, 0.555, 0.06)
    ad(i, 0x64573F, 0.52 * m_ * (0.35 + 0.65 * d))
    ad(i, 0x766A50, 0.42 * rmp(N(i, 7.5, 4, (5, 2, 2)), 0.52, 0.72) * d)
    ad(i, 0x211C15, 0.50 * leke(i, 0.060, 0.40, 0.12, 0.42, 81, 0.40, 0.30))
    ad(i, 0x211C15, 0.55 * leke(i, 0.022, 0.32, 0.14, 0.40, 85, 0.30, 0.40))

    # ---- arka levha ve kapı: üst kenardan akıntı, ortadan aşağı kümelenen koyu benek, dipte kahve toz
    i = base & olive & (nz < -0.45) & (z < -1.18) & (y > 0.40) & (y < 1.71) & ~((ax > 0.90) & (y < 1.04) & (z < -1.40))
    yy, xx = y[i], x[i]
    alt = rmp(yy, 1.40, 0.55)
    ad(i, 0x4C4232, 0.16 + 0.34 * alt * rmp(N(i, 2.6, 3, (8, 1, 1)), 0.30, 0.60))
    ad(i, 0x55583F, 0.20 * harita(N(i, 4.2, 4, (1, 5, 9)), 0.60, 0.03)[0])
    ad(i, kir_, 0.55 * akinti(xx, 1.668 - yy, 0.30, 3.0, 22.0, 0.47))
    ad(i, kir_, 0.36 * akinti(xx, 1.668 - yy, 0.62, 13.0, 40.0, 0.52))
    yo = rmp(yy, 1.26, 0.80) * (0.30 + 0.70 * rmp(N(i, 2.2, 3, (4, 4, 4)), 0.40, 0.62))
    ad(i, 0x261F18, 0.80 * leke(i, 0.044, 0.46, 0.08, 0.30, 91, 0.35, 0.35) * yo)
    ad(i, 0x261F18, 0.70 * leke(i, 0.018, 0.44, 0.18, 0.42, 95, 0.25, 0.45) * yo)
    ad(i, 0x5F513D, 0.46 * rmp(yy, 0.82, 0.50) * rmp(N(i, 5.0), 0.32, 0.60))
    # kapıların üst pahında koyu, soğuk nem izi
    i = base & olive & (z < -1.49) & (ny > 0.25) & (nz < 0) & (y > 1.50) & (y < 1.70) & (ax < 0.88)
    ad(i, 0x3A3B34, 0.55 * rmp(fbm(x[i] * 30, y[i] * 2, np.zeros(int(i.sum()), f32) + 4.0, 3), 0.42, 0.66))
    # çamurluk: üst kenardan akıntı, dudakta toz
    i = base & olive & (z < -1.395) & (ax > 0.90) & (y < 1.04) & (nz < -0.3)
    ad(i, kir_, 0.55 * akinti(x[i], 0.967 - y[i], 0.17, 17.0, 30.0, 0.45))
    ad(i, 0x211C15, 0.55 * leke(i, 0.020, 0.30, 0.16, 0.40, 97, 0.25, 0.45) * rmp(y[i], 0.95, 0.76))
    ad(i, toz_, 0.34 * rmp(y[i], 0.80, 0.72) * rmp(N(i, 6.0), 0.32, 0.60))

    # ---- ön: buzağı ve denge kanadı
    b_off = (y - 1.602) * 0.7839 + (z - 3.444) * 0.6209
    b_s = -((y - 1.602) * 0.6209 - (z - 3.444) * 0.7839)
    kanat = base & olive & (b_off > 0.040) & (b_off < 0.085) & (ax < 1.01) & (b_s > 0.335) & (b_s < 0.88) & (ny > 0.4)
    i = kanat
    xx, ss = x[i], b_s[i]
    sil = np.zeros_like(xx)
    ad(i, 0x4E4334, 0.24 * rmp(N(i, 3.4, 3, (2, 2, 5)), 0.42, 0.66))
    m_, s_ = harita(N(i, 6.4, 5, (5, 1, 3)) + 0.22 * rmp(ss, 0.52, 0.76), 0.66, 0.03)
    ad(i, 0x443A2C, 0.42 * m_)
    ad(i, 0x332B21, 0.22 * s_)
    ad(i, 0x47422F, 0.34 * leke(i, 0.085, 0.40, 0.14, 0.42, 101, 0.35, 0.10, (xx, ss)) * rmp(ss, 0.50, 0.72))
    ad(i, kir_, 0.44 * akinti(xx, ss - 0.375, 0.26, 21.0, 24.0, 0.47) * (ss < 0.79))
    ad(i, 0xA0977C, 0.55 * can(np.minimum(np.abs(ss - 0.800), np.abs(ss - 0.848)), 0.0, 0.0050) * rmp(N(i, (9, 4, 4)), 0.34, 0.56))
    cizikler(kanat, x, b_s, [(0.420, 0.660, 0.374, 0.694, 0.12), (-0.205, 0.610, -0.160, 0.622, -0.16), (-0.640, 0.705, -0.612, 0.668, 0.10)], 0x9E967C, 0.36, 0.0085)
    # buzağı levhası: kanat ve kapak altından ince akıntı, seyrek benek
    i = base & olive & (z > 3.44) & (ny > 0.5) & (b_off < 0.040) & (b_off > -0.02)
    ad(i, kir_, 0.34 * rmp(fbm(x[i] * 22, b_s[i] * 1.0, np.zeros(int(i.sum()), f32) + 2.0, 3), 0.54, 0.76))
    ad(i, 0x261F18, 0.50 * leke(i, 0.028, 0.34, 0.10, 0.34, 111, 0.3, 0.4) * rmp(b_s[i], 0.30, 0.90))
    # alt ön levha: üst kenardan akıntı, sık kahve benek, dipte koyulaşma
    i = base & olive & (nz > 0.55) & (z > 3.9) & (y < 1.04)
    yy = y[i]
    ad(i, 0x55472F, 0.22 * rmp(N(i, 4.0), 0.34, 0.62))
    ad(i, kir_, 0.50 * akinti(x[i], 1.034 - yy, 0.24, 31.0, 22.0, 0.45))
    ad(i, 0x2A2218, 0.74 * leke(i, 0.030, 0.55, 0.10, 0.38, 121, 0.30, 0.35) * (0.35 + 0.65 * rmp(N(i, 2.6, 3, (3, 3, 3)), 0.36, 0.60)))
    ad(i, 0x2A2218, 0.55 * leke(i, 0.075, 0.40, 0.10, 0.36, 125, 0.40, 0.30))
    ad(i, 0x372F23, 0.45 * rmp(yy, 0.78, 0.68))

    # ---- tavan: temiz, geniş silik lekeler; kapak ve tutamak yanında birkaç kısa çizik
    tav = base & olive & (ny > 0.72) & (y > 1.52)
    i = tav
    ad(i, 0x4A4433, 0.20 * leke(i, 0.26, 0.50, 0.14, 0.46, 131, 0.55, 0.40))
    ad(i, 0x827961, 0.24 * rmp(N(i, (2.6, 2.6, 3.4), 3, (4, 0, 4)), 0.52, 0.74))
    ad(i, 0x4A4030, 0.26 * harita(N(i, (5.0, 5.0, 5.0), 5, (1, 7, 2)), 0.64, 0.05)[0])
    ad(i, kir_, 0.60 * leke(i, 0.075, 0.09, 0.05, 0.12, 135, 0.3, 0.5))
    rs = np.random.RandomState(73)
    seg = []
    for (cx, cz, R_, n_) in ((-0.574, 3.078, 0.275, 2), (0.615, 2.9035, 0.285, 2), (-0.740, 1.430, 0.490, 3), (0.010, 2.700, 0.375, 2), (0.0, 0.0, 0.70, 3), (0.533, 1.850, 0.350, 1), (0.36, -1.36, 0.05, 1), (-0.45, -1.02, 0.10, 2)):
        for _ in range(n_):
            a, r, f, l_ = rs.uniform(0, 6.283), R_ + rs.uniform(0.03, 0.12), rs.uniform(0, 3.1416), rs.uniform(0.035, 0.085)
            px, pz = cx + r * math.sin(a), cz + r * math.cos(a)
            seg.append((px, pz, px + l_ * math.cos(f), pz + l_ * math.sin(f), rs.uniform(-0.2, 0.2)))
    cizikler(tav, x, z, seg, 0xA39B82, 0.36, 0.0085)

    def suru(m, k):
        """Elle ve ayakla sürülen kenar: boya incelip açılır, birkaç küçük kopuk."""
        kume, tane = N(m, 8.0, 2, (3, 0, 0)), N(m, 45.0, 2, (9, 0, 0))
        ad(m, 0x877E65, 0.36 * k * rmp(kume, 0.40, 0.62))
        ad(m, 0xA39C86, 0.40 * k * ((kume > 0.55) & (tane > 0.66)))

    dd = lambda cx, cz: np.hypot(x - cx, z - cz)
    ol_r = base & olive & (y > 1.68)
    for (cx, cz, r0, r1, k) in ((-0.574, 3.078, 0.255, 0.280, 0.8), (-0.570, 3.159, 0.120, 0.140, 0.5), (0.615, 2.9035, 0.262, 0.280, 0.8),
                                (-0.740, 1.430, 0.462, 0.484, 1.0), (0.010, 2.700, 0.232, 0.262, 0.8), (0.010, 2.700, 0.340, 0.368, 0.5), (0.533, 1.850, 0.322, 0.345, 0.7)):
        r = dd(cx, cz)
        suru(ol_r & (r > r0) & (r < r1), k)
    # kapak halatı: bükümlü örgü
    m = base & rubber & renk(ROPE_C)
    P.H[m] += 0.0016 * np.sin(np.arctan2(z[m] - 1.43, x[m] + 0.74) * 210 + (y[m] - 1.7125) * 240)

    # ---- egzoz: ısıdan kararmış gri kahve sac, silik pas, ağızda is; is dumanı omuza ve panele
    ex = base & steel & renk(EXH_C)
    i = ex
    C[i] = L(0x463F37)
    ad(i, 0x55432F, 0.42 * rmp(N(i, 7.0, 4), 0.42, 0.68))
    ad(i, 0x2B2723, 0.60 * rmp(N(i, 4.0, 3, (6, 6, 6)), 0.44, 0.68))
    ad(i, 0x7C7466, 0.26 * rmp(N(i, 16.0, 3, (2, 2, 2)), 0.58, 0.76))
    ad(i, 0x1B1815, 0.80 * rmp(z[i], -0.13, -0.27))
    cls[i] = K_.EARTH
    P.GL[i] += 0.10
    o_ = (1.376, 1.700, -0.246)
    i = base & (x > 0.90) & (z < 0.05) & (z > -1.25) & (y > 1.30) & ~ex
    dz_ = o_[2] - z[i]
    gen = 0.085 + 0.20 * np.clip(dz_, 0, None)
    pl = np.exp(-(((x[i] - o_[0] - 0.05) / (gen * 1.5)) ** 2 + ((y[i] - 1.64 + 0.10 * np.clip(dz_, 0, 1)) / (gen * 1.15)) ** 2)) * np.where(dz_ > 0, np.exp(-dz_ / 0.42), np.exp(dz_ / 0.06))
    is_ = np.clip(pl * (0.45 + 0.60 * N(i, (5, 5, 2.4), 3)), 0, 0.68)
    ad(i, 0x1F1C18, is_)
    P.GL[i] -= 0.10 * is_

    # ---- halka eteği: silik yuvarlak lekeler, tutamak altında ince kir, flanş dibinde koyu çizgi
    rl = np.hypot(x, z)
    i = base & olive & (rl < 0.63) & (rl > 0.46) & (y > 1.7035) & (y < 2.0)
    az_ = np.arctan2(x[i], z[i])
    ad(i, 0x453D2F, 0.34 * leke(i, 0.10, 0.45, 0.12, 0.40, 141, 0.40, 0.25, (az_ * 0.55, y[i])))
    ad(i, kir_, 0.45 * can(y[i], 1.7205, 0.007) * rmp(N(i, 12.0), 0.32, 0.56))
    for a0 in (47, 135, -47, -135):
        da = np.abs(np.angle(np.exp(1j * (az_ - math.radians(a0)))))
        ad(i, kir_, 0.55 * (da < 0.075) * akinti(az_ * 0.55, 1.875 - y[i], 0.12, 23.0 + a0, 42.0, 0.44))
    # el değen yerler: tutamaklar, kutu kapakları, güverte
    suru(base & olive & (rl > 0.555) & (rl < 0.66) & (y > 1.86) & (y < 1.99), 0.7)
    kut = yaw & olive & (ax > 0.41) & (ax < 0.68) & (y > 2.13)
    suru(kut & (y > 2.380), 0.55)
    ad(kut, 0x453D2F, 0.30 * leke(kut, 0.085, 0.40, 0.12, 0.40, 151, 0.40, 0.25))
    ad(kut, kir_, 0.34 * rmp(fbm(SA[kut] * 30, y[kut] * 1.2, x[kut] * 2, 3), 0.52, 0.74) * rmp(y[kut], 2.16, 2.37))
    suru(yaw & olive & (y > 2.09) & (y < 2.118) & (ny > 0.7), 0.35)
    m = renk(CREAM_C)
    ad(m, 0x8E8669, 0.70)
    ad(m, 0x6B624A, 0.42 * rmp(N(m, 5.0), 0.40, 0.66))

    # ---- sis atıcı kutuları: ince akıntı
    i = base & olive & (z < -1.28) & (y > 1.75) & (ax > 0.78)
    ad(i, kir_, 0.40 * rmp(fbm(x[i] * 30, y[i] * 1.4, np.zeros(int(i.sum()), f32), 3), 0.50, 0.72) * rmp(y[i], 1.77, 1.93))

    # ---- yol tekerleği ve avara: gövde boyası; göbekte yağlı koyu halka, bijon ve kapak açık, jant kenarı aşınmış; lastik koyu
    whl = base & (ax > 0.99) & (ax < 1.42) & (y < 0.80)
    for n_, (zw, yw, R, hub) in enumerate([(q, WY, RT, 0.125) for q in WZ] + [(IDL[0], IDL[1], RI, 0.100)]):
        r = np.hypot(z - zw, y - yw)
        i = whl & painted & (r < R * 0.935)
        if not i.any():
            continue
        ri, an = r[i], np.arctan2(y[i] - yw, z[i] - zw)
        dis_ = ax[i] > 1.315
        carp(i, np.where(dis_, 0.74, 0.52))
        ad(i, 0x2B251B, (0.62 * can(ri, hub + 0.004, 0.034) + 0.25 * can(ri, hub + 0.05, 0.05)) * (0.40 + 0.95 * N(i, 9.0, 3, (n_, 0, 0))))
        ad(i, 0x4E4330, 0.30 * rmp(fbm(np.cos(an) * 4 + zw, np.sin(an) * 4, ri * 3.0, 3), 0.46, 0.70))
        ad(i, toz_, 0.18 * rmp(ri, hub + 0.05, R * 0.9) * rmp(N(i, 5.0, 3, (1, 2, 3)), 0.42, 0.66))
        ad(i, 0x2B251B, 0.42 * can(ri, R * 0.815, 0.012) * rmp(N(i, 8.0, 3, (3, 1, 1)), 0.30, 0.60))
        ad(i, 0x2B251B, 0.60 * leke(i, 0.045, 0.14, 0.07, 0.22, 161 + n_, 0.3, 0.4))
        # bijon başları, göbek kapağı: elle ve anahtarla açılmış ton
        cik = (ax[i] > (1.3335 if R > 0.3 else 1.327)) & (ri < hub + 0.012)
        ad(i, 0x938A70, 0.42 * cik * rmp(N(i, 18.0, 3, (5, 5, 5)), 0.30, 0.58))
        ad(i, 0x2B251B, 0.55 * cik * (ri < 0.024) * (R > 0.3))
        if R > 0.3:
            jnt = can(ri, 0.2865, 0.0060) * (ax[i] > 1.325)
            ad(i, 0xA59D88, 0.80 * jnt * rmp(N(i, 13.0, 3, (5, 5, 5)), 0.34, 0.54))
            ad(i, 0x3A3022, 0.45 * jnt * rmp(N(i, 9.0, 3, (1, 5, 9)), 0.54, 0.68))
            P.GL[i] += 0.16 * jnt
        t_ = whl & rubber & (r > R * 0.60) & (r < R + 0.012)
        C[t_] = L(0x262523)
        yan = np.abs(nx[t_]) > 0.6
        ad(t_, 0x4C463A, np.where(yan, 0.42, 0.26) * rmp(N(t_, 7.0, 3, (2, 2, n_)), 0.44, 0.68))
        ad(t_, 0x6A6353, 0.34 * yan * can(r[t_], R * 0.955, 0.006) * rmp(N(t_, 16.0), 0.46, 0.66))
        cls[t_] = K_.EARTH

    # ---- cer dişlisi: dişlerde parlamış açık metal, çanakta kahve kir
    r = np.hypot(z - SPR[0], y - SPR[1])
    i = base & painted & (ax > 0.99) & (ax < 1.42) & (r < 0.30)
    ri = r[i]
    ad(i, 0x4A3F2F, 0.36 * rmp(N(i, 6.0), 0.36, 0.62))
    ad(i, 0x2B251B, 0.45 * rmp(ri, 0.20, 0.11) * rmp(N(i, 8.0, 3, (4, 4, 1)), 0.32, 0.58))
    dis = rmp(ri, 0.212, 0.246)
    ad(i, 0x5A4F3E, 0.45 * dis)
    ad(i, 0xA39A84, 0.62 * dis * np.where(np.abs(nx[i]) < 0.5, 1.0, 0.70 * rmp(N(i, 13.0), 0.42, 0.60)))
    P.GL[i] += 0.18 * dis * (np.abs(nx[i]) < 0.5)

    # ---- palet: koyu kahve çelik; kenar ve pim başlarında açık aşınma, kılavuz dişi yanları parlak, girintide koyu kir; pabuç siyah
    trk = base & steel & renk(TRACK_C)
    i = trk
    xl = np.abs(ax[i] - XC)
    C[i] = L(0x342B22)
    ad(i, 0x4E3E2E, 0.55 * rmp(N(i, 8.0, 3), 0.36, 0.64))
    ad(i, 0x1F1B17, 0.50 * rmp(N(i, 13.0, 3, (3, 1, 2)), 0.48, 0.68))
    ad(i, 0x665A45, (0.16 + 0.20 * (y[i] < 0.20)) * rmp(N(i, 6.0, 3, (7, 7, 1)), 0.44, 0.68))
    ad(i, 0x978B78, 0.55 * rmp(disb[i], 0.30, 0.90) * rmp(N(i, 19.0, 3, (2, 8, 4)), 0.36, 0.58))
    dis = (xl < 0.0175) & (np.abs(nx[i]) > 0.55)
    ad(i, 0x7A7062, 0.26 * dis * rmp(N(i, 12.0, 2, (2, 5, 5)), 0.36, 0.62))
    # pim başı: çevresi açık halka, ortası çukur koyu
    bas = xl > 0.1905
    PT = np.array([(p.x, p.y) for p in H.pins()[0]], f32)
    ii = np.nonzero(i)
    ii = (ii[0][bas], ii[1][bas])
    if len(ii[0]):
        pz, py = z[ii], y[ii]
        d2 = np.full(len(pz), 9.0, f32)
        for k in range(len(PT)):
            d2 = np.minimum(d2, (pz - PT[k, 0]) ** 2 + (py - PT[k, 1]) ** 2)
        rp_ = np.sqrt(d2)
        k1 = np.clip((0.0140 - rp_) / 0.003, 0, 1)[:, None]
        k2 = can(rp_, 0.0205, 0.0030)[:, None] * 0.55
        c_ = C[ii] * (1 - 0.65 * k1)
        C[ii] = c_ * (1 - k2) + L(0x8F8370) * k2
    cls[trk] = K_.EARTH
    P.GL[trk] += 0.10
    i = base & rubber & renk(PAD_C)
    C[i] = L(0x211F1D)
    ad(i, 0x4A4335, 0.36 * rmp(N(i, 7.0), 0.42, 0.68) * (0.55 + 0.45 * (y[i] < 0.10)))
    cls[i] = K_.EARTH

    # ---- palet takımı (sol omuzdaki yedek bakla ve gergiler), kriko, çeki mapası: yağlı koyu kahve çelik, kenarda parlaklık
    i = base & steel & (renk(STEEL_C) | renk(JACK_C) | renk(0x34373A)) & (y > 1.0)
    ad(i, 0x3A342C, 0.50 * rmp(N(i, 16.0, 3), 0.40, 0.66))
    i = base & steel & renk(WORN_C)
    ad(i, 0x4A4740, 0.60 * rmp(N(i, 12.0, 3), 0.36, 0.60))
    ad(i, 0x4E4030, 0.26 * rmp(N(i, 20.0, 3, (4, 4, 4)), 0.52, 0.72))
    i = base & steel & renk(WIRE_C)
    C[i] = L(0x6B6450)
    ad(i, 0x3F382C, 0.50 * rmp(N(i, 14.0, 3), 0.40, 0.66))
    cls[i] = K_.LEATHER
    # çekiç, balta, kürek sapı: koyu, kullanılmış ağaç
    i = cov & (cls == K_.WOOD)
    C[i] = L(WOOD_H)
    ad(i, 0x3A2A1C, 0.50 * rmp(N(i, (22, 22, 5), 3), 0.44, 0.68))

    # ---- panjur ve fan: kanatların üst kenarı aşınmış açık, dibi siyah
    i = base & (np.abs(z - 2.02) < 0.62) & (x > -0.24) & (x < 0.96) & (y > 1.7075) & (y < 1.76) & painted
    r = dd(0.533, 1.850)
    i &= ((r < 0.324) & (r > 0.151)) | ((x > 0.487) & (x < 0.927) & (z > 2.196) & (z < 2.459)) | ((x > -0.164) & (x < 0.122) & (z > 1.894) & (z < 2.106))
    carp(i, 0.62)
    ust = rmp(y[i], 1.716, 1.7245) * (y[i] < 1.7300) + rmp(y[i], 1.742, 1.752) * (y[i] > 1.735)
    ad(i, 0x968D73, 0.48 * ust * rmp(N(i, 12.0), 0.32, 0.56))

    # ---- top: mat koyu fosfat (nötr), sırtta ve kenarda hafif parlama; besleyici koyu çelik
    i = rec & steel
    C[i] = L(0x2B2A28)
    ad(i, 0x3B342C, 0.32 * rmp(N(i, (30, 30, 5), 3), 0.42, 0.66))
    ad(i, 0x1B1A19, 0.40 * rmp(N(i, (22, 22, 7), 3, (3, 3, 3)), 0.50, 0.70))
    ad(i, 0x807C72, 0.50 * rmp(disb[i], 0.35, 0.95))
    cls[i] = K_.LEATHER
    i = pit & (steel | (cls == K_.BRIGHT)) & (np.abs(Y - 2.548) < 0.045) & (ax > 0.05) & (ax < 0.135) & (Z > 0.44) & (Z < 0.78)
    ad(i, 0x1C1E20, 0.72)
    cls[i] = K_.STEEL

    # ---- şerit: kovan ve mermi başına ton farkı, dipte koyu
    i = cov & (cls == K_.BRASS)
    carp(i, 0.74 + 0.44 * N(i, 24.0, 2, (1, 2, 3)))
    ad(i, 0x6E4E22, 0.30 * rmp(N(i, 11.0, 3), 0.50, 0.72))

    # ---- camlar: farda ampul halkası ve parlaklık, periskoplarda koyu cam üstünde hafif toz
    for sx in (1, -1):
        for (cx, cy, cr) in ((1.290, 1.365, 0.066), (1.100, 1.360, 0.056)):
            m = base & (cls == K_.GLASS) & (np.hypot(x - sx * cx, y - cy) < cr + 0.002) & (z > 4.0)
            if not m.any():
                continue
            r = np.hypot(x[m] - sx * cx, y[m] - cy) / cr
            ad(m, 0x8E9088, 0.45)
            ad(m, 0xB0B2AA, 0.55 * can(r, 0.36, 0.07))
            ad(m, 0x2A2A26, 0.55 * rmp(r, 0.74, 1.0))
            ad(m, 0xCDD0C9, 0.65 * np.exp(-(((x[m] - sx * cx) / cr + 0.35) ** 2 + ((y[m] - cy) / cr - 0.42) ** 2) / 0.018))
    m = cov & (cls == K_.GLASS) & renk(PGLASS_C)
    ad(m, 0x59605F, 0.45)
    ad(m, 0x3E4443, 0.45 * rmp(N(m, 7.0, 3), 0.38, 0.66))
    ad(m, 0x9DA5A4, 0.35 * rmp(N(m, (14, 3, 14), 3, (2, 2, 2)), 0.54, 0.74))

    # ---- arka soldaki kriko: krem uyarı etiketi (okunmaz satır izleri)
    m = base & (np.abs(x - 0.9955) < 0.028) & (y > 1.165) & (y < 1.235) & (nz < -0.8) & ~olive
    if m.any():
        ad(m, 0xB9B196, 0.80)
        sat = (np.mod(y[m], 0.011) < 0.0045) & (np.abs(x[m] - 0.9955) < 0.022) & (N(m, 90.0, 2) > 0.42)
        ad(m, 0x3A372E, 0.65 * sat)

    # ---- yağ: dolum kapakları
    for (c, r) in (((-1.194, 1.68, 0.856), 0.13), ((1.165, 1.68, -0.209), 0.12), ((0.896, 1.70, 0.736), 0.09)):
        d = np.sqrt((x - c[0]) ** 2 + (y - c[1]) ** 2 + (z - c[2]) ** 2)
        P.OIL = np.maximum(P.OIL, base * np.clip(1 - d / r, 0, 1) ** 1.5 * 0.45)

    # ---- koşucuya uyum: üst yüzlerdeki solmanın aldığı doygunluk önceden geri verilir; dik yüzlere çektiği uzun yatay açık çizikler (resimlerde
    # yok) o noktaların boya sınıfından çıkarılmasıyla atlanır
    up_ = np.clip((ny - 0.25) / 0.6, 0, 1)
    byl = (cls == K_.PAINT) | (cls == K_.BLACK)
    i = byl & (up_ > 0)
    f_ = (0.14 + 0.26 * fbm(x[i] * 1.7 + 11.3, y[i] * 1.7 + 2.1, z[i] * 1.7 + 7.7, 3)) * up_[i] * WEAR
    lu = (C[i] @ np.array([0.2126, 0.7152, 0.0722], f32))[:, None]
    C[i] = np.clip(lu + (C[i] - lu) * ((1 + 0.3 * f_) / (1 - f_))[:, None], 0, 1)
    i = byl & (up_ < 0.5) & (P.hi > 0.54) & (P.n2 > 0.49)
    j = np.abs(fbm(x[i] * 3 + 9, y[i] * 30, z[i] * 3, 2) - 0.5) < 0.0034
    ii = np.nonzero(i)
    ii = (ii[0][j], ii[1][j])
    cls[ii] = 60
    P.GL[ii] += 0.14
