# 120 mm Gun M1 / 120 mm Antiaircraft Mount M1 (ABD), mevzide: iki boji sökülmüş, dört kol krikolarında açık (ayrıntılı model,
# 2026-12-19).
# Kaynaklar: Ordnance Catalog 1944 s.216–217 (ref/aa120/01–02: muylu yerden 79 in, platform 36 in, kol köşegeni ~33 ft, ağızdan
# kama halkası arkasına 291 in, −5…+80°, dik sürgülü kama, değişken geri tepmeli hidropnömatik fren, Power Rammer M9 beşiğin
# solunda, tepsi kamanın üstünde ve solunda, tapa makinesi sürgüye dişliyle bağlı, denge silindirleri ve basınç tankı,
# çalışma platformları ve veri alıcıları, yan kollarda 15 t hidrolik kriko, kaidenin altında toprak tırnakları);
# müze fotoğrafları (cikti/aa120/web): Mobile AL (Commons "120mmM1AAgun.JPG", "120 mm gun.jpg"; 447bg.org), CAF Dallas,
# Tacoma, Ft Lee (yürüyüş), Aberdeen; AA Journal 1953–54 kapakları (mürettebat platformda, oturan nişancı).
# Düzen (oyun ekseni: +x nişancının solu, z namlu):
#   beşik: namlunun altında uzun kutu oluk; boyundurukta ve ortada kaldırma kulakları; namlunun iki yanında boyunduruğun önünde
#     iki taşıyıcı çubuk ve iki kelepçe (namluyla geri teper); namlunun altında yan yana iki fren/geri getirici silindiri namluyla
#     geri teper: boyunduruktaki burçlardan geçer, ön uçtaki çatalla ön kelepçenin dilinden asılı (Mobile ve CAF yan görünüşte
#     boyunduruğun önünde ~1 m; Ft Lee seyir görünüşünde namlu geri çekili, çatal boyundurukta), piston çubukları beşiğin arka
#     bölmesine bağlı; tek yükseliş yayı ortada, beşiğin altında (önden fotoğraf); pinyon üst kundağın ortasında; sol kirişte
#     ateşleme kolu.
#   M9 sürme kutusu namlunun üstünde: arka yüzü kama yüzüyle aynı hizada (iki kadran), sağda kısa (yan kapaklı), solda öne uzanan
#     zincir yatağı (künye: CAF 18); sol arkada dişli göbekli sürme kutusu; üstte motor ve dişliyle bağlı tapa makinesi, arka üstte
#     kaldırılmış tepsi kafesi.
#   denge: muylu göbeklerinde iki zincir tekerleği (beşikle döner); yassı yaprak zincir tekerleğin arka üstüne sarılı, muylunun
#     0,41 m arkasından dik iner, güvertedeki kılavuz kutusundan alttaki hidropnömatik silindire (görünmez; arkadan görünüşte iki
#     dik zincir, yandan görünüşte tekerlek); ön ortada boyuna basınç tankı.
#   sol (+x): yuvarlak kolon muylunun 0,7 m önünde (dışa bakan pencereli alıcı başı, dişli kutusunun ön ve arka yüzünde el çarkı;
#     Commons 03), dışında kolona dönük oturan nişancı (AA Journal 1954); kolonla muylu arasında üç lambalı denetim kutusu
#     yığını (Commons 03); sol arkada pompa ve arkaya bakan pervaneli motoru; sol önde dönüş hidrolik motoru.
#   sağ (−x): muylunun arkasında kutu kolon (dışa bakan baş, arkaya bakan büyük ve dışa bakan küçük el çarkı, dibinde cıvatalı
#     dişli kapağı; Alabama arkadan ve sağdan); ortada alçak lambalı kutu; önde pompa ve motoru (yuvarlak kapak dışa), yanakta
#     yükseliş dişli kutusu; ön köşede ayaklı ölçü kutusu; arka köşede çatallı dayanak ve kancalı boru.
#   platform: 0,91 m'de döner güverte (iç kısım baklava sac, kanatlar delikli sac), arka sol köşede basamak; muyluların
#     arasında kuyu, arkada açık yarık (60–80°'de kama ve tepsi iner; yatak bileziğinin üst flanşı orada açık).
#   taban: sekizgen kaide (toprak tırnakları, sabit dönüş davulu, su terazileri, veri kablosu kutusu), dört kutu kol (menteşe
#     kulakları, uçta vidalı kriko ve taban, ön ve arka kolda boji yuvası, yan kolların kökünde hidrolik kriko ve pompası),
#     hazır mermi (M73 mermisi zeytin yeşili, sarı şerit; M24 pirinç kovan ve tıpası; lif kutular; kalas), boş kovanlar.
# Tahminler (belgesiz): kama arkası muylunun 0,62 m arkasında (ağız 6,77 m önde), muylu dönüş ekseninin 0,55 m arkasında,
#   geri tepme 0,93 m (0°) / 0,53 m (80°; boyunduruğun önünde görünen geri tepen silindir boyu sınırlar); fren silindirlerinin
#   namluyla geri teptiği (seyir fotoğrafından çıkarım) ve çubuk bağlantısı; denge düzeninin geometrisi (zincir tekerleği muyluyla
#   eş merkezli varsayıldı, fotoğrafta merkezi ~0,4 m aşağıda görünüyor; zincir eni 0,07 m, fotoğrafta ~0,15 m; silindirler
#   görünmez); kolonların görevleri ve yerleri (sağ kolonun z'si), sürme kutusunun boyları, güverte biçimi, yatak bileziğinin
#   arka açıklığı.
# Boya: Ordnance kuralı "ENAMEL, synthetic, olive-drab, lusterless" (TM 9-850; 120 mm'ye özgü değil); oyunun ABD rengi.
import random
from toplar_kit import *
import toplar_kit as _K

# Küçük geometrik pah UV'yi ufalıyor (her pah şeridi ve köşe üçgeni ayrı ada, ada başına kenar payı): pişirme her kenara
# zaten BEVEL yarıçaplı yuvarlak normal veriyor, BEV_MIN'den küçük pah atılır (aa37m). Kitin kendi içindeki çağrılar etkilenmez.
BEV_MIN = 0.0125


def _bev(a, k, i):
    if 'bev' in k:
        if k['bev'] < BEV_MIN:
            k['bev'] = 0.0
    elif len(a) > i and a[i] < BEV_MIN:
        a = a[:i] + (0.0,) + a[i + 1:]
    return a, k


def box(g, *a, **k):
    a, k = _bev(a, k, 4)
    _K.box(g, *a, **k)


def boxr(g, *a, **k):
    a, k = _bev(a, k, 8)
    _K.boxr(g, *a, **k)


def cyl(g, *a, **k):
    a, k = _bev(a, k, 8)
    _K.cyl(g, *a, **k)


def cylp(g, *a, **k):
    a, k = _bev(a, k, 7)
    _K.cylp(g, *a, **k)


def prism(g, *a, **k):
    a, k = _bev(a, k, 6)
    _K.prism(g, *a, **k)


def plate(g, *a, **k):
    a, k = _bev(a, k, 7)
    _K.plate(g, *a, **k)


def hexa(g, *a, **k):
    a, k = _bev(a, k, 3)
    _K.hexa(g, *a, **k)


def hinge(g, c, axis, r, L, knuckles=3, col=None, cls=PAINT, lvl=None, pin=True):
    """Kitin menteşesi, pahsız (boğum pahları ayrı UV adalarıydı)."""
    with g.at(Tr(*c) @ frame(axis)):
        step = L / knuckles
        for k in range(knuckles):
            cyl(g, (0, 0, -L / 2 + step * (k + 0.5)), r, step * 0.92, 'z', col, cls, n=16, lvl=lvl)
        if pin:
            cyl(g, (0, 0, 0), r * 0.42, L + r * 0.6, 'z', BRIGHT_C, BRIGHT, n=10, lvl=lvl)
            cyl(g, (0, 0, L / 2 + r * 0.3), r * 0.62, r * 0.25, 'z', STEEL_C, STEEL, n=10, lvl=2)

BOYA = 0x5A5C38        # zeytin yeşili mat sentetik emaye (oyunun ABD topları: structures.ts GUN_PAINT od)
PRIMER = 0x7A3E2C      # kırmızı-kahve demir oksit astar (ton tahmin)
WEAR = 0.8             # sabit bataryada bakımlı ama kullanılmış
DUST = 0x9A8F78        # gri-kahve toprak tozu
MUD = 0x55493A
PITCH = (0.0, 2.01, -0.55)
TIP = (0.0, 0.12, 6.77)
ELEV = (-5.0, 80.0)
RECOIL = (0.93, 0.53)  # geri tepme 0°'de ve 80°'de (tahmin: geri tepen silindirlerin boyunduruk önündeki ~1 m'lik boyu
#                        sınırlar, Mobile ve CAF yan görünüş; denetim betiği okur)
BEVEL = 0.01
SOOT = 0.9
LOD_TRIS = (18000, 3200)

D = 0x2E3133           # koyu çelik
OD_AMMO = 0x50533A     # mermi gövdesi: zeytin yeşili
YEL = 0xC8A12A         # mermi işaretleri: sarı
FUZE_C = 0x9A8656      # M61 tapası (pirinç tonu; tahmin)
PLUG_C = 0x8E7C5E      # Palmatex tıpa
GRY = 0x3C3F41         # koyu kauçuk hortum, conta

TY, TZ = PITCH[1], PITCH[2]
BY = TIP[1]            # namlu ekseni muylunun 0,12 m üstünde
DECK = 0.91            # platformun üstü
WFR = 0.04             # kanat kenar çerçevesinin eni
ARMS = ((0.0, 4.80, True), (90.0, 3.50, False), (180.0, 4.80, True), (270.0, 3.50, False))  # azimut (0 = +z, 90 = +x), kriko ekseni
HR, HY = 0.88, 0.24    # kol menteşe pimi (yarıçap, yükseklik)
ROOT = 0.96            # kol gövdesinin başı
EQ_R = 0.40            # denge zinciri tekerleğinin iz yarıçapı (muylu ekseninde; tahmin)
EQ_T = 0.026           # yaprak zincirin kalınlığı
EQ_X = (0.455, 0.525)  # zincirin x aralığı (sol; sağ simetrik; tekerlek kanalı 0,452–0,528)
EQ_RC = EQ_R + EQ_T / 2 + 0.002
EQ_Z = TZ - EQ_RC      # dik inen zincirin z'si (muylunun 0,41 m arkasında)
EQ_BOT = 1.03          # zincirin güvertedeki kılavuz kutusuna girdiği yükseklik
_pa = math.radians(255.0)
PIN_Y, PIN_Z = TY + 1.105 * math.sin(_pa), TZ - 1.105 * math.cos(_pa)   # yükseliş pinyonu (muylu çevresinde 255°)
COL_L = (0.88, 0.15)   # sol yuvarlak kolon (x, z)
COL_R = (-0.87, -1.00)  # sağ arka kutu kolon


def lerp(a, b, t):
    return a + (b - a) * t


def oil(g, p, r):
    """Yağ lekesi: p parçanın ekseninde (pişirme dinlenme duruşunda mutlak konuma bakar)."""
    g.oil.append((tuple(g.world(p)), r))


def nut(g, c, normal, s, h=None, col=None, cls=PAINT, washer=True, lvl=2):
    """Altıgen somun ya da cıvata başı: c yüzeyde, normal dışa (gövdedekiler topla birlikte boyalı). Pahsız ve alt yüzsüz:
    pah şeritleri ve oturan gizli alt yüzler somun başına ~3–8 UV adası ekliyordu (kenar yuvarlağı pişirmede)."""
    h = h or s * 0.55
    base = h * 0.24 if washer else 0.0
    with g.at(Tr(*c) @ frame(normal)):
        d = Drop(g, (0, 0, -1))
        if washer:
            cyl(d, (0, 0, base / 2), s * 0.82, base, 'z', col, cls, n=10, lvl=lvl)
        cyl(d, (0, 0, base + h / 2), s / math.sqrt(3), h, 'z', col, cls, n=6, lvl=lvl)


def nut_ring(g, c, axis, R, n, s, col=None, cls=PAINT, a0=0.0, lvl=2, washer=False):
    M = Tr(*c) @ frame(axis)
    nrm = tuple(M.to_3x3() @ Vector((0, 0, 1)))
    for k in range(n):
        a = a0 + 2 * math.pi * k / n
        nut(g, tuple(M @ Vector((R * math.cos(a), R * math.sin(a), 0))), nrm, s, col=col, cls=cls, washer=washer, lvl=lvl)


def nut_line(g, p0, p1, n, normal, s, col=None, cls=PAINT, lvl=2):
    p0, p1 = Vector(p0), Vector(p1)
    for k in range(n):
        nut(g, tuple(p0.lerp(p1, k / max(1, n - 1))), normal, s, col=col, cls=cls, washer=False, lvl=lvl)


def rv(g, c, normal, r, col=None, cls=PAINT, lvl=2):
    """Yuvarlak başlı perçin: basık profil, bütün yüzler eksenden 38°'den az sapar, perçin tek UV adası olur (aa120j)."""
    lathe(g, (0, 0, 0), 'z', [(r, 0.0), (r * 0.6, r * 0.31), (0.0, r * 0.48)], col, cls, n=6, M=Tr(*c) @ frame(normal), lvl=lvl)


class Drop:
    """Kitin biçimini kurar, verilen yönlere bakan düz yüzlerini atarak ekler (aa76): ince levhanın gövdeye oturan gizli
    yüzü seyreltmede açığa çıkıp kara görünmesin."""

    def __init__(self, g, *dirs):
        self._g, self._dirs = g, [Vector(d) for d in dirs]

    def __getattr__(self, name):
        return getattr(self._g, name)

    def put(self, bm, *a, **k):
        bm.normal_update()
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if any(f.normal.dot(d) > 0.95 for d in self._dirs)], context='FACES')
        self._g.put(bm, *a, **k)


UP, DOWN = (0, 1, 0), (0, -1, 0)
SEC = 12   # tam halkada yay sayısı (~30°)


def lathe_sec(g, c, axis, prof, col=None, cls=PAINT, n=24, closed=False, M=None, pat=None, lvl=None, a0=0.0, a1=None, wc=None,
              parts=None, out=None, caps=True):
    """Kitin lathe'i gibi, ama eksene bakan ince halka bantlar (düz halka, basık koni) ayrı yaylara bölünür: tek parça halka
    UV'de içi boş, kutusu geniş bir ada oluyordu (aa37m, aa57). Eksenden dışa bakan bantlar tek parça kalır, eksene inen disk
    bölünmez. Yüz yönü profilden: kapalı profilde sarımdan, açıkta `out` (+1: (dr, dt) adımının sağı dışarı)."""
    full = a1 is None
    span = 2 * math.pi if full else a1 - a0
    P = [tuple(p) for p in prof] + ([tuple(prof[0])] if closed else [])
    if out is None:
        A = sum(P[i][0] * P[i + 1][1] - P[i + 1][0] * P[i][1] for i in range(len(P) - 1))
        out = 1.0 if A > 0 else -1.0
    segs = [(P[i], P[i + 1]) for i in range(len(P) - 1) if math.hypot(P[i + 1][0] - P[i][0], P[i + 1][1] - P[i][1]) > 1e-9]
    runs = []
    for sg in segs:
        (r0, t0), (r1, t1) = sg
        ax = abs(r1 - r0) > 0.64 * math.hypot(r1 - r0, t1 - t0)
        if runs and runs[-1][0] == ax:
            runs[-1][1].append(sg)
        else:
            runs.append([ax, [sg]])
    T = Tr(*c) @ (M or _K.ID) @ _K._axis(axis)
    for ax, ss in runs:
        pts = [ss[0][0]] + [b for _, b in ss]
        rmin, rmax = min(p[0] for p in pts), max(p[0] for p in pts)
        k = 1
        if ax and rmin > 1e-6:
            want = parts if parts else (span / (2 * math.pi) * SEC if rmax >= 0.15 and rmin > 0.55 * rmax else 1)
            k = min((d for d in range(1, n + 1) if n % d == 0), key=lambda d: abs(d - want))
        per = n // k
        for q in range(k):
            bm = bmesh.new()
            ring = full and k == 1
            cnt = per if ring else per + 1
            angs = [a0 + span * (q * per + j) / n for j in range(cnt)]
            rings = [[bm.verts.new((0.0, 0.0, t))] if r < 1e-7 else [bm.verts.new((r * math.cos(a), r * math.sin(a), t)) for a in angs]
                     for (r, t) in pts]
            for i in range(len(pts) - 1):
                A_, B_ = rings[i], rings[i + 1]
                (r0, t0), (r1, t1) = pts[i], pts[i + 1]
                for j in range(per):
                    j2 = (j + 1) % cnt if ring else j + 1
                    if len(A_) == 1:
                        f = bm.faces.new((A_[0], B_[j2], B_[j]))
                    elif len(B_) == 1:
                        f = bm.faces.new((A_[j], A_[j2], B_[0]))
                    else:
                        f = bm.faces.new((A_[j], A_[j2], B_[j2], B_[j]))
                    f.normal_update()
                    am = angs[j] + span / n / 2
                    if f.normal.dot(Vector(((t1 - t0) * math.cos(am), (t1 - t0) * math.sin(am), -(r1 - r0)))) * out < 0:
                        f.normal_flip()
            bmesh.ops.transform(bm, matrix=T, verts=bm.verts)
            g.put(bm, col, cls, pat, wc, lvl)
    if not full and closed and caps:
        # kısmi döndürmede kapalı kesitin iki ucu
        for a, sg in ((a0, -1.0), (a0 + span, 1.0)):
            bm = bmesh.new()
            f = bm.faces.new([bm.verts.new((r * math.cos(a), r * math.sin(a), t)) for (r, t) in prof])
            f.normal_update()
            if f.normal.dot(Vector((-math.sin(a), math.cos(a), 0.0))) * sg < 0:
                f.normal_flip()
            bmesh.ops.transform(bm, matrix=T, verts=bm.verts)
            g.put(bm, col, cls, pat, wc, lvl)


def top_face(g, poly, y, col=None, cls=PAINT, pat=None, lvl=None):
    """Tek yüzlü yatay levha üstü (yukarı bakar), (x, z) çokgeni: kalınlığın kenarları etek ve kenar saclarının arkasında."""
    bm = bmesh.new()
    f = bm.faces.new([bm.verts.new((x, y, z)) for x, z in poly])
    f.normal_update()
    if f.normal.y < 0:
        f.normal_flip()
    g.put(bm, col, cls, pat, lvl=lvl)


def offset_loop(poly, d):
    """Kapalı 2B çokgeni d kadar büyütür (d < 0 küçültür), köşeler gönyeli."""
    n = len(poly)
    A = sum(poly[i][0] * poly[(i + 1) % n][1] - poly[(i + 1) % n][0] * poly[i][1] for i in range(n))
    sg = 1.0 if A > 0 else -1.0
    res = []
    for i in range(n):
        p0, p1, p2 = Vector(poly[i - 1]), Vector(poly[i]), Vector(poly[(i + 1) % n])
        e0, e1 = (p1 - p0).normalized(), (p2 - p1).normalized()
        n0, n1 = Vector((e0.y, -e0.x)) * sg, Vector((e1.y, -e1.x)) * sg
        m = n0 + n1
        m = m / max(1e-6, m.dot(n1))
        res.append(tuple(p1 + m * d))
    return res


def sweep_u(g, pts, prof, col=None, cls=PAINT, up=(0, 1, 0), su=None, lvl=None):
    """Kitin sweep'i gibi, ama ölçek yalnız kesitin u ekseninde (yaprak zincirin kalınlığı): yan yüzler düz, tek parça kalır."""
    bm = bmesh.new()
    P = [Vector(p) for p in pts]
    upv = Vector(up)
    rings = []
    for i, p in enumerate(P):
        if i == 0:
            t = P[1] - P[0]
        elif i == len(P) - 1:
            t = P[-1] - P[-2]
        else:
            t = (P[i + 1] - P[i]).normalized() + (P[i] - P[i - 1]).normalized()
        t.normalize()
        uu = upv.cross(t)
        if uu.length < 1e-6:
            uu = Vector((1, 0, 0)).cross(t)
        uu.normalize()
        vv = t.cross(uu).normalized()
        k = 1.0 if su is None else su[i]
        rings.append([bm.verts.new(p + q[0] * k * uu + q[1] * vv) for q in prof])
    m = len(prof)
    for i in range(len(rings) - 1):
        A_, B_ = rings[i], rings[i + 1]
        for j in range(m):
            j2 = (j + 1) % m
            bm.faces.new((A_[j], A_[j2], B_[j2], B_[j]))
    bm.faces.new(rings[0])
    bm.faces.new(rings[-1][::-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    g.put(bm, col, cls, lvl=lvl)


def band(g, pts, y0, y1, col=None, cls=PAINT, lvl=None, closed=True):
    """Tek yüzlü dik etek: (x, z) çizgisi boyunca y0..y1, yüzler dışa (merkezden uzağa) bakar."""
    bm = bmesh.new()
    lo = [bm.verts.new((p[0], y0, p[1])) for p in pts]
    hi = [bm.verts.new((p[0], y1, p[1])) for p in pts]
    n = len(pts)
    for i in range(n if closed else n - 1):
        j = (i + 1) % n
        f = bm.faces.new((lo[i], lo[j], hi[j], hi[i]))
        f.normal_update()
        c = f.calc_center_median()
        if f.normal.x * c.x + f.normal.z * c.z < 0:
            f.normal_flip()
    g.put(bm, col, cls, lvl=lvl)


def quad(g, pts, nrm, col=None, cls=PAINT, lvl=None):
    """Tek yüzlü dörtgen, nrm yönüne bakar: ince kapalı levha seyreltmede iki yüzünden rastgele birini bırakıyordu (orta
    görünüşte yarık kenarı kara ya da kayıp)."""
    bm = bmesh.new()
    f = bm.faces.new([bm.verts.new(p) for p in pts])
    f.normal_update()
    if f.normal.dot(Vector(nrm)) < 0:
        f.normal_flip()
    g.put(bm, col, cls, lvl=lvl)


def rim_frame(g, W, I, y0, y1, col=None, cls=PAINT, lvl=None):
    """Levha kenar çerçevesi: dış çizgi W ile iç çizgi I ((x, z), aynı sayıda nokta) arasında üst şerit, dışta ve içte dik yüz,
    uçlarda kapak; altı açık (y0..y1; seyreltmede en çok y0 düzlemine yatar). Her kenar ayrı parça: bükük tek şeridin UV adası
    kanadın bütün dikdörtgenini kaplıyor, doluluğu %3 düşürüyordu."""
    n = len(W)
    for k in range(n - 1):
        bm = bmesh.new()
        wt = [bm.verts.new((W[j][0], y1, W[j][1])) for j in (k, k + 1)]
        it = [bm.verts.new((I[j][0], y1, I[j][1])) for j in (k, k + 1)]
        wb = [bm.verts.new((W[j][0], y0, W[j][1])) for j in (k, k + 1)]
        ib = [bm.verts.new((I[j][0], y0, I[j][1])) for j in (k, k + 1)]
        top = bm.faces.new((wt[0], wt[1], it[1], it[0]))
        bm.faces.new((wb[0], wb[1], wt[1], wt[0]))
        bm.faces.new((it[0], it[1], ib[1], ib[0]))
        if k == 0:
            bm.faces.new((wb[0], wt[0], it[0], ib[0]))
        if k == n - 2:
            bm.faces.new((ib[1], it[1], wt[1], wb[1]))
        top.normal_update()
        if top.normal.y < 0:
            bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
        g.put(bm, col, cls, lvl=lvl)


def tag1(g, c, normal, up, w, h, col=0xA8AAA6, cls=BRIGHT):
    """Künye: levha düzey 1 (yüzeye oturan arka yüzü atılır), köşe perçinleri düzey 2 (aa76)."""
    tag(Drop(g, (0, 0, -1)), c, normal, up, w, h, col=col, cls=cls, rivets=False, lvl=1)
    with g.at(basis(c, normal, up)), g.lvl(2):
        for sx in (-1, 1):
            for sy in (-1, 1):
                rv(g, (sx * (w / 2 - 0.008), sy * (h / 2 - 0.008), 0.003), (0, 0, 1), 0.0035, col, cls)


def edge_band(g, pts, xa, xb, t, lvl=1, col=None, cls=PAINT):
    """Levha kenarının flanşı: (z, y) çizgisi boyunca x'te xa..xb."""
    for (za, ya), (zb, yb) in zip(pts[:-1], pts[1:]):
        L = math.hypot(zb - za, yb - ya)
        if L < 1e-4:
            continue
        phi = math.atan2(yb - ya, zb - za)
        box(g, ((xa + xb) / 2, (ya + yb) / 2, (za + zb) / 2), (abs(xb - xa), t, L + t), col, cls, M=Rx(-phi), bev=0.003, lvl=lvl)


def at_phi(R, ph):
    """Muylu ekseni çevresinde açı (derece; 0 arka, 90 üst, 180 ön, 270 alt) → (z, y) muyluya göre."""
    p = math.radians(ph)
    return (-R * math.cos(p), R * math.sin(p))


def dial(g, c, normal, up, r, needle):
    g.dials.append((tuple(g.world(c)), tuple(g.wdir(normal)), tuple(g.wdir(up)), r, needle))


def lamp(g, c, normal, r, col=0xB8452E, lvl=1):
    """Gösterge lambası: pirinç çerçeve, renkli cam."""
    with g.at(basis(c, normal, (0, 1, 0) if abs(Vector(normal).y) < 0.9 else (1, 0, 0))):
        cyl(Drop(g, (0, 0, -1)), (0, 0, 0.008), r * 1.35, 0.016, 'z', BRASS_C, BRASS, n=12, lvl=lvl, bev=0.002)
        lathe(g, (0, 0, 0.016), 'z', [(r, 0.0), (r * 0.8, r * 0.5), (0.0, r * 0.7)], col, GLASS, n=12, lvl=lvl)


def dome(g, c, r, h, sign, n=28, col=None, cls=PAINT, lvl=None):
    """Tank ucu kubbesi: c'de yarıçap r, z boyunca sign yönünde h yüksekliğinde."""
    prof = [(r * math.cos(math.radians(a)), h * math.sin(math.radians(a))) for a in (0, 25, 50, 70, 90)]
    prof[-1] = (0.0, h)
    lathe(g, c, 'z', [(rr, sign * t) for rr, t in prof], col, cls, n=n, lvl=lvl)


def build(g):
    base(g)
    yaw(g)
    pitch(g)
    recoil(g)


# ================================================================ TABAN
def base(g):
    with g.part('base'):
        pedestal(g)
        for (az, tip, long_) in ARMS:
            outrigger(g, az, tip, long_)
        director_cable(g)
        ammo(g)


def octagon(r):
    return [(r * math.cos(math.radians(22.5 + 45 * k)), r * math.sin(math.radians(22.5 + 45 * k))) for k in range(8)]


def pedestal(g):
    # Taban flanşı ve sekizgen gövde (yassı yüzler kollara bakar)
    prism(Drop(g, DOWN), octagon(0.94), 0.0, 0.06, 'xz')
    prism(Drop(g, UP, DOWN), octagon(0.80), 0.06, 0.42, 'xz')          # üstü davulun içinde, altı flanşta
    # Sabit dönüş davulu: gövdeye konik etekle oturur, üstte flanş ve yatak bileziği (iç duvarı ve göbek diskinin altı kapalı
    # boşlukta kalır: yok)
    lathe_sec(g, (0, 0, 0), 'y', [(0.74, 0.34), (0.80, 0.34), (1.00, 0.46), (1.00, 0.515), (1.10, 0.515), (1.10, 0.555), (0.99, 0.555),
                                  (0.99, 0.597), (0.86, 0.597), (0.86, 0.53)], n=48, out=1)
    lathe_sec(g, (0, 0, 0), 'y', [(0.86, 0.53), (0.0, 0.53)], n=48, out=1)
    cyl(g, (0, 0.585, 0), 0.16, 0.11, 'y', n=20, bev=0.01)                   # orta pim göbeği
    cyl(g, (0, 0.646, 0), 0.09, 0.012, 'y', STEEL_C, STEEL, n=16, lvl=1)
    with g.lvl(2):
        nut_ring(g, (0, 0.555, 0), (0, 1, 0), 1.06, 36, 0.026)
        nut_ring(g, (0, 0.53, 0), (0, 1, 0), 0.30, 8, 0.03)
    oil(g, (0.0, 0.60, 1.0), 0.18)
    oil(g, (0.0, 0.60, -1.0), 0.15)
    with g.lvl(1):
        lathe_sec(g, (0, 0, 0), 'y', [(0.83, 0.06), (0.80, 0.09)], n=8, out=1, a0=math.radians(22.5), pat=P_WELD)   # gövde köşelerine hizalı
    # Köşegen yüzlerde davulun konik eteğini taşıyan payandalar ve toprak tırnakları (tırnakların yalnız tepesi toprak üstünde)
    for az in (45.0, 135.0, 225.0, 315.0):
        with g.at(Ry(math.radians(az))):
            if az != 45.0:
                prism(g, [(0.70, 0.06), (0.86, 0.06), (0.975, 0.44), (0.70, 0.44)], -0.02, 0.02, 'zy', bev=0.004)
            prism(g, [(0.86, -0.30), (1.16, -0.30), (1.16, 0.02), (1.08, 0.07), (0.86, 0.07)], -0.025, 0.025, 'zy', bev=0.004)
    # Su terazileri (davul flanşında, cıvataların arasında)
    for az in (155.0, 205.0):
        with g.at(Ry(math.radians(az))), g.lvl(1):
            box(g, (0, 0.566, 1.05), (0.09, 0.022, 0.045), STEEL_C, STEEL, bev=0.004)
            cyl(g, (0, 0.578, 1.05), 0.010, 0.07, 'x', GLASS_C, GLASS, n=8)
    # Kollar için menteşe kulakları ve pimler
    for (az, tip, long_) in ARMS:
        with g.at(Ry(math.radians(az))):
            for sx in (-1, 1):
                x0, x1 = sorted((sx * 0.18, sx * 0.23))
                boxr(g, x0, x1, 0.06, 0.40, 0.70, HR, bev=0.006)
                cyl(g, (sx * 0.205, HY, HR), 0.13, 0.05, 'x', n=20, bev=0.006)
            cyl(g, (0, HY, HR), 0.045, 0.54, 'x', BRIGHT_C, BRIGHT, n=12)
            with g.lvl(2):
                for sx in (-1, 1):
                    cyl(g, (sx * 0.262, HY, HR), 0.062, 0.016, 'x', STEEL_C, STEEL, n=12)
                cylp(g, (0.272, HY + 0.07, HR), (0.272, HY - 0.07, HR), 0.007, STEEL_C, STEEL, n=6)
            oil(g, (0.0, HY, HR), 0.12)
    # Veri kablosu prizi (kaide, 45°): yönetici ve bataryadan gelen kablo buraya girer
    with g.at(Ry(math.radians(45.0))):
        box(g, (0, 0.24, 0.80), (0.24, 0.22, 0.14), bev=0.012)
        cyl(g, (0, 0.24, 0.875), 0.075, 0.02, 'z', bev=0.004)
        with g.lvl(2):
            nut_ring(g, (0, 0.24, 0.885), (0, 0, 1), 0.06, 4, 0.016, a0=math.pi / 4)
        cyl(g, (0, 0.11, 0.80), 0.032, 0.06, 'y', STEEL_C, STEEL, n=10, lvl=1)
        tag1(g, (0.0, 0.32, 0.871), (0, 0, 1), (0, 1, 0), 0.10, 0.05)


def arm_yz(r, tip):
    """Kolun r'deki alt ve üst yüzü."""
    t = (r - ROOT) / (tip - ROOT)
    return lerp(0.08, 0.22, t), lerp(0.46, 0.40, t)


def arm_w(r, tip):
    return lerp(0.17, 0.12, (r - ROOT) / (tip - ROOT))


def outrigger(g, az, tip, long_):
    z1 = tip - 0.08
    with g.at(Ry(math.radians(az))):
        # Menteşe boğumu ve boyun
        cyl(g, (0, HY, HR), 0.105, 0.35, 'x', n=20, bev=0.008)
        boxr(g, -0.17, 0.17, 0.14, 0.40, HR, ROOT + 0.04, bev=0.008)
        # Kutu kiriş (daralır, ucu yükselir)
        b0, t0 = arm_yz(ROOT, tip)
        b1, t1 = arm_yz(z1, tip)
        w0, w1 = arm_w(ROOT, tip), arm_w(z1, tip)
        hexa(Drop(g, UP, (0, 0, -1)), [(-w0, b0, ROOT), (w0, b0, ROOT), (w0, t0, ROOT), (-w0, t0, ROOT),     # üstü kapakta, kökü boyunda
                 (-w1, b1, z1), (w1, b1, z1), (w1, t1, z1), (-w1, t1, z1)], bev=0.012)
        # Üst kapak levhası (taşan kenarlı), alt yüzü gizli: atılır
        hexa(Drop(g, DOWN), [(-w0 - 0.016, t0, ROOT + 0.02), (w0 + 0.016, t0, ROOT + 0.02), (w0 + 0.016, t0 + 0.016, ROOT + 0.02),
                             (-w0 - 0.016, t0 + 0.016, ROOT + 0.02), (-w1 - 0.016, t1, z1 - 0.06), (w1 + 0.016, t1, z1 - 0.06),
                             (w1 + 0.016, t1 + 0.016, z1 - 0.06), (-w1 - 0.016, t1 + 0.016, z1 - 0.06)], bev=0.004)
        # Yan dikmeler ve el deliği kapakları
        n_rib = int((z1 - ROOT) / 0.62)
        with g.lvl(1):
            for k in range(1, n_rib + 1):
                r = ROOT + (z1 - ROOT) * k / (n_rib + 1)
                b, t = arm_yz(r, tip)
                w = arm_w(r, tip)
                for sx in (-1, 1):
                    box(Drop(g, (-sx, 0, 0)), (sx * (w + 0.008), (b + t) / 2, r), (0.016, t - b - 0.01, 0.05))
            for r in (ROOT + 0.55, (ROOT + z1) / 2 + 0.3):
                b, t = arm_yz(r, tip)
                w = arm_w(r, tip)
                for sx in (-1, 1):
                    with g.at(Tr(sx * (w + 0.004), (b + t) / 2, r) @ Ry(sx * math.pi / 2)):
                        lathe_sec(g, (0, 0, 0), 'z', [(0.075, 0.0), (0.075, 0.008), (0.065, 0.012), (0.0, 0.012)], n=16,
                                  M=Sc(1.0, 0.62, 1.0), out=1)          # kirişe oturan alt yüz yok
                        with g.lvl(2):
                            for k in range(4):
                                a = math.pi / 4 + k * math.pi / 2
                                nut(g, (0.055 * math.cos(a), 0.034 * math.sin(a), 0.012), (0, 0, 1), 0.014, washer=False)
        # Kaldırma halkası
        with g.lvl(1):
            r = ROOT + 0.35
            b, t = arm_yz(r, tip)
            torus(g, (0, t + 0.016, r), 'z', 0.035, 0.009, STEEL_C, STEEL, n=12, m=6, a0=0.0, a1=math.pi)
        # Uç: kriko göbeği, vidalı kriko ve taban
        bt, tt = arm_yz(z1, tip)
        cyl(g, (0, (bt - 0.02 + tt + 0.06) / 2, tip), 0.11, tt + 0.06 - bt + 0.02, 'y', n=20, bev=0.01)
        lathe(g, (0, 0, tip), 'y', [(0.0, 0.0), (0.21, 0.0), (0.21, 0.03), (0.19, 0.045), (0.07, 0.07), (0.06, 0.085), (0.0, 0.085)], n=24)
        with g.lvl(1):
            for k in range(6):
                a = 2 * math.pi * k / 6
                box(Drop(g, DOWN), (math.sin(a) * 0.12, 0.05, tip + math.cos(a) * 0.12), (0.012, 0.04, 0.12), M=Ry(a))
        cyl(g, (0, (0.085 + bt - 0.02) / 2, tip), 0.042, bt - 0.02 - 0.085 + 0.01, 'y', BRIGHT_C, BRIGHT, n=14, pat=P_THREAD)
        sphere(g, (0, 0.09, tip), 0.05, STEEL_C, STEEL, n=12, m=6, lvl=1)
        # Krikonun üstte altıgen başı ve T kolu
        ty = tt + 0.06
        cyl(g, (0, ty + 0.03, tip), 0.06, 0.06, 'y', STEEL_C, STEEL, n=6, bev=0.006)
        with g.lvl(1):
            cylp(g, (-0.20, ty + 0.045, tip), (0.20, ty + 0.045, tip), 0.016, STEEL_C, STEEL, n=8)
            for sx in (-1, 1):
                sphere(g, (sx * 0.20, ty + 0.045, tip), 0.024, BLACK_C, BLACK, n=10, m=5)
        oil(g, (0.0, 0.15, tip), 0.10)
        if long_:
            # Boji yuvası (yürüyüşte boji pimi buraya girer), kilit pimi ve zinciri
            ym = (bt + tt) / 2
            cyl(g, (0, ym, tip + 0.22), 0.075, 0.26, 'z', n=16, bev=0.008)
            cyl(g, (0, ym, tip + 0.355), 0.088, 0.03, 'z', n=16, bev=0.005)
            with g.lvl(1):
                cyl(Drop(g, (0, 0, -1)), (0, ym, tip + 0.372), 0.05, 0.006, 'z', GRY, BLACK, n=14)
                cylp(g, (-0.11, ym, tip + 0.30), (0.11, ym, tip + 0.30), 0.012, BRIGHT_C, BRIGHT, n=8)
            with g.lvl(2):
                torus(g, (0.125, ym - 0.03, tip + 0.30), 'z', 0.028, 0.005, STEEL_C, STEEL, n=10, m=5)
        else:
            hydraulic_jack(g, tip)


def hydraulic_jack(g, tip):
    """Yan kolun kökünde, kolun yanında 15 t hidrolik kriko (yerel: kol +z boyunca): gövde, piston, taban, pompa, kol."""
    r = 1.32
    b, t = arm_yz(r, tip)
    w = arm_w(r, tip)
    jx = w + 0.15
    # Kola bağlayan kucak
    boxr(g, w - 0.01, jx - 0.10, 0.26, 0.42, r - 0.08, r + 0.08, bev=0.008)
    cyl(g, (jx, 0.34, r), 0.135, 0.10, 'y', n=24, bev=0.008)
    lathe(g, (jx, 0, r), 'y', [(0.0, 0.0), (0.17, 0.0), (0.17, 0.03), (0.07, 0.05), (0.0, 0.05)], n=20)
    cyl(g, (jx, 0.075, r), 0.06, 0.06, 'y', BRIGHT_C, BRIGHT, n=14)
    cyl(g, (jx, 0.36, r), 0.115, 0.50, 'y', n=24, bev=0.01)
    lathe(g, (jx, 0.61, r), 'y', [(0.0, 0.0), (0.125, 0.0), (0.125, 0.025), (0.09, 0.04), (0.0, 0.04)], n=24)
    with g.lvl(1):
        torus(g, (jx, 0.648, r), 'x', 0.03, 0.008, STEEL_C, STEEL, n=12, m=6, a0=0.0, a1=math.pi)
        cyl(g, (jx, 0.20, r), 0.121, 0.025, 'y', n=24)
    # Pompa: dış yanda kutu, kol yuvası, boşaltma vanası; basınç borusu
    box(g, (jx + 0.17, 0.48, r), (0.11, 0.16, 0.12), bev=0.01)
    cylp(g, (jx + 0.17, 0.56, r), (jx + 0.17, 0.63, r + 0.04), 0.024, STEEL_C, STEEL, n=10)
    with g.lvl(1):
        tube(g, [(jx + 0.12, 0.44, r), (jx + 0.07, 0.42, r), (jx + 0.02, 0.36, r - 0.10), (jx, 0.30, r - 0.12)], 0.010, STEEL_C, STEEL, n=6)
        cyl(g, (jx + 0.235, 0.46, r), 0.016, 0.03, 'x', BLACK_C, BLACK, n=10)
        # Pompa kolu: kolun yanında kelepçelerde
        ym = (b + t) / 2
        cylp(g, (w + 0.032, ym, r + 0.25), (w + 0.032, ym - 0.02, r + 0.95), 0.016, STEEL_C, STEEL, n=8)
        sphere(g, (w + 0.032, ym - 0.02, r + 0.97), 0.024, BLACK_C, BLACK, n=10, m=5)
        for zz in (r + 0.35, r + 0.80):
            bb, tt_ = arm_yz(zz, tip)
            ww = arm_w(zz, tip)
            box(g, (ww + 0.016, (bb + tt_) / 2, zz), (0.034, 0.05, 0.03), bev=0.004)
    with g.lvl(2):
        for dz in (-0.05, 0.05):
            nut(g, (w - 0.01 + 0.03, 0.42, r + dz), (0, 1, 0), 0.02)
    oil(g, (jx, 0.40, r), 0.10)


def director_cable(g):
    """Yöneticiden gelen veri kablosu: kaide prizinden yerde çukurun kenarına, kazıklı kelepçelerle."""
    rnd = random.Random(1201)
    with g.at(Ry(math.radians(45.0))):
        # prizden flanşın üstünden ve toprak tırnağının yanından iner; yerde düze yakın serili (sık dalgalı boru UV'de kıvrık,
        # kutusu boş şeritler veriyordu)
        pts = [Vector((0.0, 0.10, 0.80)), Vector((0.0, 0.095, 0.845)), Vector((0.05, 0.095, 0.875)), Vector((0.075, 0.07, 0.92)),
               Vector((0.08, 0.035, 0.98)), Vector((0.08, 0.022, 1.08))]
        z = 1.5
        while z < 7.0:
            pts.append(Vector((0.05 + 0.03 * math.sin(z * 0.9) + rnd.uniform(-0.01, 0.01), 0.022, z)))
            z += 0.70
        pts.append(Vector((pts[-1].x, 0.022, 7.25)))
        tube(g, pts, 0.022, RUBBER_C, RUBBER, n=6, lvl=0)
        with g.lvl(2):
            for k in range(6, len(pts) - 1, 2):
                p = pts[k]
                torus(g, (p.x, 0.0, p.z), 'z', 0.034, 0.005, STEEL_C, STEEL, n=10, m=5, a0=0.0, a1=math.pi)


def ammo(g):
    """Hazır mermi: kalaslar üstünde M24 kovanlar ve M73 mermiler, lif kovan kutuları, boş kovanlar (güverte süpürmesinin dışında)."""
    def dunnage(L, zs=(-0.26, 0.26)):
        for zz in zs:
            box(g, (0, 0.04, zz), (L, 0.08, 0.10), WOOD_C, WOOD, bev=0.008, pat=P_PLANK)

    with g.at(Ry(math.radians(124.0)) @ Tr(0, 0, 3.70)):
        dunnage(1.30)
        for k in range(6):
            case_(g, (-0.48 + 0.19 * k, 0.164, -0.42), (0, -0.0077, 1), lvl=0 if k % 2 == 0 else 1)
    with g.at(Ry(math.radians(146.0)) @ Tr(0, 0, 3.75)):
        dunnage(1.10, (-0.26, 0.0))           # kalaslar gövdenin altında (dipte ve önde), tapa boşta
        for k in range(6):
            proj(g, (-0.40 + 0.16 * k, 0.1383, -0.30), (0, 0, 1), lvl=0 if k % 2 == 0 else 1)
    with g.at(Ry(math.radians(163.0)) @ Tr(0, 0, 3.55)):
        for k, x in enumerate((-0.12, 0.12)):
            cyl(g, (x, 0.10, 0.0), 0.10, 0.92, 'z', BLACK_C, BLACK, n=18)
            for zz in (-0.475, 0.475):
                cyl(g, (x, 0.10, zz), 0.106, 0.04, 'z', BLACK_C, BLACK, n=18, bev=0.006)
            with g.lvl(1):
                for zz in (-0.30, 0.30):
                    cyl(g, (x, 0.10, zz), 0.1015, 0.04, 'z', 0x9C8A62, CANVAS, n=18)
            if k == 0:
                tag1(g, (x, 0.10, 0.495), (0, 0, 1), (0, 1, 0), 0.07, 0.05, col=0xD8D2B8, cls=PAINT)
    for (az, r, yaw_) in ((204.0, 3.25, 0.6), (216.0, 3.55, -1.1), (229.0, 3.15, 2.2)):
        a = math.radians(az)
        p = Vector((math.sin(a) * r, 0.088, math.cos(a) * r))
        d = Vector((math.sin(yaw_), 0.0, math.cos(yaw_)))
        case_(g, tuple(p - d * 0.42), tuple(d), plug=False, lvl=0)


def case_(g, p, d, plug=True, lvl=0):
    """M24 pirinç kovan (833 mm): p dip, d ağız yönü; Palmatex tıpa ağızdan 46 mm dışarıda."""
    M, _ = look(p, Vector(p) + Vector(d))
    with g.at(M):
        body = [(0.0, 0.0), (0.088, 0.0), (0.088, 0.012), (0.080, 0.015), (0.080, 0.022), (0.085, 0.027), (0.084, 0.60), (0.080, 0.70),
                (0.070, 0.76), (0.068, 0.833)]
        # tıpalıda ağız düz kapanır (iç duvar ve dip tıpanın altında gizli kalıyordu); boş kovanın ağzı açık
        lathe(g, (0, 0, 0), 'z', body + ([(0.0, 0.833)] if plug else [(0.061, 0.833), (0.061, 0.80), (0.0, 0.80)]), BRASS_C, BRASS, n=20,
              lvl=lvl)
        with g.lvl(max(lvl, 1)):
            cyl(g, (0, 0, -0.002), 0.016, 0.006, 'z', 0x6E5530, BRASS, n=10)
        if plug:
            lathe_sec(g, (0, 0, 0.833), 'z', [(0.060, 0.0), (0.060, 0.046), (0.050, 0.046), (0.0, 0.046)], PLUG_C, CANVAS, n=16, lvl=lvl,
                      out=1)


def proj(g, p, d, lvl=0):
    """M73 mermisi (611 mm, M61 tapalı): p dip, d uç yönü; bakır şerit 57 mm, dipten 90 mm."""
    M, _ = look(p, Vector(p) + Vector(d))
    with g.at(M):
        lathe(g, (0, 0, 0), 'z', [(0.0, 0.0), (0.055, 0.0), (0.0598, 0.016), (0.0598, 0.33), (0.057, 0.37), (0.050, 0.40), (0.042, 0.43),
                                  (0.036, 0.45), (0.0, 0.45)], OD_AMMO, PAINT, n=20, lvl=lvl)
        lathe(g, (0, 0, 0), 'z', [(0.0, 0.45), (0.036, 0.45), (0.031, 0.49), (0.025, 0.535), (0.017, 0.575), (0.008, 0.60), (0.0, 0.611)],
              FUZE_C, BRASS, n=16, lvl=lvl)
        cyl(g, (0, 0, 0.1185), 0.0618, 0.057, 'z', COPPER_C, COPPER, n=20, lvl=lvl)
        with g.lvl(max(lvl, 1)):
            cyl(g, (0, 0, 0.27), 0.0604, 0.03, 'z', YEL, PAINT, n=20)
            cyl(g, (0, 0, 0.448), 0.038, 0.006, 'z', FUZE_C, BRASS, n=16)


# ================================================================ DÖNEN KISIM
DECK_OUT = [(2.10, 0.75), (1.40, 1.45), (-1.40, 1.45), (-2.10, 0.75), (-2.10, -1.75), (-1.40, -2.45), (1.40, -2.45), (2.10, -1.75)]
WX, SX = 0.545, 0.44   # kuyunun ve arka yarığın yarı genişliği
INNER = [(1.20, 1.45), (-1.20, 1.45), (-1.20, -2.45), (-SX, -2.45), (-SX, -1.05), (-WX, -1.05), (-WX, 0.85), (WX, 0.85), (WX, -1.05),
         (SX, -1.05), (SX, -2.45), (1.20, -2.45)]


def yaw(g):
    with g.part('yaw'):
        racer(g)
        saddle(g)
        deck(g)
        for s in (1, -1):
            cheek(g, s)
            eq_chain(g, s)
        pinion_box(g)
        drives(g)
        tank(g)
        col_left(g)
        lamps_left(g)
        col_right(g)
        lamps_right(g)
        instr_front(g)
        rest_rear(g)


RACER_GAP = math.radians(28.0)


def racer(g):
    """Üst yatak bileziği: alt halka tam; üst flanş arkada ±28° açık, 60–80°'de geri tepen kama halkası güverte yarığından
    buraya iner (tahmin: gerçek üst kundağın kama boşluğu)."""
    lo = [(0.70, 0.603), (1.02, 0.603), (1.02, 0.70), (0.70, 0.70)]
    hi = [(0.70, 0.603), (1.02, 0.603), (1.02, 0.735), (0.99, 0.735), (0.99, 0.78), (0.80, 0.78), (0.74, 0.70), (0.70, 0.70)]
    rear = math.pi / 2                     # 'y' ekseni: x = r cos a, z = -r sin a; a = 90° arkaya (-z) bakar
    lathe_sec(g, (0, 0, 0), 'y', hi, n=40, closed=True, a0=rear + RACER_GAP, a1=rear - RACER_GAP + 2 * math.pi)
    lathe_sec(g, (0, 0, 0), 'y', lo, n=8, closed=True, a0=rear - RACER_GAP, a1=rear + RACER_GAP, caps=False)   # uçları üst halkada
    with g.lvl(1):
        # sızdırmazlık bileziği: dik pahlı kesit (pah yüzleri duvarla aynı UV adasına düşer; düz halka yüzleri ince yay adalarıydı)
        lathe_sec(g, (0, 0, 0), 'y', [(1.02, 0.627), (1.032, 0.645), (1.032, 0.655), (1.02, 0.673)], n=48, out=1, parts=1)
    with g.lvl(2):
        for k in range(32):
            a = 0.05 + 2 * math.pi * k / 32
            x, z = 1.005 * math.cos(a), 1.005 * math.sin(a)
            if z < 0 and abs(x) < 1.005 * math.sin(RACER_GAP + 0.05):
                continue
            nut(g, (x, 0.735, z), (0, 1, 0), 0.024, washer=False)


def saddle(g):
    """Üst kundağın gövdesi (yanaklar arası, ön), pinyon kutusunun dili ve güverte kirişleri."""
    boxr(g, -WX, WX, 0.78, 0.88, -0.25, 0.85, bev=0.01)
    # üst levha: yan ve ön kenarı güvertenin altında, yalnız arka kenarı kuyuda görünür
    prism(Drop(g, DOWN, (1, 0, 0), (-1, 0, 0), (0, 0, 1)), [(-WX, -0.25), (WX, -0.25), (WX, 0.85), (-WX, 0.85)], 0.88, 0.91, 'xz',
          pat=P_TREAD)
    boxr(g, -0.16, 0.16, 0.78, 0.80, -0.42, -0.25)
    # Güverte kirişleri (y 0,80–0,88): boyuna x ±0,95 ve yarık kenarında x ±0,50, enine ve yan kirişler. Güvertenin altında,
    # etek ve kenar saclarının arkasındalar (yalnız alttan görünür): kutu kesit, üst yüz ve uçlar yok. Kuyuda açıkta kalan
    # parça (x ±0,50, z −1,05…−0,25) I kesit.
    def beam(x0, x1, z0, z1, lvl):
        ends = ((1, 0, 0), (-1, 0, 0)) if abs(x1 - x0) > abs(z1 - z0) else ((0, 0, 1), (0, 0, -1))
        boxr(Drop(g, UP, *ends), x0, x1, 0.80, 0.88, z0, z1, lvl=lvl)

    prof = ibeam(0.08, 0.08, 0.008, 0.006)
    for s in (1, -1):
        beam(s * 0.95 - 0.04, s * 0.95 + 0.04, -2.40, 1.40, 0)
        beam(s * 0.50 - 0.04, s * 0.50 + 0.04, -2.40, -1.10, 0)
        sweep(Drop(g, (0, 0, 1), (0, 0, -1)), [(s * 0.50, 0.84, -1.10), (s * 0.50, 0.84, -0.25)], prof, lvl=0)
        beam(s * 0.54, s * 1.98, -1.79, -1.71, 1)
        beam(s * 0.55, s * 1.98, 1.01, 1.09, 1)
        beam(s * 1.98 - 0.04, s * 1.98 + 0.04, -1.70, 0.70, 1)
        beam(s * 0.50, s * 1.36, -2.44, -2.36, 1)
    beam(-0.95, 0.95, 1.36, 1.44, 1)
    # Kanat payandaları: dönüş halkasının kenarından kanat kirişlerine
    with g.lvl(1):
        for s in (1, -1):
            for zz in (-1.35, -0.25, 0.75):
                e = Vector((s * 1.95, 0.0, zz))
                d = Vector((e.x, 0.0, e.z)).normalized()
                tube(g, [tuple(d * 0.975 + Vector((0, 0.755, 0))), (e.x, 0.80, e.z)], 0.022, None, PAINT, n=8)


def deck(g):
    """Güverte: iç kısım (ön şerit ve iki yan, baklava sac) ve kanatlar (delikli sac) tek yüzlü üst levhalar; 3 cm'lik kalınlığın
    kenarları dış eteğin ve kuyu/yarık kenar saclarının arkasında (levha başına ayrı ada; U biçimli tek levhanın adası kuyuyu da
    kaplıyordu)."""
    top_face(g, [(-1.20, 0.85), (1.20, 0.85), (1.20, 1.45), (-1.20, 1.45)], DECK, pat=P_TREAD)
    for s in (1, -1):
        top_face(g, [(s * WX, 0.85), (s * 1.20, 0.85), (s * 1.20, -2.45), (s * SX, -2.45), (s * SX, -1.05), (s * WX, -1.05)], DECK,
                 pat=P_TREAD)
        wing = [(s * 1.20, 1.45), (s * 1.40, 1.45), (s * 2.10, 0.75), (s * 2.10, -1.75), (s * 1.40, -2.45), (s * 1.20, -2.45)]
        # Delikli sac kanadın tamamını kaplar (çerçevenin içinde biten sac uzak görünüşte kenarda boşluk bırakıyordu). Kenar
        # çerçevesi (4 cm, 8 mm, düzey 0: uzak görünüşte altındaki gizli şerit görünmesin) sacın 1 mm üstünde duran altı açık
        # kabuk: seyreltmede sacın içine gömülemez (sacın içine oturan çerçeve kutusu orta görünüşte gömülüp altındaki gizli
        # şeridi kesik kara çizgi olarak gösteriyordu).
        top_face(g, wing, DECK, pat=P_PERF)
        fr = offset_loop(wing, -WFR)
        inner = [(s * 1.20, 1.45 - WFR)] + fr[1:-1] + [(s * 1.20, -2.45 + WFR)]
        rim_frame(g, wing, inner, DECK + 0.001, DECK + 0.009)
        with g.lvl(1):
            for zz in (-1.85, -0.55, 0.75):
                hinge(g, (s * 1.20, 0.893, zz), 'z', 0.022, 0.34, knuckles=3)
    # Dış etek (tek yüzlü; arkada yarık açık), alt kenarda köşebent
    rim = [(SX, -2.45), (1.40, -2.45), (2.10, -1.75), (2.10, 0.75), (1.40, 1.45), (-1.40, 1.45), (-2.10, 0.75), (-2.10, -1.75),
           (-1.40, -2.45), (-SX, -2.45)]
    band(g, rim, 0.80, 0.91, closed=False)
    # Kuyunun ve yarığın kenar sacı (aşağı iner, açıklığa bakar; tek yüzlü: 12 mm'lik kapalı levha seyreltmede güvertenin
    # altına bakan yüzünü bırakıp kara görünüyordu)
    for s in (1, -1):
        quad(g, [(s * SX, 0.80, -2.45), (s * SX, DECK, -2.45), (s * SX, DECK, -1.05), (s * SX, 0.80, -1.05)], (-s, 0, 0))
        quad(g, [(s * WX, 0.80, -1.05), (s * WX, DECK, -1.05), (s * WX, DECK, -0.25), (s * WX, 0.80, -0.25)], (-s, 0, 0))
        quad(g, [(s * SX, 0.80, -1.05), (s * SX, DECK, -1.05), (s * WX, DECK, -1.05), (s * WX, 0.80, -1.05)], (0, 0, 1))
    # Basamak (arka sol köşe): iki kiriş ve iki basamak; alt ucu kolların üstünde kalır
    mid = Vector((1.75, 0.0, -2.10))
    nrm = Vector((0.7071, 0.0, -0.7071))
    tng = Vector((0.7071, 0.0, 0.7071))
    yr = math.atan2(-tng.z, tng.x)          # Ry(yr): yerel x → tng
    for s in (-1, 1):
        p0 = mid + tng * (s * 0.22) + nrm * 0.02 + Vector((0, 0.90, 0))
        p1 = mid + tng * (s * 0.22) + nrm * 0.16 + Vector((0, 0.50, 0))
        sweep(g, [p0, p1], [(-0.006, -0.04), (0.006, -0.04), (0.006, 0.04), (-0.006, 0.04)], up=tuple(nrm))
    for y in (0.56, 0.74):
        f = (0.90 - y) / 0.40
        c = mid + nrm * (0.02 + 0.14 * f) + Vector((0, y, 0))
        box(g, tuple(c), (0.444, 0.02, 0.12), M=Ry(yr), pat=P_TREAD, bev=0.004)
    with g.lvl(2):
        for s in (-1, 1):
            for y in (0.86, 0.56, 0.74):
                f = (0.90 - y) / 0.40
                p = mid + tng * (s * 0.226) + nrm * (0.02 + 0.14 * f) + Vector((0, y + (0.0 if y > 0.8 else 0.035), 0))
                nut(g, tuple(p), tuple(tng * s), 0.016, washer=False)


CHEEK = [(-1.02, 0.91), (-0.96, 1.35), (-0.84, 1.72)] + \
    [(-0.55 + 0.25 * math.cos(math.radians(a)), TY + 0.25 * math.sin(math.radians(a))) for a in range(215, -31, -15)] + \
    [(-0.10, 1.62), (0.30, 1.20), (0.72, 0.91)]
CHEEK_HOLES = [[(-0.45, 1.08), (0.20, 1.08), (0.24, 1.12), (-0.26, 1.50), (-0.32, 1.50), (-0.47, 1.12)],
               circle(-0.72, 1.40, 0.10, n=16)]


def cheek(g, s):
    xa, xb = sorted((s * 0.555, s * 0.605))
    plate(g, CHEEK, [circle(TZ, TY, 0.088, n=20)] + CHEEK_HOLES, xa, xb, 'zy', bev=0.008)
    # Ön ve arka kenarda flanş, tabanda ayak levhası
    fa, fb = sorted((s * 0.605, s * 0.68))
    edge_band(g, [(-1.02, 0.935), (-0.96, 1.35), (-0.84, 1.72)], fa, fb, 0.02, lvl=0)
    edge_band(g, [(-0.10, 1.62), (0.30, 1.20), (0.72, 0.935)], fa, fb, 0.02, lvl=0)
    ya, yb = sorted((s * 0.55, s * 0.74))
    boxr(g, ya, yb, 0.91, 0.935, -1.05, 0.76, bev=0.004)
    with g.lvl(1):
        # Delik kenarlarında takviye flanşı (dışa): her delikte tek halka levha (kenar başına kutular ayrı UV adalarıydı)
        fa_, fb_ = sorted((s * 0.553, s * 0.629))
        for hole in CHEEK_HOLES:
            plate(g, offset_loop(hole, 0.006), [offset_loop(hole, -0.006)], fa_, fb_, 'zy')
    with g.lvl(2):
        nut_line(g, (s * 0.70, 0.935, -0.98), (s * 0.70, 0.935, 0.68), 9, (0, 1, 0), 0.024)
        nut_line(g, (s * 0.645, 0.935, -0.98), (s * 0.645, 0.935, 0.68), 9, (0, 1, 0), 0.024)
    # Muylu yatağı (dışta), kapak cıvataları ve gres nipeli
    t0 = s * 0.605
    # (yanağa oturan alt yüz ve pime bakan iç duvar gizli: yok)
    lathe_sec(g, (t0, TY, TZ), 'x', [(0.20, 0.0), (0.20, s * 0.09), (0.17, s * 0.115), (0.090, s * 0.115)], n=32, out=s)
    with g.lvl(1):
        for dz in (-0.196, 0.196):
            box(g, (s * 0.65, TY, TZ + dz), (0.09, 0.008, 0.012), D, STEEL)        # kapak ayrım çizgisi (ön, arka)
    with g.lvl(2):
        for (dz, dy) in ((-0.135, 0.05), (0.135, 0.05), (-0.135, -0.05), (0.135, -0.05)):
            nut(g, (s * 0.72, TY + dy, TZ + dz), (s, 0, 0), 0.028)
        grease(g, (s * 0.66, TY + 0.20, TZ), (0, 1, 0), 0.010)
    oil(g, (s * 0.66, TY, TZ), 0.22)


def pinion_box(g):
    """Yükseliş pinyonu ve dişli kutusu (ortada), sağ yanaktaki yükseliş dişli kutusuna mil."""
    boxr(g, -0.12, 0.12, 0.80, 0.955, -0.40, -0.13, bev=0.015)
    for s in (1, -1):
        cyl(g, (s * 0.075, PIN_Y, PIN_Z), 0.07, 0.03, 'x', n=20, bev=0.006)
    gear_ring(g, (0, PIN_Y, PIN_Z), 'x', 0.08, 0.06, 14, 0.016, inner=0.025)
    cyl(g, (0, PIN_Y, PIN_Z), 0.026, 0.24, 'x', STEEL_C, STEEL, n=10)
    cylp(g, (-0.12, PIN_Y, PIN_Z), (-0.555, PIN_Y, PIN_Z), 0.032, STEEL_C, STEEL, n=12)
    with g.lvl(1):
        for x in (-0.30, -0.50):
            boxr(g, x - 0.03, x + 0.03, 0.88, PIN_Y + 0.05, PIN_Z - 0.06, PIN_Z + 0.06, bev=0.006)
    with g.lvl(2):
        grease(g, (0.0, 0.955, -0.34), (0, 1, 0), 0.009)
        nut_line(g, (-0.10, 0.955, -0.385), (0.10, 0.955, -0.385), 4, (0, 1, 0), 0.02)
    oil(g, (0.0, 1.0, PIN_Z), 0.14)


def oil_gear(g, s, z0, z1):
    """Elektrik motorlu hidrolik pompa (oil gear) kutusu ve motoru: s yan, z aralığı."""
    xa, xb = sorted((s * 0.55, s * 0.92))
    boxr(g, xa, xb, 0.91, 1.22, z0, z1, bev=0.03)
    boxr(g, xa + 0.03, xb - 0.03, 1.22, 1.25, z0 + 0.04, z1 - 0.04, bev=0.01)
    zc = (z0 + z1) / 2
    # Motor (eksen x, dışa), soğutma kapağı delikli
    cyl(g, (s * 1.12, 1.07, zc), 0.14, 0.40, 'x', n=24, bev=0.012)
    with g.at(Tr(s * 1.32, 1.07, zc) @ Ry(s * math.pi / 2)):
        lathe(g, (0, 0, 0), 'z', [(0.0, 0.06), (0.10, 0.06), (0.135, 0.04), (0.145, 0.0), (0.0, 0.0)], n=24, pat=P_PERF)
    for x in (s * 0.95, s * 1.28):
        cyl(g, (x, 1.07, zc), 0.15, 0.03, 'x', n=24, bev=0.006)
    boxr(g, s * 1.04 - 0.07, s * 1.04 + 0.07, 1.20, 1.28, zc - 0.07, zc + 0.07, bev=0.01)       # uç kutusu
    for sz in (-1, 1):
        boxr(g, s * 1.12 - 0.12, s * 1.12 + 0.12, 0.91, 0.95, zc + sz * 0.10 - 0.03, zc + sz * 0.10 + 0.03, bev=0.005)
    with g.lvl(1):
        for k in range(6):
            a = 2 * math.pi * k / 6
            box(g, (s * 1.12, 1.07 + 0.145 * math.sin(a), zc + 0.145 * math.cos(a)), (0.30, 0.012, 0.012), M=Rx(-a))
        tag1(g, (xb + 0.001 if s > 0 else xa - 0.001, 1.08, zc - 0.17), (s, 0, 0), (0, 1, 0), 0.10, 0.06)
        cylp(g, (s * 1.04, 1.28, zc), (s * 1.04, 1.32, zc), 0.016, STEEL_C, STEEL, n=8)
    with g.lvl(2):
        nut_line(g, (xa + 0.06, 1.25, z0 + 0.06), (xb - 0.06, 1.25, z0 + 0.06), 4, (0, 1, 0), 0.02)
        nut_line(g, (xa + 0.06, 1.25, z1 - 0.06), (xb - 0.06, 1.25, z1 - 0.06), 4, (0, 1, 0), 0.02)
        for sz in (-1, 1):
            nut(g, (s * 1.02, 0.95, zc + sz * 0.10), (0, 1, 0), 0.02)
            nut(g, (s * 1.22, 0.95, zc + sz * 0.10), (0, 1, 0), 0.02)


def drives(g):
    """Güç düzenleri: sol arkada dönüş pompası ve motoru (pervane kapağı arkaya), sağ önde yükseliş pompası ve motoru (yuvarlak
    kapak dışa); dönüş hidrolik motoru sol önde (mili aşağı), yükseliş dişli kutusu ve hidrolik motoru sağ yanakta."""
    pump_left(g)
    oil_gear(g, -1, 0.75, 1.25)
    # Dönüş: hidrolik motor ve dişli kutusu (sol ön; mili aşağı, davuldaki dişliye), hortumları güvertenin altına iner
    boxr(g, 0.25, 0.54, 0.91, 1.16, 0.50, 0.72, bev=0.02)
    cyl(g, (0.395, 1.20, 0.61), 0.09, 0.08, 'y', n=20, bev=0.01)
    cyl(g, (0.395, 1.27, 0.61), 0.065, 0.06, 'y', STEEL_C, STEEL, n=16)
    # Yükseliş: sağ yanağın dışında dişli kutusu ve hidrolik motor
    boxr(g, -0.78, -0.605, 0.935, 1.22, -0.42, -0.10, bev=0.02)
    cyl(g, (-0.70, 1.08, 0.08), 0.10, 0.36, 'z', n=20, bev=0.01)
    cyl(g, (-0.70, 1.08, 0.27), 0.08, 0.04, 'z', STEEL_C, STEEL, n=16)
    with g.lvl(1):
        tag1(g, (-0.781, 1.12, -0.26), (-1, 0, 0), (0, 1, 0), 0.09, 0.055)
        tag1(g, (0.395, 1.08, 0.721), (0, 0, 1), (0, 1, 0), 0.09, 0.05)
        for p in ([(0.30, 1.10, 0.49), (0.30, 1.02, 0.45), (0.30, 0.92, 0.40)],
                  [(0.46, 1.08, 0.49), (0.47, 1.00, 0.45), (0.48, 0.92, 0.41)],
                  [(-0.70, 1.13, 0.75), (-0.70, 1.15, 0.50), (-0.70, 1.13, 0.30)],
                  [(-0.74, 1.02, 0.75), (-0.80, 1.00, 0.40), (-0.79, 0.99, 0.10), (-0.77, 0.99, -0.10)]):
            tube(g, p, 0.016, GRY, RUBBER, n=8)
        for q in ((0.30, 0.912, 0.40), (0.48, 0.912, 0.41)):
            cyl(Drop(g, DOWN), q, 0.03, 0.008, 'y', D, STEEL, n=12)
    with g.lvl(2):
        nut_line(g, (-0.781, 1.20, -0.40), (-0.781, 1.20, -0.12), 4, (-1, 0, 0), 0.02)
        nut_line(g, (0.27, 1.16, 0.52), (0.52, 1.16, 0.52), 4, (0, 1, 0), 0.018)
        grease(g, (-0.70, 1.22, -0.26), (0, 1, 0), 0.009)


def pump_left(g):
    """Sol arka: dönüş pompası (oil gear) kutusu ve elektrik motoru (eksen z, delikli pervane kapağı arkaya; Alabama arkadan)."""
    x0, x1, z0, z1 = 0.62, 0.98, -1.90, -1.48
    xc = (x0 + x1) / 2
    boxr(g, x0, x1, DECK, 1.22, z0, z1, bev=0.03)
    boxr(g, x0 + 0.03, x1 - 0.03, 1.22, 1.25, z0 + 0.04, z1 - 0.04, bev=0.01)
    zm = z0 - 0.20
    cyl(g, (xc, 1.07, zm), 0.14, 0.42, 'z', n=24, bev=0.012)
    with g.at(Tr(xc, 1.07, zm - 0.21) @ Ry(math.pi)):
        lathe(g, (0, 0, 0), 'z', [(0.0, 0.06), (0.10, 0.06), (0.135, 0.04), (0.145, 0.0), (0.0, 0.0)], n=24, pat=P_PERF)
    for zz in (z0 - 0.03, zm - 0.18):
        cyl(g, (xc, 1.07, zz), 0.15, 0.03, 'z', n=24, bev=0.006)
    boxr(g, xc - 0.07, xc + 0.07, 1.18, 1.28, zm - 0.07, zm + 0.07, bev=0.01)       # uç kutusu
    for sx in (-1, 1):
        fx = xc + sx * 0.085
        boxr(g, fx - 0.025, fx + 0.025, DECK, 0.99, zm - 0.12, zm + 0.12, bev=0.005)
        boxr(g, fx - 0.05, fx + 0.05, DECK, DECK + 0.02, zm - 0.14, zm + 0.14, bev=0.003)
    with g.lvl(1):
        for k in range(6):
            a = 2 * math.pi * k / 6 + math.pi / 6
            box(g, (xc + 0.145 * math.cos(a), 1.07 + 0.145 * math.sin(a), zm), (0.012, 0.012, 0.30), M=Rz(a))
        tag1(g, (x1, 1.08, (z0 + z1) / 2), (1, 0, 0), (0, 1, 0), 0.10, 0.06)
        cylp(g, (xc, 1.28, zm), (xc, 1.32, zm), 0.016, STEEL_C, STEEL, n=8)
        for xh in (x0 + 0.08, x0 + 0.22):
            tube(g, [(xh, 1.10, z1 - 0.01), (xh, 1.04, z1 + 0.04), (xh, 0.92, z1 + 0.07)], 0.016, GRY, RUBBER, n=8)
            cyl(Drop(g, DOWN), (xh, 0.912, z1 + 0.07), 0.03, 0.008, 'y', D, STEEL, n=12)
    with g.lvl(2):
        nut_line(g, (x0 + 0.06, 1.25, z0 + 0.06), (x1 - 0.06, 1.25, z0 + 0.06), 4, (0, 1, 0), 0.02)
        nut_line(g, (x0 + 0.06, 1.25, z1 - 0.06), (x1 - 0.06, 1.25, z1 - 0.06), 4, (0, 1, 0), 0.02)
        for sx in (-1, 1):
            for sz in (-1, 1):
                nut(g, (xc + sx * 0.123, DECK + 0.02, zm + sz * 0.10), (0, 1, 0), 0.018, washer=False)
    oil(g, (xc, 0.93, z1 + 0.05), 0.10)


def tank(g):
    """Denge düzeninin basınç tankı: önde boyuna, iki semerde kayışlı, uçlarda flanşlı kubbe; manometre yanda, dolum vanası arka
    kubbede; boruları güvertenin altından zincir silindirlerine iner."""
    zc, L, r, yc = 0.70, 0.80, 0.20, 1.12
    cyl(g, (0, yc, zc), r, L, 'z', n=32)
    for sz in (-1, 1):
        dome(g, (0, yc, zc + sz * L / 2), r, 0.11, sz, n=32)
    for zz in (zc - 0.25, zc + 0.25):
        boxr(g, -0.15, 0.15, DECK, 1.0, zz - 0.04, zz + 0.04, bev=0.01)
    with g.lvl(1):
        for sz in (-1, 1):
            cyl(g, (0, yc, zc + sz * (L / 2 - 0.015)), r + 0.022, 0.03, 'z', n=32, bev=0.004)
        for zz in (zc - 0.25, zc + 0.25):
            cyl(g, (0, yc, zz), r + 0.006, 0.035, 'z', D, STEEL, n=32)
        gauge(g, (r + 0.035, yc + 0.05, zc + 0.12), (1, 0, 0), (0, 1, 0), 0.045)   # tanktan 8 mm açıkta: arka kapak kalır
        cylp(g, (r - 0.01, yc + 0.05, zc + 0.12), (r + 0.012, yc + 0.05, zc + 0.12), 0.014, BRASS_C, BRASS, n=8)
        vd = Vector((0, 0.6, -0.8))
        v0 = Vector((0, yc + 0.03, zc - L / 2 - 0.07))
        v1 = v0 + vd * 0.05
        cylp(g, tuple(v0), tuple(v1), 0.022, BRASS_C, BRASS, n=10)
        cyl(g, tuple(v1 + vd * 0.008), 0.03, 0.02, tuple(vd), BLACK_C, BLACK, n=12)
        for s in (1, -1):
            tube(g, [(s * 0.06, yc - 0.15, zc - L / 2 - 0.02), (s * 0.12, 0.98, zc - L / 2 - 0.10), (s * 0.14, 0.92, zc - L / 2 - 0.14)],
                 0.014, D, STEEL, n=8)
            cyl(Drop(g, DOWN), (s * 0.14, 0.912, zc - L / 2 - 0.14), 0.03, 0.008, 'y', D, STEEL, n=12)
    with g.lvl(2):
        for sz in (-1, 1):
            nut_ring(g, (0, yc, zc + sz * L / 2), (0, 0, sz), r + 0.011, 12, 0.016, a0=0.13)


def eq_chain(g, s):
    """Denge zinciri (dönen kısımda durur): tekerleğin arka üstüne sarılı kısım ve muylunun arkasından dik inen kısım (yassı yaprak
    zincir; baklalar boğumlu tek parça); güvertede kılavuz kutusu (iki makara, kapak). Tekerlek muyluyla eş merkezli olduğundan
    zincirin yeri yükselişle değişmez (tahmin)."""
    xa, xb = sorted((s * EQ_X[0], s * EQ_X[1]))
    xm, wx = (xa + xb) / 2, xb - xa
    p = 0.05
    path = []
    a1 = math.radians(80.0)
    n_a = int(round(a1 * EQ_RC / p))
    da = a1 / n_a
    for k in range(n_a, 0, -1):
        for f in (0.0, 0.15, 0.85):
            ph = (k - f) * da
            path.append(((xm, TY + EQ_RC * math.sin(ph), TZ - EQ_RC * math.cos(ph)), 0.80 if f == 0.0 else 1.0))
    n_v = int(round((TY - EQ_BOT) / p))
    dv = (TY - EQ_BOT) / n_v
    for k in range(n_v):
        for f in (0.0, 0.15, 0.85):
            path.append(((xm, TY - (k + f) * dv, EQ_Z), 0.80 if f == 0.0 else 1.0))
    path.append(((xm, EQ_BOT - 0.03, EQ_Z), 1.0))
    prof = [(-EQ_T / 2, -wx / 2), (EQ_T / 2, -wx / 2), (EQ_T / 2, wx / 2), (-EQ_T / 2, wx / 2)]
    # boğumlar yalnız kalınlıkta: yan yüzler düz, tek ada (yanları da boğumluyken bakla başına ayrı adalar: 530 ada)
    sweep_u(g, [q for q, _ in path], prof, D, STEEL, up=(1, 0, 0), su=[sc for _, sc in path])
    oil(g, (xm, TY - 0.30, EQ_Z), 0.16)
    oil(g, (xm, EQ_BOT + 0.05, EQ_Z), 0.12)
    # Kılavuz kutusu (yanağın iç yüzünde, kuyunun kenarında): üstte iki makara ve yanaklar
    ga, gb = sorted((s * 0.43, s * 0.555))
    boxr(g, ga, gb, 0.88, EQ_BOT, EQ_Z - 0.10, EQ_Z + 0.09, bev=0.012)
    with g.lvl(1):
        for sx in (xa - 0.008, xb + 0.008):
            boxr(g, sx - 0.006, sx + 0.006, EQ_BOT - 0.01, EQ_BOT + 0.075, EQ_Z - 0.07, EQ_Z + 0.07, bev=0.003)
        for dz in (-1, 1):
            cyl(g, (xm, EQ_BOT + 0.035, EQ_Z + dz * (EQ_T / 2 + 0.024)), 0.022, wx + 0.012, 'x', BRIGHT_C, BRIGHT, n=14)
        box(Drop(g, (s, 0, 0)), (ga - 0.003 if s > 0 else gb + 0.003, 0.955, EQ_Z), (0.006, 0.09, 0.15), bev=0.002)  # iç yan kapak
        box(Drop(g, DOWN), (xm, EQ_BOT + 0.001, EQ_Z), (wx + 0.012, 0.002, EQ_T + 0.016), BLACK_C, BLACK)      # zincir ağzı
    with g.lvl(2):
        for dz in (-1, 1):
            for sx in (xa - 0.014, xb + 0.014):
                cyl(g, (sx + (0.006 if sx > xm else -0.006), EQ_BOT + 0.035, EQ_Z + dz * (EQ_T / 2 + 0.024)), 0.012, 0.012, 'x',
                    STEEL_C, STEEL, n=6)
        for dz in (-0.088, 0.078):
            for xx in (0.462, 0.518):
                nut(g, (s * xx, EQ_BOT, EQ_Z + dz), (0, 1, 0), 0.018, washer=False)
        grease(g, (xm, 0.96, EQ_Z + 0.09), (0, 0, 1), 0.008)


def window_head(g, c, normal, w, h, d):
    """Veri alıcısı başı (Commons 03, Alabama sağdan): kutu, dışa bakan yuvarlak köşeli çerçeveli pencere, içinde üst üste iki
    kadran (kaba ve ince; çizgi ve ibre pişirmede), siper, yanda iki lamba."""
    with g.at(basis(c, normal, (0, 1, 0))):
        box(g, (0, 0, -d / 2), (w, h, d), bev=0.015)
        fw, fh = w / 2 - 0.02, h / 2 - 0.025
        bk = Drop(g, (0, 0, -1))   # çerçeve, koyu zemin, kadranlar: yüzeye oturan arka yüzler atılır
        plate(bk, rrect(-fw, -fh, fw, fh, 0.03, n=4), [rrect(-fw + 0.02, -fh + 0.02, fw - 0.02, fh - 0.02, 0.018, n=4)], 0.0, 0.012,
              'xy', bev=0.002)
        box(bk, (0, 0, 0.001), (2 * fw - 0.036, 2 * fh - 0.036, 0.002), D, STEEL)
        rr = min(fw - 0.03, (fh - 0.03) / 2.3)
        for k in (-1, 1):
            yy = k * (fh - 0.02) * 0.48
            cyl(bk, (0, yy, 0.005), rr * 1.15, 0.008, 'z', BRIGHT_C, BRIGHT, n=20, bev=0.001)
            cyl(bk, (0, yy, 0.0095), rr, 0.001, 'z', DIAL_C, DIAL, n=24)
            g.dials.append((tuple(g.world((0, yy, 0.0102))), tuple(g.wdir((0, 0, 1))), tuple(g.wdir((0, 1, 0))), rr,
                            0.9 if k > 0 else 2.4))
        with g.lvl(1):
            box(g, (0, h / 2 + 0.005, 0.02), (w + 0.02, 0.012, 0.10), bev=0.002)
            for k in (-1, 1):
                lamp(g, (-(w / 2 - 0.001), k * 0.06, -d / 2), (-1, 0, 0), 0.014, col=0xC0392B if k > 0 else 0x3E8E41)
        with g.lvl(2):
            for sx in (-1, 1):
                for sy in (-1, 1):
                    nut(g, (sx * (fw - 0.015), sy * (fh - 0.015), 0.012), (0, 0, 1), 0.012, washer=False)


def column_cable(g, pts, clips=()):
    with g.lvl(1):
        tube(g, pts, 0.012, BLACK_C, RUBBER, n=6)
    with g.lvl(2):
        for (p, axis) in clips:
            cyl(g, p, 0.018, 0.022, axis, STEEL_C, STEEL, n=8)


def col_left(g):
    """Sol: yuvarlak kolon muylunun 0,7 m önünde (veri alıcısı ve el çarkları; görevi tahmin): dışa bakan pencereli alıcı başı,
    dişli kutusunun ön ve arka yüzünde el çarkı (Commons 03); dışında kolona dönük oturan nişancı (AA Journal 1954), ayak dayanağı."""
    x, z = COL_L
    lathe(g, (x, DECK, z), 'y', [(0.0, 0.0), (0.14, 0.0), (0.14, 0.022), (0.105, 0.022), (0.09, 0.05), (0.078, 0.07), (0.0, 0.07)],
          n=24)
    cylp(g, (x, DECK + 0.05, z), (x, 1.41, z), 0.075, n=20)
    boxr(g, x - 0.09, x + 0.09, 1.40, 1.66, z - 0.10, z + 0.10, bev=0.015)
    for sz in (-1, 1):
        cylp(g, (x, 1.53, z + sz * 0.095), (x, 1.53, z + sz * 0.19), 0.02, STEEL_C, STEEL, n=10)
        handwheel(g, (x, 1.53, z + sz * 0.20), (0, 0, sz), 0.17, spokes=5)
    cylp(g, (x, 1.65, z), (x, 1.95, z), 0.05, n=16)
    window_head(g, (x + 0.12, 2.06, z), (1, 0, 0), 0.16, 0.28, 0.24)
    with g.lvl(1):
        cyl(g, (x, 1.39, z), 0.088, 0.02, 'y', n=20, bev=0.004)            # kolon başı bileziği
        cyl(g, (x, 1.70, z), 0.065, 0.04, 'y', n=16, bev=0.006)            # boyun bileziği
        tag1(g, (x + 0.09, 1.60, z), (1, 0, 0), (0, 1, 0), 0.09, 0.05)
        box(Drop(g, (-1, 0, 0)), (x + 0.091, 1.47, z), (0.004, 0.08, 0.14), bev=0.001)       # muayene kapağı
    with g.lvl(2):
        nut_ring(g, (x, DECK + 0.022, z), (0, 1, 0), 0.122, 6, 0.02)
        grease(g, (x + 0.09, 1.47, z + 0.085), (1, 0, 0), 0.008)
        for j in (-1, 1):
            for k in (-1, 1):
                nut(g, (x + j * 0.06, 1.66, z + k * 0.07), (0, 1, 0), 0.016, washer=False)
                nut(g, (x + 0.09, 1.47 + j * 0.03, z + k * 0.06), (1, 0, 0), 0.012, washer=False)
    # Kablo: kolonun arkasından güverteye, arkasındaki lamba kutusuna
    q = z - 0.087
    column_cable(g, [(x, 1.40, z - 0.06), (x, 1.36, q), (x, 1.00, q), (x, 0.955, q - 0.02), (x, 0.923, z - 0.17), (x, 0.923, -0.28),
                     (x, 0.95, -0.355)],
                 clips=[((x, 1.25, q), 'y'), ((x, 1.05, q), 'y')])
    # Oturak: kolonun dışında, kolona dönük; ayak dayanağı
    sx = x + 0.56
    seat(g, (sx, DECK + 0.52, z), -math.pi / 2, w=0.34, d=0.30, back=0.22, post=0.50)
    lathe(g, (sx, DECK, z), 'y', [(0.0, 0.0), (0.11, 0.0), (0.11, 0.012), (0.09, 0.012), (0.035, 0.035), (0.0, 0.035)], n=16)
    with g.lvl(1):
        box(g, (x + 0.26, DECK + 0.12, z), (0.10, 0.02, 0.32), STEEL_C, STEEL, pat=P_TREAD, bev=0.003)
        for sz in (-1, 1):
            cylp(g, (x + 0.26, DECK, z + sz * 0.12), (x + 0.26, DECK + 0.115, z + sz * 0.12), 0.012, STEEL_C, STEEL, n=6)
    with g.lvl(2):
        nut_ring(g, (sx, DECK + 0.012, z), (0, 1, 0), 0.10, 4, 0.016, a0=math.pi / 4)


def lamps_left(g):
    """Sol: kolonun arkasında, muylunun önünde denetim kutusu yığını (altta bağlantı kutusu, üstte üç lambalı kutu ve siperi;
    lambalar dışa bakar; Commons 03)."""
    x0, x1, z0, z1 = 0.76, 1.00, -0.62, -0.36
    zc = (z0 + z1) / 2
    boxr(g, x0, x1, DECK, 1.30, z0, z1, bev=0.015)
    boxr(g, x0 + 0.01, x1 - 0.01, 1.30, 1.64, z0 + 0.01, z1 - 0.01, bev=0.015)
    boxr(g, x0 - 0.015, x1 + 0.02, DECK, DECK + 0.02, z0 - 0.02, z1 + 0.02, bev=0.004)
    xf = x1 - 0.01
    with g.lvl(1):
        for k in range(3):
            lamp(g, (xf, 1.54, zc - 0.08 + 0.08 * k), (1, 0, 0), 0.02, col=(0xC0392B, 0xE0B030, 0x3E8E41)[k])
        box(g, (xf + 0.025, 1.595, zc), (0.07, 0.008, 0.26), bev=0.002)                # siper
        box(Drop(g, (-1, 0, 0)), (x1 + 0.002, 1.12, zc), (0.004, 0.24, 0.20), bev=0.001)  # alt kutunun kapağı
        tag1(g, (xf, 1.40, zc), (1, 0, 0), (0, 1, 0), 0.10, 0.05)
        cyl(g, (x1 + 0.01, 1.22, zc + 0.07), 0.026, 0.02, 'x', BLACK_C, BLACK, n=14)    # şalter
    with g.lvl(2):
        lever(g, (x1 + 0.02, 1.22, zc + 0.07), (x1 + 0.05, 1.25, zc + 0.07), 0.005, knob=0.008)
        for dy in (0.97, 1.27):
            for dz in (z0 + 0.03, z1 - 0.03):
                nut(g, (x1, dy, dz), (1, 0, 0), 0.014, washer=False)
        for dy in (1.33, 1.61):
            for dz in (z0 + 0.04, z1 - 0.04):
                nut(g, (xf, dy, dz), (1, 0, 0), 0.014, washer=False)


def col_right(g):
    """Sağ arka: kutu kolon muylunun arkasında (veri alıcısı; görevi tahmin): dışa bakan pencereli baş, arkaya bakan büyük ve dışa
    bakan küçük el çarkı, dibinde cıvatalı yuvarlak dişli kapağı (Alabama arkadan ve sağdan)."""
    x, z = COL_R
    boxr(g, x - 0.12, x + 0.12, DECK, 1.84, z - 0.12, z + 0.12, bev=0.015)
    boxr(g, x - 0.15, x + 0.12, DECK, DECK + 0.03, z - 0.15, z + 0.15, bev=0.005)
    window_head(g, (x - 0.13, 1.985, z), (-1, 0, 0), 0.22, 0.30, 0.26)
    cylp(g, (x, 1.46, z - 0.115), (x, 1.46, z - 0.21), 0.022, STEEL_C, STEEL, n=10)
    handwheel(g, (x, 1.46, z - 0.22), (0, 0, -1), 0.20, spokes=4)
    cylp(g, (x - 0.115, 1.63, z + 0.02), (x - 0.20, 1.63, z + 0.02), 0.016, STEEL_C, STEEL, n=8)
    handwheel(g, (x - 0.21, 1.63, z + 0.02), (-1, 0, 0), 0.12, spokes=4)
    cyl(g, (x - 0.135, 1.05, z - 0.03), 0.10, 0.04, 'x', n=24, bev=0.006)           # dişli kapağı
    with g.lvl(1):
        box(Drop(g, (1, 0, 0)), (x - 0.122, 1.33, z), (0.004, 0.30, 0.18), bev=0.001)  # kapak
        hinge(g, (x - 0.126, 1.33, z + 0.095), 'y', 0.008, 0.26, knuckles=3)
        tag1(g, (x, 1.72, z - 0.12), (0, 0, -1), (0, 1, 0), 0.10, 0.05)
        cyl(g, (x - 0.16, 1.05, z - 0.03), 0.04, 0.012, 'x', n=16)
    with g.lvl(2):
        nut_ring(g, (x - 0.155, 1.05, z - 0.03), (-1, 0, 0), 0.08, 8, 0.016, a0=math.pi / 8)
        for dx, dz in ((-0.135, -0.135), (-0.135, 0.135), (0.10, -0.135), (0.10, 0.135)):
            nut(g, (x + dx, DECK + 0.03, z + dz), (0, 1, 0), 0.02, washer=False)
        lever(g, (x - 0.124, 1.44, z - 0.05), (x - 0.15, 1.40, z - 0.05), 0.006, knob=0.010)
        grease(g, (x - 0.12, 1.55, z + 0.085), (-1, 0, 0), 0.008)
    column_cable(g, [(x + 0.05, 1.02, z + 0.115), (x + 0.05, 0.96, z + 0.16), (x + 0.04, 0.923, z + 0.22), (x, 0.923, -0.62),
                     (x - 0.02, 0.95, -0.515)])


def lamps_right(g):
    """Sağ: muylunun yanında alçak üç lambalı kutu (lambalar dışa bakar, siperli; şalter ve künye)."""
    x0, x1, z0, z1 = -1.06, -0.82, -0.52, -0.22
    boxr(g, x0, x1, DECK, 1.36, z0, z1, bev=0.015)
    boxr(g, x0 - 0.02, x1 + 0.02, DECK, DECK + 0.02, z0 - 0.02, z1 + 0.02, bev=0.004)
    with g.lvl(1):
        for k in range(3):
            lamp(g, (x0, 1.27, -0.45 + 0.08 * k), (-1, 0, 0), 0.02, col=(0xC0392B, 0xE0B030, 0x3E8E41)[k])
        box(g, (x0 - 0.03, 1.34, -0.37), (0.06, 0.008, 0.26), bev=0.002)                # siper
        tag1(g, (x0, 1.12, -0.42), (-1, 0, 0), (0, 1, 0), 0.10, 0.05)
        cyl(g, (x0 - 0.01, 1.12, -0.29), 0.026, 0.02, 'x', BLACK_C, BLACK, n=14)       # şalter
    with g.lvl(2):
        lever(g, (x0 - 0.02, 1.12, -0.29), (x0 - 0.05, 1.15, -0.29), 0.005, knob=0.008)
        for dy in (0.95, 1.31):
            for dz in (z0 + 0.03, z1 - 0.03):
                nut(g, (x0, dy, dz), (-1, 0, 0), 0.014, washer=False)


def instr_front(g):
    """Sağ ön köşe: ayaklı küçük ölçü kutusu (koyu camlı pencere dışa, siper; görevi belirsiz)."""
    x, z = -1.55, 1.12
    lathe(g, (x, DECK, z), 'y', [(0.0, 0.0), (0.11, 0.0), (0.11, 0.014), (0.09, 0.014), (0.045, 0.035), (0.04, 0.05), (0.0, 0.05)],
          n=16)
    cylp(g, (x, DECK + 0.04, z), (x, 1.16, z), 0.035, n=12)
    boxr(g, x - 0.10, x + 0.10, 1.15, 1.40, z - 0.08, z + 0.08, bev=0.012)
    with g.lvl(1):
        box(Drop(g, (1, 0, 0)), (x - 0.101, 1.29, z), (0.004, 0.12, 0.11), GLASS_C, GLASS)  # pencere
        box(g, (x - 0.13, 1.388, z), (0.06, 0.008, 0.16), bev=0.002)                    # siper
        tag1(g, (x, 1.22, z + 0.08), (0, 0, 1), (0, 1, 0), 0.08, 0.04)
        cyl(g, (x, 1.14, z), 0.05, 0.02, 'y', n=14)
    with g.lvl(2):
        nut_ring(g, (x, DECK + 0.014, z), (0, 1, 0), 0.10, 4, 0.016, a0=math.pi / 4)
        for j in (-1, 1):
            for k in (-1, 1):
                nut(g, (x - 0.10, 1.29 + j * 0.08, z + k * 0.06), (-1, 0, 0), 0.012, washer=False)


def rest_rear(g):
    """Sağ arka köşe: çatallı dayanak direği ve dibinden dışa uzanan kancalı boru (Alabama arkadan; görevi belirsiz)."""
    x, z = -1.40, -1.60
    lathe(g, (x, DECK, z), 'y', [(0.0, 0.0), (0.12, 0.0), (0.12, 0.018), (0.10, 0.018), (0.07, 0.04), (0.055, 0.09), (0.0, 0.09)],
          n=20)
    cylp(g, (x, DECK + 0.08, z), (x, 1.52, z), 0.045, n=14)
    boxr(g, x - 0.17, x + 0.17, 1.50, 1.54, z - 0.05, z + 0.05, bev=0.008)
    for sx in (-1, 1):
        box(g, (x + sx * 0.155, 1.568, z), (0.03, 0.08, 0.10), M=Rz(-sx * 0.35), bev=0.006)
    with g.lvl(1):
        cyl(g, (x, 1.05, z), 0.06, 0.09, 'y', n=14, bev=0.006)
        cyl(g, (x, 1.48, z), 0.06, 0.04, 'y', n=14, bev=0.006)
        tube(g, [(x - 0.05, 0.927, z), (x - 0.35, 0.927, z), (x - 0.47, 0.95, z), (x - 0.55, 1.00, z), (x - 0.59, 1.06, z),
                 (x - 0.57, 1.10, z), (x - 0.53, 1.09, z)], 0.018, None, PAINT, n=8)
    with g.lvl(2):
        nut_ring(g, (x, DECK + 0.018, z), (0, 1, 0), 0.11, 4, 0.018, a0=math.pi / 4)
        nut(g, (x + 0.06, 1.05, z), (1, 0, 0), 0.02, washer=False)


# ================================================================ BEŞİK
SIDE = [(-1.00, -0.30), (-0.45, -0.30), (-0.30, -0.47), (2.05, -0.47), (2.05, 0.20), (-1.00, 0.20)]


def yoke_hole():
    c = BY
    pts = []
    a0 = math.degrees(math.asin(0.095 / 0.186))
    a1 = math.degrees(math.asin(0.055 / 0.186))
    for k in range(11):
        a = math.radians(a0 + (180 - 2 * a0) * k / 10)
        pts.append((0.186 * math.cos(a), c + 0.186 * math.sin(a)))
    pts += [(-0.231, c + 0.095), (-0.231, c - 0.055)]
    for k in range(11):
        a = math.radians(180 + a1 + (180 - 2 * a1) * k / 10)
        pts.append((0.186 * math.cos(a), c + 0.186 * math.sin(a)))
    pts += [(0.231, c - 0.055), (0.231, c + 0.095)]
    return pts


def yoke_outer():
    pts = [(0.34 * math.cos(math.radians(a)), BY + 0.34 * math.sin(math.radians(a))) for a in range(25, 156, 13)]
    pts += [(-0.385, 0.20), (-0.385, -0.30), (-0.25, -0.49), (0.25, -0.49), (0.385, -0.30), (0.385, 0.20)]
    return pts


def pitch(g):
    with g.part('pitch'):
        cradle(g)
        recoil_cyls(g)
        arc(g)
        rammer(g)
        tray(g)
        firing_lever(g)
        for s_ in (1, -1):
            eq_wheel(g, s_)


def cradle(g):
    for s in (1, -1):
        xa, xb = sorted((s * 0.285, s * 0.385))
        plate(g, SIDE, [], xa, xb, 'zy', bev=0.012)
        # Üst flanş (alt yüzü gizli) ve kızak kılavuzları (namlu kızakları için)
        ya, yb = sorted((s * 0.275, s * 0.395))
        boxr(Drop(g, DOWN), ya, yb, 0.20, 0.218, -1.00, 2.05, bev=0.004)
        ga, gb = sorted((s * 0.245, s * 0.285))
        boxr(g, ga, gb, 0.125, 0.16, -1.00, 0.10, STEEL_C, STEEL, bev=0.004)
        boxr(g, ga, gb, -0.02, 0.015, -1.00, 0.10, STEEL_C, STEEL, bev=0.004)
        # Muylu göbeği ve pimi
        cyl(g, (s * 0.4675, 0.0, 0.0), 0.17, 0.165, 'x', n=28, bev=0.012)
        cyl(g, (s * 0.675, 0.0, 0.0), 0.084, 0.25, 'x', BRIGHT_C, BRIGHT, n=20)
        # Yan kirişte dikmeler ve kaynak dikişleri
        with g.lvl(1):
            for zz in (0.45, 0.95, 1.45, 1.90):
                box(Drop(g, (-s, 0, 0)), (s * 0.392, -0.135, zz), (0.014, 0.62, 0.04), bev=0.003)
            box(g, (s * 0.39, 0.19, 0.55), (0.012, 0.012, 2.9), pat=P_WELD)
        with g.lvl(2):
            nut_line(g, (s * 0.385, -0.42, 0.30), (s * 0.385, -0.42, 1.95), 8, (s, 0, 0), 0.022)
        oil(g, (s * 0.265, 0.07, -0.45), 0.16)
    # Alt levha ve bölmeler
    boxr(g, -0.395, 0.395, -0.49, -0.47, -0.30, 2.05, bev=0.004)
    for zz in (0.0, 0.95, 1.70):
        holes = [] if zz == 0.0 else [circle(0.11, -0.26, 0.088, n=16), circle(-0.11, -0.26, 0.088, n=16)]
        plate(g, [(-0.285, -0.47), (0.285, -0.47), (0.285, -0.10), (-0.285, -0.10)], holes, zz - 0.015, zz + 0.015, 'xy',
              lvl=0 if zz == 0.0 else 1)
    # Ön boyunduruk: taşıyıcı çubuk yarıklı delik, V alt, iki kaldırma kulağı
    plate(g, yoke_outer(), [yoke_hole(), circle(0.11, -0.26, 0.089, n=24), circle(-0.11, -0.26, 0.089, n=24)], 2.05, 2.30, 'xy',
          bev=0.01)
    with g.lvl(1):
        for s in (1, -1):
            box(g, (s * 0.207, BY - 0.061, 2.175), (0.05, 0.012, 0.25), BRIGHT_C, BRIGHT)
            box(g, (s * 0.207, BY + 0.101, 2.175), (0.05, 0.012, 0.25), BRIGHT_C, BRIGHT)
    for s in (1, -1):
        xa, xb = sorted((s * 0.12, s * 0.16))
        lug = [(2.10, 0.40), (2.25, 0.40)] + [(2.175 + 0.075 * math.cos(math.radians(a)), 0.49 + 0.075 * math.sin(math.radians(a)))
                                              for a in range(0, 181, 20)]
        plate(g, lug, [circle(2.175, 0.49, 0.035, n=12)], xa, xb, 'zy', bev=0.004)
    with g.lvl(2):
        for k in range(8):
            a = math.radians(30 + 120 * k / 7)
            nut(g, (0.29 * math.cos(a), BY + 0.29 * math.sin(a), 2.30), (0, 0, 1), 0.024, washer=False)
        for s in (1, -1):
            nut(g, (s * 0.33, -0.10, 2.30), (0, 0, 1), 0.024, washer=False)
        grease(g, (0.0, BY + 0.34, 2.12), (0, 1, 0), 0.009)
    oil(g, (0.0, BY + 0.10, 2.20), 0.16)
    # Kaldırma kulakları (üst flanşlarda, önde)
    with g.lvl(1):
        for s in (1, -1):
            boxr(g, s * 0.335 - 0.03, s * 0.335 + 0.03, 0.214, 0.232, 1.60, 1.76, bev=0.003)
            torus(g, (s * 0.335, 0.232, 1.68), 'x', 0.045, 0.012, n=16, m=6, a0=0.0, a1=math.pi)
    # Kızak kamı (sağ kirişin üstünde, kama kolunun makarası için)
    prism(g, [(-0.95, 0.218), (-0.55, 0.218), (-0.62, 0.226), (-0.90, 0.226)], -0.365, -0.305, 'zy', STEEL_C, STEEL, bev=0.002)


def recoil_cyls(g):
    """Fren/geri getiricinin duran kısmı: piston çubukları beşiğin arka bölmesine bağlı, silindirler (namluyla geri teper,
    bkz. moving_cyls) boyunduruktaki burçlardan ve bölmelerden geçer (tahmin: çubuk bağlantısı görünmüyor)."""
    for s in (1, -1):
        x = s * 0.11
        cylp(g, (x, -0.26, 0.015), (x, -0.26, 1.16), 0.035, BRIGHT_C, BRIGHT, n=14)
        cyl(g, (x, -0.26, -0.03), 0.06, 0.03, 'z', n=16, bev=0.004)
        lathe(g, (x, -0.26, 2.30), 'z', [(0.089, 0.0), (0.118, 0.0), (0.118, 0.022), (0.089, 0.022)], n=24, closed=True)
        with g.lvl(2):
            nut(g, (x, -0.26, -0.045), (0, 0, -1), 0.05, washer=False, col=STEEL_C, cls=STEEL)
            nut_ring(g, (x, -0.26, 2.322), (0, 0, 1), 0.1035, 6, 0.014, a0=math.pi / 6)
        oil(g, (x, -0.26, 0.60), 0.06)
        oil(g, (x, -0.26, 2.33), 0.08)
    # Değişken geri tepme ayar çubuğu (sağ silindirin yanında)
    with g.lvl(1):
        cylp(g, (-0.20, -0.39, 0.05), (-0.20, -0.39, 1.60), 0.012, STEEL_C, STEEL, n=8)
        box(g, (-0.20, -0.39, 1.65), (0.05, 0.05, 0.10), D, STEEL, bev=0.006)
        box(g, (-0.20, -0.39, 0.03), (0.05, 0.06, 0.08), D, STEEL, bev=0.006)


def arc(g):
    """Tek yükseliş yayı: beşiğin altında ortada, dişleri dışta; gövde levhası ve arka destek kaburgası."""
    a0, a1 = math.radians(245), math.radians(336)
    gear_sector(g, (0, 0, 0), 'x', 1.02, 0.07, a0, a1, 62, 0.034, web=0.885)
    lathe_sec(g, (0, 0, 0), 'x', [(0.87, -0.055), (0.89, -0.055), (0.89, 0.055), (0.87, 0.055)], n=20, closed=True, a0=a0, a1=a1)
    web = [at_phi(0.875, a) for a in range(245, 301, 5)] + [(-0.30, -0.48), (0.40, -0.48)]
    plate(g, web, [circle(*at_phi(0.68, 262), 0.075, n=14), circle(*at_phi(0.70, 287), 0.07, n=14)], -0.02, 0.02, 'zy', bev=0.004)
    with g.lvl(1):
        z0, y0 = at_phi(0.875, 320)
        sweep(g, [(0, y0, z0), (0, -0.48, -0.30)], [(-0.02, -0.03), (0.02, -0.03), (0.02, 0.03), (-0.02, 0.03)], up=(1, 0, 0))
    with g.lvl(2):
        for a in range(250, 300, 12):
            z0, y0 = at_phi(0.80, a)
            for s in (1, -1):
                rv(g, (s * 0.02, y0, z0), (s, 0, 0), 0.008)
    for a in (255, 290, 325):
        z0, y0 = at_phi(1.0, a)
        oil(g, (0.0, y0, z0), 0.12)


def rammer(g):
    """Power Rammer M9 kutusu (namlunun üstünde): arka yüzü kama yüzüyle aynı hizada (iki saat, siperli koyu pano); sağda kısa
    (çerçeveli yan pencere), solda öne uzanan zincir yatağı (oval künye ve üst kapak: CAF 18); sol arkada dişli göbekli sürme kutusu
    (iki kapak); üstte sürme motoru ve dişliyle bağlı tapa makinesi."""
    boxr(g, -0.24, 0.42, 0.36, 0.62, -0.65, 0.28, bev=0.04, seg=2)               # arka blok
    boxr(g, 0.02, 0.42, 0.36, 0.60, 0.20, 1.55, bev=0.04, seg=2)                 # sol zincir yatağı
    boxr(g, 0.29, 0.42, -0.20, 0.40, -0.65, -0.24, bev=0.02)                     # sürme kutusu
    with g.at(Tr(0.355, 0.29, -0.65)):
        lathe(g, (0, 0, 0), 'z', [(0.0, 0.0), (0.05, 0.0), (0.05, -0.022), (0.036, -0.036), (0.0, -0.036)], n=24)
    for zz in (0.70, 1.35):
        boxr(g, 0.29, 0.38, 0.214, 0.37, zz - 0.06, zz + 0.06, bev=0.006)         # zincir yatağının ayakları (sol flanşta)
    boxr(g, -0.33, -0.20, 0.214, 0.37, 0.10, 0.24, bev=0.006)                    # sağ ayak
    with g.lvl(1):
        for (z0, z1) in ((-0.63, -0.455), (-0.435, -0.26)):
            box(Drop(g, (-1, 0, 0)), (0.422, 0.13, (z0 + z1) / 2), (0.004, 0.40, z1 - z0), bev=0.001)
            hinge(g, (0.425, 0.13, z0 + 0.012), 'y', 0.008, 0.34, knuckles=3)
        box(Drop(g, (0, 0, 1)), (0.04, 0.48, -0.652), (0.30, 0.16, 0.004), D, STEEL, bev=0.001)
        for xg in (-0.04, 0.12):
            gauge(Drop(g, (0, 0, -1)), (xg, 0.48, -0.654), (0, 0, -1), (0, 1, 0), 0.04)
        box(g, (0.04, 0.575, -0.68), (0.34, 0.008, 0.06), bev=0.002)
        plate(Drop(g, (1, 0, 0)), rrect(-0.42, 0.40, -0.14, 0.58, 0.03, n=4), [rrect(-0.40, 0.42, -0.16, 0.56, 0.02, n=4)], -0.246, -0.24, 'zy',
              bev=0.001)
        box(Drop(g, (1, 0, 0)), (-0.241, 0.49, -0.28), (0.002, 0.14, 0.24), D, STEEL)
        with g.at(basis((0.42, 0.48, 0.85), (1, 0, 0), (0, 1, 0)) @ Sc(0.09, 0.05, 1)):
            cyl(Drop(g, (0, 0, -1)), (0, 0, 0.0015), 1.0, 0.003, 'z', 0xA8AAA6, BRIGHT, n=28)
        g.marks.append(('plate', tuple(g.world((0.423, 0.48, 0.85))), tuple(g.wdir((1, 0, 0))), tuple(g.wdir((0, 1, 0))), 0.12, 0.06))
        box(Drop(g, DOWN), (0.22, 0.602, 0.90), (0.30, 0.004, 0.60), bev=0.001)
        hinge(g, (0.07, 0.606, 0.90), 'z', 0.008, 0.50, knuckles=3)
    with g.lvl(2):
        for zz in (-0.545, -0.35):
            lever(g, (0.424, 0.28, zz), (0.432, 0.22, zz), 0.006, knob=0.008)
        for z in (-0.60, -0.45, -0.30):
            nut(g, (0.42, -0.15, z), (1, 0, 0), 0.016, washer=False)
        for z in (-0.52, 0.0, 0.20):
            nut(g, (-0.24, 0.415, z), (-1, 0, 0), 0.016, washer=False)
        nut_ring(g, (0.355, 0.29, -0.686), (0, 0, -1), 0.026, 6, 0.010)
        with g.at(basis((0.42, 0.48, 0.85), (1, 0, 0), (0, 1, 0))):
            for sx in (-1, 1):
                rv(g, (sx * 0.075, 0, 0.003), (0, 0, 1), 0.004, 0xA8AAA6, BRIGHT)
        nut_line(g, (0.36, 0.604, 0.64), (0.36, 0.604, 1.16), 4, (0, 1, 0), 0.014)
        for zz in (-0.41, -0.15):
            for yy in (0.41, 0.57):
                nut(g, (-0.246, yy, zz), (-1, 0, 0), 0.010, washer=False)
    # Sürme motoru (üstte, eksen z) ve tapa makinesi (sol önde)
    cyl(g, (0.0, 0.76, -0.10), 0.12, 0.40, 'z', n=24, bev=0.01)
    for zz in (-0.30, 0.10):
        cyl(g, (0.0, 0.76, zz), 0.125, 0.03, 'z', n=24, bev=0.005)
    with g.at(Tr(0.0, 0.76, -0.315)):
        lathe(g, (0, 0, 0), 'z', [(0.0, -0.05), (0.08, -0.05), (0.11, -0.03), (0.115, 0.0), (0.0, 0.0)], n=20, pat=P_PERF)
    boxr(g, -0.07, 0.07, 0.85, 0.92, -0.14, 0.0, bev=0.01)
    for zz in (-0.22, 0.02):
        boxr(g, -0.08, 0.08, 0.60, 0.68, zz - 0.03, zz + 0.03, bev=0.005)
    cyl(g, (0.33, 0.77, 0.05), 0.13, 0.36, 'z', n=24, bev=0.012)
    lathe(g, (0.33, 0.77, 0.23), 'z', [(0.0, 0.0), (0.135, 0.0), (0.135, 0.02), (0.10, 0.05), (0.06, 0.06), (0.0, 0.06)], n=24)
    boxr(g, 0.25, 0.41, 0.60, 0.68, -0.08, 0.18, bev=0.005)
    with g.lvl(1):
        dial(g, (0.33, 0.905, 0.05), (0, 1, 0), (0, 0, 1), 0.045, 1.3)
        cyl(Drop(g, DOWN), (0.33, 0.902, 0.05), 0.052, 0.006, 'y', BRIGHT_C, BRIGHT, n=20)
        cyl(Drop(g, DOWN), (0.33, 0.905, 0.05), 0.045, 0.002, 'y', DIAL_C, DIAL, n=20)
        box(g, (0.465, 0.74, 0.05), (0.03, 0.12, 0.20), D, STEEL, bev=0.006)
        tag1(g, (0.33, 0.77, 0.29), (0, 0, 1), (0, 1, 0), 0.08, 0.04)
        tube(g, [(0.07, 0.90, -0.07), (0.12, 0.94, -0.02), (0.20, 0.93, 0.02), (0.25, 0.86, 0.03)], 0.012, BLACK_C, RUBBER, n=6)
        tube(g, [(-0.07, 0.89, -0.07), (-0.15, 0.82, -0.03), (-0.19, 0.70, 0.05), (-0.20, 0.60, 0.10)], 0.012, BLACK_C, RUBBER, n=6)
    with g.lvl(2):
        torus(g, (-0.12, 0.62, -0.45), 'x', 0.035, 0.009, STEEL_C, STEEL, n=12, m=6, a0=0.0, a1=math.pi)


TRAY_H = (0.20, 0.72, -0.59)   # tepsi menteşesi (kutunun arka üstünde)
TRAY_A = math.radians(25.0)    # kaldırılmış tepsi açısı


def tray(g):
    """Doldurma tepsisi (kafes): kutunun arka üstünde menteşeli, kaldırılmış (doldurma dışı duruş)."""
    hx, hy, hz = TRAY_H
    for s in (1, -1):
        boxr(g, hx + s * 0.19 - 0.01, hx + s * 0.19 + 0.01, 0.59, 0.76, hz - 0.05, hz + 0.05, bev=0.004)
    cyl(g, (hx, hy, hz), 0.016, 0.42, 'x', BRIGHT_C, BRIGHT, n=10)
    with g.at(Tr(hx, hy, hz) @ Rx(TRAY_A)):
        R = 0.16
        for k in range(6):
            torus(g, (0, R, -0.04 - 0.13 * k), 'z', R, 0.012, STEEL_C, STEEL, n=16, m=6, a0=math.pi, a1=2 * math.pi)
        for a in (215, 245, 270, 295, 325):
            ar = math.radians(a)
            p = (R * math.cos(ar), R + R * math.sin(ar))
            cylp(g, (p[0], p[1], 0.0), (p[0], p[1], -0.72), 0.010, STEEL_C, STEEL, n=6)
        for s in (1, -1):
            tube(g, [(s * R, R, 0.02), (s * R, R, -0.72), (s * R * 0.9, R + 0.09, -0.80), (s * R * 0.55, R + 0.15, -0.83)], 0.014, None, PAINT, n=8)
            boxr(g, s * R - 0.02, s * R + 0.02, -0.02, R + 0.02, -0.05, 0.03, bev=0.005)
        tube(g, [(-R * 0.55, R + 0.15, -0.83), (R * 0.55, R + 0.15, -0.83)], 0.014, None, PAINT, n=8)
        with g.lvl(1):
            box(g, (0, 0.012, -0.70), (0.20, 0.03, 0.03), STEEL_C, STEEL, bev=0.004)
    oil(g, (hx, hy, hz), 0.08)


def firing_lever(g):
    """Ateşleme kolu: sol yan kirişte muylunun önünde, yukarı ve ileri; çubuğu muylu göbeğinin üstünden sürme kutusuna."""
    box(g, (0.405, -0.10, 0.55), (0.04, 0.10, 0.10), bev=0.006)
    lever(g, (0.43, -0.10, 0.55), (0.43, 0.05, 0.70), 0.012, knob=0.020)
    with g.lvl(1):
        tube(g, [(0.42, -0.05, 0.52), (0.42, 0.12, 0.40), (0.42, 0.185, 0.28), (0.42, 0.185, -0.10), (0.40, 0.185, -0.25)], 0.008,
             STEEL_C, STEEL, n=6)
        for zz in (0.20, -0.05):
            box(g, (0.4035, 0.185, zz), (0.037, 0.016, 0.02), bev=0.003)


def eq_wheel(g, s):
    """Denge zinciri tekerleği: muylu göbeğinde, beşikle döner; U kanallı jant, hafifletme delikli gövde levhası, cıvatalı göbek
    bileziği (yandan görünüşte büyük disk; fotoğrafta merkezi muylunun ~0,4 m altında görünüyor, burada eş merkezli: tahmin)."""
    prof = [(0.36, 0.438), (0.445, 0.438), (0.445, 0.452), (0.40, 0.452), (0.40, 0.528), (0.445, 0.528), (0.445, 0.542),
            (0.36, 0.542)]
    lathe_sec(g, (0, 0, 0), 'x', [(r, s * t) for r, t in prof], n=48, closed=True)
    xa, xb = sorted((s * 0.477, s * 0.503))
    holes = []                     # göbek deliği muylu göbeğinin içinde kalır: levha dolu
    for k in range(6):
        a = math.radians(30 + 60 * k)
        holes.append(circle(0.285 * math.cos(a), 0.285 * math.sin(a), 0.06, n=16))
    plate(g, circle(0.0, 0.0, 0.366, n=48), holes, xa, xb, 'zy', bev=0.004)
    with g.lvl(1):
        cyl(g, (s * 0.49, 0, 0), 0.215, 0.05, 'x', n=32, bev=0.006)
    with g.lvl(2):
        nut_ring(g, (s * 0.515, 0, 0), (s, 0, 0), 0.19, 8, 0.02, a0=math.pi / 8)
    oil(g, (s * 0.49, 0, -EQ_RC), 0.10)


# ================================================================ GERİ TEPEN KISIM
def tube_prof():
    return [(0.215, -0.10), (0.215, -0.02), (0.200, -0.02), (0.200, 0.05), (0.192, 1.00),
            (0.182, 2.00), (0.176, 2.40), (0.160, 3.76), (0.150, 3.80), (0.150, 3.84), (0.108, 6.55), (0.114, 6.60), (0.114, 6.73),
            (0.110, 6.77), (0.060, 6.77)]


def recoil(g):
    with g.part('recoil'):
        lathe_sec(g, (0, BY, 0), 'z', tube_prof(), n=32, out=1)       # arka ucu kama halkasının içinde (−0,10'dan başlar)
        lathe(g, (0, BY, 0), 'z', [(0.060, 6.77), (0.060, 6.20), (0.0, 6.20)], STEEL_C, STEEL, n=24)
        breech(g)
        gun_rails(g)
        bars(g)
        moving_cyls(g)


def breech(g):
    """Dik sürgülü kamalı dikdörtgen kama halkası; sağda açma krankı ve makarası."""
    boxr(g, -0.22, 0.22, -0.27, 0.33, -0.62, -0.10, bev=0.02, seg=2)
    boxr(g, -0.15, 0.15, -0.22, 0.25, -0.632, -0.62, STEEL_C, STEEL, bev=0.004)
    cyl(g, (0, BY, -0.64), 0.045, 0.03, 'z', BRIGHT_C, BRIGHT, n=16, bev=0.004)
    cyl(g, (0, BY, -0.66), 0.018, 0.02, 'z', STEEL_C, STEEL, n=10)
    with g.lvl(1):
        box(Drop(g, DOWN), (0, 0.331, -0.36), (0.30, 0.004, 0.40), BRIGHT_C, BRIGHT)
        for s in (1, -1):
            box(Drop(g, DOWN), (s * 0.07, 0.338, -0.40), (0.06, 0.012, 0.16), BRIGHT_C, BRIGHT, bev=0.002)
        tag1(g, (-0.221, 0.06, -0.50), (-1, 0, 0), (0, 1, 0), 0.12, 0.07)
    # Açma krankı (sağ yüzde) ve makarası (kızak kamının üstünden geçer)
    cyl(g, (-0.24, 0.27, -0.42), 0.045, 0.04, 'x', n=16, bev=0.006)
    sweep(g, [(-0.255, 0.27, -0.42), (-0.255, 0.27, -0.28)], [(-0.012, -0.025), (0.012, -0.025), (0.012, 0.025), (-0.012, 0.025)],
          STEEL_C, STEEL)
    cyl(g, (-0.33, 0.27, -0.27), 0.03, 0.05, 'x', STEEL_C, STEEL, n=14)
    cylp(g, (-0.255, 0.27, -0.27), (-0.31, 0.27, -0.27), 0.012, BRIGHT_C, BRIGHT, n=8)
    oil(g, (0.0, BY, -0.63), 0.12)


def moving_cyls(g):
    """Fren/geri getirici silindirleri: namlunun altında yan yana, namluyla geri teper; ön uçta çatal, ön kelepçenin dilinden
    pimle asılı (Mobile ve CAF Dallas yan görünüş: boyunduruğun önünde ~1 m görünür; seyirde namlu geri çekilince çatal
    boyunduruğa gelir, Ft Lee). İçi delik: beşikteki piston çubuğu arkadaki salmastradan girer."""
    zc = 3.46
    for s in (1, -1):
        x = s * 0.11
        # delik 2,14'te kapanır (çubuğun ucu en çok geri tepmede 2,11'e gelir); arka ucu kapağın içinde
        lathe_sec(g, (x, -0.26, 0.0), 'z', [(0.0, 2.14), (0.038, 2.14), (0.038, 1.02), (0.085, 1.02), (0.085, 3.315)], n=24, out=1)
        lathe(g, (x, -0.26, 0.0), 'z', [(0.0, 3.31), (0.095, 3.31), (0.095, 3.34), (0.08, 3.355), (0.0, 3.355)], n=24)
        lathe(g, (x, -0.26, 0.0), 'z', [(0.038, 0.99), (0.058, 0.99), (0.058, 1.025), (0.038, 1.025)], BRIGHT_C, BRIGHT, n=16,
              closed=True)
        # Çatal: iki levha ve pim; kelepçeden inen dil arada
        for k in (1, -1):
            xa, xb = sorted((x + k * 0.021, x + k * 0.033))
            out = [(3.35, -0.302)] + [(zc + 0.042 * math.cos(math.radians(a)), -0.26 + 0.042 * math.sin(math.radians(a)))
                                                   for a in range(-90, 91, 20)] + [(3.35, -0.218)]
            plate(g, out, [], xa, xb, 'zy', bev=0.003)
        tongue = [(zc - 0.02, -0.005), (zc + 0.02, -0.005)] + [(zc + 0.02 * math.cos(math.radians(a)), -0.26 + 0.02 * math.sin(math.radians(a)))
                                                            for a in range(0, -181, -30)]
        plate(g, tongue, [], x - 0.015, x + 0.015, 'zy', bev=0.003)
        cyl(g, (x, -0.26, zc), 0.015, 0.09, 'x', STEEL_C, STEEL, n=10)
        with g.lvl(1):
            cyl(g, (x, -0.160, 3.325), 0.012, 0.014, 'y', BRASS_C, BRASS, n=8)       # dolum tapası
        with g.lvl(2):
            for k in (1, -1):
                nut(g, (x + k * 0.045, -0.26, zc), (k, 0, 0), 0.026, washer=False, col=STEEL_C, cls=STEEL)
            for j in range(6):
                a = math.radians(60 * j)
                nut(g, (x + 0.064 * math.cos(a), -0.26 + 0.064 * math.sin(a), 3.355), (0, 0, 1), 0.016, washer=False)
        oil(g, (x, -0.26, 1.00), 0.07)


def gun_rails(g):
    for s in (1, -1):
        xa, xb = sorted((s * 0.22, s * 0.265))
        boxr(g, xa, xb, 0.02, 0.12, -0.62, 0.55, BRIGHT_C, BRIGHT, bev=0.004)
        ca, cb = sorted((s * 0.19, s * 0.225))
        boxr(g, ca, cb, 0.03, 0.11, 0.44, 0.52, bev=0.004)
    cyl(g, (0, BY, 0.48), 0.212, 0.08, 'z', n=32, bev=0.006)
    with g.lvl(2):
        for s in (1, -1):
            nut_line(g, (s * 0.265, 0.07, -0.55), (s * 0.265, 0.07, 0.48), 6, (s, 0, 0), 0.018, col=STEEL_C, cls=STEEL)


def bars(g):
    """Namlu taşıyıcı çubukları: boyunduruğun önünde namlunun iki yanında, namluyla geri teper (Alabama önden)."""
    for s in (1, -1):
        xa, xb = sorted((s * 0.188, s * 0.226))
        boxr(Drop(g, (s, 0, 0)), xa, xb, 0.07, 0.21, 1.90, 3.72)
        # Dış yüz: ortada parlak kızak şeridi, çevresi boyalı; aynı düzlemde tek yüzlü dörtgenler (üstüne konan 2 mm'lik şerit
        # levhası orta görünüşte kayboluyordu)
        xo = s * 0.226
        for y0, y1, z0, z1, br in ((0.07, 0.09, 1.90, 3.72, 0), (0.19, 0.21, 1.90, 3.72, 0), (0.09, 0.19, 1.90, 1.91, 0),
                                   (0.09, 0.19, 3.69, 3.72, 0), (0.09, 0.19, 1.91, 3.69, 1)):
            quad(g, [(xo, y0, z0), (xo, y1, z0), (xo, y1, z1), (xo, y0, z1)], (s, 0, 0), BRIGHT_C if br else None,
                 BRIGHT if br else PAINT)
    for zz in (3.46, 3.66):
        r = 0.176 - 0.016 * (zz - 2.40) / 1.36 + 0.022
        cyl(g, (0, BY, zz), r, 0.08, 'z', n=32, bev=0.008)
        for s in (1, -1):
            xa, xb = sorted((s * 0.17, s * 0.238))
            boxr(g, xa, xb, 0.058, 0.222, zz - 0.04, zz + 0.04, bev=0.006)
        boxr(g, -0.04, 0.04, BY - r - 0.04, BY - r + 0.01, zz - 0.04, zz + 0.04, bev=0.006)
        with g.lvl(2):
            cylp(g, (-0.05, BY - r - 0.02, zz), (0.05, BY - r - 0.02, zz), 0.009, STEEL_C, STEEL, n=6)
            for s in (1, -1):
                nut(g, (s * 0.05, BY - r - 0.02, zz), (s, 0, 0), 0.02, col=STEEL_C, cls=STEEL)
                nut(g, (s * 0.238, 0.14, zz), (s, 0, 0), 0.022)
    oil(g, (0.207, BY + 0.07, 2.6), 0.12)
    oil(g, (-0.207, BY + 0.07, 2.6), 0.12)


# ================================================================ doku kancası
_SH8 = ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1))


def _dil(m):
    out = m.copy()
    for sh in _SH8:
        out |= _np().roll(m, sh, (0, 1))
    return out


def _np():
    import numpy
    return numpy


def _spread(src, A, B, region, iters):
    """src dokularının değerini region içindeki öbür dokulara halka halka, komşu ortalamasıyla yayar."""
    np = _np()
    A, B, ok = A.copy(), B.copy(), src.copy()
    todo = region & ~src
    for _ in range(iters):
        if not todo.any():
            break
        okf = ok.astype(np.float32)
        a1, a2 = A * okf, B * okf
        s1, s2, cnt = np.zeros_like(A), np.zeros_like(A), np.zeros_like(A)
        for sh in _SH8:
            s1 += np.roll(a1, sh, (0, 1))
            s2 += np.roll(a2, sh, (0, 1))
            cnt += np.roll(okf, sh, (0, 1))
        f = todo & (cnt > 0)
        A[f] = s1[f] / cnt[f]
        B[f] = s2[f] / cnt[f]
        ok |= f
        todo &= ~f
    return A, B, ok


def unhide_ao(AO, AOS, cover, k=4, iters=48):
    """Gizli dokunun ortam gölgesi: başka parçanın altında kalan (temas eden) yüzün AO'su pişirmede kapkara çıkar (kısa menzilli
    AOS ~0). Orta ve uzak görünüşte üstteki ince parça (künye, kapak, kaburga, kanat çerçevesi, menteşe) seyreltmede çöküp
    kaybolunca ya da ince levhanın arka yüzü kalıp önü silinince bu kara iz açığa çıkıyordu (aa75j lod_ao + fark denetimi).
    Gizli dokular parça yokmuş gibi doldurulur: görünen dokuya bitişik ilk halka komşu ortalamasıyla (yakın görünüşteki temas
    çizgisi sürer), içerisi gizli bölgeden k+1 doku uzaktaki açık yüzeyden (temas gölgesi halkası taşınmaz); hiç kaynağı olmayan
    (tamamen gizli) ada nötr değer alır. Yerinde değiştirir; görünen dokulara dokunmaz. Namlu içi gibi derin ama açık oyuklar
    kısa menzilde açık kaldığı için (AOS yüksek) gizli sayılmaz."""
    np = _np()
    hid = cover & (AOS < 0.06) & (AO < 0.12)
    vis = cover & ~hid
    edge1 = hid & _dil(vis)
    near = hid.copy()
    for _ in range(k + 1):
        near = _dil(near) & cover
    far = cover & ~near
    An, Bn, okn = _spread(vis, AO, AOS, hid, iters)
    Af, Bf, okf = _spread(far, AO, AOS, cover, iters)
    inner = hid & ~edge1
    use_f = inner & okf
    use_n = hid & ~use_f & okn
    AO[use_f], AOS[use_f] = Af[use_f], Bf[use_f]
    AO[use_n], AOS[use_n] = An[use_n], Bn[use_n]
    rest = hid & ~use_f & ~use_n
    AO[rest], AOS[rest] = 0.72, 0.85
    return int(hid.sum()), int(use_f.sum()), int(use_n.sum()), int(rest.sum())


def paint(P):
    """Doku kancası (toplar.py, boyadan önce): yalnız gizli dokuların ortam gölgesi (unhide_ao); işaret ve desen yok."""
    unhide_ao(P.AO, P.AOS, P.cover)
