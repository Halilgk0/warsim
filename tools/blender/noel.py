# Noel Baba'nın kızağı, 3. sürüm (2026-12-19, yalnız yerel; yılbaşı sürprizi): oymalı kızak, Noel Baba, sekiz uçan geyik, koşum,
# dizginler, hediye çuvalı. Oyunda kimsenin tarafında olmayan bir uçak gibi gece gökte uçar (render/santa.ts, sim/santa.ts).
#   blender --background --factory-startup --python tools/blender/noel.py -- <çıktı klasörü> [--onizleme] [--hizli] [--isikli]
#   node tools/blender/noel_doku.mjs <çıktı klasörü> public/noel     (dokular WebP'ye, glb'lerle birlikte)
#   --onizleme: Workbench önizlemeleri (yalnız renk); --isikli: ayrıca Cycles'ta ışıklı yakın çekimler (normal ve ORM ile).
# Tek karakter ve nadir geldiği için yakın görünüş cömert; ekranda küçülünce iki seyrek kopya (orta, uzak).
# Yöntem:
# - Parçalar kodla kurulur: kesitli süpürme (kollar, kayışlar, şapka), torna, elips. Canlı kütleler (geyiğin gövdesi, başı, yelesi,
#   kuyruğu, boynuzları; Noel Baba'nın yüzü, sakal-bıyık-saçı, kaşları, eldivenleri, çizmeleri) üst üste binen kas, kemik ve tutam
#   hacimlerinden voksel kabukla tek yüzey olur; sonra kıvrım, kas ve kıl oyukları köşe itmeyle, seyreltme, akıllı UV.
# - Köşe rengi taban boyadır ('Col'). İkinci köşe rengi ('Col2') desenli hediye kâğıdında ikinci renk, kıllı yüzeylerde (post, kıl,
#   boynuz) kılın yönü: desen kıl boyunca uzar. Parça başına yüzey türü (malzeme adı: cila, ahşap, kadife, altın, pirinç, kürk, yün,
#   deri, ten, kıl, post, boynuz, çuval, kâğıt, kurdele, ip...).
# - Geyikler iki çeşit (sol ve sağ sıra): parçalar öndeki çiftte bir kez kurulur, öbür üç geyiğe kopyalanır; kopyalar ustanın UV'sini
#   köşe kimliğiyle ('lid') paylaşır (dokuda dört kat yer). Koşum kayışları gövdenin ve başın kabuğuna ışınla oturur.
# - Tek iskelet (kızak, Noel Baba, geyik başına 16 kemik), animasyonlar NLA izleri ('ucus' 1 sn, 'el' 4 sn). Ağırlıklar kemik
#   doğrularına uzaklıktan (parça başına aday kemiklerle).
# - UV: parça başına açılım (metre; Noel Baba ve kızak daha sık, parça başına çarpan DENS), Cycles'ta pişirme: renk (desen ve
#   kapalılık içinde), normal (kıl, ahşap damarı, kadife havı, deri gözeneği, çuval örgüsü, altında dövme izi), ORM (R kapalılık,
#   G pürüzlülük, B metal; glTF düzeni).
# - Işıklar ayrı ağda ('noel_isik': fener camı ve alevi, korkuluktaki küçük lambalar), köşe renkli, ışıksız çizilir.
# - Öndeki geyiğin burnu da öbürleri gibi koyu (ışıklı kırmızı burun yok).
# - Pişirmeden sonra birkaç dokusal pikselden küçük UV adaları bitişik büyük adanın bir noktasına toplanır (kendi piksellerini
#   tutturamayıp başka parçanın rengini alıyorlardı).
# Çıktı: noel.glb (noel-orta, noel-lod, noel_isik, iskelet, animasyonlar), noel_yakin.glb (yakın ayrıntı 'noel', aynı iskelet; oyun
# yalnız gerektiğinde indirir), noel_albedo.png, noel_normal.png, noel_orm.png.
# Oyun ekseni: x yan (+x sol), y yukarı, z ileri. Blender (X, Y, Z) = (x, -z, y). Model merkezi kafilenin ortası.
import bpy, bmesh, math, os, sys, random, time
import numpy as np
from mathutils import Vector, Matrix, Quaternion, noise as mnoise
from mathutils.bvhtree import BVHTree
from bpy_extras.bmesh_utils import bmesh_linked_uv_islands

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


def ntri(o):
    return sum(len(p.vertices) - 2 for p in o.data.polygons)


def merge_raw(objs, name):
    """Parçaları tek nesnede birleştir (boyamadan önce; voksel kabuk için)."""
    o = objs[0]
    if len(objs) > 1:
        ctx_obj(objs[0])
        for q in objs[1:]:
            q.select_set(True)
        bpy.context.view_layer.objects.active = objs[0]
        bpy.ops.object.join()
        o = bpy.context.view_layer.objects.active
    o.name = name
    o.data.name = name
    return o


def remesh(o, voxel, smooth=(0.5, 3)):
    """Voksel kabuk: üst üste binen kapalı hacimler tek yüzey olur (birleşim yerleri yumuşar, içte kalan yüzey gider)."""
    md = o.modifiers.new('rm', 'REMESH')
    md.mode = 'VOXEL'
    md.voxel_size = voxel
    md.adaptivity = 0.0
    md.use_smooth_shade = True
    if smooth:
        s = o.modifiers.new('sm', 'SMOOTH')
        s.factor, s.iterations = smooth
    apply_mods(o)
    for p in o.data.polygons:
        p.use_smooth = True
    return o


def decimate_to(o, tris):
    have = ntri(o)
    if have > tris:
        md = o.modifiers.new('dec', 'DECIMATE')
        md.decimate_type = 'COLLAPSE'
        md.ratio = tris / have
        md.use_collapse_triangulate = True
        apply_mods(o)
    return o


def cut_faces(o, keep):
    """Görünmeyen yüzleri sil (keep(g) → False olan köşeye değen yüzler; g tasarım ekseni değil, model ekseni)."""
    b = bmesh.new()
    b.from_mesh(o.data)
    dead = [f for f in b.faces if not all(keep(Vector(G(v.co))) for v in f.verts)]
    bmesh.ops.delete(b, geom=dead, context='FACES')
    b.to_mesh(o.data)
    b.free()
    o.data.update()
    return o


UV_ISL = {}


def smart_uv(o, angle=66.0, calm=24):
    """Kabuk parçasının açılımı (akıllı izdüşüm), metre cinsine çevrilir: adalar sonra öbür parçalarla birlikte paketlenir.
    İzdüşüm yüzeyin yumuşatılmış kopyasında seçilir (aynı köşeler, calm yumuşatma adımı): kıl oyuklarının ve seyreltmenin dalgalı
    normalleri izdüşüm sınırlarında binlerce küçük ada çıkarıyordu (dokuda kırpıntı, pişirmede komşu adadan renk sızması)."""
    me = o.data
    tmp = o.copy()
    tmp.data = me.copy()
    scene.collection.objects.link(tmp)
    if calm:
        md = tmp.modifiers.new('sm', 'SMOOTH')
        md.factor, md.iterations = 0.9, calm
        apply_mods(tmp)
    tm = tmp.data
    if not tm.uv_layers.get(UVN):
        tm.uv_layers.new(name=UVN)
    tm.uv_layers.active = tm.uv_layers[UVN]
    ctx_obj(tmp)
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=math.radians(angle), island_margin=0.0, area_weight=0.0, correct_aspect=True,
                             scale_to_bounds=False)
    bpy.ops.object.mode_set(mode='OBJECT')
    uvt = np.empty(len(tm.loops) * 2, np.float32)
    tm.uv_layers[UVN].data.foreach_get('uv', uvt)
    bm = bmesh.new()
    bm.from_mesh(tm)
    UV_ISL[o.name] = len(bmesh_linked_uv_islands(bm, bm.loops.layers.uv[UVN]))
    bm.free()
    bpy.data.objects.remove(tmp)
    bpy.data.meshes.remove(tm)
    if not me.uv_layers.get(UVN):
        me.uv_layers.new(name=UVN)
    me.uv_layers.active = me.uv_layers[UVN]
    me.uv_layers[UVN].data.foreach_set('uv', uvt)
    me.calc_loop_triangles()
    nt = len(me.loop_triangles)
    li = np.empty(nt * 3, np.int32)
    vi = np.empty(nt * 3, np.int32)
    me.loop_triangles.foreach_get('loops', li)
    me.loop_triangles.foreach_get('vertices', vi)
    uv = np.empty(len(me.loops) * 2, np.float32)
    me.uv_layers[UVN].data.foreach_get('uv', uv)
    co = np.empty(len(me.vertices) * 3, np.float32)
    me.vertices.foreach_get('co', co)
    U = uv.reshape(-1, 2)[li].reshape(nt, 3, 2)
    C = co.reshape(-1, 3)[vi].reshape(nt, 3, 3)
    a, b_ = U[:, 1] - U[:, 0], U[:, 2] - U[:, 0]
    auv = float((0.5 * np.abs(a[:, 0] * b_[:, 1] - a[:, 1] * b_[:, 0])).sum())
    a3 = float((0.5 * np.linalg.norm(np.cross(C[:, 1] - C[:, 0], C[:, 2] - C[:, 0]), axis=1)).sum())
    me.uv_layers[UVN].data.foreach_set('uv', uv * math.sqrt(a3 / max(auv, 1e-12)))
    return o


def flow_enc(v):
    """Oyun ekseninde birim yön → ikinci köşe rengi: Blender ekseninde (x, −z, y), 0..1'e kaydırılmış."""
    return (0.5 + 0.5 * v[0], 0.5 - 0.5 * v[2], 0.5 + 0.5 * v[1])


def flowc(o, fn):
    """Kıl yönü (ikinci köşe rengi olarak): fn(g) → oyun ekseninde akış yönü; yüzeye izdüşürülür. Kıllı yüzey türleri ('post',
    'kil', 'boynuz') gürültüyü bu yönde çizer (flow_streak)."""
    me = o.data

    def f(g, vi):
        n = Vector(G(me.vertices[vi].normal))
        v = Vector(fn(g))
        v = v - n * v.dot(n)
        if v.length < 1e-6:
            v = Vector((0.0, 1.0, 0.0)) - n * n.y
        if v.length < 1e-6:
            v = Vector((1.0, 0.0, 0.0))
        return flow_enc(v.normalized())
    return f


def clumpy(o, amp, freq, seed=0.0, fine=0.25):
    """Kürk öbekleri: hücreli gürültü (öbek ortası kabarık, öbek araları çukur) ve ince kabarıklık."""
    off = Vector((seed * 3.17, seed * 1.93, seed * 2.71))

    def f(g, n):
        p = Vector(g) * freq + off
        dist, _pts = mnoise.voronoi(p, distance_metric='DISTANCE', exponent=2.5)
        edge = sm((dist[1] - dist[0]) * 2.4)
        return amp * (0.25 + 0.75 * edge + fine * fbm(Vector(g) * freq * 3.1, 2, seed))
    return displace(o, f)


def ring_path(c, axis, R, n=72, sx=1.0, sz=1.0):
    """Halka yolu (oyun ekseni): merkez c, ekseni axis, yarıçap R (sx, sz ile elips)."""
    ax = Vector(axis).normalized()
    u = ax.cross(Vector((0, 1, 0)) if abs(ax.y) < 0.9 else Vector((1, 0, 0))).normalized()
    w = ax.cross(u).normalized()
    return [tuple(Vector(c) + u * (math.cos(2 * math.pi * k / n) * R * sx) + w * (math.sin(2 * math.pi * k / n) * R * sz))
            for k in range(n)]


def fluff_vols(base, n, rad, seed, stretch=1.45, keep=None, lift=0.3):
    """Kabarık kürk: tabanın yüzeyinde rastgele köşelerden normal yönünde uzun öbekler (taban da listede; voksel kabukla birleşir)."""
    rnd = random.Random(seed)
    me = base.data
    pts = [(Vector(G(v.co)), Vector(G(v.normal))) for v in me.vertices]
    out = [base]
    for _k in range(n):
        p, nn = pts[rnd.randrange(len(pts))]
        if keep and not keep(p, nn):
            continue
        r = rad * rnd.uniform(0.6, 1.0)
        tw = Vector((rnd.uniform(-0.25, 0.25), rnd.uniform(-0.25, 0.25), rnd.uniform(-0.25, 0.25)))
        d = (nn + tw).normalized()
        out.append(ellipsoid(tuple(p + d * (r * lift)), (r, r * rnd.uniform(0.8, 1.0), r * stretch), 12, 8, rot=facing(d, (0.3, 1, 0.2)),
                             name='h'))
    return out


def scale_uv(o, k):
    lay = o.data.uv_layers.get(UVN)
    if lay and k != 1.0:
        a = np.empty(len(lay.data) * 2, np.float32)
        lay.data.foreach_get('uv', a)
        lay.data.foreach_set('uv', a * k)


def path_info(paths, co):
    """Köşelerin en yakın iskelet çizgisi (boynuz dalları): dönüş (yol sırası, yol boyunca 0..1, birim teğet). co (n, 3) oyun ekseni."""
    best = np.full(len(co), 1e9)
    pid = np.zeros(len(co), np.int32)
    tt = np.zeros(len(co))
    tan = np.zeros((len(co), 3))
    for k, pts in enumerate(paths):
        A = np.array([tuple(p) for p in pts], np.float64)
        L = np.concatenate([[0.0], np.cumsum(np.linalg.norm(A[1:] - A[:-1], axis=1))])
        tot = max(L[-1], 1e-9)
        for j in range(len(A) - 1):
            a, b_ = A[j], A[j + 1]
            ab = b_ - a
            l2 = max(float(ab.dot(ab)), 1e-12)
            t = np.clip(((co - a) @ ab) / l2, 0.0, 1.0)
            d = np.linalg.norm(a + t[:, None] * ab - co, axis=1)
            m = d < best
            best[m] = d[m]
            pid[m] = k
            tt[m] = (L[j] + t[m] * math.sqrt(l2)) / tot
            tan[m] = ab / math.sqrt(l2)
    return pid, tt, tan, best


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



# Parça başına doku sıklığı çarpanı (dokuda yer görünürlüğe göre): kızağın içi ve altı az, yüz ve gözler çok
DENS = {'taban': 0.35, 'koltuk_alt': 0.4, 'bolme': 0.45, 'on_kapak': 0.6, 'arka_kapak': 0.6, 'yan': 0.85, 'paten': 0.8,
        'paten_arka': 0.8, 'alt_serit': 0.7, 'cuval': 0.85, 'hediye': 0.8, 'kurdele': 0.7}
TEMPLATE = None      # geyik çeşidi kurulurken: parçalar bağlanmadan biriktirilir (sonra öbür geyiklere kopyalanır)
TRIS = {}            # parça öbeği başına üçgen (rapor)


def finish(o, col, kind, mat, col2, dens):
    """Boya, yüzey türü, doku sıklığı. Dönüş: ağın gideceği liste."""
    if SANTA_MODE:
        santa_scale(o)
    paint(o, col)
    grp = ('noel' if SANTA_MODE else ('geyik' if CUR_GRP == 0 else 'kizak'))
    TRIS[grp] = TRIS.get(grp, 0) + ntri(o)
    if kind is GLOWS:
        return GLOWS
    paint(o, col2 if col2 is not None else col, 'Col2')
    o['mat'] = mat or ('altin' if kind is GOLDS else 'boya')
    o['grp'] = CUR_GRP
    if dens is None:
        dens = DENS.get(o.name.split('.')[0], 1.0)
    # Doku sıklığı: UV metre cinsinden; Noel Baba ve kızak daha sık (Noel Baba ayrıca tasarım boyundan gerçek boya)
    scale_uv(o, UV_DENS[CUR_GRP] * dens * (SANTA_S if SANTA_MODE else 1.0))
    return MAIN


def bind(o, bone, near, power):
    if callable(bone):
        bone(o)
    elif bone:
        bind_rigid(o, bone)
    elif near:
        bind_near(o, near, power)


def part(o, col, kind=None, bone=None, near=None, mat=None, col2=None, power=4.0, dens=None):
    """Parçayı boya, yüzey türünü ver, kemiğe bağla. kind GLOWS: ışıklı ağ; GOLDS: altın (varsayılan yüzey). bone: kemik adı ya
    da ağırlık işlevi; near: aday kemikler (uzaklıktan ağırlık). dens: doku sıklığı çarpanı."""
    if kind is None:
        kind = MAIN
    dest = finish(o, col, kind, mat, col2, dens)
    if TEMPLATE is not None and dest is MAIN:
        TEMPLATE.append((o, bone, near, power))
        return o
    bind(o, bone, near, power)
    dest.append(o)
    return o


def bind_by(fn):
    """Ağırlık işlevi: fn(g) → {kemik: ağırlık} (g model ekseni)."""
    def f(o):
        groups = {}
        for v in o.data.vertices:
            ws = fn(Vector(G(v.co)))
            tot = sum(ws.values())
            for n, w in ws.items():
                if w / tot > 1e-3:
                    g = groups.get(n) or o.vertex_groups.get(n) or o.vertex_groups.new(name=n)
                    groups[n] = g
                    g.add([v.index], w / tot, 'REPLACE')
    return f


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
# İki çeşit (soldaki ve sağdaki sıra): her çeşidin parçaları bir kez öndeki çiftte kurulur, öbür geyiklere kopyalanır. Kopyalar
# aynı UV'yi paylaşır (dokuda dört kat yer). Gövde kas kütlelerinden (kalça, sağrı, kürek, göğüs, karın) voksel kabukla tek yüzey;
# boyun altı yelesi, kuyruk, baş ve boynuzlar ayrı kabuklar. Kıl yönü köşe renginde (flowc): kürk deseni kıl boyunca uzar.
# Gövde ve boyun kesitleri (şablon yerel ekseni: toynak altı y = 0, gövde ortası z = 0): (z, y merkez, yarı en, yarı yükseklik).
BODY = [(-0.74, 1.0, 0.04, 0.05), (-0.7, 1.0, 0.12, 0.14), (-0.62, 0.998, 0.185, 0.205), (-0.52, 0.99, 0.222, 0.24),
        (-0.4, 0.983, 0.232, 0.25), (-0.22, 0.975, 0.236, 0.252), (0.02, 0.978, 0.25, 0.283), (0.25, 1.0, 0.248, 0.3),
        (0.42, 1.055, 0.212, 0.278)]
NECK = [(0.54, 1.18, 0.16, 0.196), (0.64, 1.33, 0.128, 0.146), (0.72, 1.47, 0.108, 0.116), (0.8, 1.57, 0.098, 0.1),
        (0.86, 1.615, 0.082, 0.085)]
SPINE = BODY + NECK
HEAD = [(0.755, 1.64, 0.045, 0.05), (0.775, 1.645, 0.078, 0.082), (0.82, 1.645, 0.094, 0.094), (0.88, 1.637, 0.095, 0.09),
        (0.94, 1.622, 0.083, 0.08), (1.0, 1.6, 0.07, 0.072), (1.06, 1.577, 0.061, 0.064), (1.11, 1.556, 0.057, 0.058),
        (1.15, 1.54, 0.054, 0.053), (1.175, 1.532, 0.045, 0.044), (1.19, 1.528, 0.02, 0.022)]
DEER_EYE = Vector((0.077, 1.634, 0.93))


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


def deer_vol(d, vols, c, r, rot=None, u=24, v=16):
    vols.append(ellipsoid(deer_pt(d, c), tuple(x * d[4] for x in r), u, v, rot=rot, name='h'))


def deer_torso(d):
    i, _x, _y, _z, sc, tone = d
    ctrl = [Vector((0.0, y, z)) for (z, y, _a, _b) in SPINE]
    ell = stations_ell(ctrl, SPINE)
    vols = [sweep([deer_pt(d, p) for p in catmull(ctrl, 6)], None, seg=24, name='h', lateral=(1, 0, 0),
                  ell=lambda t: tuple(x * sc for x in ell(t)))]
    for s in (1, -1):
        deer_vol(d, vols, (s * 0.1, 0.985, -0.56), (0.125, 0.205, 0.2), rot_x(-0.25))      # kalça (but)
        deer_vol(d, vols, (s * 0.14, 1.07, 0.29), (0.08, 0.185, 0.115), rot_x(-0.45))     # kürek ve omuz kası
        deer_vol(d, vols, (s * 0.128, 0.905, 0.33), (0.072, 0.1, 0.092))                  # dirsek üstü
        deer_vol(d, vols, (s * 0.145, 0.92, -0.37), (0.075, 0.13, 0.11), rot_x(-0.5))     # but önü (diz kıvrımı)
    deer_vol(d, vols, (0, 1.125, -0.5), (0.16, 0.1, 0.24))                                  # sağrı (leğen)
    deer_vol(d, vols, (0, 1.27, 0.27), (0.075, 0.07, 0.17))                                 # cidago
    deer_vol(d, vols, (0, 0.865, 0.37), (0.15, 0.14, 0.12))                                 # döş
    deer_vol(d, vols, (0, 0.85, -0.05), (0.2, 0.13, 0.3))                                   # karın
    o = remesh(merge_raw(vols, f'geyik{i}'), 0.0085 * sc, (0.5, 3))

    def shape(g, n):
        lx, ly, lz = deer_loc(d, g)
        k = 0.0
        if abs(n.x) > 0.5 and -0.25 < lz < 0.2 and 0.82 < ly < 1.1:
            k += 0.0022 * math.sin(lz * 70.0) * (abs(n.x) - 0.5) * 2.0                     # kaburga
        k += 0.0038 * fbm(g * 17.0, 2, i) + 0.0014 * fbm(g * 52.0, 1, i + 3)             # tüy öbekleri
        return k * sc
    displace(o, shape)
    decimate_to(o, 9500)
    smart_uv(o)
    me = o.data
    THROAT = Vector((0.0, -0.6, 0.8))

    def col(g, vi):
        lx, ly, lz = deer_loc(d, g)
        base, dark = mulc(DEER, tone), mulc(DEER_D, tone)
        c = lerpc(base, lerpc(base, DEER_L, 0.35), 0.5 + 0.5 * fbm(Vector(g) * 3.0, 2, i))       # geniş ton lekeleri
        top = 1.0 + 0.2 * max(0.0, min(1.0, lz + 0.6))
        c = lerpc(c, dark, sm((ly - top - 0.1) / 0.1) * sm((0.55 - lz) / 0.1))                      # koyu sırt
        c = lerpc(c, lerpc(DEER_L, RUFF, 0.35), 0.55 * sm((ly - 0.86) / 0.04) * sm((0.94 - ly) / 0.04) * sm((0.2 - lz) / 0.1)
                  * sm((lz + 0.5) / 0.1))                                                          # açık böğür çizgisi
        c = lerpc(c, dark, sm((0.84 - ly) / 0.06) * sm((0.3 - lz) / 0.1) * sm((lz + 0.45) / 0.1))  # koyu karın
        c = lerpc(c, RUMP, sm((-0.6 - lz) / 0.05) * sm((1.12 - ly) / 0.08))                         # beyaz sağrı
        c = lerpc(c, dark, sm((-0.66 - lz) / 0.04) * sm((ly - 1.1) / 0.05))
        # Boyun: üstü ve yanları açık gri-kahve, altı (boğaz, yelenin kökü) krem; omuzda yavaş geçiş
        neck = sm((lz - 0.36) / 0.16)
        under = sm((Vector(G(me.vertices[vi].normal)).dot(THROAT) - 0.05) / 0.5)
        nc = lerpc(lerpc(base, DEER_L, 0.5), lerpc(RUFF, DEER_L, 0.2), under * 0.9)
        return lerpc(c, nc, neck)

    def flow(g):
        lx, ly, lz = deer_loc(d, g)
        w = sm((lz - 0.38) / 0.12)
        return (0.0, -0.45 - 0.55 * w, -1.0 + 1.3 * w)          # gövdede geriye ve aşağı, boyunda aşağı ve öne
    part(o, col, near=[f'g{i}_govde', f'g{i}_boyun', f'g{i}_bas'], mat='post', col2=flowc(o, flow), power=5, dens=1.0)
    return o


_SP_CTRL = [Vector((0.0, y, z)) for (z, y, _a, _b) in SPINE]
_SP_PATH = catmull(_SP_CTRL, 6)
_SP_ELL = stations_ell(_SP_CTRL, SPINE)
_SP_L = [0.0]
for _k in range(1, len(_SP_PATH)):
    _SP_L.append(_SP_L[-1] + (_SP_PATH[_k] - _SP_PATH[_k - 1]).length)


def neck_at(zc):
    """Gövde-boyun ekseninin z'deki noktası: (merkez, teğet, aşağı-öne kesit ekseni N, yarı en, yarı yükseklik) — süpürmenin
    kesitiyle aynı (boyun eğik: alt yüzü kesitin N yönünde, düşeyde değil)."""
    n = len(_SP_PATH)
    k = min(range(n), key=lambda j: abs(_SP_PATH[j].z - zc))
    T = (_SP_PATH[min(k + 1, n - 1)] - _SP_PATH[max(k - 1, 0)]).normalized()
    a, b = _SP_ELL(_SP_L[k] / _SP_L[-1])
    return _SP_PATH[k].copy(), T, Vector((0.0, -T.z, T.y)), a, b


def deer_mane(d, rnd):
    """Boyun altı yelesi: boğazdan göğse boynun alt yüzünde kök sırtı, aşağı ve biraz geriye sarkan kalın tutamlar (tek kabuk).
    Gerdanlığın çevresinde kısa (çıngıraklar örtülmesin), boğazda ve göğüste uzun."""
    i, _x, _y, _z, sc, tone = d
    ridge = []
    for k in range(13):
        C, T, N, a, b = neck_at(0.42 + 0.44 * k / 12)
        ridge.append(deer_pt(d, tuple(C + N * (b * 0.93))))
    vols = [sweep(ridge, lambda t: 0.046 * sc * (0.55 + 0.45 * math.sin(math.pi * min(1.0, t * 1.12))), seg=16, name='h')]
    down, B = Vector((0.0, -1.0, 0.0)), Vector((1.0, 0.0, 0.0))
    for k in range(120):
        zc = rnd.uniform(0.42, 0.86)
        C, T, N, a, b = neck_at(zc)
        phi = max(-1.2, min(1.2, rnd.gauss(0.0, 0.55)))
        nrm = (B * (math.sin(phi) / a) + N * (math.cos(phi) / b)).normalized()          # kesit elipsinin dış normali
        root = C + B * (a * 0.92 * math.sin(phi)) + N * (b * 0.92 * math.cos(phi))
        collar = 0.555 < zc < 0.665
        L = (rnd.uniform(0.025, 0.04) if collar else rnd.uniform(0.065, 0.13) * (1.0 if zc < 0.62 else 0.85)) * (1 - 0.45 * abs(math.sin(phi)))
        r0 = rnd.uniform(0.017, 0.027) * (0.8 if collar else 1.0)
        dirv = (nrm * 0.5 + down * 0.9 + B * (math.sin(phi) * 0.15) + Vector((0.0, 0.0, rnd.uniform(-0.05, 0.15)))).normalized()
        bend = down * (L * 0.2)
        path = catmull([root - nrm * 0.015, root + dirv * (L * 0.4), root + dirv * (L * 0.75) + bend * 0.5, root + dirv * L + bend], 4)
        wd = r0 * rnd.uniform(1.9, 2.6)                    # geniş, üst üste binen tutamlar: arada boşluk kalmasın
        vols.append(sweep([deer_pt(d, tuple(p)) for p in path], None, seg=10, name='h', lateral=tuple(T),
                          ell=lambda t, r0=r0, wd=wd: (wd * sc * max(0.3, 1 - t ** 2.2), r0 * 0.7 * sc * max(0.35, 1 - t ** 1.5))))
    o = remesh(merge_raw(vols, f'yele{i}'), 0.0036 * sc, (0.5, 3))
    displace(o, lambda g, n: 0.0014 * sc * fbm(Vector((g[0] * 150.0, g[1] * 14.0, g[2] * 150.0)), 2, i))   # kıl oyukları
    decimate_to(o, 9000)          # 5000'de tutamlar köşeli yassı kıymıklara dönüyordu (yakında kâğıt saçak gibi)
    smart_uv(o)
    rootline = [Vector(deer_pt(d, tuple(neck_at(0.42 + 0.44 * k / 20)[0] + neck_at(0.42 + 0.44 * k / 20)[2]
                                        * neck_at(0.42 + 0.44 * k / 20)[4]))) for k in range(21)]

    def col(g, _vi):
        dist = min((Vector(g) - p).length for p in rootline) / sc
        c = lerpc(lerpc(RUFF, DEER_L, 0.55), lerpc(RUFF, DEER_L, 0.12), sm((dist - 0.015) / 0.09))   # kökte boynun rengi, uçta krem
        return lerpc(c, mulc(c, 0.92), 0.5 + 0.5 * fbm(Vector(g) * 40.0, 2, i))
    part(o, col, near=[f'g{i}_boyun', f'g{i}_govde', f'g{i}_bas'], mat='post', col2=flowc(o, lambda g: (0.0, -1.0, 0.15)), power=5,
         dens=1.15)


def deer_tail(d, rnd):
    """Kuyruk: kısa, yassı, yukarı kalkık; altı ve kenarları beyaz kabarık saçak."""
    i, _x, _y, _z, sc, tone = d
    vols = []
    deer_vol(d, vols, (0, 1.06, -0.8), (0.042, 0.03, 0.07), rot_x(0.75), 18, 12)
    for k in range(12):
        a = -1.2 + 2.4 * k / 11
        root = Vector((math.sin(a) * 0.03, 1.05 - 0.01 * math.cos(a), -0.79 - 0.03 * math.cos(a)))
        dirv = Vector((math.sin(a) * 0.7, -0.35 + rnd.uniform(-0.1, 0.1), -0.8)).normalized()
        L = rnd.uniform(0.045, 0.07)
        path = catmull([root, root + dirv * (L * 0.5) + Vector((0, 0.006, 0)), root + dirv * L], 4)
        vols.append(sweep([deer_pt(d, tuple(p)) for p in path], lambda t: 0.011 * sc * max(0.25, 1 - t), seg=8, name='h'))
    o = remesh(merge_raw(vols, f'kuyruk{i}'), 0.003 * sc, (0.5, 2))
    decimate_to(o, 1200)
    smart_uv(o)
    part(o, lambda g, vi: lerpc(RUMP, mulc(DEER_D, tone), sm((deer_loc(d, g)[1] - 1.075) / 0.02)),
         near=[f'g{i}_kuyruk', f'g{i}_govde'], mat='post', col2=flowc(o, lambda g: (0.0, -0.4, -1.0)), power=6, dens=1.2)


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
    """Baş: kafatası, çiğneme kasları, kaş kemeri, boynuz kaideleri, geniş kıllı üst dudak, alt çene (tek kabuk); göz yuvası, göz önü
    bezi, burun delikleri, ağız çizgisi oyulur. Kulaklar, gözler (kirpikli kapak) ve boynuzlar ayrı."""
    i, _x, _y, _z, sc, tone = d
    ctrl = [Vector((0.0, y, z)) for (z, y, _a, _b) in HEAD]
    ell = stations_ell(ctrl, HEAD)
    vols = [sweep([deer_pt(d, p) for p in catmull(ctrl, 6)], None, seg=24, name='h', lateral=(1, 0, 0),
                  ell=lambda t: tuple(x * sc for x in ell(t)))]
    deer_vol(d, vols, (0, 1.648, 0.855), (0.08, 0.07, 0.092))                      # kafatası
    for s in (1, -1):
        deer_vol(d, vols, (s * 0.05, 1.586, 0.9), (0.036, 0.046, 0.07), rot_x(0.3))  # çiğneme kası
        deer_vol(d, vols, (s * 0.05, 1.671, 0.91), (0.032, 0.016, 0.03))             # kaş kemeri
        deer_vol(d, vols, (s * 0.048, 1.68, 0.815), (0.022, 0.018, 0.022))           # boynuz kaidesi
        deer_vol(d, vols, (s * 0.026, 1.55, 1.15), (0.028, 0.025, 0.036))            # burun kanadı
    deer_vol(d, vols, (0, 1.531, 1.158), (0.046, 0.026, 0.036))                      # üst dudak
    deer_vol(d, vols, (0, 1.502, 1.1), (0.03, 0.02, 0.055), rot_x(0.12))             # alt çene
    deer_vol(d, vols, (0, 1.53, 0.92), (0.045, 0.04, 0.075))                         # çene altı
    o = remesh(merge_raw(vols, f'bas{i}'), 0.0040 * sc, (0.5, 2))

    def shape(g, n):
        lx, ly, lz = deer_loc(d, g)
        ax = abs(lx)
        k = -0.006 * gauss(ax - 0.07, ly - 1.634, lz - 0.93, 0.02, 0.017, 0.022)       # göz yuvası
        k -= 0.0045 * gauss(ax - 0.066, ly - 1.618, lz - 0.975, 0.008, 0.011, 0.016)   # göz önü bezi
        k -= 0.012 * gauss(ax - 0.027, ly - 1.546, lz - 1.186, 0.008, 0.01, 0.011)     # burun deliği
        if lz > 1.04 and abs(n.y) < 0.75:
            k -= 0.0035 * gauss(0, ly - (1.512 + 0.1 * (lz - 1.06)), 0, 1, 0.0035, 1) * sm((lz - 1.04) / 0.03)   # ağız çizgisi
        k += 0.0012 * fbm(g * 60.0, 2, i)
        return k * sc
    displace(o, shape)
    decimate_to(o, 6000)
    smart_uv(o)

    def col(g, _vi):
        lx, ly, lz = deer_loc(d, g)
        c = mulc(DEER, tone)
        c = lerpc(c, mulc(DEER_D, tone), sm((ly - 1.64) / 0.04))
        c = lerpc(c, mulc(MUZZLE, tone), sm((lz - 0.98) / 0.1))
        c = lerpc(c, lerpc(DEER_L, RUFF, 0.45), sm((1.56 - ly) / 0.03) * sm((1.08 - lz) / 0.1))          # açık çene altı
        e = (Vector((abs(lx), ly, lz)) - DEER_EYE).length
        c = lerpc(c, lerpc(DEER_L, RUFF, 0.3), 0.6 * sm((0.03 - abs(e - 0.026)) / 0.01))                 # göz çevresinde açık halka
        c = lerpc(c, mulc(DEER_D, tone * 0.7), sm((0.02 - e) / 0.01))
        return lerpc(c, DNOSE, sm((lz - 1.15) / 0.018) * sm((ly - 1.52) / 0.02))
    part(o, col, near=[f'g{i}_boyun', f'g{i}_bas'], mat='post', col2=flowc(o, lambda g: (0.0, -0.35, -1.0)), power=6, dens=1.9)
    for sd in (1, -1):
        # Kulak: başın arkasında yana açılan çukur yaprak; içi açık renk, kenarı koyu
        rot = rot_z(sd * -1.05) @ rot_x(0.55)
        ear, inside = cup_leaf(deer_pt(d, (sd * 0.1, 1.668, 0.8)), (0.036 * sc, 0.09 * sc, 0.024 * sc), rot, u=14, v=10)
        part(ear, lambda g, vi, ins=inside: EAR_IN if vi in ins else mulc(DEER_D, tone), bone=f'g{i}_bas', mat='post',
             col2=flowc(ear, lambda g: (0.0, 1.0, 0.0)), dens=1.6)
        # Göz: iri, koyu, parlak; üstte kirpikli kapak, altta ince kapak
        ec = Vector(deer_pt(d, (sd * DEER_EYE.x, DEER_EYE.y, DEER_EYE.z)))
        part(ellipsoid(tuple(ec), (0.019 * sc, 0.0175 * sc, 0.019 * sc), 14, 10, name='goz'),
             lambda g, vi, ec=ec: lerpc(0x3A2416, 0x0C0908, sm((Vector(g) - ec).length / (0.019 * sc) * 1.4 - 0.2)),
             bone=f'g{i}_bas', mat='goz', dens=2.0)
        part(torus(tuple(ec), (sd, 0.15, 0.35), 0.0185 * sc, 0.0045 * sc, 16, 6, name='kapak'), mulc(DEER_D, tone * 0.7),
             bone=f'g{i}_bas', mat='kurk', dens=1.6)
        for j in range(7):
            a = math.radians(-50 + 100 * j / 6)
            q = Vector((sd * (DEER_EYE.x + 0.004), DEER_EYE.y + 0.016 * math.cos(a), DEER_EYE.z + 0.016 * math.sin(a)))
            tip = q + Vector((sd * 0.012, 0.005, 0.006 * math.sin(a)))
            part(sweep([deer_pt(d, tuple(q)), deer_pt(d, tuple(tip))], lambda t: 0.0016 * sc * (1 - 0.8 * t), seg=5, name='kirpik'),
                 0x15100C, bone=f'g{i}_bas', mat='kurk', dens=0.6)
        antler(d, sd, rnd)
    return o


# Bacak eklemleri: (x, y, z, yarı en, yarı derinlik); kemiklerin eklemleriyle aynı yerde
LEG_F = [(0.13, 1.0, 0.33, 0.085, 0.1), (0.135, 0.85, 0.36, 0.07, 0.088), (0.135, 0.72, 0.36, 0.056, 0.07),
         (0.135, 0.56, 0.372, 0.042, 0.054), (0.135, 0.42, 0.385, 0.038, 0.05), (0.135, 0.36, 0.385, 0.03, 0.04),
         (0.135, 0.15, 0.385, 0.024, 0.032), (0.135, 0.09, 0.398, 0.031, 0.04), (0.135, 0.06, 0.418, 0.029, 0.034)]
LEG_H = [(0.1, 1.0, -0.46, 0.1, 0.12), (0.12, 0.85, -0.39, 0.085, 0.11), (0.13, 0.72, -0.33, 0.065, 0.085),
         (0.138, 0.58, -0.47, 0.048, 0.075), (0.14, 0.46, -0.59, 0.036, 0.058), (0.14, 0.4, -0.595, 0.03, 0.045),
         (0.14, 0.15, -0.555, 0.024, 0.032), (0.14, 0.09, -0.54, 0.032, 0.04), (0.14, 0.06, -0.52, 0.03, 0.034)]


def hoof_toe(d, c, sd, h, front):
    """Ren geyiğinin geniş, yuvarlak toynağının bir yarısı: tabanı düz, iç yüzü düz, ucu öne sivri."""
    sc = d[4]
    o = ellipsoid(deer_pt(d, c), (0.028 * sc, 0.032 * sc, 0.056 * sc), 16, 10, name='toynak')
    cc = Vector(deer_pt(d, c))
    for v in o.data.vertices:
        q = Vector(G(v.co)) - cc
        x, y, z = q.x / sc, q.y / sc, q.z / sc
        if y < -0.012:
            y = -0.012 - (y + 0.012) * 0.15                       # düz taban
        if x * h * sd < 0:
            x *= 0.45                                             # iç yüz (yarığa bakan) düz
        z *= 1.0 + 0.12 * max(0.0, z / 0.056)                     # öne sivri
        y += 0.006 * max(0.0, -z / 0.056)                         # topuk hafif yukarıda
        p = cc + Vector((x, y, z)) * sc
        v.co = P(p.x, p.y, p.z)
    o.data.update()
    return o


def deer_leg(d, side, front):
    i, _x, _y, _z, sc, tone = d
    sd = 1 if side == 'L' else -1
    J = LEG_F if front else LEG_H
    pre = f'on{side}' if front else f'ar{side}'
    ctrl = [Vector((sd * x, y, z)) for (x, y, z, _a, _b) in J]
    L = [0.0]
    for k in range(1, len(ctrl)):
        L.append(L[-1] + (ctrl[k] - ctrl[k - 1]).length)
    ts = [L[k] / L[-1] for k in range(len(J))]
    fa, fb = pchip(ts, [r[3] for r in J]), pchip(ts, [r[4] for r in J])
    o = sweep([deer_pt(d, p) for p in catmull(ctrl, 5)], None, seg=14, name=f'bacak{i}{pre}', lateral=(1, 0, 0),
              ell=lambda t: (fa(t) * sc, fb(t) * sc))

    def shape(g, n):
        lx, ly, lz = deer_loc(d, g)
        k = 0.0
        if front:
            k += 0.005 * gauss(0, ly - 0.43, 0, 1, 0.03, 1) * max(0.0, n.z)                 # diz (bilek) önde
            k += 0.006 * gauss(0, ly - 0.75, 0, 1, 0.1, 1) * max(0.0, n.z + 0.3)            # ön kol kası
        else:
            k += 0.013 * gauss(0, ly - 0.47, 0, 1, 0.025, 1) * max(0.0, -n.z - 0.2)         # topuk sivrisi
            k += 0.004 * gauss(0, ly - 0.57, 0, 1, 0.07, 1) * max(0.0, -n.z - 0.5)          # aşil kirişi
            k += 0.007 * gauss(0, ly - 0.66, 0, 1, 0.07, 1) * max(0.0, -n.z)                # baldır kası
        k += 0.0025 * gauss(0, ly - 0.25, 0, 1, 0.08, 1) * max(0.0, -n.z - 0.4)              # incik arkasında kiriş
        fringe = sm((ly - 0.065) / 0.02) * sm((0.17 - ly) / 0.035)
        k += fringe * 0.0065 * (0.45 + 0.7 * fbm(Vector((g[0] * 120.0, g[1] * 30.0, g[2] * 120.0)), 2, i))   # toynak üstü saçak
        k += 0.0015 * fbm(g * 45.0, 2, i)
        return k * sc
    displace(o, shape)

    def col(g, _vi):
        ly = deer_loc(d, g)[1]
        c = mulc(lerpc(DEER_D, DEER, sm((ly - 0.6) / 0.25)), tone)
        c = lerpc(mulc(LEG, tone), c, sm((ly - 0.44) / 0.12))
        return lerpc(c, RUMP, sm((0.16 - ly) / 0.03) * sm((ly - 0.065) / 0.02))    # toynak üstünde beyaz çorap
    part(o, col, near=[f'g{i}_govde', f'g{i}_{pre}_a', f'g{i}_{pre}_b', f'g{i}_{pre}_c'], mat='post',
         col2=flowc(o, lambda g: (0.0, -1.0, 0.0)), power=5, dens=1.0)
    # Çatal toynak (iki geniş yarım) ve arkada iki mahmuz tırnağı
    z0 = 0.44 if front else -0.5
    for h in (-1, 1):
        part(hoof_toe(d, (sd * 0.135 + h * 0.027, 0.034, z0 + 0.006), sd, h, front), HOOF, bone=f'g{i}_{pre}_c', mat='toynak', dens=1.1)
        part(ellipsoid(deer_pt(d, (sd * 0.135 + h * 0.03, 0.1, z0 - 0.05)), (0.011 * sc, 0.017 * sc, 0.018 * sc), 10, 6,
                       rot=rot_x(-0.5), name='mahmuz'), HOOF, bone=f'g{i}_{pre}_c', mat='toynak', dens=0.8)


def antler(d, sd, rnd):
    """Ren geyiği boynuzu (tek kabuk): pürüzlü taç; kalın ana dal yana-geriye kalkıp yukarı ve öne kıvrılır, tepede geniş yassı kürek
    (beş uç: öne, yukarı, geriye yelpaze); arkada sırt uçları; önde dik kaş küreği (bir yanda büyük, parmaklı), üstünde öne bakan dal
    (ucu küçük kürek, üç uç). Renk dipte koyu kahve, gövdede açık kahve, uçlar cilalı fildişi; dal boyunca oluklar (Col2 yönü)."""
    i, _x, _y, _z, sc, _t = d
    k = rnd.uniform(0.95, 1.06)
    big = sd == (1 if i % 2 == 0 else -1)
    V3 = lambda x, y, z: Vector((x, y, z))
    base = V3(sd * 0.048, 1.682, 0.815)
    ctrl = [base, base + V3(sd * 0.035, 0.085 * k, -0.05 * k), base + V3(sd * 0.095, 0.21 * k, -0.14 * k),
            base + V3(sd * 0.15, 0.35 * k, -0.2 * k), base + V3(sd * 0.185, 0.48 * k, -0.19 * k),
            base + V3(sd * 0.195, 0.59 * k, -0.12 * k), base + V3(sd * 0.18, 0.67 * k, -0.03 * k)]
    beam = catmull(ctrl, 8)
    nb = len(beam) - 1
    FB = frames([Vector(p) for p in beam], (1, 0, 0))
    paths, tips, vols = [beam], [beam[-1]], []

    def beam_ell(t):
        # Tepede yassılaşan taç, uca doğru yine sivrilir (eskiden uç 7 cm enli düz kesik bitiyordu: açık renkli ucuyla kırık tahta gibi)
        r = 0.025 - 0.011 * t
        palm = sm((t - 0.6) / 0.2) * (1.0 - sm((t - 0.86) / 0.14))
        return r * (1 - 0.2 * palm), r * (1 + 1.1 * palm)
    vols.append(sweep([deer_pt(d, tuple(p)) for p in beam], None, seg=14, name='h', lateral=(1, 0, 0),
                      ell=lambda t: tuple(x * sc for x in beam_ell(t))))

    def at(t, side=0.0):
        """Dalın t'deki noktası; side ±1: kürek kenarı (+ ön, − arka)."""
        j = min(nb, int(round(t * nb)))
        return beam[j] + FB[j][1] * (side * beam_ell(t)[1] * 0.8)

    def tine(q, dirv, L, r0, r1=0.0034, bend=0.25, ell=None):
        dirv = Vector(dirv).normalized()
        up = Vector((0, 1, 0))
        pts = catmull([q - dirv * 0.012, q + dirv * (L * 0.5) + up * (L * bend * 0.3), q + dirv * L + up * (L * bend)], 6)
        paths.append(pts)
        tips.append(pts[-1])
        if ell:
            vols.append(sweep([deer_pt(d, tuple(p)) for p in pts], None, seg=12, name='h', lateral=(1, 0, 0), ell=ell))
        else:
            vols.append(sweep([deer_pt(d, tuple(p)) for p in pts], lambda t: (r0 + (r1 - r0) * t ** 0.85) * sc, seg=10, name='h'))
        return pts
    # Kaş küreği: dipten öne ve hafif aşağı, yüzün üstünde dik duran yassı kürek; büyüğünde önde dört parmak
    q0 = at(0.05)
    if big:
        bl = tine(q0, (-sd * 0.22, 0.12, 1.0), 0.15 * k, 0.012, 0.006, bend=0.05,
                  ell=lambda t: (0.009 * sc * (1 - 0.3 * t), (0.011 + 0.006 * sm(t / 0.6)) * sc))
        tine(bl[-1] + V3(0, 0.006, 0), (-sd * 0.1, 0.75, 0.7), 0.045 * k, 0.0065, 0.003, 0.1)      # çatalın üst ucu
        tine(bl[-1] - V3(0, 0.006, 0), (-sd * 0.12, -0.25, 1.0), 0.04 * k, 0.006, 0.003, -0.1)    # alt ucu
    else:
        tine(q0, (-sd * 0.25, 0.25, 1.0), 0.1 * k, 0.011, 0.0035, 0.15)
    # Öne bakan dal: ucu iki uca çatallanır
    bz = tine(at(0.2, 0.5), (sd * 0.12, 0.55, 1.0), 0.19 * k, 0.015, 0.008, 0.12)
    tine(bz[-1], (sd * 0.06, 1.0, 0.35), 0.06 * k, 0.0075, 0.003, 0.1)
    tine(bz[-1], (sd * 0.08, 0.2, 1.0), 0.055 * k, 0.007, 0.003, 0.15)
    # Sırt uçları: ortada geriye iki kısa uç
    tine(at(0.47, -0.6), (sd * 0.25, 0.25, -1.0), 0.1 * k, 0.013, 0.0035, 0.15)
    tine(at(0.6, -0.8), (sd * 0.2, 0.55, -1.0), 0.07 * k, 0.011, 0.0032, 0.2)
    # Kürek uçları: ön kenardan öne-yukarı, tepeden yukarı, arka kenardan geriye-yukarı
    for (t, side, dv, L) in ((0.72, 1.0, (sd * 0.05, 0.5, 1.0), 0.11), (0.8, 1.0, (sd * 0.05, 0.85, 0.75), 0.13),
                             (0.88, 1.0, (sd * 0.04, 1.0, 0.35), 0.12), (0.97, 0.0, (sd * 0.06, 1.0, -0.05), 0.1),
                             (0.86, -1.0, (sd * 0.1, 0.8, -0.75), 0.085)):
        tine(at(t, side), dv, L * k, 0.012, 0.0034, 0.15)
    crown = torus(deer_pt(d, tuple(base + (beam[1] - beam[0]).normalized() * 0.01)), tuple((beam[1] - beam[0]).normalized()),
                  0.03 * sc, 0.009 * sc, 20, 8, name='h')
    displace(crown, lambda g, n: 0.004 * sc * max(0.0, fbm(g * 260.0, 2, i)))                    # pürüzlü taç
    vols.append(crown)
    o = remesh(merge_raw(vols, f'boynuz{i}'), 0.003 * sc, (0.5, 2))
    displace(o, lambda g, n: 0.0006 * sc * fbm(g * 140.0, 2, i + sd))
    decimate_to(o, 3400)
    smart_uv(o, calm=6)
    co = np.array([G(v.co) for v in o.data.vertices])
    pid, tt, tan, _dist = path_info([[Vector(deer_pt(d, tuple(p))) for p in pts] for pts in paths], co)
    tipd = np.min(np.stack([np.linalg.norm(co - np.array(deer_pt(d, tuple(tp))), axis=1) for tp in tips]), axis=0)
    based = np.linalg.norm(co - np.array(deer_pt(d, tuple(base))), axis=1)
    cols = {}
    for vi in range(len(co)):
        c = lerpc(0x3E2C1F, 0x7A5C40, sm((based[vi] / sc - 0.03) / 0.2))
        c = lerpc(c, 0x86694B, 0.15 + 0.15 * fbm(Vector(co[vi]) * 30.0, 2, i))
        cols[vi] = lerpc(c, 0xE2D3B6, sm((0.03 * sc - tipd[vi]) / (0.026 * sc)))
    flows = {vi: flow_enc(tan[vi]) for vi in range(len(co))}
    part(o, lambda g, vi: cols[vi], bone=f'g{i}_bas', mat='boynuz', col2=lambda g, vi: flows[vi], dens=1.3)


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


def bvh_of(o):
    me = o.data
    return BVHTree.FromPolygons([v.co.copy() for v in me.vertices], [tuple(p.vertices) for p in me.polygons])


def conform(bvh, inner, toward, off):
    """İçteki noktadan dışa doğru ışın: yüzeyin dışında off kadar (oyun ekseni). Yüzey bulunmazsa toward."""
    a, b = P(*inner), P(*toward)
    dv = b - a
    ln = dv.length
    dv.normalize()
    loc, _n, _i, _d = bvh.ray_cast(a, dv, ln * 4 + 0.5)
    if loc is None:
        return Vector(toward)
    return Vector(G(loc + dv * off))


def harness(d, body, head):
    """Koşum: kayışlar gövdenin ve başın kabuğuna oturur (içten dışa ışınla). Gerdanlık boynun kesitini sarar, altında beş çıngırak;
    göğüs kayışı, kolan, kadife eyer (altın kordon, halka), sağrı kayışı; yular ve alın kayışı, yanak kayışları, rozetler, gem."""
    i, _x, _y, _z, sc, _t = d
    bb, bh = bvh_of(body), bvh_of(head)
    L = lambda p: Vector(deer_pt(d, tuple(p)))

    def ring(center, axis, a, b, n, off, bvh):
        ax = Vector(axis).normalized()
        u = ax.cross(Vector((0, 1, 0)) if abs(ax.y) < 0.9 else Vector((1, 0, 0))).normalized()
        w = ax.cross(u).normalized()
        c = Vector(center)
        out = []
        for k in range(n):
            th = 2 * math.pi * k / n
            q = c + u * (math.cos(th) * a * 1.4) + w * (math.sin(th) * b * 1.4)
            out.append(conform(bvh, L(c), L(q), off * sc))
        return out, ax, u, w
    # Gerdanlık: boynun kesiti (eksen boyun ekseni), kalın deri, iki kenarında altın şerit, çivili
    C, T, N, a, b = neck_at(0.6)
    pts, ax, u, w = ring(C, T, a, b, 44, 0.012, bb)
    part(sweep([tuple(p) for p in pts], None, seg=10, name='gerdanlik', lateral=tuple(T), ell=lambda t: (0.032 * sc, 0.016 * sc), sq=3.0,
               closed=True, caps=False), HARN, bone=f'g{i}_boyun', mat='deri')
    for s2 in (-1, 1):
        pe, *_ = ring(C + T * (0.03 * s2), T, a, b, 44, 0.017, bb)
        part(sweep([tuple(p) for p in pe], 0.0055 * sc, seg=6, name='gerdan_serit', closed=True, caps=False, lateral=tuple(T)), GOLD, GOLDS,
             bone=f'g{i}_boyun')
    pt, *_ = ring(C, T, a, b, 44, 0.03, bb)
    for p in pt[::3]:
        part(ellipsoid(tuple(p), (0.0075 * sc,) * 3, 8, 6, name='civi'), GOLD, GOLDS, bone=f'g{i}_boyun')
    # Çıngıraklar: gerdanlığın alt yayında (N yönü), aşağı sarkar
    for j in range(5):
        th = math.radians(-36 + 18 * j)
        dirv = (N * math.cos(th) + Vector((1, 0, 0)) * math.sin(th)).normalized()
        q = conform(bb, L(C), L(C + dirv * (max(a, b) * 1.4)), 0.034 * sc) + Vector((0, -0.024 * sc, 0))
        for o, c in sleigh_bell(tuple(q), 0.027 * sc, (0, 1, -0.2)):
            part(o, c, GOLDS, bone=f'g{i}_boyun')
    # Göğüs kayışı: omuzdan omuza göğsün önünden, altın çivili
    br = [conform(bb, L((0, 1.0, 0.22)), L((math.sin(t) * 0.36, 1.0 + 0.05 * math.cos(t) ** 2, 0.22 + 0.4 * math.cos(t))), 0.008 * sc)
          for t in [math.radians(-90 + 10 * k) for k in range(19)]]
    part(strap(br, 0.044 * sc, 0.008 * sc, 'gogus'), HARN, near=[f'g{i}_govde', f'g{i}_boyun'], mat='deri')
    for p in br[1:-1:2]:
        part(ellipsoid(tuple(p + (p - L((0, 1.0, 0.22))).normalized() * 0.007 * sc), (0.0065 * sc,) * 3, 8, 6, name='civi'), GOLD, GOLDS,
             bone=f'g{i}_govde')
    # Kolan: ön bacakların arkasında gövdeyi saran kayış; sırtta kadife eyer, altın kordon, halka; yanlarda toka
    kc = L((0, 0.99, 0.22))
    pk = [conform(bb, kc, L((math.sin(t) * 0.45, 0.99 + math.cos(t) * 0.5, 0.22)), 0.005 * sc) for t in [2 * math.pi * k / 48 for k in range(48)]]
    part(strap(pk, 0.05 * sc, 0.009 * sc, 'kolan', lateral=(0, 0, 1), closed=True), HARN, bone=f'g{i}_govde', mat='deri')
    xs = [k / 12 * 0.42 - 0.21 for k in range(13)]
    top = lambda x, z, off: conform(bb, L((x * 0.4, 1.0, z)), L((x, 1.5, z)), off * sc)
    pad = sweep([tuple(top(x, 0.22, 0.014)) for x in xs], None, seg=12, name='eyer', lateral=(0, 0, 1), ell=lambda t: (0.135 * sc, 0.013 * sc), sq=5.0)
    part(pad, PAD, bone=f'g{i}_govde', mat='kadife')
    for s2 in (-1, 1):
        part(sweep([tuple(top(x, 0.22 + s2 * 0.13, 0.02)) for x in xs], 0.0055 * sc, seg=6, name='kordon'), GOLD, GOLDS, bone=f'g{i}_govde')
    rt = top(0.0, 0.22, 0.06)
    part(torus(tuple(rt), (0, 0, 1), 0.034 * sc, 0.0085 * sc, 18, 7, name='halka'), GOLD, GOLDS, bone=f'g{i}_govde')
    for sd in (1, -1):
        q = conform(bb, kc, L((sd * 0.45, 0.99, 0.22)), 0.012 * sc)
        part(box(tuple(q), (0.012 * sc, 0.07 * sc, 0.06 * sc), name='toka', bev=0.003 * sc), GOLD, GOLDS, bone=f'g{i}_govde')
    # Sağrı kayışı: eyerden kuyruğa sırt boyunca
    back = [conform(bb, L((0, 1.0, z)), L((0, 1.6, z)), 0.008 * sc) for z in [0.08 - k * 0.065 for k in range(12)]]
    part(strap(back, 0.034 * sc, 0.007 * sc, 'sagri', lateral=(1, 0, 0)), HARN, near=[f'g{i}_govde', f'g{i}_kuyruk'], mat='deri')
    # Yular: burun ve alın kayışı (başın kesitini sarar), yanak kayışları, kavşaklarda altın rozet, ağız köşesinde gem halkası
    for (z, y, a2, b2, tl, nm) in ((1.04, 1.565, 0.078, 0.082, -0.26, 'yular'), (0.87, 1.6, 0.106, 0.106, -0.35, 'alin')):
        axh = Vector((0, math.sin(tl), math.cos(tl)))
        pp, *_ = ring(Vector((0, y, z)), axh, a2, b2, 36, 0.004, bh)
        part(strap(pp, 0.022 * sc, 0.006 * sc, nm, lateral=tuple(axh), closed=True), HARN, bone=f'g{i}_bas', mat='deri')
    for sd in (1, -1):
        ck = [conform(bh, L((0, y, z)), L((sd * 0.2, y, z)), 0.006 * sc) for (y, z) in ((1.6, 0.87), (1.585, 0.955), (1.567, 1.04))]
        part(strap(catmull(ck, 4), 0.02 * sc, 0.006 * sc, 'yanak_kayis', lateral=(0, 1, 0)), HARN, bone=f'g{i}_bas', mat='deri')
        for p in (ck[0], ck[2]):
            part(ellipsoid(tuple(p + Vector((sd * 0.006 * sc, 0, 0))), (0.0045 * sc, 0.014 * sc, 0.014 * sc), 12, 10, name='rozet'), GOLD, GOLDS,
                 bone=f'g{i}_bas')
        gq = conform(bh, L((0, 1.536, 1.1)), L((sd * 0.15, 1.536, 1.1)), 0.004 * sc)
        part(torus(tuple(gq), (sd, 0, 0), 0.014 * sc, 0.0035 * sc, 14, 6, name='gem'), GOLD_D, GOLDS, bone=f'g{i}_bas')
    fq = conform(bh, L((0, 1.62, 0.9)), L((0, 1.8, 0.9)), 0.004 * sc)
    part(ellipsoid(tuple(fq), (0.018 * sc, 0.006 * sc, 0.018 * sc), 14, 8, rot=rot_x(-0.35), name='alin_rozet'), GOLD, GOLDS, bone=f'g{i}_bas')


def add_lids(o):
    """Köşe başına kimlik (kopyalar ustanın UV'sini paketlemeden sonra bununla alır; 0 kimliksiz)."""
    n = len(o.data.loops)
    at = o.data.attributes.new('lid', 'INT', 'CORNER')
    at.data.foreach_set('value', np.arange(LID[0], LID[0] + n, dtype=np.int32))
    LID[0] += n


def remap(name, i0, i):
    return name.replace(f'g{i0}_', f'g{i}_', 1) if isinstance(name, str) else name


LID = [1]
for v in (0, 1):
    d0 = DEERS[v]
    rnd = random.Random(500 + v)
    TEMPLATE = []
    body = deer_torso(d0)
    deer_mane(d0, rnd)
    deer_tail(d0, rnd)
    for s in ('L', 'R'):
        deer_leg(d0, s, True)
        deer_leg(d0, s, False)
    head = deer_head(d0, rnd)
    harness(d0, body, head)
    tmpl, TEMPLATE = TEMPLATE, None
    for o, *_ in tmpl:
        add_lids(o)
    # Kopyalar önce (usta henüz bağlanmadı: köşe öbekleri kopyaya geçmesin), usta en son
    for d in reversed(DEERS[v::2]):
        i = d[0]
        k = d[4] / d0[4]
        G0 = np.array([d0[1], -d0[3], d0[2]], np.float32)
        G1 = np.array([d[1], -d[3], d[2]], np.float32)
        for (o, bone, near, power) in tmpl:
            if d is d0:
                ob = o
            else:
                ob = o.copy()
                ob.data = o.data.copy()
                scene.collection.objects.link(ob)
                me = ob.data
                co = np.empty(len(me.vertices) * 3, np.float32)
                me.vertices.foreach_get('co', co)
                me.vertices.foreach_set('co', ((co.reshape(-1, 3) - G0) * k + G1).ravel())
                me.update()
                ob['copy'] = 1
            bind(ob, remap(bone, v, i), [remap(n, v, i) for n in near] if near else None, power)
            MAIN.append(ob)
log('geyikler', len(MAIN), 'kimlik', LID[0])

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
# Yüz, sakal-bıyık-saç, kaşlar, eldivenler ve çizmeler voksel kabuk (üst üste binen kütleler tek yüzey: yanak, göz kapağı, burun,
# tutam araları); ceket, kollar, pantolon kıvrımlı süpürme; kürk kenarlar öbekli.
CUR_GRP = 2
SP_SCALED = SP
SP = lambda x, y, z: SL(x, y, z)
SANTA_MODE = True
GLOVE2, SOLE = 0x2B2320, 0x16100D


def sloc(g):
    """Tasarım noktası (ölçeksiz) → Noel Baba'nın yerel ekseni (kızak başlangıcına göre)."""
    return (g[0] - SLEIGH.x, g[1] - SLEIGH.y, g[2] - SLEIGH.z)


def svol(vols, c, r, rot=None, u=24, v=16):
    vols.append(ellipsoid(SP(*c), r, u, v, rot=rot, name='h'))


def fur_part(base, n, rad, seed, voxel, tris, near=None, bone=None, dens=1.0, keep=None):
    """Kürk kenar: taban (simit, şerit, küre) ve yüzeyine serpilmiş sık, yuvarlak, çoğu gömülü öbekler voksel kabukla tek yumuşak
    kabarık rulo (ayrık topaklar patlamış mısır gibi duruyordu); üstünde ince oyuklar."""
    nm = base.name
    o = remesh(merge_raw(fluff_vols(base, n, rad, seed, stretch=1.05, keep=keep, lift=-0.35), nm), voxel, (0.5, 4))
    displace(o, lambda g, nn: voxel * 0.5 * fbm(Vector(g) * (0.45 / voxel), 2, seed))
    decimate_to(o, tris)
    smart_uv(o)
    part(o, lambda g, vi: lerpc(FUR, 0xE9E3D8, 0.5 + 0.5 * fbm(Vector(g) * 30.0, 2, seed)), near=near, bone=bone, mat='bkurk', dens=dens)


# Gövde: kalçadan boyna dikey kesitli süpürme (göbek önde yuvarlak); kıvrımlar
TORSO = [(0.66, -0.46, 0.2, 0.19), (0.72, -0.45, 0.235, 0.23), (0.82, -0.43, 0.27, 0.27), (0.93, -0.42, 0.275, 0.28),
         (1.04, -0.45, 0.26, 0.25), (1.14, -0.48, 0.24, 0.2), (1.22, -0.5, 0.21, 0.16), (1.29, -0.49, 0.13, 0.11),
         (1.33, -0.48, 0.07, 0.07), (1.37, -0.47, 0.06, 0.06)]
tc = [Vector((0, y, z)) for (y, z, _a, _b) in TORSO]
tell = stations_ell([Vector((0, y, z)) for (y, z, _a, _b) in TORSO], [(z, y, a, b) for (y, z, a, b) in TORSO])
torso = sweep([SP(p.x, p.y, p.z) for p in catmull(tc, 10)], None, seg=44, name='noel_govde', lateral=(1, 0, 0), ell=tell)


def coat_shape(g, n):
    x, y, z = sloc(g)
    th = math.atan2(x, z + 0.44)
    k = 0.0
    if y < 0.885:                                                                         # kemerin altında dikey kıvrımlar
        k += 0.011 * math.sin(th * 7.0 + 0.8 * fbm(Vector(g) * 5.0, 2, 1)) * sm((0.885 - y) / 0.06)
    k += 0.006 * math.sin(y * 95.0 + th * 2.5) * sm((y - 0.95) / 0.02) * sm((1.07 - y) / 0.04)   # kemerin üstünde büzgü
    k += 0.003 * math.sin((y + abs(x) * 1.6) * 48.0) * sm((y - 1.03) / 0.05) * sm((1.24 - y) / 0.05) * abs(math.sin(th))  # çekme
    k -= 0.004 * gauss(abs(x) - 0.2, y - 1.12, z + 0.48, 0.05, 0.08, 0.08)                # koltuk altı
    return k + 0.0018 * fbm(Vector(g) * 25.0, 2, 4)


displace(torso, coat_shape)
# Gövdenin ön yüzü (tasarım ekseni): ortadaki köşelerden ölçülür
TV = [sloc(G(v.co)) for v in torso.data.vertices]


def torso_front(y):
    zs = [z for (x, yy, z) in TV if abs(x) < 0.05 and abs(yy - y) < 0.03]
    return max(zs) if zs else -0.2


part(torso, SUIT, near=['n_kalca', 'n_gogus', 'n_bas'], mat='yun')
# Önde kürk şeridi (kemerin altında ve üstünde): gövdenin ön yüzü boyunca, öbekli
for (y0, y1) in ((0.69, 0.875), (0.955, 1.2)):
    strip = [SP(0, y0 + (y1 - y0) * k / 16, torso_front(y0 + (y1 - y0) * k / 16) + 0.006) for k in range(17)]
    fur_part(sweep(strip, None, seg=16, name='kurk_serit', lateral=(1, 0, 0), ell=lambda t: (0.05, 0.018)), 160, 0.017, 2, 0.0021, 3400,
             near=['n_kalca', 'n_gogus'], keep=lambda p, nn: nn.z > -0.1)
# Kemer (parlak deri) ve altın toka: yuvarlak köşeli çerçeve, dil çubuğu ve dil; kemerin ucu tokadan çıkıp yana uzanır
belt = [SP(math.sin(t) * 0.288, 0.915, -0.421 + math.cos(t) * 0.292) for t in [2 * math.pi * k / 64 for k in range(64)]]
part(strap(belt, 0.064, 0.014, 'kemer', lateral=(0, 1, 0), closed=True, seg=10), BELT, near=['n_kalca'], mat='deri_parlak')
BZ = -0.421 + 0.292 + 0.009


def rrect(cx, cy, hx, hy, r, n=8):
    out = []
    for (qx, qy, a0) in ((hx - r, hy - r, 0), (-(hx - r), hy - r, 90), (-(hx - r), -(hy - r), 180), (hx - r, -(hy - r), 270)):
        for k in range(n):
            a = math.radians(a0 + 90 * k / n)
            out.append((cx + qx + r * math.cos(a), cy + qy + r * math.sin(a)))
    return out


part(sweep([SP(x, y, BZ + 0.006) for (x, y) in rrect(0, 0.915, 0.06, 0.05, 0.017)], None, seg=10, name='toka', closed=True, caps=False,
           lateral=(0, 0, 1), ell=lambda t: (0.0075, 0.0078), sq=3.0), GOLD, GOLDS, bone='n_kalca', dens=1.4)
part(sweep([SP(-0.02, 0.869, BZ + 0.005), SP(-0.02, 0.915, BZ + 0.008), SP(-0.02, 0.961, BZ + 0.005)], 0.0058, seg=10, name='toka'),
     GOLD, GOLDS, bone='n_kalca', dens=1.4)
part(sweep([SP(-0.02, 0.915, BZ + 0.012), SP(0.02, 0.915, BZ + 0.012), SP(0.058, 0.915, BZ + 0.009)], lambda t: 0.0045 * (1 - 0.3 * t), seg=8,
           name='toka_dil'), GOLD_D, GOLDS, bone='n_kalca', dens=1.4)
tip_pts = [SP(math.sin(t) * 0.292, 0.915, -0.421 + math.cos(t) * 0.296 + 0.004) for t in [0.02 + 0.031 * k for k in range(12)]]
part(strap(tip_pts, 0.052, 0.012, 'kemer_uc', lateral=(0, 1, 0), seg=10), BELT, near=['n_kalca'], mat='deri_parlak')
# Ceket eteği: kalçada açılan büzgülü halka, altı kabarık kürk
part(lathe([(0.25, 0.0), (0.255, 0.04), (0.245, 0.1), (0.23, 0.14)], SP(0, 0.66, -0.43), 72, name='etek', pleat=(9, 0.05)), SUIT,
     near=['n_kalca'], mat='yun')
fur_part(torus(SP(0, 0.665, -0.43), (0, 1, 0), 0.26, 0.028, 72, 10, name='etek_kurk'), 440, 0.019, 1, 0.0024, 6400, near=['n_kalca'])
fur_part(torus(SP(0, 1.285, -0.485), (0, 1, 0.15), 0.115, 0.03, 48, 10, name='yaka_kurk'), 230, 0.018, 7, 0.0022, 4200,
         near=['n_gogus', 'n_bas'])
# Kollar: omuzdan bileğe; dirsek içinde hilal kıvrımlar, bilekte büzgü; öbekli kürk manşet; deri eldiven (voksel kabuk)
for s, sd in (('L', 1), ('R', -1)):
    sh, el, wr = Vector((sd * 0.19, 1.23, -0.5)), Vector((sd * 0.3, 0.99, -0.4)), Vector((sd * 0.2, 1.0, -0.13))
    arm_pts = catmull([sh, Vector((sd * 0.27, 1.12, -0.46)), el, Vector((sd * 0.27, 0.98, -0.26)), wr], 10)
    ao = sweep([SP(p.x, p.y, p.z) for p in arm_pts], lambda t: 0.082 - 0.03 * t, seg=26, name=f'kol{s}')
    inside = ((sh + wr) * 0.5 - el).normalized()

    def sleeve(g, n, el=el, wr=wr, inside=inside):
        q = Vector(sloc(g))
        de, dw = (q - el).length, (q - wr).length
        nn = Vector(n)
        k = -0.009 * max(0.0, nn.dot(inside) + 0.2) * math.exp(-(de / 0.075) ** 2) * (0.5 + 0.5 * math.sin(de * 120.0))
        k += 0.0035 * math.exp(-(dw / 0.06) ** 2) * math.sin(dw * 110.0)
        return k + 0.0018 * fbm(Vector(g) * 30.0, 2, 6)
    displace(ao, sleeve)
    part(ao, SUIT, near=['n_gogus', f'n_kol{s}', f'n_onkol{s}'], mat='yun')
    fur_part(torus(SP(sd * 0.2, 1.0, -0.13), (sd * -0.55, 0.05, 1), 0.063, 0.021, 40, 10, name='manset'), 140, 0.014, 8 + sd, 0.0019, 3000,
             near=[f'n_onkol{s}', f'n_el{s}'])
    # Eldiven: avuç, parmak boğumları (sağ el dizgini tutan yumruk, sol el gevşek), baş parmak, bilekte kısa konç
    D = Vector((-sd * 0.15, 0.0, 1.0)).normalized()
    U = Vector((0.0, 1.0, 0.0))
    inner = Vector((-sd, 0.0, 0.0))
    Hc = Vector((sd * 0.185, 1.0, -0.062))
    fist = sd < 0
    vols = []
    svol(vols, tuple(Hc), (0.041, 0.027, 0.05), facing(D, U))
    svol(vols, tuple(Hc - D * 0.05), (0.034, 0.03, 0.03), facing(D, U))                      # bilek
    vols.append(sweep([SP(*(Hc - D * 0.05)), SP(*(Hc - D * 0.095))], lambda t: 0.036 + 0.007 * t, seg=20, name='h'))   # konç
    curl_ = (math.radians(82), math.radians(95), math.radians(70)) if fist else (math.radians(22), math.radians(28), math.radians(20))
    for f, (lat, ln, rr) in enumerate(((-0.026, 1.0, 0.0102), (-0.008, 1.08, 0.0105), (0.01, 1.02, 0.0099), (0.027, 0.84, 0.0089))):
        k0 = Hc + D * 0.045 + U * 0.004 + inner * (-lat)
        segs = (0.032 * ln, 0.024 * ln, 0.02 * ln)
        pts, p, ang = [k0 - D * 0.012, k0], k0, 0.0
        for a, l in zip(curl_, segs):
            ang += a
            p = p + (D * math.cos(ang) - U * math.sin(ang)) * l
            pts.append(p)
        vols.append(sweep([SP(*q) for q in catmull(pts, 4)], lambda t, rr=rr: rr * (1.0 - 0.18 * t), seg=14, name='h'))
        svol(vols, tuple(k0 + U * 0.004), (rr * 0.9, rr * 0.75, rr * 0.9), None, 12, 8)                       # boğum
    tb = Hc + inner * 0.034 - U * 0.008 - D * 0.012
    tpts = ([tb, tb + D * 0.028 + inner * 0.006 - U * 0.004, tb + D * 0.05 - inner * 0.004 - U * 0.002,
             tb + D * 0.062 - inner * 0.016 + U * 0.006] if fist else
            [tb, tb + D * 0.03 + inner * 0.01 - U * 0.006, tb + D * 0.055 + inner * 0.012 - U * 0.01])
    vols.append(sweep([SP(*q) for q in catmull(tpts, 4)], lambda t: 0.0118 * (1.0 - 0.15 * t), seg=14, name='h'))
    hc_ = Vector(P(*SP(*Hc)))
    for vo in vols:                                                                   # eldiven elden biraz iri (kalın deri, astar)
        for vv in vo.data.vertices:
            vv.co = hc_ + (vv.co - hc_) * 1.12
    glove = remesh(merge_raw(vols, f'eldiven{s}'), 0.0016, (0.5, 2))

    def stitch(g, n, Hc=Hc, D=D, U=U, inner=inner):
        q = Vector(sloc(g)) - Hc
        along = q.dot(D)
        if Vector(n).dot(U) < 0.4 or not (-0.04 < along < 0.04):
            return 0.0
        lat = q.dot(inner)
        return -0.0007 * sum(math.exp(-((lat - c) / 0.0013) ** 2) for c in (-0.014, 0.0, 0.014)) * sm((0.04 - abs(along)) / 0.015)
    displace(glove, stitch)
    decimate_to(glove, 4500)
    smart_uv(glove)
    part(glove, lambda g, vi: lerpc(GLOVE2, 0x3A2E28, 0.3 + 0.3 * fbm(Vector(g) * 40.0, 2, 3)), bone=f'n_el{s}', mat='deri', dens=1.4)
    # Bacaklar: pantolon (diz içinde ve çizme üstünde kıvrımlar)
    leg = catmull([Vector((sd * 0.11, 0.71, -0.45)), Vector((sd * 0.115, 0.73, -0.22)), Vector((sd * 0.12, 0.74, -0.04)),
                   Vector((sd * 0.125, 0.62, 0.03)), Vector((sd * 0.13, 0.47, 0.08))], 10)
    lo = sweep([SP(p.x, p.y, p.z) for p in leg], lambda t: 0.115 - 0.045 * t, seg=26, name=f'bacak{s}')
    knee = Vector((sd * 0.12, 0.74, -0.04))

    def trouser(g, n, knee=knee):
        q = Vector(sloc(g))
        dk = (q - knee).length
        k = -0.005 * math.exp(-(dk / 0.07) ** 2) * (0.5 + 0.5 * math.sin(dk * 110.0)) * max(0.0, -Vector(n).y + 0.2)
        k += 0.004 * sm((0.66 - q.y) / 0.03) * sm((q.y - 0.6) / 0.02) * math.sin(q.y * 160.0 + 3 * fbm(Vector(g) * 8.0, 2, 4))
        return k + 0.0018 * fbm(Vector(g) * 30.0, 2, 9)
    displace(lo, trouser)
    part(lo, SUIT, near=['n_kalca', f'n_uyluk{s}', f'n_baldir{s}'], mat='yun')
    # Çizme: konç, ayak, burun, topuk ve taban tek kabuk; bilekte kırışık, taban çizgisi
    vols = [sweep([SP(*q) for q in catmull([Vector((sd * 0.125, 0.615, 0.034)), Vector((sd * 0.128, 0.54, 0.06)),
                                            Vector((sd * 0.13, 0.47, 0.085))], 4)], lambda t: 0.08 - 0.006 * t, seg=24, name='h')]
    # Ayak: topuktan buruna kesitli süpürme (burun yuvarlak), altında ayağın çizgisinden biraz taşan taban, arkada alçak topuk
    FW = pchip([0.0, 0.3, 0.62, 0.85, 1.0], [0.05, 0.064, 0.067, 0.06, 0.04])
    FH = pchip([0.0, 0.3, 0.62, 0.85, 1.0], [0.05, 0.056, 0.044, 0.036, 0.024])
    fpath = [Vector((sd * 0.13, 0.452 + 0.01 * math.sin(math.pi * min(1.0, t * 1.6)) - 0.012 * t, 0.035 + 0.28 * t))
             for t in [k / 14 for k in range(15)]]
    vols.append(sweep([SP(*q) for q in fpath], None, seg=24, name='h', lateral=(1, 0, 0), sq=2.6, ell=lambda t: (FW(t), FH(t))))
    svol(vols, (sd * 0.13, 0.442, 0.3), (0.042, 0.03, 0.034))                                  # burnun ucu
    svol(vols, (sd * 0.128, 0.455, 0.042), (0.044, 0.046, 0.034))                              # topuk
    # taban: ayağın taban çizgisinden yalnız birkaç mm taşar (eskisi ayaktan geniş düz tahtaydı); topukta 3 cm ökçe
    SW = pchip([0.028, 0.07, 0.12, 0.2, 0.27, 0.325], [0.04, 0.047, 0.055, 0.063, 0.05, 0.022])
    sole = [Vector((sd * 0.13, 0.413, 0.028 + 0.297 * t)) for t in [k / 16 for k in range(17)]]
    vols.append(sweep([SP(*q) for q in sole], None, seg=20, name='h', lateral=(1, 0, 0), sq=4.0,
                      ell=lambda t: (SW(0.028 + 0.297 * t), 0.008 + 0.008 * sm((0.3 - t) / 0.06))))
    boot = remesh(merge_raw(vols, f'cizme{s}'), 0.0022, (0.5, 2))

    def boot_shape(g, n):
        x, y, z = sloc(g)
        k = -0.0022 * max(0.0, math.sin(y * 170.0)) * sm((y - 0.47) / 0.02) * sm((0.56 - y) / 0.02) * max(0.0, Vector(n).z + 0.3)
        k -= 0.0012 * math.exp(-((y - 0.421) / 0.0015) ** 2)
        return k + 0.0004 * fbm(Vector(g) * 60.0, 2, 11)
    displace(boot, boot_shape)
    decimate_to(boot, 4500)
    smart_uv(boot)
    part(boot, lambda g, vi: SOLE if SPI(g)[1] < 0.4195 else lerpc(BOOT, 0x2A2220, 0.25 + 0.25 * fbm(Vector(g) * 25.0, 2, 5)),
         near=[f'n_baldir{s}', f'n_ayak{s}'], mat='deri_parlak', power=6, dens=1.1)
    fur_part(torus(SP(sd * 0.125, 0.615, 0.036), (0, 1, 0.25), 0.084, 0.023, 48, 10, name='cizme_kurk'), 160, 0.015, 11 + sd, 0.002, 3000,
             near=[f'n_baldir{s}'])

# ---------------------------------------------------------------- baş
HC = (0, 1.44, -0.47)
EYE_C = (0.035, 1.467, -0.3895)
fv = []
svol(fv, HC, (0.1, 0.11, 0.1), None, 40, 30)
for sd in (1, -1):
    ex, ey, ez = sd * EYE_C[0], EYE_C[1], EYE_C[2]
    svol(fv, (sd * 0.053, 1.428, -0.392), (0.034, 0.029, 0.026))                          # elmacık (gülümseyen, dolgun)
    svol(fv, (sd * 0.034, 1.492, -0.381), (0.03, 0.011, 0.015), rot_z(sd * -0.15))        # kaş kemeri
    svol(fv, (sd * 0.018, 1.428, -0.364), (0.012, 0.011, 0.012))                          # burun kanadı
    svol(fv, (ex, ey + 0.0122, ez + 0.0008), (0.0185, 0.0078, 0.0128), rot_z(sd * 0.08))  # üst göz kapağı
    svol(fv, (ex, ey - 0.0112, ez), (0.017, 0.0068, 0.0122), rot_z(sd * -0.06))           # alt göz kapağı (gülerken kalkık)
    svol(fv, (sd * 0.1, 1.445, -0.475), (0.013, 0.03, 0.022))                             # kulak
svol(fv, (0, 1.437, -0.36), (0.025, 0.024, 0.025))                                        # burun yumrusu
svol(fv, (0, 1.464, -0.371), (0.011, 0.024, 0.012))                                       # burun sırtı
svol(fv, (0, 1.388, -0.371), (0.02, 0.0075, 0.01))                                        # alt dudak
face = remesh(merge_raw(fv, 'yuz'), 0.0019, (0.5, 2))
cut_faces(face, lambda g: sloc(g)[2] > -0.52 and sloc(g)[1] > 1.355)                      # ense ve çene sakalın, saçın içinde


def face_shape(g, n):
    x, y, z = sloc(g)
    ax = abs(x)
    k = 0.0
    if ax > 0.048:                                                                         # kaz ayağı
        ang = math.atan2(y - 1.466, ax - 0.05)
        r = math.hypot(y - 1.466, ax - 0.05)
        k -= 0.0008 * max(0.0, math.sin(ang * 9.0)) ** 2 * sm((r - 0.005) / 0.004) * sm((0.03 - r) / 0.012) * (1 if ang > -1.2 else 0)
    k -= 0.0045 * gauss(ax - 0.012, y - 1.424, z + 0.352, 0.0055, 0.004, 0.006)            # burun deliği
    k -= 0.0012 * gauss(x, y - 1.3955, z + 0.366, 0.024, 0.0018, 0.02)                     # ağız çizgisi
    k -= 0.0009 * gauss(ax - 0.06, y - 1.4, z + 0.375, 0.008, 0.02, 0.01)                  # gülme çizgisi
    return k + 0.00025 * fbm(Vector(g) * 110.0, 2, 3)


displace(face, face_shape)
decimate_to(face, 14000)
smart_uv(face)


def face_col(g, _vi):
    x, y, z = SPI(g)
    ax = abs(x)
    c = lerpc(SKIN, 0xEFC6AE, sm((y - 1.47) / 0.04))                                       # açık alın
    c = lerpc(c, CHEEK, 0.85 * math.exp(-((ax - 0.056) ** 2 / 0.022 ** 2 + (y - 1.425) ** 2 / 0.02 ** 2)))   # al yanaklar
    c = lerpc(c, 0xD9705F, 0.9 * math.exp(-(x ** 2 + (y - 1.437) ** 2 + (z + 0.338) ** 2) / 0.016 ** 2))   # kırmızı burun ucu
    c = lerpc(c, NOSE, 0.6 * math.exp(-(x ** 2 / 0.025 ** 2 + (y - 1.44) ** 2 / 0.03 ** 2)) * sm((z + 0.37) / 0.01))
    c = lerpc(c, 0xC0675F, sm((0.0085 - math.hypot(x / 2.2, y - 1.388)) / 0.002))          # alt dudak
    e = math.hypot(ax - EYE_C[0], (y - EYE_C[1]) * 1.4)
    c = lerpc(c, 0xD49A88, 0.45 * sm((0.024 - e) / 0.01))                                  # göz çevresi pembe
    return c


part(face, face_col, bone='n_bas', mat='ten', dens=2.4)
for sd in (1, -1):
    ec = Vector((sd * EYE_C[0], EYE_C[1], EYE_C[2]))
    fwd = Vector((sd * -0.06, -0.04, 1.0)).normalized()

    def ecol(g, _vi, ec=ec, fwd=fwd):
        q = (Vector(SPI(g)) - ec).normalized()
        a = math.degrees(math.acos(max(-1.0, min(1.0, q.dot(fwd)))))
        if a < 9.0:
            return 0x0B0909                                                                 # göz bebeği
        if a < 24.0:
            return lerpc(lerpc(0x5D86AE, 0x3C5E82, sm((a - 12.0) / 6.0)), 0x24364E, sm((a - 19.0) / 5.0))   # mavi iris, koyu kenar
        if a < 26.5:
            return 0x283040                                                                 # limbus
        return lerpc(0xF2EDE6, 0xD6C6BC, sm((a - 55.0) / 35.0))                             # ak (kenara doğru gölgeli)
    part(ellipsoid(SP(*ec), (0.0122, 0.0122, 0.0122), 32, 24, rot=rot_x(math.pi / 2), name='noel_goz'), ecol, bone='n_bas', mat='goz',
         dens=3.2)
    # Gözlük: altın tel çerçeve, köprü, burun yastığı, sap kulağa
    part(torus(SP(sd * 0.037, 1.468, -0.352), (0, 0, 1), 0.022, 0.0021, 48, 6, name='gozluk'), GOLD, GOLDS, bone='n_bas', dens=1.5)
    part(sweep([SP(sd * 0.059, 1.47, -0.355), SP(sd * 0.085, 1.469, -0.395), SP(sd * 0.1, 1.464, -0.455)], 0.0021, seg=6, name='gozluk_sap'),
         GOLD, GOLDS, bone='n_bas')
    part(ellipsoid(SP(sd * 0.011, 1.452, -0.357), (0.002, 0.005, 0.0035), 10, 8, name='gozluk_yastik'), GOLD_D, GOLDS, bone='n_bas')
    # Kaşlar: gür, dışa ve yukarı taranmış beyaz tutamlar (voksel kabuk)
    vols = []
    rbw = random.Random(31 + sd)
    for j in range(9):
        t = j / 8
        root = Vector((sd * (0.01 + 0.054 * t), 1.488 + 0.007 * math.sin(t * math.pi) + rbw.uniform(-0.002, 0.002), -0.371 - 0.016 * t * t))
        tip = root + Vector((sd * (0.016 + 0.012 * t), 0.006 + 0.009 * t, -0.005 - 0.005 * t))
        mid = root.lerp(tip, 0.5) + Vector((0, 0.004, 0.004))
        r0 = 0.0052 + 0.0012 * math.sin(t * math.pi)
        vols.append(sweep([SP(*q) for q in catmull([root - (tip - root) * 0.2, root, mid, tip], 4)], lambda u, r0=r0: r0 * max(0.18, 1 - u ** 1.4),
                          seg=12, name='h'))
    brow = remesh(merge_raw(vols, 'kas'), 0.0011, (0.5, 2))
    displace(brow, lambda g, n: 0.0004 * fbm(Vector((g[0] * 60.0, g[1] * 400.0, g[2] * 400.0)), 2, 7))
    decimate_to(brow, 2000)
    smart_uv(brow)
    part(brow, lambda g, vi: lerpc(BEARD, BEARD_D, 0.25 + 0.3 * fbm(Vector(g) * 200.0, 2, 2)), bone='n_bas', mat='kil',
         col2=flowc(brow, lambda g, sd=sd: (sd * 1.0, 0.45, -0.2)), dens=1.6)
part(sweep([SP(0.016, 1.471, -0.351), SP(0, 1.476, -0.349), SP(-0.016, 1.471, -0.351)], 0.0021, seg=6, name='gozluk_kopru'), GOLD, GOLDS,
     bone='n_bas')

# ---------------------------------------------------------------- sakal, bıyık, favoriler, saç: tek kabuk (tutamlar birbirine kaynar)
BV = [((0, 1.3, -0.4), (0.115, 0.1, 0.07)), ((0, 1.2, -0.39), (0.13, 0.12, 0.075)), ((0, 1.12, -0.375), (0.075, 0.08, 0.055)),
      ((0.085, 1.36, -0.43), (0.045, 0.075, 0.06)), ((-0.085, 1.36, -0.43), (0.045, 0.075, 0.06))]
HAIRV = [((0.098, 1.43, -0.46), (0.026, 0.06, 0.045)), ((-0.098, 1.43, -0.46), (0.026, 0.06, 0.045)), ((0, 1.445, -0.54), (0.118, 0.095, 0.08)),
         ((0.1, 1.45, -0.5), (0.03, 0.065, 0.055)), ((-0.1, 1.45, -0.5), (0.03, 0.065, 0.055))]


def beard_z(x, y):
    """Sakal kütlesinin ön yüzü (tasarım ekseni); dışındaysa None."""
    best = None
    for (c, r) in BV:
        a = 1 - ((x - c[0]) / r[0]) ** 2 - ((y - c[1]) / r[1]) ** 2
        if a > 0:
            z = c[2] + r[2] * math.sqrt(a)
            best = z if best is None else max(best, z)
    return best


def beard_path(x0, y0, L, sway, ph, drift, conv, lift):
    """Tutamın yolu: kök kütlenin içinden çıkar, yüzeyi izler, kütlenin altında serbest sarkar."""
    pts, zl = [], beard_z(x0, y0)
    for k in range(13):
        t = k / 12 * 1.04 - 0.04
        x = x0 * (1 + 0.1 * t - conv * t * t) + drift * t + sway * math.sin(ph + 1.7 * math.pi * t)
        y = y0 - L * t
        z = beard_z(x, y)
        zl = z if z is not None else zl - 0.007
        rise = sm((t + 0.04) / 0.22)
        pts.append(Vector(SP(x, y, zl + lift * rise - 0.012 * (1 - rise))))
    return pts


bvols = []
for (c, r) in BV + HAIRV:
    svol(bvols, c, r, None, 28, 20)
rb = random.Random(77)
NB_ = 0
# Tutam sıraları: (kök y, sayı, yarı genişlik, boy, toplanma). Üst sıra yanaklarda (alt dudağın altı açık), alt sıralar ortaya toplanıp
# sivri uçla biter, uçları dışa ya da içe kıvrılır. Her tutamın üstünde ince bir ikinci tutam (yüzey kabarık, oyuklu).
ROWS = [(1.392, 6, 0.125, 0.1, 0.0), (1.345, 8, 0.14, 0.13, 0.05), (1.29, 8, 0.15, 0.15, 0.12), (1.23, 7, 0.13, 0.165, 0.2),
        (1.17, 5, 0.085, 0.16, 0.28), (1.12, 3, 0.04, 0.14, 0.34)]
CLUMP = lambda t: max(0.08, 1 - t ** 2.0) ** 0.7 * (0.45 + 0.55 * sm(t / 0.2))
for ri, (y0, cnt, span, Lb, conv) in enumerate(ROWS):
    step = 2 * span / cnt
    for c in range(cnt):
        x0 = -span + step * (c + 0.5) + rb.uniform(-0.12, 0.12) * step
        if ri == 0 and abs(x0) < 0.035:
            x0 = math.copysign(0.04, x0 if x0 else 1.0)
        y0j = y0 + rb.uniform(-0.008, 0.008)
        while beard_z(x0, y0j) is None and abs(x0) > 0.02:
            x0 *= 0.92
        if beard_z(x0, y0j) is None:
            continue
        L = Lb * rb.uniform(0.88, 1.12) * (1.0 - 0.32 * (abs(x0) / span) ** 2)               # yanlar kısa: alt uç yuvarlak V
        sway, ph, drift = rb.uniform(-0.01, 0.01), rb.uniform(0, 6.28), rb.uniform(-0.01, 0.01)
        w = step * rb.uniform(0.55, 0.62)
        curly = ri >= 3 or (ri == 2 and rb.random() < 0.5)
        R, turns = rb.uniform(0.011, 0.016), rb.uniform(0.7, 1.0)
        out = (x0 * 2.0 + rb.uniform(-0.05, 0.05), 0.0, 1.0) if c % 2 or ri < 4 else (-x0 * 2.0, 0.0, 1.0)
        pts = beard_path(x0, y0j, L, sway, ph, drift, conv, 0.002)
        bvols.append(lock(pts, R, turns if curly else 0.0, w, out, seg=14, name='h', flat=0.62, lateral=(1, 0, 0), taper=CLUMP))
        NB_ += 1
        if ri in (1, 2, 3):
            xs = x0 + rb.uniform(-0.3, 0.3) * w
            pts = beard_path(xs, y0j - 0.01, L * rb.uniform(0.85, 1.0), sway * 1.2, ph + 0.5, drift, conv, 0.008)
            bvols.append(lock(pts, R * 0.8, turns if curly else 0.0, w * 0.55, out, seg=12, name='h', flat=0.6, lateral=(1, 0, 0), taper=CLUMP))
            NB_ += 1
# Bıyık: burnun altından iki yana taranmış, uçta yukarı kıvrılan kalın tutamlar ve altlarında kütle
for sd in (1, -1):
    svol(bvols, (sd * 0.04, 1.404, -0.364), (0.042, 0.014, 0.018), rot_z(sd * 0.3))
    rm_ = random.Random(40 + sd)
    for j in range(5):
        dy, dz = -0.0032 * j + rm_.uniform(-0.0015, 0.0015), -0.003 * j
        path = catmull([Vector((sd * (0.004 + 0.005 * j), 1.414 + dy, -0.352 + dz)), Vector((sd * 0.035, 1.406 + dy, -0.356 + dz)),
                        Vector((sd * 0.068, 1.395 + dy, -0.37 + dz)), Vector((sd * (0.096 + 0.004 * j), 1.39 + dy * 0.6, -0.388 + dz))], 4)
        bvols.append(lock([Vector(SP(*p)) for p in path], 0.009 + 0.002 * rm_.random(), 0.85 + 0.3 * rm_.random(), 0.0135 - 0.001 * j, (0, 1, 0),
                          seg=14, name='h', flat=0.6, lateral=(0, 1, 0)))
        NB_ += 1
# Saç: şapkanın altından ensede ve kulak üstünde sarkan bukleler
for j in range(15):
    a = math.radians(-115 + 230 * j / 14)
    root = Vector((math.sin(a) * 0.1, 1.48 + rb.uniform(-0.01, 0.01), -0.475 - math.cos(a) * 0.07))
    down = Vector((math.sin(a) * 0.35, -1.0, -0.3 * math.cos(a)))
    side = Vector((math.sin(a), 0.0, -math.cos(a)))
    L = rb.uniform(0.07, 0.1)
    path = [Vector(SP(*(root + down.normalized() * (L * t) + side * (0.006 * math.sin(math.pi * t))))) for t in (0.0, 0.3, 0.6, 1.0)]
    bvols.append(lock(catmull(path, 3), rb.uniform(0.01, 0.014), 0.9, 0.014, tuple(side), seg=12, name='h', flat=0.7, lateral=None))
    NB_ += 1
log('sakal tutamı', NB_)
beard = remesh(merge_raw(bvols, 'sakal'), 0.0021, (0.5, 2))


def must(g):
    x, y, z = sloc(g)
    return sm((y - 1.372) / 0.01) * sm((1.428 - y) / 0.01) * sm((z + 0.4) / 0.015)


def beard_grooves(g, n):
    x, y, z = sloc(g)
    m = must(g)
    gb = fbm(Vector((x * 210.0, y * 24.0, z * 210.0)), 2, 5)
    gm = fbm(Vector((x * 24.0, y * 210.0, z * 210.0)), 2, 6)
    return 0.0011 * (gb * (1 - m) + gm * m)


displace(beard, beard_grooves)
decimate_to(beard, 38000)
smart_uv(beard)


def beard_flow(g):
    x, y, z = SPI(g)
    m = sm((y - 1.372) / 0.01) * sm((1.428 - y) / 0.01) * sm((z + 0.4) / 0.015)
    if z < -0.47 or y > 1.43:
        return (0.0, -1.0, -0.25)                                                       # saç
    return (math.copysign(1.0, x) * m - x * 0.8 * (1 - m), -0.3 * m - (1 - m), 0.1 * (1 - m))


def beard_col(g, _vi):
    x, y, z = SPI(g)
    c = lerpc(BEARD, 0xEEEAE3, 0.5 + 0.5 * fbm(Vector(g) * 25.0, 2, 3))
    c = lerpc(c, 0xEDE3D0, 0.5 * math.exp(-(x ** 2 / 0.03 ** 2 + (y - 1.39) ** 2 / 0.02 ** 2)))      # ağız çevresi hafif sarımsı
    return lerpc(c, 0xE4E0DA, sm((-0.47 - z) / 0.04))                                      # ense saçı biraz gri


def beard_w(g):
    y = SPI(g)[1]
    w = 0.6 * sm((1.36 - y) / 0.2)
    return {'n_bas': 1.0 - w, 'n_gogus': w}


part(beard, beard_col, bone=bind_by(beard_w), mat='kil', col2=flowc(beard, beard_flow), dens=1.25)
# Şapka: yumuşak kadife külah önce yükselir, sonra arkaya ve sola devrilip sarkar; bükülme içinde kıvrımlar; kabarık kürk bant, ponpon
HAT = catmull([Vector(v) for v in ((0.0, 1.528, -0.475), (0.003, 1.605, -0.49), (0.018, 1.672, -0.52), (0.05, 1.712, -0.57),
                                    (0.09, 1.698, -0.63), (0.12, 1.648, -0.675), (0.138, 1.588, -0.7))], 10)
HR = pchip([0.0, 0.12, 0.3, 0.45, 0.6, 0.75, 0.9, 1.0], [0.104, 0.1, 0.084, 0.066, 0.049, 0.035, 0.024, 0.017])
hat = sweep([SP(*p) for p in HAT], None, seg=48, name='sapka', lateral=(1, 0, 0),
            ell=lambda t: (HR(t), HR(t) * (1 - 0.3 * sm((t - 0.3) / 0.4))))
HL = [0.0]
for k in range(1, len(HAT)):
    HL.append(HL[-1] + (HAT[k] - HAT[k - 1]).length)


def hat_folds(g, n):
    q = Vector(sloc(g))
    k = min(range(len(HAT)), key=lambda j: (HAT[j] - q).length)
    t = HL[k] / HL[-1]
    j0, j1 = max(k - 3, 0), min(k + 3, len(HAT) - 1)
    curv = HAT[j1] + HAT[j0] - HAT[k] * 2
    radial = (q - HAT[k]).normalized()
    inside = max(0.0, radial.dot(curv.normalized())) if curv.length > 1e-6 else 0.0
    bend = sm((t - 0.25) / 0.1) * sm((0.8 - t) / 0.1)
    k_ = -0.006 * bend * inside * (0.5 + 0.5 * math.sin(HL[k] * 95.0 + 2.0 * fbm(q * 20.0, 2, 3)))
    return k_ + 0.0022 * fbm(q * 18.0, 2, 8) * sm((t - 0.08) / 0.1)


displace(hat, hat_folds)
part(hat, SUIT, bone='n_bas', mat='kadife')
fur_part(torus(SP(0, 1.553, -0.475), (0, 1, 0.12), 0.108, 0.028, 64, 10, name='sapka_kurk'), 300, 0.019, 9, 0.0022, 5400, bone='n_bas')
fur_part(ellipsoid(SP(0.142, 1.552, -0.712), (0.036, 0.036, 0.036), 20, 14, name='ponpon'), 130, 0.019, 10, 0.0022, 3400, bone='n_bas')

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
        strand = b.noise(b.mapping(co, stretch), 1.0, 2.0, 0.55)     # az kat: ince katlar dokuda örneklenmiyor, karınca gibi
        iso = b.noise(co, 30.0, 2.0, 0.55)
        facing = b.math('ABSOLUTE', b.sepx(b.node('ShaderNodeNewGeometry').outputs['Normal'])[ax])
        strand = b.mad(b.ramp(facing, 0.35, 0.75), b.math('SUBTRACT', iso, strand), strand)
        clump = b.noise(co, 22.0, 2.0)
        fine = b.noise(co, 60.0, 1.0)                     # 140/m pikselden inceydi (baş: ~4,4 mm/piksel)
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


def flow_streak(b, c2, co, scale, length, k=7, detail=1.0, rough=0.5):
    """Kıl yönünde çizgili gürültü 0..1 (ortası ~0,5): yönsüz gürültü kılın yönünde (f: Col2, 0..1'e kaydırılmış işaretli birim
    vektör, Blender ekseni) length boyunca k noktada ortalanır; çizginin eni 1/scale, boyu ~length (m). Konumdan bağımsız: eski
    yöntem (kıl yönünde ölçeklenmiş koordinat) nesne merkezinden uzaklıkla akış yönündeki küçük değişimleri büyütüyordu; Noel Baba
    merkezden ~6 m uzakta, sakal, post ve boynuz zikzaklı, buruşuk bir karmaşaya dönüyordu. Ortalamada sapma azalır (~1/√k):
    kullanan ramp ile germelidir."""
    f = b.vop('NORMALIZE', b.vop('SUBTRACT', b.vk(c2, 2.0), (1.0, 1.0, 1.0)))
    acc = None
    for i in range(k):
        off = (i - (k - 1) / 2) * length / (k - 1)
        n = b.noise(b.vop('ADD', co, b.vk(f, off)), scale, detail, rough)
        acc = n if acc is None else b.math('ADD', acc, n)
    return b.mul(acc, 1.0 / k)


def fur_terms(b, c2, co, strand, clump, detail=1.0):
    """Kıl (ince, uzun) ve öbek (kalın, uzun) değerleri 0..1. strand, clump: (ölçek 1/m, çizgi boyu m)."""
    s = b.ramp(flow_streak(b, c2, co, strand[0], strand[1], 7, detail), 0.4, 0.6)
    cl = b.ramp(flow_streak(b, c2, co, clump[0], clump[1], 7, 0.0), 0.42, 0.58)
    return s, cl


def p_post(b, c, c2, co):
    """Geyik postu: kıl yönünde uzayan tel demetleri (en ~38 mm, boy ~12 cm) ve öbekler; aralar biraz koyu, uçlar açık. Desen
    dokunun örnekleyebileceği boyda (gövdede piksel ~7 mm). Eskiden 13 mm'lik teller, 6 kat ayrıntı ve 4 mm'lik benek pikselden
    inceydi ve kıl yönü konumla büyüyordu (flow_streak): post havlu gibi kıvırcık, yakında karıncalı görünüyordu."""
    s, cl = fur_terms(b, c2, co, (26.0, 0.12), (9.0, 0.32), 0.0)
    fine = b.noise(co, 55.0, 1.0)
    t = b.mad(s, 0.6, b.mad(cl, 0.3, b.mul(fine, 0.1)))
    return tone(b, c, t, 0.78, 0.36), b.mad(t, -0.12, 0.92), 0.0, b.mad(s, 0.0024, b.mul(cl, 0.0012)), 1.0


def p_kil(b, c, c2, co):
    """Noel Baba'nın sakalı, bıyığı, kaşları, saçı: kıl yönünde uzun oluklar (en ~23 mm, boy ~7 cm) ve tutamlar, aralarında hafif
    gölge; beyaz, mat. Oluklar dokunun örnekleyebileceği boyda (sakalda piksel ~3,5 mm). Eskiden 6 mm'lik teller, 8 kat ayrıntı ve
    konumla büyüyen kıl yönü (flow_streak): pişirilen normal her pikselde başka yöne dönüyor, sakal yakında buruşuk kâğıt gibi
    gri benekli görünüyordu; uzakta benekler ortalanıp sakalı griye çekiyordu."""
    s, cl = fur_terms(b, c2, co, (44.0, 0.07), (14.0, 0.2), 0.0)
    t = b.mad(s, 0.7, b.mul(cl, 0.3))
    warm = b.vop('MULTIPLY', c, (0.95, 0.93, 0.9))
    base = b.vlerp(warm, c, b.mad(t, 0.6, 0.4))
    return tone(b, base, t, 0.9, 0.14), b.mad(t, -0.08, 0.8), 0.0, b.mad(s, 0.0022, b.mul(cl, 0.001)), 1.0


def p_boynuz(b, c, c2, co):
    """Boynuz: dal boyunca oluklar (Col2 dal yönü), dipte inci gibi kabarcıklar; uçlar (açık renk) cilalı. Oluk ve kabarcık dokunun
    örnekleyebileceği boyda (boynuzda piksel ~5 mm: oluk aralığı ~25 mm, kabarcık ~14 mm); eskiden pikselden inceydi, yakında buruşuk
    ve beyaz çizikli görünüyordu."""
    g = b.ramp(flow_streak(b, c2, co, 40.0, 0.07, 7, 0.0), 0.4, 0.6)
    pw = b.ramp(b.sepx(c)[0], 0.45, 0.05)                                   # dipte (koyu) 1, uçta 0
    pearl = b.mul(b.ramp(b.vor(co, 70.0), 0.0, 0.45, 1.0, 0.0), pw)
    var = b.noise(co, 12.0, 2.0)
    base = b.vk(tone(b, c, g, 0.8, 0.3), b.mad(var, 0.14, b.mad(pearl, 0.1, 0.88)))
    return base, b.mad(pw, 0.26, b.mad(g, 0.08, 0.32)), 0.0, b.mad(g, 0.0016, b.mul(pearl, 0.0012)), 1.0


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
    'deri': p_deri(0.42), 'deri_parlak': p_deri(0.22), 'ten': p_ten, 'sac': p_sac, 'boynuz': p_boynuz, 'post': p_post, 'kil': p_kil, 'toynak': p_toynak,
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
# Ustalar (dokuda yeri olanlar) ve geyik kopyaları (ustanın UV'sini paylaşır) ayrı ağlarda: paketleme ve pişirme yalnız ustalarda;
# kopyalar sahnede durur (kapalılıkta komşu geyiklerin gölgesi), pişirmeden sonra UV'lerini kimlikle alıp ustalarla birleşir.
log('usta ucgen', TRIS)
log('UV ada', sum(UV_ISL.values()), sorted(UV_ISL.items(), key=lambda kv: -kv[1])[:12])
masters = [o for o in MAIN if not o.get('copy')]
copies = [o for o in MAIN if o.get('copy')]
main = join(masters, 'noel')
kop = join(copies, 'noel_kopya')
glow = join(GLOWS, 'noel_isik')
for o in (main, kop, glow):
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


def collapse_tiny(ob, amin=1.0e-4):
    """Paketlemeden sonra: yüzeyi amin'den (m²) küçük UV adaları birkaç dokusal pikselden küçük; pişirmede kendi piksellerini
    tutturamayıp komşu adanın (başka parçanın) rengini alıyor, yüzeyde kahverengi, siyah üçgenler (konfeti) çıkıyordu. Böyle adanın
    bütün köşeleri 3B'de bitişik büyük adanın ortak köşesine toplanır: alanı sıfır olur (pişirilmez), oradaki rengi ve kabartmayı alır
    (three.js sıfır alanlı UV'de normal haritasını yok sayar)."""
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bm.faces.ensure_lookup_table()
    uvl = bm.loops.layers.uv[UVN]
    isl = bmesh_linked_uv_islands(bm, uvl)
    fid = np.zeros(len(bm.faces), np.int32)
    big = []
    for k, faces in enumerate(isl):
        a = 0.0
        for f in faces:
            fid[f.index] = k
            a += f.calc_area()
        big.append(a >= amin)
    nfix = nface = 0
    for k, faces in enumerate(isl):
        if big[k]:
            continue
        seen = {f.index for f in faces}
        frontier = list(faces)
        target = None
        while frontier and target is None:
            nxt = []
            for f in frontier:
                for e in f.edges:
                    for g_ in e.link_faces:
                        if g_.index in seen:
                            continue
                        seen.add(g_.index)
                        if big[fid[g_.index]]:
                            sv = set(e.verts)
                            for l_ in g_.loops:
                                if l_.vert in sv:
                                    target = l_[uvl].uv.copy()
                                    break
                            break
                        nxt.append(g_)
                    if target is not None:
                        break
                if target is not None:
                    break
            frontier = nxt
        if target is None:
            continue
        for f in faces:
            for l_ in f.loops:
                l_[uvl].uv = target
        nfix += 1
        nface += len(faces)
    bm.to_mesh(ob.data)
    bm.free()
    log('kucuk ada', len(isl), 'toplanan', nfix, 'yuz', nface)


collapse_tiny(main)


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
scene.world.light_settings.distance = 0.15   # kısa: kolun dinlenme duruşundaki gölgesi ceketi karartmasın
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
# Kapalılık el sallayan kol olmadan pişirilir: dinlenme duruşunda sol kol göbeğin yanında duruyor, el sallarken kolun "gölgesi" ceketin
# yanında ve kolun iç yüzünde kara leke gibi kalıyordu. Kolun köşeleri pişirme süresince uzağa taşınır, sonra yerine döner.
WAVE_G = {main.vertex_groups[n].index for n in ('n_kolL', 'n_onkolL', 'n_elL') if n in main.vertex_groups}
AO_MOVED = [v.index for v in main.data.vertices if sum(g.weight for g in v.groups if g.group in WAVE_G) > 0.5]
AO_CO = np.empty(len(main.data.vertices) * 3, np.float32)
main.data.vertices.foreach_get('co', AO_CO)
_co = AO_CO.copy().reshape(-1, 3)
_co[AO_MOVED, 2] += 40.0
main.data.vertices.foreach_set('co', _co.ravel())
main.data.update()
log('kapalilik: kol disarida', len(AO_MOVED))
bake('ao', I_AO, 16 if FAST else 64)
main.data.vertices.foreach_set('co', AO_CO)
main.data.update()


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

# ================================================================ geyik kopyaları: ustanın UV'si köşe kimliğiyle, sonra tek ağ
def lid_uv(src, dst):
    ms, md = src.data, dst.data
    ls = np.empty(len(ms.loops), np.int32)
    ms.attributes['lid'].data.foreach_get('value', ls)
    us = np.empty(len(ms.loops) * 2, np.float32)
    ms.uv_layers[UVN].data.foreach_get('uv', us)
    table = np.zeros((LID[0], 2), np.float32)
    has = np.zeros(LID[0], bool)
    m = ls > 0
    table[ls[m]] = us.reshape(-1, 2)[m]
    has[ls[m]] = True
    ld = np.empty(len(md.loops), np.int32)
    md.attributes['lid'].data.foreach_get('value', ld)
    ud = np.empty(len(md.loops) * 2, np.float32)
    md.uv_layers[UVN].data.foreach_get('uv', ud)
    ud = ud.reshape(-1, 2)
    ok = has[ld]
    ud[ok] = table[ld[ok]]
    md.uv_layers[UVN].data.foreach_set('uv', ud.ravel())
    log('UV aktarimi', int(ok.sum()), 'eksik', int((~ok).sum()))


def tri_report(o):
    m = o.data
    m.calc_loop_triangles()
    nt = len(m.loop_triangles)
    vi = np.empty(nt * 3, np.int32)
    m.loop_triangles.foreach_get('vertices', vi)
    g = np.empty(len(m.vertices), np.float32)
    m.attributes['grp'].data.foreach_get('value', g)
    gg = g[vi.reshape(nt, 3)[:, 0]]
    log('UCGEN', o.name, nt, *(f'{nm} {int((gg == k).sum())}' for k, nm in ((0, 'geyik ve kayislar'), (1, 'kizak'), (2, 'noel'))))


lid_uv(main, kop)
main = join([main, kop], 'noel')
me = main.data
tri_report(main)

# ================================================================ dışa aktarma hazırlığı, seyrek kopyalar
for nm in ('Col', 'Col2'):
    ca = me.color_attributes.get(nm)
    if ca:
        me.color_attributes.remove(ca)
me.attributes.remove(me.attributes['grp'])
me.attributes.remove(me.attributes['lid'])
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


log('dogrulama', main.data.validate(verbose=True))
NT = tri(main)
orta = make_lod(main, 'noel-orta', min(1.0, 98000 / NT))
uzak = make_lod(main, 'noel-lod', min(1.0, 21500 / NT))
log('dogrulama lod', orta.data.validate(verbose=True), uzak.data.validate(verbose=True))
ALL = [main, orta, uzak, glow]
GLTF = dict(export_format='GLB', use_selection=True, export_yup=True, export_skins=True, export_vertex_color='ACTIVE',
            export_materials='NONE', export_attributes=False, export_texcoords=True, export_normals=True,
            export_draco_mesh_compression_enable=True, export_draco_mesh_compression_level=7, export_draco_position_quantization=14,
            export_draco_normal_quantization=10, export_draco_color_quantization=8, export_draco_texcoord_quantization=14,
            export_draco_generic_quantization=12)


def export_glb(path, objs, anim):
    ctx_obj(arm)
    for o in objs:
        o.select_set(True)
    if anim:
        bpy.ops.export_scene.gltf(filepath=path, export_animations=True, export_animation_mode='NLA_TRACKS', export_force_sampling=True,
                                  export_frame_step=1, export_optimize_animation_size=True, **GLTF)
    else:
        bpy.ops.export_scene.gltf(filepath=path, export_animations=False, **GLTF)
    log('GLB', path, os.path.getsize(path))


# Orta ve uzak ayrıntı, ışıklar, iskelet ve animasyonlar her cihazda iner (noel.glb). Yakın ayrıntı ayrı dosyada (noel_yakin.glb, aynı
# iskelet): oyun onu yalnız kızak ekranda büyüyünce indirir (Orta ve Yüksek kalite); telefon neredeyse hiç kullanmıyor, indirmesin.
glb = os.path.join(OUT, 'noel.glb')
export_glb(glb, [orta, uzak, glow], True)
export_glb(os.path.join(OUT, 'noel_yakin.glb'), [main], False)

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
        # Yakın denetim: yüz önden ve yandan, sakal, eller, çizmeler; geyiğin yanı, arkası, başı önden, koşum, boynuz
        shot('noel_yuz_on', SP(0.05, 1.53, 0.58), SP(0, 1.46, -0.42), 85, frame=1)
        shot('noel_yuz_yan', SP(0.85, 1.53, -0.1), SP(0, 1.46, -0.44), 85, frame=1)
        shot('noel_sakal', SP(0.45, 1.35, 0.45), SP(0, 1.28, -0.4), 70, frame=1)
        shot('noel_el', SP(0.32, 1.2, 0.34), SP(0, 1.0, -0.08), 60, frame=1)
        shot('noel_cizme', SP(0.55, 0.75, 0.75), SP(0, 0.48, 0.15), 55, frame=1)
        shot('noel_sapka', SP(-0.5, 1.75, 0.2), SP(0.03, 1.6, -0.55), 70, frame=1)
        dq = DEERS[6]
        shot('geyik_yan', deer_pt(dq, (3.4, 1.15, 0.15)), deer_pt(dq, (0, 1.0, 0.15)), 50, frame=1)
        shot('geyik_arka', deer_pt(dq, (-1.3, 1.7, -2.1)), deer_pt(dq, (0, 1.0, -0.35)), 45, frame=1)
        shot('geyik_bas_on', deer_pt(dq, (0.25, 1.72, 2.0)), deer_pt(dq, (0, 1.62, 0.95)), 60, frame=1)
        shot('kosum', deer_pt(dq, (1.0, 1.45, 1.25)), deer_pt(dq, (0, 1.2, 0.45)), 50, frame=1)
        shot('boynuz', deer_pt(dq, (0.75, 2.35, 1.5)), deer_pt(dq, (0, 1.95, 0.75)), 50, frame=1)
        if '--isikli' in ARGS:
            # Işıklı yakın çekim (Cycles): normal haritası ve ORM ile; Workbench yalnız rengi gösteriyor
            lm = bpy.data.materials.new('isikli')
            lm.use_nodes = True
            nt_ = lm.node_tree
            bs = nt_.nodes.get('Principled BSDF')

            def img(nm, data):
                im = bpy.data.images.load(os.path.join(OUT, nm))
                if data:
                    im.colorspace_settings.name = 'Non-Color'
                n_ = nt_.nodes.new('ShaderNodeTexImage')
                n_.image = im
                return n_
            ta, tn, to = img('noel_albedo.png', False), img('noel_normal.png', True), img('noel_orm.png', True)
            nmap = nt_.nodes.new('ShaderNodeNormalMap')
            nmap.uv_map = UVN
            nt_.links.new(tn.outputs['Color'], nmap.inputs['Color'])
            nt_.links.new(nmap.outputs['Normal'], bs.inputs['Normal'])
            sep = nt_.nodes.new('ShaderNodeSeparateColor')
            nt_.links.new(to.outputs['Color'], sep.inputs['Color'])
            nt_.links.new(sep.outputs['Green'], bs.inputs['Roughness'])
            nt_.links.new(sep.outputs['Blue'], bs.inputs['Metallic'])
            mix = nt_.nodes.new('ShaderNodeMix')
            mix.data_type = 'RGBA'
            mix.blend_type = 'MULTIPLY'
            sk = lambda socks, ident: [x for x in socks if x.identifier == ident][0]
            sk(mix.inputs, 'Factor_Float').default_value = 1.0
            nt_.links.new(ta.outputs['Color'], sk(mix.inputs, 'A_Color'))
            nt_.links.new(sep.outputs['Red'], sk(mix.inputs, 'B_Color'))
            nt_.links.new(sk(mix.outputs, 'Result_Color'), bs.inputs['Base Color'])
            for ob in (main, orta, uzak):
                ob.data.materials.clear()
                ob.data.materials.append(lm)
            em = bpy.data.materials.new('isik_em')
            em.use_nodes = True
            eb = em.node_tree.nodes.get('Principled BSDF')
            eb.inputs['Emission Color'].default_value = (1.0, 0.75, 0.4, 1.0)
            eb.inputs['Emission Strength'].default_value = 6.0
            glow.data.materials.clear()
            glow.data.materials.append(em)
            scene.render.engine = 'CYCLES'
            scene.cycles.device = 'CPU'
            scene.cycles.samples = 48
            scene.cycles.use_denoising = True
            scene.cycles.max_bounces = 4
            if scene.world is None:
                scene.world = bpy.data.worlds.new('dunya')
            scene.world.use_nodes = True
            bg = scene.world.node_tree.nodes.get('Background')
            bg.inputs['Color'].default_value = (0.16, 0.18, 0.22, 1.0)
            bg.inputs['Strength'].default_value = 1.0
            for nm_, rot_, en in (('anahtar', (math.radians(50), 0, math.radians(35)), 3.2), ('kenar', (math.radians(70), 0, math.radians(200)), 1.6)):
                ld = bpy.data.lights.new(nm_, 'SUN')
                ld.energy = en
                ld.angle = math.radians(4)
                lo_ = bpy.data.objects.new(nm_, ld)
                lo_.rotation_euler = rot_
                scene.collection.objects.link(lo_)
            OUTL = OUT

            def lit(name, pos, tgt, lens, frame=1):
                shot('L_' + name, pos, tgt, lens, frame=frame)
            lit('noel_yuz_on', SP(0.05, 1.53, 0.58), SP(0, 1.46, -0.42), 85)
            lit('noel_yuz_yan', SP(0.85, 1.53, -0.1), SP(0, 1.46, -0.44), 85)
            lit('noel_sakal', SP(0.45, 1.35, 0.45), SP(0, 1.28, -0.4), 70)
            lit('noel_el', SP(0.32, 1.2, 0.34), SP(0, 1.0, -0.08), 60)
            lit('noel_cizme', SP(0.55, 0.75, 0.75), SP(0, 0.48, 0.15), 55)
            lit('noel', (1.3, 1.2, -3.0), SP(0, 1.25, -0.45), 55, frame=30)
            lit('kizak', (3.2, 1.6, -2.2), SL(0, 0.9, -0.4), 40)
            lit('geyik_yan', deer_pt(dq, (3.4, 1.15, 0.15)), deer_pt(dq, (0, 1.0, 0.15)), 50)
            lit('geyik_bas_on', deer_pt(dq, (0.25, 1.72, 2.0)), deer_pt(dq, (0, 1.62, 0.95)), 60)
            lit('geyik_bas', deer_pt(DEERS[6], (0.55, 1.8, 1.75)), deer_pt(DEERS[6], (0, 1.58, 0.95)), 50)
            lit('kosum', deer_pt(dq, (1.0, 1.45, 1.25)), deer_pt(dq, (0, 1.2, 0.45)), 50)
            lit('boynuz', deer_pt(dq, (0.75, 2.35, 1.5)), deer_pt(dq, (0, 1.95, 0.75)), 50)
    except Exception as e:
        log('ONIZLEME HATASI', repr(e))
log('BITTI')
