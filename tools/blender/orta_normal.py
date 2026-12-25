# Biten bir top/araç glb'sinin -orta ve -lod ağlarında gölge normallerini yeniden hesaplar; yakın ağlar, geometri, UV ve düğümler aynı.
#   blender -t 4 --background --factory-startup --python orta_normal.py -- <giris.glb> <cikis.glb> [ortaDer=50] [lodDer=60] [birDer=12]
# Neden: toplar.py'nin COLLAPSE seyreltmesi keskin kenar işaretlerinin çoğunu düşürüyor, sonrasında yeniden işaretlenmiyor; seyrek
# ağ bütünüyle yumuşak gölgeleniyor (type94'ün kasa tabanı arkaya doğru kararıyordu; ölçü: normal_bak.py).
# Yol: her üçgen köşesinin normali = aynı noktadaki, yönü eşik açıdan az farklı yüzlerin alan × köşe açısı ağırlıklı ortalaması. Geniş
# düz yüz düz kalır, dilimli silindir yumuşak kalır, kutu köşesi keskin kalır. Aynı noktada birbirine birDer'den yakın çıkan normaller
# ortalamalarına indirilir: GPU köşe sayısı boşuna artmasın.
import bpy, math, os, sys
import numpy as np

a = sys.argv[sys.argv.index('--') + 1:]
SRC, DST = os.path.abspath(a[0]), os.path.abspath(a[1])
ESIK = {'-orta': float(a[2]) if len(a) > 2 else 50.0, '-lod': float(a[3]) if len(a) > 3 else 60.0}
BIR = math.cos(math.radians(float(a[4]) if len(a) > 4 else 12.0))
assert SRC != DST
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=SRC)


def duzelt(me, der):
    nf, nl, nv = len(me.polygons), len(me.loops), len(me.vertices)
    co = np.zeros(nv * 3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
    li = np.zeros(nl, np.int64); me.loops.foreach_get('vertex_index', li)
    lt = np.zeros(nf, np.int64); me.polygons.foreach_get('loop_total', lt)
    ls = np.zeros(nf, np.int64); me.polygons.foreach_get('loop_start', ls)
    assert (lt == 3).all() and (ls == np.arange(nf) * 3).all()
    P = co[li].reshape(-1, 3, 3).astype(np.float64)
    cr = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])
    L = np.linalg.norm(cr, axis=1)
    fn = cr / np.maximum(L, 1e-14)[:, None]
    ang = np.zeros((nf, 3))
    for k in range(3):
        u, v = P[:, (k + 1) % 3] - P[:, k], P[:, (k + 2) % 3] - P[:, k]
        c = np.einsum('ij,ij->i', u, v) / np.maximum(np.linalg.norm(u, axis=1) * np.linalg.norm(v, axis=1), 1e-14)
        ang[:, k] = np.arccos(np.clip(c, -1, 1))
    w = (L[:, None] * 0.5 * ang).ravel() + 1e-15
    N = np.repeat(fn, 3, axis=0)
    _, pid = np.unique(co[li], axis=0, return_inverse=True)
    pid = pid.ravel()
    order = np.argsort(pid, kind='stable')
    cut = np.nonzero(np.diff(pid[order]))[0] + 1
    ct = math.cos(math.radians(der))
    out = np.zeros((nl, 3))
    for grp in np.split(order, cut):
        n = N[grp]
        q = (((n @ n.T) >= ct) * w[grp][None, :]) @ n
        q /= np.maximum(np.linalg.norm(q, axis=1), 1e-14)[:, None]
        kalan = list(np.argsort(-w[grp]))     # ağır (geniş) yüzden başlayarak topla
        while kalan:
            i = kalan[0]
            es = [k for k in kalan if k == i or q[i] @ q[k] >= BIR]   # alansız üçgenin normali 0: kendisiyle de eşleşmez
            m = (q[es] * w[grp][es][:, None]).sum(0)
            out[grp[es]] = m / max(np.linalg.norm(m), 1e-14)
            kalan = [k for k in kalan if k not in es]
    ln = np.linalg.norm(out, axis=1)
    out = np.where((ln > 1e-14)[:, None], out / np.maximum(ln, 1e-14)[:, None], np.array([0.0, 0.0, 1.0]))
    if 'custom_normal' in me.attributes:
        me.attributes.remove(me.attributes['custom_normal'])
    me.shade_smooth()
    me.normals_split_custom_set([tuple(v) for v in out])


for o in sorted((o for o in bpy.data.objects if o.type == 'MESH'), key=lambda o: o.name):
    suf = next((s for s in ESIK if o.name.endswith(s)), None)
    if suf and len(o.data.polygons):
        duzelt(o.data, ESIK[suf])
        print('DUZELDI', o.name, len(o.data.polygons), 'esik', ESIK[suf])

bpy.ops.object.select_all(action='SELECT')
os.makedirs(os.path.dirname(DST), exist_ok=True)
# toplar.py'deki dışa aktarımın aynısı
bpy.ops.export_scene.gltf(
    filepath=DST, export_format='GLB', use_selection=True, export_yup=True, export_apply=True, export_materials='NONE',
    export_texcoords=True, export_normals=True, export_vertex_color='NONE',
    export_draco_mesh_compression_enable=True, export_draco_mesh_compression_level=6,
    export_draco_position_quantization=14, export_draco_normal_quantization=10, export_draco_texcoord_quantization=12,
)
print('YAZILDI', DST, os.path.getsize(DST))
