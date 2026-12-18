# Yılbaşı hangarı: sahneyi kurar, önizler, ışığı pişirir, dışa aktarır. hangar.py içinden okunur.
import time
import numpy as np

T0 = time.time()


def log(*a): print(f'[{time.time() - T0:6.1f}s]', *a, flush=True)


# ------------------------------------------------------------------ kur
shell()
doors()
esya()
susler()
yakin()
# zemin: tek düzlem, kendi ışık haritasıyla
buck('zemin')
add([(-W, Y0, 0), (W, Y0, 0), (W, Y1, 0), (-W, Y1, 0)], [(0, 1, 2, 3)], hx('#8f938f'))

scene = bpy.context.scene
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
L_SET = ['govde']                                   # ışık haritalı
V_SET = ['ince'] + [f'yakin{i}' for i in range(6)]  # köşe ışıklı
GLOW_SET = ['isik', 'isik27', 'ofis', 'gece'] + [f'lamba{i}' for i in range(1, 7)]
# Tabela iki parça: gövdesi köşe ışıklı 'yil27', ışıklı yüzü 'isik27'
V_SET.append('yil27')
OBJ = {}
for name, b in BUCKS.items():
    if not b.f: continue
    v = np.array(b.v, dtype=np.float64)
    off = Vector((0, 0, 0))
    if name.startswith('yakin'):
        a, m = KUMELER[int(name[5:])]
        off = Vector((math.cos(DEG(a)) * (R_NOM + m), math.sin(DEG(a)) * (R_NOM + m), 0))
        v = v - np.array(off)
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(p) for p in v], [], b.f)
    col = me.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER')
    flat = []
    for c in b.c:
        for q in c: flat += [q[0], q[1], q[2], q[3] if len(q) > 3 else 0.05]
    # from_pydata köşe sırasını korur
    col.data.foreach_set('color', np.array(flat, dtype=np.float32))
    me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    me.update()
    me.set_sharp_from_angle(angle=DEG(43))
    if any(b.s):
        # yaprak yüzlerinin kenarları yumuşak kalsın
        le = np.empty(len(me.loops), dtype=np.int32)
        me.loops.foreach_get('edge_index', le)
        tot = np.empty(len(me.polygons), dtype=np.int32)
        me.polygons.foreach_get('loop_total', tot)
        sh = np.empty(len(me.edges), dtype=bool)
        me.edges.foreach_get('use_edge_sharp', sh)
        sh[le[np.repeat(np.array(b.s, dtype=bool), tot)]] = False
        me.edges.foreach_set('use_edge_sharp', sh)
        me.update()
    ob = bpy.data.objects.new(name, me)
    ob.location = off
    scene.collection.objects.link(ob)
    OBJ[name] = ob
tri = {n: sum(len(p.vertices) - 2 for p in o.data.polygons) for n, o in OBJ.items()}
log('üçgen', sum(tri.values()), tri)
log('ampul', len(BULBS), 'süs ışığı', len(DECO), 'ortam', len(PRAC))


# ------------------------------------------------------------------ malzeme
def mat(name, emit=0.0, glossy=False):
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    at_ = nt.nodes.new('ShaderNodeVertexColor')
    at_.layer_name = 'Col'
    if emit:
        e = nt.nodes.new('ShaderNodeEmission')
        e.inputs['Strength'].default_value = emit
        nt.links.new(at_.outputs['Color'], e.inputs['Color'])
        nt.links.new(e.outputs[0], out.inputs[0])
        return m
    p = nt.nodes.new('ShaderNodeBsdfPrincipled')
    nt.links.new(at_.outputs['Color'], p.inputs['Base Color'])
    p.inputs['Roughness'].default_value = 0.75
    if glossy:
        r = nt.nodes.new('ShaderNodeMapRange')
        r.inputs['From Min'].default_value = 0
        r.inputs['From Max'].default_value = 1
        r.inputs['To Min'].default_value = 0.85
        r.inputs['To Max'].default_value = 0.06
        nt.links.new(at_.outputs['Alpha'], r.inputs['Value'])
        nt.links.new(r.outputs[0], p.inputs['Roughness'])
    nt.links.new(p.outputs[0], out.inputs[0])
    return m


M_BASE = mat('yuzey', 0, MODE == 'bak')
for n, o in OBJ.items():
    if n in GLOW_SET: continue
    o.data.materials.append(M_BASE)

# ------------------------------------------------------------------ ışıklar (kanal başına)
CH = 9
LIGHTS = [[] for _ in range(CH)]


def light(ch, kind, loc, w, size=0.1, rot=None, col=(1, 1, 1), cone=None):
    d = bpy.data.lights.new(f'isik{ch}', kind)
    d.energy = w
    d.color = col
    if kind == 'SUN': d.angle = size
    else: d.shadow_soft_size = size
    if cone:
        d.spot_size = cone
        d.spot_blend = 0.7
    o = bpy.data.objects.new(d.name, d)
    o.location = loc
    if rot: o.rotation_euler = rot
    scene.collection.objects.link(o)
    LIGHTS[ch].append(o)
    return o


for i, y in enumerate(ROWS):
    for x in LAMP_X:
        z = 10.2 if abs(x) < 10 else 9.5
        light(i, 'SPOT', (x, y, z - 0.05), 2600, 0.42, (0, 0, 0), cone=DEG(114))
moon = Vector((0.36, -0.84, -0.50)).normalized()
light(6, 'SUN', (0, 60, 30), 5.0, DEG(0.8), moon.to_track_quat('-Z', 'Y').to_euler())
for p, w in DECO: light(7, 'POINT', p, w, 0.22)
for p, w, s in PRAC: light(8, 'POINT', p, w, s)
world = bpy.data.worlds.new('dunya')
scene.world = world
bg = next(n for n in world.node_tree.nodes if n.type == 'BACKGROUND')
bg.inputs['Color'].default_value = (1, 1, 1, 1)
SKY = 0.10


def only(mask):
    for i, g in enumerate(LIGHTS):
        for o in g: o.hide_render = not mask[i]
    bg.inputs['Strength'].default_value = SKY if mask[6] else 0.0


# Ön açıklığı kapatan sıçrama yüzeyi (dışa aktarılmaz)
fr = bpy.data.meshes.new('on')
fr.from_pydata([(-W, Y0, 0), (W, Y0, 0), (W, Y0, 18), (-W, Y0, 18)], [], [(3, 2, 1, 0)])
fr.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER').data.foreach_set('color', np.full(16, 0.3, dtype=np.float32))
fr.materials.append(M_BASE)
front = bpy.data.objects.new('on', fr)
scene.collection.objects.link(front)

# ------------------------------------------------------------------ Cycles
scene.render.engine = 'CYCLES'
try:
    pr = bpy.context.preferences.addons['cycles'].preferences
    pr.compute_device_type = 'ONEAPI'
    pr.get_devices()
    for d in pr.devices: d.use = d.type == 'ONEAPI'
    scene.cycles.device = 'GPU'
except Exception as e: print('GPU yok', e)
scene.cycles.max_bounces = 6
scene.cycles.diffuse_bounces = 4
scene.cycles.sample_clamp_indirect = 8
scene.cycles.use_light_tree = True


def glow_mats():
    """Önizleme: ışıklı parçalar ve ampuller."""
    for n, s in (('isik', 5), ('isik27', 5), ('ofis', 2.2), ('gece', 0.06)):
        if n in OBJ: OBJ[n].data.materials.append(mat('p_' + n, s))
    for i in range(1, 7): OBJ[f'lamba{i}'].data.materials.append(mat(f'p_lamba{i}', 26))
    for n in ('gece', 'ofis'): OBJ[n].visible_shadow = False


if MODE == 'bak':
    glow_mats()
    mask = [c == '1' for c in opt('--isik', '1' * CH)]
    only(mask)
    for i in range(1, 7): OBJ[f'lamba{i}'].hide_render = not mask[i - 1]
    if mask[7]:
        me = bpy.data.meshes.new('ampul')
        vs, fs, cs = [], [], []
        for x, y, z, c, k, r in BULBS:
            o = len(vs)
            q = r * 0.62
            vs += [(x - q, y, z), (x + q, y, z), (x, y - q, z), (x, y + q, z), (x, y, z - q), (x, y, z + q)]
            cc = hx('#%06x' % c)
            for t in ((0, 2, 5), (2, 1, 5), (1, 3, 5), (3, 0, 5), (2, 0, 4), (1, 2, 4), (3, 1, 4), (0, 3, 4)):
                fs.append(tuple(o + i for i in t))
                cs += [*cc, 1] * 3
        me.from_pydata(vs, [], fs)
        me.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER').data.foreach_set('color', np.array(cs, dtype=np.float32))
        me.materials.append(mat('p_ampul', 9))
        scene.collection.objects.link(bpy.data.objects.new('ampul', me))
    else:
        OBJ['isik'].hide_render = OBJ['isik27'].hide_render = True
    if not mask[8]: OBJ['ofis'].hide_render = True
    # uçak yerine kukla
    if '--kukla' in argv:
        r = opt('--kukla', 6.0)
        bpy.ops.mesh.primitive_cylinder_add(radius=0.7, depth=r * 1.7, location=(0, 0, 1.6), rotation=(DEG(90), 0, 0.7))
        bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 1.5), rotation=(0, 0, 0.7))
        bpy.context.object.scale = (2 * r, 1.6, 0.2)
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
    scene.collection.objects.link(cam)
    scene.camera = cam
    cam.data.sensor_fit = 'VERTICAL'
    cam.data.angle_y = DEG(opt('--fov', 40.0))
    cam.data.clip_end = 300
    shots = [s.split(':') for s in opt('--cekim', 'bak:0,-27,3.4:0,0,2.4').split(';')]   # ad:göz:hedef;…
    px = opt('--px', 1280)
    scene.render.resolution_x, scene.render.resolution_y = px, int(px / opt('--oran', 2.0))
    scene.cycles.samples = opt('--ornek', 96)
    scene.cycles.use_denoising = True
    scene.cycles.denoiser = 'OPENIMAGEDENOISE'
    scene.view_settings.view_transform = 'AgX'
    scene.view_settings.exposure = opt('--poz', 0.0)
    scene.render.use_persistent_data = True
    for ad, e, h in shots:
        e, h = [[float(q) for q in k.split(',')] for k in (e, h)]
        cam.location = e
        cam.rotation_euler = (Vector(h) - Vector(e)).to_track_quat('-Z', 'Y').to_euler()
        scene.render.filepath = os.path.join(OUT, ad + '.png')
        bpy.ops.render.render(write_still=True)
        log('çizildi', scene.render.filepath)

if MODE == 'pisir':
    BOY, ZBOY = opt('--boy', 2048), opt('--zemin', 1024)
    SPP, VSPP = opt('--ornek', 512), opt('--kose', 384)
    for n in GLOW_SET:
        if n in OBJ: OBJ[n].hide_render = True
    vl = bpy.context.view_layer

    def sel(*obs):
        bpy.ops.object.select_all(action='DESELECT')
        for o in obs: o.select_set(True)
        vl.objects.active = obs[0]

    # ---- UV: gövde
    g = OBJ['govde']
    g.data.uv_layers.new(name='isik')
    sel(g)
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=DEG(66), island_margin=0.0, area_weight=0.0, correct_aspect=False, scale_to_bounds=False)
    log('açıldı')
    bpy.ops.uv.average_islands_scale()
    bpy.ops.object.mode_set(mode='OBJECT')
    # adaları sıklığa göre büyüt (parça başına tek sıklık)
    me = g.data
    uv = np.empty(len(me.loops) * 2, dtype=np.float32)
    me.uv_layers['isik'].data.foreach_get('uv', uv)
    uv = uv.reshape(-1, 2)
    start = np.empty(len(me.polygons), dtype=np.int32)
    total = np.empty(len(me.polygons), dtype=np.int32)
    me.polygons.foreach_get('loop_start', start)
    me.polygons.foreach_get('loop_total', total)
    d = np.repeat(np.array(BUCKS['govde'].d, dtype=np.float32), total)
    # ada merkezi yerine başlangıca göre ölçek: paketleyici nasılsa yeniden yerleştirir
    uv *= d[:, None]
    me.uv_layers['isik'].data.foreach_set('uv', uv.ravel())
    sel(g)
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.select_all(action='SELECT')
    bpy.ops.uv.pack_islands(udim_source='CLOSEST_UDIM', rotate=True, rotate_method='AXIS_ALIGNED', scale=True, margin_method='FRACTION', margin=1.6 / BOY, shape_method='AABB')
    bpy.ops.object.mode_set(mode='OBJECT')
    me.uv_layers['isik'].data.foreach_get('uv', uv.ravel())
    q = np.empty(len(me.loops) * 2, dtype=np.float32)
    me.uv_layers['isik'].data.foreach_get('uv', q)
    q = q.reshape(-1, 2)
    area = 0.0
    for s, t in zip(start, total):
        p = q[s:s + t]
        x, y = p[:, 0], p[:, 1]
        area += abs(np.dot(x, np.roll(y, -1)) - np.dot(y, np.roll(x, -1))) / 2
    log('paketlendi; doluluk %.2f, sınır %s %s' % (area, q.min(0), q.max(0)))
    # ---- UV: zemin
    z = OBJ['zemin']
    z.data.uv_layers.new(name='isik')
    z.data.uv_layers['isik'].data.foreach_set('uv', np.array([0, 0, 1, 0, 1, 1, 0, 1], dtype=np.float32))

    def target(ob, name, size):
        im = bpy.data.images.new(name, size, size, alpha=False, float_buffer=True, is_data=True)
        m = M_BASE.copy()
        m.name = 'm_' + name
        n = m.node_tree.nodes.new('ShaderNodeTexImage')
        n.image = im
        m.node_tree.nodes.active = n
        ob.data.materials.clear()
        ob.data.materials.append(m)
        return im

    IM = {'govde': target(g, 'govde', BOY), 'zemin': target(z, 'zemin', ZBOY)}
    near = [OBJ[f'yakin{i}'] for i in range(6)]
    VO = [OBJ[n] for n in V_SET]
    for o in VO:
        o.data.color_attributes.new('Pis', 'FLOAT_COLOR', 'CORNER')
        o.data.color_attributes.active_color = o.data.color_attributes['Pis']
    tex = {k: np.zeros((CH, v.size[0], v.size[1]), dtype=np.float32) for k, v in IM.items()}
    ver = {o.name: np.zeros((CH, len(o.data.loops)), dtype=np.float32) for o in VO}
    for c in range(CH):
        only([i == c for i in range(CH)])
        # yüzeyler: yürüyen kümeler yerde gölge bırakmasın
        for o in near: o.hide_render = True
        OBJ['yil27'].hide_render = False
        scene.cycles.samples = SPP
        sel(g, z)
        bpy.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT', 'INDIRECT'}, margin=6, use_clear=True, target='IMAGE_TEXTURES')
        for k, im in IM.items():
            a = np.empty(im.size[0] * im.size[1] * 4, dtype=np.float32)
            im.pixels.foreach_get(a)
            a = a.reshape(im.size[1], im.size[0], 4)
            tex[k][c] = a[:, :, :3].mean(axis=2)
        for o in near: o.hide_render = False
        scene.cycles.samples = VSPP
        sel(*VO)
        bpy.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT', 'INDIRECT'}, use_clear=True, target='VERTEX_COLORS')
        for o in VO:
            a = np.empty(len(o.data.loops) * 4, dtype=np.float32)
            o.data.color_attributes['Pis'].data.foreach_get('color', a)
            ver[o.name][c] = a.reshape(-1, 4)[:, :3].mean(axis=1)
        log('kanal', c, 'ortalama', {k: round(float(tex[k][c].mean()), 4) for k in tex}, 'en çok', {k: round(float(np.percentile(tex[k][c], 99.8)), 2) for k in tex},
            'köşe', round(float(np.percentile(ver['ince'][c], 99)), 2))
    np.savez_compressed(os.path.join(OUT, 'ham.npz'), **{'t_' + k: v.astype(np.float16) for k, v in tex.items()}, **{'v_' + k: v.astype(np.float16) for k, v in ver.items()})
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'hangar.blend'), compress=True)
    json.dump({'ampul': BULBS, 'kume': KUMELER, 'r': R_NOM, 'ucgen': tri}, open(os.path.join(OUT, 'ham.json'), 'w'))
    log('ham yazıldı')
