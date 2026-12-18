# Hangar anahtarı, üçüncü tur (kullanıcı, 2026-12-17: "fazla detaylı ve gerçekçi olmuş, güzel olmuş ama azıcık kıs"): ikinci turun
# biçimleri (oge2.py), az parçalı ve temiz yüzeyli. Kir, çizik ve perçin yok; renkler oyunun pastel tonlarına yakın, ışıma kısık.
#   blender --background --factory-startup --python oge3.py -- <çıktı klasörü> <jet|jetk|delta|kart|hucre> [--px N] [--ornek N]
#   sonu "k" olan: köşeli (low-poly) yüzlü hâli
import os, sys, math
HERE_ = os.path.dirname(os.path.abspath(__file__))
_s = open(os.path.join(HERE_, 'oge.py'), encoding='utf-8').read()
_a = _s.index('# ------------------------------------------------------------------ A: pervaneli')
_b = _s.index('# ------------------------------------------------------------------ sahne')
_c = _s.index('DEG = math.radians')
exec(compile(_s[:_a] + _s[_b:_c], 'ortak', 'exec'))
DEG = math.radians
FACET = False


def lin(h):
    v = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in v)


# ------------------------------------------------------------------ malzeme

def soft(name, color, rough=0.42, metallic=0.0, edge=0.30, ao=0.5, coat=0.3, edge_r=0.06):
    """Temiz boyalı yüzey: düz renk, girintide hafif gölge, kenarda ince aydınlık."""
    c = lin(color)
    m, nt, b = nodes(name)
    N, L = nt.nodes.new, nt.links.new
    a = N('ShaderNodeAmbientOcclusion'); a.inputs['Distance'].default_value = 0.45; a.samples = 12
    mx = N('ShaderNodeMix'); mx.data_type = 'RGBA'
    mx.inputs['A'].default_value = (c[0] * (1 - ao), c[1] * (1 - ao), c[2] * (1 - ao * 0.9), 1); mx.inputs['B'].default_value = (*c, 1)
    L(a.outputs['AO'], mx.inputs['Factor'])
    bev = N('ShaderNodeBevel'); bev.inputs['Radius'].default_value = edge_r; bev.samples = 8
    geo = N('ShaderNodeNewGeometry'); dot = N('ShaderNodeVectorMath'); dot.operation = 'DOT_PRODUCT'
    L(bev.outputs['Normal'], dot.inputs[0]); L(geo.outputs['Normal'], dot.inputs[1])
    er = N('ShaderNodeMapRange'); er.inputs['From Min'].default_value = 0.995; er.inputs['From Max'].default_value = 0.90; L(dot.outputs['Value'], er.inputs['Value'])
    er.inputs['To Max'].default_value = edge
    m2 = N('ShaderNodeMix'); m2.data_type = 'RGBA'; L(er.outputs['Result'], m2.inputs['Factor']); L(mx.outputs['Result'], m2.inputs['A']); m2.inputs['B'].default_value = (1, 1, 1, 1)
    L(m2.outputs['Result'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metallic
    b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = 0.25
    if not FACET: L(bev.outputs['Normal'], b.inputs['Normal'])
    return m


def glow(name, color, strength):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    o = nt.nodes.new('ShaderNodeOutputMaterial'); e = nt.nodes.new('ShaderNodeEmission')
    e.inputs['Color'].default_value = (*lin(color), 1); e.inputs['Strength'].default_value = strength
    nt.links.new(e.outputs[0], o.inputs['Surface'])
    return m


def glow_radial(name, at, r0, r1, c0, c1, strength, axis_y=False):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear(); N, L = nt.nodes.new, nt.links.new
    o = N('ShaderNodeOutputMaterial'); e = N('ShaderNodeEmission'); L(e.outputs[0], o.inputs['Surface'])
    tc = N('ShaderNodeTexCoord'); sub = N('ShaderNodeVectorMath'); sub.operation = 'SUBTRACT'; L(tc.outputs['Object'], sub.inputs[0]); sub.inputs[1].default_value = at
    ln = N('ShaderNodeVectorMath'); ln.operation = 'LENGTH'; L(sub.outputs[0], ln.inputs[0])
    mr = N('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = r0; mr.inputs['From Max'].default_value = r1; L(ln.outputs['Value'], mr.inputs['Value'])
    mx = N('ShaderNodeMix'); mx.data_type = 'RGBA'; L(mr.outputs['Result'], mx.inputs['Factor']); mx.inputs['A'].default_value = (*lin(c0), 1); mx.inputs['B'].default_value = (*lin(c1), 1)
    L(mx.outputs['Result'], e.inputs['Color']); e.inputs['Strength'].default_value = strength
    return m


def shell(name):
    """İnce saydam cam: yalnız kenarında hafif yansıma."""
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear(); N, L = nt.nodes.new, nt.links.new
    o = N('ShaderNodeOutputMaterial'); t = N('ShaderNodeBsdfTransparent')
    g = N('ShaderNodeBsdfGlossy'); g.inputs['Roughness'].default_value = 0.12
    f = N('ShaderNodeLayerWeight'); f.inputs['Blend'].default_value = 0.22
    k = N('ShaderNodeMath'); k.operation = 'MULTIPLY'; L(f.outputs['Fresnel'], k.inputs[0]); k.inputs[1].default_value = 0.7
    mx = N('ShaderNodeMixShader'); L(k.outputs[0], mx.inputs[0]); L(t.outputs[0], mx.inputs[1]); L(g.outputs[0], mx.inputs[2]); L(mx.outputs[0], o.inputs['Surface'])
    return m


# Renk (kullanıcı, 2026-12-17: "oyunun rengine uyumlu olması için item yeşil olmalı"): menünün adaçayı yeşili (#6fa68a, #5f9e7c)
PAL = {
    'y': dict(ak='#4f9d78', gri='#dfe7e3', koyu='#22372f', mercan='#f0e6cc', krem='#f3ecd8', kanopi='#f0c264', isik='#7dffc6', ic='#8dffcf', dis='#1c9a68', yaziz='#22372f'),
    'b': dict(ak='#e8ece9', gri='#b9c6c1', koyu='#22372f', mercan='#3f9a70', krem='#f3ecd8', kanopi='#f0c264', isik='#7dffc6', ic='#8dffcf', dis='#1c9a68', yaziz='#22372f'),
}
C = PAL[os.environ.get('RENK', 'y')]


def mats3():
    return {
        'ak': soft('ak', C['ak'], 0.36, 0.40, 0.35, 0.5, 0.3),
        'gri': soft('gri', C['gri'], 0.34, 0.60, 0.40, 0.5, 0.2),
        'koyu': soft('koyu', C['koyu'], 0.42, 0.30, 0.25),
        'mercan': soft('mercan', C['mercan'], 0.36, 0.0, 0.18, 0.35, 0.6),
        'krem': soft('krem', C['krem'], 0.45),
        'kanopi': soft('kanopi', C['kanopi'], 0.18, 0.0, 0.25, 0.3, 1.0),
        'isik': glow('isik', C['isik'], 1.15),
    }


def A(n): return 6 if FACET else n


# ------------------------------------------------------------------ ortak: yarım jet gövde (gövde, burun, sağ kanat ve kuyruk = diş)

def jet_shaft(M, y0, r=0.48, Ln=3.45):
    tip = y0 - Ln
    n = 5 if FACET else 18
    prof = [(max(0.0001, r * (1 - (1 - t / n) ** 2.0) ** 0.85), tip + 1.35 * t / n) for t in range(n + 1)]
    prof += [(r, y0)]
    lathe('govde', prof, M['ak'], 10 if FACET else 64, 'Y', closed=False, angle=A(32))
    plate('kanat', [[(0.1, tip + 0.98), (0.34, tip + 0.98), (2.16, tip + 2.02), (2.16, tip + 2.36), (0.1, tip + 2.40)]], M['gri'], 0.13, 0.045)
    plate('bant', [[(1.62, tip + 1.712), (2.16, tip + 2.02), (2.16, tip + 2.36), (1.62, tip + 2.37)]], M['mercan'], 0.146, 0.045)
    plate('kuyruk', [[(0.1, tip + 2.62), (0.34, tip + 2.62), (1.46, tip + 3.20), (1.46, tip + 3.50), (0.1, tip + 3.50)]], M['gri'], 0.13, 0.045)
    c = lathe('kanopi', [(0.0001, -0.5)] + [(0.23 * math.sin(math.pi * t / (6 if FACET else 16)) ** 0.75, -0.5 + 1.0 * t / (6 if FACET else 16)) for t in range(1, 6 if FACET else 16)] + [(0.0001, 0.5)], M['kanopi'], 8 if FACET else 32, 'Y', closed=False, angle=A(38))
    c.location = (-0.02, tip + 1.24, r * 0.74); c.rotation_euler = Euler((DEG(-10), 0, 0))


# ------------------------------------------------------------------ 1: jet anahtarı

def fan_blade(name, ang, at, mat, r0=0.5, r1=1.64, n=10):
    if FACET: n = 3
    verts, faces = [], []
    w = 4
    for k in range(n + 1):
        t = k / n
        r = r0 + (r1 - r0) * t
        ph = ang + 0.34 * t ** 1.5
        c = 0.46 + 0.62 * t
        tw = 0.50 + 0.30 * t
        er = Vector((math.cos(ph), math.sin(ph), 0)); et = Vector((-math.sin(ph), math.cos(ph), 0)); ez = Vector((0, 0, 1))
        ch = et * math.cos(tw) + ez * math.sin(tw); nr = et * -math.sin(tw) + ez * math.cos(tw)
        for s, u in ((-0.5, 0), (0.0, 0.085), (0.5, 0), (0.0, -0.03)):
            verts.append(er * r + ch * (s * c) + nr * u + Vector(at))
    for k in range(n):
        for j in range(w):
            q = (j + 1) % w
            faces.append((k * w + j, k * w + q, (k + 1) * w + q, (k + 1) * w + j))
    faces.append(tuple(range(w))); faces.append(tuple(n * w + j for j in reversed(range(w))))
    return mesh(name, verts, faces, mat, A(26))


def swirl(M, at, r, h):
    n0 = 14
    prof = [(r, -0.2), (r, 0.0)] + [(max(0.0001, r * math.cos(t / n0 * math.pi / 2) ** 0.85), h * math.sin(t / n0 * math.pi / 2)) for t in range(1, n0 + 1)]
    lathe('kozalak', prof, M['koyu'], 64, closed=False, at=at, angle=38)
    zat = lambda rr: h * math.sqrt(max(0, 1 - (min(1, max(0, rr / r)) ** (1 / 0.85)) ** 2))
    vs, fs, n = [], [], 70
    for k in range(n + 1):
        t = k / n
        a = -0.5 + t * 0.98 * TAU
        rc = r * (0.12 + 0.68 * t); hw = r * (0.03 + 0.15 * math.sin(math.pi * min(1, t * 1.02)) ** 0.7)
        for j in range(5):
            rr = rc + hw * (j / 2 - 1)
            vs.append(Vector((rr * math.cos(a), rr * math.sin(a), zat(rr))) + Vector((math.cos(a) * 0.6, math.sin(a) * 0.6, 0.8)) * 0.014 + Vector(at))
    for k in range(n):
        for j in range(4): fs.append((k * 5 + j, k * 5 + j + 1, k * 5 + j + 6, k * 5 + j + 5))
    mesh('sarmal', vs, fs, M['krem'], 70)


def key_jet(M):
    cy = 2.50
    at = (0, cy, 0)
    seg = 22 if FACET else 160
    lathe('dudak', [(1.64, -0.36), (1.76, -0.46), (2.10, -0.46), (2.28, -0.24), (2.28, 0.10), (2.10, 0.36), (1.80, 0.40), (1.64, 0.22)], M['ak'], seg, at=at, angle=A(44))
    lathe('serit', [(1.86, 0.30), (1.86, 0.425), (2.06, 0.395), (2.06, 0.30)], M['mercan'], seg, at=at, angle=A(44))
    for k in range(9): fan_blade(f'fan{k}', TAU * k / 9, (0, cy, -0.02), M['gri'])
    lathe('ates', [(0.0001, -0.44), (1.68, -0.44), (1.68, -0.36), (0.0001, -0.36)], glow_radial('ates', at, 0.5, 1.66, C['ic'], C['dis'], 0.95), 64, closed=False, at=at)
    swirl(M, (0, cy, 0.14), 0.60, 0.56)
    plate('boyun', [[(-0.92, 0.56), (-0.5, 0.36), (0.5, 0.36), (0.92, 0.56), (0.62, -0.06), (-0.62, -0.06)]], M['koyu'], 0.36, 0.09)
    lathe('bilezik', [(0.40, -0.30), (0.60, -0.30), (0.70, -0.12), (0.70, 0.06), (0.40, 0.06)], M['koyu'], 10 if FACET else 48, 'Y', angle=A(38))
    lathe('halka', [(0.40, -0.44), (0.54, -0.44), (0.54, -0.28), (0.40, -0.28)], M['isik'], 10 if FACET else 48, 'Y', angle=A(38))
    jet_shaft(M, -0.42)


# ------------------------------------------------------------------ 1b: sade jet anahtarı (kullanıcı: "jet motoru anahtarı olur ama fazla
# detaylı olmuş azıcık kısmayı dene"). Düz ve geniş kanatçık, tek parça halka, işaretsiz göbek, tek bilezik, bantsız kanat.

def fan_curve(name, ang, at, mat, r0, r1, c0, c1, tw=0.52, sweep=0.62, th=0.10, n=14):
    """Tek parça kıvrık kanatçık: düz yüzlü, ucu halkanın içinde kalır (sivri uç yok)."""
    vs, fs = [], []
    for k in range(n + 1):
        t = k / n
        r, c, ph = r0 + (r1 - r0) * t, c0 + (c1 - c0) * t, ang + sweep * t ** 1.5
        er = Vector((math.cos(ph), math.sin(ph), 0)); et = Vector((-math.sin(ph), math.cos(ph), 0)); ez = Vector((0, 0, 1))
        ch = et * math.cos(tw) + ez * math.sin(tw); nr = et * -math.sin(tw) + ez * math.cos(tw)
        for q, u in ((-0.5, -0.5), (0.5, -0.5), (0.5, 0.5), (-0.5, 0.5)): vs.append(er * r + ch * (q * c) + nr * (u * th) + Vector(at))
    for k in range(n):
        for j in range(4):
            q = (j + 1) % 4
            fs.append((k * 4 + j, k * 4 + q, (k + 1) * 4 + q, (k + 1) * 4 + j))
    fs.append((0, 1, 2, 3)); fs.append((n * 4 + 3, n * 4 + 2, n * 4 + 1, n * 4))
    return mesh(name, vs, fs, mat, 40)


def key_sade(M, nb=6, seg=18, yuvarlak=False, serit=False, kanopi=True, isik=True, gobek='sarmal', ch=5.4):
    cy, r0, r1 = 2.42, 1.56, 2.20
    at = (0, cy, 0)
    sg = 160 if yuvarlak else seg
    an = 30 if yuvarlak else 4
    lathe('dudak', [(r0, -0.38), (r1 - 0.16, -0.38), (r1, -0.20), (r1, 0.18), (r1 - 0.16, 0.38), (r0, 0.38)], M['ak'], sg, at=at, angle=an)
    if serit: lathe('serit', [(r0 + 0.02, 0.28), (r0 + 0.02, 0.42), (r0 + 0.20, 0.42), (r0 + 0.20, 0.28)], M['mercan'], sg, at=at, angle=an)
    for k in range(nb): fan_curve(f'fan{k}', TAU * (k + 0.25) / nb, (0, cy, -0.06), M['gri'], 0.34, r0 + 0.10, 0.46, ch / nb)
    lathe('ates', [(0.0001, -0.36), (r0 + 0.1, -0.36), (r0 + 0.1, -0.30), (0.0001, -0.30)], glow_radial('ates', at, 0.4, r0, C['ic'], C['dis'], 0.9), 64, closed=False, at=at)
    if gobek == 'sarmal': swirl(M, (0, cy, 0.14), 0.56, 0.46)
    else:
        n = 12
        h = 0.62 if gobek == 'koni' else 0.42
        p = 1.0 if gobek == 'koni' else 0.6
        lathe('gobek', [(0.54, -0.3), (0.54, 0.10)] + [(max(0.0001, 0.54 * (1 - (t / n) ** (1.35 if gobek == 'koni' else 2.2)) ** p), 0.10 + h * t / n) for t in range(1, n + 1)], M['krem' if gobek == 'koni' else 'koyu'], 64, closed=False, at=at, angle=38)
    # tek bilezik, sonra gövde
    g = 48 if yuvarlak else 8
    lathe('bilezik', [(0.30, 0.50), (0.46, 0.50), (0.66, 0.28), (0.62, -0.10), (0.30, -0.10)], M['koyu'], g, 'Y', angle=an + 8)
    if isik: lathe('halka', [(0.30, -0.26), (0.55, -0.26), (0.55, -0.08), (0.30, -0.08)], M['isik'], 48, 'Y', angle=30)
    y0, r, Ln = (-0.24 if isik else -0.08), 0.52, 3.45
    tip = y0 - Ln
    m = 18 if yuvarlak else 3
    lathe('govde', [(max(0.0001, r * (1 - (1 - t / m) ** 2.0) ** 0.8), tip + 1.30 * t / m) for t in range(m + 1)] + [(r, y0)], M['ak'], g, 'Y', closed=False, angle=an + 8)
    plate('kanat', [[(0.1, tip + 0.98), (0.36, tip + 0.98), (2.10, tip + 1.96), (2.10, tip + 2.36), (0.1, tip + 2.36)]], M['gri'], 0.15, 0.05)
    plate('kuyruk', [[(0.1, tip + 2.62), (0.36, tip + 2.62), (1.44, tip + 3.10), (1.44, tip + 3.45), (0.1, tip + 3.45)]], M['gri'], 0.15, 0.05)
    if kanopi:
        c = lathe('kanopi', [(0.0001, -0.46)] + [(0.24 * math.sin(math.pi * t / 16) ** 0.75, -0.46 + 0.92 * t / 16) for t in range(1, 16)] + [(0.0001, 0.46)], M['kanopi'], 32, 'Y', closed=False)
        c.location = (-0.02, tip + 1.22, r * 0.80); c.rotation_euler = Euler((DEG(-8), 0, 0))


# ------------------------------------------------------------------ 2: delta anahtar

def key_delta(M):
    dy = 0.55
    P = {'N': (0, 5.0, 0.0), 'C': (0, 3.9, 0.42), 'S': (0, 1.3, 0.54), 'E': (0, 0.35, 0.42), 'B': (0.62, 3.0, 0.08), 'D1': (0.46, 2.8, 0.42), 'D3': (0.60, 0.35, 0.32),
         'T1': (2.60, 0.95, 0.04), 'T2': (2.60, 0.55, 0.04), 'WR': (0.60, 0.55, 0.20)}
    tri = [('N', 'B', 'C'), ('C', 'B', 'D1'), ('C', 'D1', 'S'), ('D1', 'D3', 'S'), ('S', 'D3', 'E'), ('D1', 'B', 'T1'), ('D1', 'T1', 'WR'), ('T1', 'T2', 'WR'), ('D1', 'WR', 'D3')]
    vs, fs = [], []
    for sx in (1, -1):
        for sz in (1, -1):
            for t in tri:
                b = len(vs)
                for q in t:
                    x, y, z = P[q]; vs.append((x * sx, y + dy, z * sz))
                fs.append((b, b + 1, b + 2))
    o = mesh('jet', vs, fs, M['ak'], 1)
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free()
    o.data.polygons.foreach_set('use_smooth', [False] * len(o.data.polygons))
    bv = o.modifiers.new('pah', 'BEVEL'); bv.width = 0.035; bv.segments = 2; bv.limit_method = 'ANGLE'; bv.angle_limit = DEG(8)
    for sx in (1, -1):
        plate(f'uc{sx}', [[(sx * 2.02, 0.55 + dy), (sx * 2.02, 1.55 + dy), (sx * 2.66, 0.97 + dy), (sx * 2.66, 0.55 + dy)]], M['mercan'], 0.13, 0.04)
        f = plate(f'dk{sx}', [[(0.0, 0.0), (0.0, 1.30), (0.80, 0.40), (0.80, 0.02)]], M['mercan'], 0.05, 0.02)
        f.rotation_euler = Euler((0, DEG(-90 + 24 * sx), 0)); f.location = (sx * 0.56, 0.30 + dy, 0.30)
    c = lathe('kanopi', [(0.0001, -0.7)] + [(0.25 * math.sin(math.pi * (t / 14) ** 0.85) ** 0.8, -0.7 + 1.4 * t / 14) for t in range(1, 14)] + [(0.0001, 0.7)], M['kanopi'], 24, 'Y', closed=False)
    c.location = (0, 3.25 + dy, 0.42); c.rotation_euler = Euler((DEG(3), 0, 0))
    lathe('lule', [(0.34, 0.36), (0.46, 0.36), (0.58, 0.72), (0.58, 0.95), (0.34, 0.95)], M['koyu'], 12, 'Y', angle=8)
    lathe('halka', [(0.2, 0.20), (0.42, 0.20), (0.42, 0.40), (0.2, 0.40)], M['isik'], 48, 'Y')
    lathe('cubuk', [(0.0001, -2.95), (0.22, -2.90), (0.36, -2.62), (0.36, 0.30), (0.0001, 0.30)], M['gri'], 8, 'Y', closed=False, angle=8)
    lathe('halka2', [(0.2, -0.42), (0.45, -0.42), (0.45, -0.22), (0.2, -0.22)], M['koyu'], 8, 'Y', angle=8)
    plate('dis1', [[(0.1, -0.98), (1.66, -1.12), (1.66, -1.46), (0.1, -1.64)]], M['gri'], 0.15, 0.045)
    plate('dis2', [[(0.1, -1.94), (1.22, -1.98), (1.22, -2.32), (0.1, -2.50)]], M['gri'], 0.15, 0.045)


# ------------------------------------------------------------------ 3: kart, 4: güç hücresi

def jet_plan(cx, cy, s):
    half = [(0.0, 1.10), (0.13, 0.70), (0.18, 0.34), (0.94, -0.26), (0.94, -0.48), (0.24, -0.40), (0.22, -0.56), (0.48, -0.80), (0.48, -0.98), (0.0, -0.88)]
    pts = half + [(-x, y) for x, y in reversed(half[1:-1])]
    return [(cx + x * s, cy + y * s) for x, y in pts]


def text(name, body, size, mat, at, depth=0.03, spacing=1.0):
    cu = bpy.data.curves.new(name, 'FONT'); cu.body = body; cu.size = size; cu.extrude = depth; cu.bevel_depth = 0.01
    cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.space_character = spacing; cu.font = bpy.data.fonts.load('C:/Windows/Fonts/bahnschrift.ttf')
    o = bpy.data.objects.new(name, cu); bpy.context.scene.collection.objects.link(o)
    dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); bpy.data.objects.remove(o)
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); me.materials.clear(); o.location = at
    return finish(o, mat, 30)


def access_card(M):
    W, H, K = 1.72, 2.36, 0.80
    body = round_poly([(-W + K, H), (W, H), (W, -H + K), (W - K, -H), (-W, -H), (-W, H - K)], [0.10, 0.30, 0.10, 0.10, 0.30, 0.10], 6)
    slot = round_poly([(-0.44, 1.86), (0.44, 1.86), (0.44, 2.08), (-0.44, 2.08)], 0.10, 5)
    plate('kart', [body, slot], M['ak'], 0.17, 0.07)
    inner = round_poly([(-W + K + 0.06, 1.62), (W - 0.24, 1.62), (W - 0.24, -0.98), (-W + 0.24, -0.98), (-W + 0.24, 1.62 - 0.20)], 0.10, 4)
    plate('yuz', [inner, jet_plan(0.0, 0.22, 1.10)], M['koyu'], 0.22, 0.04)
    plate('isik', [[(-1.14, -0.9), (1.14, -0.9), (1.14, 1.5), (-1.14, 1.5)]], glow_radial('kartisik', (0, 0.2, 0), 0.0, 1.3, C['ic'], C['dis'], 1.05), 0.185, 0.01)
    text('yazi', 'HANGAR', 0.62, M['koyu'], (0.0, -1.36, 0.165), 0.02, 1.04)
    for k in range(4):
        x = -1.40 + k * 0.50
        plate(f'ikaz{k}', [[(x, -2.10), (x + 0.26, -2.10), (x + 0.46, -1.80), (x + 0.20, -1.80)]], M['mercan'], 0.19, 0.01)
    torus('bag', 0.36, 0.09, M['gri'], (0, 2.28, 0.0), Euler((0, DEG(64), 0)))


def power_cell(M):
    R, H = 1.10, 1.95
    for s in (1, -1):
        prof = [(0.0001, s * (H + 0.62)), (0.56, s * (H + 0.62)), (0.56, s * (H + 0.34)), (1.12, s * (H + 0.34)), (1.32, s * (H + 0.12)), (1.32, s * (H - 0.34)), (0.0001, s * (H - 0.34))]
        lathe(f'baslik{s}', prof if s < 0 else prof[::-1], M['ak'], 12, 'Y', closed=False, angle=8)
        lathe(f'bant{s}', [(1.20, s * (H - 0.22)), (1.35, s * (H - 0.22)), (1.35, s * (H - 0.02)), (1.20, s * (H - 0.02))], M['mercan'], 12, 'Y', angle=8)
    lathe('cam', [(R, -H + 0.3), (R, H - 0.3), (R - 0.05, H - 0.3), (R - 0.05, -H + 0.3)], shell('cam'), 96, 'Y')
    core = glow_radial('kor', (0, 0, 0), 0.0, 1.75, C['ic'], C['dis'], 1.05)
    lathe('kor', [(0.0001, -H + 0.3), (0.86, -H + 0.3), (0.86, H - 0.3), (0.0001, H - 0.3)], core, 64, 'Y', closed=False)
    o = plate('ucak', [jet_plan(0, 0.0, 0.92)], M['koyu'], 0.06, 0.025); o.location = (0, -0.04, 0.92)
    torus('kulp', 0.46, 0.13, M['koyu'], (0, H + 0.70, 0), Euler((0, 0, 0)), 64, 14)


# ------------------------------------------------------------------ çizim

def render3(name, tilt):
    cam = scene()
    sc = bpy.context.scene
    # yumuşak ışık: ana ışık kısık ve geniş, dolgu fazla (keskin parıltı az)
    li = [o for o in sc.objects if o.type == 'LIGHT']
    for o, (e, size) in zip(li, [(1500, 7.0), (520, 2.4), (260, 2.0), (330, 7.0), (380, 6.0)]):
        o.data.energy = e; o.data.size = size
    bg = sc.world.node_tree.nodes['Background']; bg.inputs[1].default_value = 1.15
    ROOT.rotation_euler = Euler(tilt, 'XYZ')
    frame(cam, 1.07)
    sc.cycles.transparent_max_bounces = 16
    sc.render.filepath = os.path.join(OUT, name + '.png'); bpy.ops.render.render(write_still=True)
    for o in li: o.hide_render = True
    bg.inputs[1].default_value = 0.0
    sc.cycles.samples = max(32, SPP // 3)
    sc.render.filepath = os.path.join(OUT, name + '_isik.png'); bpy.ops.render.render(write_still=True)
    print('BITTI', name)


POSE = {'jet': (key_jet, (-13, 17, 42)),
        'sade1': (lambda M: key_sade(M, 7, serit=True), (-13, 17, 42)), 'sade2': (lambda M: key_sade(M, 7), (-13, 17, 42)),
        'sade3': (lambda M: key_sade(M, 6, serit=True, gobek='koni'), (-13, 17, 42)), 'sade4': (lambda M: key_sade(M, 6, gobek='koyu'), (-13, 17, 42)),
        'delta': (key_delta, (-16, 16, 40)), 'kart': (access_card, (-8, 22, 12)), 'hucre': (power_cell, (14, -16, -22))}
for n in names:
    FACET = n.endswith('k') and n[:-1] in POSE
    reset()
    M = mats3()
    f, t = POSE[n[:-1] if FACET else n]
    f(M)
    render3(n, tuple(DEG(x) for x in t))
