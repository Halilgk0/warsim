# GAZ-MM (gazmm): metal kabin (1934 sonrası): yan levhalar ve önden menteşeli kapılar (camları inik), kapı altı sacı, arka
# duvar ve küçük arka cam, üstten menteşeli ön cam, siperli tavan (ortası koyu suni deri), yağmur olukları, sol ayna, tek
# silecek (sol üst); içeride ahşap taban, tek parça sedir, gösterge tablosu, direksiyon, vites ve el freni kolları, pedallar.
# Tavanın ortasında namlu desteği (çatal; w1 fotoğrafı): namlu −8°'de desteğe oturur.
import math
import bmesh
from toplar_kit import *
import _btr152 as H
import _gazmm_y as Y
from _gazmm_y import CAB_FLOOR, ROOF_C, MIRROR_C, ZCAB

XC0, XC1 = 0.678, 0.690          # yan levha iç ve dış yüzü
ZW0, ZW1 = 1.860, 1.875          # ön cam çerçevesi
ZCR = 1.42                       # namlu desteği


def roof_y(x, z):
    y = 1.88 + 0.07 * (1 - (x / 0.715) ** 2)
    if z > 1.865:
        y -= 0.12 * ((z - 1.865) / 0.145) ** 1.3
    return y


def side_outline():
    out = [(1.00, 0.67), (1.04, 0.67), (1.04, 1.805), (1.84, 1.805), (1.84, 0.67), (1.865, 0.67), (1.865, 1.88), (1.04, 1.88)]
    for k in range(5):
        a = math.pi / 2 + math.pi / 2 * k / 4
        out.append((1.04 + 0.04 * math.cos(a), 1.84 + 0.04 * math.sin(a)))
    return out


def cab(g):
    for s in (1, -1):
        a0, a1 = (XC0, XC1) if s > 0 else (-XC1, -XC0)
        Y.plate3(g, side_outline(), [], a0, a1, 'zy', None, PAINT, lvl=0, edge_lvl=1)
        Y.plate3(g, [(1.00, 0.49), (1.865, 0.49), (1.865, 0.67), (1.00, 0.67)], [], a0, a1, 'zy', None, PAINT, lvl=0, edge_lvl=1)
        d0, d1 = (a0 - 0.001, a1 + 0.002) if s > 0 else (a0 - 0.002, a1 + 0.001)
        Y.plate3(g, [(1.044, 0.672), (1.836, 0.672), (1.836, 1.801), (1.044, 1.801)], [rrect(1.10, 1.38, 1.79, 1.78, 0.03, n=3)],
                 d0, d1, 'zy', None, PAINT, lvl=0, edge_lvl=1)
        # kapı pervazı: kapı aralığının arkasında dışa bakan çerçeve (uzak görünüşte aralığın kenarları düşünce arkası boş kalıyordu)
        xj = s * (XC0 - 0.004)
        bm = bmesh.new()
        H.holed(bm, {}, [Y.pl3('zy', p, xj) for p in ((1.025, 0.66), (1.855, 0.66), (1.855, 1.815), (1.025, 1.815))],
                [[Y.pl3('zy', p, xj) for p in ((1.06, 0.685), (1.82, 0.685), (1.82, 1.79), (1.06, 1.79))]], (s, 0, 0))
        g.put(bm, None, PAINT, None, lvl=0)
        xo = s * (XC1 + 0.002)
        for yy in (0.98, 1.58):
            hinge(g, (xo + s * 0.006, yy, 1.842), 'y', 0.010, 0.09, knuckles=3, lvl=1)
            H.rust_at((xo, yy - 0.05, 1.842), 0.008, 0.16)
        Y.bead(g, (xo, 1.34, 1.06), (xo, 1.34, 1.82), (s, 0, 0), 0.007, lvl=1)
        cylp(g, (xo, 1.30, 1.075), (xo + s * 0.024, 1.30, 1.075), 0.006, STEEL_C, STEEL, n=6, lvl=2)
        cylp(g, (xo + s * 0.024, 1.30, 1.072), (xo + s * 0.024, 1.30, 1.135), 0.007, STEEL_C, STEEL, n=6, lvl=1, pat=H.P_WORN)
        tube(g, [(s * 0.708, roof_y(0.708, z) - 0.012, z) for z in (0.98, 1.30, 1.60, 1.86)], 0.006, None, PAINT, n=6, lvl=1)
    top = [(x, 1.865 + 0.07 * (1 - (x / 0.715) ** 2)) for x in [0.69 - 1.38 * k / 12 for k in range(13)]]
    Y.plate3(g, [(-0.69, 0.67), (0.69, 0.67)] + top, [rrect(-0.30, 1.55, 0.30, 1.78, 0.04, n=3)], 0.988, ZCAB, 'xy', None, PAINT, lvl=0,
             edge_lvl=1)
    Y.quad(g, [(-0.30, 1.55, 0.994), (0.30, 1.55, 0.994), (0.30, 1.78, 0.994), (-0.30, 1.78, 0.994)], (0, 0, -1), GLASS_C, GLASS, lvl=0)
    for xx in (-0.55, 0.55):
        H.rust_at((xx, 0.70, 0.987), 0.012, 0.12)
    # ön cam, tavan, iç ve namlu desteği gazmm.build'de ayrı çağrılır (burada da çağrılınca iki kez kuruluyordu: üst üste
    # binen kopyalar kara pişiyordu)


def windscreen(g):
    top = [(x, roof_y(x, 1.86) - 0.015) for x in [0.69 - 1.38 * k / 12 for k in range(13)]]
    Y.plate3(g, [(-0.69, 1.33), (0.69, 1.33)] + top, [rrect(-0.585, 1.36, 0.585, 1.80, 0.035, n=3)], ZW0, ZW1, 'xy', None, PAINT, lvl=0,
             edge_lvl=1)
    Y.quad(g, [(-0.585, 1.36, 1.8675), (0.585, 1.36, 1.8675), (0.585, 1.80, 1.8675), (-0.585, 1.80, 1.8675)], (0, 0, 1), GLASS_C, GLASS,
           lvl=0)
    for xx in (-0.58, 0.58):
        cyl(g, (xx, 1.877, 1.845), 0.008, 0.08, 'x', None, PAINT, n=8, lvl=1)
        tube(g, [(xx, 1.40, ZW1 + 0.002), (xx * 1.01, 1.38, ZW1 + 0.03), (xx * 1.01, 1.36, ZW1 + 0.02)], 0.004, STEEL_C, STEEL, n=5, lvl=2)
    # silecek: sol üst köşede mil ve motor
    box(g, (0.40, 1.855, ZW0 - 0.03), (0.07, 0.05, 0.05), None, PAINT, bev=0.006, lvl=1)
    cyl(g, (0.40, 1.83, ZW1 + 0.006), 0.008, 0.012, 'z', STEEL_C, STEEL, n=8, lvl=1)
    cylp(g, (0.40, 1.83, ZW1 + 0.011), (0.33, 1.64, ZW1 + 0.011), 0.004, STEEL_C, STEEL, n=5, lvl=1)
    box(g, (0.33, 1.64, ZW1 + 0.004), (0.18, 0.012, 0.006), 0x1A1A19, RUBBER, M=Rz(0.35), lvl=1)
    # sol ayna
    tube(g, [(0.69, 1.75, 1.86), (0.78, 1.77, 1.88), (0.86, 1.78, 1.90)], 0.007, STEEL_C, STEEL, n=6, lvl=1)
    cyl(g, (0.88, 1.78, 1.90), 0.06, 0.02, 'z', None, PAINT, n=16, lvl=1)
    cyl(g, (0.88, 1.78, 1.889), 0.054, 0.002, 'z', MIRROR_C, GLASS, n=16, lvl=1)


XR = (-0.715, -0.60, -0.46, -0.345, -0.23, -0.115, 0.0, 0.115, 0.23, 0.345, 0.46, 0.60, 0.715)
ZL = tuple(1.10 + 0.68 * i / 7 for i in range(8))


def roof(g):
    """Boyalı sac çerçeve (ortası delik) ve deliği dolduran suni deri: ikisi aynı yüzeyde, sınırları ortak, iç yüzleri tavan
    astarı. Eskiden deri sacın 4 mm üstündeydi: altında kalan sac kara pişiyor, uzak görünüşte seyrelen derinin kirişi bombenin
    altına inince o kara sac görünüyordu."""
    zs = [0.975, 1.04] + list(ZL) + [1.865] + [1.865 + 0.145 * k / 5 for k in range(1, 6)]
    rows = [[(x, roof_y(x, z), z) for x in XR] for z in zs]
    i0, i1 = zs.index(ZL[0]), zs.index(ZL[-1])
    j0, j1 = XR.index(-0.46), XR.index(0.46)
    Y.sheet(g, rows, lambda p: (0.0, 1.0, 0.0), t=0.02, lvl=0, edges=(True, True, True, True), edge_lvl=0, liner_lvl=1,
            skip=lambda i, j: i0 <= i < i1 and j0 <= j < j1)
    # ortadaki suni deri kaplama (deliği doldurur) ve kenar şeridi
    xi = XR[j0:j1 + 1]
    zi = ZL
    rows = [[(x, roof_y(x, z), z) for x in xi] for z in zi]
    Y.sheet(g, rows, lambda p: (0.0, 1.0, 0.0), t=0.02, col=ROOF_C, cls=CANVAS, lvl=0, edges=(False, False, False, False),
            liner_lvl=1)
    ring = [(x, zi[0]) for x in xi] + [(0.46, z) for z in zi[1:]] + [(x, zi[-1]) for x in reversed(xi[:-1])] + \
        [(-0.46, z) for z in reversed(zi[1:-1])]
    ring.append(ring[0])
    tube(g, [(x, roof_y(x, z) + 0.005, z) for (x, z) in ring], 0.005, None, PAINT, n=5, lvl=1, caps=False)


def interior(g):
    # taban, ayak tahtası ve torpido iç yüzü açık kenarlı düz yüzler, uzak görünüşte de kalır (eskiden hepsi 1. düzeydeydi:
    # uzaktan kapı camından kabinin içinden yere bakılıyordu)
    Y.quad(g, [(-0.676, 0.81, ZCAB), (0.676, 0.81, ZCAB), (0.676, 0.81, 1.62), (-0.676, 0.81, 1.62)], (0, 1, 0), CAB_FLOOR, WOOD, lvl=0)
    Y.quad(g, [(-0.676, 0.81, 1.62), (0.676, 0.81, 1.62), (0.676, 1.10, 1.855), (-0.676, 1.10, 1.855)], (0, 0.6, -0.8), None, PAINT, lvl=0)
    Y.quad(g, [(-0.676, 1.10, 1.855), (0.676, 1.10, 1.855), (0.676, 1.345, 1.855), (-0.676, 1.345, 1.855)], (0, 0, -1), None, PAINT, lvl=0)
    with g.lvl(1):
        box(g, (0.0, 1.035, 1.265), (1.24, 0.17, 0.37), H.LEATHER_SEAT, LEATHER, bev=0.02)
        box(g, (0.0, 1.335, 1.08), (1.24, 0.43, 0.09), H.LEATHER_SEAT, LEATHER, bev=0.02, M=Rx(-0.12))
        box(g, (0.0, 0.88, 1.265), (1.24, 0.14, 0.36), None, PAINT, bev=0.006)
        box(g, (0.30, 1.25, 1.852), (0.36, 0.12, 0.006), 0x242523, PAINT, bev=0.002)
        handwheel(g, (0.34, 1.35, 1.55), (-0.112, 0.624, -0.774), 0.215, spokes=3, rim=0.011, hub=0.03, handle=False, col=BLACK_C, cls=BLACK)
        cylp(g, (0.34, 1.35, 1.55), (0.385, 1.10, 1.86), 0.020, BLACK_C, BLACK, n=10)
        lever(g, (0.03, 0.81, 1.66), (0.0, 1.30, 1.52), 0.008, knob=0.02, col=STEEL_C, cls=STEEL, knob_col=BLACK_C)
        lever(g, (0.16, 0.81, 1.62), (0.15, 1.18, 1.55), 0.009, knob=None, col=STEEL_C, cls=STEEL)
    for k, xx in enumerate((0.22, 0.30, 0.40)):
        gauge(g, (xx, 1.25, 1.848), (0, 0, -1), (0, 1, 0), 0.03 if k != 1 else 0.04, lvl=2)
    with g.lvl(2):
        for (xx, yy, zz) in ((0.43, 0.95, 1.70), (0.34, 0.95, 1.70), (0.20, 0.93, 1.72)):
            cylp(g, (xx, 0.81, zz + 0.06), (xx, yy, zz), 0.008, STEEL_C, STEEL, n=6)
            box(g, (xx, yy, zz - 0.01), (0.05, 0.07, 0.01), RUBBER_C, RUBBER, M=Rx(0.6))


def crutch(g):
    """Namlu desteği: tavanı saran lama (iki ucu yağmur oluğunun altına kıvrık, kelepçeli), taban levhası, kısa direk, lastik
    yastıklı oturak ve çatal. Yürüyüşte namlu −8°'de buna oturur."""
    z = ZCR
    pts = []
    for k in range(15):
        x = -0.715 + 1.43 * k / 14
        pts.append((x, roof_y(x, z) + 0.004, z))      # deri tavanla aynı yüzeyde: lama baştan başa aynı yükseklikte
    ye = roof_y(0.715, z)
    pts = [(-0.722, ye - 0.035, z), (-0.722, ye - 0.005, z)] + pts + [(0.722, ye - 0.005, z), (0.722, ye - 0.035, z)]
    sweep(g, pts, [(-0.025, -0.003), (0.025, -0.003), (0.025, 0.003), (-0.025, 0.003)], None, PAINT, lvl=0)
    for s in (1, -1):
        box(g, (s * 0.712, ye - 0.030, z), (0.016, 0.018, 0.05), None, PAINT, bev=0.002, lvl=1)
        H.nut(g, (s * 0.725, ye - 0.030, z), (s, 0, 0), 0.014, washer=False)
        H.rust_at((s * 0.723, ye - 0.04, z), 0.008, 0.14)
    yb = roof_y(0.0, z) + 0.007                     # taban levhası lamanın üstünde
    box(g, (0.0, yb + 0.004, z), (0.14, 0.008, 0.08), None, PAINT, bev=0.002, lvl=0)
    cylp(g, (0.0, yb + 0.008, z), (0.0, 2.02, z), 0.022, None, PAINT, n=12, lvl=0)
    boxr(g, -0.06, 0.06, 2.02, 2.029, z - 0.035, z + 0.035, None, PAINT, bev=0.002, lvl=0)
    boxr(g, -0.034, 0.034, 2.029, 2.035, z - 0.03, z + 0.03, RUBBER_C, RUBBER, bev=0.002, lvl=1)
    for s in (1, -1):
        a0, a1 = (0.040, 0.050) if s > 0 else (-0.050, -0.040)
        boxr(g, a0, a1, 2.02, 2.10, z - 0.02, z + 0.02, None, PAINT, bev=0.002, lvl=0)
        H.nut(g, (s * 0.05, yb + 0.008, z + 0.028), (0, 1, 0), 0.012, washer=False)
        H.weld(g, [(s * 0.022, yb + 0.010, z), (s * 0.022, yb + 0.03, z)], r=0.004, lvl=2)
