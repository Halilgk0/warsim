# Noel Baba'nın kızağı, 2. sürüm (2026-12-19, yalnız yerel; yılbaşı sürprizi): oymalı kızak, Noel Baba, sekiz uçan geyik, koşum,
# dizginler, hediye çuvalı. Oyunda kimsenin tarafında olmayan bir uçak gibi gece gökte uçar (render/santa.ts, sim/santa.ts).
#   blender --background --factory-startup --python tools/blender/noel.py -- <çıktı klasörü> [--onizleme] [--hizli]
#   node tools/blender/noel_doku.mjs <çıktı klasörü>      (dokular WebP'ye, glb ile birlikte public/noel'e)
# Tek karakter ve nadir geldiği için yakın görünüş cömert (~300 bin üçgen); ekranda küçülünce iki seyrek kopya (orta, uzak).
# Yöntem:
# - Parçalar kodla kurulur: kesitli süpürme (geyik gövdesi ve başı, kollar, kayışlar), torna, elips; kas, kıvrım ve tüy
#   kabarıklığı köşe itmeyle. Köşe rengi taban boyadır ('Col'; desenli hediye kâğıdında ikinci renk 'Col2'), parça başına yüzey
#   türü (malzeme adı: cila, ahşap, kadife, altın, pirinç, kürk, yün, deri, ten, kıl, boynuz, çuval, kâğıt, kurdele, ip...).
# - Tek iskelet (kızak, Noel Baba, geyik başına 16 kemik), animasyonlar NLA izleri ('ucus' 1 sn, 'el' 4 sn). Ağırlıklar kemik
#   doğrularına uzaklıktan (parça başına aday kemiklerle).
# - UV: akıllı açılım (Noel Baba ve kızak daha sık dokulu), Cycles'ta pişirme: renk (desen ve kapalılık içinde), normal (tüy, ahşap
#   damarı, kadife havı, deri gözeneği, çuval örgüsü, altında dövme izi), ORM (R kapalılık, G pürüzlülük, B metal; glTF düzeni).
# - Işıklar ayrı ağda ('noel_isik': fener camı ve alevi, korkuluktaki küçük lambalar), köşe renkli, ışıksız çizilir.
# - Öndeki geyiğin burnu da öbürleri gibi koyu (ışıklı kırmızı burun yok).
# Çıktı: noel.glb (noel, noel-orta, noel-lod, noel_isik, iskelet, animasyonlar), noel_albedo.png, noel_normal.png, noel_orm.png.
# Oyun ekseni: x yan (+x sol), y yukarı, z ileri. Blender (X, Y, Z) = (x, -z, y). Model merkezi kafilenin ortası.
import bpy, bmesh, math, os, sys, random, time
import numpy as np
from mathutils import Vector, Matrix, Quaternion, noise as mnoise

ARGS = sys.argv[sys.argv.index('--') + 1:]
OUT = os.path.abspath(ARGS[0])
PREVIEW = '--onizleme' in ARGS
FAST = '--hizli' in ARGS
TEX = 1024 if FAST else 2048
T0 = time.time()
os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.fps = 24


def log(*a):
    print(f'[{time.time() - T0:7.1f}]', *a, flush=True)


def lin(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def hexcol(h):
    return tuple(lin(((h >> s) & 255) / 255) for s in (16, 8, 0))


def P(x, y, z):
    return Vector((x, -z, y))


def G(v):
    return (v.x, v.z, -v.y)


def ctx_obj(ob):
    bpy.ops.object.select_all(action='DESELECT')
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob


def apply_mods(ob):
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    ob.modifiers.clear()
    old = ob.data
    ob.data = me
    bpy.data.meshes.remove(old)


def obj_from(b, name, smooth=True):
    m = bpy.data.meshes.new(name)
    b.to_mesh(m)
    b.free()
    o = bpy.data.objects.new(name, m)
    scene.collection.objects.link(o)
    for p in o.data.polygons:
        p.use_smooth = smooth
    return o


UVN = 'UVMap'


def uv_layer(bm):
    """Parçanın UV katmanı (her yapı işlevi kendi doğal açılımını metre cinsinden yazar; adalar sonra paketlenir)."""
    return bm.loops.layers.uv.get(UVN) or bm.loops.layers.uv.new(UVN)


def set_uv(f, lay, uvs):
    for l, uv in zip(f.loops, uvs):
        l[lay].uv = uv


def ring_len(ring, closed=True):
    n = len(ring)
    return sum((ring[(j + 1) % n].co - ring[j].co).length for j in range(n if closed else n - 1))


def circ(cx, R, k, seg):
    """Kapak açılımı: halkanın k. köşesi, merkezi (cx, 0) yarıçapı R daire üstünde (ayrı ada)."""
    a = 2 * math.pi * k / seg
    return (cx + R * math.cos(a), R * math.sin(a))


def sphere_uv(b, rx, ry, rz):
    """create_uvsphere'nin 0..1 açılımını metreye çevir (enlem çevresi × boylam yayı)."""
    lay = uv_layer(b)
    ku, kv = math.pi * (rx + rz), math.pi * ry
    for f in b.faces:
        for l in f.loops:
            u, v = l[lay].uv
            l[lay].uv = (u * ku, v * kv)


def plane_uv(b, S, off=3.0):
    """Eksene dik yüzlerin düzlemsel açılımı (kutu, minder): her yan ayrı ada; S Blender eksenlerinde ölçek (yarı ya da tam boy)."""
    lay = uv_layer(b)
    b.normal_update()
    for f in b.faces:
        ax = max(range(3), key=lambda a: abs(f.normal[a]))
        a1, a2 = [a for a in range(3) if a != ax]
        side = ax * 2 + (1 if f.normal[ax] > 0 else 0)
        for l in f.loops:
            co = l.vert.co
            l[lay].uv = (co[a1] * S[a1] + off * side, co[a2] * S[a2])


def bevel(o, w, seg=2, ang=40):
    bv = o.modifiers.new('bev', 'BEVEL')
    bv.width = w
    bv.segments = seg
    bv.limit_method = 'ANGLE'
    bv.angle_limit = math.radians(ang)
    apply_mods(o)
    return o


def sm(x):
    """0..1 arası yumuşak geçiş (smoothstep)."""
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def fbm(p, oct=3, seed=0.0):
    s, a, f = 0.0, 1.0, 1.0
    q = Vector(p) + Vector((seed * 7.13, seed * 3.71, seed * 5.19))
    for _ in range(oct):
        s += a * mnoise.noise(q * f)
        a *= 0.5
        f *= 2.07
    return s


def gauss(dx, dy, dz, rx, ry, rz):
    return math.exp(-((dx / rx) ** 2 + (dy / ry) ** 2 + (dz / rz) ** 2))


def displace(o, fn):
    """Köşeleri normalleri boyunca it: fn(g, n) → metre (oyun ekseni; g konum, n normal)."""
    me = o.data
    pos = [Vector(G(v.co)) for v in me.vertices]
    nrm = [Vector(G(v.normal)) for v in me.vertices]
    for v, g, n in zip(me.vertices, pos, nrm):
        k = fn(g, n)
        if k:
            q = g + n * k
            v.co = P(q.x, q.y, q.z)
    me.update()
    return o


def fluff(o, amp, freq, seed=0.0, oct=3):
    """Kabarık kürk ya da kıl kütlesi: dışa doğru gürültülü itme."""
    return displace(o, lambda g, n: amp * (0.55 + 0.6 * fbm(g * freq, oct, seed)))


# ---------------------------------------------------------------- renkler
# Kızak: kırmızı cila, iç koyu, kadife koltuk (koyu yeşil), ahşap taban; altın süsler, pirinç patenler
LACQ, LACQ_IN, VELVET, FLOOR = 0xB3121B, 0x5C0A10, 0x1E5B3B, 0x6B4A2E
GOLD, GOLD_D, BRASS = 0xE3B43F, 0xB98A2A, 0xD7A33A
# Noel Baba: kırmızı giysi, beyaz kürk, siyah kemer ve çizme, beyaz eldiven, ten, yanak, beyaz sakal
SUIT, FUR, BELT, BOOT, GLOVE = 0xC7161D, 0xF4F1EA, 0x1F1A18, 0x1B1614, 0xF1ECE2
SKIN, CHEEK, NOSE, EYE, BEARD, BEARD_D = 0xE9B79C, 0xDE7E70, 0xE08C7C, 0x241E1C, 0xF6F3EE, 0xD9D2C6
# Geyik: kahve gövde, koyu sırt, açık karın, krem boyun yelesi ve sağrı, koyu bacak, tırnak; boynuz dipte koyu, uçta açık
DEER, DEER_D, DEER_L, RUFF, RUMP, LEG, HOOF = 0x7C5739, 0x5E412A, 0xA8875F, 0xDCCFB4, 0xE4D9C3, 0x4C3626, 0x2A221C
MUZZLE, DNOSE, EAR_IN, ANT0, ANT1 = 0x5A4434, 0x1C1816, 0xB58E6C, 0x5A4330, 0xC4A983
# Koşum: kırmızı deri, yeşil eyer
HARN, HARN_D, PAD = 0xA3161E, 0x7E1017, 0x1F5A3A
# Çuval, ip, çobanpüskülü, kurdele
SACK, SACK_D, ROPE, HOLLY, BERRY, RIBBON = 0x8E6C45, 0x6E5234, 0xC9AE7E, 0x1C6A35, 0xC8141E, 0xB0101A
# Hediye: (kâğıt, desen, kurdele, desen türü)
PAPERS = [(0xC8141E, 0xF4E6C8, 0xF0C445, 'kagit_s'), (0x1F7A3A, 0xE8D8A8, 0xC8141E, 'kagit_b'),
          (0xF4F1EA, 0xC8141E, 0x1F7A3A, 'kagit_s'), (0x2A5BD7, 0xF4F1EA, 0xF0C445, 'kagit_b'),
          (0xE0A82A, 0xB01018, 0xC8141E, 'kagit_s'), (0x7A2BB0, 0xF0C445, 0xF0C445, 'kagit_b'),
          (0x1F7A3A, 0xC8141E, 0xF4F1EA, 'kagit_s'), (0xC8141E, 0xF4F1EA, 0x1F7A3A, 'kagit_b'),
          (0x0E5A6A, 0xE8D8A8, 0xC8141E, 'kagit_s')]
# Işıklı: fener camı, alev, küçük lambalar
LAMP, FLAME, BULB, BULB2 = 0xFFC86A, 0xFFF0C8, 0xFFE9B8, 0xFFC46A

MAIN, GOLDS, GLOWS = [], [], []
CUR_GRP = 0      # doku sıklığı: 0 geyik ve kayışlar, 1 kızak, 2 Noel Baba
UV_DENS = (1.0, 1.25, 1.9)


def paint(o, col, attr='Col'):
    """Köşe rengi (köşe başına): col sabit onaltılı, doğrusal üçlü ya da konumdan (oyun ekseni) renk veren işlev."""
    m = o.data
    ca = m.color_attributes.new(attr, 'FLOAT_COLOR', 'CORNER')
    cache = {}
    for poly in m.polygons:
        for li in poly.loop_indices:
            vi = m.loops[li].vertex_index
            c = cache.get(vi)
            if c is None:
                h = col(G(m.vertices[vi].co), vi) if callable(col) else col
                c = cache[vi] = hexcol(h) if isinstance(h, int) else h
            ca.data[li].color = (c[0], c[1], c[2], 1.0)
    return o


def lerpc(a, b, t):
    ca = hexcol(a) if isinstance(a, int) else a
    cb = hexcol(b) if isinstance(b, int) else b
    t = max(0.0, min(1.0, t))
    return tuple(ca[i] + (cb[i] - ca[i]) * t for i in range(3))


def mulc(h, k):
    c = hexcol(h) if isinstance(h, int) else h
    return tuple(min(1.0, x * k) for x in c)


# ---------------------------------------------------------------- geometri yardımcıları (oyun ekseninde)
def catmull(ctrl, n=5, closed=False):
    """Catmull-Rom: kontrol noktalarından yumuşak eğri (Vector listesi; her parça n nokta)."""
    C = [Vector(c) for c in ctrl]
    m = len(C)
    out = []
    rng = range(m) if closed else range(m - 1)
    for i in rng:
        if closed:
            p0, p1, p2, p3 = C[(i - 1) % m], C[i], C[(i + 1) % m], C[(i + 2) % m]
        else:
            p0 = C[i - 1] if i > 0 else C[i] * 2 - C[i + 1]
            p1, p2 = C[i], C[i + 1]
            p3 = C[i + 2] if i + 2 < m else C[i + 1] * 2 - C[i]
        for k in range(n):
            t = k / n
            t2, t3 = t * t, t * t * t
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3))
    if not closed:
        out.append(C[-1])
    return out


def frames(V, lateral=None, closed=False):
    """Eğri boyunca çerçeve (T, N, B): lateral verilirse B sabit yan eksen, yoksa paralel taşıma."""
    n = len(V)
    T = []
    for i in range(n):
        t = (V[(i + 1) % n] - V[(i - 1) % n]) if closed else (V[min(i + 1, n - 1)] - V[max(i - 1, 0)])
        T.append(t.normalized() if t.length > 1e-9 else Vector((0, 0, 1)))
    if lateral is not None:
        L = Vector(lateral).normalized()
        out = []
        for t in T:
            b = (L - t * L.dot(t))
            b = b.normalized() if b.length > 1e-6 else (Vector((1, 0, 0)) if abs(t.x) < 0.9 else Vector((0, 1, 0)))
            out.append((t, t.cross(b).normalized() * -1, b))
        return out
    up = Vector((0, 1, 0)) if abs(T[0].y) < 0.9 else Vector((1, 0, 0))
    N = [T[0].cross(up).normalized()]
    for i in range(1, n):
        ax = T[i - 1].cross(T[i])
        if ax.length < 1e-7:
            N.append(N[-1].copy())
        else:
            ang = math.acos(max(-1.0, min(1.0, T[i - 1].dot(T[i]))))
            N.append((Matrix.Rotation(ang, 3, ax.normalized()) @ N[-1]).normalized())
    return [(T[i], N[i], T[i].cross(N[i]).normalized()) for i in range(n)]


def sweep(pts, radius, seg=8, name='boru', caps=True, lateral=None, ell=None, lump=0.0, seed=0, phase=0.0, sq=2.0, closed=False):
    """Boru: pts (oyun ekseni) boyunca daire ya da elips kesit. radius: sayı ya da t (0..1) → yarıçap. ell: t → (yan, dik) yarı
    eksenler (lateral ile: yan = lateral ekseni). sq: kesitin üssü (2 elips, 4–6 köşesi yuvarlak dikdörtgen: kayış). closed:
    kapalı halka (kayış ilmeği)."""
    V = [Vector(p) for p in pts]
    F = frames(V, lateral, closed)
    n = len(V)
    L = [0.0]
    for i in range(1, n):
        L.append(L[-1] + (V[i] - V[i - 1]).length)
    tot = max(L[-1], 1e-9)
    rnd = random.Random(seed)
    ph = [rnd.uniform(0, 6.28) for _ in range(4)]
    e = 2.0 / sq
    bm = bmesh.new()
    lay = uv_layer(bm)
    rings = []
    for i in range(n):
        t = L[i] / tot
        T, N, B = F[i]
        if ell:
            a, b = ell(t)
        else:
            r = radius(t) if callable(radius) else radius
            a = b = r
        ring = []
        for j in range(seg):
            th = 2 * math.pi * j / seg + phase
            c, s = math.cos(th), math.sin(th)
            if sq != 2.0:
                c = math.copysign(abs(c) ** e, c)
                s = math.copysign(abs(s) ** e, s)
            k = 1.0
            if lump:
                k += lump * (math.sin(3 * th + ph[0] + 9 * t) * 0.5 + math.sin(5 * th + ph[1] + 17 * t) * 0.35 + math.sin(7 * th + ph[2] - 23 * t) * 0.2)
            p = V[i] + (B * c * a + N * s * b) * k
            ring.append(bm.verts.new(P(p.x, p.y, p.z)))
        rings.append(ring)
    # UV: çevre yönünde halkanın gerçek çevresi, boy yönünde yay uzunluğu (metre); kapaklar ayrı daire adalar
    per = [ring_len(r) for r in rings]
    Lt = L[-1] + ((V[0] - V[-1]).length if closed else 0.0)
    for i in range(n if closed else n - 1):
        i1 = (i + 1) % n
        r0, r1 = rings[i], rings[i1]
        v0, v1 = L[i], (L[i + 1] if i + 1 < n else Lt)
        for j in range(seg):
            f = bm.faces.new((r0[j], r0[(j + 1) % seg], r1[(j + 1) % seg], r1[j]))
            set_uv(f, lay, ((per[i] * j / seg, v0), (per[i] * (j + 1) / seg, v0), (per[i1] * (j + 1) / seg, v1), (per[i1] * j / seg, v1)))
    if caps and not closed:
        for ring, end, sgn, pr, cx in ((rings[0], V[0], -1, per[0], -1.0), (rings[-1], V[-1], 1, per[-1], -2.0)):
            c = bm.verts.new(P(end.x, end.y, end.z))
            R = pr / (2 * math.pi)
            for j in range(seg):
                a, b2 = ring[j], ring[(j + 1) % seg]
                ua, ub, uc = circ(cx, R, j, seg), circ(cx, R, j + 1, seg), (cx, 0.0)
                f = bm.faces.new((a, b2, c) if sgn > 0 else (b2, a, c))
                set_uv(f, lay, (ua, ub, uc) if sgn > 0 else (ub, ua, uc))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return obj_from(bm, name)


def strap(pts, w, t, name='kayis', lateral=(0, 1, 0), seg=8, closed=False):
    """Deri kayış: yassı, köşeleri yuvarlak kesit (w en lateral yönünde, t kalınlık)."""
    return sweep(pts, None, seg=seg, name=name, lateral=lateral, ell=lambda u: (w * 0.5, t * 0.5), sq=5.0, closed=closed, caps=not closed)


def ellipsoid(c, rad, u=14, v=10, rot=None, name='e', lump=0.0, seed=0):
    b = bmesh.new()
    uv_layer(b)
    bmesh.ops.create_uvsphere(b, u_segments=u, v_segments=v, radius=1.0, calc_uvs=True)
    sphere_uv(b, rad[0], rad[1], rad[2])
    rnd = random.Random(seed)
    ph = [rnd.uniform(0, 6.28) for _ in range(6)]
    for vv in b.verts:
        x, y, z = vv.co.x, vv.co.z, -vv.co.y
        k = 1.0
        if lump:
            k += lump * (math.sin(4 * x + ph[0]) * math.sin(5 * y + ph[1]) + 0.6 * math.sin(7 * z + ph[2] + 3 * x) + 0.4 * math.sin(11 * y + ph[3] - 5 * z))
        g = Vector((x * rad[0] * k, y * rad[1] * k, z * rad[2] * k))
        if rot:
            g = rot @ g
        vv.co = P(c[0] + g.x, c[1] + g.y, c[2] + g.z)
    return obj_from(b, name)


def torus(c, axis, R, r, seg=20, tseg=8, name='t', sx=1.0, sz=1.0, flat=1.0):
    """Simit: merkez c, ekseni axis (oyun ekseni), büyük yarıçap R (sx, sz ile elips), kesit r (flat: eksen yönünde basık)."""
    ax = Vector(axis).normalized()
    u = ax.cross(Vector((0, 1, 0)) if abs(ax.y) < 0.9 else Vector((1, 0, 0))).normalized()
    w = ax.cross(u).normalized()
    bm = bmesh.new()
    lay = uv_layer(bm)
    rows = []
    for i in range(seg):
        th = 2 * math.pi * i / seg
        d = u * math.cos(th) * R * sx + w * math.sin(th) * R * sz
        dn = d.normalized()
        row = []
        for j in range(tseg):
            ph = 2 * math.pi * j / tseg
            p = Vector(c) + d + dn * (r * math.cos(ph)) + ax * (r * math.sin(ph) * flat)
            row.append(bm.verts.new(P(p.x, p.y, p.z)))
        rows.append(row)
    PU, PV = math.pi * R * (sx + sz), 2 * math.pi * r * (1 + flat) / 2
    for i in range(seg):
        for j in range(tseg):
            f = bm.faces.new((rows[i][j], rows[(i + 1) % seg][j], rows[(i + 1) % seg][(j + 1) % tseg], rows[i][(j + 1) % tseg]))
            u0, u1, v0, v1 = PU * i / seg, PU * (i + 1) / seg, PV * j / tseg, PV * (j + 1) / tseg
            set_uv(f, lay, ((u0, v0), (u1, v0), (u1, v1), (u0, v1)))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return obj_from(bm, name)


def box(c, size, name='kutu', rot=None, bev=0.0, seg=2):
    """Kutu: size tam boylar (en, boy, derinlik)."""
    b = bmesh.new()
    bmesh.ops.create_cube(b, size=1.0)
    plane_uv(b, (size[0], size[2], size[1]), off=max(size) + 0.1)
    for vv in b.verts:
        g = Vector((vv.co.x * size[0], vv.co.z * size[1], -vv.co.y * size[2]))
        if rot:
            g = rot @ g
        vv.co = P(c[0] + g.x, c[1] + g.y, c[2] + g.z)
    o = obj_from(b, name, smooth=False)
    if bev:
        bevel(o, bev, seg, 30)
    return o


def lathe(prof, c, seg=16, rot=None, name='torna', bend=None, pleat=None):
    """Dönel: prof [(yarıçap, yükseklik)] alttan üste (yerel y ekseni); bend(h) → (dx, dz) eğme; pleat (n, genlik): büzgü."""
    bm = bmesh.new()
    lay = uv_layer(bm)
    rows = []
    hmax = max(h for _r, h in prof) or 1.0
    for (r, h) in prof:
        row = []
        dx, dz = bend(h) if bend else (0.0, 0.0)
        for i in range(seg):
            th = 2 * math.pi * i / seg
            rr = r * (1 + pleat[1] * math.sin(pleat[0] * th) * (h / hmax)) if pleat else r
            g = Vector((math.sin(th) * rr + dx, h, math.cos(th) * rr + dz))
            if rot:
                g = rot @ g
            row.append(bm.verts.new(P(c[0] + g.x, c[1] + g.y, c[2] + g.z)))
        rows.append(row)
    # UV: çevre (satırın yarıçapıyla) × profil boyunca yay; alt ve üst kapak ayrı daire adalar
    VL = [0.0]
    for k in range(1, len(prof)):
        VL.append(VL[-1] + math.hypot(prof[k][0] - prof[k - 1][0], prof[k][1] - prof[k - 1][1]))
    PR = [2 * math.pi * max(r, 1e-4) for r, _h in prof]
    for k in range(len(rows) - 1):
        for i in range(seg):
            f = bm.faces.new((rows[k][i], rows[k][(i + 1) % seg], rows[k + 1][(i + 1) % seg], rows[k + 1][i]))
            set_uv(f, lay, ((PR[k] * i / seg, VL[k]), (PR[k] * (i + 1) / seg, VL[k]), (PR[k + 1] * (i + 1) / seg, VL[k + 1]),
                            (PR[k + 1] * i / seg, VL[k + 1])))
    for row, pr, cx, rev in ((rows[0], PR[0], -1.0, True), (rows[-1], PR[-1], -2.0, False)):
        R = pr / (2 * math.pi)
        ids = list(range(seg))
        if rev:
            ids.reverse()
        f = bm.faces.new([row[i] for i in ids])
        set_uv(f, lay, [circ(cx - R, R, i, seg) for i in ids])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return obj_from(bm, name)


def prism_zy(prof, x0, x1, name='levha'):
    """(z, y) çokgeninin x0..x1 arasında kalınlaştırılmışı (kızak yan levhası)."""
    bm = bmesh.new()
    lay = uv_layer(bm)
    A = [bm.verts.new(P(x0, y, z)) for (z, y) in prof]
    B = [bm.verts.new(P(x1, y, z)) for (z, y) in prof]
    fa = bm.faces.new(A)
    set_uv(fa, lay, [(z, y) for (z, y) in prof])
    fb = bm.faces.new(list(reversed(B)))
    set_uv(fb, lay, [(z + 10.0, y) for (z, y) in reversed(prof)])
    n = len(A)
    S = [0.0]
    for i in range(n):
        S.append(S[-1] + math.hypot(prof[(i + 1) % n][0] - prof[i][0], prof[(i + 1) % n][1] - prof[i][1]))
    th = abs(x1 - x0)
    for i in range(n):
        j = (i + 1) % n
        f = bm.faces.new((A[i], A[j], B[j], B[i]))
        set_uv(f, lay, ((S[i], 20.0), (S[i + 1], 20.0), (S[i + 1], 20.0 + th), (S[i], 20.0 + th)))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bmesh.ops.triangulate(bm, faces=[fa, fb])
    return obj_from(bm, name, smooth=False)


def xstrip(curve, x0, x1, thick, inner, name='kapak'):
    """(z, y) eğrisi boyunca x0..x1 genişliğinde, thick kalınlığında kavisli levha. inner (z, y): içe kalınlaşma yönü için iç nokta."""
    C = [Vector(p) for p in curve]
    n = len(C)
    ci = Vector(inner)
    off = []
    for i in range(n):
        t = C[min(i + 1, n - 1)] - C[max(i - 1, 0)]
        nr = Vector((-t.y, t.x)).normalized()
        if nr.dot(ci - C[i]) < 0:
            nr = -nr
        off.append(C[i] + nr * thick)
    bm = bmesh.new()
    lay = uv_layer(bm)
    rings = []
    for i in range(n):
        a, b = C[i], off[i]
        rings.append([bm.verts.new(P(x0, a.y, a.x)), bm.verts.new(P(x1, a.y, a.x)), bm.verts.new(P(x1, b.y, b.x)),
                      bm.verts.new(P(x0, b.y, b.x))])
    # UV: eğri boyunca yay × kesitin çevresi (en, kalınlık, en, kalınlık); uç kapaklar ayrı ada
    S = [0.0]
    for i in range(1, n):
        S.append(S[-1] + (C[i] - C[i - 1]).length)
    w = abs(x1 - x0)
    U = [0.0, w, w + thick, 2 * w + thick, 2 * w + 2 * thick]
    for i in range(n - 1):
        for j in range(4):
            f = bm.faces.new((rings[i][j], rings[i][(j + 1) % 4], rings[i + 1][(j + 1) % 4], rings[i + 1][j]))
            set_uv(f, lay, ((U[j], S[i]), (U[j + 1], S[i]), (U[j + 1], S[i + 1]), (U[j], S[i + 1])))
    cap = [(0.0, 0.0), (w, 0.0), (w, thick), (0.0, thick)]
    f = bm.faces.new(rings[0])
    set_uv(f, lay, [(u - 3.0, v) for (u, v) in cap])
    f = bm.faces.new(list(reversed(rings[-1])))
    set_uv(f, lay, [(u - 6.0, v) for (u, v) in reversed(cap)])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return obj_from(bm, name, smooth=True)


def rot_y(a):
    return Matrix.Rotation(a, 3, 'Y')


def rot_x(a):
    return Matrix.Rotation(a, 3, 'X')


def rot_z(a):
    return Matrix.Rotation(a, 3, 'Z')


def facing(n, up=(0, 1, 0)):
    """Yerel z'yi n'ye, yerel y'yi up'a yakın çeviren döndürme (oyun ekseni)."""
    z = Vector(n).normalized()
    y = Vector(up)
    x = y.cross(z)
    if x.length < 1e-6:
        x = Vector((1, 0, 0)).cross(z)
    x.normalize()
    y = z.cross(x).normalized()
    return Matrix((x, y, z)).transposed()


def star(c, R, depth, normal, name='yildiz', inner=0.42):
    """Beş köşeli kabarık yıldız: normal yönüne bakar."""
    nrm = Vector(normal).normalized()
    u = nrm.cross(Vector((0, 1, 0)) if abs(nrm.y) < 0.9 else Vector((1, 0, 0))).normalized()
    w = nrm.cross(u).normalized()
    bm = bmesh.new()
    lay = uv_layer(bm)
    cv = Vector(c)
    ring, ruv = [], []
    for i in range(10):
        a = math.pi / 2 + i * math.pi / 5
        rr = R if i % 2 == 0 else R * inner
        p = cv + (w * math.sin(a) + u * math.cos(a)) * rr
        ring.append(bm.verts.new(P(p.x, p.y, p.z)))
        ruv.append((math.cos(a) * rr, math.sin(a) * rr))
    f = cv + nrm * depth
    bk = cv - nrm * depth * 0.5
    tf = bm.verts.new(P(f.x, f.y, f.z))
    tb = bm.verts.new(P(bk.x, bk.y, bk.z))
    o2 = 3 * R
    for i in range(10):
        j = (i + 1) % 10
        a, b = ring[i], ring[j]
        set_uv(bm.faces.new((a, b, tf)), lay, (ruv[i], ruv[j], (0.0, 0.0)))
        set_uv(bm.faces.new((b, a, tb)), lay, ((ruv[j][0] + o2, ruv[j][1]), (ruv[i][0] + o2, ruv[i][1]), (o2, 0.0)))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return obj_from(bm, name, smooth=False)


def leaf(c, along, normal, L, W, spikes=False, bend=0.12, thick=0.0025, name='yaprak'):
    """Yassı yaprak: c sapın dibi, along uzunluk, normal yüz yönü. spikes: çobanpüskülü dikenleri. Orta damar hafif kabarık."""
    a = Vector(along).normalized()
    s = Vector(normal).normalized().cross(a).normalized()
    nr = a.cross(s).normalized()
    K = 12
    rows = []
    for k in range(K + 1):
        u = k / K
        w = W * math.sin(math.pi * min(u, 0.999)) ** 0.7
        if spikes and k % 3 == 2:
            w *= 1.45
        base = Vector(c) + a * (u * L) + nr * (bend * L * math.sin(math.pi * u * 0.9))
        rows.append([base + s * (q * w) - nr * (abs(q) * w * 0.25) for q in (-1.0, -0.5, 0.0, 0.5, 1.0)])
    bm = bmesh.new()
    lay = uv_layer(bm)
    top = [[bm.verts.new(P(*(p + nr * thick * 0.5))) for p in r] for r in rows]
    bot = [[bm.verts.new(P(*(p - nr * thick * 0.5))) for p in r] for r in rows]
    # UV: yaprağın düzlemi (boy × en); alt yüz ve kenarlar ayrı ada
    puv = [[((r[q] - rows[k][2]).dot(s), k / K * L) for q in range(5)] for k, r in enumerate(rows)]
    o2 = 3 * W + 0.05
    for k in range(K):
        for j in range(4):
            f = bm.faces.new((top[k][j], top[k][j + 1], top[k + 1][j + 1], top[k + 1][j]))
            set_uv(f, lay, (puv[k][j], puv[k][j + 1], puv[k + 1][j + 1], puv[k + 1][j]))
            f = bm.faces.new((bot[k][j + 1], bot[k][j], bot[k + 1][j], bot[k + 1][j + 1]))
            set_uv(f, lay, [(o2 + a, b_) for (a, b_) in (puv[k][j + 1], puv[k][j], puv[k + 1][j], puv[k + 1][j + 1])])
        for j, ox in ((0, 2 * o2), (4, 2 * o2 + 0.03)):
            f = bm.faces.new((top[k][j], top[k + 1][j], bot[k + 1][j], bot[k][j]))
            v0, v1 = k / K * L, (k + 1) / K * L
            set_uv(f, lay, ((ox, v0), (ox, v1), (ox + thick, v1), (ox + thick, v0)))
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return obj_from(bm, name)


def pillow(c, half, rot=None, face='top', buttons=(), puff=0.02, dimple=0.016, sigma=0.12, cuts=18, n=5.0, name='yastik'):
    """Kapitone minder: yuvarlak köşeli kutu, şişkin yüz, düğme yerlerinde çukur. half yarı boylar; buttons (u, v) birim yüz
    koordinatları (face 'top': u x, v z; 'front': u x, v y)."""
    b = bmesh.new()
    bmesh.ops.create_cube(b, size=2.0)
    bmesh.ops.subdivide_edges(b, edges=b.edges[:], cuts=cuts, use_grid_fill=True)
    plane_uv(b, (half[0], half[2], half[1]), off=2.2 * max(half))
    hw = half[1] if face == 'top' else half[2]
    for vv in b.verts:
        x, y, z = vv.co.x, vv.co.z, -vv.co.y
        s = (abs(x) ** n + abs(y) ** n + abs(z) ** n) ** (1.0 / n)
        x, y, z = x / s, y / s, z / s
        u, v, w = (x, z, y) if face == 'top' else (x, y, z)
        if w > 0:
            dw = puff * max(0.0, 1 - u * u) * max(0.0, 1 - v * v)
            for (bu, bv) in buttons:
                dw -= dimple * math.exp(-((u - bu) ** 2 + (v - bv) ** 2) / (sigma * sigma)) * min(1.0, w * 1.4)
            w += dw / hw
        x, y, z = (u, w, v) if face == 'top' else (u, v, w)
        g = Vector((x * half[0], y * half[1], z * half[2]))
        if rot:
            g = rot @ g
        vv.co = P(c[0] + g.x, c[1] + g.y, c[2] + g.z)
    return obj_from(b, name)


def pillow_point(c, half, rot, face, u, v, puff, dimple):
    """Kapitone yüzdeki düğme çukurunun dibi (düğme yeri)."""
    hw = half[1] if face == 'top' else half[2]
    w = 1 + (puff * (1 - u * u) * (1 - v * v) - dimple) / hw
    x, y, z = (u, w, v) if face == 'top' else (u, v, w)
    g = Vector((x * half[0], y * half[1], z * half[2]))
    if rot:
        g = rot @ g
    return Vector(c) + g


def resample(poly, step):
    """Kırık çizgiyi eşit aralıkla örnekle (Vector listesi)."""
    out = [poly[0]]
    acc = 0.0
    for i in range(1, len(poly)):
        a, b = poly[i - 1], poly[i]
        d = (b - a).length
        while acc + d >= step:
            t = (step - acc) / d
            a = a + (b - a) * t
            d = (b - a).length
            out.append(a)
            acc = 0.0
        acc += d
    return out


def spiral2(cz, cy, u, v, r0, turns, k, n=40):
    """(z, y) düzleminde sarmal: r = r0·e^(−kθ); u, v 2 boyutlu birim yönler. [(z, y)]."""
    out = []
    for i in range(n + 1):
        th = turns * 2 * math.pi * i / n
        r = r0 * math.exp(-k * th)
        out.append((cz + (u[0] * math.cos(th) + v[0] * math.sin(th)) * r, cy + (u[1] * math.cos(th) + v[1] * math.sin(th)) * r))
    return out


def sleigh_bell(c, r, up, name='can'):
    """Kızak çıngırağı: küre, ekvator kuşağı, tepe halkası; altta koyu yarık (boyada)."""
    up = Vector(up).normalized()
    rot = facing(up.cross(Vector((1, 0, 0))) if abs(up.x) < 0.9 else Vector((0, 0, 1)), up)
    o = ellipsoid(c, (r, r * 0.96, r), 14, 10, rot=rot, name=name)
    cv = Vector(c)

    def col(g, _vi):
        q = Vector(g) - cv
        h = q.dot(up) / r
        side = abs(q.dot(rot.col[0])) / r
        if h < -0.5 and side < 0.2:
            return 0x3A2A10
        return GOLD
    parts = [(o, col)]
    parts.append((torus(tuple(cv), tuple(up), r * 1.0, r * 0.09, 18, 5, name='can_kusak'), GOLD_D))
    parts.append((torus(tuple(cv + up * (r * 1.12)), tuple(rot.col[0]), r * 0.3, r * 0.08, 10, 5, name='can_halka'), GOLD_D))
    return parts


def curl(root, down, side, L, R, turns, r0, seg=6, name='bukle', n=5):
    """Sarkıp ucunda kıvrılan bukle (sakal, saç, yele): kök, aşağı yön, kıvrılma yönü, boy, kıvrım yarıçapı, kalınlık."""
    down = Vector(down).normalized()
    side = Vector(side)
    side = (side - down * side.dot(down)).normalized()
    root = Vector(root)
    end = root + down * L
    path = catmull([root, root + down * (L * 0.35) + side * (R * 0.35), root + down * (L * 0.7) - side * (R * 0.25), end], 3)
    c = end + side * R
    u = (end - c).normalized()
    sp = []
    for k in range(1, n * 2 + 1):
        th = turns * 2 * math.pi * k / (n * 2)
        rr = R * math.exp(-0.32 * th)
        sp.append(c + u * math.cos(th) * rr + down * math.sin(th) * rr)
    return sweep([tuple(p) for p in path + sp], lambda t: r0 * (1 - 0.72 * t), seg=seg, name=name)


def lock(path, R, turns, r0, out, seg=8, name='tutam', n=5, flat=0.45, lateral=None, taper=None):
    """Yüzeye yatan tutam (sakal, bıyık): path boyunca (Vector listesi), yassı kesit (en r0, kalınlık r0·flat; en lateral yönünde),
    uca doğru sivrilir; turns > 0 ise ucu out yönüne kıvrılır. taper: t → oran (yoksa varsayılan)."""
    pts = list(path)
    if turns > 0:
        end = path[-1]
        down = (path[-1] - path[-2]).normalized()
        o = Vector(out)
        o = (o - down * o.dot(down)).normalized()
        c = end + o * R
        u = (end - c).normalized()
        for k in range(1, n * 2 + 1):
            th = turns * 2 * math.pi * k / (n * 2)
            rr = R * math.exp(-0.32 * th)
            pts.append(c + u * math.cos(th) * rr + down * math.sin(th) * rr)
    if taper is None:
        taper = lambda t: max(0.12, 1 - 0.88 * t ** 1.4) * (0.75 + 0.25 * sm(t / 0.15))
    if lateral is None:
        return sweep([tuple(p) for p in pts], lambda t: r0 * taper(t), seg=seg, name=name)
    return sweep([tuple(p) for p in pts], None, seg=seg, name=name, lateral=lateral, ell=lambda t: (r0 * taper(t), r0 * flat * taper(t)))


# ---------------------------------------------------------------- kafilenin yerleşimi (oyun ekseni, model merkezi 0)
SLEIGH = Vector((0.0, -1.05, -5.3))            # kızağın yerel başlangıcı: kızak altı (paten tabanı) ortası
PAIR_Z = [-1.7, 0.85, 3.4, 5.95]                # geyik çiftlerinin merkezi (0: kızağa en yakın)
PAIR_Y = [-0.95 + 0.18 * k for k in range(4)]   # geyiğin "yer" düzlemi (toynak altı)
PAIR_X = 0.55
DEERS = []                                      # (sıra, x, y, z, ölçek, ton)
rng = random.Random(1225)
for k in range(4):
    for s in (1, -1):
        i = len(DEERS)
        DEERS.append((i, s * PAIR_X + rng.uniform(-0.03, 0.03), PAIR_Y[k] + rng.uniform(-0.04, 0.04), PAIR_Z[k] + rng.uniform(-0.06, 0.06),
                      rng.uniform(0.94, 1.05), rng.uniform(0.9, 1.08)))


def SL(x, y, z):
    """Kızağın yerel noktası → model ekseni."""
    return (SLEIGH.x + x, SLEIGH.y + y, SLEIGH.z + z)


# Noel Baba kızağa göre büyütülür (oyunda yukarıdan bakılır; kızağın içinde seçilsin): ayak tabanı hizasından ölçeklenir
SANTA_S, SANTA_PIV, SANTA_SH = 1.28, (0.0, 0.42, -0.45), (0.0, 0.0, 0.06)


def SP(x, y, z):
    """Noel Baba'nın yerel noktası (kızak ekseninde, ölçeksiz tasarım) → model ekseni."""
    q = [SANTA_PIV[k] + (v - SANTA_PIV[k]) * SANTA_S + SANTA_SH[k] for k, v in enumerate((x, y, z))]
    return SL(*q)


def SPI(g):
    """Model noktası → Noel Baba'nın ölçeksiz yerel noktası (renk bölgeleri için)."""
    loc = (g[0] - SLEIGH.x, g[1] - SLEIGH.y, g[2] - SLEIGH.z)
    return tuple(SANTA_PIV[k] + (loc[k] - SANTA_SH[k] - SANTA_PIV[k]) / SANTA_S for k in range(3))


# ---------------------------------------------------------------- iskelet (1. sürümle aynı: animasyon ve oyun bunlara bağlı)
DEER_BONES = {
    'govde': (None, (0, 1.04, -0.45), (0, 1.1, 0.42)),
    'boyun': ('govde', (0, 1.12, 0.5), (0, 1.5, 0.76)),
    'bas': ('boyun', (0, 1.56, 0.8), (0, 1.52, 1.1)),
    'kuyruk': ('govde', (0, 1.02, -0.7), (0, 0.98, -0.88)),
}
for s, sd in (('L', 1), ('R', -1)):
    DEER_BONES.update({
        f'on{s}_a': ('govde', (sd * 0.135, 0.98, 0.35), (sd * 0.135, 0.72, 0.36)),
        f'on{s}_b': (f'on{s}_a', (sd * 0.135, 0.72, 0.36), (sd * 0.135, 0.41, 0.385)),
        f'on{s}_c': (f'on{s}_b', (sd * 0.135, 0.41, 0.385), (sd * 0.135, 0.04, 0.42)),
        f'ar{s}_a': ('govde', (sd * 0.14, 0.96, -0.46), (sd * 0.15, 0.72, -0.33)),
        f'ar{s}_b': (f'ar{s}_a', (sd * 0.15, 0.72, -0.33), (sd * 0.14, 0.44, -0.6)),
        f'ar{s}_c': (f'ar{s}_b', (sd * 0.14, 0.44, -0.6), (sd * 0.14, 0.04, -0.52)),
    })


def deer_pt(d, p):
    """Şablon geyik noktası (yerel) → model ekseni (geyik d'nin yeri ve ölçeği)."""
    _i, x, y, z, sc, _t = d
    return (x + p[0] * sc, y + p[1] * sc, z + p[2] * sc)


def deer_loc(d, g):
    return ((g[0] - d[1]) / d[4], (g[1] - d[2]) / d[4], (g[2] - d[3]) / d[4])


BONES = {'kok': (None, (0, -0.3, 0), (0, 0.2, 0)), 'kizak': ('kok', SL(0, 0.34, -0.2), SL(0, 0.9, -0.2))}
SANTA = {
    'n_kalca': ('kizak', (0, 0.70, -0.45), (0, 0.97, -0.46)),
    'n_gogus': ('n_kalca', (0, 0.97, -0.46), (0, 1.28, -0.5)),
    'n_bas': ('n_gogus', (0, 1.3, -0.49), (0, 1.56, -0.46)),
}
for s, sd in (('L', 1), ('R', -1)):
    SANTA.update({
        f'n_kol{s}': ('n_gogus', (sd * 0.2, 1.22, -0.5), (sd * 0.3, 0.99, -0.4)),
        f'n_onkol{s}': (f'n_kol{s}', (sd * 0.3, 0.99, -0.4), (sd * 0.2, 1.0, -0.12)),
        f'n_el{s}': (f'n_onkol{s}', (sd * 0.2, 1.0, -0.12), (sd * 0.18, 1.0, 0.0)),
        f'n_uyluk{s}': ('n_kalca', (sd * 0.11, 0.72, -0.44), (sd * 0.12, 0.74, -0.03)),
        f'n_baldir{s}': (f'n_uyluk{s}', (sd * 0.12, 0.74, -0.03), (sd * 0.13, 0.46, 0.08)),
        f'n_ayak{s}': (f'n_baldir{s}', (sd * 0.13, 0.46, 0.08), (sd * 0.13, 0.44, 0.26)),
    })
for n, (par, h, t) in SANTA.items():
    BONES[n] = (par, SP(*h), SP(*t))
for d in DEERS:
    i = d[0]
    for n, (par, h, t) in DEER_BONES.items():
        BONES[f'g{i}_{n}'] = (f'g{i}_{par}' if par else 'kok', deer_pt(d, h), deer_pt(d, t))

arm_data = bpy.data.armatures.new('iskelet')
arm = bpy.data.objects.new('noel_iskelet', arm_data)
scene.collection.objects.link(arm)
ctx_obj(arm)
bpy.ops.object.mode_set(mode='EDIT')
for name, (parent, hp, tp) in BONES.items():
    eb = arm_data.edit_bones.new(name)
    eb.head = P(*hp)
    eb.tail = P(*tp)
    eb.roll = 0
    if parent:
        eb.parent = arm_data.edit_bones[parent]
        eb.use_connect = False
bpy.ops.object.mode_set(mode='OBJECT')
arm_data.bones['kok'].use_deform = False
SEG = {n: (Vector(BONES[n][1]), Vector(BONES[n][2])) for n in BONES}


def seg_dist(p, a, b):
    ab = b - a
    t = max(0.0, min(1.0, (p - a).dot(ab) / max(ab.length_squared, 1e-9)))
    return (a + ab * t - p).length


def bind_near(o, cands, power=4.0, keep=3):
    """Ağırlık: aday kemiklerin doğru parçalarına uzaklıktan (1/d^power), en büyük keep tanesi, toplam 1."""
    groups = {n: o.vertex_groups.get(n) or o.vertex_groups.new(name=n) for n in cands}
    for v in o.data.vertices:
        p = Vector(G(v.co))
        ws = sorted(((1.0 / (seg_dist(p, *SEG[n]) ** power + 1e-7), n) for n in cands), reverse=True)[:keep]
        tot = sum(w for w, _ in ws)
        for w, n in ws:
            if w / tot > 0.02:
                groups[n].add([v.index], w / tot, 'REPLACE')
    return o


def bind_rigid(o, bone):
    vg = o.vertex_groups.get(bone) or o.vertex_groups.new(name=bone)
    vg.add(list(range(len(o.data.vertices))), 1.0, 'REPLACE')
    return o


def bind_line(o, a_bone, b_bone, a_pt, b_pt):
    """Uzun ip (dizgin, koşum kayışı): a ucundan b ucuna doğru iki kemik arasında doğrusal geçiş."""
    ga = o.vertex_groups.get(a_bone) or o.vertex_groups.new(name=a_bone)
    gb = o.vertex_groups.get(b_bone) or o.vertex_groups.new(name=b_bone)
    A, B = Vector(a_pt), Vector(b_pt)
    ab = B - A
    for v in o.data.vertices:
        p = Vector(G(v.co))
        t = max(0.0, min(1.0, (p - A).dot(ab) / max(ab.length_squared, 1e-9)))
        t = t * t * (3 - 2 * t)
        if 1 - t > 1e-3:
            ga.add([v.index], 1 - t, 'REPLACE')
        if t > 1e-3:
            gb.add([v.index], t, 'REPLACE')
    return o


SANTA_MODE = False   # Noel Baba bölümünde parçalar ölçeksiz kurulur, part() büyütür (konum ve boy birlikte)


def santa_scale(o):
    for v in o.data.vertices:
        lx, ly, lz = (a - b for a, b in zip(G(v.co), SLEIGH))
        q = [SANTA_PIV[k] + (c - SANTA_PIV[k]) * SANTA_S + SANTA_SH[k] for k, c in enumerate((lx, ly, lz))]
        v.co = P(*SL(*q))


def part(o, col, kind=None, bone=None, near=None, mat=None, col2=None, power=4.0):
    """Parçayı boya, yüzey türünü ver, kemiğe bağla. kind GLOWS: ışıklı ağ; GOLDS: altın (varsayılan yüzey)."""
    if kind is None:
        kind = MAIN
    if SANTA_MODE:
        santa_scale(o)
    paint(o, col)
    if kind is not GLOWS:
        paint(o, col2 if col2 is not None else col, 'Col2')
        o['mat'] = mat or ('altin' if kind is GOLDS else 'boya')
        o['grp'] = CUR_GRP
        kind = MAIN
        # Doku sıklığı: UV metre cinsinden; Noel Baba ve kızak daha sık (Noel Baba ayrıca tasarım boyundan gerçek boya)
        k = UV_DENS[CUR_GRP] * (SANTA_S if SANTA_MODE else 1.0)
        lay = o.data.uv_layers.get(UVN)
        if lay and k != 1.0:
            a = np.empty(len(lay.data) * 2, np.float32)
            lay.data.foreach_get('uv', a)
            lay.data.foreach_set('uv', a * k)
    if bone:
        bind_rigid(o, bone)
    elif near:
        bind_near(o, near, power)
    kind.append(o)
    return o


def pchip(xs, ys):
    """Tekdüze kübik Hermite (Fritsch–Carlson): istasyonlardan aşmadan ve basamaksız geçen eğri."""
    n = len(xs)
    h = [max(xs[k + 1] - xs[k], 1e-9) for k in range(n - 1)]
    d = [(ys[k + 1] - ys[k]) / h[k] for k in range(n - 1)]
    m = [d[0]] + [0.0] * (n - 2) + [d[-1]]
    for k in range(1, n - 1):
        if d[k - 1] * d[k] > 0:
            w1, w2 = 2 * h[k] + h[k - 1], h[k] + 2 * h[k - 1]
            m[k] = (w1 + w2) / (w1 / d[k - 1] + w2 / d[k])

    def f(t):
        if t <= xs[0]:
            return ys[0]
        if t >= xs[-1]:
            return ys[-1]
        k = max(i for i in range(n - 1) if xs[i] <= t)
        u = (t - xs[k]) / h[k]
        u2, u3 = u * u, u * u * u
        return ((2 * u3 - 3 * u2 + 1) * ys[k] + (u3 - 2 * u2 + u) * h[k] * m[k] + (3 * u2 - 2 * u3) * ys[k + 1]
                + (u3 - u2) * h[k] * m[k + 1])
    return f


def stations_ell(ctrl, table):
    """Kesit tablosundan (z, y, yarı en, yarı yükseklik) yay parametresine göre (a, b). İstasyonlardan tekdüze kübikle geçer:
    istasyon başına yumuşak basamak (smoothstep) her istasyonda düzlük bırakıyordu; arkadan bakınca sağrıda, önden burunda
    iç içe halkalar görünüyordu."""
    L = [0.0]
    for k in range(1, len(ctrl)):
        L.append(L[-1] + (ctrl[k] - ctrl[k - 1]).length)
    ts = [L[k] / L[-1] for k in range(len(table))]
    fa, fb = pchip(ts, [r[2] for r in table]), pchip(ts, [r[3] for r in table])
    return lambda t: (fa(t), fb(t))


# ================================================================ GEYİKLER
# Gövde ve boyun kesitleri (şablon yerel ekseni: toynak altı y = 0, gövde ortası z = 0): (z, y merkez, yarı en, yarı yükseklik).
# Baş ayrı süpürme (HEAD): boyun ucu başın içinde kalır.
BODY = [(-0.78, 1.0, 0.04, 0.05), (-0.74, 1.0, 0.12, 0.14), (-0.66, 0.998, 0.185, 0.205), (-0.54, 0.99, 0.222, 0.24),
        (-0.4, 0.983, 0.232, 0.25), (-0.22, 0.975, 0.236, 0.252), (0.02, 0.978, 0.25, 0.283), (0.25, 1.0, 0.248, 0.3),
        (0.42, 1.055, 0.212, 0.278)]
NECK = [(0.54, 1.18, 0.16, 0.196), (0.64, 1.33, 0.128, 0.146), (0.72, 1.47, 0.108, 0.116), (0.8, 1.57, 0.098, 0.1),
        (0.86, 1.615, 0.082, 0.085)]
SPINE = BODY + NECK
HEAD = [(0.755, 1.64, 0.045, 0.05), (0.775, 1.645, 0.078, 0.082), (0.82, 1.645, 0.094, 0.094), (0.88, 1.637, 0.095, 0.09),
        (0.94, 1.622, 0.083, 0.08), (1.0, 1.6, 0.07, 0.072), (1.06, 1.577, 0.061, 0.064), (1.11, 1.556, 0.057, 0.058),
        (1.15, 1.54, 0.054, 0.053), (1.175, 1.532, 0.045, 0.044), (1.19, 1.528, 0.02, 0.022)]


def spine_at(lz):
    """Gövde ve boyun ekseni: z'de kesitin (y merkez, yarı en, yarı yükseklik) değeri (doğrusal)."""
    for k in range(len(SPINE) - 1):
        z0, y0, a0, b0 = SPINE[k]
        z1, y1, a1, b1 = SPINE[k + 1]
        if z0 <= lz <= z1:
            u = (lz - z0) / (z1 - z0)
            return y0 + (y1 - y0) * u, a0 + (a1 - a0) * u, b0 + (b1 - b0) * u
    z, y, a, b = SPINE[-1] if lz > 0 else SPINE[0]
    return y, a, b


def deer_body(d):
    i, _x, _y, _z, sc, tone = d
    ctrl = [Vector((0.0, y, z)) for (z, y, _a, _b) in SPINE]
    ell = stations_ell(ctrl, SPINE)
    o = sweep([deer_pt(d, p) for p in catmull(ctrl, 6)], None, seg=26, name=f'geyik{i}', lateral=(1, 0, 0),
              ell=lambda t: tuple(x * sc for x in ell(t)))

    def shape(g, n):
        lx, ly, lz = deer_loc(d, g)
        ax = abs(lx)
        k = 0.017 * gauss(ax - 0.16, ly - 1.13, lz - 0.3, 0.09, 0.12, 0.12)       # kürek kemiği
        k += 0.011 * gauss(ax - 0.15, ly - 0.9, lz - 0.34, 0.08, 0.1, 0.08)       # dirsek üstü
        k += 0.022 * gauss(ax - 0.16, ly - 1.08, lz + 0.5, 0.09, 0.15, 0.15)      # sağrı
        k += 0.012 * gauss(ax - 0.13, ly - 0.88, lz + 0.62, 0.08, 0.1, 0.09)      # uyluk arkası
        if n.y < -0.45 and -0.52 < lz < -0.04:
            k -= 0.026 * math.sin((lz + 0.52) / 0.48 * math.pi) * min(1.0, (-n.y - 0.45) * 3)   # karın içe çekik
        if n.y < -0.3 and 0.12 < lz < 0.5:
            k += 0.012 * math.sin((lz - 0.12) / 0.38 * math.pi)                     # derin göğüs
        if abs(n.x) > 0.55 and -0.22 < lz < 0.22 and 0.84 < ly < 1.12:
            k += 0.0028 * math.sin(lz * 72.0) * (abs(n.x) - 0.55) * 2.2              # kaburga
        if 0.48 < lz < 0.84 and n.y < -0.2:
            k += 0.012 * math.sin((lz - 0.48) / 0.36 * math.pi) * (0.6 + 0.4 * fbm(g * 40.0, 2, i))   # boyun altı yele
        k += 0.0045 * fbm(g * 21.0, 2, i) + 0.0018 * fbm(g * 63.0, 1, i + 3)        # tüy öbekleri
        return k * sc
    displace(o, shape)

    def col(g, _vi):
        lx, ly, lz = deer_loc(d, g)
        base, dark = mulc(DEER, tone), mulc(DEER_D, tone)
        top = 1.0 + 0.2 * max(0.0, min(1.0, lz + 0.6))
        c = lerpc(base, dark, sm((ly - top - 0.1) / 0.1) * sm((0.55 - lz) / 0.1))            # koyu sırt
        c = lerpc(c, lerpc(DEER_L, RUFF, 0.25), sm((0.9 - ly) / 0.07) * sm((0.5 - lz) / 0.1))  # açık karın
        c = lerpc(c, RUMP, sm((-0.6 - lz) / 0.05) * sm((1.12 - ly) / 0.08))                    # beyaz sağrı
        c = lerpc(c, dark, sm((-0.66 - lz) / 0.04) * sm((ly - 1.1) / 0.05))
        mane = sm((lz - 0.44) / 0.06) * sm((1.04 + (lz - 0.3) * 1.3 - ly) / 0.05)
        c = lerpc(c, lerpc(RUFF, DEER_L, 0.12), mane)                                            # boyun yelesi
        c = lerpc(c, dark, sm((lz - 0.8) / 0.06) * (1 - mane))
        return c
    part(o, col, near=[f'g{i}_govde', f'g{i}_boyun', f'g{i}_bas'], mat='kurk', power=5)
    return o


def cup_leaf(c, rad, rot, depth=1.5, u=14, v=10, name='kulak'):
    """Çukur yaprak (kulak): elipsin ön yüzü içe çökertilir. Dönüş: (nesne, iç yüz köşeleri)."""
    b = bmesh.new()
    uv_layer(b)
    bmesh.ops.create_uvsphere(b, u_segments=u, v_segments=v, radius=1.0, calc_uvs=True)
    sphere_uv(b, rad[0], rad[1], rad[2])
    inside = set()
    for vv in b.verts:
        x, y, z = vv.co.x, vv.co.z, -vv.co.y
        if z > 0:
            z -= depth * max(0.0, 1 - y * y) * max(0.0, 1 - x * x) * min(1.0, z * 3)
            inside.add(vv.index)
        g = rot @ Vector((x * rad[0], y * rad[1], z * rad[2]))
        vv.co = P(c[0] + g.x, c[1] + g.y, c[2] + g.z)
    b.verts.index_update()
    return obj_from(b, name), inside


def deer_head(d, rnd):
    i, _x, _y, _z, sc, tone = d
    ctrl = [Vector((0.0, y, z)) for (z, y, _a, _b) in HEAD]
    ell = stations_ell(ctrl, HEAD)
    o = sweep([deer_pt(d, p) for p in catmull(ctrl, 6)], None, seg=24, name=f'bas{i}', lateral=(1, 0, 0),
              ell=lambda t: tuple(x * sc for x in ell(t)))

    def shape(g, n):
        lx, ly, lz = deer_loc(d, g)
        ax = abs(lx)
        k = 0.008 * gauss(ax - 0.058, ly - 1.668, lz - 0.915, 0.03, 0.018, 0.035)     # kaş kemeri
        k -= 0.007 * gauss(ax - 0.078, ly - 1.63, lz - 0.93, 0.022, 0.02, 0.022)      # göz çukuru
        k += 0.008 * gauss(ax - 0.07, ly - 1.585, lz - 0.89, 0.03, 0.035, 0.06)       # yanak
        k -= 0.008 * gauss(ax - 0.024, ly - 1.54, lz - 1.18, 0.012, 0.012, 0.012)     # burun delikleri
        k += 0.004 * gauss(lx, ly - 1.6, lz - 1.04, 0.02, 0.02, 0.07)                 # burun sırtı
        k += 0.005 * gauss(lx, ly - 1.495, lz - 1.12, 0.035, 0.02, 0.04)              # çene
        k += 0.0015 * fbm(g * 50.0, 2, i)
        return k * sc
    displace(o, shape)
    eye = Vector((0.078, 1.632, 0.93))

    def col(g, _vi):
        lx, ly, lz = deer_loc(d, g)
        c = mulc(DEER, tone)
        c = lerpc(c, mulc(DEER_D, tone), sm((ly - 1.64) / 0.04))
        c = lerpc(c, mulc(MUZZLE, tone), sm((lz - 0.98) / 0.1))
        c = lerpc(c, lerpc(DEER_L, RUFF, 0.4), sm((1.565 - ly) / 0.03) * sm((1.05 - lz) / 0.1))
        e = (Vector((abs(lx), ly, lz)) - eye).length
        c = lerpc(c, mulc(DEER_D, tone * 0.8), sm((0.036 - e) / 0.014))
        return lerpc(c, DNOSE, sm((lz - 1.152) / 0.014))
    part(o, col, near=[f'g{i}_boyun', f'g{i}_bas'], mat='kurk', power=6)
    for sd in (1, -1):
        # Kulak: başın arkasında yana açılan çukur yaprak; içi açık renk
        rot = rot_z(sd * -1.05) @ rot_x(0.55)
        ear, inside = cup_leaf(deer_pt(d, (sd * 0.1, 1.668, 0.8)), (0.034 * sc, 0.088 * sc, 0.022 * sc), rot)
        part(ear, lambda g, vi, ins=inside: EAR_IN if vi in ins else mulc(DEER_D, tone), bone=f'g{i}_bas', mat='kurk')
        # Göz: parlak koyu küre, çevresinde göz kapağı
        ec = deer_pt(d, (sd * eye.x, eye.y, eye.z))
        part(ellipsoid(ec, (0.018 * sc, 0.017 * sc, 0.018 * sc), 12, 8, name='goz'), EYE, bone=f'g{i}_bas', mat='goz')
        part(torus(ec, (sd, 0.15, 0.35), 0.018 * sc, 0.0045 * sc, 16, 6, name='kapak'), mulc(DEER_D, tone * 0.85), bone=f'g{i}_bas', mat='kurk')
        antler(d, sd, rnd)
    # Kuyruk: kısa, kabarık, krem; yalnız sırtı kahve (arkadan bakınca sağrının ortasında koyu delik gibi duruyordu)
    tail = ellipsoid(deer_pt(d, (0, 1.0, -0.8)), (0.055 * sc, 0.075 * sc, 0.062 * sc), 14, 10, rot=rot_x(0.6), name='kuyruk')
    fluff(tail, 0.008 * sc, 60.0, i)
    part(tail, lambda g, vi: lerpc(RUMP, lerpc(RUMP, mulc(DEER, tone), 0.6), sm((deer_loc(d, g)[1] - 1.035) / 0.03)),
         near=[f'g{i}_kuyruk', f'g{i}_govde'], mat='bkurk')
    # Boyun altındaki uzun beyaz yele: sarkan kıl tutamları
    for k in range(28):
        u = rnd.uniform(0.0, 1.0)
        lz = 0.5 + 0.34 * u
        yc, a, b = spine_at(lz)
        lx = rnd.uniform(-0.75, 0.75) * a * (1 - 0.3 * u)
        ly = yc - b * 0.9 * math.sqrt(max(0.0, 1 - (lx / a) ** 2)) + 0.012
        root = Vector(deer_pt(d, (lx, ly, lz)))
        L = rnd.uniform(0.07, 0.15) * sc * (1 - 0.35 * abs(lx) / a)
        o2 = curl(root, (lx * 0.6, -1.0, 0.35 + 0.3 * u), (rnd.choice((-1, 1)) * 0.5, 0, 1), L, 0.012 * sc, 0.6, 0.0095 * sc, seg=5, name='yele')
        part(o2, lerpc(RUFF, DEER_L, rnd.uniform(0.0, 0.25)), near=[f'g{i}_boyun', f'g{i}_govde', f'g{i}_bas'], mat='sac')


def deer_leg(d, side, front):
    i, _x, _y, _z, sc, tone = d
    sd = 1 if side == 'L' else -1
    if front:
        J = [(0.13, 1.0, 0.33, 0.1), (0.135, 0.85, 0.36, 0.088), (0.135, 0.72, 0.36, 0.07), (0.135, 0.56, 0.372, 0.052),
             (0.135, 0.42, 0.385, 0.048), (0.135, 0.36, 0.385, 0.04), (0.135, 0.15, 0.385, 0.031), (0.135, 0.09, 0.398, 0.039),
             (0.135, 0.06, 0.418, 0.034)]
        pre = f'on{side}'
    else:
        J = [(0.1, 1.0, -0.46, 0.12), (0.12, 0.85, -0.39, 0.105), (0.13, 0.72, -0.33, 0.085), (0.138, 0.58, -0.47, 0.066),
             (0.14, 0.46, -0.59, 0.052), (0.14, 0.4, -0.595, 0.043), (0.14, 0.15, -0.555, 0.031), (0.14, 0.09, -0.54, 0.039),
             (0.14, 0.06, -0.52, 0.034)]
        pre = f'ar{side}'
    ctrl = [Vector((sd * x, y, z)) for (x, y, z, _r) in J]
    L = [0.0]
    for k in range(1, len(ctrl)):
        L.append(L[-1] + (ctrl[k] - ctrl[k - 1]).length)
    R = [(L[k] / L[-1], J[k][3]) for k in range(len(J))]

    def rad(t):
        for k in range(len(R) - 1):
            if R[k][0] <= t <= R[k + 1][0]:
                u = sm((t - R[k][0]) / max(R[k + 1][0] - R[k][0], 1e-9))
                return (R[k][1] + (R[k + 1][1] - R[k][1]) * u) * sc
        return R[-1][1] * sc
    o = sweep([deer_pt(d, p) for p in catmull(ctrl, 4)], rad, seg=12, name=f'bacak{i}{pre}')
    displace(o, lambda g, n: 0.002 * sc * fbm(g * 45.0, 2, i))

    def col(g, _vi):
        ly = deer_loc(d, g)[1]
        c = mulc(lerpc(DEER_D, DEER, sm((ly - 0.6) / 0.25)), tone)
        c = lerpc(mulc(LEG, tone), c, sm((ly - 0.44) / 0.12))
        return lerpc(c, RUMP, sm((0.15 - ly) / 0.03) * sm((ly - 0.07) / 0.02))    # toynak üstünde beyaz çorap
    part(o, col, near=[f'g{i}_govde', f'g{i}_{pre}_a', f'g{i}_{pre}_b', f'g{i}_{pre}_c'], mat='kurk_dik', power=5)
    # Çatal toynak (iki yarım) ve arkada iki mahmuz tırnağı
    z0 = 0.44 if front else -0.5
    for h in (-1, 1):
        hp = deer_pt(d, (sd * 0.135 + h * 0.025, 0.036, z0 + 0.008))
        part(ellipsoid(hp, (0.024 * sc, 0.036 * sc, 0.052 * sc), 12, 8, rot=rot_y(h * 0.12), name='toynak'), HOOF, bone=f'g{i}_{pre}_c', mat='toynak')
        part(ellipsoid(deer_pt(d, (sd * 0.135 + h * 0.03, 0.1, z0 - 0.05)), (0.011 * sc, 0.016 * sc, 0.017 * sc), 8, 6, name='mahmuz'),
             HOOF, bone=f'g{i}_{pre}_c', mat='toynak')


def antler(d, sd, rnd):
    """Ren geyiği boynuzu: ana dal yukarı-geri kalkar, tepede öne dönüp kürekleşir (3 uç); önde yassı kaş küreği (bir yanda büyük),
    ortada öne bakan dal, arkada kısa dal; dipte pürüzlü taç."""
    i, _x, _y, _z, sc, _t = d
    k = rnd.uniform(0.9, 1.1)
    base = Vector((sd * 0.048, 1.672, 0.815))
    ctrl = [base, base + Vector((sd * 0.035, 0.11 * k, -0.05)), base + Vector((sd * 0.11, 0.28 * k, -0.15 * k)),
            base + Vector((sd * 0.19, 0.45 * k, -0.19 * k)), base + Vector((sd * 0.24, 0.61 * k, -0.14 * k)),
            base + Vector((sd * 0.25, 0.73 * k, -0.04 * k)), base + Vector((sd * 0.22, 0.81 * k, 0.08 * k))]
    beam = catmull(ctrl, 7)

    def bell(t):
        r = (0.03 - 0.013 * t) * sc
        palm = sm((t - 0.72) / 0.18)
        return r * (1 + 1.5 * palm), r * (1 - 0.45 * palm)
    parts = [sweep([deer_pt(d, tuple(p)) for p in beam], None, seg=10, name=f'boynuz{i}', lateral=(0, 0, 1), ell=bell)]
    t0 = (beam[1] - beam[0]).normalized()
    parts.append(torus(deer_pt(d, tuple(base + t0 * 0.012)), tuple(t0), 0.031 * sc, 0.009 * sc, 14, 6, name='tac'))

    def tine(q, dirv, L, r0, r1=0.004, bend=0.25):
        dirv = Vector(dirv).normalized()
        up = Vector((0, 1, 0))
        path = catmull([q, q + dirv * L * 0.5 + up * (L * bend * 0.3), q + dirv * L + up * (L * bend)], 4)
        return sweep([deer_pt(d, tuple(p)) for p in path], lambda t: (r0 + (r1 - r0) * t) * sc, seg=7, name='dal')
    nb = len(beam) - 1
    at = lambda t: beam[min(nb, int(t * nb))]
    # Kaş küreği: tabandan öne, yüzün üstüne uzanan dik yassı kürek (büyüğü bir yanda)
    big = sd == (1 if i % 2 == 0 else -1)
    q0 = at(0.08)
    blade = catmull([q0, q0 + Vector((-sd * 0.02, 0.035, 0.09)), q0 + Vector((-sd * 0.04, 0.03 if big else 0.05, 0.19 if big else 0.12))], 4)
    hgt = 0.045 if big else 0.018
    parts.append(sweep([deer_pt(d, tuple(p)) for p in blade], None, seg=8, name='kurek', lateral=(1, 0, 0),
                       ell=lambda t: (0.007 * sc, (0.012 + hgt * math.sin(min(t, 0.92) * math.pi)) * sc)))
    if big:
        for j in range(3):
            q = blade[-1] + Vector((0, 0.03 - 0.03 * j, -0.01 * j))
            parts.append(tine(q, (-sd * 0.1, 0.3 - 0.4 * j, 1.0), 0.04, 0.008, 0.003, 0.1))
    parts.append(tine(at(0.3), (sd * 0.15, 0.45, 0.9), 0.19 * k, 0.018))
    parts.append(tine(at(0.55), (sd * 0.25, 0.55, -0.75), 0.1 * k, 0.013))
    for j, (dx, dy, dz, L) in enumerate(((0.2, 1.0, 0.25, 0.13), (0.1, 0.8, 0.7, 0.15), (-0.05, 0.4, 1.0, 0.12))):
        parts.append(tine(at(0.84 + 0.07 * j), (sd * dx, dy, dz), L * k, 0.014, 0.004, 0.2))
    for o in parts:
        o2 = displace(o, lambda g, n: 0.0015 * sc * fbm(g * 90.0, 2, i))
        part(o2, lambda g, vi: lerpc(ANT0, ANT1, (deer_loc(d, g)[1] - 1.7) / 0.7), bone=f'g{i}_bas', mat='boynuz')


def ring_frame(tilt):
    """Kayış halkasının ekseni (0, sin, cos) ve çevre eksenleri: u yan (−x), w sagital düzlemde."""
    ax = Vector((0, math.sin(tilt), math.cos(tilt)))
    u = ax.cross(Vector((0, 1, 0)) if abs(ax.y) < 0.9 else Vector((1, 0, 0))).normalized()
    w = ax.cross(u).normalized()
    return ax, u, w


def ring_pts(d, z, y, a, b, tilt, n=40, off=0.0):
    """Gövde ya da boyun kesitini saran halka (yerel z, y merkez; a yan, b dik yarı eksen; eksen eğimi tilt)."""
    ax, u, w = ring_frame(tilt)
    c = Vector((0, y, z))
    return [deer_pt(d, tuple(c + u * math.cos(2 * math.pi * k / n) * (a + off) + w * math.sin(2 * math.pi * k / n) * (b + off))) for k in range(n)], ax


def stud_row(d, pts, every, r, bone, mat='altin'):
    for p in pts[::every]:
        part(ellipsoid(p, (r * d[4],) * 3, 8, 6, name='civi'), GOLD, GOLDS, bone=bone, mat=mat)


def harness(d):
    i, _x, _y, _z, sc, _t = d
    # Gerdanlık: kalın deri halka, iki kenarında altın şerit, üstünde çiviler; gırtlak altında beş çıngırak
    cz, cy, ca, cb, tilt = 0.6, 1.25, 0.17, 0.205, 0.95
    pts, ax = ring_pts(d, cz, cy, ca, cb, tilt, 40, 0.012)
    part(sweep(pts, None, seg=10, name='gerdanlik', lateral=tuple(ax), ell=lambda t: (0.03 * sc, 0.016 * sc), sq=3.0, closed=True, caps=False),
         HARN, bone=f'g{i}_boyun', mat='deri')
    for s2 in (-1, 1):
        pe, _ = ring_pts(d, cz + s2 * 0.028 * math.cos(tilt), cy + s2 * 0.028 * math.sin(tilt), ca, cb, tilt, 40, 0.016)
        part(sweep(pe, 0.0055 * sc, seg=5, name='gerdan_serit', closed=True, caps=False, lateral=tuple(ax)), GOLD, GOLDS, bone=f'g{i}_boyun')
    pt, _ = ring_pts(d, cz, cy, ca, cb, tilt, 40, 0.03)
    stud_row(d, pt[24:40] + pt[0:17], 3, 0.0075, f'g{i}_boyun')
    _ax, u, w = ring_frame(tilt)
    for j in range(5):
        th = math.radians(-40 + 20 * j)
        p = Vector((0, cy, cz)) + u * math.sin(th) * (ca + 0.036) + w * math.cos(th) * (cb + 0.036) + Vector((0, -0.024, 0))
        for o, c in sleigh_bell(deer_pt(d, tuple(p)), 0.025 * sc, (0, 1, -0.2)):
            part(o, c, GOLDS, bone=f'g{i}_boyun')
    # Göğüs kayışı: omuzdan omuza göğsün önünden, altın çivili
    br = [deer_pt(d, (math.sin(a) * 0.255, 1.02 + 0.06 * math.cos(a) ** 2, 0.27 + 0.2 * math.cos(a))) for a in [math.radians(-90 + 12 * k) for k in range(16)]]
    part(strap(br, 0.042 * sc, 0.008 * sc, 'gogus'), HARN, near=[f'g{i}_govde', f'g{i}_boyun'], mat='deri')
    stud_row(d, [Vector(p) + Vector((0, 0, 0.006 * sc)) for p in br], 2, 0.0065, f'g{i}_govde')
    # Kolan: ön bacakların arkasından gövdeyi saran kayış; sırtta kadife eyer, altın kordon, halka
    pk, axk = ring_pts(d, 0.22, 0.99, 0.262, 0.31, 0.0, 44, 0.005)
    part(strap(pk, 0.05 * sc, 0.009 * sc, 'kolan', lateral=tuple(axk), closed=True), HARN, bone=f'g{i}_govde', mat='deri')
    xs = [k / 12 * 0.42 - 0.21 for k in range(13)]
    ytop = lambda x: 1.0 + 0.31 * math.sqrt(max(0.0, 1 - (x / 0.262) ** 2)) + 0.014
    pad = sweep([deer_pt(d, (x, ytop(x), 0.22)) for x in xs], None, seg=10, name='eyer', lateral=(0, 0, 1),
                ell=lambda t: (0.135 * sc, 0.013 * sc), sq=5.0)
    part(pad, PAD, bone=f'g{i}_govde', mat='kadife')
    for s2 in (-1, 1):
        cord = [deer_pt(d, (x, ytop(x) + 0.006, 0.22 + s2 * 0.13)) for x in xs]
        part(sweep(cord, 0.0055 * sc, seg=5, name='kordon'), GOLD, GOLDS, bone=f'g{i}_govde')
    part(torus(deer_pt(d, (0, 1.37, 0.22)), (0, 0, 1), 0.034 * sc, 0.0085 * sc, 16, 6, name='halka'), GOLD, GOLDS, bone=f'g{i}_govde')
    for sd in (1, -1):
        part(box(deer_pt(d, (sd * 0.272, 0.99, 0.22)), (0.012 * sc, 0.07 * sc, 0.06 * sc), name='toka', bev=0.003 * sc), GOLD, GOLDS, bone=f'g{i}_govde')
    # Sağrı kayışı: eyerden kuyruğa sırt boyunca
    back = [deer_pt(d, (0, spine_at(z)[0] + spine_at(z)[2] + 0.008, z)) for z in [0.08 - k * 0.07 for k in range(12)]]
    part(strap(back, 0.034 * sc, 0.007 * sc, 'sagri', lateral=(1, 0, 0)), HARN, near=[f'g{i}_govde', f'g{i}_kuyruk'], mat='deri')
    # Yular: burun ve alın kayışı, yanlarda yanak kayışı, kavşaklarda altın rozet, ağız köşesinde gem halkası
    for (z, y, a, b, tl, nm) in ((1.04, 1.565, 0.078, 0.082, -0.26, 'yular'), (0.87, 1.6, 0.106, 0.106, -0.35, 'alin')):
        pp, axp = ring_pts(d, z, y, a, b, tl, 32, 0.004)
        part(strap(pp, 0.022 * sc, 0.006 * sc, nm, lateral=tuple(axp), closed=True), HARN, bone=f'g{i}_bas', mat='deri')
    for sd in (1, -1):
        ck = [deer_pt(d, (sd * 0.104, 1.6, 0.87)), deer_pt(d, (sd * 0.096, 1.585, 0.955)), deer_pt(d, (sd * 0.082, 1.567, 1.04))]
        part(strap(catmull(ck, 4), 0.02 * sc, 0.006 * sc, 'yanak_kayis', lateral=(0, 1, 0)), HARN, bone=f'g{i}_bas', mat='deri')
        for p in (ck[0], ck[2]):
            q = Vector(p) + Vector((sd * 0.006 * sc, 0, 0))
            part(ellipsoid(tuple(q), (0.0045 * sc, 0.014 * sc, 0.014 * sc), 10, 8, name='rozet'), GOLD, GOLDS, bone=f'g{i}_bas')
        part(torus(deer_pt(d, (sd * 0.062, 1.536, 1.1)), (sd, 0, 0), 0.014 * sc, 0.0035 * sc, 12, 5, name='gem'), GOLD_D, GOLDS, bone=f'g{i}_bas')
    part(ellipsoid(deer_pt(d, (0, 1.705, 0.9)), (0.018 * sc, 0.006 * sc, 0.018 * sc), 12, 6, rot=rot_x(-0.35), name='alin_rozet'), GOLD, GOLDS, bone=f'g{i}_bas')


for d in DEERS:
    rnd = random.Random(500 + d[0])
    deer_body(d)
    for s in ('L', 'R'):
        deer_leg(d, s, True)
        deer_leg(d, s, False)
    deer_head(d, rnd)
    harness(d)
log('geyikler', len(MAIN))

# ================================================================ KIZAK
CUR_GRP = 1
# Yan levhanın çizgisi (z, y), kızağın yerel ekseninde: arkada yük yeri yüksek ve kıvrık, ortada oturma yerine iner, önde yükselip
# kıvrılır. Kapalı eğri (Catmull-Rom).
SIDE = [(-1.8, 0.34), (-1.93, 0.62), (-1.95, 1.02), (-1.88, 1.42), (-1.72, 1.63), (-1.54, 1.61), (-1.42, 1.48), (-1.2, 1.26),
        (-0.9, 1.08), (-0.5, 0.96), (0.0, 0.9), (0.45, 0.92), (0.85, 1.03), (1.15, 1.22), (1.38, 1.46), (1.5, 1.64), (1.63, 1.62),
        (1.67, 1.43), (1.59, 1.15), (1.46, 0.86), (1.3, 0.6), (1.1, 0.42), (0.9, 0.34), (0.3, 0.34), (-0.4, 0.34), (-1.1, 0.34)]
side_pts = catmull([Vector((z, y)) for (z, y) in SIDE], 6, closed=True)
side_zy = [(p.x, p.y) for p in side_pts]
X_IN, X_OUT = 0.705, 0.768


def edge_run(a, b):
    """Yan levha eğrisinde a'ya ve b'ye en yakın noktalar arası (eğri sırasıyla; Vector (z, y))."""
    ka = min(range(len(side_pts)), key=lambda k: (side_pts[k] - Vector(a)).length)
    kb = min(range(len(side_pts)), key=lambda k: (side_pts[k] - Vector(b)).length)
    out, k = [], ka
    while True:
        out.append(side_pts[k])
        if k == kb:
            break
        k = (k + 1) % len(side_pts)
    return out


TOP_EDGE = edge_run((-1.93, 0.62), (1.46, 0.86))
# Lambalar yalnız üst kenarın düz kesiminde (kıvrımların ön ve arka yüzünde normal içe döner)
LAMP_EDGE = [p for p in TOP_EDGE if -1.62 < p.x < 1.42]


def edge_normal(poly, k, down=True):
    """Kırık çizginin k'deki birim normali (2 boyutlu, z-y): down ise aşağı (levhanın içine) bakanı."""
    t = (poly[min(k + 1, len(poly) - 1)] - poly[max(k - 1, 0)]).normalized()
    n = Vector((-t.y, t.x))
    return n if (n.y < 0) == down else -n


# Panelin içindeki kabartma çerçeve (altın), ortada madalyon ve yıldız, iki yanda yapraklı sarmallar
INNER = [(-1.55, 0.5), (-1.62, 0.8), (-1.52, 1.12), (-1.25, 1.07), (-0.9, 0.93), (-0.4, 0.81), (0.1, 0.77), (0.55, 0.81),
         (0.9, 0.91), (1.12, 1.02), (1.24, 0.86), (1.2, 0.6), (1.0, 0.49), (0.4, 0.47), (-0.5, 0.47)]
FIL_Z, FIL_Y = -0.16, 0.64

for sd in (1, -1):
    o = prism_zy([(SLEIGH.z + z, SLEIGH.y + y) for (z, y) in side_zy], SLEIGH.x + sd * X_IN, SLEIGH.x + sd * X_OUT, 'yan')
    bevel(o, 0.016, 3, 30)
    part(o, lambda g, vi, sd=sd: LACQ if (g[0] * sd > (X_IN + X_OUT) / 2) else LACQ_IN, bone='kizak', mat='boya')
    xo = sd * (X_OUT + 0.004)
    # Üst kenar: kalın altın kenar çubuğu; altında boncuk dizisi; üstünde küçük lambalar
    part(sweep([SL(sd * 0.772, p.y, p.x) for p in TOP_EDGE], 0.026, seg=10, name='serit'), GOLD, GOLDS, bone='kizak')
    mids = [k for k in range(len(TOP_EDGE)) if -1.38 < TOP_EDGE[k].x < 1.28]
    bead_line = [TOP_EDGE[k] + edge_normal(TOP_EDGE, k) * 0.056 for k in mids]
    for p in resample(bead_line, 0.062):
        part(ellipsoid(SL(xo + sd * 0.004, p.y, p.x), (0.011, 0.011, 0.011), 8, 6, name='boncuk'), GOLD, GOLDS, bone='kizak')
    for k, p in enumerate(resample(LAMP_EDGE, 0.17)):
        kk = min(range(len(TOP_EDGE)), key=lambda j: (TOP_EDGE[j] - p).length)
        q = p + edge_normal(TOP_EDGE, kk, down=False) * 0.04
        part(ellipsoid(SL(sd * 0.737, q.y, q.x), (0.017, 0.02, 0.017), 8, 6, name='lamba'), BULB if k % 3 else BULB2, GLOWS, bone='kizak')
    # Alt kenar şeridi
    part(sweep([SL(sd * 0.772, 0.37, z) for z in [-1.78 + k * 0.165 for k in range(17)]], 0.017, seg=8, name='alt_serit'), GOLD_D, GOLDS, bone='kizak')
    # Kabartma çerçeve
    fr = catmull([Vector((z, y)) for (z, y) in INNER], 8, closed=True)
    part(sweep([SL(xo, p.y, p.x) for p in fr], 0.012, seg=8, name='cerceve', closed=True, caps=False, lateral=(1, 0, 0)), GOLD, GOLDS, bone='kizak')
    # Madalyon: oval halka ve yıldız
    part(torus(SL(xo, FIL_Y, FIL_Z), (sd, 0, 0), 0.085, 0.011, 36, 7, name='madalyon', sx=1.38), GOLD, GOLDS, bone='kizak')
    part(star(SL(xo + sd * 0.004, FIL_Y, FIL_Z), 0.058, 0.014, (sd, 0, 0)), GOLD, GOLDS, bone='kizak')
    for m in (1, -1):
        # Sap: madalyondan sarmala, üstünde yapraklar
        stem = catmull([Vector((FIL_Z + m * 0.12, FIL_Y)), Vector((FIL_Z + m * 0.25, FIL_Y + 0.075)), Vector((FIL_Z + m * 0.4, FIL_Y + 0.095)),
                        Vector((FIL_Z + m * 0.52, FIL_Y + 0.03))], 6)
        part(sweep([SL(xo, p.y, p.x) for p in stem], lambda t: 0.0105 - 0.002 * t, seg=7, name='sap'), GOLD, GOLDS, bone='kizak')
        # Büyük sarmal (dışa, aşağı, içe kıvrılır) ve uçtaki küçük ters sarmal
        big = spiral2(FIL_Z + m * 0.52, FIL_Y - 0.06, (0, 1), (m, 0), 0.09, 1.45, 0.33, 48)
        part(sweep([SL(xo, y, z) for (z, y) in big], lambda t: 0.0105 - 0.0055 * t, seg=7, name='sarmal'), GOLD, GOLDS, bone='kizak')
        small = spiral2(FIL_Z + m * 0.86, FIL_Y + 0.02, (0, -1), (-m, 0), 0.06, 1.3, 0.38, 36)
        part(sweep([SL(xo, y, z) for (z, y) in small], lambda t: 0.009 - 0.005 * t, seg=7, name='sarmal'), GOLD, GOLDS, bone='kizak')
        link = catmull([Vector((FIL_Z + m * 0.6, FIL_Y - 0.14)), Vector((FIL_Z + m * 0.72, FIL_Y - 0.12)), Vector((FIL_Z + m * 0.82, FIL_Y - 0.03))], 5)
        part(sweep([SL(xo, p.y, p.x) for p in link], 0.0075, seg=6, name='sap'), GOLD, GOLDS, bone='kizak')
        # Alt kıvrımlar (madalyonun altında)
        tw = spiral2(FIL_Z + m * 0.08, FIL_Y - 0.13, (-m, 0), (0, 1), 0.045, 1.2, 0.45, 28)
        part(sweep([SL(xo, y, z) for (z, y) in tw], lambda t: 0.0075 - 0.004 * t, seg=6, name='kivrim'), GOLD, GOLDS, bone='kizak')
        for j, k in enumerate(range(3, len(stem) - 2, 5)):
            t2 = (stem[k + 1] - stem[k - 1]).normalized()
            sgn = 1 if j % 2 == 0 else -1
            dirv = Vector((t2.x * 0.8 - sgn * t2.y * 0.6, t2.y * 0.8 + sgn * t2.x * 0.6)).normalized()
            base = stem[k]
            part(leaf(SL(xo + sd * 0.002, base.y, base.x), (0, dirv.y, dirv.x), (sd, 0, 0), 0.052, 0.013, bend=0.0, thick=0.004),
                 GOLD, GOLDS, bone='kizak')
    # Ön ve arka tepe kıvrımı: çift sarmal (dışta kalın, içte ince)
    for (cz, cy, u, r0) in ((1.56, 1.52, (1, 0), 0.13), (-1.66, 1.5, (-1, 0), 0.14)):
        sp = spiral2(cz, cy, u, (0, 1), r0, 1.6, 0.42, 48)
        # (çift sarmalın dış kolu kalın, iç kolu ince)
        part(sweep([SL(sd * 0.74, y, z) for (z, y) in sp], lambda t: 0.034 - 0.02 * t, seg=10, name='kivrim'), GOLD, GOLDS, bone='kizak')
        sp2 = spiral2(cz, cy, u, (0, 1), r0 * 0.62, 1.3, 0.5, 36)
        part(sweep([SL(sd * 0.776, y, z) for (z, y) in sp2], lambda t: 0.012 - 0.006 * t, seg=7, name='kivrim2'), GOLD_D, GOLDS, bone='kizak')

# Taban (ahşap döşeme), koltuk altlığı, ön ve arka kapak (dışı cila, içi koyu)
part(box(SL(0, 0.375, -0.42), (1.41, 0.04, 2.72), name='taban', bev=0.008), FLOOR, bone='kizak', mat='ahsap')
part(box(SL(0, 0.48, -0.36), (1.4, 0.17, 0.46), name='koltuk_alt', bev=0.01), LACQ_IN, bone='kizak', mat='boya')
MID = (-0.1, 0.9)
for (a, b, nm) in (((1.63, 1.62), (0.95, 0.35), 'on_kapak'), ((-1.8, 0.34), (-1.7, 1.63), 'arka_kapak')):
    run = [(p.x, p.y) for p in edge_run(a, b)]
    o = xstrip([(SLEIGH.z + z, SLEIGH.y + y) for (z, y) in run], SLEIGH.x - 0.715, SLEIGH.x + 0.715, 0.035,
               (SLEIGH.z + MID[0], SLEIGH.y + MID[1]), nm)
    part(o, lambda g, vi: LACQ if vi % 4 < 2 else LACQ_IN, bone='kizak', mat='boya')
# Kapitone kadife minder ve sırtlık (çukurlarda altın düğmeler), sırtlığın tepesinde altın kıvrımlı tutamak
SEAT_C, SEAT_H = SL(0, 0.632, -0.36), (0.69, 0.062, 0.22)
seat_btn = [(u, -0.38) for u in (-0.66, -0.22, 0.22, 0.66)] + [(u, 0.38) for u in (-0.44, 0.0, 0.44)]
part(pillow(SEAT_C, SEAT_H, buttons=seat_btn, puff=0.022, dimple=0.016, sigma=0.13, cuts=20, name='minder'), VELVET, bone='kizak', mat='kadife')
for (u, v) in seat_btn:
    part(ellipsoid(tuple(pillow_point(SEAT_C, SEAT_H, None, 'top', u, v, 0.022, 0.016) + Vector((0, 0.004, 0))), (0.014, 0.008, 0.014), 10, 6, name='dugme'),
         GOLD, GOLDS, bone='kizak')
SB_C, SB_H, SB_R = SL(0, 1.08, -0.86), (0.69, 0.25, 0.05), rot_x(-0.18)
back_btn = [(u, 0.45) for u in (-0.6, -0.2, 0.2, 0.6)] + [(u, -0.05) for u in (-0.8, -0.4, 0.0, 0.4, 0.8)] + [(u, -0.55) for u in (-0.6, -0.2, 0.2, 0.6)]
part(pillow(SB_C, SB_H, rot=SB_R, face='front', buttons=back_btn, puff=0.02, dimple=0.014, sigma=0.12, cuts=20, name='sirtlik'), VELVET, bone='kizak', mat='kadife')
for (u, v) in back_btn:
    q = pillow_point(SB_C, SB_H, SB_R, 'front', u, v, 0.02, 0.014) + SB_R @ Vector((0, 0, 0.004))
    part(ellipsoid(tuple(q), (0.013, 0.013, 0.008), 10, 6, rot=SB_R, name='dugme'), GOLD, GOLDS, bone='kizak')
crest_y, crest_z = 1.08 + 0.25 * math.cos(0.18) + 0.026, -0.86 - 0.25 * math.sin(0.18) - 0.01
part(sweep([SL(x, crest_y + 0.012 * math.cos(x * 2.4), crest_z) for x in [-0.6 + k * 0.05 for k in range(25)]], 0.02, seg=10, name='tutamak'),
     GOLD, GOLDS, bone='kizak')
for m in (1, -1):
    vol = spiral2(0, 0, (m * 0.0 + 0.0, 1), (m, 0), 0.055, 1.4, 0.4, 36)
    part(sweep([SL(m * 0.6 + z * 1.0, crest_y - 0.055 + y, crest_z) for (z, y) in vol], lambda t: 0.019 - 0.011 * t, seg=9, name='tutamak_kivrim'),
         GOLD, GOLDS, bone='kizak')
part(box(SL(0, 0.85, -0.95), (1.41, 0.45, 0.025), name='bolme'), LACQ_IN, bone='kizak', mat='boya')

# Patenler: düz taban, arkada küçük kıvrım, önde yükselip kıvrılan kuğu boynu (pirinç); S biçimli dikmeler
for sd in (1, -1):
    x = sd * 0.62
    run = [Vector((x, 0.2, -2.04)), Vector((x, 0.05, -1.94)), Vector((x, 0.0, -1.7)), Vector((x, 0.0, 0.0)), Vector((x, 0.0, 1.1)),
           Vector((x, 0.05, 1.55)), Vector((x, 0.28, 1.95)), Vector((x, 0.62, 2.12)), Vector((x, 0.95, 2.05)), Vector((x, 1.1, 1.85)),
           Vector((x, 1.06, 1.68)), Vector((x, 0.92, 1.62)), Vector((x, 0.8, 1.7)), Vector((x, 0.8, 1.84)), Vector((x, 0.9, 1.88))]
    curve = catmull(run, 7)
    part(sweep([SL(p.x, p.y, p.z) for p in curve], lambda t: 0.041 if t < 0.62 else 0.041 - 0.023 * (t - 0.62) / 0.38, seg=12, name='paten'),
         BRASS, GOLDS, bone='kizak', mat='pirinc')
    rear = spiral2(-2.02, 0.29, (0, -1), (-1, 0), 0.08, 1.2, 0.5, 30)
    part(sweep([SL(x, y, z) for (z, y) in rear], lambda t: 0.03 - 0.018 * t, seg=10, name='paten_arka'), BRASS, GOLDS, bone='kizak', mat='pirinc')
    for z in (-1.45, -0.45, 0.55):
        dk = catmull([Vector((x, 0.0, z)), Vector((x + sd * 0.01, 0.09, z + 0.09)), Vector((x + sd * 0.035, 0.2, z - 0.05)),
                      Vector((x + sd * 0.06, 0.3, z + 0.03)), Vector((sd * 0.7, 0.37, z))], 5)
        part(sweep([SL(p.x, p.y, p.z) for p in dk], 0.021, seg=8, name='dikme'), BRASS, GOLDS, bone='kizak', mat='pirinc')
        cz = spiral2(z + 0.06, 0.15, (0, 1), (1, 0), 0.035, 1.1, 0.5, 20)
        part(sweep([SL(x + sd * 0.012, y, zz) for (zz, y) in cz], lambda t: 0.009 - 0.005 * t, seg=6, name='dikme_kivrim'), BRASS, GOLDS, bone='kizak', mat='pirinc')

# Ön yıldız, çevresinde çobanpüskülü; fenerler; önde çıngırak dizisi
STAR_C, STAR_N = SL(0, 1.25, 1.665), Vector((0, 0.25, 1)).normalized()
part(star(STAR_C, 0.16, 0.05, STAR_N), GOLD, GOLDS, bone='kizak')
up_s = Vector((0, 1, 0)) - STAR_N * STAR_N.y
up_s.normalize()
side_s = STAR_N.cross(up_s).normalized()
for k, ang in enumerate((200, 228, 256, 284, 312, 340)):
    a = math.radians(ang)
    dirv = up_s * math.sin(a) + side_s * math.cos(a)
    base = Vector(STAR_C) + dirv * 0.1 - STAR_N * 0.012
    part(leaf(tuple(base), tuple(dirv), tuple(STAR_N), 0.14, 0.032, spikes=True, bend=0.18), lerpc(HOLLY, 0x0F3D1E, (k % 2) * 0.35), bone='kizak', mat='yaprak')
for k in range(5):
    a = math.radians(250 + k * 10)
    q = Vector(STAR_C) + (up_s * math.sin(a) + side_s * math.cos(a)) * (0.1 + 0.02 * (k % 2)) + STAR_N * 0.012
    part(ellipsoid(tuple(q), (0.02, 0.02, 0.02), 12, 8, name='meyve'), BERRY, bone='kizak', mat='meyve')


def lantern(c, sd):
    """Pirinç fener: altıgen çerçeve, camlar ve mum alevi (ışıklı), kubbe, topuz, halka, taban topuzu; kızağa kıvrık kolla."""
    cx, cy, cz = c
    R = 0.058
    for k in range(6):
        a = 2 * math.pi * k / 6
        px, pz = cx + math.sin(a) * R, cz + math.cos(a) * R
        part(sweep([(px, cy - 0.095, pz), (px, cy + 0.095, pz)], 0.0055, seg=6, name='fener_dikme'), GOLD_D, GOLDS, bone='kizak')
    part(lathe([(R * 0.97, 0.0), (R * 0.99, 0.09), (R * 0.97, 0.18)], (cx, cy - 0.09, cz), 6, name='fener_cam'), LAMP, GLOWS, bone='kizak')
    part(ellipsoid((cx, cy - 0.01, cz), (0.013, 0.032, 0.013), 10, 8, name='alev'), FLAME, GLOWS, bone='kizak')
    part(lathe([(R * 1.18, 0.0), (R * 1.15, 0.016), (R * 0.95, 0.03), (R * 0.62, 0.06), (R * 0.3, 0.085), (R * 0.22, 0.1)], (cx, cy + 0.09, cz), 12,
               name='fener_ust'), GOLD, GOLDS, bone='kizak')
    part(ellipsoid((cx, cy + 0.205, cz), (0.016, 0.018, 0.016), 10, 8, name='fener_topuz'), GOLD, GOLDS, bone='kizak')
    part(torus((cx, cy + 0.235, cz), (1, 0, 0), 0.02, 0.005, 12, 5, name='fener_halka'), GOLD_D, GOLDS, bone='kizak')
    part(lathe([(R * 0.5, -0.03), (R * 1.15, -0.004), (R * 1.12, 0.012)], (cx, cy - 0.1, cz), 12, name='fener_alt'), GOLD, GOLDS, bone='kizak')
    part(ellipsoid((cx, cy - 0.14, cz), (0.012, 0.016, 0.012), 8, 6, name='fener_alt_topuz'), GOLD, GOLDS, bone='kizak')
    arm_ = catmull([Vector(SL(sd * 0.74, 1.5, 1.36)), Vector(SL(sd * 0.75, 1.7, 1.38)), Vector((cx, cy + 0.27, cz - 0.04)), Vector((cx, cy + 0.235, cz))], 6)
    part(sweep([tuple(p) for p in arm_], 0.011, seg=7, name='fener_kol'), GOLD_D, GOLDS, bone='kizak')


for sd in (1, -1):
    lantern(SL(sd * 0.77, 1.62, 1.55), sd)
for k in range(5):
    x = (k - 2) * 0.16
    for o, c in sleigh_bell(SL(x, 0.97 - abs(k - 2) * 0.03, 1.605), 0.033, (0, 1, 0.25)):
        part(o, c, GOLDS, bone='kizak')
part(strap([SL((k - 2) * 0.16, 1.025 - abs(k - 2) * 0.03, 1.585) for k in range(5)], 0.026, 0.007, 'can_kayis', lateral=(0, 1, 0)), HARN,
     bone='kizak', mat='deri')
# Arka kapakta büyük kırmızı fiyonk


def bow(c, rot, s, col, bone='kizak'):
    """Fiyonk: iki ilmek, iki kuyruk, düğüm (yerel: x yan, y yukarı, z kurdelenin eni)."""
    lat = tuple(rot @ Vector((0, 0, 1)))
    cv = Vector(c)
    for sd in (1, -1):
        loop = [(0.0, 0.0), (sd * 0.03, 0.034), (sd * 0.07, 0.038), (sd * 0.09, 0.013), (sd * 0.072, -0.012), (sd * 0.03, -0.006)]
        pts = catmull([Vector((x, y, 0.0)) for (x, y) in loop], 5, closed=True)
        part(sweep([tuple(cv + rot @ (p * s)) for p in pts], None, seg=6, name='fiyonk', ell=lambda t: (0.017 * s, 0.0026 * s), sq=4.0,
                   closed=True, lateral=lat), col, bone=bone, mat='kurdele')
        tail = catmull([Vector((0.0, 0.0, 0.0)), Vector((sd * 0.022, -0.035, 0.0)), Vector((sd * 0.038, -0.075, 0.004)), Vector((sd * 0.058, -0.105, 0.0))], 4)
        part(sweep([tuple(cv + rot @ (p * s)) for p in tail], None, seg=6, name='fiyonk_kuyruk', ell=lambda t: (0.015 * s, 0.0026 * s), sq=4.0,
                   lateral=lat), col, bone=bone, mat='kurdele')
    part(ellipsoid(c, (0.019 * s, 0.017 * s, 0.02 * s), 12, 8, rot=rot, name='dugum'), col, bone=bone, mat='kurdele')


bow(SL(0, 1.47, -1.975), rot_y(math.pi), 2.2, RIBBON)

# ================================================================ ÇUVAL VE HEDİYELER (yük yeri)
sack_c = SL(0, 0.9, -1.38)
sack = ellipsoid(sack_c, (0.46, 0.48, 0.4), 40, 28, name='cuval')


def sack_shape(g, n):
    q = Vector(g) - Vector(sack_c)
    th = math.atan2(q.x, q.z)
    up = sm((q.y + 0.1) / 0.4)
    return 0.016 * math.sin(th * 9 + q.y * 7) * up + 0.012 * fbm(q * 6.0, 3, 2) + 0.004 * fbm(q * 25.0, 2, 5)
displace(sack, sack_shape)
part(sack, lambda g, vi: lerpc(SACK, SACK_D, 0.5 + 0.5 * fbm(Vector(g) * 5.0, 2, 1)), bone='kizak', mat='cuval')
part(lathe([(0.18, 0.0), (0.22, 0.05), (0.25, 0.1), (0.28, 0.15), (0.29, 0.175), (0.26, 0.19), (0.2, 0.16)], SL(0, 1.27, -1.36), 40, name='cuval_agiz',
           pleat=(14, 0.09)), SACK, bone='kizak', mat='cuval')
for s2 in (0, 1):
    rope = [SL(math.sin(t) * 0.205 + math.cos(6 * t + s2 * math.pi) * 0.006 * math.sin(t), 1.315 + math.sin(6 * t + s2 * math.pi) * 0.007,
               -1.36 + math.cos(t) * 0.205 + math.cos(6 * t + s2 * math.pi) * 0.006 * math.cos(t)) for t in [2 * math.pi * k / 72 for k in range(72)]]
    part(sweep(rope, 0.0085, seg=6, name='ip', closed=True, caps=False, lateral=(0, 1, 0)), ROPE, bone='kizak', mat='ip')
for s2 in (1, -1):
    hang = catmull([Vector(SL(s2 * 0.04, 1.31, -1.155)), Vector(SL(s2 * 0.07, 1.2, -1.07)), Vector(SL(s2 * 0.09, 1.05, -1.04)),
                    Vector(SL(s2 * 0.1, 0.95, -1.05))], 5)
    part(sweep([tuple(p) for p in hang], 0.008, seg=6, name='ip_uc'), ROPE, bone='kizak', mat='ip')
    end = hang[-1]
    part(ellipsoid(tuple(end), (0.018, 0.022, 0.018), 10, 8, name='ip_dugum'), ROPE, bone='kizak', mat='ip')
    tas = ellipsoid(tuple(end - Vector((0, 0.05, 0))), (0.016, 0.04, 0.016), 10, 8, name='puskul')
    fluff(tas, 0.004, 90.0, 3)
    part(tas, ROPE, bone='kizak', mat='ip')

gifts = [((0.0, 1.45, -1.36), (0.13, 0.13, 0.13), 0.3, 0.2), ((0.14, 1.41, -1.25), (0.09, 0.15, 0.09), -0.35, 0.35),
         ((-0.15, 1.4, -1.45), (0.11, 0.1, 0.1), 0.5, -0.3), ((0.5, 0.56, -1.62), (0.16, 0.14, 0.14), 0.2, 0.0),
         ((-0.48, 0.58, -1.6), (0.17, 0.16, 0.13), -0.25, 0.0), ((-0.5, 0.52, -1.08), (0.12, 0.1, 0.16), 0.4, 0.0),
         ((0.48, 0.5, -1.05), (0.1, 0.09, 0.1), 0.1, 0.0), ((0.36, 0.71, -1.6), (0.09, 0.08, 0.09), -0.5, 0.15),
         ((-0.3, 0.74, -1.66), (0.08, 0.1, 0.08), 0.7, -0.1)]
for gi, (c, s, yaw, tilt) in enumerate(gifts):
    paper, patt, rib, pm = PAPERS[gi % len(PAPERS)]
    rot = rot_y(yaw) @ rot_x(tilt)
    cc = SL(*c)
    part(box(cc, (s[0] * 2, s[1] * 2, s[2] * 2), rot=rot, name='hediye', bev=0.008, seg=2), paper, bone='kizak', mat=pm, col2=patt)
    part(box(cc, (s[0] * 2 + 0.008, s[1] * 2 + 0.008, 0.045), rot=rot, name='kurdele', bev=0.002), rib, bone='kizak', mat='kurdele')
    part(box(cc, (0.045, s[1] * 2 + 0.008, s[2] * 2 + 0.008), rot=rot, name='kurdele', bev=0.002), rib, bone='kizak', mat='kurdele')
    top = Vector(cc) + rot @ Vector((0, s[1] + 0.006, 0))
    bow(tuple(top), rot, 0.9 + s[0] * 3.0, rib)

# ================================================================ NOEL BABA
# Bu bölümde parçalar ölçeksiz tasarım boyunda kurulur (SP ölçeksiz), part() onları SANTA_S ile büyütür. Kemikler zaten büyük.
CUR_GRP = 2
SP_SCALED = SP
SP = lambda x, y, z: SL(x, y, z)
SANTA_MODE = True


def sloc(g):
    """Tasarım noktası (ölçeksiz) → Noel Baba'nın yerel ekseni (kızak başlangıcına göre)."""
    return (g[0] - SLEIGH.x, g[1] - SLEIGH.y, g[2] - SLEIGH.z)


# Gövde: kalçadan boyna dikey kesitli süpürme (göbek önde yuvarlak); ceket eteğinde dikey kıvrımlar
TORSO = [(0.66, -0.46, 0.2, 0.19), (0.72, -0.45, 0.235, 0.23), (0.82, -0.43, 0.27, 0.27), (0.93, -0.42, 0.275, 0.28),
         (1.04, -0.45, 0.26, 0.25), (1.14, -0.48, 0.24, 0.2), (1.22, -0.5, 0.21, 0.16), (1.29, -0.49, 0.13, 0.11),
         (1.33, -0.48, 0.07, 0.07), (1.37, -0.47, 0.06, 0.06)]
tc = [Vector((0, y, z)) for (y, z, _a, _b) in TORSO]
tell = stations_ell([Vector((0, y, z)) for (y, z, _a, _b) in TORSO], [(z, y, a, b) for (y, z, a, b) in TORSO])
torso = sweep([SP(p.x, p.y, p.z) for p in catmull(tc, 6)], None, seg=28, name='noel_govde', lateral=(1, 0, 0), ell=tell)


def coat_shape(g, n):
    x, y, z = sloc(g)
    th = math.atan2(x, z + 0.44)
    k = 0.0
    if y < 0.885:
        k += 0.006 * math.sin(th * 7.0) * sm((0.885 - y) / 0.06)
    k += 0.004 * math.sin(y * 70.0 + th * 2.0) * sm((y - 0.97) / 0.05) * sm((1.2 - y) / 0.05) * abs(math.sin(th))
    return k + 0.0015 * fbm(Vector(g) * 30.0, 2, 4)
displace(torso, coat_shape)
# Gövdenin ön yüzü (tasarım ekseni): ortadaki köşelerden ölçülür (kesit yumuşak geçişli; doğrusal tahmin şeridi gövdeye gömüyordu)
TV = [sloc(G(v.co)) for v in torso.data.vertices]


def torso_front(y):
    zs = [z for (x, yy, z) in TV if abs(x) < 0.05 and abs(yy - y) < 0.03]
    return max(zs) if zs else -0.2


part(torso, SUIT, near=['n_kalca', 'n_gogus', 'n_bas'], mat='yun')
# Önde kürk şeridi (kemerin altında ve üstünde): gövdenin ön yüzü boyunca, kabarık
for (y0, y1) in ((0.69, 0.875), (0.955, 1.2)):
    strip = []
    for k in range(13):
        y = y0 + (y1 - y0) * k / 12
        strip.append(SP(0, y, torso_front(y) + 0.006))
    o = sweep(strip, None, seg=12, name='kurk_serit', lateral=(1, 0, 0), ell=lambda t: (0.056, 0.02))
    fluff(o, 0.009, 55.0, 2)
    part(o, FUR, near=['n_kalca', 'n_gogus'], mat='bkurk')
# Kemer (parlak deri) ve altın toka
belt = [SP(math.sin(t) * 0.288, 0.915, -0.421 + math.cos(t) * 0.292) for t in [2 * math.pi * k / 48 for k in range(48)]]
part(strap(belt, 0.062, 0.014, 'kemer', lateral=(0, 1, 0), closed=True), BELT, near=['n_kalca'], mat='deri_parlak')
bz = -0.421 + 0.3
for (cx, cy, sx, sy) in ((0, 0.915 + 0.032, 0.1, 0.013), (0, 0.915 - 0.032, 0.1, 0.013), (0.044, 0.915, 0.013, 0.077), (-0.044, 0.915, 0.013, 0.077)):
    part(box(SP(cx, cy, bz), (sx, sy, 0.012), name='toka', bev=0.003), GOLD, GOLDS, bone='n_kalca')
part(box(SP(-0.012, 0.915, bz + 0.004), (0.06, 0.009, 0.008), name='toka_dil', bev=0.002), GOLD_D, GOLDS, bone='n_kalca')
# Ceket eteği: kalçada açılan halka, altı kabarık kürk
part(lathe([(0.25, 0.0), (0.255, 0.04), (0.245, 0.1), (0.23, 0.14)], SP(0, 0.66, -0.43), 32, name='etek'), SUIT, near=['n_kalca'], mat='yun')
hem = torus(SP(0, 0.665, -0.43), (0, 1, 0), 0.258, 0.032, 48, 10, name='etek_kurk')
fluff(hem, 0.009, 50.0, 1)
part(hem, FUR, near=['n_kalca'], mat='bkurk')
neck = torus(SP(0, 1.285, -0.485), (0, 1, 0.15), 0.115, 0.036, 40, 10, name='yaka_kurk')
fluff(neck, 0.008, 55.0, 7)
part(neck, FUR, near=['n_gogus', 'n_bas'], mat='bkurk')
# Kollar: omuzdan bileğe (dirsekte büzgü), kabarık kürk manşet, parmaklı eldiven
for s, sd in (('L', 1), ('R', -1)):
    arm_pts = catmull([Vector((sd * 0.19, 1.23, -0.5)), Vector((sd * 0.27, 1.12, -0.46)), Vector((sd * 0.3, 0.99, -0.4)),
                       Vector((sd * 0.27, 0.98, -0.26)), Vector((sd * 0.2, 1.0, -0.13))], 6)
    ao = sweep([SP(p.x, p.y, p.z) for p in arm_pts], lambda t: 0.082 - 0.03 * t, seg=16, name=f'kol{s}')
    elbow = Vector((sd * 0.3, 0.99, -0.4))
    displace(ao, lambda g, n, e=elbow: 0.007 * math.sin((Vector(sloc(g)) - e).length * 80.0) * math.exp(-((Vector(sloc(g)) - e).length / 0.09) ** 2)
             + 0.002 * fbm(Vector(g) * 30.0, 2, 6))
    part(ao, SUIT, near=['n_gogus', f'n_kol{s}', f'n_onkol{s}'], mat='yun')
    cuff = torus(SP(sd * 0.2, 1.0, -0.13), (sd * -0.55, 0.05, 1), 0.062, 0.024, 32, 10, name='manset')
    fluff(cuff, 0.007, 60.0, 8 + sd)
    part(cuff, FUR, near=[f'n_onkol{s}', f'n_el{s}'], mat='bkurk')
    hx = sd * 0.185
    part(ellipsoid(SP(hx, 1.0, -0.06), (0.044, 0.034, 0.052), 16, 12, name='avuc'), GLOVE, bone=f'n_el{s}', mat='yun')
    for f in range(4):
        fx = hx + sd * (0.027 - 0.018 * f)
        fp = catmull([Vector((fx, 1.004, -0.03)), Vector((fx, 1.0, 0.0)), Vector((fx, 0.987, 0.024)), Vector((fx, 0.968, 0.03))], 4)
        part(sweep([SP(p.x, p.y, p.z) for p in fp], 0.0115 - 0.0008 * abs(f - 1.5), seg=8, name='parmak'), GLOVE, bone=f'n_el{s}', mat='yun')
    th_ = catmull([Vector((hx - sd * 0.035, 1.008, -0.07)), Vector((hx - sd * 0.042, 1.016, -0.035)), Vector((hx - sd * 0.032, 1.012, -0.008))], 4)
    part(sweep([SP(p.x, p.y, p.z) for p in th_], 0.0125, seg=8, name='basparmak'), GLOVE, bone=f'n_el{s}', mat='yun')
    # Bacaklar: pantolon, üstünde çizme koncu, kabarık çizme kürkü, parlak çizme, taban ve topuk
    leg = catmull([Vector((sd * 0.11, 0.71, -0.45)), Vector((sd * 0.115, 0.73, -0.22)), Vector((sd * 0.12, 0.74, -0.04)),
                   Vector((sd * 0.125, 0.62, 0.03)), Vector((sd * 0.13, 0.47, 0.08))], 6)
    lo = sweep([SP(p.x, p.y, p.z) for p in leg], lambda t: 0.115 - 0.045 * t, seg=16, name=f'bacak{s}')
    displace(lo, lambda g, n: 0.002 * fbm(Vector(g) * 30.0, 2, 9))
    part(lo, SUIT, near=['n_kalca', f'n_uyluk{s}', f'n_baldir{s}'], mat='yun')
    shaft = catmull([Vector((sd * 0.125, 0.61, 0.035)), Vector((sd * 0.128, 0.54, 0.06)), Vector((sd * 0.13, 0.47, 0.08))], 4)
    part(sweep([SP(p.x, p.y, p.z) for p in shaft], 0.077, seg=16, name='konc'), BOOT, near=[f'n_baldir{s}', f'n_ayak{s}'], mat='deri_parlak')
    bc = torus(SP(sd * 0.125, 0.61, 0.036), (0, 1, 0.25), 0.082, 0.026, 32, 10, name='cizme_kurk')
    fluff(bc, 0.007, 60.0, 11 + sd)
    part(bc, FUR, near=[f'n_baldir{s}'], mat='bkurk')
    part(ellipsoid(SP(sd * 0.13, 0.458, 0.175), (0.066, 0.056, 0.135), 18, 12, name='cizme'), BOOT, bone=f'n_ayak{s}', mat='deri_parlak')
    part(box(SP(sd * 0.13, 0.404, 0.19), (0.13, 0.014, 0.27), name='taban', bev=0.005), 0x120E0C, bone=f'n_ayak{s}', mat='deri')
    part(box(SP(sd * 0.13, 0.415, 0.07), (0.11, 0.032, 0.07), name='topuk', bev=0.005), 0x120E0C, bone=f'n_ayak{s}', mat='deri')

# Baş: yüz (kaş kemeri, göz çukuru, elmacık), burun, yanaklar, gözler, gözlük, kaşlar, bıyık, bukleli sakal ve saç, şapka
HC = (0, 1.44, -0.47)
face = ellipsoid(SP(*HC), (0.1, 0.11, 0.1), 28, 20, name='yuz')


def face_shape(g, n):
    x, y, z = sloc(g)
    ax = abs(x)
    k = 0.006 * gauss(ax - 0.035, y - 1.492, z + 0.38, 0.03, 0.012, 0.02)
    k -= 0.006 * gauss(ax - 0.036, y - 1.468, z + 0.375, 0.016, 0.012, 0.015)
    k += 0.006 * gauss(ax - 0.06, y - 1.43, z + 0.39, 0.022, 0.02, 0.025)
    k += 0.004 * gauss(x, y - 1.46, z + 0.37, 0.01, 0.025, 0.02)
    return k
displace(face, face_shape)
part(face, SKIN, bone='n_bas', mat='ten')
part(ellipsoid(SP(0, 1.437, -0.366), (0.027, 0.025, 0.027), 14, 10, name='noel_burun'), NOSE, bone='n_bas', mat='ten')
for sd in (1, -1):
    part(ellipsoid(SP(sd * 0.018, 1.428, -0.37), (0.012, 0.011, 0.012), 10, 8, name='burun_kanat'), NOSE, bone='n_bas', mat='ten')
    part(ellipsoid(SP(sd * 0.056, 1.425, -0.385), (0.034, 0.028, 0.02), 14, 10, name='yanak'), CHEEK, bone='n_bas', mat='ten')
    part(ellipsoid(SP(sd * 0.036, 1.468, -0.373), (0.011, 0.012, 0.008), 10, 8, name='noel_goz'), EYE, bone='n_bas', mat='goz')
    part(ellipsoid(SP(sd * 0.036, 1.476, -0.372), (0.013, 0.006, 0.008), 10, 6, name='goz_kapak'), SKIN, bone='n_bas', mat='ten')
    # Gözlük: altın tel çerçeve, sap kulağa
    part(torus(SP(sd * 0.037, 1.468, -0.352), (0, 0, 1), 0.022, 0.0028, 28, 6, name='gozluk'), GOLD, GOLDS, bone='n_bas')
    part(sweep([SP(sd * 0.059, 1.47, -0.355), SP(sd * 0.085, 1.468, -0.4), SP(sd * 0.1, 1.462, -0.46)], 0.0025, seg=5, name='gozluk_sap'),
         GOLD, GOLDS, bone='n_bas')
    # Kaş: gür, dışa ve yukarı taranmış kıllar
    for j in range(6):
        t = j / 5
        root = Vector((sd * (0.014 + 0.056 * t), 1.488 + 0.008 * math.sin(t * math.pi), -0.378 - 0.012 * t))
        tip = root + Vector((sd * 0.02, 0.012 + 0.006 * math.sin(j * 2.1), -0.004))
        part(sweep([SP(*root), SP(*(root.lerp(tip, 0.5) + Vector((0, 0.004, 0.003)))), SP(*tip)], lambda u: 0.0062 * (1 - 0.7 * u), seg=6, name='kas'),
             BEARD, bone='n_bas', mat='sac')
    # Bıyık: kabarık kütle, üstünde burnun altından iki yana taranmış, uçta yukarı kıvrılan tutamlar
    mo = ellipsoid(SP(sd * 0.042, 1.404, -0.372), (0.05, 0.02, 0.025), 16, 10, rot=rot_z(sd * 0.35), name='biyik')
    fluff(mo, 0.004, 70.0, 12 + sd)
    part(mo, BEARD, bone='n_bas', mat='sac')
    rm_ = random.Random(40 + sd)
    for j in range(6):
        dy, dz = -0.0035 * j + rm_.uniform(-0.002, 0.002), -0.003 * j
        path = catmull([Vector((sd * (0.004 + 0.006 * j), 1.413 + dy, -0.357 + dz)), Vector((sd * 0.035, 1.407 + dy, -0.36 + dz)),
                        Vector((sd * 0.068, 1.396 + dy, -0.371 + dz)), Vector((sd * (0.094 + 0.004 * j), 1.392 + dy * 0.6, -0.386 + dz))], 3)
        o = lock([Vector(SP(*p)) for p in path], 0.009 + 0.002 * rm_.random(), 1.0 + 0.3 * rm_.random(), 0.0125 - 0.001 * j, (0, 1, 0),
                 seg=8, name='biyik_tutam', flat=0.5, lateral=(0, 1, 0))
        part(o, lerpc(BEARD, BEARD_D, 0.08 * j + rm_.uniform(0, 0.15)), bone='n_bas', mat='sac')
# Sakal: kabarık kütle (dikey tutam oyukları), yüzeyine yatıp uçta dışa kıvrılan sık bukleler; alttakiler serbest sarkar
BC, BR = (0, 1.3, -0.4), (0.15, 0.16, 0.085)
TC, TR = (0, 1.22, -0.37), (0.09, 0.1, 0.06)


def beard_groove(cx, cz, k):
    def f(g, n):
        x, y, z = sloc(g)
        th = math.atan2(x, z - cz)
        return k * (0.55 + 0.6 * fbm(Vector(g) * 22.0, 2, 6)) + 0.006 * math.sin(th * 11.0 + 3.0 * fbm(Vector(g) * 9.0, 2, 2)) * sm((1.42 - y) / 0.05)
    return f


beard = ellipsoid(SP(*BC), BR, 28, 20, name='sakal')
displace(beard, beard_groove(BC[0], BC[2], 0.012))
part(beard, lambda g, vi: lerpc(BEARD, BEARD_D, 0.5 + 0.5 * fbm(Vector(g) * 40.0, 2, 3)), near=['n_bas', 'n_gogus'], mat='sac')
tip = ellipsoid(SP(*TC), TR, 20, 14, name='sakal_uc')
displace(tip, beard_groove(TC[0], TC[2], 0.01))
part(tip, BEARD, near=['n_bas', 'n_gogus'], mat='sac')


def beard_z(x, y):
    """Sakal kütlesinin ön yüzü (tasarım ekseni; iki elipsin büyüğü, kabarıklık payıyla); dışındaysa None."""
    best = None
    for (c, r) in ((BC, BR), (TC, TR)):
        a = 1 - ((x - c[0]) / r[0]) ** 2 - ((y - c[1]) / r[1]) ** 2
        if a > 0:
            z = c[2] + r[2] * math.sqrt(a) + 0.012
            best = z if best is None else max(best, z)
    return best


rb = random.Random(77)
NB_ = 0
# İki katlı tutam düzeni: geniş ana tutamlar kiremit gibi üst üste biner (kütleyi örter), her birinin üstünde iki ince tel
# öbeği; alt sıralar ortaya toplanıp sivri uçla biter, uçları dışa ya da içe kıvrılır. (kök y, sayı, yarı genişlik, boy, toplanma)
ROWS = [(1.418, 4, 0.118, 0.12, 0.0), (1.37, 7, 0.135, 0.15, 0.05), (1.305, 7, 0.14, 0.16, 0.12),
        (1.235, 5, 0.1, 0.16, 0.22), (1.17, 3, 0.055, 0.12, 0.3)]
CLUMP = lambda t: max(0.05, 1 - t ** 2.0) ** 0.7 * (0.3 + 0.7 * sm(t / 0.2))
STRAND = lambda t: max(0.06, 1 - t ** 1.6) ** 0.8 * (0.25 + 0.75 * sm(t / 0.16))


def beard_path(x0, y0, L, sway, ph, drift, conv, lift):
    """Tutamın yolu: kök kütlenin içinden çıkar (kesik ucu görünmesin), yüzeyi izler, kütlenin altında serbest sarkar."""
    pts, zl = [], beard_z(x0, y0)
    for k in range(13):
        t = k / 12 * 1.04 - 0.04
        x = x0 * (1 + 0.16 * t - conv * t * t) + drift * t + sway * math.sin(ph + 1.7 * math.pi * t)
        y = y0 - L * t
        z = beard_z(x, y)
        zl = z if z is not None else zl - 0.006
        rise = sm((t + 0.04) / 0.22)
        pts.append(Vector(SP(x, y, zl + lift * rise - 0.014 * (1 - rise) + 0.004 * math.sin(math.pi * max(t, 0.0)))))
    return pts


for ri, (y0, cnt, span, Lb, conv) in enumerate(ROWS):
    step = 2 * span / cnt
    for c in range(cnt):
        x0 = -span + step * (c + 0.5)
        if ri == 0:                                                     # üst sıra yalnız yanaklarda (orta bıyığın altı)
            x0 = (1 if c >= 2 else -1) * (0.058 + 0.036 * (c % 2 if c >= 2 else 1 - c))
        x0 += rb.uniform(-0.12, 0.12) * step
        y0j = y0 + rb.uniform(-0.008, 0.008)
        while beard_z(x0, y0j) is None and abs(x0) > 0.02:
            x0 *= 0.92                                                  # kök kütlenin içinde kalsın
        if beard_z(x0, y0j) is None:
            continue
        L = Lb * rb.uniform(0.85, 1.15)
        sway, ph, drift = rb.uniform(-0.012, 0.012), rb.uniform(0, 6.28), rb.uniform(-0.012, 0.012)
        w = step * rb.uniform(0.6, 0.7) if ri else 0.026
        curly = ri >= 3 or (ri == 2 and rb.random() < 0.5)
        R, turns = rb.uniform(0.012, 0.018), rb.uniform(0.75, 1.1)
        out = (x0 * 2.0 + rb.uniform(-0.05, 0.05), 0.0, 1.0) if c % 2 or ri < 4 else (-x0 * 2.0, 0.0, 1.0)
        tone = rb.uniform(0.0, 0.35)
        pts = beard_path(x0, y0j, L, sway, ph, drift, conv, 0.004)
        o = lock(pts, R, turns if curly else 0.0, w, out, seg=10, name='sakal_tutam', flat=0.3, lateral=(1, 0, 0), taper=CLUMP)
        part(o, lerpc(BEARD, BEARD_D, tone + 0.25), near=['n_bas', 'n_gogus'], mat='sac')
        NB_ += 1
        for sd2 in (-1, 1):                                             # üstteki ince tel öbekleri
            xs = x0 + sd2 * w * rb.uniform(0.3, 0.45)
            pts = beard_path(xs, y0j - rb.uniform(0.0, 0.01), L * rb.uniform(0.88, 1.04), sway * rb.uniform(0.6, 1.3) + rb.uniform(-0.004, 0.004),
                             ph + rb.uniform(-0.6, 0.6), drift + rb.uniform(-0.006, 0.006), conv, 0.004 + w * 0.3 * 0.7)
            o = lock(pts, R * rb.uniform(0.7, 0.95), turns * rb.uniform(0.85, 1.15) if curly else 0.0, w * rb.uniform(0.4, 0.5), out,
                     seg=8, name='sakal_tel', flat=0.42, lateral=(1, 0, 0), taper=STRAND)
            part(o, lerpc(BEARD, BEARD_D, max(0.0, tone - rb.uniform(0.05, 0.3))), near=['n_bas', 'n_gogus'], mat='sac')
            NB_ += 1
log('sakal tutamı', NB_)
# Saç: başın arkasında kütle ve sarkan bukleler
hair = ellipsoid(SP(0, 1.43, -0.53), (0.115, 0.1, 0.08), 20, 14, name='sac')
fluff(hair, 0.01, 30.0, 8)
part(hair, BEARD, bone='n_bas', mat='sac')
for j in range(13):
    a = math.radians(-100 + 200 * j / 12)
    root = Vector((math.sin(a) * 0.105, 1.43 + rb.uniform(-0.01, 0.01), -0.5 + math.cos(a) * -0.07))
    o = curl(SP(*root), (math.sin(a) * 0.3, -1.0, -0.25), (0, 0, -1), rb.uniform(0.05, 0.08), 0.012, 1.0, 0.012, seg=6, name='sac_bukle')
    part(o, lerpc(BEARD, BEARD_D, rb.uniform(0.1, 0.5)), bone='n_bas', mat='sac')
# Şapka: kadife külah arkaya ve sola sarkar; kabarık kürk bant ve ponpon
part(lathe([(0.105, 0.0), (0.103, 0.03), (0.098, 0.06), (0.09, 0.1), (0.08, 0.14), (0.066, 0.18), (0.05, 0.22), (0.034, 0.26),
            (0.018, 0.29), (0.007, 0.31)], SP(0, 1.53, -0.475), 32, name='sapka', bend=lambda h: (0.9 * h * h, -1.6 * h * h)), SUIT, bone='n_bas', mat='yun')
band = torus(SP(0, 1.528, -0.475), (0, 1, 0.12), 0.108, 0.031, 56, 12, name='sapka_kurk')
fluff(band, 0.009, 50.0, 9)
part(band, FUR, bone='n_bas', mat='bkurk')
pom = ellipsoid(SP(0.087, 1.825, -0.625), (0.046, 0.046, 0.046), 24, 16, name='ponpon')
fluff(pom, 0.012, 60.0, 10)
part(pom, FUR, bone='n_bas', mat='bkurk')

# ================================================================ DİZGİNLER VE KOŞUM KAYIŞLARI
SP = SP_SCALED
SANTA_MODE = False
CUR_GRP = 0
# Dizgin: iki elden öndeki panonun üstünden en yakın çiftin gemine (sarkık, yassı deri)
for s, sd in (('L', 1), ('R', -1)):
    hand = Vector(SP(sd * 0.17, 1.0, -0.01))
    tgt_deer = DEERS[0] if sd == 1 else DEERS[1]
    bit = Vector(deer_pt(tgt_deer, (sd * 0.062, 1.536, 1.1)))
    mid1 = Vector(SL(sd * 0.3, 1.32, 1.5))
    pts = []
    for k in range(17):
        t = k / 16
        p = hand.lerp(mid1, t * 2) if t < 0.5 else mid1.lerp(bit, (t - 0.5) * 2)
        p.y -= 0.12 * math.sin(math.pi * t) * (1.6 if t > 0.5 else 0.6)
        pts.append(p)
    o = strap(catmull(pts, 3), 0.024, 0.006, 'dizgin', lateral=(1, 0, 0))
    paint(o, HARN_D)
    paint(o, HARN_D, 'Col2')
    o['mat'], o['grp'] = 'deri', 0
    # Sol dizgin kucakta kalır (sol el sallarken dizgini havaya kaldırmasın), sağı sağ elde
    bind_line(o, 'n_kalca' if s == 'L' else f'n_el{s}', f'g{tgt_deer[0]}_bas', hand, bit)
    MAIN.append(o)


def strap_part(pts, w, t, col, a_bone, b_bone, a, b, lateral=(0, 1, 0)):
    o = strap(pts, w, t, 'kayis', lateral=lateral)
    paint(o, col)
    paint(o, col, 'Col2')
    o['mat'], o['grp'] = 'deri', 0
    bind_line(o, a_bone, b_bone, a, b)
    MAIN.append(o)


# Ortadaki ana kayış (kızaktan öndeki çifte) ve her geyiğin kolanından ana kayışa yan kayışlar, iz kayışları
spine_pts = [Vector(SL(0, 0.5, 1.7))] + [Vector((0.0, PAIR_Y[k] + 0.98, PAIR_Z[k] + 0.2)) for k in range(4)]
for k in range(len(spine_pts) - 1):
    a, b = spine_pts[k], spine_pts[k + 1]
    pts = []
    for j in range(13):
        t = j / 12
        p = a.lerp(b, t)
        p.y -= 0.12 * math.sin(math.pi * t)
        pts.append(tuple(p))
    strap_part(pts, 0.034, 0.009, HARN_D, 'kizak' if k == 0 else f'g{(k - 1) * 2}_govde', f'g{k * 2}_govde', a, b)
for d in DEERS:
    i = d[0]
    sd = 1 if d[1] > 0 else -1
    a = Vector(deer_pt(d, (-sd * 0.26, 0.99, 0.22)))
    b = Vector((0.0, d[2] + 0.98 * d[4] - 0.03, d[3] + 0.0))
    strap_part([tuple(a.lerp(b, t) - Vector((0, 0.04 * math.sin(math.pi * t), 0))) for t in [j / 8 for j in range(9)]], 0.03, 0.008, HARN_D,
               f'g{i}_govde', f'g{i}_govde', a, b)
    k = PAIR_Z.index(min(PAIR_Z, key=lambda z: abs(z - (d[3]))))
    a2 = Vector(deer_pt(d, (sd * 0.276, 0.99, 0.22)))
    if k == 0:
        b2 = Vector(SL(sd * 0.7, 0.75, 1.45))
        bb = 'kizak'
    else:
        back = DEERS[(k - 1) * 2 + (0 if sd == 1 else 1)]
        b2 = Vector(deer_pt(back, (sd * 0.17, 1.25, 0.62)))
        bb = f'g{back[0]}_boyun'
    strap_part([tuple(a2.lerp(b2, t) - Vector((0, 0.07 * math.sin(math.pi * t), 0))) for t in [j / 14 for j in range(15)]], 0.03, 0.008, HARN,
               f'g{i}_govde', bb, a2, b2)
log('parca', len(MAIN), 'isik', len(GLOWS))


# ================================================================ yüzey türleri (Cycles düğümleri; yalnız pişirmede, oyunda düğüm yok)
class NB:
    """Düğüm kurucu: girişler değer ya da çıkış soketi alır."""

    def __init__(self, nt):
        self.nt, self.N, self.L = nt, nt.nodes, nt.links

    def node(self, kind, **kw):
        n = self.N.new(kind)
        for k, v in kw.items():
            setattr(n, k, v)
        return n

    def put(self, s, v):
        if isinstance(v, bpy.types.NodeSocket):
            self.L.new(v, s)
        elif s.type == 'RGBA' and not isinstance(v, (int, float)) and len(v) == 3:
            s.default_value = (v[0], v[1], v[2], 1.0)
        else:
            s.default_value = v
        return s

    def math(self, op, a, b=0.0, c=0.0, clamp=False):
        n = self.node('ShaderNodeMath', operation=op, use_clamp=clamp)
        for s, v in zip(n.inputs, (a, b, c)):
            self.put(s, v)
        return n.outputs[0]

    def mul(self, a, b):
        return self.math('MULTIPLY', a, b)

    def mad(self, a, b, c):
        return self.math('MULTIPLY_ADD', a, b, c)

    def vop(self, op, a, b=(0.0, 0.0, 0.0)):
        n = self.node('ShaderNodeVectorMath', operation=op)
        self.put(n.inputs[0], a)
        self.put(n.inputs[1], b)
        return n.outputs['Vector']

    def vk(self, v, k):
        n = self.node('ShaderNodeVectorMath', operation='SCALE')
        self.put(n.inputs[0], v)
        self.put(n.inputs['Scale'], k)
        return n.outputs['Vector']

    def vlerp(self, a, b, t):
        return self.vop('ADD', a, self.vk(self.vop('SUBTRACT', b, a), t))

    def sepx(self, v):
        n = self.node('ShaderNodeSeparateXYZ')
        self.put(n.inputs[0], v)
        return n.outputs

    def vpow(self, v, e):
        s = self.sepx(v)
        n = self.node('ShaderNodeCombineXYZ')
        for i in range(3):
            self.put(n.inputs[i], self.math('POWER', s[i], e))
        return n.outputs[0]

    def noise(self, co, scale, detail=2.0, rough=0.5, dist=0.0):
        n = self.node('ShaderNodeTexNoise')
        for k, v in (('Vector', co), ('Scale', scale), ('Detail', detail), ('Roughness', rough), ('Distortion', dist)):
            self.put(n.inputs[k], v)
        return n.outputs['Fac']

    def vor(self, co, scale, rnd=1.0):
        n = self.node('ShaderNodeTexVoronoi', feature='F1', distance='EUCLIDEAN')
        for k, v in (('Vector', co), ('Scale', scale), ('Randomness', rnd)):
            self.put(n.inputs[k], v)
        return n.outputs['Distance']

    def wave(self, co, scale, direction='X', profile='SIN', dist=0.0, detail=0.0):
        n = self.node('ShaderNodeTexWave', wave_type='BANDS', bands_direction=direction, wave_profile=profile)
        for k, v in (('Vector', co), ('Scale', scale), ('Distortion', dist), ('Detail', detail)):
            self.put(n.inputs[k], v)
        return n.outputs['Fac']

    def white(self, w):
        n = self.node('ShaderNodeTexWhiteNoise', noise_dimensions='1D')
        self.put(n.inputs['W'], w)
        return n.outputs['Value']

    def mapping(self, co, scale):
        n = self.node('ShaderNodeMapping', vector_type='POINT')
        self.put(n.inputs['Vector'], co)
        self.put(n.inputs['Scale'], scale)
        return n.outputs['Vector']

    def ramp(self, v, a, b, lo=0.0, hi=1.0):
        n = self.node('ShaderNodeMapRange', data_type='FLOAT', interpolation_type='SMOOTHSTEP', clamp=True)
        for k, x in (('Value', v), ('From Min', a), ('From Max', b), ('To Min', lo), ('To Max', hi)):
            self.put(n.inputs[k], x)
        return n.outputs['Result']


def tone(b, c, t, lo, span):
    """c × (lo + span·t)."""
    return b.vk(c, b.mad(t, span, lo))


# Desenler: (taban rengi, pürüzlülük, metal, kabartma yüksekliği (m) ya da None, kabartma gücü). co: nesne ekseni (Blender, metre).
# Blender ekseninde Y oyunun −z'si (boy), Z oyunun y'si (dik): kıl ve damar yönü eşlemeyle (mapping) uzatılarak verilir.
def p_boya(b, c, c2, co):
    t = b.noise(co, 3.0, 3.0)
    peel = b.noise(co, 90.0, 2.0)
    return tone(b, c, t, 0.9, 0.14), b.mad(t, 0.12, 0.1), 0.0, b.mul(peel, 0.0004), 1.0


def p_ahsap(b, c, c2, co):
    x = b.sepx(co)[0]
    f = b.math('FRACT', b.mul(x, 8.333))
    e = b.math('MINIMUM', f, b.math('SUBTRACT', 1.0, f))
    seam = b.ramp(e, 0.0, 0.035, 1.0, 0.0)                              # tahta araları
    plank = b.white(b.math('FLOOR', b.mul(x, 8.333)))                    # tahta başına ton
    grain = b.wave(b.mapping(co, (1.0, 0.15, 1.0)), 63.0, 'X', 'SIN', 9.0, 3.0)   # boyuna damar
    knot = b.noise(co, 2.5, 2.0)
    t = b.mad(grain, 0.3, b.mad(plank, 0.22, b.mul(knot, 0.1)))
    base = b.vk(tone(b, c, t, 0.72, 0.9), b.mad(seam, -0.6, 1.0))
    return base, b.mad(grain, 0.12, 0.5), 0.0, b.mad(grain, 0.0005, b.mul(seam, -0.0018)), 1.0


def p_kadife(b, c, c2, co):
    crush = b.noise(co, 18.0, 4.0, 0.55)
    pile = b.noise(co, 300.0, 2.0)
    return tone(b, c, crush, 0.78, 0.38), 0.9, 0.0, b.mad(crush, 0.0004, b.mul(pile, 0.0001)), 1.0


def p_metal(r0, dent_scale):
    """Altın ve pirinç: renk kökü (metal yansıması açık ve sıcak), hafif dövme izi, pürüzlülük dalgası."""
    def f(b, c, c2, co):
        n = b.noise(co, 20.0, 3.0)
        base = b.vk(b.vpow(c, 0.5), b.mad(n, 0.12, 0.93))
        dent = b.vor(co, dent_scale)
        return base, b.mad(n, 0.14, r0 - 0.05), 1.0, b.mul(b.math('POWER', dent, 0.6), 0.0003), 1.0
    return f


def p_kurk(stretch):
    """Geyik postu: kıl yönünde uzatılmış gürültü (kıl), öbekler, ince benek. Yüzey kılın yönüne bakınca (sağrı, göğüs önü, burun
    ucu) uzatılmış gürültü kütük halkası gibi iç içe daireler çiziyordu: orada kıl yönsüz gürültüye geçer."""
    ax = min(range(3), key=lambda k: stretch[k])

    def f(b, c, c2, co):
        strand = b.noise(b.mapping(co, stretch), 1.0, 5.0, 0.6)
        iso = b.noise(co, 30.0, 5.0, 0.6)
        facing = b.math('ABSOLUTE', b.sepx(b.node('ShaderNodeNewGeometry').outputs['Normal'])[ax])
        strand = b.mad(b.ramp(facing, 0.35, 0.75), b.math('SUBTRACT', iso, strand), strand)
        clump = b.noise(co, 22.0, 2.0)
        fine = b.noise(co, 140.0, 2.0)
        t = b.mad(strand, 0.55, b.mad(clump, 0.3, b.mul(fine, 0.15)))
        return tone(b, c, t, 0.74, 0.5), b.mad(t, -0.15, 0.86), 0.0, b.mul(t, 0.0018), 1.0
    return f


def p_bkurk(b, c, c2, co):
    fl = b.noise(co, 55.0, 6.0, 0.7, 0.6)
    cl = b.vor(co, 28.0)
    t = b.mad(fl, 0.6, b.mul(b.math('SUBTRACT', 1.0, cl), 0.4))
    return tone(b, c, t, 0.8, 0.28), 0.92, 0.0, b.mul(t, 0.002), 1.0


def p_yun(b, c, c2, co):
    tw = b.wave(co, 45.0, 'DIAGONAL', 'SIN')                              # dimi örgü
    var = b.noise(co, 25.0, 3.0)
    base = b.vk(tone(b, c, var, 0.86, 0.2), b.mad(tw, 0.06, 0.96))
    return base, 0.86, 0.0, b.mad(tw, 0.0003, b.mul(var, 0.0006)), 1.0


def p_deri(r0):
    def f(b, c, c2, co):
        pore = b.vor(co, 260.0)
        var = b.noise(co, 9.0, 3.0)
        wr = b.noise(co, 40.0, 3.0)
        return (tone(b, c, var, 0.8, 0.36), b.mad(var, 0.14, r0 - 0.07), 0.0,
                b.mad(b.math('POWER', pore, 0.5), 0.00016, b.mul(wr, 0.0003)), 1.0)
    return f


def p_ten(b, c, c2, co):
    var = b.noise(co, 30.0, 3.0)
    pore = b.noise(co, 500.0, 2.0)
    return tone(b, c, var, 0.93, 0.12), b.mad(var, 0.1, 0.45), 0.0, b.mul(pore, 0.00005), 1.0


def p_sac(b, c, c2, co):
    s = b.noise(b.mapping(co, (110.0, 110.0, 14.0)), 1.0, 5.0, 0.6)
    return tone(b, c, s, 0.8, 0.34), 0.62, 0.0, b.mul(s, 0.001), 1.0


def p_boynuz(b, c, c2, co):
    r = b.noise(b.mapping(co, (40.0, 40.0, 6.0)), 1.0, 5.0, 0.6)
    var = b.noise(co, 12.0, 3.0)
    return b.vk(tone(b, c, r, 0.76, 0.4), b.mad(var, 0.2, 0.9)), 0.55, 0.0, b.mul(r, 0.0013), 1.0


def p_toynak(b, c, c2, co):
    ln = b.wave(co, 30.0, 'Z', 'SIN', 2.0, 2.0)                           # büyüme halkaları
    return tone(b, c, ln, 0.9, 0.16), 0.32, 0.0, b.mul(ln, 0.00015), 1.0


def p_goz(b, c, c2, co):
    return c, 0.05, 0.0, None, 1.0


def p_cuval(b, c, c2, co):
    w = [b.wave(co, 35.0, d, 'SIN') for d in ('X', 'Y', 'Z')]
    weave = b.mul(b.math('ADD', b.math('ADD', w[0], w[1]), w[2]), 1 / 3)
    var = b.noise(co, 6.0, 3.0)
    fib = b.noise(co, 140.0, 4.0)
    base = b.vk(tone(b, c, weave, 0.76, 0.32), b.mad(var, 0.22, 0.89))
    return base, 0.95, 0.0, b.mad(weave, 0.0009, b.mul(fib, 0.0005)), 1.0


def p_kagit_s(b, c, c2, co):
    st = b.ramp(b.wave(co, 9.0, 'DIAGONAL', 'SIN'), 0.42, 0.58)            # verev çizgiler
    cr = b.noise(co, 40.0, 3.0)
    return b.vk(b.vlerp(c, c2, st), b.mad(cr, 0.06, 0.97)), 0.42, 0.0, b.mad(st, 0.00006, b.mul(cr, 0.0002)), 1.0


def p_kagit_b(b, c, c2, co):
    dots = b.ramp(b.vor(co, 16.0, 0.35), 0.2, 0.25, 1.0, 0.0)              # puantiye
    cr = b.noise(co, 40.0, 3.0)
    return b.vk(b.vlerp(c, c2, dots), b.mad(cr, 0.06, 0.97)), 0.42, 0.0, b.mad(dots, 0.00008, b.mul(cr, 0.0002)), 1.0


def p_satin(r):
    def f(b, c, c2, co):
        n = b.noise(co, 30.0, 2.0)
        return tone(b, c, n, 0.94, 0.1), r, 0.0, b.mul(b.noise(co, 200.0, 2.0), 0.00005), 1.0
    return f


def p_ip(b, c, c2, co):
    tw = b.wave(co, 60.0, 'DIAGONAL', 'SIN')
    return tone(b, c, tw, 0.8, 0.3), 0.9, 0.0, b.mul(tw, 0.0008), 1.0


PATTERNS = {
    'boya': p_boya, 'ahsap': p_ahsap, 'kadife': p_kadife, 'altin': p_metal(0.16, 55.0), 'pirinc': p_metal(0.27, 35.0),
    'kurk': p_kurk((36.0, 5.0, 36.0)), 'kurk_dik': p_kurk((36.0, 36.0, 5.0)), 'bkurk': p_bkurk, 'yun': p_yun,
    'deri': p_deri(0.42), 'deri_parlak': p_deri(0.22), 'ten': p_ten, 'sac': p_sac, 'boynuz': p_boynuz, 'toynak': p_toynak,
    'goz': p_goz, 'cuval': p_cuval, 'kagit_s': p_kagit_s, 'kagit_b': p_kagit_b, 'kurdele': p_satin(0.24),
    'yaprak': p_satin(0.22), 'meyve': p_satin(0.15), 'ip': p_ip,
}
BAKEREC = {}


def make_material(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    b = NB(nt)
    c = b.node('ShaderNodeAttribute', attribute_name='Col').outputs['Color']
    c2 = b.node('ShaderNodeAttribute', attribute_name='Col2').outputs['Color']
    co = b.node('ShaderNodeTexCoord').outputs['Object']
    base, rough, metal, h, strength = PATTERNS[name](b, c, c2, co)
    bsdf = b.node('ShaderNodeBsdfPrincipled')
    b.put(bsdf.inputs['Base Color'], base)
    b.put(bsdf.inputs['Roughness'], rough)
    b.put(bsdf.inputs['Metallic'], metal)
    if h is not None:
        bump = b.node('ShaderNodeBump')
        b.put(bump.inputs['Height'], h)
        b.put(bump.inputs['Distance'], 1.0)
        b.put(bump.inputs['Strength'], strength)
        b.L.new(bump.outputs['Normal'], bsdf.inputs['Normal'])
    comb = b.node('ShaderNodeCombineXYZ')
    b.put(comb.inputs['X'], rough)
    b.put(comb.inputs['Y'], metal)
    emit = b.node('ShaderNodeEmission')
    emit.inputs['Strength'].default_value = 1.0
    out = b.node('ShaderNodeOutputMaterial')
    img = b.node('ShaderNodeTexImage')
    BAKEREC[name] = dict(nt=nt, b=b, out=out, bsdf=bsdf, emit=emit, base=base, comb=comb.outputs[0], img=img)
    return m


# ================================================================ birleştir, iskelete bağla
def join(objs, name):
    ctx_obj(objs[0])
    for o in objs[1:]:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active
    o.name = name
    o.data.name = name
    return o


def bind_arm(o):
    o.parent = arm
    md = o.modifiers.new('iskelet', 'ARMATURE')
    md.object = arm
    # Her köşenin ağırlığı var mı (yoksa kızağa)
    names = {g.index: g.name for g in o.vertex_groups}
    kg = o.vertex_groups.get('kizak') or o.vertex_groups.new(name='kizak')
    lost = 0
    for v in o.data.vertices:
        if not any(g.weight > 1e-4 and names.get(g.group) in BONES for g in v.groups):
            kg.add([v.index], 1.0, 'REPLACE')
            lost += 1
    log('agirliksiz kose', o.name, lost)


def tri(o):
    return sum(len(p.vertices) - 2 for p in o.data.polygons)


MATS = {}
for o in MAIN:
    nm = o['mat']
    if nm not in MATS:
        MATS[nm] = make_material(nm)
    o.data.materials.append(MATS[nm])
    at = o.data.attributes.new('grp', 'FLOAT', 'POINT')
    at.data.foreach_set('value', [float(o['grp'])] * len(o.data.vertices))
log('yuzey turu', len(MATS), sorted(MATS))
main = join(MAIN, 'noel')
glow = join(GLOWS, 'noel_isik')
for o in (main, glow):
    bind_arm(o)
    log('AG', o.name, 'kose', len(o.data.vertices), 'ucgen', tri(o))

# ================================================================ animasyonlar (1. sürümle aynı)
# Döndürmeler oyun ekseninde verilir, kemiğin dinlenme çerçevesine çevrilir (yön işaretleri kemiğin duruşuna göre değişmesin)
REST3 = {b.name: b.matrix_local.to_3x3() for b in arm_data.bones}
LAT = Vector((-1, 0, 0))   # oyun −x: bacak için + öne salınım, gövde ve baş için + burun yukarı


def qgame(bone, rots):
    """rots: [(oyun ekseni (x, y, z), derece)] sırayla (önce ilki): kemik yerel dördeyi."""
    q = Quaternion()
    Rinv = REST3[bone].inverted()
    for ax, deg in rots:
        a = P(*ax) - P(0, 0, 0)
        q = Quaternion(Rinv @ a.normalized(), math.radians(deg)) @ q
    return q


def loc_game(bone, d):
    return REST3[bone].inverted() @ (P(*d) - P(0, 0, 0))


FR = {'ucus': {}, 'el': {}}
LOOP = 24
OFFS = [0.0, 0.07, 0.19, 0.26, 0.37, 0.44, 0.56, 0.63]


def gallop(ph):
    """Havada dörtnal: ön bacaklar öne uzanırken arka bacaklar geriye (açılma), sonra hepsi gövde altında toplanır."""
    w = 0.5 - 0.5 * math.cos(2 * math.pi * ph)        # 0 açık … 1 toplu
    # uçlarda biraz oyalanır: ara duruş (bacaklar dik) "havada koşan" gibi görünmesin
    return w * w * (3 - 2 * w)


for f in range(LOOP + 1):
    ph0 = f / LOOP
    keys = {}
    for d in DEERS:
        i = d[0]
        ph = (ph0 + OFFS[i]) % 1.0
        wb = gallop(ph)
        keys[f'g{i}_govde'] = ('rq', [((-1, 0, 0), -3 + 6 * math.sin(2 * math.pi * (ph + 0.1)))], (0, 0.045 * math.sin(2 * math.pi * (ph + 0.25)), 0))
        keys[f'g{i}_boyun'] = ('r', [((-1, 0, 0), 4 * math.sin(2 * math.pi * (ph + 0.55)) - 4)])
        keys[f'g{i}_bas'] = ('r', [((-1, 0, 0), 5 * math.sin(2 * math.pi * (ph + 0.7)) + 3)])
        keys[f'g{i}_kuyruk'] = ('r', [((-1, 0, 0), 12 * math.sin(2 * math.pi * (ph + 0.3)) + 10)])
        for s, lead in (('L', 0.0), ('R', 0.07)):
            # Uçan geyik: açılmada ön bacaklar öne, arka bacaklar geriye uzanır; toplanmada hepsi gövde altına kıvrılır
            wf = gallop((ph + lead) % 1.0)
            wh = gallop((ph + lead + 0.08) % 1.0)
            # ön bacak: açılmada öne uzanır; toplanmada ön kol öne kalkar, incik altına katlanır (atlayan at gibi)
            keys[f'g{i}_on{s}_a'] = ('r', [((-1, 0, 0), 45 - 25 * wf)])
            keys[f'g{i}_on{s}_b'] = ('r', [((-1, 0, 0), 4 + 56 * wf)])
            keys[f'g{i}_on{s}_c'] = ('r', [((-1, 0, 0), 4 - 150 * wf)])
            keys[f'g{i}_ar{s}_a'] = ('r', [((-1, 0, 0), -44 + 84 * wh)])
            keys[f'g{i}_ar{s}_b'] = ('r', [((-1, 0, 0), 14 - 62 * wh)])
            keys[f'g{i}_ar{s}_c'] = ('r', [((-1, 0, 0), -34 + 58 * wh)])
    keys['kizak'] = ('rq', [((-1, 0, 0), 1.2 * math.sin(2 * math.pi * ph0)), ((0, 0, 1), 0.8 * math.sin(2 * math.pi * ph0 + 1.3))],
                     (0, 0.035 * math.sin(2 * math.pi * (ph0 + 0.2)), 0))
    keys['n_kalca'] = ('r', [((0, 0, 1), 1.5 * math.sin(2 * math.pi * ph0 + 2.0))])
    keys['n_gogus'] = ('r', [((-1, 0, 0), 1.5 * math.sin(2 * math.pi * ph0 + 0.4))])
    for s, sd in (('R', -1),):
        keys[f'n_kol{s}'] = ('r', [((-1, 0, 0), 3 * math.sin(2 * math.pi * ph0))])
    FR['ucus'][f + 1] = keys

# El sallama (4 sn, 96 kare): sol kol kalkar, el üç kez sallanır, iner; baş o yana döner
WAVE_N = 96
for f in range(0, WAVE_N + 1, 2):
    t = f / 24.0
    up = min(1.0, t / 0.5) if t < 2.4 else max(0.0, 1 - (t - 2.4) / 0.5)
    up = up * up * (3 - 2 * up)
    wv = math.sin((t - 0.5) * 2 * math.pi * 1.6) if 0.5 < t < 2.4 else 0.0
    look = up
    # Kol dışa-yukarı kalkar (+z ekseninde: sol kolu dışa açar), ön kol yukarı döner, el yana sallanır
    keys = {
        'n_kolL': ('r', [((0, 0, 1), 100 * up), ((-1, 0, 0), 10 * up)]),
        'n_onkolL': ('r', [((0, 1, 0), 105 * up), ((0, 0, 1), (-15 + 20 * wv) * up)]),
        'n_elL': ('r', [((0, 0, 1), 12 * wv * up)]),
        'n_bas': ('r', [((0, 1, 0), 22 * look + 4 * math.sin(t * 1.6)), ((-1, 0, 0), 4 * math.sin(t * 2.2) + 3 * look)]),
    }
    FR['el'][f + 1] = keys

for pb in arm.pose.bones:
    pb.rotation_mode = 'QUATERNION'
arm.animation_data_create()
ACTS = []
for name, frames_ in FR.items():
    act = bpy.data.actions.new(name)
    act.use_fake_user = True
    arm.animation_data.action = act
    bones_used = set()
    for f in frames_:
        bones_used |= set(frames_[f].keys())
    for f in sorted(frames_):
        for bn in bones_used:
            pb = arm.pose.bones[bn]
            pb.rotation_quaternion = Quaternion()
            pb.location = (0, 0, 0)
            spec = frames_[f].get(bn)
            if spec:
                kind = spec[0]
                pb.rotation_quaternion = qgame(bn, spec[1])
                if kind == 'rq':
                    pb.location = loc_game(bn, spec[2])
            pb.keyframe_insert('rotation_quaternion', frame=f)
            if spec and spec[0] == 'rq':
                pb.keyframe_insert('location', frame=f)
    ACTS.append(act)
arm.animation_data.action = None
for act in ACTS:
    tr = arm.animation_data.nla_tracks.new()
    tr.name = act.name
    tr.strips.new(act.name, 1, act)
log('animasyon')

# ================================================================ UV
arm_data.pose_position = 'REST'
me = main.data
NV = len(me.vertices)
CO = np.empty(NV * 3, np.float32)
me.vertices.foreach_get('co', CO)
GRP = np.empty(NV, np.float32)
me.attributes['grp'].data.foreach_get('value', GRP)
# Her parçanın doğal açılımı (metre; Noel Baba ve kızak sık) hazır: adalar yalnız paketlenir
ctx_obj(main)
scene.tool_settings.use_uv_select_sync = True
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
try:
    bpy.ops.uv.pack_islands(rotate=True, rotate_method='ANY', scale=True, margin_method='FRACTION', margin=0.0018, shape_method='CONCAVE')
except TypeError as e:
    log('paketleme seçenekleri', repr(e))
    bpy.ops.uv.pack_islands(rotate=True, margin=0.0018)
bpy.ops.object.mode_set(mode='OBJECT')
log('paketleme')


def uv_report(ob):
    m = ob.data
    m.calc_loop_triangles()
    nt = len(m.loop_triangles)
    li = np.empty(nt * 3, np.int32)
    vi = np.empty(nt * 3, np.int32)
    m.loop_triangles.foreach_get('loops', li)
    m.loop_triangles.foreach_get('vertices', vi)
    uv = np.empty(len(m.loops) * 2, np.float32)
    m.uv_layers.active.data.foreach_get('uv', uv)
    uv = uv.reshape(-1, 2)[li].reshape(nt, 3, 2)
    co = CO.reshape(-1, 3)[vi].reshape(nt, 3, 3)
    a, b_ = uv[:, 1] - uv[:, 0], uv[:, 2] - uv[:, 0]
    auv = 0.5 * np.abs(a[:, 0] * b_[:, 1] - a[:, 1] * b_[:, 0])
    a3 = 0.5 * np.linalg.norm(np.cross(co[:, 1] - co[:, 0], co[:, 2] - co[:, 0]), axis=1)
    g = GRP[vi.reshape(nt, 3)[:, 0]]
    out = [f'kaplama %{100 * auv.sum():.0f}']
    for k, nm in ((0, 'geyik'), (1, 'kizak'), (2, 'noel')):
        s = g == k
        out.append(f'{nm} {math.sqrt(auv[s].sum() * TEX * TEX / max(a3[s].sum(), 1e-9)):.0f} piksel/m')
    log('UV', *out)


uv_report(main)

# ================================================================ pişirme (Cycles, işlemci)
scene.render.engine = 'CYCLES'
scene.cycles.device = 'CPU'
scene.world = scene.world or bpy.data.worlds.new('W')
scene.world.light_settings.distance = 0.3
rbk = scene.render.bake
rbk.margin = 6
try:
    rbk.margin_type = 'EXTEND'
except Exception:
    pass


def new_img(name, data):
    im = bpy.data.images.new(name, TEX, TEX, alpha=True, float_buffer=True)
    if data:
        im.colorspace_settings.name = 'Non-Color'
    im.generated_color = (0.0, 0.0, 0.0, 0.0)
    return im


I_ALB, I_RM, I_NRM, I_AO = new_img('p_alb', False), new_img('p_rm', True), new_img('p_nrm', True), new_img('p_ao', True)


def bake(kind, img, samples):
    for rec in BAKEREC.values():
        L = rec['nt'].links
        rec['img'].image = img
        rec['nt'].nodes.active = rec['img']
        for l in list(rec['out'].inputs['Surface'].links) + list(rec['emit'].inputs['Color'].links):
            L.remove(l)
        if kind in ('alb', 'rm'):
            rec['b'].put(rec['emit'].inputs['Color'], rec['base'] if kind == 'alb' else rec['comb'])
            L.new(rec['emit'].outputs[0], rec['out'].inputs['Surface'])
        else:
            L.new(rec['bsdf'].outputs[0], rec['out'].inputs['Surface'])
    scene.cycles.samples = samples
    ctx_obj(main)
    bpy.ops.object.bake(type={'alb': 'EMIT', 'rm': 'EMIT', 'nrm': 'NORMAL', 'ao': 'AO'}[kind], margin=6, use_clear=True)
    log('pisti', kind)


bake('alb', I_ALB, 4)
bake('rm', I_RM, 4)
bake('nrm', I_NRM, 1)
bake('ao', I_AO, 16 if FAST else 64)


def pix(img):
    a = np.empty(TEX * TEX * 4, np.float32)
    img.pixels.foreach_get(a)
    return a.reshape(TEX, TEX, 4)


ALB, RM, NRM, AO = pix(I_ALB), pix(I_RM), pix(I_NRM), pix(I_AO)
MASK = ALB[..., 3] > 0.5
if not 0.2 < MASK.mean() < 0.995:
    MASK = (ALB[..., :3].sum(-1) + RM[..., :3].sum(-1) + AO[..., 0]) > 1e-6
log('dolu piksel', f'%{100 * MASK.mean():.1f}')


def blur(a, m, r=1):
    """Maskeli kutu bulanıklığı (adalar arası taşmaz)."""
    w = m.astype(np.float32)
    s = np.zeros_like(a)
    sw = np.zeros_like(w)
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            s += np.roll(np.roll(a * w, dy, 0), dx, 1)
            sw += np.roll(np.roll(w, dy, 0), dx, 1)
    return np.where(sw > 0, s / np.maximum(sw, 1e-6), a)


def fill(img, m):
    """Boş UV alanını komşu adaların renginin kaba ortalamasıyla doldur (itme-çekme): uzak mip düzeyleri kararmasın."""
    levels = []
    c = img * m[..., None]
    w = m.astype(np.float32)
    while c.shape[0] > 1:
        levels.append((c, w))
        h2 = c.shape[0] // 2
        c = c.reshape(h2, 2, h2, 2, -1).sum(axis=(1, 3))
        w = w.reshape(h2, 2, h2, 2).sum(axis=(1, 3))
    est = c / np.maximum(w, 1e-8)[..., None]
    for (cl, wl) in reversed(levels):
        up = np.repeat(np.repeat(est, 2, axis=0), 2, axis=1)
        est = np.where((wl > 0)[..., None], cl / np.maximum(wl, 1e-8)[..., None], up)
    return np.where(m[..., None], img, est)


AOB = blur(AO[..., 0], MASK)
LIN = ALB[..., :3] * (0.55 + 0.45 * AOB[..., None])          # kapalılığın bir payı renkte (gece ortam ışığı az)
SRGB = np.where(LIN <= 0.0031308, LIN * 12.92, 1.055 * np.power(np.clip(LIN, 0.0031308, None), 1 / 2.4) - 0.055)
ORM = np.stack([AOB, RM[..., 0], RM[..., 1]], -1)


def save_png(arr, name):
    im = bpy.data.images.new(name, TEX, TEX, alpha=False, float_buffer=False)
    im.colorspace_settings.name = 'Non-Color'                 # değerler olduğu gibi yazılır (renk zaten sRGB'de)
    rgba = np.concatenate([np.clip(arr, 0, 1), np.ones(arr.shape[:2] + (1,), np.float32)], -1).astype(np.float32)
    im.pixels.foreach_set(rgba.ravel())
    im.filepath_raw = os.path.join(OUT, name + '.png')
    im.file_format = 'PNG'
    im.save()
    return im.filepath_raw


for arr, nm in ((SRGB, 'noel_albedo'), (NRM[..., :3], 'noel_normal'), (ORM, 'noel_orm')):
    log('doku', save_png(fill(arr, MASK), nm))

# ================================================================ dışa aktarma hazırlığı, seyrek kopyalar
for nm in ('Col', 'Col2'):
    ca = me.color_attributes.get(nm)
    if ca:
        me.color_attributes.remove(ca)
me.attributes.remove(me.attributes['grp'])
me.materials.clear()
me.polygons.foreach_set('material_index', np.zeros(len(me.polygons), np.int32))
arm_data.pose_position = 'POSE'
while glow.data.uv_layers:
    glow.data.uv_layers.remove(glow.data.uv_layers[0])
ctx_obj(glow)
glow.data.color_attributes.active_color = glow.data.color_attributes['Col']
bpy.ops.geometry.color_attribute_convert(domain='POINT', data_type='BYTE_COLOR')
glow.data.color_attributes.active_color = glow.data.color_attributes['Col']


def make_lod(src, name, ratio):
    """Seyreltilmiş kopya (aynı iskelet ve ağırlıklar, aynı UV)."""
    lod = src.copy()
    lod.data = src.data.copy()
    lod.name = name
    lod.data.name = name
    scene.collection.objects.link(lod)
    dec = lod.modifiers.new('dec', 'DECIMATE')
    dec.decimate_type = 'COLLAPSE'
    dec.ratio = ratio
    dec.use_collapse_triangulate = True
    ctx_obj(lod)
    bpy.ops.object.modifier_move_to_index(modifier='dec', index=0)
    bpy.ops.object.modifier_apply(modifier='dec')
    log('LOD', name, 'ucgen', tri(lod))
    return lod


orta = make_lod(main, 'noel-orta', 0.22)
uzak = make_lod(main, 'noel-lod', 0.05)
ALL = [main, orta, uzak, glow]

glb = os.path.join(OUT, 'noel.glb')
ctx_obj(arm)
for o in ALL:
    o.select_set(True)
bpy.ops.export_scene.gltf(filepath=glb, export_format='GLB', use_selection=True, export_yup=True, export_skins=True, export_animations=True,
                          export_animation_mode='NLA_TRACKS', export_vertex_color='ACTIVE', export_materials='NONE',
                          export_attributes=False,
                          export_texcoords=True, export_normals=True, export_force_sampling=True, export_frame_step=1,
                          export_optimize_animation_size=True, export_draco_mesh_compression_enable=True,
                          export_draco_mesh_compression_level=7, export_draco_position_quantization=14,
                          export_draco_normal_quantization=10, export_draco_color_quantization=8,
                          export_draco_texcoord_quantization=14, export_draco_generic_quantization=12)
log('GLB', glb, os.path.getsize(glb))

# ================================================================ önizleme (Workbench, pişmiş renk dokusuyla)
if PREVIEW:
    try:
        pm = bpy.data.materials.new('onizleme')
        pm.use_nodes = True
        tex = pm.node_tree.nodes.new('ShaderNodeTexImage')
        tex.image = bpy.data.images.load(os.path.join(OUT, 'noel_albedo.png'))
        pm.node_tree.nodes.active = tex
        pb_ = pm.node_tree.nodes.get('Principled BSDF')
        if pb_:
            pm.node_tree.links.new(tex.outputs['Color'], pb_.inputs['Base Color'])
        for ob in (main, orta, uzak):
            ob.data.materials.append(pm)
        gm = bpy.data.materials.new('isik')
        gm.diffuse_color = (1.0, 0.85, 0.5, 1.0)
        glow.data.materials.append(gm)
        scene.render.engine = 'BLENDER_WORKBENCH'
        scene.display.shading.light = 'STUDIO'
        scene.display.shading.color_type = 'TEXTURE'
        scene.display.shading.show_cavity = False
        scene.render.resolution_x, scene.render.resolution_y = 900, 560
        cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
        scene.collection.objects.link(cam)
        scene.camera = cam

        def shot(name, pos, tgt, lens=40, frame=1, wave=False, which='tam'):
            for tr in arm.animation_data.nla_tracks:
                tr.mute = (tr.name == 'el' and not wave)
            for o, k in ((main, 'tam'), (orta, 'orta'), (uzak, 'uzak')):
                o.hide_render = which != k
            scene.frame_set(frame)
            cam.data.lens = lens
            cam.location = P(*pos)
            t = P(*tgt)
            cam.rotation_euler = (t - cam.location).to_track_quat('-Z', 'Y').to_euler()
            scene.render.filepath = os.path.join(OUT, f'on_{name}.png')
            bpy.ops.render.render(write_still=True)

        shot('genel_a', (9, 4, -12), (0, 0, 0), 32)
        shot('genel_b', (-10, 6, 10), (0, 0, 0), 32, frame=7)
        shot('yan', (16, 0.5, 0), (0, 0, 0), 30, frame=13)
        shot('ust', (0.01, 22, 0), (0, 0, 0), 30)
        shot('kizak', (3.2, 1.6, -2.2), SL(0, 0.9, -0.4), 40, frame=1, wave=True)
        shot('kizak_arka', (-2.6, 2.4, -8.6), SL(0, 0.9, -0.6), 40, frame=1)
        shot('noel', (1.3, 1.2, -3.0), SP(0, 1.25, -0.45), 55, frame=30, wave=True)
        shot('noel_yuz', SP(0.3, 1.5, 0.35), SP(0, 1.42, -0.45), 60, frame=1)
        shot('geyik', (2.2, 0.9, 6.8), deer_pt(DEERS[6], (0, 1.2, 0.3)), 45, frame=1)
        shot('geyik_bas', deer_pt(DEERS[6], (0.55, 1.8, 1.75)), deer_pt(DEERS[6], (0, 1.58, 0.95)), 50, frame=1)
        for f in (2, 8, 14, 20):
            shot(f'dortnal_{f}', (4.2, 0.3, 1.6), deer_pt(DEERS[2], (0, 1.0, 0.1)), 50, frame=f)
        shot('orta', (9, 4, -12), (0, 0, 0), 32, which='orta')
        shot('lod', (9, 4, -12), (0, 0, 0), 32, which='uzak')
    except Exception as e:
        log('ONIZLEME HATASI', repr(e))
log('BITTI')
