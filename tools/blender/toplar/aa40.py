# 40 mm Automatic Gun M1 (Bofors L/60) on Carriage M2A1, ateş duruşunda: kundak dört tesviye krikosuna indirilmiş, ayaklar
# açık, tekerlekler yerden kalkık (2026-12-23 baştan kurulum). Kaynak TM 9-252 (1944): metin ve şekiller 1, 2, 47, 49, 55-56,
# 61-62, 86-92, 161; S/hava/ref/aa40 (Leighton ve Juno müze topları) ve S/hava/veri/mevcut_aa40.md. Ölçüler ve tahminler
# S/hava/cikti/aa40/plan.md ve RAPOR.md.
#   - Taban (base): merkez dökümü, dönüş yatağı ve dişli çember, ön ve arka kutu kirişler, uç dökümlerinde tesviye krikoları
#     (delikli tabla, mafsal, kapağa katlanan kol), dirsekli dingiller (ateşte dirsek yukarıda: tekerlekler 6 cm havada),
#     elektrik frenli 6.00-20 tekerlekler, yan kollar ve menteşeli kutu ayaklar (eksantrik menteşe kolu, tutucu, durdurucu),
#     dört kazık, arka dingile mafsallı alçak V top dayanağı (çapraz ve X bağlantılı borular, deri kaplı namlu yatağı, yıldız
#     topuzlu iki kilit pimi; kiriş uç dökümündeki desteğe yaslı), ön dingildeki dikey çatala bağlı tek borulu yüksek çeki oku
#     (yönlendirme bağlantısı, menteşe, halka, pim ve zinciri, kör priz, kablolar, emniyet zincirleri, teker millerine iki
#     yönlendirme borusu), fren kablosu, arka lamba, el freni, yay kilidi kolları.
#   - Dönen kısım (yaw): döküm çerçeve tabanı, kenarı takviyeli iki yan çerçeve, muylu yatakları, ortasında yükseliş pinyonu ve
#     iki yarıklı yanağı olan çapraz boru (muylunun önünde altta), solda sonsuz vida kutusu, sağda kapak; iki yanda muylunun
#     arkasında altta dişli kutusu ve çift kol (solda yükseliş, sağda dönüş), nişancıların ayaklarının önünde iki M5 yağ dişlisi
#     (gövde, motor, zincir muhafazası, öndeki iki silindir, yağ boruları), aktarma milleri, denge silindiri ön mili, boru
#     platform çerçevesi, baklavalı doldurma platformu, oturaklar ve ayaklıklar, solda iki ateş pedalı ve çubuğu (sol muyludaki
#     ateş pimine), sağda arkaya alınmış dönüş pinyonu kutusu, S kovan oluğu ve arka destek direği, yön göstergesi, iki su
#     terazisi, yükseliş sınır anahtarı.
#   - Beşik (pitch): kovan (solda yan kapak, el kurma kolu, mandal yuvaları, kama kilit pimi, emniyet kolu, yükseliş levhası, ateş
#     pimi), altta menteşeli arka kapak (kovan saptırıcı, geri tepme göstergesi), doldurucu (iki uzun kılavuz, 4'lü tarak + 3
#     fişek), M3 nişangâhı (TM şekil 161: iki kelepçeli taşıyıcı boru, iki kol; solda yükseliş "tekerleği" ve arka gez, sağda
#     sekizgen yön "kapısı" ve halkalı gez), orta düzlemde hafifletme delikli dişli yükseliş yayı (gövdesi denge kolunun
#     göbeğini taşır), boru ön uç, fren silindiri.
#   - Geri tepen kısım (recoil): namlu ve konik alev gizleyici.
#   - Bağlantılar: iki çekme tipi denge silindiri (gövde çerçevelerin ön köşesinde, kol yay gövdesindeki çapraz çubukta).
import math
import os
import random
import sys
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _bofors2x import *  # noqa: E402,F401,F403
import _bofors2x as Bx  # noqa: E402
import toplar_kit as K  # noqa: E402

BOYA = 0x5A5C38        # ENAMEL, synthetic, olive-drab, lusterless (TM 9-252 72a(1)); m19a1 ile aynı ton
PRIMER = 0x7A4632      # kırmızı oksit astar
RUST = 0x6B3B1F
DUST = 0x8E846C
MUD = 0x4C4032
WEAR = 1.1
BEVEL = 0.008
SOOT = 0.35
SHARP = 38
UV_SHAPE = 'CONCAVE'
LOD_TRIS = (18000, 3200)
PITCH = (0.0, 1.15, -0.15)
TIP = (0.0, 0.03, 2.60)
TIPS = [TIP]
ELEV = (-6.0, 90.0)
RECOIL = (0.20, 0.20)  # TM 9-252: 7,4-8,3 in, en uygunu 7,87 in; yükselişle değişmez

TY, TZ = PITCH[1], PITCH[2]
BY = TIP[1]                         # namlu ekseni (muyluya göre)
D = 0x2E3134                        # koyu çelik
PROJ_C = 0x55573A                   # HE-T M2 mermisi: zeytin yeşili (sarı yazılar dokuda yok)
FUZE_C = 0xA2916A
LENS_R = 0x7A1A12
SQ = math.sqrt
rnd = random.Random(4040)

RED = []          # yağlama noktaları (dünya): çevresinde 19 mm parlak kırmızı daire (TM 72f)
WEAR_SRC = []     # el ve ayak değen yerler (dünya): (nokta, yarıçap)
RUST_SRC = []     # pas akıntısı: (nokta, en, boy)


def W(p):
    """Beşik yerel → dünya (dinlenme duruşu)."""
    return (p[0], p[1] + TY, p[2] + TZ)


def lube(g, c, normal, world=None):
    grease(g, c, normal)
    RED.append(tuple(world if world is not None else c))


def hbox(g, A, B, col=None, cls=PAINT, lvl=None):
    """İki dikdörtgen kesit arasında konik kutu: A, B = (x0, x1, y0, y1, z) ya da ('x', x, z0, z1, y0, y1)."""
    hexa(g, A + B, col, cls, lvl=lvl)


def lip_loft(g, axis, a0, a1, s0, s1, e=0.012, f=0.012, top=True, bottom=True, bev=0.003):
    """Kutu kiriş ve başlık levhaları tek kapalı gövde (aa75j lip_beam gibi): ayrı ince başlık levhası orta görünüşte çöküp
    kirişin üstünü siliyordu (altındaki kutu yüzü gizli diye atılmıştı). axis 'z' ya da 'x' boyunca a0'dan a1'e; kesit
    s = (w, b, t): kutunun yarı genişliği, altı, üstü; başlıklar e kadar taşar, f kalınlığında."""
    import bmesh as _bmm

    def ring(w, b, t):
        pts = [(-w - e, b - f), (w + e, b - f), (w + e, b), (w, b)] if bottom else [(-w, b), (w, b)]
        pts += [(w, t), (w + e, t), (w + e, t + f), (-w - e, t + f), (-w - e, t), (-w, t)] if top else [(w, t), (-w, t)]
        if bottom:
            pts += [(-w, b), (-w - e, b)]
        return pts

    def P(u, y, a):
        return (u, y, a) if axis == 'z' else (a, y, u)

    bm = _bmm.new()
    r0 = [bm.verts.new(P(u, y, a0)) for u, y in ring(*s0)]
    r1 = [bm.verts.new(P(u, y, a1)) for u, y in ring(*s1)]
    n = len(r0)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((r0[i], r0[j], r1[j], r1[i]))
    bm.faces.new(list(reversed(r0)))
    bm.faces.new(r1)
    _bmm.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.normal_update()
    if bev:
        K.bevel_bm(bm, bev, 1)
    g.put(bm)


def zbox(za, zb, fa, fb):
    (ax0, ax1, ay0, ay1), (bx0, bx1, by0, by1) = fa, fb
    return [(ax0, ay0, za), (ax1, ay0, za), (ax1, ay1, za), (ax0, ay1, za),
            (bx0, by0, zb), (bx1, by0, zb), (bx1, by1, zb), (bx0, by1, zb)]


def xbox(xa, xb, fa, fb):
    (az0, az1, ay0, ay1), (bz0, bz1, by0, by1) = fa, fb
    return [(xa, ay0, az0), (xa, ay0, az1), (xa, ay1, az1), (xa, ay1, az0),
            (xb, by0, bz0), (xb, by0, bz1), (xb, by1, bz1), (xb, by1, bz0)]


# ================================================================ taban
def foot_jack(g, x, z, top, crank_out=False, ang=0.0):
    """Tesviye krikosu (TM şekil 55, 61): delikli yuvarlak tabla (dış flanş, flanşlı delikler), mafsal, vida, gövde, kapak ve
    kapağın oluğuna katlanan menteşeli kol."""
    with g.at(Tr(x, 0, z)):
        holes = [circle(0.122 * math.cos(a), 0.122 * math.sin(a), 0.021, 10)[::-1]
                 for a in [2 * math.pi * k / 8 + math.pi / 8 for k in range(8)]]
        plate(g, circle(0, 0, 0.19, 40), holes, 0.0, 0.016, 'xz')
        lathe(g, (0, 0, 0), 'y', [(0.172, 0.016), (0.19, 0.016), (0.19, 0.036), (0.183, 0.036), (0.176, 0.024)], n=40, closed=True, lvl=1)
        lathe(g, (0, 0, 0), 'y', [(0.0, 0.016), (0.072, 0.016), (0.064, 0.042), (0.05, 0.058), (0.0, 0.062)], n=24)
        with g.lvl(2):
            for k in range(8):
                a = 2 * math.pi * k / 8 + math.pi / 8
                torus(g, (0.122 * math.cos(a), 0.019, 0.122 * math.sin(a)), 'y', 0.024, 0.004, n=12, m=4)
        sphere(g, (0, 0.066, 0), 0.034, STEEL_C, STEEL, n=14, m=7)
        cyl(g, (0, 0.092, 0), 0.03, 0.04, 'y', BRIGHT_C, BRIGHT, n=14, pat=P_THREAD)
        lathe(g, (0, 0, 0), 'y', [(0.0, 0.108), (0.08, 0.108), (0.08, 0.118), (0.074, 0.124), (0.074, top - 0.05), (0.086, top - 0.04),
                                  (0.086, top - 0.006), (0.078, top), (0.0, top)], n=28)
        g.oil.append(((x, 0.09, z), 0.05))
        with g.lvl(1):
            for k in range(4):
                a = math.pi / 4 + k * math.pi / 2
                box(g, (0.081 * math.cos(a), top - 0.02, 0.081 * math.sin(a)), (0.012, 0.03, 0.012), M=Ry(-a))
        # menteşeli kol: kapak kenarındaki çatalda; katlıyken kapağın üstündeki oluğa yatar (TM 32), açıkken yana uzanır
        hx, hz = 0.0, 0.092
        hinge(g, (hx, top + 0.01, hz), (1, 0, 0), 0.012, 0.05, knuckles=3, lvl=1)
        if crank_out:
            M = Tr(hx, top + 0.01, hz) @ Ry(ang)
            with g.at(M):
                box(g, (0, 0, 0.11), (0.03, 0.018, 0.22), D, STEEL, bev=0.005)
                cylp(g, (0, 0.0, 0.21), (0, 0.11, 0.21), 0.013, BLACK_C, BLACK, n=10)
        else:
            box(g, (hx, top + 0.008, hz - 0.085), (0.03, 0.016, 0.17), D, STEEL, bev=0.005)
            cylp(g, (hx - 0.05, top + 0.024, -0.075), (hx + 0.05, top + 0.024, -0.075), 0.013, BLACK_C, BLACK, n=10)
        with g.lvl(2):
            lube(g, (0.0, top - 0.09, -0.0745), (0, 0, -1), (x, top - 0.09, z - 0.0745))
    WEAR_SRC.append(((x, top, z), 0.07))


def stake(g, x, z, hy, tilt=(0.0, 0.0)):
    """Üçgen kesitli kazık (TM şekil 91-92): toprağa çakılı, başı tokmaktan ezik; dibinde kabarmış toprak."""
    tx, tz = tilt
    tri = [(0.03 * math.cos(a), 0.03 * math.sin(a)) for a in (math.pi / 2, math.pi / 2 + 2.094, math.pi / 2 + 4.189)]
    bot = [(x + px - tx * 0.3, -0.25, z + pz - tz * 0.3) for (px, pz) in tri]
    tp = [(x + px, hy, z + pz) for (px, pz) in tri]
    bm_pts = bot + tp
    import bmesh as _bm
    bm = _bm.new()
    vs = [bm.verts.new(p) for p in bm_pts]
    for (a, b) in ((0, 1), (1, 2), (2, 0)):
        bm.faces.new((vs[a], vs[b], vs[b + 3], vs[a + 3]))
    bm.faces.new((vs[3], vs[4], vs[5]))
    _bm.ops.recalc_face_normals(bm, faces=bm.faces[:])
    g.put(bm, D, STEEL)
    lathe(g, (x, hy, z), 'y', [(0.0, 0.0), (0.042, 0.0), (0.046, 0.012), (0.036, 0.03), (0.0, 0.034)], D, STEEL, n=10)
    lathe(g, (x, 0, z), 'y', [(0.0, 0.018), (0.04, 0.016), (0.075, 0.006), (0.1, -0.004)], MUD_C, EARTH, n=12, lvl=1)


MUD_C = 0x5A4C3A


def loop_bracket(g, xc, yy, zc, wx, wz, t=0.009):
    """Kazık yuvası halkası: dört çubuktan dikdörtgen çerçeve (kazık içinden geçer)."""
    for sz in (-1, 1):
        boxr(g, xc - wx / 2, xc + wx / 2, yy - 0.012, yy + 0.012, zc + sz * wz / 2 - t / 2, zc + sz * wz / 2 + t / 2)
    for sx in (-1, 1):
        boxr(g, xc + sx * wx / 2 - t / 2, xc + sx * wx / 2 + t / 2, yy - 0.012, yy + 0.012, zc - wz / 2, zc + wz / 2)


def girder(g, s):
    """Ön (s=-1) ya da arka (s=+1) kutu kiriş: uca doğru alçalan kutu, üst ve alt başlık, kaynak dikişleri, uçta kriko dökümü."""
    z0, z1 = 0.30 * s, 2.12 * s
    lip_loft(g, 'z', z0, z1, (0.10, 0.14, 0.40), (0.10, 0.17, 0.37))
    with g.lvl(1):
        for sx in (-1, 1):
            for (ya, yb) in ((0.40, 0.37), (0.14, 0.17)):
                weld(g, [(sx * 0.1005, ya, z0 * 1.3), (sx * 0.1005, yb, z1)], r=0.0045)
    zc = 2.24 * s
    lathe(g, (0, 0, zc), 'y', [(0.0, 0.15), (0.11, 0.15), (0.125, 0.165), (0.125, 0.40), (0.112, 0.415), (0.0, 0.415)], n=28)
    hexa(g, zbox(2.06 * s, 2.16 * s, (-0.104, 0.104, 0.155, 0.386), (-0.112, 0.112, 0.152, 0.405)))
    with g.lvl(2):
        nut_ring(g, (0, 0.415, zc), (0, 1, 0), 0.10, 6, 0.018)
        for sx in (-1, 1):
            nut_line(g, (sx * 0.125, 0.33, zc - 0.035 * s), (sx * 0.125, 0.22, zc - 0.035 * s), 2, (sx, 0, 0), 0.018)
    foot_jack(g, 0.0, zc, 0.53, crank_out=(s < 0), ang=0.6)
    RUST_SRC.append(((0.125 * 0.7, 0.40, zc + 0.08 * s), 0.02, 0.2))
    # yay kilidi kolu ve emniyet kayışı (dingilin iç yanında, kirişin üstünde; TM şekil 84-85)
    zk = 1.33 * s
    yk = 0.412 - 0.03 * (abs(zk) - 0.30) / 1.82          # başlığın üstü bu noktada (kiriş uca doğru alçalır)
    with g.lvl(1):
        box(g, (0, yk + 0.005, zk), (0.09, 0.012, 0.12), bev=0.004)
        lever(g, (0.03, yk + 0.018, zk), (0.03, yk + 0.058, zk + 0.16 * s), 0.011, knob=0.02, col=None, cls=PAINT)
        box(g, (0.0, yk + 0.037, zk + 0.08 * s), (0.215, 0.004, 0.035), 0x5E5440, CANVAS, bev=0.0)
    WEAR_SRC.append(((0.03, yk + 0.058, zk + 0.16 * s), 0.035))


def axle(g, s):
    """Dirsekli dingil (TM şekil 61-62): kirişten geçen gövde, uçlarda dirsek kolu; ateşte dirsek yukarıda, tekerlek havada."""
    z = 1.60 * s
    cylp(g, (-0.56, 0.25, z), (0.56, 0.25, z), 0.05, n=20)
    for sx in (-1, 1):
        cyl(g, (sx * 0.118, 0.25, z), 0.078, 0.036, 'x', n=20, bev=0.006)
        boxr(g, *sorted((sx * 0.545, sx * 0.60)), 0.205, 0.505, z - 0.05, z + 0.05, bev=0.012)
        cyl(g, (sx * 0.572, 0.25, z), 0.064, 0.066, 'x', n=20)
        cyl(g, (sx * 0.582, 0.465, z), 0.068, 0.07, 'x', n=20)
        with g.lvl(2):
            nut_ring(g, (sx * 0.136, 0.25, z), (sx, 0, 0), 0.06, 6, 0.016)
            lube(g, (sx * 0.617, 0.25, z), (sx, 0, 0))
        g.oil.append(((sx * 0.12, 0.25, z), 0.07))
        wheel40(g, sx * 0.7035, 0.465, z, sx)


def wheel40(g, x, y, z, side):
    """6.00-20 tekerlek: sırtı çubuk desenli lastik, bombeli pres sac disk, 6 somun, göbek kapağı; içte elektrik fren kampanası."""
    R, w = 0.405, 0.165
    prof = [(0.262, -w / 2), (0.36, -w / 2), (0.392, -w * 0.4), (R, -w * 0.22), (R, w * 0.22), (0.392, w * 0.4), (0.36, w / 2),
            (0.262, w / 2)]
    lathe(g, (x, y, z), (side, 0, 0), prof, RUBBER_C, RUBBER, n=40, pat=P_TYRE, closed=True, wc=(x, y, z, R))
    Bx.disc(g, (x, y, z), side, 0.262, w, 0.11, dish=0.028, n=32)
    xo = x + side * (w * 0.31 + 0.028)
    lathe(g, (xo, y, z), (side, 0, 0), [(0.075, -0.004), (0.075, 0.006), (0.062, 0.02), (0.04, 0.03), (0.034, 0.05), (0.0, 0.052)], D, STEEL, n=16)
    with g.lvl(2):
        for k in range(6):
            a = 2 * math.pi * k / 6
            nut(g, (xo - side * 0.002, y + 0.098 * math.sin(a), z + 0.098 * math.cos(a)), (side, 0, 0), 0.026, col=STEEL_C, cls=STEEL)
    with g.lvl(1):
        xi = x - side * (w / 2 + 0.01)
        cyl(g, (xi, y, z), 0.19, 0.012, 'x', n=28)
        cyl(g, (xi - side * 0.03, y, z), 0.16, 0.05, 'x', D, STEEL, n=28)
        cable(g, (xi - side * 0.02, y + 0.12, z + 0.1 * (1 if z > 0 else -1)), (side * 0.12, 0.38, z * 0.92), 0.04, 0.007)


def outrigger(g, sx):
    """Yan kol ve menteşeli ayak (TM şekil 55-56): kutu kiriş, üstte eksantrik menteşe kolu, tutucu ve durdurucu, uçta kriko;
    ön yanında çift kazık yuvası."""
    lip_loft(g, 'x', sx * 0.34, sx * 0.78, (0.09, 0.16, 0.40), (0.09, 0.17, 0.39), bottom=False)
    # menteşe: kolun ucunda iki boğum, ayakta bir boğum, pim z boyunca
    hinge(g, (sx * 0.80, 0.37, 0.0), (0, 0, 1), 0.034, 0.20, knuckles=3)
    xa, xb = sx * 0.83, sx * 1.84
    lip_loft(g, 'x', xa, xb, (0.085, 0.16, 0.385), (0.07, 0.20, 0.37))
    with g.lvl(1):
        for sz in (-1, 1):
            weld(g, [(xa, 0.385, sz * 0.0855), (xb, 0.37, sz * 0.0705)], r=0.0045)
            weld(g, [(xa, 0.16, sz * 0.0855), (xb, 0.20, sz * 0.0705)], r=0.0045)
    lathe(g, (sx * 1.94, 0, 0), 'y', [(0.0, 0.19), (0.10, 0.19), (0.115, 0.205), (0.115, 0.38), (0.10, 0.395), (0.0, 0.395)], n=28)
    hexa(g, xbox(sx * 1.80, sx * 1.88, (-0.073, 0.073, 0.196, 0.374), (-0.08, 0.08, 0.19, 0.39)))
    foot_jack(g, sx * 1.94, 0.0, 0.52)
    # eksantrik menteşe kolu (üstte, ayak boyunca), tutucu ve durdurucu
    with g.lvl(1):
        cyl(g, (sx * 0.86, 0.412, 0.0), 0.03, 0.07, 'z', n=16)
        hexa(g, xbox(sx * 0.86, sx * 1.30, (-0.016, 0.016, 0.398, 0.428), (-0.014, 0.014, 0.388, 0.41)), D, STEEL)
        cylp(g, (sx * 1.30, 0.40, 0.0), (sx * 1.36, 0.45, 0.0), 0.014, D, STEEL, n=8)
        boxr(g, *sorted((sx * 1.36, sx * 1.42)), 0.385, 0.44, -0.035, 0.035, bev=0.005)
        boxr(g, *sorted((sx * 0.70, sx * 0.76)), 0.40, 0.45, -0.06, 0.06, bev=0.006)
    WEAR_SRC.append(((sx * 1.36, 0.45, 0.0), 0.04))
    # çift kazık yuvası ayağın ön yanında (-z), kazık çakılı
    xs = sx * 1.68
    with g.lvl(1):
        for yy in (0.215, 0.33):
            loop_bracket(g, xs, yy, -0.112, 0.08, 0.076)
    stake(g, xs, -0.112, 0.39, (sx * 0.05, 0.0))
    with g.lvl(2):
        for xx in (sx * 0.98, sx * 1.62):
            nut(g, (xx, 0.39, 0.06), (0, 1, 0), 0.016)
    RUST_SRC.append(((sx * 0.80, 0.34, 0.1), 0.02, 0.18))


def star_knob(g, c, lvl=1):
    """Yıldız kollu tutamak (dört topuzlu kol); mil x boyunca."""
    x, y, z = c
    with g.lvl(lvl):
        cyl(g, (x, y, z), 0.014, 0.016, 'x', BLACK_C, BLACK, n=10)
        for k in range(4):
            a = math.pi / 4 + k * math.pi / 2
            e = (x, y + 0.032 * math.sin(a), z + 0.032 * math.cos(a))
            cylp(g, (x, y, z), e, 0.006, BLACK_C, BLACK, n=6)
            sphere(g, e, 0.009, BLACK_C, BLACK, n=8, m=4)


def gun_stay(g):
    """Top dayanağı (TM 32j, şekil 61-62, 88): arka dingilin ortasına mafsallı boru çatı; dingilde dar, kirişi iki yandan sarar,
    uca doğru açılır, arka bölümü çapraz takviyeli; uçta namlu yatağı (keçeli) ve iki yıldız kollu kilit pimi. Ateşte dingilden
    çözülü, kirişin ucundaki dökümün desteğine yatık; kriko sütununu iki yandan geçer."""
    zp, yp = 1.60, 0.25
    zh, yh = 2.88, 0.20
    A = {sx: Vector((sx * 0.175, yp, zp)) for sx in (-1, 1)}
    B = {sx: Vector((sx * 0.30, yh, zh)) for sx in (-1, 1)}

    def P(sx, t):
        return A[sx] + (B[sx] - A[sx]) * t

    for sx in (-1, 1):
        cylp(g, tuple(A[sx]), tuple(B[sx]), 0.022, n=12)
        cyl(g, tuple(A[sx]), 0.06, 0.05, 'x', n=16, bev=0.006)
        with g.lvl(1):
            hexnut(g, (sx * 0.20, yp, zp), (sx, 0, 0), 0.026, col=None, cls=PAINT, lvl=1)
    zs = 2.56
    tc = (zs - zp) / (zh - zp)
    tb = (2.84 - zp) / (zh - zp)
    cylp(g, tuple(P(-1, tc)), tuple(P(1, tc)), 0.018, n=10)
    with g.lvl(1):
        for s in (-1, 1):
            cylp(g, tuple(P(-s, tc)), tuple(P(s, tb)), 0.013, n=8)
    # uç: enine boru, namlu yatağı, iki kilit pimi
    cylp(g, tuple(B[-1] + Vector((-0.02, 0, 0))), tuple(B[1] + Vector((0.02, 0, 0))), 0.024, n=12)
    boxr(g, -0.09, 0.09, yh + 0.01, yh + 0.06, zh - 0.05, zh + 0.05, bev=0.01)
    yc = yh + 0.125
    lathe(g, (0, yc, zh), 'z', [(0.075, -0.045), (0.095, -0.045), (0.095, 0.045), (0.075, 0.045)], n=24, closed=True, a0=math.pi,
          a1=2 * math.pi)
    lathe(g, (0, yc, zh), 'z', [(0.062, -0.04), (0.0755, -0.04), (0.0755, 0.04), (0.062, 0.04)], 0x3A3226, LEATHER, n=20, closed=True,
          a0=math.pi * 1.04, a1=math.pi * 1.96, lvl=1)
    for sx in (-1, 1):
        boxr(g, *sorted((sx * 0.085, sx * 0.10)), yh + 0.05, yh + 0.14, zh - 0.045, zh + 0.045, bev=0.005)
        with g.lvl(1):
            cylp(g, (sx * 0.10, yh + 0.115, zh), (sx * 0.145, yh + 0.115, zh), 0.011, BRIGHT_C, BRIGHT, n=8)
        star_knob(g, (sx * 0.153, yh + 0.115, zh))
        WEAR_SRC.append(((sx * 0.153, yh + 0.115, zh), 0.035))
    # destek: kirişin ucundaki dökümden geriye kol ve eyer (çapraz boru buna yatar)
    yS = P(1, tc).y - 0.018
    boxr(g, -0.03, 0.03, 0.15, 0.19, 2.35, zs, bev=0.006)
    boxr(g, -0.11, 0.11, yS - 0.025, yS, zs - 0.03, zs + 0.03, bev=0.006)
    with g.lvl(2):
        for sx in (-1, 1):
            nut(g, (sx * 0.075, yS, zs), (0, 1, 0), 0.012)
    RUST_SRC.append(((0.0, 0.17, 2.40), 0.02, 0.12))


def drawbar(g):
    """Çeki oku (TM 31f-g, şekil 2, 86, 90): ateşte ön dingil döndürülmüş, dingile kamalı çatal (yoke) dikey ve kirişi iki yandan
    sarar; tek kalın boru çeki oku çatalın tepesindeki yönlendirme bağlantısına menteşeli, yatay katlı. Ucunda halka (lunette),
    üstünde pim ve zinciri, yanında kör priz ve fren kablosu, altında emniyet zincirleri; bağlantıdan iki yönlendirme borusu
    teker millerinin kollarına."""
    zf = -1.60
    yt = 0.61
    lz = -3.00
    for sx in (-1, 1):
        boxr(g, *sorted((sx * 0.15, sx * 0.175)), 0.20, yt + 0.03, zf - 0.05, zf + 0.05, bev=0.01)
        cyl(g, (sx * 0.1625, 0.25, zf), 0.066, 0.034, 'x', n=16, bev=0.005)
        with g.lvl(2):
            nut(g, (sx * 0.18, 0.25, zf + 0.035), (sx, 0, 0), 0.014)
    boxr(g, -0.175, 0.175, yt - 0.03, yt + 0.03, zf - 0.07, zf + 0.05, bev=0.012)
    # yönlendirme bağlantısı: çatalın önünde, dikey pimli
    boxr(g, -0.065, 0.065, yt - 0.028, yt + 0.028, zf - 0.14, zf - 0.07, bev=0.008)
    cyl(g, (0, yt, zf - 0.105), 0.02, 0.075, 'y', BRIGHT_C, BRIGHT, n=10)
    # çeki oku: menteşe, tek boru, halka
    hinge(g, (0, yt, zf - 0.165), (1, 0, 0), 0.032, 0.11, knuckles=3)
    cylp(g, (0, yt, zf - 0.17), (0, yt + 0.005, lz + 0.12), 0.048, r2=0.040, n=18)
    boxr(g, -0.042, 0.042, yt - 0.025, yt + 0.03, lz + 0.05, lz + 0.14, bev=0.01)
    torus(g, (0, yt + 0.003, lz), 'y', 0.062, 0.022, D, STEEL, n=24, m=8)
    with g.lvl(1):
        # çeki oku pimi (üstte, menteşenin önünde) ve zinciri
        cylp(g, (0.0, yt + 0.04, -1.90), (0.0, yt + 0.09, -1.90), 0.012, BRIGHT_C, BRIGHT, n=8)
        pin_chain(g, (0.0, yt + 0.045, -1.90), (0, 1, 0), lvl=1)
        # kör priz (yanda); fren kablosu boru boyunca, çatalın önünden kirişe iner
        cyl(g, (0.06, yt, -2.62), 0.026, 0.07, 'z', BLACK_C, BLACK, n=12)
        cable(g, (0.06, yt + 0.02, -2.58), (0.07, yt + 0.03, -1.78), 0.03, 0.009)
        cable(g, (0.07, yt + 0.03, -1.78), (0.115, 0.38, -1.85), 0.04, 0.009)
        # emniyet zincirleri
        for sx in (-1, 1):
            cable(g, (sx * 0.04, yt - 0.03, lz + 0.20), (sx * 0.16, 0.03, lz + 0.50), 0.06, 0.008, STEEL_C, STEEL, n=5)
    # yönlendirme boruları: bağlantıdan teker millerinin kollarına
    for sx in (-1, 1):
        boxr(g, *sorted((sx * 0.525, sx * 0.548)), 0.45, 0.49, zf - 0.14, zf - 0.02, bev=0.006)
        cylp(g, (sx * 0.06, yt - 0.01, zf - 0.11), (sx * 0.525, 0.47, zf - 0.12), 0.015, n=8)
        sphere(g, (sx * 0.06, yt - 0.01, zf - 0.11), 0.022, n=10, m=5)
        sphere(g, (sx * 0.525, 0.47, zf - 0.12), 0.022, n=10, m=5)
    WEAR_SRC.append(((0, yt, lz), 0.08))


def base(g):
    with g.part('base'):
        # merkez dökümü: düz üstlü silindir, flanş, dönüş yatağı ve dişli çember (dönüş pinyonu dıştan geçer)
        lathe(g, (0, 0, 0), 'y', [(0.0, 0.12), (0.37, 0.12), (0.40, 0.145), (0.40, 0.43), (0.455, 0.44), (0.455, 0.462), (0.43, 0.465),
                                  (0.0, 0.465)], n=48)
        with g.lvl(1):
            for k in range(12):
                a = 2 * math.pi * (k + 0.5) / 12
                with g.at(Ry(a)):
                    hexa(g, [(-0.012, 0.15, 0.399), (0.012, 0.15, 0.399), (0.012, 0.43, 0.399), (-0.012, 0.43, 0.399),
                             (-0.012, 0.15, 0.43), (0.012, 0.15, 0.43), (0.012, 0.43, 0.452), (-0.012, 0.43, 0.452)])
        lathe(g, (0, 0, 0), 'y', [(0.36, 0.465), (0.41, 0.465), (0.41, 0.50), (0.36, 0.50)], STEEL_C, STEEL, n=40, closed=True)
        gear_ring(g, (0, 0.475, 0), 'y', 0.49, 0.026, 96, 0.016, inner=0.41)
        g.oil.append(((0.45, 0.48, 0.0), 0.1))
        g.oil.append(((-0.45, 0.48, 0.0), 0.1))
        with g.lvl(2):
            nut_ring(g, (0, 0.488, 0), (0, 1, 0), 0.452, 18, 0.02, col=STEEL_C, cls=STEEL)
            nut_ring(g, (0, 0.462, 0), (0, 1, 0), 0.445, 4, 0.02, a0=0.4)
        for s in (-1, 1):
            girder(g, s)
            axle(g, s)
        for sx in (-1, 1):
            outrigger(g, sx)
        # ön kirişin sağında (+x), arka kirişin solunda (-x, dingilin önünde: top dayanağı kirişin iki yanından geçer) kazık
        for (xs, zs) in ((0.14, -1.95), (-0.14, 1.30)):
            sgn = 1 if xs > 0 else -1
            with g.lvl(1):
                for yy in (0.215, 0.33):
                    loop_bracket(g, xs + 0.02 * sgn, yy, zs, 0.08, 0.08)
            stake(g, xs + 0.02 * sgn, zs, 0.39, (0.0, 0.04 * (1 if zs > 0 else -1)))
        gun_stay(g)
        drawbar(g)
        # arka lamba (sol arka), el freni kolu (arka dingil), fren kablosu kirişler boyunca
        with g.lvl(1):
            boxr(g, -0.24, -0.11, 0.30, 0.33, 2.20, 2.26, bev=0.004)
            boxr(g, -0.25, -0.17, 0.33, 0.43, 2.22, 2.29, BLACK_C, BLACK, bev=0.008)
            box(g, (-0.21, 0.405, 2.292), (0.05, 0.03, 0.006), LENS_R, GLASS)
            box(g, (-0.21, 0.36, 2.292), (0.05, 0.03, 0.006), 0x8A6A2A, GLASS)
            cable(g, (-0.20, 0.35, 2.2), (-0.10, 0.39, 1.9), 0.03, 0.006)
            box(g, (0.115, 0.31, 1.42), (0.02, 0.12, 0.16), bev=0.004)
            lever(g, (0.13, 0.30, 1.42), (0.17, 0.52, 1.36), 0.012, knob=0.022, col=None, cls=PAINT)
            for s in (-1, 1):
                cable(g, (0.06, 0.41, s * 1.50), (0.06, 0.41, s * 0.42), 0.03, 0.007)
        WEAR_SRC.append(((0.17, 0.52, 1.36), 0.04))
        with g.lvl(2):
            tag1(g, (0.1005, 0.29, -0.85), (1, 0, 0), (0, 1, 0), 0.11, 0.06)
            stencil(g, (-0.1005, 0.29, 0.95), (-1, 0, 0), (0, 1, 0), 0.30, 0.07, rows=1)


# ================================================================ dönen kısım
FRAME = fillet([(-0.62, 0.555), (0.53, 0.555), (0.50, 0.66), (0.45, 0.79), (0.30, 0.85), (0.08, 0.98), (-0.04, 1.12), (-0.08, 1.215),
                (-0.15, 1.255), (-0.22, 1.215), (-0.27, 1.12), (-0.36, 1.00), (-0.50, 0.86), (-0.62, 0.72)],
               [0, 0, 0.04, 0.05, 0.08, 0.08, 0.04, 0.06, 0.07, 0.06, 0.04, 0.08, 0.08, 0.02])
FRAME_HOLE = fillet([(-0.46, 0.73), (0.26, 0.71), (0.12, 0.81), (-0.06, 0.93), (-0.28, 0.93)], [0.05, 0.06, 0.08, 0.08, 0.08])
PIN_A = -65.0            # yükseliş pinyonunun muyluya göre dünya açısı (0 ileri, -90 aşağı)
PIN = (0.0, TY + 0.58 * math.sin(math.radians(PIN_A)), TZ + 0.58 * math.cos(math.radians(PIN_A)))
ARC_A0, ARC_A1 = PIN_A + 6 + 5, PIN_A - 90 - 5      # yayın yerel açı aralığı: -54° … -160°
ARC_R = 0.503            # yayın hatve yarıçapı
EQ_A = (0.75, 0.40)      # denge silindirlerinin ön mili (y, z)
EQ_B = (-0.21, -0.02)    # beşikteki çapraz çubuk (yerel y, z)


def side_frame(g, sx):
    """Yan çerçeve (TM 22a): levha, büyük oyuk, dış yüzde kenar takviyesi, muylu yatağı ve kapağı, ön köşede denge mili yatağı."""
    x0, x1 = sorted((sx * 0.200, sx * 0.215))
    plate(g, [(z, y) for (z, y) in FRAME], [[(z, y) for (z, y) in FRAME_HOLE][::-1]], x0, x1, 'zy')
    xo = sx * 0.215
    pts = FRAME[1:] + [FRAME[0]]
    with g.lvl(1):
        for i in range(len(pts) - 1):
            (za, ya), (zb, yb) = pts[i], pts[i + 1]
            L = SQ((zb - za) ** 2 + (yb - ya) ** 2)
            if L < 1e-4:
                continue
            nz, ny = (yb - ya) / L, -(zb - za) / L
            cz, cy = (za + zb) / 2 - nz * 0.0, (ya + yb) / 2
            if (cz - (-0.05)) * nz + (cy - 0.85) * ny > 0:
                nz, ny = -nz, -ny
            q = [(za, ya), (zb, yb), (zb + nz * 0.04, yb + ny * 0.04), (za + nz * 0.04, ya + ny * 0.04)]
            xa, xb = sorted((xo, xo + sx * 0.010))
            hexa(g, [(xa, y_, z_) for (z_, y_) in q] + [(xb, y_, z_) for (z_, y_) in q])
    # muylu yatağı: göbek, kapak, cıvatalar
    cyl(g, (sx * 0.226, TY, TZ), 0.10, 0.052, 'x', n=28, bev=0.008)
    lathe(g, (sx * 0.255, TY, TZ), (sx, 0, 0), [(0.0, -0.004), (0.07, -0.004), (0.07, 0.01), (0.055, 0.022), (0.0, 0.024)], n=24)
    with g.lvl(1):
        torus(g, (sx * 0.226, TY, TZ), (1, 0, 0), 0.104, 0.012, n=28, m=6, a0=0.15, a1=math.pi - 0.15)
    for dz in (-0.12, 0.12):
        boxr(g, *sorted((sx * 0.20, sx * 0.25)), TY - 0.03, TY + 0.025, TZ + dz - 0.03, TZ + dz + 0.03, bev=0.006)
    with g.lvl(2):
        for dz in (-0.12, 0.12):
            nut(g, (sx * 0.225, TY + 0.025, TZ + dz), (0, 1, 0), 0.022)
        nut_ring(g, (sx * 0.279, TY, TZ), (sx, 0, 0), 0.052, 6, 0.014, a0=0.5)
        lube(g, (sx * 0.226, TY + 0.10, TZ + 0.02), (0, 1, 0))
        rv_line(g, (xo, 0.585, -0.58), (xo, 0.585, 0.48), 9, (sx, 0, 0), 0.006)
    g.oil.append(((sx * 0.21, TY, TZ), 0.13))
    # ön köşede denge mili yatağı
    cyl(g, (sx * 0.23, EQ_A[0], EQ_A[1]), 0.05, 0.05, 'x', n=20, bev=0.006)
    with g.lvl(2):
        lube(g, (sx * 0.255, EQ_A[0] + 0.05, EQ_A[1]), (0, 1, 0))


OG_X, OG_Z0, OG_Z1 = 0.40, -0.02, 0.28     # yağ dişlisi gövdesi: çerçevenin dışında, ayaklıkların önünde
GB = (0.36, 1.00)                         # el krankı dişli kutusu (x, y): muylunun arkasında, altında


def oil_gear(g, sx):
    """M5 yağ dişlisi (hidrolik hız dişlisi; TM şekil 2, 47, 96): nişancının ayaklarının önünde; altta gövde (soğutma kanatları,
    yan kapak), üstünde boylamasına 0,6 hp motor, önde motor milinden dişli girişine inen zincir korumalığı, onun önünde iki
    paralel silindir (A ve B uçları) ve eyerleri, yağ boruları, künye."""
    xc, z0, z1 = sx * OG_X, OG_Z0, OG_Z1
    zc = (z0 + z1) / 2
    boxr(g, xc - 0.14, xc + 0.14, 0.592, 0.606, z0 - 0.04, z1 + 0.15, bev=0.004)
    boxr(g, xc - 0.09, xc + 0.09, 0.606, 0.80, z0, z1, bev=0.02)
    with g.lvl(1):
        for k in range(5):
            zz = z0 + 0.05 + k * 0.05
            boxr(g, xc - 0.094, xc + 0.094, 0.64, 0.78, zz - 0.007, zz + 0.007, bev=0.003)
        boxr(g, *sorted((xc + sx * 0.09, xc + sx * 0.105)), 0.63, 0.77, zc - 0.10, zc + 0.10, bev=0.006)
        cyl(g, (xc - sx * 0.05, 0.815, z0 + 0.05), 0.02, 0.03, 'y', D, STEEL, n=10)
    # motor: gövde, uç kapakları, soğutma halkaları, uç kutusu
    my, mz0, mz1 = 0.865, z0 - 0.03, z1 - 0.06
    cylp(g, (xc, 0.80, zc), (xc, 0.825, zc), 0.05, n=14)
    lathe(g, (xc, my, 0), 'z', [(0.0, mz0), (0.05, mz0), (0.062, mz0 + 0.02), (0.066, mz0 + 0.03), (0.066, mz1 - 0.03), (0.062, mz1 - 0.02),
                                (0.05, mz1), (0.02, mz1 + 0.012), (0.0, mz1 + 0.012)], n=20)
    cylp(g, (xc, my, mz1), (xc, my, z1 + 0.01), 0.018, D, STEEL, n=10)
    with g.lvl(1):
        for k in range(4):
            torus(g, (xc, my, mz0 + 0.06 + k * 0.035), 'z', 0.066, 0.006, n=20, m=5)
        boxr(g, *sorted((xc + sx * 0.06, xc + sx * 0.105)), my - 0.03, my + 0.03, zc - 0.05, zc + 0.02, bev=0.006)
        cable(g, (xc + sx * 0.10, my, zc - 0.02), (sx * 0.56, 0.62, -0.10), 0.05, 0.009)
    # zincir korumalığı: dik, yuvarlak uçlu kutu
    boxr(g, xc - 0.032, xc + 0.032, 0.62, 0.93, z1, z1 + 0.045, bev=0.02)
    # iki paralel silindir ve eyerleri
    cz0, cz1 = z1 + 0.045, z1 + 0.46
    for dx in (-0.048, 0.048):
        cx = xc + dx
        lathe(g, (cx, 0.80, 0), 'z', [(0.0, cz0), (0.042, cz0), (0.046, cz0 + 0.012), (0.046, cz1 - 0.03), (0.04, cz1 - 0.012),
                                      (0.024, cz1), (0.0, cz1 + 0.004)], n=18)
        with g.lvl(1):
            torus(g, (cx, 0.80, cz0 + 0.03), 'z', 0.047, 0.005, n=18, m=5)
    for zz in (cz0 + 0.08, cz1 - 0.08):
        boxr(g, xc - 0.10, xc + 0.10, 0.60, 0.77, zz - 0.025, zz + 0.025, bev=0.008)
    with g.lvl(1):
        for (a, b) in (((xc + sx * 0.03, 0.72, z1), (xc + sx * 0.048, 0.76, cz0 + 0.14)),
                       ((xc - sx * 0.03, 0.70, z1), (xc - sx * 0.048, 0.76, cz0 + 0.20))):
            tube(g, [a, (a[0], a[1], a[2] + 0.06), (b[0], b[1] - 0.04, b[2] - 0.02), b], 0.011, BRIGHT_C, BRIGHT, n=8)
    with g.lvl(2):
        tag1(g, (xc + sx * 0.0905, 0.70, zc + 0.11), (sx, 0, 0), (0, 1, 0), 0.07, 0.045)
        for (dx, dz) in ((-0.125, z0 - 0.02), (0.125, z0 - 0.02), (-0.125, z1 + 0.13), (0.125, z1 + 0.13)):
            nut(g, (xc + dx, 0.606, dz), (0, 1, 0), 0.016)


def double_crank(g, c, sx, ang, R=0.17):
    """Çift el krankı (TM şekil 96): mil geriye (-z) bakar, iki kol 180° karşılıklı, tutamaklar nişancıya."""
    x, y, z = c
    cylp(g, (x, y, z), (x, y, z - 0.07), 0.018, D, STEEL, n=10)
    for k in (0, 1):
        a = ang + k * math.pi
        hx, hy = x + R * math.cos(a), y + R * math.sin(a)
        s_, c_ = math.sin(a), math.cos(a)
        hexa(g, [(x - 0.016 * s_, y + 0.016 * c_, z - 0.060), (x + 0.016 * s_, y - 0.016 * c_, z - 0.060),
                 (hx + 0.011 * s_, hy - 0.011 * c_, z - 0.060), (hx - 0.011 * s_, hy + 0.011 * c_, z - 0.060),
                 (x - 0.016 * s_, y + 0.016 * c_, z - 0.080), (x + 0.016 * s_, y - 0.016 * c_, z - 0.080),
                 (hx + 0.011 * s_, hy - 0.011 * c_, z - 0.080), (hx - 0.011 * s_, hy + 0.011 * c_, z - 0.080)], D, STEEL)
        cyl(g, (hx, hy, z - 0.07), 0.016, 0.022, 'z', D, STEEL, n=10)
        cylp(g, (hx, hy, z - 0.081), (hx, hy, z - 0.19), 0.017, BLACK_C, BLACK, n=10, r2=0.015)
        WEAR_SRC.append(((hx, hy, z - 0.13), 0.03))
    cyl(g, (x, y, z - 0.07), 0.03, 0.034, 'z', D, STEEL, n=12)
    hexnut(g, (x, y, z - 0.087), (0, 0, -1), 0.022, col=STEEL_C, cls=STEEL, lvl=1)


def gearbox(g, sx):
    """Yükseliş (sol, sx=+1) ya da dönüş (sağ) el krankının dişli kutusu (TM şekil 96): çerçevenin dışına cıvatalı kol, boylamasına
    silindir gövde (önde altıgen tapa, arkada yatak bileziği), arkasında çift krank."""
    xc, yc = sx * GB[0], GB[1]
    boxr(g, *sorted((sx * 0.222, sx * 0.315)), 0.95, 1.05, -0.20, -0.10, bev=0.01)
    cylp(g, (xc, yc, -0.30), (xc, yc, -0.07), 0.05, n=20)
    cyl(g, (xc, yc, -0.285), 0.058, 0.024, 'z', n=20, bev=0.004)
    cyl(g, (xc, yc - 0.05, -0.20), 0.03, 0.03, 'y', n=12)
    with g.lvl(1):
        hexnut(g, (xc, yc, -0.07), (0, 0, 1), 0.028, col=None, cls=PAINT, lvl=1)
    with g.lvl(2):
        nut_ring(g, (xc, yc, -0.297), (0, 0, -1), 0.046, 4, 0.01, a0=0.785)
        lube(g, (xc, yc + 0.05, -0.16), (0, 1, 0))
        for zz in (-0.18, -0.12):
            nut(g, (sx * 0.26, 1.05, zz), (0, 1, 0), 0.014)
    double_crank(g, (xc, yc, -0.31), sx, 1.2 if sx > 0 else math.pi - 1.2)


def yaw(g):
    with g.part('yaw'):
        # döküm çerçeve tabanı: yatak üstünde yuvarlak gövde ve çerçeveleri taşıyan uzantı
        lathe(g, (0, 0, 0), 'y', [(0.0, 0.50), (0.42, 0.50), (0.43, 0.51), (0.43, 0.545), (0.41, 0.56), (0.0, 0.56)], n=40)
        boxr(g, -0.235, 0.235, 0.50, 0.56, -0.64, 0.55, bev=0.012)
        with g.lvl(1):
            for sx in (-1, 1):
                boxr(g, *sorted((sx * 0.24, sx * 0.29)), 0.505, 0.555, -0.42, -0.08, bev=0.008)
        with g.lvl(2):
            nut_ring(g, (0, 0.56, 0), (0, 1, 0), 0.385, 16, 0.018, a0=0.2)
        for sx in (-1, 1):
            side_frame(g, sx)
        # denge silindirlerinin ön mili (çerçevelerin ön köşesi)
        cylp(g, (-0.255, EQ_A[0], EQ_A[1]), (0.255, EQ_A[0], EQ_A[1]), 0.024, BRIGHT_C, BRIGHT, n=12)
        # yükseliş pinyonunun çapraz borusu (TM 22a, 24a): çerçeveler arasında, muylunun önünde altta; içinde pinyon, üstünde yayın
        # girdiği yarık yanakları; sol uçta çerçevenin dışında sonsuz vida dişli kutusu (TM şekil 47), sağ uçta kapak
        px, py, pz = PIN
        cylp(g, (-0.215, py, pz), (0.215, py, pz), 0.065, n=24)
        gear_ring(g, (0.0, py, pz), 'x', 0.057, 0.024, 12, 0.012, inner=0.02)
        nT = Vector((0.0, TY - py, TZ - pz)).normalized()
        tT = Vector((0.0, -nT.z, nT.y))
        for sx in (-1, 1):
            obox(g, Vector((sx * 0.027, py, pz)) + nT * 0.0625, (0.005, 0, 0), tuple(tT * 0.055), tuple(nT * 0.0325))
        g.oil.append(((0.0, py + 0.07, pz - 0.02), 0.07))
        cyl(g, (0.25, py, pz), 0.085, 0.05, 'x', n=28, bev=0.008)
        lathe(g, (0.275, py, pz), (1, 0, 0), [(0.0, -0.002), (0.074, -0.002), (0.074, 0.007), (0.064, 0.014), (0.0, 0.016)], n=28)
        tube(g, [(0.255, py - 0.05, pz + 0.06), (0.265, py - 0.06, pz + 0.10), (0.27, py - 0.045, pz + 0.135)], 0.022, None, PAINT, n=12)
        cyl(g, (-0.228, py, pz), 0.07, 0.026, 'x', n=20, bev=0.005)
        with g.lvl(2):
            nut_ring(g, (0.276, py, pz), (1, 0, 0), 0.064, 8, 0.011)
            hexnut(g, (0.291, py, pz), (1, 0, 0), 0.022, col=None, cls=PAINT, lvl=2)
            lube(g, (0.25, py + 0.085, pz), (0, 1, 0))
            nut_ring(g, (-0.241, py, pz), (-1, 0, 0), 0.05, 6, 0.011)
        for sx in (-1, 1):
            gearbox(g, sx)
        # miller: sol krank kutusundan ve sol yağ dişlisinden sonsuz vida kutusuna; sağdakilerden dönüş pinyonu kutusuna
        with g.lvl(1):
            tube(g, [(0.36, 0.935, -0.20), (0.30, 0.84, -0.12), (0.255, 0.685, 0.05)], 0.018, D, STEEL, n=10)
            tube(g, [(0.315, 0.655, 0.15), (0.29, 0.645, 0.16), (0.27, 0.63, 0.16)], 0.016, D, STEEL, n=10)
            tube(g, [(-0.36, 0.935, -0.20), (-0.37, 0.80, -0.28), (-0.39, 0.66, -0.33)], 0.018, D, STEEL, n=10)
            tube(g, [(-0.33, 0.64, -0.03), (-0.335, 0.63, -0.18), (-0.36, 0.62, -0.29)], 0.016, D, STEEL, n=10)
        # dönüş pinyonu kutusu (sağ arkada, dönüş krankının altında; dişli çembere iner) ve çerçeve tabanına kolu
        boxr(g, -0.43, -0.35, 0.505, 0.66, -0.40, -0.28, bev=0.014)
        boxr(g, -0.35, -0.29, 0.52, 0.55, -0.38, -0.30, bev=0.006)
        gear_ring(g, (-0.39, 0.482, -0.34), 'y', 0.042, 0.028, 12, 0.012, inner=0.012)
        with g.lvl(2):
            nut_ring(g, (-0.39, 0.66, -0.34), (0, 1, 0), 0.03, 4, 0.012)
            lube(g, (-0.43, 0.60, -0.34), (-1, 0, 0))
        # platform çerçevesi: boru dikdörtgen, ara traversler, tabana bağlayan kollar, köşe dökümleri
        R = 0.032
        for sx in (-1, 1):
            cylp(g, (sx * 0.56, 0.58, -1.08), (sx * 0.56, 0.58, 0.90), R, n=12)
            for zz in (-0.04, 0.405):
                cylp(g, (sx * 0.235, 0.575, zz), (sx * 0.56, 0.58, zz), 0.028, n=10)
            for zz in (-1.08, 0.90):
                sphere(g, (sx * 0.56, 0.58, zz), 0.042, n=12, m=6)
        for zz in (-1.08, -0.76, -0.44, 0.62, 0.90):
            cylp(g, (-0.56, 0.58, zz), (0.56, 0.58, zz), R if zz in (-1.08, 0.90) else 0.026, n=12)
        # doldurma platformu: baklavalı sac, arka kenarda süpürgelik
        boxr(g, -0.545, 0.545, 0.612, 0.622, -1.07, -0.43, pat=P_TREAD)
        boxr(g, -0.545, 0.545, 0.612, 0.66, -1.085, -1.07)
        WEAR_SRC.append(((0.0, 0.622, -0.80), 0.42))
        # yağ dişlileri ve motorlar (nişancıların ayaklarının önünde)
        for sx in (-1, 1):
            oil_gear(g, sx)
        # oturaklar (platformun yanlarında, el kranklarının arkasında) ve ayaklıklar (yağ dişlilerinin arkasında)
        for sx in (-1, 1):
            seat(g, (sx * 0.46, 0.80, -0.72), w=0.34, d=0.30, post=0.18)
            cylp(g, (sx * 0.46, 0.69, -0.72), (sx * 0.56, 0.585, -0.72), 0.018, n=8)
            WEAR_SRC.append(((sx * 0.46, 0.82, -0.60), 0.09))
            boxr(g, *sorted((sx * 0.40, sx * 0.56)), 0.632, 0.644, -0.27, -0.14, pat=P_TREAD)
            cylp(g, (sx * 0.56, 0.58, -0.205), (sx * 0.47, 0.632, -0.205), 0.018, n=8)
            WEAR_SRC.append(((sx * 0.48, 0.644, -0.20), 0.08))
        # ateş pedalları (solda): ön pedal iç ayaklığın üstünde, arka pedal oturağın arkasında; bağlantı çubuğu sol çerçeveden muyluya
        with g.lvl(1):
            cylp(g, (0.30, 0.60, -0.30), (0.54, 0.60, -0.30), 0.014, D, STEEL, n=8)
            lever(g, (0.44, 0.60, -0.30), (0.44, 0.672, -0.22), 0.012, col=D)
            boxr(g, 0.41, 0.47, 0.672, 0.682, -0.25, -0.18, D, STEEL, pat=P_TREAD)
            lever(g, (0.40, 0.632, -0.98), (0.40, 0.665, -0.92), 0.012, col=D)
            boxr(g, 0.36, 0.44, 0.665, 0.675, -0.96, -0.88, D, STEEL, pat=P_TREAD)
            tube(g, [(0.40, 0.606, -0.30), (0.40, 0.632, -0.45), (0.40, 0.632, -0.97)], 0.008, D, STEEL, n=6)
            tube(g, [(0.30, 0.60, -0.30), (0.234, 0.64, -0.20), (0.232, 0.98, -0.04), (0.24, 1.07, -0.09)], 0.008, D, STEEL, n=6)
            box(g, (0.232, 1.05, -0.07), (0.03, 0.05, 0.03), D, STEEL, bev=0.004)
        WEAR_SRC.append(((0.44, 0.682, -0.21), 0.05))
        WEAR_SRC.append(((0.40, 0.675, -0.92), 0.05))
        # kovan oluğu (S biçimli, kapalı): ağzı kovanın arkasının altında, platforma iner; destek direği ve döndürme kolu
        chute = [(0.0, 0.875, -0.705), (0.0, 0.835, -0.725), (0.0, 0.79, -0.76), (0.0, 0.745, -0.81), (0.0, 0.70, -0.865), (0.0, 0.665, -0.905),
                 (0.0, 0.64, -0.925), (0.0, 0.615, -0.935)]
        sweep(g, chute, [(-0.034, -0.056), (0.034, -0.056), (0.034, 0.056), (-0.034, 0.056)], up=(1, 0, 0))
        with g.lvl(1):
            open_box(g, -0.07, 0.07, 0.86, 0.905, -0.75, -0.665, 0.006)
            boxr(g, -0.07, 0.07, 0.612, 0.632, -0.98, -0.89, bev=0.004)
        cylp(g, (0.0, 0.62, -1.02), (0.0, 0.99, -1.02), 0.026, n=12)
        boxr(g, -0.04, 0.04, 0.635, 0.665, -1.02, -0.92, bev=0.006)
        cylp(g, (-0.17, 1.00, -1.02), (0.17, 1.00, -1.02), 0.016, n=10)
        for sx in (-1, 1):
            cylp(g, (sx * 0.10, 1.00, -1.02), (sx * 0.20, 1.00, -1.02), 0.02, BLACK_C, RUBBER, n=10)
            WEAR_SRC.append(((sx * 0.15, 1.00, -1.02), 0.05))
        with g.lvl(1):
            notch = [(-1.02 + 0.13 * math.cos(a), 0.86 + 0.13 * math.sin(a)) for a in np.linspace(math.radians(50), math.radians(130), 9)]
            outline = [(-1.02, 0.86)]
            for i, (zz, yy) in enumerate(notch):
                rr = 1.0 if i % 2 == 0 else 0.86
                outline.append((-1.02 + (zz + 1.02) * rr, 0.86 + (yy - 0.86) * rr))
            prism(g, outline, -0.075, -0.063, 'zy')
            lever(g, (-0.05, 0.86, -1.02), (-0.05, 0.98, -1.04), 0.008, col=D)
        # yön göstergesi (sağda, dönüş nişancısının önünde): platform borusundan yükselen ayak ve kara kadran kutusu
        cylp(g, (-0.56, 0.61, -0.02), (-0.56, 0.95, -0.02), 0.02, n=10)
        dial_box(g, (-0.56, 1.0, -0.02), (0, 0, -1), (0, 1, 0), 0.15, 0.11, 0.07, n=2, r=0.03, col=BLACK_C, cls=BLACK,
                 needles=[0.8, 2.4])
        # iki su terazisi (çerçeve tabanında; TM şekil 89)
        for (c, ax) in (((0.265, 0.555, -0.30), 'z'), ((0.12, 0.56, 0.47), 'x')):
            box(g, (c[0], c[1] + 0.012, c[2]), (0.03 if ax == 'z' else 0.11, 0.024, 0.11 if ax == 'z' else 0.03), BRASS_C, BRASS, bev=0.004)
            cyl(g, (c[0], c[1] + 0.026, c[2]), 0.008, 0.08, ax, GLASS_C, GLASS, n=10)
        # yükseliş sınır anahtarı (sağ muylu çerçevesinin dışında)
        boxr(g, -0.29, -0.215, 0.94, 1.03, -0.04, 0.06, BLACK_C, BLACK, bev=0.008)
        with g.lvl(1):
            lever(g, (-0.25, 1.03, 0.01), (-0.25, 1.08, -0.04), 0.006, col=STEEL_C)
            cylp(g, (-0.26, 1.08, -0.04), (-0.24, 1.08, -0.04), 0.012, STEEL_C, STEEL, n=10)
            cable(g, (-0.29, 0.96, 0.03), (-0.27, 0.62, 0.32), 0.04, 0.008)
        with g.lvl(2):
            tag1(g, (0.2151, 0.64, 0.33), (1, 0, 0), (0, 1, 0), 0.10, 0.06)
            stencil(g, (-0.2151, 0.64, -0.40), (-1, 0, 0), (0, 1, 0), 0.22, 0.05, rows=1)


# ================================================================ beşik (muylu ekseninde, yerel)
def obox(g, c, u, v, w, col=None, cls=PAINT, lvl=None):
    """Yönlü kutu: c merkez, u, v, w yarı kenar vektörleri."""
    c, u, v, w = Vector(c), Vector(u), Vector(v), Vector(w)
    pts = [c - u - v - w, c + u - v - w, c + u + v - w, c - u + v - w, c - u - v + w, c + u - v + w, c + u + v + w, c - u + v + w]
    hexa(g, [tuple(p) for p in pts], col, cls, lvl=lvl)


def arc_pts(r, s, e, k):
    return [(r * math.cos(s + (e - s) * i / k), r * math.sin(s + (e - s) * i / k)) for i in range(k + 1)]


def sector_arc(g):
    """Dişli yükseliş yayı (TM 24a, şekil 1, 47, 49): kovanın altına cıvatalı, beşiğin orta düzleminde; dişli kalın jant ve
    hafifletme delikli gövde (denge kolunun göbeği gövdede). Pinyon çerçeveler arasındaki çapraz borunun içinde, muylunun önünde
    altta (dünya -65°): yay -6…90° boyunca iki uçta 5° payla kavrar, arka ucu kovan saptırıcısının altında kalır."""
    a0, a1 = math.radians(ARC_A0), math.radians(ARC_A1)
    rr, rj = ARC_R, 0.445
    n = 30
    # jant: dişlerin dibindeki kalın çember
    plate(g, arc_pts(rr, a0, a1, n) + arc_pts(rj, a1, a0, n), [], -0.018, 0.018, 'zy')
    # gövde: kovanın altından janta iner; üst kenarı kovanın içinde, dış kenarı jantın içinde (ortak yüz yok)
    top = -0.135
    web = arc_pts(0.47, a0, a1, n) + [(-0.40, top), (0.18, top)]
    holes = [circle(0.31 * math.cos(math.radians(a)), 0.31 * math.sin(math.radians(a)), 0.048, 14)[::-1] for a in (-76, -106, -138)]
    plate(g, web, holes, -0.012, 0.012, 'zy')
    with g.lvl(1):
        nt = 51
        for k in range(nt):
            a = a0 + (a1 - a0) * (k + 0.5) / nt
            ca, sa = math.cos(a), math.sin(a)
            tz, ty = -sa, ca
            pts = []
            for xx in (-0.018, 0.018):
                for (r_, w_) in ((rr - 0.002, -0.0068), (rr - 0.002, 0.0068), (rr + 0.021, 0.0036), (rr + 0.021, -0.0036)):
                    pts.append((xx, r_ * sa + w_ * ty, r_ * ca + w_ * tz))
            hexa(g, pts, D, STEEL)
        # kovanın altındaki bağlantı flanşı ve cıvataları
        boxr(g, -0.034, 0.034, -0.152, -0.13, -0.40, 0.18, bev=0.004)
    with g.lvl(2):
        for zz in (-0.34, -0.19, -0.04, 0.12):
            for sx in (-1, 1):
                nut(g, (sx * 0.034, -0.141, zz), (sx, 0, 0), 0.011, col=STEEL_C, cls=STEEL)
    g.oil.append((W((0.0, -0.45, 0.21)), 0.12))


def wing_nut(g, c, lvl=2):
    """Kelebek somun (üstten sıkılır): gövde ve iki kulak."""
    x, y, z = c
    with g.lvl(lvl):
        cyl(g, (x, y + 0.006, z), 0.007, 0.012, 'y', STEEL_C, STEEL, n=8)
        for s in (-1, 1):
            hexa(g, [(x + s * 0.005, y + 0.004, z - 0.002), (x + s * 0.016, y + 0.008, z - 0.002), (x + s * 0.016, y + 0.02, z - 0.002),
                     (x + s * 0.005, y + 0.014, z - 0.002), (x + s * 0.005, y + 0.004, z + 0.002), (x + s * 0.016, y + 0.008, z + 0.002),
                     (x + s * 0.016, y + 0.02, z + 0.002), (x + s * 0.005, y + 0.014, z + 0.002)], STEEL_C, STEEL)


def sights(g):
    """M3 nişangâh düzeni (TM 91b, şekil 161): kovanın önüne iki kelepçeli destekle (ikişer cıvata) bağlı, namluya dik destek
    borusu; uçlarında boyuna nişangâh kolları (desteğin 0,36 m önüne, 0,16 m arkasına uzanır). Solda (+x) yükseliş kolu: önde
    kadranlı (12 kollu, ortada küçük halka) "tekerlek" arpacığı yan ayar kızağında (iki kelebek somun), arkada artı telli gez ve
    kamlı yükseliş ayar kolu. Sağda yön kolu: önde yatık sekizgen, üç dikey telli "kapı" arpacığı kızağında, arkada halka gez,
    destek köşesinde topuz."""
    ty, tz = 0.255, 0.36
    zf, zr = 0.72, 0.22
    for sx in (-1, 1):
        boxr(g, *sorted((sx * 0.062, sx * 0.118)), 0.20, 0.226, tz - 0.042, tz + 0.042, D, STEEL, bev=0.005)
        boxr(g, *sorted((sx * 0.080, sx * 0.100)), 0.226, ty, tz - 0.026, tz + 0.026, D, STEEL, bev=0.004)
        torus(g, (sx * 0.09, ty, tz), 'x', 0.026, 0.009, D, STEEL, n=16, m=6)
        with g.lvl(2):
            for dz in (-0.03, 0.03):
                nut(g, (sx * 0.09, 0.226, tz + dz), (0, 1, 0), 0.011, col=STEEL_C, cls=STEEL)
    cylp(g, (-0.444, ty, tz), (0.444, ty, tz), 0.017, BLACK_C, BLACK, n=12)
    for sx in (-1, 1):
        xc = sx * 0.43
        boxr(g, xc - 0.014, xc + 0.014, ty - 0.011, ty + 0.011, zr - 0.02, zf + 0.02, BLACK_C, BLACK, bev=0.003)
        boxr(g, xc - 0.022, xc + 0.022, ty - 0.022, ty + 0.022, tz - 0.03, tz + 0.03, BLACK_C, BLACK, bev=0.005)
        # arpacık kızağı: enine kırlangıç kuyruğu, iki kelebek somun
        boxr(g, xc - 0.055, xc + 0.055, ty + 0.011, ty + 0.023, zf - 0.02, zf + 0.02, BLACK_C, BLACK, bev=0.003)
        with g.lvl(1):
            boxr(g, xc - 0.018, xc + 0.018, ty + 0.023, ty + 0.033, zf - 0.016, zf + 0.016, BLACK_C, BLACK, bev=0.002)
        for dx in (-0.038, 0.038):
            wing_nut(g, (xc + dx, ty + 0.023, zf))
    # solda yükseliş arpacığı: tekerlek
    xe = 0.43
    R = 0.075
    ring_sight(g, (xe, ty + 0.033 + 0.018 + R, zf), R, rings=1, spokes=12, post=0.018)
    with g.lvl(1):
        torus(g, (xe, ty + 0.051 + R, zf), 'z', 0.013, 0.0022, BLACK_C, BLACK, n=14, m=4)
    # sağda yön arpacığı: kapı (yatık sekizgen çerçeve, üç dikey tel)
    gx, gy, gz = -0.43, ty + 0.033 + 0.016 + 0.05, zf
    octo = [(0.0725, -0.025), (0.0725, 0.025), (0.0475, 0.05), (-0.0475, 0.05), (-0.0725, 0.025), (-0.0725, -0.025),
            (-0.0475, -0.05), (0.0475, -0.05)]
    for k in range(8):
        (ax, ay), (bx, by) = octo[k], octo[(k + 1) % 8]
        cylp(g, (gx + ax, gy + ay, gz), (gx + bx, gy + by, gz), 0.0045, BLACK_C, BLACK, n=6)
        sphere(g, (gx + ax, gy + ay, gz), 0.0052, BLACK_C, BLACK, n=6, m=3)
    with g.lvl(1):
        for xo in (-0.032, 0.0, 0.032):
            cylp(g, (gx + xo, gy - 0.05, gz), (gx + xo, gy + 0.05, gz), 0.0018, BLACK_C, BLACK, n=4)
    cylp(g, (gx, ty + 0.033, gz), (gx, gy - 0.05, gz), 0.006, BLACK_C, BLACK, n=6)
    # solda yükseliş gezi: ayak, artı telli delikli disk, kam ve ayar kolu
    boxr(g, xe - 0.018, xe + 0.018, ty + 0.011, ty + 0.06, zr - 0.015, zr + 0.015, BLACK_C, BLACK, bev=0.004)
    torus(g, (xe, ty + 0.082, zr), 'z', 0.017, 0.005, BLACK_C, BLACK, n=14, m=5)
    with g.lvl(1):
        for (dx, dy) in ((1, 0), (0, 1)):
            cylp(g, (xe - dx * 0.016, ty + 0.082 - dy * 0.016, zr), (xe + dx * 0.016, ty + 0.082 + dy * 0.016, zr), 0.0012, BLACK_C, BLACK, n=4)
        cyl(g, (xe + 0.024, ty + 0.03, zr), 0.024, 0.012, 'x', BLACK_C, BLACK, n=14)
        lever(g, (xe + 0.032, ty + 0.03, zr), (xe + 0.05, ty + 0.10, zr - 0.06), 0.006, knob=0.013, col=BLACK_C, cls=BLACK)
    cylp(g, (xe, ty + 0.06, zr), (xe, ty + 0.065, zr), 0.008, BLACK_C, BLACK, n=8)
    # sağda yön gezi: ayaklı halka; destek köşesinde topuz
    cylp(g, (-0.43, ty + 0.011, zr), (-0.43, ty + 0.065, zr), 0.006, BLACK_C, BLACK, n=6)
    torus(g, (-0.43, ty + 0.082, zr), 'z', 0.017, 0.005, BLACK_C, BLACK, n=14, m=5)
    cyl(g, (-0.43 + 0.03, ty, tz - 0.035), 0.016, 0.014, 'x', BLACK_C, BLACK, n=12, pat=P_KNURL)
    WEAR_SRC.append((W((xe + 0.05, ty + 0.10, zr - 0.06)), 0.02))


def loader(g):
    """Otomatik doldurucu (TM şekil 47; ref 07): iki uzun U kılavuz, üst ağız kanatları, 4'lü tarak (hafif alaşım tarak, çelik
    şerit) ve altında üç fişek; boş tarak solda arkadan atılır (eğik oluk)."""
    for sx in (-1, 1):
        xa, xb = sorted((sx * 0.050, sx * 0.062))
        plate(g, [(-0.21, 0.20), (0.15, 0.20), (0.08, 0.62), (-0.19, 0.645)], [], xa, xb, 'zy')
        xc, xd = sorted((sx * 0.036, sx * 0.050))
        prism(g, [(0.15, 0.20), (0.132, 0.20), (0.064, 0.62), (0.08, 0.62)], xc, xd, 'zy')
        prism(g, [(-0.21, 0.20), (-0.192, 0.20), (-0.172, 0.645), (-0.19, 0.645)], xc, xd, 'zy')
        with g.lvl(1):
            hexa(g, [(sx * 0.050, 0.61, -0.18), (sx * 0.050, 0.61, 0.07), (sx * 0.062, 0.61, 0.07), (sx * 0.062, 0.61, -0.18),
                     (sx * 0.078, 0.665, -0.19), (sx * 0.078, 0.665, 0.07), (sx * 0.09, 0.665, 0.07), (sx * 0.09, 0.665, -0.19)])
        with g.lvl(2):
            Bx.rv_line(g, (sx * 0.062, 0.24, -0.15), (sx * 0.062, 0.24, 0.10), 4, (sx, 0, 0), 0.005)
        WEAR_SRC.append((W((sx * 0.07, 0.64, -0.06)), 0.07))
    clip4(g, 0.0, 0.40, -0.19, pitch_y=0.066, lvl=1, proj=PROJ_C, n=10)
    for yy in (0.228, 0.284, 0.340):
        round40(g, (0.0, yy, -0.19), (0, 0, 1), lvl=1, proj=PROJ_C, fuze=FUZE_C, n=10)
    with g.lvl(1):
        prism(g, [(-0.22, 0.20), (-0.16, 0.20), (-0.20, 0.30), (-0.25, 0.28)], 0.062, 0.12, 'zy')


def casing(g):
    """Kovan ve üstündekiler: kutu gövde, solda yan kapak, el kurma kolu, mandal yuvaları, kama kilidi, emniyet kolu, yükseliş
    levhası, muylular ve ateş pimi; altta menteşeli arka kapak, kovan saptırıcı, geri tepme göstergesi."""
    # üst levha gövdeyle tek parça: ayrı ince levha uzak görünüşte çöküp gövdenin karanlık (örtülü) üst yüzünü gösteriyordu
    boxr(g, -0.15, 0.15, -0.14, 0.205, -0.40, 0.40, bev=0.014)
    # sol yan kapak ve menteşesi
    boxr(g, 0.15, 0.162, -0.08, 0.15, -0.30, 0.12, bev=0.005)
    hinge(g, (0.163, -0.088, -0.09), (0, 0, 1), 0.008, 0.36, knuckles=4, lvl=1)
    with g.lvl(2):
        for (yy, zz) in ((0.13, -0.28), (0.13, 0.10), (-0.06, 0.10), (0.13, -0.09)):
            nut(g, (0.162, yy, zz), (1, 0, 0), 0.014)
        for zz in (-0.30, 0.0, 0.30):
            nut_line(g, (-0.156, 0.205, zz), (0.156, 0.205, zz), 4, (0, 1, 0), 0.013)
    # el kurma kolu (sol): önde mil, arkada tutamak; ön ve arka mandal yuvaları
    cyl(g, (0.172, 0.03, 0.28), 0.028, 0.02, 'x', D, STEEL, n=14)
    hexa(g, [(0.168, 0.016, 0.28), (0.168, 0.044, 0.28), (0.182, 0.044, 0.28), (0.182, 0.016, 0.28),
             (0.168, 0.05, -0.33), (0.168, 0.072, -0.33), (0.182, 0.072, -0.33), (0.182, 0.05, -0.33)], D, STEEL)
    cylp(g, (0.172, 0.061, -0.33), (0.195, 0.061, -0.33), 0.016, BLACK_C, BLACK, n=10)
    WEAR_SRC.append((W((0.19, 0.061, -0.33)), 0.035))
    for zz in (0.31, -0.29):
        with g.lvl(1):
            boxr(g, 0.15, 0.19, 0.06, 0.09, zz - 0.02, zz + 0.02, D, STEEL, bev=0.004)
    # kama kilit pimi ve yuvası, dış emniyet kolu
    with g.lvl(1):
        boxr(g, 0.15, 0.175, -0.10, -0.04, 0.17, 0.25, bev=0.005)
        cylp(g, (0.175, -0.07, 0.21), (0.192, -0.07, 0.21), 0.012, BRIGHT_C, BRIGHT, n=10)
        lever(g, (0.165, 0.12, 0.17), (0.185, 0.16, 0.23), 0.007, knob=0.012, col=D)
    # muylular, yükseliş levhası (sol), ateş pimi (sol muylunun ucunda)
    for sx in (-1, 1):
        cylp(g, (sx * 0.15, 0.0, 0.0), (sx * 0.262, 0.0, 0.0), 0.06, D, STEEL, n=20)
    lathe(g, (0.150, 0.0, 0.0), (1, 0, 0), [(0.0, 0.0), (0.105, 0.0), (0.105, 0.006), (0.098, 0.009), (0.062, 0.009), (0.062, 0.0)], STEEL_C, STEEL, n=32)
    with g.lvl(2):
        for k in range(19):
            a = math.radians(-100 + k * 10)
            box(g, (0.1595, 0.093 * math.sin(a), 0.093 * math.cos(a)), (0.002, 0.012 if k % 3 else 0.02, 0.0025), DIAL_C, DIAL, M=Rx(-a))
    cylp(g, (0.262, 0.0, 0.0), (0.285, 0.0, 0.0), 0.018, BRIGHT_C, BRIGHT, n=10)
    # arka kapak: altta menteşe, üstte mandal, geri tepme göstergesi, kovan saptırıcı
    boxr(g, -0.145, 0.145, -0.13, 0.19, -0.425, -0.40, bev=0.006)
    for xx in (-0.09, 0.09):
        cyl(g, (xx, -0.13, -0.413), 0.013, 0.07, 'x', n=12)
    with g.lvl(1):
        boxr(g, -0.03, 0.03, 0.16, 0.20, -0.44, -0.425, D, STEEL, bev=0.004)
        boxr(g, 0.055, 0.095, 0.03, 0.13, -0.432, -0.425, DIAL_C, DIAL)
        box(g, (0.075, 0.085, -0.4345), (0.05, 0.004, 0.004), BLACK_C, BLACK)
    for sx in (-1, 1):
        prism(g, [(-0.425, 0.0), (-0.425, -0.11), (-0.462, -0.095), (-0.475, -0.04)], *sorted((sx * 0.085, sx * 0.095)), 'zy')
    prism(g, [(-0.425, -0.02), (-0.425, -0.035), (-0.468, -0.088), (-0.474, -0.07)], -0.085, 0.085, 'zy', D, STEEL)
    with g.lvl(2):
        lube(g, (-0.09, 0.20, 0.0), (0, 1, 0), W((-0.09, 0.205, 0.0)))
        lube(g, (0.09, 0.20, -0.30), (0, 1, 0), W((0.09, 0.205, -0.30)))
    g.oil.append((W((0.0, BY, 0.40)), 0.12))
    # boru ön uç (geri getirici yay kovanı) ve altında fren silindiri
    lathe(g, (0, BY, 0), 'z', [(0.0, 0.38), (0.105, 0.38), (0.105, 0.42), (0.093, 0.43), (0.093, 0.71), (0.099, 0.72), (0.099, 0.80),
                              (0.09, 0.82), (0.066, 0.83), (0.0, 0.83)], n=28)
    with g.lvl(1):
        for k in range(3):
            torus(g, (0, BY, 0.735 + k * 0.025), 'z', 0.099, 0.006, n=28, m=5)
    lathe(g, (0, BY - 0.158, 0), 'z', [(0.0, 0.36), (0.046, 0.36), (0.046, 0.85), (0.04, 0.87), (0.022, 0.885), (0.0, 0.885)], D, STEEL, n=20)
    boxr(g, -0.028, 0.028, BY - 0.12, BY - 0.085, 0.44, 0.80)
    with g.lvl(2):
        cyl(g, (0, BY - 0.158, 0.888), 0.012, 0.01, 'z', BRASS_C, BRASS, n=8)
        for zz in (0.47, 0.77):
            nut(g, (0.028, BY - 0.10, zz), (1, 0, 0), 0.014)
            nut(g, (-0.028, BY - 0.10, zz), (-1, 0, 0), 0.014)
    # denge kolu: yükseliş yayının gövdesindeki göbek ve çapraz çubuk (iki çekme silindirinin kolu buna bağlı)
    cyl(g, (0.0, EQ_B[0], EQ_B[1]), 0.034, 0.06, 'x', n=16, bev=0.005)
    cylp(g, (-0.115, EQ_B[0], EQ_B[1]), (0.115, EQ_B[0], EQ_B[1]), 0.019, BRIGHT_C, BRIGHT, n=12)
    with g.lvl(2):
        lube(g, (0.0, EQ_B[0] + 0.034, EQ_B[1]), (0, 1, 0), W((0.0, EQ_B[0] + 0.034, EQ_B[1])))


def pitch(g):
    with g.part('pitch'):
        casing(g)
        loader(g)
        sights(g)
        sector_arc(g)
        with g.lvl(2):
            tag1(g, (-0.1501, 0.10, 0.05), (-1, 0, 0), (0, 1, 0), 0.09, 0.05)
            stencil(g, (-0.1501, 0.0, 0.26), (-1, 0, 0), (0, 1, 0), 0.16, 0.05, rows=2)


def recoil(g):
    with g.part('recoil'):
        barrel(g, 0.0, BY, z0=0.10, z_mz=TIP[2], col=None, cls=PAINT)
        with g.lvl(1):
            cyl(g, (0, BY, 0.86), 0.061, 0.03, 'z', n=20)
        with g.lvl(2):
            box(g, (0.0, BY - 0.061, 0.90), (0.004, 0.002, 0.03), DIAL_C, DIAL)


def equilibrators(g):
    """İki çekme tipi denge silindiri (TM şekil 49): gövde çerçevelerin ön köşesindeki milde, kol beşiğin altındaki çapraz çubukta;
    gövde ucunda kubbeli kapak, kol çıkışında burç somunu ve kontra somun, gres nipeli."""
    for s in (-1, 1):
        A = Vector((s * 0.09, EQ_A[0], EQ_A[1]))
        B = Vector((s * 0.09, TY + EQ_B[0], TZ + EQ_B[1]))
        la, lb, info = strut(g, tuple(A), tuple(B), 0.05, 0.018, eye=0.032, bands=2, n=24)
        u = (B - A).normalized()
        nrm = (Vector((0, 1, 0)) - u * u.y).normalized()
        with g.part(la):
            with g.lvl(1):
                hexnut(g, tuple(A + u * 0.40), tuple(u), 0.05, col=None, cls=PAINT, lvl=1)
                hexnut(g, tuple(A + u * 0.43), tuple(u), 0.04, col=STEEL_C, cls=STEEL, lvl=1)
            with g.lvl(2):
                grease(g, tuple(A + u * 0.12 + nrm * 0.05), tuple(nrm))
                tag(g, tuple(A + u * 0.25 + nrm * 0.0505), tuple(nrm), tuple(u), 0.03, 0.06)
        RED.append(tuple(A + u * 0.12 + nrm * 0.05))
        g.oil.append((tuple(B - u * 0.05), 0.06))
        print(f'denge {s}: {info}')


def build(g):
    base(g)
    yaw(g)
    pitch(g)
    recoil(g)
    equilibrators(g)
    print('gizli yuz:', Bx.cull_hidden(g))


# ================================================================ boya
def paint(P):
    lin, fbm, mix = P.lin_hex, P.fbm, P.mix
    C = P.C
    x, y, z = P.x, P.y, P.z
    cov = P.cover
    pid = P.pid
    PAINTc = P.cls == P.K.PAINT
    ID_B = P.PID.get('base', -9)
    ID_Y = P.PID.get('yaw', -9)
    ID_R = P.PID.get('recoil', -9)

    def ss(a, b, t):
        t = np.clip((t - a) / (b - a), 0, 1)
        return t * t * (3 - 2 * t)

    F1 = fbm(x * 0.8 + 3.1, y * 1.1 + 1.7, z * 0.8 + 8.2, 3)
    fine = fbm(x * 22 + 1.3, y * 22 + 7.1, z * 22 + 2.9, 2)
    base = cov & (pid == ID_B)
    # ---- mat zeytin yeşili: püskürtme ton farkı, sahada sürülmüş rötuş lekeleri (biraz daha yeşil ve koyu), güneşte solan üstler
    tone = (0.93 + 0.12 * F1 + 0.04 * (P.n2 - 0.5))[..., None]
    C = np.where(PAINTc[..., None], C * tone, C)
    patch = ss(0.64, 0.70, fbm(x * 1.6 + 11, y * 1.6 + 3, z * 1.6 + 5, 2)) * PAINTc * cov
    C = mix(C, lin(0x4C5230), patch * 0.45)
    sun = ss(0.35, 0.95, P.ny) * 0.12 * PAINTc
    C = mix(C, lin(0x767858), sun)
    # ---- toz örtüsü: yukarı bakan her yüzde ince, tabanda kalın
    up = ss(0.55, 0.95, P.ny) * cov
    dn = (0.25 + 0.75 * fbm(x * 5 + 2, y * 5, z * 5 + 4, 3)) * up
    C = mix(C, lin(DUST), np.clip(dn * np.where(base, 0.5, 0.22), 0, 0.6))
    # ---- tabanın altı: toprak sıçrantısı ve kuru çamur, yere yakın koyulaşır; tabanın altındaki yüzler çamurlu
    mudN = fbm(x * 6 + 1, y * 6 + 3, z * 6 + 5, 3)
    wetM = mix(lin(0x3B3127), lin(MUD), ss(0.3, 0.75, fine))
    dryM = mix(lin(0x7D705A), lin(0x968A72), ss(0.4, 0.8, fine))
    ml = 0.10 + 0.07 * (mudN - 0.5)
    low = ss(ml + 0.10, ml - 0.04, y) * base
    amt = np.clip(low * (0.6 + 0.4 * mudN), 0, 0.92)
    C = mix(C, mix(dryM, wetM, ss(ml, ml - 0.07, y)[..., None]), amt)
    under = base & (P.ny < -0.5) & (y < 0.45)
    C = mix(C, dryM, np.clip(under * (0.35 + 0.4 * mudN), 0, 0.7))
    splash = base & (y < 0.55) & (fine > 0.62) & (np.abs(P.ny) < 0.6)
    C = mix(C, dryM, 0.55 * splash * ss(0.55, 0.15, y))
    P.H = P.H + 0.0009 * (amt + 0.5 * splash) * (mudN - 0.3)
    P.GL = P.GL * (1 - 0.65 * np.clip(amt + under * 0.5, 0, 1))
    # ---- lastikler: yanaklarda toz, sırtta toprak, en altta kalın
    tyre = base & (P.cls == P.K.RUBBER) & (y < 0.9)
    tl = ss(0.9, 0.05, y) * (0.4 + 0.6 * fbm(x * 9, y * 9 + 1, z * 9, 3))
    C = np.where(tyre[..., None], mix(C, mix(lin(0x6E6556), lin(0x4A4034), ss(0.4, 0.1, y)[..., None]), np.clip(tl * 0.8, 0, 0.8)), C)
    # ---- doldurma platformu ve ayaklıklar: baklavaların tepesinde boya aşınmış parlak çelik, aralarda toz
    walk = cov & (pid == ID_Y) & (P.ny > 0.85) & (P.pat == P.K.P_TREAD)
    worn = walk & (P.hi > 0.55) & (fbm(x * 14, y * 14, z * 14 + 3, 2) > 0.35)
    P.cls[worn] = P.K.BRIGHT
    C = np.where(worn[..., None], lin(0x7C7F80) * (0.75 + 0.35 * P.hi[..., None]), C)
    C = mix(C, mix(lin(DUST), lin(0x6B6150), ss(0.4, 0.8, fine)[..., None]), np.clip(walk * (1 - P.hi) * 0.6, 0, 0.6))
    # ---- el ve ayak değen yerler: astar ve çelik görünür, yağ parlaklığı
    for (pc, rad) in WEAR_SRC:
        d_ = np.sqrt((x - pc[0]) ** 2 + (y - pc[1]) ** 2 + (z - pc[2]) ** 2)
        w_ = np.clip(1 - d_ / rad, 0, 1) * (0.55 + 0.45 * P.hi) * cov * PAINTc
        C = mix(C, mix(lin(PRIMER), lin(0x76797A), ss(0.4, 0.85, w_)[..., None]), np.clip(w_ * 1.25, 0, 0.8))
        P.GL = P.GL + 0.22 * w_
    # ---- yağlama noktalarında 19 mm parlak kırmızı daire (TM 72f)
    for pc in RED:
        d_ = np.sqrt((x - pc[0]) ** 2 + (y - pc[1]) ** 2 + (z - pc[2]) ** 2)
        m_ = cov & PAINTc & (d_ < 0.0095 + 0.0008 * fine)
        C = np.where(m_[..., None], lin(0x8E1C16) * (0.85 + 0.2 * P.hi[..., None]), C)
        P.GL = np.where(m_, np.maximum(P.GL, 0.75), P.GL)
    # ---- yükseliş yayı: gövde ve jant boyalı, dişler çıplak çelik ve koyu gres; gres jantın dış kenarına sıvanmış, toz tutmuş
    rT = np.sqrt((y - TY) ** 2 + (z - TZ) ** 2)
    onarc = cov & (np.abs(x) < 0.02) & ((y - TY) < -0.15)
    gear = onarc & (P.cls == P.K.STEEL) & (rT > 0.44) & (rT < 0.54)
    C = np.where(gear[..., None], mix(C, lin(0x1E1C18), 0.35 + 0.3 * fine[..., None]), C)
    smear = onarc & PAINTc & (rT > 0.465) & (rT < 0.51)
    sa_ = ss(0.468, 0.50, rT) * (0.45 + 0.55 * ss(0.3, 0.7, fbm(x * 40, y * 9 + 2, z * 9 + 5, 2)))
    C = np.where(smear[..., None], mix(C, lin(0x24221C), np.clip(sa_ * 0.85, 0, 0.85)[..., None]), C)
    P.GL = np.where(smear, P.GL + 0.35 * sa_, P.GL)
    # ---- alev gizleyici ve namlu ağzı: is (yelpaze, geriye azalır), ağızda yanmış boya ve çıplak karartılmış çelik
    mz = TZ + TIP[2]
    yb = TY + BY
    rad_ = np.sqrt(x * x + (y - yb) ** 2)
    fan = cov & (pid == ID_R) & (z > mz - 0.9)
    k_ = np.clip(1 - (mz - z) / 0.9, 0, 1) ** 1.4 * (0.5 + 0.5 * fbm(x * 18, y * 18, z * 4, 3))
    soot = fan * np.maximum(k_, ss(mz - 0.38, mz - 0.30, z) * 0.85)
    C = mix(C, lin(0x1B1916), np.clip(soot * 0.9, 0, 0.9))
    burnt = fan & (z > mz - 0.40) & (rad_ > 0.04)
    C = np.where((burnt & (fine > 0.6))[..., None], mix(C, lin(0x5A4A3C), 0.35), C)
    P.GL = P.GL * (1 - 0.7 * soot)
    # namlunun ısınan bölgesinde boyanın hafif kahveye dönmesi (geri getirici kovanının önünde)
    heat = cov & (pid == ID_R) & (z > TZ + 0.9) & (z < mz - 0.35)
    C = mix(C, lin(0x4E4632), np.clip(heat * 0.18 * ss(TZ + 0.9, mz - 0.5, z), 0, 0.2))
    # ---- pas akıntıları (menteşeler, kriko dökümleri): dik yüzlerde aşağı
    vert = cov & (np.abs(P.ny) < 0.55)
    for (pc, wdt, L) in RUST_SRC:
        dy = pc[1] - y
        hx = np.sqrt((x - pc[0]) ** 2 + (z - pc[2]) ** 2)
        st = fbm(x * 30 + pc[0] * 7, y * 3, z * 30 + pc[2] * 7, 2)
        m_ = vert & (dy > -0.01) & (dy < L) & (hx < wdt * (0.7 + 0.8 * st)) & (hx < 0.3)
        a_ = np.clip(1 - dy / L, 0, 1) ** 1.3 * (st > 0.42) * 0.5
        C = np.where(m_[..., None], mix(C, lin(RUST) * (0.8 + 0.4 * P.hi[..., None]), a_), C)
    P.C = C
