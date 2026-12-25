# Orta ve uzak görünüşte seyreltmenin arkasındaki levhaya yapıştırdığı ince sacları (aynı düzlem: ekranda titreşir) 3 mm öne alır.
#   blender -t 4 --background --factory-startup --python tools/blender/orta_ayir.py -- <giriş.glb> <çıkış.glb>
#   sonra: node tools/blender/orta_aktar.mjs <giriş.glb> <çıkış.glb> <son.glb>   (yakın ağlar bayt bayt aynı kalır)
# Hangisinin üstte olduğunu yakın ağ söyler: aynı yerde en dıştaki yüzün UV'si iki yüzden hangisininkine uyuyorsa o öne gelir.
import math, os, sys
from collections import defaultdict
import bpy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
a = sys.argv[sys.argv.index('--') + 1:]
SRC, DST = os.path.abspath(a[0]), os.path.abspath(a[1])
assert SRC != DST
ARA, MENZIL, TEX = 0.003, 0.0016, 2048
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=SRC)
rng = np.random.default_rng(7)


def topla(sfx):
    V, F, U, OI, LV = [], [], [], [], []
    obs = [o for o in bpy.context.scene.objects if o.type == 'MESH' and
           (o.name.endswith(sfx) if sfx else not o.name.endswith(('-orta', '-lod')))]
    for oi, o in enumerate(obs):
        b = len(V)
        V += [o.matrix_world @ v.co for v in o.data.vertices]
        uv = np.empty(len(o.data.loops) * 2, np.float32)
        o.data.uv_layers[0].data.foreach_get('uv', uv)
        uv = uv.reshape(-1, 2)
        for p in o.data.polygons:
            F.append(tuple(b + i for i in p.vertices))
            U.append(uv[list(p.loop_indices)])
            OI.append(oi)
            LV.append(tuple(p.vertices))
    P = np.array([[V[i] for i in f] for f in F], np.float64)
    cr = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])
    L = np.linalg.norm(cr, axis=1)
    return dict(obs=obs, V=V, F=F, U=np.array(U, np.float64), OI=np.array(OI), LV=LV, P=P, N=cr / np.maximum(L, 1e-14)[:, None], A=L / 2,
                t=BVHTree.FromPolygons(V, F))


def bary(M, k, q):
    p0, p1, p2 = M['P'][k]
    v0, v1, v2 = p1 - p0, p2 - p0, q - p0
    d00, d01, d11, d20, d21 = v0 @ v0, v0 @ v1, v1 @ v1, v2 @ v0, v2 @ v1
    de = d00 * d11 - d01 * d01
    if abs(de) < 1e-18:
        return None
    v, w = (d11 * d20 - d01 * d21) / de, (d00 * d21 - d01 * d20) / de
    return np.array([1 - v - w, v, w])


Y = topla('')
for SFX, gecis in (('-orta', 1), ('-orta', 2), ('-orta', 3), ('-lod', 1), ('-lod', 2), ('-lod', 3)):
    M = topla(SFX)
    nf = len(M['F'])
    key = np.concatenate([np.repeat(M['OI'], 3)[:, None], np.rint(M['P'].reshape(-1, 3) * 2e5).astype(np.int64)], 1)
    _, wid = np.unique(key, axis=0, return_inverse=True)
    wid = wid.reshape(-1, 3)
    # yamalar: kenar paylaşan, aynı düzlemdeki yüzler
    par = list(range(nf))

    def bul(i):
        while par[i] != i:
            par[i] = par[par[i]]
            i = par[i]
        return i
    ed = defaultdict(list)
    for i in range(nf):
        for k in range(3):
            e = (int(wid[i, k]), int(wid[i, (k + 1) % 3]))
            ed[(min(e), max(e))].append(i)
    for fs in ed.values():
        for i in fs[1:]:
            if M['N'][fs[0]] @ M['N'][i] > 0.9994:
                par[bul(i)] = bul(fs[0])
    yama = np.array([bul(i) for i in range(nf)])
    alan = defaultdict(float)
    for i in range(nf):
        alan[yama[i]] += M['A'][i]
    cift = defaultdict(lambda: [0.0, [], 0.0, 0.0])      # (küçük kimlik, büyük kimlik): alan, h listesi (ilk ikincinin önünde), oy ilk, oy ikinci
    for i in range(nf):
        if M['A'][i] < 2e-5:
            continue
        n = max(2, min(400, int(M['A'][i] / 4e-4)))
        w = rng.random((n, 2))
        m = w.sum(1) > 1
        w[m] = 1 - w[m]
        W = np.stack([1 - w.sum(1), w[:, 0], w[:, 1]], 1)
        nn = Vector(M['N'][i])
        for q, ww in zip(W @ M['P'][i], W):
            for (co, no, j, dist) in M['t'].find_nearest_range(Vector(q), MENZIL):
                if yama[j] == yama[i] or M['A'][j] < 1e-6 or M['N'][j] @ M['N'][i] < 0.99:
                    continue
                b_ = bary(M, j, q)
                if b_ is None or b_.min() < 0.002:
                    continue
                h = float((q - M['P'][j][0]) @ M['N'][j])
                da = M['A'][i] / n
                ui, uj = ww @ M['U'][i], b_ @ M['U'][j]
                oy = 0
                p = Vector(q) + nn * 0.03
                for _ in range(8):                            # yakın ağda dıştan içe
                    loc, nor, k, d_ = Y['t'].ray_cast(p, -nn, 0.04)
                    if loc is None:
                        break
                    bb = bary(Y, k, np.array(loc))
                    if bb is not None and Y['N'][k] @ M['N'][i] > 0.9:
                        u = bb @ Y['U'][k]
                        di, dj = np.linalg.norm(u - ui) * TEX, np.linalg.norm(u - uj) * TEX
                        if min(di, dj) < 5:
                            oy = 1 if di < dj else -1
                            break
                    p = loc - nn * 1e-5
                s = yama[i] < yama[j]
                e = cift[(yama[i], yama[j]) if s else (yama[j], yama[i])]
                e[0] += da
                e[1].append(h if s else -h)
                if oy:
                    e[2 if (oy > 0) == s else 3] += da
    kural = []
    for (p, q), (ar, h, o1, o2) in cift.items():
        if ar < 1.5e-4:
            continue
        ust = (o1 > o2) if max(o1, o2) > 0.15 * ar else alan[p] < alan[q]
        h = np.array(h) if ust else -np.array(h)
        kural.append((p, q, float(np.quantile(h, 0.08)), ar) if ust else (q, p, float(np.quantile(h, 0.08)), ar))      # (üst, alt, üstün önde olduğu, alan)
    off = defaultdict(float)
    for tur in range(12):
        deg = False
        for (u, al, h, ar) in kural:
            g = off[al] + ARA - h
            if g > off[u] + 1e-6 and g < 0.0095:
                off[u] = g
                deg = True
        if not deg:
            break
    it = defaultdict(dict)
    for i in range(nf):
        o_ = off.get(yama[i], 0.0)
        if o_ > 0:
            for k in range(3):
                it[int(wid[i, k])][int(yama[i])] = M['N'][i] * o_
    # köşeleri taşı (aynı noktadaki bütün köşeler birlikte: açıklık kalmasın), köşe normalleri aynı kalsın
    tasinan = 0
    for oi, o in enumerate(M['obs']):
        me = o.data
        nrm = [tuple(c.vector) for c in me.corner_normals]
        yer = {}
        for i in np.flatnonzero(M['OI'] == oi):
            for k in range(3):
                d = it.get(int(wid[i, k]))
                if d:
                    yer[M['LV'][i][k]] = sum(d.values())
        R = o.matrix_world.to_3x3().inverted()
        for vi, d in yer.items():
            me.vertices[vi].co += R @ Vector(d)
        tasinan += len(yer)
        if yer:
            me.update()
            me.normals_split_custom_set(nrm)
    print('AYIR', SFX, gecis, 'cift', len(kural), 'yama', sum(1 for v in off.values() if v > 0), 'kose', tasinan, 'en cok mm', round(max(off.values(), default=0) * 1000, 2), 'tur', tur,
          'alan cm2', round(sum(k[3] for k in kural) * 1e4))
bpy.ops.object.select_all(action='SELECT')
bpy.ops.export_scene.gltf(
    filepath=DST, export_format='GLB', use_selection=True, export_yup=True, export_apply=True, export_materials='NONE',
    export_texcoords=True, export_normals=True, export_vertex_color='NONE',
    export_draco_mesh_compression_enable=True, export_draco_mesh_compression_level=6,
    export_draco_position_quantization=14, export_draco_normal_quantization=10, export_draco_texcoord_quantization=12,
)
print('YAZILDI', DST, os.path.getsize(DST))
