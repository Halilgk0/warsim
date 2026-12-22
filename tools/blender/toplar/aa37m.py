# 37 mm uçaksavar topu M1A2, M3A1 lafeti üstünde (ABD, 1940–44), ateş durumunda: iki dingilli dört tekerlekli şasi yere
# inmiş (dingiller dönmüş, tekerlekler kollarıyla havada), iki yan kol yere açılmış, kalkan yok.
# Kaynaklar (S/hava/veri/aa37m.md, ref/aa37m, cikti/aa37m/ref):
#   [1] TM 9-235 (24 Ocak 1944): par.3–5 (ölçüler), 20 (denge yayı), 36 (ateş durumuna geçiş), 70 (boya), 105 (yağ dişlileri);
#       şekil 3, 5–6, 33, 36, 41–48, 56, 59–67, 120, 124–127, 146–148, 173 (sayfa taramaları cikti/aa37m/ref/tm44_n*.jpg).
#   [2] TM 9-235 (1942) şekil 27–28 (ateş ve yürüyüş), 30 (üst kundağın arkadan görünüşü, namlu 90°).
#   [3] Catalog of Standard Ordnance Items 1944, s.203–204 (ateş ve yürüyüş fotoğrafları, kundak tarifi).
# Ölçüler: namlu 1,98 m, top 2,64 m, geri tepme 0,27 m (10,75 inç, 0–85°), yükseliş −5…+90°, iz 1,473 m, dingiller arası
# 3,05 m, lastik 5.50-18, mermi 0,325 m, 10'luk tarak. Tahminler (fotoğraflardan, 37 mm namluya ve mürettebata göre):
# muylu ateşte 1,12 m (TM'nin 54,5 inçi yürüyüş yüksekliği sayıldı), muylu döner eksenin 0,17 m arkasında, namlu ekseni
# muylunun 0,06 m üstünde; beşik, mekanizma kutusu, şarjör kutusu, nişangâh kolları, yükseliş yayı, denge silindiri, şasi
# kirişleri, yan kollar, platform boyları; ayrıntısı cikti/aa37m/plan.md'de.
# Yerleşim (TM par.105, şekil 30, 33, 146–148):
#   sol (+x), 2 numara (yan nişancı): platformun sol arka kanadında oturak, yan çevirme krankı (iki kıvrımlı, tutamağı
#     dışta), sol önde yan yağ dişlisi (motor, uç kutusu, pompa ve yağ motoru gövdesi, zincir kutusu, kavrama kolu), yan faz
#     göstergesi, yanağın arkasından yükselen el tutamağı, doldurucunun tarak tablası ve beslemedeki 10'luk tarak, denge
#     silindiri ve zinciri, tesviye düzeci;
#   sağ (−x), 1 numara (yükseliş nişancısı, ayakla ateşler): sağ arka kanatta oturak, yükseliş krankı, yükseliş yayı ve
#     pinyonu, sağ önde yükseliş yağ dişlisi ve mili, muylu üstünde yükseliş sınır anahtarı, boş tarak sağdan;
#   ayak pedalları menteşeli levhaların önünde, yağ dişlilerinin dış arka köşesinde (par.36d(5)): solda iki pencereli dayama
#     pedalı, sağda dayama pedalı ve mandal kollu ön ayak ateş pedalı (kablosu sağ muylu yatağına);
#   orta: kontak halkası, beşiğin arkasında arka kablo pedal kutusu, ateş biçimi kolu ve arka ayak ateş pedalı, menteşeli
#     iki platform levhası açık; platform delikleri dokuda;
#   şasi: arka uçta indirilmiş namlu desteği ve kolu, sol arkada priz/bağlantı kutusu, önde akü kutusu, priz, emniyet
#     anahtarı, tampon, çeki oku ve emniyet zincirleri; her tekerlekte karşı ağırlık silindiri (öndekiler öne doğru kalkık,
#     arkadakiler alçakta ortaya doğru); kriko ve cırcırlı iki tesviye vidası; yan kol uçlarında tarak sandıkları.
# Boya: TM 9-235 par.70: "ENAMEL, synthetic, olive-drab, lusterless" (oyunun Bofors ve M2'si gibi zeytin yeşili:
# structures.ts GUN_PAINT); nişan aletleri boyanmaz (karartılmış çelik). Astar "PRIMER, synthetic, rust inhibiting" (rengi
# belgede yok; kırmızı oksit varsayıldı).
# Parçalar:
#   base: şasi kirişleri, travers kirişleri, delikli güverteler, alt kundak tamburu ve dişli çemberi, tesviye vidaları,
#         dingiller ve kolları, frenler, tekerlekler, karşı ağırlık silindirleri, tampon, çeki oku, halka, zincirler, akü,
#         priz, kutular, namlu desteği, yan kollar, gerdirmeler, pabuçlar, tarak sandıkları, boş taraklar, boş kovanlar;
#   yaw: döner tabla, platform ve menteşeli levhalar, yanaklar ve muylu yatakları, dişli kutuları, kranklar, yağ dişlileri,
#        gösterge, sınır anahtarı, oturaklar, pedallar, kablolar, kontak halkası, yan pinyonlar, denge silindiri, el tutamağı;
#   pitch: beşik, kapak levhaları, mandallar, ön döküm, muylular, yükseliş yayı, zincir kulağı, nişangâh kolları ve
#          nişangâhlar; mekanizma kutusu, şarjör kutusu, tarak tablası ve dolu tarak, burç, geri getirici;
#   recoil: namlu (kızak yüzeyi, sade ağız, yiv);
#   la0/lb0: denge silindirinin döner kılavuzu / beşikteki kulaktan gelen çubuk ve zincir (zincir yükselişte silindire girer).
import random
from toplar_kit import *

BOYA = 0x5A5C38        # zeytin yeşili (TM 9-235 par.70; oyunun ABD topları: structures.ts GUN_PAINT od)
PRIMER = 0x7A4632      # kırmızı oksit astar (TM par.70'teki "rust inhibiting" astar; rengi belgesiz, tahmin)
WEAR = 1.0             # sahada yıpranmış
DUST = 0x958B74        # açık gri-kahve toz
MUD = 0x54483A
PITCH = (0.0, 1.12, -0.17)
TIP = (0.0, 0.06, 2.32)
ELEV = (-5.0, 90.0)    # el krankıyla −5…+90° (TM par.4)
BEVEL = 0.006
SOOT = 0.5
LOD_TRIS = (19000, 3400)

TY, TZ = PITCH[1], PITCH[2]
BY = 0.06              # namlu ekseni muylunun üstünde (beşik ekseninde dy)
D = 0x2E3133           # koyu çelik
PROJ = 0x4E5233        # mermi: zeytin yeşili (TM 9-1901, 1944: yüksek patlayıcı mermi zeytin yeşili)
FUZE = 0x9A968C        # M56 tapası
GLAND = 0x3A3C3E
SM_I, SM_O = 0.43, 0.53        # şasi kirişlerinin iç ve dış yüzü (|x|)
DECK = 0.30                    # kiriş üstü; güverte 0.30–0.31
HUB_Y, HUB_Z, TRACK = 0.40, 1.525, 0.7365
TYRE_R, TYRE_W = 0.36, 0.14
PF0, PF1 = 0.50, 0.53          # platform altı, üstü
CH0, CH1 = 0.255, 0.30         # yanak iç, dış yüzü (|x|)
CR = 0.165                     # beşiğin dış yarı eni
EQX, EQY, EQZ0, EQZ1, EQR = 0.205, 0.68, 0.25, 1.12, 0.066  # denge silindiri (Ø0,13: şekil 27'de namlunun ~1,4 katı)
LUG_DZ = -0.44                 # zincir kulağı: muylunun 0,44 m arkasında, muylu hizasında (beşikte)
ARC_R, ARC_X = 0.355, (-0.215, -0.19)   # yükseliş yayı diş ucu yarıçapı, x aralığı
PIN_PHI = -45.0                # yükseliş pinyonu (kit açısı: 0 arka, 90 üst)
RY = -0.075                    # geri getirici ekseni (beşikte dy): namlu ekseninin 0,135 m altında (TM şekil 5)
CRANK_Y, CRANK_X = 0.98, 0.53  # krank mili yüksekliği, krank göbeği (|x|) (TM şekil 30)
SEAT_X, SEAT_Z = 0.72, -0.68   # oturak ortası (|x|, z): platformun arka kanatlarında (TM şekil 30)
DECKS = ((-1.45, -0.80), (0.80, 1.78))   # şasi güverteleri (z aralığı; x ±SM_O)


def deck_holes(z0, z1):
    """Güverte deliklerinin merkezleri (x, z): şaşırtmalı sıralar, 9,5 cm arayla, sıralar 8,2 cm (TM şekil 36, 41, 47)."""
    out = []
    row = 0
    z = z0 + 0.05
    while z < z1 - 0.04:
        x = -SM_O + 0.05 + (0.0 if row % 2 == 0 else 0.0475)
        while x < SM_O - 0.045:
            out.append((x, z))
            x += 0.095
        z += 0.082
        row += 1
    return out

# ---------------------------------------------------------------- pah sınırı
# Küçük geometrik pah UV'yi ufalıyordu (her pah şeridi ve köşe üçgeni ayrı ada; 17 bin ada, doluluk %23). Pişirme her kenara
# zaten BEVEL yarıçaplı yuvarlak normal veriyor: BEV_MIN'den küçük pah atılır. Kitin kendi içindeki çağrılar etkilenmez.
import toplar_kit as _K
BEV_MIN = 0.0045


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


def pip(x, y, poly):
    """Nokta çokgenin içinde mi (sarım sayısı)."""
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


def lathe_sec(g, c, axis, prof, n, parts, col=None, cls=PAINT, pat=None, lvl=None, wc=None):
    """Kitin lathe'i gibi (kutupsuz açık profil), ama çevre `parts` ayrı yaya bölünür: her yay ayrı UV adası olur (ince
    halkanın tek adası kutusunu boş bırakıyordu). Yüz yönü profilden: (dr, dt) adımının sağı, (dt, −dr), dışarısıdır."""
    M = Tr(*c) @ _K._axis(axis)
    per = max(1, n // parts)
    da = 2 * math.pi / parts
    for s in range(parts):
        bm = bmesh.new()
        a0 = da * s
        rings = [[bm.verts.new((r * math.cos(a0 + da * k / per), r * math.sin(a0 + da * k / per), t)) for k in range(per + 1)]
                 for (r, t) in prof]
        for i in range(len(prof) - 1):
            (r0, t0), (r1, t1) = prof[i], prof[i + 1]
            for k in range(per):
                f = bm.faces.new((rings[i][k], rings[i][k + 1], rings[i + 1][k + 1], rings[i + 1][k]))
                f.normal_update()
                am = a0 + da * (k + 0.5) / per
                if f.normal.dot(Vector(((t1 - t0) * math.cos(am), (t1 - t0) * math.sin(am), -(r1 - r0)))) < 0:
                    f.normal_flip()
        bmesh.ops.transform(bm, matrix=M, verts=bm.verts)
        g.put(bm, col, cls, pat, wc, lvl)


def ring_gear(g, y0, y1, rin, rb, R, teeth, parts=8, col=STEEL_C, cls=STEEL, lvl=1):
    """Dış dişli çember (yan çevirme): üst yüz ve dişli dış duvar tek parça, `parts` yaya bölünmüş (kitin kutu dişleri her
    biri ayrı UV adası oluyordu: 1.150 ada). Alt yüz ve iç duvar yok: tamburun üstünde, döner tablanın altında gizli.
    Açı a: (x, z) = (r sin a, r cos a)."""
    tw = 2 * math.pi * R / teeth * 0.5
    per = teeth // parts
    P = lambda r, a: (r * math.sin(a), r * math.cos(a))
    for s in range(parts):
        th0, th1 = 2 * math.pi * s / parts, 2 * math.pi * (s + 1) / parts
        outer = [P(rb, th0)]
        for k in range(s * per, (s + 1) * per):
            a = 2 * math.pi * (k + 0.5) / teeth
            dr, dt = tw / 2 / rb, tw / 2 / R
            outer += [P(rb, a - dr), P(R, a - dt), P(R, a + dt), P(rb, a + dr)]
        outer.append(P(rb, th1))
        inner = [P(rin, th1 + (th0 - th1) * k / per) for k in range(per + 1)]
        poly = outer + inner
        bm = bmesh.new()
        T = [bm.verts.new((p[0], y1, p[1])) for p in poly]
        for tr in tessellate_polygon([[Vector((p[0], p[1], 0)) for p in poly]]):
            f = bm.faces.new((T[tr[0]], T[tr[1]], T[tr[2]]))
            f.normal_update()
            if f.normal.y < 0:
                f.normal_flip()
        Bt = [bm.verts.new((p[0], y0, p[1])) for p in outer]
        for i in range(len(outer) - 1):
            (xa, za), (xb, zb) = outer[i], outer[i + 1]
            if math.hypot(xb - xa, zb - za) < 1e-6:
                continue
            f = bm.faces.new((T[i], T[i + 1], Bt[i + 1], Bt[i]))
            f.normal_update()
            mx, mz = (xa + xb) / 2 + f.normal.x * 1e-4, (za + zb) / 2 + f.normal.z * 1e-4
            if pip(mx, mz, poly):
                f.normal_flip()
        g.put(bm, col, cls, lvl=lvl)


def rounded(pts, rho):
    """Çokgen çizginin iç köşelerini yuvarlar (boru büküm yeri): her köşe üç noktaya."""
    P = [Vector(p) for p in pts]
    out = [P[0]]
    for i in range(1, len(P) - 1):
        a, b, c = P[i - 1], P[i], P[i + 1]
        u1, u2 = (b - a), (c - b)
        r = min(rho, u1.length * 0.45, u2.length * 0.45)
        u1.normalize()
        u2.normalize()
        out += [b - u1 * r, b + (u2 - u1) * (r * 0.29), b + u2 * r]
    out.append(P[-1])
    return out


def lerp(a, b, t):
    return a + (b - a) * t


# ---------------------------------------------------------------- yardımcılar
def nut(g, c, normal, s, h=None, col=None, cls=PAINT, washer=False, lvl=2):
    """Altıgen somun ya da cıvata başı (hafif): c yüzeyde, normal dışa; s anahtar ağzı. Pahsız (pah şeritleri somun başına
    ~8 UV adası ekliyordu; kenar yuvarlağı pişirmede), pul yalnız istenince."""
    h = h or s * 0.55
    base = h * 0.24 if washer else 0.0
    with g.at(Tr(*c) @ frame(normal)):
        if washer:
            cyl(g, (0, 0, base / 2), s * 0.82, base, 'z', col, cls, n=10, lvl=lvl)
        cyl(g, (0, 0, base + h / 2), s / math.sqrt(3), h, 'z', col, cls, n=6, lvl=lvl)


def nut_ring(g, c, axis, R, n, s, col=None, cls=PAINT, a0=0.0, lvl=2, washer=False):
    M = Tr(*c) @ frame(axis)
    nrm = tuple(M.to_3x3() @ Vector((0, 0, 1)))
    for k in range(n):
        a = a0 + 2 * math.pi * k / n
        nut(g, tuple(M @ Vector((R * math.cos(a), R * math.sin(a), 0))), nrm, s, col=col, cls=cls, washer=washer, lvl=lvl)


def nut_line(g, p0, p1, n, normal, s, col=None, cls=PAINT, lvl=2, washer=False):
    p0, p1 = Vector(p0), Vector(p1)
    for k in range(n):
        nut(g, tuple(p0.lerp(p1, k / max(1, n - 1))), normal, s, col=col, cls=cls, washer=washer, lvl=lvl)


def rv(g, c, normal, r, col=None, cls=PAINT, lvl=2):
    """Yuvarlak başlı perçin (6 kenar). Basık profil: bütün yüzler eksenden 45°'den az sapar, perçin tek UV adası olur."""
    lathe(g, (0, 0, 0), 'z', [(r, 0.0), (r * 0.75, r * 0.25), (0.0, r * 0.44)], col, cls, n=6, M=Tr(*c) @ frame(normal), lvl=lvl)


def rv_line(g, p0, p1, n, normal, r, col=None, cls=PAINT, lvl=2):
    p0, p1 = Vector(p0), Vector(p1)
    for k in range(n):
        rv(g, tuple(p0.lerp(p1, k / max(1, n - 1))), normal, r, col, cls, lvl)


class Drop:
    """Kitin biçimini kurar, verilen yönlere bakan düz yüzlerini atarak ekler (levhanın altında kalan gizli yüzler: AO'su kara,
    seyreltmede açığa çıkıyordu; aa76)."""

    def __init__(self, g, *dirs):
        self._g, self._dirs = g, [Vector(d) for d in dirs]

    def __getattr__(self, name):
        return getattr(self._g, name)

    def put(self, bm, *a, **k):
        bm.normal_update()
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if any(f.normal.dot(d) > 0.95 for d in self._dirs)], context='FACES')
        self._g.put(bm, *a, **k)


class DropIf:
    """Drop gibi; pred(normal, merkez) (dünya ekseninde) doğru olan yüzler atılır."""

    def __init__(self, g, pred):
        self._g, self._pred = g, pred

    def __getattr__(self, name):
        return getattr(self._g, name)

    def put(self, bm, *a, **k):
        bm.normal_update()
        M = self._g.Ms[-1]
        R = M.to_3x3()
        dead = [f for f in bm.faces if self._pred((R @ f.normal).normalized(), M @ f.calc_center_median())]
        bmesh.ops.delete(bm, geom=dead, context='FACES')
        self._g.put(bm, *a, **k)


UP, DOWN = (0, 1, 0), (0, -1, 0)


def band(g, pts, y0, y1, col=None, cls=PAINT, lvl=None):
    """Tek yüzlü dik etek: (x, z) çizgisi boyunca y0..y1, yüzler dışa bakar."""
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
    """Üstü açık ince duvarlı kutu: dış kabuk ve iç astar ayrı adalar (aa76)."""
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


def deck(g, outline, holes, y, t, col=None, cls=PAINT, pat=None, lvl=None, walls=True):
    """Delikli güverte: tek yüzlü üst (y'de, yukarı bakar), deliklerin içe bakan duvarları (walls) ve dış kenar eteği (t
    derinlikte). Alt yüz yok (kamera hep üstte; ince kapalı levha seyreltmede çöküyordu). outline, holes: (x, z) noktaları."""
    bm = bmesh.new()
    loops = [outline] + list(holes)
    tris = tessellate_polygon([[Vector((p[0], p[1], 0)) for p in lp] for lp in loops])
    allp = [p for lp in loops for p in lp]
    T = [bm.verts.new((p[0], y, p[1])) for p in allp]
    B = [bm.verts.new((p[0], y - t, p[1])) for p in allp]
    for tr in tris:
        try:
            f = bm.faces.new((T[tr[0]], T[tr[1]], T[tr[2]]))
        except ValueError:
            continue
        f.normal_update()
        if f.normal.y < 0:
            f.normal_flip()
    off = 0
    for li, lp in enumerate(loops):
        k = len(lp)
        if li > 0 and not walls:
            off += k
            continue
        cx = sum(p[0] for p in lp) / k
        cz = sum(p[1] for p in lp) / k
        for i in range(k):
            j = (i + 1) % k
            f = bm.faces.new((T[off + i], T[off + j], B[off + j], B[off + i]))
            f.normal_update()
            c = f.calc_center_median()
            out = f.normal.x * (c.x - cx) + f.normal.z * (c.z - cz) > 0
            if (li == 0) != out:
                f.normal_flip()
        off += k
    g.put(bm, col, cls, pat, lvl=lvl)


def sheet(g, P0, U, V, t, col=None, cls=PAINT, pat=None, lvl=None, rim=True):
    """İnce sac: P0 + aU + bV dikdörtgeni, kalınlık t (N = U×V boyunca). Ön ve arka yüz ayrı adalar (seyreltme birleştiremez),
    kenar şeridi ön adada."""
    P0, U, V = Vector(P0), Vector(U), Vector(V)
    N = U.cross(V).normalized()
    h = N * (t / 2)
    c = [P0, P0 + U, P0 + U + V, P0 + V]
    mid = P0 + (U + V) / 2
    bm = bmesh.new()
    F = [bm.verts.new(p + h) for p in c]
    f = bm.faces.new(F)
    f.normal_update()
    if f.normal.dot(N) < 0:
        f.normal_flip()
    if rim:
        Bk = [bm.verts.new(p - h) for p in c]
        for i in range(4):
            j = (i + 1) % 4
            e = bm.faces.new((F[i], F[j], Bk[j], Bk[i]))
            e.normal_update()
            if e.normal.dot((c[i] + c[j]) / 2 - mid) < 0:
                e.normal_flip()
    g.put(bm, col, cls, pat, lvl=lvl)
    bm = bmesh.new()
    f = bm.faces.new([bm.verts.new(p - h) for p in c])
    f.normal_update()
    if f.normal.dot(N) > 0:
        f.normal_flip()
    g.put(bm, col, cls, pat, lvl=lvl)


def plate2s(g, outline, holes, t, M, col=None, cls=PAINT, pat=None, lvl=None):
    """İnce delikli sac: ön yüz, kenar ve delik duvarları bir ada, arka yüz ayrı ada (seyreltme ikisini birleştirip sacı
    yok edemez; aa76 dersi). outline, holes: yerel (x, y); kalınlık yerel z boyunca ±t/2; M yerel dönüşüm."""
    loops = [outline] + list(holes)
    tris = tessellate_polygon([[Vector((p[0], p[1], 0)) for p in lp] for lp in loops])
    allp = [p for lp in loops for p in lp]
    for side in (1, -1):
        bm = bmesh.new()
        T = [bm.verts.new((p[0], p[1], side * t / 2)) for p in allp]
        for tr in tris:
            try:
                f = bm.faces.new((T[tr[0]], T[tr[1]], T[tr[2]]))
            except ValueError:
                continue
            f.normal_update()
            if f.normal.z * side < 0:
                f.normal_flip()
        if side > 0:
            B = [bm.verts.new((p[0], p[1], -t / 2)) for p in allp]
            off = 0
            for li, lp in enumerate(loops):
                k = len(lp)
                cx = sum(p[0] for p in lp) / k
                cy = sum(p[1] for p in lp) / k
                for i in range(k):
                    j = (i + 1) % k
                    f = bm.faces.new((T[off + i], T[off + j], B[off + j], B[off + i]))
                    f.normal_update()
                    c = f.calc_center_median()
                    out = f.normal.x * (c.x - cx) + f.normal.y * (c.y - cy) > 0
                    if (li == 0) != out:
                        f.normal_flip()
                off += k
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-7)
        bmesh.ops.transform(bm, matrix=M, verts=bm.verts)
        g.put(bm, col, cls, pat, lvl=lvl)


def tag1(g, c, normal, up, w, h, col=0xA8AAA6, cls=BRIGHT):
    """Künye: levha düzey 1, köşelerinde hafif perçinler (düzey 2)."""
    tag(g, c, normal, up, w, h, col=col, cls=cls, rivets=False, lvl=1)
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
    """Muylu ekseni çevresinde açı (derece; 0 arka, 90 üst, 180 ön, 270 alt) → (z, y) göreli."""
    p = math.radians(ph)
    return (-R * math.cos(p), R * math.sin(p))


def chain(g, pts, pitch=0.032, w=0.022, r=0.0042, col=STEEL_C, cls=STEEL, lvl=None, n=8, m=4, start=0.0):
    """Baklalı zincir: çokgen çizgi boyunca oval baklalar, birbirine dik sırayla. start: ilk baklanın çizgi üstündeki yeri."""
    P = [Vector(p) for p in pts]
    segs = [(P[i], P[i + 1]) for i in range(len(P) - 1)]
    total = sum((b - a).length for a, b in segs)
    R = w / 2
    sx = (pitch / 2 + r) / R
    s = start + pitch / 2
    k = 0
    while s < total - pitch * 0.2:
        acc = 0.0
        for a, b in segs:
            L = (b - a).length
            if acc + L >= s:
                t = (b - a).normalized()
                c = a + t * (s - acc)
                break
            acc += L
        side = t.cross(Vector((0, 1, 0)))
        if side.length < 1e-4:
            side = t.cross(Vector((1, 0, 0)))
        side.normalize()
        up = side.cross(t).normalized()
        zax = side if k % 2 == 0 else up
        yax = zax.cross(t).normalized()
        Mx = Matrix.Identity(4)
        for i in range(3):
            Mx[i][0], Mx[i][1], Mx[i][2] = t[i], yax[i], zax[i]
        torus(g, (0, 0, 0), 'z', R, r, col, cls, n=n, m=m, M=Tr(*c) @ Mx @ Sc(sx, 1, 1), lvl=lvl)
        s += pitch
        k += 1


def clip_strip(g, L, yt, yl, yf, pitch, rounds, lvl=None, inner=False):
    """Tarak şeridi (TM şekil 173): yt'de ağın üst yüzü, z 0.004 ve 0.040'ta iki kenar yl'ye iner, her fişekte yaylı tırnak
    yf'ye uzanır; x −0.025..L+0.025. Tek yüzlü kabuk (dışa bakan yüzler; inner: kenarların iç yüzleri de): kutu kenar ve
    tırnaklar tarak başına ~120 UV adasıydı."""
    x0, x1, za, zb = -0.025, L + 0.025, 0.004, 0.040
    comb = [(x0, yt), (x1, yt), (x1, yl)]
    for k in range(rounds - 1, -1, -1):
        xc = k * pitch
        comb += [(xc + 0.013, yl), (xc + 0.013, yf), (xc - 0.013, yf), (xc - 0.013, yl)]
    comb.append((x0, yl))
    tris = tessellate_polygon([[Vector((p[0], p[1], 0)) for p in comb]])
    sides = [(za, -1), (zb, 1)]
    if inner:
        sides += [(za + 0.0025, 1), (zb - 0.0025, -1)]
    for z, sg in sides:
        bm = bmesh.new()
        T = [bm.verts.new((p[0], p[1], z)) for p in comb]
        for tr in tris:
            f = bm.faces.new((T[tr[0]], T[tr[1]], T[tr[2]]))
            f.normal_update()
            if f.normal.z * sg < 0:
                f.normal_flip()
        g.put(bm, STEEL_C, STEEL, lvl=lvl)
    # ağın üstü ve iki uç
    bm = bmesh.new()
    q = [((x0, yt, za), (x1, yt, za), (x1, yt, zb), (x0, yt, zb), (0, -1 if inner else 1, 0)),   # ters tarakta ağın içi görünür
         ((x0, yl, za), (x0, yt, za), (x0, yt, zb), (x0, yl, zb), (-1, 0, 0)),
         ((x1, yl, za), (x1, yt, za), (x1, yt, zb), (x1, yl, zb), (1, 0, 0))]
    for a, b, c, d, nv in q:
        f = bm.faces.new([bm.verts.new(v) for v in (a, b, c, d)])
        f.normal_update()
        if f.normal.dot(Vector(nv)) < 0:
            f.normal_flip()
    g.put(bm, STEEL_C, STEEL, lvl=lvl)


def round37(g, p, d, n=10, lvl=None, cheap=False):
    """37 mm M54 yüksek patlayıcı izli fişek, M56 tapalı: kovan (yarı kenarlı, omuzlu), bakır şerit, mermi, tapa; p kovan dibi."""
    M, _ = look(p, Vector(p) + Vector(d))
    with g.at(M):
        if cheap:
            case = [(0.0, 0.0), (0.0275, 0.0), (0.0275, 0.007), (0.0258, 0.012), (0.0252, 0.15), (0.0208, 0.18), (0.0205, 0.222), (0.0188, 0.222)]
        else:
            case = [(0.0, 0.0), (0.0275, 0.0), (0.0275, 0.006), (0.0236, 0.008), (0.0236, 0.011), (0.026, 0.013), (0.0252, 0.15),
                    (0.0212, 0.178), (0.0205, 0.222), (0.0188, 0.222)]
        lathe(g, (0, 0, 0), 'z', case, BRASS_C, BRASS, n=n, lvl=lvl)
        if not cheap:
            cyl(g, (0, 0, 0.232), 0.0192, 0.012, 'z', COPPER_C, COPPER, n=n, lvl=lvl, caps=False)
        proj = [(0.0182, 0.2215), (0.0185, 0.226), (0.0185, 0.262), (0.0172, 0.276), (0.0148, 0.288), (0.0118, 0.297), (0.0, 0.297)]
        lathe(g, (0, 0, 0), 'z', proj, PROJ, PAINT, n=n, lvl=lvl)
        fz = [(0.0118, 0.2965), (0.0106, 0.304), (0.0082, 0.313), (0.0052, 0.321), (0.0, 0.325)]
        lathe(g, (0, 0, 0), 'z', fz, FUZE, BRIGHT, n=max(8, n - 2), lvl=lvl)


def clip37(g, M, rounds=10, n=10, lvl=None, cheap=False):
    """10'luk tarak (TM şekil 173): U kesitli şerit, her fişeğe yaylı tırnak ve perçin; fişekler şeridin altında, dipleri
    şeride bitişik. M yerel çatı: x tarak boyunca, y şeridin yukarısı, z fişeğin dipten uca yönü; ilk fişek x = 0'da."""
    pitch = 0.055
    L = pitch * 9
    with g.at(M):
        for k in range(rounds):
            round37(g, (k * pitch, 0, 0), (0, 0, 1), n=n, lvl=lvl, cheap=cheap)
        y0 = 0.0262
        # şerit: üst ağ, iki kenar ve fişek başına yaylı tırnak (kenarın dişleri) tek kabuk
        clip_strip(g, L, y0 + 0.012, y0 - 0.002, y0 - 0.006, pitch, rounds, lvl)
        with g.lvl(2):
            for k in range(rounds):
                rv(g, (k * pitch, y0 + 0.012, 0.022), (0, 1, 0), 0.003, STEEL_C, STEEL)


def empty_clip(g, M, lvl=None):
    """Boş tarak (yerde): şerit ve tırnaklar."""
    pitch = 0.055
    L = pitch * 9
    with g.at(M):
        # ters yatmış şerit: ağ yerde, kenarlar ve tırnaklar yukarı (iç yüzler de görünür)
        with g.at(Tr(0, 0.0, 0.044) @ Rx(math.pi)):
            clip_strip(g, L, -0.004, -0.014, -0.020, pitch, 10, lvl, inner=True)


def case_spent(g, p, d, lvl=None):
    """Boş kovan (yerde, yatık)."""
    M, _ = look(p, Vector(p) + Vector(d))
    with g.at(M):
        lathe(g, (0, 0, 0), 'z', [(0.0, 0.0), (0.0275, 0.0), (0.0275, 0.007), (0.0258, 0.012), (0.0252, 0.15), (0.0208, 0.18),
                                  (0.0205, 0.222), (0.0185, 0.222), (0.0185, 0.19), (0.0, 0.19)], BRASS_C, BRASS, n=8, lvl=lvl)


def frame_of(xax, yax, zax, c):
    M = Matrix.Identity(4)
    for i in range(3):
        M[i][0], M[i][1], M[i][2] = xax[i], yax[i], zax[i]
    return Tr(*c) @ M


def cull_hidden(g, tol=0.0012, ground=0.0015):
    """Gizli yüzleri atar (pişirmede kara kalır, seyreltmede açığa çıkar, UV'de boşuna ada olur): (a) aynı parçada ters
    normalli ve aynı düzlemdeki daha büyük yüz(ler)in içinde kalan yüz (somunun, kutunun, kulağın levhaya oturan tabanı);
    (b) temelde yere bakan, yerdeki yüz (sandık, pabuç, kiriş altı). Döndürür: atılan yüz sayısı."""
    import numpy as np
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
    q = lambda v: int(round(v * 40))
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
    link(g)
    print('GIZLI yuz atildi', cull_hidden(g))


# ================================================================ taban: şasi, yürüyüş takımı, yan kollar, mühimmat
def base(g):
    # Düzeyler: uzak görünüş (LOD_TRIS[1] ≈ 3.400 üçgen) yalnız düzey 0'dan tek oranla seyreltilir. Düzey 0'da ince iş
    # (silindirler, kollar, borular, küçük kutular) bütçeyi yiyip şasiyi, tekerlekleri ve sandıkları parçalıyordu (oran 0,085):
    # düzey 0 yalnız siluet; ayrıntı düzey 1 (orta görünüşte kalır).
    with g.part('base'):
        chassis(g)
        bottom_carriage(g)
        for sz in (1, -1):
            for sx in (1, -1):
                running_gear(g, sx, sz)
        with g.lvl(1):
            counterpoise(g)
        front_end(g)
        rear_end(g)
        for sx in (1, -1):
            outrigger(g, sx)
        ground_ammo(g)


def chassis(g):
    """İki balık sırtı kiriş (ortada yere oturur), travers kirişleri, delikli güverteler."""
    prof = [(-1.90, 0.12), (-1.22, 0.12), (-0.62, 0.0), (0.62, 0.0), (1.22, 0.12), (1.86, 0.12), (1.86, DECK), (1.80, DECK),
            (0.80, DECK), (-0.80, DECK), (-1.45, DECK), (-1.90, DECK)]

    def covered(n, c):
        return n.y > 0.95 and (0.79 < c.z < 1.81 or -1.46 < c.z < -0.79)

    for sx in (1, -1):
        holes = []
        for zc, yc, r in ((0.95, 0.183, 0.042), (-0.95, 0.183, 0.042), (0.32, 0.15, 0.054), (-0.32, 0.15, 0.054),
                          (1.64, 0.21, 0.035), (-1.64, 0.21, 0.035)):
            holes.append(circle(zc, yc, r, 14))
        a0, a1 = sorted((sx * SM_I, sx * SM_O))
        plate(DropIf(g, covered), prof, holes, a0, a1, 'zy')   # pahsız: pah şeritleri UV'de uzun boş adalar oluyordu (kenar yuvarlağı pişirmede)
        # üst ve alt kenar dudakları (preste kıvrılmış flanş)
        with g.lvl(1):
            for xa, xb in ((SM_O, SM_O + 0.012), (SM_I - 0.012, SM_I)):
                xa_, xb_ = sorted((sx * xa, sx * xb))
                edge_band(g, [(-1.90, DECK - 0.006), (1.86, DECK - 0.006)], xa_, xb_, 0.012)
                edge_band(g, [(-1.90, 0.126), (-1.22, 0.126), (-0.62, 0.006), (0.62, 0.006), (1.22, 0.126), (1.86, 0.126)], xa_, xb_, 0.012)
        # deliklerin çevresinde kıvrık kenar (dış yüzde)
        with g.lvl(1):
            for zc, yc, r in ((0.95, 0.183, 0.042), (-0.95, 0.183, 0.042), (0.32, 0.15, 0.054), (-0.32, 0.15, 0.054)):
                torus(g, (sx * (SM_O + 0.002), yc, zc), 'x', r + 0.006, 0.005, None, PAINT, n=14, m=4)
    # travers kirişleri: tambur altında (z ±0.50), tesviye vidası altında (±0.70), uçlarda
    for z in (0.50, -0.50):
        boxr(g, -SM_I, SM_I, 0.10, DECK, z - 0.05, z + 0.05)
    for z in (0.70, -0.70):
        boxr(g, -SM_I, SM_I, 0.12, 0.22, z - 0.05, z + 0.05)
    boxr(g, -SM_I, SM_I, 0.12, DECK, -1.90, -1.82)
    boxr(g, -SM_I, SM_I, 0.12, DECK, 1.78, 1.86)
    # güverteler: şaşırtmalı yuvarlak delikler (TM şekil 36, 41, 47) dokuda (paint, deck_holes): geometrideki 140 delik uzak
    # görünüşte güverteyi parçalıyordu, oyunda da alttaki güneşli zemin deliklerden açık benek olarak görünürdü
    for (z0, z1) in DECKS:
        out = [(-SM_O, z0), (SM_O, z0), (SM_O, z1), (-SM_O, z1)]
        deck(g, out, [], DECK + 0.01, 0.01)
        with g.lvl(2):
            for x in (-SM_O + 0.02, SM_O - 0.02):
                for zz in (z0 + 0.03, (z0 + z1) / 2, z1 - 0.03):
                    nut(g, (x, DECK + 0.01, zz), UP, 0.016, washer=False)
    # kiriş uçlarında kapak levhaları ve kaldırma halkaları
    for sx in (1, -1):
        for z in (-1.905, 1.865):
            boxr(g, sx * SM_I - 0.004 * sx, sx * SM_O + 0.004 * sx, 0.115, DECK + 0.004, z - 0.004, z + 0.004, bev=0.002)
    with g.lvl(1):
        for sx in (1, -1):
            for z in (-1.75, 1.72):
                torus(g, (sx * (SM_O + 0.012), 0.255, z), 'x', 0.03, 0.007, n=12, m=5)   # boyalı
                box(g, (sx * (SM_O + 0.006), 0.255, z), (0.012, 0.03, 0.05), bev=0.002)


def bottom_carriage(g):
    """Alt kundak: şasiye oturan tambur (Ø1,1 m), üstünde yan çevirme dişli çemberi; iki tesviye vidası (cırcır anahtarlı) ve
    düzeçleri (TM şekil 47)."""
    lathe_sec(g, (0, 0, 0), 'y', [(0.585, DECK), (0.585, 0.325), (0.556, 0.325), (0.552, 0.40)], 48, 16)
    ring_gear(g, 0.40, 0.44, 0.495, 0.553, 0.565, 72)
    nut_ring(g, (0, 0.325, 0), 'y', 0.571, 18, 0.018, lvl=2)
    with g.lvl(1):
        for k in range(12):
            a = 2 * math.pi * (k + 0.5) / 12
            box(g, (0.5705 * math.sin(a), 0.3575, 0.5705 * math.cos(a)), (0.012, 0.065, 0.029), M=Ry(a), bev=0.003)
    for sz in (1, -1):
        with g.lvl(1):   # uzak görünüşte yok (düzey 0 yalnız siluet: uzak görünüşün tek oranlı seyreltmesi ince işi parçalıyordu)
            leveling_screw(g, sz)


def leveling_screw(g, sz):
    """Tesviye vidası: travers kirişinde gövde ve üçgen kulaklar, flanş, cırcırlı anahtar, düzeç."""
    z = sz * 0.70
    # vida gövdesi: travers kirişinde, üçgen kulaklarla
    lathe(g, (0, 0, z), 'y', [(0.0, 0.22), (0.10, 0.22), (0.10, 0.235), (0.078, 0.245), (0.075, 0.33), (0.0, 0.33)], n=20)
    box(g, (0, 0.3375, z), (0.17, 0.015, 0.17), bev=0.004)
    nut_ring(g, (0, 0.345, z), 'y', 0.085, 4, 0.018, a0=math.pi / 4, lvl=2)
    cyl(g, (0, 0.35, z), 0.045, 0.012, 'y', BRIGHT_C, BRIGHT, n=16, pat=P_THREAD)
    for sx in (1, -1):
        prism(g, [(sx * 0.07, 0.22), (sx * 0.20, 0.22), (sx * 0.07, 0.32)], z - 0.006, z + 0.006, 'xy', bev=0.002)
    # tamburdan vidaya kulak
    boxr(g, -0.04, 0.04, 0.345, 0.37, min(sz * 0.56, sz * 0.66), max(sz * 0.56, sz * 0.66), bev=0.004)
    # cırcırlı anahtar (vidanın başında, yatık)
    cyl(g, (0, 0.368, z), 0.036, 0.02, 'y', STEEL_C, STEEL, n=16, bev=0.003)
    a = 0.6 if sz > 0 else 2.4
    box(g, (0.13 * math.cos(a), 0.37, z + 0.13 * math.sin(a)), (0.20, 0.014, 0.03), STEEL_C, STEEL, M=Ry(-a), bev=0.004)
    cyl(g, (0.24 * math.cos(a), 0.37, z + 0.24 * math.sin(a)), 0.014, 0.024, 'y', BLACK_C, BLACK, n=10)
    # düzeç: kapaklı kutu, cam tüp
    xv = 0.24
    boxr(g, xv - 0.03, xv + 0.03, 0.22, 0.33, z - 0.05, z + 0.05, bev=0.004)
    cyl(g, (xv, 0.338, z), 0.01, 0.08, 'z', GLASS_C, GLASS, n=10, lvl=1)
    boxr(g, xv - 0.028, xv - 0.022, 0.33, 0.346, z - 0.05, z + 0.05, STEEL_C, STEEL, lvl=1)
    boxr(g, xv + 0.022, xv + 0.028, 0.33, 0.346, z - 0.05, z + 0.05, STEEL_C, STEEL, lvl=1)
    sheet(g, (xv + 0.03, 0.33, z - 0.05), (0, 0, 0.10), (0.05, 0.035, 0), 0.003, lvl=1)
    g.oil.append(((0, 0.36, z), 0.05))
    grease(g, (0.09, 0.30, z), (1, 0, 0))


def running_gear(g, sx, sz):
    """Dingil, dönen kol, mil, fren, tekerlek (5.50-18, 5 delikli disk, 6 somun)."""
    hz = sz * HUB_Z
    az = sz * 1.36
    hub = (sx * TRACK, HUB_Y, hz)
    # uzak görünüşte (düzey 0) yalnız kol, lastik, disk ve göbek: dingil, yataklar, mil ve fren düzey 1
    if sx > 0:
        with g.lvl(1):
            cylp(g, (-SM_I, 0.18, az), (SM_I, 0.18, az), 0.045, n=16)
            cylp(g, (-0.20, 0.18, az), (0.20, 0.18, az), 0.05, n=16)
    # dış gövdede yatak
    cyl(g, (sx * (SM_O + 0.0225), 0.18, az), 0.07, 0.045, 'x', n=20, bev=0.004, lvl=1)
    nut_ring(g, (sx * (SM_O + 0.045), 0.18, az), (sx, 0, 0), 0.05, 4, 0.016, a0=math.pi / 4, lvl=2)
    # kol: dingilden mile (yukarı ve dışa dönmüş)
    A = Vector((sx * 0.595, 0.18, az))
    B = Vector((sx * 0.595, HUB_Y, hz))
    sweep(g, [A, B], [(-0.045, -0.02), (0.045, -0.02), (0.045, 0.02), (-0.045, 0.02)], up=(1, 0, 0))
    with g.lvl(1):
        cyl(g, tuple(A), 0.055, 0.044, 'x', n=18, bev=0.004)
        cyl(g, tuple(B), 0.045, 0.044, 'x', n=18, bev=0.004)
    with g.lvl(2):
        grease(g, (sx * 0.618, 0.18, az + 0.03 * sz), (sx, 0, 0))
    # mil ve fren
    # mil, fren tablası ve kampanası boyalı (TM par.70: bütün dış yüzler)
    with g.lvl(1):
        cylp(g, (sx * 0.615, HUB_Y, hz), (sx * 0.63, HUB_Y, hz), 0.035, n=14)
        cyl(g, (sx * 0.634, HUB_Y, hz), 0.165, 0.008, 'x', n=28)
        cyl(g, (sx * 0.668, HUB_Y, hz), 0.155, 0.06, 'x', n=28, bev=0.004)
    with g.lvl(1):
        cyl(g, (sx * 0.637, HUB_Y - 0.11, hz - 0.06 * sz), 0.016, 0.02, 'x', GLAND, STEEL, n=8)
        cable(g, (sx * 0.64, HUB_Y - 0.11, hz - 0.06 * sz), (sx * 0.60, 0.20, az + 0.06 * sz), 0.02, 0.006, lvl=1)
    # tekerlek
    cx, cy, cz = hub
    R = TYRE_R
    w = TYRE_W
    prof = [(R * 0.62, -w / 2), (R * 0.93, -w / 2), (R, -w * 0.36), (R, w * 0.36), (R * 0.93, w / 2), (R * 0.62, w / 2)]
    # iç yüzü jantın arkasında: açık; sekiz yay (yanak halkası tek adayken kutusunun yarısı boştu)
    lathe_sec(g, hub, 'x', prof, 32, 8, RUBBER_C, RUBBER, pat=P_TYRE, wc=(cx, cy, cz, R))
    # jant: lastiğin içinde kalan kenarları yok (gizliydi), içe bakan bant
    band_in(g, hub, 0.221, -0.066, 0.066, 28, lvl=1)
    # disk: dışa yakın, 5 büyük delik
    xd0, xd1 = sorted((cx + sx * 0.012, cx + sx * 0.020))
    holes = [circle(cz + 0.145 * math.cos(a), cy + 0.145 * math.sin(a), 0.036, 10)
             for a in (2 * math.pi * k / 5 + 0.3 for k in range(5))]
    plate(g, circle(cz, cy, 0.223, 28), holes, xd0, xd1, 'zy', bev=0.002)
    cyl(g, (cx + sx * 0.038, cy, cz), 0.075, 0.036, 'x', n=20, bev=0.004)
    lathe(g, (cx + sx * 0.056, cy, cz), (sx, 0, 0), [(0.0, 0.0), (0.05, 0.0), (0.048, 0.012), (0.038, 0.024), (0.0, 0.03)], n=18,
          lvl=1)
    with g.lvl(2):
        for k in range(6):
            a = 2 * math.pi * k / 6
            nut(g, (cx + sx * 0.056, cy + 0.06 * math.sin(a), cz + 0.06 * math.cos(a)), (sx, 0, 0), 0.02)   # tekerlekle boyalı


def counterpoise(g):
    """Karşı ağırlık silindirleri (her tekerlekte bir, TM şekil 36): öndekiler (−z) öne doğru kalkık, arkadakiler alçakta
    ortaya doğru; uzun kaldırma borusu, kelepçeler, mafsal kulağı, dingil koluna çubuk."""
    for sx in (1, -1):
        x = sx * 0.595
        for (P0, P1, rod_to) in (((x, 0.28, -1.76), (x, 0.84, -2.66), (x, 0.36, -1.50)),
                                  ((x, 0.29, 1.22), (x, 0.345, 0.42), (x, 0.30, 1.45))):
            P0, P1 = Vector(P0), Vector(P1)
            front = P1.z < 0
            u = (P1 - P0).normalized()
            L = (P1 - P0).length
            # kelepçe bilezikleri profilin içinde (ayrı halka orta görünüşte silinip altındaki kara izi açıyordu)
            bands = [0.3, 0.7] + ([] if front else [1.0 - 0.07 / L])
            prof = [(0.0, 0.0), (0.048, 0.0), (0.055, 0.012), (0.055, 0.035), (0.052, 0.04)]
            for t in bands:
                d = (0.012 if t < 0.9 else 0.01) / L
                prof += [(0.052, t - d), (0.058 if t < 0.9 else 0.059, t - d), (0.058 if t < 0.9 else 0.059, t + d), (0.052, t + d)]
            prof += [(0.052, 0.96), (0.055, 0.965), (0.055, 0.99), (0.045, 1.0), (0.0, 1.0)]
            lathe_seg(g, P0, P1, prof, n=18)
            side = u.cross(Vector((1, 0, 0))).normalized()
            if side.y < 0:
                side = -side
            if front:
                # kaldırma borusu: silindirin üstünde, iki kelepçeyle, ucu lastik kaplı
                h0 = P0 + u * 0.10 + side * 0.075
                h1 = P1 + u * 0.28 + side * 0.075
                cylp(g, h0, h1, 0.018, n=10)
                cyl(g, tuple(h1 - u * 0.05), 0.021, 0.09, u, BLACK_C, RUBBER, n=10, lvl=1)
                for t in (0.25, 0.8):
                    q = P0 + u * (L * t)
                    cylp(g, q - u * 0.01 + side * 0.04, q + u * 0.01 + side * 0.04, 0.012, n=8, lvl=1)
                    box(g, tuple(q + side * 0.062), (0.03, 0.03, 0.03), bev=0.003, lvl=1)
            # mafsal kulağı (kiriş dış yüzünde) ve pim
            bx0, bx1 = sorted((sx * SM_O, sx * 0.548))
            boxr(g, bx0, bx1, P0.y - 0.06, P0.y + 0.03, P0.z - 0.06, P0.z + 0.06, bev=0.004)
            cyl(g, tuple(P0 + u * 0.03), 0.016, 0.13, 'x', STEEL_C, STEEL, n=10)
            # dingil koluna çubuk
            rt = Vector(rod_to)
            cylp(g, P0, rt, 0.014, BRIGHT_C, BRIGHT, n=10)
            cyl(g, tuple(rt), 0.024, 0.05, 'x', n=12)
            with g.lvl(2):
                grease(g, tuple(P0 + side * 0.056), side)
            if not front:
                # arka: silindirin önü kirişteki eyere oturur, kayışla bağlı (kayış bileziği profilde)
                bx0, bx1 = sorted((sx * SM_O, sx * 0.66))
                boxr(g, bx0, bx1, 0.24, 0.296, P1.z + 0.03, P1.z + 0.11, bev=0.004)


def front_end(g):
    """Çeki oku (yerde, halkası yerde), emniyet zincirleri, akü kutusu, priz, emniyet anahtarı, tampon (TM şekil 36)."""
    # çeki oku: iki kollu çatal, tek boru, halka
    for sx in (1, -1):
        cylp(g, (sx * 0.30, 0.21, -1.90), (sx * 0.035, 0.125, -2.74), 0.03, n=12)
        boxr(g, sx * 0.30 - 0.04, sx * 0.30 + 0.04, 0.16, 0.26, -1.96, -1.90, bev=0.004)
        cyl(g, (sx * 0.30, 0.21, -1.93), 0.012, 0.11, 'x', STEEL_C, STEEL, n=8, lvl=1)
    cylp(g, (0, 0.125, -2.70), (0, 0.045, -3.84), 0.034, n=14)
    lathe(g, (0, 0.122, -2.72), 'z', [(0.0, -0.05), (0.05, -0.05), (0.055, 0.0), (0.05, 0.05), (0.0, 0.05)], n=14, lvl=1)
    box(g, (0, 0.03, -3.88), (0.05, 0.04, 0.08), STEEL_C, STEEL, bev=0.006)
    torus(g, (0, 0.019, -3.955), 'y', 0.048, 0.019, STEEL_C, STEEL, n=20, m=8, lvl=1)
    # emniyet zincirleri: oktaki gözlerden yerde kıvrılarak
    for sx in (1, -1):
        eye = Vector((sx * 0.045, 0.07, -3.55))
        torus(g, tuple(eye), 'z', 0.018, 0.006, STEEL_C, STEEL, n=10, m=5, lvl=1)
        pts = [eye + Vector((sx * 0.01, -0.03, 0)), Vector((sx * 0.14, 0.016, -3.50)), Vector((sx * 0.26, 0.016, -3.30)),
               Vector((sx * 0.24, 0.016, -3.05)), Vector((sx * 0.12, 0.016, -2.92))]
        chain(g, pts, pitch=0.036, w=0.024, r=0.0045, lvl=2, n=6)
        hk = Vector((sx * 0.10, 0.012, -2.88))
        torus(g, tuple(hk), 'y', 0.026, 0.007, STEEL_C, STEEL, n=10, m=5, a0=0.0, a1=4.4, lvl=1)
    # emniyet anahtarı (okta), priz (ön traverste), kablo
    with g.lvl(1):
        boxr(g, -0.04, 0.04, 0.155, 0.215, -2.45, -2.33, bev=0.006)
        lever(g, (0.0, 0.215, -2.39), (0.0, 0.27, -2.42), 0.006, knob=0.012, col=None, cls=PAINT)
        cable(g, (0.0, 0.18, -2.33), (0.02, 0.17, -1.92), 0.04, 0.008)
        cyl(g, (-0.18, 0.21, -1.93), 0.038, 0.06, 'z', n=16, bev=0.004)
        lathe(g, (-0.18, 0.21, -1.965), (0, 0, -1), [(0.0, 0.0), (0.04, 0.0), (0.04, 0.015), (0.03, 0.02), (0.0, 0.02)], n=16)
    with g.lvl(2):
        hinge(g, (-0.18, 0.252, -1.955), 'x', 0.006, 0.04, 2)
        pin_chain(g, (-0.14, 0.21, -1.96), (0, 0, -1), L=0.02, r=0.004, chain=0.06)
    # akü kutusu (ön kiriş uçlarına oturan sacta)
    boxr(g, -SM_O, SM_O, DECK, DECK + 0.012, -1.80, -1.50, bev=0.003)
    boxr(g, -0.26, 0.14, DECK + 0.012, 0.53, -1.78, -1.52, bev=0.012)
    boxr(g, -0.27, 0.15, 0.53, 0.545, -1.79, -1.51, bev=0.004)
    with g.lvl(1):
        for x in (-0.20, 0.08):
            boxr(g, x - 0.02, x + 0.02, 0.40, 0.55, -1.795, -1.78)
        boxr(g, -0.07, -0.05, 0.545, 0.56, -1.70, -1.60)
    tag1(g, (-0.06, 0.43, -1.519), (0, 0, 1), (0, 1, 0), 0.09, 0.05)
    # tampon: sol ön kirişin içinde yatay silindir, tampon kolu ve kilit kolu
    with g.lvl(1):
        cylp(g, (0.35, 0.20, -1.78), (0.35, 0.20, -1.47), 0.04, n=16)
        cylp(g, (0.35, 0.20, -1.47), (0.35, 0.20, -1.41), 0.015, BRIGHT_C, BRIGHT, n=10)
        boxr(g, 0.33, SM_I, 0.17, 0.23, -1.80, -1.76, bev=0.003)
        lever(g, (0.40, 0.30, -1.66), (0.40, 0.52, -1.72), 0.011, knob=0.02, col=None, cls=PAINT)
        lever(g, (0.38, 0.30, -1.58), (0.38, 0.40, -1.55), 0.008, knob=0.014, col=None, cls=PAINT)
        boxr(g, 0.375, 0.425, DECK, 0.33, -1.69, -1.63, bev=0.004)


def rear_end(g):
    """Arka uç: indirilmiş namlu desteği (iki borulu A çerçeve, U kelepçe, kol; TM şekil 43), sol arkada kutu (şekil 41)."""
    for sx in (1, -1):
        boxr(g, sx * 0.22 - 0.03, sx * 0.22 + 0.03, DECK, 0.36, 1.77, 1.86, bev=0.004)
    cyl(g, (0, 0.335, 1.81), 0.014, 0.52, 'x', n=10)
    for sx in (1, -1):
        cylp(g, (sx * 0.22, 0.335, 1.80), (sx * 0.10, 0.335, 0.98), 0.024, n=12)
    cylp(g, (-0.20, 0.335, 1.62), (0.20, 0.335, 1.62), 0.018, n=10)
    cylp(g, (-0.115, 0.335, 1.10), (0.115, 0.335, 1.10), 0.018, n=10)
    # U kelepçe: açıklığı ortaya bakar
    lathe(g, (0, 0.38, 0.955), 'x', [(0.052, -0.04), (0.066, -0.04), (0.066, 0.04), (0.052, 0.04)], n=16, closed=True,
          a0=math.radians(200), a1=math.radians(340), lvl=1)
    boxr(g, -0.12, 0.12, 0.312, 0.35, 0.95, 1.00, bev=0.006)
    with g.lvl(1):
        hinge(g, (0, 0.44, 0.96), 'x', 0.008, 0.06, 3)
        cylp(g, (0.055, 0.44, 0.92), (0.055, 0.44, 0.86), 0.007, STEEL_C, STEEL, n=6)
    lever(g, (0.25, 0.335, 1.81), (0.40, 0.33, 1.70), 0.012, knob=0.02, col=None, cls=PAINT, lvl=1)
    # kutu: menteşeli kapak, iki kapaklı priz, zincir
    boxr(g, 0.26, 0.52, DECK + 0.01, 0.60, 1.40, 1.70, bev=0.012)
    boxr(g, 0.255, 0.525, 0.60, 0.615, 1.395, 1.705, bev=0.004)
    with g.lvl(1):
        hinge(g, (0.39, 0.605, 1.71), 'x', 0.007, 0.22, 3)
        for k in range(2):
            z = 1.47 + 0.16 * k
            cyl(g, (0.522, 0.45, z), 0.026, 0.024, 'x', n=14)
            lathe(g, (0.534, 0.45, z), (1, 0, 0), [(0.0, 0.0), (0.029, 0.0), (0.029, 0.01), (0.0, 0.012)], n=14)
    with g.lvl(2):
        for k in range(2):
            pin_chain(g, (0.53, 0.50, 1.47 + 0.16 * k), (1, 0, 0), L=0.015, r=0.0035, chain=0.05)
        nut_line(g, (0.40, 0.61, 1.42), (0.40, 0.61, 1.68), 3, UP, 0.014)


def outrigger(g, sx):
    """Yan kol (TM şekil 42, 56): şasi kirişindeki üçgen kulaklar arasında pim, delikli kutu kiriş, gergi (yıldız somunlu),
    ucunda yere basan pabuç."""
    X = lambda x: sx * x
    AX, AY = 0.725, 0.355      # gerginin kulaktaki pimi (döner pinyonların yolundan dışarıda: r > 0,67)
    # kulaklar
    for z0, z1 in ((0.06, 0.08), (-0.08, -0.06)):
        out = [(X(SM_O), 0.03), (X(0.78), 0.08), (X(0.78), 0.32), (X(0.75), 0.40), (X(0.69), 0.40), (X(0.64), DECK), (X(SM_O), DECK)]
        if sx < 0:
            out = out[::-1]
        plate(g, out, [circle(X(0.60), 0.16, 0.021, 12), circle(X(AX), AY, 0.014, 10)], z0, z1, 'xy', bev=0.003)
        with g.lvl(1):
            zf = z1 if z0 > 0 else z0
            rv_line(g, (X(0.56), 0.27, zf), (X(0.56), 0.07, zf), 3, (0, 0, 1 if z0 > 0 else -1), 0.006, lvl=2)
    cyl(g, (X(0.60), 0.16, 0), 0.02, 0.19, 'z', STEEL_C, STEEL, n=12, lvl=1)
    cyl(g, (X(AX), AY, 0), 0.0135, 0.19, 'z', STEEL_C, STEEL, n=10, lvl=1)
    with g.lvl(2):
        for z in (0.095, -0.095):
            nut(g, (X(0.60), 0.16, z), (0, 0, 1 if z > 0 else -1), 0.026, col=STEEL_C, cls=STEEL)
            nut(g, (X(AX), AY, z), (0, 0, 1 if z > 0 else -1), 0.02, col=STEEL_C, cls=STEEL)
    # kiriş
    top = lambda x: 0.22 - (x - 0.60) * 0.0669
    bot = lambda x: 0.10 - (x - 0.60) * 0.0458
    outl = [(X(0.60 + 0.06 * math.cos(math.radians(a))), 0.16 + 0.06 * math.sin(math.radians(a))) for a in range(90, 271, 30)]
    outl += [(X(2.02), bot(2.02)), (X(2.02), top(2.02) + 0.02)]
    holes = []
    for x in (0.95, 1.22, 1.49, 1.76):
        c = (top(x) + bot(x)) / 2
        holes.append(circle(X(x), c, min(0.035, (top(x) - bot(x)) * 0.33), 12))
    if sx < 0:
        outl = outl[::-1]
    plate(g, outl, holes, -0.055, 0.055, 'xy')
    with g.lvl(1):
        for y_of, s in ((top, 1), (bot, -1)):
            pts = [(X(0.66), y_of(0.66) + s * 0.004), (X(2.0), y_of(2.0) + s * 0.004)]
            for z0 in (0.055, -0.067):
                box(g, ((pts[0][0] + pts[1][0]) / 2, (pts[0][1] + pts[1][1]) / 2, z0 + 0.006),
                    (abs(pts[1][0] - pts[0][0]), 0.008, 0.012), M=Rz(math.atan2(pts[1][1] - pts[0][1], pts[1][0] - pts[0][0])), bev=0.002)
    tag1(g, (X(1.10), (top(1.10) + bot(1.10)) / 2, 0.056), (0, 0, 1), (0, 1, 0), 0.08, 0.045)
    # gergi: kulaktan kirişteki yuvaya, ortada yıldız somun (düzey 1: uzakta 2 cm'lik çubuk görünmez)
    A = Vector((X(AX), AY, 0))
    Bp = Vector((X(1.22), top(1.22) + 0.012, 0))
    u = (Bp - A).normalized()
    Lg = (Bp - A).length
    with g.lvl(1):
        boxr(g, X(1.19) if sx > 0 else X(1.25), X(1.25) if sx > 0 else X(1.19), top(1.22) - 0.005, top(1.22) + 0.03, -0.03, 0.03,
             bev=0.004)
        cyl(g, tuple(A), 0.022, 0.026, 'z', n=12)
        cylp(g, A + u * 0.02, A + u * (Lg * 0.38), 0.011, BRIGHT_C, BRIGHT, n=10, pat=P_THREAD)
        cylp(g, A + u * (Lg * 0.62), Bp - u * 0.015, 0.011, BRIGHT_C, BRIGHT, n=10, pat=P_THREAD)
        cylp(g, A + u * (Lg * 0.36), A + u * (Lg * 0.64), 0.019, n=12)
        c = A + u * (Lg * 0.5)
        with g.at(Tr(*c) @ frame(u)):
            for k in range(4):
                a = 2 * math.pi * k / 4 + math.pi / 4
                box(g, (0.03 * math.cos(a), 0.03 * math.sin(a), 0), (0.034, 0.018, 0.022), M=Rz(a), bev=0.006)
        sphere(g, tuple(Bp), 0.016, STEEL_C, STEEL, n=10, m=5)
    # pabuç: kaburgalı taban, top mafsal
    boxr(g, X(1.86) if sx > 0 else X(2.18), X(2.18) if sx > 0 else X(1.86), 0.0, 0.022, -0.13, 0.13, bev=0.008)
    with g.lvl(1):
        for z in (-0.09, 0.0, 0.09):
            box(g, (X(2.02), 0.032, z), (0.26, 0.02, 0.012), bev=0.003)
        box(g, (X(2.02), 0.032, 0), (0.012, 0.02, 0.22), bev=0.003)
    lathe(g, (X(2.0), 0, 0), 'y', [(0.0, 0.022), (0.045, 0.022), (0.04, 0.034), (0.03, 0.04), (0.0, 0.042)], n=16, lvl=1)


def ground_ammo(g):
    """Yan kol uçlarında tarak sandıkları (açık kapaklı, üstte dolu tarak), sağda boş taraklar ve kovanlar."""
    rnd = random.Random(371)
    for sx in (1, -1):
        x0, x1 = sorted((sx * 2.02, sx * 2.66))
        z0, z1 = -0.74, -0.34
        open_box(g, x0, x1, 0.0, 0.20, z0, z1, 0.005)
        with g.lvl(1):
            for x in (x0 + 0.06, x1 - 0.06):
                for zf in (z0 - 0.002, z1 + 0.002):
                    box(g, (x, 0.1, zf), (0.03, 0.19, 0.004), bev=0.001)
            for y in (0.03, 0.17):
                for zf in (z0 - 0.002, z1 + 0.002):
                    box(g, ((x0 + x1) / 2, y, zf), (x1 - x0 - 0.02, 0.014, 0.004), bev=0.001)
            for xe, s in ((x0, -1), (x1, 1)):
                tube(g, [(xe + s * 0.002, 0.15, -0.60), (xe + s * 0.03, 0.14, -0.58), (xe + s * 0.03, 0.14, -0.50),
                         (xe + s * 0.002, 0.15, -0.48)], 0.006, None, PAINT, n=6)
        # kapak: arkadaki menteşeden açık (110°)
        a = math.radians(110)
        Vv = Vector((0, math.sin(a), -math.cos(a))) * (z1 - z0)
        sheet(g, (x0, 0.20, z1), (x1 - x0, 0, 0), tuple(Vv), 0.004)
        with g.lvl(1):
            hinge(g, ((x0 + x1) / 2, 0.20, z1), 'x', 0.006, 0.30, 3)
        # üstteki dolu tarak (fişek uçları +z'ye), altında ikinci tarağın ucu
        M = frame_of(Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1)), ((x0 + x1) / 2 - 0.2475, 0.165, z0 + 0.025))
        clip37(g, M, n=6, lvl=1, cheap=True)   # düzey 1: düzey 2'de orta görünüşte sandığın içi kara iziyle boş kalıyordu
    # sağda: boş taraklar ve boş kovanlar (yerde ve güvertede)
    for (px, pz, ry) in ((-1.30, 0.55, 0.4), (-1.22, 0.90, 0.08)):   # birbirini ve kovanları kesmez (_is/yerlesim.py)
        Mx = Tr(px, 0.0, pz) @ Ry(ry)
        empty_clip(g, Mx, lvl=2)
    spots = [(-1.18, 0.0275, 0.17), (-1.32, 0.0275, -0.22), (-1.24, 0.0275, 0.36), (-1.55, 0.0275, 0.42), (-1.40, 0.0275, 0.70),
             (-0.98, 0.0275, -0.52), (-1.12, 0.0275, -0.80)]   # güvertedekiler orta görünüşte kara iz bırakıyordu: yere
    for (px, py, pz) in spots:
        a = rnd.uniform(0, 2 * math.pi)
        d = Vector((math.cos(a), -0.035, math.sin(a)))
        case_spent(g, (px - d.x * 0.11, py, pz - d.z * 0.11), tuple(d), lvl=2)


# ================================================================ dönen kısım: üst kundak
def yaw(g):
    with g.part('yaw'):
        platform(g)
        cheeks(g)
        gearboxes(g)
        for s in (1, -1):
            oil_gear(g, s)
        with g.lvl(1):
            instruments(g)
            seats_pedals(g)
        equilibrator(g)
        with g.lvl(1):
            cables_yaw(g)


def plat_outline():
    """Platformun dış çizgisi (x, z): önde yuvarlak köşeler, düz yanlar, arkada iki yanda oturak kanatları (TM şekil 30:
    oturaklar platformun arka köşelerinin dışında)."""
    half = []

    def arc(cx, cz, r, a0, a1, n):
        for k in range(n + 1):
            a = math.radians(a0 + (a1 - a0) * k / n)
            half.append((cx + r * math.cos(a), cz + r * math.sin(a)))
    arc(0.62, 0.34, 0.08, 90, 0, 3)          # ön köşe
    arc(0.74, -0.42, 0.04, 180, 270, 2)      # kanadın iç köşesi (içbükey)
    arc(0.82, -0.54, 0.08, 90, 0, 3)         # kanadın ön dış köşesi
    arc(0.78, -0.74, 0.12, 0, -90, 4)        # kanadın arka köşesi
    return half + [(-x, z) for (x, z) in reversed(half)]


def band_in(g, c, r, x0, x1, n, col=None, cls=PAINT, lvl=None):
    """x ekseni çevresinde, c merkezli, içe (eksene) bakan tek yüzlü silindir bandı (kapaksız jant içi)."""
    bm = bmesh.new()
    A = [bm.verts.new((c[0] + x0, c[1] + r * math.sin(2 * math.pi * k / n), c[2] + r * math.cos(2 * math.pi * k / n))) for k in range(n)]
    B = [bm.verts.new((c[0] + x1, c[1] + r * math.sin(2 * math.pi * k / n), c[2] + r * math.cos(2 * math.pi * k / n))) for k in range(n)]
    for k in range(n):
        k2 = (k + 1) % n
        f = bm.faces.new((A[k], A[k2], B[k2], B[k]))
        f.normal_update()
        ctr = f.calc_center_median()
        if f.normal.dot(Vector((0.0, c[1] - ctr.y, c[2] - ctr.z))) < 0:
            f.normal_flip()
    g.put(bm, col, cls, lvl=lvl)


def band_poly(g, pts, y0, y1, col=None, cls=PAINT, lvl=None):
    """Tek yüzlü dik etek; yüzler çokgenin dönüş yönüne göre dışa bakar (içbükey kenarlarda da)."""
    n = len(pts)
    A = sum(pts[i][0] * pts[(i + 1) % n][1] - pts[(i + 1) % n][0] * pts[i][1] for i in range(n))
    bm = bmesh.new()
    lo = [bm.verts.new((p[0], y0, p[1])) for p in pts]
    hi = [bm.verts.new((p[0], y1, p[1])) for p in pts]
    for i in range(n):
        j = (i + 1) % n
        dx, dz = pts[j][0] - pts[i][0], pts[j][1] - pts[i][1]
        out = Vector((-dz, 0, dx)) if A < 0 else Vector((dz, 0, -dx))
        f = bm.faces.new((lo[i], lo[j], hi[j], hi[i]))
        f.normal_update()
        if f.normal.dot(out) < 0:
            f.normal_flip()
    g.put(bm, col, cls, lvl=lvl)


def platform(g):
    """Döner tabla, platform (oturak kanatlı; küçük delikleri dokuda: paint), açık menteşeli iki levha, yan pinyon gövdeleri."""
    lathe(g, (0, 0, 0), 'y', [(0.50, 0.452), (0.505, 0.46), (0.505, PF0)], n=40)
    out = plat_outline()
    plate(g, out, [], PF0, PF1, 'xz', bev=0.005)
    with g.lvl(1):
        band_poly(g, out, PF0 - 0.025, PF0)
    with g.lvl(2):
        for s in (1, -1):
            for (x, z) in ((0.45, 0.39), (0.15, 0.39), (0.67, 0.26), (0.67, -0.02), (0.67, -0.30), (0.875, -0.66), (0.80, -0.835),
                           (0.45, -0.835), (0.15, -0.835)):
                nut(g, (s * x, PF1, z), UP, 0.014, washer=False)
    # menteşeli levhalar (platformdan ayak pedallarına, kollar indirilince açılır; TM par.36d(5))
    for s in (1, -1):
        x0, x1 = sorted((s * 0.705, s * 0.92))
        deck(g, [(x0, -0.42), (x1, -0.42), (x1, 0.03), (x0, 0.03)], [], PF1, 0.014, pat=P_TREAD)
        with g.lvl(1):
            for z in (-0.33, -0.05):
                hinge(g, (s * 0.703, PF1 - 0.004, z), 'z', 0.009, 0.08, 3)
            tube(g, [(s * 0.90, PF1, -0.24), (s * 0.94, PF1 + 0.012, -0.22), (s * 0.94, PF1 + 0.012, -0.14), (s * 0.90, PF1, -0.12)],
                 0.007, None, PAINT, n=6)
    # yan pinyonlar (platform altında, alt kundağın dişli çemberine)
    for (x, z) in ((0.355, -0.49), (0.43, 0.42)):
        with g.lvl(1):
            cyl(g, (x, 0.474, z), 0.065, 0.052, 'y', n=18, bev=0.004)
            gear_ring(g, (x, 0.42, z), 'y', 0.045, 0.04, 14, 0.009, inner=0.012)
        nut_ring(g, (x, 0.448, z), (0, -1, 0), 0.05, 4, 0.012, lvl=2)


def cheeks(g):
    """İki yanak (dökme), kenar flanşları, muylu yatakları (kapaklı, iki cıvatalı), yan yükseliş yayı pinyonu."""
    prof = [(-0.64, PF1), (0.24, PF1), (0.24, 0.60), (0.02, 1.00), (-0.05, 1.06), (-0.29, 1.06), (-0.40, 0.98), (-0.64, 0.74)]
    for s in (1, -1):
        a0, a1 = sorted((s * CH0, s * CH1))
        prism(g, prof, a0, a1, 'zy')
        xa, xb = sorted((s * (CH0 - 0.006), s * (CH1 + 0.014)))
        edge_band(g, [(0.24, PF1 + 0.01), (0.24, 0.60), (0.02, 1.00)], xa, xb, 0.014)
        edge_band(g, [(-0.40, 0.98), (-0.64, 0.74), (-0.64, PF1 + 0.01)], xa, xb, 0.014)
        with g.lvl(1):
            box(g, (s * (CH1 + 0.012), 0.66, -0.28), (0.024, 0.24, 0.016), bev=0.003)
        with g.lvl(2):
            for z in (-0.58, -0.30, 0.0, 0.18):
                nut(g, (s * (CH1 + 0.02), PF1, z), UP, 0.018)
        # yatak: altı yanağa oturan, üstü yarım daire kapaklı
        outl = [(-0.30, 1.06), (-0.04, 1.06), (-0.04, 1.135)]
        for k in range(9):
            a = math.radians(12 + 156 * k / 8)
            outl.append((TZ + 0.075 * math.cos(a), TY + 0.075 * math.sin(a)))
        outl += [(-0.30, 1.135)]
        b0, b1 = sorted((s * (CH0 - 0.005), s * (CH1 + 0.015)))
        plate(g, outl, [circle(TZ, TY, 0.036, 16)], b0, b1, 'zy', bev=0.004)
        with g.lvl(1):
            torus(g, (s * (CH1 + 0.016), TY, TZ), 'x', 0.06, 0.004, n=20, m=4)
        with g.lvl(2):
            for z in (-0.27, -0.07):
                nut(g, (s * (CH0 + CH1) / 2, 1.135, z), UP, 0.022)
            grease(g, (s * (CH0 + CH1) / 2, TY + 0.075, TZ), UP)
        g.oil.append(((s * CH1, TY, TZ), 0.05))
    tag1(g, (CH1 + 0.001, 0.68, -0.40), (1, 0, 0), (0, 1, 0), 0.10, 0.06)
    # yükseliş pinyonu (sağ, yayın düzleminde) ve yanaktan geçen mili
    pz, py = at_phi(0.389, PIN_PHI)
    pc = (sum(ARC_X) / 2, TY + py, TZ + pz)
    with g.lvl(1):
        gear_ring(g, pc, 'x', 0.045, 0.028, 14, 0.009, inner=0.012)
        cylp(g, (ARC_X[0] - 0.002, pc[1], pc[2]), (-CH0, pc[1], pc[2]), 0.014, STEEL_C, STEEL, n=10)
        cyl(g, (-CH0 + 0.008, pc[1], pc[2]), 0.032, 0.016, 'x', n=16, bev=0.003)


def zcrank(g, s, hub, up):
    """El krankı (TM 1942 şekil 30; par.29: kare uçlu mile geçer, dibindeki yaylı pimle sökülür): göbek, aşağı kısa kol, mil
    boyunca dışa uzanan kol, yukarı ve dışa çapraz kol, dışa bakan tutamak (şekil 30'daki iki kıvrımlı biçim)."""
    ax = Vector((s, 0, 0))
    r = Vector(up).normalized()
    P0 = Vector(hub)
    P1 = P0 + ax * 0.035 - r * 0.095
    P2 = P1 + ax * 0.14
    P3 = P0 + ax * 0.25 + r * 0.10
    cyl(g, tuple(P0 + ax * 0.012), 0.03, 0.034, ax, n=14, bev=0.004)   # krank boyalı (TM par.70), tutamak kara
    with g.lvl(1):
        # yaylı pim topuzu (krankı söker; şekil 49)
        cylp(g, P0 + ax * 0.012 + r * 0.028, P0 + ax * 0.012 + r * 0.048, 0.007, STEEL_C, STEEL, n=8)
        sphere(g, tuple(P0 + ax * 0.012 + r * 0.052), 0.01, BLACK_C, BLACK, n=10, m=5)
    tube(g, rounded([P0 + ax * 0.018 - r * 0.02, P1, P2, P3], 0.03), 0.012, None, PAINT, n=8)
    cyl(g, tuple(P3), 0.016, 0.026, ax, n=10)
    cylp(g, P3 + ax * 0.012, P3 + ax * 0.118, 0.0145, BLACK_C, BLACK, n=10)
    with g.lvl(1):
        cyl(g, tuple(P3 + ax * 0.122), 0.009, 0.008, ax, n=8)


def gearboxes(g):
    """Yükseliş (sağ) ve yan çevirme (sol) dişli kutuları yanakların dışında: altta yükseliş pinyonunun mili, üstte krank
    mili; dışa uzanan krank mili gövdesi, sürgülü kovan, Z krank (TM şekil 30, par.39), yan çevirme milinin platformdan geçen
    gövdesi."""
    pz, py = at_phi(0.389, PIN_PHI)
    cy, cz = TY + py, TZ + pz
    for s in (1, -1):
        X = lambda x: s * x
        x0, x1 = sorted((X(CH1), X(0.42)))
        boxr(g, x0, x1, 0.78, 1.00, -0.53, -0.36, bev=0.012)
        # üstü yarım silindir (şekil 30: yuvarlak tepeli dik kutu)
        lathe(g, (X(0.36), 1.0, -0.445), 'z', [(0.0, -0.085), (0.06, -0.085), (0.06, 0.085), (0.0, 0.085)], n=12,
              a0=0.0, a1=math.pi)
        with g.lvl(2):
            for y in (0.80, 0.98):
                nut_line(g, (X(0.42), y, -0.515), (X(0.42), y, -0.375), 2, (s, 0, 0), 0.012)
        # pinyon milinin kapağı, krank mili gövdesi, bilezik, kare kovan, krank (düzey 1: uzakta ince)
        with g.lvl(1):
            cyl(g, (X(0.427), cy, cz), 0.048, 0.014, 'x', n=18, bev=0.003)
            nut_ring(g, (X(0.434), cy, cz), (s, 0, 0), 0.036, 5, 0.01, lvl=2)
            cylp(g, (X(0.42), CRANK_Y, cz), (X(0.50), CRANK_Y, cz), 0.03, n=16)
            cyl(g, (X(0.455), CRANK_Y, cz), 0.036, 0.014, 'x', n=16, bev=0.002)
            cyl(g, (X(0.494), CRANK_Y, cz), 0.034, 0.012, 'x', n=16, bev=0.002)
            box(g, (X(0.512), CRANK_Y, cz), (0.026, 0.03, 0.03), STEEL_C, STEEL, bev=0.003)
            a = 0.30 if s > 0 else -0.20
            zcrank(g, s, (X(CRANK_X), CRANK_Y, cz), (0, math.cos(a), -math.sin(a)))
        with g.lvl(2):
            grease(g, (X(0.36), 1.06, -0.40), UP)
            grease(g, (X(0.455), CRANK_Y + 0.036, cz), UP)
        g.oil.append(((X(0.47), CRANK_Y, cz), 0.04))
        g.oil.append(((X(0.43), cy, cz), 0.035))
    # yan çevirme: dikey mil gövdesi kutudan platforma, altta pinyon (platform altında)
    with g.lvl(1):
        cylp(g, (0.355, PF1, -0.49), (0.355, 0.78, -0.49), 0.026, n=14)
        cyl(g, (0.355, PF1 + 0.01, -0.49), 0.045, 0.02, 'y', n=14, bev=0.003)
    nut_ring(g, (0.355, PF1 + 0.02, -0.49), UP, 0.035, 3, 0.012, lvl=2)


def oil_gear(g, s):
    """Yağ dişlisi (uzaktan kumanda, TM şekil 146–147): solda yan, sağda yükseliş; motor (fore-aft), uç kutusu, pompa ve yağ
    motoru gövdesi, öndeki yuvarlak zincir kutusu, kumanda birimi, kavrama kolu ve yayı, yanağa konik kol."""
    X = lambda x: s * x
    x0, x1 = sorted((X(0.38), X(0.62)))
    boxr(g, *sorted((X(0.36), X(0.64))), PF1, PF1 + 0.014, 0.04, 0.38, bev=0.004)
    boxr(g, x0, x1, PF1 + 0.014, 0.75, 0.06, 0.36, bev=0.016)
    with g.lvl(1):
        boxr(g, *sorted((X(0.375), X(0.625))), 0.70, 0.712, 0.055, 0.365, bev=0.003)
        for z in (0.12, 0.22, 0.30):
            box(g, (X(0.62 + 0.004), 0.64, z), (0.008, 0.16, 0.012), bev=0.002)
    with g.lvl(2):
        nut_line(g, (X(0.40), 0.712, 0.07), (X(0.40), 0.712, 0.35), 4, UP, 0.012)
        nut_line(g, (X(0.60), 0.712, 0.07), (X(0.60), 0.712, 0.35), 4, UP, 0.012)
    # motor
    lathe(g, (X(0.50), 0.85, 0), 'z', [(0.0, 0.02), (0.07, 0.02), (0.088, 0.03), (0.095, 0.046), (0.095, 0.294), (0.088, 0.31),
                                         (0.07, 0.32), (0.0, 0.32)], n=24)
    with g.lvl(1):
        for z in (0.06, 0.28):
            cyl(g, (X(0.50), 0.85, z), 0.098, 0.012, 'z', n=24)
    for z in (0.08, 0.26):
        boxr(g, *sorted((X(0.44), X(0.56))), 0.75, 0.77, z - 0.025, z + 0.025, bev=0.004)
    boxr(g, *sorted((X(0.45), X(0.55))), 0.93, 0.99, 0.12, 0.22, bev=0.008)
    with g.lvl(1):
        cyl(g, (X(0.45) - s * 0.012, 0.96, 0.17), 0.014, 0.024, 'x', GLAND, STEEL, n=10)
    tag1(g, (X(0.50), 0.85, 0.0195), (0, 0, -1), (0, 1, 0), 0.07, 0.04)
    # zincir kutusu (ön uçta, uzun, yuvarlak köşeli)
    xa, xb = sorted((X(0.42), X(0.58)))
    plate(g, rrect(xa, PF1, xb, 0.97, 0.07, 4), [], 0.36, 0.42, 'xy', bev=0.008)
    with g.lvl(2):
        for y in (0.60, 0.75, 0.90):
            for x in (X(0.43), X(0.57)):
                nut(g, (x, y, 0.42), (0, 0, 1), 0.012, washer=False)
    # kumanda birimi ve vana kolu
    boxr(g, *sorted((X(0.62), X(0.67))), 0.60, 0.72, 0.10, 0.28, bev=0.008)
    with g.lvl(1):
        lever(g, (X(0.672), 0.70, 0.24), (X(0.70), 0.78, 0.22), 0.007, knob=0.014, col=None, cls=PAINT)
        # kavrama kolu (gövdenin dış arka köşesinde, uzun; geriye çekilince kavrama ve anahtar ayrılır: TM şekil 48, par.39b),
        # yayı ve anahtar kolu
        lever(g, (X(0.636), 0.62, 0.075), (X(0.646), 0.86, 0.068), 0.011, knob=0.02, col=None, cls=PAINT)
        cyl(g, (X(0.634), 0.62, 0.075), 0.022, 0.03, 'x', STEEL_C, STEEL, n=12)
        spring(g, (X(0.643), 0.80, 0.081), (X(0.645), 0.665, 0.099), 0.008, 0.0022, 7, lvl=1)
        cyl(g, (X(0.598), 0.66, 0.064), 0.011, 0.012, 'z', STEEL_C, STEEL, n=10)
        lever(g, (X(0.598), 0.66, 0.066), (X(0.604), 0.735, 0.018), 0.006, knob=0.011, col=None, cls=PAINT)
    # yanağa konik kol
    hexa(g, [(X(CH1), 0.56, 0.10), (X(CH1), 0.56, 0.20), (X(CH1), 0.72, 0.20), (X(CH1), 0.72, 0.10),
             (X(0.38), 0.58, 0.12), (X(0.38), 0.58, 0.18), (X(0.38), 0.70, 0.18), (X(0.38), 0.70, 0.12)], bev=0.004)
    if s > 0:
        # anahtar kutusu (platformda)
        boxr(g, 0.54, 0.62, PF1, 0.63, -0.12, -0.02, bev=0.008)
        lever(g, (0.58, 0.63, -0.07), (0.58, 0.67, -0.04), 0.005, knob=0.009, col=None, cls=PAINT, lvl=1)
    else:
        # yükseliş mili: yağ dişlisinden yanak boyunca yükseliş kutusuna
        with g.lvl(1):
            cylp(g, (-0.345, 0.80, 0.06), (-0.345, 0.80, -0.36), 0.022, n=14)
            for z in (0.0, -0.20):
                boxr(g, -0.37, -0.30, 0.77, 0.83, z - 0.02, z + 0.02, bev=0.004)
            cyl(g, (-0.345, 0.80, 0.045), 0.036, 0.03, 'z', n=14, bev=0.003)
            lever(g, (-0.66, 0.70, 0.30), (-0.68, 0.80, 0.34), 0.006, knob=0.011, col=None, cls=PAINT)   # yardımcı kilit kolu


def instruments(g):
    """Yan faz göstergesi (sol), yükseliş sınır anahtarı (sağ yanak), kontak halkası (ortada), el tutamağı (sol arkada)."""
    nrm = Vector((0.25, 0.45, -0.86)).normalized()
    dial_box(g, (0.40, 1.0, -0.22), tuple(nrm), (0, 0.9, 0.44), 0.12, 0.12, 0.07, n=1, needles=[0.9])
    hexa(g, [(CH1, 0.88, -0.26), (CH1, 0.88, -0.18), (CH1, 0.95, -0.18), (CH1, 0.95, -0.26),
             (0.39, 0.93, -0.26), (0.39, 0.93, -0.18), (0.39, 0.97, -0.18), (0.39, 0.97, -0.26)], bev=0.004)
    # sınır anahtarı (sağ yanağın dışında, makaralı kol)
    boxr(g, -0.36, -CH1, 0.90, 0.99, -0.10, 0.0, bev=0.008)
    with g.lvl(2):
        nut_line(g, (-0.36, 0.91, -0.09), (-0.36, 0.98, -0.01), 2, (-1, 0, 0), 0.01, col=STEEL_C, cls=STEEL)
    lever(g, (-0.335, 0.99, -0.05), (-0.335, 1.04, -0.09), 0.005)
    cyl(g, (-0.335, 1.045, -0.095), 0.011, 0.012, 'x', BLACK_C, RUBBER, n=10)
    with g.lvl(1):
        cyl(g, (-0.33, 0.945, 0.008), 0.012, 0.02, 'z', GLAND, STEEL, n=10)
    # kontak halkası
    lathe(g, (0, 0, 0), 'y', [(0.0, PF1), (0.085, PF1), (0.085, 0.56), (0.075, 0.565), (0.075, 0.61), (0.06, 0.625), (0.0, 0.632)],
          n=24)
    nut_ring(g, (0, 0.56, 0), UP, 0.08, 6, 0.012, lvl=2)
    for a in (0.6, 2.6):
        cyl(g, (0.082 * math.sin(a), 0.59, 0.082 * math.cos(a)), 0.014, 0.024, (math.sin(a), 0, math.cos(a)), GLAND, STEEL, n=10)
    # el tutamağı (TM 1942 şekil 30; p.203–204 fotoğraflarında yanağın arkasından yükselen, arkaya yatık uzun boru): platformdan
    # sol yanağın arkasında yükselir, üstte içe kıvrılır
    hs = [(0.285, PF1 + 0.01, -0.69), (0.285, 1.16, -0.80), (0.283, 1.215, -0.818), (0.27, 1.245, -0.824), (0.24, 1.255, -0.826),
          (0.14, 1.255, -0.826)]
    tube(g, hs, 0.016, None, PAINT, n=10)
    cyl(g, (0.285, PF1 + 0.008, -0.69), 0.028, 0.016, 'y', n=14, bev=0.003)
    with g.lvl(1):
        cyl(g, (0.138, 1.255, -0.826), 0.0172, 0.006, 'x', n=10)
    with g.lvl(2):
        nut_ring(g, (0.285, PF1 + 0.016, -0.69), UP, 0.021, 3, 0.009)


def x_holes(xc, hx, hy, k=0.70):
    """Pres sacda X kesik: dikdörtgen (xc±hx, ±hy) köşegenlerinle dört üçgen pencere (küçültülmüş), arada X biçimli ağ."""
    out = []
    for tri in (((xc - hx, hy), (xc + hx, hy), (xc, 0.0)), ((xc + hx, -hy), (xc - hx, -hy), (xc, 0.0)),
                ((xc - hx, -hy), (xc - hx, hy), (xc, 0.0)), ((xc + hx, hy), (xc + hx, -hy), (xc, 0.0))):
        cx_ = sum(p[0] for p in tri) / 3
        cy_ = sum(p[1] for p in tri) / 3
        pts = [(cx_ + k * (p[0] - cx_), cy_ + k * (p[1] - cy_)) for p in tri]
        area = sum(pts[i][0] * pts[(i + 1) % 3][1] - pts[(i + 1) % 3][0] * pts[i][1] for i in range(3))
        out.append(pts if area > 0 else pts[::-1])
    return out


def seat37(g, s):
    """Oturak (TM şekil 27, 30; Hawaii 1942 fotoğrafı): delikli pres sac çanak, geniş alçak arkalık (iki ucunda X kesikli,
    kenarları kıvrık pres sac), arkalık dikmeleri, iki yanda U borulu ayak ve çapraz destek, taban pabuçları."""
    cx, cy, cz = s * SEAT_X, 0.775, SEAT_Z
    seat(g, (cx, cy, cz), 0.0, w=0.30, d=0.28, back=0.0)
    zb = cz - 0.175
    M = Tr(cx, 0.925, zb) @ Rx(math.radians(-12))
    holes = x_holes(-0.105, 0.042, 0.036) + x_holes(0.105, 0.042, 0.036)
    plate2s(g, rrect(-0.16, -0.052, 0.16, 0.052, 0.014, 3), holes, 0.006, M)
    with g.lvl(1):
        for yy in (-0.052, 0.052):
            cylp(g, M @ Vector((-0.152, yy, -0.002)), M @ Vector((0.152, yy, -0.002)), 0.0055, n=6)
        # ortada pres çukur
        box(g, (0, 0, -0.004), (0.10, 0.07, 0.004), M=M, bev=0.001)
    # dikmeler: çanağın arkasından arkalığa
    for dx in (-0.085, 0.085):
        p0 = Vector((cx + dx, cy + 0.008, cz - 0.11))
        p1 = M @ Vector((dx, -0.03, -0.006))
        sweep(g, [p0, p0 + (p1 - p0) * 0.5 + Vector((0, 0, -0.012)), p1], [(-0.011, -0.003), (0.011, -0.003), (0.011, 0.003),
                                                                             (-0.011, 0.003)], up=(0, 0, 1))
        with g.lvl(2):
            nut(g, tuple(M @ Vector((dx, -0.03, 0.0025))), tuple((M.to_3x3() @ Vector((0, 0, 1))).normalized()), 0.01,
                washer=False)
    # ayak: önde ve arkada enine ters U boru (bacakları açık), arkada çapraz destek (şekil 30), altta boylamasına taban
    # boruları ve pabuçlar
    for dz in (0.095, -0.095):
        z = cz + dz
        tube(g, rounded([(cx - 0.135, PF1 + 0.006, z), (cx - 0.118, PF1 + 0.09, z), (cx - 0.075, 0.745, z), (cx + 0.075, 0.745, z),
                         (cx + 0.118, PF1 + 0.09, z), (cx + 0.135, PF1 + 0.006, z)], 0.025), 0.011, None, PAINT, n=8)
        box(g, (cx, 0.7555, z), (0.12, 0.012, 0.03), bev=0.002)
    for sx_ in (-1, 1):
        cylp(g, (cx + sx_ * 0.124, PF1 + 0.06, cz - 0.095), (cx - sx_ * 0.07, 0.736, cz - 0.095), 0.007, n=6)
        x = cx + sx_ * 0.135
        cylp(g, (x, PF1 + 0.013, cz + 0.095), (x, PF1 + 0.013, cz - 0.095), 0.009, n=6)
        for sz_ in (1, -1):
            zf = cz + sz_ * 0.095
            box(g, (x, PF1 + 0.004, zf + sz_ * 0.006), (0.04, 0.008, 0.062), bev=0.002)
            with g.lvl(2):
                nut(g, (x, PF1 + 0.008, zf + sz_ * 0.0215), UP, 0.01, washer=False)


def pedal37(g, xa, xb, slots, lean=24.0):
    """Ayak pedalı (TM şekil 30, 33): altta menteşeli, oturağa doğru yatık, kenarları kıvrık sac çerçeve, oval pencereli.
    Döndürür: çerçevenin yerel dönüşümü."""
    w, h = xb - xa, 0.22
    c = ((xa + xb) / 2, PF1 + 0.035, 0.07)
    M = Tr(*c) @ Rx(math.radians(-lean))
    if slots == 2:
        holes = [rrect(-w / 2 + 0.035, 0.045, -0.012, h - 0.04, 0.02, 3), rrect(0.012, 0.045, w / 2 - 0.035, h - 0.04, 0.02, 3)]
    elif slots == 1:
        holes = [rrect(-w / 2 + 0.032, 0.05, w / 2 - 0.032, h - 0.04, min(0.035, w / 2 - 0.033), 3)]
    else:
        holes = []
    plate2s(g, rrect(-w / 2, 0.0, w / 2, h, 0.02, 3), holes, 0.008, M)
    with g.lvl(1):
        for sx in (-1, 1):
            box(g, (sx * (w / 2 - 0.005), h / 2 + 0.01, -0.012), (0.01, h - 0.02, 0.018), M=M, bev=0.002)
    hinge(g, c, 'x', 0.011, w, 3)
    for x in (xa - 0.007, xb + 0.007):
        boxr(g, x - 0.007, x + 0.007, PF1 - 0.002, PF1 + 0.05, 0.045, 0.095, bev=0.002)
    return M


def seats_pedals(g):
    """Oturaklar; ayak pedalları menteşeli platform levhalarının önünde, yağ dişlilerinin dış arka köşesinde (TM par.36d(5):
    "levhalar platformdan ayak pedallarına uzanır"; şekil 30, 33): solda yan nişancının iki pencereli dayama pedalı, sağda
    yükseliş nişancısının ön kablo (ayak ateş) pedalı ve dayama pedalı; ortada arka kablo pedal kutusu ve arka ayak ateş
    pedalı."""
    for s in (1, -1):
        seat37(g, s)
        X = lambda x: s * x
        # pedal konsolu: platformun yan kenarından dışa
        boxr(g, *sorted((X(0.70), X(0.925))), PF0 + 0.004, PF1 - 0.002, 0.035, 0.125, bev=0.004)
        with g.lvl(1):
            band(g, [(X(0.70), 0.035), (X(0.925), 0.035), (X(0.925), 0.125), (X(0.70), 0.125)], PF0 - 0.02, PF0 + 0.004)
        with g.lvl(2):
            for x in (0.72, 0.90):
                nut(g, (X(x), PF1 - 0.002, 0.11), UP, 0.012, washer=False)
        if s > 0:
            pedal37(g, 0.675, 0.895, 2)
        else:
            # sağ dayama pedalı (dışta, büyük pencereli) ve ön kablo (ayak ateş) pedalı (içte, solunda mandal kolu; şekil 33)
            pedal37(g, -0.905, -0.787, 1)
            Mf = pedal37(g, -0.773, -0.675, 1, lean=20.0)
            lever(g, tuple(Mf @ Vector((0.043, 0.12, 0.006))), tuple(Mf @ Vector((0.06, 0.225, 0.026))), 0.0045, knob=0.009, col=None, cls=PAINT)
            # kablo ucu ve ayar vidası (pedal milinin iç ucunda)
            cyl(g, (-0.66, PF1 + 0.035, 0.07), 0.013, 0.02, 'x', D, STEEL, n=10)
            cylp(g, (-0.65, PF1 + 0.035, 0.07), (-0.635, PF1 + 0.035, 0.07), 0.006, BRIGHT_C, BRIGHT, n=8, pat=P_THREAD)
    # arka kablo pedal kutusu (beşiğin arkasında), ateş biçimi kolu (otomatik / ayak), arka pedal
    boxr(g, -0.07, 0.07, PF1, 0.64, -0.82, -0.70, bev=0.012)
    boxr(g, -0.075, 0.075, 0.64, 0.65, -0.825, -0.695, bev=0.003)
    with g.lvl(2):
        nut_line(g, (-0.06, 0.65, -0.81), (0.06, 0.65, -0.81), 2, UP, 0.012)
        nut_line(g, (-0.06, 0.65, -0.71), (0.06, 0.65, -0.71), 2, UP, 0.012)
    lever(g, (0.03, 0.65, -0.76), (0.07, 0.73, -0.80), 0.007, knob=0.014, col=None, cls=PAINT)
    M = Tr(0.0, PF1 + 0.03, -0.59) @ Rx(math.radians(-12))
    box(g, (0, 0, 0), (0.12, 0.016, 0.15), M=M, pat=P_TREAD, bev=0.004)
    with g.lvl(1):
        hinge(g, (0.0, PF1 + 0.02, -0.67), 'x', 0.008, 0.08, 3)


def equilibrator(g):
    """Denge silindiri (yay, sol, yatay; TM şekil 126–127): ön kapak (dişli, altında zincir çubuğu somunu), arka kapakta
    zincir deliği, platformda eyer ve iki kelepçe."""
    lathe(g, (EQX, EQY, 0), 'z', [(0.0, 0.29), (0.022, 0.29), (0.022, EQZ0), (0.056, EQZ0), (0.066, 0.262), (0.066, 1.03),
                                  (0.071, 1.034), (0.071, 1.10), (0.064, 1.11), (0.045, 1.118), (0.0, EQZ1)], n=28)
    with g.lvl(1):
        cyl(g, (EQX, EQY, 1.067), 0.073, 0.06, 'z', BRIGHT_C, BRIGHT, n=28, pat=P_THREAD, caps=False)
        cyl(g, (EQX, EQY, 1.122), 0.024, 0.012, 'z', n=6)
        cyl(g, (EQX, EQY, 0.256), 0.069, 0.012, 'z', n=28)
    # eyer ve kelepçeler
    boxr(g, EQX - 0.05, EQX + 0.05, PF1, EQY - EQR + 0.006, 0.28, 0.41, bev=0.008)
    for z in (0.30, 0.39):
        with g.lvl(1):
            torus(g, (EQX, EQY, z), 'z', EQR + 0.006, 0.008, n=28, m=5)
            for sx in (-1, 1):
                box(g, (EQX + sx * (EQR + 0.02), EQY - 0.03, z), (0.026, 0.03, 0.02), bev=0.003)
            with g.lvl(2):
                nut(g, (EQX + sx * (EQR + 0.02), EQY - 0.015, z), UP, 0.012, col=STEEL_C, cls=STEEL)
    with g.lvl(2):
        grease(g, (EQX, EQY + EQR, 0.80), UP)
    g.oil.append(((EQX, EQY + 0.02, EQZ0), 0.05))


def cables_yaw(g):
    """Bowden kabloları (çelik spiral kılıflı) pedallardan sağ muyluya; güç kabloları kontak halkasından yağ dişlilerine
    (platform altından geçer: kauçuk rakorlu delikler)."""
    # arka pedal kutusundan sağ yanağın iç yüzüne, yukarı muyluya
    pts = [(-0.075, 0.60, -0.76), (-0.12, 0.54, -0.72), (-0.24, 0.54, -0.40), (-0.244, 0.56, -0.25), (-0.244, 0.98, -0.25),
           (-0.244, 1.02, -0.20)]
    tube(g, pts, 0.007, STEEL_C, STEEL, n=6, pat=P_THREAD)
    with g.lvl(2):
        for p in ((-0.19, 0.54, -0.58), (-0.245, 0.75, -0.25), (-0.245, 0.92, -0.25)):
            box(g, p, (0.012, 0.02, 0.02), STEEL_C, STEEL)
    # ön ayak ateş pedalının kablo ucundan (pedal mili) platform üstünden, yağ dişlisinin arkasından yukarı sağ muylu yatağına
    # (TM şekil 30, 33: gevşek kavisle; par.19: hareket sağ muylu yatağından geçer)
    # (yağ dişlisinin taban levhasının üstünde yatar, arkasından güverteye iner)
    pts = [(-0.637, 0.565, 0.07), (-0.612, 0.553, 0.052), (-0.56, 0.5515, 0.036), (-0.51, 0.538, 0.026), (-0.43, 0.5375, 0.024),
           (-0.40, 0.58, 0.024), (-0.40, 0.94, 0.02), (-0.392, 1.03, -0.02), (-0.365, 1.075, -0.05), (-0.338, 1.08, -0.07),
           (-0.326, 1.08, -0.075)]
    tube(g, rounded(pts, 0.03), 0.007, STEEL_C, STEEL, n=6, pat=P_THREAD)
    cyl(g, (-0.318, 1.08, -0.075), 0.012, 0.014, 'x', D, STEEL, n=10)
    with g.lvl(2):
        box(g, (-0.385, 0.80, 0.022), (0.032, 0.02, 0.02), STEEL_C, STEEL)
    # güç kabloları
    for (p0, p1, p2) in (((0.06, 0.59, 0.069), (0.10, PF1 + 0.004, 0.16), (0.10, PF1, 0.16)),
                         ((-0.06, 0.59, 0.069), (-0.10, PF1 + 0.004, 0.16), (-0.10, PF1, 0.16))):
        tube(g, [p0, (p0[0] * 1.3, 0.56, 0.12), p1], 0.011, BLACK_C, RUBBER, n=8)
        cyl(g, p2, 0.018, 0.01, 'y', BLACK_C, RUBBER, n=10)
    for s in (1, -1):
        # platformdan yağ dişlisi gövdesinin arka yüzüne, gövdeden motorun uç kutusuna
        gx, gz = s * 0.45, -0.015
        cyl(g, (gx, PF1 + 0.005, gz), 0.018, 0.01, 'y', BLACK_C, RUBBER, n=10)
        tube(g, [(gx, PF1 + 0.005, gz), (gx, 0.59, gz + 0.01), (gx, 0.625, 0.035), (gx, 0.63, 0.058)], 0.011, BLACK_C, RUBBER, n=8)
        cyl(g, (gx, 0.63, 0.052), 0.016, 0.018, 'z', GLAND, STEEL, n=10)
        tube(g, [(s * 0.438, 0.96, 0.17), (s * 0.405, 0.95, 0.17), (s * 0.388, 0.88, 0.17), (s * 0.39, 0.78, 0.17), (s * 0.40, 0.755, 0.17)],
             0.01, BLACK_C, RUBBER, n=8)
        with g.lvl(2):
            box(g, (s * 0.384, 0.83, 0.17), (0.014, 0.02, 0.026), STEEL_C, STEEL)


# ================================================================ beşik: muylularla yükselen, geri tepmeyen kısım
def pitch(g):
    with g.part('pitch'):
        cradle(g)
        with g.lvl(1):
            sights(g)
        gun_body(g)
        tray_clip(g)


def cradle(g):
    """Beşik: kalın yan levhalar, taban, arka çerçeve, üst ve alt kenar rayları, cıvatalı kapak levhaları, mandallar, ön döküm
    (üstünde nişangâh kollarının yamuk çerçevesi), muylular, yükseliş yayı (sağ), denge zincirinin kulağı (sol arka), kablo
    kulağı (sağ)."""
    Z0, Z1 = -0.34, 0.44
    for s in (1, -1):
        a0, a1 = sorted((s * (CR - 0.03), s * CR))
        prism(g, [(Z0, -0.18), (Z1, -0.18), (Z1, 0.10), (Z0, 0.10)], a0, a1, 'zy', bev=0.006)
        # raylar (dışa en çok 0,015)
        for y0, y1 in ((0.085, 0.10), (-0.18, -0.165)):
            boxr(g, *sorted((s * CR, s * (CR + 0.015))), y0, y1, Z0, Z1, bev=0.003)
        # kapak levhası ve dört cıvata
        boxr(g, *sorted((s * CR, s * (CR + 0.005))), -0.14, 0.04, -0.28, -0.06, bev=0.002)
        with g.lvl(2):
            for z in (-0.265, -0.075):
                for y in (-0.125, 0.025):
                    nut(g, (s * (CR + 0.005), y, z), (s, 0, 0), 0.014, washer=False)
        # mandallar (çıkarılan kalkan kapağının)
        with g.lvl(1):
            for z in (0.05, 0.30):
                boxr(g, *sorted((s * CR, s * (CR + 0.013))), 0.035, 0.08, z - 0.018, z + 0.018, bev=0.002)
                lever(g, (s * (CR + 0.01), 0.04, z), (s * (CR + 0.011), 0.075, z + 0.012), 0.003)
    boxr(g, -(CR - 0.03), CR - 0.03, -0.18, -0.15, Z0, Z1, bev=0.004)
    with g.lvl(2):
        for s in (1, -1):
            nut_line(g, (s * 0.10, -0.18, -0.30), (s * 0.10, -0.18, 0.40), 5, DOWN, 0.012)
    # arka çerçeve: iki dikme ve alt eşik (açıklıktan mekanizmanın arka levhası görünür)
    for s in (1, -1):
        boxr(g, *sorted((s * 0.105, s * (CR - 0.03))), -0.15, 0.10, Z0, Z0 + 0.03, bev=0.004)
    boxr(g, -0.105, 0.105, -0.15, -0.11, Z0, Z0 + 0.03, bev=0.004)
    # ön döküm: beşik kesiti + yamuk çerçeve, namlu ve geri getirici delikleri
    outl = [(-0.175, -0.19), (0.175, -0.19), (0.175, 0.11), (0.13, 0.30), (-0.13, 0.30), (-0.175, 0.11)]
    win = [(-0.085, 0.152), (0.085, 0.152), (0.068, 0.262), (-0.068, 0.262)]
    plate(g, outl, [circle(0, BY, 0.056, 24), circle(0, RY, 0.05, 20), win], 0.43, 0.51, 'xy', bev=0.008)
    with g.lvl(2):
        for (x, y) in ((-0.14, -0.15), (0.14, -0.15), (-0.14, 0.05), (0.14, 0.05), (-0.09, -0.17), (0.09, -0.17)):
            nut(g, (x, y, 0.51), (0, 0, 1), 0.014, washer=False)
    with g.lvl(1):
        cylp(g, (0, 0.30, 0.47), (0, 0.33, 0.47), 0.01, STEEL_C, STEEL, n=8)
        box(g, (0, 0.335, 0.47), (0.05, 0.008, 0.012), STEEL_C, STEEL, bev=0.002)
    # muylular
    for s in (1, -1):
        cyl(g, (s * (CR + 0.04), 0, 0), 0.058, 0.08, 'x', n=24, bev=0.004)
        cyl(g, (s * 0.283, 0, 0), 0.034, 0.078, 'x', BRIGHT_C, BRIGHT, n=18, lvl=1)
        cyl(g, (s * 0.325, 0, 0), 0.044, 0.008, 'x', STEEL_C, STEEL, n=18, lvl=1)
        with g.lvl(2):
            nut(g, (s * 0.329, 0, 0), (s, 0, 0), 0.03, col=STEEL_C, cls=STEEL, washer=False)
    # yükseliş yayı (sağ): diş yayı, göbek, iki hafifletme delikli dilim levha (dökme), beşiğe iki ayak
    xc = sum(ARC_X) / 2
    w = ARC_X[1] - ARC_X[0]
    gear_sector(g, (xc, 0, 0), 'x', ARC_R, w, math.radians(-60), math.radians(55), 46, 0.012, web=0.30)
    cyl(g, (xc, 0, 0), 0.095, w, 'x', n=24, bev=0.003)
    web = [at_phi(0.302, -58.0 + 111.0 * k / 12) for k in range(13)] + [at_phi(0.088, 53.0 - 111.0 * k / 6) for k in range(7)]
    holes = [circle(*at_phi(0.195, ph), 0.048, 14) for ph in (-27.0, 26.0)]
    plate(g, web, holes, -0.21, -0.19, 'zy', bev=0.003)
    for (zz, yy) in ((-0.20, 0.0), (-0.098, -0.140)):
        boxr(g, -(CR + 0.026), -CR, yy - 0.02, yy + 0.02, zz - 0.02, zz + 0.02, bev=0.003)
    with g.lvl(2):
        for ph in (-58.0, -20.0, 20.0, 52.0):
            z, y = at_phi(0.322, ph)
            nut(g, (ARC_X[0], y, z), (-1, 0, 0), 0.012, col=STEEL_C, cls=STEEL, washer=False)
    pz, py = at_phi(ARC_R, PIN_PHI)
    g.oil.append(((xc, TY + py, TZ + pz), 0.05))
    # denge zincirinin kulağı (sol arka): yan levhaya cıvatalı kulak, çatal, pim
    boxr(g, CR, CR + 0.012, -0.05, 0.05, -0.36, -0.30, bev=0.003)
    for x0, x1 in ((CR + 0.008, 0.19), (0.22, 0.232)):
        prism(g, [(-0.34, -0.035), (-0.34, 0.035), (LUG_DZ - 0.005, 0.028), (LUG_DZ - 0.03, 0.0), (LUG_DZ - 0.005, -0.028)], x0, x1, 'zy',
              bev=0.002)
    boxr(g, CR + 0.008, 0.232, -0.035, 0.035, -0.36, -0.33, bev=0.003)
    cyl(g, (EQX, 0, LUG_DZ), 0.009, 0.066, 'x', BRIGHT_C, BRIGHT, n=10, lvl=1)
    with g.lvl(2):
        nut_line(g, (CR + 0.012, -0.03, -0.33), (CR + 0.012, 0.03, -0.33), 2, (1, 0, 0), 0.012)
    # kablo kulağı (sağ muylunun altında) ve tetiğe Bowden kablosu
    boxr(g, -(CR + 0.018), -CR, -0.07, -0.02, -0.06, 0.02, bev=0.003)
    tube(g, [(-0.176, -0.03, -0.06), (-0.176, 0.06, -0.20), (-0.176, 0.065, -0.33), (-0.12, 0.15, -0.395), (-0.07, 0.19, -0.392)],
         0.007, STEEL_C, STEEL, n=6, pat=P_THREAD, lvl=1)


def sight_plate(g, c, w, h, t):
    """Nişangâh levhası (TM şekil 124): iki sütun üç sıra delikli, köşeleri yuvarlak kalın sac; c orta, normal z."""
    holes = [circle(dx, dy, 0.0065, 8) for dx in (-w * 0.22, w * 0.22) for dy in (-h * 0.3, 0.0, h * 0.3)]
    plate2s(g, rrect(-w / 2, -h / 2, w / 2, h / 2, 0.008, 2), holes, t, Tr(*c), STEEL_C, STEEL)


def sights(g):
    """Doğrudan atış nişangâhları (TM 1942 şekil 30; 1944 şekil 124, par.87): ön dökümün üst köşelerinden kamalı (KEY), iki
    flanşlı kollar dışa ve biraz yukarı; dirsekte arka nişangâh levhası (altı delikli, dirseğe kaynaklı), dışında beyaz boyalı
    delikli gez diski; dirsekten namluya paralel çubuk, ucunda ön levha ve dışında telli halka; kol ile çubuk arasında üçgen
    takviye. Solda yan, sağda yükseliş nişangâhı."""
    for s in (1, -1):
        X = lambda x: s * x
        z = 0.47
        r0 = Vector((X(0.137), 0.27, z))
        E = Vector((X(0.56), 0.40, z))
        F = Vector((X(0.56), 0.40, 1.14))
        u = (E - r0).normalized()
        n = (Vector((0, 1, 0)) - u * u.y).normalized()
        # kök: iki flanş, dört cıvata, enine kama ve zincirli pimi
        for k, (r, t) in enumerate(((0.040, 0.012), (0.038, 0.012))):
            cyl(g, tuple(r0 + u * (0.006 + 0.0125 * k)), r, t, u, n=18, bev=0.002)
        with g.lvl(1):
            box(g, (0, 0, 0), (0.012, 0.10, 0.009), STEEL_C, STEEL, M=frame_of(u.cross(n), n, u, tuple(r0 + u * 0.0125)), bev=0.002)
        with g.lvl(2):
            M = Tr(*(r0 + u * 0.0245)) @ frame(u)
            for k in range(4):
                a = math.pi / 4 + k * math.pi / 2
                nut(g, tuple(M @ Vector((0.029 * math.cos(a), 0.029 * math.sin(a), 0))), tuple(u), 0.009, washer=False, col=STEEL_C,
                    cls=STEEL)
            pin_chain(g, tuple(r0 + u * 0.0125 + n * 0.05), tuple(n), L=0.02, r=0.0035, chain=0.06)
        # kol (hafif konik), dirsek, çubuk, ön uç
        cylp(g, r0 + u * 0.024, E - u * 0.022, 0.019, n=14, r2=0.017)
        cyl(g, (E.x, E.y, z + 0.008), 0.027, 0.07, 'z', n=16, bev=0.004)
        cylp(g, (E.x, E.y, z + 0.04), F - Vector((0, 0, 0.018)), 0.016, n=12)
        cyl(g, tuple(F), 0.021, 0.04, 'z', n=14, bev=0.003)
        # üçgen takviye (kolun ve çubuğun eksenlerinde, iç önde)
        plate2s(g, [(0.0, 0.0), (0.15, 0.0), (0.0, 0.17)], [], 0.006, frame_of(-u, Vector((0, 0, 1)), (-u).cross(Vector((0, 0, 1))), tuple(E)))
        # arka: levha dirseğin arka yüzünde, dışında gez diski (beyaz boyalı, ortası delik)
        zr = z - 0.031
        sight_plate(g, (X(0.61), 0.40, zr), 0.09, 0.11, 0.008)
        box(g, (X(0.66), 0.40, zr), (0.014, 0.02, 0.006), STEEL_C, STEEL)
        lathe(g, (X(0.70), 0.40, zr), 'z', [(0.0035, -0.0025), (0.036, -0.0025), (0.036, 0.0025), (0.0035, 0.0025)], 0xD4D2C8, PAINT,
              n=24, closed=True)
        torus(g, (X(0.70), 0.40, zr), 'z', 0.036, 0.0035, STEEL_C, STEEL, n=24, m=5)
        with g.lvl(1):
            torus(g, (X(0.70), 0.40, zr - 0.0025), 'z', 0.0095, 0.0018, BLACK_C, BLACK, n=12, m=4)
        # ön: levha çubuğun ucunda, dışında telli halka
        zf = F.z + 0.024
        sight_plate(g, (X(0.607), 0.40, zf), 0.085, 0.10, 0.008)
        box(g, (X(0.655), 0.40, zf), (0.012, 0.018, 0.006), STEEL_C, STEEL)
        ring_sight(g, (X(0.70), 0.40, zf), 0.042, rings=2, spokes=8, col=STEEL_C, cls=STEEL)
        with g.lvl(2):
            # levha kamaları (levhalar bunlarla sökülür, par.87)
            for (cx_, zz, ht) in ((0.61, zr, 0.055), (0.607, zf, 0.05)):
                box(g, (X(cx_), 0.40 + ht + 0.006, zz), (0.02, 0.014, 0.014), STEEL_C, STEEL, bev=0.002)


def gun_body(g):
    """Mekanizma kutusu (geri tepmeyen, beşikte kayar; TM şekil 5–6, 120): üst kısmı, namlu tüneli, arka levha ve tetik,
    şarjör kutusu (solda tarak ağzı, sağda boş tarak çıkışı, sağ menteşeli kapak, besleme tırnağı topuzu), burç, geri
    getirici ve genleşme borusu."""
    boxr(g, -0.10, 0.10, 0.0, 0.165, -0.33, 0.10, bev=0.008)
    plate(g, [(-0.10, 0.0), (0.10, 0.0), (0.10, 0.165), (-0.10, 0.165)], [circle(0, BY, 0.05, 20)], 0.10, 0.43, 'xy', bev=0.008)
    with g.lvl(1):
        for s in (1, -1):
            boxr(g, *sorted((s * 0.10, s * 0.112)), 0.15, 0.165, -0.33, 0.43, bev=0.002)
    # arka levha (dikey köşeleri yuvarlak), göbek, tetik ve kablo ucu
    boxr(g, -0.115, 0.115, -0.13, 0.20, -0.38, -0.345, bev=0.018)
    with g.lvl(1):
        cyl(g, (0, 0.04, -0.395), 0.046, 0.03, 'z', n=20, bev=0.004)
        box(g, (-0.07, 0.19, -0.392), (0.03, 0.025, 0.025), D, STEEL, bev=0.003)
        lever(g, (-0.03, 0.20, -0.385), (-0.01, 0.23, -0.40), 0.005, knob=0.009)
    with g.lvl(2):
        nut_ring(g, (0, 0.04, -0.38), (0, 0, -1), 0.07, 4, 0.014, a0=math.pi / 4)
    # şarjör kutusu
    boxr(g, -0.115, 0.115, 0.165, 0.30, -0.11, 0.34, bev=0.008)
    boxr(g, 0.113, 0.118, 0.175, 0.27, -0.06, 0.30, D, STEEL)
    boxr(g, -0.118, -0.113, 0.255, 0.285, -0.05, 0.30, D, STEEL)
    with g.lvl(1):
        for y in (0.172, 0.273):
            boxr(g, 0.112, 0.121, y - 0.003, y + 0.003, -0.065, 0.305, STEEL_C, STEEL)
    # kapak ve iki enine takviye kaburgası tek gövde (ayrı kaburga orta görünüşte silinip kara iz bırakıyordu)
    cov = [(-0.10, 0.30), (0.33, 0.30), (0.33, 0.312)]
    for z in (0.22, 0.0):
        cov += [(z + 0.008, 0.312), (z + 0.008, 0.318), (z - 0.008, 0.318), (z - 0.008, 0.312)]
    prism(g, cov + [(-0.10, 0.312)], -0.118, 0.118, 'zy')
    with g.lvl(1):
        hinge(g, (-0.118, 0.306, 0.115), 'z', 0.006, 0.40, 4)
        boxr(g, 0.112, 0.122, 0.286, 0.318, 0.10, 0.13, STEEL_C, STEEL, bev=0.002)
    with g.lvl(1):
        lever(g, (0.05, 0.25, 0.342), (0.07, 0.28, 0.372), 0.006, knob=0.013)
        cyl(g, (-0.05, 0.27, 0.35), 0.01, 0.02, 'z', BRIGHT_C, BRIGHT, n=10)
    tag1(g, (0.0, 0.232, -0.111), (0, 0, -1), (0, 1, 0), 0.10, 0.05)
    # burç
    lathe(g, (0, BY, 0), 'z', [(0.049, 0.51), (0.072, 0.51), (0.072, 0.57), (0.066, 0.585), (0.049, 0.585)], n=28, closed=True,
          lvl=1)
    with g.lvl(2):
        nut_ring(g, (0, BY, 0.51), (0, 0, 1), 0.064, 3, 0.01, col=STEEL_C, cls=STEEL)
    # geri getirici (namlunun 0,135 m altında, döküm gövdenin alt ön ağzından çıkar; TM şekil 5, par.14): gövde, bant
    # kelepçesi, önde kelepçe bileziği (üstünde doldurma vidası), bileziğin üst önüne vidalı genleşme borusu (tahliye vidası)
    lathe(g, (0, RY, 0), 'z', [(0.0, 0.30), (0.040, 0.30), (0.046, 0.31), (0.046, 0.855), (0.052, 0.862), (0.052, 0.932),
                               (0.047, 0.94), (0.0, 0.94)], n=22)
    lathe(g, (0, RY + 0.010, 0), 'z', [(0.0, 0.935), (0.032, 0.935), (0.032, 1.14), (0.029, 1.15), (0.0, 1.152)], n=18)
    with g.lvl(1):
        cyl(g, (0, RY, 0.62), 0.049, 0.02, 'z', n=22)
        cyl(g, (0, RY + 0.010, 1.08), 0.0335, 0.012, 'z', n=18)
    with g.lvl(2):
        nut(g, (0, RY + 0.046, 0.70), UP, 0.016, col=STEEL_C, cls=STEEL)
        nut(g, (0, RY + 0.052, 0.90), UP, 0.014, col=STEEL_C, cls=STEEL, washer=False)
        nut(g, (0, RY + 0.042, 1.115), UP, 0.012, col=STEEL_C, cls=STEEL, washer=False)
        nut(g, (0, RY + 0.010, 1.152), (0, 0, 1), 0.016, col=STEEL_C, cls=STEEL, washer=False)


def tray_clip(g):
    """Tarak tablası (solda, şarjör kutusunun ağzına; TM şekil 46) ve üstünde fişekleri aşağıda dolu 10'luk tarak."""
    x0, x1 = 0.112, 0.682
    y0, slope = 0.185, 0.03
    yf = lambda x: y0 + (x - x0) * slope / (x1 - x0)
    sheet(g, (x0, y0, -0.02), (x1 - x0, slope, 0), (0, 0, 0.35), 0.004)
    sheet(g, (x0, y0, -0.02), (x1 - x0, slope, 0), (0, 0.06, 0), 0.004)
    sheet(g, (x1, y0 + slope, -0.02), (0, 0, 0.35), (0, 0.03, 0), 0.004)
    sheet(g, (x0, y0, 0.33), (x1 - x0, slope, 0), (0, -0.018, 0.004), 0.004)
    # destekler ve mandal kolları
    for z in (0.03, 0.27):
        hexa(g, [(0.112, 0.12, z - 0.006), (0.112, 0.12, z + 0.006), (0.112, y0 - 0.002, z + 0.006), (0.112, y0 - 0.002, z - 0.006),
                 (0.30, yf(0.30) - 0.004, z - 0.006), (0.30, yf(0.30) - 0.004, z + 0.006), (0.30, yf(0.30) - 0.002, z + 0.006),
                 (0.30, yf(0.30) - 0.002, z - 0.006)])
    with g.lvl(1):
        for z in (-0.02, 0.33):
            lever(g, (0.125, y0 + 0.01, z), (0.14, y0 + 0.05, z + (0.012 if z < 0 else -0.012)), 0.004, knob=0.008)
    # tarak
    xs = 0.15
    p0 = Vector((xs, yf(xs) + 0.0295, -0.012))
    p1 = Vector((xs + 0.495, yf(xs + 0.495) + 0.0295, -0.012))
    xax = (p1 - p0).normalized()
    M = frame_of(xax, Vector((0, 0, 1)).cross(xax).normalized(), Vector((0, 0, 1)), tuple(p0))
    clip37(g, M, n=10, lvl=1)   # düzey 1: 3.400 üçgen; uzakta tabla boş görünür


# ================================================================ geri tepen kısım: namlu
def recoil(g):
    with g.part('recoil'):
        # kızak yüzeyi (burçta kayar, grafitli gres) ve tüp
        lathe(g, (0, BY, 0), 'z', [(0.0, 0.40), (0.0475, 0.40), (0.0475, 0.86)], BRIGHT_C, BRIGHT, n=28)
        lathe(g, (0, BY, 0), 'z', [(0.0475, 0.86), (0.0375, 1.0), (0.0375, 1.40), (0.0325, 2.30), (0.0325, 2.312)], n=28)
        lathe(g, (0, BY, 0), 'z', [(0.0325, 2.312), (0.031, 2.32), (0.0185, 2.32), (0.0185, 2.12), (0.0, 2.12)], STEEL_C, STEEL, n=28)
        with g.lvl(1):
            cyl(g, (0, BY, 0.865), 0.0478, 0.008, 'z', STEEL_C, STEEL, n=28, caps=False)
    for z in (0.62, 0.76):
        g.oil.append(((0, TY + BY + 0.047, TZ + z), 0.05))
    g.oil.append(((0, TY + BY, TZ + 0.59), 0.07))


# ================================================================ bağlantı: denge zinciri
def link(g):
    A = Vector((EQX, EQY, EQZ0))
    B = Vector((EQX, TY, TZ + LUG_DZ))
    la, lb = g.link(tuple(A), tuple(B))
    dmin, dmax = g.link_span(0)
    print('ZINCIR dmin %.3f dmax %.3f' % (dmin, dmax))
    u = (B - A).normalized()
    with g.part(la):
        # döner kılavuz: arka kapaktaki yuvada top, zincir ağzı
        sphere(g, tuple(A), 0.025, STEEL_C, STEEL, n=14, m=7)
        cylp(g, A + u * 0.019, A + u * 0.038, 0.014, STEEL_C, STEEL, n=12, r2=0.017)
    v = (A - B).normalized()
    with g.part(lb):
        cyl(g, tuple(B), 0.022, 0.026, 'x', STEEL_C, STEEL, n=14)
        cylp(g, B + v * 0.018, B + v * 0.30, 0.011, STEEL_C, STEEL, n=10)
        cylp(g, B + v * 0.29, B + v * 0.32, 0.016, STEEL_C, STEEL, n=10)
        chain(g, [B + v * 0.315, B + v * (dmax + 0.02)], pitch=0.032, w=0.022, r=0.0042, lvl=1)


# ================================================================ dokuda boyanan ayrıntı
def paint(P):
    """Delikli saclar geometride değil, dokuda: koyu delik, çevresinde ince pres kenarı, kabartmada 4 mm çukur.
    Platform (TM 1942 şekil 30): şaşırtmalı sıralar, yalnız üst yüzde (oturak kanatları dahil, menteşeli levhalar hariç).
    Şasi güverteleri (TM şekil 36, 41, 47): Ø4,2 cm, deck_holes sırası (uzak görünüşü parçalamasın diye 2026-12-19'da
    geometriden dokuya alındı)."""
    import numpy as np

    def mark(hole, rim):
        P.C = np.where(hole[..., None], P.C * 0.07, P.C)
        P.C = np.where(rim[..., None], P.C * 0.80, P.C)
        P.H = P.H - 0.004 * hole

    top = P.cover & (P.pid == P.PID['yaw']) & (P.ny > 0.9) & (np.abs(P.y - PF1) < 0.0015) & (P.cls == P.K.PAINT)
    ax_ = np.abs(P.x)
    inside = ((ax_ < 0.64) & (P.z > -0.80) & (P.z < 0.36)) | ((ax_ > 0.70) & (ax_ < 0.85) & (P.z > -0.80) & (P.z < -0.52))
    m = top & inside
    if m.any():
        pitch = 0.11
        dz = pitch * 0.866
        row = np.floor((P.z + 0.80) / dz)
        zc = -0.80 + (row + 0.5) * dz
        off = np.mod(row, 2) * pitch * 0.5
        xc = np.floor((P.x - off) / pitch + 0.5) * pitch + off
        d = np.sqrt((P.x - xc) ** 2 + (P.z - zc) ** 2)
        mark(m & (d < 0.0125), m & (d >= 0.0125) & (d < 0.0175))
    top = P.cover & (P.pid == P.PID['base']) & (P.ny > 0.9) & (np.abs(P.y - (DECK + 0.01)) < 0.0015) & (P.cls == P.K.PAINT)
    for (z0, z1) in DECKS:
        m = top & (np.abs(P.x) < SM_O) & (P.z > z0) & (P.z < z1)
        if not m.any():
            continue
        idx = np.nonzero(m)
        xs, zs = P.x[idx], P.z[idx]
        d = np.full(xs.shape, 9.0)
        for (hx, hz) in deck_holes(z0, z1):
            d = np.minimum(d, np.hypot(xs - hx, zs - hz))
        hole = np.zeros(m.shape, bool)
        rim = np.zeros(m.shape, bool)
        hole[idx] = d < 0.019
        rim[idx] = (d >= 0.019) & (d < 0.0245)
        mark(hole, rim)
