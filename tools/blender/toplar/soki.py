# So-Ki (soki): Japon deneysel hafif uçaksavar tankı, 試製対空戦車 ソキ (2026-12-25). Tip 98 hafif tank Ke-Ni gövdesi üstünde ikiz 20 mm
# (双連高射機関砲, ソキ砲II型; Tip 2 20 mm tabanlı). Tek prototip; yıl kaynaklarda 1942 sonu – 1944 (ayrıntı S/arac/veri/soki.md).
# Kaynaklar: S/arac/ref/soki/kaynak.txt; ölçüler ve kararlar S/arac/cikti/soki/plan.md. Belgesiz ayrıntılar kullanıcının görsellerinden, tahmin.
#   - Gövde, yürüyüş takımı, palet, çamurluklar, egzoz ve boya katmanları _keni.py.
#   - Silah: Tip 98 ile aynı fişek (20 × 142 mm) ve çok yakın mekanizma; aa20j.py'nin namlusu, gövdesi, şarjörü ve kızağı salt okunur alındı.
#     Yükseliş dişli yayı burada (−15…+95° için 112°).
#   - Parçalar: base (araç), yaw (dört yanaklı kundak, kalkan, oturak, nişangâh başı), pitch (iki kızak, bağ çubuğu, nişangâh kolu), recoil (iki
#     silah), lb (nişangâh çubuğu, paralelkenar), lp (nişangâh krankı ve ortadaki gözleme kutusu).
import math
import os
import random
import sys

import bmesh
import numpy as np
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from toplar_kit import *
import _pz1 as Z1
import aa20j as J
import _keni as H
from _pz1 import (Drop, Split, face, flat, sheet, loft, lathe_o, lathe_s, disc, plane_M, slab, wpt, u_handle,
                  UP, DOWN, FWD, BACK, LEFT, RIGHT)
from _keni import flush, nut, nut_line, nut_ring, ribbon, ridge, rv, say, weld, SM, CLOTH_C, HULL_X, Z_COMP

BOYA = 0x7B5B41        # 土地色 tochi-iro (toprak rengi): 1942'den önceki ve 1942–44 üç renkli düzenin ana kahvesi (S/arac/veri/soki.md, bölüm 4)
PRIMER = 0x5A3A2C
WEAR = 1.0
DUST = 0x5A4C3D          # koşucunun boyasız sınıflara (çelik, kauçuk, kumaş) sürdüğü ince toz (0x5E4B38, soldurulmuş: pale); boyanın tozu paint()'te
MUD = 0x493D31           # 0x4C3C2D, soldurulmuş
RUST = 0x64402B          # 0x6E3E22, soldurulmuş
PITCH = (0.0, 1.92, 0.11)
GX = 0.300             # silah ekseni (|x|)
BY = J.BY
TIP = (GX, BY, 1.80)
TIPS = [TIP, (-GX, BY, 1.80)]
ELEV = (-15.0, 95.0)   # Tip 2 20 mm: −15…+95° (en.wikipedia "Type 2 20 mm AA machine cannon")
RECOIL = (0.0575, 0.0575)
BEVEL = 0.005
SOOT = 0.12
LOD_TRIS = (26000, 4600)
TY, TZ = PITCH[1], PITCH[2]
J.glyphs = lambda *a, **k: None        # aa20j'nin gövde yazısı 九八式: bu silah Tip 2 (yalnız bu işlemde kapalı)
MAG_L = 0.360                          # 15'lik şarjör (Sayama 2008, s. 285, 409); aa20j'nin 20'lik kutusu 0,462
_mag = J.mag
J.mag = lambda g, seg=9, ribs=True, lvl=None, col=J.MAGC, L=MAG_L: _mag(g, seg, ribs, lvl, col, L)

# ---------------------------------------------------------------- üst yapı ölçüleri
WALL_T = 0.012
COMP_X = 0.850
DECK_X = 0.862
DECK_Y = 1.252
Z_RET = 0.390                          # ön duvarın arkaya bakan dönüşü


def plane_z(P, x, y):
    """Üç noktanın düzleminde (x, y)'nin z'si."""
    a, b, c = (Vector(p) for p in P)
    n = (b - a).cross(c - a)
    return a.z - (n.x * (x - a.x) + n.y * (y - a.y)) / n.z


def out_n(P, d):
    """Düzlemin d yönüne bakan birim normali."""
    a, b, c = (Vector(p) for p in P)
    n = (b - a).cross(c - a).normalized()
    return n if n.dot(Vector(d)) > 0 else -n


A0, A1, A2 = (0.347, 0.950, 1.200), (0.337, 1.280, 1.120), (0.327, 1.670, 0.980)       # orta ön levhanın köşeleri (dip, dikiş, üst)
U1 = (0.960, 1.260, 0.578)
_t = (COMP_X - A1[0]) / (U1[0] - A1[0])
B1 = (COMP_X, A1[1] + (U1[1] - A1[1]) * _t, A1[2] + (U1[2] - A1[2]) * _t)
B0 = (COMP_X, 0.930, plane_z((A0, A1, B1), COMP_X, 0.930))
U2 = (0.960, 1.670, plane_z((A1, A2, U1), 0.960, 1.670))
N_LO, N_UP = out_n((A0, A1, B1), (1, 0, 1)), out_n((A1, A2, U1), (1, 0, 1))
N_C0, N_C1 = out_n((A0, A1, (-A0[0], A0[1], A0[2])), (0, 0, 1)), out_n((A1, A2, (-A1[0], A1[1], A1[2])), (0, 0, 1))


def mx(p):
    return (-p[0], p[1], p[2])


def up_M(y):
    """Yatay düzlem: yerel (u, v) = (z, x), yüz yukarı."""
    return plane_M((0, y, 0), (0, 0, 1), (1, 0, 0))


def _ccw(P):
    a = sum(P[i][0] * P[(i + 1) % len(P)][1] - P[(i + 1) % len(P)][0] * P[i][1] for i in range(len(P)))
    return list(P) if a > 0 else list(P)[::-1]


def panel(g, loop, M, t, holes=(), col=None, cls=PAINT, pat=None, back=True, back_pat=None, lvl=None, skip=()):
    """Sac levha: yerel (u, v) çokgeni, ön yüz yerel +z'de (z=0), kalınlık arkaya. Ön, arka ve kenar şeridi ayrı adalar; kenar normali
    çokgenin dönüşünden (çentikli çokgende de doğru). skip: çizilmeyecek kenarlar."""
    P = _ccw(loop)
    HL = [_ccw(h) for h in holes]
    flat(g, [P] + HL, M, False, col, cls, pat, lvl)
    if back:
        flat(g, [P] + HL, M, True, col, cls, back_pat, lvl, z=-t)
    bm = bmesh.new()
    for lp, sg in [(P, 1)] + [(h, -1) for h in HL]:
        n = len(lp)
        A = [bm.verts.new(tuple(M @ Vector((p[0], p[1], 0.0)))) for p in lp]
        B = [bm.verts.new(tuple(M @ Vector((p[0], p[1], -t)))) for p in lp]
        for i in range(n):
            j = (i + 1) % n
            if sg > 0 and i in skip:
                continue
            f = bm.faces.new((A[i], A[j], B[j], B[i]))
            f.normal_update()
            e = Vector((lp[j][1] - lp[i][1], -(lp[j][0] - lp[i][0]), 0.0)) * sg
            if f.normal.dot(M.to_3x3() @ e) < 0:
                f.normal_flip()
    Split(g, 50).put(bm, col, cls, None, lvl=lvl)


def rod(g, a, b, r, col=None, cls=PAINT, ball=None, n=10, lvl=None):
    """Uçları mafsallı çubuk."""
    cylp(g, a, b, r, col, cls, n=n, lvl=lvl)
    if ball:
        with g.lvl(1):
            for (p, q) in ((a, b), (b, a)):
                sphere(g, p, ball, SM, STEEL, n=10, m=6)
                d = (Vector(q) - Vector(p)).normalized()
                cylp(g, tuple(Vector(p) + d * ball * 0.7), tuple(Vector(p) + d * (ball * 0.7 + 0.022)), r * 1.45, SM, STEEL, n=6)


def cushion(g, c, s, M=ID, col=CLOTH_C, bev=0.016, lvl=None):
    """Kumaş kaplı minder: yuvarlak kenarlı kutu ve dikiş fitili."""
    with g.at(Tr(*c) @ M):
        box(g, (0, 0, 0), s, col, CANVAS, bev=min(bev, min(s) * 0.42), seg=2, lvl=lvl)


# ================================================================ üst yapı (base)
def superstructure(g):
    """Ön zırh: ortada iki parçalı eğik levha (altta sürücü kapağı), iki yanda yüzlü levhalar; üst sıra yanlara taşar ve arkada dik döner.
    Kenarlar kaynaklı, üstü açık (12 mm levha, içi güverteden görünür)."""
    quad = [mx(A0), A0, A1, mx(A1)]
    face(g, quad, N_C0)
    t = WALL_T
    i1, i2 = Vector(A1) - N_C1 * t, Vector(A2) - N_C1 * t
    face(g, [mx(A1), A1, A2, mx(A2)], N_C1)
    face(g, [mx(i1), tuple(i1), tuple(i2), mx(i2)], -N_C1)
    face(g, [mx(A2), A2, tuple(i2), mx(i2)], UP)
    for s in (1, -1):
        with g.at(Sc(s, 1, 1)):
            face(g, [A0, B0, B1, A1], N_LO)
            face(g, [A1, U1, U2, A2], N_UP)
            j1, j2, k1, k2 = (Vector(p) - N_UP * t for p in (A1, A2, U1, U2))
            face(g, [tuple(j1), tuple(k1), tuple(k2), tuple(j2)], -N_UP)
            face(g, [A2, U2, tuple(k2), tuple(j2)], UP)
            # Basamağın altı
            face(g, [B1, U1, (0.960, U1[1], Z_RET), (COMP_X, U1[1], Z_RET)], DOWN)
            # Dış yan ve arkaya bakan dönüş
            flat(g, [[(U1[2], U1[1]), (U2[2], U2[1]), (Z_RET, 1.670), (Z_RET, U1[1])]], H.side_M(0.960), True)
            flat(g, [[(U1[2] - 0.02, U1[1]), (U2[2] - 0.02, U2[1]), (Z_RET + t, 1.670), (Z_RET + t, U1[1])]], H.side_M(0.960 - t), False)
            face(g, [(0.960, 1.670, U2[2]), (0.960, 1.670, Z_RET), (0.960 - t, 1.670, Z_RET), (0.960 - t, 1.670, U2[2] - 0.02)], UP)
            for (z, n) in ((Z_RET, BACK), (Z_RET + t, FWD)):
                face(g, [(0.862, 1.262, z), (0.960, 1.262, z), (0.960, 1.670, z), (0.862, 1.670, z)], n)
            face(g, [(0.862, 1.670, Z_RET), (0.960, 1.670, Z_RET), (0.960, 1.670, Z_RET + t), (0.862, 1.670, Z_RET + t)], UP)
            face(g, [(0.862, 1.262, Z_RET), (0.862, 1.670, Z_RET), (0.862, 1.670, Z_RET + t), (0.862, 1.262, Z_RET + t)], RIGHT)
            # Kaynak dikişleri
            for (p, q, o) in ((A0, A1, N_C0 + N_LO), (A1, A2, N_C1 + N_UP), (A1, U1, N_LO + N_UP), (U1, U2, N_UP + Vector((1, 0, 0)))):
                weld(g, [Vector(p), Vector(q)], 0.0055, o)
            weld(g, [Vector(A0) + Vector((0, 0.004, 0)), Vector(B0) + Vector((0, 0.022, 0))], 0.006, N_LO + Vector((0, 1, 0)))
            # İç köşede güverteye kaynaklı üçgen berkitme (tahmin)
            with g.lvl(1):
                for x in (0.20, 0.60):
                    zz = 1.095 if x < 0.3 else plane_z((A1, A2, U1), x, 1.30) - 0.020
                    zt = plane_z((A1, A2, (-0.337, 1.28, 1.12)), x, 1.50) - 0.016 if x < 0.3 else plane_z((A1, A2, U1), x, 1.50) - 0.022
                    prism(Split(g, 50), [(zz, DECK_Y), (zt, 1.50), (zt - 0.012, 1.50), (zz - 0.130, DECK_Y)], x - 0.004, x + 0.004, 'zy', None, PAINT)
            # Yan gözleme yarığı
            c = Vector((0.462, 1.105, plane_z((A0, A1, B1), 0.462, 1.105)))
            with g.at(basis(c, N_LO, (0, 1, 0))):
                flat(g, [rrect(-0.043, -0.0055, 0.043, 0.0055, 0.003, 2)], ID, False, H.WIN_C, BLACK, z=0.0012)
                with g.lvl(2):
                    for y in (-0.011, 0.011):
                        box(Drop(g, BACK), (0, y, 0.001), (0.100, 0.006, 0.005), None, PAINT)
            # Kaldırma halkası: iki cıvatalı taban, dövme göz
            c = Vector((0.763, 1.530, plane_z((A1, A2, U1), 0.763, 1.530)))
            with g.at(basis(c, N_UP, (0, 1, 0))):
                prism(Drop(g, BACK), rrect(-0.026, -0.070, 0.026, 0.062, 0.024, 5), 0.0, 0.012, 'xy', None, PAINT, bev=0.0025)
                for y in (-0.044, 0.010):
                    nut(g, (0, y, 0.012), (0, 0, 1), 0.024, lvl=1)
                with g.lvl(1):
                    torus(g, (0, 0.066, 0.020), (0, 0.45, 0.9), 0.027, 0.0065, None, PAINT, n=18, m=7)
    # Orta levhanın dikişi ve dibi
    weld(g, [mx(A1), A1], 0.0055, N_C0 + N_C1)
    weld(g, [(-A0[0], A0[1] + 0.004, A0[2]), (A0[0], A0[1] + 0.004, A0[2])], 0.006, N_C0 + Vector((0, 1, 0)))
    # Sürücü kapağı: iki menteşeli kabartma levha, gözleme yarığı, kenarında vidalar
    yc = 1.100
    c = Vector((0.0, yc, A0[2] - (yc - A0[1]) * (A0[2] - A1[2]) / (A1[1] - A0[1])))
    with g.at(basis(c, N_C0, (0, 1, 0))):
        panel(g, rrect(-0.142, -0.084, 0.142, 0.084, 0.018, 4), Tr(0, 0, 0.013), 0.013, back=False)
        flat(g, [rrect(-0.082, -0.0065, 0.082, 0.0065, 0.003, 2)], ID, False, H.WIN_C, BLACK, z=0.0142)
        with g.lvl(1):
            for y in (-0.014, 0.014):
                box(Drop(g, BACK), (0, y, 0.0145), (0.182, 0.0075, 0.006), None, PAINT, bev=0.0015)
            for x in (-0.085, 0.085):
                cylp(g, (x - 0.030, 0.093, 0.009), (x + 0.030, 0.093, 0.009), 0.0095, None, PAINT, n=10)
                box(Drop(g, BACK), (x, 0.112, 0.003), (0.058, 0.028, 0.008), None, PAINT, bev=0.002)
        for x in (-0.085, 0.085):
            for dx in (-0.016, 0.016):
                nut(g, (x + dx, 0.114, 0.007), (0, 0, 1), 0.0115)
        for x in (-0.120, 0.120):
            for y in (-0.062, 0.062):
                flush(g, (x, y, 0.013), (0, 0, 1), 0.009)


def compartment(g):
    """Savaş bölmesinin gövdesi: çamurluğun üstüne taşan düz yanlar, arkası, altı."""
    dz, dy = B0[2] - A0[2], B0[1] - A0[1]
    f = (HULL_X - A0[0]) / (B0[0] - A0[0])
    P67 = (HULL_X, A0[1] + dy * f, A0[2] + dz * f)
    for s in (1, -1):
        with g.at(Sc(s, 1, 1)):
            flat(g, [[(Z_COMP, 0.930), (B0[2], 0.930), (B1[2], B1[1]), (Z_RET, U1[1]), (Z_RET, DECK_Y - 0.004), (Z_COMP, DECK_Y - 0.004)]], H.side_M(COMP_X), True)
            flat(g, [[(Z_COMP, HULL_X), (Z_COMP, COMP_X), (B0[2], COMP_X), (P67[2], HULL_X)]], up_M(0.930), True)
            face(g, [A0, (HULL_X, A0[1], A0[2]), P67], UP)
            # Güvertenin kenar profili (menteşelerin oturduğu köşebent)
            box(Drop(g, RIGHT), (0.857, DECK_Y - 0.011, (Z_RET + Z_COMP) / 2), (0.014, 0.022, Z_RET - Z_COMP), None, PAINT, bev=0.002)
            # Çamurluğa bağlantı bandı: delikli kulak ve iki cıvata (kullanıcı görseli 1: z ≈ −0,81)
            prism(Drop(g, RIGHT), [(-0.846, 0.936), (-0.780, 0.936), (-0.780, 1.068), (-0.792, 1.090), (-0.834, 1.090), (-0.846, 1.068)], COMP_X - 0.002, COMP_X + 0.008, 'zy', None, PAINT,
                  bev=0.002)
            for y in (0.965, 1.020):
                nut(g, (COMP_X + 0.008, y, -0.813), (1, 0, 0), 0.026, lvl=1)
            with g.lvl(2):
                disc(g, (COMP_X + 0.0084, 1.066, -0.813), 'x', 0.010, H.WIN_C, BLACK, n=10)
            weld(g, [(COMP_X + 0.001, 0.933, z) for z in (Z_COMP + 0.01, -0.35, 0.2, B0[2] - 0.02)], 0.005, (1, 1, 0))
            weld(g, [(COMP_X, 0.935, Z_COMP), (COMP_X, DECK_Y - 0.03, Z_COMP)], 0.005, (1, 0, -1))
            # Yan levhanın dikey ek kaynağı (tahmin)
            weld(g, [(COMP_X + 0.0005, 0.938, 0.060), (COMP_X + 0.0005, DECK_Y - 0.026, 0.060)], 0.0040, (1, 0, 0))
    P = [(COMP_X, 0.930), (COMP_X, DECK_Y - 0.004), (-COMP_X, DECK_Y - 0.004), (-COMP_X, 0.930), (-HULL_X, 0.930), (-H.DK_W[0], H.DK0[1]), (H.DK_W[0], H.DK0[1]), (HULL_X, 0.930)]
    flat(g, [P], plane_M((0, 0, Z_COMP), (1, 0, 0), (0, 1, 0)), True)
    # Arka duvarda dikişler ve iki kapak levhası (egzoz borusunun yanında)
    for s in (1, -1):
        for k in range(4):
            flush(g, (s * 0.755, 0.985 + 0.070 * k, Z_COMP), (0, 0, -1))


def deck(g):
    """Savaş tabanı (y 1,25): tek parça sac, arkada iki pahlı köşeli kapak, önde iki kanatlı sürücü kapağı (tahmin)."""
    half = [(Z_COMP - 0.004, DECK_X), (Z_RET + 0.006, DECK_X), (Z_RET + 0.006, 0.950), (U1[2] - 0.012, 0.950), (A1[2] - 0.014, 0.333)]
    loop = half + [(z, -x) for (z, x) in reversed(half)]
    flat(g, [_ccw(loop), circle(0, 0, 0.385, 36)], up_M(DECK_Y), False)
    for s in (1, -1):
        with g.at(Sc(s, 1, 1)):
            P = [(-0.462, 0.842), (-0.462, 0.545), (-0.606, 0.308), (-0.955, 0.308), (-0.955, 0.842)]
            panel(g, P, up_M(DECK_Y + 0.005), 0.005, back=False)
            for (z, x) in ((-0.480, 0.820), (-0.480, 0.690), (-0.482, 0.560), (-0.545, 0.448), (-0.615, 0.330), (-0.730, 0.327), (-0.840, 0.327), (-0.935, 0.327), (-0.935, 0.450),
                           (-0.935, 0.575), (-0.935, 0.700), (-0.935, 0.822), (-0.820, 0.822), (-0.705, 0.822), (-0.590, 0.822)):
                flush(g, (x, DECK_Y + 0.005, z), (0, 1, 0), 0.010)
            with g.lvl(1):
                lathe_o(g, (0.575, DECK_Y + 0.005, -0.700), 'y', [(0.030, 0.0), (0.028, 0.004), (0.016, 0.0055), (0.0, 0.0055)], 'prof', None, PAINT, n=16)
                torus(g, (0.575, DECK_Y + 0.0115, -0.684), (0, 1, 0.10), 0.017, 0.0035, SM, STEEL, n=14, m=6)
            # Sürücü kapağının kanadı: dış yanda iki menteşe, içte tutamak
            P = [(0.520, 0.004), (0.520, 0.236), (0.850, 0.236), (0.850, 0.004)]
            panel(g, P, up_M(DECK_Y + 0.010), 0.010, back=False)
            for z in (0.590, 0.780):
                with g.lvl(1):
                    cylp(g, (0.247, DECK_Y + 0.010, z - 0.035), (0.247, DECK_Y + 0.010, z + 0.035), 0.010, None, PAINT, n=10)
                    box(Drop(g, DOWN), (0.206, DECK_Y + 0.013, z), (0.072, 0.007, 0.040), None, PAINT, bev=0.002)
                    box(Drop(g, DOWN), (0.276, DECK_Y + 0.004, z), (0.046, 0.008, 0.050), None, PAINT, bev=0.002)
                for x in (0.185, 0.215):
                    nut(g, (x, DECK_Y + 0.0165, z), (0, 1, 0), 0.012)
            u_handle(g, (0.060, DECK_Y + 0.010, 0.685), (0, 0, 1), (0, 1, 0), 0.090, 0.026, 0.0055)
    # Güverte sacının ek yeri
    weld(g, [(-0.300, DECK_Y + 0.001, -0.95), (-0.300, DECK_Y + 0.001, -0.62)], 0.0030, (0, 1, 0))


def platform(g):
    """Yere indirilmiş yan levha (sol; sağ ayna): baklava sac, dış kenarda dudak, altta üç takviye, üç menteşe, iki askı çubuğu."""
    x0, x1, z0, z1 = 0.892, 1.250, -0.890, 0.380
    y = 1.256
    P = [(z1, x0), (z1, x1 - 0.020), (z1 - 0.020, x1), (z0 + 0.020, x1), (z0, x1 - 0.020), (z0, x0)]
    panel(g, P, up_M(y), 0.005, pat=P_TREAD)
    box(Drop(g, UP), (x1 - 0.003, y - 0.014, (z0 + z1) / 2), (0.005, 0.022, z1 - z0 - 0.044), None, PAINT, bev=0.0015)
    for z in (z0 + 0.003, z1 - 0.003):
        box(Drop(g, UP), ((x0 + x1) / 2, y - 0.012, z), (x1 - x0 - 0.044, 0.018, 0.005), None, PAINT, bev=0.0015)
    with g.lvl(1):
        for z in (0.140, -0.255, -0.640):
            box(Drop(g, UP), ((x0 + x1) / 2, y - 0.013, z), (x1 - x0 - 0.030, 0.016, 0.034), None, PAINT, bev=0.002)
    # Menteşeler
    for z in (0.265, -0.230, -0.700):
        with g.lvl(1):
            hinge(g, (0.878, DECK_Y + 0.004, z), 'z', 0.0088, 0.110, 3)
            box(Drop(g, DOWN), (0.914, y + 0.0025, z), (0.046, 0.005, 0.104), None, PAINT, bev=0.0015)
            box(Drop(g, DOWN), (0.842, DECK_Y + 0.0025, z), (0.046, 0.005, 0.104), None, PAINT, bev=0.0015)
        for dz in (-0.036, 0.0, 0.036):
            nut(g, (0.922, y + 0.005, z + dz), (0, 1, 0), 0.0115)
            nut(g, (0.838, DECK_Y + 0.005, z + dz), (0, 1, 0), 0.0115)
    # Menteşe boşluğunun altındaki dayama laması (levha buna oturur; aralıktan zemin görünmesin)
    box(g, (0.880, DECK_Y - 0.016, (z0 + z1) / 2), (0.046, 0.005, z1 - z0 - 0.010), None, PAINT)
    # Mandallar: levha kalkıkken yandaki yuvaya geçen kollar (dış kenarın altında)
    with g.lvl(1):
        for z in (0.300, -0.800):
            box(g, (x1 - 0.030, y - 0.020, z), (0.046, 0.012, 0.052), None, PAINT, bev=0.003)
            cylp(g, (x1 - 0.008, y - 0.022, z - 0.024), (x1 - 0.008, y - 0.022, z + 0.030), 0.0062, SM, STEEL, n=8)
    # Askı çubukları
    for (a, b) in (((0.876, 1.632, Z_RET - 0.018), (1.214, y + 0.016, 0.352)), ((0.842, 1.578, -0.930), (1.214, y + 0.016, -0.862))):
        rod(g, a, b, 0.0105, None, PAINT, ball=0.016)
        with g.lvl(1):
            box(Drop(g, DOWN), (b[0], y + 0.004, b[2]), (0.050, 0.008, 0.044), None, PAINT, bev=0.002)
            cylp(g, (b[0], y + 0.016, b[2] - 0.022), (b[0], y + 0.016, b[2] + 0.022), 0.0070, SM, STEEL, n=8)
            cylp(g, (a[0], a[1], a[2] - 0.014), (a[0], a[1], a[2] + 0.024), 0.0085, SM, STEEL, n=8)


# ---------------------------------------------------------------- arka cephane sepeti, oturak, korkuluk
BX, BZ0, BZ1, BY0, BY1 = 0.790, -0.955, -1.400, 1.235, 1.585


def rear_basket(g):
    """Arkaya taşan sepet: kıvrık kenarlı sac yanlar, önde eşikli açık ağız ve iki dikme, içeride ayrılmış şarjörler, üstünde tel ızgara;
    arka kenarına menteşeli oturak kapağı (açık), arkasında takım kutusu, çevresinde boru korkuluk."""
    r = 0.045
    side = [(BX, BZ0), (BX, BZ1 + r)] + [(BX - r + r * math.cos(a), BZ1 + r - r * math.sin(a)) for a in (math.pi / 6, math.pi / 3)] + [(BX - r, BZ1), (0.0, BZ1)]
    pts = side + [(-x, z) for (x, z) in reversed(side[:-1])]
    # Dış ve iç yüz
    for (off, sg) in ((0.0, 1), (0.006, -1)):
        bm = bmesh.new()
        q = [(x * (BX - off) / BX, z + (off if z < -1.2 else 0.0)) for (x, z) in pts]
        R = [(bm.verts.new((x, BY0, z)), bm.verts.new((x, BY1, z))) for (x, z) in q]
        for a, b in zip(R, R[1:]):
            f = bm.faces.new((a[0], b[0], b[1], a[1]))
            f.normal_update()
            c = f.calc_center_median()
            w = Vector((c.x, 0, c.z + 1.15)) * sg
            if f.normal.dot(w) < 0:
                f.normal_flip()
        g.put(bm, None, PAINT)
    # Kıvrık üst ve alt kenar, kenarın altında perçin sırası
    for y in (BY1, BY0 + 0.004):
        tube(g, [Vector((x, y, z)) for (x, z) in pts], 0.0105, None, PAINT, n=8, lvl=1 if y < 1.4 else None)
    for s in (1, -1):
        for k in range(9):
            for y in (BY1 - 0.034, BY0 + 0.036):
                rv(g, (s * BX, y, BZ0 - 0.030 - 0.045 * k), (s, 0, 0), 0.0065)
    # Taban (üstü ve altı)
    F = [(BZ0, BX - 0.004), (BZ1 + 0.004, BX - 0.004), (BZ1 + 0.004, -BX + 0.004), (BZ0, -BX + 0.004)]
    flat(g, [_ccw(F)], up_M(BY0 + 0.008), False)
    flat(g, [_ccw(F)], up_M(BY0), True)
    # Ön: eşik, iki dikme, geri çekilmiş iç duvar
    prism(Split(g, 50), [(BZ0 + 0.012, 1.254), (BZ0 + 0.012, 1.300), (BZ0 - 0.026, 1.300), (BZ0 - 0.026, 1.292), (BZ0 + 0.004, 1.292), (BZ0 + 0.004, 1.254)], -BX, BX, 'zy', None, PAINT)
    with g.lvl(1):
        for x in (-0.60, -0.36, 0.36, 0.60, 0.0):
            box(Drop(g, BACK), (x, 1.262, BZ0 + 0.018), (0.050, 0.020, 0.014), None, PAINT, bev=0.003)
    zi = BZ0 - 0.080
    flat(g, [[(-BX + 0.006, BY0 + 0.01), (BX - 0.006, BY0 + 0.01), (BX - 0.006, BY1 - 0.045), (-BX + 0.006, BY1 - 0.045)]], plane_M((0, 0, zi), (1, 0, 0), (0, 1, 0)), False)
    flat(g, [[(-BX + 0.006, BY0 + 0.01), (BX - 0.006, BY0 + 0.01), (BX - 0.006, BY1 - 0.045), (-BX + 0.006, BY1 - 0.045)]], plane_M((0, 0, zi - 0.005), (1, 0, 0), (0, 1, 0)), True,
         lvl=1)
    box(g, (0, BY1 - 0.040, zi - 0.0025), (2 * BX - 0.012, 0.014, 0.016), None, PAINT, bev=0.003, lvl=1)
    for x in (-0.265, 0.265):
        box(g, (x, (1.296 + BY1) / 2, BZ0 + 0.001), (0.036, BY1 - 1.296, 0.012), None, PAINT, bev=0.002)
        with g.lvl(1):
            box(g, (x, (BY0 + BY1) / 2 + 0.004, (zi + BZ1) / 2), (0.006, BY1 - BY0 - 0.05, zi - BZ1 - 0.012), None, PAINT)
    box(g, (0, BY1 + 0.002, BZ0 + 0.001), (2 * BX, 0.018, 0.014), None, PAINT, bev=0.003)
    # Köşe dikmeleri: güverteden kenara; askı çubuğu ve korkuluk buraya bağlanır
    for s in (1, -1):
        with g.at(Sc(s, 1, 1)):
            box(Drop(g, DOWN), (0.824, 1.430, BZ0 + 0.010), (0.076, 0.356, 0.010), None, PAINT, bev=0.002)
            box(Drop(g, DOWN), (0.859, 1.430, BZ0 - 0.012), (0.008, 0.356, 0.040), None, PAINT, bev=0.002)
            with g.lvl(1):
                cylp(g, (0.830, 1.560, BZ0 - 0.012), (0.830, 1.632, BZ0 - 0.012), 0.0235, None, PAINT, n=12)
            for y in (1.300, 1.400, 1.500):
                nut(g, (0.822, y, BZ0 + 0.015), (0, 0, 1), 0.015)
    # Şarjörler: üç gözde beşer; uzun kenarı üstte, dik
    with g.lvl(1):
        for cx in (-0.525, 0.0, 0.525):
            for k in range(5):
                z = zi - 0.040 - 0.060 * k
                rack_mag(g, cx - 0.005 * (k % 2), BY0 + 0.012, z, flip=(k % 2) == 1)
        # Tel ızgara
        for k in range(11):
            z = zi + 0.030 - 0.036 * k
            if z > BZ1 + 0.006:
                ridge(g, (-BX + 0.004, BY1 + 0.002, z), (BX - 0.004, BY1 + 0.002, z), 0.0030, 0.0040, UP)
        for k in range(41):
            x = -0.760 + 0.038 * k
            ridge(g, (x, BY1 + 0.0040, zi + 0.030), (x, BY1 + 0.0040, BZ1 + 0.004), 0.0030, 0.0040, UP)


def rack_mag(g, x, y, z, flip=False):
    """Sepette yan yatmış 20'lik şarjör (boyu x'te): sac kutu, dört kaburga, bir uçta kapak dudağı."""
    s = -1 if flip else 1
    w, h, t = MAG_L, 0.218, 0.052
    y1, y0, x0, x1, tz = y + h, y + h - 0.055, x - w / 2, x + w / 2, t / 2
    for (P, n) in (([(x0, y1, z - tz), (x1, y1, z - tz), (x1, y1, z + tz), (x0, y1, z + tz)], UP), ([(x0, y0, z + tz), (x1, y0, z + tz), (x1, y1, z + tz), (x0, y1, z + tz)], FWD),
                   ([(x0, y0, z - tz), (x1, y0, z - tz), (x1, y1, z - tz), (x0, y1, z - tz)], BACK), ([(x0, y, z - tz), (x0, y, z + tz), (x0, y1, z + tz), (x0, y1, z - tz)], RIGHT),
                   ([(x1, y, z - tz), (x1, y, z + tz), (x1, y1, z + tz), (x1, y1, z - tz)], LEFT)):
        face(g, P, n, J.MAGC, STEEL)
    box(Drop(g, DOWN), (x + s * (w / 2 + 0.004), y1 - 0.030, z), (0.010, 0.068, t + 0.008), J.MAGC, STEEL)
    with g.lvl(2):
        box(Drop(g, DOWN), (x - s * 0.02, y + h + 0.002, z), (0.20, 0.005, 0.014), J.MAGC, STEEL)


def seat_lid(g):
    """Oturak kapağı (açık): çerçeveli sac, arkasında kumaş minder, üç menteşe, iki destek çubuğu; korkulukta sırt yastığı."""
    a = math.radians(9.0)
    M = Tr(0, BY1 + 0.020, BZ1 + 0.040) @ Rx(a)            # yerel y kapak boyunca yukarı, +z öne
    X, Hh = 0.745, 0.375
    with g.at(M):
        panel(g, [(-X, 0.0), (X, 0.0), (X, Hh), (-X, Hh)], Tr(0, 0, 0.004), 0.004, back=False)
        # Çerçeve dudakları
        for y in (0.006, Hh - 0.006):
            box(Drop(g, BACK), (0, y, 0.019), (2 * X, 0.012, 0.032), None, PAINT, bev=0.002)
        for s in (1, -1):
            box(Drop(g, BACK), (s * (X - 0.006), Hh / 2, 0.019), (0.012, Hh - 0.022, 0.032), None, PAINT, bev=0.002)
        with g.lvl(1):
            box(Drop(g, BACK), (0, 0.050, 0.010), (2 * X - 0.05, 0.034, 0.014), None, PAINT, bev=0.004)
            for x in (-0.38, 0.38):
                box(Drop(g, BACK), (x, 0.210, 0.008), (0.030, 0.270, 0.009), None, PAINT, bev=0.003)
        for x in (-0.68, -0.45, -0.22, 0.0, 0.22, 0.45, 0.68):
            rv(g, (x, Hh - 0.022, 0.004), (0, 0, 1), 0.007)
        cushion(g, (0, Hh / 2 + 0.006, -0.028), (2 * X + 0.040, Hh + 0.012, 0.056), bev=0.018)
        # Destek çubukları (yanlarda, sepetin ön köşesine)
    for s in (1, -1):
        p = M @ Vector((s * (X - 0.018), 0.270, 0.036))
        rod(g, tuple(p), (s * 0.728, BY1 + 0.002, -1.050), 0.0088, None, PAINT, ball=0.0125)
    for x in (-0.55, 0.0, 0.55):
        with g.lvl(1):
            hinge(g, (x, BY1 + 0.016, BZ1 + 0.042), 'x', 0.0095, 0.090, 3)
            box(Drop(g, DOWN), (x, BY1 + 0.004, BZ1 + 0.064), (0.080, 0.010, 0.030), None, PAINT, bev=0.002)


RAIL_Y, RAIL_R = 1.990, 0.0165


def handrail(g):
    """Boru korkuluk: ön ayaklardan kıvrılıp arkayı dolanan tek boru, arkada üç yassı dikme, sırt yastığı ve sac arkalığı."""
    x, zf, zr, rb, rc = 0.830, BZ0 - 0.012, -1.452, 0.110, 0.095
    half = [(x, 1.600, zf), (x, RAIL_Y - rb, zf)]
    half += [(x, RAIL_Y - rb + rb * math.sin(t), zf - rb + rb * math.cos(t)) for t in [math.radians(v) for v in (15, 30, 45, 60, 75, 90)]]
    half += [(x, RAIL_Y, zr + rc)]
    half += [(x - rc + rc * math.cos(t), RAIL_Y, zr + rc - rc * math.sin(t)) for t in [math.radians(v) for v in (18, 36, 54, 72, 90)]]
    P = half + [(-a, b, c) for (a, b, c) in reversed(half)]
    tube(g, [Vector(p) for p in P], RAIL_R, None, PAINT, n=12)
    for xx in (-0.540, 0.0, 0.540):
        sweep(g, [Vector((xx, 1.480, BZ1 - 0.008)), Vector((xx, 1.566, BZ1 - 0.009)), Vector((xx, 1.612, BZ1 - 0.040)), Vector((xx, RAIL_Y - 0.012, zr + 0.002))],
              [(-0.006, -0.017), (0.006, -0.017), (0.006, 0.017), (-0.006, 0.017)], None, PAINT, up=(1, 0, 0))
        with g.lvl(1):
            box(g, (xx, RAIL_Y - 0.012, zr + 0.002), (0.050, 0.036, 0.040), None, PAINT, bev=0.008)
        for y in (1.505, 1.545):
            nut(g, (xx, y, BZ1 - 0.0145), (0, 0, -1), 0.015)
    # Sırt yastığı ve sac arkalığı
    panel(g, rrect(-0.660, 1.868, 0.660, RAIL_Y - 0.014, 0.022, 4), Tr(0, 0, zr + 0.026), 0.005)
    cushion(g, (0, 1.930, zr + 0.052), (1.320, 0.118, 0.050), bev=0.016)
    for xx in (-0.600, -0.300, 0.300, 0.600):
        nut(g, (xx, 1.900, zr + 0.021), (0, 0, -1), 0.013)


def toolbox(g):
    """Takım kutusu (sepetin arkasında): kapağı taşan dudaklı, üç mandal, iki tutamak; altında motor güvertesine üç ayak."""
    X, z0, z1, y0, y1 = 0.510, BZ1 - 0.012, -1.566, 1.212, 1.500
    box(Split(Drop(g, FWD), 50), (0, (y0 + y1) / 2, (z0 + z1) / 2), (2 * X, y1 - y0, z0 - z1), None, PAINT, bev=0.010)
    box(Split(Drop(g, FWD), 50), (0, y1 + 0.010, (z0 + z1) / 2 - 0.004), (2 * X + 0.016, 0.024, z0 - z1 + 0.014), None, PAINT, bev=0.004)
    with g.lvl(1):
        for x in (-0.36, 0.0, 0.36):
            box(Drop(g, FWD), (x, y1 - 0.012, z1 - 0.010), (0.058, 0.040, 0.012), None, PAINT, bev=0.002)
            cylp(g, (x - 0.032, y1 + 0.006, z1 - 0.014), (x + 0.032, y1 + 0.006, z1 - 0.014), 0.0075, None, PAINT, n=8)
            for dx in (-0.019, 0.019):
                rv(g, (x + dx, y1 - 0.020, z1 - 0.016), (0, 0, -1), 0.0055, lvl=2)
        # Yan dikiş ve alt dudak
        box(g, (0, y0 - 0.002, (z0 + z1) / 2), (2 * X - 0.02, 0.010, z0 - z1 + 0.006), None, PAINT, bev=0.003)
    for x in (-0.230, 0.230):
        u_handle(g, (x, y1 + 0.022, z0 - 0.042), (1, 0, 0), (0, 1, 0.35), 0.090, 0.022, 0.0048)
        for dx in (-0.045, 0.045):
            rv(g, (x + dx, y1 + 0.022, z0 - 0.042), (0, 1, 0), 0.0095)
    # Ayaklar
    for x in (-0.465, 0.0, 0.465):
        dM = H.deck_M(x, -1.480)
        p = dM @ Vector((0, 0, 0))
        n = dM.to_3x3() @ Vector((0, 0, 1))
        with g.lvl(1):
            sweep(g, [Vector((x * 1.02, y0 + 0.002, -1.535)), Vector((x, y0 - 0.060, -1.525)), p + n * 0.004], [(-0.004, -0.015), (0.004, -0.015), (0.004, 0.015), (-0.004, 0.015)], None, PAINT, up=(1, 0, 0))
            with g.at(basis(p, n, (0, 0, 1))):
                prism(Drop(g, BACK), rrect(-0.026, -0.036, 0.026, 0.022, 0.006, 2), 0.0, 0.007, 'xy', None, PAINT)
        with g.at(basis(p, n, (0, 0, 1))):
            nut(g, (0, -0.022, 0.007), (0, 0, 1), 0.015)


def intake_screens(g):
    """Sepetin altında, motor güvertesinin iki yanında tel kafesli hava ağızları ve eğik destek kolları."""
    dy = lambda z: H.DK1[1] + (H.DK0[1] - H.DK1[1]) * (z - H.DK1[0]) / (H.DK0[0] - H.DK1[0])
    for s in (1, -1):
        with g.at(Sc(s, 1, 1)):
            z0, z1 = -0.990, -1.345
            P = [(z0, dy(z0) + 0.004), (z0, 1.232), (z1, 1.232), (z1, dy(z1) + 0.004)]
            flat(g, [P], H.side_M(0.604), True)
            flat(g, [P], H.side_M(0.601), False, lvl=1)
            with g.lvl(2):
                for k in range(1, 18):
                    zz = z0 + (z1 - z0) * k / 18
                    ridge(g, (0.6045, dy(zz) + 0.006, zz), (0.6045, 1.230, zz), 0.0018, 0.0016, LEFT)
                for k in range(1, 15):
                    yy = 1.232 - 0.0195 * k
                    ze = z1 if yy > dy(z1) + 0.006 else z1 + (z0 - z1) * (dy(z1) + 0.006 - yy) / (dy(z1) - dy(z0) + 1e-9)
                    if yy > min(dy(z0), dy(z1)) + 0.010 and abs(ze - z0) > 0.02:
                        ridge(g, (0.6050, yy, z0), (0.6050, yy, ze), 0.0018, 0.0016, LEFT)
            with g.lvl(1):
                for (a, b) in zip(P, P[1:] + P[:1]):
                    bar_ = [Vector((0.6035, a[1], a[0])), Vector((0.6035, b[1], b[0]))]
                    sweep(g, bar_, [(-0.007, -0.005), (0.007, -0.005), (0.007, 0.005), (-0.007, 0.005)], None, PAINT, up=(1, 0, 0) if abs(a[0] - b[0]) > 0.01 else (0, 0, 1))
                # Eğik kollar: sepetin alt arka kenarından güverteye
                for (za, zb) in ((-1.380, -1.270), (-1.200, -1.070)):
                    p, q = Vector((0.618, 1.236, za)), Vector((0.625, dy(zb) + 0.010, zb))
                    sweep(g, [p, q], [(-0.004, -0.014), (0.004, -0.014), (0.004, 0.014), (-0.004, 0.014)], None, PAINT, up=(1, 0, 0))
    # Güvertenin üstünden sepetin altına ulaşan ön eşik
    box(Drop(g, UP), (0, 1.226, Z_COMP - 0.016), (1.20, 0.018, 0.030), None, PAINT, bev=0.003, lvl=1)


def side_straps(g):
    """Teknenin yanında dikey ek bantları ve perçinleri (kullanıcı görseli 1 ve 3'te dikey ekler; yerleri tahmin)."""
    for s in (1, -1):
        with g.at(Sc(s, 1, 1)):
            for (z, y0, y1) in ((1.40, 0.560, 0.862), (0.450, 0.500, 0.905), (-0.120, 0.640, 0.905), (-0.500, 0.500, 0.880), (-1.340, 0.560, 0.840)):
                with g.lvl(1):
                    box(Drop(g, RIGHT), (HULL_X + 0.002, (y0 + y1) / 2, z), (0.006, y1 - y0, 0.050), None, PAINT)
                n = max(3, int((y1 - y0) / 0.075))
                for k in range(n):
                    flush(g, (HULL_X + 0.005, y0 + 0.025 + (y1 - y0 - 0.05) * k / (n - 1), z), (1, 0, 0))
            for k in range(26):
                z = 1.62 - 0.125 * k
                if min(abs(z - v) for v in (1.40, 0.45, -0.12, -0.50, -1.34)) > 0.045 and not -0.36 < z < -0.33:
                    yy = min(0.915, (H.fender_y(z) if z > 0.55 else H.rear_fender_y(z) if z < -0.34 else 0.930) - 0.030)
                    flush(g, (HULL_X, yy, z), (1, 0, 0))


# ================================================================ mesnet (base'deki yatak + yaw)
TT = 1.346             # dönen tablanın üstü
CI0, CI1 = 0.190, 0.200                # iç yanak (|x|)
CO0, CO1 = 0.400, 0.410                # dış yanak


def base_ring(g):
    lathe_s(g, (0, 0, 0), 'y', [(0.452, DECK_Y), (0.452, DECK_Y + 0.010), (0.446, DECK_Y + 0.014), (0.420, DECK_Y + 0.016), (0.416, DECK_Y + 0.020), (0.416, DECK_Y + 0.044),
                                (0.398, DECK_Y + 0.048)], 'prof', None, PAINT, n=48, sectors=6)
    nut_ring(g, (0, DECK_Y + 0.0145, 0), (0, 1, 0), 0.434, 24, 0.017)


def turntable(g):
    """Dönen tabla: pahlı kenar, baklava sac üst, kenarda cıvatalar; arka solda dönüş kilidi, arka sağda sıkma kolu."""
    lathe_s(g, (0, 0, 0), 'y', [(0.392, 1.303), (0.408, 1.305), (0.412, 1.309), (0.412, 1.334), (0.408, 1.339), (0.398, TT)], 'prof', None, PAINT, n=48, sectors=6)
    flat(g, [circle(0, 0, 0.3985, 48)], up_M(TT), False, pat=P_TREAD)
    for k in range(20):
        a = 2 * math.pi * k / 20 + 0.08
        nut(g, (0.380 * math.sin(a), TT, 0.380 * math.cos(a)), (0, 1, 0), 0.014)
    # Kilit gövdeleri (tablanın kenarını kavrar)
    for (ang, kn) in ((math.radians(141), 0), (math.radians(-139), 1)):
        with g.at(Ry(ang)):
            prism(Split(g, 50), [(0.356, TT), (0.356, TT + 0.026), (0.400, TT + 0.040), (0.446, TT + 0.030), (0.456, TT), (0.456, 1.296), (0.424, 1.288), (0.424, 1.330), (0.414, TT)],
                  -0.028, 0.028, 'zy', None, PAINT, bev=0.004)
            with g.lvl(1):
                if kn:
                    cylp(g, (0, TT + 0.034, 0.410), (0, TT + 0.074, 0.410), 0.010, SM, STEEL, n=10)
                    knob_ = J.knob
                    knob_(g, (0, TT + 0.070, 0.410), (0, 1, 0), 0.026, 0.018, SM, STEEL)
                else:
                    cylp(g, (-0.044, TT + 0.012, 0.420), (0.052, TT + 0.012, 0.420), 0.0095, SM, STEEL, n=10)
                    lever(g, (0.050, TT + 0.012, 0.420), (0.064, TT + 0.078, 0.440), 0.0058, knob=0.011)
            for x in (-0.016, 0.016):
                nut(g, (x, TT + 0.032, 0.374), (0, 1, 0.32), 0.012)


def cheek_poly():
    P = [(-0.150, TT), (-0.150, 1.580), (-0.104, 1.790), (-0.082, 1.846), (-0.048, 1.884), (-0.008, 1.900), (0.040, 1.902)]
    P += [(TZ + 0.062 * math.cos(t), TY + 0.062 * math.sin(t)) for t in [math.radians(v) for v in (190, 165, 140, 115, 90, 65, 40, 15, -10, -32)]]
    P += [(0.196, 1.868), (0.236, 1.846), (0.272, 1.812), (0.290, 1.770), (0.295, 1.730), (0.295, TT)]
    return P


CHEEK = cheek_poly()


def cheeks(g):
    """Dört yanak: dıştakilerde dış yüzde kenar dudağı, iki dikey kaburga, muylunun altında perçinli yarım daire takviye, kapak ve kilit kolu."""
    c = (0, TY, TZ)
    for s in (1, -1):
        with g.at(Sc(s, 1, 1)):
            # Dış yanak
            plate(Split(g, 50), CHEEK, [], CO0, CO1, 'zy', None, PAINT, bev=0.0015)
            with g.lvl(1):
                J.edge(g, CHEEK[::-1], CO1 - 0.001, CO1 + 0.012, 0.006, lvl=1)
                for (z, y1) in ((0.165, 1.765), (-0.020, 1.800)):
                    box(Drop(g, RIGHT), (CO1 + 0.006, (TT + 0.02 + y1) / 2, z), (0.013, y1 - TT - 0.02, 0.014), None, PAINT, bev=0.004)
                D = [(TZ + 0.112 * math.cos(t), TY + 0.112 * math.sin(t)) for t in [math.radians(v) for v in range(200, 341, 14)]]
                prism(Drop(g, RIGHT), D + [(TZ + 0.050, TY - 0.018), (TZ - 0.050, TY - 0.018)], CO1 - 0.001, CO1 + 0.005, 'zy', None, PAINT)
            for k in range(7):
                t = math.radians(208 + 124 * k / 6)
                rv(g, (CO1 + 0.005, TY + 0.096 * math.sin(t), TZ + 0.096 * math.cos(t)), (1, 0, 0), 0.0072)
            lathe_o(g, c, 'x', [(0.050, CO1), (0.050, CO1 + 0.016), (0.044, CO1 + 0.022), (0.031, CO1 + 0.024), (0.031, CO1 + 0.034), (0.026, CO1 + 0.040), (0.0, CO1 + 0.041)], 'prof',
                    None, PAINT, n=20)
            nut_ring(g, (CO1 + 0.0225, TY, TZ), (1, 0, 0), 0.0385, 6, 0.0105, a0=0.4)
            # Kapağın kilit kolu: aşağı sarkan yassı kol, ucunda topuz
            with g.lvl(1):
                xk = CO1 + 0.044
                hexa(g, [(xk - 0.005, 1.788, TZ - 0.009), (xk + 0.005, 1.788, TZ - 0.009), (xk + 0.005, 1.788, TZ + 0.009), (xk - 0.005, 1.788, TZ + 0.009),
                         (xk - 0.005, TY, TZ - 0.014), (xk + 0.005, TY, TZ - 0.014), (xk + 0.005, TY, TZ + 0.014), (xk - 0.005, TY, TZ + 0.014)], None, PAINT, bev=0.002)
                sphere(g, (xk, 1.776, TZ), 0.0165, SM, STEEL, n=12, m=8)
            g.oil.append((wpt(g, (CO1 + 0.03, TY, TZ)), 0.07))
            # İç yanak
            plate(Split(g, 50), CHEEK, [], CI0, CI1, 'zy', None, PAINT, bev=0.0015)
            lathe_o(g, c, 'x', [(0.046, CI0), (0.046, CI0 - 0.010), (0.040, CI0 - 0.014), (0.021, CI0 - 0.014)], 'prof-', None, PAINT, n=18)
            with g.lvl(1):
                box(Drop(g, LEFT), (CI0 - 0.005, 1.555, 0.175), (0.011, 0.380, 0.014), None, PAINT, bev=0.004)
            # Tabana köşebentler
            for (xa, sg) in ((CO1, 1), (CI0, -1)):
                with g.lvl(1):
                    box(Drop(g, DOWN), (xa + sg * 0.014, TT + 0.005, 0.072), (0.030, 0.010, 0.420 if sg > 0 else 0.400), None, PAINT, bev=0.002)
                for k in range(5):
                    zz = -0.110 + 0.090 * k
                    if math.hypot(xa + sg * 0.018, zz) < 0.44:
                        nut(g, (xa + sg * 0.018, TT + 0.010, zz), (0, 1, 0), 0.0145)


def cross_members(g):
    """Yanakları bağlayan ön levha, yükseliş mili ve pinyonları, ortadaki dişli kutusu."""
    P = [(-CO1, TT), (CO1, TT), (CO1, 1.452), (CI1 + 0.02, 1.452), (CI1, 1.476), (-CI1, 1.476), (-CI1 - 0.02, 1.452), (-CO1, 1.452)]
    panel(g, P, Tr(0, 0, 0.303), 0.008)
    for x in (-0.36, -0.24, -0.14, 0.14, 0.24, 0.36):
        nut(g, (x, 1.420, 0.303), (0, 0, 1), 0.016)
    py, pz = TY + PIN_R * math.sin(math.radians(PIN_A)), TZ - PIN_R * math.cos(math.radians(PIN_A))
    cylp(g, (-CO0, py, pz), (CO0, py, pz), 0.0115, SM, STEEL, n=12)
    for sx in (1, -1):
        x = sx * GX + 0.0195
        gear_ring(g, (x, py, pz), 'x', 0.0215, 0.030, 14, 0.006, SM, STEEL, inner=0.010, lvl=1)
        with g.lvl(1):
            cylp(g, (x - 0.040, py, pz), (x - 0.018, py, pz), 0.019, None, PAINT, n=12)
        for xe in (CI1, CO0):
            q = sx * xe
            d = 1 if (xe == CI1) == (sx > 0) else -1
            lathe_o(g, (0, py, pz), 'x', [(0.026, q), (0.026, q + d * 0.012), (0.012, q + d * 0.014)], 'prof' if d > 0 else 'prof-', None, PAINT, n=14, lvl=1)
    # Dönüş dişlisi kutusu: iç yanaklar arasında, tabanda
    box(Drop(g, DOWN), (0, TT + 0.060, 0.170), (0.240, 0.120, 0.180), None, PAINT, bev=0.010)
    with g.lvl(1):
        lathe_o(g, (0, TT + 0.120, 0.170), 'y', [(0.062, 0.0), (0.060, 0.010), (0.040, 0.014), (0.0, 0.016)], 'prof', None, PAINT, n=18)
        tag(g, (0, TT + 0.062, 0.080), (0, 0, -1), (0, 1, 0), 0.080, 0.042, lvl=1)
    nut_ring(g, (0, TT + 0.131, 0.170), (0, 1, 0), 0.050, 6, 0.011)
    for x in (-0.100, 0.100):
        for y in (0.024, 0.098):
            nut(g, (x, TT + y, 0.080), (0, 0, -1), 0.012)
    g.oil.append(((0.0, TT + 0.06, 0.17), 0.10))


def elevation_gear(g):
    """Yükseliş: sağ iç yanağın iç yüzünde döküm dişli kutusu, arkada nişancının sağ elindeki dik çark (topuzlu)."""
    py, pz = TY + PIN_R * math.sin(math.radians(PIN_A)), TZ - PIN_R * math.cos(math.radians(PIN_A))
    x0, x1 = -0.172, -0.140
    prism(Split(g, 50), J.hulln([(-0.305, 1.950, 0.046), (-0.150, 1.800, 0.052), (-0.060, 1.690, 0.048)], 20), x0, x1, 'zy', None, PAINT, bev=0.005)
    prism(Split(g, 50), J.hulln([(-0.060, 1.690, 0.042), (pz, py, 0.038)], 20), x0 - 0.004, x1 - 0.004, 'zy', None, PAINT, bev=0.004)
    with g.lvl(1):
        lathe_o(g, (0, 1.950, -0.305), 'x', [(0.036, x1), (0.034, x1 + 0.012), (0.018, x1 + 0.016), (0.0, x1 + 0.017)], 'prof', None, PAINT, n=16)
        for (z, y) in ((-0.050, 1.700), (-0.150, 1.800)):
            lathe_o(g, (0, y, z), 'x', [(0.030, x1), (0.028, x1 + 0.008), (0.0, x1 + 0.010)], 'prof', None, PAINT, n=14)
        for (z, y) in ((-0.080, 1.640), (-0.010, 1.720)):
            cylp(g, (x0 - 0.018, y, z), (x0 + 0.002, y, z), 0.013, None, PAINT, n=10)
    for (z, y) in ((-0.345, 1.950), (-0.305, 1.990), (-0.265, 1.950), (-0.215, 1.905), (-0.120, 1.840), (-0.185, 1.765), (-0.260, 1.862), (0.010, 1.655), (0.090, 1.660)):
        nut(g, (x1 + (0.0 if z < -0.02 else -0.004), y, z), (1, 0, 0), 0.0105)
    ax = Vector((-0.985, 0.0, -0.174)).normalized()
    c = Vector((-0.206, 1.950, -0.322))
    cylp(g, (x0 + 0.004, 1.950, -0.305), tuple(c), 0.013, SM, STEEL, n=12)
    handwheel(g, tuple(c), tuple(ax), 0.118, spokes=4, rim=0.0125, hub=0.030, handle=False, col=H.SM, cls=STEEL)
    M = Tr(*c) @ frame(ax)
    with g.at(M):
        a = math.radians(-35)
        cylp(g, (0.112 * math.cos(a), 0.112 * math.sin(a), 0.004), (0.112 * math.cos(a), 0.112 * math.sin(a), 0.030), 0.007, SM, STEEL, n=8, lvl=1)
        sphere(g, (0.112 * math.cos(a), 0.112 * math.sin(a), 0.040), 0.0175, SM, STEEL, n=12, m=8)
    g.oil.append(((-0.16, 1.80, -0.15), 0.08))


def traverse_gear(g):
    """Dönüş: tablanın sol arkasından eğik sütun, üstünde yatık direksiyon gibi çark ve topuzu."""
    b, t = Vector((0.176, TT, -0.232)), Vector((0.158, 1.628, -0.296))
    d = (t - b).normalized()
    box(Drop(g, DOWN), (0.176, TT + 0.034, -0.226), (0.092, 0.068, 0.096), None, PAINT, bev=0.010)
    with g.at(look(tuple(b), tuple(t))[0]):
        L = (t - b).length
        lathe_o(g, (0, 0, 0), 'z', [(0.034, 0.060), (0.032, 0.078), (0.018, 0.092), (0.0155, L - 0.020), (0.019, L - 0.016), (0.019, L - 0.002)], 'prof', None, PAINT, n=14)
        handwheel(g, (0, 0, L + 0.004), 'z', 0.098, spokes=3, rim=0.0100, hub=0.026, handle=False, col=H.SM, cls=STEEL)
        cylp(g, (0, 0.092, L + 0.004), (0, 0.092, L + 0.030), 0.0065, SM, STEEL, n=8, lvl=1)
        sphere(g, (0, 0.092, L + 0.040), 0.0175, BLACK_C, BLACK, n=12, m=8)
    for (x, z) in ((0.140, -0.190), (0.212, -0.190), (0.140, -0.262), (0.212, -0.262)):
        nut(g, (x, TT + 0.068, z), (0, 1, 0), 0.012)
    g.oil.append((tuple(b), 0.07))


def gunner_seat(g):
    """Nişancı oturağı: önde kapanan U biçimli boru çerçeve, kumaş minder, kavisli sırtlık, tablaya ayak ve kelepçe."""
    r, x = 0.0155, 0.100
    P = [(x, 1.852, -0.862), (x, 1.560, -0.742), (x, 1.500, -0.712), (x, 1.462, -0.672), (x, 1.450, -0.620), (x, 1.450, -0.250), (x * 0.94, 1.450, -0.222), (x * 0.72, 1.450, -0.206)]
    path = P + [(-a, b, c) for (a, b, c) in reversed(P)]
    tube(g, [Vector(p) for p in path], r, None, PAINT, n=12)
    # Kelepçe ve ayak: çerçevenin önü tablaya, arkası kenara
    box(g, (0, 1.450, -0.206), (0.058, 0.046, 0.046), None, PAINT, bev=0.006)
    prism(Split(g, 50), [(-0.226, 1.430), (-0.186, 1.430), (-0.170, TT), (-0.242, TT)], -0.020, 0.020, 'zy', None, PAINT)
    for s in (1, -1):
        with g.lvl(1):
            box(Drop(g, DOWN), (s * 0.052, TT + 0.045, -0.372), (0.036, 0.088, 0.010), None, PAINT, bev=0.002)
        nut(g, (s * 0.022, 1.450, -0.182), (0, 0, 1), 0.013)
    box(g, (0, 1.436, -0.372), (0.226, 0.012, 0.034), None, PAINT, bev=0.002, lvl=1)
    cylp(g, (-x, 1.450, -0.560), (x, 1.450, -0.560), 0.011, None, PAINT, n=10, lvl=1)
    cylp(g, (-x, 1.700, -0.800), (x, 1.700, -0.800), 0.011, None, PAINT, n=10, lvl=1)
    # Oturma minderi: sac tabla üstünde
    box(g, (0, 1.470, -0.545), (0.330, 0.006, 0.250), None, PAINT, bev=0.002)
    cushion(g, (0, 1.503, -0.548), (0.345, 0.062, 0.262), bev=0.022)
    # Kavisli sırtlık: sac ve minder (uçları öne kıvrık)
    M = Tr(0, 1.822, -0.850) @ Rx(-math.radians(22))
    for (t0, t1, h, col, cls, w) in ((-0.004, 0.002, 0.100, None, PAINT, 0.225), (0.002, 0.046, 0.108, CLOTH_C, CANVAS, 0.230)):
        n = 10
        A, B = [], []
        for k in range(n + 1):
            u = -1 + 2 * k / n
            cz = 0.055 * abs(u) ** 2.2
            tx = math.atan2(0.055 * 2.2 * abs(u) ** 1.2 * (1 if u > 0 else -1), w)
            nn = Vector((-math.sin(tx), math.cos(tx)))
            p = Vector((u * w, cz))
            A.append(p + nn * t0)
            B.append(p + nn * t1)
        loop = [(p.x, p.y) for p in A] + [(p.x, p.y) for p in reversed(B)]
        with g.at(M):
            prism(Split(g, 50), [(a, b) for (a, b) in loop], -h / 2, h / 2, 'xz', col, cls, bev=0.0 if cls == PAINT else 0.012, seg=2)
    for s in (1, -1):
        nut(g, (s * x, 1.846, -0.880), (0, 0.3, -1), 0.014)


# ---------------------------------------------------------------- kalkan
SK = 1.850                             # kırım yüksekliği
S0, S1 = (0.443, SK, 0.780), (0.780, SK, 0.470)
ST0 = (0.443, 2.425, 0.690)
SB0 = (0.443, 1.420, 0.600)
SH_T = 0.008
CK, CT_, CB_ = (0.170, SK, 0.780), (0.170, 2.425, 0.690), (0.170, 1.420, 0.600)


def shield_frame(o, a, b, up):
    """Kalkan yüzünün çerçevesi: yerel u a→b (yatay kenar), v yüz boyunca yukarı, +z öne. up: yüzün içinde yukarıdaki bir nokta."""
    o, u = Vector(o), (Vector(b) - Vector(a)).normalized()
    w = Vector(up) - o
    v = (w - u * w.dot(u)).normalized()
    if v.y < 0:
        v = -v
    return plane_M(o, u, v)


def fproj(M, P3):
    """Önden görünüşteki (x, y) noktalarını yüzün düzlemine izdüşürüp yerel (u, v) verir."""
    o = M.to_translation()
    n = M.to_3x3() @ Vector((0, 0, 1))
    Mi = M.inverted()
    out = []
    for (x, y) in P3:
        z = o.z - (n.x * (x - o.x) + n.y * (y - o.y)) / n.z
        q = Mi @ Vector((x, y, z))
        out.append((q.x, q.y))
    return out


def rounded(P, R):
    return J.fillet_poly(P, R, 4)


def shield(g):
    """Üç parçalı kalkan: ortada nişan çentikli dar levha, iki yanda geriye açılı geniş levhalar; hepsi y 1,85'te kırık (üst kısım menteşe
    bloklarıyla katlanır), yan levhalarda menteşeli küçük kapak ve T kollu mandal; arkada yanaklara giden çubuklar."""
    for s in (1, -1):
        with g.at(Sc(s, 1, 1)):
            Mu = shield_frame(S0, S0, S1, ST0)
            Ml = shield_frame(S0, S0, S1, SB0)
            up = rounded(fproj(Mu, [(0.443, SK), (0.780, SK), (0.772, 2.535), (0.443, 2.425)]), [0, 0, 0.075, 0.018])
            lo = rounded(fproj(Ml, [(0.443, 1.420), (0.758, 1.420), (0.780, SK), (0.443, SK)]), [0.02, 0.055, 0, 0])
            panel(g, up, Mu, SH_T)
            panel(g, lo, Ml, SH_T)
            weld(g, [Vector(S0) + Vector((0.004, 0, 0.001)), Vector(S1) + Vector((-0.004, 0, 0.001))], 0.0045, (Mu.to_3x3() + Ml.to_3x3()) @ Vector((0, 0, 1)))
            # Menteşe blokları (kırımı saran bükük lamalar)
            for x in (0.500, 0.602, 0.704):
                shield_tab(g, Mu, Ml, x, SK)
            # Kapak: iç kenarda iki menteşe, dışta T kollu mandal
            D = rounded(fproj(Mu, [(0.460, 2.093), (0.676, 2.052), (0.676, 2.360), (0.460, 2.398)]), [0.006, 0.028, 0.028, 0.006])
            with g.at(Mu):
                panel(g, D, Tr(0, 0, 0.0060), 0.006, back=False)
            q = fproj(Mu, [(0.451, 2.170), (0.451, 2.320), (0.654, 2.205)])
            with g.at(Mu):
                a_ = math.atan2(q[1][1] - q[0][1], q[1][0] - q[0][0])
                for (u, v) in q[:2]:
                    with g.at(Tr(u, v, 0.006) @ Rz(a_)):
                        with g.lvl(1):
                            cylp(g, (-0.032, 0, 0), (0.032, 0, 0), 0.0072, None, PAINT, n=10)
                            box(Drop(g, BACK), (0, -0.020, 0.002), (0.056, 0.030, 0.006), None, PAINT, bev=0.0015)
                        for dx in (-0.017, 0.017):
                            rv(g, (dx, -0.024, 0.005), (0, 0, 1), 0.0055)
                u, v = q[2]
                with g.lvl(1):
                    cylp(g, (u, v, 0.006), (u, v, 0.024), 0.0085, SM, STEEL, n=10)
                    with g.at(Tr(u, v, 0.024) @ Rz(0.35)):
                        cylp(g, (-0.030, 0, 0), (0.030, 0, 0), 0.0058, SM, STEEL, n=8)
                    box(Drop(g, BACK), (u + 0.036, v + 0.004, 0.006), (0.020, 0.030, 0.012), None, PAINT, bev=0.002)
            # Çubuklar: yan levhanın arkasından dış yanağın ön kenarına (üstte), alt kısımda yassı kol
            back = lambda M, x, y: M @ Vector((*fproj(M, [(x, y)])[0], -SH_T))
            p = back(Mu, 0.585, 1.945)
            rod(g, tuple(p), (CO1 + 0.010, 1.775, 0.300), 0.0098, None, PAINT, ball=0.015)
            with g.lvl(1):
                with g.at(Tr(*p) @ (Mu.to_3x3().to_4x4())):
                    lathe_o(g, (0, 0, 0), 'z', [(0.026, 0.0), (0.024, -0.007), (0.0, -0.007)], 'prof-', None, PAINT, n=14)
                box(g, (CO1 + 0.004, 1.775, 0.296), (0.020, 0.040, 0.018), None, PAINT, bev=0.003)
            p = back(Ml, 0.520, 1.500)
            with g.lvl(1):
                sweep(g, [Vector((CO1 - 0.004, 1.430, 0.296)), p], [(-0.004, -0.017), (0.004, -0.017), (0.004, 0.017), (-0.004, 0.017)], None, PAINT, up=(0, 1, 0))
            for x in (0.505, 0.535):
                qn = fproj(Ml, [(x, 1.500)])[0]
                with g.at(Ml):
                    nut(g, (qn[0], qn[1], 0.0), (0, 0, 1), 0.015)
            for (x, y) in ((0.585, 1.945), ):
                qn = fproj(Mu, [(x, y)])[0]
                with g.at(Mu):
                    nut(g, (qn[0], qn[1], 0.0), (0, 0, 1), 0.018)
    # Orta levha
    Mu = shield_frame(CK, (0, SK, 0.78), (1, SK, 0.78), CT_)
    Ml = shield_frame(CK, (0, SK, 0.78), (1, SK, 0.78), CB_)
    x, n0, n1 = 0.170, -0.084, 0.008
    up = fproj(Mu, [(-x, SK), (x, SK), (x, 2.413), (x - 0.012, 2.425), (n1 + 0.010, 2.425), (n1, 2.415), (n1, 2.104), (n0, 2.104), (n0, 2.415), (n0 - 0.010, 2.425), (-x + 0.012, 2.425),
                    (-x, 2.413)])
    lo = fproj(Ml, [(-x, 1.420), (x, 1.420), (x, SK), (-x, SK)])
    panel(g, up, Mu, SH_T)
    panel(g, lo, Ml, SH_T)
    weld(g, [Vector((-x + 0.004, SK, 0.781)), Vector((x - 0.004, SK, 0.781))], 0.0045, (0, 0, 1))
    for xx in (-0.074, 0.074):
        shield_tab(g, Mu, Ml, xx, SK, w=0.030)
    for s in (1, -1):
        back = lambda M, a, b: M @ Vector((*fproj(M, [(a, b)])[0], -SH_T))
        with g.lvl(1):
            p = back(Ml, s * 0.110, 1.520)
            sweep(g, [Vector((s * 0.110, 1.440, 0.300)), p], [(-0.004, -0.017), (0.004, -0.017), (0.004, 0.017), (-0.004, 0.017)], None, PAINT, up=(0, 1, 0))
            p2 = back(Ml, s * 0.110, 1.780)
            rod(g, tuple(p2), (s * 0.150, 1.470, 0.292), 0.0085, None, PAINT)
        for y in (1.505, 1.535):
            qn = fproj(Ml, [(s * 0.110, y)])[0]
            with g.at(Ml):
                nut(g, (qn[0], qn[1], 0.0), (0, 0, 1), 0.014)


def shield_tab(g, Mu, Ml, x, y, w=0.026):
    """Kırımı saran menteşe lamı: iki yüzde birer kısa kol, köşede yuvarlak."""
    h = 0.036
    U, L = fproj(Mu, [(x, y)])[0], fproj(Ml, [(x, y)])[0]
    for (M, c, sg) in ((Mu, U, 1), (Ml, L, -1)):
        with g.at(M @ Tr(c[0], c[1], 0)):
            P = [(-w, 0.0), (w, 0.0), (w, sg * (h - 0.010)), (w - 0.010, sg * h), (-w + 0.010, sg * h), (-w, sg * (h - 0.010))]
            panel(g, P, Tr(0, 0, 0.0090), 0.0090, back=False)
            nut(g, (0, sg * 0.018, 0.0090), (0, 0, 1), 0.013)
    p = Mu @ Vector((U[0], U[1], 0.0045))
    d = (Mu.to_3x3() @ Vector((1, 0, 0)))
    cylp(g, tuple(p - d * w), tuple(p + d * w), 0.0062, None, PAINT, n=8, lvl=1)


# ---------------------------------------------------------------- nişangâh
SR = (0.150, 0.040)                    # kızaktaki pim (muyluya göre y, z)
SC = (2.110, -0.265)                   # krankın ekseni (y, z)
HC = (2.252, -0.322)                   # ortadaki gözleme kutusunun ekseni
AX0, AX1 = 0.160, 0.182                # kol levhası (x)
SGT = BOYA


def sight_arm(g):
    """Sol iç yanağa bağlı kalın kol (yaw): önü yaylı, kenarları dudaklı kutu levha; ortasında cıvatalı mafsal göbeği ve arkaya uzanan çubuk;
    arka ucunda hesaplayıcı nişangâhın gövdesi."""
    P = [(-0.012, 1.900), (-0.028, 1.955), (-0.058, 2.008), (-0.108, 2.052), (-0.168, 2.080), (-0.240, 2.090), (-0.545, 2.090), (-0.545, 1.896), (-0.300, 1.890), (-0.175, 1.855), (-0.140, 1.800),
         (-0.128, 1.745), (-0.024, 1.745), (-0.012, 1.790)]
    plate(Split(g, 50), P, [], AX0, AX1, 'zy', None, PAINT, bev=0.002)
    with g.lvl(1):
        J.edge(g, P[6:] + P[:7], AX0 - 0.006, AX1 + 0.006, 0.006, lvl=1)
        for (y, z) in ((1.775, -0.050), (1.775, -0.105), (1.850, -0.060)):
            cylp(g, (AX1 - 0.001, y, z), (CI0 + 0.001, y, z), 0.014, None, PAINT, n=10)
    for (y, z) in ((1.775, -0.050), (1.775, -0.105), (1.850, -0.060)):
        nut(g, (AX0, y, z), (-1, 0, 0), 0.018, lvl=1)
    # Mafsal göbeği (dış yüzde): tırtıllı kapak, T kol, arkaya çubuk
    y, z = 2.000, -0.228
    lathe_o(g, (0, y, z), 'x', [(0.047, AX1), (0.047, AX1 + 0.010), (0.041, AX1 + 0.013), (0.026, AX1 + 0.014), (0.026, AX1 + 0.026), (0.018, AX1 + 0.031), (0.0, AX1 + 0.032)], 'prof',
            None, PAINT, n=20)
    nut_ring(g, (AX1 + 0.0130, y, z), (1, 0, 0), 0.0350, 8, 0.0105)
    with g.lvl(1):
        cylp(g, (AX1 + 0.022, y - 0.040, z), (AX1 + 0.022, y + 0.044, z), 0.0062, SM, STEEL, n=8)
        cylp(g, (AX1 + 0.020, y, z - 0.020), (AX1 + 0.020, y - 0.012, z - 0.300), 0.0050, SM, STEEL, n=8)
        cylp(g, (AX1 + 0.020, y, z - 0.024), (AX1 + 0.020, y - 0.001, z - 0.060), 0.0090, None, PAINT, n=8)
        box(g, (AX1 + 0.012, y - 0.012, z - 0.300), (0.030, 0.026, 0.020), None, PAINT, bev=0.003)
    for (yy, zz) in ((2.062, -0.330), (2.062, -0.430), (1.920, -0.330), (1.920, -0.430), (2.062, -0.130)):
        nut(g, (AX1, yy, zz), (1, 0, 0), 0.012)
    # Krank yatağı: kolun üst kenarında
    prism(Split(g, 50), J.hulln([(SC[1], SC[0], 0.027), (SC[1] - 0.040, 2.080, 0.012), (SC[1] + 0.040, 2.080, 0.012)], 18), AX0 - 0.002, AX1 + 0.002, 'zy', None, PAINT, bev=0.002)
    lathe_o(g, (0, SC[0], SC[1]), 'x', [(0.020, AX1 + 0.002), (0.019, AX1 + 0.010), (0.0, AX1 + 0.012)], 'prof', None, PAINT, n=14, lvl=1)


def sight_head(g):
    """Hesaplayıcı nişangâhın gövdesi (yaw): dik tutucu, yatay dürbün gövdesi ve lastik göz siperi, yanında küçük arayıcı, hız ve yön tamburları,
    sol arkada dikey dişli kutusu (tırtıklı halka, kubbe); sağda büyük yuvarlak kapak; ortaya uzanan enine boru."""
    # Tutucu: kolun arka ucunda dik levha ve alt kutu
    box(g, (0.185, 2.080, -0.560), (0.052, 0.330, 0.036), None, PAINT, bev=0.004)
    box(g, (0.205, 2.185, -0.505), (0.062, 0.078, 0.230), None, PAINT, bev=0.008)
    with g.lvl(1):
        for (y, z) in ((1.950, -0.579), (2.030, -0.579), (2.110, -0.579)):
            for x in (0.170, 0.200):
                nut(g, (x, y, z), (0, 0, -1), 0.011, lvl=2)
        # kutunun üst ve yan kabartmaları
        box(g, (0.205, 2.226, -0.500), (0.044, 0.010, 0.190), None, PAINT, bev=0.003)
        box(g, (0.238, 2.185, -0.470), (0.010, 0.056, 0.110), None, PAINT, bev=0.003)
        box(g, (0.205, 2.185, -0.386), (0.074, 0.088, 0.018), None, PAINT, bev=0.004)
    # Ana dürbün: önde mercek, arkada göz siperi
    x, y = 0.232, 2.186
    lathe_o(g, (0.205, y, 0), 'z', [(0.0, -0.352), (0.022, -0.3525), (0.024, -0.3510)], 'prof-', LENS, GLASS, n=16)
    lathe_o(g, (0.205, y, 0), 'z', [(0.024, -0.3500), (0.0285, -0.3480), (0.0300, -0.3510), (0.0300, -0.3760), (0.0265, -0.3790)], 'prof-', J.SGT, BLACK, n=18)
    lathe_o(g, (0.205, y, 0), 'z', [(0.0270, -0.6180), (0.0270, -0.6500), (0.0200, -0.6540), (0.0200, -0.6780), (0.0265, -0.6900), (0.0290, -0.7060), (0.0240, -0.7080), (0.0190, -0.6960)],
            'prof-', J.SGT, RUBBER, n=18)
    # Küçük arayıcı ve ince çubuklar (dış yanda)
    xs = 0.262
    cylp(g, (xs, 2.232, -0.460), (xs, 2.232, -0.625), 0.0105, J.SGT, BLACK, n=12, lvl=1)
    cylp(g, (xs, 2.232, -0.455), (xs, 2.232, -0.478), 0.0140, None, PAINT, n=12, lvl=1)
    cylp(g, (xs, 2.232, -0.606), (xs, 2.232, -0.632), 0.0140, None, PAINT, n=12, lvl=1)
    cylp(g, (xs - 0.006, 2.150, -0.455), (xs - 0.006, 2.150, -0.600), 0.0075, SM, STEEL, n=8, lvl=1)
    # Hız ve yön tamburları: üstte dikey düğme, yanda çiçek biçimli ayar başlığı
    lathe_o(g, (0.200, 0, -0.455), 'y', [(0.021, 2.228), (0.021, 2.262), (0.0185, 2.266), (0.0185, 2.296), (0.0160, 2.300), (0.0, 2.301)], 'prof', None, PAINT, n=16)
    with g.lvl(1):
        cyl(g, (0.200, 2.272, -0.455), 0.0215, 0.012, 'y', SM, STEEL, n=16, pat=P_KNURL)
        cylp(g, (0.200, 2.300, -0.455), (0.200, 2.316, -0.455), 0.0065, SM, STEEL, n=8)
    J.knob(g, (0.236, 2.214, -0.560), (1, 0, 0), 0.0260, 0.018, SM, STEEL)
    nut_ring(g, (0.2545, 2.214, -0.560), (1, 0, 0), 0.0165, 6, 0.0075)
    # Üst kapak: arkaya eğimli
    prism(Split(g, 50), [(-0.500, 2.228), (-0.500, 2.262), (-0.560, 2.262), (-0.640, 2.226), (-0.640, 2.216)], 0.176, 0.222, 'zy', None, PAINT, bev=0.002, lvl=1)
    # Sol arkada dişli kutusu ve kubbe (dikey yığın): şarjörün 95°'de süpürdüğü yerin arkasında
    vx, vz = 0.330, -0.652
    box(g, (0.262, 2.165, -0.628), (0.120, 0.050, 0.044), None, PAINT, bev=0.005)
    box(g, (vx, 1.965, vz), (0.092, 0.132, 0.104), None, PAINT, bev=0.010)
    prism(Split(g, 50), [(vx - 0.036, vz - 0.044), (vx + 0.036, vz - 0.044), (vx + 0.030, vz + 0.044), (vx - 0.030, vz + 0.044)], 1.888, 1.902, 'xz', None, PAINT)
    lathe_s(g, (vx, 0, vz), 'y', [(0.058, 2.026), (0.072, 2.032), (0.074, 2.050), (0.068, 2.058), (0.066, 2.076), (0.056, 2.082), (0.028, 2.084), (0.026, 2.128)], 'prof', None, PAINT, n=24, sectors=3)
    cyl(g, (vx, 2.145, vz), 0.0445, 0.034, 'y', SM, STEEL, n=24, pat=P_KNURL, bev=0.003)
    lathe_o(g, (vx, 0, vz), 'y', [(0.037, 2.162), (0.036, 2.184), (0.030, 2.208), (0.018, 2.224), (0.0, 2.229)], 'prof', SM, STEEL, n=20)
    with g.lvl(1):
        cylp(g, (vx, 2.226, vz), (vx, 2.246, vz), 0.0070, SM, STEEL, n=8)
        sphere(g, (vx, 2.250, vz), 0.0105, SM, STEEL, n=10, m=6)
        # yanda iki silindirik gövde ve kablo
        cylp(g, (vx + 0.040, 1.975, vz - 0.020), (vx + 0.082, 1.975, vz - 0.020), 0.0230, None, PAINT, n=14)
        cylp(g, (vx + 0.080, 1.975, vz - 0.020), (vx + 0.092, 1.975, vz - 0.020), 0.0170, SM, STEEL, n=14, pat=P_KNURL)
        cylp(g, (vx, 1.950, vz - 0.050), (vx, 1.950, vz - 0.092), 0.0200, None, PAINT, n=14)
        cable(g, (vx - 0.030, 1.920, vz + 0.050), (AX1 + 0.010, 1.912, -0.470), 0.030, 0.0055, BLACK_C, RUBBER, n=6, steps=8)
    nut_ring(g, (vx, 2.0585, vz), (0, 1, 0), 0.0665, 8, 0.0095)
    for z in (-0.034, 0.034):
        for yy in (1.920, 2.010):
            nut(g, (vx + 0.046, yy, vz + z), (1, 0, 0), 0.0105)
    # Sağda büyük yuvarlak kapak ve kaburgalı döküm ayak
    lathe_o(g, (0, 2.170, -0.575), 'x', [(0.070, 0.176), (0.072, 0.150), (0.068, 0.142), (0.050, 0.139), (0.0, 0.137)], 'prof-', None, PAINT, n=26)
    nut_ring(g, (0.1405, 2.170, -0.575), (-1, 0, 0), 0.058, 8, 0.0100)
    prism(Split(g, 50), [(-0.590, 2.105), (-0.540, 2.105), (-0.552, 1.930), (-0.585, 1.905), (-0.620, 1.930)], 0.146, 0.164, 'zy', None, PAINT, bev=0.003)
    with g.lvl(1):
        for k in range(3):
            y0 = 2.080 - 0.050 * k
            prism(Drop(g, LEFT), [(-0.602, y0), (-0.545, y0 - 0.012), (-0.545, y0 - 0.020), (-0.602, y0 - 0.008)], 0.138, 0.148, 'zy', None, PAINT)
        cylp(g, (0.150, 1.940, -0.590), (0.150, 1.940, -0.660), 0.0170, None, PAINT, n=12)
    # Enine boru: gözleme kutusunun taşıyıcısı (çubuğun süpürdüğü yerin arkasından geçer)
    cylp(g, (0.150, 2.176, -0.470), (-0.010, 2.176, -0.470), 0.0135, None, PAINT, n=14)
    lathe_o(g, (0, 2.176, -0.470), 'x', [(0.024, 0.150), (0.024, 0.132), (0.014, 0.128)], 'prof-', None, PAINT, n=14, lvl=1)
    with g.lvl(1):
        cylp(g, (0.075, 2.176, -0.478), (0.075, 2.176, -0.560), 0.0125, J.SGT, BLACK, n=12)
        lathe_o(g, (0.075, 2.176, 0), 'z', [(0.0125, -0.555), (0.0190, -0.566), (0.0205, -0.580), (0.0150, -0.581)], 'prof-', J.SGT, RUBBER, n=14)
        box(g, (0.075, 2.176, -0.470), (0.040, 0.042, 0.036), None, PAINT, bev=0.004)
    # Kutunun çatalı
    prism(Split(g, 50), J.hulln([(-0.470, 2.176, 0.022), (HC[1], HC[0], 0.017)], 16), 0.006, 0.016, 'zy', None, PAINT, bev=0.0015)
    prism(Split(g, 50), J.hulln([(-0.470, 2.176, 0.016), (HC[1], HC[0], 0.017)], 16), -0.096, -0.088, 'zy', None, PAINT, bev=0.0015)
    cylp(g, (-0.092, 2.176, -0.470), (-0.005, 2.176, -0.470), 0.0100, None, PAINT, n=12)
    g.oil.append(((vx, 2.09, vz), 0.06))


def face_plates(g):
    """Nişancının önünde iki küçük siper levhası (geriye yatık, arası açık), iç yanaklara çubukla bağlı."""
    v = Vector((0, 0.265, -0.065)).normalized()
    for (xa, xb) in ((0.020, 0.116), (-0.190, -0.094)):
        M = plane_M((0, 2.084, -0.132), (1, 0, 0), tuple(v))
        panel(g, rrect(xa, 0.0, xb, 0.272, 0.012, 3), M, 0.005)
        xm = (xa + xb) / 2
        with g.at(M):
            for y in (0.030, 0.090):
                nut(g, (xm, y, 0.0), (0, 0, 1), 0.012)
            with g.lvl(1):
                box(Drop(g, FWD), (xm, 0.060, -0.012), (0.030, 0.100, 0.014), None, PAINT, bev=0.002)
    for s in (1, -1):
        xm = 0.068 if s > 0 else -0.142
        tube(g, [Vector((xm, 2.140, -0.160)), Vector((xm, 2.050, -0.150)), Vector((xm + s * 0.030, 1.930, -0.100)), Vector((s * (CI0 + 0.002) if s < 0 else CI0 - 0.002, 1.860, -0.030))], 0.0095, None, PAINT,
             n=10)


def sight_linkage(g):
    """Kızakla dönen kol (pitch), kaymadan öteleyen çubuk (lb), krank ve gözleme kutusu (lp)."""
    xl0, xl1 = 0.141, 0.152
    with g.part('pitch'):
        cylp(g, (CI1 + 0.001, 0, 0), (xl0 - 0.004, 0, 0), 0.0165, SM, STEEL, n=14)
        J.eyebar(g, (0.0, 0.0), SR, xl0, xl1, 0.0300, 0.0180, 0.026, bev=0.002)
        nut(g, (xl0 - 0.003, 0, 0), (-1, 0, 0), 0.026, col=SM, cls=STEEL, lvl=1)
        cylp(g, (xl1 + 0.002, SR[0], SR[1]), (0.124, SR[0], SR[1]), 0.0075, SM, STEEL, n=10)
        nut(g, (0.1245, SR[0], SR[1]), (-1, 0, 0), 0.0145, col=SM, cls=STEEL, lvl=1)
    B = Vector((0.133, TY + SR[0], TZ + SR[1]))
    P1 = Vector((0.133, SC[0] + SR[0], SC[1] + SR[1]))
    dch = Vector((0.0, math.sin(math.radians(205)), math.cos(math.radians(205))))         # pimin yolunun kirişi
    la, lb = g.link(tuple(B + dch * 100.0), tuple(B))
    with g.part(lb):
        d = (P1 - B).normalized()
        for p in (B, P1):
            cyl(g, tuple(p), 0.0165, 0.0120, 'x', None, PAINT, n=16, bev=0.0015)
        cylp(g, tuple(B + d * 0.012), tuple(P1 - d * 0.012), 0.0098, None, PAINT, n=12)
        with g.lvl(1):
            for (k0, k1, r, c, cl) in ((0.030, 0.052, 0.0135, SM, STEEL), (0.052, 0.070, 0.0112, BRIGHT_C, BRIGHT)):
                cylp(g, tuple(B + d * k0), tuple(B + d * k1), r, c, cl, n=8 if k0 < 0.04 else 12, pat=P_THREAD if cl == BRIGHT else None)
                cylp(g, tuple(P1 - d * k0), tuple(P1 - d * k1), r, c, cl, n=8 if k0 < 0.04 else 12, pat=P_THREAD if cl == BRIGHT else None)
    with g.part(la):
        box(g, (0.195, 1.560, 0.060), (0.003, 0.003, 0.003), STEEL_C, STEEL)        # gizli işaret (iç yanağın içinde)
    lp0 = g.parallel((0.0, SC[0], SC[1]))
    with g.part(lp0):
        with g.at(Tr(0, SC[0], SC[1])):
            J.eyebar(g, (0.0, 0.0), SR, xl0, xl1, 0.0230, 0.0180, 0.022, bev=0.002)
            cylp(g, (AX0 + 0.004, 0, 0), (xl0 - 0.004, 0, 0), 0.0130, SM, STEEL, n=12)
            nut(g, (xl0 - 0.003, 0, 0), (-1, 0, 0), 0.020, col=SM, cls=STEEL, lvl=1)
            cylp(g, (xl1 + 0.002, SR[0], SR[1]), (0.124, SR[0], SR[1]), 0.0075, SM, STEEL, n=10)
            nut(g, (0.1245, SR[0], SR[1]), (-1, 0, 0), 0.0145, col=SM, cls=STEEL, lvl=1)
    lp1 = g.parallel((0.0, HC[0], HC[1]))
    with g.part(lp1):
        with g.at(Tr(0, HC[0], HC[1])):
            hood(g)


def hood(g):
    """Ortadaki gözleme kutusu: iki ucu açık sac kutu (önü pahlı), içinde çerçeveli cam ve telkari; yanında sıkma düğmesi. Kökü eksen."""
    x0, x1, y0, y1, z0, z1 = -0.082, 0.000, -0.012, 0.080, -0.084, 0.088
    t = 0.003
    for (x, sg) in ((x0, -1), (x1, 1)):
        P = [(z0, y0), (z1 - 0.040, y0), (z1, y0 + 0.030), (z1, y1), (z0, y1)]
        prism(Split(g, 50), P, x - (0 if sg < 0 else t), x + (t if sg < 0 else 0), 'zy', None, PAINT)
    box(g, ((x0 + x1) / 2, y1 - t / 2, (z0 + z1) / 2), (x1 - x0, t, z1 - z0), None, PAINT)
    box(g, ((x0 + x1) / 2, y0 + t / 2, (z0 + z1 - 0.040) / 2), (x1 - x0, t, z1 - z0 - 0.040), None, PAINT)
    xm, ym = (x0 + x1) / 2, (y0 + y1) / 2 + 0.004
    # Çerçeve ve cam
    with g.lvl(1):
        plate(g, rrect(x0 + t, y0 + t, x1 - t, y1 - t, 0.004, 2), [rrect(x0 + 0.012, y0 + 0.014, x1 - 0.012, y1 - 0.012, 0.004, 2)], -0.020, -0.012, 'xy', J.SGT, BLACK)
        for zz, n_ in ((-0.0155, FWD), (-0.0165, BACK)):
            face(g, [(x0 + 0.012, y0 + 0.014, zz), (x1 - 0.012, y0 + 0.014, zz), (x1 - 0.012, y1 - 0.012, zz), (x0 + 0.012, y1 - 0.012, zz)], n_, H.LENS_C, GLASS)
        torus(g, (xm, ym, 0.040), 'z', 0.020, 0.0014, J.SGT, BLACK, n=16, m=5)
        for a in (0, 1):
            d = Vector((1, 0, 0)) if a else Vector((0, 1, 0))
            cylp(g, tuple(Vector((xm, ym, 0.040)) - d * 0.030), tuple(Vector((xm, ym, 0.040)) + d * 0.030), 0.0012, J.SGT, BLACK, n=4)
    cylp(g, (x0 - 0.010, 0, 0), (x0 + 0.002, 0, 0), 0.0085, SM, STEEL, n=10)
    cylp(g, (x1 - 0.002, 0, 0), (x1 + 0.020, 0, 0), 0.0085, SM, STEEL, n=10)
    with g.lvl(1):
        J.knob(g, (x0, 0.036, -0.030), (-1, 0, 0), 0.0140, 0.012, SM, STEEL)


LENS = H.LENS_C


# ================================================================ beşik ve silahlar
PIN_A, PIN_R = 245.0, 0.301            # yükseliş pinyonunun açısı (φ: 0 arka, 90 üst, 180 ön, 270 alt) ve merkez uzaklığı


def arc_gear(g):
    """Yükseliş dişli yayı: kızağın altında, muylu merkezli 228–340° (−15…+95° boyunca pinyon 245°'de dişte kalır)."""
    x0, x1 = 0.0135, 0.0255
    R = J.ARC_R
    ro = R - 0.034
    A0_, A1_ = 228.0, 340.0
    outer = J.arc(ro + 0.004, A0_, A1_, 22) + [(-0.215, -0.0905), (0.200, -0.0905)]
    inn = ro - 0.012
    h1 = J.arc(inn, 235, 256, 5) + [(0.032, -0.112), (0.152, -0.112)]
    h2 = J.arc(inn, 263, 287, 6) + [(-0.058, -0.112), (0.014, -0.112)]
    h3 = J.arc(inn, 294, 326, 8) + [(-0.182, -0.112), (-0.078, -0.112)]
    plate(g, outer, [J.fillet_poly(h, 0.010, 2) for h in (h1, h2, h3)], x0, x1, 'zy', bev=0.0015)
    a0, a1 = math.radians(A0_), math.radians(A1_)
    lathe(g, (0.0195, 0, 0), 'x', [(ro, -0.0125), (R - 0.006, -0.0125), (R - 0.006, 0.0125), (ro, 0.0125)], n=26, closed=True, a0=a0, a1=a1)
    with g.at(Tr(0.0195, 0, 0) @ frame('x')):
        n = 76
        bm = bmesh.new()
        V_ = []
        for k in range(2 * n + 1):
            a = a0 + (a1 - a0) * k / (2 * n)
            r = R - (0.0052 if k % 2 == 0 else 0.0002)
            c_, s_ = math.cos(a), math.sin(a)
            V_.append([bm.verts.new(q) for q in ((c_ * (R - 0.0070), s_ * (R - 0.0070), -0.0130), (c_ * r, s_ * r, -0.0130), (c_ * r, s_ * r, 0.0130), (c_ * (R - 0.0070), s_ * (R - 0.0070), 0.0130))])
        for A_, B_ in zip(V_, V_[1:]):
            m_ = ((A_[1].co + B_[1].co) / 2).normalized()
            for (i, o_) in ((0, Vector((0, 0, -1))), (1, Vector((m_.x, m_.y, 0))), (2, Vector((0, 0, 1)))):
                f = bm.faces.new((A_[i], A_[i + 1], B_[i + 1], B_[i]))
                f.normal_update()
                if f.normal.dot(o_) < 0:
                    f.normal_flip()
        g.put(bm, SM, STEEL, lvl=1)
    for s in (-1, 1):
        box(J.Drop(g, (0, 1, 0)), (0.0195 + s * 0.013, -0.101, -0.010), (0.014, 0.011, 0.36), bev=0.0015)
        for z in (-0.15, -0.06, 0.04, 0.13):
            nut(g, (0.0195 + s * 0.014, -0.1065, z), (0, -1, 0), 0.010)
    g.oil.append(((0.02, J.TY - 0.19, J.TZ + 0.10), 0.08))


def cradles(g):
    for s in (1, -1):
        n0 = len(g.oil)
        with g.at(Tr(s * GX, 0, 0)):
            J.sleigh(g)
            J.guides(g)
            arc_gear(g)
        shift_oil(g, n0, s * GX)
    # İki kızağı bağlayan yassı çubuk (önde) ve boru (altta)
    box(g, (0, -0.030, 0.430), (2 * (GX - 0.0545), 0.030, 0.012), None, PAINT, bev=0.003)
    for s in (1, -1):
        with g.lvl(1):
            box(g, (s * (GX - 0.064), -0.030, 0.430), (0.020, 0.052, 0.044), None, PAINT, bev=0.004)
    cylp(g, (-(GX - 0.054), -0.066, 0.250), (GX - 0.054, -0.066, 0.250), 0.0125, None, PAINT, n=12)


def shift_oil(g, n0, dx):
    for i in range(n0, len(g.oil)):
        (p, r) = g.oil[i]
        g.oil[i] = ((p[0] + dx, p[1] + TY - J.TY, p[2] + TZ - J.TZ), r)


def weapons(g):
    for s in (1, -1):
        n0 = len(g.oil)
        with g.at(Tr(s * GX, BY, 0)):
            J.weapon(g)
        shift_oil(g, n0, s * GX)


# ================================================================ kurulum
def build(g):
    with g.part('base'):
        H.hull(g)
        say(g, 'ust yapi', superstructure)
        say(g, 'bolme', compartment)
        say(g, 'guverte ust', deck)
        for s in (1, -1):
            with g.at(Sc(s, 1, 1)):
                say(g, 'yan levha %+d' % s, platform)
        say(g, 'sepet', rear_basket)
        say(g, 'kapak', seat_lid)
        say(g, 'korkuluk', handrail)
        say(g, 'takim kutusu', toolbox)
        say(g, 'hava agzi', intake_screens)
        say(g, 'yan bantlar', side_straps)
        say(g, 'yatak', base_ring)
    with g.part('yaw'):
        for (nm, fn) in (('tabla', turntable), ('yanaklar', cheeks), ('baglar', cross_members), ('yukselis', elevation_gear), ('donus', traverse_gear), ('oturak', gunner_seat),
                         ('kalkan', shield), ('nisangah kolu', sight_arm), ('nisangah basi', sight_head), ('siper', face_plates)):
            say(g, nm, fn)
    with g.part('pitch'):
        say(g, 'besik', cradles)
    with g.part('recoil'):
        say(g, 'silah', weapons)
    say(g, 'baglanti', sight_linkage)


# ================================================================ boya
# Dördüncü tur (2026-12-25): taban ton TON (土地色 0x7B5B41'in hava görmüş, ~%15 koyu ve kırmızısı azalmış hâli). Levhanın tonu levhanın
# kenarında biter; iri yumuşak leke yok denecek kadar az. Eskime küçük ve keskin: 2–6 cm'lik lekeler ve tane, kenarda açılmış boya ve koyu
# kopmalar, burunda ve çamurlukta ince çizikler, perçin dibinde kir, perçin, menteşe ve üst kenar altından dümdüz inen dar pas, kir ve toz
# izleri, levha birleşimlerinde koyu çizgi. Üste bakan yüzler biraz tozlu ve açık; is yalnız arka levhada ve egzozun çevresinde.
# Koşucunun kendi boya eskitmesi (mavimsi çizik, dünya eksenli akıntı, üstte solma, gri toz) kullanılmaz: finish() boyalı dokuları EARTH'e
# geçirir ve kalan gürültü çarpanını, üst levhalarda yumuşak kuytu kirinin de çoğunu önceden böler; sonuç burada boyanan renktir.
TON = 0x69513A
KIZIL, ACIK, KOYU = 0x7C4828, 0x8A7254, 0x483527
SEAM_C = 0x211812
RUN_D, RUN_R, RUN_L = 0x33231A, 0x6B3A1C, 0xA3917A
FLOOR_C = 0x4F4233
SOOTY = 0x37281E
TOZ = 0x98826A
H.Paint.BASE_C = BOYA


def _ss(a, b, v):
    t = np.clip((v - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def mottle(Q, ii, red, tan, drk):
    """Levhanın kendi tonu (red, tan, drk: levhaya göre karışım) + çok hafif iri dalga + 2–6 cm'lik keskin kenarlı küçük lekeler ve tane."""
    if not len(ii):
        return
    f = 0.6 * Q.nz_(ii, 1.5, (3.0, 1.0, 7.0), 3) + 0.4 * Q.nz_(ii, 4.2, (1.0, 6.0, 2.0), 3)
    Q.mixc(ii, Q.lin(KIZIL), red * (0.27 + 0.22 * _ss(0.42, 0.63, f)))
    f = 0.5 * Q.nz_(ii, 1.2, (9.0, 4.0, 1.0), 3) + 0.5 * Q.nz_(ii, 3.6, (2.0, 8.0, 5.0), 3)
    Q.mixc(ii, Q.lin(ACIK), tan * (0.22 + 0.24 * _ss(0.45, 0.64, f)))
    f = 0.5 * Q.nz_(ii, 2.3, (5.0, 2.0, 9.0), 3) + 0.5 * Q.nz_(ii, 7.0, (6.0, 1.0, 3.0), 3)
    Q.mixc(ii, Q.lin(KOYU), drk * (0.13 + 0.26 * _ss(0.52, 0.34, f)))
    f = 0.55 * Q.nz_(ii, 13.0, (2.0, 9.0, 5.0), 3) + 0.45 * Q.nz_(ii, 33.0, (8.0, 3.0, 1.0), 2)
    Q.C[ii] *= ((1 + 0.070 * _ss(0.550, 0.572, f) - 0.085 * _ss(0.446, 0.424, f)) * (0.90 + 0.20 * Q.hi[ii]))[:, None]


def _h(k, s, q, n):
    """Tam sayılardan 0…1 arası sabit rastgele sayı."""
    h = (np.asarray(k, np.int64) * 73856093) ^ (np.asarray(q, np.int64) * 19349663) ^ (int(s * 10) * 83492791) ^ (n * 2654435761)
    h = ((h ^ (h >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((h ^ (h >> 16)) & 0xFFFF).astype(np.float32) / 65535.0


def _line(lat, w):
    """Dar iz kesiti: ortası dolu, kenarı keskin (w yarı en)."""
    return np.clip((1 - lat / w) * 2.2, 0, 1)


def rain(Q, ii, top, k=1.0, seed=0.0, every=0.088, p=0.80, L=(0.05, 0.36), pale=0.32, rust=0.36, hmin=0.28, wd=(0.0062, 0.0050)):
    """Üst kenardan (top: yükseklik, sayı ya da dizi) levhanın kendi aşağı yönünde inen 1–2 cm enli toz, pas ve kir izleri: az sayıda, dar ve
    keskin, ucu solar. Yatay eksen levhanın normalinden bulunur: eğik levhada da iz tam aşağı iner."""
    if not len(ii):
        return
    top = np.broadcast_to(np.asarray(top, np.float32), (len(ii),))
    h = np.hypot(Q.nx[ii], Q.nz[ii])
    m = (h > hmin) & (Q.y[ii] < top)
    ii, h, top = ii[m], h[m], top[m]
    if not len(ii):
        return
    ex, ez = Q.nz[ii] / h, -Q.nx[ii] / h
    a = Q.x[ii] * ex + Q.z[ii] * ez
    d = (top - Q.y[ii]) / h
    q = np.floor(np.arctan2(Q.nx[ii], Q.nz[ii]) * 16 / math.pi + 0.5)
    zr = np.zeros_like(a)
    a = a + 0.010 * (np.asarray(Q.P.fbm(d * 6.0 + seed, a * 2.0, zr + seed, 2), np.float32) - 0.5)
    nl = np.asarray(Q.P.fbm(d * 24.0 + 3 * seed, a * 30.0, zr + 1.0 + seed, 2), np.float32)
    A = [np.zeros(len(ii), np.float32) for _ in range(3)]
    for lay in range(3):
        ev = every * (1.0 + 0.31 * lay)
        s = a / ev + 0.37 * lay
        kk = np.floor(s)
        r = [_h(kk, seed + 3 * lay, q, n) for n in range(6)]
        lat = np.abs((s - kk) - (0.14 + 0.72 * r[1])) * ev
        t = np.clip(d / (L[0] + (L[1] - L[0]) * r[3] ** 1.6), 0, 1)
        w = wd[0] + wd[1] * r[2] ** 2
        amp = (r[0] < p) * _line(lat, w) * (1 - t ** 1.7) * np.clip(0.30 + 1.6 * (nl - 0.22), 0.12, 1) * (0.30 + 0.70 * r[4] ** 1.3)
        kind = np.where(r[5] < pale, 2, np.where(r[5] < pale + rust, 1, 0))
        for j in range(3):
            A[j] = np.maximum(A[j], amp * (kind == j))
    Q.mixc(ii, Q.lin(RUN_L), 0.34 * k * A[2])
    Q.mixc(ii, Q.lin(RUN_R), 0.78 * k * A[1])
    Q.mixc(ii, Q.lin(RUN_D), 0.72 * k * A[0])
    Q.GL[ii] += (0.05 * k * (A[0] - A[2])).astype(np.float32)


class Near:
    """12 cm'lik gözlere bölünmüş doku dizini: her nokta yalnız yakınındaki dokulara bakar."""
    CS = 0.12

    def __init__(self, Q, mask):
        jj = np.flatnonzero(mask)
        f = lambda a: np.floor(a[jj] / self.CS).astype(np.int64)
        key = f(Q.x) * 1000003 + f(Q.y) * 1009 + f(Q.z)
        o = np.argsort(key, kind='stable')
        self.Q, self.jj, self.key = Q, jj[o], key[o]

    def at(self, pts, r):
        cells = set()
        for p in np.atleast_2d(np.asarray(pts, np.float64)):
            lo, hi_ = np.floor((p - r) / self.CS).astype(int), np.floor((p + r) / self.CS).astype(int)
            for i in range(lo[0], hi_[0] + 1):
                for j in range(lo[1], hi_[1] + 1):
                    for k in range(lo[2], hi_[2] + 1):
                        cells.add(i * 1000003 + j * 1009 + k)
        out = [self.jj[np.searchsorted(self.key, c, 'left'):np.searchsorted(self.key, c, 'right')] for c in cells]
        return np.concatenate(out) if out else np.zeros(0, np.int64)


def drips(Q, near, spots, k=1.0, L=(0.05, 0.22), seed=0.0, kinds=(0.42, 0.72), p=0.85, col=None, wmin=0.0064):
    """Cıvata, perçin, menteşe ve tutamakların altından, levhanın aşağı yönünde inen dar pas, kir ve toz akıntısı. kinds: pas, pas + kir
    payları (kalanı toz)."""
    for (c, n, r, _) in spots:
        n = np.asarray(n, np.float32)
        h = math.hypot(n[0], n[2])
        if h < 0.24:
            continue
        R_ = random.Random(int(1000 * (c[0] * 7 + c[1] * 13 + c[2] * 17)) + int(seed * 100))
        if R_.random() > p:
            continue
        ln = L[0] + (L[1] - L[0]) * R_.random() ** 1.6
        dn = np.array([n[0] * n[1], n[1] * n[1] - 1.0, n[2] * n[1]], np.float32) / h      # levhada aşağı
        sd = np.cross(n, dn)
        cc = np.asarray(c, np.float32)
        u, g_, bow, off = R_.random(), 0.55 + 0.45 * R_.random(), 0.006 * (R_.random() - 0.5), r * 0.7 * (R_.random() - 0.5)
        cl, amt = (RUN_R, 0.78) if u < kinds[0] else (RUN_D, 0.70) if u < kinds[1] else (RUN_L, 0.36)
        if col:
            cl, amt = col, 0.62
        ii = near.at([cc + dn * (ln * f) for f in np.linspace(0, 1, max(2, int(ln / 0.06) + 2))], 0.03)
        if not len(ii):
            continue
        dp = np.stack([Q.x[ii], Q.y[ii], Q.z[ii]], -1) - cc
        t = dp @ dn
        m = (t > 0.4 * r) & (t < ln) & (np.abs(dp @ n) < 0.010) & (Q.nx[ii] * n[0] + Q.ny[ii] * n[1] + Q.nz[ii] * n[2] > 0.88)
        if not m.any():
            continue
        ii, t = ii[m], t[m]
        lt = np.abs(dp[m] @ sd - off - bow * np.sin(t / ln * 5.0))
        amp = _line(lt, max(wmin, 0.62 * r) * (1 - 0.25 * t / ln)) * (1 - (t / ln) ** 1.6) * g_
        Q.mixc(ii, Q.lin(cl)[None], amt * k * amp)


def rings(Q, near, spots, k=1.0, seed=0.0):
    """Her perçin ve cıvatanın dibinde toplanmış koyu kir halkası; başın tepesi hafif aşınmış, açık."""
    for (c, n, r, _) in spots:
        n, cc = np.asarray(n, np.float32), np.asarray(c, np.float32)
        ii = near.at([cc], r + 0.026)
        if not len(ii):
            continue
        dp = np.stack([Q.x[ii], Q.y[ii], Q.z[ii]], -1) - cc
        hn = dp @ n
        d = np.sqrt(np.maximum((dp * dp).sum(-1) - hn * hn, 0))
        m = (np.abs(hn) < 0.016) & (d < r + 0.026) & (Q.nx[ii] * n[0] + Q.ny[ii] * n[1] + Q.nz[ii] * n[2] > 0.55)
        ii, d, hn = ii[m], d[m], hn[m]
        if not len(ii):
            continue
        g_ = 0.55 + 0.45 * random.Random(int(1000 * (c[0] * 5 + c[1] * 11 + c[2] * 3)) + int(seed * 100)).random()
        A = np.where(d > 0.86 * r, np.exp(-(np.maximum(d - r - 0.002, 0) / 0.0085) ** 2), 0.0) * g_ * (0.55 + 0.9 * Q.nz_(ii, 21.0, (3.0, seed, 6.0), 2))
        Q.mixc(ii, Q.lin(SEAM_C), np.clip(0.52 * k * A, 0, 0.62))
        Q.mixc(ii, Q.lin(H.EDGE_L), 0.30 * k * (d < 0.62 * r) * (hn > 0.0015))


def seams(Q, ii, segs, k=1.0):
    """Kaynak dikişlerinin iki yanında koyu, dar çizgi ve ince kir kuşağı; dikişin sırtı aşınmış, açık."""
    if not len(ii) or not segs:
        return
    X = np.stack([Q.x[ii], Q.y[ii], Q.z[ii]], -1)
    A = np.zeros(len(ii), np.float32)
    for (a, b, _) in segs:
        a, b = np.asarray(a, np.float32), np.asarray(b, np.float32)
        lo, hi_ = np.minimum(a, b) - 0.05, np.maximum(a, b) + 0.05
        m = np.flatnonzero((X[:, 1] > lo[1]) & (X[:, 1] < hi_[1]) & (X[:, 0] > lo[0]) & (X[:, 0] < hi_[0]) & (X[:, 2] > lo[2]) & (X[:, 2] < hi_[2]))
        if not len(m):
            continue
        ab = b - a
        t = np.clip(((X[m] - a) @ ab) / max(1e-9, float(ab @ ab)), 0, 1)
        d = np.linalg.norm(X[m] - a - t[:, None] * ab, axis=-1)
        A[m] = np.maximum(A[m], 0.86 * np.clip((0.0165 - d) / 0.006, 0, 1) + 0.16 * np.exp(-(d / 0.030) ** 2))
    j = A > 0.01
    ii, A = ii[j], A[j]
    wl = Q.pat[ii] == P_WELD
    n = Q.nz_(ii, 9.0, (3.0, 5.0, 1.0), 3)
    Q.mixc(ii, Q.lin(SEAM_C), np.clip(np.where(wl, 0.30, 1.0) * A * (0.62 + 0.70 * n) * k, 0, 0.80))
    Q.mixc(ii, Q.lin(H.EDGE_L), np.where(wl, 0.20 * k * _ss(0.40, 0.58, Q.nz_(ii, 12.0, (1.0, 2.0, 7.0), 3)), 0.0))


def scratches(Q, ii, n, along, seed=0, L=(0.04, 0.24), k=0.36, col=0xA7967C, spread=0.45, w=0.0064):
    """İnce, açık çizikler: levhanın düzleminde, along yönü çevresinde rastgele eğimde; bir doku eninde."""
    if len(ii) < 50:
        return
    R_ = random.Random(seed)
    X = np.stack([Q.x[ii], Q.y[ii], Q.z[ii]], -1)
    N = np.stack([Q.nx[ii], Q.ny[ii], Q.nz[ii]], -1)
    A = np.zeros(len(ii), np.float32)
    al = np.asarray(along, np.float32)
    for _ in range(n):
        j = R_.randrange(len(ii))
        nn = N[j] / np.linalg.norm(N[j])
        a = al - nn * float(al @ nn)
        a /= max(1e-6, float(np.linalg.norm(a)))
        th = R_.gauss(0, spread)
        d = a * math.cos(th) + np.cross(nn, a) * math.sin(th)
        sd = np.cross(nn, d)
        ln, g_, bow = L[0] + (L[1] - L[0]) * R_.random() ** 2.2, 0.35 + 0.65 * R_.random(), 0.05 * (R_.random() - 0.5)
        for dup in range(1 if R_.random() < 0.7 else 2):                                       # bazıları çift
            dp = X - X[j] - sd * (0.016 * dup)
            t = dp @ d
            m = np.flatnonzero((np.abs(t) < ln / 2) & (np.abs(dp @ nn) < 0.012))
            lt = np.abs(dp[m] @ sd - bow * (t[m] ** 2) / max(ln, 1e-3) * 2)
            A[m] = np.maximum(A[m], _line(lt, w) * np.clip((1 - np.abs(2 * t[m] / ln)) * 4, 0, 1) * g_)
    A *= np.clip(0.35 + 1.5 * (Q.nz_(ii, 26.0, (7.0, 1.0, 3.0), 2) - 0.2), 0, 1)
    Q.mixc(ii, Q.lin(col), k * A)
    Q.GL[ii] += (0.05 * A).astype(np.float32)


def hatch_rims(Q, ii, k=1.0):
    """Burundaki iki bakım kapağının çevresi (elle açılan, ayakla basılan yer): kapağın kenarında açılmış boya ve koyu kopmalar, çevresinde
    koyu yarık. Kapağın ölçüsü _keni.hull_front'taki yuvarlak köşeli dikdörtgendir."""
    c = H.gl(0.420, 1.690)
    X = np.stack([np.abs(Q.x[ii]) - c.x, Q.y[ii] - c.y, Q.z[ii] - c.z], -1)
    v, w = X @ np.asarray(H.GL_D, np.float32), X @ np.asarray(H.GL_N, np.float32)
    qx, qy = np.abs(X[:, 0]) - 0.125, np.abs(v) - 0.140
    sd = np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - 0.040
    gap = (w > -0.003) & (w <= 0.0035) & (sd > -0.003) & (sd < 0.016)
    j = ii[gap]
    Q.mixc(j, Q.lin(SEAM_C), 0.62 * k * np.clip(1.25 - np.maximum(sd[gap], 0) / 0.013, 0, 1))
    rim = (w > 0.0035) & (w < 0.0105) & (sd > -0.020) & (sd < 0.003)
    j, e = ii[rim], np.clip((sd[rim] + 0.020) / 0.011, 0, 1)
    n = 0.6 * Q.nz_(j, 9.0, (2.0, 7.0, 1.0), 3) + 0.4 * Q.nz_(j, 38.0, (5.0, 1.0, 3.0), 2)
    Q.mixc(j, Q.lin(H.EDGE_L)[None] * (0.88 + 0.24 * Q.hi[j])[:, None], 0.52 * k * e * _ss(0.42, 0.52, n))
    f = 0.45 * Q.nz_(j, 19.0, (6.0, 2.0, 4.0), 2) + 0.55 * Q.nz_(j, 55.0, (1.0, 8.0, 2.0), 2) - (0.50 + 0.22 * (1 - e))
    pr, br = (f > 0) & (f <= 0.045), f > 0.045
    Q.mixc(j[pr], Q.lin(H.PRIMER_C)[None] * (0.62 + 0.40 * Q.hi[j[pr]])[:, None], 0.84)
    Q.C[j[br]] = Q.lin(H.BARE_C)[None] * (0.76 + 0.46 * Q.hi[j[br]])[:, None]
    Q.GL[j[br]] += 0.09


def hairlines(Q, ii, starts, seed=0, k=0.43, col=0xB0A084, w=0.0050):
    """Burun levhasından tambura inen, dallanan kılcal çizikler: (x, s) düzleminde kırık çizgi, s ön levhanın ayağından burun boyunca yol (m).
    starts: (x, s, boy)."""
    zc, yc, r = H.BOW
    x, y, z = Q.x[ii], Q.y[ii], Q.z[ii]
    lg = (H.GL0[0] - H.GL1[0]) / H.GL_D.z
    a0 = math.atan2(H.GL0[1] - yc, H.GL0[0] - zc)
    an = np.arctan2(y - yc, z - zc)
    s = np.where(z < H.GL0[0], (z - H.GL1[0]) / H.GL_D.z, lg + r * (a0 - an))
    s = np.where((an < a0) & (z > zc), lg + r * (a0 - an), s)
    R_, seg = random.Random(seed), []

    def walk(px, ps, th, n, g_, dep):
        for i in range(n):
            st = 0.018 + 0.020 * R_.random()
            qx_, qs_ = px + st * math.sin(th), ps + st * math.cos(th)
            seg.append((px, ps, qx_, qs_, g_ * (1 - 0.55 * i / n)))
            px, ps = qx_, qs_
            th = 0.72 * th + R_.gauss(0, 0.42)
            if dep < 2 and R_.random() < 0.24:
                walk(px, ps, th + R_.choice((-1, 1)) * (0.5 + 0.5 * R_.random()), max(2, int(n * (0.2 + 0.3 * R_.random()))), 0.8 * g_, dep + 1)
    for (x0, s0, ln) in starts:
        walk(x0, s0, R_.gauss(0, 0.35), max(3, int(ln / 0.028)), 0.65 + 0.35 * R_.random(), 0)
    A = np.zeros(len(ii), np.float32)
    for (ax_, as_, bx_, bs_, g_) in seg:
        m = np.flatnonzero((x > min(ax_, bx_) - 0.01) & (x < max(ax_, bx_) + 0.01) & (s > min(as_, bs_) - 0.01) & (s < max(as_, bs_) + 0.01))
        if len(m):
            dx, ds = bx_ - ax_, bs_ - as_
            t = np.clip(((x[m] - ax_) * dx + (s[m] - as_) * ds) / (dx * dx + ds * ds), 0, 1)
            A[m] = np.maximum(A[m], _line(np.hypot(x[m] - ax_ - t * dx, s[m] - as_ - t * ds), w) * g_)
    A *= np.clip(0.30 + 1.7 * (Q.nz_(ii, 24.0, (4.0, 2.0, 9.0), 2) - 0.22), 0, 1)
    Q.mixc(ii, Q.lin(col), k * A)
    Q.GL[ii] += (0.05 * A).astype(np.float32)


def gunmetal(Q, ii, tone=(0.052, 0.048, 0.043)):
    """Silahın koyu çeliği: koşucu çeliğe mavimsi gri karıştırır; ton nötr ve hafif sıcak kalsın diye giriş rengi ona göre ayarlanır."""
    if not len(ii):
        return
    S_, T_ = Q.lin(0x5C6064), np.array([0.96, 0.99, 1.05], np.float32)
    v = (Q.C[ii].sum(-1) / max(1e-6, float(np.median(Q.C[ii].sum(-1)))))[:, None]
    want = np.asarray(tone, np.float32)[None] * np.clip(0.55 + 0.45 * v, 0.6, 1.9)
    Q.C[ii] = (want / T_ - 0.45 * S_) / 0.55


def mesh_paint(Q, ii):
    """Hava ağzındaki tellerin arkası: koyu (teller geometri)."""
    if not len(ii):
        return
    Q.C[ii] = Q.lin(0x1D1712)[None] * (0.75 + 0.5 * Q.nz_(ii, 6.0, (1.0, 2.0, 3.0), 3))[:, None]
    Q.set_cls(ii, EARTH)


def finish(Q, ii, keep):
    """Boyalı dokular EARTH sınıfına geçer: koşucu bunlara yalnız kuytu kiri ve ortam gölgesi ekler. Koşucunun bu sınıfta da uyguladığı üç
    gürültü çarpanı önceden bölünür; keep: koşucunun yumuşak kuytu kirinden kalacak pay (1 aynen, 0 hiç; dizi)."""
    if not len(ii):
        return
    x, y, z = Q.x[ii], Q.y[ii], Q.z[ii]
    fb = Q.P.fbm
    m1 = np.asarray(fb(x * 1.7 + 11.3, y * 1.7 + 2.1, z * 1.7 + 7.7, 3), np.float32)
    n2 = np.asarray(Q.P.n2, np.float32).reshape(-1)[ii]
    k = (0.86 + 0.28 * m1) * (0.95 + 0.1 * n2) * (0.72 + 0.56 * np.asarray(fb(x * 7, y * 7, z * 7, 3), np.float32))
    a = np.clip(0.55 * np.clip((0.92 - Q.AOS[ii]) / 0.5, 0, 1) + 0.3 * np.clip((0.88 - Q.AO[ii]) / 0.5, 0, 1), 0, 0.8)
    G = Q.lin(0x2B251C)[None] * (0.8 + 0.4 * n2)[:, None]
    ka = a * keep
    C = np.clip(Q.C[ii], 0.004, 1) * (1 - ka)[:, None] + G * (ka - a)[:, None]
    Q.C[ii] = np.maximum(C, 0.0025) / ((1 - a) * k)[:, None]
    Q.GL[ii] += (np.where(Q.cls[ii] == BLACK, 0.20, 0.13) + 0.08 * (m1 - 0.5)).astype(np.float32)
    Q.H[ii] += (0.00014 * (Q.hi[ii] - 0.5)).astype(np.float32)
    Q.set_cls(ii, EARTH)


SOLUK = 0.76           # oyunun ışığı sıcak kahveyi doyurur (hangarda ve gündüz turuncu): bitmiş dokunun doygunluğu bu kata iner


def soldur(c):
    """Sıcak ve doygun tonun (12–45°, yumuşak geçişli) doygunluğunu ışıklılığı koruyarak SOLUK katına indirir. c: sRGB, 0–255 (n, 3)."""
    mx, d = c.max(-1), np.ptp(c, axis=-1)
    h = 60 * (c[:, 1] - c[:, 2]) / np.maximum(d, 1e-6)
    w = np.clip((h - 8) / 6, 0, 1) * np.clip((50 - h) / 10, 0, 1) * np.clip((d / np.maximum(mx, 1e-6) - 0.12) / 0.1, 0, 1) * (c[:, 0] >= mx)
    lu = (0.2126 * c[:, 0] + 0.7152 * c[:, 1] + 0.0722 * c[:, 2])[:, None]
    return lu + (c - lu) * (1 - (1 - SOLUK) * w)[:, None]


def pale(Q):
    """Kancanın son adımı. EARTH dokularında koşucunun kancadan sonraki işlemleri (üç gürültü çarpanı, kuytu kiri, yağ, ortam gölgesi) bilinir:
    bitmiş 8 bitlik renk hesaplanır, soldurulur ve geri çözülür. Kauçuk ve kumaşta rengin kendisi soldurulur; koyu çelik zaten nötr."""
    to8 = lambda v: 255 * np.where(v <= 0.0031308, v * 12.92, 1.055 * np.power(np.clip(v, 1e-9, 1), 1 / 2.4) - 0.055)
    to1 = lambda c: np.where(c <= 0.04045 * 255, c / (255 * 12.92), np.power((np.maximum(c, 0) / 255 + 0.055) / 1.055, 2.4))
    ii = np.flatnonzero(Q.cover & (Q.cls == EARTH))
    x, y, z, ao = Q.x[ii], Q.y[ii], Q.z[ii], Q.AO[ii]
    fb = lambda f, a, b, c: np.asarray(Q.P.fbm(x * f + a, y * f + b, z * f + c, 3), np.float32)
    n2 = np.asarray(Q.P.n2, np.float32).reshape(-1)[ii]
    a = np.clip(0.55 * np.clip((0.92 - Q.AOS[ii]) / 0.5, 0, 1) + 0.3 * np.clip((0.88 - ao) / 0.5, 0, 1), 0, 0.8)
    G = Q.lin(0x2B251C)[None] * ((0.8 + 0.4 * n2) * a)[:, None]
    k = ((0.86 + 0.28 * fb(1.7, 11.3, 2.1, 7.7)) * (0.95 + 0.1 * n2) * (0.72 + 0.56 * fb(7, 0, 0, 0)) * (1 - a))[:, None]
    oil = np.asarray(Q.P.OIL, np.float32).reshape(-1)[ii]
    for (o, r) in H.GEO['g'].oil:
        oil = np.maximum(oil, np.clip(1 - np.sqrt((x - o[0]) ** 2 + (y - o[1]) ** 2 + (z - o[2]) ** 2) / r, 0, 1) ** 1.5)
    m = ((1 - 0.58 * 0.8 * np.clip(oil * (0.55 + 0.45 * fb(9, 3, 0, 0)), 0, 1)) * (0.74 + 0.26 * ao))[:, None]
    c = np.floor(soldur(np.floor(to8((Q.C[ii] * k + G) * m) + 0.5).astype(np.float64)) + 0.5)
    Q.C[ii] = (to1(c) / m - G) / k
    ii = np.flatnonzero(Q.cover & np.isin(Q.cls, (RUBBER, CANVAS, LEATHER, WOOD)))
    Q.C[ii] = to1(soldur(to8(Q.C[ii])))


# El ve ayakla aşınan yerler: (merkez, yarıçap, güç); kenarda koyu çelik çıkar
HANDWEAR = [
    # Ön üst levhanın üst kenarı ve köşeleri
    ((0.0, 1.670, 0.98), 0.20, 0.75), ((0.327, 1.670, 0.98), 0.16, 0.95), ((-0.327, 1.670, 0.98), 0.16, 0.95), ((0.70, 1.670, 0.67), 0.18, 0.75), ((-0.66, 1.670, 0.70), 0.17, 0.80),
    ((0.96, 1.670, 0.40), 0.16, 1.00), ((-0.96, 1.670, 0.40), 0.16, 1.00), ((0.96, 1.262, 0.50), 0.14, 0.85), ((-0.96, 1.262, 0.50), 0.14, 0.85),
    # Sürücü kapağı, bakım kapaklarının mandalları
    ((0.0, 1.10, 1.165), 0.16, 0.60), ((0.0, 1.262, 0.685), 0.17, 0.80),
    # İndirilen yan levhaların dış kenarı ve köşeleri
    ((1.25, 1.256, 0.36), 0.18, 1.0), ((-1.25, 1.256, 0.36), 0.18, 1.0), ((1.25, 1.256, -0.88), 0.18, 1.0), ((-1.25, 1.256, -0.88), 0.18, 1.0), ((1.25, 1.256, -0.05), 0.22, 0.80),
    ((-1.25, 1.256, -0.35), 0.22, 0.85), ((1.25, 1.256, -0.50), 0.18, 0.70), ((-1.25, 1.256, 0.08), 0.18, 0.70),
    # Sepetin kenarı, eşik, takım kutusunun kapağı
    ((0.79, 1.585, -1.12), 0.13, 0.80), ((-0.79, 1.585, -1.12), 0.13, 0.80), ((0.23, 1.522, -1.52), 0.11, 0.85), ((-0.23, 1.522, -1.52), 0.11, 0.85),
    ((0.45, 1.300, -0.98), 0.20, 0.80), ((-0.45, 1.300, -0.98), 0.20, 0.80), ((0.0, 1.300, -0.98), 0.17, 0.70),
    # Motor kapağının tutamakları
    ((0.28, 0.80, -1.70), 0.12, 0.75), ((-0.28, 0.80, -1.70), 0.12, 0.75),
    # Çamurluk kenarları (binilen yerler)
    ((1.05, 0.95, 0.85), 0.20, 0.80), ((-1.05, 0.95, 0.85), 0.20, 0.80), ((1.05, 0.93, -0.60), 0.16, 0.75),
]
# Tutunulan borular: korkuluk (y > 1,95)
HANDRAIL = [((0.83, 1.985, -1.12), 0.13, 0.95), ((-0.83, 1.985, -1.12), 0.13, 0.95), ((0.30, 1.99, -1.452), 0.15, 0.80), ((-0.27, 1.99, -1.452), 0.15, 0.80), ((0.76, 1.99, -1.43), 0.11, 0.90),
            ((-0.76, 1.99, -1.43), 0.11, 0.90)]
HANDWEAR_YAW = [
    ((0.443, 2.42, 0.69), 0.15, 1.0), ((-0.443, 2.42, 0.69), 0.15, 1.0), ((0.77, 2.50, 0.36), 0.18, 1.0), ((-0.77, 2.50, 0.36), 0.18, 1.0), ((0.17, 2.42, 0.69), 0.10, 0.90),
    ((-0.17, 2.42, 0.69), 0.10, 0.90), ((0.654, 2.205, 0.55), 0.09, 0.85), ((-0.654, 2.205, 0.55), 0.09, 0.85), ((0.76, 1.44, 0.28), 0.14, 0.90), ((-0.76, 1.44, 0.28), 0.14, 0.90),
    ((0.41, 1.76, 0.29), 0.13, 0.80), ((-0.41, 1.76, 0.29), 0.13, 0.80), ((0.405, 1.90, -0.06), 0.12, 0.80), ((-0.405, 1.90, -0.06), 0.12, 0.80), ((0.17, 2.09, -0.36), 0.13, 0.80),
    ((-0.03, 2.33, -0.32), 0.12, 0.90), ((0.0, 1.45, -0.21), 0.10, 0.80), ((0.10, 1.70, -0.80), 0.10, 0.80), ((-0.10, 1.70, -0.80), 0.10, 0.80), ((0.205, 2.21, -0.50), 0.12, 0.80),
    ((0.33, 2.06, -0.65), 0.10, 0.90),
]


def paint(P):
    print('GIZLI doku (AO dolduruldu)', Z1.unhide_ao(P))
    Q = H.Paint(P)
    base, yaw, gun = Q.part('base'), Q.part('yaw'), Q.part('pitch', 'recoil', 'la0', 'lb0', 'lp0', 'lp1')
    x, y, z, ny = Q.x, Q.y, Q.z, Q.ny
    ax = np.abs(x)
    pnt = Q.cls == PAINT
    muf, trk = Q.mark(H.MUF_C), Q.mark(H.TRACK_C)
    body = (base | yaw | gun) & pnt & ~muf & ~trk
    # ---- levhalar
    fr = base & pnt & (y > 0.935) & (y < 1.69) & (z > 0.38) & (Q.nz > 0.20) & (ny < 0.75)                # ön üst yapı
    fc = fr & (ax < 0.345)                                                                                 # orta levha
    gls = base & pnt & (y > 0.33) & (y < 1.02) & (z > 1.05) & (ax < H.HULL_X + 0.02) & ~fr                # ön üst levha ve burun tamburu
    sd = base & pnt & (ax > 0.845) & (ax < 0.862) & (y > 0.93) & (y < 1.25) & (np.abs(ny) < 0.3)          # bölmenin yan duvarı
    sh = yaw & pnt & (np.abs(ny) < 0.80) & (y > 1.40) & (z > 0.20)                                         # kalkan
    rb = base & pnt & (z < -0.94) & (y > 1.20) & (y < 1.60)                                                # sepet ve takım kutusu
    rear = base & pnt & ~muf & ~trk & (z < -0.965) & (y > 0.30) & (y < 1.205) & (ax < H.HULL_X + 0.03)    # motor güvertesi, arka levha
    grd = base & pnt & ~muf & (ax > H.HULL_X + 0.02) & (y > 0.76) & (y < 1.01) & (np.abs(ny) > 0.5)       # çamurluklar
    low = base & pnt & ~trk & (y < 0.93) & ~gls & ~rear & ~grd                                             # alt gövde, yürüyüş takımı
    # ---- taban ton, levha levha
    bi = np.flatnonzero(body)
    Q.C[bi] *= (Q.lin(TON) / Q.lin(BOYA))[None]
    wr, wt, wd, mul = (np.full(len(bi), v, np.float32) for v in (0.42, 0.16, 0.28, 1.0))
    for (m, r_, t_, d_, k_) in ((fr, 0.80, 0.12, 0.30, 0.95), (fc, 0.34, 0.42, 0.18, 1.02), (gls, 0.80, 0.22, 0.30, 0.95), (sd, 0.40, 0.08, 0.50, 0.86), (sh, 0.56, 0.24, 0.26, 1.0),
                                (rb, 0.56, 0.14, 0.38, 0.92), (rear, 0.55, 0.0, 0.55, 0.85), (grd, 0.36, 0.34, 0.30, 0.96), (low, 0.35, 0.05, 0.60, 0.82)):
        mm = m[bi]
        wr[mm], wt[mm], wd[mm], mul[mm] = r_, t_, d_, k_
    Q.C[bi] *= mul[:, None]
    mottle(Q, bi, wr, wt, wd)
    # ---- palet, yürüyüş takımı, alt gövde, susturucu
    H.weather(Q, base, mud=1.0, dust=1.0)
    pt = Q.cls == PAINT
    # ---- arka: isli, çikolata kahvesi; keskin kenarlı küçük pas ve yağ lekeleri
    en = np.flatnonzero(rear & pt)
    Q.mixc(en, Q.lin(SOOTY)[None] * (0.86 + 0.28 * Q.hi[en])[:, None], 0.50 + 0.10 * _ss(0.40, 0.60, Q.nz_(en, 2.6, (2.0, 4.0, 9.0), 3)))
    f = 0.50 * Q.nz_(en, 11.0, (7.0, 1.0, 3.0), 3) + 0.50 * Q.nz_(en, 29.0, (1.0, 9.0, 4.0), 2)
    Q.mixc(en, Q.lin(0x643820)[None] * (0.86 + 0.28 * Q.hi[en])[:, None], 0.30 * _ss(0.550, 0.580, f))
    f = 0.60 * Q.nz_(en, 10.0, (2.0, 6.0, 8.0), 3) + 0.40 * Q.nz_(en, 31.0, (5.0, 2.0, 1.0), 2)
    Q.mixc(en, Q.lin(0x1B1511), 0.46 * _ss(0.590, 0.610, f))
    Q.GL[en] += (0.05 * _ss(0.590, 0.610, f)).astype(np.float32)
    # Susturucunun çevresinde is (dar)
    ns = np.flatnonzero(base & pt & (x < -0.55) & (z < -0.90) & (y > 0.75) & (y < 1.62) & ~rear)
    dd = np.sqrt((x[ns] - H.MUF[0]) ** 2 + (y[ns] - H.MUF[1]) ** 2 + np.maximum(0, np.maximum(z[ns] - H.MUF[2], H.MUF[3] - 0.12 - z[ns])) ** 2)
    sg = np.exp(-(np.maximum(dd - 0.13, 0) / 0.115) ** 2) * (0.70 + 0.50 * Q.nz_(ns, 9.0, (2.0, 1.0, 6.0), 3))
    Q.mixc(ns, Q.lin(0x2B2019)[None] * (0.86 + 0.28 * Q.hi[ns])[:, None], np.clip(0.58 * sg, 0, 0.64))
    Q.GL[ns] -= (0.05 * sg).astype(np.float32)
    # Hava ağızlarının içi
    mesh_paint(Q, np.flatnonzero(base & (np.abs(ax - 0.6025) < 0.0026) & (np.abs(Q.nx) > 0.9) & (z < -0.985) & (z > -1.35) & (y > 0.96) & (y < 1.235)))
    # ---- savaş tabanı: sürtünmüş; mürettebatın dolaştığı halkada dönüş yönünde ince çizikler ve aşınmış metal, küçük yağ damlaları
    Q.walkway(np.flatnonzero(base & (Q.pat == P_TREAD) & (ny > 0.8)), 0.9)
    Q.walkway(np.flatnonzero(yaw & (Q.pat == P_TREAD) & (ny > 0.8)), 1.0)
    dk = np.flatnonzero(base & (Q.cls == PAINT) & (ny > 0.9) & (y > 1.245) & (y < 1.275) & (z > -0.98) & (ax < 0.87))
    f = 0.55 * Q.nz_(dk, 6.0, (6.0, 1.0, 4.0), 3) + 0.45 * Q.nz_(dk, 19.0, (1.0, 5.0, 8.0), 2)
    Q.mixc(dk, Q.lin(FLOOR_C)[None] * (0.88 + 0.24 * Q.hi[dk])[:, None], 0.68 + 0.16 * _ss(0.49, 0.53, f))
    R, th = np.hypot(x[dk], z[dk]), np.arctan2(x[dk], z[dk])
    ring = np.exp(-((R - 0.63) / 0.21) ** 2)
    sc = np.asarray(Q.P.fbm(R * 64.0, th * 2.6 + 7.0, np.zeros_like(R) + 2.0, 2), np.float32)
    br = Q.nz_(dk, 9.0, (7.0, 3.0, 2.0), 3)
    Q.mixc(dk, Q.lin(H.BARE_C)[None] * (0.90 + 0.35 * Q.hi[dk])[:, None], 0.62 * ring * _ss(0.60, 0.66, sc) * _ss(0.44, 0.56, br))
    Q.mixc(dk, Q.lin(0x94816A), 0.24 * ring * _ss(0.36, 0.30, sc) * _ss(0.42, 0.56, br))
    f = 0.65 * Q.nz_(dk, 8.0, (1.0, 5.0, 8.0), 3) + 0.35 * Q.nz_(dk, 27.0, (4.0, 1.0, 2.0), 2)
    Q.mixc(dk, Q.lin(0x241C15), 0.46 * _ss(0.630, 0.650, f))
    # Sepetin içi: kirli
    ins = np.flatnonzero(base & (Q.cls == PAINT) & (z < -1.02) & (z > -1.40) & (ax < 0.785) & (y > 1.24) & (y < 1.58))
    Q.mixc(ins, Q.lin(H.GRIME_C), 0.26 + 0.10 * _ss(0.46, 0.54, Q.nz_(ins, 9.0, (1.0, 7.0, 2.0), 3)))
    # ---- üste bakan yüzler: ince, taneli, açık toz (burun, çamurluk, döşeme); dik yüzler temiz
    tk = np.zeros(len(x), np.float32)
    for (m, v) in ((gls, 0.72), (grd, 0.88), (base & (y > 1.24) & (y < 1.28), 0.36), (rb, 0.5), ((yaw | gun), 0.5)):
        tk[m] = v
    tk[rear] = 0.18
    ui = np.flatnonzero(body & (Q.cls == PAINT) & (ny > 0.45) & (y > 0.74) & (tk > 0))
    f = 0.5 * Q.nz_(ui, 14.0, (3.0, 1.0, 9.0), 3) + 0.5 * Q.nz_(ui, 38.0, (1.0, 8.0, 2.0), 2)
    Q.mixc(ui, Q.lin(TOZ)[None] * (0.90 + 0.20 * Q.hi[ui])[:, None], tk[ui] * _ss(0.45, 0.85, ny[ui]) * (0.11 + 0.10 * _ss(0.48, 0.53, f)))
    # ---- kuytuda ve levha birleşiminde koyu, dar çizgi
    pi_ = np.flatnonzero(body & (Q.cls == PAINT))
    up_ = y[pi_] > 0.93
    n = Q.nz_(pi_, 10.0, (8.0, 2.0, 4.0), 3)
    Q.mixc(pi_, Q.lin(SEAM_C), 0.60 * np.clip((0.70 - Q.AOS[pi_]) / 0.12, 0, 1) * (0.62 + 0.70 * n) * np.where(up_, 1.0, 0.5))
    seams(Q, pi_, H.SEAMS)
    # ---- kenar: açılmış boya, sonra koyu kopmalar
    k = np.full(len(pi_), 0.75, np.float32)
    for (m, v) in ((fr, 1.05), (gls, 1.0), (sh, 1.15), (sd, 0.9), (rb, 0.95), (rear, 0.8), (low, 0.40)):
        k[m[pi_]] = v
    lip = (ax[pi_] > 1.015) & (y[pi_] > 0.76) & (y[pi_] < 1.01)
    k[lip] = 1.35
    k[(ax[pi_] > 1.20) & (y[pi_] > 1.20) & (y[pi_] < 1.27)] = 1.25
    wk = np.where(rear[pi_], 0.45, np.where(low[pi_], 0.30, k))
    Q.worn(pi_, np.where(Q.pat[pi_] == P_WELD, 0.42 * wk, wk), seed=5.0)                       # kaynak sırtı az aşınır
    Q.chips(pi_, k, seed=3.0)
    # ---- akıntılar: her levhada kendi üst kenarından, perçin, menteşe ve kalkan lamalarından aşağı
    rain(Q, np.flatnonzero(fr & (y > 1.262)), 1.668, k=1.0, seed=1.0, L=(0.06, 0.38))
    rain(Q, np.flatnonzero(fr & (y <= 1.262)), 1.262, k=0.85, seed=2.0, L=(0.04, 0.26))
    rain(Q, np.flatnonzero(gls & pt & (ny > 0.88)), 0.955, k=0.75, seed=11.0, L=(0.08, 0.40), pale=0.55, rust=0.25, hmin=0.20)
    rain(Q, np.flatnonzero(gls & pt & (ny <= 0.88) & (y < 0.80)), 0.795, k=0.95, seed=12.0, L=(0.06, 0.36), hmin=0.40)
    rain(Q, np.flatnonzero(sd & pt), 1.236, k=0.9, seed=3.0, L=(0.04, 0.28), pale=0.24)
    shi = np.flatnonzero(sh & (y > 1.855))
    rain(Q, shi, 2.425 + np.clip(ax[shi] - 0.443, 0, 1) * 0.334, k=1.0, seed=4.0, L=(0.06, 0.48), pale=0.30)
    rain(Q, np.flatnonzero(sh & (y <= 1.845)), 1.842, k=0.9, seed=5.0, L=(0.04, 0.32))
    ch = yaw & pnt & (np.abs(Q.nx) > 0.8) & (y > 1.35) & (y < 2.02) & (z < 0.40)
    rain(Q, np.flatnonzero(ch), 1.90, k=0.8, seed=6.0, L=(0.05, 0.34), pale=0.22)
    rv_ = rb & (np.abs(ny) < 0.4)
    rain(Q, np.flatnonzero(rv_ & (z > -1.47)), 1.578, k=0.9, seed=7.0, L=(0.04, 0.28))
    rain(Q, np.flatnonzero(rv_ & (z <= -1.47)), 1.492, k=0.9, seed=8.0, L=(0.04, 0.24))
    ts = base & pt & (ax > H.HULL_X - 0.02) & (ax < H.HULL_X + 0.02) & (y < 0.915) & (np.abs(ny) < 0.4)
    rain(Q, np.flatnonzero(ts), 0.905, k=0.8, seed=9.0, L=(0.06, 0.40), pale=0.14)
    rain(Q, en[ny[en] > 0.45], 1.195, k=1.0, seed=13.0, L=(0.08, 0.42), pale=0.12, rust=0.40)
    rain(Q, en[ny[en] <= 0.45], 0.768, k=1.1, seed=10.0, L=(0.06, 0.38), pale=0.16, rust=0.34)
    nb, nw = Near(Q, base & pt & ~muf & ~trk & (y > 0.30)), Near(Q, yaw & pnt)
    sb, sw = ([s_ for s_ in H.SPOTS if s_[3] == nm] for nm in ('base', 'yaw'))
    clips = []                                                               # kalkanın kırımındaki lamaların alt ucu
    for (M, xs) in ((shield_frame(S0, S0, S1, SB0), (0.500, 0.602, 0.704)), (shield_frame(CK, (0, SK, 0.78), (1, SK, 0.78), CB_), (0.074,))):
        nl_ = M.to_3x3() @ Vector((0, 0, 1))
        for cx_ in xs:
            u_, v_ = fproj(M, [(cx_, SK)])[0]
            for dx_ in (-0.013, 0.014):
                c_ = M @ Vector((u_ + dx_, v_ - 0.033, 0.0))
                clips += [((s * c_.x, c_.y, c_.z), (s * nl_.x, nl_.y, nl_.z), 0.011, 'yaw') for s in (1, -1)]
    extra = [((sx * 0.105, 1.165, 1.10), (0.0, 0.22, 0.97), 0.016, 'base') for sx in (-1, 1)]
    rings(Q, nb, [s_ for s_ in sb if s_[0][1] > 0.62], k=0.9, seed=1.0)
    rings(Q, nw, sw, k=0.9, seed=2.0)
    drips(Q, nb, sb + extra, seed=1.0)
    drips(Q, nw, sw + clips, seed=2.0)
    DM = H.deck_M(0.0, -1.515)
    dn_ = tuple(DM.to_3x3() @ Vector((0, 0, 1)))
    grip = [(tuple(DM @ Vector((s * 0.300 + dx, -0.182, 0.006))), dn_, 0.012, 'base') for s in (1, -1) for dx in (-0.055, -0.02, 0.03, 0.055)]
    grip += [((s * u, 0.752, -1.728), (0.0, 0.10, -0.995), 0.014, 'base') for s in (1, -1) for u in (0.245, 0.31, 0.352)]
    drips(Q, nb, grip, k=1.2, L=(0.08, 0.30), seed=5.0, col=0x1B1511, p=1.0, wmin=0.0085)
    # Kıl gibi ince, sık izler (bir doku enli): dik levhaların üst kenarından
    for (m, tp, sd_, kk) in ((fr & (y > 1.262), 1.668, 21.0, 0.80), (fr & (y <= 1.262), 1.262, 22.0, 0.65), (sd & pt, 1.236, 23.0, 0.60), (gls & pt & (ny <= 0.88) & (y < 0.80), 0.795, 24.0, 0.70),
                             (rv_ & (z > -1.47), 1.578, 25.0, 0.60), (rv_ & (z <= -1.47), 1.492, 26.0, 0.60), (sh & (y <= 1.845), 1.842, 27.0, 0.65), (ch, 1.90, 28.0, 0.55)):
        rain(Q, np.flatnonzero(m), tp, k=kk, seed=sd_, every=0.034, p=0.55, L=(0.02, 0.20), pale=0.66, rust=0.16, wd=(0.0047, 0.0006), hmin=0.40)
    rain(Q, shi, 2.425 + np.clip(ax[shi] - 0.443, 0, 1) * 0.334, k=0.70, seed=29.0, every=0.034, p=0.55, L=(0.02, 0.24), pale=0.66, rust=0.16, wd=(0.0047, 0.0006), hmin=0.40)
    # ---- burundaki bakım kapaklarının kenarı ve dallanan kılcal çizikler
    gi = np.flatnonzero(gls & (Q.cls == PAINT))
    hatch_rims(Q, gi)
    hairlines(Q, gi, [(-0.16, 0.03, 0.62), (-0.10, 0.12, 0.40), (-0.22, 0.28, 0.42), (0.07, 0.05, 0.30), (0.20, 0.34, 0.36), (-0.50, 0.20, 0.30), (0.52, 0.42, 0.30), (-0.05, 0.50, 0.34)], seed=7)
    # ---- ince çizikler: burun levhası, çamurluklar, indirilen yan levhalar, kalkan
    scratches(Q, np.flatnonzero(gls & (Q.cls == PAINT) & (ny > 0.6)), 62, (0.2, 0, 1), seed=11, L=(0.025, 0.15), spread=0.55, k=0.34)
    for s in (1, -1):
        scratches(Q, np.flatnonzero(grd & (Q.cls == PAINT) & (ny > 0.6) & (s * x > 0)), 62, (0, 0, 1), seed=21 + s, L=(0.025, 0.17), spread=0.45, k=0.33)
        scratches(Q, np.flatnonzero(base & (Q.cls == PAINT) & (ny > 0.8) & (y > 1.24) & (y < 1.28) & (s * x > 0.87)), 34, (0.5, 0, 1), seed=31 + s, L=(0.03, 0.16), spread=0.7, k=0.24)
        scratches(Q, np.flatnonzero(sh & (Q.nz > 0.3) & (s * x > 0.2)), 20, (0.6, 1, 0), seed=41 + s, L=(0.025, 0.10), spread=0.7, k=0.24)
    # ---- el ve ayakla aşınan yerler
    hb = np.flatnonzero(base & (Q.cls == PAINT) & (y > 0.75))
    for j, (c, r, kk) in enumerate(HANDWEAR):
        Q.handwear(hb, c, r, k=kk, seed=0.7 * j)
    ra = np.flatnonzero(base & (Q.cls == PAINT) & (y > 1.965))
    for j, (c, r, kk) in enumerate(HANDRAIL):
        Q.handwear(ra, c, r, k=kk, seed=1.3 * j + 4.0, tube=True)
    yw = np.flatnonzero((yaw | gun) & (Q.cls == PAINT))
    for j, (c, r, kk) in enumerate(HANDWEAR_YAW):
        Q.handwear(yw, c, r, k=kk, seed=0.9 * j + 2.0)
    # ---- minderler: koyu, griye çalan yeşil kumaş; oturulan yerde solmuş, kenarda kirli
    cu = np.flatnonzero((base | yaw) & (Q.cls == CANVAS))
    n = Q.nz_(cu, 6.0, (2.0, 2.0, 8.0), 3)
    Q.C[cu] = Q.lin(0x43443A)[None] * np.clip(Q.kf(cu, CLOTH_C), 0.5, 1.5)[:, None]
    Q.mixc(cu, Q.lin(0x5E5C4C)[None] * (0.9 + 0.2 * Q.hi[cu])[:, None], 0.34 * _ss(0.46, 0.66, n))
    Q.mixc(cu, Q.lin(0x24231D), 0.42 * _ss(0.50, 0.32, n))
    # ---- silah çeliği: nötr, hafif sıcak; şarjörler mat, fosfatlı koyu çelik
    mg = (base | gun) & Q.mark(J.MAGC) & (Q.cls == STEEL)
    mi = np.flatnonzero(mg)
    if len(mi):
        v = Q.C[mi].sum(-1) / float(Q.lin(J.MAGC).sum())
        Q.C[mi] = Q.lin(0x3B3630)[None] * (np.clip(v, 0.6, 1.6) * (0.85 + 0.3 * Q.hi[mi]))[:, None]
        Q.set_cls(mi, RUBBER)
        Q.GL[mi] += 0.16
    gunmetal(Q, np.flatnonzero((yaw | gun | (base & ~trk)) & (Q.cls == STEEL) & ~mg))
    # ---- far camları
    for s in (1, -1):
        Q.lens(np.flatnonzero(base & (Q.cls == GLASS) & (np.abs(x - 0.600 * s) < 0.09) & (z > 1.30)), (0.600 * s, H.gl(0.600, 1.400).y + 0.112))
    fi = np.flatnonzero((base | yaw | gun) & ((Q.cls == PAINT) | (Q.cls == BLACK)))
    finish(Q, fi, np.where(low[fi] | (y[fi] < 0.70), 1.0, np.where(rear[fi], 0.55, 0.38)).astype(np.float32))
    pale(Q)
