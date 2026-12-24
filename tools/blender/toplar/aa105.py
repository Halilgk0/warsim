# 10,5 cm Flak 38/39 sabit (ortsfest) kaide topu: pivot kaidesi beton temelde, üst kundak bilyalı sütunda (ayrıntılı model,
# 2026-12-23; eskisinin yerine baştan). Kaynaklar: S/hava/veri/mevcut_aa105.md (TM-E 30-451 n352/n353 ve şekil 63, TTT30,
# COEOM, de39, en, MIS), fotoğraflar ve çizim S/hava/ref/aa105 01–11; ölçüler, tahminler ve sapmalar S/hava/cikti/aa105/plan.md
# ve RAPOR.md.
# Düzen (oyun ekseni: +x nişancının solu, z namlu; nişancı kamanın arkasında namluya bakar):
#   taban (base): beton temel ve harç yatağı, çelik pivot kaidesi (flanş, 12 bağlama somunu, 12 kaburgalı koni, üst flanş, el
#     deliği kapağı, künye), sabit dönüş dişlisi ve bilyalı sütun başı; yerde iki boru mermi kabı ve bir mermi (ahşap takozda),
#     boş 105 x 769 R kovanlar.
#   dönen kısım (yaw): dönüş halkası, taban çerçevesi, iki perçinli yan duvar (kenar bandı, alt köşebent, muylu yatakları), ön
#     kuşak; sağda (de39: Richtanlage) yükseliş dişli kutusu (yuvarlak göbek), ön el çarkı grubu ve kutusu, arka el çarkı grubu ve
#     dişli kutusu (çark milleri flanşlı yatak gövdelerinde, ref 05), yükseliş ve dönüş motorları (TTT30: 1,5 ve 1,1 kW), ön ve arka
#     grubun üstünde siperlikli birer veri alıcısı kadranı (ref 05, 10), öndekinin yanında kaburgalı silindir gövde (ref 01'deki yan
#     yana iki yuvarlağın ikincisi, ref 05; işlevi belirsiz), ön grupla bağlantı kutusu arasında cıvatalı dikme ve dört prizli kutu
#     (ref 05), kollu yay (ref 01, 05, 07; ne olduğu bilinmiyor), salıncak kollarda iki oturak (ref 05, 10), dönüş pinyonu ve mili;
#     solda iki kare ağızlı kutu ve açık kutu (ref 02, 09), tutamak borusu, tapa makinesinin önünde baklava saclı platform ve
#     korkulukları (de39, ref 03).
#   beşik (pitch): Wiegentrog (U oluk, kılavuz raylar, muylu yanakları ve milleri), altında yükseliş yayı ve gövde levhası (de39),
#     iki yanda borulu yaylı denge silindirleri (de39; altıgen değil sekizgen ön kapak, ref 05), geri getirici (namlunun üstünde)
#     ve A biçimli taşıyıcısı (de39 "Vorholerträger"; tepede kaldırma yuvası, bacaklarda cıvatalı kapak, ref 09), taşıyıcının arka
#     üstünde itici motoru ve dişli kutusu (de39); solda dolum düzeni (ateş anındaki yerinde; ref 03, 04, 09): sol yanağın arkasına
#     cıvatalı şasi, dolum oluğu (Ladeschale) ve kolları, dış yanı pencereli tapa ayar makinesi gövdesi (içinde ayar başı, önünde
#     krank), tepesinde gösterge kutusu ve koruma yaylı dirsekli dürbün, iç üst kenarında itici kovanı ve arkasında el çarkı, oluğun
#     arkasında dip levhası, altında salıncak tamburu; olukta tatbikat mermisi (TM-E şekil 63, ref 03).
#   geri tepen kısım (recoil): namlu (gömlek, basamak halkası, ince tüp; ağız freni yok), sağa açılan yatay sürgülü kama ve kolu
#     (de39), elektrikli ateşleme kutusu, üst kulak ve geri getirici mili, kızak pabuçları.
# Geri tepme 0°'de 0,90, 85°'de 0,78 m (TTT30: 30,71–35,43 in; COEOM 0,797 m arada). Denge silindirlerinin kundağa bağlandığı
# yer hiçbir kaynakta görünmüyor: modellenmedi (borular beşikte).
import random
from toplar_kit import *
import toplar_kit as _K

# Küçük geometrik pah UV'yi ufalıyor (aa120): pişirme her kenara BEVEL yarıçaplı yuvarlak normal veriyor, BEV_MIN'den küçük pah
# atılır. Kitin kendi içindeki çağrılar etkilenmez.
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


BOYA = 0x4A4F51        # RAL 7021 Dunkelgrau: oyunun Alman topları (structures.ts GUN_PAINT 'ger'; aa88, aa37 aynı); topa özgü renk belgesi yok
PRIMER = 0x5C3A2E      # RAL 8012 kırmızı-kahve astar
WEAR = 0.85            # sabit bataryada bakımlı ama kullanılmış
DUST = 0x8A8478        # beton ve kıyı tozu (gri-kahve)
MUD = 0x5A5346
RUST = 0x7A3E1E
PITCH = (0.0, 1.79, -0.50)
TIP = (0.0, 0.30, 6.35)
RECOIL = (0.90, 0.78)  # geri tepme 0°'de ve 85°'de (TTT30 0,780–0,900 m değişken sayıldı; COEOM 0,797 m)
ELEV = (-3.0, 85.0)    # TM-E n353, TTT30, COEOM, de39, en
BEVEL = 0.01
SOOT = 0.8
LOD_TRIS = (18000, 3200)
TY, TZ = PITCH[1], PITCH[2]
BY = 0.30              # namlu ekseni muylunun 0,30 m üstünde

D = 0x2E3133           # koyu çelik (mekanizma, kama, dişliler)
CONC = 0x9A968C        # beton temel
GROUT = 0x8A867C       # harç yatağı
CABLE = 0x1E1F20
PROJ = 0x3A3D3F        # mermi gövdesi (boyası belirsiz: koyu çelik, structures.ts gibi)
FUZE = 0xA89A72        # saatli tapa (pirinç-alüminyum)
WOODC = 0x6E5A3E
MOTORC = 0x4A4F53      # motor gövdeleri (boyalı; boya kancası kanatlara toz ve yağ koyar)
# Elle aşınan yerlerin işaret renkleri (boyadan tek basamak farklı; boya kancası tanır)
HAND = 0x4A4F52        # el çarkı jantları, tutamak borusu, korkuluklar, kollar, tepsi kenarları
TREAD = 0x4B4F51       # platformun baklava sacı (yürünen yer)
SEATW = 0x4A5051       # oturak çanakları
rnd = random.Random(1938)

ARC_R = 0.455          # yükseliş yayının diş ucu yarıçapı (muylu ekseninde)
PIN_A = math.radians(45.0)   # yükseliş pinyonu: muylunun 45° önü-altı (sağ duvarın yuvarlak göbeği, ref 01, 11)
PIN_R = 0.52
PIN_Z, PIN_Y = TZ + PIN_R * math.sin(PIN_A), TY - PIN_R * math.cos(PIN_A)
EQX, EQY, EQR = 0.185, -0.185, 0.14  # denge silindiri borusu (beşikte: x, y', yarıçap; duvarın iç yüzüne 8 mm)
NUTS = []              # bağlama somunları (pas)


# ---------------------------------------------------------------- yardımcılar
def lerp(a, b, t):
    return a + (b - a) * t


def oil(g, p, r):
    g.oil.append((tuple(g.world(p)), r))


class Split:
    """Kitin parçasını keskin kenarlarından kopuk parçalar olarak ekler: ince kapalı levhada orta ve uzak görünüşün seyreltmesi
    iki yüzü birleştirip birini atmasın (aa57)."""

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
    """Kitin parçasını verilen yönlere bakan düz yüzleri silinmiş olarak ekler (başka parçanın içinde ya da yerde kalan gizli
    yüz). Yönler geçerli dönüşümden önceki (yerel) eksende."""

    def __init__(self, g, *dirs):
        self._g, self._dirs = g, [Vector(d).normalized() for d in dirs]

    def __getattr__(self, name):
        return getattr(self._g, name)

    def put(self, bm, *a, **k):
        bm.normal_update()
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if any(f.normal.dot(d) > 0.95 for d in self._dirs)], context='FACES')
        self._g.put(bm, *a, **k)


def nut(g, c, normal, s, h=None, col=None, cls=PAINT, washer=True, lvl=2):
    """Altıgen somun, pahsız ve alt yüzsüz (aa120: pah şeritleri ve gizli alt yüzler UV adası ekliyordu)."""
    h = h or s * 0.55
    base = h * 0.24 if washer else 0.0
    with g.at(Tr(*c) @ frame(normal)):
        d = Drop(g, (0, 0, -1))
        if washer:
            cyl(d, (0, 0, base / 2), s * 0.82, base, 'z', col, cls, n=10, lvl=lvl)
        cyl(d, (0, 0, base + h / 2), s / math.sqrt(3), h, 'z', col, cls, n=6, lvl=lvl)


def nut_ring(g, c, axis, R, n, s, col=None, cls=PAINT, a0=0.0, lvl=2, washer=False, skip=None):
    M = Tr(*c) @ frame(axis)
    nrm = tuple(M.to_3x3() @ Vector((0, 0, 1)))
    for k in range(n):
        a = a0 + 2 * math.pi * k / n
        p = tuple(M @ Vector((R * math.cos(a), R * math.sin(a), 0)))
        if skip and skip(p):
            continue
        nut(g, p, nrm, s, col=col, cls=cls, washer=washer, lvl=lvl)


def nut_line(g, p0, p1, n, normal, s, col=None, cls=PAINT, lvl=2):
    p0, p1 = Vector(p0), Vector(p1)
    for k in range(n):
        nut(g, tuple(p0.lerp(p1, k / max(1, n - 1))), normal, s, col=col, cls=cls, washer=False, lvl=lvl)


def rv(g, c, normal, r, col=None, cls=PAINT, lvl=2):
    """Yuvarlak başlı perçin: basık profil, tek UV adası (aa120j)."""
    lathe(g, (0, 0, 0), 'z', [(r, 0.0), (r * 0.6, r * 0.31), (0.0, r * 0.48)], col, cls, n=6, M=Tr(*c) @ frame(normal), lvl=lvl)


def rv_line(g, p0, p1, n, normal, r=0.011, col=None, cls=PAINT, lvl=2):
    p0, p1 = Vector(p0), Vector(p1)
    for k in range(n):
        rv(g, tuple(p0.lerp(p1, k / max(1, n - 1))), normal, r, col, cls, lvl)


def lathe_arcs(g, c, axis, prof, col=None, cls=PAINT, n=40, k=8, closed=False, pat=None, lvl=None, wc=None, a0=0.0, M=None):
    """Döner yüzey k ayrı yay parçası (UV'de içi boş halka adaları olmasın; aa57)."""
    if closed:
        prof = list(prof) + [prof[0]]
    m = max(1, n // k)
    for i in range(k):
        lathe(g, c, axis, prof, col, cls, n=m, pat=pat, lvl=lvl, wc=wc, M=M, a0=a0 + 2 * math.pi * i / k,
              a1=a0 + 2 * math.pi * (i + 1) / k)


def tube_segs(g, pts, r, col=None, cls=PAINT, n=8, lvl=None, caps=True):
    """Kıvrık boru düz parçalar hâlinde (aa57): kesit parçadan parçaya döndürülerek taşınır, dirsekte örtüşür."""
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


def poly_offset(pts, d):
    """Açık (z, y) çizgisini sol normaline d kaydırır (köşelerde gönye)."""
    out = []
    n = len(pts)
    for i in range(n):
        if i == 0 or i == n - 1:
            a, b = (pts[0], pts[1]) if i == 0 else (pts[-2], pts[-1])
            t = Vector((b[0] - a[0], b[1] - a[1])).normalized()
            m = Vector((-t.y, t.x))
        else:
            t0 = Vector((pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1])).normalized()
            t1 = Vector((pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1])).normalized()
            n0, n1 = Vector((-t0.y, t0.x)), Vector((-t1.y, t1.x))
            m = n0 + n1
            m = m / max(1e-6, m.dot(n1))
        out.append((pts[i][0] + m.x * d, pts[i][1] + m.y * d))
    return out


def band(g, pts, d, x0, x1, col=None, cls=PAINT, lvl=None, inner=None):
    """Kenar bandı: (z, y) çizgisi boyunca d enli şerit, x0..x1 kalınlıkta; gövdeye oturan yüzü (inner: yön) silinir."""
    off = poly_offset(pts, d)
    gg = Drop(g, inner) if inner else g
    plate(Split(gg, 30), list(pts) + off[::-1], [], x0, x1, 'zy', col, cls, lvl=lvl)


def arc_pts(cz, cy, r, a0, a1, n):
    return [(cz + r * math.cos(a0 + (a1 - a0) * k / n), cy + r * math.sin(a0 + (a1 - a0) * k / n)) for k in range(n + 1)]


def tag1(g, c, normal, up, w, h, rivets=True, lvl=1):
    """Künye levhası düzey 1'de, perçinleri düzey 2'de; arka yüzü silinir (aa20)."""
    old = g._lvl
    g._lvl = min(old, lvl)
    try:
        tag(Drop(g, (0, 0, -1)), c, normal, up, w, h, rivets=False, lvl=lvl)
    finally:
        g._lvl = old
    if rivets:
        with g.at(basis(c, normal, up)):
            for sx in (-1, 1):
                for sy in (-1, 1):
                    rv(g, (sx * (w / 2 - 0.007), sy * (h / 2 - 0.007), 0.003), (0, 0, 1), 0.003, 0xA8AAA6, BRIGHT, lvl=2)


def prime(y, z):
    """Beşik noktasının (y', z') dünya konumu (dinlenme duruşu)."""
    return (TY + y, TZ + z)


# ================================================================ kurulum
def build(g):
    global _G
    _G = g                 # boya kancası düzey ≥ 1 parçaların altındaki gizli dokuları bulmak için okur (contact_under)
    with g.part('base'):
        foundation(g)
        pedestal(g)
        ground_items(g)
    with g.part('yaw'):
        racer(g)
        base_frame(g)
        for s in (1, -1):
            wall(g, s)
        front_member(g)
        elev_gearbox(g)
        lower_housing(g)
        front_wheels(g)
        rear_drive(g)
        motors(g)
        receivers(g)
        socket_box(g)
        conduits(g)
        quadrant(g)
        seats(g)
        traverse_pinion(g)
        left_boxes(g)
        grab_rail(g)
        platform(g)
    with g.part('pitch'):
        cradle(g)
        elev_arc(g)
        for s in (1, -1):
            equilibrator(g, s)
            strap(g, s)
        recuperator(g)
        aframe(g)
        rammer_drive(g)
        loader(g)
    with g.part('recoil'):
        barrel(g)
        breech(g)


# ================================================================ taban
def foundation(g):
    """Beton temel: düz üst yüz, pahlı kenar (alt yüz yok: yerde); kaidenin flanşı harç yatağına oturur."""
    lathe_arcs(Drop(g, (0, -1, 0)), (0, 0, 0), 'y', [(1.50, 0.0), (1.50, 0.07), (1.47, 0.10), (1.02, 0.10)], CONC, CONCRETE,
               n=48, k=8)
    lathe_arcs(g, (0, 0, 0), 'y', [(1.02, 0.10), (1.005, 0.12), (0.95, 0.12)], GROUT, CONCRETE, n=40, k=8)


def cone_r(y):
    """Kaide konisinin y'deki yarıçapı (0,19'da 0,79 → 0,41'de 0,513)."""
    return 0.79 - (y - 0.19) / 0.22 * 0.2774


CONE_SL = math.atan2(0.2774, 0.22)     # koni yüzeyinin normalinin yataydan açısı


def cone_pt(az, y, off=0.0):
    """Koni yüzeyinde (az, y) noktası, dışa normali ve yüzey boyunca yukarı yönü."""
    n_ = Vector((math.sin(az) * math.cos(CONE_SL), math.sin(CONE_SL), math.cos(az) * math.cos(CONE_SL)))
    c = Vector((cone_r(y) * math.sin(az), y, cone_r(y) * math.cos(az))) + n_ * off
    up = (Vector((0, 1, 0)) - n_ * n_.y).normalized()
    return c, n_, up


def pedestal(g):
    """Çelik pivot kaidesi (de39 "Pivotsockel auf Betonfundamente"; ölçüler tahmin): flanş, koni, üst flanş, 12 kaburga,
    aralarında bağlama somunları, el deliği kapağı, künye, sabit dönüş dişlisi."""
    prof = [(0.935, 0.12), (0.95, 0.123), (0.95, 0.167), (0.935, 0.17), (0.84, 0.17), (0.81, 0.176), (0.79, 0.19), (cone_r(0.41), 0.41),
            (0.57, 0.41), (0.58, 0.415), (0.58, 0.445), (0.57, 0.45), (0.48, 0.45)]
    lathe_arcs(g, (0, 0, 0), 'y', prof, n=64, k=8)
    # 12 kaburga (radyal levhalar; Ry ile yerel +x = az + 90°), aralarında bağlama somunları
    for k in range(12):
        az = 2 * math.pi * k / 12
        pts = [(0.778, 0.172), (0.915, 0.17), (0.915, 0.19), (0.575, 0.408), (cone_r(0.408) - 0.012, 0.408)]
        prism(Drop(g, (0, -1, 0)), pts, -0.0125, 0.0125, 'xy', M=Ry(az))
    for k in range(12):
        az = 2 * math.pi * (k + 0.5) / 12
        p = (0.885 * math.sin(az), 0.17, 0.885 * math.cos(az))
        nut(g, p, (0, 1, 0), 0.055, washer=True, lvl=1)
        NUTS.append(p)
        with g.lvl(2):
            cyl(g, (p[0], 0.17 + 0.0073 + 0.030 + 0.012, p[2]), 0.016, 0.024, 'y', STEEL_C, STEEL, n=8, pat=P_THREAD)
    # el deliği kapağı (koni yüzünde, iki kaburganın ortasında) ve künye
    c, nrm, up = cone_pt(math.radians(45.0), 0.30)
    with g.at(Tr(*c) @ frame(nrm)):
        cyl(Drop(g, (0, 0, -1)), (0, 0, 0.008), 0.085, 0.016, 'z', n=20)
        cyl(g, (0, 0, 0.022), 0.03, 0.012, 'z', n=12, lvl=1)
    nut_ring(g, tuple(c + nrm * 0.016), tuple(nrm), 0.068, 6, 0.02, a0=0.3)
    c2, n2, up2 = cone_pt(math.radians(-15.0), 0.31, -0.0012)   # orta çizgisi 1 mm gömülü: köşeleri koniye değsin
    tag1(g, tuple(c2), tuple(n2), tuple(up2), 0.16, 0.09)
    # sabit dönüş dişlisi (dişler dışta), üst flanşın kenarında gres nipelleri
    gear_ring(g, (0, 0.475, 0), 'y', 0.62, 0.05, 96, 0.016, col=D, cls=STEEL, inner=0.48)
    for k in range(6):
        a = 2 * math.pi * (k + 0.25) / 6
        grease(g, (0.58 * math.sin(a), 0.43, 0.58 * math.cos(a)), (math.sin(a), 0, math.cos(a)), 0.009)
        oil(g, (0.60 * math.sin(a), 0.48, 0.60 * math.cos(a)), 0.05)


def ground_items(g):
    """Yerde: iki çelik boru mermi kabı ve bir mermi ahşap takozlarda (sağ arka), boş kovanlar (arka: kama sağa açılır, kovan
    geriye atılır)."""
    zc, xc = -1.95, -2.05
    for dz in (-0.42, 0.42):
        boxr(g, xc - 0.60, xc + 0.25, 0.0, 0.07, zc + dz - 0.06, zc + dz + 0.06, WOODC, WOOD, pat=P_PLANK)
    for i, dx in enumerate((-0.30, -0.08)):
        x = xc + dx
        with g.at(Tr(x, 0.07 + 0.089, zc)):
            cyl(g, (0, 0, 0), 0.085, 1.20, 'z', 0x4C5050, PAINT, n=16)
            for t in (-0.45, 0.45):
                cyl(g, (0, 0, t), 0.089, 0.03, 'z', 0x4C5050, PAINT, n=16)
            cyl(g, (0, 0, 0.615), 0.092, 0.03, 'z', 0x4C5050, PAINT, n=16)
            cyl(g, (0, 0, -0.61), 0.086, 0.02, 'z', 0x4C5050, PAINT, n=16)
            with g.lvl(1):
                for t in (-0.25, 0.25):
                    tube_segs(g, [(0.0, 0.085, t - 0.06), (0.0, 0.115, t - 0.04), (0.0, 0.115, t + 0.04), (0.0, 0.085, t + 0.06)], 0.007, STEEL_C,
                              STEEL, n=6)
            with g.lvl(2):
                lever(g, (0.0, 0.07, 0.63), (0.0, 0.10, 0.55), 0.007, None, STEEL_C, STEEL)
    # kovan gövdesi arka takoza, mermi gövdesi ön takoza yaslanır (eksen 0,5° eğik, 1 mm gömülü)
    shell(g, (xc + 0.14, 0.1299, zc - 0.50), (0, -0.00917, 1), 105, 0.769, 0.37, col_proj=PROJ, neck=0.12, fuze_col=FUZE, n=14)
    for (x, z, yaw_) in ((-0.55, -2.55, 0.4), (-0.20, -2.85, -0.9), (0.30, -2.45, 2.2), (-1.05, -2.35, 1.4), (0.75, -3.05, -0.2)):
        d = Vector((math.sin(yaw_), 0, math.cos(yaw_)))
        p = Vector((x, 0.064, z)) - d * 0.38
        with g.lvl(1):
            spent(g, p, d)


def spent(g, p, d):
    """Boş kovan (105 x 769 R): dip halkası, gövde, boyun; ağzı açık (içi koyu)."""
    M, _ = look(p, Vector(p) + Vector(d))
    with g.at(M):
        prof = [(0.0, 0.0), (0.064, 0.0), (0.064, 0.012), (0.060, 0.016), (0.061, 0.60), (0.0545, 0.66), (0.054, 0.769), (0.050, 0.769),
                (0.050, 0.70), (0.0, 0.70)]
        lathe(g, (0, 0, 0), 'z', prof, BRASS_C, BRASS, n=12)


# ================================================================ dönen kısım
def racer(g):
    """Dönüş halkası (üst kundağın bilyalı yatak bileziği, dişlinin üstünde) ve yanlarda görünen cıvatalar."""
    # alt yüzü sabit dişlinin üstünden 4 mm açık (dönerken sürtmesin)
    lathe_arcs(g, (0, 0, 0), 'y', [(0.40, 0.508), (0.555, 0.504), (0.57, 0.511), (0.57, 0.552), (0.56, 0.56), (0.40, 0.56)], n=48, k=8,
               closed=True)
    nut_ring(g, (0, 0.56, 0), 'y', 0.52, 24, 0.03, a0=0.13, skip=lambda p: abs(p[0]) < 0.42 and p[2] > -0.60)
    for k in range(4):
        a = 2 * math.pi * (k + 0.5) / 4
        grease(g, (0.57 * math.sin(a), 0.53, 0.57 * math.cos(a)), (math.sin(a), 0, math.cos(a)), 0.009)


def base_frame(g):
    """Taban çerçevesi: halkanın üstünde kalın taban levhası (arkası kamanın 85°'deki inişine açık), sağ arkada arka grubu
    taşıyan uzantı, altta takviye lamaları."""
    boxr(g, -0.39, 0.39, 0.56, 0.62, -0.58, 1.20, bev=0.015)
    boxr(g, -0.64, -0.39, 0.56, 0.62, -1.00, -0.40, bev=0.015)
    with g.lvl(1):
        for s in (1, -1):
            boxr(g, s * 0.20, s * 0.26, 0.54, 0.56, -0.30, 1.15)
        boxr(g, -0.62, -0.42, 0.54, 0.56, -0.97, -0.91)
    with g.lvl(2):
        nut_line(g, (-0.60, 0.62, -0.97), (-0.60, 0.62, -0.62), 4, (0, 1, 0), 0.022)


WALL_TOP = [(1.20, 0.66), (1.20, 1.28), (1.10, 1.38), (-0.40, 1.93)]


def wall_arc():
    r = math.hypot(-0.40 - TZ, 1.93 - TY)
    a0 = math.atan2(1.93 - TY, -0.40 - TZ)
    return arc_pts(TZ, TY, r, a0, math.pi, 8)[1:], r


def wall_outline():
    arc, r = wall_arc()
    return [(1.20, 0.62)] + WALL_TOP[1:] + arc + [(TZ - r, 0.62)], r


def wall_edge():
    arc, r = wall_arc()
    return WALL_TOP + arc + [(TZ - r, 0.66)]


def top_y(z):
    """Duvarın eğik üst kenarının z'deki yüksekliği."""
    (z0, y0), (z1, y1) = WALL_TOP[2], WALL_TOP[3]
    return lerp(y0, y1, (z0 - z) / (z0 - z1))


# Duvarın dış yüzünü örten parçalar (z0, z1, y0, y1) ve yuvarlak göbekler (z, y, r): perçinler bunların altına konmaz
COVER = {1: [(0.55, 1.23, 0.62, 1.32), (-0.57, -0.10, 0.62, 1.00), (-0.29, -0.21, 1.23, 1.31), (-0.26, -0.22, 1.00, 1.12),
             (-0.085, 0.065, 0.87, 0.96)],
         -1: [(-1.30, -0.43, 0.62, 1.48), (-0.47, 0.12, 0.62, 1.21), (0.08, 0.58, 0.62, 1.46), (0.60, 1.20, 0.84, 1.28),
              (0.29, 0.69, 1.38, 1.73), (-0.28, -0.18, 1.72, 1.82)]}
ROUND = {1: [(TZ, TY, 0.215)], -1: [(TZ, TY, 0.215), (PIN_Z, PIN_Y, 0.24)]}


def wall_free(s, z, y, m=0.03):
    for (z0, z1, y0, y1) in COVER[s]:
        if z0 - m < z < z1 + m and y0 - m < y < y1 + m:
            return False
    return all(math.hypot(z - cz, y - cy) >= r + m for (cz, cy, r) in ROUND[s])


def wall(g, s):
    """Yan duvar: 4 cm perçinli levha; dış yüzde kenar bandı, alt köşebent, dikey perçin sıraları (ref 11), muylu yatağı
    (flanşlı göbek, kapaklı)."""
    out, r = wall_outline()
    xi, xo = s * 0.35, s * 0.39
    plate(Split(g, 30), out, [], min(xi, xo), max(xi, xo), 'zy')
    edge = wall_edge()
    xb = s * 0.402
    band(g, edge, 0.06, min(xo, xb), max(xo, xb), inner=(-s, 0, 0))
    mid = poly_offset(edge, 0.03)
    with g.lvl(2):
        for i in range(len(mid) - 1):
            a, b = mid[i], mid[i + 1]
            L = math.hypot(b[0] - a[0], b[1] - a[1])
            n = max(2, int(L / 0.09) + 1)
            for k in range(n - (0 if i == len(mid) - 2 else 1)):
                t = k / (n - 1)
                zz, yy = lerp(a[0], b[0], t), lerp(a[1], b[1], t)
                if wall_free(s, zz, yy, 0.0):
                    rv(g, (xb, yy, zz), (s, 0, 0), 0.011)
    # alt köşebent (duvarı taban levhasına bağlar)
    sweep(Drop(g, (-s, 0, 0)), [(xo, 0.62, TZ - r), (xo, 0.62, 1.20)], [(0, 0), (0.06, 0), (0.06, 0.012), (0.012, 0.012), (0.012, 0.06), (0, 0.06)]
          if s > 0 else [(0, 0), (0, 0.06), (-0.012, 0.06), (-0.012, 0.012), (-0.06, 0.012), (-0.06, 0)], up=(0, 1, 0), lvl=1)
    with g.lvl(2):
        for k in range(22):
            zz = TZ - r + 0.05 + k * (1.20 - 0.05 - TZ + r - 0.05) / 21
            if wall_free(s, zz, 0.652, 0.0):
                rv(g, (xo + s * 0.012, 0.652, zz), (s, 0, 0), 0.010)
        # dikey perçin sıraları (içteki takviyeler; ref 10, 11), örtülen yerler atlanır
        for zz in (1.02, 0.78, 0.52, 0.26, 0.0, -0.26):
            ytop = top_y(zz) - 0.075
            for k in range(int((ytop - 0.70) / 0.09) + 1):
                yy = 0.70 + k * 0.09
                if wall_free(s, zz, yy):
                    rv(g, (xo, yy, zz), (s, 0, 0), 0.010)
    # muylu yatağı: flanş, gövde, kapak
    prof = [(0.20, 0.0), (0.20, 0.015), (0.152, 0.02), (0.15, 0.065), (0.12, 0.068), (0.11, 0.075), (0.0, 0.075)]
    lathe(g, (xo, TY, TZ), (s, 0, 0), prof, n=28)
    # iç yüzde yatak burcu (muylu mili içinde, 4 mm boşluklu)
    lathe(g, (xi, TY, TZ), (-s, 0, 0), [(0.079, 0.0), (0.108, 0.0), (0.108, 0.005), (0.10, 0.008), (0.079, 0.008)], n=28, closed=True)
    nut_ring(g, (xo + s * 0.015, TY, TZ), (s, 0, 0), 0.177, 8, 0.026, a0=math.pi / 8)
    with g.lvl(2):
        nut_ring(g, (xo + s * 0.075, TY, TZ), (s, 0, 0), 0.08, 6, 0.018)
    grease(g, (xo + s * 0.03, TY + 0.15, TZ), (0, 1, 0), 0.009)
    oil(g, (xo + s * 0.04, TY, TZ), 0.10)
    if s > 0:
        # künye levhası müze levhasının altında kalan yerde (ref 09: açık kutunun önü); levhanın üstünde cıvata ve somun
        tag1(g, (xo + 0.001, 0.915, -0.01), (1, 0, 0), (0, 1, 0), 0.15, 0.09)
        pin_chain(g, (xb, 1.16, 0.12), (1, 0, 0), L=0.07, r=0.007, chain=0.14)
        # açık kutunun üstünde (ref 09): kare flanşlı kısa boru ağzı, dikey kopça, somunlu cıvata
        with g.lvl(1):
            boxr(g, xo, xo + 0.01, 1.235, 1.305, -0.285, -0.215)
            lathe(g, (xo + 0.01, 1.27, -0.25), (1, 0, 0), [(0.028, 0.0), (0.028, 0.065), (0.021, 0.065), (0.021, 0.012), (0.0, 0.012)], n=16)
            for yy in (1.010, 1.095):
                boxr(g, xo, xo + 0.025, yy, yy + 0.015, -0.255, -0.225)
            boxr(g, xo + 0.015, xo + 0.025, 1.010, 1.110, -0.255, -0.225)
        with g.lvl(2):
            for (dy, dz) in ((-0.024, -0.024), (-0.024, 0.024), (0.024, -0.024), (0.024, 0.024)):
                nut(g, (xo + 0.01, 1.27 + dy, -0.25 + dz), (1, 0, 0), 0.010, washer=False)
            nut(g, (xo, 1.145, -0.105), (1, 0, 0), 0.022)
            cyl(g, (xo + 0.0175, 1.145, -0.105), 0.006, 0.01, 'x', D, STEEL, n=6)
            rv(g, (xo, 1.165, -0.18), (1, 0, 0), 0.009)


def front_member(g):
    """Ön kuşak: iki duvar arasında kutu kiriş, önde iki kaldırma kulağı."""
    boxr(g, -0.35, 0.35, 0.62, 1.28, 1.07, 1.20, bev=0.015)
    with g.lvl(1):
        for s in (1, -1):
            prism(g, [(1.20, 1.12), (1.25, 1.12), (1.25, 1.22), (1.20, 1.26)], s * 0.16, s * 0.20, 'zy')
    with g.lvl(2):
        for s in (1, -1):
            cyl(g, (s * 0.18, 1.18, 1.228), 0.022, 0.05, 'x', D, STEEL, n=10)
        nut_line(g, (-0.27, 1.20, 1.20), (0.27, 1.20, 1.20), 6, (0, 0, 1), 0.026)
        nut_line(g, (-0.27, 0.70, 1.20), (0.27, 0.70, 1.20), 6, (0, 0, 1), 0.026)


# ---------------------------------------------------------------- sağ taraf (Richtanlage)
def elev_gearbox(g):
    """Yükseliş dişli kutusu: sağ duvarda Ø 0,45 flanşlı yuvarlak göbek (ref 01, 05, 10, 11), içinde pinyonun mili; pinyon beşiğin
    yayıyla muylunun 45° önü-altında kavraşır."""
    c = (-0.39, PIN_Y, PIN_Z)
    prof = [(0.225, 0.0), (0.225, 0.022), (0.195, 0.026), (0.19, 0.085), (0.17, 0.10), (0.09, 0.118), (0.07, 0.125), (0.07, 0.15),
            (0.055, 0.155), (0.0, 0.155)]
    lathe(g, c, (-1, 0, 0), prof, n=36)
    nut_ring(g, (-0.39 - 0.022, PIN_Y, PIN_Z), (-1, 0, 0), 0.208, 12, 0.026)
    with g.lvl(2):
        nut_ring(g, (-0.39 - 0.155, PIN_Y, PIN_Z), (-1, 0, 0), 0.045, 4, 0.016, a0=math.pi / 4)
        # yağ doldurma tapası (üstte) ve seviye tapası (önde)
        cyl(g, (-0.47, PIN_Y + 0.195, PIN_Z), 0.022, 0.03, 'y', D, STEEL, n=6)
        cyl(g, (-0.47, PIN_Y, PIN_Z + 0.195), 0.018, 0.026, 'z', D, STEEL, n=6)
    grease(g, (-0.39 - 0.155, PIN_Y + 0.03, PIN_Z), (-1, 0, 0), 0.009)
    oil(g, (-0.54, PIN_Y, PIN_Z), 0.06)
    with g.lvl(1):
        # diş uçları yayın diş uçlarından 2 mm açık: pinyon dönmüyor, yükselişte iç içe girmesin
        gear_ring(g, (0.0, PIN_Y, PIN_Z), 'x', 0.063, 0.05, 12, 0.014, col=D, cls=STEEL, inner=0.02)
        cylp(g, (-0.012, PIN_Y, PIN_Z), (-0.35, PIN_Y, PIN_Z), 0.028, D, STEEL, n=12)


def lower_housing(g):
    """Göbeğin altında orta dişli kutusu (ref 05: sağ yan tek parça kalın gövde): dönüş mili ve yükseliş dişlileri; kapak levhası,
    cıvatalar, boşaltma tapası."""
    boxr(g, -0.53, -0.39, 0.62, 1.19, -0.45, 0.10, bev=0.02)
    with g.lvl(1):
        boxr(g, -0.545, -0.53, 0.68, 1.13, -0.40, 0.05)
    with g.lvl(2):
        nut_line(g, (-0.545, 1.11, -0.37), (-0.545, 1.11, 0.02), 6, (-1, 0, 0), 0.02)
        nut_line(g, (-0.545, 0.70, -0.37), (-0.545, 0.70, 0.02), 6, (-1, 0, 0), 0.02)
        nut_line(g, (-0.545, 0.81, -0.385), (-0.545, 1.00, -0.385), 3, (-1, 0, 0), 0.02)
        nut_line(g, (-0.545, 0.81, 0.035), (-0.545, 1.00, 0.035), 3, (-1, 0, 0), 0.02)
        cyl(g, (-0.55, 0.78, -0.18), 0.026, 0.02, 'x', D, STEEL, n=6)
    grease(g, (-0.46, 1.19, -0.40), (0, 1, 0), 0.008)


def wheel_boss(g, x, y, z, R, L):
    """El çarkı milinin flanşlı yatak gövdesi (ref 05: çarklar kutudan çıkan yuvarlak gövdelere oturur), flanşta altı somun."""
    lathe(g, (x, y, z), (-1, 0, 0), [(R + 0.004, 0.0), (R + 0.004, 0.01), (R - 0.012, 0.014), (R - 0.016, L - 0.006), (0.03, L), (0.0, L)],
          n=24, lvl=1)
    with g.lvl(2):
        nut_ring(g, (x - 0.01, y, z), (-1, 0, 0), R - 0.004, 6, 0.012, a0=math.pi / 6)


def front_wheels(g):
    """Ön el çarkı grubu (yükseliş: iki hız; TTT30, COEOM): dişli kutusu (aşağı, pinyon kutusuna iner), iki el çarkı, vites kolu."""
    boxr(g, -0.56, -0.39, 0.62, 1.44, 0.10, 0.56, bev=0.02)
    with g.lvl(1):
        boxr(g, -0.575, -0.56, 0.90, 1.40, 0.14, 0.52)
    wheel_boss(g, -0.575, 1.30, 0.26, 0.058, 0.046)
    wheel_boss(g, -0.575, 1.07, 0.43, 0.062, 0.046)
    # ön grupla bağlantı kutusu arasında cıvatalı dikme (ref 05); üstü veri alıcılarının braketine dayanır
    boxr(g, -0.53, -0.39, 0.62, 1.40, 0.565, 0.615, bev=0.012)
    with g.lvl(2):
        nut_line(g, (-0.53, 0.70, 0.59), (-0.53, 1.34, 0.59), 7, (-1, 0, 0), 0.018)
    for (yy, zz) in ((1.30, 0.26), (1.07, 0.43)):
        cylp(g, (-0.575, yy, zz), (-0.665, yy, zz), 0.014, D, STEEL, n=10)
    handwheel(g, (-0.64, 1.30, 0.26), (-1, 0, 0), 0.15, spokes=3, rim_col=HAND, lvl=1)
    handwheel(g, (-0.63, 1.07, 0.43), (-1, 0, 0), 0.12, spokes=5, rim_col=HAND, lvl=1)
    with g.lvl(2):
        nut_line(g, (-0.575, 1.38, 0.16), (-0.575, 1.38, 0.50), 4, (-1, 0, 0), 0.02)
        nut_line(g, (-0.575, 0.92, 0.16), (-0.575, 0.92, 0.50), 4, (-1, 0, 0), 0.02)
        nut_line(g, (-0.575, 1.03, 0.16), (-0.575, 1.27, 0.16), 3, (-1, 0, 0), 0.02)
        nut_line(g, (-0.575, 1.03, 0.50), (-0.575, 1.27, 0.50), 3, (-1, 0, 0), 0.02)
        nut_line(g, (-0.56, 0.66, 0.14), (-0.56, 0.66, 0.52), 4, (-1, 0, 0), 0.02)
        lever(g, (-0.575, 1.20, 0.13), (-0.67, 1.26, 0.06), 0.009, 0.018, STEEL_C, STEEL)
    grease(g, (-0.475, 1.44, 0.30), (0, 1, 0), 0.008)
    oil(g, (-0.60, 1.30, 0.26), 0.05)


def rear_drive(g):
    """Arka grup (dönüş): duvarın arkasına uzanan kalın dişli kutusu (taban uzantısına oturur), iki el çarkı, vites kolu, arkada
    muayene kapağı."""
    boxr(g, -0.66, -0.39, 0.62, 1.46, -1.30, -0.45, bev=0.025)
    with g.lvl(1):
        boxr(g, -0.675, -0.66, 0.68, 1.40, -1.24, -0.52)
        boxr(g, -0.60, -0.45, 0.70, 1.00, -1.315, -1.30)
    wheel_boss(g, -0.675, 1.28, -1.10, 0.058, 0.06)
    wheel_boss(g, -0.675, 1.06, -0.84, 0.062, 0.06)
    for (yy, zz) in ((1.28, -1.10), (1.06, -0.84)):
        cylp(g, (-0.675, yy, zz), (-0.785, yy, zz), 0.014, D, STEEL, n=10)
    handwheel(g, (-0.76, 1.28, -1.10), (-1, 0, 0), 0.15, spokes=3, rim_col=HAND, lvl=1)
    handwheel(g, (-0.75, 1.06, -0.84), (-1, 0, 0), 0.12, spokes=5, rim_col=HAND, lvl=1)
    with g.lvl(2):
        nut_line(g, (-0.675, 1.38, -1.20), (-0.675, 1.38, -0.56), 6, (-1, 0, 0), 0.02)
        nut_line(g, (-0.675, 0.70, -1.20), (-0.675, 0.70, -0.56), 6, (-1, 0, 0), 0.02)
        nut_line(g, (-0.675, 0.80, -1.22), (-0.675, 1.28, -1.22), 4, (-1, 0, 0), 0.02)
        nut_line(g, (-0.675, 0.80, -0.54), (-0.675, 1.10, -0.54), 3, (-1, 0, 0), 0.02)
        lever(g, (-0.675, 1.20, -0.60), (-0.77, 1.27, -0.55), 0.009, 0.018, STEEL_C, STEEL)
        nut_line(g, (-0.59, 0.71, -1.315), (-0.46, 0.71, -1.315), 3, (0, 0, -1), 0.018)
        nut_line(g, (-0.59, 0.99, -1.315), (-0.46, 0.99, -1.315), 3, (0, 0, -1), 0.018)
    grease(g, (-0.52, 1.46, -0.90), (0, 1, 0), 0.008)
    oil(g, (-0.74, 1.28, -1.10), 0.05)


def motors(g):
    """Yükseliş motoru (1,5 kW, uzun, arka kutunun üstünde) ve dönüş motoru (1,1 kW, arka kutunun arkasında enine): kaburgalı
    gövde, kapaklar, uç kutusu ve kablo borusu."""
    c = Vector((-0.53, 1.575, -0.74))
    lathe(g, (c.x, c.y, 0), 'z', [(0.0, -1.105), (0.07, -1.10), (0.10, -1.085), (0.105, -1.075), (0.105, -1.06), (0.115, -1.05),
                                   (0.115, -0.44), (0.105, -0.43), (0.09, -0.415), (0.0, -0.41)], MOTORC, n=32)
    with g.lvl(1):
        for k in range(7):
            cyl(g, (c.x, c.y, -0.98 + k * 0.075), 0.122, 0.018, 'z', MOTORC, n=32)
        for zz in (-0.95, -0.55):
            boxr(g, c.x - 0.09, c.x + 0.09, 1.46, 1.49, zz - 0.04, zz + 0.04)
        cylp(g, (c.x, c.y, -0.41), (c.x, c.y, -0.33), 0.045, D, STEEL, n=12)
        cylp(g, (c.x, c.y, -0.33), (-0.47, 1.52, -0.26), 0.035, D, STEEL, n=10)
        boxr(g, c.x - 0.06, c.x + 0.06, 1.68, 1.75, -0.80, -0.66)
        # ön flanş (motor flanşla bağlanır)
        cyl(g, (c.x, c.y, -0.44), 0.125, 0.02, 'z', MOTORC, n=32)
    with g.lvl(2):
        nut_ring(g, (c.x, c.y, -0.43), (0, 0, 1), 0.116, 8, 0.012, a0=math.pi / 8)
        for zz in (-0.95, -0.55):
            for sx in (-1, 1):
                nut(g, (c.x + sx * 0.07, 1.49, zz), (0, 1, 0), 0.018, washer=False)
        tube_segs(g, [(c.x, 1.75, -0.73), (c.x, 1.78, -0.73), (c.x + 0.07, 1.76, -0.68), (-0.40, 1.62, -0.64)], 0.012, CABLE, RUBBER, n=6)
        tag1(g, (c.x - 0.116, c.y, -0.62), (-1, 0, 0), (0, 1, 0), 0.08, 0.05)
    m = Vector((-0.55, 1.21, -1.40))
    lathe(g, (0, m.y, m.z), 'x', [(0.0, -0.405), (0.085, -0.40), (0.10, -0.39), (0.10, -0.70), (0.09, -0.71), (0.06, -0.72), (0.0, -0.725)],
          MOTORC, n=28)
    with g.lvl(1):
        for k in range(4):
            cyl(g, (-0.45 - k * 0.07, m.y, m.z), 0.106, 0.016, 'x', MOTORC, n=28)
        boxr(g, -0.62, -0.50, 1.31, 1.36, -1.46, -1.34)
    with g.lvl(2):
        tube_segs(g, [(-0.56, 1.36, -1.40), (-0.56, 1.40, -1.40), (-0.56, 1.44, -1.34), (-0.56, 1.46, -1.26)], 0.012, CABLE, RUBBER, n=6)


def dial(g, x0, yc, zc, needle):
    """Veri alıcısı kadranı: yuvarlak gövde, camlı kadran (ibreler pişirmede), ön kenarın üst yarısında dışa uzanan siperlik
    (ref 05)."""
    lathe(g, (x0, yc, zc), (-1, 0, 0), [(0.0, 0.0), (0.082, 0.0), (0.082, 0.085), (0.088, 0.09), (0.088, 0.115), (0.0, 0.115)], n=28)
    gauge(g, (x0 - 0.116, yc, zc), (-1, 0, 0), (0, 1, 0), 0.066, depth=0.006, needle=needle)
    with g.lvl(1):
        xm, rm = x0 - 0.1425, 0.0915
        pts = [(xm, yc + rm * math.sin(a), zc + rm * math.cos(a)) for a in [math.pi * k / 12 for k in range(13)]]
        sweep(g, pts, [(-0.0035, -0.0275), (0.0035, -0.0275), (0.0035, 0.0275), (-0.0035, 0.0275)], up=(1, 0, 0))
    with g.lvl(2):
        # kadranın çevresinde lamba halkası (ref 05: delikli görünen yüz; ibreyi izleyen göstergeler)
        for k in range(16):
            a = 2 * math.pi * (k + 0.5) / 16
            cyl(g, (x0 - 0.1165, yc + 0.0805 * math.sin(a), zc + 0.0805 * math.cos(a)), 0.0042, 0.003, 'x', GLASS_C, GLASS, n=6)


def receivers(g):
    """Veri alıcıları (ref 01, 05, 10: her el çarkı grubunun üstünde bir kadran): ön grubun üstünde ortak braket, siperlikli kadran
    ve arkasında dışa bakan kaburgalı silindir gövde (ref 01'de yan yana iki yuvarlak; ref 05'te kadranın arkasındaki silindir,
    işlevi belirsiz); arka grubun üstünde braketli ikinci kadran (ref 05, 10)."""
    with g.lvl(1):
        prism(g, [(0.31, 1.538), (0.67, 1.538), (0.67, 1.495), (0.31, 1.40)], -0.52, -0.39, 'zy')
    dial(g, -0.395, 1.62, 0.58, 2.4)
    yc, zc = 1.62, 0.40
    lathe(g, (-0.395, yc, zc), (-1, 0, 0), [(0.0, 0.0), (0.072, 0.0), (0.072, 0.012), (0.066, 0.016), (0.066, 0.115), (0.072, 0.12),
                                           (0.072, 0.135), (0.05, 0.142), (0.03, 0.142), (0.03, 0.15), (0.0, 0.15)], n=28)
    with g.lvl(1):
        for k in range(4):
            cyl(g, (-0.395 - 0.035 - k * 0.022, yc, zc), 0.0735, 0.008, 'x', n=28)
        boxr(g, -0.50, -0.44, yc + 0.06, yc + 0.095, zc - 0.035, zc + 0.035)
    with g.lvl(2):
        nut_ring(g, (-0.395 - 0.135, yc, zc), (-1, 0, 0), 0.058, 4, 0.012, a0=math.pi / 4)
        cyl(g, (-0.47, yc + 0.103, zc), 0.012, 0.016, 'y', D, STEEL, n=8)
        tube_segs(g, [(-0.47, yc + 0.111, zc), (-0.47, yc + 0.13, zc), (-0.45, yc + 0.12, zc - 0.09), (-0.43, 1.545, 0.315)], 0.009, CABLE, RUBBER, n=6)
    # arka kadran (arka kutunun üstünde, motorun arkasında)
    with g.lvl(1):
        boxr(g, -0.62, -0.47, 1.46, 1.53, -1.29, -1.14)
    dial(g, -0.50, 1.605, -1.215, 0.9)
    with g.lvl(2):
        nut_line(g, (-0.60, 1.53, -1.27), (-0.49, 1.53, -1.27), 2, (0, 1, 0), 0.014)
        tube_segs(g, [(-0.495, 1.62, -1.215), (-0.45, 1.62, -1.215), (-0.42, 1.56, -1.18), (-0.41, 1.465, -1.12)], 0.009, CABLE, RUBBER, n=6)


def socket_box(g):
    """Dört prizli bağlantı kutusu (veri ve güç kabloları; ref 05): sağ önde, menteşeli kapak, altta dört priz (ikisinde fiş ve
    kablo duvardaki rakora, ikisinde zincirli kapak)."""
    boxr(g, -0.60, -0.39, 0.86, 1.26, 0.62, 1.18, bev=0.02)
    with g.lvl(1):
        boxr(g, -0.615, -0.60, 0.89, 1.23, 0.65, 1.15)
        for k in range(4):
            zz = 0.70 + k * 0.13
            cyl(g, (-0.50, 0.835, zz), 0.034, 0.05, 'y', D, STEEL, n=12)
            cyl(g, (-0.50, 0.806, zz), 0.038, 0.012, 'y', D, STEEL, n=12)
    with g.lvl(2):
        hinge(g, (-0.615, 1.235, 0.90), 'z', 0.010, 0.44, knuckles=3)
        for zz in (0.68, 1.12):
            nut_line(g, (-0.615, 0.92, zz), (-0.615, 1.20, zz), 4, (-1, 0, 0), 0.012)
        for yy in (0.92, 1.20):
            nut_line(g, (-0.615, yy, 0.79), (-0.615, yy, 1.01), 3, (-1, 0, 0), 0.012)
        for zz in (0.72, 1.08):
            lever(g, (-0.62, 0.92, zz), (-0.64, 0.90, zz), 0.006, 0.012, STEEL_C, STEEL)
        for k in (1, 2):
            zz = 0.70 + k * 0.13
            cyl(g, (-0.50, 0.77, zz), 0.036, 0.06, 'y', D, STEEL, n=12)
            tube_segs(g, [(-0.50, 0.74, zz), (-0.50, 0.70, zz), (-0.46, 0.68, zz - 0.04), (-0.405, 0.74, zz - 0.08)], 0.015, CABLE, RUBBER, n=8)
            cyl(g, (-0.398, 0.74, zz - 0.08), 0.024, 0.02, 'x', D, STEEL, n=8)
        for k in (0, 3):
            zz = 0.70 + k * 0.13
            cyl(g, (-0.50, 0.794, zz), 0.040, 0.012, 'y', D, STEEL, n=12)
            tube_segs(g, [(-0.46, 0.80, zz), (-0.45, 0.78, zz + 0.02), (-0.455, 0.76, zz + 0.04)], 0.0025, STEEL_C, STEEL, n=4)


def conduits(g):
    """Sağ duvarda çelik kablo boruları (ref 05): bağlantı kutusundan veri alıcılarına; kelepçeli."""
    with g.lvl(1):
        tube_segs(g, [(-0.45, 1.26, 0.70), (-0.45, 1.62, 0.70), (-0.45, 1.62, 0.665)], 0.013, n=8)
    with g.lvl(2):
        for yy in (1.32, 1.46):
            boxr(g, -0.465, -0.40, yy - 0.012, yy + 0.012, 0.685, 0.715)
        # bağlantı kutusunun üstünden veri alıcılarının braketine iki kablo (ref 05: kutunun üstünde kablo demeti)
        tube_segs(g, [(-0.50, 1.255, 1.05), (-0.50, 1.30, 0.95), (-0.50, 1.36, 0.76), (-0.50, 1.49, 0.64)], 0.011, CABLE, RUBBER, n=6)
        tube_segs(g, [(-0.555, 1.255, 1.00), (-0.555, 1.31, 0.90), (-0.54, 1.40, 0.66), (-0.51, 1.475, 0.58)], 0.011, CABLE, RUBBER, n=6)


def quadrant(g):
    """Sağ arka üstte kollu yay (ref 01, 05, 07; işlevi belirsiz): motorun üstünde ayaklı göbek, yarım yay lama, kol ve topuz;
    öne uzanan bağlantı çubuğu muylu göbeğinin dışından duvardaki kulağa."""
    hx, hy, hz = -0.47, 1.86, -0.92
    with g.lvl(1):
        cylp(g, (hx, 1.65, hz), (hx, hy, hz), 0.022, n=10)
        cyl(g, (hx, hy, hz), 0.035, 0.05, 'x', n=14)
        pts = [(hx, hy + 0.20 * math.sin(a), hz + 0.20 * math.cos(a)) for a in [math.radians(15 + 150 * k / 12) for k in range(13)]]
        sweep(g, pts, [(-0.02, -0.006), (0.02, -0.006), (0.02, 0.006), (-0.02, 0.006)], up=(1, 0, 0))
        for a in (math.radians(15), math.radians(165)):
            cylp(g, (hx, hy, hz), (hx, hy + 0.20 * math.sin(a), hz + 0.20 * math.cos(a)), 0.009, n=6)
        a = math.radians(70)
        cylp(g, (hx - 0.03, hy, hz), (hx - 0.03, hy + 0.25 * math.sin(a), hz + 0.25 * math.cos(a)), 0.011, HAND, n=8)
        sphere(g, (hx - 0.03, hy + 0.26 * math.sin(a), hz + 0.26 * math.cos(a)), 0.02, BLACK_C, BLACK, n=10, m=5)
        cylp(g, (hx, hy - 0.02, hz + 0.03), (-0.50, 1.83, -0.88), 0.012, STEEL_C, STEEL, n=8)
        cylp(g, (-0.50, 1.83, -0.88), (-0.50, 1.77, -0.23), 0.012, STEEL_C, STEEL, n=8)
        boxr(g, -0.51, -0.39, 1.74, 1.80, -0.26, -0.20)
    with g.lvl(2):
        cyl(g, (-0.50, 1.77, -0.23), 0.016, 0.03, 'x', STEEL_C, STEEL, n=8)


def seats(g):
    """Nişancı oturakları: salıncak kollarında yuvarlak sac çanak (ref 05, 10); kol kutudaki menteşeden dışa ve aşağı çıkar,
    ucunda kelepçeli dikme."""
    for (hx, hy, hz, path, post_p) in ((-0.56, 0.80, 0.30, [(-0.80, 0.67, 0.28)], (-0.92, 0.60, 0.26)),
                                       (-0.675, 0.80, -0.74, [(-0.90, 0.67, -0.88)], (-1.02, 0.60, -0.96))):
        with g.lvl(1):
            boxr(g, hx - 0.04, hx + 0.005, hy - 0.06, hy + 0.06, hz - 0.05, hz + 0.05)
            cyl(g, (hx - 0.06, hy, hz), 0.022, 0.12, 'y', D, STEEL, n=10)
            tube_segs(g, [(hx - 0.06, hy - 0.02, hz)] + path + [post_p], 0.022, n=10)
            cylp(g, post_p, (post_p[0], 0.665, post_p[2]), 0.025, n=10)
            cyl(g, (post_p[0], 0.62, post_p[2]), 0.034, 0.04, 'y', n=10)
        with g.lvl(2):
            lever(g, (post_p[0] + 0.034, 0.62, post_p[2]), (post_p[0] + 0.09, 0.60, post_p[2] + 0.04), 0.006, 0.012, STEEL_C, STEEL)
        seat(g, (post_p[0], 0.68, post_p[2]), math.pi / 2, w=0.34, d=0.30, col=SEATW, lvl=1)


def traverse_pinion(g):
    """Dönüş pinyonu sağ önde, sabit dişliyle kavraşır; üstünde ön kutuya bağlı küçük dişli kutusu."""
    az = math.atan2(-0.70, 0.71)
    rp = 0.62 + 0.045 + 0.003      # diş uçları sabit dişlinin diş uçlarından 3 mm açık (pinyon dönmediği için iç içe girmesin)
    px, pz = rp * math.sin(az), rp * math.cos(az)
    gear_ring(g, (px, 0.475, pz), 'y', 0.045, 0.05, 12, 0.012, col=D, cls=STEEL, inner=0.012)
    cyl(g, (px, 0.51, pz), 0.02, 0.02, 'y', D, STEEL, n=10)
    boxr(g, -0.56, -0.39, 0.52, 0.62, 0.36, 0.58, bev=0.015)
    with g.lvl(2):
        nut_line(g, (-0.56, 0.57, 0.39), (-0.56, 0.57, 0.55), 3, (-1, 0, 0), 0.02)
    oil(g, (px, 0.48, pz), 0.06)


# ---------------------------------------------------------------- sol taraf
def open_box(g, x0, x1, y0, y1, z0, z1, t=0.015):
    """Açık kutu: taban ve üç duvar (dördüncüsü kundak duvarı), ince levhalar keskin kenarlarından ayrık."""
    sg = Split(g, 30)
    boxr(sg, x0, x1, y0, y0 + t, z0, z1)
    boxr(sg, x0, x1, y0, y1, z0, z0 + t)
    boxr(sg, x0, x1, y0, y1, z1 - t, z1)
    boxr(sg, x1 - t, x1, y0, y1, z0, z1)


def left_boxes(g):
    """Sol önde iki ağızlı kutu (üstte geniş yarık, altta iki kare ağız; ref 02, 04, 09) ve önünde delikli dar levha; arkada
    alçakta üstü açık kutu (ref 04, 09). İşlevleri belirsiz."""
    x0, x1, y0, y1, z0, z1 = 0.39, 0.60, 0.66, 1.30, 0.55, 1.15
    sg = Split(g, 30)
    ops = [(0.61, 1.13, 1.09, 1.24), (0.61, 0.72, 0.835, 1.08), (0.865, 0.72, 1.09, 1.08)]
    plate(sg, [(z0, y0), (z1, y0), (z1, y1), (z0, y1)], [rrect(a, b, c, d, 0.02, 2) for (a, b, c, d) in ops], x1 - 0.02, x1, 'zy')
    boxr(sg, x0, x1 - 0.02, y1 - 0.02, y1, z0, z1)
    boxr(sg, x0, x1 - 0.02, y0, y0 + 0.02, z0, z1)
    boxr(sg, x0, x1 - 0.02, y0, y1, z0, z0 + 0.02)
    boxr(sg, x0, x1 - 0.02, y0, y1, z1 - 0.02, z1)
    boxr(sg, x0 + 0.015, x1 - 0.02, 1.09, 1.11, z0, z1)
    boxr(sg, x0 + 0.015, x1 - 0.02, y0, 1.09, 0.835, 0.865)
    boxr(sg, x0, x0 + 0.015, y0, y1, z0, z1)
    with g.lvl(1):
        # ağızların dışa kalkık çerçeveleri
        for (za, ya, zb, yb) in ops:
            for (p0, p1) in (((za, ya - 0.005), (zb, ya - 0.005)), ((za, yb + 0.005), (zb, yb + 0.005)), ((za - 0.005, ya), (za - 0.005, yb)),
                             ((zb + 0.005, ya), (zb + 0.005, yb))):
                cylp(g, (x1 + 0.006, p0[1], p0[0]), (x1 + 0.006, p1[1], p1[0]), 0.007, n=6)
        # öndeki delikli dar levha (ref 02)
        plate(Split(g, 30), [(1.15, 0.70), (1.22, 0.70), (1.22, 1.26), (1.15, 1.26)], [circle(1.185, 0.84, 0.014, 10), circle(1.185, 0.98, 0.014, 10),
                                                                                    circle(1.185, 1.12, 0.014, 10)], x1 - 0.012, x1, 'zy')
    with g.lvl(2):
        nut_line(g, (x1, 1.28, 0.58), (x1, 1.28, 1.12), 6, (1, 0, 0), 0.02)
        nut_line(g, (x1, 0.68, 0.58), (x1, 0.68, 1.12), 6, (1, 0, 0), 0.02)
    # üstü açık kutu
    open_box(g, 0.39, 0.62, 0.66, 0.98, -0.55, -0.12)
    with g.lvl(2):
        nut_line(g, (0.62, 0.945, -0.51), (0.62, 0.945, -0.16), 4, (1, 0, 0), 0.02)
        boxr(g, 0.395, 0.605, 0.675, 0.69, -0.535, -0.135, 0x3A3A36, CANVAS, pat=P_WEAVE)
    with g.lvl(1):
        # üst kenarda yuvarlak dudak (ref 09: kalın, kıvrık kenar)
        tube_segs(g, [(0.389, 0.978, -0.1275), (0.6125, 0.978, -0.1275), (0.6125, 0.978, -0.5425), (0.389, 0.978, -0.5425)], 0.011, n=8)
        # dış yüzün önünde göbekli kol (ref 09): göbek, aşağı sarkan yassı kol, ucunda boyuna tutamak
        cyl(g, (0.63, 0.79, -0.26), 0.042, 0.02, 'x', n=16)
        cyl(g, (0.6475, 0.79, -0.26), 0.022, 0.015, 'x', n=12)
        boxr(g, 0.64, 0.652, 0.61, 0.79, -0.276, -0.244)
        cylp(g, (0.656, 0.622, -0.295), (0.656, 0.622, -0.225), 0.009, HAND, n=8)
    with g.lvl(2):
        nut(g, (0.655, 0.79, -0.26), (1, 0, 0), 0.016, washer=False)


def grab_rail(g):
    """Sol duvarın eğik üst kenarı boyunca tutamak borusu (ref 02, 09): kenarın 8 cm altında, üç ayakla duvara."""
    za, zb = -0.22, 0.85
    ya, yb = top_y(za) - 0.08, top_y(zb) - 0.08
    with g.lvl(1):
        cylp(g, (0.46, ya, za), (0.46, yb, zb), 0.016, HAND, n=10)
        for (zz, yy) in ((za, ya), (zb, yb)):
            sphere(g, (0.46, yy, zz), 0.019, HAND, n=10, m=5)
        for zz in (-0.17, 0.32, 0.80):
            yy = top_y(zz) - 0.08
            cylp(g, (0.395, yy, zz), (0.46, yy, zz), 0.013, n=8)
            boxr(g, 0.39, 0.405, yy - 0.04, yy + 0.04, zz - 0.035, zz + 0.035)


def platform(g):
    """Sol platform (de39: tapa makinesinin önünde; ref 03, 04): baklava sac, kenar köşebentleri, taban çerçevesinden iki kol,
    altında kirişler, korkuluklar tutamak borusuna."""
    x0, x1, z0, z1 = 0.70, 1.22, -0.55, 0.85
    boxr(Split(g, 30), x0, x1, 0.43, 0.46, z0, z1, TREAD, pat=P_TREAD)
    with g.lvl(1):
        for (p0, p1) in (((x1, z0), (x1, z1)), ((x0, z0), (x1, z0)), ((x0, z1), (x1, z1))):
            sweep(Drop(g, (0, 1, 0)), [(p0[0], 0.43, p0[1]), (p1[0], 0.43, p1[1])], [(-0.02, 0), (0.02, 0), (0.02, -0.035), (-0.02, -0.035)],
                  up=(0, 1, 0))
        for zz in (-0.40, 0.70):
            boxr(g, 0.39, 0.74, 0.56, 0.62, zz - 0.03, zz + 0.03)
            boxr(g, 0.70, 0.74, 0.43, 0.56, zz - 0.03, zz + 0.03)
            boxr(g, 0.74, x1 - 0.03, 0.395, 0.43, zz - 0.025, zz + 0.025)
            prism(g, [(0.74, 0.43), (0.74, 0.54), (0.86, 0.43)], zz - 0.008, zz + 0.008, 'xy')
    with g.lvl(2):
        for zz in (-0.40, 0.70):
            nut_line(g, (0.45, 0.62, zz - 0.015), (0.45, 0.62, zz + 0.015), 2, (0, 1, 0), 0.02)
            nut_line(g, (0.74, 0.50, zz - 0.015), (0.74, 0.50, zz + 0.015), 2, (1, 0, 0), 0.018)
        # baklava sacı alttaki köşebentlere bağlayan havşa başlı cıvatalar (ref 09)
        for xx in (x0 + 0.03, x1 - 0.02):
            rv_line(g, (xx, 0.46, z0 + 0.04), (xx, 0.46, z1 - 0.04), 10, (0, 1, 0), 0.009)
        for zz in (z0 + 0.02, z1 - 0.02):
            rv_line(g, (x0 + 0.13, 0.46, zz), (x1 - 0.12, 0.46, zz), 4, (0, 1, 0), 0.009)
    for (zz, zt) in ((-0.30, -0.12), (0.78, 0.74)):
        yt = top_y(zt) - 0.08
        tube_segs(g, [(1.18, 0.46, zz), (1.18, 1.00, zz), (1.10, 1.14, lerp(zz, zt, 0.3)), (0.80, 1.30, lerp(zz, zt, 0.7)), (0.475, yt, zt)],
                  0.015, HAND, PAINT, n=10, lvl=1)
        with g.lvl(2):
            cyl(g, (1.18, 0.466, zz), 0.03, 0.012, 'y', n=10)


# ================================================================ beşik
def cradle(g):
    """Wiegentrog: arkada kamanın altında alçak gövde ve iki muylu yanağı, önde U oluk; üstte kılavuz raylar (de39
    "Führungsschiene"), muylu milleri."""
    boxr(g, -0.22, 0.22, -0.06, 0.06, -0.36, 0.20, bev=0.015)
    # oluğun ince uzun levhaları keskin kenarlarından ayrık: uzak görünüşün seyreltmesi yan duvarı düzleştirip dış yüzünü atıyordu
    # (oluğun kara içi görünüyordu)
    sg = Split(g, 30)
    boxr(sg, -0.20, 0.20, -0.04, 0.0, 0.18, 2.36)
    for s in (1, -1):
        boxr(sg, s * 0.165, s * 0.20, 0.0, 0.135, 0.18, 2.36)
        boxr(sg, s * 0.125, s * 0.175, 0.135, 0.19, 0.30, 2.34, BRIGHT_C, BRIGHT)
    boxr(sg, -0.165, 0.165, 0.0, 0.125, 2.33, 2.36)
    boxr(sg, -0.165, 0.165, 0.06, 0.125, 0.18, 0.21)
    oil(g, (0.15, 0.17, 1.0), 0.10)
    oil(g, (-0.15, 0.17, 1.6), 0.10)
    cheek = [(0.34, 0.06), (0.34, -0.03), (0.12, -0.12), (0.0, -0.15), (-0.12, -0.13), (-0.24, -0.06), (-0.33, 0.0), (-0.33, 0.06)]
    for s in (1, -1):
        prism(Split(g, 30), cheek, min(s * 0.225, s * 0.30), max(s * 0.225, s * 0.30), 'zy')
        cyl(g, (s * 0.31, 0.0, 0.0), 0.10, 0.02, 'x', n=24)
        # muylu mili duvarın iç yüzündeki burcun içinde biter (duvar levhası delinmiyor; dış yatak kapağı ayrı)
        cylp(g, (s * 0.30, 0.0, 0.0), (s * 0.346, 0.0, 0.0), 0.075, D, STEEL, n=20)
        with g.lvl(2):
            nut_ring(g, (s * 0.32, 0.0, 0.0), (s, 0, 0), 0.085, 6, 0.018)
            rv_line(g, (s * 0.30, 0.03, -0.30), (s * 0.30, 0.03, 0.30), 7, (s, 0, 0), 0.009)
    with g.lvl(2):
        for s in (1, -1):
            nut_line(g, (s * 0.20, 0.07, 0.40), (s * 0.20, 0.07, 2.25), 12, (s, 0, 0), 0.022)
    grease(g, (0.0, -0.06, -0.10), (0, -1, 0), 0.009)
    for s in (1, -1):
        for zz in (0.70, 1.40, 2.10):
            grease(g, (s * 0.20, 0.10, zz), (s, 0, 0), 0.008)


def psi_phi(psi_deg):
    """Muylu çevresinde 'aşağıdan öne' açı (ψ) → kitin x eksenli çerçevesindeki açı."""
    p = math.radians(psi_deg)
    return math.atan2(-math.cos(p), -math.sin(p))


def elev_arc(g):
    """Yükseliş yayı (de39: "Unten am Wiegentrog war der Zahnbogen"; ref 03): muylu merkezli dişli yay, ψ −42…+50° (pinyon
    muylunun 45° önü-altında, −3…85° boyunca kavraşır), gövde levhası (iki hafifletme delikli) beşiğin altına."""
    a0, a1 = psi_phi(50.0), psi_phi(-42.0)
    gear_sector(g, (0, 0, 0), 'x', ARC_R, 0.05, a0, a1, 34, 0.03, col=D, cls=STEEL, web=0.355)
    web = [(0.42, -0.04)] + [(0.36 * math.sin(math.radians(p)), -0.36 * math.cos(math.radians(p))) for p in range(50, -43, -6)] + \
          [(0.36 * math.sin(math.radians(-42)), -0.36 * math.cos(math.radians(-42))), (-0.30, -0.04)]
    holes = [circle(0.12, -0.20, 0.05, 14), circle(-0.10, -0.21, 0.045, 14)]
    plate(Split(g, 30), web, holes, -0.016, 0.016, 'zy')
    with g.lvl(2):
        for p in (-30, 0, 30):
            r = 0.385
            for s in (1, -1):
                rv(g, (s * 0.025, -r * math.cos(math.radians(p)), r * math.sin(math.radians(p))), (s, 0, 0), 0.009)
    oil(g, (0.0, -0.44, 0.0), 0.08)


def equilibrator(g, s):
    """Yaylı denge silindiri borusu (de39 "je ein Ausgleicher in einem Rohr"): bilezikli boru, arka kubbe ve braket, flanşlı
    sekizgen ön kapak (ref 01, 05), iki eyer kelepçe oluğa."""
    x = s * EQX
    R = EQR
    lathe(g, (x, EQY, 0), 'z', [(0.0, 0.405), (0.085, 0.41), (0.118, 0.43), (R, 0.46), (R, 2.28), (R + 0.03, 2.28), (R + 0.03, 2.30),
                                (R - 0.03, 2.30)], n=32)
    with g.lvl(1):
        for zz in (1.00, 1.66):
            cyl(g, (x, EQY, zz), R + 0.006, 0.035, 'z', n=32)
    cyl(g, (x, EQY, 2.41), R + 0.012, 0.22, 'z', n=8, r2=R - 0.02, M=Rz(math.pi / 8))
    cyl(g, (x, EQY, 2.535), 0.045, 0.03, 'z', D, STEEL, n=12)
    with g.lvl(2):
        nut_ring(g, (x, EQY, 2.28), (0, 0, -1), R + 0.015, 8, 0.018, a0=math.pi / 8)
        grease(g, (x, EQY + 0.06, 2.52), (0, 0, 1), 0.008)
    boxr(g, s * 0.13, s * 0.25, -0.10, -0.04, 0.30, 0.48)
    for zz in (0.62, 2.10):
        with g.lvl(1):
            torus(g, (x, EQY, zz), 'z', R + 0.007, 0.007, n=32, m=6)
        boxr(g, x - 0.05, x + 0.05, EQY + R - 0.01, -0.04, zz - 0.035, zz + 0.035)


def strap(g, s):
    """Geri getiriciyi denge silindirine bağlayan lama kol (ref 02, 04, 05, 09): üstte topuzlu, oluğun dışından iner."""
    zz = 1.66
    pts = [(s * 0.10, BY + 0.38, zz), (s * 0.19, BY + 0.27, zz), (s * 0.19, 0.20, zz), (s * 0.215, 0.14, zz), (s * 0.215, 0.0, zz),
           (s * 0.19, EQY + EQR + 0.004, zz)]
    with g.lvl(1):
        tube_segs(g, pts, 0.014, n=8)
        sphere(g, (s * 0.10, BY + 0.40, zz), 0.024, n=10, m=5)


def recuperator(g):
    """Geri getirici (hidropnömatik; namlunun üstünde): arka flanş taşıyıcının ön yüzünde, kubbeli ön kapak ve dolum tıpası,
    ortada kelepçe (lama kolların bağlandığı)."""
    yc = BY + 0.32
    lathe(g, (0, yc, 0), 'z', [(0.15, 0.90), (0.15, 0.925), (0.12, 0.93), (0.12, 2.06), (0.135, 2.065), (0.135, 2.09), (0.105, 2.09),
                               (0.08, 2.115), (0.04, 2.135), (0.0, 2.14)], n=36)
    cyl(g, (0, yc, 1.66), 0.128, 0.05, 'z', n=36)
    with g.lvl(2):
        nut_ring(g, (0, yc, 2.09), (0, 0, 1), 0.12, 8, 0.018, a0=math.pi / 8)
        nut_ring(g, (0, yc, 0.925), (0, 0, 1), 0.138, 10, 0.02)
        cyl(g, (0.0, yc + 0.03, 2.128), 0.014, 0.016, 'z', BRASS_C, BRASS, n=6)
        for s in (1, -1):
            nut(g, (s * 0.128, yc, 1.66), (s, 0, 0), 0.02, washer=False)


def aframe(g):
    """A biçimli geri getirici taşıyıcısı (de39 "Vorholerträger in der Form eines A"): iki eğik bacak oluğun dış yanına
    cıvatalı, aradaki gövde (geri getiricinin arka odası, milin geçtiği delik), tepede kaldırma yuvalı kutu (ref 02, 04, 09),
    arka yüzde salmastra."""
    for s in (1, -1):
        b0, b1, t0, t1 = s * 0.20, s * 0.26, s * 0.135, s * 0.195
        P = [(b0, 0.0, 0.46), (b1, 0.0, 0.46), (b1, 0.0, 0.98), (b0, 0.0, 0.98),
             (t0, 0.745, 0.56), (t1, 0.745, 0.56), (t1, 0.745, 0.90), (t0, 0.745, 0.90)]
        hexa(Split(g, 30), P)
        with g.lvl(2):
            nut_line(g, (s * 0.2565, 0.04, 0.52), (s * 0.2565, 0.04, 0.92), 4, (s, 0.087, 0), 0.024)
            for zz in (0.60, 0.86):
                rv_line(g, (s * 0.2495, 0.12, zz), (s * 0.1989, 0.70, zz), 6, (s, 0.087, 0), 0.010)
        # bacağın dış yüzünde dört cıvatalı muayene kapağı (ref 09)
        nrm, upv = (s * 0.996, 0.087, 0.0), (-s * 0.087, 0.996, 0.0)
        with g.at(basis((s * (0.26 - 0.065 * 0.50 / 0.745), 0.50, 0.73), nrm, upv)):
            box(Drop(g, (0, 0, -1)), (0, 0, 0.004), (0.15, 0.115, 0.008), bev=0.0, lvl=1)
            with g.lvl(2):
                for sx in (-1, 1):
                    for sy in (-1, 1):
                        nut(g, (sx * 0.058, sy * 0.040, 0.008), (0, 0, 1), 0.014, washer=False)
    yc = BY + 0.32
    plate(g, [(-0.165, 0.47), (0.165, 0.47), (0.165, 0.745), (-0.165, 0.745)], [circle(0.0, yc, 0.04, 12)], 0.54, 0.92, 'xy')
    plate(g, [(0.54, 0.745), (0.92, 0.745), (0.92, 0.875), (0.54, 0.875)], [rrect(0.67, 0.775, 0.79, 0.845, 0.012, 2)], -0.20, 0.20, 'zy')
    with g.lvl(2):
        nut_line(g, (0.20, 0.86, 0.58), (0.20, 0.86, 0.88), 4, (1, 0, 0), 0.02)
        nut_line(g, (-0.20, 0.86, 0.58), (-0.20, 0.86, 0.88), 4, (-1, 0, 0), 0.02)
        rv_line(g, (-0.15, 0.875, 0.57), (0.15, 0.875, 0.57), 5, (0, 1, 0), 0.009)
        rv_line(g, (-0.15, 0.875, 0.89), (0.15, 0.875, 0.89), 5, (0, 1, 0), 0.009)
    lathe(g, (0, yc, 0), 'z', [(0.04, 0.475), (0.085, 0.475), (0.085, 0.54), (0.04, 0.54)], n=20, closed=True)
    with g.lvl(2):
        nut_ring(g, (0, yc, 0.475), (0, 0, -1), 0.066, 6, 0.016)
    grease(g, (0.0, 0.875, 0.60), (0, 1, 0), 0.008)


def rammer_drive(g):
    """İtici (Ansetzer) motoru ve dişli kutusu taşıyıcının arka üstünde (de39; ref 01, 03, 05, 09): motor z boyunca, arkada dişli
    kutusu; sola mil ve açılı dişli kutusu, onun arkasında itici kovanı (ref 03'teki uzun silindir)."""
    my = 0.83
    lathe(g, (0.04, my, 0), 'z', [(0.0, 0.08), (0.075, 0.08), (0.075, 0.535), (0.065, 0.545), (0.0, 0.545)], MOTORC, n=24)
    with g.lvl(1):
        for k in range(5):
            cyl(g, (0.04, my, 0.16 + k * 0.08), 0.082, 0.016, 'z', MOTORC, n=24)
        boxr(g, -0.01, 0.09, my + 0.07, my + 0.115, 0.20, 0.34)
        cyl(g, (0.04, my + 0.135, 0.27), 0.016, 0.04, 'y', D, STEEL, n=8)
    boxr(g, -0.08, 0.18, 0.70, 0.92, -0.32, 0.08, bev=0.015)
    with g.lvl(1):
        # dişli kutusunun kapağı ve motor flanşı
        boxr(g, -0.06, 0.16, 0.92, 0.932, -0.30, 0.06)
        cyl(g, (0.04, my, 0.09), 0.085, 0.02, 'z', MOTORC, n=24)
    with g.lvl(2):
        nut_line(g, (-0.08, 0.90, -0.28), (-0.08, 0.90, 0.04), 4, (-1, 0, 0), 0.018)
        nut_line(g, (0.18, 0.90, -0.28), (0.18, 0.90, 0.04), 4, (1, 0, 0), 0.018)
        nut_line(g, (-0.05, 0.932, -0.28), (0.15, 0.932, -0.28), 3, (0, 1, 0), 0.016)
        nut_line(g, (-0.05, 0.932, 0.04), (0.15, 0.932, 0.04), 3, (0, 1, 0), 0.016)
        nut_ring(g, (0.04, my, 0.10), (0, 0, 1), 0.075, 6, 0.014, a0=math.pi / 6)
        tube_segs(g, [(0.04, my + 0.155, 0.27), (0.04, my + 0.18, 0.27), (0.12, my + 0.16, 0.40), (0.165, 0.82, 0.55)], 0.011, CABLE, RUBBER, n=6)
        tag1(g, (0.04 - 0.0755, my, 0.44), (-1, 0, 0), (0, 1, 0), 0.055, 0.035)
        cyl(g, (0.04, 0.70, -0.12), 0.02, 0.015, 'y', D, STEEL, n=6)
    cylp(g, (0.18, 0.79, -0.15), (0.30, 0.79, -0.15), 0.026, D, STEEL, n=12)
    with g.lvl(1):
        cyl(g, (0.24, 0.79, -0.15), 0.038, 0.05, 'x', n=14)
    boxr(g, 0.30, 0.42, 0.68, 0.86, -0.22, -0.08, bev=0.015)
    with g.lvl(2):
        nut_line(g, (0.42, 0.84, -0.20), (0.42, 0.84, -0.10), 2, (1, 0, 0), 0.016)
        nut_line(g, (0.42, 0.70, -0.20), (0.42, 0.70, -0.10), 2, (1, 0, 0), 0.016)
        grease(g, (0.36, 0.86, -0.15), (0, 1, 0), 0.008)
    oil(g, (0.05, 0.70, -0.12), 0.06)


LX = 0.47              # dolum oluğunun ve tepsideki merminin ekseni (x; y' = BY)
CH_R, CH_T = 0.074, 0.006      # oluğun dış yarıçapı ve sac kalınlığı (iç 0,068: kovan dip halkası 0,064)
BX0, BX1, BY0, BY1, BZ0, BZ1 = 0.37, 0.62, 0.228, 0.68, -0.80, -0.24   # tapa ayar makinesinin gövdesi
RX, RY = 0.36, 0.73    # itici kovanının ekseni


def channel(g, x, z0, z1, zs):
    """Dolum oluğu (Ladeschale; ref 03, 04, 09): yarım boru taban (z0..z1), zs'nin arkasında iki yan levha ve üstte dışa kıvrık
    dudak (elle tutulur), altında eyerler."""
    r, t = CH_R, CH_T
    lathe(Split(g, 30), (x, BY, 0), 'z', [(r - t, z0), (r, z0), (r, z1), (r - t, z1)], n=16, closed=True, a0=math.pi, a1=2 * math.pi)
    for sx in (-1, 1):
        xa, xb = x + sx * (r - t), x + sx * r
        boxr(Split(g, 30), min(xa, xb), max(xa, xb), BY, 0.43, z0, zs)
        with g.lvl(1):
            boxr(g, min(xb, xb + sx * 0.022), max(xb, xb + sx * 0.022), 0.424, 0.43, z0, zs, HAND)
    with g.lvl(1):
        for zz in (z0 + 0.12, (z0 + zs) / 2, z1 - 0.10):
            sad = [(x - 0.06, 0.226), (x + 0.06, 0.226)] + [(x + u, BY - math.sqrt((r - 0.004) ** 2 - u ** 2)) for u in (0.06, 0.03, 0.0, -0.03, -0.06)]
            prism(g, sad, zz - 0.025, zz + 0.025, 'xy')
        # yan levhaların dış yüzünde dikey takviyeler
        for zz in (z0 + 0.20, (z0 + zs) / 2 + 0.05):
            for sx in (-1, 1):
                xb = x + sx * r
                boxr(g, min(xb, xb + sx * 0.012), max(xb, xb + sx * 0.012), BY - 0.02, 0.424, zz - 0.015, zz + 0.015)
    with g.lvl(2):
        for sx in (-1, 1):
            rv_line(g, (x + sx * (r + 0.001), 0.40, z0 + 0.05), (x + sx * (r + 0.001), 0.40, zs - 0.04), 7, (sx, 0, 0), 0.006)


def loader(g):
    """Dolum düzeni ateş anında solda (TTT30: tapa 1. tepside ayarlanır, 2. tepsi geri tepmeden sonra kamanın arkasına döner;
    de39: Stellschale, Ladeschale; görünüşü ref 03, 04, 09): sol yanağın arkasındaki kulağa cıvatalı şasi; üstünde uzun dolum
    oluğu, önünün üstünde dış yanı pencereli tapa ayar makinesi gövdesi (içinde ayar başı), tepesinde gösterge kutusu ve dirsekli
    nişan dürbünü; gövdenin iç üst kenarında itici kovanı (arkada el çarkı); oluğun arkasında dip dayanağı levhası, altında
    salıncak tamburu; olukta tatbikat mermisi."""
    # kulak (sol yanağın arkası, kamanın yanında)
    plate(Split(g, 30), [(-0.33, 0.06), (-0.06, 0.06), (-0.10, 0.42), (-0.33, 0.42)], [circle(-0.21, 0.24, 0.06, 14)], 0.24, 0.30, 'zy')
    with g.lvl(2):
        nut_line(g, (0.30, 0.10, -0.31), (0.30, 0.38, -0.31), 4, (1, 0, 0), 0.02)
        cyl(g, (0.30, 0.24, -0.21), 0.07, 0.012, 'x', D, STEEL, n=16)
    # şasi levhası ve altında kaburgalar
    boxr(Split(g, 30), 0.24, 0.64, 0.20, 0.228, -1.46, -0.33)
    with g.lvl(1):
        for xx in (0.26, 0.45, 0.63):
            boxr(g, xx - 0.01, xx + 0.01, 0.17, 0.20, -1.42, -0.40)
        # dış kenarda U profil kiriş (ref 03: oluğun altında kalın kiriş)
        sweep(Drop(g, (-1, 0, 0)), [(0.64, 0.214, -1.46), (0.64, 0.214, -0.33)], [(0.0, -0.06), (0.03, -0.06), (0.03, -0.05), (0.01, -0.05),
                                                                                  (0.01, 0.05), (0.03, 0.05), (0.03, 0.06), (0.0, 0.06)],
              up=(0, 1, 0))
    with g.lvl(2):
        nut_line(g, (0.63, 0.228, -1.40), (0.63, 0.228, -0.40), 6, (0, 1, 0), 0.018)
        nut_line(g, (0.27, 0.228, -1.40), (0.27, 0.228, -0.40), 6, (0, 1, 0), 0.018)
    # dolum oluğu: yarım boru gövdenin içine dek (ayar başının arkası), yan levhalar gövdenin arkasında
    channel(g, LX, -1.43, -0.43, BZ0)
    # tapa ayar makinesi gövdesi: dış yan pencereli (ref 04, 09), alt yüzü şasiye oturur
    sg = Split(g, 30)
    plate(sg, [(BZ0, BY0), (BZ1, BY0), (BZ1, BY1), (BZ0, BY1)], [rrect(-0.66, 0.27, -0.34, 0.56, 0.025, 3)], BX1 - 0.012, BX1, 'zy')
    boxr(sg, BX0, BX0 + 0.012, BY0, BY1, BZ0, BZ1)
    boxr(sg, BX0, BX1, BY1 - 0.012, BY1, BZ0, BZ1)
    dx_ = math.sqrt(CH_R ** 2 - (BY - BY0) ** 2)
    al, ar = math.atan2(BY0 - BY, -dx_), math.atan2(BY0 - BY, dx_)
    notch = [(LX + CH_R * math.cos(a), BY + CH_R * math.sin(a)) for a in [al + (-math.pi - al) * k / 4 for k in range(5)]]
    notch += [(LX - CH_R, 0.43), (LX + CH_R, 0.43)]
    notch += [(LX + CH_R * math.cos(a), BY + CH_R * math.sin(a)) for a in [ar * k / 4 for k in range(5)]]
    plate(sg, [(BX0, BY0)] + notch + [(BX1, BY0), (BX1, BY1), (BX0, BY1)], [], BZ0, BZ0 + 0.012, 'xy')
    boxr(sg, BX0, BX1, BY0, BY1, BZ1 - 0.012, BZ1)
    with g.lvl(1):
        # pencerenin dışa kalkık çerçevesi, üst kapak levhası, kenar köşebentleri
        for (p0, p1) in (((-0.665, 0.265), (-0.335, 0.265)), ((-0.665, 0.565), (-0.335, 0.565)), ((-0.665, 0.265), (-0.665, 0.565)),
                         ((-0.335, 0.265), (-0.335, 0.565))):
            cylp(g, (BX1 + 0.006, p0[1], p0[0]), (BX1 + 0.006, p1[1], p1[0]), 0.007, n=6)
        boxr(g, BX0 + 0.02, BX1 - 0.02, BY1, BY1 + 0.012, BZ0 + 0.03, BZ1 - 0.20)
    with g.lvl(2):
        nut_line(g, (BX0 + 0.035, BY1 + 0.012, BZ0 + 0.06), (BX1 - 0.035, BY1 + 0.012, BZ0 + 0.06), 4, (0, 1, 0), 0.016)
        nut_line(g, (BX0 + 0.035, BY1 + 0.012, BZ1 - 0.23), (BX1 - 0.035, BY1 + 0.012, BZ1 - 0.23), 4, (0, 1, 0), 0.016)
        nut_line(g, (BX1, BY0 + 0.04, BZ0 + 0.03), (BX1, BY1 - 0.04, BZ0 + 0.03), 4, (1, 0, 0), 0.014)
        nut_line(g, (BX1, BY0 + 0.04, BZ1 - 0.03), (BX1, BY1 - 0.04, BZ1 - 0.03), 4, (1, 0, 0), 0.014)
        tag1(g, (BX1 + 0.001, 0.62, -0.50), (1, 0, 0), (0, 1, 0), 0.10, 0.05)
    # ayar başı (merminin burnunu alır; gövdenin ön duvarına bağlı), içte pencereden görünür
    lathe(g, (LX, BY, 0), 'z', [(0.0, -0.255), (0.04, -0.29), (0.065, -0.42), (0.085, -0.42), (0.085, -0.27), (0.075, -0.255), (0.0, -0.255)],
          D, STEEL, n=24)
    with g.lvl(1):
        cyl(g, (LX, BY, -0.40), 0.09, 0.02, 'z', D, STEEL, n=24)
    # elle ayar krankı (gövdenin ön yüzünde) ve gösterge kutusu tepede
    with g.lvl(1):
        crank(g, (0.55, 0.45, BZ1), (0, 0, 1), 0.06, D, STEEL, ang=-0.6)
    boxr(g, 0.46, 0.58, BY1, BY1 + 0.075, -0.44, -0.30, bev=0.012)
    with g.lvl(1):
        gauge(g, (0.581, BY1 + 0.04, -0.37), (1, 0, 0), (0, 1, 0), 0.026, depth=0.016, needle=1.4)
        cylp(g, (0.50, BY1 + 0.075, -0.37), (0.50, BY1 + 0.115, -0.37), 0.009, STEEL_C, STEEL, n=8)
        sphere(g, (0.50, BY1 + 0.122, -0.37), 0.014, BLACK_C, BLACK, n=10, m=5)
    # dirsekli nişan dürbünü (ref 04, 09: gövdenin arka üstünde; göz merceği arkaya bakar) ve önündeki koruma yayı
    sx_, sz_ = 0.56, -0.72
    cyl(g, (sx_, BY1 + 0.02, sz_), 0.04, 0.03, 'y', n=14)
    cylp(g, (sx_, BY1 + 0.035, sz_), (sx_, BY1 + 0.13, sz_), 0.024, n=14)
    boxr(g, sx_ - 0.032, sx_ + 0.032, BY1 + 0.12, BY1 + 0.175, sz_ - 0.05, sz_ + 0.07, bev=0.012)
    cylp(g, (sx_, BY1 + 0.148, sz_ + 0.07), (sx_, BY1 + 0.148, sz_ + 0.10), 0.022, n=14)
    cylp(g, (sx_, BY1 + 0.148, sz_ - 0.05), (sx_, BY1 + 0.148, sz_ - 0.12), 0.017, n=12)
    with g.lvl(1):
        lathe(g, (sx_, BY1 + 0.148, 0), 'z', [(0.017, sz_ - 0.12), (0.024, sz_ - 0.13), (0.026, sz_ - 0.15), (0.019, sz_ - 0.15), (0.016, sz_ - 0.13)],
              BLACK_C, RUBBER, n=12, closed=True)
        cyl(g, (sx_, BY1 + 0.148, sz_ + 0.101), 0.018, 0.002, 'z', GLASS_C, GLASS, n=12)
        tube_segs(g, [(0.60, BY1 + 0.005, -0.30), (0.60, BY1 + 0.13, -0.42), (0.60, BY1 + 0.15, -0.55), (0.60, BY1 + 0.10, -0.66),
                      (0.60, BY1 + 0.005, -0.70)], 0.009, n=6)
    with g.lvl(2):
        nut_ring(g, (sx_, BY1 + 0.035, sz_), (0, 1, 0), 0.032, 4, 0.012, a0=math.pi / 4)
        cyl(g, (sx_ + 0.033, BY1 + 0.148, sz_ + 0.01), 0.011, 0.012, 'x', D, STEEL, n=8)
    # itici kovanı: açılı kutunun arkasından dip levhasına; bilezikler, arkada el çarkı (ref 03)
    cylp(g, (RX, RY, -0.22), (RX, RY, -1.43), 0.05, n=24)
    with g.lvl(1):
        for zz in (-0.36, -0.85, -1.20):
            cyl(g, (RX, RY, zz), 0.057, 0.03, 'z', n=24)
        boxr(g, RX - 0.03, RX + 0.03, BY1, RY - 0.04, -0.36 - 0.03, -0.36 + 0.03)
        cylp(g, (RX, RY, -1.46), (RX, RY, -1.52), 0.012, D, STEEL, n=8)
    handwheel(g, (RX, RY, -1.52), (0, 0, -1), 0.085, spokes=3, rim_col=HAND, lvl=1)
    with g.lvl(2):
        for zz in (-0.85, -1.20):
            for sx in (-1, 1):
                nut(g, (RX + sx * 0.057, RY, zz), (sx, 0, 0), 0.014, washer=False)
        grease(g, (RX, RY + 0.05, -0.60), (0, 1, 0), 0.008)
    oil(g, (RX, RY - 0.05, -1.0), 0.06)
    # dip dayanağı levhası (oluğun arkası; itici kovanının arka yatağı yukarı uzanır)
    end = [(0.24, 0.20), (0.64, 0.20), (0.64, 0.40), (0.62, 0.43), (0.58, 0.45), (0.43, 0.45), (0.425, 0.74), (0.41, 0.785), (0.36, 0.80),
           (0.31, 0.785), (0.295, 0.74), (0.29, 0.45), (0.25, 0.43), (0.24, 0.40)]
    prism(Split(g, 30), end, -1.46, -1.43, 'xy')
    with g.lvl(2):
        for xx in (0.30, 0.44, 0.58):
            nut(g, (xx, 0.24, -1.46), (0, 0, -1), 0.018, washer=False)
        nut_line(g, (0.33, 0.66, -1.46), (0.39, 0.66, -1.46), 2, (0, 0, -1), 0.016)
    # merminin dibini tutan iki kanca (yan levhaların üstünden) ve oluk kolları
    with g.lvl(1):
        for zz in (-1.22, -0.98):
            for sx in (-1, 1):
                tube_segs(g, [(LX + sx * CH_R, 0.43, zz), (LX + sx * 0.066, 0.405, zz), (LX + sx * 0.046, 0.362, zz)], 0.007, STEEL_C, STEEL, n=6)
    with g.lvl(2):
        for (zz, a) in ((-1.30, 0.5), (-1.06, -0.3), (-0.88, 0.2)):
            p0 = (LX + CH_R + 0.022, 0.428, zz)
            lever(g, p0, (p0[0] + 0.05, 0.50, zz + 0.06 * a), 0.008, 0.016, STEEL_C, STEEL)
    # tatbikat mermisi olukta (burnu ayar başında)
    with g.lvl(1):
        shell(g, (LX, BY, -1.405), (0, 0, 1), 105, 0.769, 0.37, col_proj=PROJ, neck=0.12, fuze_col=FUZE, n=16)
    # salıncak tamburu (şasinin altında, arkada): iki askı levhası, tambur, üstünde sarılı tel
    for zz in (-1.312, -1.080):
        prism(g, [(0.49, 0.20), (0.61, 0.20), (0.585, 0.09), (0.515, 0.09)], zz, zz + 0.012, 'xy')
    cyl(g, (0.55, 0.10, -1.19), 0.09, 0.22, 'z', n=24)
    with g.lvl(1):
        for sz in (-1, 1):
            cyl(g, (0.55, 0.10, -1.19 + sz * 0.10), 0.097, 0.02, 'z', n=24)
        cyl(g, (0.55, 0.10, -1.19), 0.02, 0.27, 'z', D, STEEL, n=8)
    with g.lvl(2):
        for k in range(4):
            torus(g, (0.55, 0.10, -1.25 + k * 0.04), 'z', 0.093, 0.004, STEEL_C, STEEL, n=24, m=4)
        lever(g, (0.64, 0.24, -0.62), (0.70, 0.21, -0.66), 0.010, 0.022, STEEL_C, STEEL)
        tube_segs(g, [(0.50, BY0 + 0.02, BZ1 + 0.01), (0.40, 0.235, -0.19), (0.32, 0.20, -0.17), (0.305, 0.12, -0.14)], 0.009, CABLE, RUBBER, n=6)
    grease(g, (0.55, 0.19, -1.19), (0, 1, 0), 0.008)


# ================================================================ namlu
def barrel(g):
    """Namlu: gömlek (arka bilezik, basamak halkası), ince tüp, ağızda hafif şişkinlik; ağız freni yok. Kızak pabuçları."""
    prof = [(0.0, 0.15), (0.165, 0.15), (0.165, 0.24), (0.157, 0.25), (0.155, 0.80), (0.152, 3.28), (0.163, 3.29), (0.163, 3.38), (0.15, 3.40),
            (0.10, 3.47), (0.094, 3.48), (0.087, 6.27), (0.090, 6.285), (0.090, 6.335), (0.087, TIP[2]), (0.0525, TIP[2]), (0.0525, 6.10),
            (0.0, 6.10)]
    lathe(g, (0, BY, 0), 'z', prof, n=48)
    for s in (1, -1):
        boxr(g, s * 0.125, s * 0.165, 0.193, 0.26, 1.20, 1.80, D, STEEL)
    with g.lvl(2):
        # gömleğin arka bileziğinde kilit vidaları
        for k in range(8):
            a = 2 * math.pi * (k + 0.5) / 8
            if math.sin(a) > -0.5:
                nut(g, (0.165 * math.cos(a), BY + 0.165 * math.sin(a), 0.195), (math.cos(a), math.sin(a), 0), 0.02, washer=False)
    oil(g, (0.0, BY - 0.15, 0.30), 0.08)


def breech(g):
    """Kama halkası ve sağa açılan yatay sürgülü kama (de39 "nach rechts öffnender Flachkeilverschluss"): kama arka yüzde
    görünür, sağda çıkıntısı ve kolu; üst kulak ve geri getirici mili; sol üstte elektrikli ateşleme kutusu."""
    boxr(g, -0.22, 0.22, 0.10, 0.50, -0.22, 0.15, bev=0.02)
    boxr(g, -0.22, 0.22, 0.42, 0.50, -0.30, -0.21, bev=0.015)
    boxr(g, -0.22, 0.22, 0.10, 0.18, -0.30, -0.21, bev=0.015)
    boxr(g, 0.18, 0.22, 0.17, 0.43, -0.30, -0.21)
    # kama (koyu çelik), sağda 5 cm çıkıntı
    boxr(g, -0.27, 0.18, 0.18, 0.42, -0.30, -0.06, D, STEEL)
    cyl(g, (0.0, BY, -0.305), 0.03, 0.012, 'z', BRIGHT_C, BRIGHT, n=14)
    oil(g, (0.0, BY, -0.30), 0.12)
    # kama kolu (sağ): mil göbeği ve aşağı-geri kol, topuz
    cyl(g, (-0.285, BY, -0.18), 0.035, 0.03, 'x', D, STEEL, n=14)
    lever(g, (-0.305, BY, -0.18), (-0.305, 0.12, -0.33), 0.016, 0.028, D, STEEL)
    # üst kulak ve geri getirici mili (parlak)
    boxr(g, -0.06, 0.06, 0.50, 0.66, -0.10, 0.12, bev=0.015)
    cylp(g, (0.0, BY + 0.32, 0.0), (0.0, BY + 0.32, 1.55), 0.034, BRIGHT_C, BRIGHT, n=14)
    with g.lvl(2):
        cyl(g, (0.0, BY + 0.32, 0.12), 0.05, 0.02, 'z', D, STEEL, n=6)
    # ateşleme kutusu (sol üst) ve kablo rakoru
    boxr(g, 0.08, 0.20, 0.50, 0.565, -0.26, -0.06, bev=0.015)
    with g.lvl(2):
        cyl(g, (0.20, 0.535, -0.16), 0.016, 0.02, 'x', D, STEEL, n=8)
        nut_line(g, (0.22, 0.46, -0.18), (0.22, 0.46, 0.10), 3, (1, 0, 0), 0.026)
        nut_line(g, (-0.22, 0.46, -0.18), (-0.22, 0.46, 0.10), 3, (-1, 0, 0), 0.026)
        tag1(g, (0.221, 0.30, -0.03), (1, 0, 0), (0, 1, 0), 0.10, 0.06)


# ================================================================ doku kancası
_SH8 = ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1))


def _np():
    import numpy
    return numpy


def _dil(m):
    out = m.copy()
    for sh in _SH8:
        out |= _np().roll(m, sh, (0, 1))
    return out


def _spread(src, A, B, region, iters):
    """src dokularının değerini region içindeki öbür dokulara halka halka, komşu ortalamasıyla yayar (aa120)."""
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
    """Gizli dokunun ortam gölgesi (aa120): başka parçanın altında kalan yüz pişirmede kara çıkar, orta ve uzak görünüşte üstteki
    ince parça çökünce açığa çıkar; parça yokmuş gibi doldurulur."""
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


_G = None


def contact_under(P, hid):
    """Gizli dokulardan düzey ≥ 1 bir parçanın içinde kalanlar (kapak levhası, kaburga, bilezik, diş, somun altı): normal boyunca
    atılan ışın ilk olarak düzey ≥ 1 bir yüze arkasından çarpıyorsa doku o parçanın altındadır. Uzak (ya da orta) görünüşte o parça
    silinince yüz açığa çıkıyor; kuytu sayılıp pas ve kir benekleriyle boyanmasın (ilk pişirmede sağdaki dört kutu kapağının yeri,
    motor kaburgaları ve A bacağı kapakları uzakta kara benekliydi). Oyuktaki gizli doku (namlu içi, kutu ağızları) ışınla karşıdaki
    duvarın ön yüzüne çarpar: dokunulmaz. Döner: maske ve maskedeki her doku için (satır sırasıyla) ışının parçadan çıktığı nokta
    ve ışının yönü."""
    np = _np()
    from mathutils.bvhtree import BVHTree
    g = _G
    if g is None or not hid.any():
        return np.zeros_like(hid), []
    bvh = BVHTree.FromPolygons([tuple(v) for v in g.V], [tuple(f) for f in g.F])
    lv = g.flvl
    idx = np.nonzero(hid)
    cols = [a[idx].tolist() for a in (P.x, P.y, P.z, P.nx, P.ny, P.nz)]
    out = np.zeros(len(cols[0]), bool)
    hits = []
    for i, (a, b, c, d, e, f) in enumerate(zip(*cols)):
        n = Vector((d, e, f))
        if n.length < 0.5:
            continue
        n.normalize()
        loc, nrm, fi, dist = bvh.ray_cast(Vector((a, b, c)) + n * 0.0005, n, 0.30)
        if fi is not None and lv[fi] >= 1 and nrm.dot(n) > 0.0:
            out[i] = True
            hits.append((loc.x, loc.y, loc.z, n.x, n.y, n.z))
    m = np.zeros_like(hid)
    m[idx] = out
    return m, hits


def cover_values(P, und, hits, vis):
    """Örten parçanın dış yüzündeki ortam gölgesi: ışının çıktığı noktaya en yakın açık doku (normali aynı yöne bakan, 2 cm içinde).
    Uzak görünüşte yüz, üstündeki parça nasıl göründüyse öyle görünür: kapak yerinde açık yüz, dişli çemberin dibinde dişlerin
    gölgesi (ikinci pişirmede sabit 0,80 / 0,92 dişlerin izini açık zikzak yapıyordu). Bulunamazsa 0,80 / 0,92."""
    np = _np()
    from mathutils.kdtree import KDTree
    iu = np.flatnonzero(und)
    ao = np.full(len(iu), 0.80, np.float32)
    aos = np.full(len(iu), 0.92, np.float32)
    if not len(iu):
        return iu, ao, aos, 0
    iv = np.flatnonzero(vis)
    X, Y, Z = P.x.ravel(), P.y.ravel(), P.z.ravel()
    NX, NY, NZ = P.nx.ravel(), P.ny.ravel(), P.nz.ravel()
    kd = KDTree(len(iv))
    for k, co in enumerate(zip(X[iv].tolist(), Y[iv].tolist(), Z[iv].tolist())):
        kd.insert(co, k)
    kd.balance()
    AOf, AOSf = P.AO.ravel(), P.AOS.ravel()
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


def flatten_hidden(P, und):
    """Koşucunun kenar yuvarlatma haritası (Bevel) başka parçaya değen gizli yüzde bozuk çıkıyor (arka kutunun kapağının altı ve
    dişli çemberin dibi: kenar değeri 1, normal yüzeye yatık); uzak görünüşte o yüz boya atığı (astar, çelik) ve dalgalı ışıkla
    görünüyordu. Kanca bu iki diziyi almıyor: koşucunun kendi değişkenleri (betik __main__ olarak çalışır) yalnız P.AO aynı dizi
    olduğunda düzeltilir, değilse hiçbir şey yapılmaz. Döner: düzeltilen dizi sayısı."""
    import sys
    np = _np()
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
    """Boyadan önce: gizli dokuların ortam gölgesi (düzey ≥ 1 parçanın altındakiler açık yüz gibi); elle aşınan yerler (el çarkı
    jantları, tutamak ve korkuluklar, oturaklar, platformun yürünen yeri, tepsilerin içi parlak çelik); namlu ucunda geriye sönen
    is; kaidede ve temelde toz, çamur, yağ damlası, betonun dip kenarında ıslaklık; bağlama somunlarında pas ve akıntı; büyük düz
    levhalarda koşucunun dikey akıntısının yarısı geri alınır."""
    np = _np()
    hid0 = P.cover & (P.AOS < 0.06) & (P.AO < 0.12)
    unhide_ao(P.AO, P.AOS, P.cover)
    und, hits = contact_under(P, hid0)
    iu, ao, aos, found = cover_values(P, und, hits, P.cover & ~hid0)
    np.put(P.AO, iu, ao)
    np.put(P.AOS, iu, aos)
    flat = flatten_hidden(P, und)
    print('[aa105] gizli doku %d, düzey >= 1 parçanın altında %d (örtenin değeri %d), kenar ve normal düzeltilen dizi %d' % (
        int(hid0.sum()), int(und.sum()), found, flat))
    x, y, z = P.x, P.y, P.z
    cov = P.cover
    C = P.C
    lin = P.lin_hex
    near = lambda h: np.all(np.abs(C - lin(h)) < 0.0004, axis=-1)
    ones3 = np.ones((1, 1, 3), np.float32)
    pit = cov & (P.pid == P.PID['pitch'])
    rec = cov & (P.pid == P.PID['recoil'])
    yaw = cov & (P.pid == P.PID['yaw'])
    base = cov & (P.pid == P.PID['base'])
    K = P.K
    w = np.clip((P.fbm(x * 30, y * 30, z * 30, 2) - 0.40) / 0.2, 0, 1)

    # 1. elle aşınan boya: jantlar, tutamak, korkuluk, kollar, tepsi kenarları (boya incelir, astar ve çelik görünür, parlar)
    hand = cov & near(HAND)
    if hand.any():
        C = np.where(hand[..., None], P.mix(C * 1.05, lin(0x6E7174) * (0.8 + 0.4 * P.hi)[..., None], 0.55 * w), C)
        P.GL = P.GL + 0.22 * hand * w
    seatw = cov & near(SEATW)
    if seatw.any():
        C = np.where(seatw[..., None], P.mix(C, lin(0x5E6366) * (0.85 + 0.3 * P.hi)[..., None], 0.35 * w), C)
        P.GL = P.GL + 0.15 * seatw
    tread = cov & near(TREAD)
    if tread.any():
        # yürünen yer: dış kenardan iç kenara ve öne-arkaya ortada; boya aşınmış, baklava tepeleri parlak
        walk = np.clip(1 - np.abs(z - 0.15) / 0.70, 0, 1) * np.clip((x - 0.70) / 0.2, 0, 1)
        amt = walk * (0.45 + 0.55 * P.fbm(x * 12, y, z * 12, 3))
        C = np.where(tread[..., None], P.mix(C, lin(0x72767A) * (0.8 + 0.35 * P.hi)[..., None], (0.55 * amt)[..., None] * ones3), C)
        P.GL = P.GL + 0.25 * tread * amt
        dust_t = tread * np.clip(1 - walk, 0, 1) * (0.25 + 0.35 * P.fbm(x * 7 + 2, y, z * 7, 3))
        C = np.where(tread[..., None], P.mix(C, lin(DUST), dust_t[..., None] * ones3), C)

    # 2. dolum oluğunun içi: mermi kayar, parlak çelik (iç yüz eksene bakar); yan levhaların iç yüzünün alt kısmı daha az
    dx, dy = x - LX, y - (TY + BY)
    rr = np.hypot(dx, dy)
    radial = (dx * P.nx + dy * P.ny) / np.maximum(rr, 1e-6)
    inner = pit & (np.abs(rr - (CH_R - CH_T)) < 0.004) & (radial < -0.5) & (z < TZ - 0.43) & (dy < 0.0)
    side = pit & (np.abs(np.abs(dx) - (CH_R - CH_T)) < 0.003) & (dx * P.nx < -0.5 * np.abs(dx)) & (dy > 0.0) & (dy < 0.08) & (z < TZ + BZ0)
    for m_, k_ in ((inner, 0.75), (side, 0.45)):
        if m_.any():
            wv = 0.5 + 0.5 * P.fbm(x * 40, y * 40, z * 8, 3)
            C = np.where(m_[..., None], P.mix(C, lin(0x8C9196) * (0.8 + 0.35 * P.hi)[..., None], (k_ * wv)[..., None] * ones3), C)
            P.GL = P.GL + 0.47 * k_ * m_

    # 3. is: namlu ucundan geriye sönen (koşucunun küresine ek), alt yüzde daha uzun
    tipz = TZ + TIP[2]
    rr = np.hypot(x, y - (TY + BY))
    bar = rec & (rr < 0.095) & (z > TZ + 5.2)
    if bar.any():
        reach = 0.85 + 0.35 * (P.ny < 0)
        sa = np.clip(1 - (tipz - z) / reach, 0, 1) ** 1.6 * (0.6 + 0.4 * P.fbm(x * 18, y * 18, z * 5, 3))
        C = np.where(bar[..., None], P.mix(C, lin(0x161410) * ones3, (0.7 * sa)[..., None] * ones3), C)
    # kamanın arka yüzü ve kama halkasının altı: barut isi (açılan kamadan)
    bf = rec & (z < TZ - 0.27) & (np.abs(x) < 0.22) & (P.nz < -0.8)
    if bf.any():
        d0 = np.hypot(x, y - (TY + BY))
        sb = np.clip(1 - d0 / 0.20, 0, 1) * (0.5 + 0.5 * P.fbm(x * 30, y * 30, z, 2))
        C = np.where(bf[..., None], P.mix(C, lin(0x1C1A16) * ones3, (0.45 * sb)[..., None] * ones3), C)

    # 4. toz ve çamur: kaidede dipte koyulaşan, flanşta birikmiş; temelin kenarında çamur ve ıslaklık; yağ damlaları
    low = base & ((P.cls == K.PAINT) | (P.cls == K.CONCRETE) | (P.cls == K.STEEL)) & (y < 0.70)
    if low.any():
        n_ = P.fbm(x * 6 + 1, y * 6, z * 6 + 3, 3)
        amt = np.clip((0.70 - y) / 0.55, 0, 1) ** 1.3 * (0.18 + 0.42 * n_)
        C = np.where(low[..., None], P.mix(C, lin(DUST) * (0.85 + 0.3 * P.hi)[..., None], amt[..., None] * ones3), C)
        flat = low & (P.ny > 0.85) & (y > 0.16) & (y < 0.18)
        C = np.where(flat[..., None], P.mix(C, lin(DUST), 0.35 * (0.5 + P.n2)[..., None]), C)
    con = base & (P.cls == K.CONCRETE)
    if con.any():
        rad = np.hypot(x, z)
        mud = con & (rad > 1.30) & (P.fbm(x * 9, y * 9, z * 9, 3) > 0.50)
        C = np.where(mud[..., None], P.mix(C, lin(MUD), 0.30), C)
        wet = np.clip(1 - y / 0.06, 0, 1) * (0.5 + 0.5 * P.fbm(x * 4, y * 4, z * 4, 2))
        C = np.where(con[..., None], P.mix(C, lin(0x6E6A60) * ones3, (0.45 * wet)[..., None] * ones3), C)
        # yağ damlaları: kaidenin dibinde ve kama arkasının altına düşen
        drip = con & (P.ny > 0.9) & (((rad > 0.95) & (rad < 1.25)) | (np.hypot(x, z + 1.0) < 0.35)) & \
            (P.fbm(x * 14 + 3, y, z * 14 + 1, 3) > 0.58)
        C = np.where(drip[..., None], P.mix(C, lin(0x2A2722), 0.55 * (0.6 + 0.4 * P.n1)[..., None]), C)
        P.GL = P.GL + 0.2 * drip
        # flanşın çevresinde paslı akıntı izleri (somunlardan)
        for (nx_, ny_, nz_) in NUTS:
            d_ = np.hypot(x - nx_ * 1.10, z - nz_ * 1.10)
            st = con & (P.ny > 0.9) & (d_ < 0.07 + 0.03 * P.n2) & (rad > 0.96)
            C = np.where(st[..., None], P.mix(C, lin(0x6A4A30), 0.35 * np.clip(1 - d_ / 0.10, 0, 1)[..., None]), C)

    # 5. pas: bağlama somunları ve çevresi; platformun köşeleri, mermi kaplarının bilezikleri
    rust = np.zeros_like(x)
    for (nx_, ny_, nz_) in NUTS:
        dd = np.sqrt((x - nx_) ** 2 + (z - nz_) ** 2)
        rust = np.maximum(rust, base * np.clip(1 - dd / 0.06, 0, 1) ** 1.2 * (y < 0.25) * 0.85)
    corner = yaw & near(TREAD) & ((np.abs(z + 0.55) < 0.05) | (np.abs(z - 0.85) < 0.05) | (np.abs(x - 1.22) < 0.05))
    rust = np.maximum(rust, corner * 0.45 * (P.fbm(x * 25, y * 25, z * 25, 2) > 0.5))
    rust *= (0.6 + 0.6 * P.fbm(x * 30 + 2, y * 30, z * 30 + 5, 3))
    C = P.mix(C, lin(RUST) * (0.7 + 0.5 * P.hi)[..., None], np.clip(rust, 0, 0.85)[..., None] * ones3)

    # 6. koşucunun dikey akıntısının yarısı geri alınır: yan duvarlar ve büyük kutular (uzun düz yüzde oluklu sac gibi duruyordu)
    painted = cov & (P.cls == K.PAINT) & yaw & (np.abs(P.nx) > 0.9) & (np.abs(x) > 0.34) & (np.abs(x) < 0.68)
    sd = 1 - np.clip((np.abs(P.ny) - 0.35) / 0.35, 0, 1)
    stk = P.fbm(x * 13 + 5.0, y * 0.55, z * 13, 3)
    dk = 0.26 * WEAR * sd * np.clip((stk - 0.47) / 0.22, 0, 1) * painted
    C = C / (1 - 0.5 * dk)[..., None]
    P.C = C
