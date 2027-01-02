# Uçaksavar toplarının ayrıntılı Blender modelleri için geometri kitaplığı (2026-12-19; toplar.py kullanır, her top
# tools/blender/toplar/<top>.py'de kurulur). Bütün ölçüler oyun ekseninde, metre: x yan (+x nişancının solu), y yukarı,
# z namlu yönü. Top dinlenme duruşunda kurulur: dönüş 0, namlu yatay (+z).
#
# Her yüzün bilgisi: renk (sRGB onaltılık; None = topun boyası), malzeme sınıfı (aşağıda), parça (base sabit taban, yaw dönen
# kısım, pitch beşik, recoil geri tepen namlu kümesi), ayrıntı düzeyi (0 her uzaklıkta, 1 yakın ve orta, 2 yalnız yakın) ve
# doku deseni (aşağıda). Dönüşümler yığını: `with g.at(M):` içinde kurulan her şey M ile taşınır.
import bpy, bmesh, math
from contextlib import contextmanager
from mathutils import Vector, Matrix
from mathutils.geometry import tessellate_polygon

# Malzeme sınıfları
PAINT, STEEL, BRIGHT, BRASS, COPPER, WOOD, CANVAS, RUBBER, GLASS, DIAL, LEATHER, BLACK, CONCRETE, ROPE, EARTH = range(1, 16)
CLASS_NAMES = {PAINT: 'boya', STEEL: 'koyu çelik', BRIGHT: 'parlak çelik', BRASS: 'pirinç', COPPER: 'bakır', WOOD: 'ahşap',
               CANVAS: 'kanvas', RUBBER: 'lastik', GLASS: 'cam', DIAL: 'kadran', LEATHER: 'deri', BLACK: 'siyah boya',
               CONCRETE: 'beton', ROPE: 'ip', EARTH: 'toprak'}
# Doku desenleri (pişirmede yüzeye kabartma ve renk): yok, baklava sac, tırtıl, delikli sac, kalas, kanvas örgüsü, vida dişi,
# lastik dişi, kaynak dikişi
P_NONE, P_TREAD, P_KNURL, P_PERF, P_PLANK, P_WEAVE, P_THREAD, P_TYRE, P_WELD = range(9)
PARTS = ('base', 'yaw', 'pitch', 'recoil')

# Sık renkler
STEEL_C, BRIGHT_C, BRASS_C, COPPER_C, RUBBER_C, BLACK_C = 0x34373A, 0x8A8F94, 0xB58A3C, 0xA0603A, 0x1D1E1F, 0x202224
WOOD_C, CANVAS_C, LEATHER_C, GLASS_C, DIAL_C, ROPE_C = 0x6B5A3C, 0x6E6A52, 0x3A2C22, 0x24303A, 0xE8E4D8, 0x8C7A5A

ID = Matrix.Identity(4)


def Tr(x=0.0, y=0.0, z=0.0):
    return Matrix.Translation((x, y, z))


def Rx(a):
    return Matrix.Rotation(a, 4, 'X')


def Ry(a):
    return Matrix.Rotation(a, 4, 'Y')


def Rz(a):
    return Matrix.Rotation(a, 4, 'Z')


def Sc(x, y, z):
    return Matrix.Diagonal((x, y, z, 1.0))


def V(*a):
    return Vector(a[0]) if len(a) == 1 else Vector(a)


def frame(axis):
    """Ekseni z'ye çeviren dönüşümün tersi: yerel z → axis (yerel x, y ona dik). axis 'x', 'y', 'z' ya da vektör."""
    if isinstance(axis, str):
        axis = {'x': (1, 0, 0), 'y': (0, 1, 0), 'z': (0, 0, 1)}[axis]
    a = Vector(axis).normalized()
    up = Vector((0, 1, 0)) if abs(a.y) < 0.95 else Vector((1, 0, 0))
    x = up.cross(a).normalized()
    y = a.cross(x).normalized()
    m = Matrix.Identity(4)
    for i in range(3):
        m[i][0], m[i][1], m[i][2] = x[i], y[i], a[i]
    return m


def look(p0, p1):
    """p0'da, yerel z'si p1'e bakan dönüşüm ve aradaki uzunluk."""
    p0, p1 = Vector(p0), Vector(p1)
    return Tr(*p0) @ frame(p1 - p0), (p1 - p0).length


class Gun:
    """Bir topun üçgenleri ve yüz bilgileri; pişirme toplar.py'de."""

    def __init__(self, gid, paint, J):
        self.gid = gid
        self.paint = paint
        self.J = J
        self.V, self.F = [], []
        self.fcol, self.fcls, self.flvl, self.fpart, self.fpat, self.fwc = [], [], [], [], [], []
        self._part, self._lvl, self._pat = 0, 0, None
        self.Ms = [ID.copy()]
        # Parça eksenleri (topun kökünde, dinlenme duruşunda): beşik ve geri tepen kısım kendi ekseninde kurulur
        self.pivots = {'base': (0.0, 0.0, 0.0), 'yaw': (0.0, 0.0, 0.0), 'pitch': (0.0, 0.0, 0.0), 'recoil': (0.0, 0.0, 0.0)}
        # Parça adları (sıra parça kimliğidir); bağlantılar (link) her biri iki parça ekler: la<i>, lb<i>
        self.parts = list(PARTS)
        # Bağlantılar: (A, B) dönen kısımda A, beşikte B (dinlenme duruşunda, mutlak)
        self.links = []
        # Paralel parçalar (lp<i>): dönen kısımda kendi ekseni çevresinde beşikle aynı açıyla döner (dişliyle bağlı nişangâh)
        self.pars = []
        # Kendi başına dönen parçalar (sp<i>, arama radarının anteni) ve atılınca kaybolanlar (ms<i>, raydaki füze); 2027-01-02
        self.spins = []
        self.stores = []
        # Yükseliş sınırları (derece; toplar.py modülün ELEV'inden yazar): bağlantı boyları bunlara göre seçilir
        self.elev = (-5.0, 88.0)
        # Yağ lekeleri (pişirmede koyu ve parlak): (merkez, yarıçap)
        self.oil = []
        # Kadranlar: (merkez, normal, yukarı, yarıçap, ibre açısı) — pişirmede kadran çizgileri ve ibre
        self.dials = []
        # Yazı/şerit gibi düz işaretler: (merkez, normal, yukarı, en, boy, renk)
        self.marks = []

    # ---- bağlam
    @contextmanager
    def part(self, name):
        """Parça bağlamı: içinde kurulanlar o parçaya yazılır, koordinatlar parçanın ekseninde (beşik: muylu ekseni).
        Bağlantı parçalarında (la<i>, lb<i>) koordinatlar mutlaktır (topun kökü, dinlenme duruşu)."""
        old = self._part
        self._part = self.parts.index(name)
        self.Ms.append(ID.copy() if name[:2] in ('la', 'lb', 'lp', 'sp') else Tr(*self.pivots[name]))
        try:
            yield
        finally:
            self.Ms.pop()
            self._part = old

    def link(self, A, B):
        """İki uçlu bağlantı (denge silindiri, kol): A dönen kısımda (kundak), B beşikte, ikisi de mutlak ve dinlenme
        duruşunda. Döndürür (la, lb): 'la' A çevresinde döner (gövde: hep A'dan B'ye bakar), 'lb' B ile beşiğe bağlı gider
        ve aynı açıyla döner (kol). Oyunda da öyle (structures.ts LinkNode). İçlerinde `with g.part(la):` mutlak koordinatla."""
        i = len(self.links)
        la, lb = f'la{i}', f'lb{i}'
        self.parts += [la, lb]
        self.pivots[la] = tuple(A)
        self.pivots[lb] = tuple(B)
        self.links.append((tuple(A), tuple(B)))
        return la, lb

    def parallel(self, P):
        """Dönen kısımda P ekseni (x yönünde) çevresinde beşikle aynı açıyla dönen parça (yükseliş kadranına dişliyle bağlı
        doğrudan atış dürbünü gibi). Döndürür parça adı 'lp<i>'; içinde koordinatlar mutlak."""
        i = len(self.pars)
        name = f'lp{i}'
        self.parts.append(name)
        self.pivots[name] = tuple(P)
        self.pars.append(tuple(P))
        return name

    def spin(self, P):
        """Dönen kısımda (taret) P'den geçen dikey eksen çevresinde kendi başına, sürekli dönen parça: arama radarının anteni.
        Döndürür parça adı 'sp<i>'; içinde koordinatlar mutlak (dinlenme duruşu: anten ileri bakar)."""
        i = len(self.spins)
        name = f'sp{i}'
        self.parts.append(name)
        self.pivots[name] = tuple(P)
        self.spins.append(tuple(P))
        return name

    def store(self):
        """Beşikle yükselen ve oyunda atılınca kaybolan parça: raydaki füze ya da fırlatma kabının kapağı (i. atış i. parça;
        sırası mod.TIPS ile aynı). Döndürür 'ms<i>'; içinde koordinatlar beşik ekseninde (pitch parçası gibi)."""
        i = len(self.stores)
        name = f'ms{i}'
        self.parts.append(name)
        self.pivots[name] = tuple(self.pivots['pitch'])
        self.stores.append(name)
        return name

    def link_at(self, i, elev_deg):
        """Bağlantının B ucu verilen yükselişte (derece): beşik muylu çevresinde döner."""
        A, B = Vector(self.links[i][0]), Vector(self.links[i][1])
        T = Vector(self.pivots['pitch'])
        a = math.radians(elev_deg)
        dy, dz = B.y - T.y, B.z - T.z
        return Vector((B.x, T.y + dy * math.cos(a) + dz * math.sin(a), T.z - dy * math.sin(a) + dz * math.cos(a)))

    def link_span(self, i, steps=48):
        """Bağlantının A–B uzunluğunun yükseliş aralığındaki en azı ve en çoğu."""
        A = Vector(self.links[i][0])
        e0, e1 = self.elev
        d = [(self.link_at(i, e0 + (e1 - e0) * k / steps) - A).length for k in range(steps + 1)]
        return min(d), max(d)

    @contextmanager
    def lvl(self, n):
        old = self._lvl
        self._lvl = max(old, n)
        try:
            yield
        finally:
            self._lvl = old

    @contextmanager
    def pat(self, p):
        old = self._pat
        self._pat = p
        try:
            yield
        finally:
            self._pat = old

    @contextmanager
    def at(self, M):
        self.Ms.append(self.Ms[-1] @ M)
        try:
            yield
        finally:
            self.Ms.pop()

    def world(self, p):
        return self.Ms[-1] @ Vector(p)

    def wdir(self, d):
        return (self.Ms[-1].to_3x3() @ Vector(d)).normalized()

    def put(self, bm, col=None, cls=PAINT, pat=None, wc=None, lvl=None):
        """bmesh'i geçerli dönüşümle ekler (bm serbest bırakılır)."""
        M = self.Ms[-1]
        if M != ID:
            bmesh.ops.transform(bm, matrix=M, verts=bm.verts)
            if M.determinant() < 0:
                bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
        bm.verts.index_update()
        base = len(self.V)
        self.V.extend(tuple(v.co) for v in bm.verts)
        c = self.paint if col is None else col
        p = self._pat if pat is None else pat
        lv = self._lvl if lvl is None else max(self._lvl, lvl)
        for f in bm.faces:
            self.F.append(tuple(base + v.index for v in f.verts))
            self.fcol.append(c)
            self.fcls.append(cls)
            self.flvl.append(lv)
            self.fpart.append(self._part)
            self.fpat.append(p or 0)
            self.fwc.append(wc)
        bm.free()

    def tris(self):
        return sum(len(f) - 2 for f in self.F)


# ---------------------------------------------------------------- yardımcılar (bmesh)
def bevel_bm(bm, off, seg=1, ang=30):
    if off <= 0:
        return
    edges = [e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > math.radians(ang)]
    if edges:
        bmesh.ops.bevel(bm, geom=edges, offset=off, offset_type='OFFSET', segments=seg, profile=0.5, affect='EDGES', clamp_overlap=True)


AXIS = {'z': ID, 'x': Matrix.Rotation(math.pi / 2, 4, 'Y'), 'y': Matrix.Rotation(-math.pi / 2, 4, 'X')}


def _axis(axis):
    return AXIS[axis] if isinstance(axis, str) else frame(axis)


# ---------------------------------------------------------------- temel biçimler
def box(g, c, s, col=None, cls=PAINT, bev=0.0, seg=1, M=None, pat=None, lvl=None):
    """Merkezi c, boyu s olan kutu (M: merkez çevresinde ek dönüşüm)."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=s, verts=bm.verts)
    bevel_bm(bm, min(bev, min(s) * 0.45), seg)
    bmesh.ops.transform(bm, matrix=Tr(*c) @ (M or ID), verts=bm.verts)
    g.put(bm, col, cls, pat, lvl=lvl)


def boxr(g, x0, x1, y0, y1, z0, z1, col=None, cls=PAINT, bev=0.0, seg=1, pat=None, lvl=None):
    box(g, ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), (abs(x1 - x0), abs(y1 - y0), abs(z1 - z0)), col, cls, bev, seg, None, pat, lvl)


def cyl(g, c, r, L, axis='z', col=None, cls=PAINT, n=16, r2=None, bev=0.0, M=None, caps=True, pat=None, lvl=None, wc=None):
    """Merkezi c, ekseni axis ('x','y','z' ya da vektör), boyu L, yarıçapı r (öbür uçta r2) silindir/koni."""
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=caps, cap_tris=False, segments=n, radius1=r, radius2=r if r2 is None else r2, depth=L)
    bevel_bm(bm, bev, 1, 40)
    bmesh.ops.transform(bm, matrix=Tr(*c) @ (M or ID) @ _axis(axis), verts=bm.verts)
    g.put(bm, col, cls, pat, wc, lvl)


def cylp(g, p0, p1, r, col=None, cls=PAINT, n=16, r2=None, bev=0.0, caps=True, pat=None, lvl=None):
    """p0'dan p1'e silindir (r2: p1 ucundaki yarıçap)."""
    p0, p1 = Vector(p0), Vector(p1)
    L = (p1 - p0).length
    if L < 1e-6:
        return
    # create_cone: radius1 alt (-L/2), radius2 üst (+L/2); yerel z ekseni p0→p1
    cyl(g, (p0 + p1) / 2, r, L, p1 - p0, col, cls, n, r2, bev, None, caps, pat, lvl)


def lathe(g, c, axis, prof, col=None, cls=PAINT, n=24, closed=False, M=None, pat=None, lvl=None, a0=0.0, a1=None, wc=None):
    """Profil [(yarıçap, eksen boyunca)] eksen çevresinde döner; yarıçapı 0 olan uç kutup olur. closed: kapalı halka profil.
    a0..a1: yalnız bir yay (radyan; kapalı değilse uçlar açık kalır)."""
    bm = bmesh.new()
    full = a1 is None
    a1 = 2 * math.pi if full else a1
    nseg = n if full else max(1, int(n))
    rings = []
    for (r, t) in prof:
        if r < 1e-7:
            rings.append([bm.verts.new((0, 0, t))])
            continue
        cnt = nseg if full else nseg + 1
        rings.append([bm.verts.new((r * math.cos(a0 + (a1 - a0) * k / nseg), r * math.sin(a0 + (a1 - a0) * k / nseg), t)) for k in range(cnt)])
    pairs = [(i, i + 1) for i in range(len(prof) - 1)] + ([(len(prof) - 1, 0)] if closed else [])
    for i, j in pairs:
        A, B = rings[i], rings[j]
        if len(A) == 1 and len(B) == 1:
            continue
        m = len(A) if len(A) > 1 else len(B)
        steps = m if full else m - 1
        for k in range(steps):
            k2 = (k + 1) % m
            if len(A) == 1:
                bm.faces.new((A[0], B[k2], B[k]))
            elif len(B) == 1:
                bm.faces.new((A[k], A[k2], B[0]))
            else:
                bm.faces.new((A[k], A[k2], B[k2], B[k]))
    if not full and closed and all(len(r_) > 1 for r_ in rings):
        # Kısmi döndürmede kapalı kesitin iki ucu kapatılır (dişli yayı, yarım halka)
        bm.faces.new([r_[0] for r_ in rings])
        bm.faces.new([r_[-1] for r_ in rings][::-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bmesh.ops.transform(bm, matrix=Tr(*c) @ (M or ID) @ _axis(axis), verts=bm.verts)
    g.put(bm, col, cls, pat, wc, lvl)


def torus(g, c, axis, R, r, col=None, cls=PAINT, n=24, m=8, M=None, pat=None, lvl=None, a0=0.0, a1=None):
    prof = [(R + r * math.cos(2 * math.pi * k / m), r * math.sin(2 * math.pi * k / m)) for k in range(m)]
    lathe(g, c, axis, prof, col, cls, n=n, closed=True, M=M, pat=pat, lvl=lvl, a0=a0, a1=a1)


def sphere(g, c, r, col=None, cls=PAINT, n=16, m=8, sy=1.0, M=None, lvl=None, pat=None):
    prof = [(r * math.sin(math.pi * k / m), -r * math.cos(math.pi * k / m) * sy) for k in range(m + 1)]
    prof[0] = (0.0, prof[0][1])
    prof[-1] = (0.0, prof[-1][1])
    lathe(g, c, 'y', prof, col, cls, n=n, M=M, lvl=lvl, pat=pat)


def prism(g, poly, a0, a1, plane, col=None, cls=PAINT, bev=0.0, seg=1, ang=30, M=None, pat=None, lvl=None):
    """2B çokgenin kalınlık verilmiş hâli. plane 'zy': (z, y) noktaları x boyunca a0..a1; 'xy': (x, y) z boyunca; 'xz': (x, z) y boyunca."""
    plate(g, poly, [], a0, a1, plane, col, cls, bev, seg, ang, M, pat, lvl)


def _pl(plane, p, a):
    if plane == 'zy':
        return (a, p[1], p[0])
    if plane == 'xy':
        return (p[0], p[1], a)
    return (p[0], a, p[1])


def plate(g, outer, holes, a0, a1, plane, col=None, cls=PAINT, bev=0.0, seg=1, ang=30, M=None, pat=None, lvl=None):
    """Delikli levha: dış çokgen ve delikler (her biri çokgen), plane düzleminde a0..a1 kalınlıkta."""
    bm = bmesh.new()
    loops = [outer] + list(holes)
    flat = [[Vector((p[0], p[1], 0)) for p in lp] for lp in loops]
    tris = tessellate_polygon(flat)
    allp = [p for lp in loops for p in lp]
    A = [bm.verts.new(_pl(plane, p, a0)) for p in allp]
    B = [bm.verts.new(_pl(plane, p, a1)) for p in allp]
    for t in tris:
        try:
            bm.faces.new((A[t[0]], A[t[1]], A[t[2]]))
            bm.faces.new((B[t[2]], B[t[1]], B[t[0]]))
        except ValueError:
            pass
    off = 0
    for lp in loops:
        k = len(lp)
        for i in range(k):
            j = (i + 1) % k
            try:
                bm.faces.new((A[off + i], A[off + j], B[off + j], B[off + i]))
            except ValueError:
                pass
        off += k
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bevel_bm(bm, bev, seg, ang)
    if M is not None:
        bmesh.ops.transform(bm, matrix=M, verts=bm.verts)
    g.put(bm, col, cls, pat, lvl=lvl)


def circle(cx, cy, r, n=16, a0=0.0):
    return [(cx + r * math.cos(a0 + 2 * math.pi * k / n), cy + r * math.sin(a0 + 2 * math.pi * k / n)) for k in range(n)]


def rrect(x0, y0, x1, y1, r, n=4):
    """Köşeleri yuvarlatılmış dikdörtgen (saat yönünün tersi)."""
    r = min(r, (x1 - x0) / 2, (y1 - y0) / 2)
    pts = []
    for (cx, cy, a) in ((x1 - r, y0 + r, -math.pi / 2), (x1 - r, y1 - r, 0), (x0 + r, y1 - r, math.pi / 2), (x0 + r, y0 + r, math.pi)):
        for k in range(n + 1):
            t = a + (math.pi / 2) * k / n
            pts.append((cx + r * math.cos(t), cy + r * math.sin(t)))
    return pts


def tube(g, pts, r, col=None, cls=STEEL, n=8, caps=True, lvl=None, pat=None, r1=None):
    """Çokgen çizgi boyunca boru (r1: son noktadaki yarıçap; arada doğrusal)."""
    bm = bmesh.new()
    P = [Vector(p) for p in pts]
    if len(P) < 2:
        bm.free()
        return
    tang = []
    for i in range(len(P)):
        if i == 0:
            t = P[1] - P[0]
        elif i == len(P) - 1:
            t = P[-1] - P[-2]
        else:
            t = (P[i + 1] - P[i]).normalized() + (P[i] - P[i - 1]).normalized()
        tang.append(t.normalized())
    u = tang[0].orthogonal().normalized()
    rings = []
    for i, p in enumerate(P):
        t = tang[i]
        u = (u - t * u.dot(t)).normalized()
        w = t.cross(u)
        rr = r if r1 is None else r + (r1 - r) * i / (len(P) - 1)
        rings.append([bm.verts.new(p + rr * (math.cos(2 * math.pi * k / n) * u + math.sin(2 * math.pi * k / n) * w)) for k in range(n)])
    for i in range(len(rings) - 1):
        A, B = rings[i], rings[i + 1]
        for k in range(n):
            k2 = (k + 1) % n
            bm.faces.new((A[k], A[k2], B[k2], B[k]))
    if caps:
        bm.faces.new(rings[0])
        bm.faces.new(rings[-1][::-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    g.put(bm, col, cls, pat, lvl=lvl)


def sweep(g, pts, prof, col=None, cls=PAINT, caps=True, lvl=None, pat=None, up=(0, 1, 0), scale=None):
    """Çokgen çizgi boyunca kapalı 2B kesit (yerel u yana, v yukarı: up'a göre). I kiriş, U profil, köşebent, kayış."""
    bm = bmesh.new()
    P = [Vector(p) for p in pts]
    upv = Vector(up)
    rings = []
    for i, p in enumerate(P):
        if i == 0:
            t = P[1] - P[0]
        elif i == len(P) - 1:
            t = P[-1] - P[-2]
        else:
            t = (P[i + 1] - P[i]).normalized() + (P[i] - P[i - 1]).normalized()
        t.normalize()
        uu = upv.cross(t)
        if uu.length < 1e-6:
            uu = Vector((1, 0, 0)).cross(t)
        uu.normalize()
        vv = t.cross(uu).normalized()
        s = 1.0 if scale is None else scale[i]
        rings.append([bm.verts.new(p + (q[0] * uu + q[1] * vv) * s) for q in prof])
    n = len(prof)
    for i in range(len(rings) - 1):
        A, B = rings[i], rings[i + 1]
        for k in range(n):
            k2 = (k + 1) % n
            bm.faces.new((A[k], A[k2], B[k2], B[k]))
    if caps:
        bm.faces.new(rings[0])
        bm.faces.new(rings[-1][::-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    g.put(bm, col, cls, pat, lvl=lvl)


def ibeam(h, w, tf, tw):
    """I kesit (yükseklik h, başlık eni w, başlık kalınlığı tf, gövde tw), saat yönünün tersi."""
    a, b = w / 2, h / 2
    return [(-a, -b), (a, -b), (a, -b + tf), (tw / 2, -b + tf), (tw / 2, b - tf), (a, b - tf), (a, b), (-a, b), (-a, b - tf),
            (-tw / 2, b - tf), (-tw / 2, -b + tf), (-a, -b + tf)]


def channel(h, w, t):
    """U kesit, açık yüzü -u yönünde."""
    a, b = w / 2, h / 2
    return [(-a, -b), (a, -b), (a, b), (-a, b), (-a, b - t), (a - t, b - t), (a - t, -b + t), (-a, -b + t)]


def angle_iron(a, t):
    return [(0, 0), (a, 0), (a, t), (t, t), (t, a), (0, a)]


# ---------------------------------------------------------------- bağlantı elemanları (yalnız yakın: düzey 2)
HEXNUT_LEGACY = False  # toplar.py topun modülündeki HEXNUT_LEGACY'den kurar


def hexnut(g, c, normal, s, h=None, col=STEEL_C, cls=STEEL, washer=True, lvl=2):
    """Altıgen somun ya da cıvata başı: c yüzeyde, normal dışa; s anahtar ağzı (m)."""
    h = h or s * 0.55
    M = Tr(*c) @ frame(normal)
    # cyl() c'yi M'den önce uygular (dünya ekseninde): yüzeyden kalkış normal boyunca olsun diye M'ye katılır.
    # HEXNUT_LEGACY: 12-19 18:05'ten önce pişen toplar (aa88, aa25j, aa100) eski hâliyle (+z boyunca, yarı gömük) aynı kalsın
    if HEXNUT_LEGACY:
        if washer:
            cyl(g, (0, 0, h * 0.12), s * 0.82, h * 0.24, 'z', col, cls, n=12, M=M, lvl=lvl)
        cyl(g, (0, 0, h * 0.24 + h * 0.5), s / math.sqrt(3), h, 'z', col, cls, n=6, M=M, lvl=lvl, bev=s * 0.06)
        return
    if washer:
        cyl(g, (0, 0, 0), s * 0.82, h * 0.24, 'z', col, cls, n=12, M=M @ Tr(0, 0, h * 0.12), lvl=lvl)
    # Pulsuz somun yüzeye oturur (19:25'e dek pulun kalınlığı kadar havada duruyordu)
    base = h * 0.24 if washer else 0.0
    cyl(g, (0, 0, 0), s / math.sqrt(3), h, 'z', col, cls, n=6, M=M @ Tr(0, 0, base + h * 0.5), lvl=lvl, bev=s * 0.06)


def rivet(g, c, normal, r, col=None, cls=PAINT, lvl=2):
    """Yuvarlak başlı perçin (yarım küre, alçak)."""
    M = Tr(*c) @ frame(normal)
    prof = [(r, 0.0), (r * 0.92, r * 0.28), (r * 0.66, r * 0.52), (r * 0.3, r * 0.64), (0.0, r * 0.66)]
    lathe(g, (0, 0, 0), 'z', prof, col, cls, n=8, M=M, lvl=lvl)


def rivet_line(g, p0, p1, n, normal, r, col=None, cls=PAINT, lvl=2, ends=True):
    p0, p1 = Vector(p0), Vector(p1)
    for k in range(n):
        t = (k + (0 if ends else 0.5)) / max(1, (n - 1) if ends else n)
        rivet(g, p0.lerp(p1, t), normal, r, col, cls, lvl)


def bolt_ring(g, c, axis, R, n, s, col=STEEL_C, cls=STEEL, a0=0.0, lvl=2, washer=False):
    """Flanş cıvataları: c merkezli, axis normalli halkada n somun."""
    M = Tr(*c) @ frame(axis)
    for k in range(n):
        a = a0 + 2 * math.pi * k / n
        p = M @ Vector((R * math.cos(a), R * math.sin(a), 0))
        hexnut(g, p, M.to_3x3() @ Vector((0, 0, 1)), s, col=col, cls=cls, washer=washer, lvl=lvl)


def bolt_line(g, p0, p1, n, normal, s, col=STEEL_C, cls=STEEL, lvl=2):
    p0, p1 = Vector(p0), Vector(p1)
    for k in range(n):
        hexnut(g, p0.lerp(p1, k / max(1, n - 1)), normal, s, col=col, cls=cls, washer=False, lvl=lvl)


# ---------------------------------------------------------------- mekanizma parçaları
def handwheel(g, c, axis, R, spokes=4, rim=None, hub=None, handle=True, col=None, cls=PAINT, rim_col=None, lvl=None, dished=0.0):
    """El çarkı: tırtıllı jant, kollar, göbek, döner tutamak. c merkez, axis çarkın mili (dışa bakar)."""
    rim = rim or max(0.008, R * 0.09)
    hub = hub or max(0.018, R * 0.22)
    M = Tr(*c) @ frame(axis)
    with g.at(M):
        torus(g, (0, 0, dished), 'z', R, rim, rim_col if rim_col is not None else col, cls, n=max(16, int(R * 120)), m=8, pat=P_KNURL, lvl=lvl)
        cyl(g, (0, 0, 0), hub, rim * 3.2, 'z', col, cls, n=12, lvl=lvl)
        cyl(g, (0, 0, rim * 1.9), hub * 0.55, rim * 1.2, 'z', STEEL_C, STEEL, n=10, lvl=lvl)
        for k in range(spokes):
            a = 2 * math.pi * k / spokes + math.pi / spokes
            p0 = Vector((hub * 0.85 * math.cos(a), hub * 0.85 * math.sin(a), 0))
            p1 = Vector(((R - rim * 0.6) * math.cos(a), (R - rim * 0.6) * math.sin(a), dished))
            # Kol: yassı oval kesit
            sweep(g, [p0, p1], [(-rim * 0.9, -rim * 0.45), (rim * 0.9, -rim * 0.45), (rim * 0.9, rim * 0.45), (-rim * 0.9, rim * 0.45)],
                  col, cls, up=(0, 0, 1), lvl=lvl)
        if handle:
            a = math.pi / spokes
            hp = Vector((R * math.cos(a), R * math.sin(a), dished))
            cylp(g, hp, hp + Vector((0, 0, rim * 2.4)), rim * 0.55, STEEL_C, STEEL, n=8, lvl=lvl)
            cylp(g, hp + Vector((0, 0, rim * 2.2)), hp + Vector((0, 0, rim * 2.2 + R * 0.55)), rim * 1.05, BLACK_C, BLACK, n=10, r2=rim * 0.9, lvl=lvl)


def crank(g, c, axis, arm, col=None, cls=PAINT, lvl=None, ang=0.0):
    """Kollu krank: mil ucunda kol ve dik tutamak."""
    M = Tr(*c) @ frame(axis) @ Rz(ang)
    with g.at(M):
        cyl(g, (0, 0, 0.0), arm * 0.12, arm * 0.22, 'z', col, cls, n=10, lvl=lvl)
        box(g, (arm * 0.5, 0, arm * 0.06), (arm * 1.1, arm * 0.14, arm * 0.08), col, cls, bev=arm * 0.02, lvl=lvl)
        cylp(g, (arm, 0, 0.0), (arm, 0, arm * 0.7), arm * 0.075, BLACK_C, BLACK, n=8, lvl=lvl)


def gear_ring(g, c, axis, R, w, teeth, depth, col=STEEL_C, cls=STEEL, inner=None, lvl=None, outward=True):
    """Dişli çember (dönüş halkası): gövde halka + dişler. inner: iç yarıçap."""
    inner = inner if inner is not None else R - depth * 3
    M = Tr(*c) @ frame(axis)
    with g.at(M):
        rb = R - depth if outward else R + depth
        lathe(g, (0, 0, 0), 'z', [(inner, -w / 2), (rb, -w / 2), (rb, w / 2), (inner, w / 2)], col, cls, n=max(24, teeth), closed=True, lvl=lvl)
        with g.lvl(1):
            for k in range(teeth):
                a = 2 * math.pi * k / teeth
                rr = rb + depth / 2 if outward else rb - depth / 2
                box(g, (rr * math.cos(a), rr * math.sin(a), 0), (depth, 2 * math.pi * R / teeth * 0.5, w), col, cls, M=Rz(a), bev=depth * 0.12)


def gear_sector(g, c, axis, R, w, a0, a1, teeth, depth, col=STEEL_C, cls=STEEL, web=None, lvl=None):
    """Dişli yay (yükseliş yayı): a0..a1 arası (radyan, yerel x'ten), dış kenarda dişler; web: iç yarıçap (gövde)."""
    web = web if web is not None else R * 0.7
    M = Tr(*c) @ frame(axis)
    with g.at(M):
        n = max(6, int(abs(a1 - a0) / (2 * math.pi) * 64))
        lathe(g, (0, 0, 0), 'z', [(web, -w / 2), (R - depth, -w / 2), (R - depth, w / 2), (web, w / 2)], col, cls, n=n, closed=True, a0=a0, a1=a1, lvl=lvl)
        with g.lvl(1):
            for k in range(teeth):
                a = a0 + (a1 - a0) * (k + 0.5) / teeth
                rr = R - depth / 2
                box(g, (rr * math.cos(a), rr * math.sin(a), 0), (depth, abs(a1 - a0) * R / teeth * 0.5, w), col, cls, M=Rz(a), bev=depth * 0.1)


def spring(g, p0, p1, R, wire, turns, col=STEEL_C, cls=STEEL, n=8, lvl=None):
    """Helezon yay p0→p1."""
    M, L = look(p0, p1)
    steps = max(12, int(turns * 14))
    pts = []
    for k in range(steps + 1):
        t = k / steps
        a = 2 * math.pi * turns * t
        pts.append(M @ Vector((R * math.cos(a), R * math.sin(a), L * t)))
    tube(g, pts, wire, col, cls, n=n, lvl=lvl)


def strut(g, A, B, rc, rr, eye=None, clear_a=None, clear_b=None, overlap=None, col=None, cls=PAINT, rod_col=BRIGHT_C,
          rod_cls=BRIGHT, sleeve=None, bands=2, n=20, spring_vis=None, eyes=True, lvl=None):
    """Teleskop denge silindiri: A'daki gövde (yarıçap rc, 'la' parçası) ve B'deki kol (yarıçap rr, 'lb'). Boylar yükseliş
    aralığından: en kısa duruşta kol gövdenin dibine, gövde B'deki gözlüğe değmez; en uzun duruşta kol gövdede en az
    `overlap` kalır (sağlanamıyorsa hata: A/B'yi değiştir). sleeve=(r, oran): kolun üstünde gövdeye geçen ikinci boru
    (88'in teleskop kılıfı gibi). spring_vis=(R, tel, tur): gövde açık yaylıysa görünen yay (gövde yerine). eye: uç gözlüğü
    yarıçapı (pim deliğiyle). Döndürür (la, lb, bilgi)."""
    A, B = Vector(A), Vector(B)
    la, lb = g.link(tuple(A), tuple(B))
    i = len(g.links) - 1
    dmin, dmax = g.link_span(i)
    eye = eye or rc * 0.75
    ca = clear_a if clear_a is not None else eye * 1.1
    cb = clear_b if clear_b is not None else eye * 1.6
    ov = overlap if overlap is not None else max(rc * 2.5, 0.06)
    Lr = dmin - ca - 0.01            # kol: B'den gövdenin dibine dek (en kısa duruşta dibe değmez)
    Lc = dmin - cb                   # gövde: A'dan, en kısa duruşta B'deki gözlüğe değmez
    if Lc + Lr - dmax < ov:
        raise ValueError(f'strut {i}: yetersiz örtüşme {Lc + Lr - dmax:.3f} < {ov:.3f} (dmin {dmin:.3f}, dmax {dmax:.3f}); A/B noktalarını değiştir')
    u = (B - A).normalized()
    with g.lvl(lvl or 0):
        with g.part(la):
            p0 = A + u * ca
            p1 = A + u * Lc
            if spring_vis:
                R, wire, turns = spring_vis
                cylp(g, A + u * (ca * 0.6), p0 + u * 0.02, rc, col, cls, n=n)
                spring(g, p0 + u * 0.02, p1, R, wire, turns)
                cylp(g, p1 - u * 0.03, p1, rc * 0.92, col, cls, n=n)
            else:
                # A ucu kapalı (boyun gövdeye girer), B ucunda kola ve kılıfa açık yüz (kılıf varsa ondan geniş)
                inner = (sleeve[0] + 0.004) if sleeve else rr * 1.25
                lathe_seg(g, p0, p1, [(0.0, 0.0), (rc * 0.82, 0.0), (rc, 0.012), (rc, 0.988), (rc * 1.08, 0.992), (rc * 1.08, 1.0), (inner, 1.0)],
                          col, cls, n=n)
                for k in range(bands):
                    t = (k + 1) / (bands + 1)
                    q = p0 + (p1 - p0) * t
                    cylp(g, q - u * 0.012, q + u * 0.012, rc * 1.06, col, cls, n=n, lvl=1)
            if eyes:
                _eye(g, A, u, eye, rc, col, cls, n)
        with g.part(lb):
            q0 = B - u * Lr
            if sleeve:
                rs, frac = sleeve
                cylp(g, B - u * (cb * 0.9), B - u * (cb * 0.9 + (Lr - cb) * frac), rs, col, cls, n=n)
            cylp(g, q0, B - u * (cb * 0.7), rr, rod_col, rod_cls, n=max(10, n // 2))
            if eyes:
                _eye(g, B, -u, eye * 0.85, rr * 1.4, col, cls, n)
    return la, lb, dict(dmin=dmin, dmax=dmax, Lc=Lc, Lr=Lr, overlap=Lc + Lr - dmax)


def _eye(g, P, u, r, neck, col, cls, n):
    """Bağlantı ucu: gövdeden gözlüğe boyun ve yanal pim delikli göz (pim ekseni x)."""
    cylp(g, P + u * (r * 0.6), P + u * (r * 1.6), neck * 0.7, col, cls, n=max(8, n // 2))
    cyl(g, P, r, r * 1.3, 'x', col, cls, n=max(10, n // 2))
    cyl(g, P, r * 0.42, r * 1.3 + 0.012, 'x', STEEL_C, STEEL, n=8, lvl=1)


def lathe_seg(g, p0, p1, prof, col=None, cls=PAINT, n=20, lvl=None):
    """p0→p1 ekseninde döndürme: prof [(r, t)] t 0..1 boy oranı (yan yüzler; uçları kapatmak için r'yi 0'a indir)."""
    M, L = look(Vector(p0), Vector(p1))
    lathe(g, (0, 0, 0), 'z', [(r, t * L) for r, t in prof], col, cls, n=n, M=M, lvl=lvl)


def seat(g, c, yaw=0.0, w=0.36, d=0.32, back=0.0, col=None, cls=PAINT, post=0.0, lvl=None, cushion=False):
    """Pres sac oturak (traktör tipi: çanak, kıvrık kenar, delikli) ve isteğe bağlı arkalık; c oturağın ortası, yaw yönü
    (arkalık -z'de). cushion: deri minder."""
    M = Tr(*c) @ Ry(yaw)
    with g.at(M):
        # Çanak: alt yüz, kıvrık kenar, üst yüz (kapalı kabuk); delikli sac deseni
        prof = [(0.0, -0.014), (w * 0.3, -0.012), (w * 0.43, -0.004), (w * 0.49, 0.014), (w * 0.53, 0.03), (w * 0.51, 0.036),
                (w * 0.47, 0.022), (w * 0.41, 0.004), (w * 0.28, -0.003), (0.0, -0.005)]
        lathe(g, (0, 0, 0), 'y', prof, LEATHER_C if cushion else col, LEATHER if cushion else cls, n=24, M=Sc(1, d / w, 1),
              pat=None if cushion else P_PERF, lvl=lvl)
        if back > 0:
            box(g, (0, back * 0.55, -d / 2 - 0.02), (w * 0.8, back * 0.6, 0.012), LEATHER_C if cushion else col, LEATHER if cushion else cls,
                bev=0.004, M=Rx(-0.18), pat=None if cushion else P_PERF, lvl=lvl)
            for s in (-1, 1):
                cylp(g, (s * w * 0.3, 0, -d / 2 + 0.03), (s * w * 0.3, back * 0.6, -d / 2 - 0.04), 0.012, STEEL_C, STEEL, n=6, lvl=lvl)
        if post > 0:
            cylp(g, (0, -0.01, 0), (0, -post, 0), 0.025, STEEL_C, STEEL, n=10, lvl=lvl)
            cylp(g, (0, -post * 0.6, 0.0), (0, -post * 0.6, 0.12), 0.012, STEEL_C, STEEL, n=6, lvl=lvl)


def ring_sight(g, c, R, rings=2, spokes=4, post=0.0, col=BLACK_C, cls=BLACK, axis='z', lvl=None):
    """Uçaksavar halka nişangâhı (araba tekerleği): iç içe halkalar, kollar, ortada nokta; c merkez, axis bakış yönü."""
    M = Tr(*c) @ _axis(axis)
    with g.at(M):
        for k in range(rings):
            rr = R * (k + 1) / rings
            torus(g, (0, 0, 0), 'z', rr, max(0.0025, R * 0.022), col, cls, n=max(16, int(rr * 220)), m=6, lvl=lvl)
        for k in range(spokes):
            a = 2 * math.pi * k / spokes
            cylp(g, (0, 0, 0), (R * math.cos(a), R * math.sin(a), 0), max(0.002, R * 0.016), col, cls, n=5, lvl=lvl)
        sphere(g, (0, 0, 0), max(0.004, R * 0.05), col, cls, n=8, m=4, lvl=lvl)
        if post > 0:
            cylp(g, (0, -R, 0), (0, -R - post, 0), max(0.006, R * 0.05), col, cls, n=6, lvl=lvl)


def scope(g, p0, p1, r, col=BLACK_C, cls=BLACK, eyecup=True, lvl=None):
    """Dürbün: gövde, iki uçta kalın bilezik, merceklerde cam, göz tarafında lastik kapak (p0 göz tarafı)."""
    M, L = look(p0, p1)
    with g.at(M):
        cyl(g, (0, 0, L / 2), r, L, 'z', col, cls, n=16, lvl=lvl)
        for t in (0.0, L):
            cyl(g, (0, 0, t), r * 1.25, r * 0.9, 'z', col, cls, n=16, lvl=lvl, bev=r * 0.12)
        cyl(g, (0, 0, L + r * 0.46), r * 0.95, 0.004, 'z', GLASS_C, GLASS, n=16, lvl=lvl)
        if eyecup:
            lathe(g, (0, 0, 0), 'z', [(r * 0.8, 0.0), (r * 1.1, -r * 0.6), (r * 1.35, -r * 1.4), (r * 1.15, -r * 1.45), (r * 0.9, -r * 0.7), (r * 0.65, 0.0)],
                  RUBBER_C, RUBBER, n=16, closed=True, lvl=lvl)
        else:
            cyl(g, (0, 0, -r * 0.46), r * 0.95, 0.004, 'z', GLASS_C, GLASS, n=16, lvl=lvl)


def dial_box(g, c, normal, up, w, h, d, n=2, r=None, col=None, cls=PAINT, lvl=None, needles=None):
    """Veri alıcısı: kutu, n kadran (beyaz yüz, çerçeve, cam); kadran çizgileri ve ibre pişirmede çizilir."""
    r = r or min(w / (n * 2.4), h * 0.36)
    nrm = Vector(normal).normalized()
    upv = Vector(up).normalized()
    side = upv.cross(nrm).normalized()
    c = Vector(c)
    M = Matrix.Identity(4)
    for i in range(3):
        M[i][0], M[i][1], M[i][2] = side[i], upv[i], nrm[i]
    M = Tr(*c) @ M
    with g.at(M):
        box(g, (0, 0, -d / 2), (w, h, d), col, cls, bev=min(w, h, d) * 0.08, lvl=lvl)
        for k in range(n):
            x = (k - (n - 1) / 2) * (w / n)
            cyl(g, (x, h * 0.05, 0.006), r * 1.18, 0.014, 'z', col, cls, n=20, lvl=lvl, bev=0.003)
            cyl(g, (x, h * 0.05, 0.0135), r, 0.002, 'z', DIAL_C, DIAL, n=24, lvl=lvl)
            g.dials.append((tuple(g.world((x, h * 0.05, 0.0145))), tuple(g.wdir((0, 0, 1))), tuple(g.wdir((0, 1, 0))), r,
                            (needles[k] if needles else 0.6 + 1.7 * k)))
            with g.lvl(2):
                torus(g, (x, h * 0.05, 0.016), 'z', r * 1.06, 0.004, STEEL_C, STEEL, n=24, m=5)


def jack(g, c, foot_r, h, screw_r=None, col=None, cls=PAINT, handle=True, lvl=None, ang=0.0):
    """Tesviye krikosu: yer tablası (kaburgalı), vida mili (dişli), gövde kovanı, T tutamak; c tabla altı."""
    screw_r = screw_r or foot_r * 0.18
    c = Vector(c)
    with g.at(Tr(*c) @ Ry(ang)):
        lathe(g, (0, 0, 0), 'y', [(0.0, 0.0), (foot_r, 0.0), (foot_r, 0.03), (foot_r * 0.92, 0.045), (screw_r * 1.6, 0.07), (screw_r * 1.6, 0.09), (0.0, 0.09)],
              col, cls, n=24, lvl=lvl)
        with g.lvl(1):
            for k in range(6):
                a = 2 * math.pi * k / 6
                box(g, (math.cos(a) * foot_r * 0.55, 0.06, math.sin(a) * foot_r * 0.55), (foot_r * 0.7, 0.05, 0.012), col, cls, M=Ry(-a))
        cyl(g, (0, 0.09 + h * 0.3, 0), screw_r, h * 0.6, 'y', BRIGHT_C, BRIGHT, n=14, pat=P_THREAD, lvl=lvl)
        cyl(g, (0, 0.09 + h * 0.75, 0), screw_r * 1.7, h * 0.5, 'y', col, cls, n=16, lvl=lvl, bev=0.006)
        if handle:
            y = 0.09 + h * 0.6
            cylp(g, (-foot_r * 0.9, y, 0), (foot_r * 0.9, y, 0), screw_r * 0.32, STEEL_C, STEEL, n=8, lvl=lvl)
            for s in (-1, 1):
                sphere(g, (s * foot_r * 0.92, y, 0), screw_r * 0.5, STEEL_C, STEEL, n=8, m=4, lvl=lvl)


def wheel(g, c, R, w, rim=0.6, spokes=0, col=None, cls=PAINT, lvl=None, nuts=8, dual=False):
    """Lastikli tekerlek, mili x ekseninde: lastik (desenli), jant, göbek, somunlar."""
    c = Vector(c)
    wc = (c.x, c.y, c.z, R)
    xs = [(-w * 0.52, w * 0.48), (w * 0.52, w * 0.48)] if dual else [(0.0, w)]
    for (dx, ww) in xs:
        cc = c + Vector((dx, 0, 0))
        prof = [(R * 0.62, -ww / 2), (R * 0.93, -ww / 2), (R, -ww * 0.36), (R, ww * 0.36), (R * 0.93, ww / 2), (R * 0.62, ww / 2)]
        lathe(g, cc, 'x', prof, RUBBER_C, RUBBER, n=36, pat=P_TYRE, lvl=lvl, wc=wc, closed=True)
        lathe(g, cc, 'x', [(R * 0.63, -ww * 0.42), (R * rim, -ww * 0.3), (R * 0.25, -ww * 0.12), (R * 0.2, ww * 0.1), (R * rim, ww * 0.28), (R * 0.63, ww * 0.42)],
              col, cls, n=28, lvl=lvl)
        cyl(g, cc + Vector((ww * 0.18, 0, 0)), R * 0.16, ww * 0.3, 'x', col, cls, n=16, lvl=lvl, bev=0.005)
        with g.lvl(2):
            for k in range(nuts):
                a = 2 * math.pi * k / nuts
                hexnut(g, cc + Vector((ww * 0.33, R * 0.22 * math.sin(a), R * 0.22 * math.cos(a))), (1, 0, 0), 0.022, washer=False)


def shell(g, p, d, cal, case_len, proj_len, col_proj=0x3A3D3F, fuze=True, band=True, lvl=None, rim=True, n=16, neck=0.0,
          case_col=BRASS_C, case_cls=BRASS, fuze_col=0xB8B2A4, ogive=0.45):
    """Fişek: kovan (dip halkası, gövde, isteğe bağlı boyun), bakır şerit, mermi (teğet ogive), tapa. p kovan dibi, d ileri yön.
    cal mm; case_len, proj_len m (proj_len kovandan dışarıda kalan mermi boyu); neck: şişe boyunlu kovanın gövde payı (0: düz)."""
    M, _ = look(p, Vector(p) + Vector(d))
    r = cal / 2000
    with g.at(M):
        if rim:
            cyl(g, (0, 0, 0.005), r * 1.22, 0.01, 'z', case_col, case_cls, n=n, lvl=lvl)
        rc = r * (1.0 + neck)
        prof = [(0.0, 0.0), (rc * 1.06, 0.0), (rc * 1.06, 0.012), (rc * 1.02, 0.016), (rc * 1.04, case_len * (0.7 if neck else 0.96))]
        if neck:
            prof += [(r * 1.03, case_len * 0.8), (r * 1.02, case_len)]
        else:
            prof += [(r * 1.02, case_len)]
        prof += [(r * 0.9, case_len)]
        lathe(g, (0, 0, 0), 'z', prof + [(0.0, case_len)], case_col, case_cls, n=n, lvl=lvl)
        L = proj_len * ogive
        body_end = case_len + proj_len - L
        if band:
            cyl(g, (0, 0, case_len + proj_len * 0.08), r * 1.035, proj_len * 0.05, 'z', COPPER_C, COPPER, n=n, lvl=lvl)
        # Teğet ogive: s (gövde sonundan uca), yarıçap sqrt(rho² − s²) − (rho − r)
        R0 = r * 0.995
        rho = (R0 * R0 + L * L) / (2 * R0)
        sf = L * (0.6 if fuze else 1.0)
        pr = [(R0, case_len - 0.004), (R0, body_end)]
        for k in range(1, 9):
            s = sf * k / 8
            pr.append((max(0.0, math.sqrt(max(0.0, rho * rho - s * s)) - (rho - R0)), body_end + s))
        if not fuze:
            pr[-1] = (0.0, body_end + L)
        else:
            pr.append((0.0, body_end + sf))
        lathe(g, (0, 0, 0), 'z', pr, col_proj, PAINT, n=n, lvl=lvl)
        if fuze:
            fr = [(pr[-2][0] * 1.01, body_end + sf - 0.002)]
            for k in range(1, 7):
                s = sf + (L - sf) * k / 6
                fr.append((max(0.0, math.sqrt(max(0.0, rho * rho - s * s)) - (rho - R0)) * 1.01, body_end + s))
            fr[-1] = (0.0, body_end + L)
            lathe(g, (0, 0, 0), 'z', [(0.0, body_end + sf - 0.002)] + fr, fuze_col, BRIGHT, n=max(8, n - 2), lvl=lvl)


def crate(g, c, s, ry=0.0, col=WOOD_C, lid=True, handles=True, lvl=None):
    """Ahşap mermi sandığı: kalaslar, çelik köşe, ip tutamaklar, kapak menteşesi."""
    sx, sy, sz = s
    with g.at(Tr(*c) @ Ry(ry)):
        box(g, (0, sy / 2, 0), (sx, sy, sz), col, WOOD, bev=0.006, pat=P_PLANK, lvl=lvl)
        if lid:
            box(g, (0, sy + 0.008, 0), (sx + 0.012, 0.016, sz + 0.012), col, WOOD, bev=0.004, pat=P_PLANK, lvl=lvl)
        with g.lvl(1):
            for x in (-1, 1):
                for z in (-1, 1):
                    box(g, (x * (sx / 2 - 0.01), sy / 2, z * (sz / 2 - 0.01)), (0.028, sy * 0.98, 0.028), STEEL_C, STEEL, bev=0.003)
            for z in (-1, 1):
                box(g, (0, sy * 0.25, z * (sz / 2 + 0.003)), (sx * 1.0, 0.03, 0.006), STEEL_C, STEEL)
                box(g, (0, sy * 0.78, z * (sz / 2 + 0.003)), (sx * 1.0, 0.03, 0.006), STEEL_C, STEEL)
            if handles:
                for x in (-1, 1):
                    tube(g, [(x * (sx / 2 + 0.005), sy * 0.6, -sz * 0.18), (x * (sx / 2 + 0.03), sy * 0.52, -sz * 0.1), (x * (sx / 2 + 0.03), sy * 0.52, sz * 0.1),
                             (x * (sx / 2 + 0.005), sy * 0.6, sz * 0.18)], 0.008, ROPE_C, ROPE, n=6, lvl=2)


def cable(g, p0, p1, sag, r, col=BLACK_C, cls=RUBBER, n=6, steps=10, lvl=None):
    """Sarkık kablo (zincir eğrisine yakın parabol)."""
    p0, p1 = Vector(p0), Vector(p1)
    pts = []
    for k in range(steps + 1):
        t = k / steps
        p = p0.lerp(p1, t)
        p.y -= sag * 4 * t * (1 - t)
        pts.append(p)
    tube(g, pts, r, col, cls, n=n, lvl=lvl)


def sandbags(g, cx, cz, R, h, a0=0.0, a1=2 * math.pi, rows=3, col=0x8C7E5E, lvl=None):
    """Kum torbası duvarı (yay boyunca, sıra sıra şaşırtmalı)."""
    bag_l, bag_h, bag_d = 0.62, h / rows, 0.36
    for row in range(rows):
        rr = R - row * 0.02
        L = abs(a1 - a0) * rr
        n = max(1, int(L / (bag_l * 0.98)))
        off = 0.5 if row % 2 else 0.0
        for k in range(n):
            a = a0 + (a1 - a0) * (k + off + 0.5) / (n + (0.5 if row % 2 else 0))
            x, z = cx + rr * math.sin(a), cz + rr * math.cos(a)
            lathe(g, (x, row * bag_h + bag_h / 2, z), 'z', [(0.0, -bag_l / 2), (bag_h * 0.3, -bag_l / 2 + 0.01), (bag_h * 0.5, -bag_l * 0.4), (bag_h * 0.52, 0.0),
                                                            (bag_h * 0.5, bag_l * 0.4), (bag_h * 0.3, bag_l / 2 - 0.01), (0.0, bag_l / 2)],
                  col, CANVAS, n=8, M=Ry(a + math.pi / 2) @ Sc(bag_d / bag_h, 1, 1), pat=P_WEAVE, lvl=lvl)


def hexa(g, P, col=None, cls=PAINT, bev=0.0, seg=1, pat=None, lvl=None):
    """Sekiz köşeli kutu (daralan kiriş, eğik blok): P[0..3] bir uç, P[4..7] öbür uç, aynı sırayla."""
    bm = bmesh.new()
    vs = [bm.verts.new(p) for p in P]
    for f in ((0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)):
        bm.faces.new([vs[i] for i in f])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bevel_bm(bm, bev, seg)
    g.put(bm, col, cls, pat, lvl=lvl)


def basis(c, normal, up):
    """c'de yerel z normal, y up olan dönüşüm."""
    nrm = Vector(normal).normalized()
    upv = Vector(up)
    upv = (upv - nrm * upv.dot(nrm)).normalized()
    side = upv.cross(nrm).normalized()
    M = Matrix.Identity(4)
    for i in range(3):
        M[i][0], M[i][1], M[i][2] = side[i], upv[i], nrm[i]
    return Tr(*c) @ M


def gauge(g, c, normal, up, r, col=STEEL_C, cls=STEEL, needle=1.0, lvl=None, depth=None):
    """Basınç saati ya da küçük kadran: gövde, beyaz yüz, parlak çerçeve; çizgiler pişirmede."""
    depth = depth or r * 0.6
    with g.at(basis(c, normal, up)):
        cyl(g, (0, 0, -depth / 2), r * 1.15, depth, 'z', col, cls, n=20, lvl=lvl, bev=r * 0.08)
        cyl(g, (0, 0, 0.0012), r, 0.0024, 'z', DIAL_C, DIAL, n=24, lvl=lvl)
        torus(g, (0, 0, 0.003), 'z', r * 1.06, max(0.002, r * 0.07), BRIGHT_C, BRIGHT, n=24, m=6, lvl=lvl)
        g.dials.append((tuple(g.world((0, 0, 0.0025))), tuple(g.wdir((0, 0, 1))), tuple(g.wdir((0, 1, 0))), r, needle))


def tag(g, c, normal, up, w, h, col=0xA8AAA6, cls=BRIGHT, rivets=True, lvl=2):
    """Künye levhası (alüminyum): ince levha, köşelerde perçin; kazınmış yazı satırları pişirmede."""
    with g.at(basis(c, normal, up)):
        box(g, (0, 0, 0.0015), (w, h, 0.003), col, cls, bev=0.0008, lvl=lvl)
        if rivets:
            for sx in (-1, 1):
                for sy in (-1, 1):
                    rivet(g, (sx * (w / 2 - 0.008), sy * (h / 2 - 0.008), 0.003), (0, 0, 1), 0.0035, col, cls, lvl=lvl)
        g.marks.append(('plate', tuple(g.world((0, 0, 0.003))), tuple(g.wdir((0, 0, 1))), tuple(g.wdir((0, 1, 0))), w, h))


def stencil(g, c, normal, up, w, h, rows=2):
    """Boyanmış beyaz şablon yazı (yalnız doku): yüzeyin üstünde, geometri yok."""
    g.marks.append(('stencil', tuple(g.world(c)), tuple(g.wdir(normal)), tuple(g.wdir(up)), w, h, rows))


def hinge(g, c, axis, r, L, knuckles=3, col=None, cls=PAINT, lvl=None, pin=True):
    """Menteşe: eksen boyunca sıra sıra boğumlar ve pim."""
    M = Tr(*c) @ frame(axis)
    with g.at(M):
        step = L / knuckles
        for k in range(knuckles):
            cyl(g, (0, 0, -L / 2 + step * (k + 0.5)), r, step * 0.92, 'z', col, cls, n=16, lvl=lvl, bev=r * 0.08)
        if pin:
            cyl(g, (0, 0, 0), r * 0.42, L + r * 0.6, 'z', BRIGHT_C, BRIGHT, n=10, lvl=lvl)
            cyl(g, (0, 0, L / 2 + r * 0.3), r * 0.62, r * 0.25, 'z', STEEL_C, STEEL, n=10, lvl=2)


def lever(g, p0, p1, r, knob=None, col=STEEL_C, cls=STEEL, lvl=None, knob_col=BLACK_C):
    """Kol: p0 (mil) → p1, ucunda top topuz."""
    cylp(g, p0, p1, r, col, cls, n=8, r2=r * 0.8, lvl=lvl)
    cyl(g, p0, r * 1.8, r * 2.2, Vector(p1) - Vector(p0), col, cls, n=10, lvl=lvl)
    if knob:
        sphere(g, p1, knob, knob_col, BLACK if knob_col == BLACK_C else cls, n=12, m=6, lvl=lvl)


def grease(g, c, normal, s=0.008, lvl=2):
    """Gres nipeli: altıgen gövde, yuvarlak baş (pirinç)."""
    with g.at(basis(c, normal, (0, 1, 0) if abs(Vector(normal).y) < 0.9 else (1, 0, 0))):
        cyl(g, (0, 0, s * 0.4), s * 0.6, s * 0.8, 'z', BRASS_C, BRASS, n=6, lvl=lvl)
        cyl(g, (0, 0, s * 1.1), s * 0.3, s * 0.6, 'z', BRASS_C, BRASS, n=8, lvl=lvl)
        sphere(g, (0, 0, s * 1.5), s * 0.4, BRASS_C, BRASS, n=8, m=4, lvl=lvl)


def pin_chain(g, c, normal, L=0.08, r=0.008, chain=0.12, lvl=2):
    """Zincirli emniyet pimi: halkalı pim ve sarkan ince zincir (Alman toplarında her kilitte)."""
    with g.at(basis(c, normal, (0, 1, 0) if abs(Vector(normal).y) < 0.9 else (1, 0, 0))):
        cyl(g, (0, 0, L * 0.3), r, L, 'z', BRIGHT_C, BRIGHT, n=8, lvl=lvl)
        torus(g, (0, -r * 2.6, L * 0.82), 'x', r * 2.2, r * 0.45, BRIGHT_C, BRIGHT, n=12, m=5, lvl=lvl)
        pts = [Vector((0, -r * 4.6, L * 0.82))]
        for k in range(1, 7):
            t = k / 6
            pts.append(Vector((0.004 * math.sin(t * 7), -r * 4.6 - chain * t, L * 0.82 - chain * 0.35 * math.sin(t * math.pi))))
        tube(g, pts, r * 0.32, STEEL_C, STEEL, n=5, lvl=lvl, caps=False)
