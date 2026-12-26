# Zümrüt Kaplumbağa: oyundaki simgenin (turtles.ts turtleSvg) üç boyutlusu; haber kapağı ve tanıtım görseli.
# blender -b -P kaplumbaga.py -- <sahne: kapak|reklam> <çıktı.png> <en> <boy> <örnek> <repo>
import bpy, math, sys
from mathutils import Vector, Matrix
A = sys.argv[sys.argv.index('--') + 1:]
SCENE, OUT, RW, RH, SPP, REPO = A[0], A[1], int(A[2]), int(A[3]), int(A[4]), A[5]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
C = sc.collection

def lin(h):
    h = h.lstrip('#'); v = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in v) + (1,)

def nodes(name):
    m = bpy.data.materials.new(name); m.use_nodes = True
    return m, m.node_tree.nodes, m.node_tree.links, m.node_tree.nodes['Principled BSDF']

# ---------------------------------------------------------------- malzemeler
def bronze():
    m, n, l, p = nodes('bronz')
    p.inputs['Metallic'].default_value = 1
    geo = n.new('ShaderNodeNewGeometry'); ao = n.new('ShaderNodeAmbientOcclusion'); ao.inputs['Distance'].default_value = 0.09; ao.samples = 8
    tc = n.new('ShaderNodeTexCoord'); no = n.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = 9; no.inputs['Detail'].default_value = 8; no.inputs['Roughness'].default_value = 0.65
    l.new(tc.outputs['Object'], no.inputs['Vector'])
    r = n.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position = 0.30; r.color_ramp.elements[1].position = 0.72
    r.color_ramp.elements[0].color = lin('#6e4a1f'); r.color_ramp.elements[1].color = lin('#c08a45'); l.new(no.outputs['Fac'], r.inputs['Fac'])
    e = n.new('ShaderNodeValToRGB'); e.color_ramp.elements[0].position = 0.505; e.color_ramp.elements[1].position = 0.56; l.new(geo.outputs['Pointiness'], e.inputs['Fac'])
    mx = n.new('ShaderNodeMix'); mx.data_type = 'RGBA'; l.new(e.outputs['Color'], mx.inputs['Factor']); l.new(r.outputs['Color'], mx.inputs['A']); mx.inputs['B'].default_value = lin('#f4d59a')
    a = n.new('ShaderNodeValToRGB'); a.color_ramp.elements[0].position = 0.25; a.color_ramp.elements[1].position = 0.80; a.color_ramp.elements[0].color = lin('#1c0f05'); a.color_ramp.elements[1].color = (1, 1, 1, 1); l.new(ao.outputs['AO'], a.inputs['Fac'])
    mu = n.new('ShaderNodeMix'); mu.data_type = 'RGBA'; mu.blend_type = 'MULTIPLY'; mu.inputs['Factor'].default_value = 0.9; l.new(mx.outputs['Result'], mu.inputs['A']); l.new(a.outputs['Color'], mu.inputs['B'])
    l.new(mu.outputs['Result'], p.inputs['Base Color'])
    rr = n.new('ShaderNodeMapRange'); rr.inputs['To Min'].default_value = 0.42; rr.inputs['To Max'].default_value = 0.20; l.new(no.outputs['Fac'], rr.inputs['Value']); l.new(rr.outputs['Result'], p.inputs['Roughness'])
    n2 = n.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = 95; n2.inputs['Detail'].default_value = 3; mp = n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1, 0.18, 1); l.new(tc.outputs['Object'], mp.inputs['Vector']); l.new(mp.outputs['Vector'], n2.inputs['Vector'])
    b = n.new('ShaderNodeBump'); b.inputs['Strength'].default_value = 0.10; b.inputs['Distance'].default_value = 0.01; l.new(n2.outputs['Fac'], b.inputs['Height']); l.new(b.outputs['Normal'], p.inputs['Normal'])
    return m

def emerald():
    m, n, l, p = nodes('zumrut')
    p.inputs['Base Color'].default_value = lin('#3fe39c'); p.inputs['Transmission Weight'].default_value = 1; p.inputs['IOR'].default_value = 1.62; p.inputs['Roughness'].default_value = 0.0
    p.inputs['Coat Weight'].default_value = 0.5; p.inputs['Coat Roughness'].default_value = 0.02
    v = n.new('ShaderNodeVolumeAbsorption'); v.inputs['Color'].default_value = lin('#12b872'); v.inputs['Density'].default_value = 1.7
    l.new(v.outputs['Volume'], n['Material Output'].inputs['Volume'])
    return m

def foil():
    m, n, l, p = nodes('yaldiz')
    p.inputs['Metallic'].default_value = 1; p.inputs['Base Color'].default_value = lin('#9dffd2'); p.inputs['Roughness'].default_value = 0.28; p.inputs['Emission Color'].default_value = lin('#1fd98c'); p.inputs['Emission Strength'].default_value = 0.22
    return m

BR, EM, FO = bronze(), emerald(), foil()

# ---------------------------------------------------------------- kaplumbağa (SVG ölçüleri: 100 birim = 1)
def P(x, y, z=0.0): return ((x - 120) / 100, -(y - 126) / 100, z)
def mesh(name, vs, fs, mat, bevel=0.0, seg=2):
    me = bpy.data.meshes.new(name); me.from_pydata(vs, [], fs); me.validate(); ob = bpy.data.objects.new(name, me); me.materials.append(mat)
    import bmesh
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    if bevel:
        b = ob.modifiers.new('b', 'BEVEL'); b.width = bevel; b.segments = seg; b.limit_method = 'ANGLE'; b.angle_limit = math.radians(18); b.harden_normals = False
    return ob

W, H, K = 44, 58, 18; cx, cy = 120, 126
O = [(cx - W + K, cy - H), (cx + W - K, cy - H), (cx + W, cy - H + K), (cx + W, cy + H - K), (cx + W - K, cy + H), (cx - W + K, cy + H), (cx - W, cy + H - K), (cx - W, cy - H + K)]
def sc_(s): return [(cx + (x - cx) * s, cy + (y - cy) * s) for x, y in O]
def inset(d):   # kenarlara eşit pay
    return [(cx + (x - cx) * (1 - d / abs(W)), cy + (y - cy) * (1 - d / abs(H))) for x, y in O]

def loft(rings, cap=(True, True)):
    vs, fs = [], []
    for ring, z in rings: vs += [P(x, y, z) for x, y in ring]
    k = len(rings[0][0])
    for r in range(len(rings) - 1):
        for i in range(k): fs.append((r * k + i, r * k + (i + 1) % k, (r + 1) * k + (i + 1) % k, (r + 1) * k + i))
    if cap[0]: fs.append(tuple(range(k - 1, -1, -1)))
    if cap[1]: fs.append(tuple(range((len(rings) - 1) * k, len(rings) * k)))
    return vs, fs

def fin(sx, r1, tip, aft, r2, zr, name):
    """Yüzgeç: ortasından uca giden sırt; altı düz."""
    X = lambda q: cx + sx * q
    r1, tip, aft, r2 = [(X(a), b) for a, b in (r1, tip, aft, r2)]
    m = ((r1[0] + r2[0]) / 2, (r1[1] + r2[1]) / 2)
    t2 = ((tip[0] * 0.93 + m[0] * 0.07), (tip[1] * 0.93 + m[1] * 0.07))
    vs = [P(*r1, 0.055), P(*tip, 0.035), P(*aft, 0.035), P(*r2, 0.055), P(*m, zr), P(*t2, 0.075), P(*r1, -0.03), P(*tip, 0.0), P(*aft, 0.0), P(*r2, -0.03)]
    fs = [(0, 1, 5, 4), (4, 5, 2, 3), (1, 2, 5), (0, 4, 3, 9, 6), (0, 6, 7, 1), (1, 7, 8, 2), (2, 8, 9, 3), (6, 9, 8, 7)]
    return mesh(name, vs, fs, BR, 0.010, 3), m, t2, zr

def build():
    parts = []
    # kasa (bronz sekizgen çerçeve): dış pah, üst dudak, iç yuva
    d = 1.12
    rings = [(sc_(0.98), -0.075), (sc_(1.10), -0.01), (sc_(d), 0.045), (sc_(d), 0.135), (sc_(1.075), 0.185), (sc_(1.00), 0.185), (sc_(0.965), 0.150), (sc_(0.95), 0.06), (sc_(0.5), -0.045)]
    v, f = loft(rings, (True, True)); parts.append(mesh('kasa', v, f, BR, 0.008, 3))
    # yaldız dip: taşın altında ışığı geri yansıtır
    v, f = loft([(sc_(0.945), 0.150), (sc_(0.80), 0.085), (sc_(0.56), 0.030), (sc_(0.30), -0.005), (sc_(0.08), -0.020)], (False, True)); parts.append(mesh('dip', v, f, FO))
    # taş: basamak kesim (zümrüt kesimi)
    g = [(sc_(0.08), 0.000), (sc_(0.30), 0.012), (sc_(0.56), 0.048), (sc_(0.80), 0.104), (sc_(0.965), 0.168), (sc_(0.965), 0.192), (sc_(0.80), 0.282), (sc_(0.62), 0.342), (sc_(0.44), 0.372)]
    v, f = loft(g); parts.append(mesh('tas', v, f, EM, 0.0035, 2))
    riv = []
    def rivet(x, y, z, r=0.017): riv.append((P(x, y, z), r))
    for sx in (-1, 1):
        ob, m, t, zr = fin(sx, (W - 2, cy - H + 16), (W + 64, cy + 6), (W + 50, cy + 16), (W - 2, cy - 6), 0.125, 'on'); parts.append(ob)
        for i in (1, 2, 3):
            q = i / 4; rivet(m[0] + (t[0] - m[0]) * q, m[1] + (t[1] - m[1]) * q + 5.6, zr + (0.075 - zr) * q - 0.018, 0.0165)
        ob, m, t, zr = fin(sx, (W - 8, cy + H - 20), (W + 22, cy + H + 10), (W + 12, cy + H + 16), (W - 14, cy + H - 4), 0.115, 'arka'); parts.append(ob)
        rivet((m[0] + t[0]) / 2 + sx * 2, (m[1] + t[1]) / 2 + 3, 0.078, 0.0145)
    # kuyruk
    a, b, c_ = (cx - 7, cy + H - 2), (cx, cy + H + 22), (cx + 7, cy + H - 2)
    vs = [P(*a, 0.05), P(*b, 0.035), P(*c_, 0.05), P(cx, cy + H - 2, 0.10), P(*a, -0.02), P(*b, 0.01), P(*c_, -0.02)]
    parts.append(mesh('kuyruk', vs, [(0, 1, 3), (3, 1, 2), (0, 4, 5, 1), (1, 5, 6, 2), (4, 6, 5), (0, 3, 2, 6, 4)], BR, 0.006, 2))
    # baş: ortası sırtlı
    hy = cy - H
    L = [(cx - 13, hy + 6), (cx - 14, hy - 10), (cx - 7, hy - 26), (cx, hy - 32), (cx + 7, hy - 26), (cx + 14, hy - 10), (cx + 13, hy + 6)]
    n = len(L); vs = [P(x, y, 0.065) for x, y in L] + [P(x, y, -0.02) for x, y in L] + [P(cx, hy + 6, 0.165), P(cx, hy - 12, 0.158), P(cx, hy - 27, 0.095)]
    fs = [(0, 1, 15, 14), (1, 2, 16, 15), (2, 3, 16), (3, 4, 16), (4, 5, 15, 16), (5, 6, 14, 15)] + [(i, i + n, i + 1 + n, i + 1) for i in range(n - 1)] + [tuple(range(n, 2 * n)), (0, 14, 6, 13, 7)]
    parts.append(mesh('bas', vs, fs, BR, 0.008, 3))
    for x, y in sc_(1.045): rivet(cx + (x - cx), cy + (y - cy), 0.181, 0.0155)
    for (x, y, z), r in riv:
        bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=10, radius=r, location=(x, y, z)); s = bpy.context.object; s.scale.z = 0.7; s.data.materials.append(BR); bpy.ops.object.shade_smooth()
        for c in list(s.users_collection): c.objects.unlink(s)
        parts.append(s)
    e = bpy.data.objects.new('kaplumbaga', None)
    col = bpy.data.collections.new('kaplumbaga'); 
    for q in parts + [e]: col.objects.link(q)
    for q in parts: q.parent = e
    return col

T = build()
def put(loc, rot, s=1.0):
    o = bpy.data.objects.new('t', None); o.instance_type = 'COLLECTION'; o.instance_collection = T
    o.matrix_world = Matrix.Translation(loc) @ rot.to_4x4() @ Matrix.Scale(s, 4); C.objects.link(o); return o
def flat(x, y, yaw, z=0.03, s=1.0): return put((x, y, z), Matrix.Rotation(math.radians(yaw), 3, 'Z'), s)
def eul(rx, ry, rz): 
    from mathutils import Euler
    return Euler((math.radians(rx), math.radians(ry), math.radians(rz))).to_matrix()

# ---------------------------------------------------------------- zemin: baklavalı sac (oyunun çelik temasındaki desen)
def steel():
    m, n, l, p = nodes('sac'); p.inputs['Metallic'].default_value = 0.85
    tc = n.new('ShaderNodeTexCoord'); no = n.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = 1.3; no.inputs['Detail'].default_value = 9; l.new(tc.outputs['Object'], no.inputs['Vector'])
    r = n.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position = 0.3; r.color_ramp.elements[1].position = 0.75; r.color_ramp.elements[0].color = lin('#1d2522'); r.color_ramp.elements[1].color = lin('#47544e'); l.new(no.outputs['Fac'], r.inputs['Fac']); l.new(r.outputs['Color'], p.inputs['Base Color'])
    rr = n.new('ShaderNodeMapRange'); rr.inputs['From Min'].default_value = 0.35; rr.inputs['From Max'].default_value = 0.65; rr.inputs['To Min'].default_value = 0.46; rr.inputs['To Max'].default_value = 0.24; l.new(no.outputs['Fac'], rr.inputs['Value']); l.new(rr.outputs['Result'], p.inputs['Roughness'])
    return m
SAC = steel()
bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 18, 0)); bpy.context.object.data.materials.append(SAC)
def tread():
    vs, fs = [], []
    a, b, h = 0.125, 0.036, 0.016
    for i in range(-34, 35):
        for j in range(-14, 60):
            x, y = i * 0.24, j * 0.24
            ang = math.radians(45 if (i + j) % 2 else -45); ca, sa = math.cos(ang), math.sin(ang); o = len(vs)
            for u, v, z in ((-a, 0, 0), (0, -b, 0), (a, 0, 0), (0, b, 0), (-a * 0.5, 0, h), (a * 0.5, 0, h)): vs.append((x + u * ca - v * sa, y + u * sa + v * ca, z + 0.0005))
            fs += [(o, o + 1, o + 5, o + 4), (o + 1, o + 2, o + 5), (o + 2, o + 3, o + 4, o + 5), (o + 3, o, o + 4)]
    ob = mesh('baklava', vs, fs, SAC); C.objects.link(ob)
tread()

# ---------------------------------------------------------------- arka plan: hangarda uçak (oyunun modeli), bulanık
def plane(kind, loc, yaw, s):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=f'{REPO}/public/ucak/{kind}.glb')
    new = [o for o in bpy.data.objects if o not in before]
    img = bpy.data.images.load(f'{REPO}/public/ucak/{kind}_albedo.webp')
    m, n, l, p = nodes('ucak'); t = n.new('ShaderNodeTexImage'); t.image = img; l.new(t.outputs['Color'], p.inputs['Base Color']); p.inputs['Roughness'].default_value = 0.42; p.inputs['Metallic'].default_value = 0.1
    root = bpy.data.objects.new('ucak', None); C.objects.link(root)
    for o in new:
        if o.type == 'MESH':
            if 'lod' in o.name.lower(): o.hide_render = True; continue
            o.data.materials.clear(); o.data.materials.append(m)
    for o in [q for q in bpy.data.objects if q not in before and q is not root and q.parent is None]: o.parent = root
    rot = Matrix.Rotation(math.radians(yaw), 4, 'Z') @ Matrix.Rotation(math.radians(0), 4, 'X') @ Matrix.Scale(s, 4)
    root.matrix_world = rot; bpy.context.view_layer.update()
    low = min((o.matrix_world @ v.co).z for o in new if o.name in bpy.data.objects and o.type == 'MESH' and 'takim' in o.name.lower() for v in o.data.vertices)
    root.matrix_world = Matrix.Translation((loc[0], loc[1], loc[2] - low)) @ rot
    print('ucak', [(o.name, o.type) for o in bpy.data.objects if o not in before][:8]); return root

def area(loc, target, sx, sy, e, col):
    L = bpy.data.lights.new('a', 'AREA'); L.shape = 'RECTANGLE'; L.size, L.size_y, L.energy, L.color = sx, sy, e, lin(col)[:3]
    o = bpy.data.objects.new('a', L); o.location = loc; o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); C.objects.link(o); return o
def bulb(loc, r, e, col):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=8, radius=r, location=loc); o = bpy.context.object
    m = bpy.data.materials.new('lamba'); m.use_nodes = True; n = m.node_tree.nodes; em = n.new('ShaderNodeEmission'); em.inputs['Color'].default_value = lin(col); em.inputs['Strength'].default_value = e
    m.node_tree.links.new(em.outputs['Emission'], n['Material Output'].inputs['Surface']); o.data.materials.append(m)

# duvar: koyu yeşil hangar sacı
m_, n_, l_, p_ = nodes('duvar'); p_.inputs['Base Color'].default_value = lin('#275443'); p_.inputs['Roughness'].default_value = 0.6
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 26, 6), rotation=(math.radians(90), 0, 0)); w_ = bpy.context.object; w_.scale = (70, 26, 1); w_.data.materials.append(m_)
for i in range(-9, 10): bulb((i * 2.4 + 0.6, 25, 6.0 + 0.45 * math.cos(i * 1.3)), 0.09, 70, '#ffc978')
for i in range(-6, 7): bulb((i * 2.9, 22, 0.35), 0.05, 40, '#ff9a4a')

def panel(x, z, w, h, e, col):
    bpy.ops.mesh.primitive_plane_add(size=1, location=(x, 25.9, z), rotation=(math.radians(90), 0, 0)); o = bpy.context.object; o.scale = (w, h, 1)
    m = bpy.data.materials.new('pencere'); m.use_nodes = True; n = m.node_tree.nodes; em = n.new('ShaderNodeEmission'); em.inputs['Color'].default_value = lin(col); em.inputs['Strength'].default_value = e
    m.node_tree.links.new(em.outputs['Emission'], n['Material Output'].inputs['Surface']); o.data.materials.append(m)
for i in range(-6, 7):
    for k in (-1, 0, 1): panel(i * 4.4 + k * 1.1, 7.6, 0.96, 1.5, 1.5, '#9fc4d6')
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 25.8, 4.6)); q_ = bpy.context.object; q_.scale = (70, 0.2, 0.35); q_.data.materials.append(m_)
wd = bpy.data.worlds.new('w'); sc.world = wd; wd.use_nodes = True; wd.node_tree.nodes['Background'].inputs[0].default_value = lin('#223a33'); wd.node_tree.nodes['Background'].inputs[1].default_value = 0.35
cam = bpy.data.cameras.new('k'); co = bpy.data.objects.new('k', cam); C.objects.link(co); sc.camera = co

def look(loc, target, lens, focus, f):
    co.location = loc; co.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); cam.lens = lens; cam.dof.use_dof = True; cam.dof.focus_distance = (Vector(focus) - Vector(loc)).length; cam.dof.aperture_fstop = f; cam.dof.aperture_blades = 7

if SCENE == 'kapak':
    flat(-1.75, 0.10, 30); flat(1.95, -0.05, -34); flat(-0.95, -0.95, -16); flat(1.05, -1.00, 20)
    flat(-3.05, 1.35, 66); flat(3.2, 1.3, -58); flat(-2.2, 2.7, 14); flat(2.5, 2.9, -24); flat(-4.4, 2.6, -30); flat(4.6, 2.7, 40)
    put((0, 0.55, 1.10), eul(60, 0, -14), 1.22)
    plane('f84', (6.2, 17.5, 0.0), -42, 1.0)
    look((0.35, -7.5, 2.40), (0, 0.5, 0.90), 56, (0, 0.2, 1.1), 0.55)
else:
    flat(-1.20, -0.35, 26); flat(1.25, -0.55, -20); flat(-1.9, 1.3, 54); flat(1.9, 1.2, -62)
    put((0, 0.50, 1.20), eul(60, 0, -14), 1.28)
    plane('f84', (4.2, 18.0, 0.0), -40, 1.0)
    look((0.3, -7.6, 2.55), (0, 0.45, 1.16), 68, (0, 0.2, 1.1), 0.55)

area((-4.6, -2.6, 4.6), (0, 0.4, 0.9), 1.6, 1.6, 560, '#ffe6c2')     # ana ışık: sıcak, soldan
area((4.8, 1.0, 3.4), (0, 0.4, 0.9), 0.8, 3.0, 480, '#7ff0cf')       # kenar ışığı: yeşilimsi, sağ arkadan
area((-3.6, 3.6, 2.8), (0, 0.4, 0.9), 0.8, 2.6, 380, '#ffc27a')      # arkadan sıcak
area((0.6, 1.2, 7.5), (0, 0.4, 0.9), 6.0, 0.45, 330, '#ffffff')      # üst şerit: çerçevede ve taş kenarında ince parlama
area((3.4, -7.0, 1.2), (0, 0.4, 1.1), 0.5, 1.6, 60, '#d8ffe9')       # alttan dolgu
area((0, 13, 10), (3, 15, 0), 14, 7, 2600, '#ffe0b0')                # hangar içi

sc.render.engine = 'CYCLES'; cy_ = sc.cycles; cy_.samples = SPP; cy_.use_denoising = True; cy_.max_bounces = 16; cy_.transmission_bounces = 14; cy_.glossy_bounces = 8; cy_.caustics_refractive = True; cy_.sample_clamp_indirect = 6
pr = bpy.context.preferences.addons['cycles'].preferences
for t in ('OPTIX', 'CUDA', 'HIP', 'ONEAPI'):
    try:
        pr.compute_device_type = t; pr.get_devices()
        if any(d.type == t for d in pr.devices):
            for d in pr.devices: d.use = d.type == t
            cy_.device = 'GPU'; print('aygıt', t); break
    except Exception as ex: pass
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = 0.25
sc.render.resolution_x, sc.render.resolution_y, sc.render.filepath = RW, RH, OUT; sc.render.image_settings.file_format = 'PNG'
bpy.ops.render.render(write_still=True); print('BİTTİ', OUT)
