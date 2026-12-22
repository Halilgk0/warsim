# 2 cm Flak 38 (Mauser, 1939; 2-cm-Flugabwehrkanone 38) üçgen zemin platformunda, Sd.Ah. 51 römorku çıkarılmış, ateş
# duruşunda, kalkansız: ayrıntılı model (2026-12-19). Düzen müze ve dönem fotoğraflarından (S/hava/ref/aa20: Belçika 2013,
# Elvas, Arkhangelskoye, Kraków, TM-E 30-451 şekil 55, dönem fotoğrafı; S/hava/cikti/aa20/web) ve S/hava/veri/mevcut_aa20.md'den;
# plan ve tahminler S/hava/cikti/aa20/plan.md.
#   - Zemin platformu (base): T biçimli döküm çerçeve. Ortada dönen tablayı taşıyan çanak, iki yana kollar (uçlarında yuvarlak
#     kaburgalı tablalı vidalı kriko), arkaya uzun kol (kare kriko yuvası, iki U tutamak, zincirli pim, trapez kaburgalı taban,
#     krikonun önünde çapraz kaburgalı döküm pano).
#     Kol köklerinde iç bükey dolgular, çanakta römork kancası kulakları, arka kolun dibinde T kollu dönüş kilidi pimi.
#   - Dönen kısım (yaw): baklava sac tabla, iki yan duvar (alt ön ve alt arka hafifletme delikleri, flanşlı kenarlar, arkada
#     nişangâh kutusunu taşıyan kuyruk), duvarların önünde muylu çevresinde iki büyük halka (alt yarısında iki sıra cıvatalı hilal
#     flanş: içinden solda şarjör girer, sağda kovan çıkar; üst yarıyı saran yatak kolunun iki ucunda gözlü pimler, solda halkalı
#     başlı ve zincirli). Solda (+x): X çubuklu şarjör tutucusu (içinde dik bir şarjör, iki yaylı mandal), çerçeveli künye
#     levhası, duvarın önünde kapaklı kutu, alt deliklerin arasında kilit pimi. Sağda (-x): yükseliş dişli kutusu (muayene kapağı,
#     takometre dinamosu), 8 kaburgalı çanak el çarkı ve katlanır krank, tel örgü kovan sepeti (torba gibi sarkan dip, kubbeli uç,
#     alt taşıma çubukları, içinde kovanlar) ve köşebentten ona eğik dikme, nişancı oturağı (döküm kaide, parlak kayar boru,
#     pres sac çanak, merdiven arkalık ve deri rulo yastık), ayak tetiği ve ayak dayanağı. Arkada: nişangâh kutusu (kapak, künye,
#     muayene kapağı, kadran ve tırtıllı ayar düğmesi), kaide ve davul; kutunun altında dolu döküm yatay dönüş el çarkı (8
#     kaburga, dik siyah topuz), sütunu, dişli kutusu ve dinamosu. Duvarların arasında yükseliş sönümleyicisi (questmasters;
#     Elvas'ta iki alt delikten görünen kalın boru): arkada tablaya oturan yatak ve T kollu kelepçe, önde sağ duvara kelepçe.
#   - Beşik (pitch): içi boş iki muylu halkası, beşik levhaları, kovan (üst gövde borusu, alt gövde, şarjör yuvası, kovan atma
#     oluğu, arka kapak, kurma kolu), namlu ceketi, solda 20'lik şarjör.
#   - Geri tepen kısım (recoil): namlu ve alev gizleyici. Oyunda geri tepme yok (recoilLen 0); gerçekte 53 mm kısa geri tepme.
#   - Nişangâh kolu (lp0): davulun ekseninde beşikle aynı açıyla döner (paralel); ucunda Flakvisier 38 başlığı (yuvarlak
#     pencere, göz merceği ve lastik göz kapağı, motor silindiri, düğmeler, kadran, kablo).
#     Teleskop nişangâh çubuğu yok: alt ucu dönen kısımda, üst ucu nişangâh kolunda; ikisi ayrı eksenlerde döndüğü için oyunun
#     bağlantıları (dönen kısım–beşik) onu taşıyamaz (uç hatası 90°'de 1,6 m). Yalnız iki ucundaki bağlantı parçaları var.
#   - Yerde (base): iki siyah şarjör sandığı (her biri iki şarjörlük; biri açık, yanlarında "25 kg" yazısı), iki şarjör, açık
#     yedek namlu sandığı (iki namlu), boş kovanlar; 4,2 m'lik çukurun içinde, namlunun -20°'deki ucunun dışında.
# Ölçüler: büyük halkanın dış çapı 0,55 m (fotoğraf ölçeği: Elvas yan görünüşte Waffenlänge 2,2525 m, kask boyları); muylu
# ekseni yerden 0,885 m (belgelenen ateş yüksekliği 760 mm bu ölçekle çelişir, plan.md), dönüş ekseninin 0,40 m önünde; namlu
# ekseni muylunun 7 cm üstünde, namlu ağzı muylunun 1,53 m önünde. Platform genişliği 1,81 m (belgelenen 1.810 mm).
# Yüzeyler (MODELCI "Surfaces"): boyalı her şey PAINT (somun ve cıvatalar da: aşağıdaki sarmalayıcılar), şarjörler ve sandıklar
# siyah boya (BLACK), mekanizma, dişli yüzleri, zincir, tel örgü, alev gizleyici STEEL, kriko vidaları ve pimler BRIGHT,
# kovanlar BRASS, göz kapağı lastik, oturak minderi deri, pencere cam.
import random
from toplar_kit import *

BOYA = 0x4A4F51        # RAL 7021 Dunkelgrau (A.H.M. 1940 Nr. 864, 31.7.1940'tan; oyunun Alman topları: structures.ts GUN_PAINT 'ger')
PRIMER = 0x5C3A2E      # RAL 8012 kırmızı-kahve astar
# Sahada kullanılmış ama bakımlı. Bu topun bütün gövdesi koşucunun yer tozu bandında (1,1 m'nin altında): WEAR 1,0 ve açık toz
# önizlemede RAL 7021'i açık bej-griye çeviriyordu (aynı boyalı aa88 koyu gri okunuyor). Toz biraz azaltıldı ve koyulaştırıldı.
WEAR = 0.8
DUST = 0x857D6D        # Orta Avrupa lös toprağının gri-kahve tozu (koyu tonu)
MUD = 0x55493A         # balçık
PITCH = (0.0, 0.885, 0.40)
TIP = (0.0, 0.07, 1.53)
ELEV = (-20.0, 90.0)   # de.wiki, TM-E 30-451, Panzermuseum Munster (MIS 1943: -12)
BEVEL = 0.006
SOOT = 0.35
LOD_TRIS = (17000, 3000)
D = 0x2E3133           # koyu çelik (mekanizma)
MAG = 0x232527         # siyah boyalı şarjör ve sandık
WIRE = 0x6E706C        # galvanizli tel örgü
TY, TZ = PITCH[1], PITCH[2]
TT = 0.235             # dönen tablanın üstü
BY = 0.07              # namlu ekseninin muyluya göre yüksekliği
PX, PY, PZ = 0.0, 1.165, -0.70     # nişangâh kolunun ekseni (davul)
WX0, WX1 = 0.115, 0.14             # yan duvarların iç ve dış yüzü (|x|)
FR = 0.62                          # platform çanağının dış yarıçapı
rnd = random.Random(2038)

# Boyalı yapıdaki somun ve cıvatalar topla birlikte boyalıdır (kitin varsayılanı çelik).
_kit_hexnut, _kit_bolt_ring, _kit_bolt_line = hexnut, bolt_ring, bolt_line


def hexnut(g, c, normal, s, h=None, col=None, cls=PAINT, washer=True, lvl=2):
    _kit_hexnut(g, c, normal, s, h=h, col=col, cls=cls, washer=washer, lvl=lvl)


def bolt_ring(g, c, axis, R, n, s, col=None, cls=PAINT, a0=0.0, lvl=2, washer=False):
    _kit_bolt_ring(g, c, axis, R, n, s, col=col, cls=cls, a0=a0, lvl=lvl, washer=washer)


def bolt_line(g, p0, p1, n, normal, s, col=None, cls=PAINT, lvl=2):
    _kit_bolt_line(g, p0, p1, n, normal, s, col=col, cls=cls, lvl=lvl)


class Split:
    """Kitin parçasını keskin kenarlarından (iki yüzün normalleri arası açı > deg) kopuk parçalar olarak ekler: ince kapalı
    levhada (duvar, kol, tabla, kapak) orta ve uzak görünüşün seyreltmesi iki yüzü birleştirip birini atmasın (aa57 dersi)."""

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
    """Kitin parçasını verilen yönlere bakan düz yüzleri silinmiş olarak ekler (başka bir parçanın içinde ya da yerde kalan gizli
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
    """Künye levhası düzey 1'de (lvl=0: uzak görünüşte de), perçinleri düzey 2'de (düzey 2 levha orta görünüşte silinince altında
    kara iz kalıyordu). Levhanın arka yüzü silinir: 3 mm'lik kapalı levha seyreltmede tek düzleme inince kara arka yüzü kalıyordu."""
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
                    rivet(g, (sx * (w / 2 - 0.007), sy * (h / 2 - 0.007), 0.003), (0, 0, 1), 0.003, 0xA8AAA6, BRIGHT, lvl=2)


def lerp(a, b, t):
    return a + (b - a) * t


def _inside(poly, z, y):
    """(z, y) noktası çokgenin içinde mi (çift-tek kuralı)."""
    c = False
    m = len(poly)
    for i in range(m):
        z1, y1 = poly[i]
        z2, y2 = poly[(i + 1) % m]
        if (y1 > y) != (y2 > y) and z < z1 + (y - y1) * (z2 - z1) / (y2 - y1):
            c = not c
    return c


def _quads(g, quads, col, cls, lvl):
    """Dörtgenler, her biri verilen dış yöne bakacak biçimde (açık kabuk: yönü kendiliğinden bulunamaz)."""
    bm = bmesh.new()
    for ps, out in quads:
        f = bm.faces.new([bm.verts.new(p) for p in ps])
        f.normal_update()
        if f.normal.dot(Vector(out)) < 0:
            f.normal_flip()
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    g.put(bm, col, cls, None, lvl=lvl)


def edge_band(g, pts, xa, xb, t, lvl=1, col=None, cls=PAINT, bead=False, poly=None, px=None):
    """Levha kenarının flanşı: (z, y) çizgisi boyunca x'te xa..xb, kalınlığı t. Her düz kenar ayrı parça (uçları t/2 uzar);
    bead: kapalı yumuşak halka (delik kenarı) tek süpürmede, eşkenar dörtgen kesitle (aa57).
    poly (levhanın (z, y) dış çizgisi) ve px (levhanın iki yüzünün x'i) verilirse kenarı saran açık "∩" kabuk: üst, iki dış yan,
    levhanın iki yanında alt şeritler ve serbest uçlarda kapak; levhanın içinde kalan yüz yok (orta ve uzak görünüşte kapalı ince
    flanş tek düzleme inip levhanın içindeki kara yüzünü gösteriyordu)."""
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
    if poly is None:
        for r in runs:
            d = (r[-1] - r[0]).normalized()
            sweep(g, [r[0] - d * (t / 2), r[-1] + d * (t / 2)], prof, col, cls, caps=True, lvl=lvl, up=(1, 0, 0))
        return
    lo, hi = min(xa, xb), max(xa, xb)
    plo, phi = min(px), max(px)
    h = t / 2
    X = Vector((1.0, 0.0, 0.0))
    for i, r in enumerate(runs):
        d = (r[-1] - r[0]).normalized()
        o = Vector((0.0, -d.z, d.y))
        mid = (r[0] + r[-1]) / 2 + o * 0.004
        if _inside(poly, mid.z, mid.y):
            o = -o
        A, B = r[0] - d * h, r[-1] + d * h

        def V(base, x, off):
            return (x, base.y + o.y * off, base.z + o.z * off)

        q = [([V(A, lo, h), V(B, lo, h), V(B, hi, h), V(A, hi, h)], o),
             ([V(A, lo, -h), V(B, lo, -h), V(B, lo, h), V(A, lo, h)], -X),
             ([V(A, hi, -h), V(B, hi, -h), V(B, hi, h), V(A, hi, h)], X),
             ([V(A, lo, -h), V(B, lo, -h), V(B, plo, -h), V(A, plo, -h)], -o),
             ([V(A, phi, -h), V(B, phi, -h), V(B, hi, -h), V(A, hi, -h)], -o)]
        _quads(g, q, col, cls, lvl)
        # Serbest uçta kapak (ayrı ada): iki bacak ve levhanın kenarının üstünde köprü
        for (E, out, end) in ((A, -d, i == 0), (B, d, i == len(runs) - 1)):
            if end:
                _quads(g, [([V(E, lo, -h), V(E, plo, -h), V(E, plo, 0.0), V(E, lo, 0.0)], out),
                           ([V(E, lo, 0.0), V(E, plo, 0.0), V(E, plo, h), V(E, lo, h)], out),
                           ([V(E, phi, -h), V(E, hi, -h), V(E, hi, 0.0), V(E, phi, 0.0)], out),
                           ([V(E, phi, 0.0), V(E, hi, 0.0), V(E, hi, h), V(E, phi, h)], out),
                           ([V(E, plo, 0.0), V(E, phi, 0.0), V(E, phi, h), V(E, plo, h)], out)], col, cls, lvl)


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


def open_box(g, x0, x1, y0, y1, z0, z1, t, col=None, cls=PAINT, pat=None, lvl=None):
    """Üstü açık ince duvarlı kutu: dış kabuk + kenar bir ada, iç astar ayrı ada (aa76)."""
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


def fillet_poly(poly, r, n=3):
    """Çokgenin köşelerini r ile yuvarlar (ikinci dereceden eğri)."""
    out = []
    m = len(poly)
    for i in range(m):
        p0 = Vector((poly[i - 1][0], poly[i - 1][1], 0.0))
        p1 = Vector((poly[i][0], poly[i][1], 0.0))
        p2 = Vector((poly[(i + 1) % m][0], poly[(i + 1) % m][1], 0.0))
        a, b = p0 - p1, p2 - p1
        d = min(r, a.length * 0.45, b.length * 0.45)
        A, B = p1 + a.normalized() * d, p1 + b.normalized() * d
        for k in range(n + 1):
            t = k / n
            q = A * ((1 - t) ** 2) + p1 * (2 * (1 - t) * t) + B * (t * t)
            out.append((q.x, q.y))
    return out


def phi_pt(R, phi, cz=None, cy=None):
    """Muylu (ya da verilen merkez) çevresinde φ açılı nokta (z, y): 0 arka, 90 üst, 180 ön, 270 alt."""
    cz = TZ if cz is None else cz
    cy = TY if cy is None else cy
    a = math.radians(phi)
    return (cz - R * math.cos(a), cy + R * math.sin(a))


def arcT(R, a0, a1, n, cz=None, cy=None):
    return [phi_pt(R, a0 + (a1 - a0) * k / n, cz, cy) for k in range(n + 1)]


def cradle_at(dy, dz, th):
    """Beşik noktası (muyluya göre dy, dz) th derece yükselişte: dünya (y, z)."""
    a = math.radians(th)
    return TY + dy * math.cos(a) + dz * math.sin(a), TZ - dy * math.sin(a) + dz * math.cos(a)


def knob(g, c, axis, r, h, col=BLACK_C, cls=BLACK, lvl=None):
    """Tırtıllı düğme: c tabanın ortası, axis dışa."""
    with g.at(Tr(*c) @ frame(axis)):
        cyl(g, (0, 0, h * 0.5), r, h, 'z', col, cls, n=14, pat=P_KNURL, lvl=lvl, bev=r * 0.1)
        cyl(g, (0, 0, h + 0.002), r * 0.55, 0.004, 'z', col, cls, n=10, lvl=lvl)


def wedge(g, p0, p1, w, b0, t0, b1, t1, col=None, cls=PAINT, lvl=None, drop=False):
    """Döküm kaburga: (x, z) düzleminde p0'dan p1'e, eni w; p0 ucunda y b0..t0, p1 ucunda b1..t1. drop: gövdeye gömülü alt yüz
    silinir (kaburga uzak görünüşte kalırsa altındaki kara iz açığa çıkmasın, orta görünüşte kapalı ince kaburga çökmesin)."""
    d = Vector((p1[0] - p0[0], 0.0, p1[1] - p0[1])).normalized()
    n = Vector((-d.z, 0.0, d.x)) * (w / 2)
    P = []
    for (p, b, t) in ((p0, b0, t0), (p1, b1, t1)):
        q = Vector((p[0], 0.0, p[1]))
        P += [(q - n) + Vector((0, b, 0)), (q + n) + Vector((0, b, 0)), (q + n) + Vector((0, t, 0)), (q - n) + Vector((0, t, 0))]
    if drop:
        nb = (P[1] - P[0]).cross(P[4] - P[0]).normalized()
        g = Drop(g, nb if nb.y < 0 else -nb)
    hexa(g, [tuple(v) for v in P], col, cls, lvl=lvl)


_TRI = []


def counted(g, fn, *a):
    """Alt kurulumun üçgen sayısını not eder (bütçe dökümü)."""
    t0 = g.tris()
    fn(g, *a)
    _TRI.append((fn.__name__ + ('' if not a else str(a[0])), g.tris() - t0))


def build(g):
    with g.part('base'):
        counted(g, platform)
        counted(g, ground)
    with g.part('yaw'):
        counted(g, turntable)
        for s in (1, -1):
            counted(g, wall, s)
            counted(g, ring_band, s)
        counted(g, left_side)
        counted(g, elev_gear)
        counted(g, elev_wheel)
        counted(g, basket)
        counted(g, basket_strut)
        counted(g, damper)
        counted(g, sight_bracket)
        counted(g, traverse_gear)
        counted(g, layer_seat)
        counted(g, pedals)
    counted(g, cradle)
    counted(g, sight_arm)
    print('DOKUM ' + ' '.join(f'{n}={t}' for n, t in sorted(_TRI, key=lambda x: -x[1])))


# ================================================================ şarjör, kovan
def mag20(g, M, lvl=None, ribs=True, rib_lvl=1):
    """20 fişeklik yassı şarjör (siyah boyalı, oluklu): yerel x besleme ucundan dışa (0..0.32), z en (±0.115), y kalınlık.
    Gövdeye değen gizli yüzler (dip levhasının içi, kaburgaların ve kulağın altı) silinir: ince kapalı parçalar orta görünüşte
    çöküp kara yüzlerini gösteriyordu. rib_lvl: toptakinde 0 (uzak görünüşte kaburgaların kara izi kalmasın)."""
    with g.at(M):
        box(g, (0.17, 0, 0), (0.30, 0.058, 0.23), MAG, BLACK, bev=0.006, lvl=lvl)
        box(g, (0.011, 0, 0.0), (0.022, 0.046, 0.21), MAG, BLACK, bev=0.003, lvl=lvl)
        box(Drop(g, (-1, 0, 0)), (0.316, 0, 0), (0.012, 0.064, 0.236), MAG, BLACK, bev=0.003, lvl=lvl)
        if ribs:
            with g.lvl(max(rib_lvl, lvl or 0)):
                for sy in (-1, 1):
                    for k in range(5):
                        box(Drop(g, (0, -sy, 0)), (0.17, sy * 0.0305, -0.08 + 0.04 * k), (0.26, 0.004, 0.009), MAG, BLACK)
            with g.lvl(1):
                # dipteki kurma kulağı
                box(Drop(g, (-1, 0, 0)), (0.325, 0, 0), (0.012, 0.02, 0.06), MAG, BLACK, bev=0.002)


CASE_L = 0.138
CASE_PROF = [(0.0, 0.0), (0.0145, 0.0), (0.0145, 0.004), (0.0128, 0.006), (0.0135, 0.010), (0.0135, 0.098), (0.0108, 0.112),
             (0.0105, 0.138), (0.009, 0.138), (0.009, 0.128), (0.0, 0.128)]


def case20(g, M, lvl=2):
    """Boş 20x138B kovanı (pirinç): yerel z boyunca, dip z=0'da."""
    with g.at(M):
        lathe(g, (0, 0, -CASE_L / 2), 'z', CASE_PROF, BRASS_C, BRASS, n=6, lvl=lvl)


def case_between(g, p0, p1, lvl=2):
    lathe_seg(g, p0, p1, [(r, t / CASE_L) for r, t in CASE_PROF], BRASS_C, BRASS, n=8, lvl=lvl)


# ================================================================ zemin platformu
def platform(g):
    # Döküm çanak: dudak ve dış etek (iç ve alt yüz yok: tablanın altında, yerde)
    lathe_arcs(g, (0, 0, 0), 'y', [(0.50, 0.200), (0.585, 0.200), (0.600, 0.205), (0.611, 0.197), (0.619, 0.172), (0.621, 0.090),
                                   (0.616, 0.066), (0.604, 0.060)], n=64, k=8)
    bolt_ring(g, (0, 0.200, 0), 'y', 0.568, 24, 0.016, a0=0.13)
    for k in range(6):
        a = 2 * math.pi * k / 6 + 0.4
        g.oil.append(((0.56 * math.sin(a), 0.21, 0.56 * math.cos(a)), 0.05))
    for s in (1, -1):
        side_arm(g, s)
    rear_arm(g)
    # Kol köklerinde iç bükey dolgular
    for s in (1, -1):
        for l in (1, -1):
            fillet_wedge(g, (s, 0), (0, l), 0.062)
        fillet_wedge(g, (0, -1), (s, 0), 0.070)
    # Römork kancası kulakları (çanağın arka yanlarında): taban levhası düzey 0 ve çanağa gömülü yüzü silinmiş (uzak görünüşte
    # çanakta kara izi kalmasın), yanaklar ve pim düzey 1
    for s in (1, -1):
        a = math.radians(50)
        d = (s * math.sin(a), 0.0, -math.cos(a))
        c = (d[0] * 0.618, 0.13, d[2] * 0.618)
        with g.at(basis(c, d, (0, 1, 0))):
            box(Drop(g, (0, 0, -1)), (0, 0, 0.012), (0.09, 0.07, 0.024), bev=0.005)
            with g.lvl(1):
                for sx in (-1, 1):
                    box(g, (sx * 0.024, 0.0, 0.045), (0.012, 0.05, 0.05), bev=0.004)
                cyl(g, (0, -0.004, 0.052), 0.008, 0.07, 'x', BRIGHT_C, BRIGHT, n=8)


def fillet_wedge(g, a, l, h, y0=0.075, y1=0.18):
    """Kol kökünde iç bükey dolgu: a kolun yönü (x, z), l dolgunun yanı, h kolun yan yüzünden içerideki başlangıç çizgisi."""
    a, l = Vector(a), Vector(l)
    R = FR - 0.006
    C = a * math.sqrt(R * R - h * h) + l * h
    S = C + a * 0.10
    b0 = math.asin(h / R)
    b1 = b0 + 0.30
    F = (a * math.cos(b1) + l * math.sin(b1)) * R
    pts = []
    for k in range(7):
        t = k / 6
        q = S * ((1 - t) ** 2) + C * (2 * (1 - t) * t) + F * (t * t)
        pts.append((q.x, q.y))
    for k in range(1, 5):
        b = b1 + (b0 - b1) * k / 4
        q = (a * math.cos(b) + l * math.sin(b)) * (R - 0.004)
        pts.append((q.x, q.y))
    prism(Drop(g, (0, -1, 0)), pts, y0, y1, 'xz')


def jack20(g, x, z, kind):
    """Tesviye krikosu: yerde tabla (yuvarlak: yan kollar; trapez: arka kol), boyun, kutunun üstünde vida ve tırtıllı topuz."""
    if kind == 'round':
        lathe_arcs(g, (x, 0, z), 'y', [(0.0, 0.052), (0.040, 0.052), (0.046, 0.038), (0.094, 0.024), (0.108, 0.014), (0.112, 0.004),
                                       (0.108, 0.0)], n=32, k=4)
        # Kaburgalar düzey 0, tablaya gömülü alt yüzleri silinmiş (uzak görünüşte tablada kara izleri kalmasın)
        for k in range(6):
            a = 2 * math.pi * k / 6 + 0.3
            ca, sa = math.cos(a), math.sin(a)
            wedge(g, (x + ca * 0.03, z + sa * 0.03), (x + ca * 0.10, z + sa * 0.10), 0.010, 0.045, 0.078, 0.012, 0.027, drop=True)
        cyl(g, (x, 0.066, z), 0.034, 0.03, 'y', n=16)
    else:
        prism(Split(g), [(-0.07, -0.90), (0.07, -0.90), (0.125, -1.16), (-0.125, -1.16)], 0.0, 0.028, 'xz', bev=0.006)
        wedge(g, (0.0, -0.93), (0.0, -1.15), 0.022, 0.026, 0.075, 0.026, 0.034, drop=True)
        for sx in (-1, 1):
            wedge(g, (sx * 0.075, -0.91), (sx * 0.117, -1.15), 0.010, 0.026, 0.045, 0.026, 0.032, drop=True)
        cyl(g, (x, 0.054, z), 0.038, 0.054, 'y', n=16)
    # Vida, somun ve topuz (kutunun üstünde; somun düzey 0, oturduğu yüzü silinmiş)
    _kit_hexnut(Drop(g, (0, -1, 0)), (x, 0.215, z), (0, 1, 0), 0.036, col=None, cls=PAINT, washer=False, lvl=0)
    cyl(g, (x, 0.250, z), 0.0125, 0.05, 'y', BRIGHT_C, BRIGHT, n=12, pat=P_THREAD)
    lathe(g, (x, 0.0, z), 'y', [(0.0, 0.268), (0.019, 0.268), (0.024, 0.273), (0.024, 0.281), (0.021, 0.284), (0.024, 0.287),
                                (0.024, 0.295), (0.021, 0.298), (0.024, 0.301), (0.022, 0.308), (0.012, 0.313), (0.0, 0.314)], D, STEEL, n=16)
    g.oil.append(((x, 0.24, z), 0.05))


def side_arm(g, s):
    x0, x1 = s * 0.50, s * 0.73
    hexa(Drop(g, (-s, 0, 0), (s, 0, 0), (0, -1, 0)), [(x0, 0.070, -0.075), (x0, 0.070, 0.075), (x0, 0.190, 0.075), (x0, 0.190, -0.075),
                                                     (x1, 0.085, -0.065), (x1, 0.085, 0.065), (x1, 0.180, 0.065), (x1, 0.180, -0.065)])
    box(Drop(g, (0, -1, 0)), (s * 0.80, 0.1475, 0.0), (0.16, 0.135, 0.15), bev=0.012)
    jack20(g, s * 0.80, 0.0, 'round')
    with g.lvl(1):
        xa, xb = s * 0.585, s * 0.675
        tube_segs(g, [(xa, 0.15, -0.068), (xa, 0.15, -0.112), (xb, 0.15, -0.112), (xb, 0.15, -0.066)], 0.008, cls=PAINT)
    # Üstte döküm kaburga (kolun eğimini izler; düzey 0, gömülü alt yüzü silinmiş)
    wedge(g, (s * 0.60, 0.0), (s * 0.725, 0.0), 0.02, 0.183, 0.195, 0.177, 0.188, drop=True)
    bolt_line(g, (s * 0.745, 0.215, -0.05), (s * 0.745, 0.215, 0.05), 2, (0, 1, 0), 0.016)


def rear_arm(g):
    hexa(Drop(g, (0, 0, 1), (0, 0, -1), (0, -1, 0)), [(-0.08, 0.070, -0.45), (0.08, 0.070, -0.45), (0.08, 0.195, -0.45), (-0.08, 0.195, -0.45),
                                                      (-0.07, 0.090, -0.92), (0.07, 0.090, -0.92), (0.07, 0.180, -0.92), (-0.07, 0.180, -0.92)])
    box(Drop(g, (0, -1, 0)), (0.0, 0.1475, -0.97), (0.13, 0.135, 0.13), bev=0.01)
    jack20(g, 0.0, -0.97, 'trap')

    def top(z):
        return 0.195 - 0.015 * (-0.45 - z) / 0.47

    with g.lvl(1):
        for s in (1, -1):
            tube_segs(g, [(s * 0.064, 0.165, -0.925), (s * 0.125, 0.165, -0.925), (s * 0.125, 0.165, -1.015), (s * 0.064, 0.165, -1.015)],
                      0.009, cls=PAINT)
    # Krikonun önünde dökümün çapraz kaburgalı dikdörtgen panosu (Belçika be_base, Arkhangelskoye r06_arm). Düzey 0, kolun içine
    # gömülü alt yüzleri silinmiş: uzak görünüşte kolun üstünde kara izleri kalıyordu.
    za, zb, hx = -0.748, -0.882, 0.052
    for (p0, p1) in (((-hx, za), (hx, za)), ((-hx, zb), (hx, zb)), ((-hx, za), (-hx, zb)), ((hx, za), (hx, zb)),
                     ((-hx + 0.006, za - 0.006), (hx - 0.006, zb + 0.006)), ((hx - 0.006, za - 0.006), (-hx + 0.006, zb + 0.006))):
        w = 0.010 if p0[1] == p1[1] or p0[0] == p1[0] else 0.007
        wedge(g, p0, p1, w, top(p0[1]) - 0.003, top(p0[1]) + 0.006, top(p1[1]) - 0.003, top(p1[1]) + 0.006, drop=True)
    # Dönüş kilidi: yuva (düzey 0, alt yüzü kolun içinde), tablaya doğru pim, T kol
    box(Drop(g, (0, -1, 0)), (0.0, 0.2105, -0.64), (0.07, 0.049, 0.08), bev=0.006)
    with g.lvl(1):
        cyl(g, (0.0, 0.218, -0.585), 0.011, 0.03, 'z', BRIGHT_C, BRIGHT, n=10)
        cylp(g, (0.0, 0.218, -0.68), (0.0, 0.218, -0.715), 0.007, D, STEEL, n=8)
        cylp(g, (-0.045, 0.218, -0.718), (0.045, 0.218, -0.718), 0.008, D, STEEL, n=8)
    pin_chain(g, (0.065, 0.19, -0.97), (1, 0, 0), L=0.07, r=0.007, chain=0.10)
    g.oil.append(((0.0, 0.22, -0.585), 0.04))


# ================================================================ yerdekiler
def ground(g):
    chest(g, (1.62, -1.12), math.radians(28), False)
    chest(g, (2.05, -0.40), math.radians(-72), True)
    mag20(g, Tr(1.86, 0.032, -0.72) @ Ry(math.radians(-25)), lvl=1)
    mag20(g, Tr(2.30, 0.032, -1.05) @ Ry(math.radians(64)), lvl=1)
    barrel_case(g, (-1.48, -1.55), math.radians(-44))
    for (x, z, a) in ((-1.05, 0.62, 0.4), (-1.18, 0.78, 2.1), (-0.98, 0.95, 4.0), (-1.30, 0.55, 5.2), (-1.12, 1.10, 1.3), (1.15, 1.30, 3.3)):
        case20(g, Tr(x, 0.0145, z) @ Ry(a))


def chest(g, c, ry, open_):
    """Şarjör sandığı (siyah boyalı sac; questmasters: her sandıkta iki 20'lik şarjör, yanında "25 kg" yazısı): uzun kenar yerel x,
    kapak menteşesi -z kenarında."""
    L, W, H = 0.40, 0.17, 0.26
    with g.at(Tr(c[0], 0, c[1]) @ Ry(ry)):
        if open_:
            open_box(g, -L / 2, L / 2, 0.0, H, -W / 2, W / 2, 0.004, MAG, BLACK)
            with g.at(Tr(0, H, -W / 2) @ Rx(math.radians(-112))):
                box(Split(g), (0, 0.006, W / 2), (L + 0.012, 0.012, W + 0.01), MAG, BLACK, bev=0.003)
                with g.lvl(1):
                    box(g, (0, 0.018, W - 0.01), (0.05, 0.02, 0.012), MAG, BLACK)
            for k in range(2):
                mag20(g, Tr(-0.166, 0.123, -0.037 + 0.074 * k) @ Rx(math.pi / 2), lvl=1)
        else:
            # Gövdenin üstü ve kapağın altı birbirine değer (gizli: silinir)
            box(Drop(g, (0, -1, 0), (0, 1, 0)), (0, H / 2, 0), (L, H, W), MAG, BLACK, bev=0.008)
            box(Drop(g, (0, -1, 0)), (0, H + 0.006, 0), (L + 0.012, 0.012, W + 0.012), MAG, BLACK, bev=0.003)
            with g.lvl(1):
                box(g, (0, H - 0.01, W / 2 + 0.007), (0.05, 0.03, 0.012), MAG, BLACK)
        stencil(g, (0.02, H * 0.42, W / 2 + 0.0005), (0, 0, 1), (0, 1, 0), 0.14, 0.05, rows=2)
        for sx in (-1, 1):
            # Tutamak levhası düzey 0 (gövdeye değen yüzü silinmiş), tutamak düzey 1
            box(Drop(g, (-sx, 0, 0)), (sx * (L / 2 + 0.003), H * 0.72, 0.0), (0.006, 0.03, 0.12), MAG, BLACK)
        with g.lvl(1):
            hinge(g, (0, H, -W / 2 - 0.004), 'x', 0.006, L - 0.06, knuckles=3, col=MAG, cls=BLACK)
            for sx in (-1, 1):
                tube_segs(g, [(sx * L / 2, H * 0.72, -0.05), (sx * (L / 2 + 0.03), H * 0.70, -0.04), (sx * (L / 2 + 0.03), H * 0.70, 0.04),
                              (sx * L / 2, H * 0.72, 0.05)], 0.006, MAG, BLACK, n=6)


def spare_barrel(g, p):
    """Yedek namlu: arkada ceket kısmı ve tutamak, namlu, alev gizleyici; +x yönünde yatar."""
    x, y, z = p
    cyl(g, (x + 0.05, y, z), 0.040, 0.10, 'x', n=14, bev=0.004)
    cylp(g, (x + 0.10, y, z), (x + 1.30, y, z), 0.0225, r2=0.0205, n=12)
    cyl(g, (x + 1.37, y, z), 0.026, 0.14, 'x', D, STEEL, n=12, bev=0.003)
    with g.lvl(1):
        cyl(g, (x + 0.11, y, z), 0.044, 0.02, 'x', n=14)
        tube_segs(g, [(x + 0.03, y + 0.035, z), (x + 0.03, y + 0.06, z), (x + 0.09, y + 0.06, z), (x + 0.09, y + 0.035, z)], 0.006, cls=PAINT)


def barrel_case(g, c, ry):
    """Açık yedek namlu sandığı: kapağı çıkarılıp yanına konmuş, içinde iki namlu beşiklerde."""
    L, W, H = 1.56, 0.21, 0.12
    with g.at(Tr(c[0], 0, c[1]) @ Ry(ry)):
        open_box(g, -L / 2, L / 2, 0.0, H, -W / 2, W / 2, 0.004, MAG, BLACK)
        # Yerdeki kapak, üstünde iki kuşak; sandığın içinde namlu beşikleri (yere, kapağa ya da sandığın tabanına değen yüzleri
        # gizli: silinir; düzey 0, uzak görünüşte kara izleri kalmasın)
        with g.at(Tr(0.04, 0.0, W + 0.04) @ Ry(0.05)):
            box(Split(Drop(g, (0, -1, 0))), (0, 0.008, 0), (L + 0.01, 0.016, W + 0.01), MAG, BLACK, bev=0.003)
            for xx in (-0.5, 0.5):
                box(Drop(g, (0, -1, 0)), (xx, 0.019, 0.0), (0.04, 0.006, W - 0.02), MAG, BLACK)
        for xx in (-0.45, 0.20, 0.50):
            box(Drop(g, (0, -1, 0)), (xx, 0.022, 0.0), (0.03, 0.036, W - 0.01), D, STEEL)
        with g.lvl(1):
            for sx in (-1, 1):
                tube_segs(g, [(sx * L / 2, 0.08, -0.045), (sx * (L / 2 + 0.03), 0.076, -0.04), (sx * (L / 2 + 0.03), 0.076, 0.04),
                              (sx * L / 2, 0.08, 0.045)], 0.006, MAG, BLACK, n=6)
        for zz in (-0.05, 0.05):
            spare_barrel(g, (-0.74, 0.0625, zz))


# ================================================================ dönen kısım
def turntable(g):
    plate(Drop(g, (0, -1, 0)), circle(0, 0, 0.53, 48), [], TT - 0.006, TT, 'xz', pat=P_TREAD)
    lathe_arcs(g, (0, 0, 0), 'y', [(0.528, 0.205), (0.553, 0.205), (0.555, 0.208), (0.555, 0.233), (0.549, 0.239), (0.534, 0.239),
                                   (0.528, 0.236)], n=64, k=8, closed=True)
    bolt_ring(g, (0, 0.239, 0), 'y', 0.5415, 32, 0.013)


S_CURVE = [(0.52, TT), (0.528, 0.262), (0.531, 0.30), (0.529, 0.35), (0.535, 0.41), (0.548, 0.48), (0.560, 0.55), (0.569, 0.62)]
WALL = ([(-0.42, TT)] + S_CURVE + arcT(0.25, 228, 190, 5) + arcT(0.165, 190, 350, 20) + arcT(0.25, 350, 357.25, 2) +
        [(-0.405, 0.873), (-0.425, 0.853), (-0.425, 0.83), (-0.715, 0.83), (-0.73, 0.815), (-0.73, 0.79), (-0.43, 0.56), (-0.42, 0.545)])
# Hafifletme delikleri: alt ön ve alt arka (Elvas, Arkhangelskoye; ikisinden de sönümleyici boru görünür). İlk geçişteki üst arka
# delik yoktu: Elvas'ta (el_xbox, el_top) şarjör tutucusunun arkası düz duvar, orada duvarın arka kenarının ardı görünüyordu.
HOLES = [fillet_poly([(0.18, 0.325), (0.47, 0.325), (0.45, 0.535), (0.225, 0.535)], 0.045),
         fillet_poly([(-0.25, 0.31), (0.0, 0.31), (0.0, 0.47), (-0.03, 0.50), (-0.25, 0.50)], 0.04)]


def wall(g, s):
    """Yan duvar: muylunun altında hilal flanşı da içeren tek levha (halkanın üst yarısı boş), flanşlı kenarlar, ayakta köşebent."""
    plate(Split(g), WALL, HOLES, s * WX0, s * WX1, 'zy')
    # Kenar flanşları düzey 0'da ve açık kabuk: uzak görünüşte de kalır, altındaki levha kenarı (kara) açığa çıkmaz
    xa, xb, px = s * 0.106, s * 0.149, (s * WX0, s * WX1)
    edge_band(g, S_CURVE + [(0.567, 0.699)], xa, xb, 0.012, lvl=0, poly=WALL, px=px)
    edge_band(g, [(0.13, 0.873), (-0.405, 0.873)], xa, xb, 0.012, lvl=0, poly=WALL, px=px)
    edge_band(g, [(-0.73, 0.80), (-0.43, 0.56), (-0.42, 0.545), (-0.42, TT + 0.006)], xa, xb, 0.012, lvl=0, poly=WALL, px=px)
    with g.lvl(1):
        for h in HOLES:
            edge_band(g, h + [h[0]], s * 0.109, s * 0.146, 0.009, bead=True)
    # Ayakta köşebent (dışta) ve cıvataları: duvara ve tablaya değen yüzleri gizli (silinir; 5 mm'lik kanat seyreltmede çökmesin)
    prof = [(0, 0), (0.035, 0), (0.035, 0.005), (0.005, 0.005), (0.005, 0.035), (0, 0.035)]
    sweep(Drop(g, (-s, 0, 0), (0, -1, 0)), [(s * WX1, TT, -0.40), (s * WX1, TT, 0.50)], [(s * u, v) for u, v in prof], up=(0, 1, 0))
    for k in range(8):
        z = -0.36 + 0.12 * k
        hexnut(g, (s * (WX1 + 0.022), TT + 0.005, z), (0, 1, 0), 0.014, washer=False)
        if z + 0.06 < 0.48:
            hexnut(g, (s * (WX1 + 0.005), TT + 0.022, z + 0.06), (s, 0, 0), 0.014, washer=False)


def ring_band(g, s):
    """Muylu çevresinde büyük halka, hilal flanşın iç dudağı ve iki sıra cıvata."""
    prof = [(0.229, 0.115), (0.272, 0.115), (0.275, 0.118), (0.275, 0.162), (0.272, 0.165), (0.229, 0.165), (0.226, 0.162), (0.226, 0.118)]
    lathe_arcs(g, (0, TY, TZ), 'x', [(r, s * t) for r, t in prof], n=64, k=8, closed=True)
    lip = [(0.165, 0.118), (0.178, 0.118), (0.178, 0.150), (0.172, 0.162), (0.165, 0.162)]
    lathe(g, (0, TY, TZ), 'x', [(r, s * t) for r, t in lip], closed=True, n=20, a0=math.radians(190), a1=math.radians(350))
    for R, n in ((0.192, 8), (0.213, 9)):
        for k in range(n):
            z, y = phi_pt(R, 198 + (342 - 198) * k / (n - 1))
            hexnut(g, (s * WX1, y, z), (s, 0, 0), 0.016, washer=False)
    z, y = phi_pt(0.172, 300)
    grease(g, (s * 0.162, y, z), (s, 0, 0), lvl=2)
    g.oil.append(((s * 0.15, y, z), 0.05))
    # Halkanın üst yarısını saran yatak kolunun iki ucundaki pimler (questmasters: tabanca başına dört pim). Sağda sepetin ağız
    # çemberi pimlerin dış başını örter: orada baş gömme.
    for phi in (25.0, 200.0):
        cap_pin(g, s, phi, s > 0)


def cap_pin(g, s, phi, head):
    """Yatak kolunun ucu (halkanın dış kenarında göz ve boyun), x boyunca pim; head: dışta halkalı baş ve sarkan zincir."""
    z, y = phi_pt(0.291, phi)
    zb, yb = phi_pt(0.279, phi)
    cyl(g, (s * 0.140, y, z), 0.019, 0.050, 'x', n=16, bev=0.003)
    box(g, (s * 0.140, yb, zb), (0.046, 0.016, 0.026), M=Rx(math.radians(phi - 90)), bev=0.003)
    cyl(g, (s * 0.1665, y, z), 0.0115, 0.003, 'x', D, STEEL, n=12)
    with g.lvl(1):
        cyl(g, (s * 0.1135, y, z), 0.0095, 0.003, 'x', D, STEEL, n=10)
    if not head:
        return
    with g.lvl(2):
        xe = s * 0.1825
        torus(g, (xe, y - 0.002, z), 'z', 0.0125, 0.0035, D, STEEL, n=14, m=5)
        cylp(g, (s * 0.167, y, z), (s * 0.170, y, z), 0.006, D, STEEL, n=8)
        p = Vector((xe, y - 0.018, z))
        pts = [p]
        for k in range(1, 8):
            t = k / 7
            pts.append(Vector((xe - s * 0.014 * t, p.y - 0.10 * t, z + 0.006 * math.sin(t * 5.0))))
        tube(g, pts, 0.0021, STEEL_C, STEEL, n=5, caps=False)


# Şarjör tutucusu (sol duvarın dışında, halkanın arkasında): arka levhanın z aralığı, taban üstü, arka levhanın üstü, derinlik
HZ0, HZ1, HY0, HY1, HD = -0.183, 0.077, 0.535, 0.829, 0.12


def mag_holder(g):
    """Şarjör tutucusu (Elvas el_xbox / el_top, Arkhangelskoye ar_ring): duvara oturan arka levha ve üstünde çapraz (X) yuvarlak
    çubuklar, üst kenarı eğik ve kenarı kıvrık iki yanak, önü dudaklı taban, üst kenarın üstünde iki yaylı mandal. İçinde ağzı
    yukarıda dik duran bir şarjör; mandalların kancası şarjörün ağzının üstüne kapanmış (müzelerdeki tutucular boş, mandallar
    sarkık; Kraków'da üç şarjör yatık)."""
    z0, z1, y0, y1, dd = HZ0, HZ1, HY0, HY1, HD
    zc, xw = (z0 + z1) / 2, WX1
    box(Drop(g, (-1, 0, 0)), (xw + 0.002, (y0 + y1) / 2, zc), (0.004, y1 - y0, z1 - z0), bev=0.0015)
    box(Split(Drop(g, (-1, 0, 0))), (xw + dd / 2, y0 - 0.003, zc), (dd, 0.006, z1 - z0 + 0.008), bev=0.002)
    box(Split(g), (xw + dd - 0.003, y0 + 0.014, zc), (0.006, 0.034, z1 - z0 + 0.008), bev=0.002)
    yk = y1 - 0.30 * (y1 - y0)
    cheek = [(xw, y0 - 0.006), (xw + dd, y0 - 0.006), (xw + dd, yk), (xw, y1)]
    for (a0, a1, zm) in ((z1, z1 + 0.004, z1 + 0.002), (z0 - 0.004, z0, z0 - 0.002)):
        prism(Split(Drop(g, (-1, 0, 0))), cheek, a0, a1, 'xy', bev=0.0012)
        with g.lvl(1):
            tube_segs(g, [(xw + dd, y0 + 0.03, zm), (xw + dd, yk, zm), (xw + 0.006, y1 - 0.004, zm)], 0.0045, cls=PAINT, n=8)
    with g.lvl(2):
        for (za, zb) in ((z0, z1), (z1, z0)):
            cylp(g, (xw + 0.0095, y0 + 0.028, za + (0.026 if za < zb else -0.026)),
                 (xw + 0.0095, y1 - 0.028, zb + (0.026 if zb < za else -0.026)), 0.0055, n=8)
    # Dik duran şarjör: ağzı yukarıda, dibi tabanda
    xm = 0.195
    mag20(g, Tr(xm, y0 + 0.331, zc) @ Rz(-math.pi / 2), rib_lvl=0)
    # Yaylı mandallar: duvardaki kulak, pim, şarjörün ağzının üstüne kapanan kanca
    for zl in (zc - 0.085, zc + 0.085):
        with g.lvl(1):
            box(g, (xw + 0.006, 0.852, zl), (0.012, 0.026, 0.022), bev=0.002)
            tube_segs(g, [(xw + 0.013, 0.858, zl), (xw + 0.017, 0.873, zl), (0.233, 0.873, zl), (0.234, 0.842, zl)], 0.0035, D, STEEL, n=6)
        cyl(g, (xw + 0.011, 0.858, zl), 0.0032, 0.03, 'z', BRIGHT_C, BRIGHT, n=8, lvl=2)
        cyl(g, (0.234, 0.840, zl), 0.006, 0.008, 'y', D, STEEL, n=8, lvl=2)


def left_side(g):
    counted(g, mag_holder)
    # Künye levhası çerçevesinde (tutucunun arkasında; Elvas)
    tz = HZ0 - 0.114
    box(Drop(g, (-1, 0, 0)), (WX1 + 0.0015, 0.78, tz), (0.003, 0.12, 0.10), bev=0.001)
    for sy in (-1, 1):
        for sz in (-1, 1):
            rivet(g, (WX1 + 0.003, 0.78 + sy * 0.054, tz + sz * 0.044), (1, 0, 0), 0.0045, None, PAINT, lvl=2)
    tag1(g, (WX1 + 0.0035, 0.78, tz), (1, 0, 0), (0, 1, 0), 0.075, 0.09, lvl=0)
    # Duvarın önünde kapaklı kutu (iki köşebentle duvarın ön kenarına bağlı); gövdenin üstü ve kapağın altı gizli (silinir)
    bx0, bx1, by0, by1, bz0, bz1 = 0.10, 0.22, 0.335, 0.585, 0.56, 0.74
    box(Split(Drop(g, (0, 1, 0))), ((bx0 + bx1) / 2, (by0 + by1) / 2 - 0.006, (bz0 + bz1) / 2), (bx1 - bx0, by1 - by0 - 0.012, bz1 - bz0),
        bev=0.008)
    box(Split(Drop(g, (0, -1, 0))), ((bx0 + bx1) / 2, by1 - 0.006, (bz0 + bz1) / 2 + 0.003), (bx1 - bx0 + 0.01, 0.012, bz1 - bz0 + 0.008),
        bev=0.003)
    for yy in (0.37, 0.55):
        box(g, (0.125, yy, 0.543), (0.045, 0.02, 0.05))
    with g.lvl(1):
        hinge(g, ((bx0 + bx1) / 2, by1 - 0.002, bz0 - 0.004), 'x', 0.007, bx1 - bx0 - 0.02, knuckles=3)
        box(g, ((bx0 + bx1) / 2, by1 - 0.032, bz1 + 0.006), (0.03, 0.045, 0.012), D, STEEL, bev=0.002)
        tube_segs(g, [(bx1, 0.50, 0.61), (bx1 + 0.03, 0.50, 0.62), (bx1 + 0.03, 0.50, 0.68), (bx1, 0.50, 0.69)], 0.006, cls=PAINT)
    # Alt deliklerin arasındaki gövdede yaylı kilit pimi (Elvas el_holes: dışa bakan kısa pim, altında yuva levhası düzey 0)
    box(Drop(g, (-1, 0, 0)), (WX1 + 0.011, 0.300, 0.095), (0.022, 0.05, 0.048), bev=0.004)
    with g.lvl(1):
        lathe(g, (WX1 + 0.022, 0.305, 0.095), 'x', [(0.0, 0.0), (0.0135, 0.0), (0.0135, 0.034), (0.011, 0.041), (0.006, 0.044),
                                                    (0.0, 0.045)], D, STEEL, n=14)
    g.oil.append(((WX1 + 0.03, 0.305, 0.095), 0.03))


def elev_gear(g):
    """Yükseliş dişli kutusu (sağ duvarın dışında): döküm gövde, oval muayene kapağı, arka göbek, takometre dinamosu."""
    # Duvara oturan yüzler gizli (silinir)
    box(Drop(g, (1, 0, 0)), (-0.19025, 0.62, -0.26), (0.0995, 0.17, 0.40), bev=0.015, seg=2)
    cyl(Drop(g, (1, 0, 0)), (-0.1925, 0.62, -0.43), 0.075, 0.105, 'x', n=24, bev=0.008)
    cyl(Drop(g, (1, 0, 0)), (-0.205, 0.585, -0.02), 0.072, 0.13, 'x', n=24, bev=0.006)
    # Muayene kapağı, göbek kapağı ve üstte döküm kaburga: düzey 0, gövdeye gömülü yüzleri silinmiş (uzak görünüşte gövdede kara
    # izleri kalmasın)
    plate(Drop(g, (1, 0, 0)), fillet_poly([(-0.38, 0.565), (-0.13, 0.565), (-0.13, 0.665), (-0.38, 0.665)], 0.045), [], -0.239, -0.250,
          'zy', bev=0.003)
    cyl(Drop(g, (1, 0, 0)), (-0.248, 0.62, -0.43), 0.05, 0.012, 'x', n=20, bev=0.002)
    wedge(g, (-0.19, -0.44), (-0.19, -0.08), 0.03, 0.70, 0.713, 0.70, 0.713, drop=True)
    for (zz, yy) in ((-0.36, 0.58), (-0.36, 0.65), (-0.15, 0.58), (-0.15, 0.65)):
        hexnut(g, (-0.250, yy, zz), (-1, 0, 0), 0.012, washer=False)
    for xx in (-0.163, -0.217):
        for zz in (-0.43, -0.20, -0.10):
            hexnut(g, (xx, 0.705, zz), (0, 1, 0), 0.012, washer=False)
    bolt_ring(g, (-0.248, 0.62, -0.43), (-1, 0, 0), 0.062, 6, 0.011)
    # Takometre dinamosu (yükseliş dişlisine bağlı; nişangâha kablo): uç bilezikleri gövdenin profilinde (ayrı halkanın altı uzak
    # görünüşte kara bant kalıyordu)
    lathe(g, (-0.19, 0.745, -0.31), 'z', [(0.0, -0.066), (0.033, -0.066), (0.035, -0.064), (0.035, -0.054), (0.032, -0.054),
                                         (0.032, 0.054), (0.035, 0.054), (0.035, 0.064), (0.033, 0.066), (0.0, 0.066)], n=18)
    with g.lvl(1):
        box(g, (-0.19, 0.722, -0.31), (0.03, 0.02, 0.08))
        cyl(g, (-0.19, 0.745, -0.376), 0.011, 0.014, 'z', D, STEEL, n=10)
        cable(g, (-0.19, 0.745, -0.38), (-0.147, 0.85, -0.70), 0.03, 0.007, steps=10)
        cyl(g, (-0.146, 0.85, -0.70), 0.012, 0.012, 'x', D, STEEL, n=10)
    grease(g, (-0.163, 0.705, -0.30), (0, 1, 0), lvl=2)
    g.oil.append(((-0.20, 0.70, -0.20), 0.06))


def elev_wheel(g):
    """8 kaburgalı çanak el çarkı (dışa bakar), göbekte 4 vida, yağ kapağı, katlanır krank."""
    c = (-0.27, 0.585, -0.02)
    with g.at(Tr(*c) @ frame((-1, 0, 0))):
        lathe_arcs(g, (0, 0, 0), 'z', [(0.0, 0.040), (0.028, 0.040), (0.032, 0.036), (0.050, 0.036), (0.054, 0.030), (0.064, 0.026),
                                       (0.128, 0.024), (0.138, 0.030), (0.146, 0.036), (0.153, 0.032), (0.156, 0.020), (0.156, 0.004),
                                       (0.150, 0.0), (0.128, 0.008), (0.064, 0.010), (0.050, 0.0), (0.0, 0.0)], n=48, k=8)
        for k in range(8):
            a = 2 * math.pi * k / 8 + math.pi / 8
            box(g, (math.cos(a) * 0.095, math.sin(a) * 0.095, 0.030), (0.068, 0.012, 0.012), M=Rz(a), bev=0.003)
        for k in range(4):
            a = 2 * math.pi * k / 4 + math.pi / 4
            _kit_hexnut(g, (math.cos(a) * 0.040, math.sin(a) * 0.040, 0.036), (0, 0, 1), 0.010, col=D, cls=STEEL, washer=False)
        cyl(g, (0, 0, 0.046), 0.014, 0.012, 'z', D, STEEL, n=12)
        a = math.radians(55)
        cyl(g, (math.cos(a) * 0.10, math.sin(a) * 0.10, 0.032), 0.022, 0.014, 'z', n=14, bev=0.003)
        a = math.radians(-40)
        u = (math.cos(a), math.sin(a))
        p0, p1 = (u[0] * 0.112, u[1] * 0.112, 0.046), (u[0] * 0.178, u[1] * 0.178, 0.046)
        sweep(g, [p0, p1], [(-0.012, -0.005), (0.012, -0.005), (0.012, 0.005), (-0.012, 0.005)], up=(0, 0, 1))
        cylp(g, (p0[0], p0[1], 0.026), (p0[0], p0[1], 0.054), 0.012, D, STEEL, n=10)
        cylp(g, (p1[0], p1[1], 0.040), (p1[0], p1[1], 0.056), 0.010, D, STEEL, n=10)
        cylp(g, (p1[0], p1[1], 0.056), (p1[0], p1[1], 0.145), 0.016, BLACK_C, BLACK, n=12, r2=0.014)
    g.oil.append(((-0.30, 0.585, -0.02), 0.05))


# Kovan sepeti (Belçika be_strut2, Kraków ref 01): ağız çemberi büyük halkanın dışında, dış çember -0.50'de ve biraz aşağıda;
# arada torba gibi sarkan tel örgü, dış çemberin ötesinde kubbeli dip; altta dibi izleyen iki taşıma çubuğu.
BM0 = Vector((-0.176, TY, TZ))
BM1 = Vector((-0.50, TY - 0.10, TZ + 0.06))
SAG = 0.07


def bsec(v):
    """Sepetin v'deki kesiti: merkez, yatay yarı eksen, üst ve alt dikey yarı eksen (alt yarı torba gibi sarkar)."""
    c = BM0.lerp(BM1, v)
    b = math.sin(math.pi * max(0.0, min(1.0, v)))
    rz = lerp(0.27, 0.29, v) * (1 + 0.04 * b)
    ry = lerp(0.27, 0.31, v) * (1 + 0.04 * b)
    return c, rz, ry, ry + SAG * b


def bsk(u, v):
    c, rz, ryt, ryb = bsec(v)
    s = math.sin(u)
    return Vector((c.x, c.y + (ryt if s >= 0 else ryb) * s, c.z - rz * math.cos(u)))


def bfloor(x, z):
    v = (x - BM0.x) / (BM1.x - BM0.x)
    if v < 0.05 or v > 0.97:
        return None
    c, rz, _, ryb = bsec(v)
    q = (z - c.z) / rz
    if abs(q) > 0.85:
        return None
    return c.y - ryb * math.sqrt(1 - q * q) + 0.002


def basket_rod(u, v):
    """Alt taşıma çubuğunun ekseni: v <= 1 torbanın dibini dıştan izler, ötesinde dış çemberden düz uzar (v = 1.25: 8 cm)."""
    if v <= 1.0:
        c = bsec(v)[0]
        p = bsk(u, v)
        return p + (p - c).normalized() * 0.009
    p1 = basket_rod(u, 1.0)
    return p1 + (BM1 - BM0).normalized() * ((v - 1.0) * 0.32) + Vector((0.0, -0.08 * (v - 1.0), 0.0))


def drop_case(g, x, z, yaw, placed, flip):
    """Kovanı sepetin dibine ya da alttakilerin üstüne bırakır: ekseni her noktada tel örgünün ve öbür kovanların üstünde."""
    r, L = 0.0145, CASE_L
    d = Vector((math.cos(yaw), 0.0, math.sin(yaw)))
    n = Vector((-d.z, 0.0, d.x))
    S = 7
    hs = []
    for i in range(S):
        t = -L / 2 + L * i / (S - 1)
        need = -1.0
        for o, lift in ((0.0, r), (0.7 * r, 0.714 * r), (-0.7 * r, 0.714 * r)):
            p = Vector((x, 0.0, z)) + d * t + n * o
            f = bfloor(p.x, p.z)
            if f is None:
                return
            for (a, b) in placed:
                ab = Vector((b.x - a.x, 0.0, b.z - a.z))
                s_ = max(0.0, min(1.0, ((p.x - a.x) * ab.x + (p.z - a.z) * ab.z) / ab.length_squared))
                q = a.lerp(b, s_)
                dd = math.hypot(p.x - q.x, p.z - q.z)
                if dd < r:
                    f = max(f, q.y + math.sqrt(r * r - dd * dd))
            need = max(need, f + lift)
        hs.append(need)
    y0, y1 = hs[0], hs[-1]
    up = max(0.0, max(hs[i] - lerp(y0, y1, i / (S - 1)) for i in range(S)))
    p0 = Vector((x, 0.0, z)) - d * (L / 2)
    p1 = Vector((x, 0.0, z)) + d * (L / 2)
    p0.y, p1.y = y0 + up, y1 + up
    placed.append((p0, p1))
    if flip:
        case_between(g, p1, p0)
    else:
        case_between(g, p0, p1)


def basket(g):
    # Çerçeve: ağız çemberi, dış çember, dört boyuna çubuk (yanlarda ve üstte), dibi izleyen iki taşıma çubuğu ve uçlarını
    # birleştiren enine çubuk
    torus(g, tuple(BM0), 'x', 0.27, 0.008, n=48, m=6)
    tube(g, [bsk(2 * math.pi * k / 40, 1.0) for k in range(41)], 0.009, cls=PAINT, n=6)
    for deg in (0, 60, 120, 180):
        u = math.radians(deg)
        tube(g, [bsk(u, k / 8) for k in range(9)], 0.006, cls=PAINT, n=6)
    ends = []
    for deg in (245, 295):
        u = math.radians(deg)
        tube(g, [basket_rod(u, k / 8) for k in range(9)] + [basket_rod(u, 1.25)], 0.007, cls=PAINT, n=8)
        ends.append(basket_rod(u, 1.25))
    cylp(g, ends[0], ends[1], 0.007, n=8)
    with g.lvl(1):
        for deg in (45, 135, 225, 315):
            z, y = phi_pt(0.27, deg)
            box(g, (-0.17, y, z), (0.03, 0.025, 0.025), D, STEEL)
        # Baklava tel örgü: iki aile
        NU, NV, beta = 28, 8, 1.33
        for fam in (1, -1):
            for i in range(NU):
                pts = [bsk(2 * math.pi * i / NU + fam * beta * k / NV, k / NV) for k in range(NV + 1)]
                tube(g, pts, 0.0018, WIRE, STEEL, n=3, caps=False)
        # Dış çemberin ötesinde kubbeli dip (aynı örgü, ortası 6 cm dışarıda ve biraz sarkık)
        cz, cy = BM1.z, BM1.y
        rz, ry = 0.29, 0.31
        for fam in (1, -1):
            for i in range(9):
                cc = -0.86 + 0.215 * i
                h = math.sqrt(max(0.0, 1 - cc * cc))
                pts = []
                for k in range(7):
                    t = -h + 2 * h * k / 6
                    px = (cc + t * fam) / math.sqrt(2)
                    py = (cc * fam - t) / math.sqrt(2)
                    rr = min(1.0, px * px + py * py)
                    pts.append((BM1.x - 0.06 * (1 - rr), cy + ry * py - 0.02 * (1 - rr), cz - rz * px))
                tube(g, pts, 0.0018, WIRE, STEEL, n=3, caps=False)
    # İçinde boş kovanlar: dördü enine dipte, ikisi üstlerinde boyuna
    placed = []
    for (v, dz, yaw, flip) in ((0.40, -0.01, 1.50, False), (0.50, 0.015, 1.56, True), (0.60, -0.02, 1.47, False),
                               (0.70, 0.01, 1.60, True), (0.52, -0.04, 0.20, False), (0.62, 0.035, 2.95, True)):
        c = bsec(v)[0]
        drop_case(g, c.x, c.z + dz, yaw, placed, flip)


DA, DB = Vector((-0.088, 0.29, -0.36)), Vector((-0.088, 0.475, 0.50))    # sönümleyici borunun arka ve ön ucu


def damper(g):
    """Yükseliş sönümleyicisi ("Elevation Shock Absorber", questmasters: yatay dönüş kutusunun önünde, beşiğin altında; Elvas'ta
    iki alt delikten görünen kalın boru): arkada tablaya oturan yatak, kelepçe ve T kollu sıkma kolu; önde bilezik, incelen uç ve
    sağ duvarın iç yüzüne kelepçe. Ön ucun beşiğe bağlanıp bağlanmadığı belgelenmedi: oyunda sabit (dönen kısım)."""
    ax = (DB - DA).normalized()
    L = (DB - DA).length
    # Gövde ve incelen uç (uçları açık: birleşimleri bileziğin içinde), iki uçta kubbe
    cylp(g, DA - ax * 0.02, DA + ax * (L * 0.85), 0.019, n=16, caps=False)
    cylp(g, DA + ax * (L * 0.83), DB + ax * 0.035, 0.0165, n=14, caps=False)
    lathe(g, tuple(DA + ax * (L * 0.84)), tuple(ax), [(0.019, -0.016), (0.0215, -0.013), (0.0215, 0.013), (0.0165, 0.016)], n=16)
    lathe(g, tuple(DA - ax * 0.02), tuple(-ax), [(0.019, 0.0), (0.016, 0.004), (0.0, 0.0055)], n=16)
    lathe(g, tuple(DB + ax * 0.035), tuple(ax), [(0.0165, 0.0), (0.014, 0.003), (0.0, 0.004)], n=14)
    # Arka yatak (tablada), kelepçesi ve T kollu sıkma kolu
    box(Drop(g, (0, -1, 0)), (DA.x, 0.255, DA.z + 0.005), (0.05, 0.04, 0.06), bev=0.006)
    lathe(g, tuple(DA), tuple(ax), [(0.019, 0.0), (0.025, 0.003), (0.025, 0.037), (0.019, 0.040)], n=16)
    with g.lvl(1):
        box(g, (DA.x, DA.y + 0.032, DA.z + 0.04), (0.016, 0.02, 0.018), D, STEEL, bev=0.002)
        cylp(g, (DA.x, DA.y + 0.04, DA.z + 0.04), (DA.x, DA.y + 0.115, DA.z + 0.03), 0.0065, D, STEEL, n=8)
        cylp(g, (DA.x - 0.02, DA.y + 0.117, DA.z + 0.03), (DA.x + 0.02, DA.y + 0.117, DA.z + 0.03), 0.0075, D, STEEL, n=8)
    # Ön kelepçe ve sağ duvarın iç yüzüne kulak
    lathe(g, tuple(DB - ax * 0.02), tuple(ax), [(0.0165, 0.0), (0.0215, 0.002), (0.0215, 0.038), (0.0165, 0.040)], n=16)
    box(Drop(g, (-1, 0, 0)), (-0.108, DB.y, DB.z), (0.014, 0.034, 0.03), bev=0.003)
    g.oil.append((tuple(DA + Vector((0, 0.02, 0))), 0.04))


def basket_strut(g):
    """Sepet dikmesi (Belçika be_strut): sağ duvarın dışında köşebentin üstündeki çatallı kulaktan sepetin alt taşıma çubuğuna
    eğik boru, ortasında germe bileziği, üst ucunda çubuğu saran kelepçe."""
    A = Vector((-0.172, 0.272, -0.09))
    B = strut_top()
    d = (B - A).normalized()
    # Çatallı kulak (köşebentin yatay kanadında) ve göz
    box(Drop(g, (0, -1, 0)), (A.x, 0.248, A.z), (0.036, 0.016, 0.030), bev=0.003)
    with g.lvl(1):
        for sx in (-1, 1):
            box(g, (A.x + sx * 0.012, 0.268, A.z), (0.006, 0.034, 0.028), bev=0.002)
        cyl(g, (A.x, A.y, A.z), 0.005, 0.036, 'x', BRIGHT_C, BRIGHT, n=8)
    cyl(g, (A.x, A.y, A.z), 0.012, 0.016, 'x', n=12)
    P0 = A + d * 0.01
    Pm = A + (B - A) * 0.55
    cylp(g, P0, Pm, 0.010, n=10)
    cylp(g, Pm, B - d * 0.012, 0.0085, n=10)
    with g.lvl(1):
        cylp(g, Pm - d * 0.025, Pm + d * 0.025, 0.014, n=6, bev=0.002)
    box(g, tuple(B), (0.022, 0.026, 0.026), D, STEEL, bev=0.003)


def strut_top():
    """Dikmenin üst ucu: arka alt taşıma çubuğunun (u = 295°) altında, ağız çemberinden 0,07 m dışarıda."""
    v = 0.22
    return basket_rod(math.radians(295), v) - Vector((0.0, 0.014, 0.0))


def sight_bracket(g):
    """Nişangâh kaidesi: duvarların kuyruğunda alt kutu (solda kapak, arkada künye, sağ yüzde muayene kapağı, kadran ve tırtıllı
    ayar düğmesi), üstte kaide ve davul (nişangâh kolunun ekseni); davuldan kutuya kablo; sağ duvarın üstünde çubuğun mafsalı."""
    x0, x1, y0, y1, z0, z1 = -0.14, 0.165, 0.83, 1.015, -0.73, -0.425
    box(Split(g), ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), (x1 - x0, y1 - y0, z1 - z0), bev=0.008)
    box(Split(Drop(g, (0, -1, 0))), (0.105, y1 + 0.005, -0.575), (0.115, 0.010, 0.27), bev=0.003)
    with g.lvl(1):
        hinge(g, (0.105, y1 + 0.006, -0.714), 'x', 0.007, 0.10, knuckles=3)
        knob(g, (0.105, y1 + 0.010, -0.465), (0, 1, 0), 0.011, 0.016, D, STEEL)
    # Sağ yüzde muayene kapağı ve ortasında kabarık pano (düzey 0, kutuya değen yüzleri silinmiş)
    plate(Drop(g, (1, 0, 0)), fillet_poly([(-0.66, 0.855), (-0.53, 0.855), (-0.53, 0.995), (-0.66, 0.995)], 0.02), [], x0, x0 - 0.007,
          'zy', bev=0.002)
    plate(Drop(g, (1, 0, 0)), fillet_poly([(-0.635, 0.878), (-0.555, 0.878), (-0.555, 0.972), (-0.635, 0.972)], 0.012), [], x0 - 0.007,
          x0 - 0.010, 'zy', bev=0.0015)
    for (zz, yy) in ((-0.65, 0.866), (-0.54, 0.866), (-0.65, 0.984), (-0.54, 0.984), (-0.595, 0.864), (-0.595, 0.986),
                     (-0.651, 0.925), (-0.539, 0.925)):
        hexnut(g, (x0 - 0.007, yy, zz), (-1, 0, 0), 0.009, washer=False)
    tag1(g, (x0 - 0.0005, 0.93, -0.695), (-1, 0, 0), (0, 1, 0), 0.045, 0.035)
    tag1(g, (0.08, 0.93, z0 - 0.0005), (0, 0, -1), (0, 1, 0), 0.10, 0.045, lvl=0)
    # Kadran ve altında tırtıllı ayar düğmesi (sağ yüzün önünde)
    gauge(g, (x0, 0.945, -0.475), (-1, 0, 0), (0, 1, 0), 0.026, lvl=1)
    cyl(Drop(g, (1, 0, 0)), (x0 - 0.005, 0.868, -0.475), 0.024, 0.010, 'x', n=16, bev=0.002)
    knob(g, (x0 - 0.010, 0.868, -0.475), (-1, 0, 0), 0.018, 0.022)
    bolt_line(g, (x0 + 0.03, y1, -0.45), (x0 + 0.03, y1, -0.70), 3, (0, 1, 0), 0.012)
    # Kaide ve davul
    hexa(Drop(g, (0, -1, 0)), [(-0.065, y1, -0.50), (0.045, y1, -0.50), (0.045, y1, -0.725), (-0.065, y1, -0.725),
                               (-0.060, 1.125, -0.62), (0.040, 1.125, -0.62), (0.040, 1.125, -0.725), (-0.060, 1.125, -0.725)])
    # Davul: iki bilezik profilinde (ayrı halkaların altı uzak görünüşte kara bant kalıyordu)
    lathe(g, (0.0, PY, PZ), 'x', [(0.0, -0.07), (0.074, -0.07), (0.08, -0.064), (0.08, -0.039), (0.083, -0.039), (0.083, -0.031),
                                  (0.08, -0.031), (0.08, 0.031), (0.083, 0.031), (0.083, 0.039), (0.08, 0.039), (0.08, 0.064),
                                  (0.074, 0.07), (0.0, 0.07)], n=28)
    lathe(g, (0.07, PY, PZ), 'x', [(0.0, 0.020), (0.040, 0.020), (0.046, 0.016), (0.062, 0.014), (0.066, 0.008), (0.066, -0.002)], n=28)
    with g.lvl(1):
        cable(g, (0.05, 1.10, -0.64), (0.06, 0.98, -0.42), 0.03, 0.007, steps=8)
    grease(g, (0.0, PY + 0.08, PZ), (0, 1, 0), lvl=2)
    g.oil.append(((-0.07, PY, PZ), 0.05))
    # Sağ duvarın üstünde teleskop çubuğun alt mafsalı (çubuk yok: plan.md)
    with g.lvl(1):
        cyl(g, (-0.127, 0.884, -0.21), 0.018, 0.022, 'y', n=12)
        for sx in (-0.012, 0.012):
            box(g, (-0.127 + sx, 0.905, -0.21), (0.007, 0.03, 0.03))
        cyl(g, (-0.127, 0.91, -0.21), 0.005, 0.034, 'x', BRIGHT_C, BRIGHT, n=8)


def traverse_gear(g):
    """Yatay dönüş el çarkı (dolu döküm çanak: 8 radyal kaburga, kalın kenar, göbek somunu; dik siyah topuz; Elvas el_rear,
    Belçika, Kraków, questmasters), sütun, tabla kenarında dişli kutusu ve takometre dinamosu."""
    c = (0.02, 0.50, -0.53)
    lathe_arcs(g, c, 'y', [(0.0, 0.026), (0.030, 0.026), (0.036, 0.020), (0.040, 0.008), (0.095, 0.004), (0.104, 0.010),
                           (0.112, 0.020), (0.122, 0.020), (0.127, 0.014), (0.127, 0.0), (0.122, -0.008), (0.100, -0.010),
                           (0.045, -0.008), (0.036, -0.016), (0.0, -0.016)], n=48, k=8)
    with g.lvl(1):
        for k in range(8):
            a = 2 * math.pi * k / 8 + math.pi / 8
            box(g, (c[0] + math.cos(a) * 0.072, c[1] + 0.008, c[2] + math.sin(a) * 0.072), (0.064, 0.010, 0.010), M=Ry(-a), bev=0.003)
    _kit_hexnut(g, (c[0], c[1] + 0.026, c[2]), (0, 1, 0), 0.02, col=D, cls=STEEL, washer=False, lvl=1)
    a = math.radians(-150)
    kp = (c[0] + 0.116 * math.cos(a), c[1] + 0.020, c[2] + 0.116 * math.sin(a))
    cylp(g, (kp[0], kp[1] - 0.004, kp[2]), (kp[0], kp[1] + 0.012, kp[2]), 0.008, D, STEEL, n=8)
    cylp(g, (kp[0], kp[1] + 0.012, kp[2]), (kp[0], kp[1] + 0.105, kp[2]), 0.015, BLACK_C, BLACK, n=12, r2=0.013)
    cyl(g, (c[0], 0.41, c[2]), 0.034, 0.17, 'y', n=16)
    box(Drop(g, (0, -1, 0)), (0.025, 0.287, -0.5275), (0.13, 0.096, 0.115), bev=0.012)
    cyl(g, (0.025, 0.336, -0.5275), 0.05, 0.012, 'y', n=18)
    bolt_ring(g, (0.025, 0.342, -0.5275), (0, 1, 0), 0.040, 4, 0.011)
    # Takometre dinamosu ve nişangâh kutusuna kablosu (el çarkının dışından dolanır)
    cyl(g, (0.135, 0.29, -0.53), 0.030, 0.09, 'x', n=18, bev=0.004)
    with g.lvl(1):
        cyl(g, (0.183, 0.29, -0.53), 0.018, 0.01, 'x', D, STEEL, n=12)
        tube_segs(g, [(0.186, 0.29, -0.53), (0.198, 0.33, -0.54), (0.176, 0.50, -0.565), (0.160, 0.70, -0.60), (0.152, 0.836, -0.62)],
                  0.007, BLACK_C, RUBBER, n=6)
    grease(g, (0.054, 0.43, -0.53), (1, 0, 0), lvl=2)
    g.oil.append(((0.02, 0.33, -0.53), 0.06))


SEAT_X, SEAT_Y = -0.30, 0.355     # oturak borusunun ekseni (x, y): boru ileri-geri (z) uzanır


def wing_bolt(g, c, axis, lvl=1):
    """Kelebek somunlu sıkma cıvatası: c yüzeydeki taban, axis dışa."""
    with g.at(Tr(*c) @ frame(axis)):
        cyl(g, (0, 0, 0.006), 0.009, 0.012, 'z', D, STEEL, n=10, lvl=lvl)
        box(g, (0, 0, 0.018), (0.040, 0.006, 0.014), D, STEEL, bev=0.002, lvl=lvl)


def layer_seat(g):
    """Nişancı oturağı (sağ arka; Kraków ref 01, Belçika ref 04, TM-E 30-451 şekil 55): tablaya oturan döküm kaide, kelepçesinden
    arkaya uzanan parlak kayar boru (ileri-geri ayar), boru üstünde kelepçeli dikdörtgen pres sac çanak, çanağın arkasında
    kelebek somunlu menteşeden kalkan iki raylı merdiven arkalık ve tepesinde enine deri rulo yastık."""
    x, y = SEAT_X, SEAT_Y
    # Döküm kaide ve boru kelepçesi
    box(Drop(g, (0, -1, 0)), (x, 0.2905, -0.36), (0.07, 0.111, 0.08), bev=0.01)
    cyl(g, (x, y, -0.36), 0.030, 0.09, 'z', n=16, bev=0.004)
    with g.lvl(1):
        for sz in (-1, 1):
            box(g, (x - 0.036, y + 0.012, -0.36 + sz * 0.026), (0.014, 0.024, 0.016), bev=0.002)
        wing_bolt(g, (x - 0.043, y + 0.012, -0.36), (-1, 0, 0))
    # Parlak kayar boru (kaideden çanağın arkasına)
    cyl(g, (x, y, -0.575), 0.017, 0.52, 'z', BRIGHT_C, BRIGHT, n=14)
    lathe(g, (x, y, -0.835), 'z', [(0.0, 0.0), (0.017, 0.0), (0.015, -0.004), (0.0, -0.005)], D, STEEL, n=14)
    # Çanak kelepçesi ve sıkma cıvatası
    box(g, (x, 0.389, -0.67), (0.05, 0.034, 0.12), bev=0.005)
    wing_bolt(g, (x - 0.025, 0.384, -0.64), (-1, 0, 0))
    # Çanak: kenarı aşağı kıvrık pres sac (Kraków: üstte dört cıvata başı)
    prism(Split(g), fillet_poly([(x + 0.125, -0.82), (x + 0.125, -0.52), (x - 0.125, -0.52), (x - 0.125, -0.82)], 0.05), 0.405, 0.43, 'xz',
          bev=0.008, seg=2)
    for sx in (-1, 1):
        for zz in (-0.61, -0.73):
            rivet(g, (x + sx * 0.045, 0.43, zz), (0, 1, 0), 0.006, None, PAINT, lvl=2)
    # Arkalık menteşesi (çanağın arka kenarının altında) ve kelebek somunu
    box(g, (x, 0.40, -0.835), (0.07, 0.04, 0.04), bev=0.006)
    cyl(g, (x, 0.40, -0.85), 0.016, 0.08, 'x', D, STEEL, n=12)
    wing_bolt(g, (x - 0.04, 0.40, -0.85), (-1, 0, 0))
    # Merdiven arkalık: iki ray (geriye 18° yatık), üç basamak; raylar tepede rulo yastığın içine girer
    d = Vector((0.0, math.cos(math.radians(18)), -math.sin(math.radians(18))))
    rails = []
    for sx in (-1, 1):
        p0 = Vector((x + sx * 0.026, 0.405, -0.852))
        p1 = Vector((x + sx * 0.06, 0.455, -0.868))
        p2 = p1 + d * 0.325
        tube_segs(g, [p0, p1, p2], 0.009, cls=PAINT, n=10)
        rails.append((p1, p2))
    with g.lvl(1):
        for t in (0.28, 0.52, 0.76):
            a = rails[0][0].lerp(rails[0][1], t)
            b = rails[1][0].lerp(rails[1][1], t)
            cylp(g, a, b, 0.007, n=8)
    # Deri rulo yastık (enine), uçlarında çelik kapak
    rc = rails[0][1] + d * 0.012 + Vector((0.0, 0.0, -0.016))
    rc = Vector((x, rc.y, rc.z))
    lathe(g, tuple(rc), 'x', [(0.0, -0.112), (0.028, -0.112), (0.037, -0.106), (0.040, -0.094), (0.040, 0.094), (0.037, 0.106),
                              (0.028, 0.112), (0.0, 0.112)], LEATHER_C, LEATHER, n=16)
    with g.lvl(1):
        for sx in (-1, 1):
            cyl(g, (rc.x + sx * 0.1135, rc.y, rc.z), 0.022, 0.004, 'x', D, STEEL, n=12)
            # dikiş bandı
            cyl(g, (rc.x + sx * 0.075, rc.y, rc.z), 0.0405, 0.006, 'x', LEATHER_C, LEATHER, n=16)
    g.oil.append(((x, y, -0.45), 0.04))


def pedals(g):
    """Ayak tetiği (sağ ayak) ve ayak dayanağı (sol ayak): tablanın üstünde."""
    box(Drop(g, (0, -1, 0)), (-0.40, 0.252, -0.26), (0.05, 0.034, 0.05), bev=0.005)
    cyl(g, (-0.40, 0.262, -0.26), 0.010, 0.07, 'x', D, STEEL, n=8)
    with g.at(Tr(-0.40, 0.262, -0.26) @ Rx(math.radians(14))):
        box(g, (0, 0.0, -0.06), (0.016, 0.012, 0.12), D, STEEL, bev=0.003)
        box(Split(g), (0, 0.009, -0.12), (0.075, 0.008, 0.10), D, STEEL, bev=0.003, pat=P_TREAD)
    with g.lvl(1):
        spring(g, (-0.40, TT, -0.33), (-0.40, 0.272, -0.33), 0.008, 0.002, 4)
    # Ayak dayanağı: iki ayaklı eğik baklava sac
    with g.at(Tr(-0.21, 0.27, -0.20) @ Rx(math.radians(-20))):
        box(Split(g), (0, 0, 0), (0.12, 0.008, 0.11), pat=P_TREAD, bev=0.003)
    box(g, (-0.21, 0.2575, -0.16), (0.10, 0.045, 0.012))
    box(g, (-0.21, 0.243, -0.24), (0.10, 0.016, 0.012))


# ================================================================ beşik ve namlu
def cradle(g):
    with g.part('pitch'):
        for s in (1, -1):
            prof = [(0.13, 0.100), (0.160, 0.100), (0.163, 0.103), (0.163, 0.152), (0.160, 0.155), (0.13, 0.155)]
            lathe_arcs(g, (0, 0, 0), 'x', [(r, s * t) for r, t in prof], n=48, k=8, closed=True)
            lathe_arcs(g, (0, 0, 0), 'x', [(r, s * t) for r, t in [(0.13, 0.090), (0.152, 0.090), (0.152, 0.101), (0.13, 0.101)]],
                       n=40, k=8, closed=True)
            grease(g, (s * 0.128, 0.163, 0.0), (0, 1, 0), lvl=2)
            g.oil.append(((s * 0.13, TY + 0.16, TZ), 0.05))
        CR = [(-0.30, -0.085), (0.25, -0.085), (0.25, 0.035), (0.135, 0.035), (0.135, -0.014), (-0.135, -0.014), (-0.135, 0.035),
              (-0.30, 0.035)]
        for s in (1, -1):
            plate(Split(g), CR, [], s * 0.07, s * 0.092, 'zy')
        # Beşiğin içe bakan gizli yüzleri silinir (kapalı ince levhalar seyreltmede kara iç yüzünü gösteriyordu)
        box(Drop(g, (0, 1, 0)), (0, -0.0775, -0.025), (0.184, 0.015, 0.55))
        box(Drop(g, (0, 0, -1)), (0, -0.03, 0.2525), (0.14, 0.11, 0.015))
        box(Drop(g, (0, 0, 1)), (0, -0.03, -0.2925), (0.14, 0.11, 0.015))
        # Kovan (alıcı): üst gövde borusu, alt gövde, şarjör yuvası (sol), kovan atma oluğu (sağ), arka kapak, kurma kolu.
        # Borunun iki bileziği profilinde (ayrı halka değil: altındaki kara iz uzak görünüşte açığa çıkıyordu); alt gövdenin
        # içinde kalan alt yayı yok (seyreltilmiş üçgenleri gövdenin içinden dışına taşıp kara kalıyordu).
        lathe(g, (0, BY, 0), 'z', [(0.0, 0.30), (0.046, 0.30), (0.046, 0.2235), (0.050, 0.2195), (0.050, 0.2005), (0.046, 0.1965),
                                   (0.046, 0.16)], n=20)
        lathe(g, (0, BY, 0), 'z', [(0.046, 0.16), (0.046, -0.3465), (0.050, -0.3505), (0.050, -0.3695), (0.046, -0.3735),
                                   (0.046, -0.43)], n=12, a0=math.radians(-16), a1=math.radians(196))
        lathe(g, (0, BY, 0), 'z', [(0.046, -0.43), (0.046, -0.56)], n=20)
        box(g, (0.0025, 0.015, -0.135), (0.125, 0.09, 0.61), bev=0.008)
        box(g, (0.0815, 0.026, 0.0), (0.033, 0.076, 0.26), bev=0.004)
        box(g, (-0.079, 0.025, 0.005), (0.038, 0.06, 0.12), D, STEEL, bev=0.004)
        lathe(g, (0, BY, -0.56), 'z', [(0.046, 0.0), (0.050, -0.006), (0.050, -0.040), (0.044, -0.052), (0.026, -0.060), (0.0, -0.062)], n=20)
        # Üstte kurma kolu rayı (düzey 0, alt yüzü borunun içinde: silinir)
        box(Drop(g, (0, -1, 0)), (0, BY + 0.050, -0.16), (0.022, 0.012, 0.62), bev=0.003)
        with g.lvl(1):
            lever(g, (0, BY + 0.046, -0.545), (0, BY + 0.105, -0.585), 0.006, knob=0.013)
            box(g, (0.0815, 0.066, 0.06), (0.02, 0.008, 0.05), D, STEEL)          # şarjör mandalı
            box(g, (-0.099, 0.025, 0.005), (0.004, 0.05, 0.10), D, STEEL)         # kovan saptırıcı
        bolt_line(g, (0.066, 0.045, -0.40), (0.066, 0.045, -0.20), 3, (1, 0, 0), 0.010)
        bolt_line(g, (-0.061, 0.045, -0.40), (-0.061, 0.045, -0.20), 3, (-1, 0, 0), 0.010)
        # Namlu ceketi
        cyl(g, (0, BY, 0.49), 0.0425, 0.42, 'z', n=20)
        cyl(g, (0, BY, 0.2925), 0.049, 0.025, 'z', n=20, bev=0.003)
        cyl(g, (0, BY, 0.678), 0.048, 0.044, 'z', n=20, bev=0.004)
        with g.lvl(1):
            box(g, (-0.05, BY, 0.64), (0.014, 0.02, 0.04), D, STEEL, bev=0.002)
            cylp(g, (-0.056, BY, 0.64), (-0.075, BY - 0.02, 0.64), 0.005, D, STEEL, n=6)
        # Şarjör (solda, büyük halkanın içinden girer)
        mag20(g, Tr(0.08, 0.025, 0.0), rib_lvl=0)
    with g.part('recoil'):
        cylp(g, (0, BY, 0.66), (0, BY, 1.39), 0.0235, r2=0.0205, n=16)
        lathe(g, (0, BY, 1.39), 'z', [(0.0205, 0.0), (0.0245, 0.004), (0.026, 0.012), (0.026, 0.128), (0.0245, 0.136), (0.020, 0.14),
                                      (0.011, 0.14), (0.011, 0.126), (0.0, 0.126)], D, STEEL, n=16)
        with g.lvl(1):
            for k in range(6):
                a = 2 * math.pi * k / 6
                box(g, (0.0262 * math.cos(a), BY + 0.0262 * math.sin(a), 1.455), (0.003, 0.003, 0.09), 0x1B1C1D, STEEL, M=Rz(a))


# ================================================================ nişangâh kolu ve Flakvisier 38
ARM = (arcT(0.07, 90, -90, 8, PZ, PY) + [(PZ + 0.30, PY - 0.035), (PZ + 0.36, PY - 0.03), (PZ + 0.36, PY + 0.04), (PZ + 0.30, PY + 0.045)])


def sight_arm(g):
    lp = g.parallel((PX, PY, PZ))
    with g.part(lp):
        cyl(g, (-0.09025, PY, PZ), 0.075, 0.0395, 'x', n=24, bev=0.004)
        bolt_ring(g, (-0.11, PY, PZ), (-1, 0, 0), 0.055, 4, 0.010, a0=0.4)
        plate(Split(g), ARM, [], -0.073, -0.107, 'zy')
        for yy in ((0.068, 0.045, 0.040), (-0.068, -0.035, -0.030)):
            edge_band(g, [(PZ + 0.03, PY + yy[0]), (PZ + 0.30, PY + yy[1]), (PZ + 0.36, PY + yy[2])], -0.0715, -0.112, 0.010, lvl=0,
                      poly=ARM, px=(-0.073, -0.107))
        with g.lvl(1):
            # Çubuğun üst bağlantısı: kolun altında kulak ve pim (-20°'de kutunun önünde kalır)
            box(g, (-0.09, PY - 0.045, PZ + 0.345), (0.018, 0.03, 0.03), bev=0.003)
            cyl(g, (-0.09, PY - 0.05, PZ + 0.345), 0.005, 0.03, 'x', BRIGHT_C, BRIGHT, n=8)
        tube_segs(g, [(-0.107, PY + 0.005, PZ + 0.09), (-0.152, PY + 0.005, PZ + 0.11), (-0.152, PY + 0.005, PZ + 0.24),
                      (-0.107, PY + 0.005, PZ + 0.26)], 0.008, cls=PAINT)
        box(g, (-0.095, PY + 0.049, PZ + 0.315), (0.06, 0.012, 0.11), bev=0.003)
        bolt_line(g, (-0.095, PY + 0.055, PZ + 0.27), (-0.095, PY + 0.055, PZ + 0.36), 2, (0, 1, 0), 0.010)
        sight_head(g)
        # Başlıktan kola, kol boyunca göbeğe kablo: kolun yüzünden 9 mm açıkta, kelepçelerle tutulur (yüze değen kablonun altı
        # pişirmede kara çizgi kalıyor, kablo uzak görünüşte yokken açığa çıkıyordu)
        with g.lvl(1):
            tube_segs(g, [(-0.13, PY + 0.06, PZ + 0.40), (-0.124, PY + 0.02, PZ + 0.36), (-0.122, PY - 0.02, PZ + 0.25),
                          (-0.122, PY - 0.03, PZ + 0.10), (-0.120, PY - 0.035, PZ + 0.045)], 0.006, BLACK_C, RUBBER, n=6)
            for (dz, dy) in ((0.30, -0.006), (0.17, -0.026)):
                box(g, (-0.1155, PY + dy, PZ + dz), (0.017, 0.02, 0.012), D, STEEL)
            cyl(g, (-0.117, PY - 0.035, PZ + 0.03), 0.011, 0.014, 'x', D, STEEL, n=10)


def sight_head(g):
    """Flakvisier 38 başlığı (ref 06, kr4_man): gövde, üstte kutu, sol yüzde yuvarlak pencere, önde pencere, arka yüzün sağında
    lastik kapaklı göz merceği, solunda kadran, sağ yüzde düğmeler, künye ve motor silindiri."""
    hx0, hx1 = -0.195, -0.035
    hy0, hy1 = PY + 0.055, PY + 0.235
    hz0, hz1 = PZ + 0.20, PZ + 0.44
    box(Split(g), ((hx0 + hx1) / 2, (hy0 + hy1) / 2, (hz0 + hz1) / 2), (hx1 - hx0, hy1 - hy0, hz1 - hz0), bev=0.014, seg=2)
    # Gövdeye değen gizli yüzler silinir (pencereler ve çerçeveleri ince kapalı levha: orta ve uzak görünüşte kara kalıyordu)
    box(Drop(g, (0, -1, 0)), (-0.115, hy1 + 0.017, PZ + 0.31), (0.10, 0.034, 0.13), bev=0.006)
    # Sol yüzde yuvarlak pencere
    cyl(Drop(g, (-1, 0, 0)), (hx1 + 0.008, PY + 0.15, PZ + 0.33), 0.052, 0.016, 'x', n=24, bev=0.004)
    cyl(Drop(g, (-1, 0, 0)), (hx1 + 0.0165, PY + 0.15, PZ + 0.33), 0.042, 0.002, 'x', GLASS_C, GLASS, n=24)
    # Önde pencere ve çerçevesi
    box(Drop(g, (0, 0, -1)), (-0.115, PY + 0.155, hz1 + 0.004), (0.11, 0.10, 0.008), bev=0.003)
    box(Drop(g, (0, 0, -1)), (-0.115, PY + 0.155, hz1 + 0.0085), (0.09, 0.08, 0.002), GLASS_C, GLASS)
    # Göz merceği (arkaya, nişancıya)
    e = (-0.145, PY + 0.10)
    cyl(Drop(g, (0, 0, 1)), (e[0], e[1], hz0 - 0.008), 0.034, 0.016, 'z', n=18, bev=0.003)
    cylp(g, (e[0], e[1], hz0 - 0.016), (e[0], e[1], hz0 - 0.075), 0.022, BLACK_C, BLACK, n=16)
    with g.lvl(1):
        cyl(g, (e[0], e[1], hz0 - 0.07), 0.024, 0.008, 'z', BRIGHT_C, BRIGHT, n=16)
    lathe(g, (e[0], e[1], hz0 - 0.075), 'z', [(0.018, 0.0), (0.024, -0.012), (0.030, -0.03), (0.027, -0.032), (0.020, -0.014), (0.015, 0.0)],
          RUBBER_C, RUBBER, n=16, closed=True)
    # Kadran (arka yüzün solunda)
    gauge(g, (-0.08, PY + 0.17, hz0), (0, 0, -1), (0, 1, 0), 0.022, lvl=1)
    # Sağ yüzde motor silindiri, düğmeler ve künye
    cyl(g, (-0.208, PY + 0.09, PZ + 0.31), 0.036, 0.17, 'z', n=18, bev=0.004)
    with g.lvl(1):
        for dz in (0.235, 0.385):
            cyl(g, (-0.208, PY + 0.09, PZ + dz), 0.039, 0.01, 'z', n=18)
    knob(g, (hx0, PY + 0.185, PZ + 0.25), (-1, 0, 0), 0.018, 0.02)
    knob(g, (hx0, PY + 0.185, PZ + 0.32), (-1, 0, 0), 0.014, 0.016)
    knob(g, (-0.09, hy1 + 0.034, PZ + 0.27), (0, 1, 0), 0.016, 0.016)
    tag1(g, (hx0 - 0.0005, PY + 0.18, PZ + 0.39), (-1, 0, 0), (0, 1, 0), 0.045, 0.035)
    for (yy, zz) in ((PY + 0.068, PZ + 0.213), (PY + 0.068, PZ + 0.427), (PY + 0.222, PZ + 0.213), (PY + 0.222, PZ + 0.427)):
        hexnut(g, (hx1, yy, zz), (1, 0, 0), 0.009, washer=False)
