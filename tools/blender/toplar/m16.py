# M16 Multiple Gun Motor Carriage (White Motor Co., kabul Mayıs 1943): M3 yarım paletli gövdesi, M45 Quadmount (Maxson), dört
# .50 M2 HB. Kaynaklar (ref/m16/kaynak.txt): TM 9-710 (1944) §3k (katlanır yan ve arka panellerin üst kenarında oyuk), ölçü
# tablosu (uzunluk vinçle 256 in, en 77 7/8 in), §31 yükleme (5.000 fişek, sandıklar), §185 M45; TM 9-223 şekilleri (AFV Database:
# M45 önden, arkadan üstten, tüfek bağlantısı; muylu tamburu, sol yay, nişangâh desteği, kontrol kolları, pilot lambası kutusu,
# koltuk, solenoid, şarj grubu, aküler, menteşeli zırh kapakları, Mk IX nişangâh); AFV Database M16 (yükseklik 103 in, zırh);
# fotoğraflar: TM 9-710 M16 sağ ön, sol arka, üstten; Virginia Museum of Military Vehicles M16 kulesi (arkadan); Rétromobile 2015.
# Ölçüler ve kararlar: cikti/m16/plan.md. Ortak gövde ve tüfek parçaları: _m3ht.py.
import os
import sys
import math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from toplar_kit import *
import _m3ht as H

BOYA = 0x544F3D        # Olive Drab No. 9 (ES 474; FS 595 33070)
PRIMER = 0x7A4632      # kırmızı kurşun astar (kenar aşınmasında)
RUST = 0x6B3B1F
DUST = 0x958B74        # açık kahve-gri yol tozu
MUD = 0x54483A
WEAR = 1.1             # cephede yıpranmış araç
BEVEL = 0.008
SOOT = 0.45
LOD_TRIS = (26000, 4600)

ZM = -0.36             # dönüş ekseni gövdede bojinin ortasının 0,36 m gerisinde (plan.md)
PITCH = (0.0, 2.18, 0.0)
# (x, dy, arka kapak dz, namlu ağzı dz): üst çift içte, alt çift dışta ve 0,13 m geride (TM 9-223 önden görünüş)
GUNS = [(0.47, 0.13, -0.40, 1.25), (-0.47, 0.13, -0.40, 1.25), (0.62, -0.15, -0.53, 1.12), (-0.62, -0.15, -0.53, 1.12)]
TIPS = [(x, dy, z1) for (x, dy, zb, z1) in GUNS]
TIP = TIPS[0]
ELEV = (-10.0, 90.0)   # AFV Database / TM 9-223: +90° .. -10°
RECOIL = (0.029, 0.029)

OPT = H.Opt(ZM, front='winch', panels=[(H.ZR, H.ZD - 0.005, (-1.02, -0.16))], rear_dip=True, rear_fold=54.5)
STAR = 0xD8D6CC        # beyaz yıldız (kirli beyaz)
STAR_SIDE = (-0.30, 1.31, 0.215)  # yan yıldız (düz): gövde z'si, y, yarıçap; TM 9-710 M16 sol yan fotoğrafından ölçüldü (~17 in)
STAR_HOOD = (3.10, 0.425)         # kaput: kesik çemberli yıldız, çemberin dış yarıçapı (32 in); Temmuz 1943'ten yatay yüzlerde yaygın
SIDE_RING = None                  # yanlarda çember yok
HOOD_RING = 'kesik'               # kaputta kalıp köprülü (kesik) çember

DX0, DX1, DR = 0.23, 0.40, 0.40   # muylu tamburu: iç ve dış yüz, yarıçap
CH_U = (0.555, 0.875, -0.08, 0.47, 0.075, 0.275)    # üst sandık (x0, x1, dy0, dy1, dz0, dz1): içte ve önde
CH_L = (0.715, 1.035, -0.425, 0.125, -0.24, -0.04)  # alt sandık: dışta ve geride
SH_Y0, SH_Y1, SH_R0, SH_R1, SH_A = 1.40, 2.30, 0.598, 0.56, 42.0   # ön zırh (konik)


# ================================================================ sabit kısım: kaide ve M45 tabanı
def m45_base(g):
    """Döşemeye cıvatalı sekizgen kaide (TM 9-710 §31: erzak kaidenin altında; arkada kapak), üstünde M45 tabanı (kısa davul,
    alt flanş cıvataları, önde artı işaretli kapak)."""
    y0 = H.FLOOR
    lathe(H.Drop(g, H.DOWN), (0, 0, 0), 'y', [(0.0, y0), (0.52, y0), (0.52, y0 + 0.02), (0.0, y0 + 0.02)], None, PAINT, n=32, closed=True)
    H.nut_ring(g, (0, y0 + 0.02, 0), (0, 1, 0), 0.49, 16, 0.024, washer=True)
    oct_ = [(0.47 * math.cos(math.radians(22.5 + 45 * k)), 0.47 * math.sin(math.radians(22.5 + 45 * k))) for k in range(8)]
    H.slab(H.Drop(g, H.UP), oct_, [], y0 + 0.02, 1.20, 'xz', inner=False)
    zf = -0.47 * math.cos(math.radians(22.5))
    boxr(g, -0.13, 0.13, 0.96, 1.14, zf - 0.008, zf, None, PAINT, bev=0.003)
    with g.lvl(1):
        H.hinge(g, (0.137, 1.05, zf - 0.010), (0, 1, 0), 0.009, 0.15, col=H.HINGE)
        H.handle_bar(g, (-0.10, 1.03, zf - 0.008), (-0.10, 1.08, zf - 0.008), (0, 0, -0.025), r=0.007, col=H.HAND)
        box(g, (-0.115, 1.12, zf - 0.012), (0.03, 0.02, 0.008), STEEL_C, STEEL, bev=0.002)
    with g.lvl(2):
        for k in range(8):
            a = math.radians(45 * k)
            for yy in (0.93, 1.17):
                H.rv(g, (0.434 * math.cos(a) * 0.999, yy, 0.434 * math.sin(a) * 0.999), (math.cos(a), 0, math.sin(a)), 0.007)
    lathe(g, (0, 0, 0), 'y', [(0.0, 1.20), (0.578, 1.20), (0.578, 1.22), (0.0, 1.22)], None, PAINT, n=32, closed=True)
    lathe(H.Drop(g, H.DOWN, H.UP), (0, 0, 0), 'y', [(0.0, 1.22), (0.575, 1.22), (0.575, 1.24), (0.56, 1.245), (0.56, 1.40), (0.0, 1.40)], None, PAINT, n=48)
    H.nut_ring(g, (0, 1.24, 0), (0, 1, 0), 0.567, 24, 0.018)
    with g.lvl(1):
        H.slab(g, [(-0.09, 1.26), (0.09, 1.26), (0.09, 1.37), (-0.09, 1.37)], [], 0.555, 0.566, 'xy', inner=False)
        box(g, (0, 1.315, 0.569), (0.10, 0.014, 0.006), None, PAINT, bev=0.002)
        box(g, (0, 1.315, 0.569), (0.014, 0.075, 0.006), None, PAINT, bev=0.002)
    with g.lvl(2):
        for (xx, yy) in ((-0.075, 1.27), (0.075, 1.27), (-0.075, 1.36), (0.075, 1.36)):
            H.rv(g, (xx, yy, 0.566), (0, 0, 1), 0.006)


def spare_chests(g):
    """Yedek sandıklar: savaş bölmesinde iki yanda raf üstünde üçer (TM 9-710 §31: 10 sandık, 5.000 fişek), raf demiri ve
    bağ kayışı; arka levhada levye."""
    with g.at(Tr(0, 0, -ZM)):
        for s in (1, -1):
            with g.at(Sc(s, 1, 1)):
                for k in range(3):
                    z0 = -1.585 + 0.255 * k
                    # yalnız öndekinin ön yüzü açıkta (ötekiler birbirine ve arka levhaya yaslı)
                    H.chest(g, 0.636, 0.954, H.SHELF + 0.002, H.SHELF + 0.552, z0, z0 + 0.20, faces=(1,) if k == 2 else ())
                # raf: iç kenar demiri, uç dikmeleri, sandıkların üstünden kayış
                boxr(g, 0.622, 0.634, H.SHELF + 0.30, H.SHELF + 0.32, -1.60, -0.80, None, PAINT, lvl=1)
                for zz in (-1.60, -0.80):
                    boxr(g, 0.622, 0.634, H.SHELF, H.SHELF + 0.32, zz - 0.012, zz + 0.012, None, PAINT, lvl=1)
                H.strap(g, [(0.636, H.SHELF + 0.34, -1.598), (0.636, H.SHELF + 0.34, -0.81)], w=0.035, t=0.004, col=CANVAS_C, cls=CANVAS, W=(0, 1, 0))
        # levye (arka levhanın iç yüzünde iki tutucuda)
        cylp(g, (-0.52, 1.10, H.ZR + H.T + 0.022), (0.46, 1.10, H.ZR + H.T + 0.022), 0.014, STEEL_C, STEEL, n=8)
        cylp(g, (0.46, 1.10, H.ZR + H.T + 0.022), (0.52, 1.09, H.ZR + H.T + 0.03), 0.010, STEEL_C, STEEL, n=8)
        with g.lvl(1):
            for xx in (-0.35, 0.30):
                boxr(g, xx - 0.02, xx + 0.02, 1.07, 1.13, H.ZR + H.T, H.ZR + H.T + 0.045, None, PAINT, bev=0.003)


# ================================================================ dönen kısım
def shield(g):
    """Konik ön zırh (1/4 in; AFV Database 0°-35°): dış yüz, alt ve üst kenar, yanlar bir ada, iç yüz ayrı ada; üst kenarın ortasında
    nişangâh oyuğu; iki menteşeli kapak, kapak tutucuları, alt kenarda perçin sırası."""
    t = 0.00635

    def r_at(y):
        return SH_R0 + (SH_R1 - SH_R0) * (y - SH_Y0) / (SH_Y1 - SH_Y0)

    def ytop(a):
        d = abs(math.degrees(a))
        if d <= 6.0:
            return 2.215
        if d >= 10.0:
            return SH_Y1
        return 2.215 + (SH_Y1 - 2.215) * (d - 6.0) / 4.0

    def P_(r, y, a):
        return (r * math.sin(a), y, r * math.cos(a))
    degs = sorted(set([round(-SH_A + 2 * SH_A * k / 28, 3) for k in range(29)] + [-10.0, -6.0, 6.0, 10.0]))
    degs = [d for i, d in enumerate(degs) if i == 0 or d - degs[i - 1] > 0.6]
    A = [math.radians(d) for d in degs]
    rows_o, rows_i, rows_t, rows_b = [], [], [], []
    for a in A:
        yt = ytop(a)
        rt = r_at(yt)
        rows_o.append([P_(SH_R0, SH_Y0, a), P_(r_at(1.85), 1.85, a), P_(rt, yt, a)])
        rows_i.append([P_(SH_R0 - t, SH_Y0, a), P_(r_at(1.85) - t, 1.85, a), P_(rt - t, yt, a)])
        rows_t.append([P_(rt, yt, a), P_(rt - t, yt, a)])
        rows_b.append([P_(SH_R0, SH_Y0, a), P_(SH_R0 - t, SH_Y0, a)])
    H.quad_strip(g, rows_o, out=lambda c: (c[0], 0.05, c[2]))
    H.quad_strip(g, rows_t, out=lambda c: (0, 1, 0))
    H.quad_strip(g, rows_b, out=lambda c: (0, -1, 0))
    for (a, s) in ((A[0], -1), (A[-1], 1)):
        H.quad_strip(g, [[P_(SH_R0, SH_Y0, a), P_(SH_R0 - t, SH_Y0, a)], [P_(r_at(SH_Y1), SH_Y1, a), P_(r_at(SH_Y1) - t, SH_Y1, a)]],
                     out=lambda c, a_=a, s_=s: (s_ * math.cos(a_), 0, -s_ * math.sin(a_)))
    H.quad_strip(g, rows_i, out=lambda c: (-c[0], -0.05, -c[2]))
    with g.lvl(2):
        for d in range(-38, 39, 7):
            a = math.radians(d)
            H.rv(g, P_(SH_R0 + 0.0005, 1.425, a), (math.sin(a), 0.06, math.cos(a)), 0.007)
    # menteşeli zırh kapakları: oyuğun iki yanında, geriye yatık (TM 9-223 "hinged armor doors")
    for s in (1, -1):
        a0, a1 = math.radians(s * 11), math.radians(s * 39)
        B1, B2 = P_(SH_R1 - 0.004, SH_Y1 + 0.004, a0), P_(SH_R1 - 0.004, SH_Y1 + 0.004, a1)
        T1, T2 = P_(SH_R1 - 0.030, SH_Y1 + 0.17, a0), P_(SH_R1 - 0.030, SH_Y1 + 0.155, a1)
        door(g, B1, B2, T2, T1)
        with g.lvl(1):
            for d in (17, 33):
                a = math.radians(s * d)
                H.hinge(g, P_(SH_R1 + 0.002, SH_Y1 + 0.006, a), (math.cos(a), 0, -math.sin(a)), 0.008, 0.07, knuckles=3, col=H.HINGE)
            # kapak tutucusu: kapağın iç yüzünden zırhın iç yüzüne çubuk
            a = math.radians(s * 25)
            cylp(g, P_(SH_R1 - 0.04, SH_Y1 + 0.10, a), P_(r_at(2.12) - 0.012, 2.12, a), 0.007, STEEL_C, STEEL, n=6)


def door(g, B1, B2, T2, T1, t=0.00635):
    """Menteşeli zırh kapağı: dış ve iç yüz ayrı adalar, kenarlar dış adada; üst kenarda kordon."""
    B1, B2, T2, T1 = (Vector(p) for p in (B1, B2, T2, T1))
    nrm = (B2 - B1).cross(T1 - B1).normalized()
    if nrm.z < 0:
        nrm = -nrm
    o = -nrm * t
    H.quad_strip(g, [[tuple(B1), tuple(B2)], [tuple(T1), tuple(T2)]], out=lambda c: tuple(nrm))
    H.quad_strip(g, [[tuple(T1), tuple(T2)], [tuple(T1 + o), tuple(T2 + o)]], out=lambda c: (0, 1, 0))
    for (P0, P1) in ((B1, T1), (B2, T2)):
        side = (P0 - (B1 + B2 + T1 + T2) / 4)
        side.y = 0
        H.quad_strip(g, [[tuple(P0), tuple(P1)], [tuple(P0 + o), tuple(P1 + o)]], out=lambda c, d=tuple(side): d)
    H.quad_strip(g, [[tuple(B1 + o), tuple(B2 + o)], [tuple(T1 + o), tuple(T2 + o)]], out=lambda c: tuple(-nrm))


def m45_yaw(g):
    """Dönen kule: taban kapağı ve ayak dayağı, muylu ayakları ve yatakları, yükseliş motoru ve pinyonu, nişancı koltuğu,
    kontrol kolları ve pilot lambası kutusu, ön zırh ve kapaklar, arkada şarj grubu (sağ) ve aküler (sol) (TM 9-223)."""
    # taban kapağı: üst yüz ve etek (iç yüz, alt halka, dış yüz) tek ada; altı açık (kaidenin davulunun üstüne biner)
    lathe(g, (0, 0, 0), 'y', [(0.578, 1.42), (0.578, 1.372), (0.588, 1.372), (0.588, 1.452), (0.58, 1.46), (0.0, 1.46)], None, PAINT, n=48)
    H.nut_ring(g, (0, 1.46, 0), (0, 1, 0), 0.55, 28, 0.017)
    with g.lvl(1):
        for k in range(16):
            a = 2 * math.pi * (k + 0.5) / 16
            box(g, (0.5895 * math.sin(a), 1.412, 0.5895 * math.cos(a)), (0.03, 0.07, 0.004), None, PAINT, M=Ry(a))
    # ayak dayağı
    tube(g, [(-0.24, 1.46, 0.20), (-0.24, 1.53, 0.24), (-0.16, 1.55, 0.31), (0.16, 1.55, 0.31), (0.24, 1.53, 0.24), (0.24, 1.46, 0.20)], 0.013, H.HAND, PAINT, n=8)
    for s in (1, -1):
        with g.at(Sc(s, 1, 1)):
            # muylu ayağı: dik levha, hafifletme deliği, alt takviye kutusu, yatak kovanı
            H.slab(g, [(-0.30, 1.46), (0.27, 1.46), (0.10, 2.25), (-0.10, 2.25)], [H.circle(-0.01, 1.72, 0.075, n=14)], 0.17, 0.195, 'zy')
            boxr(g, 0.12, 0.17, 1.46, 1.56, -0.28, 0.25, None, PAINT, bev=0.006)
            cyl(g, (0.2005, 2.18, 0.0), 0.075, 0.011, 'x', None, PAINT, n=20, bev=0.003)
            with g.lvl(2):
                H.nut_ring(g, (0.195, 2.18, 0.0), (1, 0, 0), 0.058, 6, 0.013)
                H.rv_line(g, (0.195, 1.49, -0.26), (0.195, 1.49, 0.23), 5, (1, 0, 0), r=0.007)
            # yükseliş motoru (tamburun altında, z boyunca), dişli kutusu ve pinyon (tamburun iç yüzündeki yayla)
            cylp(g, (0.245, 1.63, -0.34), (0.245, 1.63, -0.14), 0.05, None, PAINT, n=16, bev=0.006)
            cyl(g, (0.245, 1.63, -0.125), 0.028, 0.03, 'z', None, PAINT, n=12, bev=0.004)
            cylp(g, (0.218, 1.66, -0.30), (0.218, 1.80, -0.288), 0.022, None, PAINT, n=10)
            box(g, (0.205, 1.81, -0.285), (0.022, 0.05, 0.08), None, PAINT, bev=0.004)
            cyl(g, (0.219, 1.847, -0.280), 0.036, 0.02, 'x', STEEL_C, STEEL, n=14)
            with g.lvl(1):
                for k in range(12):
                    a = 2 * math.pi * k / 12
                    box(g, (0.219, 1.847 + 0.038 * math.sin(a), -0.280 + 0.038 * math.cos(a)), (0.02, 0.008, 0.008), STEEL_C, STEEL, M=Rx(-a))
            with g.lvl(2):
                cable(g, (0.245, 1.60, -0.34), (0.15, 1.50, -0.40), 0.03, 0.007)
    # nişancı koltuğu: direk, sac çanak, minder, eğik arkalık ve dayanağı
    cylp(g, (0, 1.46, -0.12), (0, 1.578, -0.12), 0.03, None, PAINT, n=10)
    boxr(g, -0.15, 0.15, 1.575, 1.595, -0.27, 0.02, None, PAINT, bev=0.008)
    box(g, (0, 1.62, -0.125), (0.28, 0.05, 0.27), LEATHER_C, LEATHER, bev=0.02, seg=2)
    with g.at(Tr(0, 1.645, -0.28) @ Rx(-0.20)):
        boxr(g, -0.13, 0.13, 0.0, 0.38, -0.02, 0.0, None, PAINT, bev=0.006)
        box(g, (0, 0.20, 0.02), (0.23, 0.30, 0.04), LEATHER_C, LEATHER, bev=0.015, seg=2)
    cylp(g, (0, 1.46, -0.34), (0, 1.66, -0.305), 0.02, None, PAINT, n=8)
    # kontrol kolonu, pilot lambası kutusu (kırmızı ve yeşil lamba), kollar, tetikler
    cylp(g, (0, 1.46, 0.13), (0, 1.60, 0.13), 0.03, None, PAINT, n=12)
    boxr(g, -0.09, 0.09, 1.60, 1.86, 0.075, 0.175, None, PAINT, bev=0.012)
    with g.lvl(1):
        cyl(g, (0.035, 1.80, 0.071), 0.011, 0.008, 'z', 0x7A1A12, GLASS, n=10)
        cyl(g, (-0.035, 1.80, 0.071), 0.011, 0.008, 'z', 0x1F5A2A, GLASS, n=10)
        for xx in (0.035, -0.035):
            torus(g, (xx, 1.80, 0.068), 'z', 0.013, 0.003, STEEL_C, STEEL, n=10, m=4)
        box(g, (0, 1.70, 0.072), (0.05, 0.03, 0.006), STEEL_C, STEEL)
    cylp(g, (-0.10, 1.90, 0.12), (0.10, 1.90, 0.12), 0.016, None, PAINT, n=10)
    box(g, (0, 1.885, 0.125), (0.07, 0.05, 0.06), None, PAINT, bev=0.008)
    for s in (1, -1):
        cylp(g, (s * 0.10, 1.90, 0.12), (s * 0.165, 1.90, 0.12), 0.018, BLACK_C, RUBBER, n=10)
        lever(g, (s * 0.135, 1.885, 0.112), (s * 0.135, 1.85, 0.085), 0.006, lvl=1)
    shield(g)
    # şarj grubu (sağ arka): motor bloğu, volan kapağı ve ip marşı (üstte), silindir ve kanatçıklar (içe bakan yan), depo, üreteç
    with g.at(Tr(-0.19, 1.46, -0.44)):
        boxr(H.Drop(g, H.DOWN), -0.11, 0.11, 0.0, 0.16, -0.08, 0.08, None, PAINT, bev=0.012)
        cyl(g, (-0.045, 0.185, -0.015), 0.062, 0.05, 'y', None, PAINT, n=20, bev=0.008)
        cyl(g, (-0.045, 0.214, -0.015), 0.022, 0.012, 'y', BLACK_C, BLACK, n=12)
        cylp(g, (-0.045, 0.22, -0.015), (-0.045, 0.235, 0.02), 0.006, BLACK_C, BLACK, n=6)
        cylp(g, (0.075, 0.185, -0.07), (0.075, 0.185, 0.07), 0.03, None, PAINT, n=14, bev=0.004)
        cyl(g, (0.075, 0.218, 0.04), 0.012, 0.012, 'y', STEEL_C, STEEL, n=8)
        cylp(g, (0.11, 0.07, -0.06), (0.15, 0.07, -0.06), 0.032, 0x3A3B3C, STEEL, n=12)
        with g.lvl(1):
            for k in range(5):
                box(g, (0.152, 0.035 + 0.016 * k, -0.06), (0.004, 0.008, 0.07), 0x3A3B3C, STEEL)
            for k in range(6):
                box(g, (-0.045 + 0.064 * math.cos(math.pi * k / 3), 0.185, -0.015 + 0.064 * math.sin(math.pi * k / 3)), (0.008, 0.03, 0.008), None, PAINT)
        cylp(g, (-0.06, 0.07, 0.08), (-0.06, 0.07, 0.14), 0.055, None, PAINT, n=16, bev=0.006)
        cyl(g, (0.11, 0.12, 0.06), 0.016, 0.06, 'x', 0x4A3A30, STEEL, n=8)
    # aküler (sol arka): açık kutu, iki 6 V akü, kutup başları, bağlama demiri
    with g.at(Tr(0.17, 1.46, -0.44)):
        boxr(H.Drop(g, H.DOWN), -0.10, 0.10, 0.0, 0.17, -0.08, 0.08, None, PAINT, bev=0.004)
        for zz in (-0.04, 0.04):
            boxr(g, -0.085, 0.085, 0.17, 0.182, zz - 0.034, zz + 0.034, 0x1C1C1D, BLACK)
            with g.lvl(1):
                for xx in (-0.055, 0.055):
                    cyl(g, (xx, 0.19, zz), 0.011, 0.018, 'y', 0x5A5C5E, STEEL, n=8)
        boxr(g, -0.10, 0.10, 0.183, 0.193, -0.006, 0.006, STEEL_C, STEEL, lvl=1)
    with g.lvl(2):
        cable(g, (0.115, 1.66, -0.40), (0.06, 1.70, 0.12), 0.10, 0.008)
        cable(g, (-0.13, 1.645, -0.36), (-0.06, 1.70, 0.12), 0.10, 0.008)


# ================================================================ yükselen kısım (muylu ekseninde)
def drum(g):
    """Muylu tamburu (TM 9-223 "trunnion assembly"): kapalı tambur, kenar flanşları; iç yüzde göbek ve yükseliş yayı (arka yarı:
    -10°..+90° boyunca pinyonla kavrar); dış yüzde üst tüfeğin beşik levhası ve alt tüfeğin kolu."""
    cyl(g, ((DX0 + DX1) / 2, 0, 0), DR, DX1 - DX0, 'x', None, PAINT, n=48, bev=0.012)
    with g.lvl(1):
        for xx in (DX0 + 0.006, DX1 - 0.006):
            torus(g, (xx, 0, 0), 'x', DR, 0.006, None, PAINT, n=48, m=4)
    cyl(g, (0.218, 0, 0), 0.065, 0.024, 'x', None, PAINT, n=18, bev=0.005)
    gear_sector(g, (0.219, 0, 0), 'x', DR - 0.005, 0.02, math.radians(-60), math.radians(40), 26, 0.018, STEEL_C, STEEL, web=0.335)
    with g.lvl(2):
        H.nut_ring(g, (0.206, 0, 0), (-1, 0, 0), 0.042, 6, 0.013)
        for d in range(0, 360, 20):
            a = math.radians(d)
            H.rv(g, (DX1, 0.37 * math.sin(a), 0.37 * math.cos(a)), (1, 0, 0), 0.007)
            if not (-75 <= ((d + 180) % 360) - 180 <= 55):
                H.rv(g, (DX0, 0.37 * math.sin(a), 0.37 * math.cos(a)), (-1, 0, 0), 0.007)
    # üst tüfek beşiği: dış yüze perçinli levha, gövdenin altında iki pabuç ve dik tespit pimleri (TM 9-223: ön ve arka pim)
    H.slab(g, [(-0.36, 0.02), (0.22, 0.02), (0.25, 0.10), (0.22, 0.20), (-0.30, 0.22), (-0.36, 0.12)], [], DX1, DX1 + 0.015, 'zy', inner=False)
    for zz in (-0.27, 0.13):
        boxr(g, DX1 + 0.015, 0.50, 0.035, 0.057, zz - 0.03, zz + 0.03, None, PAINT, bev=0.004)
        cylp(g, (0.47, 0.018, zz), (0.47, 0.062, zz), 0.008, STEEL_C, STEEL, n=8)
        with g.lvl(1):
            cylp(g, (0.47, 0.012, zz), (0.50, 0.005, zz), 0.004, STEEL_C, STEEL, n=6)
    with g.lvl(2):
        H.rv_line(g, (DX1 + 0.015, 0.05, -0.32), (DX1 + 0.015, 0.05, 0.20), 6, (1, 0, 0), r=0.006)
        H.rv_line(g, (DX1 + 0.015, 0.19, -0.27), (DX1 + 0.015, 0.19, 0.18), 5, (1, 0, 0), r=0.006)
    # alt tüfek kolu (kutu kiriş), beşik levhası, pabuçlar ve pimler
    boxr(g, DX1, 0.548, -0.185, -0.115, -0.30, 0.02, None, PAINT, bev=0.008)
    H.slab(g, [(-0.48, -0.235), (0.04, -0.235), (0.04, -0.065), (-0.48, -0.065)], [], 0.548, 0.565, 'zy')
    for zz in (-0.40, 0.0):
        boxr(g, 0.565, 0.65, -0.248, -0.227, zz - 0.03, zz + 0.03, None, PAINT, bev=0.004)
        cylp(g, (0.62, -0.262, zz), (0.62, -0.222, zz), 0.008, STEEL_C, STEEL, n=8)
    with g.lvl(2):
        H.rv_line(g, (0.565, -0.215, -0.45), (0.565, -0.215, 0.01), 5, (1, 0, 0), r=0.006)
        H.rv_line(g, (0.565, -0.085, -0.45), (0.565, -0.085, 0.01), 5, (1, 0, 0), r=0.006)


def m45_pitch(g):
    """İki tambur, dört M2 HB gövdesi, dört 200'lük sandık (üstteki içte ve önde, alttaki dışta ve geride; VMMV M16 ve TM 9-223
    üstten görünüş), sandık tepsileri ve askıları, besleme olukları, boş kovan olukları, nişangâh desteği ve Mk IX."""
    for s in (1, -1):
        with g.at(Sc(s, 1, 1)):
            drum(g)
            ux0, ux1, uy0, uy1, uz0, uz1 = CH_U
            lx0, lx1, ly0, ly1, lz0, lz1 = CH_L
            H.chest(g, ux0, ux1, uy0, uy1, uz0, uz1, throat=-1)
            H.chest(g, lx0, lx1, ly0, ly1, lz0, lz1, throat=-1)
            # üst sandık: dış tepsi ve tamburdan gelen askı demiri
            boxr(g, 0.68, ux1, uy0 - 0.013, uy0, uz0 - 0.01, uz1 + 0.01, None, PAINT, bev=0.003)
            boxr(g, DX1, 0.70, uy0 - 0.016, uy0 - 0.004, 0.215, 0.265, None, PAINT, bev=0.003)
            # alt sandık: tepsi ve alt beşikten askı
            boxr(g, lx0, lx1 + 0.005, ly0 - 0.013, ly0, lz0 - 0.01, lz1 + 0.01, None, PAINT, bev=0.003)
            cylp(g, (0.565, -0.235, -0.26), (0.735, -0.431, -0.24), 0.012, None, PAINT, n=8)
            cylp(g, (0.735, -0.431, -0.24), (0.735, -0.431, -0.05), 0.010, None, PAINT, n=8, lvl=1)
            # besleme olukları (sandığın iç yüzünden gövdenin besleme ağzına)
            boxr(g, 0.525, ux0, 0.155, 0.205, -0.07, 0.20, None, PAINT, bev=0.003)
            boxr(g, 0.675, lx0, -0.125, -0.075, -0.21, -0.07, None, PAINT, bev=0.003)
            # boş kovan olukları (gövdelerin altında)
            with g.lvl(1):
                boxr(g, 0.435, 0.505, -0.03, 0.055, -0.05, 0.05, None, PAINT, bev=0.003)
                boxr(g, 0.585, 0.655, -0.31, -0.23, -0.18, -0.08, None, PAINT, bev=0.003)
    for (x, dy, zb, z1) in GUNS:
        H.m2_receiver(g, x, dy, zb, feed=1 if x > 0 else -1)
    # nişangâh desteği (tamburların arasında boru) ve Mk IX yansıtmalı nişangâh
    cylp(g, (-DX0, 0.10, 0.34), (DX0, 0.10, 0.34), 0.022, None, PAINT, n=12)
    box(g, (0, 0.13, 0.34), (0.07, 0.05, 0.06), None, PAINT, bev=0.006)
    with g.at(Tr(0, 0.17, 0.35)):
        box(g, (0, 0.0, 0.0), (0.07, 0.05, 0.12), BLACK_C, BLACK, bev=0.006)
        cyl(g, (0, -0.005, -0.068), 0.024, 0.02, 'z', BLACK_C, BLACK, n=12)
        box(g, (0, 0.05, 0.012), (0.075, 0.07, 0.004), 0x8C979E, GLASS, M=Rx(-0.6))
        box(g, (0.0, 0.032, 0.046), (0.08, 0.06, 0.006), BLACK_C, BLACK, M=Rx(-0.2), lvl=1)
        with g.lvl(2):
            cable(g, (0, -0.02, -0.075), (0.0, -0.10, -0.12), 0.02, 0.005)


def m45_recoil(g):
    for (x, dy, zb, z1) in GUNS:
        H.m2_barrel(g, x, dy, zb + 0.60, z1)


def build(g):
    with g.part('base'):
        H.hull(g, OPT)
        m45_base(g)
        spare_chests(g)
    with g.part('yaw'):
        m45_yaw(g)
    with g.part('pitch'):
        m45_pitch(g)
    with g.part('recoil'):
        m45_recoil(g)


# ================================================================ boya kancası
def paint(P):
    """Ortak boya kancası (_m3ht.weather): yıldızlar, çamur, toz, pas akıntıları, is, gizli yüzlerin ortam gölgesi."""
    import types
    H.weather(P, types.SimpleNamespace(**globals()))
