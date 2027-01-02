# M730A2 taşıyıcı (M548 ailesi): Improved Chaparral'in paletli altlığı (2027-01-02, chaparral modelcisi).
# Yürüyüş takımı ve kit sarmalayıcıları _m113'ten. Eksenler oyunun: +x aracın SOLU, y yukarı, z ileri, orijin kulenin ekseni,
# yer y = 0. Ölçüler kullanıcının altı resminden çözüldü (plan.md); belgeli toplamlar (boy 6,09; en 2,69) tutar.
# Düzen: önde üstü açık kabin (sürücü solda, sağda iki kişilik ve tek kişilik minder), burun yanakları pahlı; kabinin arkasında
# motor bölmesi (iki yanda ızgara, ortada alev sacı), onun arkasında dik alev kalkanı; arkada alçak düz güverte ve kaide; önde raf
# üstünde altı branda yayı.
import math
import bmesh
from mathutils import Vector
from mathutils.geometry import tessellate_polygon
import _m113 as H
from _m113 import *  # noqa: F401,F403

XS = 1.300       # arka gövdenin yan levhası
XC = 1.330       # kabin ve motor bölmesinin yan levhası
XL = 0.86        # alt tekne
BELLY, SPON = 0.43, 0.885
XF = 1.352       # ön çamurluğun dış yüzü
YL, YD = 1.219, 1.358         # arka yan duvarın üstü, güverte
YT, YK = 1.964, 1.984         # kabinin ve motor bölmesinin üst kenarı; kabin ağzının ön kenarı
ZR, ZBX = -1.99, -1.63        # arka levha; paletin arkasındaki kutunun önü
ZC, ZP = 1.497, 2.47          # kabin arka duvarı; motor bölmesi ile mürettebat yeri arasındaki bölme
ZI = 3.30                     # kabin ağzının ön kenarı
XDK = 1.229                   # güverte yarı eni
ZD0, ZD1 = -1.918, 1.472       # güvertenin arka ve ön ucu
# burun: kaporta üst önü, diz, alt kenar, alt levhanın dibi (z, y) ve yarı enler
NT, NK, NB, NL = (3.762, 1.868), (3.742, 1.395), (3.428, 0.792), (3.20, 0.43)
WT, WK, WB = 1.243, 1.230, 1.264
SF0, SF1 = (3.453, 1.922), (3.400, 0.885)     # yan levhanın ön kenarı (üst, alt)
YE, YI = 0.535, 0.449         # paletin arkasındaki kutunun altı (dış, iç)
H.ID_R = 0.237                 # gergi tekerleği (resimde 0,237; _m113'ünki 0,25)
GEAR = H.Gear(1.08, [-0.555, 0.13, 0.87, 1.615, 2.295], 0.35, (3.045, 0.565), (-1.267, 0.41))

OLIVE_IN = 0x6B6B52      # kabin içi (açık zeytin, tozlu)
DARK_C = 0x17181A
VINYL_C = 0x1B1C1F       # siyah vinil minder
SKIRT_C = 0x2A2623       # siyah lastik örtü, tozlu
LENS_W, LENS_B = 0xA9AFAE, 0x2C3A48
RED_C, AMBER_C = 0x8E1F18, 0xA8682A
YELLOW_C = 0xC39A22
WOOD_H = 0x6B4E33


# ---------------------------------------------------------------- yardımcılar
def rv(g, c, normal, r, col=None, cls=PAINT, lvl=2):
    """Basık kubbe başlı cıvata/perçin: yanı 36° (45°'nin altında olunca akıllı izdüşüm bütün başı tek ada yapar)."""
    lathe(g, (0, 0, 0), 'z', [(r, 0.0), (r * 0.68, r * 0.23), (0.0, r * 0.40)], col, cls, n=6, M=Tr(*c) @ H.frame(normal), lvl=lvl)


def rv_line(g, p0, p1, n, normal, r, col=None, cls=PAINT, lvl=2):
    p0, p1 = Vector(p0), Vector(p1)
    for k in range(n):
        rv(g, tuple(p0.lerp(p1, k / max(1, n - 1))), normal, r, col, cls, lvl)


def tube_s(g, pts, r, cuts=(), col=None, cls=PAINT, n=8, lvl=None, pat=None):
    """Kitin tube'u gibi ama cuts'taki aralıkların (i: i ile i+1 arası) ortasından ayrı parçalara bölünür: kıvrık uzun borunun
    tek adası kutusunu boş bırakır; parçalar doku kâğıdına düz şerit olarak oturur. Halkalar ortak hesaplanır, ek görünmez."""
    P, br = [], []
    for i, p in enumerate(pts):
        P.append(Vector(p))
        if i in cuts:
            P.append((Vector(p) + Vector(pts[i + 1])) / 2)
            br.append(len(P) - 1)
    m = len(P)
    tang = []
    for i in range(m):
        a = (P[min(m - 1, i + 1)] - P[i]).normalized() if i < m - 1 else Vector((0, 0, 0))
        b = (P[i] - P[i - 1]).normalized() if i > 0 else Vector((0, 0, 0))
        tang.append((a + b).normalized())
    u = tang[0].orthogonal().normalized()
    rings = []
    for i, p in enumerate(P):
        t = tang[i]
        u = (u - t * u.dot(t)).normalized()
        w = t.cross(u)
        rings.append([p + r * (math.cos(2 * math.pi * k / n) * u + math.sin(2 * math.pi * k / n) * w) for k in range(n)])
    e = [0] + br + [m - 1]
    for i0, i1 in zip(e, e[1:]):
        bm = bmesh.new()
        V = [[bm.verts.new(q) for q in rings[i]] for i in range(i0, i1 + 1)]
        for A, B in zip(V, V[1:]):
            for k in range(n):
                bm.faces.new((A[k], A[(k + 1) % n], B[(k + 1) % n], B[k]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        c = (P[i0] + P[i0 + 1]) / 2
        f = bm.faces[0]
        f.normal_update()
        if f.normal.dot(f.calc_center_median() - c) < 0:
            bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
        g.put(bm, col, cls, pat, lvl=lvl)


def ring_slab(g, M, outer, inner, t, t0=0.0, col=None, cls=PAINT, lvl=None):
    """Çokgen halka levha: her kenarı ayrı parça (bütün halka tek ada olunca ortası boş kalır)."""
    n = len(outer)
    W = lambda p, z: tuple(M @ Vector((p[0], p[1], z)))
    up = tuple(M.to_3x3() @ Vector((0, 0, 1)))
    for i in range(n):
        a, b, c, d = outer[i], outer[(i + 1) % n], inner[(i + 1) % n], inner[i]
        poly(g, [[W(a, t), W(b, t), W(c, t), W(d, t)]], up, col, cls, lvl=lvl)
        o = M.to_3x3() @ Vector(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, 0))
        poly(g, [[W(a, t), W(b, t), W(b, t0), W(a, t0)]], tuple(o), col, cls, lvl=lvl)


def _area2(lp):
    return sum(lp[i][0] * lp[(i + 1) % len(lp)][1] - lp[(i + 1) % len(lp)][0] * lp[i][1] for i in range(len(lp)))


def rc(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def slab(g, M, outline, t, holes=(), col=None, cls=PAINT, pat=None, lvl=None, t0=0.0):
    """Yüzeye oturan levha: M çerçevesinde (x, y) çevre çizgisi, z = t'de ön yüz (delikli) ve dış kenar; oturduğu yüz yok."""
    loops = [list(outline)] + [list(h) for h in holes]
    tris = tessellate_polygon([[Vector((p[0], p[1], 0)) for p in lp] for lp in loops])
    allp = [p for lp in loops for p in lp]
    bm = bmesh.new()
    T = [bm.verts.new((p[0], p[1], t)) for p in allp]
    for tr in tris:
        try:
            f = bm.faces.new((T[tr[0]], T[tr[1]], T[tr[2]]))
        except ValueError:
            continue
        f.normal_update()
        if f.normal.z < 0:
            f.normal_flip()
    n = len(outline)
    B = [bm.verts.new((p[0], p[1], t0)) for p in outline]
    sg = 1 if _area2(outline) > 0 else -1
    for i in range(n):
        j = (i + 1) % n
        f = bm.faces.new((T[i], T[j], B[j], B[i]))
        f.normal_update()
        a, b = outline[i], outline[j]
        if f.normal.dot(Vector(((b[1] - a[1]) * sg, -(b[0] - a[0]) * sg, 0))) < 0:
            f.normal_flip()
    with g.at(M):
        g.put(bm, col, cls, pat, lvl=lvl)


def pocket(g, M, outline, d, col=None, cls=PAINT, bcol=None, bcls=None, lvl=None, top=0.0, back=True):
    """Oyuk: M çerçevesinde çevre çizgisi boyunca z = top'tan −d'ye içe bakan yan duvarlar ve dip."""
    bm = bmesh.new()
    n = len(outline)
    A = [bm.verts.new((p[0], p[1], top)) for p in outline]
    B = [bm.verts.new((p[0], p[1], -d)) for p in outline]
    sg = 1 if _area2(outline) > 0 else -1
    for i in range(n):
        j = (i + 1) % n
        f = bm.faces.new((A[i], A[j], B[j], B[i]))
        f.normal_update()
        a, b = outline[i], outline[j]
        if f.normal.dot(Vector((-(b[1] - a[1]) * sg, (b[0] - a[0]) * sg, 0))) < 0:
            f.normal_flip()
    with g.at(M):
        g.put(bm, col, cls, None, lvl=lvl)
        if back:
            poly(g, [[(p[0], p[1], -d) for p in outline]], (0, 0, 1), bcol if bcol is not None else col, bcls or cls, lvl=lvl)


def loop3(M, outline, z=0.0):
    """Yerel çevre çizgisinin dünya noktaları (levhadaki delik için)."""
    return [tuple(M @ Vector((p[0], p[1], z))) for p in outline]


def frame_strips(g, M, x0, y0, x1, y1, b, t, col=None, cls=PAINT, lvl=None):
    """Oyuğun çevresindeki çerçeve (dört şerit tek parça)."""
    slab(g, M, rc(x0 - b, y0 - b, x1 + b, y1 + b), t, [rc(x0, y0, x1, y1)], col, cls, lvl=lvl)


def cleat(g, c, n, lvl=1, s=1.0):
    """Branda kancası: küçük kubbe, altında aşağı incelen kısa dil; boyası aşınmış, parlak."""
    c, n = Vector(c), Vector(n).normalized()
    with g.at(basis(tuple(c), tuple(n), (0, 1, 0))):
        D = Drop(g, tuple(-n))
        cylp(D, (0, 0.006 * s, 0.005 * s), (0, -0.030 * s, 0.011 * s), 0.0105 * s, 0x7C7C6A, STEEL, n=6, r2=0.0042 * s, lvl=lvl)
        rv(g, (0, 0.003 * s, 0.0), (0, 0, 1), 0.0145 * s, 0x6C6D5B, STEEL, lvl=2)


def cleats(g, p0, p1, n, nrm, lvl=1, s=1.0):
    p0, p1 = Vector(p0), Vector(p1)
    for k in range(n):
        cleat(g, p0.lerp(p1, k / max(1, n - 1)), nrm, lvl, s)


def eye(g, c, axis, R, r, col=None, cls=PAINT, a0=0.0, a1=None, n=14, lvl=1):
    torus(g, c, axis, R, r, col, cls, n=n, m=6, lvl=lvl, a0=a0, a1=a1)


def shackle(g, c, s=1.0, out=(0, 0, 1), lvl=0, col=0x6E706B):
    """U kilit: pim (yana), kulaklar ve aşağı sarkan yay; c pimin ortası, out dışa."""
    with g.at(basis(c, out, (0, 1, 0))):
        pts = [(-0.034 * s, 0.0, 0.0), (-0.036 * s, -0.045 * s, 0.006), (-0.050 * s, -0.085 * s, 0.012)]
        for a in range(200, 341, 20):
            pts.append((0.052 * s * math.cos(math.radians(a)), (-0.105 + 0.052 * math.sin(math.radians(a))) * s, 0.016))
        pts += [(0.050 * s, -0.085 * s, 0.012), (0.036 * s, -0.045 * s, 0.006), (0.034 * s, 0.0, 0.0)]
        tube(g, pts, 0.0125 * s, col, STEEL, n=8, lvl=lvl)
        for x in (-0.034, 0.034):
            cyl(g, (x * s, 0, 0), 0.023 * s, 0.022 * s, 'x', col, STEEL, n=12, lvl=lvl)
        cyl(g, (0, 0, 0), 0.0125 * s, 0.125 * s, 'x', BRIGHT_C, BRIGHT, n=8, lvl=lvl)


def toggle(g, M, w=0.068, h=0.185):
    """Sıkma mandalı, oyuğun içinde: taban, kol, üst kanca (motor kapağının yanındaki mandallar)."""
    with g.at(M):
        box(g, (0, 0.012, -0.018), (w * 0.52, h * 0.42, 0.014), None, PAINT)
        box(g, (0, 0.0, -0.004), (w * 0.26, h * 0.46, 0.012), 0x8C9090, BRIGHT, M=Rx(0.10))
        cyl(g, (0, h * 0.22, -0.006), 0.009, w * 0.66, 'x', 0x8C9090, BRIGHT, n=8)
        for x in (-1, 1):
            cyl(g, (x * w * 0.28, h * 0.19, -0.006), 0.013, 0.012, 'x', STEEL_C, STEEL, n=8)


def holes_line(us, v, r, n=12):
    return [circle(u, v, r, n) for u in us]


# ================================================================ gövde
def fz(y):
    """Burun yüzünün z'si, y yüksekliğinde."""
    if y >= NK[1]:
        return NK[0] + (NT[0] - NK[0]) * (y - NK[1]) / (NT[1] - NK[1])
    return NB[0] + (NK[0] - NB[0]) * (y - NB[1]) / (NK[1] - NB[1])


def fw(y):
    """Burun yüzünün yarı eni."""
    if y >= NK[1]:
        return WK + (WT - WK) * (y - NK[1]) / (NT[1] - NK[1])
    return WB + (WK - WB) * (y - NB[1]) / (NK[1] - NB[1])


_su = Vector((0, NT[1] - NK[1], NT[0] - NK[0])).normalized()
_sl = Vector((0, NK[1] - NB[1], NK[0] - NB[0])).normalized()
NFU = Vector((1, 0, 0)).cross(_su)
NFL = Vector((1, 0, 0)).cross(_sl)
# yerel çerçeveler: x dünyanın +x'i, y yüz boyunca yukarı (orijin y = 0 hizasında değil: dizde ve alt kenarda), z dışa
FU = frame_of(Vector((1, 0, 0)), _su, NFU, (0.0, NK[1], NK[0]))
FL = frame_of(Vector((1, 0, 0)), _sl, NFL, (0.0, NB[1], NB[0]))


def ul(h):
    """Dünya yüksekliği → üst yüzde yerel y."""
    return (h - NK[1]) / _su.y


def ll(h):
    return (h - NB[1]) / _sl.y


def sf(y):
    """Yan levhanın ön kenarının z'si."""
    return SF1[0] + (SF0[0] - SF1[0]) * (y - SF1[1]) / (SF0[1] - SF1[1])


LAMP_X, LAMP_Y = 0.972, 1.672


def lamp_outline(s):
    """Far oyuğunun çevresi (üst yüzün yerel ekseninde): yatık süperelips, üstü kaportaya yakın."""
    out = []
    for k in range(28):
        a = 2 * math.pi * k / 28
        c, d = math.cos(a), math.sin(a)
        e = 0.80
        out.append((s * LAMP_X + 0.200 * math.copysign(abs(c) ** e, c), ul(LAMP_Y) + 0.164 * math.copysign(abs(d) ** e, d)))
    return out


def hull(g):
    """Tekne, sponson tabanları, arka yan levhalar, burun."""
    for s in (1, -1):
        X, W = s * XL, s * XS
        poly(g, [[(X, BELLY, ZR), (X, BELLY, NL[0]), (X, NB[1], NB[0]), (X, SPON, fz(SPON)), (X, SPON, ZR)]], (s, 0, 0))
        poly(g, [[(X, SPON, ZBX), (W, SPON, ZBX), (W, SPON, ZC), (s * XC, SPON, ZC), (s * XC, SPON, 3.24), (X, SPON, 3.24)]], (0, -1, 0))
        poly(g, [[(X, SPON, 3.24), (s * XC, SPON, 3.24), (s * XC, SPON - 0.02, SF1[0] - 0.002), (s * WB, NB[1], NB[0]), (X, NB[1], NB[0])]], (0, -1, 0.15))
        # paletin arkasındaki kutu
        poly(g, [[(X, YI, ZBX), (W, YE, ZBX), (W, SPON, ZBX), (X, SPON, ZBX)]], (0, 0, 1))
        poly(g, [[(X, YI, ZBX), (W, YE, ZBX), (W, YE, ZR), (X, YI, ZR)]], (0, -1, 0))
        # arka yan levha (solda, yan yüzü pahlı oyuk içinde yuvarlak priz)
        M = basis((W, 0, 0), (s, 0, 0), (0, 1, 0))      # solda yerel x = −z
        rec = [(1.742, 0.668), (1.924, 0.672), (1.938, 0.840), (1.886, 0.878), (1.742, 0.876)]
        hole = [loop3(M, rec)] if s > 0 else []
        poly(g, [[(W, YE, ZR), (W, YE, ZBX), (W, SPON, ZBX), (W, SPON, ZC), (W, YL, ZC), (W, YL, ZR)]] + hole, (s, 0, 0))
        if s > 0:
            # oyuk: arka yan duvarı yatık (huni gibi), dibinde cıvatalı priz
            dip = [(1.746, 0.672), (1.905, 0.676), (1.905, 0.838), (1.872, 0.872), (1.746, 0.872)]
            strip(g, loop3(M, rec) + loop3(M, rec)[:1], loop3(M, dip, -0.062) + loop3(M, dip, -0.062)[:1], lambda c: Vector((0.25, 0.772 - c.y, -1.83 - c.z)))
            poly(g, [loop3(M, dip, -0.062)], (1, 0, 0), 0x35372D)
            with g.at(M @ Tr(1.822, 0.768, -0.062)):
                lathe_sec(g, (0, 0, 0), 'z', [(0.078, 0.0), (0.078, 0.009), (0.060, 0.010), (0.060, 0.034), (0.054, 0.040), (0.046, 0.036), (0.046, 0.016), (0.030, 0.016)], 22, col=0x45473A)
                lathe_sec(g, (0, 0, 0), 'z', [(0.030, 0.016), (0.030, 0.030), (0.022, 0.034), (0.0, 0.034)], 14, col=0x3A3B33)
                with g.lvl(2):
                    for a in range(45, 360, 90):
                        rv(g, (0.068 * math.cos(math.radians(a)), 0.068 * math.sin(math.radians(a)), 0.009), (0, 0, 1), 0.0085)
    # taban ve alt ön levha
    poly(g, [[(XL, BELLY, ZR), (-XL, BELLY, ZR), (-XL, BELLY, NL[0]), (XL, BELLY, NL[0])]], (0, -1, 0))
    poly(g, [[(XL, BELLY, NL[0]), (-XL, BELLY, NL[0]), (-XL, NB[1], NB[0]), (XL, NB[1], NB[0])]], (0, -0.45, 0.9))
    # burun yüzleri, yanaklar, kaporta
    lamps = [lamp_outline(1), lamp_outline(-1)]
    poly(g, [[(WK, NK[1], NK[0]), (-WK, NK[1], NK[0]), (-WT, NT[1], NT[0]), (WT, NT[1], NT[0])]] + [loop3(FU, o) for o in lamps], tuple(NFU))
    poly(g, [[(WB, NB[1], NB[0]), (-WB, NB[1], NB[0]), (-WK, NK[1], NK[0]), (WK, NK[1], NK[0])]], tuple(NFL))
    for s in (1, -1):
        a, b, c = (s * XC, SF0[1], SF0[0]), (s * XC, NK[1], sf(NK[1])), (s * XC, SPON - 0.02, SF1[0] - 0.002)
        poly(g, [[a, b, (s * WK, NK[1], NK[0]), (s * WT, NT[1], NT[0])]], (s, 0, 0.35))
        poly(g, [[b, c, (s * WB, NB[1], NB[0]), (s * WK, NK[1], NK[0])]], (s, 0, 0.3))
    poly(g, [[(XC, SF0[1], SF0[0]), (-XC, SF0[1], SF0[0]), (-WT, NT[1], NT[0]), (WT, NT[1], NT[0])]], (0, 1, 0.3))
    for s, o in ((1, lamps[0]), (-1, lamps[1])):
        pocket(g, FU, o, 0.115, None, PAINT, 0x24261F)
    with g.lvl(1):
        for s in (1, -1):
            weld(g, [(s * XC, SF0[1] - 0.004, SF0[0] - 0.002), (s * XC, SPON, SF1[0])], 0.006)
            weld(g, [(s * WT, NT[1] - 0.004, NT[0]), (s * WK, NK[1], NK[0] + 0.001), (s * WB, NB[1] + 0.01, NB[0] + 0.002)], 0.006)
            weld(g, [(s * XL, BELLY + 0.01, NL[0] + 0.003), (s * XL, NB[1] - 0.01, NB[0])], 0.006)
        weld(g, [(WT, NT[1], NT[0]), (-WT, NT[1], NT[0])], 0.006)
        for s in (1, -1):
            weld(g, [(s * (WB - 0.01), NB[1] + 0.001, NB[0] + 0.001), (s * (XL + 0.01), NB[1] + 0.001, NB[0] + 0.001)], 0.005)


def side_band(g, s):
    """Arka yan levhanın dışındaki kuşak (branda yakası): üstte düz lama, altta kancalı sığ oluk."""
    M = basis((s * XS, 0, 0), (s, 0, 0), (0, 1, 0))
    u = lambda z: -s * z  # yerel x: solda −z, sağda +z
    ze = -1.757
    a, b = sorted((u(ze), u(ZC)))
    slab(g, M, rc(a, 1.106, b, 1.206), 0.018)
    slab(g, M, rc(a, 1.030, b, 1.042), 0.020)
    e = sorted((u(ze), u(ze + 0.011)))
    slab(g, M, rc(e[0], 1.042, e[1], 1.106), 0.018)
    with g.lvl(1):
        slab(g, M, rc(a, 1.106, b, 1.115), 0.024, t0=0.018)
        slab(g, M, rc(a, 1.206, b, 1.214), 0.010)
    cleats(g, (s * XS, 1.078, -1.620), (s * XS, 1.078, -1.620 + 0.2122 * 14), 15, (s, 0, 0))
    cleat(g, (s * XS, 1.078, -1.840), (s, 0, 0))


def fender(g, fo, fi, tail, xf, xb, w, holes=(), cap=False):
    """Saç çamurluk: gövdeye cıvatalı düz flanş, yuvarlak omuz, dışa kabarık düz yüz. fo/fi flanşın dış ve iç yayı (z, y),
    tail düz yüzün kalan çevresi (yayın sonundan başına). Önü ve altı açık ince saç."""
    n = len(fo)
    zc, yc = sum(p[0] for p in tail) / len(tail), sum(p[1] for p in tail) / len(tail)
    q = []
    for i in range(n):
        a, b = fi[max(0, i - 1)], fi[min(n - 1, i + 1)]
        d = Vector((b[0] - a[0], b[1] - a[1])).normalized()
        k = Vector((-d.y, d.x))
        q.append(k if k.dot(Vector((zc - fi[i][0], yc - fi[i][1]))) > 0 else -k)

    def R(o, h):
        return [(xf + h * (xb - xf), fi[i][1] + q[i].y * o * w, fi[i][0] + q[i].x * o * w) for i in range(n)]
    A = [(xf, y, z) for (z, y) in fo]
    strip(g, [(xf - 0.006, y, z) for (z, y) in fo], A, lambda c: Vector((0, c.y - yc, c.z - zc)), lvl=1)
    rs = [R(0, 0), R(0.20, 0.56), R(0.55, 0.90), R(1.0, 1.0)]
    strip(g, A, rs[0], (1, 0, 0))
    for a, b in zip(rs, rs[1:]):
        strip(g, a, b, lambda c: Vector((0.05, c.y - yc, c.z - zc)))
    face = rs[-1] + [(xb, y, z) for (z, y) in tail]
    hs = [[(xb, y, z) for (z, y) in h] for h in holes]
    poly(g, [face] + hs, (1, 0, 0))
    if cap:
        T0 = (xb, tail[0][1], tail[0][0])
        for a, b in zip(rs, rs[1:]):
            poly(g, [[a[-1], b[-1], T0]], (0.8, 0, 0.6))
    # sacın iç yüzü ve açık kenarı
    t = 0.007
    inn = [(p[0] - t, p[1], p[2]) for p in face]
    poly(g, [inn] + [[(p[0] - t, p[1], p[2]) for p in h] for h in hs], (-1, 0, 0), lvl=1)
    k0 = len(rs[-1])
    E = face[k0 - 1:] + face[:1]
    strip(g, E, [(p[0] - t, p[1], p[2]) for p in E], lambda c: Vector((0, c.y - yc - 0.05, c.z - zc)), lvl=1)
    for h in hs:
        hz, hy = sum(p[2] for p in h) / len(h), sum(p[1] for p in h) / len(h)
        H_ = h + h[:1]
        strip(g, H_, [(p[0] - t, p[1], p[2]) for p in H_], lambda c: Vector((0, hy - c.y, hz - c.z)), lvl=1)


def shrouds(g):
    """Palet örtüsü (sol; aynası sağ): üst kuşak ve cıvataları, siyah lastik örtü, ön ve arka saç çamurluklar."""
    M = basis((0, 0, 0), (1, 0, 0), (0, 1, 0))      # yerel x = −z, yerel z = x
    xb = 1.346
    slab(g, M, rc(-3.079, 0.921, 1.338, 0.966), xb, t0=XS)
    slab(g, M, rc(-3.079, 0.966, 1.338, 0.987), xb + 0.007, t0=XS)
    with g.lvl(1):
        slab(g, M, rc(-3.079, 0.921, 1.338, 0.9285), xb + 0.004, t0=xb)
    with g.lvl(2):
        for z in (-1.176, -0.547, 0.082, 0.711, 1.340, 1.969, 2.598, 2.931):
            rv(g, (xb, 0.946, z), (1, 0, 0), 0.0130)
    # lastik örtü: üst kenarı içe kıvrık
    za, ze = -1.319, 3.056
    sec = [(1.339, 0.533), (1.339, 0.887), (1.335, 0.908), (1.326, 0.924)]
    for (x0, y0), (x1, y1) in zip(sec, sec[1:]):
        poly(g, [[(x0, y0, za), (x0, y0, ze), (x1, y1, ze), (x1, y1, za)]], (1, 0.1, 0), SKIRT_C, RUBBER)
    poly(g, [[(1.329, 0.533, za), (1.329, 0.533, ze), (1.329, 0.660, ze), (1.329, 0.660, za)]], (-1, 0, 0), SKIRT_C, RUBBER)
    poly(g, [[(1.329, 0.533, za), (1.339, 0.533, za), (1.339, 0.533, ze), (1.329, 0.533, ze)]], (0, -1, 0), SKIRT_C, RUBBER)
    poly(g, [[(1.329, 0.840, za), (1.339, 0.840, za), (1.335, 0.908, za), (1.326, 0.908, za)]], (0, 0, -1), SKIRT_C, RUBBER, lvl=1)
    # ön çamurluk: dişliyi gösteren yarım ay pencere; önü açık
    fo = [(3.091, 0.986), (3.175, 0.985), (3.253, 0.964), (3.332, 0.914), (3.389, 0.865), (3.388, 0.831)]
    fi = [(3.091, 0.939), (3.172, 0.935), (3.232, 0.917), (3.296, 0.882), (3.351, 0.836), (3.385, 0.792)]
    half = [(3.081, 0.637), (3.247, 0.637)] + [(3.164 + 0.085 * math.cos(math.radians(a)), 0.643 + 0.098 * math.sin(math.radians(a))) for a in range(0, 181, 20)]
    kay = lambda L: [(z - 0.007, y - 0.011) for (z, y) in L]      # iki yan resmin ortalaması
    fender(g, kay(fo), kay(fi), kay([(3.380, 0.708), (3.372, 0.654), (3.173, 0.590), (3.059, 0.556), (3.059, 0.883), (3.091, 0.883)]), XC + 0.006, XF, 0.032, [kay(half)], cap=True)
    # arka çamurluk: gövdenin yan levhasına oturur, belirgin omuz
    fo = [(-1.773, 0.566), (-1.771, 0.667), (-1.729, 0.781), (-1.660, 0.869), (-1.559, 0.945), (-1.445, 0.982), (-1.342, 0.989)]
    fi = [(-1.709, 0.553), (-1.707, 0.654), (-1.672, 0.755), (-1.612, 0.823), (-1.530, 0.873), (-1.440, 0.903), (-1.344, 0.919)]
    fender(g, fo, fi, [(-1.357, 0.843), (-1.333, 0.843), (-1.333, 0.536)], XS + 0.006, XF - 0.004, 0.046,
           [circle(-1.421, 0.562, 0.0125, 8)])
    # flanşın alt ucu (yuvarlak köşe), dikey bağlantı lamaları
    with g.lvl(1):
        poly(g, [[(XS + 0.006, 0.566, -1.773), (XS + 0.006, 0.549, -1.762), (XS + 0.006, 0.546, -1.745), (XS + 0.006, 0.553, -1.709)]], (1, 0, 0))
        slab(g, M, rc(1.248, 0.536, 1.318, 0.842), 1.3475, t0=1.335)
        slab(g, M, rc(1.318, 0.536, 1.340, 0.842), 1.3435, t0=1.335)
        slab(g, M, rc(-3.060, 0.543, -2.996, 0.879), 1.3475, t0=1.335)
        slab(g, M, rc(-3.014, 0.543, -2.996, 0.879), 1.3505, t0=1.3475)
    with g.lvl(2):
        for (z, y) in ((-1.357, 0.961), (-1.588, 0.897), (-1.729, 0.705), (-1.747, 0.577)):
            rv(g, (XS + 0.006, y, z), (1, 0, 0), 0.0130)
        for y in (0.814, 0.713, 0.612, 0.552):
            rv(g, (1.3475, y, -1.300 + 0.012 * (0.814 - y) / 0.26), (1, 0, 0), 0.0130)
        for (z, y) in kay(((3.113, 0.961), (3.212, 0.948), (3.303, 0.902), (3.372, 0.846))):
            rv(g, (XC + 0.006, y, z), (1, 0, 0), 0.0130)
        for y in (0.828, 0.727, 0.629, 0.565):
            rv(g, (1.3475, y, 3.037), (1, 0, 0), 0.0130)


PAD_O = [(-.095, -.030), (-.066, -.061), (.066, -.061), (.095, -.030), (.095, .040), (.054, .040), (.043, .060), (-.043, .060), (-.054, .040), (-.095, .040)]


def track2(g, G):
    """Palet (T130E1): düzey 0 sürekli bant; düzey 1 pabuç başına basamaklı sekizgen lastik, pim borusu, kılavuz dişi; düzey 2
    yandan görünen kenar: pime sarılan eğri kenar kolu, pim yatağı ve somunu, kanat lastiği; öndeki ve arkadaki dönüşte ayrıca
    lastiğin çelik çerçevesi, basamaklı menteşe boruları ve dişlinin girdiği pencereler. Perçin ve zikzak dikiş boya kancasında."""
    h = H.TRACK_T / 2
    w = H.TRACK_W / 2
    xc = G.xc
    nb = int(sum((Vector(G.path[(i + 1) % len(G.path)]) - Vector(G.path[i])).length for i in range(len(G.path))) / 0.06)
    smp, L = H.resample(G.path, nb)
    smp = H._smooth_tangents(smp)
    yo, yi_ = -0.0030, h
    wb, cw = w - 0.006, 0.012
    ym = (yo + yi_) / 2
    sec = ((wb - cw, yo), (wb, ym), (wb - cw, yi_), (-wb + cw, yi_), (-wb, ym), (-wb + cw, yo))
    bm = bmesh.new()
    vs = []
    for (p, d) in smp:
        nzy = Vector((-d[1], d[0]))
        vs.append([bm.verts.new((xc + dx, p[1] + nzy[1] * off, p[0] + nzy[0] * off)) for (dx, off) in sec])
    for k in range(len(vs)):
        A, B = vs[k], vs[(k + 1) % len(vs)]
        for j in range(6):
            bm.faces.new((A[j], A[(j + 1) % 6], B[(j + 1) % 6], B[j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    g.put(bm, H.TRACK_COL, STEEL)
    ns = max(8, int(round(L / H.PITCH_T)))
    smp, L = H.resample(G.path, ns)
    smp = H._smooth_tangents(smp)
    pt = L / ns
    G.shoes, G.pt = smp, pt
    hp = pt / 2
    yb, yt, ins = yo + 0.0001, -0.0228, 0.0135
    top = [(x - math.copysign(ins if abs(x) > 0.05 else ins * 0.8, x), z - (ins if z > 0 else -ins) * (1.0 if abs(z) > 0.035 else 0.0)) for (x, z) in PAD_O]
    py, pr = 0.0006, 0.0234                          # pim ekseni (banda göre) ve yatağın yarıçapı
    for k, (p, d) in enumerate(smp):
        M = H.shoe_frame(xc, p, d)
        ny_ = -d[0]                                   # dış yüzün dünya y'si (−1 yere bakar)
        gizli = p[1] > 0.62 and G.id[0] + 0.05 < p[0] < G.sp[0] - 0.02      # üst kol: örtünün ve sponsonun içinde
        donus = not gizli and (p[0] > G.sp[0] + 0.02 or p[0] < G.id[0] - 0.02 or (p[0] > G.wheels[-1] + 0.20 and p[1] < G.sp[1]))
        with g.at(M), g.lvl(1):
            # lastik (dışa bakan kesik piramit, tek UV adası)
            bm = bmesh.new()
            Bv = [bm.verts.new((x, yb, z)) for (x, z) in PAD_O]
            Tv = [bm.verts.new((x, yt, z)) for (x, z) in top]
            fs = [bm.faces.new(Tv)] + [bm.faces.new((Bv[i], Bv[(i + 1) % 10], Tv[(i + 1) % 10], Tv[i])) for i in range(10)]
            for f in fs:
                f.normal_update()
                if f.normal.y > 0:
                    f.normal_flip()
            g.put(bm, 0x2C2722, RUBBER)
            down = (g.Ms[-1].to_3x3() @ Vector((0, -1, 0))).normalized()
            prism(Drop(g, tuple(down)), [(-0.036, yi_), (0.036, yi_), (0.022, yi_ + 0.065), (-0.022, yi_ + 0.065)], -0.021, 0.021, 'zy', H.TRACK_COL, STEEL)
            # pim borusu (pabuçların birleştiği yer): dönüşte üç basamak, ötekilerde tek yarım yuvarlak
            a_ = [math.radians(v) for v in (200, 235, 270, 305, 340)]
            seg = ((-0.138, -0.0585, 0.0165, 0.0), (-0.0565, 0.0565, 0.0185, -0.002), (0.0585, 0.138, 0.0165, 0.0)) if donus else ((-w + 0.05, w - 0.05, 0.0175, 0.0),)
            for (xa, xb, r_, dy) in seg:
                A = [(xa, py + dy + r_ * math.sin(a), hp + r_ * math.cos(a)) for a in a_]
                B = [(xb, py + dy + r_ * math.sin(a), hp + r_ * math.cos(a)) for a in a_]
                strip(g, A, B, (0, -1, 0), 0x5C5850, STEEL)
                if donus:
                    with g.lvl(2):
                        poly(g, [A], (-1, 0, 0), 0x4A463F, STEEL)
                        poly(g, [B], (1, 0, 0), 0x4A463F, STEEL)
        if gizli:
            continue
        with g.at(M), g.lvl(2):
            # dış kenar: pime sarılan eğri kol (üstte), altında kanat lastiği
            x1, x0 = w - 0.0005, w - 0.016
            ust = [(-hp - 0.006, 0.0215), (-hp + 0.030, yi_ + 0.0012), (hp - 0.022, yi_ + 0.0012)]
            alt = [(-hp - 0.004, 0.0060), (-hp + 0.024, 0.0005), (-hp + 0.038, 0.0060), (hp - 0.020, 0.0060)]
            poly(g, [[(x1, v, u) for (u, v) in ust] + [(x1, v, u) for (u, v) in reversed(alt)]], (1, 0, 0), 0x4E4A42, STEEL)
            strip(g, [(x1, v, u) for (u, v) in ust], [(x0, v, u) for (u, v) in ust], (0, 1, 0), 0x4E4A42, STEEL)
            za, zb = -hp + 0.034, hp - 0.026
            K8 = [(w - 0.004, 0.0060, za), (w - 0.004, 0.0060, zb), (w - 0.006, -0.0195, zb - 0.010), (w - 0.006, -0.0195, za + 0.007)]
            poly(g, [K8], (1, 0, 0), 0x2F2822, RUBBER)
            for sx in ((1, -1) if donus else (1,)):
                F_ = [(sx * (w - 0.006), -0.0195, za + 0.007), (sx * (w - 0.006), -0.0195, zb - 0.010), (sx * 0.148, -0.0195, zb - 0.010), (sx * 0.136, -0.0195, zb - 0.024),
                      (sx * 0.136, -0.0195, za + 0.018), (sx * 0.148, -0.0195, za + 0.007)]
                E_ = [(sx * (w - 0.004), 0.0, za), (sx * (w - 0.004), 0.0, zb), (sx * 0.145, 0.0, zb), (sx * 0.129, 0.0, zb - 0.018), (sx * 0.129, 0.0, za + 0.012), (sx * 0.145, 0.0, za)]
                if donus:
                    poly(g, [F_], (0, -1, 0), 0x2F2822, RUBBER)
                    strip(g, F_[1:] + F_[:1], E_[1:] + E_[:1], (0, -1, 0), 0x2F2822, RUBBER)
                    if sx < 0:
                        strip(g, F_[:2], E_[:2], (-1, 0, 0), 0x2F2822, RUBBER)
                else:
                    strip(g, [F_[0], F_[5]], [E_[0], E_[5]], (0, 0, -1), 0x2F2822, RUBBER)
                    strip(g, [F_[1], F_[2]], [E_[1], E_[2]], (0, 0, 1), 0x2F2822, RUBBER)
            # pim yatağı ve somunu
            lathe_sec(g, (0, py, hp), 'x', [(pr, w - 0.050), (pr, w + 0.0005), (pr - 0.003, w + 0.0025), (0.0150, w + 0.0025), (0.0138, w - 0.0025), (0.0112, w + 0.0035), (0.0, w + 0.0048)], 8,
                      col=0x5A554B, cls=STEEL)
            if donus:
                lathe_sec(g, (0, py, hp), 'x', [(0.0, -w - 0.002), (0.012, -w - 0.002), (pr, -w + 0.001), (pr, -w + 0.050)], 8, col=0x5A554B, cls=STEEL)
                # lastiğin çevresindeki çelik çerçeve (açık pahlı kenar)
                o1 = [(x * 1.13, z * 1.13) for (x, z) in PAD_O]
                strip(g, [(x, yo - 0.0055, z) for (x, z) in PAD_O] + [(PAD_O[0][0], yo - 0.0055, PAD_O[0][1])], [(x, yo + 0.0001, z) for (x, z) in o1] + [(o1[0][0], yo + 0.0001, o1[0][1])],
                      (0, -1, 0), 0x6A655A, STEEL)
                for sx in (-1, 1):
                    poly(g, [[(sx * xx, yo - 0.0004, zz) for (xx, zz) in ((0.1085, -0.030), (0.128, -0.036), (0.128, 0.030), (0.1085, 0.036))]], (0, -1, 0), 0x15130F, BLACK)


def final_drive(g, s):
    """Son dişli gövdesi: burnun alt levhasından çıkan iki parçalı döküm, palete bakan yüzünde cıvatalı bilezik."""
    c = (0, GEAR.sp[1], GEAR.sp[0])
    with g.at(Sc(s, 1, 1)):
        lathe_sec(g, c, 'x', [(0.150, 0.671), (0.243, 0.673), (0.247, 0.679), (0.243, 0.686), (0.228, 0.690), (0.226, 0.744), (0.235, 0.753), (0.243, 0.762), (0.243, 0.812), (0.232, 0.820),
                              (0.232, 0.838), (0.262, 0.842), (0.262, 0.862), (0.225, 0.864)], 36)
        with g.lvl(2):
            for k in range(14):
                a = math.radians(-75 + 150 * k / 13)
                cyl(g, (0.868, c[1] + 0.248 * math.sin(a), c[2] + 0.248 * math.cos(a)), 0.0095, 0.012, 'x', 0x8C8878, STEEL, n=6)


def wheel2(g, G, z, a0=0.0, shock=False):
    """Yol tekerleği (24 inç, çift): jantın kenarında çıplak metal dudak, şişkin halka, çukur göbekte sekiz somun, dört cıvatalı
    kapak ve kubbesi (resimlerden). İç teker, dingil, yol kolu ve amortisör _m113'ün ölçülerinde."""
    xc, y = G.xc, G.wy
    xo, xi = xc + 0.03, xc - 0.03
    c = (0, y, z)
    R = H.RW_R
    lathe_sec(g, c, 'x', [(0.258, xo + 0.002), (R - 0.010, xo), (R, xo + 0.011), (R, xo + 0.1035), (R - 0.009, xo + 0.1150), (0.2665, xo + 0.1165)], 36, col=H.WHEEL_TYRE, cls=RUBBER)
    lathe_sec(g, c, 'x', [(r, xo + t) for (r, t) in ((0.2675, 0.1140), (0.2640, 0.1190), (0.2560, 0.1190), (0.2515, 0.1120))], 36, col=0x857C6A, cls=STEEL)
    lathe_sec(g, c, 'x', [(r, xo + t) for (r, t) in ((0.2515, 0.1120), (0.2485, 0.1020), (0.2370, 0.0960), (0.2250, 0.0985), (0.2060, 0.1045), (0.1870, 0.1060), (0.1680, 0.1035),
                                                     (0.1500, 0.0950), (0.1350, 0.0845), (0.1290, 0.0795), (0.0735, 0.0795))], 32)
    hub2(g, c, xo + 0.0795, a0)
    with g.lvl(1):
        tyre = [(0.255, 0.0), (R - 0.010, 0.0), (R, 0.012), (R, 0.103), (R - 0.010, 0.115), (0.255, 0.115)]
        lathe(g, c, 'x', [(r, xi - t) for (r, t) in tyre], H.WHEEL_TYRE, RUBBER, n=24, closed=True)
        lathe_sec(g, c, 'x', [(0.05, xi - 0.085), (0.11, xi - 0.085), (0.19, xi - 0.092), (0.241, xi - 0.104), (0.255, xi - 0.113)], 20)
        lathe_sec(g, c, 'x', [(0.255, xi - 0.004), (0.20, xi - 0.020), (0.11, xi - 0.020)], 20, col=DARK_C)       # iç tekerin dışa bakan yüzü
        cyl(g, (xc, y, z), 0.11, 0.062, 'x', n=16, caps=False)
        xa = 0.925
        cyl(g, ((xi - 0.085 + xa) / 2, y, z), 0.055, (xi - 0.085) - xa + 0.01, 'x', STEEL_C, STEEL, n=12)
        # yol kolu, mili ve gövdedeki cıvatalı yatak
        P0, P1 = Vector((0.910, y, z)), Vector((0.910, y + 0.08, z + 0.22))
        LL = (P1 - P0).length
        box(g, tuple((P0 + P1) / 2), (0.030, 0.075, LL + 0.05), None, PAINT, M=Rx(-math.atan2(P1.y - P0.y, P1.z - P0.z)), bev=0.008)
        cyl(g, (0.910, y, z), 0.062, 0.034, 'x', n=14, bev=0.006)
        cyl(g, (0.893, P1.y, P1.z), 0.058, 0.064, 'x', n=14, bev=0.006)
        cyl(g, (0.868, P1.y, P1.z), 0.098, 0.016, 'x', n=20)
        with g.lvl(2):
            for k in range(6):
                a = math.radians(30 + 60 * k)
                rv(g, (0.876, P1.y + 0.082 * math.sin(a), P1.z + 0.082 * math.cos(a)), (1, 0, 0), 0.013, 0x6E6B5A)
        if shock:
            A, B = Vector((0.890, y + 0.035, z + 0.105)), Vector((0.890, 0.735, z + 0.30))
            cylp(g, A, A.lerp(B, 0.62), 0.030, n=12)
            cylp(g, A.lerp(B, 0.55), B, 0.019, BRIGHT_C, BRIGHT, n=10)
            cylp(g, A.lerp(B, 0.88), B, 0.026, n=12)
            for P_ in (A, B):
                cyl(g, tuple(P_), 0.024, 0.05, 'x', n=10)
                rv(g, (0.915, P_.y, P_.z), (1, 0, 0), 0.015, STEEL_C, STEEL)


def hub2(g, c, xh, a0, rn=0.0870, sn=0.0270):
    """Göbek: yüzü xh'de olan çanakta sekiz somun, dört cıvatalı kapak, ortada kubbe (yol tekerleği ve gergi aynı)."""
    with g.lvl(1):
        lathe_sec(g, c, 'x', [(r, xh + t) for (r, t) in ((0.0735, 0.0), (0.0735, 0.0205), (0.0700, 0.0250), (0.0500, 0.0250), (0.0470, 0.0220), (0.0460, 0.0300), (0.0400, 0.0390),
                                                         (0.0260, 0.0455), (0.0, 0.0480))], 20)
    with g.lvl(2):
        for k in range(8):
            a = a0 + math.pi * k / 4
            lathe_sec(g, (0, c[1] + rn * math.sin(a), c[2] + rn * math.cos(a)), 'x', [(sn * 0.60, xh), (sn * 0.577, xh + 0.0125), (sn * 0.42, xh + 0.0165), (0.0, xh + 0.0175)], 6, col=0x66634F)
        for k in range(4):
            a = a0 + math.pi / 2 * k + 0.2
            rv(g, (xh + 0.0250, c[1] + 0.0590 * math.sin(a), c[2] + 0.0590 * math.cos(a)), (1, 0, 0), 0.0092, 0x66634F)


def idler2(g, G, n=6):
    """Gergi tekerleği: iki teker; her birinde dudaklı jant ve kenara doğru incelen altı kollu yıldız levha (arkadaki yarım adım
    dönük), göbek yol tekerleğiyle aynı. İç yanda mil, kol ve palet gerdiricisi (_m113'ün yerleri)."""
    z, y = G.id
    xc, R = G.xc, H.ID_R - 0.0005
    c = (0, y, z)
    ri, rs = R - 0.0300, R - 0.0315
    pt_ = lambda r, a: (z + r * math.cos(a), y + r * math.sin(a))
    for (x0, sg, a0) in ((xc + 0.035, 1, 0.0), (xc - 0.035, -1, math.pi / n)):
        prof = [(R, 0.0), (R, 0.0965), (R - 0.004, 0.1010), (R - 0.0105, 0.1010), (R - 0.0155, 0.0925), (R - 0.0235, 0.0895), (R - 0.0275, 0.0925), (ri, 0.0870), (ri, 0.0080), (R - 0.026, 0.0)]
        if sg < 0:
            prof = [(R, 0.0), (R, 0.1000), (R - 0.027, 0.1000), (ri, 0.0880), (ri, 0.0080), (R - 0.026, 0.0)]
        lathe(g, c, 'x', [(r, x0 + sg * t) for (r, t) in prof], n=36 if sg > 0 else 28, closed=True)
        xf = x0 + 0.082 if sg > 0 else x0 - 0.050      # yıldız levhanın dışa bakan yüzü
        wins = []
        for k in range(n):
            m = a0 + 2 * math.pi * (k + 0.5) / n
            h1 = math.pi / n - 0.0075 / rs
            P = [(rs, m - h1 + 2 * h1 * i / 6) for i in range(7)] + [(0.1165 + (rs - 0.1165) * abs(1 - 2 * i / 10) ** 3.2, m + h1 * (1 - 2 * i / 10)) for i in range(1, 10)]
            wins.append([pt_(r, a) for (r, a) in P])
        X3 = lambda x, lp: [(x, v, u) for (u, v) in lp]
        rim = [pt_(rs + 0.0012, 2 * math.pi * i / 36) for i in range(36)]
        gob = [[pt_(0.1105, 2 * math.pi * i / 20) for i in range(20)]] if sg > 0 else []
        with g.lvl(0 if sg > 0 else 1):
            poly(g, [X3(xf, rim)] + [X3(xf, q) for q in wins] + [X3(xf, q) for q in gob], (1, 0, 0))
            for q in wins:
                cz, cy = sum(p[0] for p in q) / len(q), sum(p[1] for p in q) / len(q)
                strip(g, X3(xf, q) + X3(xf, q)[:1], X3(xf - 0.014, q) + X3(xf - 0.014, q)[:1], lambda m_, cy=cy, cz=cz: Vector((0, cy - m_.y, cz - m_.z)))
        with g.lvl(1):
            poly(g, [X3(xf - 0.014, rim)] + [X3(xf - 0.014, q) for q in wins], (-1, 0, 0))
        if sg > 0:
            lathe_sec(g, c, 'x', [(0.1105, xf), (0.1095, xf - 0.0040), (0.0735, xf - 0.0040)], 20, col=0x3A3D2E)
            hub2(g, c, xf - 0.0040, math.pi / 8 * 0, rn=0.0915, sn=0.0265)
    with g.lvl(1):
        cyl(g, (xc, y, z), 0.08, 0.11, 'x', n=14, caps=False)
        cyl(g, ((xc - 0.085 + 0.862) / 2, y, z), 0.055, (xc - 0.085) - 0.862, 'x', STEEL_C, STEEL, n=12)
        cylp(g, (0.888, y, z), (0.888, y + 0.08, z + 0.32), 0.045, n=10)
        cylp(g, (0.888, y + 0.04, z + 0.15), (0.888, y + 0.11, z + 0.45), 0.036, n=12)
        cylp(g, (0.888, y + 0.10, z + 0.41), (0.888, y + 0.14, z + 0.60), 0.024, BRIGHT_C, BRIGHT, n=10)
        cyl(g, (0.880, y + 0.145, z + 0.62), 0.05, 0.040, 'x', n=14)
        cyl(g, (0.874, y, z), 0.09, 0.024, 'x', n=16)
        rv(g, (0.900, y + 0.145, z + 0.62), (1, 0, 0), 0.022, STEEL_C, STEEL)


def sprocket2(g, G, n=10):
    """Tahrik dişlisi: palet pencerelerine giren iki dişli çember (dişlerin arası yuvarlak oyuk, kenarları parlamış), ortada beş
    oval pencereli gömme disk, göbek; dişlerin ortası pabuçların ortasına denk gelir."""
    z, y = G.sp
    xc = G.xc
    da = 2 * math.pi / n
    sh = min(G.shoes, key=lambda q: abs(math.atan2(q[0][1] - y, q[0][0] - z) + 0.35) if q[0][0] > z else 9)
    a0 = math.atan2(sh[0][1] - y, sh[0][0] - z)
    rt, rg = 0.2850, 0.2100
    ht = 0.0170 / rt
    hg = da / 2 - ht
    P = []
    for k in range(n):
        a = a0 + da * k
        P += [(rt - 0.0015, a - ht), (rt, a), (rt - 0.0015, a + ht)]
        P += [(rt - (rt - rg) * math.sin(math.pi * i / 8), a + da / 2 - hg * math.cos(math.pi * i / 8)) for i in range(1, 8)]
    pt_ = lambda r, a: (z + r * math.cos(a), y + r * math.sin(a))
    dis = [pt_(r, a) for (r, a) in P]
    ic = [pt_(0.1660, 2 * math.pi * i / 32) for i in range(32)]
    X3 = lambda x, lp: [(x, v, u) for (u, v) in lp]
    ring_ = lambda lp: lp + lp[:1]
    for sg in (1, -1):
        xa, xb = xc + sg * 0.110 - 0.010, xc + sg * 0.110 + 0.010
        with g.lvl(0 if sg > 0 else 1):
            poly(g, [X3(xb, dis), X3(xb, ic)], (1, 0, 0))
            bm = bmesh.new()
            A, B = [bm.verts.new(q) for q in X3(xa, dis)], [bm.verts.new(q) for q in X3(xb, dis)]
            m = len(A)
            for i in range(m):
                bm.faces.new((A[i], A[(i + 1) % m], B[(i + 1) % m], B[i]))
            for f in bm.faces:
                f.normal_update()
                i = f.verts[0]
                u = dis[(list(A).index(i)) if i in A else list(B).index(i)]
                v = dis[(dis.index(u) + 1) % m]
                e = Vector((0, -(v[0] - u[0]), v[1] - u[1]))     # saat yönünün tersine gezen çokgenin dışı
                if f.normal.dot(e) < 0:
                    f.normal_flip()
            g.put(bm, 0x77736A, STEEL)
            strip(g, ring_(X3(xb, ic)), ring_(X3(xb - 0.016, ic)), lambda m_: Vector((0, y - m_.y, z - m_.z)))
        with g.lvl(1):
            poly(g, [X3(xa, dis), X3(xa, ic)], (-1, 0, 0))
    # gömme disk: beş oval pencere
    xw = xc + 0.104
    wins = []
    for k in range(5):
        m = -math.pi / 2 + math.pi / 5 + 2 * math.pi * k / 5
        q = []
        for i in range(14):
            b = 2 * math.pi * i / 14
            r_, t_ = 0.1220 + 0.0350 * math.cos(b), 0.0580 * math.sin(b)
            q.append((z + r_ * math.cos(m) - t_ * math.sin(m), y + r_ * math.sin(m) + t_ * math.cos(m)))
        wins.append(q)
    poly(g, [X3(xw, [pt_(0.1672, 2 * math.pi * i / 32) for i in range(32)])] + [X3(xw, q) for q in wins], (1, 0, 0))
    with g.lvl(1):
        for q in wins:
            cz, cy = sum(p[0] for p in q) / 14, sum(p[1] for p in q) / 14
            strip(g, ring_(X3(xw, q)), ring_(X3(xw - 0.018, q)), lambda m_, cy=cy, cz=cz: Vector((0, cy - m_.y, cz - m_.z)))
        lathe_sec(g, (0, y, z), 'x', [(0.165, xc - 0.10), (0.165, xc + 0.02)], 20, col=DARK_C)
        lathe_sec(g, (0, y, z), 'x', [(0.165, xc + 0.02), (0.0, xc + 0.02)], 20, col=0x23241D)
        lathe_sec(g, (0, y, z), 'x', [(0.080, xw), (0.078, xw + 0.014), (0.072, xw + 0.018), (0.040, xw + 0.020), (0.036, xw + 0.032), (0.0, xw + 0.035)], 18)
        lathe_sec(g, (0, y, z), 'x', [(0.15, 0.862), (0.172, 0.885), (0.172, xc - 0.125), (0.14, xc - 0.10)], 20)
    with g.lvl(2):
        for k in range(n):
            a = a0 + da * k
            rv(g, (xc + 0.120, y + 0.187 * math.sin(a), z + 0.187 * math.cos(a)), (1, 0, 0), 0.0125, 0x77735E)
        for k in range(8):
            a = math.pi * k / 4 + 0.2
            rv(g, (xw + 0.0190, y + 0.056 * math.sin(a), z + 0.056 * math.cos(a)), (1, 0, 0), 0.0100, 0x77735E)


def running(g):
    """Yürüyüş takımı: M113 ailesinin ölçüleri, biçimleri kullanıcının resimlerinden."""
    for s in (1, -1):
        with g.at(Sc(s, 1, 1)):
            track2(g, GEAR)
            for i, z in enumerate(GEAR.wheels):
                wheel2(g, GEAR, z, a0=(0.11, 0.52, 0.02, 0.36, 0.66)[i], shock=i in (0, 3, 4))
            sprocket2(g, GEAR)
            idler2(g, GEAR)
        final_drive(g, s)


# ================================================================ güverte
def rail_face(g, M, outline, holes, d=0.045):
    """Güverte yakasının bir yüzü: delikli levha, deliklerin içi koyu."""
    with g.at(M):
        poly(g, [[(p[0], p[1], 0.0) for p in outline]] + [[(p[0], p[1], 0.0) for p in h] for h in holes], (0, 0, 1))
    for h in holes:
        pocket(g, M, h, d, DARK_C, PAINT, DARK_C, PAINT)


def deck(g, ring):
    """Düz güverte: üst levha (kaidenin altı delik), çevresinde delikli yaka, altında gölgeli boşluk, yan duvarın üst sekisi."""
    poly(g, [[(XDK, YD, ZD0), (XDK, YD, ZD1), (-XDK, YD, ZD1), (-XDK, YD, ZD0)], [(x, YD, z) for (x, z) in ring]], (0, 1, 0))
    y0, y1 = 1.264, YD
    for s in (1, -1):
        M = basis((s * XDK, 0, 0), (s, 0, 0), (0, 1, 0))
        u = lambda z: -s * z
        R_ = lambda a, b, c, d: rc(min(u(a), u(b)), c, max(u(a), u(b)), d)
        sl2 = [R_(a, b, 1.268, 1.313) for a, b in ((0.612, 0.719), (0.733, 0.840))]
        sl3 = [R_(a, b, 1.268, 1.313) for a, b in ((1.052, 1.158), (1.182, 1.288), (1.313, 1.419))]
        hs = [circle(u(z), 1.307, 0.0260, 14) for z in (-1.781, -1.672, -1.567, -1.461)] + sl2 + sl3
        if s > 0:
            hs.append(rrect(u(-0.894), 1.276, u(-1.002), 1.335, 0.018, 3))
        rail_face(g, M, rc(min(u(ZD0), u(ZD1)), y0, max(u(ZD0), u(ZD1)), y1), hs)
        poly(g, [[(s * XDK, y0, ZD0), (s * XDK, y0, ZD1), (s * 1.145, y0, ZD1), (s * 1.145, y0, ZD0)]], (0, -1, 0))
        # boşluğun dibi: yan duvarın üst sekisi ve iç duvar
        poly(g, [[(s * XS, YL, ZR), (s * XS, YL, ZC), (s * 1.145, YL, ZC), (s * 1.145, YL, ZR)]], (0, 1, 0))
        poly(g, [[(s * 1.145, YL, ZR), (s * 1.145, YL, ZC), (s * 1.145, y0, ZC), (s * 1.145, y0, ZR)]], (s, 0, 0), 0x2B2D26)
        with g.lvl(1):
            # üst kenar latası; yuvalı iki kabarık pano, aralarında koyu çukur parçalar; yuvarlak düğme
            slab(g, M, rc(min(u(ZD0), u(ZD1)), 1.344, max(u(ZD0), u(ZD1)), 1.353), 0.007)
            slab(g, M, R_(0.562, 0.865, 1.261, 1.339), 0.0055, sl2)
            slab(g, M, R_(1.025, 1.470, 1.261, 1.339), 0.0055, sl3)
            slab(g, M, R_(ZD0 + 0.004, -0.139, 1.258, 1.263), 0.005)
            slab(g, M, R_(-0.146, -0.139, 1.258, 1.341), 0.005)
            slab(g, M, R_(-0.139, 0.562, 1.264, 1.343), 0.0012, col=0x3A3024)
            slab(g, M, R_(0.865, 1.025, 1.264, 1.343), 0.0012, col=0x3A3024)
            with g.at(M):
                lathe_sec(g, (u(0.940), 1.300, 0), 'z', [(0.0345, 0.001), (0.0345, 0.012), (0.031, 0.016), (0.0, 0.018)], 18)
                cyl(g, (u(0.940), 1.300, 0.019), 0.0070, 0.008, 'z', STEEL_C, STEEL, n=8)
                if s > 0:
                    # kırmızı çekme kolu: yuvarlak köşeli pencerenin içinde
                    cyl(g, (u(-0.947), 1.303, -0.016), 0.0085, 0.066, 'x', RED_C, PAINT, n=8)
                    cyl(g, (u(-0.947), 1.303, -0.016), 0.0125, 0.020, 'x', RED_C, PAINT, n=10)
                    boxr(Drop(g, (0, -1, 0)), u(-0.947) - 0.040, u(-0.947) + 0.040, 1.277, 1.283, -0.030, 0.002, 0x8C8674, STEEL)
        with g.lvl(2):
            V = lambda z, y, h=0.0: tuple(M @ Vector((u(z), y, h)))
            for z in (0.495, 0.445, 0.292, 0.240, 0.161, 0.109, -0.048, -0.099):
                rv(g, V(z, 1.305, 0.0012), (s, 0, 0), 0.0085, 0x8C8674, STEEL)
            for z in (1.449, 0.997, 0.593, 0.540, -1.383):
                rv(g, V(z, 1.300 if z > -1 else 1.306, 0.0055 if z in (1.449, 0.593) else 0.0), (s, 0, 0), 0.0105)
            for z in (-0.172, -0.615, -1.318, -1.876):
                for y in (1.297, 1.314):
                    rv(g, V(z, y), (s, 0, 0), 0.0078)
            with g.at(M):
                for z in (0.401, 0.354, 0.047, 0.004):
                    box(Drop(g, (0, 0, -1)), (u(z), 1.273, 0.005), (0.038, 0.011, 0.009), 0x8C8674, STEEL)
    # arka yaka: beşer delik, ortada tel örgü
    M = basis((0, 0, ZD0), (0, 0, -1), (0, 1, 0))
    hs = [circle(sg * x, 1.3045, 0.0255, 14) for sg in (1, -1) for x in (1.097, 1.0215, 0.946, 0.8705, 0.794)]
    mesh = rc(-0.636, 1.276, 0.636, 1.336)
    rail_face(g, M, rc(-XDK, y0, XDK, y1), hs)
    frame_strips(g, M, -0.636, 1.276, 0.636, 1.336, 0.007, 0.005, lvl=1)
    with g.at(M):
        # ince örgü: kafes desenli sac; önünde seyrek çapraz çubuklar
        slab(g, ID, mesh, 0.0015, col=0x4B4233, cls=STEEL, pat=P_KNURL)
        zk = [(-0.63 + 0.0525 * k, 1.279 if k % 2 else 1.333) for k in range(25)]
        for a, b in zip(zk, zk[1:]):
            cylp(g, (a[0], a[1], 0.004), (b[0], b[1], 0.004), 0.0028, 0x7D765F, STEEL, n=4, lvl=2)
        with g.lvl(1):
            slab(g, M=ID, outline=rc(-XDK, 1.337, XDK, 1.349), t=0.008)
            for x in (-0.659, 0.659):
                slab(g, ID, rc(x - 0.022, 1.270, x + 0.022, 1.334), 0.006)
            for x in (-1.191, 1.191):
                rv(g, (x, 1.3045, 0.0), (0, 0, 1), 0.010, lvl=2)
    poly(g, [[(XDK, y0, ZD0), (-XDK, y0, ZD0), (-XDK, y0, ZR + 0.03), (XDK, y0, ZR + 0.03)]], (0, -1, 0), lvl=1)
    poly(g, [[(1.10, YL, ZD0 + 0.03), (-1.10, YL, ZD0 + 0.03), (-1.10, y0, ZD0 + 0.03), (1.10, y0, ZD0 + 0.03)]], (0, 0, -1), 0x2B2D26)
    poly(g, [[(XS, YL, ZR), (-XS, YL, ZR), (-XS, YL, ZD0 + 0.03), (XS, YL, ZD0 + 0.03)]], (0, 1, 0))
    with g.lvl(1):
        box(Drop(g, (0, -1, 0)), (0.945, 1.240, ZD0 - 0.012), (0.44, 0.040, 0.05))
        box(Drop(g, (0, -1, 0)), (-0.945, 1.240, ZD0 - 0.012), (0.44, 0.040, 0.05))
    # güvertenin üstü: kaidenin arkasında kapak (iki anahtar yuvalı kol), çapraz lama, önde küçük kapaklar
    T = frame_of(Vector((1, 0, 0)), Vector((0, 0, -1)), Vector((0, 1, 0)), (0, YD, 0))   # yerel y = −z
    slab(g, T, rc(-0.68, 0.72, 0.68, 1.335), 0.006)
    with g.lvl(1):
        slab(g, T, rc(-0.68, 1.262, 0.68, 1.282), 0.012, t0=0.006)
        for x in (-0.33, 0.33):
            with g.at(T):
                cyl(g, (x, 0.985, 0.010), 0.034, 0.010, 'z', n=16)
                cyl(g, (x, 0.985, 0.016), 0.016, 0.006, 'z', BRIGHT_C, BRIGHT, n=10)
                box(g, (x, 1.065, 0.010), (0.012, 0.13, 0.010), BRIGHT_C, BRIGHT)
        # öndeki panolar (kaide ile alev kalkanı arası)
        slab(g, T, rc(-0.46, -1.40, -0.02, -0.80), 0.005)
        slab(g, T, rc(0.02, -1.40, 0.46, -0.80), 0.005)
        slab(g, T, rc(-1.17, 1.60, -0.72, 1.625), 0.006)
        slab(g, T, rc(0.72, 1.60, 1.17, 1.625), 0.006)
    with g.lvl(2):
        for x in (-0.64, -0.32, 0.0, 0.32, 0.64):
            rv(g, (x, YD + 0.006, -0.745), (0, 1, 0), 0.011)
            rv(g, (x, YD + 0.006, -1.31), (0, 1, 0), 0.011)
        for s in (1, -1):
            for zz in (-1.80, -1.20, -0.60, 0.0, 0.60, 1.20):
                rv(g, (s * 1.155, YD, zz), (0, 1, 0), 0.012)
            for zz in (0.86, 1.10, 1.34):
                rv(g, (s * 0.43, YD + 0.005, zz), (0, 1, 0), 0.010)
                rv(g, (s * 0.05, YD + 0.005, zz), (0, 1, 0), 0.010)


# ================================================================ kabin ve motor bölmesi
def cab_side(g, s):
    """Kabinin yan levhası: kapı, ayak basamakları, mandallar, kanca sütunu. Sağ ve sol farklı (resim 1 ve 3)."""
    M = basis((s * XC, 0, 0), (s, 0, 0), (0, 1, 0))
    u = lambda z: -s * z
    R_ = lambda a, b, c, d: rc(min(u(a), u(b)), c, max(u(a), u(b)), d)
    steps = [R_(2.771, 2.969, 1.021, 1.208), R_(2.093, 2.291, 1.021, 1.208)] if s < 0 else [R_(2.633, 2.826, 1.009, 1.181)]
    steps = [rrect(h[0][0], h[0][1], h[2][0], h[2][1], 0.018, 2) for h in steps]
    box4 = lambda h: (min(p[0] for p in h), min(p[1] for p in h), max(p[0] for p in h), max(p[1] for p in h))
    tog = [(1.625, 1.852), (2.245, 1.852)] if s < 0 else [(1.583, 1.850), (2.210, 1.850)]
    ph = 0.041 if s < 0 else 0.0475
    tp = [R_(z - ph, z + ph, y - 0.097, y + 0.107) for (z, y) in tog]
    vent = R_(1.690, 1.846, 1.846, 1.914) if s < 0 else R_(1.777, 1.910, 1.576, 1.646)
    lz0, lz1, ly0, ly1 = (2.573, 2.805, 1.775, 1.922) if s < 0 else (2.541, 2.765, 1.766, 1.903)
    latch = R_(lz0, lz1, ly0, ly1)
    dz0, dz1, dy0, dy1 = (2.512, 3.350, 1.376, 1.948) if s < 0 else (2.480, 3.350, 1.373, 1.948)
    X = s * XC
    out = [(X, SPON, ZC), (X, YT, ZC), (X, YT, 3.415), (X, SF0[1], SF0[0]), (X, SPON, SF1[0])]
    poly(g, [out] + [loop3(M, h) for h in steps + tp + [vent, latch]], (s, 0, 0))
    for h in steps:
        pocket(g, M, h, 0.11, bcol=0x1E201B)
        # ayak çubuğu (üstü aşınmış yassı profil)
        boxr(g, min(X - s * 0.010, X - s * 0.060), max(X - s * 0.010, X - s * 0.060), *((1.077, 1.093) if s < 0 else (1.060, 1.076)), *sorted((-s * box4(h)[0], -s * box4(h)[2])), 0x6A6B5C, STEEL, lvl=1)
    for h in tp:
        pocket(g, M, h, 0.032, bcol=0x33352B)
    pocket(g, M, vent, 0.05, bcol=0x1A1B18)
    # kapı: 5 mm kalın pano, mandalının oyuğu, çevresi
    door = R_(dz0, dz1, dy0, dy1)
    slab(g, M, door, 0.006, [latch])
    pocket(g, M, latch, 0.034, bcol=0x3A3C31, top=0.006)
    with g.lvl(1):
        for z, y in tog:
            toggle(g, M @ Tr(u(z), y, 0))
            frame_strips(g, M, u(z) - ph, y - 0.097, u(z) + ph, y + 0.107, 0.006, 0.006)
        frame_strips(g, M, *(latch[0] + latch[2]), 0.011, 0.012)
        uc = u((lz0 + lz1) / 2)
        yc = (ly0 + ly1) / 2
        with g.at(M):
            # kapı mandalı: gövde, kol, tırnak
            e = -s      # kolun ucu one bakar
            slab(g, ID, [(uc - e * 0.072, yc - 0.022), (uc + e * 0.010, yc - 0.040), (uc + e * 0.066, yc - 0.016), (uc + e * 0.066, yc + 0.016),
                         (uc + e * 0.010, yc + 0.040), (uc - e * 0.072, yc + 0.022)], -0.022, t0=-0.034)
            box(Drop(g, (0, 0, -1)), (uc + e * 0.004, yc, -0.016), (0.150, 0.022, 0.014), 0x77796C, STEEL, bev=0.003)
            box(Drop(g, (0, 0, -1)), (uc - e * 0.070, yc, -0.013), (0.032, 0.052, 0.022), 0x77796C, STEEL, bev=0.004)
            for sy in (-1, 1):
                cyl(g, (uc - e * 0.070, yc + sy * 0.034, -0.014), 0.010, 0.018, 'y', STEEL_C, STEEL, n=8)
                box(Drop(g, (0, 0, -1)), (uc + e * 0.012, yc + sy * 0.047, -0.029), (0.155, 0.014, 0.012))
            with g.lvl(2):
                for k in (-0.070, -0.022, 0.028, 0.072):
                    for sy in (-1, 1):
                        rv(g, (uc + k, yc + sy * 0.047, -0.023), (0, 0, 1), 0.0058)
                rv(g, (uc + e * 0.030, yc + 0.024, -0.022), (0, 0, 1), 0.0075)
                rv(g, (uc + e * 0.030, yc - 0.024, -0.022), (0, 0, 1), 0.0075)
        for h in steps:
            b4 = box4(h)
            slab(g, M, rrect(b4[0] - 0.010, b4[1] - 0.010, b4[2] + 0.010, b4[3] + 0.010, 0.026, 2), 0.005, [h])
        if s > 0:
            frame_strips(g, M, *(vent[0] + vent[2]), 0.016, 0.010)
        if s < 0:
            # havalandirma agzi: one dogru pahli, kalin kenarli cerceve
            hood = [(1.672, 1.815), (1.776, 1.815), (1.862, 1.836), (1.862, 1.925), (1.776, 1.948), (1.672, 1.948)]
            slab(g, M, [(u(z), y) for (z, y) in hood], 0.014, [vent])
            hin = [(1.680, 1.834), (1.852, 1.842), (1.852, 1.919), (1.680, 1.928)]
            slab(g, M, [(u(z), y) for (z, y) in hin], 0.024, [vent], t0=0.014)
            with g.lvl(2):
                for (z, y) in ((1.700, 1.825), (1.760, 1.823), (1.700, 1.939), (1.760, 1.940)):
                    rv(g, (X + s * 0.014, y, z), (s, 0, 0), 0.0085)
                with g.at(M):
                    torus(g, (u(2.484), 1.908, 0.0), 'z', 0.022, 0.005, n=14, m=5)
                    cyl(Drop(g, (0, 0, -1)), (u(2.484), 1.908, 0.001), 0.019, 0.003, 'z', 0x2A2420, STEEL, n=12)
                    box(Drop(g, (0, 0, -1)), (u(2.366), 1.884, 0.007), (0.014, 0.034, 0.014), None, PAINT, bev=0.003)
            # kaynak dikişi (motor bölmesi ile kabin arası) ve kapının altındaki dikiş
            weld(g, [(X, YT - 0.01, 2.288), (X, SPON + 0.12, 2.288)], 0.004)
        else:
            weld(g, [(X, YT - 0.01, 2.312), (X, 1.40, 2.312)], 0.0035)
            # pencere oyuğunun orta dikmesi
            slab(g, M, R_(1.838, 1.848, 1.576, 1.646), 0.008, t0=-0.05)
            # yuvarlak yivli kapak
            with g.at(M):
                cyl(g, (u(2.342), 1.783, 0.006), 0.061, 0.012, 'z', n=18)
                cyl(g, (u(2.342), 1.783, 0.014), 0.042, 0.010, 'z', 0x45473A, PAINT, n=14)
                box(g, (u(2.342), 1.783, 0.020), (0.062, 0.009, 0.006), STEEL_C, STEEL)
                torus(g, (u(2.454), 1.904, 0.004), 'z', 0.0135, 0.0045, 0x7C7C6A, STEEL, n=12, m=5)
    hs = (1.648, 1.474, 1.241, 1.118) if s < 0 else (1.913, 1.806, 1.642, 1.460, 1.287, 1.110)
    for y in hs:
        cleat(g, (X, y, 1.686 if s < 0 else 1.632 + 0.010 * (y - 1.11)), (s, 0, 0))
    with g.lvl(2):
        if s > 0:
            for zz in (1.963, 2.070):
                for y in (1.915, 1.808, 1.706):
                    rv(g, (X, y, zz), (s, 0, 0), 0.0135)
            rv(g, (X, 1.936, 2.285), (s, 0, 0), 0.014)
            rv(g, (X, 1.668, 2.274), (s, 0, 0), 0.016)
        else:
            rv(g, (X, 1.898, 2.366), (s, 0, 0), 0.014)
            rv(g, (X, 1.776, 1.686), (s, 0, 0), 0.014)
            rv(g, (X, 1.30, 2.37), (s, 0, 0), 0.012)
    with g.lvl(1):
        # ön levha dikişi (kapının önü) ve kapının çevre fitili: kenarı parlak aşınmış çizgi
        zs = lambda y: 3.385 - (YT - y) * 0.057
        weld(g, [(X, YT - 0.004, zs(YT)), (X, SPON + 0.02, zs(SPON))], 0.0042)
        for (a, b) in (((dz0, dy0), (dz1, dy0)), ((dz0, dy0), (dz0, YT - 0.004))):
            weld(g, [(X + s * 0.003, a[1], a[0]), (X + s * 0.003, b[1], b[0])], 0.0042)


def cushion(g, x0, x1, y0, y1, z0, z1, M=None):
    boxr(g, x0, x1, y0, y1, z0, z1, VINYL_C, LEATHER, bev=0.035, seg=2)


def cab_inside(g):
    """Kabinin içi: taban, yan ve arka duvarlar, minderler, gösterge tablosu, direksiyon kolu, telsiz kutusu."""
    xi, yf = XC - 0.042, 0.98
    for s in (1, -1):
        poly(g, [[(s * xi, 1.33, ZP), (s * xi, 1.33, 3.05), (s * xi, yf, 3.05), (s * xi, yf, 3.44), (s * xi, 1.72, 3.44), (s * xi, YT, 3.30), (s * xi, YT, ZP)]],
             (-s, 0, 0), OLIVE_IN)
        # minder sandığı ile yan duvar arası (ayak basamağının oyuğu burada)
        poly(g, [[(s * 1.20, 1.334, ZP), (s * xi, 1.334, ZP), (s * xi, 1.334, 3.05), (s * 1.20, 1.334, 3.05)]], (0, 1, 0), 0x4A4C3E)
        poly(g, [[(s * 1.20, yf, 3.05), (s * xi, yf, 3.05), (s * xi, 1.334, 3.05), (s * 1.20, 1.334, 3.05)]], (0, 0, 1), 0x4A4C3E)
        poly(g, [[(s * xi, YT, ZP), (s * XC, YT, ZP), (s * XC, YT, ZI + 0.02), (s * xi, YT, ZI + 0.02)]], (0, 1, 0))
        with g.lvl(1):
            # kapının iç yüzü: pano, sarı kayış parçası, kol
            Mi = basis((s * xi, 0, 0), (-s, 0, 0), (0, 1, 0))
            v = lambda z: s * z
            slab(g, Mi, rc(min(v(2.62), v(3.25)), 1.40, max(v(2.62), v(3.25)), 1.93), 0.012, col=OLIVE_IN)
            slab(g, Mi, rc(min(v(2.76), v(2.84)), 1.58, max(v(2.76), v(2.84)), 1.84), 0.018, col=YELLOW_C, cls=CANVAS, t0=0.012)
            with g.at(Mi):
                box(g, (v(3.00), 1.80, 0.028), (0.16, 0.022, 0.018), STEEL_C, STEEL)
                cyl(g, (v(2.94), 1.80, 0.020), 0.020, 0.022, 'z', STEEL_C, STEEL, n=10)
                box(g, (v(3.12), 1.66, 0.022), (0.10, 0.16, 0.022), DARK_C, PAINT)
    # bölme (arka duvar), taban, ön ayak boşluğu
    poly(g, [[(xi, 1.325, ZP), (-xi, 1.325, ZP), (-xi, YT, ZP), (xi, YT, ZP)]], (0, 0, 1), OLIVE_IN)
    poly(g, [[(xi, yf, 3.04), (-xi, yf, 3.04), (-xi, yf, 3.44), (xi, yf, 3.44)]], (0, 1, 0), 0x3B3D35, pat=P_TREAD)
    poly(g, [[(xi, yf, 3.44), (-xi, yf, 3.44), (-xi, 1.72, 3.44), (xi, 1.72, 3.44)]], (0, 0, -1), 0x3A3C31)
    # gösterge tablosu: üst kenardan aşağı, hafif yatık; altı geriye
    dz = (3.30, 1.975), (3.285, 1.70), (3.36, 1.66), (3.44, 1.66)
    for a, b in zip(dz, dz[1:]):
        o = (0, -0.1, -1) if a[1] - b[1] > 0.2 else (0, -1, -0.3)
        poly(g, [[(xi, a[1], a[0]), (-xi, a[1], a[0]), (-xi, b[1], b[0]), (xi, b[1], b[0])]], o, 0x4A4C3E)
    # minderler: sağda tek, ortada çift, solda sürücü
    for (x0, x1) in ((-1.245, -0.700), (-0.685, 0.765), (0.860, 1.265)):
        cushion(g, x0, x1, 1.335, 1.455, 2.620, 3.080)
        cushion(g, x0, x1, 1.545, 1.880, 2.478, 2.590)
    # minder altı sandıklar
    boxr(Drop(g, (0, -1, 0), (0, 0, -1), (-1, 0, 0)), -1.205, 0.79, yf, 1.335, ZP, 3.05, 0x4A4C3E)
    boxr(Drop(g, (0, -1, 0), (0, 0, -1), (1, 0, 0)), 0.85, 1.205, yf, 1.335, ZP, 3.05, 0x4A4C3E)
    with g.lvl(1):
        for x in (0.800, 0.842):
            boxr(g, x - 0.008, x + 0.008, 1.33, 1.93, ZP + 0.001, ZP + 0.05, OLIVE_IN)
        # sürücü tablosu: dört yuvarlak gösterge, anahtarlar
        Md = basis((0.96, 1.83, 3.2885), (0, 0.055, -1), (0, 1, 0.055))
        with g.at(Md):
            # yerel x dünyanın −x'i
            box(g, (-0.02, 0.0, 0.008), (0.44, 0.22, 0.022), 0x2C2E28, PAINT)
    for (x, y, r, a) in ((1.13, 1.87, 0.036, 0.6), (1.13, 1.78, 0.036, 2.2), (1.045, 1.83, 0.040, 1.2), (0.965, 1.87, 0.028, 2.9), (0.965, 1.79, 0.028, 0.9)):
        gauge(g, (x, y, 3.270 - (1.965 - y) * 0.056), (0, 0.055, -1), (0, 1, 0.055), r, needle=a, lvl=1, col=DARK_C, cls=BLACK)
    with g.lvl(2):
        for k in range(8):
            cylp(g, (0.91 - 0.032 * (k % 4), 1.86 - 0.06 * (k // 4), 3.268), (0.91 - 0.032 * (k % 4), 1.852 - 0.06 * (k // 4), 3.246), 0.005, BRIGHT_C, BRIGHT, n=6)
    with g.lvl(1):
        # orta ve sağ: telsiz kutusu, küçük pano
        boxr(Drop(g, (0, 0, 1)), -0.42, 0.56, 1.715, 1.905, 3.235, 3.292, 0x2E302A, bev=0.008)
        for x in (-0.28, -0.17):
            boxr(Drop(g, (0, 0, 1)), x - 0.045, x + 0.045, 1.77, 1.86, 3.224, 3.236, DARK_C)
        for x in (0.34, 0.44):
            cyl(g, (x, 1.83, 3.226), 0.024, 0.022, 'z', DARK_C, BLACK, n=12)
        cyl(g, (0.20, 1.80, 3.222), 0.036, 0.030, 'z', DARK_C, BLACK, n=14)
        boxr(Drop(g, (0, 0, 1)), -0.96, -0.82, 1.76, 1.90, 3.245, 3.292, 0x3A3C33)
        # direksiyon: eğik mil, çatal boyunduruk, iki tutamak
        cylp(g, (1.07, 1.30, 3.36), (1.07, 1.58, 3.165), 0.018, STEEL_C, STEEL, n=10)
        tube(g, rounded([(0.905, 1.69, 3.105), (0.925, 1.615, 3.15), (1.07, 1.590, 3.16), (1.215, 1.615, 3.15), (1.235, 1.69, 3.105)], 0.03), 0.011, STEEL_C, STEEL, n=8)
        for x in (0.905, 1.235):
            cylp(g, (x, 1.66, 3.123), (x, 1.765, 3.062), 0.016, BLACK_C, BLACK, n=10)
        # pedallar ve vites kutusu kolu
        for x in (0.98, 1.16):
            box(g, (x, 1.10, 3.36), (0.09, 0.14, 0.014), STEEL_C, STEEL, M=Rx(0.7))
        lever(g, (0.80, 1.34, 3.10), (0.80, 1.62, 3.14), 0.009, knob=0.022)


def grating(g, x0, x1, z0, z1, y):
    """Motor bölmesinin ızgarası: kare göz, yassı lamalar; dipte koyu radyatör."""
    nx, nz = 13, 14
    poly(g, [[(x0, y - 0.075, z0), (x1, y - 0.075, z0), (x1, y - 0.075, z1), (x0, y - 0.075, z1)]], (0, 1, 0), 0x2A241D, STEEL)
    pocket(g, frame_of(Vector((1, 0, 0)), Vector((0, 0, -1)), Vector((0, 1, 0)), (0, y, 0)), rc(x0, -z1, x1, -z0), 0.075, 0x2B2D27, back=False)
    D = Drop(g, (0, -1, 0), (0, 0, 1), (0, 0, -1))
    with g.lvl(1):
        for k in range(nz):
            z = z0 + (z1 - z0) * (k + 0.5) / nz
            box(D, ((x0 + x1) / 2, y - 0.018, z), (x1 - x0, 0.020, 0.010), 0x3E3C35, STEEL)
        D2 = Drop(g, (0, -1, 0), (1, 0, 0), (-1, 0, 0))
        for k in range(nx):
            x = x0 + (x1 - x0) * (k + 0.5) / nx
            box(D2, (x, y - 0.010, (z0 + z1) / 2), (0.007, 0.018, z1 - z0), 0x55534A, STEEL)
        # radyatörün yatay dilimleri (ızgaranın altında)
        for k in range(7):
            z = z0 + (z1 - z0) * (k + 0.5) / 7
            box(Drop(g, (0, -1, 0)), ((x0 + x1) / 2, y - 0.062, z), (x1 - x0, 0.026, 0.030), 0x3A2D22, STEEL)


GX0, GX1, GZ0, GZ1 = 0.712, 1.245, 1.566, 2.240


def engine_deck(g):
    """Motor bölmesinin üstü: iki ızgara ve çerçeveleri, ortada alev sandığı (ön dudağı kalkık), mürettebat yerinden önceki katlar."""
    y = YT
    M = frame_of(Vector((1, 0, 0)), Vector((0, 0, -1)), Vector((0, 1, 0)), (0, y, 0))
    gr = [rc(GX0, -GZ1, GX1, -GZ0), rc(-GX1, -GZ1, -GX0, -GZ0)]
    poly(g, [[(XC, y, ZC), (XC, y, ZP), (-XC, y, ZP), (-XC, y, ZC)]] + [loop3(M, h) for h in gr] + [loop3(M, rc(-0.66, -2.285, 0.66, -1.59))], (0, 1, 0))
    grating(g, GX0, GX1, GZ0, GZ1, y)
    grating(g, -GX1, -GX0, GZ0, GZ1, y)
    with g.lvl(1):
        # kabine bakan kenar: iki yükseltilmiş kuşak
        slab(g, M, rc(-XC + 0.006, -2.466, XC - 0.006, -2.436), 0.016)
        slab(g, M, rc(-XC + 0.006, -2.412, XC - 0.006, -2.392), 0.010)
        for s in (1, -1):
            a, b = sorted((s * (GX1 + 0.006), s * (XC - 0.006)))
            slab(g, M, rc(a, -GZ1 - 0.012, b, -1.535), 0.010)
            a, b = sorted((s * GX0, s * (XC - 0.006)))
            slab(g, M, rc(a, -GZ0 + 0.008, b, -1.520), 0.010)
        # sağ ızgaranın yuvarlak dolum kapağı
        lathe_sec(g, (-0.975, 0, 2.086), 'y', [(0.087, y - 0.030), (0.087, y + 0.010), (0.080, y + 0.018), (0.072, y + 0.012), (0.070, y + 0.002), (0.045, y + 0.010), (0.0, y + 0.013)], 24)
    # alev sandığı: perçinli iki kuşak, aralarında dışa taşan ince flanşlar; üstü düz, önde geriye yatık dudak
    zr, zf, hw = 1.562, 2.313, 0.686
    prof = [(0.0, 0.0), (0.0, 0.016), (0.018, 0.018), (0.018, 0.026), (-0.004, 0.028), (-0.004, 0.056), (0.018, 0.058), (0.018, 0.066), (-0.004, 0.068), (-0.004, 0.100),
            (0.013, 0.102), (0.013, 0.110), (0.0, 0.112), (0.0, 0.127)]

    def loop(o, h):
        oz = o * 2.6 if o > 0 else o
        return [(-hw - o, y + h, zr), (-hw - o, y + h, zf + oz), (hw + o, y + h, zf + oz), (hw + o, y + h, zr)]
    for (o0, h0), (o1, h1) in zip(prof, prof[1:]):
        flat = abs(h1 - h0) < 0.004
        o = (0, 1 if o1 < o0 else -1, 0) if flat else (lambda c: Vector((c.x, 0, 0)) if c.z < zf - 0.03 else Vector((0, 0, 1)))
        strip(g, loop(o0, h0), loop(o1, h1), o, lvl=1 if flat and o1 > o0 else None)
    yt, zl0, zl1, zl2, hl = y + 0.127, 2.055, 2.262, 2.270, 0.073
    wt, wl = hw - 0.012, hw - 0.018
    poly(g, [[(hw, yt, zr), (hw, yt, zf), (-hw, yt, zf), (-hw, yt, zr)], [(wt, yt, zl0), (wt, yt, zl2), (-wt, yt, zl2), (-wt, yt, zl0)]], (0, 1, 0))
    poly(g, [[(wt, yt, zl0), (-wt, yt, zl0), (-wl, yt + hl, zl1), (wl, yt + hl, zl1)]], (0, 1, -0.4))
    poly(g, [[(wl, yt + hl, zl1), (-wl, yt + hl, zl1), (-wt, yt, zl2), (wt, yt, zl2)]], (0, 0.1, 1))
    for s in (1, -1):
        poly(g, [[(s * wt, yt, zl0), (s * wl, yt + hl, zl1), (s * wt, yt, zl2)]], (s, 0.2, 0))
        poly(g, [[(s * hw, yt, zr), (s * hw, yt - 0.06, zr), (s * hw, yt - 0.06, zr + 0.001)]], (0, 0, -1), lvl=2)
    poly(g, [[(hw, y, zr), (-hw, y, zr), (-hw, yt, zr), (hw, yt, zr)]], (0, 0, -1))
    with g.lvl(1):
        weld(g, [(-wl, yt + hl, zl1), (wl, yt + hl, zl1)], 0.004)
        slab(g, M, rc(-hw + 0.03, -zr - 0.055, hw - 0.03, -zr - 0.005), 0.133, t0=0.127)
    with g.lvl(2):
        for s in (1, -1):
            for h in (0.042, 0.084):
                rv_line(g, (s * (hw - 0.004), y + h, 1.625), (s * (hw - 0.004), y + h, 2.245), 6, (s, 0, 0), 0.0092)
            rv_line(g, (s * (hw + 0.018), y + 0.022, 1.62), (s * (hw + 0.018), y + 0.022, 2.33), 11, (s, 0, 0), 0.0048)
        for h in (0.042, 0.084):
            rv_line(g, (-0.60, y + h, zf - 0.004), (0.60, y + h, zf - 0.004), 9, (0, 0, 1), 0.0092)
        rv_line(g, (-0.60, y + 0.026, zf + 0.034), (0.60, y + 0.026, zf + 0.034), 9, (0, 1, 0), 0.0070)
        rv_line(g, (-0.60, y + 0.066, zf + 0.030), (0.60, y + 0.066, zf + 0.030), 9, (0, 1, 0), 0.0070)
        rv_line(g, (-0.60, yt + 0.006, zr + 0.030), (0.60, yt + 0.006, zr + 0.030), 9, (0, 1, 0), 0.0088)


def blast_shield(g):
    """Kabinin arkasındaki dik alev kalkanı: üst kuşağı geriye yatık, gövdesi dik tek parça sac, içe kıvrık yan ve alt kenar;
    yatay pres kaburgaları; arkasında kabin duvarıyla arasında koyu aralık; alttan güverteye inen taban levhası."""
    P = [(1.513, 1.980), (1.430, 1.823), (1.430, 1.430)]
    Xw, t = 1.300, 0.030
    yb = P[2][1]
    for i in range(2):
        a, b = P[i], P[i + 1]
        poly(g, [[(Xw, a[1], a[0]), (-Xw, a[1], a[0]), (-Xw, b[1], b[0]), (Xw, b[1], b[0])]], (0, 0.45 if i == 0 else 0, -1))
    # alt kenarın içe kıvrımı ve üst kenarın kalınlığı
    poly(g, [[(Xw, yb, P[2][0]), (-Xw, yb, P[2][0]), (-Xw, yb, P[2][0] + t), (Xw, yb, P[2][0] + t)]], (0, -1, 0))
    poly(g, [[(Xw, P[0][1], P[0][0]), (-Xw, P[0][1], P[0][0]), (-Xw, YT, P[0][0] + 0.012), (Xw, YT, P[0][0] + 0.012)]], (0, 0.3, 1))
    for s in (1, -1):
        X = s * Xw
        poly(g, [[(X, P[0][1], P[0][0]), (X, P[1][1], P[1][0]), (X, yb, P[2][0]), (X, yb, P[2][0] + t), (X, P[1][1] - 0.012, P[1][0] + t), (X, P[0][1] - 0.040, P[0][0] - 0.004), (X, P[0][1] - 0.02, P[0][0] + 0.004)]], (s, 0, 0))
        poly(g, [[(X, yb, P[2][0] + t), (X, P[1][1] - 0.012, P[1][0] + t), (X - s * 0.10, P[1][1] - 0.012, P[1][0] + t), (X - s * 0.10, yb, P[2][0] + t)]], (0, 0, 1), lvl=1)
    # kabinin arka duvarı ve taban levhası
    poly(g, [[(XC, YD, ZC), (-XC, YD, ZC), (-XC, YT, ZC), (XC, YT, ZC)]], (0, 0, -1), 0x35372D)
    for s in (1, -1):
        poly(g, [[(s * XC, SPON, ZC), (s * XS, SPON, ZC), (s * XS, YD, ZC), (s * XC, YD, ZC)]], (0, 0, -1))
        poly(g, [[(s * XS, YL, ZC), (s * XDK, YL, ZC), (s * XDK, YD, ZC), (s * XS, YD, ZC)]], (0, 0, -1))
    poly(g, [[(1.285, YD - 0.002, 1.471), (-1.285, YD - 0.002, 1.471), (-1.285, 1.500, 1.474), (1.285, 1.500, 1.474)]], (0, 0, -1))
    for s in (1, -1):
        poly(g, [[(s * 1.285, YD - 0.002, 1.471), (s * 1.285, 1.500, 1.474), (s * 1.285, 1.500, ZC), (s * 1.285, YD - 0.002, ZC)]], (s, 0, 0), lvl=1)
    with g.lvl(1):
        # pres kaburgaları (yarım yuvarlak), yan uçları kalkanın içinde biter
        for y0, r in ((1.795, 0.0085), (1.770, 0.0070), (1.752, 0.0085), (1.560, 0.0075), (1.540, 0.0075)):
            strip(g, [(-Xw + 0.035, y0 + r * math.cos(a), P[1][0] - 0.8 * r * math.sin(a)) for a in (0.0, 0.8, 1.57, 2.34, 3.1416)],
                  [(Xw - 0.035, y0 + r * math.cos(a), P[1][0] - 0.8 * r * math.sin(a)) for a in (0.0, 0.8, 1.57, 2.34, 3.1416)], (0, 0, -1))
        nn = Vector((0, P[0][0] - P[1][0], -(P[0][1] - P[1][1]))).normalized()
        zs = lambda yy: P[1][0] + (P[0][0] - P[1][0]) * (yy - P[1][1]) / (P[0][1] - P[1][1])
        slab(g, frame_of(Vector((-1, 0, 0)), Vector((0, P[0][1] - P[1][1], P[0][0] - P[1][0])).normalized(), nn, (0, 1.925, zs(1.925))), rc(-Xw + 0.01, -0.010, Xw - 0.01, 0.010), 0.006)
        slab(g, basis((0, 0, P[2][0]), (0, 0, -1), (0, 1, 0)), rc(-Xw + 0.01, 1.436, Xw - 0.01, 1.470), 0.005)
        boxr(Drop(g, (0, -1, 0)), -1.19, 1.19, YD, YD + 0.012, 1.400, 1.470)
        for s in (1, -1):
            # yandaki sıkma cıvataları ve kulakları
            for y in (1.50, 1.70):
                box(g, (s * 1.308, y, 1.466), (0.020, 0.034, 0.030), None, PAINT, bev=0.003)
                cylp(g, (s * 1.313, y, 1.425), (s * 1.313, y, ZC - 0.002), 0.0075, BRIGHT_C, BRIGHT, n=8)
    with g.lvl(2):
        rv_line(g, (-1.15, YD + 0.012, 1.436), (1.15, YD + 0.012, 1.436), 22, (0, 1, 0), 0.0095)
        for x in (-1.2, -0.6, 0.0, 0.6, 1.2):
            rv(g, (x, 1.880, zs(1.880)), tuple(nn), 0.012)
        for x in (-0.95, 0.95):
            rv(g, (x, 1.66, P[1][0]), (0, 0, -1), 0.012)


# ================================================================ ön
def cowl(g):
    """Kabin ağzının ön sacı: öne doğru hafif yükselen ince levha, önünde koyu dudak, altında geri çekik alın; sekiz cıvata;
    kaportada iki kaldırma gözü."""
    xw, t = 1.348, 0.009
    zr, yr, zf, yf, yl, zs = 3.258, 1.978, 3.488, 2.004, 1.974, 3.458
    poly(g, [[(xw, yr, zr), (-xw, yr, zr), (-xw, yf, zf), (xw, yf, zf)]], (0, 1, 0))
    poly(g, [[(xw, yr - t, zr), (-xw, yr - t, zr), (-xw, yf - t, zf - 0.008), (xw, yf - t, zf - 0.008)]], (0, -1, 0), 0x2B2D26)
    poly(g, [[(xw, yf, zf), (-xw, yf, zf), (-xw, yl, zf - 0.001), (xw, yl, zf - 0.001)]], (0, 0, 1), 0x2A2C25)
    poly(g, [[(xw, yf - t, zf - 0.008), (-xw, yf - t, zf - 0.008), (-xw, yl, zf - 0.008), (xw, yl, zf - 0.008)]], (0, 0, -1), 0x2A2C25, lvl=1)
    poly(g, [[(xw, yl, zf - 0.001), (-xw, yl, zf - 0.001), (-xw, yl, zf - 0.008), (xw, yl, zf - 0.008)]], (0, -1, 0), 0x2A2C25, lvl=1)
    poly(g, [[(xw, yr, zr), (-xw, yr, zr), (-xw, yr - t, zr), (xw, yr - t, zr)]], (0, 0, -1))
    for s in (1, -1):
        poly(g, [[(s * xw, yr, zr), (s * xw, yf, zf), (s * xw, yl, zf - 0.001), (s * xw, yl, zf - 0.008), (s * xw, yf - t, zf - 0.008), (s * xw, yr - t, zr)]], (s, 0, 0))
        # yan levhanın üstü ile sacın altı arasındaki dolgu
        ztop = zs - 0.004
        poly(g, [[(s * XC, YT, zr), (s * XC, yr - t, zr), (s * XC, yf - t, ztop), (s * XC, SF0[1], SF0[0]), (s * XC, YT, 3.415)]], (s, 0, 0))
        poly(g, [[(s * (XC - 0.042), YT, zr), (s * (XC - 0.042), yr - t, zr), (s * XC, yr - t, zr), (s * XC, YT, zr)]], (0, 0, -1), lvl=1)
    # alın: sacın altından kaportaya
    poly(g, [[(XC, yf - t, zs), (-XC, yf - t, zs), (-XC, SF0[1], SF0[0]), (XC, SF0[1], SF0[0])]], (0, 0.1, 1))
    poly(g, [[(XC - 0.042, 1.93, 3.298), (-XC + 0.042, 1.93, 3.298), (-XC + 0.042, yr - t, 3.298), (XC - 0.042, yr - t, 3.298)]], (0, 0, -1), 0x35372D)
    with g.lvl(1):
        weld(g, [(-XC, SF0[1] + 0.002, SF0[0]), (XC, SF0[1] + 0.002, SF0[0])], 0.006)
        # alında küçük kancalar
        for x in (-0.730, 0.124, 1.002):
            cylp(g, (x, 1.958, zs - 0.002), (x, 1.936, zs + 0.016), 0.0065, 0x7C7C6A, STEEL, n=6)
            cylp(g, (x, 1.936, zs + 0.016), (x, 1.948, zs + 0.026), 0.0060, 0x7C7C6A, STEEL, n=6)
    nb = Vector((0, zf - zr, -(yf - yr))).normalized()
    with g.lvl(2):
        for k in range(8):
            z = 3.418
            rv(g, (-1.245 + 2.49 * k / 7, yr + (yf - yr) * (z - zr) / (zf - zr), z), tuple(nb), 0.0140)
        rv(g, (-1.087, 1.946, zs), (0, 0, 1), 0.012)
    nh = Vector((0, NT[0] - SF0[0], SF0[1] - NT[1])).normalized()
    hy = lambda z: SF0[1] + (NT[1] - SF0[1]) * (z - SF0[0]) / (NT[0] - SF0[0])
    with g.lvl(1):
        for s in (1, -1):
            x, z = s * 0.663, 3.660
            with g.at(basis((x, hy(z), z), nh, (0, 0, -1))):
                D = Drop(g, tuple(-nh))
                for sy in (-1, 1):
                    # ayak: iki kulaklı taban
                    slab(D, ID, rrect(-0.056, sy * 0.066 - 0.021, 0.056, sy * 0.066 + 0.021, 0.018, 3), 0.009, col=0x66685A)
                    for sx in (-1, 1):
                        rv(g, (sx * 0.037, sy * 0.066, 0.009), (0, 0, 1), 0.0105)
                tube(g, rounded([(0, 0.066, 0.006), (0, 0.060, 0.070), (0, 0.0, 0.082), (0, -0.060, 0.070), (0, -0.066, 0.006)], 0.032), 0.0135, 0x77786B, STEEL, n=8)


def front_lamps(g, s):
    """Far kümesi: üstte karartma farı, dışta beyaz, içte lacivert camlı far; altında park lambası ve kapak bulunan tabla."""
    y0 = ul(LAMP_Y)
    with g.at(FU):
        def lamp(x, h, R, r, z1, lens, lcls=GLASS, rim=None, deep=0.10):
            yy = ul(h)
            lathe_sec(g, (x, yy, 0), 'z', [(R * 0.80, -deep), (R * 0.97, -deep * 0.5), (R, z1 - 0.014), (R * 0.97, z1), (r * 1.10, z1 + 0.002), (r, z1 - 0.010)], 24, col=rim)
            lathe_sec(g, (x, yy, 0), 'z', [(r, z1 - 0.010), (r * 0.6, z1 - 0.003), (0.0, z1)], 20, col=lens, cls=lcls)
        # dış far beyaz, iç far koyu (kızılötesi)
        lamp(s * 1.0755, 1.609, 0.083, 0.056, 0.028, LENS_W, rim=0x45473A)
        lamp(s * 0.864, 1.605, 0.084, 0.056, 0.034, LENS_B)
        # karartma farı: cıvatalı kapak, üstünde siper
        lamp(s * 0.969, 1.7385, 0.076, 0.045, -0.008, 0x33362C, PAINT, rim=0x33362C)
        with g.lvl(1):
            torus(g, (s * 0.969, ul(1.7385), -0.012), 'z', 0.034, 0.006, 0x2A2C24, PAINT, n=16, m=5)
            box(g, (s * 0.969, ul(1.8165), -0.004), (0.090, 0.016, 0.050), 0x35372D, bev=0.004)
            # kablolar
            for (xa, ya, xb, yb) in ((1.07, 1.70, 1.11, 1.765), (0.868, 1.70, 0.840, 1.765), (1.005, 1.675, 1.01, 1.60)):
                tube(g, rounded([(s * xa, ul(ya), -0.07), (s * (xa + xb) / 2, ul((ya + yb) / 2) + 0.01, -0.045), (s * xb, ul(yb), -0.095)], 0.02), 0.006, BLACK_C, RUBBER, n=6)
        with g.lvl(2):
            for k in range(8):
                a = 2 * math.pi * k / 8
                rv(g, (s * 0.969 + 0.063 * math.cos(a), ul(1.7385) + 0.063 * math.sin(a), -0.0075), (0, 0, 1), 0.0075, 0x45473A)
            for (x, h) in ((1.0755, 1.609), (0.864, 1.605)):
                for a in (40, 140, 220, 320):
                    rv(g, (s * x + 0.071 * math.cos(math.radians(a)), ul(h) + 0.071 * math.sin(math.radians(a)), 0.030), (0, 0, 1), 0.008)
        # tabla: iki yatay ray arasında levha; açıklığında kırmızı park lambası ve yivli kapak
        xa, xb = sorted((s * 0.765, s * 1.169))
        ra, rb = sorted((s * 0.852, s * 1.104))
        y_0, y_1 = ul(1.416), ul(1.509)
        hole = [(ra, y_0 + 0.016), (ra + 0.020, y_0 + 0.006), (rb - 0.020, y_0 + 0.006), (rb, y_0 + 0.016), (rb, y_1 - 0.016), (rb - 0.020, y_1 - 0.006), (ra + 0.020, y_1 - 0.006), (ra, y_1 - 0.016)]
        slab(g, ID, rc(xa, y_0, xb, y_1), 0.030, [hole])
        pocket(g, ID, hole, 0.0, 0x33352B, bcol=0x1E1F1A, top=0.030)
        ym = (y_0 + y_1) / 2
        lathe_sec(g, (s * 1.0165, ym, 0), 'z', [(0.038, 0.0), (0.038, 0.036), (0.034, 0.042), (0.030, 0.038)], 18, col=0x6C6E62)
        lathe_sec(g, (s * 1.0165, ym, 0), 'z', [(0.030, 0.038), (0.022, 0.046), (0.0, 0.051)], 18, col=RED_C, cls=GLASS)
        lathe_sec(g, (s * 0.928, ym, 0), 'z', [(0.036, 0.0), (0.036, 0.036), (0.032, 0.041), (0.0, 0.043)], 18, col=0x77796A)
        with g.lvl(1):
            box(Drop(g, tuple(-NFU)), (s * 0.928, ym, 0.048), (0.050, 0.015, 0.014), 0x8C8C7C, bev=0.003)
            for yy in (y_0, y_1):
                boxr(Drop(g, tuple(-NFU)), xa - 0.006, xb + 0.006, yy - 0.005, yy + 0.005, 0.0, 0.046)
            for x in (ra - 0.008, rb + 0.008):
                boxr(Drop(g, tuple(-NFU)), x - 0.004, x + 0.004, y_0 + 0.004, y_1 - 0.004, 0.029, 0.040)
        with g.lvl(2):
            for x in (s * 0.786, s * 1.1515):
                rv(g, (x, ym, 0.030), (0, 0, 1), 0.0115)


def loop_eye(g, x, y, M, w=0.064, lvl=1, vert=False):
    """Kayış köprüsü: iki kubbe başlı ayak, aralarında parlak tel."""
    with g.at(M @ Tr(x, y, 0) @ (Rz(math.pi / 2) if vert else ID)):
        cylp(g, (-w / 2, 0, 0.011), (w / 2, 0, 0.011), 0.0042, 0x8E9088, STEEL, n=6, lvl=lvl)
        for sx in (-1, 1):
            rv(g, (sx * w / 2, 0, 0.0), (0, 0, 1), 0.0165, lvl=lvl)


def spare_shoe(g, x, y):
    """Yedek palet pabucu (alt boruya asılı): üstte üç, altta iki menteşe yumrusu, yan oyuklar, iki pullu cıvata, mandal."""
    col = 0x4A443D
    k_ = 1 / 1663.0
    X = lambda px: (px - 377) * k_
    Y = lambda py: (905 - py) * k_
    with g.at(FU @ Tr(x, y, 0.018)):
        D = Drop(g, tuple(-NFU))
        # gövde: kanatlar ve orta plaka tek levha, iki pencere
        out = [(X(45), Y(822)), (X(710), Y(822)), (X(710), Y(985)), (X(700), Y(1003)), (X(682), Y(1012)), (X(606), Y(1012)), (X(606), Y(1000)), (X(148), Y(1000)), (X(148), Y(1012)),
               (X(73), Y(1012)), (X(55), Y(1003)), (X(45), Y(985))][::-1]
        win = [rc(X(165), Y(990), X(228), Y(842)), rc(X(530), Y(990), X(590), Y(842))]
        slab(g, ID, out, 0.034, win, col, STEEL)
        for h in win:
            pocket(g, ID, h, 0.0, 0x211D19, STEEL, 0x1B1815, STEEL, top=0.034)
        # üst ve alt menteşe yumruları (yatay silindir)
        for (a, b, c) in ((45, 152, 788), (292, 462, 790), (602, 710, 788), (160, 300, 1046), (464, 606, 1046)):
            cyl(g, ((X(a) + X(b)) / 2, Y(c), 0.022), 0.0245, X(b) - X(a), 'x', 0x5A544C, STEEL, n=12, bev=0.004)
        for (a, b) in ((152, 292), (462, 602)):
            cyl(g, ((X(a) + X(b)) / 2, Y(778), 0.022), 0.0085, X(b) - X(a), 'x', 0x9A948A, STEEL, n=8)
        cyl(g, ((X(300) + X(464)) / 2, Y(1046), 0.022), 0.0085, X(464) - X(300), 'x', 0x8A8478, STEEL, n=8)
        # lastik yastığın koyu yüzü, pullar, orta mandal
        slab(g, ID, [(X(250), Y(985)), (X(512), Y(985)), (X(520), Y(850)), (X(460), Y(832)), (X(300), Y(832)), (X(240), Y(850))], 0.041, col=0x38322C, cls=STEEL, t0=0.034)
        for px in (190, 553):
            lathe_sec(g, (X(px), Y(884), 0), 'z', [(0.0275, 0.034), (0.0275, 0.043), (0.023, 0.048), (0.0, 0.049)], 18, col=0x7D7F6C)
            cyl(g, (X(px), Y(884), 0.053), 0.0105, 0.010, 'z', 0x9C9C8A, STEEL, n=8)
        with g.lvl(1):
            hexa(g, [(X(352), Y(850), 0.041), (X(392), Y(850), 0.041), (X(388), Y(780), 0.041), (X(362), Y(780), 0.041), (X(356), Y(850), 0.060), (X(388), Y(850), 0.060), (X(384), Y(780), 0.078), (X(366), Y(780), 0.078)], 0x2A2B28, STEEL)
            cyl(g, (X(375), Y(912), 0.050), 0.0165, 0.020, 'z', 0x9C9C8A, STEEL, n=6, bev=0.003)
            cyl(g, (X(375), Y(912), 0.064), 0.008, 0.012, 'z', 0xA8A898, STEEL, n=8)


def front_gear(g):
    """Burun yüzündeki takım: kazma, kürek, küsküler, iki boru ray, yedek pabuçlar, orta bakım kapağı, menteşeler, çekme
    kulakları."""
    fu = lambda h: ul(h)
    DF = Drop(g, tuple(-NFU))
    with g.at(FU):
        # iki boru ray: uçları kubbeli, altlarında küçük ayaklar
        for h in (1.612, 1.4255):
            r = 0.0145
            lathe_sec(g, (0, fu(h), 0.030), 'x', [(0.0, -0.708), (r * 0.72, -0.704), (r, -0.691), (r, 0.691), (r * 0.72, 0.704), (0.0, 0.708)], 8)
            with g.lvl(1):
                for x in (-0.66, -0.22, 0.22, 0.66):
                    boxr(DF, x - 0.010, x + 0.010, fu(h) - 0.011, fu(h) + 0.011, 0.0, 0.026)
        # kürek: D tutamak solda, ahşap sap, çelik kovan, ortada koyu yaprak
        ys = fu(1.729)
        boxr(DF, -0.762, -0.676, ys - 0.062, ys + 0.066, 0.006, 0.058, None, PAINT, bev=0.008)
        with g.lvl(1):
            tube(g, rounded([(-0.676, ys + 0.050, 0.036), (-0.655, ys + 0.046, 0.038), (-0.640, ys + 0.004, 0.040), (-0.655, ys - 0.046, 0.038), (-0.676, ys - 0.050, 0.036)], 0.022), 0.0062, 0x6E706B, STEEL, n=6)
        cylp(g, (-0.646, ys + 0.004, 0.040), (-0.604, ys + 0.003, 0.040), 0.0135, 0x3A3630, STEEL, n=8)
        cylp(g, (-0.606, ys + 0.003, 0.040), (-0.234, ys, 0.044), 0.0165, WOOD_H, WOOD, n=10)
        cylp(g, (-0.236, ys, 0.044), (-0.037, ys - 0.004, 0.050), 0.0178, 0x6C6A64, STEEL, n=10, r2=0.0150)
        blade = [(a + 0.019, ys + b) for (a, b) in ((-0.036, 0.092), (0.03, 0.098), (0.11, 0.092), (0.178, 0.062), (0.205, 0.002), (0.178, -0.058), (0.11, -0.096), (0.03, -0.116), (-0.036, -0.116))]
        slab(g, ID, blade[::-1], 0.058, col=0x332C27, cls=STEEL, t0=0.050)
        poly(g, [[(p[0], p[1], 0.050) for p in blade]], (0, 0, -1), 0x332C27, STEEL, lvl=2)
        hexa(DF, [(-0.041, ys - 0.016, 0.058), (-0.041, ys + 0.012, 0.058), (-0.011, ys + 0.020, 0.058), (-0.007, ys - 0.020, 0.058),
                  (-0.041, ys - 0.010, 0.068), (-0.041, ys + 0.006, 0.068), (0.097, ys - 0.006, 0.060), (0.097, ys - 0.009, 0.060)], 0x57524A, STEEL)
        with g.lvl(1):
            # küskü: uçları yassı, üstte boydan boya; halkalı pim
            yb = fu(1.811)
            cylp(g, (-0.425, yb, 0.022), (0.766, yb + 0.004, 0.022), 0.0105, 0x3F3D38, STEEL, n=8)
            cylp(g, (0.763, yb + 0.004, 0.022), (0.834, yb + 0.005, 0.022), 0.0150, None, PAINT, n=10)
            boxr(DF, 0.786, 0.812, yb - 0.016, yb + 0.026, 0.0, 0.012)
            hexa(g, [(-0.507, yb - 0.015, 0.014), (-0.507, yb - 0.013, 0.014), (-0.507, yb - 0.013, 0.026), (-0.507, yb - 0.015, 0.026),
                     (-0.420, yb - 0.011, 0.012), (-0.420, yb + 0.011, 0.012), (-0.420, yb + 0.011, 0.032), (-0.420, yb - 0.011, 0.032)], 0x5A574F, STEEL)
            yp = fu(1.667)
            cylp(g, (-0.385, yp, 0.026), (-0.310, yp, 0.026), 0.0015, 0x6E6C62, STEEL, n=6, r2=0.0085)
            box(g, (-0.290, yp, 0.026), (0.028, 0.030, 0.026), 0x6E6F5C, STEEL, bev=0.003)
            cylp(g, (-0.276, yp, 0.026), (-0.172, yp + 0.001, 0.026), 0.0085, 0x5E5C54, STEEL, n=8)
            torus(g, (-0.132, yp + 0.001, 0.028), 'z', 0.0365, 0.0055, 0x8A887C, STEEL, n=16, m=6)
            torus(g, (0.263, fu(1.738), 0.030), 'z', 0.040, 0.006, 0x8A887C, STEEL, n=16, m=6)
            # bağlama kayışları: dikey, tokalı
            for x, y0, y1, zt in ((-0.024, 1.610, 1.855, 0.072), (-0.571, 1.690, 1.792, 0.060)):
                boxr(DF, x - 0.012, x + 0.012, fu(y0), fu(y1), 0.0, zt, 0x8C8467, CANVAS)
                boxr(DF, x - 0.015, x + 0.015, ys + 0.024, ys + 0.040, zt, zt + 0.006, 0xA9AAA2, STEEL)
        for (x, h) in ((-0.571, 1.786), (-0.571, 1.697), (0.026, 1.564), (0.026, 1.497), (0.367, 1.781), (0.366, 1.702), (0.640, 1.782), (0.639, 1.702), (0.365, 1.849)):
            loop_eye(g, x, fu(h), ID)
    for x in (-0.501, 0.500):
        spare_shoe(g, x, fu(1.5075))
    with g.lvl(2):
        for h in (1.568, 1.498):
            rv(g, tuple(FU @ Vector((0.269, fu(h), 0.0))), tuple(NFU), 0.0115)
    # dizdeki kat çizgisi
    with g.lvl(1):
        slab(g, FU, rc(-WK + 0.012, -0.006, WK - 0.012, 0.008), 0.008)
    fl = lambda h: ll(h)
    # orta bakım kapağı
    slab(g, FL, rc(-0.313, fl(0.957), 0.618, fl(1.348)), 0.008)
    with g.lvl(1):
        for (x, h) in ((-0.610, 1.172), (-0.246, 1.165)):
            loop_eye(g, x, fl(h), FL @ Tr(0, 0, 0.0 if x < -0.4 else 0.008), 0.070, vert=True)
        slab(g, FL, rc(-0.490, fl(0.932), -0.252, fl(0.949)), 0.022)
        slab(g, FL, rrect(-0.430, fl(0.918), -0.352, fl(0.934), 0.007, 2), 0.014)
        # alt kenar katı ve raf kollarının tabanları
        slab(g, FL, rc(-WB + 0.03, fl(0.949) - 0.006, WB - 0.03, fl(0.949) + 0.004), 0.007)
        for s in (1, -1):
            xa, xb = sorted((s * 1.130, s * 1.236))
            slab(g, FL, rc(xa, fl(1.059), xb, fl(1.115)), 0.010)
    with g.lvl(2):
        for x in (-0.222, -0.036, 0.151, 0.338, 0.528):
            rv(g, tuple(FL @ Vector((x, fl(1.336), 0.008))), tuple(NFL), 0.0115)
        for x in (-0.212, -0.030, 0.151, 0.334, 0.517):
            rv(g, tuple(FL @ Vector((x, fl(0.968), 0.008))), tuple(NFL), 0.0115)
        for h in (1.077, 1.211):
            for x in (-0.297, 0.599):
                rv(g, tuple(FL @ Vector((x, fl(h), 0.008))), tuple(NFL), 0.0115)
        for x in (0.785, 0.884):
            rv(g, tuple(FL @ Vector((x, fl(1.2155), 0.0))), tuple(NFL), 0.013)
        for s in (1, -1):
            for x in (1.155, 1.215):
                rv(g, tuple(FL @ Vector((s * x, fl(1.087), 0.010))), tuple(NFL), 0.011)
    # çekme kulakları ve U kilitler (son dişlinin önünde)
    for s in (1, -1):
        zq = fz(0.835) + 0.004
        M = basis((s * 0.761, 0.830, zq), (0, -0.28, 1), (0, 1, 0))
        slab(g, M, rrect(-0.076, -0.058, 0.076, 0.060, 0.016, 3), 0.022, t0=-0.045)
        with g.at(M):
            # orta kulak: üstte geniş, pime doğru daralan
            hexa(g, [(-0.032, 0.036, 0.020), (0.032, 0.036, 0.020), (0.018, 0.004, 0.020), (-0.018, 0.004, 0.020),
                     (-0.026, 0.030, 0.034), (0.026, 0.030, 0.034), (0.017, 0.000, 0.060), (-0.017, 0.000, 0.060)])
            hexa(g, [(-0.018, 0.006, 0.020), (0.018, 0.006, 0.020), (0.018, -0.086, 0.030), (-0.018, -0.086, 0.030),
                     (-0.017, 0.000, 0.060), (0.017, 0.000, 0.060), (0.017, -0.090, 0.068), (-0.017, -0.090, 0.068)], bev=0.004)
            # U kilit: boyalı, alt yayı çıplak; pimi iki yanda da aracın sağına uzun (resimde öyle)
            yay = [(0.0385 * math.cos(math.radians(a)), -0.143 + 0.0385 * math.sin(math.radians(a)), 0.055) for a in range(184, 357, 19)]
            for e in (-1, 1):
                tube(g, [(e * 0.0315, -0.068, 0.050), (e * 0.0300, -0.092, 0.051), (e * 0.0360, -0.120, 0.053), (e * 0.0385, -0.143, 0.055), (e * 0.0372, -0.153, 0.055)], 0.0142, None, PAINT, n=8)
            tube(g, [(-0.0385, -0.140, 0.055)] + yay + [(0.0385, -0.140, 0.055)], 0.0138, 0x8F897C, STEEL, n=8)
            for x in (-0.033, 0.033):
                cyl(g, (x, -0.068, 0.050), 0.0205, 0.022, 'x', n=12, bev=0.003)
            cyl(g, (-0.016, -0.068, 0.050), 0.0100, 0.150, 'x', 0x9A988C, STEEL, n=8)
            with g.lvl(1):
                cyl(g, (0.056, -0.068, 0.050), 0.0155, 0.018, 'x', 0x8A887A, STEEL, n=6)
                strip(g, [(x, y, 0.0225) for (x, y) in rrect(-0.076, -0.058, 0.076, 0.060, 0.016, 3) + rrect(-0.076, -0.058, 0.076, 0.060, 0.016, 3)[:1]],
                      [(x * 0.90, y * 0.90, 0.0285) for (x, y) in rrect(-0.076, -0.058, 0.076, 0.060, 0.016, 3) + rrect(-0.076, -0.058, 0.076, 0.060, 0.016, 3)[:1]], (0, 0, 1))
                strip(g, [(x * 0.90, y * 0.90, 0.0285) for (x, y) in rrect(-0.076, -0.058, 0.076, 0.060, 0.016, 3) + rrect(-0.076, -0.058, 0.076, 0.060, 0.016, 3)[:1]],
                      [(x * 0.84, y * 0.84, 0.0222) for (x, y) in rrect(-0.076, -0.058, 0.076, 0.060, 0.016, 3) + rrect(-0.076, -0.058, 0.076, 0.060, 0.016, 3)[:1]], (0, 0, 1))
            with g.lvl(2):
                for x in (-0.056, 0.056):
                    for y in (-0.040, -0.002, 0.036):
                        cyl(g, (x, y, 0.027), 0.0125, 0.011, 'z', 0x8A8976, STEEL, n=6, bev=0.002)


BOW_Z = [3.820, 3.877, 3.930, 3.981, 4.033, 4.088]


def bows(g):
    """Ön raf ve altı branda yayı: rafta yuvaları, ortada kaportadaki kama biçimli dikmeye ve lamaya bağlı; yaylar ortada bitişik,
    ayakta aralıklı."""
    xf, yf = 1.266, 1.066
    for s in (1, -1):
        # raf: burun köşesinden öne uzanan ince tabla
        pts = [(s * 1.236, 3.545), (s * 1.312, 3.640), (s * 1.312, 4.116), (s * 1.196, 4.116), (s * 1.120, 3.600)]
        for (ya, o) in ((yf, 1), (yf - 0.007, -1)):
            poly(g, [[(x, ya, z) for (x, z) in pts]], (0, o, 0))
        for i in range(5):
            a, b = pts[i], pts[(i + 1) % 5]
            n = Vector((b[1] - a[1], 0, -(b[0] - a[0])))
            c = Vector(((a[0] + b[0]) / 2 - s * 1.22, 0, (a[1] + b[1]) / 2 - 3.85))
            if n.dot(c) < 0:
                n = -n
            poly(g, [[(a[0], yf - 0.007, a[1]), (b[0], yf - 0.007, b[1]), (b[0], yf, b[1]), (a[0], yf, a[1])]], tuple(n))
        # altında: yüze yakın C kesitli kutu, aralık, öne incelen üçgen saç; alt kenarları içe kıvrık
        x0, x1 = sorted((s * 1.300, s * 1.294))
        zk0, zk1, zu0, zu1 = 3.515, 3.700, 3.735, 4.086
        prism(Drop(g, (0, 1, 0)), [(zk0, yf - 0.007), (zk1, yf - 0.007), (zk1, yf - 0.112), (zk0 - 0.035, yf - 0.112)], x0, x1, 'zy')
        prism(Drop(g, (0, 1, 0)), [(zu0, yf - 0.007), (zu1, yf - 0.007), (zu1, yf - 0.050), (zu0, yf - 0.112)], x0, x1, 'zy')
        xa, xb = sorted((s * 1.300, s * 1.215))
        boxr(Drop(g, (-s, 0, 0)), xa, xb, yf - 0.118, yf - 0.112, zk0 - 0.035, zk1)
        with g.lvl(1):
            boxr(g, xa, xb, yf - 0.112, yf - 0.007, zk1 - 0.006, zk1)
            boxr(g, xa, xb, yf - 0.112, yf - 0.007, zu0, zu0 + 0.006)
            strip(g, [(xa, yf - 0.113, zu0), (xa, yf - 0.051, zu1)], [(xb, yf - 0.113, zu0), (xb, yf - 0.051, zu1)], (0, -1, 0.1))
            for z in (3.580, 3.672):
                cyl(g, (s * 1.258, yf - 0.126, z), 0.0110, 0.020, 'y', STEEL_C, STEEL, n=6)
                cyl(g, (s * 1.258, yf - 0.142, z), 0.0060, 0.016, 'y', STEEL_C, STEEL, n=6)
        # köşebent kol: burun yüzüne paralel; öne bakan sarkık yüzü iki ucunda pahlı
        za = fz(1.03) + 0.055
        ang = [(s * 1.250, za + 0.035), (s * 0.608, za + 0.035), (s * 0.600, za - 0.030), (s * 1.20, za - 0.030)]
        for (ya, o) in ((1.049, 1), (1.041, -1)):
            poly(g, [[(x, ya, z) for (x, z) in ang]], (0, o, 0))
        face = [(0.606, 1.049), (1.255, 1.049), (1.255, 1.040), (1.150, 0.996), (0.692, 0.996), (0.606, 1.040)]
        prism(g, [(s * x, y) for (x, y) in face], za + 0.029, za + 0.037, 'xy')
        with g.lvl(1):
            box(Drop(g, (0, -1, 0)), (s * 0.645, 1.060, za + 0.008), (0.080, 0.022, 0.045))
            box(g, (s * 1.16, 1.018, (za + fz(1.018)) / 2), (0.05, 0.05, 0.075))
            box(g, (s * 0.69, 1.018, (za + fz(1.018)) / 2), (0.05, 0.05, 0.075))
        for i, z in enumerate(BOW_Z):
            cyl(g, (s * xf, yf + 0.032, z), 0.0240, 0.064, 'y', n=12)
            with g.lvl(1):
                cyl(g, (s * xf, yf + 0.052, z), 0.0280, 0.016, 'y', n=12, bev=0.003)
                cyl(g, (s * xf, yf + 0.004, z), 0.0285, 0.010, 'y', n=10)
                box(g, (s * (xf + 0.030), yf + 0.030, z), (0.014, 0.030, 0.012))
        with g.lvl(2):
            for z in (3.75, 3.93, 4.09):
                rv(g, (s * 1.224, yf, z), (0, 1, 0), 0.010)
    # yaylar: ayaktan dik, omuzda geniş kavis, ortaya düz yükselen kol; ortada bitişirler
    for i, z in enumerate(BOW_Z):
        zc = 3.796 + 0.0460 * i
        pts = []
        half = [(1.266, yf + 0.037), (1.270, 1.36), (1.259, 1.452), (1.237, 1.535), (1.197, 1.647), (1.141, 1.743), (1.089, 1.808), (1.040, 1.852), (0.966, 1.898),
                (0.900, 1.924), (0.800, 1.950), (0.60, 1.988), (0.33, 2.024), (0.06, 2.053)]
        for (x, y) in half:
            pts.append((x, y, lerp(zc, z, x / 1.270)))
        pts += [(-p[0], p[1], p[2]) for p in reversed(pts)]
        m = len(half)
        tube_s(g, pts, 0.0190, (1, 4, 8, m - 1, 2 * m - 10, 2 * m - 6, 2 * m - 3))
    # orta dikme: kaporta sacının önünden yükselen kama biçimli saç kutu; tepesinde yayları tutan lama, altında kanallı kutu
    hy = lambda z: SF0[1] + (NT[1] - SF0[1]) * (z - SF0[0]) / (NT[0] - SF0[0])
    prism(Drop(g, (0, -1, 0)), [(3.500, hy(3.500)), (3.786, hy(NT[0])), (3.786, 2.078), (3.752, 2.083), (3.690, 2.034), (3.595, 1.975)], -0.049, 0.049, 'zy')
    zb0, zb1 = 3.752, 4.056
    boxr(g, -0.0275, 0.0275, 2.071, 2.083, zb0, zb1)
    with g.lvl(1):
        boxr(g, -0.0275, 0.0275, 2.020, 2.083, zb1, zb1 + 0.012)
        for s in (1, -1):
            for z in (3.525, 3.715):
                M = basis((s * 0.068, hy(z), z), (0, NT[0] - SF0[0], SF0[1] - NT[1]), (0, 0, -1))
                slab(g, M, rc(-0.024, -0.020, 0.024, 0.020), 0.006)
                rv(g, tuple(M @ Vector((0, 0, 0.006))), tuple(M.to_3x3() @ Vector((0, 0, 1))), 0.0105, lvl=2)
        kut = [(-0.075, 1.870), (0.080, 1.870), (0.080, 1.998), (0.046, 2.031), (-0.041, 2.031), (-0.075, 1.998)]
        prism(g, kut, 3.800, 4.086, 'xy', bev=0.004)
        boxr(Drop(g, (0, 0, -1)), -0.027, 0.027, 1.973, 2.060, 4.086, 4.094)
        cyl(g, (0.002, 1.950, 4.096), 0.014, 0.020, 'z', BRIGHT_C, BRIGHT, n=10)
        box(g, (0.002, 1.950, 4.102), (0.052, 0.012, 0.008), BRIGHT_C, BRIGHT)
    with g.lvl(2):
        for z in (zb0 + 0.02, zb1 - 0.02):
            rv(g, (0.0, 2.083, z), (0, 1, 0), 0.010)
        for (x, y) in ((-0.055, 1.895), (0.060, 1.895), (-0.055, 1.985), (0.060, 1.985)):
            rv(g, (x, y, 4.086), (0, 0, 1), 0.0095)


# ================================================================ arka
def rear(g):
    """Arka levha ve kapak: üstte dışa taşan dik kapak levhası, sekiz biçimli çekme halatı, stop lambaları, tutamak kolları,
    U kilitler, çeki kancası, priz levhası."""
    zt = -2.030
    ya = 0.878
    # alt levha: alt köşeleri kırık
    lo = [(1.290, 0.900), (1.286, 0.538), (0.835, 0.451), (-0.835, 0.451), (-1.286, 0.538), (-1.290, 0.900)]
    poly(g, [[(x, y, ZR) for (x, y) in lo]], (0, 0, -1))
    poly(g, [[(XS, YE, ZR), (1.286, 0.538, ZR), (1.290, YL, ZR), (XS, YL, ZR)]], (0, 0, -1), lvl=1)
    poly(g, [[(-XS, YE, ZR), (-1.286, 0.538, ZR), (-1.290, YL, ZR), (-XS, YL, ZR)]], (0, 0, -1), lvl=1)
    poly(g, [[(XL, YI, ZR), (0.835, 0.451, ZR), (1.286, 0.538, ZR), (XS, YE, ZR)]], (0, 0, -1), lvl=2)
    poly(g, [[(-XL, YI, ZR), (-0.835, 0.451, ZR), (-1.286, 0.538, ZR), (-XS, YE, ZR)]], (0, 0, -1), lvl=2)
    # üst kapak levhası: yanlardan taşar, alta doğru hafif daralır
    U = [(1.320, YL + 0.004), (1.307, ya), (-1.307, ya), (-1.320, YL + 0.004)]
    poly(g, [[(x, y, zt) for (x, y) in U]], (0, 0, -1))
    for i in range(4):
        a, b = U[i], U[(i + 1) % 4]
        o = Vector((b[1] - a[1], -(b[0] - a[0]), 0))
        if o.dot(Vector((a[0] + b[0], a[1] + b[1] - 2.1, 0))) < 0:
            o = -o
        poly(g, [[(a[0], a[1], zt), (b[0], b[1], zt), (b[0], b[1], ZR), (a[0], a[1], ZR)]], tuple(o))
    for s in (1, -1):
        poly(g, [[(s * XS, ya, ZR), (s * 1.307, ya, ZR), (s * 1.320, YL + 0.004, ZR), (s * XS, YL + 0.004, ZR)]], (0, 0, 1), lvl=1)
    for x in (1.156, 0.944, 0.678, 0.494, 0.307):
        for s in (1, -1):
            cleat(g, (s * x, 1.052, zt), (0, 0, -1))
    # çekme halatı: yatık sekiz, uçları kovanlı ve gözlü; kılavuz yarım halkalar
    zc = zt - 0.022
    yarim = [(0.385, 1.154), (0.46, 1.166), (0.53, 1.173), (0.60, 1.171), (0.662, 1.151), (0.715, 1.110), (0.742, 1.045), (0.735, 0.980), (0.695, 0.930), (0.630, 0.905),
             (0.563, 0.899), (0.500, 0.903), (0.400, 0.929), (0.248, 0.985), (0.120, 1.026)]
    pts = yarim + [(0.0, 1.050)] + [(-x, y) for (x, y) in reversed(yarim)]
    n_ = len(pts)
    tube(g, [(x, y, zc - 0.016 * math.exp(-((i - n_ // 2) / 2.2) ** 2)) for i, (x, y) in enumerate(pts)], 0.0125, 0x4A4B46, STEEL, n=8, pat=P_THREAD)
    for s in (1, -1):
        # kılavuz: halatın dış kıvrımını saran U oluk
        gp = [(0.540, 1.190), (0.612, 1.189), (0.680, 1.166), (0.736, 1.118), (0.765, 1.045), (0.757, 0.972), (0.712, 0.914), (0.640, 0.884), (0.556, 0.878)]
        sweep(g, [(s * x, y, zt - 0.013) for (x, y) in gp], [(-0.0055, -0.014), (0.0055, -0.014), (0.0055, 0.014), (-0.0055, 0.014)], up=(0, 0, 1))
        # halat ucu: kovan, konik boyun, yatık oval göz
        cylp(g, (s * 0.392, 1.155, zc), (s * 0.325, 1.145, zc), 0.0205, 0x6E7068, STEEL, n=10)
        cylp(g, (s * 0.325, 1.145, zc), (s * 0.245, 1.121, zc), 0.0190, 0x6E7068, STEEL, n=10, r2=0.0125)
        cylp(g, (s * 0.245, 1.121, zc), (s * 0.204, 1.113, zc), 0.0125, 0x7A7C74, STEEL, n=8)
        oval = [(s * (0.1555 + 0.043 * math.cos(a) + 0.006 * math.cos(3 * a)), 1.110 + 0.0265 * math.sin(a), zc) for a in (2 * math.pi * k / 14 for k in range(15))]
        tube(g, oval, 0.0095, 0x7A7C74, STEEL, n=6)
        with g.lvl(1):
            boxr(Drop(g, (0, 0, 1)), min(s * 0.079, s * 0.176), max(s * 0.079, s * 0.176), 1.071, 1.181, zt - 0.008, zt)
            cyl(g, (s * 0.140, 1.110, zc - 0.002), 0.0125, 0.046, 'z', BRIGHT_C, BRIGHT, n=8)
            for (x, y, r) in ((0.640, 1.196, 0.0), (0.770, 1.045, 1.57), (0.650, 0.877, 0.0)):
                with g.at(Tr(s * x, y, zt - 0.005) @ Rz(r)):
                    box(Drop(g, (0, 0, 1)), (0, 0, 0), (0.040, 0.022, 0.010))
        # stop lambası: yuvarlatılmış kare taban, yarıklı yuvarlak gövde, kırmızı pencere
        M = basis((s * 1.0935, 0.752, ZR), (0, 0, -1), (0, 1, 0))
        slab(g, M, rrect(-0.083, -0.083, 0.083, 0.083, 0.020, 3), 0.014)
        with g.at(M):
            lathe_sec(g, (0, 0, 0), 'z', [(0.075, 0.014), (0.075, 0.034), (0.065, 0.050), (0.0, 0.054)], 22)
            slab(g, ID, [(0.037 * math.cos(2 * math.pi * k / 14), 0.030 + 0.0140 * math.sin(2 * math.pi * k / 14)) for k in range(14)], 0.060, col=RED_C, cls=GLASS, t0=0.044)
            with g.lvl(1):
                slab(g, ID, rc(-0.058, -0.016, 0.058, -0.006), 0.057, t0=0.044)
                torus(g, (0, 0, 0.032), 'z', 0.076, 0.006, n=20, m=5)
            with g.lvl(2):
                for sx in (-1, 1):
                    for sy in (-1, 1):
                        rv(g, (sx * 0.066, sy * 0.066, 0.014), (0, 0, 1), 0.011)
        # kedi gözü
        with g.at(basis((s * 1.2015, 0.6175, ZR), (0, 0, -1), (0, 1, 0))):
            lathe_sec(g, (0, 0, 0), 'z', [(0.0425, 0.0), (0.0425, 0.012), (0.038, 0.017), (0.036, 0.013)], 18, col=0x6C6E62)
            lathe_sec(g, (0, 0, 0), 'z', [(0.036, 0.013), (0.022, 0.018), (0.0, 0.020)], 18, col=RED_C, cls=GLASS)
        with g.lvl(1):
            # dış kenarda dikey çubuk, somunu
            boxr(Drop(g, (0, 0, 1)), s * 1.268 - 0.010, s * 1.268 + 0.010, 0.644, 0.858, ZR - 0.010, ZR)
            cyl(g, (s * 1.268, 0.862, ZR - 0.016), 0.014, 0.026, 'z', STEEL_C, STEEL, n=10)
            cyl(g, (s * 0.972, 0.782, ZR - 0.008), 0.017, 0.018, 'z', STEEL_C, STEEL, n=6, bev=0.003)
        # kol: dışta takoz, içe uzanan lama ve T tutamak
        boxr(Drop(g, (0, 0, 1)), min(s * 0.889, s * 0.937), max(s * 0.889, s * 0.937), 0.765, 0.853, ZR - 0.052, ZR, bev=0.008)
        boxr(g, min(s * 0.682, s * 0.892), max(s * 0.682, s * 0.892), 0.793, 0.820, ZR - 0.048, ZR - 0.016, bev=0.005)
        boxr(Drop(g, (0, 0, 1)), min(s * 0.690, s * 0.730), max(s * 0.690, s * 0.730), 0.786, 0.828, ZR - 0.016, ZR)
        tube(g, rounded([(s * 0.690, 0.812, ZR - 0.034), (s * 0.515, 0.820, ZR - 0.034), (s * 0.492, 0.806, ZR - 0.034), (s * 0.491, 0.760, ZR - 0.034)], 0.014), 0.0100, None, PAINT, n=8)
        with g.lvl(1):
            cyl(g, (s * 0.668, 0.8125, ZR - 0.034), 0.0165, 0.034, 'x', n=10)
            cyl(g, (s * 0.915, 0.809, ZR - 0.056), 0.0120, 0.012, 'z', STEEL_C, STEEL, n=8)
        # U kilit ve kulağı
        M = basis((s * 0.802, 0.7295, ZR), (0, 0, -1), (0, 1, 0))
        slab(g, M, rrect(-0.091, -0.0575, 0.091, 0.0575, 0.014, 2), 0.014)
        with g.at(M):
            box(Drop(g, (0, 0, 1)), (0, 0.014, 0.042), (0.038, 0.062, 0.058), 0x6E706B, STEEL, bev=0.010)
            pts2 = [(-0.030, 0.011, 0.056), (-0.032, -0.030, 0.060), (-0.044, -0.058, 0.064)]
            for a in range(205, 336, 22):
                pts2.append((0.046 * math.cos(math.radians(a)), -0.074 + 0.046 * math.sin(math.radians(a)), 0.066))
            pts2 += [(0.044, -0.058, 0.064), (0.032, -0.030, 0.060), (0.030, 0.011, 0.056)]
            tube(g, pts2, 0.0115, 0x77796F, STEEL, n=8)
            for x in (-0.031, 0.031):
                cyl(g, (x, 0.011, 0.056), 0.0210, 0.020, 'x', 0x77796F, STEEL, n=12)
            cyl(g, (0, 0.011, 0.056), 0.0105, 0.112, 'x', BRIGHT_C, BRIGHT, n=8)
            with g.lvl(2):
                for sx in (-1, 1):
                    for y in (-0.040, 0.040):
                        rv(g, (sx * 0.072, y, 0.014), (0, 0, 1), 0.012)
        # alt menteşe takozu
        with g.lvl(1):
            cyl(g, (s * 0.826, 0.572, ZR - 0.022), 0.021, 0.130, 'x', n=12)
            boxr(Drop(g, (0, 0, 1)), s * 0.826 - 0.040, s * 0.826 + 0.040, 0.546, 0.598, ZR - 0.022, ZR)
            for x in (-0.052, 0.0, 0.052):
                cyl(g, (s * 0.826 + x, 0.572, ZR - 0.022), 0.0255, 0.020, 'x', n=12)
    # solda kısa kablo, sağda priz levhası
    with g.lvl(1):
        tube(g, rounded([(0.887, 0.644, ZR - 0.012), (0.925, 0.640, ZR - 0.032), (0.962, 0.612, ZR - 0.030), (0.980, 0.579, ZR - 0.008)], 0.02), 0.009, BLACK_C, RUBBER, n=7)
        cyl(g, (0.980, 0.579, ZR - 0.008), 0.017, 0.016, 'z', n=10)
    M = basis((-1.0645, 0.613, ZR), (0, 0, -1), (0, 1, 0))
    slab(g, M, rc(-0.0855, -0.048, 0.0855, 0.048), 0.012)
    with g.at(M):
        cyl(Drop(g, (0, 0, 1)), (0, 0, 0.018), 0.034, 0.014, 'z', 0x45473A, PAINT, n=16)
        with g.lvl(1):
            box(Drop(g, (0, 0, 1)), (0, 0, 0.031), (0.052, 0.020, 0.012), STEEL_C, STEEL)
        with g.lvl(2):
            for sx in (-1, 1):
                for y in (-0.032, 0.0, 0.032):
                    rv(g, (sx * 0.070, y, 0.012), (0, 0, 1), 0.0075)
    # kapak panosu (hafif kabarık) ve ortada çeki kancası
    slab(g, basis((0, 0, ZR), (0, 0, -1), (0, 1, 0)), rc(-0.668, 0.610, 0.668, 0.867), 0.006)
    M = basis((0, 0.750, ZR), (0, 0, -1), (0, 1, 0))
    with g.lvl(1):
        lathe_sec(g, (0, 0.761, ZR - 0.006), 'z', [(0.0, -0.007), (0.040, -0.007), (0.056, 0.0)], 18)
    slab(g, M, rrect(-0.032, -0.070, 0.032, 0.066, 0.014, 2), 0.020)
    with g.at(M):
        hook = [(0.0, 0.028), (0.052, 0.040), (0.088, 0.022), (0.098, -0.018), (0.078, -0.050), (0.046, -0.056), (0.030, -0.040), (0.046, -0.030), (0.064, -0.022),
                (0.066, 0.002), (0.048, 0.010), (0.0, -0.010)]
        prism(g, [(0.018 + a, b) for (a, b) in hook], -0.017, 0.017, 'zy', 0x55574E, STEEL)
    with g.lvl(1):
        # kayış çerçevesi, menteşeler
        slab(g, basis((0, 0, ZR), (0, 0, -1), (0, 1, 0)), rc(-0.279, 0.718, -0.191, 0.793), 0.014, [rc(-0.265, 0.732, -0.205, 0.779)])
        tube(g, [(0.235, 0.738, ZR - 0.016), (0.235, 0.755, ZR - 0.040), (0.235, 0.774, ZR - 0.016)], 0.006, STEEL_C, STEEL, n=6)
        for x in (-0.054, 0.054):
            boxr(Drop(g, (0, 0, 1)), x - 0.024, x + 0.024, 0.570, 0.618, ZR - 0.030, ZR)
            cyl(g, (x, 0.594, ZR - 0.032), 0.018, 0.062, 'x', STEEL_C, STEEL, n=10)
        # kanca yuvası: yarım boru
        lathe(g, (0, 0.478, ZR - 0.030), 'z', [(0.062, -0.032), (0.062, 0.032), (0.048, 0.032), (0.048, -0.032)], n=12, closed=True, a0=0.0, a1=math.pi)
        # halatın kesiştiği yerde kayış, gözleri ve tokası
        boxr(Drop(g, (0, 0, 1)), -0.015, 0.015, 1.039, 1.165, zc - 0.034, zt, 0x55574A, CANVAS)
        boxr(Drop(g, (0, 0, 1)), -0.020, 0.020, 1.060, 1.082, zc - 0.040, zt, STEEL_C, STEEL)
        for x in (-0.045, 0.045):
            cyl(g, (x, 1.157, zt - 0.010), 0.010, 0.020, 'z', 0x7C7C6A, STEEL, n=8)
        boxr(Drop(g, (0, 0, 1)), -0.058, 0.058, 1.148, 1.166, zt - 0.006, zt)
    with g.lvl(2):
        rv_line(g, (-0.66, 0.545, ZR), (-0.20, 0.545, ZR), 4, (0, 0, -1), 0.012)
        rv_line(g, (0.20, 0.545, ZR), (0.66, 0.545, ZR), 4, (0, 0, -1), 0.012)


def carrier(g, ring):
    hull(g)
    for s in (1, -1):
        side_band(g, s)
        with g.at(Sc(s, 1, 1)):
            shrouds(g)
        cab_side(g, s)
        front_lamps(g, s)
    running(g)
    deck(g, ring)
    engine_deck(g)
    blast_shield(g)
    cab_inside(g)
    cowl(g)
    front_gear(g)
    bows(g)
    rear(g)
