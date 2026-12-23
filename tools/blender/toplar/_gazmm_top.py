# GAZ-MM + 72-K (gazmm): topun dönen kısmı (yaw).
# Belgelenen (ru.wiki, müze fotoğrafları c1/c6/c7/c9): kabartmalı yuvarlak tabla ve kenar dudağı, iki yanak (solda dişli yaya
# bakan pencere), nişan mekanizmaları SAĞDA (eğik yükseliş çarkı, dike yakın dönüş çarkı), arkada iki saç oturak ve
# arkalıkları, arkada dik nişangâh sütunu, çekme tipli denge düzeni. Kamyondaki kurulumun ayrıntısı belgesiz: ayak levhası,
# oturak direkleri, mekanizma kutularının ve millerin yolu fotoğraflara göre çıkarım (plan.md). Kabinin önünde: y 1,935'in
# altındaki her şey eksenden en çok 0,96 m (kabinin arka duvarı z 1,00; dönüşte çarpmasın).
import math
from mathutils import Vector
from toplar_kit import *
import _btr152 as H
import _gazmm_y as Y
from _gazmm_y import YT, PITCH, PS

TY, TZ = PITCH[1], PITCH[2]
XC0, XC1 = 0.215, 0.227            # yanak levhası (iç ve dış yüz |x|)
RTT = 0.625                        # tablanın üst levhası
YTB = 1.60                         # tablanın altı
FP = (0.655, 0.955, -172.0, -98.0, 1.615, 1.645)   # ayak levhası: r0, r1, açı0, açı1 (atan2(z, x), derece), y0, y1
YSH, ZSH = 1.737, 0.198            # enine yükseliş mili
XPIN = 0.1075                      # yükseliş pinyonu (dişli yayın düzleminde, sol yanağın içinde)
G_E = (-0.2685, 1.74, 0.20)        # yükseliş dişli kutusu (sağ yanağın dışında)
G_T = (-0.2685, 1.92, 0.41)        # dönüş dişli kutusu
PIN_T = (-0.26, 1.58, 0.4312)      # dönüş pinyonu: sabit iç dişli çemberin içinde (diş uçları arası 1 mm)
EH, EHA = (-0.35, 2.30, -0.44), (0.0, 0.8, -0.6)                 # yükseliş el çarkı (eğik, nişancıya bakar)
TH, THA = (-0.70, 2.32, -0.24), tuple(Vector((-0.10, 0.45, -0.89)).normalized())   # dönüş el çarkı (dike yakın)
SEAT_E = (-0.30, 2.04, -0.86)      # yükseliş nişancısı (nişangâhın arkasında)
SEAT_T = (-0.68, 2.04, -0.56)      # dönüş nişancısı
COLX, COLZ = -0.40, PS[2]          # nişangâh sütunu (mil yatağı nişangâh ekseninde)
STRUT_A = 1.72                     # denge sütunlarının alt gözü (y)
STRUT_X = 0.17


# ================================================================ yardımcılar
def arc_pts(r, a0, a1, n, cx=0.0, cy=0.0):
    return [(cx + r * math.cos(a0 + (a1 - a0) * k / n), cy + r * math.sin(a0 + (a1 - a0) * k / n)) for k in range(n + 1)]


def strip3(g, pa, pb, d, t, out, col=None, cls=PAINT, lvl=1):
    """pa→pb kenarından d kadar uzanan ince şerit; kalınlık t (out'un tersine). Üç ada: iki yüz ve kenarlar."""
    pa, pb, d = Vector(pa), Vector(pb), Vector(d)
    n = (pb - pa).cross(d).normalized()
    if n.dot(Vector(out)) < 0:
        n = -n
    A = [pa, pb, pb + d, pa + d]
    B = [p - n * t for p in A]
    H.skin(g, [([tuple(p) for p in A], tuple(n))], col, cls, lvl=lvl)
    H.skin(g, [([tuple(p) for p in B], tuple(-n))], col, cls, lvl=lvl)
    cen = (A[0] + A[2]) / 2
    H.skin(g, [([tuple(A[i]), tuple(A[(i + 1) % 4]), tuple(B[(i + 1) % 4]), tuple(B[i])], tuple((A[i] + A[(i + 1) % 4]) / 2 - cen))
               for i in range(4)], col, cls, lvl=lvl)


def shaft(g, p0, p1, r=0.013, joints=True):
    """Mil borusu; iki ucunda kardan mafsalı."""
    p0, p1 = Vector(p0), Vector(p1)
    u = (p1 - p0).normalized()
    cylp(g, p0, p1, r, None, PAINT, n=10, lvl=0)
    if joints:
        for (p, k) in ((p0, 1), (p1, -1)):
            q = p + u * (0.06 * k)
            cylp(g, q - u * 0.018, q + u * 0.018, r * 1.7, None, PAINT, n=10, lvl=1)
            H.nut(g, tuple(q + Vector((0, 1, 0)).cross(u).normalized() * r * 1.7), tuple(Vector((0, 1, 0)).cross(u).normalized()),
                  0.010, washer=False)


def cheek_outline():
    a0 = math.atan2(2.18 - TY, 0.4186 - TZ)
    return [(-0.30, YT), (0.56, YT), (0.4186, 2.18)] + arc_pts(0.14, a0, math.pi, 14, TZ, TY)[1:] + [(-0.30, 1.72)]


def window():
    """Sol yanaktaki pencere (dişli yay görünür): muylu çevresinde halka dilimi."""
    pts = []
    for k in range(9):
        f = math.radians(245 + 60 * k / 8)
        pts.append((TZ - 0.47 * math.cos(f), TY + 0.47 * math.sin(f)))
    for k in range(9):
        f = math.radians(305 - 60 * k / 8)
        pts.append((TZ - 0.29 * math.cos(f), TY + 0.29 * math.sin(f)))
    return H.fillet(pts, [0.022 if i in (0, 8, 9, 17) else 0.0 for i in range(18)], n=3)


# ================================================================ tabla, ayak levhası
def turntable(g):
    Y.plate3(g, circle(0, 0, RTT, 56), [], YT - 0.01, YT, 'xz', None, PAINT, lvl=0, pat=P_TREAD, back=False, edge=False)
    lathe(g, (0, 0, 0), 'y', [(RTT, YT), (RTT, YT + 0.03), (0.65, YT + 0.03), (0.65, YTB), (0.0, YTB)], None, PAINT, n=56, lvl=0)
    for k in range(24):
        a = 2 * math.pi * (k + 0.5) / 24
        H.nut(g, (0.605 * math.cos(a), YT, 0.605 * math.sin(a)), (0, 1, 0), 0.016, washer=False)
    # altında kaburgalar (pinyondan ve orta yataktan uzak)
    for k in range(8):
        a = math.radians(22.5 + 45 * k)
        box(H.Drop(g, (0, 1, 0)), (0.285 * math.cos(a), 1.5875, 0.285 * math.sin(a)), (0.35, 0.025, 0.012), None, PAINT, M=Ry(-a), lvl=1)
    for k in range(6):
        a = 2 * math.pi * (k + 0.2) / 6
        g.oil.append(((0.30 * math.cos(a), YT, 0.30 * math.sin(a)), 0.07))


def foot_plate(g):
    """Sağ arkada nişancıların ayak levhası (kabartmalı), altında üç kol tablanın dudağına bağlı."""
    r0, r1, a0, a1, y0, y1 = FP
    A0, A1 = math.radians(a0), math.radians(a1)
    Y.plate3(g, arc_pts(r1, A0, A1, 24) + arc_pts(r0, A1, A0, 24), [], y0, y1, 'xz', None, PAINT, lvl=0, pat=P_TREAD)
    for ad in (-162.0, -135.0, -108.0):
        a = math.radians(ad)
        rc = (0.65 + r1 - 0.02) / 2
        box(H.Drop(g, (0, 1, 0)), (rc * math.cos(a), 1.6025, rc * math.sin(a)), (r1 - 0.02 - 0.65, 0.025, 0.03), None, PAINT, M=Ry(-a), lvl=1)
    for k in range(7):
        a = A0 + (A1 - A0) * (k + 0.5) / 7
        H.nut(g, (0.68 * math.cos(a), y1, 0.68 * math.sin(a)), (0, 1, 0), 0.014, washer=False)


# ================================================================ yanaklar, yataklar, bağlar
def cheeks(g):
    out = cheek_outline()
    win = window()
    for s in (1, -1):
        a0, a1 = (XC0, XC1) if s > 0 else (-XC1, -XC0)
        Y.plate3(g, out, [win] if s > 0 else [], a0, a1, 'zy', None, PAINT, lvl=0)
        # ön ve arka kenarda dışa kıvrık flanş
        for (p, q) in (((0.56, YT), (0.4186, 2.18)), ((TZ - 0.14, TY), (-0.30, 1.72))):
            dz, dy = q[0] - p[0], q[1] - p[1]
            strip3(g, (s * XC1, p[1], p[0]), (s * XC1, q[1], q[0]), (s * 0.022, 0, 0), 0.006, (0, -dz, dy), lvl=1)
        H.weld(g, [(s * (XC1 + 0.004), YT + 0.004, -0.29), (s * (XC1 + 0.004), YT + 0.004, 0.55)], lvl=2)
        H.weld(g, [(s * (XC0 - 0.004), YT + 0.004, -0.29), (s * (XC0 - 0.004), YT + 0.004, 0.55)], lvl=2)
    # pencerenin çevresinde cıvatalar (kapak sacının yeri)
    for k in range(7):
        f = math.radians(250 + 55 * k / 6)
        H.nut(g, (XC1, TY + 0.50 * math.sin(f), TZ - 0.50 * math.cos(f)), (1, 0, 0), 0.014, washer=False)


def bearings(g):
    for s in (1, -1):
        # yatak gövdesi ve kapağı tek döndürme (ayrı ince kapak uzakta çöküp altındaki kara pişmiş yüzü açıyordu); iç ucu yanakta açık
        lathe(g, (s * XC1, TY, TZ), (s, 0, 0), [(0.075, 0.0), (0.075, 0.025), (0.072, 0.028), (0.060, 0.028), (0.060, 0.034),
                                                 (0.058, 0.036), (0.0, 0.036)], None, PAINT, n=24, lvl=0)
        for a in ((45, 135, 225, 315) if s > 0 else (160, 210, 260, 310)):
            r = math.radians(a)
            H.nut(g, (s * 0.255, TY + 0.067 * math.sin(r), TZ + 0.067 * math.cos(r)), (s, 0, 0), 0.012, washer=False)
    grease(g, (0.263, TY + 0.03, TZ - 0.02), (1, 0, 0))
    g.oil.append(((0.26, TY, TZ), 0.06))
    g.oil.append(((-0.26, TY, TZ), 0.06))


def frame_parts(g):
    # ön enine bağ (yanaklar arası) ve arka çapraz borular
    boxr(H.Drop(g, (0, -1, 0)), -XC0, XC0, YT, 1.76, 0.45, 0.51, None, PAINT, bev=0.004, lvl=0)
    for s in (1, -1):
        # yanağın arka kenar flanşına kaynaklı (eskiden yanağın yüzünde kesik uçla bitiyordu)
        p0, p1 = (s * 0.235, YT, -0.53), (s * 0.2449, 1.8122, -0.2128)
        cylp(g, p0, p1, 0.022, None, PAINT, n=12, lvl=0)
        boxr(H.Drop(g, (0, -1, 0)), s * 0.21, s * 0.26, YT, YT + 0.012, -0.56, -0.50, None, PAINT, bev=0.003, lvl=0)
        H.weld(g, [(s * 0.214, YT + 0.014, -0.556), (s * 0.256, YT + 0.014, -0.556)], lvl=2)
    # denge sütunlarının alt gözleri: iki kulak levhası, pim başları
    lug = Y.hull2(circle(TZ, STRUT_A, 0.016, 12) + [(0.24, YT), (0.32, YT)])
    for s in (1, -1):
        for (xa, xb) in ((0.143, 0.1495), (0.1905, 0.197)):
            a0, a1 = sorted((s * xa, s * xb))
            Y.plate3(g, lug, [], a0, a1, 'zy', None, PAINT, lvl=0)
        H.nut(g, (s * 0.197, STRUT_A, TZ), (s, 0, 0), 0.016, washer=False, lvl=1)
        H.nut(g, (s * 0.143, STRUT_A, TZ), (-s, 0, 0), 0.016, washer=False, lvl=1)


# ================================================================ nişan mekanizmaları (sağ)
def gearbox(g, c, s=(0.083, 0.10, 0.10)):
    x, y, z = c
    box(g, c, s, None, PAINT, bev=0.008, lvl=0)
    xo = x - s[0] / 2
    for (dy, dz) in ((-0.035, -0.035), (-0.035, 0.035), (0.035, -0.035), (0.035, 0.035)):
        H.nut(g, (xo, y + dy, z + dz), (-1, 0, 0), 0.012, washer=False)
    cyl(g, (xo - 0.004, y, z), 0.028, 0.008, 'x', None, PAINT, n=16, lvl=1)
    tag(g, (x, y + s[1] / 2, z), (0, 1, 0), (0, 0, 1), 0.04, 0.025, lvl=2)


def drives(g):
    # yükseliş: eğik el çarkı → konik dişli kutusu → kardanlı mil → sağ yanaktaki kutu → enine mil → sol pinyon
    for (c, ax, R) in ((EH, EHA, 0.12), (TH, THA, 0.15)):
        c, a = Vector(c), Vector(ax)
        handwheel(g, tuple(c), tuple(a), R, spokes=4, lvl=0)
        bev = c - a * 0.08
        box(g, tuple(bev), (0.07, 0.06, 0.07), None, PAINT, bev=0.006, lvl=0)
        cylp(g, c - a * 0.017, bev + a * 0.03, 0.012, STEEL_C, STEEL, n=8, lvl=1)
        H.nut(g, tuple(bev + Vector((0, 0.03, 0))), (0, 1, 0), 0.012, washer=False)
        g.oil.append((tuple(bev), 0.05))
    eb = Vector(EH) - Vector(EHA) * 0.08
    tb = Vector(TH) - Vector(THA) * 0.08
    shaft(g, eb + Vector((0.0, -0.03, 0.03)), (G_E[0], G_E[1] + 0.05, G_E[2] - 0.03))
    shaft(g, tb + Vector((0.035, -0.02, 0.02)), (G_T[0] - 0.01, G_T[1], G_T[2] - 0.05))
    gearbox(g, G_E)
    gearbox(g, G_T)
    # enine yükseliş mili: sağ kutudan yanağı geçip alttan sol pinyona
    cylp(g, (G_E[0] + 0.0415, YSH, ZSH), (0.118, YSH, ZSH), 0.012, STEEL_C, STEEL, n=10, lvl=0)
    cyl(g, (-0.221, YSH, ZSH), 0.026, 0.024, 'x', None, PAINT, n=14, lvl=0)
    with g.lvl(1):
        gear_ring(g, (XPIN, YSH, ZSH), 'x', 0.030, 0.015, 12, 0.008, inner=0.012)
    ped = Y.hull2(circle(ZSH, YSH, 0.03, 12) + [(ZSH - 0.04, YT), (ZSH + 0.04, YT)])
    Y.plate3(g, ped, [], 0.118, 0.128, 'zy', None, PAINT, lvl=0)
    cyl(g, (0.123, YSH, ZSH), 0.022, 0.012, 'x', None, PAINT, n=14, lvl=1)
    # dönüş: kutudan aşağı dik mil, tablanın göbeğinden geçip altta pinyon (sabit iç dişliyle)
    x, _, z = PIN_T
    cylp(g, (x, G_T[1] - 0.05, z), (x, YT, z), 0.014, STEEL_C, STEEL, n=10, lvl=0)
    cyl(g, (x, YT + 0.008, z), 0.032, 0.02, 'y', None, PAINT, n=14, lvl=0)
    cylp(g, (x, YTB, z), (x, PIN_T[1] + 0.012, z), 0.012, STEEL_C, STEEL, n=10, lvl=1)
    with g.lvl(2):
        gear_ring(g, PIN_T, 'y', 0.031, 0.03, 9, 0.006, inner=0.012)


# ================================================================ oturaklar, nişangâh sütunu
def seats(g):
    y1 = FP[5]
    for c in (SEAT_E, SEAT_T):
        x, y, z = c
        seat(g, c, yaw=0.0, w=0.34, d=0.30, back=0.26, lvl=0)
        box(g, (x, y - 0.024, z), (0.10, 0.02, 0.10), None, PAINT, bev=0.003, lvl=0)
        cylp(g, (x, y - 0.034, z), (x, y1, z), 0.022, None, PAINT, n=12, lvl=0)
        cyl(g, (x, y1 + 0.006, z), 0.045, 0.012, 'y', None, PAINT, n=14, lvl=0)
        for k in range(4):
            a = math.pi / 4 + k * math.pi / 2
            H.nut(g, (x + 0.034 * math.cos(a), y1 + 0.012, z + 0.034 * math.sin(a)), (0, 1, 0), 0.012, washer=False)
        # eksene doğru çapraz dayanak (ayak levhasının iç kenarına)
        d = Vector((-x, 0.0, -z)).normalized()
        q = Vector((x, y1, z)) + d * (0.21 if c is SEAT_E else 0.18)
        cylp(g, (x, 1.80, z), tuple(q), 0.012, None, PAINT, n=8, lvl=0)
        H.weld(g, [(x + d.x * 0.02, 1.80, z + d.z * 0.02), (x + d.x * 0.02, 1.83, z + d.z * 0.02)], lvl=2)


def column(g):
    x, z = COLX, COLZ
    y1 = FP[5]
    cylp(g, (x, y1, z), (x, 2.668, z), 0.030, None, PAINT, n=14, lvl=0)
    cyl(g, (x, y1 + 0.006, z), 0.055, 0.012, 'y', None, PAINT, n=16, lvl=0)
    for k in range(4):
        a = k * math.pi / 2
        H.nut(g, (x + 0.043 * math.cos(a), y1 + 0.012, z + 0.043 * math.sin(a)), (0, 1, 0), 0.012, washer=False)
    cyl(g, (x, 2.12, z), 0.036, 0.05, 'y', None, PAINT, n=14, lvl=1)
    H.nut(g, (x - 0.036, 2.12, z), (-1, 0, 0), 0.012, washer=False)
    # tepede yatak gövdesi: nişangâh mili x boyunca
    box(g, (x, 2.684, z), (0.044, 0.036, 0.05), None, PAINT, bev=0.003, lvl=0)
    cyl(g, (x, PS[1], z), 0.030, 0.044, 'x', None, PAINT, n=16, bev=0.002, lvl=0)
    cyl(g, (x - 0.023, PS[1], z), 0.020, 0.004, 'x', STEEL_C, STEEL, n=12, lvl=1)
    # sağ arka çapraz boruya dayanak
    cylp(g, (x, 2.05, z), (-0.2448, 1.811, -0.215), 0.013, None, PAINT, n=8, lvl=0)
    cyl(g, (x, 2.05, z), 0.034, 0.03, 'y', None, PAINT, n=12, lvl=1)


def yaw(g):
    turntable(g)
    foot_plate(g)
    cheeks(g)
    bearings(g)
    frame_parts(g)
    drives(g)
    seats(g)
    column(g)
