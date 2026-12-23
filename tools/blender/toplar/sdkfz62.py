# Sd.Kfz. 6/2 (sdkfz62): 5 t yarım paletli çekicinin (Büssing-NAG BN 9) yük platformunda 3,7 cm Flak 36, 1941–42 görünüşü.
# Kurulan: ikinci seri (kare telli yan kapaklar), iki parçalı kalkan (1941'den: r_03, r_04, r_05, r_08), Notek sol ön çamurlukta
# (BN 9: r_12, r_13), atış duruşu: iki yan kapak dışa yatırılmış (yürüme yolu, üstünde cephane sandıkları: r_03, r_05, r_06, r_18),
# arka kapak dik (r_01, r_07), ön cam kaputun üstüne yatık, branda arka arkalığın üstünde katlı (r_01, r_04, r_19). Ölçüler
# cikti/sdkfz62/plan.md'de (r_01 sol 3/4, r_20 profil, r_09 müze topu 0,0034 m/px; belgeli boy 6,325, en 2,26, palet 320 mm,
# ön iz 1,825 m; Flak 36 namlu 3,27 m alev gizleyiciyle, muylu ayak tablasından 0,90 m: TTT 39).
# Ön yüz r_04 (Atina 1941) ve r_13'ten (Poznań müzesi): radyatör kabuğu dar, üç bölmeli dik çubuklu ızgara, kabuğun altında ortada
# tek satırlı plaka; tampon yok, çamurlukların arasında kanal kesitli ön traverten ve ortasında çeki çenesi.
# Eksenler: x yan (+x aracın solu), y yukarı, z ileri; yer y=0; köken topun dönüş ekseni (traverten önünden 4,20 m geride).
# Parçalar: base (şasi, ön dingil, kaput, çamurluklar, kabin, platform, kapaklar, sandıklar, palet örtüleri, yürüyüş takımı, topun
# üç kollu ayağı), yaw (döner tabla, iki yan duvar, sağda el çarkları ve nişangâh kolu, nişancı selesi, solda dolduranın ızgaralı
# basamağı ve tarak tablası, alt kalkan), lp0 (Flakvisier 36: beşikle paralel döner), pitch (beşik, iki silindir, yükseliş yayı,
# solda besleme oluğu ve 6'lık tarak, üst kalkan), la0/lb0, la1/lb1 (iki denge silindiri), recoil (namlu, kılıf, kama gövdesi,
# alev gizleyici, kurma kolu).
# Boya: RAL 7021 Dunkelgrau (A.H.M. 1940 Nr. 864; 1943 Şubat'ına dek; araç 1941–42'de Balkanlar ve Rusya'da), birlik eli boya yok;
# Balkenkreuz yok (Luftwaffe'nin zırhsız Flak aracı; haç zırhlı araçlara verilirdi, hiçbir 6/2 fotoğrafında yok).
import math, os, sys
import bmesh
import numpy as np
from mathutils import Vector, Matrix
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from toplar_kit import *
import _dhalb as H

BOYA = 0x4A4F51        # RAL 7021 Dunkelgrau (oyunun paleti: structures.ts GUN_PAINT sdkfz62 'ger')
INT_C = 0x6D3D2B       # işaret: kabinin içi (boya kancası Dunkelgrau'ya çevirir, aşağıda kir)
MESH_C = 0x3D6D2B      # işaret: kapak telleri (kanca boya, pas, toz)
DECK_C = 0x2B3D6D      # işaret: platform tabanı (baklava sac; kanca boya, ayak izi, çıplak metal)
CANV_C = 0x55574F      # branda (A.H.M. 687/1938: branda da boyanır; koyu gri-yeşil)
SEAT_C = 0x3A3129      # minderler (koyu kahve suni deri; açık ton tozla beyaz görünüyordu)
AMMO_C = 0x55594C      # 3,7 cm çelik cephane sandığı (renk belgesiz: Feldgrau'ya yakın)
PROJ_C = 0x8F7D3C      # 3,7 cm Sprenggranate: sarı boyalı mermi (tahmin)
GUNM_C = 0x2E3134      # kama gövdesi, kılavuz, ayar parçaları: fosfatlı çelik
PRIMER = 0x5C3A2E
WEAR = 0.95            # sahada iki yıl (1941–42)
DUST = 0x8C826E        # Balkan ve Rusya yaz tozu
MUD = 0x4E4334
RUST = 0x6B3B1F
BEVEL = 0.006
SOOT = 0.30
LOD_TRIS = (24000, 4600)

PITCH = (0.0, 2.01, -0.15)
TIP = (0.0, 0.24, 3.10)
TIPS = [TIP]
ELEV = (-8.0, 85.0)
RECOIL = (0.15, 0.15)

RUST_SRC = []          # (nokta, en, boy): altına pas akıntısı; dünya koordinatı
WEAR_SRC = []          # (nokta, yarıçap): el ve ayak değen yerler
EXHAUST = (-0.80, 0.33, 2.94)

ZA = 3.72              # ön dingil
YD, XD = 1.15, 1.10    # platform tabanı, yarı eni
ZK, ZP = 1.28, -1.90   # platformun önü (kabin arkası) ve arkası
YG = 0.99              # palet örtüsünün üstü
XC, YC = 0.98, 1.64    # kabin yan sacı ve üst kenarı
BW = 0.56              # kapak yüksekliği


def X(s, p):
    return (s * p[0], p[1], p[2])


def XS(s, P):
    return [X(s, p) for p in P]


def uvw_M(u, v, w, o):
    """Sütunları u, v, w ve öteleme o olan dönüşüm."""
    M = Matrix.Identity(4)
    for r in range(3):
        M[r][0], M[r][1], M[r][2], M[r][3] = u[r], v[r], w[r], o[r]
    return M


def band(g, A, B, col=None, cls=PAINT, lvl=None, closed=True, want=None, pat=None):
    """İki eş nokta dizisi arasında şerit; want(p, n) yüzün bakacağı yön."""
    bm = bmesh.new()
    va = [bm.verts.new(tuple(p)) for p in A]
    vb = [bm.verts.new(tuple(p)) for p in B]
    n = len(A)
    for i in range(n if closed else n - 1):
        j = (i + 1) % n
        try:
            bm.faces.new((va[i], va[j], vb[j], vb[i]))
        except ValueError:
            pass
    if want:
        H._orient(bm, want)
    g.put(bm, col, cls, pat, lvl=lvl)


def plate3(g, M, outer, holes=(), t=0.01, col=None, back_col=None, lvl=None, back=True, edge=True, pat=None, cls=PAINT):
    """Yerel (u, v) çokgeni M ile: ön yüz w=0 (+w), arka yüz w=−t; ön, arka, kenar ve delik duvarları ayrı adalar."""
    def P(u, v, w):
        return tuple(M @ Vector((u, v, w)))
    n = (M.to_3x3() @ Vector((0, 0, 1))).normalized()
    H.poly(g, [P(u, v, 0) for (u, v) in outer], n, col, cls, pat=pat, lvl=lvl, holes=[[P(u, v, 0) for (u, v) in h] for h in holes])
    if back:
        H.poly(g, [P(u, v, -t) for (u, v) in outer], -n, back_col if back_col is not None else col, cls, lvl=lvl,
               holes=[[P(u, v, -t) for (u, v) in h] for h in holes])
    if edge:
        cu = sum(u for u, v in outer) / len(outer)
        cv = sum(v for u, v in outer) / len(outer)
        C0 = Vector(P(cu, cv, -t / 2))
        band(g, [P(u, v, 0) for (u, v) in outer], [P(u, v, -t) for (u, v) in outer], col, cls, lvl=lvl, want=lambda p, nn: p - C0)
        for h in holes:
            hu = sum(u for u, v in h) / len(h)
            hv = sum(v for u, v in h) / len(h)
            Ch = Vector(P(hu, hv, -t / 2))
            band(g, [P(u, v, 0) for (u, v) in h], [P(u, v, -t) for (u, v) in h], col, cls, lvl=lvl, want=lambda p, nn, Ch=Ch: Ch - p)


def zy_M(s, x):
    """Yan levha çerçevesi: yerel (u, v, w) = (−s·z, y, dışa); w=0 yüzü x = s·x'te, aracın dışına bakar."""
    return uvw_M((0, 0, -s), (0, 1, 0), (s, 0, 0), (s * x, 0, 0))


def side_plate(g, s, x, outer, holes=(), t=0.004, col=None, back_col=None, lvl=None, pat=None, back=True, edge=True):
    """(z, y) çokgeninden x = s·x düzleminde levha (dış yüz s yönüne, t içe)."""
    f = lambda P_: [(-s * z, y) for (z, y) in P_]
    plate3(g, zy_M(s, x), f(outer), [f(h) for h in holes], t, col, back_col, lvl, back, edge, pat)


def xy_M(z, facing=1):
    """Ön/arka levha çerçevesi: yerel (u, v, w) = (facing·x, y, facing·z dışa)."""
    return uvw_M((facing, 0, 0), (0, 1, 0), (0, 0, facing), (0, 0, z))


def face_plate(g, z, facing, outer, holes=(), t=0.004, col=None, back_col=None, lvl=None, pat=None, back=True, edge=True):
    """(x, y) çokgeninden z düzleminde levha; ön yüz facing (+1 ileri, −1 geri) yönüne, t arkaya."""
    f = lambda P_: [(facing * x, y) for (x, y) in P_]
    plate3(g, xy_M(z, facing), f(outer), [f(h) for h in holes], t, col, back_col, lvl, back, edge, pat)


def flat_M(y, up=1):
    """Yatay levha: yerel (u, v, w) = (x, −up·z, up·y); w=0 yüzü y'de, up yönüne bakar."""
    return uvw_M((1, 0, 0), (0, 0, -up), (0, up, 0), (0, y, 0))


def flat_plate(g, y, outer, holes=(), t=0.004, col=None, back_col=None, lvl=None, pat=None, up=1, back=True, edge=True):
    """(x, z) çokgeninden yatay levha (üst yüz y'de)."""
    f = lambda P_: [(x, -up * z) for (x, z) in P_]
    plate3(g, flat_M(y, up), f(outer), [f(h) for h in holes], t, col, back_col, lvl, back, edge, pat)


def gsheet(g, G, out, t=0.004, col=None, back_col=None, lvl=None, pat=None, cls=PAINT, edges=True, back_lvl=None):
    """Izgara yüzey G[satır][sütun] (Vector), içe t kalınlık; out(p) dışa yön. Dış yüz, iç yüz ve dört kenar şeridi.
    back_lvl: iç yüz ve kenarların düzeyi (1: uzak görünüşte yalnız dış yüz kalır; ince çift yüzlü sac seyreltmede dikenleşiyordu)."""
    R, C = len(G), len(G[0])
    N = []
    for i in range(R):
        row = []
        for j in range(C):
            a = G[min(i + 1, R - 1)][j] - G[max(i - 1, 0)][j]
            b = G[i][min(j + 1, C - 1)] - G[i][max(j - 1, 0)]
            n = a.cross(b)
            o = Vector(out(G[i][j]))
            if n.length < 1e-9:
                n = o.copy()
            n.normalize()
            if n.dot(o) < 0:
                n = -n
            row.append(n)
        N.append(row)
    I = [[G[i][j] - N[i][j] * t for j in range(C)] for i in range(R)]

    blv = lvl if back_lvl is None else max(lvl or 0, back_lvl)

    def surf(P_, sgn, colr, p_, lv):
        bm = bmesh.new()
        vs = [[bm.verts.new(tuple(P_[i][j])) for j in range(C)] for i in range(R)]
        for i in range(R - 1):
            for j in range(C - 1):
                try:
                    bm.faces.new((vs[i][j], vs[i + 1][j], vs[i + 1][j + 1], vs[i][j + 1]))
                except ValueError:
                    pass
        H._orient(bm, lambda p, nn: Vector(out(p)) * sgn)
        g.put(bm, colr, cls, p_, lvl=lv)
    surf(G, 1, col, pat, lvl)
    if t <= 0:
        return
    surf(I, -1, back_col if back_col is not None else col, None, blv)
    if not edges:
        return
    for (A, B, d) in (([G[0][j] for j in range(C)], [I[0][j] for j in range(C)], G[0][C // 2] - G[1][C // 2]),
                      ([G[R - 1][j] for j in range(C)], [I[R - 1][j] for j in range(C)], G[R - 1][C // 2] - G[R - 2][C // 2]),
                      ([G[i][0] for i in range(R)], [I[i][0] for i in range(R)], G[R // 2][0] - G[R // 2][1]),
                      ([G[i][C - 1] for i in range(R)], [I[i][C - 1] for i in range(R)], G[R // 2][C - 1] - G[R // 2][C - 2])):
        band(g, A, B, col, cls, lvl=blv, closed=False, want=lambda p, nn, d=d: d)


def wire_grid(g, M, w, h, step, r=0.0018, col=MESH_C, lvl=1):
    """Kare tel örgü: M'nin yerel (u, v) düzleminde w × h, iki yönde step aralıklı tel. v yönündeki teller w = r'de, u yönündekiler
    w = 3r'de (üst üste biner). Her tel kapaksız dört yüzlü (baklava kesitli) çubuk; her yüz telin ekseninden dışa çevrilir."""
    bm = bmesh.new()
    nrm = Vector((0, 0, 1))

    def bar(a, b, wz):
        a = Vector(a) + nrm * wz
        b = Vector(b) + nrm * wz
        d = (b - a).normalized()
        side = nrm.cross(d).normalized()
        q = [side * r, nrm * r, -side * r, -nrm * r]
        va = [bm.verts.new(tuple(M @ (a + o))) for o in q]
        vb = [bm.verts.new(tuple(M @ (b + o))) for o in q]
        ca, cb = M @ a, M @ b
        ax = (cb - ca).normalized()
        for k in range(4):
            k2 = (k + 1) % 4
            f = [va[k], va[k2], vb[k2], vb[k]]
            P_ = [v.co.copy() for v in f]
            fc = (P_[0] + P_[1] + P_[2] + P_[3]) * 0.25
            out = fc - (ca + ax * (fc - ca).dot(ax))
            if (P_[1] - P_[0]).cross(P_[3] - P_[0]).dot(out) < 0:
                f = f[::-1]
            bm.faces.new(f)
    nu = max(1, int(round(w / step)))
    nv = max(1, int(round(h / step)))
    for i in range(1, nu):
        u = -w / 2 + w * i / nu
        bar((u, -h / 2, 0), (u, h / 2, 0), r)
    for j in range(1, nv):
        v = -h / 2 + h * j / nv
        bar((-w / 2, v, 0), (w / 2, v, 0), 3 * r)
    g.put(bm, col, PAINT, None, lvl=lvl)


def angle_bar(g, p0, p1, a, t, out1, out2, col=None, lvl=None):
    """Köşebent: p0→p1 boyunca, iki kanat out1 ve out2 yönlerinde (a kanat eni, t kalınlık)."""
    p0, p1 = Vector(p0), Vector(p1)
    o1, o2 = Vector(out1).normalized(), Vector(out2).normalized()
    for (oa, ob) in ((o1, o2), (o2, o1)):
        P = [p0, p0 + oa * a, p1 + oa * a, p1]
        Q = [p + ob * t for p in P]
        hexa(g, [tuple(P[0]), tuple(P[1]), tuple(Q[1]), tuple(Q[0]), tuple(P[3]), tuple(P[2]), tuple(Q[2]), tuple(Q[3])], col, PAINT, lvl=lvl)


def hole_disc(g, c, nrm, r, col, cls, seg=12, lvl=None):
    up = (0, 1, 0) if abs(Vector(nrm).normalized().y) < 0.9 else (1, 0, 0)
    with g.at(basis(c, nrm, up)):
        H.disc(g, (0, 0, 0), 'z', r, col, cls, n=seg, lvl=lvl)


def ellipse_q(cz, cy, a, b, n, z_sign=1, y_sign=1, phi0=0.0, phi1=90.0):
    """Çeyrek elips noktaları (z, y): φ 0'da (cz, cy + y_sign·b), 90'da (cz + z_sign·a, cy)."""
    out = []
    for k in range(n + 1):
        f = math.radians(phi0 + (phi1 - phi0) * k / n)
        out.append((cz + z_sign * a * math.sin(f), cy + y_sign * b * math.cos(f)))
    return out


def path_frame(P):
    """(z, y) çizgisi boyunca birim teğet ve dışa normal (çizginin solu: z ileri giderken yukarı)."""
    F = []
    for i in range(len(P)):
        a, b = P[max(0, i - 1)], P[min(len(P) - 1, i + 1)]
        tz, ty = b[0] - a[0], b[1] - a[1]
        L = math.hypot(tz, ty) or 1.0
        tz, ty = tz / L, ty / L
        F.append(((tz, ty), (-ty, tz)))
    return F


def hinge8(g, c, axis, r, L, knuckles=3, lvl=None):
    """Hafif menteşe (kitin menteşesinin 8 kenarlı, pahsız eşi): boğumlar ve pim; küçük kapak menteşeleri için."""
    with g.at(Tr(*c) @ frame(axis)):
        step = L / knuckles
        for k in range(knuckles):
            cyl(g, (0, 0, -L / 2 + step * (k + 0.5)), r, step * 0.92, 'z', None, PAINT, n=8, lvl=lvl)
        cyl(g, (0, 0, 0), r * 0.42, L + r * 0.6, 'z', BRIGHT_C, BRIGHT, n=6, lvl=lvl)


def plate_frame(g, c, facing, w, h, lvl=1):
    """Boş plaka çerçevesi (yazısız): taban sacı, dört kenar çıtası, iki cıvata; c ön yüzün ortası."""
    with g.at(basis(c, facing, (0, 1, 0))), g.lvl(lvl):
        box(g, (0, 0, -0.003), (w, h, 0.006), None, PAINT, bev=0.0015)
        for sy in (-1, 1):
            box(g, (0, sy * (h / 2 - 0.003), 0.002), (w, 0.006, 0.006), None, PAINT)
        for sx in (-1, 1):
            box(g, (sx * (w / 2 - 0.003), 0, 0.002), (0.006, h, 0.006), None, PAINT)
            H.nut(g, (sx * (w / 2 - 0.04), 0.0, 0.0), (0, 0, 1), 0.012)


# ================================================================ şasi, ön dingil, egzoz
def chassis(g):
    with g.lvl(1):
        for s in (1, -1):
            # Şasi rayı (U kesit, ağzı içe): gövde, üst ve alt başlık
            boxr(g, s * 0.426, s * 0.434, 0.52, 0.72, -1.95, 4.20, STEEL_C, PAINT)
            for yy in (0.524, 0.716):
                boxr(g, s * 0.36, s * 0.434, yy - 0.004, yy + 0.004, -1.95, 4.20, None, PAINT)
            # Platformun boyuna altlığı (raylar üstünde kutu kiriş)
            boxr(g, s * 0.39, s * 0.47, 0.72, 1.02, -1.88, 1.26, None, PAINT, bev=0.004)
            # Palet örtüsünün iç sacı (örtüden aşağı; paletle şasi arası, içe bakar)
            side_plate(g, -s, -0.62, [(2.45, YG), (-1.20, YG), (-1.20, 0.80), (2.45, 0.80)], t=0.004)
        for zz in (4.12, 3.05, 2.05, 0.95, -0.25, -1.20, -1.86):
            boxr(g, -0.43, 0.43, 0.58, 0.68, zz - 0.035, zz + 0.035, STEEL_C, PAINT)
        # Platform kirişleri (tabanın altında, U)
        for zz in (1.10, 0.35, -0.40, -1.15, -1.86):
            boxr(g, -XD, XD, 1.03, 1.14, zz - 0.035, zz + 0.035, None, PAINT)
        # Motor karteri, şanzıman, diferansiyel ve son tahrik boruları
        boxr(g, -0.22, 0.22, 0.47, 0.70, 2.75, 3.80, 0x3A3B39, STEEL, bev=0.02)
        boxr(g, -0.20, 0.20, 0.44, 0.72, 1.70, 2.62, 0x3A3B39, STEEL, bev=0.02)
        lathe(g, (0, 0.47, 2.40), 'x', [(0.0, -0.26), (0.13, -0.26), (0.16, -0.12), (0.16, 0.12), (0.13, 0.26), (0.0, 0.26)], None, PAINT, n=18)
        for s in (1, -1):
            cylp(g, (s * 0.26, 0.46, 2.40), (s * 0.56, 0.46, 2.40), 0.075, None, PAINT, n=14)
        # Burulma çubuğu boruları (iki yanın salıncak kollarının yatakları arasında)
        for zz in (-0.535, -0.12, 0.295, 0.71, 1.125, 1.54):
            cylp(g, (-0.50, 0.389 + 0.07, zz + 0.22), (0.50, 0.389 + 0.07, zz + 0.22), 0.032, STEEL_C, STEEL, n=10)
        # Kardan mili (şanzımandan diferansiyele)
        cylp(g, (0, 0.55, 1.72), (0, 0.50, 2.20), 0.035, STEEL_C, STEEL, n=10)


def front_axle(g):
    for s in (1, -1):
        H.tyre_wheel(g, (s * 0.9125, 0.44, ZA), 0.44, 0.21, s, nuts=6, core=True)
    # I kirişli dingil, pivot yuvaları, rot kolları, rot
    sweep(g, [(-0.74, 0.45, ZA), (0.74, 0.45, ZA)], ibeam(0.09, 0.06, 0.011, 0.013), None, PAINT, up=(0, 1, 0))
    for s in (1, -1):
        cyl(g, (s * 0.76, 0.45, ZA), 0.038, 0.18, 'y', None, PAINT, n=12)
        cylp(g, (s * 0.76, 0.44, ZA), (s * 0.82, 0.44, ZA), 0.045, None, PAINT, n=12)
        with g.lvl(1):
            cylp(g, (s * 0.76, 0.42, ZA), (s * 0.70, 0.42, ZA - 0.18), 0.017, None, PAINT, n=8)
        H.nut(g, (s * 0.76, 0.545, ZA), (0, 1, 0), 0.032)
        H.nut(g, (s * 0.76, 0.355, ZA), (0, -1, 0), 0.032)
    with g.lvl(1):
        cylp(g, (-0.70, 0.42, ZA - 0.18), (0.70, 0.42, ZA - 0.18), 0.016, None, PAINT, n=8)
        tube(g, [(0.70, 0.42, ZA - 0.18), (0.62, 0.50, ZA - 0.45), (0.46, 0.58, ZA - 0.75)], 0.015, None, PAINT, n=8)
    # Enine yaprak makas (belgesiz: öbür Alman yarım paletlileri gibi varsayıldı)
    for k in range(6):
        hl = 0.64 - 0.09 * k
        pts = []
        for j in range(13):
            x = -hl + 2 * hl * j / 12
            pts.append((x, 0.60 - 0.012 * k - 0.07 * (x / 0.64) ** 2, ZA))
        sweep(g, pts, [(-0.0055, -0.032), (0.0055, -0.032), (0.0055, 0.032), (-0.0055, 0.032)], STEEL_C, STEEL, up=(0, 0, 1),
              lvl=0 if k < 2 else 1)
    with g.lvl(1):
        for s in (1, -1):
            cyl(g, (s * 0.64, 0.51, ZA), 0.019, 0.075, 'z', STEEL_C, STEEL, n=10)
            for dz in (-0.045, 0.045):
                box(g, (s * 0.645, 0.49, ZA + dz), (0.032, 0.08, 0.008), STEEL_C, STEEL, bev=0.002)
        for dx in (-0.055, 0.055):
            for dz in (-0.045, 0.045):
                cylp(g, (dx, 0.54, ZA + dz), (dx, 0.63, ZA + dz), 0.010, STEEL_C, STEEL, n=6)
        box(g, (0, 0.532, ZA), (0.15, 0.015, 0.11), STEEL_C, STEEL, bev=0.003)
    RUST_SRC.append(((0.0, 0.53, ZA + 0.055), 0.08, 0.1))


def exhaust(g):
    """Susturucu sağda, ön tekerle zincir dişlisi arasında, basamağın ve şasi rayının altında (yeri tahmin); çıkış aşağı."""
    x0, x1, yy, zz = -0.32, -0.78, 0.42, 3.02
    lathe(g, ((x0 + x1) / 2, yy, zz), 'x', [(0.0, -0.235), (0.07, -0.235), (0.085, -0.22), (0.085, 0.22), (0.07, 0.235), (0.0, 0.235)],
          H.MUF_C, PAINT, n=18)
    with g.lvl(1):
        for xx in (-0.40, -0.70):
            torus(g, (xx, yy, zz), 'x', 0.088, 0.006, H.MUF_C, PAINT, n=18, m=5)
        tube(g, [(-0.24, 0.78, 3.25), (-0.26, 0.62, 3.20), (-0.29, 0.48, 3.08), (-0.30, 0.44, 3.035), (x0 + 0.005, yy, zz)], 0.03, H.MUF_C,
             PAINT, n=8)
        # Askılar: içte şasi rayının alt başlığına, dışta basamağın altına
        box(g, (-0.40, 0.512, zz), (0.025, 0.03, 0.02), None, PAINT)
        box(g, (-0.68, 0.58, zz), (0.025, 0.16, 0.02), None, PAINT)
    tube(g, [(x1 - 0.005, yy, zz), (-0.795, yy - 0.01, zz - 0.03), (-0.80, yy - 0.04, 2.95), (-0.80, 0.33, 2.94)], 0.024, H.MUF_C, PAINT, n=8)
    hole_disc(g, (-0.80, 0.328, 2.94), (0, -1, 0), 0.019, 0x0B0A09, BLACK, seg=8)


# ================================================================ kaput, ızgara, çamurluklar, farlar, ön traverten
def bonnet_w(z):
    return 0.42 - (z - 2.55) / 1.40 * 0.04


def bonnet_t(z):
    return 1.60 - (z - 2.55) / 1.40 * 0.03


def bonnet_sec(z, nside=4):
    """Kaputun z'deki kesiti (soldaki alt köşeden sağdakine): dik yanlar, yuvarlak üst köşeler, hafif kubbe."""
    w, t, r = bonnet_w(z), bonnet_t(z), 0.11
    pts = []
    for k in range(nside):
        pts.append((w, 0.90 + (t - r - 0.90) * k / nside))
    for k in range(6):
        a = math.pi / 2 * k / 5
        pts.append((w - r + r * math.cos(a), t - r + r * math.sin(a)))
    for k in range(1, 6):
        x = (w - r) * (1 - 2 * k / 6)
        pts.append((x, t + 0.014 * (1 - (x / (w - r)) ** 2)))
    for k in range(6):
        a = math.pi / 2 + math.pi / 2 * k / 5
        pts.append((-(w - r) + r * math.cos(a), t - r + r * math.sin(a)))
    for k in range(1, nside + 1):
        pts.append((-w, t - r - (t - r - 0.90) * k / nside))
    return pts


def bonnet(g):
    zs = [2.55 + 1.40 * k / 10 for k in range(11)]
    G = [[Vector((x, y, z)) for (x, y) in bonnet_sec(z)] for z in zs]
    gsheet(g, G, lambda p: (p.x, p.y - 1.25, 0), t=0.003, back_col=0x2A2A28, back_lvl=1)
    with g.lvl(1):
        # Ortada boyuna menteşe; üst köşelerde yan kapakların ek yeri; alt kenarda dudak
        t0, t1 = bonnet_t(2.55) + 0.016, bonnet_t(3.95) + 0.016
        cylp(g, (0, t0, 2.56), (0, t1, 3.94), 0.008, None, PAINT, n=8)
        for s in (1, -1):
            tube(g, [(s * (bonnet_w(z) - 0.0535), bonnet_t(z) - 0.0121, z) for z in (2.60, 3.90)], 0.004, 0x2E3032, PAINT, n=5)
            tube(g, [(s * (bonnet_w(2.56) + 0.004), 0.905, 2.56), (s * (bonnet_w(3.94) + 0.004), 0.905, 3.94)], 0.007, None, PAINT, n=6)
    # Panjur paneli: 17 dik panjur (BN 9), çevresinde basık çerçeve; arkasında koyu yarık
    for s in (1, -1):
        z0, z1, y0, y1 = 2.70, 3.45, 1.05, 1.40
        with g.lvl(1):
            fr = []
            for (zz, yy) in ((z0 - 0.03, y0 - 0.03), (z1 + 0.03, y0 - 0.03), (z1 + 0.03, y1 + 0.03), (z0 - 0.03, y1 + 0.03)):
                fr.append(Vector((s * (bonnet_w(zz) + 0.004), yy, zz)))
            tube(g, fr + [fr[0]], 0.006, None, PAINT, n=5, caps=False)
        for k in range(17):
            zz = z0 + (z1 - z0) * (k + 0.5) / 17
            xw = s * (bonnet_w(zz) + 0.001)
            with g.lvl(1):
                lathe(g, (xw, (y0 + y1) / 2, zz), 'y', [(0.0, -(y1 - y0) / 2), (0.011, -(y1 - y0) / 2 + 0.012), (0.013, -(y1 - y0) / 2 + 0.03),
                                                        (0.013, (y1 - y0) / 2 - 0.03), (0.011, (y1 - y0) / 2 - 0.012), (0.0, (y1 - y0) / 2)],
                      None, PAINT, n=4, a0=-math.pi / 2 if s > 0 else math.pi / 2, a1=math.pi / 2 if s > 0 else 3 * math.pi / 2)
                box(g, (xw + s * 0.004, (y0 + y1) / 2, zz - 0.014), (0.006, y1 - y0 - 0.03, 0.006), 0x0E0D0C, BLACK)
        # T mandal panelin önünde altta, kaput kolu önde
        with g.lvl(1):
            xw = s * (bonnet_w(3.50) + 0.006)
            box(g, (xw, 1.06, 3.52), (0.012, 0.03, 0.10), BRIGHT_C, STEEL, bev=0.004)
            box(g, (xw + s * 0.012, 1.06, 3.52), (0.012, 0.08, 0.02), BRIGHT_C, STEEL, bev=0.004)
            xw = s * (bonnet_w(3.78) + 0.003)
            tube(g, [(xw, 1.18, 3.76), (xw + s * 0.03, 1.18, 3.77), (xw + s * 0.03, 1.27, 3.77), (xw, 1.27, 3.76)], 0.006, None, PAINT, n=6)
            WEAR_SRC.append(((xw, 1.22, 3.77), 0.06))
    # Radyatör kapağı ve topuz (kaputun ön üstü: r_01, r_13)
    with g.lvl(1):
        cyl(g, (0.16, bonnet_t(3.88) + 0.02, 3.88), 0.04, 0.03, 'y', BRIGHT_C, STEEL, n=14, bev=0.006)
        cylp(g, (0.30, bonnet_t(3.92) + 0.005, 3.92), (0.30, bonnet_t(3.92) + 0.07, 3.92), 0.007, None, PAINT, n=6)
        sphere(g, (0.30, bonnet_t(3.92) + 0.085, 3.92), 0.02, None, PAINT, n=10, m=5)


def grille(g):
    """Radyatör kabuğu: kaputun ön kesitine oturan çerçeve, üç bölmeli dik çubuklu ızgara (r_04, r_13), üstte boyalı marka levhası,
    altta ortada boş plaka çerçevesi (r_04: marş deliğini örter)."""
    w, t = bonnet_w(3.95) + 0.006, bonnet_t(3.95) + 0.006
    outer = [(w, 0.70)]
    for k in range(6):
        a = math.pi / 2 * k / 5
        outer.append((w - 0.10 + 0.10 * math.cos(a), t - 0.10 + 0.10 * math.sin(a)))
    for k in range(6):
        a = math.pi / 2 + math.pi / 2 * k / 5
        outer.append((-(w - 0.10) + 0.10 * math.cos(a), t - 0.10 + 0.10 * math.sin(a)))
    outer.append((-w, 0.70))
    HX, HY0, HY1 = 0.29, 0.86, 1.47
    hole = rrect(-HX, HY0, HX, HY1, 0.06, n=3)
    plate(g, outer, [hole[::-1]], 3.935, 4.02, 'xy', None, PAINT, bev=0.008)
    with g.lvl(1):
        tube(g, [(x, y, 4.022) for (x, y) in hole] + [(hole[0][0], hole[0][1], 4.022)], 0.008, None, PAINT, n=5, caps=False)
    # Radyatör peteği (koyu), iki ara dikme, her bölmede altı çubuk
    plate(g, rrect(-HX, HY0, HX, HY1, 0.06, n=3), [], 3.94, 3.955, 'xy', 0x1F2021, STEEL, pat=P_PERF)
    sw = 2 * HX / 3
    for xd in (-sw / 2, sw / 2):
        boxr(g, xd - 0.012, xd + 0.012, HY0, HY1, 3.955, 4.015, None, PAINT)
    with g.lvl(1):
        for sec in (-1, 0, 1):
            xa, xb = sec * sw - sw / 2 + 0.014, sec * sw + sw / 2 - 0.014
            for k in range(6):
                xx = xa + (xb - xa) * (k + 0.5) / 6
                boxr(g, xx - 0.003, xx + 0.003, HY0 + 0.005, HY1 - 0.005, 3.958, 4.006, None, PAINT)
        # Marka levhası (boyanmış, yazısız)
        box(g, (0, 1.522, 4.024), (0.22, 0.036, 0.006), None, PAINT, bev=0.002)
    plate_frame(g, (0, 0.795, 4.026), (0, 0, 1), 0.47, 0.105)


def fender_grid(s):
    """Taçlı ön çamurluk: tekerleğin üstünde kemer (yandan), enine taç; dış kenarda aşağı kıvrık dudak."""
    arch = [(4.20, 0.86), (4.235, 0.96), (4.225, 1.06), (4.15, 1.15), (4.02, 1.212), (3.87, 1.238), (3.72, 1.245), (3.57, 1.238),
            (3.43, 1.215), (3.31, 1.172), (3.22, 1.10), (3.16, 1.00), (3.13, 0.90), (3.12, 0.80), (3.12, 0.71)]
    F = path_frame(arch)
    cross = [(0.60, 0.075), (0.66, 0.047), (0.73, 0.021), (0.80, 0.006), (0.86, 0.0), (0.92, 0.004), (0.98, 0.018), (1.03, 0.042),
             (1.062, 0.075), (1.078, 0.11), (1.082, 0.17)]
    G = []
    for (z, y), ((tz, ty), (nz, ny)) in zip(arch, F):
        if (y - 0.44) * ny + (z - ZA) * nz < 0:
            nz, ny = -nz, -ny
        G.append([Vector((s * x, y - ny * d, z - nz * d)) for (x, d) in cross])
    return G


def fenders(g):
    for s in (1, -1):
        G = fender_grid(s)
        gsheet(g, G, lambda p, s=s: Vector((s * (abs(p.x) - 0.86) * 2.5, 0, 0)) + Vector((0, p.y - 0.44, p.z - ZA)).normalized(), t=0.004, back_lvl=1,
               back_col=0x3A3D3E)
        with g.lvl(1):
            tube(g, [row[-1] + Vector((s * 0.003, 0, 0)) for row in G], 0.007, None, PAINT, n=6)
        # İç çamurluk perdesi (kemerin iç kenarından şasiye) ve kaputla çamurluk arasındaki önlük
        side_plate(g, -s, -0.598, [(4.18, 0.85), (4.15, 1.10), (3.87, 1.165), (3.57, 1.165), (3.25, 1.06), (3.13, 0.80), (3.13, 0.66), (4.18, 0.66)],
                   t=0.003, back_col=0x3A3D3E, lvl=1)
        flat_plate(g, 0.895, [(s * 0.40, 2.56), (s * 0.40, 3.95), (s * 0.60, 3.95), (s * 0.60, 2.56)], t=0.003, back_col=0x3A3D3E)
        # Basamak (baklava sac) ve altındaki dirsekler
        flat_plate(g, 0.66, [(s * 0.62, 2.86), (s * 1.10, 2.86), (s * 1.10, 3.13), (s * 0.62, 3.13)], t=0.005, pat=P_TREAD)
        with g.lvl(1):
            for zz in (2.90, 3.08):
                hexa(g, [(s * 0.66, 0.655, zz - 0.015), (s * 1.02, 0.655, zz - 0.015), (s * 1.02, 0.655, zz + 0.015), (s * 0.66, 0.655, zz + 0.015),
                         (s * 0.66, 0.56, zz - 0.012), (s * 0.70, 0.62, zz - 0.012), (s * 0.70, 0.62, zz + 0.012), (s * 0.66, 0.56, zz + 0.012)], None, PAINT)
            box(g, (s * 1.10, 0.645, 2.995), (0.008, 0.035, 0.27), None, PAINT)
            WEAR_SRC.append(((s * 0.86, 0.665, 3.0), 0.16))
        # Genişlik işaret çubuğu (topuzlu), taç üstünde (r_01)
        cz, yy = 3.80, 1.232
        with g.lvl(1):
            cylp(g, (s * 0.96, yy, cz), (s * 0.96, yy + 0.24, cz), 0.006, None, PAINT, n=6)
            sphere(g, (s * 0.96, yy + 0.26, cz), 0.02, None, PAINT, n=10, m=5)
            cyl(g, (s * 0.96, yy + 0.008, cz), 0.022, 0.016, 'y', None, PAINT, n=10, bev=0.004)
    # Farlar: ızgaranın iki yanında, traverten üstünde kısa ayaklarda (karartma kapaklı; r_04, r_13); Notek sol çamurluğun önünde
    for s in (1, -1):
        H.bosch_light(g, (s * 0.46, 0.915, 4.16), H.FWD, r=0.105, cover=True, stem=0.085)
        with g.lvl(1):
            cable(g, (s * 0.44, 0.84, 4.07), (s * 0.40, 0.76, 4.04), 0.02, 0.005, lvl=2)
    H.notek_front(g, (0.74, 1.28, 4.00), H.FWD, r=0.05, stem=0.035)


def front_apron(g):
    """Ön traverten (kanal kesit, ağzı arkaya): çamurlukların iç kenarları arasında; uçlarda cıvatalar, ortada çeki çenesi ve
    zincirli pim (r_13; tampon yok)."""
    face_plate(g, 4.20, 1, [(-0.62, 0.50), (0.62, 0.50), (0.62, 0.725), (-0.62, 0.725)], t=0.006)
    flat_plate(g, 0.725, [(-0.62, 4.08), (0.62, 4.08), (0.62, 4.20), (-0.62, 4.20)], t=0.006)
    flat_plate(g, 0.50, [(-0.62, 4.12), (0.62, 4.12), (0.62, 4.20), (-0.62, 4.20)], t=0.006, up=-1)
    with g.lvl(2):
        for s in (1, -1):
            H.nut_line(g, (s * 0.575, 0.54, 4.201), (s * 0.575, 0.685, 4.201), 3, (0, 0, 1), 0.018)
            H.nut_line(g, (s * 0.46, 0.726, 4.10), (s * 0.30, 0.726, 4.10), 2, (0, 1, 0), 0.016)
    with g.lvl(1):
        boxr(g, -0.08, 0.08, 0.54, 0.68, 4.20, 4.24, None, PAINT, bev=0.006)
        for yy in (0.565, 0.655):
            boxr(g, -0.045, 0.045, yy - 0.012, yy + 0.012, 4.24, 4.34, STEEL_C, STEEL, bev=0.004)
        cylp(g, (0, 0.53, 4.30), (0, 0.70, 4.30), 0.016, STEEL_C, STEEL, n=10)
        sphere(g, (0, 0.708, 4.30), 0.022, STEEL_C, STEEL, n=10, m=5)
    pin_chain(g, (0.045, 0.61, 4.30), (1, 0, 0), L=0.06, r=0.006, chain=0.10)
    RUST_SRC.append(((0.0, 0.54, 4.25), 0.06, 0.14))
    RUST_SRC.append(((0.0, 0.70, 4.205), 0.5, 0.18))


# ================================================================ kabin
def cab(g):
    # Yan saclar: kesik kapı boşluğu (alt kenarı yuvarlak), arkada gömme tutamak; üst kenarda kıvrık dudak
    cut = [(2.385, YC)] + [(2.385 - 0.14 + 0.14 * math.cos(a), 1.20 + 0.14 - 0.14 * math.sin(a)) for a in
                           [math.radians(v) for v in (0, 30, 60, 90)]]
    cut += [(1.86 + 0.12 - 0.12 * math.cos(math.radians(v)), 1.20 + 0.12 - 0.12 * math.sin(math.radians(v))) for v in (90, 60, 30, 0)]
    cut += [(1.86, YC)]
    for s in (1, -1):
        outer = [(2.55, YG), (2.55, 1.60), (2.53, YC)] + cut + [(1.30, YC), (1.28, 1.62), (1.28, YG)]
        grip = [(1.645, 1.29), (1.645, 1.51), (1.635, 1.53), (1.605, 1.53), (1.595, 1.51), (1.595, 1.29), (1.605, 1.27), (1.635, 1.27)]
        side_plate(g, s, XC, outer, [grip], t=0.003, back_col=INT_C)
        # Gömme tutamak: içe basılmış cep (iç duvarlar ve dip)
        with g.lvl(1):
            A = [(s * XC, y, z) for (z, y) in grip]
            B = [(s * (XC - 0.03), y, z) for (z, y) in grip]
            band(g, A, B, None, PAINT, want=lambda p, nn: Vector((0, 1.40 - p.y, 1.62 - p.z)))
            H.poly(g, B, (s, 0, 0), 0x2A2B2A, PAINT)
            WEAR_SRC.append(((s * XC, 1.40, 1.62), 0.07))
            # Kıvrık dudak: üst kenar ve kapı boşluğu
            lip = [(2.53, YC)] + cut + [(1.30, YC)]
            tube(g, [(s * (XC - 0.0015), y + (0.007 if abs(y - YC) < 1e-6 else 0), z) for (z, y) in lip], 0.008, None, PAINT, n=6, caps=False)
            # Perçin sıraları (ön dikiş ve alt kenar)
            H.rv_line(g, (s * (XC + 0.001), 1.05, 2.50), (s * (XC + 0.001), 1.55, 2.50), 7, (s, 0, 0), 0.006)
            H.rv_line(g, (s * (XC + 0.001), 1.02, 2.45), (s * (XC + 0.001), 1.02, 1.35), 12, (s, 0, 0), 0.006)
            WEAR_SRC.append(((s * XC, 1.30, 2.0), 0.12))
            # Ön alt köşede üç yarıklı havalandırma (r_01)
            box(g, (s * (XC + 0.0015), 1.10, 2.455), (0.003, 0.15, 0.12), None, PAINT, bev=0.0015)
            for k in range(3):
                with g.at(Tr(s * (XC + 0.003), 1.05 + 0.045 * k, 2.455) @ Rx(-0.45)):
                    box(g, (s * 0.004, 0.004, 0), (0.008, 0.012, 0.10), None, PAINT, bev=0.002)
                    box(g, (s * 0.0012, -0.008, 0), (0.0025, 0.012, 0.09), 0x0E0D0C, BLACK)
    # Ön (torpido) duvarı: kaputla kabin yanı arasında öne bakan sac; üstte cam menteşe rafı
    for s in (1, -1):
        face_plate(g, 2.55, 1, [(s * 0.42, YG - 0.01), (s * XC, YG - 0.01), (s * XC, 1.60), (s * 0.42, 1.60)], t=0.003, back_col=INT_C)
    flat_plate(g, 1.62, [(-XC, 2.45), (XC, 2.45), (XC, 2.555), (-XC, 2.555)], t=0.004)
    face_plate(g, 2.45, -1, [(-XC + 0.01, 1.12), (XC - 0.01, 1.12), (XC - 0.01, 1.618), (-XC + 0.01, 1.618)], t=0.004, col=INT_C)
    # Ayak tahtası: torpidonun altı (paletler arası tabandan, örtülerin üstünden)
    face_plate(g, 2.452, -1, [(-XC + 0.01, YG), (-0.62, YG), (-0.62, 0.80), (0.62, 0.80), (0.62, YG), (XC - 0.01, YG), (XC - 0.01, 1.125),
                              (-XC + 0.01, 1.125)], t=0.004, col=INT_C)
    # Kabin tabanı (paletler arası)
    flat_plate(g, 0.80, [(-0.62, ZK + 0.002), (0.62, ZK + 0.002), (0.62, 2.44), (-0.62, 2.44)], t=0.005, col=INT_C, pat=P_TREAD)
    with g.lvl(1):
        # Gösterge tablosu: üç saat, düğmeler
        for (xx, r_) in ((0.46, 0.042), (0.30, 0.034), (0.60, 0.034)):
            gauge(g, (xx, 1.47, 2.444), (0, 0, -1), (0, 1, 0), r_, lvl=1)
        for xx in (0.16, 0.10, -0.10):
            cyl(g, (xx, 1.40, 2.44), 0.012, 0.02, 'z', BLACK_C, BLACK, n=8)
    # Direksiyon (sol): kolon torpidodan, üç kollu ince çember
    col0, col1 = Vector((0.45, 0.98, 2.46)), Vector((0.45, 1.50, 2.22))
    cylp(g, col0, col1, 0.028, None, PAINT, n=10)
    handwheel(g, tuple(col1 + (col1 - col0).normalized() * 0.03), tuple((col1 - col0).normalized()), 0.235, spokes=3, rim=0.012, hub=0.04,
              handle=False, col=STEEL_C, cls=STEEL, rim_col=BLACK_C)
    WEAR_SRC.append((tuple(col1), 0.05))
    # Vites ve direksiyon frenleri kolları (tabandan), pedallar
    with g.lvl(1):
        lever(g, (0.18, 0.81, 2.20), (0.16, 1.22, 2.05), 0.011, knob=0.024)
        for xx in (0.06, -0.02):
            lever(g, (xx, 0.81, 2.26), (xx, 1.12, 2.14), 0.012, knob=None)
            box(g, (xx, 1.13, 2.135), (0.03, 0.05, 0.03), BLACK_C, BLACK, bev=0.006)
        for xx in (0.60, 0.48, 0.30):
            box(g, (xx, 0.90, 2.36), (0.07, 0.02, 0.10), STEEL_C, STEEL, M=Rx(0.6))

    # Ön sıra: sürücü ve komutan; ikinci sıra yüksek arkalıklı (r_01). Gövde paletler arasında tabandan, örtülerin üstünde
    def bench(z0, z1, ys, yb_top, zb_bot, zb_top, back_t=0.10):
        boxr(g, -0.60, 0.60, 0.80, ys - 0.07, z0 + 0.02, z1 - 0.02, INT_C, PAINT)
        for s in (1, -1):
            boxr(g, s * 0.60, s * 0.94, YG, ys - 0.07, z0 + 0.02, z1 - 0.02, INT_C, PAINT)
        for (xa, xb) in ((-0.92, -0.01), (0.01, 0.92)):
            box(g, ((xa + xb) / 2, ys - 0.04, (z0 + z1) / 2), (xb - xa, 0.09, z1 - z0), SEAT_C, LEATHER, bev=0.03, seg=2)
        L = math.hypot(yb_top - ys, zb_top - zb_bot)
        ang = math.atan2(zb_bot - zb_top, yb_top - ys)
        for (xa, xb) in ((-0.92, -0.01), (0.01, 0.92)):
            c = ((xa + xb) / 2, (ys + yb_top) / 2, (zb_bot + zb_top) / 2 - 0.03)
            box(g, c, (xb - xa, L, back_t), SEAT_C, LEATHER, bev=0.03, seg=2, M=Rx(-ang))
    bench(1.92, 2.30, 1.14, 1.58, 1.92, 1.84)
    bench(1.42, 1.80, 1.20, 1.84, 1.42, 1.36)
    # Kabin arka duvarı (ikinci arkalığın arkası; platforma bakan yüz dış boya)
    face_plate(g, ZK, -1, [(-XC, YG), (-0.62, YG), (-0.62, 0.80), (0.62, 0.80), (0.62, YG), (XC, YG), (XC, 1.84), (-XC, 1.84)], t=0.004,
               back_col=INT_C)
    with g.lvl(1):
        tube(g, [(-XC, 1.848, ZK - 0.004), (XC, 1.848, ZK - 0.004)], 0.01, None, PAINT, n=6)
    # Yangın söndürücü: arka duvarın platform yüzünde, sağda; iki kelepçe
    H.extinguisher(g, (-0.78, 1.42, ZK - 0.07), axis=(0, 1, 0), L=0.42, r=0.055, lvl=1)
    with g.lvl(1):
        for yy in (1.30, 1.54):
            box(g, (-0.78, yy, ZK - 0.03), (0.05, 0.025, 0.06), None, PAINT, bev=0.003)


def windscreen(g):
    """Ön cam kaputun üstüne öne yatık: iki camlı çerçeve, üst rayda iki silecek motoru; sol direğin kökünde projektör."""
    z0, z1, y = 2.47, 3.07, 1.655
    xs = [(-0.92, -0.01), (0.01, 0.92)]
    for (xa, xb) in xs:
        for (a0, a1, b0, b1) in ((xa, xb, z0, z0 + 0.03), (xa, xb, z1 - 0.03, z1), (xa, xa + 0.03, z0, z1), (xb - 0.03, xb, z0, z1)):
            boxr(g, a0, a1, y - 0.012, y + 0.012, b0, b1, None, PAINT)
        boxr(g, xa + 0.03, xb - 0.03, y - 0.003, y + 0.003, z0 + 0.03, z1 - 0.03, GLASS_C, GLASS)
    with g.lvl(1):
        for xx in (-0.92, 0.92):
            hinge8(g, (xx * 0.85, 1.628, 2.46), (1, 0, 0), 0.012, 0.10, knuckles=3)
        for xx in (0.45, -0.45):
            cyl(g, (xx, y + 0.03, z1 - 0.015), 0.03, 0.06, 'y', None, PAINT, n=12, bev=0.006)
            lever(g, (xx, y + 0.02, z1 - 0.03), (xx + 0.12, y + 0.02, z1 - 0.32), 0.005, col=0x222324)
            boxr(g, xx + 0.08, xx + 0.10, y + 0.012, y + 0.02, z1 - 0.40, z1 - 0.22, RUBBER_C, RUBBER)
        # Direklerin kökleri; solda projektör (r_01, r_13)
        for s in (1, -1):
            boxr(g, s * 0.935, s * 0.965, 1.60, 1.70, 2.44, 2.47, None, PAINT)
    H.bosch_light(g, (0.95, 1.73, 2.52), H.FWD, r=0.06, cover=False, stem=0.02)


def folded_top(g):
    """Katlı branda: kabinin ikinci arkalığının üstünde yatık çerçeve, içinde sarılı branda, iki kayış; yan menteşe kolları."""
    y = 1.86
    za, zb = 1.327, 1.733
    with g.lvl(0):
        for zz in (za, zb):
            cylp(g, (-0.96, y, zz), (0.96, y, zz), 0.013, None, PAINT, n=8)
        for s in (1, -1):
            cylp(g, (s * 0.96, y, za), (s * 0.96, y, zb), 0.013, None, PAINT, n=8)
        lathe(g, (0, y, 1.53), 'x', [(0.0, -0.93), (0.05, -0.93), (0.075, -0.90), (0.085, -0.6), (0.08, 0.0), (0.085, 0.6),
                                    (0.075, 0.90), (0.05, 0.93), (0.0, 0.93)], CANV_C, CANVAS, n=12, M=Sc(1, 0.55, 2.2), pat=P_WEAVE)
    with g.lvl(1):
        for s in (1, -1):
            # Menteşe kolları kabin yanının arka üst köşesinden çerçeveye
            cylp(g, (s * 0.97, YC, 1.34), (s * 0.97, y, za + 0.01), 0.012, None, PAINT, n=6)
            cylp(g, (s * 0.97, YC, 1.34), (s * 0.97, y - 0.01, 1.60), 0.010, None, PAINT, n=6)
            box(g, (s * 0.975, YC - 0.02, 1.34), (0.02, 0.06, 0.06), None, PAINT, bev=0.005)
            # Kayış: brandanın çevresinde (genişliği x boyunca)
            xs_ = s * 0.45
            rr = 0.0838
            pts = []
            for k in range(17):
                a = 2 * math.pi * k / 16
                pts.append((xs_, y + (rr * 0.55 + 0.003) * math.sin(a), 1.53 + (rr * 2.2 + 0.003) * math.cos(a)))
            sweep(g, pts, [(-0.0015, -0.016), (0.0015, -0.016), (0.0015, 0.016), (-0.0015, 0.016)], 0x4A3A2A, LEATHER, caps=False,
                  up=(1, 0, 0), lvl=1)
            box(g, (xs_, y + rr * 0.55 + 0.006, 1.53), (0.036, 0.006, 0.03), STEEL_C, STEEL, lvl=2)


# ================================================================ palet örtüleri, çamur kapakları
def guards(g):
    front = ellipse_q(2.45, 0.66, 0.40, 0.33, 10, z_sign=1)[::-1]      # (2.85, 0.66) → (2.45, 0.99)
    rear = ellipse_q(-1.20, 0.55, 0.30, 0.44, 10, z_sign=-1)           # (-1.20, 0.99) → (-1.50, 0.55)
    path = front + [(1.60, YG), (0.70, YG), (-0.20, YG), (-0.70, YG)] + rear
    path = [p for i, p in enumerate(path) if i == 0 or abs(p[0] - path[i - 1][0]) + abs(p[1] - path[i - 1][1]) > 1e-6]
    F = path_frame([(z, y) for (z, y) in path[::-1]])[::-1]
    cross = [(0.62, 0.0), (0.80, 0.0), (0.98, 0.0), (1.12, 0.0), (1.13, 0.012), (1.132, 0.05), (1.132, 0.13)]
    for s in (1, -1):
        G = []
        for (z, y), (_t, (nz, ny)) in zip(path, F):
            if ny < -1e-6 or (abs(ny) < 1e-6 and nz * (z - 0.5) < 0):
                nz, ny = -nz, -ny
            G.append([Vector((s * x, y - ny * d, z - nz * d)) for (x, d) in cross])
        gsheet(g, G, lambda p, s=s: Vector((s * max(0.0, abs(p.x) - 1.125) * 40, 1.0, 0.0)) +
               Vector((0, 0, 0.6 * math.copysign(1, p.z - 0.5)) if p.y < 0.95 else (0, 0, 0)), t=0.004, back_col=0x34352F, back_lvl=1)
        with g.lvl(1):
            tube(g, [row[-1] + Vector((s * 0.004, 0, 0)) for row in G], 0.008, None, PAINT, n=6)
            # Örtünün dış kenarına kaynaklı dirsekler (gövdeye)
            for zz in (2.00, 0.80, -0.40):
                hexa(g, [(s * 1.125, YG - 0.004, zz - 0.02), (s * 1.125, YG - 0.004, zz + 0.02), (s * 1.125, YG - 0.14, zz + 0.02), (s * 1.125, YG - 0.14, zz - 0.02),
                         (s * 1.03, YG - 0.004, zz - 0.02), (s * 1.03, YG - 0.004, zz + 0.02), (s * 1.03, YG - 0.02, zz + 0.02), (s * 1.03, YG - 0.02, zz - 0.02)], None, PAINT)
        # Çamur kapağı (arkada, avaranın arkasında dik sac, altı kauçuk)
        zf = -1.505
        face_plate(g, zf, -1, [(s * 0.66, 0.36), (s * 1.10, 0.36), (s * 1.10, 0.58), (s * 0.66, 0.58)], t=0.004)
        face_plate(g, zf - 0.002, -1, [(s * 0.67, 0.20), (s * 1.09, 0.20), (s * 1.09, 0.38), (s * 0.67, 0.38)], t=0.008, col=RUBBER_C)
        with g.lvl(2):
            H.nut_line(g, (s * 0.70, 0.37, zf - 0.01), (s * 1.06, 0.37, zf - 0.01), 4, (0, 0, -1), 0.014)
        # Künye levhası (yazısız) örtünün dış yüzünde, arka eğrinin önünde (r_01)
        tag(g, (s * 1.137, 0.92, -1.05), (s, 0, 0), (0, 1, 0), 0.11, 0.07, lvl=2)


# ================================================================ platform, kapaklar, sandıklar
def board_frame(g, M, w, h, posts, a=0.035, t=0.005, lvl=None):
    """Köşebent çerçeve (yerel u: w boyunca, v: h boyunca, w=0 düzlemi; dik kanatlar −w yönüne): dış çerçeve ve ara dikmeler."""
    with g.at(M):
        for (u0, u1, v0, v1) in ((-w / 2, w / 2, -h / 2, -h / 2 + a), (-w / 2, w / 2, h / 2 - a, h / 2), (-w / 2, -w / 2 + a, -h / 2, h / 2),
                                 (w / 2 - a, w / 2, -h / 2, h / 2)):
            boxr(g, u0, u1, v0, v1, -t, 0.0, None, PAINT, lvl=lvl)
        for (u0, u1, v0, v1) in ((-w / 2, w / 2, -h / 2, -h / 2 + t), (-w / 2, w / 2, h / 2 - t, h / 2), (-w / 2, -w / 2 + t, -h / 2, h / 2),
                                 (w / 2 - t, w / 2, -h / 2, h / 2)):
            boxr(g, u0, u1, v0, v1, -a, 0.0, None, PAINT, lvl=lvl)
        for u in posts:
            boxr(g, u - a / 2, u + a / 2, -h / 2, h / 2, -t, 0.0, None, PAINT, lvl=lvl)
            boxr(g, u - t / 2, u + t / 2, -h / 2, h / 2, -a, 0.0, None, PAINT, lvl=lvl)


def ammo_box(g, c, ry=0.0):
    """3,7 cm cephane sandığı (çelik, kapaklı): kapak, takviye kaburgaları, iki tel tutamak, iki mandal."""
    with g.at(Tr(*c) @ Ry(ry)):
        box(g, (0, 0.07, 0), (0.30, 0.14, 0.60), AMMO_C, PAINT, bev=0.008)
        with g.lvl(1):
            box(g, (0, 0.145, 0), (0.31, 0.014, 0.61), AMMO_C, PAINT, bev=0.004)
            for zz in (-0.20, 0.0, 0.20):
                box(g, (0, 0.155, zz), (0.31, 0.006, 0.03), AMMO_C, PAINT)
            for sz in (-1, 1):
                tube(g, [(-0.06, 0.10, sz * 0.305), (-0.05, 0.10, sz * 0.325), (0.05, 0.10, sz * 0.325), (0.06, 0.10, sz * 0.305)], 0.006,
                     STEEL_C, STEEL, n=5)
            for sx in (-1, 1):
                box(g, (sx * 0.156, 0.13, 0.0), (0.012, 0.04, 0.05), STEEL_C, STEEL, bev=0.002)


def platform(g):
    # Taban (baklava sac) ve yan etekler, arka kenar
    flat_plate(g, YD, [(-XD, ZP), (XD, ZP), (XD, ZK), (-XD, ZK)], t=0.006, col=DECK_C, back_col=0x34352F, pat=P_TREAD)
    for s in (1, -1):
        side_plate(g, s, XD, [(ZK, YG), (ZK, YD), (ZP, YD), (ZP, YG + 0.02)], t=0.004, back_col=0x34352F)
        with g.lvl(1):
            angle_bar(g, (s * XD, YG + 0.02, ZK), (s * XD, YG + 0.02, ZP), 0.035, 0.005, (-s, 0, 0), (0, 1, 0))
    face_plate(g, ZP, -1, [(-XD, 1.02), (XD, 1.02), (XD, YD), (-XD, YD)], t=0.004)
    with g.lvl(1):
        tube(g, [(-XD, YD + 0.002, ZP - 0.002), (XD, YD + 0.002, ZP - 0.002)], 0.007, None, PAINT, n=6)
    # Köşe dikmeleri: önde kabinin arka köşelerinde, arkada arka kapağın iki yanında
    for s in (1, -1):
        for zz in (ZK - 0.03, ZP + 0.03):
            boxr(g, s * (XD - 0.045), s * (XD + 0.005), YD, YD + 0.60, zz - 0.025, zz + 0.025, None, PAINT, bev=0.004)
            with g.lvl(1):
                box(g, (s * (XD + 0.01), YD + 0.48, zz), (0.02, 0.08, 0.04), None, PAINT, bev=0.003)
                RUST_SRC.append(((s * (XD + 0.01), YD + 0.44, zz), 0.03, 0.2))
    # Tutunma halkaları kabinin arka köşelerinde (r_03)
    for s in (1, -1):
        with g.lvl(1):
            tube(g, [(s * 1.03, YD + 0.002, 1.24), (s * 1.03, 1.71, 1.24), (s * 1.03, 1.75, 1.20), (s * 1.03, 1.75, 1.10), (s * 1.03, 1.71, 1.06),
                     (s * 1.03, YD + 0.002, 1.06)], 0.014, None, PAINT, n=8)
            WEAR_SRC.append(((s * 1.03, 1.75, 1.15), 0.09))
    # Yan kapaklar: iki kanat × üç gözlü, menteşe tabanın kenarında; dışa yatırılmış (dış yüzü aşağıda, kanatlar yukarıda)
    for s in (1, -1):
        for (za, zb) in ((ZK - 0.06, -0.31), (-0.31, ZP + 0.06)):
            L = za - zb
            zc = (za + zb) / 2
            # yerel u: z boyunca, v: dışa (x), w: aşağı
            M = uvw_M((0, 0, -s), (s, 0, 0), (0, -1, 0), (s * (XD + 0.012 + BW / 2), YD - 0.012, zc))
            posts = [-L / 2 + L * k / 3 for k in (1, 2)]
            board_frame(g, M, L, BW, posts, lvl=0)
            for k in range(3):
                uc = -L / 2 + L * (k + 0.5) / 3
                wire_grid(g, M @ Tr(uc, 0, -0.020), L / 3 - 0.035, BW - 0.035, 0.04, lvl=1)
            with g.lvl(1):
                # Menteşeler (tabanın kenarında) ve dış kenarda mandal kancaları
                for uu in (-L * 0.36, 0.0, L * 0.36):
                    hinge8(g, (s * (XD + 0.012), YD - 0.004, zc + uu), (0, 0, 1), 0.012, 0.09, knuckles=3)
                for uu in (-L / 2 + 0.12, L / 2 - 0.12):
                    p = M @ Vector((uu, BW / 2 + 0.004, -0.018))
                    box(g, tuple(p), (0.008, 0.03, 0.05), None, PAINT, bev=0.002)
                    RUST_SRC.append((tuple(p), 0.02, 0.05))
                # Destekler: kapağın altından eteğin alt kenarına (belgesiz: tahmin)
                for uu in (-L * 0.30, L * 0.30):
                    zz = zc + uu
                    cylp(g, (s * (XD + 0.40), 1.132, zz), (s * (XD + 0.008), YG + 0.035, zz), 0.011, None, PAINT, n=6)
                    box(g, (s * (XD + 0.40), 1.132, zz), (0.04, 0.012, 0.04), None, PAINT)
                    box(g, (s * (XD + 0.008), YG + 0.035, zz), (0.016, 0.04, 0.04), None, PAINT)
    # Arka kapak (dik): dört göz, köşe dikmelerine mandallı
    M = uvw_M((-1, 0, 0), (0, 1, 0), (0, 0, -1), (0.0, YD + 0.012 + BW / 2, ZP + 0.008))
    Wr = 2 * XD - 0.10
    board_frame(g, M, Wr, BW, [-Wr / 2 + Wr * k / 4 for k in (1, 2, 3)], lvl=0)
    for k in range(4):
        uc = -Wr / 2 + Wr * (k + 0.5) / 4
        wire_grid(g, M @ Tr(uc, 0, -0.018), Wr / 4 - 0.035, BW - 0.035, 0.04, lvl=1)
    with g.lvl(1):
        for xx in (-0.70, 0.0, 0.70):
            hinge8(g, (xx, YD + 0.008, ZP - 0.006), (1, 0, 0), 0.012, 0.09, knuckles=3)
        for s in (1, -1):
            box(g, (s * (XD - 0.07), YD + 0.48, ZP - 0.012), (0.08, 0.04, 0.012), BRIGHT_C, STEEL, bev=0.003)
            pin_chain(g, (s * (XD - 0.03), YD + 0.48, ZP - 0.02), (0, 0, -1), L=0.05, r=0.006, chain=0.09)
            RUST_SRC.append(((s * (XD - 0.07), YD + 0.46, ZP - 0.012), 0.04, 0.25))
    # Cephane sandıkları: sağ kapakta dört, sol kapakta üç (r_05: kapağın üstünde yassı sandıklar), arkada tabanda iki
    for zz in (0.92, 0.26, -0.40, -1.06):
        ammo_box(g, (-(XD + 0.30), YD + 0.024, zz))
    for zz in (0.70, -0.10, -0.90):
        ammo_box(g, ((XD + 0.30), YD + 0.024, zz))
    for s in (1, -1):
        ammo_box(g, (s * 0.70, YD, -1.62), ry=math.pi / 2)


# ================================================================ arka: lambalar, plaka çerçevesi, çeki kancası
def rear(g):
    with g.lvl(1):
        boxr(g, -0.45, 0.45, 0.54, 0.72, -1.95, -1.88, None, PAINT, bev=0.004)
        # Çeki kancası (römork pimi): ağız, emniyet mandalı
        boxr(g, -0.09, 0.09, 0.55, 0.71, -2.00, -1.95, None, PAINT, bev=0.006)
        tube(g, [(0, 0.62, -2.00), (0, 0.62, -2.08), (0, 0.66, -2.12), (0, 0.72, -2.10)], 0.022, STEEL_C, STEEL, n=8)
        box(g, (0, 0.68, -2.06), (0.05, 0.02, 0.06), STEEL_C, STEEL, bev=0.004)
    pin_chain(g, (0.03, 0.68, -2.05), (1, 0, 0), L=0.06, r=0.006, chain=0.10)
    RUST_SRC.append(((0.0, 0.56, -2.00), 0.06, 0.12))
    # Lambalar sol arkada tabanın altında dirseklerde; plaka çerçevesi (boş) aracın solunda
    for (c, fn) in (((0.88, 0.99), H.tail_light), ((0.76, 0.99), H.notek_rear)):
        x, y = c
        with g.lvl(1):
            box(g, (x, y + 0.04, ZP - 0.02), (0.05, 0.07, 0.04), None, PAINT, bev=0.004)
        fn(g, (x, y - 0.02, ZP - 0.06), H.BACK)
        RUST_SRC.append(((x, y - 0.05, ZP - 0.04), 0.04, 0.16))
    plate_frame(g, (0.50, 0.92, ZP - 0.014), (0, 0, -1), 0.34, 0.20)
    with g.lvl(1):
        boxr(g, 0.47, 0.53, 1.02, 1.04, ZP - 0.012, ZP + 0.02, None, PAINT)


# ================================================================ topun ayağı (platforma cıvatalı üç kollu taban)
def gun_base(g):
    arms = [(0.0, 0.76), (0.66, -0.38), (-0.66, -0.38)]
    for (ax, az) in arms:
        L = math.hypot(ax, az)
        a = math.atan2(ax, az)
        with g.at(Ry(a)):
            boxr(g, -0.07, 0.07, YD, YD + 0.10, 0.20, L, None, PAINT, bev=0.006)
            box(g, (0, YD + 0.006, L - 0.04), (0.22, 0.012, 0.20), None, PAINT, bev=0.003)
            with g.lvl(2):
                for sx in (-1, 1):
                    for sz in (-1, 1):
                        H.nut(g, (sx * 0.08, YD + 0.012, L - 0.04 + sz * 0.07), (0, 1, 0), 0.022)
    lathe(g, (0, YD + 0.10, 0), 'y', [(0.0, 0.0), (0.64, 0.0), (0.65, 0.01), (0.65, 0.04), (0.63, 0.05), (0.0, 0.05)], None, PAINT, n=40)
    with g.lvl(2):
        bolt_ring(g, (0, YD + 0.15, 0), (0, 1, 0), 0.59, 16, 0.018, col=None, cls=PAINT)


# ================================================================ dönen kısım
Y0 = 1.30
YF = Y0 + 0.10                 # dolduranın basamağı
T_ZY = (-0.15, 2.01)           # muylu (z, y)
WALL = ([(-0.62, 1.35), (0.40, 1.35), (0.40, 1.47), (0.06, 1.93)] +
        [(T_ZY[0] + 0.15 * math.cos(math.radians(a)), T_ZY[1] + 0.15 * math.sin(math.radians(a))) for a in range(30, 241, 30)] +
        [(-0.387, 1.502), (-0.62, 1.50)])


def yaw(g):
    # Döner tabla
    lathe(g, (0, Y0, 0), 'y', [(0.0, 0.0), (0.50, 0.0), (0.51, 0.008), (0.51, 0.042), (0.50, 0.05), (0.0, 0.05)], None, PAINT, n=40)
    with g.lvl(2):
        bolt_ring(g, (0, Y0 + 0.05, 0), (0, 1, 0), 0.46, 14, 0.018, col=None, cls=PAINT)
    # Yan duvarlar: önü eğik, muylu yatağı yüksek, arka üstü besleme oluğunun geçtiği yerde kesik (r_09, r_10)
    for s in (1, -1):
        side_plate(g, s, 0.228, WALL, t=0.012)
        lathe(g, (s * 0.258, T_ZY[1], T_ZY[0]), 'x', [(0.0, -0.03), (0.09, -0.03), (0.095, -0.02), (0.095, 0.02), (0.08, 0.03), (0.0, 0.03)],
              None, PAINT, n=20)
        with g.lvl(2):
            bolt_ring(g, (s * 0.29, T_ZY[1], T_ZY[0]), (s, 0, 0), 0.07, 6, 0.014, col=None, cls=PAINT)
        with g.lvl(1):
            # Kenar takviyeleri: ön eğik kenar, arka kesik kenarı ve arka alt kenar
            for chain in ((WALL[1], WALL[2], WALL[3]), (WALL[-3], WALL[-2], WALL[-1], WALL[0])):
                tube(g, [(s * 0.234, y, z) for (z, y) in chain], 0.008, None, PAINT, n=5)
            H.rv_line(g, (s * 0.2285, Y0 + 0.12, -0.55), (s * 0.2285, Y0 + 0.12, 0.33), 10, (s, 0, 0), 0.006)
    # Duvarlar arası: ön levha ve taban
    face_plate(g, 0.40, 1, [(-0.228, Y0 + 0.05), (0.228, Y0 + 0.05), (0.228, 1.47), (-0.228, 1.47)], t=0.010)
    flat_plate(g, Y0 + 0.07, [(-0.216, -0.60), (0.216, -0.60), (0.216, 0.39), (-0.216, 0.39)], t=0.02)
    # Sağ arka: yan çevirme dişli kutusu (kolun kökü), kol, yükseliş ve yan çevirme dişli kutusu, eş eksenli iki el çarkı (TTT 39)
    boxr(g, -0.48, -0.228, Y0 + 0.05, Y0 + 0.16, -0.50, -0.22, None, PAINT, bev=0.01)
    cylp(g, (-0.44, 1.38, -0.28), (-0.44, 2.30, -0.82), 0.045, None, PAINT, n=12)
    box(g, (-0.46, 2.02, -0.55), (0.12, 0.20, 0.24), None, PAINT, bev=0.012)
    cylp(g, (-0.52, 2.03, -0.55), (-0.555, 2.03, -0.55), 0.03, None, PAINT, n=12)
    cylp(g, (-0.555, 2.03, -0.55), (-0.69, 2.03, -0.55), 0.016, STEEL_C, STEEL, n=10)
    handwheel(g, (-0.555, 2.03, -0.55), (-1, 0, 0), 0.19, spokes=4)
    handwheel(g, (-0.685, 2.03, -0.55), (-1, 0, 0), 0.165, spokes=4)
    WEAR_SRC.append(((-0.62, 2.03, -0.55), 0.20))
    with g.lvl(1):
        H.nut_ring(g, (-0.401, 2.02, -0.55), (1, 0, 0), 0.08, 6, 0.012)
    # Yükseliş dişlisinin pinyonu (duvarın içinde), mili duvardan açılı dişli kutusuna, oradan kolla dişli kutusuna
    gear_ring(g, (-0.15, 1.655, 0.055), 'x', 0.05, 0.03, 10, 0.012, lvl=1)
    cylp(g, (-0.13, 1.655, 0.055), (-0.27, 1.655, 0.055), 0.016, STEEL_C, STEEL, n=8)
    with g.lvl(1):
        boxr(g, -0.30, -0.24, 1.605, 1.705, 0.005, 0.105, None, PAINT, bev=0.008)
        tube(g, [(-0.27, 1.655, 0.055), (-0.27, 1.75, -0.10), (-0.27, 1.93, -0.42), (-0.30, 1.99, -0.52), (-0.38, 2.00, -0.54)], 0.014,
             STEEL_C, STEEL, n=8)
    # Nişancı selesi: sağ arkada pres sac sele ve arkalık, borudan ayak; önünde ayak tablası
    seat(g, (-0.50, 1.76, -0.86), yaw=0.0, w=0.30, d=0.26, back=0.26)
    tube(g, [(-0.50, 1.745, -0.86), (-0.50, 1.62, -0.84), (-0.48, 1.48, -0.70), (-0.45, 1.42, -0.48), (-0.43, 1.40, -0.38)], 0.022,
         None, PAINT, n=10)
    with g.lvl(1):
        box(g, (-0.46, 1.40, -0.62), (0.22, 0.012, 0.16), None, PAINT, M=Rx(0.35), pat=P_TREAD)
        cylp(g, (-0.46, 1.37, -0.56), (-0.44, 1.37, -0.45), 0.012, None, PAINT, n=6)
        # Ateş pedalı: ayak tablasının sağında (TTT 39), kökü yan çevirme kutusunda
        cylp(g, (-0.48, 1.40, -0.45), (-0.63, 1.42, -0.56), 0.010, STEEL_C, STEEL, n=6)
        cyl(g, (-0.48, 1.40, -0.45), 0.018, 0.03, 'x', None, PAINT, n=8)
        box(g, (-0.64, 1.43, -0.60), (0.07, 0.012, 0.10), STEEL_C, STEEL, M=Rx(0.5), pat=P_TREAD)
    WEAR_SRC.append(((-0.50, 1.78, -0.86), 0.16))
    WEAR_SRC.append(((-0.46, 1.41, -0.62), 0.12))
    WEAR_SRC.append(((-0.64, 1.43, -0.60), 0.05))
    # Nişangâh erinin yüksek selesi: sol arkada, borudan kolun ucunda (r_01; TTT 39: üç oturak)
    seat(g, (0.40, 2.10, -0.92), yaw=0.0, w=0.28, d=0.24, back=0.22)
    tube(g, [(0.235, 1.48, -0.58), (0.30, 1.70, -0.72), (0.37, 1.94, -0.86), (0.40, 2.085, -0.92)], 0.022, None, PAINT, n=10)
    with g.lvl(1):
        cylp(g, (0.235, 1.44, -0.40), (0.33, 1.78, -0.78), 0.016, None, PAINT, n=6)
        box(g, (0.24, 1.44, -0.40), (0.03, 0.06, 0.06), None, PAINT, bev=0.004)
        box(g, (0.24, 1.48, -0.58), (0.03, 0.08, 0.08), None, PAINT, bev=0.005)
        # ayaklık
        cylp(g, (0.33, 1.78, -0.78), (0.42, 1.78, -0.74), 0.012, None, PAINT, n=6)
        box(g, (0.44, 1.79, -0.73), (0.12, 0.012, 0.07), STEEL_C, STEEL, pat=P_TREAD)
    WEAR_SRC.append(((0.40, 2.12, -0.92), 0.15))
    # Dolduranın ızgaralı basamağı (solda, tablanın dışına taşar; arkada perçinli dudak: r_10)
    for k in range(8):
        zz = -0.72 + 0.76 * (k + 0.5) / 8
        boxr(g, 0.24, 0.80, YF - 0.012, YF, zz - 0.035, zz + 0.035, None, PAINT, lvl=0 if k % 2 == 0 else 1)
    for xx in (0.26, 0.53, 0.79):
        boxr(g, xx - 0.012, xx + 0.012, YF - 0.05, YF - 0.012, -0.74, 0.06, None, PAINT)
    face_plate(g, -0.74, -1, [(0.24, YF - 0.05), (0.80, YF - 0.05), (0.80, YF + 0.11), (0.24, YF + 0.11)], t=0.008, lvl=0)
    with g.lvl(2):
        H.rv_line(g, (0.28, YF + 0.06, -0.749), (0.76, YF + 0.06, -0.749), 7, (0, 0, -1), 0.006)
    with g.lvl(1):
        cylp(g, (0.24, YF - 0.05, -0.40), (0.22, Y0 + 0.06, -0.30), 0.016, None, PAINT, n=6)
    WEAR_SRC.append(((0.52, YF, -0.30), 0.22))
    # Tarak tablası: basamağın önünde, duvara bağlı; üstünde iki kat 6'lık tarak (r_03), kenar çıtaları ve iki payanda
    boxr(g, 0.228, 0.76, YF, YF + 0.03, -0.07, 0.30, None, PAINT, bev=0.004)
    with g.lvl(1):
        for xx in (0.40, 0.76):
            boxr(g, xx - 0.006, xx + 0.006, YF + 0.03, YF + 0.08, -0.07, 0.30, None, PAINT)
        boxr(g, 0.40, 0.76, YF + 0.03, YF + 0.06, -0.076, -0.064, None, PAINT)
        for zz in (0.0, 0.24):
            cylp(g, (0.70, YF - 0.002, zz), (0.29, Y0 + 0.06, 0.10), 0.012, None, PAINT, n=6)
    for lay, yc in ((0, YF + 0.03 + 0.0226), (1, YF + 0.03 + 0.0226 + 0.045)):
        with g.lvl(1 if lay else 2):
            boxr(g, 0.43, 0.73, yc - 0.012, yc + 0.012, -0.072, -0.052, GUNM_C, STEEL)
        for j in range(6):
            shell(g, (0.455 + 0.05 * j, yc, -0.06), (0, 0, 1), 37, 0.25, 0.12, col_proj=PROJ_C, n=8, lvl=1 if lay else 2)
    WEAR_SRC.append(((0.58, YF + 0.03, 0.10), 0.14))
    # Alt kalkan: ön levha (geriye 15° yatık) ve 30° geriye kıvrık iki kanat
    tl = math.tan(math.radians(15))
    yb, yt = 1.38, 1.80
    zf = 0.60
    FL = [(-0.62, yb, zf), (0.62, yb, zf), (0.62, yt, zf - (yt - yb) * tl), (-0.62, yt, zf - (yt - yb) * tl)]
    nF = Vector((0, math.sin(math.radians(15)), math.cos(math.radians(15))))
    H.slab(g, FL, tuple(nF), 0.008, None, PAINT)
    for s in (1, -1):
        a = math.radians(30)
        e0b, e0t = Vector((s * 0.62, yb, zf)), Vector((s * 0.62, yt, zf - (yt - yb) * tl))
        dvec = Vector((s * math.sin(a), 0, -math.cos(a))) * 0.32
        W_ = [tuple(e0b), tuple(e0b + dvec), tuple(e0t + dvec), tuple(e0t)]
        nW = (Vector(W_[1]) - Vector(W_[0])).cross(Vector(W_[3]) - Vector(W_[0])).normalized()
        if nW.dot(Vector((s, 0, 0.5))) < 0:
            nW = -nW
        H.slab(g, W_, tuple(nW), 0.008, None, PAINT)
        with g.lvl(1):
            tube(g, [W_[3], W_[2]], 0.007, None, PAINT, n=5)
    with g.lvl(1):
        tube(g, [FL[3], FL[2]], 0.007, None, PAINT, n=5)
        # Kalkan destekleri: duvarların önünden
        for s in (1, -1):
            cylp(g, (s * 0.20, 1.45, 0.39), (s * 0.45, 1.50, zf - 0.10 * tl - 0.005), 0.016, None, PAINT, n=6)
            cylp(g, (s * 0.20, 1.40, 0.36), (s * 0.20, 1.42, zf - 0.01), 0.016, None, PAINT, n=6)
        H.rv_line(g, (-0.55, yt - 0.03, zf - (yt - yb - 0.03) * tl + 0.006), (0.55, yt - 0.03, zf - (yt - yb - 0.03) * tl + 0.006), 9, tuple(nF), 0.007)
    RUST_SRC.append(((0.0, 1.76, 0.50), 0.4, 0.25))


def sight(g):
    """Flakvisier 36: sağ kolun ucunda, beşikle paralel döner (dişli bağ)."""
    PX, PY, PZ = -0.44, 2.30, -0.82
    lp = g.parallel((PX, PY, PZ))
    with g.part(lp):
        cyl(g, (PX, PY, PZ), 0.05, 0.09, 'x', None, PAINT, n=16, bev=0.006)
        box(g, (PX, PY + 0.07, PZ - 0.06), (0.05, 0.14, 0.06), None, PAINT, bev=0.006)
        C = Vector((PX - 0.01, PY + 0.17, PZ - 0.10))
        box(g, tuple(C), (0.12, 0.20, 0.26), GUNM_C, PAINT, bev=0.012)
        with g.lvl(1):
            # Hesap tamburları (yan yüzde), ayar düğmeleri, göz merceği, objektif
            for (dy, dz, r_) in ((0.04, 0.05, 0.05), (-0.05, -0.04, 0.042)):
                cyl(g, (C.x - 0.07, C.y + dy, C.z + dz), r_, 0.03, 'x', GUNM_C, PAINT, n=16, bev=0.004)
                cyl(g, (C.x - 0.087, C.y + dy, C.z + dz), r_ * 0.85, 0.004, 'x', DIAL_C, DIAL, n=16)
            cyl(g, (C.x, C.y + 0.125, C.z + 0.03), 0.012, 0.05, 'y', GUNM_C, STEEL, n=8)
            cyl(g, (C.x, C.y + 0.155, C.z + 0.03), 0.024, 0.012, 'y', GUNM_C, STEEL, n=12, bev=0.003)
            scope(g, Vector((C.x + 0.02, C.y + 0.05, C.z - 0.19)), Vector((C.x + 0.02, C.y + 0.05, C.z - 0.13)), 0.02, eyecup=True)
            cyl(g, (C.x + 0.02, C.y + 0.05, C.z + 0.135), 0.024, 0.012, 'z', GLASS_C, GLASS, n=12)
            cyl(g, (C.x + 0.02, C.y + 0.05, C.z + 0.125), 0.03, 0.02, 'z', GUNM_C, PAINT, n=12, bev=0.003)
            for k in range(3):
                cyl(g, (C.x + 0.06, C.y - 0.02 + 0.05 * k, C.z - 0.02), 0.012, 0.02, 'x', GUNM_C, STEEL, n=8, bev=0.002)
        WEAR_SRC.append(((C.x + 0.02, C.y + 0.05, C.z - 0.19), 0.05))


# ================================================================ beşik (muylu ekseninde)
def cradle(g):
    # Oluk: taban ve iki yan, önde bilezik; muylu kulakları ve pimleri
    boxr(g, -0.11, 0.11, 0.09, 0.115, -0.50, 0.56, GUNM_C, PAINT)
    for s in (1, -1):
        boxr(g, s * 0.098, s * 0.11, 0.09, 0.33, -0.50, 0.56, None, PAINT)
        side_plate(g, s, 0.11, [(-0.30, -0.07), (0.08, -0.07), (0.20, 0.10), (-0.40, 0.10)], t=0.012)
        cylp(g, (s * 0.10, 0, 0), (s * 0.218, 0, 0), 0.042, STEEL_C, STEEL, n=14)
    cyl(g, (0, 0.24, 0.57), 0.10, 0.06, 'z', None, PAINT, n=20, bev=0.008)
    with g.lvl(1):
        H.rv_line(g, (0.111, 0.30, -0.45), (0.111, 0.30, 0.50), 8, (1, 0, 0), 0.006)
        H.rv_line(g, (-0.111, 0.30, -0.45), (-0.111, 0.30, 0.50), 8, (-1, 0, 0), 0.006)
    # Geri getirici (üst, uzun) ve fren silindiri (alt): namlunun altında öne çıkar (r_01, r_09)
    cylp(g, (0.0, 0.05, 0.05), (0.0, 0.05, 0.95), 0.046, None, PAINT, n=16)
    cylp(g, (0.0, -0.045, 0.10), (0.0, -0.045, 0.78), 0.040, None, PAINT, n=14)
    with g.lvl(1):
        for (yy, z1, r_) in ((0.05, 0.95, 0.046), (-0.045, 0.78, 0.040)):
            cyl(g, (0, yy, z1 + 0.012), r_ * 0.8, 0.024, 'z', None, PAINT, n=14, bev=0.005)
            cyl(g, (0, yy, z1 - 0.03), r_ * 1.08, 0.02, 'z', None, PAINT, n=14, bev=0.004)
        for zz in (0.32, 0.62):
            boxr(g, -0.025, 0.025, 0.05, 0.10, zz - 0.02, zz + 0.02, None, PAINT)
            boxr(g, -0.025, 0.025, -0.0275, 0.0325, zz - 0.02, zz + 0.02, None, PAINT)
    # Yükseliş yayı: sağda, muylunun altında ve arkasında (pinyon dönen kısımda, −60°'de)
    a0, a1 = math.radians(232), math.radians(325)
    gear_sector(g, (-0.15, 0, 0), 'x', 0.36, 0.03, a0, a1, 22, 0.014, col=None, cls=PAINT, web=0.27, lvl=0)
    with g.lvl(0):
        for aa in (a0 + 0.04, a1 - 0.04, (a0 + a1) / 2):
            # yayı muyluya bağlayan kollar (dünyada (z, y) = (−cos α, sin α))
            zz, yy = -math.cos(aa) * 0.275, math.sin(aa) * 0.275
            cylp(g, (-0.15, 0, 0), (-0.15, yy, zz), 0.014, None, PAINT, n=6)
    # Besleme oluğu (solda, kamanın yanında; tarak soldan girer) ve içinde bir 6'lık tarak
    boxr(g, 0.11, 0.46, 0.19, 0.205, -0.42, 0.02, None, PAINT)
    for (z0, z1) in ((-0.42, -0.405), (0.005, 0.02)):
        boxr(g, 0.11, 0.46, 0.205, 0.30, z0, z1, None, PAINT)
    boxr(g, 0.445, 0.46, 0.205, 0.33, -0.42, 0.02, None, PAINT)
    with g.lvl(1):
        boxr(g, 0.14, 0.43, 0.205, 0.215, -0.39, -0.01, GUNM_C, STEEL)
    for j in range(6):
        shell(g, (0.165 + 0.048 * j, 0.237, -0.38), (0, 0, 1), 37, 0.25, 0.12, col_proj=PROJ_C, n=10, lvl=1 if j in (0, 5) else 2)
    WEAR_SRC.append(((0.30, PITCH[1] + 0.32, PITCH[2] - 0.20), 0.10))
    # Toz tepsisi ve boş kovan saptırıcısı (arkada, kamanın altında)
    with g.lvl(1):
        boxr(g, -0.09, 0.09, 0.05, 0.09, -0.55, -0.30, None, PAINT, bev=0.004)
    # Üst kalkan: namluya dik, kenarları geriye kıvrık; namlu ve geri getirici için anahtar deliği biçimli yarık (r_03, r_04, r_08)
    zs = 0.86
    slot = [(0.075 * math.cos(math.radians(a)), 0.30 + 0.075 * math.sin(math.radians(a))) for a in range(0, 181, 30)] + \
           [(0.06 * math.cos(math.radians(a)), 0.04 + 0.06 * math.sin(math.radians(a))) for a in range(180, 361, 30)]
    outer = [(-0.42, -0.16), (0.42, -0.16), (0.42, 0.34), (0.36, 0.40), (-0.36, 0.40), (-0.42, 0.34)]
    face_plate(g, zs, 1, outer, [slot], t=0.008)
    for s in (1, -1):
        a = math.radians(25)
        P0b, P0t = Vector((s * 0.42, -0.16, zs - 0.004)), Vector((s * 0.42, 0.34, zs - 0.004))
        dv = Vector((s * math.sin(a), 0, -math.cos(a))) * 0.15
        W_ = [tuple(P0b), tuple(P0b + dv), tuple(P0t + dv), tuple(P0t)]
        nW = (Vector(W_[1]) - Vector(W_[0])).cross(Vector(W_[3]) - Vector(W_[0])).normalized()
        if nW.dot(Vector((s, 0, 0.6))) < 0:
            nW = -nW
        H.slab(g, W_, tuple(nW), 0.008, None, PAINT)
        # Kalkanı beşiğe bağlayan kollar
        cylp(g, (s * 0.10, 0.20, 0.50), (s * 0.24, 0.12, zs - 0.01), 0.016, None, PAINT, n=8)
        cylp(g, (s * 0.10, 0.30, 0.52), (s * 0.24, 0.36, zs - 0.01), 0.014, None, PAINT, n=8)
    with g.lvl(1):
        tube(g, [(-0.36, 0.40, zs + 0.004), (0.36, 0.40, zs + 0.004)], 0.007, None, PAINT, n=5)
        H.rv_line(g, (-0.36, -0.13, zs + 0.004), (0.36, -0.13, zs + 0.004), 9, (0, 0, 1), 0.007)
        # Nişangâh penceresi (sağ üstte kapaklı yarık)
        box(g, (-0.26, 0.30, zs + 0.006), (0.10, 0.04, 0.006), 0x101112, BLACK)
        box(g, (-0.26, 0.335, zs + 0.008), (0.12, 0.012, 0.01), None, PAINT, bev=0.003)
    RUST_SRC.append(((0.0, PITCH[1] - 0.12, PITCH[2] + zs + 0.005), 0.3, 0.15))


def equilibrators(g):
    """İki denge silindiri: dönen kısmın duvarlarının arka altından beşiğin ön altına (yükselişte uzar). Gerçek Flak 36'da öne
    ve yukarı uzanır (r_01, r_09); burada açıklık ve boy aralığı için arkadan öne sadeleştirildi."""
    for s in (1, -1):
        A = (s * 0.345, 1.50, -0.25)
        B = (s * 0.345, PITCH[1] - 0.05, PITCH[2] + 0.45)
        strut(g, A, B, 0.040, 0.018, eye=0.03, sleeve=(0.034, 0.7), bands=2, n=14)
        with g.part('yaw'):
            box(g, (s * 0.274, 1.50, -0.25), (0.092, 0.07, 0.07), None, PAINT, bev=0.006)
        with g.part('pitch'):
            boxr(g, s * 0.11, s * 0.325, -0.08, -0.02, 0.42, 0.48, None, PAINT, bev=0.004)


# ================================================================ geri tepen kısım
def barrel(g):
    BY = 0.24
    # Kama gövdesi (Verschlussgehäuse) geri teper; namlu, soğutma kılıfı, ince namlu, alev gizleyici
    boxr(g, -0.095, 0.095, BY - 0.105, BY + 0.115, -0.45, -0.05, GUNM_C, PAINT, bev=0.012)
    with g.lvl(1):
        boxr(g, -0.08, 0.08, BY + 0.115, BY + 0.135, -0.42, -0.10, GUNM_C, STEEL, bev=0.004)
        # Kurma kolu (solda, besleme oluğunun üstünde: TTT 39) ve tetik kutusu
        lever(g, (0.09, 0.345, -0.30), (0.15, 0.40, -0.42), 0.012, knob=0.02)
        boxr(g, -0.06, 0.06, BY - 0.14, BY - 0.105, -0.40, -0.20, GUNM_C, STEEL, bev=0.004)
        # Sol yanda besleme ağzı (oluğun karşısında)
        boxr(g, 0.095, 0.105, BY - 0.04, BY + 0.06, -0.40, -0.05, 0x101112, BLACK)
    WEAR_SRC.append(((0.15 + PITCH[0], 0.40 + PITCH[1], -0.42 + PITCH[2]), 0.05))
    lathe(g, (0, BY, 0), 'z', [(0.0, -0.17), (0.072, -0.17), (0.072, 0.28), (0.068, 0.30), (0.068, 1.10), (0.062, 1.12), (0.050, 1.14),
                              (0.044, 1.20), (0.042, 2.70), (0.046, 2.72), (0.046, 2.75)], None, PAINT, n=20)
    with g.lvl(1):
        # Kılıftaki soğutma yarıkları (koyu), bilezikler
        for k in range(6):
            zz = 0.42 + 0.11 * k
            for a in range(0, 360, 60):
                aa = math.radians(a + 30 * (k % 2))
                box(g, (0.0695 * math.cos(aa), BY + 0.0695 * math.sin(aa), zz), (0.004, 0.018, 0.06), 0x111213, BLACK, M=Rz(aa))
        for zz in (0.30, 1.08):
            torus(g, (0, BY, zz), 'z', 0.07, 0.008, None, PAINT, n=20, m=6)
    # Alev gizleyici: konik, boyuna yarıklı (r_01, r_05)
    lathe(g, (0, BY, 0), 'z', [(0.046, 2.75), (0.052, 2.77), (0.058, 2.80), (0.072, 3.06), (0.076, 3.08), (0.074, 3.10), (0.060, 3.10),
                              (0.044, 2.80), (0.030, 2.78), (0.0, 2.78)], GUNM_C, STEEL, n=20)
    with g.lvl(1):
        for a in range(0, 360, 45):
            aa = math.radians(a)
            r0 = 0.062
            box(g, (r0 * 1.06 * math.cos(aa), BY + r0 * 1.06 * math.sin(aa), 2.95), (0.004, 0.012, 0.20), 0x0E0F10, BLACK, M=Rz(aa) @ Rx(-0.07))


# ================================================================ kurulum
def build(g):
    del RUST_SRC[:]
    del WEAR_SRC[:]
    h = H.HT(tx=0.85, tw=0.32, pitch=0.14, t_in=0.028, t_out=0.028, pad=(0.23, 0.09, 0.035), horn=(0.075, 0.035, 0.075), R=0.30,
             wy=0.30 + 0.028 + 0.028 + 0.035 - 0.002, disc_w=0.055, planes={'A': (0.125, -0.125), 'B': (0.05, -0.05)},
             stations=[(-0.535, 'A'), (-0.12, 'B'), (0.295, 'A'), (0.71, 'B'), (1.125, 'A'), (1.54, 'B')],
             sprocket=(2.40, 0.46, 0.27, 12), idler=(-1.00, 0.60, 0.27), kappa=0.5, arm_x=0.66, pivot_x=0.50, hub_to=0.56,
             styles={'A': ('tear', 'spoke'), 'B': ('spoke', 'spoke')}, tyre=0.035, hub_n=5, idler_style='spoke', vanes='curved', pad_bolts=False)
    def T(fn, *a, **k):
        i0 = len(g.F)
        fn(*a, **k)
        t = [0, 0, 0]
        for f, l in zip(g.F[i0:], g.flvl[i0:]):
            t[min(l, 2)] += len(f) - 2
        print('SDKFZ62 ucgen %-14s %6d  d0 %6d d1 %6d d2 %6d' % (getattr(fn, '__name__', '?'), sum(t), *t))
    with g.part('base'):
        for fn in (chassis, front_axle, exhaust, bonnet, grille, fenders, front_apron, cab, windscreen, folded_top, guards, platform,
                   rear, gun_base):
            T(fn, g)
        for s in (1, -1):
            T(H.running_gear, g, h, s, detail=True, idler_arm=(0.50, 0.70, -0.78), web=dict(inset_low=h.t_in + 0.004))
        print('SDKFZ62 palet: %d bakla, adım %.4f, çevre %.3f, üst temas %s' % (h.n_links, h.loop_len / h.n_links, h.loop_len,
                                                                             [round(p.x, 2) for p in h.top_contacts]))
    with g.part('yaw'):
        yaw(g)
    sight(g)
    with g.part('pitch'):
        cradle(g)
    equilibrators(g)
    with g.part('recoil'):
        barrel(g)


# ================================================================ boya kancası
def paint(P):
    lin = P.lin_hex
    C = P.C
    x, y, z = P.x, P.y, P.z
    cov = P.cover
    fbm = P.fbm
    pid = P.pid
    PAINTc = P.cls == P.K.PAINT
    ID_B, ID_Y, ID_P, ID_R = (P.PID.get(k, i + 1) for i, k in enumerate(('base', 'yaw', 'pitch', 'recoil')))

    def ss(a, b, t):
        t = np.clip((t - a) / (b - a), 0, 1)
        return t * t * (3 - 2 * t)

    def nearish(hx, tol=0.035):
        ref = np.maximum(lin(hx), 1e-4)
        r = C / ref
        rm = r.mean(-1)
        ok = np.all(np.abs(r - rm[..., None]) < tol * np.maximum(rm, 0.3)[..., None], axis=-1) & (rm > 0.55) & (rm < 1.45) & cov
        return ok, rm

    ax_ = np.abs(x)
    nb, rb = nearish(BOYA)
    ni, ri_ = nearish(INT_C)
    nm, rm_ = nearish(MESH_C)
    nd, rd_ = nearish(DECK_C)
    ntr, _ = nearish(H.TRACK_C, 0.05)
    ntw, _ = nearish(H.TRACKW_C, 0.05)
    nmf, _ = nearish(H.MUF_C, 0.05)
    nb &= PAINTc
    ni &= PAINTc
    nm &= PAINTc
    nd &= PAINTc
    # ---- Dunkelgrau: fabrika püskürtmesinin hafif ton farkı (büyük, yumuşak lekeler), güneşte solmuş üst yüzler
    F1 = fbm(x * 0.9 + 3.1, y * 1.3 + 1.7, z * 0.9 + 8.2, 3)
    tone = 0.94 + 0.12 * F1 + 0.04 * (P.n2 - 0.5)
    sun = ss(0.3, 0.9, P.ny) * 0.06
    rs = rb[..., None]
    Cb = lin(BOYA) * rs * tone[..., None]
    Cb = P.mix(Cb, lin(0x6A6C66) * rs, sun)
    C = np.where(nb[..., None], Cb, C)
    # ---- kabinin içi: aynı Dunkelgrau, aşağı doğru kir ve yağ, tabanda çamurlu ayak izi
    ri3 = ri_[..., None]
    Ci = lin(BOYA) * ri3 * (0.88 + 0.10 * P.n2)[..., None]
    grime = ss(1.40, 0.80, y) * (0.35 + 0.45 * fbm(x * 5 + 3, y * 9, z * 5 + 1, 3))
    Ci = P.mix(Ci, lin(0x5E5444) * ri3, np.clip(grime, 0, 0.65))
    C = np.where(ni[..., None], Ci, C)
    # ---- platform tabanı: boya, yürüme yollarında çıplak parlamış çelik, kenarlarda toz ve yağ
    rd3 = rd_[..., None]
    Cd = lin(BOYA) * rd3 * (0.90 + 0.10 * F1)[..., None]
    rr_ = np.sqrt(x * x + z * z)
    walk = (ss(0.55, 0.85, rr_) * ss(1.30, 1.00, rr_)) * (0.45 + 0.55 * fbm(x * 7, y * 7, z * 7 + 2, 3))
    walk = np.maximum(walk, ss(0.9, 1.08, ax_) * 0.35 * fbm(x * 9, y, z * 9, 2))
    Cd = P.mix(Cd, P.mix(lin(0x55524A), lin(0x7E7E78), ss(0.55, 0.9, P.hi)), np.clip(walk, 0, 0.75))
    edge_dust = ss(0.85, 1.08, ax_) + ss(-1.55, -1.85, z)
    Cd = P.mix(Cd, lin(DUST) * rd3, np.clip(edge_dust * 0.45 * fbm(x * 4, y, z * 4 + 5, 3) * 1.6, 0, 0.55))
    C = np.where(nd[..., None], Cd, C)
    P.GL = np.where(nd, P.GL + 0.18 * np.clip(walk, 0, 1), P.GL)
    # ---- kapak telleri: boya, kesişimlerde pas, tozlu
    Cm = lin(BOYA) * (0.92 + 0.1 * P.n2)[..., None]
    rs_m = ss(0.55, 0.8, fbm(x * 40, y * 40, z * 40, 2))
    Cm = P.mix(Cm, lin(RUST), rs_m * 0.55)
    C = np.where(nm[..., None], Cm, C)
    # ---- dönen kısımda ve basamakta ayak izleri (aşınmış boya)
    knee = cov & np.isin(pid, [ID_B, ID_Y]) & (rr_ < 0.85) & (y > 1.12) & (y < 1.45) & PAINTc & (P.ny > 0.6)
    kn = np.clip((fbm(x * 12, y * 12, z * 12, 3) - 0.55) / 0.2, 0, 1) * 0.5
    C = np.where(knee[..., None], P.mix(C, lin(PRIMER), kn), C)
    # ---- egzoz isi: çıkıştan geriye, aşağı ve dışa yelpaze (sağ yanda, palet ve örtünün altı)
    ex, ey, ez = EXHAUST
    dz_ = np.where(z < ez, (z - ez) * 0.45, (z - ez) * 2.4)
    dsoot = np.sqrt(dz_ ** 2 + ((y - ey) * np.where(y > ey, 1.6, 2.2)) ** 2 + ((x - ex) * 1.5) ** 2)
    soot = np.clip(1 - dsoot / 0.60, 0, 1) ** 1.4 * (0.6 + 0.4 * fbm(x * 14, y * 14, z * 14, 3)) * (x < -0.45) * cov
    C = P.mix(C, lin(0x1C1A16), np.clip(soot * 0.8, 0, 0.85))
    P.GL = P.GL * (1 - 0.6 * soot)
    mn = fbm(x * 18 + 5, y * 18, z * 18 + 2, 3)
    mc = P.mix(lin(0x5B3B26), lin(0x2A221C), ss(0.4, 0.7, mn))
    mc = P.mix(mc, lin(0x7A4A2A), ss(0.62, 0.8, fbm(x * 40, y * 40, z * 40, 2)) * 0.7)
    C = np.where(nmf[..., None], mc, C)
    P.GL = np.where(nmf, P.GL - 0.08, P.GL)
    # ---- palet: paslı döküm çelik; kılavuz dişinin ucu ve pim gözü parlamış
    tn = fbm(x * 25 + 3, y * 25, z * 25 + 7, 3)
    tc = P.mix(lin(0x4A3D32), lin(0x6E4B2E), ss(0.35, 0.75, tn))
    C = np.where(ntr[..., None], tc, C)
    C = np.where(ntw[..., None], P.mix(lin(0x8C8B86), lin(0x5A4C3E), ss(0.55, 0.85, tn)), C)
    P.GL = np.where(ntw, P.GL + 0.35, P.GL)
    # ---- yürüyüş takımı ve ön tekerlekler: çamur. Altta ıslak koyu, sınırında kurumuş açık kabuk; kuytuda birikmiş; lastik
    # bandajların ve ön lastiklerin yanaklarında da (Rus ve Balkan toprağı: kahve-gri)
    mudN = fbm(x * 7 + 1, y * 7 + 3, z * 7 + 5, 3)
    fineN = fbm(x * 30, y * 30, z * 30, 2)
    mcol = P.mix(lin(MUD), lin(0x6B5E48), ss(0.3, 0.8, fineN))
    wet = P.mix(lin(0x3B3126), lin(MUD), ss(0.3, 0.75, fineN))
    dry = P.mix(lin(0x7B6E58), lin(0x948870), ss(0.4, 0.8, fineN))
    rg = cov & (ax_ > 0.60) & (y < 0.92) & (z < 2.85) & (z > -1.45)
    fw_ = cov & (ax_ > 0.55) & (y < 0.98) & (z > 3.15) & (z < 4.30)
    rgm = rg | fw_
    ml = np.where(fw_, 0.42, 0.34) + 0.17 * (mudN - 0.5) + 0.06 * (fbm(x * 3 + 4, y * 1.5, z * 3 + 7, 2) - 0.5)
    below = ss(ml + 0.035, ml - 0.035, y)
    crust = np.exp(-((y - ml - 0.03) / 0.04) ** 2) * (fineN > 0.38) * (1 - below)
    cavm = np.clip((0.95 - P.AO) / 0.45, 0, 1) * ss(0.92, 0.30, y)
    amt = np.clip(np.maximum(below * (0.78 + 0.22 * mudN), 0.85 * cavm), 0, 0.93)
    amt = np.where(ntr | ntw, np.maximum(amt, 0.45 * (mudN > 0.42)), amt)
    depth = ss(ml - 0.01, ml - 0.22, y)
    wetk = np.clip(0.2 + 0.65 * depth + 0.35 * (mudN - 0.5) + 0.5 * cavm, 0, 1)
    Cm2 = P.mix(dry, wet, wetk)
    C = np.where(rgm[..., None], P.mix(C, Cm2, amt), C)
    C = np.where(rgm[..., None], P.mix(C, dry, 0.6 * crust), C)
    P.H = np.where(rgm, P.H + 0.0009 * (amt + crust) * (mudN - 0.35), P.H)
    P.GL = np.where(rgm, P.GL * (1 - 0.65 * np.clip(amt + crust, 0, 1)), P.GL)
    cake = rgm & (below * amt > 0.45) & ~ntw
    P.cls[cake] = P.K.EARTH
    P.GL = np.where(cake, 0.03 + 0.17 * wetk * (fineN > 0.45), P.GL)
    low = cov & ~rgm & (y < 0.80) & ~ni
    sp2 = ss(0.80, 0.25, y) * (fbm(x * 11 + 2, y * 11, z * 11, 3) > 0.48)
    C = np.where(low[..., None], P.mix(C, mcol, np.clip(sp2 * 0.6, 0, 0.6)), C)
    # Çamurluk, palet örtüsü, kapak ve sandık altlarında yukarı sıçramış çamur
    under = cov & (P.ny < -0.5) & (ax_ > 0.55) & (y < 1.20)
    C = np.where(under[..., None], P.mix(C, mcol, 0.55 * (0.5 + 0.5 * mudN)), C)
    # Kemerin içinde ve örtünün altında, tekerleğin fırlattığı çamur yayları
    arch_ = cov & (ax_ > 0.58) & (ax_ < 1.10) & (z > 3.10) & (z < 4.25) & (y > 0.85) & (y < 1.25) & (P.ny < 0.2)
    C = np.where(arch_[..., None], P.mix(C, mcol, 0.5 * ss(0.4, 0.7, mudN)), C)
    # Yanlarda tekerlek arkasından yukarı sıçrama (kabin ve kaput alt kenarı)
    spl = cov & ~rgm & (ax_ > 0.36) & (y > 0.8) & (y < 1.35) & (np.abs(P.nx) > 0.6)
    spm = ss(1.35, 0.85, y) * (fbm(x * 16 + 7, y * 16, z * 16, 3) > 0.56) * 0.5
    C = np.where(spl[..., None], P.mix(C, mcol, spm), C)
    # ---- el değen yerler: aşınmış boya, astar, parlamış metal
    for (pc, rad) in WEAR_SRC:
        d_ = np.sqrt((x - pc[0]) ** 2 + (y - pc[1]) ** 2 + (z - pc[2]) ** 2)
        w_ = np.clip(1 - d_ / rad, 0, 1) * (0.5 + 0.5 * P.hi) * cov * PAINTc
        C = P.mix(C, P.mix(lin(PRIMER), lin(0x77797A), ss(0.5, 0.9, w_)), np.clip(w_ * 1.2, 0, 0.8))
        P.GL = P.GL + 0.25 * w_
    # ---- pas akıntısı (menteşe, kilit, cıvata altından), dik yüzlerde
    vert = cov & (np.abs(P.ny) < 0.55)
    for (pc, wdt, L) in RUST_SRC:
        dy = pc[1] - y
        hx = np.sqrt((x - pc[0]) ** 2 + (z - pc[2]) ** 2)
        st = fbm(x * 30 + pc[0] * 7, y * 3, z * 30 + pc[2] * 7, 2)
        m_ = vert & (dy > -0.01) & (dy < L) & (hx < wdt * (0.6 + 0.8 * st)) & (hx < 0.4)
        a_ = np.clip(1 - dy / L, 0, 1) ** 1.3 * (st > 0.42) * 0.55
        C = np.where(m_[..., None], P.mix(C, lin(RUST) * (0.8 + 0.4 * P.hi[..., None]), a_), C)
    # ---- alev gizleyicinin önünde kalkanda is (ateşin kalkana vuran dumanı)
    mp = np.isin(pid, [ID_P, ID_R])
    tw = (0.0, PITCH[1] + 0.24, PITCH[2] + 0.86)
    d_ = np.sqrt((x - tw[0]) ** 2 + (y - tw[1]) ** 2 + (z - tw[2]) ** 2)
    so = np.clip(1 - d_ / 0.16, 0, 1) ** 1.5 * mp * (P.nz > 0.5)
    C = P.mix(C, lin(0x2A2620), 0.45 * so)
    P.C = C
