# Tip 96 25 mm ikiz uçaksavar topu (Japon donanması, 1936; kara ayağı: betona cıvatalı yüksek kaide): ayrıntılı model
# (2026-12-19). Kaynaklar (S/hava/veri/aa25j.md, ref/aa25j/kaynak.txt): [2] US NavTechJap O-47(N)-2, Ek A (USASOS rapor 34:
# top ve mühimmat) ve Ek B (USASOS rapor 37: beton kaide üstündeki ikiz lafet; s. 62 boya, s. 63 şekil 1(B)–4(B));
# fotoğraflar 01 (Agana, arkadan), 02 (üstten: beşik, şarjör yuvaları), 03–04 (Iwo Jima: halka nişangâh, kollar), 07–09
# (müze: yükseliş yayı, geri tepme silindirleri, denge kamı, sütunlar). Ölçülenler ([2]): beşik 1,003 × 0,556 m, yanaklar
# arası 0,581 m (yanak 8,7 mm), taban boyu 0,80 m, alt flanş Ø0,872, ayak levhası Ø0,999 (6 cıvata), pirinç dönüş dişlisi
# Ø0,837 / 165 diş, dört hidrolik-yaylı geri tepme silindiri Ø67 × 430, pirinç yükseliş yayı 108° (beş kirişli dirsek, 12
# cıvata), iki yaylı denge tüpü 495 × Ø65 (yanakların arka flanşında; sessiz zincir, aylak dişli, muylu ucunda kam), şarjör
# 432 × 267 × 83 (15 fişek, her yanda iki Ø89 gözetleme deliği, dört tırnak), şarjör sandığı 438 × 318 × 235 (gri, ahşap
# astarlı, iki şarjör); top: namlu 1,50 m (dışarıda 1,02), soğutma kanatçıkları 14/4/11/4/2 (Ø92→79, aralarda Ø73→60, 9,5 mm,
# 19 mm aralık), alev gizleyici 0,359 m (ağız Ø78, yarıklı), gaz silindiri Ø40 × 138, gövde 149 × 171, arka levha 197 × 152,
# geri tepme 0,11 m, yükseliş -10…+80.
# Tahmin (kaynak yok): kaide (altıgen kesik piramit, delikli, 0,70 m; şekil 1(B)), muylu yüksekliği 1,73 m ve kaide ekseninin
# 0,15 m arkası, namlular arası 0,27 m, yay yarıçapı 0,34 m ve sonsuz vidanın yeri, el çarkı Ø0,38, sütunların yeri,
# nişangâh kolları ±0,66 m, halka Ø0,14, koltuk ve ayak dayanakları, kam yarıçapı 0,10, şarjör kavisi (üstü ileri, R 3 m),
# kovan oluklarının boyu ve açısı (fotoğraf 04, 07, 08'de görünür; ölçü yok).
# Düzen ([2] Ek B): solda 1 numara (nişancı): sol koltuk ve delikli ayak dayanağı (358), sol sütunun (133) tepesinde yükseliş
# krankı, sol yanakta yükseliş dişli kutuları (328, 355), yanağın dışında milde iki ateşleme pedalı (356, 357); sağda 2 numara:
# geriye eğik sağ sütun (39) ve tepesinde dönüş el çarkı (38), kavrama (45) ve kolu (72), yatay mil yuvası (56) ve fren kolu
# (57), dönüş sonsuz vidası yuvası (139) ve yön göstergesi (117), sağ koltuk (348) ve ayak dayanağı (349). Kalkan yok.
# Parçalar (oyun ekseni: +x nişancının solu, y yukarı, z namlu):
#   base: beton döşek, ankraj cıvataları, delikli altıgen kaide, ayak levhası, pirinç dönüş dişlisi; şarjör sandıkları (biri
#         açık, içinde iki şarjör), yerdeki yedek şarjörler, mermi sandığı, boş kovanlar, iki fişek
#   yaw: kundak (alt flanş, taban dökümü, kılavuz tırnakları), iki yanak (flanşlar, kaburgalar, muylu yatakları, aylak dişli
#        kulakları), yükseliş sonsuz vidası, konik dişli kutusu ve iki yanak arası çapraz mil, altında iki kovan oluğu, sol
#        yanakta yuvarlak dişli kapağı ve dişli kutuları, sol sütun ve krank,
#        pedallar ve ateşleme çubukları, sağ sütun, el çarkı, kavrama, fren, dönüş sonsuz vidası ve yuvası, yön göstergesi,
#        koltuklar, ayak dayanakları, denge tüpleri, milleri, aylak dişlileri ve zincirleri, yağlama boruları
#   pitch: beşik (pencereli yan duvarlar, boşaltma açıklıklı taban, ön çerçeve, arka eşik ve tutamak), muylular, kamlar,
#          yükseliş yayı, dört geri tepme silindiri, pirinç kızak yatakları, nişangâh kolları (döküm kök, kafes kol, çubuk),
#          önde halka nişangâh, arkada gez
#   recoil: iki top (arka levha ve tutamaklar, tampon yuvası, gövde ve kızağı, şarjör yuvası ve mandalı, iç yanda kurma dişli
#           kutusu ve kolu, geri tepme kulakları ve milleri, ön yuva ve namlu somunu, gaz pistonu örtüsü, gaz silindiri, borusu
#           ve ayarlayıcı, namlu, 35 kanatçık, bilezik, alev gizleyici) ve üstlerindeki iki dolu şarjör
# Muylu yerden 1,73 m, kaide ekseninin 0,15 m arkasında; namlu ağzı muylunun 1,846 m önünde; namlular x ±0,135.
# Denge zinciri dönen kısımda durağan çizilir: kam muylu ekseninde yuvarlak, zincirin serbest kolu yükselişle değişmez.
import random
from toplar_kit import *

# Bu top kitin eski hexnut'uyla (somun +z boyunca, yarı gömük) pişti ve öyle denetlendi: yeniden pişince aynı kalsın
HEXNUT_LEGACY = True

BOYA = 0x6F7476        # deniz grisi ([2] Ek B s. 62: "numerous coats of navy gray paint"; ton belgesiz, tahmin)
PRIMER = 0xA04A2C      # kırmızı sülyen astar ([2] Ek B: dökümler baştan sona sülyenle astarlı)
WEAR = 1.0             # sahada yıpranmış (Pasifik adaları, tuzlu hava; fotoğraf 01–04)
DUST = 0x9A9282        # mercan kumu ve beton tozu (fotoğraf 01, Guam: çukurun zemini açık renk mercan; tahmin)
# Yüzey sınıfları (doku v2): boyalı her şey PAINT (montaj cıvataları dahil: üstlerinden boyanmış); parkerize top, şarjör,
# muylu, kam ve mekanizmalar (dişli, sonsuz vida, zincir, krank, pedal, kol) STEEL; kayan yüzeyler (top kızağı, piston ve
# denge milleri, namlu içi) BRIGHT; pirinç dönüş ve yükseliş dişlileri, kızak yatakları, yağlama boruları, kovanlar BRASS.
PITCH = (0.0, 1.73, -0.15)
TIP = (0.0, 0.0, 1.846)
ELEV = (-10.0, 80.0)    # [2] Ek B (175 / 1425 mils); s. 12'deki tablo +85 der
BEVEL = 0.006
SOOT = 0.5
LOD_TRIS = (20000, 3500)

PARK = 0x3A3C3B        # parkerize çelik: top gövdeleri ve şarjörler ([2] Ek A: "very heavy parkerized finish")
D = 0x2F3234           # koyu çelik (mekanizma, zincir)
WORM = 0x55595C        # sonsuz vidalar (yağlı çelik, diş tepeleri aşınmış)
CONC = 0x9D988D        # beton
CARRIER = 0x7C817E     # şarjör sandığı (gri boyalı sac; [2] Ek A)
HE = 0xB4682E          # tahrip mermisi turuncu ([2] Ek A)
HET = 0x6B2B27         # izli tahrip mermisi bordo ([2] Ek A; yeşil bantlı)
GREEN = 0x3E6B3A
FUZE = 0xA88E5A        # tapa
TARNISH = 0x8E6A32     # kararmış pirinç

Y_PAD = 0.12           # beton döşeğin üstü
Y0 = 0.888             # kundağın alt yüzü
YD = Y0 + 0.06         # kundak tabanının üstü
YT, ZT = PITCH[1], PITCH[2]
CX0, CX1 = 0.2905, 0.2992    # yanak iç ve dış yüzü
EQX = 0.392            # denge tüpü, zincir ve kam düzlemi
IDZ, IDY = -0.355, 1.79       # aylak dişli
GX = 0.135             # namlu ekseni
CW, CT, CB, CTOP, CR, CF = 0.278, 0.011, -0.15, 0.06, -0.443, 0.563    # beşik (muyluya göre)

MAG_W, MAG_T, MAG_H, MAG_RC = 0.267, 0.083, 0.432, 3.0
MAG_A = MAG_H / MAG_RC
CASE_PROF = [(0.0, 0.0), (0.0187, 0.0), (0.0187, 0.004), (0.0165, 0.007), (0.0186, 0.012), (0.0184, 0.115), (0.0136, 0.134),
             (0.0131, 0.163), (0.0118, 0.163), (0.0, 0.153)]
RND_PROF = [(0.0185, -0.075), (0.0185, -0.005), (0.0135, 0.016), (0.0135, 0.04)]


def lerp(a, b, t):
    return a + (b - a) * t


def pz(cz, cy, r, f):
    """Arka 0°, üst 90°, ön 180°, alt 270° açısıyla (z, y) noktası (f derece)."""
    a = math.radians(f)
    return (cz - r * math.cos(a), cy + r * math.sin(a))


def arcpts(cz, cy, r, f0, f1, n):
    return [pz(cz, cy, r, f0 + (f1 - f0) * k / n) for k in range(n + 1)]


def along(pts, step):
    """Çokgen çizgide eşit aralıklı noktalar (zincir pimleri)."""
    P = [Vector(p) for p in pts]
    out, t = [], step * 0.5
    for a, b in zip(P[:-1], P[1:]):
        L = (b - a).length
        while t < L:
            out.append(a.lerp(b, t / L))
            t += step
        t -= L
    return out


def edge_band(g, pts, xa, xb, t, lvl=1, col=None, cls=PAINT):
    """Levha kenarının flanşı: (z, y) çizgisi boyunca x'te xa..xb."""
    for (za, ya), (zb, yb) in zip(pts[:-1], pts[1:]):
        L = math.hypot(zb - za, yb - ya)
        if L < 1e-4:
            continue
        phi = math.atan2(yb - ya, zb - za)
        box(g, ((xa + xb) / 2, (ya + yb) / 2, (za + zb) / 2), (abs(xb - xa), t, L + t), col, cls, M=Rx(-phi), lvl=lvl)


def rib(g, s, p0, p1, h=0.022, w=0.012, lvl=None):
    """Yanağın dış yüzünde kaburga: (z, y) p0→p1, yüksekliği h."""
    (za, ya), (zb, yb) = p0, p1
    L = math.hypot(zb - za, yb - ya)
    phi = math.atan2(yb - ya, zb - za)
    box(g, (s * (CX1 + h / 2), (ya + yb) / 2, (za + zb) / 2), (h, w, L), M=Rx(-phi), lvl=lvl)


def facet(g, k, y0, y1, R0, R1, t, holes=(), lvl=None):
    """Altıgen kesik piramidin k. yüzü (köşeler önde ve arkada, yüz normali 60k+30°): y0..y1, köşe yarıçapı R0→R1; delikler
    yüzün kendi (u, v) düzleminde (u yatay, v tabandan yukarı). Kenar yuvarlatması pişirmede (BEVEL)."""
    al = math.radians(60 * k + 30)
    h = y1 - y0
    a0, a1 = R0 * math.cos(math.pi / 6), R1 * math.cos(math.pi / 6)
    Sh = Matrix.Identity(4)
    Sh[2][1] = (a1 - a0) / h
    outer = [(-R0 / 2, 0.0), (R0 / 2, 0.0), (R1 / 2, h), (-R1 / 2, h)]
    plate(g, outer, list(holes), -t, 0.0, 'xy', M=Ry(al) @ Tr(0, y0, a0) @ Sh, lvl=lvl)


def rin(f):
    """Yükseliş yayı gövdesindeki deliklerin iç kenarı (bağlantı flanşının altında kalır)."""
    return max(0.185, 0.172 / abs(math.sin(math.radians(f))))


def mag_pt(a, off):
    """Şarjörün orta eğrisi (alttaki ağızdan yukarı, üstü ileri kavisli): yay açısı a'da, normali boyunca off ötede (z, y)."""
    return (MAG_RC - MAG_RC * math.cos(a) + off * math.cos(a), MAG_RC * math.sin(a) - off * math.sin(a))


def sheet(g, outer, holes, a0, a1, plane, col=None, cls=PAINT, lvl=None):
    """İnce delikli sac (plane düzleminde a0 ve a1'de iki yüz): duvar yalnız dış kenarda, delik kenarları açık kalır. Uzak
    görünüşlerin seyreltmesi açık kenarı korur; kitin kapalı levhasında ince delik duvarları ilk çöküp sacı yırtıyordu."""
    bm = bmesh.new()
    loops = [outer] + list(holes)
    tris = tessellate_polygon([[Vector((p[0], p[1], 0.0)) for p in lp] for lp in loops])
    allp = [p for lp in loops for p in lp]

    def pl(p, a):
        return (a, p[1], p[0]) if plane == 'zy' else (p[0], p[1], a) if plane == 'xy' else (p[0], a, p[1])

    A = [bm.verts.new(pl(p, a0)) for p in allp]
    B = [bm.verts.new(pl(p, a1)) for p in allp]
    for t in tris:
        for f in ((A[t[0]], A[t[1]], A[t[2]]), (B[t[2]], B[t[1]], B[t[0]])):
            try:
                bm.faces.new(f)
            except ValueError:
                pass
    k = len(outer)
    for i in range(k):
        j = (i + 1) % k
        bm.faces.new((A[i], A[j], B[j], B[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    g.put(bm, col, cls, lvl=lvl)


def magazine(g, M, rounds=True, lvl=None, rims=True, mouth=True, rlvl=2):
    """Tip 96 şarjörü ([2] Ek A: 432 × 267 × 83, pres sac, parkerize; her yanda iki Ø89 gözetleme deliği, dört tırnak, 15
    fişek). Yerel: ağzın (alt uç) ortası 0, y yukarı (eğri boyunca), z mermi yönü (genişlik), x kalınlık."""
    hw, ht = MAG_W / 2, MAG_T / 2
    N = 6
    front = [mag_pt(MAG_A * k / N, hw) for k in range(N + 1)]
    rear = [mag_pt(MAG_A * k / N, -hw) for k in range(N + 1)]
    holes = [mag_pt(MAG_A * f, -0.02) for f in (0.3, 0.7)]
    with g.at(M):
        for sx in (-1, 1):
            sheet(g, front + rear[::-1], [circle(c[0], c[1], 0.0472, 8, math.pi / 8) for c in holes], sx * ht, sx * (ht - 0.0022),
                  'zy', PARK, STEEL, lvl=lvl)
            if rims:
                for c in holes:
                    torus(g, (sx * (ht - 0.0008), c[1], c[0]), 'x', 0.0457, 0.0022, PARK, STEEL, n=12, m=3, lvl=2)
            # Yanlarda boyuna pres kabartma
            pts = [mag_pt(MAG_A * k / N, 0.105) for k in range(1, N)]
            with g.lvl(1):
                sweep(g, [(sx * ht, p[1], p[0]) for p in pts], [(-0.004, -0.0012), (0.004, -0.0012), (0.004, 0.0012), (-0.004, 0.0012)],
                      PARK, STEEL, up=(1, 0, 0))
        for side in (1, -1):
            pts = [mag_pt(MAG_A * k / N, side * (hw - 0.0011)) for k in range(N + 1)]
            sweep(g, [(0.0, p[1], p[0]) for p in pts], [(-0.0011, -ht + 0.0006), (0.0011, -ht + 0.0006), (0.0011, ht - 0.0006),
                  (-0.0011, ht - 0.0006)], PARK, STEEL, up=(1, 0, 0), lvl=lvl)
        # Üst kapak ve kabartması
        pt = mag_pt(MAG_A, 0.0)
        tz, ty = math.sin(MAG_A), math.cos(MAG_A)
        box(g, (0.0, pt[1] + ty * 0.005, pt[0] + tz * 0.005), (MAG_T + 0.003, 0.010, MAG_W + 0.004), PARK, STEEL,
            M=Rx(MAG_A), lvl=lvl)
        box(g, (0.0, pt[1] + ty * 0.0115, pt[0] + tz * 0.0115), (MAG_T * 0.55, 0.004, MAG_W * 0.7), PARK, STEEL,
            M=Rx(MAG_A), lvl=1)
        # Ağız dudakları
        for sx in (-1, 1):
            box(g, (sx * (ht - 0.009), -0.004, 0.0), (0.018, 0.008, MAG_W * 0.78), PARK, STEEL, lvl=lvl)
        # Dört tırnak (önde ve arkada)
        with g.lvl(1):
            a = MAG_A * 0.06
            for side in (1, -1):
                q = mag_pt(a, side * (hw + 0.004))
                for sx in (-1, 1):
                    box(g, (sx * 0.022, q[1], q[0]), (0.014, 0.02, 0.008), PARK, STEEL, M=Rx(a))
        if rounds:
            with g.lvl(rlvl):
                # Ağızdaki fişek (dudakların arasında görünür; topun üstündekinde yuvanın içinde kalır)
                if mouth:
                    lathe(g, (0.0, 0.012, -0.118), 'z', [(0.0, 0.0), (0.0185, 0.0), (0.0185, 0.118), (0.0135, 0.137), (0.0132, 0.163),
                          (0.0, 0.163)], BRASS_C, BRASS, n=10)
                    lathe(g, (0.0, 0.012, -0.118), 'z', [(0.0125, 0.158), (0.0125, 0.182), (0.0095, 0.212), (0.004, 0.231), (0.0, 0.235)],
                          HE, PAINT, n=10)
                # Gözetleme deliklerinden görünen fişekler (iki sıra, şaşırtmalı)
                for f in (0.3, 0.7):
                    s0 = MAG_H * f
                    for j in range(-2, 3):
                        a = (s0 + j * 0.0185) / MAG_RC
                        c = mag_pt(a, -0.02)
                        sx = 1 if j % 2 == 0 else -1
                        lathe(g, (sx * 0.0205, c[1], c[0]), (0.0, -math.sin(a), math.cos(a)), RND_PROF, BRASS_C, BRASS, n=8)


def carrier(g, c, psi, open_=False):
    """Şarjör taşıma sandığı ([2] Ek A: 438 × 318 × 235, gri, ahşap astarlı, iki şarjör, kilit, uçlarda tutamak). Açıkta kapak
    arkaya yatık, içinde iki şarjör."""
    W, H, Dp = 0.318, 0.42, 0.235
    with g.at(Tr(*c) @ Ry(psi)):
        if open_:
            t, w = 0.003, 0.006
            boxr(g, -W / 2, W / 2, 0.0, 0.006, -Dp / 2, Dp / 2, CARRIER, PAINT)
            for x0, x1, z0, z1 in ((-W / 2, -W / 2 + t, -Dp / 2, Dp / 2), (W / 2 - t, W / 2, -Dp / 2, Dp / 2),
                                   (-W / 2, W / 2, -Dp / 2, -Dp / 2 + t), (-W / 2, W / 2, Dp / 2 - t, Dp / 2)):
                boxr(g, x0, x1, 0.0, H, z0, z1, CARRIER, PAINT)
            for x0, x1, z0, z1 in ((-W / 2 + t, -W / 2 + t + w, -Dp / 2 + t, Dp / 2 - t), (W / 2 - t - w, W / 2 - t, -Dp / 2 + t, Dp / 2 - t),
                                   (-W / 2 + t + w, W / 2 - t - w, -Dp / 2 + t, -Dp / 2 + t + w),
                                   (-W / 2 + t + w, W / 2 - t - w, Dp / 2 - t - w, Dp / 2 - t)):
                boxr(g, x0, x1, 0.006, H - 0.012, z0, z1, WOOD_C, WOOD, pat=P_PLANK, lvl=1)
            with g.at(Tr(0, H, -Dp / 2) @ Rx(math.radians(-105))):
                boxr(g, -W / 2 - 0.003, W / 2 + 0.003, 0.0, 0.018, -0.003, Dp + 0.003, CARRIER, PAINT)
                boxr(g, -W / 2 + 0.012, W / 2 - 0.012, -0.006, 0.0, 0.012, Dp - 0.012, WOOD_C, WOOD, pat=P_PLANK, lvl=1)
                box(g, (0, 0.006, Dp + 0.009), (0.03, 0.012, 0.014), CARRIER, PAINT, lvl=2)
            for dz in (-0.055, 0.055):
                magazine(g, Tr(-0.0155, 0.014, dz) @ Ry(math.pi / 2), rounds=False, lvl=1, rims=False)
        else:
            box(g, (0, H / 2, 0), (W, H, Dp), CARRIER, PAINT)
            box(g, (0, H + 0.009, 0), (W + 0.006, 0.018, Dp + 0.006), CARRIER, PAINT)
            box(g, (0, H + 0.019, 0.0), (W * 0.55, 0.004, Dp * 0.5), CARRIER, PAINT, lvl=1)
            box(g, (0, H + 0.006, Dp / 2 + 0.007), (0.03, 0.026, 0.008), CARRIER, PAINT, lvl=2)
        with g.lvl(1):
            for yy in (0.11, 0.30):
                for x0, x1, z0, z1 in ((-W / 2 - 0.0025, -W / 2 + 0.001, -Dp / 2, Dp / 2), (W / 2 - 0.001, W / 2 + 0.0025, -Dp / 2, Dp / 2),
                                       (-W / 2, W / 2, -Dp / 2 - 0.0025, -Dp / 2 + 0.001), (-W / 2, W / 2, Dp / 2 - 0.001, Dp / 2 + 0.0025)):
                    boxr(g, x0, x1, yy - 0.007, yy + 0.007, z0, z1, CARRIER, PAINT)
            box(g, (0, H - 0.035, Dp / 2 + 0.006), (0.04, 0.05, 0.012), CARRIER, PAINT)
            for sx in (-1, 1):
                tube(g, [(sx * W / 2, H - 0.06, -0.06), (sx * (W / 2 + 0.026), H - 0.07, -0.05), (sx * (W / 2 + 0.026), H - 0.07, 0.05),
                         (sx * W / 2, H - 0.06, 0.06)], 0.005, CARRIER, PAINT, n=6)
        for k in range(3):
            cyl(g, (-W * 0.3 + W * 0.3 * k, H + 0.002, -Dp / 2 - 0.006), 0.006, W * 0.26, 'x', CARRIER, PAINT, n=8, lvl=1)


def spent_case(g, p, psi, col, tilt=0.035, lvl=2):
    """Yerde yatan boş kovan (25 × 163, şişe boyunlu, kenarsız): p dip ortasının yer izdüşümü."""
    d = (math.sin(psi) * math.cos(tilt), -math.sin(tilt), math.cos(psi) * math.cos(tilt))
    lathe(g, (p[0], p[1] + 0.0187, p[2]), d, CASE_PROF, col, BRASS, n=6, lvl=lvl)


def build_base(g):
    rng = random.Random(25)
    with g.part('base'):
        # Beton döşek (2,0 × 2,0 m, yerden 0,12 m; görünmeyen alt yüzü yok, dokuda yer kaplamasın)
        lathe(g, (0, 0, 0), 'y', [(math.sqrt(2.0), -0.06), (math.sqrt(2.0), Y_PAD), (0.0, Y_PAD)], CONC, CONCRETE, n=4, M=Ry(math.pi / 4))
        # Altıgen ayak flanşı (kenar ortası 0,70 m) ve 12 ankraj cıvatası
        lathe(g, (0, 0, 0), 'y', [(0.808, Y_PAD), (0.808, 0.142), (0.0, 0.142)], n=6, M=Ry(math.radians(30)))
        for k in range(6):
            al = math.radians(60 * k + 30)
            nx, nz, tx, tz = math.sin(al), math.cos(al), math.cos(al), -math.sin(al)
            for u in (-0.15, 0.15):
                p = (0.645 * nx + u * tx, 0.142, 0.645 * nz + u * tz)
                hexnut(g, p, (0, 1, 0), 0.032)
                cyl(g, (p[0], 0.142 + 0.03, p[2]), 0.0095, 0.022, 'y', STEEL_C, STEEL, n=8, lvl=2)
        # Kaide (şekil 1(B)): deliksiz etek ve üç sıra delikli altı yüz; köşeler önde ve arkada, kaynaklı
        for k in range(6):
            facet(g, k, 0.142, 0.262, 0.66, 0.60, 0.012)
            holes = [circle(u, 0.10, 0.047, 12) for u in (-0.17, 0.0, 0.17)] + [circle(u, 0.42, 0.042, 12) for u in (-0.12, 0.12)]
            if k == 3:
                holes.append(circle(0.0, 0.27, 0.075, 16))       # el deliği (ankraj somunlarına)
            else:
                holes += [circle(u, 0.27, 0.047, 12) for u in (-0.10, 0.10)]
            facet(g, k, 0.262, 0.80, 0.60, 0.535, 0.012, holes)
            c = math.radians(60 * k)
            tube(g, [(0.66 * math.sin(c), 0.142, 0.66 * math.cos(c)), (0.60 * math.sin(c), 0.262, 0.60 * math.cos(c)),
                     (0.535 * math.sin(c), 0.80, 0.535 * math.cos(c))], 0.006, None, PAINT, n=6, lvl=1, pat=P_WELD)
        lathe(g, (0, 0, 0), 'y', [(0.585, 0.255), (0.612, 0.255), (0.612, 0.27), (0.585, 0.27)], n=6, closed=True, M=Ry(math.radians(30)))
        # Üst flanş, ayak levhası (Ø0,999, 6 cıvata), yükseltilmiş halka, pirinç dönüş dişlisi (Ø0,837, 165 diş)
        lathe(g, (0, 0, 0), 'y', [(0.43, 0.80), (0.555, 0.80), (0.555, 0.828), (0.43, 0.828)], n=48, closed=True, lvl=1)
        bolt_ring(g, (0, 0.828, 0), 'y', 0.528, 12, 0.022, col=None, cls=PAINT, a0=math.radians(15))
        cyl(g, (0, 0.8385, 0), 0.4995, 0.021, 'y', n=56)
        bolt_ring(g, (0, 0.849, 0), 'y', 0.475, 6, 0.026, col=None, cls=PAINT, washer=True)
        lathe(g, (0, 0, 0), 'y', [(0.35, 0.849), (0.43, 0.849), (0.43, 0.858), (0.35, 0.858)], n=48, closed=True, lvl=1)
        lathe(g, (0, 0, 0), 'y', [(0.369, 0.858), (0.4072, 0.858), (0.4072, 0.884), (0.369, 0.884)], BRASS_C, BRASS, n=48, closed=True)
        st = 2 * math.pi / 165
        pts = []
        for i in range(165):
            for f, r in ((0.0, 0.4072), (0.25, 0.4185), (0.5, 0.4072)):
                pts.append((r * math.sin((i + f) * st), r * math.cos((i + f) * st)))
        plate(g, pts, [circle(0, 0, 0.40, 24)], 0.8585, 0.8835, 'xz', BRASS_C, BRASS, lvl=2)
        for k in range(8):
            a = 2 * math.pi * (k + 0.5) / 8
            cyl(g, (0.388 * math.sin(a), 0.8855, 0.388 * math.cos(a)), 0.006, 0.004, 'y', STEEL_C, STEEL, n=8, lvl=2)
        g.oil.append(((0.40, Y_PAD, -0.88), 0.10))
        g.oil.append(((-0.55, Y_PAD, 0.84), 0.08))
        g.oil.append(((-0.30, 0.849, -0.38), 0.05))

        # Çukurun içi: şarjör sandıkları (biri açık), mermi sandığı, yedek şarjörler, boş kovanlar, iki fişek
        carrier(g, (1.55, 0.0, -1.20), math.radians(25))
        carrier(g, (1.95, 0.0, -0.50), math.radians(-65))
        carrier(g, (-1.60, 0.0, -1.25), math.radians(35), open_=True)
        crate(g, (-1.85, 0.0, 0.20), (0.46, 0.24, 0.30), ry=math.radians(80))
        cs, cc = math.sin(math.radians(80)), math.cos(math.radians(80))
        stencil(g, (-1.85 + 0.151 * cs, 0.12, 0.20 + 0.151 * cc), (cs, 0, cc), (0, 1, 0), 0.2, 0.08, 2)
        for (cx, cz, psi) in ((0.78, -0.78, 135), (-0.74, -0.74, 57)):
            ps = math.radians(psi)
            dx, dz = -math.cos(ps), math.sin(ps)
            magazine(g, Tr(cx - dx * MAG_H / 2, Y_PAD + MAG_T / 2, cz - dz * MAG_H / 2) @ Ry(ps) @ Rz(math.pi / 2), lvl=1)
        magazine(g, Tr(1.55, 0.0, -1.20) @ Ry(math.radians(25)) @ Tr(0.0, 0.012, 0.20) @ Rx(-0.094) @ Ry(math.pi / 2), lvl=1)
        nf = len(g.fcls)
        for (p, psi, proj, band) in (((-1.30, -0.95), 70, HE, None), ((1.25, -0.70), -40, HET, GREEN)):
            ps = math.radians(psi)
            d = (math.sin(ps), 0.0, math.cos(ps))
            base = (p[0], 0.0194, p[1])
            shell(g, base, d, 25, 0.163, 0.072, col_proj=proj, lvl=1, rim=False, n=12, neck=0.46, fuze_col=FUZE, ogive=0.5)
            if band:
                M, _ = look(base, (base[0] + d[0], base[1], base[2] + d[2]))
                with g.at(M):
                    cyl(g, (0, 0, 0.163 + 0.032), 0.01262, 0.008, 'z', band, PAINT, n=12, lvl=2)
        # Tapalar pirinç (kit tapayı işlenmiş çelik sayar)
        for i in range(nf, len(g.fcls)):
            if g.fcls[i] == BRIGHT and g.fcol[i] == FUZE:
                g.fcls[i] = BRASS
        excl = [(1.55, -1.20, 0.30), (1.95, -0.50, 0.30), (-1.60, -1.25, 0.36), (-1.85, 0.20, 0.34), (0.78, -0.78, 0.30),
                (-0.74, -0.74, 0.30), (-1.20, -0.92, 0.16), (1.15, -0.58, 0.16), (1.70, -0.98, 0.30)]
        placed = []
        tries = 0
        while len(placed) < 26 and tries < 4000:
            tries += 1
            r = rng.uniform(0.84, 2.05)
            a = rng.uniform(0.0, 2 * math.pi)
            ps = rng.uniform(0.0, 2 * math.pi)
            x, z = r * math.sin(a), r * math.cos(a)
            xe, ze = x + 0.163 * math.sin(ps), z + 0.163 * math.cos(ps)
            m, me = max(abs(x), abs(z)), max(abs(xe), abs(ze))
            if (m < 1.0) != (me < 1.0) or abs(m - 1.0) < 0.025 or abs(me - 1.0) < 0.025 or math.hypot(xe, ze) < 0.83:
                continue
            if any((px - ex) ** 2 + (pz_ - ez) ** 2 < er ** 2 for ex, ez, er in excl for px, pz_ in ((x, z), (xe, ze))):
                continue
            if any((x - qx) ** 2 + (z - qz) ** 2 < 0.05 ** 2 for qx, qz in placed):
                continue
            placed.append((x, z))
            # Kovanların yarısı orta görünüşte de var (yakınlaşan telefonda çukurun çevresi boş kalmasın)
            spent_case(g, (x, Y_PAD if m < 1.0 else 0.0, z), ps, BRASS_C if rng.random() < 0.6 else TARNISH,
                       lvl=1 if len(placed) % 2 else 2)


def cheek_outline():
    pts = [(-0.40, YD - 0.01), (0.40, YD - 0.01), (0.40, YD + 0.04), (0.35, YD + 0.30), (0.25, YD + 0.58), (0.10, YT - 0.09),
           (-0.01, YT - 0.05)]
    pts += arcpts(ZT, YT, 0.115, 200, 60, 10)
    pts += arcpts(IDZ, IDY, 0.036, 90, -90, 8)
    pts += [(-0.37, YT - 0.03), (-0.40, YD + 0.06)]
    return pts


def build_yaw(g):
    with g.part('yaw'):
        # Kundak: alt flanş (Ø0,872), köşeleri yuvarlak taban dökümü (yanakların 0,80 m tabanını taşır), göbek kapağı,
        # dönüş dişlisini kavrayan kılavuz tırnakları, yanakları bağlayan ön ve arka kiriş
        lathe(g, (0, 0, 0), 'y', [(0.372, Y0), (0.436, Y0), (0.436, Y0 + 0.0155), (0.41, Y0 + 0.024), (0.372, Y0 + 0.024)], n=40, closed=True)
        plate(g, rrect(-0.37, -0.43, 0.37, 0.43, 0.14, 4), [], Y0 + 0.016, YD, 'xz')
        cyl(g, (0, YD + 0.01, 0), 0.08, 0.02, 'y', n=24, lvl=1)
        bolt_ring(g, (0, YD + 0.02, 0), 'y', 0.062, 6, 0.016, col=None, cls=PAINT)
        grease(g, (0.0, YD + 0.02, 0.0), (0, 1, 0))
        for k in range(7):
            ps = math.radians(270 + 360 * (k + 0.5) / 7)
            box(g, (0.437 * math.sin(ps), 0.880, 0.437 * math.cos(ps)), (0.07, 0.024, 0.018), M=Ry(ps), lvl=1)
            hexnut(g, (0.4465 * math.sin(ps), 0.882, 0.4465 * math.cos(ps)), (math.sin(ps), 0, math.cos(ps)), 0.016, col=None, cls=PAINT, washer=False)
        boxr(g, -CX0, CX0, YD, YD + 0.10, -0.40, -0.37)
        boxr(g, -CX0, CX0, YD, YD + 0.12, 0.36, 0.40)
        g.oil.append(((0.12, YD, 0.10), 0.07))
        g.oil.append(((-0.10, YD, -0.20), 0.05))
        # Gres ve yağ izleri: sonsuz vidalar (yay ve dönüş dişlisiyle kavrama), pedal mili, muylu yatakları, denge mili
        # salmastraları, aylak dişliler ve zincirler
        g.oil.append(((0.0, 1.4335, 0.0576), 0.08))
        g.oil.append(((-0.432, 0.874, 0.0), 0.07))
        g.oil.append(((0.315, 1.03, 0.12), 0.03))
        for s in (1, -1):
            g.oil.append(((s * 0.33, YT, ZT), 0.07))
            g.oil.append(((s * EQX, 1.55, -0.421), 0.035))
            g.oil.append(((s * EQX, IDY, IDZ), 0.05))

        # Yanaklar (8,7 mm; ön flanş 48, arka flanş 79 mm), kaburgalar, taban pabuçları, muylu yatakları ve kapakları
        out = cheek_outline()
        front = [(0.40, YD - 0.01), (0.40, YD + 0.04), (0.35, YD + 0.30), (0.25, YD + 0.58), (0.10, YT - 0.09), (-0.01, YT - 0.05)]
        rear = [pz(IDZ, IDY, 0.036, -90), (-0.37, YT - 0.03), (-0.40, YD + 0.06), (-0.40, YD - 0.01)]
        top = [pz(ZT, YT, 0.115, 60), pz(IDZ, IDY, 0.036, 90)]
        for s in (1, -1):
            plate(g, out, [], min(s * CX0, s * CX1), max(s * CX0, s * CX1), 'zy')
            edge_band(g, front, s * CX1, s * 0.347, 0.008)
            edge_band(g, rear, s * CX1, s * 0.378, 0.008)
            edge_band(g, top, s * CX1, s * 0.347, 0.008)
            for p0, p1 in (((0.30, YD + 0.05), (-0.10, YT - 0.055)), ((-0.36, YD + 0.05), (-0.20, YT - 0.065)),
                           ((-0.385, YD + 0.32), (0.335, YD + 0.32)), ((-0.15, YD + 0.03), (-0.15, YT - 0.075))):
                rib(g, s, p0, p1, lvl=1)
            boxr(g, s * 0.25, s * 0.345, YD, YD + 0.016, -0.40, 0.40, lvl=1)
            for xx in (0.268, 0.325):
                bolt_line(g, (s * xx, YD + 0.016, -0.36), (s * xx, YD + 0.016, 0.36), 7, (0, 1, 0), 0.018, col=None, cls=PAINT)
            cyl(g, (s * 0.327, YT, ZT), 0.075, 0.056, 'x', n=24)
            box(g, (s * 0.327, YT + 0.064, ZT), (0.056, 0.026, 0.20))
            for dz in (-0.085, 0.085):
                hexnut(g, (s * 0.327, YT + 0.077, ZT + dz), (0, 1, 0), 0.024, col=None, cls=PAINT, washer=False)
            grease(g, (s * 0.355, YT + 0.035, ZT + 0.03), (s, 0, 0))
            cyl(g, (s * 0.315, IDY, IDZ), 0.03, 0.032, 'x', n=16, lvl=1)

        # Yükseliş: sonsuz vida (muylunun 235°'sinde yay dişlisine geçer), yuvası, konik dişli kutusu, çapraz mil, payanda
        with g.at(Tr(0.0, 1.4335, 0.0576) @ Rx(math.radians(145))), g.lvl(1):
            cyl(g, (0, 0, 0), 0.022, 0.10, 'z', WORM, STEEL, n=14, pat=P_THREAD)
            cyl(g, (0, 0, 0.01), 0.009, 0.20, 'z', D, STEEL, n=8)
            for sx in (-1, 1):
                box(g, (sx * 0.030, -0.004, 0), (0.008, 0.072, 0.17))
                for zz in (-0.06, 0.0, 0.06):
                    hexnut(g, (sx * 0.034, 0.022, zz), (sx, 0, 0), 0.012, col=None, cls=PAINT, washer=False)
            box(g, (0, 0.035, 0), (0.068, 0.008, 0.17))
            for sz in (-1, 1):
                cyl(g, (0, 0, sz * 0.085), 0.029, 0.014, 'z', n=14)
            box(g, (0.025, 0.022, 0.108), (0.11, 0.05, 0.05))
            grease(g, (0.0, 0.039, -0.03), (0, 1, 0))
        CSY, CSZ = 1.3535, -0.0182
        cylp(g, (0.075, CSY, CSZ), (CX0, CSY, CSZ), 0.022, n=14, lvl=1)
        for xx in (0.11, 0.255):
            cyl(g, (xx, CSY, CSZ), 0.029, 0.016, 'x', n=14, lvl=1)
        cylp(g, (0.046, 1.395, 0.09), (0.046, YD + 0.12, 0.37), 0.014, n=10, lvl=1)
        # Çapraz mil sağ yanağa dek sürer (fotoğraf 07); iki yanakta iç yatak flanşı, sol yanağın dışında yuvarlak dişli kapağı
        cylp(g, (-0.03, CSY, CSZ), (-CX0, CSY, CSZ), 0.016, PARK, STEEL, n=12, lvl=1)
        for s in (1, -1):
            cyl(g, (s * (CX0 - 0.007), CSY, CSZ), 0.038, 0.014, 'x', n=18, lvl=1)
            bolt_ring(g, (s * (CX0 - 0.014), CSY, CSZ), (-s, 0, 0), 0.029, 4, 0.011, col=None, cls=PAINT, a0=math.radians(45))
        cyl(g, (CX1 + 0.014, CSY, CSZ), 0.072, 0.028, 'x', n=24, lvl=1)
        for b in (75, 130, 180, 230, 285):
            br = math.radians(b)
            hexnut(g, (CX1 + 0.028, CSY + 0.058 * math.cos(br), CSZ + 0.058 * math.sin(br)), (1, 0, 0), 0.012, col=None, cls=PAINT, washer=False)
        # Boş kovan olukları (fotoğraf 04, 07, 08): her topun altında, çapraz milin altından öne eğik düz sac; iç kenarda dudak,
        # dış kenarda yanağa iki köşebent, altta yanaktan yanağa iki çubuk (beşiğin süpürdüğü alanın dışında)
        z0, y0, z1, y1 = -0.02, 1.302, 0.24, 1.13
        Lc = math.hypot(z1 - z0, y1 - y0)
        al = math.atan2(y0 - y1, z1 - z0)
        ny, nz = math.cos(al), math.sin(al)
        zm, ym = (z0 + z1) / 2, (y0 + y1) / 2
        for s in (1, -1):
            box(g, (s * 0.17, ym - ny * 0.003, zm - nz * 0.003), (0.204, 0.006, Lc), M=Rx(al), lvl=1)
            box(g, (s * 0.0705, ym + ny * 0.0135, zm + nz * 0.0135), (0.005, 0.033, Lc), M=Rx(al), lvl=1)
            for t in (0.25, 0.75):
                zc, yc = lerp(z0, z1, t), lerp(y0, y1, t)
                box(g, (s * (0.255 + CX0) / 2, yc - ny * 0.018, zc - nz * 0.018), (CX0 - 0.255, 0.024, 0.05), M=Rx(al), lvl=1)
        for t in (0.06, 0.94):
            zc, yc = lerp(z0, z1, t), lerp(y0, y1, t)
            cylp(g, (-CX0, yc - ny * 0.016, zc - nz * 0.016), (CX0, yc - ny * 0.016, zc - nz * 0.016), 0.010, n=10, lvl=1)
        # Sol yanakta dişli kutuları (328, 355), sol sütun (133) ve tepesinde yükseliş krankı
        A, B = (CSZ, CSY), (-0.06, 1.50)
        L = math.hypot(B[0] - A[0], B[1] - A[1])
        phi = math.atan2(B[1] - A[1], B[0] - A[0])
        box(g, (0.332, (A[1] + B[1]) / 2, (A[0] + B[0]) / 2), (0.066, 0.064, L + 0.064), M=Rx(-phi), bev=0.008, lvl=1)
        boxr(g, CX1, 0.39, 1.455, 1.545, -0.105, -0.015, bev=0.006, lvl=1)
        for yy in (1.47, 1.53):
            bolt_line(g, (0.39, yy, -0.095), (0.39, yy, -0.025), 3, (1, 0, 0), 0.012, col=None, cls=PAINT)
        cylp(g, (0.39, 1.50, -0.06), (0.50, 1.50, -0.06), 0.022, n=14, lvl=1)
        boxr(g, 0.33, 0.585, YD - 0.03, YD + 0.012, -0.10, -0.02, bev=0.005, lvl=1)
        cylp(g, (0.56, YD - 0.03, -0.06), (0.56, 1.455, -0.06), 0.035, n=16)
        cyl(g, (0.56, 1.12, -0.06), 0.043, 0.03, 'y', n=16, lvl=1)
        boxr(g, 0.50, 0.62, 1.455, 1.545, -0.115, -0.005, bev=0.008)
        crank(g, (0.56, 1.50, -0.118), (0, 0, -1), 0.12, D, STEEL, lvl=1, ang=math.radians(200))
        box(g, (0.56, 1.558, -0.06), (0.026, 0.026, 0.026), D, STEEL, lvl=1)
        # Ateşleme pedalları (356, 357) ve çubukları, sol ayak dayanağı (358)
        cylp(g, (CX1, 1.03, 0.12), (0.545, 1.03, 0.12), 0.012, D, STEEL, n=10, lvl=1)
        cyl(g, (0.315, 1.03, 0.12), 0.026, 0.03, 'x', n=14, lvl=1)
        boxr(g, 0.53, 0.556, 1.012, 1.048, -0.03, 0.135, lvl=1)
        for xx in (0.44, 0.50):
            cyl(g, (xx, 1.03, 0.12), 0.02, 0.022, 'x', D, STEEL, n=12, lvl=1)
            cylp(g, (xx, 1.03, 0.12), (xx, 1.008, 0.25), 0.009, D, STEEL, n=8, lvl=1)
            box(g, (xx, 1.004, 0.272), (0.052, 0.008, 0.075), D, STEEL, pat=P_TREAD, M=Rx(0.12), lvl=1)
        with g.lvl(1):
            box(g, (0.334, 1.06, 0.13), (0.026, 0.06, 0.016), D, STEEL)
            for xx in (0.330, 0.339):
                tube(g, [(xx, 1.085, 0.14), (xx, 1.26, 0.315), (xx, 1.52, 0.215), (xx, 1.615, 0.08), (xx, 1.66, -0.03),
                         (xx, 1.69, -0.085)], 0.004, D, STEEL, n=6)
        plate(g, rrect(0.58, -0.10, 0.79, 0.14, 0.02, 3), [circle(x_, z_, 0.017, 8) for x_ in (0.63, 0.69, 0.75) for z_ in (-0.04, 0.05)],
              0.893, 0.901, 'xz', lvl=1)
        boxr(g, 0.53, 0.59, 0.893, YD - 0.03, -0.10, -0.02, lvl=1)

        # Dönüş: sonsuz vida (139) ve yuvası, yön göstergesi (117), yatay mil yuvası (56), fren kolu (57), eğik sağ sütun (39),
        # kavrama (45) ve kolu (72), uzaktan kumanda kutusu (82), el çarkı (38), sağ ayak dayanağı (349)
        cyl(g, (-0.432, 0.874, 0.0), 0.018, 0.17, 'z', WORM, STEEL, n=12, pat=P_THREAD, lvl=1)
        cyl(g, (-0.432, 0.874, 0.04), 0.008, 0.33, 'z', D, STEEL, n=8, lvl=1)
        boxr(g, -0.505, -0.445, 0.852, 0.952, -0.13, 0.215, bev=0.006, lvl=1)
        for z0, z1 in ((0.09, 0.125), (-0.125, -0.09)):
            boxr(g, -0.445, -0.418, 0.852, 0.888, z0, z1, lvl=1)
        boxr(g, -0.45, -0.36, 0.93, YD, -0.13, 0.215, lvl=1)
        bolt_line(g, (-0.405, YD, -0.10), (-0.405, YD, 0.19), 4, (0, 1, 0), 0.016, col=None, cls=PAINT)
        boxr(g, -0.51, -0.44, 0.952, 0.958, -0.135, 0.22, lvl=1)
        bolt_line(g, (-0.50, 0.958, -0.12), (-0.50, 0.958, 0.205), 5, (0, 1, 0), 0.012, col=None, cls=PAINT)
        cyl(g, (-0.475, 0.969, 0.03), 0.03, 0.022, 'y', n=14, lvl=1)
        gauge(g, (-0.475, 0.995, 0.03), (-0.17, 0.90, -0.39), (0, 0.4, 0.9), 0.038, lvl=2)
        F, T = Vector((-0.60, 1.005, 0.20)), Vector((-0.66, 1.50, -0.08))
        ax = (T - F).normalized()
        boxr(g, -0.655, -0.545, 0.905, 1.005, 0.14, 0.26, bev=0.008, lvl=1)
        bolt_line(g, (-0.655, 0.99, 0.155), (-0.655, 0.99, 0.245), 3, (-1, 0, 0), 0.012, col=None, cls=PAINT)
        cylp(g, (-0.545, 0.93, 0.20), (-0.505, 0.93, 0.20), 0.026, n=14, lvl=1)
        boxr(g, -0.69, -0.655, 0.925, 0.985, 0.165, 0.235, lvl=1)
        box(g, (-0.70, 0.955, 0.20), (0.02, 0.022, 0.022), D, STEEL, lvl=1)
        cylp(g, F, T, 0.036, n=16)
        cylp(g, F + ax * 0.10, F + ax * 0.17, 0.05, n=16, lvl=1)
        p = F + ax * 0.135
        lever(g, p + Vector((-0.05, 0, 0)), p + Vector((-0.15, 0.07, 0.04)), 0.008, knob=0.016, lvl=1)
        cyl(g, tuple(T - ax * 0.03), 0.045, 0.06, tuple(ax), n=16)
        handwheel(g, tuple(T + ax * 0.02), tuple(ax), 0.19, spokes=4, lvl=1)
        lever(g, (-0.515, 0.93, 0.10), (-0.525, 0.965, -0.20), 0.010, knob=0.02, lvl=1)
        cyl(g, (-0.515, 0.93, 0.10), 0.02, 0.03, 'x', n=12, lvl=1)
        plate(g, rrect(-0.79, -0.16, -0.58, 0.07, 0.02, 3), [circle(x_, z_, 0.017, 8) for x_ in (-0.75, -0.69, -0.63) for z_ in (-0.09, 0.0)],
              0.893, 0.901, 'xz', lvl=1)
        boxr(g, -0.64, -0.58, 0.893, 0.912, 0.06, 0.15, lvl=1)
        with g.lvl(2):
            box(g, (-0.322, 1.07, -0.285), (0.014, 0.03, 0.05), BRASS_C, BRASS)
            tube(g, [(-0.326, 1.085, -0.30), (-0.326, 1.35, -0.28), (-0.326, 1.60, -0.20), (-0.33, 1.68, -0.17)], 0.003, BRASS_C, BRASS, n=5)
            tube(g, [(-0.326, 1.085, -0.27), (-0.36, 1.0, -0.15), (-0.45, 0.96, -0.10)], 0.003, BRASS_C, BRASS, n=5)
        tag(g, (-CX1, 1.15, 0.05), (-1, 0, 0), (0, 1, 0), 0.09, 0.06)

        # Koltuklar (348, 354: delikli sac, yuvarlak arkalık) ve kolları
        nb = Vector((0.0, math.sin(math.radians(12)), math.cos(math.radians(12))))
        for s in (1, -1):
            seat(g, (s * 0.66, 1.19, -0.46), 0.0, w=0.34, d=0.30, lvl=1)
            cylp(g, (s * 0.66, 1.18, -0.46), (s * 0.66, 1.12, -0.46), 0.025, n=10, lvl=1)
            lathe(g, (s * 0.66, 1.43, -0.645), nb, [(0.0, -0.006), (0.07, -0.004), (0.125, 0.006), (0.14, 0.018), (0.134, 0.022),
                  (0.12, 0.012), (0.07, 0.002), (0.0, 0.0)], n=22, closed=True, pat=P_PERF, lvl=1)
            for sx in (-1, 1):
                cylp(g, (s * 0.66 + sx * 0.06, 1.20, -0.57), (s * 0.66 + sx * 0.06, 1.40, -0.64), 0.011, n=6, lvl=1)
            tube(g, [(s * 0.345, 0.97, -0.30), (s * 0.55, 1.02, -0.36), (s * 0.66, 1.10, -0.46)], 0.02, None, PAINT, n=10, lvl=1)
            boxr(g, s * 0.30, s * 0.35, 0.95, 0.99, -0.33, -0.27, lvl=1)

        # Denge düzeni (iki yan): yaylı tüp (495 × Ø65) arka flanşta, mil, çatal, aylak dişli, sessiz zincir (kama sarılır)
        for s in (1, -1):
            x = s * EQX
            cylp(g, (x, 1.03, -0.4475), (x, 1.525, -0.4226), 0.0325, n=18)
            cylp(g, (x, 0.995, -0.4493), (x, 1.035, -0.4473), 0.036, n=18, lvl=1)
            cylp(g, (x, 1.52, -0.4228), (x, 1.548, -0.4214), 0.03, n=18, r2=0.022, lvl=1)
            cylp(g, (x, 1.545, -0.4216), (x, 1.605, -0.4188), 0.010, BRIGHT_C, BRIGHT, n=10, lvl=1)
            box(g, (x, 1.62, -0.4185), (0.03, 0.035, 0.026), D, STEEL, lvl=1)
            cylp(g, (x - 0.017, 1.625, -0.4185), (x + 0.017, 1.625, -0.4185), 0.004, STEEL_C, STEEL, n=8, lvl=2)
            for yy in (1.12, 1.42):
                zt = -0.4475 + (yy - 1.03) * 0.0503
                ze = -0.40 + 0.03 * (yy - (YD + 0.06)) / ((YT - 0.03) - (YD + 0.06))
                cyl(g, (x, yy, zt), 0.0365, 0.022, (0, 1, 0.0503), n=18, lvl=1)
                boxr(g, s * 0.362, s * 0.40, yy - 0.014, yy + 0.014, zt, ze, lvl=1)
                hexnut(g, (s * 0.4285, yy, zt), (s, 0, 0), 0.014, col=None, cls=PAINT, washer=False)
            boxr(g, s * 0.35, s * 0.425, 0.965, 0.995, -0.48, -0.395, lvl=1)
            cylp(g, (s * 0.35, 0.98, -0.449), (s * 0.43, 0.98, -0.449), 0.007, STEEL_C, STEEL, n=8, lvl=1)
            cylp(g, (s * CX1, IDY, IDZ), (s * (EQX + 0.02), IDY, IDZ), 0.012, STEEL_C, STEEL, n=10, lvl=1)
            cylp(g, (s * 0.33, IDY, IDZ), (s * (EQX - 0.015), IDY, IDZ), 0.018, n=12, lvl=1)
            cyl(g, (x, IDY, IDZ), 0.034, 0.022, 'x', D, STEEL, n=18, lvl=1)
            for dx in (-0.0125, 0.0125):
                cyl(g, (x + dx, IDY, IDZ), 0.046, 0.003, 'x', D, STEEL, n=20, lvl=1)
            hexnut(g, (s * (EQX + 0.014), IDY, IDZ), (s, 0, 0), 0.02)
            path = [(-0.4185, 1.625)] + arcpts(IDZ, IDY, 0.04, 0, 90, 6) + arcpts(ZT, YT, 0.10, 90, 165, 7)
            P3 = [(x, y, z) for (z, y) in path]
            sweep(g, P3, [(-0.006, -0.011), (0.006, -0.011), (0.006, 0.011), (-0.006, 0.011)], D, STEEL, up=(1, 0, 0), lvl=1)
            for q in along(P3, 0.0254):
                cyl(g, tuple(q), 0.0032, 0.027, 'x', STEEL_C, STEEL, n=6, lvl=2)


def latb(x):
    return -0.02 + 0.04 * (x - 0.40) / 0.255


def latt(x):
    return 0.04 + 0.035 * (x - 0.40) / 0.255


def build_pitch(g):
    with g.part('pitch'):
        # Beşik ([2] Ek B: 1,003 × 0,556 m, muylular dökümle bir): pencereli yan duvarlar, dudaklar, muylu göbekleri ve
        # muylular, kamlar (zincir yivi, iki kafes flanş, kilit somunu, zincir ucu)
        for s in (1, -1):
            plate(g, [(CR, CB), (CF, CB), (CF, CTOP), (CR, CTOP)], [rrect(0.30, -0.10, 0.36, -0.02, 0.015), rrect(0.38, -0.10, 0.44, -0.02, 0.015)],
                  min(s * (CW - CT), s * CW), max(s * (CW - CT), s * CW), 'zy')
            boxr(g, s * CW, s * (CW + 0.012), CTOP - 0.008, CTOP, CR, CF, lvl=1)
            boxr(g, s * CW, s * (CW + 0.008), CB, CB + 0.012, CR, CF, lvl=1)
            cyl(g, (s * 0.2815, 0, 0), 0.075, 0.007, 'x', n=24, lvl=1)
            for k in range(6):
                a = 2 * math.pi * k / 6
                rivet(g, (s * 0.285, 0.058 * math.sin(a), 0.058 * math.cos(a)), (s, 0, 0), 0.0055, lvl=2)
            cyl(g, (s * 0.33, 0, 0), 0.045, 0.104, 'x', STEEL_C, STEEL, n=20, lvl=1)
            cyl(g, (s * EQX, 0, 0), 0.094, 0.023, 'x', D, STEEL, n=24, lvl=1)
            for xa in (0.3765, 0.4035):
                x0, x1 = sorted((s * xa, s * (xa + 0.004)))
                plate(g, circle(0, 0, 0.106, 24), [circle(0.064 * math.cos(math.radians(a)), 0.064 * math.sin(math.radians(a)), 0.017, 12)
                      for a in (30, 150, 270)], x0, x1, 'zy', D, STEEL, lvl=1)
            hexnut(g, (s * 0.4075, 0, 0), (s, 0, 0), 0.045, col=D)
        # Taban (iki boşaltma açıklığı), ön çerçeve (namlu ve silindir açıklıkları, iki yarık), arka eşik ve tutamak
        plate(g, [(-CW, CR), (CW, CR), (CW, CF), (-CW, CF)], [rrect(GX - 0.035, -0.12, GX + 0.035, 0.20, 0.012, 3),
              rrect(-GX - 0.035, -0.12, -GX + 0.035, 0.20, 0.012, 3)], CB, CB + 0.008, 'xz')
        ff = [(-CW, CB), (CW, CB), (CW, 0.13), (0.24, 0.175), (-0.24, 0.175), (-CW, 0.13)]
        fh = [rrect(0.012, -0.11, 0.262, 0.06, 0.03), rrect(-0.262, -0.11, -0.012, 0.06, 0.03), rrect(0.04, 0.09, 0.22, 0.13, 0.015),
              rrect(-0.22, 0.09, -0.04, 0.13, 0.015)]
        plate(g, ff, fh, 0.547, CF, 'xy')
        boxr(g, -CW, CW, CB, -0.118, CR, CR + 0.03)
        for sx in (-1, 1):
            boxr(g, sx * 0.19, sx * 0.21, -0.14, -0.116, -0.515, CR + 0.01, lvl=1)
        cylp(g, (-0.225, -0.128, -0.51), (0.225, -0.128, -0.51), 0.012, D, STEEL, n=10, lvl=1)
        with g.lvl(1):
            for sx in (-1, 1):
                cylp(g, (sx * 0.06, -0.128, -0.51), (sx * 0.17, -0.128, -0.51), 0.015, D, STEEL, n=10, pat=P_KNURL)
        # Pirinç kızak yatakları (iki top, önde ve arkada)
        for s in (1, -1):
            X = s * GX
            for z0, z1 in ((0.13, 0.29), (-0.26, -0.14)):
                for sd in (-1, 1):
                    boxr(g, X + sd * 0.050, X + sd * 0.066, CB + 0.008, -0.110, z0, z1, BRASS_C, BRASS, lvl=1)

        # Yükseliş yayı ([2] Ek B: pirinç dişli 108°, beş kirişli dirsek, 12 cıvatalı flanş); diş yarıçapı 0,34 (tahmin)
        boxr(g, -0.06, 0.06, CB - 0.016, CB, -0.30, 0.30, lvl=1)
        for sx in (-1, 1):
            for k in range(6):
                hexnut(g, (sx * 0.04, CB - 0.016, -0.25 + 0.1 * k), (0, -1, 0), 0.018, col=None, cls=PAINT, washer=False)
        web = [(0.29, -0.148), (-0.29, -0.148)] + arcpts(0, 0, 0.298, 324, 216, 16)
        holes = []
        for fa, fb in ((229, 243.5), (251.5, 266), (274, 288.5), (296.5, 311)):
            holes.append(arcpts(0, 0, 0.272, fa, fb, 4) + [pz(0, 0, rin(f), f) for f in [fb - (fb - fa) * k / 4 for k in range(5)]])
        plate(g, web, holes, -0.006, 0.006, 'zy', lvl=1)
        with g.lvl(1):
            for f in (222.5, 247.5, 270, 292.5, 317.5):
                p0, p1 = pz(0, 0, rin(f), f), pz(0, 0, 0.29, f)
                L = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
                ph = math.atan2(p1[1] - p0[1], p1[0] - p0[0])
                box(g, (0, (p0[1] + p1[1]) / 2, (p0[0] + p1[0]) / 2), (0.026, 0.012, L), M=Rx(-ph))
        lathe(g, (0, 0, 0), (1, 0, 0), [(0.286, -0.022), (0.300, -0.022), (0.300, 0.022), (0.286, 0.022)], n=24, closed=True,
              a0=math.radians(216), a1=math.radians(324), lvl=1)
        lathe(g, (0, 0, 0), (1, 0, 0), [(0.300, -0.0155), (0.329, -0.0155), (0.329, 0.0155), (0.300, 0.0155)], BRASS_C, BRASS, n=24,
              closed=True, a0=math.radians(216), a1=math.radians(324), lvl=1)
        st = 108.0 / 51
        tp = []
        for i in range(51):
            for f, r in ((0.0, 0.329), (0.2, 0.35), (0.5, 0.35), (0.7, 0.329)):
                tp.append(pz(0, 0, r, 216 + (i + f) * st))
        tp.append(pz(0, 0, 0.329, 324))
        tp += arcpts(0, 0, 0.31, 324, 216, 12)
        plate(g, tp, [], -0.016, 0.016, 'zy', BRASS_C, BRASS, lvl=1)
        for k in range(9):
            q = pz(0, 0, 0.318, 222 + 12 * k)
            for sx in (-1, 1):
                rivet(g, (sx * 0.016, q[1], q[0]), (sx, 0, 0), 0.0045, STEEL_C, STEEL, lvl=2)

        # Dört geri tepme silindiri ([2] Ek B: Ø67 × 430): arkada salmastra somunu, önde kubbe ve dolum tapası; çerçevede bilezik
        for x in (0.047, 0.223, -0.047, -0.223):
            lathe(g, (x, -0.005, 0), 'z', [(0.0, 0.358), (0.0335, 0.358), (0.0335, 0.735), (0.029, 0.752), (0.018, 0.762), (0.0, 0.765)], n=16)
            lathe(g, (x, -0.005, 0), 'z', [(0.0, 0.335), (0.038, 0.335), (0.038, 0.358), (0.0, 0.358)], D, STEEL, n=12, lvl=1)
            hexnut(g, (x, -0.005, 0.764), (0, 0, 1), 0.016, col=D, washer=False, lvl=1)
            with g.lvl(1):
                cyl(g, (x, -0.005, 0.555), 0.039, 0.05, 'z', n=16)
                cyl(g, (x, -0.005, 0.70), 0.0365, 0.012, 'z', n=16)
        # Yağ: top kızağının pirinç yatakları ve geri tepme silindirlerinin arka salmastraları (yağ izi dünya ekseninde verilir)
        for s in (1, -1):
            for zc in (0.21, -0.20):
                g.oil.append(((s * GX, YT - 0.11, ZT + zc), 0.07))
        for x in (0.047, 0.223, -0.047, -0.223):
            g.oil.append(((x, YT - 0.005, ZT + 0.35), 0.035))

        # Nişangâhlar (iki yanda; [2] s. 13–14: kara lafetlerinde açık halka nişangâh): döküm kök, kafes kol, boyuna çubuk,
        # önde halka (Ø0,14), arkada gez
        for s in (1, -1):
            boxr(g, s * CW, s * (CW + 0.008), -0.07, 0.05, 0.44, 0.57, lvl=1)
            for yy in (-0.06, 0.042):
                for zz in (0.452, 0.558):
                    hexnut(g, (s * (CW + 0.008), yy, zz), (s, 0, 0), 0.014, col=None, cls=PAINT, washer=False)
            hexa(g, [(s * CW, -0.045, 0.465), (s * CW, 0.035, 0.465), (s * CW, 0.035, 0.545), (s * CW, -0.045, 0.545),
                     (s * 0.40, -0.02, 0.48), (s * 0.40, 0.04, 0.48), (s * 0.40, 0.04, 0.53), (s * 0.40, -0.02, 0.53)], lvl=1)
            outer = [(0.40, latb(0.40)), (0.655, latb(0.655)), (0.655, latt(0.655)), (0.40, latt(0.40))]
            holes = []
            for i in range(4):
                xa = 0.412 + i * 0.060
                xb = xa + 0.050
                holes.append([(xa + 0.010, latb(xa + 0.010) + 0.008), (xb, latb(xb) + 0.008), (xb, latt(xb) - 0.020)])
                holes.append([(xa, latb(xa) + 0.020), (xb - 0.010, latt(xb - 0.010) - 0.008), (xa, latt(xa) - 0.008)])
            plate(g, [(s * px, py) for px, py in outer], [[(s * px, py) for px, py in h] for h in holes], 0.50, 0.508, 'xy', lvl=1)
            box(g, (s * 0.663, 0.0475, 0.504), (0.03, 0.066, 0.036), lvl=1)
            cylp(g, (s * 0.66, 0.068, 0.30), (s * 0.66, 0.068, 0.79), 0.011, n=10, lvl=1)
            ring_sight(g, (s * 0.66, 0.171, 0.79), 0.07, rings=2, spokes=4, post=0.022, axis='z', lvl=1)
            torus(g, (s * 0.66, 0.171, 0.30), 'z', 0.012, 0.0025, BLACK_C, BLACK, n=12, m=6, lvl=1)
            cylp(g, (s * 0.66, 0.079, 0.30), (s * 0.66, 0.1585, 0.30), 0.004, BLACK_C, BLACK, n=6, lvl=1)


def fins():
    """Soğutma kanatçıkları ([2] Ek A: beş bölüm 14/4/11/4/2, 19 mm aralık)."""
    zs = []
    for z0, n in ((0.532, 14), (0.8315, 4), (0.9105, 11), (1.1275, 4)):
        zs += [z0 + 0.019 * k for k in range(n)]
    return zs + [1.2115, 1.2305]


def hider_r(z):
    t = (z - 1.536) / (1.846 - 1.536)
    return lerp(0.0272, 0.039, t), lerp(0.0222, 0.0345, t)


def gun(g, s):
    """Tip 96 25 mm top ([2] Ek A; muyluya göre): s=1 sol top, -1 sağ (kurma dişli kutusu iç yanda)."""
    X, io = s * GX, -s
    # Arka levha ve tutamakları, künye, tampon yuvası, gövde ve yan kapağı, kızak
    boxr(g, X - 0.062, X + 0.062, -0.10, 0.052, -0.45, -0.439, PARK, STEEL)
    with g.lvl(1):
        for sx in (-1, 1):
            tube(g, [(X + sx * 0.055, 0.025, -0.447), (X + sx * 0.088, 0.018, -0.468), (X + sx * 0.088, -0.062, -0.468),
                     (X + sx * 0.055, -0.07, -0.447)], 0.0075, PARK, STEEL, n=8)
    tag(g, (X, -0.02, -0.45), (0, 0, -1), (0, 1, 0), 0.07, 0.045)
    boxr(g, X - 0.0395, X + 0.0395, -0.095, 0.051, -0.439, -0.274, PARK, STEEL, bev=0.006)
    boxr(g, X - 0.0745, X + 0.0745, -0.105, 0.066, -0.274, 0.33, PARK, STEEL, bev=0.006)
    boxr(g, X - 0.05, X + 0.05, -0.115, -0.104, -0.26, 0.29, BRIGHT_C, BRIGHT, lvl=1)
    boxr(g, X - 0.058, X + 0.058, -0.109, -0.104, -0.26, 0.29, BRIGHT_C, BRIGHT, lvl=1)
    with g.lvl(1):
        c0, c1 = sorted((X + s * 0.0745, X + s * 0.0775))
        boxr(g, c0, c1, -0.08, 0.04, -0.20, 0.20, PARK, STEEL)
    for yy in (0.03, -0.07):
        rivet_line(g, (X + s * 0.0775, yy, -0.17), (X + s * 0.0775, yy, 0.17), 5, (s, 0, 0), 0.004, PARK, STEEL)
    tag(g, (X + s * 0.0745, -0.02, -0.235), (s, 0, 0), (0, 1, 0), 0.05, 0.035)
    # Şarjör yuvası dökümü ve mandalı
    plate(g, rrect(X - 0.054, -0.09, X + 0.054, 0.30, 0.012, 3), [rrect(X - 0.0425, -0.031, X + 0.0425, 0.241, 0.004, 2)], 0.066, 0.090,
          'xz', PARK, STEEL)
    lever(g, (X, 0.09, -0.07), (X, 0.125, -0.115), 0.006, knob=0.011, col=PARK, lvl=1)
    # İç yanda kurma dişli kutusu ve kolu
    b0, b1 = sorted((X + io * 0.0745, X + io * 0.0965))
    boxr(g, b0, b1, -0.082, 0.057, 0.11, 0.29, PARK, STEEL, lvl=1)
    cyl(g, (X + io * 0.0995, 0.01, 0.20), 0.022, 0.006, 'x', PARK, STEEL, n=14, lvl=1)
    cylp(g, (X + io * 0.104, -0.01, 0.20), (X + io * 0.104, 0.055, -0.21), 0.0075, PARK, STEEL, n=8, lvl=1)
    sphere(g, (X + io * 0.104, 0.055, -0.215), 0.014, BLACK_C, BLACK, n=10, m=5, lvl=1)
    # Geri tepme kulakları (dış ve iç), gözler ve piston milleri (silindirlere girer)
    o0, o1 = sorted((X + s * 0.0745, s * 0.238))
    boxr(g, o0, o1, -0.025, 0.015, 0.20, 0.33, PARK, STEEL, lvl=1)
    i0, i1 = sorted((s * 0.030, X + io * 0.0745))
    boxr(g, i0, i1, -0.025, 0.015, 0.295, 0.33, PARK, STEEL, lvl=1)
    for xe in (s * 0.223, s * 0.047):
        cyl(g, (xe, -0.005, 0.315), 0.017, 0.03, 'z', PARK, STEEL, n=14, lvl=1)
        cylp(g, (xe, -0.005, 0.33), (xe, -0.005, 0.47), 0.011, BRIGHT_C, BRIGHT, n=10, lvl=1)
    # Ön yuva ve namlu somunu, namlu (1,50 m; dışarıda 1,02), kanatçıklar
    cyl(g, (X, 0, 0.4235), 0.048, 0.187, 'z', PARK, STEEL, n=20)
    cyl(g, (X, 0, 0.5085), 0.052, 0.017, 'z', PARK, STEEL, n=20, pat=P_KNURL, lvl=1)
    lathe(g, (X, 0, 0), 'z', [(0.0365, 0.515), (0.030, 1.253), (0.0262, 1.262), (0.0225, 1.49), (0.0225, 1.535), (0.0125, 1.535)],
          PARK, STEEL, n=16)
    lathe(g, (X, 0, 0), 'z', [(0.0125, 1.535), (0.0125, 1.505), (0.0, 1.505)], BRIGHT_C, BRIGHT, n=16, lvl=1)
    FZ = fins()
    with g.lvl(1):
        for i, z in enumerate(FZ):
            ro = lerp(0.046, 0.0395, i / (len(FZ) - 1))
            rc = lerp(0.0365, 0.030, (z - 0.515) / (1.253 - 0.515)) - 0.003
            lathe(g, (X, 0, z), 'z', [(rc, -0.00475), (ro, -0.00475), (ro, 0.00475), (rc, 0.00475)], PARK, STEEL, n=12)
    cyl(g, (X, 0, 1.2212), 0.034, 0.0075, 'z', PARK, STEEL, n=14, lvl=1)
    # Gaz düzeni: piston örtüsü, gaz silindiri (Ø40 × 138), destek, boru, ayarlayıcı
    boxr(g, X - 0.028, X + 0.028, -0.104, -0.050, 0.33, 0.763, PARK, STEEL, bev=0.008)
    cyl(g, (X, -0.074, 0.832), 0.02, 0.138, 'z', PARK, STEEL, n=14, lvl=1)
    hexnut(g, (X, -0.074, 0.901), (0, 0, 1), 0.022, col=PARK, washer=False, lvl=1)
    boxr(g, X - 0.022, X + 0.022, -0.062, -0.028, 0.80, 0.822, PARK, STEEL, lvl=1)
    cylp(g, (X, -0.066, 0.90), (X, -0.066, 1.125), 0.0055, PARK, STEEL, n=8, lvl=1)
    boxr(g, X - 0.016, X + 0.016, -0.10, -0.044, 1.12, 1.20, PARK, STEEL, lvl=1)
    boxr(g, X - 0.008, X + 0.008, -0.046, -0.02, 1.192, 1.205, PARK, STEEL, lvl=1)
    cyl(g, (X, -0.106, 1.16), 0.012, 0.012, 'y', PARK, STEEL, n=12, pat=P_KNURL, lvl=1)
    hexnut(g, (X, -0.07, 1.20), (0, 0, 1), 0.016, col=PARK, washer=False)
    # Alev gizleyici ([2] Ek A: 0,359 m, ağız Ø78, yarıklı)
    cyl(g, (X, 0, 1.5115), 0.0285, 0.049, 'z', PARK, STEEL, n=16)
    (ro0, ri0), (ro1, ri1), (ro2, ri2), (ro3, ri3) = hider_r(1.536), hider_r(1.69), hider_r(1.80), hider_r(1.846)
    lathe(g, (X, 0, 0), 'z', [(ri0, 1.536), (ro0, 1.536), (ro1, 1.69), (ri1, 1.69)], PARK, STEEL, n=16, closed=True)
    for k in range(6):
        a0 = math.radians(60 * k + 9)
        lathe(g, (X, 0, 0), 'z', [(ri1, 1.69), (ro1, 1.69), (ro2, 1.80), (ri2, 1.80)], PARK, STEEL, n=3, closed=True, a0=a0,
              a1=a0 + math.radians(42))
    lathe(g, (X, 0, 0), 'z', [(ri2, 1.80), (ro2, 1.80), (ro3 + 0.001, 1.846), (ri3, 1.846)], PARK, STEEL, n=16, closed=True)


def build(g):
    build_base(g)
    build_yaw(g)
    build_pitch(g)
    with g.part('recoil'):
        for s in (1, -1):
            gun(g, s)
            magazine(g, Tr(s * GX, 0.072, 0.105), mouth=False, rlvl=1)
