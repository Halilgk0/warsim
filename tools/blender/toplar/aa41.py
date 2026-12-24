# 8,8 cm Flak 41 çapraz platformunda (Sonderanhänger 202 arabaları çıkarılmış), ateş duruşunda: ayrıntılı model (2026-12-23).
# Düzen TTT36'nın (Tactical and Technical Trends no. 36, 1943) anlatımından ve TTT29'un "FIRING POSITION" çiziminden (ref 01:
# S/hava/cikti/aa41/_kirp/r01_alt.png, r01_ust.png), görünüş ve ayrıntı savaş dönemi fotoğraflarından (ref 03, 04, 11, 12) ve
# namlusuz Aberdeen topunun yan görünüşlerinden (ref 05, 07, 09); Lešany topu (ref 02, 08) yalnız sağ yandaki istasyonların
# yeri ve biçimi için (savaş sonrası alıcıları ve uzun dolduruşu kopyalanmadı). Plan ve tahminler S/hava/cikti/aa41/plan.md,
# rapor RAPOR.md.
#   - Platform (base): boyuna kutu kiriş ve ortasında geniş baklava (TTT36), baklavanın yan köşelerinde düşey pimli iki yan kol
#     ("D" pimli kilit), dört kol ucunda dikdörtgen tesviye tablası, vidası ve küçük tutamağı (ref 01), kolların yanındaki
#     yarıklardan çakılmış dört kazık, baklavanın ortasında yuvarlak taban levhası ve dişli sabit yatak halkası (yatay dönüş
#     dişlisi), arabaların bağlantı kulakları; yerde tek tek metal kovanlarda fişekler (biri açık), atılmış boş kovanlar, veri
#     kablosu ve prizi.
#   - Gövde (yaw): dönen halka (ref 05, 07: gövdenin altından taşan yuvarlak tabla), dikdörtgen taban levhası, iki üçgen yan
#     levha (2,8 m, önde 1,2 m; ağır eğik üst flanş; muylular arka uçta, kulak biçimli göbek ve yatak kapağı: ref 09), solda
#     muylu göbeğinin altında üç delikli kulak (ref 05, 07, 09), alçak arka duvar, alçak ön levha ve yürüyüş kelepçesi, içte iki
#     yatay yaylı dengeleyici gövdesi (bağlantı la0/la1).
#   - Kalkan (yaw): 1 × 1,5 m'lik iki 7 mm sac, aralarında 0,36 m namlu aralığı, üst 20 cm'si 30° geriye kıvrık, sağ sacda pencere
#     ve kalkık kapağı, menteşeli 0,78 m kanatlar (sağ 45°, sol 60° geride), arka berkitmeler, payandalar, aralığın alt levhası.
#   - Sağ ön (K2, yatay dönüş): dişli kutusu, ortak z milinde iki paralel el çarkı (ref 08: çarklar yandan ince görünür), üstte iki
#     kadranlı alıcı, arkasında yuvarlak kapaklı nişangâh dişli kutusu, kalkan penceresinden bakan dirsekli Z.F. 20 E dürbünü,
#     ayarlı oturak kolu, iki ayak dayanağı (sağdakinde ateşleme düğmesi, TTT36), "T" su terazisi, U tutamak; yatay dönüş pinyonu.
#   - Sağ arka (K1, yükseliş): dişli kutusu, büyük el çarkı (yan görünüşlerde yan levhanın üstünden görünen jant), arka yüzde
#     ikinci çark ve kadranı, direk üstünde iki kadranlı alıcı, iki oturak, yükseliş pinyonunun konik dişli kutusuna dikey mil,
#     nişangâha çapraz mil; sağ muylu ucunda yükseliş okuma kolu ve nişangâh okuma kolu (beşikle döner) ve çeyrek daire ölçeği.
#   - Sol (tapa ayar makinesi): yan levhanın ön dış yüzünde gövde, üst üste yatay iki tapa yuvası (ağızları arkaya), dış yüzde
#     volan, ön yüzde alıcı kadranı ve daire ölçeği (TTT36: tapacı arkaya bakar), önde tapacının oturağı.
#   - Beşik (pitch): muyluları taşıyan iki ağır yarım dirsek (TTT36), aralarında çapraz bağ ve altında yükseliş yayı (dişli
#     kenar), perçinli yan kirişli oluk beşik (ref 08), içinde fren silindiri, önde kalkan aralığından geçen kızak yatağı;
#     namlunun üstünde reküperatör ve dolduruş gövdesi (TTT36: arkada ağır üçgen dirsek, üstünde kadranlı nişangâh direği; önde
#     küçük kalkanı taşıyan hafif çerçeve), geri tepme göstergesi (700–1.190 mm, sağda), dengeleyici kulakları.
#   - Geri tepen kısım (recoil): kama yuvası ve yatay sürgülü kama (sağda kol), üstte kol ve köpek kavrama, altında fren kulağı ve
#     çubuğu, reküperatör piston kolu, ceket (kalkanın önünde ~1,25 m kalın kılıf: ref 01, 03, 12), emniyet bileziği, namlu
#     (ağız freni yok). Geri tepme 0°'de 1,19 m, 90°'de 0,70 m (TTT36 göstergesi 700–1.190 mm).
#   - Dengeleyiciler (la0/lb0 sol, la1/lb1 sağ): TTT36 "yan levhaların iç dibinde, beşiğin arkasına 11 telli halatlarla bağlı
#     büyük yaylar": la yay silindiri (önde muylulu), lb beşiğin arka kulağındaki çatal ve halat demeti (silindire girer).
# Boya RAL 7028 Dunkelgelb (Heer emri 18.2.1943; oyunun aa41 rengi structures.ts GUN_PAINT 0xA89668), astar RAL 8012. İşaret
# yok (belgeli işaret bulunmadı); zırh delici mermi siyah, ucu beyaz (TTT30).
import os
import sys
import math
import random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
from mathutils import Vector, Matrix  # noqa: E402
from toplar_kit import *  # noqa: E402,F401,F403
from _ek41q import *  # noqa: E402,F401,F403
import _ek41q as H  # noqa: E402


def rivet(g, c, normal, r, col=None, cls=PAINT, lvl=2):
    """Yuvarlak başlı perçin, basık kubbe (18 üçgen). Yanları eksenden 39° eğik: UV açılımında tek ada olur (yardımcınınki
    58° ile açı sınırında yedi adaya bölünüp dokuyu boş paylarla dolduruyordu)."""
    H._cnt('percin')
    FAST.append((tuple(g.world(c)), tuple(g.wdir(normal)), float(r), float(r) * 0.44, 1, cls == STEEL))
    lathe(g, (0, 0, 0), 'z', [(r, 0.0), (r * 0.70, r * 0.24), (0.0, r * 0.44)], col, cls, n=6, M=Tr(*c) @ frame(normal), lvl=lvl)


FAST = []              # somun ve perçinler (dünya yeri, yönü, taban yarıçapı, yüksekliği, tür, çelik mi; dinlenme duruşu):
#                        boya kancası dibine kir halkası, başına pas, dik yüzde altına kısa pas akıntısı koyar


def hexnut(g, c, normal, s, h=None, col=None, cls=PAINT, washer=True, lvl=2):
    """Yardımcının somunu; yeri boya kancası için kaydedilir (yardımcının bolt_ring/bolt_line'ı da buradan geçsin diye
    ikisi aşağıda yerelde yeniden yazıldı, yerleşim aynı)."""
    hh = h or s * 0.55
    FAST.append((tuple(g.world(c)), tuple(g.wdir(normal)), float(s) * (0.82 if washer else 0.577), float(hh) * (1.24 if washer else 1.0),
                 0, cls == STEEL))
    H.hexnut(g, c, normal, s, h=h, col=col, cls=cls, washer=washer, lvl=lvl)


def bolt_ring(g, c, axis, R, n, s, col=None, cls=PAINT, a0=0.0, lvl=2, washer=False):
    M = Tr(*c) @ frame(axis)
    for k in range(n):
        a = a0 + 2 * math.pi * k / n
        p = M @ Vector((R * math.cos(a), R * math.sin(a), 0))
        hexnut(g, p, M.to_3x3() @ Vector((0, 0, 1)), s, col=col, cls=cls, washer=washer, lvl=lvl)


def bolt_line(g, p0, p1, n, normal, s, col=None, cls=PAINT, lvl=2):
    p0, p1 = Vector(p0), Vector(p1)
    for k in range(n):
        hexnut(g, p0.lerp(p1, k / max(1, n - 1)), normal, s, col=col, cls=cls, washer=False, lvl=lvl)


BOYA = 0xA89668        # RAL 7028 Dunkelgelb
PRIMER = 0x5C3A2E      # RAL 8012 kırmızı-kahve astar
WEAR = 0.85
DUST = 0xA99A7E        # açık kumlu toz (Tunus ve İtalya cephesi)
MUD = 0x6E5A42
RUST = 0x7A4426
TY, TZ = 1.08, -1.30   # muylu ekseni: yerden 1,08 m (TTT36), gövdenin arka ucunda
BY = 0.20              # namlu ekseni muylunun 0,20 m üstünde
PITCH = (0.0, TY, TZ)
TIP = (0.0, BY, 6.50)  # namlu ağzı: kama yüzü 0,05 m geride, namlu 6,55 m (de.wiki 6,548 m)
ELEV = (-3.0, 90.0)    # TM-E, de.wiki
RECOIL = (1.19, 0.70)  # TTT36 göstergesi 700–1.190 mm: 0°'de uzun, 90°'de kısa
BEVEL = 0.009
SOOT = 0.001           # koşucunun ucu isi kapalı: yönlü is boya kancasında
LOD_TRIS = (18000, 3200)
UV_SHAPE = 'CONCAVE'    # AABB, CONVEX ve CONCAVE aynı dolulukta: doluluğu küçük adaların payı belirliyor
D = 0x2E3133           # koyu çelik (mekanizma, mil)
CAN = 0x8D8260         # fişek kovanı (metal silindir): koyu sarı, topunkinden eski ve kirli
BLKP = 0x1D1E1F        # zırh delici mermi: siyah (TTT30)
WHT = 0xD8D5CA         # beyaz uç
HOLE_C = 0x101112      # delik içi

# ---------------------------------------------------------------- ortak ölçüler (m; oyun ekseni: +x topun solu, y yukarı, z ileri)
GW = 0.18              # boyuna kirişin yarı eni
DZ, DX = 1.35, 1.15    # baklavanın yarı köşegenleri
DECK0, DECK1 = 0.235, 0.25
GL = 2.85              # boyuna kirişin uçları
SL0, SL1 = 1.15, 2.55  # yan kollar (x)
YB = 0.47              # gövde taban levhasının üstü
XI, XO = 0.465, 0.48   # yan levhanın iç ve dış yüzü
ZF, ZFOOT = 1.38, -1.05  # yan levhanın ön kenarı, arka ayağı
EAR = 0.24             # muylu kulağının yarıçapı
SZ0, SZ1 = 1.420, 1.427  # kalkan sacının arka ve ön yüzü
SY0, SY1 = 0.47, 1.83  # kalkanın dik kısmı
BENT = 0.20            # kıvrık üst
WING = 0.78
WA_R, WA_L = 45.0, 60.0  # kanat açıları (geriye)
CA = (0.36, 0.68, 0.85)  # dengeleyici silindirinin ön muylusu (|x|, y, z)
CB = (-0.30, -0.25)    # beşikteki halat kulağı (dy, dz; muyluya göre)
CR = 0.08              # dengeleyici silindirinin yarıçapı (|x| 0,28–0,44: içte çatal, dışta berkitme 7 mm)
BOSS_T, CAP_T = 0.055, 0.022  # muylu göbeğinin ve yatak kapağının kalınlığı (dışa)

# kancaya bilgi (dünya koordinatı, dinlenme duruşu)
WEARS = []             # ('ring', c, eksen, R) | ('spot', c, r, k) | ('line', p0, p1, r, k)
SEATS = []             # (c, yaw)
PADS = []              # tesviye tablalarının merkezi (x, z)
PICKETS = []           # kazıkların yeri (x, z)
SPENT = []
GEO = {}               # build(): kurulan top (g.V, g.F dünya koordinatında, dinlenme duruşu); boya kancasının ışınları için


def nipple(g, c, normal, s=0.008, lvl=2):
    """Gres nipeli (pirinç; Alman topunda kırmızı değil) ve kancaya yağ lekesi."""
    H.FITS.append((tuple(g.world(c)), tuple(g.wdir(normal))))
    grease(g, c, normal, s, lvl)


def wring(g, c, axis, R):
    WEARS.append(('ring', tuple(g.world(c)), tuple(g.wdir(axis)), R))


def wspot(g, c, r, k=1.0):
    WEARS.append(('spot', tuple(g.world(c)), r, k))


def wline(g, p0, p1, r, k=1.0):
    WEARS.append(('line', tuple(g.world(p0)), tuple(g.world(p1)), r, k))


def wheel_hw(g, c, axis, R, spokes=4, rim=None, hub=None, dished=0.0, lvl=None):
    """El çarkı (kitinki) ve jantında aşınma kaydı."""
    handwheel(g, c, axis, R, spokes=spokes, rim=rim, hub=hub, dished=dished, lvl=lvl)
    wring(g, Vector(c) + Vector(axis).normalized() * dished, axis, R)


def slab(g, p0, p1, w, t, up=(0, 1, 0), col=None, cls=PAINT, lvl=None, drop=()):
    """p0→p1 boyunca w enli, t kalınlıklı düz lama (up: enin yönü)."""
    p0, p1 = Vector(p0), Vector(p1)
    d = (p1 - p0)
    L = d.length
    d.normalize()
    u = Vector(up)
    u = (u - d * u.dot(d)).normalized()
    n = u.cross(d)        # sağ elli takım (n, u, d): d × u aynalıyordu, box() yüzleri çevirmediği için lama ters yüzlüydü
    M = Matrix.Identity(4)
    for i in range(3):
        M[i][0], M[i][1], M[i][2] = n[i], u[i], d[i]
    gg = Drop(g, *drop) if drop else g
    box(gg, tuple((p0 + p1) / 2), (t, w, L), col, cls, M=M.to_3x3().to_4x4(), lvl=lvl)


def rect_pts(x0, x1, y0, y1, nx, ny):
    """Dikdörtgen kenarında eşit aralıklı noktalar (köşeler dahil)."""
    pts = []
    for k in range(nx):
        t = k / max(1, nx - 1)
        pts += [(lerp(x0, x1, t), y0), (lerp(x0, x1, t), y1)]
    for k in range(1, ny - 1):
        t = k / max(1, ny - 1)
        pts += [(x0, lerp(y0, y1, t)), (x1, lerp(y0, y1, t))]
    return pts


def bolts_rect(g, x0, x1, y0, y1, z, nx, ny, normal, s=0.016, lvl=2, plane='xy'):
    """Dikdörtgen kapak kenarında cıvatalar."""
    pts = rect_pts(x0, x1, y0, y1, nx, ny)
    for (a, b) in pts:
        c = (a, b, z) if plane == 'xy' else ((z, b, a) if plane == 'zy' else (a, z, b))
        hexnut(g, c, normal, s, washer=False, lvl=lvl)


# ================================================================ platform (base)
def leg(g, ang, r0, r1, w0, w1, b0, b1, t0, t1, kind):
    """Platform kolu (yerel +z dışa): kutu kiriş (alt ve kök yüzü yok), üst başlık levhası (kökte baklava sac), yan berkitmeler,
    perçinler, uçta tesviye tablası ve vidası, kazık kulağı ve kazık; boyuna kirişte araba kulakları, yan kolda tutamak."""
    def at(r):
        t = (r - r0) / (r1 - r0)
        return lerp(w0, w1, t), lerp(b0, b1, t), lerp(t0, t1, t)

    with g.at(Ry(ang)):
        hexa(Drop(Split(g, 40.0), (0, -1, 0), (0, 0, -1)), [(-w0 / 2, b0, r0), (w0 / 2, b0, r0), (w0 / 2, t0, r0), (-w0 / 2, t0, r0),
                                                         (-w1 / 2, b1, r1), (w1 / 2, b1, r1), (w1 / 2, t1, r1), (-w1 / 2, t1, r1)], bev=0.006)
        # üst başlık (kökte baklava sac: tayfanın bastığı yer) ve alt başlık
        rm = r0 + 0.75
        for (za, zb, pat) in ((r0, rm, P_TREAD), (rm, r1 + 0.012, None)):
            wa, ba, ta = at(za)
            wb, bb, tb = at(zb)
            hexa(Drop(g, (0, -1, 0)), [(-wa / 2 - 0.025, ta, za), (wa / 2 + 0.025, ta, za), (wa / 2 + 0.025, ta + 0.014, za), (-wa / 2 - 0.025, ta + 0.014, za),
                                       (-wb / 2 - 0.025, tb, zb), (wb / 2 + 0.025, tb, zb), (wb / 2 + 0.025, tb + 0.014, zb), (-wb / 2 - 0.025, tb + 0.014, zb)],
                 bev=0.003, pat=pat)
        wa, ba, ta = at(r0)
        wb, bb, tb = at(r1)
        hexa(Drop(g, (0, -1, 0)), [(-wa / 2 - 0.02, ba, r0), (wa / 2 + 0.02, ba, r0), (wa / 2 + 0.02, ba + 0.012, r0), (-wa / 2 - 0.02, ba + 0.012, r0),
                                   (-wb / 2 - 0.02, bb, r1 + 0.01), (wb / 2 + 0.02, bb, r1 + 0.01), (wb / 2 + 0.02, bb + 0.012, r1 + 0.01),
                                   (-wb / 2 - 0.02, bb + 0.012, r1 + 0.01)], bev=0.003)
        # yan berkitmeler (dik lamalar) ve perçin sıraları
        with g.lvl(1):
            r = r0 + 0.30
            while r < r1 - 0.45:
                w, b_, t_ = at(r)
                for sx in (-1, 1):
                    box(Drop(g, (-sx, 0, 0)), (sx * (w / 2 + 0.008), (b_ + t_) / 2 + 0.003, r), (0.016, t_ - b_ - 0.02, 0.012), bev=0.002)
                r += 0.38
        with g.lvl(2):
            r = r0 + 0.06
            while r < r1 - 0.03:
                w, b_, t_ = at(r)
                for sx in (-1, 1):
                    rivet(g, (sx * (w / 2 + 0.012), t_ + 0.014, r), (0, 1, 0), 0.0065)
                    rivet(g, (sx * (w / 2 + 0.0005), b_ + 0.03, r), (sx, 0, 0), 0.0055)
                r += 0.11
        # uç kapağı ve tesviye
        w, b_, t_ = at(r1)
        rp = r1 - 0.22
        pad(g, rp, at(rp))
        # kazık kulağı (yarıklı) ve kazık
        rk = r1 - 0.62
        wk, bk, tk = at(rk)
        with g.lvl(1):
            box(g, (wk / 2 + 0.045, 0.16, rk), (0.09, 0.05, 0.12), bev=0.008)
            box(g, (wk / 2 + 0.045, 0.10, rk), (0.09, 0.03, 0.12), bev=0.006)
            hexa(g, [(wk / 2, 0.085, rk - 0.06), (wk / 2 + 0.01, 0.085, rk - 0.06), (wk / 2 + 0.01, 0.185, rk - 0.06), (wk / 2, 0.185, rk - 0.06),
                     (wk / 2, 0.085, rk + 0.06), (wk / 2 + 0.01, 0.085, rk + 0.06), (wk / 2 + 0.01, 0.185, rk + 0.06), (wk / 2, 0.185, rk + 0.06)])
        PICKETS.append(tuple(g.world((wk / 2 + 0.05, 0.0, rk)))[::2])
        cylp(Drop(g, (0, -1, 0)), (wk / 2 + 0.05, -0.05, rk), (wk / 2 + 0.05, 0.30, rk), 0.017, STEEL_C, STEEL, n=8)
        lathe(g, (wk / 2 + 0.05, 0.30, rk), 'y', [(0.0, -0.012), (0.034, -0.012), (0.036, 0.0), (0.03, 0.014), (0.0, 0.02)], STEEL_C, STEEL, n=12)
        with g.lvl(1):
            # kazığın çakıldığı yerde kabarmış toprak
            lathe(Drop(g, (0, -1, 0)), (wk / 2 + 0.05, 0.0, rk), 'y', [(0.0, 0.03), (0.035, 0.026), (0.09, 0.008), (0.13, 0.0)], 0x5E4C38, EARTH, n=10)
        if kind == 'long':
            # araba (Sd.Ah. 202) bağlantı kulakları ve pimi
            zl = r1 - 0.40
            wl, bl, tl = at(zl)
            with g.lvl(1):
                for sx in (-1, 1):
                    box(g, (sx * (wl / 2 + 0.016), (bl + tl) / 2 + 0.02, zl), (0.03, tl - bl + 0.02, 0.24), bev=0.008)
                cyl(g, (0, tl - 0.03, zl), 0.026, wl + 0.10, 'x', BRIGHT_C, BRIGHT, n=12)
                for sx in (-1, 1):
                    cyl(g, (sx * (wl / 2 + 0.05), tl - 0.03, zl), 0.036, 0.012, 'x', STEEL_C, STEEL, n=12)
            with g.lvl(2):
                pin_chain(g, (wl / 2 + 0.056, tl - 0.03, zl), (1, 0, 0))
        else:
            # yan kol: uç tutamağı
            zh = r1 - 0.95
            wh, bh, th = at(zh)
            with g.lvl(1):
                tube(g, [(-0.10, th + 0.014, zh), (-0.10, th + 0.08, zh + 0.02), (0.10, th + 0.08, zh + 0.02), (0.10, th + 0.014, zh)], 0.012, STEEL_C, STEEL, n=8)
            wline(g, (-0.09, th + 0.08, zh + 0.02), (0.09, th + 0.08, zh + 0.02), 0.03, 0.8)


def pad(g, rp, wbt):
    """Dikdörtgen tesviye tablası (0,70 × 0,40 m), kaburgaları, mafsal, vida, somun gövdesi ve küçük krank tutamağı."""
    w, b_, t_ = wbt
    PADS.append(tuple(g.world((0, 0, rp)))[::2])
    box(Drop(g, (0, -1, 0)), (0, 0.022, rp), (0.70, 0.044, 0.40), bev=0.012, seg=2)
    with g.lvl(1):
        for sx in (-1, 1):
            wedge(g, (sx * 0.07, rp), (sx * 0.33, rp), 0.018, 0.044, 0.085, 0.044, 0.05)
        for sz in (-1, 1):
            wedge(g, (0, rp + sz * 0.06), (0, rp + sz * 0.18), 0.018, 0.044, 0.08, 0.044, 0.05)
        for (sx, sz) in ((-1, -1), (-1, 1), (1, -1), (1, 1)):
            wedge(g, (sx * 0.06, rp + sz * 0.05), (sx * 0.28, rp + sz * 0.17), 0.014, 0.044, 0.07, 0.044, 0.05)
    lathe(g, (0, 0, rp), 'y', [(0.0, 0.044), (0.085, 0.044), (0.08, 0.07), (0.055, 0.085), (0.0, 0.088)], n=20)
    sphere(g, (0, 0.092, rp), 0.035, STEEL_C, STEEL, n=12, m=6)
    # vida kiriş içinden geçer; üstte somun gövdesi ve krank
    cyl(g, (0, t_ + 0.07, rp), 0.03, 0.14, 'y', BRIGHT_C, BRIGHT, n=12, pat=P_THREAD)
    lathe(g, (0, 0, rp), 'y', [(0.0, t_ + 0.012), (0.09, t_ + 0.012), (0.09, t_ + 0.03), (0.062, t_ + 0.04), (0.058, t_ + 0.11),
                               (0.048, t_ + 0.115), (0.0, t_ + 0.115)], n=20)
    with g.lvl(1):
        crank(g, (0, t_ + 0.15, rp), (0, 1, 0), 0.13, ang=0.6)
    wspot(g, (0.13 * math.cos(0.6), t_ + 0.24, 0.13 * math.sin(0.6) + rp), 0.05, 1.1)
    with g.lvl(2):
        for k in range(4):
            a = math.pi / 4 + k * math.pi / 2
            hexnut(g, (0.075 * math.cos(a), t_ + 0.03, rp + 0.075 * math.sin(a)), (0, 1, 0), 0.018, washer=False)
        nipple(g, (0.06, t_ + 0.08, rp), (1, 0, 0))


def diamond(g):
    """Baklava: eğik dört yan levha, üstünde baklava saclı tabla (kenarı taşar), kenar perçinleri, yan köşelerde menteşe yatakları."""
    C = [(0.0, DZ), (DX, 0.0), (0.0, -DZ), (-DX, 0.0)]
    qs = []
    for i in range(4):
        (x0, z0), (x1, z1) = C[i], C[(i + 1) % 4]
        out = (z1 - z0, 0.0, -(x1 - x0))
        o = Vector((x0 + x1, 0, z0 + z1))
        if Vector(out).dot(o) < 0:
            out = (-out[0], 0.0, -out[2])
        qs.append(([(x0, 0.03, z0), (x1, 0.03, z1), (x1, DECK0, z1), (x0, DECK0, z0)], out))
    quads(Split(g, 40.0), qs)
    out_poly = [(0.0, DZ + 0.022), (DX + 0.022, 0.0), (0.0, -DZ - 0.022), (-DX - 0.022, 0.0)]
    plate(Drop(Split(g, 40.0), (0, -1, 0)), out_poly, [], DECK0, DECK1, 'xz', bev=0.003, pat=P_TREAD)
    with g.lvl(2):
        for i in range(4):
            (x0, z0), (x1, z1) = out_poly[i], out_poly[(i + 1) % 4]
            for k in range(1, 15):
                t = k / 15
                rivet(g, (lerp(x0, x1, t) * 0.985, DECK1, lerp(z0, z1, t) * 0.985), (0, 1, 0), 0.006)
    # yan köşe menteşeleri (düşey pim) ve D pimli kilitler
    for s in (1, -1):
        with g.lvl(0):
            for (yy, hh) in ((0.06, 0.05), (0.19, 0.05)):
                cyl(g, (s * (DX + 0.02), yy, 0.0), 0.05, hh, 'y', n=16, bev=0.004)
            cyl(g, (s * (DX + 0.02), 0.125, 0.0), 0.045, 0.08, 'y', n=16)
            cyl(g, (s * (DX + 0.02), 0.13, 0.0), 0.022, 0.24, 'y', BRIGHT_C, BRIGHT, n=10)
        with g.lvl(1):
            # D pim: pim ve yarım halka tutamak
            cyl(g, (s * (DX + 0.02), 0.252, 0.0), 0.03, 0.012, 'y', STEEL_C, STEEL, n=12)
            torus(g, (s * (DX + 0.02), 0.262, 0.0), 'z', 0.032, 0.006, STEEL_C, STEEL, n=10, m=5, a0=0.0, a1=math.pi)
            for sz in (-1, 1):
                pin_chain(g, (s * (DX + 0.02) + 0.0, 0.15, sz * 0.05), (0, 0, sz), L=0.05, r=0.007, chain=0.08, lvl=2)
        wspot(g, (s * (DX + 0.02), 0.29, 0.0), 0.04, 0.9)


def turntable(g):
    """Taban levhası Ø 1,75 (TTT36 'circular base-plate'), cıvataları, dişli sabit yatak halkası (dişler düzey 2), ortada
    kayar halka kutusunun kapağı."""
    lathe(Drop(g, (0, -1, 0)), (0, 0, 0), 'y', [(0.0, DECK1 - 0.002), (0.875, DECK1 - 0.002), (0.875, 0.276), (0.866, 0.288), (0.0, 0.288)], n=72)
    with g.lvl(2):
        bolt_ring(g, (0, 0.288, 0), (0, 1, 0), 0.851, 36, 0.018, a0=0.05)
    # sabit yatak halkası (dişlerin dibi)
    lathe(Drop(g, (0, -1, 0)), (0, 0, 0), 'y', [(0.60, 0.288), (0.80, 0.288), (0.80, 0.334), (0.60, 0.334)], STEEL_C, STEEL, n=72, closed=True)
    # dişler: yüzleri tek kat (tepe, alın, iki yan), 168 diş
    with g.lvl(2):
        N = 168
        qs = []
        for k in range(N):
            a0 = 2 * math.pi * (k + 0.18) / N
            a1 = 2 * math.pi * (k + 0.82) / N
            ai0 = 2 * math.pi * (k + 0.08) / N
            ai1 = 2 * math.pi * (k + 0.92) / N
            r0, r1 = 0.7995, 0.833
            P = lambda r, a, y: (r * math.cos(a), y, r * math.sin(a))  # noqa: E731
            y0, y1 = 0.290, 0.333
            am = (a0 + a1) / 2
            qs += [([P(r0, ai0, y1), P(r0, ai1, y1), P(r1, a1, y1), P(r1, a0, y1)], (0, 1, 0)),
                   ([P(r1, a0, y0), P(r1, a1, y0), P(r1, a1, y1), P(r1, a0, y1)], (math.cos(am), 0, math.sin(am))),
                   ([P(r0, ai0, y0), P(r1, a0, y0), P(r1, a0, y1), P(r0, ai0, y1)], (math.sin(am), 0, -math.cos(am))),
                   ([P(r0, ai1, y0), P(r1, a1, y0), P(r1, a1, y1), P(r0, ai1, y1)], (-math.sin(am), 0, math.cos(am)))]
        quads(g, qs, STEEL_C, STEEL)


def ammo(g):
    """Yerde fişekler: her biri tek metal silindirde (TTT30); dördü kapalı yan yana, biri açık (kapağı yanında, fişek yarı
    dışarıda), arka sağda atılmış boş kovanlar, veri kablosunun prizi ve kablo."""
    for (x, z, ry) in ((1.62, -1.32, 0.10), (1.79, -1.30, 0.12), (1.96, -1.27, 0.09), (1.71, -1.33, 0.11)):
        if (x, z) == (1.71, -1.33):
            continue
        canister(g, (x, 0.0, z), ry)
    canister(g, (1.705, 0.123, -1.31), 0.11)
    # açık kovan dıştaki kapalı kovandan 0,2 m açıkta (2,20'de alt ucu onun içine giriyordu)
    canister(g, (2.45, 0.0, -1.05), 0.55, open_=True)
    # açık kovanın yanında bir fişek de yerde (doldurucunun bıraktığı)
    round88(g, (1.38, 0.058, -2.15), Vector((math.sin(2.75), 0, math.cos(2.75))), tilt=0.0)
    # atılmış boş kovanlar: kamanın arkasında (namlu 0–20°'de kovan arkaya düşer). Her kovan yerde bir kapsül (dipten ağza
    # 0,855 m, yarıçap 0,06): birbirine, arka kola, tablaya, kazığa, yerdeki fişeğe ve veri kablosuna girmesin (eskiden yalnız
    # dipler arası uzaklığa bakılıyordu, iki kovan çapraz iç içe geçiyordu)
    obst = [((0.0, -1.25), (0.0, -GL - 0.012), GW + 0.025),
            ((-0.15, -GL + 0.22), (0.15, -GL + 0.22), 0.29),
            ((-0.21, -GL + 0.62), (-0.21, -GL + 0.62), 0.14),
            ((1.38, -2.15), (1.38 + 1.159 * math.sin(2.75), -2.15 + 1.159 * math.cos(2.75)), 0.06)]
    obst += [((a[0], a[2]), (b[0], b[2]), 0.022) for a, b in zip(CABLE, CABLE[1:])]

    def seg(x, z, w):
        return (x, z), (x + 0.855 * math.sin(w), z + 0.855 * math.cos(w))
    rng = random.Random(41)
    n = tries = 0
    while n < 9 and tries < 20000:
        tries += 1
        x = rng.uniform(-1.5, 1.4)
        z = rng.uniform(-4.4, -2.6)
        yaw_ = rng.uniform(0, 2 * math.pi)
        tilt = rng.uniform(0.0, 0.025)      # ağız ucu yere yaslanır (dip halkası 0,060, omuz 0,0505)
        if abs(x) < 0.55 and z > -3.15:
            continue
        a0, a1 = seg(x, z, yaw_)
        if any(seg_d(a0, a1, b0, b1) < 0.06 + r + 0.012 for (b0, b1, r) in obst):
            continue
        if any(seg_d(a0, a1, *seg(a, b, w)) < 0.132 for (a, b, w) in SPENT):
            continue
        SPENT.append((x, z, yaw_))
        spent(g, (x, z), yaw_, tilt)
        n += 1
    print('KOVAN', n, 'deneme', tries)


def seg_d(a0, a1, b0, b1):
    """Düzlemde (x, z) iki doğru parçası arasındaki en kısa uzaklık (kesişiyorlarsa 0)."""
    def pt(p, q0, q1):
        dx, dz = q1[0] - q0[0], q1[1] - q0[1]
        L2 = dx * dx + dz * dz
        t = 0.0 if L2 < 1e-12 else max(0.0, min(1.0, ((p[0] - q0[0]) * dx + (p[1] - q0[1]) * dz) / L2))
        return math.hypot(p[0] - q0[0] - t * dx, p[1] - q0[1] - t * dz)

    def orient(p, q, r):
        return (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
    if orient(a0, a1, b0) * orient(a0, a1, b1) < 0 and orient(b0, b1, a0) * orient(b0, b1, a1) < 0:
        return 0.0
    return min(pt(a0, b0, b1), pt(a1, b0, b1), pt(b0, a0, a1), pt(b1, a0, a1))


def canister(g, p, ry, open_=False):
    """Tek fişek için metal silindir (Ø 0,15 × 1,22 m): haddelenmiş iki bilezik, dip, süngü kilitli kapak, taşıma kulpu."""
    R, L = 0.075, 1.22
    with g.at(Tr(p[0], p[1] + R, p[2]) @ Ry(ry)):
        prof = [(0.0, -L / 2), (R - 0.006, -L / 2), (R, -L / 2 + 0.006), (R, -L / 2 + 0.16), (R + 0.004, -L / 2 + 0.17), (R, -L / 2 + 0.18),
                (R, L / 2 - 0.20), (R + 0.004, L / 2 - 0.19), (R, L / 2 - 0.18), (R, L / 2 - 0.05)]
        if open_:
            lathe(g, (0, 0, 0), 'z', prof + [(R, L / 2), (R - 0.004, L / 2), (R - 0.004, -L / 2 + 0.01), (0.0, -L / 2 + 0.01)], CAN, PAINT, n=20)
            # kapak yanda yatar
            with g.at(Tr(0.17, -R + 0.03, L / 2 + 0.05) @ Rx(math.pi / 2)):
                lathe(g, (0, 0, 0), 'z', [(0.0, 0.0), (R + 0.008, 0.0), (R + 0.008, 0.055), (R + 0.002, 0.06), (0.0, 0.06)], CAN, PAINT, n=20)
                with g.lvl(1):
                    for a in (0.3, 0.3 + 2.094, 0.3 + 4.189):
                        box(g, ((R + 0.008) * math.cos(a), (R + 0.008) * math.sin(a), 0.02), (0.012, 0.03, 0.02), CAN, PAINT, M=Rz(a))
            # fişek yarı dışarıda
            round88(g, (0, -0.011, -L / 2 + 0.45), Vector((0, 0, 1)))
        else:
            lathe(g, (0, 0, 0), 'z', prof + [(R + 0.008, L / 2 - 0.05), (R + 0.008, L / 2 - 0.004), (R + 0.002, L / 2), (0.0, L / 2 + 0.004)],
                  CAN, PAINT, n=20)
            with g.lvl(1):
                for a in (0.3, 0.3 + 2.094, 0.3 + 4.189):
                    box(g, ((R + 0.008) * math.cos(a), (R + 0.008) * math.sin(a), L / 2 - 0.03), (0.012, 0.03, 0.02), CAN, PAINT, M=Rz(a))
        with g.lvl(1):
            # taşıma kulpu (üstte, iki kulak arasında)
            tube(g, [(0.0, R - 0.005, -0.18), (0.0, R + 0.045, -0.15), (0.0, R + 0.045, 0.15), (0.0, R - 0.005, 0.18)], 0.007, STEEL_C, STEEL, n=6)


def round88(g, p, d, tilt=0.0):
    """8,8 cm Flak 41 fişeği (TTT30): kovan 855 mm, dip halkası Ø 120, omuz 745 mm, ağız Ø 89; zırh delici mermi siyah, beyaz
    uçlu (balistik başlık), bakır şerit; toplam 1,159 m. p kovan dibi, d ileri."""
    M, _ = look(Vector(p), Vector(p) + Vector(d))
    with g.at(M):
        lathe(g, (0, 0, 0), 'z', [(0.0, 0.0), (0.060, 0.0), (0.060, 0.011), (0.052, 0.015), (0.052, 0.021), (0.0555, 0.024), (0.0505, 0.745),
                                  (0.0455, 0.775), (0.0448, 0.855), (0.0, 0.855)], BRASS_C, BRASS, n=18)
        cyl(g, (0, 0, -0.0012), 0.011, 0.003, 'z', COPPER_C, COPPER, n=10, lvl=2)
        # mermi: gövde, bakır şerit, siyah başlık, beyaz uç
        lathe(g, (0, 0, 0), 'z', [(0.0, 0.855), (0.0438, 0.855), (0.0438, 0.93), (0.0425, 0.99), (0.037, 1.06), (0.026, 1.11),
                                  (0.0, 1.13)], BLKP, PAINT, n=18)
        cyl(g, (0, 0, 0.875), 0.0447, 0.018, 'z', COPPER_C, COPPER, n=18)
        lathe(g, (0, 0, 0), 'z', [(0.0, 1.10), (0.0298, 1.10), (0.022, 1.13), (0.012, 1.15), (0.0, 1.159)], WHT, PAINT, n=14)


def spent(g, p, yaw_, tilt=0.0):
    """Atılmış boş kovan (8,8 cm × 855 R): yan yatmış, ağzı açık, ağız çevresinde is (kancada)."""
    with g.at(Tr(p[0], 0.0555, p[1]) @ Ry(yaw_) @ Rx(0.006 + tilt)):
        prof = [(0.0, 0.0), (0.060, 0.0), (0.060, 0.011), (0.052, 0.015), (0.052, 0.021), (0.0555, 0.024), (0.0505, 0.745), (0.0455, 0.775),
                (0.0448, 0.855), (0.0428, 0.855), (0.0435, 0.775), (0.0485, 0.745), (0.0525, 0.05), (0.0, 0.05)]
        lathe(g, (0, -0.0045, 0), 'z', prof, BRASS_C, BRASS, n=18)
        cyl(g, (0, -0.0045, -0.001), 0.011, 0.003, 'z', COPPER_C, COPPER, n=10, lvl=2)


def data_cable(g):
    """Veri kablosu (Kommandogerät 41'den dağıtım kutusuna 108 damarlı kablo, oradan toplara: de.wiki): platformun arka
    kolunun sağ yanında priz kutusu, fiş ve yere uzanan kalın kablo."""
    with g.lvl(0):
        boxr(g, -GW - 0.13, -GW - 0.005, 0.10, 0.21, -1.72, -1.52, bev=0.012)
        cyl(g, (-GW - 0.15, 0.155, -1.62), 0.045, 0.05, 'x', n=16, bev=0.006)
    with g.lvl(1):
        cyl(g, (-GW - 0.20, 0.155, -1.62), 0.038, 0.06, 'x', BLACK_C, RUBBER, n=14, bev=0.004)
        torus(g, (-GW - 0.178, 0.155, -1.62), 'x', 0.042, 0.007, STEEL_C, STEEL, n=14, m=5)
    with g.lvl(2):
        # dört köşe cıvatası kutunun düz yüzünde (yuvarlatmanın ve prizin dışında; oturma denetimi)
        bolts_rect(g, -1.695, -1.545, 0.125, 0.185, -GW - 0.13, 2, 2, (-1, 0, 0), 0.012, plane='zy')
    tube_segs(g, CABLE, 0.022, BLACK_C, RUBBER, n=8)


# veri kablosunun yerdeki yolu (kovanlar ona girmesin diye ammo() da okur)
CABLE = [(-GW - 0.23, 0.155, -1.62), (-0.55, 0.10, -1.66), (-0.80, 0.035, -1.80), (-1.10, 0.022, -2.10), (-1.45, 0.022, -2.25),
         (-1.90, 0.022, -2.20), (-2.40, 0.022, -2.45), (-2.90, 0.022, -2.95), (-3.35, 0.022, -3.70)]


def legs(g):
    """Dört kol: boyuna kirişin iki ucu ve iki yan kol."""
    with g.lvl(0):
        for (ang, kind) in ((0.0, 'long'), (math.pi, 'long')):
            leg(g, ang, DZ - 0.10, GL, 0.36, 0.30, 0.035, 0.06, 0.245, 0.20, kind)
        for (ang, kind) in ((math.pi / 2, 'side'), (-math.pi / 2, 'side')):
            leg(g, ang, SL0 + 0.06, SL1, 0.30, 0.26, 0.04, 0.06, 0.225, 0.19, kind)


# ================================================================ gövde (yaw)
def side_outline():
    """Yan levhanın (z, y) çizgisi: dik ön kenar (1,2 m), muylu kulağına teğet inen üst kenar, kulak yayı, arkadan ayağa inen
    eğik kenar (TTT36: üçgen, önü dik açılı; muylular arka uçta)."""
    C = Vector((TZ, TY))
    P = Vector((1.34, 1.665))
    v = P - C
    a_t = math.atan2(v.y, v.x) + math.acos(EAR / v.length)
    a_e = math.radians(290.0)
    pts = [(ZF, YB), (ZF, 1.62), (1.34, 1.665)]
    n = 16
    for k in range(n + 1):
        a = a_t + (a_e - a_t) * k / n
        pts.append((C.x + EAR * math.cos(a), C.y + EAR * math.sin(a)))
    pts.append((ZFOOT, YB))
    return pts


OUT = side_outline()
TOPP = OUT[3]                       # üst kenarın kulağa değdiği yer


def top_y(z):
    """Yan levhanın üst kenarının z'deki yüksekliği."""
    (z0, y0), (z1, y1) = (1.34, 1.665), TOPP
    return y0 + (y1 - y0) * (z - z0) / (z1 - z0)


def body(g):
    # dönen halka (gövdenin altından taşan yuvarlak tabla) ve üstündeki cıvatalar
    lathe(Drop(g, (0, -1, 0)), (0, 0, 0), 'y', [(0.0, 0.338), (0.802, 0.338), (0.802, 0.352), (0.792, 0.36), (0.792, 0.428), (0.782, 0.44),
                                                (0.0, 0.44)], n=72)
    with g.lvl(2):
        # 40'lık halka; taban levhasının altında kalan 18'i konmaz (görünmüyor, yalnız doku yeri harcıyordu)
        for k in range(40):
            a = 0.04 + 2 * math.pi * k / 40
            px, pz = 0.745 * math.sin(a), 0.745 * math.cos(a)
            if abs(px) < 0.50 and -1.16 < pz < 1.41:
                continue
            hexnut(g, (px, 0.44, pz), (0, 1, 0), 0.017, washer=False, lvl=2)
    # taban levhası
    boxr(Drop(g, (0, -1, 0)), -0.485, 0.485, 0.44, YB, -1.15, 1.40, bev=0.004)
    for s in (1, -1):
        # yan levha
        plate(Split(g, 40.0), OUT, [], s * XI, s * XO, 'zy', bev=0.003)
        # ağır üst flanş (eğik kenar) ve ön kenar köşebendi
        edge_band(g, [(ZF, 1.62), (1.34, 1.665), TOPP], s * 0.442, s * 0.503, 0.022, lvl=0, poly=OUT, px=(s * XI, s * XO))
        edge_band(g, [(ZF, YB), (ZF, 1.62)], s * 0.452, s * 0.50, 0.016, lvl=1, poly=OUT, px=(s * XI, s * XO))
        # ayak köşebendi (dışta ve içte) ve perçinleri
        for (xa, xb) in ((XO, XO + 0.055), (XI - 0.05, XI)):
            box(Drop(g, (0, -1, 0)), (s * (xa + xb) / 2, YB + 0.007, (ZFOOT + ZF) / 2 + 0.005), (xb - xa, 0.014, ZF - ZFOOT - 0.03), bev=0.002)
        box(g, (s * (XO + 0.007), YB + 0.045, (ZFOOT + ZF) / 2 + 0.005), (0.014, 0.075, ZF - ZFOOT - 0.03), bev=0.002)
        with g.lvl(2):
            z = ZFOOT + 0.06
            while z < ZF - 0.03:
                rivet(g, (s * (XO + 0.014), YB + 0.055, z), (s, 0, 0), 0.0075)
                rivet(g, (s * (XO + 0.038), YB + 0.014, z + 0.05), (0, 1, 0), 0.0075)
                z += 0.10
            # üst flanşta ve ön kenarda perçin
            for k in range(1, 24):
                t = k / 24
                zz = lerp(1.34, TOPP[0], t)
                if s < 0 and (0.38 < zz < 0.72 or 1.04 < zz < 1.16):
                    continue          # sağda nişangâhın dişli kutusu ve dirsek kulağı bu kesimleri örter (perçinler içlerinde kalıyordu)
                rivet(g, (s * (XO + 0.001), top_y(zz) - 0.035, zz), (s, 0, 0), 0.0075)
            for k in range(1, 11):
                rivet(g, (s * (XO + 0.001), lerp(YB + 0.1, 1.58, k / 11), ZF - 0.03), (s, 0, 0), 0.0075)
        # iç yüzde iki dik berkitme
        with g.lvl(1):
            for zr in (0.30, -0.30):
                yt = top_y(zr) - 0.03
                box(Drop(g, (s, 0, 0)), (s * (XI - 0.009), (0.80 + yt) / 2, zr), (0.018, yt - 0.80, 0.07), bev=0.003)
        # muylu göbeği (dışta), yatak kapağı ve cıvataları; içte yatak bileziği
        lathe(Drop(g, (-s, 0, 0)), (s * XO, TY, TZ), 'x',
              [(0.0, 0.0), (0.178, 0.0), (0.178, s * 0.045), (0.170, s * BOSS_T), (0.0, s * BOSS_T)], n=36)
        lathe(Drop(g, (-s, 0, 0)), (s * (XO + BOSS_T), TY, TZ), 'x', [(0.0, 0.0), (0.118, 0.0), (0.118, s * 0.012), (0.105, s * 0.02),
                                                                   (0.06, s * CAP_T), (0.0, s * CAP_T)], n=28)
        with g.lvl(2):
            bolt_ring(g, (s * (XO + BOSS_T + 0.02), TY, TZ), (s, 0, 0), 0.093, 8, 0.02, a0=0.2)
            bolt_ring(g, (s * (XO + BOSS_T), TY, TZ), (s, 0, 0), 0.150, 10, 0.018, a0=0.0)
            nipple(g, (s * (XO + 0.025), TY + 0.178, TZ), (0, 1, 0))
        lathe(g, (s * XI, TY, TZ), 'x', [(0.0, 0.0), (0.13, 0.0), (0.13, -s * 0.016), (0.10, -s * 0.017), (0.0, -s * 0.017)], n=28)
    # sol muylunun altında üç delikli kulak ve ucunda aşağı eğik takoz (ref 05, 07, 09). Kulağın dış yüzü muylu göbeğinin
    # yüzünden 1,5 cm geride, üst kenarı göbeğin altından geçer: ikisi de x = XO + 0,055'teyken örtüştükleri mercek ortak yüz
    # yüzünden kararıyordu (yakın çekim cr0/cr90). İlk deliğin bileziği göbeğin kenarından 4 mm açıkta.
    LT = 0.040
    LUGH = ((-1.365, 0.872), (-1.46, 0.843), (-1.56, 0.816))
    lug = [(-1.17, 0.93), (-1.26, 0.85), (-1.58, 0.755), (-1.70, 0.77), (-1.73, 0.83), (-1.62, 0.885), (-1.40, 0.97)]
    holes = [circle(z, y, 0.024, 14) for (z, y) in LUGH]
    plate(Split(g, 40.0), fillet_poly(lug, 0.03, 2), holes, XO - 0.005, XO + LT, 'zy', bev=0.005)
    hexa(g, [(XO - 0.004, 0.74, -1.66), (XO + 0.052, 0.74, -1.66), (XO + 0.052, 0.86, -1.69), (XO - 0.004, 0.86, -1.69),
             (XO - 0.004, 0.70, -1.80), (XO + 0.052, 0.70, -1.80), (XO + 0.052, 0.82, -1.86), (XO - 0.004, 0.82, -1.86)], bev=0.008)
    # deliklerin dış yüzde kabarık bilezikleri (2 mm gömülü, delikten 2 mm geniş) ve içlerinde gömülü tıpalar (ref 09)
    with g.lvl(1):
        for (z, y) in LUGH:
            lathe(g, (XO + LT, y, z), 'x', [(0.026, -0.002), (0.036, -0.002), (0.036, 0.008), (0.032, 0.012), (0.026, 0.012)], n=18,
                  closed=True)
            cyl(g, (XO + LT - 0.023, y, z), 0.0245, 0.012, 'x', D, STEEL, n=14)
            cyl(g, (XO + LT - 0.015, y, z), 0.009, 0.006, 'x', D, STEEL, n=8)
    # alçak arka duvar ve alçak ön levha
    boxr(g, -XI, XI, YB, 0.58, ZFOOT + 0.02, ZFOOT + 0.035, bev=0.003)
    boxr(g, -XI, XI, YB, 0.68, ZF - 0.015, ZF, bev=0.003)
    with g.lvl(2):
        for k in range(9):
            rivet(g, (lerp(-0.40, 0.40, k / 8), 0.655, ZF + 0.001), (0, 0, 1), 0.007)
    # yürüyüş kelepçesi: taban levhasının önünde asılı çatal, yukarı katlanmış kol ve kilit (TTT36); en alt noktası 0,285:
    # dönerken boyuna kolların üst levhasının (~0,265) üstünden geçer
    with g.lvl(0):
        for sx in (-1, 1):
            box(g, (sx * 0.05, 0.4325, 1.395), (0.018, 0.065, 0.05), bev=0.004)
        cyl(g, (0, 0.425, 1.395), 0.014, 0.12, 'x', BRIGHT_C, BRIGHT, n=10)
        hexa(g, [(-0.032, 0.405, 1.38), (0.032, 0.405, 1.38), (0.032, 0.445, 1.395), (-0.032, 0.445, 1.395),
                 (-0.028, 0.345, 1.47), (0.028, 0.345, 1.47), (0.028, 0.375, 1.48), (-0.028, 0.375, 1.48)], bev=0.006)
    with g.lvl(1):
        cylp(g, (0.0, 0.355, 1.475), (0.0, 0.295, 1.50), 0.016, STEEL_C, STEEL, n=8)
        lathe(g, (0.0, 0.295, 1.50), 'y', [(0.0, -0.01), (0.03, -0.01), (0.03, 0.0), (0.018, 0.012), (0.0, 0.014)], STEEL_C, STEEL, n=10)
        pin_chain(g, (0.04, 0.425, 1.395), (1, 0, 0), L=0.05, r=0.007, chain=0.09)
    # yan levhalarda kapaklar (cıvatalı)
    for (s, z0, z1, y0, y1) in ((1, -0.78, -0.25, 0.62, 0.98), (-1, -0.30, 0.24, 0.56, 0.84)):
        plate(Drop(g, (-s, 0, 0)), rrect(z0, y0, z1, y1, 0.035), [], s * XO, s * (XO + 0.005), 'zy', bev=0.0015)
        with g.lvl(2):
            bolts_rect(g, z0 + 0.025, z1 - 0.025, y0 + 0.025, y1 - 0.025, s * (XO + 0.005), 5, 3, (s, 0, 0), 0.014, plane='zy')
    # dengeleyici silindirlerinin ön çatalları (yan levhanın içinde, taban levhasında)
    for s in (1, -1):
        cx = s * CA[0]
        for xx in (cx - s * 0.105, cx + s * 0.10):
            prism(g, [(CA[2] - 0.07, YB), (CA[2] + 0.07, YB), (CA[2] + 0.05, CA[1] + 0.06), (CA[2] - 0.05, CA[1] + 0.06)], xx - 0.008, xx + 0.008,
                  'zy', bev=0.003)
        cyl(g, (cx, CA[1], CA[2]), 0.022, 0.23, 'x', BRIGHT_C, BRIGHT, n=10)
        with g.lvl(2):
            hexnut(g, (cx - s * 0.113, CA[1], CA[2]), (-s, 0, 0), 0.026, washer=True)


DBL = (0.27, 0.59, 0.52, 1.17)   # sacların alt iç köşesindeki cıvatalı takviye levhası: |x| aralığı, y aralığı (ref 04)


def wing_M(s, a):
    """Kanadın yerel dönüşümü: menteşe ekseni (x = s·1.18, z = sacın ortası) çevresinde geriye a derece; yerelde x dışa."""
    return Tr(s * 1.18, 0, (SZ0 + SZ1) / 2) @ Ry(s * math.radians(a)) @ Tr(0, 0, -(SZ0 + SZ1) / 2)


def shield(g):
    """Kalkan (TTT36): iki 7 mm sac (1 × 1,5 m, 0,36 m aralık), üst 20 cm 30° geriye, sağ sacda pencere ve kalkık kapak,
    aralığın alt levhası, arka berkitmeler ve payandalar, menteşeli 0,78 m kanatlar."""
    bt = Tr(0, SY1, SZ0) @ Rx(-math.radians(30.0))
    for s in (1, -1):
        xa, xb = s * 0.18, s * 1.18
        holes = [] if s > 0 else [rrect(-0.90, 1.50, -0.72, 1.74, 0.02, 2)]
        plate(Split(g, 40.0), [(xa, SY0), (xb, SY0), (xb, SY1), (xa, SY1)], holes, SZ0, SZ1, 'xy', bev=0.002)
        plate(Split(g, 40.0), [(xa, 0.0), (xb, 0.0), (xb, BENT), (xa, BENT)], [], 0.0, SZ1 - SZ0, 'xy', bev=0.002, M=bt)
        # kenar kıvrığı (alt kenar ve iç kenar sertleştirme)
        with g.lvl(1):
            box(g, (s * 0.68, SY0 + 0.015, SZ0 - 0.012), (0.98, 0.03, 0.024), bev=0.002)
            box(g, (s * 0.19, (SY0 + SY1) / 2, SZ0 - 0.012), (0.02, SY1 - SY0 - 0.02, 0.024), bev=0.002)
        # arka berkitmeler (köşebent) ve gövdeye payandalar
        with g.lvl(1):
            for xx in (0.55, 0.95):
                box(Drop(g, (0, 0, 1)), (s * xx, (SY0 + SY1) / 2 + 0.02, SZ0 - 0.022), (0.045, SY1 - SY0 - 0.08, 0.044), bev=0.003)
            box(Drop(g, (0, 0, 1)), (s * 0.68, 1.12, SZ0 - 0.02), (0.96, 0.04, 0.04), bev=0.003)
            for (yy, zz) in ((1.52, 1.12), (0.86, 1.18)):
                slab(g, (s * 0.55, yy + 0.04, SZ0 - 0.04), (s * (XO + 0.004), yy, zz), 0.05, 0.012, up=(0, 1, 0))
                cyl(g, (s * (XO + 0.008), yy, zz), 0.022, 0.016, 'x', n=10)
        # alt iç köşede cıvatalı takviye levhası (ref 04: iki sacda da, küçük kalkanın kenarından dışa)
        qx0, qx1 = sorted((s * DBL[0], s * DBL[1]))
        plate(Drop(g, (0, 0, -1)), rrect(qx0, DBL[2], qx1, DBL[3], 0.025), [], SZ1, SZ1 + 0.006, 'xy', bev=0.0015)
        with g.lvl(2):
            for xx in (0.55, 0.95):
                for k in range(8):
                    yy = lerp(0.56, 1.76, k / 7)
                    if not (xx < DBL[1] and yy < DBL[3] + 0.01):
                        rivet(g, (s * xx, yy, SZ1 + 0.0005), (0, 0, 1), 0.007)
            for k in range(7):
                xx = lerp(0.22, 1.14, k / 6)
                if not DBL[0] - 0.01 < xx < DBL[1] + 0.01:
                    rivet(g, (s * xx, 1.12, SZ1 + 0.0005), (0, 0, 1), 0.007)
            for (xx, yy) in rect_pts(DBL[0] + 0.022, DBL[1] - 0.022, DBL[2] + 0.022, DBL[3] - 0.022, 4, 6):
                rivet(g, (s * xx, yy, SZ1 + 0.0065), (0, 0, 1), 0.0085)
        # menteşe (düşey, üç boğum) ve kanat
        hinge(g, (s * 1.18, 1.10, (SZ0 + SZ1) / 2), 'y', 0.02, 1.15, knuckles=5)
        # menteşe kanatları: boğumlar sırayla sacın ve kanadın arka yüzüne, ön yüzde cıvata başları
        for k in (0, 2, 4):
            yk = 0.525 + 0.23 * (k + 0.5)
            with g.lvl(1):
                box(g, (s * 1.12, yk, SZ0 - 0.0025), (0.10, 0.19, 0.006), bev=0.0015)
            with g.lvl(2):
                for dy in (-0.06, 0.06):
                    rivet(g, (s * 1.105, yk + dy, SZ1 + 0.0005), (0, 0, 1), 0.0075)
        a = WA_L if s > 0 else WA_R
        M = wing_M(s, a)
        with g.at(M):
            plate(Split(g, 40.0), [(s * 0.012, SY0 + 0.02), (s * (0.012 + WING), SY0 + 0.02), (s * (0.012 + WING), SY1), (s * 0.012, SY1)], [],
                  SZ0, SZ1, 'xy', bev=0.002)
            plate(Split(g, 40.0), [(s * 0.012, 0.0), (s * (0.012 + WING), 0.0), (s * (0.012 + WING), BENT), (s * 0.012, BENT)], [], 0.0,
                  SZ1 - SZ0, 'xy', bev=0.002, M=bt)
            with g.lvl(1):
                box(Drop(g, (0, 0, 1)), (s * 0.40, (SY0 + SY1) / 2, SZ0 - 0.02), (0.04, SY1 - SY0 - 0.12, 0.04), bev=0.003)
                box(g, (s * (0.012 + WING / 2), SY0 + 0.035, SZ0 - 0.012), (WING, 0.03, 0.024), bev=0.002)
                # kanat tutamağı
                tube(g, [(s * 0.70, 1.05, SZ0), (s * 0.70, 1.07, SZ0 - 0.06), (s * 0.70, 1.23, SZ0 - 0.06), (s * 0.70, 1.25, SZ0)], 0.011, STEEL_C,
                     STEEL, n=8)
            with g.lvl(2):
                for k in range(8):
                    rivet(g, (s * 0.40, lerp(0.58, 1.74, k / 7), SZ1 + 0.0005), (0, 0, 1), 0.007)
            for k in (1, 3):
                yk = 0.525 + 0.23 * (k + 0.5)
                with g.lvl(1):
                    box(g, (s * 0.06, yk, SZ0 - 0.0025), (0.10, 0.19, 0.006), bev=0.0015)
                with g.lvl(2):
                    for dy in (-0.06, 0.06):
                        rivet(g, (s * 0.075, yk + dy, SZ1 + 0.0005), (0, 0, 1), 0.0075)
        wline(g, M @ Vector((s * 0.70, 1.07, SZ0 - 0.06)), M @ Vector((s * 0.70, 1.23, SZ0 - 0.06)), 0.04, 1.0)
        # kanadı tutan katlanır payanda (kanadın arkasından orta saca)
        pw = M @ Vector((s * 0.46, 1.62, SZ0 - 0.03))
        pc = Vector((s * 0.98, 1.62, SZ0 - 0.04))
        with g.lvl(1):
            slab(g, pc, pw, 0.035, 0.01, up=(0, 1, 0))
            cyl(g, tuple(pc), 0.014, 0.05, 'y', STEEL_C, STEEL, n=8)
            cyl(g, tuple(pw), 0.014, 0.05, 'y', STEEL_C, STEEL, n=8)
    # aralığın alt levhası (kızak yatağının altında). Keskin kenarlarından kopuk: 7 mm levhanın ön ve arka yüzü orta görünüşün
    # seyreltmesinde tek, arkaya bakan yüze iniyor, önden bakınca ardındaki karanlık görünüyordu (fark_orta 5d, 6d).
    boxr(Split(g, 40.0), -0.18, 0.18, SY0, 0.62, SZ0, SZ1, bev=0.002)
    # pencere çerçevesi (arka yüzde) ve kalkık zırh kapağı (ön yüzde, üst kenardan menteşeli)
    plate(g, rrect(-0.94, 1.46, -0.68, 1.78, 0.03, 2), [rrect(-0.90, 1.50, -0.72, 1.74, 0.02, 2)], SZ0 - 0.012, SZ0, 'xy', bev=0.002)
    with g.lvl(2):
        bolts_rect(g, -0.925, -0.695, 1.475, 1.765, SZ0 - 0.012, 4, 3, (0, 0, -1), 0.013)
        for (xx, yy) in rect_pts(-0.925, -0.695, 1.475, 1.765, 4, 3):
            if yy < 1.70:
                rivet(g, (xx, yy, SZ1 + 0.0005), (0, 0, 1), 0.008)
    hinge(g, (-0.81, 1.765, SZ1 + 0.012), 'x', 0.011, 0.20, knuckles=3)
    with g.at(Tr(-0.81, 1.765, SZ1 + 0.012) @ Rx(-math.radians(105.0))):
        box(Split(g, 40.0), (0, -0.13, 0.008), (0.24, 0.26, 0.009), bev=0.002)
        with g.lvl(1):
            box(g, (0, -0.24, 0.022), (0.08, 0.016, 0.02), STEEL_C, STEEL, bev=0.003)
    wspot(g, Tr(-0.81, 1.765, SZ1 + 0.012) @ Rx(-math.radians(105.0)) @ Vector((0, -0.24, 0.03)), 0.05, 0.9)


# ---------------------------------------------------------------- sağ ön: yatay dönüş (K2)
def traverse_station(g):
    """Sağ ön (TTT36): dişli kutusu, iki paralel el çarkı ve alıcı kadranları, ayarlı oturak, ayak dayanakları (sağdakinde
    ateşleme düğmesi), çarkların arkasında "T" su terazisi; Z.F. 20 E dürbünü kalkanın sağ yarısındaki pencereden bakar."""
    # dişli kutusu ve bağlantı flanşı
    boxr(g, -0.93, -0.50, 0.87, 1.13, 0.80, 1.19, bev=0.03, seg=2)
    plate(g, rrect(0.74, 0.80, 1.25, 1.20, 0.03), [], -0.50, -0.48, 'zy', bev=0.003)
    plate(g, rrect(0.84, 0.90, 1.15, 1.10, 0.03), [], -0.94, -0.928, 'zy', bev=0.002)
    with g.lvl(2):
        bolts_rect(g, 0.765, 1.225, 0.825, 1.175, -0.50, 6, 4, (-1, 0, 0), 0.016, plane='zy')
        bolts_rect(g, 0.86, 1.13, 0.92, 1.08, -0.94, 4, 3, (-1, 0, 0), 0.012, plane='zy')
        nipple(g, (-0.70, 1.13, 1.0), (0, 1, 0))
    # ortak milin yatakları ve iki el çarkı (mil z boyunca: ref 08)
    for (zc, sz) in ((0.785, -1), (1.205, 1)):
        cyl(g, (-0.85, 1.0, zc), 0.062, 0.03, 'z', n=20, bev=0.005)
        cyl(g, (-0.85, 1.0, zc + sz * 0.022), 0.024, 0.02, 'z', STEEL_C, STEEL, n=10)
    wheel_hw(g, (-0.85, 1.0, 0.753), (0, 0, -1), 0.19, spokes=4, rim=0.014, hub=0.045)
    wheel_hw(g, (-0.85, 1.0, 1.237), (0, 0, 1), 0.19, spokes=4, rim=0.014, hub=0.045)
    # alıcı (iki kadran, çarkların üstünde, nişancıya bakar)
    dial_box(g, (-0.945, 1.225, 0.995), (-1, 0, 0), (0, 1, 0), 0.37, 0.19, 0.14, n=2, needles=(0.4, 2.1))
    with g.lvl(1):
        box(g, (-0.955, 1.326, 0.995), (0.03, 0.012, 0.39), bev=0.003)
    # nişangâh dişli kutusu (yuvarlak kapaklı, arkada yukarıda)
    boxr(g, -0.64, -0.48, 1.36, 1.64, 0.40, 0.70, bev=0.025, seg=2)
    # kapak: düz flanş (cıvatalar onun yüzünde) ve ortada kabarık göbek; eskiden cıvatalar pahın içine gömülüyordu
    lathe(g, (-0.64, 1.50, 0.55), 'x', [(0.0, 0.0), (0.105, 0.0), (0.105, -0.012), (0.08, -0.012), (0.075, -0.026), (0.0, -0.03)], n=24)
    with g.lvl(2):
        bolt_ring(g, (-0.652, 1.50, 0.55), (-1, 0, 0), 0.092, 8, 0.013, a0=0.2)
    # Z.F. 20 E: objektif pencerenin arkasında, dirsek, göz merceği nişancıya (yana)
    O = Vector((-0.81, 1.62, 1.395))
    E = Vector((-0.81, 1.62, 1.04))
    P = Vector((-1.06, 1.52, 1.04))
    cylp(g, E, O - Vector((0, 0, 0.04)), 0.036, BLACK_C, BLACK, n=16)
    cylp(g, O - Vector((0, 0, 0.05)), O, 0.046, BLACK_C, BLACK, n=16, bev=0.004)
    cyl(g, tuple(O + Vector((0, 0, 0.002))), 0.04, 0.003, 'z', GLASS_C, GLASS, n=16)
    box(g, tuple(E + Vector((-0.01, 0, 0))), (0.10, 0.11, 0.10), BLACK_C, BLACK, bev=0.012)
    scope(g, P, E + (P - E).normalized() * 0.05, 0.03)
    with g.lvl(1):
        knob(g, tuple(E + Vector((0, 0.055, 0.0))), (0, 1, 0), 0.016, 0.018)
        knob(g, tuple(E + Vector((0, 0, -0.05))), (0, 0, -1), 0.013, 0.016)
    # dürbünü nişangâh kutusuna bağlayan mil ve taşıyıcı kol
    tube_segs(g, [(-0.60, 1.55, 0.70), (-0.66, 1.58, 0.86), (-0.79, 1.60, 0.99)], 0.02, D, STEEL, n=10)
    with g.lvl(1):
        box(g, (-0.66, 1.58, 0.86), (0.04, 0.04, 0.05), D, STEEL, bev=0.006)
        slab(g, (-0.52, 1.66, 1.10), (-0.79, 1.66, 1.06), 0.05, 0.014, up=(0, 0, 1))
        hexa(g, [(-0.50, 1.60, 1.05), (-0.48, 1.60, 1.05), (-0.48, 1.66, 1.07), (-0.50, 1.66, 1.07),
                 (-0.50, 1.60, 1.15), (-0.48, 1.60, 1.15), (-0.48, 1.66, 1.13), (-0.50, 1.66, 1.13)])
    # oturak (+x'e bakar), ayarlı kol, payanda, kelepçe
    sc = (-1.33, 0.70, 0.995)
    seat(g, sc, math.pi / 2, w=0.36, d=0.32, post=0.21)
    SEATS.append((sc, math.pi / 2))
    box(Drop(g, (0, -1, 0)), (-0.915, 0.475, 0.995), (0.83, 0.05, 0.065), bev=0.006)
    with g.lvl(1):
        cyl(g, (-1.33, 0.49, 0.995), 0.036, 0.09, 'y', n=14, bev=0.004)
        lever(g, (-1.33, 0.52, 1.03), (-1.39, 0.55, 1.10), 0.008, knob=0.016)
        slab(g, (-1.05, 0.50, 0.995), (-0.50, 0.74, 0.995), 0.045, 0.012, up=(0, 0, 1))
        for k in range(4):
            box(g, (-1.05 - k * 0.06, 0.502, 0.995), (0.012, 0.004, 0.03), HOLE_C, BLACK)
    # ayak dayanakları: kolun yanlarında eğik saclar; ateşleme düğmesi sağdakinde (öndeki, +z)
    for (zf, fire) in ((0.835, False), (1.155, True)):
        slab(g, (-0.95, 0.475, 0.995), (-0.95, 0.475, zf), 0.04, 0.03, up=(1, 0, 0))
        with g.at(Tr(-0.97, 0.53, zf) @ Rz(math.radians(-40.0))):
            box(g, (0, 0, 0), (0.008, 0.13, 0.20), bev=0.002, pat=P_TREAD)
            box(g, (0.006, -0.06, 0), (0.016, 0.012, 0.20), bev=0.002)
            if fire:
                lathe(g, (-0.004, 0.035, 0.0), 'x', [(0.0, 0.0), (0.024, 0.0), (0.024, -0.012), (0.014, -0.016), (0.016, -0.03), (0.0, -0.034)],
                      D, STEEL, n=14)
                cyl(g, (-0.042, 0.035, 0.0), 0.012, 0.012, 'x', BLACK_C, BLACK, n=12)
        wspot(g, Tr(-0.97, 0.53, zf) @ Rz(math.radians(-40.0)) @ Vector((-0.004, 0.02, 0)), 0.09, 1.1)
    # ateşleme kablosu: düğmeden kola, koldan gövdeye
    tube_segs(g, [(-1.00, 0.60, 1.155), (-0.92, 0.53, 1.10), (-0.88, 0.505, 1.04), (-0.52, 0.505, 1.04), (-0.495, 0.60, 1.02),
                  (-0.495, 0.66, 0.72), (-0.55, 0.66, 0.52)], 0.007, BLACK_C, RUBBER, n=6, lvl=1)
    # "T" su terazisi (çarkların arkasında) ve U tutamak
    box(g, (-0.545, 1.185, 0.55), (0.13, 0.014, 0.15), bev=0.003)
    with g.lvl(1):
        prism(g, [(0.47, 1.18), (0.63, 1.18), (0.63, 1.17), (0.49, 1.10)], -0.50, -0.488, 'zy')
        for (c, ax, L) in (((-0.56, 1.205, 0.55), 'z', 0.11), ((-0.56, 1.205, 0.55), 'x', 0.09)):
            cyl(g, c, 0.012, L, ax, BRASS_C, BRASS, n=10)
        box(g, (-0.56, 1.218, 0.55), (0.03, 0.004, 0.06), GLASS_C, GLASS)
        box(g, (-0.56, 1.218, 0.55), (0.05, 0.004, 0.022), GLASS_C, GLASS)
    tube(g, [(-0.48, 1.10, -0.10), (-0.585, 1.115, -0.10), (-0.60, 1.20, -0.10), (-0.585, 1.285, -0.10), (-0.48, 1.30, -0.10)], 0.013,
         STEEL_C, STEEL, n=8)
    wline(g, (-0.60, 1.14, -0.10), (-0.60, 1.26, -0.10), 0.04, 1.0)
    # yatay dönüş pinyonuna sürüş: dik mil, konik dişli kutusu, gövdenin altındaki pinyon gövdesi ve pinyon
    cylp(g, (-0.56, 0.87, 0.86), (-0.56, 0.60, 0.86), 0.022, D, STEEL, n=10)
    boxr(g, -0.64, -0.48, 0.48, 0.61, 0.78, 0.94, bev=0.012)
    with g.lvl(2):
        bolts_rect(g, 0.80, 0.92, 0.50, 0.59, -0.64, 3, 2, (-1, 0, 0), 0.011, plane='zy')
    pz = math.sqrt(0.883 ** 2 - 0.30 ** 2)
    lathe(Drop(g, (0, 1, 0)), (-0.30, 0.0, pz), 'y', [(0.0, 0.343), (0.07, 0.343), (0.075, 0.36), (0.075, 0.44), (0.0, 0.44)], n=18)
    cyl(g, (-0.30, 0.3125, pz), 0.040, 0.045, 'y', STEEL_C, STEEL, n=14)
    with g.lvl(2):
        qs = []
        for k in range(12):
            a = 2 * math.pi * k / 12
            qs.append(([(-0.30 + 0.040 * math.cos(a - 0.12), 0.334, pz + 0.040 * math.sin(a - 0.12)),
                        (-0.30 + 0.040 * math.cos(a + 0.12), 0.334, pz + 0.040 * math.sin(a + 0.12)),
                        (-0.30 + 0.050 * math.cos(a + 0.08), 0.334, pz + 0.050 * math.sin(a + 0.08)),
                        (-0.30 + 0.050 * math.cos(a - 0.08), 0.334, pz + 0.050 * math.sin(a - 0.08))], (0, 1, 0)))
            qs.append(([(-0.30 + 0.050 * math.cos(a - 0.08), 0.291, pz + 0.050 * math.sin(a - 0.08)),
                        (-0.30 + 0.050 * math.cos(a + 0.08), 0.291, pz + 0.050 * math.sin(a + 0.08)),
                        (-0.30 + 0.050 * math.cos(a + 0.08), 0.334, pz + 0.050 * math.sin(a + 0.08)),
                        (-0.30 + 0.050 * math.cos(a - 0.08), 0.334, pz + 0.050 * math.sin(a - 0.08))], (math.cos(a), 0, math.sin(a))))
        quads(g, qs, STEEL_C, STEEL)


# ---------------------------------------------------------------- sağ arka: yükseliş (K1)
def elevation_station(g):
    """Sağ arka (TTT36): yükseliş dişli kutusu, iki el çarkı ve kadranları, iki ayarlı oturak; direk üstünde iki kadranlı
    alıcı (ref 02, 08), pinyonun konik dişli kutusuna dikey mil, nişangâh kutusuna çapraz mil, çeyrek daire ölçeği."""
    boxr(g, -0.74, -0.50, 1.00, 1.40, -0.82, -0.36, bev=0.03, seg=2)
    plate(g, rrect(-0.86, 0.95, -0.32, 1.355, 0.03), [], -0.50, -0.48, 'zy', bev=0.003)
    with g.lvl(2):
        for (zz, yy) in rect_pts(-0.835, -0.345, 0.975, 1.33, 6, 3):
            if -0.83 < zz < -0.35 and 0.99 < yy < 1.41:
                continue          # üst sıranın ortası dişli kutusunun altında kalıyordu (oturma denetimi)
            hexnut(g, (-0.50, yy, zz), (-1, 0, 0), 0.016, washer=False, lvl=2)
        nipple(g, (-0.62, 1.40, -0.45), (0, 1, 0))
    # büyük el çarkı (eksen -x) ve yatağı
    cyl(g, (-0.775, 1.30, -0.60), 0.058, 0.07, 'x', n=20, bev=0.006)
    cyl(g, (-0.88, 1.30, -0.60), 0.026, 0.14, 'x', STEEL_C, STEEL, n=10)
    wheel_hw(g, (-0.975, 1.30, -0.60), (-1, 0, 0), 0.24, spokes=4, rim=0.016, hub=0.05)
    # ikinci çark arka yüzde (eksen -z) ve kadranı
    cyl(g, (-0.66, 1.12, -0.84), 0.05, 0.04, 'z', n=18, bev=0.005)
    cyl(g, (-0.66, 1.12, -0.88), 0.02, 0.06, 'z', STEEL_C, STEEL, n=10)
    wheel_hw(g, (-0.66, 1.12, -0.915), (0, 0, -1), 0.15, spokes=3, rim=0.012, hub=0.035)
    gauge(g, (-0.60, 1.335, -0.8235), (0, 0, -1), (0, 1, 0), 0.045, None, PAINT, needle=2.2)
    # direk üstünde iki kadranlı alıcı (çarkın üstünde, K1'e bakar)
    cylp(g, (-0.64, 1.40, -0.60), (-0.64, 1.645, -0.60), 0.026, n=12)
    with g.lvl(1):
        cylp(g, (-0.64, 1.40, -0.47), (-0.64, 1.60, -0.58), 0.012, n=8)
    dial_box(g, (-0.705, 1.725, -0.60), (-1, 0, 0), (0, 1, 0), 0.30, 0.16, 0.12, n=2, needles=(1.2, 2.6))
    with g.lvl(1):
        box(g, (-0.71, 1.812, -0.60), (0.03, 0.012, 0.32), bev=0.003)
    # oturaklar: K1 çarkın arkasında (+x'e bakar), ikinci tayfa ikinci çarkın arkasında (+z'ye bakar)
    s1 = (-1.47, 0.70, -0.60)
    seat(g, s1, math.pi / 2, w=0.36, d=0.32, post=0.21)
    SEATS.append((s1, math.pi / 2))
    box(Drop(g, (0, -1, 0)), (-0.985, 0.475, -0.60), (0.97, 0.05, 0.065), bev=0.006)
    s2 = (-0.70, 0.70, -1.42)
    seat(g, s2, 0.0, w=0.34, d=0.30, post=0.21)
    SEATS.append((s2, 0.0))
    slab(g, (-0.47, 0.465, -1.13), (-0.70, 0.475, -1.42), 0.065, 0.05, up=(0, 1, 0), drop=((0, -1, 0),))
    with g.lvl(1):
        for c in ((-1.47, 0.49, -0.60), (-0.70, 0.49, -1.42)):
            cyl(g, c, 0.036, 0.09, 'y', n=14, bev=0.004)
        lever(g, (-1.47, 0.52, -0.56), (-1.53, 0.55, -0.49), 0.008, knob=0.016)
        lever(g, (-0.66, 0.52, -1.42), (-0.59, 0.55, -1.47), 0.008, knob=0.016)
        slab(g, (-1.15, 0.50, -0.60), (-0.50, 0.76, -0.60), 0.045, 0.012, up=(0, 0, 1))
    # ayak dayanakları (K1)
    for zf in (-0.76, -0.44):
        slab(g, (-1.08, 0.475, -0.60), (-1.08, 0.475, zf), 0.04, 0.03, up=(1, 0, 0))
        with g.at(Tr(-1.10, 0.53, zf) @ Rz(math.radians(-40.0))):
            box(g, (0, 0, 0), (0.008, 0.13, 0.18), bev=0.002, pat=P_TREAD)
        wspot(g, Tr(-1.10, 0.53, zf) @ Rz(math.radians(-40.0)) @ Vector((-0.004, 0.02, 0)), 0.08, 1.0)
    # pinyonun konik dişli kutusuna dikey mil
    cylp(g, (-0.60, 1.00, -0.80), (-0.60, 0.69, -0.80), 0.022, D, STEEL, n=10)
    boxr(g, -0.66, -0.48, 0.55, 0.69, -0.98, -0.77, bev=0.014)
    lathe(g, (-0.66, 0.62, -0.914), 'x', [(0.0, 0.0), (0.05, 0.0), (0.05, -0.012), (0.035, -0.02), (0.0, -0.02)], n=16)
    with g.lvl(2):
        bolts_rect(g, -0.96, -0.79, 0.565, 0.675, -0.66, 3, 2, (-1, 0, 0), 0.011, plane='zy')
    # nişangâh kutusuna çapraz mil (iki ucunda kardan)
    tube_segs(g, [(-0.58, 1.28, -0.36), (-0.58, 1.33, -0.24), (-0.58, 1.46, 0.36), (-0.58, 1.48, 0.40)], 0.02, D, STEEL, n=10)
    with g.lvl(1):
        for c in ((-0.58, 1.305, -0.30), (-0.58, 1.47, 0.38)):
            box(g, c, (0.045, 0.045, 0.04), D, STEEL, bev=0.006)
    # çeyrek daire ölçeği: yan levhanın arka ucunda muyluyu saran yay (okuma kolları beşikte)
    xarc(Split(g, 40.0), TY, TZ, 0.205, 0.335, -XO - 0.012, -XO, 171.0, 282.0, n=24)
    with g.lvl(1):
        xarc(g, TY, TZ, 0.252, 0.282, -XO - 0.0145, -XO - 0.012, 173.0, 280.0, n=24, col=BRIGHT_C, cls=BRIGHT)
    with g.lvl(2):
        for f in (175.0, 225.0, 278.0):
            y, z = phi_at(0.31, f, TY, TZ)
            hexnut(g, (-XO - 0.012, y, z), (-1, 0, 0), 0.014, washer=False)


# ---------------------------------------------------------------- sol: tapa ayar makinesi
def fuze_setter(g):
    """Sol (TTT36): üst üste yatay iki tapa yuvası (ağızları arkaya, doldurucu fişeği arkadan sokar), volan, elektrikli alıcı
    kadranı ve daire ölçeği makinenin önünde (tapacı arkaya bakar), önde tapacının oturağı; ref 05, 07, 09'daki gövde."""
    poly = [(0.50, 0.24), (0.80, 0.24), (0.80, 0.86), (0.64, 1.02), (0.50, 1.02)]
    prism(g, poly, 0.80, 1.46, 'xz', bev=0.03, seg=2)
    plate(g, rrect(0.20, 0.74, 1.06, 1.50, 0.03), [], 0.48, 0.50, 'zy', bev=0.003)
    with g.lvl(2):
        bolts_rect(g, 0.225, 1.035, 0.765, 1.475, 0.50, 7, 4, (1, 0, 0), 0.016, plane='zy')
    # üst kapak (cıvatalı) ve kaldırma kulpu
    with g.lvl(1):
        box(g, (0.65, 1.468, 0.55), (0.24, 0.012, 0.50), bev=0.003)
        tube(g, [(0.58, 1.474, 0.66), (0.58, 1.52, 0.66), (0.72, 1.52, 0.66), (0.72, 1.474, 0.66)], 0.01, STEEL_C, STEEL, n=8)
    with g.lvl(2):
        for k in range(5):
            for xx in (0.545, 0.755):
                hexnut(g, (xx, 1.474, lerp(0.32, 0.78, k / 4)), (0, 1, 0), 0.012, washer=False)
    # iki tapa yuvası: arka yüzde ağızlar (bilezik, koyu iç)
    for yc in (1.02, 1.28):
        lathe(g, (0.65, yc, 0.24), 'z', [(0.062, 0.0), (0.062, -0.03), (0.07, -0.038), (0.092, -0.038), (0.096, -0.03), (0.096, 0.0)], n=24,
              closed=True)
        cyl(g, (0.65, yc, 0.236), 0.062, 0.002, 'z', HOLE_C, BLACK, n=20)
        with g.lvl(1):
            torus(g, (0.65, yc, 0.205), 'z', 0.079, 0.006, BRIGHT_C, BRIGHT, n=24, m=6)
        wring(g, (0.65, yc, 0.21), (0, 0, -1), 0.08)
    # volan (dış yüzde) ve tutamağı
    lathe(g, (0.80, 1.12, 0.62), 'x', [(0.0, 0.0), (0.03, 0.0), (0.03, 0.02), (0.11, 0.02), (0.15, 0.025), (0.155, 0.032), (0.155, 0.055),
                                       (0.148, 0.06), (0.11, 0.058), (0.04, 0.045), (0.0, 0.045)], n=28)
    with g.lvl(1):
        cylp(g, (0.86, 1.12 + 0.12, 0.62), (0.92, 1.12 + 0.12, 0.62), 0.012, BLACK_C, BLACK, n=10)
        cyl(g, (0.85, 1.12, 0.62), 0.022, 0.012, 'x', STEEL_C, STEEL, n=10)
    wring(g, (0.857, 1.12, 0.62), (1, 0, 0), 0.15)
    wspot(g, (0.90, 1.24, 0.62), 0.05, 1.2)
    # ön köşedeki eğik yüzde alıcı kadranı ve daire ölçeği (tapacıya döner)
    nrm = Vector((0.707, 0.0, 0.707))
    for (yy, nn) in ((1.30, 1), (1.06, 1)):
        c = Vector((0.72, yy, 0.94)) + nrm * 0.002
        dial_box(g, tuple(c), tuple((nrm + Vector((0, 0.25, 0))).normalized()), (0, 1, 0), 0.19, 0.19, 0.05, n=nn, needles=(0.9 if yy > 1.1 else 2.4,))
    # oturak (arkaya bakar) ve kolu
    s3 = (1.00, 0.70, 1.20)
    seat(g, s3, math.pi, w=0.36, d=0.32, post=0.21)
    SEATS.append((s3, math.pi))
    box(Drop(g, (0, -1, 0)), (0.75, 0.475, 1.20), (0.53, 0.05, 0.065), bev=0.006)
    with g.lvl(1):
        cyl(g, (1.00, 0.49, 1.20), 0.036, 0.09, 'y', n=14, bev=0.004)
        lever(g, (1.04, 0.52, 1.20), (1.10, 0.55, 1.27), 0.008, knob=0.016)
        slab(g, (0.86, 0.50, 1.20), (0.50, 0.74, 1.20), 0.045, 0.012, up=(0, 0, 1))
    # kablo: alıcıdan gövdeye
    tube_segs(g, [(0.66, 0.80, 0.50), (0.62, 0.70, 0.46), (0.52, 0.62, 0.42), (0.49, 0.56, 0.40)], 0.009, BLACK_C, RUBBER, n=6, lvl=1)


def junction(g):
    """Sağ yan levhanın dibinde dağıtım kutusu ve alıcıların kabloları (kayar halkalara)."""
    boxr(g, -0.60, -0.48, 0.52, 0.72, 0.30, 0.52, bev=0.014)
    with g.lvl(2):
        bolts_rect(g, 0.32, 0.50, 0.54, 0.70, -0.60, 3, 2, (-1, 0, 0), 0.011, plane='zy')
    with g.lvl(1):
        tube_segs(g, [(-0.80, 1.20, 0.85), (-0.70, 1.15, 0.79), (-0.62, 0.95, 0.70), (-0.58, 0.72, 0.50)], 0.009, BLACK_C, RUBBER, n=6)
        tube_segs(g, [(-0.70, 1.64, -0.50), (-0.68, 1.43, -0.40), (-0.62, 1.30, -0.33), (-0.56, 1.00, -0.30), (-0.55, 0.80, 0.0),
                      (-0.58, 0.72, 0.30)], 0.009, BLACK_C, RUBBER, n=6)


def elev_pinion(g):
    """Yükseliş pinyonu (yay ortada, beşiğin altında): iki yatak ayağı, mil yan levhadan konik dişli kutusuna."""
    PY, PZ = 0.62, -0.914
    for xx in (0.08, -0.08):
        prism(g, [(PZ - 0.07, YB), (PZ + 0.07, YB), (PZ + 0.04, PY + 0.045), (PZ - 0.04, PY + 0.045)], xx - 0.014, xx + 0.014, 'zy', bev=0.004)
        cyl(g, (xx, PY, PZ), 0.042, 0.034, 'x', n=16, bev=0.004)
    cyl(g, (-0.27, PY, PZ), 0.024, 0.42, 'x', D, STEEL, n=10)
    cyl(g, (0.11, PY, PZ), 0.024, 0.04, 'x', D, STEEL, n=10)
    cyl(g, (0.0, PY, PZ), 0.046, 0.09, 'x', STEEL_C, STEEL, n=16)
    with g.lvl(2):
        qs = []
        for k in range(14):
            a = 2 * math.pi * k / 14
            ca, sa = math.cos(a), math.sin(a)
            for (r0, r1) in ((0.046, 0.058),):
                p = lambda r, da, x: (x, PY + r * math.sin(a + da), PZ + r * math.cos(a + da))  # noqa: E731
                qs.append(([p(r1, -0.09, -0.045), p(r1, 0.09, -0.045), p(r1, 0.09, 0.045), p(r1, -0.09, 0.045)], (0, sa, ca)))
                qs.append(([p(r0, -0.15, -0.045), p(r1, -0.09, -0.045), p(r1, -0.09, 0.045), p(r0, -0.15, 0.045)], (0, -ca, sa)))
                qs.append(([p(r0, 0.15, -0.045), p(r1, 0.09, -0.045), p(r1, 0.09, 0.045), p(r0, 0.15, 0.045)], (0, ca, -sa)))
        quads(g, qs, STEEL_C, STEEL)
        nipple(g, (0.08, PY + 0.042, PZ), (0, 1, 0))
        nipple(g, (-0.08, PY + 0.042, PZ), (0, 1, 0))


# ================================================================ beşik (pitch): yerel (x, dy, dz), muylu eksenine göre
RAIL0, RAIL1 = 0.18, 2.62      # kızak rayları: kama yuvasının yanakları ve ceketin kızakları üstünde kayar
TRO0 = 0.45                    # oluğun taban levhası
BEAM0, BEAM1 = 0.50, 2.55      # perçinli yan kirişler (ref 08)
RCY, RCR = 0.50, 0.112         # reküperatör (namlunun üstünde, TTT36); çapı ceketin ~0,83'ü (ref 03, 08)
RCZ0, RCZ1 = 0.52, 3.06
BFY, BFR = -0.04, 0.065        # fren silindiri (namlunun altında)
BFZ0, BFZ1 = 0.53, 2.952
BRZ0, BRZ1 = 2.62, 2.90        # ön kızak yatağı (kalkan aralığından geçer)
BRR0, BRR1 = 0.146, 0.16
SSZ = 2.85                     # küçük kalkanın arka yüzü
JKR = 0.135                    # ceketin yarıçapı
# muylu dirseğinin (z, y) çizgisi: önde yan kirişe flanş, altta halat kulağına inen kenar, muylu göbeğini saran yay
BRK = ([(0.78, 0.11), (0.78, -0.13), (0.60, -0.16), (0.30, -0.185), (0.02, -0.21), (-0.12, -0.225), (-0.19, -0.24), (-0.29, -0.24),
        (-0.34, -0.19), (-0.30, -0.10)]
       + [(0.16 * math.cos(math.radians(a)), 0.16 * math.sin(math.radians(a))) for a in range(200, 34, -15)] + [(0.30, 0.11)])
CLV = [(-0.32, -0.20), (-0.32, -0.305), (-0.295, -0.35), (-0.25, -0.362), (-0.205, -0.35), (-0.18, -0.305), (-0.18, -0.20)]


def trunnion_brackets(g):
    """Muyluları taşıyan iki ağır yarım dirsek (TTT36 'two heavy half-brackets'): dirsek levhası, muylu göbeği ve pimi, iç yüzde
    cıvata halkası, yan kirişe bağlanan iç flanş ve cıvataları, altta dengeleyici halatının çatal kulağı ve pimi; aralarında
    çapraz bağ (yükseliş yayının gövdesi altına bağlı)."""
    for s in (1, -1):
        plate(Split(g, 40.0), fillet_poly(BRK, 0.02, 2), [], s * 0.30, s * 0.42, 'zy', bev=0.008)
        lathe(g, (s * 0.29, 0.0, 0.0), 'x', [(0.0, 0.0), (0.150, 0.0), (0.162, s * 0.008), (0.162, s * 0.132), (0.150, s * 0.14),
                                            (0.0, s * 0.14)], n=36)
        cyl(g, (s * 0.438, 0.0, 0.0), 0.09, 0.016, 'x', STEEL_C, STEEL, n=24)
        with g.lvl(2):
            bolt_ring(g, (s * 0.29, 0.0, 0.0), (-s, 0, 0), 0.125, 8, 0.018, a0=0.39)
            nipple(g, (s * 0.36, 0.162, 0.0), (0, 1, 0))
        # yan kirişe iç flanş ve cıvataları
        boxr(g, s * 0.262, s * 0.30, -0.13, 0.11, 0.45, 0.78, bev=0.004)
        with g.lvl(2):
            for zz in (0.51, 0.63, 0.75):
                for yy in (-0.08, 0.06):
                    hexnut(g, (s * 0.42, yy, zz), (s, 0, 0), 0.018, washer=False)
        # dengeleyici halatının çatal kulağı (iki levha), pimi, başı ve somunu
        with g.lvl(1):
            for xc in (s * 0.2975, s * 0.4225):
                prism(g, CLV, xc - 0.0075, xc + 0.0075, 'zy', bev=0.003)
        cyl(g, (s * 0.36, -0.30, -0.25), 0.022, 0.16, 'x', BRIGHT_C, BRIGHT, n=12)
        with g.lvl(1):
            cyl(g, (s * 0.285, -0.30, -0.25), 0.032, 0.01, 'x', STEEL_C, STEEL, n=12)
            hexnut(g, (s * 0.43, -0.30, -0.25), (s, 0, 0), 0.034, col=STEEL_C, cls=STEEL, lvl=1)
    boxr(g, -0.30, 0.30, -0.20, -0.13, -0.22, 0.28, bev=0.006)
    with g.lvl(2):
        for zz in (-0.15, 0.03, 0.21):
            for s in (1, -1):
                hexnut(g, (s * 0.20, -0.20, zz), (0, -1, 0), 0.016, washer=False)


def trough(g):
    """Oluk beşik (ref 08): iki yan duvar ve üstlerinde kızak rayları (parlak sürtünme şeridi), taban levhası ve arka çubuğu,
    perçinli yan kirişler (gövde levhası, iki flanş), ön uçta iki delikli kapak levhası; sağda geri tepme göstergesi (700–1.190
    mm, TTT36)."""
    for s in (1, -1):
        boxr(Drop(Split(g, 40.0), (0, 1, 0)), s * 0.20, s * 0.24, -0.14, 0.24, RAIL0, RAIL1, bev=0.003)
        boxr(Drop(g, (0, -1, 0)), s * 0.20, s * 0.24, 0.24, 0.27, RAIL0, RAIL1, STEEL_C, STEEL, bev=0.003)
        boxr(Drop(g, (0, -1, 0)), s * 0.205, s * 0.235, 0.27, 0.28, RAIL0 + 0.005, RAIL1 - 0.005, BRIGHT_C, BRIGHT, bev=0.002)
        # yan kiriş: gövde levhası (flanşların arasında, ortak yüz yok) ve iki flanş
        boxr(Split(g, 40.0), s * 0.240, s * 0.262, -0.09, 0.19, BEAM0 + 0.005, BEAM1 - 0.005, bev=0.002)
        for (y0, y1) in ((0.185, 0.20), (-0.10, -0.085)):
            boxr(Split(g, 40.0), s * 0.240, s * 0.285, y0, y1, BEAM0, BEAM1, bev=0.002)
        with g.lvl(2):
            zz = BEAM0 + 0.05
            while zz < BEAM1 - 0.02:
                for yy in (-0.045, 0.13):
                    if s < 0 and yy > 0.05 and 1.50 < zz < 2.20:
                        continue                      # geri tepme göstergesinin levhası
                    if yy < 0 and zz < 0.80:
                        continue                      # muylu dirseğinin iç flanşı örter
                    rivet(g, (s * 0.262, yy, zz), (s, 0, 0), 0.0075)
                if not 0.60 < zz + 0.05 < 1.50:       # üst flanşta dirsek levhası (reküperatör desteği) örter
                    rivet(g, (s * 0.272, 0.20, zz + 0.05), (0, 1, 0), 0.007)
                rivet(g, (s * 0.272, -0.10, zz + 0.05), (0, -1, 0), 0.007)
                zz += 0.10
            for zz in (0.40, 1.50):
                nipple(g, (s * 0.24, 0.20, zz), (s, 0, 0))
    boxr(Split(g, 40.0), -0.20, 0.20, -0.14, -0.11, TRO0, RAIL1, bev=0.002)
    boxr(Drop(g, (0, -1, 0)), -0.20, 0.20, -0.11, -0.09, TRO0, TRO0 + 0.05, bev=0.004)
    # ön kapak levhası: namlu ve fren silindiri delikleri (ön yüzü duvarların 5 mm önünde: ortak yüz yok)
    plate(Split(g, 40.0), rrect(-0.24, -0.145, 0.24, 0.375, 0.03), [circle(0.0, BY, 0.147, 32), circle(0.0, BFY, 0.067, 20)],
          RAIL1 - 0.035, RAIL1 + 0.005, 'xy', bev=0.004)
    with g.lvl(2):
        for (xx, yy) in ((0.205, 0.33), (-0.205, 0.33), (0.205, -0.11), (-0.205, -0.11), (0.11, -0.115), (-0.11, -0.115)):
            hexnut(g, (xx, yy, RAIL1 + 0.005), (0, 0, 1), 0.016, washer=False)
    # geri tepme göstergesi (sağ yan kirişte): ölçek levhası, kılavuz çubuğu, itilen sürgü, çizgiler
    with g.lvl(1):
        boxr(g, -0.270, -0.262, 0.10, 0.17, 1.55, 2.15, bev=0.002)
        cylp(g, (-0.276, 0.118, 1.56), (-0.276, 0.118, 2.14), 0.004, BRIGHT_C, BRIGHT, n=6)
        box(g, (-0.276, 0.118, 1.83), (0.012, 0.022, 0.03), STEEL_C, STEEL, bev=0.002)
    with g.lvl(2):
        for k in range(11):
            long_ = k % 5 == 0
            box(g, (-0.2705, 0.162 if not long_ else 0.158, 1.60 + k * 0.05), (0.001, 0.014 if not long_ else 0.022, 0.003), HOLE_C, BLACK)


def buffer_(g):
    """Fren silindiri (namlunun altında, oluğun içinde): arkada salmastra başlığı ve cıvataları, üç bilezik ve oluğa eyerleri,
    önde dolum tıpası; ön ucu kızak yatağına kayışla bağlı."""
    lathe(g, (0.0, BFY, 0.0), 'z', [(0.031, BFZ0), (0.047, BFZ0), (0.050, BFZ0 + 0.004), (0.050, 0.572), (0.058, 0.576), (BFR, 0.584),
                                    (BFR, 2.87), (0.061, 2.90), (0.048, 2.928), (0.025, 2.946), (0.0, BFZ1)], n=24)
    for zb in (1.05, 1.75, 2.45):
        lathe(g, (0.0, BFY, 0.0), 'z', [(0.064, zb - 0.02), (0.069, zb - 0.02), (0.069, zb + 0.02), (0.064, zb + 0.02)], n=24, closed=True)
        boxr(Drop(g, (0, -1, 0)), -0.045, 0.045, -0.11, -0.09, zb - 0.02, zb + 0.02, bev=0.002)
    with g.lvl(2):
        bolt_ring(g, (0.0, BFY, BFZ0), (0, 0, -1), 0.040, 6, 0.010, a0=0.5)
        hexnut(g, (0.0, BFY, BFZ1 - 0.004), (0, 0, 1), 0.026)
    plate(g, rrect(-0.08, -0.118, 0.08, 0.052, 0.015), [circle(0.0, BFY, 0.066, 24)], 2.80, 2.83, 'xy', bev=0.003)
    with g.lvl(2):
        for s in (1, -1):
            hexnut(g, (s * 0.066, -0.105, 2.83), (0, 0, 1), 0.012, washer=False)


def front_bearing(g):
    """Ön kızak yatağı (kalkan aralığından geçer): halka, iki kenar boncuğu ve bronz burç; üstünde eyer ve küçük kalkanı taşıyan
    hafif çerçeve (TTT36 'a light frame'): iki ayak, reküperatörü saran bilezik ve kulakları; yağlama nipelleri."""
    lathe(g, (0.0, BY, 0.0), 'z', [(BRR0, BRZ0), (BRR1, BRZ0), (BRR1, BRZ1), (BRR0, BRZ1)], n=40, closed=True)
    with g.lvl(1):
        lathe(g, (0.0, BY, 0.0), 'z', [(0.1455, BRZ1 - 0.003), (0.150, BRZ1 - 0.003), (0.150, BRZ1 + 0.003), (0.1455, BRZ1 + 0.003)],
              BRASS_C, BRASS, n=40, closed=True)
        for zz in (BRZ0 + 0.03, BRZ1 - 0.03):
            torus(g, (0.0, BY, zz), 'z', BRR1, 0.005, n=40, m=6)
    with g.lvl(2):
        for s in (1, -1):
            nipple(g, (s * BRR1, BY, 2.76), (s, 0, 0))
    # eyer (halkanın üstünde) ve çerçevenin ayakları
    arc = [(0.155 * math.cos(math.radians(a)), BY + 0.155 * math.sin(math.radians(a))) for a in range(15, 166, 10)]
    plate(g, arc + [(-0.155, 0.38), (0.155, 0.38)], [], 2.66, 2.78, 'xy', bev=0.006)
    for s in (1, -1):
        slab(g, (s * 0.1375, 0.37, 2.713), (s * 0.1375, 0.94, 2.826), 0.05, 0.035, up=(0, 0, 1))
    # reküperatörü saran bilezik ve ayaklara kulakları
    lathe(g, (0.0, RCY, 0.0), 'z', [(RCR - 0.002, 2.70), (RCR + 0.014, 2.70), (RCR + 0.014, 2.78), (RCR - 0.002, 2.78)], n=32, closed=True)
    for s in (1, -1):
        box(g, (s * (RCR + 0.022), RCY, 2.74), (0.03, 0.05, 0.08), bev=0.004)
    with g.lvl(2):
        for s in (1, -1):
            hexnut(g, (s * (RCR + 0.022), RCY + 0.025, 2.74), (0, 1, 0), 0.016, washer=False)
            for yy in (0.45, 0.62, 0.80):
                rivet(g, (s * 0.155, yy, 2.715 + (yy - 0.38) / 0.56 * 0.111), (s, 0, 0), 0.006)


def recuperator(g):
    """Reküperatör (namlunun üstünde, TTT36): silindir, iki bilezik, arka başlık ve cıvataları, önde dolum vanası; arkada ağır
    üçgen dirsek (yan levhaları kirişlere iner) ve üstünde kadranlı nişangâh direği (TTT36)."""
    lathe(g, (0.0, RCY, 0.0), 'z', [(0.036, RCZ0), (0.052, RCZ0), (0.055, RCZ0 + 0.005), (0.055, 0.552), (0.095, 0.556), (RCR, 0.57),
                                    (RCR, 2.994), (RCR + 0.013, 2.998), (RCR + 0.013, 3.026), (RCR + 0.009, 3.030), (0.100, 3.030),
                                    (0.097, 3.034), (0.046, 3.036), (0.046, 3.052), (0.040, 3.058), (0.0, RCZ1 + 0.002)], n=32)
    for zb in (1.25, 1.95):
        lathe(g, (0.0, RCY, 0.0), 'z', [(RCR - 0.001, zb - 0.022), (RCR + 0.006, zb - 0.022), (RCR + 0.006, zb + 0.022), (RCR - 0.001, zb + 0.022)], n=32,
              closed=True)
    with g.lvl(2):
        bolt_ring(g, (0.0, RCY, 0.553), (0, 0, -1), 0.076, 8, 0.014, a0=0.2)
        bolt_ring(g, (0.0, RCY, 3.030), (0, 0, 1), 0.1105, 10, 0.011, a0=0.31)
        for zb in (1.25, 1.95):
            hexnut(g, (0.0, RCY + RCR + 0.006, zb), (0, 1, 0), 0.014, washer=False)
    # dolum vanası ve koruma kapağı (önde üstte); ön kapağın ortasında tıpa
    with g.lvl(1):
        hexnut(g, (0.0, RCY, 3.058), (0, 0, 1), 0.022, col=STEEL_C, cls=STEEL, washer=False, lvl=1)
        cyl(g, (0.0, RCY + RCR + 0.006, 2.93), 0.016, 0.014, 'y', BRASS_C, BRASS, n=12)
        hexnut(g, (0.0, RCY + RCR + 0.013, 2.93), (0, 1, 0), 0.02, col=BRASS_C, cls=BRASS, washer=False, lvl=1)
    # arka dirsek: kalın blok (reküperatörü sarar) ve iki yanda kirişlere inen üçgen levha
    plate(Split(g, 40.0), rrect(-0.28, 0.36, 0.28, 0.66, 0.035), [circle(0.0, RCY, RCR + 0.0005, 32)], 0.62, 1.05, 'xy', bev=0.008)
    for s in (1, -1):
        prism(Split(g, 40.0), [(0.64, 0.20), (1.45, 0.20), (1.04, 0.60), (0.64, 0.60)], s * 0.265, s * 0.285, 'zy', bev=0.004)
        with g.lvl(2):
            for zz in (0.75, 0.95, 1.15, 1.35):
                hexnut(g, (s * 0.285, 0.235, zz), (s, 0, 0), 0.016, washer=False)
            for zz in (0.70, 0.86, 1.00):
                hexnut(g, (s * 0.285, 0.50, zz), (s, 0, 0), 0.016, washer=False)
    with g.lvl(2):
        for (xx, yy) in ((0.21, 0.42), (-0.21, 0.42), (0.21, 0.60), (-0.21, 0.60), (0.0, 0.632)):
            hexnut(g, (xx, yy, 1.05), (0, 0, 1), 0.018, washer=False)
            hexnut(g, (xx, yy, 0.62), (0, 0, -1), 0.018, washer=False)
    # kadranlı nişangâh direği (Rundblickfernrohr yuvası), payandası, kelepçe topuzu
    with g.lvl(1):
        cylp(g, (-0.20, 0.655, 0.80), (-0.20, 0.95, 0.80), 0.024, n=12)
        box(g, (-0.20, 0.985, 0.80), (0.075, 0.07, 0.075), bev=0.01)
        box(g, (-0.20, 1.024, 0.80), (0.05, 0.008, 0.05), STEEL_C, STEEL, bev=0.002)
        knob(g, (-0.2375, 0.985, 0.80), (-1, 0, 0), 0.013, 0.014)
        cylp(g, (-0.20, 0.655, 0.97), (-0.20, 0.86, 0.815), 0.010, n=8)
    wspot(g, (-0.252, 0.985, 0.80), 0.03, 0.9)


def small_shield(g):
    """Küçük kalkan (TTT36: reküperatörün önünde hafif çerçeveyle taşınır): 7 mm sac, reküperatör deliği ve kenar boncuğu, üst
    kenarı 30° geriye kıvrık; eyere inen dirsek, ayak kelepçeleri, perçinler."""
    plate(Split(g, 40.0), [(-0.26, 0.36), (0.26, 0.36), (0.26, 0.96), (-0.26, 0.96)], [circle(0.0, RCY, RCR + 0.004, 28)], SSZ, SSZ + 0.007,
          'xy', bev=0.002)
    plate(Split(g, 40.0), [(-0.26, 0.0), (0.26, 0.0), (0.26, 0.12), (-0.26, 0.12)], [], 0.0, 0.007, 'xy', bev=0.002,
          M=Tr(0.0, 0.96, SSZ) @ Rx(-math.radians(30.0)))
    with g.lvl(1):
        torus(g, (0.0, RCY, SSZ + 0.008), 'z', RCR + 0.011, 0.0055, n=28, m=6)
        boxr(g, -0.15, 0.15, 0.362, RCY - RCR, 2.775, SSZ, bev=0.004)
        for s in (1, -1):
            box(g, (s * 0.1375, 0.925, SSZ - 0.012), (0.05, 0.05, 0.024), bev=0.004)
            box(g, (s * 0.25, 0.66, SSZ - 0.01), (0.012, 0.56, 0.02), bev=0.002)
    with g.lvl(2):
        for s in (1, -1):
            for yy in (0.905, 0.945):
                rivet(g, (s * 0.1375, yy, SSZ + 0.007), (0, 0, 1), 0.007)
            for xx in (0.05, 0.12):
                rivet(g, (s * xx, 0.377, SSZ + 0.007), (0, 0, 1), 0.007)
            for yy in (0.42, 0.60, 0.78):
                rivet(g, (s * 0.25, yy, SSZ + 0.007), (0, 0, 1), 0.0065)


def elev_arc(g):
    """Yükseliş yayı (TTT36: dişli kenarlı yay, beşiğin altında): muylu merkezli dış dişli kenar (38 diş; pinyon dünyada φ 230°,
    yayın yerelde 227–320° arası kavraşır), hafifletme delikli gövde levhası çapraz bağa ve oluğun tabanına bağlı."""
    xarc(Split(g, 40.0), 0.0, 0.0, 0.50, 0.53, -0.05, 0.05, 215.0, 330.0, n=46)
    rim = []
    for k in range(24):
        f = 330.0 - (330.0 - 215.0) * k / 23
        yy, zz = phi_at(0.505, f)
        rim.append((zz, yy))
    web = rim + [(0.47, -0.14), (0.30, -0.19), (-0.26, -0.19), (-0.38, -0.215)]
    holes = [circle(0.0, -0.345, 0.07, 20), circle(0.215, -0.30, 0.048, 16), circle(-0.215, -0.30, 0.048, 16)]
    plate(Split(g, 40.0), web, holes, -0.016, 0.016, 'zy', bev=0.004)
    with g.lvl(1):
        for (cz, cy, r) in ((0.0, -0.345, 0.07), (0.215, -0.30, 0.048), (-0.215, -0.30, 0.048)):
            lathe(g, (0.0, cy, cz), 'x', [(r, -0.022), (r + 0.012, -0.022), (r + 0.012, 0.022), (r, 0.022)], n=20, closed=True)
    with g.lvl(2):
        N, f0, f1 = 38, 227.0, 320.0
        p = (f1 - f0) / N
        r0, r1, W = 0.529, 0.546, 0.045        # pinyonun diş ucu muyludan 0,5425: kavrama 3,5 mm

        def P(r, f, x):
            a = math.radians(f)
            return (x, r * math.sin(a), -r * math.cos(a))
        qs = []
        for k in range(N):
            fc = f0 + (k + 0.5) * p
            a0, a1, b0, b1 = fc - 0.28 * p, fc + 0.28 * p, fc - 0.46 * p, fc + 0.46 * p
            fr = math.radians(fc)
            rad = (0.0, math.sin(fr), -math.cos(fr))
            tng = (0.0, math.cos(fr), math.sin(fr))
            qs.append(([P(r1, a0, -W), P(r1, a1, -W), P(r1, a1, W), P(r1, a0, W)], rad))
            qs.append(([P(r0, b0, -W), P(r1, a0, -W), P(r1, a0, W), P(r0, b0, W)], (0.0, -tng[1], -tng[2])))
            qs.append(([P(r0, b1, -W), P(r1, a1, -W), P(r1, a1, W), P(r0, b1, W)], tng))
            for sx in (-1, 1):
                qs.append(([P(r0, b0, sx * W), P(r0, b1, sx * W), P(r1, a1, sx * W), P(r1, a0, sx * W)], (sx, 0.0, 0.0)))
        quads(g, qs, STEEL_C, STEEL)
        for f in (222.0, 268.0, 324.0):
            yy, zz = phi_at(0.515, f)
            for sx in (-1, 1):
                hexnut(g, (sx * 0.05, yy, zz), (sx, 0, 0), 0.013, washer=False)


def reader_arms(g):
    """Sağ muylu ucunda (beşikle döner) yükseliş okuma kolu: göbek, uzun kol ve çeyrek daire ölçeğinin üstünde gezen gösterge;
    kısa kol nişangâh okuma milinin yuvasına (TTT36: alıcıların mekanizması sağ muyluda)."""
    X0 = -(XO + BOSS_T + CAP_T)
    cyl(g, (X0 - 0.0095, 0.0, 0.0), 0.04, 0.017, 'x', STEEL_C, STEEL, n=16)
    cyl(g, (-0.5875, 0.0, 0.0), 0.06, 0.025, 'x', n=24, bev=0.004)
    plate(g, [(-0.026, -0.045), (0.026, -0.045), (0.016, -0.268), (-0.016, -0.268)], [], -0.597, -0.585, 'zy', bev=0.002)
    boxr(g, -0.597, -0.500, -0.2725, -0.2585, -0.007, 0.007, bev=0.002)
    with g.lvl(1):
        box(g, (-0.5015, -0.2655, 0.0), (0.003, 0.016, 0.004), BRIGHT_C, BRIGHT)
    fa = math.radians(240.0)
    dv = (-math.cos(fa), math.sin(fa))
    pv = (-dv[1], dv[0])
    pts = [(dv[0] * 0.04 + pv[0] * 0.02, dv[1] * 0.04 + pv[1] * 0.02), (dv[0] * 0.17 + pv[0] * 0.014, dv[1] * 0.17 + pv[1] * 0.014),
           (dv[0] * 0.17 - pv[0] * 0.014, dv[1] * 0.17 - pv[1] * 0.014), (dv[0] * 0.04 - pv[0] * 0.02, dv[1] * 0.04 - pv[1] * 0.02)]
    plate(g, pts, [], -0.612, -0.600, 'zy', bev=0.002)
    cyl(g, (-0.606, 0.0, 0.0), 0.045, 0.012, 'x', n=20, bev=0.002)
    hy, hz = phi_at(0.17, 240.0)
    cyl(g, (-0.606, hy, hz), 0.026, 0.024, 'x', n=14, bev=0.003)
    with g.lvl(1):
        hexnut(g, (-0.612, 0.0, 0.0), (-1, 0, 0), 0.036, col=STEEL_C, cls=STEEL, washer=False, lvl=1)
        cyl(g, (-0.622, hy, hz), 0.012, 0.012, 'x', STEEL_C, STEEL, n=10)
    with g.lvl(2):
        for a in (0.4, 2.5, 4.6):
            hexnut(g, (-0.600, 0.053 * math.sin(a), -0.053 * math.cos(a)), (-1, 0, 0), 0.01, washer=False)


# ================================================================ geri tepen kısım (recoil)
BRP = [(-0.19, 0.01), (0.19, 0.01), (0.19, 0.283), (0.235, 0.283), (0.235, 0.39), (-0.235, 0.39), (-0.235, 0.283), (-0.19, 0.283)]


def breech(g):
    """Kama yuvası (dörtgen; üstte raylara oturan yanaklar) ve yatay sürgülü kama (sağa açılır, kolu sağ arkada), elektrikli
    ateşleme başlığı ve kablosu (TTT36: ateşleme düğmesi K2'nin ayak dayanağında), solda kablo kutusu."""
    plate(Split(g, 40.0), fillet_poly(BRP, 0.012, 2), [], -0.03, 0.50, 'xy', bev=0.01)
    boxr(g, -0.215, 0.17, 0.07, 0.33, -0.05, 0.13, STEEL_C, STEEL, bev=0.006)
    with g.lvl(1):
        lathe(g, (0.0, BY, 0.0), 'z', [(0.0, -0.085), (0.03, -0.085), (0.04, -0.08), (0.045, -0.07), (0.045, -0.05)], D, STEEL, n=20)
        cyl(g, (0.0, BY, -0.0872), 0.012, 0.005, 'z', BRASS_C, BRASS, n=10)
        # kamanın arka yüzünde kavrama oyukları
        for yy in (0.10, 0.30):
            box(g, (-0.07, yy, -0.0505), (0.16, 0.012, 0.001), HOLE_C, BLACK)
    # kama kolu (sağ arka, kısa: 90°'de geri teperken platforma değmesin)
    cyl(g, (-0.16, 0.36, -0.045), 0.03, 0.03, 'z', STEEL_C, STEEL, n=14, bev=0.003)
    slab(g, (-0.16, 0.36, -0.066), (-0.222, 0.215, -0.066), 0.036, 0.012, up=(1, 0, 0), col=STEEL_C, cls=STEEL)
    cylp(g, (-0.225, 0.215, -0.07), (-0.225, 0.215, -0.092), 0.012, BLACK_C, BLACK, n=10)
    sphere(g, (-0.225, 0.215, -0.097), 0.015, BLACK_C, BLACK, n=12, m=6)
    wspot(g, (-0.225, 0.215, -0.097), 0.03, 1.2)
    # ateşleme kablosu: başlıktan sol yandaki kutuya
    with g.lvl(1):
        tube_segs(g, [(0.03, 0.19, -0.088), (0.11, 0.17, -0.068), (0.18, 0.16, -0.045), (0.197, 0.16, -0.01), (0.197, 0.16, 0.03)], 0.006,
                  BLACK_C, RUBBER, n=6)
        boxr(g, 0.19, 0.205, 0.12, 0.22, 0.02, 0.14, bev=0.003)
    with g.lvl(2):
        for (yy, zz) in ((0.135, 0.035), (0.205, 0.035), (0.135, 0.125), (0.205, 0.125)):
            hexnut(g, (0.205, yy, zz), (1, 0, 0), 0.008, washer=False)
        # kama yuvasının arka yüzü: altta ve yanaklarda cıvatalar (kama ve kol göbeğinin dışında)
        for (xx, yy) in ((-0.15, 0.035), (-0.05, 0.035), (0.05, 0.035), (0.15, 0.035), (-0.215, 0.365), (-0.07, 0.365),
                         (0.07, 0.365), (0.215, 0.365)):
            hexnut(g, (xx, yy, -0.03), (0, 0, -1), 0.016, washer=False)
    wline(g, (-0.20, 0.10, -0.05), (-0.20, 0.32, -0.05), 0.03, 0.7)


def top_gear(g):
    """Kama yuvasının üstünde reküperatör piston kolunun bağlantısı: yuva, taşıyıcı, köpek kavrama ve kolu; altta fren kulağı,
    fren çubuğu ve somunu."""
    boxr(g, -0.07, 0.07, 0.389, 0.45, 0.10, 0.40, bev=0.012)
    boxr(g, -0.04, 0.04, 0.449, 0.475, 0.16, 0.30, bev=0.006)
    lathe(g, (0.0, RCY, 0.0), 'z', [(0.0, 0.18), (0.052, 0.18), (0.052, 0.276), (0.040, 0.279), (0.040, 0.287), (0.046, 0.29),
                                    (0.046, 0.336), (0.035, 0.342)], n=20)
    cylp(g, (0.0, RCY, 0.336), (0.0, RCY, 1.85), 0.035, BRIGHT_C, BRIGHT, n=16)
    with g.lvl(1):
        lever(g, (0.072, 0.43, 0.30), (0.072, 0.53, 0.20), 0.008, knob=0.014)
        for k in range(6):
            a = 2 * math.pi * (k + 0.5) / 6
            box(g, (0.046 * math.cos(a), RCY + 0.046 * math.sin(a), 0.283), (0.012, 0.016, 0.008), STEEL_C, STEEL, M=Rz(a))
    with g.lvl(2):
        bolts_rect(g, -0.05, 0.05, 0.12, 0.38, 0.45, 2, 3, (0, 1, 0), 0.012, plane='xz')
        nipple(g, (-0.07, 0.42, 0.25), (-1, 0, 0))
    wspot(g, (0.072, 0.53, 0.20), 0.03, 1.0)
    # fren kulağı ve çubuğu
    # ön yüzü somunu taşıyacak kadar derin (eskiden somun yüzün altından 18 mm taşıyordu); alt kenar beşik oluğunun arka
    # çubuğunun (üstü y -0,09) 5 mm üstünde, geri tepmede de
    prism(g, [(0.18, 0.015), (0.42, 0.015), (0.42, -0.085), (0.21, -0.085), (0.18, -0.055)], -0.05, 0.05, 'zy', bev=0.004)
    cylp(g, (0.0, BFY, 0.40), (0.0, BFY, 1.95), 0.03, BRIGHT_C, BRIGHT, n=16)
    with g.lvl(1):
        hexnut(g, (0.0, BFY, 0.42), (0, 0, 1), 0.07, col=STEEL_C, cls=STEEL, washer=False, lvl=1)


def barrel(g):
    """Ceket (kalkanın önünde ~1,25 m kalın kılıf: ref 01, 03, 12), arka flanşı ve cıvataları, kızakları ve payandaları, önde
    oyuklu bağlantı bileziği; L/74 namlu (ağız freni yok), ağız bileziği, namlu içi."""
    lathe(Drop(g, (0, 0, -1)), (0.0, BY, 0.0), 'z', [(0.0, 0.50), (0.165, 0.50), (0.165, 0.534), (0.161, 0.538), (JKR, 0.538), (JKR, 3.84),
                                                     (0.142, 3.848), (0.142, 3.90), (0.1365, 3.90), (0.1365, 3.95), (0.0825, 3.95)], n=40)
    with g.lvl(2):
        bolt_ring(g, (0.0, BY, 0.538), (0, 0, 1), 0.150, 12, 0.016, a0=0.13)
    # bileziğin ön yarısı altı dilim, aralarında anahtar oyukları (3,2 cm geniş, 5 cm derin; dibi ceketin üstünde)
    with g.lvl(1):
        hw = 0.016 / 0.142
        for k in range(6):
            a = math.radians(30.0 + 60.0 * k)
            lathe(g, (0.0, BY, 0.0), 'z', [(0.134, 3.899), (0.142, 3.899), (0.142, 3.943), (0.137, 3.949), (0.134, 3.949)], n=7, closed=True,
                  a0=a + hw, a1=a + math.radians(60.0) - hw)
    for s in (1, -1):
        boxr(g, s * 0.10, s * 0.232, 0.283, 0.305, 1.40, 2.20, STEEL_C, STEEL, bev=0.003)
        with g.lvl(1):
            prism(g, [(s * 0.11, 0.2835), (s * 0.165, 0.2835), (s * 0.122, 0.254)], 1.42, 2.18, 'xy', bev=0.002)
        with g.lvl(2):
            for zz in (1.46, 1.66, 1.86, 2.06):
                hexnut(g, (s * 0.20, 0.305, zz), (0, 1, 0), 0.014, washer=False)
    lathe(g, (0.0, BY, 0.0), 'z', [(0.0825, 3.95), (0.0815, 4.25), (0.0795, 4.70), (0.0765, 5.20), (0.0735, 5.65), (0.0718, 6.00),
                                   (0.0706, 6.41), (0.0738, 6.432), (0.0742, 6.488), (0.0700, 6.4985), (0.0446, TIP[2])], n=32)
    lathe(g, (0.0, BY, 0.0), 'z', [(0.0446, TIP[2]), (0.0440, TIP[2] - 0.006), (0.0440, 6.20), (0.0, 6.20)], HOLE_C, BLACK, n=24)


# ================================================================ dengeleyiciler (la/lb)
def compensators(g):
    """Dengeleyiciler (TTT36): yan levhaların iç dibinde iki büyük yaylı silindir; önde gövdedeki çatala muylulu (la), arkada
    beşiğin alt kulağına gözlü yuva ve halatla bağlı (lb; TTT36'nın '11 telli halatları' tek kalın tel halat olarak), halat
    silindirin arka salmastrasından içeri girer."""
    for s in (1, -1):
        A = Vector((s * CA[0], CA[1], CA[2]))
        B = Vector((s * CA[0], TY + CB[0], TZ + CB[1]))
        la, lb = g.link(tuple(A), tuple(B))
        u = (B - A).normalized()
        with g.part(la):
            lathe(g, tuple(A), 'x', [(0.023, -0.085), (0.05, -0.085), (0.05, 0.085), (0.023, 0.085)], n=24, closed=True)
            lathe_seg(g, A + u * 0.03, A + u * 0.10, [(0.042, 0.0), (0.042, 1.0)], n=16)
            nipple(g, tuple(A + Vector((0, 0.05, 0))), (0, 1, 0))
            M, _ = look(A + u * 0.07, A + u * 1.66)
            with g.at(M):
                lathe(g, (0, 0, 0), 'z', [(0.0, 0.0), (0.05, 0.0), (0.07, 0.006), (CR - 0.002, 0.02), (CR, 0.03), (CR, 1.50), (0.074, 1.52),
                                          (0.066, 1.53), (0.050, 1.53), (0.050, 1.585), (0.030, 1.59), (0.019, 1.59)], n=28)
                for t in (0.20, 0.80, 1.35):
                    lathe(g, (0, 0, 0), 'z', [(CR - 0.001, t - 0.022), (CR + 0.004, t - 0.018), (CR + 0.004, t + 0.018), (CR - 0.001, t + 0.022)],
                          n=28, closed=True)
                with g.lvl(2):
                    for t in (0.20, 0.80, 1.35):
                        hexnut(g, (0.0, CR + 0.004, t), (0, 1, 0), 0.014, washer=False)
                    bolt_ring(g, (0, 0, 1.53), (0, 0, 1), 0.058, 6, 0.010, a0=0.3)
                with g.lvl(1):
                    hexnut(g, (0.0, CR - 0.002, 0.12), (0, 1, 0), 0.024, col=STEEL_C, cls=STEEL, lvl=1)
        with g.part(lb):
            lathe(g, tuple(B), 'x', [(0.023, -0.05), (0.034, -0.05), (0.034, 0.05), (0.023, 0.05)], STEEL_C, STEEL, n=16, closed=True)
            lathe_seg(g, B, B - u * 0.13, [(0.030, 0.0), (0.030, 0.45), (0.024, 0.85), (0.018, 1.0)], STEEL_C, STEEL, n=14)
            with g.lvl(1):
                lathe_seg(g, B - u * 0.146, B - u * 0.154, [(0.0195, 0.0), (0.0195, 1.0)], STEEL_C, STEEL, n=12)
            cylp(g, B - u * 0.12, B - u * 1.00, 0.016, STEEL_C, STEEL, n=10, pat=P_THREAD)


# ================================================================ kurulum
def build(g):
    H.TRI.clear()
    H.COUNT.clear()
    H.FITS.clear()
    for L_ in (WEARS, SEATS, PADS, PICKETS, SPENT, FAST):
        L_.clear()
    GEO['g'] = g
    with g.part('base'):
        for fn in (legs, diamond, turntable, ammo, data_cable):
            counted(g, fn)
    with g.part('yaw'):
        for fn in (body, shield, traverse_station, elevation_station, fuze_setter, junction, elev_pinion):
            counted(g, fn)
    with g.part('pitch'):
        for fn in (trunnion_brackets, trough, buffer_, front_bearing, recuperator, small_shield, elev_arc, reader_arms):
            counted(g, fn)
    with g.part('recoil'):
        for fn in (breech, top_gear, barrel):
            counted(g, fn)
    counted(g, compensators)
    print('DOKUM ' + ' '.join(f'{n}={t}' for n, t in sorted(H.TRI, key=lambda x: -x[1])))
    print('SAY ' + ' '.join(f'{k}={v}' for k, v in sorted(H.COUNT.items())))


# ================================================================ boya kancası
def contact_under(P, hid, ext=None):
    """Gizli dokulardan başka bir parçanın altında ya da içinde kalanlar: normal boyunca atılan ışın bir yüze arkasından çarpıyor
    (dokunun üstünde altı açık levha ya da içine girdiği katı) ya da 6 mm içinde bir yüzün önüne çarpıp o parçanın içinden çıkıyor
    (üstünde aralıklı kapak; yalnız hid'de). ext: ayrıca yalnız arka yüz kuralıyla denenen dokular (hid'in dışında). Orta ve uzak kopyada üstteki parça seyrelince ya da silinince bu yüzler açığa çıkar; unhide_ao onları
    yarı gizli komşularından koyu dolduruyordu (ilk pişirmede uzak görünüşte kara kol üstleri: 14 mm başlık levhası çökünce kirişin
    üstü; orta görünüşte tapa makinesinin kapağı yerinde kara benekler: kapak tek levhaya inince altındaki kutu yüzü). aa105'in
    contact_under'ından: orada yalnız düzey ≥ 1 parçalar, burada her parça (düzey 0 başlık levhaları da uzakta çöküyor). Oyuktaki
    gizli doku (namlu içi, kutu ağızları) ve 6 mm'den geniş yarıklar ışınla karşı duvarın ön yüzüne daha uzakta çarpar: dokunulmaz
    (3 cm denendi: parçaların arasındaki dar yarıklar yakın görünüşte açılıyordu). Döner: maske, her doku için (satır sırasıyla)
    ışının örten parçadan çıktığı nokta ve yönü, örten yüzün düzeyi."""
    from mathutils.bvhtree import BVHTree
    g = GEO.get('g')
    ext = np.zeros_like(hid) if ext is None else (ext & ~hid)
    cand = hid | ext
    if g is None or not cand.any():
        return np.zeros_like(hid), [], np.zeros(0, np.int8)
    bvh = BVHTree.FromPolygons([tuple(v) for v in g.V], [tuple(f) for f in g.F])
    FL = g.flvl
    idx = np.nonzero(cand)
    cols = [np.asarray(a)[idx].tolist() for a in (P.x, P.y, P.z, P.nx, P.ny, P.nz)]
    gap_ok = hid[idx].tolist()
    out = np.zeros(len(cols[0]), bool)
    hits, lvls = [], []
    for i, (a, b, c, d, e, f) in enumerate(zip(*cols)):
        n = Vector((d, e, f))
        if n.length < 0.5:
            continue
        n.normalize()
        loc, nrm, fi, dist = bvh.ray_cast(Vector((a, b, c)) + n * 0.0005, n, 0.5)
        if fi is None:
            continue
        if nrm.dot(n) <= 0.0:
            if not gap_ok[i] or dist > 0.006:   # 6 mm'den geniş aralık gerçek yarıktır, ağzından görünür: koyu kalsın
                continue
            loc, nrm, fi, _d = bvh.ray_cast(loc + n * 0.0005, n, 0.5)
            if fi is None or nrm.dot(n) <= 0.0:
                continue
        out[i] = True
        hits.append((loc.x, loc.y, loc.z, n.x, n.y, n.z))
        lvls.append(FL[fi])
    m = np.zeros_like(hid)
    m[idx] = out
    return m, hits, np.asarray(lvls, np.int8)


def cover_values(P, und, hits, vis):
    """Örten parçanın dış yüzündeki ortam gölgesi (aa105'ten): ışının çıktığı noktaya en yakın açık doku (normali aynı yöne bakan,
    2 cm içinde); yüz, üstündeki parça nasıl göründüyse öyle görünür. Bulunamazsa 0,80 / 0,92."""
    from mathutils.kdtree import KDTree
    iu = np.flatnonzero(und)
    ao = np.full(len(iu), 0.80, np.float32)
    aos = np.full(len(iu), 0.92, np.float32)
    if not len(iu):
        return iu, ao, aos, 0
    iv = np.flatnonzero(vis)
    X, Y, Z = (np.asarray(a).ravel() for a in (P.x, P.y, P.z))
    NX, NY, NZ = (np.asarray(a).ravel() for a in (P.nx, P.ny, P.nz))
    kd = KDTree(len(iv))
    for k, co in enumerate(zip(X[iv].tolist(), Y[iv].tolist(), Z[iv].tolist())):
        kd.insert(co, k)
    kd.balance()
    AOf, AOSf = np.asarray(P.AO).ravel(), np.asarray(P.AOS).ravel()
    found = 0
    for t, (hx, hy, hz, dx, dy, dz) in enumerate(hits):
        for (co, k, dist) in kd.find_n((hx, hy, hz), 8):
            if dist > 0.02:
                break
            j = iv[k]
            if NX[j] * dx + NY[j] * dy + NZ[j] * dz > 0.5:
                ao[t], aos[t] = AOf[j], AOSf[j]
                found += 1
                break
    return iu, ao, aos, found


def _sh(a, dy, dx):
    """a'yı (dy, dx) kaydırır: b[i, j] = a[i − dy, j − dx], dışı sıfır."""
    b = np.zeros_like(a)
    H, W = a.shape
    y0, y1, x0, x1 = max(dy, 0), H + min(dy, 0), max(dx, 0), W + min(dx, 0)
    b[y0:y1, x0:x1] = a[y0 - dy:y1 - dy, x0 - dx:x1 - dx]
    return b


def rim_fill(und, cov, A, S):
    """Örtülü dokunun açıktaki (örtülmemiş) dokuya UV'deki uzaklığına göre dolgu payı ve kenar değeri: ilk iki halka 0 (değeri en
    yakın açık dokulardan taşınır, UV dolgusu gibi), üçüncü 0,5, ötesi 1. Birleşim çizgisindeki örtülü doku örten parçanın dış
    yüzünden açık değer alınca çift doğrusal süzgeç onu bir doku (~9 mm) öteye, görünen kuytuya taşıyordu: yakın görünüşte birleşim
    çizgileri aydınlanıyordu (tapa makinesinin bağlantı levhasıyla pahı arasındaki oluk). Halkaya eski değer bırakılınca da uzak
    görünüşte kara çizgi kalıyordu (kol kirişinin üstünde AO 0). Yalnız düzey 0 parçanın örttüğü dokuda kullanılır: düzey ≥ 1 parça
    (kapak, somun) orta ya da uzak kopyada silinir, altı bütünüyle görünür; orada halka koyu çerçeve ve benek bırakıyordu. Komşuluk
    yalnız kapsanan dokularda yürür (adalar arası boşluktan geçmez). Döner: pay, halka AO'su, halka AOS'si."""
    vis = cov & ~und
    reach = vis.copy()
    w = np.ones(und.shape, np.float32)
    va = np.where(vis, A, 0.0).astype(np.float32)
    vs = np.where(vis, S, 0.0).astype(np.float32)
    for wr in (0.0, 0.0, 0.5):
        cnt = np.zeros(und.shape, np.float32)
        sa = np.zeros_like(cnt)
        ss = np.zeros_like(cnt)
        rf = reach.astype(np.float32)
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1), (1, -1), (-1, 1)):
            r = _sh(rf, dy, dx)
            cnt += r
            sa += _sh(va, dy, dx) * r
            ss += _sh(vs, dy, dx) * r
        new = (cnt > 0) & ~reach & cov
        va[new] = sa[new] / cnt[new]
        vs[new] = ss[new] / cnt[new]
        w[new & und] = wr
        reach |= new
    return w, va, vs


def flatten_hidden(P, und):
    """Koşucunun kenar haritası (Bevel) başka parçaya değen gizli yüzde yatık normal ve kenar değeri verir; açığa çıkınca boya
    atığı ve dalgalı ışık olmasın diye düzlenir (aa105'ten). Kanca bu iki diziyi almıyor: koşucunun kendi değişkenleri (betik
    __main__ olarak çalışır) yalnız P.AO aynı dizi olduğunda düzeltilir. Döner: düzeltilen dizi sayısı."""
    mm = sys.modules.get('__main__')
    if mm is None or getattr(mm, 'AO', None) is not P.AO:
        return 0
    done = 0
    E = getattr(mm, 'edge', None)
    if isinstance(E, np.ndarray) and E.shape == und.shape:
        E[und] = 0.0
        done += 1
    NT = getattr(mm, 'NT', None)
    if isinstance(NT, np.ndarray) and NT.shape[:2] == und.shape and NT.shape[-1] == 3:
        NT[und] = np.array([0.0, 0.0, 1.0], NT.dtype)
        done += 1
    return done


def paint(P):
    """Topun kendi geçişleri (koşucunun genel eskitmesinden önce): örtülü gizli yüzler açık yüz gibi, parça tonları, namlunun ısınan
    ön kısmı, yağmur izleri, namlu ağzı, kama yüzü ve boş kovanların isi, el ve ayak aşınması, parlamış çelik (kama, kızaklar,
    dişliler), basılan yerler, tablalarda ve kazıklarda toprak ve çamur, kumlu toz, kuytuda kir, pas, gres ve yağ."""
    # Örtülü yüz adayları: unhide_ao'nun gizli dokuları (AO < 0,12, AOS < 0,06) ve uzak ortam gölgesi neredeyse sıfır olanlar
    # (AO < 0,03): altı açık başlık levhasının altında AO 0 iken yakın gölge (AOS, 4 cm) 0,09–0,13 çıkıyor, yatık ışınlar levhanın
    # içinden 4 cm'den uzağa gidiyor (yan kolların kiriş üstü; uzak görünüşte kara kaldılar). Örten yüz düzey 0'daysa birleşim
    # çizgisinin iki doku içi açık komşusunun değerini alır (rim_fill; doku ~9 mm, çift doğrusal süzme dolguyu kıvrıma taşıyordu);
    # düzey 1–2 parçanın izi tam dolar (orta ve uzak görünüşte o parça silinir, altı açığa çıkar).
    # Denenenler (yakın görünüşte aydınlanan piksel / ortada yeni kararan / uzakta yeni kararan, görüntü başına):
    #   yalnız sıkı küme 100–300 / 40–760 / 8–22 bin;  AO < 0,12 1–3,3 bin / – / 0,6–3,5 bin;  ikisi, 6 mm 0,3–0,9 bin / 8–67 / 1,4–4,2 bin;
    #   ek küme yalnız yukarı bakan, arka yüz kuralı 0,2–0,5 bin / 31–104 / 1,7–6 bin;  halka her yerde 30–280 / 220–520 / 2,2–7 bin;
    #   halka yalnız düzey 0 altında, eski değerle 110–370 / 15–130 / 2,1–6,1 bin;  aynısı komşu değeri taşınarak (seçilen)
    #   130–400 / 10–120 / 2,1–5,6 bin.  Kalan yakın izler kızak kenarlarında birer doku inceliğinde çizgi.
    cov0 = np.asarray(P.cover, bool)
    hid0 = cov0 & (((P.AO < 0.12) & (P.AOS < 0.06)) | (P.AO < 0.03))
    print('GIZLI doku (AO dolduruldu)', unhide_ao(P))
    und, hits, lv = contact_under(P, hid0)
    iu, ao_, aos_, found = cover_values(P, und, hits, cov0 & ~hid0)
    rw, ra, rs = rim_fill(und, cov0, np.asarray(P.AO), np.asarray(P.AOS))
    wr = np.where(lv == 0, rw.ravel()[iu], 1.0).astype(np.float32)
    a0, s0 = ra.ravel()[iu], rs.ravel()[iu]           # halkada (pay < 1) en yakın açık dokunun değeri
    np.put(P.AO, iu, a0 + (ao_ - a0) * wr)
    np.put(P.AOS, iu, s0 + (aos_ - s0) * wr)
    flat = np.zeros(und.size, bool)
    flat[iu[wr > 0]] = True
    print('ORTULU doku', len(iu), 'dis yuzden', found, 'duzey 0 altinda', int((lv == 0).sum()), 'kenar halkasi',
          int((wr < 1).sum()), 'kenar/normal dizi', flatten_hidden(P, flat.reshape(und.shape)))
    Q = Pnt(P)
    x, y, z, ny = Q.x, Q.y, Q.z, Q.ny
    cov = Q.cover
    nzi = np.nonzero
    base, yaw = Q.part('base'), Q.part('yaw')
    pit, rec = Q.part('pitch'), Q.part('recoil')
    gun = pit | rec
    lnk = Q.part('la0', 'lb0', 'la1', 'lb1')
    pnt, blk, stl, brs = Q.cls == PAINT, Q.cls == BLACK, Q.cls == STEEL, (Q.cls == BRASS) | (Q.cls == COPPER)
    boya = Q.mark(BOYA) & pnt
    can = Q.mark(CAN) & pnt
    rnd = (Q.mark(BLKP) | Q.mark(WHT)) & pnt & base

    # 1) Parça tonları: geri tepen kısım fabrika boyası (biraz koyu, satine); platform sahada rötuşlu (soluk, sıcak); kalkanın
    #    güneşe bakan ön yüzü solmuş; namlunun ısınan ön kısmında boya kızarmış
    jj = nzi(boya & rec)[0]
    Q.C[jj] *= 0.95
    Q.GL[jj] += 0.04
    jj = nzi(boya & base)[0]
    Q.C[jj] *= np.array((0.97, 0.965, 0.95), np.float32)[None]
    jj = nzi(boya & yaw & (Q.nz > 0.85))[0]
    if len(jj):
        Q.C[jj] *= (1.03 + 0.04 * Q.nz_(jj, 4.0, (2.0, 1.0, 6.0), 2))[:, None]
    jj = nzi(boya & rec & (z > TZ + 3.96))[0]
    if len(jj):
        n1 = Q.nz_(jj, 9.0, (2.0, 7.0, 1.0), 3)
        a = ss(TZ + 4.15, TZ + 6.3, z[jj]) * (0.14 + 0.32 * n1)
        Q.mixc(jj, Q.lin(0x4A3F33), a)
        Q.GL[jj] -= (0.12 * a).astype(np.float32)
    # yağmur ve kir akıntısı: dik boyalı yüzlerde düşey izler
    jj = nzi(cov & boya & (np.abs(ny) < 0.3) & (yaw | gun | lnk))[0]
    if len(jj):
        st = np.asarray(P.fbm(x[jj] * 38.0 + 3.0, y[jj] * 2.2, z[jj] * 38.0 + 1.0, 3), np.float32)
        Q.mixc(jj, Q.lin(GRIME_C), np.clip((st - 0.56) / 0.2, 0, 1) * 0.16)

    # 2) İs: namlu ağzı (ağız freni yok: ağızda ve ilk 30–60 cm'de), kama yüzü, boş kovanların ağzı
    gi = nzi(gun)[0]
    tip = (TIP[0] + PITCH[0], TIP[1] + PITCH[1], TIP[2] + PITCH[2])
    Q.muzzle_soot(gi, tip, (0, 0, 1), L=1.0, r0=0.076, spread=0.30, k=1.0)

    def blot(ii, c, r, col, kk, f=30.0, seed=0.0):
        d = Q.dist(ii, c)
        m = d < r
        j2 = ii[m]
        if len(j2):
            n = Q.nz_(j2, f, (seed + 1.0, 2.0, 5.0), 2)
            Q.mixc(j2, Q.lin(col), np.clip((1 - d[m] / r) ** 1.2 * (0.5 + 0.7 * n) * kk, 0, 0.9))
            Q.GL[j2] -= 0.1
    blot(nzi(rec & cov & (z < TZ + 0.01))[0], (0.0, TY + BY, TZ - 0.05), 0.24, SOOT_C, 0.5, seed=1.0)
    bi = nzi(base & cov & brs)[0]
    for (sx, sz, yw) in SPENT:
        blot(bi, (sx + 0.85 * math.sin(yw), 0.051, sz + 0.85 * math.cos(yw)), 0.06, SOOT_C, 0.75, f=60.0, seed=sx)

    # 3) El ve ayak aşınması: el çarkı jantları, kollar, tutamaklar, oturaklar
    pi = nzi(cov & (pnt | blk) & ~rnd)[0]
    bk = nzi(cov & blk)[0]

    def shine(c, r, kk=1.0):
        d = Q.dist(bk, c)
        m = d < r
        j2 = bk[m]
        a = (1 - d[m] / r) * kk
        Q.C[j2] *= (1 + 0.3 * a)[:, None]
        Q.GL[j2] += (0.2 * a).astype(np.float32)
    for i, w in enumerate(WEARS):
        if w[0] == 'ring':
            _, c, ax, R = w
            Q.ringwear(pi, c, ax, R, 0.035, k=1.1, seed=float(i))
            shine(c, R + 0.06, 0.6)
        elif w[0] == 'spot':
            _, c, r, k = w
            Q.handwear(pi, c, r, k=k, seed=float(i))
            shine(c, r * 1.3, 0.8)
        else:
            _, p0, p1, r, k = w
            Q.linewear(pi, p0, p1, r, k=k, seed=float(i))
    for i, (c, _yw) in enumerate(SEATS):
        Q.handwear(pi, (c[0], c[1] + 0.03, c[2]), 0.16, k=0.9, seed=30.0 + i)

    # 4) Parlamış çelik: kama yüzü ve kolu, ceketin kızakları, raylar, muylu pimleri, dişliler
    def pol(m, a):
        j2 = nzi(m & cov)[0]
        if len(j2):
            Q.polish(j2, np.full(len(j2), a, np.float32))
    pol(rec & stl & (z < TZ + 0.14), 0.55)
    pol(rec & stl & (np.abs(x) > 0.095) & (y > TY + 0.28) & (y < TY + 0.31), 0.6)
    pol(pit & stl & (np.abs(x) > 0.199) & (np.abs(x) < 0.241) & (y > TY + 0.235) & (y < TY + 0.272), 0.35)
    r_b = np.hypot(x, z)
    pol(base & stl & (r_b > 0.795) & (r_b < 0.84) & (y > 0.285) & (y < 0.336), 0.45)
    r_a = np.hypot(y - TY, z - TZ)
    pol(pit & stl & (r_a > 0.526) & (r_a < 0.553) & (np.abs(x) < 0.046), 0.6)
    pol(yaw & stl & (np.hypot(y - 0.62, z + 0.914) < 0.06) & (np.abs(x) < 0.046), 0.6)
    pol(yaw & stl & (np.hypot(x + 0.30, z - 0.830) < 0.052) & (y > 0.29) & (y < 0.336), 0.6)

    # 5) Basılan yerler: baklava sacı, kolların kökü, gövdenin taban levhası
    top = cov & (ny > 0.8)
    dk = top & base & pnt & (np.abs(x) / DX + np.abs(z) / DZ < 1.02) & (y > 0.24) & (y < 0.27)
    Q.walkway(nzi(dk)[0], k=0.9, seed=1.0)
    Q.walkway(nzi(top & base & pnt & ~dk & (y > 0.20) & (y < 0.27) & (r_b < 2.3))[0], k=0.7, seed=2.0)
    Q.walkway(nzi(top & yaw & pnt & (np.abs(x) < XI) & (np.abs(y - YB) < 0.004))[0], k=0.45, seed=3.0)

    # 6) Toprak ve çamur: tesviye tablaları, kazıklar, kol uçları, yere değen her şeyin dibi
    bb = nzi(base & cov & ~brs & ~can & ~rnd)[0]
    xb_, yb_, zb_ = x[bb], y[bb], z[bb]
    n1 = Q.nz_(bb, 7.0, (2.0, 9.0, 4.0), 3)
    amt = ss(0.12, 0.05, yb_) * (0.35 + 0.6 * n1)
    for (px_, pz_) in PADS:
        r = np.hypot(xb_ - px_, zb_ - pz_)
        amt = np.maximum(amt, np.clip(1 - r / 0.45, 0, 1) ** 0.5 * ss(0.14, 0.0, yb_) * (0.55 + 0.75 * n1))
    for (kx, kz) in PICKETS:
        r = np.hypot(xb_ - kx, zb_ - kz)
        amt = np.maximum(amt, np.clip(1 - r / 0.16, 0, 1) * ss(0.12, 0.0, yb_) * (0.6 + 0.6 * n1))
    ends = (np.hypot(xb_, zb_) > 2.2) & (yb_ < 0.25)
    amt = np.where(ends, np.maximum(amt, ss(0.25, 0.08, yb_) * (0.4 + 0.6 * n1)), amt)
    m = amt > 0.05
    Q.mud(bb[m], amt[m].astype(np.float32), cake=0.62, film=0.14, earth=0.34)
    jj = nzi(base & cov & (can | rnd))[0]
    if len(jj):
        Q.mud(jj, (ss(0.06, 0.0, y[jj]) * (0.2 + 0.4 * Q.nz_(jj, 8.0, (1.0, 3.0, 5.0), 2))).astype(np.float32), cake=0.95, film=0.12)

    # 7) Toz (kumlu, açık): platformda kalın, gövdenin altında orta, beşikte ve namluda yalnız yatay yüzlerde ince
    Q.dust(nzi(base & cov & ~brs)[0], DUST, k=0.35, top=0.45)
    Q.dust(nzi(base & cov & brs)[0], DUST, k=0.15, top=0.2)
    Q.dust(nzi(yaw & cov & (y < 1.0))[0], DUST, k=0.24, top=1.0)
    Q.dust(nzi((gun | lnk) & cov)[0], DUST, k=0.13, top=1.6)

    # 8) Kuytuda kir: gövdenin dibi (dengeleyicilerin yanı), oluğun içi
    Q.grime(nzi(yaw & cov & (y < 0.75) & (np.abs(x) < XI))[0], k=0.5, seed=2.0)
    Q.grime(nzi(pit & cov & (np.abs(x) < 0.201) & (y < TY + 0.245) & (y > TY - 0.145) & (z > TZ + 0.17) & (z < TZ + 2.63))[0], k=0.4,
            seed=4.0)
    Q.grime(nzi(lnk & cov)[0], k=0.3, seed=6.0)

    # 9) Pas: platformda (ıslak toprağa yakın) kuytu ve kenarlarda; her yerde cıvata dibinde küçük benekler
    Q.rust(nzi(base & cov & (pnt | stl) & ~can & ~rnd)[0], k=0.55, f=24.0, seed=1.0, thr=0.6)
    Q.rust(nzi(cov & (pnt | stl) & ~base)[0], k=0.30, f=40.0, seed=5.0, thr=0.68)

    # 9b) Somun ve perçin: dibinde koyu kir halkası (yüzeyle arasındaki aralığa dolan yağlı toz), başında pas (aşağı yukarı
    #     yarısı temiz; çıplak çelikte ve platformda daha çok), dik yüzdekilerin bir kısmında altına kısa pas akıntısı.
    #     Komşu dokular 5 cm'lik hücre ızgarasından bulunur (her eleman için bütün dokuyu taramamak için).
    ci = nzi(cov)[0]
    CELL = 0.05
    hk = np.array((73856093, 19349663, 83492791), np.int64)

    def keyof(ix, iy, iz):
        return (ix * hk[0]) ^ (iy * hk[1]) ^ (iz * hk[2])
    key = keyof(np.floor(x[ci] / CELL).astype(np.int64), np.floor(y[ci] / CELL).astype(np.int64),
                np.floor(z[ci] / CELL).astype(np.int64))
    order = np.argsort(key, kind='stable')
    ks, cs = key[order], ci[order]

    def around(c, r):
        c0 = np.floor((c - r) / CELL).astype(np.int64)
        c1 = np.floor((c + r) / CELL).astype(np.int64)
        got = []
        for ix in range(int(c0[0]), int(c1[0]) + 1):
            for iy in range(int(c0[1]), int(c1[1]) + 1):
                for iz in range(int(c0[2]), int(c1[2]) + 1):
                    k = keyof(np.int64(ix), np.int64(iy), np.int64(iz))
                    lo, hi = np.searchsorted(ks, k, 'left'), np.searchsorted(ks, k, 'right')
                    if hi > lo:
                        got.append(cs[lo:hi])
        return np.unique(np.concatenate(got)) if got else np.zeros(0, np.int64)
    rng_ = random.Random(41)
    up_ = np.array((0.0, 1.0, 0.0), np.float32)
    nf = [0, 0, 0]
    ters = []
    for (c, n, R, hgt, kind, steel) in FAST:
        c, n = np.asarray(c, np.float32), np.asarray(n, np.float32)
        u = rng_.random()
        low = c[1] < 0.35
        ii = around(c, R * 2.0 + 0.10)
        if not len(ii):
            continue
        px, py, pz = x[ii] - c[0], y[ii] - c[1], z[ii] - c[2]
        ax_ = px * n[0] + py * n[1] + pz * n[2]
        rx, ry, rz = px - ax_ * n[0], py - ax_ * n[1], pz - ax_ * n[2]
        rho = np.sqrt(rx * rx + ry * ry + rz * rz)
        # yalnız elemanın oturduğu yüzde (yüz normali eleman yönüne yakın): ince sacın öbür yüzüne taşmasın
        fac = Q.nx[ii] * n[0] + Q.ny[ii] * n[1] + Q.nz[ii] * n[2]
        ring = (np.abs(ax_) < 0.006) & (rho > R * 0.92) & (rho < R * 2.0)
        nr = int(ring.sum())
        if nr and (fac[ring] < 0).sum() > nr // 2:
            ters.append(tuple(round(float(v), 3) for v in c))
        m = ring & (fac > 0.6)
        j = ii[m]
        if len(j):
            a = (np.clip(1 - (rho[m] - R * 0.92) / (R * 1.08), 0, 1) ** 1.4 * (0.22 if kind else 0.36)
                 * (0.7 + 0.6 * Q.nz_(j, 90.0, (u * 9.0, 1.0, 3.0), 2)))
            Q.mixc(j, Q.lin(GRIME_C), a)
            Q.GL[j] -= (0.08 * a).astype(np.float32)
        amt = float(np.clip((u - (0.30 if (steel or low) else 0.50)) / 0.5, 0, 1)) * (1.25 if steel else 1.0) * (1.3 if low else 1.0)
        if amt <= 0:
            continue
        m = (ax_ > hgt * 0.08) & (ax_ < hgt * 1.15) & (rho < R * 1.02)
        j = ii[m]
        if len(j):
            edge = np.clip(rho[m] / R, 0, 1) ** 2
            a = amt * (0.25 + 0.6 * edge) * (0.5 + 0.7 * Q.nz_(j, 120.0, (u * 7.0, 4.0, 1.0), 2))
            Q.mixc(j, Q.lin(RUST)[None] * (0.8 + 0.4 * Q.hi[j])[:, None], np.clip(a, 0, 0.85))
            Q.GL[j] -= (0.2 * a).astype(np.float32)
            nf[kind] += 1
        if abs(float(n[1])) < 0.5 and amt > 0.35:
            L = 0.03 + 0.06 * amt
            sd = np.cross(n, up_)
            sd = sd / max(float(np.linalg.norm(sd)), 1e-6)
            lat = px * sd[0] + py * sd[1] + pz * sd[2]
            dn = -py
            wl = R * (0.45 + 0.35 * np.clip(dn / L, 0, 1))
            m = (np.abs(ax_) < 0.006) & (fac > 0.6) & (dn > R * 0.4) & (dn < L) & (np.abs(lat) < wl)
            j = ii[m]
            if len(j):
                a = amt * 0.32 * (1 - dn[m] / L) ** 1.3 * np.clip(1 - np.abs(lat[m]) / wl[m], 0, 1) ** 0.7
                Q.mixc(j, Q.lin(RUST), a)
                nf[2] += 1
    print('BOYA bağlantı elemanı', len(FAST), 'paslı somun', nf[0], 'paslı perçin', nf[1], 'akıntı', nf[2])
    print('BOYA ters yüzlü eleman', len(ters), ters[:40])

    # 10) Gres ve yağ: nipeller, kızak rayları, piston kolları, kama, muylular, yatak halkası, pinyonlar, yay dişleri, tesviye vidaları
    oi = nzi(cov)[0]

    def oil_at(c, r, k=0.8, run=0.05, seed=0.0):
        d = Q.dist(oi, c)
        m2 = d < r * 2.6
        Q.oil(oi[m2], c, r, k=k, run=run, seed=seed)
    for (c, _n) in H.FITS:
        oil_at(c, 0.035, 1.0, 0.05, c[0] * 7 + c[2] * 3)
    for s in (1, -1):
        for zz in np.arange(TZ + RAIL0 + 0.05, TZ + RAIL1, 0.15):
            oil_at((s * 0.22, TY + 0.275, float(zz)), 0.06, 0.6, 0.0, float(zz) * 5 + s)
    for zz in (TZ + 0.40, TZ + 0.55):
        oil_at((0.0, TY + RCY, zz), 0.07, 0.7, 0.04, zz)
    oil_at((0.0, TY + BFY, TZ + 0.50), 0.07, 0.7, 0.05, 2.0)
    oil_at((-0.20, TY + 0.20, TZ - 0.04), 0.08, 0.8, 0.06, 3.0)
    oil_at((-0.16, TY + 0.36, TZ - 0.05), 0.04, 0.7, 0.03, 4.0)
    for s in (1, -1):
        oil_at((s * 0.45, TY, TZ), 0.06, 0.7, 0.05, 5.0 + s)
        oil_at((s * CA[0], CA[1], CA[2]), 0.06, 0.7, 0.05, 7.0 + s)
    for k in range(12):
        a = 2 * math.pi * k / 12
        oil_at((0.82 * math.cos(a), 0.31, 0.82 * math.sin(a)), 0.05, 0.6, 0.02, 9.0 + k)
    oil_at((0.0, 0.62, -0.914), 0.07, 0.9, 0.04, 30.0)
    oil_at((-0.30, 0.31, 0.830), 0.06, 0.9, 0.0, 31.0)
    for f in range(230, 321, 10):
        yy, zz = phi_at(0.54, float(f), TY, TZ)
        oil_at((0.0, yy, zz), 0.05, 0.6, 0.03, 32.0 + f)
    for (px_, pz_) in PADS:
        oil_at((px_, 0.30, pz_), 0.05, 0.6, 0.05, px_ * 3 + pz_)
    print('BOYA kanca: nipel', len(H.FITS), 'asinma', len(WEARS), 'oturak', len(SEATS), 'kovan', len(SPENT), 'tabla', len(PADS))
