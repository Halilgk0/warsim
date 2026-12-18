# Yer personeli v3 (2026-12-18): tek iskelette dört kıyafet ve ayrı el aletleri, sekiz animasyon.
#   blender --background --factory-startup --python tools/blender/personel.py -- <çıktı klasörü> [bölme düzeyi] [--onizleme]
# Kıyafetler (her biri ayrı ağ, oyun birini gösterir): 'tulum' yazlık iş tulumu ve kep; kışlık 'kaban' (dizden uzun kaban,
# kulaklı kürk şapka, atkı, eldiven, uzun konçlu çizme), 'parka' (kürk kenarlı başlıklı kapitone parka, kalın pantolon,
# tek parmaklı eldiven), 'deri' (pilot: koyun derisi ceket, yün yaka, deri uçuş başlığı ve gözlük, yün kenarlı uçuş çizmesi).
# El aletleri (ayrı ağ, ele bağlı): 'p_anahtar', 'p_kurek', 'p_raket' (iki işaret raketi), 'p_pano', 'p_canta'.
# Animasyonlar: yuru, calis (anahtarla), bekle, isin (kışın el ovuşturup ayak vurur), kurek (kar küreme), isaret (raketlerle
# işaret), tasi (alet çantasıyla yürüme), pano (panoya yazar, arada uçağa bakar). Kürek ve pano tutan öbür el her karede
# kola çözülür (ileri kinematik, ızgara araması): el sapın üstünde kalır.
# Yöntem v2 ile aynı: iskelet çizgisi + Skin + Subdivision gövde, baş ayrı küre; giysi ayrıntıları (kaban eteği, kemer, atkı,
# yaka, başlıklar) yüzeye ışın atılarak yerleşir. Kaban eteği iki uyluğa yarı yarıya bağlı (yürürken bacakla salınır).
# Renk bölgeleri köşe rengiyle, ortam gölgesi her parça için ayrı pişer (öbür kıyafetler gizli).
# v4 (2026-12-18 gece): panayır için dört sivil ('sivil_a' kasketli, 'sivil_b' fötr şapkalı paltolu adam; 'kadin_a' bereli bol
# paltolu, 'kadin_b' ponponlu örgü bereli kadın). Paltonun rengi oyunda verilir: palto köşeleri açık gri, '_tint' özniteliği 1
# (oyun bu köşeleri figürün rengiyle çarpar). İki animasyon daha: paten (buz pateni, 2 sn), sohbet (el kol hareketiyle konuşma,
# 3 sn). Her kıyafetin seyreltilmiş kopyası '<kıyafet>-lod' (uzak figürler oyunda bundan pişirilir).
# Oyun ekseni: x yan, y yukarı, z ileri (figür +z'ye bakar). Blender (X, Y, Z) = (x, -z, y).
import bpy, bmesh, math, os, sys
from mathutils import Vector, Matrix, Euler

ARGS = sys.argv[sys.argv.index('--') + 1:]
OUT = ARGS[0]
LEVEL = int(ARGS[1]) if len(ARGS) > 1 and ARGS[1].isdigit() else 1
PREVIEW = '--onizleme' in ARGS
os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.fps = 24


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


def solidify(o, t, off=-1.0):
    s = o.modifiers.new('sol', 'SOLIDIFY')
    s.thickness = t
    s.offset = off
    apply_mods(o)
    return o


# ---------------------------------------------------------------- renkler
SKIN, SKIN_D, HAIR, EYE = 0xC9946E, 0xA8745A, 0x2E241C, 0x221C18
# Yazlık iş tulumu (v2)
OVERALL, OVERALL_D, CAP, BOOT, BELT = 0x59583F, 0x4A4934, 0x3C3B2C, 0x2B2420, 0x4A3826
# Kaban: gri-zeytin yün, koyu pantolon, kahve eldiven, kiremit atkı, kürk şapka, pirinç düğme
COAT, COAT_D, TROUSER, KBOOT, GLOVE, SCARF, SCARF_D, FUR, CROWN, BRASS, KBELT = (
    0x6B6754, 0x55523F, 0x45463B, 0x26211D, 0x3B3029, 0x7E4437, 0x6A392F, 0x5F4D3D, 0x4B493B, 0xB39C5C, 0x3A2E22)
# Parka: açık haki, kürk kenar, koyu eldiven, kalın pantolon
PARKA, PARKA_D, FUR_L, MITT, PTROUSER, PBOOT = 0x7C7655, 0x625D43, 0xC4B597, 0x3A342C, 0x55543F, 0x2B2622
# Pilot: koyun derisi ceket, yün, mavi-gri uçuş pantolonu, deri başlık, gözlük
LEATHER, LEATHER_D, FLEECE, BTROUSER, FBOOT, HELMET, GOGGLE, LENS = (
    0x6E462A, 0x4B301F, 0xDDD0B5, 0x40434A, 0x3A2C22, 0x563823, 0x2A2A2A, 0x9AB2B8)
# Aletler
STEEL, WOOD, WOOD_D, PADDLE, PAPER, TOOLBOX, DARK = 0x7E8286, 0x8C6B45, 0x5E4630, 0xE2B23E, 0xEDE8DA, 0x8E3B2E, 0x2C2C2C
# Siviller: palto oyunda boyanır (açık gri köşe × figürün rengi); şapka, atkı, eldiven, ayakkabı, saç sabit
TINT_HI, TINT_LO = 0xFFFFFF, 0xD2D2D2
CIV = {
    'sivil_a': {'hem': 0.5, 'flare': (0.075, 0.06), 'hat': 'kasket', 'hat_c': 0x5C5247, 'scarf': 0x9E3B32, 'scarf_d': 0x86322B,
                'glove': 0x4A3A2E, 'shoe': 0x2E2420, 'shoe_y': 0.13, 'trouser': 0x3E3F44, 'button': 0x2A2522},
    'sivil_b': {'hem': 0.47, 'flare': (0.075, 0.06), 'hat': 'fotr', 'hat_c': 0x3B3530, 'band': 0x1F1C1A, 'scarf': 0xD6CBB2,
                'scarf_d': 0xC2B79E, 'glove': 0x2B2623, 'shoe': 0x231D19, 'shoe_y': 0.13, 'trouser': 0x45423D, 'button': 0x2A2522,
                'belt': 0x6A5A3E},
    'kadin_a': {'hem': 0.36, 'flare': (0.13, 0.11), 'hat': 'bere', 'hat_c': 0xA4343A, 'scarf': 0xE0D6C0, 'scarf_d': 0xCFC4AC,
                'glove': 0x5B4636, 'shoe': 0x3A2A22, 'shoe_y': 0.37, 'trouser': 0x3B3433, 'button': 0x3A3330, 'belt': 0xB39C5C,
                'hair': 0x5A3A24},
    'kadin_b': {'hem': 0.42, 'flare': (0.1, 0.085), 'hat': 'orgu', 'hat_c': 0x8A2F35, 'hat_c2': 0x742830, 'pompom': 0xE8E0D0,
                'scarf': 0x3F6B4E, 'scarf_d': 0x355C43, 'glove': 0xC8B79A, 'shoe': 0x2E241E, 'shoe_y': 0.33, 'trouser': 0x2E2A2C,
                'button': 0x3A3330, 'double': True, 'hair': 0x2F2620},
}

# ---------------------------------------------------------------- gövde iskelet çizgisi (A duruşu: kollar 18° açık)
BASE = {
    'kalca': ((0, 0.93, 0), (0.15, 0.1), None),
    'bel': ((0, 1.08, -0.005), (0.14, 0.095), 'kalca'),
    'gogus': ((0, 1.28, 0.0), (0.165, 0.105), 'bel'),
    'omuz_orta': ((0, 1.43, -0.01), (0.12, 0.085), 'gogus'),
    'boyun': ((0, 1.52, 0.0), (0.05, 0.05), 'omuz_orta'),
    'boyun_ust': ((0, 1.56, 0.005), (0.046, 0.046), 'boyun'),
}
for s, sd in (('L', 1), ('R', -1)):
    BASE.update({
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
GROUP = {'kalca': 'torso', 'bel': 'torso', 'gogus': 'torso', 'omuz_orta': 'torso', 'boyun': 'neck', 'boyun_ust': 'neck',
         'omuz': 'arm', 'dirsek': 'arm', 'bilek': 'arm', 'el': 'hand', 'parmak': 'hand', 'basparmak': 'hand',
         'uyluk': 'leg', 'diz': 'leg', 'bilek_ayak': 'leg', 'topuk': 'boot', 'burun': 'boot'}


def grp(n):
    return GROUP.get(n) or GROUP[n.rsplit('_', 1)[0]]


# Kıyafet başına gövde kalınlığı (yarıçap çarpanları: yan, derinlik)
OUTFITS = {
    'tulum': {},
    'kaban': {'torso': (1.12, 1.17), 'neck': (1.3, 1.3), 'arm': (1.17, 1.17), 'hand': (1.1, 1.3), 'leg': (1.06, 1.06), 'boot': (1.1, 1.14)},
    'parka': {'torso': (1.19, 1.24), 'neck': (1.35, 1.35), 'arm': (1.23, 1.23), 'hand': (1.14, 1.45), 'leg': (1.13, 1.13), 'boot': (1.12, 1.16)},
    'deri': {'torso': (1.15, 1.2), 'neck': (1.25, 1.25), 'arm': (1.17, 1.17), 'hand': (1.08, 1.2), 'leg': (1.03, 1.03), 'boot': (1.16, 1.15)},
    'sivil_a': {'torso': (1.1, 1.15), 'neck': (1.28, 1.28), 'arm': (1.14, 1.14), 'hand': (1.06, 1.2), 'leg': (1.04, 1.04), 'boot': (1.02, 1.04)},
    'sivil_b': {'torso': (1.1, 1.15), 'neck': (1.28, 1.28), 'arm': (1.14, 1.14), 'hand': (1.06, 1.2), 'leg': (1.04, 1.04), 'boot': (1.02, 1.04)},
    'kadin_a': {'torso': (1.02, 1.1), 'neck': (1.22, 1.22), 'arm': (1.08, 1.08), 'hand': (1.0, 1.12), 'leg': (0.96, 0.96), 'boot': (1.0, 1.02)},
    'kadin_b': {'torso': (1.06, 1.14), 'neck': (1.25, 1.25), 'arm': (1.12, 1.12), 'hand': (1.06, 1.25), 'leg': (0.98, 0.98), 'boot': (1.04, 1.06)},
}
# Etek (palto altı) ağırlığı: alt kenarın yüksekliği ve alt kenarın bacaklara bağlılığı
HEM = {'kaban': (0.45, 0.78), 'parka': (0.71, 0.6), 'sivil_a': (0.5, 0.76), 'sivil_b': (0.47, 0.77), 'kadin_a': (0.36, 0.72),
       'kadin_b': (0.42, 0.74)}


def body_mesh(of):
    mul = OUTFITS[of]
    names = list(BASE)
    bm = bmesh.new()
    vs = {n: bm.verts.new(P(*BASE[n][0])) for n in names}
    for n in names:
        if BASE[n][2]:
            bm.edges.new((vs[BASE[n][2]], vs[n]))
    me = bpy.data.meshes.new(f'{of}_govde')
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(f'{of}_govde', me)
    scene.collection.objects.link(ob)
    sk = ob.modifiers.new('skin', 'SKIN')
    sk.use_smooth_shade = True
    sk.branch_smoothing = 0.6
    for i, n in enumerate(names):
        r = BASE[n][1]
        k = mul.get(grp(n), (1, 1))
        me.skin_vertices[0].data[i].radius = (r[0] * k[0], r[1] * k[1])
    me.skin_vertices[0].data[names.index('kalca')].use_root = True
    sub = ob.modifiers.new('sub', 'SUBSURF')
    sub.levels = LEVEL
    apply_mods(ob)
    return ob


def ray_r(body, y, th, cz=0.0):
    """Gövdenin y yüksekliğinde th yönündeki yüzeyinin eksene (z = cz) uzaklığı (oyun ekseni). Işın içeriden dışa:
    dışarıdan atılan ışın yandaki kola çarpıyordu (kemer ve etek kolların içinden geçip kollara bağlanıyordu)."""
    d = (math.sin(th), math.cos(th))
    hit, loc, _n, _i = body.ray_cast(P(0, y, cz), P(d[0], 0, d[1]))
    if not hit:
        return None
    g = G(loc)
    return math.hypot(g[0], g[2] - cz)


def front_z(body, x, y, back=False):
    s = -1 if back else 1
    hit, loc, _n, _i = body.ray_cast(P(x, y, s * 0.7), P(0, 0, -s))
    return G(loc)[2] if hit else s * 0.1


def ring(body, y, a, b, off, seg=24, tseg=6, cz=0.0, name='halka'):
    """Gövdenin kesitini izleyen halka (kemer, atkı, yaka): kesit elipsi a (dışa), b (dikey)."""
    radii = []
    for i in range(seg):
        th = 2 * math.pi * i / seg
        r = ray_r(body, y, th, cz)
        radii.append(r if r else 0.1)
    bm = bmesh.new()
    rows = []
    for i in range(seg):
        th = 2 * math.pi * i / seg
        rr = radii[i] + off + a
        row = []
        for j in range(tseg):
            ph = 2 * math.pi * j / tseg
            rad = rr + a * math.cos(ph)
            row.append(bm.verts.new(P(math.sin(th) * rad, y + b * math.sin(ph), cz + math.cos(th) * rad)))
        rows.append(row)
    for i in range(seg):
        for j in range(tseg):
            bm.faces.new((rows[i][j], rows[(i + 1) % seg][j], rows[(i + 1) % seg][(j + 1) % tseg], rows[i][(j + 1) % tseg]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return obj_from(bm, name)


def skirt(body, y0, y1, flare_x, flare_z, seg=20, rings=4, name='etek'):
    """Belden aşağı açılan etek (kaban, parka): üst kenar gövdenin kesitinden, alt kenar açılır."""
    top = []
    for i in range(seg):
        th = 2 * math.pi * i / seg
        r = ray_r(body, y0, th)
        top.append(r if r else 0.15)
    bm = bmesh.new()
    rows = []
    for j in range(rings + 1):
        t = j / rings
        y = y0 + (y1 - y0) * t
        row = []
        for i in range(seg):
            th = 2 * math.pi * i / seg
            sx, cz = math.sin(th), math.cos(th)
            r = top[i] + 0.004
            # Etek alt kenarı yanda flare_x, önde ve arkada flare_z kadar açılır (bacaklar dışarı çıkmasın)
            grow = t ** 0.8 * (abs(sx) * flare_x + abs(cz) * flare_z)
            row.append(bm.verts.new(P(sx * (r + grow), y, cz * (r + grow) - 0.004 * t)))
        rows.append(row)
    for j in range(rings):
        for i in range(seg):
            bm.faces.new((rows[j][i], rows[j][(i + 1) % seg], rows[j + 1][(i + 1) % seg], rows[j + 1][i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = obj_from(bm, name)
    # Dış yüz dışa baksın (yukarıdan bakılınca etek içi görünmez); kalınlık içe
    me = o.data
    c = sum((v.co for v in me.vertices), Vector()) / len(me.vertices)
    out = sum(((p.center - Vector((c.x, c.y, p.center.z))).dot(p.normal) for p in me.polygons))
    if out < 0:
        for p in me.polygons:
            p.flip()
    return solidify(o, 0.012, -1.0)


def ell(c, rad, u=12, v=8, rot=None, name='e'):
    """Elipsoit (oyun ekseni): merkez c, yarıçaplar (x, y, z); rot oyun ekseninde 3×3."""
    b = bmesh.new()
    bmesh.ops.create_uvsphere(b, u_segments=u, v_segments=v, radius=1.0)
    for vv in b.verts:
        g = Vector((vv.co.x * rad[0], vv.co.z * rad[1], -vv.co.y * rad[2]))
        if rot:
            g = rot @ g
        vv.co = P(c[0] + g.x, c[1] + g.y, c[2] + g.z)
    return obj_from(b, name)


def torus(R, r, c, scale=(1, 1, 1), seg=20, tseg=8, rot=None, name='t'):
    """Simit (ekseni oyunda y): R büyük, r kesit yarıçapı."""
    bm = bmesh.new()
    rows = []
    for i in range(seg):
        th = 2 * math.pi * i / seg
        row = []
        for j in range(tseg):
            ph = 2 * math.pi * j / tseg
            rr = R + r * math.cos(ph)
            g = Vector((math.sin(th) * rr * scale[0], r * math.sin(ph) * scale[1], math.cos(th) * rr * scale[2]))
            if rot:
                g = rot @ g
            row.append(bm.verts.new(P(c[0] + g.x, c[1] + g.y, c[2] + g.z)))
        rows.append(row)
    for i in range(seg):
        for j in range(tseg):
            bm.faces.new((rows[i][j], rows[(i + 1) % seg][j], rows[(i + 1) % seg][(j + 1) % tseg], rows[i][(j + 1) % tseg]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return obj_from(bm, name)


def boxo(name, size, c, rot=0.0, bevel=0.3):
    b = bmesh.new()
    bmesh.ops.create_cube(b, size=1.0)
    bmesh.ops.transform(b, matrix=Matrix.Translation(P(*c)) @ Matrix.Rotation(rot, 4, 'X') @ Matrix.Diagonal((size[0], size[2], size[1], 1)), verts=b.verts)
    o = obj_from(b, name, smooth=False)
    if bevel:
        bv = o.modifiers.new('bev', 'BEVEL')
        bv.width = min(size) * bevel
        bv.segments = 2
        apply_mods(o)
    return o


def cut(o, keep):
    """Parçadan keep(oyun konumu) yanlış olan köşeleri sil."""
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not keep(G(v.co))], context='VERTS')
    bm.to_mesh(o.data)
    bm.free()
    return o


def tag(o, group):
    vg = o.vertex_groups.new(name=group)
    vg.add(list(range(len(o.data.vertices))), 1.0, 'REPLACE')
    return o


# ---------------------------------------------------------------- baş (her kıyafette): küre + çene, burun, göz çukuru; kulak, göz, kaş
HC = (0, 1.645, 0.01)


def head_parts(of):
    hb = bmesh.new()
    bmesh.ops.create_uvsphere(hb, u_segments=20, v_segments=14, radius=0.1)
    bmesh.ops.transform(hb, matrix=Matrix.Translation(P(*HC)) @ Matrix.Diagonal((0.82, 0.95, 1.08, 1)), verts=hb.verts)
    for v in hb.verts:
        fx, fz, fy = v.co.x, -v.co.y - HC[2], v.co.z - HC[1]
        if fy < -0.03:
            v.co.x *= 1 - min(0.25, (-fy - 0.03) * 3.2)
        if fz > 0.06 and abs(fx) < 0.022 and -0.035 < fy < 0.02:
            v.co.y -= 0.022 * (1 - abs(fx) / 0.022) * (1 - abs(fy + 0.008) / 0.028)
        if fz > 0.06 and 0.02 < abs(fx) < 0.05 and 0.008 < fy < 0.03:
            v.co.y += 0.008
    parts = [obj_from(hb, f'{of}_bas')]
    for s in (1, -1):
        parts.append(ell((s * 0.082, 1.645, 0.0), (0.0085, 0.024, 0.017), 10, 8, name=f'{of}_kulak{s}'))
        parts.append(ell((s * 0.031, 1.657, 0.092), (0.0095, 0.0085, 0.006), 8, 6, name=f'{of}_goz{s}'))
        parts.append(boxo(f'{of}_kas{s}', (0.03, 0.006, 0.008), (s * 0.031, 1.674, 0.095), 0.0, bevel=0))
    return parts


# ---------------------------------------------------------------- kıyafetler
def outfit(of):
    body = body_mesh(of)
    parts = []    # (nesne, renk ya da None: bölge kuralı)
    heads = head_parts(of)
    if of == 'tulum':
        # Yumuşak tepeli iş kepi ve siper; yaka, göğüs cepleri, kemer ve toka
        cap = ell((0, 1.672, 0.0), (0.0915, 0.0645, 0.104), 20, 10, name=f'{of}_kep')
        cut(cap, lambda g: g[1] >= 1.668)
        heads.append(solidify(cap, 0.008, 1.0))
        vb = bmesh.new()
        bmesh.ops.create_circle(vb, cap_ends=True, segments=16, radius=0.07)
        for v in vb.verts:
            if v.co.y > 0:
                v.co.y *= 0.15
        bmesh.ops.transform(vb, matrix=Matrix.Translation(P(0, 1.676, 0.085)) @ Matrix.Rotation(math.radians(-12), 4, 'X') @ Matrix.Diagonal((1.0, 0.75, 1, 1)), verts=vb.verts)
        heads.append(solidify(obj_from(vb, f'{of}_siper'), 0.006, 0.0))
        for s in (1, -1):
            parts.append((boxo(f'{of}_yaka{s}', (0.07, 0.05, 0.012), (s * 0.04, 1.47, 0.085), math.radians(25)), OVERALL_D))
            parts.append((boxo(f'{of}_cep{s}', (0.09, 0.1, 0.012), (s * 0.075, 1.31, front_z(body, s * 0.075, 1.31) + 0.002)), OVERALL_D))
        parts.append((ring(body, 1.03, 0.006, 0.025, 0.002, name=f'{of}_kemer'), BELT))
        parts.append((boxo(f'{of}_toka', (0.045, 0.04, 0.012), (0, 1.03, front_z(body, 0, 1.03) + 0.012)), 0x8A8476))
        cols = {'kep': CAP, 'siper': CAP}
    elif of == 'kaban':
        # Dizden uzun kaban: etek, kemer ve toka, iki sıra pirinç düğme, kalkık yaka; atkı; kulaklı kürk şapka
        parts.append((tag(skirt(body, 1.0, 0.45, 0.075, 0.06, name=f'{of}_etek'), 'etek'), COAT))
        parts.append((ring(body, 1.04, 0.006, 0.026, 0.004, name=f'{of}_kemer'), KBELT))
        parts.append((boxo(f'{of}_toka', (0.05, 0.045, 0.012), (0, 1.04, front_z(body, 0, 1.04) + 0.016)), BRASS))
        for x in (-0.047, 0.047):
            for y in (1.13, 1.24, 1.35):
                parts.append((ell((x, y, front_z(body, x, y) + 0.003), (0.011, 0.011, 0.006), 8, 6, name=f'{of}_dugme'), BRASS))
        for s in (1, -1):
            parts.append((boxo(f'{of}_yaka{s}', (0.09, 0.075, 0.014), (s * 0.058, 1.455, front_z(body, s * 0.058, 1.45) + 0.004), math.radians(32)), COAT_D))
        parts.append((ring(body, 1.5, 0.013, 0.02, 0.003, name=f'{of}_atki'), SCARF))
        parts.append((boxo(f'{of}_atki_uc', (0.048, 0.12, 0.013), (0.055, 1.415, front_z(body, 0.055, 1.415) + 0.01), math.radians(-6)), SCARF_D))
        crown = ell((0, 1.712, -0.006), (0.108, 0.088, 0.116), 20, 12, name=f'{of}_tepe')
        heads.append(cut(crown, lambda g: g[1] >= 1.684))
        heads.append(torus(0.1, 0.027, (0, 1.69, -0.006), (0.94, 1.0, 1.0), 22, 8, name=f'{of}_kurk'))
        for s in (1, -1):
            heads.append(ell((s * 0.1, 1.63, -0.014), (0.024, 0.07, 0.058), 12, 8, name=f'{of}_kulaklik{s}'))
        heads.append(ell((0, 1.64, -0.095), (0.08, 0.05, 0.026), 12, 8, name=f'{of}_ense'))
        heads.append(ell((0, 1.742, 0.094), (0.08, 0.04, 0.018), 12, 8, Matrix.Rotation(math.radians(-25), 3, 'X'), name=f'{of}_alin'))
        cols = {'tepe': CROWN, 'kurk': FUR, 'kulaklik': FUR, 'ense': FUR, 'alin': FUR}
    elif of == 'parka':
        # Kalçayı örten kapitone parka: kısa etek, göğüs cepleri; kürk kenarlı başlık
        parts.append((tag(skirt(body, 1.0, 0.71, 0.03, 0.03, rings=2, name=f'{of}_etek'), 'etek'), PARKA))
        for s in (1, -1):
            parts.append((boxo(f'{of}_cep{s}', (0.09, 0.095, 0.016), (s * 0.078, 1.29, front_z(body, s * 0.078, 1.29) + 0.004)), PARKA_D))
        parts.append((ring(body, 0.995, 0.007, 0.02, 0.012, name=f'{of}_bel'), PARKA_D))
        hood = ell((0, 1.655, -0.014), (0.122, 0.135, 0.128), 22, 14, name=f'{of}_baslik')
        cz = -0.014

        def keep_hood(g):
            d = Vector((g[0], g[1] - 1.655, g[2] - cz))
            return d.normalized().z < 0.52 and g[1] > 1.5
        heads.append(solidify(cut(hood, keep_hood), 0.012, -1.0))
        heads.append(torus(0.104, 0.027, (0, 1.655, cz + 0.128 * 0.54), (0.95, 1.0, 1.06), 20, 8,
                           Matrix.Rotation(math.radians(90), 3, 'X'), name=f'{of}_kurk'))
        cols = {'baslik': PARKA, 'kurk': FUR_L}
    elif of in CIV:
        # Sivil palto (rengi oyunda): etek, kalkık yaka, düğmeler, isteğe bağlı kemer; atkı ve sarkan ucu; şapka; kadında saç
        cv = CIV[of]
        woman = of.startswith('kadin')
        fx, fz = cv['flare']
        parts.append((tag(skirt(body, 1.0, cv['hem'], fx, fz, seg=24 if woman else 20, rings=5 if woman else 4, name=f'{of}_etek'), 'etek'), TINT_HI))
        for s in (1, -1):
            parts.append((boxo(f'{of}_yaka{s}', (0.085, 0.07, 0.013), (s * 0.056, 1.452, front_z(body, s * 0.056, 1.45) + 0.004), math.radians(30)), TINT_LO))
        if cv.get('belt'):
            parts.append((ring(body, 1.04, 0.006, 0.024, 0.004, name=f'{of}_kemer'), TINT_LO))
            parts.append((boxo(f'{of}_toka', (0.04, 0.036, 0.011), (0, 1.04, front_z(body, 0, 1.04) + 0.014)), cv['belt']))
        for x in ((-0.045, 0.045) if cv.get('double') else (0.0,)):
            for y in (1.13, 1.24, 1.35):
                parts.append((ell((x, y, front_z(body, x, y) + 0.003), (0.01, 0.01, 0.006), 8, 6, name=f'{of}_dugme'), cv['button']))
        parts.append((ring(body, 1.5, 0.013, 0.02, 0.003, name=f'{of}_atki'), cv['scarf']))
        parts.append((boxo(f'{of}_atki_uc', (0.046, 0.13, 0.012), (0.05, 1.41, front_z(body, 0.05, 1.41) + 0.01), math.radians(-6)), cv['scarf_d']))
        hat = cv['hat']
        if hat == 'kasket':
            # Yassı kasket: alçak yumuşak tepe öne doğru, kısa siper
            capo = ell((0, 1.683, 0.008), (0.097, 0.052, 0.114), 20, 10, name=f'{of}_sapka')
            cut(capo, lambda g: g[1] >= 1.675)
            heads.append(solidify(capo, 0.008, 1.0))
            vb = bmesh.new()
            bmesh.ops.create_circle(vb, cap_ends=True, segments=16, radius=0.066)
            for v in vb.verts:
                if v.co.y > 0:
                    v.co.y *= 0.12
            bmesh.ops.transform(vb, matrix=Matrix.Translation(P(0, 1.68, 0.094)) @ Matrix.Rotation(math.radians(-8), 4, 'X') @ Matrix.Diagonal((1.0, 0.7, 1, 1)), verts=vb.verts)
            heads.append(solidify(obj_from(vb, f'{of}_siper'), 0.006, 0.0))
            cols = {'sapka': cv['hat_c'], 'siper': cv['hat_c']}
        elif hat == 'fotr':
            # Fötr: dik yanlı tepe, üstte boyuna çukur, geniş kenar ve koyu bant
            crown = ell((0, 1.7, -0.004), (0.088, 0.085, 0.1), 20, 12, name=f'{of}_sapka')
            for v in crown.data.vertices:
                g = G(v.co)
                if g[1] > 1.765 and abs(g[0]) < 0.035:
                    v.co.z -= 0.014 * (1 - abs(g[0]) / 0.035)
            heads.append(cut(crown, lambda g: g[1] >= 1.69))
            heads.append(torus(0.106, 0.017, (0, 1.69, -0.004), (1.0, 0.22, 1.1), 24, 6, name=f'{of}_kenar'))
            heads.append(torus(0.089, 0.009, (0, 1.703, -0.004), (0.99, 1.0, 1.13), 22, 5, name=f'{of}_bant'))
            cols = {'sapka': cv['hat_c'], 'kenar': cv['hat_c'], 'bant': cv['band']}
        elif hat == 'bere':
            # Yana yatık bere ve tepesindeki küçük sap
            tilt = Matrix.Rotation(math.radians(-12), 3, 'Z')
            heads.append(ell((0.012, 1.738, -0.012), (0.112, 0.036, 0.12), 20, 10, tilt, name=f'{of}_sapka'))
            heads.append(ell((0.016, 1.774, -0.012), (0.01, 0.012, 0.01), 6, 4, name=f'{of}_sap'))
            cols = {'sapka': cv['hat_c'], 'sap': cv['hat_c']}
        else:
            # Örgü bere: başı saran kubbe, alnı açık kıvrık kenar (önde yüksek), ponpon
            tilt = Matrix.Rotation(math.radians(-14), 3, 'X')
            ho = ell((0, 1.69, -0.006), (0.1, 0.098, 0.11), 20, 12, name=f'{of}_sapka')
            heads.append(cut(ho, lambda g: g[1] >= 1.664 + 0.249 * (g[2] + 0.006)))
            heads.append(torus(0.099, 0.017, (0, 1.672, -0.006), (0.96, 1.0, 1.08), 22, 8, tilt, name=f'{of}_kivrim'))
            heads.append(ell((0, 1.795, -0.01), (0.034, 0.032, 0.034), 10, 8, name=f'{of}_ponpon'))
            cols = {'sapka': cv['hat_c'], 'kivrim': cv['hat_c2'], 'ponpon': cv['pompom']}
        if woman:
            # Omza inen saç: başın arkasında ve yanlarında kabuk (yüz açık)
            hair = ell((0, 1.625, -0.022), (0.098, 0.105, 0.1), 18, 12, name=f'{of}_sac')
            heads.append(cut(hair, lambda g: g[2] < 0.035 and g[1] > 1.52))
            cols['sac'] = cv['hair']
    else:
        # Pilot: koyun derisi ceket (yün yaka, bel bandı), deri uçuş başlığı ve alında gözlük
        parts.append((ring(body, 1.475, 0.024, 0.028, 0.0, name=f'{of}_yaka'), FLEECE))
        dome = ell((0, 1.652, 0.004), (0.091, 0.11, 0.104), 20, 12, name=f'{of}_baslik')

        def keep_helmet(g):
            d = Vector((g[0], g[1] - 1.652, g[2] - 0.004))
            return g[1] > 1.585 and not (d.normalized().z > 0.5 and d.y < 0.05)
        heads.append(solidify(cut(dome, keep_helmet), 0.008, -1.0))
        for s in (1, -1):
            tilt = Matrix.Rotation(math.radians(-55), 3, 'X')
            heads.append(ell((s * 0.034, 1.716, 0.087), (0.026, 0.012, 0.026), 12, 6, tilt, name=f'{of}_gozluk{s}'))
            heads.append(ell((s * 0.034, 1.722, 0.093), (0.019, 0.006, 0.019), 10, 6, tilt, name=f'{of}_cam{s}'))
        heads.append(torus(0.093, 0.0065, (0, 1.703, 0.0), (0.9, 1.0, 1.0), 20, 5, Matrix.Rotation(math.radians(-14), 3, 'X'), name=f'{of}_kayis'))
        cols = {'baslik': HELMET, 'gozluk': GOGGLE, 'cam': LENS, 'kayis': GOGGLE}
    for h in heads:
        tag(h, 'kafa')
    # Gövdeye takılı parçalar (kemer, atkı, yaka, düğme, cep) yalnız omurgaya bağlı: kola yakın düşen köşe kolla oynamasın
    for o, _c in parts:
        if not o.vertex_groups.get('etek'):
            tag(o, 'govde')
    hair_c = CIV.get(of, {}).get('hair', HAIR)
    base_cols = {'bas': SKIN, 'kulak': SKIN_D, 'goz': EYE, 'kas': hair_c}
    # Renk: parça adından ya da gövdede bölgeden. '_tint' (köşe başına): paltonun köşeleri 1, oyun onları figürün rengiyle çarpar
    allp = [(body, None)] + parts + [(h, None) for h in heads]
    for o, fixed in allp:
        m = o.data
        ca = m.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER')
        short = o.name[len(of) + 1:] if o.name.startswith(of + '_') else o.name
        key = next((k for k in list(cols) + list(base_cols) if short.startswith(k)), None)
        tv = [0.0] * len(m.vertices)
        for poly in m.polygons:
            for li in poly.loop_indices:
                vi = m.loops[li].vertex_index
                gx, gy, gz = G(m.vertices[vi].co)
                if fixed is not None:
                    c = fixed
                    if of == 'parka' and short.startswith('etek') and gy < 0.74:
                        c = PARKA_D
                elif key in cols:
                    c = cols[key]
                elif key in base_cols:
                    c = base_cols[key]
                    if key == 'bas' and gy > 1.66 and gz < 0.06:
                        c = hair_c
                else:
                    c = region(of, gx, gy, gz)
                ca.data[li].color = (*hexcol(c), 1.0)
                if c in (TINT_HI, TINT_LO):
                    tv[vi] = 1.0
        m.color_attributes.active_color = ca
        ta = m.attributes.new('_tint', 'FLOAT', 'POINT')
        ta.data.foreach_set('value', tv)
    ctx_obj(body)
    for o, _ in allp:
        o.select_set(True)
    bpy.context.view_layer.objects.active = body
    bpy.ops.object.join()
    fig = bpy.context.view_layer.objects.active
    fig.name = of
    fig.data.name = of
    print('KIYAFET', of, 'ucgen', sum(len(p.vertices) - 2 for p in fig.data.polygons))
    return fig


def region(of, gx, gy, gz):
    ax = abs(gx)
    hand = ax > 0.262 and gy < 0.905
    cuff = ax > 0.24 and 0.9 <= gy < 0.975
    if of in CIV:
        cv = CIV[of]
        if hand:
            return cv['glove']
        if gy < cv['shoe_y']:
            return cv['shoe']
        if gy > 1.49:
            return SKIN if gy > 1.545 else TINT_LO
        if cuff:
            return TINT_LO
        if gy < 0.98 and ax < 0.22:
            return cv['trouser']
        return TINT_HI
    if of == 'tulum':
        if gy < 0.13:
            return BOOT
        if hand or gy > 1.5:
            return SKIN
        if 0.42 < gy < 0.56 and gz > 0.0:
            return OVERALL_D
        return OVERALL
    if of == 'kaban':
        if hand:
            return GLOVE
        if gy < 0.37:
            return KBOOT
        if gy > 1.49:
            return SKIN if gy > 1.545 else COAT_D
        if cuff:
            return COAT_D
        if gy < 0.98 and ax < 0.22:
            return TROUSER
        return COAT
    if of == 'parka':
        if hand:
            return MITT
        if gy < 0.3:
            return PBOOT
        if gy > 1.5:
            return SKIN if gy > 1.55 else PARKA_D
        if cuff:
            return PARKA_D
        if gy < 0.98 and ax < 0.22:
            return PTROUSER
        return PARKA
    # deri
    if hand:
        return LEATHER_D
    if gy < 0.3:
        return FBOOT
    if gy < 0.355:
        return FLEECE
    if gy > 1.5:
        return SKIN
    if cuff or (0.93 < gy < 1.0 and ax < 0.22):
        return LEATHER_D
    if gy < 0.93:
        return BTROUSER
    return LEATHER


FIGS = {of: outfit(of) for of in OUTFITS}

# ---------------------------------------------------------------- iskelet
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

# Kıyafetler: otomatik deri ağırlıkları; baş parçaları tam başa, etek kalçaya ve iki uyluğa
bpy.ops.object.select_all(action='DESELECT')
for f in FIGS.values():
    f.select_set(True)
arm.select_set(True)
bpy.context.view_layer.objects.active = arm
bpy.ops.object.parent_set(type='ARMATURE_AUTO')
DEFORM = [b.name for b in arm_data.bones if b.use_deform]


def set_only(o, vi, weights):
    for vg in o.vertex_groups:
        if vg.name in DEFORM:
            vg.remove([vi])
    for bn, w in weights.items():
        if w > 1e-4:
            o.vertex_groups[bn].add([vi], w, 'REPLACE')


def bone_mid(bn):
    b = arm_data.bones[bn]
    return (b.head_local + b.tail_local) * 0.5


SPINE = [('kalca', 1.0), ('bel', 1.18), ('gogus', 1.36), ('boyun', 1.75)]


def torso_w(gy):
    if gy <= SPINE[0][1]:
        return {SPINE[0][0]: 1.0}
    for (a, ya), (b, yb) in zip(SPINE, SPINE[1:]):
        if gy <= yb:
            t = (gy - ya) / (yb - ya)
            return {a: 1 - t, b: t}
    return {SPINE[-1][0]: 1.0}


for of, f in FIGS.items():
    me = f.data
    for v in me.vertices:
        gnames = {f.vertex_groups[g.group].name: g.weight for g in v.groups}
        gx, gy, gz = G(v.co)
        if 'kafa' in gnames:
            set_only(f, v.index, {'bas': 1.0})
        elif 'govde' in gnames:
            set_only(f, v.index, torso_w(gy))
        elif 'etek' in gnames:
            y0, (y1, hold) = 1.0, HEM[of]
            t = min(1.0, max(0.0, (y0 - gy) / (y0 - y1)))
            sx = max(-1.0, min(1.0, gx / 0.13))
            leg = t * hold
            set_only(f, v.index, {'kalca': 1 - leg, 'uyluk_L': leg * (0.5 + 0.5 * sx), 'uyluk_R': leg * (0.5 - 0.5 * sx)})
        elif sum(w for n, w in gnames.items() if n in DEFORM) < 1e-3:
            # Isı ağırlığının bulamadığı köşe: en yakın kemiğe
            best = min(DEFORM, key=lambda bn: (bone_mid(bn) - v.co).length)
            set_only(f, v.index, {best: 1.0})
    for nm in ('kafa', 'etek', 'govde'):
        if f.vertex_groups.get(nm):
            f.vertex_groups.remove(f.vertex_groups[nm])

# ---------------------------------------------------------------- ileri kinematik (aletler pozda tasarlanır, öbür el sapa çözülür)
BN = [b.name for b in arm_data.bones]
REST = {n: arm_data.bones[n].matrix_local.copy() for n in BN}
PAR = {n: (arm_data.bones[n].parent.name if arm_data.bones[n].parent else None) for n in BN}
REL = {n: (REST[PAR[n]].inverted() @ REST[n]) if PAR[n] else REST[n].copy() for n in BN}
LEN = {n: arm_data.bones[n].length for n in BN}


def fk(basis):
    M = {}
    for n in BN:
        base = (M[PAR[n]] @ REL[n]) if PAR[n] else REL[n]
        b = basis.get(n)
        M[n] = base @ b if b is not None else base
    return M


def tail(M, n):
    return M[n] @ Vector((0, LEN[n], 0))


def palm(M, s):
    return M[f'el_{s}'] @ Vector((0, LEN[f'el_{s}'] * 0.42, 0))


REST_M = fk({})


def rot_basis(e):
    return Euler(e, 'XYZ').to_matrix().to_4x4()


# Eksen işaretleri: pitch + uzvu öne (ayakta burnu aşağı), twist + merkezde sola döner / uzuvda dışa, abd + uzvu dışa
# (merkezde sola yatar); omuz kemiğinde shrug + yukarı
SX, SY, SZ, SHRUG = {}, {}, {}, {}
for n in BN:
    side = 1 if n.endswith('_L') else (-1 if n.endswith('_R') else 0)
    t0 = tail(REST_M, n)
    d = []
    for ax in range(3):
        e = [0.0, 0.0, 0.0]
        e[ax] = math.radians(20)
        d.append(tail(fk({n: rot_basis(e)}), n) - t0)
    if n.startswith('ayak'):
        SX[n] = 1 if d[0].z < 0 else -1
    else:
        SX[n] = 1 if d[0].y < 0 else -1
    e = [0.0, math.radians(20), 0.0]
    M = fk({n: rot_basis(e)})
    fwd = M[n].to_3x3() @ (REST[n].to_3x3().inverted() @ Vector((0, -1, 0)))
    SY[n] = (1 if fwd.x > 0 else -1) if side >= 0 else (1 if fwd.x < 0 else -1)
    SZ[n] = (1 if d[2].x > 0 else -1) if side >= 0 else (1 if d[2].x < 0 else -1)
    if n.startswith('omuz'):
        ax = 0 if abs(d[0].z) > abs(d[2].z) else 2
        SHRUG[n] = (ax, 1 if d[ax].z > 0 else -1)
print('ISARET', {n: (SX[n], SY[n], SZ[n]) for n in BN if n in ('kalca', 'bel', 'bas', 'kol_L', 'kol_R', 'onkol_L', 'uyluk_L', 'ayak_L')}, SHRUG)


def basis_of(spec):
    """spec: kemik → (pitch, twist, abd) derece; 'omuz_X': shrug derece; 'kalca_loc': (yan, yukarı, ileri) m."""
    out = {}
    for n, v in spec.items():
        if n == 'kalca_loc':
            continue
        if n.startswith('omuz_'):
            ax, sg = SHRUG[n]
            e = [0.0, 0.0, 0.0]
            e[ax] = math.radians(sg * v)
            out[n] = rot_basis(e)
            continue
        p, t, a = (v + (0, 0))[:3] if isinstance(v, tuple) else (v, 0, 0)
        out[n] = rot_basis((math.radians(SX[n] * p), math.radians(SY[n] * t), math.radians(SZ[n] * a)))
    if 'kalca_loc' in spec:
        lx, ly, lz = spec['kalca_loc']
        out['kalca'] = Matrix.Translation(Vector((lx, ly, lz))) @ out.get('kalca', Matrix.Identity(4))
    return out


def euler_of(n, v):
    if n.startswith('omuz_'):
        ax, sg = SHRUG[n]
        e = [0.0, 0.0, 0.0]
        e[ax] = math.radians(sg * v)
        return tuple(e)
    p, t, a = (tuple(v) + (0, 0))[:3] if isinstance(v, tuple) else (v, 0, 0)
    return (math.radians(SX[n] * p), math.radians(SY[n] * t), math.radians(SZ[n] * a))


def solve_arm(spec, s, target, start=None, span=None):
    """Kolu (kol: pitch, abd; önkol: pitch) avuç hedefe gelecek biçimde ara. Dirsek gövdeye girmez, omzun en az 16 cm
    altında ve yana fazla açılmaz (yoksa çözüm dirseği omuz hizasına kaldırıyordu)."""
    kk, ok = f'kol_{s}', f'onkol_{s}'
    tw = spec.get(kk, (0, 0, 0))[1] if isinstance(spec.get(kk), tuple) else 0

    def ev(kp, ka, op):
        sp = dict(spec)
        sp[kk] = (kp, tw, ka)
        sp[ok] = (op, 0, 0)
        M = fk(basis_of(sp))
        err = (palm(M, s) - target).length
        e = M[ok].translation
        g = G(e)
        gt = G((e + palm(M, s)) * 0.5)
        pen = max(0.0, e.z - (M[kk].translation.z - 0.12)) * 2.0 + max(0.0, abs(e.x - M['gogus'].translation.x) - 0.3)
        for q in (g, gt):
            if abs(q[0]) < 0.16 and 0.9 < q[1] < 1.5 and -0.13 < q[2] < 0.13:
                pen += 0.3
        return err + pen + 0.0002 * (abs(ka) + max(0, -kp) + max(0, op - 125)) / 10
    best = None
    if start is None:
        grid = [(kp, ka, op) for kp in range(-45, 166, 15) for ka in range(-60, 121, 15) for op in range(0, 151, 15)]
        best = min(grid, key=lambda q: ev(*q))
        steps = [(15, 5), (5, 1)]
    else:
        best = start
        steps = [(span or 12, 4), (4, 1)]
    for rng_, st in steps:
        cands = [(best[0] + a, best[1] + b, best[2] + c) for a in range(-rng_, rng_ + 1, st) for b in range(-rng_, rng_ + 1, st) for c in range(-rng_, rng_ + 1, st)]
        best = min(cands, key=lambda q: ev(*q))
    return best, ev(*best)


def solve_wrist(spec, s, prop_rest_pt, target):
    """Bilek (el: pitch, twist, abd): aletin bir noktası (dinlenme ekseninde) hedefe yaklaşsın."""
    n = f'el_{s}'

    def ev(p, t, a):
        sp = dict(spec)
        sp[n] = (p, t, a)
        M = fk(basis_of(sp))
        q = M[n] @ REST[n].inverted() @ prop_rest_pt
        return (q - target).length + 0.0001 * (abs(p) + abs(t) + abs(a)) / 10
    best = min(((p, t, a) for p in range(-60, 61, 15) for t in range(-90, 91, 15) for a in range(-45, 46, 15)), key=lambda q: ev(*q))
    for rng_, st in ((15, 5), (5, 1)):
        cands = [(best[0] + a, best[1] + b, best[2] + c) for a in range(-rng_, rng_ + 1, st) for b in range(-rng_, rng_ + 1, st) for c in range(-rng_, rng_ + 1, st)]
        best = min(cands, key=lambda q: ev(*q))
    return best, ev(*best)


def to_rest(M, n, pts):
    """Pozdaki (dünya) noktaları kemiğin dinlenme eksenine: tam o kemiğe bağlı parça bu pozda bu noktalara gelir."""
    T = REST[n] @ M[n].inverted()
    return [T @ p for p in pts]


# ---------------------------------------------------------------- aletler (Blender ekseninde, pozda kurulur, dinlenmeye taşınır)
def bm_obj(name, build, color_fn):
    bm = bmesh.new()
    build(bm)
    o = obj_from(bm, name, smooth=False)
    m = o.data
    ca = m.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER')
    for poly in m.polygons:
        c = color_fn(poly)
        for li in poly.loop_indices:
            ca.data[li].color = (*hexcol(c), 1.0)
    m.color_attributes.active_color = ca
    return o


def add_box(bm, center, ax_u, ax_v, ax_w, su, sv, sw, tagc):
    """Yönlü kutu: merkez ve üç eksen (Blender), yarım boylar."""
    vs = []
    for i in (-1, 1):
        for j in (-1, 1):
            for k in (-1, 1):
                vs.append(bm.verts.new(center + ax_u * su * i + ax_v * sv * j + ax_w * sw * k))
    f = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    out = []
    for q in f:
        face = bm.faces.new([vs[i] for i in q])
        face.material_index = tagc
        out.append(face)
    return out


def add_cyl(bm, a, b, r, seg, tagc, r2=None):
    d = b - a
    L = d.length
    res = bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r if r2 is None else r2, depth=L)
    q = Vector((0, 0, 1)).rotation_difference(d.normalized())
    bmesh.ops.transform(bm, matrix=Matrix.Translation((a + b) * 0.5) @ q.to_matrix().to_4x4(), verts=res['verts'])
    for f in {f for v in res['verts'] for f in v.link_faces}:
        f.material_index = tagc


def ortho(u, hint):
    v = hint - u * hint.dot(u)
    return v.normalized()


def make_prop(name, bone, M, build, palette):
    """build(bm): pozda (dünya) kurar, malzeme sırası renk listesi. Sonra kemiğin dinlenme eksenine taşınır."""
    o = bm_obj(name, build, lambda p: palette[p.material_index])
    T = REST[bone] @ M[bone].inverted()
    o.data.transform(T)
    vg = o.vertex_groups.new(name=bone)
    vg.add(list(range(len(o.data.vertices))), 1.0, 'REPLACE')
    o.parent = arm
    mod = o.modifiers.new('arm', 'ARMATURE')
    mod.object = arm
    for p in o.data.polygons:
        p.use_smooth = False
    print('ALET', name, 'ucgen', sum(len(p.vertices) - 2 for p in o.data.polygons))
    return o


# ---------------------------------------------------------------- pozlar ve animasyonlar
FR = {}   # animasyon adı → {kare: spec}
PROP_SPECS = {}


def lerp_spec(a, b, t):
    out = {}
    for k in set(a) | set(b):
        va, vb = a.get(k), b.get(k)
        if k == 'kalca_loc' or isinstance(va, tuple) or isinstance(vb, tuple):
            ta = va if va is not None else ((0, 0, 0) if k == 'kalca_loc' else (0, 0, 0))
            tb = vb if vb is not None else ((0, 0, 0) if k == 'kalca_loc' else (0, 0, 0))
            ta = (ta + (0, 0))[:3] if not isinstance(ta, (int, float)) else (ta, 0, 0)
            tb = (tb + (0, 0))[:3] if not isinstance(tb, (int, float)) else (tb, 0, 0)
            out[k] = tuple(x + (y - x) * t for x, y in zip(ta, tb))
        else:
            out[k] = (va or 0) + ((vb or 0) - (va or 0)) * t
    return out


def keys_loop(poses, n_frames, step):
    """poses: [(t 0..1, spec)] döngü; t sırayla. Yumuşak geçişle her step karede bir örnek."""
    fr = {}
    for f in range(1, n_frames + 1, step):
        t = (f - 1) / (n_frames - 1)
        for i in range(len(poses)):
            t0, s0 = poses[i]
            t1, s1 = poses[(i + 1) % len(poses)]
            if i == len(poses) - 1:
                t1 += 1.0
            if t0 <= t <= t1 or (i == len(poses) - 1 and t >= t0):
                u = (t - t0) / max(1e-6, t1 - t0)
                u = u * u * (3 - 2 * u)
                fr[f] = lerp_spec(s0, s1, u)
                break
    return fr


# Yürüyüş (1 sn, iki adım): v2 ile aynı; baş artık sağa sola çevrilir (eskiden yana yatıyordu)
def walk_spec(ph, carry=False):
    a = math.sin(ph)
    knL = 6 + 34 * max(0.0, math.sin(ph + 2.2)) ** 1.5
    knR = 6 + 34 * max(0.0, math.sin(ph + 2.2 + math.pi)) ** 1.5
    sp = {
        'uyluk_L': (24 * a, 0, 1), 'uyluk_R': (-24 * a, 0, 1),
        'baldir_L': (-knL,), 'baldir_R': (-knR,),
        'ayak_L': (8 * math.sin(ph + 1.2),), 'ayak_R': (8 * math.sin(ph + 1.2 + math.pi),),
        'kol_L': (-16 * a, 0, 7), 'kol_R': (16 * a, 0, 7),
        'onkol_L': (14 + 6 * max(0, -a),), 'onkol_R': (14 + 6 * max(0, a),),
        'kalca_loc': (0, -0.018 * abs(math.cos(ph)), 0),
        'bel': (3, 4 * a, 0), 'gogus': (0, -6 * a, 0), 'bas': (0, 2 * a, 0),
    }
    if carry:
        # Sağ elde ağır alet çantası: sağ kol aşağıda, dışa açık, az salınır; gövde sola yaslanır
        sp['kol_R'] = (3 * a, 0, 11)
        sp['onkol_R'] = (6,)
        sp['el_R'] = (0, 0, 0)
        sp['gogus'] = (0, -5 * a, 4)
        sp['bel'] = (2, 3 * a, 3)
        sp['kol_L'] = (-20 * a, 0, 14)
    return sp


FR['yuru'] = {f: walk_spec((f - 1) / 24 * 2 * math.pi) for f in range(1, 26, 3)}
FR['tasi'] = {f: walk_spec((f - 1) / 24 * 2 * math.pi, True) for f in range(1, 26, 3)}

# Çalışma (2 sn): eğilmiş, sağ elle anahtar çevirir (v2)
FR['calis'] = {}
for f in range(1, 50, 4):
    a = math.sin((f - 1) / 48 * 2 * math.pi)
    FR['calis'][f] = {
        'bel': (12,), 'gogus': (14, 0, 3 * a), 'bas': (-18, 6 * a, 0),
        'kol_R': (70, 0, 10), 'onkol_R': (30 + 22 * a,), 'el_R': (0, 0, 25 * a),
        'kol_L': (25, 0, 12), 'onkol_L': (45,), 'el_L': (10,),
        'uyluk_L': (22,), 'baldir_L': (-26,), 'ayak_L': (4,),
        'uyluk_R': (-6,), 'baldir_R': (-8,), 'ayak_R': (-2,),
        'kalca_loc': (0, -0.03, 0),
    }

# Bekleme (4 sn): ağırlık sağ ayakta, sol diz hafif bükük, nefes, baş sağa sola bakar
FR['bekle'] = {}
for f in range(1, 98, 8):
    ph = (f - 1) / 96 * 2 * math.pi
    a = math.sin(ph)
    FR['bekle'][f] = {
        'kalca': (0, 0, -3), 'bel': (0, 0, 2), 'gogus': (1.5 + 1.5 * a,), 'bas': (0, 28 * a, -2),
        'kol_L': (2, 0, -3), 'kol_R': (-2, 0, -3), 'onkol_L': (12,), 'onkol_R': (14,),
        'uyluk_L': (4, 0, 3), 'baldir_L': (-10,), 'uyluk_R': (-1, 0, 2), 'baldir_R': (-2,),
        'kalca_loc': (0.012, 0, 0),
    }

# Isınma (2,5 sn; kış): eller göğüs önünde ovuşur, omuzlar kalkık, ayaklar sırayla yere vurur
FR['isin'] = {}
isin_base = {'gogus': (8,), 'bel': (3,), 'bas': (10, 0, 0), 'omuz_L': 7, 'omuz_R': 7}
iL = iR = None
for f in range(1, 62, 3):
    ph = (f - 1) / 60 * 2 * math.pi
    up = 0.028 * math.sin(4 * ph)
    lift_L = max(0.0, math.sin(ph)) ** 2
    lift_R = max(0.0, -math.sin(ph)) ** 2
    sp = dict(isin_base)
    sp.update({'uyluk_L': (16 * lift_L, 0, 2), 'baldir_L': (-28 * lift_L,), 'uyluk_R': (16 * lift_R, 0, 2), 'baldir_R': (-28 * lift_R,),
               'kalca': (0, 0, 2.5 * math.sin(ph)), 'bas': (10, 6 * math.sin(ph * 0.5 + 0.4), 0),
               'el_L': (15, 0, 0), 'el_R': (15, 0, 0)})
    M0 = fk(basis_of(sp))
    chest = G(M0['gogus'].translation)
    tL = P(0.028, 1.1 + up, chest[2] + 0.27)
    tR = P(-0.028, 1.1 - up, chest[2] + 0.27)
    iL, eL = solve_arm(sp, 'L', tL, iL)
    sp['kol_L'] = (iL[0], 0, iL[1])
    sp['onkol_L'] = (iL[2],)
    iR, eR = solve_arm(sp, 'R', tR, iR)
    sp['kol_R'] = (iR[0], 0, iR[1])
    sp['onkol_R'] = (iR[2],)
    FR['isin'][f] = sp
print('ISIN el hatası', round(eL, 3), round(eR, 3))

# Kar küreme (2,4 sn): eğil, küreği karın içine it, kaldır, sağa dönüp at, dön. Sağ el sapın tutamağında, sol el sapta.
K_POSES = [
    # (t, gövde ve bacaklar, sağ avuç hedefi (oyun), bıçak hedefi (oyun)). Sol omuz öne (gövde sağa döner): sol el sapa yetişsin
    (0.0, {'bel': (30, -10, 0), 'gogus': (16, -12, 0), 'bas': (-20, 8, 0), 'uyluk_L': (40, 0, 4), 'baldir_L': (-55,), 'ayak_L': (10,),
           'uyluk_R': (-4, 0, 4), 'baldir_R': (-36,), 'ayak_R': (-2,), 'kalca_loc': (0, -0.1, 0)}, (-0.14, 0.74, 0.16), (-0.02, 0.06, 0.9)),
    (0.3, {'bel': (38, -12, 0), 'gogus': (20, -14, 0), 'bas': (-26, 10, 0), 'uyluk_L': (46, 0, 4), 'baldir_L': (-60,), 'ayak_L': (12,),
           'uyluk_R': (-12, 0, 4), 'baldir_R': (-32,), 'ayak_R': (-6,), 'kalca_loc': (0, -0.11, 0.06)}, (-0.13, 0.7, 0.32), (-0.02, 0.06, 1.1)),
    (0.55, {'bel': (20, -8, 0), 'gogus': (10, -8, 0), 'bas': (-12, 6, 0), 'uyluk_L': (22, 0, 4), 'baldir_L': (-26,), 'ayak_L': (4,),
            'uyluk_R': (-6, 0, 3), 'baldir_R': (-16,), 'kalca_loc': (0, -0.04, 0.02)}, (-0.15, 0.92, 0.18), (0.0, 0.62, 0.95)),
    (0.72, {'bel': (16, -34, 0), 'gogus': (10, -30, 0), 'bas': (-8, -12, 0), 'uyluk_L': (18, 0, 4), 'baldir_L': (-18,),
            'uyluk_R': (-4, 0, 3), 'baldir_R': (-12,), 'kalca': (0, -14, 0), 'kalca_loc': (0, -0.03, 0)}, (-0.22, 0.98, 0.1), (-0.62, 0.86, 0.62)),
    (0.86, {'bel': (26, -18, 0), 'gogus': (14, -16, 0), 'bas': (-16, 2, 0), 'uyluk_L': (32, 0, 4), 'baldir_L': (-44,),
            'uyluk_R': (-6, 0, 4), 'baldir_R': (-28,), 'kalca_loc': (0, -0.075, 0)}, (-0.15, 0.8, 0.16), (-0.2, 0.26, 0.85)),
]
# Kürek, itme pozunda (t 0,3) tasarlanır: tutamak avuçta, sap avuçtan bıçağa, bıçak yere yatık
kp_spec = dict(K_POSES[1][1])
kr, _ = solve_arm(kp_spec, 'R', P(*K_POSES[1][2]))
kp_spec['kol_R'] = (kr[0], 0, kr[1])
kp_spec['onkol_R'] = (kr[2],)
Mk = fk(basis_of(kp_spec))
grip = palm(Mk, 'R')
blade = P(*K_POSES[1][3])
u = (blade - grip).normalized()
side = u.cross(Vector((0, 0, 1))).normalized()
nrm = side.cross(u).normalized()
SHAFT_L = (blade - grip).length


def build_shovel(bm):
    top = grip - u * 0.07
    bstart = blade - u * 0.15
    add_cyl(bm, top, bstart, 0.016, 8, 0)
    # D tutamak: sapın ucunda enine çubuk ve iki kol
    add_cyl(bm, top - side * 0.06 - u * 0.05, top + side * 0.06 - u * 0.05, 0.013, 6, 1)
    add_cyl(bm, top - side * 0.06 - u * 0.05, top, 0.009, 5, 1)
    add_cyl(bm, top + side * 0.06 - u * 0.05, top, 0.009, 5, 1)
    # Bıçak: geniş, yere yatık (sapa 22° açılı), yanları ve arkası kalkık
    ub = (u * math.cos(math.radians(22)) - nrm * math.sin(math.radians(22))).normalized()
    nb = side.cross(ub).normalized()
    c = blade + ub * 0.02
    add_box(bm, c, side, ub, nb, 0.17, 0.19, 0.006, 2)
    for sd in (-1, 1):
        add_box(bm, c + side * sd * 0.165 + nb * 0.03, side, ub, nb, 0.006, 0.18, 0.03, 2)
    add_box(bm, c - ub * 0.185 + nb * 0.045, side, ub, nb, 0.17, 0.008, 0.045, 2)
    add_cyl(bm, bstart, c - ub * 0.17 + nb * 0.02, 0.022, 8, 2, 0.03)


P_KUREK = make_prop('p_kurek', 'el_R', Mk, build_shovel, [WOOD, WOOD_D, STEEL])
blade_rest = to_rest(Mk, 'el_R', [blade])[0]
grip_rest = to_rest(Mk, 'el_R', [grip])[0]


def shaft_target(M):
    """Sapın sol omza en yakın noktası (tutamaktan 0,22–0,6 m), biraz bıçağa doğru: sol avuç oraya."""
    g = M['el_R'] @ REST['el_R'].inverted() @ grip_rest
    b = M['el_R'] @ REST['el_R'].inverted() @ blade_rest
    d = (b - g).normalized()
    sh = M['kol_L'].translation
    s = max(0.16, min(0.75, (sh - g).dot(d) + 0.06))
    return g + d * s

kposes = []
kL = None
for t, sp0, rt, bt in K_POSES:
    sp = dict(sp0)
    r, er = solve_arm(sp, 'R', P(*rt))
    sp['kol_R'] = (r[0], 0, r[1])
    sp['onkol_R'] = (r[2],)
    w, ew = solve_wrist(sp, 'R', blade_rest, P(*bt))
    sp['el_R'] = w
    kposes.append((t, sp))
    print('KUREK poz', t, 'sag el', round(er, 3), 'bicak', round(ew, 3))
FR['kurek'] = keys_loop(kposes, 58, 3)
worst = 0.0
errs = []
for f, sp in sorted(FR['kurek'].items()):
    M = fk(basis_of(sp))
    target = shaft_target(M)
    kL, eL = solve_arm(sp, 'L', target, kL, 20) if kL else solve_arm(sp, 'L', target)
    sp['kol_L'] = (kL[0], 0, kL[1])
    sp['onkol_L'] = (kL[2],)
    sp['el_L'] = (10, 0, 0)
    worst = max(worst, eL)
    errs.append((f, round(eL, 3)))
print('KUREK sol el en büyük hata', round(worst, 3), errs)

# İşaretçi (1,6 sn): kollar yana ve yukarı, önkollar raketlerle sallanır
FR['isaret'] = {}
for f in range(1, 40, 3):
    ph = (f - 1) / 38 * 2 * math.pi
    w = 0.5 + 0.5 * math.sin(ph)
    FR['isaret'][f] = {
        'kol_L': (8, 0, 92), 'kol_R': (8, 0, 92), 'onkol_L': (0, 0, 55 + 45 * w), 'onkol_R': (0, 0, 55 + 45 * w),
        'el_L': (0, 0, 10), 'el_R': (0, 0, 10), 'omuz_L': 6, 'omuz_R': 6,
        'bas': (-6, 0, 0), 'uyluk_L': (0, 0, 6), 'uyluk_R': (0, 0, 6), 'kalca_loc': (0, -0.008 * w, 0),
    }
mi = fk(basis_of({**FR['isaret'][1], 'onkol_L': (0, 0, 100), 'onkol_R': (0, 0, 100)}))


def build_paddles_for(s):
    def build(bm):
        pm = palm(mi, s)
        h = (tail(mi, f'el_{s}') - mi[f'el_{s}'].translation).normalized()
        fwd = ortho(h, Vector((0, -1, 0))) if abs(h.y) < 0.95 else Vector((0, 0, 1))
        add_cyl(bm, pm - h * 0.04, pm + h * 0.2, 0.013, 6, 1)
        c = pm + h * 0.33
        add_cyl(bm, c - fwd * 0.007, c + fwd * 0.007, 0.15, 16, 0)
        add_cyl(bm, c - fwd * 0.009, c + fwd * 0.009, 0.05, 10, 1)
    return build


P_RAKET_L = make_prop('p_raket_L', 'el_L', mi, build_paddles_for('L'), [PADDLE, DARK])
P_RAKET_R = make_prop('p_raket_R', 'el_R', mi, build_paddles_for('R'), [PADDLE, DARK])

# Pano (4 sn): sol el panoyu göğüs önünde tutar, sağ el yazar; arada başını kaldırıp uçağa bakar
FR['pano'] = {}
pL = pR = None
for f in range(1, 98, 4):
    t = (f - 1) / 96
    ph = t * 2 * math.pi
    look = max(0.0, math.sin((t - 0.55) / 0.3 * math.pi)) if 0.55 <= t <= 0.85 else 0.0
    sp = {'bel': (4,), 'gogus': (5,), 'bas': (24 - 30 * look, 16 * look, 0), 'kalca': (0, 0, -2),
          'uyluk_L': (3, 0, 3), 'baldir_L': (-8,), 'uyluk_R': (-1, 0, 2), 'el_L': (-20, 0, -10), 'el_R': (20, 0, 0),
          'kalca_loc': (0.01, 0, 0)}
    M0 = fk(basis_of(sp))
    cz = G(M0['gogus'].translation)[2]
    pL, eL = solve_arm(sp, 'L', P(0.09, 1.07, cz + 0.24), pL)
    sp['kol_L'] = (pL[0], 0, pL[1])
    sp['onkol_L'] = (pL[2],)
    wx = 0.025 * math.sin(ph * 6) * (1 - look)
    wy = 0.01 * math.sin(ph * 12)
    pR, eR = solve_arm(sp, 'R', P(-0.0 + wx, 1.12 + wy + 0.06 * look, cz + 0.27 - 0.05 * look), pR)
    sp['kol_R'] = (pR[0], 0, pR[1])
    sp['onkol_R'] = (pR[2],)
    FR['pano'][f] = sp
print('PANO el hatası', round(eL, 3), round(eR, 3))
mp = fk(basis_of(FR['pano'][1]))


def build_board(bm):
    pm = palm(mp, 'L')
    up = Vector((0, 0, 1))
    toward = Vector((0, 1, 0))   # oyunda -z: figüre doğru
    n = (up * math.cos(math.radians(48)) + toward * math.sin(math.radians(48))).normalized()
    wdir = Vector((1, 0, 0))
    hdir = n.cross(wdir).normalized()
    if hdir.y > 0:
        hdir = -hdir
    c = pm + Vector((-0.09, 0, 0)) + hdir * 0.08 + n * 0.02
    add_box(bm, c, wdir, hdir, n, 0.115, 0.155, 0.006, 0)
    add_box(bm, c + n * 0.007, wdir, hdir, n, 0.1, 0.135, 0.002, 1)
    add_box(bm, c + hdir * 0.145 + n * 0.01, wdir, hdir, n, 0.04, 0.012, 0.008, 2)
    # Kalem sağ elde ayrı değil: panonun üstünde ip
    add_cyl(bm, c + hdir * 0.15 + wdir * 0.1 + n * 0.01, c + hdir * 0.05 + wdir * 0.13 + n * 0.01, 0.004, 4, 2)


P_PANO = make_prop('p_pano', 'el_L', mp, build_board, [WOOD, PAPER, STEEL])
mt = fk(basis_of(FR['tasi'][1]))


def build_toolbox(bm):
    pm = palm(mt, 'R')
    X, Y, Z = Vector((1, 0, 0)), Vector((0, 0, 1)), Vector((0, -1, 0))   # yan, yukarı, ileri (Blender)
    c = pm - Y * 0.125 + X * 0.006
    add_box(bm, c, X, Y, Z, 0.065, 0.085, 0.21, 0)
    add_box(bm, c + Y * 0.085, X, Y, Z, 0.07, 0.012, 0.215, 2)
    for sd in (-1, 1):
        add_cyl(bm, c + Y * 0.09 + Z * sd * 0.085, pm + Z * sd * 0.085 - Y * 0.005, 0.007, 5, 1)
    add_cyl(bm, pm + Z * -0.09, pm + Z * 0.09, 0.011, 6, 1)


P_CANTA = make_prop('p_canta', 'el_R', mt, build_toolbox, [TOOLBOX, DARK, 0x6E2C22])


def build_wrench(bm):
    X, Y, Z = Vector((1, 0, 0)), Vector((0, 0, 1)), Vector((0, -1, 0))
    c = P(-0.322, 0.79, 0.09)
    add_box(bm, c, X, Y, Z, 0.009, 0.006, 0.1, 0)
    add_box(bm, c + Z * 0.105, X, Y, Z, 0.022, 0.007, 0.02, 0)


P_ANAHTAR = make_prop('p_anahtar', 'el_R', REST_M, build_wrench, [STEEL])
PROPS = [P_ANAHTAR, P_KUREK, P_RAKET_L, P_RAKET_R, P_PANO, P_CANTA]

# Buz pateni (2 sn, iki itiş): öne eğik, dizler bükük; itilen bacak yana ve geriye uzanır, kollar yana salınır. Figür oyunda
# kayarak ilerler (ayak yerde sürünmez: kayan ayak bükük dizle yerde, iten ayak kalkar)
FR['paten'] = {}
for f in range(1, 50, 4):
    ph = (f - 1) / 48 * 2 * math.pi
    a = math.sin(ph)
    pL, pR = max(0.0, a), max(0.0, -a)
    FR['paten'][f] = {
        'kalca_loc': (-0.03 * a, -0.06, 0), 'kalca': (0, 8 * a, 0), 'bel': (16,), 'gogus': (8, -10 * a, 0), 'bas': (-14, 6 * a, 0),
        'uyluk_L': (24 - 50 * pL, 0, 4 + 20 * pL), 'baldir_L': (-42 + 36 * pL,), 'ayak_L': (14 - 6 * pL,),
        'uyluk_R': (24 - 50 * pR, 0, 4 + 20 * pR), 'baldir_R': (-42 + 36 * pR,), 'ayak_R': (14 - 6 * pR,),
        'kol_L': (24 * a, 0, 18), 'onkol_L': (20,), 'kol_R': (-24 * a, 0, 18), 'onkol_R': (20,),
    }

# Sohbet (3 sn): ağırlık bir ayakta, sağ el konuşurken kalkıp iner, baş sallanır ve döner
FR['sohbet'] = {}
for f in range(1, 74, 6):
    ph = (f - 1) / 72 * 2 * math.pi
    a, b = math.sin(ph), math.sin(2 * ph + 0.7)
    FR['sohbet'][f] = {
        'kalca': (0, 0, -3), 'bel': (0, 4 * a, 2), 'gogus': (2, 4 * a, 0), 'bas': (4 * b, 12 * a, -2),
        'kol_L': (4, 0, -2), 'onkol_L': (16,), 'kol_R': (24 + 10 * b, 0, 6), 'onkol_R': (52 + 22 * b,), 'el_R': (-10, 20 * a, 0),
        'uyluk_L': (4, 0, 3), 'baldir_L': (-10,), 'uyluk_R': (-1, 0, 2), 'baldir_R': (-2,), 'kalca_loc': (0.012, 0, 0),
    }

# ---------------------------------------------------------------- ortam gölgesi (AO): her parça tek başına (öbürleri gizli)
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
ALL = list(FIGS.values()) + PROPS
for ob in ALL:
    for o2 in ALL:
        o2.hide_render = o2 is not ob
    ground.hide_render = ob in PROPS
    ob.data.materials.append(bpy.data.materials.new('m'))
    ob.data.color_attributes.new('ao', 'FLOAT_COLOR', 'CORNER')
    ob.data.color_attributes.active_color = ob.data.color_attributes['ao']
    ctx_obj(ob)
    bpy.ops.object.bake(type='AO', target='VERTEX_COLORS')
    ao = ob.data.color_attributes['ao']
    col = ob.data.color_attributes['Col']
    lo = 0.55 if ob in PROPS else 0.5
    for i, d in enumerate(ao.data):
        k = lo + (1 - lo) * d.color[0]
        c = col.data[i].color
        col.data[i].color = (c[0] * k, c[1] * k, c[2] * k, 1.0)
    ob.data.color_attributes.remove(ao)
    ob.data.color_attributes.active_color = ob.data.color_attributes['Col']
    ob.data.materials.clear()
for o2 in ALL:
    o2.hide_render = False
bpy.data.objects.remove(ground)

# ---------------------------------------------------------------- animasyonları yaz
for pb in arm.pose.bones:
    pb.rotation_mode = 'XYZ'
arm.animation_data_create()
ACTS = []
for name, frames in FR.items():
    act = bpy.data.actions.new(name)
    act.use_fake_user = True
    arm.animation_data.action = act
    for f in sorted(frames):
        for pb in arm.pose.bones:
            pb.rotation_euler = (0, 0, 0)
            pb.location = (0, 0, 0)
        for bn, v in frames[f].items():
            if bn == 'kalca_loc':
                arm.pose.bones['kalca'].location = Vector(v)
                continue
            arm.pose.bones[bn].rotation_euler = euler_of(bn, v)
        for pb in arm.pose.bones:
            pb.keyframe_insert('rotation_euler', frame=f)
            pb.keyframe_insert('location', frame=f)
    ACTS.append(act)
arm.animation_data.action = None
for act in ACTS:
    tr = arm.animation_data.nla_tracks.new()
    tr.name = act.name
    tr.strips.new(act.name, 1, act)

# Renk köşe başına (bölge rengi köşenin konumundan, yalnız ortam gölgesi yüzden yüze değişir): yüz köşesi başına renk
# dışa aktarımda her köşeyi yüz sayısınca çoğaltıyordu (ağlar 308 KB). Ortalama alınır, bayt renk.
for ob in ALL:
    ctx_obj(ob)
    ob.data.color_attributes.active_color = ob.data.color_attributes['Col']
    bpy.ops.geometry.color_attribute_convert(domain='POINT', data_type='BYTE_COLOR')
    ob.data.color_attributes.active_color = ob.data.color_attributes['Col']

# Uzak görünüş: her kıyafetin seyreltilmiş kopyası (aynı iskelet ve ağırlıklar; renk ve '_tint' köşelerle taşınır). Oyun uzak
# figürleri bundan pişirir (kemik dokusu yok, tek çizim)
LODS = []
for of, f in FIGS.items():
    lod = f.copy()
    lod.data = f.data.copy()
    lod.name = f'{of}-lod'
    lod.data.name = f'{of}-lod'
    scene.collection.objects.link(lod)
    dec = lod.modifiers.new('dec', 'DECIMATE')
    dec.decimate_type = 'COLLAPSE'
    dec.ratio = 0.2
    dec.use_collapse_triangulate = True
    dec.use_symmetry = True
    dec.symmetry_axis = 'X'
    ctx_obj(lod)
    bpy.ops.object.modifier_move_to_index(modifier='dec', index=0)
    bpy.ops.object.modifier_apply(modifier='dec')
    print('LOD', lod.name, 'ucgen', sum(len(p.vertices) - 2 for p in lod.data.polygons), 'gruplar', len(lod.vertex_groups))
    LODS.append(lod)
ALL += LODS

glb = os.path.join(OUT, 'personel.glb')
bpy.ops.export_scene.gltf(filepath=glb, export_format='GLB', export_yup=True, export_skins=True, export_animations=True,
                          export_animation_mode='NLA_TRACKS', export_vertex_color='ACTIVE', export_materials='NONE',
                          export_attributes=True,
                          export_texcoords=False, export_normals=True, export_force_sampling=True, export_frame_step=2,
                          export_optimize_animation_size=True, export_draco_mesh_compression_enable=True,
                          export_draco_mesh_compression_level=7, export_draco_position_quantization=13,
                          export_draco_normal_quantization=9, export_draco_color_quantization=8,
                          export_draco_generic_quantization=12)
print('GLB', glb, os.path.getsize(glb))

# ---------------------------------------------------------------- önizleme
if PREVIEW:
    scene.render.engine = 'BLENDER_WORKBENCH'
    scene.display.shading.light = 'STUDIO'
    scene.display.shading.color_type = 'VERTEX'
    scene.display.shading.show_cavity = False
    scene.render.resolution_x, scene.render.resolution_y = 520, 680
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
    scene.collection.objects.link(cam)
    scene.camera = cam
    cam.data.lens = 60
    SHOTS = [
        ('tulum', 'calis', 13, ['p_anahtar']), ('tulum', 'yuru', 7, []), ('kaban', 'bekle', 9, []), ('kaban', 'yuru', 7, []),
        ('kaban', 'kurek', 1, ['p_kurek']), ('kaban', 'kurek', 19, ['p_kurek']), ('kaban', 'kurek', 34, ['p_kurek']),
        ('kaban', 'kurek', 43, ['p_kurek']), ('parka', 'isaret', 1, ['p_raket_L', 'p_raket_R']),
        ('parka', 'isaret', 19, ['p_raket_L', 'p_raket_R']), ('parka', 'tasi', 7, ['p_canta']), ('parka', 'calis', 13, ['p_anahtar']),
        ('deri', 'isin', 1, []), ('deri', 'isin', 16, []), ('kaban', 'pano', 1, ['p_pano']), ('deri', 'pano', 70, ['p_pano']),
        ('parka', 'bekle', 30, []), ('deri', 'yuru', 13, []),
        ('sivil_a', 'bekle', 9, []), ('sivil_b', 'yuru', 7, []), ('kadin_a', 'yuru', 13, []), ('kadin_b', 'sohbet', 13, []),
        ('kadin_a', 'paten', 13, []), ('sivil_a', 'paten', 25, []), ('sivil_b', 'sohbet', 37, []), ('kadin_b', 'yuru', 7, []),
        ('kaban-lod', 'yuru', 7, []), ('kadin_a-lod', 'bekle', 9, []),
    ]
    for i, (of, an, f, props) in enumerate(SHOTS):
        for o2 in ALL:
            o2.hide_render = not (o2.name == of or o2.name in props)
        for tr in arm.animation_data.nla_tracks:
            tr.mute = tr.name != an
        scene.frame_set(f)
        wide = 1.3 if an == 'isaret' else 1.0
        for view, pos in (('a', (2.0, -2.5, 1.35)), ('b', (-2.2, 1.6, 1.6))):
            cam.location = Vector(pos) * wide
            tgt = Vector((0, 0, 1.15 if an == 'isaret' else 0.88))
            cam.rotation_euler = (tgt - cam.location).to_track_quat('-Z', 'Y').to_euler()
            scene.render.filepath = os.path.join(OUT, f'on_{i:02d}_{of}_{an}_{f}{view}.png')
            bpy.ops.render.render(write_still=True)
    # Yüzler
    for of in OUTFITS:
        for o2 in ALL:
            o2.hide_render = o2.name != of
        for tr in arm.animation_data.nla_tracks:
            tr.mute = tr.name != 'bekle'
        scene.frame_set(1)
        cam.location = (0.32, -0.95, 1.68)
        tgt = Vector((0, 0, 1.6))
        cam.rotation_euler = (tgt - cam.location).to_track_quat('-Z', 'Y').to_euler()
        scene.render.filepath = os.path.join(OUT, f'yuz_{of}.png')
        bpy.ops.render.render(write_still=True)
print('BITTI')
