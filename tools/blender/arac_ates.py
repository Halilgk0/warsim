# Araçlı uçaksavarın ateş hattı (2026-12-23): ölü bölge (arac_olu.py) yalnız namlunun gövdeye değip değmediğine bakar; bu betik
# namlu ağızlarından (TIPS, yoksa TIP; ikisi de beşik eksenine göre) namlu doğrultusunda ışın atar ve mermi yolunun gövdeye (base: kabin, kaput, motor güvertesi,
# çamurluk) çarpmadığı en küçük yükselişi her yönde bulur. Çıktı arac_veri.mjs'in okuduğu ates.txt biçimindedir ("az değer").
#   blender -t 4 --background --factory-startup --python tools/blender/arac_ates.py -- <kimlik> [--adim=5] [--hassas=0.5] > <çıktı>/ates.txt
# Yön (az): 0 = ileri (+z), 90 = sol (+x). Düzey 2 parçalar (cıvata, perçin) ve bağlantılar sayılmaz. Dönen kısım sayılmaz: namlu
# ağızları onun dışındadır. Cam (ayna, lamba camı) sayılmaz. Çıktıyı uygulamadan önce yüksek çıkan yönlere --yaz=az,el ile bak:
# merminin keseceği ince parçalar (ayna kolu, anten) engel değildir, o yönleri elle düzelt (M16: 10°'deki ayna kolu).
import math, os, sys, importlib.util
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
REACH = 40.0
DBG = next((a.split('=', 1)[1] for a in args if a.startswith('--yaz=')), None)   # --yaz=az,el: o duruşta çarpılan yüzleri yazar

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
TIPS = np.array(getattr(mod, 'TIPS', None) or [getattr(mod, 'TIP')], np.float64)
V = np.array(g.V, np.float64)
fpart = np.array(g.fpart, np.int32)
flvl = np.array(g.flvl, np.int32)
names = list(g.parts)
idx = [i for i in range(len(g.F)) if names[fpart[i]] == 'base' and flvl[i] < 2 and g.fcls[i] != K.GLASS]
polys = [tuple(g.F[i]) for i in idx]
used = np.unique(np.concatenate([np.array(p) for p in polys]))
remap = -np.ones(len(V), np.int64)
remap[used] = np.arange(len(used))
bvh = BVHTree.FromPolygons([Vector(p) for p in V[used]], [tuple(int(remap[j]) for j in p) for p in polys], epsilon=0.0)
fcls = [g.fcls[i] for i in idx]


def blocked(az, el):
    a, t = math.radians(az), math.radians(el)
    ca, sa, ce, se = math.cos(a), math.sin(a), math.cos(t), math.sin(t)
    d = Vector((ce * sa, se, ce * ca))
    for tip in TIPS:
        dy, dz = tip[1], tip[2]   # TIPS beşik eksenine (PITCH) göre
        y = PITCH[1] + dy * ce + dz * se
        z = PITCH[2] - dy * se + dz * ce
        x = PITCH[0] + tip[0]
        o = Vector((x * ca + z * sa, y, -x * sa + z * ca))
        h = bvh.ray_cast(o, d, REACH)
        if h[0] is not None:
            if DBG:
                print(f'namlu {tuple(tip)}: çarpma x {h[0].x:.2f} y {h[0].y:.2f} z {h[0].z:.2f} ({h[3]:.2f} m), sınıf {fcls[h[2]]}, ağız y {o.y:.2f}', file=sys.stderr)
            else:
                return True
    return False

if DBG:
    a_, e_ = (float(v) for v in DBG.split(','))
    blocked(a_, e_)
    sys.exit(0)


n = int(round(360 / STEP))
worst = E0
for k in range(n):
    az = k * STEP
    if not blocked(az, E0):
        v = E0
    else:
        lo, hi = E0, E1
        while hi - lo > FINE:
            mid = (lo + hi) / 2
            if blocked(az, mid):
                lo = mid
            else:
                hi = mid
        v = round(hi + 0.5, 1)
    worst = max(worst, v)
    print(f'{int(round(az))} {v}')
print(f'# {GID}: {len(TIPS)} namlu ağzı, ELEV {E0}..{E1}, en kötü {worst}', file=sys.stderr)
