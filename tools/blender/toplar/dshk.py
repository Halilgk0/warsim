# 12,7 mm DŞK obr. 1938 ağır makineli tüfeği, Kolesnikov universal sehpasında (obr. 1938) uçaksavar duruşunda: ayrıntılı
# model (2026-12-19).
# Kaynaklar: NSD 1971 kılavuzu "12,7-мм крупнокалиберный пулемет ДШК обр. 1938 г. и ДШКМ" (kaynak/NSD1971_DShK_djvu.txt):
# §§54–56 namlu, ağız freni, arpacık; §§71–77 sehpa, sallanan kısım, doldurma kolu, tekerlek takımı, kalkan; §141 1938 tambur
# besleme; §142 1942'ye dek yapılan gez; §§212–215 uçaksavar nişangâhı obr. 1938; §§261–264 uçaksavar kurulumu; şekiller 2,
# 50–62, 75, 100, 120. Fotoğraflar ref/dshk 01–23 (kaynak.txt): müze sehpaları (Çernogolovka, Moskova, Pışma, Batey haOsef,
# Pekin, Hanoi, St. Petersburg), dönem fotoğrafları (Leningrad RIA 594303, Mitridat 1944, Moskova PVO 1941).
# Ölçüler: toplam boy 1,626 m, namlu 1,069 m (kılavuz). Öteki ölçüler şek. 2, 62 ve 100'ün ölçeğinden ve fotoğraflardan
# tahmin (cikti/dshk/plan.md): mil yüksekliği, ayak açıları, kutu, nişangâh yükseklikleri, omuz dayanağı.
# Uçaksavar duruşu (§§261–264, şek. 100, 120): tekerlekler ve kalkan sökülür, ön ayaklar açılır, hortum (arka ayak) kaldırılır;
# omuz dayanağı (наплечник, şek. 62) ve 1938 halka nişangâhı takılır. Sökülen tekerlek takımı sağ arkada yerde durur.
# Düzen (nişancının solu +x):
#   SOL: düşey nişan tabanı (основание вертикальной наводки: mil göbeğini saran iki yarım bilezik, kaba sıkma çubuğu,
#        pencereli çıkıntı, sıkma somunu ve kolu; ince nişan vidası ve küçük el çarkı, ince sıkma cıvatası), kutu dirseği ve
#        mandalı, 50'lik kutu (коробка-магазин). Şerit kutudan tamburun sol penceresine girer. Gövdede arka bağlama milinin kolu.
#   SAĞ: doldurma kolu (рукоятка перезаряжания: kanca, çubuk, kızak, ahşap tutamaklı üzengi) ve kılavuzu; gövdede sürgü kolu
#        ve onu çatalıyla tutan besleme kolu (рычаг-подаватель); boş şerit sağ pencereden çıkar; omuz dayanağının tabanı alt
#        sallanan masanın büyük dik çıkıntısında; uçaksavar nişangâhı (eyer, kelepçe menteşesi, cetvel, kızak, ön göz, tahrik
#        çubuğu ve kollu tahrik kutusu).
#   ÜST: tambur besleme (kapak önde menteşeli, mandal arkada), 1942'ye dek yapılan gez (çerçevesi kaldırılmış) ve ona bağlı
#        uçaksavar arka gözü.
#   ARKA: iki ahşap tutamak, iki U kulak (скобы), kelebek tetik, emniyet, tampon.
# Parçalar:
#   base: göbek ve tabla, yarık bilezik (sıkma kulakları, cıvata, kol), yürür kilidi (boş oluk, açık bağlantı), üç ayak
#         (menteşeler; hortumda koni stoper, ön ayak kilidi, katlı oturak, kürek ve tırabzanlar; ön ayaklarda teleskop bilezik,
#         sivri uç ve tabla), tekerlek takımı, iki yedek kutu (biri açık), boş kovanlar
#   yaw: döner çatal (flanş, gövde, iki yanak, göbekler, kalkan kulakları ve döner mandallar, sallanan mil, pullar, somunlar)
#   pitch: alt sallanan masa (mil kulağı, kayıt yüzü, amortisör yuvası, arka dirsek ve kızak rayları, kovan saptırıcı, büyük
#          dik çıkıntı), düşey nişan tabanı, kutu ve şerit, doldurma kolu, omuz dayanağı
#   recoil: üst sallanan masa (muylu yuvaları, kapaklar, gergi cıvataları, ön köprü ve amortisör çubuğu), DŞK (gövde, tambur
#           besleme, gez, arka levha, tutamaklar, tetik, namlu, gaz düzeni, arpacık, ağız freni), arka bağlama kızağı ve mili,
#           uçaksavar nişangâhı (silaha kelepçeli: geri tepmede silahla gider)
# Boya: DŞK'ya ve Kolesnikov sehpasına özgü belge yok; GAU KA 16.08.1941 yazısı (TsAMO 81-12104-327) topçu silahları için 4BO
# koruyucu yeşil (aa76 ile aynı). Silahın kendisi karartılmış çelik (boyasız), tutamaklar ahşap.
# Somun ve perçinler kendi işlevlerimizle (nut, rv; aa76'dan).
import random
from toplar_kit import *

BOYA = 0x4E5B33        # 4BO koruyucu yeşil (oyunun Sovyet topları: structures.ts GUN_PAINT aa61k/aa85)
PRIMER = 0x6A3A2A      # demir oksitli kırmızı-kahve astar (železnyj surik)
WEAR = 1.0             # cephede yıpranmış
DUST = 0x8E836C        # Doğu cephesi balçık toprağının gri-kahve tozu
MUD = 0x4A3F31         # kara topraklı çamur
PITCH = (0.0, 1.42, -0.085)   # sallanan mil: tablanın 0,24 üstünde, döner eksenin 0,085 arkasında (şek. 100, tahmin)
TIP = (0.0, 0.128, 0.97)      # ağız freninin ucu (namlu ekseni milin 0,128 üstünde)
ELEV = (-10.0, 80.0)          # kılavuz: uçaksavar duruşunda 78–80°; -10 tahmin
RECOIL = (0.03, 0.03)         # bilgi: üst sallanan masa amortisöre karşı kayar (tahmin)
BEVEL = 0.004
SOOT = 0.32
LOD_TRIS = (16000, 3000)

GUN = 0x2B2D2F         # silah: karartılmış (oksitli) çelik
SIGHT = 0x2F3134       # nişangâh: karartılmış çelik
WOODG = 0x5C4027       # tutamak ahşabı (yağlı kayın)
RED = 0x8E2A22         # B-32 mermisinin kırmızı bandı
TY, TZ = PITCH[1], PITCH[2]
BY = 0.128             # namlu ekseni (mile göre)
RX = 0.044             # gövde yarı eni
RV0, RV1 = 0.056, 0.176  # gövde altı ve üstü
RS0, RS1 = -0.545, 0.010  # gövde arkası ve önü
TAB0, TAB1 = 1.137, 1.157  # tabla
COL0, COL1 = 1.157, 1.205  # bilezik
COL_RI, COL_RO = 0.1065, 0.136
FL0, FL1, FL_R = 1.159, 1.203, 0.105  # döner çatalın flanşı
HINGE_Y, HINGE_R = 1.100, 0.075        # ayak menteşeleri
LEGS = ((180.0, 63.0, 0.022), (52.0, 65.0, 0.021), (-52.0, 65.0, 0.021))  # (yön, eğim, boru yarıçapı)
BOX = (0.130, -0.045, -0.285)  # kutunun iç-alt-arka köşesi (göreli)
BW, BH, BL = 0.125, 0.235, 0.255  # kutu: en, boy (kapakla), uzunluk


def lerp(a, b, t):
    return a + (b - a) * t


def ellipse(cz, cy, rz, ry, n=24):
    return [(cz + rz * math.cos(2 * math.pi * k / n), cy + ry * math.sin(2 * math.pi * k / n)) for k in range(n)]


def nut(g, c, normal, s, h=None, col=None, cls=PAINT, washer=True, lvl=2):
    """Altıgen somun ya da cıvata başı: c yüzeyde, normal dışa; s anahtar ağzı."""
    h = h or s * 0.55
    base = h * 0.24 if washer else 0.0
    with g.at(Tr(*c) @ frame(normal)):
        if washer:
            cyl(g, (0, 0, base / 2), s * 0.82, base, 'z', col, cls, n=12, lvl=lvl)
        cyl(g, (0, 0, base + h / 2), s / math.sqrt(3), h, 'z', col, cls, n=6, lvl=lvl, bev=s * 0.06)


def rv(g, c, normal, r, col=None, cls=PAINT, lvl=2):
    """Yuvarlak başlı perçin (hafif: 6 kenar)."""
    lathe(g, (0, 0, 0), 'z', [(r, 0.0), (r * 0.8, r * 0.38), (0.0, r * 0.62)], col, cls, n=6, M=Tr(*c) @ frame(normal), lvl=lvl)


class Drop:
    """Kitin biçimini kurar, verilen yönlere bakan düz yüzlerini atarak ekler (gizli yüzler: aa76)."""

    def __init__(self, g, *dirs):
        self._g, self._dirs = g, [Vector(d) for d in dirs]

    def __getattr__(self, name):
        return getattr(self._g, name)

    def put(self, bm, *a, **k):
        bm.normal_update()
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if any(f.normal.dot(d) > 0.95 for d in self._dirs)], context='FACES')
        self._g.put(bm, *a, **k)


UP, DOWN = (0, 1, 0), (0, -1, 0)
FWD, BACK = (0, 0, 1), (0, 0, -1)


def open_box(g, x0, x1, y0, y1, z0, z1, t, col=None, cls=PAINT, pat=None, lvl=None):
    """Üstü açık ince duvarlı kutu: dış kabuk ve kenar ile iç astar iki ayrı ada (aa76)."""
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


def ring(g, c, axis, r0, r1, L, col=None, cls=PAINT, n=16, lvl=None, M=None, a0=0.0, a1=None):
    """Delikli halka (pul, bilezik, yatak): r0 iç, r1 dış yarıçap, L boy."""
    lathe(g, c, axis, [(r0, -L / 2), (r1, -L / 2), (r1, L / 2), (r0, L / 2)], col, cls, n=n, closed=True, M=M, lvl=lvl, a0=a0, a1=a1)


def bar(g, pts, w, t, up=(0, 1, 0), col=None, cls=PAINT, lvl=None, pat=None):
    """Yassı çubuk (çokgen çizgi boyunca): en w (up'a dik), kalınlık t (up yönünde)."""
    sweep(g, pts, [(-w / 2, -t / 2), (w / 2, -t / 2), (w / 2, t / 2), (-w / 2, t / 2)], col, cls, up=up, lvl=lvl, pat=pat)


def roundbar(w, t, n=3):
    """Kenarları yuvarlatılmış yassı kesit (sweep için)."""
    r = min(w, t) * 0.45
    return rrect(-w / 2, -t / 2, w / 2, t / 2, r, n)


def cotter(g, c, axis, r=0.0016, lvl=2):
    """Kopilya: mil ucunda halka başı ve iki bacak (eksen axis'e dik geçer)."""
    with g.at(Tr(*c) @ frame(axis)):
        torus(g, (0.0, 0.0, 0.0), 'x', r * 2.6, r * 0.75, STEEL_C, STEEL, n=8, m=4, lvl=lvl)
        for s in (-1, 1):
            cylp(g, (0.0, s * r * 0.8, -r * 2.2), (0.0, s * r * 0.8 - 0.001, -r * 9), r * 0.7, STEEL_C, STEEL, n=4, lvl=lvl)


# ---------------------------------------------------------------- mühimmat
CASE = [(0.0, 0.0), (0.0103, 0.0), (0.0109, 0.0012), (0.0109, 0.0036), (0.0099, 0.0047), (0.0099, 0.0062), (0.0108, 0.0076),
        (0.0105, 0.0775), (0.0077, 0.0885), (0.0073, 0.0905), (0.0072, 0.108)]


def cartridge(g, p, d, lvl=1, n=8, link=True):
    """12,7×108 fişek, B-32 zırh delici yakıcı mermi (kara uç, kırmızı bant); link: şerit halkası (kovanın ortasında)."""
    M, _ = look(p, Vector(p) + Vector(d))
    with g.at(M):
        lathe(g, (0, 0, 0), 'z', CASE + [(0.0064, 0.108)], BRASS_C, BRASS, n=n, lvl=lvl)
        lathe(g, (0, 0, 0), 'z', [(0.0063, 0.1066), (0.0065, 0.1075), (0.0065, 0.117), (0.0060, 0.126), (0.0050, 0.1325),
                                  (0.0045, 0.1355)], COPPER_C, COPPER, n=n, lvl=lvl)
        lathe(g, (0, 0, 0), 'z', [(0.0045, 0.1355), (0.0038, 0.1385)], RED, PAINT, n=n, lvl=lvl)
        lathe(g, (0, 0, 0), 'z', [(0.0038, 0.1385), (0.0024, 0.1430), (0.0010, 0.1462), (0.0, 0.1475)], BLACK_C, BLACK, n=n, lvl=lvl)
        if link:
            with g.lvl(1):     # düzey 2'de orta görünüşte kovanda kara iz bırakıyordu
                ring(g, (0, 0, 0.046), 'z', 0.0106, 0.0116, 0.016, STEEL_C, STEEL, n=8)


def spent_case(g, p, d, lvl=2):
    """Boş kovan: ağzı açık."""
    M, _ = look(p, Vector(p) + Vector(d))
    with g.at(M):
        lathe(g, (0, 0, 0), 'z', CASE + [(0.0064, 0.108), (0.0064, 0.099), (0.0, 0.099)], BRASS_C, BRASS, n=8, lvl=lvl)


def ammo_box(g, M, lid_open=0.0, beads2=True, belt_top=False, z0=-0.074, n=7):
    """50'lik şerit kutusu (коробка-магазин): yerel x 0 (iç) → BW (dış, kapak menteşesi), y 0 → BH, z ±BL/2 (+z önde).
    Gövde ince sac (dış kabuk + iç astar), sıkılmış nervürler; kapak dış üst kenarda menteşeli, üstünde yatık yassı sap (müze
    fotoğrafı, Çernogolovka), önde yaylı mandal. belt_top: açık kutuda şeridin üst katı (beş fişek yan yana, dipleri z0'da)."""
    HB = BH - 0.010            # gövdenin üstü
    L2 = BL / 2
    closed = lid_open == 0.0 and not belt_top   # kapalı kutu içsiz tek gövde: seyreltmede kapak çökünce kara iç görünmesin
    with g.at(M):
        with g.lvl(0):
            if closed:
                boxr(Drop(g, UP), 0.0, BW, 0.0, HB, -L2, L2, None, PAINT)
            else:
                open_box(g, 0.0, BW, 0.0, HB, -L2, L2, 0.0015)
        # kapak: ters açık kutu (kapalıda dolu kapak), menteşe çevresinde döner
        with g.at(Tr(BW, HB, 0.0) @ Rz(-lid_open) @ Tr(-BW, -HB, 0.0)):
            if closed:
                boxr(Drop(g, DOWN), -0.002, BW + 0.002, HB - 0.002, HB + 0.012, -L2 - 0.002, L2 + 0.002, None, PAINT, bev=0.0012)
            else:
                with g.at(Tr(0.0, HB + 0.012, 0.0) @ Sc(1.0, -1.0, 1.0)):
                    open_box(g, -0.002, BW + 0.002, 0.0, 0.014, -L2 - 0.002, L2 + 0.002, 0.0015)
            with g.lvl(1):
                for x in (0.024, BW - 0.024):     # kapakta boyuna sıkılmış nervürler
                    cylp(g, (x, HB + 0.012, -L2 + 0.02), (x, HB + 0.012, L2 - 0.02), 0.0028, None, PAINT, n=6)
                # yatık yassı sap ve iki kulağı
                for z in (-0.080, 0.080):
                    box(g, (BW / 2, HB + 0.0145, z), (0.016, 0.005, 0.010), None, PAINT, bev=0.0012)
                bar(g, [(BW / 2, HB + 0.0150, -0.080), (BW / 2, HB + 0.0185, -0.062), (BW / 2, HB + 0.0185, 0.062), (BW / 2, HB + 0.0150, 0.080)],
                    0.013, 0.003, up=(0, 1, 0), col=STEEL_C, cls=STEEL)
                # önde yaylı mandal (kapağın ön eteğinden sarkar)
                box(g, (BW / 2, HB - 0.006, L2 + 0.0035), (0.022, 0.026, 0.003), STEEL_C, STEEL, bev=0.0008)
            with g.lvl(2):
                for z in (-0.080, 0.080):
                    cyl(g, (BW / 2, HB + 0.0155, z), 0.0016, 0.018, 'x', STEEL_C, STEEL, n=6)
        with g.lvl(1):
            box(g, (BW / 2, HB - 0.024, L2 + 0.002), (0.016, 0.006, 0.004), None, PAINT, bev=0.001)   # mandal tırnağı
            # menteşe (dış üst kenarda, z boyunca)
            for k in range(5):
                z = -L2 + 0.02 + k * (BL - 0.04) / 4
                cyl(g, (BW + 0.0025, HB + 0.001, z), 0.0035, 0.024, 'z', None, PAINT, n=8)
            cyl(g, (BW + 0.0025, HB + 0.001, 0.0), 0.0014, BL - 0.02, 'z', STEEL_C, STEEL, n=6, lvl=2)
            # sıkılmış nervürler (uzun yanlarda ve uçlarda)
            for xs in ((BW, 0.0) if beads2 else (BW,)):
                for y in (0.06, 0.14):
                    cylp(g, (xs, y, -L2 + 0.025), (xs, y, L2 - 0.025), 0.0035, None, PAINT, n=6)
            for zs in (-L2, L2):
                cylp(g, (BW * 0.5, 0.03, zs), (BW * 0.5, HB - 0.045, zs), 0.003, None, PAINT, n=6)
        if belt_top:
            for k in range(5):
                cartridge(g, (0.0145 + k * 0.024, HB - 0.016, z0), (0, 0, 1), lvl=1, n=n)


def cast_wheel(g, c, side):
    """Sehpanın tekerleği (döküm, 10 kollu, dolu lastik bandajlı); mili x ekseninde, side dış yön (+1/-1)."""
    c = Vector(c)
    lathe(g, c, 'x', [(0.186, -0.022), (0.206, -0.022), (0.210, -0.016), (0.210, 0.016), (0.206, 0.022), (0.186, 0.022)],
          RUBBER_C, RUBBER, n=36, closed=True)
    lathe(g, c, 'x', [(0.158, -0.026), (0.187, -0.026), (0.187, 0.026), (0.158, 0.026)], None, PAINT, n=36, closed=True)
    ring(g, c, 'x', 0.026, 0.050, 0.09, None, PAINT, n=20)
    lathe(g, c + Vector((side * 0.045, 0, 0)), 'x', [(0.040, 0.0), (0.038, side * 0.008), (0.030, side * 0.016), (0.0, side * 0.018)],
          None, PAINT, n=16)
    for k in range(10):
        a = 2 * math.pi * k / 10 + 0.1
        u = Vector((0, math.sin(a), -math.cos(a)))
        sweep(g, [c + u * 0.046, c + u * 0.162], [(-0.011, -0.010), (0.0, -0.012), (0.011, -0.010), (0.011, 0.010), (0.0, 0.012), (-0.011, 0.010)],
              None, PAINT, up=(1, 0, 0), scale=[1.0, 0.72])
    with g.lvl(2):
        for k in range(8):
            a = 2 * math.pi * k / 8
            nut(g, tuple(c + Vector((side * 0.045, 0.044 * math.sin(a), -0.044 * math.cos(a)))), (side, 0, 0), 0.013, col=STEEL_C,
                cls=STEEL, washer=False)


# ================================================================ taban
def build(g):
    base(g)
    yaw(g)
    pitch(g)
    recoil(g)


def base(g):
    with g.part('base'):
        head(g)
        for phi, ang, r in LEGS:
            leg(g, phi, ang, r)
        ground(g)


def head(g):
    # Göbek ve tabla tek döküm; üst yüzü döner çatalın altında (gizli yüz atılır)
    prof = [(0.0, 0.993), (0.026, 0.993), (0.040, 1.000), (0.051, 1.015), (0.056, 1.034), (0.056, 1.112), (0.070, 1.120),
            (0.100, 1.127), (0.116, 1.132), (0.121, TAB0 + 0.002), (0.121, TAB1 - 0.004), (0.117, TAB1), (0.0, TAB1)]
    lathe(Drop(g, UP), (0, 0, 0), 'y', prof, None, PAINT, n=36)
    # göbeğin altında döküm kaburgalar (ayak kulakları arasında)
    with g.lvl(1):
        for phi in (0.0, 116.0, -116.0):
            with g.at(Ry(math.radians(phi))):
                prism(g, [(0.050, 1.020), (0.056, 1.020), (0.088, 1.118), (0.056, 1.118)], -0.006, 0.006, 'zy', None, PAINT)
    # Yarık bilezik (хомут): döner çatalı sıkar; yarık sağ arkada
    a_c = 0.75 * math.pi
    gap = 0.11
    cp = [(COL_RI, COL0), (COL_RO - 0.004, COL0), (COL_RO, COL0 + 0.004), (COL_RO, 1.171), (COL_RO - 0.0025, 1.1735),
          (COL_RO - 0.0025, 1.1775), (COL_RO, 1.180), (COL_RO, 1.186), (COL_RO - 0.0025, 1.1885), (COL_RO - 0.0025, 1.1925),
          (COL_RO, 1.195), (COL_RO, COL1 - 0.004), (COL_RO - 0.004, COL1), (COL_RI, COL1)]
    lathe(g, (0, 0, 0), 'y', cp, None, PAINT, n=40, closed=True, a0=a_c + gap / 2, a1=a_c + 2 * math.pi - gap / 2)
    u = Vector((math.cos(a_c), 0.0, -math.sin(a_c)))
    with g.at(basis(tuple(u * 0.133 + Vector((0, 1.181, 0))), tuple(u), (0, 1, 0))):
        for s in (-1, 1):
            box(g, (s * 0.0135, 0.0, 0.0), (0.012, 0.036, 0.017), None, PAINT, bev=0.002)
        with g.lvl(1):
            cyl(g, (0.0, 0.0, 0.002), 0.0045, 0.050, 'x', STEEL_C, STEEL, n=8)
            nut(g, (-0.0195, 0.0, 0.002), (-1, 0, 0), 0.013, col=STEEL_C, cls=STEEL, washer=False, lvl=1)
            # sıkma kolu: göbekten aşağı ve yana (topun sallanma alanının içinde kalır)
            cyl(g, (0.0235, 0.0, 0.002), 0.008, 0.008, 'x', STEEL_C, STEEL, n=10)
            cylp(g, (0.026, -0.004, 0.002), (0.034, -0.080, -0.009), 0.0042, STEEL_C, STEEL, n=8, r2=0.0036)
            sphere(g, (0.0345, -0.0855, -0.010), 0.0075, BLACK_C, BLACK, n=10, m=6)
    # Yürür kilidi (ön, tablanın altında): boş mil oluğu, açık bağlantı ve kilit kolu
    with g.lvl(1):
        for s in (-1, 1):
            prism(g, [(0.062, 1.131), (0.062, 1.084), (0.070, 1.078), (0.092, 1.078), (0.100, 1.088), (0.100, 1.128)],
                  s * 0.012, s * 0.020, 'zy', None, PAINT, bev=0.002)
        box(g, (0.0, 1.124, 0.081), (0.024, 0.012, 0.036), None, PAINT, bev=0.002)
        # açık bağlantı (откидная муфта): alttaki pimde sarkan yarım halka
        cyl(g, (0.0, 1.083, 0.096), 0.0042, 0.046, 'x', STEEL_C, STEEL, n=8)
        torus(g, (0.0, 1.060, 0.107), 'x', 0.018, 0.004, None, PAINT, n=10, m=5, a0=-0.3, a1=math.pi * 0.95)
        lever(g, (0.022, 1.096, 0.084), (0.030, 1.070, 0.103), 0.0035, knob=0.006, lvl=1)
    # Ayak menteşe kulakları
    for phi, ang, r in LEGS:
        with g.at(Ry(math.radians(phi))):
            for s in (-1, 1):
                prism(g, [(0.044, 1.128), (0.044, 1.068), (0.062, 1.071), (0.081, 1.077), (0.093, 1.089), (0.097, 1.103),
                          (0.093, 1.117), (0.084, 1.124), (0.070, 1.127)], s * (r + 0.002), s * (r + 0.010), 'zy', None, PAINT, bev=0.002)
            with g.lvl(1):
                cyl(g, (0.0, HINGE_Y, HINGE_R), 0.0065, 2 * r + 0.026, 'x', BRIGHT_C, BRIGHT, n=10)
                nut(g, (r + 0.010, HINGE_Y, HINGE_R), (1, 0, 0), 0.016, col=STEEL_C, cls=STEEL, washer=True, lvl=1)
                nut(g, (-r - 0.010, HINGE_Y, HINGE_R), (-1, 0, 0), 0.016, col=STEEL_C, cls=STEEL, washer=False, lvl=1)
            cotter(g, (r + 0.0165, HINGE_Y, HINGE_R), (1, 0, 0))
            if phi == 180.0:
                # koni stoper (конический стопор): menteşenin altından geçen pim, sol ucunda halka kol
                with g.lvl(1):
                    cyl(g, (0.0, 1.079, 0.086), 0.0042, 2 * r + 0.030, 'x', BRIGHT_C, BRIGHT, n=8)
                    cyl(g, (-r - 0.018, 1.079, 0.086), 0.0042, 0.008, 'x', BRIGHT_C, BRIGHT, n=8, r2=0.0012)
                    torus(g, (r + 0.024, 1.079, 0.086), 'z', 0.010, 0.0025, STEEL_C, STEEL, n=12, m=5)
            with g.lvl(2):
                rv(g, (0.0, 1.110, 0.062), (0, 0.2, 1), 0.004)
    g.oil.append(((0.0, 1.16, 0.0), 0.16))
    for phi, ang, r in LEGS:
        a = math.radians(phi)
        g.oil.append(((HINGE_R * math.sin(a), HINGE_Y, HINGE_R * math.cos(a)), 0.04))
    with g.lvl(2):
        grease(g, (0.0, 1.110, -0.058), (0, 0, -1))


def leg(g, phi, ang, r):
    """Ayak: menteşe gözü, boru; arka ayakta (hortum) ön ayak kilidi, katlı oturak, kürek ve tırabzanlar; ön ayaklarda teleskop
    bilezik, sivri uç ve tabla. Yerel çerçeve: ayak +z yönünde dışa iner."""
    A = math.radians(ang)
    rear = phi == 180.0
    with g.at(Ry(math.radians(phi))):
        P = Vector((0.0, HINGE_Y, HINGE_R))
        d = Vector((0.0, -math.sin(A), math.cos(A)))
        nup = Vector((0.0, math.cos(A), math.sin(A)))     # ayağın üst yüzüne dik
        cyl(g, tuple(P), 0.019, 2 * r - 0.002, 'x', None, PAINT, n=16)
        if rear:
            yb = 0.050
            L = (HINGE_Y - yb) / math.sin(A)
            E = P + d * L
            cylp(g, P + d * 0.006, E, r, None, PAINT, n=14)
            # Hortumu saran bilezikler, kilit tabanı ve oturak levhası düzey 0'da: altlarındaki boru yüzü pişince kararır, uzak
            # görünüşte bunlar düşerse hortumda kara bant kalıyordu.
            # stoper ve ön ayak kilidi (şek. 51, 4): oturağın masa yanında, yürüyüşte katlanan ön ayakları tutar
            q = P + d * (L * 0.40)
            ring(g, tuple(q), tuple(d), r, r + 0.003, 0.050, None, PAINT, n=14)
            with g.at(basis(tuple(q + nup * r), tuple(nup), tuple(d))):
                box(g, (0.0, 0.0, 0.006), (0.026, 0.040, 0.014), None, PAINT, bev=0.002)
                with g.lvl(1):
                    box(g, (0.0, 0.0, 0.016), (0.010, 0.030, 0.008), None, PAINT, bev=0.0015)
                    cyl(g, (0.0, 0.0, 0.016), 0.0035, 0.030, 'x', BRIGHT_C, BRIGHT, n=8, lvl=2)
                    lever(g, (0.0155, 0.0, 0.016), (0.022, 0.030, 0.010), 0.0028, knob=0.005)
            # oturak-dirseklik (седло-подлокотники, şek. 51, 3): iki yarısı birbirine ve tabana menteşeli, katlı hâlde hortumun
            # üstünde; ucu masaya, geniş yanı hortumun ucuna bakar, her yarıda yuvarlak çukur. Taban hortumda yarık boru, sıkma
            # cıvatası ve kolu (вороток).
            q = P + d * (L * 0.60)
            qb = q - d * 0.098
            ring(g, tuple(qb), tuple(d), r, r + 0.005, 0.036, None, PAINT, n=14)
            with g.lvl(1):
                with g.at(basis(tuple(qb + nup * (r + 0.004)), tuple(nup), tuple(d))):
                    for s in (-1, 1):
                        box(g, (s * 0.009, 0.0, 0.006), (0.005, 0.026, 0.014), None, PAINT, bev=0.0012)
                    cyl(g, (0.0, 0.0, 0.009), 0.0032, 0.040, 'x', STEEL_C, STEEL, n=8)
                    cyl(g, (0.022, 0.0, 0.009), 0.0045, 0.006, 'x', STEEL_C, STEEL, n=10)
                    cylp(g, (0.024, 0.0, 0.009), (0.024, 0.0, 0.040), 0.0028, STEEL_C, STEEL, n=8)   # vorotok
                    cylp(g, (0.024, -0.014, 0.040), (0.024, 0.014, 0.040), 0.0028, STEEL_C, STEEL, n=8)
            with g.at(basis(tuple(q + nup * (r + 0.004)), tuple(nup), tuple(d))):
                heart = []
                for k in range(29):
                    t = 2 * math.pi * k / 29
                    hx = 0.080 * math.sin(t) ** 3
                    hy = 0.065 * math.cos(t) - 0.026 * math.cos(2 * t) - 0.010 * math.cos(3 * t) - 0.004 * math.cos(4 * t)
                    heart.append((hx, hy + 0.012))
                # ince levha: alt yüzü atılır (seyreltmede kalınlığı çökünce kara alt yüz kalmasın)
                plate(Drop(g, (0, 0, -1)), heart, [], 0.0, 0.005, 'xy', None, PAINT, bev=0.0015)
                with g.lvl(1):
                    for s in (-1, 1):   # yarıların yuvarlak çukurları (kabartma kenarlı)
                        torus(g, (s * 0.036, 0.028, 0.005), 'z', 0.024, 0.0022, None, PAINT, n=18, m=4)
                        lathe(g, (s * 0.036, 0.028, 0.005), 'z', [(0.022, 0.0), (0.012, -0.0018), (0.0, -0.0022)], None, PAINT, n=14, lvl=2)
                    cylp(g, (0.0, -0.066, 0.0055), (0.0, 0.034, 0.0055), 0.0032, None, PAINT, n=8)   # orta menteşe
                    cyl(g, (0.0, -0.073, 0.0), 0.0085, 0.032, 'x', None, PAINT, n=12)               # tabana menteşe
                    cyl(g, (0.0, -0.073, 0.0), 0.0035, 0.040, 'x', BRIGHT_C, BRIGHT, n=8, lvl=2)
                    box(g, (0.0, -0.086, -0.006), (0.024, 0.020, 0.010), None, PAINT, bev=0.002)
            with g.lvl(1):
                # tırabzanlar: hortumun iki yanında kıvrık halka
                for s in (-1, 1):
                    a0_, a1_ = P + d * (L * 0.78), P + d * (L * 0.93)
                    side = Vector((s, 0, 0))
                    tube(g, [a0_ + side * r * 0.8, a0_ + side * 0.050 + nup * 0.012, a0_ + side * 0.070 + nup * 0.012 + d * 0.03,
                             a1_ + side * 0.070 + nup * 0.012 - d * 0.03, a1_ + side * 0.050 + nup * 0.012, a1_ + side * r * 0.8],
                         0.0065, None, PAINT, n=8)
            # kürek: yere yatık sivri levha (yerin üstünde: çukur zeminiyle çakışmasın) ve iki takviye
            with g.at(Tr(0.0, 0.0, E.z)):
                plate(Drop(g, DOWN), [(-0.055, -0.035), (0.055, -0.035), (0.060, 0.030), (0.020, 0.090), (0.0, 0.098), (-0.020, 0.090),
                                      (-0.060, 0.030)], [], 0.0, 0.008, 'xz', None, PAINT, bev=0.002)
                for s in (-1, 1):
                    prism(Drop(g, DOWN), [(-0.030, 0.008), (0.050, 0.008), (0.006, 0.048), (-0.018, 0.064)], s * 0.004, s * 0.012, 'zy',
                          None, PAINT)
                box(Drop(g, DOWN), (0.0, 0.034, 0.0), (0.050, 0.052, 0.050), None, PAINT, bev=0.004)
                with g.lvl(2):
                    for s in (-1, 1):
                        rv(g, (s * 0.040, 0.008, 0.050), (0, 1, 0), 0.004)
        else:
            yb = 0.075
            L = (HINGE_Y - yb) / math.sin(A)
            E = P + d * L
            q = P + d * 0.34      # teleskop bileziği: üstü kalın boru, altı ince
            cylp(g, P + d * 0.006, q, r, None, PAINT, n=14)
            cylp(g, q, E, r - 0.003, None, PAINT, n=14)
            ring(g, tuple(q + d * 0.005), tuple(d), r - 0.004, r + 0.004, 0.044, None, PAINT, n=14)
            with g.lvl(1):
                with g.at(basis(tuple(q + d * 0.005), (1, 0, 0), tuple(d))):
                    box(g, (0.0, 0.0, r + 0.007), (0.012, 0.030, 0.012), None, PAINT, bev=0.002)
                    cyl(g, (0.0, 0.0, r + 0.018), 0.0035, 0.016, 'z', STEEL_C, STEEL, n=8)
                    box(g, (0.0, 0.0, r + 0.028), (0.026, 0.006, 0.004), STEEL_C, STEEL, bev=0.0015)   # kelebek
            # uç: daralan boru, yer tablası, sivri uç
            F = E + d * ((yb - 0.012) / math.sin(A))
            cylp(g, E, F, r - 0.003, None, PAINT, n=12, r2=0.010)
            G = F + d * (0.040 / math.sin(A))
            cylp(g, F, G, 0.010, STEEL_C, STEEL, n=10, r2=0.0015)
            cyl(g, (F.x, 0.009, F.z), 0.034, 0.008, 'y', None, PAINT, n=18, bev=0.002)
            with g.lvl(2):
                # kam (açılma konumu kilidi) menteşe gözünün dışında
                lever(g, (r + 0.004, HINGE_Y - 0.012, HINGE_R + 0.010), (r + 0.006, HINGE_Y - 0.050, HINGE_R + 0.026), 0.0035, knob=0.006)


def ground(g):
    """Yerdekiler: sökülmüş tekerlek takımı (sağ arka), iki yedek kutu (sol ön, biri açık), boş kovanlar."""
    # Tekerlek takımı: mil x ekseninde, tekerlekler dik
    cx, cy, cz = -0.70, 0.210, -0.78
    for s in (-1, 1):
        cast_wheel(g, (cx + s * 0.32, cy, cz), s)
    cylp(g, (cx - 0.39, cy, cz), (cx + 0.39, cy, cz), 0.024, None, PAINT, n=14)
    with g.lvl(1):
        for s in (-1, 1):
            nut(g, (cx + s * 0.383, cy, cz), (s, 0, 0), 0.040, col=STEEL_C, cls=STEEL, washer=False, lvl=1)
    with g.lvl(2):
        for s in (-1, 1):
            cotter(g, (cx + s * 0.404, cy, cz), (s, 0, 0), r=0.002)
    # Yedek kutular
    ammo_box(Drop(g, DOWN), Tr(0.62, 0.0, 0.30) @ Ry(math.radians(18.0)) @ Tr(-BW / 2, 0.0, 0.0))
    ammo_box(Drop(g, DOWN), Tr(0.80, 0.0, -0.06) @ Ry(math.radians(-34.0)) @ Tr(-BW / 2, 0.0, 0.0), lid_open=math.radians(114.0),
             belt_top=True)
    # Boş kovanlar: tablanın altına düşmüş, yuvarlanmış
    rnd = random.Random(1938)
    for k in range(14):
        rr = 0.12 + 0.30 * rnd.random()
        az = rnd.uniform(-math.pi, math.pi)
        x, z = rr * math.sin(az), rr * math.cos(az)
        a2 = rnd.uniform(0, 2 * math.pi)
        dd = Vector((math.cos(a2), -0.035, math.sin(a2))).normalized()
        spent_case(g, (x, 0.0108, z), tuple(dd))


# ================================================================ döner çatal (вертлюг)
CHEEK = [(-0.072, FL1), (0.072, FL1), (0.074, 1.212), (0.080, 1.232), (0.090, 1.255), (0.104, 1.278), (0.122, 1.296), (0.140, 1.306),
         (0.150, 1.312), (0.154, 1.324), (0.152, 1.338), (0.145, 1.348), (0.120, 1.362), (0.085, 1.381), (0.045, 1.403), (0.005, 1.425),
         (-0.030, 1.445)]
for _a in (40, 70, 100, 130, 160, 190, 220, 245):
    CHEEK.append((TZ + 0.046 * math.cos(math.radians(_a)), TY + 0.046 * math.sin(math.radians(_a))))
CHEEK += [(-0.098, 1.350), (-0.090, 1.310), (-0.083, 1.270), (-0.078, 1.240), (-0.075, 1.218)]


def yaw(g):
    with g.part('yaw'):
        # flanş (bilezikte döner; alt yüzü tablanın üstünde gizli)
        lathe(Drop(g, DOWN), (0, 0, 0), 'y', [(0.0, FL0), (FL_R - 0.003, FL0), (FL_R, FL0 + 0.003), (FL_R, FL1 - 0.004),
                                              (FL_R - 0.004, FL1), (0.0, FL1)], None, PAINT, n=36)
        # gövde ve yanaklar (döküm); gövdenin yanları yanakların içinde kalır, yan ve alt yüzleri atılır (yan yüzler yanakların
        # dış yüzüyle aynı düzlemdeyken pişince kara çıkıyordu)
        box(Drop(g, (1, 0, 0), (-1, 0, 0), DOWN), (0.0, (FL1 + 1.235) / 2, 0.0), (0.136, 1.235 - FL1, 0.144), None, PAINT, bev=0.006)
        for s in (-1, 1):
            plate(g, CHEEK, [], s * 0.061, s * 0.075, 'zy', None, PAINT, bev=0.003)
        # göbekler ve sallanan mil
        # (iç kapakları yanakların iç yüzüyle aynı düzlemde: atılır)
        cyl(Drop(g, (-1, 0, 0)), (0.0805 - 0.0005, TY, TZ), 0.0505, 0.0375, 'x', None, PAINT, n=28, bev=0.003)
        cyl(Drop(g, (1, 0, 0)), (-0.0745, TY, TZ), 0.047, 0.027, 'x', None, PAINT, n=28, bev=0.003)
        cyl(g, (0.0005, TY, TZ), 0.0115, 0.217, 'x', BRIGHT_C, BRIGHT, n=12)
        with g.lvl(1):
            for s in (-1, 1):   # baskı pulları (alt masanın kulağıyla yanaklar arasında)
                ring(g, (s * 0.0525, TY, TZ), 'x', 0.0118, 0.022, 0.016, STEEL_C, STEEL, n=16)
            ring(g, (0.0998, TY, TZ), 'x', 0.0118, 0.021, 0.0025, STEEL_C, STEEL, n=16)
            nut(g, (0.101, TY, TZ), (1, 0, 0), 0.024, col=STEEL_C, cls=STEEL, washer=False, lvl=1)
            ring(g, (-0.0893, TY, TZ), 'x', 0.0118, 0.021, 0.0025, STEEL_C, STEEL, n=16)
            nut(g, (-0.0905, TY, TZ), (-1, 0, 0), 0.024, col=STEEL_C, cls=STEEL, washer=False, lvl=1)
        cotter(g, (0.1135, TY, TZ), (1, 0, 0))
        cotter(g, (-0.1030, TY, TZ), (-1, 0, 0))
        # kalkan kulakları (kalkan söküldü: boş yuvalar) ve döner mandallar
        for s in (-1, 1):
            x0, x1 = s * 0.075, s * 0.090
            prism(g, [(0.104, 1.300), (0.150, 1.312), (0.155, 1.346), (0.112, 1.352)], x0, x1, 'zy', None, PAINT, bev=0.002)
            with g.lvl(1):
                box(g, (s * 0.0838, 1.325, 0.150), (0.009, 0.028, 0.006), BLACK_C, BLACK)   # kulağın yarığı
                cyl(g, (s * 0.0925, 1.330, 0.128), 0.0045, 0.006, 'x', STEEL_C, STEEL, n=8)
                box(g, (s * 0.0965, 1.343, 0.128), (0.004, 0.034, 0.010), None, PAINT, bev=0.0015)   # mandal: dik durur
        # gres nipelleri ve yağ
        with g.lvl(2):
            grease(g, (0.068, TY + 0.0505, TZ), (0, 1, 0))
            grease(g, (-0.075, TY + 0.047, TZ), (0, 1, 0))
            grease(g, (0.0, 1.219, 0.072), (0, 0, 1))
            for s in (-1, 1):
                for z in (-0.045, 0.045):
                    rv(g, (s * 0.0752, 1.222, z), (s, 0, 0), 0.0045)
        g.oil.append(((0.0, TY, TZ), 0.07))


# ================================================================ beşik (sallanan kısım): göreli (x, v, s)
def pitch(g):
    with g.part('pitch'):
        lower_table(g)
        vertical_base(g)
        box_and_belt(g)
        cocking(g)
        shoulder_rest(g)


def lower_table(g):
    # mil kulağı (milin geçtiği delikli göbek) ve gövdeye kalkan ağı
    ring(g, (0, 0, 0), 'x', 0.0125, 0.024, 0.088, None, PAINT, n=16)
    box(g, (0.0, 0.0255, 0.0), (0.072, 0.021, 0.028), None, PAINT, bev=0.003)
    # kayıt yüzü (üst sallanan masa bunun kenarlarında kayar)
    boxr(g, -0.046, 0.046, 0.036, 0.048, -0.240, 0.095, None, PAINT, bev=0.002)
    with g.lvl(1):
        for s in (-1, 1):
            boxr(g, s * 0.040, s * 0.046, 0.048, 0.050, -0.235, 0.090, BRIGHT_C, BRIGHT)   # kızak yüzleri (yağlı)
    # amortisör yuvası (önde, yüzün altında): delikli silindir, arkası kubbe
    lathe(g, (0.0, 0.017, 0.0), 'z', [(0.007, 0.084), (0.011, 0.084), (0.012, 0.082), (0.017, 0.080), (0.017, 0.034), (0.013, 0.026),
                                      (0.007, 0.022), (0.007, 0.084)], None, PAINT, n=16, closed=True)
    box(g, (0.0, 0.031, 0.055), (0.016, 0.010, 0.050), None, PAINT)
    # arka dirsek (gövdenin altında): üst sallanan masanın arka kızağı bunun kenarlarını alttan kavrar
    boxr(g, -0.034, 0.034, 0.036, 0.046, -0.530, -0.240, None, PAINT, bev=0.0015)
    with g.lvl(1):
        for s in (-1, 1):
            boxr(g, s * 0.0285, s * 0.034, 0.0461, 0.0465, -0.528, -0.400, BRIGHT_C, BRIGHT)   # kayma yüzü (yağlı)
    # kovan saptırıcı (гильзоотвод): gövdenin alt penceresinin altında açık oluk, dibi arkaya doğru yükselir
    prof = [(-0.060, 0.036), (-0.060, -0.035), (-0.150, -0.035), (-0.210, 0.000), (-0.210, 0.036)]
    for s in (-1, 1):
        prism(g, prof, s * 0.026, s * 0.030, 'zy', None, PAINT, bev=0.001)
        with g.lvl(1):
            for v in (-0.020, -0.005, 0.012):   # kaburgalar
                boxr(g, s * 0.030, s * 0.0325, v - 0.002, v + 0.002, -0.150 if v < -0.01 else -0.185, -0.064, None, PAINT)
    boxr(g, -0.026, 0.026, -0.035, 0.036, -0.064, -0.060, None, PAINT)
    prism(g, [(-0.210, 0.000), (-0.150, -0.035), (-0.146, -0.031), (-0.206, 0.003)], -0.026, 0.026, 'zy', None, PAINT)
    # büyük dik çıkıntı (omuz dayanağı tabanı için, sağda) ve doldurma kolu kılavuzu
    boxr(g, -0.068, -0.034, 0.0355, 0.046, -0.445, -0.240, None, PAINT, bev=0.0015)
    prism(g, [(-0.285, 0.036), (-0.285, 0.098), (-0.300, 0.110), (-0.410, 0.110), (-0.425, 0.098), (-0.425, 0.036)], -0.062, -0.070, 'zy',
          None, PAINT, bev=0.002)
    boxr(g, -0.062, -0.046, 0.0465, 0.0525, -0.445, -0.190, None, PAINT, bev=0.001)
    with g.lvl(2):
        cyl(g, (-0.054, 0.0535, -0.430), 0.003, 0.003, 'y', BRIGHT_C, BRIGHT, n=8)   # yaylı tutucu
        cyl(g, (-0.054, 0.0535, -0.205), 0.003, 0.003, 'y', BRIGHT_C, BRIGHT, n=8)
    # ince nişan mili kulağı (solda)
    boxr(g, 0.040, 0.080, 0.036, 0.048, -0.318, -0.292, None, PAINT, bev=0.0015)
    g.oil.append(((0.0, TY + 0.048, TZ - 0.10), 0.09))


def vertical_base(g):
    """Düşey nişan tabanı (solda): mil göbeğini saran iki yarım bilezik, kaba sıkma çubuğu, pencereli çıkıntı, ince nişan
    vidası ve küçük el çarkı, ince sıkma, kutu dirseği."""
    X0, X1 = 0.078, 0.096
    xm = (X0 + X1) / 2
    prof = [(0.0535, X0), (0.074, X0), (0.076, X0 + 0.002), (0.076, X1 - 0.002), (0.074, X1), (0.0535, X1)]
    lathe(g, (0, 0, 0), 'x', prof, None, PAINT, n=14, closed=True, a0=math.radians(-84), a1=math.radians(84))      # arka yarım
    lathe(g, (0, 0, 0), 'x', prof, None, PAINT, n=14, closed=True, a0=math.radians(96), a1=math.radians(264))      # ön yarım
    with g.lvl(1):
        # ön yarımın altta menteşesi, üstte sıkma çubuğu gözü
        cyl(g, (xm, -0.082, 0.004), 0.008, X1 - X0 + 0.003, 'x', None, PAINT, n=12)
        box(g, (xm, -0.077, 0.012), (X1 - X0, 0.008, 0.014), None, PAINT)
        box(g, (xm, 0.080, 0.012), (X1 - X0, 0.014, 0.022), None, PAINT, bev=0.002)
        cyl(g, (xm, 0.083, 0.012), 0.0035, X1 - X0 + 0.006, 'x', BRIGHT_C, BRIGHT, n=8)
        # kaba sıkma çubuğu: gözden arkaya, pencereli çıkıntıdan geçer, somun ve kol
        cylp(g, (xm, 0.083, 0.004), (xm, 0.083, -0.178), 0.0045, BRIGHT_C, BRIGHT, n=8)
        nut(g, (xm, 0.083, -0.135), (0, 0, -1), 0.016, col=STEEL_C, cls=STEEL, washer=True, lvl=1)
        cyl(g, (xm, 0.083, -0.150), 0.0085, 0.008, 'z', STEEL_C, STEEL, n=10)
        lever(g, (xm, 0.083, -0.150), (xm + 0.004, 0.128, -0.162), 0.0035, knob=0.0065)
    # taban gövdesi (arka yarımla tek döküm): arkada ince nişan dirseği
    plate(g, [(-0.060, 0.045), (-0.060, -0.012), (-0.150, -0.012), (-0.180, 0.004), (-0.300, 0.004), (-0.318, 0.010), (-0.330, 0.020),
              (-0.330, 0.045)], [], X0 + 0.002,
          X1 - 0.002, 'zy', None, PAINT, bev=0.002)
    prism(g, [(-0.098, 0.045), (-0.102, 0.096), (-0.132, 0.096), (-0.136, 0.045)], X0 + 0.003, X1 - 0.003, 'zy', None, PAINT, bev=0.002)
    with g.lvl(1):
        box(g, (xm, 0.083, -0.117), (X1 - X0 - 0.002, 0.012, 0.024), BLACK_C, BLACK)   # çıkıntının penceresi (çubuk geçer)
    # ince nişan: alt masanın kulağından inen vida, taban dirseğinde somun (матка), dişli kutusu ve küçük el çarkı
    with g.lvl(1):
        cylp(g, (0.066, 0.042, -0.305), (0.066, 0.004, -0.305), 0.0045, BRIGHT_C, BRIGHT, n=8, pat=P_THREAD)
        box(g, (0.064, 0.036, -0.305), (0.010, 0.014, 0.018), None, PAINT, bev=0.0015)
        box(g, (0.071, -0.002, -0.305), (0.026, 0.018, 0.026), None, PAINT, bev=0.002)
        cylp(g, (0.084, -0.002, -0.305), (0.108, -0.002, -0.305), 0.0035, STEEL_C, STEEL, n=8)
        handwheel(g, (0.110, -0.002, -0.305), (1, 0, 0), 0.026, spokes=4, rim=0.0035, hub=0.007, handle=True, col=None, cls=PAINT)
        # ince sıkma: cıvata, somun ve kol (tabanın arkasında)
        cylp(g, (0.046, 0.030, -0.322), (0.104, 0.030, -0.322), 0.004, STEEL_C, STEEL, n=8)
        nut(g, (X1, 0.030, -0.322), (1, 0, 0), 0.014, col=STEEL_C, cls=STEEL, washer=True, lvl=1)
        lever(g, (0.101, 0.030, -0.322), (0.106, 0.070, -0.330), 0.003, knob=0.0055)
    # kutu dirseği ve mandalı
    boxr(g, X1, BOX[0] - 0.006, 0.018, 0.040, -0.182, -0.128, None, PAINT, bev=0.002)
    boxr(g, BOX[0] - 0.006, BOX[0] - 0.001, -0.002, 0.075, -0.188, -0.122, None, PAINT, bev=0.0015)
    with g.lvl(1):
        box(g, (0.112, 0.045, -0.155), (0.010, 0.010, 0.020), None, PAINT, bev=0.002)
        cyl(g, (0.112, 0.054, -0.155), 0.005, 0.008, 'y', STEEL_C, STEEL, n=10, pat=P_KNURL)
    with g.lvl(2):
        rv(g, (BOX[0] - 0.006, 0.062, -0.135), (-1, 0, 0), 0.003)
        rv(g, (BOX[0] - 0.006, 0.010, -0.175), (-1, 0, 0), 0.003)
        grease(g, (xm, 0.076, -0.03), (0, 1, 0))


def box_and_belt(g):
    """Gövdedeki 50'lik kutu (solda, kapağı açık: şek. 120) ve kutudan tamburun sol penceresine giden şerit."""
    s0 = -0.270                                   # fişek dipleri (tamburun penceresinde)
    ammo_box(g, Tr(BOX[0], BOX[1], BOX[2] + BL / 2), lid_open=math.radians(106.0), beads2=False, belt_top=True,
             z0=s0 - (BOX[2] + BL / 2), n=10)
    # şerit: üst katın içteki fişeğinden kutunun iç kenarı üstünden pencereye kıvrılır
    pts = [(BOX[0] + 0.0145, BOX[1] + BH - 0.026), (0.1435, 0.1875), (0.124, 0.201), (0.1005, 0.2055), (0.0775, 0.199)]
    for (x, v) in pts[1:]:
        cartridge(g, (x, v, s0), (0, 0, 1), lvl=1, n=10)
    with g.lvl(1):
        for (xa, va), (xb, vb) in zip(pts[:-1], pts[1:]):
            a = math.atan2(vb - va, xb - xa)
            L = math.hypot(xb - xa, vb - va)
            box(g, ((xa + xb) / 2, (va + vb) / 2, s0 + 0.046), (L - 0.020, 0.003, 0.012), STEEL_C, STEEL, M=Rz(a))


def cocking(g):
    """Doldurma kolu (sağda): kancalı çubuk, kızak, ahşap tutamaklı üzengi."""
    X, V = -0.054, 0.058
    cylp(g, (X, V, -0.195), (X, V, -0.516), 0.0055, STEEL_C, STEEL, n=8)
    box(g, (-0.0545, 0.070, -0.195), (0.009, 0.030, 0.006), STEEL_C, STEEL, bev=0.0015)    # kanca
    box(g, (X, 0.060, -0.300), (0.013, 0.014, 0.030), STEEL_C, STEEL, bev=0.002)            # kızak
    # üzengi: dik D halka, dış kolu ahşap tutamak
    bar(g, [(X, 0.046, -0.516), (-0.088, 0.046, -0.516), (-0.098, 0.052, -0.516), (-0.100, 0.064, -0.516), (-0.098, 0.078, -0.516),
            (-0.088, 0.084, -0.516), (X, 0.084, -0.516)], 0.010, 0.005, up=(0, 0, 1), col=STEEL_C, cls=STEEL)
    cylp(g, (-0.108, 0.049, -0.516), (-0.108, 0.081, -0.516), 0.0085, WOODG, WOOD, n=10)
    for v in (0.049, 0.081):
        cyl(g, (-0.104, v, -0.516), 0.0036, 0.010, 'x', STEEL_C, STEEL, n=6)
    g.oil.append(((-0.054, TY + 0.06, TZ - 0.35), 0.05))


def shoulder_rest(g):
    """Omuz dayanağı (наплечник, şek. 62): taban (yarık ve mandal), dik eksenli göz, dişli sektör, çatallı boru ve mandalı,
    tırtıllı sıkma bileziği, taban kartuşu ve dirseği, iki hilal dayanak ve aradaki sıkma bileziği."""
    # taban: büyük dik çıkıntının dış yüzünde
    boxr(g, -0.079, -0.070, 0.090, 0.106, -0.445, -0.285, None, PAINT, bev=0.0015)
    with g.lvl(1):
        boxr(g, -0.0795, -0.0790, 0.096, 0.100, -0.430, -0.300, BLACK_C, BLACK)    # yarık
        box(g, (-0.0815, 0.098, -0.288), (0.005, 0.012, 0.008), None, PAINT, bev=0.001)  # mandal
        cyl(g, (-0.0855, 0.098, -0.288), 0.004, 0.004, 'x', STEEL_C, STEEL, n=8, pat=P_KNURL)
    # dik eksenli göz ve dişli sektör (yatay ayar; boru sektör dişlerinde mandalla tutulur)
    cylp(g, (-0.082, 0.087, -0.452), (-0.082, 0.109, -0.452), 0.009, None, PAINT, n=12)
    HC = (-0.091, 0.100, -0.470)
    with g.lvl(1):      # ince levha: uzak görünüşte çöküp kara kalmasın
        prism(g, [(-0.452, 0.090), (-0.452, 0.110), (-0.462, 0.118), (-0.478, 0.116), (-0.488, 0.104), (-0.486, 0.088), (-0.474, 0.080),
                  (-0.460, 0.082)], -0.0890, -0.0930, 'zy', None, PAINT, bev=0.001)
        gear_sector(g, HC, (1, 0, 0), 0.027, 0.005, math.radians(-75), math.radians(15), 8, 0.003, None, PAINT, web=0.012)
        # boru çatalı (sektörün iki yanında), menteşe pimi
        for x0, x1 in ((-0.0830, -0.0875), (-0.0945, -0.0990)):
            prism(g, [(-0.462, 0.092), (-0.462, 0.108), (-0.505, 0.110), (-0.505, 0.096)], x0, x1, 'zy', None, PAINT, bev=0.001)
        cyl(g, (HC[0], HC[1], HC[2]), 0.0035, 0.022, 'x', BRIGHT_C, BRIGHT, n=8)
        # taban sıkacağı: gözden inip dışa kıvrılan yassı kol
        bar(g, [(-0.082, 0.087, -0.452), (-0.090, 0.062, -0.456), (-0.112, 0.054, -0.460)], 0.008, 0.004, up=(0, 0, 1), col=None, cls=PAINT)
    # boru (çatallı), mandal, tırtıllı bilezik, kartuş, dirsek
    T0, T1 = Vector((-0.093, 0.1025, -0.505)), Vector((-0.140, 0.128, -0.780))
    cylp(g, T0, T1, 0.0125, None, PAINT, n=12)
    cylp(g, T1 - (T1 - T0).normalized() * 0.012, T1 + (T1 - T0).normalized() * 0.014, 0.0155, None, PAINT, n=14, pat=P_KNURL)
    with g.lvl(1):
        lever(g, tuple(T0 + (T1 - T0) * 0.03 + Vector((0, -0.012, 0))), (-0.093, 0.076, -0.488), 0.0028, knob=None, col=STEEL_C, cls=STEEL)
    dirn = (T1 - T0).normalized()
    K0 = T1 + dirn * 0.050
    tube(g, [T1, K0, (-0.142, 0.160, -0.876), (-0.138, 0.200, -0.912), (-0.133, 0.222, -0.929)], 0.0105, None, PAINT, n=10)
    # dayanaklar arası çubuk (sağ dirsek kısa, sol dirsek sıkma bileziğinden sola), bilezik
    cylp(g, (-0.182, 0.222, -0.929), (-0.120, 0.222, -0.929), 0.010, None, PAINT, n=10)
    cylp(g, (-0.102, 0.222, -0.929), (0.182, 0.222, -0.929), 0.010, None, PAINT, n=10)
    cylp(g, (-0.126, 0.222, -0.929), (-0.098, 0.222, -0.929), 0.0135, None, PAINT, n=12, pat=P_KNURL)
    # hilal dayanaklar (şek. 62, 4–5): ortası geniş, uçları sivri; içbükey yüzleri arkaya, nişancının omuzlarına. Çubuk alt
    # yarılarına kaynaklı.
    RC, CS, CV = 0.135, -1.056, 0.268
    for s in (-1, 1):
        pts, sc = [], []
        for k in range(15):
            a = math.radians(-50 + 100 * k / 14)
            pts.append((s * 0.19, CV + RC * math.sin(a), CS + RC * math.cos(a)))
            sc.append(1.0 - 0.62 * (abs(k - 7) / 7) ** 1.6)
        sweep(g, pts, roundbar(0.012, 0.040, 2), None, PAINT, up=(1, 0, 0), scale=sc)
    g.oil.append(((-0.09, TY + 0.10, TZ - 0.47), 0.03))


# ================================================================ geri tepen kısım: silah ve uçaksavar nişangâhı
def recoil(g):
    with g.part('recoil'):
        upper_table(g)
        receiver(g)
        feed(g)
        rear_sight(g)
        back_plate(g)
        barrel(g)
        aa_sight(g)


def upper_table(g):
    """Üst sallanan masa: iki yan dirsek (muylu yuvaları, kapaklar, gergi cıvataları), alt dudaklar, ön köprü ve amortisör çubuğu."""
    for s in (-1, 1):
        x0, x1 = s * 0.0465, s * 0.0545
        prism(g, [(-0.070, 0.030), (0.148, 0.030), (0.148, 0.056), (0.132, 0.066), (-0.002, 0.066), (-0.008, 0.088), (-0.020, 0.103),
                  (-0.040, 0.103), (-0.052, 0.088), (-0.058, 0.066), (-0.070, 0.060)], x0, x1, 'zy', None, PAINT, bev=0.0015)
        boxr(g, s * 0.040, s * 0.0465, 0.030, 0.035, -0.070, 0.140, None, PAINT)    # alt dudak (alt masanın kenarı altında)
        with g.lvl(1):
            # kapak (наметка): önde menteşeli, arkada gergi cıvatasıyla
            boxr(g, s * 0.0455, s * 0.0560, 0.103, 0.110, -0.058, -0.006, None, PAINT, bev=0.0012)
            cyl(g, (s * 0.051, 0.106, -0.004), 0.004, 0.012, 'x', None, PAINT, n=10)
            cylp(g, (s * 0.051, 0.072, -0.064), (s * 0.051, 0.118, -0.064), 0.003, STEEL_C, STEEL, n=8)
            box(g, (s * 0.051, 0.106, -0.064), (0.008, 0.008, 0.012), None, PAINT, bev=0.0012)
            nut(g, (s * 0.051, 0.110, -0.064), (0, 1, 0), 0.010, col=STEEL_C, cls=STEEL, washer=True, lvl=1)
            cyl(g, (s * 0.051, 0.070, -0.064), 0.0045, 0.010, 'x', None, PAINT, n=8)
    # ön köprü ve amortisör çubuğu
    boxr(g, -0.0540, 0.0540, 0.030, 0.056, 0.130, 0.150, None, PAINT, bev=0.002)
    cylp(g, (0.0, 0.017, 0.132), (0.0, 0.017, 0.070), 0.006, BRIGHT_C, BRIGHT, n=10)
    box(g, (0.0, 0.024, 0.139), (0.024, 0.016, 0.018), None, PAINT, bev=0.002)
    with g.lvl(2):
        nut(g, (0.0, 0.017, 0.148), (0, 0, 1), 0.012, col=STEEL_C, cls=STEEL, washer=False)


REC_SEC = None


def rec_section():
    pts = [(-0.040, RV0), (0.040, RV0), (RX, RV0 + 0.004)]
    for vc in (0.090, 0.118, 0.146):
        pts += [(RX, vc - 0.008), (RX - 0.0035, vc - 0.005), (RX - 0.0035, vc + 0.005), (RX, vc + 0.008)]
    pts += [(RX, RV1 - 0.004), (0.040, RV1), (-0.040, RV1), (-RX, RV1 - 0.004)]
    for vc in (0.146, 0.118, 0.090):
        pts += [(-RX, vc + 0.008), (-RX + 0.0035, vc + 0.005), (-RX + 0.0035, vc - 0.005), (-RX, vc - 0.008)]
    pts += [(-RX, RV0 + 0.004)]
    return pts


def receiver(g):
    """Gövde (ствольная коробка): oluklu yanlar, muylular, sağda sürgü kolu yarığı, altta arka bağlama kulağı."""
    plate(Drop(g, BACK, FWD), rec_section(), [], RS0, RS1, 'xy', GUN, STEEL)   # ön yüz ön bloğun ön yüzüyle aynı düzlemdeydi
    # muylular (üst sallanan masanın yuvalarında)
    for s in (-1, 1):
        cyl(Drop(g, (-s, 0, 0)), (s * 0.051, 0.090, -0.030), 0.011, 0.014, 'x', GUN, STEEL, n=14)    # iç kapaklar gövdede gizli
        cyl(Drop(g, (-s, 0, 0)), (s * 0.0475, 0.090, -0.030), 0.016, 0.007, 'x', GUN, STEEL, n=14)
    with g.lvl(1):
        # sürgü kolu yarığı (sağ) ve sürgü kolu
        boxr(g, -RX - 0.0004, -RX + 0.002, 0.069, 0.081, -0.420, -0.200, BLACK_C, BLACK)
        cyl(g, (-0.058, 0.075, -0.220), 0.0065, 0.028, 'x', GUN, STEEL, n=10)
        sphere(g, (-0.072, 0.075, -0.220), 0.0085, GUN, STEEL, n=10, m=6)
        boxr(g, -0.012, 0.012, 0.0530, RV0 + 0.001, -0.505, -0.468, GUN, STEEL, bev=0.001)   # arka bağlama kulağı
    # ön blok (namlu yuvası): düzey 0 (altındaki gövde yüzü kara pişer; uzak görünüşte açıkta kalıyordu)
    boxr(g, -RX - 0.0015, RX + 0.0015, RV0 - 0.002, RV1 + 0.0015, -0.040, RS1, GUN, STEEL, bev=0.0015)
    # üst sallanan masanın arka kızağı: alt masanın arka dirseğinin üstünde kayar, kenarlarını alttan kavrar; gövdenin arka
    # kulağı ortasında mille bağlı (mil başı sağda, kolu solda)
    boxr(g, -0.031, 0.031, 0.0468, 0.0535, -0.508, -0.462, None, PAINT, bev=0.0012)
    for s in (-1, 1):
        boxr(g, s * 0.0345, s * 0.040, 0.0315, 0.0535, -0.508, -0.462, None, PAINT, bev=0.001)
        boxr(g, s * 0.0300, s * 0.0345, 0.0315, 0.0355, -0.508, -0.462, None, PAINT)
    with g.lvl(1):
        cylp(g, (-0.043, 0.0508, -0.485), (0.043, 0.0508, -0.485), 0.0034, BRIGHT_C, BRIGHT, n=8)
        nut(g, (-0.040, 0.0508, -0.485), (-1, 0, 0), 0.011, col=STEEL_C, cls=STEEL, washer=False, lvl=1)
        cyl(g, (0.0435, 0.0508, -0.485), 0.0065, 0.007, 'x', STEEL_C, STEEL, n=10)
        lever(g, (0.0445, 0.0508, -0.485), (0.0465, 0.032, -0.503), 0.0028, knob=0.005)
    with g.lvl(2):
        for s in (-1, 1):
            for z in (-0.52, -0.06):
                cyl(g, (s * (RX + 0.0003), 0.163, z), 0.0035, 0.002, 'x', GUN, STEEL, n=8)   # pim başları
    g.oil.append(((-RX, TY + 0.075, TZ - 0.30), 0.06))


def feed(g):
    """1938 tambur besleme: taban (önde kapak miliyle gövdeye menteşeli), kapak, tambur mili başı, mandallar, sol giriş ve sağ
    çıkış pencereleri, besleme kolu (sağda, çatalı sürgü kolunda), boş şerit ucu."""
    S0, S1 = -0.300, -0.090
    # taban (alt yüzü gövdenin üstünde gizli)
    plate(Drop(g, DOWN), rrect(-0.058, 0.168, 0.058, 0.200, 0.004), [], S0, S1, 'xy', GUN, STEEL, bev=0.0015)
    # kapak: D kesitli kabuk
    sec = [(0.0595, 0.198)]
    for k in range(13):
        a = math.pi * k / 12
        sec.append((0.0595 * math.cos(a), 0.204 + 0.036 * math.sin(a)))
    sec.append((-0.0595, 0.198))
    sec = [(x, v) for (x, v) in sec]
    plate(Drop(g, DOWN), sec, [], S0 + 0.004, S1 + 0.002, 'xy', GUN, STEEL, bev=0.002)
    with g.lvl(1):
        # kapakta boyuna kabartma ve ön alın
        cylp(g, (0.0, 0.2395, S0 + 0.02), (0.0, 0.2395, S1 - 0.02), 0.0035, GUN, STEEL, n=6)
        # ön: kapak mili menteşesi (gövdenin önünde), mil başı vidası
        for x0, x1 in ((-0.059, -0.030), (-0.012, 0.012), (0.030, 0.059)):
            cyl(g, ((x0 + x1) / 2, 0.188, S1 + 0.004), 0.0075, x1 - x0, 'x', GUN, STEEL, n=12)
        cyl(g, (0.0, 0.188, S1 + 0.004), 0.003, 0.128, 'x', BRIGHT_C, BRIGHT, n=8)
        nut(g, (0.064, 0.188, S1 + 0.004), (1, 0, 0), 0.010, col=GUN, cls=STEEL, washer=False, lvl=1)
        cyl(g, (0.0, 0.212, S1 + 0.004), 0.014, 0.008, 'z', GUN, STEEL, n=16, bev=0.0015)
        box(g, (0.0, 0.212, S1 + 0.0082), (0.020, 0.0028, 0.0012), BLACK_C, BLACK)
        # arka: kapak mandalı (gaga) ve taban mandalı (tırtıllı)
        prism(g, [(S0 + 0.004, 0.214), (S0 - 0.014, 0.220), (S0 - 0.016, 0.230), (S0 + 0.006, 0.236)], -0.012, 0.012, 'zy', GUN, STEEL,
              bev=0.0015)
        cyl(g, (0.0, 0.226, S0 - 0.014), 0.005, 0.020, 'x', GUN, STEEL, n=10, pat=P_KNURL)
        box(g, (0.0, 0.183, S0 - 0.004), (0.030, 0.014, 0.010), GUN, STEEL, bev=0.0015)
        cyl(g, (0.0, 0.183, S0 - 0.010), 0.0045, 0.024, 'x', GUN, STEEL, n=10, pat=P_KNURL)
        # pencereler: solda şerit girişi, sağda boş şerit çıkışı
        for s in (-1, 1):
            boxr(g, s * 0.0580, s * 0.0587, 0.176, 0.197, -0.272, -0.124, BLACK_C, BLACK)
            boxr(g, s * 0.0580, s * 0.0610, 0.1735, 0.1765, -0.276, -0.120, GUN, STEEL)
        # besleme kolu (sağ): tabanın arka sağ köşesinde mil, aşağı-öne inen yassı kol, sürgü koluna geçen çatal
        cyl(g, (-0.0615, 0.186, -0.286), 0.0085, 0.008, 'x', GUN, STEEL, n=12)
        bar(g, [(-0.0625, 0.186, -0.286), (-0.0625, 0.140, -0.258), (-0.0625, 0.096, -0.226)], 0.013, 0.005, up=(1, 0, 0), col=GUN, cls=STEEL)
        for ds in (-0.011, 0.011):
            bar(g, [(-0.0625, 0.098, -0.226 + ds * 0.4), (-0.0625, 0.066, -0.220 + ds)], 0.005, 0.005, up=(1, 0, 0), col=GUN, cls=STEEL)
    # boş şerit ucu (sağ pencereden sarkan üç halka)
    with g.lvl(1):
        prev = None
        for (x, v) in ((-0.071, 0.186), (-0.089, 0.173), (-0.101, 0.153)):
            ring(g, (x, v, -0.200), 'z', 0.0104, 0.0116, 0.016, STEEL_C, STEEL, n=10)
            if prev:
                box(g, ((x + prev[0]) / 2, (v + prev[1]) / 2, -0.200), (0.010, 0.010, 0.010), STEEL_C, STEEL,
                    M=Rz(math.atan2(v - prev[1], x - prev[0])))
            prev = (x, v)
    with g.lvl(2):
        for s in (-1, 1):
            rv(g, (s * 0.058, 0.188, S0 + 0.012), (s, 0, 0), 0.0025, GUN, STEEL)
            rv(g, (s * 0.058, 0.188, S1 - 0.012), (s, 0, 0), 0.0025, GUN, STEEL)
        cotter(g, (-0.065, 0.188, S1 + 0.004), (-1, 0, 0), r=0.0012)
    g.oil.append(((-0.058, TY + 0.18, TZ - 0.09), 0.05))


def rear_sight(g):
    """1942'ye dek yapılan çerçeveli gez (kaldırılmış) ve ona kelepçeli uçaksavar arka gözü."""
    S = -0.458
    boxr(Drop(g, DOWN), -0.024, 0.024, RV1, RV1 + 0.008, -0.470, -0.360, GUN, STEEL, bev=0.0015)   # taban: alt yüzü gövdede gizli
    for s in (-1, 1):
        prism(g, [(-0.470, RV1 + 0.008), (-0.446, RV1 + 0.008), (-0.448, 0.198), (-0.458, 0.203), (-0.468, 0.198)], s * 0.017,
              s * 0.024, 'zy', GUN, STEEL, bev=0.001)
    with g.lvl(1):
        cyl(g, (0.0, 0.193, S), 0.0028, 0.052, 'x', BRIGHT_C, BRIGHT, n=8)
        for s in (-1, 1):   # çerçeve rayları
            boxr(g, s * 0.0125, s * 0.0165, 0.188, 0.300, S - 0.0035, S + 0.0035, GUN, STEEL, bev=0.0008)
        boxr(g, -0.0170, 0.0170, 0.292, 0.302, S - 0.004, S + 0.004, GUN, STEEL, bev=0.001)
        cyl(g, (0.0, 0.306, S), 0.0085, 0.007, 'y', GUN, STEEL, n=14, pat=P_KNURL)   # üst el çarkı
        cylp(g, (0.0, 0.200, S), (0.0, 0.292, S), 0.0025, BRIGHT_C, BRIGHT, n=6, pat=P_THREAD)
        # kızak bilezik ve gez levhası (kertikli)
        boxr(g, -0.019, 0.019, 0.250, 0.262, S - 0.006, S + 0.006, GUN, STEEL, bev=0.0012)
        prism(g, [(-0.016, 0.262), (-0.003, 0.262), (0.0, 0.2655), (0.003, 0.262), (0.016, 0.262), (0.016, 0.270), (-0.016, 0.270)],
              S - 0.0015, S + 0.0015, 'xy', GUN, STEEL)
        # yaprak yay
        boxr(g, -0.006, 0.006, RV1 + 0.008, RV1 + 0.0105, -0.444, -0.372, GUN, STEEL)
        # uçaksavar arka gözü: sağ raya kelepçe, kelebek somun, sağa kol, dik dişli çubuk, üst kol ve diyoptr
        boxr(g, -0.026, -0.0105, 0.226, 0.248, S - 0.008, S + 0.008, SIGHT, STEEL, bev=0.0015)
        cyl(g, (-0.030, 0.2425, S), 0.0035, 0.008, 'x', SIGHT, STEEL, n=8)
        box(g, (-0.0345, 0.2425, S), (0.003, 0.004, 0.020), SIGHT, STEEL, bev=0.001)
        bar(g, [(-0.026, 0.231, S), (-0.081, 0.231, S)], 0.010, 0.006, up=(0, 1, 0), col=SIGHT, cls=STEEL)
        box(g, (-0.085, 0.233, S), (0.012, 0.014, 0.012), SIGHT, STEEL, bev=0.0015)
        cylp(g, (-0.085, 0.228, S), (-0.085, 0.414, S), 0.0040, SIGHT, STEEL, n=8, pat=P_THREAD)
        box(g, (-0.085, 0.397, S), (0.012, 0.016, 0.012), SIGHT, STEEL, bev=0.0015)
        cyl(g, (-0.085, 0.397, S + 0.009), 0.0035, 0.006, 'z', SIGHT, STEEL, n=8, pat=P_KNURL)
        bar(g, [(-0.091, 0.400, S), (-0.100, 0.400, S)], 0.008, 0.004, up=(0, 1, 0), col=SIGHT, cls=STEEL)
        lathe(g, (-0.100, 0.400, S), 'z', [(0.0022, -0.0015), (0.012, -0.0015), (0.012, 0.0015), (0.0022, 0.0015)], SIGHT, STEEL, n=16,
              closed=True)
    with g.lvl(2):
        for s in (-1, 1):
            for z in (-0.462, -0.368):
                rv(g, (s * 0.019, RV1 + 0.008, z), (0, 1, 0), 0.0025, GUN, STEEL)


def back_plate(g):
    """Arka levha (затыльник): gövde, tampon yuvası, U kulaklar, ahşap tutamaklar, kelebek tetik, emniyet."""
    plate(Drop(g, FWD), rrect(-0.048, 0.050, 0.048, 0.182, 0.008), [], -0.575, -0.545, 'xy', GUN, STEEL, bev=0.002)
    lathe(g, (0.0, BY, 0.0), 'z', [(0.026, -0.575), (0.026, -0.628), (0.0245, -0.632), (0.0245, -0.638), (0.022, -0.646),
                                   (0.015, -0.653), (0.0, -0.656)], GUN, STEEL, n=20)
    with g.lvl(1):
        torus(g, (0.0, BY, -0.611), 'z', 0.026, 0.0022, GUN, STEEL, n=20, m=5)
    for s in (-1, 1):
        for v in (0.174, 0.062):
            sweep(g, [(s * 0.040, v, -0.566), (s * 0.058, v, -0.586), (s * 0.072, v, -0.610), (s * 0.075, v, -0.625)], roundbar(0.012, 0.008),
                  GUN, STEEL, up=(0, 1, 0))
        # tutamak: kaburgalı ahşap, uçlarında çelik yüksük
        prof = [(0.0145, 0.076)]
        for k in range(7):
            v = 0.080 + k * 0.012
            prof += [(0.0155, v), (0.0155, v + 0.007), (0.0145, v + 0.010)]
        prof += [(0.0145, 0.160)]
        lathe(g, (s * 0.075, 0.0, -0.625), 'y', prof, WOODG, WOOD, n=12)
        for v0, v1 in ((0.066, 0.076), (0.160, 0.170)):
            cyl(g, (s * 0.075, (v0 + v1) / 2, -0.625), 0.0165, v1 - v0, 'y', GUN, STEEL, n=12, bev=0.0015)
    with g.lvl(1):
        # kelebek tetik: üstte iki kulakta pim, aşağı-arkaya inen başparmak kanatları
        for s in (-1, 1):
            box(g, (s * 0.010, 0.177, -0.580), (0.004, 0.010, 0.012), GUN, STEEL, bev=0.001)
        cyl(g, (0.0, 0.177, -0.582), 0.0025, 0.026, 'x', BRIGHT_C, BRIGHT, n=6)
        prism(g, [(-0.040, 0.150), (-0.027, 0.150), (-0.022, 0.158), (0.022, 0.158), (0.027, 0.150), (0.040, 0.150), (0.042, 0.162),
                  (0.012, 0.178), (-0.012, 0.178), (-0.042, 0.162)], -0.594, -0.589, 'xy', GUN, STEEL, bev=0.001)
        # emniyet (предохранитель): tetiğin üstünde dönen dil
        cyl(g, (-0.026, 0.181, -0.585), 0.004, 0.006, 'y', GUN, STEEL, n=8)
        box(g, (-0.012, 0.183, -0.590), (0.028, 0.003, 0.008), GUN, STEEL, bev=0.001)
    with g.lvl(2):
        for s in (-1, 1):
            for v in (0.062, 0.174):
                rv(g, (s * 0.044, v, -0.575), (0, 0, -1), 0.003, GUN, STEEL)


def barrel(g):
    """Namlu: arka bilezik ve kama çıkıntısı, kanatçıklı bölüm, konik ek, gaz odası ve ayarlayıcı, arpacık, ağız freni (paraşüt
    tipi: arka disk, altı kol, önde delikli kapak); altında gaz silindiri (piston kılavuz borusu)."""
    C = (0.0, BY, 0.0)
    lathe(g, C, 'z', [(0.022, RS1), (0.025, RS1 + 0.003), (0.025, 0.057), (0.0215, 0.060), (0.0195, 0.060)], GUN, STEEL, n=16)
    boxr(g, -0.008, 0.008, 0.094, BY - 0.022, 0.016, 0.046, GUN, STEEL, bev=0.0015)
    cyl(g, (0.0, BY, 0.3625), 0.0195, 0.605, 'z', GUN, STEEL, n=12)
    with g.lvl(1):
        for k in range(50):
            s0 = 0.062 + k * 0.01205
            lathe(g, C, 'z', [(0.019, s0), (0.0275, s0 + 0.0006), (0.0275, s0 + 0.0034), (0.019, s0 + 0.004)], GUN, STEEL, n=12)
    lathe(g, C, 'z', [(0.0195, 0.665), (0.0160, 0.690), (0.0155, 0.692)], GUN, STEEL, n=12)
    cyl(g, (0.0, BY, 0.772), 0.0155, 0.160, 'z', GUN, STEEL, n=12)
    # gaz silindiri ve gaz odası, ayarlayıcı
    cylp(g, (0.0, 0.083, RS1), (0.0, 0.083, 0.676), 0.011, GUN, STEEL, n=12)
    lathe(g, C, 'z', [(0.0, 0.664), (0.0215, 0.664), (0.0225, 0.668), (0.0225, 0.716), (0.0215, 0.720), (0.0, 0.720)], GUN, STEEL, n=14)
    boxr(g, -0.0125, 0.0125, 0.074, BY - 0.012, 0.666, 0.718, GUN, STEEL, bev=0.002)
    lathe(g, (0.0, 0.083, 0.0), 'z', [(0.0, 0.716), (0.0125, 0.716), (0.0125, 0.740), (0.011, 0.744), (0.0, 0.744)], GUN, STEEL, n=12)
    with g.lvl(1):
        for k in range(4):
            a = 2 * math.pi * k / 4 + 0.4
            box(g, (0.0125 * math.cos(a), 0.083 + 0.0125 * math.sin(a), 0.736), (0.004, 0.004, 0.006), BLACK_C, BLACK, M=Rz(a))
    with g.lvl(2):
        for z in (0.676, 0.708):
            cyl(g, (0.0, 0.098, z), 0.0025, 0.0265, 'x', BRIGHT_C, BRIGHT, n=6)
    # arpacık: taban bilezik, dik sütun, iki koruyucu yanak ve cıvatası, arpacık ve somunu
    lathe(g, C, 'z', [(0.0, 0.735), (0.0200, 0.735), (0.0205, 0.738), (0.0205, 0.762), (0.0200, 0.765), (0.0, 0.765)], GUN, STEEL, n=14)
    boxr(g, -0.0085, 0.0085, BY + 0.012, BY + 0.078, 0.741, 0.759, GUN, STEEL, bev=0.0015)
    for s in (-1, 1):
        prism(g, [(0.740, BY + 0.028), (0.760, BY + 0.028), (0.760, BY + 0.098), (0.756, BY + 0.104), (0.744, BY + 0.104), (0.740, BY + 0.098)],
              s * 0.0085, s * 0.0115, 'zy', GUN, STEEL, bev=0.0008)
    with g.lvl(1):
        cyl(g, (0.0, BY + 0.091, 0.750), 0.0035, 0.018, 'y', GUN, STEEL, n=8)
        cyl(g, (0.0, BY + 0.083, 0.750), 0.0055, 0.004, 'y', GUN, STEEL, n=6)
        cyl(g, (0.0, BY + 0.097, 0.750), 0.0022, 0.025, 'x', GUN, STEEL, n=6)
    # ağız freni: arka disk, boyun, altı kol, önde kapak
    lathe(g, C, 'z', [(0.0, 0.832), (0.019, 0.832), (0.040, 0.835), (0.042, 0.838), (0.042, 0.845), (0.040, 0.848), (0.019, 0.850), (0.0, 0.850)],
          GUN, STEEL, n=24)
    lathe(g, C, 'z', [(0.0, 0.850), (0.0175, 0.850), (0.0175, 0.862), (0.0, 0.862)], GUN, STEEL, n=14)
    for k in range(6):
        a0 = 2 * math.pi * k / 6
        lathe(g, C, 'z', [(0.0175, 0.860), (0.0365, 0.934), (0.0320, 0.934), (0.0130, 0.860)], GUN, STEEL, n=3, closed=True, a0=a0,
              a1=a0 + 0.52)
    lathe(g, C, 'z', [(0.0345, 0.930), (0.0375, 0.937), (0.0390, 0.946), (0.0382, 0.957), (0.0340, 0.965), (0.0270, 0.970),
                      (0.0180, 0.970), (0.0172, 0.962), (0.0220, 0.948), (0.0280, 0.936), (0.0300, 0.930)], GUN, STEEL, n=24, closed=True)


def aa_sight(g):
    """1938 uçaksavar nişangâhı (şek. 100): gaz silindirinde kelepçe (8), sağ yanda eyer (7), üst dirsek (4), mesafe cetveli
    (3), kızak (9) ve ön göz (2: dört halka, çatal), tahrik çubuğu (5), kollu tahrik kutusu (6)."""
    with g.lvl(1):
        # kelepçe: gaz silindirinde, menteşesi sağda, cıvatası solda
        ring(g, (0.0, 0.083, 0.130), 'z', 0.0112, 0.0165, 0.020, SIGHT, STEEL, n=14)
        cyl(g, (-0.0175, 0.083, 0.130), 0.0040, 0.022, 'z', SIGHT, STEEL, n=8)          # menteşe boğumu
        box(g, (0.0190, 0.083, 0.130), (0.008, 0.012, 0.016), SIGHT, STEEL, bev=0.0012)  # sıkma kulakları
        cyl(g, (0.0190, 0.084, 0.130), 0.0022, 0.022, 'y', BRIGHT_C, BRIGHT, n=6)
        # eyer: gövdenin önünden kelepçeye uzanan sağ yan lama, üstünde dirsek yuvası
        prism(g, [(RS1 - 0.004, 0.072), (0.140, 0.072), (0.142, 0.090), (0.100, 0.096), (0.060, 0.098), (RS1 - 0.004, 0.098)], -0.031, -0.036,
              'zy', SIGHT, STEEL, bev=0.001)
        box(g, (-0.026, 0.083, 0.132), (0.010, 0.012, 0.012), SIGHT, STEEL, bev=0.001)
        box(g, (-0.038, 0.100, 0.075), (0.012, 0.012, 0.022), SIGHT, STEEL, bev=0.0015)
        # arka direk (eyerden cetvelin arka ucuna) ve üst dirsek (eyerin önünden cetvelin ortasına)
        bar(g, [(-0.036, 0.098, 0.030), (-0.060, 0.160, 0.032), (-0.078, 0.214, 0.032)], 0.016, 0.006, up=(0, 0, 1), col=SIGHT, cls=STEEL)
        bar(g, [(-0.040, 0.104, 0.080), (-0.062, 0.168, 0.190), (-0.078, 0.214, 0.300)], 0.014, 0.005, up=(1, 0, 0), col=SIGHT, cls=STEEL)
        nut(g, (-0.044, 0.107, 0.075), (0, 1, 0), 0.010, col=SIGHT, cls=STEEL, washer=False, lvl=1)
        box(g, (-0.044, 0.113, 0.075), (0.003, 0.004, 0.022), SIGHT, STEEL, bev=0.001)   # kelebek
        # cetvel (mesafe ölçekli), altında kızak vidası, önde yatak; arkada dişli kutusu (çubuğun başı)
        boxr(g, -0.082, -0.074, 0.221, 0.243, 0.020, 0.440, SIGHT, STEEL, bev=0.0012)
        cylp(g, (-0.078, 0.2145, 0.050), (-0.078, 0.2145, 0.432), 0.0035, BRIGHT_C, BRIGHT, n=8, pat=P_THREAD)
        box(g, (-0.078, 0.217, 0.434), (0.010, 0.012, 0.010), SIGHT, STEEL, bev=0.0015)
        box(g, (-0.084, 0.231, 0.031), (0.028, 0.034, 0.038), SIGHT, STEEL, bev=0.002)
        # kızak ve ön göz
        boxr(g, -0.091, -0.067, 0.211, 0.251, 0.218, 0.262, SIGHT, STEEL, bev=0.002)
        cyl(g, (-0.079, 0.255, 0.240), 0.0045, 0.008, 'y', SIGHT, STEEL, n=10, pat=P_KNURL)
        cylp(g, (-0.088, 0.251, 0.240), (-0.100, 0.296, 0.240), 0.0045, SIGHT, STEEL, n=8, r2=0.0030)
        for s in (-1, 1):
            bar(g, [(-0.100, 0.296, 0.240), (-0.100 + s * 0.058, 0.345, 0.240), (-0.100 + s * 0.096, 0.400, 0.240)], 0.006, 0.003,
                up=(0, 0, 1), col=SIGHT, cls=STEEL)
            cyl(g, (-0.100 + s * 0.0935, 0.400, 0.240), 0.0035, 0.008, 'x', SIGHT, STEEL, n=8)
        for k, R in enumerate((0.0225, 0.045, 0.0675, 0.090)):
            torus(g, (-0.100, 0.400, 0.240), 'z', R, 0.0018 if k < 3 else 0.0024, SIGHT, STEEL, n=max(20, int(R * 400)), m=5)
        for k in range(4):
            a = math.pi / 2 * k
            cylp(g, (-0.100, 0.400, 0.240), (-0.100 + 0.090 * math.cos(a), 0.400 + 0.090 * math.sin(a), 0.240), 0.0013, SIGHT, STEEL, n=4)
        sphere(g, (-0.100, 0.400, 0.240), 0.0035, SIGHT, STEEL, n=8, m=4)
        # tahrik: dişli kutusundan inen çubuk ve paralel mil, altta kollu tahrik kutusu
        bar(g, [(-0.095, 0.214, 0.026), (-0.106, 0.120, 0.020), (-0.118, 0.022, 0.012)], 0.012, 0.005, up=(0, 0, 1), col=SIGHT, cls=STEEL)
        cylp(g, (-0.095, 0.214, 0.042), (-0.118, 0.022, 0.028), 0.0030, STEEL_C, STEEL, n=6)
        box(g, (-0.121, 0.006, 0.020), (0.020, 0.034, 0.036), SIGHT, STEEL, bev=0.002)
        crank(g, (-0.131, 0.006, 0.020), (-1, 0, 0), 0.042, col=SIGHT, cls=STEEL, ang=math.radians(80))
    with g.lvl(2):
        stencil(g, (-0.0822, 0.232, 0.230), (-1, 0, 0), (0, 1, 0), 0.38, 0.016, rows=1)
        nut(g, (0.0190, 0.089, 0.130), (0, 1, 0), 0.007, col=SIGHT, cls=STEEL, washer=False)
        for z in (0.035, 0.120):
            rv(g, (-0.036, 0.085, z), (-1, 0, 0), 0.0025, SIGHT, STEEL)
