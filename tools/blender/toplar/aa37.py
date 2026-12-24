# 3,7 cm Flak 36 (Rheinmetall-Borsig, 1936) üçgen zemin platformunda, Sd.Ah. 52 römorku çıkarılmış, ateş duruşunda (2026-12-23
# baştan kurulum). Düzen dönem ve müze fotoğraflarından (S/hava/ref/aa37: 01-03 Flak 37 ayrıntıları, 04 1940 dönem fotoğrafı, ek4
# Flak 36 dönem fotoğrafı ve AlMagnus incelemesi, 07-09 Romanya Md. 1939) ve S/hava/veri/mevcut_aa37.md'den; ölçüler ve tahminler
# S/hava/cikti/aa37/plan.md ve RAPOR.md.
#   - Zemin platformu (base): kaynaklı kutu kirişli üçgen çerçeve (Flakvierling 38 ile aynı: TM E9-228 şekil 4), üç dökme köşe
#     yuvasında vidalı kriko (kaburgalı yuvarlak tabla, parlak vida, T kol), ortada dönüş halkası taşıyan yuvarlak levha, uçta
#     römork çatalı ve kılavuz pimi, arka kenarda U kulak, uzun kirişlerde kaldırma gözleri ve lastik yastıklar, sağ kirişte su
#     terazisi, yedek parça kutusu ve kilit çubuğu.
#   - Dönen kısım (yaw): halka, güverte, iki yan levha (muylu yatakları yükseltilmiş), sağda nişancı düzeni (eğik sütun, alt dişli
#     kutusu, iki el çarkı ve aralarında dişli kutusu, nişangâh davulu, esnek mil, iki eğik zırh levhası, nişancı oturağı, ayak
#     dayanağı ve tetik pedalı, halkalı anahtar), solda doldurucunun oturağı ve katlanır ızgara basamak, sol arka oturak ve eğik
#     çubuktaki kadran kutusu, önde denge silindirlerinin çatalları.
#   - Beşik (pitch): oluk, muylular, denge kolları, ön kılavuz kelepçesi (pim ve zincir), geri tepme silindiri, solda besleme
#     tablası ve 6'lık şarjör, kovan oluğu, yükseliş dişli yayı.
#   - Geri tepen kısım (recoil): kovan (yuvarlak sırtlı, yan kızaklar, besleme kutusu, tırtıllı kurma topuzu), namlu ceketi (Flak
#     36'nın yarıklı bandı), çift bilezik ve geri tepme köprüsü, namlu, konik alev gizleyici.
#   - Nişangâh kolu (lp0): davulun ekseninde beşikle aynı açıyla döner; S kol ve Flakvisier 33 tipi başlık.
#   - Bağlantılar: iki yaylı denge silindiri (önde güverte köşesinde, arkada muylunun altındaki kolda; çekme tipi).
# Ölçek: muylu yerden 1,118 m (Catalog of Enemy Ordnance 44 in), parça boyu alev gizleyiciyle 3,27 m (TTT 39). Namlu ekseni muylunun
# 0,20 m üstünde, alev gizleyicinin ön yüzü muylunun 2,91 m önünde.
import math
import os
import random
import sys
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _aa3790 import *  # noqa: E402,F401,F403

BOYA = 0x4A4F51        # RAL 7021 Dunkelgrau (A.H.M. 1940 Nr. 864, 31.7.1940'tan; structures.ts GUN_PAINT 'ger')
PRIMER = 0x5C3A2E      # RAL 8012 kırmızı-kahve astar
WEAR = 0.85
DUST = 0x857D6D        # Orta Avrupa lös toprağının gri-kahve tozu
MUD = 0x55493A
RUST = 0x6B3B1F
PITCH = (0.0, 1.12, 0.0)
TIP = (0.0, 0.20, 2.91)
TIPS = [TIP]
ELEV = (-8.0, 85.0)    # TTT 39 yükseliş cetveli, de.wiki
RECOIL = (0.195, 0.195)  # Romanya Md. 1939 (ro.wiki): 195 mm, her yükselişte aynı (geri tepmeli otomatik)
BEVEL = 0.006
SOOT = 0.30
LOD_TRIS = (17000, 3000)

TY, TZ = PITCH[1], PITCH[2]
set_T(TY, TZ)
BY = 0.20                          # namlu ekseni (muyluya göre)
DY0, DY1 = 0.44, 0.465             # güverte altı ve üstü
WX0, WX1 = 0.200, 0.212            # yan levhaların iç ve dış yüzü (|x|)
PS = (-0.475, 1.50, -0.95)         # nişangâh davulu (paralel kolun ekseni)
SX = 0.285                         # denge silindirlerinin x'i
SA_Y, SA_Z = 0.575, 0.93           # denge silindirinin ön ucu (güverte köşesindeki çatal)
XR = -0.155                        # yükseliş dişli yayının x'i (sağda, oluğun yanında)
D = 0x2E3134                       # koyu çelik (mekanizma)
AMMO_C = 0x55594C                  # sac mermi sandığı (koyu feldgrau)
PROJ_C = 0x9A8A3E                  # Sprgr. 18 sarı boyalı mermi (tahmin)
FUZE_C = 0xB8B2A4
GERI = float(os.environ.get('AA37_GERI', '0') or 0.0)   # yalnız sıkışma denetimi çekimleri için (geri tepmiş duruş)
rnd = random.Random(3736)

PADS = {'A': (0.0, 1.60), 'L': (1.015, -0.65), 'R': (-1.015, -0.65)}
BH0, BH1 = 0.24, 0.37              # platform kirişlerinin altı ve üstü
DECK = fillet_poly([(0.33, 1.02), (0.47, 0.40), (0.52, -0.30), (0.44, -0.82), (-0.44, -0.82), (-0.52, -0.30), (-0.47, 0.40),
                    (-0.33, 1.02)], 0.06)
WEAR_SRC = []                      # el değen yerler: (nokta, yarıçap)
RUST_SRC = []                      # pas akıntısı: (nokta, en, boy)


def V3(*a):
    return Vector(a)


# ================================================================ fişek, kovan, şarjör
CASE_PROF = [(0.0, 0.0), (0.0248, 0.0), (0.0248, 0.006), (0.0232, 0.009), (0.0240, 0.014), (0.0236, 0.215), (0.0202, 0.235),
             (0.0198, 0.263)]


def round37(g, p, d, n=8, lvl=None, band=True):
    """37x263B fişeği (Sprgr. Patr. 18): kovan dibi p'de, d ileri. Toplam boy 0,368 m (kovan 0,263)."""
    M, _ = look(p, Vector(p) + Vector(d))
    with g.at(M):
        lathe(g, (0, 0, 0), 'z', CASE_PROF + [(0.0185, 0.263), (0.0, 0.263)], BRASS_C, BRASS, n=n, lvl=lvl)
        lathe(g, (0, 0, 0), 'z', [(0.0, 0.262), (0.0186, 0.262), (0.0186, 0.292), (0.0181, 0.302), (0.0166, 0.313), (0.0141, 0.323),
                                  (0.0112, 0.332), (0.0, 0.332)], PROJ_C, PAINT, n=n, lvl=lvl)
        lathe(g, (0, 0, 0), 'z', [(0.0, 0.331), (0.0110, 0.331), (0.0087, 0.344), (0.0058, 0.357), (0.0030, 0.365), (0.0, 0.368)],
              FUZE_C, BRIGHT, n=max(6, n - 2), lvl=lvl)
        if band:
            cyl(g, (0, 0, 0.2715), 0.0192, 0.008, 'z', COPPER_C, COPPER, n=n, lvl=max(1, lvl or 0), caps=False)


def case37(g, M, lvl=2):
    """Boş kovan (pirinç, ağzı açık): yerel z boyunca, dip z=0'da."""
    with g.at(M):
        lathe(g, (0, 0, 0), 'z', CASE_PROF + [(0.0183, 0.263), (0.0183, 0.25), (0.0, 0.25)], BRASS_C, BRASS, n=6, lvl=lvl)


def clip6(g, M, n=8, lvl=None, strip_lvl=1):
    """6'lık şarjör (Ladestreifen): fişekler yerel z boyunca yan yana (x aralığı 0,052), dipleri z=0'da, eksenleri y=0'da; dipte
    çelik şerit ve gövdenin ortasında yaylı kuşak."""
    with g.at(M):
        for k in range(6):
            round37(g, (-0.13 + 0.052 * k, 0.0, 0.0), (0, 0, 1), n=n, lvl=lvl)
        with g.lvl(strip_lvl):
            box(g, (0.0, 0.0, -0.004), (0.322, 0.050, 0.008), D, STEEL, bev=0.002)
            for sy in (-1, 1):
                box(g, (0.0, sy * 0.0262, 0.030), (0.322, 0.004, 0.044), D, STEEL, bev=0.001)
                box(g, (0.0, sy * 0.0252, 0.120), (0.322, 0.003, 0.016), D, STEEL)


# ================================================================ zemin platformu (base)
def pad_xz(k):
    return Vector((PADS[k][0], 0.0, PADS[k][1]))


def beam_dir(a, b):
    pa, pb = pad_xz(a), pad_xz(b)
    return pa, pb, (pb - pa).normalized()


def platform(g):
    yc, hh = (BH0 + BH1) / 2, BH1 - BH0
    for (a, b) in (('R', 'L'), ('L', 'A'), ('A', 'R')):
        pa, pb, d = beam_dir(a, b)
        p0, p1 = pa + d * 0.05, pb - d * 0.05
        beam(g, (p0.x, yc, p0.z), (p1.x, yc, p1.z), 0.12, hh, bev=0.008)
    # İçteki üçgen örtü levhası (kirişlerin üstüyle aynı düzlemde)
    c = Vector((0.0, 0.0, 0.006))
    tri = []
    for k in ('A', 'L', 'R'):
        p = pad_xz(k)
        q = c + (p - c) * 0.9085
        tri.append((q.x, q.z))
    prism(Split(g), tri, BH1 - 0.016, BH1, 'xz', bev=0.003)
    # Döner tablanın oturduğu yuvarlak levha (dış halkası görünür) ve cıvataları
    lathe_arcs(g, (0, 0, 0), 'y', [(0.590, 0.385), (0.628, 0.385), (0.635, 0.380), (0.636, BH1 - 0.002), (0.62, BH1 - 0.004)], n=64, k=8)
    bolt_ring(g, (0, 0.385, 0), 'y', 0.6145, 24, 0.017, a0=0.1)
    for k in range(4):
        a = 2 * math.pi * k / 4 + 0.6
        g.oil.append(((0.61 * math.sin(a), 0.39, 0.61 * math.cos(a)), 0.06))
    for k in ('A', 'L', 'R'):
        corner(g, k)
    rear_tongue(g)
    apex_fitting(g)
    for (a, b, s) in (('L', 'A', 1), ('R', 'A', -1)):
        long_beam_fittings(g, a, b, s)
    spirit_level(g)
    trail_box(g)


def corner(g, k):
    """Dökme köşe yuvası, vidalı kriko (kaburgalı tabla, parlak vida) ve T kol."""
    p = pad_xz(k)
    x, z = p.x, p.z
    lathe_arcs(g, (x, 0, z), 'y', [(0.032, 0.205), (0.088, 0.205), (0.097, 0.215), (0.100, 0.235), (0.100, 0.365), (0.096, 0.382),
                                   (0.074, 0.388), (0.068, 0.392), (0.068, 0.398), (0.0, 0.398)], n=32, k=4)
    # Kirişlerin yuvaya kaynaklı köşe dolgusu (üstte üçgen kulak)
    bolt_ring(g, (x, 0.388, z), 'y', 0.083, 6, 0.015, a0=0.3)
    # Kriko tablası (yerde) ve kaburgaları
    lathe_arcs(g, (x, 0, z), 'y', [(0.0, 0.060), (0.046, 0.060), (0.053, 0.044), (0.108, 0.028), (0.124, 0.016), (0.129, 0.005),
                                   (0.124, 0.0)], n=32, k=4)
    for j in range(6):
        a = 2 * math.pi * j / 6 + 0.3
        ca, sa = math.cos(a), math.sin(a)
        wedge(g, (x + ca * 0.035, z + sa * 0.035), (x + ca * 0.115, z + sa * 0.115), 0.011, 0.05, 0.088, 0.014, 0.03, drop=True)
    cyl(g, (x, 0.075, z), 0.040, 0.03, 'y', n=16)
    cyl(g, (x, 0.148, z), 0.028, 0.12, 'y', BRIGHT_C, BRIGHT, n=12, pat=P_THREAD)
    kit_hexnut(Drop(g, (0, 1, 0)), (x, 0.205, z), (0, -1, 0), 0.05, h=0.022, col=None, cls=PAINT, washer=False, lvl=0)
    # T kol: göbek ve kol (arka köşelerde teğet: tablanın etrafında dönen basamağa yaklaşmasın)
    cyl(g, (x, 0.405, z), 0.028, 0.016, 'y', D, STEEL, n=12, lvl=1)
    t = Vector((-z, 0.0, x)).normalized() if k != 'A' else Vector((1.0, 0.0, 0.0))
    with g.lvl(1):
        cylp(g, (x - t.x * 0.11, 0.405, z - t.z * 0.11), (x + t.x * 0.11, 0.405, z + t.z * 0.11), 0.010, D, STEEL, n=8)
        for s in (-1, 1):
            sphere(g, (x + s * t.x * 0.115, 0.405, z + s * t.z * 0.115), 0.016, D, STEEL, n=8, m=4)
    g.oil.append(((x, 0.17, z), 0.06))
    RUST_SRC.append(((x, 0.20, z), 0.05, 0.12))


def rear_tongue(g):
    """Arka kenarın ortasında U kulak (kaldırma ve taşıma)."""
    z0 = PADS['L'][1] - 0.06
    for s in (-1, 1):
        box(Drop(g, (0, 0, 1)), (s * 0.10, 0.305, z0 - 0.03), (0.05, 0.07, 0.06), bev=0.006)
    tube_segs(g, bend([(-0.10, 0.305, z0 - 0.05), (-0.10, 0.305, z0 - 0.17), (0.10, 0.305, z0 - 0.17), (0.10, 0.305, z0 - 0.05)], 0.05),
              0.022, cls=PAINT, n=10)
    with g.lvl(1):
        for s in (-1, 1):
            bolt_line(g, (s * 0.085, 0.33, z0 - 0.0), (s * 0.115, 0.33, z0 - 0.0), 2, (0, 0, -1), 0.014)


def apex_fitting(g):
    """Uçta römork çatalı: iki diş, aradaki kılavuz pimi, üstte taşıma pimi ve kilit kolu."""
    z0 = PADS['A'][1]
    box(Drop(g, (0, 0, -1)), (0.0, 0.31, z0 + 0.125), (0.15, 0.11, 0.05), bev=0.01)
    for s in (-1, 1):
        hexa(g, [(s * 0.035, 0.27, z0 + 0.15), (s * 0.075, 0.27, z0 + 0.15), (s * 0.075, 0.35, z0 + 0.15), (s * 0.035, 0.35, z0 + 0.15),
                 (s * 0.040, 0.285, z0 + 0.32), (s * 0.068, 0.285, z0 + 0.32), (s * 0.068, 0.335, z0 + 0.32), (s * 0.040, 0.335, z0 + 0.32)],
             bev=0.006)
    cyl(g, (0.0, 0.31, z0 + 0.28), 0.019, 0.17, 'x', BRIGHT_C, BRIGHT, n=12)
    with g.lvl(1):
        for s in (-1, 1):
            cyl(g, (s * 0.083, 0.31, z0 + 0.28), 0.024, 0.012, 'x', D, STEEL, n=12)
        # Taşıma pimi (dik) ve kilit kolu
        cyl(g, (0.0, 0.392, z0 + 0.10), 0.026, 0.05, 'y', D, STEEL, n=12, bev=0.004)
        lever(g, (0.0, 0.41, z0 + 0.10), (0.12, 0.415, z0 + 0.16), 0.009, knob=0.017)
        pin_chain(g, (0.075, 0.32, z0 + 0.125), (1, 0, 0), L=0.06, r=0.007, chain=0.10)
    g.oil.append(((0.0, 0.31, z0 + 0.28), 0.06))


def along(a, b, t, off=0.0, y=0.0):
    pa, pb, d = beam_dir(a, b)
    n_ = Vector((-d.z, 0.0, d.x))
    q = pa + (pb - pa) * t
    if n_.dot(q) < 0:
        n_ = -n_
    return Vector((q.x + n_.x * off, y, q.z + n_.z * off)), d, n_


def long_beam_fittings(g, a, b, s):
    """Uzun kirişte: dış yüzde kaldırma gözü, üstte iki lastik yastık."""
    q, d, n_ = along(a, b, 0.45, 0.06, 0.30)
    with g.at(basis(q, n_, (0, 1, 0))):
        box(Drop(g, (0, 0, -1)), (0, 0, 0.007), (0.10, 0.085, 0.014), bev=0.003)
        with g.lvl(1):
            box(g, (0, 0.0, 0.035), (0.03, 0.04, 0.045), bev=0.004)
            torus(g, (0, -0.02, 0.07), 'x', 0.028, 0.008, D, STEEL, n=14, m=6)
            for sx in (-1, 1):
                hexnut(g, (sx * 0.038, 0.025, 0.014), (0, 0, 1), 0.014, washer=False)
    for t in (0.22, 0.70):
        q, d, n_ = along(a, b, t, 0.0, BH1)
        with g.at(Tr(q.x, BH1, q.z) @ frame(d)):
            box(Drop(g, (0, -1, 0)), (0, 0.009, 0), (0.09, 0.018, 0.13), RUBBER_C, RUBBER, bev=0.004)


def spirit_level(g):
    """Sağ kirişte yuvarlak su terazisi, menteşeli kapağı kapalı (TTT 39)."""
    q, d, n_ = along('R', 'A', 0.30, 0.0, BH1)
    x, z = q.x, q.z
    lathe(g, (x, BH1, z), 'y', [(0.0, 0.0), (0.042, 0.0), (0.045, 0.006), (0.045, 0.024), (0.040, 0.028), (0.0, 0.028)], D, STEEL, n=18)
    with g.lvl(1):
        lathe(g, (x, BH1, z), 'y', [(0.0, 0.028), (0.044, 0.028), (0.046, 0.032), (0.044, 0.036), (0.030, 0.038), (0.0, 0.0385)],
              D, STEEL, n=18)
        hinge(g, (x + n_.x * 0.047, BH1 + 0.031, z + n_.z * 0.047), d, 0.005, 0.03, knuckles=2, col=D, cls=STEEL)
        box(g, (x - n_.x * 0.05, BH1 + 0.03, z - n_.z * 0.05), (0.012, 0.012, 0.012), D, STEEL)


def trail_box(g):
    """Sağ kirişin uç tarafında yedek parça kutusu (dönem fotoğrafı 04): kiriş boyunca, menteşeli kapak, asma kilit kulağı."""
    q, d, n_ = along('R', 'A', 0.88, 0.03, BH1)
    L, W, H = 0.36, 0.18, 0.125
    with g.at(Tr(q.x, BH1, q.z) @ frame(d)):
        # yerel: z kiriş boyunca, +x içe (topa) doğru; kutu kirişin dış kenarından taşar (alt yüzü görünür)
        box(Split(Drop(g, (0, 1, 0))), (0, (H - 0.012) / 2, 0), (W, H - 0.012, L), bev=0.006)
        box(Split(g), (0, H - 0.006, 0), (W + 0.012, 0.012, L + 0.012), bev=0.003)
        with g.lvl(1):
            for sz in (-1, 1):
                box(g, (0, H * 0.45, sz * (L / 2 + 0.004)), (W * 0.6, 0.03, 0.008))
            hinge(g, (-W / 2 - 0.006, H - 0.004, 0), (0, 0, 1), 0.006, L - 0.08, knuckles=3)
            box(g, (W / 2 + 0.006, H - 0.03, 0), (0.008, 0.04, 0.03), D, STEEL)
            torus(g, (W / 2 + 0.014, H - 0.05, 0), 'z', 0.010, 0.0025, D, STEEL, n=10, m=4, lvl=2)
        # Şablon yazı yok: kutuların üstündeki yazıyı gösteren kaynak bulunamadı
    RUST_SRC.append(((q.x, BH1 + H - 0.02, q.z), 0.08, 0.10))


def lock_rod(g):
    """Sağ kirişin arka ucunda iki kulakta yatan kilit çubuğu (ref 01)."""
    q0, d, n_ = along('R', 'A', 0.07, 0.0, BH1)
    q1, _, _ = along('R', 'A', 0.17, 0.0, BH1)
    for q in (q0, q1):
        box(Drop(g, (0, -1, 0)), (q.x, BH1 + 0.012, q.z), (0.03, 0.024, 0.03), M=Ry(math.atan2(d.x, d.z)), bev=0.003)
    with g.lvl(1):
        cylp(g, (q0.x - d.x * 0.03, BH1 + 0.018, q0.z - d.z * 0.03), (q1.x + d.x * 0.05, BH1 + 0.018, q1.z + d.z * 0.05), 0.011, D, STEEL, n=8)
        sphere(g, (q1.x + d.x * 0.06, BH1 + 0.018, q1.z + d.z * 0.06), 0.016, D, STEEL, n=8, m=4)


# ================================================================ yerdekiler (base)
def ammo_box(g, c, ry, open_):
    """Sac mermi sandığı (iki şarjörlük; tahmini ölçü): uzun kenar yerel z (fişek boyu), kapak menteşesi -x kenarında."""
    L, W, H = 0.42, 0.34, 0.15
    with g.at(Tr(c[0], 0, c[1]) @ Ry(ry)):
        if open_:
            open_box(g, -W / 2, W / 2, 0.0, H, -L / 2, L / 2, 0.004, AMMO_C, PAINT)
            with g.at(Tr(-W / 2, H, 0) @ Rz(math.radians(115))):
                box(Split(g), (W / 2, 0.006, 0), (W + 0.012, 0.012, L + 0.01), AMMO_C, PAINT, bev=0.003)
            for k in range(2):
                clip6(g, Tr(0.0, 0.03 + 0.052 * k, -0.184), n=6, lvl=1, strip_lvl=2)
        else:
            box(Drop(g, (0, -1, 0), (0, 1, 0)), (0, H / 2, 0), (W, H, L), AMMO_C, PAINT, bev=0.006)
            box(Split(g), (0, H + 0.006, 0), (W + 0.012, 0.012, L + 0.012), AMMO_C, PAINT, bev=0.003)
            with g.lvl(1):
                box(g, (W / 2 + 0.007, H - 0.01, 0), (0.012, 0.03, 0.05), D, STEEL)
        with g.lvl(1):
            for sz in (-1, 1):
                tube_segs(g, [(-0.06, H * 0.7, sz * L / 2), (-0.05, H * 0.62, sz * (L / 2 + 0.028)), (0.05, H * 0.62, sz * (L / 2 + 0.028)),
                              (0.06, H * 0.7, sz * L / 2)], 0.006, D, STEEL, n=6)
            hinge(g, (-W / 2 - 0.004, H, 0), 'z', 0.006, L - 0.08, knuckles=3, col=AMMO_C)


def clip_stack(g, x, z, ry, layers):
    """Doldurucunun yanında üst üste dizilmiş 6'lık şarjörler (ek4 dönem fotoğrafı): katlar şeritleriyle birbirine oturur."""
    for k in range(layers):
        j = (-1) ** k
        M = Tr(x + 0.006 * j, 0.0248 + 0.0565 * k, z - 0.008 * j) @ Ry(ry + math.radians(2.5 * j)) @ Tr(0, 0, -0.184)
        clip6(g, M, n=6 if k == layers - 1 else 5, lvl=1, strip_lvl=2)


def ground(g):
    clip_stack(g, 1.22, -1.10, math.radians(-14), 4)
    ammo_box(g, (1.80, -1.30), math.radians(28), False)
    ammo_box(g, (2.30, -0.45), math.radians(-62), True)
    clip6(g, Tr(1.75, 0.0248, 0.75) @ Ry(math.radians(22)), n=6, lvl=1, strip_lvl=2)
    clip6(g, Tr(2.05, 0.0248, 1.25) @ Ry(math.radians(38)), n=6, lvl=1, strip_lvl=2)
    # Boş kovanlar: kovan oluğu beşiğin altından aşağı atar, platformdan yuvarlanıp arkada ve sağ arkada birikir
    # (mermi sandıkları sol arkada); birbirine değmesinler diye merkezler arası en az 0,29 m
    got = []
    while len(got) < 13:
        a = rnd.uniform(2.55, 4.40)
        r = rnd.uniform(1.45, 2.40)
        x, z = r * math.sin(a), r * math.cos(a)
        if all((x - u) ** 2 + (z - v) ** 2 > 0.29 ** 2 for (u, v) in got):
            got.append((x, z))
            case37(g, Tr(x, 0.0241, z) @ Ry(rnd.uniform(0, 2 * math.pi)) @ Rx(math.radians(0.32)) @ Tr(0, 0, -0.13))


# ================================================================ dönen kısım: tabla, güverte, yan levhalar
WALL = ([(-0.62, DY1), (0.64, DY1), (0.64, 0.55)] + arcT(0.14, 205, -35, 40) + [(-0.20, 0.64), (-0.62, 0.62)])


def carriage(g):
    lathe_arcs(g, (0, 0, 0), 'y', [(0.49, DY0), (0.594, DY0), (0.600, DY0 - 0.006), (0.600, 0.392), (0.594, 0.386)], n=64, k=8)
    for k in range(28):
        a = 2 * math.pi * (k + 0.5) / 28
        x, z = 0.566 * math.sin(a), 0.566 * math.cos(a)
        if not inside(DECK, x, z):
            hexnut(g, (x, DY0, z), (0, 1, 0), 0.016, washer=False)
    prism(Split(g), DECK, DY0, DY1, 'xz', bev=0.004)
    for s in (1, -1):
        wall(g, s)


def wall(g, s):
    plate(Split(g), WALL, [], s * WX0, s * WX1, 'zy')
    xa, xb, px = s * 0.193, s * 0.219, (s * WX0, s * WX1)
    edge_band(g, [(0.64, 0.55)] + arcT(0.14, 205, -35, 40) + [(-0.20, 0.64), (-0.62, 0.62), (-0.62, DY1 + 0.004)], xa, xb, 0.010, lvl=0,
              poly=WALL, px=px)
    # Ayakta köşebent (dışta) ve cıvataları
    prof = [(0, 0), (0.035, 0), (0.035, 0.005), (0.005, 0.005), (0.005, 0.035), (0, 0.035)]
    sweep(Drop(g, (-s, 0, 0), (0, -1, 0)), [(s * WX1, DY1, -0.60), (s * WX1, DY1, 0.62)], [(s * u, v) for u, v in prof], up=(0, 1, 0))
    for k in range(9):
        z = -0.56 + 0.14 * k
        hexnut(g, (s * (WX1 + 0.022), DY1 + 0.005, z), (0, 1, 0), 0.015, washer=False)
        if k % 2 == 0:
            hexnut(g, (s * (WX1 + 0.005), DY1 + 0.024, z + 0.07), (s, 0, 0), 0.015, washer=False)
    # Muylu yatağı: dışta kalın göbek ve kapak (cıvatalar üst yarıda: denge kolu alttan geçer), içte yaka
    lathe(g, (0, TY, TZ), 'x', [(r, s * t) for r, t in ((0.0, 0.245), (0.068, 0.245), (0.072, 0.241), (0.086, 0.240), (0.090, 0.236),
                                                       (0.090, 0.212))], n=28)
    lathe(g, (0, TY, TZ), 'x', [(r, s * t) for r, t in ((0.074, 0.200), (0.074, 0.186), (0.070, 0.182), (0.040, 0.182))], n=24)
    for k in range(5):
        z, y = phi_pt(0.056, 18 + 36 * k)
        hexnut(g, (s * 0.245, y, z), (s, 0, 0), 0.014, washer=False)
    with g.lvl(1):
        grease(g, (s * 0.226, TY + 0.09, TZ), (0, 1, 0), lvl=2)
    g.oil.append(((s * 0.24, TY, TZ), 0.07))


# ================================================================ sağ: nişancı düzeni
C0 = Vector((-0.39, 0.85, -0.04))   # sütunun alt ucu (ayak kutusunda; ref 03: el çarkı göbeğinden geçen 37° eğim)
C1 = Vector((-0.39, 1.50, -0.95))   # üst ucu (nişangâh davulunda)
CU = (C1 - C0).normalized()
COL_HV = 0.065 / abs(CU.z)           # 0,13 boylu kirişin düşey yarı yüksekliği


def col_t(z):
    return (C0.z - z) / (C0.z - C1.z)


def col_axis(z):
    return C0.y + (C1.y - C0.y) * col_t(z)


def col_top(z):
    """Sütunun üst yüzü (z'de)."""
    return col_axis(z) + COL_HV


def col_pt(t, dx=0.0, dv=0.0):
    """Sütun ekseninde t'deki nokta; dv eksene dik (yukarı-öne) kaydırma."""
    v = Vector((0.0, -CU.z, CU.y))
    return C0 + (C1 - C0) * t + Vector((dx, 0, 0)) + v * dv


def right_drive(g):
    # Sütun (ref 03): üstte davuldan el çarklarına kutu kiriş, çark göbeğinde dişli kutusu, altta yuvarlak mil borusu ayak
    # kutusuna iner; ayak kutusundan düşey mil güvertedeki alt dişli kutusuna (dönüş), yatay mil duvardaki pinyona (yükseliş)
    th = col_t(-0.50)
    beam(g, tuple(col_pt(th + 0.06)), tuple(col_pt(1.0 - 0.05 / (C1 - C0).length)), 0.09, 0.13, bev=0.007)
    beam(g, tuple(col_pt(th - 0.065)), tuple(col_pt(th + 0.075)), 0.10, 0.17, bev=0.012)
    with g.lvl(1):
        for sv in (-1, 1):
            for st in (-0.045, 0.045):
                hexnut(g, tuple(col_pt(th + st, -0.05, sv * 0.068)), (-1, 0, 0), 0.012, washer=False)
    cylp(g, tuple(col_pt(0.05)), tuple(col_pt(th - 0.06)), 0.036, n=16)
    with g.lvl(1):
        for t in (0.09, th - 0.09):
            cylp(g, tuple(col_pt(t - 0.012)), tuple(col_pt(t + 0.012)), 0.042, D, STEEL, n=16, bev=0.003)
    # Üst kirişin dış yüzünde vidalı kapak levhası
    a0, a1 = col_pt(th + 0.10, -0.047), col_pt(0.93, -0.047)
    with g.lvl(1):
        beam(g, tuple(a0), tuple(a1), 0.004, 0.085, bev=0.0015)
    for k in range(4):
        t = th + 0.12 + (0.91 - th - 0.12) * k / 3
        for sv in (-1, 1):
            hexnut(g, tuple(col_pt(t, -0.049, sv * 0.034)), (-1, 0, 0), 0.011, washer=False)
    # Ayak kutusu (vidalı dış kapak), düşey mil gövdesi, güvertede alt dişli kutusu (vidalı kapak, yatak kapağı, flanş)
    bz = -0.07
    by = col_axis(bz)
    box(g, (-0.39, by, bz), (0.11, 0.17, 0.17), bev=0.012)
    with g.lvl(1):
        box(g, (-0.4465, by, bz), (0.004, 0.13, 0.13), bev=0.0015)
        for k in range(6):
            a = 2 * math.pi * k / 6 + 0.5
            hexnut(g, (-0.4485, by + 0.052 * math.sin(a), bz + 0.052 * math.cos(a)), (-1, 0, 0), 0.011, washer=False)
    cyl(g, (-0.40, (by - 0.085 + 0.665) / 2, bz), 0.032, by - 0.085 - 0.665 + 0.01, 'y', n=14)
    box(Drop(g, (0, -1, 0)), (-0.40, (DY1 + 0.665) / 2, bz), (0.12, 0.665 - DY1, 0.22), bev=0.012)
    with g.lvl(1):
        box(g, (-0.4615, 0.575, bz), (0.004, 0.15, 0.17), bev=0.0015)
        bolt_line(g, (-0.4635, 0.515, bz - 0.07), (-0.4635, 0.635, bz - 0.07), 3, (-1, 0, 0), 0.012)
        bolt_line(g, (-0.4635, 0.515, bz + 0.07), (-0.4635, 0.635, bz + 0.07), 3, (-1, 0, 0), 0.012)
        lathe(g, (-0.4635, 0.585, bz), 'x', [(0.0, 0.0), (0.032, 0.0), (0.032, -0.011), (0.026, -0.016), (0.0, -0.016)], D, STEEL, n=14)
    box(Drop(g, (0, -1, 0)), (-0.40, DY1 + 0.005, bz), (0.152, 0.010, 0.252), bev=0.003)
    with g.lvl(1):
        for sx in (-1, 1):
            for sz in (-1, 1):
                hexnut(g, (-0.40 + sx * 0.066, DY1 + 0.010, bz + sz * 0.112), (0, 1, 0), 0.013, washer=False)
    box(Split(g), (-0.276, 0.58, bz), (0.128, 0.07, 0.14), bev=0.006)
    # Yükseliş mili: ayak kutusundan duvardaki pinyon göbeğine (mafsal bilezikli)
    cylp(g, (-0.232, TY - 0.343, 0.0), (-0.336, by - 0.06, bz + 0.04), 0.017, D, STEEL, n=10)
    with g.lvl(1):
        cylp(g, (-0.286, TY - 0.343 + (by - 0.06 - TY + 0.343) * 0.52, 0.0 + (bz + 0.04) * 0.52),
             (-0.300, TY - 0.343 + (by - 0.06 - TY + 0.343) * 0.65, (bz + 0.04) * 0.65), 0.026, D, STEEL, n=12, bev=0.003)
    g.oil.extend([((-0.40, 0.70, bz), 0.05), ((-0.29, 0.80, -0.01), 0.04)])
    # Aksesuar sandığı (ref 03 ve m02: güvertede, oturak kolunun altında; işlevi bilinmiyor): menteşeli kapak, kilit kulağı
    ab = (-0.375, -0.385)
    box(Drop(g, (0, -1, 0)), (ab[0], DY1 + 0.085, ab[1]), (0.10, 0.17, 0.22), bev=0.006)
    box(Split(g), (ab[0], DY1 + 0.176, ab[1]), (0.108, 0.012, 0.228), bev=0.003)
    with g.lvl(1):
        hinge(g, (ab[0] + 0.056, DY1 + 0.172, ab[1]), (0, 0, 1), 0.005, 0.16, knuckles=3, col=None, cls=PAINT)
        box(g, (ab[0] - 0.056, DY1 + 0.15, ab[1]), (0.008, 0.035, 0.03), D, STEEL)
        torus(g, (ab[0] - 0.064, DY1 + 0.128, ab[1]), 'x', 0.009, 0.0022, D, STEEL, n=10, m=4, lvl=2)
    RUST_SRC.append(((ab[0], DY1 + 0.17, ab[1]), 0.06, 0.08))
    # İç (dönüş) el çarkının göbek yuvası, çark, aradaki dişli kutusu, dış (yükseliş) el çarkı (ikisi aynı boyda: m02)
    cyl(g, (-0.455, 1.18, -0.50), 0.05, 0.03, 'x', n=16, bev=0.004)
    hwheel(g, (-0.48, 1.18, -0.50), (-1, 0, 0), 0.185, spokes=4, rim=0.016, hub=0.038, a0=math.pi / 4, grip=0.05, grip_a=3 * math.pi / 4,
           n=36)
    box(g, (-0.545, 1.18, -0.565), (0.08, 0.16, 0.13), bev=0.01)
    box(g, (-0.545, 1.18, -0.45), (0.07, 0.12, 0.10), bev=0.01)
    with g.lvl(1):
        box(g, (-0.586, 1.18, -0.565), (0.004, 0.12, 0.10), bev=0.0015)
        cylp(g, (-0.545, 1.26, -0.58), (-0.545, 1.33, -0.585), 0.008, D, STEEL, n=8)
        sphere(g, (-0.545, 1.335, -0.585), 0.016, BLACK_C, BLACK, n=10, m=5)
    hwheel(g, (-0.61, 1.21, -0.50), (-1, 0, 0), 0.185, spokes=4, rim=0.016, hub=0.036, a0=math.pi / 4, grip=0.10, grip_a=math.pi,
           n=36)
    WEAR_SRC.extend([((-0.48, 1.18, -0.50), 0.0), ((-0.61, 1.21, -0.50), 0.0)])
    # Nişangâh davulu (sütunun üst ucunda, dış yanda) ve cıvataları
    px, py, pz = PS
    lathe_arcs(g, (0, py, pz), 'x', [(0.0, -0.43), (0.098, -0.43), (0.106, -0.438), (0.106, -0.508), (0.099, -0.516), (0.062, -0.516),
                                     (0.058, -0.52), (0.0, -0.52)], n=40, k=4)
    for k in range(6):
        z, y = phi_pt(0.085, 30 + 60 * k, pz, py)
        hexnut(g, (-0.516, y, z), (-1, 0, 0), 0.012, washer=False)
    # Esnek mil: davulun altından ilmek yapıp sütunun altına girer (ref 03), yaylı kılıf
    pts = [(-0.475, py - 0.10, pz - 0.03), (-0.48, py - 0.20, pz - 0.07), (-0.47, py - 0.29, pz - 0.02), (-0.45, py - 0.30, pz + 0.10),
           (-0.42, col_axis(-0.80) - COL_HV - 0.004, -0.80)]
    with g.lvl(1):
        tube(g, bend(pts, 0.06, 4), 0.009, BLACK_C, RUBBER, n=8)
        spring(g, pts[0], (-0.478, py - 0.16, pz - 0.055), 0.0125, 0.0025, 5, D, STEEL, n=5)
    # Halkalı kilit anahtarı (ref 01 ve m02: oturağın iç yanında, çanağın üstünde, z boyunca mil): güverteden yükselen kutu
    # direk, tepesinde yatak, mil, yaka ve dik duran yuvarlatılmış dikdörtgen halka (işlevi kesin değil: dönüş kilidi sayıldı)
    kx, ky, kz = -0.37, 0.80, -0.74
    box(Drop(g, (0, -1, 0)), (kx, (DY1 + ky + 0.03) / 2, kz), (0.036, ky + 0.03 - DY1, 0.046), bev=0.005)
    with g.lvl(1):
        box(Drop(g, (0, -1, 0)), (kx, DY1 + 0.005, kz), (0.07, 0.01, 0.075), bev=0.002)
        for sz in (-1, 1):
            hexnut(g, (kx, DY1 + 0.01, kz + sz * 0.028), (0, 1, 0), 0.012, washer=False)
    cyl(g, (kx, ky, kz - 0.006), 0.022, 0.07, 'z', n=14, bev=0.003)
    with g.lvl(1):
        cylp(g, (kx, ky, kz - 0.04), (kx, ky, kz - 0.19), 0.009, D, STEEL, n=8)
        cyl(g, (kx, ky, kz - 0.193), 0.015, 0.016, 'z', D, STEEL, n=10)
        loop = [(ky + v, kz - 0.235 + u) for (u, v) in rrect(-0.034, -0.065, 0.034, 0.065, 0.024, 3)]
        tube(g, [(kx, y, z) for (y, z) in loop] + [(kx, loop[0][0], loop[0][1])], 0.0065, D, STEEL, n=6, caps=False)
    WEAR_SRC.append(((kx, ky, kz - 0.235), 0.06))
    g.oil.append(((kx, ky, kz), 0.03))


def shield(g):
    """İki eğik zırh levhası (8 mm): B el çarklarının önünde 24° geriye yatık, A sütunun üstünde iç kenarda üçgen (yarıklı)."""
    tn = math.tan(math.radians(24))
    Msh = Matrix.Identity(4)
    Msh[2][1] = -tn
    Msh[2][3] = -0.16 + 1.10 * tn
    outline = fillet_poly([(-0.345, 1.10), (-0.345, 1.52), (-0.80, 1.52), (-0.80, 0.90), (-0.455, 0.90), (-0.455, 1.10)], 0.02, 2)
    plate(Split(g), outline, [], -0.008, 0.0, 'xy', M=Msh, bev=0.002)
    # Alt iç köşede sütuna bağlayan iki köşebent ve cıvataları
    for y in (0.925, 0.975):
        z = -0.16 - (y - 1.10) * tn
        box(g, (-0.4475, y, z - 0.03), (0.025, 0.04, 0.06), bev=0.003)
        hexnut(g, (-0.46, y, z - 0.035), (-1, 0, 0), 0.013, washer=False)
    # A: sütunun üstünde duran yan levha (ref 03: tepesi B'nin iç üst köşesinde, arkaya alçalan üst kenar, yarık); alt kenarı
    # sütunun üst yüzünde, ön kenarı B'nin düzleminde
    b_ = (C1.y - C0.y) / (C0.z - C1.z)
    a_ = C0.y + b_ * C0.z + COL_HV
    c_ = -0.16 + 1.10 * tn
    y0 = (a_ - b_ * c_) / (1.0 - b_ * tn)
    z0 = c_ - tn * y0
    A = [(z0, y0), (-0.347, 1.52), (-0.54, 1.44), (-0.585, col_top(-0.585))]
    e = Vector((-0.193, -0.08)).normalized()
    nn = Vector((-e.y, e.x))
    sc = Vector((-0.347, 1.52)) + e * 0.45 * 0.209 + nn * 0.035
    slot = [tuple(sc + e * su * 0.026 + nn * sv * 0.004) for (su, sv) in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    plate(Split(g), A, [slot], -0.353, -0.345, 'zy', bev=0.002)
    bolt_line(g, (-0.345, col_top(-0.17) + 0.014, -0.17), (-0.345, col_top(-0.53) + 0.014, -0.53), 4, (1, 0, 0), 0.012)


def pan_seat(g, c, yaw=0.0, w=0.34, d=0.30, lip=0.0, lvl=None):
    """Pres sac oturak çanağı (delikli, kıvrık kenarlı, oval: kitin seat'i yüksekliği ölçekliyor, bu derinliği); lip > 0: arka
    yarıda o boyda kalkık kenar (traktör oturağı)."""
    prof = [(0.0, -0.012), (w * 0.30, -0.010), (w * 0.42, -0.002), (w * 0.48, 0.014), (w * 0.52, 0.028), (w * 0.505, 0.034),
            (w * 0.465, 0.021), (w * 0.405, 0.004), (w * 0.28, -0.002), (0.0, -0.004)]
    with g.at(Tr(*c) @ Ry(yaw)):
        lathe(g, (0, 0, 0), 'y', prof, None, PAINT, n=28, M=Sc(1, 1, d / w), pat=P_PERF, lvl=lvl)
        if lip > 0:
            rx, rz = w * 0.512, d * 0.512
            arc = [(rx * math.cos(math.radians(a)), 0.028 + lip / 2, rz * math.sin(math.radians(a))) for a in range(195, 346, 15)]
            sweep(Split(g), arc, [(-0.002, -lip / 2), (0.002, -lip / 2), (0.002, lip / 2), (-0.002, lip / 2)], caps=True,
                  up=(0, 1, 0), lvl=lvl)


def layer_seat(g):
    """Nişancı oturağı (ref 03 yandan, m02 arkadan): delikli pres sac çanak; arkada düz arkalık levhası (üst kenarı öne kıvrık),
    arkasına kaynaklı geniş yassı demir aşağı inip çanağın altına döner; çanağın altında boru ilmek (dışa ve aşağı kıvrılıp öne
    döner); ön altında çapraz kol (duvardaki kulağa)."""
    cx, cy, cz = -0.60, 0.72, -0.98
    pan_seat(g, (cx, cy, cz), 0.0, w=0.34, d=0.30)
    zb = cz - 0.17
    plate(Split(g), rrect(cx - 0.15, 0.89, cx + 0.15, 1.07, 0.025, 3), [], zb - 0.003, zb + 0.003, 'xy', bev=0.0015)
    with g.at(Tr(cx, 1.07, zb) @ Rx(math.radians(40))):
        box(Split(g), (0, 0.014, 0), (0.25, 0.028, 0.006), bev=0.0015)
    zs = zb - 0.007
    # Yassı demir: m02'de levhanın yarısına yakın geniş, ref 03'te geniş yarıçapla çanağın altına döner
    sweep(g, bend([(cx, 1.045, zs), (cx, 0.703, zs), (cx, 0.703, cz - 0.02)], 0.075, 5),
          [(-0.004, -0.06), (0.004, -0.06), (0.004, 0.06), (-0.004, 0.06)], up=(1, 0, 0))
    with g.lvl(2):
        cylp(g, (cx - 0.06, 0.95, zs - 0.004), (cx + 0.06, 0.95, zs - 0.004), 0.0028, n=5)
        for sx in (-1, 1):
            cylp(g, (cx + sx * 0.06, 1.04, zs + 0.002), (cx + sx * 0.06, 0.90, zs + 0.002), 0.0025, n=5)
    # Çanağın altında boru ilmek: kolun ucundaki kelepçeden arkaya, dışa ve aşağı kıvrılıp önde çanağın altına döner
    loop = [(-0.57, 0.693, -0.845), (-0.67, 0.672, -1.04), (-0.73, 0.655, -1.12), (-0.78, 0.615, -1.05), (-0.77, 0.615, -0.92),
            (-0.72, 0.67, -0.86), (-0.69, 0.72, -0.86)]
    tube_segs(g, bend(loop, 0.05, 3), 0.012, cls=PAINT, n=8)
    # Çapraz kol: duvardaki kulaktan çanağın önüne
    box(g, (-0.232, 0.70, -0.15), (0.04, 0.07, 0.10), bev=0.006)
    tube_segs(g, [(-0.25, 0.70, -0.15), (-0.57, 0.70, -0.84)], 0.017, cls=PAINT, n=10)
    with g.lvl(1):
        lathe(g, (-0.57, 0.70, -0.845), 'y', [(0.0, -0.03), (0.026, -0.03), (0.028, -0.02), (0.028, 0.02), (0.026, 0.03), (0.0, 0.03)], n=14)
        torus(g, (-0.262, 0.70, -0.175), (0.42, 0, -0.91), 0.022, 0.006, n=12, m=5)
    WEAR_SRC.extend([((cx, cy + 0.01, cz), 0.20), ((cx, 1.07, zb), 0.12), ((-0.78, 0.615, -1.0), 0.06)])


def pedal_gear(g):
    """Ayak dayanağı (duvardan dışa boru, üstünde tırtıllı basma sacı, altında üzengi) ve dış ucunda boruda dönen tetik pedalı;
    pedal kolundan duvardaki açılı kola çekme çubuğu (TTT 39: nişancı ayak pedalıyla ateşler)."""
    yf, zf = 0.555, 0.12               # alt dişli kutusunun önünde (ref 03: pedal z 0,05-0,28)
    box(g, (-0.224, yf, zf), (0.024, 0.08, 0.08), bev=0.004)
    tube_segs(g, [(-0.236, yf, zf), (-0.60, yf, zf)], 0.016, cls=PAINT, n=10)
    tube_segs(g, bend([(-0.39, yf, zf), (-0.39, 0.48, zf + 0.04), (-0.48, 0.48, zf + 0.04), (-0.48, yf, zf)], 0.03), 0.011, cls=PAINT,
              n=8)
    with g.lvl(1):
        box(g, (-0.33, yf + 0.02, zf - 0.03), (0.14, 0.05, 0.006), D, STEEL, bev=0.002, pat=P_TREAD, M=Rx(math.radians(-35)))
    # Pedal: borunun dış ucunda yakalı göbek, öne kalkan kol, tırtıllı pedal
    xp = -0.56
    cyl(g, (xp, yf, zf), 0.023, 0.05, 'x', D, STEEL, n=12, bev=0.003)
    sweep(g, [(xp, yf + 0.01, zf + 0.012), (xp, 0.595, zf + 0.12)], [(-0.006, -0.012), (0.006, -0.012), (0.006, 0.012), (-0.006, 0.012)], D,
          STEEL, up=(1, 0, 0))
    box(g, (xp, 0.604, zf + 0.138), (0.09, 0.012, 0.10), D, STEEL, bev=0.003, pat=P_TREAD, M=Rx(math.radians(-28)))
    # Çekme çubuğu ve duvardaki açılı kol
    with g.lvl(1):
        cylp(g, (xp + 0.012, 0.585, zf + 0.09), (-0.27, 0.62, zf + 0.095), 0.006, D, STEEL, n=6)
        box(g, (-0.245, 0.615, zf + 0.095), (0.04, 0.035, 0.03), D, STEEL, bev=0.003)
        cyl(g, (-0.222, 0.615, zf + 0.095), 0.014, 0.02, 'x', D, STEEL, n=10)
    WEAR_SRC.extend([((xp, 0.604, zf + 0.138), 0.06), ((-0.33, yf + 0.02, zf - 0.03), 0.09)])
    g.oil.append(((xp, yf, zf), 0.04))


# ================================================================ sol: doldurucu, basamak, sol arka oturak ve kadran kutusu
def left_side(g):
    # Katlanır ızgara basamak: çelik çerçeve, ahşap çıtalar, güverte kenarına menteşe
    x0, x1, z0, z1 = 0.505, 1.05, -0.30, 0.30
    for (a, b) in (((x0, z0), (x1, z0)), ((x0, z1), (x1, z1)), ((x1, z0), (x1, z1)), ((x0, z0), (x0, z1))):
        p0, p1 = Vector((a[0], 0.432, a[1])), Vector((b[0], 0.432, b[1]))
        d = (p1 - p0).normalized()
        beam(g, tuple(p0 - d * 0.0125), tuple(p1 + d * 0.0125), 0.025, 0.025, D, STEEL, bev=0.003)
    for k in range(6):
        z = -0.26 + 0.104 * k
        box(g, ((x0 + x1) / 2, 0.4575, z), (x1 - x0 - 0.01, 0.025, 0.08), WOOD_C, WOOD, bev=0.004, pat=P_PLANK)
    with g.lvl(1):
        for z in (-0.22, 0.0, 0.22):
            hinge(g, (0.50, 0.445, z), (0, 0, 1), 0.008, 0.08, knuckles=3, col=D, cls=STEEL)
    clip6(g, Tr(0.86, 0.47 + 0.0248, -0.20) @ Ry(math.radians(4)), n=8, lvl=1, strip_lvl=1)
    WEAR_SRC.append(((0.62, 0.47, 0.0), 0.22))
    # Doldurucunun oturağı: duvardaki kulaktan boru kol, çanak, dışta U tutamak, basamağa zincir
    cx, cy, cz = 0.74, 0.70, 0.02
    pan_seat(g, (cx, cy, cz), -math.pi / 2, w=0.34, d=0.30, lip=0.045)
    box(g, (0.232, 0.62, 0.05), (0.04, 0.07, 0.10), bev=0.006)
    tube_segs(g, bend([(0.25, 0.62, 0.05), (0.58, 0.62, 0.035), (0.70, 0.672, 0.02)], 0.06), 0.017, cls=PAINT, n=10)
    tube_segs(g, bend([(0.80, 0.686, -0.07), (0.92, 0.70, -0.07), (0.94, 0.87, -0.08), (0.94, 0.87, 0.12), (0.92, 0.70, 0.11),
                       (0.80, 0.686, 0.11)], 0.04), 0.011, cls=PAINT, n=8)
    # Basamağı yatay tutan zincir: duvarın dış yüzündeki gözden basamağın dış ön köşesine
    with g.lvl(1):
        e0, e1 = Vector((0.218, 0.70, 0.36)), Vector((1.035, 0.47, 0.29))
        torus(g, tuple(e0), (0, 0, 1), 0.009, 0.003, D, STEEL, n=10, m=4)
        chain = [e0 + Vector((0.008, 0, 0))]
        for k in range(1, 11):
            t = k / 10
            chain.append(e0.lerp(e1, t) - Vector((0, 0.05 * math.sin(math.pi * t), 0)))
        tube(g, chain, 0.0035, STEEL_C, STEEL, n=5, caps=False)
    WEAR_SRC.extend([((cx, cy + 0.01, cz), 0.19), ((0.94, 0.87, 0.02), 0.10)])
    # Sol arka oturak (menzil ayarcısı): duvardan kıvrık boru, çanak
    sx, sy, sz = 0.50, 0.70, -1.00
    pan_seat(g, (sx, sy, sz), 0.0, w=0.32, d=0.28, lip=0.04)
    box(g, (0.232, 0.585, -0.55), (0.04, 0.07, 0.10), bev=0.006)
    tube_segs(g, bend([(0.25, 0.585, -0.55), (0.42, 0.60, -0.72), (0.50, 0.63, -0.90), (0.50, 0.672, -0.98)], 0.07), 0.017, cls=PAINT, n=10)
    WEAR_SRC.append(((sx, sy + 0.01, sz), 0.18))
    # Kadran kutusu ve onu taşıyan eğik yassı çubuk (ek4 dönem fotoğrafı)
    box(g, (0.241, 0.62, -0.20), (0.058, 0.10, 0.10), bev=0.008)
    bar0, bar1 = Vector((0.258, 0.66, -0.23)), Vector((0.335, 1.18, -0.665))
    sweep(g, [tuple(bar0), tuple(bar1)], [(-0.026, -0.006), (0.026, -0.006), (0.026, 0.006), (-0.026, 0.006)], up=(1, 0, 0))
    dial_unit(g, Vector((0.345, 1.235, -0.70)))


def dial_unit(g, c):
    """Yuvarlak kadran kutusu: arkaya-yukarı bakan beyaz kadran, kubbeli kapak ve tepesinde topuz, yanda krank."""
    n_ = Vector((0.20, 0.45, -0.87)).normalized()
    with g.at(basis(c, n_, (0, 1, 0))):
        lathe(g, (0, 0, 0), 'z', [(0.0, -0.075), (0.058, -0.075), (0.064, -0.068), (0.064, -0.008), (0.06, 0.0), (0.0, 0.0)], n=24)
        cyl(g, (0, 0, 0.003), 0.052, 0.006, 'z', None, PAINT, n=22)
        cyl(g, (0, 0, 0.0066), 0.046, 0.0012, 'z', DIAL_C, DIAL, n=24)
        g.dials.append((tuple(g.world((0, 0, 0.0075))), tuple(g.wdir((0, 0, 1))), tuple(g.wdir((0, 1, 0))), 0.046, 1.1))
        with g.lvl(2):
            torus(g, (0, 0, 0.0075), 'z', 0.049, 0.003, BRIGHT_C, BRIGHT, n=24, m=5)
        # Kubbeli kapak (üstte) ve topuz
        sphere(g, (0, 0.058, -0.038), 0.042, n=16, m=6, sy=0.7)
        with g.lvl(1):
            cylp(g, (0, 0.085, -0.038), (0, 0.105, -0.038), 0.006, D, STEEL, n=8)
            knob(g, (0, 0.104, -0.038), (0, 1, 0), 0.014, 0.012)
            crank(g, (0.066, 0, -0.04), (1, 0, 0), 0.05, D, STEEL, ang=0.6)
    WEAR_SRC.append(((c.x + 0.07, c.y, c.z - 0.04), 0.05))


def rear_tray(g):
    open_box(g, -0.19, 0.19, DY1, 0.53, -0.70, -0.42, 0.004)


def comp_clevis(g, s):
    """Denge silindirinin ön çatalı (güverte köşesinde)."""
    ax, ay, az = s * SX, SA_Y, SA_Z
    box(Drop(g, (0, -1, 0)), (ax, DY1 + 0.006, az), (0.08, 0.012, 0.13), bev=0.003)
    cheek = [(az - 0.05, DY1 + 0.012), (az + 0.05, DY1 + 0.012), (az + 0.033, ay - 0.004)] + arcT(0.034, 180, 0, 8, az, ay) + \
            [(az - 0.033, ay - 0.004)]
    for sc in (-1, 1):
        xin = ax + sc * 0.0215
        plate(Split(g), cheek, [], xin, xin + sc * 0.010, 'zy', bev=0.002)
    cyl(g, (ax, ay, az), 0.012, 0.073, 'x', BRIGHT_C, BRIGHT, n=10)
    with g.lvl(1):
        for sc in (-1, 1):
            cyl(g, (ax + sc * 0.0345, ay, az), 0.017, 0.006, 'x', D, STEEL, n=10)
    with g.lvl(2):
        for sz in (-1, 1):
            bolt_line(g, (ax - 0.02, DY1 + 0.012, az + sz * 0.058), (ax + 0.02, DY1 + 0.012, az + sz * 0.058), 2, (0, 1, 0), 0.012)
    g.oil.append(((ax, ay, az), 0.05))


def pinion_box(g):
    """Yükseliş pinyonu (muylunun altında, sağ duvarın içinde) ve yuvası."""
    box(Split(g), (-0.17, 0.745, 0.0), (0.06, 0.10, 0.12), bev=0.006)
    with g.lvl(1):
        gear_ring(g, (XR, TY - 0.343, 0.0), (1, 0, 0), 0.036, 0.03, 10, 0.009, inner=0.012)
    cyl(g, (-0.223, TY - 0.343, 0.0), 0.03, 0.024, 'x', n=14, bev=0.003)


# ================================================================ beşik (pitch), muyluya göre
def stadium(p0, p1, r0, r1, n=8):
    """İki daireyi saran kapalı (u, v) çokgen."""
    p0, p1 = Vector((p0[0], p0[1], 0)), Vector((p1[0], p1[1], 0))
    d = (p1 - p0)
    L = d.length
    d.normalize()
    a = math.atan2(d.y, d.x)
    e = math.asin(max(-1.0, min(1.0, (r0 - r1) / L)))
    pts = []
    for k in range(n + 1):
        t = a + math.pi / 2 + e + (math.pi - 2 * e) * k / n
        pts.append((p0.x + r0 * math.cos(t), p0.y + r0 * math.sin(t)))
    for k in range(n + 1):
        t = a - math.pi / 2 + e + (math.pi + 2 * e) * k / n
        pts.append((p1.x + r1 * math.cos(t), p1.y + r1 * math.sin(t)))
    return pts


BRZ, BRY = -0.20 * math.cos(math.radians(295)), 0.20 * math.sin(math.radians(295))   # denge kolu ucu (muyluya göre z, y)


def cradle(g):
    # Oluk (U kesit), üst kenarlarında kızak şeritleri
    U = [(-0.125, -0.065), (0.125, -0.065), (0.125, 0.08), (0.113, 0.08), (0.113, -0.053), (-0.113, -0.053), (-0.113, 0.08), (-0.125, 0.08)]
    prism(Split(g), U, -0.40, 0.76, 'xy', bev=0.004)
    with g.lvl(1):
        for s in (-1, 1):
            box(g, (s * 0.119, 0.083, 0.18), (0.012, 0.006, 1.12), BRIGHT_C, BRIGHT)
            for k in range(7):
                hexnut(g, (s * 0.125, -0.035, -0.25 + 0.15 * k), (s, 0, 0), 0.012, washer=False)
    g.oil.extend([((0.11, 0.085, 0.0), 0.10), ((-0.11, 0.085, 0.3), 0.10)])
    # Geri tepme silindiri (oluğun içinde) ve ön kılavuz kelepçesi (namlu ceketi ve iki çubuk geçer)
    cyl(g, (0.0, 0.025, 0.18), 0.062, 1.16, 'z', n=18)
    outer = rrect(-0.105, -0.07, 0.105, 0.29, 0.05, 3)
    holes = [circle(0.0, BY, 0.068, 24), circle(0.035, 0.035, 0.019, 10), circle(-0.035, 0.035, 0.019, 10)]
    plate(g, outer, holes, 0.76, 0.84, 'xy', bev=0.004)
    for s in (-1, 1):
        lathe(g, (s * 0.035, 0.035, 0.0), 'z', [(0.019, 0.84), (0.028, 0.84), (0.028, 0.856), (0.022, 0.862), (0.019, 0.862)], D, STEEL,
              n=12, closed=True)
    # Kelepçenin üstünde kilit pimi ve zinciri (ref 09), önde altta sarkan mandal
    box(g, (0.0, 0.305, 0.80), (0.06, 0.03, 0.07), bev=0.005)
    with g.lvl(1):
        cyl(g, (0.0, 0.335, 0.80), 0.011, 0.05, 'y', BRIGHT_C, BRIGHT, n=10)
        torus(g, (0.0, 0.364, 0.80), 'z', 0.018, 0.004, BRIGHT_C, BRIGHT, n=12, m=5)
        pts = [Vector((0.0, 0.35, 0.818))]
        for k in range(1, 8):
            t = k / 7
            pts.append(Vector((0.04 * t, 0.35 - 0.07 * t, 0.84 + 0.025 * math.sin(math.pi * t))))
        tube(g, pts, 0.0022, STEEL_C, STEEL, n=5, caps=False)
        hinge(g, (0.06, -0.075, 0.842), (1, 0, 0), 0.007, 0.03, knuckles=2, col=D, cls=STEEL)
        box(g, (0.06, -0.11, 0.846), (0.022, 0.07, 0.01), D, STEEL, bev=0.002)
    # Muylular, oluk yakaları, denge kolları
    for s in (-1, 1):
        lathe(g, (0, 0, 0), 'x', [(r, s * t) for r, t in ((0.0, 0.142), (0.066, 0.142), (0.070, 0.138), (0.070, 0.125))], n=22)
        cyl(g, (s * 0.196, 0.0, 0.0), 0.035, 0.108, 'x', BRIGHT_C, BRIGHT, n=14)
        crank = stadium((0.0, 0.0), (BRZ, BRY), 0.045, 0.030, 8)
        plate(Split(g), crank, [], s * 0.250, s * 0.266, 'zy', bev=0.003)
        with g.lvl(1):
            cyl(g, (s * 0.268, 0.0, 0.0), 0.026, 0.006, 'x', D, STEEL, n=12)
            hexnut(g, (s * 0.271, 0.0, 0.0), (s, 0, 0), 0.03, washer=False, col=D, cls=STEEL)
    # Besleme tablası (solda, oluğun yanında): taban, ön ve arka kenar, iki dirsek; üstünde 6'lık şarjör
    box(Split(g), (0.345, 0.300, 0.06), (0.47, 0.008, 0.40), bev=0.002)
    for z in (-0.145, 0.265):
        box(Split(g), (0.345, 0.318, z), (0.47, 0.036, 0.008), bev=0.002)
    box(Split(g), (0.575, 0.316, 0.06), (0.008, 0.032, 0.40), bev=0.002)
    # Dirsekler yan levhanın muylu göbeğinin (R 0,14) dışından aşar: her yükselişte göbeğe ve levhaya değmez
    for z in (-0.08, 0.20):
        prism(Split(g), [(0.123, -0.02), (0.123, 0.10), (0.175, 0.20), (0.30, 0.296), (0.40, 0.296), (0.40, 0.284), (0.23, 0.20),
                         (0.18, 0.14), (0.16, 0.04)], z - 0.006, z + 0.006, 'xy', bev=0.002)
    clip6(g, Tr(0.30, 0.304 + 0.0248, -0.135), n=8, lvl=1, strip_lvl=1)
    # Kovan atma oluğu (oluğun altında, arkada)
    with g.lvl(1):
        open_box(g, -0.05, 0.05, -0.15, -0.064, -0.32, -0.10, 0.003, D, STEEL)
    # Yükseliş dişli yayı (sağda, oluğun yanında): dişli bant 262°–357° (yükselişte pinyon hep altta kalır), iki kol ve göbek
    gear_sector(g, (XR, 0.0, 0.0), (1, 0, 0), 0.31, 0.03, math.radians(262), math.radians(357), 24, 0.012, col=None, cls=PAINT,
                web=0.25)
    lathe(g, (0, 0, 0), 'x', [(0.045, XR - 0.015), (0.075, XR - 0.015), (0.075, XR + 0.015), (0.045, XR + 0.015)], n=20, closed=True)
    for phi in (268, 351):
        a_, b_ = phi_pt(0.07, phi, 0.0, 0.0), phi_pt(0.255, phi, 0.0, 0.0)
        beam(g, (XR, a_[1], a_[0]), (XR, b_[1], b_[0]), 0.04, 0.022, up=(1, 0, 0), bev=0.004)
    with g.lvl(1):
        for phi in (275, 300, 325, 350):
            z, y = phi_pt(0.272, phi, 0.0, 0.0)
            hexnut(g, (XR - 0.015, y, z), (-1, 0, 0), 0.012, washer=False)
    g.oil.append(((XR, -0.31, 0.0), 0.06))


# ================================================================ geri tepen kısım (recoil), muyluya göre
CAS = ([(-0.095, 0.09), (0.095, 0.09), (0.095, BY)] + [(0.095 * math.cos(math.radians(a)), BY + 0.095 * math.sin(math.radians(a)))
                                                     for a in range(15, 166, 15)] + [(-0.095, BY)])


def piece(g):
    # Kovan (yuvarlak sırtlı, düz yanlı), arka kapak, ön bilezik
    prism(g, CAS, -0.355, 0.75, 'xy', bev=0.006)
    prism(g, [(x * 1.04, BY + (y - BY) * 1.04) for (x, y) in CAS], -0.36, -0.335, 'xy', bev=0.004)
    lathe(g, (0, BY, 0), 'z', [(0.0, -0.375), (0.038, -0.375), (0.045, -0.368), (0.045, -0.36), (0.0, -0.36)], n=18)
    lathe(g, (0, BY, 0), 'z', [(0.090, 0.69), (0.101, 0.695), (0.101, 0.745), (0.096, 0.75), (0.066, 0.75)], n=28)
    with g.lvl(2):
        for k in range(4):
            a = math.pi / 4 + k * math.pi / 2
            hexnut(g, (0.06 * math.cos(a), BY + 0.06 * math.sin(a), -0.36), (0, 0, -1), 0.012, washer=False)
    # Yan kızak şeritleri (oluğun kenarlarında kayar) ve vidaları; yan kapak levhaları
    for s in (-1, 1):
        box(g, (s * 0.1075, 0.10, 0.18), (0.025, 0.024, 1.04), D, STEEL, bev=0.003)
        with g.lvl(1):
            box(g, (s * 0.097, 0.165, 0.02), (0.006, 0.07, 0.34), bev=0.002)
            box(g, (s * 0.097, 0.175, 0.52), (0.006, 0.06, 0.18), bev=0.002)
        with g.lvl(2):
            for k in range(5):
                hexnut(g, (s * 0.100, 0.165, -0.12 + 0.07 * k), (s, 0, 0), 0.010, washer=False)
            bolt_line(g, (s * 0.108, 0.112, -0.25), (s * 0.108, 0.112, 0.60), 5, (0, 1, 0), 0.010)
    # Sırtta kızak, solda besleme kutusu (şarjör tablayla aynı düzeyde soldan girer), arkada tırtıllı kurma topuzu (ref 09)
    box(g, (0.0, BY + 0.097, 0.14), (0.05, 0.012, 0.86), D, STEEL, bev=0.002)
    box(g, (0.055, 0.295, 0.06), (0.11, 0.13, 0.40), bev=0.006)
    with g.lvl(1):
        box(g, (0.10, 0.364, 0.06), (0.02, 0.008, 0.40), D, STEEL)
        for z in (-0.12, 0.24):
            box(g, (0.055, 0.362, z), (0.10, 0.006, 0.03), D, STEEL)
    box(g, (0.0, BY + 0.105, -0.24), (0.05, 0.02, 0.06), bev=0.004)
    cyl(g, (0.0, BY + 0.15, -0.245), 0.019, 0.075, 'y', D, STEEL, n=14, pat=P_KNURL, M=Rx(math.radians(-12)), bev=0.003)
    g.oil.extend([((0.0, BY + 0.1, -0.24), 0.06), ((0.0, 0.10, 0.5), 0.12), ((0.1, 0.10, -0.2), 0.10)])
    # Namlu ceketi: Flak 36'nın yarıklı bandı (ceketin önünde)
    lathe(g, (0, BY, 0), 'z', [(0.060, 0.745), (0.066, 0.75), (0.066, 0.86), (0.063, 0.865), (0.063, 0.995), (0.066, 1.0), (0.066, 1.05),
                               (0.060, 1.05)], n=28)
    with g.lvl(1):
        for k in range(6):
            a = 2 * math.pi * k / 6 + math.pi / 6
            box(g, (0.0625 * math.cos(a), BY + 0.0625 * math.sin(a), 0.93), (0.004, 0.02, 0.11), 0x17181A, STEEL, M=Rz(a))
    # Çift bilezik ve altındaki geri tepme köprüsü; köprüden kelepçeye iki çubuk
    lathe(g, (0, BY, 0), 'z', [(0.060, 1.048), (0.0775, 1.05), (0.0775, 1.078), (0.072, 1.082), (0.072, 1.088), (0.0775, 1.092),
                               (0.0775, 1.12), (0.055, 1.122)], n=28)
    box(g, (0.0, 0.0725, 1.095), (0.11, 0.105, 0.05), bev=0.008)
    for s in (-1, 1):
        cylp(g, (s * 0.035, 0.035, 0.80), (s * 0.035, 0.035, 1.072), 0.016, BRIGHT_C, BRIGHT, n=12)
        with g.lvl(1):
            hexnut(g, (s * 0.035, 0.035, 1.12), (0, 0, 1), 0.026, washer=False, col=D, cls=STEEL)
    g.oil.extend([((0.0, 0.035, 0.95), 0.10), ((0.0, BY, 0.80), 0.08)])
    # Namlu (L/57, hafif koni) ve alev gizleyici (konik, ağzı geniş; yarıklı)
    lathe(g, (0, BY, 0), 'z', [(0.054, 1.12), (0.052, 1.14), (0.0505, 1.60), (0.0470, 2.20), (0.0445, 2.58), (0.046, 2.585),
                               (0.046, 2.61)], n=24)
    lathe(g, (0, BY, 0), 'z', [(0.044, 2.605), (0.050, 2.61), (0.054, 2.625), (0.072, 2.885), (0.0745, 2.897), (0.073, 2.91), (0.061, 2.91),
                               (0.026, 2.66), (0.0185, 2.655), (0.0185, 2.62)], D, STEEL, n=28, closed=True)
    with g.lvl(1):
        beta = math.atan2(0.018, 0.26)
        for k in range(6):
            a = 2 * math.pi * k / 6
            r0 = 0.0632
            box(g, (r0 * math.cos(a), BY + r0 * math.sin(a), 2.78), (0.004, 0.011, 0.17), 0x0E0F10, BLACK, M=Rz(a) @ Ry(beta))
    WEAR_SRC.append(((0.0, BY + 0.15, -0.245), 0.04))


# ================================================================ nişangâh kolu (lp0): davulun ekseninde paralel döner
def sight(g):
    lp = g.parallel(PS)
    px, py, pz = PS
    with g.part(lp):
        # Göbek (davulun dış yüzünde) ve S biçimli döküm kol (arkadan bakınca S: ortası dışa kabarık)
        lathe(g, (0, py, pz), 'x', [(0.0, -0.52), (0.046, -0.52), (0.048, -0.528), (0.046, -0.545), (0.0, -0.545)], n=18)
        arm = [(px - 0.06, py + 0.0, pz + 0.0), (px - 0.078, py + 0.04, pz + 0.06), (px - 0.072, py + 0.075, pz + 0.14),
               (px - 0.045, py + 0.085, pz + 0.215)]
        sweep(g, bend(arm, 0.04, 3), [(-0.022, -0.03), (0.022, -0.03), (0.022, 0.03), (-0.022, 0.03)], up=(1, 0, 0))
        with g.lvl(1):
            box(g, (px - 0.098, py + 0.05, pz + 0.10), (0.004, 0.045, 0.07), bev=0.0015)
        # Başlık: gövde, dışta iki kadran, önde pencere, arkada göz merceği ve lastik göz kapağı, tepede mantar topuz
        hc = Vector((px, py + 0.08, pz + 0.33))
        box(g, tuple(hc), (0.13, 0.16, 0.24), bev=0.014)
        box(g, (hc.x - 0.067, hc.y - 0.01, hc.z + 0.02), (0.006, 0.12, 0.18), bev=0.002)
        for k, dz in enumerate((-0.03, 0.06)):
            gauge(g, (hc.x - 0.0705, hc.y + 0.03, hc.z + dz), (-1, 0, 0), (0, 1, 0), 0.022, None, PAINT, needle=0.4 + 0.9 * k, lvl=1)
        with g.lvl(1):
            knob(g, (hc.x - 0.07, hc.y - 0.045, hc.z + 0.07), (-1, 0, 0), 0.016, 0.014)
            knob(g, (hc.x - 0.07, hc.y - 0.045, hc.z - 0.06), (-1, 0, 0), 0.012, 0.012)
        box(g, (hc.x + 0.01, hc.y + 0.01, hc.z + 0.121), (0.075, 0.06, 0.004), D, STEEL)
        box(g, (hc.x + 0.01, hc.y + 0.01, hc.z + 0.1235), (0.06, 0.045, 0.002), GLASS_C, GLASS)
        ep = Vector((hc.x + 0.03, hc.y + 0.0, hc.z - 0.12))
        cylp(g, tuple(ep), tuple(ep + Vector((0, 0, -0.04))), 0.017, BLACK_C, BLACK, n=14)
        lathe(g, tuple(ep + Vector((0, 0, -0.04))), 'z', [(0.013, 0.0), (0.019, -0.012), (0.024, -0.03), (0.021, -0.032), (0.016, -0.014),
                                                         (0.011, 0.0)], RUBBER_C, RUBBER, n=14, closed=True)
        cyl(g, tuple(ep + Vector((0, 0, -0.039))), 0.012, 0.002, 'z', GLASS_C, GLASS, n=12)
        cylp(g, (hc.x, hc.y + 0.08, hc.z - 0.02), (hc.x, hc.y + 0.125, hc.z - 0.02), 0.007, D, STEEL, n=8)
        lathe(g, (hc.x, hc.y + 0.125, hc.z - 0.02), 'y', [(0.0, 0.0), (0.028, 0.0), (0.032, 0.006), (0.026, 0.014), (0.0, 0.016)], n=16)
    WEAR_SRC.append(((hc.x, hc.y + 0.13, hc.z - 0.02), 0.04))


# ================================================================ bağlantılar: denge silindirleri
def links(g):
    for s in (1, -1):
        la, lb, info = strut(g, (s * SX, SA_Y, SA_Z), (s * SX, TY + BRY, TZ + BRZ), 0.042, 0.018, eye=0.030, bands=2, n=20)
        print('AA37 DENGE', s, ' '.join(f'{k}={v:.3f}' for k, v in info.items()))


# ================================================================ kurulum
def build(g):
    del WEAR_SRC[:]
    del RUST_SRC[:]
    with g.part('base'):
        counted(g, platform)
        counted(g, lock_rod)
        counted(g, ground)
    with g.part('yaw'):
        counted(g, carriage)
        counted(g, right_drive)
        counted(g, shield)
        counted(g, layer_seat)
        counted(g, pedal_gear)
        counted(g, left_side)
        counted(g, rear_tray)
        for s in (1, -1):
            counted(g, comp_clevis, s)
        counted(g, pinion_box)
        tag1(g, (WX1 + 0.0005, 0.545, -0.36), (1, 0, 0), (0, 1, 0), 0.10, 0.06, lvl=1)
    with g.part('pitch'):
        counted(g, cradle)
    with g.part('recoil'):
        with g.at(Tr(0, 0, -GERI)):
            counted(g, piece)
    counted(g, links)
    counted(g, sight)
    report_tris('AA37')


# ================================================================ boya kancası
def paint(P):
    lin = P.lin_hex
    C = P.C
    x, y, z = P.x, P.y, P.z
    cov = P.cover
    fbm = P.fbm
    pid = P.pid
    PAINTc = P.cls == P.K.PAINT
    ID_B, ID_Y, ID_P, ID_R = (P.PID.get(k, i + 1) for i, k in enumerate(('base', 'yaw', 'pitch', 'recoil')))

    def ss(a, b, t):
        t = np.clip((t - a) / (b - a), 0, 1)
        return t * t * (3 - 2 * t)

    rr = np.sqrt(x * x + z * z)
    F1 = fbm(x * 0.9 + 3.1, y * 1.3 + 1.7, z * 0.9 + 8.2, 3)
    fine = fbm(x * 24 + 1.3, y * 24 + 7.1, z * 24 + 2.9, 2)
    # ---- Dunkelgrau: püskürtmenin hafif ton farkı (büyük yumuşak lekeler); güneşte solmuş üst yüzler biraz açık ve griye kaçar
    tone = (0.95 + 0.10 * F1 + 0.04 * (P.n2 - 0.5))[..., None]
    C = np.where(PAINTc[..., None], C * tone, C)
    sun = ss(0.35, 0.95, P.ny) * 0.07 * PAINTc
    C = P.mix(C, lin(0x6B6E6A) * (C.mean(-1, keepdims=True) / max(lin(BOYA).mean(), 1e-4)), sun)
    # ---- platform: üst yüzde ayak izi gibi yer yer aşınmış boya ve toz, kirişlerin dibinde ve köşe yuvalarında çamur
    base = cov & (pid == ID_B) & (rr < 2.0)
    mudN = fbm(x * 7 + 1, y * 7 + 3, z * 7 + 5, 3)
    wetM = P.mix(lin(0x3B3126), lin(MUD), ss(0.3, 0.75, fine))
    dryM = P.mix(lin(0x7B6E58), lin(0x948870), ss(0.4, 0.8, fine))
    ml = 0.07 + 0.05 * (mudN - 0.5)
    below = ss(ml + 0.03, ml - 0.03, y) * base
    amt = np.clip(below * (0.75 + 0.25 * mudN), 0, 0.9)
    C = P.mix(C, P.mix(dryM, wetM, ss(ml - 0.01, ml - 0.06, y)[..., None]), amt)
    crust = np.exp(-((y - ml - 0.02) / 0.025) ** 2) * (fine > 0.4) * base * (1 - below)
    C = P.mix(C, dryM, 0.55 * crust)
    P.H = P.H + 0.0008 * (amt + crust) * (mudN - 0.35)
    P.GL = P.GL * (1 - 0.6 * np.clip(amt + crust, 0, 1))
    top = base & (P.ny > 0.7) & (y > 0.3) & PAINTc
    walk = top * (0.35 + 0.65 * fbm(x * 6 + 2, y, z * 6 + 4, 3)) * ss(0.5, 0.75, fbm(x * 2.2, y, z * 2.2 + 3, 2))
    C = P.mix(C, P.mix(lin(DUST), lin(0x6A6052), ss(0.4, 0.8, fine)[..., None]), np.clip(walk * 0.55, 0, 0.55))
    # ---- güverte ve basamakta yürüme yolları: boya incelmiş, kenarda toz
    deck = cov & (pid == ID_Y) & (P.ny > 0.8) & (y > 0.43) & (y < 0.50) & PAINTc
    wk = deck * (0.4 + 0.6 * fbm(x * 8 + 5, y, z * 8 + 1, 3)) * ss(0.3, 0.9, rr)
    C = P.mix(C, P.mix(lin(PRIMER), lin(0x6E6E68), ss(0.5, 0.85, P.hi)[..., None]), np.clip(wk * 0.45, 0, 0.45))
    C = P.mix(C, lin(DUST), np.clip(deck * ss(0.75, 1.0, rr) * 0.5 * fbm(x * 4, y, z * 4 + 5, 3) * 1.4, 0, 0.5))
    # ---- el değen yerler: el çarkı jantları ve tutamakları parlamış çelik, oturak kenarları ve basamak aşınmış boya
    for (pc, rad) in WEAR_SRC:
        if rad <= 0:
            continue
        d_ = np.sqrt((x - pc[0]) ** 2 + (y - pc[1]) ** 2 + (z - pc[2]) ** 2)
        w_ = np.clip(1 - d_ / rad, 0, 1) * (0.55 + 0.45 * P.hi) * cov * PAINTc
        C = P.mix(C, P.mix(lin(PRIMER), lin(0x77797A), ss(0.45, 0.85, w_)[..., None]), np.clip(w_ * 1.3, 0, 0.8))
        P.GL = P.GL + 0.25 * w_
    # El çarkı jantları (torus): elin değdiği dış yüz parlamış metal; kollar ve göbek boyalı kalır
    for (hc, R) in (((-0.48, 1.18, -0.50), 0.185), ((-0.61, 1.21, -0.50), 0.185)):
        dyz = np.sqrt((y - hc[1]) ** 2 + (z - hc[2]) ** 2)
        rimm = cov & (pid == ID_Y) & (np.abs(x - hc[0]) < 0.022) & (np.abs(dyz - R) < 0.019) & PAINTc
        pol = rimm & (fbm(x * 30, y * 30, z * 30, 2) > 0.32)
        P.cls[pol] = P.K.BRIGHT
        C = np.where(pol[..., None], lin(0x8E9296) * (0.8 + 0.3 * P.hi[..., None]), C)
        C = np.where((rimm & ~pol)[..., None], P.mix(C, lin(PRIMER), 0.45), C)
    # ---- yağ: kızaklar, muylular, kelepçe, krikolar zaten g.oil'de; namlunun ceketinde ve kovanın altında akıntı
    mp = cov & np.isin(pid, [ID_P, ID_R])
    drip = mp & (np.abs(P.ny) < 0.6) & (y < TY + 0.12) & (z > -0.4) & (z < 1.0) & (fbm(x * 40, y * 3, z * 40, 2) > 0.58)
    C = np.where(drip[..., None], C * 0.55, C)
    P.GL = P.GL + 0.3 * drip
    # ---- alev gizleyiciden geriye yelpaze biçiminde is (namlunun üstünde ve yanlarında, geriye doğru azalır)
    ty_ = TY + BY
    dzm = 2.91 - z
    fan = cov & (pid == ID_R) & (z > 2.2) & (z < 2.93)
    rad_ = np.sqrt(x * x + (y - ty_) ** 2)
    soot = fan * np.clip(1 - dzm / 0.75, 0, 1) ** 1.3 * ss(0.03, 0.09, rad_ + 0.02) * (0.55 + 0.45 * fbm(x * 18, y * 18, z * 4, 3))
    soot = np.maximum(soot, fan * ss(2.70, 2.90, z) * 0.6)
    C = P.mix(C, lin(0x1A1814), np.clip(soot * 0.85, 0, 0.85))
    P.GL = P.GL * (1 - 0.7 * soot)
    # ---- pas akıntısı (köşe yuvaları, kutu menteşesi): dik yüzlerde aşağı
    vert = cov & (np.abs(P.ny) < 0.55)
    for (pc, wdt, L) in RUST_SRC:
        dy = pc[1] - y
        hx = np.sqrt((x - pc[0]) ** 2 + (z - pc[2]) ** 2)
        st = fbm(x * 30 + pc[0] * 7, y * 3, z * 30 + pc[2] * 7, 2)
        m_ = vert & (dy > -0.01) & (dy < L) & (hx < wdt * (0.7 + 0.8 * st)) & (hx < 0.3)
        a_ = np.clip(1 - dy / L, 0, 1) ** 1.3 * (st > 0.42) * 0.5
        C = np.where(m_[..., None], P.mix(C, lin(RUST) * (0.8 + 0.4 * P.hi[..., None]), a_), C)
    P.C = C
