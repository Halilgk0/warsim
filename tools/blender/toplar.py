# Uçaksavar toplarının ayrıntılı Blender modelleri (2026-12-19): her top tools/blender/toplar/<top>.py'de toplar_kit.py
# parçalarıyla gerçek ölçülerinden kurulur ve tek dokuda pişer:
#   - boya (albedo): köşe rengi üstüne güneşte solma, yağmur izi, kenarda aşınmış boya (astar ve çelik), yarıkta kir, dipte toz;
#     desenler (baklava sac, tırtıl, delikli sac, vida dişi, kaynak dikişi, kalas, kanvas), kadranların çizgi ve ibreleri, yağ,
#     namlu ağzında is; topun kendi işaretleri (paint kancası: halkalar, şablon yazılar),
#   - normal: kenar yuvarlatma (Bevel düğümü) + dokudaki kabartmalar,
#   - _aos: R ortam gölgesi (parça grupları ayrı: oyunda birbirine göre dönerler), G parlaklık, B metal (2026-12-19 v2: oyunda
#     metal yüzey gökyüzünü ve ışığı kendi renginde yansıtır).
#   --onbellek: pişen ara haritalar <çıktı>/_ara.npz'ye yazılır; --boya=<npz>: pişirmeden, UV'siz yalnız dokular yeniden boyanır
#     (glb aynı kalır; boya denemesi ~1 dk). Topun eskimesi mod.WEAR (1 sahada yıpranmış, küçüğü daha temiz), toz rengi mod.DUST.
# Üç görünüş: yakın (bütün ayrıntı), -orta (düzey 2 parçalar silinir, seyreltilir), -lod (yalnız düzey 0, ~2–3 bin üçgen).
#   blender --background --factory-startup --python tools/blender/toplar.py -- <çıktı> <top> [--sekil] [--onizleme] [--doku=2048]
#     [--poz=0,45,85] (--sekil: pişirmeden yüz renkleriyle biçim görüntüleri)
# Çıktı: <top>.glb (Draco; düğümler base, yaw, pitch, recoil ve -orta, -lod kopyaları, kendi eksenlerinde; boş 'muzzle' namlu
# ucunda), <top>_albedo.png (sRGB), <top>_normal.png (G çevrik), <top>_aos.png, <top>_bilgi.json → dokular.mjs.
# Oyun ekseni (m): x yan, y yukarı, z namlu. Blender (X, Y, Z) = (x, -z, y).
import bpy, bmesh, math, os, sys, time, json, importlib.util
import numpy as np
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import toplar_kit as K  # noqa: E402

args = sys.argv[sys.argv.index('--') + 1:]
OUT = os.path.abspath(args[0])
GID = args[1]
SHAPE = '--sekil' in args
PREVIEW = '--onizleme' in args
TEX = int(next((a.split('=', 1)[1] for a in args if a.startswith('--doku=')), 2048))
POSES = [float(v) for v in next((a.split('=', 1)[1] for a in args if a.startswith('--poz=')), '0').split(',')]
VIEWS = next((a.split('=', 1)[1].split(',') for a in args if a.startswith('--gorus=')), None)
NOSHADOW = '--golgesiz' in args
# --yakin=x,y,z,r (oyun ekseni, metre): o kürenin yakın çekimi; birden çok verilebilir
CLOSE = [tuple(float(v) for v in a.split('=', 1)[1].split(',')) for a in args if a.startswith('--yakin=')]
CACHE_OUT = '--onbellek' in args
CACHE_IN = next((a.split('=', 1)[1] for a in args if a.startswith('--boya=')), None)
os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
T0 = time.time()


def log(*a):
    print(f'[{time.time() - T0:6.1f}]', *a, flush=True)


def lin_hex(h):
    c = np.array([((h >> s) & 255) / 255 for s in (16, 8, 0)], np.float32)
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


# ---------------------------------------------------------------- topun tanımı
spec = importlib.util.spec_from_file_location('top_' + GID, os.path.join(HERE, 'toplar', GID + '.py'))
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
K.HEXNUT_LEGACY = bool(getattr(mod, 'HEXNUT_LEGACY', False))
g = K.Gun(GID, getattr(mod, 'BOYA', None) or mod.PAINT, None)
PITCH = tuple(getattr(mod, 'PITCH', (0.0, 1.0, 0.0)))
g.pivots.update({'pitch': PITCH, 'recoil': PITCH})
TIP = tuple(mod.TIP)
g.elev = tuple(getattr(mod, 'ELEV', (-5.0, 88.0)))
mod.build(g)
assert g.Ms == [K.ID] or len(g.Ms) == 1, 'dönüşüm yığını dengesiz'
NPART = len(g.parts)
fpart = np.array(g.fpart, np.int32)
flvl = np.array(g.flvl, np.int32)
ftri = np.array([len(f) - 2 for f in g.F], np.int64)
for pi, pn in enumerate(g.parts):
    m = fpart == pi
    log('PARCA', pn, 'ucgen', int(ftri[m].sum()), 'duzey0', int(ftri[m & (flvl == 0)].sum()), 'duzey1', int(ftri[m & (flvl == 1)].sum()),
        'duzey2', int(ftri[m & (flvl == 2)].sum()))
log('TOPLAM', int(ftri.sum()))


def bl(p):
    return (p[0], -p[2], p[1])


# ---------------------------------------------------------------- Blender nesneleri: parça başına bir nesne, kendi ekseninde
objs = []
INFO = {}
V = np.array(g.V, np.float64)
for pi, pn in enumerate(g.parts):
    idx = np.nonzero(fpart == pi)[0]
    if len(idx) == 0:
        continue
    faces = [g.F[i] for i in idx]
    used = np.unique(np.concatenate([np.array(f) for f in faces]))
    remap = -np.ones(len(V), np.int64)
    remap[used] = np.arange(len(used))
    piv = np.array(g.pivots[pn], np.float64)
    P = V[used] - piv
    me = bpy.data.meshes.new(pn)
    me.from_pydata([bl(p) for p in P], [], [tuple(int(remap[v]) for v in f) for f in faces])
    me.update()
    nf = len(me.polygons)
    assert nf == len(faces), (pn, nf, len(faces))
    nl = len(me.loops)
    lt = np.zeros(nf, np.int64)
    me.polygons.foreach_get('loop_total', lt)
    lf = np.repeat(np.arange(nf), lt)
    fcol = np.array([lin_hex(g.fcol[i]) for i in idx], np.float32)
    ca = me.color_attributes.new('col', 'FLOAT_COLOR', 'CORNER')
    ca.data.foreach_set('color', np.concatenate([fcol[lf], np.ones((nl, 1), np.float32)], 1).ravel())
    fcls = np.array([g.fcls[i] for i in idx], np.float32)
    fpat = np.array([g.fpat[i] for i in idx], np.float32)
    for nm, arr in (('cls', fcls), ('pat', fpat)):
        at = me.attributes.new(nm, 'FLOAT', 'CORNER')
        at.data.foreach_set('value', arr[lf])
    wcs = np.array([g.fwc[i] if g.fwc[i] else (0, 0, 0, 0) for i in idx], np.float32)
    wa = me.color_attributes.new('wc', 'FLOAT_COLOR', 'CORNER')
    wa.data.foreach_set('color', np.concatenate([wcs[lf, :3], np.ones((nl, 1), np.float32)], 1).ravel())
    wr = me.attributes.new('wr', 'FLOAT', 'CORNER')
    wr.data.foreach_set('value', wcs[lf, 3])
    lv = me.attributes.new('lvl', 'INT', 'FACE')
    lv.data.foreach_set('value', flvl[idx].astype(np.int32))
    INFO[pn] = (fcls.astype(np.int32), flvl[idx].astype(np.int32))
    me.shade_smooth()
    me.set_sharp_from_angle(angle=math.radians(getattr(mod, 'SHARP', 38)))
    ob = bpy.data.objects.new(pn, me)
    ob.location = bl(piv)
    scene.collection.objects.link(ob)
    objs.append(ob)
PID = {o.name: g.parts.index(o.name) + 1 for o in objs}


def link_pose(i, el):
    """Bağlantı i'nin yükselişteki duruşu: B ucunun yeri ve iki parçanın x açısı (oyundaki LinkNode ile aynı)."""
    A, B = Vector(g.links[i][0]), Vector(g.links[i][1])
    Bp = g.link_at(i, el)
    a = math.atan2(Bp.y - A.y, Bp.z - A.z) - math.atan2(B.y - A.y, B.z - A.z)
    return Bp, -a


def pose_set(objects, elev_deg, recoil=0.0):
    """Beşik ve namlu yükselişi (derece) ve geri tepme (m): Blender'da X çevresinde -θ; bağlantılar uçlarına göre."""
    for o in objects:
        nm = o.name.split('-')[0]
        if nm in ('pitch', 'recoil') or (nm[:2] == 'ms' and nm[2:].isdigit()):
            o.rotation_euler = (-math.radians(elev_deg), 0, 0)
            if nm == 'recoil':
                d = Vector((0, -1, 0))
                d.rotate(o.rotation_euler)
                o.location = Vector(bl(PITCH)) - d * recoil
        elif nm[:2] == 'lp' and nm[2:].isdigit():
            o.rotation_euler = (-math.radians(elev_deg), 0, 0)
        elif nm[:2] in ('la', 'lb') and nm[2:].isdigit():
            Bp, ang = link_pose(int(nm[2:]), elev_deg)
            o.rotation_euler = (ang, 0, 0)
            if nm[:2] == 'lb':
                o.location = Vector(bl(tuple(Bp)))
    bpy.context.view_layer.update()


def pose(elev_deg, recoil=0.0):
    pose_set(objs, elev_deg, recoil)


def frame_cam(cam, items, d, k=1.35, lens=50):
    bb = []
    for o in items:
        bb += [o.matrix_world @ Vector(c) for c in o.bound_box]
    lo = Vector((min(p.x for p in bb), min(p.y for p in bb), min(p.z for p in bb)))
    hi = Vector((max(p.x for p in bb), max(p.y for p in bb), max(p.z for p in bb)))
    ctr = (lo + hi) / 2
    size = max((hi - lo).length, 1.0)
    cam.data.lens = lens
    cam.location = ctr + d.normalized() * size * k
    cam.rotation_euler = (ctr - cam.location).to_track_quat('-Z', 'Y').to_euler()


# Görünüşler: oyun kamerası gibi önden-yandan yukarıdan, yandan, arkadan, tepeden ve yakın ayrıntı
VIEWDIRS = {'a': Vector((1.0, -1.1, 0.75)), 'b': Vector((-1.15, 0.9, 0.6)), 'yan': Vector((1.0, 0.0, 0.12)), 'on': Vector((0.15, -1.0, 0.3)),
            'tepe': Vector((0.25, -0.35, 1.0)), 'arka': Vector((0.5, 1.0, 0.45))}

if SHAPE:
    scene.render.engine = 'BLENDER_WORKBENCH'
    scene.display.shading.light = 'STUDIO'
    scene.display.shading.color_type = 'VERTEX'
    scene.display.shading.show_cavity = True
    scene.display.shading.cavity_type = 'BOTH'
    scene.display.shading.show_shadows = not NOSHADOW
    for o in objs:
        o.data.color_attributes.active_color = o.data.color_attributes['col']
    bpy.ops.mesh.primitive_plane_add(size=40)
    fl = bpy.context.active_object
    scene.render.resolution_x, scene.render.resolution_y = 1100, 720
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
    scene.collection.objects.link(cam)
    scene.camera = cam
    for el in POSES:
        pose(el)
        for view, d in VIEWDIRS.items():
            if VIEWS and view not in VIEWS:
                continue
            if CLOSE:
                for ci, (cx, cy, cz, cr) in enumerate(CLOSE):
                    ctr = Vector(bl((cx, cy, cz)))
                    cam.data.lens = 50
                    cam.location = ctr + d.normalized() * cr * 3.2
                    cam.rotation_euler = (ctr - cam.location).to_track_quat('-Z', 'Y').to_euler()
                    scene.render.filepath = os.path.join(OUT, f'sekil_{GID}_{int(el)}_y{ci}_{view}.png')
                    bpy.ops.render.render(write_still=True)
                continue
            frame_cam(cam, objs, d, 1.15)
            scene.render.filepath = os.path.join(OUT, f'sekil_{GID}_{int(el)}_{view}.png')
            bpy.ops.render.render(write_still=True)
    log('BITTI (sekil)')
    sys.exit(0)

# ---------------------------------------------------------------- yumuşak yüz işareti (köşe normali yüz normalinden sapar)
for o in objs:
    me = o.data
    nl = len(me.loops)
    cn = np.zeros(nl * 3, np.float32)
    me.corner_normals.foreach_get('vector', cn)
    cn = cn.reshape(-1, 3)
    fn = np.zeros(len(me.polygons) * 3, np.float32)
    me.polygons.foreach_get('normal', fn)
    fn = fn.reshape(-1, 3)
    lt = np.zeros(len(me.polygons), np.int64)
    me.polygons.foreach_get('loop_total', lt)
    lf = np.repeat(np.arange(len(me.polygons)), lt)
    dev = np.einsum('ij,ij->i', cn, fn[lf])
    sm = np.zeros(len(me.polygons), np.float32)
    np.maximum.at(sm, lf, (dev < math.cos(math.radians(4))).astype(np.float32))
    sa = me.attributes.new('smooth', 'FLOAT', 'CORNER')
    sa.data.foreach_set('value', sm[lf])

# ---------------------------------------------------------------- UV: bütün parçalar tek dokuda
# Yoğunluk ağırlığı: ana yüzeyler 1; düzey 1 parçalar 0,8; düzey 2 (cıvata, perçin) 0,45; alta bakan yüzler 0,3; cam 0,4;
# kadran yüzü 5 (çizgileri okunsun), künye levhası 3. Her ağırlık ayrı açılır, yoğunluğu eşitlenip ağırlıkla ölçeklenir.
UV_ANGLE, UV_MARGIN = 58.0, 0.0018


def face_weights(o):
    cls_, lvl_ = INFO[o.name]
    nr = np.zeros(len(o.data.polygons) * 3, np.float32)
    o.data.polygons.foreach_get('normal', nr)
    nr = nr.reshape(-1, 3)
    # Nesnenin dünyadaki yukarısı (Blender Z): dinlenme duruşunda
    w = np.ones(len(cls_), np.float32)
    w[lvl_ == 1] = 0.8
    w[lvl_ >= 2] = 0.45
    w[cls_ == K.GLASS] = 0.4
    w[(nr[:, 2] < -0.6) & (cls_ != K.DIAL)] = 0.3
    w[cls_ == K.DIAL] = 5.0
    return np.round(w, 3)


def uv_poly_area(uvl, p):
    pts = [uvl[li].uv for li in p.loop_indices]
    a = 0.0
    for k in range(1, len(pts) - 1):
        a += abs((pts[k][0] - pts[0][0]) * (pts[k + 1][1] - pts[0][1]) - (pts[k + 1][0] - pts[0][0]) * (pts[k][1] - pts[0][1])) / 2
    return a


if not CACHE_IN:
    FW = {o.name: face_weights(o) for o in objs}
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    for wt in sorted({float(x) for o in objs for x in np.unique(FW[o.name])}, reverse=True):
        bpy.ops.object.mode_set(mode='EDIT')
        for o in objs:
            bm = bmesh.from_edit_mesh(o.data)
            bm.faces.ensure_lookup_table()
            for f in bm.faces:
                f.select_set(bool(abs(FW[o.name][f.index] - wt) < 1e-4))
            bmesh.update_edit_mesh(o.data)
        bpy.ops.uv.smart_project(angle_limit=math.radians(UV_ANGLE), island_margin=UV_MARGIN, area_weight=0.0, correct_aspect=True, scale_to_bounds=False)
        bpy.ops.object.mode_set(mode='OBJECT')
        ua = ga = 0.0
        for o in objs:
            uvl = o.data.uv_layers.active.data
            for p in o.data.polygons:
                if abs(FW[o.name][p.index] - wt) < 1e-4:
                    ua += uv_poly_area(uvl, p)
                    ga += p.area
        k = wt * math.sqrt(ga / max(ua, 1e-12)) * 0.01
        for o in objs:
            uvl = o.data.uv_layers.active.data
            for p in o.data.polygons:
                if abs(FW[o.name][p.index] - wt) < 1e-4:
                    for li in p.loop_indices:
                        uvl[li].uv = (uvl[li].uv[0] * k, uvl[li].uv[1] * k)
        log('UV tur', wt, 'yuzey', round(ga, 2), 'm2')
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.select_all(action='SELECT')
    bpy.ops.uv.pack_islands(margin=UV_MARGIN, margin_method='FRACTION', rotate=True, shape_method=getattr(mod, 'UV_SHAPE', 'CONCAVE'))
    bpy.ops.object.mode_set(mode='OBJECT')
    uv_area = geo_area = full_uv = full_geo = 0.0
    for o in objs:
        uvl = o.data.uv_layers.active.data
        for d in uvl:
            d.uv = (0.004 + d.uv[0] * 0.992, 0.004 + d.uv[1] * 0.992)
        for p in o.data.polygons:
            a = uv_poly_area(uvl, p)
            uv_area += a
            geo_area += p.area
            if FW[o.name][p.index] == 1.0:
                full_uv += a
                full_geo += p.area
    DENS = math.sqrt(full_uv * TEX * TEX / max(full_geo, 1e-6))
    log('UV yuzey', round(geo_area, 1), 'm2, doluluk', round(uv_area * 100, 1), '%, tam yogunluk', round(DENS, 1), 'px/m')
if '--uvonly' in args:
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.select_all(action='SELECT')
    bpy.ops.object.mode_set(mode='OBJECT')
    # Kaplama haritası: her üçgen UV'de taranır (512 px), parça rengiyle
    R = 512
    cov = np.zeros((R, R, 3), np.float32)
    cols = [(0.9, 0.5, 0.3), (0.3, 0.8, 0.4), (0.3, 0.5, 0.95), (0.9, 0.85, 0.3)]
    for oi, o in enumerate(objs):
        uvl = o.data.uv_layers.active.data
        uv = np.zeros(len(uvl) * 2, np.float32)
        uvl.foreach_get('uv', uv)
        uv = uv.reshape(-1, 2) * R
        o.data.calc_loop_triangles()
        tri = np.zeros(len(o.data.loop_triangles) * 3, np.int32)
        o.data.loop_triangles.foreach_get('loops', tri)
        tri = tri.reshape(-1, 3)
        A, B, C = uv[tri[:, 0]], uv[tri[:, 1]], uv[tri[:, 2]]
        lo = np.floor(np.minimum(np.minimum(A, B), C)).astype(int)
        hi = np.ceil(np.maximum(np.maximum(A, B), C)).astype(int)
        for t in range(len(tri)):
            x0, y0 = max(lo[t, 0], 0), max(lo[t, 1], 0)
            x1, y1 = min(hi[t, 0], R), min(hi[t, 1], R)
            if x1 <= x0 or y1 <= y0:
                continue
            xs, ys = np.meshgrid(np.arange(x0, x1) + 0.5, np.arange(y0, y1) + 0.5)
            a, b_, c = A[t], B[t], C[t]
            d = (b_[1] - c[1]) * (a[0] - c[0]) + (c[0] - b_[0]) * (a[1] - c[1])
            if abs(d) < 1e-12:
                continue
            l1 = ((b_[1] - c[1]) * (xs - c[0]) + (c[0] - b_[0]) * (ys - c[1])) / d
            l2 = ((c[1] - a[1]) * (xs - c[0]) + (a[0] - c[0]) * (ys - c[1])) / d
            m = (l1 >= 0) & (l2 >= 0) & (l1 + l2 <= 1)
            cov[y0:y1, x0:x1][m] = cols[oi % 4]
    img = bpy.data.images.new('uvcov', R, R)
    img.pixels.foreach_set(np.concatenate([cov, np.ones((R, R, 1), np.float32)], 2).ravel())
    img.filepath_raw = os.path.join(OUT, f'uv_{GID}.png')
    img.file_format = 'PNG'
    img.save()
    log('UV kaplama', round(float((cov.sum(2) > 0).mean()) * 100, 1), '%')
    log('BITTI (uv)')
    sys.exit(0)


# ---------------------------------------------------------------- ağır iş sırası (2026-12-19)
# Birden çok modelci aynı makinede pişiriyor (pişirme ~5 GB): aynı anda en çok iki ağır iş, boş bellek 6 GB'ın altındaysa bir;
# boş bellek 9 GB'ın üstündeyse üç (2026-12-22, araçlar: 32 GB'lık makinede yedi modelci).
# Kilit hava/kilit/<pid>.kilit; sahibi ölmüşse (Blender çöktü) kilit silinir. Şekil ve UV denemeleri beklemez.
def _heavy_slot():
    import ctypes, atexit
    k32 = ctypes.windll.kernel32

    def alive(pid):
        h = k32.OpenProcess(0x1000, False, pid)  # PROCESS_QUERY_LIMITED_INFORMATION; os.kill Windows'ta süreci öldürür, kullanma
        if not h:
            return False
        code = ctypes.c_ulong()
        ok = k32.GetExitCodeProcess(h, ctypes.byref(code))
        k32.CloseHandle(h)
        return bool(ok) and code.value == 259  # STILL_ACTIVE

    class _MS(ctypes.Structure):
        _fields_ = [('dwLength', ctypes.c_ulong), ('dwMemoryLoad', ctypes.c_ulong)] + [(n, ctypes.c_ulonglong) for n in (
            'ullTotalPhys', 'ullAvailPhys', 'ullTotalPageFile', 'ullAvailPageFile', 'ullTotalVirtual', 'ullAvailVirtual', 'ullAvailExtendedVirtual')]

    def free_gb():
        m = _MS()
        m.dwLength = ctypes.sizeof(_MS)
        k32.GlobalMemoryStatusEx(ctypes.byref(m))
        return m.ullAvailPhys / 2 ** 30

    d = os.path.normpath(os.path.join(HERE, '..', '..', '..', 'hava', 'kilit'))
    os.makedirs(d, exist_ok=True)
    me = os.getpid()
    t0 = time.time()
    said = False
    while True:
        held = []
        for f in os.listdir(d):
            if not f.endswith('.kilit'):
                continue
            try:
                pid = int(f.split('.')[0])
            except ValueError:
                continue
            if pid == me:
                continue
            if alive(pid):
                held.append(pid)
            else:
                try:
                    os.remove(os.path.join(d, f))
                except OSError:
                    pass
        fg = free_gb()
        if not held or (len(held) < 2 and fg > 6.0) or (len(held) < 3 and fg > 9.0):
            path = os.path.join(d, f'{me}.kilit')
            with open(path, 'w') as fh:
                fh.write(GID)
            atexit.register(lambda: os.path.exists(path) and os.remove(path))
            log('SIRA', 'beklendi', round(time.time() - t0), 'sn', 'bos bellek', round(fg, 1), 'GB')
            return
        if not said:
            log('SIRA', 'bekleniyor: baska pisirme suruyor', held, 'bos bellek', round(fg, 1), 'GB')
            said = True
        time.sleep(10)


_heavy_slot()

if not CACHE_IN:
    # ---------------------------------------------------------------- pişirme yardımcıları
    scene.render.engine = 'CYCLES'
    scene.cycles.device = 'CPU'
    scene.render.bake.margin = 8
    scene.world = scene.world or bpy.data.worlds.new('W')


    def img(name, fill=(0, 0, 0, 0)):
        im = bpy.data.images.new(name, TEX, TEX, alpha=True, float_buffer=True)
        im.generated_color = fill
        im.colorspace_settings.name = 'Non-Color'
        return im


    def assign(objects, target, build):
        for o in objects:
            mat = bpy.data.materials.new(f'b_{o.name}_{target.name}')
            mat.use_nodes = True
            nt = mat.node_tree
            nt.nodes.clear()
            out = nt.nodes.new('ShaderNodeOutputMaterial')
            build(o, nt, out)
            tn = nt.nodes.new('ShaderNodeTexImage')
            tn.image = target
            nt.nodes.active = tn
            o.data.materials.clear()
            o.data.materials.append(mat)


    def select(objects):
        bpy.ops.object.select_all(action='DESELECT')
        for o in objects:
            o.select_set(True)
        bpy.context.view_layer.objects.active = objects[0]


    def pixels(im):
        return np.array(im.pixels[:], np.float32).reshape(TEX, TEX, 4)


    def bake_emit(name, fn):
        target = img(name)

        def build(o, nt, out):
            em = nt.nodes.new('ShaderNodeEmission')
            nt.links.new(em.outputs[0], out.inputs[0])
            fn(o, nt, em)
        assign(objs, target, build)
        select(objs)
        scene.cycles.samples = 1
        bpy.ops.object.bake(type='EMIT', margin=8)
        return pixels(target)


    def world_pos(o, nt, em):
        gn = nt.nodes.new('ShaderNodeNewGeometry')
        nt.links.new(gn.outputs['Position'], em.inputs['Color'])


    def geo_nrm(o, nt, em):
        gn = nt.nodes.new('ShaderNodeNewGeometry')
        nt.links.new(gn.outputs['Normal'], em.inputs['Color'])


    def attr_fn(name, socket):
        def f(o, nt, em):
            a = nt.nodes.new('ShaderNodeAttribute')
            a.attribute_name = name
            nt.links.new(a.outputs[socket], em.inputs['Color'])
        return f


    def id_fn(o, nt, em):
        em.inputs['Color'].default_value = (PID[o.name] / 32.0, 0, 0, 1)


    pose(0)
    Pp = bake_emit('pos', world_pos)
    Np = bake_emit('nrm', geo_nrm)
    Cp = bake_emit('renk', attr_fn('col', 'Color'))
    Kp = bake_emit('sinif', attr_fn('cls', 'Fac'))
    Tp = bake_emit('desen', attr_fn('pat', 'Fac'))
    Sp = bake_emit('yumusak', attr_fn('smooth', 'Fac'))
    Wp = bake_emit('teker', attr_fn('wc', 'Color'))
    Rp = bake_emit('tekerr', attr_fn('wr', 'Fac'))
    Ip = bake_emit('parca', id_fn)
    log('HARITALAR')
    smooth = Sp[..., 0] > 0.5
    cover = Ip[..., 3] > 0.5
    pid = np.rint(Ip[..., 0] * 32).astype(np.int32) * cover
    cls = np.rint(Kp[..., 0]).astype(np.int32) * cover
    pat = np.rint(Tp[..., 0]).astype(np.int32) * cover
    x, y, z = Pp[..., 0], Pp[..., 2], -Pp[..., 1]
    nx, ny, nz = Np[..., 0], Np[..., 2], -Np[..., 1]
    C = Cp[..., :3].copy()
    # Teker merkezi (wc) renk özniteliğine oyun ekseninde yazılır (konumlar gibi bl() ile çevrilmez): eksen takası yok. 2026-12-23'e dek
    # takaslanıyordu, lastik dişi yanlış merkezden çiziliyordu (birkaç iri şerit).
    WX, WY, WZ, WR = Wp[..., 0], Wp[..., 1], Wp[..., 2], Rp[..., 0]
    del Sp, Ip, Kp, Cp, Wp, Rp, Tp

    # ---------------------------------------------------------------- normal haritası: kenar yuvarlatma (Bevel), teğet uzayı
    nrm_img = img('normal', (0.5, 0.5, 1, 1))
    BEVEL_R = getattr(mod, 'BEVEL', 0.009)


    def bevel_build(o, nt, out):
        bs = nt.nodes.new('ShaderNodeBsdfDiffuse')
        bv = nt.nodes.new('ShaderNodeBevel')
        bv.samples = 12
        bv.inputs['Radius'].default_value = BEVEL_R
        nt.links.new(bv.outputs['Normal'], bs.inputs['Normal'])
        nt.links.new(bs.outputs[0], out.inputs[0])


    assign(objs, nrm_img, bevel_build)
    select(objs)
    scene.cycles.samples = 16
    scene.render.bake.normal_space = 'TANGENT'
    bpy.ops.object.bake(type='NORMAL', margin=8, normal_space='TANGENT')
    NT = pixels(nrm_img)[..., :3] * 2 - 1
    NT = np.where((cover & ~smooth)[..., None], NT, np.array([0, 0, 1], np.float32))
    edge = np.clip((1 - NT[..., 2]) / 0.12, 0, 1)
    log('NORMAL')

    # ---------------------------------------------------------------- ortam gölgesi: parça grupları ayrı
    # Taban: kendisi ve yer. Dönen kısım: kendisi, beşik, namlu ve yer (beşik yanakların arasında her açıda durur). Beşik ve
    # namlu: yalnız birbirleri (kalkan ve yanaklar yükseldikçe yer değiştirir).
    bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, 0))
    ground = bpy.context.active_object
    ground.name = 'yer'
    LINKS = [n for n in g.parts if n[:2] in ('la', 'lb', 'lp')]
    # Dönen anten (sp) çevresine gölge bırakmaz (yeri değişir), kendisi taretten gölge alır. Raydaki füze (ms) rayda iz
    # bırakmaz (atılınca kaybolur), kendisi raydan ve komşu füzelerden gölge alır.
    SPINS = [n for n in g.parts if n[:2] == 'sp']
    STORES = [n for n in g.parts if n[:2] == 'ms']
    GROUPS = [(['base'], ['base', 'yer']), (['yaw'] + LINKS, ['yaw', 'pitch', 'recoil', 'yer'] + LINKS), (['pitch', 'recoil'], ['pitch', 'recoil'])]
    if SPINS:
        GROUPS.append((SPINS, SPINS + ['yaw', 'yer']))
    if STORES:
        GROUPS.append((STORES, STORES + ['pitch', 'recoil']))
    SIZE = max(max(o.dimensions) for o in objs)


    def bake_ao(dist, samples):
        scene.world.light_settings.distance = dist
        scene.cycles.samples = samples
        res = np.ones((TEX, TEX), np.float32)
        for targets, occl in GROUPS:
            grp = [o for o in objs if o.name in targets]
            if not grp:
                continue
            for o in objs + [ground]:
                o.hide_render = o.name not in occl
            target = img(f'ao_{targets[0]}_{dist}', (1, 1, 1, 1))
            assign(grp, target, lambda o, nt, out: None)
            select(grp)
            bpy.ops.object.bake(type='AO', margin=8)
            a = pixels(target)[..., 0]
            mask = np.isin(pid, [PID[n] for n in targets if n in PID])
            res = np.where(mask, a, res)
        for o in objs:
            o.hide_render = False
        ground.hide_render = True
        return np.clip(res, 0, 1)


    AO = bake_ao(float(np.clip(SIZE * 0.1, 0.25, 0.85)), 64)
    AOS = bake_ao(0.04 if SIZE > 3 else 0.025, 32)
    log('AO')
if CACHE_IN:
    _c = np.load(CACHE_IN)
    for _k in ['x', 'y', 'z', 'nx', 'ny', 'nz', 'C', 'cls', 'pat', 'pid', 'cover', 'smooth', 'NT', 'edge', 'AO', 'AOS', 'WX', 'WY', 'WZ', 'WR']:
        globals()[_k] = _c[_k]
    if 'WCV' not in _c.files:  # eski önbellek: teker merkezi takaslı yazılmış (WY = z, WZ = -y)
        WY, WZ = -_c['WZ'], _c['WY']
    DENS = float(_c['DENS'])
    TEX = int(_c['cover'].shape[0])
    Pp = Np = None
    log('ONBELLEK', CACHE_IN)
elif CACHE_OUT:
    np.savez(os.path.join(OUT, '_ara.npz'), DENS=np.float32(DENS), x=x, y=y, z=z, nx=nx, ny=ny, nz=nz, C=C, cls=cls, pat=pat, pid=pid, cover=cover, smooth=smooth, NT=NT, edge=edge, AO=AO, AOS=AOS, WX=WX, WY=WY, WZ=WZ, WR=WR, WCV=np.int32(1))
    log('ONBELLEK yazildi')


# ---------------------------------------------------------------- gürültü (değer gürültüsü, 3B)
def hash3(ix, iy, iz):
    h = (ix * 73856093) ^ (iy * 19349663) ^ (iz * 83492791)
    h = (h ^ (h >> 13)) * 1274126177
    return ((h ^ (h >> 16)) & 0xFFFF).astype(np.float32) / 65535.0


def vnoise(px, py, pz):
    ix, iy, iz = np.floor(px).astype(np.int64), np.floor(py).astype(np.int64), np.floor(pz).astype(np.int64)
    fx, fy, fz = px - ix, py - iy, pz - iz
    sx, sy, sz = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy), fz * fz * (3 - 2 * fz)
    out = 0
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                w = (sx if dx else 1 - sx) * (sy if dy else 1 - sy) * (sz if dz else 1 - sz)
                out = out + w * hash3(ix + dx, iy + dy, iz + dz)
    return out


def fbm(px, py, pz, oct=4):
    s, a, t = 1.0, 0.5, 0.0
    for _ in range(oct):
        t = t + a * vnoise(px * s, py * s, pz * s)
        s *= 2.03
        a *= 0.5
    return t / (1 - 0.5 ** oct)


def mix(a, b, t):
    t = np.asarray(t, np.float32)
    if t.ndim == 2:
        t = t[..., None]
    return a * (1 - t) + b * t


Hh = np.zeros((TEX, TEX), np.float32)
GL = np.zeros((TEX, TEX), np.float32)
OIL = np.zeros((TEX, TEX), np.float32)
n1 = fbm(x * 1.1 + 3.1, y * 1.1, z * 1.1)
n2 = fbm(x * 6 + 1.7, y * 6, z * 6, 3)
hi = fbm(x * 42, y * 42, z * 42, 3)

# Yüzey düzlemi (üç düzlemli): baskın normal eksenine dik iki koordinat
ax_ = np.abs(nx)
ay_ = np.abs(ny)
az_ = np.abs(nz)
domy = (ay_ >= ax_) & (ay_ >= az_)
domx = ~domy & (ax_ >= az_)
SA = np.where(domy, x, np.where(domx, z, x))
SB = np.where(domy, z, np.where(domx, y, y))

# ---------------------------------------------------------------- desenler
# Baklava sac (Riffelblech): sıra sıra eğik uzun baklavalar, komşu hücrede ters yönde; tepeleri ayak altında parlar
m = cover & (pat == K.P_TREAD)
if m.any():
    cs = 0.03
    ia, ib = np.floor(SA / cs), np.floor(SB / cs)
    u, v = SA / cs - ia - 0.5, SB / cs - ib - 0.5
    sgn = np.where(((ia + ib) % 2) == 0, 1.0, -1.0)
    ru = (u + sgn * v) * 0.7071
    rv = (-sgn * u + v) * 0.7071
    lz = (np.abs(ru) / 0.36) ** 1.6 + (np.abs(rv) / 0.11) ** 1.6
    rib = m & (lz < 1)
    Hh += 0.0011 * rib * np.clip(1 - lz, 0, 1) ** 0.5
    C = np.where(rib[..., None], C * 1.18, C)
    GL += 0.35 * rib
# Tırtıl (el çarkı jantı, tutamak): ince çapraz oluk
m = cover & (pat == K.P_KNURL)
if m.any():
    kk = 2 * math.pi / 0.0045
    kn = np.sin(kk * (x + y + z) * 0.577) * np.sin(kk * (x - y + 0.5 * z) * 0.577)
    Hh += 0.0003 * kn * m
    C = np.where(m[..., None], C * (0.86 + 0.14 * kn)[..., None], C)
# Delikli sac (oturak): ızgarada yuvarlak delik
m = cover & (pat == K.P_PERF)
if m.any():
    cs = 0.026
    u = SA / cs - np.floor(SA / cs) - 0.5
    v = SB / cs - np.floor(SB / cs) - 0.5
    hole = m & (np.hypot(u, v) * cs < 0.0062)
    Hh -= 0.004 * hole
    C = np.where(hole[..., None], C * 0.12, C)
# Vida dişi: eksen boyunca halka oluklar (eksen: normalin en küçük bileşeni)
m = cover & (pat == K.P_THREAD)
if m.any():
    tcoord = np.where((ay_ <= ax_) & (ay_ <= az_), y, np.where(ax_ <= az_, x, z))
    th = np.sin(2 * math.pi * tcoord / 0.006)
    Hh += 0.0006 * th * m
    C = np.where(m[..., None], C * (0.8 + 0.2 * th)[..., None], C)
    GL += 0.2 * m
# Kaynak dikişi: kıvrımlı tırtıklar
m = cover & (pat == K.P_WELD)
if m.any():
    wv = np.sin(2 * math.pi * (SA + SB) / 0.005 + 6 * fbm(x * 90, y * 90, z * 90, 2))
    Hh += 0.0008 * wv * m
    C = np.where(m[..., None], C * (0.8 + 0.12 * wv)[..., None], C)
# Kanvas örgüsü
m = cover & (pat == K.P_WEAVE)
if m.any():
    wv = np.sin(2 * math.pi * SA / 0.004) * np.sin(2 * math.pi * SB / 0.004)
    Hh += 0.0003 * wv * m
    C = np.where(m[..., None], C * (0.9 + 0.08 * wv)[..., None], C)
# Lastik dişi ve yanak çizgisi
tyre = cover & (pat == K.P_TYRE) & (WR > 0)
if tyre.any():
    dyw, dzw = y - WY, z - WZ
    rad = np.sqrt(dyw * dyw + dzw * dzw)
    th_ = np.arctan2(dyw, dzw)
    uu = x - WX
    tread = tyre & (np.abs(nx) < 0.6) & (rad > WR * 0.9)
    ph = th_ * 22 / (2 * math.pi) + np.abs(uu) * 3.0
    fr = ph - np.floor(ph)
    grv = tread & (fr < 0.45) & (np.abs(uu) > 0.015)
    Hh -= 0.009 * grv
    C = np.where(grv[..., None], C * 0.55, C)
log('DESENLER')

# ---------------------------------------------------------------- kadranlar: çizgiler, rakam benekleri, iki ibre (veri ve izleyici)
INK = lin_hex(0x16161A)
for (c, nrm, up, r, needle) in g.dials:
    c, nrm, up = np.array(c, np.float32), np.array(nrm, np.float32), np.array(up, np.float32)
    sd = np.cross(up, nrm)
    dx_, dy_, dz_ = x - c[0], y - c[1], z - c[2]
    off = dx_ * nrm[0] + dy_ * nrm[1] + dz_ * nrm[2]
    u = dx_ * sd[0] + dy_ * sd[1] + dz_ * sd[2]
    v = dx_ * up[0] + dy_ * up[1] + dz_ * up[2]
    rr = np.hypot(u, v)
    m = cover & (cls == K.DIAL) & (np.abs(off) < 0.006) & (rr < r * 1.02)
    if not m.any():
        continue
    th = np.degrees(np.arctan2(u, v)) % 360
    minor = (np.abs(((th + 5) % 10) - 5) < 0.9) & (rr > r * 0.8) & (rr < r * 0.93)
    major = (np.abs(((th + 15) % 30) - 15) < 1.4) & (rr > r * 0.7) & (rr < r * 0.93)
    ringl = (rr > r * 0.94) & (rr < r * 0.97)
    # Rakam benekleri: büyük çizgilerin içinde küçük iki çubuk
    ang = np.radians(np.round(th / 30) * 30)
    cu, cv = np.sin(ang) * r * 0.55, np.cos(ang) * r * 0.55
    du, dv = u - cu, v - cv
    num = (np.abs(du) < r * 0.07) & (np.abs(dv) < r * 0.09) & ((np.abs(du) > r * 0.03) | (np.abs(dv) > r * 0.06))
    ink = m & (minor | major | ringl | num)
    C = np.where(ink[..., None], INK, C)
    for k_, (a_, col_, w_) in enumerate(((needle, lin_hex(0x101010), 0.05), (needle + 0.22, lin_hex(0xC0391B), 0.035))):
        au, av = math.sin(a_), math.cos(a_)
        along = u * au + v * av
        acr = np.abs(-u * av + v * au)
        nd = m & (along > -r * 0.15) & (along < r * (0.86 - 0.1 * k_)) & (acr < r * w_ * np.clip(1 - along / r, 0.25, 1))
        C = np.where(nd[..., None], col_, C)
        Hh += 0.0006 * nd
    hub = m & (rr < r * 0.09)
    C = np.where(hub[..., None], lin_hex(0x2A2A2A), C)
    GL += 0.5 * m
log('KADRANLAR', len(g.dials))

# ---------------------------------------------------------------- künye levhası (kazınmış satırlar) ve şablon yazı (beyaz boya)
for mk in g.marks:
    kind = mk[0]
    c, nrm, up = np.array(mk[1], np.float32), np.array(mk[2], np.float32), np.array(mk[3], np.float32)
    w, h = mk[4], mk[5]
    sd = np.cross(up, nrm)
    dx_, dy_, dz_ = x - c[0], y - c[1], z - c[2]
    off = dx_ * nrm[0] + dy_ * nrm[1] + dz_ * nrm[2]
    u = dx_ * sd[0] + dy_ * sd[1] + dz_ * sd[2]
    v = dx_ * up[0] + dy_ * up[1] + dz_ * up[2]
    m = cover & (np.abs(off) < 0.006) & (np.abs(u) < w / 2) & (np.abs(v) < h / 2)
    if not m.any():
        continue
    seed = int(abs(c[0] * 1000 + c[1] * 3100 + c[2] * 7700)) % 997
    if kind == 'plate':
        m &= cls == K.BRIGHT
        bd = (np.abs(np.abs(u) - (w / 2 - 0.006)) < 0.0011) & (np.abs(v) < h / 2 - 0.005) | \
             (np.abs(np.abs(v) - (h / 2 - 0.006)) < 0.0011) & (np.abs(u) < w / 2 - 0.005)
        ch_w, ch_h, pitch_ = 0.0042, 0.0055, 0.0095
        rows_ = max(1, int((h - 0.02) / pitch_))
        ink = lin_hex(0x2A2C2E)
    else:
        rows_ = mk[6]
        ch_w, ch_h = w / max(4, int(w / 0.03)), h / rows_ * 0.62
        pitch_ = h / rows_
        bd = np.zeros_like(m)
        ink = lin_hex(0xD8D6CC)
    vr = (v + h / 2 - (h - rows_ * pitch_) / 2) / pitch_
    row = np.floor(vr)
    fv = vr - row
    ci = np.floor((u + w / 2) / ch_w)
    fu = (u + w / 2) / ch_w - ci
    on = hash3(ci.astype(np.int64) + seed, row.astype(np.int64), np.full(ci.shape, 7, np.int64)) > 0.22
    # Satır uzunluğu: her satır kendi boyunda biter
    rl = hash3(row.astype(np.int64), np.full(ci.shape, seed, np.int64), np.full(ci.shape, 3, np.int64))
    inrow = ((u + w / 2) / w < 0.45 + 0.5 * rl) & ((u + w / 2) > 0.008) & (row >= 0) & (row < rows_)
    glyph = (fu > 0.12) & (fu < 0.82) & (fv > 0.5 - ch_h / pitch_ / 2) & (fv < 0.5 + ch_h / pitch_ / 2)
    # Harfin içi: dikey ya da yatay çubuklar (yazı gibi dokulu)
    stroke = (fu < 0.3) | (fu > 0.64) | (np.abs(fv - 0.5) < ch_h / pitch_ * 0.14) | (fv > 0.5 + ch_h / pitch_ * 0.32)
    txt = m & on & inrow & glyph & stroke
    if kind == 'plate':
        C = np.where((txt | (m & bd))[..., None], ink, C)
        Hh -= 0.0003 * (txt | (m & bd))
    else:
        worn = fbm(x * 40, y * 40, z * 40, 2) > 0.66
        C = np.where((txt & ~worn)[..., None], mix(C, ink, 0.9), C)
log('ISARETLER', len(g.marks))


# ---------------------------------------------------------------- topun kendi işaretleri (paint kancası)
class _P:
    pass


P = _P()
for k_, v_ in dict(x=x, y=y, z=z, nx=nx, ny=ny, nz=nz, pid=pid, cls=cls, pat=pat, cover=cover, AO=AO, AOS=AOS, PITCH=PITCH, TIP=TIP,
                   lin_hex=lin_hex, fbm=fbm, mix=mix, K=K, n1=n1, n2=n2, hi=hi, SA=SA, SB=SB, PID=PID).items():
    setattr(P, k_, v_)
P.C, P.H, P.GL, P.OIL = C, Hh, GL, OIL
if hasattr(mod, 'paint'):
    mod.paint(P)
C, Hh, GL, OIL = P.C, P.H, P.GL, P.OIL
for (oc, orad) in g.oil:
    d_ = np.sqrt((x - oc[0]) ** 2 + (y - oc[1]) ** 2 + (z - oc[2]) ** 2)
    OIL = np.maximum(OIL, np.clip(1 - d_ / orad, 0, 1) ** 1.5 * cover)

# ---------------------------------------------------------------- boya (albedo), parlaklık (G) ve metal (B)
# v2 (2026-12-19, kullanıcı: "plastik gibi duruyor"): eskime katmanları iki ölçekte ve oyun uzaklığında görünür: rötuş ve solma
# lekeleri, yağmur ve toz akıntısı, kenarda incelmiş boya, koyu kenarlı boya atığı (astar, altında çelik), pas ve akıntısı,
# kuytuda kir, üstte ve dipte toz, çamur sıçraması. Metal ayrı kanalda: oyunda parıltının ve yansımanın rengi albedodan gelir.
paint = cls == K.PAINT
steel = cls == K.STEEL
bright = cls == K.BRIGHT
brass = cls == K.BRASS
copper = cls == K.COPPER
wood = cls == K.WOOD
canvas = cls == K.CANVAS
rubber = cls == K.RUBBER
glass = cls == K.GLASS
dial = cls == K.DIAL
leather = cls == K.LEATHER
blackp = cls == K.BLACK
concrete = cls == K.CONCRETE
rope = cls == K.ROPE
earth = cls == K.EARTH
painted = paint | blackp
dirty = ~(glass | dial)
WEAR = float(getattr(mod, 'WEAR', 1.0))
f32 = np.float32
convex = edge * np.clip((AOS - 0.72) / 0.2, 0, 1)
cav = np.clip((0.92 - AOS) / 0.5, 0, 1)
cavL = np.clip((0.88 - AO) / 0.5, 0, 1)
up = np.clip((ny - 0.25) / 0.6, 0, 1)
side = 1 - np.clip((np.abs(ny) - 0.35) / 0.35, 0, 1)
lum = (C @ np.array([0.2126, 0.7152, 0.0722], f32))[..., None]
m1 = fbm(x * 1.7 + 11.3, y * 1.7 + 2.1, z * 1.7 + 7.7, 3)      # 0,3–0,6 m: rötuş ve solma lekeleri
m2 = fbm(x * 0.6 + 4.2, y * 0.6 + 8.8, z * 0.6 + 1.3, 2)       # 1–2 m: sıcak-soğuk ton kayması
chipN = fbm(x * 15 + 2.3, y * 15 + 5.1, z * 15 + 1.7, 3)       # boya atığı kümeleri (~7 cm)
stk = fbm(x * 13 + 5.0, y * 0.55, z * 13, 3)                   # dikey akıntı (kir)
stk2 = fbm(x * 8 + 1.0, y * 0.4 + 3.0, z * 8 + 2.0, 3)         # dikey akıntı (toz, pas)
col = C * ((0.86 + 0.28 * m1) * (0.95 + 0.1 * n2))[..., None]
tint = np.stack([1 + 0.07 * (m2 - 0.5), np.ones_like(m2), 1 - 0.07 * (m2 - 0.5)], -1)
col = np.where(painted[..., None], col * tint, col)
# Güneşte solma: üst yüzler açılır ve rengi kaçar
PRIMER = lin_hex(getattr(mod, 'PRIMER', 0x5C3A2E))
fade = (0.14 + 0.26 * m1) * up * painted * WEAR
col = mix(col, lum * 1.3 + 0.008, fade)
# Yağmur izi: dik yüzlerde aşağı inen koyu şeritler
col *= (1 - 0.26 * WEAR * side * (painted | concrete | steel) * np.clip((stk - 0.47) / 0.22, 0, 1))[..., None]
# Kenar aşınması: incelmiş (açık) boya → koyu kenar → astar → çelik; kümeler halinde
wear = convex * (0.3 + 0.55 * hi + 0.5 * chipN) * WEAR
scratch = painted & (np.abs(fbm(x * 3 + 9, y * 30, z * 3, 2) - 0.5) < 0.003) & (hi > 0.55) & (n2 > 0.5) & (up < 0.5)
bare = painted & ((wear > 0.86) | scratch)
primer = painted & ~bare & (wear > 0.7)
rim = painted & ~bare & ~primer & (wear > 0.62)
thin = painted & ~bare & ~primer & ~rim & (wear > 0.4)
col = np.where(thin[..., None], col * 1.18 + 0.006, col)
col = np.where(rim[..., None], col * 0.7, col)
col = np.where(primer[..., None], mix(col, PRIMER * (0.85 + 0.3 * hi)[..., None], 0.78), col)
col = np.where(bare[..., None], lin_hex(0x7A7E82) * (0.7 + 0.45 * hi)[..., None], col)
Hh -= 0.00012 * (primer | bare)
# Döküm ve sac yüzeyinde ince portakal kabuğu (yakında ışığı kırar)
Hh += 0.00012 * (hi - 0.5) * painted
# Koyu çelik: soğuk ton, kenarları parlamış, lekeli
col = np.where(steel[..., None], mix(col, lin_hex(0x5C6064), 0.45) * np.array([0.96, 0.99, 1.05], f32), col)
col = np.where(steel[..., None], mix(col, lin_hex(0x8E9296) * (0.85 + 0.3 * hi)[..., None], 0.55 * convex * (hi > 0.4)), col)
col *= (1 - 0.22 * steel * np.clip((n2 - 0.55) / 0.25, 0, 1))[..., None]
# Parlak çelik (işlenmiş yüzey): ince çizik ve yağ filmi
col = np.where(bright[..., None], mix(col, lin_hex(0xB4B8BC), 0.6) * (0.82 + 0.3 * hi)[..., None], col)
# Pirinç ve bakır: ton oynaması, yarıkta kararma (oksit), kenarda parlaklık
col = np.where(brass[..., None], mix(col, lin_hex(0xDDB868), 0.65) * (0.82 + 0.36 * n2)[..., None], col)
col = np.where(brass[..., None], mix(col, col * np.array([0.5, 0.45, 0.32], f32), 0.55 * cav + 0.25 * np.clip((m1 - 0.55) / 0.2, 0, 1)), col)
col = np.where(brass[..., None], mix(col, lin_hex(0xE8C878), 0.45 * convex), col)
col = np.where(copper[..., None], mix(col, lin_hex(0xD08860), 0.5) * (0.8 + 0.4 * n2)[..., None], col)
# Ahşap: tahtalar, damar, aralık çizgisi, grileşme
hl = np.sqrt(nx * nx + nz * nz) + 1e-6
along = np.where(np.abs(ny) < 0.6, (-nz * x + nx * z) / hl, x)
across = np.where(np.abs(ny) < 0.6, y, z)
grain = fbm(along * 0.9 + 2.0, across * 34, (x + z) * 0.2, 3)
gap = (np.mod(across, 0.12) < 0.006).astype(f32)
wood_c = col * (0.7 + 0.5 * grain)[..., None] * (1 - 0.5 * gap)[..., None]
wood_c = mix(wood_c, lum * 1.1, 0.35 * np.clip((n1 - 0.4) / 0.3, 0, 1))
col = np.where(wood[..., None], wood_c, col)
Hh -= 0.003 * gap * wood
col = np.where((canvas | rope)[..., None], col * (0.8 + 0.34 * fbm(x * 18, y * 18, z * 18, 3))[..., None], col)
col = np.where(concrete[..., None], col * (0.8 + 0.36 * hi)[..., None] * (0.9 + 0.2 * m1)[..., None], col)
col = np.where(earth[..., None], col * (0.72 + 0.56 * fbm(x * 7, y * 7, z * 7, 3))[..., None], col)
col = np.where(leather[..., None], col * (0.78 + 0.38 * n2)[..., None] * (1 + 0.25 * convex)[..., None], col)
col = np.where(rubber[..., None], col * (0.88 + 0.24 * n2)[..., None], col)
gl_ = np.clip((ny + 0.2) / 1.2, 0, 1)
col = np.where(glass[..., None], col * (0.7 + 0.8 * gl_)[..., None] + 0.015 * n2[..., None], col)
# Pas: boya atığında, boyanın kuytusunda ve koyu çeliğin yarığında; altındaki dik yüze akıntı
rustN = fbm(x * 21 + 7.1, y * 21 + 1.3, z * 21 + 4.4, 3)
rust = dirty & ((bare & (rustN > 0.5)) | (painted & (cav > 0.45) & (rustN > 0.68)) | (steel & (cav > 0.3) & (rustN > 0.6)))
rustA = np.where(rust, np.clip(0.3 + 0.9 * (rustN - 0.5), 0.2, 0.85), 0).astype(f32) * min(WEAR, 1.2)
RUST = lin_hex(getattr(mod, 'RUST', 0x6B3B1F))
col = mix(col, RUST * (0.7 + 0.6 * hi)[..., None], rustA)
bleed = side * painted * np.clip((cavL + cav) * 0.8, 0, 1) * np.clip((stk2 - 0.62) / 0.2, 0, 1) * WEAR
col = mix(col, RUST * 0.9, 0.22 * bleed)
Hh += 0.0004 * rustA * (hi - 0.3)
# Kir: küçük ve büyük kuytu
GRIME = lin_hex(0x2B251C)
col = np.where(dirty[..., None], mix(col, GRIME * (0.8 + 0.4 * n2)[..., None], np.clip(0.55 * cav + 0.3 * cavL, 0, 0.8) * min(WEAR, 1.3)), col)
# Toz: üst yüzlerde (köşede daha çok), yere yakın her yüzde, dik yüzde açık akıntı; dipte çamur sıçraması
DUST = lin_hex(getattr(mod, 'DUST', 0x989080))
MUD = lin_hex(getattr(mod, 'MUD', 0x55493A))
dn = fbm(x * 2.3 + 3.3, y * 2.3, z * 2.3 + 9.1, 3)
dustUp = up ** 1.3 * (0.3 + 0.7 * dn) * (0.65 + 0.35 * cav)
gnd = np.clip(1 - y / 1.1, 0, 1) ** 1.6 * (0.4 + 0.6 * fbm(x * 3.1 + 2, y * 3.1, z * 3.1 + 5, 3))
washed = side * np.clip((stk2 - 0.58) / 0.2, 0, 1) * 0.5
dustA = (np.clip(0.6 * dustUp + 0.55 * gnd + 0.25 * washed, 0, 0.88) * WEAR * (dirty & ~earth)).astype(f32) * np.where(wood, 0.55, 1.0).astype(f32)
col = mix(col, DUST * (0.82 + 0.36 * n2)[..., None], dustA)
splash = (np.clip(1 - y / 0.35, 0, 1) * side * (fbm(x * 26, y * 26, z * 26, 2) > 0.6) * (dirty & ~earth & ~wood)).astype(f32) * min(WEAR, 1.0)
col = mix(col, MUD * (0.8 + 0.4 * hi)[..., None], 0.5 * splash)
# Yağ lekesi (koyu, parlak) ve namlu ağzında is
oilm = OIL * (0.55 + 0.45 * fbm(x * 9 + 3, y * 9, z * 9, 3))
col = mix(col, col * 0.42, np.clip(oilm, 0, 1) * 0.8)
tw = np.array(TIP, np.float64) + np.array(PITCH, np.float64)
dtip = np.sqrt((x - tw[0]) ** 2 + (y - tw[1]) ** 2 + (z - tw[2]) ** 2)
soot = np.clip(1 - dtip / getattr(mod, 'SOOT', 0.6), 0, 1) ** 1.5 * np.isin(pid, [PID.get('pitch', 3), PID.get('recoil', 4)]) * (0.7 + 0.3 * n2)
col = mix(col, lin_hex(0x17150F), 0.85 * soot)
col *= (0.74 + 0.26 * AO)[..., None]
col = np.where(cover[..., None], np.clip(col, 0, 1), np.clip(col, 0, 1)[cover].mean(0))
# Parlaklık (G): sınıfa göre; boya lekeli (satine yakın ve mat), aşınmış kenar ve yağ artırır; kir, toz, pas, is azaltır
gloss = (0.14 * paint + 0.2 * blackp + 0.42 * steel + 0.82 * bright + 0.72 * brass + 0.6 * copper + 0.95 * glass + 0.35 * dial
         + 0.3 * leather + 0.08 * rubber + 0.12 * concrete + 0.1 * wood)
gloss = gloss + 0.08 * (m1 - 0.5) * painted
gloss = np.where(bare, 0.4, gloss) + 0.35 * convex * steel + GL + 0.55 * oilm
gloss = np.where(primer, 0.08, gloss)
gloss *= (1 - 0.6 * cav) * (1 - 0.85 * dustA) * (1 - soot) * (1 - 0.7 * rustA) * (1 - 0.6 * splash)
gloss = np.clip(gloss, 0, 1) * cover
# Metal (B): çıplak metal, pirinç, bakır, işlenmiş ve koyu çelik; toz, pas, çamur ve is örter
metal = (bright | brass | copper).astype(f32) + 0.75 * bare + 0.85 * steel
metal *= (1 - 0.9 * dustA) * (1 - soot) * (1 - rustA) * (1 - 0.8 * splash)
metal = np.clip(metal, 0, 1) * cover
log('BOYA')

# ---------------------------------------------------------------- dokudaki kabartma → teğet normali (UV ekseninde türev)
pos = np.stack([x, y, z], -1)
gu = np.zeros_like(Hh)
gv = np.zeros_like(Hh)
du = np.linalg.norm(pos[:, 1:] - pos[:, :-1], axis=-1)
dv = np.linalg.norm(pos[1:, :] - pos[:-1, :], axis=-1)
step = 1.0 / DENS
okU = cover[:, 1:] & cover[:, :-1] & (du < step * 3)
okV = cover[1:, :] & cover[:-1, :] & (dv < step * 3)
gu[:, :-1] = np.where(okU, (Hh[:, 1:] - Hh[:, :-1]) / np.maximum(du, 1e-5), 0)
gv[:-1, :] = np.where(okV, (Hh[1:, :] - Hh[:-1, :]) / np.maximum(dv, 1e-5), 0)
gu = np.clip(gu, -1.5, 1.5)
gv = np.clip(gv, -1.5, 1.5)
D = np.stack([-gu, -gv, np.ones_like(gu)], -1)
D /= np.linalg.norm(D, axis=-1, keepdims=True)
NB = np.stack([NT[..., 0] + D[..., 0], NT[..., 1] + D[..., 1], NT[..., 2] * D[..., 2]], -1)
NB /= np.linalg.norm(NB, axis=-1, keepdims=True)
NB = np.where(cover[..., None], NB, np.array([0, 0, 1], np.float32))


def save(name, arr, srgb=False):
    im = bpy.data.images.new(name, TEX, TEX, alpha=True, float_buffer=False)
    im.colorspace_settings.name = 'sRGB' if srgb else 'Non-Color'
    px = np.ones((TEX, TEX, 4), np.float32)
    px[..., :3] = arr
    im.pixels.foreach_set(px.ravel())
    im.filepath_raw = os.path.join(OUT, name)
    im.file_format = 'PNG'
    im.save()
    log('KAYIT', name, os.path.getsize(im.filepath_raw))
    return im


srgb = np.where(col <= 0.0031308, col * 12.92, 1.055 * np.power(np.clip(col, 0, 1), 1 / 2.4) - 0.055)
im_alb = save(f'{GID}_albedo.png', np.clip(srgb, 0, 1), srgb=True)
NO = NB.copy()
NO[..., 1] *= -1
save(f'{GID}_normal.png', NO * 0.5 + 0.5)
im_nrm_b = save(f'{GID}_normal_blender.png', NB * 0.5 + 0.5)
aov = np.where(cover, 0.3 + 0.7 * AO * (0.78 + 0.22 * AOS), 1.0)
im_ao = save(f'{GID}_aos.png', np.stack([aov, gloss, metal], -1))
del Pp, Np
if CACHE_IN:
    log('BITTI (boya)')
    sys.exit(0)

# ---------------------------------------------------------------- uzak görünüşler
bpy.data.objects.remove(ground, do_unlink=True)
LOD_TRIS = getattr(mod, 'LOD_TRIS', None)
near_tris = {o.name: sum(len(p.vertices) - 2 for p in o.data.polygons) for o in objs}
total_near = sum(near_tris.values())
levels = (('orta', 2, 3.0, (LOD_TRIS or (max(6000, total_near // 5), 2600))[0]), ('lod', 1, 6.0, (LOD_TRIS or (0, 2600))[1]))
lods = []
for suffix, drop, dis_ang, target in levels:
    made = []
    for o in objs:
        me = o.data.copy()
        me.name = f'{o.name}-{suffix}'
        bm = bmesh.new()
        bm.from_mesh(me)
        lay = bm.faces.layers.int.get('lvl')
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if f[lay] >= drop], context='FACES')
        bm.to_mesh(me)
        bm.free()
        lo = bpy.data.objects.new(f'{o.name}-{suffix}', me)
        lo.location = o.location
        scene.collection.objects.link(lo)
        d1 = lo.modifiers.new('d1', 'DECIMATE')
        d1.decimate_type = 'DISSOLVE'
        d1.angle_limit = math.radians(dis_ang)
        d1.delimit = {'UV', 'SHARP'}
        made.append(lo)
    dg = bpy.context.evaluated_depsgraph_get()
    after = {lo.name: sum(len(p.vertices) - 2 for p in lo.evaluated_get(dg).data.polygons) for lo in made}
    tot = max(1, sum(after.values()))
    ratio = min(1.0, target / tot)
    for lo in made:
        if ratio < 0.98:
            d2 = lo.modifiers.new('d2', 'DECIMATE')
            d2.decimate_type = 'COLLAPSE'
            d2.ratio = ratio
        dg = bpy.context.evaluated_depsgraph_get()
        ev = lo.evaluated_get(dg)
        m2 = bpy.data.meshes.new_from_object(ev)
        m2.validate(clean_customdata=False)   # çöken kenarlardan kalan bozuk yüzler (glTF "not valid" uyarısı)
        lo.modifiers.clear()
        lo.data = m2
        m2.name = lo.name
        lods.append(lo)
    log('LOD', suffix, total_near, '->', sum(sum(len(p.vertices) - 2 for p in lo.data.polygons) for lo in made))

# ---------------------------------------------------------------- dışa aktarım (Draco): parçalar kendi ekseninde, boş namlu ucu
pose(0)
for o in objs + lods:
    o.rotation_euler = (0, 0, 0)
    o.data.materials.clear()
    for a in ('col', 'wc'):
        if a in o.data.color_attributes:
            o.data.color_attributes.remove(o.data.color_attributes[a])
    for a in ('cls', 'pat', 'wr', 'lvl', 'smooth'):
        if a in o.data.attributes:
            o.data.attributes.remove(o.data.attributes[a])
muz = bpy.data.objects.new('muzzle', None)
muz.location = bl(tuple(np.array(TIP) + np.array(PITCH)))
scene.collection.objects.link(muz)
# Araçlar (2026-12-22): her namlunun ucu ayrı boş düğüm (muzzle0, muzzle1…; beşik eksenine göre mod.TIPS, dinlenme duruşunda)
TIPS = [tuple(t) for t in getattr(mod, 'TIPS', [])]
muzs = []
for i_, t_ in enumerate(TIPS):
    e_ = bpy.data.objects.new(f'muzzle{i_}', None)
    e_.location = bl(tuple(np.array(t_) + np.array(PITCH)))
    scene.collection.objects.link(e_)
    muzs.append(e_)
bpy.ops.object.select_all(action='DESELECT')
for o in objs + lods + [muz] + muzs:
    o.select_set(True)
glb = os.path.join(OUT, f'{GID}.glb')
bpy.ops.export_scene.gltf(
    filepath=glb, export_format='GLB', use_selection=True, export_yup=True, export_apply=True, export_materials='NONE',
    export_texcoords=True, export_normals=True, export_vertex_color='NONE',
    export_draco_mesh_compression_enable=True, export_draco_mesh_compression_level=6,
    export_draco_position_quantization=14, export_draco_normal_quantization=10, export_draco_texcoord_quantization=12,
)
tris = {o.name: sum(len(p.vertices) - 2 for p in o.data.polygons) for o in objs + lods}
# Gövdenin (base) oyun eksenindeki kutusu: araç mevzisinin boyu bundan (structures.ts)
_bi = np.nonzero(fpart == g.parts.index('base'))[0] if 'base' in g.parts else []
_bv = V[np.unique(np.concatenate([np.array(g.F[i]) for i in _bi]))] if len(_bi) else np.zeros((1, 3))
json.dump({'gun': GID, 'pitch': PITCH, 'tip': TIP, 'tips': TIPS, 'recoil': list(getattr(mod, 'RECOIL', [])), 'tris': tris, 'dens': DENS,
           'tex': TEX, 'elev': list(g.elev),
           'base_box': [round(float(v), 3) for v in (*_bv.min(0), *_bv.max(0))],
           'size': [round(v, 3) for v in (max(o.dimensions) for o in objs)]}, open(os.path.join(OUT, f'{GID}_bilgi.json'), 'w'), indent=1)
log('GLB', glb, os.path.getsize(glb), 'ucgen', tris)

# ---------------------------------------------------------------- önizleme (Cycles, doku, normal ve parlaklıkla)
if PREVIEW:
    mat = bpy.data.materials.new('onizleme')
    mat.use_nodes = True
    nt = mat.node_tree
    bs = nt.nodes['Principled BSDF']
    ta = nt.nodes.new('ShaderNodeTexImage')
    ta.image = im_alb
    tn = nt.nodes.new('ShaderNodeTexImage')
    tn.image = im_nrm_b
    tn.image.colorspace_settings.name = 'Non-Color'
    tg = nt.nodes.new('ShaderNodeTexImage')
    tg.image = im_ao
    tg.image.colorspace_settings.name = 'Non-Color'
    sep = nt.nodes.new('ShaderNodeSeparateColor')
    nt.links.new(tg.outputs['Color'], sep.inputs['Color'])
    inv = nt.nodes.new('ShaderNodeMapRange')
    inv.inputs['To Min'].default_value = 0.9
    inv.inputs['To Max'].default_value = 0.3
    nt.links.new(sep.outputs['Green'], inv.inputs['Value'])
    nt.links.new(inv.outputs['Result'], bs.inputs['Roughness'])
    nt.links.new(sep.outputs['Blue'], bs.inputs['Metallic'])
    nm = nt.nodes.new('ShaderNodeNormalMap')
    nt.links.new(ta.outputs['Color'], bs.inputs['Base Color'])
    nt.links.new(tn.outputs['Color'], nm.inputs['Color'])
    nt.links.new(nm.outputs['Normal'], bs.inputs['Normal'])
    for o in objs + lods:
        o.data.materials.append(mat)
    bpy.ops.mesh.primitive_plane_add(size=80)
    fl = bpy.context.active_object
    fm = bpy.data.materials.new('zemin')
    fm.use_nodes = True
    fm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.3, 0.29, 0.25, 1)
    fl.data.materials.append(fm)
    sun = bpy.data.objects.new('gunes', bpy.data.lights.new('gunes', 'SUN'))
    sun.data.energy = 3.4
    sun.data.angle = math.radians(2)
    sun.rotation_euler = (math.radians(48), math.radians(8), math.radians(38))
    scene.collection.objects.link(sun)
    scene.world.use_nodes = True
    scene.world.node_tree.nodes['Background'].inputs['Color'].default_value = (0.55, 0.63, 0.75, 1)
    scene.world.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.9
    scene.cycles.samples = 32
    scene.cycles.use_denoising = True
    scene.render.resolution_x, scene.render.resolution_y = 1200, 780
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
    scene.collection.objects.link(cam)
    scene.camera = cam
    for suffix, group in (('', objs), ('-orta', [o for o in lods if o.name.endswith('-orta')]), ('-lod', [o for o in lods if o.name.endswith('-lod')])):
        for o in objs + lods:
            o.hide_render = o not in group
        for el in (POSES if suffix == '' else POSES[:1]):
            pose_set(group, el)
            for view, d in VIEWDIRS.items():
                if suffix and view not in ('a',):
                    continue
                if VIEWS and view not in VIEWS:
                    continue
                frame_cam(cam, group, d, 1.2)
                scene.render.filepath = os.path.join(OUT, f'on_{GID}{suffix}_{int(el)}_{view}.png')
                bpy.ops.render.render(write_still=True)
    log('ONIZLEME')
log('BITTI')
