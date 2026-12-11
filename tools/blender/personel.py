# Yer personeli (teknisyen) v2: tek parça, pürüzsüz insan gövdesi; iskeletli, üç animasyon (yuru, calis, bekle).
#   blender --background --factory-startup --python tools/blender/personel.py -- <çıktı klasörü> [bölme düzeyi]
# Oyundaki public/personel/personel.glb bölme düzeyi 1 ile (~3.900 üçgen, 310 KB; 2: ~9.500 üçgen, bir üsse 13 figür telefonda ağır).
# Yöntem: iskelet çizgisi (köşe ve kenar) + Skin değiştiricisi dörtgen düzenli gövde kurar, Subdivision pürüzsüzleştirir;
# baş ayrı küre (burun, kulak, çene), kep, yaka, cepler, kemer. Otomatik deri ağırlıkları (eklemlerde yumuşak bükülme).
# Renk bölgeleri köşe rengiyle (tulum, ten, bot, kemer); ortam gölgesi köşe rengine pişer.
# Oyun ekseni: x yan, y yukarı, z ileri (figür +z'ye bakar). Blender (X, Y, Z) = (x, -z, y).
import bpy, bmesh, math, os, sys
from mathutils import Vector, Matrix

ARGS = sys.argv[sys.argv.index('--') + 1:]
OUT = ARGS[0]
LEVEL = int(ARGS[1]) if len(ARGS) > 1 else 1
os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.fps = 24


def lin(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def hexcol(h):
    return tuple(lin(((h >> s) & 255) / 255) for s in (16, 8, 0))


# Renkler: haki-zeytin iş tulumu, koyu kep, kahverengi deri bot ve kemer, ten
OVERALL, OVERALL_D, SKIN, SKIN_D, CAP, BOOT, BELT, HAIR = 0x59583F, 0x4A4934, 0xC9946E, 0xA8745A, 0x3C3B2C, 0x2B2420, 0x4A3826, 0x2E241C


def P(x, y, z):
    return Vector((x, -z, y))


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


# ---------------------------------------------------------------- gövde: iskelet çizgisi + Skin (A duruşu: kollar 18° açık)
# [ad, konum (oyun), yarıçap (x, y: Skin'de yerel), bağlı olduğu]
J = {
    'kalca': ((0, 0.93, 0), (0.15, 0.1), None),
    'bel': ((0, 1.08, -0.005), (0.14, 0.095), 'kalca'),
    'gogus': ((0, 1.28, 0.0), (0.165, 0.105), 'bel'),
    'omuz_orta': ((0, 1.43, -0.01), (0.12, 0.085), 'gogus'),
    'boyun': ((0, 1.52, 0.0), (0.05, 0.05), 'omuz_orta'),
    'boyun_ust': ((0, 1.56, 0.005), (0.046, 0.046), 'boyun'),
}
for s, sd in (('L', 1), ('R', -1)):
    J.update({
        f'omuz_{s}': ((sd * 0.185, 1.42, -0.01), (0.06, 0.055), 'omuz_orta'),
        f'dirsek_{s}': ((sd * 0.25, 1.15, -0.02), (0.045, 0.045), f'omuz_{s}'),
        f'bilek_{s}': ((sd * 0.3, 0.9, 0.0), (0.033, 0.026), f'dirsek_{s}'),
        f'el_{s}': ((sd * 0.315, 0.82, 0.005), (0.038, 0.016), f'bilek_{s}'),
        f'parmak_{s}': ((sd * 0.322, 0.75, 0.01), (0.03, 0.012), f'el_{s}'),
        f'basparmak_{s}': ((sd * 0.3, 0.84, 0.045), (0.012, 0.012), f'el_{s}'),
        f'uyluk_{s}': ((sd * 0.095, 0.88, 0.0), (0.085, 0.085), 'kalca'),
        f'diz_{s}': ((sd * 0.1, 0.5, 0.015), (0.058, 0.06), f'uyluk_{s}'),
        f'bilek_ayak_{s}': ((sd * 0.1, 0.1, 0.0), (0.045, 0.045), f'diz_{s}'),
        f'topuk_{s}': ((sd * 0.1, 0.045, -0.03), (0.048, 0.045), f'bilek_ayak_{s}'),
        f'burun_{s}': ((sd * 0.105, 0.04, 0.17), (0.048, 0.035), f'topuk_{s}'),
    })
names = list(J)
bm = bmesh.new()
vs = {n: bm.verts.new(P(*J[n][0])) for n in names}
for n in names:
    if J[n][2]:
        bm.edges.new((vs[J[n][2]], vs[n]))
me = bpy.data.meshes.new('govde')
bm.to_mesh(me)
bm.free()
body = bpy.data.objects.new('govde', me)
scene.collection.objects.link(body)
sk = body.modifiers.new('skin', 'SKIN')
sk.use_smooth_shade = True
sk.branch_smoothing = 0.6
for i, n in enumerate(names):
    r = J[n][1]
    me.skin_vertices[0].data[i].radius = (r[0], r[1])
me.skin_vertices[0].data[names.index('kalca')].use_root = True
sub = body.modifiers.new('sub', 'SUBSURF')
sub.levels = LEVEL
apply_mods(body)

# ---------------------------------------------------------------- baş: küre + çene, burun, kulaklar, saç; kep
def sphere(r, c, scale=(1, 1, 1), u=20, v=14):
    b = bmesh.new()
    bmesh.ops.create_uvsphere(b, u_segments=u, v_segments=v, radius=r)
    bmesh.ops.transform(b, matrix=Matrix.Translation(P(*c)) @ Matrix.Diagonal((scale[0], scale[2], scale[1], 1)), verts=b.verts)
    return b


def obj_from(b, name):
    m = bpy.data.meshes.new(name)
    b.to_mesh(m)
    b.free()
    o = bpy.data.objects.new(name, m)
    scene.collection.objects.link(o)
    for p in o.data.polygons:
        p.use_smooth = True
    return o


HC = (0, 1.645, 0.01)
hb = sphere(0.1, HC, (0.82, 1.08, 0.95))
for v in hb.verts:
    g = Vector((v.co.x, -v.co.y, v.co.z))  # oyun ekseni (x, z ileri, y yukarı) yerine: x, ileri, yukarı
    fx, fz, fy = v.co.x, -v.co.y - HC[2], v.co.z - HC[1]
    # Çene: alt-ön daralır ve öne çıkar; burun: ön ortada çıkıntı; göz çukuru: burnun iki yanı hafif içeride
    if fy < -0.03:
        v.co.x *= 1 - min(0.25, (-fy - 0.03) * 3.2)
    if fz > 0.06 and abs(fx) < 0.022 and -0.035 < fy < 0.02:
        v.co.y -= 0.022 * (1 - abs(fx) / 0.022) * (1 - abs(fy + 0.008) / 0.028)
    if fz > 0.06 and 0.02 < abs(fx) < 0.05 and 0.008 < fy < 0.03:
        v.co.y += 0.008
head = obj_from(hb, 'bas')
for s in (1, -1):
    eb = sphere(0.024, (s * 0.082, 1.645, 0.0), (0.35, 1.0, 0.7), 10, 8)
    obj_from(eb, f'kulak{s}')
# Kep: yumuşak tepeli iş kepi (başın üst yarısını saran kubbe) ve siper
cb = sphere(0.104, (0, 1.672, 0.0), (0.88, 0.62, 1.0), 20, 10)
bmesh.ops.delete(cb, geom=[v for v in cb.verts if v.co.z < 1.672 - 0.004], context='VERTS')
cap = obj_from(cb, 'kep')
sol = cap.modifiers.new('sol', 'SOLIDIFY')
sol.thickness = 0.008
apply_mods(cap)
vb = bmesh.new()
bmesh.ops.create_circle(vb, cap_ends=True, segments=16, radius=0.07)
for v in vb.verts:
    if v.co.y > 0:
        v.co.y *= 0.15
bmesh.ops.transform(vb, matrix=Matrix.Translation(P(0, 1.676, 0.085)) @ Matrix.Rotation(math.radians(-12), 4, 'X') @ Matrix.Diagonal((1.0, 0.75, 1, 1)), verts=vb.verts)
visor = obj_from(vb, 'siper')
s2 = visor.modifiers.new('sol', 'SOLIDIFY')
s2.thickness = 0.006
apply_mods(visor)

# Yaka (tulum yakası), göğüs cepleri, kemer ve tokası, diz pedleri
def boxo(name, size, c, rot=0.0):
    b = bmesh.new()
    bmesh.ops.create_cube(b, size=1.0)
    bmesh.ops.transform(b, matrix=Matrix.Translation(P(*c)) @ Matrix.Rotation(rot, 4, 'X') @ Matrix.Diagonal((size[0], size[2], size[1], 1)), verts=b.verts)
    o = obj_from(b, name)
    bv = o.modifiers.new('bev', 'BEVEL')
    bv.width = min(size) * 0.3
    bv.segments = 2
    apply_mods(o)
    return o


for s in (1, -1):
    boxo(f'yaka{s}', (0.07, 0.05, 0.012), (s * 0.04, 1.47, 0.085), math.radians(25))
    boxo(f'cep{s}', (0.09, 0.1, 0.012), (s * 0.075, 1.31, 0.1))
kemer = bpy.data.objects.new('kemer', bpy.data.meshes.new('kemer'))
kb = bmesh.new()
bmesh.ops.create_cone(kb, cap_ends=False, segments=24, radius1=0.148, radius2=0.148, depth=0.05)
bmesh.ops.transform(kb, matrix=Matrix.Translation(P(0, 1.03, -0.005)) @ Matrix.Diagonal((1.0, 0.71, 1, 1)), verts=kb.verts)
kb.to_mesh(kemer.data)
kb.free()
scene.collection.objects.link(kemer)
s3 = kemer.modifiers.new('sol', 'SOLIDIFY')
s3.thickness = 0.01
apply_mods(kemer)
for p in kemer.data.polygons:
    p.use_smooth = True
boxo('toka', (0.045, 0.04, 0.012), (0, 1.03, 0.11))
# Anahtar (sağ elde): sap ve ağız
boxo('anahtar', (0.018, 0.012, 0.2), (-0.322, 0.79, 0.09))

# ---------------------------------------------------------------- birleştir, renk bölgeleri
parts = [body, head, cap, visor, kemer] + [o for o in scene.objects if o.type == 'MESH' and o.name.startswith(('kulak', 'yaka', 'cep', 'toka', 'anahtar'))]
COLS = {'bas': SKIN, 'kulak': SKIN_D, 'kep': CAP, 'siper': CAP, 'kemer': BELT, 'toka': 0x8A8476, 'yaka': OVERALL_D, 'cep': OVERALL_D, 'anahtar': 0x7E8286}
for o in parts:
    m = o.data
    ca = m.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER')
    key = next((k for k in COLS if o.name.startswith(k)), None)
    for poly in m.polygons:
        for li in poly.loop_indices:
            vi = m.loops[li].vertex_index
            co = o.matrix_world @ m.vertices[vi].co
            gx, gy, gz = co.x, co.z, -co.y  # oyun ekseni
            if key:
                c = COLS[key]
                if key == 'bas' and gy > 1.66 and gz < 0.06:
                    c = HAIR  # kepin altından görünen ense saçı
            elif gy < 0.13:
                c = BOOT
            elif abs(gx) > 0.27 and gy < 0.93:
                c = SKIN  # el
            elif gy > 1.5:
                c = SKIN  # boyun
            elif 0.42 < gy < 0.56 and gz > 0.0:
                c = OVERALL_D  # diz pedi
            else:
                c = OVERALL
            ca.data[li].color = (*hexcol(c), 1.0)
    m.color_attributes.active_color = ca
ctx_obj(body)
for o in parts:
    o.select_set(True)
bpy.context.view_layer.objects.active = body
bpy.ops.object.join()
fig = bpy.context.view_layer.objects.active
fig.name = 'body-personel'
tris = sum(len(p.vertices) - 2 for p in fig.data.polygons)
print('UCGEN', tris)

# ---------------------------------------------------------------- iskelet ve otomatik ağırlıklar
BONES = {
    'kok': (None, (0, 0, 0), (0, 0.3, 0)),
    'kalca': ('kok', (0, 0.93, 0), (0, 1.08, 0)),
    'bel': ('kalca', (0, 1.08, 0), (0, 1.28, 0)),
    'gogus': ('bel', (0, 1.28, 0), (0, 1.48, 0)),
    'boyun': ('gogus', (0, 1.48, 0), (0, 1.56, 0)),
    'bas': ('boyun', (0, 1.56, 0), (0, 1.76, 0)),
}
for s, sd in (('L', 1), ('R', -1)):
    BONES.update({
        f'omuz_{s}': ('gogus', (sd * 0.04, 1.44, 0), (sd * 0.18, 1.42, -0.01)),
        f'kol_{s}': (f'omuz_{s}', (sd * 0.185, 1.42, -0.01), (sd * 0.25, 1.15, -0.02)),
        f'onkol_{s}': (f'kol_{s}', (sd * 0.25, 1.15, -0.02), (sd * 0.3, 0.9, 0.0)),
        f'el_{s}': (f'onkol_{s}', (sd * 0.3, 0.9, 0.0), (sd * 0.322, 0.75, 0.01)),
        f'uyluk_{s}': ('kalca', (sd * 0.095, 0.9, 0), (sd * 0.1, 0.5, 0.015)),
        f'baldir_{s}': (f'uyluk_{s}', (sd * 0.1, 0.5, 0.015), (sd * 0.1, 0.1, 0)),
        f'ayak_{s}': (f'baldir_{s}', (sd * 0.1, 0.1, 0), (sd * 0.105, 0.04, 0.17)),
    })
arm_data = bpy.data.armatures.new('iskelet')
arm = bpy.data.objects.new('personel', arm_data)
scene.collection.objects.link(arm)
ctx_obj(arm)
bpy.ops.object.mode_set(mode='EDIT')
for name, (parent, head_p, tail_p) in BONES.items():
    eb = arm_data.edit_bones.new(name)
    eb.head = P(*head_p)
    eb.tail = P(*tail_p)
    eb.roll = 0
    if parent:
        eb.parent = arm_data.edit_bones[parent]
bpy.ops.object.mode_set(mode='OBJECT')
arm_data.bones['kok'].use_deform = False
bpy.ops.object.select_all(action='DESELECT')
fig.select_set(True)
arm.select_set(True)
bpy.context.view_layer.objects.active = arm
bpy.ops.object.parent_set(type='ARMATURE_AUTO')
print('AGIRLIK_GRUP', len(fig.vertex_groups))

# ---------------------------------------------------------------- ortam gölgesi (AO) köşe rengine
scene.render.engine = 'CYCLES'
scene.cycles.device = 'CPU'
scene.cycles.samples = 64
scene.world = scene.world or bpy.data.worlds.new('W')
scene.world.light_settings.distance = 0.25
gb = bmesh.new()
bmesh.ops.create_grid(gb, x_segments=1, y_segments=1, size=3)
ground = bpy.data.objects.new('zemin', bpy.data.meshes.new('zemin'))
gb.to_mesh(ground.data)
gb.free()
scene.collection.objects.link(ground)
fig.data.materials.append(bpy.data.materials.new('m'))
fig.data.color_attributes.new('ao', 'FLOAT_COLOR', 'CORNER')
fig.data.color_attributes.active_color = fig.data.color_attributes['ao']
ctx_obj(fig)
bpy.ops.object.bake(type='AO', target='VERTEX_COLORS')
ao = fig.data.color_attributes['ao']
col = fig.data.color_attributes['Col']
for i, d in enumerate(ao.data):
    k = 0.5 + 0.5 * d.color[0]
    c = col.data[i].color
    col.data[i].color = (c[0] * k, c[1] * k, c[2] * k, 1.0)
fig.data.color_attributes.remove(ao)
fig.data.color_attributes.active_color = fig.data.color_attributes['Col']
fig.data.materials.clear()
bpy.data.objects.remove(ground)

# ---------------------------------------------------------------- animasyonlar
for pb in arm.pose.bones:
    pb.rotation_mode = 'XYZ'
bpy.context.view_layer.update()
pb = arm.pose.bones['uyluk_L']
pb.rotation_euler = (math.radians(30), 0, 0)
bpy.context.view_layer.update()
FWD = 1 if (arm.matrix_world @ pb.tail).y < 0 else -1
pb.rotation_euler = (0, 0, 0)


def key(name, frames):
    act = bpy.data.actions.new(name)
    act.use_fake_user = True
    arm.animation_data_create()
    arm.animation_data.action = act
    for f in sorted(frames):
        for pbn in arm.pose.bones:
            pbn.rotation_euler = (0, 0, 0)
            pbn.location = (0, 0, 0)
        for bone, val in frames[f].items():
            pbn = arm.pose.bones[bone]
            if val[0] == 'loc':
                pbn.location = Vector(val[1])
            else:
                pbn.rotation_euler = tuple(math.radians(a) for a in val)
        for pbn in arm.pose.bones:
            pbn.keyframe_insert('rotation_euler', frame=f)
            pbn.keyframe_insert('location', frame=f)
    return act


def R(x=0.0, y=0.0, z=0.0):
    return (FWD * x, y, z)


def walk():
    # 1 sn'de iki adım: kalça öne-arkaya ±24°, diz salınımda 40°'ye bükülür, ayak bileği topukla basar parmakla iter;
    # kollar ters ±16° (dirsek hafif bükük), kalça yana 4° döner ve inip kalkar, gövde ters döner
    fr = {}
    for f in range(1, 26, 3):
        ph = (f - 1) / 24 * 2 * math.pi
        a = math.sin(ph)
        knL = 6 + 34 * max(0.0, math.sin(ph + 2.2)) ** 1.5
        knR = 6 + 34 * max(0.0, math.sin(ph + 2.2 + math.pi)) ** 1.5
        fr[f] = {
            'uyluk_L': R(24 * a), 'uyluk_R': R(-24 * a),
            'baldir_L': R(-knL), 'baldir_R': R(-knR),
            'ayak_L': R(8 * math.sin(ph + 1.2)), 'ayak_R': R(8 * math.sin(ph + 1.2 + math.pi)),
            'kol_L': R(-16 * a, 0, 6), 'kol_R': R(16 * a, 0, -6),
            'onkol_L': R(14 + 6 * max(0, -a)), 'onkol_R': R(14 + 6 * max(0, a)),
            'kalca': ('loc', (0, -0.018 * abs(math.cos(ph)), 0)),
            'bel': (FWD * 3, 4 * a, 0), 'gogus': (0, -6 * a, 0), 'bas': (0, 2 * a, 0),
        }
    return key('yuru', fr)


def work():
    # Eğilmiş, sağ elle anahtar çevirir (2 sn): bel ve göğüs öne, sağ kol öne kalkık, ön kol ileri-geri; sol el dizde
    fr = {}
    for f in range(1, 50, 4):
        ph = (f - 1) / 48 * 2 * math.pi
        a = math.sin(ph)
        fr[f] = {
            'bel': R(12), 'gogus': R(14, 0, 3 * a), 'bas': R(-18, 6 * a, 0),
            'kol_R': R(70, 0, -10), 'onkol_R': R(30 + 22 * a, 0, 0), 'el_R': R(0, 0, 25 * a),
            'kol_L': R(25, 0, 12), 'onkol_L': R(45), 'el_L': R(10),
            'uyluk_L': R(22), 'baldir_L': R(-26), 'ayak_L': R(4),
            'uyluk_R': R(-6), 'baldir_R': R(-8), 'ayak_R': R(-2),
            'kalca': ('loc', (0, -0.03, 0)),
        }
    return key('calis', fr)


def idle():
    # Bekleme (4 sn): ağırlık bir ayakta, hafif nefes, baş sağa sola bakar, eller arkada değil yanda
    fr = {}
    for f in range(1, 98, 8):
        ph = (f - 1) / 96 * 2 * math.pi
        a = math.sin(ph)
        fr[f] = {
            'kalca': (0, 0, 3), 'bel': (0, 0, -2), 'gogus': R(1.5 + 1.5 * a), 'bas': (0, 0, 24 * a),
            'kol_L': R(0, 0, -4), 'kol_R': R(0, 0, 4), 'onkol_L': R(12), 'onkol_R': R(12),
            'uyluk_L': R(2, 0, 2), 'uyluk_R': R(-3, 0, -3), 'baldir_R': R(-8),
        }
    return key('bekle', fr)


acts = [walk(), work(), idle()]
arm.animation_data.action = None
for act in acts:
    tr = arm.animation_data.nla_tracks.new()
    tr.name = act.name
    tr.strips.new(act.name, 1, act)

glb = os.path.join(OUT, 'personel.glb')
bpy.ops.export_scene.gltf(filepath=glb, export_format='GLB', export_yup=True, export_skins=True, export_animations=True,
                          export_animation_mode='NLA_TRACKS', export_vertex_color='ACTIVE', export_materials='NONE',
                          export_texcoords=False, export_normals=True, export_force_sampling=True, export_frame_step=2)
print('GLB', glb, os.path.getsize(glb))

# ---------------------------------------------------------------- önizleme
scene.render.engine = 'BLENDER_WORKBENCH'
scene.display.shading.light = 'STUDIO'
scene.display.shading.color_type = 'VERTEX'
scene.display.shading.show_cavity = False
scene.render.resolution_x, scene.render.resolution_y = 1400, 900
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
scene.collection.objects.link(cam)
scene.camera = cam
cam.data.lens = 70
for nm, (act, f, pos) in {'bekle': (acts[2], 9, (2.4, -3.2, 1.5)), 'yuru': (acts[0], 7, (3.2, -1.2, 1.3)), 'calis': (acts[1], 13, (2.6, -2.6, 1.6)), 'yuz': (acts[2], 1, (0.35, -0.9, 1.65))}.items():
    for tr in arm.animation_data.nla_tracks:
        tr.mute = tr.name != act.name
    scene.frame_set(f)
    cam.location = pos
    tgt = Vector((0, 0, 1.62)) if nm == 'yuz' else Vector((0, 0, 0.92))
    cam.rotation_euler = (tgt - cam.location).to_track_quat('-Z', 'Y').to_euler()
    scene.render.filepath = os.path.join(OUT, f'personel2_{nm}.png')
    bpy.ops.render.render(write_still=True)
print('BITTI')
