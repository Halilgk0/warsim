# QF 4,5 inç uçaksavar topu Mk II, kara hizmeti sabit kundağında (Mounting 4.5-inch Mk II), beton çukurda: ayrıntılı model
# (2026-12-19). Çizim ya da el kitabı bulunamadı; ölçüler fotoğraflardan (S/hava/ref/aa113: Fort Nelson müze topu yandan ve
# önden, 1939 Chatham kalkansız, 1940 Clapham kalkanlı yandan, 1941 Leeds, Iwade ve 52. alay arkadan), veriler
# S/hava/veri/aa113.md ve NavWeaps; plan ve bütün tahminler S/hava/cikti/aa113/plan.md.
#   - Taban: beton yastık, kenarı dişli çelik tutucu levha (müze topu; dişlerde bağlama cıvataları), cıvatalı çan biçimli sabit
#     yatak ve dışında dönüş dişlisi; levhanın köşesinde kablo kutusu direği ve betona inen borusu; çukur tabanında dik duran
#     hazır fişekler (ref 07), boş kovanlar, sandıklar.
#   - Dönen kısım: perçinli U biçimli gövde (önde yarım tambur ve kapağı, iki yanda muylu yatağına dek yükselen kutu yanaklar;
#     arkası ve üstü açık: dik atışta yay, kama ve doldurma tablası içine iner), yerde sekizgen döner çerçeve ve makara kutuları
#     (ref 04), dikmeler, baklava sac güverte (arkada oyuk), sağda güvertenin altında dolap (ref 04), arkası açık perçinli kalkan:
#     dik yanlar, pahlı tavan kenarları, önde dik yüz ve eğik alın; namlu yarığı ön yüzden alından ve tavandan arkaya dek, altında
#     girintili oluk; arkada üç bölmeli perçinli çerçeve (ortada kemerli büyük açıklık, yanlarda nişancı bölmeleri; refs 05, 07),
#     tavanın altında başlık kutusu.
#     Sol (+x): yükseliş nişancısı (oturak, el çarkı, izleyici ibreli yükseliş alıcısı), sol yanağın ön çıkıntısında dişli kutusu
#     (U tutamak) ve yaya giden pinyon; sol arkada tapa ayar makinesi No 10 (görüntüsü bulunamadı: biçim ve yer tahmin).
#     Sağ (-x): dönüş nişancısı (oturak, el çarkı, dönüş alıcısı), dişli kutusu ve kolonu, sabit dişliye inen mil ve pinyon,
#     yanakta J tutamak; sağ arkada basamak kutusu (ref 05).
#   - Beşik: delikli dökme blok (üstte delikli topuz), muylu boynuzları ve arkaya karşı ağırlığa uzanan kirişler, kovan ve yaka,
#     kamanın üstüne dek uzanan iki geri getirici silindir (ref 03), altta fren silindiri, solda büyük dişli yay (müze: yarıçap
#     1,1 m, muylu merkezli), arkada karşı ağırlık (dökme dilimler, arka üst kenarında iki silindirli oyuk: ref 05), altında
#     doldurma tablası, solunda zincirli elektrikli sürücü kutusu (refs 05, 07).
#   - Kalkan perçinleri ref 04'ün yakın kırpımından: sıra başına 0,12–0,18 m, alt kenarda zikzak çift sıra, iç dikme sütunu.
#   - Namlu: L/45 (5,13 m), yatay sürgülü kama, sağda kama kolu; beşiğin önünde parlak kayma yüzeyi, ileride geri getirici
#     kollarını tutan boyunduruk, basamaklı namlu (kalın gövde, ince uç), ağız şişkinliği; geri tepme 0,46 m (18 inç).
# Ölçüler: muylu ekseni yerden 1,90 m, dönüş ekseninin 0,54 m arkasında; kama yüzü muylunun 0,40 m arkasında, namlu ağzı 4,73 m
# önünde. Parçalar: base, yaw, pitch, recoil (bağlantı yok: karşı ağırlık beşiğe bağlı, denge silindiri yok).
# Boya: bu topa özgü belge yok; dönemin İngiliz Ordusu genel teçhizat rengi Khaki Green No. 3 (oyunda QF 3,7 inç ile aynı renk).
# Yüzeyler (MODELCI): boyalı her şey PAINT (somun ve perçinler de), dişliler, zincir ve mekanizma STEEL, kayma yüzeyleri,
# piston kolları ve kama yüzü BRIGHT, kovanlar BRASS.
import random
from toplar_kit import *

BOYA = 0x5E5E3E        # Khaki Green No. 3 (oyunun İngiliz topları: structures.ts GUN_PAINT aa94/aa113)
PRIMER = 0x7A3E2C      # demir oksitli kırmızı astar (İngiliz "red oxide"; bu topa özgü belge yok)
WEAR = 1.0             # sahada yıpranmış
DUST = 0x8F8572        # Londra çevresi kil toprağının gri-kahve tozu (bataryaların çoğu orada)
MUD = 0x4E4538         # kil çamuru
PITCH = (0.0, 1.90, -0.54)
TIP = (0.0, 0.0, 4.73)
ELEV = (0.0, 80.0)     # Mk II kundak: 0 … +80
BEVEL = 0.009
SOOT = 0.7
LOD_TRIS = (18000, 3000)
D = 0x2E3133           # koyu çelik (mekanizma)
PROJ = 0xA8924F        # yüksek patlayıcı mermi: sarımsı devetüyü (İngiliz renk kuralı; tahmin)
FUZE = 0xB49A62        # mekanik zaman tapası (pirinç)
CONC = 0x9C978C        # beton
TY, TZ = PITCH[1], PITCH[2]

# Taban
G0, G1 = 0.05, 0.11    # beton yastığın ve tutucu levhanın üstü
RACE, FLOOR = 0.36, 0.40   # sabit yatağın üstü, gövdenin iç tabanı
# Gövde
BR = 0.76              # ön yarım tamburun yarıçapı
BX0, BX1 = 0.62, 0.70  # yanakların iç ve dış yüzü (|x|)
DZ = math.sqrt(BR ** 2 - BX1 ** 2)   # tamburun yanaklara girdiği z (0,296)
BTOP = 1.12            # ön kutunun üstü
BREAR = -0.76          # yanakların arka kenarı
FB_Z = 0.32            # ön kutunun arka duvarı (yay bunun arkasından iner)
RB = 0.22              # muylu yatağı göbeği (yanak kenarı)
DECK = 0.86
# Kalkan
SX = 1.35              # yarı genişlik
SZ0, SZ1 = -0.845, 0.86
SY0, SW, SF, SY1 = 0.80, 2.52, 2.02, 2.94   # alt, yan duvar üstü (pah başı), ön yüzün üstü, tavan
SR = 0.80              # düz tavanın yarı genişliği
SGZ = 0.30             # tavanın ön kenarı (alının üstü)
SLOT, SLOT_Y, SLOT_Z = 0.26, 1.45, -0.75   # yarığın yarı genişliği, ön yüzde alt ucu, tavanda arka ucu
INSET = SZ1 - 0.07     # yarığın altındaki oluğun dibi
T = 0.008              # kalkan sacı
# Yükseliş yayı ve pinyon (muyluya göre; açı: 0 arka, 90 üst, 180 ön, 270 alt)
ARC_X = (0.345, 0.375)
ARC_R = 1.10
ARC_A = (201.0, 286.0)
PIN_A = 204.0
PIN_C = 1.145
PIN = (0.36, TY + PIN_C * math.sin(math.radians(PIN_A)), TZ - PIN_C * math.cos(math.radians(PIN_A)))
# Dönüş pinyonu (sağ önde, çerçevenin iç köşesinde)
TRV_A = math.radians(157.5)
TRV = (0.875 * math.cos(TRV_A), 0.875 * math.sin(TRV_A))
UP, DOWN = (0, 1, 0), (0, -1, 0)
rnd = random.Random(4545)

# Boyalı yapıdaki somun ve cıvatalar topla birlikte boyalıdır (kitin varsayılanı çelik).
_kit_hexnut, _kit_bolt_ring, _kit_bolt_line = hexnut, bolt_ring, bolt_line


def hexnut(g, c, normal, s, h=None, col=None, cls=PAINT, washer=True, lvl=2):
    _kit_hexnut(g, c, normal, s, h=h, col=col, cls=cls, washer=washer, lvl=lvl)


def bolt_ring(g, c, axis, R, n, s, col=None, cls=PAINT, a0=0.0, lvl=2, washer=False):
    _kit_bolt_ring(g, c, axis, R, n, s, col=col, cls=cls, a0=a0, lvl=lvl, washer=washer)


def bolt_line(g, p0, p1, n, normal, s, col=None, cls=PAINT, lvl=2):
    _kit_bolt_line(g, p0, p1, n, normal, s, col=col, cls=cls, lvl=lvl)


def nut(g, c, normal, s, col=None, cls=PAINT, lvl=2):
    """Hafif altıgen somun (pahsız, pulsuz; 20 üçgen): çok sayıda olan levha ve flanş cıvataları için."""
    h = s * 0.55
    cyl(g, (0, 0, 0), s / math.sqrt(3), h, 'z', col, cls, n=6, M=Tr(*c) @ frame(normal) @ Tr(0, 0, h / 2), lvl=lvl)


def nut_ring(g, c, axis, R, n, s, col=None, cls=PAINT, a0=0.0, lvl=2):
    M = Tr(*c) @ frame(axis)
    nrm = M.to_3x3() @ Vector((0, 0, 1))
    for k in range(n):
        a = a0 + 2 * math.pi * k / n
        nut(g, M @ Vector((R * math.cos(a), R * math.sin(a), 0)), nrm, s, col, cls, lvl)


def rv(g, c, normal, r=0.0085, col=None, cls=PAINT, lvl=2):
    """Yuvarlak başlı perçin (hafif: 6 kenar, 18 üçgen)."""
    lathe(g, (0, 0, 0), 'z', [(r, 0.0), (r * 0.8, r * 0.38), (0.0, r * 0.62)], col, cls, n=6, M=Tr(*c) @ frame(normal), lvl=lvl)


def rv_run(g, p0, p1, normal, step=0.10, r=0.0085, lvl=2):
    """p0'dan p1'e (uçlar dahil) aralıkla perçin sırası."""
    p0, p1 = Vector(p0), Vector(p1)
    n = max(2, int(round((p1 - p0).length / step)) + 1)
    for k in range(n):
        rv(g, p0.lerp(p1, k / (n - 1)), normal, r, lvl=lvl)


def rv_poly(g, pts, normal, step=0.10, r=0.0085):
    """Kırık çizgi boyunca perçin (köşelerde tekrar etmez)."""
    P = [Vector(p) for p in pts]
    for i in range(len(P) - 1):
        a, b = P[i], P[i + 1]
        n = max(1, int(round((b - a).length / step)))
        for k in range(n + (1 if i == len(P) - 2 else 0)):
            rv(g, a.lerp(b, k / n), normal, r)


def rv_zig(g, p0, p1, normal, side, step, gap):
    """Zikzak çift sıra: p0→p1 boyunca bir sıra, side yönünde gap ötede yarım adım kaydırılmış ikinci sıra (her sırada aralık step)."""
    p0, p1, side = Vector(p0), Vector(p1), Vector(side).normalized()
    n = max(2, int(round((p1 - p0).length / step)) + 1)
    d = (p1 - p0) / (n - 1)
    for k in range(n):
        rv(g, p0 + d * k, normal)
        if k < n - 1:
            rv(g, p0 + d * (k + 0.5) + side * gap, normal)


class Split:
    """Kitin parçasını keskin kenarlarından (iki yüzün normalleri arası açı > deg) kopuk parçalar olarak ekler: ince kapalı
    levhada (kalkan, tabla) orta ve uzak görünüşün çökertmesi iki yüzü birleştirip birini rastgele atmasın (aa57)."""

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
    """Kitin parçasını verilen yönlere bakan düz yüzleri silinmiş olarak ekler (başka bir parçanın içinde ya da altında kalan
    gizli yüz: pişirmede kara kalır, uzak görünüşte açığa çıkıyordu; aa76)."""

    def __init__(self, g, *dirs):
        self._g, self._dirs = g, [Vector(d).normalized() for d in dirs]

    def __getattr__(self, name):
        return getattr(self._g, name)

    def put(self, bm, *a, **k):
        bm.normal_update()
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if any(f.normal.dot(d) > 0.95 for d in self._dirs)], context='FACES')
        self._g.put(bm, *a, **k)


def tag1(g, c, normal, up, w, h, rivets=True):
    """Künye levhası düzey 1'de, perçinleri düzey 2'de (düzey 2 levha orta görünüşte silinince altında kara iz kalıyordu).
    Levhanın arka yüzü yok: yüzeye yapışık 3 mm'lik levhanın arkası pişirmede kara kalıyor, orta görünüşün çökertmesi onu öne
    çıkarıyordu (lod_ao)."""
    old = g._lvl
    g._lvl = min(old, 1)
    try:
        tag(Drop(g, (0, 0, -1)), c, normal, up, w, h, rivets=False, lvl=1)
    finally:
        g._lvl = old
    if rivets:
        with g.at(basis(c, normal, up)):
            for sx in (-1, 1):
                for sy in (-1, 1):
                    rv(g, (sx * (w / 2 - 0.008), sy * (h / 2 - 0.008), 0.003), (0, 0, 1), 0.0035, 0xA8AAA6, BRIGHT, lvl=2)


def arc(cx, cy, r, a0, a1, n):
    """Yay noktaları (derece; a0'dan a1'e, uçlar dahil)."""
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * k / n)), cy + r * math.sin(math.radians(a0 + (a1 - a0) * k / n))) for k in range(n + 1)]


def flat_face(g, loops, a, sign, col=None, cls=PAINT):
    """x = a düzleminde kalınlıksız, delikli tek yüz ((z, y) çokgenleri: ilki dış, ötekiler delik); normali (sign, 0, 0).
    Kutunun düz yüzü bununla yeniden kurulunca üstüne oturan parçanın altında gizli yüz kalmaz: parça deliğin kenarına oturur."""
    tris = tessellate_polygon([[Vector((p[0], p[1], 0)) for p in lp] for lp in loops])
    allp = [p for lp in loops for p in lp]
    bm = bmesh.new()
    vs = [bm.verts.new((a, p[1], p[0])) for p in allp]
    for t in tris:
        try:
            bm.faces.new((vs[t[0]], vs[t[1]], vs[t[2]]))
        except ValueError:
            pass
    bm.normal_update()
    flip = [f for f in bm.faces if f.normal.x * sign < 0]
    if flip:
        bmesh.ops.reverse_faces(bm, faces=flip)
    g.put(bm, col, cls)


def rev(g, c, axis, prof, col=None, cls=PAINT, n=16):
    """Kitin lathe'i gibi döndürme ama recalc'sız: yüzler profilin yürüyüşünden yönlenir (profil eksen boyunca ilerlerken dış
    yüz dışa, geri dönerken eksene, içe yürürken ilerleme yönüne bakar). Çukurun ağzı, iç duvarı ve dibi ayrı renkte ayrı
    çağrılarla kurulabilsin diye: tek başına iç duvarda recalc yüzü dışa çeviriyordu."""
    bm = bmesh.new()
    rings = []
    for (r, t) in prof:
        if r < 1e-7:
            rings.append([bm.verts.new((0, 0, t))])
        else:
            rings.append([bm.verts.new((r * math.cos(2 * math.pi * k / n), r * math.sin(2 * math.pi * k / n), t)) for k in range(n)])
    for A, B in zip(rings, rings[1:]):
        for k in range(n):
            k2 = (k + 1) % n
            if len(B) == 1:
                bm.faces.new((A[k], A[k2], B[0]))
            elif len(A) == 1:
                bm.faces.new((A[0], B[k2], B[k]))
            else:
                bm.faces.new((A[k], A[k2], B[k2], B[k]))
    bmesh.ops.transform(bm, matrix=Tr(*c) @ frame(axis), verts=bm.verts)
    g.put(bm, col, cls)


def at_phi(R, ph):
    """Muylu çevresinde açı (derece; 0 arka, 90 üst, 180 ön, 270 alt) → beşikte (dz, dy)."""
    p = math.radians(ph)
    return (-R * math.cos(p), R * math.sin(p))


def frame3(O, U, V):
    """Yerel x → U, y → V, z → U × V (sağ elli), başlangıç O."""
    U = Vector(U).normalized()
    V = Vector(V)
    V = (V - U * V.dot(U)).normalized()
    N = U.cross(V)
    M = Matrix.Identity(4)
    for i in range(3):
        M[i][0], M[i][1], M[i][2], M[i][3] = U[i], V[i], N[i], O[i]
    return M


def lbar(g, p0, p1, e1, e2, a=0.05, t=0.007, col=None, cls=PAINT, lvl=1):
    """Köşebent: p0→p1 boyunca, kolları e1 ve e2 yönünde (a boy, t kalınlık)."""
    p0, p1 = Vector(p0), Vector(p1)
    e1, e2 = Vector(e1).normalized(), Vector(e2).normalized()
    prof = [(0, 0), (a, 0), (a, t), (t, t), (t, a), (0, a)]
    bm = bmesh.new()
    A = [bm.verts.new(p0 + e1 * u + e2 * v) for u, v in prof]
    B = [bm.verts.new(p1 + e1 * u + e2 * v) for u, v in prof]
    n = len(prof)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((A[i], A[j], B[j], B[i]))
    bm.faces.new(A)
    bm.faces.new(B[::-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    g.put(bm, col, cls, None, lvl=lvl)


def arcs(g, c, axis, prof, a0, a1, k, col=None, cls=PAINT, n=8, lvl=None, closed=True, pat=None):
    """Kısmi döndürme k ayrı yay parçası, her biri n dilim (UV'de her yay kendi adası); kapalı kesitte ilk nokta sona eklenir,
    yay uçlarına kapak konmaz (komşu yay ya da başka parça kapatır)."""
    if closed:
        prof = list(prof) + [prof[0]]
    for i in range(k):
        lathe(g, c, axis, prof, col, cls, n=n, pat=pat, lvl=lvl, a0=a0 + (a1 - a0) * i / k, a1=a0 + (a1 - a0) * (i + 1) / k)


def tube_segs(g, pts, r, col=None, cls=STEEL, n=8, lvl=None, caps=True):
    """Kıvrık boru düz parçalar hâlinde (aa57): kesit parçadan parçaya döndürülerek taşınır, iç uçlara kapak konmaz."""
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


def radial_box(g, r0, r1, ang, y0, y1, w, col=None, cls=PAINT, bev=0.0):
    """Dönüş ekseninden ang açısında (x = r cos, z = r sin), r0'dan r1'e uzanan w enli kutu."""
    rm = (r0 + r1) / 2
    box(g, (rm * math.cos(ang), (y0 + y1) / 2, rm * math.sin(ang)), (w, y1 - y0, r1 - r0), col, cls, bev=bev, M=Ry(math.pi / 2 - ang))


def top_y(poly, z):
    """(z, y) çokgeninin z'deki en üst noktası."""
    best = None
    for (z0, y0), (z1, y1) in zip(poly, poly[1:] + poly[:1]):
        if min(z0, z1) <= z <= max(z0, z1) and abs(z1 - z0) > 1e-9:
            y = y0 + (y1 - y0) * (z - z0) / (z1 - z0)
            best = y if best is None else max(best, y)
    return best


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
    print('DOKUM ' + ' '.join(f'{n}={t}' for n, t in sorted(_TRI, key=lambda x: -x[1])))


# ================================================================ taban
def base(g):
    with g.part('base'):
        counted(g, pad)
        counted(g, racer)
        counted(g, junction_post)
        with g.lvl(1):
            counted(g, pit_items)


def castellated(h, depth, period, block):
    """Kenarlarında dişler olan kare (müze topunun tutucu levhası): her kenarda period aralıkla block enli, depth taşan diş."""
    pts = []
    n = int(round((2 * h) / period))
    corners = [(-h, -h), (h, -h), (h, h), (-h, h)]
    outward = [(0, -1), (1, 0), (0, 1), (-1, 0)]
    L = 2 * h
    off = (L - n * period) / 2
    for e in range(4):
        (x0, z0), (x1, z1) = corners[e], corners[(e + 1) % 4]
        ox, oz = outward[e]
        pts.append((x0, z0))
        for k in range(n):
            a = off + k * period + (period - block) / 2
            b = a + block
            for t, d in ((a, 0), (a, depth), (b, depth), (b, 0)):
                f = t / L
                pts.append((x0 + (x1 - x0) * f + ox * d, z0 + (z1 - z0) * f + oz * d))
    return pts


HOLD = 1.15            # tutucu levhanın yarı genişliği
TEETH = [-1.0 + 0.2 * k for k in range(11)]


JBOX = (-1.03, -1.03)   # levhanın köşesindeki kablo kutusu direği
JFL = 0.11              # direğin flanşının yarı genişliği


def pad(g):
    """Beton yastık ve kenarı dişli tutucu levha tek kabuk: yastığın üstü levhanın çevresinde biter, levhanın duvarları onunla
    köşe paylaşır; levhanın altında yüz yok. Eskiden 3 m'lik beton kutunun üstü levhanın altında da sürüyordu (5,3 m² gizli,
    pişirmede kara) ve kitin levhası dişlerin dibindeki doğrultudaş noktalardan sıfır alanlı üçgenler, kırpılan pahtan sıfır
    boylu kenarlar çıkarıyordu (1.103 bozuk yüz): uzak görünüşün çökertmesi tabanı hedefine indiremeyip bütün yastığı
    yiyordu. Yüzeyler triangle_fill (beauty) ile, köşedeki delikler ve direğin flanşı levhadan."""
    bm = bmesh.new()
    lay = bm.faces.layers.int.new('m')       # 0 beton, 1 boya
    vs = {}

    def V(x, y, z):
        k = (round(x, 6), round(y, 6), round(z, 6))
        v = vs.get(k)
        if v is None:
            v = vs[k] = bm.verts.new((x, y, z))
        return v

    def F(vl, m, want):
        f = bm.faces.new(vl)
        f.normal_update()
        if f.normal.dot(Vector(want)) < 0:
            f.normal_flip()
        f[lay] = m

    def fill(loops, y, m):
        edges = []
        for lp in loops:
            q = [V(p[0], y, p[1]) for p in lp]
            for i in range(len(q)):
                e = bm.edges.get((q[i], q[(i + 1) % len(q)]))
                edges.append(e or bm.edges.new((q[i], q[(i + 1) % len(q)])))
        r = bmesh.ops.triangle_fill(bm, use_beauty=True, use_dissolve=False, edges=edges, normal=(0, 1, 0))
        for f in r['geom']:
            if isinstance(f, bmesh.types.BMFace):
                f.normal_update()
                if f.normal.y < 0:
                    f.normal_flip()
                f[lay] = m

    def wall(lp, y0, y1, m, inward=False):
        A = sum(lp[i][0] * lp[(i + 1) % len(lp)][1] - lp[(i + 1) % len(lp)][0] * lp[i][1] for i in range(len(lp)))
        s = (1 if A > 0 else -1) * (-1 if inward else 1)
        for i in range(len(lp)):
            p, q = lp[i], lp[(i + 1) % len(lp)]
            F([V(p[0], y0, p[1]), V(q[0], y0, q[1]), V(q[0], y1, q[1]), V(p[0], y1, p[1])], m, (s * (q[1] - p[1]), 0, -s * (q[0] - p[0])))

    out = castellated(HOLD, 0.055, 0.20, 0.11)
    holes = [circle(sx * 1.03, sz * 1.03, 0.04, n=12) for sx in (-1, 1) for sz in (-1, 1) if (sx, sz) != (-1, -1)]
    x, z = JBOX
    fl = [(x - JFL, z - JFL), (x + JFL, z - JFL), (x + JFL, z + JFL), (x - JFL, z + JFL)]
    sq = [(-1.5, -1.5), (1.5, -1.5), (1.5, 1.5), (-1.5, 1.5)]
    fill([out] + holes + [fl], G1, 1)                 # levhanın üstü
    wall(out, G0, G1, 1)                              # levhanın kenarı, dişler
    for hl in holes:
        wall(hl, G0, G1, 1, inward=True)              # boş delik: duvarı deliğe bakar, dibi beton
        F([V(p[0], G0, p[1]) for p in hl], 0, UP)
    wall(fl, G1, G1 + 0.02, 1)                        # direğin flanşı levhadan çıkar
    F([V(p[0], G1 + 0.02, p[1]) for p in fl], 1, UP)
    fill([sq, out], G0, 0)                            # yastığın üstü: levhanın çevresinde
    wall(sq, 0.0, G0, 0)
    bm.normal_update()

    def sharp(e):       # dışbükey keskin kenar (iç köşeler ve levhanın betona oturduğu dip pahlanmaz)
        return len(e.link_faces) == 2 and e.calc_face_angle(0) > math.radians(35) and e.is_convex
    ed = [e for e in bm.edges if sharp(e) and max(v.co.y for v in e.verts) > G0 + 1e-4 and max(abs(v.co.x) for v in e.verts) < 1.3
          and max(abs(v.co.z) for v in e.verts) < 1.3]
    bmesh.ops.bevel(bm, geom=ed, offset=0.004, offset_type='OFFSET', segments=1, profile=0.5, affect='EDGES', clamp_overlap=True)
    bm.normal_update()
    ed = [e for e in bm.edges if sharp(e) and all(max(abs(v.co.x), abs(v.co.z)) > 1.49 for v in e.verts)]
    bmesh.ops.bevel(bm, geom=ed, offset=0.015, offset_type='OFFSET', segments=1, profile=0.5, affect='EDGES', clamp_overlap=True)
    ms = [f[lay] for f in bm.faces]
    n0 = len(g.F)
    g.put(bm)
    for k, m in enumerate(ms):
        if m == 0:
            g.fcol[n0 + k], g.fcls[n0 + k] = CONC, CONCRETE
    with g.lvl(2):
        for t in TEETH[::2]:
            for s in (-1, 1):
                for (x, z) in ((s * (HOLD + 0.0275), t), (t, s * (HOLD + 0.0275))):
                    nut(g, (x, G1, z), UP, 0.04)
                    cyl(g, (x, G1 + 0.028, z), 0.011, 0.016, 'y', D, STEEL, n=6)
    g.oil.append(((0.0, G1, 0.0), 0.95))


def racer(g):
    """Sabit yatak: çan biçimli gövde, alt flanş ve 36 cıvata, dış dönüş dişlisi, yuvarlanma yolu bileziği."""
    prof = [(0.86, G1), (0.86, G1 + 0.035), (0.80, G1 + 0.035), (0.792, 0.17), (0.783, 0.23), (0.779, 0.29), (0.79, 0.30), (0.79, RACE)]
    arcs(g, (0, 0, 0), 'y', prof, 0.0, 2 * math.pi, 8, n=9, closed=False)
    gear_ring(g, (0, 0.25, 0), 'y', 0.835, 0.05, 90, 0.02, col=D, cls=STEEL, inner=0.776)
    with g.lvl(1):
        lathe(g, (0, 0, 0), 'y', [(0.79, 0.322), (0.797, 0.327), (0.797, 0.343), (0.79, 0.348)], n=48)
    with g.lvl(2):
        # (çan gövdesinin perçinleri yok: döner çerçevenin ve taban levhasının içinde, hiçbir yerden görünmüyordu)
        nut_ring(g, (0, G1 + 0.035, 0), (0, 1, 0), 0.83, 36, 0.034)


def junction_post(g):
    """Levhanın köşesinde dört köşe, yukarı incelen kablo kutusu direği (müze topu; görevi tahmin: veri kablosu bağlantısı),
    yanından betona inen boru."""
    x, z = JBOX
    b, t, h = 0.075, 0.045, 0.26
    # flanş (22 × 22 × 2 cm) tutucu levhanın kabuğunda (pad)
    hexa(Drop(g, DOWN), [(x - b, G1 + 0.02, z - b), (x + b, G1 + 0.02, z - b), (x + b, G1 + 0.02, z + b), (x - b, G1 + 0.02, z + b),
             (x - t, G1 + h, z - t), (x + t, G1 + h, z - t), (x + t, G1 + h, z + t), (x - t, G1 + h, z + t)])
    boxr(g, x - 0.06, x + 0.06, G1 + h, G1 + h + 0.03, z - 0.06, z + 0.06, bev=0.005)
    with g.lvl(1):
        boxr(Drop(g, DOWN), x - 0.035, x + 0.035, G1 + h + 0.03, G1 + h + 0.045, z - 0.035, z + 0.035, bev=0.003)
        tube_segs(g, [(x - 0.05, G1 + 0.17, z - 0.05), (x - 0.14, G1 + 0.17, z - 0.14), (x - 0.14, G0 - 0.03, z - 0.14)], 0.018,
                  None, PAINT, n=8)
        cyl(g, (x - 0.058, G1 + 0.17, z - 0.058), 0.026, 0.03, (-1, 0, -1), D, STEEL, n=8)
    with g.lvl(2):
        for sx in (-1, 1):
            for sz in (-1, 1):
                nut(g, (x + sx * 0.088, G1 + 0.02, z + sz * 0.088), UP, 0.026)
        for sx in (-1, 1):
            nut(g, (x + sx * 0.045, G1 + h + 0.03, z), UP, 0.016)


def round113(g, p, d, spent=False, n=12):
    """4,5 inç fişek: kovan 114 × 695 mm R, mermi dışarıda ~0,55 m (toplam 1,245 m), mekanik zaman tapası."""
    if spent:
        M, _ = look(p, Vector(p) + Vector(d))
        with g.at(M):
            lathe(g, (0, 0, 0), 'z', [(0.0, 0.004), (0.068, 0.0), (0.068, 0.012), (0.0605, 0.016), (0.0605, 0.68), (0.0585, 0.695),
                                      (0.0545, 0.695), (0.0545, 0.03), (0.0, 0.03)], BRASS_C, BRASS, n=n)
        return
    shell(g, p, d, 113, 0.695, 0.55, col_proj=PROJ, fuze=True, band=True, n=n, case_col=BRASS_C, case_cls=BRASS, fuze_col=FUZE, ogive=0.44)


def tarp_roll(g, c, L, R, flap):
    """Rulo yapılmış kalkan örtüsü (ref 06: çukurun girişinde yerde; refs 07–09: kalkanın üstüne örtülen kanvas): ağırlığıyla
    hafif yassılaşmış rulo, uçları sarmal katlı, üç ip bağ, yere açılmış dış kat ucu."""
    cx, _, cz = c
    k = 0.86
    C = (cx, R * k, cz)
    prof = [(0.0, -L / 2), (R * 0.55, -L / 2 + 0.004), (R * 0.9, -L / 2 + 0.012), (R, -L / 2 + 0.04)]
    for i in range(1, 8):
        t = -L / 2 + 0.04 + (L - 0.08) * i / 8
        prof.append((R * (1.0 + 0.035 * math.sin(i * 2.1)), t))
    prof += [(R, L / 2 - 0.04), (R * 0.9, L / 2 - 0.012), (R * 0.55, L / 2 - 0.004), (0.0, L / 2)]
    lathe(g, C, 'x', prof, CANVAS_C, CANVAS, n=20, M=Sc(1, k, 1), pat=P_WEAVE)
    for dx in (-0.62, 0.0, 0.62):
        torus(g, (cx + dx, R * k, cz), 'x', R * 1.02, 0.008, ROPE_C, ROPE, n=20, m=5, M=Sc(1, k, 1))
    box(Drop(g, DOWN), (cx, 0.003, cz + R * 0.9 + flap / 2), (L - 0.12, 0.006, flap), CANVAS_C, CANVAS, pat=P_WEAVE)


def crate1(g, c, s, ry=0.0):
    """Kitin mermi sandığı (crate) ile aynı, yalnız gizli yüzler yok: uç yüzlerdeki 6 mm'lik çelik kuşakların sandığa yapışan
    yüzü (orta görünüşte kara çizgi oluyordu), gövdenin ve kapağın yere/gövdeye oturan alt yüzü."""
    sx, sy, sz = s
    with g.at(Tr(*c) @ Ry(ry)):
        box(Drop(g, DOWN), (0, sy / 2, 0), (sx, sy, sz), WOOD_C, WOOD, bev=0.006, pat=P_PLANK)
        box(Drop(g, DOWN), (0, sy + 0.008, 0), (sx + 0.012, 0.016, sz + 0.012), WOOD_C, WOOD, bev=0.004, pat=P_PLANK)
        with g.lvl(1):
            for x in (-1, 1):
                for z in (-1, 1):
                    box(g, (x * (sx / 2 - 0.01), sy / 2, z * (sz / 2 - 0.01)), (0.028, sy * 0.98, 0.028), STEEL_C, STEEL, bev=0.003)
            for z in (-1, 1):
                for y in (sy * 0.25, sy * 0.78):
                    box(Drop(g, (0, 0, -z)), (0, y, z * (sz / 2 + 0.003)), (sx * 1.0, 0.03, 0.006), STEEL_C, STEEL)
            for x in (-1, 1):
                tube(g, [(x * (sx / 2 + 0.005), sy * 0.6, -sz * 0.18), (x * (sx / 2 + 0.03), sy * 0.52, -sz * 0.1), (x * (sx / 2 + 0.03), sy * 0.52, sz * 0.1),
                         (x * (sx / 2 + 0.005), sy * 0.6, sz * 0.18)], 0.008, ROPE_C, ROPE, n=6, lvl=2)


def pit_items(g):
    """Çukur tabanı: sol arkada sıra hâlinde dik duran hazır fişekler (ref 07: önde uzun bir sıra), boş kovanlar, sağ arkada
    sandıklar, rulo örtü, teneke."""
    for k in range(10):
        x = 1.55 + 0.155 * k + rnd.uniform(-0.01, 0.01)
        z = -1.86 - 0.045 * k + rnd.uniform(-0.01, 0.01)
        round113(g, (x, 0.0, z), (rnd.uniform(-0.012, 0.012), 1.0, rnd.uniform(-0.012, 0.012)))
    for (x, z, a) in ((0.55, -2.20, 0.4), (0.15, -2.55, 2.1), (-0.40, -2.30, -0.7), (1.10, -2.70, 1.2), (0.85, -2.42, 2.7),
                      (-0.05, -2.02, 1.0)):
        round113(g, (x, 0.068, z), (math.sin(a), 0, math.cos(a)), spent=True)
    crate1(g, (-2.25, 0.0, -1.05), (0.42, 0.30, 0.95), ry=-0.35)
    crate1(g, (-2.28, 0.316, -1.02), (0.42, 0.30, 0.95), ry=-0.30)
    tarp_roll(g, (-1.75, 0.0, -2.55), 1.9, 0.17, 0.12)
    lathe(g, (-1.80, 0, -1.95), 'y', [(0.085, 0.0), (0.085, 0.29), (0.08, 0.3), (0.06, 0.3), (0.06, 0.31), (0.0, 0.31)],
          0x4F5A3A, PAINT, n=16)


# ================================================================ dönen kısım
def yaw(g):
    with g.part('yaw'):
        counted(g, body)
        for s in (-1, 1):
            counted(g, bracket, s)
        counted(g, low_frame)
        counted(g, deck)
        counted(g, shield)
        counted(g, shield_rivets)
        counted(g, elev_station)
        counted(g, trav_station)
        counted(g, fuze_setter)
        counted(g, rear_step)
        counted(g, locker)


def body(g):
    """Gövde: döner taban levhası (yatağın üstünde, arka köşeleri çerçeveye oturur), önde perçinli yarım tambur ve kapağı, ön
    kutunun arka duvarı, ortada kayar halka kutusu (veri kabloları)."""
    zc = math.sqrt(0.79 ** 2 - BX1 ** 2)
    a = math.degrees(math.atan2(zc, BX1))
    fl = [(-BX1, BREAR), (BX1, BREAR), (BX1, -zc)] + arc(0, 0, 0.79, -a, 180 + a, 40)[1:-1] + [(-BX1, -zc)]
    plate(Drop(g, DOWN), fl, [], RACE + 0.002, FLOOR, 'xz', bev=0.004)
    a0 = -math.pi + math.acos(BX1 / BR)
    a1 = -math.acos(BX1 / BR)
    # tamburun yalnız dış yüzü: içi taban, kapak, yanaklar ve ön kutunun duvarıyla kapalı; 15 mm'lik kabuğun iç ve üst yüzü
    # pişirmede kara kalıyor, orta görünüşün çökertmesinde dışa taşabiliyordu
    arcs(g, (0, 0, 0), 'y', [(BR, FLOOR), (BR, BTOP - 0.012)], a0, a1, 4, n=10, closed=False)
    with g.lvl(1):
        # üst kenar bandı, orta bant, taban köşebendi: açık kesit, tambura, kapağa ve tabana yapışan yüzler yok (gizli yüz
        # pişirmede kara kalıyor, orta görünüşte açığa çıkıyordu)
        arcs(g, (0, 0, 0), 'y', [(BR, BTOP - 0.06), (BR + 0.01, BTOP - 0.06), (BR + 0.01, BTOP - 0.012)], a0, a1, 4, n=10, closed=False)
        arcs(g, (0, 0, 0), 'y', [(BR, 0.94), (BR + 0.008, 0.94), (BR + 0.008, 1.00), (BR, 1.00)], a0, a1, 4, n=10, closed=False)
        arcs(g, (0, 0, 0), 'y', [(BR + 0.03, FLOOR), (BR + 0.03, FLOOR + 0.01), (BR + 0.008, FLOOR + 0.01), (BR + 0.008, FLOOR + 0.05),
                                  (BR, FLOOR + 0.05)], a0, a1, 4, n=10, closed=False)
        # dikey kayış bantları
        for deg in (35, 65, 115, 145):
            t = math.radians(deg)
            box(Drop(g, (-math.cos(t), 0, -math.sin(t))), (BR * 1.006 * math.cos(t), (FLOOR + BTOP) / 2, BR * 1.006 * math.sin(t)),
                (0.07, BTOP - FLOOR - 0.07, 0.008), M=Ry(math.pi / 2 - t))
    with g.lvl(2):
        # perçinler yalnız güvertenin üstünde (altı güverteyle örtülü: 1,5 cm'lik aralıktan görünmez) ve yanlarda: tamburun önü
        # (50°–130°) kalkanın ön yüzüyle oluğun arkasında kalır, hiçbir yerden görünmez
        for deg in (35, 145):
            t = math.radians(deg)
            nrm = (math.cos(t), 0, math.sin(t))
            for dx in (-0.022, 0.022):
                ox, oz = -math.sin(t) * dx, math.cos(t) * dx
                rv_run(g, (BR * 1.011 * math.cos(t) + ox, DECK + 0.03, BR * 1.011 * math.sin(t) + oz),
                       (BR * 1.011 * math.cos(t) + ox, BTOP - 0.08, BR * 1.011 * math.sin(t) + oz), nrm, 0.07)
        for deg in [d for d in range(27, 155, 7) if not 50 < d < 130]:
            t = math.radians(deg)
            nrm = (math.cos(t), 0, math.sin(t))
            for y in (0.955, 0.985, BTOP - 0.035):
                rv(g, ((BR + 0.009) * math.cos(t), y, (BR + 0.009) * math.sin(t)), nrm)
    # kapak (tamburun ve bantın üstüne oturur) ve ön kutunun arka duvarı
    zl = math.sqrt(0.772 ** 2 - BX1 ** 2)
    al = math.degrees(math.atan2(zl, BX1))
    lid = [(-BX0, FB_Z), (BX0, FB_Z), (BX0, DZ), (BX1, DZ)] + arc(0, 0, 0.772, al, 180 - al, 28) + [(-BX1, DZ), (-BX0, DZ)]
    plate(Drop(g, DOWN), lid, [], BTOP - 0.012, BTOP, 'xz', bev=0.003)
    plate(Split(g), [(-BX0, FLOOR), (BX0, FLOOR), (BX0, BTOP - 0.012), (-BX0, BTOP - 0.012)], [], FB_Z - 0.012, FB_Z, 'xy')
    with g.lvl(1):
        lbar(g, (-BX0, BTOP - 0.012, FB_Z - 0.012), (BX0, BTOP - 0.012, FB_Z - 0.012), (0, -1, 0), (0, 0, -1), 0.05, 0.007)
        for x in (-0.36, 0.0, 0.36):
            boxr(Drop(g, (0, 0, 1), DOWN), x - 0.03, x + 0.03, FLOOR, BTOP - 0.07, FB_Z - 0.019, FB_Z - 0.012)
    with g.lvl(2):
        rv_run(g, (-0.58, BTOP, FB_Z + 0.025), (0.58, BTOP, FB_Z + 0.025), UP, 0.10)
        for deg in range(28, 153, 8):
            t = math.radians(deg)
            rv(g, (0.752 * math.cos(t), BTOP, 0.752 * math.sin(t)), UP)
        for x in (-0.36, 0.0, 0.36):
            rv_run(g, (x, FLOOR + 0.08, FB_Z - 0.02), (x, BTOP - 0.10, FB_Z - 0.02), (0, 0, -1), 0.09)
    # muayene kapağı (sağ önde, güvertenin altında: döner çerçeveyle kalkanın alt kenarı arasındaki açıklıktan görünür)
    t = math.radians(118)
    nrm = Vector((math.cos(t), 0, math.sin(t)))
    c = nrm * (BR + 0.006)
    with g.at(basis((c.x, 0.69, c.z), tuple(nrm), UP)):
        box(Drop(g, (0, 0, -1)), (0, 0, 0), (0.30, 0.34, 0.012), bev=0.004)
        with g.lvl(1):
            for y in (0.10, -0.10):
                hinge(g, (-0.165, y, 0.006), (0, 1, 0), 0.011, 0.07, knuckles=3)
            lever(g, (0.11, 0.0, 0.008), (0.11, -0.07, 0.02), 0.006, knob=0.011, col=None, cls=PAINT)
        with g.lvl(2):
            for sx in (-1, 1):
                for sy in (-1, 1):
                    rv(g, (sx * 0.13, sy * 0.15, 0.006), (0, 0, 1))
    # kayar halka kutusu ve kablo rakorları
    lathe(g, (0, 0, 0), 'y', [(0.0, FLOOR), (0.16, FLOOR), (0.16, 0.56), (0.13, 0.60), (0.06, 0.62), (0.0, 0.62)], n=20)
    with g.lvl(1):
        lathe(g, (0, 0, 0), 'y', [(0.16, 0.50), (0.168, 0.505), (0.168, 0.525), (0.16, 0.53)], n=20)
        for a in (60, 120, 300):
            t = math.radians(a)
            cyl(g, (0.17 * math.cos(t), 0.46, 0.17 * math.sin(t)), 0.022, 0.04, (math.cos(t), 0, math.sin(t)), D, STEEL, n=8)
    with g.lvl(2):
        nut_ring(g, (0, 0.56, 0), (0, 1, 0), 0.145, 8, 0.02)
    g.oil.append(((0.0, FLOOR, -0.3), 0.5))


def bracket_outline(s):
    """Yanak dış çizgisi (z, y): arka kenar dik, üstte muylu yatağı; solda (s > 0) pinyon mili için ön çıkıntı (müze)."""
    pts = [(BREAR, FLOOR), (DZ, FLOOR), (DZ, BTOP)]
    if s > 0:
        pts += [(0.58, 1.20), (0.66, 1.28), (0.66, 1.58), (0.58, 1.645), (0.22, 1.72)]
    else:
        pts += [(0.02, 1.28), (-0.20, 1.56)]
    pts += [(TZ + RB * math.cos(math.radians(a)), TY + RB * math.sin(math.radians(a))) for a in range(30, 181, 15)]
    return pts


def bracket(g, s):
    """Kutu yanak, dış yüzde kenar bantları ve perçin sütunları, güverte üstünde yatay bant, muylu yatağı (dış göbek, ayrık
    kapak ve cıvataları, ortada delik), içte yatak göbeği; künye, gres nipeli."""
    out = bracket_outline(s)
    xa, xb = sorted((s * BX0, s * BX1))
    prism(g, out, xa, xb, 'zy', bev=0.006)
    xo = s * (BX1 + 0.004)
    lo, hi = sorted((s * BX1, xo))
    with g.lvl(1):
        bg = Drop(g, (-s, 0, 0))   # bantların yanağa yapışan yüzü yok
        boxr(bg, lo, hi, FLOOR + 0.01, TY - 0.05, BREAR + 0.002, BREAR + 0.055)
        boxr(bg, lo, hi, FLOOR + 0.01, BTOP, DZ - 0.055, DZ - 0.002)
        boxr(bg, lo, hi, DECK + 0.10, DECK + 0.16, BREAR + 0.055, DZ - 0.055)
        lbar(g, (s * BX1, FLOOR, BREAR + 0.01), (s * BX1, FLOOR, DZ - 0.01), (s, 0, 0), (0, 1, 0), 0.06, 0.008)
        lbar(g, (s * BX0, FLOOR, BREAR + 0.01), (s * BX0, FLOOR, 0.0), (-s, 0, 0), (0, 1, 0), 0.06, 0.008)
    nrm = (s, 0, 0)
    with g.lvl(2):
        xr = s * (BX1 + 0.005)   # bantların yüzünde (4 mm'lik bant; 2 mm havada duruyordu)
        rv_run(g, (xr, DECK + 0.03, BREAR + 0.028), (xr, TY - 0.14, BREAR + 0.028), nrm, 0.085)
        rv_run(g, (xr, DECK + 0.03, DZ - 0.028), (xr, BTOP - 0.03, DZ - 0.028), nrm, 0.085)
        rv_run(g, (xr, DECK + 0.13, BREAR + 0.09), (xr, DECK + 0.13, DZ - 0.09), nrm, 0.09)
        for z in (-0.40, -0.12, 0.14):
            ytop = min(top_y(out, z) - 0.06, 1.66 if z < -0.30 else 9.0)
            rv_run(g, (s * (BX1 + 0.001), DECK + 0.22, z), (s * (BX1 + 0.001), ytop, z), nrm, 0.09)
    # muylu yatağı
    cyl(g, (s * (BX1 + 0.03), TY, TZ), 0.19, 0.06, 'x', n=28, bev=0.006)
    cyl(g, (s * (BX1 + 0.08), TY, TZ), 0.145, 0.04, 'x', n=24, bev=0.006)
    cyl(g, (s * (BX0 - 0.015), TY, TZ), 0.16, 0.03, 'x', n=24, bev=0.004)
    with g.lvl(1):
        cyl(g, (s * (BX1 + 0.101), TY, TZ), 0.05, 0.004, 'x', BLACK_C, BLACK, n=16)
        lo2, hi2 = sorted((s * BX1, s * (BX1 + 0.07)))
        boxr(Drop(g, (-s, 0, 0)), lo2, hi2, TY - 0.008, TY + 0.008, TZ - 0.20, TZ + 0.20)
    with g.lvl(2):
        for k in range(6):
            a = 2 * math.pi * (k + 0.5) / 6
            hexnut(g, (s * (BX1 + 0.10), TY + 0.112 * math.sin(a), TZ + 0.112 * math.cos(a)), nrm, 0.032)
        for (dz, dy) in ((0.17, 0.10), (-0.17, 0.10), (0.17, -0.10), (-0.17, -0.10)):
            hexnut(g, (s * (BX1 + 0.06), TY + dy, TZ + dz), nrm, 0.028)
        grease(g, (s * (BX1 + 0.06), TY + 0.16, TZ - 0.06), nrm)
    tag1(g, (s * (BX1 + 0.001), 1.40, -0.30), nrm, UP, 0.12, 0.07)
    g.oil.append(((s * BX1, TY, TZ), 0.2))


def octagon(ap):
    """Kenarları eksenlere bakan düzgün sekizgen (x, z), iç teğet yarıçapı ap."""
    R = ap / math.cos(math.pi / 8)
    return [(R * math.cos(math.pi / 8 + k * math.pi / 4), R * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)]


FR_AP = (0.90, 1.02)   # döner çerçevenin iç ve dış teğet yarıçapı (iç: sabit yatağı ve dişlisini temizler)
FR_Y = (0.13, 0.38)
POSTS = [(0.96, 0.0), (-0.96, 0.0), (0.80, 0.558), (-0.80, 0.558), (0.80, -0.558), (-0.80, -0.558)]


def low_frame(g):
    """Yerde sekizgen döner çerçeve (ref 04: kalkanın altında alçak kiriş çerçeve): kutu kiriş, üst ve alt başlık bantları,
    çaprazlarda makara kutuları (levhada yuvarlanır), gövdeye kollar, güverteyi taşıyan dikmeler."""
    plate(g, octagon(FR_AP[1]), [octagon(FR_AP[0])], FR_Y[0], FR_Y[1], 'xz', bev=0.006)
    with g.lvl(1):
        for k in range(8):
            ang = k * math.pi / 4
            w = 2 * FR_AP[1] * math.tan(math.pi / 8) - 0.04
            for y in (FR_Y[1] - 0.012, FR_Y[0] + 0.012):
                radial_box(Drop(g, (-math.cos(ang), 0, -math.sin(ang))), FR_AP[1] - 0.002, FR_AP[1] + 0.008, ang, y - 0.012, y + 0.012, w)
    # gövdeye kollar (yan ve ön çaprazlar; arkada taban levhası çerçeveye oturur)
    for deg in (0, 45, 135, 180):
        radial_box(g, 0.785, 0.97, math.radians(deg), RACE + 0.002, FLOOR, 0.11, bev=0.004)
    # makara kutuları: çaprazlarda, çerçevenin dışında; makara altta levhaya değer
    for deg in (45, 135, 225, 315):
        t = math.radians(deg)
        radial_box(g, FR_AP[1] - 0.01, 1.10, t, 0.165, 0.34, 0.20, bev=0.008)
        c = Vector((1.06 * math.cos(t), 0.155, 1.06 * math.sin(t)))
        ax = Vector((-math.sin(t), 0, math.cos(t)))
        lathe(g, tuple(c), tuple(ax), [(0.0, -0.022), (0.038, -0.022), (0.045, -0.015), (0.045, 0.015), (0.038, 0.022), (0.0, 0.022)],
              STEEL_C, STEEL, n=16)
        with g.lvl(2):
            for sd in (-1, 1):
                q = c + ax * (sd * 0.101) + Vector((0, 0.03, 0))
                hexnut(g, tuple(q), tuple(ax * sd), 0.03, washer=False)
            grease(g, (1.10 * math.cos(t), 0.30, 1.10 * math.sin(t)), (math.cos(t), 0, math.sin(t)))
    # güverteyi taşıyan dikmeler
    for (x, z) in POSTS:
        boxr(g, x - 0.035, x + 0.035, FR_Y[1], DECK - 0.072, z - 0.035, z + 0.035, bev=0.004)
        with g.lvl(1):
            boxr(Drop(g, DOWN), x - 0.06, x + 0.06, FR_Y[1], FR_Y[1] + 0.012, z - 0.06, z + 0.06)
    with g.lvl(2):
        for (x, z) in POSTS:
            for sx in (-1, 1):
                nut(g, (x + sx * 0.048, FR_Y[1] + 0.012, z + sx * 0.048), UP, 0.016)
    g.oil.append(((0.0, G1, 0.0), 1.2))


def deck_poly():
    zc = math.sqrt(0.775 ** 2 - 0.715 ** 2)
    t0 = math.degrees(math.atan2(zc, 0.715))
    pts = [(-(SX - T), SZ0), (-0.715, SZ0), (-0.715, zc)]
    pts += arc(0, 0, 0.775, 180 - t0, t0, 24)[1:-1]
    pts += [(0.715, zc), (0.715, SZ0), (SX - T, SZ0), (SX - T, SZ1 - T), (-(SX - T), SZ1 - T)]
    return pts


DECK_POLY = deck_poly()


def deck(g):
    """Güverte: baklava sac, kalın kenar (yalnız yan yüzler), altında kirişler; arkada kama ve karşı ağırlık için oyuk."""
    plate(Drop(g, DOWN, UP), DECK_POLY, [], DECK - 0.06, DECK - 0.012, 'xz')
    plate(Split(g), DECK_POLY, [], DECK - 0.012, DECK, 'xz', pat=P_TREAD)
    yb = (DECK - 0.072, DECK - 0.012)
    for s in (-1, 1):
        for x in (0.96, 1.25):
            boxr(g, s * x - 0.03, s * x + 0.03, yb[0], yb[1], SZ0 + 0.02, SZ1 - 0.03)
        for z in (-0.558, 0.0, 0.558):
            x0 = 0.72 if z < 0.3 else 0.56
            x0 = 0.78 if abs(z) < 0.01 else x0
            lo, hi = sorted((s * x0, s * (SX - 0.03)))
            boxr(g, lo, hi, yb[0], yb[1], z - 0.03, z + 0.03)
    boxr(g, -(SX - 0.03), SX - 0.03, yb[0], yb[1], 0.785, 0.835)
    with g.lvl(2):
        for s in (-1, 1):
            for x in (0.96, 1.25):
                rv_run(g, (s * x, DECK, SZ0 + 0.06), (s * x, DECK, SZ1 - 0.06), UP, 0.15, 0.007)
            for z in (-0.558, 0.0, 0.558):
                rv_run(g, (s * 0.84, DECK, z), (s * 1.30, DECK, z), UP, 0.15, 0.007)
        rv_run(g, (-1.30, DECK, 0.81), (1.30, DECK, 0.81), UP, 0.15, 0.007)
    g.oil.append(((0.9, DECK, -0.3), 0.25))
    g.oil.append(((-0.9, DECK, -0.2), 0.25))


# ---------------------------------------------------------------- kalkan
SIDE = [(SZ0, SY0), (SZ1, SY0), (SZ1, SF), (SZ1 + (SW - SF) * (SGZ - SZ1) / (SY1 - SF), SW), (SZ0, SW)]
GLZ_W = SZ1 + (SW - SF) * (SGZ - SZ1) / (SY1 - SF)    # alın ile yan duvarın üst köşesi (z)
GL_LEN = math.hypot(SY1 - SF, SGZ - SZ1)
GL_V = (0.0, (SY1 - SF) / GL_LEN, (SGZ - SZ1) / GL_LEN)
GL_M = frame3((0, SF, SZ1), (1, 0, 0), GL_V)
GL_W = (SW - SF) / (SY1 - SF) * GL_LEN                   # alında pah başının uzaklığı
CH_LEN = math.hypot(SX - SR, SY1 - SW)
# Arka çerçeve: yan bölmeler (|x| BAY0..BAY1, üstü yarım daire), orta açıklık (|x| < MID, köşeleri MID_R yarıçaplı, üstü MID_TOP)
BAY0, BAY1, BAY_Y = 0.74, 1.23, 2.00
MID, MID_R, MID_TOP = 0.63, 0.40, 2.80


def ch_M(s):
    """Pah levhasının çerçevesi: x yan duvarın üst kenarından tavana, y boyuna (z ya da -z), z dışa."""
    return frame3((s * SX, SW, SZ0), (s * (SR - SX), SY1 - SW, 0), (0, 0, s))


def ch_pt(s, u, z):
    """Pah levhasında yan duvardan u uzaklıkta (eğik), z'deki nokta."""
    d = Vector((s * (SR - SX), SY1 - SW, 0)) / CH_LEN
    return Vector((s * SX, SW, z)) + d * u


def rear_poly():
    br = (BAY1 - BAY0) / 2
    pts = [(SX, SY0), (SX, SW), (SR, SY1), (-SR, SY1), (-SX, SW), (-SX, SY0)]
    pts += [(-BAY1, SY0)] + arc(-(BAY0 + br), BAY_Y, br, 180, 0, 10) + [(-BAY0, SY0)]
    pts += [(-MID, SY0)] + arc(-MID + MID_R, MID_TOP - MID_R, MID_R, 180, 90, 8) + arc(MID - MID_R, MID_TOP - MID_R, MID_R, 90, 0, 8)
    pts += [(MID, SY0), (BAY0, SY0)] + arc(BAY0 + br, BAY_Y, br, 180, 0, 10) + [(BAY1, SY0)]
    return pts


SEAM_Z = (-0.08, 0.0)   # yan duvarın dikiş kayışı (ref 04)


def side_wall(g, s):
    """Yan duvar: iki levha ve aralarında dikiş kayışı. Kayış duvarın üstüne ayrı kutu olarak konunca altındaki duvar yüzü
    pişirmede kara kalıyor, orta görünüşün çökertmesi 4 mm'lik kayışı duvara yatırınca o kara yüz şerit olarak çıkıyordu
    (lod_ao). Burada kayışın kesiti duvarın kalınlığını da içerir; levhaların dikişe bakan uç yüzleri ve kayışın içte kalan
    uç yüzleri yok: hiçbir yüz başka bir yüzün altında kalmaz."""
    z0, z1 = SEAM_Z
    plate(Drop(Split(g), (0, 0, 1)), [(SZ0, SY0), (z0, SY0), (z0, SW), (SZ0, SW)], [], s * (SX - T), s * SX, 'zy')
    plate(Drop(Split(g), (0, 0, -1)), [(z1, SY0), (SZ1, SY0), (SZ1, SF), (GLZ_W, SW), (z1, SW)], [], s * (SX - T), s * SX, 'zy')
    P = 0.004
    sec = [(-T, SY0), (0.0, SY0), (0.0, SY0 + 0.02), (P, SY0 + 0.02), (P, SW - 0.02), (0.0, SW - 0.02), (0.0, SW), (-T, SW)]
    bm = bmesh.new()
    A = [bm.verts.new((s * (SX + u), y, z0)) for u, y in sec]
    B = [bm.verts.new((s * (SX + u), y, z1)) for u, y in sec]
    for i in range(len(sec)):
        j = (i + 1) % len(sec)
        bm.faces.new((A[i], A[j], B[j], B[i]))
    for E in (A, B):
        bm.faces.new((E[2], E[3], E[4], E[5]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    Split(g).put(bm, None, PAINT)


def shield(g):
    """Arkası açık perçinli kalkan: yan duvarlar, ön yüz, alın, pahlar, tavan, üç bölmeli arka çerçeve, başlık kutusu, iç
    köşebentler, yarık kenarı dudakları, güverteye köşe ayakları, kaldırma kulakları, arka bölmelerde tutamaklar."""
    sg = Split(g)
    for s in (-1, 1):
        side_wall(g, s)
        xa, xb = sorted((s * SLOT, s * SX))
        plate(sg, [(xa, SY0), (xb, SY0), (xb, SF), (xa, SF)], [], SZ1 - T, SZ1, 'xy')
        if s > 0:
            pts = [(SLOT, 0.0), (SX, 0.0), (SX, GL_W), (SR, GL_LEN), (SLOT, GL_LEN)]
        else:
            pts = [(-SX, 0.0), (-SLOT, 0.0), (-SLOT, GL_LEN), (-SR, GL_LEN), (-SX, GL_W)]
        plate(sg, pts, [], -T, 0.0, 'xy', M=GL_M)
        f0 = GLZ_W - SZ0
        f1 = SGZ - SZ0
        plate(sg, [(0.0, 0.0), (0.0, s * f0), (CH_LEN, s * f1), (CH_LEN, 0.0)], [], -T, 0.0, 'xy', M=ch_M(s))
    # yarığın altındaki oluk: dip levhası, yan yanaklar, üstte eşik
    plate(sg, [(-SLOT, DECK), (SLOT, DECK), (SLOT, SLOT_Y), (-SLOT, SLOT_Y)], [], INSET - T, INSET, 'xy')
    for s in (-1, 1):
        lo, hi = sorted((s * SLOT, s * (SLOT + T)))
        plate(sg, [(INSET - T, DECK), (SZ1, DECK), (SZ1, SLOT_Y), (INSET - T, SLOT_Y)], [], lo, hi, 'zy')
    plate(sg, [(-SLOT - T, INSET - T), (SLOT + T, INSET - T), (SLOT + T, SZ1), (-SLOT - T, SZ1)], [], SLOT_Y - T, SLOT_Y, 'xz')
    # tavan (yarıkla U biçimli)
    roof = [(-SR, SZ0), (SR, SZ0), (SR, SGZ), (SLOT, SGZ), (SLOT, SLOT_Z), (-SLOT, SLOT_Z), (-SLOT, SGZ), (-SR, SGZ)]
    plate(sg, roof, [], SY1 - T, SY1, 'xz')
    # arka çerçeve
    plate(sg, rear_poly(), [], SZ0, SZ0 + T, 'xy')
    # başlık kutusu (tavanın altında arkada ortada, çerçevenin gerisine taşar; refs 05, 07)
    boxr(g, -0.22, 0.22, 2.63, SY1 - T, -0.93, -0.80, bev=0.008)
    with g.lvl(1):
        boxr(Drop(g, UP), -0.20, 0.20, 2.62, 2.63, -0.915, -0.815)
        _shield_frame(g)
    with g.lvl(2):
        for x in (-0.16, 0.0, 0.16):
            rv(g, (x, 2.78, -0.931), (0, 0, -1))
    # kaldırma kulakları (tavanın arka kenarında)
    for s in (-1, 1):
        lug = [(-0.06, SY1), (0.06, SY1), (0.06, SY1 + 0.04)] + arc(0.0, SY1 + 0.045, 0.06, 0, 180, 8)[1:] + [(-0.06, SY1 + 0.04)]
        lug = [(SZ0 + 0.10 + a, b) for a, b in lug]
        with g.lvl(1):
            plate(g, lug, [circle(SZ0 + 0.10, SY1 + 0.05, 0.022, n=10)], s * 0.40 - 0.01, s * 0.40 + 0.01, 'zy', bev=0.002)
            boxr(Drop(g, DOWN), s * 0.40 - 0.05, s * 0.40 + 0.05, SY1, SY1 + 0.008, SZ0 + 0.02, SZ0 + 0.18)


def _shield_frame(g):
    """Kalkanın iç köşebentleri, yarık dudakları, köşe ayakları, arka bölme tutamakları (düzey 1; dikiş kayışı side_wall'da)."""
    for s in (-1, 1):
        xi = s * (SX - T)
        lbar(g, (xi, SY0, SZ1 - T), (xi, SF, SZ1 - T), (-s, 0, 0), (0, 0, -1))
        lbar(g, (xi, DECK, SZ0 + T), (xi, DECK, SZ1 - T), (-s, 0, 0), (0, 1, 0))
        lbar(g, (xi, DECK, SZ0 + T), (xi, SW, SZ0 + T), (-s, 0, 0), (0, 0, 1))
        lbar(g, (xi, SW, SZ0 + T), (xi, SW, GLZ_W - 0.01), (0, -1, 0), (-s, 0, 0))
        xa, xb = sorted((s * (SLOT + T), s * (SX - T)))
        lbar(g, (xa, SF, SZ1 - T), (xb, SF, SZ1 - T), (0, -1, 0), (0, 0, -1))
        lbar(g, (xa, DECK, SZ1 - T), (xb, DECK, SZ1 - T), (0, 0, -1), (0, 1, 0))
        # yan duvarın iç dikmesi (dışta perçin sütunu; güverte köşebendinin üstünden üst köşebende)
        lbar(g, (xi, DECK + 0.05, STIFF_Z - 0.025), (xi, SW - 0.05, STIFF_Z - 0.025), (0, 0, 1), (-s, 0, 0), 0.05, 0.006)
        lbar(g, (s * (SR - 0.005), SY1 - T, SZ0 + T), (s * (SR - 0.005), SY1 - T, SGZ - 0.01), (0, -1, 0), (-s, 0, 0))
        # yarık dudakları: ön yüzde, alında, tavanda (içte)
        xs = s * (SLOT + T)
        lbar(g, (xs, SLOT_Y, SZ1 - T), (xs, SF, SZ1 - T), (s, 0, 0), (0, 0, -1), 0.045)
        n_in = -(GL_M.to_3x3() @ Vector((0, 0, 1)))
        lbar(g, GL_M @ Vector((xs, 0.0, -T)), GL_M @ Vector((xs, GL_LEN, -T)), (s, 0, 0), n_in, 0.045)
        lbar(g, (xs, SY1 - T, SLOT_Z), (xs, SY1 - T, SGZ), (s, 0, 0), (0, -1, 0), 0.045)
        # arka çerçevenin direkleri (içte, kenarlarda)
        for x in (s * MID, s * BAY0):
            lbar(g, (x, DECK, SZ0 + T), (x, (MID_TOP - MID_R) if abs(x) < 0.7 else BAY_Y, SZ0 + T), (s if abs(x) > 0.7 else -s, 0, 0),
                 (0, 0, 1), 0.04, 0.006)
        # güverteye köşe ayakları (iç yüzde üçgen levhalar)
        for z in (-0.55, 0.0, 0.55):
            plate(g, [(s * (SX - T), DECK), (s * (SX - T), DECK + 0.26), (s * (SX - T - 0.16), DECK)], [], z - 0.004, z + 0.004, 'xy')
        # arka bölmelerde tutamaklar
        tube_segs(g, [(s * 1.27, 1.05, SZ0 + T), (s * 1.20, 1.05, SZ0 + 0.06), (s * 1.20, 1.75, SZ0 + 0.06), (s * 1.27, 1.75, SZ0 + T)],
                  0.014, None, PAINT, n=6)
    lbar(g, (-SR + 0.02, SY1 - T, SZ0 + T), (SR - 0.02, SY1 - T, SZ0 + T), (0, -1, 0), (0, 0, 1))
    lbar(g, (-SLOT, SY1 - T, SLOT_Z), (SLOT, SY1 - T, SLOT_Z), (0, 0, -1), (0, -1, 0), 0.045)


SH_P, SH_SPARSE, SH_EDGE, SH_SLOT = 0.13, 0.18, 0.12, 0.10   # perçin aralıkları (ref 04, yan duvar; sıra başına)
STIFF_Z = -0.41        # yan duvarın içteki dikmesi (ref 04: arka kenarla dikiş arasında tam boy perçin sütunu)


def shield_rivets(g):
    """Kalkanın dış yüzündeki perçin sıraları (düzey 2). Aralıklar ref 04'ün yan duvarından: arka kenar, dikme ve dikiş kayışı
    sıraları ~0,18 m, ön kenar ~0,12 m, alt kenar zikzak çift sıra ~0,13 m; öbür yüzler 0,13 m, yarık kenarları 0,10 m."""
    with g.lvl(2):
        nG = tuple(GL_M.to_3x3() @ Vector((0, 0, 1)))

        def gp(u, v):
            return GL_M @ Vector((u, v, 0.001))

        for s in (-1, 1):
            nx = (s, 0, 0)
            xs = s * (SX + 0.001)
            # yan duvar: ön kenar, arka kenar, alt kenar (zikzak, dikiş kayışında kesik), üst kenar, eğik ön kenar, dikiş kayışı,
            # iç dikme
            rv_run(g, (xs, SY0 + 0.05, SZ1 - 0.027), (xs, SF - 0.03, SZ1 - 0.027), nx, SH_EDGE)
            rv_run(g, (xs, SY0 + 0.05, SZ0 + 0.03), (xs, SW - 0.04, SZ0 + 0.03), nx, SH_SPARSE)
            for (z0, z1) in ((SZ0 + 0.07, -0.11), (0.03, SZ1 - 0.07)):
                rv_zig(g, (xs, SY0 + 0.028, z0), (xs, SY0 + 0.028, z1), nx, (0, 1, 0), SH_P, 0.05)
            for (z0, z1) in ((SZ0 + 0.08, -0.11), (0.03, GLZ_W - 0.06)):
                rv_run(g, (xs, SW - 0.03, z0), (xs, SW - 0.03, z1), nx, SH_P)
            rv_run(g, (xs, SF + 0.03, SZ1 - 0.04), (xs, SW - 0.05, GLZ_W - 0.03), nx, SH_P)
            rv_zig(g, (s * (SX + 0.005), SY0 + 0.10, -0.06), (s * (SX + 0.005), SW - 0.08, -0.06), nx, (0, 0, 1), SH_SPARSE, 0.04)
            rv_run(g, (xs, SY0 + 0.13, STIFF_Z), (xs, SW - 0.08, STIFF_Z), nx, SH_SPARSE)
            # ön yüz
            nz = (0, 0, 1)
            zf = SZ1 + 0.001
            rv_run(g, (s * (SX - 0.03), SY0 + 0.10, zf), (s * (SX - 0.03), SF - 0.03, zf), nz, SH_P)
            rv_run(g, (s * (SLOT + 0.04), SF - 0.03, zf), (s * (SX - 0.07), SF - 0.03, zf), nz, SH_P)
            rv_run(g, (s * (SLOT + 0.03), SLOT_Y + 0.03, zf), (s * (SLOT + 0.03), SF - 0.06, zf), nz, SH_SLOT)
            rv_zig(g, (s * (SLOT + 0.04), SY0 + 0.028, zf), (s * (SX - 0.06), SY0 + 0.028, zf), nz, (0, 1, 0), SH_P, 0.05)
            # alın
            rv_run(g, gp(s * (SLOT + 0.04), 0.03), gp(s * (SX - 0.04), 0.03), nG, SH_P)
            rv_run(g, gp(s * (SLOT + 0.03), 0.07), gp(s * (SLOT + 0.03), GL_LEN - 0.04), nG, SH_SLOT)
            rv_run(g, gp(s * (SX - 0.03), 0.07), gp(s * (SX - 0.03), GL_W - 0.02), nG, SH_P)
            rv_run(g, gp(s * (SLOT + 0.06), GL_LEN - 0.03), gp(s * (SR - 0.04), GL_LEN - 0.03), nG, SH_P)
            # pah: alt ve üst kenar
            nC = tuple(ch_M(s).to_3x3() @ Vector((0, 0, 1)))
            off = Vector(nC) * 0.001
            rv_run(g, ch_pt(s, 0.03, SZ0 + 0.06) + off, ch_pt(s, 0.03, GLZ_W - 0.06) + off, nC, SH_P)
            rv_run(g, ch_pt(s, CH_LEN - 0.03, SZ0 + 0.06) + off, ch_pt(s, CH_LEN - 0.03, SGZ - 0.06) + off, nC, SH_P)
            # tavan: pah kenarı, yarık kenarı, ön kenar
            yr = SY1 + 0.001
            rv_run(g, (s * (SR - 0.03), yr, SZ0 + 0.06), (s * (SR - 0.03), yr, SGZ - 0.04), UP, SH_P)
            rv_run(g, (s * (SLOT + 0.03), yr, SLOT_Z + 0.03), (s * (SLOT + 0.03), yr, SGZ - 0.04), UP, SH_SLOT)
            rv_run(g, (s * (SLOT + 0.07), yr, SGZ - 0.03), (s * (SR - 0.06), yr, SGZ - 0.03), UP, SH_P)
        rv_run(g, (-SR + 0.06, SY1 + 0.001, SZ0 + 0.03), (SR - 0.06, SY1 + 0.001, SZ0 + 0.03), UP, SH_P)
        # arka çerçeve: dış kenarlar, direkler, kemerler
        nb = (0, 0, -1)
        zr = SZ0 - 0.001
        br = (BAY1 - BAY0) / 2
        for s in (-1, 1):
            rv_run(g, (s * (SX - 0.03), SY0 + 0.05, zr), (s * (SX - 0.03), SW - 0.03, zr), nb, SH_P)
            rv_run(g, (s * (SX - 0.04), SW + 0.01, zr), (s * (SR - 0.02), SY1 - 0.03, zr), nb, SH_P)
            rv_run(g, (s * (BAY1 + 0.03), SY0 + 0.05, zr), (s * (BAY1 + 0.03), BAY_Y, zr), nb, SH_P)
            for x in (s * (BAY0 - 0.025), s * (MID + 0.025)):
                rv_run(g, (x, SY0 + 0.05, zr), (x, BAY_Y if abs(x) > 0.7 else MID_TOP - MID_R, zr), nb, SH_P)
            rv_poly(g, [(s * (BAY0 + br) + (br + 0.03) * math.cos(math.radians(a)), BAY_Y + (br + 0.03) * math.sin(math.radians(a)), zr)
                        for a in range(180, -1, -15)], nb, SH_P)
            cx = s * (MID - MID_R)
            rv_poly(g, [(cx + s * (MID_R + 0.03) * math.cos(math.radians(a)), MID_TOP - MID_R + (MID_R + 0.03) * math.sin(math.radians(a)), zr)
                        for a in range(0, 91, 15)], nb, SH_P)
        rv_run(g, (-0.76, SY1 - 0.03, zr), (0.76, SY1 - 0.03, zr), nb, SH_P)
        rv_run(g, (-0.21, MID_TOP + 0.03, zr), (0.21, MID_TOP + 0.03, zr), nb, SH_P)
        # sol üst köşede bağlantı levhası perçin öbeği (ref 05)
        for i in range(3):
            for j in range(3):
                rv(g, (0.98 + 0.035 * i, 2.40 + 0.035 * j, zr), nb)


# ---------------------------------------------------------------- nişancı yerleri
def receiver(g, c, s):
    """İzleyici ibreli alıcı (Magslip): kutu, iki kadran (kaba / ince), güneşlik, arkada kablo rakoru, künye."""
    nrm = Vector((0, 0.28, -1)).normalized()
    up = Vector((0, 1, 0.28)).normalized()
    dial_box(g, c, tuple(nrm), tuple(up), 0.26, 0.20, 0.13, n=2, needles=(0.9 + 0.4 * s, 2.4 - 0.3 * s))
    cc = Vector(c)
    with g.lvl(1):
        box(g, tuple(cc + up * 0.105 + nrm * 0.045), (0.28, 0.008, 0.10), M=Rx(math.atan2(0.28, 1.0)))
        cyl(g, tuple(cc - nrm * 0.13 + up * 0.03), 0.02, 0.04, tuple(-nrm), D, STEEL, n=8)
    tag1(g, tuple(cc - up * 0.085 + nrm * 0.001), tuple(nrm), tuple(up), 0.08, 0.025, rivets=False)


def elev_station(g):
    """Sol (+x): pinyon, mili ve iç yatak kutusu, yanağın ön çıkıntısında dişli kutusu ve U tutamak, el çarkı, alıcı,
    oturak ve ayaklık, alıcıya kablo."""
    px, py, pz = PIN
    gear_ring(g, PIN, 'x', 0.075, 0.05, 10, 0.03, col=D, cls=STEEL, inner=0.02)
    cylp(g, (0.335, py, pz), (0.79, py, pz), 0.03, D, STEEL, n=12)
    boxr(g, 0.40, BX0, py - 0.065, py + 0.065, pz - 0.065, pz + 0.065, bev=0.01)
    cyl(g, (0.40, py, pz), 0.05, 0.02, 'x', n=14)
    gb = [(0.38, 1.28), (0.66, 1.28), (0.66, 1.50)] + arc(0.52, 1.50, 0.14, 0, 180, 10)[1:]
    prism(g, gb, BX1, 0.95, 'zy', bev=0.01)
    hx, hy, hz = 0.88, 1.47, 0.16
    with g.lvl(1):
        prism(g, [(0.43, 1.32), (0.61, 1.32), (0.61, 1.50)] + arc(0.52, 1.50, 0.09, 0, 180, 8)[1:], 0.95, 0.965, 'zy', bev=0.004)
        tube_segs(g, [(0.965, 1.56, 0.62), (1.09, 1.56, 0.62), (1.09, 1.33, 0.62), (0.965, 1.33, 0.62)], 0.016, None, PAINT, n=8)
        cyl(g, (hx, hy, 0.37), 0.035, 0.03, 'z', n=12)
    with g.lvl(2):
        for (z, y) in ((0.45, 1.34), (0.59, 1.34), (0.45, 1.56), (0.59, 1.56), (0.52, 1.62)):
            hexnut(g, (0.965, y, z), (1, 0, 0), 0.02, washer=False)
        grease(g, (0.78, 1.638, 0.50), UP)
    tag1(g, (0.966, 1.42, 0.52), (1, 0, 0), UP, 0.07, 0.04, rivets=False)
    cylp(g, (hx, hy, hz + 0.02), (hx, hy, 0.38), 0.022, D, STEEL, n=10)
    handwheel(g, (hx, hy, hz), (0, 0, -1), 0.16, spokes=3, col=None, cls=PAINT)
    # alıcı (dişli kutusunun üstünden borulu ayak)
    tube_segs(g, [(hx, 1.63, 0.52), (hx, 1.74, 0.46), (hx, 1.79, 0.40)], 0.018, None, PAINT, n=8)
    receiver(g, (hx, 1.86, 0.30), 1)
    # oturak, ayaklık
    sx = 0.92
    seat(g, (sx, 1.30, -0.24), 0.0, w=0.34, d=0.30, back=0.24, post=1.30 - DECK)
    cyl(Drop(g, DOWN), (sx, DECK + 0.006, -0.24), 0.07, 0.012, 'y', n=16)
    with g.lvl(1):
        cylp(g, (BX1, 1.02, 0.06), (1.10, 1.02, 0.06), 0.016, None, PAINT, n=8)
        cylp(g, (1.10, DECK, 0.06), (1.10, 1.02, 0.06), 0.018, None, PAINT, n=8)
        # alıcının kablosu: arkadaki rakordan dişli kutusunun üstündeki rakora (içeriden kayar halkaya gider)
        tube_segs(g, [(hx, 1.849, 0.452), (hx, 1.836, 0.50), (0.85, 1.75, 0.545), (0.83, 1.66, 0.56)], 0.011, BLACK_C, RUBBER, n=6)
        cyl(g, (0.83, 1.64, 0.56), 0.02, 0.03, 'y', D, STEEL, n=8)
    with g.lvl(2):
        nut_ring(g, (sx, DECK + 0.012, -0.24), UP, 0.05, 4, 0.016)
    g.oil.append(((px, py, pz), 0.12))


def trav_station(g):
    """Sağ (-x): el çarkı, dişli kutusu ve kolonu, sabit dişliye inen mil ve pinyon (çerçevenin iç köşesinde yataklı), alıcı,
    oturak, yanakta J tutamak."""
    hx, hy, hz = -0.88, 1.47, 0.16
    mx, mz = TRV
    gb = [(0.28, 1.30), (0.52, 1.30), (0.52, 1.50)] + arc(0.40, 1.50, 0.12, 0, 180, 10)[1:]
    prism(g, gb, -0.95, -0.72, 'zy', bev=0.01)
    cylp(g, (mx, DECK, mz), (mx, 1.30, mz), 0.05, None, PAINT, n=14)
    cyl(Drop(g, DOWN), (mx, DECK + 0.01, mz), 0.08, 0.02, 'y', n=16)
    with g.lvl(1):
        prism(g, [(0.31, 1.33), (0.49, 1.33), (0.49, 1.50)] + arc(0.40, 1.50, 0.08, 0, 180, 8)[1:], -0.965, -0.95, 'zy', bev=0.004)
        cyl(g, (hx, hy, 0.27), 0.035, 0.03, 'z', n=12)
    with g.lvl(2):
        for (z, y) in ((0.32, 1.34), (0.48, 1.34), (0.32, 1.53), (0.48, 1.53)):
            hexnut(g, (-0.965, y, z), (-1, 0, 0), 0.02, washer=False)
        nut_ring(g, (mx, DECK + 0.02, mz), UP, 0.065, 6, 0.016)
    tag1(g, (-0.966, 1.42, 0.40), (-1, 0, 0), UP, 0.07, 0.04, rivets=False)
    cylp(g, (hx, hy, hz + 0.02), (hx, hy, 0.29), 0.022, D, STEEL, n=10)
    handwheel(g, (hx, hy, hz), (0, 0, -1), 0.16, spokes=3, col=None, cls=PAINT)
    # güvertenin altında mil kılıfı, yatak kolu (çerçevenin iç köşesine), pinyon
    cylp(g, (mx, DECK - 0.012, mz), (mx, 0.30, mz), 0.04, None, PAINT, n=12)
    cylp(g, (mx, 0.30, mz), (mx, 0.212, mz), 0.022, D, STEEL, n=10)
    gear_ring(g, (mx, 0.25, mz), 'y', 0.06, 0.05, 8, 0.02, col=D, cls=STEEL, inner=0.015)
    radial_box(g, 0.875, 0.985, TRV_A, 0.29, 0.33, 0.07, bev=0.005)
    cyl(g, (mx, 0.31, mz), 0.05, 0.05, 'y', n=14)
    # alıcı
    tube_segs(g, [(hx, 1.62, 0.40), (hx, 1.74, 0.40), (hx, 1.79, 0.38)], 0.018, None, PAINT, n=8)
    receiver(g, (hx, 1.86, 0.30), -1)
    # oturak
    sx = -0.92
    seat(g, (sx, 1.30, -0.24), 0.0, w=0.34, d=0.30, back=0.24, post=1.30 - DECK)
    cyl(Drop(g, DOWN), (sx, DECK + 0.006, -0.24), 0.07, 0.012, 'y', n=16)
    with g.lvl(1):
        cylp(g, (-1.10, 1.02, 0.06), (-BX1, 1.02, 0.06), 0.016, None, PAINT, n=8)
        cylp(g, (-1.10, DECK, 0.06), (-1.10, 1.02, 0.06), 0.018, None, PAINT, n=8)
        # J tutamak (müze: sağ yanakta, oturağın arkasında)
        tube_segs(g, [(-BX1, 1.20, -0.50), (-0.77, 1.20, -0.50), (-0.77, 0.96, -0.50), (-0.77, 0.92, -0.55), (-0.77, 0.92, -0.72),
                      (-BX1, 0.92, -0.72)], 0.017, None, PAINT, n=8)
        tube_segs(g, [(hx, 1.849, 0.452), (hx, 1.836, 0.50), (-0.85, 1.71, 0.50), (-0.83, 1.615, 0.48)], 0.011, BLACK_C, RUBBER, n=6)
        cyl(g, (-0.83, 1.595, 0.48), 0.02, 0.03, 'y', D, STEEL, n=8)
    with g.lvl(2):
        nut_ring(g, (sx, DECK + 0.012, -0.24), UP, 0.05, 4, 0.016)
    g.oil.append(((mx, 0.25, mz), 0.12))


def fuze_setter(g):
    """Tapa ayar makinesi No 10 (sol arkada; görüntüsü bulunamadı, biçim tahmin): ayak, gövde, üstte arkaya eğik iki tapa
    yuvası, dışta krank, arkada izleyici ibreli kadran, kablo."""
    x, z = 1.03, -0.62
    cyl(Drop(g, DOWN), (x, DECK + 0.01, z), 0.10, 0.02, 'y', n=18)
    cylp(g, (x, DECK, z), (x, 1.04, z), 0.055, None, PAINT, n=14)
    body_ = [(-0.15, 0.0), (0.13, 0.0), (0.13, 0.26), (0.06, 0.34), (-0.15, 0.34)]
    prism(g, [(z + a, 1.04 + b) for a, b in body_], x - 0.14, x + 0.14, 'zy', bev=0.012)
    tilt = math.radians(30)
    d = Vector((0, math.cos(tilt), -math.sin(tilt)))
    for dx in (-0.07, 0.07):
        p0 = tuple(Vector((x + dx, 1.40, z - 0.06)))
        # yuva çukur, tek yüzey: dış boru, parlak ağız, iç duvar, kara dip (dip eskiden ağzın üstünde 4 mm'lik disk, ağız
        # halkası ayrı simitti; altlarında kalan kapak pişirmede kara kalıp orta görünüşte açığa çıkıyordu, lod_ao)
        rev(g, p0, tuple(d), [(0.06, -0.10), (0.06, 0.052)], None, PAINT)
        rev(g, p0, tuple(d), [(0.06, 0.052), (0.063, 0.056), (0.0625, 0.062), (0.057, 0.065), (0.050, 0.063), (0.048, 0.058)],
            BRIGHT_C, BRIGHT)
        rev(g, p0, tuple(d), [(0.048, 0.058), (0.048, 0.022)], D, STEEL)
        rev(g, p0, tuple(d), [(0.048, 0.022), (0.0, 0.022)], BLACK_C, BLACK)
    cyl(g, (x + 0.155, 1.20, z), 0.04, 0.03, 'x', n=12)
    crank(g, (x + 0.17, 1.20, z), (1, 0, 0), 0.12, col=None, cls=PAINT, ang=0.6)
    gauge(g, (x, 1.18, z - 0.151), (0, 0, -1), UP, 0.055, col=D, cls=STEEL, needle=1.3)
    with g.lvl(1):
        tube_segs(g, [(x - 0.10, 1.06, z + 0.131), (x - 0.10, DECK + 0.02, z + 0.20), (BX1 + 0.012, DECK + 0.02, z + 0.20),
                      (BX1 + 0.012, DECK + 0.12, z + 0.20)], 0.011, BLACK_C, RUBBER, n=6)
        box(g, (BX1 + 0.02, DECK + 0.15, z + 0.20), (0.04, 0.07, 0.06), bev=0.006)
    with g.lvl(2):
        for (a, b) in ((-0.11, 0.03), (0.10, 0.03), (-0.11, 0.31), (0.03, 0.31)):
            hexnut(g, (x - 0.141, 1.04 + b, z + a), (-1, 0, 0), 0.016, washer=False)
    tag1(g, (x + 0.141, 1.10, z - 0.03), (1, 0, 0), UP, 0.08, 0.05, rivets=False)


def rear_step(g):
    """Sağ arkada güvertede basamak kutusu ve güvertenin arka kenarından sarkan basamak (refs 05, 06, 07)."""
    boxr(Drop(g, DOWN), -1.22, -0.88, DECK, DECK + 0.22, -0.84, -0.60, bev=0.008)
    boxr(Drop(g, DOWN), -1.23, -0.87, DECK + 0.22, DECK + 0.232, -0.845, -0.595, pat=P_TREAD, bev=0.003)
    for x in (-1.18, -0.92):
        boxr(g, x - 0.006, x + 0.006, 0.46, DECK - 0.006, SZ0 - 0.16, SZ0 + 0.01)
    boxr(g, -1.19, -0.91, 0.46, 0.472, SZ0 - 0.17, SZ0 - 0.02, pat=P_TREAD, bev=0.003)
    with g.lvl(2):
        for x, sd in ((-1.18, -1), (-0.92, 1)):
            for y in (0.78, 0.70):
                rv(g, (x + 0.007 * sd, y, SZ0 - 0.02), (sd, 0, 0))


def locker(g):
    """Güvertenin altında sağda asılı dolap (ref 04; işlevi bilinmiyor): gövde, kapak, menteşeler, mandal."""
    x0, x1, y0, y1, z0, z1 = -1.32, -1.03, 0.46, DECK - 0.06, -0.73, 0.01
    bv, db = 0.008, 0.003
    dy0, dy1, dz0, dz1 = y0 + 0.03, y1 - 0.03, z0 + 0.03, z1 - 0.03
    # Kapak düzey 0'da, gövdenin dış yüzündeki deliğe oturur: eskiden kapak düzey 1'de gövde yüzünün üstündeydi; altı
    # pişirmede kara kalıyor, uzak görünüşte kapak silinince dolap açık kara kutu gibi görünüyordu (lod_cek).
    boxr(Drop(g, (-1, 0, 0)), x0, x1, y0, y1, z0, z1, bev=bv)
    flat_face(g, [[(z0 + bv, y0 + bv), (z1 - bv, y0 + bv), (z1 - bv, y1 - bv), (z0 + bv, y1 - bv)],
                  [(dz0 + db, dy0 + db), (dz1 - db, dy0 + db), (dz1 - db, dy1 - db), (dz0 + db, dy1 - db)]], x0, -1)
    boxr(Drop(g, (1, 0, 0)), x0 - 0.008, x0, dy0, dy1, dz0, dz1, bev=db)
    with g.lvl(1):
        for z in (z0 + 0.12, z1 - 0.12):
            hinge(g, (x0 - 0.01, y1 - 0.035, z), (0, 0, 1), 0.009, 0.06, knuckles=3)
        lever(g, (x0 - 0.01, y0 + 0.10, (z0 + z1) / 2), (x0 - 0.02, y0 + 0.05, (z0 + z1) / 2), 0.006, knob=0.01, col=None, cls=PAINT)
    with g.lvl(2):
        for y in (y0 + 0.04, y1 - 0.06):
            rv_run(g, (x0 - 0.009, y, z0 + 0.06), (x0 - 0.009, y, z1 - 0.06), (-1, 0, 0), 0.12)


# ================================================================ beşik
def pitch(g):
    with g.part('pitch'):
        counted(g, cradle)
        counted(g, cylinders)
        counted(g, elev_arc)
        counted(g, counterweight)
        counted(g, tray)


HORN_X = (0.25, 0.33)
HORN = [(0.06, -0.18), (-0.06, -0.12), (-0.13, 0.0), (-0.20, 0.06), (-1.55, 0.06), (-1.55, 0.24), (-0.10, 0.24), (0.06, 0.22)]
REC = [(-0.11, 0.29), (0.11, 0.29)]
BUF = (0.0, -0.27)


def cradle(g):
    """Delikli dökme beşik bloğu (üstte delikli topuz), muylu boynuzları ve arkaya karşı ağırlığa uzanan kirişler, muylu
    milleri, kovan, yaka; beşikteki künye."""
    blk = [(-0.33, -0.15), (-0.27, -0.21), (0.27, -0.21), (0.33, -0.15), (0.33, 0.19), (0.27, 0.25), (-0.27, 0.25), (-0.33, 0.19)]
    plate(g, blk, [circle(0, 0, 0.18, n=28)], 0.04, 0.40, 'xy', bev=0.012)
    cyl(g, (0, 0.27, 0.22), 0.042, 0.05, 'y', n=14, bev=0.004)
    cyl(g, (0, 0.2965, 0.22), 0.022, 0.003, 'y', BLACK_C, BLACK, n=12)
    for s in (-1, 1):
        xa, xb = sorted((s * HORN_X[0], s * HORN_X[1]))
        prism(g, HORN, xa, xb, 'zy', bev=0.008)
        cyl(g, (s * (HORN_X[1] + 0.015 + 0.245) / 2, 0, 0), 0.13, HORN_X[1] + 0.015 - 0.245, 'x', n=24, bev=0.006)
        cyl(g, (s * (HORN_X[1] + BX0) / 2, 0, 0), 0.095, BX0 - HORN_X[1] + 0.02, 'x', n=20)
        with g.lvl(1):
            cyl(g, (s * (HORN_X[1] + 0.02), 0, 0), 0.115, 0.012, 'x', n=20)
        with g.lvl(2):
            for k in range(6):
                a = 2 * math.pi * k / 6
                hexnut(g, (s * (HORN_X[1] + 0.026), 0.085 * math.sin(a), 0.085 * math.cos(a)), (s, 0, 0), 0.022, washer=False)
            rv_run(g, (s * (HORN_X[1] + 0.001), 0.15, -0.30), (s * (HORN_X[1] + 0.001), 0.15, -0.90), (s, 0, 0), 0.12)
    lathe(g, (0, 0, 0), 'z', [(0.205, 0.40), (0.205, 0.965), (0.228, 0.97), (0.228, 1.03), (0.152, 1.03)], n=32)
    with g.lvl(1):
        for z in (0.55, 0.80):
            # kovanın üstünde bilezik (açık halka: dolu silindirin kapağından namlu geçiyordu)
            lathe(g, (0, 0, 0), 'z', [(0.205, z - 0.015), (0.212, z - 0.011), (0.212, z + 0.011), (0.205, z + 0.015)], n=32)
    with g.lvl(2):
        bolt_ring(g, (0, 0, 1.03), (0, 0, 1), 0.19, 10, 0.022)
        grease(g, (-0.205, 0.05, 0.70), (-1, 0, 0))
        grease(g, (0.205, 0.05, 0.70), (1, 0, 0))
    tag1(g, (-0.331, 0.02, 0.24), (-1, 0, 0), UP, 0.12, 0.07)


def cylinders(g):
    """Üstte kamanın üstüne dek uzanan iki geri getirici (ref 03), altta hidrolik fren silindiri; kafa kapakları, eyerler,
    doldurma tapaları."""
    for (x, y) in REC:
        lathe(g, (x, y, 0), 'z', [(0.0, -0.20), (0.055, -0.20), (0.062, -0.19), (0.062, 0.92), (0.072, 0.925), (0.072, 0.985),
                                  (0.04, 0.99), (0.0, 0.99)], n=20)
        with g.lvl(1):
            cyl(g, (x, y, -0.205), 0.016, 0.012, 'z', BRASS_C, BRASS, n=8)
        with g.lvl(2):
            bolt_ring(g, (x, y, 0.985), (0, 0, 1), 0.055, 6, 0.014)
    lathe(g, (BUF[0], BUF[1], 0), 'z', [(0.0, 0.04), (0.065, 0.04), (0.065, 0.92), (0.075, 0.925), (0.075, 0.985), (0.04, 0.99),
                                       (0.0, 0.99)], n=20)
    # eyerler: kovanı saran kelepçe, üstte silindir ayakları, altta fren silindiri ayağı
    for z in (0.62, 0.90):
        lathe(g, (0, 0, 0), 'z', [(0.205, z - 0.03), (0.214, z - 0.027), (0.214, z + 0.027), (0.205, z + 0.03)], n=32)
        for s in (-1, 1):
            xa, xb = sorted((s * 0.07, s * 0.15))
            boxr(g, xa, xb, 0.145, 0.245, z - 0.03, z + 0.03, bev=0.004)
        boxr(g, -0.04, 0.04, -0.225, -0.195, z - 0.03, z + 0.03, bev=0.004)
    with g.lvl(2):
        bolt_ring(g, (BUF[0], BUF[1], 0.985), (0, 0, 1), 0.058, 6, 0.014)
        for z in (0.62, 0.90):
            for s in (-1, 1):
                hexnut(g, (s * 0.15, 0.21, z), (s, 0, 0), 0.018, washer=False)


def elev_arc(g):
    """Sol yanağın içinde büyük dişli yay: göbek muylu milinde, iki pencereli sektör levhası, dişler, ortada radyal kaburga,
    uçlarda durdurma boynuzları."""
    xm = (ARC_X[0] + ARC_X[1]) / 2
    cyl(g, (xm, 0, 0), 0.14, 0.07, 'x', n=24, bev=0.006)
    a0, a1 = ARC_A
    outer = [at_phi(0.12, a0)] + [at_phi(0.985, a0 + (a1 - a0) * k / 24) for k in range(25)] + [at_phi(0.12, a1)]
    outer += [at_phi(0.12, a1 - (a1 - a0) * k / 6) for k in range(1, 6)]
    holes = []
    for (h0, h1) in ((a0 + 7, a0 + 38), (a0 + 47, a1 - 7)):
        holes.append([at_phi(0.36, h0 + (h1 - h0) * k / 8) for k in range(9)] + [at_phi(0.84, h1 - (h1 - h0) * k / 10) for k in range(11)])
    plate(Split(g), outer, holes, ARC_X[0] + 0.005, ARC_X[1] - 0.005, 'zy')
    gear_sector(g, (xm, 0, 0), 'x', ARC_R, ARC_X[1] - ARC_X[0], math.radians(a0), math.radians(a1), 42, 0.03, col=D, cls=STEEL, web=0.975)
    with g.lvl(1):
        ph = a0 + 42.5
        p0, p1 = at_phi(0.16, ph), at_phi(0.96, ph)
        L = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
        for s in (-1, 1):
            # kaburga levhanın yüzünde (2 mm havada duruyordu), levhaya yapışan yüzü yok
            box(Drop(g, (-s, 0, 0)), (xm + s * 0.016, (p0[1] + p1[1]) / 2, (p0[0] + p1[0]) / 2), (0.012, 0.05, L),
                M=Rx(-math.atan2(p1[1] - p0[1], p1[0] - p0[0])))
        for ph in (a0 - 1.5, a1 + 1.5):
            dz, dy = at_phi(1.03, ph)
            box(g, (xm, dy, dz), (0.07, 0.09, 0.07), M=Rx(math.radians(ph - 90)), bev=0.01)
    with g.lvl(2):
        for ph in range(int(a0) + 4, int(a1) - 2, 6):
            for r in (0.90, 0.25):
                dz, dy = at_phi(r, ph)
                for s in (-1, 1):
                    rv(g, (xm + s * 0.011, dy, dz), (s, 0, 0), 0.008)   # levhanın yüzünde (5 mm havada duruyordu)


CW_N = (0.20, 0.36, -1.31)   # karşı ağırlığın arka üst oyuğu: yarı genişlik, dibi (y), ön duvarı (z)


def cw_body(g):
    """Karşı ağırlığın gövdesi tek kapalı cisim: (z, y) kesiti x boyunca, ortada (|x| < CW_N[0]) arka üst köşesi oyuk (ref 05);
    yuvarlatılmış döküm kenarları. Oyuğun yan duvarları komşu dilimlerin yüzü, ön duvarı orta dilimin yüzü: iç yüz yok."""
    nx, ny, nz = CW_N
    P = {'A': (-0.95, 0.26), 'B': (-0.95, 0.56), 'C1': (nz, 0.56), 'C': (-1.55, 0.56), 'C3': (-1.55, ny), 'D': (-1.55, 0.10),
         'E': (-1.20, 0.10), 'C2': (nz, ny)}
    full = ['A', 'B', 'C1', 'C', 'C3', 'D', 'E']
    cut = ['A', 'B', 'C1', 'C2', 'C3', 'D', 'E']
    bm = bmesh.new()
    S = [{k: bm.verts.new((x, P[k][1], P[k][0])) for k in (full if i in (0, 3) else full + ['C2'])}
         for i, x in enumerate((-0.48, -nx, nx, 0.48))]
    for i, prof in enumerate((full, cut, full)):
        a, b = S[i], S[i + 1]
        for k in range(len(prof)):
            n0, n1 = prof[k], prof[(k + 1) % len(prof)]
            bm.faces.new((a[n0], a[n1], b[n1], b[n0]))
    bm.faces.new([S[0][k] for k in full])
    bm.faces.new([S[3][k] for k in full])
    for i in (1, 2):
        bm.faces.new((S[i]['C1'], S[i]['C'], S[i]['C3'], S[i]['C2']))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bevel_bm(bm, 0.03, 2)
    # yanlarda dilim dikişlerinin kabarık şeritleri (ref 04) gövdenin kendi yüzünden: yan yüz kesilip şerit dışa itilir. Ayrı
    # kutu olunca altlarında kalan yan yüz pişirmede kara kalıyor, orta görünüşte şeridin yerinde kara çizgi çıkıyordu (lod_ao)
    for s in (-1, 1):
        for y, z1 in ((0.255, -1.19), (0.405, -0.985)):
            _rib(bm, s, y, y + 0.012, -1.515, z1, 0.006)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    g.put(bm, None, PAINT)


def _rib(bm, s, y0, y1, z0, z1, h):
    """Karşı ağırlığın x = s·0,48 yan yüzünü y0, y1, z0, z1 düzlemleriyle keser, aradaki şeridi h kadar dışa iter."""
    def side():
        bm.normal_update()
        return [f for f in bm.faces if f.normal.x * s > 0.999 and abs(f.calc_center_median().x - s * 0.48) < 1e-5]
    for co, no in (((0, y0, 0), (0, 1, 0)), ((0, y1, 0), (0, 1, 0)), ((0, 0, z0), (0, 0, 1)), ((0, 0, z1), (0, 0, 1))):
        fs = side()
        geom = fs + list({e for f in fs for e in f.edges}) + list({v for f in fs for v in f.verts})
        bmesh.ops.bisect_plane(bm, geom=geom, dist=1e-6, plane_co=co, plane_no=no)
    strip = []
    for f in side():
        c = f.calc_center_median()
        if y0 < c.y < y1 and z0 < c.z < z1:
            strip.append(f)
    r = bmesh.ops.extrude_face_region(bm, geom=strip)
    bmesh.ops.translate(bm, vec=(s * h, 0, 0), verts=[e for e in r['geom'] if isinstance(e, bmesh.types.BMVert)])


def counterweight(g):
    """Karşı ağırlık: üst üste dökme dilimlerden blok (yanlarda dilim dikişleri, üstte bağlama saplamalarının büyük somunları),
    alt önü pahlı; arka üst kenarın ortasında oyuk ve içinde iki silindir (ref 05: yüksek açıda arkadan üst yüzü görünür;
    işlevleri bilinmiyor), yanlarda kirişlere bağlama cıvataları, künye."""
    nx, ny, nz = CW_N
    cw_body(g)
    for x in (-0.095, 0.095):
        lathe(g, (x, ny + 0.082, 0), 'z', [(0.075, nz + 0.005), (0.075, -1.50), (0.068, -1.522), (0.05, -1.535), (0.0, -1.538)], n=20)
    with g.lvl(1):
        # somunlar düzey 1'de: düzey 2'de orta görünüşte silinince üst yüzde iri kara halkalar kalıyordu (lod_ao)
        for (x, z) in ((-0.21, -1.03), (0.21, -1.03), (-0.10, -1.20), (0.10, -1.20), (-0.40, -1.33), (0.40, -1.33)):
            hexnut(g, (x, 0.56, z), UP, 0.06, lvl=1)
        for s in (-1, 1):
            for z in (-1.17, -1.33, -1.49):
                hexnut(g, (s * 0.48, 0.17, z), (s, 0, 0), 0.04, washer=False, lvl=1)
    tag1(g, (0.481, 0.33, -1.25), (1, 0, 0), UP, 0.14, 0.08)


def tray(g):
    """Doldurma tablası (U oluk, iki yanda tutamak rayları), kirişlere enine bağ, askılar; solunda zincirli sürücü kutusu
    (refs 05, 07: üstte açık zincir, uçlarda dişliler), tablaya uzanan sürücü başı, dışta motor ve dişli kutusu, kablo."""
    U = [(-0.09, -0.09), (0.09, -0.09), (0.09, 0.02), (0.08, 0.02), (0.08, -0.08), (-0.08, -0.08), (-0.08, 0.02), (-0.09, 0.02)]
    sweep(g, [(0, 0, -0.92), (0, 0, -1.45)], U, None, PAINT, up=(0, 1, 0))
    boxr(g, -0.33, 0.33, 0.02, 0.07, -1.01, -0.95, bev=0.006)
    for z in (-1.25, -1.42):
        for s in (-1, 1):
            lo, hi = sorted((s * 0.09, s * 0.10))
            boxr(Drop(g, (-s, 0, 0)), lo, hi, -0.06, 0.11, z - 0.02, z + 0.02)
    with g.lvl(1):
        for s in (-1, 1):
            tube_segs(g, [(s * 0.10, 0.03, -0.96), (s * 0.135, 0.04, -0.98), (s * 0.135, 0.04, -1.22), (s * 0.10, 0.03, -1.24)],
                      0.011, None, PAINT, n=6)
    # zincirli sürücü kutusu (tablanın solunda, kirişin altında; kirişe askılarla asılı)
    boxr(g, 0.26, 0.44, -0.12, 0.02, -1.45, -0.25, bev=0.008)
    for z in (-0.45, -0.85, -1.25):
        boxr(g, 0.305, 0.325, 0.015, 0.068, z - 0.035, z + 0.035, bev=0.003)
    with g.lvl(1):
        for k in range(23):
            z = -0.30 - 0.05 * k
            boxr(Drop(g, DOWN), 0.33, 0.37, 0.02, 0.036, z - 0.018, z + 0.018, D, STEEL)
        for z in (-0.27, -1.43):
            cyl(g, (0.35, 0.02, z), 0.05, 0.05, 'x', D, STEEL, n=14)
    # sürücü başı (tablanın arkasında, dinlenmede) ve kolu
    boxr(g, -0.06, 0.06, -0.08, -0.02, -1.44, -1.38, D, STEEL, bev=0.005)
    boxr(g, 0.06, 0.26, -0.07, -0.03, -1.43, -1.39, D, STEEL)
    # motor ve dişli kutusu (sürücü kutusunun dışında)
    boxr(g, 0.44, 0.52, -0.12, 0.02, -1.40, -1.05, bev=0.008)
    cyl(g, (0.50, -0.05, -1.00), 0.06, 0.26, 'z', D, STEEL, n=16, bev=0.004)
    with g.lvl(1):
        cyl(g, (0.50, -0.05, -0.865), 0.035, 0.02, 'z', D, STEEL, n=10)
        tube_segs(g, [(0.50, -0.02, -0.86), (0.47, 0.03, -0.80), (0.40, 0.05, -0.62), (0.345, 0.10, -0.42), (0.345, 0.15, -0.30)], 0.011,
                  BLACK_C, RUBBER, n=6)
        boxr(g, 0.33, 0.37, 0.12, 0.20, -0.30, -0.22, bev=0.004)
    with g.lvl(2):
        for z in (-0.40, -0.70, -1.00, -1.30):
            rv(g, (0.441, -0.05, z), (1, 0, 0), 0.007)
            rv(g, (0.259, -0.05, z), (-1, 0, 0), 0.007)
        for (y, z) in ((0.0, -1.10), (0.0, -1.35), (-0.10, -1.10), (-0.10, -1.35)):
            hexnut(g, (0.521, y, z), (1, 0, 0), 0.016, washer=False)
    tag1(g, (0.521, -0.05, -1.22), (1, 0, 0), UP, 0.06, 0.035, rivets=False)
    g.oil.append(((0.0, TY, TZ - 1.2), 0.25))


# ================================================================ namlu (geri tepen)
def recoil(g):
    with g.part('recoil'):
        counted(g, breech)
        counted(g, barrel)
        counted(g, yoke)


def breech(g):
    """Kama halkası: yatay sürgülü kama (parlak yüz), sağda kama kolu ve yarı otomatik kam kutusu, solda ateşleme düzeni."""
    # halkanın arka ve iki yan düz yüzü yeniden kurulur: arkada çerçeve, ortasında kamanın parlak yüzü; sağda (-x) kamanın
    # parlak ucu ve kama kollu kam kutusunun oturduğu delik, solda (+x) ateşleme kutusunun deliği. Kama yüzü ya da kutu
    # halkanın üstünde ayrı parça olunca altında kalan halka yüzü pişirmede kara kalıyor, orta görünüşün çökertmesi ince
    # levhayı yatırınca kara dikdörtgen çıkıyordu (lod_ao: önce arkada, sonra sağdaki 2 mm'lik kama ucunda)
    boxr(Drop(g, (0, 0, -1), (1, 0, 0), (-1, 0, 0)), -0.21, 0.21, -0.21, 0.21, -0.40, 0.02, bev=0.03)
    bm = bmesh.new()
    O = [bm.verts.new((x, y, -0.40)) for x, y in ((-0.18, -0.18), (0.18, -0.18), (0.18, 0.18), (-0.18, 0.18))]
    I = [bm.verts.new((x, y, -0.40)) for x, y in ((-0.15, -0.12), (0.15, -0.12), (0.15, 0.12), (-0.15, 0.12))]
    for k in range(4):
        bm.faces.new((O[k], I[k], I[(k + 1) % 4], O[(k + 1) % 4]))   # arkaya (-z) bakar
    g.put(bm, None, PAINT)
    boxr(Drop(g, (0, 0, 1)), -0.15, 0.15, -0.12, 0.12, -0.405, -0.40, BRIGHT_C, BRIGHT)
    side = [(-0.37, -0.18), (-0.01, -0.18), (-0.01, 0.18), (-0.37, 0.18)]   # (z, y): 0,03'lük pahın içinde kalan düz yüz
    # sağ (-x): kamanın ucu (z -0,36…-0,16, y ±0,11) ve kam kutusunun tabanı (pah içi z -0,294…-0,056, y -0,02…0,11) birleşik delik
    flat_face(g, [side, [(-0.36, -0.11), (-0.16, -0.11), (-0.16, -0.02), (-0.056, -0.02), (-0.056, 0.11), (-0.36, 0.11)]], -0.21, -1)
    flat_face(g, [[(-0.36, -0.11), (-0.16, -0.11), (-0.16, -0.02), (-0.294, -0.02), (-0.294, 0.11), (-0.36, 0.11)]], -0.21, -1,
              BRIGHT_C, BRIGHT)
    # sol (+x): ateşleme kutusunun tabanı (pah içi z -0,335…-0,185, y -0,095…0,055)
    flat_face(g, [side, [(-0.335, -0.095), (-0.185, -0.095), (-0.185, 0.055), (-0.335, 0.055)]], 0.21, 1)
    # iki kutu deliklerin kapağı: düzey 0'da (uzak görünüşte silinseler halkada delik kalır)
    boxr(Drop(g, (1, 0, 0)), -0.235, -0.21, -0.026, 0.116, -0.30, -0.05, bev=0.006)
    boxr(Drop(g, (-1, 0, 0)), 0.21, 0.232, -0.10, 0.06, -0.34, -0.18, bev=0.005)
    with g.lvl(1):
        cyl(Drop(g, (0, 0, 1)), (0, 0, -0.406), 0.03, 0.006, 'z', D, STEEL, n=12)   # kama yüzünden 4 mm taşar (eşdüzlem değil)
        lever(g, (-0.222, 0.06, -0.26), (-0.225, -0.14, -0.10), 0.013, knob=0.018, col=D, cls=STEEL)
    tag1(g, (0, 0.211, -0.19), UP, (0, 0, 1), 0.14, 0.08)
    with g.lvl(2):
        for (x, y) in ((-0.17, 0.17), (0.17, 0.17), (-0.17, -0.17), (0.17, -0.17)):
            hexnut(g, (x, y, -0.401), (0, 0, -1), 0.024, washer=False)
        grease(g, (0.0, 0.212, -0.33), UP)


def barrel(g):
    """Namlu: kama halkasının önünde bilezik, beşikte kalan gövde, parlak kayma yüzeyi, ince uca inen basamak, ağız şişkinliği,
    yiv yüzü."""
    lathe(g, (0, 0, 0), 'z', [(0.172, 0.0), (0.172, 0.07), (0.155, 0.075), (0.150, 1.06)], n=32)
    lathe(g, (0, 0, 0), 'z', [(0.150, 1.06), (0.147, 1.065), (0.147, 1.575), (0.150, 1.58)], BRIGHT_C, BRIGHT, n=32)
    prof = [(0.150, 1.58), (0.152, 1.585), (0.152, 1.60), (0.146, 1.70), (0.132, 2.70), (0.140, 2.705), (0.140, 2.755), (0.093, 2.80),
            (0.086, 4.63), (0.093, 4.645), (0.093, 4.72), (0.088, 4.73), (0.0565, 4.73)]
    lathe(g, (0, 0, 0), 'z', prof, n=32)
    lathe(g, (0, 0, 0), 'z', [(0.0565, 4.73), (0.0565, 4.50), (0.0, 4.50)], D, STEEL, n=24)
    g.oil.append(((0.0, TY, TZ + 1.3), 0.3))


def yoke(g):
    """Boyunduruk: namluya kelepçeli dik blok, üstte iki geri getirici kolu, altta fren kolu (parlak), uçlarda somunlar."""
    ry = REC[1][1]
    out = [(-0.17, 0.10), (-0.17, ry)] + arc(-0.11, ry, 0.06, 180, 0, 6)[1:-1] + [(-0.05, ry), (0.05, ry)] + \
        arc(0.11, ry, 0.06, 180, 0, 6)[1:-1] + [(0.17, ry), (0.17, 0.10), (0.10, -0.20), (0.06, -0.33), (-0.06, -0.33), (-0.10, -0.20)]
    prism(g, out, 1.60, 1.70, 'xy', bev=0.008)
    for (x, y) in REC:
        cyl(g, (x, y, 1.65), 0.05, 0.13, 'z', n=16, bev=0.005)
        cylp(g, (x, y, 0.92), (x, y, 1.60), 0.032, BRIGHT_C, BRIGHT, n=14)
    cyl(g, (BUF[0], BUF[1], 1.65), 0.05, 0.13, 'z', n=16, bev=0.005)
    cylp(g, (BUF[0], BUF[1], 0.92), (BUF[0], BUF[1], 1.60), 0.035, BRIGHT_C, BRIGHT, n=14)
    with g.lvl(1):
        # önden görünen büyük somunlar düzey 1'de (düzey 2'de orta görünüşte kara halka bırakıyordu)
        for (x, y) in REC + [BUF]:
            hexnut(g, (x, y, 1.715), (0, 0, 1), 0.05, washer=True, col=D, cls=STEEL, lvl=1)
    with g.lvl(2):
        for s in (-1, 1):
            hexnut(g, (s * 0.171, 0.0, 1.65), (s, 0, 0), 0.03, washer=False)
            hexnut(g, (s * 0.13, -0.10, 1.65), (s * 0.97, -0.23, 0), 0.03, washer=False)
