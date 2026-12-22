# Japon Ordusu Tip 3 12 cm uçaksavar topu (三式十二糎高射砲, 1943), kalıcı beton mevzide, çelik muhafazasının içinde:
# ayrıntılı model (2026-12-19). Donanmanın 12 cm toplarıyla karıştırılmasın (veri/aa120j.md).
# Kaynaklar: O-56(N) "Japanese Antiaircraft Artillery" s.24 (beton yuvada sabit, kama ucunu ve erin çoğunu örten büyük
# muhafaza, Tip 98 10 cm gibi doldurma tepsisi ve motorlu tokmak, tepsi dönerken sabit kremayerin döndürdüğü dişli tapa
# ayarı, namlunun üstünde muhafazadan biraz taşan iki büyük geri tepme silindiri, altında sağa kayık küçük geri getirici ve
# tampon, yön/yükseliş/tapa verisi elektrikle: gecikme ölçeği sıfırlanır, yönlendirme için mekanik kadranlar; geri tepme
# 32 cm, yükseliş -8…+90; şekil 29 sol nişancılar, şekil 30 kama arkası), Taki (namlu L/56 6,71 m, 19,8 t), ja/en
# Wikipedia (sürgülü kama, merkez pivot), ww2technik.de (Version I beton mevzide, nişancılar el çarklarının önünde sırtı atış
# yönüne oturur; prototip fotoğrafları), Shimoshizu'daki kalan yatak (ref 12, ref_ek/c1, c2), Koyasudai namlusu (ref 10, 11:
# ağız dış çapı 181 mm). Ölçülerin çoğu fotoğraflardan tahmin (plan.md).
# Düzen (oyun ekseni: +x nişancının solu, y yukarı, z namlu; dönüş ekseni x = z = 0, çukur tabanı y = 0):
#   base: beton taban, dilimli beton bordür halkası (her dilimde akıtma deliği; muhafaza bunun üstünde döner), çelik ray,
#         ahşap hazır mermi sehpası, sandıklar, boş kovanlar
#   yaw: güverte (baklava sac), makaralar, iki kaz boynu perçinli kutu kulak (muylu yatakları), ön kuşak, muhafaza (dikey ön
#        alt levha, eğik ön levha, ortası düz yanları eğik çatı, yan duvarlar, arkası açık; namlu yarığı; dış kabuk ve iç astar
#        ayrı tek yüzlü adalar), perçin sıraları, iç berkitmeler, çatı kirişleri, dirsekler, merdiven basamakları;
#        sol (+x): yükseliş ve yön nişancıları (sırtı namluya, delikli oturak, disk el çarkı, dişli kutusu, iki pencereli
#        alıcı, yatay yönlendirme kadranı, direkte gecikme ölçeği); sağ (-x): tapacının büyük el çarkı, mili sağ muyluya;
#        yükseliş tahriki (pinyon, dişli kutusu, hidrolik motor), dönüş tahriki, bağlantı kutusu, kablolar
#   pitch: yatak borusu, muylu kolları, iki büyük geri tepme silindiri ve kelepçeleri, geri getirici ve tampon,
#          yükseliş yayı, kavisli levha (işlevi belirsiz; w5/w7), arka çerçeve ve portal, doldurma tepsisi (dışa dönük,
#          atış duruşu), tokmak, tapa ayar başı ve sabit kremayer, tapa ayar birimi ve mili
#   recoil: namlu (kızak yüzleri parlak), ağız, kama halkası, yatay sürgülü kama, açma kolu, kulaklar, miller
# Boya: topa özgü belge yok; Japon Kara Kuvvetleri topçu haki-kahvesi (tsuchi kusa iro; ABD istihbaratında "Japanese
# Artillery (Gun) Brown"), Tip 88 75 mm (aa75j) ile aynı (kaynaklar hava/cikti/aa75j/ref_ek/kaynak_ek.txt; ikincil kaynaklar).
# w2'de (1944) bir muhafazada benekli kamuflaj var, renkleri bilinmiyor: uygulanmadı. Japon topçusunda silindirler ve yapı
# cıvataları da boyalı (aa75j); dişliler, miller, kama STEEL; kızak yüzleri, piston milleri, namlu içi BRIGHT.
import os
import random
from toplar_kit import *

# Yalnız denetim çekimleri için: AA120J_ACIK=1 muhafazayı kurmaz (içerisi görünsün); oyun modeli hep muhafazalı
ACIK = os.environ.get('AA120J_ACIK') == '1'

BOYA = 0x83724E        # Japon Kara Kuvvetleri topçu haki-kahvesi (yukarıda)
PRIMER = 0x6A3B2B      # kırmızı-kahve astar (tahmin)
WEAR = 0.9             # kalıcı mevzi, bakımlı ama açıkta
DUST = 0x958A76        # volkanik kül toprağının gri-kahve tozu (tahmin)
MUD = 0x5A4A3A
PITCH = (0.0, 2.77, -0.50)
TIP = (0.0, 0.0, 6.03)
ELEV = (-8.0, 90.0)    # O-56(N)
RECOIL = (0.32, 0.32)  # O-56(N): en çok 32 cm (denetim betiği okur)
BEVEL = 0.01
SOOT = 0.8
LOD_TRIS = (18000, 3000)
D = 0x2E3133           # koyu çelik (mekanizma)
PROJ = 0x3B3E3A        # mermi gövdesi (boyası belgesiz: koyu, işaretsiz; aa75j ile aynı)
FUZE = 0xA89A72        # zaman tapası (pirinç; aa75j ile aynı)

TY, TZ = PITCH[1], PITCH[2]
DECK = 0.52            # güverte üstü (tahmin; bordür 0,40 + ray + makara)
HX, HT = 2.20, 0.02    # muhafazanın yarı eni (dış), sac kalınlığı
ZF, ZR = 1.40, -1.40   # güverte ve muhafaza alt kenarı: ön, arka
YG0, YW, YR = 2.10, 3.50, 3.95  # ön levha kırımı, yan duvar üstü, çatı ortası
XR = 1.00              # çatının düz orta kısmı ±XR
# Yandan biçim turret.jpg'den (yan görünüş; ölçek: alt derinlik 2,80): dik ön levha 1,6 m, eğik ön levha duvar üstüne 0,78 m
# geri; arka kenar 1,90'a dek dik, oradan ~45° geriye 3,28'e, üstte yine dik (çatının arka ucu duvarın arka üst köşesiyle aynı)
GK = 0.557             # eğik ön levha: y başına z
YRB, YRT, OVH = 1.90, 3.28, 1.36   # arka eğik kenarın alt ve üst ucu, arkaya taşma
RK = OVH / (YRT - YRB)
SX, SY0, SZ1 = 0.50, 2.18, -1.10  # namlu yarığı: yarı en, ön levhada alt ucu, çatıda arka ucu (ref 02: yarık ~1 m)
BX0, BX1 = 0.70, 0.94  # kulakların iç ve dış yüzü
RG0, RG1 = 1.08, 1.38  # beton bordür halkası
RAIL_R = 1.23
# Doldurma tepsisi: eksen namluya paralel, tepsi atış duruşunda dışarı (sağa) dönük; içeri dönünce oluk namlu ekseninde
PIV = (-0.145, -0.55)  # tepsi mili (beşik ekseninde, muyluya göre)
SWING = 48.0           # dışa dönüş açısı (derece)
SHX = 0.44             # arka çerçeve rayları ±x


def lerp(a, b, t):
    return a + (b - a) * t


def zg(y):
    """Eğik ön levhanın (ve dikey ön levhanın) dış yüzü: y yüksekliğinde z."""
    return ZF if y <= YG0 else ZF - (y - YG0) * GK


def zr(y):
    """Arka kenar: y yüksekliğinde z (arkası açık)."""
    return ZR if y <= YRB else ZR - (min(y, YRT) - YRB) * RK


def yroof(x):
    ax = abs(x)
    return YR if ax <= XR else YR - (ax - XR) * (YR - YW) / (HX - XR)


GN = Vector((0.0, GK, 1.0)).normalized()                         # eğik ön levhanın dış normali
SN = [Vector((s * (YR - YW) / (HX - XR), 1.0, 0.0)).normalized() for s in (1, -1)]  # çatı yan eğimleri (+x, -x)


def rv(g, c, normal, r, col=None, cls=PAINT, lvl=2):
    """Yuvarlak başlı perçin (hafif: 6 kenar). Yan bandı 38°, tepesi 16° eğik: komşu yüzler arası açı keskinlik sınırının
    (38°) altında kalır, perçin tek yumuşak ada olur (31 yerine 13 köşe; dönen kısım glb'de 65.535 köşenin altına iner)."""
    lathe(g, (0, 0, 0), 'z', [(r, 0.0), (r * 0.6, r * 0.31), (0.0, r * 0.48)], col, cls, n=6, M=Tr(*c) @ frame(normal), lvl=lvl)


def rv_line(g, p0, p1, n, normal, r, col=None, cls=PAINT, lvl=2):
    p0, p1 = Vector(p0), Vector(p1)
    for k in range(n):
        rv(g, tuple(p0.lerp(p1, k / max(1, n - 1))), normal, r, col, cls, lvl)


def rv_pitch(g, p0, p1, normal, r=0.011, step=0.19, lvl=2, col=None):
    """Perçin sırası: aralık step (uçlar dahil)."""
    L = (Vector(p1) - Vector(p0)).length
    rv_line(g, p0, p1, max(2, int(round(L / step)) + 1), normal, r, col, PAINT, lvl)


def bolts(g, p0, p1, n, normal, s, lvl=2, col=None, cls=PAINT, washer=False):
    p0, p1 = Vector(p0), Vector(p1)
    for k in range(n):
        hexnut(g, tuple(p0.lerp(p1, k / max(1, n - 1))), normal, s, col=col, cls=cls, washer=washer, lvl=lvl)


def bring(g, c, axis, R, n, s, a0=0.0, lvl=2, col=None, cls=PAINT, washer=False):
    """Flanş cıvataları (boyalı; mekanizmada col/cls verilir)."""
    M = Tr(*c) @ frame(axis)
    nrm = tuple(M.to_3x3() @ Vector((0, 0, 1)))
    for k in range(n):
        a = a0 + 2 * math.pi * k / n
        hexnut(g, tuple(M @ Vector((R * math.cos(a), R * math.sin(a), 0))), nrm, s, col=col, cls=cls, washer=washer, lvl=lvl)


class Drop:
    """Kitin biçimini kurar, verilen yönlere bakan düz yüzlerini atarak ekler (aa76): oturduğu yüzeyin altında kalan gizli
    yüzler pişirmede kara kalıyor, uzak görünüşte seyreltme levhayı çökertince açığa çıkıyordu."""

    def __init__(self, g, *dirs):
        self._g, self._dirs = g, [Vector(d).normalized() for d in dirs]

    def __getattr__(self, name):
        return getattr(self._g, name)

    def put(self, bm, *a, **k):
        bm.normal_update()
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if any(f.normal.dot(d) > 0.95 for d in self._dirs)], context='FACES')
        self._g.put(bm, *a, **k)


UP, DOWN = (0, 1, 0), (0, -1, 0)


def tag1(g, c, normal, up, w, h, col=0xA8AAA6, cls=BRIGHT):
    """Künye: levha düzey 1, köşelerinde hafif perçinler (düzey 2) (aa76)."""
    tag(g, c, normal, up, w, h, col=col, cls=cls, rivets=False, lvl=1)
    with g.at(basis(c, normal, up)), g.lvl(2):
        for sx in (-1, 1):
            for sy in (-1, 1):
                rv(g, (sx * (w / 2 - 0.008), sy * (h / 2 - 0.008), 0.003), (0, 0, 1), 0.0035, col, cls)


def at_phi(R, ph):
    """Muylu ekseni çevresinde açı (derece; 0 arka, 90 üst, 180 ön, 270 alt) → (z, y) göreli."""
    p = math.radians(ph)
    return (-R * math.cos(p), R * math.sin(p))


def dial(g, c, normal, up, r, needle):
    """Pişirmede çizilecek kadran (parçanın ekseninde verilen nokta dünyaya çevrilir)."""
    g.dials.append((tuple(g.world(c)), tuple(g.wdir(normal)), tuple(g.wdir(up)), r, needle))


def _tess(P, n):
    """Düzlemsel 3B çokgenin üçgenleri (düzlemde iki boyuta indirilir) ve 2B yönelimi (alan > 0: n'den bakınca saat tersi)."""
    u = (P[1] - P[0]).normalized()
    v = n.cross(u)
    flat = [Vector(((p - P[0]).dot(u), (p - P[0]).dot(v), 0.0)) for p in P]
    m = len(flat)
    area = sum(flat[i].x * flat[(i + 1) % m].y - flat[(i + 1) % m].x * flat[i].y for i in range(m))
    return tessellate_polygon([flat]), area


def skin(g, poly, n, t=HT, free=(), col=None, lvl=0, lvl_in=None, pat=None, liner=True, cuts=(), cuts_in=()):
    """İnce sac: dış yüz (normal n) ve açık kenarların kalınlık şeridi bir ada, iç astar (-n) ayrı ada. Kapalı ince levha
    seyreltmede tek düzleme çöküp rastgele yüzünü kaybediyordu (aa76 dersi); ayrı adalar birleşemez. poly düzlemsel 3B
    çokgen, free açık kenarların indisleri (i → i+1); köşelerde komşu levhanın astarı kabukla astar arasında gizli kalır.
    cuts / cuts_in: dış yüzde / astarda üstüne lama() yatan şeritler (p0, p1, en): altları oyulur."""
    n = Vector(n).normalized()
    P = [Vector(p) for p in poly]
    tris, area = _tess(P, n)
    bm = bmesh.new()
    A = [bm.verts.new(p) for p in P]
    for tr in tris:
        f = bm.faces.new([A[i] for i in tr])
        f.normal_update()
        if f.normal.dot(n) < 0:
            f.normal_flip()
    for i in free:
        j = (i + 1) % len(P)
        e = (P[j] - P[i]).normalized()
        out = e.cross(n) if area > 0 else n.cross(e)
        f = bm.faces.new((A[i], A[j], bm.verts.new(P[j] - n * t), bm.verts.new(P[i] - n * t)))
        f.normal_update()
        if f.normal.dot(out) < 0:
            f.normal_flip()
    _oy(bm, n, cuts)
    g.put(bm, col, PAINT, pat, lvl=lvl)
    if liner:
        bm = bmesh.new()
        B = [bm.verts.new(p - n * t) for p in P]
        for tr in tris:
            f = bm.faces.new([B[i] for i in tr])
            f.normal_update()
            if f.normal.dot(n) > 0:
                f.normal_flip()
        _oy(bm, -n, cuts_in)
        g.put(bm, col, PAINT, pat, lvl=lvl if lvl_in is None else lvl_in)


def annulus(g, y, r0, r1, n, col=None, cls=PAINT, lvl=None, cx=0.0, cz=0.0, down=False):
    """Yatay düz halka (yüzü yukarı; down: aşağı). Kitin lathe'i açık düz yüzün yönünü kestiremiyor."""
    bm = bmesh.new()
    A = [bm.verts.new((cx + r0 * math.sin(2 * math.pi * k / n), y, cz + r0 * math.cos(2 * math.pi * k / n))) for k in range(n)]
    B = [bm.verts.new((cx + r1 * math.sin(2 * math.pi * k / n), y, cz + r1 * math.cos(2 * math.pi * k / n))) for k in range(n)]
    for k in range(n):
        k2 = (k + 1) % n
        f = bm.faces.new((A[k], A[k2], B[k2], B[k]))
        f.normal_update()
        if (f.normal.y < 0) != down:
            f.normal_flip()
    g.put(bm, col, cls, lvl=lvl)


def _oy(bm, n, cuts):
    """Levhanın yüzünden (normali n) lamaların tabanını oyar: şeridin dört kenar düzlemiyle böler, içte kalan yüzleri siler.
    İlk pişirmede düzey 1 lamaların altındaki sac kara pişmişti; uzak görünüş düzey 1'i atınca yarık ve ek kenarlarında kara
    şeritler kalıyordu. Şimdi lama düzey 0 ve altında yüz yok: seyrelince üst yüzü deliği tam örter."""
    n = Vector(n).normalized()
    for p0, p1, w in cuts:
        p0, p1 = Vector(p0), Vector(p1)
        L = (p1 - p0).length
        e = (p1 - p0) / L
        sd = e.cross(n).normalized()

        def hits(f):
            a = [(v.co - p0).dot(e) for v in f.verts]
            b = [(v.co - p0).dot(sd) for v in f.verts]
            return max(a) > 1e-5 and min(a) < L - 1e-5 and max(b) > -w / 2 + 1e-5 and min(b) < w / 2 - 1e-5
        for co, no in ((p0 - sd * (w / 2), sd), (p0 + sd * (w / 2), sd), (p0, e), (p1, e)):
            bm.normal_update()
            fs = [f for f in bm.faces if f.normal.dot(n) > 0.99 and hits(f)]
            geom = fs + list({x for f in fs for x in f.edges}) + list({v for f in fs for v in f.verts})
            bmesh.ops.bisect_plane(bm, geom=geom, dist=1e-5, plane_co=co, plane_no=no)
        bm.normal_update()
        dead = []
        for f in bm.faces:
            if f.normal.dot(n) > 0.99:
                c = f.calc_center_median() - p0
                if abs(c.dot(sd)) < w / 2 - 1e-5 and 1e-5 < c.dot(e) < L - 1e-5:
                    dead.append(f)
        bmesh.ops.delete(bm, geom=dead, context='FACES')


def lama(g, p0, p1, n, w, t=0.008, lvl=0, col=None, cls=PAINT, bev=0.003):
    """Sacın üstüne yatan lama (ek, kenar lamaları): alt yüzü yok, yanları sacın düzlemine dek iner, yalnız üst kenarları
    pahlı. Altındaki sac skin(cuts=...) ile oyulur (_oy)."""
    p0, p1, n = Vector(p0), Vector(p1), Vector(n).normalized()
    e = (p1 - p0).normalized()
    sd = e.cross(n).normalized() * (w / 2)
    P = [p0 - sd, p1 - sd, p1 + sd, p0 + sd]
    bm = bmesh.new()
    lo = [bm.verts.new(q) for q in P]
    hi = [bm.verts.new(q + n * t) for q in P]
    top = bm.faces.new(hi)
    for i in range(4):
        j = (i + 1) % 4
        bm.faces.new((lo[i], lo[j], hi[j], hi[i]))
    bm.normal_update()
    mid = (p0 + p1) / 2 + n * (t / 2)
    for f in bm.faces:
        if f.normal.dot(f.calc_center_median() - mid) < 0:
            f.normal_flip()
    if bev > 0:
        bmesh.ops.bevel(bm, geom=list(top.edges), offset=bev, offset_type='OFFSET', segments=1, profile=0.5, affect='EDGES',
                        clamp_overlap=True)
    g.put(bm, col, cls, lvl=lvl)


def strap(g, p0, p1, n, w, t=0.008, lvl=1, col=None, cls=PAINT):
    """Yüzeye yatan ince şerit (ek levhası, berkitme sacı): p0→p1, normal n, en w; alttaki gizli yüzü yok."""
    p0, p1, n = Vector(p0), Vector(p1), Vector(n).normalized()
    e = (p1 - p0).normalized()
    s = e.cross(n).normalized() * (w / 2)
    P = [p0 - s, p0 + s, p0 + s + n * t, p0 - s + n * t, p1 - s, p1 + s, p1 + s + n * t, p1 - s + n * t]
    hexa(Drop(g, tuple(-n)), P, col, cls, bev=min(0.003, t * 0.4), lvl=lvl)


def angle_on(g, p0, p1, n1, n2, a=0.06, t=0.008, lvl=1, col=None):
    """İç köşe köşebendi: p0→p1 köşe çizgisi boyunca, kolları n1 ve n2 yönünde (iki yüzeyin üstüne yatar)."""
    p0, p1 = Vector(p0), Vector(p1)
    n1, n2 = Vector(n1).normalized(), Vector(n2).normalized()
    for (na, nb) in ((n1, n2), (n2, n1)):
        # kol: nb yüzeyinin üstünde (nb normali), na yönünde a kadar uzanır
        q0, q1 = p0 + na * (a / 2), p1 + na * (a / 2)
        strap(g, q0, q1, nb, a, t, lvl, col)


def build(g):
    base(g)
    yaw(g)
    pitch(g)
    recoil(g)


# ================================================================ taban (beton yuva)
def round_(g, p, d, lvl=None, spent=False):
    """120×851R fişek (mermi 23,4 kg; toplam ~1,31 m): kovan, bakır şerit, mermi, zaman tapası; spent: boş kovan."""
    if spent:
        M, _ = look(p, Vector(p) + Vector(d))
        with g.at(M):
            r = 0.060
            lathe(g, (0, 0, 0), 'z', [(0.0, 0.0), (r * 1.25, 0.0), (r * 1.25, 0.012), (r * 1.06, 0.016), (r * 1.08, 0.70), (r * 1.02, 0.851),
                                      (r * 0.97, 0.851), (r * 1.01, 0.70), (r * 1.0, 0.03), (0.0, 0.03)], BRASS_C, BRASS, n=14, lvl=lvl)
        return
    shell(g, p, d, 120, 0.851, 0.46, col_proj=PROJ, fuze=True, band=True, lvl=lvl, n=14, case_col=BRASS_C, case_cls=BRASS,
          fuze_col=FUZE, ogive=0.42)


def base(g):
    rnd = random.Random(1203)
    with g.part('base'):
        # Beton taban (yuvanın tabanı): üstü 5 cm, kenarı pahlı (alt yüzü yok)
        cyl(Drop(g, DOWN), (0, 0.025, 0), 3.0, 0.05, 'y', 0x8E8A80, CONCRETE, n=64, r2=2.9)
        # Halka çevresindeki su oluğu (tabanda sığ yiv: koyu)
        with g.lvl(1):
            annulus(g, 0.0515, 1.44, 1.56, 64, 0x5E5A52, CONCRETE)
        # Dilimli bordür halkası: 24 dilim, dış ve üst yüz (iç yüz ve dip görünmez), dilim aralarında derz; her dilimde akıtma
        # deliği (turret.jpg)
        nseg = 24
        gap = 0.012 / RG1
        for k in range(nseg):
            a0 = 2 * math.pi * k / nseg + gap / 2
            a1 = 2 * math.pi * (k + 1) / nseg - gap / 2
            bm = bmesh.new()
            m = 4
            outer_lo, outer_hi, inner_hi, inner_lo = [], [], [], []
            for i in range(m + 1):
                a = a0 + (a1 - a0) * i / m
                ca, sa = math.cos(a), math.sin(a)
                outer_lo.append(bm.verts.new((RG1 * sa, 0.04, RG1 * ca)))
                outer_hi.append(bm.verts.new((RG1 * sa, 0.385, RG1 * ca)))
                inner_hi.append(bm.verts.new(((RG1 - 0.03) * sa, 0.40, (RG1 - 0.03) * ca)))
                inner_lo.append(bm.verts.new((RG0 * sa, 0.40, RG0 * ca)))
            for i in range(m):
                for ring_a, ring_b in ((outer_lo, outer_hi), (outer_hi, inner_hi), (inner_hi, inner_lo)):
                    f = bm.faces.new((ring_a[i], ring_a[i + 1], ring_b[i + 1], ring_b[i]))
            # dilim uçları
            for i, sgn in ((0, -1), (m, 1)):
                f = bm.faces.new((outer_lo[i], outer_hi[i], inner_hi[i], inner_lo[i], bm.verts.new((RG0 * math.sin(a0 if i == 0 else a1), 0.04,
                                                                                                    RG0 * math.cos(a0 if i == 0 else a1)))))
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
            g.put(bm, 0x9A958A, CONCRETE)
            # akıtma deliği: dış yüzde koyu dikdörtgen (dilimin ortasında, dipte)
            am = (a0 + a1) / 2
            with g.lvl(1):
                box(g, ((RG1 + 0.002) * math.sin(am), 0.11, (RG1 + 0.002) * math.cos(am)), (0.12, 0.07, 0.006), 0x1E1D1A, CONCRETE,
                    M=Ry(am))
        # Çelik ray (bordürün üstünde; güvertenin altında kalır, somunları çizilmedi)
        lathe(g, (0, 0, 0), 'y', [(RAIL_R - 0.04, 0.40), (RAIL_R + 0.04, 0.40), (RAIL_R + 0.04, 0.415), (RAIL_R + 0.022, 0.418),
                                  (RAIL_R + 0.022, 0.432), (RAIL_R - 0.022, 0.432), (RAIL_R - 0.022, 0.418), (RAIL_R - 0.04, 0.415)],
              STEEL_C, STEEL, n=72, closed=True, lvl=1)
        # Hazır mermi sehpası (ahşap, iki kat, arkada): fişekler yan yana yatık
        rack(g, (0.0, 0.0, -3.35), 0.0, rnd)
        # Sandıklar ve boş kovanlar
        sandik(g, (2.75, 0.0, -2.55), (0.62, 0.30, 0.42), ry=0.65)
        sandik(g, (2.95, 0.0, -1.80), (0.62, 0.30, 0.42), ry=0.95, lid=False)
        sandik(g, (2.98, 0.30, -1.85), (0.62, 0.30, 0.42), ry=1.02)
        for k in range(4):
            a = math.radians(-150 + rnd.uniform(-25, 25) + k * 16)
            r = rnd.uniform(3.1, 3.5)
            p = Vector((r * math.sin(a), 0.075, r * math.cos(a)))
            yaw_ = rnd.uniform(0, 2 * math.pi)
            round_(g, p, (math.sin(yaw_), 0.0, math.cos(yaw_)), lvl=1, spent=True)


def sandik(g, c, s, ry=0.0, lid=True, lvl=0):
    """Ahşap mermi sandığı (kitin crate'i gibi, gizli yüzsüz): gövdenin dibi yok, kapaklıysa üstü de yok (kapak dipsiz kutu
    olarak oturur). Kitin kapalı ince kapağı uzak görünüşte çöküp altındaki kara pişmiş üstü açıyordu. Çelik köşeler ve
    kuşaklar düzey 1 (izleri birkaç cm), ip tutamaklar 2."""
    sx, sy, sz = s
    with g.at(Tr(*c) @ Ry(ry)):
        box(Drop(g, *((DOWN, UP) if lid else (DOWN,))), (0, sy / 2, 0), (sx, sy, sz), WOOD_C, WOOD, bev=0.006, pat=P_PLANK, lvl=lvl)
        if lid:
            box(Drop(g, DOWN), (0, sy + 0.008, 0), (sx + 0.012, 0.016, sz + 0.012), WOOD_C, WOOD, bev=0.004, pat=P_PLANK, lvl=lvl)
            with g.lvl(1):
                # arkada iki menteşe, önde kilit dili: kapağın kenarıyla gövdenin duvarına geçer (kapak gövdeye bağlı)
                for x in (-sx * 0.3, sx * 0.3):
                    box(g, (x, sy - 0.012, -(sz / 2 + 0.004)), (0.05, 0.05, 0.010), STEEL_C, STEEL, bev=0.002)
                box(g, (0, sy - 0.015, sz / 2 + 0.004), (0.04, 0.056, 0.010), STEEL_C, STEEL, bev=0.002)
        with g.lvl(1):
            for x in (-1, 1):
                for z in (-1, 1):
                    box(g, (x * (sx / 2 - 0.01), sy / 2, z * (sz / 2 - 0.01)), (0.028, sy * 0.98, 0.028), STEEL_C, STEEL, bev=0.003)
            for z in (-1, 1):
                for y in (sy * 0.25, sy * 0.78):
                    strap(g, (-sx / 2 + 0.014, y, z * sz / 2), (sx / 2 - 0.014, y, z * sz / 2), (0, 0, z), 0.03, 0.006, col=STEEL_C,
                          cls=STEEL)
            for x in (-1, 1):
                tube(g, [(x * (sx / 2 + 0.005), sy * 0.6, -sz * 0.18), (x * (sx / 2 + 0.03), sy * 0.52, -sz * 0.1),
                         (x * (sx / 2 + 0.03), sy * 0.52, sz * 0.1), (x * (sx / 2 + 0.005), sy * 0.6, sz * 0.18)], 0.008, ROPE_C, ROPE,
                     n=6, lvl=2)


def rack(g, c, ry, rnd):
    """Ahşap hazır mermi sehpası: iki yan çerçeve, iki katta beşik kalaslar (oyuklu), üstünde fişekler (burun dışa)."""
    L, W = 1.10, 0.90   # sehpa boyu (fişek ekseni boyunca x) ve derinliği (z)
    with g.at(Tr(*c) @ Ry(ry)):
        ZU = W / 2 + 0.045   # dikmeler fişeklerin dışında
        for s in (-1, 1):
            # yan çerçeve: iki dikme, iki yatay
            for z in (-ZU, ZU):
                box(g, (s * L * 0.42, 0.33, z), (0.07, 0.66, 0.07), WOOD_C, WOOD, bev=0.006, pat=P_PLANK)
            for y in (0.12, 0.42):
                box(g, (s * L * 0.42, y, 0.0), (0.07, 0.06, 2 * ZU + 0.07), WOOD_C, WOOD, bev=0.006, pat=P_PLANK)
        for y in (0.15, 0.45):
            for s in (-1, 1):
                # beşik kalası (oyuklu üst kenar)
                pts = [(-W / 2 - 0.04, y), (W / 2 + 0.04, y)]
                prof = [(W / 2 + 0.04, y + 0.06)]
                for k in range(5, -1, -1):
                    zc = -W / 2 + 0.075 + k * (W - 0.15) / 5
                    prof += [(zc + 0.06, y + 0.06), (zc + 0.035, y + 0.035), (zc - 0.035, y + 0.035), (zc - 0.06, y + 0.06)]
                prof += [(-W / 2 - 0.04, y + 0.06)]
                plate(g, pts + prof, [], s * L * 0.42 - 0.03, s * L * 0.42 + 0.03, 'zy', WOOD_C, WOOD, bev=0.004, pat=P_PLANK)
        with g.lvl(2):
            for s in (-1, 1):
                for z in (-ZU, ZU):
                    for y in (0.12, 0.42):
                        hexnut(g, (s * (L * 0.42 + 0.035), y, z), (s, 0, 0), 0.02, col=STEEL_C, cls=STEEL, washer=False)
        # fişekler: alt kat dolu (6), üst katta 4
        for y, cnt in ((0.15, 6), (0.45, 4)):
            for k in range(cnt):
                zc = -W / 2 + 0.075 + k * (W - 0.15) / 5
                round_(g, (-0.62, y + 0.093, zc), (1, 0, 0), lvl=0 if y < 0.3 else 1)


# ================================================================ dönen kısım: güverte, kulaklar, muhafaza
ZT, ZB = zg(YR), zr(YR)        # çatı ortasının ön ve arka kenarı
ZGW, ZRW = zg(YW), zr(YW)      # yan duvar üstünün ön ve arka ucu
PLATES = {'front': ((0, 0, 1), (0, 0, ZF)), 'glacis': (tuple(GN), (0, YG0, ZF)), 'roof': ((0, 1, 0), (0, YR, 0))}


def plate_of(name, s=1):
    if name == 'side':
        return (s, 0, 0), (s * HX, 0, 0)
    if name == 'slope':
        return tuple(SN[0 if s > 0 else 1]), (s * HX, YW, 0)
    return PLATES[name]


def meet(a, b, Q, sa=1, sb=1):
    """İki levhanın iç yüzlerinin (astar) kesişim çizgisinde Q'ya en yakın nokta."""
    (nA, PA), (nB, PB) = plate_of(a, sa), plate_of(b, sb)
    nA, nB = Vector(nA).normalized(), Vector(nB).normalized()
    e = nA.cross(nB).normalized()
    M = Matrix((nA, nB, e))
    rhs = Vector((nA.dot(Vector(PA)) - HT, nB.dot(Vector(PB)) - HT, e.dot(Vector(Q))))
    return M.inverted() @ rhs


def corner(g, a, b, Q0, Q1, sa=1, sb=1, w=0.065, t=0.009, lvl=1):
    """İç köşe köşebendi iki levhanın astarında: kolları kendi yüzeyine yatar, köşeden uzağa uzanır."""
    p0, p1 = meet(a, b, Q0, sa, sb), meet(a, b, Q1, sa, sb)
    e = (p1 - p0).normalized()
    mA, mB = -Vector(plate_of(a, sa)[0]).normalized(), -Vector(plate_of(b, sb)[0]).normalized()
    for m_on, m_other in ((mA, mB), (mB, mA)):
        d = e.cross(m_on).normalized()
        if d.dot(m_other) < 0:
            d = -d
        strap(g, p0 + d * (w / 2), p1 + d * (w / 2), m_on, w, t, lvl)


def on_glacis(x, y, out=0.0):
    return Vector((x, y, zg(y))) + GN * out


def on_slope(s, x, z, out=0.0):
    return Vector((x, yroof(x), z)) + SN[0 if s > 0 else 1] * out


def yaw(g):
    with g.part('yaw'):
        deck(g)
        for s in (1, -1):
            bracket(g, s)
        transom(g)
        if not ACIK:
            housing(g)
            housing_details(g)
        stations_left(g)
        station_fuze(g)
        drives(g)


def deck(g):
    # Güverte: 12 mm baklava sac (alt yüzü yok), altında makara yolu bileziği ve makaralar (bordür rayında). 4 cm kalın kutu
    # uzak görünüşte alt kenarına çöküyor, duvar diplerinde güvertenin arkasında kara pişmiş astar şeridi açıyordu.
    boxr(Drop(g, DOWN, (1, 0, 0), (-1, 0, 0), (0, 0, 1)), -(HX - HT), HX - HT, DECK - 0.012, DECK, ZR, ZF - HT, cls=PAINT, pat=P_TREAD,
         bev=0.004)
    with g.lvl(1):
        for k in range(16):
            a = 2 * math.pi * (k + 0.5) / 16
            rad = Vector((math.sin(a), 0, math.cos(a)))
            c = rad * RAIL_R + Vector((0, 0.454, 0))
            cyl(g, c, 0.022, 0.05, tuple(rad), STEEL_C, STEEL, n=10)
            # çatal: makara milinin iki ucunda güverteden sarkan kulaklar
            for sg in (-1, 1):
                q = c + rad * (sg * 0.033)
                box(g, (q.x, 0.462, q.z), (0.06, 0.036, 0.012), M=Ry(a))
        # makara yolu bileziği (çatalları taşır; üstü güverte sacının içinde, açık)
        lathe(g, (0, 0, 0), 'y', [(RAIL_R - 0.045, DECK - 0.001), (RAIL_R - 0.045, 0.48), (RAIL_R + 0.045, 0.48), (RAIL_R + 0.045, DECK - 0.001)],
              n=64)


BRK_FRONT = [(-1.05, DECK), (1.30, DECK), (0.30, 2.48)]
BRK_HEAD = 0.38


def bracket_outline():
    pts = list(BRK_FRONT)
    for k in range(19):
        psi = math.radians(-25 + 225 * k / 18)
        pts.append((TZ + BRK_HEAD * math.cos(psi), TY + BRK_HEAD * math.sin(psi)))
    pts.append((-0.86, 1.00))
    return pts


BRK = bracket_outline()


def bracket(g, s):
    """Kaz boynu perçinli kutu kulak (w1): yan levhalar x 0,70–0,94, muylu yatağı tepede arkada; tabanda köşebent ve cıvatalar."""
    xi, xo = s * BX0, s * BX1
    prism(g, BRK, min(xi, xo), max(xi, xo), 'zy', bev=0.012)
    # Muylu yatağı (dış yüzde yuvarlak gövde, cıvatalı kapak), iç yüzde ince bilezik
    cyl(g, (s * (BX1 + 0.03), TY, TZ), 0.21, 0.06, 'x', n=32, bev=0.01)
    cyl(g, (s * (BX1 + 0.066), TY, TZ), 0.15, 0.012, 'x', n=28, bev=0.003)
    with g.lvl(1):
        cyl(g, (s * (BX0 - 0.006), TY, TZ), 0.20, 0.012, 'x', n=28, bev=0.003)
    with g.lvl(2):
        bring(g, (s * (BX1 + 0.06), TY, TZ), (s, 0, 0), 0.175, 10, 0.03, a0=0.3)
        grease(g, (s * (BX1 + 0.03), TY + 0.209, TZ), UP, 0.012)
    # Taban köşebentleri (dış ve iç) ve cıvataları
    for xf, d in ((xo, s), (xi, -s)):
        boxr(Drop(g, DOWN), min(xf, xf + d * 0.11), max(xf, xf + d * 0.11), DECK, DECK + 0.014, -1.05, 1.30, bev=0.003)
        boxr(Drop(g, (-d, 0, 0)), min(xf, xf + d * 0.013), max(xf, xf + d * 0.013), DECK, DECK + 0.13, -1.05, 1.30, bev=0.003)
        with g.lvl(2):
            xm = xf + d * 0.065
            bolts(g, (xm, DECK + 0.014, -0.95), (xm, DECK + 0.014, 1.20), 9, UP, 0.034)
    # Perçin sıraları: iki yüzde ön eğik kenar, boyun, baş, arka kenar ve alt köşebent boyunca
    with g.lvl(2):
        for xf, nx in ((xo, s), (xi, -s)):
            def P(z, y, dx=0.0):
                return (xf + nx * dx, y, z)
            e = Vector((0.30 - 1.30, 2.48 - DECK))
            inn = Vector((-e.y, e.x)).normalized() * 0.045
            a0 = Vector((1.30, DECK)) + e * 0.12 + inn
            a1 = Vector((1.30, DECK)) + e * 0.97 + inn
            rv_pitch(g, P(a0.x, a0.y), P(a1.x, a1.y), (nx, 0, 0), 0.012, 0.16)
            rv_pitch(g, P(0.25, 2.445), P(-0.13, 2.555), (nx, 0, 0), 0.012, 0.16)
            for k in range(1, 12):
                psi = math.radians(-20 + 215 * k / 12)
                rv(g, P(TZ + (BRK_HEAD - 0.045) * math.cos(psi), TY + (BRK_HEAD - 0.045) * math.sin(psi)), (nx, 0, 0), 0.012)
            rv_pitch(g, P(-0.815, 2.52), P(-0.815, 1.02), (nx, 0, 0), 0.012, 0.16)
            rv_pitch(g, P(-0.98, DECK + 0.085, 0.013), P(1.22, DECK + 0.085, 0.013), (nx, 0, 0), 0.011, 0.19)
    tag1(g, (s * (BX1 + 0.001), 1.05, 0.35), (s, 0, 0), (0, 1, 0), 0.14, 0.09)


def transom(g):
    """Kulakları önde bağlayan kutu kuşak (güvertede; tahmin)."""
    boxr(Drop(g, DOWN), -BX0, BX0, DECK, DECK + 0.28, 0.72, 0.98, bev=0.01)
    with g.lvl(2):
        for z in (0.72, 0.98):
            rv_pitch(g, (-BX0 + 0.06, DECK + 0.24, z + (0.0 if z > 0.8 else 0.0)), (BX0 - 0.06, DECK + 0.24, z), (0, 0, 1 if z > 0.8 else -1), 0.011, 0.19)


def dis_lamalar():
    """Dış ek lamaları (ref 02): ön levhada ve eğik ön levhada x ±0,75; yarığın iki kenarı ve alt ucu, çatıda yarık kenarları."""
    L = {'front': [], 'glacis': [], 'roof': []}
    for x in (-0.75, 0.75):
        L['front'].append(((x, 0.50, ZF), (x, YG0, ZF), 0.14))
        L['glacis'].append((on_glacis(x, YG0), on_glacis(x, YR - 0.01), 0.14))
    for s in (1, -1):
        L['glacis'].append((on_glacis(s * (SX + 0.04), SY0), on_glacis(s * (SX + 0.04), YR - 0.005), 0.08))
        L['roof'].append(((s * (SX + 0.04), YR, ZT), (s * (SX + 0.04), YR, SZ1 - 0.04), 0.08))
    L['glacis'].append((on_glacis(-SX - 0.08, SY0 - 0.04), on_glacis(SX + 0.08, SY0 - 0.04), 0.08))
    return L


def ic_lamalar():
    """Arka kenarların iç lamaları (ref 04: perçinli kenarlar): yan duvarlarda üç parça, çatının arka kenarında bir."""
    L = {'roof': [((-XR + 0.02, YR - HT, ZB + 0.045), (XR - 0.02, YR - HT, ZB + 0.045), 0.08)]}
    e = Vector((ZRW - ZR, YRT - YRB)).normalized()
    inn = Vector((e.y, -e.x))
    q0 = Vector((ZR, YRB)) + inn * 0.045
    q1 = Vector((ZRW, YRT)) + inn * 0.045
    for s in (1, -1):
        xl = s * (HX - HT)
        L[s] = [((xl, YRB, ZR + 0.045), (xl, DECK, ZR + 0.045), 0.08),
                ((xl, q0.y, q0.x), (xl, q1.y, q1.x), 0.08),
                ((xl, q1.y, ZRW + 0.045), (xl, YW - 0.03, ZRW + 0.045), 0.08)]
    return L


def housing(g):
    """Zırh muhafaza: dış kabuk ve iç astar ayrı (skin); arkası açık, namlu yarığı ön levhadan çatıya. Lamaların altı oyuk."""
    D_, I_ = dis_lamalar(), ic_lamalar()
    skin(g, [(-HX, 0.48, ZF), (HX, 0.48, ZF), (HX, YG0, ZF), (-HX, YG0, ZF)], (0, 0, 1), free=(0,), cuts=D_['front'])
    G = [(-HX, YG0), (HX, YG0), (HX, YW), (XR, YR), (SX, YR), (SX, SY0), (-SX, SY0), (-SX, YR), (-XR, YR), (-HX, YW)]
    skin(g, [(x, y, zg(y)) for x, y in G], GN, free=(4, 5, 6), cuts=D_['glacis'])
    R_ = [(-XR, ZT), (-SX, ZT), (-SX, SZ1), (SX, SZ1), (SX, ZT), (XR, ZT), (XR, ZB), (-XR, ZB)]
    skin(g, [(x, YR, z) for x, z in R_], (0, 1, 0), free=(1, 2, 3, 6), cuts=D_['roof'], cuts_in=I_['roof'])
    for i, s in enumerate((1, -1)):
        skin(g, [(s * XR, YR, ZT), (s * HX, YW, ZGW), (s * HX, YW, ZRW), (s * XR, YR, ZB)], SN[i], free=(2,))
        W = [(ZF, 0.48), (ZF, YG0), (ZGW, YW), (ZRW, YW), (ZRW, YRT), (ZR, YRB), (ZR, 0.48)]
        skin(g, [(s * HX, y, z) for z, y in W], (s, 0, 0), free=(3, 4, 5, 6), cuts_in=I_[s])


def housing_details(g):
    # İç köşebentler (düzey 1)
    corner(g, 'front', 'glacis', (-HX + 0.03, YG0, ZF), (HX - 0.03, YG0, ZF))
    for s in (1, -1):
        corner(g, 'side', 'front', (s * HX, DECK + 0.02, ZF), (s * HX, YG0 - 0.01, ZF), sa=s)
        corner(g, 'side', 'glacis', (s * HX, YG0 + 0.01, ZF), (s * HX, YW - 0.02, ZGW), sa=s)
        corner(g, 'side', 'slope', (s * HX, YW, ZGW - 0.04), (s * HX, YW, ZRW + 0.06), sa=s, sb=s)
        corner(g, 'slope', 'roof', (s * XR, YR, ZT - 0.04), (s * XR, YR, ZB + 0.04), sa=s)
        corner(g, 'glacis', 'roof', (s * (SX + 0.03), YR, ZT), (s * (XR - 0.01), YR, ZT))
        corner(g, 'glacis', 'slope', (s * (XR + 0.01), YR, ZT), (s * (HX - 0.03), YW, ZGW), sb=s)
        n_in = (-s, 0, 0)
        xl = s * (HX - HT)
        # Arka kenarların iç lamaları (ref 04: perçinli kenarlar; düzey 0, astar altında oyuk)
        for p0, p1, w in ic_lamalar()[s]:
            lama(g, p0, p1, n_in, w, 0.01)
        # Dik berkitmeler (duvardan dik duran lama)
        for z in (0.05, -0.70):
            top = YW - 0.06 if z < ZGW else lerp(YG0, YW, (ZF - z) / (ZF - ZGW)) - 0.06
            strap(g, (xl, DECK, z), (xl, top, z), n_in, 0.012, 0.075)
        # Alt dirsekler (ref 04: eğik destekler): arkada ve önde, duvarla güverte arasında üçgen sac
        for z in (-1.30, 1.28):
            prism(g, [(s * (HX - HT), DECK), (s * (HX - HT), DECK + 0.62), (s * (HX - 0.62), DECK)], z - 0.006, z + 0.006, 'xy', bev=0.002)
        # Çatı kirişleri (iç, aşağı sarkan lama): yarığın önünde bölünmüş, arkasında boydan boya
        i = 0 if s > 0 else 1
        for z in (-0.45, -1.55, -2.45):
            p0 = Vector((s * (XR + 0.02), yroof(XR + 0.02), z)) - SN[i] * HT
            p1 = Vector((s * (HX - 0.05), yroof(HX - 0.05), z)) - SN[i] * HT
            strap(g, p0, p1, -SN[i], 0.012, 0.10)
            x_in = s * (SX + 0.03) if z > SZ1 else 0.0
            strap(g, (s * XR, YR - HT, z), (x_in, YR - HT, z), DOWN, 0.012, 0.10)
    # Çatının arka kenarı (iç lama)
    for p0, p1, w in ic_lamalar()['roof']:
        lama(g, p0, p1, DOWN, w, 0.01)
    # Ek lamaları (dış; ön levhada ve eğik levhada x ±0,75; ref 02) ve yarık kenarları: düzey 0, altları oyuk
    D_ = dis_lamalar()
    for key, nrm in (('front', (0, 0, 1)), ('glacis', GN), ('roof', UP)):
        for p0, p1, w in D_[key]:
            lama(g, p0, p1, nrm, w, 0.008)
    # Merdiven basamakları (U demir, solda, ek lamasının üstünden; ref 02)
    with g.lvl(1):
        def rung(p, n):
            p, n = Vector(p), Vector(n)
            sd = Vector((1, 0, 0))
            tube(g, [p - sd * 0.15, p - sd * 0.15 + n * 0.11, p + sd * 0.15 + n * 0.11, p + sd * 0.15], 0.011, None, PAINT, n=8)
        for y in (0.80, 1.10, 1.40, 1.70, 2.00):
            rung((0.75, y, ZF), (0, 0, 1))
        for k in range(6):
            rung(on_glacis(0.75, 2.30 + k * 0.25), GN)
    # Perçinler (dış yüz)
    with g.lvl(2):
        R = 0.012
        for s in (1, -1):
            nx = (s, 0, 0)
            X = s * HX

            def W(z, y):
                return (X, y, z)
            rv_pitch(g, W(ZR + 0.04, 0.50), W(ZF - 0.04, 0.50), nx, R)
            rv_pitch(g, W(ZF - 0.035, 0.58), W(ZF - 0.035, YG0 - 0.02), nx, R)
            e = Vector((ZGW - ZF, YW - YG0)).normalized()
            inn = Vector((-e.y, e.x))   # duvarın içine (geri ve aşağı)
            q0, q1 = Vector((ZF, YG0)) + inn * 0.035, Vector((ZGW, YW)) + inn * 0.035
            rv_pitch(g, W(q0.x, q0.y + 0.03), W(q1.x, q1.y - 0.03), nx, R)
            rv_pitch(g, W(ZGW - 0.07, YW - 0.035), W(ZRW + 0.07, YW - 0.035), nx, R)
            e = Vector((ZRW - ZR, YRT - YRB)).normalized()
            inn = Vector((e.y, -e.x))
            q0, q1 = Vector((ZR, YRB)) + inn * 0.035, Vector((ZRW, YRT)) + inn * 0.035
            rv_pitch(g, W(q0.x, q0.y), W(q1.x, q1.y), nx, R)
            rv_pitch(g, W(ZRW + 0.035, q1.y + 0.10), W(ZRW + 0.035, YW - 0.07), nx, R)
            rv_pitch(g, W(ZR + 0.035, 0.58), W(ZR + 0.035, YRB - 0.02), nx, R)
            for dz in (-0.04, 0.04):
                rv_pitch(g, W(-0.50 + dz, 0.56), W(-0.50 + dz, YW - 0.08), nx, R)
            rv_pitch(g, (s * (HX - 0.035), 0.56, ZF), (s * (HX - 0.035), YG0 - 0.03, ZF), (0, 0, 1), R)
            rv_pitch(g, on_glacis(s * (HX - 0.035), YG0 + 0.04), on_glacis(s * (HX - 0.035), YW - 0.04), GN, R)
            rv_pitch(g, on_glacis(s * (SX + 0.04), SY0 + 0.03, 0.008), on_glacis(s * (SX + 0.04), YR - 0.03, 0.008), GN, R * 0.9, 0.15)
            rv_pitch(g, (s * (SX + 0.04), YR + 0.008, ZT - 0.04), (s * (SX + 0.04), YR + 0.008, SZ1 - 0.02), UP, R * 0.9, 0.15)
            rv_pitch(g, (s * (XR - 0.035), YR, ZT - 0.05), (s * (XR - 0.035), YR, ZB + 0.05), UP, R)
            i = 0 if s > 0 else 1
            rv_pitch(g, on_slope(s, s * (HX - 0.035), ZGW - 0.06), on_slope(s, s * (HX - 0.035), ZRW + 0.06), SN[i], R)
            rv_pitch(g, on_slope(s, s * (XR + 0.05), zr(yroof(XR + 0.05)) + 0.035), on_slope(s, s * (HX - 0.06), zr(YW) + 0.035), SN[i], R)
            rv_pitch(g, on_slope(s, s * (XR + 0.05), zg(yroof(XR + 0.05)) - 0.035), on_slope(s, s * (HX - 0.06), zg(YW) - 0.035), SN[i], R)
            rv_pitch(g, (s * (SX + 0.10), YR, ZT - 0.035), (s * (XR - 0.06), YR, ZT - 0.035), UP, R)
        rv_pitch(g, (-HX + 0.05, 0.50, ZF), (HX - 0.05, 0.50, ZF), (0, 0, 1), R)
        rv_pitch(g, (-HX + 0.05, YG0 - 0.035, ZF), (HX - 0.05, YG0 - 0.035, ZF), (0, 0, 1), R)
        rv_pitch(g, on_glacis(-HX + 0.05, YG0 + 0.03), on_glacis(HX - 0.05, YG0 + 0.03), GN, R)
        for x in (-0.75, 0.75):
            for dx in (-0.045, 0.045):
                rv_pitch(g, (x + dx, 0.56, ZF + 0.008), (x + dx, YG0 - 0.05, ZF + 0.008), (0, 0, 1), R * 0.9, 0.15)
                rv_pitch(g, on_glacis(x + dx, YG0 + 0.06, 0.008), on_glacis(x + dx, YR - 0.05, 0.008), GN, R * 0.9, 0.15)
        rv_pitch(g, on_glacis(-SX - 0.06, SY0 - 0.04, 0.008), on_glacis(SX + 0.06, SY0 - 0.04, 0.008), GN, R * 0.9, 0.15)
        rv_pitch(g, (-XR + 0.05, YR, ZB + 0.035), (XR - 0.05, YR, ZB + 0.035), UP, R)
        rv_pitch(g, (-SX + 0.02, YR, SZ1 - 0.035), (SX - 0.02, YR, SZ1 - 0.035), UP, R, 0.15)


# ================================================================ nişancılar, tapacı, tahrikler (dönen kısım)
def disc_wheel(g, c, axis, R, col=None, lvl=None, windows=4):
    """Pres sac disk el çarkı (şekil 29): içbükey gövde, 4 pencere, kalın jant, göbek, döner tutamak. Ön ve arka yüz ayrı ada
    (kapalı ince disk seyreltmede çöküyor)."""
    rh, rw0, rw1, re = 0.05, 0.08, R - 0.04, R - 0.012
    radii = [rh, rw0, (rw0 + rw1) / 2, rw1, re]
    na = 32
    half = math.pi / windows * 0.55

    def zf(r):
        return -0.035 * (1 - (r - rh) / (re - rh))

    def win(a):
        for k in range(windows):
            d = (a - 2 * math.pi * (k + 0.5) / windows + math.pi) % (2 * math.pi) - math.pi
            if abs(d) < half:
                return True
        return False

    with g.at(Tr(*c) @ frame(axis)):
        for side, off in ((1, 0.0), (-1, -0.007)):
            bm = bmesh.new()
            rings = [[bm.verts.new((r * math.cos(2 * math.pi * k / na), r * math.sin(2 * math.pi * k / na), zf(r) + off)) for k in range(na)]
                     for r in radii]
            for i in range(len(radii) - 1):
                for k in range(na):
                    if i in (1, 2) and win(2 * math.pi * (k + 0.5) / na):
                        continue
                    k2 = (k + 1) % na
                    f = bm.faces.new((rings[i][k], rings[i][k2], rings[i + 1][k2], rings[i + 1][k]))
                    f.normal_update()
                    if f.normal.z * side < 0:
                        f.normal_flip()
            bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-7)
            g.put(bm, col, PAINT, lvl=lvl)
        torus(g, (0, 0, 0.0), 'z', re, 0.014, col, PAINT, n=36, m=8, pat=P_KNURL, lvl=lvl)
        cyl(g, (0, 0, -0.03), rh + 0.008, 0.07, 'z', col, PAINT, n=16, lvl=lvl, bev=0.006)
        cyl(g, (0, 0, 0.008), 0.026, 0.02, 'z', STEEL_C, STEEL, n=12, lvl=lvl)
        # döner tutamak (kara)
        a = math.pi / windows * 0.0
        cylp(g, (re * math.cos(a), re * math.sin(a), 0.0), (re * math.cos(a), re * math.sin(a), 0.03), 0.008, STEEL_C, STEEL, n=8, lvl=lvl)
        cylp(g, (re * math.cos(a), re * math.sin(a), 0.028), (re * math.cos(a), re * math.sin(a), 0.125), 0.016, BLACK_C, BLACK, n=10, r2=0.014, lvl=lvl)


def column(g, c, h, rb=0.13, r0=0.07, r1=0.06, rt=0.075, nb=4):
    """Döküm direk: cıvatalı taban flanşı, hafif konik gövde, üst flanş (c tabanın ortası)."""
    lathe(g, c, 'y', [(rb, 0.0), (rb, 0.02), (rb * 0.7, 0.05), (r0, 0.12), (r1, h - 0.04), (rt, h - 0.02), (rt, h), (0.0, h)], n=20)
    with g.lvl(2):
        for k in range(nb):
            a = 2 * math.pi * (k + 0.5) / nb
            hexnut(g, (c[0] + (rb - 0.025) * math.sin(a), c[1] + 0.02, c[2] + (rb - 0.025) * math.cos(a)), UP, 0.026, washer=False)


def counter_box(g, c, w=0.30, h=0.20, d=0.13, lvl=None):
    """İki pencereli veri alıcısı (şekil 29): kutu, iki dikdörtgen sayaç penceresi (beyaz, kara çerçeve, cam); yüzü +z."""
    box(g, (c[0], c[1], c[2] - d / 2), (w, h, d), bev=0.012, lvl=lvl)
    for sx in (-1, 1):
        x = c[0] + sx * w * 0.23
        boxr(g, x - 0.055, x + 0.055, c[1] - 0.012, c[1] + 0.058, c[2] - 0.004, c[2] + 0.010, BLACK_C, BLACK, bev=0.003, lvl=lvl)
        boxr(g, x - 0.042, x + 0.042, c[1] + 0.001, c[1] + 0.045, c[2] + 0.009, c[2] + 0.0105, DIAL_C, DIAL, lvl=lvl)
        boxr(g, x - 0.044, x + 0.044, c[1] - 0.001, c[1] + 0.047, c[2] + 0.0106, c[2] + 0.0118, GLASS_C, GLASS, lvl=1)
    with g.lvl(2):
        for sx in (-1, 1):
            for sy in (-1, 1):
                hexnut(g, (c[0] + sx * (w / 2 - 0.02), c[1] + sy * (h / 2 - 0.02), c[2]), (0, 0, 1), 0.016, col=None, cls=PAINT, washer=False)
        tag1(g, (c[0], c[1] - h * 0.32, c[2] + 0.0005), (0, 0, 1), (0, 1, 0), 0.10, 0.035)


def drum_dial(g, c, r=0.085, h=0.08):
    """Yatay yönlendirme kadranı (şekil 29: silindirin üstünde yuvarlak kadran)."""
    cyl(g, (c[0], c[1] - h / 2, c[2]), r, h, 'y', n=24, bev=0.008)
    cyl(g, (c[0], c[1] + 0.001, c[2]), r * 0.82, 0.002, 'y', DIAL_C, DIAL, n=24)
    with g.lvl(1):
        torus(g, (c[0], c[1] + 0.004, c[2]), 'y', r * 0.86, 0.006, BRIGHT_C, BRIGHT, n=24, m=6)
        cyl(g, (c[0], c[1] + 0.005, c[2]), r * 0.83, 0.002, 'y', GLASS_C, GLASS, n=24)
    dial(g, (c[0], c[1] + 0.0025, c[2]), UP, (0, 0, 1), r * 0.8, 2.1)


def cable_run(g, pts, r=0.014, clips=()):
    """Zırhlı kablo (kara) ve kelepçeleri."""
    tube(g, pts, r, BLACK_C, RUBBER, n=8)
    with g.lvl(1):
        for (p, d) in clips:
            box(g, p, (0.035, 0.035, 0.035), STEEL_C, STEEL, bev=0.004, M=Matrix.Rotation(0.0, 4, 'Y') if d is None else d)


def station_layer(g, xc, which):
    """Sol nişancı (sırtı namluya): oturak, direk, dişli kutusu, disk el çarkı, iki pencereli alıcı, yatay kadran, gecikme
    ölçeği. which: 'E' yükseliş (içte), 'A' yön (dışta)."""
    zc = 0.30
    seat(g, (xc, 0.98, 0.86), yaw=math.pi, w=0.36, d=0.30, post=0.46)
    cyl(g, (xc, DECK + 0.008, 0.86), 0.07, 0.016, 'y', n=16, bev=0.004)
    column(g, (xc, DECK, zc), 0.70)
    box(g, (xc, 1.34, zc), (0.20, 0.26, 0.24), bev=0.02)
    with g.lvl(1):
        box(g, (xc, 1.475, zc), (0.16, 0.014, 0.20), bev=0.004)       # kapak
        cyl(g, (xc, 1.40, 0.45), 0.045, 0.06, 'z', n=16, bev=0.005)     # mil yatağı
    with g.lvl(2):
        for sx in (-1, 1):
            for sz in (-1, 1):
                hexnut(g, (xc + sx * 0.065, 1.482, zc + sz * 0.08), UP, 0.016, washer=False)
        grease(g, (xc + 0.10, 1.30, zc + 0.05), (1, 0, 0), 0.01)
    disc_wheel(g, (xc, 1.40, 0.50), (0, 0, 1), 0.20)
    # alıcı: dişli kutusunun üstünde boyunla
    cyl(g, (xc, 1.555, 0.27), 0.04, 0.17, 'y', n=12)
    counter_box(g, (xc, 1.74, 0.335))
    drum_dial(g, (xc + 0.17, 1.44, zc - 0.02))
    # gecikme ölçeği (voltmetre): alıcının üstünde direkte, hafif yukarı bakar
    cylp(g, (xc, 1.84, 0.27), (xc, 2.02, 0.27), 0.014, STEEL_C, STEEL, n=8)
    gauge(g, (xc, 2.09, 0.30), (0, 0.25, 1), (0, 1, 0), 0.07, BLACK_C, BLACK, needle=1.57 if which == 'E' else 1.45)
    # kablo: alıcının altından dişli kutusunun yanından direğe, güverte rakoruna
    x0 = xc - 0.115
    pts = [(xc - 0.10, 1.64, 0.25), (x0, 1.58, 0.25), (x0, 1.25, 0.25), (xc - 0.075, 1.17, zc), (xc - 0.075, 0.70, zc), (xc - 0.12, 0.60, zc),
           (xc - 0.17, DECK + 0.07, zc)]
    cable_run(g, pts, 0.013, clips=[((xc - 0.075, 1.0, zc), None), ((xc - 0.075, 0.80, zc), None)])
    box(g, (xc - 0.17, DECK + 0.03, zc), (0.07, 0.06, 0.07), STEEL_C, STEEL, bev=0.006)


def stations_left(g):
    station_layer(g, 1.27, 'E')
    station_layer(g, 1.85, 'A')


def station_fuze(g):
    """Sağda tapacı (şekil 30): büyük kollu el çarkı direkte, mekanik tapa kadranı, gecikme ölçeği; eğik mil sağ muyludaki
    konik dişli kutusuna (mil muylunun içinden beşiğe geçer)."""
    xc, zc = -1.20, -0.92
    column(g, (xc, DECK, zc), 1.08, rb=0.14, r0=0.08, r1=0.065, rt=0.085)
    box(g, (xc, 1.74, zc), (0.20, 0.30, 0.26), bev=0.02)
    cyl(g, (xc - 0.13, 1.76, zc), 0.045, 0.06, 'x', n=16, bev=0.005)
    handwheel(g, (xc - 0.18, 1.76, zc), (-1, 0, 0), 0.27, spokes=6, rim=0.018, hub=0.05)
    with g.lvl(2):
        for sy in (-1, 1):
            for sz in (-1, 1):
                hexnut(g, (xc - 0.10, 1.74 + sy * 0.11, zc + sz * 0.10), (-1, 0, 0), 0.016, washer=False)
        grease(g, (xc, 1.89, zc + 0.08), UP, 0.01)
    # mekanik tapa kadranı (dişli kutusunun üstünde, tapacıya dönük)
    dial_box(g, (xc - 0.02, 1.96, zc), (-0.7, 0.71, 0), (0.71, 0.7, 0), 0.17, 0.17, 0.09, n=1)
    # gecikme ölçeği direkte
    cylp(g, (xc + 0.04, 1.89, zc - 0.12), (xc + 0.04, 2.16, zc - 0.12), 0.014, STEEL_C, STEEL, n=8)
    gauge(g, (xc + 0.02, 2.22, zc - 0.12), (-1, 0.2, 0), (0, 1, 0), 0.07, BLACK_C, BLACK, needle=1.6)
    # eğik mil (iki ucunda kardan) ve sağ muyludaki konik dişli kutusu
    p0, p1 = Vector((xc + 0.05, 1.89, zc + 0.11)), Vector((-1.075, 2.58, -0.64))
    cylp(g, p0, p1, 0.022, STEEL_C, STEEL, n=10)
    with g.lvl(1):
        for p in (p0 + (p1 - p0) * 0.04, p0 + (p1 - p0) * 0.96):
            sphere(g, p, 0.035, STEEL_C, STEEL, n=10, m=5)
        cylp(g, p0 + (p1 - p0) * 0.3, p0 + (p1 - p0) * 0.7, 0.032, None, PAINT, n=12)   # mil kılıfı
    cyl(g, (-1.062, TY, TZ), 0.12, 0.10, 'x', n=24, bev=0.01)
    box(g, (-1.075, 2.63, -0.62), (0.09, 0.12, 0.12), bev=0.01)
    with g.lvl(2):
        bring(g, (-1.112, TY, TZ), (-1, 0, 0), 0.09, 6, 0.018)
    cable_run(g, [(xc + 0.04, 2.16, zc - 0.15), (xc + 0.06, 1.95, zc - 0.16), (xc + 0.112, 1.80, zc - 0.15), (xc + 0.112, 1.62, zc - 0.13),
                  (xc + 0.09, 1.0, zc - 0.07), (xc + 0.16, DECK + 0.06, zc - 0.05)], 0.012, clips=[((xc + 0.085, 1.25, zc - 0.10), None)])
    box(g, (xc + 0.17, DECK + 0.03, zc - 0.05), (0.07, 0.06, 0.07), STEEL_C, STEEL, bev=0.006)


PY_, PZ_ = TY + at_phi(1.077, 240)[1], TZ + at_phi(1.077, 240)[0]   # yükseliş pinyonu (dönen kısım)


def drives(g):
    # Yükseliş tahriki: pinyon (yayın dişleriyle), dişli kutusu, hidrolik motor, ayak (sol iç; tahmin)
    gear_ring(g, (0.20, PY_, PZ_), 'x', 0.075, 0.06, 14, 0.014, inner=0.025)
    cylp(g, (0.16, PY_, PZ_), (0.27, PY_, PZ_), 0.026, STEEL_C, STEEL, n=12)
    boxr(g, 0.25, 0.52, PY_ - 0.17, PY_ + 0.15, PZ_ - 0.16, PZ_ + 0.16, bev=0.02)
    cyl(g, (0.40, PY_ - 0.02, PZ_ + 0.38), 0.10, 0.44, 'z', n=24, bev=0.012)
    lathe(g, (0.40, PY_ - 0.02, PZ_ + 0.60), 'z', [(0.086, 0.0), (0.08, 0.025), (0.05, 0.055), (0.0, 0.06)], n=24)
    boxr(Drop(g, DOWN), 0.30, 0.48, DECK, PY_ - 0.17, PZ_ - 0.12, PZ_ + 0.12, bev=0.01)
    boxr(Drop(g, DOWN), 0.24, 0.54, DECK, DECK + 0.02, PZ_ - 0.20, PZ_ + 0.20, bev=0.004)
    with g.lvl(1):
        for z in (PZ_ - 0.12, PZ_ + 0.12):
            prism(g, [(z, DECK + 0.02), (z, DECK + 0.38), (z + (0.08 if z > PZ_ else -0.08), DECK + 0.02)], 0.385, 0.395, 'zy')
        for dx in (-0.05, 0.05):
            tube(g, [(0.40 + dx, PY_ - 0.095, PZ_ + 0.50), (0.40 + dx, PY_ - 0.30, PZ_ + 0.52), (0.40 + dx, 1.0, PZ_ + 0.52),
                     (0.40 + dx, DECK - 0.006, PZ_ + 0.40)], 0.012, STEEL_C, STEEL, n=8)
    with g.lvl(2):
        for x in (0.27, 0.51):
            for z in (PZ_ - 0.17, PZ_ + 0.17):
                hexnut(g, (x, DECK + 0.02, z), UP, 0.024, washer=False)
        bring(g, (0.52, PY_, PZ_), (1, 0, 0), 0.08, 6, 0.018)
        grease(g, (0.38, PY_ + 0.15, PZ_), UP, 0.01)
    g.oil.append(((0.20, PY_, PZ_), 0.12))
    # Dönüş tahriki (sağ önde; tahmin): elektrik motoru, hidrolik pompa ve valf bloğu, güverteye inen dişli kutusu
    cyl(g, (-1.62, 0.80, 0.78), 0.17, 0.52, 'z', n=28, bev=0.015)
    for z in (0.52, 1.04):
        lathe(g, (-1.62, 0.80, z), 'z', [(0.152, 0.0), (0.14, 0.025 * (1 if z > 0.8 else -1)), (0.06, 0.05 * (1 if z > 0.8 else -1)),
                                          (0.0, 0.055 * (1 if z > 0.8 else -1))], n=28)
    with g.lvl(1):
        for k in range(8):
            a = 2 * math.pi * k / 8
            box(g, (-1.62 + 0.172 * math.sin(a), 0.80 + 0.172 * math.cos(a), 0.78), (0.012, 0.02, 0.44), M=Rz(-a))  # soğutma kanatçıkları
        box(g, (-1.62, 0.99, 0.90), (0.12, 0.05, 0.14), bev=0.008)       # uç kutusu
    boxr(Drop(g, DOWN), -1.74, -1.50, DECK, 0.66, 0.60, 0.96, bev=0.01)  # motor ayağı
    boxr(Drop(g, DOWN), -1.82, -1.40, DECK, 0.96, 0.12, 0.48, bev=0.015)  # pompa ve valf bloğu
    boxr(Drop(g, DOWN), -1.87, -1.35, DECK, DECK + 0.02, 0.08, 0.52, bev=0.004)
    cyl(Drop(g, DOWN), (-1.25, (DECK + 0.90) / 2, 0.30), 0.10, 0.90 - DECK, 'y', n=20, bev=0.01)
    box(g, (-1.30, 0.86, 0.30), (0.20, 0.12, 0.22), bev=0.012)
    with g.lvl(1):
        gauge(g, (-1.8205, 0.80, 0.30), (-1, 0, 0), (0, 1, 0), 0.04)
        for x in (-1.56, -1.68):
            tube(g, [(x, 0.955, 0.36), (x, 1.03, 0.36), (x, 1.03, 0.60), (x, 0.962, 0.64)], 0.016, STEEL_C, STEEL, n=8)
    with g.lvl(2):
        for x in (-1.37, -1.23):
            for z in (0.22, 0.38):
                hexnut(g, (x, 0.92, z), UP, 0.018, washer=False)
        for x in (-1.85, -1.37):
            for z in (0.10, 0.50):
                hexnut(g, (x, DECK + 0.02, z), UP, 0.022, washer=False)
        tag1(g, (-1.50, 0.58, 0.4805), (0, 0, 1), (0, 1, 0), 0.09, 0.05)
    # Bağlantı kutusu (bilezik kolektörü; güvertede muyluların önünde, tahmin: arkası yüksek açıda tepsinin ve arka çerçevenin
    # süpürdüğü yer) ve güverteye inen boru kanalları
    boxr(Drop(g, DOWN), -0.18, 0.18, DECK, DECK + 0.22, 0.20, 0.46, bev=0.012)
    with g.lvl(1):
        boxr(g, -0.16, 0.16, DECK + 0.22, DECK + 0.235, 0.22, 0.44, bev=0.004)
        for x in (-0.12, 0.0, 0.12):
            tube(g, [(x, DECK + 0.10, 0.45), (x, DECK + 0.10, 0.54), (x, DECK - 0.012, 0.58)], 0.022, STEEL_C, STEEL, n=8)
    with g.lvl(2):
        for x in (-0.14, 0.14):
            for z in (0.24, 0.42):
                hexnut(g, (x, DECK + 0.235, z), UP, 0.016, washer=False)


# ================================================================ beşik (muylu ekseninde): yatak, silindirler, yay, tepsi
def pitch(g):
    with g.part('pitch'):
        cradle(g)
        recoil_cylinders(g)
        lower_cylinders(g)
        elev_arc(g)
        arch(g)
        rear_frame(g)
        tray(g)
        fuze_gear(g)


def cradle(g):
    """Yatak borusu (ref 12, c1): arkada flanş, önde dudak, iki uçta bronz burç; muylu kolları (kama halkasına değmesin diye
    r 0,15) ve kulakla aralarındaki pullar."""
    lathe(g, (0, 0, 0), 'z', [(0.203, -0.15), (0.32, -0.15), (0.32, -0.09), (0.295, -0.07), (0.29, 0.0), (0.29, 1.17), (0.31, 1.19),
                              (0.31, 1.25), (0.203, 1.25)], n=40, closed=True)
    lathe(g, (0, 0, 0), 'z', [(0.285, 0.56), (0.30, 0.57), (0.30, 0.63), (0.285, 0.64)], n=40, closed=True)
    with g.lvl(1):
        lathe(g, (0, 0, 0), 'z', [(0.2015, -0.163), (0.25, -0.163), (0.25, -0.149), (0.2015, -0.149)], BRASS_C, BRASS, n=40, closed=True)
        lathe(g, (0, 0, 0), 'z', [(0.2015, 1.249), (0.245, 1.249), (0.245, 1.261), (0.2015, 1.261)], BRASS_C, BRASS, n=40, closed=True)
    for s in (1, -1):
        cylp(g, (s * 0.235, 0, 0), (s * 0.68, 0, 0), 0.15, n=28, bev=0.01)
        with g.lvl(1):
            cyl(g, (s * 0.6835, 0, 0), 0.12, 0.007, 'x', STEEL_C, STEEL, n=24)   # muylu ile kulak arasındaki pul
    with g.lvl(2):
        for k in range(16):
            a = 2 * math.pi * (k + 0.5) / 16
            ph = math.degrees(a)
            if 30 < ph < 150 or 240 < ph < 300:
                continue   # silindir flanşlarının ve geri getiricinin altı
            hexnut(g, (0.305 * math.cos(a), 0.305 * math.sin(a), -0.15), (0, 0, -1), 0.024, washer=False)
        grease(g, (0.0, 0.31, 1.215), UP, 0.011)
    g.oil.append((tuple(g.world((0.0, 0.18, 1.27))), 0.10))
    g.oil.append((tuple(g.world((0.0, 0.18, -0.17))), 0.10))
    for s in (1, -1):
        g.oil.append((tuple(g.world((s * 0.69, 0.0, 0.0))), 0.12))


def recoil_cylinders(g):
    """İki büyük geri tepme silindiri namlunun üstünde (O-56(N), refs 09, 12, c1): yatağa bağlı, beşiğin önünden ~1,1 m taşar
    (ref 12; w2: muhafazanın önünden ~1 m), önde konik uç (ref 09); arkada cıvatalı flanş ve salmastra; kelepçeler ve eyerler,
    ortada kavisli levhanın ayağını taşıyan köprü."""
    for s in (1, -1):
        c = (s * 0.25, 0.33, 0.0)
        lathe(g, c, 'z', [(0.0, -0.19), (0.07, -0.19), (0.07, -0.15), (0.145, -0.15), (0.145, -0.11), (0.125, -0.10), (0.125, 2.20),
                          (0.118, 2.23), (0.075, 2.315), (0.052, 2.33), (0.052, 2.35), (0.0, 2.35)], n=28)
        for z in (0.30, 1.00, 1.50):
            lathe(g, (c[0], c[1], z), 'z', [(0.118, 0.0), (0.142, 0.0), (0.142, 0.06), (0.118, 0.06)], n=28, closed=True)
            box(g, (s * 0.392, 0.33, z + 0.03), (0.04, 0.05, 0.06), bev=0.006)
            with g.lvl(2):
                hexnut(g, (s * 0.392, 0.355, z + 0.03), UP, 0.018, washer=False)
        for z in (0.33, 1.03):
            boxr(g, s * 0.17, s * 0.26, 0.16, 0.285, z - 0.03, z + 0.03, bev=0.01)
        with g.lvl(1):
            lathe(g, c, 'z', [(0.124, 2.10), (0.147, 2.10), (0.147, 2.13), (0.124, 2.13)], n=28, closed=True)   # uç kapağı flanşı
        with g.lvl(2):
            bring(g, (s * 0.25, 0.33, -0.15), (0, 0, -1), 0.11, 8, 0.022, a0=0.2)
            bring(g, (s * 0.25, 0.33, 2.13), (0, 0, 1), 0.136, 8, 0.014, a0=0.2)
            grease(g, (s * 0.25, 0.457, 0.60), UP, 0.01)
    boxr(g, -0.20, 0.20, 0.33, 0.44, 0.96, 1.10, bev=0.01)


def lower_cylinders(g):
    """Geri getirici ve tampon namlunun altında, sağa kayık (O-56(N), c1): flanşlı ön uçlar; yatağa üç kelepçe kutusu; tepsi milinin
    ön yatağı."""
    lathe(g, (-0.06, -0.36, 0.0), 'z', [(0.0, -0.43), (0.05, -0.43), (0.05, -0.40), (0.10, -0.40), (0.10, -0.37), (0.085, -0.36), (0.085, 1.68),
                                        (0.105, 1.68), (0.105, 1.73), (0.09, 1.75), (0.0, 1.76)], n=24)
    lathe(g, (-0.24, -0.33, 0.0), 'z', [(0.0, -0.43), (0.04, -0.43), (0.04, -0.40), (0.075, -0.40), (0.075, -0.37), (0.06, -0.36), (0.06, 1.44),
                                        (0.078, 1.44), (0.078, 1.48), (0.065, 1.50), (0.0, 1.51)], n=20)
    for z0, z1 in ((-0.08, -0.02), (0.57, 0.63), (1.17, 1.23)):
        boxr(g, -0.33, 0.05, -0.45, -0.22, z0, z1, bev=0.01)
    boxr(g, -0.20, -0.09, -0.61, -0.40, -0.08, -0.02, bev=0.008)
    with g.lvl(2):
        bring(g, (-0.06, -0.36, 1.73), (0, 0, 1), 0.095, 6, 0.016, a0=0.25)
        bring(g, (-0.24, -0.33, 1.48), (0, 0, 1), 0.068, 6, 0.013, a0=0.25)
        for z in (-0.02, 0.63, 1.23):
            for x in (-0.31, 0.03):
                hexnut(g, (x, -0.45, z - 0.03), DOWN, 0.018, washer=False)
        grease(g, (-0.06, -0.445, 0.9), DOWN, 0.01)


def elev_arc(g):
    """Yükseliş yayı beşiğin altında solda (x 0,20): dişler dışta, iki kol yatağa; pinyon dönen kısımda 240°'de."""
    gear_sector(g, (0.20, 0.0, 0.0), 'x', 1.0, 0.07, math.radians(228), math.radians(332), 60, 0.025, web=0.70)
    for ph in (252, 288):
        a = math.radians(ph)
        rad = Vector((0.0, math.sin(a), -math.cos(a)))
        tan = Vector((0.0, math.cos(a), math.sin(a)))
        pts = []
        for R_, sg in ((0.16, -1), (0.72, -1), (0.72, 1), (0.16, 1)):
            p = rad * R_ + tan * (sg * 0.05)
            pts.append((p.z, p.y))
        prism(g, pts, 0.18, 0.22, 'zy', bev=0.006)
    with g.lvl(1):
        lathe(g, (0.20, 0.0, 0.0), 'x', [(0.70, -0.05), (0.725, -0.05), (0.725, 0.05), (0.70, 0.05)], n=20, closed=True,
              a0=math.radians(228), a1=math.radians(332))
    for ph in (236, 250, 264, 278):
        dz, dy = at_phi(0.99, ph)
        g.oil.append((tuple(g.world((0.20, dy, dz))), 0.07))


CRES_C, CRES_R = (-0.24, -0.82), 1.80          # kavisli levhanın dış yayı: merkez (z, y) ve yarıçap (ref 09 yandan)
CRES_T = (math.radians(-2.0), math.radians(44.7))


def arch(g):
    """Beşiğin üstündeki kavisli levha (refs 07, 09, w5, w7; işlevi belirsiz). Ref 09'un yan görünüşünden: büyük yarıçaplı yay,
    önde silindirler arasındaki köprüye basar, arkada en üstte düz levha; levhayı yatağın arka flanşından dik bir ayak taşır."""
    cz, cy = CRES_C
    n = 22
    outer, inner = [], []
    for k in range(n + 1):
        t = CRES_T[0] + (CRES_T[1] - CRES_T[0]) * k / n
        w = lerp(0.15, 0.07, k / n)
        outer.append((cz + CRES_R * math.sin(t), cy + CRES_R * math.cos(t)))
        inner.append((cz + (CRES_R - w) * math.sin(t), cy + (CRES_R - w) * math.cos(t)))
    prism(g, outer + inner[::-1], -0.02, 0.02, 'zy', bev=0.006)
    cylp(g, (0.0, 0.30, -0.12), (0.0, 0.975, -0.12), 0.04, n=14)
    boxr(g, -0.20, 0.20, 0.97, 0.995, -0.55, -0.08, bev=0.008)
    with g.lvl(1):
        cyl(g, (0.0, 0.952, -0.12), 0.06, 0.035, 'y', n=14, bev=0.005)    # ayağın baş göbeği
    with g.lvl(2):
        for z in (-0.50, -0.13):
            for x in (-0.16, 0.16):
                hexnut(g, (x, 0.995, z), UP, 0.016, washer=False)


def rear_frame(g):
    """Arka çerçeve (w5): yatağın arka flanşından iki U ray, arkada ters U portal."""
    for s in (1, -1):
        prof = channel(0.12, 0.06, 0.008)
        if s < 0:
            prof = [(-u, v) for (u, v) in prof][::-1]
        sweep(g, [(s * SHX, 0.20, -0.13), (s * SHX, 0.20, -2.16)], prof)
        prism(g, [(s * 0.24, 0.10), (s * (SHX + 0.03), 0.10), (s * (SHX + 0.03), 0.21), (s * 0.24, 0.21)], -0.14, -0.10, 'xy', bev=0.005)
        boxr(g, s * (SHX - 0.03), s * (SHX + 0.03), 0.26, 0.50, -2.16, -2.12, bev=0.005)
        with g.lvl(2):
            for z in (-0.40, -1.00, -1.60):
                hexnut(g, (s * SHX, 0.26, z), UP, 0.018, washer=False)
    boxr(g, -(SHX + 0.03), SHX + 0.03, 0.50, 0.56, -2.165, -2.115, bev=0.008)
    # tepsi milinin arka askısı: sağ rayın ucundan mile inen lama ve göbek
    px, py = PIV
    p0, p1 = Vector((-SHX, 0.16, 0.0)), Vector((px, py, 0.0))
    e = (p1 - p0).normalized()
    sd = Vector((-e.y, e.x, 0.0)) * 0.035
    P = [p0 - sd + Vector((0, 0, -2.10)), p0 + sd + Vector((0, 0, -2.10)), p0 + sd + Vector((0, 0, -2.065)), p0 - sd + Vector((0, 0, -2.065)),
         p1 - sd + Vector((0, 0, -2.10)), p1 + sd + Vector((0, 0, -2.10)), p1 + sd + Vector((0, 0, -2.065)), p1 - sd + Vector((0, 0, -2.065))]
    hexa(g, P, bev=0.004)
    cyl(g, (px, py, -2.08), 0.06, 0.05, 'z', n=16, bev=0.006)
    with g.lvl(2):
        hexnut(g, (px, py, -2.105), (0, 0, -1), 0.04)


TRAY_M = Tr(PIV[0], PIV[1], 0.0) @ Rz(math.radians(SWING)) @ Tr(-PIV[0], -PIV[1], 0.0)


def trough(g, z0, z1, wi=0.075, t=0.012, yb=-0.073, yt=0.03, col=None, lvl=None):
    """U doldurma oluğu (z0 > z1): dış kabuk (dip, yan dışları, üst kenarlar, uç yüzleri) ve iç astar ayrı ada."""
    wo, yo = wi + t, yb - t

    def quad(bm, ps, out):
        f = bm.faces.new([bm.verts.new(p) for p in ps])
        f.normal_update()
        if f.normal.dot(Vector(out)) < 0:
            f.normal_flip()

    bm = bmesh.new()
    quad(bm, [(-wo, yo, z1), (wo, yo, z1), (wo, yo, z0), (-wo, yo, z0)], (0, -1, 0))
    for s in (-1, 1):
        quad(bm, [(s * wo, yo, z1), (s * wo, yt, z1), (s * wo, yt, z0), (s * wo, yo, z0)], (s, 0, 0))
        quad(bm, [(s * wi, yt, z1), (s * wo, yt, z1), (s * wo, yt, z0), (s * wi, yt, z0)], (0, 1, 0))
    for z, sg in ((z0, 1), (z1, -1)):
        quad(bm, [(-wo, yo, z), (wo, yo, z), (wo, yb, z), (-wo, yb, z)], (0, 0, sg))
        for s in (-1, 1):
            quad(bm, [(s * wi, yb, z), (s * wo, yb, z), (s * wo, yt, z), (s * wi, yt, z)], (0, 0, sg))
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    g.put(bm, col, PAINT, lvl=lvl)
    bm = bmesh.new()
    quad(bm, [(-wi, yb, z1), (wi, yb, z1), (wi, yb, z0), (-wi, yb, z0)], (0, 1, 0))
    for s in (-1, 1):
        quad(bm, [(s * wi, yb, z1), (s * wi, yt, z1), (s * wi, yt, z0), (s * wi, yb, z0)], (-s, 0, 0))
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    g.put(bm, col, PAINT, lvl=lvl)


def tray(g):
    """Doldurma tepsisi atış duruşunda (sağa ve aşağı dönük, SWING): U oluk, önünde tapa ayar başı ve dişli tapa çarkı (tepsi
    içeri dönerken sabit kremayer çevirir), altında motorlu tokmak, arkada tokmak pabucu; mil namluya paralel, yatağın altında."""
    px, py = PIV
    cylp(g, (px, py, -0.03), (px, py, -2.09), 0.035, STEEL_C, STEEL, n=14)
    with g.at(TRAY_M):
        trough(g, -0.90, -2.00)
        lathe(g, (0, 0, 0), 'z', [(0.078, -0.74), (0.13, -0.74), (0.13, -0.92), (0.078, -0.92)], n=28, closed=True)
        gear_ring(g, (0, 0, -0.775), 'z', 0.145, 0.03, 40, 0.012, inner=0.11)
        with g.lvl(1):
            cyl(g, (0, 0, -0.745), 0.079, 0.004, 'z', 0x141516, BLACK, n=24)        # tapa yuvası (koyu)
        # kollar (mil göbeğinden oluğun dibine)
        for z in (-1.08, -1.50, -1.94):
            p0, p1 = Vector((px, py, z)), Vector((-0.088, -0.06, z))
            e = (p1 - p0).normalized()
            sd = Vector((-e.y, e.x, 0.0)) * 0.03
            P = [p0 - sd + Vector((0, 0, -0.02)), p0 + sd + Vector((0, 0, -0.02)), p0 + sd + Vector((0, 0, 0.02)), p0 - sd + Vector((0, 0, 0.02)),
                 p1 - sd + Vector((0, 0, -0.02)), p1 + sd + Vector((0, 0, -0.02)), p1 + sd + Vector((0, 0, 0.02)), p1 - sd + Vector((0, 0, 0.02))]
            hexa(g, P, bev=0.005)
            cyl(g, (px, py, z), 0.06, 0.07, 'z', n=16, bev=0.006)
        # tokmak: silindir, uç kapakları, parlak mil, çapraz başlık, pabuç
        cylp(g, (0, -0.17, -1.10), (0, -0.17, -1.96), 0.055, n=20)
        lathe(g, (0, -0.17, -1.10), 'z', [(0.055, 0.0), (0.045, 0.03), (0.0, 0.04)], n=20)
        cyl(g, (0, -0.17, -1.955), 0.066, 0.02, 'z', n=20, bev=0.004)
        cylp(g, (0, -0.17, -1.96), (0, -0.17, -2.04), 0.022, BRIGHT_C, BRIGHT, n=12)
        boxr(g, -0.03, 0.03, -0.19, 0.035, -2.04, -2.02, STEEL_C, STEEL, bev=0.004)
        cyl(g, (0, 0, -2.01), 0.07, 0.02, 'z', STEEL_C, STEEL, n=20, bev=0.004)
        with g.lvl(2):
            for z in (-1.30, -1.70):
                lathe(g, (0, -0.17, z), 'z', [(0.054, 0.0), (0.062, 0.004), (0.062, 0.026), (0.054, 0.03)], n=20)
                box(g, (0, -0.115, z + 0.015), (0.03, 0.06, 0.02))                       # kelepçeden oluğa
            grease(g, (0.0, -0.225, -1.50), DOWN, 0.01)
    g.oil.append((tuple(g.world((px, py, -1.0))), 0.08))


def fuze_gear(g):
    """Sabit tapa kremayeri (tepsi mili çevresinde yay, dişleri içte), taşıyıcısı ve tapa ayar birimi (sağ rayın üstünde, arkaya
    bakan numaralı kadran; şekil 30), mili sağ muyludan."""
    px, py = PIV
    b0, b1 = math.radians(111), math.radians(131)
    lathe(g, (px, py, 0.0), 'z', [(0.712, -0.79), (0.75, -0.79), (0.75, -0.76), (0.712, -0.76)], n=12, closed=True, a0=b0, a1=b1)
    with g.lvl(1):
        for k in range(14):
            a = b0 + (b1 - b0) * (k + 0.5) / 14
            box(g, (px + 0.706 * math.cos(a), py + 0.706 * math.sin(a), -0.775), (0.012, 0.009, 0.03), STEEL_C, STEEL, M=Rz(a))
    boxr(g, -0.50, -0.42, 0.10, 0.145, -0.79, -0.76, bev=0.004)
    ca, sa = math.cos(math.radians(123)), math.sin(math.radians(123))
    cylp(g, (px + 0.74 * ca, py + 0.74 * sa, -0.775), (-0.553, 0.27, -0.775), 0.014, STEEL_C, STEEL, n=8)
    # tapa ayar birimi
    boxr(g, -0.66, -0.38, 0.26, 0.46, -0.98, -0.76, bev=0.035)
    cyl(g, (-0.52, 0.365, -0.985), 0.07, 0.012, 'z', n=24, bev=0.003)
    cyl(g, (-0.52, 0.365, -0.9915), 0.058, 0.002, 'z', DIAL_C, DIAL, n=24)
    with g.lvl(1):
        torus(g, (-0.52, 0.365, -0.993), 'z', 0.062, 0.005, BRIGHT_C, BRIGHT, n=24, m=6)
        cyl(g, (-0.52, 0.365, -0.994), 0.059, 0.0015, 'z', GLASS_C, GLASS, n=24)
    dial(g, (-0.52, 0.365, -0.9925), (0, 0, -1), (0, 1, 0), 0.055, 2.4)
    with g.lvl(2):
        for x in (-0.625, -0.415):
            for y in (0.29, 0.43):
                hexnut(g, (x, y, -0.98), (0, 0, -1), 0.014, washer=False)
        tag1(g, (-0.6605, 0.36, -0.87), (-1, 0, 0), (0, 1, 0), 0.08, 0.05)
    # mil: sağ muylu kolunun üstündeki konik dişli kutusundan rayın üstünden birime
    boxr(g, -0.52, -0.40, 0.14, 0.36, -0.07, 0.05, bev=0.012)
    cylp(g, (-0.44, 0.30, -0.07), (-0.44, 0.30, -0.76), 0.02, STEEL_C, STEEL, n=10)
    with g.lvl(1):
        for z in (-0.30, -0.55):
            boxr(g, -0.465, -0.415, 0.26, 0.33, z - 0.025, z + 0.025, bev=0.004)      # mil yatağı (rayın üstünde)
    with g.lvl(2):
        for z in (-0.30, -0.55):
            hexnut(g, (-0.44, 0.33, z), UP, 0.014, washer=False)


# ================================================================ geri tepen kısım (muylu ekseninde)
def recoil(g):
    with g.part('recoil'):
        # Namlu: kızak yüzleri parlak (yatağın arkasında ve önünde görünür), gövde boyalı, ağızda hafif bilezik (ref 10, 11)
        lathe(g, (0, 0, 0), 'z', [(0.200, -0.19), (0.200, 0.20)], BRIGHT_C, BRIGHT, n=40)
        lathe(g, (0, 0, 0), 'z', [(0.200, 1.20), (0.200, 1.60)], BRIGHT_C, BRIGHT, n=40)
        lathe(g, (0, 0, 0), 'z', [(0.200, 1.60), (0.186, 1.63), (0.175, 1.70), (0.165, 2.10), (0.150, 2.90), (0.134, 3.70), (0.118, 4.50),
                                  (0.103, 5.30), (0.0885, 5.92), (0.0905, 5.935), (0.0905, 6.012), (0.087, 6.03), (0.060, 6.03)], n=40)
        lathe(g, (0, 0, 0), 'z', [(0.060, 6.03), (0.0595, 6.02), (0.0595, 5.70), (0.0, 5.70)], BRIGHT_C, BRIGHT, n=28)
        # Kama halkası (şekil 30), yatay sürgülü kama (arka yüzü parlak, sol uçta dışarı taşar), ateşleme düzeni
        boxr(g, -0.26, 0.26, -0.25, 0.25, -0.72, -0.17, bev=0.03)
        boxr(g, -0.235, 0.20, -0.135, 0.135, -0.727, -0.716, BRIGHT_C, BRIGHT, bev=0.003)
        boxr(g, 0.255, 0.30, -0.13, 0.13, -0.70, -0.44, BRIGHT_C, BRIGHT, bev=0.004)
        cyl(g, (0.0, 0.0, -0.737), 0.035, 0.022, 'z', STEEL_C, STEEL, n=14, bev=0.004)
        with g.lvl(1):
            box(g, (0.0, 0.0, -0.75), (0.012, 0.05, 0.012), STEEL_C, STEEL)
        # Açma kolu (solda): dik mil kovanı, kol ve topuz
        cyl(g, (0.285, -0.10, -0.30), 0.03, 0.20, 'y', n=14, bev=0.004)
        lever(g, (0.30, -0.19, -0.30), (0.34, -0.20, -0.54), 0.012, knob=0.022)
        # Üst kulaklar (geri tepme silindiri milleri) ve alt kulak (geri getirici, tampon milleri)
        for s in (1, -1):
            boxr(g, s * 0.17, s * 0.31, 0.20, 0.42, -0.66, -0.48, bev=0.012)
            cylp(g, (s * 0.25, 0.33, -0.60), (s * 0.25, 0.33, 0.25), 0.04, BRIGHT_C, BRIGHT, n=14)
            hexnut(g, (s * 0.25, 0.33, -0.66), (0, 0, -1), 0.065, col=STEEL_C, cls=STEEL, washer=True, lvl=1)
        boxr(g, -0.30, 0.02, -0.42, -0.22, -0.70, -0.56, bev=0.012)
        cylp(g, (-0.06, -0.36, -0.62), (-0.06, -0.36, 0.05), 0.035, BRIGHT_C, BRIGHT, n=14)
        cylp(g, (-0.24, -0.33, -0.62), (-0.24, -0.33, 0.0), 0.025, BRIGHT_C, BRIGHT, n=12)
        with g.lvl(1):
            hexnut(g, (-0.06, -0.36, -0.70), (0, 0, -1), 0.055, col=STEEL_C, cls=STEEL, washer=True, lvl=1)
            hexnut(g, (-0.24, -0.33, -0.70), (0, 0, -1), 0.042, col=STEEL_C, cls=STEEL, washer=True, lvl=1)
        with g.lvl(2):
            for s in (1, -1):
                for y in (-0.15, 0.15):
                    hexnut(g, (s * 0.26, y, -0.25), (s, 0, 0), 0.02, washer=False)
            grease(g, (0.0, 0.25, -0.30), UP, 0.01)
        g.oil.append((tuple(g.world((0.0, 0.0, -0.73))), 0.16))
        g.oil.append((tuple(g.world((0.27, 0.0, -0.55))), 0.10))
