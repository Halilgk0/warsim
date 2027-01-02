# Araçlı uçaksavarın ölü bölgesi (2026-12-22): toplar/<kimlik>.py modelini kurar (toplar.py gibi, Blender nesnesi yapmadan),
# beşiği (pitch) ve namluları (recoil) dönüş ekseni çevresinde 5°'de bir döndürür ve her yönde namluların gövdeye (base)
# değmediği en küçük yükselişi bulur. Dönen kısım (yaw) gövdeye yeni bir yerde değiyorsa onu da yazar (modelleme hatası).
#   blender -t 4 --background --factory-startup --python tools/blender/arac_olu.py -- <kimlik> [--adim=5] [--hassas=0.5]
# Yön (az): 0 = ileri (+z), 90 = sol (+x), 180 = geri, 270 = sağ. Çıktının sonunda OLU_JSON: 360/adim sayı (derece; null = hiç
# ateş edemez). Düzey 2 parçalar (cıvata, perçin) ve bağlantılar (la, lb, lp) sayılmaz.
import math, os, sys, json, time, importlib.util
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import toplar_kit as K  # noqa: E402

args = sys.argv[sys.argv.index('--') + 1:]
GID = args[0]
STEP = float(next((a.split('=', 1)[1] for a in args if a.startswith('--adim=')), 5))
FINE = float(next((a.split('=', 1)[1] for a in args if a.startswith('--hassas=')), 0.5))
T0 = time.time()

spec = importlib.util.spec_from_file_location('top_' + GID, os.path.join(HERE, 'toplar', GID + '.py'))
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
K.HEXNUT_LEGACY = bool(getattr(mod, 'HEXNUT_LEGACY', False))
g = K.Gun(GID, getattr(mod, 'BOYA', None) or mod.PAINT, None)
PITCH = np.array(getattr(mod, 'PITCH', (0.0, 1.0, 0.0)), np.float64)
g.pivots.update({'pitch': tuple(PITCH), 'recoil': tuple(PITCH)})
g.elev = tuple(getattr(mod, 'ELEV', (-5.0, 88.0)))
mod.build(g)
E0, E1 = g.elev
V = np.array(g.V, np.float64)
fpart = np.array(g.fpart, np.int32)
flvl = np.array(g.flvl, np.int32)
names = list(g.parts)
print(f'[{time.time() - T0:5.1f}] kuruldu: {len(V)} köşe, {len(g.F)} yüz, parçalar {names}, ELEV {g.elev}', flush=True)


def faces_of(sel):
    idx = [i for i in range(len(g.F)) if sel(names[fpart[i]]) and flvl[i] < 2]
    polys = [tuple(g.F[i]) for i in idx]
    used = np.unique(np.concatenate([np.array(p) for p in polys])) if polys else np.zeros(0, np.int64)
    remap = -np.ones(len(V), np.int64)
    remap[used] = np.arange(len(used))
    return V[used], [tuple(int(remap[j]) for j in p) for p in polys]


bv, bp = faces_of(lambda n: n == 'base')
mv, mp = faces_of(lambda n: n in ('pitch', 'recoil') or n[:2] == 'ms')
yv, yp = faces_of(lambda n: n == 'yaw')
if not len(bp) or not len(mp):
    print('HATA: base ya da pitch/recoil yüzü yok', flush=True)
    sys.exit(1)
base_bvh = BVHTree.FromPolygons([Vector(p) for p in bv], bp, epsilon=0.0)
print(f'[{time.time() - T0:5.1f}] gövde {len(bp)} yüz, beşik+namlu {len(mp)} yüz, dönen kısım {len(yp)} yüz', flush=True)


def yaw_rot(P, az):
    a = math.radians(az)
    c, s = math.cos(a), math.sin(a)
    out = P.copy()
    out[:, 0] = P[:, 0] * c + P[:, 2] * s
    out[:, 2] = -P[:, 0] * s + P[:, 2] * c
    return out


def elev_rot(P, el):
    # Oyun beşiği pitch.rotation.x = -θ ile kaldırır: (dy, dz) -> (dy cos + dz sin, -dy sin + dz cos)
    t = math.radians(el)
    c, s = math.cos(t), math.sin(t)
    d = P - PITCH
    out = P.copy()
    out[:, 1] = PITCH[1] + d[:, 1] * c + d[:, 2] * s
    out[:, 2] = PITCH[2] - d[:, 1] * s + d[:, 2] * c
    return out


def hits(P, polys):
    t = BVHTree.FromPolygons([Vector(p) for p in P], polys, epsilon=0.0)
    return base_bvh.overlap(t)


def blocked(az, el):
    return len(hits(yaw_rot(elev_rot(mv, el), az), mp)) > 0


table = []
n = int(round(360 / STEP))
for k in range(n):
    az = k * STEP
    if not blocked(az, E0):
        table.append(E0)
        continue
    if blocked(az, E1):
        table.append(None)
        continue
    lo, hi = E0, E1
    while hi - lo > FINE:
        mid = (lo + hi) / 2
        if blocked(az, mid):
            lo = mid
        else:
            hi = mid
    # Tekdüze değilse (daha yüksekte yine değiyorsa) uyar
    bad = [e for e in (hi + 5, hi + 15, (hi + E1) / 2) if e < E1 and blocked(az, e)]
    table.append(round(hi + 0.5, 1))
    if bad:
        print(f'UYARI az {az:5.1f}: {hi:.1f}° üstünde de değiyor ({", ".join(f"{e:.0f}°" for e in bad)})', flush=True)
print(f'[{time.time() - T0:5.1f}] ölü bölge tamam', flush=True)

# Dönen kısım: dinlenme duruşundaki temaslar (taret bileziği) dışında yeni bir gövde yüzüne değiyor mu. Değen yüzeyler
# (bileziğin oturduğu düzlem, gövdedeki halkanın iç yüzü) sayılmasın diye dönen kısım 4 mm kaldırılır ve eksene doğru %0,5 daraltılır
if len(yp):
    yv = yv.copy()
    yv[:, 0] *= 0.995
    yv[:, 2] *= 0.995
    yv[:, 1] += 0.004
    # Bilezik bölgesi: dönen kısmın en alt 10 cm'lik bandının yarıçapı içindeki ve o yükseklikteki gövde yüzleri oturma yeridir
    ymin = float(yv[:, 1].min())
    band = yv[yv[:, 1] < ymin + 0.10]
    rr = float(np.hypot(band[:, 0], band[:, 2]).max()) + 0.03
    cen = np.array([bv[list(p)].mean(0) for p in bp])
    # Bileziğin içindeki gövde yüzleri (pim, yatak, taret sepeti altındaki kısımlar) her yükseklikte sayılmaz: dönen kısmın
    # bileziğin dışına taşan yeri (taret çıkıntısı, kalkan, namlular) gövdedeki kapağa, kutuya, kabine çarpıyor mu, ona bakılır
    seat = np.hypot(cen[:, 0], cen[:, 2]) < rr
    print(f'bilezik bölgesi: yarıçap {rr:.2f} m, taban {ymin:.2f} m ({int(seat.sum())} gövde yüzü sayılmaz)', flush=True)
    ref = {a for a, _ in hits(yv, yp)}
    for k in range(n):
        az = k * STEP
        if az == 0:
            continue
        new = {a for a, _ in hits(yaw_rot(yv, az), yp) if not seat[a]} - ref
        if new:
            pts = np.array([bv[list(bp[i])].mean(0) for i in list(new)[:200]])
            c = pts.mean(0)
            print(f"DONEN KISIM DEGIYOR az {az:5.1f}: {len(new)} gövde yüzü, ortası x {c[0]:.2f} y {c[1]:.2f} z {c[2]:.2f} (eksenden {math.hypot(c[0], c[2]):.2f} m)", flush=True)

print('az  en_kucuk_yukselis')
for k, v in enumerate(table):
    print(f'{k * STEP:5.1f}  {"ATES YOK" if v is None else f"{v:5.1f}"}')
free = sum(1 for v in table if v is not None and v <= E0)
print(f'serbest yön: {free}/{n}; ELEV {E0}..{E1}')
print('OLU_JSON', json.dumps({'id': GID, 'step': STEP, 'elev': [E0, E1], 'min': table}))
