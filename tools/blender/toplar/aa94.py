# QF 3,7 inç uçaksavar topu, seyyar kundak Mk III (Mounting, 3.7-inch, Mobile, Mk III), ateş duruşunda: dört katlanır ayak açık,
# tesviye krikoları yerde ve kazıkları çakılı, kundak indirilmiş, tekerlekler yerden kalkık (2026-12-24 baştan kurulum).
# Kaynaklar: S/hava/veri/mevcut_aa94.md (namlu 4,957 m, L/50; −5…+80°; sabit geri tepme 32 inç = 813 mm; yatay sürgülü yarı
# otomatik kama; "Mk 3: nişancılar arkaya bakar"; dört katlanır ayak, tesviye krikoları), S/hava/ref/aa94 (Aberdeen 01–03,
# Fort Nelson 04–06, 1942 Tyne & Wear 07, IWM 08–09, Puckapunyal 10, NZ 11–12) ve S/hava/cikti/aa94/_indir (Commons e00–e23).
# Plan, ölçüler ve bütün tahminler S/hava/cikti/aa94/plan.md ve RAPOR.md.
#   - Taban (base): perçinli iki kutu yan kiriş, çapraz kirişler, sabit yuvarlanma yatağı ve dış dişli çember (yanlarda destek
#     kulakları), orta pim dökümü; köşelerde menteşeli dört kutu ayak (45°), uçlarında vidalı tesviye krikoları (kaburgalı büyük
#     tabla, mafsal, T kollu vida, somun) ve yanlarında çakılı kazıklar (toprak kabarığı); dirsekli dingiller (ateşte dirsek
#     yukarıda, tekerlekler 6 cm havada), çelik diskli dört tekerlek, fren kampanaları, perçinli çamurluklar ve destekleri; çeki
#     ucunda (−z) yere indirilmiş çeki oku (menteşe, çatal, halka, tutamak, fren çubuğu, emniyet zincirleri); namlu ucunda (+z)
#     ileri yatırılmış A biçimli seyir dayanağı (deri kaplı U yatak); yerde hazır fişek sehpası ve sandık, boş kovanlar,
#     dağıtım kutusu ve kablosu.
#   - Dönen kısım (yaw): baklava saclı döner halka, iki perçinli yanak (kenarlarında köşebent, muylu yatakları ve kapakları),
#     sol yanağın arka altında yuvarlak dişli kutusu, yanaklarda muayene kapakları; önde yatay çapraz tambur, iki yanında yay
#     denge düzeneği (boyuna yay kutuları, önde büyük altıgen somunlu kapak; kutunun ön üstünden yükselen kaz boynu borular,
#     ağızları açık), tambur ile muylu arasında yükseliş pinyonu ve çapraz mili. Nişancılar önde oturur, arkaya bakar: solda (+x)
#     yükseliş nişancısı (oturak, ayaklık, dişli kutusu, el çarkı, iki kadranlı alıcı ve direkli lambası), sağda (−x) yön nişancısı
#     (aynısı; dişli kutusundan dikey mil, sabit dişliye pinyon ve koruyucusu). Sol arkada tapa istasyonu (Receiver Fuze No. 3
#     Mk I: iki ayaklı kaide, kara büyük kadran, pirinç levhalar, tırtıllı topuz; altında tapa ayar kutusu, tapa yuvası ve el
#     çarkı) ve baklava sac basamağı; sağ arkada bağlantı kutusu ve kablolar.
#   - Beşik (pitch): muylu göbekleri ve kulakları, U biçimli beşik ve önde basamaklı kare burç bloğu, üstte geri getirici
#     silindiri (beşiğin önünden kamanın arkasına dek, üç bağla), altta fren silindiri, arkada iki kılavuz kirişi, çapraz çubuk ve
#     kamanın içinden geçtiği kemer, ortada hafifletme delikli gövdeli dişli yükseliş yayı, solda menteşeli doldurma tablası.
#   - Geri tepen kısım (recoil): kama halkası (parlak sürgülü kama yüzü ve ucu, sağda kama kolu ve yarı otomatik kam kutusu,
#     solda ateşleme kutusu), beşiğin önünde parlak kayma yüzeyi, geri getirici ve fren kollarını tutan boyunduruk, basamaklı
#     namlu (kalın gövde, ince uç, sade ağız).
# Ölçüler: muylu ekseni yerden 1,80 m, dönüş ekseninin 0,10 m önünde; namlu ekseni muylunun 0,24 m üstünde; kama yüzü 0,45 m
# arkasında, namlu ağzı 4,507 m önünde. Bağlantı yok: denge yayları dönen kısımda, beşiğe giden zincirleri modelde yok.
# Boya: Khaki Green No. 3 (oyunun bu top için belgelediği renk), kırmızı oksit astar; boyalı her şey PAINT (somun ve perçinler de),
# dişliler ve mekanizma STEEL, kayma yüzeyi, kama yüzü ve kriko vidaları BRIGHT, kovanlar BRASS.
# Orta ve uzak görünüş (2026-12-24, _arac/ters_yuz.py: üstten ışın ızgarası, ilk çarpılan yüz arka yüz mü): kitin lathe'i açık
# uçlu profilde normalleri bütün halkada içe çevirebiliyor (uç basamağı kütle merkezinden en uzak yüz olunca), bu yüzden kayma
# yüzeyi iki ucu kutuplu kapalı gövde. İnce kapalı levhalar (yanaklar, kılavuz kirişleri, kulak levhaları, sandık kapağı, fren
# kampanası kapakları, ayaklıklar, yükseliş yayının gövdesi) Detach ile iki ada: seyreltme iç ve dış yüzü birleştirip birini
# atmasın; jant diskleri ve oturaklar Split ile.
import math
import random
import numpy as np
from toplar_kit import *
import toplar_kit as K

BOYA = 0x5E5E3E        # Khaki Green No. 3 (oyunun bu topa yazdığı renk: structures.ts GUN_PAINT aa94; aa113 ile aynı)
PRIMER = 0x7A3E2C      # kırmızı oksit astar (İngiliz "red oxide"; bu topa özgü belge yok)
RUST = 0x6B3B1F
WEAR = 1.05            # sahada yıpranmış
DUST = 0x8F8572        # kil toprağının gri-kahve tozu (bataryaların çoğu Britanya'da)
MUD = 0x4E4538
BEVEL = 0.009
SOOT = 0.65
SHARP = 38
UV_SHAPE = 'CONCAVE'
LOD_TRIS = (19000, 3500)
PITCH = (0.0, 1.80, 0.10)
TIP = (0.0, 0.24, 4.507)
TIPS = [TIP]
ELEV = (-5.0, 80.0)
RECOIL = (0.813, 0.813)  # sabit geri tepme 32 inç (813 mm), yükselişle değişmez

TY, TZ = PITCH[1], PITCH[2]
BY = TIP[1]
D = 0x2E3133           # koyu çelik (mekanizma)
PROJ = 0xA8924F        # yüksek patlayıcı mermi: sarımsı devetüyü (İngiliz renk kuralı; tahmin)
FUZE = 0xB49A62        # mekanik zaman tapası (pirinç)
BRASSP = 0xB89A5A      # pirinç levha (BRIGHT sınıfında: kazınmış satırlar pişirmede)
EARTH_C = 0x5A4C3A
UP, DOWN = (0, 1, 0), (0, -1, 0)
rnd = random.Random(3794)

WEAR_SRC = []          # el ve ayak değen yerler (dünya): (nokta, yarıçap)
RUST_SRC = []          # pas akıntısı: (nokta, en, boy)
EARTH_SRC = []         # toprak (dünya): (x, z, yarıçap)
FUZE_DIAL = []         # kara kadran (pişirmede ters çevrilir): (merkez, normal, yarıçap)
CASE_MOUTHS = []       # boş kovanların ağızları (dünya): is

# taban
SM_X, SM_W, SM_B, SM_T = 0.41, 0.09, 0.08, 0.38   # yan kiriş ekseni, yarı genişlik, altı, üstü
SM_E, SM_F = 0.025, 0.012                          # başlık levhası taşması ve kalınlığı
SM_O = SM_X + SM_W                                 # yan kirişin dış yüzü
AX_Z = 1.60                                        # dingiller ±z (dingil aralığı 3,2 m)
CR_Y, CR_Z = 0.30, 1.30                            # dirsekli dingilin döner borusu
WH_X, WH_Y, TYRE_R = 0.72, 0.5725, 0.5125
OR_R0 = (0.68, 0.70)                               # ayak menteşesi (|x|, |z|)
OR_L = 2.10                                        # menteşeden kriko eksenine
# dönen kısım
CH0, CH1 = 0.45, 0.49                              # yanakların iç ve dış yüzü
EP = (1.167, 0.27)                                 # yükseliş pinyonu (y, z): muyludan 0,655 m, 255°
TPX, TPZ = -0.877, 0.12                            # dönüş pinyonu (x, z): yarıçap 0,885
ST_Y = 1.04                                        # oturak yüksekliği
FZ_O = (0.74, 0.565, -0.49)                        # tapa istasyonu (sol arka), yüzü sola-arkaya
FZ_A = math.atan2(0.6, -0.8)


def frange(a, b, step):
    n = int((b - a) / step + 1e-6)
    return [a + k * step for k in range(n + 1)]


# Boyalı yapıdaki somun ve cıvatalar topla birlikte boyalıdır (kitin varsayılanı çelik).
_kit_hexnut, _kit_bolt_ring, _kit_bolt_line = hexnut, bolt_ring, bolt_line


def hexnut(g, c, normal, s, h=None, col=None, cls=PAINT, washer=True, lvl=2):
    _kit_hexnut(g, c, normal, s, h=h, col=col, cls=cls, washer=washer, lvl=lvl)


def nut(g, c, normal, s, col=None, cls=PAINT, lvl=2):
    """Hafif altıgen somun (pahsız, pulsuz; 20 üçgen; aa113)."""
    h = s * 0.55
    cyl(g, (0, 0, 0), s / math.sqrt(3), h, 'z', col, cls, n=6, M=Tr(*c) @ frame(normal) @ Tr(0, 0, h / 2), lvl=lvl)


def nut_ring(g, c, axis, R, n, s, col=None, cls=PAINT, a0=0.0, lvl=2):
    M = Tr(*c) @ frame(axis)
    nrm = M.to_3x3() @ Vector((0, 0, 1))
    for k in range(n):
        a = a0 + 2 * math.pi * k / n
        nut(g, M @ Vector((R * math.cos(a), R * math.sin(a), 0)), nrm, s, col, cls, lvl)


def rv(g, c, normal, r=0.0085, col=None, cls=PAINT, lvl=2):
    """Yuvarlak başlı perçin (hafif: 6 kenar, 18 üçgen; aa113)."""
    lathe(g, (0, 0, 0), 'z', [(r, 0.0), (r * 0.8, r * 0.38), (0.0, r * 0.62)], col, cls, n=6, M=Tr(*c) @ frame(normal), lvl=lvl)


def rv_run(g, p0, p1, normal, step=0.10, r=0.0085, lvl=2):
    p0, p1 = Vector(p0), Vector(p1)
    n = max(2, int(round((p1 - p0).length / step)) + 1)
    for k in range(n):
        rv(g, p0.lerp(p1, k / (n - 1)), normal, r, lvl=lvl)


class Split:
    """Kitin parçasını keskin kenarlarından kopuk parçalar olarak ekler: ince kapalı levhada (çamurluk, tabla) orta görünüşün
    çökertmesi iki yüzü birleştirip birini rastgele atmasın (aa57, aa113)."""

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


class Detach:
    """Kitin parçasında verilen yönlere bakan düz yüzleri ayrı ada yapar (ince kapalı levhanın iç ya da alt yüzü): seyreltme
    iki yüzü birleştirip birini atamaz. Split'ten az ada: pah şeritleri dış yüzle kalır (UV doluluğu)."""

    def __init__(self, g, *dirs):
        self._g, self._dirs = g, [Vector(d).normalized() for d in dirs]

    def __getattr__(self, name):
        return getattr(self._g, name)

    def put(self, bm, *a, **k):
        bm.normal_update()
        bm.faces.index_update()
        sel = {f.index for f in bm.faces if any(f.normal.dot(d) > 0.95 for d in self._dirs)}
        cut = [e for e in bm.edges if len(e.link_faces) == 2 and ((e.link_faces[0].index in sel) != (e.link_faces[1].index in sel))]
        if cut:
            bmesh.ops.split_edges(bm, edges=cut)
        self._g.put(bm, *a, **k)


class Drop:
    """Kitin parçasını verilen yönlere bakan düz yüzleri silinmiş olarak ekler (gizli yüz pişirmede kara kalıyor; aa76)."""

    def __init__(self, g, *dirs):
        self._g, self._dirs = g, [Vector(d).normalized() for d in dirs]

    def __getattr__(self, name):
        return getattr(self._g, name)

    def put(self, bm, *a, **k):
        bm.normal_update()
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if any(f.normal.dot(d) > 0.95 for d in self._dirs)], context='FACES')
        self._g.put(bm, *a, **k)


def tag1(g, c, normal, up, w, h, rivets=True, col=0xA8AAA6):
    """Künye levhası düzey 1'de (arka yüzü yok), perçinleri düzey 2'de (aa113)."""
    old = g._lvl
    g._lvl = min(old, 1)
    try:
        tag(Drop(g, (0, 0, -1)), c, normal, up, w, h, col=col, cls=BRIGHT, rivets=False, lvl=1)
    finally:
        g._lvl = old
    if rivets:
        with g.at(basis(c, normal, up)):
            for sx in (-1, 1):
                for sy in (-1, 1):
                    rv(g, (sx * (w / 2 - 0.007), sy * (h / 2 - 0.007), 0.003), (0, 0, 1), 0.003, col, BRIGHT, lvl=2)


def arc(cx, cy, r, a0, a1, n):
    """Yay noktaları (derece; a0'dan a1'e, uçlar dahil)."""
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * k / n)), cy + r * math.sin(math.radians(a0 + (a1 - a0) * k / n))) for k in range(n + 1)]


def flat_face(g, loops, a, sign, col=None, cls=PAINT):
    """x = a düzleminde kalınlıksız, delikli tek yüz ((z, y) çokgenleri: ilki dış, ötekiler delik); normali (sign, 0, 0) (aa113)."""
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


def rev(g, c, axis, prof, col=None, cls=PAINT, n=16, pat=None, lvl=None):
    """Döndürme, recalc'sız: yüzler profilin yürüyüşünden yönlenir (eksen boyunca ilerlerken dışa, geri dönerken eksene, içe
    yürürken ilerleme yönüne bakar; aa113). Açık yüzeyler (oluk, namlu içi) doğru yöne baksın diye."""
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
    g.put(bm, col, cls, pat, lvl=lvl)


def at_phi(R, ph):
    """Muylu çevresinde açı (derece; 0 arka, 90 üst, 180 ön, 270 alt) → beşikte (dz, dy)."""
    p = math.radians(ph)
    return (-R * math.cos(p), R * math.sin(p))


def lbar(g, p0, p1, e1, e2, a=0.05, t=0.007, col=None, cls=PAINT, lvl=1):
    """Köşebent: p0→p1 boyunca, kolları e1 ve e2 yönünde (a boy, t kalınlık; aa113)."""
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


def lip_loft(g, axis, secs, e=0.012, f=0.012, top=True, bottom=True, bev=0.003, col=None, cls=PAINT, lvl=None):
    """Kutu kiriş ve başlık levhaları tek kapalı gövde (aa75j lip_beam, aa40): axis 'z' ya da 'x' boyunca kesitler
    secs [(a, (w, b, t))]: kutunun yarı genişliği, altı, üstü; başlıklar e kadar taşar, f kalınlığında."""

    def ring(w, b, t):
        pts = [(-w - e, b - f), (w + e, b - f), (w + e, b), (w, b)] if bottom else [(-w, b), (w, b)]
        pts += [(w, t), (w + e, t), (w + e, t + f), (-w - e, t + f), (-w - e, t), (-w, t)] if top else [(w, t), (-w, t)]
        if bottom:
            pts += [(-w, b), (-w - e, b)]
        return pts

    def Pt(u, y, a):
        return (u, y, a) if axis == 'z' else (a, y, u)

    bm = bmesh.new()
    rings = [[bm.verts.new(Pt(u, y, a)) for u, y in ring(*s)] for a, s in secs]
    n = len(rings[0])
    for A, B in zip(rings, rings[1:]):
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((A[i], A[j], B[j], B[i]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.normal_update()
    if bev:
        bevel_bm(bm, bev, 1)
    g.put(bm, col, cls, None, lvl=lvl)


_TRI = []


def counted(g, fn, *a):
    """Alt kurulumun üçgen sayısını not eder (bütçe dökümü)."""
    t0 = g.tris()
    fn(g, *a)
    _TRI.append((fn.__name__ + ('' if not a else ''.join(str(v) for v in a)), g.tris() - t0))


def cull_hidden(g, tol=0.0012, ground=0.0015):
    """Gizli yüzleri atar (aa37m.py, _bofors2x.py'den kopya): (a) aynı parçada ters normalli ve aynı düzlemdeki daha büyük
    yüz(ler)in içinde kalan yüz; (b) temelde yere bakan, yerdeki yüz. Döndürür: atılan yüz sayısı."""
    V = np.array(g.V, np.float64)
    nF = len(g.F)
    N, C, A = np.zeros((nF, 3)), np.zeros((nF, 3)), np.zeros(nF)
    sizes = np.array([len(f) for f in g.F])
    for k in np.unique(sizes):
        idx = np.nonzero(sizes == k)[0]
        P = V[np.array([g.F[i] for i in idx])]
        n = np.zeros((len(idx), 3))
        for t in range(1, k - 1):
            n += np.cross(P[:, t] - P[:, 0], P[:, t + 1] - P[:, 0])
        a = np.linalg.norm(n, axis=1) / 2
        N[idx] = n / np.maximum(2 * a, 1e-12)[:, None]
        A[idx] = a
        C[idx] = P.mean(1)
    Dp = np.einsum('ij,ij->i', N, C)
    part = g.fpart
    q = lambda v: int(round(v * 40))  # noqa: E731
    buckets = {}
    for i in np.nonzero(A > 1e-10)[0]:
        buckets.setdefault((part[i], q(N[i, 0]), q(N[i, 1]), q(N[i, 2]), int(math.floor(Dp[i] / tol))), []).append(i)

    def inside(x, y, poly):
        wn, m = 0, len(poly)
        for k in range(m):
            x0, y0 = poly[k]
            x1, y1 = poly[(k + 1) % m]
            cr = (x1 - x0) * (y - y0) - (x - x0) * (y1 - y0)
            if y0 <= y:
                if y1 > y and cr > 0:
                    wn += 1
            elif y1 <= y and cr < 0:
                wn -= 1
        return wn != 0

    base_id = g.parts.index('base')
    dead = np.zeros(nF, bool)
    for i in np.nonzero(A > 1e-10)[0]:
        n = N[i]
        if part[i] == base_id and n[1] < -0.99 and V[list(g.F[i]), 1].max() < ground:
            dead[i] = True
            continue
        fd = -Dp[i]
        key = (part[i], q(-n[0]), q(-n[1]), q(-n[2]))
        kb = int(math.floor(fd / tol))
        cands = [j for b in (kb - 1, kb, kb + 1) for j in buckets.get(key + (b,), ())
                 if abs(Dp[j] - fd) < tol and N[j] @ n < -0.9995 and A[j] > A[i] * 1.02]
        if not cands:
            continue
        ax = np.array([1.0, 0, 0]) if abs(n[0]) < 0.9 else np.array([0, 1.0, 0])
        u = np.cross(n, ax)
        u /= np.linalg.norm(u)
        v = np.cross(n, u)
        P = V[list(g.F[i])]
        ctr = P.mean(0)
        pts = [ctr] + [ctr + (p - ctr) * 0.97 for p in P]
        polys = [[(V[k] @ u, V[k] @ v) for k in g.F[j]] for j in cands]
        if all(any(inside(p @ u, p @ v, poly) for poly in polys) for p in pts):
            dead[i] = True
    keep = ~dead
    for nm in ('F', 'fcol', 'fcls', 'flvl', 'fpart', 'fpat', 'fwc', 'ftag'):
        if not hasattr(g, nm):
            continue
        L = getattr(g, nm)
        setattr(g, nm, [x for x, k in zip(L, keep) if k])
    return int(dead.sum())


def build(g):
    base(g)
    yaw(g)
    pitch(g)
    recoil(g)
    print('DOKUM ' + ' '.join(f'{n}={t}' for n, t in sorted(_TRI, key=lambda x: -x[1])))
    print('gizli yuz:', cull_hidden(g))


# ================================================================ taban
def base(g):
    with g.part('base'):
        counted(g, chassis)
        counted(g, racer)
        counted(g, axle_tubes)
        for sx in (1, -1):
            for sz in (1, -1):
                counted(g, outrigger, sx, sz)
                counted(g, running_gear, sx, sz)
        counted(g, drawbar)
        counted(g, crutch)
        with g.lvl(1):
            counted(g, ground_items)


def chassis(g):
    """Yan kirişler (perçinli kutu, başlık levhalı), çapraz kirişler, yatağın altındaki kirişler ve yan kulaklar, orta taban
    levhası ve pim dökümü, dağıtım kutusu ve yerdeki kablo."""
    secs = [(-2.10, (SM_W, 0.15, 0.30)), (-1.85, (SM_W, SM_B, SM_T)), (1.85, (SM_W, SM_B, SM_T)), (2.10, (SM_W, 0.15, 0.30))]
    for s in (1, -1):
        with g.at(Tr(s * SM_X, 0, 0)):
            lip_loft(g, 'z', secs, e=SM_E, f=SM_F)
        xo = s * (SM_O + SM_E * 0.5)
        xi = s * (SM_X - SM_W - SM_E * 0.5)
        for z in frange(-1.75, 1.75, 0.15):
            if abs(z) < 0.86:
                continue
            rv(g, (xo, SM_T + SM_F, z), UP, 0.009)
            rv(g, (xi, SM_T + SM_F, z), UP, 0.009)
        for z in frange(-1.80, 1.80, 0.15):
            rv(g, (s * SM_O, SM_T - 0.026, z), (s, 0, 0), 0.009)
            rv(g, (s * SM_O, SM_B + 0.026, z), (s, 0, 0), 0.009)
    # çapraz kirişler: dingil önü ve uçlar; yatağın altında iki kiriş
    w_in = SM_X - SM_W
    for zc, h in ((-1.05, (0.07, 0.12, 0.34)), (1.05, (0.07, 0.12, 0.34)), (-2.03, (0.06, 0.13, 0.32)), (2.03, (0.06, 0.13, 0.32)),
                  (-0.68, (0.08, 0.10, 0.408)), (0.68, (0.08, 0.10, 0.408))):
        with g.at(Tr(0, 0, zc)):
            lip_loft(g, 'x', [(-w_in, h), (w_in, h)], e=0.015, f=0.012)
    # yatağın yanlarda taşan kısmının altında kulaklar (kalın kaynaklı levha)
    for s in (1, -1):
        for zg in (-0.34, 0.0, 0.34):
            poly = [(s * (SM_O + SM_E - 0.004), 0.14), (s * (SM_O + SM_E - 0.004), 0.42), (s * 0.76, 0.42), (s * 0.76, 0.395)]
            prism(Detach(g, (0, 0, -1)), poly, zg - 0.013, zg + 0.013, 'xy', bev=0.003)
    # yatağın yan kirişlerin üstüne bindiği yerde besleme takozları
    for s in (1, -1):
        for zz in (-0.50, 0.50):
            boxr(g, s * 0.36, s * 0.52, SM_T + SM_F, 0.42, zz - 0.07, zz + 0.07, bev=0.004)
    # orta taban levhası ve pim dökümü (dönen kısmın altında; kama 80°'de 0,567'ye iner)
    boxr(g, -w_in, w_in, 0.08, 0.11, -0.60, 0.60, bev=0.004)
    lathe(g, (0, 0, 0), 'y', [(0.0, 0.11), (0.30, 0.11), (0.30, 0.14), (0.21, 0.19), (0.145, 0.30), (0.13, 0.43), (0.10, 0.445), (0.0, 0.445)], n=32)
    cyl(g, (0, 0.455, 0), 0.075, 0.03, 'y', D, STEEL, n=20)
    with g.lvl(1):
        for k in range(6):
            a = 2 * math.pi * k / 6
            box(g, (0.215 * math.cos(a), 0.20, 0.215 * math.sin(a)), (0.14, 0.12, 0.022), M=Ry(-a), bev=0.004)
    with g.lvl(2):
        nut_ring(g, (0, 0.14, 0), 'y', 0.265, 12, 0.026)
    g.oil.append(((0.0, 0.46, 0.0), 0.12))
    # dağıtım kutusu (arka çapraz kirişin arkasında) ve topçu hesaplayıcısına giden yerdeki kablo
    boxr(g, -0.02, 0.22, 0.14, 0.33, -1.20, -1.12, bev=0.01)
    tag1(g, (0.10, 0.235, -1.201), (0, 0, -1), UP, 0.08, 0.05)
    with g.lvl(1):
        cyl(g, (0.10, 0.125, -1.16), 0.018, 0.03, 'y', D, STEEL, n=10)
        tube(g, [(0.10, 0.12, -1.16), (0.10, 0.04, -1.22), (0.02, 0.016, -1.40), (-0.30, 0.016, -2.20), (-0.80, 0.016, -3.30),
                 (-1.25, 0.013, -4.10), (-1.50, -0.02, -4.60)], 0.016, BLACK_C, RUBBER, n=8)
    with g.lvl(2):
        for (xx, yy) in ((0.0, 0.15), (0.20, 0.15), (0.0, 0.32), (0.20, 0.32)):
            nut(g, (xx, yy, -1.201), (0, 0, -1), 0.016)


def racer(g):
    """Sabit yuvarlanma yatağı ve dışında dönüş dişlisi (dişler dışa)."""
    lathe(g, (0, 0, 0), 'y', [(0.62, 0.42), (0.80, 0.42), (0.80, 0.448), (0.79, 0.46), (0.63, 0.46), (0.62, 0.448)], n=48, closed=True)
    gear_ring(g, (0, 0.44, 0), 'y', 0.84, 0.04, 96, 0.03, inner=0.795)
    g.oil.append(((0.0, 0.44, 0.83), 0.10))
    g.oil.append(((-0.83, 0.44, 0.0), 0.10))


def axle_tubes(g):
    """Dirsekli dingillerin döner boruları (yan kirişlerden geçer), dış yataklar, kilit kolu."""
    for sz in (1, -1):
        z = sz * CR_Z
        cylp(g, (-0.60, CR_Y, z), (0.60, CR_Y, z), 0.055, n=18)
        for s in (1, -1):
            cyl(g, (s * (SM_O + 0.016), CR_Y, z), 0.085, 0.032, 'x', n=20, bev=0.004)
            with g.lvl(2):
                nut_ring(g, (s * (SM_O + 0.032), CR_Y, z), (s, 0, 0), 0.065, 4, 0.018, a0=math.pi / 4)
            g.oil.append(((s * (SM_O + 0.02), CR_Y, z), 0.06))
        if sz > 0:
            # kaldırma düzeneği (arka dingil): dişli kutusu ve krank yuvası (sağ yan kirişte)
            boxr(g, -(SM_O + SM_E), -(SM_O + SM_E + 0.075), 0.16, 0.36, z - 0.22, z - 0.10, bev=0.012)
            cyl(g, (-(SM_O + SM_E + 0.085), 0.27, z - 0.16), 0.028, 0.02, 'x', D, STEEL, n=6)
            tag1(g, (-(SM_O + SM_E + 0.076), 0.215, z - 0.16), (-1, 0, 0), UP, 0.06, 0.04)
        # dirseği yukarıda tutan kilit kolu (sağda)
        with g.lvl(1):
            lever(g, (-0.60, CR_Y, z), (-0.60, CR_Y + 0.26, z - sz * 0.12), 0.014, knob=0.022, col=D, cls=STEEL)


def outrigger(g, sx, sz):
    """Menteşeli kutu ayak: yan kirişte döküm kulak ve menteşe, daralan perçinli kiriş, uçta kriko kovanı, kaburgalı tabla,
    mafsal, dişli vida, kriko somunu, T kol; yanında kılavuz bilezikli çakılı kazık."""
    a = math.atan2(sx, sz)
    rx, rz = sx * OR_R0[0], sz * OR_R0[1]
    M = Tr(rx, 0, rz) @ Ry(a)

    def Wp(p):
        return tuple(M @ Vector(p))

    # yan kirişteki döküm kulak (dünya)
    P0 = [(sx * (SM_O + 0.004), y, rz + u) for (u, y) in ((-0.17, 0.13), (0.17, 0.13), (0.17, 0.35), (-0.17, 0.35))]
    P1 = [Wp((sx * 0.135, 0.16, -0.05)), Wp((-sx * 0.135, 0.16, -0.05)), Wp((-sx * 0.135, 0.33, -0.05)), Wp((sx * 0.135, 0.33, -0.05))]
    hexa(g, P0 + P1, bev=0.008)
    with g.lvl(2):
        for (u, y) in ((-0.13, 0.17), (0.13, 0.17), (-0.13, 0.31), (0.13, 0.31)):
            nut(g, (sx * (SM_O + 0.004), y, rz + u), (sx, 0, 0), 0.02)
    with g.at(M):
        hinge(g, (0, 0.25, 0.0), (1, 0, 0), 0.05, 0.30, knuckles=3)
        e_ = 0.014
        lip_loft(g, 'z', [(0.06, (0.11, 0.13, 0.35)), (1.0, (0.094, 0.13, 0.31)), (OR_L - 0.05, (0.07, 0.13, 0.272))], e=e_, f=0.010)
        # perçinler: üst başlıkta iki sıra, yanlarda bir sıra
        for t in frange(0.18, 1.90, 0.16):
            u = t / OR_L
            w = 0.11 + (0.07 - 0.11) * min(1.0, t / (OR_L - 0.05))
            tt = 0.35 + (0.272 - 0.35) * min(1.0, t / (OR_L - 0.05))
            for s in (-1, 1):
                rv(g, (s * (w + e_ * 0.5), tt + 0.010, t), UP, 0.008)
                rv(g, (s * w, 0.13 + (tt - 0.13) * 0.5, t), (s, 0, 0), 0.008)
        J = (0.0, 0.0, OR_L)
        # kaburgalı tabla (Ø 0,45) ve çevresine itilmiş toprak
        lathe(g, J, 'y', [(0.0, 0.0), (0.225, 0.0), (0.225, 0.022), (0.212, 0.034), (0.09, 0.062), (0.07, 0.095), (0.0, 0.10)], n=32)
        with g.lvl(1):
            for k in range(8):
                ang = 2 * math.pi * k / 8 + math.pi / 8
                box(g, (0.14 * math.cos(ang), 0.045, OR_L + 0.14 * math.sin(ang)), (0.14, 0.04, 0.014), M=Ry(-ang), bev=0.003)
        lathe(g, J, 'y', [(0.215, -0.004), (0.30, -0.004), (0.25, 0.016), (0.218, 0.022)], EARTH_C, EARTH, n=24, closed=True)
        sphere(g, (0.0, 0.122, OR_L), 0.042, STEEL_C, STEEL, n=14, m=7)
        cyl(g, (0.0, 0.49, OR_L), 0.034, 0.74, 'y', BRIGHT_C, BRIGHT, n=14, pat=P_THREAD)
        # kriko kovanı (kirişin ucu içine girer) ve üst flanşı
        lathe(g, J, 'y', [(0.040, 0.11), (0.092, 0.11), (0.100, 0.13), (0.100, 0.47), (0.112, 0.48), (0.112, 0.52), (0.040, 0.52)], n=24, closed=True)
        with g.lvl(2):
            nut_ring(g, (0.0, 0.52, OR_L), 'y', 0.085, 4, 0.016, a0=math.pi / 4)
        cyl(g, (0.0, 0.545, OR_L), 0.062, 0.05, 'y', D, STEEL, n=6, bev=0.004)
        # T kol
        cyl(g, (0.0, 0.805, OR_L), 0.046, 0.05, 'y', D, STEEL, n=12, bev=0.004)
        cylp(g, (-0.21, 0.805, OR_L), (0.21, 0.805, OR_L), 0.016, STEEL_C, STEEL, n=10)
        for s in (-1, 1):
            sphere(g, (s * 0.215, 0.805, OR_L), 0.024, STEEL_C, STEEL, n=10, m=5)
        cyl(g, (0.0, 0.868, OR_L), 0.038, 0.016, 'y', D, STEEL, n=6)
        # kazık: kirişin yan kulağındaki bilezikten toprağa
        ks = sx * sz
        kx, kz = 0.20 * ks, OR_L - 0.16
        boxr(g, ks * 0.075, ks * 0.175, 0.20, 0.25, kz - 0.03, kz + 0.03, bev=0.004)
        torus(g, (kx, 0.225, kz), 'y', 0.036, 0.013, n=14, m=6)
        cyl(g, (kx, 0.06, kz), 0.024, 0.66, 'y', D, STEEL, n=10)
        lathe(g, (kx, 0.0, kz), 'y', [(0.0, 0.39), (0.024, 0.39), (0.042, 0.40), (0.042, 0.418), (0.030, 0.428), (0.0, 0.43)], D, STEEL, n=12)
        lathe(g, (kx, 0.0, kz), 'y', [(0.0, -0.005), (0.13, -0.005), (0.09, 0.012), (0.04, 0.026), (0.0, 0.03)], EARTH_C, EARTH, n=14)
        g.oil.append((Wp((0.0, 0.55, OR_L)), 0.07))
    EARTH_SRC.append((Wp(J)[0], Wp(J)[2], 0.34))
    EARTH_SRC.append((Wp((kx, 0, kz))[0], Wp((kx, 0, kz))[2], 0.12))
    for s in (-1, 1):
        WEAR_SRC.append((Wp((s * 0.21, 0.805, OR_L)), 0.06))
    RUST_SRC.append((Wp((0.0, 0.47, OR_L - 0.10)), 0.05, 0.28))
    RUST_SRC.append((Wp((0.0, 0.20, 0.06)), 0.04, 0.14))
    RUST_SRC.append((Wp((kx, 0.21, kz)), 0.02, 0.18))


def wheel94(g, c, o):
    """Çelik diskli tekerlek (20 inç jant), lastik, göbek ve kapağı, saplama somunları; o dış yan (+x sol teker)."""
    wc = (c.x, c.y, c.z, TYRE_R)
    prof = [(0.262, -0.098), (0.31, -0.108), (0.40, -0.116), (0.465, -0.108), (0.497, -0.086), (TYRE_R, -0.052), (TYRE_R, 0.052),
            (0.497, 0.086), (0.465, 0.108), (0.40, 0.116), (0.31, 0.108), (0.262, 0.098)]
    lathe(g, c, 'x', prof, RUBBER_C, RUBBER, n=40, closed=True, pat=P_TYRE, wc=wc)
    lathe(g, c, 'x', [(0.236, -0.10), (0.264, -0.10), (0.264, 0.10), (0.236, 0.10)], n=32, closed=True)
    d = [(0.237, 0.035), (0.20, 0.045), (0.14, 0.072), (0.105, 0.078), (0.105, 0.094), (0.14, 0.088), (0.20, 0.061), (0.237, 0.051)]
    lathe(Split(g, 40), c, 'x', [(r, o * t) for r, t in d], n=32, closed=True)
    cyl(g, c + Vector((o * 0.101, 0, 0)), 0.104, 0.034, 'x', n=24, bev=0.005)
    lathe(g, c, 'x', [(0.0, o * 0.118), (0.058, o * 0.118), (0.058, o * 0.132), (0.05, o * 0.150), (0.03, o * 0.161), (0.0, o * 0.164)], n=20)
    with g.lvl(2):
        for k in range(10):
            a = 2 * math.pi * k / 10
            hexnut(g, c + Vector((o * 0.118, 0.08 * math.sin(a), 0.08 * math.cos(a))), (o, 0, 0), 0.026, washer=False)
        # supap
        cylp(g, c + Vector((o * 0.06, 0.225, 0.0)), c + Vector((o * 0.075, 0.205, 0.0)), 0.005, D, STEEL, n=6)
    # fren kampanası ve kapak saç
    cyl(g, c + Vector((-o * 0.045, 0, 0)), 0.20, 0.09, 'x', n=28, bev=0.006)
    cyl(Detach(g, (o, 0, 0)), c + Vector((-o * 0.095, 0, 0)), 0.206, 0.012, 'x', n=28)


def running_gear(g, sx, sz):
    """Dirsekli dingil kolu, teker mili, tekerlek, fren kablosu, çamurluk ve destekleri."""
    c = Vector((sx * WH_X, WH_Y, sz * AX_Z))
    A = Vector((sx * 0.565, CR_Y, sz * CR_Z))
    B = Vector((sx * 0.565, WH_Y, sz * AX_Z))
    Mx, L = look(A, B)
    with g.at(Mx):
        box(g, (0, 0, L / 2), (0.065, 0.11, L + 0.06), bev=0.012)
    cyl(g, A, 0.08, 0.075, 'x', n=20, bev=0.006)
    cyl(g, B, 0.075, 0.075, 'x', n=20, bev=0.006)
    cylp(g, (sx * 0.59, WH_Y, sz * AX_Z), (sx * 0.66, WH_Y, sz * AX_Z), 0.045, D, STEEL, n=14)
    if sz < 0:
        # dümen kolu (ön dingil): teker milinin göbeğinden rot başına
        A2 = Vector((sx * 0.578, WH_Y + 0.01, sz * (AX_Z - 0.06)))
        B2 = Vector((sx * 0.578, 0.60, sz * (AX_Z - 0.17)))
        Mx2, L2 = look(A2, B2)
        with g.at(Mx2):
            box(g, (0, 0, L2 / 2), (0.03, 0.045, L2 + 0.03), bev=0.008)
        sphere(g, tuple(B2), 0.026, n=10, m=5)
        g.oil.append((tuple(B2), 0.05))
    wheel94(g, c, sx)
    with g.lvl(1):
        cable(g, (sx * 0.61, WH_Y - 0.10, sz * (AX_Z - 0.12)), (sx * 0.53, CR_Y - 0.02, sz * (CR_Z + 0.08)), 0.04, 0.007, D, STEEL, n=5)
    g.oil.append(((sx * 0.62, WH_Y, sz * AX_Z), 0.08))
    # çamurluk: tepesi ve dış eteği tek kesit, kenarları kıvrık (ince levha: keskin kenarlarından ayrı)
    prof = [(0.598, -0.165), (0.611, -0.172), (0.620, -0.163), (0.620, 0.150), (0.613, 0.166), (0.49, 0.166), (0.482, 0.158), (0.49, 0.150),
            (0.598, 0.150)]
    lathe(Split(g, 50), c, 'x', [(r, sx * t) for r, t in prof], n=22, closed=True, a0=math.radians(14), a1=math.radians(166))
    for ph in frange(22, 158, 12):
        p_ = math.radians(ph)
        nrm = (0, math.sin(p_), -math.cos(p_))
        for t in (-0.150, 0.136):
            rv(g, (c.x + sx * t, c.y + 0.6215 * math.sin(p_), c.z - 0.6215 * math.cos(p_)), nrm, 0.0065)
        if ph in (34, 82, 130):
            rv(g, (c.x + sx * 0.167, c.y + 0.56 * math.sin(p_), c.z - 0.56 * math.cos(p_)), (sx, 0, 0), 0.0065)
            RUST_SRC.append(((c.x + sx * 0.168, c.y + 0.56 * math.sin(p_), c.z - 0.56 * math.cos(p_)), 0.012, 0.10))
    # destekler: yan kirişin üstünden çamurluğun iç kenarına
    for ph in (40, 140):
        p_ = math.radians(ph)
        top = (sx * (WH_X - 0.150), WH_Y + 0.597 * math.sin(p_), sz * AX_Z - 0.597 * math.cos(p_))
        foot = (sx * (SM_O - 0.01), SM_T + SM_F, top[2])
        cylp(g, foot, top, 0.013, n=8)
        box(g, (foot[0], foot[1] + 0.004, foot[2]), (0.05, 0.008, 0.05), bev=0.002)
        with g.lvl(2):
            nut(g, (foot[0], foot[1] + 0.008, foot[2]), UP, 0.016)


def drawbar(g):
    """Çeki oku (−z): çapraz kirişte çeki kulağı ve menteşe, iki çatal kolu, yere indirilmiş boru ve halka, tutamak, fren çubuğu
    ve kelepçeleri, emniyet zincirleri."""
    zf = -2.09
    boxr(g, -0.15, 0.15, 0.15, 0.33, zf - 0.09, zf, bev=0.01)
    hinge(g, (0, 0.24, zf - 0.13), (1, 0, 0), 0.042, 0.28, knuckles=3)
    for s in (1, -1):
        cylp(g, (s * 0.085, 0.24, zf - 0.13), (s * 0.03, 0.19, zf - 0.56), 0.028, n=12)
    P0 = Vector((0, 0.19, zf - 0.53))
    P1 = Vector((0, 0.06, -3.70))
    cylp(g, P0, P1, 0.048, n=16)
    cyl(g, P0, 0.058, 0.07, P1 - P0, n=16, bev=0.006)
    # halka (yatay) ve gövdesi
    cylp(g, (0, 0.06, -3.68), (0, 0.035, -3.79), 0.036, n=12)
    torus(g, (0, 0.03, -3.875), 'y', 0.082, 0.026, n=22, m=8)
    EARTH_SRC.append((0.0, -3.86, 0.16))
    with g.lvl(1):
        # el tutamağı (halkanın yanında)
        tube(g, [(0.05, 0.075, -3.45), (0.11, 0.13, -3.47), (0.11, 0.15, -3.57), (0.05, 0.095, -3.59)], 0.012, None, PAINT, n=6)
        # fren çubuğu ve kelepçeleri
        u = (P1 - P0).normalized()
        nrm = Vector((0, u.z, -u.y)).normalized() * -1.0
        q0, q1 = P0 + u * 0.10 + nrm * 0.062, P1 - u * 0.25 + nrm * 0.062
        cylp(g, q0, q1, 0.010, D, STEEL, n=6)
        for t in (0.25, 0.55, 0.85):
            q = P0.lerp(P1, t)
            torus(g, q, u, 0.052, 0.008, n=14, m=4)
    with g.lvl(2):
        for s in (1, -1):
            cable(g, (s * 0.12, 0.19, zf - 0.09), (s * 0.06, 0.09, -3.20), 0.06, 0.006, STEEL_C, STEEL, n=4, steps=14)
    RUST_SRC.append(((0.0, 0.20, zf - 0.13), 0.04, 0.12))
    WEAR_SRC.append(((0.11, 0.15, -3.52), 0.08))


def crutch(g):
    """Seyir dayanağı (+z): uç çapraz kirişte iki menteşe, ileri yatırılmış A çerçeve, çapraz bağ, deri kaplı U yatak, ayak."""
    zf = 2.09
    for s in (1, -1):
        boxr(g, s * 0.23, s * 0.37, 0.17, 0.31, zf - 0.005, zf + 0.035, bev=0.004)
        hinge(g, (s * 0.30, 0.24, zf + 0.07), (1, 0, 0), 0.034, 0.13, knuckles=2)
        tube(g, [(s * 0.30, 0.24, zf + 0.07), (s * 0.20, 0.18, 2.55), (s * 0.075, 0.105, 3.06)], 0.032, None, PAINT, n=12)
    cylp(g, (-0.215, 0.186, 2.50), (0.215, 0.186, 2.50), 0.022, n=10)
    # dümen rotu (ön dingil, çeki tarafı)
    cylp(g, (-0.578, 0.60, -1.43), (0.578, 0.60, -1.43), 0.017, n=10)
    box(g, (0, 0.10, 3.07), (0.22, 0.04, 0.10), bev=0.008)
    box(g, (0, 0.04, 3.07), (0.09, 0.08, 0.09), bev=0.006)
    torus(g, (0, 0.11, 3.17), 'y', 0.14, 0.022, n=16, m=8, a0=0.0, a1=math.pi)
    lathe(g, (0, 0.0, 3.17), 'y', [(0.098, 0.09), (0.119, 0.09), (0.119, 0.13), (0.098, 0.13)], LEATHER_C, LEATHER, n=12, closed=True,
          a0=0.15, a1=math.pi - 0.15)
    with g.lvl(2):
        for s in (1, -1):
            nut(g, (s * 0.14, 0.135, 3.17), UP, 0.022)
    EARTH_SRC.append((0.0, 3.07, 0.12))
    RUST_SRC.append(((0.30, 0.22, zf + 0.07), 0.03, 0.10))
    RUST_SRC.append(((-0.30, 0.22, zf + 0.07), 0.03, 0.10))


def case94(g, p, d):
    """Boş kovan (ateşlenmiş): dip halkası, gövde, boyun, açık ağız ve iç dibi."""
    M, _ = look(p, Vector(p) + Vector(d))
    with g.at(M):
        lathe(g, (0, 0, 0), 'z', [(0.0, 0.0), (0.063, 0.0), (0.063, 0.011), (0.057, 0.015), (0.0545, 0.05), (0.0522, 0.60), (0.0495, 0.675),
                                  (0.0465, 0.675), (0.0465, 0.59), (0.0, 0.59)], BRASS_C, BRASS, n=14)
        cyl(g, (0, 0, -0.001), 0.012, 0.003, 'z', COPPER_C, COPPER, n=8)


def ground_items(g):
    """Hazır fişek sehpası (dört fişek), fişek sandığı, boş kovanlar."""
    # ahşap sehpa: iki ayaklı iki sehpa, üstünde oyuklu kalaslar
    for xt in (2.10, 2.55):
        box(g, (xt, 0.27, -0.63), (0.07, 0.05, 0.62), WOOD_C, WOOD, bev=0.006, pat=P_PLANK)
        for zz in (-0.36, -0.90):
            for s in (-1, 1):
                cylp(g, (xt, 0.25, zz), (xt + s * 0.10, 0.0, zz + 0.02 * s), 0.022, WOOD_C, WOOD, n=6)
            box(g, (xt, 0.13, zz), (0.22, 0.03, 0.03), WOOD_C, WOOD, bev=0.004)
    for k in range(4):
        zz = -0.42 - k * 0.14
        shell(g, (1.86, 0.348, zz), (1, 0, 0), 94, 0.675, 0.34, col_proj=PROJ, fuze=True, band=True, n=14, neck=0.05,
              fuze_col=FUZE, ogive=0.55)
    crate(Detach(g, (0, -1, 0)), (2.75, 0.0, -1.30), (0.30, 0.22, 1.02), ry=0.35)
    # boş kovanlar: kamanın arkasında, çeki okunun iki yanında
    for (x, z, ry) in ((0.45, -2.55, 0.4), (0.85, -2.85, 1.9), (0.30, -3.18, -0.7), (1.22, -2.62, 2.6), (0.72, -3.42, 0.9),
                       (1.48, -3.05, -1.3), (-0.95, -2.55, 2.0)):
        d = Vector((math.sin(ry), -0.02, math.cos(ry))).normalized()
        p = Vector((x, 0.063, z)) - d * 0.34
        case94(g, tuple(p), tuple(d))
        CASE_MOUTHS.append(tuple(p + d * 0.675))


# ================================================================ dönen kısım
def yaw(g):
    with g.part('yaw'):
        counted(g, turntable)
        for s in (1, -1):
            counted(g, cheek, s)
        counted(g, front_drum)
        for s in (1, -1):
            counted(g, goose, s)
        counted(g, elev_drive)
        for s in (1, -1):
            counted(g, layer_station, s)
        counted(g, trav_drive)
        counted(g, fuze_station)
        counted(g, wiring)


def turntable(g):
    """Döner halka (açık oluk gövde ve baklava sac üst yüz), tapa istasyonunun basamağı, ayaklıkların taşıyıcıları."""
    rev(g, (0, 0, 0), 'y', [(0.58, 0.56), (0.58, 0.465), (0.82, 0.465), (0.82, 0.56)], n=56)
    rev(g, (0, 0, 0), 'y', [(0.82, 0.56), (0.58, 0.56)], n=56, pat=P_TREAD)
    with g.lvl(2):
        for k in range(28):
            a = 2 * math.pi * (k + 0.5) / 28
            rv(g, (0.815 * math.cos(a), 0.515, 0.815 * math.sin(a)), (math.cos(a), 0, math.sin(a)), 0.008)
    # tapa istasyonunun basamağı (baklava sac, iki köşebentle halkaya)
    M = Tr(*FZ_O) @ Ry(FZ_A)
    corners = [tuple(M @ Vector((x, 0, z))) for (x, z) in ((-0.25, -0.18), (0.25, -0.18), (0.25, 0.18), (-0.25, 0.18))]
    prism(Split(g, 60), [(c[0], c[2]) for c in corners], FZ_O[1] - 0.025, FZ_O[1], 'xz', pat=P_TREAD)
    with g.lvl(1):
        for t in (-0.16, 0.16):
            p0 = M @ Vector((t, -0.025, -0.17))
            p1 = M @ Vector((t, -0.025, 0.17))
            lbar(g, p0, p1, (0, -1, 0), M.to_3x3() @ Vector((1, 0, 0)), a=0.04, t=0.006)
    WEAR_SRC.append((tuple(M @ Vector((0.0, 0.0, 0.17))), 0.22))


def cheek_poly():
    return [(-0.62, 0.56), (0.80, 0.56), (0.80, 1.00)] + arc(TZ, TY, 0.20, -40, 220, 14)


def edge_flange(g, s, A, B, inw, step=0.085, a=0.055):
    """Yanak kenarında dışa kıvrık köşebent ve perçinleri: A, B (z, y) kenar uçları, inw kenardan yanağın içine (z, y)."""
    xo = s * CH1
    p0 = Vector((xo, A[1], A[0]))
    p1 = Vector((xo, B[1], B[0]))
    e2 = Vector((0, inw[1], inw[0])).normalized()
    lbar(g, p0, p1, (s, 0, 0), e2, a=a, t=0.008)
    n = max(2, int(round((p1 - p0).length / step)))
    for k in range(n):
        q = p0.lerp(p1, (k + 0.5) / n) + e2 * (a * 0.6) + Vector((s * 0.008, 0, 0))
        rv(g, q, (s, 0, 0), 0.0075)


def cheek(g, s):
    """Perçinli yanak: kenarlarda köşebentler, altta halkaya cıvatalı köşebent, ortada raf köşebendi, muylu yatağı ve kapağı."""
    poly = cheek_poly()
    x0, x1 = (CH0, CH1) if s > 0 else (-CH1, -CH0)
    prism(Detach(g, (-s, 0, 0)), poly, x0, x1, 'zy', bev=0.008)
    ra, rb = (-0.62, 0.56), poly[-1]
    fa, fb, fc = (0.80, 0.56), (0.80, 1.00), poly[3]
    edge_flange(g, s, ra, rb, (rb[1] - ra[1], -(rb[0] - ra[0])))
    edge_flange(g, s, fa, fb, (-1.0, 0.0))
    edge_flange(g, s, fb, fc, (-(fc[1] - fb[1]), (fc[0] - fb[0])))
    # alt köşebent: yatay kol halkanın üstünde (cıvatalı), dik kol yanakta (perçinli)
    xo = s * CH1
    lbar(g, (xo, 0.562, -0.60), (xo, 0.562, 0.78), (s, 0, 0), UP, a=0.06, t=0.009)
    with g.lvl(2):
        for z in frange(-0.56, 0.74, 0.13):
            nut(g, (xo + s * 0.035, 0.571, z), UP, 0.02)
            rv(g, (xo + s * 0.009, 0.60, z + 0.065), (s, 0, 0), 0.0075)
    # raf köşebendi (alıcının altı)
    zr = -0.62 + (1.00 - 0.56) / (rb[1] - 0.56) * (rb[0] + 0.62)
    zr = 0.0 if s > 0 else zr + 0.02
    lbar(g, (xo, 1.00, zr), (xo, 1.00, 0.79), (s, 0, 0), DOWN, a=0.05, t=0.008)
    with g.lvl(2):
        for z in frange(zr + 0.04, 0.76, 0.11):
            rv(g, (xo + s * 0.008, 0.97, z), (s, 0, 0), 0.0075)
    # muylu yatağı, kapağı, cıvataları, gres nipeli
    cyl(g, (s * 0.505, TY, TZ), 0.15, 0.11, 'x', n=32, bev=0.01)
    cyl(g, (s * 0.5725, TY, TZ), 0.12, 0.025, 'x', n=28, bev=0.004)
    with g.lvl(2):
        nut_ring(g, (s * 0.585, TY, TZ), (s, 0, 0), 0.095, 6, 0.022)
        grease(g, (s * 0.52, TY + 0.15, TZ), UP)
    g.oil.append(((s * 0.50, TY, TZ), 0.16))
    if s > 0:
        tag1(g, (CH1 + 0.001, 0.75, 0.56), (1, 0, 0), UP, 0.14, 0.08, col=BRASSP)
    # alt önde muayene kapağı (e15)
    cyl(g, (s * (CH1 + 0.006), 0.84, 0.36), 0.075, 0.012, 'x', n=20, bev=0.003)
    with g.lvl(2):
        nut_ring(g, (s * (CH1 + 0.012), 0.84, 0.36), (s, 0, 0), 0.06, 6, 0.013)
    if s > 0:
        # sol yanağın arka altında yuvarlak dişli kutusu (ref 11): gövde, cıvatalı kapak, göbek, yağ tapası
        cyl(g, (CH1 + 0.05, 0.92, -0.18), 0.16, 0.10, 'x', n=32, bev=0.012)
        cyl(g, (CH1 + 0.106, 0.92, -0.18), 0.165, 0.012, 'x', n=32, bev=0.003)
        cyl(g, (CH1 + 0.13, 0.92, -0.18), 0.06, 0.04, 'x', n=20, bev=0.005)
        with g.lvl(2):
            nut_ring(g, (CH1 + 0.112, 0.92, -0.18), (1, 0, 0), 0.145, 10, 0.016)
            hexnut(g, (CH1 + 0.15, 0.92, -0.18), (1, 0, 0), 0.03, col=D, cls=STEEL, washer=False)
            grease(g, (CH1 + 0.06, 1.08, -0.18), UP)
        g.oil.append(((CH1 + 0.11, 0.80, -0.18), 0.10))
        RUST_SRC.append(((CH1 + 0.112, 0.80, -0.18), 0.03, 0.12))
    RUST_SRC.append(((s * (CH1 + 0.03), 0.56, -0.40), 0.03, 0.10))


def front_drum(g):
    """Önde yanaklar arasında yatay tambur (ön çapraz bağ): uç flanşları ve cıvataları, ön muayene kapağı, halkaya basan ayaklar."""
    c = (0.0, 0.68, 0.62)
    cyl(g, c, 0.12, 0.90, 'x', n=32, bev=0.01)
    for s in (1, -1):
        cyl(g, (s * 0.43, c[1], c[2]), 0.15, 0.04, 'x', n=32, bev=0.005)
        with g.lvl(2):
            nut_ring(g, (s * 0.409, c[1], c[2]), (-s, 0, 0), 0.135, 10, 0.016)
        boxr(g, s * 0.16, s * 0.30, 0.56, 0.60, 0.53, 0.71, bev=0.006)
    cyl(g, (0.0, c[1], 0.745), 0.06, 0.03, 'z', n=20, bev=0.004)
    with g.lvl(2):
        nut_ring(g, (0.0, c[1], 0.76), 'z', 0.045, 6, 0.014)
        grease(g, (0.0, c[1] + 0.12, c[2]), UP)


def goose(g, s):
    """Yay denge düzeneği (e14, ref 01–05): önde altta boyuna yay kutusu (ön kapakta büyük altıgen somun ve cıvata halkası,
    arkada cıvatalı kapak, iki bant; önde tambura eyerle, arkada yanağa kulakla bağlı), kutunun ön üstünden yükselen boru,
    kaz boynu kıvrımı ve flanşlı açık ağzı, iki kelepçe."""
    xc = s * 0.24
    yc, z0, z1 = 0.95, 0.30, 0.84
    cyl(g, (xc, yc, (z0 + z1) / 2), 0.15, z1 - z0, 'z', n=28, bev=0.012)
    cyl(g, (xc, yc, z1 + 0.012), 0.158, 0.024, 'z', n=28, bev=0.004)
    cyl(g, (xc, yc, z1 + 0.05), 0.072, 0.052, 'z', n=6, bev=0.006)
    cyl(g, (xc, yc, z1 + 0.081), 0.03, 0.012, 'z', n=12)
    cyl(g, (xc, yc, z0 - 0.01), 0.156, 0.02, 'z', n=28, bev=0.004)
    with g.lvl(1):
        for zb in (0.42, 0.66):
            cyl(g, (xc, yc, zb), 0.156, 0.03, 'z', n=28, bev=0.003)
    with g.lvl(2):
        nut_ring(g, (xc, yc, z1 + 0.024), 'z', 0.136, 8, 0.016, a0=math.pi / 8)
        nut_ring(g, (xc, yc, z0 - 0.02), (0, 0, -1), 0.13, 8, 0.016, a0=math.pi / 8)
        grease(g, (xc, yc + 0.15, 0.54), UP)
    # eyer (tambura) ve yanak kulağı
    boxr(g, xc - 0.075, xc + 0.075, 0.775, 0.83, 0.56, 0.68, bev=0.006)
    boxr(g, s * 0.37, s * 0.45, 0.89, 1.0, 0.34, 0.46, bev=0.008)
    with g.lvl(2):
        for zz in (0.37, 0.43):
            nut(g, (s * 0.37, 0.965, zz), (-s, 0, 0), 0.016)
    x = s * 0.31
    zc = 0.70
    top = Vector((x, 2.18, zc))
    d = Vector((s * 0.35, 0.0, 1.0)).normalized()
    Rb = 0.13
    C = top + d * Rb
    pts = [Vector((x, 1.05, zc)), Vector((x, 1.40, zc)), Vector((x, 1.80, zc)), top]
    for k in range(1, 11):
        al = math.radians(125 * k / 10)
        pts.append(C - d * (Rb * math.cos(al)) + Vector((0, 1, 0)) * (Rb * math.sin(al)))
    tube(g, pts, 0.065, None, PAINT, n=16, caps=False)
    cyl(g, (x, 1.10, zc), 0.08, 0.05, 'y', n=20, bev=0.005)
    E = pts[-1]
    tE = (d * math.sin(math.radians(125)) + Vector((0, 1, 0)) * math.cos(math.radians(125))).normalized()
    lathe(g, E, tE, [(0.06, -0.012), (0.085, -0.012), (0.085, 0.008), (0.06, 0.008)], n=20, closed=True)
    cyl(g, E - tE * 0.05, 0.062, 0.004, tE, D, STEEL, n=16)
    for yb in (1.46, 1.86):
        torus(g, (x, yb, zc), 'y', 0.069, 0.009, n=18, m=5)
        box(g, (x + s * 0.08, yb, zc), (0.03, 0.03, 0.04), bev=0.003)
        with g.lvl(2):
            nut(g, (x + s * 0.095, yb, zc), (s, 0, 0), 0.014)
    RUST_SRC.append(((x + s * 0.065, 1.45, zc), 0.02, 0.16))
    RUST_SRC.append(((xc + s * 0.15, yc, 0.42), 0.02, 0.12))


def elev_drive(g):
    """Yükseliş pinyonu, çapraz mil ve yanak yatakları (sol dişli kutusuna)."""
    cylp(g, (-0.46, EP[0], EP[1]), (0.52, EP[0], EP[1]), 0.028, D, STEEL, n=12)
    gear_ring(g, (0.0, EP[0], EP[1]), 'x', 0.05, 0.06, 12, 0.012, inner=0.03)
    for s in (1, -1):
        cyl(g, (s * (CH0 - 0.02), EP[0], EP[1]), 0.05, 0.04, 'x', n=18, bev=0.004)
    cyl(g, (CH1 + 0.006, EP[0], EP[1]), 0.06, 0.012, 'x', n=18)
    g.oil.append(((0.0, EP[0], EP[1]), 0.09))


def layer_station(g, s):
    """Nişancı yeri (s=+1 sol: yükseliş, s=−1 sağ: yön): dişli kutusu, el çarkı, iki kadranlı alıcı ve lambası, oturak ve
    taşıyıcısı, ayaklık."""
    xc = s * 0.69
    boxr(g, s * 0.49, s * 0.80, 1.04, 1.30, 0.02, 0.34, bev=0.025)
    with g.lvl(2):
        for (yy, zz) in ((1.07, 0.05), (1.07, 0.31), (1.27, 0.05), (1.27, 0.31)):
            nut(g, (s * 0.80, yy, zz), (s, 0, 0), 0.018)
        grease(g, (s * 0.65, 1.30, 0.28), UP)
    dial_box(g, (xc, 1.48, 0.20), (0, 0, 1), UP, 0.26, 0.36, 0.18, n=2, r=0.052)
    tag1(g, (xc, 1.345, 0.201), (0, 0, 1), UP, 0.16, 0.045, col=BRASSP)
    with g.lvl(1):
        # kadran lambası (e14): direk, yuvarlak gövde, öne bakan cam
        xl = xc + s * 0.07
        cylp(g, (xl, 1.66, 0.12), (xl, 1.73, 0.12), 0.011, D, STEEL, n=8)
        cyl(g, (xl, 1.76, 0.15), 0.04, 0.08, 'z', n=16, bev=0.005)
        cyl(g, (xl, 1.76, 0.1915), 0.032, 0.003, 'z', GLASS_C, GLASS, n=16)
        cylp(g, (xc, 1.17, 0.34), (xc, 1.17, 0.42), 0.02, D, STEEL, n=12)
    handwheel(g, (xc, 1.17, 0.425), (0, 0, 1), 0.13, spokes=4)
    WEAR_SRC.append(((xc, 1.17, 0.43), 0.17))
    # oturak, direği, kolu ve payandası; ayaklık
    sc = (s * 0.86, ST_Y, 0.66)
    seat(Split(g, 40), sc, yaw=math.pi, w=0.30, d=0.28)
    cylp(g, (sc[0], ST_Y - 0.015, 0.66), (sc[0], 0.82, 0.66), 0.022, STEEL_C, STEEL, n=10)
    cylp(g, (s * CH1, 0.82, 0.66), (s * 0.875, 0.82, 0.66), 0.025, n=12)
    cylp(g, (s * CH1, 0.645, 0.66), (s * 0.80, 0.815, 0.66), 0.017, n=10)
    box(g, (s * (CH1 + 0.008), 0.73, 0.66), (0.016, 0.24, 0.07), bev=0.003)
    with g.lvl(2):
        for yy in (0.64, 0.82):
            nut(g, (s * (CH1 + 0.016), yy, 0.66), (s, 0, 0), 0.016)
    WEAR_SRC.append(((sc[0], ST_Y + 0.02, 0.66), 0.17))
    cylp(g, (s * CH1, 0.62, 0.30), (s * 0.76, 0.625, 0.30), 0.02, n=10)
    box(Detach(g, (0, -1, 0)), (s * 0.86, 0.637, 0.30), (0.22, 0.024, 0.13), bev=0.003, pat=P_TREAD)
    WEAR_SRC.append(((s * 0.86, 0.65, 0.30), 0.14))


def trav_drive(g):
    """Yön nişancısının dişli kutusundan dikey mil, yatağı, sabit dişliye pinyon ve koruyucusu."""
    boxr(g, -0.80, -0.935, 1.04, 1.22, 0.02, 0.24, bev=0.02)
    cylp(g, (TPX, 1.045, TPZ), (TPX, 0.47, TPZ), 0.022, D, STEEL, n=12)
    gear_ring(g, (TPX, 0.445, TPZ), 'y', 0.05, 0.045, 13, 0.012, inner=0.02)
    ang = math.atan2(TPZ, TPX)
    rm = 0.865
    box(g, (rm * math.cos(ang), 0.515, rm * math.sin(ang)), (0.09, 0.07, 0.07), M=Ry(math.pi / 2 - ang), bev=0.006)
    cyl(g, (TPX, 0.515, TPZ), 0.04, 0.07, 'y', n=14, bev=0.004)
    # pinyon koruyucusu (dış yarısı)
    phi_out = math.atan2(-TPZ, TPX)
    lathe(Split(g, 60), (TPX, 0.0, TPZ), 'y', [(0.064, 0.415), (0.071, 0.415), (0.071, 0.49), (0.064, 0.49)], n=10, closed=True,
          a0=phi_out - 1.2, a1=phi_out + 1.2)
    g.oil.append(((TPX, 0.445, TPZ), 0.08))


def fuze_station(g):
    """Tapa istasyonu (Receiver Fuze No. 3 Mk I, ref 06): altta tapa ayar kutusu (tapa yuvası, kapak menteşeleri, sağında
    el çarkı ve pirinç topuzu), iki ayaklı flanşlı kaide ve ara mili, üstte dökme alıcı (sol üstte yuvarlak çıkıntı ve zincirli
    kapak, sağda omuz ve pirinç çerçeveli pencere, büyük kara kadran: çelik çerçeve, 8 vida, beyaz ve kırmızı ibre, pirinç
    göbek; solda küçük pencere, iki pirinç levha, sol yanda zincirli tırtıllı topuz)."""
    M = Tr(*FZ_O) @ Ry(FZ_A)
    with g.at(M):
        boxr(g, -0.20, 0.20, 0.0, 0.21, -0.13, 0.13, bev=0.02)
        lathe(g, (0.07, 0.21, 0.02), 'y', [(0.0, 0.0), (0.075, 0.0), (0.075, 0.07), (0.068, 0.076), (0.052, 0.076), (0.052, 0.03), (0.0, 0.03)], n=24)
        with g.lvl(1):
            torus(g, (0.07, 0.262, 0.02), 'y', 0.050, 0.006, BRASS_C, BRASS, n=16, m=5)
            for xh in (-0.15, -0.03):
                hinge(g, (xh, 0.212, -0.128), (1, 0, 0), 0.010, 0.06, knuckles=2)
        tag1(g, (-0.07, 0.11, 0.131), (0, 0, 1), UP, 0.12, 0.05, col=BRASSP)
        cylp(g, (0.20, 0.11, 0.0), (0.245, 0.11, 0.0), 0.016, D, STEEL, n=10)
        handwheel(g, (0.25, 0.11, 0.0), (1, 0, 0), 0.085, spokes=5, handle=False)
        hp = Vector((0.262, 0.11 + 0.085, 0.0))
        cylp(g, hp, hp + Vector((0.035, 0, 0)), 0.006, STEEL_C, STEEL, n=6)
        sphere(g, hp + Vector((0.045, 0, 0)), 0.016, BRASS_C, BRASS, n=10, m=5)
        # kaide
        for sx_ in (-1, 1):
            x0 = sx_ * 0.10
            boxr(g, x0 - 0.024, x0 + 0.024, 0.21, 0.53, -0.024, 0.024, bev=0.004)
            boxr(g, x0 - 0.05, x0 + 0.05, 0.21, 0.226, -0.05, 0.05, bev=0.003)
            boxr(g, x0 - 0.05, x0 + 0.05, 0.514, 0.53, -0.05, 0.05, bev=0.003)
            with g.lvl(2):
                for zz in (-0.035, 0.035):
                    nut(g, (x0 + 0.035, 0.226, zz), UP, 0.012)
        cylp(g, (0, 0.21, 0), (0, 0.53, 0), 0.013, D, STEEL, n=10)
        # alıcı gövdesi
        boxr(g, -0.17, 0.17, 0.53, 0.86, -0.06, 0.06, bev=0.018)
        cyl(g, (-0.10, 0.86, 0.0), 0.075, 0.12, 'z', n=24, bev=0.01)
        boxr(g, 0.12, 0.21, 0.70, 0.84, -0.05, 0.05, bev=0.015)
        # kara kadran
        cyl(g, (0.0, 0.68, 0.064), 0.113, 0.008, 'z', D, STEEL, n=28, bev=0.002)
        cyl(g, (0.0, 0.68, 0.0685), 0.100, 0.002, 'z', DIAL_C, DIAL, n=32)
        torus(g, (0.0, 0.68, 0.069), 'z', 0.105, 0.006, BRIGHT_C, BRIGHT, n=28, m=6)
        g.dials.append((tuple(g.world((0.0, 0.68, 0.0695))), tuple(g.wdir((0, 0, 1))), tuple(g.wdir((0, 1, 0))), 0.100, 2.3))
        FUZE_DIAL.append((tuple(g.world((0.0, 0.68, 0.0695))), tuple(g.wdir((0, 0, 1))), 0.100))
        cyl(g, (0.0, 0.68, 0.073), 0.015, 0.008, 'z', BRASS_C, BRASS, n=12)
        with g.lvl(2):
            for k in range(8):
                an = 2 * math.pi * k / 8 + math.pi / 8
                cyl(g, (0.109 * math.cos(an), 0.68 + 0.109 * math.sin(an), 0.0705), 0.005, 0.004, 'z', BRIGHT_C, BRIGHT, n=6)
        # küçük pencere (sol), pirinç levhalar, pirinç çerçeveli pencere (sağ omuzda)
        box(g, (-0.135, 0.60, 0.0615), (0.045, 0.034, 0.003), GLASS_C, GLASS)
        box(g, (-0.135, 0.60, 0.0605), (0.055, 0.044, 0.002), D, STEEL)
        tag1(g, (0.0, 0.555, 0.061), (0, 0, 1), UP, 0.17, 0.034, col=BRASSP)
        tag1(g, (-0.115, 0.775, 0.061), (0, 0, 1), UP, 0.075, 0.042, col=BRASSP, rivets=False)
        box(g, (0.165, 0.77, 0.052), (0.066, 0.056, 0.004), BRASS_C, BRASS)
        box(g, (0.165, 0.77, 0.0545), (0.048, 0.038, 0.002), GLASS_C, GLASS)
        # yuvarlak çıkıntının kapağı ve zinciri, sol yanda tırtıllı topuz ve zinciri
        cyl(g, (-0.10, 0.86, 0.066), 0.032, 0.012, 'z', n=16, bev=0.003)
        cyl(g, (-0.10, 0.86, 0.074), 0.008, 0.006, 'z', BRASS_C, BRASS, n=8)
        cylp(g, (-0.17, 0.70, 0.0), (-0.205, 0.70, 0.0), 0.012, D, STEEL, n=8)
        cyl(g, (-0.215, 0.70, 0.0), 0.028, 0.028, 'x', BRIGHT_C, BRIGHT, n=16, pat=P_KNURL)
        with g.lvl(2):
            cable(g, (-0.10, 0.835, 0.072), (-0.16, 0.66, 0.064), 0.03, 0.0025, STEEL_C, STEEL, n=4, steps=8)
            cable(g, (-0.215, 0.682, 0.0), (-0.172, 0.58, 0.03), 0.02, 0.0025, STEEL_C, STEEL, n=4, steps=8)
            for (xx, yy) in ((-0.15, 0.545), (0.15, 0.545), (-0.15, 0.845), (0.15, 0.845)):
                nut(g, (xx, yy, 0.061), (0, 0, 1), 0.014)
    WEAR_SRC.append((tuple(M @ Vector((0.25, 0.11, 0.0))), 0.11))
    WEAR_SRC.append((tuple(M @ Vector((0.07, 0.28, 0.02))), 0.09))
    WEAR_SRC.append((tuple(M @ Vector((-0.215, 0.70, 0.0))), 0.05))


def wiring(g):
    """Sağ yanakta bağlantı kutusu; alıcılara ve tapa alıcısına kablolar (halka üstünden arkadan dolanır), kelepçeler."""
    boxr(g, -0.57, -0.49, 0.62, 0.84, -0.32, -0.10, bev=0.012)
    tag1(g, (-0.571, 0.73, -0.21), (-1, 0, 0), UP, 0.08, 0.05)
    with g.lvl(2):
        for (yy, zz) in ((0.64, -0.30), (0.64, -0.12), (0.82, -0.30), (0.82, -0.12)):
            nut(g, (-0.571, yy, zz), (-1, 0, 0), 0.016)
    with g.lvl(1):
        for zz in (-0.27, -0.15):
            cyl(g, (-0.535, 0.605, zz), 0.014, 0.03, 'y', D, STEEL, n=8)
        cyl(g, (-0.535, 0.855, -0.27), 0.014, 0.03, 'y', D, STEEL, n=8)
        cyl(g, (-0.69, 1.62, -0.035), 0.016, 0.03, 'z', D, STEEL, n=8)
        cyl(g, (0.69, 1.62, -0.035), 0.016, 0.03, 'z', D, STEEL, n=8)
        tube(g, [(-0.535, 0.87, -0.27), (-0.535, 0.95, -0.26), (-0.52, 1.20, -0.20), (-0.56, 1.46, -0.10), (-0.64, 1.59, -0.06),
                 (-0.69, 1.62, -0.05)], 0.011, BLACK_C, RUBBER, n=6)
        ring_pts = [(-0.535, 0.59, -0.27), (-0.56, 0.572, -0.33)]
        for k in range(9):
            a = math.radians(205 + (283 - 205) * k / 8)
            ring_pts.append((0.66 * math.cos(a), 0.572, 0.66 * math.sin(a)))
        ring_pts += [(0.36, 0.572, -0.66), (0.52, 0.572, -0.645), (0.525, 0.70, -0.57), (0.52, 1.00, -0.40), (0.52, 1.20, -0.24),
                     (0.56, 1.46, -0.10), (0.64, 1.59, -0.06), (0.69, 1.62, -0.05)]
        tube(g, ring_pts, 0.011, BLACK_C, RUBBER, n=6)
        Mf = Tr(*FZ_O) @ Ry(FZ_A)
        fz_back = Mf @ Vector((0.0, 0.70, -0.075))
        cyl(g, tuple(Mf @ Vector((0.0, 0.70, -0.066))), 0.014, 0.018, Mf.to_3x3() @ Vector((0, 0, 1)), D, STEEL, n=8)
        cable(g, (0.50, 1.16, -0.30), tuple(fz_back), 0.05, 0.010, BLACK_C, RUBBER, n=6, steps=10)
    with g.lvl(2):
        for p in ((-0.52, 1.05, -0.24), (-0.53, 1.33, -0.15), (0.52, 0.85, -0.49), (0.52, 1.10, -0.32), (0.53, 1.33, -0.17)):
            box(g, (p[0] + (0.012 if p[0] > 0 else -0.012), p[1], p[2]), (0.012, 0.03, 0.034), STEEL_C, STEEL, bev=0.002)


# ================================================================ beşik (yükselen, geri tepmeyen)
def pitch(g):
    with g.part('pitch'):
        counted(g, cradle)
        counted(g, cylinders)
        counted(g, elev_arc)
        counted(g, rear_frame)
        counted(g, tray)


def cradle(g):
    """Muylu göbekleri ve kulak levhaları, U beşik, önde basamaklı kare burç bloğu (namlu deliği, pirinç keçe bileziği)."""
    for s in (1, -1):
        cyl(g, (s * 0.345, 0, 0), 0.11, 0.25, 'x', n=28, bev=0.008)
        prism(Detach(g, (-s, 0, 0)), [(-0.12, -0.10), (0.30, -0.10), (0.30, 0.14), (-0.02, 0.14), (-0.12, 0.06)], s * 0.22, s * 0.27, 'zy', bev=0.006)
        with g.lvl(2):
            grease(g, (s * 0.335, 0.11, 0.0), UP)
    U = [(-0.22, 0.04), (0.22, 0.04), (0.22, 0.30), (0.17, 0.30), (0.17, 0.10), (-0.17, 0.10), (-0.17, 0.30), (-0.22, 0.30)]
    prism(g, U, 0.02, 0.40, 'xy', bev=0.008)
    with g.lvl(2):
        for s in (1, -1):
            rv_run(g, (s * 0.22, 0.27, 0.05), (s * 0.22, 0.27, 0.37), (s, 0, 0), 0.08, 0.008)
    # burç bloğu
    plate(g, [(-0.18, -0.16), (0.18, -0.16), (0.18, 0.44), (-0.18, 0.44)], [circle(0.0, 0.24, 0.14, 28)[::-1]], 0.40, 0.58, 'xy', bev=0.01)
    boxr(g, -0.125, 0.125, 0.44, 0.47, 0.42, 0.565, bev=0.006)
    lathe(g, (0.0, 0.24, 0.0), 'z', [(0.131, 0.578), (0.142, 0.578), (0.142, 0.592), (0.131, 0.592)], BRASS_C, BRASS, n=28, closed=True)
    with g.lvl(2):
        for (x, y) in ((-0.15, -0.13), (0.15, -0.13), (-0.15, 0.41), (0.15, 0.41)):
            hexnut(g, (x, y, 0.581), (0, 0, 1), 0.024, washer=False)
    tag1(g, (0.181, 0.16, 0.49), (1, 0, 0), UP, 0.09, 0.05)
    g.oil.append(((0.0, TY + 0.10, TZ + 0.55), 0.14))


def cylinders(g):
    """Üstte geri getirici silindiri (arka kubbe, ön keçe flanşı ve iki kol deliği, bantlar, dolum tapası), altta fren silindiri
    (arkada kapak, önde keçe bileziği); ön kelepçe ve orta eyer."""
    yc = 0.535
    lathe(g, (0, yc, 0), 'z', [(0.0, -0.78), (0.06, -0.775), (0.088, -0.755), (0.10, -0.73), (0.10, -0.70), (0.095, -0.69), (0.095, 0.54),
                               (0.104, 0.545), (0.104, 0.585), (0.0, 0.585)], n=28)
    for x in (0.035, -0.035):
        cyl(g, (x, yc, 0.5865), 0.021, 0.003, 'z', D, STEEL, n=12)
    with g.lvl(1):
        for zb in (-0.40, 0.08):
            cyl(g, (0, yc, zb), 0.103, 0.03, 'z', n=28, bev=0.003)
    with g.lvl(2):
        hexnut(g, (0.0, yc + 0.095, -0.25), UP, 0.024, col=D, cls=STEEL, washer=False)
        nut_ring(g, (0, yc, 0.586), 'z', 0.078, 8, 0.014)
    # ön kelepçe (blok basamağının üstünde) ve orta eyer
    cyl(g, (0, yc, 0.49), 0.109, 0.08, 'z', n=28, bev=0.004)
    boxr(g, -0.07, 0.07, 0.44, 0.47, 0.45, 0.53, bev=0.004)
    cyl(g, (0, yc, 0.17), 0.106, 0.07, 'z', n=28, bev=0.004)
    boxr(g, -0.21, 0.21, 0.40, 0.45, 0.13, 0.21, bev=0.006)
    for s in (1, -1):
        boxr(g, s * 0.17, s * 0.205, 0.30, 0.40, 0.13, 0.21, bev=0.004)
    with g.lvl(2):
        for s in (1, -1):
            nut(g, (s * 0.12, 0.45, 0.17), UP, 0.018)
    # fren silindiri
    lathe(g, (0, -0.045, 0), 'z', [(0.0, -0.445), (0.055, -0.44), (0.085, -0.42), (0.085, 0.40), (0.0, 0.40)], n=24)
    cyl(g, (0, -0.045, 0.582), 0.052, 0.008, 'z', D, STEEL, n=16)
    with g.lvl(2):
        hexnut(g, (0.0, -0.045, -0.447), (0, 0, -1), 0.03, col=D, cls=STEEL, washer=False)
    g.oil.append(((0.0, TY - 0.13, TZ + 0.58), 0.08))


def elev_arc(g):
    """Dişli yükseliş yayı (orta düzlemde, 245°–340°), hafifletme delikli gövde levhası, uç dayanakları."""
    gear_sector(g, (0, 0, 0), 'x', 0.62, 0.05, math.radians(245), math.radians(340), 44, 0.02, web=0.50)
    inner = [at_phi(0.51, 245 + (340 - 245) * k / 14) for k in range(15)]
    poly = inner + [(-0.40, -0.10), (-0.05, -0.12), (0.30, -0.12)]
    holes = [circle(-0.20, -0.32, 0.06, 16)[::-1], circle(0.06, -0.345, 0.055, 16)[::-1], circle(-0.36, -0.235, 0.045, 14)[::-1]]
    plate(Detach(g, (-1, 0, 0)), poly, holes, -0.012, 0.012, 'zy', bev=0.003)
    with g.lvl(1):
        for ph in (242.0, 343.0):
            dz, dy = at_phi(0.555, ph)
            box(g, (0, dy, dz), (0.07, 0.05, 0.06), M=Rx(math.radians(ph - 90)), bev=0.005)


def rear_frame(g):
    """Arkada iki kılavuz kirişi, kamanın altında çapraz çubuk, kamanın içinden geçtiği kemer ve silindir bağı."""
    for s in (1, -1):
        boxr(Detach(g, (-s, 0, 0)), s * 0.27, s * 0.31, -0.08, 0.08, -0.76, -0.06, bev=0.008)
        boxr(Detach(g, (-s, 0, 0)), s * 0.27, s * 0.31, 0.08, 0.46, -0.74, -0.66, bev=0.006)
        with g.lvl(2):
            rv_run(g, (s * 0.31, 0.0, -0.70), (s * 0.31, 0.0, -0.14), (s, 0, 0), 0.09, 0.0075)
    boxr(Detach(g, (0, -1, 0)), -0.31, 0.31, 0.44, 0.48, -0.74, -0.66, bev=0.006)
    cyl(g, (0, 0.535, -0.70), 0.1015, 0.06, 'z', n=28, bev=0.004)
    boxr(g, -0.27, 0.27, -0.08, 0.0, -0.43, -0.37, bev=0.005)
    with g.lvl(2):
        for s in (1, -1):
            nut(g, (s * 0.31, 0.46, -0.70), (s, 0, 0), 0.02)


def tray(g):
    """Doldurma tablası (solda, namluya koşut): yarım oluk, kenar dudakları, arka dayanak ve tutamak, sol kılavuz kirişine iki
    menteşe, mandal."""
    xc, yc = 0.355, 0.17
    lathe(Split(g, 60), (xc, yc, 0), 'z', [(0.053, -1.05), (0.065, -1.05), (0.065, -0.40), (0.053, -0.40)], n=12, closed=True,
          a0=math.pi, a1=2 * math.pi)
    for s in (1, -1):
        boxr(g, xc + s * 0.053, xc + s * 0.071, yc - 0.004, yc + 0.010, -1.05, -0.40, bev=0.002)
    prism(g, [(xc - 0.065, yc), (xc + 0.065, yc)] + [(xc + 0.065 * math.cos(a), yc + 0.065 * math.sin(a)) for a in
              [math.pi * (1 + k / 8) for k in range(1, 8)]][::-1], -1.064, -1.050, 'xy', bev=0.002)
    with g.lvl(1):
        tube(g, [(xc - 0.03, yc - 0.03, -1.064), (xc - 0.03, yc - 0.03, -1.12), (xc + 0.03, yc - 0.03, -1.12), (xc + 0.03, yc - 0.03, -1.064)],
             0.009, STEEL_C, STEEL, n=6)
        for zh in (-0.50, -0.72):
            hinge(g, (0.297, 0.10, zh), (0, 0, 1), 0.016, 0.08, knuckles=2)
            box(g, (0.309, 0.112, zh), (0.025, 0.02, 0.07), bev=0.003)
        lever(g, (xc + 0.072, yc + 0.005, -0.60), (xc + 0.072, yc + 0.06, -0.66), 0.006, knob=0.011, col=D, cls=STEEL)
    WEAR_SRC.append((W((xc, yc + 0.07, -1.10)), 0.07))
    WEAR_SRC.append((W((xc + 0.072, yc + 0.03, -0.63)), 0.05))
    WEAR_SRC.append((W((xc, yc - 0.03, -1.10)), 0.06))


def W(p):
    """Beşik yerel → dünya (dinlenme duruşu)."""
    return (p[0], p[1] + TY, p[2] + TZ)


# ================================================================ namlu (geri tepen)
def recoil(g):
    with g.part('recoil'):
        counted(g, breech)
        counted(g, barrel)
        counted(g, yoke)


def breech(g):
    """Kama halkası: yatay sürgülü kama (parlak yüz), sağda kamanın parlak ucu, kam kutusu ve kama kolu, solda ateşleme
    kutusu, ortada ateşleme düzeni; yüzleri yeniden kurulur (aa113: kutu yüzü parçanın altında gizli kalınca kara pişiyordu)."""
    with g.at(Tr(0, BY, 0)):
        boxr(Drop(g, (0, 0, -1), (1, 0, 0), (-1, 0, 0)), -0.19, 0.19, -0.18, 0.18, -0.45, 0.0, bev=0.025)
        bm = bmesh.new()
        O = [bm.verts.new((x, y, -0.45)) for x, y in ((-0.165, -0.155), (0.165, -0.155), (0.165, 0.155), (-0.165, 0.155))]
        I = [bm.verts.new((x, y, -0.45)) for x, y in ((-0.12, -0.10), (0.12, -0.10), (0.12, 0.10), (-0.12, 0.10))]
        for k in range(4):
            bm.faces.new((O[k], I[k], I[(k + 1) % 4], O[(k + 1) % 4]))
        g.put(bm, None, PAINT)
        boxr(Drop(g, (0, 0, 1)), -0.12, 0.12, -0.10, 0.10, -0.455, -0.45, BRIGHT_C, BRIGHT)
        side = [(-0.425, -0.155), (-0.025, -0.155), (-0.025, 0.155), (-0.425, 0.155)]
        blk = [(-0.41, -0.10), (-0.22, -0.10), (-0.22, 0.10), (-0.41, 0.10)]
        cam = [(-0.20, -0.02), (-0.05, -0.02), (-0.05, 0.12), (-0.20, 0.12)]
        flat_face(g, [side, blk, cam], -0.19, -1)
        flat_face(g, [blk], -0.19, -1, BRIGHT_C, BRIGHT)
        boxr(Drop(g, (1, 0, 0)), -0.215, -0.19, -0.02, 0.12, -0.20, -0.05, bev=0.006)
        fire = [(-0.38, -0.08), (-0.22, -0.08), (-0.22, 0.06), (-0.38, 0.06)]
        flat_face(g, [side, fire], 0.19, 1)
        boxr(Drop(g, (-1, 0, 0)), 0.19, 0.212, -0.08, 0.06, -0.38, -0.22, bev=0.005)
        with g.lvl(1):
            cyl(Drop(g, (0, 0, 1)), (0, 0, -0.4565), 0.032, 0.007, 'z', D, STEEL, n=14)
            lever(g, (-0.222, 0.07, -0.12), (-0.226, -0.15, -0.30), 0.012, knob=0.018, col=D, cls=STEEL)
            cyl(g, (-0.215, 0.07, -0.12), 0.024, 0.02, 'x', D, STEEL, n=12)
        tag1(g, (0.0, 0.181, -0.24), UP, (0, 0, 1), 0.12, 0.07)
        with g.lvl(2):
            for (x, y) in ((-0.145, -0.135), (0.145, -0.135), (-0.145, 0.135), (0.145, 0.135)):
                hexnut(g, (x, y, -0.451), (0, 0, -1), 0.022, washer=False)
            grease(g, (0.191, 0.11, -0.10), (1, 0, 0))
            cylp(g, (0.02, 0.0, -0.462), (0.06, -0.04, -0.47), 0.005, D, STEEL, n=6)
    g.oil.append(((0.0, TY + BY - 0.19, TZ - 0.25), 0.16))
    WEAR_SRC.append((W((-0.226, BY - 0.15, -0.30)), 0.05))


def barrel(g):
    """Namlu: kama halkasının önünde bilezik, beşikte kalan gövde, parlak kayma yüzeyi (0,58–1,40), boyunduruk yeri, uzun
    gövde, basamak bileziği (ağızdan 1,96 m), ince uç, ağız şişkinliği, yivli iç (koyu)."""
    with g.at(Tr(0, BY, 0)):
        lathe(g, (0, 0, 0), 'z', [(0.152, 0.0), (0.152, 0.055), (0.134, 0.062), (0.130, 0.58)], n=32)
        lathe(g, (0, 0, 0), 'z', [(0.0, 0.58), (0.130, 0.58), (0.1275, 0.585), (0.1275, 1.40), (0.130, 1.405), (0.0, 1.405)],
              BRIGHT_C, BRIGHT, n=32)
        prof = [(0.130, 1.405), (0.130, 1.50), (0.128, 1.56), (0.124, 2.535), (0.136, 2.54), (0.136, 2.57), (0.092, 2.60), (0.086, 4.42),
                (0.0905, 4.43), (0.0905, 4.497), (0.087, 4.507), (0.047, 4.507)]
        lathe(g, (0, 0, 0), 'z', prof, n=32)
        rev(g, (0, 0, 0), 'z', [(0.047, 4.507), (0.047, 4.25), (0.0, 4.25)], D, STEEL, n=24)
    g.oil.append(((0.0, TY + BY - 0.13, TZ + 1.0), 0.35))


def yoke(g):
    """Boyunduruk: namluya kelepçeli bilezik, üstte iki geri getirici kolunun, altta fren kolunun gözü; yanlarda kelepçe
    kulakları ve cıvataları; önde kol somunları. Kollar parlak, geri tepmede silindirlere girer."""
    with g.at(Tr(0, BY, 0)):
        lathe(g, (0, 0, 0), 'z', [(0.130, 1.43), (0.165, 1.43), (0.165, 1.52), (0.130, 1.52)], n=32, closed=True)
        boxr(g, -0.075, 0.075, 0.12, 0.34, 1.43, 1.52, bev=0.012)
        boxr(g, -0.055, 0.055, -0.33, -0.12, 1.43, 1.52, bev=0.012)
        for s in (1, -1):
            boxr(g, s * 0.155, s * 0.20, -0.04, 0.04, 1.44, 1.51, bev=0.006)
        for x in (0.035, -0.035):
            cylp(g, (x, 0.295, 0.50), (x, 0.295, 1.435), 0.016, BRIGHT_C, BRIGHT, n=12)
        cylp(g, (0, -0.285, 0.45), (0, -0.285, 1.435), 0.022, BRIGHT_C, BRIGHT, n=12)
        with g.lvl(1):
            for (x, y) in ((0.035, 0.295), (-0.035, 0.295), (0.0, -0.285)):
                hexnut(g, (x, y, 1.522), (0, 0, 1), 0.036, washer=True, col=D, cls=STEEL, lvl=1)
        with g.lvl(2):
            for s in (1, -1):
                hexnut(g, (s * 0.20, 0.0, 1.475), (s, 0, 0), 0.026, washer=False)
                hexnut(g, (s * 0.155, 0.0, 1.475), (-s, 0, 0), 0.026, washer=False)


# ================================================================ boya
_SH8 = ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1))


def _dil(m):
    out = m.copy()
    for sh in _SH8:
        out |= np.roll(m, sh, (0, 1))
    return out


def _spread(src, A, B, region, iters):
    """src dokularının değerini region içindeki öbür dokulara halka halka, komşu ortalamasıyla yayar (aa120'den)."""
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
    """Gizli dokunun ortam gölgesi (aa120'nin yöntemi): başka parçanın altında kalan yüz pişirmede kapkara çıkar; orta ve uzak
    görünüşte üstteki ince parça seyreltmede kaybolunca bu kara iz açığa çıkmasın diye gizli dokular parça yokmuş gibi
    doldurulur: görünen dokuya bitişik ilk halka komşu ortalamasıyla, içerisi k+1 doku uzaktaki açık yüzeyden, hiç kaynağı
    olmayan ada nötr değerle. Yerinde değiştirir."""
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
    print('gizli doku (unhide_ao):', unhide_ao(P.AO, P.AOS, P.cover))
    lin, fbm, mix = P.lin_hex, P.fbm, P.mix
    Kc = P.K
    C = P.C
    x, y, z = P.x, P.y, P.z
    cov = P.cover
    pid = P.pid
    cls = P.cls
    PAINTc = cls == Kc.PAINT
    ID_B = P.PID.get('base', -9)
    ID_Y = P.PID.get('yaw', -9)
    ID_R = P.PID.get('recoil', -9)

    def ss(a, b, t):
        t = np.clip((t - a) / (b - a), 0, 1)
        return t * t * (3 - 2 * t)

    F1 = fbm(x * 0.7 + 3.1, y * 1.0 + 1.7, z * 0.7 + 8.2, 3)
    fine = fbm(x * 22 + 1.3, y * 22 + 7.1, z * 22 + 2.9, 2)
    base = cov & (pid == ID_B)
    # cephane (hazır fişekler, boş kovanlar): yeni çıkmış pirinç ve boyalı mermi temiz kalır; toz ve çamurdan önceki hâli
    ammo = cov & ((cls == Kc.BRASS) | (cls == Kc.COPPER) | (np.abs(C - lin(PROJ)).max(-1) < 0.03) | (np.abs(C - lin(FUZE)).max(-1) < 0.03))
    C0, GL0, H0 = C.copy(), P.GL.copy(), P.H.copy()
    # ---- Khaki Green No. 3: püskürtme ton farkı, sahada fırçayla sürülmüş rötuş lekeleri (biraz kahveye kaçan, mat), güneşte
    # solan üstler
    tone = (0.93 + 0.12 * F1 + 0.04 * (P.n2 - 0.5))[..., None]
    C = np.where(PAINTc[..., None], C * tone, C)
    patch = ss(0.64, 0.70, fbm(x * 1.5 + 11, y * 1.5 + 3, z * 1.5 + 5, 2)) * PAINTc * cov
    brush = 0.85 + 0.3 * fbm(x * 3 + 1, y * 40 + 2, z * 3 + 7, 2)
    C = mix(C, lin(0x57533A) * brush[..., None], patch * 0.45)
    P.GL = P.GL * (1 - 0.35 * patch)
    sun = ss(0.35, 0.95, P.ny) * 0.12 * PAINTc
    C = mix(C, lin(0x7C7A5E), sun)
    # ---- toz örtüsü: yukarı bakan her yüzde ince, tabanda kalın; yere yaklaştıkça artar
    up = ss(0.55, 0.95, P.ny) * cov
    dn = (0.25 + 0.75 * fbm(x * 5 + 2, y * 5, z * 5 + 4, 3)) * up
    C = mix(C, lin(DUST), np.clip(dn * np.where(base, 0.5, 0.22), 0, 0.6))
    gnd = ss(0.9, 0.05, y) * base * (0.5 + 0.5 * fbm(x * 3 + 5, y * 3, z * 3 + 1, 3))
    C = mix(C, lin(DUST), np.clip(gnd * 0.35, 0, 0.35))
    # ---- tabanın altı: toprak sıçrantısı ve kuru çamur, yere yakın koyulaşır; altlar çamurlu
    mudN = fbm(x * 6 + 1, y * 6 + 3, z * 6 + 5, 3)
    wetM = mix(lin(0x3B3127), lin(MUD), ss(0.3, 0.75, fine))
    dryM = mix(lin(0x7D705A), lin(0x968A72), ss(0.4, 0.8, fine))
    ml = 0.10 + 0.07 * (mudN - 0.5)
    low = ss(ml + 0.10, ml - 0.04, y) * base
    amt = np.clip(low * (0.6 + 0.4 * mudN), 0, 0.92)
    C = mix(C, mix(dryM, wetM, ss(ml, ml - 0.07, y)[..., None]), amt)
    under = base & (P.ny < -0.5) & (y < 0.45)
    C = mix(C, dryM, np.clip(under * (0.35 + 0.4 * mudN), 0, 0.7))
    splash = base & (y < 0.60) & (fine > 0.62) & (np.abs(P.ny) < 0.6)
    C = mix(C, dryM, 0.55 * splash * ss(0.60, 0.15, y))
    # ---- kriko tablaları, kazıklar, çeki halkası: çevresinde sıkışmış toprak, yer çizgisinde ıslak
    ear = np.zeros_like(y)
    for (ex, ez, er) in EARTH_SRC:
        d_ = np.sqrt((x - ex) ** 2 + (z - ez) ** 2)
        ear = np.maximum(ear, np.clip(1 - d_ / er, 0, 1))
    em = base & (ear > 0) & (y < 0.32) & (cls != Kc.EARTH)
    ea = np.clip(ear * 1.7, 0, 1) * ss(0.32, 0.02, y) * (0.55 + 0.45 * mudN) * em
    C = mix(C, mix(dryM, wetM, ss(0.10, 0.0, y)[..., None]), np.clip(ea, 0, 0.9))
    P.H = P.H + 0.0009 * (amt + 0.5 * splash + ea) * (mudN - 0.3)
    P.GL = P.GL * (1 - 0.65 * np.clip(amt + under * 0.5 + ea, 0, 1))
    # ---- cephane: yalnız ince toz; boş kovanın ağzında barut isi, içi kararmış; pirincin donuk ve parlak yerleri
    adust = (0.06 + 0.12 * fbm(x * 7 + 3, y * 7, z * 7 + 1, 3)) * (0.4 + 0.6 * ss(0.2, 0.9, P.ny))
    tarn = 0.88 + 0.2 * fbm(x * 4 + 9, y * 4 + 2, z * 4 + 6, 3)
    Ca = np.where((cls == Kc.BRASS)[..., None], C0 * tarn[..., None], C0)
    Ca = mix(Ca, lin(DUST), adust)
    sootc = np.zeros_like(y)
    for (mx, my, mz) in CASE_MOUTHS:
        d_ = np.sqrt((x - mx) ** 2 + (y - my) ** 2 + (z - mz) ** 2)
        sootc = np.maximum(sootc, np.clip(1 - d_ / 0.13, 0, 1))
    sootc = sootc * (cls == Kc.BRASS) * (0.7 + 0.3 * fine)
    Ca = mix(Ca, lin(0x2A251D), np.clip(sootc ** 1.3 * 0.85, 0, 0.85))
    C = np.where(ammo[..., None], Ca, C)
    P.GL = np.where(ammo, GL0 * (1 - 0.5 * sootc) * (0.8 + 0.2 * tarn), P.GL)
    P.H = np.where(ammo, H0, P.H)
    # ---- doldurma tablası: oluğun dibi fişeklerin kaymasıyla parlak çelik, boyuna çizikli; yan duvarlarda aşınmış boya
    tr_r = np.sqrt((x - 0.355) ** 2 + (y - (TY + 0.17)) ** 2)
    trough = cov & (pid == P.PID.get('pitch', -9)) & (tr_r < 0.059) & (y < TY + 0.172) & (z > TZ - 1.05) & (z < TZ - 0.40)
    scr = fbm(x * 260 + 1, y * 260 + 5, z * 5 + 2, 2)
    polish = trough & (np.abs(x - 0.355) < 0.030 + 0.006 * (fine - 0.5))
    cls[polish] = Kc.BRIGHT
    C = np.where(polish[..., None], lin(0x8E9294) * (0.78 + 0.32 * scr[..., None]), C)
    P.GL = np.where(polish, 0.75 + 0.2 * scr, P.GL)
    side = trough & ~polish
    C = np.where(side[..., None], mix(C, lin(0x76797A) * (0.8 + 0.3 * scr[..., None]), 0.45 * ss(0.55, 0.85, scr)[..., None]), C)
    # Tabla ince parçalardan (1,2–1,8 cm): çalıştırıcı oluğun içini kuytu sayıp kir ve pas, ince dudakları kenar sayıp her yerde
    # astar açıyordu (önizlemede bütün tabla kızıl kahve). Küçük yarıçaplı gölge 0,78'e sabit: kuytu kiri az, pas ve astar yok;
    # aşınmayı burada çiziyorum (tutamak, arka dayanak ve dudakların arka ucu çıplak çelik, el yağı).
    tray_m = (cov & (pid == P.PID.get('pitch', -9)) & (x > 0.285) & (x < 0.445) & (y > TY + 0.085) & (y < TY + 0.20)
              & (z > TZ - 1.135) & (z < TZ - 0.39) & ~((x < 0.315) & (z > TZ - 0.745) & (z < TZ - 0.655)))
    P.AOS[tray_m] = 0.78
    lipw = tray_m & ~trough & (P.ny > 0.5) & (y > TY + 0.16)
    hand = np.clip(1 - (z - (TZ - 1.12)) / 0.32, 0, 1) * (0.5 + 0.5 * fbm(x * 40 + 2, y * 40, z * 40 + 7, 2))
    bare_t = tray_m & ((lipw & (hand > 0.45)) | ((z < TZ - 1.05) & (hand > 0.55)))
    cls[bare_t] = Kc.BRIGHT
    C = np.where(bare_t[..., None], lin(0x7E8284) * (0.75 + 0.35 * P.hi[..., None]), C)
    P.GL = np.where(bare_t, 0.55 + 0.25 * hand, P.GL)
    # ---- lastikler: yanaklarda toz, sırtta toprak, en altta kalın
    tyre = base & (cls == Kc.RUBBER) & (y < 1.1)
    tl = ss(0.9, 0.05, y) * (0.4 + 0.6 * fbm(x * 9, y * 9 + 1, z * 9, 3))
    C = np.where(tyre[..., None], mix(C, mix(lin(0x6E6556), lin(0x4A4034), ss(0.4, 0.1, y)[..., None]), np.clip(tl * 0.8, 0, 0.8)), C)
    # ---- döner halkanın ve basamakların baklava sacı: tepeler aşınmış parlak çelik, aralarda toz
    walk = cov & (pid == ID_Y) & (P.ny > 0.85) & (P.pat == Kc.P_TREAD)
    worn = walk & (P.hi > 0.55) & (fbm(x * 14, y * 14, z * 14 + 3, 2) > 0.35)
    cls[worn] = Kc.BRIGHT
    C = np.where(worn[..., None], lin(0x7C7F80) * (0.75 + 0.35 * P.hi[..., None]), C)
    C = mix(C, mix(lin(DUST), lin(0x6B6150), ss(0.4, 0.8, fine)[..., None]), np.clip(walk * (1 - P.hi) * 0.6, 0, 0.6))
    # ---- el ve ayak değen yerler: astar ve çelik görünür, el yağı parlaklığı
    for (pc, rad) in WEAR_SRC:
        d_ = np.sqrt((x - pc[0]) ** 2 + (y - pc[1]) ** 2 + (z - pc[2]) ** 2)
        w_ = np.clip(1 - d_ / rad, 0, 1) * (0.55 + 0.45 * P.hi) * cov * PAINTc
        C = mix(C, mix(lin(PRIMER), lin(0x76797A), ss(0.4, 0.85, w_)[..., None]), np.clip(w_ * 1.25, 0, 0.8))
        P.GL = P.GL + 0.22 * w_
    # ---- yükseliş yayı ve pinyonu: dişler çıplak çelik, koyu gres; gres yayın gövdesine sıvanmış, toz tutmuş
    rT = np.sqrt((y - TY) ** 2 + (z - TZ) ** 2)
    onarc = cov & (np.abs(x) < 0.032) & ((y - TY) < -0.05)
    gear = onarc & (cls == Kc.STEEL) & (rT > 0.58) & (rT < 0.71)
    C = np.where(gear[..., None], mix(C, lin(0x1E1C18), 0.35 + 0.3 * fine[..., None]), C)
    smear = onarc & PAINTc & (rT > 0.49) & (rT < 0.605)
    sa_ = ss(0.49, 0.60, rT) * (0.45 + 0.55 * ss(0.3, 0.7, fbm(x * 40, y * 9 + 2, z * 9 + 5, 2)))
    C = np.where(smear[..., None], mix(C, lin(0x24221C), np.clip(sa_ * 0.85, 0, 0.85)[..., None]), C)
    P.GL = np.where(smear, P.GL + 0.35 * sa_, P.GL)
    # ---- dönüş dişlisi ve pinyonu: gres ve tozla macun
    rr = np.sqrt(x * x + z * z)
    ringg = cov & (np.abs(y - 0.445) < 0.035) & (rr > 0.78) & (rr < 0.95) & (cls == Kc.STEEL)
    C = np.where(ringg[..., None], mix(C, mix(lin(0x22201B), lin(DUST), (ss(0.5, 0.8, fine) * 0.6)[..., None]), 0.55), C)
    # ---- namlu ağzı: is yelpazesi (geriye azalır), ağızda yanmış boya; ısınan uçta boya hafif kahveye döner
    mz = TZ + TIP[2]
    yb = TY + BY
    rad_ = np.sqrt(x * x + (y - yb) ** 2)
    fan = cov & (pid == ID_R) & (z > mz - 0.9)
    k_ = np.clip(1 - (mz - z) / 0.9, 0, 1) ** 1.4 * (0.5 + 0.5 * fbm(x * 18, y * 18, z * 4, 3))
    soot = fan * np.maximum(k_, ss(mz - 0.30, mz - 0.22, z) * 0.85)
    C = mix(C, lin(0x1B1916), np.clip(soot * 0.9, 0, 0.9))
    burnt = fan & (z > mz - 0.40) & (rad_ > 0.05)
    C = np.where((burnt & (fine > 0.6))[..., None], mix(C, lin(0x5A4A3C), 0.35), C)
    P.GL = P.GL * (1 - 0.7 * soot)
    heat = cov & (pid == ID_R) & (z > TZ + 2.7) & (z < mz - 0.35)
    C = mix(C, lin(0x4E4632), np.clip(heat * 0.20 * ss(TZ + 2.7, mz - 0.5, z), 0, 0.2))
    # ---- pas akıntıları (menteşeler, kriko kovanları, çamurluk perçinleri, kazıklar): dik yüzlerde aşağı
    vert = cov & (np.abs(P.ny) < 0.55)
    for (pc, wdt, L) in RUST_SRC:
        dy = pc[1] - y
        hx = np.sqrt((x - pc[0]) ** 2 + (z - pc[2]) ** 2)
        st = fbm(x * 30 + pc[0] * 7, y * 3, z * 30 + pc[2] * 7, 2)
        m_ = vert & (dy > -0.01) & (dy < L) & (hx < wdt * (0.7 + 0.8 * st)) & (hx < 0.3)
        a_ = np.clip(1 - dy / L, 0, 1) ** 1.3 * (st > 0.42) * 0.5
        C = np.where(m_[..., None], mix(C, lin(RUST) * (0.8 + 0.4 * P.hi[..., None]), a_), C)
    # ---- tapa alıcısının kadranı: kara yüz, beyaz çizgi ve rakamlar (kitin kadranı beyaz yüzlü)
    for (c0, nrm, r) in FUZE_DIAL:
        dx_, dy_, dz_ = x - c0[0], y - c0[1], z - c0[2]
        off = dx_ * nrm[0] + dy_ * nrm[1] + dz_ * nrm[2]
        rr_ = np.sqrt(np.maximum(dx_ * dx_ + dy_ * dy_ + dz_ * dz_ - off * off, 0))
        m_ = cov & (cls == Kc.DIAL) & (np.abs(off) < 0.008) & (rr_ < r * 1.03)
        lum = C.mean(-1)
        face = m_ & (lum > 0.30)
        ink = m_ & (lum < 0.06)
        C = np.where(face[..., None], lin(0x17181A), C)
        C = np.where(ink[..., None], lin(0xD9D5C8), C)
    P.C = C
