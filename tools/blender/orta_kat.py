# Orta ve uzak görünüşte aynı düzleme düşen (titreşecek) dış yüzler: seyreltme ince sacı arkasındaki yüzeye yapıştırıyor.
#   blender -t 4 --background --factory-startup --python tools/blender/orta_kat.py -- <glb> <albedo.png> [--esik=0.0012]
import math, sys
from collections import defaultdict
import bpy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
a = sys.argv[sys.argv.index('--') + 1:]
GLB, ALB = a[0], a[1]
ESIK = next((float(q.split('=')[1]) for q in a if q.startswith('--esik=')), 0.0012)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=GLB)
im = bpy.data.images.load(ALB)
T = im.size[0]
px = np.empty(T * T * 4, np.float32)
im.pixels.foreach_get(px)
px = px.reshape(T, T, 4)[..., :3]
rng = np.random.default_rng(5)
D = rng.normal(size=(36, 3))
D = [Vector(d / np.linalg.norm(d)) for d in D]
for SFX in ('-orta', '-lod'):
    V, F, U, NM = [], [], [], []
    for o in bpy.context.scene.objects:
        if o.type != 'MESH' or not o.name.split('.')[0].endswith(SFX):
            continue
        b = len(V)
        V += [o.matrix_world @ v.co for v in o.data.vertices]
        uv = o.data.uv_layers[0].data
        for p in o.data.polygons:
            F.append(tuple(b + i for i in p.vertices))
            U.append([tuple(uv[i].uv) for i in p.loop_indices])
            NM.append(o.name.split('-')[0])
    t = BVHTree.FromPolygons(V, F)
    P = np.array([[V[i] for i in f] for f in F], np.float64)
    cr = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])
    L = np.linalg.norm(cr, axis=1)
    N = cr / np.maximum(L, 1e-14)[:, None]
    A = L / 2
    U = np.array(U, np.float64)

    def bary(k, q):
        p0, p1, p2 = P[k]
        v0, v1, v2 = p1 - p0, p2 - p0, q - p0
        d00, d01, d11, d20, d21 = v0 @ v0, v0 @ v1, v1 @ v1, v2 @ v0, v2 @ v1
        de = d00 * d11 - d01 * d01
        if abs(de) < 1e-18:
            return None
        v, w = (d11 * d20 - d01 * d21) / de, (d00 * d21 - d01 * d20) / de
        return np.array([1 - v - w, v, w])

    def renk(k, w):
        u = w @ U[k]
        return px[int(np.clip(u[1] * T, 0, T - 1)), int(np.clip(u[0] * T, 0, T - 1))]
    G = defaultdict(lambda: [0.0, 0.0, None, 0.0, set(), 0.0])
    for i in range(len(F)):
        if A[i] < 2e-5:
            continue
        n = max(1, min(600, int(A[i] / 3e-4)))
        w = rng.random((n, 2))
        m = w.sum(1) > 1
        w[m] = 1 - w[m]
        W = np.stack([1 - w.sum(1), w[:, 0], w[:, 1]], 1)
        Q = W @ P[i]
        nn = Vector(N[i])
        for q, ww in zip(Q, W):
            hit = None
            for (co, no, j, dist) in t.find_nearest_range(Vector(q), ESIK):
                if j == i or A[j] < 1e-6 or abs(N[j] @ N[i]) < 0.99:
                    continue
                b_ = bary(j, q)
                if b_ is None or b_.min() < 0.004:
                    continue
                h = float((q - P[j][0]) @ N[i])     # + : bu yüz ötekinin önünde
                hit = (j, h, b_)
                if h < 0:
                    break
            if hit is None:
                continue
            j, h, b_ = hit
            qq = Vector(q) + nn * 0.002
            vis = sum(1 for d in D if d.dot(nn) > 0.1 and t.ray_cast(qq, d, 8.0)[0] is None)
            if vis < 2:
                continue
            c1, c2 = renk(i, ww), renk(j, b_)
            df = float(np.abs(c1 - c2).mean()) * 255
            c = q
            k = (NM[i], round(c[0] / 0.25) * 0.25, round(c[2] / 0.25) * 0.25, round(-c[1] / 0.5) * 0.5, tuple(int(round(v)) for v in (N[i][0], N[i][2], -N[i][1])), 'ayni' if N[i] @ N[j] > 0 else 'ters')
            e = G[k]
            da = A[i] / n * 1e4
            e[0] += da
            e[1] += da * df
            e[2] = (round(float(c[0]), 3), round(float(c[2]), 3), round(float(-c[1]), 3))
            e[3] += da * abs(h) * 1000
            e[4] |= {i, j}
            e[5] = max(e[5], vis)
    tot = sum(e[0] for e in G.values())
    print('KAT', SFX, 'toplam cm2', round(tot, 1))
    print('AYNI', SFX, 'cm2', round(sum(e[0] for k, e in G.items() if k[-1] == 'ayni'), 1), 'gorunur ve renkli', round(sum(e[0] for k, e in G.items() if k[-1] == 'ayni' and e[1] / e[0] > 12 and e[5] >= 4 and e[3] / e[0] < 1.6), 1))
    for k, e in sorted(G.items(), key=lambda kv: -kv[1][1])[:34]:
        print('  ', k, 'cm2', round(e[0], 1), 'renk farki', round(e[1] / e[0], 1), 'aralik mm', round(e[3] / e[0], 2), 'ornek', e[2], 'yuzler', sorted(e[4])[:8], 'acik', e[5])
