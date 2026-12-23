# BTR-152 zırhlı gövdesi, şasisi, yürüyen takımı, ortak yardımcılar ve boya kancası (2026-12-22/23).
# btr152a (ZTPU-2) ve btr152d (ZTPU-4) bunu içe aktarır (`import _btr152 as H`), gövdeyi `H.vehicle(g, H.Spec(...))` ile
# 'base' parçasına kurar, boyada `H.paint_common(P, S, TIPS)` çağırır.
# Kaynaklar: Kochnev "Автомобили Советской Армии 1946–1991" (BTR-152: 6550 × 2320 × 2000 mm, iz 1660 mm, 9.00-20 lastik,
# ZIS-123 110 bg), the-blueprints 15784 / 87446 çizimleri (yandan ölçek 336,3 px/m: teker çapı 1,056 m, ön–orta aks 3,235 m,
# orta–arka 1,106 m, gövde üstü 2,02 m; V1 üstten, önden, arkadan), Kubinka ZTPU-2 fotoğrafları (Commons "BTR-152 (ZPTU-4) at
# Kubinka pic1" ve "0695", paris33 2006), Yakubov gezisi (net-maquettes, 72 kare). Plan ve ölçüler: cikti/btr152a/plan.md.
# Eksenler (m): x yan (+x aracın SOLU), y yukarı, z ileri; köken top kaidesinin dönüş ekseni: ön aks z = +2,25.
# Gövde levhaları tek yüzlü dış kabuk + ayrı iç astar (aa76 dersleri: kapalı ince levha seyreltmede çöker), açık üst
# kenarlarda levha kalınlığında kenar şeridi. Kapılar levhada açılan deliğe oturur (arkasında gizli yüz yok).
import math
import os
import numpy as np
import bmesh
from mathutils import Vector, Matrix
from mathutils.geometry import tessellate_polygon
from toplar_kit import *

# ---------------------------------------------------------------- ana ölçüler (m)
W, YB, YW, YT, YK = 1.10, 0.618, 1.252, 2.022, 1.45   # yan levha yarı eni, alt kenar, bel, üst kenar, kabin bel kırımı
Z0, ZF, ZR1, ZR = 0.308, -0.896, -1.877, -3.073        # kabin/bölme sınırı, ön pah sonu, arka pah başı, arka levha
XT0, XTR = 0.76, 0.815                                  # üst kenarın yarı eni: Z0'da, arka levhada
ZC = 1.30                                               # kabin ön levhası (motor bölmesinin arka duvarı)
YWS, YWT = 1.57, 1.986                                  # ön cam altı (z = ZC) ve üstü
ZWT = ZC - (YWT - YWS) * 0.335 / 0.416                  # ön cam üst kenarı (0,965)
YRB, YSK = 0.81, 0.93                                   # arka levhanın altı; arka tekerler üstünde yan etek altı
T = 0.010                                               # görünen levha kalınlığı (yanlar 6–10,8 mm)
CFL, FL = 0.88, 0.95                                    # kabin ve asker bölmesi tabanı
ZA = (2.25, -0.985, -2.091)                             # aks z'leri
ZBOG = -1.538                                           # arka boji mafsalı
XRAIL, YR0, YR1 = 0.44, 0.74, 0.92                      # şasi kirişleri
DOOR = (0.372, 1.115, 0.875, 1.81)                      # sürücü kapısı: arka ve ön kenar z, alt ve üst y
RDX, RDY = 0.52, 0.87                                   # arka kapı yarı eni ve alt kenarı
XS = 1.16                                               # basamak dış kenarı (araç eni 2,32 m)

# Renkler
CHASSIS = 0x1E1F1C    # şasi, akslar, yaylar, şaftlar, egzoz: siyah boyalı (ZIS şasisi; plan.md)
DARK = 0x2A2C2B       # iç koyu (kauçuk conta, delik dibi, teker yuvası)
RED_LENS, AMBER = 0x8A1A12, 0xB06A1A
EXT_RED = 0x8C2A20    # yangın söndürücü
LEATHER_SEAT = 0x3E3A2E
DUST_C, MUD_C = 0x8E836C, 0x4A3F31
P_DIMPLE, P_WORN = 9, 10   # kendi desenlerimiz (boya kancasında): kabartmalı basamak sacı, elle aşınmış boya
_DENE = set(os.environ.get('BTR_DENE', '').split(','))   # geçici UV denemesi (nolug, nonut, noweld); pişirmede boş


class Spec:
    """Aracın değişen yanları (btr152d başka gövdeyle kurulursa buradan)."""
    def __init__(self, **k):
        self.R = 0.52          # lastik dış yarıçapı (9.00-20: 1.040–1.056 m)
        self.TW = 0.235        # lastik kesit eni
        self.RIM = 0.254       # jant yarıçapı (20")
        self.TRACK = 1.66      # iz (ön ve arka)
        self.TRACK_R = None    # arka iz (ayrıysa)
        self.ctis = False      # BTR-152V: lastik basıncı boruları
        self.winch = False     # BTR-152V: ön vinç
        self.cage = False      # far önünde tel kafes ve solda karartma farı (btr152d: Kubinka, Fotoal'bom 49); yoksa dökme ızgara
        self.flaps = 'up'      # ön cam zırh kapakları: 'up' kalkık (btr152a), 'down' kapalı (btr152d fotoğrafları)
        self.__dict__.update(k)
        if self.TRACK_R is None:
            self.TRACK_R = self.TRACK


# ================================================================ geometri yardımcıları
def mx(p):
    return (-p[0], p[1], p[2])


def key(p):
    return (round(p[0], 4), round(p[1], 4), round(p[2], 4))


def addf(bm, vmap, pts, hint):
    vs = []
    for p in pts:
        k = key(p)
        v = vmap.get(k)
        if v is None:
            v = vmap[k] = bm.verts.new(Vector(p))
        if v in vs:
            continue
        vs.append(v)
    if len(vs) < 3:
        return None
    try:
        f = bm.faces.new(vs)
    except ValueError:
        return None
    f.normal_update()
    if hint is not None and f.normal.dot(Vector(hint)) < 0:
        f.normal_flip()
    return f


def skin(g, polys, col=None, cls=PAINT, pat=None, lvl=None):
    """Çokgen listesi [(noktalar, istenen normal)] tek ada olarak (ortak köşeler birleşir)."""
    bm = bmesh.new()
    vmap = {}
    for pts, hint in polys:
        addf(bm, vmap, pts, hint)
    g.put(bm, col, cls, pat, lvl=lvl)


def holed(bm, vmap, outer, holes, hint):
    """Delikli düzlem çokgen (3B noktalar): düzlemde üçgenlenir."""
    n = Vector(hint).normalized()
    u = n.orthogonal().normalized()
    v = n.cross(u)
    loops = [list(outer)] + [list(h) for h in holes]
    flat = [[Vector((Vector(p).dot(u), Vector(p).dot(v), 0.0)) for p in lp] for lp in loops]
    tris = tessellate_polygon(flat)
    allp = [p for lp in loops for p in lp]
    for t in tris:
        addf(bm, vmap, [allp[t[0]], allp[t[1]], allp[t[2]]], hint)


def offsets(polys, t):
    """İç astar: her köşe değdiği levha düzlemlerinin hepsinden t içeri (en küçük kareler; köşelerde boşluk kalmaz)."""
    adj = {}
    for pts, n in polys:
        nn = Vector(n).normalized()
        for p in pts:
            lst = adj.setdefault(key(p), [])
            if all((nn - u).length > 1e-3 for u in lst):
                lst.append(nn)
    off = {}
    for k, ns in adj.items():
        N = np.array([tuple(n) for n in ns], np.float64)
        m = np.linalg.lstsq(N, np.ones(len(ns)), rcond=None)[0]
        mv = Vector(tuple(m))
        if mv.length > 2.5:
            mv = mv.normalized() * 2.5
        off[k] = Vector(k) - mv * t
    return off


def liner_skin(g, polys, off, col=None, cls=PAINT, pat=None, lvl=None):
    bm = bmesh.new()
    vmap = {}
    for pts, n in polys:
        addf(bm, vmap, [tuple(off[key(p)]) for p in pts], tuple(-Vector(n)))
    g.put(bm, col, cls, pat, lvl=lvl)


def pnormal(a, b, c, out):
    n = (Vector(b) - Vector(a)).cross(Vector(c) - Vector(a)).normalized()
    return n if n.dot(Vector(out)) > 0 else -n


def fillet(pts, rs, n=4):
    """2B çokgenin köşelerini yuvarlar (rs: köşe başına yarıçap; 0 sivri)."""
    out = []
    N = len(pts)
    for i in range(N):
        P, A, B, r = Vector(pts[i]), Vector(pts[i - 1]), Vector(pts[(i + 1) % N]), rs[i]
        if r <= 0:
            out.append((P.x, P.y))
            continue
        u, w = (A - P).normalized(), (B - P).normalized()
        ang = math.acos(max(-1.0, min(1.0, u.dot(w))))
        d = min(r / math.tan(ang / 2), (A - P).length * 0.45, (B - P).length * 0.45)
        r2 = d * math.tan(ang / 2)
        p1, p2 = P + u * d, P + w * d
        C = P + (u + w).normalized() * (r2 / math.sin(ang / 2))
        a1 = math.atan2(p1.y - C.y, p1.x - C.x)
        a2 = math.atan2(p2.y - C.y, p2.x - C.x)
        da = (a2 - a1 + math.pi) % (2 * math.pi) - math.pi
        for k in range(n + 1):
            a = a1 + da * k / n
            out.append((C.x + r2 * math.cos(a), C.y + r2 * math.sin(a)))
    return out


class Drop:
    """Kitin biçimini kurar, verilen yönlere bakan düz yüzlerini atarak ekler (aa76: gizli yüzler kara pişip uzak görünüşte
    açığa çıkıyordu)."""

    def __init__(self, g, *dirs):
        self._g, self._dirs = g, [Vector(d) for d in dirs]

    def __getattr__(self, name):
        return getattr(self._g, name)

    def put(self, bm, *a, **k):
        bm.normal_update()
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if any(f.normal.dot(d) > 0.95 for d in self._dirs)], context='FACES')
        self._g.put(bm, *a, **k)


def lid_box(g, prof, x0, x1, steps, col=None, cls=PAINT, pat=None, lvl=None, bev=0.003):
    """Kapaklı kutu tek kapalı gövde: yan kesit prof [(z, y)] x0..x1 boyunca (üst kenarı en yüksek y'de yatay), üst yüzün
    yerine basamaklar: steps [(xa, xb, za, zb, y)], her biri bir öncekinin üst yüzünden y'ye yükselen dikdörtgen (içe ya da
    dışa taşabilir). Kutunun üstüne ayrı ince kapak levhası konunca altındaki yüz kara pişiyor, orta ve uzak görünüşte levha
    çöküp kara yüz açığa çıkıyordu (aa75j lip_beam dersi)."""
    bm = bmesh.new()
    n = len(prof)
    A = [bm.verts.new((x0, y, z)) for (z, y) in prof]
    B = [bm.verts.new((x1, y, z)) for (z, y) in prof]
    yt = max(y for (_, y) in prof)
    t = next(i for i in range(n) if abs(prof[i][1] - yt) < 1e-7 and abs(prof[(i + 1) % n][1] - yt) < 1e-7)
    for i in range(n):
        if i != t:
            j = (i + 1) % n
            bm.faces.new((A[i], A[j], B[j], B[i]))
    bm.faces.new(A)
    bm.faces.new(B)
    za, zb = prof[t][0], prof[(t + 1) % n][0]
    lo, hi = (t, (t + 1) % n) if za < zb else ((t + 1) % n, t)
    ring = [A[lo], A[hi], B[hi], B[lo]]          # (x0, zl), (x0, zh), (x1, zh), (x1, zl)
    y = yt
    for (xa, xb, z0, z1, y1) in steps:
        inner = [bm.verts.new(p) for p in ((xa, y, z0), (xa, y, z1), (xb, y, z1), (xb, y, z0))]
        up = [bm.verts.new(p) for p in ((xa, y1, z0), (xa, y1, z1), (xb, y1, z1), (xb, y1, z0))]
        for i in range(4):
            j = (i + 1) % 4
            bm.faces.new((ring[i], ring[j], inner[j], inner[i]))
            bm.faces.new((inner[i], inner[j], up[j], up[i]))
        ring, y = up, y1
    bm.faces.new(ring)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bevel_bm(bm, bev)
    g.put(bm, col, cls, pat, lvl=lvl)


def nut(g, c, normal, s, h=None, col=None, cls=PAINT, washer=True, lvl=2):
    """Altıgen somun ya da cıvata başı: c yüzeyde, normal dışa (aa76); yüzeye değen alt kapaklar atılır (gizli yüz)."""
    if 'nonut' in _DENE:
        return
    h = h or s * 0.55
    base = h * 0.24 if washer else 0.0
    d = Drop(g, (0, 0, -1))
    with g.at(Tr(*c) @ frame(normal)):
        if washer:
            cyl(d, (0, 0, base / 2), s * 0.82, base, 'z', col, cls, n=10, lvl=lvl)
        cyl(d, (0, 0, base + h / 2), s / math.sqrt(3), h, 'z', col, cls, n=6, lvl=lvl)


def nut_line(g, p0, p1, n, normal, s, col=None, cls=PAINT, lvl=2, washer=False):
    p0, p1 = Vector(p0), Vector(p1)
    for k in range(n):
        nut(g, tuple(p0.lerp(p1, k / max(1, n - 1))), normal, s, col=col, cls=cls, washer=washer, lvl=lvl)


def rv(g, c, normal, r, col=None, cls=PAINT, lvl=2):
    """Yuvarlak başlı perçin (6 kenar)."""
    if 'norv' in _DENE:
        return
    lathe(g, (0, 0, 0), 'z', [(r, 0.0), (r * 0.8, r * 0.38), (0.0, r * 0.62)], col, cls, n=6, M=Tr(*c) @ frame(normal), lvl=lvl)


def rv_line(g, p0, p1, n, normal, r, col=None, cls=PAINT, lvl=2):
    p0, p1 = Vector(p0), Vector(p1)
    for k in range(n):
        rv(g, tuple(p0.lerp(p1, k / max(1, n - 1))), normal, r, col, cls, lvl)


def weld(g, pts, r=0.0065, lvl=1, col=None):
    """Kaynak dikişi: köşe boyunca yassı boru (P_WELD deseni)."""
    if 'noweld' in _DENE:
        return
    tube(g, pts, r, col, PAINT, n=4, caps=False, lvl=lvl, pat=P_WELD)


def ubar(g, a, b, normal, h, r=0.009, col=None, cls=PAINT, lvl=1, pat=None):
    """U tutamak: a ve b yüzeyde, normal boyunca h dışarı (köşeleri bükük)."""
    a, b, n = Vector(a), Vector(b), Vector(normal).normalized()
    d = (b - a)
    k = min(0.25, r * 3 / max(d.length, 1e-6))
    pts = [a - n * 0.004, a + n * (h * 0.7), a + n * h + d * k, b + n * h - d * k, b + n * (h * 0.7), b - n * 0.004]
    tube(g, pts, r, col, cls, n=8, lvl=lvl, pat=pat)


def disc_on(g, c, normal, r, h, col=None, cls=PAINT, n=16, lvl=1, dome=0.0, pat=None):
    """Yüzeye oturan yuvarlak kapak (dome: kubbe yüksekliği)."""
    prof = [(r, 0.0), (r, h * 0.7), (r * 0.94, h)]
    if dome > 0:
        prof += [(r * 0.7, h + dome * 0.6), (r * 0.35, h + dome * 0.92), (0.0, h + dome)]
    else:
        prof += [(0.0, h)]
    lathe(g, (0, 0, 0), 'z', prof, col, cls, n=n, M=Tr(*c) @ frame(normal), lvl=lvl, pat=pat)


RUST_SRC = []   # (nokta, en, boy): boya kancasında altına pas akıntısı
WHEELS = []     # (merkez, yan, eksen): boya kancasında lastik ve jant çamuru


def rust_at(p, w=0.012, L=0.22):
    RUST_SRC.append((tuple(p), w, L))


# ================================================================ gövde biçimi (dış yüzeyin işlevleri)
def cabx(y):
    """Kabinin eğik üst yan levhası: y yüksekliğinde x."""
    return W - (y - YK) * (W - XT0) / (YT - YK)


XWT = cabx(YWT)
N_CAB = Vector((YT - YK, W - XT0, 0.0)).normalized()
CAB_ANG = math.atan2(N_CAB.y, N_CAB.x)
N_T1 = pnormal((W, YW, Z0), (W, YT, ZF), (XT0, YT, Z0), (1, 0.5, 0.5))
N_T2 = pnormal((W, YT, ZR1), (W, YW, ZR), (XTR, YT, ZR), (1, 0.5, -0.5))
N_COWL = pnormal((0.76, YWS, ZC), (W, YK, ZC), (XWT, YWT, ZWT), (1, 1, 1))
N_WS = Vector((0.0, YWT - YWS, ZWT - ZC)).cross(Vector((1, 0, 0))).normalized()
if N_WS.z < 0:
    N_WS = -N_WS
N_RAD = Vector((0.0, 0.368, 0.61)).normalized()


def yr(z):   # kaput sırtı
    return 1.362 + (2.732 - z) * (1.52 - 1.362) / (2.732 - ZC)


def yk(z):   # kaput yan kırımı
    return 1.290 + (2.732 - z) * (1.423 - 1.290) / (2.732 - ZC)


def xk(z):
    return 0.45 + (2.732 - z) * (0.76 - 0.45) / (2.732 - ZC)


def xside(z, y):
    """Motor yan levhası (kırımdan aşağı hafif içe eğik düzlem)."""
    return xk(z) - 0.04 * (yk(z) - y)


N_ESIDE = pnormal((xk(2.732), yk(2.732), 2.732), (xk(ZC), yk(ZC), ZC), (xk(2.732) - 0.04, yk(2.732) - 1, 2.732), (1, 0, 0.2))

# Çamurluk orta çizgisi (z, y): çizim 15784 ve Kubinka fotoğrafları (önde far ve ızgaranın durduğu düzlük, teker üstünde kemer)
FEND = [(2.86, 1.03), (2.80, 1.07), (2.72, 1.11), (2.62, 1.15), (2.50, 1.185), (2.35, 1.20), (2.20, 1.205), (2.05, 1.19),
        (1.90, 1.15), (1.75, 1.08), (1.62, 0.99), (1.50, 0.875), (1.40, 0.765), (ZC, 0.655)]


def yf(z):
    for (za, ya), (zb, yb_) in zip(FEND[:-1], FEND[1:]):
        if zb <= z <= za:
            return ya + (yb_ - ya) * (za - z) / (za - zb)
    return FEND[0][1] if z > FEND[0][0] else FEND[-1][1]


def fx_in(z):
    """Çamurluğun iç kenarı: önde radyatör yanağına, geride motor yan levhasına dayanır."""
    if z > 2.736:
        return 0.445 - (z - 2.736) * 0.309
    return xside(z, yf(z))


def fx_out(z):
    return 1.06 if z >= 1.62 else 1.06 + (1.62 - z) / (1.62 - ZC) * 0.10


def side_pt(z, y, d=0.0):
    """Sol yan yüzey noktası (kabin bölgesi): bel kırımının altında dik levha, üstünde eğik kabin levhası; d dışa kayma."""
    if y <= YK + 1e-9:
        return (W + d, y, z)
    return (cabx(y) + d * N_CAB.x, y + d * N_CAB.y, z)


def hull_at(z, y):
    """Sol yanda (z, y) noktasının dış yüzeyi ve normali (ayrıntıları yerleştirmek için)."""
    if z > Z0:
        if y <= YK:
            return Vector((W, y, z)), Vector((1, 0, 0))
        return Vector((cabx(y), y, z)), N_CAB.copy()
    if ZF <= z <= Z0:
        ydiag = YW + (Z0 - z) / (Z0 - ZF) * (YT - YW)
        if y > ydiag:
            n = N_T1
            x = W - (n.y * (y - YW) + n.z * (z - Z0)) / n.x
            return Vector((x, y, z)), n.copy()
    if ZR <= z <= ZR1:
        ydiag = YT - (ZR1 - z) / (ZR1 - ZR) * (YT - YW)
        if y > ydiag:
            n = N_T2
            x = W - (n.y * (y - YT) + n.z * (z - ZR1)) / n.x
            return Vector((x, y, z)), n.copy()
    return Vector((W, y, z)), Vector((1, 0, 0))


def door_outline():
    z0, z1, y0, y1 = DOOR
    pts = [(z0, y0), (z1, y0), (z1, YK), (z1 - 0.255, y1), (z0, y1)]
    return fillet(pts, [0.05, 0.05, 0.0, 0.09, 0.05], n=4)


def split_door():
    """Kapı çevresi (z, y): bel kırımında (YK) kesişen noktalar eklenmiş dizi."""
    o = door_outline()
    n = len(o)
    seq = []
    for i in range(n):
        a, b = o[i], o[(i + 1) % n]
        seq.append(a)
        if (a[1] - YK) * (b[1] - YK) < 0:
            t = (YK - a[1]) / (b[1] - a[1])
            seq.append((a[0] + (b[0] - a[0]) * t, YK))
    return seq


def ordered_from(pts, start_pred):
    for i, p in enumerate(pts):
        if start_pred(p):
            return pts[i:] + pts[:i]
    return pts


def door_parts():
    seq = split_door()
    lw = [p for p in seq if p[1] <= YK + 1e-6]
    lw = ordered_from(lw, lambda p: abs(p[1] - YK) < 1e-6 and p[0] < 0.5)     # arka kırımdan aşağı, öne, yukarı
    up = [p for p in seq if p[1] >= YK - 1e-6]
    up = ordered_from(up, lambda p: abs(p[1] - YK) < 1e-6 and p[0] > 0.9)     # ön kırımdan eğik kenar, üst, arka kırım
    return seq, lw, up


# ================================================================ gövde
def hull(g, S):
    seq, lw, up = door_parts()
    OUT = []
    for s in (1, -1):
        def X(p):
            return p if s > 0 else mx(p)

        def H(n):
            n = Vector(n)
            return (n.x * s, n.y, n.z)
        # Yan levha (x = W): ön alt köşeden geriye alt kenar, arka levha, üst kenar (pahlar), kabin kırımı ve kapı oyuğu
        side = [(ZC, YB), (-0.533, YB), (-0.694, YSK), (-2.75, YSK), (ZR, YRB), (ZR, YW), (ZR1, YT), (ZF, YT), (Z0, YW), (Z0, YK)]
        side += lw
        side += [(ZC, YK)]
        OUT.append(([X((W, y, z)) for (z, y) in side], H((1, 0, 0))))
        # Kabin eğik üst levhası (kapının üst parçası oyulmuş)
        cab = [(ZC, YK)] + up + [(Z0, YK), (Z0, YT), (ZWT, YWT)]
        OUT.append(([X(side_pt(z, y)) for (z, y) in cab], H(N_CAB)))
        # Pahlar, basamak yüzü, kabin ön yanağı
        OUT.append(([X((W, YW, Z0)), X((W, YK, Z0)), X((XT0, YT, Z0))], H((0, 0, 1))))
        OUT.append(([X((W, YW, Z0)), X((W, YT, ZF)), X((XT0, YT, Z0))], H(N_T1)))
        OUT.append(([X((W, YT, ZR1)), X((W, YW, ZR)), X((XTR, YT, ZR))], H(N_T2)))
        OUT.append(([X((0.76, YWS, ZC)), X((W, YK, ZC)), X((XWT, YWT, ZWT))], H(N_COWL)))
        # Kabin ön levhası (ZC): kaput ile ön cam arası şerit ve motor yan levhasıyla kabin yanı arası
        front = [(0.0, yr(ZC)), (0.55 * xk(ZC), yr(ZC) - 0.012), (xk(ZC), yk(ZC)), (fx_in(ZC), yf(ZC)), (W, yf(ZC) - 0.02), (W, YK),
                 (0.76, YWS), (0.0, YWS)]
        OUT.append(([X((x, y, ZC)) for (x, y) in front], H((0, 0, 1))))
        # Kaput: üç istasyon, sırt-omuz-kırım üçgenleri
        zs = [2.732, 2.0, ZC]
        for za, zb in zip(zs[:-1], zs[1:]):
            ca, cb = (0.0, yr(za), za), (0.0, yr(zb), zb)
            sa, sb = (0.55 * xk(za), yr(za) - 0.012, za), (0.55 * xk(zb), yr(zb) - 0.012, zb)
            ka, kb = (xk(za), yk(za), za), (xk(zb), yk(zb), zb)
            for tri in ((ca, cb, sb), (ca, sb, sa), (sa, sb, kb), (sa, kb, ka)):
                OUT.append(([X(p) for p in tri], H((0.25, 1, 0.1))))
        # Motor yan levhası: kırımdan çamurluk iç kenarına
        es = [(xk(2.732), yk(2.732), 2.732), (xk(ZC), yk(ZC), ZC)]
        for (z, _) in FEND[::-1]:
            if z <= 2.732:
                es.append((fx_in(z), yf(z), z))
        es.append((fx_in(2.732), yf(2.732), 2.732))
        OUT.append(([X(p) for p in es], H(N_ESIDE)))
        # Radyatör yanağı ve ön dudak
        rt, rb = (0.36, 1.362, 2.732), (0.42, 0.752, 3.10)
        kf, lowc = (xk(2.732), yk(2.732), 2.732), (0.44, 0.80, 2.74)
        OUT.append(([X(rt), X(kf), X(lowc)], H((1, 0.2, 0.6))))
        OUT.append(([X(rt), X(lowc), X(rb)], H((1, 0.2, 0.6))))
        OUT.append(([X((0.0, 1.362, 2.732)), X(rt), X(kf), X((0.55 * xk(2.732), yr(2.732) - 0.012, 2.732))], H((0, 0.3, 1))))
    # Radyatör zırhı (eğik ön levha) ve arka levha (kapı oyuklu)
    OUT.append(([(-0.36, 1.362, 2.732), (0.36, 1.362, 2.732), (0.42, 0.752, 3.10), (-0.42, 0.752, 3.10)], tuple(N_RAD)))
    rear = [(-W, YRB, ZR), (W, YRB, ZR), (W, YW, ZR), (XTR, YT, ZR), (RDX, YT, ZR), (RDX, RDY, ZR), (-RDX, RDY, ZR), (-RDX, YT, ZR),
            (-XTR, YT, ZR), (-W, YW, ZR)]
    OUT.append((rear, (0, 0, -1)))

    # ---- iç astar (taban üstü): kabin ve bölme duvarları
    LIN = []
    for s in (1, -1):
        def X(p):
            return p if s > 0 else mx(p)

        def H(n):
            n = Vector(n)
            return (n.x * s, n.y, n.z)
        LIN.append(([X((W, CFL, ZC)), X((W, CFL, Z0)), X((W, YK, Z0)), X((W, YK, ZC))], H((1, 0, 0))))
        LIN.append(([X((W, YK, ZC)), X((W, YK, Z0)), X((XT0, YT, Z0)), X((XWT, YWT, ZWT))], H(N_CAB)))
        LIN.append(([X((0.76, YWS, ZC)), X((W, YK, ZC)), X((XWT, YWT, ZWT))], H(N_COWL)))
        LIN.append(([X((0.0, CFL, ZC)), X((W, CFL, ZC)), X((W, YK, ZC)), X((0.76, YWS, ZC)), X((0.0, YWS, ZC))], H((0, 0, 1))))
        LIN.append(([X((W, FL, Z0)), X((W, YW, Z0)), X((W, YT, ZF)), X((W, YT, ZR1)), X((W, YW, ZR)), X((W, FL, ZR))], H((1, 0, 0))))
        LIN.append(([X((W, YW, Z0)), X((W, YT, ZF)), X((XT0, YT, Z0))], H(N_T1)))
        LIN.append(([X((W, YW, Z0)), X((W, YK, Z0)), X((XT0, YT, Z0))], H((0, 0, 1))))
        LIN.append(([X((W, YT, ZR1)), X((W, YW, ZR)), X((XTR, YT, ZR))], H(N_T2)))
    LIN.append(([(-W, FL, ZR), (W, FL, ZR), (W, YW, ZR), (XTR, YT, ZR), (RDX, YT, ZR), (-RDX, YT, ZR), (-XTR, YT, ZR), (-W, YW, ZR)], (0, 0, -1)))
    off = offsets(LIN, T)
    # Açık üst kenar şeridi (levha kalınlığı)
    for s in (1, -1):
        def X(p):
            return p if s > 0 else mx(p)
        chain = [X(p) for p in [(XWT, YWT, ZWT), (XT0, YT, Z0), (W, YT, ZF), (W, YT, ZR1), (XTR, YT, ZR), (RDX, YT, ZR)]]
        for a, b in zip(chain[:-1], chain[1:]):
            OUT.append(([a, b, tuple(off[key(b)]), tuple(off[key(a)])], (0, 1, 0)))
    skin(g, OUT)
    liner_skin(g, LIN, off)
    return off


def hull_under(g, S):
    """Taban levhaları (üstü desenli sac, altı ayrı ada), yan eteklerin iç yüzü, arka teker yuvaları, motor bölmesi altı."""
    xi = W - T
    zw0, zw1 = -0.62, -2.58          # arka teker yuvaları (bölmenin içinde sıra altında)
    skin(g, [([(xi, CFL, ZC - T), (-xi, CFL, ZC - T), (-xi, CFL, Z0), (xi, CFL, Z0)], (0, 1, 0))], pat=P_TREAD)
    top = [([(0.60, FL, Z0), (-0.60, FL, Z0), (-0.60, FL, ZR + T), (0.60, FL, ZR + T)], (0, 1, 0))]
    for s in (1, -1):
        X = (lambda p: p) if s > 0 else mx
        top.append(([X((0.60, FL, Z0)), X((xi, FL, Z0)), X((xi, FL, zw0)), X((0.60, FL, zw0))], (0, 1, 0)))
        top.append(([X((0.60, FL, zw1)), X((xi, FL, zw1)), X((xi, FL, ZR + T)), X((0.60, FL, ZR + T))], (0, 1, 0)))
    skin(g, top, pat=P_TREAD)
    skin(g, [([(xi, CFL, Z0), (-xi, CFL, Z0), (-xi, FL, Z0), (xi, FL, Z0)], (0, 0, 1))])
    bot = [([(xi, CFL - 0.006, ZC - T), (-xi, CFL - 0.006, ZC - T), (-xi, CFL - 0.006, Z0), (xi, CFL - 0.006, Z0)], (0, -1, 0)),
           ([(0.60, FL - 0.006, Z0), (-0.60, FL - 0.006, Z0), (-0.60, FL - 0.006, ZR + T), (0.60, FL - 0.006, ZR + T)], (0, -1, 0))]
    for s in (1, -1):
        X = (lambda p: p) if s > 0 else mx
        bot.append(([X((0.60, FL - 0.006, Z0)), X((xi, FL - 0.006, Z0)), X((xi, FL - 0.006, zw0)), X((0.60, FL - 0.006, zw0))], (0, -1, 0)))
        bot.append(([X((0.60, FL - 0.006, zw1)), X((xi, FL - 0.006, zw1)), X((xi, FL - 0.006, ZR + T)), X((0.60, FL - 0.006, ZR + T))], (0, -1, 0)))
    skin(g, bot, col=DARK)
    # Yan eteklerin iç yüzü ve teker yuvaları: yuvaya bakan yüzler koyu, bölmeye bakanlar boyalı (ayrı adalar)
    well, room = [], []
    for s in (1, -1):
        X = (lambda p: p) if s > 0 else mx
        well.append(([X((W - T, YB, ZC)), X((W - T, YB, -0.533)), X((W - T, YSK, -0.694)), X((W - T, YSK, -2.75)), X((W - T, YRB, ZR + T)),
                      X((W - T, FL, ZR + T)), X((W - T, FL, ZC))], (-s, 0, 0)))
        well.append(([X((0.60, 1.20, zw0)), X((W - T, 1.20, zw0)), X((W - T, 1.20, zw1)), X((0.60, 1.20, zw1))], (0, -1, 0)))
        well.append(([X((0.60, FL - 0.006, zw0)), X((0.60, 1.20, zw0)), X((0.60, 1.20, zw1)), X((0.60, FL - 0.006, zw1))], (s, 0, 0)))
        well.append(([X((0.60, FL - 0.006, zw0)), X((W - T, FL - 0.006, zw0)), X((W - T, 1.20, zw0)), X((0.60, 1.20, zw0))], (0, 0, -1)))
        well.append(([X((0.60, FL - 0.006, zw1)), X((W - T, FL - 0.006, zw1)), X((W - T, 1.20, zw1)), X((0.60, 1.20, zw1))], (0, 0, 1)))
        e = 0.005
        room.append(([X((0.60 - e, FL, zw0 + e)), X((0.60 - e, 1.205, zw0 + e)), X((0.60 - e, 1.205, zw1 - e)), X((0.60 - e, FL, zw1 - e))], (-s, 0, 0)))
        room.append(([X((0.60 - e, FL, zw0 + e)), X((W - T, FL, zw0 + e)), X((W - T, 1.205, zw0 + e)), X((0.60 - e, 1.205, zw0 + e))], (0, 0, 1)))
        room.append(([X((0.60 - e, FL, zw1 - e)), X((W - T, FL, zw1 - e)), X((W - T, 1.205, zw1 - e)), X((0.60 - e, 1.205, zw1 - e))], (0, 0, -1)))
    skin(g, well, col=DARK)
    skin(g, room)
    # Motor bölmesi: çamurluk altında yan levhalar (çerçevenin üstüne dek) ve koyu karın levhası
    for s in (1, -1):
        X = (lambda p: p) if s > 0 else mx
        zs = sorted(set([round(z, 4) for (z, _) in FEND if 1.62 <= z <= 2.732] + [2.732]))
        top_e = [(fx_in(z), yf(z), z) for z in zs]
        bot_e = [(xside(z, 0.93), 0.93, z) for z in zs]
        skin(g, [([X(p) for p in top_e + bot_e[::-1]], (s, 0, 0.15))])
    skin(g, [([(0.40, 0.80, ZC), (-0.40, 0.80, ZC), (-0.40, 0.80, 3.06), (0.40, 0.80, 3.06)], (0, -1, 0))], col=DARK)


def welds(g, S):
    for s in (1, -1):
        X = (lambda p: p) if s > 0 else mx
        e = 0.003
        weld(g, [X((W + e, YW, Z0)), X((W + e, YW, ZR))])                          # bel dikişi
        weld(g, [X((W + e, YSK, -0.694)), X((W + e, YW, -0.694))])                # etek ek yeri
        weld(g, [X((W + e, YW + 0.004, Z0)), X((W + e, YT - 0.004, ZF))])          # ön pah kenarı
        weld(g, [X((W + e, YT - 0.004, ZR1)), X((W + e, YW + 0.004, ZR))])         # arka pah kenarı
        weld(g, [X((W + e, YRB, ZR - e)), X((W + e, YW, ZR - e))])                 # arka köşe
        weld(g, [X((W, YW, ZR - e)), X((XTR, YT - 0.004, ZR - e))])                # arka levha eğik köşe
        weld(g, [X((W + e, YB + 0.01, Z0)), X((W + e, YK, Z0))])                    # kabin / bölme
        weld(g, [X((W + e, YK, ZC)), X((W + e, YK, DOOR[1] + 0.03))])              # kabin kırımı (kapının önü)
        weld(g, [X((W + e, YK, DOOR[0] - 0.03)), X((W + e, YK, Z0))])
        weld(g, [X((W + e, YB + 0.01, ZC + e)), X((W + e, YK, ZC + e))])            # kabin ön köşesi
        weld(g, [X((W, YK, ZC + e)), X((XWT, YWT, ZWT + e))])                       # yanak kenarı
        weld(g, [X((xk(2.732), yk(2.732) + e, 2.732)), X((xk(ZC), yk(ZC) + e, ZC))], r=0.005)   # kaput kırımı


# ================================================================ kapılar, pencereler, kapaklar
def doors(g, S):
    seq, lw, up = door_parts()
    d = 0.006
    for s in (1, -1):
        X = (lambda p: p) if s > 0 else mx

        def H(n):
            return (n[0] * s, n[1], n[2])
        Mc = Matrix.Rotation(s * CAB_ANG, 4, 'Z')       # yerel x → kabin levhasının normali
        lo = [p for p in seq if p[1] <= YK + 1e-6]
        hi = [p for p in seq if p[1] >= YK - 1e-6]
        polys = [([X(side_pt(z, y, d)) for (z, y) in lo], H((1, 0, 0))),
                 ([X(side_pt(z, y, d)) for (z, y) in hi], H(tuple(N_CAB)))]
        c = Vector(((DOOR[0] + DOOR[1]) / 2, (DOOR[2] + DOOR[3]) / 2))
        n = len(seq)
        for i in range(n):
            a, b = seq[i], seq[(i + 1) % n]
            pa, pb = Vector(side_pt(*a, d)), Vector(side_pt(*b, d))
            qa, qb = Vector(side_pt(*a, -0.002)), Vector(side_pt(*b, -0.002))    # astara değil (arka kapı notu)
            mid = Vector(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2))
            o2 = (mid - c).normalized()
            polys.append(([X(tuple(pa)), X(tuple(pb)), X(tuple(qb)), X(tuple(qa))], (0.0, o2.y, o2.x)))
        skin(g, polys)
        # Üst kapak menteşe çizgisi (y 1,54), iki menteşe
        yh = 1.54
        # Levhaya sıfır aralıkla oturan menteşe yaprakları ve çizgi: arka yüzleri atılır (orta görünüşte yaprak çöküp kara
        # arka yüz dört kare iz bırakıyordu).
        gb = Drop(g, tuple(-v for v in H(tuple(N_CAB))))
        p0, p1 = Vector(side_pt(DOOR[0] + 0.03, yh, d + 0.002)), Vector(side_pt(DOOR[1] - 0.16, yh, d + 0.002))
        box(gb, X(tuple((p0 + p1) / 2)), (0.004, 0.008, (p1 - p0).length), DARK, BLACK, lvl=1, M=Mc)
        for zh in (0.87, 0.53):
            hinge(g, X(side_pt(zh, yh, d + 0.016)), 'z', 0.016, 0.085, knuckles=3, lvl=1)
            box(gb, X(side_pt(zh, yh + 0.05, d + 0.004)), (0.008, 0.07, 0.07), None, PAINT, bev=0.002, lvl=1, M=Mc)
            box(gb, X(side_pt(zh, yh - 0.05, d + 0.004)), (0.008, 0.07, 0.07), None, PAINT, bev=0.002, lvl=1, M=Mc)
            rust_at(X(side_pt(zh, yh - 0.09, d)), 0.010, 0.16)
        # Görüş yuvası (üst kapakta): oval kabartma ve kara yarık
        vc = Vector(side_pt(0.72, 1.665, d))
        with g.at(Tr(*X(tuple(vc))) @ Mc):
            box(g, (s * 0.012, 0, 0), (0.05, 0.115, 0.22), None, PAINT, bev=0.022, seg=2, lvl=0)
            box(g, (s * 0.037, 0.008, 0), (0.004, 0.012, 0.13), DARK, BLACK, lvl=1)
        # Kapı kolu ve kilit göbeği
        kc = Vector(side_pt(0.50, 1.40, d))
        disc_on(g, X(tuple(kc)), H((1, 0, 0)), 0.026, 0.012, lvl=1)
        lever(g, X(tuple(kc + Vector((0.025, 0, 0)))), X(tuple(kc + Vector((0.03, -0.012, 0.11)))), 0.008, knob=0.014, col=None, cls=PAINT,
              lvl=1, knob_col=0x3A3C38)
        # Kapı menteşeleri (ön kenarda, gövdeye)
        for yy in (0.97, 1.33):
            hinge(g, X((W + 0.022, yy, DOOR[1] + 0.035)), 'y', 0.02, 0.10, knuckles=3, lvl=1)
            box(Drop(g, (-s, 0, 0)), X((W + 0.006, yy, DOOR[1] + 0.09)), (0.010, 0.085, 0.10), None, PAINT, bev=0.003, lvl=1)
            box(Drop(g, (-s, 0, 0)), X((W + d + 0.004, yy, DOOR[1] - 0.04)), (0.008, 0.085, 0.10), None, PAINT, bev=0.003, lvl=1)
            for dz in (0.06, 0.115):
                nut(g, X((W + 0.011, yy + 0.022, DOOR[1] + dz)), H((1, 0, 0)), 0.018)
                nut(g, X((W + 0.011, yy - 0.022, DOOR[1] + dz)), H((1, 0, 0)), 0.018)
            rust_at(X((W + 0.01, yy - 0.06, DOOR[1] + 0.035)), 0.012, 0.25)


def windscreen(g, S):
    """Ön cam çerçevesi (iki cam açıklıklı zırh levha), camlar ve kaldırılmış zırh kapaklar."""
    base = Vector((0.0, YWS, ZC))
    top = Vector((0.0, YWT, ZWT))
    slope = top - base

    def P(x, f, d=0.0):
        p = base + slope * f
        return (x, p.y + N_WS.y * d, p.z + N_WS.z * d)
    outer = [P(-0.76, 0, 0), P(0.76, 0, 0), P(XWT, 1, 0), P(-XWT, 1, 0)]
    holes = []
    for s in (1, -1):
        h = [P(s * 0.05, 0.14), P(s * 0.69, 0.14), P(s * 0.70, 0.86), P(s * 0.05, 0.86)]
        holes.append(h if s > 0 else h[::-1])
    tt = T * 1.6
    bm = bmesh.new()
    vm = {}
    holed(bm, vm, outer, holes, tuple(N_WS))
    for h in holes:
        c = sum((Vector(p) for p in h), Vector()) / 4
        for i in range(4):
            a, b = Vector(h[i]), Vector(h[(i + 1) % 4])
            m = (a + b) / 2
            addf(bm, vm, [tuple(a), tuple(b), tuple(b - N_WS * tt), tuple(a - N_WS * tt)], tuple((c - m).normalized()))
    a, b = Vector(P(-XWT, 1)), Vector(P(XWT, 1))
    addf(bm, vm, [tuple(a), tuple(b), tuple(b - N_WS * tt), tuple(a - N_WS * tt)], (0, 1, 0.3))
    g.put(bm)
    bm = bmesh.new()
    vm = {}
    holed(bm, vm, [tuple(Vector(p) - N_WS * tt) for p in outer], [[tuple(Vector(p) - N_WS * tt) for p in h] for h in holes], tuple(-N_WS))
    g.put(bm)
    for s in (1, -1):
        skin(g, [([P(s * 0.05, 0.14, -0.010), P(s * 0.69, 0.14, -0.010), P(s * 0.70, 0.86, -0.010), P(s * 0.05, 0.86, -0.010)], tuple(N_WS))],
             col=GLASS_C, cls=GLASS)
        for f0, x0, x1 in ((0.14, 0.05, 0.69), (0.86, 0.05, 0.70)):
            cylp(g, P(s * x0, f0, -0.008), P(s * x1, f0, -0.008), 0.006, DARK, RUBBER, n=6, lvl=2)
    # Silecekler: üstten asılı (ZIS-150/151 vakumlu silecekleri gibi; y47'de kabin içinde camın üstünde motor kutusu): mil camın
    # üstündeki çerçeve şeridinde, kol ve süpürgecik dış yana yatık park; açık kapağın iç yüzüyle arada ~1,5 cm. Kapaklar
    # kapalıyken kollar kapağın altında kalır: yalnız kabin içindeki motor kutuları
    SL = slope.length
    su = slope.normalized()
    Mw = Matrix(((1, su.x, N_WS.x), (0, su.y, N_WS.y), (0, su.z, N_WS.z))).to_4x4()
    for s in (1, -1):
        xs = s * 0.37
        a = math.radians(24)

        def wp(L, d):
            return P(xs + s * L * math.sin(a), 0.89 - L * math.cos(a) / SL, d)
        if S.flaps != 'down':
            disc_on(g, wp(0.0, 0.0), tuple(N_WS), 0.012, 0.008, col=STEEL_C, cls=STEEL, lvl=2)
            cylp(g, wp(0.0, 0.004), wp(0.0, 0.013), 0.005, STEEL_C, STEEL, n=8, lvl=2)
            cylp(g, wp(0.0, 0.010), wp(0.17, 0.006), 0.0035, STEEL_C, STEEL, n=6, lvl=2)
            cylp(g, wp(0.17, 0.006), wp(0.29, 0.003), 0.003, STEEL_C, STEEL, n=6, lvl=2)
            cylp(g, wp(0.16, 0.001), wp(0.42, 0.001), 0.0038, STEEL_C, STEEL, n=6, lvl=2)
            cylp(g, wp(0.16, -0.005), wp(0.42, -0.005), 0.003, DARK, RUBBER, n=6, lvl=2)
        box(g, P(xs, 0.93, -T * 1.6 - 0.026), (0.11, 0.06, 0.05), None, PAINT, bev=0.006, M=Mw, lvl=1)
        cylp(g, P(xs + s * 0.055, 0.93, -T * 1.6 - 0.03), P(s * 0.73, 0.93, -T * 1.6 - 0.03), 0.0045, DARK, RUBBER, n=6, lvl=2)
    nut_line(g, P(0, 0.1, 0.0), P(0, 0.9, 0.0), 4, tuple(N_WS), 0.018)
    if S.flaps == 'down':
        closed_flaps(g, S, P, slope)
        return
    # Kaldırılmış zırh kapaklar: üst kenardan menteşeli, öne kalkık (yataya yakın, ucu biraz aşağıda): camlar görünür ve
    # dönen top kaidesinin arka çerçevesi 360° dönerken kapakların üstünden geçer (kaide altı y 2,045)
    open_a = math.radians(47)
    hy = Vector(P(0, 0.955, 0.012))
    vdir = -slope.normalized()
    v_ = vdir * math.cos(open_a) + N_WS * math.sin(open_a)
    n_ = N_WS * math.cos(open_a) - vdir * math.sin(open_a)
    th, L = 0.016, 0.445
    for s in (1, -1):
        x0, x1 = (0.035, 0.715) if s > 0 else (-0.715, -0.035)
        c0 = [Vector((x0, hy.y, hy.z)), Vector((x1, hy.y, hy.z)), Vector((x1, hy.y, hy.z)) + v_ * L, Vector((x0, hy.y, hy.z)) + v_ * L]
        cc = sum(c0, Vector()) / 4
        polys = [([tuple(p) for p in c0], tuple(n_))]
        for i in range(4):
            a, b = c0[i], c0[(i + 1) % 4]
            m = (a + b) / 2
            polys.append(([tuple(a), tuple(b), tuple(b - n_ * th), tuple(a - n_ * th)], tuple((m - cc).normalized())))
        skin(g, polys)
        skin(g, [([tuple(p - n_ * th) for p in c0], tuple(-n_))])
        # görüş bloğu tümseği (kapağın dış yüzünde) ve kara yarık
        bc = cc + v_ * 0.06 + n_ * 0.012
        with g.at(basis(tuple(bc), tuple(n_), tuple(v_))):
            box(g, (0, 0, -0.004), (0.17, 0.075, 0.03), None, PAINT, bev=0.012, lvl=1)
            box(g, (0, 0.0, 0.0115), (0.12, 0.012, 0.002), DARK, BLACK, lvl=1)
            for xx in (-0.06, 0.06):
                nut(g, (xx, 0.026, 0.010), (0, 0, 1), 0.014)
        for t in (0.2, 0.8):
            xm = x0 + (x1 - x0) * t
            hinge(g, (xm, hy.y + 0.006, hy.z + 0.004), 'x', 0.017, 0.09, knuckles=3, lvl=1)
        pa = Vector(P((x0 + x1) / 2 + 0.25 * s, 0.5, -0.02))
        pb = Vector((pa.x, hy.y, hy.z)) + v_ * 0.25 - n_ * th
        cylp(g, tuple(pa), tuple(pb), 0.007, STEEL_C, STEEL, n=6, lvl=1)


def closed_flaps(g, S, P, slope):
    """Kapalı zırh kapaklar (btr152d; Kubinka 2006 önden): çerçeveye yatık, üst kenardan menteşeli, dış yüzde görüş bloğu
    tümseği ve kara yarık (fotoğrafta kapağın üst yarısında, menteşeden ~%40 aşağıda). Kapağın çerçeveye bakan yüzü yok (gizli
    yüz kara pişer); kabin içinden camın ardında görünen yüzü cam deliğinin içinde ayrı ada (4 mm geride)."""
    SL = slope.length
    su = slope.normalized()
    hf = 0.955
    f0 = hf - 0.445 / SL
    DD = 0.024
    for s in (1, -1):
        x0, x1 = (0.035, 0.715) if s > 0 else (-0.715, -0.035)
        c0 = [Vector(P(x0, f0, DD)), Vector(P(x1, f0, DD)), Vector(P(x1, hf, DD)), Vector(P(x0, hf, DD))]
        cc = sum(c0, Vector()) / 4
        polys = [([tuple(p) for p in c0], tuple(N_WS))]
        for i in range(4):
            a, b = c0[i], c0[(i + 1) % 4]
            m = (a + b) / 2
            polys.append(([tuple(a), tuple(b), tuple(b - N_WS * DD), tuple(a - N_WS * DD)], tuple((m - cc).normalized())))
        skin(g, polys)
        skin(g, [([P(s * 0.05, 0.14, -0.004), P(s * 0.69, 0.14, -0.004), P(s * 0.70, 0.86, -0.004), P(s * 0.05, 0.86, -0.004)], tuple(-N_WS))])
        bc = Vector(P((x0 + x1) / 2, hf - 0.40 * (hf - f0), DD + 0.012))
        with g.at(basis(tuple(bc), tuple(N_WS), tuple(su))):
            box(g, (0, 0, -0.004), (0.17, 0.075, 0.03), None, PAINT, bev=0.012, lvl=1)
            box(g, (0, 0.0, 0.0115), (0.12, 0.012, 0.002), DARK, BLACK, lvl=1)
            for xx in (-0.06, 0.06):
                nut(g, (xx, 0.026, 0.010), (0, 0, 1), 0.014)
        for t in (0.2, 0.8):
            xm = x0 + (x1 - x0) * t
            hinge(g, P(xm, hf + 0.012, DD - 0.006), 'x', 0.016, 0.09, knuckles=3, lvl=1)
        # alt kenarda içten kilitli kapağın dış tutamağı; kapak kenarında perçin sırası
        xm = (x0 + x1) / 2
        ubar(g, P(xm - 0.05, f0 + 0.05, DD), P(xm + 0.05, f0 + 0.05, DD), tuple(N_WS), 0.028, r=0.007, pat=P_WORN)
        rv_line(g, P(x0 + 0.03, f0 + 0.025, DD), P(x1 - 0.03, f0 + 0.025, DD), 7, tuple(N_WS), 0.008)
        rust_at(P(xm, f0, DD), 0.010, 0.10)


def ports(g, S):
    """Atış mazgalları (her yanda üç, arkada bir): döner yuvarlak kapak, üstte mil göbeği, altta küçük sahanlık."""
    for s in (1, -1):
        X = (lambda p: p) if s > 0 else mx
        for z in (-0.593, -1.337, -2.080):
            n = (s, 0, 0)
            disc_on(g, X((W, 1.733, z)), n, 0.068, 0.008, lvl=0, dome=0.012)
            disc_on(g, X((W + 0.006, 1.805, z)), n, 0.018, 0.016, lvl=1)
            box(g, X((W + 0.016, 1.638, z)), (0.03, 0.012, 0.11), None, PAINT, bev=0.003, lvl=1)
            for dz in (-0.04, 0.04):
                box(g, X((W + 0.009, 1.621, z + dz)), (0.016, 0.022, 0.010), None, PAINT, lvl=2)
            rust_at(X((W + 0.006, 1.66, z)), 0.010, 0.20)
    disc_on(g, (0.66, 1.74, ZR), (0, 0, -1), 0.068, 0.008, lvl=0, dome=0.012)
    disc_on(g, (0.66, 1.812, ZR - 0.006), (0, 0, -1), 0.018, 0.016, lvl=1)
    box(g, (0.66, 1.645, ZR - 0.016), (0.11, 0.012, 0.03), None, PAINT, bev=0.003, lvl=1)


def fuel_fillers(g, S):
    """Yakıt doldurma kapağı (iki yanda, kapının arkasında, belin altında): kubbeli kapak, arkada menteşe, önde kilit."""
    for s in (1, -1):
        X = (lambda p: p) if s > 0 else mx
        n = (s, 0, 0)
        disc_on(g, X((W, 1.094, 0.085)), n, 0.105, 0.006, lvl=0)
        # kapak boyalı kalır (aşınma koşucunun kenar aşınmasıyla ağız kenarında); altındaki yakıt izi boya kancasında
        disc_on(g, X((W + 0.006, 1.094, 0.085)), n, 0.088, 0.006, lvl=0, dome=0.03)
        hinge(g, X((W + 0.02, 1.094, -0.06)), 'y', 0.016, 0.08, knuckles=3, lvl=1)
        box(g, X((W + 0.012, 1.094, -0.02)), (0.008, 0.06, 0.06), None, PAINT, bev=0.002, lvl=1)
        box(g, X((W + 0.016, 1.094, 0.205)), (0.03, 0.05, 0.025), None, PAINT, bev=0.003, lvl=1)
        cyl(g, X((W + 0.04, 1.094, 0.205)), 0.012, 0.03, 'x', STEEL_C, STEEL, n=8, lvl=2)
        box(g, X((W + 0.056, 1.094, 0.205)), (0.006, 0.055, 0.012), STEEL_C, STEEL, lvl=2)
        rust_at(X((W + 0.02, 1.05, -0.06)), 0.010, 0.18)


def tarp_fittings(g, S):
    """Branda kancaları (yanlarda) ve üst kenarda branda dikmesi yuvaları."""
    for s in (1, -1):
        X = (lambda p: p) if s > 0 else mx
        for (z, y) in ((0.71, 1.90), (-0.063, 1.644), (-0.965, 1.60), (-1.708, 1.60), (-2.38, 1.644)):
            p, n = hull_at(z, y)
            pp = Vector(X(tuple(p)))
            nn = Vector((n.x * s, n.y, n.z))
            q = pp + nn * 0.028
            tube(g, [tuple(pp + Vector((0, 0.012, 0))), tuple(q + Vector((0, 0.012, 0))), tuple(q + Vector((0, -0.02, 0)))],
                 0.0055, None, PAINT, n=6, caps=True, lvl=1)
            box(g, tuple(pp + nn * 0.003), (0.008, 0.03, 0.03), None, PAINT, lvl=2)
        for z in (-0.99, -1.85):
            lathe(g, X((W - T - 0.035, 2.04, z)), 'y', [(0.0, -0.05), (0.028, -0.05), (0.028, 0.06), (0.022, 0.06), (0.022, -0.03), (0.0, -0.03)],
                  None, PAINT, n=10, lvl=1)
            box(g, X((W - T - 0.012, 2.0, z)), (0.024, 0.07, 0.05), None, PAINT, lvl=1)


# ================================================================ ön: radyatör zırhı, tampon, ışıklar, çamurluklar
def radiator(g, S):
    """Menteşeli zırh kapak (beş yatay kabartma), kenar perçinleri, alt tutamak (Kubinka 0695)."""
    top, bot = Vector((0, 1.362, 2.732)), Vector((0, 0.752, 3.10))
    dn = (bot - top)

    def RP(x, f, d=0.0):
        p = top + dn * f
        return (x, p.y + N_RAD.y * d, p.z + N_RAD.z * d)

    def xs(f):
        return 0.36 + 0.06 * f
    pts = [RP(-xs(0.06) + 0.05, 0.06, 0.008), RP(xs(0.06) - 0.05, 0.06, 0.008), RP(xs(0.92) - 0.05, 0.92, 0.008), RP(-xs(0.92) + 0.05, 0.92, 0.008)]
    cc = sum((Vector(p) for p in pts), Vector()) / 4
    polys = [(pts, tuple(N_RAD))]
    for i in range(4):
        a, b = Vector(pts[i]), Vector(pts[(i + 1) % 4])
        m = (a + b) / 2
        polys.append(([tuple(a), tuple(b), tuple(b - N_RAD * 0.01), tuple(a - N_RAD * 0.01)], tuple((m - cc).normalized())))
    skin(g, polys)
    for k in range(5):
        f = 0.17 + k * 0.155
        w = xs(f) - 0.08
        cylp(g, RP(-w, f, 0.010), RP(w, f, 0.010), 0.011, None, PAINT, n=8, lvl=0)
    for s in (1, -1):
        for k in range(8):
            f = 0.05 + k * 0.125
            rv(g, RP(s * (xs(f) - 0.022), f, 0.0), tuple(N_RAD), 0.011)
        nut(g, RP(s * 0.20, 0.96, 0.008), tuple(N_RAD), 0.02)
    ubar(g, RP(-0.06, 0.88, 0.016), RP(0.06, 0.88, 0.016), tuple(N_RAD), 0.035, r=0.008, pat=P_WORN)
    for s in (1, -1):
        X = (lambda p: p) if s > 0 else mx
        a, b = Vector((0.36, 1.362, 2.732)), Vector((0.42, 0.752, 3.10))
        for k in range(6):
            p = a.lerp(b, (k + 0.5) / 6) + Vector((0.018, 0, -0.012))
            rv(g, X(tuple(p)), (s * 0.85, 0.2, 0.5), 0.010)


def bumper(g, S):
    """Ağır U kesit tampon (ön yüz cıvatalı), iki çeki kancası."""
    box(g, (0, 0.725, 3.095), (1.84, 0.19, 0.11), None, PAINT, bev=0.008, lvl=0)
    box(g, (0, 0.725, 3.03), (1.70, 0.16, 0.012), None, PAINT, lvl=1)
    for x in (-0.80, -0.50, -0.20, 0.20, 0.50, 0.80):
        for y in (0.665, 0.785):
            nut(g, (x, y, 3.15), (0, 0, 1), 0.026, washer=True)
    for s in (1, -1):
        x = s * XRAIL
        box(g, (x, 0.86, 3.04), (0.07, 0.07, 0.12), CHASSIS, PAINT, bev=0.008, lvl=0)
        tube(g, [(x, 0.84, 3.06), (x, 0.84, 3.17), (x, 0.88, 3.215), (x, 0.94, 3.20), (x, 0.955, 3.15)], 0.022, CHASSIS, PAINT, n=10, lvl=0)
        cyl(g, (x, 0.86, 3.11), 0.012, 0.10, 'x', STEEL_C, STEEL, n=8, lvl=1)
        rust_at((x, 0.82, 3.152), 0.012, 0.12)


def lights(g, S):
    """Farlar (mermi biçimli siyah gövde), önlerinde dökme ızgara (btr152a) ya da tel kafes (btr152d); park lambası (Kubinka
    0695, 2006)."""
    for s in (1, -1):
        X = (lambda p: p) if s > 0 else mx
        fx, fy, fz = 0.72, 1.31, 2.44
        lathe(g, X((fx, fy, fz)), 'z', [(0.0, -0.13), (0.03, -0.125), (0.07, -0.08), (0.092, -0.01), (0.096, 0.035), (0.092, 0.05)],
              BLACK_C, BLACK, n=20, lvl=0)
        lathe(g, X((fx, fy, fz)), 'z', [(0.094, 0.045), (0.098, 0.058), (0.09, 0.064), (0.08, 0.06)], BRIGHT_C, BRIGHT, n=20, lvl=1)
        lathe(g, X((fx, fy, fz)), 'z', [(0.0, 0.07), (0.05, 0.068), (0.08, 0.06)], 0xC8CCC4, GLASS, n=20, lvl=0)
        cylp(g, X((fx, fy - 0.07, fz - 0.03)), X((fx, yf(fz) + 0.005, fz - 0.03)), 0.016, BLACK_C, BLACK, n=8, lvl=1)
        cyl(g, X((fx, yf(fz) + 0.008, fz - 0.03)), 0.035, 0.012, 'y', None, PAINT, n=10, lvl=1)
        if S.cage:
            headlight_cage(g, s, fx, fy, fz)
        else:
            gz = 2.665
            x0, x1, y0, y1 = fx - 0.125, fx + 0.125, yf(gz) - 0.005, yf(gz) + 0.30
            holes = []
            for i in range(3):
                for j in range(4):
                    cx = x0 + 0.040 + i * 0.085
                    cy = y0 + 0.045 + j * 0.068
                    holes.append(rrect(cx - 0.028, cy - 0.022, cx + 0.028, cy + 0.022, 0.012, n=2))
            outer = rrect(x0, y0, x1, y1, 0.02, n=2)
            if s < 0:
                outer = [(-p[0], p[1]) for p in outer][::-1]
                holes = [[(-p[0], p[1]) for p in h][::-1] for h in holes]
            plate(g, outer, holes, gz - 0.018, gz + 0.018, 'xy', None, PAINT, lvl=0)
        px = 0.98
        cylp(g, X((px, yf(2.40) - 0.01, 2.40)), X((px, yf(2.40) + 0.07, 2.40)), 0.010, BLACK_C, BLACK, n=6, lvl=1)
        lathe(g, X((px, yf(2.40) + 0.09, 2.40)), 'z', [(0.0, -0.04), (0.025, -0.035), (0.032, 0.0), (0.03, 0.02)], BLACK_C, BLACK, n=12, lvl=1)
        cyl(g, X((px, yf(2.40) + 0.09, 2.421)), 0.024, 0.004, 'z', 0xD8D0B8, GLASS, n=12, lvl=1)


def _rod(g, pts, r, lvl=1):
    """Kafes çubuğu: eksenlere hizalı kare kesit (yüzleri ±x, ±y, ±z). Altıgen boru (n=6) her çubukta altı UV adası açıyor
    ve eğik yüzleriyle gövdenin öbür parçalarının açılımını da bölüyordu (btr152d'de +1.000 ada, doluluk −%1,3)."""
    a = 0.9 * r
    sweep(g, pts, [(-a, -a), (a, -a), (a, a), (-a, a)], None, PAINT, caps=False, lvl=lvl, up=(0, 0, 1))


def headlight_cage(g, s, fx, fy, fz):
    """Farın önünde tel kafes (btr152d; Kubinka 2006 önden, Fotoal'bom 49): dış üst köşe yuvarlak, iç üst köşe pahlı, 7 × 4
    göz (çubuklar ~5,7 × 6,2 cm aralıklı); üstü 10 cm geriye döner, arka köşelerinden iki ayakla çamurluğa iner, alt çerçeve üç
    kulakla çamurluğa cıvatalı. Ölçüler fotoğraftan (far gövdesine oranla, ±3 cm). Sol kafesin içinde, farın iç yanında karartma
    farı (Fotoal'bom 49; sürücü tarafı)."""
    X = (lambda p: p) if s > 0 else mx
    zc = fz + 0.145
    yb = yf(zc) + 0.010
    yt = yb + 0.25
    xi, xo = 0.495, 0.89
    rO, ch = 0.085, 0.06
    y_ch = yt - 1.2 * ch

    def top_y(x):
        if x < xi + ch:
            return y_ch + 1.2 * (x - xi)
        if x > xo - rO:
            return yt - rO + math.sqrt(max(0.0, rO * rO - (x - (xo - rO)) ** 2))
        return yt

    def side_x(y):
        xa = xi + (y - y_ch) / 1.2 if y > y_ch else xi
        xb = xo - rO + math.sqrt(max(0.0, rO * rO - (y - (yt - rO)) ** 2)) if y > yt - rO else xo
        return xa, xb
    loop = [(xi, yb), (xo, yb), (xo, yt - rO)]
    for k in range(1, 6):
        a = (math.pi / 2) * k / 6
        loop.append((xo - rO + rO * math.cos(a), yt - rO + rO * math.sin(a)))
    loop += [(xo - rO, yt), (xi + ch, yt), (xi, y_ch), (xi, yb)]
    _rod(g, [X((x, y, zc)) for (x, y) in loop], 0.0065)
    for k in range(1, 7):
        x = xi + (xo - xi) * k / 7
        _rod(g, [X((x, yb, zc)), X((x, top_y(x), zc))], 0.004)
    for j in range(1, 4):
        y = yb + (yt - yb) * j / 4
        xa, xb = side_x(y)
        _rod(g, [X((xa, y, zc)), X((xb, y, zc))], 0.004)
    # üst: geriye dönen çubuklar ve arka çubuk; arka köşelerden çamurluğa iki ayak
    zb = zc - 0.10
    xs = [xi + ch, xi + (xo - xi) * 2 / 7, xi + (xo - xi) * 4 / 7, xo - rO]
    for x in xs:
        _rod(g, [X((x, yt, zc)), X((x, yt, zb))], 0.0045)
    _rod(g, [X((xs[0], yt, zb)), X((xs[-1], yt, zb))], 0.0055)
    for (xa, xb) in ((xs[0], xs[0] - 0.02), (xs[-1], xs[-1] + 0.05)):
        _rod(g, [X((xa, yt, zb)), X((xb, yf(zb) + 0.01, zb))], 0.0055)
        box(g, X((xb, yf(zb) + 0.004, zb)), (0.03, 0.008, 0.03), None, PAINT, lvl=1)
    for x in (xi + 0.05, (xi + xo) / 2, xo - 0.05):
        box(g, X((x, yb - 0.004, zc - 0.012)), (0.03, 0.006, 0.04), None, PAINT, lvl=1)
        nut(g, X((x, yb - 0.001, zc - 0.022)), (0, 1, 0), 0.012, washer=False)
    if s < 0:
        return
    # karartma farı: kısa gövde, önde yatay yarıklı kapak, üstte siper, çamurluktan ayak
    bx, by, bz = 0.565, 1.255, fz + 0.03
    cyl(g, (bx, by, bz), 0.040, 0.07, 'z', BLACK_C, BLACK, n=14, lvl=1, bev=0.004)
    cyl(g, (bx, by, bz + 0.037), 0.034, 0.004, 'z', 0x1A1B1C, BLACK, n=14, lvl=1)
    box(g, (bx, by, bz + 0.040), (0.046, 0.007, 0.002), 0xC8B890, GLASS, lvl=2)
    box(g, (bx, by + 0.043, bz + 0.03), (0.088, 0.006, 0.06), BLACK_C, BLACK, lvl=1, M=Rx(-0.15))
    cylp(g, (bx, yf(bz), bz), (bx, by - 0.04, bz), 0.010, BLACK_C, BLACK, n=6, lvl=1)
    cyl(g, (bx, yf(bz) + 0.005, bz), 0.024, 0.010, 'y', None, PAINT, n=10, lvl=1)


def fenders(g, S):
    """Ön çamurluklar: üst yüz ve alt yüz ayrı adalar, dış kenarda kıvrık dudak ve aşağı inen flanş, önde dudak; basamaklar."""
    zs = [z for (z, _) in FEND]
    for s in (1, -1):
        X = (lambda p: p) if s > 0 else mx
        top_in, top_mid, top_out = [], [], []
        for z in zs:
            y = yf(z)
            xi, xo = fx_in(z), fx_out(z)
            top_in.append((xi, y, z))
            top_mid.append(((xi + xo) / 2, y + 0.008, z))
            top_out.append((xo, y - 0.02, z))
        A = [X(p) for p in top_in]
        Bm = [X(p) for p in top_mid]
        C = [X(p) for p in top_out]
        polys = []
        for i in range(len(zs) - 1):
            polys.append(([A[i], A[i + 1], Bm[i + 1], Bm[i]], (0, 1, 0)))
            polys.append(([Bm[i], Bm[i + 1], C[i + 1], C[i]], (0, 1, 0)))
        D = [X((p[0] + 0.012, p[1] - 0.012, p[2])) for p in top_out]
        E = [X((p[0] + 0.012, p[1] - 0.085, p[2])) for p in top_out]
        for i in range(len(zs) - 1):
            polys.append(([C[i], C[i + 1], D[i + 1], D[i]], (s, 0.5, 0)))
            polys.append(([D[i], D[i + 1], E[i + 1], E[i]], (s, 0, 0)))
        z = zs[0]
        polys.append(([A[0], Bm[0], C[0], D[0], E[0], X((fx_in(z), yf(z) - 0.07, z))], (0, 0, 1)))
        skin(g, polys)
        bot = []
        for i in range(len(zs) - 1):
            a0, a1 = X((top_in[i][0], top_in[i][1] - 0.006, zs[i])), X((top_in[i + 1][0], top_in[i + 1][1] - 0.006, zs[i + 1]))
            c0, c1 = X((top_out[i][0] + 0.006, top_out[i][1] - 0.075, zs[i])), X((top_out[i + 1][0] + 0.006, top_out[i + 1][1] - 0.075, zs[i + 1]))
            bot.append(([a0, a1, c1, c0], (0, -1, 0)))
        skin(g, bot, col=DARK)
        tube(g, [X((p[0] + 0.006, p[1] - 0.008, p[2])) for p in top_out], 0.014, None, PAINT, n=8, lvl=0)
        tube(g, [X((p[0] * 0.5 + q[0] * 0.5, p[1] + 0.004, p[2])) for p, q in zip(top_in, top_mid)][1:-2], 0.006, None, PAINT, n=5, lvl=1)
        for i in range(2, len(zs) - 1):
            rv(g, X((top_in[i][0] + 0.02, top_in[i][1] + 0.002, zs[i])), (0, 1, 0), 0.008)
    # Basamaklar (kapının altında, gövdeden dışa; kabartmalı sac, araç toplam eni 2,32 m'yi aşmaz) ve destekleri
    for s in (1, -1):
        X = (lambda p: p) if s > 0 else mx
        skin(g, [([X((W, 0.625, ZC)), X((XS, 0.625, ZC)), X((XS, 0.625, 0.32)), X((W, 0.625, 0.32))], (0, 1, 0))], pat=P_DIMPLE)
        lip = [([X((XS, 0.625, ZC)), X((XS, 0.625, 0.32)), X((XS + 0.012, 0.60, 0.32)), X((XS + 0.012, 0.60, ZC))], (s, 0.5, 0)),
               ([X((XS + 0.012, 0.60, ZC)), X((XS + 0.012, 0.60, 0.32)), X((XS + 0.012, 0.565, 0.32)), X((XS + 0.012, 0.565, ZC))], (s, 0, 0)),
               ([X((XS, 0.625, 0.32)), X((W, 0.625, 0.32)), X((W, 0.565, 0.32)), X((XS + 0.012, 0.565, 0.32)), X((XS + 0.012, 0.60, 0.32))],
                (0, 0, -1)),
               ([X((XS, 0.625, ZC)), X((W, 0.625, ZC)), X((W, 0.565, ZC)), X((XS + 0.012, 0.565, ZC)), X((XS + 0.012, 0.60, ZC))], (0, 0, 1))]
        skin(g, lip, pat=P_WORN)
        skin(g, [([X((W, 0.565, ZC)), X((XS + 0.012, 0.565, ZC)), X((XS + 0.012, 0.565, 0.32)), X((W, 0.565, 0.32))], (0, -1, 0))], col=DARK)
        for z in (1.15, 0.50):
            a0, a1 = (W, XS) if s > 0 else (-XS, -W)
            prism(g, [(z - 0.02, 0.50), (z + 0.02, 0.50), (z + 0.02, 0.565), (z - 0.02, 0.565)], a0, a1, 'zy', None, PAINT, lvl=1)


# ================================================================ arka
def rear(g, S):
    d = 0.006
    c = [(RDX, RDY), (-RDX, RDY), (-RDX, YT), (RDX, YT)]
    # Kapı levhasının kenarları astar düzlemine (ZR + T) değil, dış yüzün 2 mm içine iner: uzak görünüşte kapı kalınlığı
    # çöküp astarla aynı düzleme oturuyor, içeriden yedek teker taşıyıcısının izi (X) görünüyordu.
    zi = ZR + 0.002
    polys = [([(x, y, ZR - d) for (x, y) in c], (0, 0, -1))]
    for i in range(4):
        a, b = c[i], c[(i + 1) % 4]
        m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 - (RDY + YT) / 2)
        polys.append(([(a[0], a[1], ZR - d), (b[0], b[1], ZR - d), (b[0], b[1], zi), (a[0], a[1], zi)], (m[0], m[1], 0)))
    skin(g, polys)
    for y in (1.05, 1.47, 1.90):
        hinge(g, (RDX + 0.022, y, ZR - 0.024), 'y', 0.021, 0.11, knuckles=3, lvl=1)
        box(g, (RDX + 0.085, y, ZR - 0.006), (0.11, 0.09, 0.010), None, PAINT, bev=0.003, lvl=1)
        box(g, (RDX - 0.06, y, ZR - d - 0.004), (0.10, 0.09, 0.008), None, PAINT, bev=0.003, lvl=1)
        for dx in (0.06, 0.11):
            nut(g, (RDX + dx, y + 0.025, ZR - 0.011), (0, 0, -1), 0.018)
            nut(g, (RDX + dx, y - 0.025, ZR - 0.011), (0, 0, -1), 0.018)
        rust_at((RDX + 0.03, y - 0.06, ZR - 0.012), 0.012, 0.22)
    lever(g, (-RDX + 0.07, 1.42, ZR - d - 0.02), (-RDX + 0.07, 1.30, ZR - d - 0.04), 0.011, knob=None, col=None, cls=PAINT, lvl=1)
    cyl(g, (-RDX + 0.07, 1.42, ZR - d - 0.012), 0.025, 0.02, 'z', None, PAINT, n=12, lvl=1)
    box(g, (-RDX - 0.03, 1.42, ZR - 0.012), (0.06, 0.04, 0.02), None, PAINT, lvl=1)
    # Yedek teker taşıyıcı ve yedek teker (kapıda)
    wc = Vector((-0.03, 1.50, ZR - d - 0.07 - S.TW / 2))
    cyl(g, (wc.x, wc.y, ZR - d - 0.035), 0.11, 0.07, 'z', None, PAINT, n=16, lvl=0)
    for a in range(4):
        aa = math.radians(45 + 90 * a)
        box(g, (wc.x + 0.16 * math.cos(aa), wc.y + 0.16 * math.sin(aa), ZR - d - 0.01), (0.20, 0.05, 0.02), None, PAINT, M=Rz(aa), lvl=1)
    with g.at(Tr(*wc) @ Ry(math.pi / 2)):
        road_wheel(g, S, outer=1, spare=True)
    WHEELS.append((tuple(wc), 1, 'z'))
    # Kürek (sol), levye (sağ), kıskaçları
    sx = 0.81
    shovel(g, (sx, 0.95, ZR - 0.035), (sx, 1.93, ZR - 0.035))
    for y in (1.38, 1.78):
        ubar(g, (sx - 0.05, y, ZR), (sx + 0.05, y, ZR), (0, 0, -1), 0.05, r=0.006)
    crowbar(g, (-0.80, 0.97, ZR - 0.03), (-0.84, 1.90, ZR - 0.03))
    for y in (1.15, 1.74):
        xx = -0.80 - 0.04 * (y - 0.97) / 0.93
        ubar(g, (xx - 0.04, y, ZR), (xx + 0.04, y, ZR), (0, 0, -1), 0.042, r=0.006)
    ubar(g, (0.16, 0.92, ZR - d), (0.30, 0.92, ZR - d), (0, 0, -1), 0.07, r=0.010, pat=P_WORN)
    pintle(g, (0.0, 0.70, ZR - 0.06))
    for s, kind in ((1, 'stop'), (-1, 'konvoy')):
        x = s * 0.86
        box(g, (x, YRB - 0.03, ZR - 0.02), (0.05, 0.06, 0.04), None, PAINT, lvl=1)
        lathe(g, (x, YRB - 0.085, ZR - 0.05), 'z', [(0.0, 0.05), (0.045, 0.045), (0.055, 0.0), (0.055, -0.03), (0.05, -0.04)], BLACK_C, BLACK,
              n=16, lvl=0)
        cyl(g, (x, YRB - 0.085, ZR - 0.093), 0.044, 0.006, 'z', RED_LENS, GLASS, n=16, lvl=0)
        if kind == 'konvoy':
            for k in range(3):
                box(g, (x, YRB - 0.105 + k * 0.02, ZR - 0.098), (0.085, 0.008, 0.006), BLACK_C, BLACK, lvl=1)
        else:
            cyl(g, (x - 0.08, YRB - 0.085, ZR - 0.06), 0.028, 0.05, 'z', BLACK_C, BLACK, n=12, lvl=1)
            cyl(g, (x - 0.08, YRB - 0.085, ZR - 0.087), 0.022, 0.005, 'z', AMBER, GLASS, n=12, lvl=1)
    for s in (1, -1):
        x = s * XRAIL
        box(g, (x, 0.76, ZR - 0.03), (0.06, 0.08, 0.10), CHASSIS, PAINT, bev=0.006, lvl=1)
        torus(g, (x, 0.76, ZR - 0.10), 'x', 0.035, 0.012, CHASSIS, PAINT, n=12, m=6, lvl=1)


def shovel(g, p0, p1):
    """Kürek: p0 ağzın ucu (aşağıda), p1 sapın tepesi; arka levhaya dik (yüzü -z)."""
    p0, p1 = Vector(p0), Vector(p1)
    u = (p1 - p0).normalized()
    blade_h = 0.30
    bc = p0 + u * (blade_h / 2)
    outl = fillet([(-0.11, -0.15), (0.11, -0.15), (0.115, 0.10), (0.04, 0.15), (-0.04, 0.15), (-0.115, 0.10)], [0.03, 0.03, 0.02, 0.0, 0.0, 0.02], n=2)
    with g.at(Tr(*bc)):
        skin(g, [([(x, y, -0.004) for (x, y) in outl], (0, 0, -1))], col=None, cls=PAINT)
        skin(g, [([(x, y, 0.004) for (x, y) in outl], (0, 0, 1))], col=DARK)
        tube(g, [(x, y, -0.002) for (x, y) in outl] + [(outl[0][0], outl[0][1], -0.002)], 0.004, None, PAINT, n=5, caps=False, lvl=1)
        cylp(g, (0, 0.10, -0.01), (0, 0.22, -0.012), 0.022, None, PAINT, n=10, lvl=0)
    cylp(g, tuple(p0 + u * (blade_h + 0.06)), tuple(p1), 0.02, WOOD_C, WOOD, n=10, lvl=0)


def crowbar(g, p0, p1):
    p0, p1 = Vector(p0), Vector(p1)
    u = (p1 - p0).normalized()
    cylp(g, tuple(p0 + u * 0.05), tuple(p1), 0.016, STEEL_C, STEEL, n=8, lvl=0)
    tube(g, [tuple(p0 + u * 0.06), tuple(p0 + u * 0.01 + Vector((0, 0, -0.015))), tuple(p0 + Vector((0.01, -0.01, -0.04)))], 0.012, STEEL_C, STEEL,
         n=6, lvl=1)


def pintle(g, c):
    """Çeki kancası (pim kancalı, emniyet mandalı ve zincirli pim), arka travers üstünde."""
    c = Vector(c)
    box(g, tuple(c + Vector((0, 0.06, 0.05))), (0.26, 0.14, 0.06), CHASSIS, PAINT, bev=0.01, lvl=0)
    cyl(g, tuple(c + Vector((0, 0.0, -0.02))), 0.05, 0.10, 'z', CHASSIS, PAINT, n=12, lvl=0)
    tube(g, [tuple(c + Vector((0, 0.0, -0.06))), tuple(c + Vector((0, 0.0, -0.13))), tuple(c + Vector((0, 0.05, -0.17))),
             tuple(c + Vector((0, 0.11, -0.15))), tuple(c + Vector((0, 0.12, -0.10)))], 0.026, CHASSIS, PAINT, n=10, lvl=0)
    box(g, tuple(c + Vector((0, 0.10, -0.085))), (0.03, 0.06, 0.03), STEEL_C, STEEL, lvl=1)
    pin_chain(g, tuple(c + Vector((0.04, 0.02, -0.09))), (1, 0, 0), L=0.06, r=0.006, chain=0.10)
    for s in (1, -1):
        nut(g, tuple(c + Vector((s * 0.09, 0.10, 0.02))), (0, 0, -1), 0.024, col=CHASSIS)
        nut(g, tuple(c + Vector((s * 0.09, 0.02, 0.02))), (0, 0, -1), 0.024, col=CHASSIS)


# ================================================================ yanlar: aletler, anten, egzoz
def side_kit(g, S):
    # İki elli testere (sol yan, mazgalların altında): dişli ağız, iki dik ahşap tutamak, üç kıskaç
    # (çizim 15784: sırtı y ~1,43, ağzı ortada ~0,15 m derin, tutamaklar 1,60'a dek, ortada kanat somunlu dik kayış)
    x = W + 0.022
    z0, z1, ytop = -0.86, -1.92, 1.44
    pts = [(z0, ytop)]
    inner = []
    n = 40
    for k in range(n + 1):
        t = k / n
        zz = z0 + (z1 - z0) * t
        sag = 0.12 * (1 - (2 * t - 1) ** 2) ** 0.7 + 0.025
        pts.append((zz, ytop - sag + (0.010 if k % 2 else 0.0)))
        inner.append((zz, ytop - sag + 0.024))
    pts.append((z1, ytop))
    # ağız araçla birlikte koruyucu yeşile boyalı (Sovyet öncü aletleri araç rengindeydi); dişlerde boya kalmamış, koyu çelik
    # (eskiden bütün ağız "elle aşınmış" desendeydi: geniş levhada açık renkli benekler kamuflaj gibi duruyordu)
    body = [(z0, ytop)] + inner + [(z1, ytop)]
    skin(g, [([(x, y, z) for (z, y) in body], (1, 0, 0))], col=None, cls=PAINT, lvl=0)
    teeth = []
    for k in range(n):
        (za, ya), (zb, yb) = pts[k + 1], pts[k + 2]
        teeth.append(([(x, inner[k][1], za), (x, ya, za), (x, yb, zb), (x, inner[k + 1][1], zb)], (1, 0, 0)))
    skin(g, teeth, col=0x4C4F52, cls=STEEL, lvl=1)
    skin(g, [([(x - 0.002, y, z) for (z, y) in pts], (-1, 0, 0))], col=None, cls=PAINT, lvl=1)
    for zz in (z0 + 0.04, z1 - 0.04):
        cylp(g, (x + 0.012, ytop - 0.03, zz), (x + 0.012, ytop + 0.16, zz), 0.017, WOOD_C, WOOD, n=10, lvl=1)
        cylp(g, (x, ytop - 0.01, zz), (x + 0.012, ytop - 0.01, zz), 0.008, STEEL_C, STEEL, n=6, lvl=2)
    for zz in (z0 + 0.20, z1 - 0.20):
        tube(g, [(W, ytop + 0.02, zz), (x + 0.008, ytop + 0.02, zz), (x + 0.008, ytop - 0.04, zz)], 0.006, None, PAINT, n=6, lvl=1)
        box(g, (W + 0.004, ytop + 0.02, zz), (0.008, 0.04, 0.04), None, PAINT, lvl=2)
        rust_at((W + 0.004, ytop - 0.01, zz), 0.008, 0.14)
    zm = (z0 + z1) / 2
    box(g, (W + 0.006, ytop + 0.075, zm), (0.012, 0.05, 0.05), None, PAINT, lvl=1)
    box(g, (x + 0.006, ytop - 0.02, zm), (0.006, 0.20, 0.03), None, PAINT, lvl=1)
    box(g, (W + 0.006, ytop - 0.115, zm), (0.012, 0.04, 0.05), None, PAINT, lvl=1)
    cylp(g, (x + 0.009, ytop + 0.075, zm), (x + 0.03, ytop + 0.075, zm), 0.006, STEEL_C, STEEL, n=6, lvl=2)
    box(g, (x + 0.03, ytop + 0.075, zm), (0.006, 0.012, 0.05), STEEL_C, STEEL, lvl=2)
    rust_at((x + 0.012, ytop + 0.075, zm), 0.01, 0.16)
    # Balta (sağ yan, mazgalların altında): sap ve baş, iki kıskaç
    hz0, hz1, hy = -1.00, -1.68, 1.47
    cylp(g, (-W - 0.035, hy, hz0), (-W - 0.035, hy, hz1), 0.017, WOOD_C, WOOD, n=10, lvl=0)
    head = [(hz0 + 0.02, hy - 0.03), (hz0 - 0.10, hy - 0.06), (hz0 - 0.12, hy + 0.06), (hz0 + 0.02, hy + 0.035), (hz0 + 0.05, hy + 0.035),
            (hz0 + 0.05, hy - 0.03)]
    prism(g, head, -W - 0.047, -W - 0.023, 'zy', 0x55585A, STEEL, lvl=0)
    for zz in (-1.15, -1.55):
        tube(g, [(-W, hy + 0.03, zz), (-W - 0.055, hy + 0.03, zz), (-W - 0.055, hy - 0.025, zz)], 0.006, None, PAINT, n=6, lvl=1)
    # Telsiz anteni tabanı (sağ ön, bölmenin önünde): dayanak, yalıtkan, kısa uç (kamçı sökülü, yürüyüşte); top kaidesinin
    # arka çerçevesinin altında kalır
    ap, an = hull_at(-0.30, 1.70)
    ap = Vector((-ap.x, ap.y, ap.z))
    an = Vector((-an.x, an.y, an.z))
    box(g, tuple(ap + an * 0.03), (0.05, 0.12, 0.08), None, PAINT, bev=0.006, lvl=1)
    lathe(g, tuple(ap + an * 0.06 + Vector((0, 0.06, 0))), 'y', [(0.0, 0.0), (0.03, 0.0), (0.03, 0.02), (0.022, 0.03), (0.026, 0.05), (0.02, 0.06),
                                                               (0.024, 0.08), (0.012, 0.10), (0.0, 0.10)], 0x3A3020, BLACK, n=12, lvl=1)
    cylp(g, tuple(ap + an * 0.06 + Vector((0, 0.16, 0))), tuple(ap + an * 0.06 + Vector((0, 0.27, 0))), 0.007, STEEL_C, STEEL, n=6, lvl=1)


def grab_handles(g, S):
    """Arka pah levhalarında tırmanma tutamağı (Yakubov y40, iki yanda): iki kulak arasında yatay mil ve aşağı sarkan
    üçgen kulp; levhaya yatık."""
    for s in (1, -1):
        p, n = hull_at(-2.28, 1.86)
        p = Vector((s * p.x, p.y, p.z))
        n = Vector((s * n.x, n.y, n.z)).normalized()
        h = Vector((0, 1, 0)).cross(n).normalized()
        d = n.cross(h).normalized()
        if d.y > 0:
            d = -d
        for e in (-1, 1):
            c = p + h * (e * 0.125)
            box(g, tuple(c + n * 0.012), (0.024, 0.024, 0.024), None, PAINT, bev=0.003, M=Matrix(((h.x, d.x, n.x), (h.y, d.y, n.y), (h.z, d.z, n.z))).to_4x4(),
                lvl=1)
            nut(g, tuple(c + n * 0.024 + d * 0.0), tuple(n), 0.014, col=None, washer=False, lvl=2)
            rust_at(tuple(c - d * 0.01), 0.008, 0.16)
        a, b = p + h * -0.115 + n * 0.016, p + h * 0.115 + n * 0.016
        cylp(g, tuple(a), tuple(b), 0.0075, None, PAINT, n=8, lvl=1)
        tube(g, [tuple(a + h * 0.01), tuple(p + h * -0.05 + d * 0.050 + n * 0.022), tuple(p + d * 0.068 + n * 0.024),
                 tuple(p + h * 0.05 + d * 0.050 + n * 0.022), tuple(b - h * 0.01)], 0.0085, None, PAINT, n=8, lvl=1, pat=P_WORN)


EXHAUST_TIP = (1.05, 0.55, 0.32)


def exhaust(g, S):
    """Susturucu (sol, kabin tabanının altında, şasi ile etek arası) ve basamağın arkasında dışa çıkan uç borusu (çizimden)."""
    x = 0.74
    cylp(g, (0.52, 1.00, 1.55), (0.66, 0.80, 1.40), 0.032, CHASSIS, PAINT, n=10, lvl=1)
    tube(g, [(0.66, 0.80, 1.40), (x, 0.74, 1.30), (x, 0.72, 1.22)], 0.032, CHASSIS, PAINT, n=10, lvl=1)
    cyl(g, (x, 0.72, 0.86), 0.085, 0.72, 'z', CHASSIS, PAINT, n=16, lvl=0, bev=0.01)
    for z in (1.10, 0.62):
        torus(g, (x, 0.72, z), 'z', 0.088, 0.008, CHASSIS, PAINT, n=16, m=5, lvl=2)
        cylp(g, (x, 0.80, z), (x, YR0, z), 0.01, CHASSIS, PAINT, n=6, lvl=2)
    tube(g, [(x, 0.72, 0.50), (x, 0.72, 0.42), (0.85, 0.62, 0.36), (1.02, 0.56, 0.33)], 0.028, CHASSIS, PAINT, n=10, lvl=0)
    lathe(g, (1.02, 0.56, 0.33), (0.94, -0.33, -0.12), [(0.026, -0.01), (0.031, 0.02), (0.031, 0.03), (0.024, 0.03), (0.024, 0.0)], CHASSIS, PAINT,
          n=10, lvl=1)


# ================================================================ şasi ve yürüyen takım
def rail(g, x, z0, z1):
    """Şasi kirişi (U kesit, gövdesi dışta, ağzı içe). sweep'te z0 > z1 iken yerel u = −x."""
    s = 1 if x > 0 else -1
    a, b = 0.035, 0.09
    prof = [(-s * a, -b), (-s * a, b), (s * a, b), (s * a, b - 0.008), (-s * (a - 0.007), b - 0.008), (-s * (a - 0.007), -b + 0.008),
            (s * a, -b + 0.008), (s * a, -b)]
    sweep(g, [(x, (YR0 + YR1) / 2, z0), (x, (YR0 + YR1) / 2, z1)], prof, CHASSIS, PAINT, lvl=0)
    for k in range(int((z0 - z1) / 0.25)):
        z = z0 - 0.12 - k * 0.25
        for yy in (YR0 + 0.03, YR1 - 0.03):
            rv(g, (x + s * a, yy, z), (s, 0, 0), 0.008, CHASSIS, PAINT, lvl=2)


def leaf_spring(g, x, z0, z1, y_mid, camber, n, w=0.065, th=0.011, down=True, steps=8, lvl=1, col=CHASSIS):
    """Yaprak yay: z0..z1, ana yaprak ortada y_mid, uçlara doğru camber (ters yayda eksi); yapraklar kısalarak dizilir."""
    L = abs(z1 - z0)
    zc = (z0 + z1) / 2
    for i in range(n):
        frac = 1.0 - i * (0.78 / max(1, n - 1))
        half = L / 2 * frac
        pts = []
        for k in range(steps + 1):
            u = -1 + 2 * k / steps
            pts.append((x, y_mid + camber * u * u - i * th * (1 if down else -1), zc + u * half))
        sweep(g, pts, [(-w / 2, -th / 2 + 0.0008), (w / 2, -th / 2 + 0.0008), (w / 2, th / 2 - 0.0008), (-w / 2, th / 2 - 0.0008)], col, PAINT,
              lvl=lvl if i else 0)
    for u in (-1, 1):
        cyl(g, (x, y_mid + camber + 0.012, zc + u * L / 2), 0.024, w * 1.05, 'x', col, PAINT, n=12, lvl=lvl)
    for u in (-0.55, 0.55):
        zz = zc + u * L / 2
        box(g, (x, y_mid - n * th / 2 + camber * 0.3, zz), (w + 0.012, n * th * 0.6 + 0.02, 0.018), col, PAINT, lvl=2)


def chassis(g, S):
    xr = XRAIL
    for s in (1, -1):
        rail(g, s * xr, 3.04, -3.06)
    for z in (2.98, 1.62, 0.20, -3.0):
        box(g, (0, (YR0 + YR1) / 2, z), (2 * xr - 0.07, 0.12, 0.06), CHASSIS, PAINT, lvl=1)
    # Ön aks (çeker ve döner): kovan, kayık diferansiyel, küresel mafsallar
    za = ZA[0]
    xa = S.TRACK / 2 - 0.13
    cylp(g, (-xa, 0.52, za), (xa, 0.52, za), 0.058, CHASSIS, PAINT, n=12, lvl=0)
    sphere(g, (0.10, 0.52, za), 0.16, CHASSIS, PAINT, n=16, m=8, lvl=0)
    cylp(g, (0.10, 0.52, za + 0.05), (0.10, 0.56, za + 0.22), 0.07, CHASSIS, PAINT, n=12, lvl=1)
    g.oil.append(((0.10, 0.42, za), 0.16))
    for s in (1, -1):
        sphere(g, (s * xa, 0.52, za), 0.105, CHASSIS, PAINT, n=14, m=7, lvl=0)
        cylp(g, (s * xa, 0.40, za), (s * xa, 0.64, za), 0.05, CHASSIS, PAINT, n=10, lvl=1)
        leaf_spring(g, s * xr, za + 0.70, za - 0.70, 0.60, 0.11, 9)
        box(g, (s * xr, 0.73, za + 0.71), (0.05, 0.07, 0.07), CHASSIS, PAINT, lvl=1)
        box(g, (s * xr, 0.70, za - 0.72), (0.05, 0.10, 0.05), CHASSIS, PAINT, lvl=1)
        for zz in (za - 0.05, za + 0.05):
            tube(g, [(s * xr - 0.04, 0.49, zz), (s * xr - 0.04, 0.68, zz)], 0.01, CHASSIS, PAINT, n=6, lvl=2)
            tube(g, [(s * xr + 0.04, 0.49, zz), (s * xr + 0.04, 0.68, zz)], 0.01, CHASSIS, PAINT, n=6, lvl=2)
        box(g, (s * xr, 0.47, za), (0.11, 0.02, 0.14), CHASSIS, PAINT, lvl=1)
        box(g, (s * (xr + 0.08), 0.80, za - 0.30), (0.07, 0.10, 0.12), CHASSIS, PAINT, bev=0.01, lvl=1)
        cylp(g, (s * (xr + 0.12), 0.80, za - 0.30), (s * (xr + 0.12), 0.80, za - 0.12), 0.012, CHASSIS, PAINT, n=6, lvl=1)
        cylp(g, (s * (xr + 0.12), 0.80, za - 0.12), (s * (xr + 0.12), 0.58, za - 0.08), 0.012, CHASSIS, PAINT, n=6, lvl=1)
    # direksiyon: rot (aksın arkasında), kollar, direksiyon kutusu (sol kirişte) ve çubuk
    cylp(g, (-xa + 0.04, 0.47, za - 0.16), (xa - 0.04, 0.47, za - 0.16), 0.018, CHASSIS, PAINT, n=8, lvl=1)
    for s in (1, -1):
        cylp(g, (s * (xa - 0.04), 0.47, za - 0.16), (s * (xa + 0.02), 0.50, za - 0.02), 0.02, CHASSIS, PAINT, n=8, lvl=1)
    box(g, (xr + 0.07, 0.85, 1.85), (0.10, 0.13, 0.16), CHASSIS, PAINT, bev=0.015, lvl=1)
    cylp(g, (xr + 0.10, 0.79, 1.85), (xr + 0.12, 0.60, 1.87), 0.02, CHASSIS, PAINT, n=8, lvl=1)
    cylp(g, (xr + 0.12, 0.60, 1.87), (xa, 0.62, za + 0.06), 0.018, CHASSIS, PAINT, n=8, lvl=1)
    g.oil.append(((xr + 0.07, 0.78, 1.85), 0.10))
    # Arka boji: orta ve arka aks (banjo kovan, diferansiyel), denge yayları, mafsal mili, tork çubukları
    xb = S.TRACK_R / 2 - 0.11
    for za in ZA[1:]:
        cylp(g, (-xb, 0.52, za), (xb, 0.52, za), 0.06, CHASSIS, PAINT, n=12, lvl=0)
        sphere(g, (0.0, 0.52, za), 0.175, CHASSIS, PAINT, n=16, m=8, sy=0.9, lvl=0)
        cyl(g, (0.0, 0.52, za + 0.12), 0.08, 0.14, 'z', CHASSIS, PAINT, n=12, lvl=1)
        cyl(g, (0.0, 0.52, za - 0.10), 0.13, 0.04, 'z', CHASSIS, PAINT, n=16, lvl=1)
        g.oil.append(((0.0, 0.40, za), 0.18))
        for s in (1, -1):
            cyl(g, (s * (xb - 0.03), 0.52, za), 0.12, 0.05, 'x', CHASSIS, PAINT, n=14, lvl=1)
            box(g, (s * 0.58, 0.60, za), (0.10, 0.05, 0.12), CHASSIS, PAINT, lvl=1)
        for s in (1, -1):
            cylp(g, (s * 0.08, 0.68, za), (s * 0.20, 0.78, ZBOG + (0.12 if za > ZBOG else -0.12)), 0.018, CHASSIS, PAINT, n=8, lvl=1)
            cylp(g, (s * 0.58, 0.44, za), (s * 0.58, 0.58, ZBOG + (0.10 if za > ZBOG else -0.10)), 0.018, CHASSIS, PAINT, n=8, lvl=1)
    cylp(g, (-0.66, 0.70, ZBOG), (0.66, 0.70, ZBOG), 0.045, CHASSIS, PAINT, n=12, lvl=0)
    for s in (1, -1):
        box(g, (s * 0.58, 0.70, ZBOG), (0.10, 0.12, 0.18), CHASSIS, PAINT, bev=0.01, lvl=0)
        leaf_spring(g, s * 0.58, ZA[1] + 0.02, ZA[2] - 0.02, 0.76, -0.12, 11, w=0.075, th=0.012, down=False)
        box(g, (s * (xr + 0.035), 0.78, ZBOG), (0.03, 0.20, 0.30), CHASSIS, PAINT, lvl=1)
    # Dağıtım kutusu, vites kutusu, kardan milleri
    box(g, (0.0, 0.70, 0.45), (0.34, 0.26, 0.30), CHASSIS, PAINT, bev=0.03, lvl=0)
    box(g, (0.0, 0.76, 1.05), (0.26, 0.24, 0.50), CHASSIS, PAINT, bev=0.03, lvl=0)
    g.oil.append(((0.0, 0.58, 0.45), 0.16))
    for p0, p1 in (((0.05, 0.66, 0.62), (0.10, 0.56, ZA[0] - 0.24)), ((0.0, 0.66, 0.28), (0.0, 0.54, ZA[1] + 0.20)),
                   ((0.0, 0.54, ZA[1] - 0.18), (0.0, 0.54, ZA[2] + 0.20))):
        cylp(g, p0, p1, 0.032, CHASSIS, PAINT, n=10, lvl=0)
        for p in (p0, p1):
            box(g, p, (0.07, 0.07, 0.05), CHASSIS, PAINT, lvl=1)


def road_wheel(g, S, outer=1, spare=False):
    """Tekerlek (yerel eksende: merkez 0, mil x, dış yüz +x*outer): askeri arazi lastiği (ok biçimi kertik dişli, omuzdan
    yanağa inen tırnaklar), tek parça disk jant (dış halkada 8 yuvarlak delik, ortası kabarık; Kubinka fotoğrafları),
    8 bijon, göbek kapağı ve 8 küçük cıvata, arkada fren kampanası."""
    R, Rr, hw = S.R, S.RIM, S.TW / 2
    sgn = outer
    Rc = R - 0.016
    D = Rc - Rr

    def rr(f):
        return Rr + f * D
    prof = [(Rr + 0.008, -0.80 * hw), (rr(0.20), -0.94 * hw), (rr(0.42), -hw), (rr(0.68), -0.97 * hw), (rr(0.83), -0.88 * hw),
            (rr(0.94), -0.73 * hw), (Rc, -0.56 * hw), (Rc, 0.56 * hw), (rr(0.94), 0.73 * hw), (rr(0.83), 0.88 * hw), (rr(0.68), 0.97 * hw),
            (rr(0.42), hw), (rr(0.20), 0.94 * hw), (Rr + 0.008, 0.80 * hw), (Rr + 0.004, 0.0)]
    lathe(g, (0, 0, 0), 'x', prof, RUBBER_C, RUBBER, n=40, closed=True, lvl=0)
    NL = 0 if 'nolug' in _DENE else 24
    bm = bmesh.new()
    secs = [(0.10 * hw, Rc - 0.005, Rc + 0.017, 0.0, 1.0), (0.56 * hw, Rc - 0.007, Rc + 0.015, 0.05, 1.0),
            (0.83 * hw, rr(0.89) - 0.008, rr(0.89) + 0.016, 0.085, 0.95), (0.98 * hw, rr(0.66) - 0.006, rr(0.66) + 0.010, 0.10, 0.8)]
    for k in range(NL):
        for half in (-1, 1):
            th0 = 2 * math.pi * (k + (0.5 if half > 0 else 0.0)) / NL
            ring = []
            for (t, rb, rt, dth, wf) in secs:
                w = 0.030 / R * wf
                th = th0 + dth
                quad = []
                for (r_, sg) in ((rb, -1), (rb, 1), (rt, 1), (rt, -1)):
                    a = th + sg * w
                    quad.append(bm.verts.new((half * t, r_ * math.sin(a), r_ * math.cos(a))))
                ring.append(quad)
            for i in range(len(ring) - 1):
                A, B = ring[i], ring[i + 1]
                for j in range(1, 4):          # j = 0: dişin altı, lastiğin içinde kalır (gizli yüz)
                    j2 = (j + 1) % 4
                    bm.faces.new((A[j], A[j2], B[j2], B[j]))
            bm.faces.new(ring[0][::-1])
            bm.faces.new(ring[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    g.put(bm, RUBBER_C, RUBBER, lvl=1)
    lathe(g, (0, 0, 0), 'x', [(Rr + 0.022, -0.88 * hw), (Rr + 0.008, -0.84 * hw), (Rr - 0.004, -0.72 * hw), (Rr - 0.006, 0.72 * hw),
                              (Rr + 0.008, 0.84 * hw), (Rr + 0.022, 0.88 * hw)], None, PAINT, n=36, lvl=0)
    td = sgn * 0.028
    # Altı iri pencere (Kubinka BTR-152A fotoğrafı: dış halkada yuvarlak köşeli, çevresel uzun delikler, ~0,11 m)
    rd = 0.205 * Rr / 0.254
    holes = []
    for k in range(6):
        th0 = 2 * math.pi * k / 6 + math.pi / 6
        h = []
        for j in range(16):
            t = 2 * math.pi * j / 16
            c, s_ = math.cos(t), math.sin(t)
            da = 0.27 * math.copysign(abs(c) ** 0.55, c)
            dr = 0.030 * Rr / 0.254 * math.copysign(abs(s_) ** 0.55, s_)
            h.append(((rd + dr) * math.cos(th0 + da), (rd + dr) * math.sin(th0 + da)))
        holes.append(h)
    r_out, r_step, r_in, r_hub = Rr - 0.004, 0.165 * Rr / 0.254, 0.150 * Rr / 0.254, 0.085
    ring_o = [(r_out * math.cos(2 * math.pi * k / 48), r_out * math.sin(2 * math.pi * k / 48)) for k in range(48)]
    ring_s = [(r_step * math.cos(2 * math.pi * k / 32), r_step * math.sin(2 * math.pi * k / 32)) for k in range(32)]
    ring_i = [(r_in * math.cos(2 * math.pi * k / 32), r_in * math.sin(2 * math.pi * k / 32)) for k in range(32)]
    ring_h = [(r_hub * math.cos(2 * math.pi * k / 16), r_hub * math.sin(2 * math.pi * k / 16)) for k in range(16)]

    def P3(p, t):
        return (t, p[0], p[1])
    tb = td - sgn * 0.008
    bm = bmesh.new()
    vm = {}
    holed(bm, vm, [P3(p, td) for p in ring_o], [[P3(p, td) for p in h] for h in holes] + [[P3(p, td) for p in ring_s]], (sgn, 0, 0))
    for h in holes:
        n_ = len(h)
        cc = Vector((0, sum(p[0] for p in h) / n_, sum(p[1] for p in h) / n_))
        for j in range(n_):
            a, b = h[j], h[(j + 1) % n_]
            ma = Vector((0, (a[0] + b[0]) / 2, (a[1] + b[1]) / 2))
            addf(bm, vm, [P3(a, td), P3(b, td), P3(b, tb), P3(a, tb)], tuple((cc - ma).normalized()))
    g.put(bm, None, PAINT, lvl=0)
    bm = bmesh.new()
    vm = {}
    holed(bm, vm, [P3(p, tb) for p in ring_o], [[P3(p, tb) for p in h] for h in holes] + [[P3(p, tb) for p in ring_s]], (-sgn, 0, 0))
    g.put(bm, None, PAINT, lvl=0)
    ti = td + sgn * 0.022
    # kabarık basamak (koni): yüzleri dışa bakacak biçimde elle
    bm = bmesh.new()
    vm = {}
    for k in range(32):
        a0, a1 = 2 * math.pi * k / 32, 2 * math.pi * (k + 1) / 32
        q = [(td, r_step * math.cos(a0), r_step * math.sin(a0)), (td, r_step * math.cos(a1), r_step * math.sin(a1)),
             (ti, r_in * math.cos(a1), r_in * math.sin(a1)), (ti, r_in * math.cos(a0), r_in * math.sin(a0))]
        am = (a0 + a1) / 2
        addf(bm, vm, q, (sgn * 0.6, math.cos(am), math.sin(am)))
    g.put(bm, None, PAINT, lvl=0)
    bm = bmesh.new()
    vm = {}
    holed(bm, vm, [P3(p, ti) for p in ring_i], [[P3(p, ti) for p in ring_h]], (sgn, 0, 0))
    g.put(bm, None, PAINT, lvl=0)
    cyl(g, (ti + sgn * 0.005, 0, 0), 0.092, 0.01, 'x', None, PAINT, n=20, lvl=1)
    cyl(g, (ti + sgn * 0.03, 0, 0), 0.078, 0.05, 'x', None, PAINT, n=20, lvl=0, bev=0.005)
    if not spare:
        lathe(g, (ti + sgn * 0.055, 0, 0), (sgn, 0, 0), [(0.062, 0.0), (0.060, 0.012), (0.05, 0.026), (0.028, 0.034), (0.0, 0.036)], None, PAINT,
              n=16, lvl=1)
    with g.lvl(2):
        for k in range(8):
            a = 2 * math.pi * k / 8
            nut(g, (ti, 0.118 * math.sin(a), 0.118 * math.cos(a)), (sgn, 0, 0), 0.028, col=None, cls=PAINT, washer=True)
            a2 = a + math.pi / 8
            rv(g, (ti + sgn * 0.055, 0.070 * math.sin(a2), 0.070 * math.cos(a2)), (sgn, 0, 0), 0.008, col=None, cls=PAINT)
    if spare:
        cyl(g, (ti + sgn * 0.08, 0, 0), 0.018, 0.10, 'x', BRIGHT_C, BRIGHT, n=8, pat=P_THREAD, lvl=1)
        for k in range(3):
            a = 2 * math.pi * k / 3
            box(g, (ti + sgn * 0.066, 0.05 * math.sin(a), 0.05 * math.cos(a)), (0.012, 0.10, 0.03), STEEL_C, STEEL, M=Rx(-a), lvl=1)
        cyl(g, (ti + sgn * 0.09, 0, 0), 0.034, 0.03, 'x', STEEL_C, STEEL, n=6, lvl=1)
        box(g, (ti + sgn * 0.112, 0, 0), (0.012, 0.16, 0.022), STEEL_C, STEEL, bev=0.004, lvl=1)
    else:
        cyl(g, (-sgn * 0.044, 0, 0), 0.205 * Rr / 0.254, 0.112, 'x', CHASSIS, PAINT, n=24, lvl=1)


def wheels(g, S):
    for za in ZA:
        tr = S.TRACK if za > 0 else S.TRACK_R
        for s in (1, -1):
            c = (s * tr / 2, S.R, za)
            WHEELS.append((c, s, 'x'))
            with g.at(Tr(*c)):
                road_wheel(g, S, outer=s)
            g.oil.append(((s * (tr / 2 + 0.08), S.R - 0.04, za), 0.09))


# ================================================================ iç donanım
def interior(g, S):
    # Kabin: iki oturak (sürücü solda), alçak arkalıklar, direksiyon, gösterge paneli, pedallar, kollar, yangın söndürücü
    # Kabin üstü açık: oturaklar uzak görünüşte de kalır (düzey 0), minderin altındaki ve oturağın üstündeki gizli yüzler yok
    # (yoksa kara pişip uzak görünüşte açığa çıkıyorlardı)
    for s in (1, -1):
        x = s * 0.47
        box(Drop(g, (0, 1, 0)), (x, 1.06, 0.52), (0.42, 0.34, 0.36), None, PAINT, bev=0.01, lvl=0)
        box(Drop(g, (0, -1, 0)), (x, 1.265, 0.53), (0.44, 0.07, 0.42), LEATHER_SEAT, LEATHER, bev=0.025, lvl=0)
        box(g, (x, 1.39, 0.355), (0.44, 0.33, 0.07), LEATHER_SEAT, LEATHER, bev=0.025, lvl=0, M=Rx(-0.12))
    box(g, (0.0, 1.45, ZC - T - 0.03), (1.50, 0.20, 0.05), None, PAINT, bev=0.008, lvl=1)
    for k, xx in enumerate((0.30, 0.40, 0.50, 0.60, 0.20)):
        gauge(g, (xx, 1.47, ZC - T - 0.056), (0, 0.15, -1), (0, 1, 0), 0.03, needle=0.4 + 0.7 * k, lvl=1)
    wc = Vector((0.47, 1.60, 0.93))
    ax = Vector((0, 0.80, -0.60)).normalized()
    cylp(g, (0.47, 1.08, ZC - 0.08), tuple(wc - ax * 0.03), 0.025, 0x2C2E2C, STEEL, n=10, lvl=1)
    with g.at(Tr(*wc) @ frame(tuple(ax))):
        torus(g, (0, 0, 0), 'z', 0.235, 0.014, 0x1C1C1A, BLACK, n=24, m=5, lvl=1)
        for k in range(3):
            a = math.radians(90 + 120 * k)
            cylp(g, (0, 0, 0), (0.225 * math.cos(a), 0.225 * math.sin(a), -0.012), 0.009, 0x2A2A28, BLACK, n=6, lvl=1)
        cyl(g, (0, 0, 0.005), 0.04, 0.03, 'z', 0x1C1C1A, BLACK, n=12, lvl=1)
    for xx in (0.33, 0.47, 0.60):
        cylp(g, (xx, CFL + 0.01, ZC - 0.12), (xx, CFL + 0.16, ZC - 0.22), 0.01, STEEL_C, STEEL, n=6, lvl=2)
        box(g, (xx, CFL + 0.165, ZC - 0.23), (0.06, 0.012, 0.08), STEEL_C, STEEL, lvl=2, pat=P_TREAD)
    for p0, p1 in (((0.12, CFL, 0.80), (0.16, 1.42, 0.72)), ((0.04, CFL, 0.78), (0.0, 1.30, 0.70)), ((-0.05, CFL, 0.80), (-0.08, 1.28, 0.74)),
                   ((0.20, CFL, 0.60), (0.22, 1.18, 0.66))):
        lever(g, p0, p1, 0.011, knob=0.024, lvl=1)
    cyl(g, (-1.00, 1.25, 1.20), 0.065, 0.38, 'y', EXT_RED, PAINT, n=14, lvl=1, bev=0.01)
    lathe(g, (-1.00, 1.44, 1.20), 'y', [(0.06, 0.0), (0.03, 0.04), (0.018, 0.06), (0.0, 0.07)], 0x2A2A28, BLACK, n=10, lvl=1)
    for y in (1.12, 1.36):
        box(g, (-1.06, y, 1.20), (0.05, 0.03, 0.15), None, PAINT, lvl=2)
    # Kabin arkalıklarının arkasında alçak ara duvar (iki yüz ayrı ada) ve üst şerit
    xi = W - T - 0.005
    yp = 1.30
    skin(g, [([(xi, CFL, Z0 + 0.003), (-xi, CFL, Z0 + 0.003), (-xi, yp, Z0 + 0.003), (xi, yp, Z0 + 0.003)], (0, 0, 1))])
    skin(g, [([(xi, FL, Z0 - 0.005), (-xi, FL, Z0 - 0.005), (-xi, yp, Z0 - 0.005), (xi, yp, Z0 - 0.005)], (0, 0, -1)),
             ([(xi, yp, Z0 + 0.003), (-xi, yp, Z0 + 0.003), (-xi, yp, Z0 - 0.005), (xi, yp, Z0 - 0.005)], (0, 1, 0))])
    # Asker bölmesi: teker yuvası üstünde sıralar (ahşap oturak; yuvanın tek kapağı odur, uzak görünüşte de kalır), arkalık
    # şeridi (duvara bakan yüzü yok), dikmeler
    for s in (1, -1):
        X = (lambda p: p) if s > 0 else mx
        box(Drop(g, (0, -1, 0)), X(((0.60 + W - T) / 2, 1.235, -1.60)), (W - T - 0.60, 0.05, 1.98), WOOD_C, WOOD, bev=0.008, lvl=0)
        box(Drop(g, (s, 0, 0)), X((W - T - 0.02, 1.55, -1.60)), (0.03, 0.16, 1.90), WOOD_C, WOOD, bev=0.008, lvl=0)
        for z in (-0.75, -1.60, -2.45):
            box(g, X((W - T - 0.03, 1.40, z)), (0.012, 0.30, 0.04), None, PAINT, lvl=1)
    # arka duvarın iki dikmesi uzak görünüşte de kalır (yoksa duvarda iki kara iz), duvara oturan yüzleri atılır
    for x in (-0.25, 0.25):
        box(Drop(g, (0, 0, -1)), (x, 1.45, ZR + T + 0.02), (0.05, 1.05, 0.04), None, PAINT, lvl=0)


# ================================================================ bütün araç
def vehicle(g, S):
    RUST_SRC.clear()
    WHEELS.clear()
    hull(g, S)
    hull_under(g, S)
    welds(g, S)
    doors(g, S)
    windscreen(g, S)
    ports(g, S)
    fuel_fillers(g, S)
    tarp_fittings(g, S)
    radiator(g, S)
    bumper(g, S)
    lights(g, S)
    fenders(g, S)
    rear(g, S)
    side_kit(g, S)
    grab_handles(g, S)
    exhaust(g, S)
    chassis(g, S)
    wheels(g, S)
    interior(g, S)
    g.oil.append(((0.0, 0.82, 2.2), 0.35))     # motor karın levhası altı


# ================================================================ boya kancası (koşucunun eskitmesinden önce)
def paint_common(P, S, tips=(), wear=1.0):
    """Sahada kullanılmış araç: lastik dişlerinde kuru toprak ve çamur keki, jantta çamur halkası, teker sıçrama yelpazeleri,
    çamurluk altı ve şaside kek, egzoz isi, yakıt kapağı lekesi, menteşe ve cıvata altında pas akıntısı, basamak kabartmaları,
    elle aşınan yerler, öteki namluların ağız isi (koşucu yalnız TIP'i isler)."""
    x, y, z = P.x, P.y, P.z
    cov = P.cover
    C, Hh = P.C, P.H
    K = P.K
    lin, mix, fbm = P.lin_hex, P.mix, P.fbm
    hi, n2 = P.hi, P.n2
    base = cov & (P.pid == P.PID['base'])
    rubber = cov & (P.cls == K.RUBBER)
    painted = cov & ((P.cls == K.PAINT) | (P.cls == K.BLACK))
    MUD, DUST = lin(MUD_C), lin(DUST_C)
    EARTH = lin(0x6E6250)
    pat = P.pat
    one = np.ones((1, 1, 3), np.float32)

    def where(m, a, b):
        return np.where(m[..., None], a, b)
    # --- basamak kabartmaları (P_DIMPLE): şaşırtmalı ızgarada yuvarlak tümsek; tepeleri aşınmış
    dm = cov & (np.abs(pat - P_DIMPLE) < 0.5)
    if dm.any():
        sp = 0.045
        row = np.floor(z / sp)
        u = (x / sp + 0.5 * (row % 2)) % 1.0 - 0.5
        v = (z / sp) % 1.0 - 0.5
        r = np.sqrt(u * u + v * v) * sp
        bump = np.clip(1 - r / 0.0135, 0, 1)
        Hh = Hh + 0.0018 * np.sqrt(bump) * dm
        # tümsek tepeleri yer yer koyu çeliğe aşınmış (eskiden açık gri ve sık: koşucunun üst yüz tozuyla beyaz duruyordu),
        # aralarında sıkışmış toprak
        worn = dm & (bump > 0.55) & (hi > 0.45)
        C = where(worn, mix(C, lin(0x575B5F) * (0.8 + 0.4 * hi)[..., None], 0.5), C)
        P.GL = P.GL + 0.25 * worn
        pack = dm & (bump < 0.05)
        C = where(pack, mix(C, mix(DUST, MUD, 0.5) * (0.85 + 0.3 * n2)[..., None], 0.35 + 0.25 * fbm(x * 9, y * 9, z * 9 + 4, 2)), C)
    # --- elle aşınan yerler (P_WORN): incelmiş boya, yer yer çıplak çelik, parlak
    wm = cov & (np.abs(pat - P_WORN) < 0.5)
    if wm.any():
        w = np.clip((fbm(x * 30, y * 30, z * 30, 2) - 0.40) / 0.22, 0, 1)
        C = where(wm, mix(C * 1.12, lin(0x7E8084) * (0.8 + 0.4 * hi)[..., None], 0.6 * w), C)
        P.GL = P.GL + 0.3 * wm * w
    # --- tekerler: lastikte toprak ve kek, jantta çamur halkası
    hw = S.TW / 2
    Rc = S.R - 0.016
    near_wheel = np.zeros(x.shape, bool)
    for (c, s, axis) in WHEELS:
        cx, cy, cz = c
        if axis == 'x':
            ax_ = (x - cx) * s
            rad = np.sqrt((y - cy) ** 2 + (z - cz) ** 2)
        else:
            ax_ = cz - z
            rad = np.sqrt((x - cx) ** 2 + (y - cy) ** 2)
        # yalnız tekerin kendi parçaları (lastik, jant, göbek, fren kampanası): gövde yanı bu bölgeye girmesin (eskiden girip
        # tekerlerin üstünde temiz bir yay bırakıyordu)
        zone = (rad < S.R + 0.012) & (ax_ > -0.13) & (ax_ < 0.17)
        near_wheel |= zone
        spare = axis != 'x'
        k_mud = 0.35 if spare else 1.0
        m = rubber & zone
        if m.any():
            # lastik koyu kalır: yalnız diş aralarında (küçük ölçekli AO, sırt bölgesi) sıkışmış toprak; omuzda ve sırtta toz,
            # yanakta jante doğru incelen ince toz; seyrek kek. Teker döndüğü için kir jante göre halkalıdır; koşucu yere yakın
            # tozu ekler. (Eskiden toprak büyük ölçekli AO'dan yanağın tamamına yayılıyor, tekerler düz bej duruyordu.)
            crown = np.clip((rad - (Rc - 0.05)) / 0.05, 0, 1)
            sideR = np.clip((rad - S.RIM) / (Rc - S.RIM), 0, 1)
            groove = np.clip((0.90 - P.AOS) / 0.30, 0, 1) * np.clip((rad - (Rc - 0.08)) / 0.03, 0, 1)
            nn = fbm(x * 9 + cx * 3, y * 9 + 1.7, z * 9 + cz * 3, 3)
            packed = np.clip(groove * (0.45 + 0.6 * nn), 0, 0.8) * k_mud
            C = where(m, mix(C, EARTH * (0.8 + 0.35 * hi)[..., None], packed), C)
            film = (0.03 + 0.17 * sideR ** 2 + 0.22 * crown) * (0.55 + 0.75 * fbm(x * 4, y * 4 + 3, z * 4 + 1, 2))
            C = where(m, mix(C, DUST * (0.8 + 0.3 * n2)[..., None], np.clip(film, 0, 0.40)), C)
            ck = np.clip((fbm(x * 14 + 1, y * 14 + 2, z * 14 + 3, 3) - (0.64 if not spare else 0.76)) / 0.06, 0, 1) * m * (rad > S.RIM + 0.05)
            C = mix(C, MUD * (0.75 + 0.4 * hi)[..., None], 0.75 * ck)
            Hh = Hh + 0.0016 * ck
        md = painted & zone & (rad < S.RIM + 0.012)
        if md.any():
            ring = np.clip((rad - 0.07) / (S.RIM - 0.07), 0, 1)
            amt = (0.18 + 0.5 * ring) * (0.45 + 0.8 * fbm(x * 6 + 2, y * 6, z * 6 + 5, 2)) * k_mud
            C = where(md, mix(C, mix(DUST, MUD, 0.45) * (0.85 + 0.3 * n2)[..., None], np.clip(amt, 0, 0.8)), C)
            spl = np.clip((fbm(x * 24 + 4, y * 24, z * 24 + 2, 2) - 0.64) / 0.06, 0, 1) * md * (ring > 0.25)
            C = mix(C, MUD * (0.8 + 0.3 * hi)[..., None], 0.7 * k_mud * spl)
    # --- teker sıçraması: tekerin arkasında ve üstünde, tekere bakan dış yüzlerde (gövde yanı, basamak, çamurluk). Yumuşak
    #     geçişli toz-çamur örtüsü ve kümelenmiş benekler; tekerden uzaklaştıkça ve yükseldikçe seyrelir. 105 px/m'de bir benek
    #     en az ~3 cm: keskin eşikli iri leke "kamuflaj" gibi duruyordu, geçişler yumuşak.
    spray = np.zeros(x.shape, np.float32)
    for (c, s, axis) in WHEELS:
        if axis != 'x':
            continue
        cx, cy, cz = c
        dy_, dz_ = y - cy, z - cz
        r_ = np.sqrt(dy_ * dy_ + dz_ * dz_)
        dr = np.maximum(r_ - S.R, 0)
        behind = np.clip(-dz_ / (r_ + 1e-3), 0, 1)
        f = np.clip(1 - dr / 0.8, 0, 1) ** 1.6 * (0.5 + 0.5 * behind) * np.clip((cy + S.R + 0.30 - y) / 0.50, 0, 1) * ((x * s) > 0.25)
        spray = np.maximum(spray, f.astype(np.float32))
    low = base & painted & ~near_wheel
    C = where(low, mix(C, mix(DUST, MUD, 0.30) * (0.85 + 0.3 * n2)[..., None], np.clip(0.42 * spray ** 1.2, 0, 0.42)), C)
    clump = np.clip((fbm(x * 16 + 3, y * 16 + 1, z * 16 + 8, 3) - (0.75 - 0.20 * spray)) / 0.07, 0, 1) * np.clip((spray - 0.2) / 0.3, 0, 1)
    dots = np.clip((fbm(x * 38 + 5, y * 38 + 2, z * 38 + 1, 2) - (0.74 - 0.16 * spray)) / 0.06, 0, 1) * np.clip((spray - 0.08) / 0.25, 0, 1)
    sp = np.clip(np.maximum(0.75 * clump, 0.6 * dots), 0, 0.8) * low
    C = mix(C, MUD * (0.8 + 0.4 * hi)[..., None], sp)
    Hh = Hh + 0.0008 * sp
    # alt gövde: yerden yukarı incelen toz örtüsü ve yağmurun aşağı indirdiği toz izleri (dik yüzlerde)
    vertp = low & (np.abs(P.ny) < 0.5)
    drip = fbm(x * 11 + 2, y * 1.3 + 5, z * 11 + 7, 3)
    band = np.clip((1.18 - y) / 0.60, 0, 1) ** 1.3 * (0.35 + 0.65 * drip) + \
        np.clip((drip - 0.60) / 0.2, 0, 1) * np.clip((1.60 - y) / 0.7, 0, 1) * 0.35
    C = where(vertp, mix(C, mix(DUST, MUD, 0.25) * (0.88 + 0.24 * n2)[..., None], np.clip(band * 0.52, 0, 0.56)), C)
    # alta bakan yüzler (çamurluk içi, etek altı, karın): çamur örtüsü ve kuru kek
    under = low & (P.ny < -0.3) & (y < 1.3)
    cakeU = np.clip((fbm(x * 9 + 2, y * 9 + 5, z * 9, 3) - 0.42) / 0.10, 0, 1) * under
    C = where(under, mix(C, MUD * (0.8 + 0.4 * hi)[..., None], 0.40), C)
    C = mix(C, EARTH * (0.8 + 0.4 * hi)[..., None], 0.6 * cakeU)
    Hh = Hh + 0.0015 * cakeU
    # şasi ve alt takım (siyah boya): toz ve kuru çamur
    chs = painted & base & np.all(np.abs(C - lin(CHASSIS)) < 0.02, axis=-1) & (y < 1.1)
    if chs.any():
        a = np.clip(0.30 + 0.45 * (fbm(x * 5, y * 5 + 2, z * 5 + 1, 3) - 0.3), 0.15, 0.7)
        C = where(chs, mix(C, mix(DUST, MUD, 0.5) * (0.8 + 0.4 * hi)[..., None], a), C)
    # --- egzoz isi: uç borusundan geriye ve aşağıya yelpaze (gövde yanı, basamak altı, etek)
    ex = EXHAUST_TIP
    along = np.clip(ex[2] + 0.05 - z, 0, None)
    near_side = (x > 0.7) & (np.abs(x - ex[0]) < 0.6)
    width = 0.07 + 0.22 * along
    so = np.exp(-((y - (ex[1] + 0.05 + 0.10 * along)) / width) ** 2) * np.exp(-along / 0.9) * (z < ex[2] + 0.06) * near_side
    so = so * (0.7 + 0.5 * fbm(x * 7, y * 7, z * 7 + 9, 3))
    C = mix(C, lin(0x16130F) * one, (np.clip(so * 1.2, 0, 0.88) * (cov & base))[..., None])
    P.GL = P.GL - 0.1 * so * base
    # susturucu ve borular: ısıdan yanmış siyah boya, pas kahvesi ve kül grisi lekeler; uç borusunun ağzı is
    muf = cov & base & painted & (np.abs(x - 0.74) < 0.30) & (y < 1.05) & (y > 0.45) & (z > 0.30) & (z < 1.60) & \
        np.all(np.abs(C - lin(CHASSIS)) < 0.02, axis=-1)
    if muf.any():
        hn = fbm(x * 11 + 4, y * 11 + 2, z * 11 + 6, 3)
        C = where(muf, mix(C, lin(0x4A3324) * (0.75 + 0.45 * hi)[..., None], np.clip(0.25 + 0.7 * (hn - 0.35), 0.15, 0.85)), C)
        ash = muf & (fbm(x * 23, y * 23 + 7, z * 23 + 1, 2) > 0.66)
        C = where(ash, mix(C, lin(0x77706A), 0.45), C)
        P.GL = P.GL - 0.08 * muf
    tipd = np.sqrt((x - ex[0]) ** 2 + (y - ex[1]) ** 2 + (z - ex[2]) ** 2)
    C = mix(C, lin(0x0E0C0A) * one, (np.clip(1 - tipd / 0.07, 0, 1) * cov)[..., None] * 0.9)
    # --- yakıt kapağı lekesi: kapaktan aşağı inen koyu, parlak iz
    for s in (1, -1):
        fz, fy = 0.085, 1.094
        side = cov & base & ((x * s) > W - 0.02) & (np.abs(P.nx) > 0.6)
        wig = 0.02 * np.sin(y * 31 + s) + 0.012 * (fbm(x * 3, y * 20, z * 3, 2) - 0.5)
        dz = np.abs(z - fz - wig)
        st = side & (y < fy - 0.03) & (y > fy - 0.42) & (dz < 0.035 + 0.05 * (fy - y))
        a = np.clip(1 - (fy - y) / 0.42, 0, 1) * np.clip(1 - dz / (0.035 + 0.05 * (fy - y)), 0, 1)
        C = where(st, mix(C, lin(0x241D14), np.clip(0.55 * a, 0, 0.6)), C)
        P.GL = P.GL + 0.35 * st * a
        rim_ = side & (np.sqrt((y - fy) ** 2 + (z - fz) ** 2) < 0.13) & (np.sqrt((y - fy) ** 2 + (z - fz) ** 2) > 0.095)
        C = where(rim_, mix(C, lin(0x2A2218), 0.35), C)
    # --- pas akıntısı: menteşe, kıskaç ve cıvata altında dik yüzlerde
    # (eski sürüm maskenin dışında negatif tabanın kesirli kuvvetini alıyordu: NaN, albedonun çoğu siyah çıkıyordu)
    vert = cov & painted & (np.abs(P.ny) < 0.35)
    RUST = lin(0x6B3B1F)
    acc = np.zeros(x.shape, np.float32)
    for (p, w, L) in RUST_SRC:
        px, py, pz = p
        L = max(L, 0.02)
        dyv = py - y
        m = vert & (dyv > 0) & (dyv < L) & (np.abs(x - px) < 0.25) & (np.abs(z - pz) < 0.25)
        if not m.any():
            continue
        r_ = np.clip(dyv / L, 0, 1)
        dh = np.sqrt((x - px) ** 2 + (z - pz) ** 2)
        wig = np.maximum(w * (1 + 0.6 * r_) + 0.004 * np.sin(dyv * 60 + px * 13), 1e-3)
        a = np.clip(1 - dh / wig, 0, 1) * (1 - r_) ** 1.3
        acc = np.maximum(acc, np.where(m, a, 0).astype(np.float32))
    if acc.any():
        a = np.clip(0.7 * acc * (0.6 + 0.6 * fbm(x * 40, y * 12, z * 40, 2)), 0, 0.7)
        C = mix(C, RUST * (0.75 + 0.4 * hi)[..., None], a)
    # --- öteki namluların ağız isi
    gun = cov & ((P.pid == P.PID['pitch']) | (P.pid == P.PID['recoil']))
    SOOT_R = 0.45
    for t in tips[1:]:
        tw = np.array(P.PITCH) + np.array(t)
        d2 = np.sqrt((x - tw[0]) ** 2 + (y - tw[1]) ** 2 + (z - tw[2]) ** 2)
        s2 = np.clip(1 - d2 / SOOT_R, 0, 1) ** 1.5 * gun * (0.7 + 0.3 * n2)
        C = mix(C, lin(0x17150F) * one, (0.85 * s2)[..., None])
    # --- koşucunun yağmur izlerini üçte bire indir: geniş dik levhaları baştan başa kaplayan 7 cm'lik şeritler oluklu sac
    #     gibi duruyordu (gerçekte seyrek ve ince). Koşucu boyayı (1 - r) ile çarpar (toplar.py, "Yağmur izi"); burada aynı
    #     gürültüyle önceden (1 - 0,30 r) / (1 - r) ile çarpılır, şeritler %30 güçte kalır.
    stk = fbm(x * 13 + 5.0, y * 0.55, z * 13, 3)
    side_ = 1 - np.clip((np.abs(P.ny) - 0.35) / 0.35, 0, 1)
    msk = cov & ((P.cls == K.PAINT) | (P.cls == K.BLACK) | (P.cls == K.CONCRETE) | (P.cls == K.STEEL))
    r_ = 0.26 * wear * side_ * msk * np.clip((stk - 0.47) / 0.22, 0, 1)
    C = C * ((1 - 0.30 * r_) / np.maximum(1 - r_, 0.05))[..., None]
    nb = int((~np.isfinite(C)).any(axis=-1).sum() + (~np.isfinite(Hh)).sum())
    print('BTR BOYA: NaN piksel', nb, flush=True)
    if nb:
        C, Hh = np.nan_to_num(C, nan=0.05), np.nan_to_num(Hh, nan=0.0)
    P.C, P.H = C, Hh
