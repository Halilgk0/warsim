# Ters ya da eksik yüz arama: dışarıdan gelen ışının İLK isabeti arka yüzse orada ön yüz yok (ters normal ya da açık yüzey).
#   blender -b --python tools/blender/ters_yuz.py -- <glb> <düzey> <adım m> [en küçük alan cm²]
import bpy, sys, math
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
a = sys.argv[sys.argv.index('--') + 1:]
GLB, lv, STEP = a[0], a[1], float(a[2])
AMIN = float(a[3]) if len(a) > 3 else 4.0
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=GLB)
sfx = {'yakin': '', 'orta': '-orta', 'lod': '-lod'}[lv]
V, F, who, base = [], [], [], 0
for o in bpy.context.scene.objects:
    if o.type != 'MESH': continue
    nm = o.name.split('.')[0]
    ok = nm.endswith(sfx) if sfx else not (nm.endswith('-orta') or nm.endswith('-lod'))
    if not ok: continue
    V += [o.matrix_world @ v.co for v in o.data.vertices]
    F += [tuple(base + i for i in p.vertices) for p in o.data.polygons]
    who += [nm] * len(o.data.polygons)
    base += len(o.data.vertices)
bvh = BVHTree.FromPolygons(V, F)
B = np.array([tuple(v) for v in V]); lo, hi = Vector(B.min(0)), Vector(B.max(0))
c = (lo + hi) / 2
K = {}
for el in (10, 30, 55, 80):
    for i in range(8):
        az = math.radians(45 * i + 11); e = math.radians(el)
        d = Vector((math.cos(az) * math.cos(e), math.sin(az) * math.cos(e), math.sin(e)))
        q = (-d).to_track_quat('-Z', 'Y'); ux, uy = q @ Vector((1, 0, 0)), q @ Vector((0, 1, 0))
        U, W = (B - np.array(c)) @ np.array(ux), (B - np.array(c)) @ np.array(uy)
        for u in np.arange(U.min(), U.max(), STEP):
            for w in np.arange(W.min(), W.max(), STEP):
                h = bvh.ray_cast(c + ux * float(u) + uy * float(w) + d * 12, -d)
                if h[0] is None or h[1].dot(d) >= -0.02: continue
                p = (h[0].x, h[0].z, -h[0].y)
                key = (who[h[2]],) + tuple(int(math.floor(t / 0.08)) for t in p)
                r = K.setdefault(key, [0, set(), p, tuple(round(t, 1) for t in (h[1].x, h[1].z, -h[1].y))])
                r[0] += 1; r[1].add((el, 45 * i + 11))
S2 = STEP * STEP * 1e4
print('TERS', lv, 'kume', len(K), 'toplam', round(sum(r[0] for r in K.values()) * S2 / 32, 1), 'cm² / görünüş')
for key, r in sorted(K.items(), key=lambda t: -t[1][0] / len(t[1][1])):
    A = r[0] * S2 / len(r[1])
    if A < AMIN: continue
    print(f'  {A:6.1f} cm²  {key[0]:12s} x {r[2][0]:+.3f} y {r[2][1]:.3f} z {r[2][2]:+.3f} n {r[3]}  {len(r[1])} görünüş', sorted(r[1])[:4])
print('BITTI')
