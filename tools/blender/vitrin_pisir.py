# Sergi hangarı: sahneyi kurar, önizler, üç ışık kanalını pişirir. vitrin.py içinden okunur (yöntem hangar_pisir.py ile aynı).
scene = bpy.context.scene
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
V_SET = ['ince', 'ayrinti'] + [f'yakin{i}' for i in range(len(KUMELER))]      # köşe ışıklı
GLOW_SET = ['cam', 'lamba', 'dip']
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
    col.data.foreach_set('color', np.array(flat, dtype=np.float32))
    # yüzeyin katı (vitrin_yuzey.py) ve metreyle doku koordinatı; ışık haritası olanlarda önce o
    if name in ('govde', 'zemin'): me.uv_layers.new(name='isik')
    me.uv_layers.new(name='doku').data.foreach_set('uv', np.array([t for f in b.u for q in f for t in q], dtype=np.float32) if name not in GLOW_SET else np.zeros(len(me.loops) * 2, dtype=np.float32))
    me.attributes.new('sik', 'FLOAT', 'FACE').data.foreach_set('value', np.array(b.d, dtype=np.float32))
    me.attributes.new('malz', 'INT', 'FACE').data.foreach_set('value', np.array(b.m, dtype=np.int32))
    me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    me.update()
    me.set_sharp_from_angle(angle=DEG(43))
    ob = bpy.data.objects.new(name, me)
    ob.location = off
    scene.collection.objects.link(ob)
    OBJ[name] = ob


def agac(objs):
    from mathutils.bvhtree import BVHTree
    v, f = [], []
    for o in objs:
        k = len(v)
        v += [o.location + q.co for q in o.data.vertices]
        f += [[k + i for i in p.vertices] for p in o.data.polygons]
    return BVHTree.FromPolygons(v, f)


def dis_yuz():
    """Kutuların salonun dışında kalan yüzleri (kapının arkası, çatı çerçevesinin üstü) hiç görünmez: ışık haritasında yer tutmasın."""
    import bmesh
    b = agac([o for n, o in OBJ.items() if n not in GLOW_SET])
    me = OBJ['govde'].data
    bm = bmesh.new()
    bm.from_mesh(me)
    at = []
    for p in bm.faces:
        c = p.calc_center_median()
        if (abs(c.x) >= W - 0.01 or abs(c.y) >= L - 0.01 or c.z >= tepe(min(W, abs(c.x))) - 0.05) and b.ray_cast(c + p.normal * 0.02, p.normal, 200.0)[0] is None: at.append(p)
    log('dış yüz atıldı', len(at), 'alan', round(sum(p.calc_area() for p in at), 1))
    bmesh.ops.delete(bm, geom=at, context='FACES')
    bm.to_mesh(me)
    bm.free()
    me.update()


dis_yuz()
tri = {n: sum(len(p.vertices) - 2 for p in o.data.polygons) for n, o in OBJ.items()}
log('üçgen', sum(tri.values()), tri)


def ters_yuz():
    """Pişirme yüzün önünden ışın atar: salonun dışına bakan yüz içeride kara kalır. Önü boşluğa bakan alanı yazar (pencereden kaçan ışınlar az)."""
    b = agac([o for n, o in OBJ.items() if n not in GLOW_SET])
    for n in ('govde', 'ince', 'ayrinti'):
        o = OBJ[n]
        kac = sum(p.area for p in o.data.polygons if b.ray_cast(p.center + p.normal * 0.02, p.normal, 200.0)[0] is None)
        log('dışa bakan alan', n, round(kac, 1), '/', round(sum(p.area for p in o.data.polygons), 1))
        kotu = sorted((p for p in o.data.polygons if b.ray_cast(p.center + p.normal * 0.02, p.normal, 200.0)[0] is None), key=lambda p: -p.area)[:6]
        for p in kotu: log('   ', [round(q, 1) for q in p.center], [round(q, 2) for q in p.normal], round(p.area, 2))


ters_yuz()


def mat(name, emit=0.0, color=None):
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    if emit:
        e = nt.nodes.new('ShaderNodeEmission')
        e.inputs['Strength'].default_value = emit
        e.inputs['Color'].default_value = (*(color or (1, 1, 1)), 1)
        nt.links.new(e.outputs[0], out.inputs[0])
        return m
    at_ = nt.nodes.new('ShaderNodeVertexColor')
    at_.layer_name = 'Col'
    p = nt.nodes.new('ShaderNodeBsdfPrincipled')
    nt.links.new(at_.outputs['Color'], p.inputs['Base Color'])
    if MODE == 'bak':
        r = nt.nodes.new('ShaderNodeMapRange')
        r.inputs['To Min'].default_value = 0.85
        r.inputs['To Max'].default_value = 0.06
        nt.links.new(at_.outputs['Alpha'], r.inputs['Value'])
        nt.links.new(r.outputs[0], p.inputs['Roughness'])
    else: p.inputs['Roughness'].default_value = 0.8
    nt.links.new(p.outputs[0], out.inputs[0])
    return m


M_BASE = mat('yuzey')
for n, o in OBJ.items():
    if n not in GLOW_SET: o.data.materials.append(M_BASE)

# ------------------------------------------------------------------ ışıklar
LIGHTS = [[] for _ in range(CH)]


def light(ch, kind, loc, w, size=0.1, d=(0, 0, -1), cone=None, area=None):
    l = bpy.data.lights.new(f'isik{ch}', kind)
    l.energy = w
    if kind == 'SUN': l.angle = size
    elif kind == 'AREA':
        l.shape = 'RECTANGLE'
        l.size, l.size_y = area
        l.spread = DEG(170)
    else: l.shadow_soft_size = size
    if cone:
        l.spot_size = cone
        l.spot_blend = 0.75
    o = bpy.data.objects.new(l.name, l)
    o.location = loc
    o.rotation_euler = Vector(d).to_track_quat('-Z', 'Y').to_euler()
    scene.collection.objects.link(o)
    LIGHTS[ch].append(o)
    return o


# Gün ışığı: her açıklıkta gök parçası; güneş sağdan, pencere lekeleri duvar dibine düşer
light(0, 'AREA', (0, 0, tepe(SKY_X) + 0.48), 1.45 * math.pi * 4 * SKY_X * SKY_Y, area=(2 * SKY_X, 2 * SKY_Y))
for s in (-1, 1):
    for b in range(10):
        o = light(0, 'AREA', (s * (W + 0.40), RIBS[b] + BAY / 2, 5.5), 0.95 * math.pi * 4.5 * 4.3, d=(-s, 0, -0.12), area=(4.5, 4.3))
    for x, w, h in ((0, 15, 6.6), (-12.2, 9, 5.0), (12.2, 9, 5.0)):
        light(0, 'AREA', (x, s * (L + 0.36), LUN_Z + h / 2 + 0.1), 0.7 * math.pi * w * h, d=(0, -s, -0.15), area=(w, h))
    for x in (-16.8, -5.6, 5.6, 16.8):
        if s > 0: light(0, 'AREA', (x, L + 0.12, 6.8), 0.8 * math.pi * 11 * 2.3, d=(0, -1, -0.15), area=(11, 2.3))
gun = Vector((-math.cos(DEG(50)) * math.cos(DEG(24)), -math.cos(DEG(50)) * math.sin(DEG(24)), -math.sin(DEG(50))))
light(0, 'SUN', (60, 0, 60), 5.5, DEG(1.1), gun)
# Açık zeminden tavana dönen ışık: pişmiş seker az kalır, tahta kaplama boz görünürdü
light(0, 'AREA', (0, 0, 0.6), 0.11 * math.pi * 56 * 58, d=(0, 0, 1), area=(56, 58))
for x, y, z in LAMPS: light(1, 'SPOT', (x, y, z - 0.06), 4600, 0.6, cone=DEG(124))
for x, y, s in UPS: light(2, 'SPOT', (x, y, 0.16), 460, 0.12, d=(s * 0.09, 0, 1), cone=DEG(62))
world = bpy.data.worlds.new('dunya')
scene.world = world
next(n for n in world.node_tree.nodes if n.type == 'BACKGROUND').inputs['Strength'].default_value = 0.0


def only(mask):
    for i, g in enumerate(LIGHTS):
        for o in g: o.hide_render = not mask[i]


# ------------------------------------------------------------------ Cycles
scene.render.engine = 'CYCLES'
try:
    pr = bpy.context.preferences.addons['cycles'].preferences
    pr.compute_device_type = 'ONEAPI'
    pr.get_devices()
    for d in pr.devices: d.use = d.type == 'ONEAPI'
    scene.cycles.device = 'GPU'
except Exception as e: print('GPU yok', e)
scene.cycles.max_bounces = 7
scene.cycles.diffuse_bounces = 5
scene.cycles.sample_clamp_indirect = 8
scene.cycles.use_light_tree = True

if MODE == 'bak':
    mask = [c == '1' for c in opt('--isik', '1' * CH)]
    only(mask)
    OBJ['cam'].data.materials.append(mat('p_cam', 1.5 if mask[0] else 0.05, (0.80, 0.90, 1.0) if mask[0] else (0.2, 0.35, 0.8)))
    OBJ['cam'].visible_shadow = OBJ['cam'].visible_diffuse = False
    OBJ['lamba'].data.materials.append(mat('p_lamba', 14 if mask[1] else 0.4, (1, 0.9, 0.72)))
    OBJ['dip'].data.materials.append(mat('p_dip', 10 if mask[2] else 0.1, (1, 0.8, 0.5)))
    for i, c in ((1, (1.0, 0.86, 0.66)), (2, (1.0, 0.74, 0.46))):
        for o in LIGHTS[i]: o.data.color = c
    if '--kukla' in argv:
        r = opt('--kukla', 8.0)
        bpy.ops.mesh.primitive_cylinder_add(radius=0.75, depth=r * 1.7, location=(0, 0, 1.7), rotation=(DEG(90), 0, 0))
        bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 1, 1.6))
        bpy.context.object.scale = (2 * r, 2.0, 0.2)
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
    scene.collection.objects.link(cam)
    scene.camera = cam
    cam.data.sensor_fit = 'VERTICAL'
    cam.data.angle_y = DEG(opt('--fov', 40.0))
    cam.data.clip_end = 300
    shots = [s.split(':') for s in opt('--cekim', 'bak:13.4,-18.6,5.4:0,0,2.0').split(';')]
    px = opt('--px', 1280)
    scene.render.resolution_x, scene.render.resolution_y = px, int(px / opt('--oran', 1.7))
    scene.cycles.samples = opt('--ornek', 64)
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
    SPP, VSPP = opt('--ornek', 384), opt('--kose', 320)
    for n in GLOW_SET: OBJ[n].hide_render = True
    vl = bpy.context.view_layer

    def sel(*obs):
        bpy.ops.object.select_all(action='DESELECT')
        for o in obs: o.select_set(True)
        vl.objects.active = obs[0]

    g = OBJ['govde']
    for o in (g, OBJ['zemin']):
        o.data.uv_layers.active = o.data.uv_layers['isik']
        o.data.uv_layers['isik'].active_render = True
    sel(g)
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    # aynı düzlemdeki tahtalar tek ada olsun: köşeler kaynaşık değilse açma her tahtayı ayırırdı
    bpy.ops.mesh.remove_doubles(threshold=0.0008)
    bpy.ops.uv.smart_project(angle_limit=DEG(40), island_margin=0.0, area_weight=0.0, correct_aspect=False, scale_to_bounds=False)
    bpy.ops.uv.average_islands_scale()
    # uzak tavan seyrek, kapı ve duvar sık: adalar paketlenmeden kendi payıyla ölçeklenir
    bpy.ops.object.mode_set(mode='OBJECT')
    fm = len(g.data.polygons)
    sk, lt = np.empty(fm, dtype=np.float32), np.empty(fm, dtype=np.int32)
    g.data.attributes['sik'].data.foreach_get('value', sk)
    g.data.polygons.foreach_get('loop_total', lt)
    q = np.empty(len(g.data.loops) * 2, dtype=np.float32)
    g.data.uv_layers['isik'].data.foreach_get('uv', q)
    g.data.uv_layers['isik'].data.foreach_set('uv', (q.reshape(-1, 2) * np.repeat(sk, lt)[:, None]).ravel())
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.select_all(action='SELECT')
    bpy.ops.uv.pack_islands(udim_source='CLOSEST_UDIM', rotate=True, rotate_method='AXIS_ALIGNED', scale=True, margin_method='FRACTION', margin=2.0 / BOY, shape_method='AABB')
    bpy.ops.object.mode_set(mode='OBJECT')
    me = g.data
    me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    me.set_sharp_from_angle(angle=DEG(43))
    start = np.empty(len(me.polygons), dtype=np.int32)
    total = np.empty(len(me.polygons), dtype=np.int32)
    me.polygons.foreach_get('loop_start', start)
    me.polygons.foreach_get('loop_total', total)
    q = np.empty(len(me.loops) * 2, dtype=np.float32)
    me.uv_layers['isik'].data.foreach_get('uv', q)
    q = q.reshape(-1, 2)
    area = 0.0
    for s, t in zip(start, total):
        p = q[s:s + t]
        area += abs(np.dot(p[:, 0], np.roll(p[:, 1], -1)) - np.dot(p[:, 1], np.roll(p[:, 0], -1))) / 2
    log('paketlendi; doluluk %.2f, sınır %s %s' % (area, q.min(0), q.max(0)))
    z = OBJ['zemin']
    z.data.uv_layers['isik'].data.foreach_set('uv', np.array([0, 0, 1, 0, 1, 1, 0, 1], dtype=np.float32))

    def target(ob, name, size):
        im = bpy.data.images.new(name, size, size, alpha=False, float_buffer=True, is_data=True)
        m = M_BASE.copy()
        n = m.node_tree.nodes.new('ShaderNodeTexImage')
        n.image = im
        m.node_tree.nodes.active = n
        ob.data.materials.clear()
        ob.data.materials.append(m)
        return im

    IM = {'govde': target(g, 'govde', BOY), 'zemin': target(z, 'zemin', ZBOY)}
    near = [OBJ[n] for n in V_SET if n.startswith('yakin')]
    VO = [OBJ[n] for n in V_SET]

    def kopya(o):
        """Köşe ışığı köşenin kendisinde değil yüzün biraz içinde ölçülür: çıtanın altında kalan köşe bütün panoyu karartıyordu.
        Yüzler ayrı, köşeleri ortaya çekik ve çıtanın kalınlığı kadar önde (çapraz çıta köşeden köşeye gider: çekmek yetmez);
        asıl parça gölge vermek için yerinde durur."""
        me = o.data
        nl, nf = len(me.loops), len(me.polygons)
        vi, st, tt = np.empty(nl, dtype=np.int32), np.empty(nf, dtype=np.int32), np.empty(nf, dtype=np.int32)
        co, fn, cn = np.empty(len(me.vertices) * 3, dtype=np.float32), np.empty(nf * 3, dtype=np.float32), np.empty(nl * 3, dtype=np.float32)
        me.loops.foreach_get('vertex_index', vi)
        me.polygons.foreach_get('loop_start', st)
        me.polygons.foreach_get('loop_total', tt)
        me.vertices.foreach_get('co', co)
        me.polygons.foreach_get('normal', fn)
        me.corner_normals.foreach_get('vector', cn)
        P = co.reshape(-1, 3)[vi]
        C = np.repeat(np.add.reduceat(P, st, axis=0) / tt[:, None], tt, axis=0)
        d = np.linalg.norm(C - P, axis=1, keepdims=True) + 1e-6
        P = P + (C - P) * np.minimum(0.5, (0.06 + 0.06 * d) / d) + np.repeat(fn.reshape(-1, 3), tt, axis=0) * np.clip(0.08 * d, 0.004, 0.035)
        m2 = bpy.data.meshes.new(o.name + '_k')
        m2.from_pydata(P.tolist(), [], [list(range(a, a + b)) for a, b in zip(st, tt)])
        c2 = m2.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER')
        a = np.empty(nl * 4, dtype=np.float32)
        me.color_attributes['Col'].data.foreach_get('color', a)
        c2.data.foreach_set('color', a)
        m2.color_attributes.new('Pis', 'FLOAT_COLOR', 'CORNER')
        m2.color_attributes.active_color = m2.color_attributes['Pis']
        m2.normals_split_custom_set(cn.reshape(-1, 3).tolist())
        m2.materials.append(M_BASE)
        k = bpy.data.objects.new(o.name + '_k', m2)
        k.location = o.location
        scene.collection.objects.link(k)
        return k

    KO = {o.name: kopya(o) for o in VO}
    tex = {k: np.zeros((CH, v.size[0], v.size[1]), dtype=np.float32) for k, v in IM.items()}
    ver = {o.name: np.zeros((CH, len(o.data.loops)), dtype=np.float32) for o in VO}
    for c in range(CH):
        only([i == c for i in range(CH)])
        for o in near + list(KO.values()): o.hide_render = True        # yürüyen kümeler yerde gölge bırakmasın
        scene.cycles.samples = SPP
        sel(g, z)
        bpy.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT', 'INDIRECT'}, margin=8, use_clear=True, target='IMAGE_TEXTURES')
        for k, im in IM.items():
            a = np.empty(im.size[0] * im.size[1] * 4, dtype=np.float32)
            im.pixels.foreach_get(a)
            tex[k][c] = a.reshape(im.size[1], im.size[0], 4)[:, :, :3].mean(axis=2)
        for o in near + list(KO.values()): o.hide_render = False
        scene.cycles.samples = VSPP
        sel(*KO.values())
        bpy.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT', 'INDIRECT'}, use_clear=True, target='VERTEX_COLORS')
        for o in VO:
            a = np.empty(len(o.data.loops) * 4, dtype=np.float32)
            KO[o.name].data.color_attributes['Pis'].data.foreach_get('color', a)
            ver[o.name][c] = a.reshape(-1, 4)[:, :3].mean(axis=1)
        log('kanal', c, 'ortalama', {k: round(float(tex[k][c].mean()), 4) for k in tex}, 'en çok', {k: round(float(np.percentile(tex[k][c], 99.8)), 2) for k in tex},
            'köşe', round(float(np.percentile(ver['ince'][c], 99)), 2))
    for k in KO.values(): bpy.data.objects.remove(k)
    np.savez_compressed(os.path.join(OUT, 'ham.npz'), **{'t_' + k: v.astype(np.float16) for k, v in tex.items()}, **{'v_' + k: v.astype(np.float16) for k, v in ver.items()})
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'vitrin.blend'), compress=True)
    json.dump({'kume': KUMELER, 'r': R_NOM, 'ucgen': tri, 'lamba': LAMPS}, open(os.path.join(OUT, 'ham.json'), 'w'))
    log('ham yazıldı')
