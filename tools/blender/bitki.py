# Kanyonlar çöl bitkileri (2026-12-01): her tür gerçek yapısıyla, geometriden kurulur (tek şekil ya da kutu birleşimi değil).
#   Utah ardıcı (juniper): burgulu, lifli çok gövdeli kütük; dallanan kollar; uçlarda yüzlerce küçük pul yapraklı sürgün,
#     metatop ile kaynaşmış öbekler (gürültüyle bozulur).
#   Dikenli armut kaktüsü (opuntia): zincirlenmiş yassı mercek yapraklar, diken yastıkçıkları, tek tek dikenler, bazılarında meyve.
#   Yucca (harrimaniae): oluklu kılıç yapraklardan rozet, kenarlarında kıvrık lifler.
# Renk ve ortam gölgesi (AO, BVH ışın) köşe rengine pişirilir; doku yok. Her türün uzak görünüşü için seyrek kopyası ('<ad>lod').
# Çalıştırma:
#   "C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" --background --factory-startup --python tools/blender/bitki.py -- <çıktı> [tür ...]
# Çıktı: <çıktı>/bitki.glb (nesneler: <tür>, <tür>lod), <çıktı>/onizleme.png, <çıktı>/olcu.json (üçgen sayıları, boyutlar).
import bpy
import bmesh
import math
import random
import sys
import os
import json
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = os.path.abspath(argv[0] if argv else 'tools/blender/cikti/bitki')
ONLY = set(argv[1:])
os.makedirs(OUT, exist_ok=True)


def clear():
    bpy.ops.wm.read_factory_settings(use_empty=True)


# ---------------------------------------------------------------- gürültü
def hash3(x, y, z):
    h = math.sin(x * 127.1 + y * 311.7 + z * 74.7) * 43758.5453
    return h - math.floor(h)


def vnoise(x, y, z):
    ix, iy, iz = math.floor(x), math.floor(y), math.floor(z)
    fx, fy, fz = x - ix, y - iy, z - iz
    ux, uy, uz = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy), fz * fz * (3 - 2 * fz)
    out = 0.0
    for dz in (0, 1):
        for dy in (0, 1):
            for dx in (0, 1):
                w = (ux if dx else 1 - ux) * (uy if dy else 1 - uy) * (uz if dz else 1 - uz)
                out += w * hash3(ix + dx, iy + dy, iz + dz)
    return out


def fbm(x, y, z, oct=4):
    a, f, s = 0.5, 1.0, 0.0
    for _ in range(oct):
        s += a * vnoise(x * f, y * f, z * f)
        f *= 2.03
        a *= 0.5
    return s


# ---------------------------------------------------------------- yapı taşları (bmesh)
def tube(bm, pts, radii, sides, color_fn, twist=0.0, fiber=0.0, cap=True):
    """Polyline boyunca boru: halkalar, yarıçap profili; lif (fiber) yarıçapı açıya göre dalgalandırır, twist halkayı döndürür."""
    rings = []
    n = len(pts)
    prev_side = None
    for i, p in enumerate(pts):
        t = pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]
        t.normalize()
        if prev_side is None:
            up = Vector((0, 0, 1)) if abs(t.z) < 0.9 else Vector((1, 0, 0))
            side = t.cross(up).normalized()
        else:
            side = (prev_side - t * prev_side.dot(t)).normalized()
        prev_side = side
        other = t.cross(side).normalized()
        ring = []
        for k in range(sides):
            a = 2 * math.pi * k / sides + twist * i
            r = radii[i] * (1 + fiber * math.sin(a * 5 + i * 0.7) + fiber * 0.6 * math.sin(a * 11 - i * 1.3))
            v = bm.verts.new(p + (side * math.cos(a) + other * math.sin(a)) * r)
            ring.append(v)
        rings.append(ring)
    faces = []
    for i in range(n - 1):
        for k in range(sides):
            a, b = rings[i][k], rings[i][(k + 1) % sides]
            c, d = rings[i + 1][(k + 1) % sides], rings[i + 1][k]
            f = bm.faces.new((a, b, c, d))
            faces.append((f, color_fn(i / (n - 1), k / sides)))
    if cap:
        f = bm.faces.new(list(reversed(rings[-1])))
        faces.append((f, color_fn(1.0, 0.0)))
    return faces


def walk(start, direction, length, segs, wander, rng, up_bias=0.0):
    """Kıvrık dal yolu: her adımda yön rastgele sapar (wander), hafifçe yukarı çekilir."""
    pts = [start.copy()]
    d = direction.normalized()
    step = length / segs
    for _ in range(segs):
        d = (d + Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1))) * wander + Vector((0, 0, up_bias))).normalized()
        pts.append(pts[-1] + d * step)
    return pts


def hexrgb(h):
    return ((h >> 16 & 255) / 255, (h >> 8 & 255) / 255, (h & 255) / 255)


def mix(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


def to_object(bm, name, face_colors):
    """bmesh → nesne; yüz renkleri köşe rengine (köşe başına yüz rengi: düz renk bölgeleri)."""
    me = bpy.data.meshes.new(name)
    lay = bm.loops.layers.color.new('Col')
    for f, c in face_colors:
        if not f.is_valid:
            continue
        for l in f.loops:
            l[lay] = (c[0], c[1], c[2], 1.0)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def smooth(ob):
    for p in ob.data.polygons:
        p.use_smooth = True
    ob.data.color_attributes.active_color_name = 'Col'
    ob.data.color_attributes.render_color_index = ob.data.color_attributes.active_color_index


def bake_ao(ob, rays=14, dist=1.5, strength=0.45):
    """Köşe başına ortam gölgesi (kendi geometrisine karşı ışın): köşe rengini karartır."""
    me = ob.data
    bm = bmesh.new()
    bm.from_mesh(me)
    bm.verts.ensure_lookup_table()
    tree = BVHTree.FromBMesh(bm)
    rng = random.Random(7)
    dirs = []
    while len(dirs) < rays:
        v = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1)))
        if 0.05 < v.length <= 1:
            dirs.append(v.normalized())
    occ = []
    for v in bm.verts:
        n = v.normal if v.normal.length > 0 else Vector((0, 0, 1))
        hit = 0
        cnt = 0
        for d in dirs:
            if d.dot(n) < 0:
                d = -d
            # Yer: aşağı bakan ışınlar toprakta kalır
            dd = (d + Vector((0, 0, 0.35))).normalized()
            cnt += 1
            loc, _, _, _ = tree.ray_cast(v.co + n * 0.004, dd, dist)
            if loc is not None:
                hit += 1
        # Yere yakınlık
        ground = max(0.0, 1 - v.co.z / (dist * 0.6))
        occ.append(min(1.0, hit / cnt + ground * 0.12))
    bm.free()
    col = me.color_attributes['Col']
    for poly in me.polygons:
        for li in poly.loop_indices:
            vi = me.loops[li].vertex_index
            c = col.data[li].color
            k = 1 - strength * occ[vi]
            col.data[li].color = (c[0] * k, c[1] * k, c[2] * k, 1.0)


def smooth_colors(ob, jitter=0.1, scale=7.0):
    """Yüz rengi → köşe rengi (köşedeki yüzlerin ortalaması: kare kare görünmesin) + konumdan yumuşak dalgalanma (plastik
    tek düzeliği kırılsın)."""
    me = ob.data
    col = me.color_attributes['Col']
    acc = [[0.0, 0.0, 0.0, 0] for _ in me.vertices]
    for poly in me.polygons:
        for li in poly.loop_indices:
            vi = me.loops[li].vertex_index
            c = col.data[li].color
            a = acc[vi]
            a[0] += c[0]
            a[1] += c[1]
            a[2] += c[2]
            a[3] += 1
    for poly in me.polygons:
        for li in poly.loop_indices:
            vi = me.loops[li].vertex_index
            a = acc[vi]
            n = max(1, a[3])
            co = me.vertices[vi].co
            w = 1 + jitter * (fbm(co.x * scale, co.y * scale, co.z * scale) - 0.5) * 2
            col.data[li].color = (min(1, a[0] / n * w), min(1, a[1] / n * w), min(1, a[2] / n * w), 1.0)


def drop_islands(ob, min_faces):
    """Gövdeye bağlı olmayan küçük yaprak adacıklarını sil (havada duran parçalar)."""
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bm.faces.ensure_lookup_table()
    seen = set()
    kill = []
    for f in bm.faces:
        if f.index in seen:
            continue
        comp = []
        stack = [f]
        seen.add(f.index)
        while stack:
            g = stack.pop()
            comp.append(g)
            for e in g.edges:
                for h in e.link_faces:
                    if h.index not in seen:
                        seen.add(h.index)
                        stack.append(h)
        if len(comp) < min_faces:
            kill.extend(comp)
    bmesh.ops.delete(bm, geom=kill, context='FACES')
    bm.to_mesh(ob.data)
    bm.free()


def along(seg, rng):
    """Dal parçası (nokta listesi) üzerinde rastgele bir nokta."""
    a = rng.random() * (len(seg) - 1)
    i = min(int(a), len(seg) - 2)
    return seg[i].lerp(seg[i + 1], a - i)


def decimate(ob, ratio):
    m = ob.modifiers.new('dec', 'DECIMATE')
    m.ratio = ratio
    bpy.context.view_layer.objects.active = ob
    ob.select_set(True)
    bpy.ops.object.modifier_apply(modifier=m.name)
    ob.select_set(False)


def tri_count(ob):
    return sum(len(p.vertices) - 2 for p in ob.data.polygons)


# ---------------------------------------------------------------- Utah ardıcı
def juniper(seed=3):
    rng = random.Random(seed)
    bm = bmesh.new()
    cols = []
    bark_a, bark_b, bark_c = hexrgb(0x6f6257), hexrgb(0x948675), hexrgb(0x4d4239)

    def bark(t, k):
        s = 0.5 + 0.5 * math.sin(k * 2 * math.pi * 5 + t * 9)
        return mix(mix(bark_c, bark_a, s), bark_b, rng.random() * 0.35)

    tips = []
    # Kütük: 2–4 gövde dipten ayrılır, burgulu ve lifli
    stems = rng.randint(2, 4)
    for s in range(stems):
        ang = 2 * math.pi * s / stems + rng.uniform(-0.4, 0.4)
        lean = rng.uniform(0.25, 0.6)
        d = Vector((math.cos(ang) * lean, math.sin(ang) * lean, 1))
        h = rng.uniform(2.2, 3.6)
        pts = walk(Vector((math.cos(ang) * 0.12, math.sin(ang) * 0.12, -0.15)), d, h, 9, 0.22, rng, 0.08)
        r0 = rng.uniform(0.13, 0.2)
        radii = [r0 * (1 - 0.75 * (i / 9) ** 0.8) for i in range(10)]
        cols += tube(bm, pts, radii, 12, bark, twist=0.18, fiber=0.09)
        # Dallar: gövdenin üst yarısından, onlar da dallanır
        for b in range(rng.randint(5, 7)):
            i0 = rng.randint(3, 8)
            base = pts[i0]
            a2 = ang + rng.uniform(-1.6, 1.6)
            bd = Vector((math.cos(a2), math.sin(a2), rng.uniform(0.2, 0.9)))
            bl = rng.uniform(0.9, 1.8)
            bp = walk(base, bd, bl, 5, 0.28, rng, 0.12)
            br = [radii[i0] * 0.55 * (1 - 0.7 * i / 5) for i in range(6)]
            cols += tube(bm, bp, br, 7, bark, twist=0.1, fiber=0.06)
            tips.append((bp[-3:], bd))
            for c in range(rng.randint(2, 4)):
                j = rng.randint(2, 4)
                cd = (bd + Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(0, 1)))).normalized()
                cp = walk(bp[j], cd, rng.uniform(0.5, 1.0), 3, 0.3, rng, 0.15)
                cr = [br[j] * 0.6 * (1 - 0.7 * i / 3) for i in range(4)]
                cols += tube(bm, cp, cr, 5, bark, fiber=0.05)
                tips.append((cp[-2:], cd))
        tips.append((pts[-3:], d))
    trunk = to_object(bm, 'juniper_kutuk', cols)

    # Yaprak öbekleri: her uçta pul yapraklı sürgünlerden (metatop) kaynaşmış kitle
    mb = bpy.data.metaballs.new('j_meta')
    mb.resolution = 0.1
    mb.render_resolution = 0.1
    mb.threshold = 0.6
    for (seg, d) in tips:
        n = rng.randint(12, 18)
        for _ in range(n):
            # Sürgün: dalın son kısmından dışa ve yukarı uzanan kısa zincir (3–4 küçük top); dala değer
            sd = (d * 0.6 + Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-0.2, 0.9)))).normalized()
            q = along(seg, rng) + Vector((rng.uniform(-0.15, 0.15), rng.uniform(-0.15, 0.15), rng.uniform(-0.08, 0.15)))
            for k in range(rng.randint(3, 4)):
                e = mb.elements.new()
                e.type = 'BALL'
                e.co = q + sd * (k * 0.13)
                e.radius = 0.17 * (1 - k * 0.15) * rng.uniform(0.8, 1.25)
    mo = bpy.data.objects.new('j_meta', mb)
    bpy.context.scene.collection.objects.link(mo)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(mo.evaluated_get(dg))
    bpy.data.objects.remove(mo)
    leaf = bpy.data.objects.new('juniper_yaprak', me)
    bpy.context.scene.collection.objects.link(leaf)
    # Pul yaprak dokusu: yüzey gürültüyle kabarır ve oyulur (tutam tutam)
    for v in me.vertices:
        n = v.normal
        k = fbm(v.co.x * 9, v.co.y * 9, v.co.z * 9) - 0.5
        k2 = fbm(v.co.x * 26, v.co.y * 26, v.co.z * 26) - 0.5
        v.co += n * (k * 0.09 + k2 * 0.03)
    me.update()
    drop_islands(leaf, 60)
    decimate(leaf, 0.22)
    # Yaprak rengi: koyu mavi-yeşil, uçlar ve üst yüzler açık, rastgele kahverengi kurumuş lekeler
    bm2 = bmesh.new()
    bm2.from_mesh(leaf.data)
    lcols = []
    dark, mid, light, dry = hexrgb(0x57684a), hexrgb(0x6e7f58), hexrgb(0x93a17a), hexrgb(0x8f7d5a)
    for f in bm2.faces:
        c = f.calc_center_median()
        up = max(0.0, f.normal.z)
        n = fbm(c.x * 4, c.y * 4, c.z * 4)
        col = mix(dark, mid, min(1, n * 1.3)) if up < 0.4 else mix(mid, light, (up - 0.4) * 1.6)
        if fbm(c.x * 2.3 + 5, c.y * 2.3, c.z * 2.3) > 0.68:
            col = mix(col, dry, 0.6)
        lcols.append((f, col))
    old = leaf.data
    bpy.data.objects.remove(leaf)
    bpy.data.meshes.remove(old)
    leaf = to_object(bm2, 'juniper_yaprak', lcols)
    sprays = sprinkle(leaf, 'juniper_surgun', 3200, 0.2, 0.04,
                      lambda p, d: mix(mix(dark, mid, rng.random()), light, max(0, d.z) * 0.7 * rng.random()), kind='lobe', seed=seed, out=0.5)
    return join([trunk, leaf, sprays], 'juniper')


# ---------------------------------------------------------------- Dikenli armut kaktüsü
def opuntia(seed=5):
    rng = random.Random(seed)
    bm = bmesh.new()
    cols = []
    green_a, green_b, green_c = hexrgb(0x76935a), hexrgb(0x90ab68), hexrgb(0xa39e62)
    areole, spine, fruit = hexrgb(0x4a3a2a), hexrgb(0xe8dcc0), hexrgb(0x9c2f3f)

    def pad(center, normal, up, a, b, th, fruiting):
        # Mercek: elips ızgarası, kalınlık kenara doğru azalır; iki yüz
        side = up.cross(normal).normalized()
        U, V = 5, 12
        top, bot = [], []
        for i in range(U + 1):
            row_t, row_b = [], []
            for j in range(V):
                r = i / U
                ang = 2 * math.pi * j / V
                x = math.cos(ang) * a * r
                y = math.sin(ang) * b * r
                bulge = th * (1 - r * r) ** 0.6 * (1 + 0.15 * (fbm(x * 30, y * 30, 0) - 0.5))
                p = center + side * x + up * y
                row_t.append(bm.verts.new(p + normal * bulge))
                row_b.append(bm.verts.new(p - normal * bulge))
            top.append(row_t)
            bot.append(row_b)
        tint = mix(green_a, green_b, rng.random())
        if rng.random() < 0.25:
            tint = mix(tint, green_c, 0.5)
        for i in range(U):
            for j in range(V):
                j2 = (j + 1) % V
                for rows, flip in ((top, False), (bot, True)):
                    q = (rows[i][j], rows[i][j2], rows[i + 1][j2], rows[i + 1][j])
                    if i == 0:
                        q = (rows[0][0], rows[1][j2], rows[1][j]) if not flip else (rows[0][0], rows[1][j], rows[1][j2])
                        try:
                            cols.append((bm.faces.new(q), tint))
                        except ValueError:
                            pass
                        continue
                    f = bm.faces.new(q if not flip else tuple(reversed(q)))
                    shade = 0.92 + 0.08 * (i / U)
                    cols.append((f, tuple(c * shade for c in tint)))
        # Kenar dikişi (iki yüzü birleştir)
        for j in range(V):
            j2 = (j + 1) % V
            f = bm.faces.new((top[U][j], bot[U][j], bot[U][j2], top[U][j2]))
            cols.append((f, tint))
        # Diken yastıkçıkları: yüzeyde seyrek altıgen düzen, her birinde 2–3 diken
        for i in range(2, U, 2):
            for j in range(0, V, 3):
                if (i + j) % 2:
                    continue
                r = i / U
                ang = 2 * math.pi * (j + 0.5 * (i % 4 == 0)) / V
                x, y = math.cos(ang) * a * r, math.sin(ang) * b * r
                for sgn in (1, -1):
                    bulge = th * (1 - r * r) ** 0.6
                    base = center + side * x + up * y + normal * bulge * sgn
                    nrm = normal * sgn
                    # yastıkçık: küçük koyu üçgen
                    t1 = bm.verts.new(base + side * 0.004)
                    t2 = bm.verts.new(base + up * 0.004)
                    t3 = bm.verts.new(base - side * 0.003 - up * 0.003)
                    cols.append((bm.faces.new((t1, t2, t3) if sgn > 0 else (t1, t3, t2)), areole))
                    for s in range(rng.randint(1, 2)):
                        sd = (nrm + side * rng.uniform(-0.8, 0.8) + up * rng.uniform(-0.3, 0.9)).normalized()
                        L = rng.uniform(0.018, 0.035)
                        w = side * 0.0012
                        s1 = bm.verts.new(base - w)
                        s2 = bm.verts.new(base + w)
                        s3 = bm.verts.new(base + sd * L)
                        cols.append((bm.faces.new((s1, s2, s3)), spine))
        # Meyve: üst kenarda armut biçimli kırmızı tomurcuk
        if fruiting:
            for k in range(rng.randint(1, 3)):
                ang = math.pi / 2 + rng.uniform(-0.8, 0.8)
                p0 = center + side * math.cos(ang) * a + up * math.sin(ang) * b
                fd = (side * math.cos(ang) + up * math.sin(ang)).normalized()
                pts = [p0 + fd * (0.012 * i) for i in range(5)]
                rad = [0.008, 0.013, 0.015, 0.012, 0.004]
                cols.extend(tube(bm, pts, rad, 7, lambda t, kk: mix(fruit, hexrgb(0xb84a52), t)))

    # Öbek: 3–4 zincir, her zincirde 2–4 yaprak; yapraklar kenarından birbirine bağlanır
    chains = rng.randint(5, 7)
    for ch in range(chains):
        ang = 2 * math.pi * ch / chains + rng.uniform(-0.4, 0.4)
        base = Vector((math.cos(ang) * 0.05, math.sin(ang) * 0.05, 0.0))
        # İlk yaprak yere yakın, dışa yatık; sonrakiler kalkar
        up = Vector((math.cos(ang) * 1.2, math.sin(ang) * 1.2, 1.0)).normalized()
        for k in range(rng.randint(1, 3)):
            a = rng.uniform(0.07, 0.09)
            b = rng.uniform(0.09, 0.12)
            # Yaprak yüzü yana dönük, rastgele burgulu (hepsi aynı düzlemde durmasın)
            normal = up.cross(Vector((0, 0, 1)))
            if normal.length < 0.1:
                normal = Vector((1, 0, 0))
            normal.normalize()
            twist = rng.uniform(-0.9, 0.9)
            normal = (normal * math.cos(twist) + up.cross(normal) * math.sin(twist)).normalized()
            center = base + up * b * 0.9
            pad(center, normal, up, a, b, 0.012, k > 0 and rng.random() < 0.4)
            # Sıradaki yaprak bu yaprağın kenarından, yana eğik
            tilt = rng.uniform(-0.9, 0.9)
            base = center + up * b * 0.85
            up = (up + normal.cross(up) * tilt * 0.5 + Vector((0, 0, 0.55))).normalized()
            if up.z < 0.1:
                up.z = 0.1
                up.normalize()
    return to_object(bm, 'opuntia', cols)


# ---------------------------------------------------------------- Yucca
def yucca(seed=9):
    rng = random.Random(seed)
    bm = bmesh.new()
    cols = []
    leaf_a, leaf_b, leaf_tip, fiber = hexrgb(0x7f9567), hexrgb(0x9fb07e), hexrgb(0xa8955c), hexrgb(0xd9ccaa)
    n = 40
    for i in range(n):
        # Altın açı dizilişi; içtekiler dik, dıştakiler yayılır
        ang = i * 2.39996
        r = i / n
        tilt = 0.15 + 1.15 * r ** 0.9
        L = rng.uniform(0.32, 0.46) * (0.75 + 0.35 * (1 - abs(r - 0.6)))
        W = rng.uniform(0.012, 0.016)
        d0 = Vector((math.cos(ang) * math.sin(tilt), math.sin(ang) * math.sin(tilt), math.cos(tilt)))
        side = Vector((-math.sin(ang), math.cos(ang), 0))
        segs = 5
        prev = None
        droop = 0.12 + 0.5 * r
        pts = []
        for s in range(segs + 1):
            t = s / segs
            dz = Vector((0, 0, -droop * t * t))
            pts.append(d0 * L * t + dz * L + Vector((0, 0, 0.02)))
        tint = mix(leaf_a, leaf_b, rng.random())
        rows = []
        for s, p in enumerate(pts):
            t = s / segs
            w = W * (1 - t ** 1.6) + 0.0008
            nrm = d0.cross(side).normalized()
            # Oluk: orta damar içe çökük (V kesit)
            mid = p - nrm * w * 0.5
            rows.append((bm.verts.new(p - side * w), bm.verts.new(mid), bm.verts.new(p + side * w)))
        for s in range(segs):
            t = s / segs
            c = mix(tint, leaf_tip, max(0, t - 0.6) * 2.2)
            a, b = rows[s], rows[s + 1]
            for k in range(2):
                f = bm.faces.new((a[k], a[k + 1], b[k + 1], b[k]))
                cols.append((f, c))
        # Kenar lifleri: yaprağın kenarından kıvrılarak sarkan ince iplikler
        for side_k in (0, 2):
            for q in range(rng.randint(0, 1)):
                s = rng.randint(2, segs - 2)
                base = rows[s][side_k].co.copy()
                out = (base - rows[s][1].co).normalized()
                fp = [base]
                dd = (out + Vector((0, 0, 0.4))).normalized()
                for m in range(3):
                    dd = (dd + Vector((rng.uniform(-0.5, 0.5), rng.uniform(-0.5, 0.5), -0.25))).normalized()
                    fp.append(fp[-1] + dd * 0.025)
                cols.extend(tube(bm, fp, [0.0012] * len(fp), 3, lambda t, kk: fiber, cap=False))
    return to_object(bm, 'yucca', cols)



# ---------------------------------------------------------------- ortak: metatop öbeklerinden yaprak kitlesi
def foliage(name, blobs, res, disp, decim, color_fn):
    """blobs: (konum, yarıçap) listesi → metatop → ağ; yüzey gürültüyle kabarır (disp: (ölçek, genlik) çiftleri); renk yüz başına."""
    mb = bpy.data.metaballs.new(name + '_meta')
    mb.resolution = res
    mb.render_resolution = res
    mb.threshold = 0.6
    for p, r in blobs:
        e = mb.elements.new()
        e.type = 'BALL'
        e.co = p
        e.radius = r
    mo = bpy.data.objects.new(name + '_meta', mb)
    bpy.context.scene.collection.objects.link(mo)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(mo.evaluated_get(dg))
    bpy.data.objects.remove(mo)
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    for v in me.vertices:
        off = 0.0
        for sc, amp in disp:
            off += (fbm(v.co.x * sc, v.co.y * sc, v.co.z * sc) - 0.5) * amp
        v.co += v.normal * off
    me.update()
    drop_islands(ob, 40)
    if decim < 1:
        decimate(ob, decim)
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    cols = [(f, color_fn(f.calc_center_median(), f.normal)) for f in bm.faces]
    old = ob.data
    bpy.data.objects.remove(ob)
    bpy.data.meshes.remove(old)
    return to_object(bm, name, cols)



def sprinkle(base, name, count, length, width, color_fn, kind='leaf', seed=1, out=0.55):
    """Kitlenin (base) yüzeyine alana göre rastgele noktalarda küçük yapraklar: 'leaf' tek üçgen, 'tuft' 3 iğne, 'lobe'
    üç dişli yaprak (2 üçgen). Dışa ve rastgele eğik; renk color_fn(nokta, yön)."""
    rng = random.Random(seed)
    me = base.data
    mw = base.matrix_world
    polys = [(p, p.area) for p in me.polygons if p.area > 0]
    if not polys:
        return to_object(bmesh.new(), name, [])
    total = sum(a for _, a in polys)
    acc = []
    run = 0.0
    for p, a in polys:
        run += a
        acc.append(run)
    bm = bmesh.new()
    cols = []
    import bisect
    for _ in range(count):
        r = rng.random() * total
        p = polys[min(bisect.bisect_left(acc, r), len(polys) - 1)][0]
        vs = [me.vertices[i].co for i in p.vertices]
        w = [rng.random() for _ in vs]
        sw = sum(w)
        pt = mw @ sum((v * (wi / sw) for v, wi in zip(vs, w)), Vector((0, 0, 0)))
        n = (mw.to_3x3() @ p.normal).normalized()
        d = (n * out + Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-0.4, 1))) * (1 - out)).normalized()
        t = d.cross(Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1)))).normalized()
        L = length * rng.uniform(0.7, 1.3)
        W = width * rng.uniform(0.7, 1.3)
        c = color_fn(pt, d)
        base0 = pt - d * L * 0.15
        if kind == 'tuft':
            for m in range(3):
                dd = (d + t * rng.uniform(-0.5, 0.5) + d.cross(t) * rng.uniform(-0.5, 0.5)).normalized()
                tt = dd.cross(t).normalized()
                v1, v2, v3 = bm.verts.new(base0 - tt * W), bm.verts.new(base0 + tt * W), bm.verts.new(base0 + dd * L)
                cols.append((bm.faces.new((v1, v2, v3)), c))
        elif kind == 'lobe':
            v1, v2 = bm.verts.new(base0 - t * W * 0.3), bm.verts.new(base0 + t * W * 0.3)
            v3, v4 = bm.verts.new(base0 + d * L * 0.75 + t * W), bm.verts.new(base0 + d * L * 0.75 - t * W)
            v5 = bm.verts.new(base0 + d * L)
            cols.append((bm.faces.new((v1, v2, v3, v4)), c))
            cols.append((bm.faces.new((v4, v3, v5)), c))
        else:
            v1, v2, v3 = bm.verts.new(base0 - t * W), bm.verts.new(base0 + t * W), bm.verts.new(base0 + d * L)
            cols.append((bm.faces.new((v1, v2, v3)), c))
    return to_object(bm, name, cols)

# ---------------------------------------------------------------- Pinyon çamı
def pinyon(seed=11):
    rng = random.Random(seed)
    bm = bmesh.new()
    cols = []
    bark_a, bark_b, bark_c = hexrgb(0x5a4a3e), hexrgb(0x7a6553), hexrgb(0x3d322b)

    def bark(t, k):
        # Levha levha kabuk: koyu çatlaklar arasında açık plakalar
        plate = 0.5 + 0.5 * math.sin(k * 2 * math.pi * 7) * math.sin(t * 23)
        return mix(bark_c, mix(bark_a, bark_b, rng.random() * 0.5), plate)

    tips = []
    h = rng.uniform(1.4, 2.0)
    pts = walk(Vector((0, 0, -0.15)), Vector((rng.uniform(-0.15, 0.15), rng.uniform(-0.15, 0.15), 1)), h, 8, 0.12, rng, 0.1)
    radii = [0.2 * (1 - 0.65 * (i / 8)) for i in range(9)]
    cols += tube(bm, pts, radii, 12, bark, fiber=0.07)
    # Yatay açılan katlar halinde dallar
    for b in range(rng.randint(8, 11)):
        i0 = rng.randint(3, 8)
        a = rng.uniform(0, 2 * math.pi)
        bd = Vector((math.cos(a), math.sin(a), rng.uniform(0.05, 0.6)))
        bl = rng.uniform(1.0, 2.0) * (1.1 - i0 / 10)
        bp = walk(pts[i0], bd, bl, 5, 0.18, rng, 0.1)
        br = [radii[i0] * 0.5 * (1 - 0.75 * i / 5) for i in range(6)]
        cols += tube(bm, bp, br, 6, bark, fiber=0.05)
        for j in (2, 3, 4, 5):
            tips.append((bp[j], bd))
    tips.append((pts[-1], Vector((0, 0, 1))))
    trunk = to_object(bm, 'pinyon_kutuk', cols)
    blobs = []
    for p, d in tips:
        for _ in range(rng.randint(7, 10)):
            q = p + Vector((rng.uniform(-0.2, 0.2), rng.uniform(-0.2, 0.2), rng.uniform(-0.05, 0.2)))
            blobs.append((q, rng.uniform(0.16, 0.22)))
    dark, mid, light, cone = hexrgb(0x47603f), hexrgb(0x5d7a4c), hexrgb(0x7f9a66), hexrgb(0x9a7a50)

    def leafcol(c, n):
        up = max(0.0, n.z)
        col = mix(dark, mid, min(1, fbm(c.x * 3, c.y * 3, c.z * 3) * 1.4))
        col = mix(col, light, max(0, up - 0.5) * 1.4)
        # İğne demeti uçları: açık benekler; seyrek kozalak
        if fbm(c.x * 11, c.y * 11, c.z * 11) > 0.72:
            col = mix(col, light, 0.6)
        if fbm(c.x * 5 + 9, c.y * 5, c.z * 5) > 0.8:
            col = cone
        return col
    # Diken diken iğne demetleri: yüksek frekanslı, sivri kabarma (|gürültü|)
    leaf = foliage('pinyon_yaprak', blobs, 0.08, [(5, 0.1), (14, 0.05)], 0.3, leafcol)
    needles = sprinkle(leaf, 'pinyon_igne', 3200, 0.15, 0.006,
                       lambda p, d: mix(mix(dark, mid, rng.random()), light, max(0, d.z) * 0.5), kind='tuft', seed=seed, out=0.45)
    return join([trunk, leaf, needles], 'pinyon')


# ---------------------------------------------------------------- Büyük adaçayı
def sagebrush(seed=13):
    rng = random.Random(seed)
    bm = bmesh.new()
    cols = []
    wood_a, wood_b = hexrgb(0x5e5246), hexrgb(0x857664)

    def wood(t, k):
        return mix(wood_a, wood_b, 0.5 + 0.5 * math.sin(k * 2 * math.pi * 4 + t * 12))

    tips = []
    for s in range(rng.randint(7, 10)):
        a = rng.uniform(0, 2 * math.pi)
        lean = rng.uniform(0.3, 0.9)
        d = Vector((math.cos(a) * lean, math.sin(a) * lean, 1))
        L = rng.uniform(0.6, 1.0)
        pts = walk(Vector((math.cos(a) * 0.04, math.sin(a) * 0.04, -0.05)), d, L, 5, 0.3, rng, 0.08)
        r = [0.03 * (1 - 0.7 * i / 5) for i in range(6)]
        cols += tube(bm, pts, r, 5, wood, twist=0.3, fiber=0.12)
        tips.append(pts[-1])
        for b in range(rng.randint(1, 3)):
            j = rng.randint(2, 4)
            bd = (d + Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), 0.3))).normalized()
            bp = walk(pts[j], bd, rng.uniform(0.25, 0.45), 3, 0.35, rng, 0.15)
            cols += tube(bm, bp, [r[j] * 0.6 * (1 - 0.7 * i / 3) for i in range(4)], 4, wood, fiber=0.1)
            tips.append(bp[-1])
    stems = to_object(bm, 'adacayi_sap', cols)
    blobs = []
    for p in tips:
        for _ in range(rng.randint(9, 13)):
            q = p + Vector((rng.uniform(-0.2, 0.2), rng.uniform(-0.2, 0.2), rng.uniform(-0.22, 0.1)))
            blobs.append((q, rng.uniform(0.09, 0.13)))
    silver, sage, dark = hexrgb(0xc2c7b0), hexrgb(0xa0aa8e), hexrgb(0x7d876c)

    def leafcol(c, n):
        up = max(0.0, n.z)
        col = mix(dark, sage, min(1, fbm(c.x * 6, c.y * 6, c.z * 6) * 1.5))
        return mix(col, silver, max(0, up - 0.3) * 1.2)
    leaf = foliage('adacayi_yaprak', blobs, 0.06, [(8, 0.03)], 0.3, leafcol)
    leaves = sprinkle(leaf, 'adacayi_yaprakcik', 1100, 0.06, 0.018,
                      lambda p, d: mix(mix(dark, sage, rng.random()), silver, max(0, d.z) * 0.8 + rng.random() * 0.2), kind='lobe', seed=seed, out=0.4)
    return join([stems, leaf, leaves], 'sagebrush')


# ---------------------------------------------------------------- Tavşan otu
def rabbitbrush(seed=17):
    rng = random.Random(seed)
    bm = bmesh.new()
    cols = []
    stem_a, stem_b = hexrgb(0x7d9466), hexrgb(0x9aae7c)
    tops = []
    for s in range(rng.randint(28, 36)):
        a = rng.uniform(0, 2 * math.pi)
        lean = rng.uniform(0.05, 0.45)
        d = Vector((math.cos(a) * lean, math.sin(a) * lean, 1))
        L = rng.uniform(0.6, 0.95)
        pts = walk(Vector((math.cos(a) * 0.05, math.sin(a) * 0.05, -0.03)), d, L, 4, 0.08, rng, 0.25)
        tint = mix(stem_a, stem_b, rng.random())
        cols += tube(bm, pts, [0.009 * (1 - 0.6 * i / 4) for i in range(5)], 4, lambda t, k, c=tint: c)
        tops.append(pts[-1])
    stems = to_object(bm, 'tavsan_sap', cols)
    blobs = []
    for p in tops:
        for _ in range(rng.randint(3, 5)):
            q = p + Vector((rng.uniform(-0.06, 0.06), rng.uniform(-0.06, 0.06), rng.uniform(-0.03, 0.03)))
            blobs.append((q, rng.uniform(0.04, 0.06)))
    gold, pale, olive = hexrgb(0xd8b23a), hexrgb(0xe9cf6b), hexrgb(0x9a9046)

    def flowercol(c, n):
        col = mix(gold, pale, fbm(c.x * 20, c.y * 20, c.z * 20))
        if n.z < -0.2:
            col = mix(col, olive, 0.6)
        return col
    fl = foliage('tavsan_cicek', [(p, r * 0.7) for p, r in blobs], 0.03, [(40, 0.01)], 0.4, flowercol)
    florets = sprinkle(fl, 'tavsan_cicekcik', 900, 0.025, 0.012,
                       lambda p, d: mix(gold, pale, rng.random()), kind='tuft', seed=seed, out=0.75)
    return join([stems, fl, florets], 'rabbitbrush')


# ---------------------------------------------------------------- Kirpi kaktüsü (claret cup)
def claretcup(seed=19):
    rng = random.Random(seed)
    bm = bmesh.new()
    cols = []
    green, dgreen, spine, petal, petal2, core = hexrgb(0x82a063), hexrgb(0x65804c), hexrgb(0xd9ccb0), hexrgb(0xc8323a), hexrgb(0xe0484a), hexrgb(0x9aa040)
    ribs = 9
    for s in range(rng.randint(7, 11)):
        a = rng.uniform(0, 2 * math.pi)
        rr = rng.uniform(0.0, 0.1)
        base = Vector((math.cos(a) * rr, math.sin(a) * rr, -0.01))
        lean = rng.uniform(0.15, 0.7) * (0.4 + rr * 8)
        d = Vector((math.cos(a) * lean, math.sin(a) * lean, 1)).normalized()
        L = rng.uniform(0.06, 0.16)
        R = rng.uniform(0.028, 0.038)
        segs = 6
        pts = [base + d * (L * i / segs) for i in range(segs + 1)]
        # Kubbe: üstte yarıçap hızla daralır
        # Kubbe: son üç halka yuvarlanarak daralır
        radii = [R * (1.0 if i < segs - 2 else (0.9 if i == segs - 2 else 0.68)) for i in range(segs)] + [R * 0.3]
        sides = ribs * 2
        rings = []
        for i, p in enumerate(pts):
            side = d.cross(Vector((0, 0, 1)) if abs(d.z) < 0.9 else Vector((1, 0, 0))).normalized()
            other = d.cross(side).normalized()
            ring = []
            for k in range(sides):
                ang = 2 * math.pi * k / sides
                rib = 1.0 if k % 2 == 0 else 0.78
                ring.append(bm.verts.new(p + (side * math.cos(ang) + other * math.sin(ang)) * radii[i] * rib))
            rings.append((ring, side, other))
        for i in range(segs):
            for k in range(sides):
                q = (rings[i][0][k], rings[i][0][(k + 1) % sides], rings[i + 1][0][(k + 1) % sides], rings[i + 1][0][k])
                cols.append((bm.faces.new(q), mix(dgreen, green, 0.3 + 0.7 * (k % 2 == 0))))
        cols.append((bm.faces.new(list(reversed(rings[-1][0]))), green))
        # Diken kümeleri: kaburga sırtlarında, ışınsal 3 diken
        for i in range(1, segs):
            for k in range(0, sides, 2):
                ring, side, other = rings[i]
                v = ring[k].co
                out = (v - pts[i]).normalized()
                for m in range(3):
                    sd = (out + side * rng.uniform(-0.7, 0.7) + d * rng.uniform(-0.3, 0.6)).normalized()
                    w = d * 0.0012
                    s1, s2, s3 = bm.verts.new(v - w), bm.verts.new(v + w), bm.verts.new(v + sd * rng.uniform(0.012, 0.022))
                    cols.append((bm.faces.new((s1, s2, s3)), spine))
        # Çiçek: bazı sütunların tepesinde çanak (6 yaprak)
        if rng.random() < 0.6:
            top = pts[-1]
            for pt in range(6):
                ang = 2 * math.pi * pt / 6 + rng.uniform(-0.2, 0.2)
                side, other = rings[-1][1], rings[-1][2]
                dirp = (side * math.cos(ang) + other * math.sin(ang))
                p0 = top + d * 0.005
                p1 = top + d * 0.03 + dirp * 0.015
                p2 = top + d * 0.045 + dirp * 0.03
                w = (d.cross(dirp)).normalized() * 0.009
                v0, v1, v2, v3, v4 = bm.verts.new(p0), bm.verts.new(p1 - w), bm.verts.new(p1 + w), bm.verts.new(p2 - w * 0.6), bm.verts.new(p2 + w * 0.6)
                cols.append((bm.faces.new((v0, v2, v1)), petal))
                cols.append((bm.faces.new((v1, v2, v4, v3)), petal2))
            c0, c1, c2 = bm.verts.new(top + d * 0.02 + Vector((0.005, 0, 0))), bm.verts.new(top + d * 0.02 + Vector((-0.004, 0.004, 0))), bm.verts.new(top + d * 0.02 + Vector((-0.002, -0.005, 0)))
            cols.append((bm.faces.new((c0, c1, c2)), core))
    return to_object(bm, 'claretcup', cols)


# ---------------------------------------------------------------- Kuru öbek otu (Indian ricegrass)
def ricegrass(seed=23):
    rng = random.Random(seed)
    bm = bmesh.new()
    cols = []
    blade_a, blade_b, straw, seed_c = hexrgb(0x9ea472), hexrgb(0xb9b98a), hexrgb(0xcdbf8e), hexrgb(0xe3d9b6)
    for i in range(rng.randint(45, 60)):
        a = rng.uniform(0, 2 * math.pi)
        tilt = rng.uniform(0.1, 0.9)
        d = Vector((math.cos(a) * math.sin(tilt), math.sin(a) * math.sin(tilt), math.cos(tilt)))
        side = Vector((-math.sin(a), math.cos(a), 0))
        L = rng.uniform(0.25, 0.45)
        segs = 4
        tint = mix(blade_a, blade_b, rng.random())
        if rng.random() < 0.3:
            tint = mix(tint, straw, 0.7)
        rows = []
        for s_ in range(segs + 1):
            t = s_ / segs
            p = d * L * t + Vector((0, 0, -0.35 * L * t * t * tilt))
            w = 0.0025 * (1 - t) + 0.0003
            rows.append((bm.verts.new(p - side * w), bm.verts.new(p + side * w)))
        for s_ in range(segs):
            cols.append((bm.faces.new((rows[s_][0], rows[s_][1], rows[s_ + 1][1], rows[s_ + 1][0])), tint))
    # Tohum başları: tel gibi dallanan saplar, uçlarda küçük taneler
    for h in range(rng.randint(6, 9)):
        a = rng.uniform(0, 2 * math.pi)
        d = Vector((math.cos(a) * 0.3, math.sin(a) * 0.3, 1)).normalized()
        stalk = walk(Vector((0, 0, 0)), d, rng.uniform(0.4, 0.55), 4, 0.1, rng, 0.1)
        cols += tube(bm, stalk, [0.0015] * 5, 3, lambda t, k: straw, cap=False)
        top = stalk[-1]
        for b in range(rng.randint(5, 8)):
            bd = (d + Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-0.2, 0.6)))).normalized()
            br = walk(top - d * rng.uniform(0, 0.08), bd, rng.uniform(0.05, 0.1), 2, 0.4, rng, -0.1)
            cols += tube(bm, br, [0.0009] * 3, 3, lambda t, k: straw, cap=False)
            g = br[-1]
            g0, g1, g2 = bm.verts.new(g), bm.verts.new(g + Vector((0.004, 0, -0.003))), bm.verts.new(g + Vector((0, 0.004, -0.003)))
            cols.append((bm.faces.new((g0, g1, g2)), seed_c))
    return to_object(bm, 'ricegrass', cols)

# ---------------------------------------------------------------- Ağaç cholla (Cylindropuntia imbricata)
def cholla(seed=29, tall=True, teddy=False):
    """Boğum boğum dallanan ağaç kaktüs. Gövde ve bütün kollar tek kaynaşık yüzey (iskelet boyunca metatop zinciri): kollar
    gövdeden yumuşakça çıkar. Yüzey yumrulu (tüberkül: yüksek frekanslı kabarma), renk dipte gri-kahve odundan yukarıda
    yeşile kademeli geçer; yumru tepeleri açık. Diken kümeleri yüzeye serpilir, uçlarda sarı meyveler.
    tall: ~2,5 m ağaç; değilse ~1,3 m çalımsı."""
    rng = random.Random(seed)
    balls = []
    tips = []

    def chain(pts, r0, r1):
        # Nokta dizisi boyunca sık metatop (kapsül gibi kaynaşır)
        for i in range(len(pts) - 1):
            a, b = pts[i], pts[i + 1]
            n = max(2, int((b - a).length / (min(r0, r1) * 0.6)))
            for k in range(n):
                t = (i + k / n) / (len(pts) - 1)
                balls.append((a.lerp(b, k / n), r0 + (r1 - r0) * t))

    def grow(p, d, depth, R):
        L = rng.uniform(0.2, 0.3)
        pts = walk(p, d, L, 4, 0.12, rng, 0.05)
        chain(pts, R, R * 0.92)
        end = pts[-1]
        if depth == 0:
            tips.append((end, d))
            return
        for _ in range(rng.randint(2, 3) if depth > 1 else rng.randint(1, 3)):
            a = rng.uniform(0, 2 * math.pi)
            nd = (d * 0.5 + Vector((math.cos(a), math.sin(a), 0.0)) * rng.uniform(0.4, 0.9) + Vector((0, 0, 0.55))).normalized()
            grow(end - d * 0.03, nd, depth - 1, R * 0.95)

    h = rng.uniform(0.75, 1.0) if tall else rng.uniform(0.15, 0.25)
    trunk = walk(Vector((0, 0, -0.06)), Vector((rng.uniform(-0.1, 0.1), rng.uniform(-0.1, 0.1), 1)), h, 6, 0.08, rng, 0.05)
    chain(trunk, 0.11 if tall else 0.07, 0.08 if tall else 0.06)
    # Kollar gövdenin üst yarısında farklı yüksekliklerden
    for b in range(rng.randint(4, 6) if tall else rng.randint(4, 6)):
        a = 2 * math.pi * b / 5 + rng.uniform(-0.5, 0.5)
        d = Vector((math.cos(a) * 0.7, math.sin(a) * 0.7, 1)).normalized()
        at = trunk[rng.randint(len(trunk) // 2, len(trunk) - 1)]
        grow(at, d, 3 if tall else 2, 0.058)
    H = max(p.z for p, _ in balls)
    wood_a, wood_b = (hexrgb(0x4a4038), hexrgb(0x2f2a26)) if teddy else (hexrgb(0x857767), hexrgb(0x6f6355))
    green, light, dark = (hexrgb(0xa7b98a), hexrgb(0xc5d1a5), hexrgb(0x86996c)) if teddy else (hexrgb(0x86a26a), hexrgb(0xa9bf88), hexrgb(0x667f50))

    def col(c, n):
        # Dipte odun, yukarı doğru kademeli yeşil; yumru tepesi (yüksek frekanslı gürültü) açık, oyuklar koyu
        g = min(1.0, max(0.0, (c.z - H * 0.18) / (H * 0.3))) if tall else min(1.0, max(0.0, (c.z - 0.05) / 0.15))
        bump = fbm(c.x * 38, c.y * 38, c.z * 38)
        top = mix(dark, mix(green, light, bump), 0.5 + 0.5 * bump)
        wood = mix(wood_b, wood_a, fbm(c.x * 20, c.y * 20, c.z * 6))
        return mix(wood, top, g)
    body = foliage('cholla_govde', balls, 0.018, [(38, 0.012), (90, 0.004)], 0.13, col)
    bm = bmesh.new()
    cols = []
    fruit = hexrgb(0xd6b84a)
    for p, d in tips:
        if rng.random() < 0.3:
            for m in range(rng.randint(1, 3)):
                q = p - d * 0.02 + Vector((rng.uniform(-0.025, 0.025), rng.uniform(-0.025, 0.025), 0.0))
                cols += tube(bm, [q, q + Vector((0, 0, 0.022)), q + Vector((0, 0, 0.04))], [0.016, 0.02, 0.006], 7, lambda t, k: fruit)
    fr = to_object(bm, 'cholla_meyve', cols)
    if teddy:
        # Oyuncak ayı: altın sarısı, gövdeyi örten sık ve uzun dikenler (arkadan ışıkta parlar)
        spines = sprinkle(body, 'teddy_diken', 6000, 0.055, 0.003, lambda p, d: mix(hexrgb(0xf2e4b6), hexrgb(0xdcc184), rng.random()), kind='leaf', seed=seed, out=0.92)
        return join([body, fr, spines], 'teddybear')
    spines = sprinkle(body, 'cholla_diken', 1700, 0.022, 0.0015, lambda p, d: mix(hexrgb(0xe6dcc0), hexrgb(0xc9b98f), rng.random()), kind='tuft', seed=seed, out=0.7)
    return join([body, fr, spines], 'cholla' if tall else 'chollab')


# ---------------------------------------------------------------- Saguaro (Carnegiea gigantea)
def saguaro(seed=37):
    """Oluklu (16 kaburga) dev sütun kaktüs: tepesi yuvarlak, gövdenin ortasından yana çıkıp yukarı kıvrılan 1–4 kol;
    kaburga sırtları açık, oluklar koyu; dipte yaşlı, gri-kahve kabuklaşmış gövde; kaburgalarda diken kümeleri."""
    rng = random.Random(seed)
    bm = bmesh.new()
    cols = []
    green, crest, groove, old = hexrgb(0x97aa6c), hexrgb(0xb8c78f), hexrgb(0x76895a), hexrgb(0x9a9078)
    H = rng.uniform(7.0, 9.0)

    def ribbed(pts, R, ribs, base_old):
        n = len(pts)
        sides = ribs * 2
        rings = []
        prev = None
        for i, p in enumerate(pts):
            t = (pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]).normalized()
            if prev is None:
                up = Vector((0, 0, 1)) if abs(t.z) < 0.9 else Vector((1, 0, 0))
                side = t.cross(up).normalized()
            else:
                side = (prev - t * prev.dot(t)).normalized()
            prev = side
            other = t.cross(side).normalized()
            # Kubbe: son halkalar yuvarlanarak kapanır
            k = (n - 1 - i)
            dome = 1.0 if k > 2 else (0.92 if k == 2 else (0.7 if k == 1 else 0.25))
            ring = []
            for j in range(sides):
                a = 2 * math.pi * j / sides
                rib = 1.0 if j % 2 == 0 else 0.86
                ring.append(bm.verts.new(p + (side * math.cos(a) + other * math.sin(a)) * R[i] * dome * rib))
            rings.append(ring)
        for i in range(n - 1):
            for j in range(sides):
                q = (rings[i][j], rings[i][(j + 1) % sides], rings[i + 1][(j + 1) % sides], rings[i + 1][j])
                z = (pts[i].z) / H
                c = mix(groove, crest, 1.0 if j % 2 == 0 else 0.0)
                c = mix(c, green, 0.4)
                if base_old:
                    c = mix(old, c, min(1.0, max(0.0, (z - 0.04) / 0.12)))
                cols.append((bm.faces.new(q), c))
        cols.append((bm.faces.new(list(reversed(rings[-1]))), crest))

    segs = 14
    lean = Vector((rng.uniform(-0.04, 0.04), rng.uniform(-0.04, 0.04), 1)).normalized()
    pts = [Vector((0, 0, -0.1)) + lean * (H * i / segs) for i in range(segs + 1)]
    R0 = rng.uniform(0.3, 0.36)
    R = [R0 * (0.92 + 0.08 * math.sin(math.pi * i / segs)) for i in range(segs + 1)]
    ribbed(pts, R, 16, True)
    # Kollar
    for a_i in range(rng.randint(2, 4)):
        ang = rng.uniform(0, 2 * math.pi)
        hz = rng.uniform(0.38, 0.62) * H
        out = Vector((math.cos(ang), math.sin(ang), 0))
        start = Vector((0, 0, hz)) + out * R0 * 0.3
        ap = [start]
        horiz = rng.uniform(0.55, 0.85)
        rise = rng.uniform(2.0, 3.4)
        for k in range(1, 12):
            t = k / 11
            # Önce yana, sonra dirsekle yukarı
            bend = min(1.0, t * 2.2)
            pnt = start + out * horiz * math.sin(bend * math.pi / 2) + Vector((0, 0, rise * max(0.0, (t - 0.25) / 0.75) ** 1.1 - 0.12 * math.sin(bend * math.pi)))
            ap.append(pnt)
        Ra = rng.uniform(0.2, 0.25)
        ribbed(ap, [Ra] * len(ap), 14, False)
    body = to_object(bm, 'saguaro_govde', cols)
    spines = sprinkle(body, 'saguaro_diken', 2600, 0.035, 0.0018, lambda p, d: mix(hexrgb(0xd8d0bc), hexrgb(0xa89a7c), rng.random()), kind='tuft', seed=seed, out=0.85)
    return join([body, spines], 'saguaro')


# ---------------------------------------------------------------- Kreozot çalısı (Larrea tridentata)
def creosote(seed=41):
    """Dipten yelpaze gibi açılan onlarca ince gri sap; üst kısımlarında seyrek, zeytin yeşili küçük yaprak öbekleri (arası açık,
    hafif ve havadar)."""
    rng = random.Random(seed)
    bm = bmesh.new()
    cols = []
    stem_a, stem_b = hexrgb(0x6e6658), hexrgb(0x8f8676)
    segs_all = []
    for i in range(rng.randint(26, 34)):
        a = rng.uniform(0, 2 * math.pi)
        lean = rng.uniform(0.35, 0.95)
        d = Vector((math.cos(a) * lean, math.sin(a) * lean, 1)).normalized()
        L = rng.uniform(1.0, 1.6)
        pts = walk(Vector((math.cos(a) * 0.05, math.sin(a) * 0.05, -0.03)), d, L, 5, 0.12, rng, 0.06)
        cols += tube(bm, pts, [0.012 * (1 - 0.6 * k / 5) for k in range(6)], 4, lambda t, k: mix(stem_a, stem_b, t))
        segs_all.append(pts)
        if rng.random() < 0.6:
            j = rng.randint(2, 4)
            bd = (d + Vector((rng.uniform(-0.8, 0.8), rng.uniform(-0.8, 0.8), 0.3))).normalized()
            bp = walk(pts[j], bd, rng.uniform(0.3, 0.5), 3, 0.2, rng, 0.1)
            cols += tube(bm, bp, [0.007, 0.006, 0.005, 0.003], 4, lambda t, k: stem_b)
            segs_all.append(bp)
    stems = to_object(bm, 'kreozot_sap', cols)
    blobs = []
    for pts in segs_all:
        for _ in range(rng.randint(6, 9)):
            p = along(pts[len(pts) // 3:], rng)
            blobs.append((p + Vector((rng.uniform(-0.05, 0.05), rng.uniform(-0.05, 0.05), rng.uniform(-0.03, 0.05))), rng.uniform(0.05, 0.08)))
    olive, olive2, dry = hexrgb(0x6f7d3e), hexrgb(0x8c9a52), hexrgb(0x9a8f5e)
    core = foliage('kreozot_kitle', blobs, 0.035, [(25, 0.02)], 0.35, lambda c, n: mix(olive, olive2, fbm(c.x * 6, c.y * 6, c.z * 6)))
    leaves = sprinkle(core, 'kreozot_yaprak', 3200, 0.055, 0.015, lambda p, d: mix(mix(olive, olive2, rng.random()), dry, 0.15 * rng.random()), kind='lobe', seed=seed, out=0.4)
    return join([stems, core, leaves], 'creosote')


# ---------------------------------------------------------------- Palo verde (Parkinsonia microphylla)
def paloverde(seed=43):
    """Yeşil kabuklu, alçak ve geniş yayılan ağaç: kısa gövde 3–4 ana kola ayrılır, onlar da ince dallara; dalların üstünde
    küçük yapraklar ve yer yer sarı çiçek benekleri (kitle yok, taç seyrek ve ince)."""
    rng = random.Random(seed)
    bm = bmesh.new()
    cols = []
    bark_a, bark_b = hexrgb(0x8ea35e), hexrgb(0xa7b874)
    twigs = []

    def bark(t, k):
        return mix(bark_a, bark_b, 0.5 + 0.5 * math.sin(k * 20 + t * 6))

    def branch(p, d, L, r, depth):
        pts = walk(p, d, L, 4, 0.22, rng, 0.06)
        cols.extend(tube(bm, pts, [r * (1 - 0.45 * i / 4) for i in range(5)], 7 if depth > 2 else 5, bark))
        if depth == 0:
            twigs.append(pts)
            return
        for _ in range(rng.randint(3, 4)):
            a = rng.uniform(0, 2 * math.pi)
            nd = (d + Vector((math.cos(a), math.sin(a), rng.uniform(-0.1, 0.5))) * 0.8).normalized()
            branch(along(pts[1:], rng), nd, L * rng.uniform(0.55, 0.75), r * 0.55, depth - 1)
        twigs.append(pts)

    trunk_h = rng.uniform(0.6, 1.0)
    base = walk(Vector((0, 0, -0.1)), Vector((rng.uniform(-0.2, 0.2), rng.uniform(-0.2, 0.2), 1)), trunk_h, 3, 0.1, rng, 0.0)
    cols += tube(bm, base, [0.16, 0.15, 0.14, 0.13], 9, bark)
    for b in range(rng.randint(3, 4)):
        a = 2 * math.pi * b / 4 + rng.uniform(-0.4, 0.4)
        d = Vector((math.cos(a) * 1.1, math.sin(a) * 1.1, 0.9)).normalized()
        branch(base[-1], d, rng.uniform(1.6, 2.2), 0.1, 3)
    wood = to_object(bm, 'paloverde_dal', cols)
    # Yaprak ve çiçekler ince dallara serpilir
    leaf_a, leaf_b, flower = hexrgb(0x9cb465), hexrgb(0x7f9a4e), hexrgb(0xe8d34a)
    bmt = bmesh.new()
    tc = []
    for pts in twigs:
        tc += tube(bmt, pts, [0.06] * len(pts), 4, lambda t, k: leaf_a, cap=False)
    base_t = to_object(bmt, 'paloverde_tasiyici', tc)
    leaves = sprinkle(base_t, 'paloverde_yaprak', 5200, 0.1, 0.022, lambda p, d: mix(leaf_a, leaf_b, rng.random()), kind='leaf', seed=seed, out=0.3)
    flowers = sprinkle(base_t, 'paloverde_cicek', 500, 0.025, 0.01, lambda p, d: flower, kind='tuft', seed=seed + 1, out=0.6)
    old = base_t.data
    bpy.data.objects.remove(base_t)
    bpy.data.meshes.remove(old)
    return join([wood, leaves, flowers], 'paloverde')


# ---------------------------------------------------------------- Brittlebush (Encelia farinosa)
def brittlebush(seed=47):
    """Gümüşi gri, küçük yapraklı kubbe çalı; üstünde ince saplarla yükselen sarı papatya çiçekleri."""
    rng = random.Random(seed)
    blobs = []
    for _ in range(46):
        a = rng.uniform(0, 2 * math.pi)
        e = rng.uniform(0.1, 1.3)
        r = rng.uniform(0.0, 0.38)
        blobs.append((Vector((math.cos(a) * r, math.sin(a) * r, 0.12 + math.sin(e) * 0.28 * (1 - r))), rng.uniform(0.09, 0.14)))
    silver, sage = hexrgb(0xd2d6c4), hexrgb(0xb0b89f)
    core = foliage('brittle_kitle', blobs, 0.04, [(14, 0.03)], 0.3, lambda c, n: mix(sage, silver, max(0.0, n.z)))
    leaves = sprinkle(core, 'brittle_yaprak', 1600, 0.05, 0.02, lambda p, d: mix(sage, silver, rng.random()), kind='lobe', seed=seed, out=0.5)
    bm = bmesh.new()
    cols = []
    heads = []
    for i in range(rng.randint(34, 48)):
        a = rng.uniform(0, 2 * math.pi)
        r = rng.uniform(0.0, 0.33)
        p0 = Vector((math.cos(a) * r, math.sin(a) * r, 0.28))
        d = Vector((math.cos(a) * r, math.sin(a) * r, 1)).normalized()
        pts = walk(p0, d, rng.uniform(0.22, 0.36), 3, 0.1, rng, 0.2)
        cols += tube(bm, pts, [0.004] * 4, 3, lambda t, k: hexrgb(0x9aa184), cap=False)
        heads.append(pts[-1])
    stalks = to_object(bm, 'brittle_sap', cols)
    fb = foliage('brittle_cicek', [(h, 0.035) for h in heads], 0.012, [], 1.0, lambda c, n: hexrgb(0xf0c93a))
    petals = sprinkle(fb, 'brittle_tac', 700, 0.02, 0.008, lambda p, d: mix(hexrgb(0xf3d04a), hexrgb(0xe9b52c), rng.random()), kind='tuft', seed=seed, out=0.9)
    return join([core, leaves, stalks, fb, petals], 'brittlebush')


# ---------------------------------------------------------------- Yapraklı ağaçlar (bütün haritalar; agac.glb)
# 2026-12-01, kullanıcı: "normal ağaçlar basit şekillerin birleşimi". Gövde kökte genişler (kök ayakları), kollara ayrılır, kollar
# iki üç kez dallanır; yaprak dal uçlarında ayrı öbekler hâlinde (öbekler arasından dallar görünür), öbek yüzeyine binlerce yaprak
# serpilir (dış çizgi top gibi değil, yaprak yaprak). Renk açık nötr yeşil: oyun örnek rengiyle ağaçtan ağaca tonlar.
TREE_SHAPES = {
    # gövde boyu, gövde yarıçapı, kol sayısı, kol eğimi (yataydan), kol boyu, derinlik, öbek yarıçapı, merkez lider, yaprak tonları
    'mese': dict(trunk=2.0, r=0.42, limbs=5, rise=0.7, limb=4.2, depth=3, blob=1.15, leader=False,
                 leaf=(0x3f6a2c, 0x5b8a3a, 0x86ad55)),
    'ihlamur': dict(trunk=2.2, r=0.34, limbs=10, rise=0.8, limb=3.0, depth=2, blob=0.95, leader=True,
                    leaf=(0x4a7a30, 0x65963f, 0x93bb5c)),
    'karaagac': dict(trunk=2.4, r=0.36, limbs=4, rise=1.2, limb=4.2, depth=3, blob=1.1, leader=False,
                     leaf=(0x46722e, 0x5f8f3c, 0x8fb45a)),
}


AUX = {}


def broadleaf(kind, seed):
    S = TREE_SHAPES[kind]
    rng = random.Random(seed)
    bm = bmesh.new()
    cols = []
    bark_a, bark_b, bark_c = hexrgb(0x66625c), hexrgb(0x827d75), hexrgb(0x403c38)

    def bark(t, k):
        # Boyuna yarıklı kabuk: koyu oluklar arasında açık sırtlar
        ridge = 0.5 + 0.5 * math.sin(k * 2 * math.pi * 9 + t * 3)
        return mix(bark_c, mix(bark_a, bark_b, rng.random() * 0.6), ridge ** 0.6)

    tips = []
    mids = []
    # Uzak kopyalar için ayrıca: yalnız gövde ve kalın kollar, az yüzlü (seyreltme yaprakları yok edip dalları bırakıyordu)
    bm_lo = bmesh.new()
    cols_lo = []
    bm_far = bmesh.new()
    cols_far = []

    def branch(p, d, L, r, depth):
        # Taç içinde kalan ince dallar az yüzlü (dal üçgeni yaprağınkini geçiyordu)
        segs = 4 if depth >= 2 else 3
        pts = walk(p, d, L, segs, 0.16, rng, 0.05)
        cols.extend(tube(bm, pts, [r * (1 - 0.55 * i / segs) for i in range(segs + 1)], 7 if depth >= 3 else 5 if depth == 2 else 4 if depth == 1 else 3,
                         bark, fiber=0.04 if depth >= 2 else 0.0, cap=depth >= 2))
        if depth >= S['depth']:
            cols_lo.extend(tube(bm_lo, [pts[0], pts[-1]], [r, r * 0.5], 4, lambda t, k: bark_a, cap=False))
        if depth == 0:
            tips.append(pts)
            return
        if depth == 1 or (depth == 2 and rng.random() < 0.35):
            mids.append(pts)
        n = rng.randint(2, 3)
        for c in range(n):
            a = rng.uniform(0, 2 * math.pi)
            side = Vector((math.cos(a), math.sin(a), rng.uniform(0.1, 0.7)))
            nd = (d * 0.9 + side * 0.75).normalized()
            q = along(pts[2:], rng)
            branch(q, nd, L * rng.uniform(0.5, 0.68), r * 0.58, depth - 1)
        # Dalın kendi ucu da sürer
        branch(pts[-1], (d + Vector((rng.uniform(-0.3, 0.3), rng.uniform(-0.3, 0.3), 0.2))).normalized(),
               L * rng.uniform(0.45, 0.6), r * 0.5, depth - 1)

    # Gövde ve kök ayakları
    th = S['trunk'] * rng.uniform(0.9, 1.1)
    trunk = walk(Vector((0, 0, -0.2)), Vector((rng.uniform(-0.08, 0.08), rng.uniform(-0.08, 0.08), 1)), th, 5, 0.05, rng, 0.0)
    rr = S['r']
    cols += tube(bm, trunk, [rr * 1.45, rr * 1.1, rr, rr * 0.95, rr * 0.9, rr * 0.86], 12, bark, fiber=0.08)
    for bmx, cx in ((bm_lo, cols_lo), (bm_far, cols_far)):
        cx.extend(tube(bmx, [trunk[0], trunk[2], trunk[-1]], [rr * 1.3, rr, rr * 0.86], 6 if bmx is bm_lo else 4, lambda t, k: bark_a, cap=False))
    for k in range(5):
        a = 2 * math.pi * k / 5 + rng.uniform(-0.3, 0.3)
        rp = [Vector((math.cos(a) * rr * 0.3, math.sin(a) * rr * 0.3, 0.55)), Vector((math.cos(a) * rr * 1.2, math.sin(a) * rr * 1.2, 0.05)),
              Vector((math.cos(a) * rr * 2.0, math.sin(a) * rr * 2.0, -0.25))]
        cols += tube(bm, rp, [rr * 0.45, rr * 0.3, rr * 0.12], 6, bark)
    top = trunk[-1]
    if S['leader']:
        # Merkez lider: gövde tepeye kadar sürer, kollar boyunca kat kat çıkar
        lead = walk(top, Vector((0, 0, 1)), S['limb'] * 2.0, 6, 0.06, rng, 0.05)
        cols += tube(bm, lead, [rr * 0.86 * (1 - 0.8 * i / 6) for i in range(7)], 10, bark, fiber=0.05)
        cols_lo.extend(tube(bm_lo, [lead[0], lead[3], lead[6]], [rr * 0.86, rr * 0.5, rr * 0.2], 4, lambda t, k: bark_a, cap=False))
        tips.append(lead[-3:])
        for b in range(S['limbs']):
            a = b * 2.4 + rng.uniform(-0.3, 0.3)
            q = lead[min(6, 1 + b * 5 // S['limbs'])]
            d = Vector((math.cos(a), math.sin(a), S['rise'] * rng.uniform(0.7, 1.2))).normalized()
            branch(q, d, S['limb'] * rng.uniform(0.75, 1.05) * (1 - 0.35 * b / S['limbs']), rr * 0.42, S['depth'])
    else:
        for b in range(S['limbs']):
            a = 2 * math.pi * b / S['limbs'] + rng.uniform(-0.35, 0.35)
            d = Vector((math.cos(a), math.sin(a), S['rise'] * rng.uniform(0.75, 1.25))).normalized()
            q = trunk[-1] if b % 2 == 0 else trunk[-2].lerp(trunk[-1], 0.5)
            branch(q, d, S['limb'] * rng.uniform(0.8, 1.1), rr * 0.6, S['depth'])
    wood = to_object(bm, kind + '_dal', cols)
    # Yaprak öbekleri: her uç dalın son yarısında birkaç top; aralarından dallar görünür
    blobs = []
    for pts in tips:
        for _ in range(rng.randint(5, 7)):
            p = along(pts[len(pts) // 4:], rng)
            blobs.append((p + Vector((rng.uniform(-0.5, 0.5), rng.uniform(-0.5, 0.5), rng.uniform(-0.1, 0.5))),
                          S['blob'] * rng.uniform(0.65, 1.05)))
    # Taç içini dolduran öbekler (orta dallarda): taç kopuk toplar değil, yer yer boşluklu dolgun kitle; aşağı da sarkar
    for pts in mids:
        for _ in range(rng.randint(1, 2)):
            p = along(pts[len(pts) // 3:], rng)
            blobs.append((p + Vector((rng.uniform(-0.4, 0.4), rng.uniform(-0.4, 0.4), rng.uniform(-0.4, 0.5))),
                          S['blob'] * rng.uniform(0.85, 1.2)))
    dark, mid, light = (hexrgb(h) for h in S['leaf'])

    def leafcol(c, n):
        up = max(0.0, n.z)
        col = mix(dark, mid, min(1, fbm(c.x * 0.6, c.y * 0.6, c.z * 0.6) * 1.5))
        col = mix(col, light, max(0, up - 0.35) * 0.9)
        # Öbeğin alt yüzü gölgede; kitle iç yapraklar gibi koyu (üstteki serpme yapraklar seçilsin)
        col = mix(col, dark, max(0.0, -n.z) * 0.5)
        return mix(col, dark, 0.35)
    leaf = foliage(kind + '_kitle', blobs, 0.4, [(0.7, 0.6), (2.4, 0.3), (6.0, 0.14)], 0.22, leafcol)
    print(kind, 'kitle', tri_count(leaf), 'dal', tri_count(wood))
    # Uzak kopyaların kitlesi: serpme yaprakların payı kadar şişkin, iç gölge koyuluğu yok (yaprak rengi kitlenin kendisinde)
    def leafcol_lo(c, n):
        col = mix(dark, mid, min(1, fbm(c.x * 0.6, c.y * 0.6, c.z * 0.6) * 1.5))
        col = mix(col, light, max(0, n.z - 0.2) * 0.6)
        return mix(col, dark, max(0.0, -n.z) * 0.5 + 0.32)
    big = [(p, r * 1.15) for p, r in blobs]
    m_lo = foliage(kind + '_lokitle', big, 0.42, [(0.7, 0.6), (2.4, 0.3)], 1.0, leafcol_lo)
    m_far = foliage(kind + '_farkitle', big, 0.42, [(0.7, 0.6)], 1.0, leafcol_lo)
    decimate(m_lo, min(1.0, 1300 / max(1, tri_count(m_lo))))
    decimate(m_far, min(1.0, 120 / max(1, tri_count(m_far))))
    AUX[kind] = (join([to_object(bm_lo, kind + '_lodal', cols_lo), m_lo], kind + 'lod'),
                 join([to_object(bm_far, kind + '_fardal', cols_far), m_far], kind + 'far'))
    leaves = sprinkle(leaf, kind + '_yaprak', 4400, 0.26, 0.13,
                      lambda p, d: mix(mix(dark, mid, rng.random()), light, max(0.0, d.z) * 0.35 * rng.random()),
                      kind='lobe', seed=seed, out=0.4)
    small = sprinkle(leaf, kind + '_yaprak2', 2000, 0.2, 0.09,
                     lambda p, d: mix(dark, mid, 0.3 + rng.random() * 0.6), kind='leaf', seed=seed + 1, out=0.5)
    return join([wood, leaf, leaves, small], kind)


def spruce(kind='ladin', seed=79):
    """Ladin (Picea abies): düz, tepeye kadar inceleyen gövde; kat kat dal halkaları, aşağıdakiler uzun ve sarkık, uçları hafifçe
    kalkık; dallar boyunca iğne kitlesi ve üstüne iğne demetleri; tepede sivri sürgün. Koyu mavimsi yeşil."""
    rng = random.Random(seed)
    bm = bmesh.new()
    cols = []
    bark_a, bark_c = hexrgb(0x5e4c40), hexrgb(0x3c302a)
    H = 16.0
    trunk = walk(Vector((0, 0, -0.2)), Vector((0, 0, 1)), H, 8, 0.015, rng, 0.0)
    rr = 0.34
    bark = lambda t, k: mix(bark_c, bark_a, 0.5 + 0.5 * math.sin(k * 40 + t * 20))
    cols += tube(bm, trunk, [rr * (1.35 if i == 0 else 1 - 0.95 * i / 8) for i in range(9)], 8, bark, fiber=0.06)
    bm_lo = bmesh.new()
    cols_lo = []
    bm_far = bmesh.new()
    cols_far = []
    for bmx, cx in ((bm_lo, cols_lo), (bm_far, cols_far)):
        cx.extend(tube(bmx, [trunk[0], trunk[4], trunk[8]], [rr * 1.2, rr * 0.5, rr * 0.05], 5 if bmx is bm_lo else 4, lambda t, k: bark_a, cap=False))
    blobs = []
    z0 = 1.6
    k = 0
    z = z0
    while z < H - 0.6:
        f = (z - z0) / (H - z0)
        L = 0.35 + 3.6 * (1 - f) ** 1.05
        n = rng.randint(5, 7)
        ph = rng.uniform(0, 6.3)
        for b in range(n):
            a = ph + 2 * math.pi * b / n + rng.uniform(-0.25, 0.25)
            droop = -0.35 + 0.5 * f
            d = Vector((math.cos(a), math.sin(a), droop)).normalized()
            pts = walk(Vector((0, 0, z)), d, L, 3, 0.1, rng, 0.0)
            # Uç hafifçe kalkar
            pts[-1].z += L * 0.12
            cols += tube(bm, pts, [0.06 * (1 - f * 0.6), 0.04, 0.025, 0.012], 4, bark, cap=False)
            # Dal boyunca sık ve iri toplar: kitle dal dal birleşir (seyrek toplar adacıklara bölünüp siliniyordu)
            for j in range(max(2, int(L / 0.3))):
                q = along(pts[1:], rng)
                blobs.append((q + Vector((0, 0, 0.1)), rng.uniform(0.5, 0.66) * (0.8 + 0.35 * (1 - f))))
        k += 1
        z += rng.uniform(0.42, 0.6)
    # Tepe sürgünü
    for j in range(4):
        blobs.append((Vector((0, 0, H - 1.2 + j * 0.35)), 0.3 - j * 0.05))
    blobs.append((Vector((0, 0, z0 * 0.8)), 0.4))
    wood = to_object(bm, kind + '_dal', cols)
    dark, mid, light = hexrgb(0x263f2c), hexrgb(0x35553a), hexrgb(0x557552)

    def leafcol(c, n):
        col = mix(dark, mid, min(1, fbm(c.x * 0.9, c.y * 0.9, c.z * 0.9) * 1.4))
        col = mix(col, light, max(0, n.z - 0.3) * 0.7)
        return mix(col, dark, max(0.0, -n.z) * 0.6 + 0.25)
    leaf = foliage(kind + '_kitle', blobs, 0.2, [(1.4, 0.22), (4.0, 0.12), (9.0, 0.08)], 0.2, leafcol)
    print(kind, 'kitle', tri_count(leaf), 'dal', tri_count(wood))

    def leafcol_lo(c, n):
        col = mix(dark, mid, min(1, fbm(c.x * 0.9, c.y * 0.9, c.z * 0.9) * 1.4))
        col = mix(col, light, max(0, n.z - 0.2) * 0.5)
        return mix(col, dark, max(0.0, -n.z) * 0.5 + 0.2)
    big = [(p, r * 1.18) for p, r in blobs]
    m_lo = foliage(kind + '_lokitle', big, 0.3, [(1.4, 0.25)], 1.0, leafcol_lo)
    m_far = foliage(kind + '_farkitle', big, 0.36, [], 1.0, leafcol_lo)
    decimate(m_lo, min(1.0, 1200 / max(1, tri_count(m_lo))))
    decimate(m_far, min(1.0, 110 / max(1, tri_count(m_far))))
    AUX[kind] = (join([to_object(bm_lo, kind + '_lodal', cols_lo), m_lo], kind + 'lod'),
                 join([to_object(bm_far, kind + '_fardal', cols_far), m_far], kind + 'far'))
    needles = sprinkle(leaf, kind + '_igne', 5600, 0.3, 0.012,
                       lambda p, d: mix(mix(dark, mid, rng.random()), light, max(0.0, d.z) * 0.6 * rng.random()),
                       kind='tuft', seed=seed, out=0.35)
    return join([wood, leaf, needles], kind)


def join(objs, name):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
    ob = bpy.context.view_layer.objects.active
    ob.name = name
    ob.data.name = name
    ob.select_set(False)
    return ob


# ---------------------------------------------------------------- ana akış
SPECIES = {
    'juniper': (juniper, 0.15), 'pinyon': (pinyon, 0.18), 'sagebrush': (sagebrush, 0.16), 'rabbitbrush': (rabbitbrush, 0.16),
    'opuntia': (opuntia, 0.17), 'claretcup': (claretcup, 0.17), 'yucca': (yucca, 0.25), 'ricegrass': (ricegrass, 0.15),
    'cholla': (lambda: cholla(29, True), 0.15), 'chollab': (lambda: cholla(31, False), 0.17),
    'teddybear': (lambda: cholla(53, False, True), 0.12), 'saguaro': (saguaro, 0.12), 'creosote': (creosote, 0.15),
    'paloverde': (paloverde, 0.12), 'brittlebush': (brittlebush, 0.15),
}
# Yapraklı ağaçlar ayrı dosyada (agac.glb; bütün haritalar): `-- <çıktı> agac` ile
TREES = {
    'mese': (lambda: broadleaf('mese', 61), 0.1), 'ihlamur': (lambda: broadleaf('ihlamur', 67), 0.1),
    'karaagac': (lambda: broadleaf('karaagac', 71), 0.1), 'ladin': (spruce, 0.1),
}
SET = 'agac' if 'agac' in ONLY else 'bitki'
if SET == 'agac':
    ONLY.discard('agac')
    SPECIES = TREES
# Uzak katman (desertFlora.ts tall): kilometrelerce görünen uzun bitkiler; hedef üçgen
FAR_KINDS = {'saguaro': 140, 'paloverde': 160, 'juniper': 140, 'pinyon': 140, 'cholla': 90, 'creosote': 150, 'brittlebush': 120,
             'ricegrass': 60, 'teddybear': 100, 'sagebrush': 120, 'rabbitbrush': 100, 'opuntia': 100, 'chollab': 100, 'yucca': 80,
             'claretcup': 60, 'mese': 260, 'ihlamur': 260, 'karaagac': 260}
clear()
built = []
built_far = []
info = {}
for name, (fn, lod) in SPECIES.items():
    if ONLY and name not in ONLY:
        continue
    ob = fn()
    bpy.context.view_layer.update()
    # Taban yerde: en alt köşe z = 0 (toprağa biraz gömülü)
    zmin = min(v.co.z for v in ob.data.vertices)
    for v in ob.data.vertices:
        v.co.z -= zmin + (0.12 if name in ('juniper', 'pinyon') else 0.2 if name in TREES else 0.02)
    ob.data.update()
    smooth_colors(ob, jitter=0.12, scale=6.0 / max(0.3, ob.dimensions.z))
    bake_ao(ob, dist=max(0.15, ob.dimensions.z * 0.35))
    smooth(ob)
    if name in AUX:
        # Ağaç: uzak kopyalar ayrı kurulu (kalın kollar + yaprak kitlesi), aynı kaydırma
        lo, fa = AUX[name]
        for o in (lo, fa):
            for v in o.data.vertices:
                v.co.z -= zmin + 0.2
            o.data.update()
            smooth_colors(o, jitter=0.12, scale=6.0 / max(0.3, ob.dimensions.z))
            bake_ao(o, dist=max(0.15, ob.dimensions.z * 0.35))
            smooth(o)
            # Pürüzsüz kitle tam modelin yaprak yaprak tacından açık görünüyordu (iç gölgesi yok): koyulaştır
            col = o.data.color_attributes['Col']
            for c in col.data:
                v = c.color
                c.color = (v[0] * 0.8, v[1] * 0.8, v[2] * 0.8, 1.0)
        built_far.append(fa)
        dims = ob.dimensions
        info[name] = {'ucgen': tri_count(ob), 'lod': tri_count(lo), 'far': tri_count(fa), 'boy': [round(dims.x, 2), round(dims.y, 2), round(dims.z, 2)]}
        print(name, info[name])
        built.append((ob, lo))
        continue
    # Uzak görünüş: seyrek kopya
    lo = ob.copy()
    lo.data = ob.data.copy()
    lo.name = name + 'lod'
    bpy.context.scene.collection.objects.link(lo)
    decimate(lo, lod)
    if name in FAR_KINDS:
        fa = ob.copy()
        fa.data = ob.data.copy()
        fa.name = name + 'far'
        bpy.context.scene.collection.objects.link(fa)
        decimate(fa, min(1.0, FAR_KINDS[name] / max(1, tri_count(ob))))
        built_far.append(fa)
    dims = ob.dimensions
    info[name] = {'ucgen': tri_count(ob), 'lod': tri_count(lo), 'boy': [round(dims.x, 2), round(dims.y, 2), round(dims.z, 2)]}
    print(name, info[name])
    built.append((ob, lo))

# glb: köşe rengi COLOR_0
bpy.ops.object.select_all(action='DESELECT')
for ob, lo in built:
    ob.select_set(True)
    lo.select_set(True)
for fa in built_far:
    fa.select_set(True)
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, SET + '.glb'), use_selection=True, export_format='GLB',
                          export_attributes=False, export_vertex_color='ACTIVE', export_normals=True, export_apply=True,
                          export_texcoords=False, export_materials='NONE', export_draco_mesh_compression_enable=True,
                          export_draco_mesh_compression_level=6, export_draco_position_quantization=13,
                          export_draco_normal_quantization=8, export_draco_color_quantization=8)
with open(os.path.join(OUT, SET + '_olcu.json'), 'w', encoding='utf-8') as fh:
    json.dump(info, fh, ensure_ascii=False, indent=1)

# Önizleme: yan yana, köşe renkli, güneşli (Workbench)
for lo in [b[1] for b in built] + built_far:
    lo.hide_render = True
COLS = 5 if SET == 'agac' else 4
for i, (ob, lo) in enumerate(built):
    s = 2.0 / max(ob.dimensions.z, 0.01)
    ob.scale = (s, s, s)
    ob.location = ((i % COLS) * 3.4 + (1.2 if SET == 'agac' else 0), (i // COLS) * 4.0, 0)
if SET == 'agac':
    # Ağaçlarda uzak kopyalar da önizlemede: önde tam model, arkada seyrek, en arkada sade
    for i, (ob, lo) in enumerate(built):
        fa = built_far[i]
        for row, o in ((1, lo), (2, fa)):
            o.hide_render = False
            o.scale = ob.scale
            o.location = (ob.location.x, row * 4.0, 0)
x = (COLS - 1) * 3.4 + 0.5
bpy.ops.mesh.primitive_plane_add(size=80, location=(x / 2, 0, 0))
ground = bpy.context.active_object
gm = bpy.data.materials.new('yer')
gm.diffuse_color = (0.86, 0.6, 0.4, 1)
ground.data.materials.append(gm)
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
bpy.context.scene.collection.objects.link(cam)
cam.location = (x / 2 - 0.25, -8.5, 5.2)
cam.rotation_euler = (math.radians(68), 0, 0)
cam.data.lens = 30
bpy.context.scene.camera = cam
sc = bpy.context.scene
sc.render.engine = 'BLENDER_WORKBENCH'
sc.display.shading.light = 'STUDIO'
sc.display.shading.color_type = 'VERTEX'
sc.display.shading.show_shadows = True
sc.display.shading.show_cavity = True
sc.view_settings.view_transform = 'Standard'
sc.view_settings.exposure = 0.9
sc.display.shading.background_type = 'VIEWPORT'
sc.display.shading.background_color = (0.62, 0.72, 0.85)
sc.render.resolution_x = 1600
sc.render.resolution_y = 800
sc.render.filepath = os.path.join(OUT, SET + '_onizleme.png')
bpy.ops.render.render(write_still=True)
print('bitti', OUT)
