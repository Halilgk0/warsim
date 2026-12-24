# Oerlikon 20 mm Mark 4 topu, mekanik kaide kundağı Mark 4 (Mod. 2/3) üzerinde, beton kaideye cıvatalı (ayrıntılı model,
# 2026-12-23; eskisinin yerine baştan). Kaynaklar: NAVPERS 16116 (1944) şekil 7C1 ve 7C3, OP 909 (1943) şekil 2 ve levha 1,
# OP 911 (1943) şekil 1, dönem fotoğrafları (S/hava/ref/oerlikon 01–12), S/hava/veri/mevcut_oerlikon.md; ölçüler, tahminler
# ve sapmalar S/hava/cikti/oerlikon/plan.md ve RAPOR.md.
# Düzen (oyun ekseni: +x nişancının solu, z namlu):
#   taban (base): beton kaide ve harç halkası, Ø 0,76 flanşlı döküm kaide konisi (5 bağlama cıvatası, flanşta basamak), sağ önde
#     muayene kapağı (Mod. 3) ve iki üretici levhası, sol önde kurma halatı braketi ve koniye sarılı tel halat; yerde hazır mermi
#     dolabı, iki yedek davul, boş 20x110 kovanlar.
#   dönen kısım (yaw): kaide başı (etek, omuz, salmastra), solda el çarkı dişli kutusu ve üç kollu kolon yükseltme el çarkı
#     (tutamak, kilit mandalı), sol önde baş sıkma kolu, sağda baş kilit mandalı, üstte kutu mandalı ve gres nipelleri; parlak
#     sütun; mil gövdesi, köprü ve iki yanaklı muylu braketi (kaldırma delikleri, muylu göbekleri); solda beşik spiral yayı yuvası,
#     sağda muylu kapağı ve beşik kilit sürgüsü; iki kalkan kolu (4 cıvatalı ek yeri), köşe levhaları ve takviyeler; iki levhalı
#     kalkan (arkada "<" köşebent destekler ve alt bağlama köşebendi, önde kubbe başlı cıvatalar).
#   beşik (pitch): U oluk beşik (muylu pimleri, sol arkada kurma makarası), altında kovan torbası (çelik ağız çerçevesi); top:
#     namlu (ağızda hafif genişleme), yarıklı namlu yayı kovanı ve altıgen bileziği, iki namlu yayı, kama çubukları, kovan (tampon,
#     çift dolum durdurucu, yan raylar, alt kulak, kilit kolu, durdurma levhası), şarjör mandalı kolu, tetik kutusu ve tetik, arka
#     kapak; üstte 60'lık davul (ağızlık, arka yüzde göbek, delikler, yarıklar, tel kulp; önde kurma göbeği); halka nişangâh
#     (döküm A destek, ön halka: üç halka, 12 kol, artı; arka gez kolu); omuz destekleri (çapraz boru ve kelepçeleri, destek
#     boruları, deri yastıklı hilaller, kayışlar).
#   geri tepen kısım (recoil): yok. Namlu geri tepmez (API geri tepmeli kapalı kama: kama, kama çubukları ve yaylar içeride
#     geri teper; NAVPERS 16116 s. 164); oyunda recoilLen 0.
# Sapmalar (oyunun katı parçaları için): kaide başı ve el çarkı dönen kısımda (gerçekte baş sütuna kilitli durur, top üstünde
# döner: sabit tabandaki çark yüksek yükselişte bazı dönüş açılarında topun arkasına girerdi); kovan torbası küçük ve beşikte
# (gerçek torba ~0,6 x 0,8 m, yükselişte esner; katı hâli 12–60°'de mil gövdesine girerdi); kayışlar kısa ilmek.
# Yüzeyler: boyalı her şey PAINT (somun ve cıvatalar da), top koyu çelik (STEEL), davul ve omuz desteği çerçevesi siyah boya
# (BLACK), sütun parlak çelik, kovanlar pirinç, yastıklar deri, torba ve kayışlar kanvas, kaide beton.
import random
from toplar_kit import *

BOYA = 0x7C8487        # oyunun Oerlikon rengi (structures.ts GUN_PAINT 'oerlikon', donanma grisi); kaynaklarda renk yok
PRIMER = 0x9A4A2C      # kırmızı sülüen astar (tahmin)
WEAR = 0.85            # bakımlı ama kullanılmış
DUST = 0x9C9686        # beton ve kıyı tozu (açık gri)
MUD = 0x5E574A
RUST = 0x7A3E1E
PITCH = (0.0, 1.48, -0.30)
TIP = (0.0, 0.03, 1.43)
RECOIL = (0.0, 0.0)    # namlu geri tepmez: API blowback, namlu kovanda sabit (NAVPERS 16116 s. 164); 0° ve 87°
ELEV = (-5.0, 87.0)    # OP 909 s. 9, 20
BEVEL = 0.005
SOOT = 0.30
LOD_TRIS = (16000, 3000)
TY, TZ = PITCH[1], PITCH[2]
BY = 0.03              # namlu ekseni muylunun 3 cm üstünde
GUNC = 0x2F3235        # topun koyu çeliği
DRUMC = 0x303336       # davul: siyah boya
RESTC = 0x2C2E30       # omuz desteği çerçevesi: siyah boya
PADC = 0x3A2C22        # deri yastık
STRAPC = 0x8A836A      # kayış (dokuma)
BAGC = 0x8A8672        # kovan torbası (kanvas)
CONC = 0x9C988E        # beton kaide
GROUT = 0x8D897F       # harç
ROPEC = 0x404240       # tel halat
STEELR = 0x3E3B36      # bağlama cıvatasının diş ucu
# Elle aşınan yerlerin işaret renkleri (geometride tek basamak farklı; boya kancası tanır, desen almaz)
HAND = 0x7C8488        # boya: el çarkı jantı ve tutamağı, sıkma kolu ucu, mandallar, dolap kulpları
HANDK = 0x2F3236       # top çeliği: şarjör mandalı kanadı, tetik, kilit kolu topuzu, gez kolu
HANDR = 0x2C2E31       # omuz desteği çerçevesi: alt boynuz uçları (eller), kelepçe vidaları
HANDD = 0x303337       # davul kulpu
PADH = 0x3A2C23        # yastığın omuza değen iç yüzü
rnd = random.Random(2004)
BOLT_AZ = (20.0, 92.0, 164.0, 236.0, 308.0)   # bağlama cıvataları: önden sola (+x) derece (ref 07)
DRUMS = []             # davul çerçeveleri (dünya, dinlenme duruşu): boya kancası arka yüzdeki delik ve yarıkları çizer
MOUTHS = []            # boş kovan ağızları (is)
NUTS = []              # bağlama somunları (pas)
DOMES = []             # kalkan ön yüzündeki cıvata başları (pas akıntısı)

# Boyalı yapıdaki somun ve cıvatalar topla birlikte boyalıdır (kitin varsayılanı çelik).
_kit_hexnut, _kit_bolt_ring, _kit_bolt_line = hexnut, bolt_ring, bolt_line


def hexnut(g, c, normal, s, h=None, col=None, cls=PAINT, washer=True, lvl=2):
    _kit_hexnut(g, c, normal, s, h=h, col=col, cls=cls, washer=washer, lvl=lvl)


def bolt_ring(g, c, axis, R, n, s, col=None, cls=PAINT, a0=0.0, lvl=2, washer=False):
    _kit_bolt_ring(g, c, axis, R, n, s, col=col, cls=cls, a0=a0, lvl=lvl, washer=washer)


def bolt_line(g, p0, p1, n, normal, s, col=None, cls=PAINT, lvl=2):
    _kit_bolt_line(g, p0, p1, n, normal, s, col=col, cls=cls, lvl=lvl)


def nutw(g, c, normal, s, wr=None, col=None, cls=PAINT, lvl=2, wt=0.004):
    """Pullu somun: pul yarıçapı wr (kitin pulu s*0,82 ile flanşın basamağına taşıyordu)."""
    h = s * 0.55
    M = Tr(*c) @ frame(normal)
    cyl(g, (0, 0, 0), wr or s * 0.62, wt, 'z', col, cls, n=14, M=M @ Tr(0, 0, wt / 2), lvl=lvl)
    cyl(g, (0, 0, 0), s / math.sqrt(3), h, 'z', col, cls, n=6, M=M @ Tr(0, 0, wt + h / 2), lvl=lvl, bev=s * 0.06)


def oil(g, p, r):
    g.oil.append((tuple(g.world(p)), r))


class Split:
    """Kitin parçasını keskin kenarlarından (iki yüzün normalleri arası açı > deg) kopuk parçalar olarak ekler: ince kapalı
    levhada (kalkan, kol, duvar) orta ve uzak görünüşün seyreltmesi iki yüzü birleştirip birini atmasın (aa57 dersi)."""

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
    yüz: pişirmede kara kalır, uzak görünüşte açığa çıkar). Yönler geçerli dönüşümden önceki (yerel) eksende."""

    def __init__(self, g, *dirs):
        self._g, self._dirs = g, [Vector(d).normalized() for d in dirs]

    def __getattr__(self, name):
        return getattr(self._g, name)

    def put(self, bm, *a, **k):
        bm.normal_update()
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if any(f.normal.dot(d) > 0.95 for d in self._dirs)], context='FACES')
        self._g.put(bm, *a, **k)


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
                    rivet(g, (sx * (w / 2 - 0.006), sy * (h / 2 - 0.006), 0.003), (0, 0, 1), 0.0028, 0xA8AAA6, BRIGHT, lvl=2)


def lerp(a, b, t):
    return a + (b - a) * t


def lathe_arcs(g, c, axis, prof, col=None, cls=PAINT, n=40, k=8, closed=False, pat=None, lvl=None, wc=None, a0=0.0, M=None):
    """Döner yüzey k ayrı yay parçası (UV'de içi boş halka adaları olmasın; aa57)."""
    if closed:
        prof = list(prof) + [prof[0]]
    m = max(1, n // k)
    for i in range(k):
        lathe(g, c, axis, prof, col, cls, n=m, pat=pat, lvl=lvl, wc=wc, M=M, a0=a0 + 2 * math.pi * i / k,
              a1=a0 + 2 * math.pi * (i + 1) / k)


def tube_segs(g, pts, r, col=None, cls=STEEL, n=8, lvl=None, caps=True):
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


def helix(g, p0, p1, R, wire, turns, col=GUNC, cls=STEEL, n=6, per=9, lvl=None):
    """Helezon yay p0→p1 (kitin spring'inden seyrek: tur başına per nokta)."""
    M, L = look(p0, p1)
    steps = max(12, int(turns * per))
    pts = [M @ Vector((R * math.cos(2 * math.pi * turns * k / steps), R * math.sin(2 * math.pi * turns * k / steps), L * k / steps))
           for k in range(steps + 1)]
    tube(g, pts, wire, col, cls, n=n, lvl=lvl)


def rrect_prof(r0, r1, t0, t1, rad, n=3):
    """(r, t) düzleminde köşeleri yuvarlak dikdörtgen kesit (lathe için kapalı profil)."""
    t0, t1 = min(t0, t1), max(t0, t1)
    return [(p[0], p[1]) for p in rrect(r0, t0, r1, t1, rad, n)]


# ---------------------------------------------------------------- kaide konisi
CT = math.atan((0.28 - 0.1846) / 0.62)    # koninin eğimi (~8,75°)


def rc(y):
    """Kaide konisinin y'deki yarıçapı (ref 03 levha 1: üstte Ø 0,37, dipte Ø 0,555)."""
    return 0.28 - (0.28 - 0.1846) / 0.62 * (y - 0.21)


def cone_pt(b, y, off=0.0):
    r = rc(y) + off * math.cos(CT)
    return (r * math.sin(b), y + off * math.sin(CT), r * math.cos(b))


def cone_n(b):
    return (math.sin(b) * math.cos(CT), math.sin(CT), math.cos(b) * math.cos(CT))


def cone_up(b):
    return (-math.sin(b) * math.sin(CT), math.cos(CT), -math.cos(b) * math.sin(CT))


_TRI = []


def counted(g, fn, *a):
    """Alt kurulumun üçgen sayısını not eder (bütçe dökümü)."""
    t0 = g.tris()
    fn(g, *a)
    _TRI.append((fn.__name__ + ('' if not a else str(a[0])), g.tris() - t0))


def build(g):
    with g.part('base'):
        counted(g, plinth)
        counted(g, pedestal)
        counted(g, lanyard)
        counted(g, locker)
        counted(g, spare_drums)
        counted(g, cases)
    with g.part('yaw'):
        counted(g, head)
        counted(g, gear_box)
        counted(g, wheel3, (0.29, 0.955, 0.0))
        counted(g, head_levers)
        counted(g, column)
        counted(g, pivot)
        for s in (1, -1):
            counted(g, cheek, s)
        counted(g, trunnion_fittings)
        for s in (1, -1):
            counted(g, shield_arm, s)
        counted(g, shield)
    with g.part('pitch'):
        counted(g, cradle)
        counted(g, barrel)
        counted(g, casing)
        counted(g, trigger_housing)
        counted(g, gun_drum)
        counted(g, sight)
        counted(g, rests)
        counted(g, pouch)
    print('DOKUM ' + ' '.join(f'{n}={t}' for n, t in sorted(_TRI, key=lambda x: -x[1])))


# ================================================================ taban
def plinth(g):
    # Beton kaide (Ø 1,36 x 0,10, kenarı pahlı): flanşın altında kalan iç yüz yok. Düz üst halka yay parçaları, pah ve yan
    # tek parça (yay sınırında gölge dikişi kalmasın)
    lathe_arcs(g, (0, 0, 0), 'y', [(0.372, 0.100), (0.652, 0.100)], CONC, CONCRETE, n=64, k=8)
    lathe(g, (0, 0, 0), 'y', [(0.652, 0.100), (0.670, 0.095), (0.680, 0.082), (0.680, -0.02)], CONC, CONCRETE, n=64)
    with g.lvl(1):
        # flanşın dibinde harç halkası
        lathe_arcs(g, (0, 0, 0), 'y', [(0.3795, 0.113), (0.3830, 0.1055), (0.3910, 0.1012), (0.4040, 0.0997)], GROUT, CONCRETE,
                   n=64, k=8)


def pedestal(g):
    # Döküm kaide: flanş (Ø 0,76, 5,5 cm), üstünde alçak basamak, iç bükey geçiş, koni, üst bant (başın eteği üstünü örter;
    # bandın üst yüzü başın içinde, yok). Düz flanş üstü yay parçaları, eğri yüzler tek parça (yay sınırında gölge dikişi).
    lathe(g, (0, 0, 0), 'y', [(0.380, 0.097), (0.380, 0.150), (0.3755, 0.155)], None, PAINT, n=64)
    lathe_arcs(g, (0, 0, 0), 'y', [(0.3755, 0.155), (0.302, 0.155)], None, PAINT, n=64, k=8)
    lathe(g, (0, 0, 0), 'y', [(0.302, 0.155), (0.2995, 0.158), (0.298, 0.166), (0.2935, 0.168), (0.2890, 0.1715), (0.2862, 0.178),
                              (rc(0.19), 0.19), (rc(0.50), 0.50), (rc(0.83), 0.83), (0.1875, 0.833), (0.1875, 0.867), (0.185, 0.870)],
          None, PAINT, n=64)
    # Bağlama cıvataları: pullu somun ve paslı diş ucu (Ø 1⅛ in, daire Ø 0,670: OP 909 s. 9)
    for b in BOLT_AZ:
        a = math.radians(b)
        c = (0.335 * math.sin(a), 0.155, 0.335 * math.cos(a))
        nutw(g, c, (0, 1, 0), 0.046, wr=0.028, lvl=1)
        cyl(g, (c[0], 0.1913, c[2]), 0.0135, 0.014, 'y', STEELR, STEEL, n=10, pat=P_THREAD, lvl=2)
        cyl(g, (c[0], 0.1993, c[2]), 0.0105, 0.002, 'y', STEELR, STEEL, n=10, lvl=2)
        NUTS.append(c)
    # Muayene kapağı (Mod. 3, ref 07): koninin sağ önünde, koniye uyan kavisli levha, 4 vida, katlanır halka
    bc = math.radians(-47.0)
    a = bc - math.pi / 2
    y0, y1 = 0.25, 0.40
    half = 0.0375 / rc(0.325)
    with g.lvl(1):
        lathe(g, (0, 0, 0), 'y', [(rc(y0) - 0.002, y0), (rc(y0) + 0.0035, y0 + 0.002), (rc(y1) + 0.0035, y1 - 0.002),
                                  (rc(y1) - 0.002, y1)], None, PAINT, n=5, closed=True, a0=a - half, a1=a + half)
    for sa in (-1, 1):
        for yy in (y0 + 0.016, y1 - 0.016):
            b = bc + sa * half * 0.74
            cyl(g, cone_pt(b, yy, 0.0045), 0.0055, 0.003, cone_n(b), None, PAINT, n=8, lvl=2)
    # kapağın alt yarısında katlanır halka (halat kapağın üst yarısından geçer)
    with g.at(basis(cone_pt(bc, 0.300, 0.0035), cone_n(bc), cone_up(bc))):
        cyl(g, (0, 0, 0.003), 0.0065, 0.006, 'z', None, PAINT, n=8, lvl=2)
        torus(g, (0, -0.012, 0.0045), 'z', 0.010, 0.0022, HAND, PAINT, n=12, m=5, lvl=2)
    # İki üretici levhası (ref 07: sağ önde, kapağın üstünde)
    for b in (-54.0, -38.0):
        bb = math.radians(b)
        tag1(g, cone_pt(bb, 0.73, -0.0014), cone_n(bb), cone_up(bb), 0.045, 0.10)


def lanyard(g):
    """Kurma halatı (NAVPERS 7C1 'cocking lanyard'): sol önde iki vidalı braket ve kanca; tel halat kancadan çıkıp koniye bir tur
    hafif yükselerek sarılır, ucu braketin üst gözüne takılı. Halat muayene kapağının üstünden geçer."""
    bb = math.radians(28.0)
    nb, ub = cone_n(bb), cone_up(bb)
    with g.at(basis(cone_pt(bb, 0.33, 0.0), nb, ub)):
        with g.lvl(1):
            box(g, (0, 0, 0.0025), (0.040, 0.150, 0.007), None, PAINT, bev=0.002)
            # orta kanca (halatın kökü) ve üst göz
            tube_segs(g, [(0, -0.012, 0.004), (0, -0.012, 0.026), (0, 0.004, 0.030), (0, 0.010, 0.022)], 0.0045, None, PAINT, n=8)
            box(g, (0, 0.050, 0.010), (0.016, 0.014, 0.016), None, PAINT, bev=0.002)
            torus(g, (0, 0.050, 0.022), 'x', 0.0085, 0.0028, None, PAINT, n=12, m=5)
        for yy in (-0.062, 0.064):
            cyl(g, (0, yy, 0.007), 0.0055, 0.003, 'z', None, PAINT, n=8, lvl=2)
    # Halat: kancadan (y 0,318) başlayıp önden sola, arkaya, sağa; muayene kapağının üstünden geçip braketin gözüne (y 0,38)
    pts = []
    N = 46
    for k in range(N + 1):
        t = k / N
        b = math.radians(36.0 + (360.0 - 14.0) * t)
        yy = 0.322 + 0.052 * t
        db = (math.degrees(b) - (360.0 - 47.0))
        lift = 0.0065 * max(0.0, 1.0 - abs(db) / 14.0)
        pts.append(cone_pt(b, yy, 0.0048 + lift))
    p_hook = cone_pt(bb, 0.318, 0.026)
    p_eye = cone_pt(bb, 0.380, 0.022)
    with g.lvl(1):
        tube(g, [p_hook] + pts + [p_eye], 0.0045, ROPEC, STEEL, n=6, pat=P_THREAD)


def locker(g):
    """Hazır mermi dolabı (çelik, boyalı): kızaklar, kapak, iki menteşe, asma kilit kulağı, iki yan kulp; ağzı topa dönük."""
    with g.at(Tr(-1.25, 0.0, -1.45) @ Ry(math.radians(40.0))):
        W, D = 0.80, 0.55
        with g.lvl(1):
            for sz in (-1, 1):
                box(Drop(g, (0, -1, 0)), (0, 0.02, sz * 0.19), (W + 0.04, 0.04, 0.05), None, PAINT, bev=0.004)
        box(Drop(g, (0, -1, 0)), (0, 0.225, 0), (W, 0.37, D), None, PAINT, bev=0.008)
        box(g, (0, 0.43, 0), (W + 0.02, 0.04, D + 0.02), None, PAINT, bev=0.008)
        # kapakta iki pres kaburga: düzey 0 (altlarındaki kapak yüzü pişirmede kararıyor, uzak görünüşte iz kalıyordu)
        for sx in (-1, 1):
            box(Drop(g, (0, -1, 0)), (sx * 0.2, 0.453, 0), (0.06, 0.008, D - 0.06), None, PAINT, bev=0.003)
        with g.lvl(1):
            for sx in (-1, 1):
                hinge(g, (sx * 0.24, 0.415, -D / 2 - 0.012), 'x', 0.009, 0.11, knuckles=3, col=None, cls=PAINT)
            # kilit kulağı: kapağın ön kenarından sarkan dil, gövdeden çıkan halka dilin yarığından geçer
            box(g, (0, 0.39, D / 2 + 0.013), (0.05, 0.07, 0.006), HAND, PAINT, bev=0.002)
            torus(g, (0, 0.375, D / 2 + 0.010), 'x', 0.012, 0.003, None, PAINT, n=12, m=5)
            for sx in (-1, 1):
                tube_segs(g, [(sx * W / 2, 0.30, -0.09), (sx * (W / 2 + 0.04), 0.30, -0.07), (sx * (W / 2 + 0.04), 0.30, 0.07),
                              (sx * W / 2, 0.30, 0.09)], 0.008, HAND, PAINT, n=8)


def spare_drums(g):
    # İki dolu yedek davul, arka yüzleri yukarıda: ön yüzün kenarı yerde, kurma göbeği toprağa gömülü
    for (x, z, ry) in ((1.06, -0.94, 0.5), (1.31, -0.62, 2.3)):
        drum(g, Tr(x, 0.210, z) @ Ry(ry) @ Rx(math.pi / 2))


CASE_L = 0.110
CASE_PROF = [(0.0, 0.0), (0.0125, 0.0), (0.0125, 0.0035), (0.0115, 0.0045), (0.0115, 0.0065), (0.0142, 0.0085), (0.0142, 0.084),
             (0.0128, 0.091), (0.0113, 0.095), (0.0113, 0.110), (0.0102, 0.110), (0.0102, 0.100), (0.0, 0.100)]


def cases(g):
    """Torbaya düşmemiş boş 20x110 kovanlar: kaidenin üstünde ve yerde, yan yatmış (kovan ölçüleri tahmin)."""
    placed = []
    obst = [((-1.25, -1.45), 0.62), ((1.06, -0.94), 0.24), ((1.31, -0.62), 0.24)]
    for (nmax, r0, r1, yb) in ((7, 0.47, 0.60, 0.10), (12, 0.76, 1.30, 0.0)):
        cnt, tries = 0, 0
        while cnt < nmax and tries < 400:
            tries += 1
            r = r0 + (r1 - r0) * rnd.random()
            b = rnd.uniform(-math.pi, math.pi)
            cx, cz = r * math.sin(b), r * math.cos(b)
            if any(math.hypot(cx - px, cz - pz) < 0.07 for (px, pz) in placed):
                continue
            if any(math.hypot(cx - ox, cz - oz) < rr for ((ox, oz), rr) in obst):
                continue
            psi = rnd.uniform(0, 2 * math.pi)
            d = Vector((math.sin(psi), 0.0, math.cos(psi)))
            c = Vector((cx, yb, cz))
            p0 = c - d * (CASE_L / 2) + Vector((0, 0.0142, 0))
            p1 = c + d * (CASE_L / 2) + Vector((0, 0.0113, 0))
            # kaidedekiler düzey 1: orta görünüşte altlarındaki gölge izi kara çizgi gibi kalmasın
            lathe_seg(g, p0, p1, [(rr, t / CASE_L) for rr, t in CASE_PROF], BRASS_C, BRASS, n=8, lvl=1 if yb > 0 else 2)
            MOUTHS.append(tuple(g.world(p1)))
            placed.append((cx, cz))
            cnt += 1


# ================================================================ davul (60'lık)
DRUM_R, DRUM_L = 0.155, 0.21


def gun_drum(g):
    drum(g, Tr(-0.085, 0.255, 0.035))


def drum(g, M):
    """60 fişeklik davul: yerel z arka yüzden (0) öne (0,21), merkez eksende; +x tarafında tel kulp; altta (-y) +x'e kayık
    ağızlık. Arka yüz 4 mm içeride, kenarı kıvrık; iki kabartma boncuk; ön yüzde kurma göbeği."""
    with g.at(M):
        DRUMS.append(g.Ms[-1].copy())
        prof = [(0.0, 0.004), (0.139, 0.004), (0.1425, 0.0018), (0.1475, 0.0), (0.1525, 0.0018), (0.155, 0.006), (0.155, 0.034),
                (0.1572, 0.0365), (0.1572, 0.0425), (0.155, 0.045), (0.155, 0.165), (0.1572, 0.1675), (0.1572, 0.1735), (0.155, 0.176),
                (0.155, 0.204), (0.1525, 0.208), (0.1475, 0.210), (0.0, 0.210)]
        lathe(g, (0, 0, 0), 'z', prof, DRUMC, BLACK, n=48)     # tek parça: yan yüzde gölge dikişi olmasın
        # arka yüz: göbek
        with g.lvl(1):
            lathe(g, (0, 0, 0), 'z', [(0.0, -0.004), (0.020, -0.004), (0.025, -0.001), (0.0255, 0.005)], DRUMC, BLACK, n=16)
        # tel kulp: +x tarafında iki kulak, kenarı izleyen yay (yüzün 1,2 cm gerisinde)
        with g.lvl(1):
            for sa in (-1, 1):
                a = math.radians(55.0) * sa
                box(g, (0.140 * math.cos(a), 0.140 * math.sin(a), -0.004), (0.014, 0.014, 0.012), DRUMC, BLACK, bev=0.002,
                    M=Rz(a))
            pts = [(0.140 * math.cos(math.radians(-55)), 0.140 * math.sin(math.radians(-55)), -0.006)]
            for k in range(13):
                a = math.radians(-58.0 + 116.0 * k / 12)
                pts.append((0.150 * math.cos(a), 0.150 * math.sin(a), -0.013))
            pts.append((0.140 * math.cos(math.radians(55)), 0.140 * math.sin(math.radians(55)), -0.006))
            tube(g, pts, 0.0034, HANDD, BLACK, n=6)
        # ön yüz: kurma göbeği ve kare başlı mil
        with g.lvl(1):
            lathe(g, (0, 0, 0), 'z', [(0.0335, 0.2095), (0.0335, 0.218), (0.030, 0.222), (0.0, 0.222)], DRUMC, BLACK, n=20)
            box(g, (0, 0, 0.226), (0.016, 0.016, 0.010), STEEL_C, STEEL, bev=0.0015)
        # ağızlık (altta, topun ekseni tarafında): gövdeye gömülü üst yüzü yok
        box(Drop(g, (0, 1, 0)), (0.080, -0.150, 0.105), (0.050, 0.040, 0.150), DRUMC, BLACK, bev=0.003)
        with g.lvl(1):
            box(Drop(g, (0, 1, 0)), (0.080, -0.172, 0.105), (0.040, 0.006, 0.120), STEEL_C, STEEL, bev=0.001)


# ================================================================ dönen kısım
def head(g):
    """Kaide başı (OP 909 şekil 2 sarı parça): kaidenin üst bandını örten etek, şişkin omuz, üstte salmastra ve sütun ağzı."""
    # eğri yüzler tek parça (gölge dikişi olmasın), düz halkalar yay parçaları (UV'de içi boş halka olmasın)
    lathe(g, (0, 0, 0), 'y', [(0.190, 0.905), (0.192, 0.878), (0.199, 0.874), (0.203, 0.880), (0.203, 0.910), (0.195, 0.940),
                              (0.180, 0.965), (0.165, 0.985), (0.158, 0.995), (0.150, 1.005), (0.140, 1.015)], None, PAINT, n=64)
    lathe_arcs(g, (0, 0, 0), 'y', [(0.140, 1.015), (0.100, 1.020)], None, PAINT, n=64, k=8)
    lathe(g, (0, 0, 0), 'y', [(0.100, 1.020), (0.095, 1.022), (0.095, 1.035)], None, PAINT, n=48)
    lathe_arcs(g, (0, 0, 0), 'y', [(0.095, 1.035), (0.079, 1.035)], None, PAINT, n=48, k=6)
    with g.lvl(1):
        # eteğin dibinde ince halka (talaşlı yüzey)
        torus(g, (0, 0.8775, 0), 'y', 0.2015, 0.0028, None, PAINT, n=64, m=5)
    # gres nipelleri (başın üstünde, önde ve arkada)
    for (gx, gz) in ((0.0, 0.123), (0.0, -0.123)):
        grease(g, (gx, 1.0165, gz), (0, 1, 0.25), 0.008)
        oil(g, (gx, 1.017, gz), 0.03)
    oil(g, (0.0, 0.875, 0.20), 0.05)
    oil(g, (0.0, 0.875, -0.20), 0.05)


def gear_box(g):
    """El çarkı dişli kutusu (başın solunda, dik): kapağı 4 cıvatalı, önünde çark kilit mandalı; mil yatağı ve mil."""
    box(g, (0.20, 0.955, 0.0), (0.08, 0.15, 0.11), None, PAINT, bev=0.009)
    with g.lvl(1):
        box(g, (0.2435, 0.955, 0.0), (0.008, 0.13, 0.094), None, PAINT, bev=0.003)
    for sy in (-1, 1):
        for sz in (-1, 1):
            hexnut(g, (0.2475, 0.955 + sy * 0.052, sz * 0.036), (1, 0, 0), 0.012, washer=False)
    cyl(g, (0.257, 0.955, 0.0), 0.040, 0.018, 'x', None, PAINT, n=24, bev=0.003)
    cyl(g, (0.2745, 0.955, 0.0), 0.016, 0.018, 'x', BRIGHT_C, BRIGHT, n=14)
    oil(g, (0.27, 0.955, 0.0), 0.04)
    # çark kilit mandalı (OP 909 şekil 2: kutunun altında, milin aşağısında; önde yaylı pim, topuz)
    with g.lvl(1):
        box(g, (0.215, 0.906, 0.059), (0.03, 0.03, 0.012), None, PAINT, bev=0.003)
        cylp(g, (0.215, 0.906, 0.065), (0.215, 0.906, 0.085), 0.0055, BRIGHT_C, BRIGHT, n=8)
        cyl(g, (0.215, 0.906, 0.092), 0.010, 0.014, 'z', HAND, PAINT, n=12, bev=0.002)
    # Baş kilit mandalı (OP 909 şekil 2 'pedestal head locking catch'): başın üstünde, çark tarafında, mil gövdesine doğru
    # kalkan kısa kol; mafsal kulağı, pim, topuz
    with g.lvl(1):
        box(g, (0.128, 1.0245, 0.0), (0.030, 0.033, 0.034), None, PAINT, bev=0.003)
        cylp(g, (0.128, 1.034, -0.021), (0.128, 1.034, 0.021), 0.0050, BRIGHT_C, BRIGHT, n=8)
    sweep(g, [Vector((0.126, 1.036, 0.0)), Vector((0.112, 1.090, 0.0)), Vector((0.109, 1.122, 0.0))],
          [(-0.004, -0.009), (0.004, -0.009), (0.004, 0.009), (-0.004, 0.009)], None, PAINT, up=(0, 0, 1))
    sphere(g, (0.110, 1.132, 0.0), 0.0105, HAND, PAINT, n=12, m=6)
    oil(g, (0.128, 1.034, 0.0), 0.03)


def wheel3(g, c):
    """Kolon yükseltme el çarkı (ref 01: üç kollu, Ø 0,38, mili +x; kollar 97°, 217°, 337°, tutamak 217°'deki kolun ucunda,
    açılar (z, y) düzleminde önden yukarı)."""
    cx, cy, cz = c
    R, rim, hub = 0.19, 0.0115, 0.034

    def P(a, r, dx=0.0):
        return Vector((cx + dx, cy + r * math.sin(a), cz + r * math.cos(a)))
    torus(g, c, 'x', R, rim, HAND, PAINT, n=56, m=8)
    lathe(g, c, 'x', [(0.0, -0.026), (0.026, -0.026), (hub, -0.020), (hub, 0.016), (0.026, 0.022), (0.0, 0.022)], None, PAINT, n=16)
    hexnut(g, (cx + 0.022, cy, cz), (1, 0, 0), 0.026, washer=True, lvl=1)
    prof = [(-0.016, 0.0), (-0.011, -0.0065), (0.011, -0.0065), (0.016, 0.0), (0.011, 0.0065), (-0.011, 0.0065)]
    for ad in (97.0, 217.0, 337.0):
        a = math.radians(ad)
        sweep(g, [P(a, hub * 0.75), P(a, R - rim * 0.4)], prof, None, PAINT, up=(1, 0, 0), scale=[1.0, 0.62])
    # tutamak: jantta kulak, pim, siyah sap (+x'e)
    a = math.radians(217.0)
    hp = P(a, R)
    with g.lvl(1):
        box(g, tuple(hp + Vector((0.006, 0, 0))), (0.024, 0.026, 0.030), HAND, PAINT, bev=0.003,
            M=Rx(-(a - math.pi / 2)))
        cylp(g, hp + Vector((0.012, 0, 0)), hp + Vector((0.034, 0, 0)), 0.0065, BRIGHT_C, BRIGHT, n=8)
    lathe(g, tuple(hp), 'x', [(0.0, 0.026), (0.012, 0.026), (0.0135, 0.034), (0.0135, 0.096), (0.011, 0.104), (0.0, 0.106)],
          BLACK_C, BLACK, n=12)
    oil(g, (cx, cy, cz), 0.05)


def head_levers(g):
    # Baş sıkma kolu (ref 01: sol önde, etekte göbek, öne uzanan yassı kol, ucu kanatlı)
    b = math.radians(50.0)
    cyl(g, (0.205 * math.sin(b), 0.90, 0.205 * math.cos(b)), 0.022, 0.032, (math.sin(b), 0, math.cos(b)), None, PAINT, n=16,
        bev=0.003)
    p0 = Vector((0.222 * math.sin(b), 0.90, 0.222 * math.cos(b)))
    p1 = Vector((0.222, 0.886, 0.318))
    sweep(g, [p0, p1], [(-0.0055, -0.012), (0.0055, -0.012), (0.0055, 0.012), (-0.0055, 0.012)], None, PAINT, up=(0, 1, 0))
    d = (p1 - p0).normalized()
    with g.at(Tr(*(p1 + d * 0.018)) @ frame(d)):
        box(g, (0, 0, 0), (0.008, 0.034, 0.05), HAND, PAINT, bev=0.003)
    cyl(g, tuple(p0), 0.0065, 0.04, (math.sin(b), 0, math.cos(b)), BRIGHT_C, BRIGHT, n=8, lvl=1)
    # Baş kilit mandalı (sağ etek, -100°): yuvası ve sarkan topuzlu pimi
    b = math.radians(-100.0)
    n_ = (math.sin(b), 0.0, math.cos(b))
    with g.at(basis((0.204 * n_[0], 0.893, 0.204 * n_[2]), n_, (0, 1, 0))):
        box(g, (0, 0, 0.011), (0.034, 0.036, 0.024), None, PAINT, bev=0.004)
        cylp(g, (0, -0.016, 0.014), (0, -0.034, 0.014), 0.005, BRIGHT_C, BRIGHT, n=8, lvl=1)
        cyl(g, (0, -0.042, 0.014), 0.0095, 0.016, 'y', HAND, PAINT, n=12, bev=0.002)
    # Kutu mandalı (başın üstünde, sağ arkada): göbek ve topuz
    cyl(g, (-0.105, 1.020, -0.085), 0.015, 0.016, 'y', None, PAINT, n=14, bev=0.002)
    cyl(g, (-0.105, 1.036, -0.085), 0.0095, 0.018, 'y', HAND, PAINT, n=12, bev=0.002, lvl=1)


def column(g):
    # Sütun (OP 909 şekil 2 kırmızı boru): parlak çelik, yağlı
    cyl(g, (0, 1.12, 0), 0.080, 0.18, 'y', BRIGHT_C, BRIGHT, n=40)
    for yy in (1.06, 1.12, 1.18):
        oil(g, (0.0, yy, 0.08), 0.05)
        oil(g, (0.0, yy, -0.08), 0.05)


def pivot(g):
    """Muylu braketinin mil gövdesi (sütunun üstünde döner): alt flanş, toz eteği, gövde, üstte köprü."""
    lathe_arcs(g, (0, 0, 0), 'y', [(0.079, 1.200), (0.115, 1.200)], None, PAINT, n=48, k=6)
    lathe(g, (0, 0, 0), 'y', [(0.115, 1.200), (0.115, 1.218), (0.120, 1.222), (0.120, 1.240), (0.110, 1.246), (0.110, 1.344),
                              (0.104, 1.350), (0.0, 1.350)], None, PAINT, n=48)
    box(g, (0.0, 1.3525, 0.005), (0.19, 0.015, 0.19), None, PAINT, bev=0.004)
    grease(g, (-0.11, 1.30, 0.0), (-1, 0, 0), 0.008)
    oil(g, (0.0, 1.20, 0.12), 0.05)
    oil(g, (0.0, 1.20, -0.12), 0.05)


def cheek_outline():
    # alt kenar köprünün üstünde düz (mil gövdesine oturur), sonra muyluya yükselir
    pts = [(0.10, 1.345), (-0.09, 1.345), (-0.20, 1.40)]
    for k in range(11):
        ph = math.radians(300.0 + 130.0 * k / 10)
        pts.append((TZ - 0.065 * math.cos(ph), TY + 0.065 * math.sin(ph)))
    pts += [(-0.20, 1.50), (-0.05, 1.46), (0.05, 1.43), (0.10, 1.40)]
    return pts


def cheek(g, s):
    """Muylu braketinin yanağı (döküm, 3 cm): mil gövdesinden muyluya yükselen levha, Ø 38 mm kaldırma deliği, muylu göbeği."""
    plate(g, cheek_outline(), [circle(-0.21, 1.465, 0.019, 14)], s * 0.095, s * 0.125, 'zy', None, PAINT, bev=0.004)
    cyl(g, (s * 0.11, TY, TZ), 0.055, 0.04, 'x', None, PAINT, n=28, bev=0.004)
    oil(g, (s * 0.09, TY, TZ), 0.05)


def trunnion_fittings(g):
    # Sol: beşik spiral yayı yuvası (NAVPERS 7C1 'cradle spiral spring'): çanak kapak, orta somun, yay ucunun kulağı
    lathe(g, (0, TY, TZ), 'x', [(0.0, 0.1785), (0.030, 0.1785), (0.034, 0.1765), (0.068, 0.1725), (0.0765, 0.1690), (0.0775, 0.1640),
                                (0.0775, 0.1350), (0.0720, 0.1300), (0.050, 0.1300)], None, PAINT, n=40)
    with g.lvl(1):
        torus(g, (0.1700, TY, TZ), 'x', 0.0705, 0.0028, None, PAINT, n=40, m=5)
    hexnut(g, (0.1785, TY, TZ), (1, 0, 0), 0.026, washer=True, lvl=1)
    with g.lvl(1):
        box(g, (0.153, TY + 0.080, TZ + 0.012), (0.026, 0.014, 0.030), None, PAINT, bev=0.003)
        hexnut(g, (0.1660, TY + 0.080, TZ + 0.012), (1, 0, 0), 0.010, washer=False)
    # Sağ: muylu kapağı ve somun
    lathe(g, (0, TY, TZ), 'x', [(0.0, -0.152), (0.040, -0.152), (0.050, -0.147), (0.050, -0.128), (0.045, -0.125)], None, PAINT, n=28)
    hexnut(g, (-0.152, TY, TZ), (-1, 0, 0), 0.022, washer=False, lvl=1)
    # Sağ: beşik kilit sürgüsü (OP 909 s. 20): yuva, pim ve top topuz
    PZ, PY = -0.17, 1.418
    cylp(g, (-0.125, PY, PZ), (-0.168, PY, PZ), 0.016, None, PAINT, n=14)
    cylp(g, (-0.168, PY, PZ), (-0.190, PY, PZ), 0.007, BRIGHT_C, BRIGHT, n=8)
    sphere(g, (-0.204, PY, PZ), 0.017, HAND, PAINT, n=14, m=7)
    oil(g, (-0.17, PY, PZ), 0.03)


def shield_arm(g, s):
    """Kalkan kolu (yassı lama 0,10 x 0,016): yanağın dışında 4 cıvatalı ek yeri, önde kalkanın arka yüzüne köşe levhası,
    üstte ve altta üçgen takviye."""
    x0, x1 = s * 0.125, s * 0.141
    arm = [(-0.14, 1.345), (0.03, 1.345), (0.05, 1.355), (0.288, 1.355), (0.288, 1.455), (0.05, 1.455), (0.03, 1.465), (-0.14, 1.465)]
    plate(Split(g), arm, [], x0, x1, 'zy', None, PAINT, bev=0.002)
    for zz in (-0.118, 0.008):
        for yy in (1.367, 1.443):
            hexnut(g, (x1, yy, zz), (s, 0, 0), 0.022, washer=True, lvl=1)
    # köşe levhası (kalkanın arka yüzünde) ve takviyeler
    plate(Split(g), [(s * 0.125, 1.30), (s * 0.26, 1.30), (s * 0.26, 1.51), (s * 0.125, 1.51)], [], 0.288, 0.2995, 'xy', None, PAINT,
          bev=0.002)
    for tri in ([(0.20, 1.455), (0.288, 1.455), (0.288, 1.51)], [(0.20, 1.355), (0.288, 1.355), (0.288, 1.30)]):
        plate(Split(g), tri, [], x0, x1, 'zy', None, PAINT)
    # köşe levhasını kalkana bağlayan tek cıvata (ref 07: her levhada iç kenarın ortasında tek kubbe baş, x ~0,21, y ~1,41)
    DOMES.append((s * 0.212, 1.41))
    hexnut(g, (s * 0.212, 1.41, 0.288), (0, 0, -1), 0.019, washer=False)
    oil(g, (s * 0.141, 1.40, -0.05), 0.04)


def brace(g, p0, p1):
    """Kalkanın arka yüzündeki köşebent (35 x 5 mm): yatay kanat levhada, dik kanat arkaya."""
    prof = [(-0.0175, 0.0), (0.0175, 0.0), (0.0175, -0.005), (-0.0125, -0.005), (-0.0125, -0.035), (-0.0175, -0.035)]
    sweep(g, [Vector((p0[0], p0[1], 0.30)), Vector((p1[0], p1[1], 0.30))], prof, None, PAINT, up=(0, 0, 1))


def shield(g):
    """İki levhalı kalkan (12,7 mm; 0,55 x 0,82): iç kenarlar x ±0,16; arkada '<' köşebent destekler, altta iki levhayı bağlayan
    sürekli köşebent; ön yüzde kubbe başlı cıvatalar (ref 07 dizilişi), somunları arkada."""
    for s in (1, -1):
        # 30°: pahın 45° kenarları da kopsun, ön ve arka yüz ayrı ada kalsın (60°'de pah yüzleri birleştiriyordu: uzak
        # görünüşte seyreltme levhayı tek düzleme çökertip ön yüzü atıyordu)
        box(Split(g, 30.0), (s * 0.435, 1.55, 0.30635), (0.55, 0.82, 0.0127), None, PAINT, bev=0.0025)
        with g.lvl(1):
            brace(g, (s * 0.245, 1.405), (s * 0.585, 1.672))
            brace(g, (s * 0.245, 1.405), (s * 0.650, 1.232))
        for (xx, yy) in ((0.56, 1.655), (0.43, 1.322), (0.632, 1.240), (0.61, 1.162), (0.27, 1.162)):
            DOMES.append((s * xx, yy))
            hexnut(g, (s * xx, yy, 0.295), (0, 0, -1), 0.019, washer=False)   # köşebendin kanadında
    # alt bağlama köşebendi (iki levhayı aralığın altından bağlar)
    prof = [(0.0, 0.0), (0.045, 0.0), (0.045, -0.005), (0.005, -0.005), (0.005, -0.040), (0.0, -0.040)]
    with g.lvl(1):      # 5 mm'lik köşebent uzak görünüşte kara çizgiye çöküyordu
        sweep(g, [Vector((-0.66, 1.14, 0.30)), Vector((0.66, 1.14, 0.30))], prof, None, PAINT, up=(0, 0, 1))
    # ön yüzde kubbe başlar
    for (xx, yy) in DOMES:
        rivet(g, (xx, yy, 0.3127), (0, 0, 1), 0.0115, None, PAINT, lvl=1)


# ================================================================ beşik ve top (beşik ekseninde: muyluya göre)
def cradle(g):
    """U oluk beşik: iki duvar (önü pahlı), taban, kızak dudakları, muylu pimleri ve göbekleri; sol arkada kurma makarası."""
    for s in (1, -1):
        wall = [(-0.42, -0.07), (0.27, -0.07), (0.30, -0.04), (0.30, 0.02), (-0.40, 0.02), (-0.42, 0.0)]
        plate(Split(g), wall, [], s * 0.063, s * 0.075, 'zy', None, PAINT, bev=0.002)
        with g.lvl(1):
            boxr(g, s * 0.055, s * 0.0632, 0.010, 0.020, -0.39, 0.29, None, PAINT)
        cyl(g, (s * 0.080, 0, 0), 0.035, 0.010, 'x', None, PAINT, n=22, bev=0.002)
        cyl(g, (s * 0.090, 0, 0), 0.022, 0.012, 'x', BRIGHT_C, BRIGHT, n=16)
    boxr(g, -0.075, 0.075, -0.085, -0.070, -0.30, 0.30, None, PAINT)
    # kurma makarası (sol arka, OP 909 s. 20): çatal, mil, oluklu makara
    with g.lvl(1):
        boxr(g, 0.075, 0.079, -0.066, -0.026, -0.425, -0.375, None, PAINT)
        cylp(g, (0.075, -0.046, -0.40), (0.098, -0.046, -0.40), 0.0055, BRIGHT_C, BRIGHT, n=8)
        lathe(g, (0, -0.046, -0.40), 'x', [(0.012, 0.0805), (0.030, 0.0805), (0.030, 0.0835), (0.025, 0.0862), (0.030, 0.0890),
                                          (0.030, 0.0920), (0.012, 0.0920)], None, PAINT, n=20, closed=True)
    oil(g, (0.09, -0.046, -0.40), 0.03)


def barrel(g):
    """Namlu (1,452 m; ağızda Ø 0,038, hafif genişleyen ağız: NAVPERS s. 167), namlu yayı kovanı (6 yarık dokuda), altıgen bilezik
    ve iki pimi, ön ve arka namlu yayları ve aradaki burç, iki kama çubuğu."""
    lathe(g, (0, BY, 0), 'z', [(0.0205, 0.52), (0.024, 0.53), (0.024, 1.12), (0.0215, 1.30), (0.0190, 1.395), (0.0195, 1.400),
                               (0.0225, 1.423), (0.0225, 1.430), (0.0105, 1.430), (0.0100, 1.37), (0.0, 1.37)], GUNC, STEEL, n=24)
    # yay kovanı: boru, ön dudak ve ön yüz
    lathe(g, (0, BY, 0), 'z', [(0.044, 0.950), (0.048, 0.953), (0.048, 1.097), (0.051, 1.100), (0.051, 1.112), (0.047, 1.116),
                               (0.024, 1.116)], GUNC, STEEL, n=28)
    cyl(g, (0, BY, 0.9225), 0.0647, 0.055, 'z', GUNC, STEEL, n=6, bev=0.004)
    with g.lvl(1):
        for sy in (-1, 1):
            cylp(g, (0, BY + sy * 0.054, 0.922), (0, BY + sy * 0.072, 0.922), 0.0048, BRIGHT_C, BRIGHT, n=8)
            sphere(g, (0, BY + sy * 0.0735, 0.922), 0.0058, BRIGHT_C, BRIGHT, n=8, m=4)
    # yaylar ve burç
    helix(g, Vector((0, BY, 0.625)), Vector((0, BY, 0.893)), 0.0372, 0.0042, 11.0, lvl=1)
    helix(g, Vector((0, BY, 0.537)), Vector((0, BY, 0.612)), 0.0362, 0.0052, 5.0, lvl=1)
    cyl(g, (0, BY, 0.6185), 0.041, 0.013, 'z', GUNC, STEEL, n=20)
    for s in (1, -1):
        boxr(g, s * 0.045, s * 0.057, -0.010, 0.025, 0.50, 0.90, GUNC, STEEL, bev=0.002)
    for z in (0.62, 0.80):
        oil(g, (0, BY + 0.04, z), 0.05)


def casing(g):
    """Kovan (breech casing): gövde, yan raylar, tampon, çift dolum durdurucu, alt kulak, solda kilit kolu ve durdurma levhası,
    üstte şarjör mandalı kolu."""
    prism(g, [(0.535, -0.035), (0.535, 0.082), (0.517, 0.100), (-0.314, 0.100), (-0.314, -0.035)], -0.055, 0.055, 'zy', GUNC, STEEL,
          bev=0.004)
    for s in (1, -1):
        boxr(g, s * 0.055, s * 0.062, -0.008, 0.008, -0.30, 0.52, GUNC, STEEL, bev=0.0015)
        with g.lvl(1):
            boxr(g, s * 0.055, s * 0.0585, 0.040, 0.070, -0.29, 0.50, GUNC, STEEL)
    # tampon (ön üst): taban ve silindir
    boxr(Drop(g, (0, -1, 0)), -0.032, 0.032, 0.098, 0.112, 0.400, 0.530, GUNC, STEEL, bev=0.003)
    cyl(g, (0, 0.118, 0.465), 0.020, 0.13, 'z', GUNC, STEEL, n=16, bev=0.003)
    hexnut(g, (0, 0.118, 0.530), (0, 0, 1), 0.020, col=GUNC, cls=STEEL, washer=False, lvl=1)
    # çift dolum durdurucu: blok ve sol yandaki topuzlu kol
    boxr(Drop(g, (0, -1, 0)), -0.030, 0.036, 0.098, 0.130, 0.330, 0.395, GUNC, STEEL, bev=0.003)
    with g.lvl(1):
        cylp(g, (0.036, 0.115, 0.36), (0.052, 0.115, 0.36), 0.006, GUNC, STEEL, n=8)
        sphere(g, (0.056, 0.115, 0.36), 0.0085, HANDK, STEEL, n=10, m=5)
    # alt kulak
    boxr(Drop(g, (0, 1, 0)), -0.035, 0.035, -0.066, -0.033, 0.240, 0.375, GUNC, STEEL, bev=0.003)
    # kilit kolu (sol önde, aşağı ve arkaya)
    with g.lvl(1):
        cyl(g, (0.0645, -0.014, 0.480), 0.012, 0.010, 'x', GUNC, STEEL, n=12)
        cylp(g, (0.068, -0.014, 0.480), (0.072, -0.058, 0.445), 0.0055, GUNC, STEEL, n=8)
        sphere(g, (0.072, -0.062, 0.442), 0.0095, HANDK, STEEL, n=10, m=5)
        # durdurma levhası
        boxr(g, 0.055, 0.0605, -0.026, 0.016, 0.435, 0.468, GUNC, STEEL, bev=0.001)
    # şarjör mandalı kolu (davulun arkasında, sağda): yatak bloğu, kıvrık kol, kanatlı uç
    boxr(Drop(g, (0, -1, 0)), -0.046, -0.014, 0.098, 0.124, -0.082, -0.018, GUNC, STEEL, bev=0.003)
    cyl(g, (-0.030, 0.116, -0.050), 0.009, 0.036, 'x', GUNC, STEEL, n=10)
    sweep(g, [Vector((-0.030, 0.118, -0.050)), Vector((-0.030, 0.19, -0.046)), Vector((-0.030, 0.255, -0.034)),
              Vector((-0.030, 0.285, -0.026))], [(-0.010, -0.004), (0.010, -0.004), (0.010, 0.004), (-0.010, 0.004)], GUNC, STEEL,
          up=(1, 0, 0))
    # kanat: kolun ucunda dik, oval levha (eksen x)
    lathe(g, (-0.030, 0.302, -0.024), 'x', [(0.0, -0.004), (0.017, -0.004), (0.020, 0.0), (0.017, 0.004), (0.0, 0.004)], HANDK, STEEL,
          n=14, M=Sc(1.0, 1.3, 1.0))
    oil(g, (0, 0.10, 0.45), 0.06)


def trigger_housing(g):
    """Tetik kutusu (kovanın arkasında, üstü kovandan yüksek, önü pahlı), alt kulak, solda tetik; arka kapak (Ø 0,19, halka
    oluklar, arka yüzde iç içe basamaklar)."""
    prism(g, [(-0.314, -0.040), (-0.314, 0.130), (-0.350, 0.180), (-0.547, 0.180), (-0.547, -0.040)], -0.060, 0.060, 'zy', GUNC, STEEL,
          bev=0.005)
    boxr(Drop(g, (0, 1, 0)), -0.030, 0.030, -0.110, -0.038, -0.410, -0.318, GUNC, STEEL, bev=0.004)
    with g.lvl(1):
        cyl(g, (0.064, -0.030, -0.440), 0.009, 0.008, 'x', GUNC, STEEL, n=10)
        cylp(g, (0.066, -0.030, -0.440), (0.069, -0.098, -0.462), 0.0055, HANDK, STEEL, n=8)
        sphere(g, (0.069, -0.101, -0.463), 0.0072, HANDK, STEEL, n=8, m=4)
        # kutu kapağının vidaları
        for zz in (-0.36, -0.50):
            for sy in (0.0, 0.14):
                cyl(g, (0.061, sy, zz), 0.0055, 0.003, 'x', GUNC, STEEL, n=8, lvl=2)
                cyl(g, (-0.061, sy, zz), 0.0055, 0.003, 'x', GUNC, STEEL, n=8, lvl=2)
    lathe(g, (0, BY, 0), 'z', [(0.0, -0.7825), (0.034, -0.7825), (0.037, -0.7795), (0.068, -0.7795), (0.084, -0.7725), (0.0925, -0.7605),
                               (0.095, -0.745), (0.095, -0.702), (0.0915, -0.6985), (0.0915, -0.6915), (0.095, -0.688), (0.095, -0.612),
                               (0.0915, -0.6085), (0.0915, -0.6015), (0.095, -0.598), (0.095, -0.556), (0.088, -0.550),
                               (0.075, -0.547), (0.0, -0.547)], GUNC, STEEL, n=40)


def sight(g):
    """Halka nişangâh (ref 05, 09, 12): kovanın üstünde, davulun arkasında döküm A destek (iki pencere); önde ayaklı ön halka
    (Ø 0,27 / 0,18 / 0,09, 12 kol, ortada artı ve boncuk), arkada altıgen pimli gez kolu ve gez halkası (Ø 0,04)."""
    outer = [(-0.020, 0.100), (-0.245, 0.100), (-0.315, 0.255), (-0.315, 0.282), (-0.030, 0.282), (-0.030, 0.255)]
    holes = [[(-0.048, 0.125), (-0.122, 0.125), (-0.152, 0.236), (-0.052, 0.236)],
             [(-0.150, 0.125), (-0.222, 0.125), (-0.282, 0.236), (-0.180, 0.236)]]
    # destek, ayak ve gez pimi topun koyu çeliği (ref 01, 05, 12: nişangâh topun parçası, kundağın boyasında değil)
    plate(g, outer, holes, 0.016, 0.040, 'zy', GUNC, STEEL, bev=0.002)
    with g.lvl(1):
        # ayak ve kelepçe (iki T vidası)
        boxr(g, 0.014, 0.046, 0.282, 0.300, -0.058, -0.022, GUNC, STEEL, bev=0.002)
        for zz in (-0.050, -0.030):
            cylp(g, (0.046, 0.291, zz), (0.060, 0.291, zz), 0.0035, BRIGHT_C, BRIGHT, n=6)
            cylp(g, (0.060, 0.283, zz), (0.060, 0.299, zz), 0.0035, BRIGHT_C, BRIGHT, n=6)
    RC = (0.030, 0.460, -0.040)
    cylp(g, (0.030, 0.298, -0.040), (0.030, 0.328, -0.040), 0.0042, BLACK_C, BLACK, n=8, lvl=1)
    with g.lvl(1):
        for R in (0.135, 0.090, 0.045):
            torus(g, RC, 'z', R, 0.0025, BLACK_C, BLACK, n=max(24, int(R * 330)), m=5)
        for k in range(12):
            a = 2 * math.pi * k / 12
            cylp(g, (RC[0] + 0.045 * math.cos(a), RC[1] + 0.045 * math.sin(a), RC[2]),
                 (RC[0] + 0.135 * math.cos(a), RC[1] + 0.135 * math.sin(a), RC[2]), 0.0019, BLACK_C, BLACK, n=4)
    with g.lvl(2):
        cylp(g, (RC[0] - 0.045, RC[1], RC[2]), (RC[0] + 0.045, RC[1], RC[2]), 0.0015, BLACK_C, BLACK, n=4)
        cylp(g, (RC[0], RC[1] - 0.045, RC[2]), (RC[0], RC[1] + 0.045, RC[2]), 0.0015, BLACK_C, BLACK, n=4)
        sphere(g, RC, 0.004, BLACK_C, BLACK, n=8, m=4)
    # gez kolu: altıgen pim, kol, halka
    hexnut(g, (0.040, 0.268, -0.300), (1, 0, 0), 0.020, col=GUNC, cls=STEEL, washer=False, lvl=1)
    sweep(g, [Vector((0.031, 0.270, -0.300)), Vector((0.031, 0.438, -0.296))], [(-0.006, -0.003), (0.006, -0.003), (0.006, 0.003),
          (-0.006, 0.003)], HANDK, STEEL, up=(1, 0, 0))
    lathe(g, (0.030, 0.460, -0.296), 'z', [(0.0065, -0.004), (0.020, -0.004), (0.022, 0.0), (0.020, 0.004), (0.0065, 0.004),
                                          (0.0062, 0.0)], HANDK, STEEL, n=18, closed=True)


def rests(g):
    """Omuz destekleri (OP 909 s. 9: yastık yüzü muylu ekseninden 0,902 m geride; ref 01, 05, 12): kovanın arkasından geçen
    çapraz boru, uçlarında kelepçe; bükük destek boruları; hilaller (çelik sırt, iç yüzde deri yastık); kısa kayış ilmekleri."""
    cylp(g, (-0.232, 0.030, -0.660), (0.232, 0.030, -0.660), 0.0175, RESTC, BLACK, n=14)
    for s in (1, -1):
        boxr(g, s * 0.215, s * 0.250, 0.006, 0.054, -0.684, -0.636, RESTC, BLACK, bev=0.004)
        with g.lvl(1):
            cylp(g, (s * 0.232, 0.054, -0.660), (s * 0.232, 0.070, -0.660), 0.0045, HANDR, BLACK, n=6)
            cylp(g, (s * 0.218, 0.074, -0.660), (s * 0.246, 0.074, -0.660), 0.0035, HANDR, BLACK, n=6)
        tube_segs(g, [(s * 0.232, 0.030, -0.684), (s * 0.232, 0.062, -0.714), (s * 0.226, 0.092, -0.785), (s * 0.221, 0.104, -0.866)],
                  0.0115, RESTC, BLACK, n=10)
        # hilal: lathe açıları a = 180° - α (α: önden yukarı), α -110° … 125°
        a0, a1 = math.radians(55.0), math.radians(290.0)
        lathe(g, (0, 0.070, -0.990), 'x', rrect_prof(0.117, 0.133, s * 0.200, s * 0.240, 0.004), RESTC, BLACK, n=28, closed=True,
              a0=a0, a1=a1)
        lathe(g, (0, 0.070, -0.990), 'x', rrect_prof(0.086, 0.1185, s * 0.195, s * 0.245, 0.011), PADH, LEATHER, n=28, closed=True,
              a0=a0, a1=a1)
        # boynuz uçları (yuvarlak)
        for ad in (-110.0, 125.0):
            al = math.radians(ad)
            sphere(g, (s * 0.220, 0.070 + 0.110 * math.sin(al), -0.990 + 0.110 * math.cos(al)), 0.0235,
                   HANDR if ad < 0 else RESTC, BLACK, n=12, m=6, M=Sc(1.05, 1.0, 1.0))
        # kayış: kelepçenin altından aşağı ve hilalin alt boynuzuna (kanvas dokuma, tokalı)
        A = Vector((s * 0.232, 0.004, -0.676))
        Bm = Vector((s * 0.230, -0.135, -0.84))
        Cp = Vector((s * 0.222, -0.040, -1.010))
        pts = []
        for k in range(12):
            t = k / 11
            pts.append(A * (1 - t) ** 2 + Bm * (2 * (1 - t) * t) + Cp * (t * t))
        sweep(g, pts, [(-0.0016, -0.020), (0.0016, -0.020), (0.0016, 0.020), (-0.0016, 0.020)], STRAPC, CANVAS, up=(1, 0, 0),
              pat=P_WEAVE)
        q = pts[3]
        dq = (pts[4] - pts[2]).normalized()
        with g.lvl(1):
            with g.at(Tr(*q) @ frame(dq)):
                box(g, (0, 0, 0), (0.048, 0.007, 0.030), STEEL_C, STEEL, bev=0.0015)


def pouch(g):
    """Kovan torbası (kanvas) ve çelik ağız çerçevesi, beşiğin altında, muylunun önünden arkasına (z' +0,10 … -0,29). Derinliği
    muylu ekseninden en çok ~0,19 m: daha derini 12–60° yükselişte mil gövdesine girerdi (RAPOR.md)."""
    with g.lvl(1):
        for s in (1, -1):
            boxr(g, s * 0.064, s * 0.071, -0.100, -0.085, -0.29, 0.10, None, PAINT)
        for zz in (0.0965, -0.2865):
            boxr(g, -0.071, 0.071, -0.100, -0.085, zz - 0.0035, zz + 0.0035, None, PAINT)
    # torba: z' istasyonları boyunca U kesit (yanlar hafif şişkin), uçlar düz; dikiş ve kırışıklık dokuda
    st = [(0.098, 0.172), (0.07, 0.180), (0.02, 0.186), (-0.04, 0.190), (-0.10, 0.190), (-0.16, 0.186), (-0.22, 0.190), (-0.26, 0.192),
          (-0.288, 0.184)]
    half = [(1.00, 0.00), (1.10, 0.22), (1.15, 0.42), (1.11, 0.62), (0.98, 0.78), (0.76, 0.90), (0.42, 0.975), (0.0, 1.0)]
    sec = half + [(-a, b) for (a, b) in half[-2::-1]]
    top = -0.099
    bm = bmesh.new()
    rings = []
    for (zz, dp) in st:
        D = dp + top            # ağızdan dibe derinlik (dp: dibin muylu ekseninden derinliği)
        ring = []
        for (fx, fy) in sec:
            jit = 0.0035 * (rnd.random() - 0.5) * (fy > 0.05)
            ring.append(bm.verts.new((fx * 0.066 + jit, top - fy * D + jit * 0.5, zz)))
        rings.append(ring)
    n = len(sec)
    for i in range(len(rings) - 1):
        A, B = rings[i], rings[i + 1]
        for k in range(n - 1):
            bm.faces.new((A[k], A[k + 1], B[k + 1], B[k]))
    for ring in (rings[0], rings[-1]):
        bm.faces.new(ring)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    g.put(bm, BAGC, CANVAS, P_WEAVE)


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


def paint(P):
    """Boyadan önce: gizli dokuların ortam gölgesi; davulun arka yüzünde delik ve yarıklar, yay kovanının yarıkları; elle aşınan
    yerler (boya incelir, çelik parlar, deri parlar); namlu boyunca ve kalkan önünde is; kaidede ve flanşta toz ve çamur;
    bağlama somunlarında ve kalkan cıvatalarında pas ve akıntısı, kalkanın alt kenarında pas; torbada leke ve kırışık; boş
    kovan ağzında is; kalkan levhalarında koşucunun dikey akıntısının yarısı geri alınır."""
    np = _np()
    unhide_ao(P.AO, P.AOS, P.cover)
    x, y, z = P.x, P.y, P.z
    cov = P.cover
    C = P.C
    lin = P.lin_hex
    near = lambda h: np.all(np.abs(C - lin(h)) < 0.0004, axis=-1)
    ones3 = np.ones((1, 1, 3), np.float32)
    pit = cov & (P.pid == P.PID['pitch'])
    yaw = cov & (P.pid == P.PID['yaw'])
    base = cov & (P.pid == P.PID['base'])
    K = P.K

    def dark(hole, rim, k=0.07):
        nonlocal C
        C = np.where(hole[..., None], C * k, C)
        C = np.where(rim[..., None], C * 0.78, C)
        P.H = P.H - 0.003 * hole

    # 1. davulların arka yüzü: göbek deliği, 8 delik, iki sıra yarık (ref 12)
    for Mw in DRUMS:
        A = np.array([[Mw[i][j] for j in range(3)] for i in range(3)], np.float64)
        b = np.array([Mw[i][3] for i in range(3)], np.float64)
        Ai = np.linalg.inv(A)
        dx_, dy_, dz_ = x - b[0], y - b[1], z - b[2]
        lx = Ai[0, 0] * dx_ + Ai[0, 1] * dy_ + Ai[0, 2] * dz_
        ly = Ai[1, 0] * dx_ + Ai[1, 1] * dy_ + Ai[1, 2] * dz_
        lz = Ai[2, 0] * dx_ + Ai[2, 1] * dy_ + Ai[2, 2] * dz_
        nlz = Ai[2, 0] * P.nx + Ai[2, 1] * P.ny + Ai[2, 2] * P.nz
        rho = np.hypot(lx, ly)
        ang = np.arctan2(ly, lx)
        face = cov & (nlz < -0.85) & (np.abs(lz - 0.004) < 0.0015) & (rho < 0.139) & (rho > 0.026)
        if face.any():
            hole = np.zeros_like(face)
            for k in range(8):
                a = math.radians(22.5 + 45.0 * k)
                hole |= np.hypot(lx - 0.070 * math.cos(a), ly - 0.070 * math.sin(a)) < 0.0105
            rimh = np.zeros_like(face)
            for k in range(8):
                a = math.radians(22.5 + 45.0 * k)
                dd = np.hypot(lx - 0.070 * math.cos(a), ly - 0.070 * math.sin(a))
                rimh |= (dd >= 0.0105) & (dd < 0.0135)
            s1 = (np.abs(rho - 0.100) < 0.0030) & (np.abs(((ang + np.pi / 16) % (np.pi / 8)) - np.pi / 16) * 0.100 < 0.0105)
            s2 = (np.abs(rho - 0.124) < 0.0027) & (np.abs(((ang + np.pi / 24) % (np.pi / 12)) - np.pi / 24) * 0.124 < 0.0085)
            dark(face & (hole | s1 | s2), face & rimh, 0.08)
        hub = cov & (nlz < -0.85) & (np.abs(lz + 0.004) < 0.0015) & (rho < 0.009)
        dark(hub, cov & np.zeros_like(hub), 0.1)

    # 2. namlu yayı kovanı (ref 04): önde üç uzun pencere (90°, 210°, 330°; içinde ön yayın sarımları görünür), arkada öbür
    # üç açıda kısa yarık; kama çubuklarının dış yüzünde ikişer uzun yarık
    rr = np.hypot(x, y - (TY + BY))
    sang = np.arctan2(y - (TY + BY), x)
    sc = pit & (np.abs(rr - 0.048) < 0.0015) & (z > TZ + 0.955) & (z < TZ + 1.095)
    if sc.any():
        da = np.abs(((sang - np.pi / 2 + np.pi / 3) % (2 * np.pi / 3)) - np.pi / 3) * 0.048
        zc = np.clip(z, TZ + 1.000 + 0.0095, TZ + 1.086 - 0.0095)
        d = np.hypot(da, z - zc)
        win = sc & (d < 0.0095)
        # sarımlar: 12 mm adımlı helezon, pencerenin içinde açık çelik çizgiler
        ph = ((z - TZ) / 0.012 - sang / (2 * np.pi)) % 1.0
        coil = win & (ph < 0.42)
        gap = win & ~coil
        lit = 0.75 + 0.5 * np.clip(np.cos((ph / 0.42 - 0.5) * np.pi), 0, 1)
        C = np.where(gap[..., None], C * 0.05, C)
        C = np.where(coil[..., None], lin(0x34383C) * lit[..., None], C)
        C = np.where((sc & (d >= 0.0095) & (d < 0.0120))[..., None], C * 0.78, C)
        P.H = P.H - 0.0032 * gap - 0.0014 * coil * (1.2 - lit)
        P.GL = P.GL + 0.15 * coil
        db = np.abs(((sang - np.pi / 6 + np.pi / 3) % (2 * np.pi / 3)) - np.pi / 3) * 0.048
        zb = np.clip(z, TZ + 0.962 + 0.0055, TZ + 0.992 - 0.0055)
        d2 = np.hypot(db, z - zb)
        dark(sc & (d2 < 0.0055), sc & (d2 >= 0.0055) & (d2 < 0.0078), 0.06)
    ax_ = np.abs(x)
    bars = pit & (np.abs(ax_ - 0.057) < 0.0012) & (np.abs(P.nx) > 0.9) & (y > TY - 0.010) & (y < TY + 0.025)
    if bars.any():
        sl = np.zeros_like(bars)
        rim = np.zeros_like(bars)
        for (z0, z1) in ((0.555, 0.665), (0.735, 0.855)):
            zz = np.clip(z, TZ + z0 + 0.0055, TZ + z1 - 0.0055)
            dd = np.hypot(y - (TY + 0.0075), z - zz)
            sl |= dd < 0.0055
            rim |= (dd >= 0.0055) & (dd < 0.0075)
        dark(bars & sl, bars & rim, 0.06)

    # 3. elle aşınan yerler
    w = np.clip((P.fbm(x * 30, y * 30, z * 30, 2) - 0.40) / 0.2, 0, 1)
    hand = cov & near(HAND)
    if hand.any():
        C = np.where(hand[..., None], P.mix(C * 1.06, lin(0x76787A) * (0.8 + 0.4 * P.hi)[..., None], 0.62 * w), C)
        P.GL = P.GL + 0.25 * hand * w
    handk = cov & near(HANDK)
    if handk.any():
        C = np.where(handk[..., None], P.mix(C, lin(0x8A8E92) * (0.85 + 0.3 * P.hi)[..., None], 0.5 * (0.4 + 0.6 * w)), C)
        P.GL = P.GL + 0.3 * handk
    handr = cov & (near(HANDR) | near(HANDD))
    if handr.any():
        C = np.where(handr[..., None], P.mix(C, lin(0x6E7276) * (0.8 + 0.4 * P.hi)[..., None], 0.5 * w), C)
        P.GL = P.GL + 0.2 * handr * w
    pad = cov & near(PADH)
    if pad.any():
        # omuza değen iç yüz (hilalin içi) koyu ve parlak, öbür yüzler sürtünmüş, benekli
        rho = np.hypot(y - (TY + 0.070), z - (TZ - 0.990))
        inner = pad & (rho < 0.0905)
        C = np.where(pad[..., None], C * (0.9 + 0.2 * P.n2)[..., None], C)
        C = np.where(inner[..., None], C * (0.78 + 0.1 * w)[..., None], C)
        P.GL = P.GL + 0.12 * pad + 0.16 * inner

    # 4. is: namlu boyunca geriye sönen (koşucunun küresine ek), kalkanın önünde aralığın çevresinde hafif
    tipz = TZ + TIP[2]
    bar = pit & (rr < 0.056) & (z > TZ + 0.90)
    if bar.any():
        sa = np.clip(1 - (tipz - z) / 0.55, 0, 1) ** 1.7 * (0.65 + 0.35 * P.fbm(x * 20, y * 20, z * 6, 3))
        C = np.where(bar[..., None], P.mix(C, lin(0x17150F) * ones3, (0.7 * sa)[..., None] * ones3), C)
    sf = yaw & (P.nz > 0.9) & (z > 0.31) & (np.abs(x) < 0.45) & (y > 1.2) & (y < 1.85)
    if sf.any():
        ss = 0.30 * np.clip(1 - (np.abs(x) - 0.16) / 0.22, 0, 1) * np.clip(1 - np.abs(y - 1.51) / 0.32, 0, 1) * \
            (0.5 + 0.5 * P.fbm(x * 9, y * 9, z, 3))
        C = np.where(sf[..., None], P.mix(C, lin(0x1E1C18) * ones3, ss[..., None] * ones3), C)

    # 5. kaidede toz ve çamur: dipte koyulaşan, flanşta ve basamakta birikmiş
    low = base & ((P.cls == K.PAINT) | (P.cls == K.CONCRETE)) & (y < 0.45)
    if low.any():
        n_ = P.fbm(x * 6 + 1, y * 6, z * 6 + 3, 3)
        amt = np.clip((0.45 - y) / 0.33, 0, 1) ** 1.3 * (0.22 + 0.4 * n_)
        C = np.where(low[..., None], P.mix(C, lin(DUST) * (0.85 + 0.3 * P.hi)[..., None], amt[..., None] * ones3), C)
        mud = low & (y < 0.16) & (P.fbm(x * 18, y * 18, z * 18, 2) > 0.52)
        C = np.where(mud[..., None], P.mix(C, lin(MUD), 0.35), C)
    con = base & (P.cls == K.CONCRETE)
    if con.any():
        wet = np.clip(1 - y / 0.05, 0, 1) * (0.5 + 0.5 * P.fbm(x * 4, y * 4, z * 4, 2))
        C = np.where(con[..., None], P.mix(C, lin(0x6E6A60) * ones3, (0.45 * wet)[..., None] * ones3), C)

    # 6. pas: bağlama somunları ve çevresi, flanşın dış kenarına akıntı; kalkan cıvataları ve alt kenarı
    rust = np.zeros_like(x)
    for (nx_, ny_, nz_) in NUTS:
        dd = np.sqrt((x - nx_) ** 2 + (z - nz_) ** 2)
        rust = np.maximum(rust, base * np.clip(1 - dd / 0.050, 0, 1) ** 1.2 * (y < 0.21) * 0.8)
        # akıntı: flanşın yan yüzünde, cıvatanın hizasında aşağı
        rn = np.hypot(x, z) + 1e-6
        dang = np.abs((x * nx_ + z * nz_) / (rn * 0.335) - 1.0)
        edge = base & (rn > 0.375) & (y < 0.155) & (y > 0.095)
        rust = np.maximum(rust, edge * np.clip(1 - dang / (0.0010 + 0.0012 * P.n2), 0, 1) * 0.6)
    for (bx, by_) in DOMES:
        dd = np.hypot(x - bx, y - by_)
        f_ = yaw & (np.abs(P.nz) > 0.8) & (z > 0.28) & (z < 0.33)
        halo = np.clip(1 - dd / 0.022, 0, 1) * 0.55
        stre = np.exp(-((x - bx) / (0.004 + 0.003 * P.n1)) ** 2) * np.clip(1 - (by_ - y) / (0.07 + 0.08 * P.n2), 0, 1) * (y < by_) * 0.45
        rust = np.maximum(rust, f_ * np.maximum(halo, stre))
    sh = yaw & (np.abs(P.nz) > 0.8) & (z > 0.28) & (z < 0.33) & (np.abs(x) > 0.15) & (y < 1.2)
    rust = np.maximum(rust, sh * np.clip(1 - (y - 1.14) / (0.03 + 0.05 * P.n2), 0, 1) * (P.fbm(x * 25, y * 5, z, 2) > 0.45) * 0.55)
    rust *= (0.6 + 0.6 * P.fbm(x * 30 + 2, y * 30, z * 30 + 5, 3))
    C = P.mix(C, lin(RUST) * (0.7 + 0.5 * P.hi)[..., None], np.clip(rust, 0, 0.85)[..., None] * ones3)

    # 7. torba: kırışık (dikine sarkan), dipte koyu leke ve sıcak kovan izi; kayış kenarında kir
    bag = cov & (P.cls == K.CANVAS) & pit
    if bag.any():
        cr = P.fbm(x * 55, y * 9, z * 55, 3)
        P.H = P.H + 0.0009 * bag * (cr - 0.5)
        C = np.where(bag[..., None], C * (0.92 + 0.16 * cr)[..., None], C)
        st_ = bag & (P.fbm(x * 14 + 4, y * 14, z * 14 + 1, 3) > 0.56)
        C = np.where(st_[..., None], P.mix(C, lin(0x4A4434), 0.35), C)
        bot = bag & (y < TY - 0.15)
        C = np.where(bot[..., None], P.mix(C, lin(0x3A362C), 0.25 * (0.5 + P.n2)[..., None]), C)

    # 8. boş kovanların ağzında is
    if MOUTHS:
        br = cov & (P.cls == K.BRASS) & base
        for (mx, my, mz) in MOUTHS:
            dd = np.sqrt((x - mx) ** 2 + (y - my) ** 2 + (z - mz) ** 2)
            m_ = br & (dd < 0.022)
            C = np.where(m_[..., None], P.mix(C, lin(0x24201A), 0.75 * np.clip(1 - dd / 0.022, 0, 1)[..., None]), C)

    # 9. koşucunun dikey akıntısının yarısı geri alınır: kalkan levhaları ve dolap (uzun düz yüzde oluklu sac gibi duruyordu)
    painted = cov & (P.cls == K.PAINT) & (((P.pid == P.PID['yaw']) & (z > 0.28) & (np.abs(x) > 0.15)) | (base & (np.hypot(x, z) > 1.5)))
    sd = 1 - np.clip((np.abs(P.ny) - 0.35) / 0.35, 0, 1)
    stk = P.fbm(x * 13 + 5.0, y * 0.55, z * 13, 3)
    dk = 0.26 * WEAR * sd * np.clip((stk - 0.47) / 0.22, 0, 1) * painted
    C = C / (1 - 0.5 * dk)[..., None]
    P.C = C
