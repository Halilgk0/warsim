# BTR-152A (1952–1955): BTR-152 zırhlı taşıyıcısı üstünde ZTPU-2 ikiz uçaksavar kulesi, iki 14,5 mm KPV.
# Kaynaklar: Kochnev "Автомобили Советской Армии 1946–1991" (BTR-152A: 1951'de kabul, 1952–1955 seri, 719 araç, 1200 fişek,
# 8,6 t); weaponsystems.net (ZTPU-2: el ile 360° dönüş, −5…+80° yükseliş); KPV ölçüleri (ru.wiki: 2000 mm, namlu 1346 mm, 52,3 kg).
# Biçim: Kubinka fotoğrafları (Commons "BTR-152 (ZPTU-4) at Kubinka pic1": aslında ZTPU-2, brandalı; paris33 2006 önden ve
# arkadan), Kochnev s. 74 (BTR-152E, mürettebatla). Gövde ve yürüyen takım ortak modülde (_btr152.py). Ölçüler, kararlar ve
# tahminler: cikti/btr152a/plan.md, veri/btr152a.md.
import os
import sys
import math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from toplar_kit import *
import _btr152 as H

BOYA = 0x4E5B33        # 4BO koruyucu yeşil (zırhlı araç boyası, tankarchives "Fourth colour": CAMD RF 38-11355-1, yansıtma 0,100–0,130;
                       # 1947'de bileşimi değişti, 1952'ye dek üretildi; 1950'lerin ortasına dek araçlarda; veri/btr152a.md 4. bölüm)
PRIMER = 0x6A3A2A      # demir oksitli kırmızı-kahve astar
DUST = H.DUST_C        # kuru toprak tozu
MUD = H.MUD_C          # kara topraklı çamur
RUST = 0x6B3B1F
WEAR = 1.0
BEVEL = 0.008
SOOT = 0.42
LOD_TRIS = (26000, 4500)

GX = 0.125             # iki KPV'nin ekseni (x = ±0,125)
BY = 0.10              # namlu ekseni muylu ekseninin 0,10 m üstünde
ZMZ = 1.92             # namlu ağzı (muyluya göre; KPV gövdesinin arkası −0,08)
PITCH = (0.0, 2.33, 0.0)
TIP = (GX, BY, ZMZ)
TIPS = [(GX, BY, ZMZ), (-GX, BY, ZMZ)]
ELEV = (-5.0, 80.0)
RECOIL = (0.03, 0.03)  # KPV kısa geri tepme (tahmin)

SPEC = H.Spec()

# Dönen kısım ölçüleri (m, mutlak)
YP0, YP1 = 2.045, 2.085        # döner tabla: altı (gövde üst kenarı 2,022) ve üstü
BX0, BX1 = 0.29, 0.74          # mermi kutuları |x|
BZ0, BZ1 = -0.33, 0.33
BYT = 2.375                    # kutu üstü
XY0, XY1 = 0.235, 0.255        # muylu yanakları |x|
ZH, YHT = -0.50, 2.72          # koruma çemberi (enine) z ve tepe
ZAF, YAF = -0.95, 2.40         # arka direk mafsalı
PS = (-0.235, 2.50, -0.37)     # kolimatör nişangâhın mili (sağda, beşikle aynı açıyla döner)
GUN = 0x2F3234                 # KPV: karartılmış çelik
PAD = 0x3A3628                 # oturak ve arkalık


# ================================================================ sabit kaide (gövdeye bağlı)
def pedestal(g):
    y0 = H.FL
    lathe(g, (0, 0, 0), 'y', [(0.0, y0), (0.27, y0), (0.27, y0 + 0.025), (0.0, y0 + 0.025)], None, PAINT, n=32, closed=True, lvl=0)
    for k in range(12):
        a = 2 * math.pi * (k + 0.5) / 12
        H.nut(g, (0.245 * math.cos(a), y0 + 0.025, 0.245 * math.sin(a)), (0, 1, 0), 0.024)
    lathe(g, (0, 0, 0), 'y', [(0.17, y0 + 0.025), (0.17, y0 + 0.055), (0.145, y0 + 0.10), (0.13, 1.47), (0.15, 1.52), (0.15, 1.555)],
          None, PAINT, n=24, lvl=0)
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2
        with g.at(Ry(a)):
            prism(g, [(0.135, y0 + 0.025), (0.262, y0 + 0.025), (0.262, y0 + 0.05), (0.14, 1.26)], -0.007, 0.007, 'xy', None, PAINT, lvl=1)
    lathe(g, (0, 0, 0), 'y', [(0.0, 1.555), (0.30, 1.555), (0.30, 1.572), (0.0, 1.572)], None, PAINT, n=40, closed=True, lvl=0)
    for k in range(16):
        a = 2 * math.pi * (k + 0.5) / 16
        H.nut(g, (0.28 * math.cos(a), 1.572, 0.28 * math.sin(a)), (0, 1, 0), 0.018, washer=False)
    gear_ring(g, (0, 1.586, 0), 'y', 0.31, 0.028, 90, 0.012, inner=0.255, lvl=0)
    lathe(g, (0, 0, 0), 'y', [(0.0, 1.572), (0.225, 1.572), (0.225, 1.600), (0.0, 1.600)], STEEL_C, STEEL, n=32, closed=True, lvl=1)
    g.oil.append(((0.0, 1.59, 0.0), 0.34))
    # Yedek mermi kutuları (6 × 150 fişek; ikisi kulede): bölme tabanında, sıraların arasında
    for z in (-1.30, -1.80, -2.30):
        for s in (1, -1):
            ammo_box(g, (s * 0.32, H.FL + 0.16, z), (0.26, 0.32, 0.44), s)


def ammo_box(g, c, sz, s):
    """Yedek mermi kutusu: gövde ve kapak tek kapalı gövde (kapak 6 mm içeride, 8 mm yüksek); arka kenarda menteşe, önde iki
    mandal, kapakta tutamak, yanlarda iki kabartma."""
    x, y, z = c
    w, h, d = sz
    yt = y + h / 2
    H.lid_box(g, [(z - d / 2, y - h / 2), (z + d / 2, y - h / 2), (z + d / 2, yt), (z - d / 2, yt)], x - w / 2, x + w / 2,
              [(x - w / 2 + 0.006, x + w / 2 - 0.006, z - d / 2 + 0.006, z + d / 2 - 0.006, yt + 0.008)], lvl=0, bev=0.003)
    cylp(g, (x - s * w / 2, yt - 0.004, z - d / 2 + 0.02), (x - s * w / 2, yt - 0.004, z + d / 2 - 0.02), 0.008, None, PAINT, n=8, lvl=1)
    for zz in (z - d * 0.3, z + d * 0.3):
        box(H.Drop(g, (-s, 0, 0)), (x + s * (w / 2 + 0.006), yt - 0.03, zz), (0.012, 0.05, 0.035), None, PAINT, bev=0.002, lvl=1)
        cyl(g, (x + s * (w / 2 + 0.012), yt - 0.045, zz), 0.008, 0.02, 'z', STEEL_C, STEEL, n=8, lvl=2)
    H.ubar(g, (x, yt + 0.008, z - 0.07), (x, yt + 0.008, z + 0.07), (0, 1, 0), 0.03, r=0.007, pat=H.P_WORN)
    for yy in (y - h * 0.22, y + h * 0.12):
        cylp(g, (x + s * (w / 2 + 0.001), yy, z - d / 2 + 0.03), (x + s * (w / 2 + 0.001), yy, z + d / 2 - 0.03), 0.006, None, PAINT, n=6, lvl=1)


# ================================================================ dönen kısım
def turntable(g):
    # Döner yatak (alt yarısı kaidede) ve gövde (sütun): kaideden döner tablaya
    lathe(g, (0, 0, 0), 'y', [(0.0, 1.600), (0.228, 1.600), (0.228, 1.640), (0.0, 1.640)], None, PAINT, n=36, closed=True, lvl=0)
    for k in range(16):
        a = 2 * math.pi * k / 16
        H.nut(g, (0.205 * math.cos(a), 1.640, 0.205 * math.sin(a)), (0, 1, 0), 0.017, washer=False)
    box(g, (0, (1.640 + YP0) / 2, 0), (0.36, YP0 - 1.640, 0.34), None, PAINT, bev=0.02, lvl=0)
    # arka yüzde cıvatalı bakım kapağı ve künye
    box(H.Drop(g, (0, 0, 1)), (0, 1.85, -0.173), (0.20, 0.22, 0.008), None, PAINT, bev=0.003, lvl=1)
    for xx in (-0.085, 0.085):
        for yy in (1.755, 1.945):
            H.nut(g, (xx, yy, -0.177), (0, 0, -1), 0.016, washer=False)
    tag(g, (0.0, 1.70, -0.171), (0, 0, -1), (0, 1, 0), 0.07, 0.04)
    for s in (1, -1):
        H.ubar(g, (s * 0.181, 1.80, -0.06), (s * 0.181, 1.80, 0.06), (s, 0, 0), 0.03, r=0.008)
    # Döner tabla: cıvatalı sac, köşeleri pahlı
    out = [(-0.70, -0.34), (0.70, -0.34), (0.76, -0.28), (0.76, 0.28), (0.70, 0.34), (-0.70, 0.34), (-0.76, 0.28), (-0.76, -0.28)]
    prism(g, out, YP0, YP1, 'xz', None, PAINT, bev=0.004, lvl=0)
    for xx in (-0.62, -0.40, 0.40, 0.62):
        for zz in (-0.30, 0.30):
            H.nut(g, (xx, YP1, zz), (0, 1, 0), 0.016, washer=False)
    # Arka çerçeve: iki lama ve arka levha (nişancı arada, döner tablanın altında oturur)
    for s in (1, -1):
        boxr(g, s * 0.27, s * 0.33, YP0, YP1, -1.12, -0.34, None, PAINT, bev=0.003, lvl=0)
    boxr(g, -0.33, 0.33, YP0, YP1, -1.12, -0.90, None, PAINT, bev=0.003, lvl=0)
    H.weld(g, [(-0.27, YP1 + 0.002, -0.90), (-0.27, YP1 + 0.002, -0.40)], r=0.005)
    H.weld(g, [(0.27, YP1 + 0.002, -0.90), (0.27, YP1 + 0.002, -0.40)], r=0.005)


def boxes(g):
    """Mermi kutuları (150'şer fişek): döner tablada, top ile birlikte döner, yükselişte yerinde kalır. Ön alt köşe pahlı,
    kapak dış kenardan menteşeli, iç kenarda iki mandal, dış yüzde tutamak ve iki kabartma."""
    prof = [(BZ0, YP1), (0.20, YP1), (BZ1, 2.21), (BZ1, BYT), (BZ0, BYT)]
    for s in (1, -1):
        a0, a1 = (BX0, BX1) if s > 0 else (-BX1, -BX0)
        # gövde, kapak (10 mm) ve kapağın preste çökertilmiş ortası (4 mm) tek kapalı gövde (ayrı ince kapak levhaları orta ve uzak
        # görünüşte çöküp altlarındaki kara yüzü gösteriyordu)
        H.lid_box(g, prof, a0, a1, [(a0 + 0.005, a1 - 0.005, BZ0 + 0.006, BZ1 - 0.006, BYT + 0.010),
                                    (a0 + 0.02, a1 - 0.02, BZ0 + 0.03, BZ1 - 0.03, BYT + 0.014)], lvl=0, bev=0.003)
        xi, xo = s * BX0, s * BX1
        for zz in (-0.22, 0.0, 0.22):
            hinge(g, (xo + s * 0.004, BYT + 0.004, zz), 'z', 0.010, 0.07, knuckles=3, lvl=1)
        for zz in (-0.18, 0.18):
            box(H.Drop(g, (s, 0, 0)), (xi - s * 0.006, BYT - 0.035, zz), (0.012, 0.06, 0.04), None, PAINT, bev=0.002, lvl=1)
            lever(g, (xi - s * 0.014, BYT - 0.05, zz), (xi - s * 0.014, BYT + 0.008, zz), 0.006, knob=None, col=STEEL_C, cls=STEEL, lvl=2)
            H.rust_at((xi - s * 0.012, BYT - 0.07, zz), 0.008, 0.12)
        H.ubar(g, (xo, 2.30, -0.10), (xo, 2.30, 0.10), (s, 0, 0), 0.04, r=0.008, pat=H.P_WORN)
        for yy in (2.16, 2.27):
            cylp(g, (xo + s * 0.002, yy, BZ0 + 0.04), (xo + s * 0.002, yy, BZ1 - 0.04), 0.007, None, PAINT, n=6, lvl=1)
        # ağız (besleme yolu kapağı): iç yüzün üst önünde, kapalı
        box(H.Drop(g, (s, 0, 0)), (xi - s * 0.008, BYT - 0.04, 0.16), (0.016, 0.06, 0.12), None, PAINT, bev=0.004, lvl=1)
        for zz in (0.115, 0.205):
            H.nut(g, (xi - s * 0.016, BYT - 0.04, zz), (-s, 0, 0), 0.012, washer=False)


def yoke(g):
    """Muylu yanakları (döner tablaya kaynaklı), muylu yatakları ve kapakları."""
    for s in (1, -1):
        a0, a1 = (XY0, XY1) if s > 0 else (-XY1, -XY0)
        prism(g, [(-0.20, YP1), (0.20, YP1), (0.07, 2.30), (-0.07, 2.30)], a0, a1, 'zy', None, PAINT, bev=0.004, lvl=0)
        x = s * (XY0 + XY1) / 2
        cyl(g, (x, PITCH[1], 0.0), 0.056, XY1 - XY0 + 0.012, 'x', None, PAINT, n=20, lvl=0, bev=0.004)
        cyl(g, (s * (XY1 + 0.012), PITCH[1], 0.0), 0.042, 0.014, 'x', None, PAINT, n=16, lvl=0, bev=0.003)
        for k in range(4):
            a = math.pi / 4 + k * math.pi / 2
            H.nut(g, (s * (XY1 + 0.019), PITCH[1] + 0.03 * math.sin(a), 0.03 * math.cos(a)), (s, 0, 0), 0.011, washer=False)
        grease(g, (s * (XY1 + 0.006), PITCH[1] + 0.05, -0.03), (s, 0.6, 0))
        for zz in (-0.20, 0.20):
            H.weld(g, [(s * XY0 - s * 0.002, YP1 + 0.002, zz * 0.95), (s * XY0 - s * 0.002, YP1 + 0.002, 0.0)], r=0.004)


def drives(g):
    """Nişancının iki el çarkı: solda dönüş (dişli kutusu, dik mil, sabit dişli çembere pinyon), sağda yükseliş (mil, açılı
    kutu, ortada beşiğin dişli yayına pinyon). Ayak dayanağı, tetik pedalı ve teli."""
    # yükseliş: pinyon (beşikteki yayın altında), yatak levhaları, enine mil, açılı kutu, nişancıya uzanan mil
    gear_ring(g, (0.0, 2.20, -0.075), 'x', 0.024, 0.045, 11, 0.007, inner=0.006, lvl=1)
    for xx in (-0.045, 0.045):
        boxr(g, xx - 0.006, xx + 0.006, YP1, 2.222, -0.11, -0.04, None, PAINT, bev=0.002, lvl=1)
        cyl(g, (xx, 2.20, -0.075), 0.017, 0.016, 'x', None, PAINT, n=12, lvl=1)
    cylp(g, (0.052, 2.20, -0.075), (-0.19, 2.20, -0.075), 0.010, STEEL_C, STEEL, n=8, lvl=1)
    box(g, (-0.205, 2.20, -0.08), (0.03, 0.05, 0.06), None, PAINT, bev=0.006, lvl=0)
    boxr(g, -0.211, -0.199, YP1, 2.175, -0.10, -0.06, None, PAINT, lvl=1)
    cylp(g, (-0.205, 2.20, -0.11), (-0.205, 2.22, -0.43), 0.010, STEEL_C, STEEL, n=8, lvl=1)
    box(g, (-0.205, 2.212, -0.27), (0.026, 0.026, 0.03), STEEL_C, STEEL, lvl=2)
    boxr(g, -0.212, -0.198, YP1, 2.21, -0.375, -0.345, None, PAINT, lvl=1)
    cyl(g, (-0.205, 2.217, -0.36), 0.016, 0.03, 'z', None, PAINT, n=12, lvl=1)
    handwheel(g, (-0.205, 2.22, -0.45), (0, 0, -1), 0.095, spokes=3, lvl=0)
    # dönüş: el çarkı, açılı kutu, dik mil (döner tabladan geçer), altta pinyon kutusu
    handwheel(g, (0.205, 2.22, -0.45), (0, 0, -1), 0.095, spokes=3, lvl=0)
    cylp(g, (0.205, 2.22, -0.43), (0.205, 2.22, -0.32), 0.010, STEEL_C, STEEL, n=8, lvl=1)
    box(g, (0.205, 2.21, -0.29), (0.05, 0.06, 0.06), None, PAINT, bev=0.008, lvl=0)
    cylp(g, (0.205, 2.18, -0.28), (0.205, 1.64, -0.28), 0.012, STEEL_C, STEEL, n=8, lvl=0)
    cyl(g, (0.205, YP1 + 0.008, -0.28), 0.024, 0.016, 'y', None, PAINT, n=12, lvl=1)
    cyl(g, (0.205, YP0 - 0.008, -0.28), 0.024, 0.016, 'y', None, PAINT, n=12, lvl=1)
    box(g, (0.205, 1.62, -0.28), (0.07, 0.045, 0.07), None, PAINT, bev=0.008, lvl=0)
    gear_ring(g, (0.205, 1.586, -0.28), 'y', 0.038, 0.026, 13, 0.008, inner=0.012, lvl=1)
    box(g, (0.19, 1.62, -0.215), (0.03, 0.03, 0.10), None, PAINT, lvl=1)
    # ayak dayanağı ve tetik pedalı: oturağın ön köşelerinden sarkan iki kol, enine ayak çubuğu, önünde pedal; pedal teli
    # sabit kaidenin flanşının dışından dolanıp sütunun arkasından beşiğe çıkar. Ölçüler dönüşte hiçbir yere değmeyecek
    # biçimde (arac_olu.py): 1,555 m'nin altında eksenden en çok ~0,37 m (öndeki kabin oturaklarının arkalığı 0,39 m'ye
    # yaklaşır), flanş ve dişli çember yüksekliğinde (1,55–1,60) en az 0,34 m
    for s in (1, -1):
        tube(g, [(s * 0.20, 1.728, -0.48), (s * 0.155, 1.60, -0.32), (s * 0.15, 1.50, -0.30), (s * 0.15, 1.36, -0.27)], 0.011, None, PAINT, n=8,
             lvl=1)
    cylp(g, (-0.15, 1.36, -0.27), (0.15, 1.36, -0.27), 0.014, None, PAINT, n=8, lvl=1, pat=H.P_WORN)
    lever(g, (0.06, 1.37, -0.26), (0.06, 1.385, -0.225), 0.008, knob=None, col=None, cls=PAINT, lvl=1)
    box(g, (0.06, 1.39, -0.205), (0.07, 0.010, 0.07), None, PAINT, bev=0.002, lvl=1, pat=P_TREAD, M=Rx(0.5))
    tube(g, [(0.06, 1.40, -0.20), (0.07, 1.46, -0.30), (0.07, 1.55, -0.345), (0.07, 1.62, -0.335), (0.06, 1.70, -0.18),
             (-0.10, 1.98, -0.180), (-0.226, 2.08, -0.13), (-0.226, 2.27, -0.06)], 0.005, BLACK_C, BLACK, n=6, lvl=2)


def hoop(g):
    """Enine koruma çemberi (boru, iki bacak arka çerçevede), tepesinden arka direğe kavisli destek, sol kutunun üstüne uzanan
    yatay çubuk; arka direk (A biçimli iki levha, tepede mafsal) ve yedek parça sandığı."""
    r = 0.018
    pts = [(0.30, YP1, ZH), (0.30, 2.60, ZH)]
    for k in range(1, 6):
        a = (math.pi / 2) * k / 6
        pts.append((0.18 + 0.12 * math.cos(a), 2.60 + 0.12 * math.sin(a), ZH))
    pts += [(0.18, YHT, ZH), (-0.18, YHT, ZH)]
    for k in range(1, 6):
        a = (math.pi / 2) * (6 - k) / 6
        pts.append((-0.18 - 0.12 * math.cos(a), 2.60 + 0.12 * math.sin(a), ZH))
    pts += [(-0.30, 2.60, ZH), (-0.30, YP1, ZH)]
    tube(g, pts, r, None, PAINT, n=10, caps=False, lvl=0)
    for s in (1, -1):
        cyl(g, (s * 0.30, YP1 + 0.006, ZH), 0.034, 0.012, 'y', None, PAINT, n=12, lvl=1)
        for dz in (-0.022, 0.022):
            H.nut(g, (s * 0.30 + s * 0.022, YP1 + 0.012, ZH + dz), (0, 1, 0), 0.010, washer=False)
    # arka direk
    for s in (1, -1):
        prism(g, [(-0.98, YP1), (-0.84, YP1), (-0.935, YAF - 0.01), (-0.965, YAF - 0.01)], s * 0.020 - 0.006, s * 0.020 + 0.006, 'zy', None,
              PAINT, bev=0.002, lvl=0)
    cyl(g, (0, YAF, ZAF), 0.030, 0.07, 'x', None, PAINT, n=14, lvl=0)
    cyl(g, (0, YAF, ZAF), 0.011, 0.09, 'x', BRIGHT_C, BRIGHT, n=8, lvl=1)
    boxr(g, -0.034, 0.034, YP1, YP1 + 0.012, -1.00, -0.82, None, PAINT, lvl=1)
    # kavisli destek: çember tepesinden direğin mafsalına (kübik Bezier)
    P0, P1, P2, P3 = Vector((0, YHT, ZH)), Vector((0, 2.77, -0.78)), Vector((0, 2.66, -0.95)), Vector((0, YAF + 0.03, ZAF))
    brace = []
    for k in range(13):
        t = k / 12
        q = P0 * (1 - t) ** 3 + P1 * 3 * t * (1 - t) ** 2 + P2 * 3 * t * t * (1 - t) + P3 * t ** 3
        brace.append(tuple(q))
    tube(g, brace, 0.016, None, PAINT, n=10, caps=True, lvl=0)
    box(g, (0, YHT, ZH), (0.05, 0.05, 0.05), None, PAINT, bev=0.008, lvl=1)
    for s in (1, -1):
        H.nut(g, (s * 0.026, YHT, ZH), (s, 0, 0), 0.012, washer=False)
    cyl(g, (0, YAF + 0.03, ZAF), 0.024, 0.05, 'x', None, PAINT, n=12, lvl=1)
    # yatay çubuk: çemberin sol üst köşesinden öne, ucunda çatal ve kutu kapağına inen ayak
    a45 = math.pi / 4
    c0 = (0.18 + 0.12 * math.cos(a45), 2.60 + 0.12 * math.sin(a45), ZH)
    tube(g, [c0, (c0[0], c0[1] - 0.01, -0.30), (c0[0], c0[1] - 0.025, -0.12)], 0.014, None, PAINT, n=10, lvl=0)
    box(g, (c0[0], c0[1] - 0.025, -0.11), (0.04, 0.04, 0.04), None, PAINT, bev=0.006, lvl=1)
    cyl(g, (c0[0], c0[1] - 0.025, -0.11), 0.008, 0.06, 'x', BRIGHT_C, BRIGHT, n=8, lvl=2)
    tube(g, [(c0[0], c0[1] - 0.04, -0.11), (0.29, 2.52, -0.12), (0.31, BYT + 0.04, -0.13)], 0.012, None, PAINT, n=8, lvl=0)
    cyl(g, (0.31, BYT + 0.018, -0.13), 0.026, 0.008, 'y', None, PAINT, n=12, lvl=1)
    # yedek parça sandığı (arka levhada)
    H.lid_box(H.Drop(g, (0, -1, 0)), [(-1.12, YP1), (-1.00, YP1), (-1.00, 2.295), (-1.12, 2.295)], -0.30, 0.30,
              [(-0.29, 0.29, -1.115, -1.005, 2.305)], lvl=0, bev=0.003)
    for s in (1, -1):
        hinge(g, (s * 0.20, 2.30, -1.118), 'x', 0.008, 0.06, knuckles=3, lvl=2)
        H.ubar(g, (s * 0.30, 2.17, -1.03), (s * 0.30, 2.17, -1.09), (s, 0, 0), 0.025, r=0.006)
    box(g, (0, 2.27, -0.999), (0.04, 0.05, 0.008), STEEL_C, STEEL, lvl=2)


def gunner_seat(g):
    """Nişancı oturağı: arka çerçevenin lamalarından sarkan askılar, minderli oturak ve arkalık (gövdenin içinde, döner
    tablanın altında; nişancının başı tablanın üstünde)."""
    yS = 1.74
    for s in (1, -1):
        for zz in (-0.54, -0.72):
            tube(g, [(s * 0.30, YP0, zz), (s * 0.28, YP0 - 0.06, zz), (s * 0.20, yS - 0.01, zz)], 0.011, None, PAINT, n=8, lvl=0)
    # gövdenin üst kenarının altında kalan her şey eksenden en çok ~0,79 m: bölmenin ön pah levhaları eksene 0,815 m'ye
    # yaklaşır, dönüşte arkalık oraya sürtüyordu (arac_olu.py)
    seat(g, (0, yS, -0.61), yaw=0.0, w=0.36, d=0.30, back=0.0, cushion=True, lvl=0)
    for s in (1, -1):
        cylp(g, (s * 0.20, yS - 0.012, -0.47), (s * 0.20, yS - 0.012, -0.75), 0.010, None, PAINT, n=6, lvl=1)
        cylp(g, (s * 0.12, yS, -0.72), (s * 0.12, 2.12, -0.75), 0.012, None, PAINT, n=8, lvl=1)
    box(g, (0, 1.99, -0.745), (0.30, 0.24, 0.05), PAD, LEATHER, bev=0.018, lvl=0, M=Rx(0.08))


def cradle(g):
    """Beşik (muylu borusu, iki KPV'yi taşıyan tabla ve kenarlar, aralarında uzun orta kiriş, arkasında yükseliş yayı,
    önde iki gömleği bağlayan kelepçe) ve iki KPV gövdesi, delikli namlu gömlekleri, taşıma kulpları."""
    cyl(g, (0, 0, 0), 0.034, 2 * XY1 + 0.03, 'x', None, PAINT, n=16, lvl=0)
    boxr(g, -0.19, 0.19, 0.022, 0.032, -0.06, 0.50, None, PAINT, bev=0.002, lvl=0)
    for s in (1, -1):
        boxr(g, s * 0.181, s * 0.191, 0.032, 0.10, 0.0, 0.48, None, PAINT, bev=0.002, lvl=0)
        for zz in (0.08, 0.40):
            H.nut(g, (s * 0.191, 0.07, zz), (s, 0, 0), 0.014, washer=False)
    prism(g, [(-0.06, 0.032), (0.88, 0.032), (0.88, 0.14), (0.60, 0.152), (-0.06, 0.11)], -0.022, 0.022, 'zy', None, PAINT, bev=0.003, lvl=0)
    gear_sector(g, (0, 0, 0), 'x', 0.135, 0.04, math.radians(-70), math.radians(25), 16, 0.008, web=0.045, lvl=0)
    # ön kelepçe: iki halka ve köprü
    for s in (1, -1):
        lathe(g, (s * GX, BY, 0.86), 'z', [(0.044, -0.03), (0.052, -0.03), (0.052, 0.03), (0.044, 0.03)], None, PAINT, n=18, closed=True, lvl=0)
        H.nut(g, (s * GX, BY + 0.052, 0.86), (0, 1, 0), 0.014, washer=False)
    boxr(g, -0.085, 0.085, 0.07, 0.13, 0.835, 0.885, None, PAINT, bev=0.004, lvl=0)
    for s in (1, -1):
        kpv(g, s * GX, s)


def kpv(g, x, s):
    """KPV gövdesi (muyluya göre): kutu gövde, üst besleme kapağı, arka levhada tampon, yanlarda perçin, dış yanda besleme
    yuvası (kapalı) ve kurma kolu; önde delikli gömlek, burç, taşıma kulpu."""
    y0, y1, z0, z1 = 0.032, 0.168, -0.08, 0.56
    # gövde ve üst kapak tek kapalı gövde (kapağın altındaki gizli yüz kara pişiyordu; alt yüz yükselişte önden görünür, kalır)
    H.lid_box(g, [(z0, y0), (z1, y0), (z1, y1), (z0, y1)], x - 0.055, x + 0.055,
              [(x - 0.050, x + 0.050, 0.02, 0.42, y1 + 0.010)], GUN, STEEL, lvl=0, bev=0.004)
    cyl(g, (x, y1 + 0.005, 0.43), 0.007, 0.09, 'x', GUN, STEEL, n=8, lvl=1)
    box(g, (x, y1 + 0.006, 0.025), (0.05, 0.016, 0.02), GUN, STEEL, bev=0.003, lvl=1)
    cyl(g, (x, BY, z0 - 0.018), 0.032, 0.036, 'z', GUN, STEEL, n=14, lvl=0, bev=0.004)
    cyl(g, (x, BY, z0 - 0.04), 0.02, 0.012, 'z', GUN, STEEL, n=10, lvl=1)
    xo = x + s * 0.055
    boxr(H.Drop(g, (-s, 0, 0)), min(xo, xo + s * 0.006), max(xo, xo + s * 0.006), 0.06, 0.15, 0.12, 0.32, GUN, STEEL, bev=0.002, lvl=1)
    boxr(g, min(xo, xo + s * 0.008), max(xo, xo + s * 0.008), 0.095, 0.115, 0.16, 0.28, 0x1C1D1E, STEEL, lvl=2)
    lever(g, (xo + s * 0.008, 0.08, 0.42), (xo + s * 0.03, 0.06, 0.36), 0.006, knob=0.011, col=GUN, cls=STEEL, lvl=1, knob_col=GUN)
    for zz in (-0.04, 0.06, 0.36, 0.50):
        for yy in (0.05, 0.15):
            H.rv(g, (xo, yy, zz), (s, 0, 0), 0.006, GUN, STEEL, lvl=2)
            H.rv(g, (x - s * 0.055, yy, zz), (-s, 0, 0), 0.006, GUN, STEEL, lvl=2)
    # delikli gömlek, arka bilezik, ön burç, taşıma kulpu
    cyl(g, (x, BY, 0.74), 0.042, 0.36, 'z', GUN, STEEL, n=18, pat=P_PERF, lvl=0)
    cyl(g, (x, BY, 0.57), 0.047, 0.03, 'z', GUN, STEEL, n=18, lvl=0, bev=0.003)
    cyl(g, (x, BY, 0.94), 0.034, 0.04, 'z', GUN, STEEL, n=16, lvl=0)
    H.ubar(g, (x, BY + 0.040, 0.62), (x, BY + 0.040, 0.80), (0, 1, 0), 0.055, r=0.009, col=GUN, cls=STEEL, pat=H.P_WORN)


def barrels(g):
    for s in (1, -1):
        x = s * GX
        cylp(g, (x, BY, 0.90), (x, BY, 1.80), 0.0265, GUN, STEEL, n=16, r2=0.024, lvl=0)
        lathe(g, (x, BY, 1.80), 'z', [(0.0235, 0.0), (0.029, 0.018), (0.0355, 0.11), (0.033, 0.12), (0.019, 0.12), (0.017, 0.10), (0.0, 0.10)],
              GUN, STEEL, n=16, lvl=0)
        for k in range(6):
            a = 2 * math.pi * k / 6
            box(g, (x + 0.033 * math.cos(a), BY + 0.033 * math.sin(a), 1.875), (0.004, 0.004, 0.05), 0x141414, BLACK, M=Rz(a), lvl=2)


def sight(g):
    """Kolimatör nişangâh (ZTPU-2'ninki belgelenmedi; çekili ZPU-2'deki ПУ / К-10Т gibi kutu biçimli, ölçüleri tahmin): sağ arka
    direkte, beşikle aynı açıyla dönen kutu; önde cam pencere, arkada lastik göz kapağı, üstte eğik yansıtıcı cam."""
    sp = g.parallel(PS)
    with g.part('yaw'):
        tube(g, [(-0.30, YP1, -0.41), (-0.30, 2.30, -0.40), (-0.288, 2.46, -0.375)], 0.016, None, PAINT, n=10, lvl=0)
        box(g, (-0.30, YP1 + 0.006, -0.41), (0.06, 0.012, 0.06), None, PAINT, lvl=1)
        boxr(g, -0.292, -0.280, 2.44, 2.53, -0.40, -0.34, None, PAINT, bev=0.003, lvl=0)
        cyl(g, (-0.275, PS[1], PS[2]), 0.02, 0.012, 'x', None, PAINT, n=12, lvl=1)
    with g.part(sp):
        x, y, z = PS
        box(g, (x, y, z), (0.07, 0.085, 0.17), None, PAINT, bev=0.008, lvl=0)
        cyl(g, (-0.263, y, z), 0.012, 0.02, 'x', STEEL_C, STEEL, n=8, lvl=1)
        box(H.Drop(g, (0, 0, -1)), (x, y + 0.004, z + 0.0855), (0.05, 0.05, 0.003), GLASS_C, GLASS, lvl=0)
        lathe(g, (x, y + 0.01, z - 0.085), (0, 0, -1), [(0.016, 0.0), (0.02, 0.012), (0.024, 0.03), (0.02, 0.032), (0.012, 0.01), (0.0, 0.008)],
              RUBBER_C, RUBBER, n=12, lvl=1)
        with g.at(Tr(x, y + 0.0425, z + 0.02) @ Rx(-0.6)):
            box(g, (0, 0.03, 0), (0.06, 0.06, 0.003), 0x6A7A70, GLASS, lvl=1)
            box(g, (0, 0.0, 0.0), (0.066, 0.008, 0.01), None, PAINT, lvl=1)
        tag(g, (x - 0.0355, y, z), (-1, 0, 0), (0, 1, 0), 0.05, 0.03, lvl=2)


def build(g):
    with g.part('base'):
        H.vehicle(g, SPEC)
        pedestal(g)
    with g.part('yaw'):
        turntable(g)
        boxes(g)
        yoke(g)
        drives(g)
        hoop(g)
        gunner_seat(g)
    sight(g)
    with g.part('pitch'):
        cradle(g)
    with g.part('recoil'):
        barrels(g)


def paint(P):
    H.paint_common(P, SPEC, TIPS, wear=WEAR)
