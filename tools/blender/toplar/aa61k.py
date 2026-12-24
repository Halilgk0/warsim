# 37 mm 61-K (37-мм автоматическая зенитная пушка обр. 1939 г.) ZU-7 dört tekerlekli arabasında, ateş duruşunda: ayrıntılı
# model (2026-12-23). Düzen müze fotoğraflarından (Skarżysko, Żagań, Varşova MPTW, St Petersburg topçu müzesi, Kraków 1945;
# S/hava/ref/aa61k) ve S/hava/veri/mevcut_aa61k.md'den (ru.wikipedia, kılavuz alıntıları); plan ve tahminler
# S/hava/cikti/aa61k/plan.md ve RAPOR.md.
#   - Erken üretim, kalkansız (ref 01–05, 08–10). Ateş duruşu kılavuza göre: yan kollar açılıp kilitli, dingiller döndürülmüş
#     (ön dingil topa doğru, arka dingil topun aksine: iki dingilin teker milleri de +z'ye), şasi ayak tablalarına inmiş, dört
#     kriko ile terazilenmiş, yürüyüş desteği geriye yatırılmış. Dingiller 76° dönük: tekerler yerden 2 cm kalkık, yay
#     kolonları dingille birlikte neredeyse yatay (müzelerde dingiller dönmemiş, kolonlar dik, krikolar takozlarda).
#   - Araba: orta kutu kiriş, alçak uç dökümlerinde dingil yatakları (yanda döndürme kutusu) ve uç krikoları; iki yan kol
#     (delikli kutu kiriş, ucunda kriko); tabla altında eğik yanlı gövde ve sabit dişli çember. Dingil (ref 03, 05): yataklarda
#     dönen enine boru, uçlarında döküm göbek ve üçgen kollar, tekerin iç yanında kayan dikmeli helezon yay kolonu; ön
#     tekerler dikme çevresinde döner (rot, bağlantı kolu çeki okuna), arka tekerlerde fren kampanası (ru.wiki: erken toplarda
#     arka dingilde fren). Teker GAZ-AA (6.50-20, pres disk), süngerli GK lastik, iz 1,545 m (valka.cz). -z ucunda yerde çeki
#     oku; +z ucunda merdiven biçimli yürüyüş desteği (yürüyüşte beşiğin boynunu tutar; ref 01–04) dışa yatırılmış.
#   - Dönen kısım: yuvarlak, kabartmalı sac tabla (kabartmalar dokuda), iki yanak (muylu yatakları), solda (+x) yükseliş
#     nişancısı (muylunun hizasında sütun, iki dik el çarkı ortak enine milde; alt dişli kutusundan sol yanağa yatay enine
#     boru ve pinyon, ref 01, 05, 10; sırtlıklı oturak sütunun arkasında, ayak tepsisinde ayak ateşleme pedalı, hızlı yükseliş
#     pedalı), sağda (-x) dönüş nişancısı (yatay direksiyon çarkı, krank topuzu, tabla altında dişli kutusu ve sabit çembere
#     pinyon, sırtlıklı oturak, pedal). Önde iki ayak tepsisi, ortada boş kovan oluğu, arkada doldurucunun ayak dayanağı (U
#     boru). Yükseliş dişli yayı beşiğin altında, kovan kanalının solunda. Denge kolonları (ru.wiki "Уравновешивающий
#     механизм": yanaklar arasında iki yaylı kolon): beşiğin altında yan yana, öne uzanan iki yay kovanı, kapakları tablanın ön
#     kenarı üstünde, yanakların ön kenarına cıvatalı boyundurukta (ref 01, 03, 05, 07: 8° ile 80° arasında hep aynı duruşta,
#     yani sabit); beşiğe bağlantıları görünmüyor ve modellenmedi.
#   - Beşik: alıcı kutusu (sağda ateşleme ve emniyet levhası, uzun alt yarık; solda kopya kamı ve elle kama açma kolu,
#     ru.wiki "Затвор"), boyun kovanı (geri getirici yay), altında geri tepme freni, üstte 5 fişeklik tarakla şarjör kılavuzları,
#     altta J biçimli kovan kanalı. AZP-37-1 nişangâhı beşiğe bağlı dirsekte (ru.wiki): solda masa kutusu ve davul başlık, sağda
#     hız ve menzil kutusu ve kompansatör borusu, enine kiriş uçlarında iki kolimatör, paralel bağlantı çubuğu, tepede yatay
#     çark; üstte boru kafes (ref 04, 05, 08; Skarżysko ve Żagań toplarında yok).
#   - Namlu: 2,315 m + alev gizleyici 0,414 m = 2,729 m (ru.wiki); geri tepme 150–170 mm (en çok 185).
# Ölçüler: ateş hattı 1,10 m (ru.wiki "Высота линии огня"), muylu yaw ekseninin 0,10 m arkasında; namlu ağzı muylunun 2,779 m
# önünde. Parçalar: base, yaw, pitch, recoil; la0/lb0 nişangâh çubuğu.
# Yüzeyler: boyalı her şey PAINT (somun ve cıvatalar da), dişliler, mekanizma ve yağlı çelik STEEL, kriko vidaları, kayan
# yüzler, denge kolonu kolları, namlu ağzı içi BRIGHT, kovanlar BRASS, bant COPPER.
import random
from toplar_kit import *

BOYA = 0x4E5B33        # 4BO koruma yeşili (oyunun Sovyet topları: structures.ts GUN_PAINT 'sov'; 61-K'nın rengi belgelenmedi)
PRIMER = 0x6A3B2B      # kırmızı-kahve astar
WEAR = 1.0
DUST = 0x8E836C        # bozkır balçığının gri-kahve tozu (aa57, aa76 ile aynı)
MUD = 0x4A3F31
PITCH = (0.0, 1.10, -0.10)
TIP = (0.0, 0.0, 2.779)
ELEV = (-5.0, 85.0)    # ru.wiki bilgi kutusu
RECOIL = (0.16, 0.16)  # olağan 150–170 mm, en çok 185 mm (ru.wiki "Люлька и противооткатные устройства"); yükselişe bağlı değil
BEVEL = 0.006
SOOT = 0.45
LOD_TRIS = (18000, 3400)   # uzak bütçe, küçük parçalar düzey 1'e alındıktan sonra kalan iri biçimlere
D = 0x2E3133           # koyu çelik (mekanizma)
PROJ = 0x3A3D3F        # mermi gövdesi (boyası belgelenmedi)
FUZE = 0xA9A49A        # tapa
CASE = BRASS_C
RED = 0x8E2A20         # ateş pedalının ve emniyet topuzunun kırmızısı (St Petersburg topu, ref 08, 09)
TY, TZ = PITCH[1], PITCH[2]

DECK = 0.50                         # tablanın üstü
DECK_R = 0.92                       # tabla yarıçapı (ref 01: ~1,85 m çap)
AY, AZ = 0.28, 1.47                 # dingil boruları (ateş duruşu; yürüyüşte 0,63, ref 01; dingiller arası 2,94 m, ref 01)
ARM = math.radians(76.0)            # dingillerin dönüşü (teker 1,7 cm kalkar)
CA, SA_ = math.cos(ARM), math.sin(ARM)
WX, WR = 0.7725, 0.42               # teker ekseni (iz 1,545 m, valka.cz), yarıçap (GAZ-AA 6.50-20)
SPIN = (-0.21, 0.214)               # yürüyüşte milin dingil borusuna göre yeri (dy, dz; ref 01, 03)
COLX, COLTOP, COLBOT = 0.585, 0.27, -0.30   # yay kolonu (x), başlığı ve dibi (yürüyüşte boruya göre dy; ref 01, 03)
FX, FY0, FY1 = 0.16, 0.17, 0.41     # orta kirişin yarı eni, altı, üstü
JZ = 1.97                           # uç krikoları (ref 01: merdiven menteşesinin ~0,5 m dışında)
OX = 1.62                           # yan kol krikoları
PAN = 0.43                          # tabla altı gövdesinin üstü
CH0, CH1 = 0.170, 0.186             # yanakların iç ve dış yüzü
SEC_X, SEC_R, SEC_W = 0.05, 0.40, 0.03
PIN_A = -62.0                       # pinyonun açısı (dünya, muyluya göre: 0 ön, -90 alt)
PIN_R = 0.045
PIN_C = SEC_R + PIN_R - 0.008
PZ = TZ + PIN_C * math.cos(math.radians(PIN_A))
PY = TY + PIN_C * math.sin(math.radians(PIN_A))
EVX, EVZ = 0.47, PZ                 # yükseliş sütunu (sol; ref 01: el çarkı muylunun hizasında), enine boru pinyona dümdüz
EVH = 1.06                          # el çarklarının ekseni (ref 01: tablanın 0,56 m üstü)
TVX, TVZ = -0.56, 0.14              # dönüş sütunu (sağ)
SEAT_L = (0.47, 0.80, -0.32)        # oturaklar sütunların arkasında (ref 01, 10)
SEAT_R = (-0.56, 0.78, -0.30)
EQX, EQR = 0.110, 0.05              # denge kolonu kovanları (|x|, yarıçap; ref 05: çap / aralık ~0,5); kovan kanalı aralarından geçer
EQ0, EQ1 = (0.36, 0.708), (0.93, 0.656)   # kovan ekseni (z, y): arka uç, kapak (ref 01: kapaklar tablanın 0,15 m üstünde)
YOKE_Z = 0.39                       # boyunduruk (yanakların ön flanşında; ref 01, 05)
BOX = (-0.13, 0.13, -0.16, 0.10, -0.15, 0.62)   # alıcı kutusu (beşik ekseninde x0 x1 dy0 dy1 dz0 dz1)
CHX = -0.012                        # kovan kanalının ve tabladaki oluğun ortası (x): iki denge kovanının arasından geçer
SIGHT_A = (0.26, 0.90, -0.05)       # nişangâh çubuğu: sol yanakta
SIGHT_B = (0.26, TY + 0.22, TZ + 0.34)   # ve sol nişangâh kutusunun yanında (dinlenme duruşu)
rnd = random.Random(6139)

# Boyalı yapıdaki somun ve cıvatalar topla birlikte boyalıdır (kitin varsayılanı çelik). Somun, perçin ve gres nipeli kitinkinden
# hafif (somun 30 üçgen, pullu 60; kitin pahlı somunu 68, pullusu 112): bu topta ~300 somun var, bütçe ancak böyle tutuyor.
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
    """Kitin parçasını keskin kenarlarından kopuk parçalar olarak ekler (ince levhalar orta ve uzak görünüşte çökmesin; aa57)."""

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
    kara pişer, seyreltme levhayı çökertince açığa çıkıyordu (ilk pişirmede sandık kapağı ve kirişin üstü)."""

    def __init__(self, g, *dirs):
        self._g, self._dirs = g, [Vector(d) for d in dirs]

    def __getattr__(self, name):
        return getattr(self._g, name)

    def put(self, bm, *a, **k):
        bm.normal_update()
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if any(f.normal.dot(d) > 0.95 for d in self._dirs)], context='FACES')
        self._g.put(bm, *a, **k)


def tag1(g, c, normal, up, w, h, rivets=True):
    """Künye levhası düzey 1'de, perçinleri düzey 2'de (aa57)."""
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
    """Levha kenarının flanşı: (z, y) çizgisi boyunca x'te xa..xb, kalınlığı t; her düz kenar ayrı parça (aa57)."""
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
    """Döner yüzey k ayrı yay parçası (UV'de içi boş halka olmasın; aa57)."""
    if closed:
        prof = list(prof) + [prof[0]]
    m = max(1, n // k)
    for i in range(k):
        lathe(g, c, axis, prof, col, cls, n=m, pat=pat, lvl=lvl, wc=wc, a0=a0 + 2 * math.pi * i / k, a1=a0 + 2 * math.pi * (i + 1) / k)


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


def cradle_at(dy, dz, th):
    """Beşik noktası (muyluya göre dy, dz) th derece yükselişte: dünya (y, z)."""
    a = math.radians(th)
    return TY + dy * math.cos(a) + dz * math.sin(a), TZ - dy * math.sin(a) + dz * math.cos(a)


def turned(dy, dz):
    """Dingil borusuna göre yürüyüş duruşundaki nokta (dy, dz) dingil ARM kadar döndürülünce: (dy', dz')."""
    return dy * CA + dz * SA_, -dy * SA_ + dz * CA


def bar(g, p, q, w, d, col=None, cls=PAINT, bev=0.006, lvl=None):
    """p'den q'ya dikdörtgen kesitli kol: w yerel x (look: dünya x'e yakın), d öbür yan."""
    M, L = look(p, q)
    with g.at(M):
        box(g, (0, 0, L / 2), (w, d, L), col, cls, bev=bev, lvl=lvl)


def loft(g, lo, hi, col=None, cls=PAINT, top=True, bottom=False, lvl=None):
    """İki yatay çokgen arası eğik yanlı gövde: lo ve hi (x, y, z) aynı sayıda nokta."""
    bm = bmesh.new()
    A = [bm.verts.new(p) for p in lo]
    B = [bm.verts.new(p) for p in hi]
    n = len(lo)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((A[i], A[j], B[j], B[i]))
    if top:
        bm.faces.new(B)
    if bottom:
        bm.faces.new(A[::-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    g.put(bm, col, cls, None, lvl=lvl)


def skirt(g, poly, y1, y0, col=None, cls=PAINT, lvl=None):
    """Kıvrık etek: (x, z) çokgeninin kenarından y1'den y0'a sarkan tek yüzlü, dışa bakan şerit (aa57)."""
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
    sight_rod(g)
    print('DOKUM ' + ' '.join(f'{n}={t}' for n, t in sorted(_TRI, key=lambda x: -x[1])))


# ================================================================ fişek, tarak
# 37x252SR, UOR-167N parça-izli mermi ve MG-37 tapa (kılavuz albümü Рис. 107, valka.cz): kovan 0,252 m, düz ve hafif konik gövde,
# kısa boyun; mermi gövdesi silindir, bant kovan ağzının ~2 cm önünde, tapa uzun düz koni ve küçük başlık; fişek ~0,408 m
# (albümün çiziminden ölçüldü; çaplar Ø57 dip halkası ve Ø37 mermiden ölçeklendi).
CASE_PROF = [(0.0, 0.0), (0.0285, 0.0), (0.0285, 0.0055), (0.0255, 0.0075), (0.0255, 0.0105), (0.0262, 0.0125), (0.0226, 0.222),
             (0.0200, 0.232), (0.0196, 0.252)]
RPITCH = 0.058                       # taraktaki fişek aralığı
RLEN = 0.408                         # fişeğin boyu


def round37(g, p, d, spent=False, lvl=None, n=12):
    """37 mm fişek: p kovan dibi, d mermi yönü. spent: boş kovan (ağzı açık)."""
    M, _ = look(p, Vector(p) + Vector(d))
    with g.at(M):
        if spent:
            lathe(g, (0, 0, 0), 'z', CASE_PROF + [(0.0188, 0.252), (0.0188, 0.23)], CASE, BRASS, n=n, lvl=lvl)
            lathe(g, (0, 0, 0), 'z', [(0.0188, 0.23), (0.0, 0.23)], 0x2A2418, BLACK, n=n, lvl=lvl)
        else:
            lathe(g, (0, 0, 0), 'z', CASE_PROF + [(0.0185, 0.252)], CASE, BRASS, n=n, lvl=lvl)
            lathe(g, (0, 0, 0), 'z', [(0.0185, 0.251), (0.0185, 0.338), (0.0179, 0.341), (0.0, 0.341)], PROJ, PAINT, n=n, lvl=lvl)
            lathe(g, (0, 0, 0), 'z', [(0.0185, 0.266), (0.0193, 0.2675), (0.0193, 0.2765), (0.0185, 0.278)], COPPER_C, COPPER, n=n, lvl=lvl)
            lathe(g, (0, 0, 0), 'z', [(0.0, 0.3405), (0.0177, 0.3405), (0.0177, 0.345), (0.0068, 0.398), (0.0060, 0.399), (0.0060, 0.404),
                                       (0.0042, RLEN), (0.0, RLEN)], FUZE, BRIGHT, n=max(8, n - 2), lvl=lvl)
        with g.lvl(2):
            cyl(g, (0, 0, -0.0004), 0.0065, 0.002, 'z', COPPER_C, COPPER, n=10)


def clip37(g, p, d, side, n=5, rounds=True, lvl=None, nr=12):
    """5 fişeklik tarak (обойма): p ilk fişeğin dibi, d mermi yönü, side dizilme yönü. Dipte kovan kenarlarını tutan çelik
    şerit ve pençeler, önde ince bağ çubuğu (biçim tahmin)."""
    d = Vector(d).normalized()
    sd = Vector(side).normalized()
    up = d.cross(sd).normalized()
    if rounds:
        for k in range(n):
            round37(g, Vector(p) + sd * (RPITCH * k), d, lvl=lvl, n=nr)
    M = Matrix.Identity(4)
    for i in range(3):
        M[i][0], M[i][1], M[i][2] = sd[i], up[i], d[i]
    with g.at(Tr(*p) @ M):
        L = RPITCH * (n - 1)
        # 3 mm'lik şeritler keskin kenarlarından kopuk (kapalı ince levha orta görünüşte çöküp kayboluyordu)
        gs = Split(g)
        with g.lvl(max(1, lvl or 0)):
            box(gs, (L / 2, -0.0300, 0.012), (L + 0.05, 0.003, 0.022), D, STEEL)
            box(gs, (L / 2, -0.0275, 0.120), (L + 0.02, 0.003, 0.010), D, STEEL)
            for k in range(n):
                x = RPITCH * k
                lathe(gs, (x, 0, 0.003), 'z', [(0.0287, 0.0), (0.0299, 0.0), (0.0299, 0.020), (0.0287, 0.020)], D, STEEL, n=6, closed=True,
                      a0=math.radians(200), a1=math.radians(340))
            for x in (-0.026, L + 0.026):
                box(gs, (x, -0.018, 0.012), (0.003, 0.024, 0.022), D, STEEL)


# ================================================================ taban (ZU-7 arabası)
def base(g):
    with g.part('base'):
        counted(g, beam)
        counted(g, end_castings)
        counted(g, pan)
        t0 = g.tris()
        for zc in (-AZ, AZ):
            axle(g, zc)
        _TRI.append(('axles', g.tris() - t0))
        t0 = g.tris()
        for zc in (-AZ, AZ):
            for s in (-1, 1):
                dy, dz = turned(*SPIN)
                wheel61(g, (s * WX, AY + dy, zc + dz), s, brake=zc > 0)
        _TRI.append(('wheels', g.tris() - t0))
        t0 = g.tris()
        for zc in (-JZ, JZ):
            jack61(g, 0.0, zc, 0.20, 0.44, foot=0.15, ang=0.0 if zc > 0 else 2.2, housing=False)
        for s in (-1, 1):
            outrigger(g, s)
        _TRI.append(('jacks+outriggers', g.tris() - t0))
        counted(g, steering)
        counted(g, drawbar)
        counted(g, travel_lock)
        levels(g)
        counted(g, ground)


def beam(g):
    """Orta kutu kiriş: üst ve alt başlık, gövde berkitmeleri; altında söndürücü kapakları (ru.wiki: kiriş içinde dönüşümü
    kolaylaştıran amortisörler)."""
    z1 = AZ - 0.10
    # Gövdenin üst yüzü yok: ortası tabla altı gövdesinin içinde kalır, dışarıda üst başlık levhaları örter (başlığın altındaki
    # gizli yüz kara pişip uzak görünüşte açığa çıkıyordu). Başlıklar bu yüzden düzey 0'da ve gövdenin içine 2 cm girer.
    boxr(Split(Drop(g, (0, 1, 0))), -FX, FX, FY0, FY1, -z1, z1, bev=0.006)
    for zs in (-1, 1):
        boxr(Split(g), -FX - 0.012, FX + 0.012, FY1, FY1 + 0.010, zs * 0.56, zs * z1)
    with g.lvl(1):
        for zs in (-1, 1):
            boxr(g, -FX - 0.012, FX + 0.012, FY0 - 0.010, FY0, zs * 0.42, zs * z1)
            for zc in (0.78, 0.98, 1.18):
                for s in (-1, 1):
                    boxr(g, s * FX, s * (FX + 0.012), FY0 + 0.01, FY1 - 0.01, zs * zc - 0.005, zs * zc + 0.005)
            boxr(g, -0.07, 0.07, FY0 - 0.035, FY0 - 0.010, zs * 0.70, zs * 1.05, bev=0.006)
    with g.lvl(2):
        for zs in (-1, 1):
            for s in (-1, 1):
                rivet_line(g, (s * (FX + 0.006), FY1 + 0.010, zs * 0.66), (s * (FX + 0.006), FY1 + 0.010, zs * (z1 - 0.04)), 8, (0, 1, 0), 0.006)
            bolt_line(g, (-0.05, FY0 - 0.035, zs * 0.74), (0.05, FY0 - 0.035, zs * 0.74), 2, (0, -1, 0), 0.016)
            bolt_line(g, (-0.05, FY0 - 0.035, zs * 1.01), (0.05, FY0 - 0.035, zs * 1.01), 2, (0, -1, 0), 0.016)


CAST_TOP = 0.43                      # uç dökümlerinin üstü (tablanın eteğinin altında)
HINGE = (0.28, 0.452, AZ + 0.06)     # yürüyüş desteğinin menteşesi (bacak gözü |x|, y, z; ref 01: dingilin üstünde)


def end_castings(g):
    """Uç dökümleri (ref 01, 02, 05): yan yüzlerde dingil borusunun iki yatağı (cıvatalı kapak), üstte döndürme mekanizmasının
    sonsuz vida kutusu ve kare uçlu mili, uçta kriko göbeği; arkada yürüyüş desteğinin menteşe kulakları ve çeki kancası (ref
    01), önde yanlarda çeki okunun göbekleri."""
    for zs in (-1, 1):
        poly = [(AZ - 0.13, FY0 + 0.02), (JZ - 0.16, FY0 + 0.02), (JZ - 0.07, 0.25), (JZ - 0.07, CAST_TOP - 0.01), (JZ - 0.10, CAST_TOP),
                (AZ - 0.10, CAST_TOP), (AZ - 0.13, CAST_TOP - 0.03)]
        if zs < 0:
            poly = [(-z, y) for (z, y) in poly][::-1]
        prism(Split(g), poly, -0.17, 0.17, 'zy', bev=0.012)
        # kriko göbeği ve gövdeye bağlayan dar boyun
        z_ = zs * JZ
        lathe(g, (0.0, 0.0, z_), 'y', [(0.0, 0.205), (0.068, 0.205), (0.075, 0.215), (0.075, 0.425), (0.068, 0.44), (0.0, 0.44)], n=24)
        boxr(g, -0.07, 0.07, 0.25, CAST_TOP - 0.02, min(z_, zs * (JZ - 0.075)), max(z_, zs * (JZ - 0.075)), bev=0.006)
        for s in (-1, 1):
            cyl(g, (s * 0.20, AY, zs * AZ), 0.085, 0.07, 'x', n=24)
            with g.lvl(1):
                cyl(g, (s * 0.238, AY, zs * AZ), 0.070, 0.008, 'x', n=20)
        # sonsuz vida kutusu (dingili döndürür; kare uçlu mil krank içindir)
        wz = zs * (AZ - 0.06)
        with g.lvl(1):
            boxr(g, -0.08, 0.08, CAST_TOP, CAST_TOP + 0.045, wz - 0.05, wz + 0.05, bev=0.008)
            cylp(g, (0.08, CAST_TOP + 0.024, wz), (0.13, CAST_TOP + 0.024, wz), 0.016, n=10)
            box(g, (0.142, CAST_TOP + 0.024, wz), (0.026, 0.024, 0.024), D, STEEL)
            for s in (-1, 1):
                boxr(g, s * 0.17, s * 0.182, 0.24, CAST_TOP - 0.02, zs * (AZ + 0.12), zs * (JZ - 0.14))
        with g.lvl(2):
            for s in (-1, 1):
                bolt_ring(g, (s * 0.242, AY, zs * AZ), (s, 0, 0), 0.056, 6, 0.014)
                bolt_line(g, (s * 0.182, 0.33, zs * (AZ + 0.15)), (s * 0.182, 0.33, zs * (JZ - 0.17)), 3, (s, 0, 0), 0.016)
            bolt_line(g, (-0.06, CAST_TOP + 0.045, wz), (0.06, CAST_TOP + 0.045, wz), 2, (0, 1, 0), 0.012)
            grease(g, (0.0, CAST_TOP + 0.045, wz + 0.03), (0, 1, 0))
        g.oil.append(((0.0, AY, zs * AZ), 0.10))
    # yürüyüş desteğinin menteşe kulakları (arka dökümün yanlarında)
    hx, hy, hz = HINGE
    for s in (-1, 1):
        prism(g, [(hz - 0.09, 0.30), (hz + 0.07, 0.30), (hz + 0.05, hy + 0.02), (hz + 0.02, hy + 0.035), (hz - 0.02, hy + 0.035),
                  (hz - 0.05, hy + 0.02)], s * 0.17, s * 0.25, 'zy', bev=0.006)
        with g.lvl(1):
            for zz in (hz - 0.07, hz + 0.05):
                prism(g, [(s * 0.17, 0.235), (s * 0.245, 0.30), (s * 0.17, 0.30)], zz - 0.005, zz + 0.005, 'xy')
    # arka çeki kancası (ref 01: kriko göbeğinin dışında)
    with g.at(Tr(0.0, 0.31, JZ + 0.075)):
        box(g, (0, 0, 0.02), (0.07, 0.07, 0.04), bev=0.006)
        sweep(g, [Vector((0, 0.0, 0.04)), Vector((0, 0.0, 0.10)), Vector((0, 0.035, 0.125)), Vector((0, 0.065, 0.105))],
              [(-0.016, -0.014), (0.016, -0.014), (0.016, 0.014), (-0.016, 0.014)], D, STEEL, up=(1, 0, 0))
        with g.lvl(1):
            lever(g, (0.0, 0.045, 0.045), (0.0, 0.07, 0.09), 0.008, col=D, cls=STEEL)
    # çeki okunun göbekleri (ön dökümün yanlarında)
    for s in (-1, 1):
        cyl(g, (s * 0.195, 0.33, -1.72), 0.045, 0.05, 'x', n=16)
        with g.lvl(2):
            hexnut(g, (s * 0.222, 0.33, -1.72), (s, 0, 0), 0.022)


def pan(g):
    """Tabla altı gövdesi: eğik yanlı sac kutu (ref 03, 05), üstünde sabit bilezik ve dış dişli çember (dönüş pinyonu
    tablada), yanlarında yan kolların menteşe yatakları."""
    hi = [(x, PAN, z) for (x, z) in rrect(-0.70, -0.60, 0.70, 0.60, 0.16, 4)]
    lo = [(x, FY0 + 0.02, z) for (x, z) in rrect(-0.42, -0.40, 0.42, 0.40, 0.10, 4)]
    loft(Split(g, 40), lo, hi)
    with g.lvl(1):
        poly = rrect(-0.70, -0.60, 0.70, 0.60, 0.16, 4)
        skirt(g, poly, PAN, PAN - 0.018)
        for zc in (-0.30, 0.30):
            for s in (-1, 1):
                prism(g, [(s * 0.42, FY0 + 0.03), (s * 0.69, PAN - 0.02), (s * 0.62, PAN - 0.02), (s * 0.42, FY0 + 0.10)],
                      zc - 0.005, zc + 0.005, 'xy')
    lathe(g, (0, 0, 0), 'y', [(0.40, PAN), (0.47, PAN), (0.47, PAN + 0.032), (0.40, PAN + 0.032)], D, STEEL, n=48, closed=True)
    gear_ring(g, (0, PAN + 0.016, 0), 'y', 0.50, 0.030, 56, 0.012, D, STEEL, inner=0.468, lvl=1)
    g.oil.append(((0.0, PAN + 0.02, 0.0), 0.5))
    for s in (-1, 1):
        for y in (0.17, 0.34):
            prism(g, [(s * 0.40, -0.13), (s * 0.58, -0.10), (s * 0.58, 0.10), (s * 0.40, 0.13)], y, y + 0.022, 'xz')
            cyl(g, (s * 0.56, y + 0.011, 0.0), 0.055, 0.022, 'y', n=18)


def axle(g, zc):
    """Dingil (ref 01, 03, 05): yataklarda dönen enine boru, uçlarında döküm göbek ve üçgen kol; kolun iki ucu tekerin iç
    yanındaki yay kolonunun başlığını ve dibini tutar, teker milinin yuvası kolonun dikmesi üstünde kayar, helezon yay başlıkla
    yuva arasında. Bütün takım yürüyüş duruşunda (kolon dik) kurulup dingille ARM kadar döndürülür."""
    sy, sz = SPIN
    with g.at(Tr(0.0, AY, zc) @ Rx(-ARM)):
        for s in (-1, 1):
            cylp(g, (s * 0.165, 0, 0), (s * 0.55, 0, 0), 0.055, n=18)
            cyl(g, (s * 0.585, 0, 0), 0.075, 0.08, 'x', n=20)
            with g.lvl(1):
                cyl(g, (s * 0.30, 0, 0), 0.062, 0.035, 'x', n=18)
                cyl(g, (s * 0.629, 0, 0), 0.050, 0.010, 'x', n=16)
            # üçgen kol: göbekten kolonun başlığına ve dibine iki dökme kol
            x = s * COLX
            bar(g, (x, 0.02, 0.03), (x, COLTOP - 0.012, sz - 0.02), 0.036, 0.052, bev=0.008)
            bar(g, (x, -0.02, 0.03), (x, COLBOT + 0.012, sz - 0.02), 0.036, 0.046, bev=0.008)
            # kolonun başlığı, dibi, dikmesi ve kayan yuva uzak görünüşte yok (birkaç piksel; seyreltmede dikene dönüyordu)
            with g.lvl(1):
                cyl(g, (x, COLTOP, sz), 0.054, 0.034, 'y', n=20, bev=0.004)
                cyl(g, (x, COLBOT, sz), 0.046, 0.030, 'y', n=18, bev=0.004)
                cylp(g, (x, COLBOT + 0.01, sz), (x, COLTOP - 0.01, sz), 0.019, BRIGHT_C, BRIGHT, n=12)
                cylp(g, (x, sy - 0.055, sz), (x, sy + 0.050, sz), 0.042, n=18)
            # teker mili, yay
            cylp(g, (x + s * 0.035, sy, sz), (s * 0.66, sy, sz), 0.046, n=18)
            cylp(g, (s * 0.66, sy, sz), (s * 0.76, sy, sz), 0.035, D, STEEL, n=14)
            with g.lvl(1):
                spring(g, (x, sy + 0.052, sz), (x, COLTOP - 0.018, sz), 0.036, 0.0075, 5.5, D, STEEL, n=4)
                cyl(g, (x, sy + 0.056, sz), 0.046, 0.008, 'y', n=16)
                cyl(g, (x, COLTOP - 0.021, sz), 0.046, 0.008, 'y', n=16)
                cylp(g, (x, COLBOT - 0.015, sz), (x, COLBOT - 0.035, sz), 0.016, D, STEEL, n=6)
            with g.lvl(2):
                hexnut(g, (x, COLTOP + 0.017, sz), (0, 1, 0), 0.020)
                for k in range(3):
                    a = 2 * math.pi * k / 3 + 0.4
                    hexnut(g, (x + 0.034 * math.cos(a), COLTOP + 0.017, sz + 0.034 * math.sin(a)), (0, 1, 0), 0.011)
                grease(g, (x + s * 0.04, sy + 0.02, sz), (s, 0, 0))
                grease(g, (s * 0.585, 0.075, 0.0), (0, 1, 0))
            g.oil.append(((s * 0.56, AY, zc), 0.06))
    # yağ: kayan yuvaların dünya yeri
    for s in (-1, 1):
        dy, dz = turned(sy, sz)
        g.oil.append(((s * COLX, AY + dy, zc + dz), 0.07))


def wheel61(g, c, s, brake=False):
    """GAZ-AA tekeri: pres çelik disk (dışa çanaklı, 5 delik, 5 somun), süngerli GK lastik (baklava dişli); mili x'te, s dış
    yüzün yönü. Arka tekerlerde iç yüzde fren kampanası."""
    c = Vector(c)
    wc = (c.x, c.y, c.z, WR)
    # lastik, jant ve disk tam döner yüzey (bitişik): yay parçalarının kopuk kenarları seyreltmede kayıyor, orta görünüşte
    # lastikte ince çatlak, uzak görünüşte diskte yıldız biçimli delik açıyordu (ilk pişirme)
    prof = [(0.262, -0.078), (0.37, -0.086), (0.405, -0.078), (WR, -0.056), (WR, 0.056), (0.405, 0.078), (0.37, 0.086), (0.262, 0.078)]
    lathe(g, c, 'x', prof, RUBBER_C, RUBBER, n=32, pat=P_TYRE, wc=wc)
    with g.at(Tr(*c) @ Sc(s, 1, 1)):
        lathe(g, (0, 0, 0), 'x', [(0.272, -0.077), (0.262, -0.081), (0.247, -0.064), (0.243, -0.03), (0.243, 0.03), (0.247, 0.064),
                                   (0.262, 0.081), (0.272, 0.077)], n=32)
        lathe(Split(g), (0, 0, 0), 'x', [(0.245, -0.010), (0.205, 0.004), (0.160, 0.032), (0.105, 0.046), (0.088, 0.050),
                                          (0.088, 0.040), (0.105, 0.036), (0.160, 0.022), (0.205, -0.006), (0.245, -0.020)],
              n=24, closed=True)
        cyl(g, (0.072, 0, 0), 0.066, 0.06, 'x', n=20)
        lathe(g, (0, 0, 0), 'x', [(0.048, 0.10), (0.046, 0.118), (0.032, 0.130), (0.0, 0.134)], n=16)
        with g.lvl(1):
            for k in range(5):
                a = 2 * math.pi * (k + 0.5) / 5
                cyl(g, (0.024, 0.175 * math.sin(a), 0.175 * math.cos(a)), 0.026, 0.010, 'x', BLACK_C, BLACK, n=10)
            if brake:
                cyl(g, (-0.07, 0, 0), 0.19, 0.08, 'x', n=28)
                cyl(g, (-0.115, 0, 0), 0.20, 0.010, 'x', n=28)
                box(g, (-0.12, 0.13, 0.0), (0.03, 0.05, 0.05), D, STEEL)
            else:
                cyl(g, (-0.06, 0, 0), 0.12, 0.06, 'x', n=22)
        with g.lvl(2):
            for k in range(5):
                a = 2 * math.pi * k / 5
                hexnut(g, (0.040, 0.112 * math.sin(a), 0.112 * math.cos(a)), (1, 0, 0), 0.022, washer=False)


def jack61(g, x, z, y0, y1, foot=0.15, ang=0.0, housing=True):
    """Vidalı kriko: çanaklı ayak tablası (beş delikli, mafsallı; ref 02), dişli mil, kovan (y0..y1), üstte T kol. housing=False:
    kovan dökümün göbeğidir (uç krikoları), yalnız altında kılavuz somunu."""
    lathe(g, (x, 0, z), 'y', [(0.0, 0.0), (foot, 0.0), (foot, 0.012), (foot * 0.96, 0.020), (foot * 0.55, 0.036), (0.052, 0.050),
                              (0.042, 0.076), (0.0, 0.076)], n=24)
    with g.lvl(1):
        for k in range(5):
            a = 2 * math.pi * (k + 0.5) / 5
            r = foot * 0.70
            cyl(g, (x + r * math.cos(a), 0.0255, z + r * math.sin(a)), 0.020, 0.004, 'y', 0x1C1A17, BLACK, n=10)
    with g.lvl(1):
        sphere(g, (x, 0.092, z), 0.032, D, STEEL, n=12, m=6)
    cylp(g, (x, 0.092, z), (x, y0 + 0.05, z), 0.026, BRIGHT_C, BRIGHT, n=12, pat=P_THREAD)
    if housing:
        cylp(g, (x, y0, z), (x, y1, z), 0.050, n=18)
        cylp(g, (x, y0 - 0.012, z), (x, y0 + 0.03, z), 0.060, n=18)
    else:
        lathe(g, (x, 0, z), 'y', [(0.0, y0 - 0.012), (0.048, y0 - 0.012), (0.054, y0 - 0.004), (0.054, y0 + 0.006), (0.0, y0 + 0.006)], n=6)
    with g.at(Tr(x, y1, z) @ Ry(ang)), g.lvl(1):
        cyl(g, (0, 0.022, 0), 0.034, 0.044, 'y', n=14)
        cylp(g, (-0.15, 0.040, 0), (0.15, 0.040, 0), 0.011, D, STEEL, n=8)
        for e in (-1, 1):
            sphere(g, (e * 0.158, 0.040, 0), 0.018, BLACK_C, BLACK, n=10, m=5)
    with g.lvl(2):
        grease(g, (x + 0.05, y1 - 0.05, z), (1, 0, 0))
    g.oil.append(((x, 0.12, z), 0.05))


def outrigger(g, s):
    """Yan kol: gövdenin yanındaki menteşede dikey pim, gövdesi hafifletme delikli kutu kiriş (ateşte dik açıyla açık), ucunda
    kriko kovanı ve T kollu kriko; yaylı kilit pimi."""
    xa, xb = sorted((s * 0.56, s * (OX - 0.02)))
    zw = 0.07
    gs = Split(g)
    boxr(gs, xa, xb, 0.320, 0.332, -zw, zw)
    boxr(gs, xa, xb, 0.150, 0.162, -zw, zw)
    holes = [circle(s * xc, 0.241, 0.042, 14) for xc in (0.82, 1.06, 1.30)]
    for zz in (-zw, zw - 0.010):
        plate(gs, [(xa, 0.150), (xb, 0.150), (xb, 0.332), (xa, 0.332)], holes, zz, zz + 0.010, 'xy')
    cyl(g, (s * 0.56, 0.255, 0.0), 0.05, 0.13, 'y', n=18)
    cylp(g, (s * 0.56, 0.15, 0.0), (s * 0.56, 0.385, 0.0), 0.016, STEEL_C, STEEL, n=10, lvl=1)
    cyl(g, (s * OX, 0.25, 0.0), 0.075, 0.20, 'y', n=20)
    jack61(g, s * OX, 0.0, 0.30, 0.56, foot=0.15, ang=(0.3 if s > 0 else 3.4))
    with g.lvl(1):
        box(g, (s * 0.70, 0.352, 0.0), (0.08, 0.04, 0.06), bev=0.006)
        cylp(g, (s * 0.70, 0.372, 0.0), (s * 0.70, 0.40, 0.0), 0.010, STEEL_C, STEEL, n=8)
        torus(g, (s * 0.70, 0.41, 0.0), 'z', 0.016, 0.004, STEEL_C, STEEL, n=12, m=5)
        boxr(g, xb - 0.012 if s > 0 else xa, xb if s > 0 else xa + 0.012, 0.15, 0.332, -zw, zw)
        for zz in (-1, 1):
            prism(g, [(s * (OX - 0.08), 0.33), (s * (OX - 0.30), 0.33), (s * (OX - 0.08), 0.50)], zz * 0.045 - 0.005, zz * 0.045 + 0.005, 'xy')
    with g.lvl(2):
        bolt_line(g, (s * 0.82, 0.332, 0.05), (s * 1.30, 0.332, 0.05), 4, (0, 1, 0), 0.016)
        bolt_line(g, (s * 0.82, 0.332, -0.05), (s * 1.30, 0.332, -0.05), 4, (0, 1, 0), 0.016)
        hexnut(g, (s * 0.56, 0.392, 0.0), (0, 1, 0), 0.026)


TIE = (0.50, -0.25, 0.40)             # ön dingilin rot uçları (yürüyüş duruşunda boruya göre |x|, dy, dz)


def steering(g):
    """Ön dingil: tekerler kolonun dikmesi çevresinde döner (kayan yuvanın arka yanında rot kolu), iki kol arasında rot; sol
    rot kolundan çeki okunun başına bağlantı kolu (çeki oku dönünce tekerler döner). Bütünü düzey 1'de (uzak görünüşte yok)."""
    with g.lvl(1):
        _steering(g)


def _steering(g):
    zc = -AZ
    tx, ty, tz = TIE
    with g.at(Tr(0.0, AY, zc) @ Rx(-ARM)):
        sy, sz = SPIN
        for s in (-1, 1):
            p0 = Vector((s * (COLX - 0.03), sy - 0.03, sz + 0.035))
            p1 = Vector((s * tx, ty, tz))
            bar(g, p0, p1, 0.022, 0.030, bev=0.005)
            sphere(g, p1, 0.022, D, STEEL, n=10, m=5)
            with g.lvl(2):
                grease(g, p1 + Vector((0, 0.022, 0)), (0, 1, 0))
        cylp(g, (-tx, ty, tz), (tx, ty, tz), 0.014, n=8)
        with g.lvl(1):
            for s in (-1, 1):
                cylp(g, (s * (tx - 0.09), ty, tz), (s * (tx - 0.03), ty, tz), 0.019, n=10)
        a = g.world((tx, ty, tz))
    head = Vector((0.0, 0.16, -2.50))
    with g.lvl(1):
        tube_segs(g, [a, Vector((0.40, 0.48, -1.55)), Vector((0.30, 0.40, -2.0)), head + Vector((0.02, 0.08, 0.08))], 0.012, None, PAINT, n=8)
        box(g, head + Vector((0.0, 0.065, 0.075)), (0.03, 0.03, 0.04), bev=0.004)


def drawbar(g):
    """Çeki oku (-z ucu): ön dökümün yanlarındaki göbeklerden iki kollu A çerçeve, başlık dökümü, yerde yatan çeki gözü;
    başlıkta yukarı katlı destek ayağı, fren kablosu."""
    head = Vector((0.0, 0.16, -2.50))
    for s in (-1, 1):
        p0 = Vector((s * 0.215, 0.33, -1.72))
        tube_segs(g, [p0, Vector((s * 0.235, 0.29, -1.98)), Vector((s * 0.15, 0.21, -2.30)), head + Vector((s * 0.04, 0.0, 0.04))], 0.030,
                  None, PAINT, n=12)
    box(g, head, (0.12, 0.10, 0.16), bev=0.02)
    tip = Vector((0.0, 0.065, -2.88))
    cylp(g, head + Vector((0, -0.02, -0.06)), tip, 0.036, n=14, r2=0.032)
    u = (tip - head).normalized()
    eye = tip + u * 0.085
    tilt = math.atan2(-u.y, -u.z)
    with g.lvl(1):
        torus(g, eye, 'y', 0.060, 0.022, n=24, m=8, M=Rx(-tilt))
        cylp(g, head + Vector((0, 0.05, 0.0)), head + Vector((0, 0.10, 0.30)), 0.020, n=10)
        sphere(g, head + Vector((0, 0.10, 0.30)), 0.03, D, STEEL, n=10, m=5)
        tube_segs(g, [head + Vector((-0.06, 0.03, 0.05)), Vector((-0.20, 0.28, -2.05)), Vector((-0.24, 0.34, -1.90)), Vector((-0.176, 0.37, -1.82))],
                  0.007, BLACK_C, RUBBER, n=6)
        box(g, (-0.174, 0.37, -1.82), (0.008, 0.03, 0.03), D, STEEL)
    with g.lvl(2):
        hexnut(g, head + Vector((0, 0.05, 0)), (0, 1, 0), 0.03)
        bolt_line(g, head + Vector((0.061, -0.02, -0.05)), head + Vector((0.061, -0.02, 0.05)), 2, (1, 0, 0), 0.016)
        bolt_line(g, head + Vector((-0.061, -0.02, -0.05)), head + Vector((-0.061, -0.02, 0.05)), 2, (-1, 0, 0), 0.016)


LADDER = 1.0                          # yürüyüş desteğinin boyu (ref 01)
LADDER_TRAVEL = 48.0                  # yürüyüşte yataydan açısı, tablaya doğru eğik (ref 01)


def travel_lock(g):
    """Yürüyüş desteği (+z ucu; ref 01–04): arka uç dökümünün yanlarındaki kulaklarda menteşeli merdiven biçimli çerçeve, iki
    bacak, üç basamak, altta menteşe borusu; tepede keçe astarlı namlu kelepçesi (üst yarısı menteşeli). Yürüyüşte tablaya doğru
    eğik durup namlu boynunu tutar; ateşte dışa yatırılmış, yatay, orta basamağı arka krikonun göbeğine dayalı (kılavuz yalnız
    "geriye yatırılır" diyor; yatış açısı tahmin). Yerde yatan ince borular: bütünü düzey 1'de."""
    with g.lvl(1):
        _travel_lock(g)


def _travel_lock(g):
    hx, hy, hz = HINGE
    tip = Vector((0.12, hy, hz + LADDER))
    legs = []
    for s in (-1, 1):
        a = Vector((s * hx, hy, hz))
        b = Vector((s * tip.x, hy, tip.z))
        legs.append((a, b))
        tube_segs(g, [a, b], 0.022, None, PAINT, n=10)
        cyl(g, a, 0.028, 0.05, 'x', n=14)
        with g.lvl(2):
            grease(g, a + Vector((0, 0.028, 0)), (0, 1, 0))
    cylp(g, (-hx - 0.025, hy, hz), (hx + 0.025, hy, hz), 0.014, n=10)
    with g.lvl(1):
        for t in (0.25, 0.50, 0.75):
            cylp(g, legs[0][0].lerp(legs[0][1], t), legs[1][0].lerp(legs[1][1], t), 0.013, n=8)
        cylp(g, (-tip.x, hy, tip.z), (tip.x, hy, tip.z), 0.016, n=10)
    # kelepçe: yürüyüş duruşunda (merdiven LADDER_TRAVEL eğik) yerel z namlu ekseni, yerel +y açık yan; merdivenle birlikte
    # 180 - LADDER_TRAVEL derece dışa döner
    rot = math.radians(180.0 - LADDER_TRAVEL)
    up = Vector((0.0, math.cos(rot), math.sin(rot)))          # yürüyüşteki "yukarı" ateş duruşunda
    cc = Vector((0.0, hy, tip.z)) + up * 0.10
    box(g, Vector((0.0, hy, tip.z)) + up * 0.035, (0.05, 0.05, 0.05), M=Rx(rot))
    with g.at(Tr(*cc) @ Rx(rot)):
        lathe(g, (0, 0, 0), 'z', [(0.060, -0.04), (0.078, -0.04), (0.078, 0.04), (0.060, 0.04)], None, PAINT, n=14, closed=True,
              a0=math.pi, a1=2 * math.pi)
        with g.lvl(1):
            lathe(g, (0, 0, 0), 'z', [(0.054, -0.036), (0.060, -0.036), (0.060, 0.036), (0.054, 0.036)], LEATHER_C, LEATHER, n=12, closed=True,
                  a0=math.pi, a1=2 * math.pi)
            # üst yarı: +x'teki menteşe çevresinde 130° açık
            lathe(g, (0, 0, 0), 'z', [(0.062, -0.034), (0.076, -0.034), (0.076, 0.034), (0.062, 0.034)], None, PAINT, n=12, closed=True,
                  a0=0.0, a1=math.pi, M=Tr(0.078, 0, 0) @ Ry(math.radians(-130)) @ Tr(-0.078, 0, 0))
            hinge(g, (0.078, 0.0, 0.0), (0, 0, 1), 0.010, 0.07, knuckles=3)
            lever(g, (-0.082, 0.0, 0.01), (-0.15, 0.02, 0.06), 0.008, knob=0.015, col=None, cls=PAINT)


def levels(g):
    """Su terazileri (ru.wiki: dört kriko ve terazilerle terazilenir): iki uç dökümünün üstünde, boyuna ve enine."""
    with g.lvl(1):
        for (c, ax) in (((0.11, CAST_TOP + 0.008, AZ + 0.20), 'z'), ((-0.11, CAST_TOP + 0.008, -(AZ + 0.20)), 'x')):
            box(g, c, (0.028, 0.016, 0.10) if ax == 'z' else (0.10, 0.016, 0.028), D, STEEL, bev=0.003)
            cyl(g, Vector(c) + Vector((0, 0.009, 0)), 0.006, 0.07, ax, GLASS_C, GLASS, n=8)


def crate61(g, c, s, ry=0.0, col=WOOD_C):
    """Kapalı ahşap tarak sandığı (kitin crate()'i gibi: kalaslar, çelik köşe ve şeritler, ip tutamaklar). Gövdenin kapak altında
    kalan üst yüzü ve kapağın gövdeye oturan alt yüzü yok (ikisi AO'da kara pişiyor, kapak seyreltmede çökünce kara yüz orta ve
    uzak görünüşte açığa çıkıyordu); kapak ve şeritler keskin kenarlarından kopuk."""
    sx, sy, sz = s
    with g.at(Tr(*c) @ Ry(ry)):
        box(Drop(g, (0, 1, 0)), (0, sy / 2, 0), (sx, sy, sz), col, WOOD, bev=0.006, pat=P_PLANK)
        box(Split(Drop(g, (0, -1, 0))), (0, sy + 0.008, 0), (sx + 0.012, 0.016, sz + 0.012), col, WOOD, bev=0.004, pat=P_PLANK)
        with g.lvl(1):
            for x in (-1, 1):
                for z in (-1, 1):
                    box(g, (x * (sx / 2 - 0.01), sy / 2, z * (sz / 2 - 0.01)), (0.028, sy * 0.98, 0.028), STEEL_C, STEEL, bev=0.003)
            for z in (-1, 1):
                for yy in (0.25, 0.78):
                    box(Split(g), (0, sy * yy, z * (sz / 2 + 0.003)), (sx * 1.0, 0.03, 0.006), STEEL_C, STEEL)
            for x in (-1, 1):
                tube(g, [(x * (sx / 2 + 0.005), sy * 0.6, -sz * 0.18), (x * (sx / 2 + 0.03), sy * 0.52, -sz * 0.1),
                         (x * (sx / 2 + 0.03), sy * 0.52, sz * 0.1), (x * (sx / 2 + 0.005), sy * 0.6, sz * 0.18)], 0.008, ROPE_C, ROPE, n=6, lvl=2)


def open_crate(g, s):
    """Kapağı açık ahşap sandık (yerel: taban ortası başlangıçta): taban, dört duvar, çelik köşeler, ip tutamaklar (aa57)."""
    sx, sy, sz = s
    t = 0.016
    gs = Split(g)
    boxr(gs, -sx / 2, sx / 2, 0.0, 0.018, -sz / 2, sz / 2, WOOD_C, WOOD, pat=P_PLANK)
    for zz in (-1, 1):
        boxr(gs, -sx / 2, sx / 2, 0.0, sy, zz * sz / 2 - t / 2, zz * sz / 2 + t / 2, WOOD_C, WOOD, pat=P_PLANK)
    for xx in (-1, 1):
        boxr(gs, xx * sx / 2 - t / 2, xx * sx / 2 + t / 2, 0.0, sy, -sz / 2, sz / 2, WOOD_C, WOOD, pat=P_PLANK)
    with g.lvl(1):
        for x in (-1, 1):
            for z in (-1, 1):
                # köşe demirleri duvarın dış yüzünden 1 mm taşar (aynı düzlemde kalınca yüzler titreşiyordu)
                box(g, (x * (sx / 2 - 0.003), sy / 2, z * (sz / 2 - 0.003)), (0.024, sy * 0.98, 0.024), STEEL_C, STEEL)
            tube_segs(g, [(x * (sx / 2 + 0.008), sy * 0.6, -sz * 0.18), (x * (sx / 2 + 0.03), sy * 0.52, -sz * 0.1),
                          (x * (sx / 2 + 0.03), sy * 0.52, sz * 0.1), (x * (sx / 2 + 0.008), sy * 0.6, sz * 0.18)], 0.008, ROPE_C, ROPE, n=6, lvl=2)


def ground(g):
    """Yerde: iki tarak sandığı (biri açık, içinde dolu tarak; kapalının üstünde bir dolu tarak), boş taraklar, oluktan düşen
    boş kovanlar (tablanın önünde yerde ve kirişin üstünde)."""
    cs = (0.46, 0.26, 0.46)                 # iç boy 0,43: 0,408'lik fişek sığar
    with g.lvl(0):
        crate61(g, (-1.30, 0, -0.80), cs, ry=-0.25)
    with g.at(Tr(-1.30, cs[1] + 0.016, -0.80) @ Ry(-0.25 + math.pi / 2)):
        clip37(g, (-0.116, 0.0315, -0.204), (0, 0, 1), (1, 0, 0), lvl=1, nr=8)
    with g.at(Tr(1.28, 0, -0.86) @ Ry(0.30)):
        open_crate(g, cs)
        clip37(g, (-0.116, 0.050, -0.205), (0, 0, 1), (1, 0, 0), lvl=1, nr=8)
        # kapak: arka duvarın üst kenarına yaslı (iç yüzü kenara değer, alt ucu yerde)
        t = 0.30
        L = cs[2] + 0.012
        zb = cs[2] / 2 + 0.008 + cs[1] * math.tan(t)
        with g.lvl(1):
            # keskin kenarlarından kopuk: 16 mm'lik kapalı levha orta görünüşte tek düzleme çöküp kayboluyordu
            box(Split(g), (0, L / 2 * math.cos(t) + 0.008 * math.sin(t), zb - L / 2 * math.sin(t) + 0.008 * math.cos(t)), (cs[0] + 0.012, 0.016, L),
                WOOD_C, WOOD, pat=P_PLANK, M=Rx(math.pi / 2 - t))
    for (x, z, a) in ((1.55, -0.55, 0.5), (1.85, -0.62, 2.0), (-1.70, -0.30, 1.1), (-0.42, -1.05, 2.6)):
        with g.at(Tr(x, 0.0, z) @ Ry(a)):
            clip37(g, (-0.116, 0.031, -0.02), (0, 0, 1), (1, 0, 0), rounds=False, lvl=1)
    k = 0
    tries = 0
    while k < 10 and tries < 400:
        tries += 1
        x = rnd.uniform(-0.62, 0.58)
        z = rnd.uniform(0.98, 1.70)
        if abs(x) < FX + 0.05 or abs(abs(x) - WX) < 0.22:
            continue
        a = rnd.uniform(0, 2 * math.pi)
        round37(g, (x, 0.0285, z), (math.cos(a), -0.03, math.sin(a)), spent=True, lvl=1 if k < 5 else 2, n=8)
        k += 1
    for (x, z, a) in ((-0.05, 1.02, 0.4), (0.06, 1.16, 2.9), (-0.02, 1.34, 1.9)):
        round37(g, (x, FY1 + 0.010 + 0.0285, z), (math.cos(a), -0.03, math.sin(a)), spent=True, lvl=1, n=8)


# ================================================================ dönen kısım
DECK_POLY = [(DECK_R * math.cos(2 * math.pi * k / 56), DECK_R * math.sin(2 * math.pi * k / 56)) for k in range(56)]


def yaw(g):
    with g.part('yaw'):
        counted(g, deck)
        for s in (-1, 1):
            counted(g, cheek, s)
        counted(g, trays)
        counted(g, left_station)
        counted(g, right_station)
        counted(g, seats)
        counted(g, equilibrators)
        counted(g, yaw_misc)


def deck(g):
    """Tabla: kabartmalı sac (kabartmalar dokuda), kıvrık etek, alttan kaburgalar, üst bilezik; önde boş kovan oluğu."""
    plate(Split(g), DECK_POLY, [], DECK - 0.008, DECK, 'xz')
    skirt(g, DECK_POLY, DECK, DECK - 0.030)
    lathe(g, (0, 0, 0), 'y', [(0.38, PAN + 0.034), (0.46, PAN + 0.034), (0.46, DECK - 0.008), (0.38, DECK - 0.008)], D, STEEL, n=48, closed=True)
    with g.lvl(1):
        for k in range(12):
            a = math.radians(15 + 30 * k)
            r0, r1 = 0.47, DECK_R - 0.012
            rm = (r0 + r1) / 2
            # kaburgaların altı sabit dişli çemberin ve bileziğin üstünün (0,461–0,462) 6 mm üstünde
            box(g, (rm * math.cos(a), DECK - 0.020, rm * math.sin(a)), (0.010, 0.024, r1 - r0), M=Ry(math.pi / 2 - a))
    with g.lvl(2):
        for k in range(0, 56, 4):
            x, z = DECK_POLY[k]
            hexnut(g, (x * 0.965, DECK, z * 0.965), (0, 1, 0), 0.014, washer=False)
        bolt_ring(g, (0, DECK, 0), (0, 1, 0), 0.42, 14, 0.018)
    gs = Split(g)
    hw = 0.042
    z0, z1 = 0.08, DECK_R - 0.01
    boxr(gs, CHX - hw, CHX + hw, DECK, DECK + 0.004, z0, z1)
    for e in (-1, 1):
        boxr(gs, CHX + e * hw - 0.002, CHX + e * hw + 0.002, DECK, DECK + 0.036, z0, z1)
    with g.lvl(1):
        boxr(g, CHX - hw - 0.002, CHX + hw + 0.002, DECK, DECK + 0.036, z0 - 0.004, z0)
    lathe(g, (0, 0, 0), 'y', [(0.0, DECK + 0.006), (0.05, DECK + 0.006), (0.065, DECK + 0.002), (0.07, DECK), (0.0, DECK)], n=20)
    g.oil.append(((0.0, DECK, -0.40), 0.25))


CHEEK_F0, CHEEK_F1 = (0.40, DECK), (0.36, 0.66)   # yanağın ön kenarının alt düz parçası (boyunduruk buna cıvatalı)


def cheek_front(y):
    """Ön flanşın ön yüzünün y'deki z'si (alt düz parça)."""
    (za, ya), (zb, yb) = CHEEK_F0, CHEEK_F1
    d = Vector((0.0, yb - ya, zb - za)).normalized()
    return za + (zb - za) * (y - ya) / (yb - ya) + 0.006 / abs(d.y)


def cheek_outline():
    pts = [(-0.42, DECK), CHEEK_F0, CHEEK_F1, (0.315, 0.745), (0.20, 0.83), (0.07, 0.92), (0.0, 0.99)]
    pts += arc(TZ, TY, 0.105, -35, 150, 14)
    pts += [(-0.33, 0.97), (-0.42, 0.82)]
    return pts


def cheek(g, s):
    """Yanak levhası: ön ve arka kenarda flanş, hafifletme deliği (kenarı bombeli), muylu göbeği ve dışta yatak kapağı, dikey
    berkitme, tabla köşebendi (ref 04, 05, 09); solda künye levhası."""
    out = cheek_outline()
    hole = ellipse(-0.13, 0.74, 0.12, 0.085, 18)
    xm = s * (CH0 + CH1) / 2
    plate(Split(g), out, [hole], xm - 0.008, xm + 0.008, 'zy')
    front = out[1:7]
    rear = out[-2:] + [out[0]]
    xo = s * (CH1 + 0.030)
    edge_band(Split(g), front, s * CH0, xo, 0.012, lvl=0)
    edge_band(Split(g), rear, s * CH0, xo, 0.012, lvl=0)
    with g.lvl(1):
        edge_band(g, hole + hole[:1], s * (CH0 - 0.006), s * (CH1 + 0.006), 0.006, lvl=1, bead=True)
        boxr(g, min(xm, s * (CH1 + 0.025)), max(xm, s * (CH1 + 0.025)), DECK + 0.01, 0.92, 0.02 - 0.006, 0.02 + 0.006)
    cyl(g, (s * (CH0 + CH1) / 2, TY, TZ), 0.112, CH1 - CH0 + 0.030, 'x', n=28)
    cyl(g, (s * (CH1 + 0.025), TY, TZ), 0.088, 0.020, 'x', n=24)
    boxr(g, s * (CH0 - 0.04), s * (CH1 + 0.05), DECK, DECK + 0.012, -0.40, 0.38)
    with g.lvl(2):
        bolt_ring(g, (s * (CH1 + 0.035), TY, TZ), (s, 0, 0), 0.066, 6, 0.017)
        grease(g, (s * (CH1 + 0.035), TY + 0.03, TZ), (s, 0, 0))
        bolt_line(g, (s * (CH1 + 0.03), DECK + 0.012, -0.34), (s * (CH1 + 0.03), DECK + 0.012, 0.33), 6, (0, 1, 0), 0.016)
        bolt_line(g, (s * (CH0 - 0.025), DECK + 0.012, -0.34), (s * (CH0 - 0.025), DECK + 0.012, 0.33), 6, (0, 1, 0), 0.016)
        if s > 0:
            tag1(g, (s * (CH1 + 0.001), 0.62, -0.28), (s, 0, 0), (0, 1, 0), 0.10, 0.06)
    g.oil.append(((s * CH1, TY, TZ), 0.10))


def tray(g, xc, w, z0, z1, pedal=False):
    """Ayak tepsisi: tablanın ön kenarında öne doğru kalkan bükük levha, iki yan kulak (ref 05, 09). pedal: ayak ateşleme
    pedalı (yuvarlak taban, kırmızı çevre; ref 09)."""
    L = z1 - z0
    prof = [(z0, DECK), (z0 + 0.34 * L, DECK + 0.004), (z0 + 0.62 * L, DECK + 0.025), (z0 + 0.84 * L, DECK + 0.058), (z1, DECK + 0.10)]
    for (za, ya), (zb, yb) in zip(prof[:-1], prof[1:]):
        M, Lk = look(Vector((xc, ya + 0.003, za)), Vector((xc, yb + 0.003, zb)))
        with g.at(M):
            box(Split(g), (0, 0, Lk / 2), (w, 0.006, Lk + 0.004))
    with g.lvl(1):
        for e in (-1, 1):
            prism(g, [(z0 + 0.5 * L, DECK), (z1, DECK), (z1, DECK + 0.10)], xc + e * w / 2 - 0.003, xc + e * w / 2 + 0.003, 'zy')
    if pedal:
        pc = Vector((xc - 0.03, DECK + 0.008, z0 + 0.08))
        cylp(g, pc - Vector((0, 0.004, 0)), pc + Vector((0, 0.024, 0)), 0.012, D, STEEL, n=10)
        cyl(g, pc + Vector((0, 0.030, 0)), 0.036, 0.012, 'y', n=20, bev=0.003)
        with g.lvl(1):
            torus(g, pc + Vector((0, 0.004, 0)), 'y', 0.050, 0.006, RED, PAINT, n=24, m=5)
            cyl(g, pc + Vector((0, 0.0365, 0)), 0.030, 0.002, 'y', BLACK_C, RUBBER, n=20, pat=P_KNURL)


def trays(g):
    with g.lvl(1):                       # 6 mm sac, tablaya yatık: uzak görünüşte tablanın kendisi yeter
        tray(g, 0.40, 0.30, 0.52, 0.80, pedal=True)
        tray(g, -0.46, 0.30, 0.52, 0.76)


def column_base(g, x, z, r):
    lathe(g, (x, DECK, z), 'y', [(0.0, 0.012), (r * 1.9, 0.012), (r * 1.9, 0.0), (0.0, 0.0)], n=20, closed=True)
    cylp(g, (x, DECK + 0.010, z), (x, DECK + 0.07, z), r * 1.35, n=18, r2=r * 1.05)
    with g.lvl(2):
        bolt_ring(g, (x, DECK + 0.012, z), (0, 1, 0), r * 1.6, 4, 0.014, a0=0.4)


def left_station(g):
    """Sol: yükseliş nişancısı (ref 01, 05, 10). Muylunun hizasında sütun; ortasında dişli kutusu, oradan sol yanağa yatay enine
    boru (içinde mil), yanağın dışında yatak göbeği, içinde pinyon; tepede başlık kutusu ve iki yanında ortak enine milde iki dik
    el çarkı; sütunun dibinde hızlı yükseliş pedalı (ru.wiki)."""
    x, z = EVX, EVZ
    column_base(g, x, z, 0.040)
    cylp(g, (x, DECK + 0.06, z), (x, EVH - 0.06, z), 0.040, n=18)
    # orta dişli kutusu ve enine boru
    box(g, (x - 0.005, PY, z), (0.12, 0.11, 0.12), bev=0.012)
    with g.lvl(1):
        cyl(g, (x - 0.005, PY, z + 0.064), 0.038, 0.008, 'z', n=16)
        cyl(g, (x + 0.058, PY, z), 0.036, 0.008, 'x', n=16)
    cylp(g, (x - 0.065, PY, PZ), (CH1 + 0.040, PY, PZ), 0.026, n=14)
    with g.lvl(1):
        for xx in (x - 0.078, CH1 + 0.052):
            cylp(g, (xx - 0.008, PY, PZ), (xx + 0.008, PY, PZ), 0.032, n=14)
    cylp(g, (CH1 - 0.002, PY, PZ), (CH1 + 0.040, PY, PZ), 0.048, n=20)
    with g.lvl(2):
        bolt_ring(g, (CH1 + 0.040, PY, PZ), (1, 0, 0), 0.038, 4, 0.010, a0=math.pi / 4)
        grease(g, (CH1 + 0.020, PY + 0.048, PZ), (0, 1, 0))
        bolt_ring(g, (x - 0.005, PY, z + 0.068), (0, 0, 1), 0.030, 4, 0.009, a0=math.pi / 4)
    # pinyon mili ve pinyon (yanağın içinde)
    with g.lvl(1):
        cylp(g, (SEC_X - 0.02, PY, PZ), (CH0 + 0.002, PY, PZ), 0.018, D, STEEL, n=12)
        gear_ring(g, (SEC_X, PY, PZ), 'x', PIN_R, 0.034, 16, 0.010, D, STEEL, inner=0.012)
    g.oil.append(((SEC_X, PY, PZ), 0.06))
    g.oil.append(((CH1 + 0.02, PY, PZ), 0.05))
    # başlık kutusu, ortak mil ve iki el çarkı (el çarkları uzak görünüşte yok: ince jant seyreltmede dikene dönüyordu)
    box(g, (x, EVH, z), (0.10, 0.13, 0.12), bev=0.014)
    with g.lvl(1):
        box(g, (x, EVH, z + 0.063), (0.075, 0.10, 0.006))
        cylp(g, (x - 0.12, EVH, z), (x + 0.12, EVH, z), 0.016, D, STEEL, n=12)
        for e in (-1, 1):
            handwheel(g, (x + e * 0.095, EVH, z), (e, 0, 0), 0.13, spokes=4)
    with g.lvl(2):
        bolt_line(g, (x - 0.03, EVH + 0.045, z + 0.066), (x + 0.03, EVH + 0.045, z + 0.066), 2, (0, 0, 1), 0.010)
        bolt_line(g, (x - 0.03, EVH - 0.045, z + 0.066), (x + 0.03, EVH - 0.045, z + 0.066), 2, (0, 0, 1), 0.010)
        grease(g, (x, EVH + 0.065, z), (0, 1, 0))
    with g.lvl(1):
        pv = Vector((x - 0.05, DECK + 0.035, z - 0.06))
        box(g, pv, (0.04, 0.03, 0.04), bev=0.004)
        lever(g, pv, pv + Vector((-0.03, 0.015, -0.17)), 0.010, col=None, cls=PAINT)
        box(g, pv + Vector((-0.03, 0.020, -0.18)), (0.07, 0.010, 0.09), bev=0.003, pat=P_TREAD)


def right_station(g):
    """Sağ: dönüş nişancısı. Sütun, yatay direksiyon çarkı (üç kollu, dik krank topuzu; ref 02, 03, 10), tabla altında dişli
    kutusu ve sabit çembere pinyon; sütunun dibinde pedal (ref 10)."""
    x, z = TVX, TVZ
    column_base(g, x, z, 0.044)
    cylp(g, (x, DECK + 0.06, z), (x, 0.955, z), 0.044, n=18)
    lathe(g, (x, 0, z), 'y', [(0.0, 0.990), (0.040, 0.990), (0.050, 0.975), (0.050, 0.945), (0.044, 0.94)], n=18)
    with g.lvl(1):
        lathe(g, (x, 0, z), 'y', [(0.044, 0.70), (0.056, 0.705), (0.056, 0.80), (0.044, 0.805)], n=18)
        handwheel(g, (x, 0.985, z), (0, 1, 0), 0.16, spokes=3)
        lever(g, (x + 0.05, 0.92, z), (x + 0.13, 0.88, z - 0.06), 0.008, knob=0.016, col=None, cls=PAINT)
        cyl(g, (x + 0.05, 0.92, z), 0.02, 0.03, 'x', n=12)
    r = math.hypot(x, z)
    ux, uz = x / r, z / r
    pr = 0.05
    rp = 0.50 + pr - 0.006
    px, pz = ux * rp, uz * rp
    # tabla altındaki dişli kutusu ve pinyon (eteğin içinde, uzak görünüşte yok)
    with g.lvl(1):
        with g.at(Ry(math.atan2(ux, uz))):
            boxr(g, -0.07, 0.07, PAN + 0.040, DECK - 0.008, rp - 0.06, r + 0.08, bev=0.008)
        gear_ring(g, (px, PAN + 0.016, pz), 'y', pr, 0.030, 8, 0.012, D, STEEL, inner=0.014)
        cylp(g, (px, PAN + 0.025, pz), (px, PAN + 0.045, pz), 0.02, D, STEEL, n=10)
    g.oil.append(((px, PAN + 0.02, pz), 0.08))
    with g.lvl(1):
        pv = Vector((x + 0.07, DECK + 0.03, z - 0.07))
        box(g, pv, (0.035, 0.03, 0.035), bev=0.004)
        lever(g, pv, pv + Vector((0.07, 0.02, -0.10)), 0.009, col=None, cls=PAINT)
        box(g, pv + Vector((0.075, 0.024, -0.11)), (0.08, 0.010, 0.06), bev=0.003, pat=P_TREAD)
    with g.lvl(2):
        grease(g, (x + 0.056, 0.75, z), (1, 0, 0))


def seats(g):
    """İki nişancı oturağı: pres sac, delikli çanak, kıvrık sırtlık ve taşıyıcı şeridi (ref 09, 10), dikmeli ve tabla ayaklı.
    Uzak görünüşte yok (on piksellik çanak; ince dikmesi ve sırtlık kolları seyreltmede dikene dönüyordu)."""
    for c in (SEAT_L, SEAT_R):
        seat(g, c, yaw=0.0, w=0.34, d=0.30, back=0.24, post=c[1] - DECK - 0.012, lvl=1)
        with g.lvl(1):
            lathe(g, (c[0], DECK, c[2]), 'y', [(0.0, 0.010), (0.07, 0.010), (0.07, 0.0), (0.0, 0.0)], n=16, closed=True)
            box(g, (c[0], c[1] + 0.07, c[2] - 0.155), (0.06, 0.16, 0.008), M=Rx(-0.18))
        with g.lvl(2):
            bolt_ring(g, (c[0], DECK + 0.010, c[2]), (0, 1, 0), 0.055, 4, 0.012, a0=0.4)


def equilibrators(g):
    """Denge kolonları (ru.wiki "Уравновешивающий механизм": yanaklar arasında iki yaylı kolon; ref 01, 03, 05, 07): beşiğin
    altında yan yana iki yay kovanı; kovan kanalı aralarından geçer. Arka uçları yanakların ön flanşlarına cıvatalı boyundurukta
    (eyerli, kelepçeli), ön kapakları tablanın ön kenarındaki ayaklarda. Fotoğraflarda 8° ile 80° arasında hep aynı duruşta,
    yani sabit; beşiğe bağlantıları görünmüyor ve modellenmedi."""
    (z0, y0), (z1, y1) = EQ0, EQ1
    u = Vector((0.0, y1 - y0, z1 - z0)).normalized()

    def on(x, z):
        return Vector((x, y0 + (y1 - y0) * (z - z0) / (z1 - z0), z))

    for s in (-1, 1):
        x = s * EQX
        A, B = on(x, z0), on(x, z1)
        cylp(g, A, B, EQR, n=18)
        # uç kapakları, flanş, eyer ve ayaklar düzey 1'de: uzak görünüşte yalnız kovanlar ve boyunduruk kalır
        with g.lvl(1):
            # arka uç: bilezik ve bombeli kapak, göbekte gres nipeli
            cylp(g, A - u * 0.016, A + u * 0.020, EQR + 0.004, n=18)
            lathe(g, A - u * 0.016, u, [(0.0, -0.032), (0.020, -0.032), (0.026, -0.026), (0.036, -0.014), (EQR, -0.004), (EQR + 0.004, 0.0)], n=18)
            # ön uç: flanş, bombeli kapak, dört cıvata (ref 05)
            cylp(g, B - u * 0.012, B + u * 0.004, 0.070, n=22)
            lathe(g, B + u * 0.004, u, [(0.056, 0.0), (0.056, 0.012), (0.046, 0.022), (0.022, 0.028), (0.0, 0.029)], n=20)
            for zz in (0.56, 0.75):                         # kovan bilezikleri
                p = on(x, zz)
                cylp(g, p - u * 0.007, p + u * 0.007, EQR + 0.003, n=18)
        with g.lvl(2):
            bolt_ring(g, B + u * 0.004, u, 0.063, 4, 0.010, a0=math.pi / 4)
            grease(g, A - u * 0.048, -u)
        # boyunduruğun eyeri ve kelepçesi
        with g.lvl(1):
            cylp(g, on(x, 0.372), on(x, 0.410), EQR + 0.006, n=18)
            boxr(g, x - 0.030, x + 0.030, 0.645, on(x, 0.391).y - EQR + 0.004, 0.374, 0.408)
            for e in (-1, 1):
                q = on(x + e * (EQR + 0.012), 0.391)
                box(g, (q.x, q.y, 0.391), (0.016, 0.026, 0.030))
        with g.lvl(2):
            for e in (-1, 1):
                hexnut(g, (x + e * (EQR + 0.012), on(x, 0.391).y + 0.013, 0.391), (0, 1, 0), 0.012, washer=False)
        # ön ayak: tablaya cıvatalı dik levha ve kelepçe
        yb = on(x, 0.865).y - EQR + 0.006
        with g.lvl(1):
            prism(g, [(0.835, DECK), (0.895, DECK), (0.884, yb), (0.846, yb)], x - 0.006, x + 0.006, 'zy')
            boxr(g, x - 0.030, x + 0.030, DECK, DECK + 0.008, 0.825, 0.902)
            cylp(g, on(x, 0.850), on(x, 0.880), EQR + 0.005, n=18)
        with g.lvl(2):
            for e in (-1, 1):
                for zz in (0.838, 0.889):
                    hexnut(g, (x + e * 0.020, DECK + 0.008, zz), (0, 1, 0), 0.012, washer=False)
        g.oil.append((on(x, 0.39), 0.06))
        g.oil.append((A - u * 0.03, 0.05))
    # boyunduruk: kovanların altında enine kiriş, uçları yanakların ön flanşına cıvatalı levhalar
    boxr(g, -0.173, 0.173, 0.615, 0.650, 0.365, 0.415, bev=0.006)
    ya_, yb_ = 0.603, 0.662
    for s in (-1, 1):
        fa, fb = cheek_front(ya_), cheek_front(yb_)
        prism(g, [(fa, ya_), (fa + 0.012, ya_), (fb + 0.012, yb_), (fb, yb_)], s * 0.170, s * 0.212, 'zy')
        with g.lvl(2):
            n = Vector((0.0, -(CHEEK_F1[0] - CHEEK_F0[0]), CHEEK_F1[1] - CHEEK_F0[1])).normalized()
            n = Vector((0.0, abs(n.y), abs(n.z)))
            for yy in (0.613, 0.652):
                hexnut(g, (s * 0.196, yy, cheek_front(yy) + 0.012), n, 0.014, washer=False)


def yaw_misc(g):
    """Doldurucunun ayak dayanağı (U boru, tablanın arka ortasında; ref 10), nişangâh çubuğunun sol yanaktaki kulağı. Düzey 1."""
    with g.lvl(1):
        _yaw_misc(g)


def _yaw_misc(g):
    zr = -0.70
    pts = [(-0.12, DECK + 0.01, zr), (-0.12, 0.80, zr), (-0.095, 0.83, zr), (0.095, 0.83, zr), (0.12, 0.80, zr), (0.12, DECK + 0.01, zr)]
    tube_segs(g, pts, 0.014, None, PAINT, n=10)
    with g.lvl(1):
        boxr(g, -0.14, 0.14, DECK, DECK + 0.008, zr - 0.025, zr + 0.025)
    a = Vector(SIGHT_A)
    prism(g, [(a.z - 0.05, a.y - 0.06), (a.z + 0.05, a.y - 0.06), (a.z + 0.025, a.y + 0.02), (a.z - 0.025, a.y + 0.02)], CH1, a.x - 0.016, 'zy')
    cylp(g, (CH1, a.y, a.z), (a.x + 0.02, a.y, a.z), 0.008, STEEL_C, STEEL, n=8)


# ================================================================ beşik
def pitch(g):
    with g.part('pitch'):
        for s in (-1, 1):
            cylp(g, (s * 0.128, 0, 0), (s * (CH0 + 0.004), 0, 0), 0.05, D, STEEL, n=16)
        counted(g, receiver)
        counted(g, jacket)
        counted(g, magazine)
        counted(g, sector)
        counted(g, chute)
        counted(g, sight)
        counted(g, cage)
        g.oil.append(((0.0, TY, TZ - 0.12), 0.14))


def receiver(g):
    """Alıcı kutusu (ref 01, 08, 10): sağda kabarık cıvatalı kapak, ateşleme ve emniyet levhası (kırmızı topuzlu kol), uzun alt
    yarık; solda kopya kamı levhası ve elle kama açma kolu (ru.wiki "Затвор"); arkada tampon göbeği."""
    x0, x1, y0, y1, z0, z1 = BOX
    box(g, ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), (x1 - x0, y1 - y0, z1 - z0), bev=0.012)
    lathe(g, (0, -0.03, z0), 'z', [(0.0, -0.040), (0.040, -0.040), (0.055, -0.030), (0.064, -0.012), (0.064, 0.0)], n=20)
    with g.lvl(1):
        cyl(g, (0, -0.03, z0 - 0.045), 0.026, 0.012, 'z', D, STEEL, n=6)
        boxr(g, x0 - 0.010, x0, -0.11, 0.06, 0.07, 0.44, bev=0.004)
        boxr(g, x0 - 0.008, x0, -0.10, -0.02, 0.47, 0.58, bev=0.003)
        boxr(g, x0 - 0.002, x0 + 0.001, y0 + 0.014, y0 + 0.026, 0.12, 0.54, 0x141516, BLACK)
        prism(g, [(0.08, -0.14), (0.30, -0.14), (0.33, -0.07), (0.22, 0.02), (0.08, 0.04)], x1, x1 + 0.010, 'zy', bev=0.003)
        lever(g, (x0 - 0.010, -0.06, 0.52), (x0 - 0.035, -0.02, 0.49), 0.006, col=D, cls=STEEL)
        sphere(g, (x0 - 0.035, -0.02, 0.49), 0.012, RED, PAINT, n=12, m=6)
        # elle kama açma kolu: muylunun önünde, yanağın içinde kalır (x <= 0,168; muylu göbeğinden uzak)
        cyl(g, (x1 + 0.01, -0.13, 0.04), 0.022, 0.02, 'x', n=14)
        lever(g, (x1 + 0.016, -0.13, 0.04), (x1 + 0.024, -0.22, -0.12), 0.011, knob=0.014, col=None, cls=PAINT)
    with g.lvl(2):
        bolt_line(g, (x0 - 0.010, 0.05, 0.09), (x0 - 0.010, 0.05, 0.42), 5, (-1, 0, 0), 0.013)
        bolt_line(g, (x0 - 0.010, -0.10, 0.09), (x0 - 0.010, -0.10, 0.42), 5, (-1, 0, 0), 0.013)
        bolt_line(g, (x1 + 0.010, -0.12, 0.11), (x1 + 0.010, -0.12, 0.28), 3, (1, 0, 0), 0.012)
        bolt_ring(g, (0, -0.03, z0 - 0.002), (0, 0, -1), 0.05, 6, 0.012)
        for (yy, zz) in ((-0.13, -0.10), (-0.13, 0.56), (0.07, 0.56)):
            grease(g, (x1, yy, zz), (1, 0, 0))
    g.oil.append(((0.0, y1, 0.10), 0.12))
    g.oil.append(((x1 + 0.02, -0.13, 0.04), 0.06))


def jacket(g):
    """Boyun kovanı (geri getirici yay içinde; ru.wiki "Люлька"), önde yatak bileziği; altında geri tepme freni (ref 08)."""
    z1 = BOX[5]
    lathe(g, (0, 0, 0), 'z', [(0.10, z1 - 0.01), (0.10, z1 + 0.014), (0.085, z1 + 0.022), (0.085, 1.04), (0.094, 1.046), (0.094, 1.074),
                              (0.080, 1.082), (0.056, 1.082)], n=28)
    lathe(g, (0, 0, 0), 'z', [(0.056, 1.082), (0.052, 1.082), (0.052, 1.06)], BRIGHT_C, BRIGHT, n=20)
    with g.lvl(1):
        for zz in (0.80, 0.96):
            lathe(g, (0, 0, 0), 'z', [(0.085, zz - 0.012), (0.090, zz - 0.010), (0.090, zz + 0.010), (0.085, zz + 0.012)], n=28)
    by, r = -0.125, 0.034
    cylp(g, (0, by, 0.58), (0, by, 1.26), r, n=18)
    lathe(g, (0, by, 0), 'z', [(r, 1.26), (0.038, 1.262), (0.038, 1.282), (0.030, 1.292), (0.0, 1.292)], n=18)
    with g.lvl(1):
        cyl(g, (0, by, 1.302), 0.016, 0.02, 'z', D, STEEL, n=6)
        for zz in (0.74, 1.00):
            boxr(g, -0.032, 0.032, by + 0.02, -0.07, zz - 0.018, zz + 0.018)
    with g.lvl(2):
        bolt_ring(g, (0, 0, z1 + 0.012), (0, 0, 1), 0.093, 10, 0.012)
        for zz in (0.74, 1.00):
            for sx in (-1, 1):
                hexnut(g, (sx * 0.033, by + 0.035, zz), (sx, 0, 0), 0.012, washer=False)
        grease(g, (0, 0.09, 0.90), (0, 1, 0))
    g.oil.append(((0.0, 0.0, 1.08), 0.07))


def magazine(g):
    """Şarjör kılavuzları (ref 01, 08, 10): iki yan levha (pencereli, tepesi dışa açık), arka levha (kovan dibi dayanağı),
    önde mermi durdurucu, yaylı tarak mandalları; içinde 5 fişeklik tarak (ru.wiki: taraklar elle üstten konur)."""
    y1 = BOX[3]
    zb, zf, yt = -0.14, 0.30, 0.44
    gs = Split(g)
    win = [(0.00, 0.15), (0.20, 0.15), (0.20, 0.35), (0.00, 0.35)]
    for s in (-1, 1):
        out = [(zb, y1), (zf, y1), (zf, yt - 0.06), (zf - 0.05, yt), (zb, yt)]
        plate(gs, out, [win], s * 0.040, s * 0.047, 'zy')
        hexa(gs, [(s * 0.040, yt, zb), (s * 0.047, yt, zb), (s * 0.047, yt, zf - 0.05), (s * 0.040, yt, zf - 0.05),
                  (s * 0.070, yt + 0.035, zb), (s * 0.077, yt + 0.035, zb), (s * 0.077, yt + 0.035, zf - 0.08), (s * 0.070, yt + 0.035, zf - 0.08)])
        with g.lvl(1):
            edge_band(g, win + win[:1], s * 0.047, s * 0.051, 0.006, lvl=1)
            cyl(g, (s * 0.052, 0.13, 0.24), 0.012, 0.012, 'x', n=10)
            lever(g, (s * 0.056, 0.13, 0.24), (s * 0.060, 0.20, 0.27), 0.005, knob=0.010, col=None, cls=PAINT)
    boxr(gs, -0.047, 0.047, y1, yt, zb - 0.008, zb)
    with g.lvl(1):
        boxr(g, -0.040, 0.040, y1, y1 + 0.10, zf - 0.008, zf)
        for s in (-1, 1):
            boxr(g, s * 0.047, s * 0.060, y1, y1 + 0.012, zb, zf)
    with g.lvl(2):
        for s in (-1, 1):
            rivet_line(g, (s * 0.047, y1 + 0.03, zb + 0.02), (s * 0.047, yt - 0.03, zb + 0.02), 4, (s, 0, 0), 0.004)
            rivet_line(g, (s * 0.047, y1 + 0.03, zf - 0.02), (s * 0.047, yt - 0.10, zf - 0.02), 3, (s, 0, 0), 0.004)
    clip37(g, (0.0, y1 + 0.036, -0.128), (0, 0, 1), (0, 1, 0), lvl=1, nr=10)


def sector(g):
    """Yükseliş dişli yayı (beşiğin altında, kovan kanalının solunda; ref 05, 08, 09): göbek levhası, kenarda kalın bant,
    dişli yay (yağlı çelik), üç kaburga."""
    a0, a1 = math.radians(233), math.radians(331)
    gear_sector(g, (SEC_X, 0, 0), 'x', SEC_R, SEC_W, a0, a1, 40, 0.012, D, STEEL, web=0.372)
    lathe(g, (SEC_X, 0, 0), 'x', [(0.11, -0.010), (0.360, -0.010), (0.360, 0.010), (0.11, 0.010)], n=18, closed=True, a0=a0, a1=a1)
    lathe(g, (SEC_X, 0, 0), 'x', [(0.355, -0.019), (0.376, -0.019), (0.376, 0.019), (0.355, 0.019)], n=18, closed=True, a0=a0, a1=a1)
    with g.lvl(1):
        for a in (235.0, 282.0, 329.0):
            ar = math.radians(a)
            d = (-math.cos(ar), math.sin(ar))
            t = (math.sin(ar), math.cos(ar))
            w = 0.010
            poly = [(d[0] * r_ + t[0] * k * w, d[1] * r_ + t[1] * k * w) for (r_, k) in ((0.15, -1), (0.358, -1), (0.358, 1), (0.15, 1))]
            prism(g, poly, SEC_X - 0.018, SEC_X + 0.018, 'zy')
    with g.lvl(2):
        for a in (250.0, 268.0, 298.0, 316.0):
            ar = math.radians(a)
            for sx in (-1, 1):
                hexnut(g, (SEC_X + sx * 0.019, 0.366 * math.sin(ar), -0.366 * math.cos(ar)), (sx, 0, 0), 0.012, washer=False)
    g.oil.append(((SEC_X, TY - 0.40, TZ - 0.05), 0.10))


CHUTE = [(-0.10, -0.15), (-0.18, -0.19), (-0.235, -0.27), (-0.25, -0.35), (-0.23, -0.43), (-0.17, -0.49), (-0.08, -0.52), (0.06, -0.53),
         (0.18, -0.515), (0.25, -0.50)]


def chute(g):
    """Kovan kanalı (J biçimli; ref 10): kutunun arka altından aşağı iner, dişli yayın arka ucunun gerisinden döner, altından öne
    çıkar; boş kovan tabladaki oluğa düşer. İki yan levha ve dış dip şeridi (biçim tahmin)."""
    P = [Vector((0.0, y, z)) for (z, y) in CHUTE]
    hw = 0.036
    # Dış yan (kovanın kaydığı dip) eğrinin dışbükey yanı: yön alt uçta muyludan uzağa seçilir, oradan geriye komşuyla aynı
    # yanda tutulur. Her noktada muyludan uzağa seçmek J'nin üst kolunda yanı değiştiriyor, levha kendini kesiyordu.
    N = [None] * len(P)
    for i in range(len(P) - 1, -1, -1):
        a = P[max(0, i - 1)]
        b = P[min(len(P) - 1, i + 1)]
        t = (b - a).normalized()
        n = Vector((0.0, t.z, -t.y))
        if (n.dot(P[i]) < 0) if i == len(P) - 1 else (n.dot(N[i + 1]) < 0):
            n = -n
        N[i] = n
    inner = [p - n * hw for p, n in zip(P, N)]
    outer = [p + n * hw for p, n in zip(P, N)]
    gs = Split(g)
    poly = [(q.z, q.y) for q in inner] + [(q.z, q.y) for q in outer[::-1]]
    for xs in (CHX - 0.0375, CHX + 0.0335):
        plate(gs, poly, [], xs, xs + 0.004, 'zy')
    for (qa, qb) in zip(outer[:-1], outer[1:]):
        M, L = look(Vector((CHX, qa.y, qa.z)), Vector((CHX, qb.y, qb.z)))
        with g.at(M):
            box(gs, (0, 0, L / 2), (0.075, 0.004, L + 0.003))
    with g.lvl(1):
        for i in (1, 5):
            p = P[i]
            box(g, (CHX, p.y, p.z), (0.082, 0.020, 0.020))
    with g.lvl(2):
        for i in (1, 5):
            p = P[i]
            for e in (-1, 1):
                hexnut(g, (CHX + e * 0.041, p.y, p.z), (e, 0, 0), 0.010, washer=False)


# ---------------------------------------------------------------- AZP-37-1 nişangâhı (beşikte)
BEAM_Y, BEAM_Z = 0.43, 0.32
COLL = {1: 0.54, -1: -0.50}          # kolimatörler (x)


def sight(g):
    """AZP-37-1 (ru.wiki: beşiğe bağlı dirsekte; solda masa, masa sürücüsü, dalış-tırmanış ve rota dengeleme kutusu, sağda hız ve
    menzil sürücüleri, diferansiyel, borulu kompansatör): dirsek tabanı ve iki dik kulak, orta dikme ve tepede yatay çark
    (ref 08), sol ve sağ kutular el çarklarıyla, büyük davul başlık (ref 01, 03, 04), enine kiriş, uçlarında iki kolimatör ve
    paralel bağlantı çubuğu (TM 30-430: "iki yansıtıcı nişangâh, paralel bağlantı"). Kutuların yerleşimi tahmin."""
    y1 = BOX[3]
    # uzak görünüşte yalnız iri gövdeler kalır (taban, kulaklar, davul, iki kutu, kompansatör borusu, kiriş, kolimatörler); el
    # çarkları, dikme, kollar ve küçük göbekler düzey 1'de (ilk pişirmede seyreltme bunları dikene çeviriyordu)
    boxr(g, -0.11, 0.11, y1, y1 + 0.06, 0.32, 0.60, bev=0.008)
    for s in (-1, 1):
        prism(Split(g), [(0.34, y1 + 0.06), (0.58, y1 + 0.06), (0.52, BEAM_Y - 0.03), (0.40, BEAM_Y - 0.03)], s * 0.10 - 0.006, s * 0.10 + 0.006, 'zy')
    with g.lvl(2):
        for s in (-1, 1):
            bolt_line(g, (s * 0.075, y1 + 0.06, 0.35), (s * 0.075, y1 + 0.06, 0.57), 3, (0, 1, 0), 0.012)
    # orta dikme, üstte yatay çark
    with g.lvl(1):
        cylp(g, (0.0, y1 + 0.06, 0.46), (0.0, 0.53, 0.46), 0.026, n=14)
        lathe(g, (0.0, 0, 0.46), 'y', [(0.026, 0.30), (0.036, 0.305), (0.036, 0.36), (0.026, 0.365)], n=14)
        box(g, (0.0, 0.53, 0.44), (0.07, 0.05, 0.08), bev=0.008)
        handwheel(g, (-0.01, 0.565, 0.42), (0, 1, 0), 0.075, spokes=3)
    # büyük davul başlık (sol kutunun üstünde, dikmeye kollu)
    lathe(g, (0.20, 0.43, 0.47), 'x', [(0.0, -0.05), (0.050, -0.05), (0.062, -0.04), (0.066, -0.02), (0.066, 0.025), (0.060, 0.042), (0.040, 0.05),
                                       (0.0, 0.05)], n=24)
    with g.lvl(1):
        cylp(g, (0.026, 0.43, 0.47), (0.15, 0.43, 0.47), 0.020, n=12)
        cyl(g, (0.20, 0.43, 0.537), 0.026, 0.012, 'z', n=16)
        cyl(g, (0.20, 0.43, 0.545), 0.020, 0.004, 'z', GLASS_C, GLASS, n=16)
        gauge(g, (0.251, 0.43, 0.47), (1, 0, 0), (0, 1, 0), 0.038, col=None, cls=PAINT, needle=0.8)
    # sol kutu (masa) ve el çarkı (dik kulağa bağlı)
    box(g, (0.173, 0.27, 0.42), (0.134, 0.18, 0.28), bev=0.010)
    with g.lvl(1):
        cylp(g, (0.24, 0.27, 0.48), (0.272, 0.27, 0.48), 0.012, D, STEEL, n=10)
        handwheel(g, (0.272, 0.27, 0.48), (1, 0, 0), 0.062, spokes=3)
        gauge(g, (0.241, 0.30, 0.34), (1, 0, 0), (0, 1, 0), 0.030, col=None, cls=PAINT, needle=1.9)
        cyl(g, (0.173, 0.27, 0.565), 0.04, 0.012, 'z', n=18)
    # sağ kutu (hız, menzil), el çarkı, kompansatör borusu
    box(g, (-0.173, 0.26, 0.39), (0.134, 0.16, 0.26), bev=0.010)
    cylp(g, (-0.20, 0.375, 0.16), (-0.20, 0.375, 0.62), 0.024, n=14)
    with g.lvl(1):
        cylp(g, (-0.24, 0.26, 0.45), (-0.272, 0.26, 0.45), 0.012, D, STEEL, n=10)
        handwheel(g, (-0.272, 0.26, 0.45), (-1, 0, 0), 0.062, spokes=3)
        lathe(g, (-0.20, 0.375, 0), 'z', [(0.024, 0.62), (0.030, 0.622), (0.030, 0.64), (0.0, 0.645)], n=14)
        lathe(g, (-0.20, 0.375, 0), 'z', [(0.0, 0.145), (0.030, 0.148), (0.030, 0.165), (0.024, 0.168)], n=14)
    with g.lvl(1):
        gauge(g, (-0.241, 0.24, 0.32), (-1, 0, 0), (0, 1, 0), 0.030, col=None, cls=PAINT, needle=2.6)
        for zz in (0.28, 0.50):
            boxr(g, -0.215, -0.185, 0.34, 0.356, zz - 0.012, zz + 0.012)
    # enine kiriş ve kolimatörler: düzey 1 (uzak görünüşte 40 mm kiriş çöküp kolimatörler havada kalıyordu)
    cylp(g, (-0.62, BEAM_Y, BEAM_Z), (0.62, BEAM_Y, BEAM_Z), 0.020, n=14, lvl=1)
    for s, xc in COLL.items():
        c = Vector((xc, BEAM_Y + 0.04, BEAM_Z))
        with g.lvl(1):
            box(g, c, (0.07, 0.10, 0.17), bev=0.010)
            cyl(g, c + Vector((0, 0.01, -0.105)), 0.024, 0.04, 'z', n=16)
            lathe(g, c + Vector((0, 0.01, -0.125)), 'z', [(0.018, 0.0), (0.026, -0.012), (0.030, -0.030), (0.024, -0.032), (0.016, -0.004)],
                  RUBBER_C, RUBBER, n=14, closed=True)
            box(g, c + Vector((0, 0.02, 0.0865)), (0.05, 0.05, 0.004), GLASS_C, GLASS)
            box(g, c + Vector((0, 0.045, 0.06)), (0.06, 0.006, 0.07), M=Rx(0.5))
            cyl(g, (xc, BEAM_Y, BEAM_Z), 0.030, 0.08, 'x', n=14)
            cylp(g, c + Vector((0, 0.05, -0.04)), c + Vector((0, 0.075, -0.04)), 0.008, D, STEEL, n=8)
    with g.lvl(1):
        rz = BEAM_Z - 0.04
        cylp(g, (COLL[-1], BEAM_Y + 0.115, rz), (COLL[1], BEAM_Y + 0.115, rz), 0.008, n=8)
        for xc in COLL.values():
            sphere(g, (xc, BEAM_Y + 0.115, rz), 0.013, D, STEEL, n=10, m=5)
        for s in (-1, 1):
            cylp(g, (s * 0.10, BEAM_Y - 0.03, 0.40), (s * 0.12, BEAM_Y, BEAM_Z + 0.01), 0.012, n=8)
    with g.lvl(2):
        for s in (-1, 1):
            grease(g, (COLL[s], BEAM_Y + 0.03, BEAM_Z - 0.04), (0, 1, 0))
    # nişangâh çubuğunun B kulağı (sol kutunun dış yüzünde)
    b = Vector(SIGHT_B)
    by, bz = b.y - TY, b.z - TZ
    with g.lvl(1):
        boxr(g, 0.237, 0.244, by - 0.03, by + 0.03, bz - 0.035, bz + 0.035, bev=0.002)
        cylp(g, (0.24, by, bz), (b.x + 0.02, by, bz), 0.008, STEEL_C, STEEL, n=8)


# Kafes (ref 04, 05, 08): beşiğe bağlı boru kafes, iki kemer (x–dy düzlemlerinde) ve boyuna çubuklar, ortada dik çerçeve.
# Yükseklik belgeden: tepesi 2,10 m (ru.wiki "Высота в боевом положении"); biçim tahmin.
CAGE_Z = (0.12, 0.62)
CAGE_A, CAGE_B = 0.62, 0.56          # kemerin yarı eni ve yüksekliği (kiriş hizasından)


def hoop_pt(t):
    a = math.radians(t)
    return Vector((CAGE_A * math.cos(a), BEAM_Y + CAGE_B * math.sin(a), 0.0))


def cage(g):
    """Bütünü düzey 1'de: 18–22 mm borular uzak görünüşte piksel altı kalır, seyreltmede kopuk yaylara dönüyordu."""
    with g.lvl(1):
        _cage(g)


def _cage(g):
    for zc in CAGE_Z:
        pts = [hoop_pt(t) + Vector((0, 0, zc)) for t in range(0, 181, 10)]
        tube_segs(g, pts, 0.011, None, PAINT, n=8)
    for t in (0, 20, 55, 90, 125, 160, 180):
        p = hoop_pt(t)
        tube_segs(g, [p + Vector((0, 0, CAGE_Z[0] - 0.01)), p + Vector((0, 0, CAGE_Z[1] + 0.01))], 0.009, None, PAINT, n=8)
    ytop = BEAM_Y + CAGE_B - 0.012
    tube_segs(g, [(-0.14, BEAM_Y, BEAM_Z), (-0.14, ytop - 0.03, BEAM_Z), (-0.11, ytop, BEAM_Z), (0.11, ytop, BEAM_Z),
                  (0.14, ytop - 0.03, BEAM_Z), (0.14, BEAM_Y, BEAM_Z)], 0.009, None, PAINT, n=8)
    with g.lvl(1):
        for s in (-1, 1):
            box(g, (s * CAGE_A, BEAM_Y, BEAM_Z), (0.035, 0.035, 0.05))
    with g.lvl(2):
        for s in (-1, 1):
            hexnut(g, (s * (CAGE_A + 0.018), BEAM_Y, BEAM_Z), (s, 0, 0), 0.012, washer=False)


# ================================================================ namlu
def recoil(g):
    with g.part('recoil'):
        # namlu alıcı kutusunun ön duvarından girer (geçtiği yer boyun kovanının arka bileziğinin altında, görünmez); kutunun
        # içindeki kısmı hiç görünmediği için ön duvarın 6 cm gerisinde biter (en çok 185 mm geri tepmede de kutunun içinde)
        lathe(g, (0, 0, 0), 'z', [(0.0, 0.56), (0.0544, 0.56), (0.053, 0.62), (0.050, 1.08), (0.047, 1.50), (0.043, 2.00),
                                   (0.039, 2.30), (0.039, 2.315), (0.044, 2.320), (0.044, 2.365)], n=24)
        # alev gizleyici (ref 01–04): üç halka, uzun koni, ağız dudağı; içi işlenmiş çelik, namlu ağzı kara
        prof = [(0.044, 2.365), (0.047, 2.368)]
        for k in range(3):
            z0 = 2.375 + 0.030 * k
            prof += [(0.047, z0), (0.051, z0 + 0.004), (0.051, z0 + 0.018), (0.047, z0 + 0.022)]
        prof += [(0.047, 2.47), (0.050, 2.50), (0.0655, 2.762), (0.069, 2.768), (0.069, 2.776), (0.066, TIP[2])]
        lathe(g, (0, 0, 0), 'z', prof, n=28)
        lathe(g, (0, 0, 0), 'z', [(0.066, TIP[2]), (0.061, TIP[2] - 0.004), (0.046, 2.56), (0.030, 2.47)], BRIGHT_C, BRIGHT, n=28)
        lathe(g, (0, 0, 0), 'z', [(0.030, 2.47), (0.0185, 2.46), (0.0, 2.46)], 0x151617, BLACK, n=16)
        with g.lvl(1):
            cyl(g, (0, 0, 2.20), 0.042, 0.014, 'z', n=24)
            cyl(g, (0, 0, 1.30), 0.050, 0.03, 'z', n=24)


# ================================================================ bağlantılar
def sight_rod(g):
    """Nişangâh çubuğu: sol yanaktaki kulaktan nişangâhın sol kutusuna (teleskop, boyalı; ref 05, 09)."""
    # düzey 0'da kalır: bağlantı parçasının (la0, lb0) uzak görünüşü boş kalmasın
    la, lb, info = strut(g, SIGHT_A, SIGHT_B, 0.014, 0.0085, eye=0.016, bands=0, n=10, col=None, cls=PAINT, rod_col=None, rod_cls=PAINT)
    print(f'nişangâh çubuğu: {info}')


# ================================================================ dokuda boyanan ayrıntı
def paint(P):
    """Tablanın kabartmaları (ref 09, 10: şaşırtmalı sıralar, küçük yuvarlak kabartma), elle ve ayakla aşınmış boya (el çarkı
    jantları, oturaklar, ayak tepsileri ve pedallar, doldurucunun dayanağı ve basamak yeri, şarjör dudakları), kriko
    tablalarında ve lastiklerin altında toprak. Is ve yağ toplar.py'de (TIP, SOOT, g.oil)."""
    import numpy as np
    K = P.K
    paintm = (P.cls == K.PAINT) & P.cover
    yawm = P.pid == P.PID['yaw']
    # --- tabla kabartmaları
    top = paintm & yawm & (P.ny > 0.9) & (np.abs(P.y - DECK) < 0.0015) & (np.hypot(P.x, P.z) < DECK_R - 0.03)
    if top.any():
        pitch_ = 0.065
        dz = pitch_ * 0.866
        row = np.floor((P.z + 1.0) / dz)
        zc = -1.0 + (row + 0.5) * dz
        off = np.mod(row, 2) * pitch_ * 0.5
        xc = np.floor((P.x - off) / pitch_ + 0.5) * pitch_ + off
        d = np.sqrt((P.x - xc) ** 2 + (P.z - zc) ** 2)
        bump = top & (d < 0.0085)
        ring = top & (d >= 0.0085) & (d < 0.011)
        P.C = np.where(bump[..., None], P.C * 1.07, P.C)
        P.C = np.where(ring[..., None], P.C * 0.80, P.C)
        P.H = P.H + 0.0016 * bump * np.clip(1 - d / 0.0085, 0, 1)
    # --- elle ve ayakla aşınma: boya incelir, yer yer çelik görünür, parlar
    bare = P.lin_hex(0x7A7E82)
    n_ = P.fbm(P.x * 31 + 1.3, P.y * 31 + 4.1, P.z * 31 + 2.7, 3)
    wear = np.zeros(P.x.shape, np.float32)
    # el çarklarının tırtıllı jantları: elle tutulan her yer
    wear = np.where(paintm & (P.pat == P_KNURL), 0.85, wear)
    # oturaklar (delikli sac): ön kenar ve orta
    for c in (SEAT_L, SEAT_R):
        dd = np.sqrt((P.x - c[0]) ** 2 + (P.y - c[1]) ** 2 + (P.z - c[2] - 0.06) ** 2)
        wear = np.where(paintm & (P.pat == P_PERF), np.maximum(wear, 0.7 * np.clip(1 - dd / 0.2, 0, 1)), wear)
    # ayak tepsileri, pedallar, doldurucunun basamak yeri ve dayanağı (yukarı bakan yüzler)
    spots = [((0.40, DECK + 0.03, 0.64), 0.20, 0.85), ((-0.46, DECK + 0.03, 0.62), 0.20, 0.85), ((0.0, DECK, -0.48), 0.34, 0.5),
             ((0.0, 0.83, -0.70), 0.12, 0.8), ((EVX - 0.08, DECK + 0.055, EVZ - 0.24), 0.08, 0.7),
             ((TVX + 0.145, DECK + 0.054, TVZ - 0.18), 0.08, 0.7),
             ((EVX, DECK, EVZ - 0.20), 0.16, 0.45), ((TVX, DECK, TVZ - 0.20), 0.16, 0.45)]
    up = P.ny > 0.5
    for (c, r, k) in spots:
        dd = np.sqrt((P.x - c[0]) ** 2 + (P.y - c[1]) ** 2 + (P.z - c[2]) ** 2)
        wear = np.where(yawm & up, np.maximum(wear, k * np.clip(1 - dd / r, 0, 1) ** 0.7), wear)
    # şarjör dudakları ve mandallar (beşik dinlenme duruşunda)
    lips = (P.pid == P.PID['pitch']) & (np.abs(P.x) > 0.035) & (np.abs(P.x) < 0.085) & (P.y > TY + 0.40) & (P.z > TZ - 0.16) & (P.z < TZ + 0.26)
    wear = np.where(lips, np.maximum(wear, 0.7), wear)
    wm = paintm & (wear > 0.05)
    a = np.clip(wear * (0.55 + 0.9 * (n_ - 0.5)), 0, 1)
    worn_bare = wm & (a > 0.62)
    thin = wm & ~worn_bare & (a > 0.25)
    P.C = np.where(thin[..., None], P.C * 1.12 + 0.004, P.C)
    P.C = np.where(worn_bare[..., None], P.mix(P.C, bare * (0.8 + 0.3 * P.hi)[..., None], 0.85), P.C)
    P.GL = P.GL + 0.25 * worn_bare + 0.08 * thin
    # --- toprak: kriko tablalarında, yere değen yerlerde ve lastiklerin altında
    eN = P.fbm(P.x * 9 + 2.0, P.y * 9 + 7.0, P.z * 9 + 3.0, 3)
    earthc = P.lin_hex(0x55473A)
    low = P.cover & (P.pid == P.PID['base']) & (P.cls != K.WOOD) & (P.cls != K.BRASS)
    ea = np.clip((0.07 - P.y) / 0.07, 0, 1) * (0.5 + 0.8 * (eN - 0.4))
    tyre = P.cover & (P.cls == K.RUBBER) & (P.y < 0.30)
    ea = np.where(tyre, np.clip((0.30 - P.y) / 0.30, 0, 1) * (0.35 + 0.7 * (eN - 0.4)), ea)
    # jantların ve göbeklerin alt yarısında çamur sıçraması (teker merkezinin 4 cm altından aşağı koyulaşır)
    dyw, dzw = turned(*SPIN)
    rim = np.zeros(P.x.shape, bool)
    for zc_ in (-AZ, AZ):
        for s in (-1, 1):
            rim |= (P.cover & (P.pid == P.PID['base']) & (P.cls == K.PAINT) & (np.abs(P.x - s * WX) < 0.17)
                    & (np.hypot(P.y - (AY + dyw), P.z - (zc_ + dzw)) < WR - 0.03))
    ear = np.clip((AY + dyw - 0.04 - P.y) / 0.22, 0, 1) * (0.25 + 0.7 * (eN - 0.4))
    ea = np.where(rim & ~tyre, np.maximum(ea, ear), ea)
    m = (low | tyre | rim) & (ea > 0.02)
    P.C = np.where(m[..., None], P.mix(P.C, earthc * (0.75 + 0.5 * P.hi)[..., None], np.clip(ea, 0, 0.9)), P.C)
    P.GL = P.GL - 0.1 * np.clip(ea, 0, 1) * m
