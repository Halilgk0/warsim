# Görünüm almak için gereken öğenin tasarım adayları (günlük mağaza, 2026-12-17): Blender'da kurulur, Cycles ile çizilir.
#   blender --background --factory-startup --python oge.py -- <çıktı klasörü> <aday ...> [--px 900] [--ornek 160] [--poz ikon|duz]
# Anahtar Y ekseni boyunca durur (baş +Y, diş −Y), kalınlık Z. Ölçüler keyfi (baş çapı ~3,5).
import bpy, bmesh, math, os, sys, random
from mathutils import Vector, Matrix, Euler

argv = sys.argv[sys.argv.index('--') + 1:]
OUT = argv[0]
PX = 900
SPP = 160
POZ = 'ikon'
names = []
i = 1
while i < len(argv):
    if argv[i] == '--px': PX = int(argv[i + 1]); i += 2
    elif argv[i] == '--ornek': SPP = int(argv[i + 1]); i += 2
    elif argv[i] == '--poz': POZ = argv[i + 1]; i += 2
    else: names.append(argv[i]); i += 1
HERE = os.path.dirname(os.path.abspath(__file__))
os.makedirs(OUT, exist_ok=True)
TAU = math.tau


# ------------------------------------------------------------------ malzeme

def nodes(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    b = nt.nodes.new('ShaderNodeBsdfPrincipled')
    nt.links.new(b.outputs['BSDF'], out.inputs['Surface'])
    return m, nt, b


def metal(name, base, dark, edge, rough=0.34, scale=1.0, edge_r=0.05, dirt=0.9, scratch=0.5):
    """Eskitilmiş metal: girintide kir (AO), kenarda parlak aşınma (pah düğümü), ince pürüz."""
    m, nt, b = nodes(name)
    N, L = nt.nodes.new, nt.links.new
    ao = N('ShaderNodeAmbientOcclusion'); ao.inputs['Distance'].default_value = 0.38; ao.samples = 12
    ramp = N('ShaderNodeValToRGB'); ramp.color_ramp.elements[0].position = 0.28; ramp.color_ramp.elements[1].position = 0.86
    L(ao.outputs['AO'], ramp.inputs['Fac'])
    noise = N('ShaderNodeTexNoise'); noise.inputs['Scale'].default_value = 2.6 * scale; noise.inputs['Detail'].default_value = 6
    tc = N('ShaderNodeTexCoord'); L(tc.outputs['Object'], noise.inputs['Vector'])
    # kir ve leke
    mixd = N('ShaderNodeMix'); mixd.data_type = 'RGBA'
    mixd.inputs['A'].default_value = (*dark, 1); mixd.inputs['B'].default_value = (*base, 1)
    mul = N('ShaderNodeMath'); mul.operation = 'MULTIPLY_ADD'
    sub = N('ShaderNodeMath'); sub.operation = 'SUBTRACT'; L(noise.outputs['Fac'], sub.inputs[0]); sub.inputs[1].default_value = 0.5
    L(sub.outputs[0], mul.inputs[0]); mul.inputs[1].default_value = 0.16
    inv = N('ShaderNodeMath'); inv.operation = 'MULTIPLY_ADD'
    L(ramp.outputs['Color'], inv.inputs[0]); inv.inputs[1].default_value = dirt; inv.inputs[2].default_value = 1 - dirt
    L(inv.outputs[0], mul.inputs[2])
    L(mul.outputs[0], mixd.inputs['Factor'])
    # kenar aşınması
    bev = N('ShaderNodeBevel'); bev.inputs['Radius'].default_value = edge_r; bev.samples = 8
    geo = N('ShaderNodeNewGeometry')
    dot = N('ShaderNodeVectorMath'); dot.operation = 'DOT_PRODUCT'
    L(bev.outputs['Normal'], dot.inputs[0]); L(geo.outputs['Normal'], dot.inputs[1])
    er = N('ShaderNodeValToRGB'); er.color_ramp.elements[0].position = 0.86; er.color_ramp.elements[0].color = (1, 1, 1, 1)
    er.color_ramp.elements[1].position = 0.985; er.color_ramp.elements[1].color = (0, 0, 0, 1)
    L(dot.outputs['Value'], er.inputs['Fac'])
    em = N('ShaderNodeMath'); em.operation = 'MULTIPLY'; L(er.outputs['Color'], em.inputs[0]); L(ramp.outputs['Color'], em.inputs[1])
    mixe = N('ShaderNodeMix'); mixe.data_type = 'RGBA'
    L(em.outputs[0], mixe.inputs['Factor']); L(mixd.outputs['Result'], mixe.inputs['A']); mixe.inputs['B'].default_value = (*edge, 1)
    L(mixe.outputs['Result'], b.inputs['Base Color'])
    b.inputs['Metallic'].default_value = 1
    # pürüz: lekeli, kenarda parlak, ince çizik
    n2 = N('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = 9 * scale; n2.inputs['Detail'].default_value = 8; n2.inputs['Roughness'].default_value = 0.7
    L(tc.outputs['Object'], n2.inputs['Vector'])
    r1 = N('ShaderNodeMapRange'); L(n2.outputs['Fac'], r1.inputs['Value'])
    r1.inputs['From Min'].default_value = 0.3; r1.inputs['From Max'].default_value = 0.7
    r1.inputs['To Min'].default_value = rough - 0.05; r1.inputs['To Max'].default_value = rough + 0.08
    r2 = N('ShaderNodeMix'); r2.data_type = 'FLOAT'; L(em.outputs[0], r2.inputs['Factor']); L(r1.outputs['Result'], r2.inputs['A']); r2.inputs['B'].default_value = max(0.14, rough - 0.14)
    L(r2.outputs['Result'], b.inputs['Roughness'])
    bump = N('ShaderNodeBump'); bump.inputs['Strength'].default_value = 0.12 * scratch; bump.inputs['Distance'].default_value = 0.02
    n3 = N('ShaderNodeTexNoise'); n3.inputs['Scale'].default_value = 34 * scale; n3.inputs['Detail'].default_value = 4
    mp = N('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1, 0.16, 1); L(tc.outputs['Object'], mp.inputs['Vector']); L(mp.outputs['Vector'], n3.inputs['Vector'])
    L(n3.outputs['Fac'], bump.inputs['Height']); L(bev.outputs['Normal'], bump.inputs['Normal'])
    L(bump.outputs['Normal'], b.inputs['Normal'])
    return m


def enamel(name, color, rough=0.16, wear=(0.5, 0.36, 0.2)):
    """Parlak emaye: üstünde cila, kenarında altındaki metal."""
    m, nt, b = nodes(name)
    N, L = nt.nodes.new, nt.links.new
    ao = N('ShaderNodeAmbientOcclusion'); ao.inputs['Distance'].default_value = 0.2; ao.samples = 8
    mix = N('ShaderNodeMix'); mix.data_type = 'RGBA'
    mix.inputs['A'].default_value = (color[0] * 0.25, color[1] * 0.25, color[2] * 0.25, 1); mix.inputs['B'].default_value = (*color, 1)
    L(ao.outputs['AO'], mix.inputs['Factor'])
    L(mix.outputs['Result'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = rough + 0.12
    b.inputs['Coat Weight'].default_value = 1; b.inputs['Coat Roughness'].default_value = 0.06
    return m


def gem(name, color, glow):
    """Kesme taş: renkli, içinden ışıyan (küçük boyda da kırmızı kalsın)."""
    m, nt, b = nodes(name)
    b.inputs['Base Color'].default_value = (*color, 1)
    b.inputs['Roughness'].default_value = 0.03
    b.inputs['IOR'].default_value = 1.76
    b.inputs['Transmission Weight'].default_value = 0.55
    b.inputs['Coat Weight'].default_value = 1; b.inputs['Coat Roughness'].default_value = 0.02
    b.inputs['Emission Color'].default_value = (*color, 1); b.inputs['Emission Strength'].default_value = glow
    return m


def cloth(name, image):
    """Dokuma şerit: resim (yazı ve dikiş), kumaş pürüzü ve tüyü."""
    m, nt, b = nodes(name)
    N, L = nt.nodes.new, nt.links.new
    tex = N('ShaderNodeTexImage'); tex.image = bpy.data.images.load(image); tex.interpolation = 'Cubic'
    uv = N('ShaderNodeTexCoord'); L(uv.outputs['UV'], tex.inputs['Vector'])
    ao = N('ShaderNodeAmbientOcclusion'); ao.inputs['Distance'].default_value = 0.6; ao.samples = 8
    mul = N('ShaderNodeMix'); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'; mul.inputs['Factor'].default_value = 0.65
    L(tex.outputs['Color'], mul.inputs['A']); L(ao.outputs['Color'], mul.inputs['B'])
    L(mul.outputs['Result'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 0.72
    b.inputs['Sheen Weight'].default_value = 0.35; b.inputs['Sheen Roughness'].default_value = 0.4
    w1 = N('ShaderNodeTexWave'); w1.inputs['Scale'].default_value = 46; w1.bands_direction = 'X'
    w2 = N('ShaderNodeTexWave'); w2.inputs['Scale'].default_value = 11; w2.bands_direction = 'Y'
    mp = N('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1.0, 1.0, 1.0); L(uv.outputs['UV'], mp.inputs['Vector'])
    L(mp.outputs['Vector'], w1.inputs['Vector']); L(mp.outputs['Vector'], w2.inputs['Vector'])
    mx = N('ShaderNodeMath'); mx.operation = 'MULTIPLY'; L(w1.outputs['Fac'], mx.inputs[0]); L(w2.outputs['Fac'], mx.inputs[1])
    bump = N('ShaderNodeBump'); bump.inputs['Strength'].default_value = 0.35; bump.inputs['Distance'].default_value = 0.02
    L(mx.outputs[0], bump.inputs['Height']); L(bump.outputs['Normal'], b.inputs['Normal'])
    return m


def painted(name, color, dark, rough=0.4, wear=0.5, metal_c=(0.62, 0.63, 0.65)):
    """Boyalı sac: kenarda boya atmış, altından metal görünüyor."""
    m, nt, b = nodes(name)
    N, L = nt.nodes.new, nt.links.new
    bev = N('ShaderNodeBevel'); bev.inputs['Radius'].default_value = 0.06; bev.samples = 8
    geo = N('ShaderNodeNewGeometry')
    dot = N('ShaderNodeVectorMath'); dot.operation = 'DOT_PRODUCT'
    L(bev.outputs['Normal'], dot.inputs[0]); L(geo.outputs['Normal'], dot.inputs[1])
    noise = N('ShaderNodeTexNoise'); noise.inputs['Scale'].default_value = 5; noise.inputs['Detail'].default_value = 8
    tc = N('ShaderNodeTexCoord'); L(tc.outputs['Object'], noise.inputs['Vector'])
    add = N('ShaderNodeMath'); add.operation = 'MULTIPLY_ADD'; L(noise.outputs['Fac'], add.inputs[0]); add.inputs[1].default_value = 0.16; L(dot.outputs['Value'], add.inputs[2])
    er = N('ShaderNodeValToRGB'); er.color_ramp.elements[0].position = 0.93; er.color_ramp.elements[0].color = (1, 1, 1, 1)
    er.color_ramp.elements[1].position = 1.0; er.color_ramp.elements[1].color = (0, 0, 0, 1)
    L(add.outputs[0], er.inputs['Fac'])
    ao = N('ShaderNodeAmbientOcclusion'); ao.inputs['Distance'].default_value = 0.5; ao.samples = 8
    m1 = N('ShaderNodeMix'); m1.data_type = 'RGBA'; m1.inputs['A'].default_value = (*dark, 1); m1.inputs['B'].default_value = (*color, 1); L(ao.outputs['AO'], m1.inputs['Factor'])
    wm = N('ShaderNodeMath'); wm.operation = 'MULTIPLY'; L(er.outputs['Color'], wm.inputs[0]); wm.inputs[1].default_value = wear
    m2 = N('ShaderNodeMix'); m2.data_type = 'RGBA'; L(wm.outputs[0], m2.inputs['Factor']); L(m1.outputs['Result'], m2.inputs['A']); m2.inputs['B'].default_value = (*metal_c, 1)
    L(m2.outputs['Result'], b.inputs['Base Color']); L(wm.outputs[0], b.inputs['Metallic'])
    b.inputs['Roughness'].default_value = rough
    L(bev.outputs['Normal'], b.inputs['Normal'])
    return m


# ------------------------------------------------------------------ geometri

ROOT = None


def finish(o, mat, angle=38):
    if mat: o.data.materials.append(mat)
    if o.type == 'MESH':
        o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons))
        o.data.set_sharp_from_angle(angle=math.radians(angle))
    o.parent = ROOT
    return o


def mesh(name, verts, faces, mat, angle=38, uvs=None):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], faces)
    if uvs:
        lay = me.uv_layers.new(name='uv')
        for p in me.polygons:
            for li in p.loop_indices:
                lay.data[li].uv = uvs[me.loops[li].vertex_index]
    me.validate()
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    return finish(o, mat, angle)


def lathe(name, prof, mat, seg=96, axis='Z', closed=True, angle=38, at=(0, 0, 0)):
    """Profili (r, h) eksen çevresinde döndürür. closed: profil kapalı halka (simit gibi), değilse uçlar eksene kapanır."""
    verts, faces = [], []
    n = len(prof)
    for s in range(seg):
        a = TAU * s / seg
        for r, h in prof:
            x, y = r * math.cos(a), r * math.sin(a)
            v = (x, y, h) if axis == 'Z' else (x, h, -y)
            verts.append((v[0] + at[0], v[1] + at[1], v[2] + at[2]))
    for s in range(seg):
        t = (s + 1) % seg
        for k in range(n if closed else n - 1):
            q = (k + 1) % n
            faces.append((s * n + k, t * n + k, t * n + q, s * n + q))
    if not closed:
        faces.append(tuple(s * n for s in range(seg)))
        faces.append(tuple(s * n + n - 1 for s in reversed(range(seg))))
    return mesh(name, verts, faces, mat, angle)


def plate(name, loops, mat, depth=0.16, bevel=0.035, res=3, at=(0, 0, 0)):
    """Delikli düz parça: dış hat ve delikler (2B çokgenler), pahlı. Z'de ±depth."""
    cu = bpy.data.curves.new(name, 'CURVE')
    cu.dimensions = '2D'; cu.fill_mode = 'BOTH'
    cu.extrude = depth - bevel; cu.bevel_depth = bevel; cu.bevel_resolution = res; cu.offset = -bevel
    for pts in loops:
        sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1); sp.use_cyclic_u = True
        for k, p in enumerate(pts): sp.points[k].co = (p[0], p[1], 0, 1)
    o = bpy.data.objects.new(name, cu); bpy.context.scene.collection.objects.link(o)
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
    bpy.data.objects.remove(o)
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    o.location = at
    me.materials.clear()
    return finish(o, mat, 30)


def dome(name, r, h, mat, at, rot=None, seg=28):
    prof = [(r * math.cos(t * math.pi / 2 / 7), h * math.sin(t * math.pi / 2 / 7)) for t in range(8)]
    prof[-1] = (0.0001, h)
    prof = [(r, -0.04)] + prof
    o = lathe(name, prof, mat, seg, 'Z', closed=False)
    o.location = at
    if rot: o.rotation_euler = rot
    return o


def arc(cx, cy, r, a0, a1, n):
    return [(cx + r * math.cos(a0 + (a1 - a0) * k / n), cy + r * math.sin(a0 + (a1 - a0) * k / n)) for k in range(n + 1)]


def round_poly(pts, r, n=5):
    """Köşeleri yuvarlatılmış çokgen. r: tek sayı ya da köşe başına."""
    out = []
    N = len(pts)
    for k in range(N):
        p0, p1, p2 = Vector(pts[k - 1]), Vector(pts[k]), Vector(pts[(k + 1) % N])
        rr = r[k] if isinstance(r, (list, tuple)) else r
        a, b = (p0 - p1), (p2 - p1)
        la, lb = a.length, b.length
        rr = min(rr, la * 0.48, lb * 0.48)
        if rr < 1e-4: out.append(tuple(p1)); continue
        q0, q2 = p1 + a.normalized() * rr, p1 + b.normalized() * rr
        for t in range(n + 1):
            u = t / n
            q = q0 * (1 - u) ** 2 + p1 * 2 * u * (1 - u) + q2 * u * u
            out.append((q.x, q.y))
    return out


def blade(name, r0, r1, chord, thick, tw0, tw1, mat, ang, tip=None, n=22, at=(0, 0, 0)):
    """Pervane palası: kesitleri merceksi, dibinden ucuna burulan. tip: uçta boya (malzeme, başladığı oran)."""
    m = 20
    verts, faces, rs = [], [], []
    for k in range(n + 1):
        u = k / n
        r = r0 + (r1 - r0) * u
        # dipte dar yuvarlak, ortada geniş, uçta yuvarlanır
        w = chord * (0.34 + 0.66 * min(1, (u / 0.42)) ** 0.9) * (1 if u < 0.72 else math.sqrt(max(0.0, 1 - ((u - 0.72) / 0.285) ** 2)))
        t = thick * (1.5 - 1.05 * min(1, u / 0.5)) * (1 if u < 0.8 else 1 - 0.55 * (u - 0.8) / 0.2)
        tw = tw0 + (tw1 - tw0) * u
        for j in range(m):
            a = TAU * j / m
            x, z = math.cos(a) * w / 2, math.sin(a) * abs(math.sin(a)) ** 0.35 * t / 2
            x2, z2 = x * math.cos(tw) - z * math.sin(tw), x * math.sin(tw) + z * math.cos(tw)
            verts.append(Vector((x2, r, z2)))
        rs.append(u)
    for k in range(n):
        for j in range(m):
            q = (j + 1) % m
            faces.append((k * m + j, k * m + q, (k + 1) * m + q, (k + 1) * m + j))
    faces.append(tuple(range(m))); faces.append(tuple(n * m + j for j in reversed(range(m))))
    R = Matrix.Rotation(ang, 3, 'Z')
    o = mesh(name, [R @ v + Vector(at) for v in verts], faces, mat, 50)
    if tip:
        o.data.materials.append(tip[0])
        for p in o.data.polygons:
            c = R.inverted() @ (Vector(p.center) - Vector(at))
            if (c.y - r0) / (r1 - r0) > tip[1]: p.material_index = 1
    return o


def torus(name, R, r, mat, at=(0, 0, 0), rot=(0, 0, 0), seg=72, m=16):
    o = lathe(name, [(R + r * math.cos(TAU * k / m), r * math.sin(TAU * k / m)) for k in range(m)], mat, seg)
    o.location = at; o.rotation_euler = rot
    return o


def ribbon(name, path, width, mat, twist=lambda s: 0.0, thick=0.035, n=120, cut=0.35, u0=0.0, u1=1.0):
    """Şerit: path(s) orta çizgi, normal +Z'ye yakın; twist çizgi çevresinde dönüş. Ucu kırlangıç kuyruğu kesik."""
    W = 12
    top, uv = [], []
    P = [Vector(path(k / n)) for k in range(n + 1)]
    for k in range(n + 1):
        t = (P[min(n, k + 1)] - P[max(0, k - 1)]).normalized()
        side = t.cross(Vector((0, 0, 1)))
        side = side.normalized() if side.length > 1e-4 else Vector((1, 0, 0))
        nrm = side.cross(t).normalized()
        a = twist(k / n)
        s2 = side * math.cos(a) + nrm * math.sin(a)
        for j in range(W + 1):
            w = (j / W - 0.5)
            p = P[k] + s2 * w * width
            if k > n - 14:  # kuyruk: orta geride kalır
                f = (k - (n - 14)) / 14
                p = p - t * cut * f * (1 - abs(w) * 2)
            top.append(p); uv.append((u0 + (u1 - u0) * k / n, 1 - j / W))
    faces = []
    for k in range(n):
        for j in range(W):
            a = k * (W + 1) + j
            faces.append((a, a + 1, a + W + 2, a + W + 1))
    o = mesh(name, top, faces, mat, 60, uv)
    so = o.modifiers.new('kalin', 'SOLIDIFY'); so.thickness = thick; so.offset = 0
    return o


# ------------------------------------------------------------------ malzemeler (tek sefer)

def materials():
    return {
        'bronz': metal('bronz', (0.64, 0.36, 0.125), (0.06, 0.028, 0.01), (1.0, 0.8, 0.48), 0.33),
        'bronzkoyu': metal('bronzkoyu', (0.30, 0.16, 0.06), (0.035, 0.016, 0.006), (0.86, 0.62, 0.34), 0.42),
        'celik': metal('celik', (0.60, 0.62, 0.65), (0.06, 0.063, 0.07), (0.98, 0.98, 1.0), 0.27),
        'celikkoyu': metal('celikkoyu', (0.16, 0.17, 0.185), (0.02, 0.021, 0.024), (0.72, 0.74, 0.78), 0.4),
        'pirinc': metal('pirinc', (0.86, 0.58, 0.19), (0.12, 0.062, 0.014), (1.0, 0.9, 0.6), 0.27),
        'kirmizi': enamel('kirmizi', (0.58, 0.012, 0.012)),
        'krem': enamel('krem', (0.80, 0.72, 0.52)),
        'sari': enamel('sari', (0.86, 0.50, 0.02)),
        'yakut': gem('yakut', (0.80, 0.006, 0.03), 0.16),
    }


# ------------------------------------------------------------------ ortak: anahtar gövdesi ve dişi

def shaft(M, y0, y1, r, mat, mat2, collars):
    """Gövde: y0 (baş tarafı) → y1 (uç). collars: (y, yarıçap, yarı en) bilezikler."""
    prof = [(r * 0.55, y1 - 0.30), (r * 0.86, y1 - 0.24), (r, y1 - 0.1), (r, y0)]
    lathe('govde', [(0.001, y1 - 0.32)] + prof, mat, 48, 'Y', closed=False)
    for k, (y, cr, hw) in enumerate(collars):
        c = min(0.06, hw * 0.5)
        lathe(f'bilezik{k}', [(r * 0.9, y - hw), (cr - c, y - hw), (cr, y - hw + c), (cr, y + hw - c), (cr - c, y + hw), (r * 0.9, y + hw)], mat2, 64, 'Y')


def streamer_path(x0, y0, z0, L, sway, dz):
    def f(s):
        return (x0 + sway * math.sin(s * 2.5) * s * 1.2 + sway * 0.35 * math.sin(s * 6.2), y0 - L * s, z0 + dz * math.sin(s * 5.0 + 0.4) * (0.3 + s))
    return f


# ------------------------------------------------------------------ A: pervaneli hangar anahtarı

def key_prop(M, tex='serit.png', bell=False):
    cy = 3.0
    R = 1.78
    # halka: pahlı, ön ve arkada emaye oluk
    prof = [(1.34, -0.15), (1.40, -0.24), (1.72, -0.24), (1.80, -0.15), (1.80, 0.15), (1.72, 0.24), (1.665, 0.24), (1.655, 0.185), (1.485, 0.185), (1.475, 0.24), (1.40, 0.24), (1.34, 0.15)]
    lathe('halka', prof, M['bronz'], 160, at=(0, cy, 0))
    lathe('oluk', [(1.476, 0.17), (1.476, 0.215), (1.664, 0.215), (1.664, 0.17)], M['kirmizi'], 160, at=(0, cy, 0))
    for k in range(16):
        a = TAU * (k + 0.5) / 16
        dome(f'percin{k}', 0.052, 0.04, M['pirinc'], (1.57 * math.cos(a), cy + 1.57 * math.sin(a), 0.212), seg=16)
    # dört palalı pervane
    for k in range(4):
        blade(f'pala{k}', 0.2, 1.40, 0.56, 0.17, 0.75, 0.30, M['celik'], TAU * k / 4 + 0.36, tip=(M['sari'], 0.79), at=(0, cy, 0))
    lathe('gobek', [(0.0001, -0.2), (0.34, -0.2), (0.40, -0.14), (0.40, 0.10), (0.36, 0.14), (0.0001, 0.14)], M['celikkoyu'], 48, closed=False, at=(0, cy, 0))
    sp = [(0.36, 0.10)] + [(0.36 * math.cos(t / 10 * math.pi / 2) ** 0.8 if t < 10 else 0.0001, 0.10 + 0.46 * math.sin(t / 10 * math.pi / 2)) for t in range(11)]
    lathe('kozalak', sp, M['kirmizi'], 48, closed=False, at=(0, cy, 0))
    lathe('kozhalka', [(0.355, 0.08), (0.40, 0.08), (0.415, 0.11), (0.40, 0.15), (0.355, 0.15)], M['pirinc'], 48, at=(0, cy, 0))
    # boyun: halkadan gövdeye
    plate('boyun', [round_poly([(-0.66, 1.42), (-0.36, 1.27), (0.36, 1.27), (0.66, 1.42), (0.44, 0.84), (-0.44, 0.84)], 0.06)], M['bronz'], 0.25, 0.06)
    shaft(M, 0.80, -2.75, 0.30, M['bronz'], M['bronz'], [(0.80, 0.50, 0.14), (0.48, 0.40, 0.07), (-0.78, 0.40, 0.08)])
    # diş: uçak kuyruğu gibi basamaklı, içinde küçük uçak boşluğu
    bit(M, -0.98, -2.46, 1.72, M['bronz'])
    # halkaya geçen çelik bilezik ve kırmızı şerit
    return (1.57 * math.cos(math.radians(204)), cy + 1.57 * math.sin(math.radians(204)), 0.0)


def bit(M, y0, y1, w, mat, r0=0.3):
    """Anahtarın dişi: kale mazgalı gibi basamaklı; ortasında yukarıdan bakılan uçak biçiminde delik."""
    h = y0 - y1
    out = [(0.0, y0), (w * 0.94, y0), (w, y0 - 0.06), (w, y0 - h * 0.20), (w * 0.80, y0 - h * 0.20), (w * 0.80, y0 - h * 0.36), (w, y0 - h * 0.36), (w, y0 - h * 0.64), (w * 0.80, y0 - h * 0.64),
           (w * 0.80, y0 - h * 0.80), (w * 1.0, y0 - h * 0.80), (w * 1.0, y1 + 0.06), (w * 0.94, y1), (0.0, y1)]
    hole = plane_shape(r0 + (w * 0.80 - r0) * 0.50, (y0 + y1) / 2, min((w * 0.80 - r0) * 0.43, h * 0.40))
    plate('dis', [out, hole], mat, 0.17, 0.035)


def plane_shape(cx, cy, s, rot=0.0):
    """Yukarıdan bakılan tek motorlu uçak silueti."""
    half = [(0.0, 1.0), (0.10, 0.93), (0.14, 0.70), (0.15, 0.42), (0.95, 0.30), (1.06, 0.22), (1.02, 0.08), (0.16, -0.08), (0.11, -0.62), (0.40, -0.72), (0.43, -0.80), (0.38, -0.88), (0.06, -0.90), (0.0, -1.0)]
    pts = half + [(-x, y) for x, y in reversed(half[1:-1])]
    c, sn = math.cos(rot), math.sin(rot)
    return [(cx + s * (x * c - y * sn), cy + s * (x * sn + y * c)) for x, y in pts]


# ------------------------------------------------------------------ B: yıldız motorlu anahtar

def key_radial(M):
    cy = 3.42
    n = 9
    # karter: iki basamaklı gövde
    lathe('karter', [(0.0001, -0.34), (0.60, -0.34), (0.70, -0.26), (0.70, 0.20), (0.62, 0.29), (0.48, 0.33), (0.44, 0.44), (0.30, 0.50), (0.0001, 0.50)], M['bronz'], 72, closed=False, at=(0, cy, 0))
    lathe('karterhalka', [(0.60, 0.26), (0.665, 0.26), (0.665, 0.33), (0.60, 0.33)], M['kirmizi'], 72, at=(0, cy, 0))
    for k in range(n):
        a = math.pi / 2 + TAU * k / n
        R = Matrix.Translation((0, cy, 0)) @ Matrix.Rotation(a - math.pi / 2, 4, 'Z')
        # silindir: kanatçıklar (ince diskler) Y ekseni boyunca
        prof = [(0.20, 0.64)]
        y = 0.74
        for f in range(7):
            rr = 0.33 - 0.012 * abs(f - 3)
            prof += [(0.235, y), (rr, y + 0.012), (rr, y + 0.052), (0.235, y + 0.064)]
            y += 0.094
        prof += [(0.27, y), (0.27, y + 0.10), (0.2, y + 0.17), (0.0001, y + 0.17)]
        o = lathe(f'sil{k}', [(0.0001, 0.6)] + prof, M['celik'], 36, 'Y', closed=False); o.matrix_local = R
        # külbütör kapakları ve itme çubukları
        for sx in (-1, 1):
            c = plate(f'kapak{k}{sx}', [round_poly([(-0.10, -0.13), (0.10, -0.13), (0.10, 0.13), (-0.10, 0.13)], 0.05)], M['bronzkoyu'], 0.09, 0.03)
            c.matrix_local = R @ Matrix.Translation((0.14 * sx, y + 0.11, 0.06)) @ Matrix.Rotation(-0.35 * sx, 4, 'Z')
            p = lathe(f'cubuk{k}{sx}', [(0.0001, 0.60), (0.034, 0.60), (0.034, y + 0.06), (0.0001, y + 0.06)], M['pirinc'], 12, 'Y', closed=False)
            p.matrix_local = R @ Matrix.Translation((0.105 * sx, 0.0, 0.30)) @ Matrix.Rotation(0.06, 4, 'X')
        dome(f'civ{k}', 0.05, 0.05, M['celik'], (0.545 * math.cos(a + math.pi / n), cy + 0.545 * math.sin(a + math.pi / n), 0.315), seg=12)
    # dış halka: kırmızı emaye oluklu (küçük boyda anahtarın başını okutur), motoru saran bileziğe perçinli
    lathe('dishalka', [(1.74, -0.17), (1.80, -0.26), (2.10, -0.26), (2.18, -0.17), (2.18, 0.15), (2.10, 0.24), (2.055, 0.24), (2.045, 0.185), (1.875, 0.185), (1.865, 0.24), (1.80, 0.24), (1.74, 0.15)], M['bronz'], 180, at=(0, cy, 0))
    lathe('oluk', [(1.866, 0.17), (1.866, 0.215), (2.054, 0.215), (2.054, 0.17)], M['kirmizi'], 180, at=(0, cy, 0))
    for k in range(18):
        a = TAU * (k + 0.5) / 18
        dome(f'percin{k}', 0.054, 0.04, M['pirinc'], (1.96 * math.cos(a), cy + 1.96 * math.sin(a), 0.212), seg=16)
    lathe('icbilezik', [(1.60, -0.30), (1.66, -0.35), (1.77, -0.35), (1.77, -0.08), (1.66, -0.08), (1.60, -0.14)], M['bronzkoyu'], 140, at=(0, cy, 0))
    # göbek: emaye kozalak
    sp = [(0.26, 0.44)] + [(0.26 * math.cos(t / 10 * math.pi / 2) ** 0.8 if t < 10 else 0.0001, 0.46 + 0.34 * math.sin(t / 10 * math.pi / 2)) for t in range(11)]
    lathe('kozalak', sp, M['kirmizi'], 48, closed=False, at=(0, cy, 0))
    plate('boyun', [round_poly([(-0.74, 1.36), (-0.40, 1.275), (0.40, 1.275), (0.74, 1.36), (0.46, 0.80), (-0.46, 0.80)], 0.06)], M['bronz'], 0.25, 0.06)
    shaft(M, 0.74, -2.80, 0.31, M['celik'], M['bronz'], [(0.74, 0.53, 0.14), (0.42, 0.42, 0.07), (-0.80, 0.42, 0.09), (-2.60, 0.41, 0.09)])
    bit(M, -1.00, -2.42, 1.70, M['celik'], 0.31)
    return (1.96 * math.cos(math.radians(204)), cy + 1.96 * math.sin(math.radians(204)), 0.0)


def key_radial_icon(M):
    """20–40 piksellik simge için: aynı anahtar, ayrıntısı azaltılmış ve kalınlaştırılmış."""
    cy = 2.72
    n = 7
    lathe('karter', [(0.0001, -0.34), (0.66, -0.34), (0.78, -0.26), (0.78, 0.22), (0.70, 0.34), (0.0001, 0.40)], M['bronz'], 72, closed=False, at=(0, cy, 0))
    for k in range(n):
        a = math.pi / 2 + TAU * k / n
        R = Matrix.Translation((0, cy, 0)) @ Matrix.Rotation(a - math.pi / 2, 4, 'Z')
        prof, y = [(0.28, 0.70)], 0.80
        for q in range(4):
            prof += [(0.31, y), (0.43, y + 0.02), (0.43, y + 0.11), (0.31, y + 0.13)]
            y += 0.185
        prof += [(0.35, y), (0.35, y + 0.10), (0.26, y + 0.18), (0.0001, y + 0.18)]
        o = lathe(f'sil{k}', [(0.0001, 0.66)] + prof, M['celik'], 36, 'Y', closed=False); o.matrix_local = R
        p = lathe(f'cubuk{k}', [(0.0001, 0.66), (0.075, 0.66), (0.075, y + 0.06), (0.0001, y + 0.06)], M['pirinc'], 12, 'Y', closed=False)
        p.matrix_local = R @ Matrix.Translation((0.0, 0.0, 0.42))
    # geniş kırmızı emaye halka
    lathe('dishalka', [(1.72, -0.20), (1.80, -0.30), (2.36, -0.30), (2.46, -0.20), (2.46, 0.18), (2.36, 0.30), (2.29, 0.30), (2.27, 0.23), (1.90, 0.23), (1.88, 0.30), (1.80, 0.30), (1.72, 0.18)], M['pirinc'], 180, at=(0, cy, 0))
    lathe('oluk', [(1.89, 0.20), (1.89, 0.27), (2.28, 0.27), (2.28, 0.20)], M['kirmizi'], 180, at=(0, cy, 0))
    sp = [(0.46, 0.34)] + [(0.46 * math.cos(t / 10 * math.pi / 2) ** 0.8 if t < 10 else 0.0001, 0.36 + 0.46 * math.sin(t / 10 * math.pi / 2)) for t in range(11)]
    lathe('kozalak', sp, M['kirmizi'], 48, closed=False, at=(0, cy, 0))
    plate('boyun', [round_poly([(-0.92, 0.50), (-0.50, 0.36), (0.50, 0.36), (0.92, 0.50), (0.60, -0.14), (-0.60, -0.14)], 0.08)], M['pirinc'], 0.30, 0.07)
    shaft(M, -0.10, -3.15, 0.44, M['celik'], M['pirinc'], [(-0.10, 0.70, 0.17), (-0.92, 0.58, 0.11)])
    y0, y1, w = -1.22, -2.86, 2.15
    h = y0 - y1
    plate('dis', [[(0.0, y0), (w - 0.06, y0), (w, y0 - 0.06), (w, y0 - h * 0.34), (w * 0.70, y0 - h * 0.34), (w * 0.70, y0 - h * 0.62), (w, y0 - h * 0.62), (w, y1 + 0.06), (w - 0.06, y1), (0.0, y1)]], M['celik'], 0.24, 0.06)
    return (2.17 * math.cos(math.radians(208)), cy + 2.17 * math.sin(math.radians(208)), 0.0)


# ------------------------------------------------------------------ C: yakutlu anahtar

def facet_mat():
    m, nt, b = nodes('yuz')
    N, L = nt.nodes.new, nt.links.new
    at = N('ShaderNodeVertexColor'); at.layer_name = 'yuz'
    L(at.outputs['Color'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 0.06; b.inputs['Specular IOR Level'].default_value = 0.9
    b.inputs['Coat Weight'].default_value = 1; b.inputs['Coat Roughness'].default_value = 0.015; b.inputs['Coat IOR'].default_value = 1.8
    L(at.outputs['Color'], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 0.22
    return m


def key_ruby(M):
    cy = 2.75
    w, h, c = 1.50, 1.86, 0.62
    octo = lambda a, b, k: [(-a + k, -b), (a - k, -b), (a, -b + k), (a, b - k), (a - k, b), (-a + k, b), (-a, b - k), (-a, -b + k)]
    plate('cerceve', [octo(w, h, c), octo(w - 0.30, h - 0.30, c - 0.13)], M['bronz'], 0.28, 0.075, at=(0, cy, 0))
    for p in octo(w - 0.15, h - 0.15, c - 0.06):
        dome('p', 0.066, 0.06, M['pirinc'], (p[0], cy + p[1], 0.27), seg=18)
    # basamaklı kesim: her kuşak ayrı eğimde, yüzler tek renk
    rings = [(w - 0.31, h - 0.31, c - 0.13, 0.12), (w - 0.52, h - 0.52, c - 0.20, 0.34), (w - 0.78, h - 0.78, c - 0.28, 0.50), (w - 0.98, h - 0.98, c - 0.34, 0.57)]
    ramp = [(0.035, 0.0, 0.004), (0.16, 0.002, 0.012), (0.44, 0.006, 0.026), (0.80, 0.035, 0.06), (1.0, 0.22, 0.22)]
    def col(t):
        t = max(0, min(0.9999, t)) * (len(ramp) - 1); k = int(t); f = t - k
        return tuple(ramp[k][q] + (ramp[k + 1][q] - ramp[k][q]) * f for q in range(3))
    ld = Vector((-0.6, 0.8, 0)).normalized()
    v, f, cs = [], [], []
    def face(pts, t):
        base = len(v); v.extend(pts); f.append(tuple(range(base, base + len(pts)))); cs.append(col(t))
    O = [[Vector((x, cy + y, z)) for x, y in octo(a, b, k)] for a, b, k, z in rings]
    for r in range(len(rings) - 1):
        for j in range(8):
            q = (j + 1) % 8
            mid = (O[r][j] + O[r][q]) / 2 - Vector((0, cy, 0)); mid.z = 0
            d = mid.normalized().dot(ld)
            t = [0.40 + 0.34 * d, 0.34 - 0.30 * d, 0.50 + 0.42 * d][r] + (0.05 if j % 2 else -0.02)
            face([O[r][j], O[r][q], O[r + 1][q], O[r + 1][j]], t)
    # tabla: köşegen ikiye bölünmüş yansıma
    T = O[-1]
    face([T[0], T[1], T[2], T[7]], 0.30); face([T[7], T[2], T[3], T[6]], 0.56); face([T[6], T[3], T[4], T[5]], 0.74)
    face([Vector((x, cy + y, 0.10)) for x, y in octo(w - 0.28, h - 0.28, c - 0.12)], 0.1)
    me = bpy.data.meshes.new('tas'); me.from_pydata([tuple(p) for p in v], [], f)
    lay = me.color_attributes.new('yuz', 'FLOAT_COLOR', 'CORNER')
    for p in me.polygons:
        for li in p.loop_indices: lay.data[li].color = (*cs[p.index], 1)
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for fc in bm.faces:
        if fc.normal.z < 0: fc.normal_flip()
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new('tas', me); bpy.context.scene.collection.objects.link(o); me.materials.append(facet_mat()); o.parent = ROOT
    # omuz: çerçevenin altından gövdeye tek parça
    plate('omuz', [[(-0.82, 1.00), (0.82, 1.00), (0.50, 0.62), (0.40, 0.30), (-0.40, 0.30), (-0.50, 0.62)]], M['bronz'], 0.24, 0.06)
    for x in (-0.42, 0.42): dome('op', 0.055, 0.05, M['pirinc'], (x, 0.80, 0.232), seg=16)
    lathe('govde', [(0.0001, -3.0), (0.18, -3.0), (0.31, -2.82), (0.31, 0.5), (0.0001, 0.5)], M['bronz'], 6, 'Y', closed=False, angle=10)
    for y, r, hw in [(0.22, 0.52, 0.13), (-0.10, 0.42, 0.07), (-0.94, 0.42, 0.08)]:
        lathe(f'b{y}', [(0.2, y - hw), (r - 0.05, y - hw), (r, y - hw + 0.05), (r, y + hw - 0.05), (r - 0.05, y + hw), (0.2, y + hw)], M['bronz'], 6, 'Y', angle=10)
    # diş: ok açılı iki kanat
    for y, l, hh in [(-1.14, 1.74, 0.72), (-2.04, 1.42, 0.64)]:
        plate(f'kanat{y}', [[(0.1, y), (l * 0.62, y - 0.10), (l, y - 0.38), (l * 0.86, y - hh), (0.1, y - hh * 0.92)]], M['bronz'], 0.17, 0.05)
        for t in (0.40, 0.64): dome('kp', 0.052, 0.045, M['pirinc'], (l * t, y - hh * 0.62, 0.166), seg=14)


# ------------------------------------------------------------------ D: boya kutusu

def paint_can(M):
    R, H = 1.62, 1.72
    tin = painted('teneke', (0.30, 0.325, 0.30), (0.05, 0.055, 0.05), 0.42, 0.8)
    lathe('kutu', [(0.0001, -H), (R - 0.08, -H), (R, -H + 0.05), (R, -H + 0.16), (R - 0.05, -H + 0.2), (R - 0.05, H - 0.22), (R, H - 0.17), (R + 0.03, H - 0.06), (R, H), (R - 0.14, H), (R - 0.2, H - 0.10), (R - 0.2, H - 0.34), (0.0001, H - 0.34)], M['celik'], 128, 'Y', closed=False)
    lathe('etiket', [(R - 0.035, -H + 0.42), (R - 0.02, -H + 0.42), (R - 0.02, H - 0.46), (R - 0.035, H - 0.46)], tin, 128, 'Y')
    lathe('bant', [(R - 0.03, -0.10 - 0.56), (R - 0.008, -0.10 - 0.56), (R - 0.008, -0.10 + 0.56), (R - 0.03, -0.10 + 0.56)], M['krem'], 128, 'Y')
    # kutunun içindeki boya ve kenardan akan damlalar
    lathe('boya', [(0.0001, H - 0.20), (R - 0.19, H - 0.20), (R - 0.19, H - 0.17), (0.0001, H - 0.15)], M['kirmizi'], 128, 'Y', closed=False)
    random.seed(5)
    for a, l, w in [(1.02, 1.05, 0.17), (1.36, 0.46, 0.13), (1.72, 0.62, 0.14), (2.06, 1.75, 0.20), (2.40, 0.7, 0.14), (0.70, 0.5, 0.13)]:
        vs, fs = [], []
        n, m = 40, 14
        L0 = l + 0.16
        for k in range(n + 1):
            d = L0 * (1 - (1 - k / n) ** 1.7)      # uçta sık örnek
            y = H + 0.03 - d
            bulb = w * 1.12
            neck = w * (1.45 - 0.72 * min(1, d / (L0 * 0.45)))
            left = L0 - d
            t2 = max(0.0, 1 - left / (bulb * 2.6))
            ww = neck + (bulb - neck) * (t2 * t2 * (3 - 2 * t2))
            if left < bulb: ww = min(ww, math.sqrt(max(0.0004, bulb * bulb - (bulb - left) ** 2)))
            for j in range(m + 1):
                t = j / m * math.pi
                off = math.cos(t) * ww
                rr = R + 0.004 + (0.05 + 0.10 * t2) * math.sin(t) * min(1, ww / (w * 0.7)) + (0.03 if d < 0.16 else 0)
                aa = a + off / R
                vs.append((rr * math.cos(aa), y, rr * math.sin(aa)))
        for k in range(n):
            for j in range(m):
                q = k * (m + 1) + j
                fs.append((q, q + 1, q + m + 2, q + m + 1))
        mesh('damla', vs, fs, M['kirmizi'], 60)
    lathe('dudak', [(R + 0.045, H - 0.05), (R + 0.05, H + 0.02), (R - 0.03, H + 0.05), (R - 0.15, H + 0.03), (R - 0.17, H - 0.18), (R - 0.12, H - 0.18), (R - 0.10, H - 0.02), (R, H)], M['kirmizi'], 128, 'Y')
    # kulp
    n = 60
    vs, fs = [], []
    for k in range(n + 1):
        t = math.pi * k / n
        p = Vector(((R + 0.10) * math.cos(t), H - 0.34 + 2.05 * math.sin(t) ** 0.9, -0.55 * math.sin(t)))
        t2 = math.pi * min(n, k + 1) / n; t1 = math.pi * max(0, k - 1) / n
        q = Vector(((R + 0.10) * math.cos(t2), H - 0.34 + 2.05 * math.sin(t2) ** 0.9, -0.55 * math.sin(t2))) - Vector(((R + 0.10) * math.cos(t1), H - 0.34 + 2.05 * math.sin(t1) ** 0.9, -0.55 * math.sin(t1)))
        q.normalize(); s = q.cross(Vector((0, 0, 1))).normalized(); u = s.cross(q)
        for j in range(10):
            a = TAU * j / 10
            vs.append(p + s * 0.055 * math.cos(a) + u * 0.055 * math.sin(a))
    for k in range(n):
        for j in range(10):
            fs.append((k * 10 + j, k * 10 + (j + 1) % 10, (k + 1) * 10 + (j + 1) % 10, (k + 1) * 10 + j))
    mesh('kulp', vs, fs, M['celik'], 60)
    for sx in (-1, 1):
        dome('kulak', 0.17, 0.08, M['celik'], (sx * (R + 0.0), H - 0.36, 0), Euler((0, sx * math.pi / 2, 0)), seg=28)
    # etikette uçak (kabartma)
    o = plate('ucak', [plane_shape(0, 0, 0.50)], M['celikkoyu'], 0.02, 0.006)
    me = o.data
    for v in me.vertices:
        a = (v.co.x + 0.12) / R
        rr = R + 0.002 + v.co.z * 0.5
        v.co = Vector((rr * math.sin(a), v.co.y - 0.10, rr * math.cos(a)))


# ------------------------------------------------------------------ sahne

def scene():
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    prefs = bpy.context.preferences.addons['cycles'].preferences
    dev = 'CPU'
    for kind in ('ONEAPI', 'OPTIX', 'CUDA', 'HIP'):
        try:
            prefs.compute_device_type = kind; prefs.get_devices()
            if any(d.type == kind for d in prefs.devices):
                for d in prefs.devices: d.use = d.type == kind
                dev = 'GPU'; break
        except TypeError:
            pass
    sc.cycles.device = dev
    print('ÇİZİM AYGITI', dev, prefs.compute_device_type)
    sc.cycles.samples = SPP
    sc.cycles.use_denoising = True
    sc.render.resolution_x = sc.render.resolution_y = PX
    sc.render.film_transparent = True
    sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'
    vs = [x for x in ('Khronos PBR Neutral', 'AgX', 'Standard')]
    for v in vs:
        try: sc.view_settings.view_transform = v; break
        except TypeError: pass
    sc.view_settings.exposure = 0.0
    # ortam: üstü aydınlık, altı koyu (metalde yansıma kademesi)
    w = bpy.data.worlds.new('d'); sc.world = w; w.use_nodes = True
    nt = w.node_tree; nt.nodes.clear()
    N, L = nt.nodes.new, nt.links.new
    out = N('ShaderNodeOutputWorld'); bg = N('ShaderNodeBackground'); L(bg.outputs[0], out.inputs[0])
    tc = N('ShaderNodeTexCoord'); sep = N('ShaderNodeSeparateXYZ'); L(tc.outputs['Generated'], sep.inputs[0])
    ramp = N('ShaderNodeValToRGB'); r = ramp.color_ramp
    r.elements[0].position = 0.0; r.elements[0].color = (0.012, 0.014, 0.018, 1)
    r.elements[1].position = 1.0; r.elements[1].color = (0.55, 0.60, 0.68, 1)
    e = r.elements.new(0.46); e.color = (0.03, 0.034, 0.04, 1)
    e = r.elements.new(0.62); e.color = (0.20, 0.22, 0.25, 1)
    mr = N('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = -1; L(sep.outputs['Y'], mr.inputs['Value']); L(mr.outputs[0], ramp.inputs[0]); L(ramp.outputs[0], bg.inputs[0])
    bg.inputs[1].default_value = 0.62

    def area(loc, size, power, col, size_y=None):
        li = bpy.data.lights.new('a', 'AREA'); li.energy = power; li.size = size; li.color = col
        if size_y: li.shape = 'RECTANGLE'; li.size_y = size_y
        o = bpy.data.objects.new('a', li); sc.collection.objects.link(o); o.location = loc
        o.rotation_euler = (-Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
        return o
    area((-7, 8, 9), 4.2, 2100, (1.0, 0.95, 0.88))            # ana ışık: sol üst
    area((9, 3, 5), 1.3, 900, (0.80, 0.88, 1.0), 10)          # sağ kenar
    area((-9, -3, 3), 1.0, 420, (1.0, 0.82, 0.62), 9)        # sol alt sıcak kenar
    area((2, -9, 6), 4, 220, (1, 0.9, 0.8))                  # alttan dolgu
    area((0, 3, 13), 3, 190, (1, 1, 1))                      # önden
    cam = bpy.data.cameras.new('k'); cam.lens = 85
    co = bpy.data.objects.new('k', cam); sc.collection.objects.link(co); sc.camera = co
    return co


def frame(cam, margin=1.06):
    """Kamerayı öğeyi tam kaplayacak uzaklığa koyar (ekranda kare, ortalı)."""
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    pts = []
    for o in bpy.context.scene.objects:
        if o.type == 'MESH':
            e = o.evaluated_get(dg); me = e.to_mesh()
            step = max(1, len(me.vertices) // 900)
            pts += [e.matrix_world @ v.co for v in list(me.vertices)[::step]]
            e.to_mesh_clear()
    f = cam.data.lens / cam.data.sensor_width * 2
    d = 22.0
    cx = cy = 0.0
    for _ in range(12):
        xs = [(p.x - cx) / (d - p.z) * f for p in pts]; ys = [(p.y - cy) / (d - p.z) * f for p in pts]
        cx += (max(xs) + min(xs)) / 2 * d / f; cy += (max(ys) + min(ys)) / 2 * d / f
        s = max(max(xs) - min(xs), max(ys) - min(ys)) / 2
        d *= 1 + (s * margin - 1) * 0.8
    cam.location = (cx, cy, d); cam.rotation_euler = (0, 0, 0)


def reset():
    global ROOT
    bpy.ops.wm.read_factory_settings(use_empty=True)
    ROOT = bpy.data.objects.new('kok', None)
    bpy.context.scene.collection.objects.link(ROOT)


def render(name, tilt):
    cam = scene()
    ROOT.rotation_euler = Euler(tilt, 'XYZ')
    frame(cam)
    bpy.context.scene.render.filepath = os.path.join(OUT, name + '.png')
    bpy.ops.render.render(write_still=True)
    bpy.ops.object.select_all(action='DESELECT')
    print('BİTTİ', name)


DEG = math.radians
for n in names:
    reset()
    M = materials()
    if n.startswith(('pervane', 'yildiz')):
        p = key_prop(M) if n.startswith('pervane') else key_radial_icon(M) if 'simge' in n else key_radial(M)
        # şerit anahtarla birlikte eğilmez, aşağı sarkar
        z = DEG(40)
        c, s = math.cos(z), math.sin(z)
        w0 = (p[0] * c - p[1] * s, p[0] * s + p[1] * c)
        if 'sade' not in n:
            cl = cloth('serit', os.path.join(HERE, 'serit_yilbasi.png' if 'yilbasi' in n else 'serit_kucuk.png' if 'kucuk' in n or 'simge' in n else 'serit.png'))
            kucuk = 'kucuk' in n or 'simge' in n
            tok = 1.25 if 'simge' in n else 1.0
            rb = ribbon('serit', streamer_path(0, 0, 0, 2.7 * tok if kucuk else 4.25, 0.26 if kucuk else 0.40, 0.2), 1.5 * tok if kucuk else 1.36, cl, twist=lambda s: 0.22 * math.sin(s * 4.2 + 0.4), cut=0.5 if kucuk else 0.35, u0=0.0, u1=0.9 if kucuk else 1.0)
            inv = bpy.data.objects.new('sarkan', None); bpy.context.scene.collection.objects.link(inv)
            rb.parent = inv; inv.location = (w0[0], w0[1] - 0.52, 0.12)
            e = lathe('kusgozu', [(0.145, -0.05), (0.145, 0.05), (0.18, 0.075), (0.25, 0.06), (0.27, 0.0), (0.25, -0.06), (0.18, -0.075)], M['pirinc'], 40)
            e.parent = inv; e.location = (0.035, -0.30, 0.055); e.rotation_euler = Euler((0.0, 0.1, 0.0))
            t = torus('bag', 0.40, 0.055, M['celik'], (0.0, 0.10, 0.0), Euler((0.0, DEG(62), 0.0)))
            t.parent = inv
        render(n, (DEG(-14), DEG(17), z))
    elif n == 'yakut':
        key_ruby(M); render(n, (DEG(-12), DEG(18), DEG(38)))
    elif n == 'boya':
        paint_can(M); render(n, (DEG(24), DEG(-14), DEG(-9)))
