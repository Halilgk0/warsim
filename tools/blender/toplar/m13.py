# M13 Multiple Gun Motor Carriage (White Motor Co., kabul 27 Temmuz 1942): M3 yarım paletli gövdesi, M33 Maxson taretı, iki .50
# M2 HB. Kaynaklar (ref/m13/kaynak.txt): TM 9-710 (1944) §3i (M13: elektrikli taret, kendi şarj grubu, 360°; yanlarda ve arkada
# katlanır paneller; depolar kabinin hemen arkasında), §3k (M16 = M13 + M45 ve oyuklu paneller), §183 (M33: 0-55 °/s, en 6 ft),
# s. 21 (M13: 18.500 lb, 5 kişi); TM 9-223 şekilleri (M33 önden 3/4, sol yan, üstten, tüfek bağlantısı, şarj grubu, kontrol kolu,
# Mk 9 nişangâh); TM 9-1223 çizimi (M13 sol ön: kalkık paneller, yaylı kazık silindiri, tel kafesli farlar); M14 fotoğrafları (aynı
# M33, M5 gövdesinde); San Pietro fotoğrafı (Ocak 1944: yanda çember içinde yıldız). Ölçüler ve kararlar: cikti/m13/plan.md.
# Ortak gövde, M2 HB ve 200'lük sandık: _m3ht.py. M45'ten farklar: kapalı tamburlar yerine açık A çatıları ve parmaklı yükseliş
# yayları, iki tüfek yan yana (sandıklar dışta), kavisli alçak ön zırh, arkada çıkıntılı tabla üstünde şarj grubu ve aküler.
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
LOD_TRIS = (24000, 4400)

ZM = -0.36             # dönüş ekseni: M16'daki kaidenin yeri (TM 9-710 §3k "M13 M16 olur"); M14 yan fotoğrafında -0,32 (tahmin)
PITCH = (0.0, 2.05, 0.0)   # muylu: taban altının 0,75 m üstü (TM 9-223 sol yan, 382 px/m), taban altı y = 1,30
# (x, dy, arka kapak dz, namlu ağzı dz): iki tüfek yan yana, sandıkların iç yanında (TM 9-223 üstten); gövde 65 3/8 in
GUNS = [(0.49, 0.06, -0.36, 1.30), (-0.49, 0.06, -0.36, 1.30)]
TIPS = [(x, dy, z1) for (x, dy, zb, z1) in GUNS]
TIP = TIPS[0]
ELEV = (-10.0, 90.0)   # AFV Database / TM 9-223: +90° .. -10°
RECOIL = (0.029, 0.029)

# kalkık yan paneller ikişer parça (TM 9-1223 çizimi, M14 yan fotoğrafı, kullanıcının görselleri: ek yeri ~-0,24), oyuk yok; arka
# panel kalkık; önde kazık silindiri, farlarda tel kafes, sağ ön çamurlukta kamuflaj ağı
OPT = H.Opt(ZM, front='roller', panels=[(H.ZR, -0.245, None), (-0.235, H.ZD - 0.005, None)], rear_dip=False, raised=True,
            cage=True, net=True)
STAR = 0xD8D6CC        # beyaz yıldız (kirli beyaz)
STAR_SIDE = (-0.30, 1.33, 0.20)   # yan yıldız: gövde z'si, y, yarıçap (15 3/4 in); çember dışta 22 in (San Pietro fotoğrafı)
STAR_HOOD = (3.10, 0.425)         # kaput: kesik çemberli yıldız (M16 ile aynı; Temmuz 1943'ten yatay yüzlerde)
SIDE_RING = 'tam'                 # yanlarda düz (köprüsüz) çember
HOOD_RING = 'kesik'

YT = 1.645             # dönen tablanın üstü
DX_S = 0.31            # yükseliş yayının (sektör) ortası; kalınlık 0,02
SR = 0.33              # yayın diş ucu yarıçapı (TM 9-223 sol yan)
SA0, SA1 = math.radians(-119.0), math.radians(5.0)   # yay: düz aşağının 29° önünden 95° arkasına (yerel açı, arkadan yukarı)
FX0, FX1 = 0.355, 0.38          # A çatısı levhası
CX0, CX1 = 0.405, 0.435         # tüfek beşiği levhası
CH = (0.575, 0.895, -0.16, 0.39, -0.06, 0.14)   # sandık (x0, x1, dy0, dy1, dz0, dz1): tüfeğin dışında, muylunun hizasında
SH = (1.72, 2.00, 0.54, 0.40, 42.0)          # ön zırh: alt ve üst y, alt ve üst yarıçap, yarım açı


# ================================================================ sabit kısım: kaide, M33 tabanı, bölmedeki yükler
def m33_base(g):
    """Döşemeye cıvatalı sekizgen kaide (arkada kapak), üstünde M33 tabanı (TM 9-223 sol yan: kısa geniş davul, alt flanş, üstte
    radyal cıvatalı bant, sol arkada taban kapağı)."""
    y0 = H.FLOOR
    lathe(H.Drop(g, H.DOWN), (0, 0, 0), 'y', [(0.0, y0), (0.50, y0), (0.50, y0 + 0.02), (0.0, y0 + 0.02)], None, PAINT, n=32, closed=True)
    H.nut_ring(g, (0, y0 + 0.02, 0), (0, 1, 0), 0.475, 16, 0.024, washer=True)
    oct_ = [(0.44 * math.cos(math.radians(22.5 + 45 * k)), 0.44 * math.sin(math.radians(22.5 + 45 * k))) for k in range(8)]
    H.slab(H.Drop(g, H.UP), oct_, [], y0 + 0.02, 1.28, 'xz', inner=False)
    zf = -0.44 * math.cos(math.radians(22.5))
    boxr(g, -0.12, 0.12, 0.97, 1.19, zf - 0.008, zf, None, PAINT, bev=0.003)
    with g.lvl(1):
        H.hinge(g, (0.127, 1.08, zf - 0.010), (0, 1, 0), 0.009, 0.15, col=H.HINGE)
        H.handle_bar(g, (-0.09, 1.05, zf - 0.008), (-0.09, 1.10, zf - 0.008), (0, 0, -0.025), r=0.007, col=H.HAND)
    with g.lvl(2):
        for k in range(8):
            a = math.radians(45 * k)
            for yy in (0.93, 1.25):
                H.rv(g, (0.406 * math.cos(a) * 0.999, yy, 0.406 * math.sin(a) * 0.999), (math.cos(a), 0, math.sin(a)), 0.007)
    lathe(g, (0, 0, 0), 'y', [(0.0, 1.28), (0.47, 1.28), (0.47, 1.30), (0.0, 1.30)], None, PAINT, n=32, closed=True)
    # taban: alt flanş ve cıvataları, davul, dikey ek yerleri
    lathe(g, (0, 0, 0), 'y', [(0.0, 1.30), (0.455, 1.30), (0.455, 1.322), (0.0, 1.322)], None, PAINT, n=40, closed=True)
    H.nut_ring(g, (0, 1.322, 0), (0, 1, 0), 0.438, 24, 0.017, a0=0.07)
    lathe(H.Drop(g, H.DOWN, H.UP), (0, 0, 0), 'y', [(0.0, 1.322), (0.42, 1.322), (0.42, 1.57), (0.0, 1.57)], None, PAINT, n=48)
    with g.lvl(1):
        for d in (70.0, 160.0, 250.0, 340.0):
            a = math.radians(d)
            box(g, (0.4215 * math.sin(a), 1.446, 0.4215 * math.cos(a)), (0.03, 0.24, 0.004), None, PAINT, M=Ry(a))
    # üst bant (taretin oturduğu bilezik): radyal cıvata başları pullu, iri (fotoğrafta öne çıkar)
    lathe(g, (0, 0, 0), 'y', [(0.415, 1.57), (0.44, 1.57), (0.44, 1.622)], None, PAINT, n=48)
    for k in range(30):
        a = 2 * math.pi * (k + 0.5) / 30
        H.nut(g, (0.44 * math.cos(a), 1.596, -0.44 * math.sin(a)), (math.cos(a), 0, -math.sin(a)), 0.022, washer=True, lvl=1)
    # taban kapağı (sol arka): davulun üstünde kavisli levha, kenar cıvataları, tutamak
    lathe(g, (0, 0, 0), 'y', [(0.4205, 1.345), (0.4245, 1.345), (0.4245, 1.548), (0.4205, 1.548)], None, PAINT, n=10, closed=True,
          a0=math.radians(8), a1=math.radians(44))
    with g.lvl(2):
        for d in (10.0, 42.0):
            a = math.radians(d)
            for yy in (1.37, 1.447, 1.524):
                H.nut(g, (0.4245 * math.cos(a), yy, -0.4245 * math.sin(a)), (math.cos(a), 0, -math.sin(a)), 0.012)
    a = math.radians(26)
    H.handle_bar(g, (0.4245 * math.cos(a), 1.42, -0.4245 * math.sin(a)), (0.4245 * math.cos(a), 1.48, -0.4245 * math.sin(a)),
                 (0.024 * math.cos(a), 0, -0.024 * math.sin(a)), r=0.007, col=H.HAND)


def stowage(g):
    """Savaş bölmesindeki yükler (kullanıcının üstten görünüşü, M14 üstten fotoğrafları): sürücünün arkasında döşemede iki, iki
    yanda depoların arkasında rafta birer, arka köşelerde rafta birer yedek sandık; komutanın arkasında eşya sandığı ve üstünde
    sarılı branda; arka levhanın iç yüzünde levye."""
    S_ = H.SHELF
    with g.at(Tr(0, 0, -ZM)):
        # sürücünün arkasında (sol) döşemede iki sandık, alt ayak demiri ve üstten kayış
        for k, z0 in enumerate((0.75, 0.96)):
            H.chest(g, 0.22, 0.54, H.FLOOR, H.FLOOR + 0.55, z0, z0 + 0.20, faces=(-1,) if k == 0 else ())
        with g.lvl(1):
            boxr(g, 0.205, 0.555, H.FLOOR, H.FLOOR + 0.05, 0.735, 0.75, None, PAINT)
            boxr(g, 0.205, 0.22, H.FLOOR, H.FLOOR + 0.05, 0.735, 1.17, None, PAINT)
            H.strap(g, [(0.38, H.FLOOR + 0.30, 0.746), (0.38, H.FLOOR + 0.558, 0.746), (0.38, H.FLOOR + 0.558, 1.165),
                        (0.38, H.FLOOR + 0.40, 1.165)], w=0.035, t=0.004, col=CANVAS_C, cls=CANVAS, W=(1, 0, 0))
        for s in (1, -1):
            with g.at(Sc(s, 1, 1)):
                # depoların arkasında (rafın üstünde) ve arka köşede birer sandık; iç yanda dik tutucu ve kayış
                for (z0, fc) in ((0.25, (-1,)), (-1.62, (1,))):
                    H.chest(g, 0.636, 0.954, S_ + 0.002, S_ + 0.552, z0, z0 + 0.20, faces=fc)
                    with g.lvl(1):
                        for zz in (z0 - 0.012, z0 + 0.212):
                            if zz > H.ZR + H.T + 0.005:
                                boxr(g, 0.622, 0.634, S_, S_ + 0.33, zz - 0.006, zz + 0.006, None, PAINT)
                        H.strap(g, [(0.632, S_ + 0.20, z0 + 0.10), (0.632, S_ + 0.56, z0 + 0.10), (0.95, S_ + 0.56, z0 + 0.10)],
                                w=0.035, t=0.004, col=CANVAS_C, cls=CANVAS, W=(0, 0, 1))
        # eşya sandığı (komutanın arkasında): kapak kabine doğru menteşeli, arka yüzde mandal ve kulplar, köşe köşebentleri
        x0, x1, z0, z1, y1 = -0.54, 0.17, 0.92, 1.20, 1.33
        boxr(H.Drop(g, H.DOWN), x0, x1, H.FLOOR, y1 - 0.025, z0, z1, None, PAINT, bev=0.006)
        boxr(H.Drop(g, H.DOWN), x0 - 0.008, x1 + 0.008, y1 - 0.03, y1, z0 - 0.008, z1 + 0.008, None, PAINT, bev=0.005)
        with g.lvl(1):
            for xx in (x0 + 0.13, x1 - 0.13):
                H.hinge(g, (xx, y1 + 0.004, z1 + 0.004), (1, 0, 0), 0.008, 0.10, knuckles=3, col=H.HINGE)
                box(g, (xx, y1 - 0.055, z0 - 0.011), (0.04, 0.05, 0.012), STEEL_C, STEEL, bev=0.003)
                torus(g, (xx, y1 - 0.085, z0 - 0.018), 'x', 0.012, 0.004, STEEL_C, STEEL, n=8, m=4)
            for xx in (x0 + 0.24, x1 - 0.24):
                H.handle_bar(g, (xx - 0.06, y1 - 0.12, z0 - 0.002), (xx + 0.06, y1 - 0.12, z0 - 0.002), (0, 0, -0.022), r=0.007, col=H.HAND)
            for (xx, zz, sx, sz) in ((x0, z0, -1, -1), (x1, z0, 1, -1), (x0, z1, -1, 1), (x1, z1, 1, 1)):
                boxr(g, min(xx, xx + sx * 0.004), max(xx, xx + sx * 0.004), H.FLOOR + 0.02, y1 - 0.04, min(zz, zz - sz * 0.05),
                     max(zz, zz - sz * 0.05), None, PAINT)
                boxr(g, min(xx, xx - sx * 0.05), max(xx, xx - sx * 0.05), H.FLOOR + 0.02, y1 - 0.04, min(zz, zz + sz * 0.004),
                     max(zz, zz + sz * 0.004), None, PAINT)
        with g.lvl(2):
            H.rv_line(g, (x0 + 0.05, H.FLOOR + 0.04, z0 - 0.0005), (x1 - 0.05, H.FLOOR + 0.04, z0 - 0.0005), 6, (0, 0, -1), r=0.006)
        # sarılı branda (kabin örtüsü) sandığın üstünde, iki kayışla
        cyl(g, (-0.20, y1 + 0.075, 1.07), 0.075, 0.62, 'x', CANVAS_C, CANVAS, n=16, bev=0.02, pat=P_WEAVE)
        with g.lvl(1):
            for xx in (-0.40, 0.0):
                H.strap(g, [(xx, y1 + 0.002, 0.985), (xx, y1 + 0.11, 0.99), (xx, y1 + 0.153, 1.07), (xx, y1 + 0.11, 1.15), (xx, y1 + 0.002, 1.155)],
                        w=0.03, t=0.004, col=LEATHER_C, cls=LEATHER, W=(1, 0, 0))
            cyl(g, (0.115, y1 + 0.075, 1.07), 0.06, 0.012, 'x', 0x5E5A46, CANVAS, n=14, pat=P_WEAVE)
        # levye (arka levhanın iç yüzünde iki tutucuda)
        cylp(g, (-0.52, 1.10, H.ZR + H.T + 0.022), (0.46, 1.10, H.ZR + H.T + 0.022), 0.014, STEEL_C, STEEL, n=8)
        cylp(g, (0.46, 1.10, H.ZR + H.T + 0.022), (0.52, 1.09, H.ZR + H.T + 0.03), 0.010, STEEL_C, STEEL, n=8)
        with g.lvl(1):
            for xx in (-0.35, 0.30):
                boxr(g, xx - 0.02, xx + 0.02, 1.07, 1.13, H.ZR + H.T, H.ZR + H.T + 0.045, None, PAINT, bev=0.003)


# ================================================================ dönen kısım
def a_frame(g):
    """Yan çatı (TM 9-223 sol yan ve önden 3/4): tablaya oturan üçgen levha, ortası boş, dikey ara dikmesi; bacak kenarlarında
    flanş (U kesit görünür); tepede muylu yatağı. Yerel +x dışarı (çağıran aynalar)."""
    zf, ya, za = 0.235, 2.125, 0.075
    outline = [(zf, YT), (za, 2.09), (0.0, ya), (-za, 2.09), (-zf, YT)]
    hole = [(zf - 0.075, YT + 0.05), (0.035, 1.975), (-0.035, 1.975), (-zf + 0.075, YT + 0.05)]
    H.slab(g, outline, [hole], FX0, FX1, 'zy')
    H.slab(g, H.rect(-0.02, YT + 0.045, 0.02, 1.98), [], FX0 + 0.004, FX1 - 0.004, 'zy', inner=False)
    # bacak flanşları (lvl1): bacağın dış kenarı boyunca dik şerit
    with g.lvl(1):
        for sz in (1, -1):
            p0, p1 = (sz * zf, YT), (sz * za, 2.09)
            L = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
            th = math.atan2(p1[0] - p0[0], p1[1] - p0[1])
            nz, ny = (p1[1] - p0[1]) / L * sz, -(p1[0] - p0[0]) / L * sz
            c = (0.5 * (FX0 + FX1), 0.5 * (p0[1] + p1[1]) + ny * 0.003, 0.5 * (p0[0] + p1[0]) + nz * 0.003)
            box(g, c, (0.055, L * 0.96, 0.006), None, PAINT, M=Rx(th))
        # taban ayağı (tablaya cıvatalı pabuç)
        boxr(g, FX0 - 0.025, FX1 + 0.02, YT, YT + 0.012, -zf, zf, None, PAINT)
    with g.lvl(2):
        H.rv_line(g, (FX1 + 0.02, YT + 0.012, -zf + 0.03), (FX1 + 0.02, YT + 0.012, zf - 0.03), 5, (0, 1, 0), r=0.007)
        H.rv_line(g, (FX1, 1.80, 0.0), (FX1, 1.95, 0.0), 3, (1, 0, 0), r=0.006)
    # muylu yatağı: kovan, iç yüzde somun halkası, gres nipeli
    cyl(g, (0.3675, PITCH[1], 0.0), 0.07, 0.05, 'x', None, PAINT, n=20, bev=0.004)
    with g.lvl(2):
        H.nut_ring(g, (0.3425, PITCH[1], 0.0), (-1, 0, 0), 0.052, 6, 0.012)
        grease(g, (0.3675, PITCH[1] + 0.07, 0.0), (0, 1, 0))


def shield(g):
    """Kavisli alçak ön zırh (1/4 in): koni yüzü geriye yatık (TM 9-710 şekil 17, kullanıcının görselleri), alt kenarı nişancının
    dizlerinin üstünde (ayak dayağı altından geçer); dış ve iç yüz ayrı adalar; alt kenarda perçin sırası, üst kenarda kordon;
    tablaya iki payanda, A çatılarına iki köşebent."""
    t = H.T
    y0, y1, r0, r1, ha = SH

    def r_at(y):
        return r0 + (r1 - r0) * (y - y0) / (y1 - y0)

    def P_(r, y, a):
        return (r * math.sin(a), y, r * math.cos(a))
    A = [math.radians(-ha + 2 * ha * k / 24) for k in range(25)]
    ym = 0.5 * (y0 + y1)
    rows_o = [[P_(r_at(y0), y0, a), P_(r_at(ym), ym, a), P_(r_at(y1), y1, a)] for a in A]
    rows_i = [[P_(r_at(y0) - t, y0, a), P_(r_at(ym) - t, ym, a), P_(r_at(y1) - t, y1, a)] for a in A]
    rows_t = [[P_(r_at(y1), y1, a), P_(r_at(y1) - t, y1, a)] for a in A]
    rows_b = [[P_(r_at(y0), y0, a), P_(r_at(y0) - t, y0, a)] for a in A]
    H.quad_strip(g, rows_o, out=lambda c: (c[0], 0.3, c[2]))
    H.quad_strip(g, rows_t, out=lambda c: (0, 1, 0))
    H.quad_strip(g, rows_b, out=lambda c: (0, -1, 0))
    for (a, s) in ((A[0], -1), (A[-1], 1)):
        H.quad_strip(g, [[P_(r_at(y0), y0, a), P_(r_at(y0) - t, y0, a)], [P_(r_at(y1), y1, a), P_(r_at(y1) - t, y1, a)]],
                     out=lambda c, a_=a, s_=s: (s_ * math.cos(a_), 0, -s_ * math.sin(a_)))
    H.quad_strip(g, rows_i, out=lambda c: (-c[0], -0.3, -c[2]))
    with g.lvl(1):
        # üst kenar kordonu (lathe 'y' açısı +x'ten -z'ye: zırhın açısı a için a - 90°)
        torus(g, (0, y1 + 0.002, 0), 'y', r_at(y1) - t / 2, 0.0055, None, PAINT, n=24, m=4,
              a0=math.radians(-ha - 90), a1=math.radians(ha - 90))
    with g.lvl(2):
        for d in range(-38, 39, 8):
            a = math.radians(d)
            H.rv(g, P_(r_at(y0 + 0.025) + 0.0005, y0 + 0.025, a), (math.sin(a), 0.25, math.cos(a)), 0.007)
    for d in (-30, 30):
        a = math.radians(d)
        cylp(g, P_(r_at(1.78) - t - 0.008, 1.78, a), P_(0.43, YT, a), 0.012, None, PAINT, n=8)
        with g.lvl(1):
            box(g, P_(0.43, YT + 0.006, a), (0.05, 0.012, 0.04), None, PAINT, M=Ry(a))
    for s in (1, -1):
        a = math.radians(s * (ha - 2))
        p = P_(r_at(1.80) - t - 0.004, 1.80, a)
        cylp(g, p, (s * FX0, 1.80, 0.18), 0.011, None, PAINT, n=8)


def charger(g):
    """Şarj grubu (Briggs & Stratton Model 300; TM 9-223 şekli): motor bloğu, volan kapağı ve ip marşı (üstte), kanatlı silindir,
    depo, üreteç, susturucu."""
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
        # taşıma kolu
        H.handle_bar(g, (-0.07, 0.10, -0.078), (0.07, 0.10, -0.078), (0, 0, -0.045), r=0.008, col=H.HAND)
    cylp(g, (-0.06, 0.07, 0.08), (-0.06, 0.07, 0.14), 0.055, None, PAINT, n=16, bev=0.006)
    cyl(g, (0.11, 0.12, 0.06), 0.016, 0.06, 'x', 0x4A3A30, STEEL, n=8)


def m33_yaw(g):
    """Dönen kısım (TM 9-223): tabla, iki A çatısı ve muylu yatakları, yükseliş pinyonları ve ara mili, önde yükseliş motoru ve
    zincir kutusu, sağda dönüş motoru, ayak dayağı, nişancı koltuğu, kontrol kolu ve şalter kutusu, ön zırh; arkada çıkıntılı
    tablada bağlantı kutusu, şarj grubu (sağ), aküler (sol) ve tutamak."""
    # tabla: kalın disk, kenarı pahlı; üstte cıvata halkası
    lathe(g, (0, 0, 0), 'y', [(0.0, YT - 0.023), (0.443, YT - 0.023), (0.45, YT - 0.016), (0.45, YT), (0.0, YT)], None, PAINT, n=48, closed=True)
    H.nut_ring(g, (0, YT, 0), (0, 1, 0), 0.425, 24, 0.014, a0=0.13)
    for s in (1, -1):
        with g.at(Sc(s, 1, 1)):
            a_frame(g)
            # yükseliş pinyonu (yayın düz aşağının 5° önünde kavradığı yerde) ve yatağı
            yp, zp = PITCH[1] - 0.355 * math.cos(math.radians(5)), 0.355 * math.sin(math.radians(5))
            gear_ring(g, (DX_S, yp, zp), 'x', 0.028, 0.02, 10, 0.008, STEEL_C, STEEL, inner=0.012)
            boxr(g, 0.235, 0.27, YT, yp + 0.025, zp - 0.032, zp + 0.032, None, PAINT, bev=0.004)
            with g.lvl(2):
                H.nut(g, (0.2525, YT, zp - 0.022), (0, 1, 0), 0.012)
                H.nut(g, (0.2525, YT, zp + 0.022), (0, 1, 0), 0.012)
    cylp(g, (-0.30, PITCH[1] - 0.3537, 0.031), (0.30, PITCH[1] - 0.3537, 0.031), 0.014, STEEL_C, STEEL, n=8)
    # yükseliş motoru (önde, x boyunca yatık; TM 9-223 sol yan ve 3/4: ayak dayağının kökünde) ve zincir kutusu (ara mile)
    cylp(g, (0.06, 1.70, 0.28), (0.27, 1.70, 0.28), 0.055, None, PAINT, n=18, bev=0.006)
    cyl(g, (0.045, 1.70, 0.28), 0.035, 0.03, 'x', None, PAINT, n=12)
    boxr(g, 0.27, 0.31, YT, 1.775, 0.22, 0.34, None, PAINT, bev=0.006)
    boxr(g, 0.215, 0.255, 1.662, 1.738, 0.015, 0.27, None, PAINT, bev=0.008)
    with g.lvl(1):
        cyl(g, (0.311, 1.725, 0.28), 0.022, 0.006, 'x', None, PAINT, n=10)
        boxr(g, 0.10, 0.16, 1.70, 1.765, 0.24, 0.32, None, PAINT, bev=0.004)
    with g.lvl(2):
        H.nut_ring(g, (0.31, 1.725, 0.28), (1, 0, 0), 0.04, 4, 0.012, a0=0.78)
        cable(g, (0.13, 1.76, 0.25), (0.05, 1.66, -0.30), 0.06, 0.008)
    # dönüş motoru (sağda, koltuğun altında) ve dişli kutusu (tabanın dişli çemberine iner)
    cyl(g, (-0.17, YT + 0.055, -0.06), 0.046, 0.11, 'y', None, PAINT, n=16, bev=0.006)
    cylp(g, (-0.17, 1.705, -0.11), (-0.17, 1.705, -0.285), 0.046, None, PAINT, n=16, bev=0.005)
    with g.lvl(2):
        H.nut_ring(g, (-0.17, YT + 0.11, -0.06), (0, 1, 0), 0.034, 6, 0.010)
    # ayak dayağı (önde, tablanın önünden aşağı ve öne U boru)
    tube(g, [(0.29, 1.69, 0.30), (0.32, 1.655, 0.48), (0.26, 1.63, 0.58), (-0.26, 1.63, 0.58), (-0.32, 1.655, 0.48), (-0.29, 1.69, 0.30)],
         0.013, H.HAND, PAINT, n=8)
    boxr(g, -0.31, -0.27, YT, 1.72, 0.22, 0.34, None, PAINT, bev=0.006)
    # nişancı koltuğu: direk, sac çanak, minder, geriye yatık arkalık
    cylp(g, (0, YT, -0.12), (0, 1.778, -0.12), 0.03, None, PAINT, n=10)
    boxr(g, -0.16, 0.16, 1.775, 1.795, -0.28, 0.02, None, PAINT, bev=0.008)
    box(g, (0, 1.82, -0.13), (0.29, 0.05, 0.28), LEATHER_C, LEATHER, bev=0.02, seg=2)
    with g.at(Tr(0, 1.83, -0.275) @ Rx(-0.22)):
        boxr(g, -0.15, 0.15, -0.06, 0.34, -0.02, 0.0, None, PAINT, bev=0.006)
        box(g, (0, 0.18, 0.02), (0.26, 0.28, 0.04), LEATHER_C, LEATHER, bev=0.015, seg=2)
    with g.lvl(1):
        for sx in (0.12, -0.12):
            tube(g, [(sx, 1.785, -0.17), (sx, 1.785, -0.295), (sx, 1.999, -0.342)], 0.008, None, PAINT, n=6)
    # kontrol kolu (TM 9-223 şekli): destek direği, şalter kutusu (uyarı levhası, pano lambası, ateşleme ve taret şalterleri),
    # göbek ve iki koç boynuzu tutamak
    cylp(g, (0, YT, 0.21), (0, 1.862, 0.21), 0.025, None, PAINT, n=12)
    boxr(g, -0.075, 0.075, 1.86, 1.965, 0.165, 0.245, None, PAINT, bev=0.008)
    cylp(g, (0, 1.965, 0.205), (0, 1.99, 0.205), 0.02, None, PAINT, n=10)
    cyl(g, (0, 1.99, 0.205), 0.03, 0.08, 'x', None, PAINT, n=12, bev=0.004)
    for s in (1, -1):
        tube(g, [(s * 0.04, 1.99, 0.205), (s * 0.09, 2.0, 0.198), (s * 0.135, 2.035, 0.17), (s * 0.15, 2.07, 0.12)], 0.017, BLACK_C, RUBBER, n=8)
        with g.lvl(1):
            cyl(g, (s * 0.15, 2.085, 0.11), 0.009, 0.012, 'y', 0x8A2A1E, PAINT, n=8)
    with g.lvl(1):
        box(g, (0, 1.905, 0.1635), (0.115, 0.06, 0.003), 0x5E5A48, PAINT)
        cyl(g, (0.035, 1.975, 0.205), 0.009, 0.012, 'y', 0x7A1A12, GLASS, n=8)
        lever(g, (-0.04, 1.965, 0.185), (-0.04, 1.995, 0.17), 0.005, lvl=1)
        box(g, (0.0, 1.875, 0.161), (0.03, 0.02, 0.012), STEEL_C, STEEL)
    with g.lvl(2):
        cable(g, (0.0, 1.86, 0.19), (0.04, YT + 0.004, 0.05), 0.05, 0.008)
    shield(g)
    # arka tabla (tablanın arkasına çıkıntılı sac): bağlantı kutusu (koltuğun arkasında), şarj grubu (sağ), aküler (sol), tutamak.
    # Boy: TM 9-710 §183 tüm boy 72 in (1,83 m); TM 9-223 yan görünüşte en arka tutamak muylunun ~0,49 m gerisinde.
    boxr(g, -0.33, 0.33, YT - 0.012, YT - 0.002, -0.50, -0.30, None, PAINT, bev=0.004)
    with g.lvl(1):
        for xx in (-0.28, 0.28):
            boxr(g, xx - 0.02, xx + 0.02, YT - 0.06, YT - 0.012, -0.49, -0.37, None, PAINT)
    boxr(g, -0.075, 0.075, YT, 1.765, -0.355, -0.29, None, PAINT, bev=0.008)
    with g.lvl(1):
        for xx in (-0.045, 0.0, 0.045):
            cyl(g, (xx, 1.775, -0.322), 0.012, 0.02, 'y', STEEL_C, STEEL, n=8)
    with g.lvl(2):
        for (xx, yy) in ((-0.06, 1.66), (0.06, 1.66), (-0.06, 1.75), (0.06, 1.75)):
            H.rv(g, (xx, yy, -0.3553), (0, 0, -1), 0.005, STEEL_C, STEEL)
    with g.at(Tr(-0.215, YT - 0.002, -0.42)):
        charger(g)
    with g.at(Tr(0.20, YT - 0.002, -0.40)):
        boxr(H.Drop(g, H.DOWN), -0.10, 0.10, 0.0, 0.17, -0.08, 0.08, None, PAINT, bev=0.004)
        for zz in (-0.04, 0.04):
            boxr(g, -0.085, 0.085, 0.17, 0.182, zz - 0.034, zz + 0.034, 0x1C1C1D, BLACK)
            with g.lvl(1):
                for xx in (-0.055, 0.055):
                    cyl(g, (xx, 0.19, zz), 0.011, 0.018, 'y', 0x5A5C5E, STEEL, n=8)
        boxr(g, -0.10, 0.10, 0.183, 0.193, -0.006, 0.006, STEEL_C, STEEL, lvl=1)
    H.handle_bar(g, (-0.09, YT + 0.006, -0.50), (0.09, YT + 0.006, -0.50), (0, 0, -0.045), r=0.011, col=H.HAND, lvl=0)
    with g.lvl(2):
        cable(g, (0.145, 1.835, -0.36), (0.045, 1.775, -0.322), 0.05, 0.008)
        cable(g, (-0.13, 1.80, -0.42), (-0.045, 1.775, -0.322), 0.05, 0.008)
        cable(g, (0.05, 1.70, -0.289), (0.05, YT + 0.006, 0.19), 0.02, 0.008)


# ================================================================ yükselen kısım (muylu ekseninde)
def sector(g):
    """Yükseliş yayı (TM 9-223 "left sector"): göbek, beş kol, boyalı jant, çelik diş şeridi ve dişler."""
    cyl(g, (DX_S, 0, 0), 0.075, 0.045, 'x', None, PAINT, n=18, bev=0.005)
    lathe(g, (DX_S, 0, 0), 'x', [(0.268, -0.01), (0.304, -0.01), (0.304, 0.01), (0.268, 0.01)], None, PAINT, n=24, closed=True, a0=SA0, a1=SA1)
    gear_sector(g, (DX_S, 0, 0), 'x', SR, 0.018, SA0, SA1, 27, 0.016, STEEL_C, STEEL, web=0.302)
    for k in range(5):
        a = SA0 + (SA1 - SA0) * k / 4
        u = (-math.cos(a), math.sin(a))
        p = (math.sin(a), math.cos(a))
        hw = 0.019 if k in (0, 4) else 0.016
        poly = [(r * u[0] + q * hw * p[0], r * u[1] + q * hw * p[1]) for (r, q) in ((0.07, -1), (0.272, -1), (0.272, 1), (0.07, 1))]
        prism(g, poly, DX_S - 0.008, DX_S + 0.008, 'zy', None, PAINT, bev=0.003)
    with g.lvl(2):
        H.nut_ring(g, (DX_S + 0.0225, 0, 0), (1, 0, 0), 0.05, 6, 0.012)
        for k in range(1, 4):
            a = SA0 + (SA1 - SA0) * k / 4
            H.rv(g, (DX_S + 0.01, 0.286 * math.sin(a), -0.286 * math.cos(a)), (1, 0, 0), 0.006)


def m33_pitch(g):
    """Muylu milleri, iki yükseliş yayı, iki beşik (yatay ayar bloğu, dikey ayar çatalı, Edgewater bağlantısı), iki M2 HB gövdesi,
    iki 200'lük sandık (tüfeğin dışında; tepsi, askı, besleme oluğu), boş kovan olukları, nişangâh kolları ve çubuğu, Mk 9."""
    for s in (1, -1):
        with g.at(Sc(s, 1, 1)):
            cylp(g, (0.285, 0, 0), (CX0 + 0.002, 0, 0), 0.04, None, PAINT, n=14)
            sector(g)
            # beşik levhası (tüfeğin iç yanında), altta sandık askılarının kökü; arkada yatay ayar bloğu, önde dikey ayar çatalı
            H.slab(g, [(-0.32, -0.10), (-0.08, -0.10), (-0.06, -0.18), (0.14, -0.18), (0.20, -0.08), (0.20, 0.03), (0.12, 0.05),
                       (-0.28, 0.05), (-0.32, 0.01)], [H.circle(-0.20, -0.035, 0.03, n=12)], CX0, CX1, 'zy')
            with g.lvl(2):
                H.rv_line(g, (CX0, -0.07, -0.29), (CX0, -0.07, 0.17), 6, (-1, 0, 0), r=0.006)
                H.nut_ring(g, (CX0, 0, 0), (-1, 0, 0), 0.045, 6, 0.012)
            boxr(g, CX1, 0.545, -0.05, -0.011, -0.27, -0.19, None, PAINT, bev=0.004)
            with g.lvl(1):
                cylp(g, (0.545, -0.03, -0.23), (0.565, -0.03, -0.23), 0.007, STEEL_C, STEEL, n=8)
                cyl(g, (0.571, -0.03, -0.23), 0.014, 0.012, 'x', STEEL_C, STEEL, n=12, pat=P_KNURL)
            boxr(g, CX1, 0.545, -0.125, -0.011, 0.13, 0.21, None, PAINT, bev=0.006)
            with g.lvl(1):
                cyl(g, (0.5455, -0.07, 0.17), 0.02, 0.003, 'x', 0x1A1B1C, STEEL, n=10)
                lever(g, (0.548, -0.10, 0.20), (0.56, -0.13, 0.24), 0.005, lvl=1)
            # Edgewater bağlantısı: gövdenin önünde namlu yatağını saran kovan, iki bilezik, alt pabuç
            cyl(g, (0.49, 0.06, 0.29), 0.046, 0.13, 'z', None, PAINT, n=16, bev=0.006)
            with g.lvl(1):
                for zz in (0.245, 0.335):
                    torus(g, (0.49, 0.06, zz), 'z', 0.047, 0.004, None, PAINT, n=16, m=4)
                box(g, (0.49, 0.0, 0.27), (0.04, 0.05, 0.07), None, PAINT, bev=0.004)
            # sandık, tepsisi, askıları ve besleme oluğu (sandığın iç yüzündeki ağızdan gövdenin besleme ağzına)
            x0, x1, dy0, dy1, dz0, dz1 = CH
            H.chest(g, x0, x1, dy0, dy1, dz0, dz1, throat=-1)
            boxr(g, x0 - 0.005, x1 + 0.005, dy0 - 0.013, dy0, dz0 - 0.01, dz1 + 0.01, None, PAINT, bev=0.003)
            for (za, zb_) in ((dz0 + 0.02, dz0 + 0.08), (dz1 - 0.08, dz1 - 0.02)):
                boxr(g, CX1, x0, dy0 - 0.016, dy0 - 0.004, za, zb_, None, PAINT, bev=0.003)
            with g.lvl(1):
                boxr(g, x1 + 0.005, x1 + 0.017, dy0 - 0.013, dy0 + 0.20, 0.02, 0.06, None, PAINT)
            prism(g, [(x0 + 0.002, -0.142), (x0 + 0.002, -0.078), (0.554, 0.128), (0.543, 0.128), (0.543, 0.09), (x0 - 0.012, -0.142)],
                  -0.03, 0.09, 'xy', None, PAINT, bev=0.003)
            # boş kovan oluğu (gövdenin altında)
            with g.lvl(1):
                boxr(g, 0.455, 0.525, -0.10, -0.012, -0.02, 0.09, None, PAINT, bev=0.003)
            # nişangâh kolu: yayın göbeğinden öne ve yukarı
            tube(g, [(DX_S - 0.022, 0.02, 0.03), (0.288, 0.20, 0.13), (0.27, 0.30, 0.24)], 0.016, None, PAINT, n=8)
    for (x, dy, zb, z1) in GUNS:
        H.m2_receiver(g, x, dy, zb, feed=1 if x > 0 else -1)
    # nişangâh çubuğu ve Mk 9 yansıtmalı nişangâh (koruyucu kemerli), lamba kablosu
    cylp(g, (-0.27, 0.30, 0.24), (0.27, 0.30, 0.24), 0.017, None, PAINT, n=10)
    box(g, (0, 0.278, 0.262), (0.06, 0.04, 0.05), None, PAINT, bev=0.006)
    with g.at(Tr(0, 0.235, 0.30)):
        box(g, (0, 0.0, 0.0), (0.07, 0.05, 0.12), BLACK_C, BLACK, bev=0.006)
        cyl(g, (0, -0.005, -0.068), 0.024, 0.02, 'z', BLACK_C, BLACK, n=12)
        box(g, (0, 0.05, 0.012), (0.075, 0.07, 0.004), 0x8C979E, GLASS, M=Rx(-0.6))
        box(g, (0.0, 0.032, 0.046), (0.08, 0.06, 0.006), BLACK_C, BLACK, M=Rx(-0.2), lvl=1)
        with g.lvl(1):
            for xx in (-0.05, 0.05):
                tube(g, [(xx, 0.05, -0.05), (xx, 0.11, 0.0), (xx, 0.09, 0.07), (xx, 0.02, 0.085)], 0.006, None, PAINT, n=6)
        with g.lvl(2):
            cable(g, (0, -0.02, -0.075), (0.10, 0.06, -0.07), 0.03, 0.005)


def m33_recoil(g):
    for (x, dy, zb, z1) in GUNS:
        H.m2_barrel(g, x, dy, zb + 0.60, z1)


def build(g):
    with g.part('base'):
        H.hull(g, OPT)
        m33_base(g)
        stowage(g)
    with g.part('yaw'):
        m33_yaw(g)
    with g.part('pitch'):
        m33_pitch(g)
    with g.part('recoil'):
        m33_recoil(g)


# ================================================================ boya kancası
def paint(P):
    """Ortak boya kancası (_m3ht.weather): yıldızlar, çamur, toz, pas akıntıları, is, gizli yüzlerin ortam gölgesi."""
    import types
    H.weather(P, types.SimpleNamespace(**globals()))
