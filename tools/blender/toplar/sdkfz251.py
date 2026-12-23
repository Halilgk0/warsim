# Sd.Kfz. 251/21 Ausf. D "Drilling" (1944): orta zırhlı yarım paletli, üçlü MG 151 uçaksavar kundağı (sdkfz251).
# Kurulan (2026-12-23): Ağustos 1944 tanıtım albümündeki erken araç (WH-1449853) olduğu gibi, üç MG 151/15'iyle (12.12.1944 notu:
# ilk 50 araç 15 mm, sonrakiler 20 mm, [PT] via [VALKA]; seri aracın yüksek köşeli kalkanı belgelenemedi): namlu MG 151/20'ninkinden
# 150 mm uzun, dış iki ağızda eğik kesik kısa ağızlık [PT] (yandan sivri r_02), kulaklı kelepçe. SDKFZ251_CAL=20 (ortam değişkeni)
# serinin MG 151/20'sini kurar (namlu 1.104 mm, kalkanın ~0,74 m önüne çıkar, üç ağız da düz, ucunda kısa kalın bilezik r_19, r_18,
# kelepçe yok); albüm gövdesi ve kalkanıyla bu bir karışımdır, hiçbir fotoğrafta görülmez. Alçak üç yüzlü erken kalkan (düz ön levha, üst kenarında
# ortanın solunda halka nişangâhın durduğu yarık r_11; paralel iki
# dik kanat r_08, r_10); savaş bölmesinin üstünde yükseltilmiş 10 mm zırh kutusu (yanlar, ön ve arka bağ levhası; ilk ~100 araç,
# r_11); dönen kısımda tabandaki çembere oturan uzun cephane kutuları: önde kayışlı kapaklı orta kutu (r_11), iki yanda dışı kapaklı,
# arkası sayaç delikli yan kutular (r_09, r_10); arkada böbrek sele ve solda kalça yastığı, beşiğin arkasında iki yana uzanan
# tutamaklar (r_10); yanlarda uç uca üç sandık; solda susturucu ve ayna; sağda kazma ve kürek. Ölçüler cikti/sdkfz251/plan.md'de (r_02 yan fotoğrafından: yatay
# 322 px/m, dikey 343 px/m; belgeli boy 5,80, en 2,10, palet 280 mm, adım 140 mm, ön lastik 190-18).
# Eksenler: x yan (+x aracın solu), y yukarı, z ileri; yer y=0; köken kundağın dönüş ekseni.
# Parçalar: base (gövde, yürüyüş takımı, iç, kundak ayağı), yaw (dönen tabla, sütun, kollar, iki boyunduruk, cephane kutuları,
# sele), pitch (beşik, üç MG gövdesi, kovan siperi, kalkan, dürbün, halka nişangâh, tutamaklar), recoil (namlular, ağızlıklar).
# Boya: Dunkelgelb (18.2.1943 emri) üstüne birliğin püskürttüğü yumuşak kenarlı Olivgrün ve Rotbraun bantlar (HM 181: birliklere
# macun verilir; araç 1944 sonbaharında sahada, Ağustos 1944 fotoğraflarında henüz düz); fabrika Hinterhalt benekleri yok (bu öncü
# araç 19.8.1944 emrinden önce); iç dışla aynı Dunkelgelb (albümde iç yüzler açık); Balkenkreuz yok (18.8.1944 emri: haç yalnız
# tank, zırhlı keşif aracı ve saldırı topunda kalır; hiçbir 251/21 fotoğrafında yok).
import math, os, sys
import bmesh
import numpy as np
from mathutils import Vector, Matrix
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from toplar_kit import *
import _dhalb as H

BOYA = 0xA89668        # RAL 7028 Dunkelgelb (oyunun paleti: structures.ts GUN_PAINT sdkfz251)
OLIV = 0x4C5636        # RAL 6003 Olivgrün (1944 tonu)
ROTB = 0x5C392A        # RAL 8017 Rotbraun
INT_C = 0x6D3D2B       # işaret: iç yüzler (boya kancası dışla aynı Dunkelgelb'e çevirir, aşağıda kirli; r_09, r_10, r_11)
FLOOR_C = 0x6A5A44     # savaş bölmesinin tahta tabanı (r_09, r_11: kundağın çevresinde tahtalar)
MG_C = 0x2F3235        # MG 151 gövdeleri ve namluları (fosfatlı, karartılmış çelik)
AMMO_C = 0x595C49      # yerdeki MG cephane kutuları (feldgrau)
PRIMER = 0x6B3A2B
WEAR = 1.05            # sahada yıpranmış (sonbahar 1944)
DUST = 0x9A8E74        # Orta Avrupa lös tozu
MUD = 0x4F4334
RUST = 0x6B3B1F
BEVEL = 0.006
SOOT = 0.32
LOD_TRIS = (24000, 4600)

CAL = int(os.environ.get('SDKFZ251_CAL', '15'))   # 15: MG 151/15 (kurulan: ilk 50 araç, albüm aracı). 20: MG 151/20 (51. araçtan sonraki seri; albüm gövdesiyle karışım), SDKFZ251_CAL=20 ile
PITCH = (0.0, 2.05, 0.42)
# Namlu ağızları (beşik yerel): silah boyu 1.766 mm (MG 151/20) / 1.916 mm (MG 151/15), tampon ucu yerel z −0,478'de
TIPS = ([(0.27, 0.13, 1.51), (0.0, 0.13, 1.44), (-0.27, 0.13, 1.51)] if CAL == 15 else
        [(0.27, 0.13, 1.29), (0.0, 0.13, 1.29), (-0.27, 0.13, 1.29)])
TIP = TIPS[1]
ELEV = (-5.0, 49.0)
RECOIL = (0.015, 0.015)

RUST_SRC = []          # (nokta, en, boy): altına pas akıntısı (menteşe, kilit, cıvata); dünya koordinatı
WEAR_SRC = []          # (nokta, yarıçap): el değen yerde aşınmış boya; dünya koordinatı
EXHAUST = (1.07, 0.685, 2.925)


def PW(p):
    """Beşik (pitch) yerel noktası → dünya (dinlenme duruşu)."""
    return (p[0] + PITCH[0], p[1] + PITCH[1], p[2] + PITCH[2])


# ---------------------------------------------------------------- gövde kesiti (sol yan; sağ x aynası)
TY, TX = 1.755, 0.70          # savaş bölmesinin üst kenarı
WY, WX = 1.35, 1.02           # bel çizgisi: üst ve alt yan levhanın birleşimi
BY, BX = 0.33, 0.44           # karın köşesi
FL = 0.50                     # iç taban
TH = 0.008                    # iç astarın levhadan uzaklığı (levha kalınlığı)
T25, T10 = math.tan(math.radians(25)), math.tan(math.radians(10))
R25 = math.radians(25)


def rz(y):
    """Arka levha (üstü geriye taşar, 25°)."""
    return -1.62 + (TY - y) * T25


def nzf(y):
    """Burun levhası (altı geride, 10°)."""
    return 4.10 - (1.21 - y) * T10


def xlo(y):
    return BX + (y - BY) * (WX - BX) / (WY - BY)


def xup(y):
    return WX - (y - WY) * (WX - TX) / (TY - WY)


N_UP = Vector((TY - WY, WX - TX, 0)).normalized()
N_LO = Vector((WY - BY, -(WX - BX), 0)).normalized()
N_RE = Vector((0, -math.sin(R25), -math.cos(R25)))
U_RE = Vector((0, math.cos(R25), -math.sin(R25)))     # arka levhada yukarı
N_NO = Vector((0, -math.sin(math.radians(10)), math.cos(math.radians(10))))
N_BT = Vector((0, 2.15, 0.33)).normalized()
N_CF = Vector((0, 0.09, 0.215)).normalized()
N_CH = Vector((0, -0.158, -0.22)).normalized()

# Motor bölmesi rayları (z, x, y): bel, karın, kaput üst kenarı
W_K = [(1.95, 1.02, 1.35), (2.47, 1.00, 1.33), (3.33, 0.70, 1.02), (4.061, 0.53, 0.99)]
L_K = [(1.95, 0.44, 0.33), (3.20, 0.44, 0.33), (3.40, 0.44, 0.56), (3.984, 0.42, 0.55)]
B_K = [(1.95, 0.87, 1.54), (4.10, 0.49, 1.21)]
ZS = [1.95, 2.47, 3.20, 3.33, 3.40, 3.70]
BINS = [(1.04, 0.33), (0.31, -0.38), (-0.39, -1.05)]
ZA = 3.68                     # ön dingil


def rail(K_, z):
    if z <= K_[0][0]:
        return (K_[0][1], K_[0][2], z)
    for a, b in zip(K_[:-1], K_[1:]):
        if z <= b[0] + 1e-9:
            t = (z - a[0]) / (b[0] - a[0])
            return (a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t, z)
    return (K_[-1][1], K_[-1][2], z)


def xhull(y, z):
    """Gövdenin alt yan yüzeyi (y yüksekliğinde, z'de; motor bölmesinde raylar arası)."""
    if z <= 1.95:
        return xlo(y)
    wx, wy, _ = rail(W_K, z)
    lx, ly, _ = rail(L_K, z)
    t = (y - ly) / max(1e-6, wy - ly)
    return lx + (wx - lx) * t


def X(s, p):
    return (s * p[0], p[1], p[2])


def XS(s, P):
    return [X(s, p) for p in P]


def XV(s, v):
    return Vector((s * v[0], v[1], v[2]))


def inset(P, n, d):
    return [tuple(Vector(p) - Vector(n) * d) for p in P]


def band(g, A, B, col=None, cls=PAINT, lvl=None, closed=True, want=None, pat=None):
    """İki eş nokta dizisi arasında şerit; want(p, n) yüzün bakacağı yön."""
    bm = bmesh.new()
    va = [bm.verts.new(tuple(p)) for p in A]
    vb = [bm.verts.new(tuple(p)) for p in B]
    n = len(A)
    for i in range(n if closed else n - 1):
        j = (i + 1) % n
        try:
            bm.faces.new((va[i], va[j], vb[j], vb[i]))
        except ValueError:
            pass
    if want:
        H._orient(bm, want)
    g.put(bm, col, cls, pat, lvl=lvl)


def plate3(g, M, outer, holes=(), t=0.01, col=None, back_col=None, lvl=None, back=True, edge=True, pat=None):
    """Yerel (u, v) çokgeni M ile: ön yüz w=0 (+w), arka yüz w=−t; ön, arka, kenar ve delik duvarları ayrı adalar."""
    def P(u, v, w):
        return tuple(M @ Vector((u, v, w)))
    n = (M.to_3x3() @ Vector((0, 0, 1))).normalized()
    H.poly(g, [P(u, v, 0) for (u, v) in outer], n, col, pat=pat, lvl=lvl, holes=[[P(u, v, 0) for (u, v) in h] for h in holes])
    if back:
        H.poly(g, [P(u, v, -t) for (u, v) in outer], -n, back_col if back_col is not None else col, lvl=lvl,
               holes=[[P(u, v, -t) for (u, v) in h] for h in holes])
    if edge:
        cu = sum(u for u, v in outer) / len(outer)
        cv = sum(v for u, v in outer) / len(outer)
        C0 = Vector(P(cu, cv, -t / 2))
        band(g, [P(u, v, 0) for (u, v) in outer], [P(u, v, -t) for (u, v) in outer], col, lvl=lvl, want=lambda p, nn: p - C0)
        for h in holes:
            hu = sum(u for u, v in h) / len(h)
            hv = sum(v for u, v in h) / len(h)
            Ch = Vector(P(hu, hv, -t / 2))
            band(g, [P(u, v, 0) for (u, v) in h], [P(u, v, -t) for (u, v) in h], col, lvl=lvl, want=lambda p, nn, Ch=Ch: Ch - p)


def sheet(g, pts, out, t=0.004, col=None, back_col=None, lvl=None, pat=None):
    """İnce sac (çamurluk): dış yüz pts, iç yüz t içeride, kenar şeridi (iki yüzü de görünür)."""
    H.slab(g, pts, out, t, col, PAINT, pat, lvl, inner_col=back_col)


def lidp(g, pts, out, t, col=None, lvl=None, pat=None):
    """Kapak ya da yama levha: dış yüz ve kenar şeridi; alt yüz gövdeye oturur, çizilmez (gizli yüz siyah pişer)."""
    n = Vector(out).normalized()
    P = [Vector(p) for p in pts]
    Q = [p - n * t for p in P]
    H.poly(g, P, n, col, PAINT, pat, lvl)
    cen = sum(P, Vector()) / len(P) - n * t / 2
    H.strip(g, P, Q, None, col, PAINT, None, lvl, closed=True, cen=cen)


def hole_disc(g, c, nrm, r, col, cls, seg=12, lvl=None):
    """Yönlü küçük daire (boru ağzının karanlığı, delik)."""
    up = (0, 1, 0) if abs(Vector(nrm).normalized().y) < 0.9 else (1, 0, 0)
    with g.at(basis(c, nrm, up)):
        H.disc(g, (0, 0, 0), 'z', r, col, cls, n=seg, lvl=lvl)


# ================================================================ gövde levhaları
def hull(g):
    for s in (1, -1):
        up = [(WX, WY, rz(WY)), (TX, TY, rz(TY)), (TX, TY, 1.86), (0.87, 1.54, 1.95), (WX, WY, 1.95)]
        lo = [(BX, BY, -0.90), (xlo(0.55), 0.55, rz(0.55)), (WX, WY, rz(WY)), (WX, WY, 1.95), (BX, BY, 1.95)]
        H.poly(g, XS(s, up), XV(s, N_UP))
        H.poly(g, XS(s, lo), XV(s, N_LO))
        # Motor bölmesi yanları: bel → karın rayı (alt), bel → kaput üst kenarı (üst)
        Wl = [rail(W_K, z) for z in ZS] + [rail(W_K, 4.061)]
        Ll = [rail(L_K, z) for z in ZS] + [rail(L_K, 3.984)]
        Bl = [rail(B_K, z) for z in ZS] + [rail(B_K, 4.10)]
        H.strip(g, XS(s, Wl), XS(s, Ll), out=(s, -0.25, 0))
        H.strip(g, XS(s, Wl), XS(s, Bl), out=(s, 0.6, 0))
        # İç astarlar (savaş bölmesi ve kabin, tabandan yukarı) ve üst kenarın kalınlığı (yükseltilmiş zırhın arkasında)
        lo_in = [(xlo(FL), FL, -1.022), (xlo(0.55), 0.55, rz(0.55)), (WX, WY, rz(WY)), (WX, WY, 1.95), (xlo(FL), FL, 1.95)]
        H.poly(g, XS(s, inset(lo_in, N_LO, TH)), -XV(s, N_LO), INT_C)
        H.poly(g, XS(s, inset(up, N_UP, TH)), -XV(s, N_UP), INT_C)
        e0 = [(TX, TY, rz(TY) + 0.004), (TX, TY, -0.65)]
        H.strip(g, XS(s, e0), XS(s, inset(e0, N_UP, TH)), out=(0, 1, 0))
        # Kaynak dikişleri: arka köşe, burun köşesi, kabin önü
        H.weld(g, XS(s, [(WX, WY, rz(WY)), (TX, TY, rz(TY))]), 0.007)
        H.weld(g, XS(s, [(xlo(0.55), 0.55, rz(0.55)), (WX, WY, rz(WY))]), 0.007)
        H.weld(g, XS(s, [(0.42, 0.55, nzf(0.55)), (0.53, 0.99, nzf(0.99)), (0.49, 1.21, nzf(1.21))]), 0.007)
        H.weld(g, XS(s, [(0.87, 1.54, 1.95), (TX, TY, 1.86)]), 0.006)
        # Bel çizgisi: gövdenin iki yarısını bağlayan cıvata sırası (savaş bölmesinde), motor bölmesinde kaynak
        H.nut_line(g, X(s, (WX + 0.004, WY, -1.36)), X(s, (WX + 0.004, WY, 1.90)), 14, (s, 0.05, 0), 0.022)
        H.weld(g, XS(s, Wl), 0.006)
    # Arka levha, iç astarı, pah ve üst kenar
    rp = [(xlo(0.55), 0.55, rz(0.55)), (WX, WY, rz(WY)), (TX, TY, rz(TY)), (-TX, TY, rz(TY)), (-WX, WY, rz(WY)), (-xlo(0.55), 0.55, rz(0.55))]
    H.poly(g, rp, N_RE)
    H.poly(g, inset(rp, N_RE, TH), -N_RE, INT_C)
    ch = [(xlo(0.55), 0.55, rz(0.55)), (-xlo(0.55), 0.55, rz(0.55)), (-BX, BY, -0.90), (BX, BY, -0.90)]
    H.poly(g, ch, N_CH)
    chi = [(xlo(FL), FL, -1.022), (-xlo(FL), FL, -1.022), (-xlo(0.55), 0.55, rz(0.55)), (xlo(0.55), 0.55, rz(0.55))]
    H.poly(g, inset(chi, N_CH, TH), -N_CH, INT_C)
    e1 = [(TX, TY, rz(TY)), (-TX, TY, rz(TY))]
    H.strip(g, e1, inset(e1, N_RE, TH), out=(0, 1, 0))
    H.weld(g, [(xlo(0.55), 0.55, rz(0.55)), (-xlo(0.55), 0.55, rz(0.55))], 0.007)
    # Karın: savaş bölmesinin altı, motorun altına basamak, motor altı
    H.poly(g, [(BX, BY, -0.90), (-BX, BY, -0.90), (-BX, BY, 3.20), (BX, BY, 3.20)], (0, -1, 0))
    H.poly(g, [(BX, BY, 3.20), (-BX, BY, 3.20), (-0.44, 0.56, 3.40), (0.44, 0.56, 3.40)], (0, -0.66, 0.75))
    H.poly(g, [(0.44, 0.56, 3.40), (-0.44, 0.56, 3.40), (-0.42, 0.55, 3.984), (0.42, 0.55, 3.984)], (0, -1, 0))
    # Burun levhası ve alt eteği
    nose = [(0.42, 0.55, nzf(0.55)), (0.53, 0.99, nzf(0.99)), (0.49, 1.21, nzf(1.21)), (-0.49, 1.21, nzf(1.21)), (-0.53, 0.99, nzf(0.99)),
            (-0.42, 0.55, nzf(0.55))]
    H.poly(g, nose, N_NO)
    sk = [(0.42, 0.55, 3.984), (-0.42, 0.55, 3.984), (-0.40, 0.45, 3.926), (0.40, 0.45, 3.926)]
    sheet(g, sk, (0, -0.502, 0.865), 0.012)
    # Kaput üstü ve kabin önü
    H.poly(g, [(0.87, 1.54, 1.95), (0.49, 1.21, 4.10), (-0.49, 1.21, 4.10), (-0.87, 1.54, 1.95)], N_BT)
    cf = [(0.87, 1.54, 1.95), (TX, TY, 1.86), (-TX, TY, 1.86), (-0.87, 1.54, 1.95)]
    H.poly(g, cf, N_CF)
    H.poly(g, inset(cf, N_CF, TH), -N_CF, INT_C)
    H.weld(g, [(0.87, 1.54, 1.95), (-0.87, 1.54, 1.95)], 0.006)
    # Kabin tavanı (sürücü ve komutan üstü)
    H.slab(g, [(0.712, TY + 0.012, 1.876), (-0.712, TY + 0.012, 1.876), (-0.712, TY + 0.012, 1.37), (0.712, TY + 0.012, 1.37)], (0, 1, 0), 0.012,
           inner_col=INT_C)
    H.nut_line(g, (0.66, TY + 0.012, 1.42), (0.66, TY + 0.012, 1.84), 4, (0, 1, 0), 0.02)
    H.nut_line(g, (-0.66, TY + 0.012, 1.42), (-0.66, TY + 0.012, 1.84), 4, (0, 1, 0), 0.02)
    # Yükseltilmiş zırh (ilk ~100 araç): yanlarda dik 10 mm levhalar, önde geriye yatık levha
    for s in (1, -1):
        rp_ = [(0.705, TY, 1.37), (0.705, TY, -0.65), (0.705, 2.01, -0.65), (0.705, 2.01, 1.25)]
        H.slab(g, XS(s, rp_), (s, 0, 0), 0.010, inner_col=INT_C)
        with g.lvl(1):
            # İçte alt kenarda köşebent (levhayı gövdenin üst kenarına bağlar), dışta cıvata başları
            lidp(g, XS(s, [(0.687, TY + 0.06, 1.30), (0.687, TY + 0.06, -0.62), (0.687, TY + 0.003, -0.62), (0.687, TY + 0.003, 1.30)]),
                 (-s, 0, 0), 0.008, col=INT_C)
        H.nut_line(g, X(s, (0.705, TY + 0.035, 1.25)), X(s, (0.705, TY + 0.035, -0.55)), 8, (s, 0, 0), 0.02)
        H.weld(g, XS(s, [(0.705, TY, 1.37), (0.705, 2.01, 1.25)]), 0.006)
    xp = [(0.695, TY + 0.012, 1.375), (-0.695, TY + 0.012, 1.375), (-0.695, 2.01, 1.25), (0.695, 2.01, 1.25)]
    H.slab(g, xp, Vector((0, 0.125, 0.243)).normalized(), 0.010, inner_col=INT_C)
    # Arka bağ levhası (r_11 tepeden: yükseltilmiş zırh kapalı kutu): yan levhaların arka ucunda, alt kenarı boşta, iç köşelerde
    # dirsek, yanlarda cıvata başları
    rpl = [(-0.695, TY, -0.65), (0.695, TY, -0.65), (0.695, 2.01, -0.65), (-0.695, 2.01, -0.65)]
    H.slab(g, rpl, (0, 0, -1), 0.010, inner_col=INT_C)
    for s in (1, -1):
        with g.lvl(1):
            prism(g, [(s * 0.695, -0.64), (s * 0.695, -0.56), (s * 0.615, -0.64)], 1.86, 1.94, 'xz', INT_C, PAINT)
        for yy in (1.87, 1.93):
            H.nut(g, (s * 0.705, yy, -0.60), (s, 0, 0), 0.018)
        H.weld(g, [(s * 0.700, TY + 0.01, -0.655), (s * 0.700, 2.005, -0.655)], 0.005)
    # Kabin önündeki iki görüş kapağı (kapalı, düz, üstten menteşeli)
    for sx in (0.30, -0.30):
        M = H.plane_M((sx, 1.585, 1.95 - (1.585 - 1.54) * 0.09 / 0.215), (1, 0, 0), (0, 0.215, -0.09))
        with g.at(M):
            plate3(g, Tr(0, 0, 0.016), [(-0.21, -0.03), (0.21, -0.03), (0.21, 0.10), (-0.21, 0.10)], t=0.016, back=False)
            with g.lvl(1):
                hinge(g, (0, 0.112, 0.014), (1, 0, 0), 0.012, 0.34, knuckles=3)
                box(g, (0, -0.012, 0.022), (0.06, 0.02, 0.012), None, PAINT, bev=0.003)
        RUST_SRC.append((tuple(M @ Vector((0, 0.10, 0.02))), 0.17, 0.25))
        WEAR_SRC.append((tuple(M @ Vector((0, -0.012, 0.03))), 0.06))
    # Kabin yanlarında görüş yuvaları (sabit, düz zırh kapaklı)
    for s in (1, -1):
        c = Vector(X(s, (xup(1.62), 1.62, 1.55)))
        with g.at(basis(c, XV(s, N_UP), (0, 0, 1))):
            box(g, (0, 0, 0.015), (0.06, 0.30, 0.03), None, PAINT, bev=0.005)
            with g.lvl(1):
                box(g, (0, 0, 0.0305), (0.012, 0.22, 0.002), 0x1A1C1C, BLACK)


def bonnet(g):
    """Kaputun üstü: iki büyük kapak (dış kenarından menteşeli), ön havalandırma kapağı ve panjur, dolum kapağı."""
    def bt(u, z):
        # kaput üstündeki nokta: u yanal oran (0 orta, 1 kenar), z
        hx = 0.87 - 0.38 * (z - 1.95) / 2.15
        y = 1.54 - 0.33 * (z - 1.95) / 2.15
        return Vector((u * hx, y, z))
    n = N_BT
    tilt = math.atan2(0.33, 2.15)
    for s in (1, -1):
        za, zb = 2.30, 3.45
        Pk = [tuple(p + n * 0.008) for p in (bt(s * 0.05, za), bt(s * 0.86, za), bt(s * 0.86, zb), bt(s * 0.05, zb))]
        lidp(g, Pk, n, 0.008)
        ax = (bt(s * 0.86, zb) - bt(s * 0.86, za)).normalized()
        with g.lvl(1):
            for zz in (za + 0.16, (za + zb) / 2, zb - 0.16):
                hp = bt(s * 0.88, zz) + n * 0.012
                hinge(g, tuple(hp), tuple(ax), 0.011, 0.10, knuckles=3)
                RUST_SRC.append((tuple(hp), 0.05, 0.15))
            # Tutamak: içe yakın kıvrık çubuk
            h0 = bt(s * 0.14, (za + zb) / 2 - 0.08) + n * 0.016
            h1 = bt(s * 0.14, (za + zb) / 2 + 0.08) + n * 0.016
            tube(g, [h0 - n * 0.008, h0 + n * 0.03, h1 + n * 0.03, h1 - n * 0.008], 0.007, None, PAINT, n=6)
            WEAR_SRC.append((tuple((h0 + h1) / 2), 0.08))
        H.nut_line(g, tuple(bt(s * 0.94, 2.05)), tuple(bt(s * 0.94, 3.95)), 9, tuple(n), 0.018)
    # Ön havalandırma kapağı (ön kenardan menteşeli) ve panjur çubukları
    zf0, zf1 = 3.62, 4.00
    Pf = [tuple(bt(s_ * 0.80, z_) + n * 0.008) for (s_, z_) in ((1, zf0), (1, zf1), (-1, zf1), (-1, zf0))]
    lidp(g, Pf, n, 0.008)
    with g.lvl(1):
        for k in range(6):
            z_ = zf0 + 0.05 + k * 0.055
            a = bt(0.62, z_) + n * 0.016
            b = bt(-0.62, z_) + n * 0.016
            box(g, tuple((a + b) / 2), ((a - b).length, 0.012, 0.022), None, PAINT, bev=0.003, M=Rx(tilt))
        for s in (1, -1):
            hinge(g, tuple(bt(s * 0.45, zf1 + 0.02) + n * 0.014), (1, 0, 0), 0.011, 0.14, knuckles=3)
    # Dolum kapağı (sağda, kabin önünde)
    fc = bt(-0.55, 2.12)
    with g.at(basis(tuple(fc), tuple(n), (0, 0, 1))):
        cyl(g, (0, 0, 0.012), 0.055, 0.024, 'z', None, PAINT, n=16, bev=0.004)
        with g.lvl(1):
            box(g, (0, 0, 0.03), (0.09, 0.014, 0.012), None, PAINT, bev=0.003)
    WEAR_SRC.append((tuple(fc), 0.08))


# ================================================================ yanlar: sandıklar, palet çamurluğu, ön çamurluk
def side(g, s):
    yb0, yb1 = 0.935, 1.28
    for (z1, z0) in BINS:
        # Çerçeve (dış yüz, kapak deliği), üst kenar, uçlar; sandığın içi gövdeye ve çamurluğa oturur
        fr = [(1.00, yb0, z0), (1.00, yb0, z1), (1.00, yb1, z1), (1.00, yb1, z0)]
        li = [(1.00, yb0 + 0.025, z0 + 0.025), (1.00, yb0 + 0.025, z1 - 0.025), (1.00, yb1 - 0.03, z1 - 0.025), (1.00, yb1 - 0.03, z0 + 0.025)]
        H.poly(g, XS(s, fr), (s, 0, 0), holes=[XS(s, li)])
        H.slab(g, XS(s, [(xlo(yb1) - 0.012, yb1 + 0.006, z0), (xlo(yb1) - 0.012, yb1 + 0.006, z1), (1.022, yb1 + 0.006, z1),
                         (1.022, yb1 + 0.006, z0)]), (0, 1, 0), 0.006)
        end = [(xlo(yb0) - 0.01, yb0), (1.00, yb0), (1.00, yb1), (xlo(yb1) - 0.01, yb1)]
        H.poly(g, XS(s, [(x, y, z1) for (x, y) in end]), (0, 0, 1))
        H.poly(g, XS(s, [(x, y, z0) for (x, y) in end]), (0, 0, -1))
        # Kapak (altından menteşeli, üstte ortada kilit), çerçeveden 6 mm dışarıda
        lid = [(1.006, p[1], p[2]) for p in li]
        H.poly(g, XS(s, lid), (s, 0, 0))
        H.strip(g, XS(s, lid), XS(s, li), out=None, closed=True, cen=X(s, (1.003, (yb0 + yb1) / 2, (z0 + z1) / 2)))
        zm = (z0 + z1) / 2
        with g.lvl(1):
            for zz in (z0 + 0.14, z1 - 0.14):
                hinge(g, X(s, (1.016, yb0 + 0.02, zz)), (0, 0, 1), 0.011, 0.11, knuckles=3)
            with g.at(basis(X(s, (1.006, yb1 - 0.075, zm)), (s, 0, 0), (0, 1, 0))):
                box(g, (0, 0, 0.004), (0.07, 0.06, 0.008), None, PAINT, bev=0.002)
                box(g, (0, 0.012, 0.014), (0.03, 0.03, 0.012), None, PAINT, bev=0.003)
                cylp(g, (-0.012, -0.014, 0.012), (0.012, -0.014, 0.012), 0.005, None, PAINT, n=6)
        RUST_SRC.append((X(s, (1.01, yb1 - 0.08, zm)), 0.025, 0.25))
        WEAR_SRC.append((X(s, (1.01, yb1 - 0.07, zm)), 0.06))
        for zz in (z0 + 0.14, z1 - 0.14):
            RUST_SRC.append((X(s, (1.016, yb0 + 0.02, zz)), 0.04, 0.12))
    # Palet çamurluğu: üst yüz (sandıkların altı hariç), alt yüz, dış dudak, arkada aşağı inen uç, destek dirsekleri
    yg, xi, xo = 0.93, xlo(0.93) - 0.01, 1.00
    for (za, zb) in ((1.04, 2.54), (0.31, 0.33), (-0.39, -0.38), (-1.27, -1.05)):
        H.poly(g, XS(s, [(xi, yg, za), (xo, yg, za), (xo, yg, zb), (xi, yg, zb)]), (0, 1, 0))
    H.poly(g, XS(s, [(xi, yg - 0.005, -1.27), (xo, yg - 0.005, -1.27), (xo, yg - 0.005, 2.54), (xi, yg - 0.005, 2.54)]), (0, -1, 0))
    H.slab(g, XS(s, [(xo + 0.004, yg, -1.27), (xo + 0.004, yg, 2.54), (xo + 0.004, 0.865, 2.54), (xo + 0.004, 0.865, -1.27)]), (s, 0, 0), 0.004)
    rr = [(xi, 0.74, -1.30), (xo + 0.004, 0.74, -1.30), (xo + 0.004, yg, -1.27), (xi, yg, -1.27)]
    sheet(g, XS(s, rr), (0, -0.157, -1.0), 0.004)
    with g.lvl(1):
        for zz in (2.30, 1.10, 0.0, -0.95):
            H.slab(g, XS(s, [(xhull(0.80, zz) - 0.01, 0.80, zz), (xhull(yg - 0.006, zz) - 0.01, yg - 0.006, zz), (0.97, yg - 0.006, zz)]),
                   (0, 0, 1), 0.006)
    H.nut_line(g, X(s, (xo + 0.004, 0.895, -1.20)), X(s, (xo + 0.004, 0.895, 2.45)), 12, (s, 0, 0), 0.016)
    # Ön çamurluk (düz üstlü, köşeli pres sac): düz üst, ön dudak, dış etek, tekerin arkasında inen önlük, basamak, palet
    # çamurluğuna yükselen parça
    def fy(x):
        return 1.02 - (x - 0.55) * 0.102
    nf = Vector((0.102, 1, 0)).normalized()
    top = [(0.55, 4.20), (1.04, 4.20), (1.04, 3.38), (0.675, 3.38), (0.605, 3.70), (0.52, 4.061)]
    sheet(g, XS(s, [(x, fy(x), z) for (x, z) in top]), XV(s, nf), 0.004)
    sheet(g, XS(s, [(0.55, fy(0.55), 4.204), (1.044, fy(1.044), 4.204), (1.044, 0.89, 4.204), (0.55, 0.89, 4.204)]), (0, 0, 1), 0.004)
    sheet(g, XS(s, [(1.044, fy(1.044), 4.204), (1.044, fy(1.044), 3.38), (1.044, 0.89, 3.38), (1.044, 0.89, 4.204)]), (s, 0, 0), 0.004)
    ap = [(xhull(1.0, 3.38) - 0.01, fy(0.675), 3.38), (1.044, fy(1.044), 3.38), (1.044, 0.66, 3.28), (xhull(0.66, 3.28) - 0.01, 0.66, 3.28)]
    sheet(g, XS(s, ap), (0, 0.28, -0.96), 0.004)
    stp = [(xhull(0.66, 3.28) - 0.01, 0.66, 3.28), (0.75, 0.66, 3.28), (0.75, 0.66, 2.68), (xhull(0.66, 2.68) - 0.01, 0.66, 2.68)]
    sheet(g, XS(s, stp), (0, 1, 0), 0.004, pat=P_TREAD)
    rs = [(xhull(0.66, 2.68) - 0.01, 0.66, 2.68), (0.75, 0.66, 2.68), (xo, yg, 2.54), (xi, yg, 2.54)]
    sheet(g, XS(s, rs), (0, 0.46, 0.89), 0.004)
    with g.lvl(1):
        H.slab(g, XS(s, [(0.75, 0.66, 3.27), (0.75, 0.66, 2.69), (0.75, 0.60, 2.69), (0.75, 0.60, 3.27)]), (s, 0, 0), 0.004)
    H.nut_line(g, X(s, (0.70, fy(0.70), 3.45)), X(s, (0.70, fy(0.70), 4.10)), 5, XV(s, nf), 0.016)
    WEAR_SRC.append((X(s, (0.62, 0.66, 2.98)), 0.16))
    # Sinyal kolu kutusu (Winker) kabin önünde, bel altında
    zc, yc = 2.48, 1.135
    xc = xhull(yc, zc)
    ang = math.atan2(WX - BX, WY - BY)
    with g.at(Tr(*X(s, (xc + 0.028, yc, zc))) @ Rz(-s * ang)):
        box(g, (0, 0, 0), (0.05, 0.37, 0.06), None, PAINT, bev=0.006)
        with g.lvl(1):
            box(g, (s * 0.026, 0.0, 0), (0.004, 0.32, 0.03), None, PAINT)
            box(g, (s * 0.028, 0.15, 0), (0.006, 0.05, 0.04), 0x8A6A30, GLASS)
    RUST_SRC.append((X(s, (xc + 0.05, yc - 0.17, zc)), 0.03, 0.2))
    # Önde çeki kulakları (burnun altında çatal ve pim)
    with g.lvl(1):
        for dx in (-0.03, 0.03):
            box(g, X(s, (0.40 + dx, 0.50, 3.99)), (0.014, 0.08, 0.10), None, PAINT, bev=0.004)
        cylp(g, X(s, (0.355, 0.49, 4.01)), X(s, (0.445, 0.49, 4.01)), 0.014, STEEL_C, STEEL, n=8)
    RUST_SRC.append((X(s, (0.40, 0.47, 4.02)), 0.04, 0.10))


def exhaust(g):
    """Solda susturucu: dik silindir, kapak dikişleri, iki kuşak ve dirsekler; gövdeden gelen boru, dışa ve geriye bakan çıkış."""
    cx, cz = 0.885, 2.95
    with g.at(Tr(cx, 0, cz)):
        lathe(g, (0, 0, 0), 'y', [(0.0, 0.425), (0.10, 0.427), (0.126, 0.44), (0.13, 0.46), (0.13, 0.78), (0.126, 0.80), (0.10, 0.812),
                                  (0.05, 0.815), (0.0, 0.815)], H.MUF_C, PAINT, n=24)
        with g.lvl(1):
            for yy in (0.46, 0.78):
                torus(g, (0, yy, 0), 'y', 0.131, 0.005, H.MUF_C, PAINT, n=24, m=5)
            for yy in (0.54, 0.63):
                torus(g, (0, yy, 0), 'y', 0.134, 0.006, None, PAINT, n=24, m=4)
            # Dirsekler: alttaki gövdeye, üstteki basamağın kenar levhasına
            box(g, ((0.545 + 0.77) / 2 - cx, 0.54, 0), (0.225, 0.03, 0.04), None, PAINT, bev=0.004)
            box(g, ((0.745 + 0.77) / 2 - cx, 0.63, 0), (0.03, 0.03, 0.04), None, PAINT, bev=0.004)
    tube(g, [(0.70, 0.905, 3.06), (0.78, 0.90, 3.04), (0.85, 0.87, 2.99), (0.885, 0.83, 2.955), (0.885, 0.80, 2.95)], 0.032, H.MUF_C, PAINT, n=10)
    tube(g, [(1.00, 0.70, 2.95), (1.04, 0.695, 2.94), (1.07, 0.685, 2.925)], 0.026, H.MUF_C, PAINT, n=10, caps=False)
    hole_disc(g, (1.066, 0.686, 2.927), (0.87, -0.29, -0.43), 0.022, 0x141210, BLACK, seg=10)
    # Gövdenin sol yanında ön sandığa giden ince boru (r_02)
    pts = [(xhull(0.99, 2.65) + 0.012, 0.99, 2.65), (xlo(0.99) + 0.012, 0.99, 1.95), (xlo(0.99) + 0.012, 0.99, 1.20),
           (xlo(1.05) + 0.014, 1.05, 1.12), (xlo(1.18) + 0.014, 1.18, 1.10)]
    with g.lvl(1):
        tube(g, pts, 0.011, None, PAINT, n=6)
        for zz in (2.30, 1.70):
            box(g, (xlo(0.99) + 0.006, 0.99, zz), (0.02, 0.03, 0.02), None, PAINT, bev=0.003)


# ================================================================ ön: dingil, makas, lastikler, farlar, ayna, işaret çubukları
def front(g):
    for s in (1, -1):
        H.tyre_wheel(g, (s * 0.805, 0.42, ZA), 0.42, 0.19, s, nuts=8, core=True)
    # I kirişli dingil, pivot yuvaları, akslar, rot kolları, rot
    sweep(g, [(-0.64, 0.43, ZA), (0.64, 0.43, ZA)], ibeam(0.085, 0.055, 0.01, 0.012), None, PAINT, up=(0, 1, 0))
    for s in (1, -1):
        cyl(g, (s * 0.665, 0.43, ZA), 0.036, 0.17, 'y', None, PAINT, n=12)
        cylp(g, (s * 0.665, 0.42, ZA), (s * 0.72, 0.42, ZA), 0.042, None, PAINT, n=12)
        with g.lvl(1):
            cylp(g, (s * 0.665, 0.40, ZA), (s * 0.62, 0.40, ZA - 0.17), 0.016, None, PAINT, n=8)
        H.nut(g, (s * 0.665, 0.515, ZA), (0, 1, 0), 0.03)
        H.nut(g, (s * 0.665, 0.345, ZA), (0, -1, 0), 0.03)
    with g.lvl(1):
        cylp(g, (-0.62, 0.40, ZA - 0.17), (0.62, 0.40, ZA - 0.17), 0.015, None, PAINT, n=8)
        # Rot kolu: sol aks kolundan gövdedeki direksiyon kutusuna
        tube(g, [(0.62, 0.40, ZA - 0.17), (0.59, 0.46, ZA - 0.40), (0.53, 0.52, ZA - 0.58)], 0.014, None, PAINT, n=8)
    # Enine yaprak makas: ortası gövdenin altına kenetli, uçları baklayla dingile
    for k in range(6):
        hl = 0.58 - 0.085 * k
        pts = []
        for j in range(13):
            x = -hl + 2 * hl * j / 12
            pts.append((x, 0.533 - 0.011 * k - 0.065 * (x / 0.58) ** 2, ZA))
        sweep(g, pts, [(-0.005, -0.03), (0.005, -0.03), (0.005, 0.03), (-0.005, 0.03)], STEEL_C, STEEL, up=(0, 0, 1),
              lvl=0 if k < 2 else 1)
    with g.lvl(1):
        for s in (1, -1):
            cyl(g, (s * 0.58, 0.468, ZA), 0.018, 0.07, 'z', STEEL_C, STEEL, n=10)
            for dz in (-0.04, 0.04):
                box(g, (s * 0.585, 0.45, ZA + dz), (0.03, 0.07, 0.008), STEEL_C, STEEL, bev=0.002)
        for dx in (-0.05, 0.05):
            for dz in (-0.04, 0.04):
                cylp(g, (dx, 0.47, ZA + dz), (dx, 0.558, ZA + dz), 0.009, STEEL_C, STEEL, n=6)
        box(g, (0, 0.462, ZA), (0.14, 0.014, 0.10), STEEL_C, STEEL, bev=0.003)
    RUST_SRC.append(((0.0, 0.47, ZA + 0.05), 0.08, 0.1))
    # Farlar (Bosch, karartma kapaklı) çamurlukların iç ön köşesinde; Notek kaputun sol ön köşesinde
    for s in (1, -1):
        H.bosch_light(g, (s * 0.605, 1.13, 4.16), H.FWD, r=0.085, cover=True, stem=0.035)
    H.notek_front(g, (0.40, 1.30, 4.07), H.FWD, r=0.05, stem=0.035)
    # Ayna (solda) ve genişlik çubukları (iki yanda, uçta top)
    H.mirror(g, (0.95, 0.982, 3.80), (1.00, 1.30, 3.80), (0.2, 0, -1), r=0.065)
    for s in (1, -1):
        with g.lvl(1):
            cylp(g, (s * 0.93, 0.985, 3.95), (s * 1.04, 1.40, 3.95), 0.007, None, PAINT, n=6)
            sphere(g, (s * 1.04, 1.41, 3.95), 0.016, None, PAINT, n=10, m=5)
            box(g, (s * 0.93, 0.991, 3.95), (0.04, 0.02, 0.04), None, PAINT, bev=0.004)
    # Plaka çerçevesi (boş, yazısız), burnun ortasında (r_04: ~0,48 × 0,11 m)
    zp = nzf(0.82)
    with g.at(basis((0.0, 0.82, zp), tuple(N_NO), (0, 1, 0))):
        with g.lvl(1):
            box(g, (0, 0, 0.003), (0.48, 0.11, 0.006), None, PAINT, bev=0.0015)
            for sy in (-1, 1):
                box(g, (0, sy * 0.053, 0.008), (0.48, 0.006, 0.006), None, PAINT)
            for sx in (-1, 1):
                box(g, (sx * 0.238, 0, 0.008), (0.006, 0.11, 0.006), None, PAINT)
                H.nut(g, (sx * 0.20, 0.0, 0.006), (0, 0, 1), 0.012)
    # Marş kolu deliğinin kapağı (burnun ortasında yuvarlak, plakanın altında; r_04)
    with g.at(basis((0.0, 0.66, nzf(0.66)), tuple(N_NO), (0, 1, 0))):
        cyl(g, (0, 0, 0.006), 0.05, 0.012, 'z', None, PAINT, n=16, bev=0.003)
        for k in range(4):
            a = math.pi / 4 + k * math.pi / 2
            H.nut(g, (0.036 * math.cos(a), 0.036 * math.sin(a), 0.012), (0, 0, 1), 0.012)


# ================================================================ arka: kapılar, lambalar, çeki kancası
def rear(g):
    def rp(x, y, d=0.0):
        return Vector((x, y, rz(y))) + N_RE * d
    MR = Rx(-R25)        # kutunun ince ekseni arka levhanın normaline, y ekseni levhada yukarıya
    for s in (1, -1):
        dp = [(s * 0.016, 0.68), (s * 0.556, 0.68), (s * 0.556, 1.68), (s * 0.016, 1.68)]
        F = [tuple(rp(x, y, 0.012)) for (x, y) in dp]
        Bk = [tuple(rp(x, y, 0.0005)) for (x, y) in dp]
        H.poly(g, F, N_RE)
        C0 = rp(s * 0.286, 1.18, 0.006)
        band(g, F, Bk, want=lambda p, nn, C0=C0: p - C0)
        with g.lvl(1):
            for yy in (0.80, 1.18, 1.56):
                c = rp(s * 0.566, yy, 0.02)
                hinge(g, tuple(c), tuple(U_RE), 0.016, 0.11, knuckles=3)
                box(g, tuple(rp(s * 0.51, yy, 0.015)), (0.09, 0.05, 0.008), None, PAINT, bev=0.002, M=MR)
                RUST_SRC.append((tuple(c), 0.03, 0.22))
            # Kapı kolu (ortaya yakın, dikey) ve kilit dili
            h0, h1 = rp(s * 0.07, 1.08, 0.014), rp(s * 0.07, 1.26, 0.014)
            tube(g, [h0, h0 + N_RE * 0.035, h1 + N_RE * 0.035, h1], 0.009, None, PAINT, n=6)
            WEAR_SRC.append((tuple((h0 + h1) / 2), 0.09))
            box(g, tuple(rp(s * 0.05, 1.34, 0.016)), (0.05, 0.03, 0.012), None, PAINT, bev=0.003, M=MR)
        # İçte: kapının iç yüzü, iç kolu
        with g.lvl(1):
            Fi = [tuple(rp(x, y, -TH - 0.004)) for (x, y) in dp]
            Bi = [tuple(rp(x, y, -TH - 0.0005)) for (x, y) in dp]
            H.poly(g, Fi, -N_RE, INT_C)
            Ci = rp(s * 0.286, 1.18, -TH - 0.002)
            band(g, Fi, Bi, INT_C, want=lambda p, nn, Ci=Ci: p - Ci)
            i0, i1 = rp(s * 0.10, 1.10, -TH - 0.004), rp(s * 0.10, 1.26, -TH - 0.004)
            tube(g, [i0, i0 - N_RE * 0.035, i1 - N_RE * 0.035, i1], 0.009, INT_C, PAINT, n=6)
    # Lambalar (sol arka): stop lambası ve Notek mesafe lambası, gövdeye kaynaklı dirseklerde
    for (c, fn) in (((0.80, 1.24), H.tail_light), ((0.70, 1.42), H.notek_rear)):
        x, y = c
        z = rz(y) - 0.07
        with g.lvl(1):
            box(g, (x, y, rz(y) - 0.005), (0.05, 0.05, 0.04), None, PAINT, bev=0.004)
        fn(g, (x, y, z), H.BACK)
        RUST_SRC.append(((x, y - 0.04, z + 0.03), 0.04, 0.18))
    # Çeki kancası (römork pimi)
    yh = 0.62
    zh = rz(yh)
    with g.at(basis((0, yh, zh), tuple(N_RE), (0, 1, 0))):
        box(g, (0, 0, 0.012), (0.20, 0.16, 0.024), None, PAINT, bev=0.004)
        H.nut_ring(g, (0, 0, 0.024), 'z', 0.075, 4, 0.02, a0=math.pi / 4)
    cylp(g, (0, yh, zh - 0.02), (0, yh, zh - 0.15), 0.035, STEEL_C, STEEL, n=12)
    tube(g, [(0, yh, zh - 0.15), (0, yh - 0.02, zh - 0.21), (0, yh + 0.05, zh - 0.25), (0, yh + 0.08, zh - 0.21)], 0.022, STEEL_C, STEEL, n=8)
    with g.lvl(1):
        cylp(g, (0, yh + 0.09, zh - 0.18), (0, yh - 0.03, zh - 0.18), 0.009, BRIGHT_C, BRIGHT, n=6)
    RUST_SRC.append(((0, yh - 0.05, zh - 0.1), 0.06, 0.3))


# ================================================================ iç: taban, ön bölme, sürücü yeri, cephane, oturaklar
def interior(g):
    # Taban: savaş bölmesinde tahta (r_09, r_11), kabinde sac
    H.poly(g, [(xlo(FL) - 0.01, FL, -1.022), (-xlo(FL) + 0.01, FL, -1.022), (-xlo(FL) + 0.01, FL, 1.37), (xlo(FL) - 0.01, FL, 1.37)],
           (0, 1, 0), FLOOR_C, WOOD)
    H.poly(g, [(xlo(FL) - 0.01, FL, 1.37), (-xlo(FL) + 0.01, FL, 1.37), (-xlo(FL) + 0.01, FL, 1.945), (xlo(FL) - 0.01, FL, 1.945)],
           (0, 1, 0), INT_C, pat=P_TREAD)
    with g.lvl(2):
        for zz in (-0.95, -0.55, 0.62, 1.0):
            H.nut_line(g, (-0.46, FL, zz), (0.46, FL, zz), 6, (0, 1, 0), 0.016, col=STEEL_C, cls=STEEL)
    # Ön bölme (motor bölmesinin arkası), alet tablosu
    fw = [(xlo(FL) - 0.01, FL), (WX - 0.01, WY), (0.86, 1.54), (-0.86, 1.54), (-WX + 0.01, WY), (-xlo(FL) + 0.01, FL)]
    H.poly(g, [(x, y, 1.945) for (x, y) in fw], (0, 0, -1), INT_C)
    with g.lvl(1):
        box(g, (0.10, 1.32, 1.915), (0.78, 0.20, 0.06), INT_C, PAINT, bev=0.006)
        for (gx, gr) in ((0.42, 0.034), (0.30, 0.040), (0.18, 0.034), (-0.04, 0.03)):
            gauge(g, (gx, 1.34, 1.884), (0, 0, -1), (0, 1, 0), gr, 0x1E1F20, BLACK)
        for k in range(4):
            cyl(g, (-0.20 + k * 0.05, 1.27, 1.882), 0.008, 0.01, 'z', 0x1E1F20, BLACK, n=8)
        # Direksiyon ve kolonu (solda sürücü)
        handwheel(g, (0.30, 1.28, 1.62), (0, 0.6, -0.8), 0.20, spokes=3, handle=False, col=BLACK_C, cls=BLACK)
        cylp(g, (0.30, 1.28, 1.62), (0.30, 0.98, 2.02), 0.022, STEEL_C, STEEL, n=10)
        # Vites ve el freni kolları
        lever(g, (0.06, 0.55, 1.58), (0.10, 1.02, 1.46), 0.011, knob=0.024)
        lever(g, (0.15, 0.55, 1.52), (0.17, 0.92, 1.42), 0.011, knob=0.018)
        box(g, (0.10, 0.52, 1.56), (0.16, 0.04, 0.16), INT_C, PAINT, bev=0.004)
        # Sürücü ve komutan oturakları
        for sx in (0.30, -0.30):
            seat(g, (sx, 0.88, 1.42), 0.0, w=0.38, d=0.34, back=0.42, col=INT_C, cls=PAINT, post=0.36, cushion=True)
        # Yangın söndürücü (sağ kabin duvarında, kelepçeli)
        H.extinguisher(g, (-0.895, 1.26, 1.58), axis=(0, 0, 1), L=0.46, r=0.052)
        for zz in (1.45, 1.71):
            box(g, (-0.94, 1.26, zz), (0.04, 0.04, 0.03), INT_C, PAINT, bev=0.004)
    # Arkada yan duvarların dibinde cephane sandıkları (sıra yerine; kapaklı, duvarın eğimine uyan kesit). Kundağın dönen
    # kutularının süpürdüğü daireden (eksenden 0,55 m) uzakta kalır.
    for s in (1, -1):
        z0, z1 = -0.98, -0.45
        yt = 0.84
        sec = [(0.38, FL), (xlo(FL) - 0.012, FL), (xlo(yt) - 0.012, yt), (0.38, yt)]
        with g.lvl(1):
            prism(g, [(s * px, py) for (px, py) in sec], z0, z1, 'xy', INT_C, PAINT, bev=0.006)
            prism(g, [(s * 0.375, yt), (s * (xlo(yt) - 0.008), yt), (s * (xlo(yt + 0.014) - 0.008), yt + 0.014), (s * 0.375, yt + 0.014)],
                  z0 - 0.005, z1 + 0.005, 'xy', INT_C, PAINT, bev=0.003)
            for zz in (z0 + 0.12, z1 - 0.12):
                hinge(g, X(s, (xlo(yt) - 0.02, yt + 0.02, zz)), (0, 0, 1), 0.009, 0.08, knuckles=3, col=INT_C)
            box(g, X(s, (0.375, yt - 0.04, (z0 + z1) / 2)), (0.012, 0.04, 0.06), INT_C, PAINT, bev=0.003)
        WEAR_SRC.append((X(s, (0.38, yt, (z0 + z1) / 2)), 0.08))
    # Duvara katlanmış tahta oturaklar (üç tane: solda iki, sağda bir; r_25)
    for (s, zc) in ((1, -0.82), (1, -0.40), (-1, -0.62)):
        yb, ytp = 0.92, 1.24
        pa = Vector(X(s, (xlo(yb) - 0.032, yb, zc)))
        pb = Vector(X(s, (xlo(ytp) - 0.032, ytp, zc)))
        L = (pb - pa).length
        M = H.plane_M(tuple(pa), (0, 0, s), tuple(pb - pa))
        with g.lvl(1):
            plate3(g, M, [(-0.19, 0), (0.19, 0), (0.19, L), (-0.19, L)], t=0.022, col=H.WOOD2_C)
            hinge(g, X(s, (xlo(yb) - 0.02, yb, zc)), (0, 0, 1), 0.01, 0.30, knuckles=3, col=INT_C)
    # Tabanda MG cephane kutuları (kundağın süpürme dairesinin dışında)
    with g.lvl(1):
        for (xx, zz) in ((0.10, -0.80), (0.26, -0.80), (-0.18, -0.80)):
            box(g, (xx, FL + 0.11, zz), (0.14, 0.22, 0.30), AMMO_C, PAINT, bev=0.008)
            box(g, (xx, FL + 0.226, zz), (0.10, 0.014, 0.05), AMMO_C, PAINT, bev=0.003)
            WEAR_SRC.append(((xx, FL + 0.23, zz), 0.05))


# ================================================================ kundak ayağı (base): yere cıvatalı koni, üstte yatak bileziği
def pedestal(g):
    lathe(g, (0, 0, 0), 'y', [(0.31, FL + 0.002), (0.31, FL + 0.022), (0.27, FL + 0.03), (0.22, 0.60), (0.17, 1.17), (0.20, 1.19),
                              (0.27, 1.19), (0.27, 1.215), (0.25, 1.22), (0.25, 1.268)], None, PAINT, n=32)
    with g.lvl(1):
        for k in range(6):
            with g.at(Ry(2 * math.pi * k / 6 + math.pi / 6)):
                prism(g, [(0.20, FL + 0.022), (0.30, FL + 0.022), (0.205, 0.75)], -0.006, 0.006, 'xy', None, PAINT)
    H.nut_ring(g, (0, FL + 0.022, 0), 'y', 0.285, 12, 0.022)
    H.nut_ring(g, (0, 1.215, 0), 'y', 0.26, 16, 0.016, a0=0.1)
    RUST_SRC.append(((0.0, 1.19, 0.27), 0.05, 0.3))


# ================================================================ dönen kısım (yaw; mutlak koordinat)
GX = 0.27                                         # dış silahların eksen aralığı (r_04 önden ~0,26-0,28; r_08 tepeden gövdeler yan yana)
CBOX = (-0.21, 0.21, 0.62, 1.50, 0.27, 0.46)      # orta kutu (x0, x1, y0, y1, z0, z1): ortadaki silaha; önü kayışlı kapak (r_11)
SBOX = (0.29, 0.45, 0.60, 1.40, -0.22, 0.06)      # sol yan kutu (sağ aynası): dış silaha; arkada sayaç delikleri ve pencere (r_09, r_10)


def MX(s):
    """Yerel (u, v, w) → (s·w, v, u): x'e dik levha (plate3)."""
    return Matrix(((0, 0, s, 0), (0, 1, 0, 0), (1, 0, 0, 0), (0, 0, 0, 1)))


def ammo_face(g, c, nrm, up, w, h, t=0.004):
    """Kutunun kapaklı yüzü (yerel: x en, y boy, +z dışarı): kapak, ortada dikey kayış, üstte mandal (dilli kilit), altta toka
    ve menteşe."""
    with g.at(basis(c, nrm, up)):
        lidp(g, [(-w / 2, -h / 2, t), (w / 2, -h / 2, t), (w / 2, h / 2, t), (-w / 2, h / 2, t)], (0, 0, 1), t)
        with g.lvl(1):
            box(g, (0, 0.0, t + 0.002), (0.03, h - 0.02, 0.004), None, PAINT, bev=0.0015)
            box(g, (0, h / 2 - 0.045, t + 0.007), (0.042, 0.075, 0.008), None, PAINT, bev=0.003)
            cylp(g, (-0.018, h / 2 - 0.012, t + 0.007), (0.018, h / 2 - 0.012, t + 0.007), 0.006, None, PAINT, n=6)
            box(g, (0, -h / 2 + 0.05, t + 0.006), (0.048, 0.03, 0.008), None, PAINT, bev=0.003)
            hinge(g, (0, -h / 2 + 0.012, t + 0.004), (1, 0, 0), 0.008, w * 0.6, knuckles=3)
    M = basis(c, nrm, up)
    WEAR_SRC.append((tuple(M @ Vector((0, h / 2 - 0.045, t))), 0.06))
    RUST_SRC.append((tuple(M @ Vector((0, h / 2 - 0.08, t))), 0.03, 0.25))
    RUST_SRC.append((tuple(M @ Vector((0, -h / 2 + 0.012, t))), 0.08, 0.10))


def yaw(g):
    # Dönen tabla, orta sütun, öne uzanan kiriş, muyluların altında iki boyunduruk (aralarından orta kuşak geçer), iki dik kol
    cyl(g, (0, 1.296, 0), 0.26, 0.052, 'y', None, PAINT, n=32, bev=0.006)
    H.nut_ring(g, (0, 1.322, 0), 'y', 0.235, 16, 0.016)
    boxr(g, -0.08, 0.08, 1.322, 1.60, -0.08, 0.10, None, PAINT, bev=0.008)
    boxr(g, -0.08, 0.08, 1.50, 1.60, 0.10, 0.33, None, PAINT, bev=0.008)
    for (za, zb) in ((0.32, 0.36), (0.46, 0.50)):
        boxr(g, -0.375, 0.375, 1.58, 1.64, za, zb, None, PAINT, bev=0.006)
    with g.lvl(1):
        for s in (1, -1):
            prism(g, [(s * 0.08, 1.60), (s * 0.08, 1.50), (s * 0.20, 1.58)], 0.33, 0.36, 'xy', None, PAINT)
    for s in (1, -1):
        # Kol: dış yüzü x ±0,375, 20 mm; dışta muylu kapağı ve cıvataları
        arm = [(0.32, 1.60), (0.50, 1.60), (0.52, 2.00), (0.48, 2.11), (0.36, 2.11), (0.32, 2.00)]
        plate3(g, Tr(s * 0.375, 0, 0) @ MX(s), arm, t=0.020)
        cyl(g, (s * 0.380, 2.05, 0.42), 0.05, 0.010, 'x', None, PAINT, n=18, bev=0.003)
        with g.lvl(1):
            H.nut_ring(g, (s * 0.385, 2.05, 0.42), (s, 0, 0), 0.036, 6, 0.013)
            prism(g, [(0.32, 1.64), (0.32, 1.72), (0.26, 1.64)], s * 0.357, s * 0.373, 'zy', None, PAINT)
            prism(g, [(0.50, 1.64), (0.50, 1.72), (0.56, 1.64)], s * 0.357, s * 0.373, 'zy', None, PAINT)
        RUST_SRC.append(((s * 0.386, 2.01, 0.42), 0.03, 0.2))
    # Alt çember: kutuların dibi ve selenin direği buna oturur (r_09: kundak ayağının dibinde dönen halka)
    lathe(g, (0, 0, 0), 'y', [(0.31, 0.565), (0.37, 0.565), (0.37, 0.595), (0.31, 0.595)], None, PAINT, n=36, closed=True)
    # Orta kutu (önde): kayışlı ve kilitli kapak öne bakar, üstünde kuşak ağzı boyundurukların arasından yukarı
    x0, x1, y0, y1, z0, z1 = CBOX
    boxr(g, x0, x1, y0, y1, z0, z1, None, PAINT, bev=0.008)
    ammo_face(g, (0, (y0 + y1) / 2, z1), (0, 0, 1), (0, 1, 0), x1 - x0 - 0.05, y1 - y0 - 0.07)
    with g.lvl(1):
        for yy in (y0 + 0.10, y1 - 0.10):
            box(g, (0, yy, (z0 + z1) / 2), (x1 - x0 + 0.006, 0.022, z1 - z0 + 0.006), None, PAINT, bev=0.003)
        for sx in (-0.15, 0.15):
            box(g, (sx, (y1 + 1.58) / 2, 0.34), (0.022, 1.58 - y1 + 0.01, 0.02), None, PAINT, bev=0.003)
            box(g, (sx, (y1 - 0.04 + 1.58) / 2, 0.47), (0.022, 1.58 - y1 + 0.05, 0.02), None, PAINT, bev=0.003)
    boxr(g, -0.06, 0.06, y1 - 0.01, 1.665, 0.37, 0.45, None, PAINT, bev=0.004)
    # Yan kutular: dış yüzde kayışlı kapak, arkada (nişancıya dönük) mermi sayaç delikleri ve üstte pencere; üstte tutamak ve
    # kuşak ağzı; tablaya dirsekli, dibi alt çemberde
    for s in (1, -1):
        a0, a1, y0, y1, z0, z1 = SBOX
        xa, xb = sorted((s * a0, s * a1))
        cx = s * (a0 + a1) / 2
        boxr(g, xa, xb, y0, y1, z0, z1, None, PAINT, bev=0.008)
        ammo_face(g, (s * a1, (y0 + y1) / 2, (z0 + z1) / 2), (s, 0, 0), (0, 1, 0), z1 - z0 - 0.05, y1 - y0 - 0.07)
        with g.lvl(1):
            for yy in (y0 + 0.10, y1 - 0.10):
                box(g, (cx, yy, (z0 + z1) / 2), (a1 - a0 + 0.006, 0.022, z1 - z0 + 0.006), None, PAINT, bev=0.003)
            for k in range(15):
                hole_disc(g, (cx + s * 0.025, y0 + 0.13 + k * 0.040, z0 - 0.0005), (0, 0, -1), 0.0075, 0x121212, BLACK, seg=8)
            box(g, (cx, y1 - 0.085, z0 - 0.0015), (0.10, 0.032, 0.003), 0x121212, BLACK)
            tube(g, [(cx, y1, -0.15), (cx, y1 + 0.035, -0.13), (cx, y1 + 0.035, -0.05), (cx, y1, -0.03)], 0.007, STEEL_C, STEEL, n=6)
            ba, bb = sorted((s * 0.24, s * 0.292))
            boxr(g, ba, bb, 1.278, 1.314, -0.13, -0.03, None, PAINT, bev=0.003)
        boxr(g, cx - 0.04, cx + 0.04, y1 - 0.01, y1 + 0.05, 0.0, 0.05, None, PAINT, bev=0.004)
        WEAR_SRC.append(((cx, y1 + 0.03, -0.09), 0.06))
    # Sele (böbrek biçimli, deri): sütunun arkasından kolla ve alt çembere inen direkle; solda kalça yastığı (r_09, r_10)
    tube(g, [(0, 1.36, -0.08), (0, 1.30, -0.22), (0, 1.285, -0.36)], 0.024, STEEL_C, STEEL, n=10)
    box(g, (0, 1.272, -0.40), (0.07, 0.03, 0.10), STEEL_C, STEEL, bev=0.004)
    cylp(g, (0, 1.262, -0.40), (0, 0.596, -0.335), 0.022, STEEL_C, STEEL, n=10)
    with g.lvl(1):
        box(g, (0, 0.601, -0.335), (0.07, 0.012, 0.06), STEEL_C, STEEL, bev=0.003)
        lever(g, (0.03, 1.285, -0.36), (0.09, 1.255, -0.30), 0.007, knob=0.014)
    seat(g, (0, 1.30, -0.42), 0.0, w=0.34, d=0.26, back=0.0, col=None, cls=PAINT, cushion=True)
    box(g, (0.205, 1.47, -0.44), (0.05, 0.22, 0.14), LEATHER_C, LEATHER, bev=0.012)
    cylp(g, (0.182, 1.42, -0.44), (0.03, 1.29, -0.41), 0.012, STEEL_C, STEEL, n=8)
    WEAR_SRC.append(((0, 1.29, -0.10), 0.12))
    WEAR_SRC.append(((0, 0.62, -0.335), 0.08))


# ================================================================ beşik, MG 151 gövdeleri, kalkan (pitch; PITCH'e göre)
def receiver(g, roll, f):
    """MG 151 gövdesi (/15 ve /20'de dıştan aynı, namlusuz 662 mm; yerel köken namlu ekseninde; x yan, y üst, z ileri): kutu
    gövde, üstte menteşeli besleme kapağı, f yanında
    kuşak ağzı ve aşağı kıvrık kılavuz, altta kovan atım ağzı ve elektrikli tetik kutusu, arkada tampon, karşı yanda kurma
    silindiri, önde namlu yuvası ve kovanı."""
    with g.at(Rz(roll)):
        boxr(g, -0.05, 0.05, -0.07, 0.05, -0.40, 0.22, MG_C, STEEL, bev=0.008)
        boxr(g, -0.062, 0.062, 0.046, 0.088, -0.15, 0.12, MG_C, STEEL, bev=0.010)
        fa, fb = sorted((f * 0.048, f * 0.104))
        boxr(g, fa, fb, -0.012, 0.074, -0.075, 0.075, MG_C, STEEL, bev=0.004)
        cylp(g, (0, 0, 0.22), (0, 0, 0.30), 0.040, MG_C, STEEL, n=16)
        cylp(g, (0, 0, 0.30), (0, 0, 0.47), 0.031, MG_C, STEEL, n=14)
        cylp(g, (0, -0.01, -0.40), (0, -0.01, -0.465), 0.034, MG_C, STEEL, n=16)
        box(g, (0, -0.092, -0.27), (0.052, 0.04, 0.11), 0x24262A, BLACK, bev=0.004)
        cylp(g, (-f * 0.064, -0.03, -0.37), (-f * 0.064, -0.03, 0.17), 0.016, MG_C, STEEL, n=10)
        with g.lvl(1):
            cylp(g, (-f * 0.058, 0.084, -0.15), (-f * 0.058, 0.084, 0.12), 0.008, MG_C, STEEL, n=8)
            box(g, (f * 0.064, 0.068, 0.09), (0.012, 0.024, 0.03), BRIGHT_C, BRIGHT, bev=0.003)
            prism(g, [(f * 0.104, -0.012), (f * 0.110, -0.012), (f * 0.132, -0.075), (f * 0.126, -0.075)], -0.07, 0.07, 'xy',
                  MG_C, STEEL)
            box(g, (0, -0.0715, 0.0), (0.055, 0.004, 0.11), 0x151515, BLACK)
            box(g, (0, -0.01, -0.403), (0.108, 0.126, 0.008), MG_C, STEEL, bev=0.003)
            cylp(g, (0, -0.01, -0.465), (0, -0.01, -0.478), 0.027, MG_C, STEEL, n=16)
            sphere(g, (-f * 0.064, -0.03, -0.388), 0.019, BLACK_C, BLACK, n=10, m=5)
            for zz in (-0.30, 0.10):
                box(g, (-f * 0.056, -0.03, zz), (0.016, 0.02, 0.03), MG_C, STEEL, bev=0.002)
            for zz in (-0.37, 0.18):
                box(g, (0, -0.08, zz), (0.05, 0.022, 0.05), MG_C, STEEL, bev=0.003)
            tube(g, [(0, -0.112, -0.31), (0, -0.125, -0.36), (f * 0.02, -0.13, -0.42)], 0.006, RUBBER_C, RUBBER, n=6)
            torus(g, (0, 0, 0.47), 'z', 0.029, 0.004, MG_C, STEEL, n=14, m=4)
        with g.lvl(2):
            for zz in (-0.34, -0.20, -0.04, 0.12):
                for sx in (-1, 1):
                    H.rv(g, (sx * 0.05, 0.015, zz), (sx, 0, 0), 0.006, MG_C, STEEL)


def cradle(g):
    # Beşik yan levhaları (dış yüz x ±0,345), ön ve arka bağ, muylu pimleri, silah yatakları. Levhanın alt kenarı kalkanın alt
    # kenarı hizasında (yerel −0,012; zırh kutusunun üst kenarı 2,01'in 2,8 cm üstünde): kundak 0°'de her yöne döner, muylu
    # pimini saran göbek aşağı iner ama eksene yakın kalır (kutunun içinde)
    for s in (1, -1):
        prof = [(-0.45, -0.012), (-0.085, -0.012), (-0.055, -0.045), (0.055, -0.045), (0.085, -0.012), (0.30, -0.012),
                (0.30, 0.08), (0.10, 0.10), (-0.30, 0.10), (-0.45, 0.06)]
        plate3(g, Tr(s * 0.345, 0, 0) @ MX(s), prof, t=0.012)
        cylp(g, (s * 0.333, 0, 0), (s * 0.379, 0, 0), 0.028, STEEL_C, STEEL, n=12)
    boxr(g, -0.333, 0.333, -0.06, -0.035, -0.45, -0.36, None, PAINT, bev=0.004)
    boxr(g, -0.333, 0.333, -0.012, 0.013, 0.14, 0.30, None, PAINT, bev=0.004)
    # Üç MG 151: dışlar 35° dışa yatık (r_10); kuşaklar aşağıdaki kutulardan yanlardan girer
    for (gx, roll, f) in ((GX, -math.radians(35), -1), (0.0, 0.0, 1), (-GX, math.radians(35), 1)):
        with g.at(Tr(gx, 0.13, 0)):
            receiver(g, roll, f)
        bx = gx + 0.09 * math.sin(roll)
        by = 0.13 - 0.091 * math.cos(roll)
        with g.lvl(1):
            for (za, zb, yb) in ((-0.40, -0.34, -0.04), (0.15, 0.21, 0.010)):
                boxr(g, bx - 0.03, bx + 0.03, yb, by + 0.006, za, zb, None, PAINT, bev=0.004)
    # Kovan ve bakla siperi: silahların altında arkaya ve aşağı kıvrılan sac (boşlar ayağa doğru düşer; r_09)
    sweep(g, [(0, -0.04, 0.12), (0, -0.075, 0.03), (0, -0.105, -0.07), (0, -0.122, -0.15), (0, -0.126, -0.20)],
          [(-0.002, -0.30), (0.002, -0.30), (0.002, 0.30), (-0.002, 0.30)], None, PAINT, up=(1, 0, 0))
    with g.lvl(1):
        for s in (1, -1):
            box(g, (s * 0.315, -0.06, 0.04), (0.035, 0.04, 0.05), None, PAINT, bev=0.003)
    # Kalkan: ön levha (altı önde, üstü geride; 0,84 m), üç namlu deliği ve yakaları, üst kenarda ortanın solunda nişangâh
    # yarığı (r_11); yanlarda dik, paralel iki kanat (r_08, r_10: tepeden dikdörtgen, yandan tam dikdörtgen kutu, r_02)
    Mf = H.plane_M((0, -0.02, 0.57), (1, 0, 0), (0, 0.30, -0.06))
    Lv = math.hypot(0.30, 0.06)
    outer = [(-0.42, 0), (0.42, 0), (0.42, Lv), (0.155, Lv), (0.155, Lv - 0.092), (0.035, Lv - 0.092), (0.035, Lv), (-0.42, Lv)]
    vb = 0.15 / 0.9806
    holes = [circle(gx, vb, 0.0375, 14)[::-1] for gx in (GX, 0.0, -GX)]
    plate3(g, Mf, outer, holes, t=0.010)
    Nf = (Mf.to_3x3() @ Vector((0, 0, 1))).normalized()
    with g.lvl(1):
        for gx in (GX, 0.0, -GX):
            c = Mf @ Vector((gx, vb, 0.0))
            H.lathe_o(g, tuple(c), tuple(Nf), [(0.048, 0.0), (0.048, 0.02)], 'rad', None, PAINT, n=16)
            H.disc(g, tuple(c + Nf * 0.02), tuple(Nf), 0.048, None, PAINT, n=16, r0=0.031)
            H.lathe_o(g, tuple(c), tuple(Nf), [(0.031, 0.02), (0.031, 0.0)], 'rad-', None, PAINT, n=16)
            H.weld(g, [tuple(Mf @ Vector((gx + 0.049 * math.cos(a), vb + 0.049 * math.sin(a), 0.001))) for a in
                       [2 * math.pi * k / 12 for k in range(13)]], 0.004)
    for s in (1, -1):
        P3 = [(s * 0.42, -0.02, 0.57), (s * 0.42, -0.02, -0.35), (s * 0.42, 0.28, -0.35), (s * 0.42, 0.28, 0.51)]
        H.slab(g, P3, (s, 0, 0), 0.010)
        H.weld(g, [(s * 0.4205, -0.02, 0.566), (s * 0.4205, 0.28, 0.506)], 0.006)
        # Kanadı beşiğe bağlayan iki dirsek (muylunun önünde ve gerisinde, kolun üstünden geçer), dışta cıvata başları
        ka, kb = sorted((s * 0.345, s * 0.41))
        for (yb, zb) in ((0.13, 0.15), (0.15, -0.20)):
            with g.lvl(1):
                boxr(g, ka, kb, yb - 0.015, yb + 0.015, zb - 0.025, zb + 0.025, None, PAINT, bev=0.003)
            for dz in (-0.013, 0.013):
                H.nut(g, (s * 0.42, yb, zb + dz), (s, 0, 0), 0.016)
        RUST_SRC.append((PW((s * 0.42, 0.15, -0.20)), 0.03, 0.15))
        RUST_SRC.append((PW((s * 0.42, 0.28, 0.51)), 0.03, 0.20))
    # Dürbün (ortadaki silahın solunda; objektifi kalkanın yarığına bakar) ve halka nişangâh (yarığın içinde, r_11)
    scope(g, (0.095, 0.245, -0.42), (0.095, 0.245, -0.02), 0.022)
    with g.lvl(1):
        boxr(g, 0.04, 0.12, 0.165, 0.226, -0.27, -0.17, None, PAINT, bev=0.004)
        ring_sight(g, (0.095, 0.245, 0.517), 0.045, rings=2, spokes=4, post=0.012)
    # Tutamaklar: beşiğin arkasında iki yana uzanan kabzalar (r_10), tetik kolları; taşıyan çubuk
    cylp(g, (-0.30, 0.0, -0.50), (0.30, 0.0, -0.50), 0.016, STEEL_C, STEEL, n=10)
    for s in (1, -1):
        cylp(g, (s * 0.333, -0.01, -0.44), (s * 0.30, 0.0, -0.50), 0.014, STEEL_C, STEEL, n=8)
        cylp(g, (s * 0.30, 0.0, -0.50), (s * 0.43, 0.0, -0.50), 0.021, BLACK_C, BLACK, n=10)
        sphere(g, (s * 0.43, 0.0, -0.50), 0.022, BLACK_C, BLACK, n=10, m=5)
        with g.lvl(1):
            lever(g, (s * 0.33, 0.012, -0.49), (s * 0.355, 0.03, -0.47), 0.005, col=BRIGHT_C, cls=BRIGHT)
        WEAR_SRC.append((PW((s * 0.37, 0.0, -0.50)), 0.06))
    WEAR_SRC.append((PW((0.095, 0.245, -0.44)), 0.05))


# ================================================================ namlular (recoil; PITCH'e göre)
def oblique_tube(g, z0, z1, r, cut, axis_dir, n=16, col=MG_C, cls=STEEL, fork=False):
    """Ucu kesik boru (ağızlık): z0..z1. fork=False: axis_dir yönündeki kenar en uzun (z1), karşısı cut kadar kısa (eğik kesik).
    fork=True: axis_dir ve karşısında iki dil, aralarında cut derinliğinde V (çatal). Dibi açık (bileziğin içinde), içi delikli."""
    bm = bmesh.new()
    A, B, Ai, Bi = [], [], [], []
    ri = r * 0.72
    for k in range(n):
        a = 2 * math.pi * k / n
        cx, cy = math.cos(a), math.sin(a)
        d = cx * axis_dir[0] + cy * axis_dir[1]
        zt = z1 - cut * ((1.0 - abs(d)) if fork else (0.5 - 0.5 * d))
        A.append(bm.verts.new((r * cx, r * cy, z0)))
        B.append(bm.verts.new((r * cx, r * cy, zt)))
        Ai.append(bm.verts.new((ri * cx, ri * cy, z0 + 0.012)))
        Bi.append(bm.verts.new((ri * cx, ri * cy, zt)))
    for k in range(n):
        j = (k + 1) % n
        bm.faces.new((A[k], A[j], B[j], B[k]))
        bm.faces.new((B[k], B[j], Bi[j], Bi[k]))
        bm.faces.new((Bi[k], Bi[j], Ai[j], Ai[k]))
    bm.faces.new(Ai)
    g.put(bm, col, cls)


def barrels(g):
    if CAL != 15:
        # MG 151/20: namlu 1.104 mm ([WMG]; [TTT30] 43 1/2 in), kama ucu yerel z 0,186'da (gövdenin içinde), ağız 1,29'da: silah
        # boyu tampon ucundan (−0,478) 1,768 m ([TTT30] 69 5/8 in, [WMG] 1.766 mm). Kalkandan ağza neredeyse düz, hafif incelen boru
        # (r_19); ağızda 15 mm'likten kalın ([TTT30]: "ön ucunda biraz daha kalın") ~4,6 cm'lik bilezik, 20 mm ağız deliği; ağızlık
        # ve kelepçe yok ([OTW]: eğik kesik ağızlık yalnız 15 mm'de; r_18, r_19 ağızlar düz)
        for gx in (GX, 0.0, -GX):
            with g.at(Tr(gx, 0.13, 0)):
                lathe(g, (0, 0, 0), 'z', [(0.026, 0.44), (0.026, 0.66), (0.0225, 0.74), (0.0208, 0.95), (0.0196, 1.228),
                                          (0.0228, 1.236), (0.0228, 1.282), (0.0214, 1.29), (0.0105, 1.29), (0.0, 1.272)],
                      MG_C, STEEL, n=12)
        return
    for (gx, roll) in ((GX, -math.radians(35)), (0.0, None), (-GX, math.radians(35))):
        with g.at(Tr(gx, 0.13, 0)):
            # Namlu: kalkanın ~0,25 m önüne dek kalın (r_02), sonra incelir; ağzın ~0,30 m gerisinde iki kulaklı kelepçe
            if roll is not None:
                lathe(g, (0, 0, 0), 'z', [(0.026, 0.44), (0.026, 0.80), (0.021, 0.83), (0.019, 1.00), (0.0175, 1.365)], MG_C, STEEL, n=12)
                # Eğik kesik kısa ağızlık (yalnız 15 mm dış silahlarda; [PT]: "bevelled muzzle"; r_02 yandan sivri, ~0,15 m), uzun
                # dudağı silahın (35° yatık) üst yanında, dibinde bilezik
                oblique_tube(g, 1.36, 1.51, 0.024, 0.09, (-math.sin(roll), math.cos(roll)))
                cylp(g, (0, 0, 1.355), (0, 0, 1.385), 0.028, MG_C, STEEL, n=14)
                zc = 1.21
            else:
                lathe(g, (0, 0, 0), 'z', [(0.026, 0.44), (0.026, 0.80), (0.021, 0.83), (0.019, 1.00), (0.0165, 1.385), (0.020, 1.39),
                                          (0.020, 1.44), (0.010, 1.44), (0.0, 1.43)], MG_C, STEEL, n=12)
                zc = 1.14
            cylp(g, (0, 0, zc - 0.012), (0, 0, zc + 0.012), 0.0245, MG_C, STEEL, n=14)
            with g.lvl(1):
                for sy in (1, -1):
                    box(g, (0, sy * 0.031, zc), (0.012, 0.016, 0.022), MG_C, STEEL, bev=0.002)


# ================================================================ aletler
def tools(g):
    """Sağ üst yan levhada kürek (önde) ve kazma (arkada), kelepçeli."""
    s = -1
    n = XV(s, N_UP)

    def on(y, z):
        return Vector((s * xup(y), y, z))
    H.shovel(g, tuple(on(1.54, 1.30) + n * 0.012), (0, 0, -1), tuple(n), L=1.08)
    for zz in (0.95, 0.42):
        H.clamp(g, tuple(on(1.54, zz)), tuple(n), (0, 0, 1))
    H.pickaxe(g, tuple(on(1.56, -1.30)), (0, 0, 1), tuple(n), L=0.90)
    for zz in (-1.05, -0.62):
        H.clamp(g, tuple(on(1.56, zz)), tuple(n), (0, 0, 1))
    RUST_SRC.append((tuple(on(1.54, 0.95)), 0.03, 0.18))
    RUST_SRC.append((tuple(on(1.56, -0.62)), 0.03, 0.18))


# ================================================================ kurulum
def build(g):
    del RUST_SRC[:]
    del WEAR_SRC[:]
    h = H.HT(tx=0.825, tw=0.28, pitch=0.14, t_in=0.025, t_out=0.025, pad=(0.20, 0.09, 0.035), horn=(0.07, 0.03, 0.07), R=0.29,
             wy=0.29 + 0.025 + 0.025 + 0.035 - 0.002, disc_w=0.05, planes={'A': (0.105, -0.105), 'B': (0.04, -0.04)},
             stations=[(-0.17, 'A'), (0.20, 'B'), (0.57, 'A'), (0.95, 'B'), (1.30, 'A'), (1.74, 'B')],
             sprocket=(2.37, 0.45, 0.27, 12), idler=(-0.61, 0.50, 0.27), kappa=0.5, arm_x=0.645, pivot_x=0.49, hub_to=0.52)
    with g.part('base'):
        hull(g)
        bonnet(g)
        for s in (1, -1):
            side(g, s)
        exhaust(g)
        front(g)
        rear(g)
        interior(g)
        pedestal(g)
        tools(g)
        for s in (1, -1):
            H.running_gear(g, h, s, detail=True, idler_arm=(0.49, 0.53, -0.38), web=dict(inset_low=h.t_in + 0.004))
        print('SDKFZ251 palet: %d bakla, adım %.4f, çevre %.3f, üst temas %s' % (h.n_links, h.loop_len / h.n_links, h.loop_len,
                                                                              [round(p.x, 2) for p in h.top_contacts]))
    with g.part('yaw'):
        yaw(g)
    with g.part('pitch'):
        cradle(g)
    with g.part('recoil'):
        barrels(g)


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

    def nearish(hx, tol=0.035):
        """Rengi hx ile orantılı (desen ya da dikiş yalnız parlaklığını değiştirmiş) yüzler ve oranı."""
        ref = np.maximum(lin(hx), 1e-4)
        r = C / ref
        rm = r.mean(-1)
        ok = np.all(np.abs(r - rm[..., None]) < tol * np.maximum(rm, 0.3)[..., None], axis=-1) & (rm > 0.55) & (rm < 1.45) & cov
        return ok, rm

    def h3(ix, iy, iz, sd):
        hh = (ix * 73856093) ^ (iy * 19349663) ^ (iz * 83492791) ^ (sd * 2654435761)
        hh = (hh ^ (hh >> 13)) * 1274126177
        return ((hh ^ (hh >> 16)) & 0xFFFF).astype(np.float32) / 65535.0

    ax_ = np.abs(x)
    # Gövdenin içi (savaş bölmesi ve kabin): kesit içinde, arka levhanın önünde, ön bölmenin arkasında
    xin = np.where(y < WY, BX + (y - BY) * (WX - BX) / (WY - BY), WX - (y - WY) * (WX - TX) / (TY - WY))
    inside = (ax_ < xin - 0.015) & (y > FL - 0.02) & (y < TY + 0.003) & (z > -1.62 + (TY - y) * T25 + 0.02) & (z < 1.94)
    nb, rb = nearish(BOYA)
    ni, ri_ = nearish(INT_C)
    ntr, _ = nearish(H.TRACK_C, 0.05)
    ntw, _ = nearish(H.TRACKW_C, 0.05)
    nmf, _ = nearish(H.MUF_C, 0.05)
    nb &= PAINTc
    ni &= PAINTc
    # ---- fabrika kamuflajı (gövdenin dışı ve kalkan): çapraz akan yumuşak bantlar, kenarda 3–5 cm püskürtme geçişi, ince toz
    camo = nb & (((pid == ID_B) & ~inside) | (pid == ID_P))
    xs, zs = x + 0.32 * y, z - 0.40 * y
    Fg = fbm(xs * 1.55 + 3.1, y * 2.1 + 1.7, zs * 1.55 + 8.2, 3)
    Fb = fbm(xs * 1.45 + 17.3, y * 2.0 + 6.6, zs * 1.45 + 2.9, 3)
    sp = fbm(x * 55 + 1.1, y * 55 + 2.2, z * 55 + 3.3, 2)
    wob = 0.025 * (fbm(x * 9 + 4, y * 9, z * 9 + 2, 2) - 0.5)
    gm = ss(0.585 - 0.016, 0.585 + 0.016, Fg + wob)
    bm_ = ss(0.60 - 0.016, 0.60 + 0.016, Fb + wob)
    eg = np.exp(-((Fg + wob - 0.585) / 0.03) ** 2)
    eb = np.exp(-((Fb + wob - 0.60) / 0.03) ** 2)
    gm = np.clip(np.maximum(gm, eg * (sp > 0.63) * 0.85), 0, 1)
    bm_ = np.clip(np.maximum(bm_, eb * (sp > 0.66) * 0.85), 0, 1) * (1 - gm)
    rs = rb[..., None]
    shade = (0.93 + 0.14 * P.n2)[..., None]
    Cg, Cb, Cy = lin(OLIV) * rs * shade, lin(ROTB) * rs * shade, lin(BOYA) * rs
    C = np.where(camo[..., None], P.mix(P.mix(C, Cb, bm_), Cg, gm), C)
    # (19.8.1944'ün fabrika "Hinterhalt" benekleri yok: bu kalkanlı öncü araç o emirden önce yapıldı; bantları birlik püskürttü)
    # ---- iç: dışla aynı Dunkelgelb (albümde iç yüzler dış kadar açık: r_09, r_10, r_11), aşağıya doğru kir ve yağ lekesi; üst
    # kenardan içe taşan kamuflaj püskürtmesi (yalnız savaş bölmesi), dipte toz ve ayak izi
    ri3 = ri_[..., None]
    Ci = lin(BOYA) * ri3 * (0.90 + 0.10 * P.n2)[..., None]
    grime = ss(1.45, 0.55, y) * (0.35 + 0.45 * fbm(x * 5 + 3, y * 9, z * 5 + 1, 3))
    Ci = P.mix(Ci, lin(0x7A6C55) * ri3, np.clip(grime, 0, 0.6))
    ov = ss(1.64, 1.80, y + 0.05 * (fbm(x * 20, y * 20, z * 20, 2) - 0.5)) * (1 - ss(1.80, 1.95, z))
    Cov = P.mix(P.mix(Ci, lin(ROTB) * ri3, bm_), lin(OLIV) * ri3, gm)
    C = np.where(ni[..., None], P.mix(Ci, Cov, ov * 0.85), C)
    flo = inside & (y < 0.62) & cov
    foot = fbm(x * 6 + 2, y * 6, z * 6 + 1, 3) * ss(0.62, 0.50, y)
    C = np.where(flo[..., None], P.mix(C, lin(0x6E6150), np.clip(foot * 0.9, 0, 0.65)), C)
    # Dönen kısımda ve kundak ayağında nişancının ayak ve diz izleri (aşınmış boya)
    knee = cov & np.isin(pid, [ID_B, ID_Y]) & (ax_ < 0.32) & (np.abs(z) < 0.5) & (y < 1.3) & PAINTc
    kn = np.clip((fbm(x * 12, y * 12, z * 12, 3) - 0.55) / 0.2, 0, 1) * ss(1.3, 0.6, y) * 0.5
    C = np.where(knee[..., None], P.mix(C, lin(PRIMER), kn), C)
    # ---- egzoz isi: çıkıştan dışa, geriye ve yukarı yelpaze
    ex, ey, ez = EXHAUST
    dz_ = np.where(z < ez, (z - ez) * 0.42, (z - ez) * 2.6)
    dsoot = np.sqrt(dz_ ** 2 + ((y - ey) * np.where(y > ey, 1.3, 2.4)) ** 2 + ((x - ex) * 1.6) ** 2)
    soot = np.clip(1 - dsoot / 0.55, 0, 1) ** 1.4 * (0.6 + 0.4 * fbm(x * 14, y * 14, z * 14, 3)) * (x > 0.6) * cov
    C = P.mix(C, lin(0x1C1A16), np.clip(soot * 0.8, 0, 0.85))
    P.GL = P.GL * (1 - 0.6 * soot)
    # Susturucu: ısıdan yanmış boya, pas, kurum
    mn = fbm(x * 18 + 5, y * 18, z * 18 + 2, 3)
    mc = P.mix(lin(0x5B3B26), lin(0x2A221C), ss(0.4, 0.7, mn))
    mc = P.mix(mc, lin(0x7A4A2A), ss(0.62, 0.8, fbm(x * 40, y * 40, z * 40, 2)) * 0.7)
    C = np.where(nmf[..., None], mc, C)
    P.GL = np.where(nmf, P.GL - 0.08, P.GL)
    # ---- palet: paslı döküm çelik, aralarda çamur; kılavuz dişinin ucu ve pim gözü parlamış
    tn = fbm(x * 25 + 3, y * 25, z * 25 + 7, 3)
    tc = P.mix(lin(0x4A3D32), lin(0x6E4B2E), ss(0.35, 0.75, tn))
    C = np.where(ntr[..., None], tc, C)
    C = np.where(ntw[..., None], P.mix(lin(0x8C8B86), lin(0x5A4C3E), ss(0.55, 0.85, tn)), C)
    P.GL = np.where(ntw, P.GL + 0.35, P.GL)
    # ---- yürüyüş takımı ve alt gövde: çamur. Tekerlerin alt yarısında kalın, ıslak koyu çamur; üst sınırında kurumuş açık
    # kabuk; üstünde kamuflaj tozun altından görünür (r_39: bantlar tekerlerin üstünden de geçer). Delik kenarında, göbekte ve
    # kolda birikmiş çamur (kuytu); palette baklaların arasında. Ön tekerlerde ve çamurluk altında da aynı.
    mudN = fbm(x * 7 + 1, y * 7 + 3, z * 7 + 5, 3)
    fineN = fbm(x * 30, y * 30, z * 30, 2)
    mcol = P.mix(lin(MUD), lin(0x6B5E48), ss(0.3, 0.8, fineN))
    wet = P.mix(lin(0x3B3126), lin(MUD), ss(0.3, 0.75, fineN))
    dry = P.mix(lin(0x7B6C55), lin(0x948468), ss(0.4, 0.8, fineN))
    rg = cov & (ax_ > 0.60) & (y < 0.88) & (z < 2.80) & (z > -1.0) & ~inside
    fw_ = cov & (ax_ > 0.55) & (y < 1.0) & (z > 3.15) & (z < 4.25) & ~inside
    rgm = rg | fw_
    ml = np.where(fw_, 0.40, 0.31) + 0.17 * (mudN - 0.5) + 0.06 * (fbm(x * 3 + 4, y * 1.5, z * 3 + 7, 2) - 0.5)
    below = ss(ml + 0.035, ml - 0.035, y)
    crust = np.exp(-((y - ml - 0.03) / 0.04) ** 2) * (fineN > 0.38) * (1 - below)
    cavm = np.clip((0.95 - P.AO) / 0.45, 0, 1) * ss(0.88, 0.30, y)
    amt = np.clip(np.maximum(below * (0.78 + 0.22 * mudN), 0.85 * cavm), 0, 0.93)
    amt = np.where(ntr | ntw, np.maximum(amt, 0.45 * (mudN > 0.42)), amt)
    # Islaklık: çizginin hemen altında kurumuş açık kabuk, aşağı (palete) doğru ıslak koyu çamur; kuytuda hep ıslak
    depth = ss(ml - 0.01, ml - 0.22, y)
    wetk = np.clip(0.2 + 0.65 * depth + 0.35 * (mudN - 0.5) + 0.5 * cavm, 0, 1)
    Cm = P.mix(dry, wet, wetk)
    C = np.where(rgm[..., None], P.mix(C, Cm, amt), C)
    C = np.where(rgm[..., None], P.mix(C, dry, 0.6 * crust), C)
    P.H = np.where(rgm, P.H + 0.0009 * (amt + crust) * (mudN - 0.35), P.H)
    P.GL = np.where(rgm, P.GL * (1 - 0.65 * np.clip(amt + crust, 0, 1)), P.GL)
    # Kalın çamur toprak sınıfına geçer: çalıştırıcının tozu, boya aşınması ve sıçrama onun üstüne binmez, toprak gibi
    # topaklanır (çalıştırıcı toprağı ~14 cm'lik lekelerle ±%28 oynatır). Parlamış bakla yüzleri (pim gözü, diş ucu) çelik kalır.
    cake = rgm & (below * amt > 0.45) & ~ntw
    P.cls[cake] = P.K.EARTH
    P.GL = np.where(cake, 0.03 + 0.17 * wetk * (fineN > 0.45), P.GL)
    low = cov & ~rgm & (y < 0.75) & ~inside
    sp2 = ss(0.75, 0.25, y) * (fbm(x * 11 + 2, y * 11, z * 11, 3) > 0.48)
    C = np.where(low[..., None], P.mix(C, mcol, np.clip(sp2 * 0.6, 0, 0.6)), C)
    # Çamurluk ve sandık altlarında yukarı sıçramış çamur (palete yakın)
    under = cov & ~inside & (P.ny < -0.5) & (ax_ > 0.7) & (y < 1.0)
    C = np.where(under[..., None], P.mix(C, mcol, 0.55 * (0.5 + 0.5 * mudN)), C)
    # ---- el değen yerler: aşınmış boya, astar, parlamış metal (yalnız boyalı yüzlerde)
    for (pc, rad) in WEAR_SRC:
        d_ = np.sqrt((x - pc[0]) ** 2 + (y - pc[1]) ** 2 + (z - pc[2]) ** 2)
        w_ = np.clip(1 - d_ / rad, 0, 1) * (0.5 + 0.5 * P.hi) * cov * PAINTc
        C = P.mix(C, P.mix(lin(PRIMER), lin(0x77797A), ss(0.5, 0.9, w_)), np.clip(w_ * 1.2, 0, 0.8))
        P.GL = P.GL + 0.25 * w_
    # ---- pas akıntısı (menteşe, kilit, cıvata altından), dik yüzlerde
    vert = cov & (np.abs(P.ny) < 0.55)
    for (pc, wdt, L) in RUST_SRC:
        dy = pc[1] - y
        hx = np.sqrt((x - pc[0]) ** 2 + (z - pc[2]) ** 2)
        st = fbm(x * 30 + pc[0] * 7, y * 3, z * 30 + pc[2] * 7, 2)
        m_ = vert & (dy > -0.01) & (dy < L) & (hx < wdt * (0.6 + 0.8 * st)) & (hx < 0.25)
        a_ = np.clip(1 - dy / L, 0, 1) ** 1.3 * (st > 0.42) * 0.55
        C = np.where(m_[..., None], P.mix(C, lin(RUST) * (0.8 + 0.4 * P.hi[..., None]), a_), C)
    # ---- öbür namluların ağzında is (çalıştırıcı yalnız TIP'e koyar), kalkanın önünde namlu deliklerinin çevresinde is
    mp = np.isin(pid, [ID_P, ID_R])
    for t in TIPS:
        if tuple(t) == tuple(TIP):
            continue
        tw = (t[0] + PITCH[0], t[1] + PITCH[1], t[2] + PITCH[2])
        d_ = np.sqrt((x - tw[0]) ** 2 + (y - tw[1]) ** 2 + (z - tw[2]) ** 2)
        so = np.clip(1 - d_ / SOOT, 0, 1) ** 1.5 * mp * (0.7 + 0.3 * P.n2)
        C = P.mix(C, lin(0x17150F), 0.85 * so)
    for t in TIPS:
        tw = (t[0], t[1] + PITCH[1], 0.96)
        d_ = np.sqrt((x - tw[0]) ** 2 + (y - tw[1]) ** 2 + (z - tw[2]) ** 2)
        so = np.clip(1 - d_ / 0.12, 0, 1) ** 1.5 * mp * (P.nz > 0.5)
        C = P.mix(C, lin(0x2A2620), 0.5 * so)
    P.C = C
