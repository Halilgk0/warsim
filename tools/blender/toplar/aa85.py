# 85 mm 52-K (85-мм зенитная пушка обр. 1939 г.) dört tekerlekli ZU-13 arabasında, ateş duruşunda: ayrıntılı model (2026-12-24).
# Düzen Aberdeen (ref 01–03), Krasnodar (04), Drzonów (05), Białystok (06) müze fotoğraflarından, 1941 ve 1942 savaş
# fotoğraflarından (07, 08), kılavuz çizimlerinden (09 nişancı yerleri, 10 dönüş dişlisi, 11 namlu freni; S/hava/ref/aa85) ve
# S/hava/veri/mevcut_aa85.md'den (kılavuz tablosu ru.wikipedia'dan, Traube 1946); plan ve tahminler S/hava/cikti/aa85/plan.md
# ve RAPOR.md.
#   - Geç üretim: 1943'ten sonraki kalkan (iki yarım, üst kapakları menteşeli, sağ kapakta nişangâh deliği), tek parça namlu,
#     yarıklı namlu freni. Ateş duruşu Traube'ye göre: çeki oku dikine kaldırılmış (-z), yan kollar açılıp kilitli, ayak sacları
#     indirilmiş, dingiller döndürülüp tekerler kaldırılmış, araba dört kriko tablasında terazilenmiş, yürüyüş kilidi (A çerçeve)
#     +z ucundaki krikonun üstüne yatırılmış, iki manivela tekerlerin dışında yerde, kazıklar çakılı, PUAZO kablosu takılı.
#   - Araba: orta kutu, iki boyuna kutu kiriş, uç dökümlerinde dingil yatakları ve uç krikoları, menteşeli iki yan kol (ucunda
#     kriko), dört delikli çeyrek ayak sacı; ortada konik kaide, üstünde sabit dişli çember ve bronz bölmeli halka. Dingiller:
#     döner boru, krank kolu, yaylı kolon, ZIS-5 tekeri (34×7); -z dingili döner (yön kolu), +z tekerlerinde fren kampanası.
#   - Dönen kısım: arkada dil biçimli döner tabla (denge kolonlarının çatalları dilin altında), gövde, yanaklar, ön traverste
#     kalkan ayakları. Sağda (-x) 1 numara: dönüş çarkı (çanak disk, eğik mil, konik dişli kutuları, çembere sonsuz vida),
#     PO-1 dürbünü, sapma masası ve üç nişangâh davulu, PUAZO yan açı alıcısı, oturak. Solda (+x) 4 numara: yükseliş çarkı (beş
#     kollu, ahşap tutamak), dişli kutusu ve pinyon, üstte ince üç kollu halka çark, PUAZO yükseliş alıcısı, oturak; sol arkada
#     tapa ayar makinesi (kapaklı yuva, tapa alıcısı, kol, krank).
#   - Beşik: muylu bloğu, üstte geri getirici (r 0,068), altta geri tepme freni (r 0,052), ön bilezik, kelepçe çerçevesi ve solda
#     topa ve nişangâha ibre alıcısı, altta yükseliş dişli yayı (R 0,505), denge kolonu çatalları.
#   - Geri tepen kısım: namlu, yarıklı fren (her yanda altı yarık), kama yuvası (dikey kama, açma ve ateş kolu), geri getirici ve
#     fren çubukları. Geri tepme 950–1150 mm (0°) ve 600–700 mm (en yüksek açı; kılavuz tablosu).
# Ölçüler: ateş hattı 1,45 m (kılavuz tablosu), muylu kaide ekseninin 0,60 m arkasında (tahmin), namlu ekseni muylunun 0,04 m
# üstünde, fren önü muylunun 4,25 m önünde (namlu 4,68 m; tablo 4,693). Parçalar: base, yaw, pitch, recoil; la/lb denge kolonları.
# Yüzeyler: boyalı her şey PAINT (somun ve cıvatalar da), dişliler ve mekanizma STEEL, kayan yüzler, kriko vidaları ve çubuklar
# BRIGHT, kovanlar BRASS, bölmeli halkalar bronz (BRASS sınıfında LIMB rengi), fren içi koyu.
import random
from toplar_kit import *

BOYA = 0x4E5B33        # 4BO koruma yeşili (GAU KA yazısı 16.08.1941, TsAMO 81-12104-327; aa76 ile aynı); 52-K'ya özgü belge yok
PRIMER = 0x6A3A2A      # demir oksitli kırmızı-kahve astar
WEAR = 1.0
DUST = 0x8E836C        # bozkır balçığının gri-kahve tozu (aa57, aa61k, aa76 ile aynı)
MUD = 0x4A3F31
PITCH = (0.0, 1.41, -0.60)
BY = 0.04                           # namlu ekseni muylunun üstünde (ateş hattı 1,45 m)
TIP = (0.0, BY, 4.25)               # fren ön yüzü, namlu ekseninde
ELEV = (-3.0, 82.0)                 # kılavuz tablosu, Traube 1946
RECOIL = (1.05, 0.65)               # 950–1150 mm (0°), 600–700 mm (82°): aralıkların ortası (kılavuz tablosu, ru.wiki)
BEVEL = 0.009
SOOT = 0.75
LOD_TRIS = (17000, 3200)
D = 0x2E3133           # koyu çelik (mekanizma)
PROJ = 0x5E6264        # mermi gövdesi: gri (aa76 ile aynı)
FUZE = 0x2A2B2C        # tapa başı: siyah
CASE = BRASS_C
LIMB = 0x8E7448        # bölmeli halkalar (bronz)
INKC = 0x1E1C18        # kazınmış çizgi
DARK = 0x151617        # fren odasının içi (is)
TY, TZ = PITCH[1], PITCH[2]
rnd = random.Random(8552)

SEAT_R = (-0.66, 0.80, -0.30)       # 1 numara (dönüş nişancısı)
SEAT_L = (0.64, 0.80, -0.32)        # 4 numara (yükseliş nişancısı)
FX, FY0, BEAM_TOP, FY1 = 0.15, 0.04, 0.205, 0.215   # boyuna kirişin yarı eni, altı, üstü, flanşın üstü
CBX, CBZ = 0.50, 0.42               # orta kutu
DECK0, DECK1 = 0.215, 0.221         # ayak saclarının altı, üstü
DR0, DR1 = 0.47, 0.84               # ayak saclarının iç ve dış yayı
EZ0, EZ1, ETOP = 1.75, 2.32, 0.42   # uç dökümleri (z) ve kapaklarının üstü
AY, AZ = 0.31, 1.91                 # dingil boruları (ateş duruşu)
ARM = math.radians(106.0)           # dingillerin dönüşü (yürüyüşten ateşe; tekerler 2 cm kalkar)
CA, SA_ = math.cos(ARM), math.sin(ARM)
SPIN = (-0.30, 0.069)               # yürüyüşte teker milinin boruya göre yeri (dy, dz; yerden açıklık 0,40 m)
COLX, COLTOP, COLBOT = 0.655, 0.03, -0.37   # yay kolonu (x), başı ve dibi (yürüyüşte boruya göre dy)
WX, WR, WW = 0.90, 0.44, 0.18       # teker ekseni (iz 1,80 m), yarıçap (ZIS-5, 34×7), en
JZ, OX, FOOT = 2.25, 2.145, 0.235   # uç krikoları (z), yan kriko ekseni (x), kriko tablası yarıçapı (ateşte en 4,75 m)
TT0, TT1, TT_R = 0.765, 0.82, 0.40  # döner tabla
EQX = 0.125                         # denge kolonları (|x|)
EQA = (0.42, -0.50)                 # alt pim (y, z): dilin altındaki çatallarda
EQB = (1.15, -0.38)                 # üst pim (y, z): beşikte, dinlenme duruşunda (muyluya göre dy -0,26, dz 0,22)
# Namlu freni (ref 11 ve Aberdeen fotoğrafları): yarıklı bölge, her yanda altı yarık, köprüler üstte ve altta
BRK_R0, BRK_R1 = 0.050, 0.080
BRK_Z0, BRK_Z1 = 3.844, 4.144
BRK_ZC = (3.854, 3.910, 3.966, 4.022, 4.078, 4.134)
BRK_W = 0.020
BRK_HALF = math.radians(50.0)
UP, DOWN = (0, 1, 0), (0, -1, 0)


# Boyalı yapıdaki somun ve cıvatalar topla birlikte boyalıdır (kitin varsayılanı çelik). Somun, perçin ve gres nipeli kitinkinden
# hafif (somun 30 üçgen, pullu 60): bütçe ancak böyle tutuyor (aa61k).
def hexnut(g, c, normal, s, h=None, col=None, cls=PAINT, washer=True, lvl=2):
    """Altıgen somun ya da cıvata başı: c yüzeyde, normal dışa; altı yüzeye oturur, üst kenarı pahlı."""
    h = h or s * 0.55
    r = s / math.sqrt(3)
    b = 0.0
    if washer:
        lathe(g, c, normal, [(s * 0.82, 0.0), (s * 0.82, h * 0.24), (0.0, h * 0.24)], col, cls, n=10, lvl=lvl)
        b = h * 0.24
    lathe(g, c, normal, [(r, b), (r, b + h * 0.78), (r * 0.80, b + h), (0.0, b + h)], col, cls, n=6, lvl=lvl)


def bolt_ring(g, c, axis, R, n, s, col=None, cls=PAINT, a0=0.0, lvl=2, washer=False):
    M = Tr(*c) @ frame(axis)
    nrm = M.to_3x3() @ Vector((0, 0, 1))
    for k in range(n):
        a = a0 + 2 * math.pi * k / n
        hexnut(g, M @ Vector((R * math.cos(a), R * math.sin(a), 0)), nrm, s, col=col, cls=cls, washer=washer, lvl=lvl)


def bolt_line(g, p0, p1, n, normal, s, col=None, cls=PAINT, lvl=2):
    p0, p1 = Vector(p0), Vector(p1)
    for k in range(n):
        hexnut(g, p0.lerp(p1, k / max(1, n - 1)), normal, s, col=col, cls=cls, washer=False, lvl=lvl)


def rivet(g, c, normal, r, col=None, cls=PAINT, lvl=2):
    """Yuvarlak başlı perçin (alçak kubbe, 30 üçgen)."""
    lathe(g, c, normal, [(r, 0.0), (r * 0.86, r * 0.36), (r * 0.46, r * 0.60), (0.0, r * 0.66)], col, cls, n=6, lvl=lvl)


def rivet_line(g, p0, p1, n, normal, r, col=None, cls=PAINT, lvl=2, ends=True):
    p0, p1 = Vector(p0), Vector(p1)
    for k in range(n):
        t = (k + (0 if ends else 0.5)) / max(1, (n - 1) if ends else n)
        rivet(g, p0.lerp(p1, t), normal, r, col, cls, lvl)


def grease(g, c, normal, s=0.008, lvl=2):
    """Gres nipeli (pirinç): altıgen gövde, boyun, yuvarlak baş; tek döner yüzey."""
    lathe(g, c, normal, [(s * 0.6, 0.0), (s * 0.6, s * 0.8), (s * 0.3, s * 0.8), (s * 0.3, s * 1.15), (s * 0.42, s * 1.3), (s * 0.30, s * 1.75),
                         (0.0, s * 1.9)], BRASS_C, BRASS, n=6, lvl=lvl)


class Split:
    """Kitin parçasını keskin kenarlarından kopuk parçalar olarak ekler (ince levhalar orta ve uzak görünüşte çökmesin; aa57).
    Eşik 60°: 45°'lik tek dilimli pah yüzüne bağlı kalır (UV adası az), 90°'lik kenarlar kesilir. Kalkan levhaları bu yüzden
    pahsız: pahlıyken 60°'de hiçbir kenarı kesilmiyor, uzak görünüşte buruşuyordu; eşiği 40°'ye indirmek ise her pahı ayrı şerit
    adası yapıp UV doluluğunu %30,7'den %29,3'e düşürdü (LOD denemeleri lod1, lod2). Yakın görünüş aynı: 38°'den keskin kenarlar
    zaten keskin."""

    def __init__(self, g, deg=60.0):
        self._g, self._c = g, math.cos(math.radians(deg))

    def __getattr__(self, name):
        return getattr(self._g, name)

    def put(self, bm, *a, **k):
        bm.normal_update()
        cut = [e for e in bm.edges if len(e.link_faces) == 2 and e.link_faces[0].normal.dot(e.link_faces[1].normal) < self._c]
        if cut:
            bmesh.ops.split_edges(bm, edges=cut)
        self._g.put(bm, *a, **k)


class Drop:
    """Kitin biçimini kurar, verilen yönlere bakan düz yüzlerini atarak ekler (aa76): bir levhanın altında kalan gizli yüz AO'da
    kara pişer, seyreltme levhayı çökertince açığa çıkıyordu."""

    def __init__(self, g, *dirs):
        self._g, self._dirs = g, [Vector(d) for d in dirs]

    def __getattr__(self, name):
        return getattr(self._g, name)

    def put(self, bm, *a, **k):
        bm.normal_update()
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if any(f.normal.dot(d) > 0.95 for d in self._dirs)], context='FACES')
        self._g.put(bm, *a, **k)


def tag1(g, c, normal, up, w, h, rivets=True):
    """Künye levhası düzey 1'de, perçinleri düzey 2'de (aa57). Yalnız asıl Gun ile çağrılır (g._lvl doğrudan değişir)."""
    old = g._lvl
    g._lvl = min(old, 1)
    try:
        tag(g, c, normal, up, w, h, rivets=False, lvl=1)
    finally:
        g._lvl = old
    if rivets:
        with g.at(basis(c, normal, up)):
            for sx in (-1, 1):
                for sy in (-1, 1):
                    rivet(g, (sx * (w / 2 - 0.008), sy * (h / 2 - 0.008), 0.003), (0, 0, 1), 0.0035, 0xA8AAA6, BRIGHT, lvl=2)


def lerp(a, b, t):
    return a + (b - a) * t


def arc(cx, cy, r, a0, a1, n):
    """Yay noktaları (derece; a0'dan a1'e)."""
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * k / n)), cy + r * math.sin(math.radians(a0 + (a1 - a0) * k / n))) for k in range(n + 1)]


def at_phi(R, ph):
    """Muylu ekseni çevresinde açı (derece; 0 arka, 90 üst, 180 ön, 270 alt) → (z, y) göreli (aa76)."""
    p = math.radians(ph)
    return (-R * math.cos(p), R * math.sin(p))


def cradle_at(dy, dz, th):
    """Beşik noktası (muyluya göre dy, dz) th derece yükselişte: dünya (y, z)."""
    a = math.radians(th)
    return TY + dy * math.cos(a) + dz * math.sin(a), TZ - dy * math.sin(a) + dz * math.cos(a)


def turned(dy, dz):
    """Dingil borusuna göre yürüyüş duruşundaki nokta (dy, dz) dingil ARM kadar döndürülünce: (dy', dz')."""
    return dy * CA + dz * SA_, -dy * SA_ + dz * CA


def bar(g, p, q, w, d, col=None, cls=PAINT, bev=0.006, lvl=None):
    """p'den q'ya dikdörtgen kesitli kol: w yerel x (kitin frame'i), d öbür yan."""
    M, L = look(p, q)
    with g.at(M):
        box(g, (0, 0, L / 2), (w, d, L), col, cls, bev=bev, lvl=lvl)


def tube_segs(g, pts, r, col=None, cls=STEEL, n=8, lvl=None, caps=True):
    """Kıvrık boru düz parçalar hâlinde (aa57)."""
    P = [Vector(p) for p in pts]
    P = [p for i, p in enumerate(P) if i == 0 or (p - P[i - 1]).length > 1e-5]
    m = len(P) - 1
    u = None
    tp = None
    for i in range(m):
        a, b = P[i], P[i + 1]
        t = (b - a).normalized()
        u = t.orthogonal().normalized() if u is None else (tp.rotation_difference(t) @ u)
        tp = t
        ea = r * math.tan(min((a - P[i - 1]).angle(b - a), 2.6) / 2) + 0.0015 if i > 0 else 0.0
        eb = r * math.tan(min((b - a).angle(P[i + 2] - b), 2.6) / 2) + 0.0015 if i < m - 1 else 0.0
        bm = bmesh.new()
        uu = (u - t * u.dot(t)).normalized()
        w = t.cross(uu)
        A, B = [[bm.verts.new(q + r * (math.cos(2 * math.pi * k / n) * uu + math.sin(2 * math.pi * k / n) * w)) for k in range(n)]
                for q in (a - t * ea, b + t * eb)]
        for k in range(n):
            k2 = (k + 1) % n
            bm.faces.new((A[k], A[k2], B[k2], B[k]))
        if caps and (i == 0 or i == m - 1):
            bm.faces.new(A)
            bm.faces.new(B[::-1])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        g.put(bm, col, cls, None, lvl=lvl)


def band(g, pts, y0, y1, col=None, cls=PAINT, lvl=None):
    """Tek yüzlü dik etek: (x, z) çizgisi boyunca y0..y1, yüzler dışa bakar (aa76)."""
    bm = bmesh.new()
    lo = [bm.verts.new((p[0], y0, p[1])) for p in pts]
    hi = [bm.verts.new((p[0], y1, p[1])) for p in pts]
    n = len(pts)
    for i in range(n):
        j = (i + 1) % n
        f = bm.faces.new((lo[i], lo[j], hi[j], hi[i]))
        f.normal_update()
        c = f.calc_center_median()
        if f.normal.x * c.x + f.normal.z * c.z < 0:
            f.normal_flip()
    g.put(bm, col, cls, lvl=lvl)


def open_box(g, x0, x1, y0, y1, z0, z1, t, col=None, cls=PAINT, pat=None, lvl=None):
    """Üstü açık ince duvarlı kutu: dış kabuk ile iç astar iki ayrı ada (aa76; seyreltmede birleşip ters dönmesin)."""
    X0, X1, Z0, Z1, yb = x0 + t, x1 - t, z0 + t, z1 - t, y0 + t

    def shell_(quads):
        bm = bmesh.new()
        for ps, out in quads:
            f = bm.faces.new([bm.verts.new(p) for p in ps])
            f.normal_update()
            if f.normal.dot(Vector(out)) < 0:
                f.normal_flip()
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
        g.put(bm, col, cls, pat, lvl=lvl)

    def sides(a0, a1, b0, b1, ya, yb_, s):
        return [([(a0, ya, b0), (a1, ya, b0), (a1, ya, b1), (a0, ya, b1)], (0, -s, 0)),
                ([(a0, ya, b0), (a0, yb_, b0), (a0, yb_, b1), (a0, ya, b1)], (-s, 0, 0)),
                ([(a1, ya, b0), (a1, yb_, b0), (a1, yb_, b1), (a1, ya, b1)], (s, 0, 0)),
                ([(a0, ya, b0), (a1, ya, b0), (a1, yb_, b0), (a0, yb_, b0)], (0, 0, -s)),
                ([(a0, ya, b1), (a1, ya, b1), (a1, yb_, b1), (a0, yb_, b1)], (0, 0, s))]

    rim = [([(p[0], y1, p[1]) for p in ps], (0, 1, 0)) for ps in (
        ((x0, z0), (x1, z0), (X1, Z0), (X0, Z0)), ((x1, z0), (x1, z1), (X1, Z1), (X1, Z0)),
        ((x1, z1), (x0, z1), (X0, Z1), (X1, Z1)), ((x0, z1), (x0, z0), (X0, Z0), (X0, Z1)))]
    shell_(sides(x0, x1, z0, z1, y0, y1, 1) + rim)
    shell_(sides(X0, X1, Z0, Z1, yb, y1, -1))


def handwheel_disc(g, c, axis, R, holes=5, col=None, lvl=None):
    """Oval delikli disk el çarkı (aa76): kalın jant, delikli gövde, göbek, döner tutamak."""
    rim = max(0.006, R * 0.11)
    with g.lvl(lvl or 0):
        with g.at(Tr(*c) @ frame(axis)):
            torus(g, (0, 0, 0), 'z', R - rim, rim, col, PAINT, n=32, m=8, pat=P_KNURL)
            outer = circle(0, 0, R - rim * 0.8, n=32)
            hs = []
            for k in range(holes):
                a = 2 * math.pi * k / holes
                cxh, cyh = (R * 0.52) * math.cos(a), (R * 0.52) * math.sin(a)
                ra, rt = R * 0.15, R * 0.10
                hs.append([(cxh + ra * math.cos(t) * math.cos(a) - rt * math.sin(t) * math.sin(a),
                            cyh + ra * math.cos(t) * math.sin(a) + rt * math.sin(t) * math.cos(a)) for t in
                           [2 * math.pi * j / 12 for j in range(12)]])
            plate(g, outer, hs, -0.005, 0.005, 'xy', col, PAINT, bev=0.002)
            cyl(g, (0, 0, 0.0), R * 0.2, 0.04, 'z', col, PAINT, n=14, bev=0.004)
            cyl(g, (0, 0, 0.026), R * 0.11, 0.016, 'z', STEEL_C, STEEL, n=10)
            hp = ((R - rim) * math.cos(0.5), (R - rim) * math.sin(0.5), 0.0)
            cylp(g, hp, (hp[0], hp[1], 0.03), 0.006, STEEL_C, STEEL, n=8)
            cylp(g, (hp[0], hp[1], 0.028), (hp[0], hp[1], 0.028 + R * 0.6), 0.012, BLACK_C, BLACK, n=10, r2=0.010)


def _ax(axis):
    return AXIS[axis] if isinstance(axis, str) else frame(axis)


def lathe_w(g, c, axis, prof, col=None, cls=PAINT, n=24, lvl=None, pat=None, a0=0.0, a1=None, M=None):
    """Sarımı açık döner yüzey: kitin lathe'i normalleri kendisi düzeltir, kapalı olmayan iç yüzlerde ters çevirebiliyordu (fren
    odası). Profil katı solda kalacak yönde yürünür; yüz normali yürüme yönünün sağına (dışa) bakar. Yarıçapı 0 olan uç kutup."""
    bm = bmesh.new()
    full = a1 is None
    a1_ = 2 * math.pi if full else a1
    cnt = n if full else n + 1
    rings = []
    for (r, t) in prof:
        if r < 1e-7:
            rings.append([bm.verts.new((0.0, 0.0, t))])
        else:
            rings.append([bm.verts.new((r * math.cos(a0 + (a1_ - a0) * k / n), r * math.sin(a0 + (a1_ - a0) * k / n), t)) for k in range(cnt)])
    for i in range(len(prof) - 1):
        A, B = rings[i], rings[i + 1]
        if len(A) == 1 and len(B) == 1:
            continue
        for k in range(n):
            k1 = (k + 1) % cnt if full else k + 1
            if len(A) == 1:
                bm.faces.new((A[0], B[k1], B[k]))
            elif len(B) == 1:
                bm.faces.new((A[k], A[k1], B[0]))
            else:
                bm.faces.new((A[k], A[k1], B[k1], B[k]))
    bmesh.ops.transform(bm, matrix=Tr(*c) @ (M or ID) @ _ax(axis), verts=bm.verts)
    g.put(bm, col, cls, pat, None, lvl)


def quads(g, faces, col=None, cls=PAINT, lvl=None):
    """Açık sarımlı yüzler (her biri köşe listesi): sarım verildiği gibi kalır."""
    bm = bmesh.new()
    for f in faces:
        bm.faces.new([bm.verts.new(p) for p in f])
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-7)
    g.put(bm, col, cls, None, None, lvl)


def spirit_level(g, c, yaw_):
    """Su terazisi (aa76): boyalı yuva, pirinç uçlar, yeşilimsi cam."""
    with g.at(Tr(*c) @ Ry(yaw_)), g.lvl(1):
        box(g, (0, 0.007, 0), (0.07, 0.014, 0.022), None, PAINT, bev=0.003)
        for e in (-1, 1):
            cylp(g, (e * 0.035, 0.008, 0), (e * 0.041, 0.008, 0), 0.006, BRASS_C, BRASS, n=8)
        box(g, (0, 0.0145, 0), (0.046, 0.002, 0.010), 0x6E9A6A, GLASS)


_TRI = []


def counted(g, fn, *a):
    """Alt kurulumun üçgen sayısını not eder (bütçe dökümü)."""
    t0 = g.tris()
    fn(g, *a)
    lab = str(a[0]) if a and isinstance(a[0], (int, float)) else ''
    _TRI.append((fn.__name__ + lab, g.tris() - t0))


def build(g):
    base(g)
    yaw(g)
    pitch(g)
    recoil(g)
    equilibrators(g)
    print('DOKUM ' + ' '.join(f'{n}={t}' for n, t in sorted(_TRI, key=lambda x: -x[1])))


# ================================================================ araba (base)
def beam(g):
    """Boyuna kutu kiriş (orta kutudan uç dökümlerine): gövdenin üstü, uçları ve altı gizli (Drop); üst flanş düzey 0, alt flanş ve
    berkitmeler düzey 1, flanştaki perçinler düzey 2."""
    for zs in (-1, 1):
        z0, z1 = sorted((zs * CBZ, zs * 1.77))
        boxr(Split(Drop(g, UP, DOWN, (0, 0, 1), (0, 0, -1))), -FX, FX, FY0, BEAM_TOP, z0, z1, bev=0.006)
        za, zb = sorted((zs * CBZ, zs * EZ0))
        boxr(Drop(g, DOWN), -FX - 0.015, FX + 0.015, BEAM_TOP, FY1, za, zb, bev=0.003)
        with g.lvl(1):
            boxr(Drop(g, UP), -FX - 0.015, FX + 0.015, FY0 - 0.010, FY0, za, zb, bev=0.003)
            for zz in (0.70, 1.00, 1.30, 1.60):
                for s in (-1, 1):
                    xa, xb = sorted((s * FX, s * (FX + 0.013)))
                    boxr(g, xa, xb, FY0, BEAM_TOP, zs * zz - 0.005, zs * zz + 0.005)
        with g.lvl(2):
            for s in (-1, 1):
                rivet_line(g, (s * 0.157, FY1, zs * 0.90), (s * 0.157, FY1, zs * 1.70), 9, UP, 0.006)


def centre_box(g):
    """Orta kutu: dört yan duvar (üstü kaidenin flanşı ve ayak sacları), köşe köşebentleri, cıvatalar."""
    band(g, [(-CBX, -CBZ), (CBX, -CBZ), (CBX, CBZ), (-CBX, CBZ)], FY0, DECK0)
    for s in (-1, 1):
        xa, xb = sorted((s * 0.44, s * 0.505))
        boxr(Drop(g, DOWN), xa, xb, DECK0, DECK1, -0.075, 0.075, bev=0.002)
    with g.lvl(1):
        for sx in (-1, 1):
            for sz in (-1, 1):
                xa, xb = sorted((sx * CBX, sx * (CBX + 0.008)))
                za, zb = sorted((sz * (CBZ - 0.07), sz * CBZ))
                boxr(g, xa, xb, FY0 + 0.01, DECK0 - 0.004, za, zb)
                xa, xb = sorted((sx * (CBX - 0.07), sx * CBX))
                za, zb = sorted((sz * CBZ, sz * (CBZ + 0.008)))
                boxr(g, xa, xb, FY0 + 0.01, DECK0 - 0.004, za, zb)
    with g.lvl(2):
        for sx in (-1, 1):
            for sz in (-1, 1):
                bolt_line(g, (sx * (CBX + 0.008), 0.08, sz * (CBZ - 0.035)), (sx * (CBX + 0.008), 0.17, sz * (CBZ - 0.035)), 3, (sx, 0, 0), 0.016)
                bolt_line(g, (sx * (CBX - 0.035), 0.08, sz * (CBZ + 0.008)), (sx * (CBX - 0.035), 0.17, sz * (CBZ + 0.008)), 3, (0, 0, sz), 0.016)


def deck_poly():
    """Çeyrek ayak sacı (x, z): iç yay kaidenin flanşında, kenarları kirişin ve yan kolun üstünde, dış yay R 0,84 (tahmin)."""
    a0, a1 = math.asin(0.075 / DR0), math.acos(0.152 / DR0)
    b0, b1 = math.acos(0.152 / DR1), math.asin(0.075 / DR1)
    pts = [(DR0 * math.cos(lerp(a0, a1, k / 10)), DR0 * math.sin(lerp(a0, a1, k / 10))) for k in range(11)]
    pts += [(DR1 * math.cos(lerp(b0, b1, k / 18)), DR1 * math.sin(lerp(b0, b1, k / 18))) for k in range(19)]
    return pts


DECK_POLY = deck_poly()


def decks(g):
    """Dört delikli çeyrek ayak sacı (delikler dokuda), kiriş kenarındaki menteşeler, düz kaldırma kulpları."""
    for sx in (-1, 1):
        for sz in (-1, 1):
            poly = [(sx * x, sz * z) for (x, z) in DECK_POLY]
            if sx * sz < 0:
                poly = poly[::-1]
            plate(Drop(g, DOWN), poly, [], DECK0, DECK1, 'xz', bev=0.003)
            with g.lvl(1):
                for zz in (0.53, 0.74):
                    hinge(g, (sx * 0.152, DECK1 + 0.002, sz * zz), (0, 0, 1), 0.008, 0.08, knuckles=3)
                a = math.radians(45.0)
                cx_, cz_ = sx * 0.765 * math.cos(a), sz * 0.765 * math.sin(a)
                tx, tz = -sx * math.sin(a), sz * math.cos(a)
                pts = [(cx_ - 0.045 * tx, DECK1, cz_ - 0.045 * tz), (cx_ - 0.045 * tx, DECK1 + 0.006, cz_ - 0.045 * tz),
                       (cx_ + 0.045 * tx, DECK1 + 0.006, cz_ + 0.045 * tz), (cx_ + 0.045 * tx, DECK1, cz_ + 0.045 * tz)]
                tube_segs(g, pts, 0.006, None, PAINT, n=6)


def end_castings(g):
    """Uç dökümleri: alt kenarı yukarı kalkık gövde, üstte kapak (kriko kovanı içinden geçer) ve su terazisi, dingil yatakları; -z ucunda çeki
    okunun kulakları, +z ucunda yürüyüş kilidi çerçevesinin kulakları."""
    for zs in (-1, 1):
        prof = [(zs * z, y) for (z, y) in [(EZ0, FY0), (2.12, FY0), (EZ1, 0.14), (EZ1, 0.38), (EZ0, 0.38)]]
        prism(Split(Drop(g, UP)), prof, -0.17, 0.17, 'zy', bev=0.012)
        z0, z1 = sorted((zs * EZ0, zs * EZ1))
        boxr(Split(g), -0.26, 0.26, 0.38, ETOP, z0, z1, bev=0.01)
        # Su terazisi kapağın üstünde, uç krikosunun 0,22 m içinde, kiriş boyunca (ru.wiki; yeri tahmin)
        spirit_level(g, (0.0, ETOP - 0.0005, zs * 2.03), math.pi / 2)
        for s in (-1, 1):
            cyl(g, (s * 0.21, AY, zs * AZ), 0.085, 0.08, 'x', n=24, bev=0.006)
            with g.lvl(1):
                cyl(g, (s * 0.253, AY, zs * AZ), 0.072, 0.006, 'x', n=24)
            with g.lvl(2):
                bolt_ring(g, (s * 0.256, AY, zs * AZ), (s, 0, 0), 0.058, 6, 0.016, a0=0.3)
                grease(g, (s * 0.21, AY + 0.085, zs * AZ), UP)
                for zz in ((1.80, 1.957, 2.113, 2.27) if zs < 0 else (1.80, 2.06, 2.27)):
                    hexnut(g, (s * 0.215, ETOP, zs * zz), UP, 0.02, washer=False)
        if zs < 0:
            poly = [(-2.31, 0.24)] + arc(-2.42, 0.30, 0.05, -90, -270, 8) + [(-2.31, 0.36)]
            for s in (-1, 1):
                xa, xb = sorted((s * 0.048, s * 0.064))
                plate(g, poly, [circle(-2.42, 0.30, 0.017, 12)], xa, xb, 'zy', bev=0.003)
            cylp(g, (-0.072, 0.30, -2.42), (0.072, 0.30, -2.42), 0.016, STEEL_C, STEEL, n=12)
        else:
            poly = [(1.86, ETOP), (2.00, ETOP)] + arc(1.93, 0.45, 0.035, 0, 180, 8)
            for s in (-1, 1):
                xa, xb = sorted((s * 0.235, s * 0.255))
                plate(g, poly, [circle(1.93, 0.45, 0.016, 12)], xa, xb, 'zy', bev=0.003)
            cylp(g, (-0.27, 0.45, 1.93), (0.27, 0.45, 1.93), 0.015, STEEL_C, STEEL, n=12)


# Dingil çerçevesinde dünyanın yukarısı ve dingilin ucuna doğru yön (M = Tr @ Sc(1, 1, zs) @ Rx(-ARM))
UPL = (0.0, CA, SA_)


def spring85(g, p0, p1, R, wire, turns):
    """Helezon yay p0→p1 (kitin spring'i gibi): tel 10 kenarlı, tur başına 12 adım. Komşu yüzler 36° ve 30° (SHARP 38°'den
    yumuşak) olduğundan köşeler bölünmez; kitin 8 kenarlı teli (45°) her köşeyi ikiye bölüyor, 'base' ağını 16 bitlik köşe
    sınırının üstüne taşıyordu."""
    M, L = look(p0, p1)
    steps = int(round(turns * 12))
    pts = []
    for k in range(steps + 1):
        t = k / steps
        a = 2 * math.pi * turns * t
        pts.append(M @ Vector((R * math.cos(a), R * math.sin(a), L * t)))
    tube(g, pts, wire, STEEL_C, STEEL, n=10)


def axle(g, zs):
    """Döndürülmüş dingil: yataklardaki boru, uçlarda göbek ve krank kolu, yaylı kolon (baş, kayan kovan, yay, dip), teker mili.
    Yürüyüş duruşunda kurulup ARM kadar döndürülür (tekerler kalkar). -z dingilinde yön kolu, +z'de fren çubuğu."""
    M = Tr(0, AY, zs * AZ) @ Sc(1, 1, zs) @ Rx(-ARM)
    sy, sz = SPIN
    with g.at(M):
        for s in (-1, 1):
            xa, xb = sorted((s * 0.60, s * 0.70))
            cylp(g, (s * 0.235, 0, 0), (s * 0.56, 0, 0), 0.058, n=20, caps=False)
            cyl(g, (s * 0.60, 0, 0), 0.08, 0.08, 'x', n=22, bev=0.006)
            with g.lvl(1):
                for a in (0.6, 2.4):
                    cylp(g, (s * 0.60, 0.07 * math.cos(a), 0.07 * math.sin(a)), (s * 0.60, 0.102 * math.cos(a), 0.102 * math.sin(a)), 0.017, n=10)
            boxr(g, xa, xb, 0.01, 0.05, sz - 0.04, sz + 0.04, bev=0.006)
            xa2, xb2 = sorted((s * 0.57, s * 0.70))
            boxr(g, xa2, xb2, COLBOT - 0.015, COLBOT + 0.015, sz - 0.04, sz + 0.04, bev=0.006)
            bar(g, (s * 0.585, -0.05, -0.01), (s * 0.585, COLBOT + 0.012, sz - 0.01), 0.032, 0.044)
            cylp(g, (s * COLX, sy - 0.055, sz), (s * COLX, sy + 0.05, sz), 0.042, n=16)
            cylp(g, (s * 0.69, sy, sz), (s * 0.80, sy, sz), 0.046, n=16)
            cylp(g, (s * 0.80, sy, sz), (s * 0.86, sy, sz), 0.035, D, STEEL, n=14)
            with g.lvl(1):
                cylp(g, (s * COLX, COLTOP, sz), (s * COLX, COLBOT, sz), 0.019, BRIGHT_C, BRIGHT, n=10)
                spring85(g, (s * COLX, 0.005, sz), (s * COLX, sy + 0.055, sz), 0.036, 0.0075, 5)
                for yy in (0.008, sy + 0.052):
                    cyl(g, (s * COLX, yy, sz), 0.041, 0.006, 'y', D, STEEL, n=14)
                if zs < 0:
                    bar(g, (s * COLX, sy - 0.02, sz + 0.03), (s * (COLX - 0.03), sy - 0.02, sz + 0.17), 0.022, 0.016)
                    sphere(g, (s * (COLX - 0.03), sy - 0.02, sz + 0.175), 0.014, D, STEEL, n=8, m=4)
            with g.lvl(2):
                grease(g, (s * 0.60, 0.08 * CA, 0.08 * SA_), UPL)
                hexnut(g, (s * 0.70, COLTOP + 0.0, sz), (s, 0, 0), 0.03, washer=False)
            g.oil.append((tuple(g.world((s * COLX, sy, sz))), 0.07))


def wheel85(g, c, s, brake=False):
    """ZIS-5 tekeri (34×7): pres disk, altı somun, tırtıllı lastik; mili x'te, s dış yüzün yönü. Arka (+z) tekerlerde iç yüzde
    fren kampanası ve kolu."""
    c = Vector(c)
    wc = (c.x, c.y, c.z, WR)
    prof = [(0.262, -0.080), (0.34, -0.090), (0.40, -0.086), (0.432, -0.065), (WR, -0.035), (WR, 0.035), (0.432, 0.065),
            (0.40, 0.086), (0.34, 0.090), (0.262, 0.080)]
    lathe(g, c, 'x', prof, RUBBER_C, RUBBER, n=36, pat=P_TYRE, wc=wc)
    with g.at(Tr(*c) @ Sc(s, 1, 1)):
        lathe(g, (0, 0, 0), 'x', [(0.272, -0.077), (0.262, -0.081), (0.247, -0.064), (0.243, -0.03), (0.243, 0.03), (0.247, 0.064),
                                   (0.262, 0.081), (0.272, 0.077)], n=32)
        lathe(Split(g), (0, 0, 0), 'x', [(0.245, -0.010), (0.205, 0.004), (0.160, 0.032), (0.105, 0.046), (0.088, 0.050),
                                          (0.088, 0.040), (0.105, 0.036), (0.160, 0.022), (0.205, -0.006), (0.245, -0.020)],
              n=24, closed=True)
        cyl(g, (0.072, 0, 0), 0.066, 0.06, 'x', n=20)
        lathe(g, (0, 0, 0), 'x', [(0.048, 0.10), (0.046, 0.118), (0.032, 0.130), (0.0, 0.134)], n=16)
        with g.lvl(1):
            if brake:
                cyl(g, (-0.125, 0, 0), 0.20, 0.07, 'x', n=28)
                cyl(g, (-0.163, 0, 0), 0.205, 0.008, 'x', n=28)
                box(g, (-0.172, 0.17, 0.0), (0.02, 0.06, 0.04), D, STEEL)
            else:
                cyl(g, (-0.06, 0, 0), 0.12, 0.06, 'x', n=22)
        with g.lvl(2):
            for k in range(6):
                a = 2 * math.pi * k / 6
                hexnut(g, (0.0447, 0.11 * math.sin(a), 0.11 * math.cos(a)), (1, 0, 0), 0.022, washer=False)
            cylp(g, (0.02, 0.20, 0.03), (0.045, 0.205, 0.03), 0.004, BRIGHT_C, BRIGHT, n=6)


def jack85(g, x, z, y0, y1, ang=0.0, stake=True):
    """Vidalı kriko: çanaklı ayak tablası (beş delikli, mafsallı), dişli mil, kovan (y0..y1), üstte T kol; bir delikte kazık."""
    f = FOOT
    lathe(g, (x, 0, z), 'y', [(0.0, 0.0), (f, 0.0), (f, 0.012), (f * 0.96, 0.020), (f * 0.55, 0.036), (0.052, 0.050), (0.042, 0.076),
                              (0.0, 0.076)], n=28)
    beta = math.atan2(0.016, f * 0.41)
    rh = f * 0.70
    ys = 0.036 - (rh - f * 0.55) * math.tan(beta)
    with g.lvl(1):
        for k in range(5):
            a = 2 * math.pi * (k + 0.5) / 5 + 0.3
            nv = Vector((math.cos(a) * math.sin(beta), math.cos(beta), math.sin(a) * math.sin(beta)))
            p = Vector((x + rh * math.cos(a), ys, z + rh * math.sin(a))) + nv * 0.0008
            cyl(g, p, 0.024, 0.0016, nv, 0x1C1A17, BLACK, n=10)
            if stake and k == 0:
                cylp(g, p - nv * 0.06, p + nv * 0.10, 0.016, STEEL_C, STEEL, n=8)
                cyl(g, p + nv * 0.11, 0.024, 0.02, nv, STEEL_C, STEEL, n=10, bev=0.003)
        sphere(g, (x, 0.092, z), 0.034, D, STEEL, n=12, m=6)
    cylp(g, (x, 0.092, z), (x, y0 + 0.05, z), 0.028, BRIGHT_C, BRIGHT, n=12, pat=P_THREAD)
    cylp(g, (x, y0, z), (x, y1, z), 0.055, n=18)
    cylp(g, (x, y0 - 0.012, z), (x, y0 + 0.03, z), 0.064, n=18)
    with g.at(Tr(x, y1, z) @ Ry(ang)):
        cyl(g, (0, 0.0275, 0), 0.04, 0.055, 'y', n=14)
        with g.lvl(1):
            cylp(g, (-0.15, 0.027, 0), (0.15, 0.027, 0), 0.011, D, STEEL, n=8)
            for e in (-1, 1):
                sphere(g, (e * 0.158, 0.027, 0), 0.018, BLACK_C, BLACK, n=10, m=5)
    with g.lvl(2):
        grease(g, (x + 0.055, y1 - 0.05, z), (1, 0, 0))
    g.oil.append(((x, 0.12, z), 0.06))


def outrigger(g, s):
    """Yan kol: orta kutunun yanında dikey menteşe, daralan kutu kiriş, ucunda kriko göbeği; kilit kutusu ve kolu, taşıma halkası, su terazisi."""
    x0, x1 = s * 0.53, s * OX
    P = [(x0, FY0, -0.08), (x0, FY0, 0.08), (x0, DECK0, 0.08), (x0, DECK0, -0.08),
         (x1, 0.075, -0.06), (x1, 0.075, 0.06), (x1, 0.195, 0.06), (x1, 0.195, -0.06)]
    hexa(Split(g), P, bev=0.008)
    hinge(g, (s * 0.515, 0.13, 0.10), (0, 1, 0), 0.035, 0.17, knuckles=3)
    cyl(g, (s * OX, 0.145, 0.0), 0.075, 0.17, 'y', n=20, bev=0.006)
    with g.lvl(1):
        xa, xb = sorted((s * 0.50, s * 0.58))
        boxr(g, xa, xb, 0.09, 0.17, -0.125, -0.08, bev=0.004)
        lever(g, (s * 0.54, 0.13, -0.125), (s * 0.60, 0.19, -0.16), 0.008, knob=0.014, col=None, cls=PAINT)
        for xx in (0.9, 1.3, 1.7):
            t = (xx - 0.53) / (OX - 0.53)
            yb, yt, zw = FY0 + 0.035 * t, DECK0 - 0.02 * t, 0.08 - 0.02 * t
            for e in (-1, 1):
                za, zb = sorted((e * zw, e * (zw + 0.012)))
                boxr(g, s * xx - 0.005, s * xx + 0.005, yb + 0.004, yt - 0.004, za, zb)
        t = (1.70 - 0.53) / (OX - 0.53)
        torus(g, (s * 1.70, DECK0 - 0.02 * t + 0.009, 0.0), 'y', 0.03, 0.007, D, STEEL, n=12, m=5)
        # Su terazisi kolun üstünde, krikonun 0,29 m içinde, kol boyunca (ru.wiki: dört terazi uporlarda; yeri tahmin).
        # Kolun üstü dışa doğru 2 cm alçalır; tabla 0,5–1 mm gömülü.
        spirit_level(g, (s * 1.86, 0.198, 0.0), 0.0)
    with g.lvl(2):
        for e in (-1, 1):
            bolt_line(g, (s * 0.62, DECK0 - 0.001, e * 0.045), (s * 1.10, DECK0 - 0.007, e * 0.042), 5, UP, 0.016)
        grease(g, (s * 0.515, 0.215, 0.10), UP)


def a_frame(g):
    """Yürüyüş kilidi: iki borulu A çerçeve, iki basamak, üstte beşiği tutan U yatak (deri astarlı, kayışı açık), dışa yatırılıp
    +z krikosunun göbeğine dayanmış (Traube, 4. adım)."""
    M = Tr(0, 0.45, 1.93) @ Rx(math.radians(55.1))
    with g.at(M), g.lvl(1):
        # bütün çerçeve düzey 1: ince borular uzak görünüşte havada kıymık oluyordu (yakın ve orta görünüşte aynı)
        for s in (-1, 1):
            cylp(g, (s * 0.21, 0.0, 0.0), (s * 0.075, 0.92, 0.0), 0.025, n=12)
            cyl(g, (s * 0.21, 0, 0), 0.03, 0.04, 'x', n=14)
        for d, hw in ((0.39, 0.1528), (0.68, 0.1102)):
            cylp(g, (-hw, d, 0), (hw, d, 0), 0.02, n=10)
        box(g, (0, 0.92, 0), (0.20, 0.03, 0.06), None, PAINT, bev=0.006)
        with g.lvl(1):
            lathe(g, (0, 1.025, 0), 'z', [(0.080, -0.05), (0.105, -0.05), (0.105, 0.05), (0.080, 0.05)], n=12, closed=True,
                  a0=math.pi, a1=2 * math.pi)
            lathe(g, (0, 1.025, 0), 'z', [(0.074, -0.046), (0.080, -0.046), (0.080, 0.046), (0.074, 0.046)], LEATHER_C, LEATHER, n=12,
                  closed=True, a0=math.pi, a1=2 * math.pi)
            for e in (-1, 1):
                cyl(g, (e * 0.0925, 1.03, 0), 0.016, 0.10, 'z', n=10)
            hx = -0.0925
            hinge(g, (hx, 1.04, 0), (0, 0, 1), 0.012, 0.06, knuckles=2)
            with g.at(Tr(hx, 1.025, 0) @ Rz(math.radians(115.0)) @ Tr(-hx, -1.025, 0)):
                lathe(g, (0, 1.025, 0), 'z', [(0.088, -0.03), (0.097, -0.03), (0.097, 0.03), (0.088, 0.03)], n=10, closed=True,
                      a0=0.0, a1=math.pi)
            cylp(g, (0.0925, 1.03, 0), (0.0925, 1.10, 0), 0.008, STEEL_C, STEEL, n=8)
            cylp(g, (0.07, 1.10, 0), (0.115, 1.10, 0), 0.008, STEEL_C, STEEL, n=8)


def drawbar(g):
    """Çeki oku dikine kaldırılmış (Traube, 1. adım; Aberdeen ref 02): konik boru, boyun ve halka; kökü dökümün kulaklarında."""
    P0 = Vector((0.0, 0.30, -2.42))
    u = Vector((0.0, 0.988, 0.156)).normalized()
    cylp(g, P0 + u * 0.02, P0 + u * 0.652, 0.045, r2=0.03, n=14)
    cyl(g, P0, 0.04, 0.09, 'x', n=14)
    cylp(g, P0 + u * 0.65, P0 + u * 0.69, 0.03, r2=0.024, n=12)
    with g.lvl(1):
        torus(g, P0 + u * 0.74, Vector((0.0, -u.z, u.y)), 0.07, 0.018, D, STEEL, n=20, m=8)
    with g.lvl(2):
        grease(g, P0 + Vector((0, 0.04, 0)), UP)


def levers(g):
    """İki manivela tekerlerin dışında yerde (Traube, 9. adım), kare yuvalı uçlarıyla."""
    with g.lvl(1):
        for s in (-1, 1):
            p0, p1 = Vector((s * 1.16, 0.022, 0.38)), Vector((s * 1.22, 0.022, 2.52))
            cylp(g, p0, p1, 0.022, STEEL_C, STEEL, n=10)
            M, L = look(p1, p1 + (p1 - p0).normalized())
            with g.at(M):
                box(g, (0, 0, 0.04), (0.05, 0.05, 0.08), STEEL_C, STEEL, bev=0.004)


def pedestal(g):
    """Konik kaide: orta kutuya cıvatalı flanş, kaynaklı köşebentler, üstte sabit dişli çember (dönüş sonsuz vidası buna geçer),
    bronz bölmeli halka (çizgiler dokuda), rulman; gövdede muayene kapağı."""
    lathe_w(g, (0, 0, 0), 'y', [(0.47, DECK0), (0.47, 0.243), (0.465, 0.25), (0.43, 0.25), (0.42, 0.262), (0.40, 0.30), (0.365, 0.42),
                                 (0.345, 0.55), (0.335, 0.66), (0.335, 0.6975)], n=48)
    with g.lvl(1):
        torus(g, (0, 0.256, 0), 'y', 0.428, 0.006, n=48, m=6, pat=P_WELD)
        for k in range(8):
            with g.at(Ry(math.radians(22.5 + 45 * k))):
                prism(g, [(0.42, 0.25), (0.462, 0.25), (0.385, 0.34)], -0.006, 0.006, 'zy', bev=0.002)
    with g.lvl(2):
        for k in range(20):
            a = math.radians(k * 18 + 9)
            hexnut(g, (0.4475 * math.sin(a), 0.25, 0.4475 * math.cos(a)), UP, 0.022)
    gear_ring(g, (0, 0.715, 0), 'y', 0.37, 0.035, 72, 0.012, D, STEEL, inner=0.335)
    lathe(g, (0, 0, 0), 'y', [(0.33, 0.7325), (0.355, 0.7325), (0.355, 0.758), (0.33, 0.758)], LIMB, BRASS, n=72, closed=True)
    lathe(g, (0, 0, 0), 'y', [(0.30, 0.758), (0.33, 0.758), (0.33, TT0 - 0.001), (0.30, TT0 - 0.001)], STEEL_C, STEEL, n=48, closed=True)
    with g.at(Ry(math.radians(-60.0))):
        with g.at(Tr(0, 0.48, 0.3558) @ Rx(-0.153)):
            box(Drop(g, (0, 0, -1)), (0, 0, 0.003), (0.12, 0.09, 0.006), None, PAINT, bev=0.002)
            with g.lvl(2):
                for ex in (-1, 1):
                    for ey in (-1, 1):
                        hexnut(g, (ex * 0.048, ey * 0.033, 0.006), (0, 0, 1), 0.012, washer=False)


CABLE = [(0.60, 0.13, -0.25), (0.70, 0.06, -0.30), (0.95, 0.022, -0.38), (1.5, 0.022, -0.55), (2.4, 0.022, -0.75), (3.4, 0.022, -0.9)]


def cable_socket(g):
    """PUAZO kablosunun bağlantı kutusu orta kutunun sol duvarında; kablo yerde (yeri tahmin)."""
    boxr(Drop(g, (-1, 0, 0)), CBX, 0.58, 0.07, 0.20, -0.32, -0.18, bev=0.008)
    cylp(g, (0.58, 0.13, -0.25), (0.605, 0.13, -0.25), 0.03, BLACK_C, BLACK, n=12)
    with g.lvl(1):
        tube(g, CABLE, 0.022, BLACK_C, RUBBER, n=8)
    with g.lvl(2):
        for ey in (-1, 1):
            for ez in (-1, 1):
                hexnut(g, (0.58, 0.135 + ey * 0.045, -0.25 + ez * 0.045), (1, 0, 0), 0.014, washer=False)


CR_L, CR_H, CR_W = 1.06, 0.17, 0.30
CR1 = (1.55, -1.75, 0.75)       # üst üste iki kapalı sandık (x, z, ry)
CR2 = (2.05, -1.15, 0.25)       # açık sandık, iki fişek
LID = (3.15, -1.75, 0.9)        # açık sandığın kapağı


def crate85(g, c, s, ry=0.0, floor=True):
    """Kapalı ahşap mermi sandığı (aa76): kalaslar, çelik köşeler ve kuşaklar, ip tutamaklar; gizli yüzler yok (Drop). floor:
    yerde (alt yüz atılır); üstteki sandık alttakinden taştığı için alt yüzü kalır."""
    sx, sy, sz = s
    with g.at(Tr(*c) @ Ry(ry)):
        box(Drop(g, UP, DOWN) if floor else Drop(g, UP), (0, sy / 2, 0), (sx, sy, sz), WOOD_C, WOOD, bev=0.006, pat=P_PLANK)
        box(Drop(g, DOWN), (0, sy + 0.008, 0), (sx + 0.012, 0.016, sz + 0.012), WOOD_C, WOOD, bev=0.004, pat=P_PLANK)
        with g.lvl(1):
            for x in (-1, 1):
                for z in (-1, 1):
                    box(Drop(g, UP), (x * (sx / 2 - 0.01), sy / 2, z * (sz / 2 - 0.01)), (0.028, sy * 0.98, 0.028), STEEL_C, STEEL, bev=0.003)
            for z in (-1, 1):
                for yy in (0.25, 0.78):
                    # tek yüzlü kuşak: kapalı ince levha orta görünüşte çöküp karanlık iç yüzünü gösterebiliyordu
                    box(Drop(g, (0, 0, -z)), (0, sy * yy, z * (sz / 2 + 0.003)), (sx, 0.03, 0.006), STEEL_C, STEEL)
            for x in (-1, 1):
                tube(g, [(x * (sx / 2 + 0.005), sy * 0.6, -sz * 0.18), (x * (sx / 2 + 0.03), sy * 0.52, -sz * 0.1), (x * (sx / 2 + 0.03), sy * 0.52, sz * 0.1),
                         (x * (sx / 2 + 0.005), sy * 0.6, sz * 0.18)], 0.008, ROPE_C, ROPE, n=6, lvl=2)


def ammo(g):
    """Hazır mermi: iki kapalı sandık üst üste, açık sandıkta iki 85 mm fişek (gri mermi, siyah tapa, pirinç kovan), kapağı yerde."""
    L, H, W = CR_L, CR_H, CR_W
    cx, cz, ry = CR1
    crate85(g, (cx, 0.0, cz), (L, H, W), ry)
    crate85(g, (cx + 0.02, H + 0.0165, cz - 0.03), (L, H, W), ry - 0.06, floor=False)
    ox, oz, oy = CR2
    with g.at(Tr(ox, 0.0, oz) @ Ry(oy)), g.lvl(1):
        # düzey 1: uzak görünüşte fişekler gidince sandığın karanlık içi görünüyordu
        t = 0.018
        open_box(g, -L / 2, L / 2, 0.0, H, -W / 2, W / 2, t, WOOD_C, WOOD, pat=P_PLANK)
        # Fişeklerin altındaki takozlar fişeğin o yerdeki yarıçapına göre (kovan gövdesi 0,0489, boyun 0,0450, mermi 0,0423):
        # fişek üçüne de oturur.
        yc = t + 0.030 + 0.0489
        with g.lvl(1):
            for xx, rr in ((-0.32, 0.0489), (0.0, 0.0450), (0.32, 0.0423)):
                h = yc - rr - t
                box(g, (xx, t + h / 2, 0), (0.025, h, W - 2 * t), WOOD_C, WOOD, bev=0.003)
        for zz in (-0.07, 0.07):
            shell(g, (-0.49, yc, zz), (1, 0, 0), 85.0, 0.629, 0.34, PROJ, neck=0.12, fuze_col=FUZE, n=18, lvl=1)
    lx, lz, ly = LID
    with g.at(Tr(lx, 0.0, lz) @ Ry(ly)):
        # kapak ve iki kayıt tek gövde (kesit x-y, z boyunca): kaydın altında gizli yüz yok, orta görünüşte kara şerit kalmaz
        hl, bt = L / 2 + 0.006, 0.025
        prof = [(-hl, 0.0), (hl, 0.0), (hl, 0.018)]
        for xx in (0.35, -0.35):
            prof += [(xx + bt, 0.018), (xx + bt, 0.030), (xx - bt, 0.030), (xx - bt, 0.018)]
        prof.append((-hl, 0.018))
        prism(Drop(g, DOWN), prof, -W / 2 - 0.006, W / 2 + 0.006, 'xy', WOOD_C, WOOD, bev=0.002, pat=P_PLANK, lvl=1)


def spent85(g, p, yaw_):
    """Atılmış boş kovan (85 × 629 R; ölçüler tahmin): yan yatmış, dip halkası ve ağzı yerde (eğim 0,0113 rad), ağzı açık."""
    with g.at(Tr(p[0], 0.0525, p[1]) @ Ry(yaw_) @ Rx(0.0113)):
        prof = [(0.0, 0.0), (0.0525, 0.0), (0.0525, 0.009), (0.049, 0.014), (0.0468, 0.47), (0.0455, 0.529), (0.0455, 0.629),
                (0.0437, 0.629), (0.0445, 0.50), (0.0, 0.50)]
        lathe(g, (0, 0, 0), 'z', prof, BRASS_C, BRASS, n=12)
        cyl(g, (0, 0, -0.0004), 0.012, 0.001, 'z', COPPER_C, COPPER, n=10, lvl=2)


def _seg_d(px, pz, a, b):
    vx, vz = b[0] - a[0], b[1] - a[1]
    t = max(0.0, min(1.0, ((px - a[0]) * vx + (pz - a[1]) * vz) / (vx * vx + vz * vz)))
    return math.hypot(px - a[0] - vx * t, pz - a[1] - vz * t)


def _in_rect(px, pz, c, ry, hl, hw, m):
    dx, dz = px - c[0], pz - c[1]
    u = dx * math.cos(ry) - dz * math.sin(ry)
    v = dx * math.sin(ry) + dz * math.cos(ry)
    return abs(u) < hl + m and abs(v) < hw + m


def _blocked(x, z):
    """Boş kovanın değmemesi gereken yerler: araba, kollar, tekerler, manivelalar, sandıklar, kapak, kablo."""
    if (abs(x) < 0.34 and abs(z) < 3.0) or (abs(z) < 0.32 and abs(x) < 2.42) or math.hypot(x, z) < 0.92:
        return True
    if math.hypot(abs(x) - WX, abs(z) - 2.18) < 0.56:
        return True
    if any(_seg_d(x, z, (s * 1.16, 0.38), (s * 1.22, 2.60)) < 0.10 for s in (-1, 1)):
        return True
    if (_in_rect(x, z, CR1[:2], CR1[2], 0.53, 0.15, 0.10) or _in_rect(x, z, CR2[:2], CR2[2], 0.53, 0.15, 0.10)
            or _in_rect(x, z, LID[:2], LID[2], 0.54, 0.16, 0.08)):
        return True
    return any(_seg_d(x, z, (a[0], a[2]), (b[0], b[2])) < 0.12 for a, b in zip(CABLE[:-1], CABLE[1:]))


def spent_cases(g):
    """Arkada saçılmış boş kovanlar (kama yatay atar; dağılım tohumlu)."""
    r_ = random.Random(85)
    placed, tries = [], 0
    while len(placed) < 10 and tries < 8000:
        tries += 1
        a = r_.uniform(0.55 * math.pi, 1.45 * math.pi)
        r = r_.uniform(1.0, 3.4)
        yw = r_.uniform(0, 2 * math.pi)
        px, pz = r * math.sin(a), r * math.cos(a)
        qx, qz = px + 0.629 * math.sin(yw), pz + 0.629 * math.cos(yw)
        pts = [(lerp(px, qx, t), lerp(pz, qz, t)) for t in (0.0, 0.2, 0.4, 0.6, 0.8, 1.0)]
        if any(_blocked(x, z) for x, z in pts):
            continue
        if any(min(math.hypot(x - u, z - v) for x, z in pts for u, v in q) < 0.15 for q in placed):
            continue
        with g.lvl(1):
            spent85(g, (px, pz), yw)
        placed.append(pts)


def sledge(g):
    """Kazık balyozu sağ önde yerde."""
    head = Vector((-1.75, 0.043, 1.05))
    end = Vector((-1.50, 0.018, 1.85))
    d = (end - head).normalized()
    hx = Vector((-d.z, 0.0, d.x)).normalized()
    with g.lvl(1):
        M, L = look(head - hx * 0.11, head + hx * 0.11)
        with g.at(M):
            box(g, (0, 0, 0.11), (0.085, 0.085, 0.22), STEEL_C, STEEL, bev=0.008)
        cylp(g, head + d * 0.03, end, 0.019, WOOD_C, WOOD, n=10, r2=0.017)


def base(g):
    with g.part('base'):
        counted(g, beam)
        counted(g, centre_box)
        counted(g, decks)
        counted(g, end_castings)
        counted(g, pedestal)
        for s in (-1, 1):
            counted(g, outrigger, s)
        dyw, dzw = turned(*SPIN)
        for zs in (-1, 1):
            counted(g, axle, zs)
            for s in (-1, 1):
                counted(g, wheel85, (s * WX, AY + dyw, zs * (AZ + dzw)), s, zs > 0)
        for zs in (-1, 1):
            counted(g, jack85, 0.0, zs * JZ, 0.10, 0.60, math.pi / 2 if zs > 0 else 0.0)
        for s in (-1, 1):
            counted(g, jack85, s * OX, 0.0, 0.10, 0.48, math.pi / 2)
        counted(g, a_frame)
        counted(g, drawbar)
        counted(g, levers)
        counted(g, cable_socket)
        # Arabanın künyesi: -z uç dökümünün sol (+x) düz yanında (yeri tahmin)
        tag1(g, (0.170, 0.20, -2.13), (1, 0, 0), (0, 1, 0), 0.09, 0.05)
        counted(g, ammo)
        counted(g, spent_cases)
        counted(g, sledge)


# ================================================================ dönen kısım (yaw)
def tt_outline():
    """Döner tablanın planı (x, z): önde R 0,40 yay, arkada dil; dilin iki yarığından denge kolonları geçer, ortadaki çentikten
    yüksek açıda geri tepen fren çubuğu kulağı geçer."""
    pts = [(TT_R * math.sin(math.radians(a)), TT_R * math.cos(math.radians(a))) for a in [lerp(-137.5, 137.5, k / 44) for k in range(45)]]
    pts += [(0.27, -0.54), (0.255, -0.56), (0.18, -0.56), (0.18, -0.33), (0.07, -0.33), (0.07, -0.56), (0.055, -0.56), (0.055, -0.50),
            (-0.055, -0.50), (-0.055, -0.56), (-0.07, -0.56), (-0.07, -0.33), (-0.18, -0.33), (-0.18, -0.56), (-0.255, -0.56),
            (-0.27, -0.54)]
    return pts


# Tabla somunlarının atlandığı açılar (derece, +z'den +x'e): dönüş tertibatının dudağı, kablo kutusu, sol oturak payandaları,
# kalkan payandalarının ayakları
TT_SKIP = ((-115.0, -65.0), (-133.0, -112.0), (112.0, 135.0), (-62.0, -45.0), (45.0, 62.0))


def turntable(g):
    """Döner tabla (yatak gövdesi ortada), kaynak dikişi, tablanın altında yan açı ibresi, kenarda somunlar."""
    plate(Split(g), tt_outline(), [], TT0, TT1, 'xz', bev=0.006)
    lathe_w(g, (0, 0, 0), 'y', [(0.29, 0.818), (0.29, 0.905), (0.282, 0.915), (0.0, 0.915)], n=40)
    with g.lvl(1):
        torus(g, (0, 0.822, 0), 'y', 0.292, 0.005, n=40, m=5, pat=P_WELD)
        with g.at(Ry(math.radians(-40.0))):
            box(g, (0, 0.7535, 0.372), (0.034, 0.027, 0.012), None, PAINT, bev=0.002)
            box(g, (0, 0.745, 0.362), (0.010, 0.006, 0.008), BRIGHT_C, BRIGHT)
    with g.lvl(2):
        for a in range(-130, 131, 10):
            if any(lo <= a <= hi for lo, hi in TT_SKIP) or 0.50 <= abs(math.sin(math.radians(a))) <= 0.73:
                continue
            r = math.radians(a)
            hexnut(g, (0.375 * math.sin(r), TT1, 0.375 * math.cos(r)), UP, 0.018, washer=False)


CHEEK = ([(0.26, 0.82), (0.26, 1.00), (0.02, 1.33), (-0.30, 1.50), (-0.52, 1.55)] + arc(TZ, TY, 0.14, 90, 215, 10)
         + [(-0.70, 1.22), (-0.62, 1.04), (-0.56, 0.90), (-0.56, 0.82)])


def cheek(g, s):
    """Yanak (z, y planı, |x| 0,205–0,255): muylu deliği, solda pinyon mili deliği; kenar bombesi, alt kaburga, muylu yatağı
    halkası ve cıvataları; solda yükseliş ölçeğinin ibresi."""
    xa, xb = sorted((s * 0.205, s * 0.255))
    holes = [circle(TZ, TY, 0.074, 24)]
    if s > 0:
        holes.append(circle(-0.232, 1.015, 0.022, 12))
    plate(Split(g), CHEEK, holes, xa, xb, 'zy', bev=0.006)
    lathe(g, (s * 0.27, TY, TZ), 'x', [(0.0695, -0.015), (0.13, -0.015), (0.13, 0.015), (0.0695, 0.015)], n=28, closed=True)
    with g.lvl(1):
        path = [(0.26, 0.83)] + CHEEK[1:-1] + [(-0.56, 0.83)]
        tube_segs(g, [(s * 0.255, y, z) for (z, y) in path], 0.008, None, PAINT, n=6)
        bar(g, (s * 0.2625, 1.29, -0.60), (s * 0.2625, 0.82, -0.51), 0.03, 0.015)
        if s > 0:
            boxr(g, 0.285, 0.326, 1.512, 1.522, TZ - 0.006, TZ + 0.006, bev=0.002)
            boxr(g, 0.312, 0.322, 1.507, 1.513, TZ - 0.002, TZ + 0.002, BRIGHT_C, BRIGHT)
    with g.lvl(2):
        bolt_ring(g, (s * 0.285, TY, TZ), (s, 0, 0), 0.105, 8, 0.016, a0=math.pi / 8)
        grease(g, (s * 0.27, TY + 0.13, TZ), UP)


def cross_member(g):
    """Yanakların arasındaki ön travers (kalkan ayaklarının dayandığı yer)."""
    prism(Drop(g, (1, 0, 0), (-1, 0, 0), DOWN), [(0.05, 0.82), (0.26, 0.82), (0.26, 1.00), (0.151, 1.15), (0.05, 1.15)], -0.205, 0.205, 'zy')


def pinion(g):
    """Yükseliş pinyonu (16 diş, modül 5 mm; beşikteki 56 dişli yaya geçer), iki yatak levhası, sol dişli kutusuna giden mil."""
    gear_ring(g, (0.04, 1.015, -0.232), 'x', 0.045, 0.045, 16, 0.011, D, STEEL, inner=0.019)
    for x0, x1 in ((-0.005, 0.0075), (0.0725, 0.085)):
        poly = [(-0.268, 0.915), (-0.175, 0.915)] + arc(-0.232, 1.015, 0.057, 0, 180, 10)
        plate(g, poly, [circle(-0.232, 1.015, 0.021, 12)], x0, x1, 'zy', bev=0.003)
    cylp(g, (-0.005, 1.015, -0.232), (0.30, 1.015, -0.232), 0.02, STEEL_C, STEEL, n=12)
    with g.lvl(2):
        hexnut(g, (-0.005, 1.015, -0.232), (-1, 0, 0), 0.03, col=STEEL_C, cls=STEEL, washer=False)


FORK = [(-0.555, 0.769), (-0.555, 0.50)] + arc(-0.50, 0.42, 0.045, 135, 405, 12) + [(-0.43, 0.55), (-0.41, 0.769)]


def forks(g):
    """Denge kolonlarının alt çatalları: dilin yarık kenarlarından sarkan iki levha, pim, somun, gres nipeli."""
    for s in (-1, 1):
        for x0, x1 in ((0.06, 0.072), (0.178, 0.19)):
            xa, xb = sorted((s * x0, s * x1))
            plate(g, FORK, [circle(-0.50, 0.42, 0.0195, 12)], xa, xb, 'zy', bev=0.003)
        cylp(g, (s * 0.055, 0.42, -0.50), (s * 0.198, 0.42, -0.50), 0.0185, STEEL_C, STEEL, n=12)
        with g.lvl(1):
            xa, xb = sorted((s * 0.052, s * 0.06))
            cylp(g, (xa, 0.42, -0.50), (xb, 0.42, -0.50), 0.024, STEEL_C, STEEL, n=12)
        with g.lvl(2):
            hexnut(g, (s * 0.19, 0.42, -0.50), (s, 0, 0), 0.026, col=STEEL_C, cls=STEEL, washer=False)
            grease(g, (s * 0.052, 0.42, -0.50), (-s, 0, 0))


WORM_X = -0.392                       # dönüş sonsuz vidasının ekseni: sabit dişli çemberin dişlerine 8 mm girer


def traverse(g):
    """Dönüş tertibatı (sağda, 1 numara): sabit çembere geçen sonsuz vida ve C yuvası, tablanın kenarına asılı L levha, konik
    dişli kutuları, dikey mil kovanı, çapraz boru, dışa eğik çanak el çarkı."""
    cylp(g, (WORM_X, 0.715, -0.12), (WORM_X, 0.715, 0.12), 0.03, STEEL_C, STEEL, n=14, pat=P_THREAD)
    lathe(g, (WORM_X, 0.715, 0.0), 'z', [(0.040, -0.13), (0.052, -0.13), (0.052, 0.13), (0.040, 0.13)], n=18, closed=True,
          a0=math.radians(50), a1=math.radians(310))
    for e in (-1, 1):
        cyl(g, (WORM_X, 0.715, e * 0.14), 0.040, 0.02, 'z', n=16)
    boxr(g, -0.455, -0.445, 0.70, 0.83, -0.15, 0.23, bev=0.003)
    boxr(g, -0.445, -0.35, 0.82, 0.83, -0.15, 0.15, bev=0.003)
    boxr(g, -0.452, -0.385, 0.675, 0.755, 0.14, 0.22, bev=0.008)
    cylp(g, (-0.42, 0.75, 0.18), (-0.42, 0.96, 0.18), 0.035, n=14)
    boxr(g, -0.455, -0.385, 0.955, 1.02, 0.145, 0.215, bev=0.008)
    cylp(g, (-0.45, 0.99, 0.18), (-0.58, 0.99, 0.18), 0.022, n=12)
    boxr(g, -0.645, -0.575, 0.95, 1.03, 0.14, 0.22, bev=0.008)
    ax = Vector((-0.15, 0.10, -0.98)).normalized()
    cw = Vector((-0.62, 1.00, 0.06))
    cylp(g, cw - ax * 0.10, cw - ax * 0.01, 0.014, STEEL_C, STEEL, n=10)
    handwheel_disc(g, cw, ax, 0.17)
    with g.lvl(1):
        boxr(g, -0.395, -0.352, 0.77, 0.815, 0.16, 0.20, bev=0.004)
    with g.lvl(2):
        bolt_line(g, (-0.365, 0.83, -0.12), (-0.365, 0.83, 0.12), 4, UP, 0.016)
        for zz in (-0.10, 0.20):
            hexnut(g, (-0.455, 0.735, zz), (-1, 0, 0), 0.016, washer=False)
        grease(g, (-0.42, 1.02, 0.18), UP)
        hexnut(g, (-0.645, 0.99, 0.18), (-1, 0, 0), 0.02, washer=False)


def right_station(g):
    """1 numaranın yeri: PUAZO yan açı alıcısı (yanakta), kablosu ve kelepçeleri, PO-1 dürbünü (kolon, sapma masası, üç nişangâh
    davulu), yanaktan kolona destek, yaylı oturak."""
    dial_box(g, (-0.40, 1.24, -0.26), (-1, 0, 0), (0, 1, 0), 0.30, 0.22, 0.145, n=2)
    cylp(g, (-0.63, 1.03, 0.18), (-0.63, 1.53, 0.18), 0.03, n=14)
    boxr(g, -0.70, -0.56, 1.52, 1.60, 0.05, 0.25, bev=0.01)
    bar(g, (-0.25, 1.06, 0.13), (-0.615, 1.05, 0.18), 0.04, 0.025)
    scope(g, (-0.645, 1.675, -0.20), (-0.645, 1.675, 0.20), 0.025)
    with g.lvl(1):
        for zz in (0.09, 0.15, 0.21):
            gauge(g, (-0.725, 1.56, zz), (-1, 0, 0), (0, 1, 0), 0.02, D, STEEL, depth=0.03, needle=0.4 + 1.9 * zz)
        for zz in (0.06, 0.17):
            torus(g, (-0.645, 1.675, zz), 'z', 0.028, 0.005, D, STEEL, n=16, m=5)
            cylp(g, (-0.645, 1.643, zz), (-0.645, 1.60, zz), 0.008, D, STEEL, n=8)
        tube(g, [(-0.33, 1.135, -0.20), (-0.33, 1.06, -0.20), (-0.275, 1.00, -0.19), (-0.275, 0.90, -0.18), (-0.30, 0.85, -0.18)],
             0.012, BLACK_C, RUBBER, n=8)
        boxr(Drop(g, DOWN), -0.33, -0.27, 0.82, 0.86, -0.21, -0.15, bev=0.006)
        boxr(g, -0.68, -0.58, 1.60, 1.606, 0.06, 0.24, bev=0.002)
    with g.lvl(2):
        for yy, zz in ((0.97, -0.187), (0.92, -0.182)):
            boxr(g, -0.291, -0.255, yy - 0.007, yy + 0.007, zz - 0.018, zz + 0.018, bev=0.002)
        for zz in (0.07, 0.23):
            hexnut(g, (-0.63, 1.606, zz), UP, 0.014, washer=False)
    seat_post(g, SEAT_R, -1)


def seat_post(g, c, s):
    """Pres sac oturak yaylı direğinde; iki payanda tablanın altındaki kulaklara, ayaklık."""
    x, y, z = c
    seat(g, c, 0.0, w=0.34, d=0.30)
    cylp(g, (x, y - 0.012, z), (x, 0.40, z), 0.025, STEEL_C, STEEL, n=10)
    lugs = ((s * 0.3343, -0.193), (s * 0.2565, -0.2885))
    for lx, lz in lugs:
        boxr(g, lx - 0.010, lx + 0.010, 0.739, TT0 + 0.002, lz - 0.010, lz + 0.010, bev=0.002)
    cylp(g, (x, 0.70, z), (s * 0.3343, 0.752, -0.193), 0.009, n=8)
    cylp(g, (x, 0.53, z), (s * 0.2565, 0.752, -0.2885), 0.009, n=8)
    with g.lvl(1):
        spring85(g, (x, 0.62, z), (x, 0.76, z), 0.034, 0.006, 5)
        for yy in (0.62, 0.76):
            cyl(g, (x, yy, z), 0.038, 0.006, 'y', D, STEEL, n=12)
        cylp(g, (x, 0.42, z), (x, 0.42, z + 0.16), 0.012, STEEL_C, STEEL, n=8)
        cylp(g, (x - 0.08, 0.42, z + 0.16), (x + 0.08, 0.42, z + 0.16), 0.012, STEEL_C, STEEL, n=8)
    with g.lvl(2):
        for lx, lz in lugs:
            hexnut(g, (lx, 0.739, lz), DOWN, 0.012, washer=False)


def left_station(g):
    """4 numaranın yeri: yanaktaki dişli kutusu (kapak, cıvatalar, doldurma tapası), çapraz boru ve konik dişli kutusu, beş kollu
    yükseliş çarkı (ahşap tutamak), üstte üç kollu ince halka çark ve kolu, PUAZO yükseliş alıcısı, yaylı oturak."""
    boxr(g, 0.255, 0.335, 0.93, 1.08, -0.30, 0.20, bev=0.015)
    cylp(g, (0.335, 0.98, 0.16), (0.555, 0.98, 0.16), 0.022, n=12)
    boxr(g, 0.555, 0.645, 0.94, 1.02, 0.115, 0.205, bev=0.008)
    ax = Vector((0.15, 0.0, -0.99)).normalized()
    cw = Vector((0.60, 0.98, 0.06))
    cylp(g, cw - ax * 0.10, cw - ax * 0.01, 0.015, STEEL_C, STEEL, n=10)
    handwheel(g, cw, ax, 0.20, spokes=5, rim=0.016, handle=False)
    with g.at(Tr(*cw) @ frame(ax)):
        a = math.pi / 5
        hp = Vector((0.20 * math.cos(a), 0.20 * math.sin(a), 0.0))
        cylp(g, hp, hp + Vector((0, 0, 0.032)), 0.008, STEEL_C, STEEL, n=8)
        cylp(g, hp + Vector((0, 0, 0.028)), hp + Vector((0, 0, 0.14)), 0.016, WOOD_C, WOOD, n=10, r2=0.014)
    with g.lvl(1):
        # ince halka çark ve mili düzey 1: uzak görünüşte havada kırık yay oluyordu
        handwheel(g, (0.62, 1.46, -0.02), (0, 1, 0), 0.20, spokes=3, rim=0.012, dished=-0.03, rim_col=BLACK_C)
        cylp(g, (0.62, 1.275, -0.02), (0.62, 1.445, -0.02), 0.018, STEEL_C, STEEL, n=10)
    boxr(g, 0.255, 0.62, 1.245, 1.275, -0.045, 0.005, bev=0.006)
    cylp(g, (0.58, 1.245, -0.02), (0.31, 1.07, -0.05), 0.014, n=8)
    dial_box(g, (0.40, 1.29, -0.19), (1, 0, 0), (0, 1, 0), 0.22, 0.18, 0.145, n=2)
    with g.lvl(1):
        boxr(g, 0.335, 0.341, 0.95, 1.06, -0.27, 0.17, bev=0.003)
        cyl(g, (0.295, 1.086, -0.12), 0.015, 0.016, 'y', STEEL_C, STEEL, n=10, bev=0.002)
    with g.lvl(2):
        for yy in (0.962, 1.048):
            bolt_line(g, (0.341, yy, -0.25), (0.341, yy, 0.15), 5, (1, 0, 0), 0.014)
        hexnut(g, (0.645, 0.98, 0.16), (1, 0, 0), 0.02, washer=False)
        grease(g, (0.60, 1.02, 0.16), UP)
    seat_post(g, SEAT_L, 1)


FZ_X, FZ_Z = 0.35, -0.42               # tapa ayar makinesi (sol arka; yeri tahmin)


def fuze_setter(g):
    """Tapa ayar makinesi: dilin yanına cıvatalı levhada gövde, kelepçe, üstte fişek yuvası ve arkaya açılmış kapağı, dışta tapa
    alıcısı (PUAZO), arkada kol ve krank mili."""
    x, z = FZ_X, FZ_Z
    boxr(g, 0.27, 0.295, 0.45, TT1, -0.45, -0.37, bev=0.003)
    cylp(g, (x, 0.40, z), (x, 0.62, z), 0.06, n=20)
    lathe(g, (x, 0, z), 'y', [(0.0, 0.62), (0.072, 0.62), (0.072, 0.665), (0.060, 0.665), (0.058, 0.635), (0.0, 0.635)], n=20)
    lathe(g, (x, 0, z), 'y', [(0.0, 0.40), (0.06, 0.40), (0.055, 0.388), (0.0, 0.388)], n=16)
    dial_box(g, (x + 0.08, 0.53, z), (1, 0, 0), (0, 1, 0), 0.09, 0.10, 0.04, n=1)
    with g.at(Tr(x, 0.665, z - 0.072) @ Rx(math.radians(-80.0))):
        cyl(g, (0, 0.006, 0.072), 0.072, 0.012, 'y', n=20, bev=0.003)
        with g.lvl(1):
            cyl(g, (0, 0.018, 0.072), 0.02, 0.012, 'y', BLACK_C, BLACK, n=10)
    with g.lvl(1):
        hinge(g, (x, 0.667, z - 0.074), (1, 0, 0), 0.008, 0.06, knuckles=3)
        torus(g, (x, 0.60, z), 'y', 0.062, 0.006, n=20, m=5)
        boxr(g, 0.29, 0.31, 0.585, 0.615, z - 0.012, z + 0.012, bev=0.003)
        lever(g, (x, 0.58, z - 0.06), (x, 0.66, z - 0.14), 0.01, knob=0.016)
        cylp(g, (x, 0.47, z - 0.058), (x, 0.47, z - 0.12), 0.012, STEEL_C, STEEL, n=8)
        box(g, (x, 0.47, z - 0.128), (0.02, 0.02, 0.016), STEEL_C, STEEL)
    with g.lvl(2):
        for yy in (0.70, 0.78):
            for zz in (-0.43, -0.39):
                hexnut(g, (0.295, yy, zz), (1, 0, 0), 0.014, washer=False)


# Kalkan çerçevesi: yerel (u, v, w) → dünya; u = x, v kalkan boyunca yukarı, w ileri (ön yüz w = 0, kalınlık 8 mm)
SH_M = Tr(0.0, 0.72, 0.46) @ Rx(math.radians(-8.0))
SH_T = 0.008


def sh_w(u, v, w=0.0):
    return SH_M @ Vector((u, v, w))


def _arch(c, hw, h, sgn, n=10):
    return [(c - sgn * hw * math.cos(math.pi * k / n), h * math.sin(math.pi * k / n)) for k in range(n + 1)]


# Sağ (-x) ve sol yarı: alt levha (iç kenarda yukarı uzanan şerit ve alt kenarda yay oyuğu) ve menteşeli üst kapak (dalgalı üst
# kenar). Ölçüler fotoğraflardan (ref 01, 04, 06; tahmin ±3 cm); orta aralık ve kapak kenarları ref 01'in önden görünüşünden
# (yarımların dış kenarı ±1,10 ölçek; aralık ±0,15, kapağın iç kenarı ±0,36, menteşeler ±0,525 ve ±0,95).
R_LOW = ([(-0.15, 0.0)] + _arch(-0.50, 0.13, 0.10, -1) + [(-1.10, 0.0), (-1.10, 0.70), (-0.36, 0.70), (-0.36, 1.212), (-0.15, 1.238)])
R_FLAP = [(-0.365, 0.705), (-1.10, 0.705), (-1.10, 1.1115), (-1.00, 1.19), (-0.90, 1.248), (-0.75, 1.277), (-0.55, 1.238),
          (-0.40, 1.209), (-0.365, 1.212)]
L_LOW = ([(0.15, 0.0)] + _arch(0.575, 0.185, 0.09, 1) + [(1.10, 0.0), (1.10, 0.94), (0.355, 0.94), (0.355, 1.30), (0.15, 1.285)])
L_FLAP = [(0.36, 0.945), (1.10, 0.945), (1.10, 1.131), (1.02, 1.209), (0.90, 1.2675), (0.75, 1.326), (0.55, 1.3455), (0.40, 1.318),
          (0.36, 1.30)]
SH_TUBE_V = 0.5864                     # üst ayak borusunun kalkana değdiği yer (v)
SH_PAD_V = 0.152                       # alt payandanın tablası (v)


def shield(g):
    """Kalkan (1943 sonrası): iki yarım, her birinde alt levha ve öne katlanan üst kapak (iki menteşe), sağ kapakta dürbün deliği,
    alt levhalarda gözetleme yarıkları; arkada yatay berkitme, yanaklara alt ayak levhası ve üst boru, tablaya payanda."""
    with g.at(SH_M):
        # pahsız: kesilmiş sac kenarı; Split 90°'lik kenarlardan ayırır (uzak görünüşte buruşmasın)
        plate(Split(g), R_LOW, [rrect(-0.865, 0.54, -0.815, 0.66, 0.02)], -SH_T, 0.0, 'xy')
        plate(Split(g), R_FLAP, [circle(-0.645, 0.97, 0.045, 16)], -SH_T, 0.0, 'xy')
        plate(Split(g), L_LOW, [rrect(0.625, 0.75, 0.695, 0.88, 0.02)], -SH_T, 0.0, 'xy')
        plate(Split(g), L_FLAP, [], -SH_T, 0.0, 'xy')
        for s in (-1, 1):
            box(g, (s * 0.45, SH_PAD_V, -SH_T - 0.003), (0.05, 0.05, 0.006), None, PAINT, bev=0.002)
            box(g, (s * 0.45, SH_PAD_V, -SH_T - 0.018), (0.032, 0.036, 0.024), None, PAINT, bev=0.003)
        with g.lvl(1):
            for u, v in ((-0.95, 0.7025), (-0.525, 0.7025), (0.525, 0.9425), (0.95, 0.9425)):
                hinge(g, (u, v, 0.010), (1, 0, 0), 0.010, 0.10, knuckles=3)
            for s in (-1, 1):
                ua, ub = sorted((s * 0.31, s * 1.05))
                boxr(g, ua, ub, 0.33, 0.37, -SH_T - 0.006, -SH_T, bev=0.002)
                boxr(g, ua, ub, 0.33, 0.336, -SH_T - 0.042, -SH_T - 0.006, bev=0.001)
                cyl(g, (s * 0.2525, SH_TUBE_V, -SH_T - 0.003), 0.032, 0.006, 'z', n=16, bev=0.002)
        with g.lvl(2):
            for s in (-1, 1):
                for v in (0.235, 0.26):
                    rivet(g, (s * 0.2525, v, 0.0), (0, 0, 1), 0.008)
                for dv in (-0.02, 0.02):
                    rivet(g, (s * 0.2525, SH_TUBE_V + dv, 0.0), (0, 0, 1), 0.008)
                for du, dv in ((0.0, 0.015), (-0.013, -0.0075), (0.013, -0.0075)):
                    rivet(g, (s * 0.45 + du, SH_PAD_V + dv, 0.0), (0, 0, 1), 0.008)
    for s in (-1, 1):
        xa, xb = sorted((s * 0.245, s * 0.26))
        plate(g, [(0.255, 0.92), (0.421, 0.94), (0.414, 0.99), (0.255, 0.995)], [], xa, xb, 'zy', bev=0.002)
        cylp(g, (s * 0.235, 1.31, 0.03), (s * 0.2525, 1.30, 0.3735), 0.018, n=12)
        xa, xb = sorted((s * 0.26, s * 0.31))
        boxr(Drop(g, DOWN), xa, xb, TT1, 0.86, 0.18, 0.23, bev=0.004)
        cylp(g, (s * 0.285, 0.838, 0.205), sh_w(s * 0.45, SH_PAD_V, -SH_T - 0.018), 0.016, n=10)


def yaw(g):
    with g.part('yaw'):
        counted(g, turntable)
        for s in (-1, 1):
            counted(g, cheek, s)
        counted(g, cross_member)
        counted(g, pinion)
        counted(g, forks)
        counted(g, traverse)
        counted(g, right_station)
        counted(g, left_station)
        counted(g, fuze_setter)
        counted(g, shield)


# ================================================================ beşik (pitch): muyluya göre (x, dy, dz)
def cradle_block(g):
    """Muylu bloğu: namlunun içinden kaydığı kalın kovan (yuvarlak köşeli kesit), fren çubuğunun deliği ve salmastrası, ön
    bilezik; muylu pimleri, sağda kapak, solda yükseliş ölçeği (bronz disk; çizgiler dokuda) ve kapağı; sağ arkada yarı
    otomatiğin kopya kamı (1944'ten sonraki mekanik yarı otomatik; yeri tahmin)."""
    plate(Split(g), rrect(-0.20, -0.16, 0.20, 0.16, 0.02), [circle(0.0, BY, 0.098, 32), circle(0.0, -0.106, 0.03, 16)],
          -0.12, 0.30, 'xy', bev=0.006)
    for s in (-1, 1):
        cylp(g, (s * 0.20, 0, 0), (s * 0.312, 0, 0), 0.068, STEEL_C, STEEL, n=28)
    cyl(g, (-0.322, 0, 0), 0.08, 0.02, 'x', n=24, bev=0.004)
    cyl(g, (0.317, 0, 0), 0.095, 0.01, 'x', LIMB, BRASS, n=48)
    cyl(g, (0.332, 0, 0), 0.08, 0.02, 'x', n=24, bev=0.004)
    with g.lvl(1):
        lathe(g, (0, BY, 0), 'z', [(0.092, 0.30), (0.112, 0.30), (0.112, 0.312), (0.092, 0.312)], n=32, closed=True)
        lathe(g, (0, -0.106, 0), 'z', [(0.021, -0.127), (0.034, -0.127), (0.034, -0.12), (0.021, -0.12)], STEEL_C, STEEL, n=14,
              closed=True)
        prism(g, [(-0.32, -0.03), (-0.12, -0.03), (-0.12, 0.03), (-0.20, 0.03), (-0.26, 0.0), (-0.32, 0.0)], -0.175, -0.160, 'zy',
              D, STEEL, bev=0.002)
    with g.lvl(2):
        hexnut(g, (-0.332, 0, 0), (-1, 0, 0), 0.05, washer=False)
        hexnut(g, (0.342, 0, 0), (1, 0, 0), 0.05, washer=False)


def recuperator(g):
    """Geri getirici (beşiğin üstünde, eksen namlunun 0,18 m üstünde): silindir, arka salmastra kapağı (kol içinden geçer), ön
    kubbe, iki bilezik, pirinç doldurma tapası."""
    cylp(g, (0, 0.22, -0.04), (0, 0.22, 1.55), 0.068, n=28, caps=False)
    lathe_w(g, (0, 0.22, 0), 'z', [(0.026, -0.04), (0.026, -0.075), (0.034, -0.075), (0.036, -0.062), (0.05, -0.062), (0.072, -0.052),
                                   (0.072, -0.025), (0.068, -0.025)], n=28)
    lathe_w(g, (0, 0.22, 0), 'z', [(0.068, 1.55), (0.064, 1.585), (0.045, 1.605), (0.0, 1.612)], n=28)
    with g.lvl(1):
        for zz in (0.45, 1.45):
            torus(g, (0, 0.22, zz), 'z', 0.070, 0.005, n=28, m=5)
        cyl(g, (0, 0.291, 1.0), 0.012, 0.014, 'y', BRASS_C, BRASS, n=10)


def brake_cyl(g):
    """Geri tepme freni (beşiğin altında, eksen namlunun 0,146 m altında): silindir, ön kubbe, iki bilezik, boşaltma tapası."""
    cylp(g, (0, -0.106, 0.28), (0, -0.106, 1.90), 0.052, n=24, caps=False)
    lathe_w(g, (0, -0.106, 0), 'z', [(0.052, 1.90), (0.048, 1.93), (0.03, 1.945), (0.0, 1.95)], n=24)
    with g.lvl(1):
        for zz in (0.55, 1.75):
            torus(g, (0, -0.106, zz), 'z', 0.054, 0.004, n=24, m=5)
        cyl(g, (0, -0.163, 1.0), 0.010, 0.014, 'y', BRASS_C, BRASS, n=10)


def cradle_front(g):
    """Ön bilezik (namlunun, geri getiricinin ve frenin geçtiği döküm), kelepçe çerçevesi ve cıvataları, solda ibre alıcısının
    kulağı ve alıcı (top ve nişangâh ibreleri)."""
    plate(Split(g), rrect(-0.11, -0.17, 0.11, 0.30, 0.02), [circle(0.0, BY, 0.088, 32), circle(0.0, 0.22, 0.069, 28),
                                                          circle(0.0, -0.106, 0.053, 24)], 1.22, 1.35, 'xy', bev=0.006)
    for s in (-1, 1):
        xa, xb = sorted((s * 0.095, s * 0.108))
        boxr(g, xa, xb, -0.18, 0.31, 0.66, 0.74, bev=0.003)
    for y0, y1 in ((0.288, 0.31), (-0.18, -0.158)):
        boxr(Drop(g, (1, 0, 0), (-1, 0, 0)), -0.095, 0.095, y0, y1, 0.66, 0.74, bev=0.003)
    boxr(g, 0.108, 0.13, 0.06, 0.19, 0.66, 0.76, bev=0.004)
    dial_box(g, (0.30, 0.125, 0.71), (1, 0, 0), (0, 1, 0), 0.18, 0.15, 0.17, n=2)
    with g.lvl(2):
        for s in (-1, 1):
            for yy in (-0.169, 0.299):
                hexnut(g, (s * 0.108, yy, 0.70), (s, 0, 0), 0.018, washer=False)


SEC_R, SEC_A0, SEC_A1 = 0.505, 216.0, 316.0   # yükseliş yayı: 56 diş, modül 5 mm (pinyon 16 diş; eksenler arası 0,540)


def elev_sector(g):
    """Yükseliş dişli yayı (beşiğin altında, x 0,02–0,06): dişli çember parçası ve muylu bloğuna oturan üç delikli gövde."""
    gear_sector(g, (0.04, 0, 0), (1, 0, 0), SEC_R, 0.04, math.radians(SEC_A0), math.radians(SEC_A1), 56, 0.011, D, STEEL, web=0.45)
    outer = [at_phi(0.455, lerp(SEC_A0, SEC_A1, k / 16)) for k in range(17)]
    inner = [at_phi(0.155, lerp(SEC_A1, SEC_A0, k / 8)) for k in range(9)]
    holes = [circle(*at_phi(0.33, a), 0.05, 14) for a in (241.0, 266.0, 291.0)]
    plate(g, outer + inner, holes, 0.025, 0.055, 'zy', D, STEEL, bev=0.003)


def clevises(g):
    """Denge kolonlarının üst çatalları (muylu bloğunun altında, muylunun önünde): iki levha, pim, başı ve somunu."""
    poly = [(0.175, -0.155), (0.265, -0.155)] + arc(0.22, -0.26, 0.035, 0, -180, 8)
    for s in (-1, 1):
        for x0, x1 in ((0.07, 0.082), (0.168, 0.18)):
            xa, xb = sorted((s * x0, s * x1))
            plate(g, poly, [circle(0.22, -0.26, 0.017, 12)], xa, xb, 'zy', bev=0.003)
        xa, xb = sorted((s * 0.064, s * 0.186))
        cylp(g, (xa, -0.26, 0.22), (xb, -0.26, 0.22), 0.016, STEEL_C, STEEL, n=12)
        with g.lvl(1):
            xa, xb = sorted((s * 0.062, s * 0.07))
            cylp(g, (xa, -0.26, 0.22), (xb, -0.26, 0.22), 0.022, STEEL_C, STEEL, n=12)
        with g.lvl(2):
            hexnut(g, (s * 0.18, -0.26, 0.22), (s, 0, 0), 0.026, col=STEEL_C, cls=STEEL, washer=False)


def pitch(g):
    with g.part('pitch'):
        counted(g, cradle_block)
        counted(g, recuperator)
        counted(g, brake_cyl)
        counted(g, cradle_front)
        counted(g, elev_sector)
        counted(g, clevises)
    for p, r in (((0.0, TY + 0.22, TZ - 0.05), 0.10), ((0.0, TY - 0.106, TZ - 0.125), 0.08), ((0.0, TY + BY, TZ + 1.22), 0.12),
                 ((0.29, TY, TZ), 0.10), ((-0.29, TY, TZ), 0.10)):
        g.oil.append((p, r))


# ================================================================ geri tepen kısım (recoil): muyluya göre (x, dy, dz)
def breech(g):
    """Kama yuvası: iki yan çene (arkası pahlı), ortada blok ve üstte U oyuk, dikey kama, üstte geri getirici kolunun kulağı ve
    somunu, altta fren çubuğunun kulağı ve somunları, sağda açma kolu, solda ateş kolu, kama milinin yarıklı başı (ref 07) ve
    künye; parlak çubuklar."""
    for s in (-1, 1):
        xa, xb = sorted((s * 0.06, s * 0.15))
        prism(Split(g), [(-0.43, -0.05), (-0.39, -0.09), (-0.13, -0.09), (-0.13, 0.21), (-0.43, 0.21)], xa, xb, 'zy', bev=0.012)
    boxr(Drop(g, (1, 0, 0), (-1, 0, 0)), -0.06, 0.06, -0.09, 0.10, -0.34, -0.13, bev=0.004)
    boxr(Drop(g, (1, 0, 0), (-1, 0, 0), DOWN), -0.06, 0.06, 0.10, 0.21, -0.22, -0.13, bev=0.004)
    prism(g, [(-0.425, -0.045), (-0.39, -0.08), (-0.34, -0.08), (-0.34, 0.10), (-0.425, 0.10)], -0.058, 0.058, 'zy', D, STEEL, bev=0.004)
    boxr(g, -0.04, 0.04, 0.17, 0.27, -0.215, -0.125, bev=0.006)
    cylp(g, (0, 0.22, -0.21), (0, 0.22, 1.30), 0.025, BRIGHT_C, BRIGHT, n=12)
    boxr(g, -0.045, 0.045, -0.145, -0.08, -0.33, -0.21, bev=0.006)
    cylp(g, (0, -0.106, -0.33), (0, -0.106, 1.60), 0.02, BRIGHT_C, BRIGHT, n=12)
    lever(g, (-0.155, 0.0, -0.36), (-0.175, 0.11, -0.41), 0.012, knob=0.02)
    lever(g, (0.155, 0.13, -0.30), (0.17, 0.19, -0.34), 0.010, knob=0.016)
    with g.lvl(1):
        boxr(g, -0.12, -0.08, 0.21, 0.213, -0.30, -0.20, BRIGHT_C, BRIGHT)
        cyl(g, (-0.156, 0.0, -0.36), 0.016, 0.012, 'x', STEEL_C, STEEL, n=10)
        cyl(g, (0.156, 0.13, -0.30), 0.014, 0.012, 'x', STEEL_C, STEEL, n=10)
        cyl(g, (0.154, 0.09, -0.38), 0.022, 0.008, 'x', STEEL_C, STEEL, n=16, bev=0.002)
    with g.lvl(2):
        boxr(g, 0.1578, 0.1590, 0.0865, 0.0935, -0.397, -0.363, DARK, BLACK)
        hexnut(g, (0, 0.22, -0.125), (0, 0, 1), 0.06)
        hexnut(g, (0, -0.106, -0.21), (0, 0, 1), 0.045)
        hexnut(g, (0, -0.106, -0.33), (0, 0, -1), 0.04, washer=False)
    tag1(g, (0.15, 0.03, -0.27), (1, 0, 0), (0, 1, 0), 0.08, 0.05)


def barrel(g):
    """Tek parça namlu (geç üretim): arkada kalın bölüm, iki basamak, uca doğru incelir."""
    lathe(g, (0, BY, 0), 'z', [(0.095, -0.14), (0.095, 0.0), (0.088, 0.36), (0.085, 1.25), (0.083, 1.30), (0.080, 1.67), (0.076, 1.70),
                               (0.075, 2.29), (0.073, 2.60), (0.067, 3.20), (0.064, 3.60), (0.064, 3.66)], n=40)


def _brk_phis():
    """Fren yarığının açı örnekleri (yan başına, yatay eksenden): yuvarlak uçlarda beşer, düz bölümde on bir."""
    hw0 = BRK_W / 2
    ac = BRK_HALF - hw0 / BRK_R1
    tip = [ac + hw0 * math.sin(math.pi / 2 * j / 5) / BRK_R1 for j in range(1, 6)]
    return [-t for t in reversed(tip)] + [lerp(-ac, ac, k / 10) for k in range(11)] + tip, ac


def _brk_hw(ph, ac):
    """Yarığın verilen açıdaki yarı eni (z): düz bölümde BRK_W/2, uçlarda yarım daire."""
    hw0 = BRK_W / 2
    if abs(ph) <= ac + 1e-9:
        return hw0
    return math.sqrt(max(0.0, hw0 * hw0 - ((abs(ph) - ac) * BRK_R1) ** 2))


def brake_slots(g):
    """Yarıklı bölge (r 0,050–0,080, z 3,844–4,144): her yanda altı yarık (uçları yuvarlak), aralarında kanatlar, üstte ve altta
    köprüler. Dış yüzler ve yarık duvarları boyalı, iç yüzler (fren odası) koyu. Kenarlar komşu yüzlerle aynı köşelerde biter
    (köprü satırları yarık ortalarından bölünür)."""
    R0, R1, Z0, Z1, ZC = BRK_R0, BRK_R1, BRK_Z0, BRK_Z1, BRK_ZC
    phis, ac = _brk_phis()
    outer, inner = [], []
    for th0 in (0.0, math.pi):
        def P_(r, z, ph, th0=th0):
            a = th0 + ph
            return (r * math.cos(a), BY + r * math.sin(a), z)

        webs = [(lambda ph, k=k: ZC[k - 1] + _brk_hw(ph, ac), lambda ph, k=k: ZC[k] - _brk_hw(ph, ac), True, True, False)
                for k in range(1, len(ZC))]
        webs.append((lambda ph: Z0, lambda ph: max(ZC[0] - _brk_hw(ph, ac), Z0 + 0.0003), False, True, True))
        webs.append((lambda ph: min(ZC[-1] + _brk_hw(ph, ac), Z1 - 0.0003), lambda ph: Z1, True, False, True))
        for flo, fhi, wlo, whi, end in webs:
            for i in range(len(phis) - 1):
                a, b = phis[i], phis[i + 1]
                if end and min(abs(a), abs(b)) < ac - 1e-9:
                    continue
                la_, lb_, ha, hb = flo(a), flo(b), fhi(a), fhi(b)
                outer.append([P_(R1, la_, a), P_(R1, lb_, b), P_(R1, hb, b), P_(R1, ha, a)])
                inner.append([P_(R0, ha, a), P_(R0, hb, b), P_(R0, lb_, b), P_(R0, la_, a)])
                if wlo:
                    outer.append([P_(R0, la_, a), P_(R0, lb_, b), P_(R1, lb_, b), P_(R1, la_, a)])
                if whi:
                    outer.append([P_(R1, ha, a), P_(R1, hb, b), P_(R0, hb, b), P_(R0, ha, a)])

    def Q(r, z, th):
        return (r * math.cos(th), BY + r * math.sin(th), z)

    zs = [Z0] + list(ZC) + [Z1]
    for t0, t1 in ((BRK_HALF, math.pi - BRK_HALF), (math.pi + BRK_HALF, 2 * math.pi - BRK_HALF)):
        ths = [lerp(t0, t1, k / 9) for k in range(10)]
        for i in range(9):
            a, b = ths[i], ths[i + 1]
            for j in range(len(zs) - 1):
                z0_, z1_ = zs[j], zs[j + 1]
                outer.append([Q(R1, z0_, a), Q(R1, z0_, b), Q(R1, z1_, b), Q(R1, z1_, a)])
                inner.append([Q(R0, z1_, a), Q(R0, z1_, b), Q(R0, z0_, b), Q(R0, z0_, a)])
    quads(g, outer, None, PAINT)
    quads(g, inner, DARK, BLACK)


def muzzle_brake(g):
    """Yarıklı namlu freni (ref 11): namluya pahlı basamakla oturan düz arka gövde ve iki sabitleme vidası, yarıklı bölge, önde
    yuvarlak kenar ve ondan çıkan ince ağız halkası; içi koyu, çıkış deliğinin kenarı çelik. Ön yüz TIP'te (dz 4,25)."""
    lathe_w(g, (0, BY, 0), 'z', [(0.064, 3.655), (0.075, 3.655), (0.080, 3.662), (0.080, 3.844), (0.05, 3.844)], n=40)
    lathe_w(g, (0, BY, 0), 'z', [(0.05, 3.844), (0.0425, 3.844), (0.0425, 3.70), (0.0, 3.70)], DARK, BLACK, n=40)
    lathe_w(g, (0, BY, 0), 'z', [(0.046, 4.144), (0.080, 4.144), (0.080, 4.199), (0.078, 4.209), (0.073, 4.216), (0.066, 4.216),
                                 (0.066, 4.245), (0.063, 4.25), (0.050, 4.25)], n=40)
    lathe_w(g, (0, BY, 0), 'z', [(0.050, 4.25), (0.046, 4.244), (0.046, 4.144)], D, STEEL, n=40)
    brake_slots(g)
    with g.lvl(2):
        for a in (30.0, 210.0):
            r = math.radians(a)
            hexnut(g, (0.0795 * math.cos(r), BY + 0.0795 * math.sin(r), 3.684), (math.cos(r), math.sin(r), 0), 0.016, washer=False)


def recoil(g):
    with g.part('recoil'):
        counted(g, breech)
        counted(g, barrel)
        counted(g, muzzle_brake)
    for p, r in (((0.0, TY + BY, TZ - 0.43), 0.12), ((0.0, TY + 0.22, TZ - 0.17), 0.06), ((0.0, TY - 0.106, TZ - 0.27), 0.06)):
        g.oil.append((p, r))


# ================================================================ denge kolonları (la/lb)
def equilibrators(g):
    """İtmeli iki denge kolonu (yaylı gövde, parlak kol): alt gözlük dilin altındaki çatalda, üstü beşiğin çatalında; gövdenin
    ucunda salmastra somunu, altında gres nipeli."""
    for s in (-1, 1):
        A = Vector((s * EQX, EQA[0], EQA[1]))
        B = Vector((s * EQX, EQB[0], EQB[1]))
        la, lb, info = strut(g, A, B, 0.045, 0.028, eye=0.04, bands=2, n=20)
        print('DENGE', s, ' '.join(f'{k}={v:.4f}' for k, v in info.items()))
        u = (B - A).normalized()
        nrm = Vector((0.0, u.z, -u.y))
        with g.part(la):
            with g.lvl(1):
                hexnut(g, A + u * (info['Lc'] - 0.048), u, 0.09, h=0.04, washer=False)
            with g.lvl(2):
                grease(g, A + u * 0.11 + nrm * 0.045, nrm)


# ================================================================ doku (paint kancası)
def paint(P):
    """Ayak saclarının delikleri (şaşırtmalı sıralar), bölmeli halkanın ve yükseliş ölçeğinin çizgileri, elle ve ayakla aşınmış
    boya (el çarkı jantları, oturaklar, ayak sacları, tapa makinesinin yuvası, kama yuvasının üst kenarları), kriko tablalarında
    ve lastiklerin altında toprak, jantların alt yarısında çamur, fren yarıklarının çevresinde is. Genel is ve yağ toplar.py'de
    (TIP, SOOT, g.oil)."""
    import numpy as np
    K = P.K
    paintm = (P.cls == K.PAINT) & P.cover
    basem = P.pid == P.PID['base']
    yawm = P.pid == P.PID['yaw']
    pitm = P.pid == P.PID['pitch']
    recm = P.pid == P.PID['recoil']
    ink = P.lin_hex(INKC)
    # --- ayak saclarının delikleri: ø 24 mm, 55 mm aralıkla şaşırtmalı sıralar (fotoğraflardan; tahmin). Kenara, menteşelere ve
    # kulplara değen delik yok (merkezine göre seçilir).
    rr_ = np.hypot(P.x, P.z)
    deck = paintm & basem & (P.ny > 0.9) & (np.abs(P.y - DECK1) < 0.0015) & (rr_ > DR0) & (rr_ < DR1)
    if deck.any():
        pt = 0.055
        dzr = pt * 0.866
        row = np.floor((P.z + 1.0) / dzr)
        zc = -1.0 + (row + 0.5) * dzr
        off = np.mod(row, 2) * pt * 0.5
        xc = np.floor((P.x - off) / pt + 0.5) * pt + off
        rc = np.hypot(xc, zc)
        ok = (rc > DR0 + 0.04) & (rc < DR1 - 0.04) & (np.abs(xc) > 0.19) & (np.abs(zc) > 0.115)
        for sx in (-1, 1):
            for sz in (-1, 1):
                ok &= np.hypot(xc - sx * 0.541, zc - sz * 0.541) > 0.07
        d = np.sqrt((P.x - xc) ** 2 + (P.z - zc) ** 2)
        hole = deck & ok & (d < 0.012)
        rim = deck & ok & (d >= 0.012) & (d < 0.0145)
        P.C = np.where(hole[..., None], P.C * 0.22, P.C)
        P.C = np.where(rim[..., None], P.C * 0.78, P.C)
        P.H = P.H - 0.004 * hole
        P.GL = P.GL - 0.2 * hole
    # --- bölmeli halka (kaidede, dış yüz r 0,355; ibre tablanın altında): 1-00'da (6°) bir kısa, 5-00'da (30°) bir uzun çizgi
    limb = basem & (P.cls == K.BRASS) & (np.abs(rr_ - 0.355) < 0.0025) & (P.y > 0.7325) & (P.y < 0.758)
    if limb.any():
        ang = np.degrees(np.arctan2(P.x, P.z))
        f6 = np.abs(((ang + 3.0) % 6.0) - 3.0) * (math.pi / 180.0) * 0.355
        f30 = np.abs(((ang + 15.0) % 30.0) - 15.0) * (math.pi / 180.0) * 0.355
        tick = limb & (((f6 < 0.0014) & (P.y > 0.747)) | (f30 < 0.0016))
        P.C = np.where(tick[..., None], ink, P.C)
    # --- yükseliş ölçeği (sol muylu diski: kenar r 0,095 ve dış yüzün bileziği): 10°'de bir çizgi; sıfır yanaktaki ibrenin altında
    disc = pitm & (P.cls == K.BRASS) & (P.x > 0.31) & (P.x < 0.324)
    if disc.any():
        dy_, dz_ = P.y - TY, P.z - TZ
        rd = np.hypot(dy_, dz_)
        el = np.degrees(np.arctan2(dy_, -dz_)) - 90.0
        fe = np.abs(((el + 5.0) % 10.0) - 5.0) * (math.pi / 180.0) * 0.095
        band_ = (disc & (np.abs(rd - 0.095) < 0.002)) | (disc & (P.x > 0.3215) & (rd > 0.086) & (rd < 0.095))
        tick = band_ & (el > -4.0) & (el < 84.0) & (fe < 0.0012)
        P.C = np.where(tick[..., None], ink, P.C)
    # --- elle ve ayakla aşınma: boya incelir, yer yer çelik görünür, parlar
    bare = P.lin_hex(0x7A7E82)
    n_ = P.fbm(P.x * 31 + 1.3, P.y * 31 + 4.1, P.z * 31 + 2.7, 3)
    wear = np.zeros(P.x.shape, np.float32)
    wear = np.where(paintm & (P.pat == P_KNURL), 0.85, wear)
    for c in (SEAT_L, SEAT_R):
        dd = np.sqrt((P.x - c[0]) ** 2 + (P.y - c[1]) ** 2 + (P.z - c[2] - 0.06) ** 2)
        wear = np.where(paintm & (P.pat == P_PERF), np.maximum(wear, 0.7 * np.clip(1 - dd / 0.2, 0, 1)), wear)
    up = P.ny > 0.5
    # ayak sacları: dolduranların durduğu arka çeyrekler, nişancıların bastığı yan kenarlar
    for (c, r, k) in (((0.55, DECK1, -0.55), 0.30, 0.6), ((-0.55, DECK1, -0.55), 0.30, 0.6), ((0.62, DECK1, 0.10), 0.22, 0.4),
                      ((-0.62, DECK1, 0.10), 0.22, 0.4)):
        dd = np.sqrt((P.x - c[0]) ** 2 + (P.y - c[1]) ** 2 + (P.z - c[2]) ** 2)
        wear = np.where(basem & up & paintm, np.maximum(wear, k * np.clip(1 - dd / r, 0, 1) ** 0.7), wear)
    # tapa makinesinin fişek yuvası (her atışta mermi sokulur)
    dd = np.sqrt((P.x - FZ_X) ** 2 + (P.y - 0.665) ** 2 + (P.z - FZ_Z) ** 2)
    wear = np.where(yawm & paintm, np.maximum(wear, 0.6 * np.clip(1 - dd / 0.09, 0, 1)), wear)
    # kama yuvasının üst kenarları ve U oyuk (mermi sürülürken)
    lips = recm & paintm & (P.y > TY + 0.19) & (P.z < TZ - 0.13) & (P.z > TZ - 0.44)
    wear = np.where(lips, np.maximum(wear, 0.55), wear)
    wm = paintm & (wear > 0.05)
    a = np.clip(wear * (0.55 + 0.9 * (n_ - 0.5)), 0, 1)
    worn_bare = wm & (a > 0.62)
    thin = wm & ~worn_bare & (a > 0.25)
    P.C = np.where(thin[..., None], P.C * 1.12 + 0.004, P.C)
    P.C = np.where(worn_bare[..., None], P.mix(P.C, bare * (0.8 + 0.3 * P.hi)[..., None], 0.85), P.C)
    P.GL = P.GL + 0.25 * worn_bare + 0.08 * thin
    # --- toprak: kriko tablalarında (toprağa oturmuş, çanağın üstü de çamurlu), yere değen her şeyde, lastiklerin altında,
    # jantların alt yarısında
    eN = P.fbm(P.x * 9 + 2.0, P.y * 9 + 7.0, P.z * 9 + 3.0, 3)
    earthc = P.lin_hex(0x55473A)
    low = P.cover & basem & (P.cls != K.WOOD) & (P.cls != K.BRASS) & (P.cls != K.GLASS)
    ea = np.clip((0.08 - P.y) / 0.08, 0, 1) * (0.5 + 0.8 * (eN - 0.4))
    for jx, jz in ((0.0, -JZ), (0.0, JZ), (-OX, 0.0), (OX, 0.0)):
        foot = low & (np.hypot(P.x - jx, P.z - jz) < FOOT + 0.01) & (P.y < 0.09)
        ea = np.where(foot, np.maximum(ea, np.clip((0.10 - P.y) / 0.10, 0, 1) * (0.6 + 0.6 * (eN - 0.4))), ea)
    tyre = P.cover & basem & (P.cls == K.RUBBER) & (P.y < 0.30)
    ea = np.where(tyre, np.clip((0.30 - P.y) / 0.30, 0, 1) * (0.35 + 0.7 * (eN - 0.4)), ea)
    dyw, dzw = turned(*SPIN)
    yc = AY + dyw
    rim = np.zeros(P.x.shape, bool)
    for zs in (-1, 1):
        for s in (-1, 1):
            rim |= (P.cover & basem & (P.cls == K.PAINT) & (np.abs(P.x - s * WX) < 0.17)
                    & (np.hypot(P.y - yc, P.z - zs * (AZ + dzw)) < WR - 0.03))
    ear = np.clip((yc - 0.04 - P.y) / 0.22, 0, 1) * (0.25 + 0.7 * (eN - 0.4))
    ea = np.where(rim & ~tyre, np.maximum(ea, ear), ea)
    m = (low | tyre | rim) & (ea > 0.02)
    P.C = np.where(m[..., None], P.mix(P.C, earthc * (0.75 + 0.5 * P.hi)[..., None], np.clip(ea, 0, 0.9)), P.C)
    P.GL = P.GL - 0.1 * np.clip(ea, 0, 1) * m
    # --- fren yarıklarının çevresinde is: gaz yanlara çıkar; yanlarda koyu, üstte ve altta (köprüler) açık
    zr = P.z - TZ
    brk = recm & P.cover & (zr > 3.64) & (zr < 4.26)
    if brk.any():
        side = np.abs(P.x) / np.maximum(np.hypot(P.x, P.y - TY - BY), 1e-6)
        s_ = brk * np.clip(side * 1.25 - 0.2, 0, 1) * (0.65 + 0.35 * n_)
        P.C = P.C * (1 - 0.6 * s_)[..., None]
        P.GL = P.GL - 0.15 * s_
