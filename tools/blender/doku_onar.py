# Pişirmenin parça sınırı hatasını önbellekte onarır (toplar.py: parçalar sırayla, 8 px payla pişer; UV adaları arası 3,7 px: sonra pişen
# parçanın payı önceki parçanın ada kenarına ve ince adalarına yazar). glb'nin yakın parçaları UV'de taranır, her pikselin gerçek yüzü bulunur;
# uyuşmayan piksel verisini aynı bileşendeki 3B'de en yakın doğru pikselden alır, çevresindeki 3 piksellik pay da onunla dolar.
#   blender -b --python tools/blender/doku_onar.py -- <klasör> <kimlik> <çıktı.npz>      ardından: toplar.py -- <klasör> <kimlik> --doku=2048 --boya=<çıktı.npz>
import bpy, sys
import numpy as np
from mathutils.kdtree import KDTree
a = sys.argv[sys.argv.index('--') + 1:]
O, G, DST = a[0], a[1], a[2]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=f'{O}/{G}.glb')
z = np.load(f'{O}/_ara.npz'); c = {k: z[k].copy() for k in z.files}
pid = c['pid']; T = pid.shape[0]
P3 = np.stack([c['x'], c['y'], c['z']], -1); N3 = np.stack([c['nx'], c['ny'], c['nz']], -1)
own = np.zeros((T, T), np.int16); cnt = np.zeros((T, T), np.int16); comp = np.full((T, T), -1, np.int32)
pos = np.zeros((T, T, 3), np.float32); fn = np.zeros((T, T, 3), np.float32); boy = np.zeros((T, T), np.float32)   # boy: pikselin yüzeydeki boyu (m)
names = [o.name for o in bpy.context.scene.objects if o.type == 'MESH' and not o.name.endswith(('-orta', '-lod'))]
nc = 0
for k, nm in enumerate(names, 1):
    o = bpy.data.objects[nm]; me = o.data; me.calc_loop_triangles(); nt = len(me.loop_triangles)
    uv = np.zeros(len(me.loops) * 2, np.float32); me.uv_layers.active.data.foreach_get('uv', uv); uv = uv.reshape(-1, 2) * T
    lt = np.zeros(nt * 3, np.int32); me.loop_triangles.foreach_get('loops', lt); lt = lt.reshape(-1, 3)
    vt = np.zeros(nt * 3, np.int32); me.loop_triangles.foreach_get('vertices', vt); vt = vt.reshape(-1, 3)
    co = np.zeros(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
    M = np.array(o.matrix_world, np.float32); co = co @ M[:3, :3].T + M[:3, 3]; co = np.stack([co[:, 0], co[:, 2], -co[:, 1]], -1)
    n = np.cross(co[vt[:, 1]] - co[vt[:, 0]], co[vt[:, 2]] - co[vt[:, 0]]); a3 = np.linalg.norm(n, axis=1); n /= np.maximum(a3, 1e-12)[:, None]
    # bileşenler: köşeler 0,5 mm'de birleşir
    _, vid = np.unique(np.rint(co * 2000).astype(np.int64), axis=0, return_inverse=True); vid = vid.ravel()
    par = list(range(int(vid.max()) + 1))
    def kok(i):
        while par[i] != i: par[i] = par[par[i]]; i = par[i]
        return i
    for p, q, r in vid[vt]:
        p, q, r = kok(p), kok(q), kok(r); m = min(p, q, r); par[p] = par[q] = par[r] = m
    cid = np.array([kok(i) for i in range(len(par))])[vid[vt[:, 0]]] + nc; nc += len(par)
    U = uv[lt]
    for i in range(nt):
        A, B, C = U[i]
        x0, x1 = int(np.ceil(min(A[0], B[0], C[0]) - 0.5)), int(np.floor(max(A[0], B[0], C[0]) - 0.5))
        y0, y1 = int(np.ceil(min(A[1], B[1], C[1]) - 0.5)), int(np.floor(max(A[1], B[1], C[1]) - 0.5))
        x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, T - 1), min(y1, T - 1)
        if x1 < x0 or y1 < y0: continue
        d = (B[1] - C[1]) * (A[0] - C[0]) + (C[0] - B[0]) * (A[1] - C[1])
        if abs(d) < 1e-9: continue
        bp = (a3[i] / abs(d)) ** 0.5
        X, Y = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
        w0 = ((B[1] - C[1]) * (X - C[0]) + (C[0] - B[0]) * (Y - C[1])) / d
        w1 = ((C[1] - A[1]) * (X - C[0]) + (A[0] - C[0]) * (Y - C[1])) / d
        m = (w0 >= -1e-6) & (w1 >= -1e-6) & (w0 + w1 <= 1 + 1e-6)
        if not m.any(): continue
        yy, xx = np.nonzero(m); yy += y0; xx += x0; ww0, ww1 = w0[m], w1[m]
        own[yy, xx] = k; cnt[yy, xx] += 1; comp[yy, xx] = cid[i]; fn[yy, xx] = n[i]; boy[yy, xx] = bp
        pos[yy, xx] = ww0[:, None] * co[vt[i, 0]] + ww1[:, None] * co[vt[i, 1]] + (1 - ww0 - ww1)[:, None] * co[vt[i, 2]]
exp = np.zeros(len(names) + 1, pid.dtype)
for k in range(1, len(names) + 1):
    u, q = np.unique(pid[own == k], return_counts=True); exp[k] = u[q.argmax()]
print('PID', dict(zip(names, exp[1:].tolist())))
dist = np.linalg.norm(P3 - pos, axis=-1)
good = (own > 0) & (pid == exp[own]) & (dist < np.maximum(0.012, 1.5 * boy))      # glb'nin UV'si ~1/4 piksel yuvarlanır (Draco)
bad = (own > 0) & ~good
cift = bad & (cnt > 1) & (pid == exp[own])
print('SAHIPLI', int((own > 0).sum()), 'dogru', int(good.sum()), 'yanlis', int(bad.sum()), 'ust uste UV', int((cnt > 1).sum()), 'ust uste ve uyusmaz', int(cift.sum()))
bad &= ~cift                                                 # iki yüzün paylaştığı piksel: pişen hangisiyse kalır
K = ['C', 'cls', 'pat', 'smooth', 'edge', 'AO', 'AOS', 'WX', 'WY', 'WZ', 'WR']
by, bx = np.nonzero(bad); gy, gx = np.nonzero(good)
src = np.full(len(by), -1, np.int64); gc, bc = comp[gy, gx], comp[by, bx]
order = np.argsort(gc, kind='stable'); gs = gc[order]
yok = 0
for cc in np.unique(bc):
    l, h = np.searchsorted(gs, cc), np.searchsorted(gs, cc, 'right'); idx = order[l:h]; w = np.nonzero(bc == cc)[0]
    if not len(idx):
        # bileşenin hiç doğru pikseli yok (küçücük parça bütünüyle örtülmüş): aynı parçada 3B'de en yakın, benzer yöne bakan doğru piksel
        yok += len(w); q0 = pos[by[w], bx[w]].mean(0)
        idx = np.nonzero((own[gy, gx] == own[by[w[0]], bx[w[0]]]) & (np.abs(P3[gy, gx] - q0).max(1) < 0.12))[0]
        print('  yetim bilesen', names[own[by[w[0]], bx[w[0]]] - 1], 'piksel', len(w), 'yer', q0.round(3).tolist(), 'normal', fn[by[w[0]], bx[w[0]]].round(2).tolist(), 'cevrede dogru', len(idx))
        if not len(idx): continue
    kd = KDTree(len(idx)); G3 = P3[gy[idx], gx[idx]]
    for j, p in enumerate(G3): kd.insert(p, j)
    kd.balance()
    for t in w:
        r = kd.find_n(pos[by[t], bx[t]], 24); f = fn[by[t], bx[t]]
        s = next((q[1] for q in r if float(N3[gy[idx[q[1]]], gx[idx[q[1]]]] @ f) > 0.6), r[0][1])
        src[t] = idx[s]
print('ONARILAN', int((src >= 0).sum()), 'bileseni butunuyle yanlis (cevreden)', yok)
m = src >= 0; Y, X, SY, SX = by[m], bx[m], gy[src[m]], gx[src[m]]
for k in K: c[k][Y, X] = c[k][SY, SX]
for i, k in enumerate('xyz'): c[k][Y, X] = pos[Y, X, i]
for k in ('nx', 'ny', 'nz'): c[k][Y, X] = c[k][SY, SX]
c['NT'][Y, X] = (0, 0, 1); c['pid'][Y, X] = exp[own[Y, X]]; c['cover'][Y, X] = True
tam = (own > 0); tam[by[~m], bx[~m]] = False                  # kaynağı olmayanlar pay gibi dolmaz, pişen değer kalır
# ada payı: yalnız onarılan piksellerin çevresi, en yakın adadan (3 piksel); gerisi pişirmenin kendi payı
IY, IX = np.meshgrid(np.arange(T), np.arange(T), indexing='ij'); sy, sx = IY.copy(), IX.copy(); dolu = tam.copy(); eski = (own > 0) & ~tam
d2 = np.where(dolu, 0, 1 << 30).astype(np.int64)
for adim in range(4):
    b2, by2, bx2 = d2.copy(), sy.copy(), sx.copy()
    for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0), (1, 1), (1, -1), (-1, 1), (-1, -1)):
        nsy, nsx, ok = np.roll(sy, (dy, dx), (0, 1)), np.roll(sx, (dy, dx), (0, 1)), np.roll(dolu, (dy, dx), (0, 1))
        e = np.where(ok, (nsy - IY) ** 2 + (nsx - IX) ** 2, 1 << 30); t = e < b2
        b2[t], by2[t], bx2[t] = e[t], nsy[t], nsx[t]
    d2, sy, sx = b2, by2, bx2; dolu = d2 < (1 << 30)
onar = np.zeros((T, T), bool); onar[by[m], bx[m]] = True
pay = dolu & ~tam & ~eski & (d2 <= 9) & onar[sy, sx]
deg = int((np.linalg.norm(P3 - P3[sy, sx], axis=-1)[pay] > 0.03).sum())
Y, X = np.nonzero(pay); SY, SX = sy[Y, X], sx[Y, X]
for k in K + ['x', 'y', 'z', 'nx', 'ny', 'nz', 'NT', 'pid', 'cover']: c[k][Y, X] = c[k][SY, SX]
print('PAY pikseli', len(Y), 'baska adaya gecen', deg)
np.savez(DST, **c)
print('YAZILDI', DST)
