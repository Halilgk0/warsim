# GAZ-MM + 72-K (gazmm): kasa ve topun masası.
# Kasa (GAZ-AA'nın ahşap kasası; b1 çizimi, kullanıcı görselleri k4/k5, w2/w3 fotoğrafları): kirişlerin üst başlığında iki
# uzunlamasına ve üstlerinde altı enine kalas, 1,95 × 2,62 m tahta taban (yan kenarlarında sac şerit), dik ön ve arka kapak
# (arka kapakta beş dik kayış, altta üç menteşe, üst köşelerde kanca), yatay açılmış yan kapaklar (dörder tahta, üçer menteşe
# ve kayış, uçlarında kilit kancası), her köşede gergi çubuğu, altı U cıvata; arka lamba; cephane sandıkları, sarılı branda.
# Masa (çıkarım, kurulumun çizimi yok): dört köşebent ayak, çapraz bağlar, sekizgen üst levha, sabit halka ve iç dişli çember
# (72-K'nın dönüş dişlisi), ortada mil yatağı. Ayaklar enine kalasların üstünde (z ±0,40).
import math
import bmesh
from mathutils import Vector
from toplar_kit import *
import _btr152 as H
import _gazmm_y as Y
from _gazmm_y import CH, RED_LENS, YBED, ZBF, ZBR, YR1

XB = 0.975                                   # kasanın yarım eni
YF0 = 0.92                                   # taban tahtasının altı
YTOP = 1.445                                 # ön ve arka kapağın üstü
BEARERS = (0.88, 0.40, 0.0, -0.40, -1.03, -1.66)
SIDE_HINGES = (-1.20, -0.39, 0.42)
REAR_STRAPS = (0.74, 0.56, 0.0, -0.56, -0.74)
PLANK_X0, PLANK_W, PLANK_P = 0.985, 0.1175, 0.1215
YSB0, YSB1 = 0.925, 0.955                    # yatık yan kapak
CRATE_C = 0x5B5F40                           # cephane sandığı: koruyucu yeşil boyalı tahta
UBOLTS = (0.64, -0.22, -1.30)


def flat(g, outline, plane, a, t, sgn, col=None, cls=PAINT, lvl=1, pat=None, edge_lvl=None):
    """Yüzeye yatan ince sac (kayış, taban levhası): dış yüz ve kenarlar; arka yüzü yüzeyde (gizli, kurulmaz). Altındaki yüz
    kara pişer: sac uzak görünüşte düşerse kara iz kalır, bu yüzden geniş yüzeylerdeki saclar lvl 0 (kenarları edge_lvl)."""
    n = Vector(Y.AXN[plane]) * sgn
    a1 = a + sgn * t
    bm = bmesh.new()
    H.holed(bm, {}, [Y.pl3(plane, p, a1) for p in outline], [], tuple(n))
    g.put(bm, col, cls, pat, lvl=lvl)
    polys = []
    m = len(outline)
    right = Y.area2(outline) > 0
    for i in range(m):
        p, q = outline[i], outline[(i + 1) % m]
        ex, ey = q[0] - p[0], q[1] - p[1]
        d2 = (ey, -ex) if right else (-ey, ex)
        polys.append(([Y.pl3(plane, p, a), Y.pl3(plane, q, a), Y.pl3(plane, q, a1), Y.pl3(plane, p, a1)], Y.pl3(plane, d2, 0.0)))
    H.skin(g, polys, col, cls, pat, lvl=lvl if edge_lvl is None else edge_lvl)


def rect(u0, v0, u1, v1):
    return [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]


def diag(g, plane, p0, p1, w, a0, a1, col=None, cls=PAINT, lvl=0):
    """Düzlemde p0→p1 lama (üç ada levha)."""
    p0, p1 = Vector((p0[0], p0[1])), Vector((p1[0], p1[1]))
    d = (p1 - p0).normalized()
    nn = Vector((-d.y, d.x)) * (w / 2)
    out = [tuple(p0 - nn), tuple(p1 - nn), tuple(p1 + nn), tuple(p0 + nn)]
    Y.plate3(g, out, [], a0, a1, plane, col, cls, lvl=lvl, edge_lvl=lvl)


# ================================================================ kasa
def bed(g):
    for s in (1, -1):
        # uzunlamasına kalaslar: kirişin üst başlığında (alt yüzü başlıkta, gizli)
        boxr(H.Drop(g, (0, -1, 0)), min(s * 0.355, s * 0.43), max(s * 0.355, s * 0.43), YR1, 0.85, ZBR, ZBF, None, WOOD, bev=0.003, lvl=0)
    for zc in BEARERS:
        boxr(H.Drop(g, (0, 1, 0)), -0.96, 0.96, 0.85, YF0, zc - 0.035, zc + 0.035, None, WOOD, bev=0.003, lvl=0)
    # taban: uçları kapakların, yanları sac şeridin arkasında
    boxr(H.Drop(g, (0, 0, 1), (0, 0, -1), (1, 0, 0), (-1, 0, 0)), -XB, XB, YF0, YBED, ZBR, ZBF, None, WOOD, lvl=0)
    for s in (1, -1):
        flat(g, rect(ZBR, YF0 - 0.002, ZBF, YBED + 0.002), 'zy', s * XB, 0.004, s, None, PAINT, lvl=0)
        for zz in (-1.45, -0.80, -0.20, 0.30, 0.75):
            H.rv(g, (s * (XB + 0.004), (YF0 + YBED) / 2, zz), (s, 0, 0), 0.006, lvl=2)
    # U cıvatalar: kirişin altındaki levhadan kalasın üstündeki levhaya
    for s in (1, -1):
        for zz in UBOLTS:
            xa, xb = sorted((s * 0.335, s * 0.45))
            flat(g, rect(xa, zz - 0.022, xb, zz + 0.022), 'xz', 0.640, 0.010, -1, CH, PAINT, lvl=1)
            flat(g, rect(xa, zz - 0.022, xb, zz + 0.022), 'xz', 0.850, 0.008, 1, CH, PAINT, lvl=1)
            for xx in (0.347, 0.438):
                cylp(g, (s * xx, 0.622, zz), (s * xx, 0.872, zz), 0.006, CH, PAINT, n=6, lvl=1)
                H.nut(g, (s * xx, 0.858, zz), (0, 1, 0), 0.016, col=CH, washer=False)
                H.nut(g, (s * xx, 0.630, zz), (0, -1, 0), 0.016, col=CH, washer=False)
    front_board(g)
    rear_board(g)
    side_boards(g)
    tail_lamp(g)


def front_board(g):
    # kapaklar üç ada levha (ince kapalı kutu uzak görünüşte çöküyordu)
    Y.plate3(g, rect(-XB, YF0, XB, YTOP), [], ZBF, ZBF + 0.03, 'xy', None, WOOD, lvl=0, edge_lvl=1)
    for xs in (-0.62, 0.0, 0.62):
        flat(g, rect(xs - 0.02, YF0 + 0.01, xs + 0.02, YTOP - 0.005), 'xy', ZBF, 0.005, -1, None, PAINT, lvl=0, edge_lvl=1)
        for yy in (0.99, 1.21, 1.40):
            H.nut(g, (xs, yy, ZBF - 0.005), (0, 0, -1), 0.016, washer=False)
    for s in (1, -1):
        # köşe sacı (arka yüz ve uç)
        xa, xb = sorted((s * (XB - 0.045), s * XB))
        flat(g, rect(xa, YF0 + 0.005, xb, YTOP - 0.002), 'xy', ZBF, 0.004, -1, None, PAINT, lvl=0, edge_lvl=1)
        flat(g, rect(ZBF - 0.004, YF0 + 0.005, ZBF + 0.03, YTOP - 0.002), 'zy', s * XB, 0.004, s, None, PAINT, lvl=0, edge_lvl=1)
        for yy in (1.00, 1.36):
            H.rv(g, (s * (XB - 0.022), yy, ZBF - 0.004), (0, 0, -1), 0.006, lvl=2)
        stay_top(g, s, ZBF + 0.015)


def rear_board(g):
    zr = ZBR - 0.03
    Y.plate3(g, rect(-XB, 0.918, XB, YTOP), [], zr, ZBR, 'xy', None, WOOD, lvl=0, edge_lvl=1)
    for xs in REAR_STRAPS:
        flat(g, rect(xs - 0.02, 0.93, xs + 0.02, YTOP - 0.005), 'xy', zr, 0.005, -1, None, PAINT, lvl=0, edge_lvl=1)
        for yy in (0.99, 1.21, 1.40):
            H.nut(g, (xs, yy, zr - 0.005), (0, 0, -1), 0.016, washer=False)
        H.rust_at((xs, 0.97, zr - 0.006), 0.010, 0.10)
    for xs in (0.74, 0.0, -0.74):
        hinge(g, (xs, 0.926, zr - 0.012), 'x', 0.011, 0.10, knuckles=3, lvl=1)
        H.rust_at((xs, 0.915, zr - 0.012), 0.012, 0.06)
    for s in (1, -1):
        flat(g, rect(zr - 0.004, 0.925, ZBR, YTOP - 0.002), 'zy', s * XB, 0.004, s, None, PAINT, lvl=0, edge_lvl=1)
        # kilit kancası (yan kapak kalkıkken onu tutar)
        boxr(g, min(s * XB, s * (XB + 0.014)), max(s * XB, s * (XB + 0.014)), 1.33, 1.37, zr + 0.002, ZBR - 0.002, None, PAINT, lvl=1)
        tube(g, [(s * (XB + 0.012), 1.35, ZBR - 0.015), (s * (XB + 0.045), 1.35, ZBR - 0.015), (s * (XB + 0.045), 1.29, ZBR - 0.015),
                 (s * (XB + 0.030), 1.27, ZBR - 0.015)], 0.007, None, PAINT, n=6, lvl=1)
        H.rust_at((s * (XB + 0.045), 1.27, ZBR - 0.015), 0.008, 0.12)
        stay_top(g, s, ZBR - 0.015)


def stay_top(g, s, zc):
    """Gergi çubuğunun üst ucu: kapağın ucundaki göz ve pim; çubuk yatık yan kapağın dış kenarındaki köprüye iner."""
    boxr(g, min(s * XB, s * (XB + 0.012)), max(s * XB, s * (XB + 0.012)), 1.40, 1.445, zc - 0.012, zc + 0.012, None, PAINT, lvl=1)
    cyl(g, (s * (XB + 0.020), 1.425, zc), 0.006, 0.04, 'z', STEEL_C, STEEL, n=8, lvl=2)
    zb = ZBF - 0.03 if zc > 0 else ZBR + 0.03
    top = Vector((s * (XB + 0.020), 1.425, zc))
    bot = Vector((s * 1.445, YSB1 + 0.008, zb))
    cylp(g, top, bot, 0.008, None, PAINT, n=6, lvl=0)
    cyl(g, tuple(top), 0.014, 0.012, 'z', None, PAINT, n=10, lvl=1)
    H.ubar(g, (s * 1.425, YSB1, zb), (s * 1.462, YSB1, zb), (0, 1, 0), 0.016, r=0.005, col=None, cls=PAINT, lvl=1)


def side_boards(g):
    for s in (1, -1):
        for k in range(4):
            x0 = PLANK_X0 + k * PLANK_P
            x1 = x0 + PLANK_W
            Y.plate3(g, rect(min(s * x0, s * x1), ZBR + 0.003, max(s * x0, s * x1), ZBF - 0.003), [], YSB0, YSB1, 'xz', None, WOOD,
                     lvl=0, edge_lvl=1)
        xe = PLANK_X0 + 3 * PLANK_P + PLANK_W
        for zh in SIDE_HINGES:
            hinge(g, (s * 0.981, 0.937, zh), 'z', 0.010, 0.10, knuckles=3, lvl=1)
            H.rust_at((s * 0.981, 0.925, zh), 0.010, 0.05)
            flat(g, rect(min(s * 0.99, s * (xe - 0.005)), zh - 0.025, max(s * 0.99, s * (xe - 0.005)), zh + 0.025), 'xz', YSB0, 0.005, -1,
                 None, PAINT, lvl=1)
            for k in range(4):
                xc = PLANK_X0 + k * PLANK_P + PLANK_W / 2
                H.rv(g, (s * xc, YSB1, zh), (0, 1, 0), 0.007, lvl=2)
        # kapağın uçlarında kilit kancaları (kapak kalkıkken ön ve arka kapağın köşesine takılır); yatıkken sarkar
        for zc in (ZBR + 0.05, ZBF - 0.05):
            boxr(g, min(s * (xe - 0.03), s * xe), max(s * (xe - 0.03), s * xe), YSB0 - 0.012, YSB0, zc - 0.02, zc + 0.02, None, PAINT, lvl=1)
            tube(g, [(s * (xe - 0.012), YSB0 - 0.006, zc), (s * (xe + 0.006), YSB0 - 0.03, zc), (s * (xe + 0.006), YSB0 - 0.075, zc),
                     (s * (xe - 0.006), YSB0 - 0.09, zc)], 0.006, None, PAINT, n=6, lvl=1)


def tail_lamp(g):
    """Arka lamba (sol arkada, arka enine kalasın altından askılı)."""
    pts = [(0.70, 0.848, -1.64), (0.70, 0.848, -1.735), (0.70, 0.79, -1.735)]
    sweep(g, pts, [(-0.0025, -0.015), (0.0025, -0.015), (0.0025, 0.015), (-0.0025, 0.015)], CH, PAINT, lvl=1, up=(1, 0, 0))
    H.nut(g, (0.70, 0.848, -1.66), (0, -1, 0), 0.014, col=CH, washer=False)
    lathe(g, (0.70, 0.80, -1.738), (0, 0, -1), [(0.0, -0.001), (0.042, 0.0), (0.046, 0.012), (0.046, 0.042), (0.041, 0.050), (0.0, 0.050)],
          CH, PAINT, n=14, lvl=0)
    lathe(g, (0.70, 0.80, -1.789), (0, 0, -1), [(0.034, -0.002), (0.034, 0.002), (0.026, 0.006), (0.0, 0.007)], RED_LENS, GLASS, n=14, lvl=0)
    torus(g, (0.70, 0.80, -1.789), (0, 0, 1), 0.037, 0.004, CH, PAINT, n=14, m=4, lvl=1)
    H.rust_at((0.70, 0.76, -1.745), 0.010, 0.08)


# ================================================================ yük: cephane sandıkları, sarılı branda
def ammo_crate(g, c, s, ry=0.0, col=CRATE_C):
    """Kitin crate'i gibi (kalaslar, çelik köşe ve bant, ip tutamak) ama kapak gövdeyle tek kapalı parça (H.lid_box): ayrı ince
    kapak uzak görünüşte çöküp altındaki kara pişmiş üst yüzü açıyordu. Köşe demirleri ve bantlar yüzeye yatan sac (lvl 0,
    kenarları lvl 1): altlarındaki yüz kara pişiyor, uzakta düşseler kara şerit kalırdı."""
    sx, sy, sz = s
    hx, hz, w = sx / 2, sz / 2, 0.024
    with g.at(Tr(*c) @ Ry(ry)):
        prof = [(-hz, 0.0), (hz, 0.0), (hz, sy), (-hz, sy)]
        H.lid_box(g, prof, -hx, hx, [(-hx - 0.006, hx + 0.006, -hz - 0.006, hz + 0.006, sy + 0.016)], col, WOOD, P_PLANK, lvl=0,
                  bev=0.004)
        for x in (-1, 1):
            for z in (-1, 1):
                xa, xb = sorted((x * (hx - w), x * hx))
                za, zb = sorted((z * (hz - w), z * hz))
                flat(g, rect(xa, 0.004, xb, sy - 0.003), 'xy', z * hz, 0.003, z, STEEL_C, STEEL, lvl=0, edge_lvl=1)
                flat(g, rect(za, 0.004, zb, sy - 0.003), 'zy', x * hx, 0.003, x, STEEL_C, STEEL, lvl=0, edge_lvl=1)
        for z in (-1, 1):
            for yb in (sy * 0.25, sy * 0.78):
                flat(g, rect(-hx, yb - 0.015, hx, yb + 0.015), 'xy', z * hz, 0.005, z, STEEL_C, STEEL, lvl=0, edge_lvl=1)
        for x in (-1, 1):
            tube(g, [(x * (hx + 0.005), sy * 0.6, -sz * 0.18), (x * (hx + 0.03), sy * 0.52, -sz * 0.1),
                     (x * (hx + 0.03), sy * 0.52, sz * 0.1), (x * (hx + 0.005), sy * 0.6, sz * 0.18)], 0.008, ROPE_C, ROPE, n=6, lvl=2)


def cargo(g):
    for (c, ry) in (((-0.50, YBED, -1.20), 0.10), ((0.0, YBED, -1.40), math.pi / 2), ((0.52, YBED, -1.18), -0.15)):
        ammo_crate(g, c, (0.50, 0.22, 0.34), ry=ry)
    # branda (topun örtüsü) sarılmış, iki iple bağlı; arka sol köşede
    x0, x1, zc, r = 0.30, 0.93, -1.55, 0.105
    prof = []
    for k in range(13):
        t = k / 12
        rr = r * (1.0 + 0.06 * math.sin(t * 17.0) + 0.04 * math.sin(t * 41.0 + 1.0))
        if k == 0 or k == 12:
            rr *= 0.86
        prof.append((rr, x0 + (x1 - x0) * t))
    prof = [(0.0, x0 - 0.012)] + prof + [(0.0, x1 + 0.012)]
    lathe(g, (0.0, YBED + r * 0.88, zc), 'x', prof, CANVAS_C, CANVAS, n=16, M=Sc(1, 0.88, 1), pat=P_WEAVE, lvl=0)
    for xx in (0.44, 0.80):
        torus(g, (xx, YBED + r * 0.88, zc), 'x', r * 1.08, 0.007, ROPE_C, ROPE, n=16, m=5, M=Sc(1, 0.88, 1), lvl=1)


# ================================================================ topun masası, sabit halka ve dişli çember
def table(g):
    a, t = 0.06, 0.006
    for sx in (1, -1):
        for sz in (1, -1):
            prof = [(-sz * pu, -sx * pv) for (pu, pv) in angle_iron(a, t)]
            sweep(g, [(sx * 0.40, 0.96, sz * 0.40), (sx * 0.40, 1.545, sz * 0.40)], prof, None, PAINT, lvl=0)
            xa, xb = sorted((sx * 0.31, sx * 0.43))
            za, zb = sorted((sz * 0.31, sz * 0.43))
            flat(g, rect(xa, za, xb, zb), 'xz', YBED, 0.010, 1, None, PAINT, lvl=0)
            for (px, pz) in ((0.325, 0.325), (0.325, 0.415), (0.415, 0.325), (0.415, 0.415)):
                H.nut(g, (sx * px, YBED + 0.010, sz * pz), (0, 1, 0), 0.018, washer=False)
            H.weld(g, [(sx * 0.40, YBED + 0.012, sz * 0.34), (sx * 0.40, YBED + 0.012, sz * 0.40), (sx * 0.34, YBED + 0.012, sz * 0.40)], lvl=2)
    # çapraz bağlar: dört yüzde X (ön ve arkada z ±0,40'ın dışında, yanlarda x ±0,40'ın dışında)
    for s in (1, -1):
        for (k, (p0, p1)) in enumerate((((-0.37, 1.00), (0.37, 1.50)), ((0.37, 1.00), (-0.37, 1.50)))):
            a0 = 0.400 + 0.006 * k
            lo, hi = (a0, a0 + 0.006) if s > 0 else (-a0 - 0.006, -a0)
            diag(g, 'xy', p0, p1, 0.04, lo, hi, lvl=0)
            diag(g, 'zy', p0, p1, 0.04, lo, hi, lvl=0)
        for (u, v) in ((-0.37, 1.00), (0.37, 1.00), (-0.37, 1.50), (0.37, 1.50), (0.0, 1.25)):
            H.rv(g, (u, v, s * 0.413), (0, 0, s), 0.007, lvl=2)
            H.rv(g, (s * 0.413, v, u), (s, 0, 0), 0.007, lvl=2)
    # üst levha (sekizgen), sabit halka, iç dişli çember, orta yatak
    octo = [(0.65 * math.cos(k * math.pi / 4), 0.65 * math.sin(k * math.pi / 4)) for k in range(8)]
    Y.plate3(g, octo, [], 1.545, 1.56, 'xz', None, PAINT, lvl=0)
    lathe(H.Drop(g, (0, -1, 0)), (0, 0, 0), 'y', [(0.575, 1.56), (0.60, 1.56), (0.60, 1.597), (0.575, 1.597)], None, PAINT, n=64, closed=True, lvl=0)
    with g.lvl(2):
        gear_ring(g, (0.0, 1.58, 0.0), 'y', 0.536, 0.03, 96, 0.012, col=STEEL_C, cls=STEEL, inner=0.575, outward=False)
    cyl(H.Drop(g, (0, -1, 0)), (0.0, 1.578, 0.0), 0.10, 0.036, 'y', None, PAINT, n=20, lvl=1)
    for k in range(8):
        a = math.pi * k / 4
        H.nut(g, (0.625 * math.cos(a), 1.56, 0.625 * math.sin(a)), (0, 1, 0), 0.016, washer=False)
    for k in range(6):
        a = 2 * math.pi * (k + 0.3) / 6
        g.oil.append(((0.55 * math.cos(a), 1.575, 0.55 * math.sin(a)), 0.09))
