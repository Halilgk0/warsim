# 57 mm S-60 (1950; 57-мм автоматическая зенитная пушка С-60) dört tekerlekli arabasında, ateş duruşunda: ayrıntılı model
# (2026-12-19). Düzen müze fotoğraflarından (St Petersburg topçu müzesi, Saratov, Kyiv, Zagan, Skarżysko, Varşova MPTW,
# Kecel, Hatzerim; S/hava/ref/aa57 ve S/hava/cikti/aa57/aday) ve S/hava/veri/aa57.md'den; plan ve tahminler
# S/hava/cikti/aa57/plan.md.
#   - Araba: balık sırtı iki yan kiriş, ortada döner tabla kutusu; dört tek teker yaprak yaylarda, ateşte yerden 5 cm kalkık;
#     dört vidalı kriko: önde ve arkada kirişlerin ucunda eksen üstünde, iki yanda açılmış kolların ucunda. -z ucunda yerde
#     yatan çeki oku (fren hortumu ve kablo), +z ucunda öne yatırılmış yürüyüş kilidi ve kırmızı reflektörler.
#   - Dönen kısım: D biçimli tabla (baklava sac), iki yanak levhası (muylu yatakları), iki ayrı kalkan yarısı (2,04 m;
#     önden menteşeli, dalgalı tepeli üst kapaklar, nişan pencereleri: solda içte, sağda dışta; önlerinde sandıklar),
#     kalkan aralığında iki çekme tipi yaylı denge silindiri (mermi burunlu gövdeler) ve kama biçimli kaidesi. Yükseliş:
#     beşiğin altında ortada dişli yay, pinyonu ön kutunun üstünde; mil sol yanaktan açılı kutuya, tabladan sol nişancının
#     sütununa (AZP G1: başlık kutusu, üstünde yukarı bakan iki kadranlı alıcı, ortak milde başlığın iki yanında el çarkı,
#     dışında ESP-57 servo motoru); hazır tarak rafı (4 tarak), oturak, ayak tetiği. Sağda (-x) dönüş: iki hızlı iki el
#     çarkı (arkaya bakar), sütun üstünde otomatik nişangâh (kolimatörü sağ pencerenin arkasında, beşiğe çubukla bağlı),
#     alıcı, servo motoru, iki oturak.
#   - Beşik: silindir kovan ve altında geri tepme freni silindiri, gövde (alıcı kutusu), muylu bloğu, solda 4 fişeklik
#     tarak yatay besleme masasında, sağda boş tarak oluğu, altta ortada dişli yay, sağ muylu ucunda nişangâh krankı, alta
#     denge silindiri çatalları.
#   - Namlu: 85 çap (4,85 m frenle), 5 sıra × 8 delikli namlu freni; geri tepme 325–370 mm (ref 05 kesit çizimi).
# Ölçüler: muylu ekseni yerden 1,66 m, kaidenin 0,25 m arkasında; namlu ağzı muylunun 4,40 m önünde (87°'de 6,05 m: Saratov
# müzesi levhası "ateş duruşunda yükseklik 6,0 m"); kama yüzü 0,45 m arkada. Parçalar: base, yaw, pitch, recoil; la0/lb0 ve
# la1/lb1 denge silindirleri, la2/lb2 nişangâh çubuğu.
# Yüzeyler (MODELCI "Surfaces"): boyalı her şey PAINT (somun ve cıvatalar da: aşağıdaki sarmalayıcılar), dişliler, zincir,
# mekanizma ve yağlı çelik STEEL, kriko vidaları, kayan kılavuzlar, denge silindiri kolları, namlu ağzı içi BRIGHT,
# kovanlar ve tapalar BRASS / COPPER.
import random
from toplar_kit import *

BOYA = 0x4E5B33        # 4BO koruma yeşili (dönemin Sovyet topçusu; oyunun Sovyet topları: structures.ts GUN_PAINT 'sov')
PRIMER = 0x6A3B2B      # kırmızı-kahve astar
WEAR = 1.0             # sahada yıpranmış
DUST = 0x8E836C        # Doğu Avrupa / Rus bozkırı balçık toprağının gri-kahve tozu (aa76 ile aynı ordu ve arazi)
MUD = 0x4A3F31         # kara topraklı çamur
PITCH = (0.0, 1.66, -0.25)
TIP = (0.0, 0.0, 4.40)
ELEV = (-4.0, 87.0)    # ru.wiki / weaponsystems: -4 (-2) … +87
BEVEL = 0.008
SOOT = 0.7
LOD_TRIS = (18000, 3000)
D = 0x2E3133           # koyu çelik (mekanizma)
PROJ = 0x3A3D3F        # mermi gövdesi (boyası belgelenmedi: koyu çelik, oyundaki gibi)
FUZE = 0xA9A49A        # MGZ-57 tapa
CASE = BRASS_C         # kovan (pirinç, oyundaki gibi)
RED = 0x9A1E16         # reflektör camı
TY, TZ = PITCH[1], PITCH[2]

DECK = 0.72                          # dönen tablanın üstü
DECK_R = 1.28                        # tablanın arka yayı
DECK_X = 1.02                        # tablanın yan kenarları (kalkan genişliği)
WR, WW = 0.445, 0.22                 # teker yarıçapı ve eni
WX, WY, WZ = 0.88, 0.50, 2.10        # teker ekseni (x), merkez yüksekliği (5 cm kalkık), dingiller (z)
SX = 0.66                            # yan kirişlerin gövde levhası
JZ = 1.95                            # ön ve arka kriko
OX, OZ = 1.55, 0.0                   # yan kol krikoları (x) ve kol menteşesi (z)
CH0, CH1 = 0.205, 0.265              # yanakların iç ve dış yüzü
SH0, SH1 = 0.195, 0.203              # kalkan levhasının arka ve ön yüzü
SHI, SHO = 0.165, 1.02               # kalkan yarılarının iç ve dış kenarı (|x|; toplam en 2,04 m = "походное 2054 мм")
HL = 1.93                            # kalkan kapağının menteşe çizgisi (Zagan önden)
WIN = {1: (0.34, 0.58), -1: (-0.80, -0.58)}   # nişan pencereleri: solda içte, sağda dışta (Zagan, ref 01, 02)
W0, W1 = 1.52, 2.08                  # pencerenin altı ve üstü
# Yükseliş: beşiğin altında, ortada dişli yay (Saratov önden: kalkan aralığında dişli; ref 04: beşiğin altında yay),
# pinyonu önde-altta, mili sol yanaktan geçip açılı kutuya, oradan tabladaki dişli kutusuna ve sol nişancının sütununa.
SEC_X = 0.0                          # dişli yayın ortası (x; iki denge silindirinin arasında)
SEC_R = 0.50                         # diş ucu yarıçapı
SEC_W = 0.03
PIN_A = -62.0                        # pinyonun açısı (dünya, muyluya göre: 0 ön, -90 alt)
PIN_R = 0.05
PIN_C = SEC_R + PIN_R - 0.01         # pinyon merkezinin muyluya uzaklığı (dişler 1 cm geçer)
PZ = TZ + PIN_C * math.cos(math.radians(PIN_A))
PY = TY + PIN_C * math.sin(math.radians(PIN_A))
EVX, EVZ = 0.70, -0.72               # yükseliş sütunu
TVX, TVZ = -0.63, -0.66              # dönüş sütunu (nişangâh sağ pencerenin arkasında)
BX = 0.095                           # denge silindirleri (|x|; Zagan, Saratov önden)
rnd = random.Random(5760)

# Boyalı yapıdaki somun ve cıvatalar topla birlikte boyalıdır (kitin varsayılanı çelik).
_kit_hexnut, _kit_bolt_ring, _kit_bolt_line = hexnut, bolt_ring, bolt_line


def hexnut(g, c, normal, s, h=None, col=None, cls=PAINT, washer=True, lvl=2):
    _kit_hexnut(g, c, normal, s, h=h, col=col, cls=cls, washer=washer, lvl=lvl)


def bolt_ring(g, c, axis, R, n, s, col=None, cls=PAINT, a0=0.0, lvl=2, washer=False):
    _kit_bolt_ring(g, c, axis, R, n, s, col=col, cls=cls, a0=a0, lvl=lvl, washer=washer)


def bolt_line(g, p0, p1, n, normal, s, col=None, cls=PAINT, lvl=2):
    _kit_bolt_line(g, p0, p1, n, normal, s, col=col, cls=cls, lvl=lvl)


class Split:
    """Kitin parçasını keskin kenarlarından (iki yüzün normalleri arası açı > deg) kopuk parçalar olarak ekler. Kapalı ince
    levhada (kalkan, yanak, kiriş gövdesi, tabla, teker diski, kol levhaları) orta ve uzak görünüşün çökertmesi iki yüzü
    birleştirip birini rastgele atıyordu: levha bir yandan görünmez, gölgelemesi lekeli, arkasındaki gizli yüz açıkta (ilk
    pişirmenin uzak görünüş denetimi; 3-K dersi). Kopuk parçaların sınırı korunur, birleşemez. Yakın görünüş aynı: yüzler aynı
    yerde, bu kenarlar zaten keskin (>38°) ve UV adaları zaten ayrı (58°)."""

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
    """Kitin parçasını verilen yönlere bakan düz yüzleri silinmiş olarak ekler (başka bir levhanın içinde ya da altında kalan
    gizli yüz: pişirmede kara kalır, uzak görünüşte açığa çıkıyordu)."""

    def __init__(self, g, *dirs):
        self._g, self._dirs = g, [Vector(d).normalized() for d in dirs]

    def __getattr__(self, name):
        return getattr(self._g, name)

    def put(self, bm, *a, **k):
        bm.normal_update()
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if any(f.normal.dot(d) > 0.95 for d in self._dirs)], context='FACES')
        self._g.put(bm, *a, **k)


def tag1(g, c, normal, up, w, h, rivets=True):
    """Künye levhası düzey 1'de, perçinleri düzey 2'de: düzey 2'deki levha orta görünüşte silinince altındaki yüzün kararmış
    izi kalıyordu (MODELCI). Çağıranın düzey 2 bağlamı yalnız levha için aşılır."""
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


def ellipse(cz, cy, rz, ry, n=20):
    return [(cz + rz * math.cos(2 * math.pi * k / n), cy + ry * math.sin(2 * math.pi * k / n)) for k in range(n)]


def edge_band(g, pts, xa, xb, t, lvl=1, col=None, cls=PAINT, bead=False):
    """Levha kenarının flanşı: (z, y) çizgisi boyunca x'te xa..xb, kalınlığı t. Her düz kenar ayrı parça (uçları t/2 uzar,
    köşeyi doldurur): kıvrık tek bir şeridin yan yüzü UV'de geniş, boş bir kutu kaplıyordu. bead: kapalı yumuşak halka (delik
    kenarı) tek süpürmede, eşkenar dörtgen kesitle; ±x'e bakan yüzü yok (o yüz UV'de içi boş bir halka olurdu)."""
    xm, hw = (xa + xb) / 2, abs(xb - xa) / 2
    P = [Vector((xm, y, z)) for (z, y) in pts]
    P = [p for i, p in enumerate(P) if i == 0 or (p - P[i - 1]).length > 1e-5]
    if bead:
        if (P[0] - P[-1]).length < 1e-5:
            P = P[:-1]
        m = (P[0] + P[1]) / 2
        sweep(g, [m] + P[1:] + [P[0], m], [(0.0, -hw), (t, 0.0), (0.0, hw), (-t, 0.0)], col, cls, caps=False, lvl=lvl, up=(1, 0, 0))
        return
    prof = [(-t / 2, -hw), (t / 2, -hw), (t / 2, hw), (-t / 2, hw)]
    runs, cur = [], [P[0]]
    for i in range(1, len(P)):
        cur.append(P[i])
        if i < len(P) - 1 and math.degrees((P[i] - P[i - 1]).angle(P[i + 1] - P[i])) > 2.0:
            runs.append(cur)
            cur = [P[i]]
    runs.append(cur)
    for r in runs:
        d = (r[-1] - r[0]).normalized()
        sweep(g, [r[0] - d * (t / 2), r[-1] + d * (t / 2)], prof, col, cls, caps=True, lvl=lvl, up=(1, 0, 0))


def lathe_arcs(g, c, axis, prof, col=None, cls=PAINT, n=40, k=8, closed=False, pat=None, lvl=None, wc=None, a0=0.0):
    """Döner yüzey k ayrı yay parçası: eksene bakan düz halka yüzleri (lastik yanağı, jant, disk) UV'de içi boş tek bir halka
    olmasın, her yay kendi küçük, dolu kutusunda kalsın. Kapalı profil ilk noktası sona eklenerek kapanır (yay uçlarına kapak
    konmaz)."""
    if closed:
        prof = list(prof) + [prof[0]]
    m = max(1, n // k)
    for i in range(k):
        lathe(g, c, axis, prof, col, cls, n=m, pat=pat, lvl=lvl, wc=wc, a0=a0 + 2 * math.pi * i / k, a1=a0 + 2 * math.pi * (i + 1) / k)


def tube_segs(g, pts, r, col=None, cls=STEEL, n=8, lvl=None, caps=True):
    """Kıvrık boru düz parçalar hâlinde (kıvrık bir boru UV'de kıvrık, boş kutulu şeritler verir). Kesit parçadan parçaya
    döndürülerek taşınır (köşeleri dirsekte hizalı); parçalar dış yayı kapatacak kadar uzar, iç yanda birbirine girer; iç
    uçlara kapak konmaz."""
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


def ray_poly(poly, a):
    """(x, z) çokgeninde başlangıçtan a yönünde (radyan, x'ten z'ye) kenara uzaklık."""
    dx, dz = math.cos(a), math.sin(a)
    best = 9.0
    for (x0, z0), (x1, z1) in zip(poly, poly[1:] + poly[:1]):
        ex, ez = x1 - x0, z1 - z0
        den = dx * ez - dz * ex
        if abs(den) < 1e-9:
            continue
        t = (x0 * ez - z0 * ex) / den
        u = (x0 * dz - z0 * dx) / den
        if t > 0 and -1e-6 <= u <= 1 + 1e-6:
            best = min(best, t)
    return best


def cradle_at(dy, dz, th):
    """Beşik noktası (muyluya göre dy, dz) th derece yükselişte: dünya (y, z)."""
    a = math.radians(th)
    return TY + dy * math.cos(a) + dz * math.sin(a), TZ - dy * math.sin(a) + dz * math.cos(a)


_TRI = []


def counted(g, fn, *a):
    """Alt kurulumun üçgen sayısını not eder (bütçe dökümü)."""
    t0 = g.tris()
    fn(g, *a)
    _TRI.append((fn.__name__ + ('' if not a else str(a[0])), g.tris() - t0))


def build(g):
    base(g)
    yaw(g)
    pitch(g)
    recoil(g)
    balancers(g)
    sight_rod(g)
    print('DOKUM ' + ' '.join(f'{n}={t}' for n, t in sorted(_TRI, key=lambda x: -x[1])))



# ================================================================ fişek, tarak
CASE_PROF = [(0.0, 0.0), (0.0386, 0.0), (0.0386, 0.0065), (0.0342, 0.0085), (0.0342, 0.0125), (0.0374, 0.0155),
             (0.0369, 0.272), (0.0352, 0.287), (0.0312, 0.300), (0.0308, 0.348)]


def round57(g, p, d, spent=False, lvl=None, n=12):
    """57x348SR fişeği (OR-281U parça-izli mermi, MGZ-57 tapa; ref 06 çizimi): p kovan dibi, d mermi yönü. Boy 0,548 m.
    spent: boş kovan (ağzı açık)."""
    M, _ = look(p, Vector(p) + Vector(d))
    with g.at(M):
        if spent:
            lathe(g, (0, 0, 0), 'z', CASE_PROF + [(0.0292, 0.348), (0.0292, 0.31)], CASE, BRASS, n=n, lvl=lvl)
            lathe(g, (0, 0, 0), 'z', [(0.0292, 0.31), (0.0, 0.31)], 0x2A2418, BLACK, n=n, lvl=lvl)
        else:
            lathe(g, (0, 0, 0), 'z', CASE_PROF + [(0.0281, 0.348)], CASE, BRASS, n=n, lvl=lvl)
            lathe(g, (0, 0, 0), 'z', [(0.0281, 0.347), (0.0281, 0.400), (0.02845, 0.403), (0.02845, 0.428), (0.0278, 0.452),
                                       (0.0262, 0.474), (0.0236, 0.494), (0.0200, 0.508), (0.0, 0.508)], PROJ, PAINT, n=n, lvl=lvl)
            lathe(g, (0, 0, 0), 'z', [(0.0281, 0.352), (0.03035, 0.354), (0.03035, 0.364), (0.0281, 0.366)], COPPER_C, COPPER, n=n, lvl=lvl)
            lathe(g, (0, 0, 0), 'z', [(0.0, 0.506), (0.0202, 0.506), (0.0186, 0.522), (0.0148, 0.536), (0.0105, 0.545), (0.0088, 0.548),
                                       (0.0, 0.548)], FUZE, BRIGHT, n=max(8, n - 2), lvl=lvl)
        with g.lvl(2):
            cyl(g, (0, 0, -0.0004), 0.0085, 0.002, 'z', COPPER_C, COPPER, n=10)


def clip57(g, p, d, side, n=4, rounds=True, lvl=None, nr=12):
    """4 fişeklik tarak (обойма): p ilk fişeğin dibi, d mermi yönü, side dizilme yönü (0,084 m arayla). Tarak dipte, alttan
    kovan kenarlarını tutan çelik şerit ve pençeler."""
    d = Vector(d).normalized()
    sd = Vector(side).normalized()
    up = d.cross(sd).normalized()
    if up.y < 0:
        up = -up
    if rounds:
        for k in range(n):
            round57(g, Vector(p) + sd * (0.084 * k), d, lvl=lvl, n=nr)
    M = Matrix.Identity(4)
    for i in range(3):
        M[i][0], M[i][1], M[i][2] = sd[i], up[i], d[i]
    with g.at(Tr(*p) @ M):
        L = 0.084 * (n - 1)
        with g.lvl(max(1, lvl or 0)):
            # alt şerit (kovan diplerinin altında) ve öndeki ince çubuk
            box(g, (L / 2, -0.0405, 0.020), (L + 0.07, 0.003, 0.026), D, STEEL)
            box(g, (L / 2, -0.0395, 0.150), (L + 0.03, 0.003, 0.012), D, STEEL)
            for k in range(n):
                x = 0.084 * k
                # pençe: kenarın altını saran yarım halka
                lathe(g, (x, 0, 0.004), 'z', [(0.0388, 0.0), (0.0402, 0.0), (0.0402, 0.030), (0.0388, 0.030)], D, STEEL, n=8, closed=True,
                      a0=math.radians(200), a1=math.radians(340))
            for x in (-0.035, L + 0.035):
                box(g, (x, -0.025, 0.020), (0.003, 0.030, 0.026), D, STEEL)


# ================================================================ taban (dört tekerlekli araba)
def base(g):
    with g.part('base'):
        for s in (-1, 1):
            counted(g, side_member, s)
        counted(g, cross_members)
        counted(g, turntable_seat)
        t0 = g.tris()
        for zc in (-WZ, WZ):
            axle(g, zc)
            for s in (-1, 1):
                leaf_spring(g, s * SX, zc)
        _TRI.append(('axle+spring', g.tris() - t0))
        t0 = g.tris()
        for zc in (-WZ, WZ):
            for s in (-1, 1):
                wheel57(g, (s * WX, WY, zc), s)
        _TRI.append(('wheels', g.tris() - t0))
        t0 = g.tris()
        for zc in (-JZ, JZ):
            screw_jack(g, 0.0, zc, 0.30, 0.86, ang=0.4 if zc > 0 else 2.6)
        for s in (-1, 1):
            outrigger(g, s)
        _TRI.append(('jacks+outriggers', g.tris() - t0))
        counted(g, drawbar)
        counted(g, travel_lock)
        tail(g)
        data_socket(g)
        counted(g, ground)


def side_member(g, s):
    """Balık sırtı yan kiriş: ortası derin (tablanın altı), uçları dingillerin üstüne kalkık; delikli gövde, üst ve alt başlık."""
    top = [(-2.55, 0.80), (-1.75, 0.80), (-1.20, 0.64), (1.20, 0.64), (1.75, 0.80), (2.55, 0.80)]
    bot = [(2.55, 0.64), (1.65, 0.64), (0.95, 0.45), (-0.95, 0.45), (-1.65, 0.64), (-2.55, 0.64)]
    holes = [ellipse(zc, 0.545, 0.14, 0.042, 18) for zc in (-0.86, -0.42, 0.28, 0.86)]
    holes += [circle(zc, 0.72, 0.034, 14) for zc in (-2.36, -1.52, 1.52, 2.36)]
    plate(Split(g), top + bot, holes, s * (SX - 0.006), s * (SX + 0.006), 'zy')
    # başlıklar düzey 0 (uzak görünüşte kirişin üstü; eskiden düzey 1 bağlamında kalıp uzakta siliniyordu)
    edge_band(Split(g), top, s * (SX - 0.05), s * (SX + 0.05), 0.012, lvl=0)
    edge_band(Split(g), bot, s * (SX - 0.05), s * (SX + 0.05), 0.012, lvl=0)
    with g.lvl(1):
        for zz in (-2.55, 2.55):
            boxr(g, s * (SX - 0.05), s * (SX + 0.05), 0.64, 0.80, zz - 0.006, zz + 0.006)
        # gövde berkitmeleri (dik köşebent) ve deliklerin kenar çemberleri
        for zc in (-1.95, -1.10, -0.10, 0.60, 1.10, 1.95):
            yb = 0.64 if abs(zc) >= 1.65 else (0.45 if abs(zc) <= 0.95 else lerp(0.45, 0.64, (abs(zc) - 0.95) / 0.70))
            yt = 0.80 if abs(zc) >= 1.75 else (0.64 if abs(zc) <= 1.20 else lerp(0.64, 0.80, (abs(zc) - 1.20) / 0.55))
            for side in (-1, 1):
                boxr(g, s * (SX + side * 0.006), s * (SX + side * 0.04), yb + 0.012, yt - 0.012, zc - 0.005, zc + 0.005)
        for h in holes[:4]:
            edge_band(g, h, s * (SX - 0.012), s * (SX + 0.012), 0.004, lvl=1, bead=True)
    with g.lvl(2):
        for zz in (-2.2, 2.2):
            rivet_line(g, (s * (SX + 0.03), 0.806, zz - 0.30), (s * (SX + 0.03), 0.806, zz + 0.30), 7, (0, 1, 0), 0.008)
            rivet_line(g, (s * (SX - 0.03), 0.806, zz - 0.30), (s * (SX - 0.03), 0.806, zz + 0.30), 7, (0, 1, 0), 0.008)


def cross_members(g):
    with g.lvl(0):
        for zs in (-1, 1):
            # uç kirişi (U profil) ve kriko kirişi (kutu)
            boxr(g, -SX + 0.006, SX - 0.006, 0.64, 0.80, zs * 2.44, zs * 2.50)
            boxr(g, -SX + 0.006, SX - 0.006, 0.655, 0.80, zs * (JZ - 0.065), zs * (JZ + 0.065))
            # orta bağ kirişi (kirişlerin kalkıştığı yer)
            boxr(g, -SX + 0.006, SX - 0.006, 0.56, 0.68, zs * 1.36, zs * 1.44)
    with g.lvl(1):
        for zs in (-1, 1):
            for x in (-0.42, 0.42):
                boxr(g, x - 0.004, x + 0.004, 0.66, 0.80, zs * (JZ + 0.065), zs * 2.44)
            # kriko kirişinin takviye köşeleri
            for x in (-1, 1):
                prism(g, [(zs * (JZ - 0.065), 0.80), (zs * (JZ - 0.065), 0.70), (zs * (JZ - 0.20), 0.80)], x * 0.12 - 0.005, x * 0.12 + 0.005, 'zy')
    with g.lvl(2):
        for zs in (-1, 1):
            bolt_line(g, (-0.5, 0.806, zs * JZ), (0.5, 0.806, zs * JZ), 6, (0, 1, 0), 0.02)


def turntable_seat(g):
    """Tabla kutusu: yan kirişler arasında enine levhalar, üst levhada sabit bilezik ve dış dişli çember."""
    for zc in (-0.62, 0.62):
        boxr(g, -SX + 0.006, SX - 0.006, 0.45, 0.62, zc - 0.006, zc + 0.006)
    boxr(g, -SX + 0.006, SX - 0.006, 0.605, 0.62, -0.62, 0.62)
    boxr(g, -SX + 0.006, SX - 0.006, 0.45, 0.462, -0.62, 0.62)
    with g.lvl(1):
        for x in (-0.33, 0.0, 0.33):
            boxr(g, x - 0.005, x + 0.005, 0.462, 0.605, -0.61, 0.61)
    # sabit bilezik ve dişli çember tablanın altında kalır: yalnız yandan görünen dış yüzleri (üst ve iç yüz gizli)
    lathe(g, (0, 0, 0), 'y', [(0.50, 0.62), (0.50, 0.645)], n=48)
    lathe(g, (0, 0, 0), 'y', [(0.47, 0.645), (0.47, 0.69)], D, STEEL, n=48)
    g.oil.append(((0.0, 0.62, 0.0), 0.5))


def axle(g, zc):
    """Dingil: yuvarlak kiriş, yay oturakları; -z dingili döner (aks başları, kingpin, rot), +z dingili sabit."""
    cyl(g, (0, WY, zc), 0.045, 1.40, 'x', n=16)
    steer = zc < 0
    for s in (-1, 1):
        if steer:
            cyl(g, (s * 0.745, WY, zc), 0.040, 0.14, 'y', n=14)
            cylp(g, (s * 0.70, WY, zc), (s * 0.725, WY, zc), 0.05, n=14)
            cylp(g, (s * 0.745, WY, zc), (s * 0.80, WY, zc), 0.036, n=12)
            with g.lvl(1):
                # rot kolu ve rot
                cylp(g, (s * 0.745, WY - 0.05, zc), (s * 0.70, WY - 0.06, zc - 0.22), 0.016, n=8)
                sphere(g, (s * 0.70, WY - 0.06, zc - 0.22), 0.022, D, STEEL, n=10, m=5)
                grease(g, (s * 0.745, WY + 0.072, zc), (0, 1, 0), lvl=2)
        else:
            cylp(g, (s * 0.70, WY, zc), (s * 0.80, WY, zc), 0.040, n=12)
    if steer:
        with g.lvl(1):
            cylp(g, (-0.70, WY - 0.06, zc - 0.22), (0.70, WY - 0.06, zc - 0.22), 0.014, n=8)
            # çeki okunun çatal kulakları (dingilin önünde)
            for s in (-1, 1):
                for dx in (-0.035, 0.035):
                    prism(g, [(zc - 0.02, WY + 0.05), (zc - 0.02, WY - 0.05), (zc - 0.13, WY - 0.03), (zc - 0.13, WY + 0.03)],
                          s * 0.30 + dx - 0.006, s * 0.30 + dx + 0.006, 'zy')


def leaf_spring(g, x, zc):
    """Yaprak yay: 7 yaprak, dingilin üstünde kelepçeli; ana yaprağın gözleri kiriş altındaki askılarda."""
    n = 7
    with g.lvl(1):
        for k in range(n):
            L = 0.90 - k * 0.105
            yb = 0.548 + (n - 1 - k) * 0.0085
            pts = []
            for i in range(9):
                t = -1 + 2 * i / 8
                pts.append((x, yb + 0.004 + 0.018 * t * t * (1.0 if k == 0 else 0.75), zc + t * L / 2))
            sweep(g, pts, [(-0.034, -0.004), (0.034, -0.004), (0.034, 0.004), (-0.034, 0.004)])
    ye = 0.548 + (n - 1) * 0.0085 + 0.004 + 0.018 + 0.012
    for zz in (zc - 0.45, zc + 0.45):
        cyl(g, (x, ye, zz), 0.017, 0.075, 'x', n=10)
        with g.lvl(1):
            for dx in (-0.045, 0.045):
                prism(g, [(zz - 0.03, 0.643), (zz + 0.03, 0.643), (zz + 0.015, ye - 0.01), (zz - 0.015, ye - 0.01)], x + dx - 0.005, x + dx + 0.005, 'zy')
            cyl(g, (x, ye, zz), 0.007, 0.105, 'x', STEEL_C, STEEL, n=8)
        g.oil.append(((x, ye, zz), 0.05))
    with g.lvl(1):
        boxr(g, x - 0.045, x + 0.045, 0.548 + n * 0.0085 + 0.004, 0.548 + n * 0.0085 + 0.016, zc - 0.07, zc + 0.07)
        boxr(g, x - 0.05, x + 0.05, 0.43, 0.445, zc - 0.07, zc + 0.07)
        for dx in (-0.045, 0.045):
            for dz in (-0.055, 0.055):
                cylp(g, (x + dx, 0.44, zc + dz), (x + dx, 0.62, zc + dz), 0.008, n=8)
    with g.lvl(2):
        for dx in (-0.045, 0.045):
            for dz in (-0.055, 0.055):
                hexnut(g, (x + dx, 0.43, zc + dz), (0, -1, 0), 0.02, washer=False)


def wheel57(g, c, s):
    """Disk tekerlek (lastik 0,89 m), mili x'te; s dış yüzün yönü (+1 sol, -1 sağ). İç yüzde fren kampanası."""
    c = Vector(c)
    wc = (c.x, c.y, c.z, WR)
    prof = [(0.288, -0.104), (0.40, -0.112), (0.432, -0.100), (0.445, -0.074), (0.445, 0.074), (0.432, 0.100), (0.40, 0.112), (0.288, 0.104)]
    lathe_arcs(g, c, 'x', prof, RUBBER_C, RUBBER, n=40, k=8, pat=P_TYRE, wc=wc)
    with g.at(Tr(*c) @ Sc(s, 1, 1)):
        lathe_arcs(g, (0, 0, 0), 'x', [(0.300, -0.100), (0.290, -0.104), (0.262, -0.084), (0.256, -0.04), (0.256, 0.04), (0.262, 0.084),
                                        (0.290, 0.104), (0.300, 0.100)], n=40, k=8)
        # disk (dışa çanaklı), göbek, göbek kapağı
        lathe_arcs(Split(g), (0, 0, 0), 'x', [(0.258, -0.012), (0.215, 0.006), (0.165, 0.040), (0.105, 0.050), (0.090, 0.056), (0.090, 0.046),
                                               (0.105, 0.040), (0.165, 0.030), (0.215, -0.004), (0.258, -0.022)], n=32, k=8, closed=True)
        cyl(g, (0.085, 0, 0), 0.072, 0.07, 'x', n=20)
        lathe(g, (0, 0, 0), 'x', [(0.052, 0.12), (0.050, 0.135), (0.036, 0.148), (0.0, 0.152)], n=16)
        with g.lvl(1):
            for k in range(6):
                a = 2 * math.pi * (k + 0.5) / 6
                cyl(g, (0.026, 0.19 * math.sin(a), 0.19 * math.cos(a)), 0.034, 0.012, 'x', BLACK_C, BLACK, n=12)
            cyl(g, (-0.075, 0, 0), 0.205, 0.10, 'x', n=28)
            cyl(g, (-0.13, 0, 0), 0.215, 0.012, 'x', n=28)
        with g.lvl(2):
            for k in range(8):
                a = 2 * math.pi * k / 8
                hexnut(g, (0.046, 0.128 * math.sin(a), 0.128 * math.cos(a)), (1, 0, 0), 0.024, washer=False)


def screw_jack(g, x, z, y0, y1, foot=0.17, rh=0.055, ang=0.0):
    """Vidalı kriko: kaburgalı yer tablası (mafsallı), dişli mil, kovan (y0..y1), üstte eğik kollu krank."""
    lathe(g, (x, 0, z), 'y', [(0.0, 0.0), (foot, 0.0), (foot, 0.022), (foot * 0.92, 0.034), (0.06, 0.066), (0.048, 0.088), (0.0, 0.088)], n=28)
    with g.lvl(1):
        for k in range(6):
            a = 2 * math.pi * k / 6
            with g.at(Tr(x, 0, z) @ Ry(a)):
                hexa(g, [(-0.006, 0.028, 0.055), (0.006, 0.028, 0.055), (0.006, 0.072, 0.055), (-0.006, 0.072, 0.055),
                         (-0.006, 0.028, foot * 0.88), (0.006, 0.028, foot * 0.88), (0.006, 0.034, foot * 0.88), (-0.006, 0.034, foot * 0.88)])
    sphere(g, (x, 0.10, z), 0.036, D, STEEL, n=12, m=6)
    cylp(g, (x, 0.10, z), (x, y0 + 0.06, z), 0.028, BRIGHT_C, BRIGHT, n=12, pat=P_THREAD)
    cylp(g, (x, y0, z), (x, y1, z), rh, n=18)
    cylp(g, (x, y0 - 0.012, z), (x, y0 + 0.03, z), rh * 1.18, n=18)
    with g.at(Tr(x, y1, z) @ Ry(ang)):
        cyl(g, (0, 0.02, 0), rh * 0.7, 0.04, 'y', n=14)
        cylp(g, (0, 0.04, 0), (0, 0.07, 0), 0.014, D, STEEL, n=8)
        tube_segs(g, [(0, 0.062, 0), (0.06, 0.066, 0), (0.15, 0.08, 0), (0.17, 0.09, 0)], 0.011, None, PAINT, n=8)
        cylp(g, (0.17, 0.085, 0), (0.17, 0.17, 0), 0.013, BLACK_C, BLACK, n=8, r2=0.011)
    with g.lvl(2):
        grease(g, (x + rh, y1 - 0.05, z), (1, 0, 0))
    g.oil.append(((x, 0.12, z), 0.05))


def outrigger(g, s):
    """Yan kol: kirişin dış yüzünde dikey pimli menteşe, delikli kutu kol (ateşte dik açıyla açık), ucunda kriko; delikli
    kilit levhası ve zincirli pim."""
    x0, x1 = s * 0.73, s * (OX - 0.05)
    xa, xb = min(x0, x1), max(x0, x1)
    z0, z1 = OZ - 0.055, OZ + 0.055
    hole = ellipse((xa + xb) / 2, OZ, 0.24, 0.026, 18)
    hole = [(p[0], p[1]) for p in hole]
    for y in (0.46, 0.568):
        plate(Split(g), [(xa, z0), (xb, z0), (xb, z1), (xa, z1)], [hole], y, y + 0.012, 'xz')
    for zz in (z0, z1 - 0.010):
        boxr(Split(g), xa, xb, 0.46, 0.58, zz, zz + 0.010)
    # menteşe: kirişe cıvatalı iki kulak, kolun göbeği, dikey pim
    cyl(g, (s * 0.765, 0.52, OZ), 0.048, 0.12, 'y', n=16)
    for y in (0.44, 0.60):
        prism(g, [(s * (SX + 0.05), OZ - 0.075), (s * (SX + 0.05), OZ + 0.075), (s * 0.765, OZ + 0.05), (s * 0.765, OZ - 0.05)], y - 0.0, y + 0.018, 'xz')
        cyl(g, (s * 0.765, y + 0.009, OZ), 0.05, 0.018, 'y', n=16)
    cylp(g, (s * 0.765, 0.43, OZ), (s * 0.765, 0.63, OZ), 0.016, STEEL_C, STEEL, n=10)
    with g.lvl(1):
        # kilit levhası (kirişte, delikli yay) ve kilit pimi
        plate(g, arc(s * 0.765, OZ, 0.20, 20 if s > 0 else 200, 160 if s > 0 else 340, 10) + arc(s * 0.765, OZ, 0.10, 160 if s > 0 else 340, 20 if s > 0 else 200, 6),
              [circle(s * 0.765 + 0.15 * math.cos(math.radians(a)), OZ + 0.15 * math.sin(math.radians(a)), 0.012, 8) for a in ((50, 75, 100, 125) if s > 0 else (230, 255, 280, 305))],
              0.62, 0.632, 'xz')
        # kilit pimi alttan takılı (tabla eteği 0,67'de geçer)
        cylp(g, (s * 0.765 + 0.15 * math.cos(math.radians(75 if s > 0 else 255)), 0.645, OZ + 0.15 * math.sin(math.radians(75 if s > 0 else 255))),
             (s * 0.765 + 0.15 * math.cos(math.radians(75 if s > 0 else 255)), 0.55, OZ + 0.15 * math.sin(math.radians(75 if s > 0 else 255))),
             0.009, STEEL_C, STEEL, n=8)
        torus(g, (s * 0.765 + 0.15 * math.cos(math.radians(75 if s > 0 else 255)), 0.53, OZ + 0.15 * math.sin(math.radians(75 if s > 0 else 255))),
              'x', 0.016, 0.004, STEEL_C, STEEL, n=12, m=5)
    screw_jack(g, s * OX, OZ, 0.36, 0.74, ang=(0.5 if s > 0 else 3.6))
    boxr(g, min(s * (OX - 0.06), s * (OX - 0.03)), max(s * (OX - 0.06), s * (OX - 0.03)), 0.45, 0.59, z0 - 0.01, z1 + 0.01)
    with g.lvl(2):
        bolt_line(g, (s * (SX + 0.05), 0.58, OZ - 0.06), (s * (SX + 0.05), 0.58, OZ + 0.06), 2, (s, 0, 0), 0.02)


def drawbar(g):
    """Çeki oku (-z ucu): döner dingilden iki kollu A çerçeve, gövde, yerde yatan çeki gözü; fren hortumu ve elektrik kablosu,
    uçlarında bağlantı başlıkları."""
    zA = -WZ - 0.075
    apex = Vector((0.0, 0.20, -3.55))
    for s in (-1, 1):
        p0 = Vector((s * 0.30, WY, zA))
        tube_segs(g, [p0, p0.lerp(apex, 0.5) + Vector((0, 0.01, 0)), apex + Vector((s * 0.04, 0, 0.02))], 0.034, None, PAINT, n=12)
        cyl(g, p0, 0.042, 0.06, 'x', n=14)
        with g.lvl(1):
            cyl(g, p0, 0.012, 0.10, 'x', STEEL_C, STEEL, n=8)
    with g.lvl(1):
        cylp(g, (-0.17, 0.39, -2.85), (0.17, 0.39, -2.85), 0.022, n=10)
    tip = Vector((0.0, 0.072, -4.12))
    cylp(g, apex + Vector((0, 0, 0.05)), tip, 0.040, n=14, r2=0.036)
    cylp(g, apex + Vector((0, 0, 0.05)), apex + Vector((0, 0, -0.15)), 0.05, n=14)
    u = (tip - apex).normalized()
    eye = tip + u * 0.10
    tilt = math.atan2(-u.y, -u.z)
    torus(g, eye, 'y', 0.072, 0.024, n=24, m=8, M=Rx(-tilt))
    cylp(g, tip - u * 0.02, eye - u * 0.06, 0.032, n=12)
    with g.lvl(1):
        # fren hortumu (sol) ve kablo (sağ); kelepçeler; başlıklar okun ucuna asılı
        hose = [Vector((0.06, 0.58, zA - 0.06)), Vector((0.07, 0.46, -2.6)), Vector((0.06, 0.33, -3.2)), Vector((0.05, 0.24, -3.6)),
                Vector((0.05, 0.13, -3.95)), Vector((0.07, 0.10, -4.0)), Vector((0.11, 0.05, -4.02))]
        tube_segs(g, hose, 0.011, RUBBER_C, RUBBER, n=6)
        cab = [Vector((-0.06, 0.58, zA - 0.06)), Vector((-0.07, 0.46, -2.6)), Vector((-0.06, 0.33, -3.2)), Vector((-0.05, 0.24, -3.6)),
               Vector((-0.05, 0.13, -3.95)), Vector((-0.08, 0.09, -4.0)), Vector((-0.12, 0.05, -4.03))]
        tube_segs(g, cab, 0.009, BLACK_C, RUBBER, n=6)
        cyl(g, (0.13, 0.04, -4.03), 0.03, 0.05, 'x', D, STEEL, n=12)
        box(g, (0.135, 0.04, -4.0), (0.05, 0.05, 0.06), D, STEEL)
        cyl(g, (-0.14, 0.035, -4.035), 0.024, 0.07, (1, 0, -0.3), BLACK_C, BLACK, n=12)
    with g.lvl(2):
        for t in (0.25, 0.55, 0.8):
            p = Vector((0, WY, zA)).lerp(apex, t)
            cyl(g, p + Vector((0.06, 0.035, 0)), 0.016, 0.02, (0, 0, 1), D, STEEL, n=8)
            cyl(g, p + Vector((-0.06, 0.035, 0)), 0.014, 0.02, (0, 0, 1), D, STEEL, n=8)


def travel_lock(g):
    """Yürüyüş kilidi (+z ucu): uç kirişte menteşeli iki bacak, tepede namlu kelepçesi; ateşte öne yatırılmış, dayanağında."""
    h0 = Vector((0, 0.83, 2.50))
    top = Vector((0, 0.80, 3.42))
    for s in (-1, 1):
        cyl(g, (s * 0.13, 0.83, 2.50), 0.03, 0.05, 'x', n=12)
        with g.lvl(1):
            prism(g, [(2.47, 0.80), (2.53, 0.80), (2.53, 0.86), (2.47, 0.86)], s * 0.155, s * 0.165, 'zy')
            prism(g, [(2.47, 0.80), (2.53, 0.80), (2.53, 0.86), (2.47, 0.86)], s * 0.095, s * 0.105, 'zy')
        tube_segs(g, [(s * 0.13, 0.83, 2.50), (s * 0.10, 0.818, 2.95), (s * 0.05, 0.805, 3.36)], 0.026, None, PAINT, n=10)
    cylp(g, (-0.16, 0.83, 2.50), (0.16, 0.83, 2.50), 0.010, STEEL_C, STEEL, n=8)
    with g.lvl(1):
        cylp(g, (-0.11, 0.818, 2.90), (0.11, 0.818, 2.90), 0.016, n=8)
    # kelepçe: yarım halka beşik (keçe astarlı), açık kayış, kilit kolu
    with g.at(Tr(*top)):
        lathe(g, (0, 0, 0), 'z', [(0.085, -0.05), (0.105, -0.05), (0.105, 0.05), (0.085, 0.05)], None, PAINT, n=14, closed=True,
              a0=math.radians(180), a1=math.radians(360), M=Rx(-math.pi / 2))
        box(g, (0, -0.02, 0), (0.06, 0.06, 0.12))
        with g.lvl(1):
            lathe(g, (0, 0, 0), 'z', [(0.078, -0.045), (0.085, -0.045), (0.085, 0.045), (0.078, 0.045)], LEATHER_C, LEATHER, n=12, closed=True,
                  a0=math.radians(180), a1=math.radians(360), M=Rx(-math.pi / 2))
            lathe(g, (0, 0, 0), 'z', [(0.098, -0.035), (0.104, -0.035), (0.104, 0.035), (0.098, 0.035)], None, PAINT, n=10, closed=True,
                  a0=math.radians(180), a1=math.radians(300), M=Tr(0.20, 0.0, 0.0) @ Rx(-math.pi / 2) @ Rz(math.radians(20)))
            hinge(g, (0.105, 0.0, 0.0), (0, 1, 0), 0.012, 0.07, knuckles=3)
            lever(g, (-0.11, 0.01, 0.0), (-0.20, 0.05, 0.0), 0.009, knob=0.017, col=None, cls=PAINT)
    # dayanak (uç kirişin üstünde, öne yatık bacakları tutar)
    with g.lvl(1):
        boxr(g, -0.12, 0.12, 0.80, 0.84, 2.53, 2.62)


def tail(g):
    """+z ucunda kırmızı reflektörler ve stop lambası, uç kirişte bağlama halkaları."""
    for s in (-1, 1):
        with g.lvl(1):
            cyl(g, (s * 0.50, 0.72, 2.515), 0.045, 0.018, 'z', BLACK_C, BLACK, n=16)
            cyl(g, (s * 0.50, 0.72, 2.526), 0.037, 0.006, 'z', RED, GLASS, n=16)
            torus(g, (s * 0.60, 0.78, 2.52), 'x', 0.028, 0.007, D, STEEL, n=12, m=6, lvl=2)
            box(g, (s * 0.60, 0.77, 2.508), (0.03, 0.03, 0.02))
    with g.lvl(1):
        box(g, (-0.30, 0.715, 2.53), (0.12, 0.08, 0.06), BLACK_C, BLACK, bev=0.01)
        box(g, (-0.30, 0.715, 2.562), (0.10, 0.06, 0.006), RED, GLASS)
        cable(g, (-0.30, 0.68, 2.52), (-0.55, 0.66, 2.46), 0.02, 0.006, lvl=2)


def data_socket(g):
    """Komuta cihazından gelen veri kablosu: sağ kirişte priz kutusu, kablo kelepçelerle kirişten yere ve çukurun kenarına."""
    c = Vector((-(SX + 0.05) - 0.035, 0.56, 0.42))
    box(g, c, (0.07, 0.14, 0.18))
    with g.lvl(1):
        cyl(g, c + Vector((-0.036, 0.0, 0.0)), 0.045, 0.012, 'x', D, STEEL, n=16)
        cylp(g, c + Vector((0, -0.07, 0.03)), c + Vector((0, -0.12, 0.03)), 0.022, BLACK_C, BLACK, n=12)
        pts = [c + Vector((0, -0.12, 0.03)), c + Vector((0.0, -0.30, 0.12)), Vector((-0.80, 0.08, 0.80)), Vector((-0.95, 0.018, 1.05)),
               Vector((-1.4, 0.018, 1.25)), Vector((-2.2, 0.018, 1.42)), Vector((-3.0, 0.02, 1.80)), Vector((-3.55, 0.02, 2.35))]
        tube_segs(g, pts, 0.016, BLACK_C, RUBBER, n=6)
        # tabla kutusuna giden iç kablo, kelepçeli
        tube_segs(g, [c + Vector((0.035, 0.03, -0.05)), Vector((-0.70, 0.60, 0.20)), Vector((-0.40, 0.60, 0.20)), Vector((-0.30, 0.61, 0.0))],
                  0.010, BLACK_C, RUBBER, n=6)
    with g.lvl(2):
        for k in range(4):
            bolt_line(g, c + Vector((-0.036, 0.05, -0.07 + 0.14 * k / 3)), c + Vector((-0.036, 0.05, -0.07 + 0.14 * k / 3)), 1, (-1, 0, 0), 0.012)
        for p in (Vector((-0.55, 0.60, 0.20)),):
            box(g, p + Vector((0, 0.008, 0)), (0.03, 0.006, 0.028), D, STEEL)


def open_crate(g, s):
    """Kapağı açık ahşap sandık (yerel: taban ortası başlangıçta): taban, dört duvar, çelik köşeler, ip tutamaklar."""
    sx, sy, sz = s
    t = 0.016
    gs = Split(g)          # ince tahtalar: iç ve dış yüz kopuk (orta görünüşte duvarlar yok oluyordu)
    boxr(gs, -sx / 2, sx / 2, 0.0, 0.018, -sz / 2, sz / 2, WOOD_C, WOOD, pat=P_PLANK)
    for zz in (-1, 1):
        boxr(gs, -sx / 2, sx / 2, 0.0, sy, zz * sz / 2 - t / 2, zz * sz / 2 + t / 2, WOOD_C, WOOD, pat=P_PLANK)
    for xx in (-1, 1):
        boxr(gs, xx * sx / 2 - t / 2, xx * sx / 2 + t / 2, 0.0, sy, -sz / 2, sz / 2, WOOD_C, WOOD, pat=P_PLANK)
    with g.lvl(1):
        for x in (-1, 1):
            for z in (-1, 1):
                box(g, (x * (sx / 2 - 0.004), sy / 2, z * (sz / 2 - 0.004)), (0.026, sy * 0.98, 0.026), STEEL_C, STEEL)
            tube_segs(g, [(x * (sx / 2 + 0.008), sy * 0.6, -sz * 0.18), (x * (sx / 2 + 0.03), sy * 0.52, -sz * 0.1),
                          (x * (sx / 2 + 0.03), sy * 0.52, sz * 0.1), (x * (sx / 2 + 0.008), sy * 0.6, sz * 0.18)], 0.008, ROPE_C, ROPE, n=6, lvl=2)
        for z in (-1, 1):
            box(g, (0, sy * 0.25, z * (sz / 2 + t / 2 + 0.002)), (sx, 0.03, 0.005), STEEL_C, STEEL)


def ground(g):
    """Yerde: mermi sandıkları (biri açık, içinde tarak), sandık üstünde dolu tarak, sağda boş taraklar, önde boş kovanlar."""
    with g.lvl(0):
        for (c_, ry) in (((1.95, 0, -1.35), 0.12), ((1.97, 0.216, -1.37), 0.05)):
            crate(g, c_, (0.64, 0.20, 0.38), ry=ry, handles=False)
            sx, sy, sz = 0.64, 0.20, 0.38
            with g.at(Tr(*c_) @ Ry(ry)):
                for x in (-1, 1):
                    tube_segs(g, [(x * (sx / 2 + 0.005), sy * 0.6, -sz * 0.18), (x * (sx / 2 + 0.03), sy * 0.52, -sz * 0.1),
                                  (x * (sx / 2 + 0.03), sy * 0.52, sz * 0.1), (x * (sx / 2 + 0.005), sy * 0.6, sz * 0.18)], 0.008, ROPE_C, ROPE,
                              n=6, lvl=2)
    with g.at(Tr(1.92, 0, -0.62) @ Ry(-0.10)):
        open_crate(g, (0.64, 0.20, 0.38))
        clip57(g, (-0.27, 0.06, -0.126), (1, 0, 0), (0, 0, 1), lvl=1, nr=10)
        # açık kapak sandığın yanına yaslı (+z duvarına)
        t = 0.32
        with g.lvl(1):
            box(g, (0, 0.10 * math.cos(t) + 0.009, 0.19 + 0.10 * math.sin(t) + 0.008 * math.cos(t)), (0.65, 0.016, 0.20), WOOD_C, WOOD,
                pat=P_PLANK, M=Rx(math.pi / 2 - t))
    with g.at(Tr(1.97, 0.432, -1.37) @ Ry(0.05 + math.pi / 2)):
        clip57(g, (-0.126, 0.04, -0.27), (0, 0, 1), (1, 0, 0), lvl=1, nr=10)
    # boş taraklar (sağda; kolun krikosundan uzakta)
    for (x, z, a) in ((-1.45, -0.62, 0.4), (-1.85, -0.42, 1.3), (-1.35, 0.38, 2.2), (-1.95, 0.52, 0.9), (-2.20, -0.30, 2.8)):
        with g.at(Tr(x, 0.0, z) @ Ry(a)):
            clip57(g, (-0.126, 0.041, -0.02), (0, 0, 1), (1, 0, 0), rounds=False, lvl=1)
    # boş kovanlar: önde ve sağ önde, tekerlek, kriko ve yerdeki veri kablosundan uzakta
    cab = [(-0.80, 0.80), (-0.95, 1.05), (-1.4, 1.25), (-2.2, 1.42), (-3.0, 1.80), (-3.55, 2.35)]

    def near_cable(x, z):
        for (x0, z0), (x1, z1) in zip(cab[:-1], cab[1:]):
            ex, ez = x1 - x0, z1 - z0
            t = max(0.0, min(1.0, ((x - x0) * ex + (z - z0) * ez) / (ex * ex + ez * ez)))
            if math.hypot(x - x0 - ex * t, z - z0 - ez * t) < 0.38:
                return True
        return False

    k = 0
    tries = 0
    while k < 11 and tries < 400:
        tries += 1
        x = rnd.uniform(-2.4, 0.9)
        z = rnd.uniform(0.55, 2.9)
        if abs(abs(x) - WX) < 0.30 and abs(abs(z) - WZ) < 0.55:
            continue
        if abs(x) < 0.25 and abs(z - JZ) < 0.25:
            continue
        if math.hypot(x, z) > 4.4 or near_cable(x, z):
            continue
        a = rnd.uniform(0, 2 * math.pi)
        d = (math.cos(a), -0.06, math.sin(a))
        round57(g, (x, 0.037, z), d, spent=True, lvl=1 if k < 6 else 2, n=10)
        k += 1


# ================================================================ dönen kısım
_DA = math.degrees(math.acos(DECK_X / DECK_R))
DECK_POLY = ([(-DECK_X, 0.24), (-0.20, 0.24), (-0.17, 0.30), (0.17, 0.30), (0.20, 0.24), (DECK_X, 0.24)] +
             [(DECK_R * math.cos(math.radians(a)), DECK_R * math.sin(math.radians(a))) for a in [-_DA - (180 - 2 * _DA) * k / 26 for k in range(27)]])


def yaw(g):
    with g.part('yaw'):
        counted(g, deck)
        for s in (-1, 1):
            counted(g, cheek, s)
            counted(g, shield, s)
        front_box(g)
        counted(g, pedestal)
        counted(g, elev_drive)
        counted(g, left_station)
        counted(g, right_station)
        counted(g, seats)
        counted(g, ready_rack)
        counted(g, yaw_cables)


def skirt(g, poly, y1, y0, col=None, cls=PAINT, lvl=None):
    """Tablanın kıvrık eteği: (x, z) çokgeninin kenarından y1'den y0'a sarkan tek yüzlü, dışa bakan şerit. İçi tablanın altında
    kalır, hiç görünmez; kalın kesitin iç ve alt yüzleri UV'de kıvrık, içi boş geniş adalar oluyordu."""
    bm = bmesh.new()
    top = [bm.verts.new((x, y1, z)) for (x, z) in poly]
    bot = [bm.verts.new((x, y0, z)) for (x, z) in poly]
    n = len(poly)
    for i in range(n):
        j = (i + 1) % n
        f = bm.faces.new((top[i], top[j], bot[j], bot[i]))
        f.normal_update()
        if f.normal.dot(Vector((poly[i][0] + poly[j][0], 0.0, poly[i][1] + poly[j][1]))) < 0:
            f.normal_flip()
    g.put(bm, col, cls, None, lvl=lvl)


def deck(g):
    """Dönen tabla: baklava sac, kıvrık etek, alttan kaburgalar, bilezik, dönüş pinyonu."""
    plate(Split(g), DECK_POLY, [], 0.705, DECK, 'xz', pat=P_TREAD)
    skirt(g, DECK_POLY, 0.705, 0.669)
    lathe(g, (0, 0, 0), 'y', [(0.49, 0.69), (0.49, 0.705)], D, STEEL, n=48)
    with g.lvl(1):
        for k in range(10):
            a = math.radians(18 + 36 * k)
            r1 = ray_poly(DECK_POLY, a) - 0.012
            r0 = 0.52
            rm = (r0 + r1) / 2
            box(g, (rm * math.cos(a), 0.687, rm * math.sin(a)), (0.012, 0.036, r1 - r0), M=Ry(math.pi / 2 - a))
        # dönüş pinyonu (sabit dış dişli çemberle)
        px, pz = -0.47, -0.21
        rr = math.hypot(px, pz)
        px, pz = px / rr * 0.51, pz / rr * 0.51
        cyl(g, (px, 0.667, pz), 0.050, 0.034, 'y', D, STEEL, n=14)
        cyl(g, (px, 0.695, pz), 0.03, 0.022, 'y', D, STEEL, n=12)
    with g.lvl(2):
        for (x, z) in DECK_POLY[::2]:
            r = math.hypot(x, z)
            hexnut(g, (x * (r - 0.03) / r, DECK, z * (r - 0.03) / r), (0, 1, 0), 0.016, washer=False)
        bolt_ring(g, (0, DECK, 0), (0, 1, 0), 0.43, 16, 0.02)
    # orta pivot kapağı (veri kablosu buradan çıkar)
    lathe(g, (0, 0, 0), 'y', [(0.0, 0.748), (0.055, 0.748), (0.075, 0.738), (0.08, DECK), (0.0, DECK)], n=20)
    g.oil.append(((0.0, DECK, -0.45), 0.25))


def cheek_outline():
    pts = [(0.44, 0.14), (0.44, -0.94), (0.15, -0.94), (0.15, -0.30), (0.10, -0.17)]
    pts += arc(0, 0, 0.094, 300, 126, 14)
    pts += [(-0.04, 0.14)]
    return [(TZ + a, TY + b) for a, b in pts]


def cheek(g, s):
    """Yanak levhası: kenar flanşı, kayıt deliği, muylu göbeği ve dışta yatak kapağı."""
    out = cheek_outline()
    hole = [(TZ + a, TY + b) for a, b in [(0.22, -0.84), (0.38, -0.84), (0.38, -0.44)]]
    xm = s * (CH0 + CH1) / 2
    plate(Split(g), out, [hole], xm - 0.008, xm + 0.008, 'zy')
    edge_band(Split(g), [out[19], out[20]] + out[:6], s * CH0, s * CH1, 0.012, lvl=0)
    with g.lvl(1):
        edge_band(g, hole + hole[:1], s * (CH0 + 0.012), s * (CH1 - 0.012), 0.010, lvl=1)
        # dikey berkitme ve köşe takviyeleri
        boxr(g, min(xm, s * CH1), max(xm, s * CH1), DECK, TY - 0.25, TZ + 0.30 - 0.006, TZ + 0.30 + 0.006)
    cyl(g, (s * (CH0 + CH1) / 2, TY, TZ), 0.10, CH1 - CH0 + 0.004, 'x', n=28)
    cyl(g, (s * (CH1 + 0.010), TY, TZ), 0.085, 0.020, 'x', n=24)
    # tabla bağlantısı: dipte köşebent
    boxr(g, s * (CH0 - 0.05), s * (CH1 + 0.05), DECK, DECK + 0.012, TZ + 0.15, TZ + 0.44)
    with g.lvl(2):
        bolt_ring(g, (s * (CH1 + 0.020), TY, TZ), (s, 0, 0), 0.065, 6, 0.018)
        grease(g, (s * (CH1 + 0.02), TY + 0.03, TZ + 0.0), (s, 0, 0))
        bolt_line(g, (s * (CH0 - 0.03), DECK + 0.012, TZ + 0.19), (s * (CH0 - 0.03), DECK + 0.012, TZ + 0.42), 3, (0, 1, 0), 0.018)
        bolt_line(g, (s * (CH1 + 0.03), DECK + 0.012, TZ + 0.19), (s * (CH1 + 0.03), DECK + 0.012, TZ + 0.42), 3, (0, 1, 0), 0.018)
        tag1(g, (s * (CH1 + 0.001), TY - 0.55, TZ + 0.30), (s, 0, 0), (0, 1, 0), 0.10, 0.06)


def shield_top(x):
    """Kapağın dalgalı tepesi: tepeler dış kenarda, ortada ve iç kenarda (Zagan önden)."""
    t = (abs(x) - SHI) / (SHO - SHI)
    return 2.415 + 0.035 * math.cos(4 * math.pi * t)


def shield_top_line(s):
    """Kapağın tepe çizgisi x'i azalarak: dış üst köşe yuvarlak ("kulak")."""
    r = 0.07
    xo, xi = s * SHO, s * SHI
    corner = [(xo - s * r * (1 - math.cos(math.radians(a))), lerp(2.45 - r, shield_top(xo - s * r), math.sin(math.radians(a))))
              for a in range(0, 91, 15)]
    wave = [(x, shield_top(x)) for x in (lerp(xo - s * r, xi, k / 22) for k in range(1, 23))]
    line = corner + wave
    return line if s > 0 else line[::-1]


def strap_hinge(g, x, y, z):
    """Ön yüzde kayış menteşe: boğumlar, üst ve alt kanat, cıvatalar."""
    with g.lvl(1):
        hinge(g, (x, y, z + 0.011), (1, 0, 0), 0.011, 0.08, knuckles=3)
        for dy in (0.036, -0.036):
            box(g, (x, y + dy, z + 0.0025), (0.074, 0.056, 0.005))
    with g.lvl(2):
        for dy in (0.05, -0.05):
            bolt_line(g, (x - 0.022, y + dy, z + 0.005), (x + 0.022, y + dy, z + 0.005), 2, (0, 0, 1), 0.012)


def shield(g, s):
    """Kalkan yarısı: alt levha (pencere oyuğu), önden menteşeli üst kapak (yürüyüşte öne katlanır; dalgalı tepe, yuvarlak
    dış köşe, gözetleme yarığı ve sürgüsü), arka yüzde köşebentler, mandallar ve tutamak; önde sandık. Ölçüler Zagan ön
    fotoğrafından (toplam en 2,04 m'ye oranla)."""
    xi, xo = s * SHI, s * SHO
    xa, xb = min(xi, xo), max(xi, xo)
    wa, wb = WIN[s]
    lower = [(xa, 0.76), (xb, 0.76), (xb, HL), (wb, HL), (wb, W0), (wa, W0), (wa, HL), (xa, HL)]
    plate(Split(g), lower, [], SH0, SH1, 'xy')
    y0 = HL + 0.006
    upper = [(xa, y0), (wa, y0), (wa, W1), (wb, W1), (wb, y0), (xb, y0)] + shield_top_line(s)
    xm = 0.79 if s > 0 else -0.37
    slit = [(xm - 0.045, 2.224), (xm + 0.045, 2.224), (xm + 0.045, 2.246), (xm - 0.045, 2.246)]
    plate(Split(g), upper, [slit], SH0, SH1, 'xy')
    xin = xa if s > 0 else xb                     # iç kenar
    with g.lvl(1):
        # pencere çerçevesi (arka yüzde dudak), alt levhada ve kapakta ayrı
        for (ya, yb) in ((W0, HL), (y0, W1)):
            for x in (wa, wb):
                boxr(g, x - 0.006, x + 0.006, ya, yb, SH0 - 0.022, SH0)
        boxr(g, wa - 0.006, wb + 0.006, W0 - 0.006, W0 + 0.006, SH0 - 0.022, SH0)
        boxr(g, wa - 0.006, wb + 0.006, W1 - 0.006, W1 + 0.006, SH0 - 0.022, SH0)
        # arka köşebentler: altta yatay, dış kenarda dik, menteşe hizasında yatay (alt levhanın üst kenarı)
        xr0, xr1 = sorted((s * 0.30, s * (SHO - 0.02)))
        boxr(g, xr0, xr1, 0.77, 0.78, SH0 - 0.04, SH0)
        boxr(g, xr0, xr1, 0.78, 0.82, SH0 - 0.008, SH0)
        xe = s * (SHO - 0.035)
        boxr(g, xe - 0.006, xe + 0.006, 0.80, HL - 0.03, SH0 - 0.04, SH0)
        boxr(g, min(xe, xe - s * 0.04), max(xe, xe - s * 0.04), 0.80, HL - 0.03, SH0 - 0.008, SH0)
        for (p, q) in ((xa, wa), (wb, xb)):
            if abs(q - p) > 0.05:
                boxr(g, p + 0.01, q - 0.01, HL - 0.025, HL - 0.015, SH0 - 0.035, SH0)
                boxr(g, p + 0.01, q - 0.01, HL - 0.05, HL - 0.015, SH0 - 0.008, SH0)
        # tablaya köşe ayakları
        for xx in (0.36, 0.70, 0.96):
            prism(g, [(SH0, DECK), (SH0, 0.80), (SH0 - 0.06, DECK)], s * xx - 0.004, s * xx + 0.004, 'zy')
            boxr(g, s * xx - 0.03, s * xx + 0.03, DECK, DECK + 0.006, SH0 - 0.07, SH0)
        # kapağın arka yüzü: mandallar (iç ve dış kenarda, menteşe hizasında; boyalı), pencerenin üstünde tutamak
        for xx in (xin + s * 0.06, xe - s * 0.03):
            box(g, (xx, HL + 0.045, SH0 - 0.012), (0.04, 0.05, 0.024))
            box(g, (xx, HL - 0.035, SH0 - 0.010), (0.03, 0.03, 0.02))
            lever(g, (xx, HL + 0.045, SH0 - 0.026), (xx, HL - 0.03, SH0 - 0.03), 0.005, knob=0.010, col=None, cls=PAINT)
        hx0, hx1 = wa + 0.03, wb - 0.03
        tube_segs(g, [(hx0, 2.29, SH0), (hx0, 2.29, SH0 - 0.035), (hx1, 2.29, SH0 - 0.035), (hx1, 2.29, SH0)], 0.007, None, PAINT, n=6)
        # gözetleme yarığının sürgüsü (açık: yarığın altında), yan kılavuzlar, aşağı inen kol ve topuz
        boxr(g, xm - 0.055, xm + 0.055, 2.165, 2.215, SH0 - 0.008, SH0 - 0.002)
        for xx in (xm - 0.064, xm + 0.064):
            boxr(g, xx - 0.007, xx + 0.007, 2.13, 2.30, SH0 - 0.012, SH0)
        boxr(g, xm - 0.008, xm + 0.008, 2.02, 2.165, SH0 - 0.008, SH0 - 0.003)
        cylp(g, (xm, 2.035, SH0 - 0.006), (xm, 2.035, SH0 - 0.035), 0.006, n=6)
        sphere(g, (xm, 2.035, SH0 - 0.04), 0.011, BLACK_C, BLACK, n=8, m=4)
        # ön yüzde kayış menteşeler ve alt levhada tutamak
        for xx in (0.28, 0.93):
            strap_hinge(g, s * xx, HL + 0.003, SH1)
        hx, hy = (0.815, 1.63) if s > 0 else (-0.345, 1.60)
        tube_segs(g, [(hx - 0.06, hy, SH1), (hx - 0.06, hy, SH1 + 0.035), (hx + 0.06, hy, SH1 + 0.035), (hx + 0.06, hy, SH1)], 0.007, None, PAINT, n=6)
    with g.lvl(2):
        # kalkanı yanağa bağlayan cıvatalar (ön yüzde), alt ve dış kenar cıvataları, menteşe hizasında perçinler
        for y in (0.86, 1.04, 1.22, 1.40, 1.58, 1.76):
            hexnut(g, (s * 0.235, y, SH1), (0, 0, 1), 0.02, washer=False)
        bolt_line(g, (s * 0.34, 0.795, SH1), (s * 0.97, 0.795, SH1), 7, (0, 0, 1), 0.018)
        bolt_line(g, (xe, 0.90, SH1), (xe, 1.82, SH1), 5, (0, 0, 1), 0.016)
        for (p, q, n) in ((xa, wa, 3), (wb, xb, 4)):
            if abs(q - p) > 0.12:
                rivet_line(g, (p + 0.05, HL - 0.03, SH1), (q - 0.05, HL - 0.03, SH1), n, (0, 0, 1), 0.007)
        for xx in (xin + s * 0.06, xe - s * 0.03):
            hexnut(g, (xx, HL + 0.045, SH1), (0, 0, 1), 0.014, washer=False)
    stowage_box(g, s)


def stowage_box(g, s):
    """Kalkan önündeki sandık: yuvarlak dik köşeler, menteşeli üst kapak, yan mandal, tutamaklar."""
    x0, x1 = (0.47, 1.00) if s > 0 else (-0.94, -0.43)
    y0, y1 = 0.80, 1.32
    z0, z1 = SH1, 0.43
    # Gövde: arka yüzü kalkan levhasının içinde (eskiden levhanın arkasından 2 mm taşıyordu: altındaki levha yüzü pişirmede
    # kararıyor, orta görünüşte kalkanın arkasında kara leke kalıyordu), arka köşeleri dik; arka ve üst yüzü (kapağın altında)
    # gizli olduğu için yok. Kapak düzey 0: uzak görünüşte de sandığın üstü.
    zb, r = SH0 + 0.004, 0.035
    pr = [(x0, zb), (x1, zb)] + [(x1 - r + r * math.cos(math.radians(a)), z1 - r + r * math.sin(math.radians(a))) for a in (0, 30, 60, 90)] + \
         [(x0 + r + r * math.cos(math.radians(a)), z1 - r + r * math.sin(math.radians(a))) for a in (90, 120, 150, 180)]
    prism(Drop(g, (0, 0, -1), (0, 1, 0)), pr, y0, y1, 'xz')
    box(Split(g), ((x0 + x1) / 2, y1 + 0.007, (z0 + z1) / 2 + 0.005), (x1 - x0 + 0.014, 0.014, z1 - z0 + 0.008))
    with g.lvl(1):
        hinge(g, ((x0 + x1) / 2, y1 + 0.012, z0 + 0.012), (1, 0, 0), 0.01, (x1 - x0) * 0.7, knuckles=5)
        # öne preslenmiş berkitme oluğu
        boxr(g, x0 + 0.05, x1 - 0.05, y0 + 0.16, y0 + 0.19, z1, z1 + 0.006)
        boxr(g, x0 + 0.05, x1 - 0.05, y0 + 0.34, y0 + 0.37, z1, z1 + 0.006)
        # mandal (dış yanda) ve tutamaklar
        xo = x1 if s > 0 else x0
        box(g, (xo + s * 0.008, y1 - 0.06, (z0 + z1) / 2 + 0.06), (0.016, 0.07, 0.03))
        lever(g, (xo + s * 0.018, y1 - 0.08, (z0 + z1) / 2 + 0.06), (xo + s * 0.022, y1 - 0.16, (z0 + z1) / 2 + 0.05), 0.006, col=None, cls=PAINT)
        zz = (z0 + z1) / 2
        tube_segs(g, [(xo, y0 + 0.30, zz - 0.06), (xo + s * 0.03, y0 + 0.30, zz - 0.05), (xo + s * 0.03, y0 + 0.30, zz + 0.05),
                      (xo, y0 + 0.30, zz + 0.06)], 0.006, None, PAINT, n=6)
    with g.lvl(2):
        cyl(g, ((x0 + x1) / 2, y0 + 0.002, (z0 + z1) / 2), 0.008, 0.006, 'y', BLACK_C, BLACK, n=8)


def front_box(g):
    """Yanaklar arasında önde enine kutu (tabla, yanaklar ve kalkanı bağlar)."""
    boxr(g, -CH0, CH0, DECK, 0.98, 0.02, 0.19)
    with g.lvl(2):
        for y in (0.80, 0.92):
            bolt_line(g, (-0.15, y, 0.192), (0.15, y, 0.192), 4, (0, 0, 1), 0.016)


PED_TOP = 1.04


def pedestal(g):
    """Denge silindirlerinin kaidesi: kalkan aralığında öne çıkık kama biçimli döküm kutu (tablanın dilinde), üstte üç
    kulak ve iki pim (ortadaki kulak iki silindire ortak)."""
    side = [(0.205, DECK + 0.01), (0.27, DECK + 0.01), (0.64, 0.95), (0.64, PED_TOP), (0.205, PED_TOP)]
    prism(g, side, -0.16, 0.16, 'zy')
    with g.lvl(1):
        boxr(g, -0.15, 0.15, PED_TOP, PED_TOP + 0.007, 0.215, 0.63)
        box(g, (0, 0.995, 0.643), (0.22, 0.07, 0.006))
        # yanlarda döküm kaburgalar
        for s in (-1, 1):
            for zz in (0.36, 0.50):
                yb = DECK + 0.01 + (zz - 0.27) / 0.37 * (0.95 - DECK - 0.01)
                boxr(g, s * 0.16, s * 0.172, yb + 0.01, PED_TOP - 0.01, zz - 0.008, zz + 0.008)
    for x0, x1 in ((-0.022, 0.022), (0.167, 0.183), (-0.183, -0.167)):
        lug = [(0.525, PED_TOP), (0.635, PED_TOP), (0.615, BAL_A[1])] + arc(0.58, BAL_A[1], 0.035, 0, 180, 8)[1:] + [(0.545, BAL_A[1] - 0.05)]
        prism(g, lug, x0, x1, 'zy')
    for s in (-1, 1):
        cylp(g, (0.0, BAL_A[1], 0.58), (s * 0.19, BAL_A[1], 0.58), 0.011, STEEL_C, STEEL, n=10)
    with g.lvl(2):
        for s in (-1, 1):
            hexnut(g, (s * 0.19, BAL_A[1], 0.58), (s, 0, 0), 0.022)
        for y in (0.975, 1.015):
            for x in (-0.09, 0.09):
                hexnut(g, (x, y, 0.646), (0, 0, 1), 0.014, washer=False)
        grease(g, (0.0, PED_TOP + 0.007, 0.60), (0, 1, 0))
        bolt_line(g, (-0.13, DECK + 0.012, 0.29), (0.13, DECK + 0.012, 0.29), 4, (0, 1, 0), 0.018)


def elev_drive(g):
    """Yükseliş dişli zinciri (kundakta): ön kutunun üstünde iki levhalı yatakta pinyon; sol yanaktan geçen mil; açılı dişli
    kutusu; dik mil; tabladaki ara dişli kutusu; tabla boyunca sütuna mil (yataklarla). Ortadaki dişli yay ve pinyon:
    Saratov önden (kalkan aralığında dişli) ve ref 04 (beşiğin altında yay); dişli zincirinin yolu tahmin."""
    gear_ring(g, (SEC_X, PY, PZ), 'x', PIN_R, 0.042, 19, 0.012, inner=0.016)      # 19 diş: dişli yayın adımı (51 diş / 97°)
    cylp(g, (-0.045, PY, PZ), (0.585, PY, PZ), 0.018, n=12)
    for sx in (-1, 1):
        pl = [(0.02, 0.98), (0.11, 0.98)] + arc(PZ, PY, 0.03, -20, 200, 8) + [(PZ - 0.03, PY - 0.03), (0.02, 1.06)]
        prism(g, pl, sx * 0.026, sx * 0.034, 'zy')
        cyl(g, (sx * 0.037, PY, PZ), 0.03, 0.014, 'x', n=16)
    with g.lvl(1):
        boxr(g, -0.034, 0.034, 0.98, 0.99, 0.02, 0.11)
        # sol yanağın iki yüzünde yatak göbekleri ve flanş
        for x in (CH0 - 0.008, CH1 + 0.008):
            cyl(g, (x, PY, PZ), 0.034, 0.016, 'x', n=16)
        cyl(g, (CH1 + 0.017, PY, PZ), 0.05, 0.006, 'x', n=16)
    # açılı dişli kutusu ve dik mil, tabladaki ara kutu
    boxr(g, 0.53, 0.64, PY - 0.05, PY + 0.05, PZ - 0.075, PZ + 0.05, bev=0.01)
    cylp(g, (0.585, 0.96, PZ - 0.04), (0.585, PY - 0.05, PZ - 0.04), 0.017, n=10)
    boxr(g, 0.42, 0.61, DECK, 0.96, -0.22, -0.02, bev=0.012)
    with g.lvl(1):
        cyl(g, (0.585, PY + 0.055, PZ - 0.012), 0.04, 0.012, 'y', n=16)
        cyl(g, (0.645, PY, PZ), 0.03, 0.012, 'x', n=14)
        boxr(g, 0.50, 0.53, 0.98, 0.99, -0.20, -0.04)
        for zz in (-0.21, -0.03):
            boxr(g, 0.41, 0.62, DECK, DECK + 0.012, zz - 0.012, zz + 0.012)
    # tabla boyunca mil ve sütuna açılı kutu
    cylp(g, (0.60, 0.86, -0.22), (0.60, 0.86, -0.61), 0.016, n=10)
    boxr(g, 0.57, 0.70, 0.80, 0.92, -0.70, -0.60)
    with g.lvl(1):
        for zz in (-0.33, -0.50):
            boxr(g, 0.578, 0.622, DECK, 0.845, zz - 0.02, zz + 0.02)
            cyl(g, (0.60, 0.86, zz), 0.03, 0.044, 'z', n=14)
    with g.lvl(2):
        for zz in (PZ - 0.05, PZ + 0.03):
            hexnut(g, (0.64, PY + 0.03, zz), (1, 0, 0), 0.014, washer=False)
        bolt_line(g, (0.43, 0.96, -0.21), (0.60, 0.96, -0.21), 4, (0, 1, 0), 0.016)
        bolt_ring(g, (CH1 + 0.02, PY, PZ), (1, 0, 0), 0.042, 4, 0.012)
        for zz in (-0.33, -0.50):
            bolt_line(g, (0.583, DECK + 0.006, zz), (0.617, DECK + 0.006, zz), 2, (0, 1, 0), 0.012)
        grease(g, (0.585, PY + 0.05, PZ + 0.035), (0, 1, 0))
        grease(g, (0.0, PY + 0.03, PZ + 0.03), (0, 1, 0))
    g.oil.append(((0.52, DECK, -0.12), 0.14))
    g.oil.append(((0.0, 0.98, 0.06), 0.06))


def left_station(g):
    """Sol (+x) yükseliş nişancısı (AZP G1 fotoğrafı): sütun, başlık dişli kutusu, üstünde iki kadranlı alıcı (kadranlar
    yukarı bakar), ortak milde başlığın iki yanında el çarkı, dış yanında ESP-57 yükseliş motoru; ayak tetiği ve dayanağı."""
    cx, cz = EVX, EVZ
    lathe(g, (cx, DECK, cz), 'y', [(0.0, 0.0), (0.10, 0.0), (0.10, 0.014), (0.075, 0.03), (0.0, 0.03)], n=20)
    boxr(g, cx - 0.06, cx + 0.06, DECK, 1.10, cz - 0.06, cz + 0.06, bev=0.012)
    boxr(g, 0.62, 0.80, 1.10, 1.28, cz - 0.10, cz + 0.10, bev=0.014)
    dial_box(g, (cx, 1.37, cz), (0, 1, 0), (-1, 0, 0), 0.22, 0.12, 0.09, n=2)
    # ortak mil ve iki el çarkı (iç çarkın kolu arkada: besleme masasının süpürdüğü yerin dışında)
    cylp(g, (0.565, 1.19, cz), (0.86, 1.19, cz), 0.02, n=10)
    handwheel(g, (0.86, 1.19, cz), (1, 0, 0), 0.15, spokes=3, rim=0.014)
    R, rim = 0.13, 0.013
    handwheel(g, (0.565, 1.19, cz), (-1, 0, 0), R, spokes=3, rim=rim, handle=False)
    hp = Vector((0.565, 1.19, cz - R))
    cylp(g, hp, hp + Vector((-rim * 2.4, 0, 0)), rim * 0.55, STEEL_C, STEEL, n=8)
    cylp(g, hp + Vector((-rim * 2.2, 0, 0)), hp + Vector((-rim * 2.2 - R * 0.55, 0, 0)), rim * 1.05, BLACK_C, BLACK, n=10, r2=rim * 0.9)
    motor(g, (0.86, 0.86, cz), (0, 0, 1), 0.085, 0.24)
    with g.lvl(1):
        # başlığın yan kapağı, mandallı ön kapak; motor kaplini
        boxr(g, 0.60, 0.62, 1.13, 1.25, cz - 0.07, cz + 0.07)
        box(g, (cx, 0.93, cz + 0.062), (0.09, 0.22, 0.006))
        lever(g, (cx + 0.03, 1.02, cz + 0.068), (cx + 0.03, 0.95, cz + 0.085), 0.005, knob=0.010, col=None, cls=PAINT)
        boxr(g, 0.76, 0.78, 0.80, 0.92, cz - 0.04, cz + 0.04)
        # ayak tetiği ve bağlantı çubuğu öne
        with g.at(Tr(0.55, DECK, -0.98)):
            boxr(g, -0.03, 0.03, 0.0, 0.03, -0.03, 0.03)
            box(g, (0, 0.045, 0.04), (0.09, 0.012, 0.14), M=Rx(0.35), pat=P_TREAD)
        cylp(g, (0.55, DECK + 0.05, -0.94), (0.50, DECK + 0.05, -0.62), 0.008, n=6)
        cylp(g, (0.50, DECK + 0.05, -0.62), (0.36, DECK + 0.08, -0.16), 0.008, n=6)
        box(g, (0.33, DECK + 0.08, -0.14), (0.05, 0.05, 0.05))
        # ayak dayanağı
        cylp(g, (0.65, DECK + 0.10, -0.90), (0.97, DECK + 0.10, -0.90), 0.012, n=8)
        for x in (0.66, 0.96):
            cylp(g, (x, DECK, -0.90), (x, DECK + 0.10, -0.90), 0.012, n=8)
    with g.lvl(2):
        bolt_ring(g, (cx, DECK + 0.014, cz), (0, 1, 0), 0.085, 6, 0.018)
        bolt_line(g, (0.60, 1.135, cz - 0.05), (0.60, 1.245, cz - 0.05), 2, (-1, 0, 0), 0.012)
        bolt_line(g, (0.60, 1.135, cz + 0.05), (0.60, 1.245, cz + 0.05), 2, (-1, 0, 0), 0.012)
        grease(g, (0.80, 1.26, cz + 0.06), (1, 0, 0))
        tag1(g, (0.801, 1.16, cz - 0.05), (1, 0, 0), (0, 1, 0), 0.06, 0.04)


def motor(g, c, axis, r, L):
    """Servo motoru: kanatlı silindir gövde, uç kapakları, ayaklar, üstte uç kutusu."""
    c = Vector(c)
    a = Vector(axis).normalized()
    cylp(g, c - a * L / 2, c + a * L / 2, r, n=20)
    with g.lvl(1):
        for k in range(7):
            t = -L * 0.38 + L * 0.76 * k / 6
            cylp(g, c + a * (t - 0.004), c + a * (t + 0.004), r * 1.1, n=20)
        for t in (-L / 2, L / 2):
            cylp(g, c + a * t, c + a * (t + (0.02 if t > 0 else -0.02)), r * 0.82, n=16)
        # ayaklar tablaya
        side = Vector((0, 1, 0)).cross(a).normalized()
        for t in (-L * 0.3, L * 0.3):
            p = c + a * t
            box(g, (p.x, (DECK + c.y - r * 0.6) / 2, p.z), (abs(side.x) * r * 1.5 + abs(a.x) * 0.04, c.y - r * 0.6 - DECK, abs(side.z) * r * 1.5 + abs(a.z) * 0.04))
        box(g, c + Vector((0, r + 0.025, 0)), (0.07, 0.05, 0.08))
        cylp(g, c + Vector((0, r + 0.05, 0.03)), c + Vector((0, r + 0.08, 0.06)), 0.010, BLACK_C, BLACK, n=8)
    with g.lvl(2):
        tag1(g, c + side * (r * 1.105) + a * (L * 0.1), side, (0, 1, 0), 0.06, 0.035)


def right_station(g):
    """Sağ (-x): dönüş sütunu (iki hızlı iki el çarkı arkaya bakar), sütun üstünde otomatik nişangâh (kolimatörü sağ
    pencerenin arkasında), alıcı; servo motoru ve dişli kutusu (dönüş pinyonu tablanın altında)."""
    cx, cz = TVX, TVZ
    lathe(g, (cx, DECK, cz), 'y', [(0.0, 0.0), (0.10, 0.0), (0.10, 0.014), (0.075, 0.03), (0.0, 0.03)], n=20)
    boxr(g, cx - 0.065, cx + 0.065, DECK, 1.20, cz - 0.065, cz + 0.065, bev=0.012)
    boxr(g, cx - 0.11, cx + 0.14, 1.20, 1.40, cz - 0.10, cz + 0.10, bev=0.014)
    # iki el çarkı (iç: ince, dış: kaba hız)
    for (x, R) in ((cx + 0.115, 0.105), (cx - 0.135, 0.13)):
        cylp(g, (x, 1.30, cz - 0.10), (x, 1.30, -0.835), 0.018, n=10)
        handwheel(g, (x, 1.30, -0.84), (0, 0, -1), R, spokes=3 if R < 0.12 else 4, rim=0.013)
    # nişangâh
    sight(g)
    # dönüş alıcısı (dış yanda dirsekte)
    with g.lvl(1):
        boxr(g, cx - 0.17, cx - 0.11, 1.30, 1.36, -0.72, -0.66)
    dial_box(g, (cx - 0.23, 1.47, -0.75), (0, 0, -1), (0, 1, 0), 0.15, 0.12, 0.10, n=2)
    with g.lvl(1):
        boxr(g, cx - 0.27, cx - 0.17, 1.36, 1.41, -0.82, -0.66)
        motor(g, (-0.48, 0.83, 0.0), (0, 0, 1), 0.085, 0.22)
        boxr(g, -0.62, -0.42, DECK, 0.96, -0.22, -0.05, bev=0.012)
        # mil: kutudan sütuna
        cylp(g, (-0.60, 0.88, -0.22), (-0.60, 0.88, cz + 0.065), 0.016, n=10)
        # ayak dayanağı
        cylp(g, (cx - 0.17, DECK + 0.10, -0.92), (cx + 0.17, DECK + 0.10, -0.92), 0.012, n=8)
        for x in (cx - 0.16, cx + 0.16):
            cylp(g, (x, DECK, -0.92), (x, DECK + 0.10, -0.92), 0.012, n=8)
    with g.lvl(2):
        bolt_ring(g, (cx, DECK + 0.014, cz), (0, 1, 0), 0.085, 6, 0.018)
        bolt_line(g, (-0.61, 0.96, -0.21), (-0.43, 0.96, -0.21), 4, (0, 1, 0), 0.016)
        grease(g, (cx + 0.14, 1.33, cz), (1, 0, 0))
        tag1(g, (cx + 0.141, 1.25, cz + 0.05), (1, 0, 0), (0, 1, 0), 0.06, 0.04)
    g.oil.append(((-0.52, DECK, -0.13), 0.14))


SX_ = -0.10                          # nişangâhın eski yerine göre kayması (sağ pencere)


def sight(g):
    """Otomatik uçaksavar nişangâhı (dönüş sütununun üstünde): ayak, hesap kutusu, vektör düzeneği, ölçekler, ayar el
    çarkı, kolimatör ve göz siperi; önde beşiğe giden çubuğun kulağı."""
    with g.at(Tr(SX_, 0, 0)):
        cylp(g, (-0.55, 1.40, -0.68), (-0.55, 1.50, -0.68), 0.05, n=16)
        boxr(g, -0.66, -0.44, 1.50, 1.70, -0.80, -0.56, bev=0.014)
        boxr(g, -0.62, -0.47, 1.70, 1.86, -0.78, -0.60, bev=0.012)
        with g.lvl(1):
            # vektör kolları ve ölçek yayları (iç yanda)
            for k, y in enumerate((1.74, 1.80)):
                lathe(g, (-0.44, y, -0.69), 'x', [(0.07, -0.004), (0.085, -0.004), (0.085, 0.004), (0.07, 0.004)], BRIGHT_C, BRIGHT, n=8, closed=True,
                      a0=math.radians(40 + 30 * k), a1=math.radians(150 + 20 * k))
            box(g, (-0.44, 1.60, -0.68), (0.012, 0.12, 0.16), D, STEEL)
            lever(g, (-0.47, 1.80, -0.62), (-0.43, 1.84, -0.54), 0.006, knob=0.012)
            # ayar el çarkı (dış yanda)
            cylp(g, (-0.66, 1.62, -0.70), (-0.70, 1.62, -0.70), 0.012, D, STEEL, n=8)
            handwheel(g, (-0.705, 1.62, -0.70), (-1, 0, 0), 0.06, spokes=3, rim=0.008)
            # kolimatör başı: kutu, eğik yansıtıcı cam, göz siperi
            boxr(g, -0.60, -0.50, 1.86, 1.95, -0.80, -0.70, D, PAINT)
            box(g, (-0.55, 1.985, -0.72), (0.085, 0.075, 0.006), GLASS_C, GLASS, M=Rx(-0.6))
            for x in (-0.596, -0.504):
                prism(g, [(-0.76, 1.95), (-0.70, 1.95), (-0.70, 2.02)], x - 0.003, x + 0.003, 'zy', D, PAINT)
            scope(g, (-0.55, 1.905, -0.86), (-0.55, 1.905, -0.80), 0.022)
            # çubuk kulağı (A ucu)
            lug = [(-0.60, 1.86), (-0.58, 1.86), (-0.55, 1.915)] + arc(-0.55, 1.93, 0.02, -60, 180, 6)[1:] + [(-0.60, 1.90)]
            prism(g, lug, -0.522, -0.512, 'zy')
            cylp(g, (-0.524, 1.93, -0.55), (-0.488, 1.93, -0.55), 0.005, STEEL_C, STEEL, n=8)
        with g.lvl(2):
            for (y, z) in ((1.52, -0.79), (1.52, -0.57), (1.68, -0.79), (1.68, -0.57)):
                hexnut(g, (-0.661, y, z), (-1, 0, 0), 0.014, washer=False)
            tag1(g, (-0.55, 1.62, -0.801), (0, 0, -1), (0, 1, 0), 0.08, 0.05)


def seats(g):
    """Pres sac traktör oturakları (delikli), arkalıklı; tablanın kenarında eğik borulara oturur."""
    for (c, foot) in (((0.71, 1.12, -1.20), (0.68, DECK, -0.99)), ((TVX, 1.12, -1.18), (TVX + 0.03, DECK, -1.00)),
                      ((-0.98, 1.12, -1.02), (-0.82, DECK, -0.78))):
        seat(Split(g, 40.0), c, 0.0, w=0.34, d=0.30, back=0.30)
        cx, cy, cz = c
        tube_segs(g, [(cx, cy - 0.015, cz), (cx, cy - 0.12, cz), (lerp(cx, foot[0], 0.6), cy - 0.28, lerp(cz, foot[2], 0.6)), foot], 0.026, None, PAINT, n=10)
        lathe(g, foot, 'y', [(0.0, 0.0), (0.06, 0.0), (0.06, 0.012), (0.03, 0.03), (0.0, 0.03)], n=14)
        with g.lvl(1):
            lever(g, (cx + 0.05, cy - 0.06, cz + 0.08), (cx + 0.12, cy - 0.10, cz + 0.12), 0.006, knob=0.012, col=None, cls=PAINT)


def ready_rack(g):
    """Hazır tarak rafı (sol önde): iki yan levha, rafları ve dip dayanağı; 4 dolu tarak (16 fişek), burunlar öne."""
    x0, x1 = 0.645, 0.985
    z0, z1 = -0.44, 0.12
    side = [(z0, DECK), (z1, DECK), (z1, 1.10), (z0 + 0.10, 1.10), (z0, 1.02)]
    for x in (x0, x1 - 0.008):
        plate(Split(g), side, [ellipse((z0 + z1) / 2, 0.92, 0.12, 0.08, 14)], x, x + 0.008, 'zy')
    boxr(g, x0, x1, DECK, DECK + 0.03, z0, z1)
    boxr(g, x0, x1, DECK + 0.03, 1.04, z0 - 0.012, z0)
    with g.lvl(1):
        for k in range(4):
            y = 0.78 + 0.085 * k - 0.042
            for zz in (z0 + 0.03, z0 + 0.42):
                boxr(g, x0 + 0.008, x1 - 0.008, y - 0.004, y, zz - 0.015, zz + 0.015)
        for k in range(4):
            clip57(g, (x0 + 0.044, 0.78 + 0.085 * k, z0 + 0.002), (0, 0, 1), (1, 0, 0), lvl=1, nr=10)
    with g.lvl(2):
        for x in (x0, x1):
            bolt_line(g, (x, DECK + 0.015, z0 + 0.05), (x, DECK + 0.015, z1 - 0.05), 3, (1 if x > 0.8 else -1, 0, 0), 0.014)


def yaw_cables(g):
    """Veri ve güç kabloları: pivottan alıcılara ve motorlara, tablaya kelepçeli."""
    with g.lvl(1):
        runs = [
            # sol alıcı (başlığın üstünde): sütunun arkasından çıkar
            [(0.03, DECK + 0.03, -0.06), (0.14, DECK + 0.012, -0.30), (0.40, DECK + 0.012, -0.70), (0.55, DECK + 0.012, -0.86),
             (0.68, DECK + 0.012, -0.86), (0.68, DECK + 0.03, -0.85), (0.68, 1.08, -0.85), (0.69, 1.30, -0.85), (0.70, 1.32, -0.835)],
            # sağ alıcı (dış yanda dirsekte): sütunun dış ön köşesinden, başlığın dışından kadran kutusunun önüne
            [(-0.03, DECK + 0.03, -0.06), (-0.14, DECK + 0.012, -0.30), (-0.45, DECK + 0.012, -0.48), (-0.72, DECK + 0.012, -0.545),
             (-0.73, DECK + 0.03, -0.55), (-0.73, 1.12, -0.55), (-0.765, 1.17, -0.555), (-0.765, 1.33, -0.565), (-0.80, 1.40, -0.60),
             (-0.84, 1.44, -0.645)],
            # sol yükseliş motoru (sütunun dış yanında)
            [(0.05, DECK + 0.03, -0.02), (0.30, DECK + 0.012, -0.40), (0.60, DECK + 0.012, -0.555), (0.96, DECK + 0.012, -0.555),
             (0.975, 0.80, -0.62), (0.96, 0.95, -0.68), (0.90, 0.97, -0.70)],
            # sağ dönüş motoru (önde; ön kutunun arkasından)
            [(-0.05, DECK + 0.03, -0.03), (-0.30, DECK + 0.012, -0.03), (-0.35, DECK + 0.03, -0.03), (-0.355, 0.95, -0.03), (-0.445, 0.95, -0.03)],
        ]
        for pts in runs:
            tube_segs(g, pts, 0.009, BLACK_C, RUBBER, n=6)
    with g.lvl(2):
        for pts in runs:
            for (a, b) in zip(pts[1:-1], pts[2:]):
                p = Vector(a).lerp(Vector(b), 0.5)
                if p.y < DECK + 0.03:
                    box(g, (p.x, DECK + 0.006, p.z), (0.03, 0.012, 0.024))


# ================================================================ beşik
def pitch(g):
    with g.part('pitch'):
        # muylu bloğu ve muylular
        box(g, (0, 0, 0), (0.40, 0.24, 0.24), bev=0.014)
        for s in (-1, 1):
            cylp(g, (s * 0.20, 0, 0), (s * 0.29, 0, 0), 0.05, D, STEEL, n=16)
        # beşik kovanı; önde flanşlı büyük bilezik ve namlu yatağı (Hanoi önden)
        cyl(g, (0, 0, 0.35), 0.118, 0.90, 'z', n=32)
        lathe(g, (0, 0, 0), 'z', [(0.118, 0.795), (0.142, 0.795), (0.142, 0.812), (0.136, 0.818), (0.136, 0.922), (0.126, 0.936),
                                   (0.09, 0.94), (0.094, 0.945), (0.094, 0.958), (0.088, 0.964), (0.066, 0.964)], n=32)
        lathe(g, (0, 0, 0), 'z', [(0.066, 0.964), (0.059, 0.964), (0.059, 0.92)], D, STEEL, n=24)
        with g.lvl(1):
            for zz in (0.12, 0.50):
                cyl(g, (0, 0, zz), 0.124, 0.03, 'z', n=32)
            box(g, (0, 0.124, 0.45), (0.03, 0.016, 0.62))
            lathe(g, (0, 0, 0), 'z', [(0.118, -0.115), (0.135, -0.11), (0.135, -0.10), (0.118, -0.095)], n=32)
            # kovanın yanlarında bir sıra soğutma deliği (Hanoi önden: sağ yanda yedi delik; sol yan görünmüyor, simetrik sayıldı)
            for s in (-1, 1):
                for zz in (0.22, 0.29, 0.36, 0.43, 0.57, 0.64, 0.71):
                    cyl(g, (s * 0.1176, 0, zz), 0.0125, 0.004, 'x', 0x151617, BLACK, n=10)
        recoil_brake(g)
        receiver(g)
        feed_table(g)
        clip_chute(g)
        sector(g)
        sight_crank(g)
        for s in (-1, 1):
            clevis(g, s)
        with g.lvl(2):
            for s in (-1, 1):
                hexnut(g, (s * (0.29 if s > 0 else 0.31), 0, 0), (s, 0, 0), 0.035)
            bolt_ring(g, (0, 0, 0.964), (0, 0, 1), 0.077, 8, 0.012)
            bolt_ring(g, (0, 0, 0.795), (0, 0, -1), 0.131, 12, 0.013)
            for zz in (0.25, 0.70):
                grease(g, (0.0, 0.124, zz), (0, 1, 0))
        g.oil.append(((0.0, TY - 0.2, TZ - 0.5), 0.12))
        g.oil.append(((0.0, TY + 0.06, TZ + 0.96), 0.07))


def recoil_brake(g):
    """Geri tepme freni: beşiğin altında silindir, iki eğerle bağlı; önde bilezikli kapak ve altıgen tapa (Hanoi önden: çapı
    beşiğin yarısı kadar, ön ucu bileziğin ~0,2 m gerisinde). Arka ucu ve iç düzeni görünmüyor: tahmin."""
    by, r = -0.185, 0.060
    cylp(g, (0, by, 0.30), (0, by, 0.70), r, n=20)
    lathe(g, (0, by, 0), 'z', [(r, 0.70), (0.066, 0.702), (0.066, 0.722), (0.058, 0.734), (0.032, 0.74), (0.0, 0.74)], n=20)
    lathe(g, (0, by, 0), 'z', [(0.0, 0.272), (0.034, 0.276), (0.054, 0.288), (r, 0.30)], n=20)
    with g.lvl(1):
        cyl(g, (0, by, 0.752), 0.022, 0.024, 'z', D, STEEL, n=6)
        cyl(g, (0, by, 0.665), 0.064, 0.022, 'z', n=20)
        for zz in (0.36, 0.60):
            boxr(g, -0.05, 0.05, by + 0.03, -0.100, zz - 0.022, zz + 0.022)
    with g.lvl(2):
        for zz in (0.36, 0.60):
            for sx in (-1, 1):
                hexnut(g, (sx * 0.05, by + 0.052, zz), (sx, 0, 0), 0.014, washer=False)
        grease(g, (0, by - r, 0.45), (0, -1, 0))


def receiver(g):
    """Gövde (alıcı kutusu): yan levhalar, menteşeli üst kapak, solda besleme penceresi, sağda tarak çıkışı, altta arkada
    kovan çıkışı, arkada tampon kapağı, sağda kurma kolu, altta ateşleme kutusu (dişli yayın solunda)."""
    box(g, (0, -0.01, -0.46), (0.31, 0.36, 0.76), bev=0.016)
    lathe(g, (0, 0, 0), 'z', [(0.0, -0.875), (0.065, -0.875), (0.085, -0.865), (0.09, -0.85), (0.09, -0.835)], n=24)
    with g.lvl(1):
        # üst kapak ve kaburgaları, menteşe, arka mandal
        boxr(g, -0.14, 0.14, 0.17, 0.184, -0.80, -0.14)
        for zz in (-0.62, -0.38):
            boxr(g, -0.13, 0.13, 0.184, 0.196, zz - 0.012, zz + 0.012)
        hinge(g, (0, 0.186, -0.13), (1, 0, 0), 0.012, 0.22, knuckles=3)
        box(g, (0, 0.19, -0.80), (0.06, 0.025, 0.03), D, STEEL)
        # besleme penceresi (sol) ve taraklarla parlamış dudakları
        boxr(g, 0.154, 0.157, 0.017, 0.100, -0.68, -0.13, BLACK_C, BLACK)
        boxr(g, 0.155, 0.175, 0.100, 0.112, -0.69, -0.12, BRIGHT_C, BRIGHT)
        # boş tarak çıkışı (sağ)
        boxr(g, -0.157, -0.154, -0.005, 0.090, -0.56, -0.16, BLACK_C, BLACK)
        # kovan çıkışı (altta arkada) ve yan kapak levhaları
        boxr(g, -0.06, 0.06, -0.193, -0.19, -0.82, -0.64, BLACK_C, BLACK)
        for s in (-1, 1):
            boxr(g, s * 0.155, s * 0.161, -0.17, -0.03, -0.80, -0.56)
        # kurma kolu (sağ arka)
        cyl(g, (-0.165, 0.02, -0.76), 0.022, 0.02, 'x', D, STEEL, n=12)
        lever(g, (-0.175, 0.02, -0.76), (-0.188, -0.07, -0.84), 0.011, knob=0.02)
        # ateşleme düzeneği kutusu (altta, dişli yayın ve pinyonun solunda)
        boxr(g, 0.065, 0.135, -0.225, -0.19, -0.62, -0.48)
    with g.lvl(2):
        for s in (-1, 1):
            for (y, z) in ((-0.15, -0.78), (-0.15, -0.58), (-0.05, -0.78), (-0.05, -0.58)):
                hexnut(g, (s * 0.161, y, z), (s, 0, 0), 0.016, washer=False)
            bolt_line(g, (s * 0.156, 0.15, -0.80), (s * 0.156, 0.15, -0.16), 5, (s, 0, 0), 0.014)
        bolt_ring(g, (0, 0, -0.875), (0, 0, -1), 0.05, 6, 0.014)
        tag1(g, (0.162, -0.10, -0.68), (1, 0, 0), (0, 1, 0), 0.07, 0.045)
        bolt_line(g, (0.075, -0.225, -0.60), (0.125, -0.225, -0.60), 2, (0, -1, 0), 0.012)


def feed_table(g):
    """Besleme masası (sol): yatay levha (ortasında dikdörtgen pencere: AZP G1), dışta yukarı dudak ve aşağı kıvrık kenar, dip
    dayanağı, alt kaburgalar, besleme tırnakları, altında itici silindiri; üstünde 4 fişeklik tarak."""
    x0, x1 = 0.155, 0.52
    z0, z1 = -0.69, -0.125
    win = rrect(0.25, -0.40, 0.45, -0.22, 0.014, 2)
    slots = [rrect(x - 0.01, -0.60, x + 0.01, -0.46, 0.008, 2) for x in (0.24, 0.32, 0.40)]
    plate(Split(g), [(x0, z0), (x1, z0), (x1, z1), (x0, z1)], [win] + slots, 0.005, 0.017, 'xz')
    boxr(g, x1 - 0.006, x1 + 0.006, -0.035, 0.062, z0, z1)
    boxr(g, x0, x1, 0.005, 0.11, z0 - 0.012, z0)
    with g.lvl(1):
        for zz in (-0.64, -0.43, -0.17):
            prism(g, [(x0, 0.005), (x1 - 0.006, 0.005), (x1 - 0.006, -0.035), (x0 + 0.06, -0.045), (x0, -0.045)], zz - 0.005, zz + 0.005, 'xy')
        for x in (0.24, 0.32, 0.40):
            box(g, (x, 0.024, -0.53), (0.012, 0.016, 0.08), D, STEEL, M=Rx(0.25))
        boxr(g, x0, x0 + 0.03, 0.10, 0.13, z0, z1, D, STEEL)
        # itici silindiri (masanın altında, gövdeden dışa)
        cylp(g, (0.15, -0.04, -0.31), (0.47, -0.04, -0.31), 0.026, n=14)
        cylp(g, (0.47, -0.04, -0.31), (0.50, -0.04, -0.31), 0.018, D, STEEL, n=10)
        for x in (0.22, 0.40):
            boxr(g, x - 0.015, x + 0.015, -0.03, 0.005, -0.33, -0.29)
    clip57(g, (0.20, 0.0575, -0.672), (0, 0, 1), (1, 0, 0), lvl=0, nr=12)
    with g.lvl(2):
        bolt_line(g, (x0 + 0.015, 0.017, z0 + 0.04), (x0 + 0.015, 0.017, z1 - 0.04), 4, (0, 1, 0), 0.014)
        grease(g, (0.30, -0.066, -0.31), (0, -1, 0))


def clip_chute(g):
    """Boş tarak oluğu (sağ): gövdeden dışa ve aşağı eğik levha, yanlarda dudaklar, altında X preslenmiş berkitme, dış ucunda
    aşağı kıvrık kenar, alttan destek çubuğu."""
    z0, z1 = -0.58, -0.14
    xa, xb, yb = -0.157, -0.369, -0.080
    P = [(xa, 0.000, z0), (xa, 0.000, z1), (xa, -0.006, z1), (xa, -0.006, z0),
         (xb, yb, z0), (xb, yb, z1), (xb, yb - 0.006, z1), (xb, yb - 0.006, z0)]
    hexa(g, P, bev=0.0)
    for zz in (z0, z1):
        hexa(g, [(xa, 0.0, zz - 0.004), (xa, 0.055, zz - 0.004), (xa, 0.055, zz + 0.004), (xa, 0.0, zz + 0.004),
                 (xb, yb, zz - 0.004), (xb, yb + 0.04, zz - 0.004), (xb, yb + 0.04, zz + 0.004), (xb, yb, zz + 0.004)])
    boxr(g, xb - 0.006, xb, yb - 0.036, yb, z0, z1)
    with g.lvl(1):
        for (za, zb) in ((z0 + 0.03, z1 - 0.03), (z1 - 0.03, z0 + 0.03)):
            cylp(g, (-0.17, -0.015, za), (-0.355, -0.084, zb), 0.006, n=6)
        cylp(g, (-0.157, -0.03, -0.25), (-0.27, -0.06, -0.25), 0.008, D, STEEL, n=6)


def sector(g):
    """Yükseliş dişli yayı (beşiğin altında, ortada; Saratov önden, ref 04): muylu bloğuna ve gövdeye bağlı göbek levhası,
    kenarında kalın bant ve dişli yay (yağlı çelik), üç kaburga. Pinyonu kundakta (elev_drive)."""
    a0, a1 = math.radians(235), math.radians(332)
    gear_sector(g, (SEC_X, 0, 0), 'x', SEC_R, SEC_W, a0, a1, 51, 0.012, web=0.474)
    lathe(g, (SEC_X, 0, 0), 'x', [(0.11, -0.012), (0.432, -0.012), (0.432, 0.012), (0.11, 0.012)], n=17, closed=True, a0=a0, a1=a1)
    lathe(g, (SEC_X, 0, 0), 'x', [(0.43, -0.022), (0.476, -0.022), (0.476, 0.022), (0.43, 0.022)], n=17, closed=True, a0=a0, a1=a1)
    with g.lvl(1):
        for a in (236.6, 283.5, 330.4):
            ar = math.radians(a)
            d = (-math.cos(ar), math.sin(ar))          # (z, y)
            t = (math.sin(ar), math.cos(ar))
            w = 0.011
            poly = [(d[0] * r_ + t[0] * k * w, d[1] * r_ + t[1] * k * w) for (r_, k) in ((0.12, -1), (0.432, -1), (0.432, 1), (0.12, 1))]
            prism(g, poly, -0.02, 0.02, 'zy')
    with g.lvl(2):
        for a in (250.0, 270.0, 297.0, 317.0):
            ar = math.radians(a)
            for sx in (-1, 1):
                hexnut(g, (sx * 0.022, 0.453 * math.sin(ar), -0.453 * math.cos(ar)), (sx, 0, 0), 0.014, washer=False)
    g.oil.append(((0.0, TY - 0.47, TZ - 0.12), 0.10))


def sight_crank(g):
    """Sağ muylu ucunda nişangâh krankı: göbek, kol, B pimi."""
    cyl(g, (-0.30, 0, 0), 0.04, 0.02, 'x', n=16)
    b = SIGHT_B
    M, L = look((-0.302, 0, 0), (-0.302, b[1] - TY, b[2] - TZ))
    with g.at(M):
        box(g, (0, 0, L / 2), (0.008, 0.03, L + 0.03))
    cyl(g, (-0.302, b[1] - TY, b[2] - TZ), 0.016, 0.010, 'x', n=12)
    cylp(g, (-0.296, b[1] - TY, b[2] - TZ), (-0.328, b[1] - TY, b[2] - TZ), 0.005, STEEL_C, STEEL, n=8)


def clevis(g, s):
    """Denge silindiri çatalı: muylu bloğunun altında iki kulak ve pim (B ucu)."""
    by, bz = BAL_B[1] - TY, BAL_B[2] - TZ
    for x0, x1 in ((BX - 0.045, BX - 0.031), (BX + 0.031, BX + 0.045)):
        lug = [(bz - 0.065, -0.115), (bz + 0.06, -0.115), (bz + 0.035, by)] + arc(bz, by, 0.035, 0, -180, 8)[1:] + [(bz - 0.04, by + 0.03)]
        prism(g, lug, s * x0, s * x1, 'zy')
    cylp(g, (s * (BX - 0.05), by, bz), (s * (BX + 0.05), by, bz), 0.010, STEEL_C, STEEL, n=8)
    with g.lvl(2):
        hexnut(g, (s * (BX + 0.05), by, bz), (s, 0, 0), 0.02)


# ================================================================ namlu
def recoil(g):
    with g.part('recoil'):
        lathe(g, (0, 0, 0), 'z', [(0.0, 0.80), (0.057, 0.80), (0.056, 1.25), (0.053, 2.20), (0.049, 3.20), (0.0465, 3.90), (0.050, 3.905),
                                   (0.050, 3.985)], n=28)
        # namlu freni: delikli silindir (5 sıra × 8 delik), ön yüzde ağız; ağzın içi işlenmiş çelik
        lathe(g, (0, 0, 0), 'z', [(0.050, 3.985), (0.062, 3.988), (0.068, 3.998), (0.068, 4.382), (0.063, 4.398), (0.040, 4.40)], n=32)
        lathe(g, (0, 0, 0), 'z', [(0.040, 4.40), (0.0305, 4.395), (0.0305, 4.37)], BRIGHT_C, BRIGHT, n=32)
        lathe(g, (0, 0, 0), 'z', [(0.0305, 4.37), (0.0, 4.37)], 0x151617, BLACK, n=16)
        with g.lvl(1):
            for j in range(5):
                zz = 4.06 + 0.07 * j
                for k in range(8):
                    a = 2 * math.pi * (k + 0.5) / 8
                    d = Vector((math.cos(a), math.sin(a), 0.0))
                    cylp(g, d * 0.0645 + Vector((0, 0, zz)), d * 0.0688 + Vector((0, 0, zz)), 0.0125, 0x151617, BLACK, n=10)
            cyl(g, (0, 0, 3.99), 0.064, 0.012, 'z', n=32)


# ================================================================ bağlantılar
BAL_A = 0.58, 1.16
BAL_B = (BX, 1.40, -0.27)


def balancers(g):
    """Çekme tipi yaylı denge silindirleri: gövde (mermi burunlu) kalkan aralığındaki kaidede yan muylularla döner, kol
    beşiğin altındaki çatala bağlanır (gövde: la, kol: lb)."""
    for s in (-1, 1):
        A = Vector((s * BX, BAL_A[1], BAL_A[0]))
        B = Vector((s * BAL_B[0], BAL_B[1], BAL_B[2]))
        la, lb, info = strut(g, A, B, 0.056, 0.024, eye=0.041, clear_a=0.0, bands=3, n=24, eyes=False)
        print(f'denge {s}: {info}')
        u = (B - A).normalized()
        with g.part(la):
            lathe_seg(g, A - u * 0.12, A + u * 0.002, [(0.0, 0.0), (0.016, 0.06), (0.030, 0.17), (0.041, 0.32), (0.049, 0.50),
                                                       (0.054, 0.72), (0.056, 0.88), (0.056, 1.0)], n=24)
            for sx in (-1, 1):
                cylp(g, A + Vector((sx * 0.050, 0, 0)), A + Vector((sx * 0.076, 0, 0)), 0.018, n=12)
            with g.lvl(2):
                grease(g, A + u * 0.10 + Vector((0, 0.056, 0)), (0, 1, 0))
                tag1(g, A + u * 0.30 + Vector((s * 0.0562, 0, 0)), (s, 0, 0), u, 0.045, 0.03, rivets=False)
        with g.part(lb):
            cylp(g, B - u * 0.05, B - u * 0.018, 0.021, n=12)
            cyl(g, B, 0.032, 0.05, 'x', n=16)
            with g.lvl(1):
                cylp(g, B - u * 0.05, B - u * 0.062, 0.028, D, STEEL, n=12)
    g.oil.append(((0.0, 1.30, 0.20), 0.15))


SIGHT_A = (-0.60, 1.93, -0.55)
_aa = math.atan2(SIGHT_A[1] - TY, SIGHT_A[2] - TZ)
_ab = _aa - math.radians((ELEV[0] + ELEV[1]) / 2)
SIGHT_B = (-0.315, TY + 0.12 * math.sin(_ab), TZ + 0.12 * math.cos(_ab))


def sight_rod(g):
    """Nişangâh çubuğu: nişangâhın kulağından sağ muylunun krankına (paralel bağlantı; boy farkı kayar boruda), boyalı."""
    la, lb, info = strut(g, SIGHT_A, SIGHT_B, 0.014, 0.0085, eye=0.016, bands=0, n=10, col=None, cls=PAINT, rod_col=None, rod_cls=PAINT)
    print(f'nişangâh çubuğu: {info}')
