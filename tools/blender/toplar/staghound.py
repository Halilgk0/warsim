"""staghound: Staghound AA (T17E2). Chevrolet'nin dört tekerlekli zırhlı aracı; üstü açık, elektro-hidrolik güçle dönen kulede iki
.50 M2 HB ağır makineli tüfek (Frazer-Nash esinli kule: Norge Division, Borg-Warner). 1.000 araç (Ekim 1943 – Nisan 1944).

Kaynaklar (ayrıntılar arac/veri/staghound.md, arac/ref/staghound/kaynak.txt, cikti/staghound/plan.md):
- Ordnance'ın T17E2 çizimleri (27 Temmuz 1944, sınıf 31 bölüm 248, pafta 2–8), warwheels.net, D. R. Haugh koleksiyonu;
- TM 9-741 (T17E1; gövde, donanım), kule içi elkitabı fotoğrafları (warwheels.net), Cairns müzesinin T17E2 fotoğraf gezisi;
- AFV Database (ağırlık, cephane, sürat, dönüş 43°/s), Wikipedia (55°/s).
Eksenler: x yan (+x aracın solu), y yukarı, z ileri; köken kulenin dönüş ekseni. Eksen gövde orta çizgisinin 95 mm solundadır: yatay
kesitte (pafta 7) dönen sepet (yarıçap 0,605 m) kulenin ortasındadır, silah kuyrukları ve sağ anten ancak böyle kurtulur. Üstten
görünüşteki namlu yayı gövde ortasından çizilmiş (basitleştirme). Gövde bu yüzden modelde 95 mm sağa kayıktır.
Dinlenme: dönüş 0, silahlar yatay (x = ±0,355).
"""
import math
import os
import sys
import bmesh
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from toplar_kit import *
import _staghound as H
from _staghound import (FR, both, nut, nut_ring, rv, rv_line, Drop, quad_strip, slab, handle_bar, strap, addf, holed, fillet, smooth3, weld,
                        ring_in, loop_staple, UP, DOWN, LEFT, RIGHT, FWD, BACK, HAND, DARKIN)
from mg4 import m2_gun, GUNC, BARC

BOYA = 0x57523A        # U.S. Olive Drab No. 9, fabrika boyası (FS 33070'in 0x544F3D'si, bir tık yeşil ve açık): İngiliz ve Kanada birlikleri ABD araçlarını
                       # 1944 başından beri fabrika renginde bıraktı (canadiansoldiers.com); İngiliz ordusunun kendi temel rengi de Nisan 1944'te S.C.C. 15 Olive Drab oldu
PRIMER = 0x7A4632      # kırmızı oksit astar
DUST = 0x655F48        # koşucunun her üst yüze serptiği toz: boyaya yakın (rengi soldurmasın); asıl yol tozu KUM, boya kancasında
KUM = 0x8E8369
KUSAK = 0x3C392E         # depo kuşağının bitmiş rengi (onaylı boyadan ölçüldü): orta ve uzak görünüşte deponun üstüne boyanır
MUD = 0x54483A
RUST = 0x6B3B1F
WEAR = 1.0
BEVEL = 0.008
SOOT = 0.42
SHARP = 38
UV_SHAPE = 'CONCAVE'
LOD_TRIS = (26000, 4700)

XO = 0.0                                    # kule gövdesinin ortası = dönüş ekseni
HX = -H.TX                                  # gövdenin orta çizgisi (dönüş ekseninin 95 mm sağında)
RB = 0.605                                  # dönen sepetin yarıçapı (pafta 7)
UG = 0.355                                  # silahların kule ortasından uzaklığı
YT, ZT = 2.055, 0.078                       # muylu ekseni
PITCH = (0.0, YT, ZT)
DYG, ZB, M2_L = -0.017, -0.537, 1.654       # namlu ekseni, tampon başı (muyludan), M2 HB boyu (65,1 in)
ZM = ZB + M2_L
TIPS = [(XO + UG, DYG, ZM), (XO - UG, DYG, ZM)]
TIP = TIPS[0]
ELEV = (-10.0, 75.0)
RECOIL = (0.029, 0.029)                     # yalnız namlular geri gider (1 1/8 in)
YP, ZP = 2.170, -0.485                      # nişangâh çerçevesinin ekseni (silahlarla aynı açıda döner)

GUARD = 0x46443A       # iç kısım: elde kirlenmiş boya
SEATC = 0x40392B       # oturak derisi
GRIPS = 0x7C7867       # kumanda sapları (açık renkli bakalit/kauçuk)
LENSG = 0x5E7A62       # nişangâh merceği
BRASSR, PROJ, LINKC = 0xB08A44, 0x7A4A34, 0x3A3B3C

# ================================================================ kule duvarı (kule ortasına göre u, z)
Y0, YS, YT1 = 1.768, 1.905, 2.258           # duvarın altı, ön eşiğin üstü, duvarın üstü
TH = 0.032
SIDE = [(.379, .58), (.49, .456), (.57, .319), (.643, .137), (.686, -.046), (.697, -.182), (.682, -.319), (.643, -.456), (.604, -.556)]
REAR = [(.604, -.556), (.46, -.634), (.30, -.703), (.15, -.743), (0.0, -.756)]


def cr2(P, sub):
    return [(p[0], p[2]) for p in smooth3([(a, 0.0, b) for (a, b) in P], sub)]


HALF = [SIDE[0]] + cr2(SIDE[1:], 2) + cr2(REAR, 2)[1:]
NC = len(cr2(SIDE[1:], 2))                  # arka köşenin dizini (HALF içinde)
PTS = HALF + [(-u, z) for (u, z) in reversed(HALF[:-1])]
LOOP = PTS + [(-.32, .645), (.32, .645)]


def _miter():
    n = len(LOOP)
    out = []
    for i in range(n):
        A, B, C = Vector(LOOP[i - 1]), Vector(LOOP[i]), Vector(LOOP[(i + 1) % n])
        e1, e2 = (B - A).normalized(), (C - B).normalized()
        n1, n2 = Vector((-e1.y, e1.x)), Vector((-e2.y, e2.x))
        if n1.dot(B) < 0:
            n1, n2 = -n1, -n2
        m = (n1 + n2) / (1 + n1.dot(n2))
        out.append(m)
    return out


MIT = _miter()
INN = [(LOOP[i][0] - MIT[i].x * TH, LOOP[i][1] - MIT[i].y * TH) for i in range(len(LOOP))]


def ytop(i):
    if i >= len(PTS):
        return YS
    k = min(i, len(PTS) - 1 - i)
    if k <= NC:
        return YT1
    return YT1 + 0.082 * (1 - (LOOP[i][0] / 0.604) ** 2)


# dikey silah yarığının köşesi (ilk düz parçada): u = 0,413'te dik kenar, altta 4 cm yuvarlatma
_L0 = math.hypot(HALF[1][0] - HALF[0][0], HALF[1][1] - HALF[0][1])
_S1 = _L0 * (0.413 - HALF[0][0]) / (HALF[1][0] - HALF[0][0])
_RF = 0.040
NOTCH = [(_S1, YT1), (_S1, YS + _RF)] + [(_S1 - _RF + _RF * math.cos(math.radians(a)), YS + _RF - _RF * math.sin(math.radians(a))) for a in (30, 60, 90)] + [(0.0, YS)]


def _P(q, y):
    return (q[0] + XO, y, q[1])


def turret_wall(g):
    n = len(PTS)
    for (loop, sg) in ((LOOP, 1), (INN, -1)):
        bm = bmesh.new()
        vm = {}

        def hint(a, b):
            m = Vector(((a[0] + b[0]) / 2, 0, (a[1] + b[1]) / 2))
            d = Vector((-(b[1] - a[1]), 0, b[0] - a[0]))
            if d.dot(m) < 0:
                d = -d
            return tuple(d.normalized() * sg)
        for i in range(1, n - 2):
            a, b = loop[i], loop[i + 1]
            addf(bm, vm, [_P(a, Y0), _P(b, Y0), _P(b, ytop(i + 1)), _P(a, ytop(i))], hint(a, b))
        for (i0, i1) in ((0, 1), (n - 1, n - 2)):
            a, b = Vector(loop[i0]), Vector(loop[i1])

            def at(s, y):
                p = a.lerp(b, s / _L0)
                return (p.x + XO, y, p.y)
            poly = [at(0, Y0), at(_L0, Y0), at(_L0, YT1)] + [at(s, y) for (s, y) in NOTCH]
            holed(bm, vm, poly, [], hint(a, b))
        for (i0, i1) in ((n - 1, n), (n, n + 1), (n + 1, 0)):
            a, b = loop[i0], loop[i1]
            addf(bm, vm, [_P(a, Y0), _P(b, Y0), _P(b, YS), _P(a, YS)], hint(a, b))
        g.put(bm, None, PAINT)

    # kenarlar: duvarın üstü, silah yarıkları ve eşiğin üstü (dış ile iç yüz arasında halka)
    def nt(i0, i1, rev):
        a, b, c, d = Vector(LOOP[i0]), Vector(LOOP[i1]), Vector(INN[i0]), Vector(INN[i1])
        r = []
        for (s, y) in NOTCH:
            p, q = a.lerp(b, s / _L0), c.lerp(d, s / _L0)
            r.append([(p.x + XO, y, p.y), (q.x + XO, y, q.y)])
        return r[::-1] if rev else r
    rows = [[_P(LOOP[i], ytop(i)), _P(INN[i], ytop(i))] for i in range(1, n - 1)]
    rows += nt(n - 1, n - 2, False)
    rows += [[_P(LOOP[i], YS), _P(INN[i], YS)] for i in (n, n + 1)]
    rows += nt(0, 1, True)
    tl = Vector((LOOP[0][0] - LOOP[1][0], 0, LOOP[0][1] - LOOP[1][1])).normalized()

    def out(c):
        u = c.x - XO
        if abs(u) < .45 and c.z > .4 and abs(u) > .33:
            return Vector((tl.x * (1 if u > 0 else -1), 1.0, tl.z))
        return UP
    quad_strip(g, rows, None, PAINT, loop=True, out=out)
    # üst kenarın altında, duvar kalınlığının içinde iki etek (yakında görünmez): seyreltilince kenar ile duvar arasında yarık açılmasın
    for (d, sg) in ((.009, 1), (TH - .009, -1)):
        def pt(i, h, d=d):
            return (LOOP[i][0] - MIT[i].x * d + XO, ytop(i) - h, LOOP[i][1] - MIT[i].y * d)
        quad_strip(g, [[pt(i, .0008), pt(i, .016)] for i in range(1, n - 1)], None, PAINT, lvl=1, out=lambda c, sg=sg: ((c.x - XO) * sg, 0, c.z * sg))
    # taban levhası (dışa taşan yerlerin altı) ve kule halkası
    slab(g, [(u + XO, z) for (u, z) in LOOP], [circle(0, 0, RB, 48)], 1.7675, 1.776, 'xz', inner=False, edges=False)
    slab(g, [(u + XO, z) for (u, z) in LOOP], [circle(0, 0, RB, 48)], 1.776, 1.7675, 'xz', inner=False, edges=False, lvl=1)
    lathe(g, (0, 0, 0), 'y', [(.643, 1.7575), (.652, 1.759), (.652, 1.7655), (RB + .004, 1.7655)], None, PAINT, n=56)


def WF(z, y, s=1, inside=False, h=0.0):
    """Yan duvarda yerel eksen: a ileri, b yukarı, n dışa (inside: iç yüzde içe). s = −1 sağ yan (aynası)."""
    for i in range(len(HALF) - 1):
        (u0, z0), (u1, z1) = HALF[i], HALF[i + 1]
        if z1 <= z <= z0:
            break
    t = (z0 - z) / (z0 - z1)
    a = Vector((u0 - u1, 0, z0 - z1)).normalized()
    n = Vector((a.z, 0, -a.x))
    o = Vector((u0 + (u1 - u0) * t, y, z))
    if inside:
        o -= n * TH
        n = -n
    return Tr(XO, 0, 0) @ Sc(s, 1, 1) @ FR(o + n * h, a, (0, 1, 0), n)


def WR(u, y, inside=False, h=0.0):
    """Arka levhada yerel eksen: a sola, b yukarı, n geriye."""
    s = 1 if u >= 0 else -1
    q = HALF[NC:]
    for i in range(len(q) - 1):
        (u0, z0), (u1, z1) = q[i], q[i + 1]
        if u1 <= abs(u) <= u0:
            break
    t = (u0 - abs(u)) / (u0 - u1)
    a = Vector(((u0 - u1), 0, (z0 - z1)))
    a = Vector((a.x, 0, a.z * s)).normalized()
    n = Vector((a.z, 0, -a.x))
    o = Vector((XO + u, y, z0 + (z1 - z0) * t))
    if inside:
        o -= n * TH
        n = -n
    return FR(o + n * h, a, (0, 1, 0), n)


def lift_eye(g, M, R=.036, r=.009):
    with g.at(M):
        torus(g, (0, 0, 0.006), 'x', R, r, HAND, PAINT, n=11, m=8, a0=math.radians(72), a1=math.radians(288))
        with g.lvl(1):
            for sg in (-1, 1):
                cyl(g, (0, sg * R * .97, .003), .014, .010, 'z', None, PAINT, n=9)


def j_hook(g, M):
    with g.at(M):
        tube(g, [(0, -.020, -.002), (0, -.015, .012), (0, .010, .016), (0, .024, .022), (0, .026, .032), (0, .014, .037)], .0042, HAND, PAINT, n=6, lvl=1)


def lod_fodder(g, n=46, s=0.002):
    """Uzak görünüş payı (görünmez; yöntem kugelblitz.py'den): arka duvarın kalınlığının ortasında 9 cm'lik ince kabartmalı yama. Koşucu
    bütün parçalara aynı çöktürme oranını uyguluyor (uzakta ~0,09); payı olmayan ince kule duvarı yırtılıyor, içi görünüyordu.
    Seyreltme önce bu yamayı siler, duvar ve siperler bütün kalır."""
    a = 0.18 * s
    bm = bmesh.new()
    W = [[bm.verts.new((XO + (i - n / 2) * s, 2.03 + (j - n / 2) * s, -.7395 + a * ((i % 2) + (j % 2) - 1))) for j in range(n + 1)] for i in range(n + 1)]
    for i in range(n):
        for j in range(n):
            bm.faces.new((W[i][j], W[i + 1][j], W[i + 1][j + 1], W[i][j + 1]))
    g.put(bm, None, PAINT, lvl=0)


def turret_out(g):
    for s in (1, -1):
        lift_eye(g, WF(.462, 2.036, s))
        for (z, y) in ((.375, 2.105), (.13, 2.105), (-.14, 2.105), (-.43, 2.105), (.47, 1.880)):
            j_hook(g, WF(z, y, s))
        # ön (düz) ve arka (eğri) parçanın dikey kaynağı; arka köşe kaynağı; taban çevresinde kaynak
        with g.lvl(1):
            M = WF(.137, 0, s)
            weld(g, [tuple(M @ Vector((0, y, .0005))) for y in (1.770, 1.93, 2.10, 2.256)], r=.0045)
        q = HALF[NC]
        weld(g, [(XO + s * q[0], y, q[1]) for y in (1.770, 2.0, 2.256)], r=.006)
        with g.lvl(2):
            for (z, y) in ((.30, 1.83), (-.02, 1.83), (-.36, 1.83)):
                with g.at(WF(z, y, s)):
                    rv(g, (0, 0, 0), FWD, .009)
    # arka levha: ortada halka, altında T kol, kanca sırası
    lift_eye(g, WR(0, 2.155), R=.040, r=.0085)
    with g.at(WR(0, 2.035)):
        with g.lvl(1):
            tube(g, [(-.085, -.004, .004), (-.050, .004, .012), (.050, .004, .012), (.085, -.004, .004)], .0055, HAND, PAINT, n=6)
            cyl(g, (0, .004, .010), .014, .020, 'z', None, PAINT, n=10)
            cyl(g, (0, .004, .022), .008, .010, 'z', STEEL_C, STEEL, n=8)
    for u in (-.50, -.28, .28, .50):
        j_hook(g, WR(u, 2.105))


SHF = FR((XO, YS, .625), (1, 0, 0), (0, .763, -.646), (0, .646, .763))      # eğik siperlerin yerel ekseni: y yukarı-geri, z dışa


def shields(g):
    with g.at(SHF):
        for s in (1, -1):
            out = [(s * .107, -.004), (s * .312, -.004), (s * .312, .557), (s * .205, .557), (s * .107, .386)]
            slab(Drop(g, split=True), out, [], -TH, 0.0, 'xy')
            # ön eşikle birleşen kaynak
            weld(g, [(s * .107, .001, .004), (s * .21, .001, .004), (s * .312, .001, .004)], r=.007)
            with g.lvl(2):
                for (x, t) in ((.265, .06), (.265, .48), (.150, .06)):
                    rv(g, (s * x, t, 0), FWD, .011)
        # ortadaki geriye çekik levha
        slab(Drop(g, split=True), [(-.115, -.004), (.115, -.004), (.115, .355), (-.115, .355)], [], -.062, -.044, 'xy')
    for s in (1, -1):
        with g.at(Tr(XO, 0, 0) @ Sc(s, 1, 1)):
            # siperin dış kenarındaki yan perde (arkaya uzanan üçgen levha)
            slab(g, [(.575, 1.905), (.250, 2.290), (.250, 2.165), (.470, 1.905)], [], .286, .294, 'zy')
            # iç kenarda dar perde (ortadaki levhaya)
            slab(g, [(.590, 1.905), (.365, 2.170), (.325, 2.170), (.540, 1.905)], [], .108, .114, 'zy', lvl=1)
            # silah yarığının dış kenarındaki siper (duvardan içeri)
            slab(g, [(.417, 1.777), (.527, 1.777), (.527, 2.205), (.417, 2.205)], [], .350, .358, 'xy')
            slab(g, [(.360, 1.95), (.500, 1.95), (.430, 2.205), (.360, 2.205)], [], .455, .461, 'zy', lvl=1)


# ================================================================ kule içi
def round50(g, c, up=(0, 1)):
    x, y, z = c
    cylp(g, (x, y, z - .076), (x, y, z + .015), .0102, BRASSR, BRASS, n=7)
    cylp(g, (x, y, z + .015), (x, y, z + .062), .0070, PROJ, STEEL, n=7, r2=.0022)


def belt_run(g, pts, n, z, dx=0.0):
    """Fişek şeridi: (x, y) çizgisi boyunca n fişek, mermiler ileri; bağlantı halkaları koyu çelik."""
    seg = [0.0]
    for i in range(1, len(pts)):
        seg.append(seg[-1] + math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]))
    for k in range(n):
        s = seg[-1] * (k + .5) / n
        i = min(max(j for j in range(len(seg)) if seg[j] <= s + 1e-9), len(pts) - 2)
        t = (s - seg[i]) / (seg[i + 1] - seg[i])
        a, b = Vector(pts[i]), Vector(pts[i + 1])
        p = a.lerp(b, t)
        d = (b - a).normalized()
        round50(g, (p.x, p.y, z))
        with g.at(Tr(p.x, p.y, z - .028) @ Rz(math.atan2(d.y, d.x))):
            box(g, (0, 0, 0), (.0225, .0225, .030), LINKC, STEEL, lvl=2)


BELT = [(.243, 2.062), (.205, 2.047), (.165, 2.012), (.130, 1.965), (.100, 1.910), (.072, 1.850), (.055, 1.795)]


def basket(g):
    ring_in(g, (0, 0, 0), RB, .915, 1.776, n=48)
    slab(g, circle(0, 0, RB, 48), [], .905, .915, 'xz', None, PAINT, pat=P_TREAD, inner=False, edges=False)
    # sepetin dikey kaburgaları
    for k in range(8):
        a = math.radians(22.5 + 45 * k)
        with g.at(Ry(a)):
            boxr(Drop(g, FWD, DOWN, UP), -.020, .020, .915, 1.7655, RB - .015, RB, None, PAINT, lvl=1)


def interior(g):
    # nişancı oturağı
    sz = -.33
    cylp(g, (XO, .915, sz), (XO, 1.385, sz), .042, None, PAINT, n=14)
    lathe(g, (XO, .915, sz), 'y', [(.115, 0), (.115, .012), (.060, .022), (.042, .060)], None, PAINT, n=18)
    lathe(g, (XO, 0, sz), 'y', [(.0, 1.375), (.150, 1.380), (.178, 1.395), (.182, 1.425), (.165, 1.442), (.10, 1.436), (.0, 1.432)], SEATC, LEATHER, n=22)
    lathe(g, (XO, 0, sz), 'y', [(.150, 1.545), (.178, 1.530), (.192, 1.545), (.198, 1.800), (.186, 1.818), (.158, 1.800)], SEATC, LEATHER, n=12, closed=True,
          a0=math.radians(22), a1=math.radians(158))
    with g.lvl(1):
        for sx in (-.13, .13):
            tube(g, [(XO + sx * .5, 1.385, sz - .09), (XO + sx, 1.40, sz - .165), (XO + sx, 1.56, sz - .165)], .010, None, PAINT, n=7)
    # iki yan levha (nişancı ile silahların arasında) ve üstlerindeki uzun boru
    for s in (1, -1):
        with g.at(Tr(XO, 0, 0) @ Sc(s, 1, 1)):
            z0 = -.42 if s > 0 else -.50
            slab(g, [(z0, 1.25), (.12, 1.25), (.12, 1.930), (-.105, 1.965), (-.165, 2.105), (-.615, 2.105), (-.615, 1.790), (z0, 1.790)], [], .247, .253, 'zy')
            cylp(g, (.262, 2.135, .345), (.262, 2.135, -.672), .0135, HAND, PAINT, n=10)
            with g.lvl(1):
                cylp(g, (.262, 2.135, .20), (.262, 2.135, .235), .0175, None, PAINT, n=10)
                boxr(g, .240, .292, 2.115, 2.155, .335, .347, None, PAINT)
                with g.at(Tr(.262, 2.135, -.660)):
                    cyl(g, (0, 0, 0), .024, .014, 'z', None, PAINT, n=12)
                for z in (-.20, -.52):
                    boxr(g, .252, .258, 2.085, 2.128, z - .012, z + .012, None, PAINT)
            # muylu yatağı: içte ve dışta öne, eşiğe uzanan konsol levhalar
            slab(g, [(.612, 1.778), (.612, 1.900), (.108, 2.084), (.078, 2.090), (.054, 2.076), (.052, 2.040), (.42, 1.778)], [], .262, .272, 'zy')
            slab(g, [(.402, 1.800), (.402, 1.945), (.108, 2.084), (.078, 2.092), (.046, 2.078), (.044, 2.036), (.24, 1.800)], [], .492, .502, 'zy')
            with g.lvl(1):
                cyl(g, (.500, YT, ZT), .034, .030, 'x', None, PAINT, n=16)
                nut(g, (.515, YT, ZT), LEFT, .030)
                nut(g, (.262, YT, ZT), RIGHT, .024)
            # besleme tavası (şeridin altı)
            rows, rows2 = [], []
            for i, (x, y) in enumerate(BELT[:-1]):
                a, b = Vector(BELT[max(0, i - 1)]), Vector(BELT[i + 1])
                d = (b - a).normalized()
                nn = Vector((d.y, -d.x))
                if nn.y > 0:
                    nn = -nn
                p, q = Vector((x, y)) + nn * .016, Vector((x, y)) + nn * .020
                rows.append([(p.x, p.y, -.092), (p.x, p.y, .068)])
                rows2.append([(q.x, q.y, -.092), (q.x, q.y, .068)])
            quad_strip(g, rows, None, PAINT, out=lambda c: (-.6, 1, 0))
            quad_strip(g, rows2, None, PAINT, out=lambda c: (.6, -1, 0))
            with g.lvl(1):
                for z in (-.094, .070):
                    tube(g, [(r[0][0], r[0][1] + .006, z) for r in rows], .005, None, PAINT, n=5)
                belt_run(g, BELT, 13, -.004)
            # büyük fişek sandıkları (sepetin önünde)
            x0, x1 = .070, .410
            boxr(Drop(g, DOWN), x0, x1, .915, 1.640, .160, .335, None, PAINT, bev=.008)
            with g.lvl(1):
                boxr(Drop(g, DOWN), x0 - .004, x1 + .004, 1.605, 1.648, .156, .339, None, PAINT)
                for y in (1.10, 1.40):
                    boxr(Drop(g, FWD), x0 + .02, x1 - .02, y - .010, y + .010, .150, .160, None, PAINT)
                handle_bar(g, (x0 + .08, 1.535, .160), (x1 - .08, 1.535, .160), (0, 0, -.030), r=.006, col=HAND)
            boxr(Drop(g, DOWN), .296, .488, .915, 1.365, -.330, .125, None, PAINT, bev=.008)
            with g.lvl(1):
                boxr(Drop(g, DOWN), .292, .492, 1.345, 1.378, -.334, .129, None, PAINT)
                for z in (-.24, .03):
                    boxr(Drop(g, RIGHT), .284, .292, 1.300, 1.360, z - .014, z + .014, HAND, PAINT)
                handle_bar(g, (.350, 1.22, -.330), (.434, 1.22, -.330), (0, 0, -.026), r=.006, col=HAND)
            # arka köşede kablo makaraları (yükseliş telleri) ve nişangâh çerçevesinin döküm yatağı
            slab(g, [(-.600, 1.800), (-.420, 1.800), (-.445, 2.10), (-.462, 2.185), (-.485, 2.196), (-.508, 2.185), (-.535, 2.08), (-.595, 1.98)], [], .492, .506, 'zy')
            cyl(g, (.500, YP, ZP), .030, .050, 'x', None, PAINT, n=16)
            lathe(g, (0, 1.925, -.455), 'x', [(.018, .512), (.060, .514), (.074, .516), (.074, .520), (.064, .527), (.074, .534), (.064, .541), (.074, .548), (.074, .552), (.060, .554),
                                              (.018, .556)], None, PAINT, n=20, closed=True)
            with g.lvl(1):
                cyl(g, (.527, 1.925, -.455), .013, .075, 'x', STEEL_C, STEEL, n=8)
            with g.lvl(2):
                cylp(g, (.449, YT + .131, ZT - .01), (.523, 1.990, -.45), .0024, STEEL_C, STEEL, n=4)
                cylp(g, (.449, YT - .130, ZT - .01), (.523, 1.860, -.46), .0024, STEEL_C, STEEL, n=4)
                cylp(g, (.473, YT + .131, ZT - .01), (.545, 1.990, -.45), .0024, STEEL_C, STEEL, n=4)
    # dirsek boruları: ortadaki enine boru, siperin arkasında enine köşebent
    cylp(g, (XO - .262, 1.955, .285), (XO + .262, 1.955, .285), .0155, None, PAINT, n=10)
    boxr(g, XO - .286, XO + .286, 1.915, 1.945, .555, .585, None, PAINT, lvl=1)
    # işaret fişeği yuvası ve iki yanında delikli fişeklik
    boxr(g, XO - .060, XO + .060, 1.945, 2.040, .345, .402, None, PAINT, bev=.005)
    boxr(g, XO - .012, XO + .012, 1.960, 1.985, .400, .485, None, PAINT, lvl=1)
    with g.lvl(1):
        boxr(g, XO - .066, XO + .066, 2.036, 2.046, .338, .407, None, PAINT)
        for s in (1, -1):
            boxr(g, XO + s * .092 - .022, XO + s * .092 + .022, 1.975, 2.140, .305, .333, None, PAINT)
            boxr(g, XO + s * .092 - .010, XO + s * .092 + .010, 1.995, 2.020, .330, .460, None, PAINT)
            for y in (2.015, 2.052, 2.089, 2.122):
                cyl(g, (XO + s * .092, y, .3045), .0145, .002, 'z', 0xB9B4A0 if y in (2.052, 2.122) else DARKIN, PAINT if y in (2.052, 2.122) else STEEL, n=10)
        # yuvarlak iç lamba (sağ siperin arkasında)
        cyl(g, (XO - .215, 2.180, .298), .026, .022, 'z', None, PAINT, n=14)
        cyl(g, (XO - .215, 2.180, .2865), .020, .003, 'z', 0xC9C6B8, GLASS, n=14)
        boxr(g, XO - .224, XO - .206, 2.166, 2.184, .305, .352, None, PAINT)
    # kumanda: ayaklı kolon, eğik baş, iki yana açık saplar ve koruma çubukları (elkitabı fotoğrafı)
    cylp(g, (XO, .915, .045), (XO, 1.40, .010), .036, None, PAINT, n=14)
    cylp(g, (XO, 1.40, .010), (XO, 1.615, -.075), .030, None, PAINT, n=14)
    lathe(g, (XO, .915, .045), 'y', [(.095, 0), (.095, .014), (.050, .030), (.036, .070)], None, PAINT, n=16, lvl=1)
    prism(g, [(-.125, 1.600), (-.045, 1.600), (-.030, 1.660), (-.055, 1.705), (-.110, 1.700), (-.135, 1.655)], XO - .050, XO + .050, 'zy', None, PAINT, bev=.008)
    for s in (1, -1):
        with g.at(Tr(XO, 0, 0) @ Sc(s, 1, 1)):
            cylp(g, (.045, 1.668, -.088), (.066, 1.670, -.092), .012, STEEL_C, STEEL, n=8)
            cylp(g, (.064, 1.670, -.092), (.168, 1.676, -.105), .0185, GRIPS, RUBBER, n=12, pat=P_KNURL)
            with g.lvl(1):
                cylp(g, (.168, 1.676, -.105), (.176, 1.6765, -.106), .014, STEEL_C, STEEL, n=10)
                tube(g, smooth3([(.050, 1.690, -.060), (.120, 1.705, -.052), (.192, 1.705, -.075), (.200, 1.690, -.120)], 3), .0055, STEEL_C, STEEL, n=6)
                # Y kollar (kolonun önünde)
                prism(g, [(.010, 1.560), (.105, 1.640), (.115, 1.628), (.020, 1.530)], -.050, -.036, 'xy', None, PAINT)
    with g.lvl(1):
        cyl(g, (XO, 1.712, -.080), .016, .016, 'y', 0x7E2018, PAINT, n=12)
    # şalter kutusu (kumandanın üstünde, şeridin önünde): mandallar, rakorlu kablo
    boxr(g, XO - .096, XO + .096, 1.755, 1.850, -.185, -.100, None, PAINT, bev=.006)
    with g.lvl(1):
        for k in range(5):
            x = XO - .064 + .032 * k
            cylp(g, (x, 1.812, -.185), (x, 1.820, -.202), .0045, STEEL_C, STEEL, n=6)
            cyl(g, (x, 1.780, -.186), .008, .004, 'z', 0x8E2420 if k == 2 else DARKIN, PAINT if k == 2 else STEEL, n=8)
        boxr(g, XO - .078, XO + .078, 1.847, 1.854, -.176, -.110, None, PAINT)
        tube(g, smooth3([(XO + .096, 1.815, -.140), (XO + .150, 1.850, -.120), (XO + .170, 1.905, -.128), (XO + .120, 1.905, -.150), (XO + .04, 1.76, -.130)], 4), .008, BLACK_C, RUBBER, n=7)
        for s in (1, -1):
            boxr(g, XO + s * .185 - .066, XO + s * .185 + .062, 1.775, 1.790, -.150, -.130, None, PAINT)
    # merkez besleme kutusu (şeritlerin çıktığı yer)
    boxr(g, XO - .088, XO + .088, 1.735, 1.800, -.085, .085, None, PAINT, bev=.005)
    boxr(g, XO - .070, XO + .070, 1.7995, 1.8015, -.070, .070, DARKIN, STEEL, lvl=1)
    # duvardaki kutular: el bombası ve sis bombası (sağ), alet ve ilk yardım (sol)
    for (s, z, y, L, Hh, D, lid) in ((-1, -.285, 2.105, .245, .135, .052, True), (-1, -.045, 2.005, .185, .165, .055, False), (1, -.235, 2.080, .185, .150, .060, True),
                                     (1, -.020, 1.985, .170, .150, .050, False)):
        with g.at(WF(z, y, s, inside=True)):
            boxr(Drop(g, BACK), -L / 2, L / 2, -Hh / 2, Hh / 2, 0.004, D, None, PAINT, bev=.006)
            with g.lvl(1):
                boxr(g, -L / 2 - .004, L / 2 + .004, Hh / 2 - .030, Hh / 2 + .003, .002, D + .004, None, PAINT)
                for a in (-L * .28, L * .28):
                    boxr(Drop(g, BACK), a - .009, a + .009, Hh / 2 - .052, Hh / 2 - .012, D, D + .010, HAND, PAINT)
                if lid:
                    handle_bar(g, (-.035, Hh / 2 + .003, D * .5), (.035, Hh / 2 + .003, D * .5), (0, .018, 0), r=.0045, col=HAND)
    # duvarda küçük kelepçeler, kapsül lamba ve kablo
    for s in (1, -1):
        with g.at(WF(-.125, 2.205, s, inside=True)):
            tube(g, [(0, -.022, 0), (0, -.022, .022), (0, 0, .034), (0, .022, .022), (0, .022, 0)], .0055, HAND, PAINT, n=6, lvl=1)
        with g.lvl(1):
            pts = [tuple(WF(z, 1.835, s, inside=True, h=.010) @ Vector((0, 0, 0))) for z in (.32, .18, .02, -.14, -.30, -.44)]
            tube(g, pts, .0075, BLACK_C, RUBBER, n=6)
    # sıçrama yayı: arka duvarın içinde kılavuz ve künye
    with g.at(WR(0, 2.10, inside=True)):
        boxr(Drop(g, BACK), -.155, .155, -.055, .055, 0.0, .030, SEATC, LEATHER, bev=.008)      # sırt yastığı
    with g.at(WR(.36, 2.02, inside=True)):
        tag(g, (0, 0, .001), (0, 0, 1), (0, 1, 0), .085, .055)


# ================================================================ silahlar (muylu ekseninden)
class BoxSplit(Drop):
    """Kutu biçimli parçaların (silah gövdesi, kapak) yüzlerini ayırır: seyreltilince gövde boru gibi gölgelenmesin; boru ve miller olduğu gibi."""

    def put(self, bm, *a, **k):
        A = [f.calc_area() for f in bm.faces]
        self._split = bool(A) and len(bm.verts) <= 60 and max(A) >= .15 * sum(A)
        super().put(bm, *a, **k)


def guns(g):
    for s in (1, -1):
        x = XO + s * UG
        m2_gun(BoxSplit(g), x, DYG, ZB, -s, False)
        with g.at(Tr(x, 0, 0) @ Sc(s, 1, 1)):
            # beşik: iki yanak, alt köprüler ve arka mapa
            q = [(-.345, -.150), (.082, -.150), (.082, -.060), (.046, .012), (.0, .034), (-.046, .012), (-.090, -.060), (-.345, -.098)]
            for sx in (1, -1):
                slab(g, fillet(q, [.012, .012, .02, .02, .03, .02, .03, .02], 2), [], sx * .0615, sx * .0685, 'zy')
            for (z0, z1) in ((-.340, -.275), (.010, .080)):
                boxr(g, -.0685, .0685, -.152, -.138, z0, z1, None, PAINT)
            with g.lvl(1):
                for z in (-.307, .045):
                    cylp(g, (-.082, -.128, z), (.082, -.128, z), .007, STEEL_C, STEEL, n=8)
                    cyl(g, (.082, -.128, z), .013, .010, 'x', STEEL_C, STEEL, n=8)
            # muylu mili, dış makara (iki oluklu) ve iç yükseliş yayı
            cylp(g, (.0685, 0, 0), (.150, 0, 0), .026, None, PAINT, n=14)
            cylp(g, (-.0685, 0, 0), (-.086, 0, 0), .022, None, PAINT, n=12)
            lathe(g, (0, 0, 0), 'x', [(.026, .074), (.118, .076), (.136, .076), (.137, .081), (.127, .088), (.137, .095), (.137, .100), (.127, .107), (.137, .114), (.136, .119), (.118, .119),
                                      (.112, .108), (.040, .108), (.026, .112)], None, PAINT, n=30)
            lathe(g, (0, 0, 0), 'x', [(.026, .074), (.040, .080), (.112, .080), (.118, .076)], None, PAINT, n=30, lvl=1)
            with g.lvl(1):
                for k in range(6):
                    a = math.radians(30 + 60 * k)
                    cyl(g, (.1085, .076 * math.sin(a), .076 * math.cos(a)), .020, .002, 'x', DARKIN, STEEL, n=10)
                nut(g, (.150, 0, 0), LEFT, .030)
            sec = [(.128 * math.cos(math.radians(a)), .128 * math.sin(math.radians(a))) for a in range(195, 351, 13)] + [(.032, .020), (.0, .034), (-.032, .020)]
            slab(g, sec, [], -.074, -.081, 'zy')
            with g.lvl(1):
                # şeridin silaha giren son fişekleri
                belt_run(g, [(-.0565, DYG + .024), (-.112, DYG + .022)], 2, -.082)
                # nişangâh bağlantı kolu
                boxr(g, .1515, .1595, -.018, .060, -.020, .158, None, PAINT)
        with g.lvl(2):
            tube(g, smooth3([(x, DYG + .032, ZB - .046), (x + s * .02, DYG - .02, ZB - .075), (x + s * .03, -.16, ZB - .01), (x + s * .03, -.165, -.33)], 3), .005, BLACK_C, RUBBER, n=5)


def barrels(g):
    for s in (1, -1):
        with g.at(Tr(XO + s * UG, DYG, 0)):
            cylp(g, (0, 0, ZB + .800), (0, 0, ZM - .070), .0222, BARC, STEEL, n=16, r2=.0205)
            lathe(g, (0, 0, 0), 'z', [(.0205, ZM - .072), (.0235, ZM - .066), (.0235, ZM - .006), (.0215, ZM), (.0085, ZM), (.0068, ZM - .008)], BARC, STEEL, n=16)
            cyl(g, (0, 0, ZM - .010), .0072, .002, 'z', 0x0C0C0C, BLACK, n=10)


# ================================================================ nişangâh çerçevesi (silahlarla aynı açıda döner)
def sight_frame(g):
    yb, zb = 2.262, -.200
    for s in (1, -1):
        with g.at(Tr(XO, 0, 0) @ Sc(s, 1, 1)):
            cyl(g, (.458, YP, ZP), .033, .034, 'x', None, PAINT, n=16)
            cylp(g, (.458, YP + .006, ZP + .020), (.458, yb - .004, zb - .010), .0190, None, PAINT, n=12)
            slab(g, [(-.300, 2.214), (-.180, 2.240), (-.180, 2.284), (-.215, 2.284)], [], .452, .464, 'zy', lvl=1)
            # köşe: enine kirişe geniş bayrak levha
            slab(g, [(.300, 2.246), (.470, 2.246), (.470, 2.140), (.440, 2.140)], [], zb - .004, zb + .004, 'xy', lvl=0)
            with g.lvl(1):
                cylp(g, (.458, YP + .034, ZP + .110), (.500, YP + .034, ZP + .110), .013, None, PAINT, n=10)
                nut(g, (.476, YP, ZP), LEFT, .026)
    # enine kiriş: dikdörtgen boru, iki takviye bileziği
    boxr(g, XO - .474, XO + .474, yb - .018, yb + .018, zb - .013, zb + .013, None, PAINT)
    with g.lvl(1):
        for u in (-.36, -.17, .17, .36):
            boxr(g, XO + u - .013, XO + u + .013, yb - .021, yb + .021, zb - .016, zb + .016, None, PAINT)
        tube(g, smooth3([(XO + .030, yb - .02, zb - .06), (XO + .10, yb - .035, zb - .04), (XO + .16, yb + .022, zb), (XO + .30, yb + .024, zb), (XO + .43, yb + .020, zb - .01),
                         (XO + .455, 2.18, -.40)], 3), .006, BLACK_C, RUBBER, n=6)
    # Mk IX yansıtmalı nişangâh: kelepçe, gövde, arkada lamba kutusu, önde mercek kovanı, üstte eğik cam
    with g.at(Tr(XO, yb, zb)):
        boxr(g, -.034, .034, -.030, .030, -.026, .026, None, PAINT, bev=.006)
        boxr(g, -.030, .030, .012, .056, -.080, .052, 0x4C4B42, PAINT, bev=.006)
        cylp(g, (0, .034, .050), (0, .034, .078), .022, 0x4C4B42, PAINT, n=14)
        cylp(g, (0, .034, -.078), (0, .034, -.112), .019, BLACK_C, BLACK, n=12)
        with g.lvl(1):
            cyl(g, (0, .034, .0785), .018, .002, 'z', LENSG, GLASS, n=14)
            for sx in (1, -1):
                boxr(g, sx * .032 - .002, sx * .032 + .002, .050, .112, -.020, .040, 0x4C4B42, PAINT)
                cyl(g, (sx * .040, .030, -.010), .012, .014, 'x', BLACK_C, BLACK, n=10, pat=P_KNURL)
            box(g, (0, .086, .010), (.060, .062, .004), 0x8C979E, GLASS, M=Rx(math.radians(-38)))
            tube(g, smooth3([(0, .034, -.112), (.01, .020, -.135), (.028, -.018, -.075)], 3), .0055, BLACK_C, RUBBER, n=6)
        # alın yastığı (arkada, kirişe askılı)
        boxr(g, -.095, .095, -.052, -.014, -.092, -.034, SEATC, LEATHER, bev=.012)


def build(g):
    with g.part('base'):
        with g.at(Tr(HX, 0, 0)):
            H.vehicle(g)
    with g.part('yaw'):
        turret_wall(g)
        lod_fodder(g)
        shields(g)
        basket(g)
        with g.lvl(1):
            turret_out(g)
            interior(g)
    for s in (1, -1):
        # çerçeveyi silahların yükselişine bağlayan dengeleme çubukları (iki uçlu)
        A = (XO + s * .545, YP - .020, ZP + .030)
        B = (XO + s * .530, YT + .040, ZT + .140)
        strut(g, A, B, .0165, .0100, eye=.013, n=12, bands=1, rod_col=STEEL_C, rod_cls=STEEL)
    with g.part('pitch'):
        guns(g)
    with g.part('recoil'):
        barrels(g)
    lp = g.parallel((XO, YP, ZP))
    with g.part(lp):
        sight_frame(g)


# ================================================================ boya kancası
from _m3ht import _box5


def paint(P):
    """Koşucunun eskitmesinden önce. Taban sıcak zeytin yeşili; yaşı ince işler verir: omuz, çamurluk dudağı, kapak ve sandık
    kenarlarında tozlu açık çizgi, çıplak çelik ve pas noktaları; kule flanşının dibinde, varillerin altında ve menteşelerde koyu kir;
    ön çamurluklar tozlu ve biraz açık, tekerlekler ve alt gövde koyu, çamurlu; dik levhalarda 1–3 cm'lik düz akıntı izi (en çok %8).
    Yalnız dolu dokular işlenir (tek boyutlu dizi: hız). Sonda koşucunun üst yüz solması, yaması, geniş akıntısı ve tozu boyada geri
    alınır (yüzeyi grileştirip açık lekeler yapıyordu); kenar aşınması, kuytu kiri ve pası kalır."""
    import numpy as np
    clip, lin, K, fbm = np.clip, P.lin_hex, P.K, P.fbm
    cov = P.cover

    # 0. gizli yüzlerin ortam gölgesi (seyreltilmiş görünüşte kara leke olmasın); pah maskesi (kancaya verilmiyor, koşucudan alınır)
    hid = cov & (P.AO < 0.06) & (P.AOS < 0.05)
    big = hid & (_box5(hid) > 0.7)
    # ön çatıda periskop levhalarının, eğik levhada görüş kapaklarının altında kalan yerler (yakında hiç görünmez): uzak görünüşte
    # levha çökünce kara iz olarak açılıyordu
    X0, bs = np.abs(P.x - HX), cov & (P.pid == P.PID['base'])
    kap = bs & (P.z > 0.9) & (P.y > 1.30) & (P.AO < 0.03)
    bid = bs & (P.AO < 0.03) & (X0 > .88) & (X0 < 1.30) & (P.y > 1.24) & (P.y < 1.60) & (P.z > -1.42) & (P.z < -.95)     # bidonun X kabartmasının altı
    # depo kuşaklarının ve toka levhalarının altı: orta ve uzak görünüşte kuşak yalnız buradaki boyadır (renk 13. adımın sonunda)
    an = np.arctan2(P.y - H.DY, X0 - H.DX)
    kus = bs & (np.abs(np.hypot(X0 - H.DX, P.y - H.DY) - H.DR) < .0013) & (an > -.576) & (an < 3.00)
    kus = kus & np.logical_or.reduce([np.abs(P.z - zc) < w2 for (zc, w2) in H.STRAPS])
    big = big | (kap & (_box5(kap) > 0.7)) | bid | kus
    P.AO[big] = 0.80
    P.AOS[big] = 0.90
    # anten çubuğunun içindeki şeritler (yalnız orta görünüşte görünür) çubuğun aşınmasını alır: kendi kenarları parlak çizgi yapıyordu
    E = sys._getframe(1).f_globals['edge']
    ant = bs & (((np.abs(P.x - HX - .94) < .035) & (np.abs(P.z - 1.32) < .03) & (P.y > 1.722)) | ((np.abs(P.x - HX + .74) < .03) & (np.abs(P.z - .98) < .03) & (P.y > 1.850)))
    if (ant & hid).any() and (ant & ~hid).any():
        E[ant & hid] = E[ant & ~hid].mean()
    cvx = sys._getframe(1).f_globals['edge'] * clip((P.AOS - 0.72) / 0.2, 0, 1) * cov
    halo = _box5(_box5(cvx))[cov]
    e = cvx[cov]

    rx, y, z, nx, ny, nz, AOS, n1, n2, hi = (getattr(P, k)[cov].astype(np.float32) for k in ('x', 'y', 'z', 'nx', 'ny', 'nz', 'AOS', 'n1', 'n2', 'hi'))
    pid, cls, C = P.pid[cov], P.cls[cov], P.C[cov]
    GL, HH = np.zeros_like(y), np.zeros_like(y)

    def mx(a, b, t):
        return a + (b - a) * np.asarray(t, np.float32)[:, None]

    def ramp(a, lo, w):
        return clip((a - lo) / w, 0, 1)

    def near(h):
        return np.all(np.abs(C - lin(h)) < 0.0004, axis=-1)

    def vary(h, a=.85, b=.30):
        return lin(h) * (a + b * hi)[:, None]
    base, yaw = pid == P.PID['base'], pid == P.PID['yaw']
    # koşucunun boyaya bastığı soluk mavi çizikler (uzaktan beyaz benek gibi duruyor): aynı kural burada bulunur, ortak hi dizisi kısılır
    scr = (np.abs(fbm(rx * 3 + 9, y * 30, z * 3, 2) - 0.5) < 0.0045) & (hi > 0.54)
    hi = np.where(scr, 0.54, hi).astype(np.float32)
    P.hi[cov] = hi
    x = rx - HX * base                          # gövdede orta çizgiye göre
    ax = np.abs(x)

    def N(f, o=3, k=0.0):
        return fbm(x * f + k, y * f + .37 * k, z * f + .71 * k, o)
    pc = cls == K.PAINT
    painted = pc | (cls == K.BLACK)
    muf, hand = near(H.MUF), near(HAND)
    canv = cls == K.CANVAS
    pack = canv & near(H.PACK)
    can = near(H.CANC)
    pb = pc & base & ~muf
    tyre = (cls == K.RUBBER) & base & (ax > .90) & (y < 1.25)
    up = ramp(ny, .25, .6)
    side = 1 - ramp(np.abs(ny), .35, .35)
    wz = np.where(z > 0, H.ZF, H.ZRA)
    rr = np.hypot(y - H.WY, z - wz) + 1e-6
    rn = (ny * (y - H.WY) + nz * (z - wz)) / rr                                   # teker merkezinden dışa bakış payı
    sd = pb & (np.abs(nx) > .75) & (ax < .945)                                    # gövdenin yan levhaları
    drum = pb & (np.abs(ax - H.DX) < .31) & (np.abs(y - H.DY) < .29) & (np.abs(z + .337) < .56)
    box = pb & (ax > .70) & (ax < 1.31) & (y > .505) & (y < .945) & (z > -.83) & (z < .175) & ~sd
    rim = pb & (ax > .90) & (rr < .315) & (y < 1.0)
    fz = (z > .60) | (z < -.86)
    fen = pb & fz & (rr > .69) & (rr < .98) & (ax > .655) & (rn > .35) & (y < 1.46) & ~drum & ~box
    lip = pb & fz & (rr > .66) & (rr < .98) & (ax > 1.312) & (ax < 1.36) & (y < 1.46) & ~drum & ~box
    ffen = fen & (z > .60)
    wall = yaw & pc & (np.hypot(rx, z) > .63) & (nx * rx + nz * z > 0)            # kule duvarının dışı
    LIGHT, RD, STL = 0x7E755B, 0x574130, 0x6C6860

    # 1. taban: ton oynaması üç ölçekte, yer yer kahveye kayan bölgeler; üst yüzler biraz açık, altlar koyu
    C[near(BOYA) | near(0x554C39) | hand] = lin(BOYA)
    b1, b2, b3 = N(1.3, 3, 3.0), N(5, 3, 1.0), N(17, 3, 4.0)
    tone = 1.02 + .15 * (b1 - .5) + .14 * (b2 - .5) + .13 * (b3 - .5) + .11 * up - .10 * ramp(-ny, .3, .5)
    C = np.where(pc[:, None], C * tone[:, None], C)
    hz = ramp(N(2.4, 3, 7.0), .47, .16)
    C = np.where(pc[:, None], C * (1 + np.array([.05, -.02, -.12], np.float32) * (.65 * hz)[:, None]), C)
    lum = (C @ np.array([0.2126, 0.7152, 0.0722], np.float32))[:, None]
    C = np.where(pc[:, None], C + (lum * 1.04 - C) * (.10 * up)[:, None], C)
    deck = pb & (ny > .80) & (y > 1.50)
    C = mx(C, lin(0x332E21), deck * .26 * ramp(N(6, 3, 2.0), .54, .12))

    # 2. yağmur akıntısı (düz, 1–3 cm eninde, kümeler hâlinde) ve ince koyu sıçrama
    s1 = fbm(x * 36 + 5, y * 0.7, z * 36 + 2, 2)
    s2 = ramp(fbm(x * 3.1, y * 0.5, z * 3.1 + 4, 2), .40, .2)
    C = C * (1 - .082 * pc * side * ramp(s1, .52, .10) * s2)[:, None]
    sp = ramp(N(23, 3, 3.0), .60, .07)
    C = mx(C, lin(0x2C281C), pc * sp * (.17 * base * side * (y < 1.62) + .07 * yaw + .09 * base * up))

    # 3. lastikler: koyu kauçuk; toz diş aralarında, yanakta ve dipte çok az
    if tyre.any():
        nd = N(9, 2)
        C = np.where(tyre[:, None], lin(0x272521) * (0.88 + 0.24 * n2)[:, None], C)
        groove = clip((0.86 - AOS) / 0.3, 0, 1)
        tread = ramp(rr, .560, .025)
        sidew = ramp(rr, .32, .12) * (1 - tread)
        low = clip(1 - y / 0.42, 0, 1) ** 1.3 * (0.5 + 0.5 * nd)
        a_ = clip(0.46 * groove * tread + 0.07 * tread * nd + 0.06 * sidew * nd + 0.15 * low, 0, 0.5) * tyre
        C = mx(C, vary(KUM, .62, .22), a_)
        # koşucu bu sınıfa 14 cm'lik lekeler basıyor: çoğu geri alınır
        C = np.where(tyre[:, None], C / (0.72 + 0.56 * fbm(rx * 7, y * 7, z * 7, 3))[:, None] ** 0.7, C)
        cls[tyre] = K.EARTH
        GL += 0.06 * tyre

    # 4. alt gövde: aşağı doğru artan koyu çamur, üstünde kuru açık benekler (dış yüzü görünen çamurluk ve sandıkta az)
    n4, n5 = N(4, 3, 3.0), N(31, 3, 6.0)
    dw = ramp(1.06 - y, 0, .52)
    low = base & ~tyre & ~rim & ~muf & (cls != K.GLASS)
    lw = low * (1 - .78 * (box | fen | lip | drum))
    a_ = clip(.74 * dw ** 1.05 * (.55 + .9 * n4), 0, .78) * lw
    C = mx(C, vary(0x3A3326, .85, .3), a_)
    C = mx(C, vary(0x6B5C44, .75, .4), lw * dw * .30 * ramp(n5, .55, .08))
    HH += 0.0005 * clip(a_ - .25, 0, 1) * (hi - .3)

    # 5. çamurluklar: içi koyu çamurlu; ön çamurluk tozlu ve açık; uçlarda kahve pus ve dudakta pas; ince koyu çizikler
    inn = base & (ny < -.15) & (ax > .60) & (y > .50) & (y < 1.42) & ((z > .64) | (z < -.86)) & ~drum & ~box
    C = mx(C, vary(0x43392B, .75, .5), inn * clip(.50 + .6 * (n1 - .4), .2, .75))
    nf = N(3.4, 3, 2.0)
    C = mx(C, vary(KUM, .74, .2), ffen * clip(.12 + .26 * ramp(nf, .36, .3), 0, .38))
    C = mx(C, vary(KUM, .66, .2), (fen & ~ffen) * clip(.05 + .22 * ramp(nf, .42, .3), 0, .30))
    end = np.maximum(ramp(z, 1.98, .30), np.maximum(ramp(-z, 2.06, .26), np.maximum(ramp(1.02 - y, 0, .34) * (z < 1.0) * (z > 0), .8 * ramp(1.10 - y, 0, .2) * (z > -1.2) * (z < 0))))
    C = mx(C, vary(0x624D39, .8, .4), (fen | lip) * end * clip(.50 * ramp(N(9, 4, 5.0), .42, .18), 0, .48))
    C = mx(C, vary(0x3B3427, .8, .4), fen * .24 * ramp(N(26, 3, 8.0), .56, .08) * ramp(N(3.1, 2, 4.0), .40, .2))
    sc = clip(1 - np.abs(fbm(x * 5 + 3, y * 5, (z + .55 * x) * 21, 2) - .5) / .011, 0, 1) * (N(3, 2, 9.0) > .5)
    C = C * (1 - .20 * fen * sc)[:, None]
    C = mx(C, vary(0x7C7A6E, .85, .3), fen * up * .26 * ramp(N(6.5, 3, 11.0), .60, .07))

    # 6. variller: alt yarı koyu ve kirli, gövdede çevre boyunca ince açık-koyu izler, uç bilezikleri açık; jantlar koyu, paslı somunlar
    ang = np.arctan2(y - H.DY, ax - H.DX)
    dk = fbm(z * 52 + 3, ang * 1.3, ang * 0 + 1, 2)
    C = C * (1 + drum * (.20 * (dk - .5) - .30 * ramp(-ny, -.05, .75)))[:, None]
    C = mx(C, vary(KUM, .70, .2), drum * clip(.12 + .16 * ramp(dk, .5, .2) + .34 * ramp(np.abs(z + .337), .500, .012), 0, .5) * (ny > -.35))
    if rim.any():
        C = np.where(rim[:, None], C * .78, C)
        C = mx(C, vary(0x29241A, .8, .4), rim * clip(.62 * ramp(N(12, 3, 2.0), .47, .14) + .50 * clip((.86 - AOS) / .4, 0, 1), 0, .74))
        C = mx(C, vary(0x74643F, .75, .4), rim * .34 * ramp(N(16, 3, 7.0), .53, .10))
        th = np.arctan2(y - H.WY, z - wz)
        for (rb, nb, ph) in ((.237, 18, .5), (.147, 10, 0.0)):
            k = 2 * np.pi / nb
            dt = (th / k - ph) - np.round(th / k - ph)
            bolt = np.hypot(rr - rb, rr * dt * k)
            C = mx(C, vary(0x5C4634, .7, .6), rim * (bolt < .017) * clip(.15 + .8 * ramp(N(9, 2, 1.0), .38, .3), 0, .8) * .62)

    # 7. susturucular ve egzoz: koyu yanık boya, yer yer pas; dirsek ağzında ve arka levhada is
    if muf.any():
        r1 = fbm(x * 15, y * 15, z * 15 + 4, 4)
        r2 = fbm(x * 38 + 7, y * 38, z * 38, 3)
        C = np.where(muf[:, None], mx(C, vary(0x7C4526, .7, .5), clip((r1 - .50) / .14, 0, 1) * .50), C)
        C = np.where(muf[:, None], mx(C, lin(0x221B16), clip((r2 - .50) / .14, 0, 1) * .50), C)
    for xm in (.305, -.522):
        d = np.sqrt((x - xm) ** 2 + ((y - .885) * .8) ** 2 + ((z + 2.90) * .8) ** 2)
        C = mx(C, lin(0x15120E), clip(clip(1 - d / 0.42, 0, 1) ** 1.5 * base * (.7 + .4 * N(8)), 0, .80))

    # 8. eşya sandığı: yeşilimsi tozlu yüz, üst yarıda koyu sıçrama lekeleri, dipte koyu damlalar
    bf = box & (np.abs(nx) > .6) & (ax > 1.2)
    C = mx(C, vary(0x7F7A58, .8, .3), bf * (.14 + .20 * ramp(N(4.5, 3, 4.0), .42, .2)))
    C = mx(C, lin(0x28241A), bf * clip(.62 * ramp(fbm(z * 38 + 2, y * 38, x, 3), .545, .07) * ramp(fbm(z * 6 + 5, y * 6, x, 2), .42, .16) * (.35 + .65 * ramp(y, .60, .24)), 0, .6))
    dr = ramp(fbm(z * 46, y * 2.5, x * 0 + 2, 2), .46, .12) * ramp(.635 - y, 0, .10)
    C = mx(C, lin(0x231F16), bf * .62 * dr)

    # 9. koyu kir: kule flanşının dibi ve boğaz, varillerin altı ve arkası, kapı menteşeleri, sandığın üstü
    gn = .55 + .9 * N(8, 3, 5.0)
    GR = lin(0x27231A)
    rF, rT = np.hypot(x, z), np.hypot(x - H.TX, z)
    ring = np.exp(-((rF - .848) / .024) ** 2) * (np.abs(y - H.YD) < .02) + .9 * np.exp(-((rF - .797) / .016) ** 2) * (np.abs(y - 1.657) < .02)
    ring = ring + .8 * np.exp(-((rT - .674) / .016) ** 2) * (np.abs(y - 1.750) < .022) + .55 * np.exp(-((rF - .917) / .030) ** 2) * (np.abs(y - H.YD) < .008)
    C = mx(C, GR, pb * clip(.62 * ring * gn, 0, .7))
    C = mx(C, GR, wall * clip(.52 * ramp(1.800 - y, 0, .034) * gn, 0, .55))
    und = pb & (z > -.93) & (z < .24) & (ax < 1.33) & (y > .885) & (y < 1.55)
    beh = sd & (np.abs(z + .337) < .60) & (y > .90)
    C = mx(C, GR, clip((und & (ny > .4) & (y < 1.02)) * .58 * gn + beh * .42 * gn * ramp(1.50 - y, 0, .22), 0, .66))
    for yy in (1.292, 1.030):
        dx_, dy_ = np.maximum(np.abs(z - .650) - .100, 0), np.maximum(np.abs(y - yy) - .050, 0)
        C = mx(C, GR, sd * clip(.60 * np.exp(-(np.hypot(dx_, dy_) / .026) ** 2) * gn, 0, .6))
    cz = clip((.84 - AOS) / .4, 0, 1)
    C = mx(C, GR, painted * .22 * cz * gn)

    # 10. kenarlar: omuz çizgisi, yanak bükümü, çamurluk dudağı, kapak, menteşe ve sandık kenarları: tozlu açık çizgi, çıplak çelik ve pas
    nc, nr = N(38, 3, 2.0), N(2.8, 2, 9.0)
    yt = np.interp(z, [-2.90, -2.387, -1.36, .615, .824, 1.367, 1.55, 2.268], [.845, 1.56, 1.641, 1.641, 1.722, 1.722, 1.40, .748]).astype(np.float32)
    hx = np.where(z > .2, np.minimum(.90 - .2309 * (H.YD - y), .90 - .15 * (z - .615) + .1452 * (y - H.YD)), .90 - .2309 * (H.YD - y))
    ht = ax - hx                                                                  # yan levhadan dışa taşma
    dtop = yt - y
    sho = np.maximum(sd * (dtop > -.01) * clip(1 - dtop / .020, 0, 1), pb * (ny > .5) * (np.abs(y - yt) < .02) * ramp(ax - hx, -.020, .012) * (ax < .92) * (z > -1.40) * (z < 1.40))
    bend = sd * np.exp(-(((z - .615) * .868 + (y - H.YD) * .496) / .010) ** 2) * (y > .95) * (z > .55)
    door = sd & (z > .185) & (z < .72) & (y > .815) & (y < 1.50)
    fr_ = door * ramp(ht, .010, .008)
    C = mx(C, vary(0x2F2A1E, .85, .3), door * (ht < .008) * .16 * (.5 + n4))
    wl = .50 * pb + .32 * (yaw & pc) + .30 * (pc & ~base & ~yaw) + .38 * (box | door | (pb & (nz > .5) & (y > 1.36) & (z > 1.3)) | deck)
    line = np.maximum.reduce([e * wl, .85 * sho, .60 * bend, .40 * fr_, .62 * lip.astype(np.float32)])
    C = mx(C, vary(LIGHT, .80, .35), clip(line * (.22 + .85 * ramp(nr + .6 * (nc - .5), .32, .36)), 0, .60))
    dots = clip(line * 1.5, 0, 1) * ramp(nc, .57, .06) * ramp(nr, .34, .2)
    C = mx(C, vary(RD, .75, .5), dots * .70)
    bare = clip(line * 1.6, 0, 1) * ramp(N(33, 2, 6.0), .64, .05) * (e + sho + lip > .35)
    C = mx(C, vary(STL, .8, .4), bare * .75)
    GL += .16 * bare
    hl = clip(halo * 2.2, 0, 1) * (pb * .9 + wall * .35)
    C = mx(C, vary(0x5C4734, .8, .4), clip(np.maximum(hl, .8 * clip(1 - dtop / .06, 0, 1) * sd * (dtop > 0)) * .50 * ramp(N(13, 3, 3.0), .50, .12) * ramp(nr, .36, .25), 0, .46))

    # 11. pas akıntıları: yanağın üst kenarından ince sütunlar; menteşe, kanca ve kelepçe altları
    fine = ramp(fbm(x * 30, y * 1.6, z * 30 + 1, 2), .54, .12)
    ck = sd * (z > .58) * clip(1 - dtop / (.10 + .42 * fbm(z * 5 + 2, x * 0, x * 0 + 3, 2)), 0, 1) * (dtop > 0) * ramp(fbm(z * 42, y * .9, x * 0 + 4, 2), .50, .10)
    C = mx(C, vary(0x5A4231, .8, .4), .34 * ck)
    rust = .08 * ck
    for (zz, yt_, L, w) in ((.715, 1.250, .20, .018), (.715, .985, .18, .018), (.60, 1.255, .14, .013), (.60, .99, .14, .013), (-.75, 1.555, .17, .013), (.47, 1.555, .18, .013),
                            (-.52, 1.535, .14, .012), (1.36, 1.545, .24, .020), (-.93, 1.57, .15, .012), (-1.18, 1.545, .14, .012)):
        g_ = np.exp(-((z - zz) / (w * (.7 + .8 * n1))) ** 2) * clip(1 - (yt_ - y) / (L * (.6 + .8 * n2)), 0, 1) * (y < yt_)
        rust = np.maximum(rust, sd * clip(g_ * .50, 0, .52))
    fr = pb & (nz > .5) & (z > 1.5) & (ax < .72)
    for (xx, yt_, L, w) in ((-.56, 1.26, .24, .015), (.505, 1.18, .24, .015), (0.0, 1.19, .14, .011), (.30, 1.18, .14, .011), (-.604, .84, .09, .035), (.604, .84, .09, .035), (-.46, .84, .07, .03),
                            (.465, .84, .07, .03)):
        g_ = np.exp(-((x - xx) / (w * (.7 + .8 * n1))) ** 2) * clip(1 - (yt_ - y) / (L * (.6 + .8 * n2)), 0, 1) * (y < yt_)
        rust = np.maximum(rust, fr * clip(g_ * .55, 0, .55))
    rear = pb & (nz < -.5) & (z < -2.4)
    rust = np.maximum(rust, .22 * sd * fine * clip(1 - dtop / (.06 + .14 * fbm(x * 2, z * 9, y, 2)), 0, 1) * (dtop > 0))
    rust = np.maximum(rust, .22 * rear * fine * clip(1 - (1.56 - y) / .22, 0, 1))
    cl_ = bf * np.minimum.reduce([np.abs(z - q) for q in (-.690, -.350, -.010)]) if bf.any() else np.zeros_like(y)
    rust = np.maximum(rust, bf * np.exp(-(cl_ / .016) ** 2) * ramp(.925 - y, 0, .03) * clip(1 - (.86 - y) / .10, 0, 1) * .34 * (.4 + n2))
    C = mx(C, vary(RUST, .8, .4), rust)
    # ön eğik levhada ve kule duvarında birkaç küçük boya atığı
    chip = ramp(N(31, 3, 13.0), .755, .02) * ramp(nr, .47, .1)
    C = mx(C, vary(0x857E67, .85, .3), (fr | wall) * .36 * chip)
    # yakıt dökülmesi: yedek depoların kapağından aşağı koyu iz
    w = clip(1 - np.abs(z + .337) / (.030 + .035 * n1), 0, 1) * clip(1 - (1.49 - y) / .34, 0, 1) * drum
    C = mx(C, lin(0x2B2518), .44 * w)
    GL += .22 * w

    # 12. elle aşınan yerler: tutamak ve halkalarda boya incelmiş, yer yer çelik
    if hand.any():
        w = ramp(N(30, 2), .46, .2)
        C = np.where(hand[:, None], mx(C, vary(0x74736B, .8, .4), .46 * w), C)
        GL += 0.20 * hand * w

    # 13. branda ve bohça: kıvrımlarda ve altta koyu, geniş yumuşak lekeler
    if canv.any():
        m = fbm(x * 5, y * 5, z * 5 + 2, 4)
        C = np.where(canv[:, None], C * (1 + .36 * (m - .5) - .12 * clip(-ny, 0, 1))[:, None], C)
        C = np.where(canv[:, None], mx(C, lin(0x211E15), .50 * clip((.82 - AOS) / .4, 0, 1)), C)
        C = np.where(canv[:, None], mx(C, vary(KUM, .6, .2), .16 * ramp(N(9, 3, 4.0), .52, .14)), C)
        # bohçanın dış yarısı kirli, koyu (kullanıcı görüntüsü 3, 4)
        C = np.where(pack[:, None], mx(C, lin(0x3E3226), .55 * clip((ax - 1.10) / .10, 0, 1) * (.5 + m)), C)
    C = np.where(can[:, None], C * (.90 + .16 * (b2 - .5))[:, None], C)
    C = np.where(kus[cov][:, None], vary(KUSAK, .90, .20), C)

    # 14. sağ namlunun ağız isi (koşucu yalnız TIP'i işler)
    gun = (pid == P.PID['pitch']) | (pid == P.PID['recoil'])
    for tp in TIPS[1:]:
        t = np.array(PITCH) + np.array(tp)
        d2 = np.sqrt((rx - t[0]) ** 2 + (y - t[1]) ** 2 + (z - t[2]) ** 2)
        C = mx(C, lin(0x17150F), 0.85 * clip(1 - d2 / SOOT, 0, 1) ** 1.5 * gun)

    # 15. koşucunun boyaya uyguladığı solma, yama, geniş akıntı ve toz geri alınır: C öyle çözülür ki koşucudan sonra yukarıdaki renk kalsın
    m1 = fbm(rx * 1.7 + 11.3, y * 1.7 + 2.1, z * 1.7 + 7.7, 3)
    stk = fbm(rx * 13 + 5.0, y * 0.55, z * 13, 3)
    stk2 = fbm(rx * 8 + 1.0, y * 0.4 + 3.0, z * 8 + 2.0, 3)
    dn = fbm(rx * 2.3 + 3.3, y * 2.3, z * 2.3 + 9.1, 3)
    cav = clip((0.92 - AOS) / 0.5, 0, 1)
    gnd = clip(1 - y / 1.1, 0, 1) ** 1.6 * (0.4 + 0.6 * fbm(rx * 3.1 + 2, y * 3.1, z * 3.1 + 5, 3))
    dA = clip(0.6 * up ** 1.3 * (0.3 + 0.7 * dn) * (0.65 + 0.35 * cav) + 0.55 * gnd + 0.125 * side * clip((stk2 - 0.58) / 0.2, 0, 1), 0, 0.88) * WEAR
    pre = (C - lin(DUST) * ((0.82 + 0.36 * n2) * dA)[:, None]) / (1 - dA)[:, None]
    pre = np.maximum(pre, C * 0.35)
    pre = pre / (1 - 0.26 * WEAR * side * clip((stk - 0.47) / 0.22, 0, 1))[:, None]
    k = (0.86 + 0.28 * m1) * (0.95 + 0.1 * n2)
    f = (0.14 + 0.26 * m1) * up * WEAR
    L = pre @ np.array([0.2126, 0.7152, 0.0722], np.float32)
    LC = (L - 0.008 * f) / (k * (1 - f) + 1.3 * f)
    inv = (pre - ((1.3 * LC + 0.008) * f)[:, None]) / (k * (1 - f))[:, None]
    C = np.where(painted[:, None], np.maximum(inv, 0.0), C)

    P.C[cov] = C.astype(np.float32)
    P.cls[cov] = cls
    P.GL[cov] += GL.astype(np.float32)
    P.H[cov] += HH.astype(np.float32)
