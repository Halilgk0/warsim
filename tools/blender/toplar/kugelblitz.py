# Flakpanzer IV "Kugelblitz" (1944-45): ayrıntılı model (2026-12-23). Kaynaklar ve ölçüler S/arac/cikti/kugelblitz/plan.md,
# veriler S/arac/veri/kugelblitz.md.
# Gövde ve yürüyüş takımı ortak modülden (_pz4.py): Pz IV Ausf. J gövdesi (Zimmerit yok, DKW yardımcı motoru yok, dört lastik
# bandajlı dönüş makarası, döküm avara), arkada iki dik Flammentöter (Berlin'deki tareti atılmış araç), çamurlukların arkasında
# eğik uzun kapak, yedek bakla yok, far sol ön köşede; kule ekseni Pz IV kule yuvasının 0,35 m önünde (gövde geride kurulur),
# tavanda R 0,93 delik ve dar bilezik, sürücü ve telsizci kapakları 45° döndürülmüş.
#   - Taret (yaw): sabit "yaka", 30 mm levhadan 32° içe yatık kesik koni (tabanda R 1,04); önde ve yanlarda kenar 2,10 m,
#     arkada 2,28 m (S geçişli); önde namlu kovanları için iki U oyuk (dik yanlı, dibi tabana dek), aralarında kaldırma tutamaklı
#     dil; yanlarda dik kaynak dikişleri, arkada kaldırma kulakları; içte taban flanşı, sepet duvarı ve tabanı (Kiel'deki taret).
#   - Top (pitch): R 0,78 küre; düz üst yüz, ön üst eğik yüz, namlu kovanlarının çıktığı dik ön yüz (cıvatalı), alt arka giriş
#     ağzı (iç levhayla kapalı); üstte arkadan menteşeli komutan kapağı ve periskobu, yuvarlak kapak, ön kenarda iki görüş
#     yarığı; plaka kenarlarında kaynak dikişleri; iki namlu kovanı (dipte flanş, önde bilezik, yanda saplama).
#   - Geri tepen kısım (recoil): iki 3 cm MK 103 namlusu, bilezik ve delikli namlu freni.
# Boya ve işaretler paint kancasında: Dunkelgelb üstüne Olivgrün ve Rotbraun (püskürtme kenarlı), Balkenkreuz üst gövde
# yanlarında, yakanın içi ve sepet kamuflajsız; palet, çamur, toz, egzoz ve namlu isi, el ile aşınmış boya.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import bmesh
from mathutils import Vector, Matrix
from toplar_kit import *
import _pz4 as H

SPEC = H.Spec(ausf='J', zimmerit=False, rollers=4, idler='cast', exhaust='flame', aux=False, drum=False, spare=0,
              tools='kugelblitz', ring_r=0.93, vents=True, glacis_links=0, ring_z=0.35, race='narrow', hatches='corner',
              headlight=(1.17, 1.98, 0.06), rear_flap=True)
BOYA = H.DGELB             # RAL 7028 Dunkelgelb
PRIMER = 0x5C3A2E          # RAL 8012 kırmızı-kahve astar
WEAR = 1.0
DUST = 0x9A8A6E
MUD = 0x4C3E2E
RUST = 0x6B3B1F
BEVEL = 0.008
SOOT = 0.001               # koşucunun tek namlu isi kapalı: iki namlunun isi paint kancasında
SOOT_R = 0.30
LOD_TRIS = (26000, 4900)   # yakadaki görünmez pay (lod_fodder) uzak görünüşte ~4,2 bin üçgen alır, çöktürmede silinir

PITCH = (0.0, 1.80, 0.0)   # topun merkezi (Sovyet çizimi: 1,81 m; köken taretin ekseni)
GX, GY, MZ = 0.21, 0.12, 2.20      # namlu eksenleri 420 mm yan yana, merkezin 0,12 m üstünde (yerde 1,92 m), ağız 2,20 m önde
TIP = (GX, GY, MZ)
TIPS = [(GX, GY, MZ), (-GX, GY, MZ)]
ELEV = (-7.0, 80.0)        # armedconflicts.com (valka): −7…+80°, 20°/sn; çekili 3 cm Flak 103/38 −10…+80°
RECOIL = (0.05, 0.05)      # tahmin (MK 103'ün geri tepmesi belgelenmiş değil)

UP, DOWN, FWD, BACK = H.UP, H.DOWN, H.FWD, H.BACK
IN = H.INT_C
D = 0x2E3133               # koyu çelik

# ---------------------------------------------------------------- yaka (yaw) ölçüleri (plan.md)
CB, CR0, CK, CT = 1.70, 1.04, 0.625, 0.035   # taban yüksekliği, tabanda dış yarıçap, yükseldikçe daralma, yatay et (30 mm, 32°)
CF, CRR = 2.10, 2.28                          # ön/yan kenar, arkadaki yüksek kenar
S0, S1 = 102.0, 122.0                         # S geçişi (önden derece)
NC, NW = 0.21, 0.125                          # U oyukların ekseni |x| ve yarı eni
UC = 1.825                                    # U dibinin merkezi (dip tabanda)
NU = 8
PX = 0.42                                     # sabit x sütunlu ön bölge
FL_R = 0.93                                   # flanşın iç yarıçapı (gövdenin bileziği üstünde)
BASK_R, BASK_Y = 0.92, 0.95                   # sepet duvarı ve tabanı

# ---------------------------------------------------------------- top (pitch) ölçüleri, PITCH'e göre
BR = 0.78
TOP = 0.60
NS, DS = Vector((0.0, 0.883, 0.469)).normalized(), 0.587     # ön üst eğik yüz
FZ = 0.69                                                     # dik ön yüz (kovanlar; kovan flanşı yüzün içinde kalsın)
NR, DR = Vector((0.0, -0.802, -0.597)).normalized(), 0.62     # alt arka giriş ağzı (−7..+80°'de hep yakanın tabanının altında)
DARK = 0x2A2621                                               # topun içi (gölgede)
SLR, SL1 = 0.10, 1.16                                         # kovan yarıçapı ve ön ucu
HX, HZ, HW, HL = -0.10, -0.17, 0.19, 0.17                     # komutan kapağı: merkez ve yarı boyları (üst yüzde)


def r_out(y):
    return CR0 - CK * (y - CB)


def rim_y(th):
    a = abs(math.degrees(th))
    if a <= S0:
        return CF
    if a >= S1:
        return CRR
    t = (a - S0) / (S1 - S0)
    return CF + (CRR - CF) * t * t * (3 - 2 * t)


class Col:
    """Yakanın bir sütunu: önde sabit x ('x': U oyukların dik yanları sabit x düzlemi olsun), öbür yerde sabit açı ('t').
    notch: U oyuğun içindeki sütun (yalnız tabandan U dibine)."""

    def __init__(self, kind, v, yu=None):
        self.kind, self.v, self.notch = kind, v, yu is not None
        if self.notch:
            self.rows = [CB, (CB + yu) / 2, yu]
        else:
            top = rim_y(v) if kind == 't' else CF
            self.rows = [CB, (CB + UC) / 2, UC] + [UC + (top - UC) * k / 3 for k in (1, 2, 3)]

    def pt(self, y, ins=0.0):
        r = r_out(y) - ins
        if self.kind == 'x':
            return Vector((self.v, y, math.sqrt(r * r - self.v * self.v)))
        return Vector((r * math.sin(self.v), y, r * math.cos(self.v)))


def collar_cols():
    """Sütun aralığı uzak görünüşlerin düzlemsel çözülmesine göre: 7,5° (komşu yüzler arası 6,4°: 6°'lik uzak çözülmede
    birleşmez), S geçişinde 3,75° (3,2°: 3°'lik orta çözülmede birleşmez). 4° aralıkta 6° çözülme yanları 60°'lik eğri
    çokgenlere çeviriyor, yaka uzak görünüşte topun içine çöküyordu."""
    side = [math.radians(t) for t in [36.0 + 7.5 * k for k in range(9)] + [99.75 + 3.75 * k for k in range(7)] +
            [129.75 + 7.5 * k for k in range(7)]]
    cols = [Col('t', -math.pi)] + [Col('t', -t) for t in reversed(side)]

    def notch(sg):
        out = []
        for k in range(1, NU):
            ph = math.pi * k / NU
            out.append(Col('x', sg * NC - NW * math.cos(ph), max(UC - NW * math.sin(ph), CB + 0.004)))
        return out

    cols += [Col('x', x) for x in (-PX, -0.3775, -(NC + NW))]
    cols += notch(-1)
    cols += [Col('x', x) for x in (-(NC - NW), -0.0425, 0.0, 0.0425, NC - NW)]
    cols += notch(1)
    cols += [Col('x', x) for x in (NC + NW, 0.3775, PX)]
    cols += [Col('t', t) for t in side]
    return cols


def _quad(bm, vs, want):
    f = bm.faces.new(vs)
    f.normal_update()
    if f.normal.dot(Vector(want)) < 0:
        f.normal_flip()


def collar(g):
    """Yaka tek kapalı kabuk: dış yüz, iç yüz, kenar, U oyukların yanları ve dipleri, taban ortak köşelerle tek ağda (tek
    renk). Açık iki yüzey (dış ve iç ayrı ağ) uzak görünüşlerin seyreltmesinde parçalanıyordu. İç yüz paint kancasında
    yönünden bulunup kamuflajsız boyanır."""
    cols = collar_cols()
    n = len(cols)
    bm = bmesh.new()
    VO = [[bm.verts.new(c.pt(y)) for y in c.rows] for c in cols]
    VI = [[bm.verts.new(c.pt(y, CT)) for y in c.rows] for c in cols]
    for i in range(n):
        j = (i + 1) % n
        A, B = cols[i], cols[j]
        full = not (A.notch or B.notch)
        for r in range(5 if full else 2):
            m = (VO[i][r].co + VO[j][r + 1].co) / 2
            _quad(bm, (VO[i][r], VO[j][r], VO[j][r + 1], VO[i][r + 1]), (m.x, 0.0, m.z))
            _quad(bm, (VI[i][r], VI[j][r], VI[j][r + 1], VI[i][r + 1]), (-m.x, 0.0, -m.z))
        if full:
            _quad(bm, (VO[i][-1], VO[j][-1], VI[j][-1], VI[i][-1]), UP)
        _quad(bm, (VO[i][0], VO[j][0], VI[j][0], VI[i][0]), DOWN)
    # U oyukların dik yanları (sabit x) ve yuvarlak dipleri
    for i, c in enumerate(cols):
        if c.notch:
            continue
        nxt, prv = cols[(i + 1) % n].notch, cols[i - 1].notch
        if nxt or prv:
            d = 1.0 if nxt else -1.0
            for r in range(2, 5):
                _quad(bm, (VO[i][r], VO[i][r + 1], VI[i][r + 1], VI[i][r]), (d, 0.0, 0.0))
    i = 0
    while i < n:
        if cols[i].notch and not cols[i - 1].notch:
            j = i
            while cols[j].notch:
                j += 1
            seq = [i - 1] + list(range(i, j)) + [j]
            xc = (cols[i - 1].v + cols[j].v) / 2
            for (a, b) in zip(seq, seq[1:]):
                m = (VO[a][2].co + VO[b][2].co) / 2
                _quad(bm, (VO[a][2], VO[b][2], VI[b][2], VI[a][2]), (xc - m.x, UC - m.y, 0.0))
            i = j
        i += 1
    g.put(bm, None, PAINT)
    # Taban: kabuğun içinde kalan alt yüz (gövdenin bileziğinin 5 mm üstünde) ve içte flanşın üstü
    circ = lambda R: [(R * math.cos(2 * math.pi * k / 64), R * math.sin(2 * math.pi * k / 64)) for k in range(64)]
    Mb = Matrix(((1, 0, 0, 0), (0, 0, 1, CB), (0, 1, 0, 0), (0, 0, 0, 1)))
    H.ring_flat(g, circ(CR0 - CT), FL_R, Mb, True, None, PAINT, n=64, sectors=8)
    Mt = Matrix(((1, 0, 0, 0), (0, 0, 1, CB + 0.0015), (0, 1, 0, 0), (0, 0, 0, 1)))
    H.ring_flat(g, circ(CR0 - CT + 0.001), FL_R, Mt, False, IN, PAINT, n=64, sectors=8)
    H.lathe_o(g, (0, CB, 0), 'y', [(FL_R, 0.0), (FL_R, 0.0015)], 'rad-', IN, PAINT, n=64, lvl=1)
    collar_fittings(g)


def surf_frame(th, y):
    """Yakanın dış yüzünde th açısında, y yüksekliğinde nokta, dışa normal, yüzey boyunca yukarı yön ve yatay teğet."""
    r = r_out(y)
    c = Vector((r * math.sin(th), y, r * math.cos(th)))
    nrm = Vector((math.sin(th), CK, math.cos(th))).normalized()
    up = Vector((-CK * math.sin(th), 1.0, -CK * math.cos(th))).normalized()
    tan = Vector((math.cos(th), 0.0, -math.sin(th)))
    return c, nrm, up, tan


def collar_fittings(g):
    with g.lvl(1):
        # Dilin üstünde kaldırma tutamağı (Kiel'deki taret, önden)
        c, nrm, up, tan = surf_frame(0.0, 2.035)
        H.u_handle(g, c - nrm * 0.002, (1, 0, 0), nrm, 0.07, 0.035, r=0.009)
        # Arkadaki yüksek bölümde kaldırma kulakları: yüzey boyunca dik duran U, ayaklarında kaynaklı tabanlar
        for s in (1, -1):
            c, nrm, up, tan = surf_frame(s * math.radians(128), 2.165)
            H.u_handle(g, c - nrm * 0.002, up, nrm, 0.10, 0.055, r=0.012)
            for d in (-0.05, 0.05):
                with g.at(H.plane_M(c + up * d, up, -tan)):
                    box(H.Drop(g, (0, 0, -1)), (0, 0, 0.004), (0.035, 0.045, 0.008), None, PAINT, bev=0.002)
        # Yanlarda dik kaynak dikişleri (levha birleşimi)
        for s in (1, -1):
            th = s * math.radians(75)
            pts = []
            for y in (CB + 0.012, 1.90, CF - 0.006):
                c, nrm, up, tan = surf_frame(th, y)
                pts.append(tuple(c + nrm * 0.0015))
            H.weld(g, pts, r=0.007)
        # Yakanın tabana kaynağı
        pts = []
        for k in range(49):
            th = 2 * math.pi * k / 48
            c, nrm, up, tan = surf_frame(th, CB + 0.006)
            pts.append(tuple(c + nrm * 0.002))
        H.weld(g, pts, r=0.0075, lvl=2)


def lod_fodder(g, n=46, s=0.002):
    """Uzak görünüş payı (görünmez): yakanın arka duvarının içinde, iki yüzün tam ortasında, yüzeye paralel 9 cm'lik
    'yumurta kolisi' yama (2 mm ızgara, 0,36 mm kabartma; her dörtgen düzlemsel, komşular arası ~20°: 3°/6°'lik çözülme
    birleştiremez). Koşucu bütün parçalara aynı çöktürme oranını uyguluyor (orta ~0,28, uzak ~0,16); yaka parçasında
    yakadan ucuz üçgen olmadığı için oran yakanın kendisini yiyor, koni dörtyüzlüye dönüyordu (Blender'ın ikinci dereceden
    hatası alan ağırlıksız: ince bölünmüş düzgün koninin çöküşü ~1e-5, küçük parçalarınki daha pahalı). Bu yamanın çöküşü
    ~1e-7: seyreltme önce onu siler, orta görünüşte yaka bütün, uzakta ~%85'i kalır."""
    c, nrm, up, tan = surf_frame(math.pi, 2.0)
    c = c - nrm * (0.5 * CT / math.sqrt(1.0 + CK * CK))      # duvarın dik kalınlığının ortası (~15 mm her iki yüzden)
    a = 0.18 * s
    bm = bmesh.new()
    V = [[bm.verts.new(c + tan * ((i - n / 2) * s) + up * ((j - n / 2) * s) + nrm * (a * ((i % 2) + (j % 2) - 1)))
          for j in range(n + 1)] for i in range(n + 1)]
    for i in range(n):
        for j in range(n):
            bm.faces.new((V[i][j], V[i + 1][j], V[i + 1][j + 1], V[i][j + 1]))
    g.put(bm, None, PAINT, lvl=0)


def basket(g):
    """Taretin sepeti (ışık sızmasın): içe bakan duvar ve baklava sac taban (kamuflajsız). Taban düzey 0: uzak görünüşte
    topla yaka arasındaki aralıktan gövdenin içi (arka yüzü atılan alt levha, yani zemin) görünmesin."""
    with g.lvl(1):
        H.lathe_o(g, (0, 0, 0), 'y', [(BASK_R, BASK_Y), (BASK_R, CB - 0.005)], 'rad-', IN, PAINT, n=40)
    H.lathe_o(g, (0, BASK_Y, 0), 'y', [(BASK_R, 0.0), (0.0, 0.0)], 'ax+', IN, PAINT, n=40, pat=P_TREAD)


# ================================================================ top (pitch)
def _order(vs, nv):
    c = sum((v.co for v in vs), Vector()) / len(vs)
    a = nv.orthogonal().normalized()
    b = nv.cross(a)
    return sorted(vs, key=lambda v: math.atan2((v.co - c).dot(b), (v.co - c).dot(a)))


def ball(g):
    """Küre dört düzlemle kesilir (üst, ön üst eğik, dik ön, alt arka); üç kesik düz levha yüzüyle, alt arka giriş ağzı iç
    renkli koyu levhayla kapanır. Levha kenarlarında kaynak dikişleri."""
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=48, v_segments=24, radius=BR)
    bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(math.pi / 2, 3, 'Y'))   # kutuplar yanlarda (x)
    planes = [(Vector((0, 1, 0)), TOP), (NS, DS), (Vector((0, 0, 1)), FZ), (NR, DR)]
    for (nv, d) in planes:
        geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
        bmesh.ops.bisect_plane(bm, geom=geom, dist=1e-7, plane_co=nv * d, plane_no=nv, clear_outer=True)
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-6)
    bnd = [v for v in bm.verts if any(len(e.link_faces) < 2 for e in v.link_edges)]
    loops = []
    for (nv, d) in planes:
        loops.append(_order([v for v in bnd if abs(v.co.dot(nv) - d) < 2e-5], nv))
    for k in range(3):
        f = bm.faces.new(loops[k])
        f.normal_update()
        if f.normal.dot(planes[k][0]) < 0:
            f.normal_flip()
    rear = [tuple(v.co) for v in loops[3]]
    weld_loops = [[tuple(v.co) for v in loops[k]] for k in range(3)]
    g.put(bm, None, PAINT)
    H.face(g, rear, tuple(NR), DARK)
    # Kaynak dikişleri: üç levhanın kenarları (kürenin dışına yarı gömük)
    for lp in weld_loops:
        pts = [tuple(Vector(p) * 1.0015) for p in lp]
        H.weld(g, pts + [pts[0]], r=0.0065)


def top_hatch(g):
    """Komutan kapağı (arkadan menteşeli; Kiel'de açık duran kapağın üstünde periskop) ve periskop başı."""
    with g.at(Tr(0, TOP, 0)):
        prism(H.Drop(g, DOWN), [(HX + p[0], HZ + p[1]) for p in rrect(-HW, -HL, HW, HL, 0.04, 3)], 0.0, 0.025, 'xz', None, PAINT,
              bev=0.006)
        with g.lvl(1):
            for dx in (-0.11, 0.11):
                box(H.Drop(g, DOWN), (HX + dx, 0.006, HZ - HL - 0.015), (0.07, 0.012, 0.05), None, PAINT, bev=0.003)
                hinge(g, (HX + dx, 0.02, HZ - HL - 0.012), (1, 0, 0), 0.014, 0.08, knuckles=2)
            H.u_handle(g, (HX, 0.025, HZ + HL - 0.055), (1, 0, 0), UP, 0.10, 0.03)
            box(g, (HX + 0.13, 0.031, HZ + HL - 0.03), (0.05, 0.012, 0.03), STEEL_C, STEEL)
        # Periskop: kapakta yuvarlak taban, başlık, öne bakan cam, üstte koruma
        pz = HZ + 0.02
        cyl(H.Drop(g, DOWN), (HX, 0.032, pz), 0.065, 0.014, 'y', None, PAINT, n=16, bev=0.003)
        box(H.Drop(g, DOWN), (HX, 0.078, pz), (0.13, 0.08, 0.09), None, PAINT, bev=0.008)
        with g.lvl(1):
            box(g, (HX, 0.085, pz + 0.0455), (0.10, 0.035, 0.002), GLASS_C, GLASS)
            box(g, (HX, 0.112, pz + 0.035), (0.14, 0.01, 0.04), None, PAINT, bev=0.002)
            tube(g, [(HX - 0.075, 0.025, pz - 0.05), (HX - 0.075, 0.125, pz - 0.03), (HX + 0.075, 0.125, pz - 0.03),
                     (HX + 0.075, 0.025, pz - 0.05)], 0.008, None, PAINT, n=6)
        with g.lvl(2):
            for (dx, dz) in ((-0.14, -0.12), (0.14, -0.12), (-0.14, 0.12), (0.14, 0.12)):
                H.nut(g, (HX + dx, 0.025, HZ + dz), UP, 0.016)


def top_fittings(g):
    """Üst yüzde yuvarlak kapak (Kiel: sol önde), eğik yüzün üst kenarında iki görüş yarığı."""
    with g.at(Tr(0, TOP, 0)):
        cyl(H.Drop(g, DOWN), (0.22, 0.006, -0.05), 0.10, 0.012, 'y', None, PAINT, n=24, bev=0.004)
        with g.lvl(2):
            for k in range(6):
                a = 2 * math.pi * k / 6 + 0.3
                H.nut(g, (0.22 + 0.08 * math.cos(a), 0.012, -0.05 + 0.08 * math.sin(a)), UP, 0.014)
    o = Vector((0.0, TOP, (DS - NS.y * TOP) / NS.z))
    v = Vector((0.0, -NS.z, NS.y))
    with g.at(H.plane_M(o, (-1, 0, 0), v)):
        for a in (-0.16, 0.16):
            box(H.Drop(g, (0, 0, -1)), (a, 0.07, 0.014), (0.12, 0.05, 0.028), None, PAINT, bev=0.006)
            with g.lvl(1):
                box(g, (a, 0.07, 0.0285), (0.085, 0.012, 0.002), 0x141516, BLACK)


def gun_face(g):
    """Dik ön yüz: kenarında cıvatalar (sökülen kovan levhası; kugel-2'de sağ kenarda sıra), iki namlu kovanı."""
    with g.lvl(2):
        for k in range(20):
            a = 2 * math.pi * k / 20 + 0.08
            px, py = 0.31 * math.cos(a), 0.31 * math.sin(a)
            if py > 0.24 or min(math.hypot(px - sx * GX, py - GY) for sx in (1, -1)) < 0.135:
                continue
            H.nut(g, (px, py, FZ), FWD, 0.020)
    for s in (1, -1):
        x = s * GX
        cylp(g, (x, GY, FZ - 0.04), (x, GY, SL1 - 0.06), SLR, None, PAINT, n=24, caps=False)
        H.lathe_o(g, (x, GY, FZ), 'z', [(SLR + 0.018, 0.0), (SLR + 0.018, 0.014), (SLR + 0.004, 0.024)], 'prof', None, PAINT, n=24)
        H.lathe_o(g, (x, GY, SL1 - 0.06), 'z', [(SLR, 0.0), (SLR + 0.008, 0.006), (SLR + 0.008, 0.054), (SLR + 0.002, 0.06),
                                                  (0.040, 0.06)], 'prof', None, PAINT, n=24)
        H.disc(g, (x, GY, SL1 - 0.012), 'z', 0.041, 0x141516, BLACK, n=16)
        with g.lvl(1):
            cyl(g, (x + s * (SLR + 0.006), GY, 0.94), 0.017, 0.014, 'x', None, PAINT, n=10, bev=0.003)
            H.weld(g, [(x + (SLR + 0.019) * math.cos(2 * math.pi * k / 24), GY + (SLR + 0.019) * math.sin(2 * math.pi * k / 24),
                        FZ + 0.002) for k in range(25)], r=0.006)


def barrels(g):
    """İki 3 cm MK 103 namlusu: kovandan çıkan namlu, bilezik, delikli namlu freni (koyu çelik)."""
    for (tx, ty, tz) in TIPS:
        cylp(g, (tx, ty, SL1 - 0.12), (tx, ty, 1.86), 0.030, None, PAINT, n=16, r2=0.026)
        cyl(g, (tx, ty, 1.50), 0.033, 0.045, 'z', None, PAINT, n=16, bev=0.004)
        H.lathe_o(g, (tx, ty, 1.86), 'z', [(0.026, 0.0), (0.0335, 0.004), (0.0355, 0.012), (0.0355, 0.322), (0.0335, 0.336), (0.026, 0.34),
                                            (0.014, 0.34), (0.014, 0.32), (0.0, 0.32)], 'prof', D, STEEL, n=16, pat=P_PERF)


def build(g):
    with g.part('base'):
        H.hull(g, SPEC)
    with g.part('yaw'):
        collar(g)
        basket(g)
        lod_fodder(g)
    with g.part('pitch'):
        ball(g)
        top_hatch(g)
        top_fittings(g)
        gun_face(g)
    with g.part('recoil'):
        barrels(g)


# ================================================================ boya (paint kancası)
# Kamuflaj: Dunkelgelb üstüne Olivgrün ve Rotbraun lekeler (yumuşak, zerrecikli kenar; Berlin'deki aracın fotoğrafında
# yumuşak kenarlı lekeler). Pusu noktaları Kugelblitz için belgeli değil: yok. Zimmerit yok (Eylül 1944'ten sonraki gövde).
# Balkenkreuz: üst gövde yanlarının arkasında (Pz IV araçlarında ordunun uygulaması; Kugelblitz fotoğraflarında görülmüyor),
# arka levhada yok (Berlin aracının arkası). Yakanın içi ve sepet kamuflajsız Dunkelgelb, kenardan içe biraz püskürtme taşar.
ZC = SPEC.ring_z
CROSSES = [((H.SUP_X, 1.445, -0.38 - ZC), (1, 0, 0), 0.32), ((-H.SUP_X, 1.445, -0.38 - ZC), (-1, 0, 0), 0.32)]
# El ve ayakla aşınan yerler (oyun ekseni): köşe kapaklarının tutamağı, iç kenarı ve menteşesi, motor kapaklarının tutamakları
HANDWEAR = [((s * 0.535, H.ROOF_Y + 0.03, 1.515 - ZC), 0.10, 1.0) for s in (1, -1)] + \
           [((s * 0.443, H.ROOF_Y + 0.02, 1.423 - ZC), 0.13, 0.7) for s in (1, -1)] + \
           [((s * 0.807, H.ROOF_Y + 0.02, 1.787 - ZC), 0.07, 0.6) for s in (1, -1)] + \
           [((s * 0.37 + d, H.DECK_Y + 0.02, -1.72 - ZC), 0.08, 0.9) for s in (1, -1) for d in (-0.15, 0.15)]


def paint(P):
    print('GIZLI doku (AO dolduruldu)', H.unhide_ao(P))
    Q = H.Paint(P)
    base, yaw, pit = Q.part('base'), Q.part('yaw'), Q.part('pitch')
    gun = Q.part('pitch', 'recoil')
    pnt = Q.cls == PAINT
    boya = Q.mark(H.DGELB) & pnt
    zim = Q.mark(H.ZIM_C) & pnt
    inn = Q.mark(H.INT_C) & pnt
    x, y, z = Q.x, Q.y, Q.z
    # Yakanın iç yüzü: kabuk tek renkle kuruldu, yönünden bulunur (eksene bakan yüz, tabanın üstünde)
    rr = np.sqrt(x * x + z * z)
    cin = yaw & boya & ((Q.nx * x + Q.nz * z) / np.maximum(rr, 1e-6) < -0.5) & (y > CB + 0.003)
    # Dış yüzler: kamuflaj, haçlar
    ei = np.flatnonzero((base | yaw | pit) & (boya | zim) & ~(inn | cin))
    zsum, bsum = float(Q.lin(H.ZIM_C).sum()), float(Q.lin(H.DGELB).sum())
    k = (Q.s[ei] / np.where(zim[ei], zsum, bsum)).astype(np.float32)
    ao, ar, q = Q.camo(ei, cov=(0.30, 0.25), w=0.018)
    Q.paint_camo(ei, k, ao, ar)
    hb = ei[base[ei]]
    for (c, n, span) in CROSSES:
        Q.cross(hb, c, n, span)
    # İç yüzler: düz Dunkelgelb; yakanın kenarından içe taşan püskürtme
    ii = np.flatnonzero(inn)
    ki = (Q.s[ii] / float(Q.lin(H.INT_C).sum())).astype(np.float32)
    Q.recolor(ii, ki)
    ci = np.flatnonzero(cin)
    kc = (Q.s[ci] / float(Q.lin(H.DGELB).sum())).astype(np.float32)
    jj, kk = np.concatenate([ii, ci]), np.concatenate([ki, kc])
    th = np.arctan2(x[jj], z[jj])
    ad = np.degrees(np.abs(th))
    t = np.clip((ad - S0) / (S1 - S0), 0, 1)
    rim = CF + (CRR - CF) * t * t * (3 - 2 * t)
    top = yaw[jj] & (y[jj] > rim - 0.16)
    bi = jj[top]
    if len(bi):
        a2, r2, _ = Q.camo(bi, q=q)
        f = (H._ss(rim[top] - 0.16, rim[top], y[bi]) * 0.55).astype(np.float32)
        Q.paint_camo(bi, kk[top], a2 * f, r2 * f)
    # Sepet tabanı: toz ve kir
    fi = ii[(Q.ny[ii] > 0.7) & (y[ii] < 1.2)]
    if len(fi):
        Q.mixc(fi, Q.lin(H.DUST_C)[None] * (0.85 + 0.3 * Q.hi[fi])[:, None], 0.25 + 0.30 * Q.nz_(fi, 5.0, (3.0, 1.0, 8.0), 3))
        Q.mixc(fi, Q.lin(H.GRIME_C)[None] * np.ones((len(fi), 1), np.float32), 0.15 + 0.25 * Q.nz_(fi, 14.0, (6.0, 2.0, 1.0), 2))
    # Gövdenin kirlenmesi (palet, çamur, toz, alev söndürücüler, egzoz isi, çamurluk üstü)
    H.weather_pz4(Q, SPEC, base)
    # Yakanın dibinde ve topun alt yarısında toz (yakanın içine yağan toz, gövdeden sıçrayan çamur)
    yi = np.flatnonzero(yaw & pnt & ~inn & (y < CB + 0.12))
    Q.mixc(yi, Q.lin(H.DUST_C)[None] * (0.85 + 0.3 * Q.hi[yi])[:, None], 0.30 * H._ss(CB + 0.12, CB, y[yi]))
    # Kapak kenarları ve tutamaklar
    pi = np.flatnonzero(base & pnt)
    for (c, r, kk) in HANDWEAR:
        Q.handwear(pi, c, r, k=kk)
    gi_ = np.flatnonzero(pit & pnt)
    py = PITCH[1] + TOP
    Q.handwear(gi_, (HX, py + 0.03, HZ + HL - 0.055), 0.11, k=1.0)
    Q.handwear(gi_, (HX, py + 0.02, HZ), 0.24, k=0.5, seed=2.0)
    # Yakanın arka kenarı (mürettebat arkadan tırmanır)
    ti = np.flatnonzero(yaw & pnt & ~inn & (y > CRR - 0.08))
    for (kk, a) in ((0.9, math.pi), (0.6, math.radians(150)), (0.6, -math.radians(150))):
        rr = r_out(CRR) - CT / 2
        Q.handwear(ti, (rr * math.sin(a), CRR, rr * math.cos(a)), 0.30, k=kk, seed=a)
    # İki namlunun ağzında is
    gi = np.flatnonzero(gun)
    for tt in TIPS:
        Q.soot(gi, (PITCH[0] + tt[0], PITCH[1] + tt[1], PITCH[2] + tt[2]), SOOT_R, up=1.0, k=0.85)
