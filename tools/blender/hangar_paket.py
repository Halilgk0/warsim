# Yılbaşı hangarı: pişmiş ham veriden (hangar.blend + ham.npz) oyunun dosyaları. hangar.py "paket" kipinde okunur.
#   hangar.glb        modeller: köşe rengi (COLOR_0, alfa = parlaklık), köşe ışığı (COLOR_1–3), ışık haritası UV'si
#   govde-a/b/c.png   ışık haritası (a: sıra 1–3, b: sıra 4–6, c: ay, süs, ortam), zemin-a/b/c.png; hangar_doku.mjs JPEG yapar
#   hangar.json       ampuller, küme yerleri, kanal ölçekleri
import bpy, json, math, os
import numpy as np

bpy.ops.wm.open_mainfile(filepath=os.path.join(OUT, 'hangar.blend'))
ham = np.load(os.path.join(OUT, 'ham.npz'))
info = json.load(open(os.path.join(OUT, 'ham.json')))
scene = bpy.context.scene

# Kanal ölçeği: altı sıra ortak; değer karekökle 0–1'e sığar (koyuda ince basamak)
def pct(c, q):
    z = ham['t_zemin'][c].astype(np.float32).ravel()
    g = ham['t_govde'][c].astype(np.float32).ravel()
    v = ham['v_ince'][c].astype(np.float32)
    return max(np.percentile(z, q), np.percentile(g[g > 0], q) if (g > 0).any() else 0, np.percentile(v, 99.5))


S = [1.0] * 6 + [float(round(max(0.02, pct(c, 99.7)), 4)) for c in (6, 7, 8)]
print('ölçek', S)


def enc(a, c): return np.sqrt(np.clip(a.astype(np.float32) / S[c], 0, 1))


# ---- dokular
def yaz(name, chans):
    h, w = chans[0].shape
    px = np.ones((h, w, 4), dtype=np.float32)
    for i, a in enumerate(chans): px[:, :, i] = a
    im = bpy.data.images.new(name, w, h, alpha=False, float_buffer=False, is_data=True)
    im.pixels.foreach_set(px.ravel())
    im.filepath_raw = os.path.join(OUT, name + '.png')
    im.file_format = 'PNG'
    im.save()


for k in ('govde', 'zemin'):
    t = ham['t_' + k]
    for j, ad in enumerate('abc'): yaz(f'{k}-{ad}', [enc(t[j * 3 + i], j * 3 + i) for i in range(3)])

# ---- köşe ışığı: aynı köşenin aynı yöne bakan yüzleri ortalanır (gürültü ve köşe sayısı azalır)
for key in ham.files:
    if not key.startswith('v_'): continue
    ob = bpy.data.objects[key[2:]]
    me = ob.data
    n = len(me.loops)
    vi = np.empty(n, dtype=np.int32)
    me.loops.foreach_get('vertex_index', vi)
    nr = np.empty(n * 3, dtype=np.float32)
    me.corner_normals.foreach_get('vector', nr)
    q = np.round(nr.reshape(-1, 3) * 24).astype(np.int64) + 32
    kk = vi.astype(np.int64) * 262144 + q[:, 0] * 4096 + q[:, 1] * 64 + q[:, 2]
    _, inv = np.unique(kk, return_inverse=True)
    cnt = np.bincount(inv)
    L = np.zeros((n, 9), dtype=np.float32)
    for c in range(9):
        a = ham[key][c].astype(np.float64)
        m = (np.bincount(inv, weights=a) / cnt)[inv]
        L[:, c] = np.round(enc(m, c) * 63) / 63      # 64 basamak: küçük parçada ayırt edilmez, dosya küçülür
    if 'Pis' in me.color_attributes: me.color_attributes.remove(me.color_attributes['Pis'])
    for j in range(3):
        at_ = me.color_attributes.new(f'Isik{j}', 'FLOAT_COLOR', 'CORNER')
        a = np.ones((n, 4), dtype=np.float32)
        a[:, :3] = L[:, j * 3:j * 3 + 3]
        at_.data.foreach_set('color', a.ravel())
for ob in bpy.data.objects:
    if ob.type != 'MESH' or ob.name in ('on', 'ampul'): continue
    ob.data.color_attributes.active_color = ob.data.color_attributes['Col']
    ob.data.color_attributes.render_color_index = list(ob.data.color_attributes.keys()).index('Col')
    ob.hide_render = False
    ob.data.materials.clear()

bpy.ops.object.select_all(action='DESELECT')
for ob in bpy.data.objects: ob.select_set(ob.type == 'MESH' and ob.name not in ('on', 'ampul'))
path = os.path.join(OUT, 'hangar.glb')
bpy.ops.export_scene.gltf(filepath=path, use_selection=True, export_format='GLB', export_attributes=False, export_vertex_color='ACTIVE', export_all_vertex_colors=True,
                          export_active_vertex_color_when_no_material=True, export_normals=True, export_apply=False, export_texcoords=True, export_materials='NONE', export_yup=True,
                          export_draco_mesh_compression_enable=True, export_draco_mesh_compression_level=7, export_draco_position_quantization=14,
                          export_draco_normal_quantization=7, export_draco_color_quantization=8, export_draco_texcoord_quantization=13)
# ampuller: Blender (x, y, z) → oyun (x, z, −y)
am = [[b[0], b[2], -b[1], b[3], b[4], b[5]] for b in info['ampul']]
json.dump({'olcek': S, 'r': info['r'], 'kume': info['kume'], 'ampul': am}, open(os.path.join(OUT, 'hangar.json'), 'w'), separators=(',', ':'))
print('paket', os.path.getsize(path))
