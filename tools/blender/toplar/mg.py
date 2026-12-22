# Browning M2 12,7 mm su soğutmalı (esnek) makineli tüfek, cal .50 M2 üç ayaklı uçaksavar kaidesinde: ayrıntılı model (2026-12-19).
# Kaynaklar (S/hava/ref/mg, kaynak.txt): TM 9-226 (1940) par. 5 (M2 kaidesindeki tüfekte tutamak yok: esnek arka levha D35272;
#   kaidenin tetik koluyla yan levha tetiğinden ateşlenir; soldan besleme), par. 7 (kaide), par. 25c(1) (zeytin yeşili boya),
#   şekil 1 (tüfek, sağdan), 3 ve 4 (0° ve en yüksek açı), 5 (Levha A: ölçekli yan çizim, 688 px/m), 6 (beşik sağdan, üstten,
#   soldan), 10 (nişangâhlar), 21 (parçalar), 32 (su sandığı M3); veri tablosu: ateş hattı 49 in (1,245 m), yükseliş
#   −15°…+68,75°, tüfek 65,93 in (45 in namlu). Fotoğraflar: Oujda 1943 (önden: sandık, kuşak, iki hortum), Tulagi 1942
#   (sağ arkadan: torba, hortumlar), 1945 (tüfek).
# Düzen (oyun ekseni: +x nişancının solu, y yukarı, z namlu):
#   Sol (+x): mermi sandığı M2 (dış yarısı D biçimli ve göbekli, iç yarısı dikdörtgen, katlanır kulplu) beşiğin sol yanağındaki
#     merdiven askıda; kuşak sandığın üstünden besleme yoluna; yanakta yan levha tetiği kutusu (zincirli kapak) ve tetik çubuğu.
#   Sağ (−x): nişangâh desteği (yassı çubuk kafes), ön nişangâh kutusu ve halka-artı ön nişangâh, arka nişangâh (döner disk,
#     lastik göz kapağı), kutudan beşiğe iki esnek mil; boş halka oluğu ve muylu ucundaki bez torba; yuvarlak yanakta yay oluk,
#     kelepçe cıvatası ve sarkan kolu; gövdenin sağında doldurma sürgüsü; ceketin üst ve alt rakorlarından iki su hortumu.
#   Arka: C dayanağı (kauçuk kavrama), tetik kolu (27), emniyet (29), geri tepme düzeneği. Ön: ceket yatağı sürgüsü (7),
#     menteşeli kapak (8), kelebek somun (9), iki kılavuz silindir.
# Beşik tek kapalı gövde (iki yanak arası dolu): ince yanaklar uzak görünüşte çöküyordu (aa76 dersi). Gerçekte çatal kolları
#   yanakların içinde kalır, burada beşiğin içinde gizli; muylu pimi dönen kısımda (yaw), beşik onun çevresinde döner.
# Hareketli bağlantı yerine eş eksen (muylu ekseni): oluk ağzı (pitch) ile torba yakası (yaw); iki hortumun eksendeki kısa düz
#   kısımları ve üstlerindeki birleşim rakorları (yaw). Su sandığı dönen kısımda (hortumlar başka türlü bağlanamaz).
# Parçalar: base (kaide borusu, taban halkası, kilit halkaları, kanca, üç ayak, yerde iki yedek sandık, boş kovan ve halkalar),
#   yaw (muylu başı, pim ve somunlar, kelepçe, torba, su sandığı, hortumların sarkan kısımları), pitch (beşik, sürgü, kılavuzlar,
#   dayanak, tetik, nişangâhlar, mermi sandığı ve kuşak, oluk, hortumların ceket tarafı ve tüfeğin kendisi: oyun bu topta geri
#   tepme oynatmaz, yükselen her şey pitch'te; recoil boş).
# Somun ve perçinler kendi işlevlerimizle (nut, rv: aa76'dan).
import random
from toplar_kit import *

BOYA = 0x5A5C38        # zeytin yeşili (TM 9-226 par. 25c(1): "olive-drab"); oyunun rengi (structures.ts GUN_PAINT mg: od)
WEAR = 1.0             # sahada yıpranmış
PITCH = (0.0, 1.115, 0.0)   # muylu: kaide ekseninin üstünde, ateş hattının 0,13 m altında (şekil 3/4 dönme merkezi)
TIP = (0.0, 0.13, 1.135)    # ceket ön kapağının ucu (tüfek 1,675 m; arka levha z' −0,47)
ELEV = (-15.0, 68.75)       # TM 9-226 veri tablosu
BEVEL = 0.004
SOOT = 0.30
LOD_TRIS = (18000, 3200)    # orta görünüşte somun ve perçinler, uzakta kuşağın üst yarısı kalır

TY = PITCH[1]
BY = 0.13              # ateş hattı muylunun üstünde
GUNC = 0x37393A        # tüfek: parkerize koyu çelik
PIN_C = 0x3E4042
RUBC = 0x1E1F1F        # hortum
CANV = 0x6A6544        # torba: zeytin rengi bez
BLK = 0x1B1C1D
UP, DOWN = (0, 1, 0), (0, -1, 0)
CR_R = 0.145           # beşiğin yuvarlak alt kısmı (muylu çevresinde)
CR_TOP = 0.085         # beşik üst kenarı (gövde bunun üstünde oturur)
CR_BOT = 0.030         # beşik kuyruğunun alt kenarı (68,75°'de kaide başlığının üstünden geçer)
CR_REAR = -0.58
CR_X = 0.070           # beşik dış yüzü
RX = 0.0525            # gövde yarı eni
R_BOT, R_TOP = 0.060, 0.178     # gövde altı ve üstü (muyluya göre)
R_FRONT, R_BACK = 0.045, -0.448  # gövde (muylu bloğu hariç) ön ve arka yüzü
J_R = 0.064            # ceket yarıçapı
J_SLEEVE = 0.068
FX = -0.115            # nişangâh desteği düzlemi
FEED = (-0.11, 0.04)   # besleme yolu (z'): fişek dibi −0,105, ucu +0,033
CART_Z = -0.105
CH_Z = -0.036          # mermi sandığının ortası (besleme yoluna hizalı)
LEG_TH = (0.0, 120.0, -120.0)   # ayaklar: biri namlunun altında öne, ikisi arkaya (şekil 3, 4)
WC_C = Vector((-1.519, 0.0, 0.807))   # su sandığı (yaw): sağ önde, ayak uçlarının dışında
HOSE = {'A': 0.0150, 'B': 0.0125}    # hortum yarıçapları: A büyük (ceketten sandığa), B küçük (pompadan cekete)


def lerp(a, b, t):
    return a + (b - a) * t


def nut(g, c, normal, s, h=None, col=None, cls=PAINT, washer=True, lvl=2):
    """Altıgen somun ya da cıvata başı (aa76): c yüzeyde, normal dışa; s anahtar ağzı."""
    h = h or s * 0.55
    base = h * 0.24 if washer else 0.0
    with g.at(Tr(*c) @ frame(normal)):
        if washer:
            cyl(g, (0, 0, base / 2), s * 0.82, base, 'z', col, cls, n=12, lvl=lvl)
        cyl(g, (0, 0, base + h / 2), s / math.sqrt(3), h, 'z', col, cls, n=6, lvl=lvl, bev=s * 0.06)


def rv(g, c, normal, r, col=None, cls=PAINT, lvl=2):
    """Yuvarlak başlı perçin (hafif: 6 kenar)."""
    lathe(g, (0, 0, 0), 'z', [(r, 0.0), (r * 0.8, r * 0.38), (0.0, r * 0.62)], col, cls, n=6, M=Tr(*c) @ frame(normal), lvl=lvl)


def rv_line(g, p0, p1, n, normal, r, col=None, cls=PAINT, lvl=2):
    p0, p1 = Vector(p0), Vector(p1)
    for k in range(n):
        rv(g, tuple(p0.lerp(p1, k / max(1, n - 1))), normal, r, col, cls, lvl)


class Drop:
    """Kitin biçimini kurar, verilen yönlere bakan düz yüzlerini atarak ekler (aa76): gövdeye yaslanan yüz pişmede kararmasın."""

    def __init__(self, g, *dirs):
        self._g, self._dirs = g, [Vector(d) for d in dirs]

    def __getattr__(self, name):
        return getattr(self._g, name)

    def put(self, bm, *a, **k):
        bm.normal_update()
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if any(f.normal.dot(d) > 0.95 for d in self._dirs)], context='FACES')
        self._g.put(bm, *a, **k)


def smooth(pts, k=4):
    """Catmull-Rom ile sıklaştırılmış yol (hortum, mil, dayanak)."""
    P = [Vector(p) for p in pts]
    out = []
    for i in range(len(P) - 1):
        p0 = P[i - 1] if i > 0 else P[i] * 2 - P[i + 1]
        p1, p2 = P[i], P[i + 1]
        p3 = P[i + 2] if i + 2 < len(P) else P[i + 1] * 2 - P[i]
        for s in range(k):
            t = s / k
            t2, t3 = t * t, t * t * t
            out.append(0.5 * ((p1 * 2) + (p2 - p0) * t + (p0 * 2 - p1 * 5 + p2 * 4 - p3) * t2 + (p1 * 3 - p0 - p2 * 3 + p3) * t3))
    out.append(P[-1])
    return out


def loft(g, rings, col=None, cls=PAINT, pat=None, lvl=None):
    """Eşit noktalı halkalar arasında kapalı yüzey (uçlar düz kapak)."""
    bm = bmesh.new()
    R = [[bm.verts.new(tuple(p)) for p in ring] for ring in rings]
    n = len(rings[0])
    for i in range(len(R) - 1):
        for k in range(n):
            k2 = (k + 1) % n
            bm.faces.new((R[i][k], R[i][k2], R[i + 1][k2], R[i + 1][k]))
    bm.faces.new(R[0][::-1])
    bm.faces.new(R[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    g.put(bm, col, cls, pat, lvl=lvl)


def at_phi(R, ph):
    """Muylu ekseni çevresinde açı (derece; 0 arka, 90 üst, 180 ön, 270 alt) → (z, y) göreli."""
    p = math.radians(ph)
    return (-R * math.cos(p), R * math.sin(p))


def arc_pts(R, f0, f1, n):
    return [at_phi(R, lerp(f0, f1, k / n)) for k in range(n + 1)]


def flatbar(g, p0, p1, w, t, x0, col=None, cls=PAINT, lvl=None):
    """Yassı çubuk: (z, y) düzleminde p0→p1, eni w, kalınlığı t (x'te x0 ortalı)."""
    (za, ya), (zb, yb) = p0, p1
    L = math.hypot(zb - za, yb - ya)
    phi = math.atan2(yb - ya, zb - za)
    box(g, (x0, (ya + yb) / 2, (za + zb) / 2), (t, w, L), col, cls, M=Rx(-phi), bev=0.002, lvl=lvl)


def build(g):
    base(g)
    yaw(g)
    pitch(g)
    recoil(g)


# ================================================================ mermi
CASE = [(0.0, 0.0), (0.0101, 0.0), (0.0101, 0.005), (0.0092, 0.078), (0.0072, 0.086), (0.0072, 0.099), (0.0, 0.099)]
BUL = [(0.0, 0.097), (0.0066, 0.097), (0.0066, 0.110), (0.0048, 0.126)]
BTIP = [(0.0048, 0.126), (0.0, 0.138)]


def cartridge(g, p, d, tip=BLK, lvl=None, n=6, split=False):
    """.50 BMG fişeği (12,7 × 99): pirinç kovan, bakır gömlekli mermi, boyalı uç (AP siyah, izli kırmızı). p dip, d ileri yön.
    split: kovanın ve merminin üst yarısı her görünüşte, alt yarısı ve uç yalnız yakın ve orta görünüşte (kuşak uzak görünüşte
    sandığın üstünde pirinç kalsın; yoksa altındaki AO'su kara kapak açığa çıkıyordu)."""
    M = Tr(*p) @ frame(Vector(d))
    if split:
        h = n // 2
        for a0, a1, lv in ((0.0, math.pi, lvl), (math.pi, 2 * math.pi, 1)):
            lathe(g, (0, 0, 0), 'z', CASE, BRASS_C, BRASS, n=h, M=M, lvl=lv, a0=a0, a1=a1)
            lathe(g, (0, 0, 0), 'z', BUL, COPPER_C, COPPER, n=h, M=M, lvl=lv, a0=a0, a1=a1)
        lathe(g, (0, 0, 0), 'z', BTIP, tip, PAINT, n=n, M=M, lvl=1)
        return
    lathe(g, (0, 0, 0), 'z', CASE, BRASS_C, BRASS, n=n, M=M, lvl=lvl)
    lathe(g, (0, 0, 0), 'z', BUL, COPPER_C, COPPER, n=n, M=M, lvl=lvl)
    lathe(g, (0, 0, 0), 'z', BTIP, tip, PAINT, n=n, M=M, lvl=lvl)


def spent_case(g, p, yaw_a, tilt, lvl=2):
    """Yerde boş kovan (ağzı açık)."""
    d = Vector((math.sin(yaw_a) * math.cos(tilt), math.sin(tilt), math.cos(yaw_a) * math.cos(tilt)))
    prof = [(0.0, 0.0), (0.0101, 0.0), (0.0101, 0.005), (0.0092, 0.078), (0.0072, 0.086), (0.0072, 0.099), (0.006, 0.099),
            (0.006, 0.09)]
    lathe(g, (0, 0, 0), 'z', prof, BRASS_C, BRASS, n=6, M=Tr(*p) @ frame(d), lvl=lvl)


def link_clip(g, c, lvl=2):
    """M2 kuşak halkası: kovanın altında kısa kıvrık sac (kuşak x boyunca)."""
    box(g, c, (0.024, 0.005, 0.012), STEEL_C, STEEL, bev=0.001, lvl=lvl)


# ================================================================ mermi sandığı M2
CH_RECT = 0.29         # iç (dikdörtgen) kısmın boyu
CH_L = 0.62            # toplam boy (x)
CH_H = 0.335           # D kısmın yüksekliği
CH_HR = 0.25           # dikdörtgen kısmın yüksekliği
CH_ZR, CH_ZD = 0.080, 0.095   # yarı kalınlıklar (dikdörtgen, D)


def chest_outline_d():
    """D kısmın ön görünüşü (x, y): üst düz (kapağın altında, y −0,03), dış alt köşe geniş yay."""
    x0, x1, y0 = CH_RECT - 0.01, CH_L, -CH_H
    pts = [(x0, -0.03), (x1, -0.03)]
    R = 0.17
    for k in range(0, 13):    # alt dış köşe r 0.17
        a = -(math.pi / 2) * k / 12
        pts.append((x1 - R + R * math.cos(a), y0 + R + R * math.sin(a)))
    R2 = 0.08
    for k in range(1, 7):     # alt iç köşe r 0.08
        a = -math.pi / 2 - (math.pi / 2) * k / 6
        pts.append((x0 + R2 + R2 * math.cos(a), y0 + R2 + R2 * math.sin(a)))
    return pts


def ammo_chest(g, M, belt_slot=True, stamp=True):
    """Mermi sandığı M2 (Oujda; şekil 6(2)): iç kısım dikdörtgen, dış kısım D biçimli; ön ve arka D yüzde göbek ve halka; kapak,
    menteşe, mandallar, katlanır kulp, şablon yazılar. Yerel: iç uç x 0, üst y 0, kalınlık z ±."""
    with g.at(M):
        # Gövdeler: üst yüzleri kapağın altında kalır (atılır)
        dg = Drop(g, UP)
        prism(dg, [(0.0, -CH_HR), (CH_RECT + 0.01, -CH_HR), (CH_RECT + 0.01, -0.03), (0.0, -0.03)], -CH_ZR, CH_ZR, 'xy', bev=0.006)
        prism(dg, chest_outline_d(), -CH_ZD, CH_ZD, 'xy', bev=0.006)
        # Kapak: iki kalınlıkta, 3 mm taşar (dikiş görünür)
        boxr(g, -0.003, CH_RECT + 0.01, -0.03, 0.0, -CH_ZR - 0.003, CH_ZR + 0.003, bev=0.005)
        xa, xb, zd = CH_RECT - 0.012, CH_L + 0.003, CH_ZD + 0.003
        if belt_slot:
            # Kuşak ağzı kapakta gerçek oyuk, dibi tek yüz: eski 1,6 mm'lik kara yapıştırma orta görünüşte çöküp altında kalan
            # (AO'su kara) kapak yüzünü açıyordu. İlk fişek ağızdan çıkar.
            sx0, sx1, sz = CH_L - 0.115, CH_L - 0.065, 0.8 * CH_ZD
            plate(g, [(xa, -zd), (xb, -zd), (xb, zd), (xa, zd)], [[(sx0, -sz), (sx1, -sz), (sx1, sz), (sx0, sz)]], -0.03, 0.0, 'xz',
                  bev=0.005)
            box(Drop(g, (1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1), DOWN), ((sx0 + sx1) / 2, -0.023, 0.0), (sx1 - sx0, 0.014, 2 * sz),
                BLK, BLACK)
        else:
            boxr(g, xa, xb, -0.03, 0.0, -zd, zd, bev=0.005)
        # Göbek ve halka (ön ve arka D yüz)
        hx, hy = CH_RECT + 0.172, -0.135
        for s in (-1, 1):
            zf = s * CH_ZD
            torus(g, (hx, hy, zf), 'z', 0.098, 0.004, n=40, m=6, lvl=1)
            lathe(g, (hx, hy, zf), 'z', [(0.0, 0.0), (0.034, 0.0), (0.034, s * 0.004), (0.028, s * 0.008), (0.012, s * 0.009),
                                         (0.0, s * 0.009)], n=20, lvl=1)
            box(g, (hx, hy, zf + s * 0.0095), (0.012, 0.012, 0.002), BLK, BLACK, lvl=1)
        # Mandallar (ön üst kenar), menteşe (arka üst kenar)
        with g.lvl(1):
            for x in (0.07, CH_RECT + 0.2):
                zf = CH_ZR if x < CH_RECT else CH_ZD
                box(g, (x, -0.032, zf + 0.004), (0.03, 0.03, 0.008), STEEL_C, STEEL, bev=0.002)
                box(g, (x, -0.015, zf + 0.007), (0.012, 0.014, 0.006), STEEL_C, STEEL, bev=0.0015)
            cyl(g, (CH_RECT / 2, -0.004, -CH_ZR - 0.006), 0.005, CH_RECT - 0.04, 'x', STEEL_C, STEEL, n=8)
            cyl(g, (CH_RECT + 0.16, -0.004, -CH_ZD - 0.006), 0.005, 0.26, 'x', STEEL_C, STEEL, n=8)
        # Katlanır kulp (iç kısmın ön yüzünde, Oujda)
        with g.lvl(1):
            zf = CH_ZR + 0.006
            tube(g, [(0.05, -0.045, zf), (0.05, -0.095, zf + 0.002), (0.21, -0.095, zf + 0.002), (0.21, -0.045, zf)], 0.0045, None,
                 PAINT, n=6)
            for x in (0.05, 0.21):
                box(g, (x, -0.045, CH_ZR + 0.004), (0.02, 0.014, 0.008), bev=0.002)
        if stamp:
            stencil(g, (0.12, -0.15, CH_ZR + 0.001), (0, 0, 1), (0, 1, 0), 0.13, 0.07, rows=3)
            stencil(g, (hx, -0.285, CH_ZD + 0.001), (0, 0, 1), (0, 1, 0), 0.16, 0.03, rows=1)
        # Dış uçta taşıma halkası
        with g.lvl(2):
            torus(g, (CH_L + 0.004, -0.06, 0.0), 'x', 0.016, 0.003, STEEL_C, STEEL, n=12, m=5)


# ================================================================ taban
def base(g):
    with g.part('base'):
        pedestal(g)
        for th in LEG_TH:
            leg(g, th)
        ground(g)


def pedestal(g):
    # Taban halkası (10): kaide borusunun dibi; ayak kulakları ayakta
    lathe(g, (0, 0, 0), 'y', [(0.0, 0.282), (0.098, 0.282), (0.103, 0.288), (0.103, 0.362), (0.098, 0.368), (0.072, 0.368),
                              (0.072, 0.30), (0.0, 0.30)], n=32)
    # Kilit halkaları (12 anahtar oyuklu, 14 tırtıllı, 13)
    lathe(g, (0, 0, 0), 'y', [(0.0705, 0.368), (0.094, 0.368), (0.096, 0.372), (0.096, 0.396), (0.094, 0.40), (0.0705, 0.40)], n=32,
          closed=True)
    lathe(g, (0, 0, 0), 'y', [(0.0705, 0.40), (0.088, 0.40), (0.088, 0.426), (0.0705, 0.426)], n=32, closed=True, pat=P_KNURL)
    lathe(g, (0, 0, 0), 'y', [(0.0705, 0.426), (0.082, 0.426), (0.080, 0.44), (0.0705, 0.44)], n=28, closed=True)
    with g.lvl(1):
        for k in range(6):
            a = 2 * math.pi * k / 6 + math.pi / 6
            box(g, (0.0955 * math.sin(a), 0.384, 0.0955 * math.cos(a)), (0.012, 0.018, 0.004), BLK, BLACK, M=Ry(a))
    # Kaide borusu (4) ve üst bilezik
    cyl(g, (0, 0.6025, 0), 0.07, 0.605, 'y', n=28)
    lathe(g, (0, 0, 0), 'y', [(0.0698, 0.885), (0.0775, 0.889), (0.0775, 0.925), (0.074, 0.93), (0.0, 0.93)], n=28)
    with g.lvl(1):
        torus(g, (0, 0.62, 0), 'y', 0.0702, 0.002, n=28, m=4)     # boru dikişi
    # Kilit pistonu (15) ve kam kolu (16): kaidenin önünde (Levha A); dönen torbanın iç yüzünden (r 0,125) içeride kalır
    cyl(g, (0, 0.665, 0.0815), 0.02, 0.026, 'z', n=14)
    cyl(g, (0, 0.665, 0.098), 0.011, 0.012, 'z', STEEL_C, STEEL, n=10)
    sphere(g, (0, 0.665, 0.1045), 0.0075, STEEL_C, STEEL, n=10, m=5)
    with g.lvl(1):
        cyl(g, (0.02, 0.665, 0.085), 0.008, 0.012, 'x', n=8)
        lever(g, (0.027, 0.665, 0.085), (0.045, 0.612, 0.086), 0.005, knob=0.0075, col=None, cls=PAINT, knob_col=BOYA)
    with g.lvl(2):
        nut(g, (-0.0195, 0.665, 0.0815), (-1, 0, 0), 0.012, washer=False)
    # Kanca (11): taban halkasının altında, ortada
    with g.lvl(1):
        torus(g, (0, 0.271, 0), 'z', 0.011, 0.0035, STEEL_C, STEEL, n=10, m=5)
        tube(g, smooth([(0, 0.26, 0), (0, 0.235, 0.0), (0, 0.205, 0.002), (0, 0.19, 0.016), (0, 0.197, 0.032), (0, 0.212, 0.036)], 3),
             0.0042, STEEL_C, STEEL, n=6)


LEG_A = (0.20, 0.312)     # ayak borusu ekseni: (yarıçap, y) baş tarafında
LEG_B = (1.17, 0.075)     # ayak ucu tarafında
LEG_RT = 0.03
LEG_PIN = 0.13


def leg_top(r):
    """Ayağın en yüksek noktası (yarıçapa göre): hortum ve dayanak boşluğu denetimi."""
    if r < LEG_A[0]:
        return 0.36
    if r < 1.16:
        t = (r - LEG_A[0]) / (LEG_B[0] - LEG_A[0])
        return lerp(LEG_A[1], LEG_B[1], t) + LEG_RT
    h = 0.0
    if r < 1.29:      # yassılaşan uç (hexa üst kenarı)
        h = lerp(0.107, 0.027, (r - 1.16) / 0.13)
    if 1.25 <= r <= 1.345:
        h = max(h, 0.042)
    if 1.35 <= r <= 1.385:
        h = max(h, 0.072)
    return max(h, 0.017)


def leg(g, th):
    (za, ya), (zb, yb) = LEG_A, LEG_B
    slope = (yb - ya) / (zb - za)

    def axis_y(z):
        return ya + (z - za) * slope

    with g.at(Ry(math.radians(th))):
        # Kulak çifti (21): taban halkasından dışa, yuvarlak uçlu
        lug = [(0.085, 0.288), (LEG_PIN, 0.288)] + [(LEG_PIN + 0.034 * math.cos(a), 0.322 + 0.034 * math.sin(a))
                                                     for a in [math.radians(-90 + 15 * i) for i in range(1, 12)]] + \
              [(LEG_PIN, 0.356), (0.085, 0.356)]
        for s in (-1, 1):
            prism(g, lug, min(s * 0.0225, s * 0.0335), max(s * 0.0225, s * 0.0335), 'zy', bev=0.003)
        # Baş (17): kulakların arasında dil, borunun girdiği yuva
        tongue = [(LEG_PIN + 0.026 * math.cos(a), 0.322 + 0.026 * math.sin(a)) for a in [math.radians(90 + 15 * i) for i in range(13)]]
        tongue += [(0.17, 0.296), (0.17, 0.348)]
        prism(g, tongue, -0.0215, 0.0215, 'zy', bev=0.003)
        p0 = Vector((0, axis_y(0.15), 0.15))
        p1 = Vector((0, axis_y(0.232), 0.232))
        lathe_seg(g, p0, p1, [(0.0, 0.0), (0.030, 0.0), (0.036, 0.12), (0.036, 0.88), (0.033, 1.0), (0.0, 1.0)], n=16)
        # Pim (24) ve başları, kelepçe cıvatası (22) ve somunları (23), perçin (28)
        cyl(g, (0, 0.322, LEG_PIN), 0.0085, 0.078, 'x', BRIGHT_C, STEEL, n=10)
        with g.lvl(1):
            for s in (-1, 1):
                cyl(g, (s * 0.0375, 0.322, LEG_PIN), 0.013, 0.007, 'x', STEEL_C, STEEL, n=10, bev=0.001)
        zb_ = 0.205
        yc = axis_y(zb_)
        cyl(g, (0, yc, zb_), 0.0065, 0.105, 'y', STEEL_C, STEEL, n=8, lvl=1)
        # Somun ve perçinler orta görünüşte de var: düşerlerse altlarındaki AO izi kara leke bırakıyordu
        nut(g, (0, yc + 0.0352, zb_), (0, 1, 0), 0.02, col=STEEL_C, cls=STEEL, lvl=1)
        nut(g, (0, yc - 0.0352, zb_), (0, -1, 0), 0.02, col=STEEL_C, cls=STEEL, lvl=1)
        rv(g, (0.0355, axis_y(0.17), 0.17), (1, 0, 0), 0.005, lvl=1)
        rv(g, (-0.0355, axis_y(0.17), 0.17), (-1, 0, 0), 0.005, lvl=1)
        # Boru ve ağzındaki bilezik
        q0 = Vector((0, axis_y(0.225), 0.225))
        q1 = Vector((0, axis_y(1.17), 1.17))
        cylp(g, q0, q1, LEG_RT, n=16)
        with g.lvl(1):
            qq = Vector((0, axis_y(0.236), 0.236))
            cylp(g, qq, qq + Vector((0, 0.012 * slope, 0.012)), LEG_RT + 0.0035, n=16)
        # Yassılaşan uç: borudan ayak tablasına
        y1 = axis_y(1.16)
        hexa(g, [(-0.029, y1 - 0.029, 1.16), (0.029, y1 - 0.029, 1.16), (0.029, y1 + 0.029, 1.16), (-0.029, y1 + 0.029, 1.16),
                 (-0.043, 0.011, 1.29), (0.043, 0.011, 1.29), (0.043, 0.027, 1.29), (-0.043, 0.027, 1.29)], bev=0.004)
        # Ayak tablası (19), kaburga (20), kürek (18)
        prism(Drop(g, DOWN), rrect(-0.052, 1.215, 0.052, 1.372, 0.022, 3), 0.0, 0.012, 'xz', bev=0.003)
        prism(g, [(1.25, 0.011), (1.345, 0.011), (1.345, 0.02), (1.29, 0.042), (1.25, 0.03)], -0.006, 0.006, 'zy', bev=0.002)
        spade = smooth([(0, 0.07, 1.358), (0, 0.035, 1.37), (0, -0.01, 1.378), (0, -0.05, 1.375), (0, -0.085, 1.362)], 3)
        sweep(g, spade, [(-0.006, -0.056), (0.006, -0.056), (0.006, 0.056), (-0.006, 0.056)], up=(1, 0, 0))
        for x in (-0.025, 0.025):
            for z in (1.24, 1.33):
                rv(g, (x, 0.012, z), (0, 1, 0), 0.005, lvl=1)
        g.oil.append((tuple(g.world((0, 0.322, LEG_PIN))), 0.03))


def ground(g):
    """Yerde: iki yedek mermi sandığı (su sandığının süpürdüğü halkanın dışında), boş kovanlar ve halkalar (tüfeğin altında)."""
    ammo_chest(g, Tr(1.95, CH_ZD, -1.55) @ Ry(math.radians(28)) @ Rx(-math.pi / 2), belt_slot=False)
    ammo_chest(g, Tr(2.45, CH_ZD, -0.35) @ Ry(math.radians(-75)) @ Rx(-math.pi / 2), belt_slot=False)
    rnd = random.Random(5)
    n = 0
    tries = 0
    legs = [Vector((math.sin(math.radians(t)), 0, math.cos(math.radians(t)))) for t in LEG_TH]
    while n < 16 and tries < 400:
        tries += 1
        a = rnd.uniform(0, 2 * math.pi)
        r = rnd.uniform(0.16, 0.85)
        p = Vector((r * math.sin(a), 0.0, r * math.cos(a)))
        if any(abs(p.dot(Vector((d.z, 0, -d.x)))) < 0.07 and p.dot(d) > 0 for d in legs):
            continue
        spent_case(g, (p.x, 0.0099, p.z), rnd.uniform(0, 2 * math.pi), rnd.uniform(-0.05, 0.05))
        n += 1
        if n % 3 == 0:
            q = p + Vector((rnd.uniform(-0.05, 0.05), 0, rnd.uniform(-0.05, 0.05)))
            box(g, (q.x, 0.003, q.z), (0.026, 0.004, 0.012), STEEL_C, STEEL, M=Ry(rnd.uniform(0, 3.1)), lvl=2)


# ================================================================ dönen kısım
def yaw(g):
    with g.part('yaw'):
        pintle(g)
        link_bag(g)
        water_chest(g)
        yaw_hoses(g)


def pintle(g):
    # Muylu başı: bilezik ve boyun (çatal kolları beşiğin içinde gizli)
    lathe(g, (0, 0, 0), 'y', [(0.0, 0.931), (0.075, 0.931), (0.075, 0.943), (0.07, 0.949), (0.05, 0.952), (0.05, 0.966), (0.0, 0.966)],
          n=28)
    with g.lvl(2):
        grease(g, (0, 0.959, 0.05), (0, 0, 1), 0.007)
        for k in range(4):
            a = 2 * math.pi * k / 4 + math.pi / 4
            nut(g, (0.062 * math.sin(a), 0.9455, 0.062 * math.cos(a)), (0, 1, 0), 0.012, washer=False)
    g.oil.append(((0.0, 0.95, 0.0), 0.08))
    # Muylu pimi (çatalda sabit), sol somun ve kopilya, sağda torba yakası ve somun
    cyl(g, (-0.024, TY, 0), 0.02, 0.256, 'x', PIN_C, STEEL, n=16)
    nut(g, (CR_X + 0.0065, TY, 0), (1, 0, 0), 0.036, col=None, cls=PAINT, lvl=1)
    with g.lvl(2):
        cyl(g, (0.1025, TY, 0), 0.0022, 0.05, 'y', BRIGHT_C, STEEL, n=6)
    lathe(g, (0, TY, 0), 'x', [(0.021, -0.108), (0.050, -0.108), (0.050, -0.113), (0.044, -0.116), (0.044, -0.122), (0.050, -0.125),
                               (0.050, -0.130), (0.021, -0.130)], n=24, closed=True)
    nut(g, (-0.130, TY, 0), (-1, 0, 0), 0.034, washer=False, col=None, cls=PAINT, lvl=1)
    # Kelepçe cıvatası (5) beşiğin yay oluğundan geçer, kolu (6) kaidenin yanında sarkar
    bz, by = 0.0877, TY - 0.0877
    cyl(g, (-0.0730, by, bz), 0.016, 0.003, 'x', STEEL_C, STEEL, n=14)
    cyl(g, (-0.0805, by, bz), 0.0065, 0.012, 'x', STEEL_C, STEEL, n=10)
    cyl(g, (-0.0850, by, bz), 0.0145, 0.012, 'x', n=14, bev=0.002)
    tube(g, smooth([(-0.086, by - 0.006, bz + 0.002), (-0.087, by - 0.05, bz + 0.006), (-0.088, by - 0.11, bz + 0.011),
                    (-0.089, by - 0.165, bz + 0.015)], 3), 0.0062, None, PAINT, n=8, r1=0.0052)
    sphere(g, (-0.089, by - 0.172, bz + 0.016), 0.011, n=10, m=5)


BAG_X = -0.012         # torba yakadan biraz dışa sarkar (iç yüzü r ≥ 0,125: kaidenin önündeki kilit pistonundan geçer)


def link_bag(g):
    """Boş halka torbası (bez): muylu ucundaki yakada sarkar (Tulagi: dik, üstü kubbeli). Alt kenar düz dikiş (şekil 3, Oujda,
    Tulagi: iki bez yüz altta düz bir çizgide birleşir, köşeler hafif yuvarlak); aşağı doğru biraz genişler."""
    rnd = random.Random(11)
    st = [(-0.026, 0.024, 0.052, 0.000, -0.135), (-0.052, 0.036, 0.080, -0.002, -0.143), (-0.090, 0.043, 0.098, -0.006, -0.152),
          (-0.150, 0.045, 0.104, -0.012, -0.155), (-0.250, 0.046, 0.107, -0.024, -0.156), (-0.350, 0.046, 0.110, -0.036, -0.156),
          (-0.450, 0.044, 0.112, -0.048, -0.156), (-0.515, 0.038, 0.112, -0.056, -0.156), (-0.558, 0.027, 0.110, -0.061, -0.156),
          (-0.585, 0.013, 0.105, -0.064, -0.156), (-0.597, 0.002, 0.097, -0.065, -0.156)]
    # Yan dikişler: iki bez yüzün birleştiği dar kenarlarda (t 90° ve 270°) 4 mm'lik sırt; ayrı boru orta görünüşte çöküp
    # altındaki kara AO'yu gösteriyordu, sırt yüzeyin kendisi
    ts = sorted([2 * math.pi * k / 20 for k in range(20)] + [math.pi / 2 + d for d in (-0.07, 0.07)] +
                [1.5 * math.pi + d for d in (-0.07, 0.07)])
    rings = []
    for i, (yy, a, b, zc, xc) in enumerate(st):
        xc += BAG_X * min(1.0, -yy / 0.09)
        ring = []
        for t in ts:
            c, s = math.cos(t), math.sin(t)
            e = 0.7      # yastık biçimi (süperelips)
            wob = 1.0 + (0.035 * math.sin(3 * t + i * 1.7) + rnd.uniform(-0.015, 0.015) if 0 < i < len(st) - 1 else 0.0)
            z = zc + b * wob * math.copysign(abs(s) ** e, s)
            if 0 < i < len(st) - 1 and abs(abs(s) - 1.0) < 1e-9:
                z += math.copysign(0.004, s)
            ring.append((xc + a * wob * math.copysign(abs(c) ** e, c), TY + yy, z))
        rings.append(ring)
    loft(g, rings, CANV, CANVAS, pat=P_WEAVE)
    with g.lvl(1):
        # Ağız bileziği ve yakaya dolanan kayış
        torus(g, (-0.138, TY - 0.03, 0.0), 'y', 0.035, 0.005, LEATHER_C, LEATHER, n=16, m=5, M=Sc(0.72, 1, 1.5))
        torus(g, (-0.119, TY, 0), 'x', 0.047, 0.004, LEATHER_C, LEATHER, n=16, m=5, a0=math.radians(200), a1=math.radians(340))


WC_N = Vector((-WC_C.x, 0, -WC_C.z)).normalized()       # su sandığının ön yüzü tüfeğe bakar
WC_W, WC_H, WC_D = 0.34, 0.33, 0.30
INLET = (-0.095, 0.225)
OUTLET = (-0.095, 0.105)


def wc_pt(x, y, z):
    """Su sandığının yerel noktası (x yana, y yukarı, z ön yüze) → dünya."""
    return basis(WC_C, WC_N, (0, 1, 0)) @ Vector((x, y, z))


def water_chest(g):
    """Su sandığı M3 (8 galon, şekil 32): yuvarlak dik köşeler, önden üste ve arkaya dolanan bant, bantta giriş (üst) ve çıkış
    (alt) rakorları, yanda vidalı yan levhada el pompası krankı, üstte dolum kapağı ve oyuk içinde katlanır kulp, şablon yazılar."""
    w, h, d = WC_W, WC_H, WC_D
    with g.at(basis(WC_C, WC_N, (0, 1, 0))):
        prism(Drop(g, DOWN), rrect(-w / 2, -d / 2, w / 2, d / 2, 0.035, 4), 0.0, h, 'xz', bev=0.006)
        # Bant: ön yüzden üste ve arkaya (yerel x −0,13…−0,06); gövdeye yaslanan iç yüzleri yok (seyreltmede ters dönmesin)
        t = 0.006
        boxr(Drop(g, (0, 0, -1), DOWN), -0.13, -0.06, 0.0, h + t, d / 2, d / 2 + t, bev=0.002)
        boxr(Drop(g, (0, 0, 1), DOWN), -0.13, -0.06, 0.0, h + t, -d / 2 - t, -d / 2, bev=0.002)
        boxr(Drop(g, DOWN), -0.13, -0.06, h, h + t, -d / 2 - 0.0005, d / 2 + 0.0005, bev=0.002)
        # Rakorlar (bantta oval oyukta)
        for (x, y) in (INLET, OUTLET):
            lathe(g, (x, y, d / 2 + 0.006), 'z', [(0.0, 0.0), (0.03, 0.0), (0.03, 0.002), (0.0, 0.002)], BLK, BLACK, n=16,
                  M=Sc(0.75, 1, 1), lvl=1)
            cyl(g, (x, y, d / 2 + 0.014), 0.013, 0.012, 'z', BRASS_C, BRASS, n=6)
            cyl(g, (x, y, d / 2 + 0.03), 0.0095, 0.024, 'z', BRASS_C, BRASS, n=10)
            with g.lvl(2):
                box(g, (x, y + 0.012, d / 2 + 0.024), (0.006, 0.01, 0.006), BRASS_C, BRASS)
                box(g, (x, y - 0.012, d / 2 + 0.024), (0.006, 0.01, 0.006), BRASS_C, BRASS)
        # Şablonlar: "INLET", "WATER CHEST, CAL. .50, M3", "OUTLET"
        stencil(g, (0.04, 0.245, d / 2 + 0.001), (0, 0, 1), (0, 1, 0), 0.08, 0.024, rows=1)
        stencil(g, (0.06, 0.17, d / 2 + 0.001), (0, 0, 1), (0, 1, 0), 0.17, 0.055, rows=2)
        stencil(g, (0.04, 0.095, d / 2 + 0.001), (0, 0, 1), (0, 1, 0), 0.09, 0.024, rows=1)
        # Pompa yan levhası (vidalı) ve krank (yerel −x yüzü)
        prism(Drop(g, (1, 0, 0)), rrect(-0.12, 0.035, 0.12, 0.29, 0.03, 3), -w / 2 - 0.006, -w / 2 + 0.001, 'zy', bev=0.002)
        for (zz, yy) in ((-0.10, 0.06), (-0.10, 0.27), (0.10, 0.06), (0.10, 0.27), (0.0, 0.05), (0.0, 0.275)):
            rv(g, (-w / 2 - 0.006, yy, zz), (-1, 0, 0), 0.005, lvl=1)
        hx, hy, hz = -w / 2 - 0.006, 0.215, -0.02
        cyl(g, (hx - 0.008, hy, hz), 0.022, 0.016, 'x', n=14)
        cyl(g, (hx - 0.02, hy, hz), 0.011, 0.012, 'x', STEEL_C, STEEL, n=6)
        flatbar(g, (hz, hy), (hz + 0.03, hy - 0.11), 0.018, 0.008, hx - 0.028, STEEL_C, STEEL)
        cyl(g, (hx - 0.042, hy - 0.11, hz + 0.03), 0.006, 0.03, 'x', STEEL_C, STEEL, n=8)
        cyl(g, (hx - 0.066, hy - 0.11, hz + 0.03), 0.013, 0.024, 'x', BLK, BLACK, n=12, bev=0.003)
        # Dolum kapağı (tutamaklı) ve oyukta katlanır kulp
        lathe(g, (0.03, h, -0.02), 'y', [(0.0, 0.0), (0.065, 0.0), (0.065, 0.006), (0.058, 0.01), (0.045, 0.012), (0.045, 0.02),
                                         (0.04, 0.024), (0.0, 0.024)], n=24)
        box(g, (0.03, h + 0.03, -0.02), (0.075, 0.012, 0.012), bev=0.003)
        box(Drop(g, DOWN), (0.075, h + 0.0015, 0.115), (0.11, 0.003, 0.05), BLK, BLACK, lvl=1)
        tube(g, [(0.025, h + 0.005, 0.135), (0.03, h + 0.009, 0.135), (0.12, h + 0.009, 0.135), (0.125, h + 0.005, 0.135)], 0.006,
             STEEL_C, STEEL, n=8)
        # Bandın üstünde arka kenarda ikinci taşıma kulpu (şekil 32: bant üstünde dikdörtgen oyuk ve çubuk)
        box(Drop(g, DOWN), (-0.095, h + t + 0.0012, -0.105), (0.05, 0.0024, 0.05), BLK, BLACK, lvl=1)
        tube(g, [(-0.118, h + t + 0.002, -0.124), (-0.115, h + t + 0.007, -0.124), (-0.075, h + t + 0.007, -0.124),
                 (-0.072, h + t + 0.002, -0.124)], 0.0045, STEEL_C, STEEL, n=8)


def hose_ends():
    """Hortumların muylu eksenindeki birleşim yerleri (x) ve su sandığındaki uçları (dünya; rakorun üstüne 6 mm geçer)."""
    ea = wc_pt(INLET[0], INLET[1], WC_D / 2 + 0.036)
    eb = wc_pt(OUTLET[0], OUTLET[1], WC_D / 2 + 0.036)
    return (-0.285, ea), (-0.425, eb)


def catenary(p0, p1, sag, n=28):
    p0, p1 = Vector(p0), Vector(p1)
    out = []
    for k in range(n + 1):
        t = k / n
        p = p0.lerp(p1, t)
        p.y -= sag * 4 * t * (1 - t)
        out.append(p)
    return out


def yaw_hose_path(xs, e, sag):
    """Muylu eksenindeki düz kısmın dış yarısından aşağı döner, zincir eğrisiyle su sandığına iner."""
    head = [Vector((xs, TY, 0)), Vector((xs - 0.02, TY, 0)), Vector((xs - 0.031, TY - 0.008, 0)), Vector((xs - 0.036, TY - 0.026, 0.001))]
    s0 = Vector((xs - 0.037, TY - 0.046, 0.003))
    toe = e + WC_N * 0.03
    return head + catenary(s0, toe, sag, 30) + [e]


def yaw_hoses(g):
    (xa, ea), (xb, eb) = hose_ends()
    worst = 9.0
    for key, xs, e, sag in (('A', xa, ea, 0.30), ('B', xb, eb, 0.25)):
        hr = HOSE[key]
        pts = yaw_hose_path(xs, e, sag)
        tube(g, pts, hr, RUBC, RUBBER, n=10)
        for p in pts[4:-3]:
            worst = min(worst, p.y - hr - leg_top(math.hypot(p.x, p.z)))
        # Birleşim rakoru (eksende, dönen kısmın): beşik ile dönen kısmın hortum uçlarını örter
        lathe(g, (0, TY, 0), 'x', [(hr - 0.001, xs + 0.010), (hr + 0.0045, xs + 0.008), (hr + 0.0045, xs - 0.008), (hr - 0.001, xs - 0.010)],
              BRASS_C, BRASS, n=6, closed=True)
        cyl(g, (xs - 0.013, TY, 0), hr + 0.0025, 0.008, 'x', BRASS_C, BRASS, n=12)
        # Sandık rakorunda kelepçe
        cylp(g, e + WC_N * 0.004, e + WC_N * 0.022, hr + 0.003, BRASS_C, BRASS, n=10)
    print('mg hortum-ayak boslugu %.3f' % worst)


# ================================================================ beşik (yükselen)
def pitch(g):
    with g.part('pitch'):
        cradle(g)
        front_slide(g)
        rest(g)
        trigger_gear(g)
        sights(g)
        chest_mount(g)
        chute(g)
        pitch_hoses(g)


def cradle_outline():
    """Beşiğin yan görünüşü (z, y): üstte gövde yatağı, önde ve altta muylu çevresinde yuvarlak, arkada dar kuyruk."""
    zf = math.sqrt(CR_R ** 2 - CR_TOP ** 2)
    pts = [(zf, CR_TOP), (CR_REAR + 0.012, CR_TOP), (CR_REAR, CR_TOP - 0.012), (CR_REAR, CR_BOT + 0.01), (CR_REAR + 0.01, CR_BOT)]
    fj = math.degrees(math.asin(CR_BOT / CR_R))
    ft = 180 - math.degrees(math.asin(CR_TOP / CR_R)) - 360
    pts += arc_pts(CR_R, fj, ft, 44)[:-1]
    return pts


def cradle(g):
    # Gövde: tek kapalı katı (iki yanak ve arası)
    plate(g, cradle_outline(), [], -CR_X, CR_X, 'zy', bev=0.005)
    # Arka blok: dayanak yuvası ve tetik düzeneği
    boxr(g, -0.06, 0.06, CR_BOT - 0.005, 0.10, CR_REAR - 0.04, CR_REAR + 0.004, bev=0.006)
    # Sağ yanakta yay oluk (3): kelepçe cıvatası içinde kayar (beşik ekseninde 203°…301°)
    outer = arc_pts(0.132, 203, 301, 22)
    inner = arc_pts(0.116, 301, 203, 22)
    with g.lvl(1):
        prism(Drop(g, (1, 0, 0)), outer + inner, -CR_X - 0.0012, -CR_X + 0.0005, 'zy', BLK, BLACK)
    # Muylu göbekleri (iki dış yüzde, pimin geçtiği bilezik)
    for s in (-1, 1):
        lathe(g, (0, 0, 0), 'x', [(0.0215, s * (CR_X - 0.002)), (0.040, s * (CR_X - 0.002)), (0.040, s * (CR_X + 0.006)),
                                  (0.0215, s * (CR_X + 0.006))], n=24, closed=True)
    # Yanakları birleştiren cıvatalar ve perçinler (orta görünüşte de: düşerlerse AO izleri kara nokta kalıyordu); sol yanakta
    # sandık askısının flanşı altında kalanlar yok
    for z in (-0.17, -0.39, -0.51):
        nut(g, (CR_X, 0.045, z), (1, 0, 0), 0.014, washer=False, lvl=1)
    nut(g, (-CR_X, 0.057, -0.44), (-1, 0, 0), 0.014, washer=False, lvl=1)
    for s in (-1, 1):
        for f in (35, 145, 200, 340):
            zz, yy = at_phi(0.105, f)
            if s > 0 and CH_Z - 0.101 < zz < CH_Z + 0.101 and -0.076 < yy < 0.106:
                continue
            rv(g, (s * CR_X, yy, zz), (s, 0, 0), 0.0055, lvl=1)
    g.oil.append((tuple(g.world((0.0, 0.06, -0.05))), 0.07))
    # Arka bağlantı pimi (10): tüfeğin alt braketinden (şekil 1: arka levhanın 0,19 m önünde) ve geri tepme kızağından geçer;
    # sağda başı ve çekme halkası (sol ucu yan levha tetiği kutusunun arkasında)
    cyl(g, (-CR_X - 0.0025, 0.042, -0.26), 0.011, 0.005, 'x', STEEL_C, STEEL, n=12, bev=0.0015)
    with g.lvl(2):
        torus(g, (-CR_X - 0.006, 0.026, -0.26), 'x', 0.009, 0.0016, STEEL_C, STEEL, n=10, m=4)
    # Geri tepme düzeneği D32956: arka bloğun sağ altında kutu ve yay silindiri (şekil 6(1))
    boxr(g, -0.088, -0.058, 0.034, 0.078, -0.60, -0.50, bev=0.004)
    cyl(g, (-0.073, 0.056, -0.47), 0.012, 0.06, 'z', n=12)
    nut(g, (-0.088, 0.045, -0.52), (-1, 0, 0), 0.012, washer=False, lvl=1)
    nut(g, (-0.088, 0.067, -0.585), (-1, 0, 0), 0.012, washer=False, lvl=1)
    nut(g, (-0.073, 0.056, -0.44), (0, 0, 1), 0.012, washer=False, lvl=1)


def front_slide(g):
    """Ceket yatağı sürgüsü (7), menteşeli kapak (8), kelebek somun (9), iki kılavuz silindir (şekil 6(2))."""
    sr = J_SLEEVE + 0.0008
    yt = 0.105
    xn = math.sqrt(sr ** 2 - (BY - yt) ** 2)
    a0 = math.atan2(yt - BY, xn)
    pts = [(-0.085, 0.035), (0.085, 0.035), (0.085, yt), (xn, yt)]
    for k in range(1, 16):
        a = lerp(a0, -math.pi - a0, k / 16)
        pts.append((sr * math.cos(a), BY + sr * math.sin(a)))
    pts += [(-xn, yt), (-0.085, yt)]
    prism(g, pts, 0.10, 0.172, 'xy', bev=0.004)
    # Kapak (8): ceket bileziğinin üstünde yarım bilezik, solda menteşe, sağda kelebek somunlu cıvata
    lathe(g, (0, BY, 0), 'z', [(J_SLEEVE + 0.001, 0.108), (J_SLEEVE + 0.009, 0.108), (J_SLEEVE + 0.009, 0.165), (J_SLEEVE + 0.001, 0.165)],
          n=20, closed=True, a0=math.radians(-8), a1=math.radians(188))
    for s in (-1, 1):
        box(g, (s * 0.074, 0.112, 0.1365), (0.014, 0.014, 0.057), bev=0.003)
    hinge(g, (0.076, 0.121, 0.1365), (0, 0, 1), 0.0065, 0.056, knuckles=3, lvl=1)
    cyl(g, (-0.076, 0.125, 0.1365), 0.0045, 0.05, 'y', STEEL_C, STEEL, n=8)
    with g.at(Tr(-0.076, 0.146, 0.1365)):
        cyl(g, (0, 0, 0), 0.008, 0.008, 'y', STEEL_C, STEEL, n=10)
        for s in (-1, 1):
            box(g, (s * 0.011, 0.003, 0), (0.014, 0.012, 0.004), STEEL_C, STEEL, bev=0.0015)
    # Kılavuz silindirler (geri tepme yayları): ceketin iki yanında öne doğru
    for s in (-1, 1):
        x = s * 0.104
        cyl(g, (x, 0.09, 0.215), 0.02, 0.23, 'z', n=18)
        cyl(g, (x, 0.09, 0.333), 0.0205, 0.008, 'z', STEEL_C, STEEL, n=6, bev=0.0015)
        with g.lvl(1):
            for z in (0.16, 0.25):
                cyl(g, (x, 0.09, z), 0.0215, 0.006, 'z', n=18)
        boxr(g, s * 0.084, s * 0.104, 0.07, 0.11, 0.10, 0.172, bev=0.003)
        nut(g, (s * 0.104, 0.075, 0.136), (s, 0, 0), 0.011, washer=False, lvl=1)
    g.oil.append((tuple(g.world((0.0, 0.08, 0.14))), 0.06))


REST_E = (-0.668, 0.09)   # dayanak sapı kelepçeden çıkar (z', y')
REST_PAD = 0.028          # kauçuk kavrama yarıçapı (şekil 6(1): sap Ø ~33 mm, kavrama Ø ~55–70 mm)


def rest_path():
    """Çoban değneği (şekil 3, 6(1)): kelepçeden çıkınca yukarı bükülür, kavrama çapraz yükselir, sonda geri ve aşağı kıvrılır,
    ucu öne-aşağı bakar. Dayanak ayarlıdır (TM 9-226 par. 7(2)(d): "adjustable and clamped in position by cap screws"); burada
    kısa konumda (arkaya 0,96 m, fotoğraflarda 1,15–1,3 m): 68,75°'de her dönüşte ayakların 4 cm üstünde kalsın (dayanak.py).
    Dönüş: (yol, kavramanın başladığı indis)."""
    rb, rise, L1, Rc, turn, L2 = 0.05, 48.0, 0.27, 0.045, 175.0, 0.06
    z, y = REST_E
    pts = [(z + 0.05, y), (z, y)]
    h = 180.0
    cz, cy = z, y + rb
    h1 = 180.0 - rise
    for k in range(1, 9):
        hh = h + (h1 - h) * k / 8
        pts.append((cz - rb * math.cos(math.radians(hh - 90)), cy - rb * math.sin(math.radians(hh - 90))))
    h = h1
    z, y = pts[-1]
    pad0 = len(pts) + 1
    m = 10
    for k in range(1, m + 1):
        pts.append((z + L1 * k / m * math.cos(math.radians(h)), y + L1 * k / m * math.sin(math.radians(h))))
    z, y = pts[-1]
    cz, cy = z + Rc * math.cos(math.radians(h + 90)), y + Rc * math.sin(math.radians(h + 90))
    for k in range(1, 15):
        hh = h + turn * k / 14
        pts.append((cz - Rc * math.cos(math.radians(hh + 90)), cy - Rc * math.sin(math.radians(hh + 90))))
    h += turn
    z, y = pts[-1]
    for k in range(1, 4):
        pts.append((z + L2 * k / 3 * math.cos(math.radians(h)), y + L2 * k / 3 * math.sin(math.radians(h))))
    return [Vector((0.0, yy, zz)) for (zz, yy) in pts], pad0


def rest(g):
    """Dayanak (6) C66193: arka bloğun arkasındaki yarık kelepçede (iki cıvata, 12), boru sap ve kauçuk kavrama (bilezikli)."""
    path, p0 = rest_path()
    tube(g, path[:p0 + 1], 0.0165, None, PAINT, n=12)
    tube(g, path[p0 - 1:], REST_PAD, RUBBER_C, RUBBER, n=14)
    # Kavramanın ucu yuvarlak, başında bilezik
    tip, pre = path[-1], path[-2]
    d = (tip - pre).normalized()
    lathe(g, (0, 0, 0), 'z', [(REST_PAD, 0.0), (REST_PAD * 0.82, REST_PAD * 0.55), (REST_PAD * 0.45, REST_PAD * 0.85), (0.0, REST_PAD * 0.95)],
          RUBBER_C, RUBBER, n=14, M=Tr(*tip) @ frame(d))
    d0 = (path[p0] - path[p0 - 1]).normalized()
    q = path[p0 - 1]
    cylp(g, q - d0 * 0.004, q + d0 * 0.022, REST_PAD + 0.0025, None, PAINT, n=14)
    with g.lvl(1):
        cylp(g, q + d0 * 0.022, q + d0 * 0.03, REST_PAD + 0.001, None, PAINT, n=14)
    # Yarık kelepçe: arka bloğun arka yüzünde bilezik, üstünde yarık kulak ve iki cıvata (12)
    z0, y0 = CR_REAR - 0.04, REST_E[1]
    cyl(g, (0, y0, z0 - 0.022), 0.026, 0.044, 'z', n=16, bev=0.002)
    boxr(g, -0.011, 0.011, y0 + 0.02, y0 + 0.040, z0 - 0.042, z0 - 0.002, bev=0.002)
    with g.lvl(1):
        box(g, (0, y0 + 0.034, z0 - 0.022), (0.0025, 0.014, 0.044), BLK, BLACK)
    for zz in (z0 - 0.012, z0 - 0.032):
        nut(g, (-0.011, y0 + 0.031, zz), (-1, 0, 0), 0.012, washer=False, lvl=1)
        with g.lvl(2):
            cyl(g, (0.0125, y0 + 0.031, zz), 0.0032, 0.003, 'x', STEEL_C, STEEL, n=6)


def trigger_gear(g):
    """Tetik kolu (27), emniyet (29), sol yanakta tetik çubuğu ve yan levha tetiği kutusu (19, kapak 20, zincir 21)."""
    cyl(g, (0.03, 0.105, CR_REAR - 0.012), 0.009, 0.02, 'x', STEEL_C, STEEL, n=10)
    flatbar(g, (CR_REAR - 0.012, 0.105), (CR_REAR - 0.05, 0.19), 0.014, 0.006, 0.03, STEEL_C, STEEL)
    flatbar(g, (CR_REAR - 0.05, 0.19), (CR_REAR - 0.075, 0.215), 0.016, 0.006, 0.03, STEEL_C, STEEL)
    with g.lvl(1):
        spring(g, (0.03, 0.115, CR_REAR - 0.02), (0.03, 0.14, CR_REAR - 0.006), 0.004, 0.0008, 5)
    # Emniyet (29)
    box(g, (-0.03, 0.104, CR_REAR - 0.02), (0.022, 0.012, 0.03), STEEL_C, STEEL, bev=0.002)
    lever(g, (-0.03, 0.11, CR_REAR - 0.02), (-0.04, 0.135, CR_REAR - 0.032), 0.003, knob=0.006, col=STEEL_C, cls=STEEL)
    # Tetik çubuğu: sol yanakta üç kılavuzla, arkada tetik koluna
    cyl(g, (CR_X + 0.007, 0.062, -0.45), 0.0042, 0.29, 'z', BRIGHT_C, BRIGHT, n=8)
    for z in (-0.33, -0.45, -0.57):
        boxr(g, CR_X, CR_X + 0.014, 0.052, 0.072, z - 0.007, z + 0.007, bev=0.0015)
    flatbar(g, (CR_REAR - 0.004, 0.062), (CR_REAR - 0.012, 0.105), 0.01, 0.005, 0.045, STEEL_C, STEEL)
    # Yan levha tetiği kutusu (19), kapak (20), zincir (21)
    cyl(g, (CR_X + 0.014, 0.05, -0.275), 0.013, 0.065, 'z', n=12)
    cyl(g, (CR_X + 0.014, 0.05, -0.238), 0.0145, 0.01, 'z', n=12, bev=0.002, pat=P_KNURL)
    boxr(g, CR_X, CR_X + 0.006, 0.036, 0.064, -0.31, -0.24)
    nut(g, (CR_X + 0.006, 0.040, -0.30), (1, 0, 0), 0.009, washer=False, lvl=1)
    nut(g, (CR_X + 0.006, 0.060, -0.30), (1, 0, 0), 0.009, washer=False, lvl=1)
    with g.lvl(2):
        tube(g, smooth([(CR_X + 0.02, 0.05, -0.232), (CR_X + 0.024, 0.032, -0.228), (CR_X + 0.02, 0.02, -0.25), (CR_X + 0.012, 0.03, -0.27)], 3),
             0.0012, STEEL_C, STEEL, n=4)


SB_Y = 0.542          # üst çubuk
FP_Z = (-0.199, -0.243)   # ön direk
RS_Z = -0.73          # arka nişangâh halkası (Levha A: üst çubuğun arka ucunda)
FS_Z = -0.12          # ön nişangâh (halka)
SIGHT_Y = 0.70
SHAFT_X = -0.092      # millerin düzlemi: destek kafesi (x −0,108…−0,122) ile beşik yüzü (−0,07) arası
SHAFT_R = 0.0115      # mil kılıfı (şekil 3: Ø ~30 mm)


def sights(g):
    """Nişangâh desteği D32858 (sağda, yassı çubuk kafes), ön nişangâh kutusu D32650 ve halka-artı ön nişangâh, arka nişangâh
    (gövde, döner disk, lastik göz kapağı; şekil 10), kutudan beşiğe iki esnek mil ve uçları (17, 18; şekil 6(1)).
    Ölçüler Levha A'dan (688 px/m, ön nişangâh z' −0,12'ye göre)."""
    x0 = FX
    zf = (FP_Z[0] + FP_Z[1]) / 2
    flatbar(g, (zf, 0.10), (zf, SB_Y + 0.012), 0.044, 0.014, x0)
    flatbar(g, (FP_Z[0] + 0.005, SB_Y), (-0.745, SB_Y), 0.026, 0.014, x0)
    flatbar(g, (-0.632, SB_Y - 0.01), (-0.545, 0.10), 0.030, 0.014, x0)
    flatbar(g, (zf - 0.005, 0.48), (-0.49, 0.23), 0.028, 0.012, x0)
    flatbar(g, (zf, 0.205), (-0.52, 0.205), 0.024, 0.012, x0)
    # Ayaklar: beşik üstüne cıvatalı raf; arka ayak Levha A'daki gibi y' 0,229'a dek blok (çapraz ve alt çubuk onda biter),
    # tüfeğe bakan yüzünde iki büyük somun
    for (za, zb, yt) in ((FP_Z[0] + 0.002, FP_Z[1] - 0.002, 0.14), (-0.48, -0.595, 0.229)):
        boxr(g, -0.056, x0 - 0.008, CR_TOP, CR_TOP + 0.01, zb, za, bev=0.002)
        boxr(g, x0 - 0.008, x0 + 0.008, CR_TOP, yt, zb, za, bev=0.002)
        for z in (za - 0.012, zb + 0.012):
            nut(g, (-0.064, CR_TOP + 0.01, z), (0, 1, 0), 0.012, washer=False, lvl=1)
    for z in (-0.507, -0.557):
        nut(g, (x0 + 0.008, 0.168, z), (1, 0, 0), 0.016, washer=False, lvl=1)
    for (z, y) in ((zf, SB_Y), (-0.632, SB_Y - 0.01), (zf, 0.205), (-0.52, 0.205), (zf, 0.48), (-0.49, 0.23)):
        rv(g, (x0 - 0.007, y, z), (-1, 0, 0), 0.0045, lvl=1)
    # Ön nişangâh kutusu (yükseliş vidası kutusu), düğme, üst kızak, halka-artı ön nişangâh (26)
    boxr(g, x0 - 0.018, x0 + 0.018, 0.47, 0.61, -0.205, -0.058, bev=0.005)
    cyl(g, (x0 - 0.024, 0.535, -0.149), 0.013, 0.012, 'x', n=14, bev=0.002)
    cyl(g, (x0 - 0.033, 0.535, -0.149), 0.008, 0.008, 'x', STEEL_C, STEEL, n=10, pat=P_KNURL)
    boxr(g, x0 - 0.008, x0 + 0.008, 0.61, 0.62, -0.20, -0.062, STEEL_C, STEEL, bev=0.002)
    with g.lvl(1):
        cyl(g, (x0, 0.651, FS_Z), 0.0032, 0.062, 'y', BLK, BLACK, n=6)
        box(g, (x0, 0.625, FS_Z), (0.014, 0.01, 0.016), BLK, BLACK, bev=0.002)
        torus(g, (x0, SIGHT_Y, FS_Z), 'z', 0.019, 0.0019, BLK, BLACK, n=20, m=5)
        cylp(g, (x0 - 0.019, SIGHT_Y, FS_Z), (x0 + 0.019, SIGHT_Y, FS_Z), 0.0011, BLK, BLACK, n=4)
        cylp(g, (x0, SIGHT_Y - 0.019, FS_Z), (x0, SIGHT_Y + 0.019, FS_Z), 0.0011, BLK, BLACK, n=4)
    for (y, z) in ((0.48, -0.07), (0.60, -0.07), (0.48, -0.19), (0.60, -0.19)):
        rv(g, (x0 - 0.018, y, z), (-1, 0, 0), 0.0035, STEEL_C, STEEL, lvl=1)
    # Arka nişangâh (8; şekil 10, Levha A): üst çubuğun arka ucuna kelepçeli (20, yıldız tutamaklı) taban; enine geniş, pencereli
    # dik ayak (4) ve önünde üçgen göğüs; ayağın yuvasında halka gövde (15), arkasında delikli döner disk (16) ve körüklü lastik
    # göz kapağı; solda (+x) menteşeli kapak (3) ve tutamağı (6), sağda kulak, altta pim (7).
    zs = RS_Z
    yb = SB_Y + 0.013                         # üst çubuğun üst kenarı
    zp0, zp1 = zs + 0.006, zs + 0.016         # ayak levhası
    boxr(g, x0 - 0.021, x0 + 0.021, yb, yb + 0.007, zs - 0.004, zs + 0.072, bev=0.002)
    out = [(x0 - 0.021, yb + 0.007), (x0 + 0.021, yb + 0.007), (x0 + 0.019, SIGHT_Y - 0.03)]
    out += [(x0 + 0.0285 * math.cos(a), SIGHT_Y + 0.0285 * math.sin(a)) for a in [math.radians(-30 - 120 * k / 10) for k in range(11)]]
    out += [(x0 - 0.019, SIGHT_Y - 0.03)]
    plate(g, out, [rrect(x0 - 0.0095, yb + 0.02, x0 + 0.0095, SIGHT_Y - 0.042, 0.004, 2)], zp0, zp1, 'xy', bev=0.002)
    lathe(g, (x0, SIGHT_Y, zs), 'z', [(0.0165, -0.004), (0.028, -0.004), (0.028, 0.012), (0.0165, 0.012)], BLK, BLACK, n=24,
          closed=True)
    cyl(g, (x0, SIGHT_Y, zs - 0.0065), 0.0235, 0.005, 'z', STEEL_C, STEEL, n=24, bev=0.001)
    lathe(g, (x0, SIGHT_Y, zs - 0.009), 'z', [(0.012, 0.0), (0.0145, -0.005), (0.0125, -0.01), (0.0165, -0.017), (0.0195, -0.027),
                                             (0.0165, -0.0285), (0.009, -0.019), (0.0, -0.019)], RUBBER_C, RUBBER, n=14)
    with g.lvl(1):
        prism(g, [(zp1 - 0.001, yb + 0.007), (zs + 0.07, yb + 0.007), (zp1 - 0.001, SIGHT_Y - 0.036)], x0 - 0.003, x0 + 0.003, 'zy',
              bev=0.0015)
        # Kelepçe (20): çubuğu iki yandan kavrayan yanaklar, gövde yanında yıldız tutamak ve altıgen cıvata başı
        for s in (-1, 1):
            boxr(g, x0 + s * 0.007, x0 + s * 0.012, yb - 0.018, yb + 0.001, zs + 0.016, zs + 0.06, bev=0.0015)
        kz, ky = zs + 0.038, yb - 0.006
        star = [(kz + (0.0145 + 0.005 * math.cos(4 * a)) * math.cos(a), ky + (0.0145 + 0.005 * math.cos(4 * a)) * math.sin(a))
                for a in [2 * math.pi * k / 28 + math.pi / 4 for k in range(28)]]
        prism(g, star, x0 + 0.012, x0 + 0.021, 'zy', bev=0.002)
        cyl(g, (x0 + 0.023, ky, kz), 0.0055, 0.004, 'x', STEEL_C, STEEL, n=6)
        # Kapak (3) gövdenin sol yarısında, alt ucunda tutamak (6); sağda kulak; yuvada pim (7)
        lathe(g, (x0, SIGHT_Y, zs), 'z', [(0.0282, -0.002), (0.0315, -0.002), (0.0315, 0.008), (0.0282, 0.008)], BLK, BLACK, n=10,
              closed=True, a0=math.radians(-35), a1=math.radians(55))
        cyl(g, (x0 + 0.0315, SIGHT_Y - 0.02, zs + 0.003), 0.002, 0.009, 'x', STEEL_C, STEEL, n=6)
        cyl(g, (x0 + 0.039, SIGHT_Y - 0.02, zs + 0.003), 0.0048, 0.008, 'x', BLK, BLACK, n=10, pat=P_KNURL)
        cyl(g, (x0 - 0.031, SIGHT_Y, zs + 0.004), 0.0055, 0.01, 'z', BLK, BLACK, n=10)
        cyl(g, (x0, SIGHT_Y - 0.0325, zp1 + 0.0015), 0.003, 0.003, 'z', STEEL_C, STEEL, n=8)
    with g.lvl(2):
        # Diskin delikleri (halkanın içinden görünür) ve nişan deliği
        for k in range(6):
            a = 2 * math.pi * k / 6 + 0.5
            cyl(g, (x0 + 0.0105 * math.cos(a), SIGHT_Y + 0.0105 * math.sin(a), zs - 0.0038), 0.0017, 0.0006, 'z', BLK, BLACK, n=8)
        cyl(g, (x0, SIGHT_Y, zs - 0.0038), 0.0012, 0.0006, 'z', BLK, BLACK, n=8)
    # Destek kafesinin arka köşesinde üç delikli köşebent levha (Levha A)
    with g.lvl(1):
        plate(g, [(-0.64, SB_Y), (-0.74, SB_Y), (-0.74, SB_Y - 0.016), (-0.64, SB_Y - 0.062)],
              [circle(-0.663, SB_Y - 0.036, 0.0125, 14), circle(-0.692, SB_Y - 0.024, 0.009, 12), circle(-0.716, SB_Y - 0.0175, 0.0055, 10)],
              x0 - 0.005, x0 + 0.005, 'zy', bev=0.0015)
    # Miller (17 kısa: yükseliş, 18 uzun: yön; şekil 6(1)): kutunun altından çapraz aşağı ve arkaya, beşiğin sağ yüzünde
    # uçlara (koni, dişli uç, zincirli kapak). Destek kafesi ile beşik yüzü arasındaki boşlukta (x −0,092).
    xs, xt = SHAFT_X, x0 + 0.007
    for (pts_, zend, yend) in (([(xt, 0.476, -0.175), (xt, 0.455, -0.176), (-0.097, 0.40, -0.183), (xs, 0.30, -0.235), (xs, 0.205, -0.322),
                                 (xs, 0.145, -0.392), (xs, 0.122, -0.425)], -0.452, 0.118),
                                ([(xt, 0.476, -0.125), (xt, 0.455, -0.126), (-0.097, 0.40, -0.131), (xs, 0.30, -0.165), (xs, 0.19, -0.215),
                                  (xs, 0.11, -0.25), (xs, 0.082, -0.268)], -0.29, 0.078)):
        pts = smooth(pts_ + [(xs, yend, zend + 0.004)], 4)
        tube(g, pts, SHAFT_R, None, PAINT, n=10)
        with g.lvl(1):
            # Kutuya giriş bileziği, yol boyunca kelepçe
            cylp(g, (xt, 0.4705, pts_[0][2]), (xt, 0.452, pts_[0][2] - 0.0005), SHAFT_R + 0.004, STEEL_C, STEEL, n=12)
            for t in (0.45,):
                i = int(t * (len(pts) - 1))
                d = (pts[i + 1] - pts[i]).normalized()
                cylp(g, pts[i] - d * 0.007, pts[i] + d * 0.007, SHAFT_R + 0.0022, BRIGHT_C, STEEL, n=10)
        # Uç: koni, dişli uç (kapak takılı değil), beşik yüzüne braket
        lathe_seg(g, Vector((xs, yend, zend + 0.006)), Vector((xs, yend, zend - 0.024)),
                  [(SHAFT_R, 0.0), (SHAFT_R + 0.004, 0.25), (SHAFT_R + 0.004, 0.55), (0.009, 1.0)], STEEL_C, STEEL, n=12)
        cyl(g, (xs, yend, zend - 0.032), 0.0075, 0.016, 'z', BRIGHT_C, BRIGHT, n=10, pat=P_THREAD)
        boxr(g, -CR_X, xs + 0.004, yend - 0.008, yend + 0.008, zend - 0.016, zend + 0.002, bev=0.002)
        with g.lvl(2):
            # Kapak zincirde sarkar
            c0 = Vector((xs - 0.004, yend - SHAFT_R - 0.004, zend - 0.008))
            tube(g, smooth([tuple(c0), (xs - 0.006, yend - SHAFT_R - 0.02, zend - 0.016), (xs - 0.007, yend - SHAFT_R - 0.032, zend - 0.03)], 3),
                 0.0011, STEEL_C, STEEL, n=4)
            cyl(g, (xs - 0.007, yend - SHAFT_R - 0.04, zend - 0.034), 0.0105, 0.014, 'y', STEEL_C, STEEL, n=12, bev=0.0015,
                pat=P_KNURL)


def chest_mount(g):
    """Sol yanakta merdiven askı (2) ve mermi sandığı M2; kuşak sandığın üstünden besleme yoluna (Oujda, şekil 6(2)(3))."""
    x0 = 0.125
    # Askı: yanağa cıvatalı flanş (muylu somunu ortadaki delikten görünür), dört kol sandığın iç yüzüne, altta tabla
    fl = rrect(CH_Z - 0.095, -0.07, CH_Z + 0.095, 0.10, 0.02, 3)
    plate(Drop(g, (-1, 0, 0)), fl, [circle(0.0, 0.0, 0.036, 20)], CR_X, CR_X + 0.012, 'zy', bev=0.003)
    for (y, z) in ((0.07, CH_Z + 0.06), (0.07, CH_Z - 0.06), (-0.045, CH_Z + 0.06), (-0.045, CH_Z - 0.06)):
        boxr(g, CR_X + 0.012, x0, y - 0.009, y + 0.009, z - 0.009, z + 0.009, bev=0.002)
    boxr(g, CR_X + 0.012, x0 + 0.06, -0.068, -0.058, CH_Z - 0.075, CH_Z + 0.075, bev=0.002)
    for (y, z) in ((0.085, CH_Z + 0.08), (0.085, CH_Z - 0.08), (-0.055, CH_Z + 0.08), (-0.055, CH_Z - 0.08)):
        nut(g, (CR_X + 0.012, y, z), (1, 0, 0), 0.012, washer=False, lvl=1)
    ammo_chest(g, Tr(x0, 0.19, CH_Z))
    # Kuşak: sandığın üstünden içe, besleme yoluna; fişekler ileri bakar, beşte biri izli (kırmızı uç)
    xs = x0 + CH_L - 0.095
    pts = []
    x = xs
    while x > RX + 0.004:
        if x > x0 + 0.005:
            y = 0.19 + 0.0125
        else:
            t = (x0 + 0.005 - x) / (x0 + 0.005 - RX)
            y = lerp(0.19 + 0.0125, BY + 0.027, t * t * (3 - 2 * t))
        if x > xs - 0.03:
            y -= 0.012 * (1 - (xs - x) / 0.03)
        pts.append((x, y))
        x -= 0.0254
    for i, (x, y) in enumerate(pts):
        cartridge(g, (x, y, CART_Z), (0, 0, 1), tip=0xA02A20 if i % 5 == 2 else BLK, split=True)
        link_clip(g, (x, y - 0.0115, CART_Z + 0.035))
        link_clip(g, (x, y - 0.0115, CART_Z + 0.072))


def chute(g):
    """Boş halka oluğu (14): sağ besleme yolundan yanağın dışına, muylu eksenindeki ağza (torba yakası eş eksenli)."""
    path = smooth([(-0.053, 0.155, -0.06), (-0.074, 0.157, -0.06), (-0.086, 0.15, -0.056), (-0.0885, 0.12, -0.042),
                   (-0.0885, 0.075, -0.018), (-0.0885, 0.04, -0.003)], 3)
    sweep(g, path, [(-0.011, -0.025), (0.011, -0.025), (0.011, 0.025), (-0.011, 0.025)], up=(0, 0, 1))
    box(g, (-0.0535, 0.155, -0.06), (0.002, 0.03, 0.05), BLK, BLACK, lvl=1)
    lathe(g, (0, 0, 0), 'x', [(0.0255, -0.071), (0.042, -0.071), (0.042, -0.099), (0.046, -0.103), (0.046, -0.1055),
                              (0.040, -0.1055), (0.040, -0.102), (0.0255, -0.102)], n=24, closed=True)
    with g.lvl(2):
        rv(g, (-0.0995, 0.10, -0.03), (-1, 0, 0), 0.004)
        rv(g, (-0.0995, 0.13, -0.045), (-1, 0, 0), 0.004)


BUSH = dict(A=Vector((-0.065, BY + J_R + 0.031, 0.205)), B=Vector((-0.058, BY - J_R - 0.024, 0.215)))


def pitch_hoses(g):
    """Hortumların ceket tarafı: rakordan dışa ve muylu eksenine iner, eksende kısa düz kısım (dönen kısımla birleşir)."""
    (xa, _), (xb, _) = hose_ends()
    a0, b0 = BUSH['A'], BUSH['B']
    pa = smooth([tuple(a0), (-0.09, 0.235, 0.20), (-0.13, 0.242, 0.185), (-0.17, 0.228, 0.16), (-0.205, 0.188, 0.125),
                 (-0.228, 0.128, 0.08), (-0.243, 0.07, 0.04), (-0.252, 0.032, 0.013), (-0.262, 0.011, 0.003)], 4)
    pa += [Vector((xa + 0.012, 0, 0)), Vector((xa, 0, 0))]
    pb = smooth([tuple(b0), (-0.09, 0.035, 0.21), (-0.14, 0.028, 0.19), (-0.20, 0.03, 0.16), (-0.27, 0.035, 0.12),
                 (-0.33, 0.035, 0.075), (-0.37, 0.024, 0.033), (-0.392, 0.009, 0.008)], 4)
    pb += [Vector((xb + 0.016, 0, 0)), Vector((xb, 0, 0))]
    for key, pts in (('A', pa), ('B', pb)):
        hr = HOSE[key]
        tube(g, pts, hr, RUBC, RUBBER, n=10)
        d = (pts[1] - pts[0]).normalized()
        cylp(g, pts[0] - d * 0.004, pts[0] + d * 0.024, hr + 0.003, BRASS_C, BRASS, n=10)
        with g.lvl(1):
            cylp(g, pts[0] + d * 0.03, pts[0] + d * 0.042, hr + 0.0022, STEEL_C, STEEL, n=10)


# ================================================================ tüfek: beşikle birlikte yükselir (pitch). Gerçekte kaidenin yaylı
# geri tepme düzeneğinde kısa kayar (boyu belgesiz); oyun bu topta namlu grubunu oynatmaz, ayrı parça bir çizim fazla olurdu.
def recoil(g):
    with g.part('pitch'):
        receiver(g)
        jacket(g)


def receiver(g):
    """Gövde: perçinli yan levhalar, menteşeli üst kapak, muylu bloğu, tutamaksız esnek arka levha ve tampon ucu, sağda doldurma
    sürgüsü, iki yanda besleme yolu, üstte katlı gez (şekil 1, 1945 fotoğrafı)."""
    G, S = GUNC, STEEL
    zc0 = -0.225                      # kapağın arka kenarı
    boxr(Drop(g, (0, 0, -1), (0, 0, 1)), -RX, RX, R_BOT, R_TOP, R_BACK, zc0, G, S, bev=0.003)
    boxr(Drop(g, (0, 0, 1), (0, 0, -1)), -RX, RX, R_BOT, R_TOP, zc0, R_FRONT, G, S, bev=0.003)
    # Üst kapak: önde menteşe, arkada mandal
    boxr(Drop(g, (0, -1, 0)), -0.0505, 0.0505, R_TOP, R_TOP + 0.016, zc0, R_FRONT, G, S, bev=0.006)
    with g.lvl(1):
        boxr(g, -0.012, 0.012, R_TOP + 0.016, R_TOP + 0.021, zc0 + 0.03, R_FRONT - 0.03, G, S, bev=0.002)
        cyl(g, (0, R_TOP + 0.009, R_FRONT - 0.005), 0.0065, 0.106, 'x', G, S, n=8)
        boxr(g, -RX - 0.006, -RX, R_TOP + 0.002, R_TOP + 0.014, zc0 - 0.004, zc0 + 0.024, G, S, bev=0.0015)
        cyl(g, (-RX - 0.009, R_TOP + 0.008, zc0 + 0.01), 0.008, 0.007, 'x', G, S, n=12)
    # Muylu bloğu
    boxr(g, -0.0545, 0.0545, R_BOT - 0.002, R_TOP + 0.004, R_FRONT, 0.10, G, S, bev=0.003)
    # Arka levha (tutamaksız esnek levha D35272), tampon ucu, mandal
    boxr(g, -0.056, 0.056, R_BOT - 0.005, R_TOP + 0.005, -0.47, R_BACK, G, S, bev=0.004)
    cyl(g, (0, BY, -0.488), 0.018, 0.036, 'z', G, S, n=16)
    cyl(g, (0, BY, -0.514), 0.020, 0.018, 'z', G, S, n=18, bev=0.002, pat=P_KNURL)
    with g.lvl(1):
        tube(g, smooth([(0.0, R_TOP + 0.0, -0.468), (0.0, R_TOP + 0.012, -0.482), (0.0, R_TOP + 0.016, -0.502)], 3), 0.004, G, S, n=6)
        box(g, (0, R_BOT + 0.006, -0.474), (0.03, 0.012, 0.008), G, S, bev=0.002)
    # Perçin sıraları (iki yan)
    with g.lvl(2):
        for s in (-1, 1):
            xs = s * RX
            rv_line(g, (xs, 0.168, -0.44), (xs, 0.168, -0.24), 7, (s, 0, 0), 0.004, G, S)
            rv_line(g, (xs, 0.090, -0.44), (xs, 0.090, -0.26), 6, (s, 0, 0), 0.004, G, S)
            rv_line(g, (xs, 0.090, -0.09), (xs, 0.090, 0.03), 5, (s, 0, 0), 0.004, G, S)
            for z in (0.055, 0.085):
                rv(g, (s * 0.0545, 0.17, z), (s, 0, 0), 0.0045, G, S)
    # Besleme yolu: solda kuşak girişi, sağda halka çıkışı (koyu oyuk)
    for s in (-1, 1):
        boxr(Drop(g, (-s, 0, 0)), s * (RX - 0.0005), s * (RX + 0.0012), 0.136, 0.174, FEED[0], FEED[1], BLK, BLACK)
    with g.lvl(2):
        box(g, (RX + 0.003, 0.172, -0.03), (0.006, 0.006, 0.05), G, S, bev=0.001)
    # Doldurma sürgüsü: kızak, iki mil, sürgü, T kol (sağ yan, z' −0,25…−0,44)
    zr0, zr1 = -0.44, -0.25
    xo = -RX
    boxr(g, xo - 0.006, xo, 0.152, 0.162, zr0, zr1, G, S, bev=0.0015)
    boxr(g, xo - 0.006, xo, 0.090, 0.100, zr0, zr1, G, S, bev=0.0015)
    for z in (zr0 + 0.006, zr1 - 0.006):
        boxr(g, xo - 0.009, xo, 0.090, 0.162, z - 0.006, z + 0.006, G, S, bev=0.0015)
    for y in (0.142, 0.110):
        cyl(g, (xo - 0.0055, y, (zr0 + zr1) / 2), 0.0042, zr1 - zr0 - 0.02, 'z', BRIGHT_C, BRIGHT, n=8)
    boxr(g, xo - 0.013, xo - 0.001, 0.102, 0.150, -0.355, -0.325, G, S, bev=0.002)
    cyl(g, (xo - 0.022, 0.126, -0.34), 0.0045, 0.018, 'x', G, S, n=8)
    cyl(g, (xo - 0.031, 0.126, -0.34), 0.0065, 0.042, 'y', G, S, n=10, bev=0.0015)
    with g.lvl(2):
        for z in (zr0 + 0.006, zr1 - 0.006):
            for y in (0.157, 0.095):
                rv(g, (xo - 0.009, y, z), (-1, 0, 0), 0.003, G, S)
    # Gez (katlı, gövdenin üstünde arkada)
    with g.lvl(1):
        boxr(g, -0.012, 0.012, R_TOP, R_TOP + 0.036, -0.305, -0.287, G, S, bev=0.002)
        boxr(g, -0.007, 0.007, R_TOP + 0.031, R_TOP + 0.038, -0.415, -0.29, G, S, bev=0.0015)
        boxr(g, -0.012, 0.012, R_TOP + 0.029, R_TOP + 0.045, -0.37, -0.358, G, S, bev=0.0015)
        boxr(g, -0.009, 0.009, R_TOP, R_TOP + 0.012, -0.42, -0.405, G, S, bev=0.0015)
    g.oil.append((tuple(g.world((0.0, BY, -0.2))), 0.08))


def jacket(g):
    """Su ceketi (45 in namlu): arka bilezik, düz gövde, ön bant, mazgallı ön kapak ve ağız salmastrası; üstte ve altta arka
    rakorlar (hortumlar), önde altta boşaltma tapası ve ceketteki kendi arpacığı (şekil 1, 3; Oujda)."""
    G, S = GUNC, STEEL
    prof = [(0.0, 0.1005), (J_SLEEVE, 0.1005), (J_SLEEVE, 0.168), (J_R + 0.0015, 0.174), (J_R, 0.176), (J_R, 1.068),
            (J_R + 0.003, 1.071), (J_R + 0.003, 1.094), (J_R - 0.001, 1.097), (J_R - 0.001, 1.112), (J_R - 0.006, 1.118), (0.030, 1.12),
            (0.030, 1.128), (0.022, 1.135), (0.0075, 1.135), (0.0075, 1.13), (0.0, 1.13)]
    lathe(g, (0, BY, 0), 'z', prof, G, S, n=30)
    with g.lvl(1):
        torus(g, (0, BY, 0.135), 'z', J_SLEEVE, 0.0012, G, S, n=30, m=4)
        # Mazgallı ön kapak (8 diş), anahtar delikleri, ağız deliği
        for k in range(8):
            a = 2 * math.pi * k / 8
            box(g, (0.058 * math.cos(a), BY + 0.058 * math.sin(a), 1.116), (0.012, 0.016, 0.006), BLK, BLACK, M=Rz(a))
        for k in range(6):
            a = 2 * math.pi * k / 6 + 0.3
            cyl(g, (0.043 * math.cos(a), BY + 0.043 * math.sin(a), 1.1195), 0.0045, 0.002, 'z', BLK, BLACK, n=8)
        cyl(g, (0, BY, 1.13), 0.0072, 0.001, 'z', BLK, BLACK, n=10)
    # Arpacık (ceket kelepçesinde dikdörtgen çerçeve), boşaltma tapası
    with g.lvl(1):
        lathe(g, (0, BY, 0), 'z', [(J_R, 1.025), (J_R + 0.003, 1.026), (J_R + 0.003, 1.044), (J_R, 1.045)], G, S, n=30, closed=True)
        boxr(g, -0.008, 0.008, BY + J_R, BY + J_R + 0.012, 1.028, 1.042, G, S, bev=0.002)
        for x in (-0.012, 0.012):
            boxr(g, x - 0.0018, x + 0.0018, BY + J_R + 0.012, BY + J_R + 0.042, 1.033, 1.037, G, S)
        boxr(g, -0.014, 0.014, BY + J_R + 0.039, BY + J_R + 0.0428, 1.033, 1.037, G, S)
        cyl(g, (0, BY + J_R + 0.024, 1.035), 0.0012, 0.022, 'y', G, S, n=4)
        nut(g, (0, BY - J_R, 1.04), (0, -1, 0), 0.014, col=G, cls=S, washer=False, lvl=1)
    # Rakorlar: üstte (A) ve altta (B), sağa dönük dirsek
    for key, sgn, z, rr in (('A', 1, 0.205, 0.016), ('B', -1, 0.215, 0.013)):
        y0 = BY + sgn * (J_R - 0.003)
        cyl(g, (-0.004, y0 + sgn * 0.011, z), rr, 0.022, 'y', G, S, n=12)
        cyl(g, (-0.004, y0 + sgn * 0.026, z), rr * 1.08, 0.009, 'y', G, S, n=6, bev=0.001)
        p = BUSH[key]
        sphere(g, (-0.006, p.y, z), rr * 0.8, G, S, n=10, m=5)
        cylp(g, (-0.006, p.y, p.z), (p.x + 0.006, p.y, p.z), 0.0095 if key == 'A' else 0.008, G, S, n=10)
    g.oil.append((tuple(g.world((0.0, BY + J_R, 0.205))), 0.03))
