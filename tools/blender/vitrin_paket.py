# Sergi hangarı: pişmiş ham veriden (vitrin.blend + ham.npz) oyunun dosyaları. vitrin.py "paket" kipinde okunur.
#   vitrin.glb        modeller: köşe rengi (COLOR_0, alfa = parlaklık), köşe ışığı (COLOR_1: gün, lamba, dip), ışık haritası UV'si
#   govde.png, zemin.png   ışık haritaları (r gün, g lamba, b dip; karekökle), vitrin_doku.mjs JPEG yapar
#   vitrin.json       kanal ölçekleri, eşya kümeleri
bpy.ops.wm.open_mainfile(filepath=os.path.join(OUT, 'vitrin.blend'))
ham = np.load(os.path.join(OUT, 'ham.npz'))
info = json.load(open(os.path.join(OUT, 'ham.json')))


def pct(c, q):
    z, g, v = (ham[k][c].astype(np.float32).ravel() for k in ('t_zemin', 't_govde', 'v_ince'))
    return max(np.percentile(z, q), np.percentile(g[g > 0], q), np.percentile(v, 99.0))


S = [float(round(max(0.02, pct(c, 99.6)), 4)) for c in range(CH)]
print('ölçek', S)


def enc(a, c): return np.sqrt(np.clip(a.astype(np.float32) / S[c], 0, 1))


for k in ('govde', 'zemin'):
    t = ham['t_' + k]
    h, w = t[0].shape
    px = np.ones((h, w, 4), dtype=np.float32)
    for c in range(CH): px[:, :, c] = enc(t[c], c)
    im = bpy.data.images.new(k, w, h, alpha=False, float_buffer=False, is_data=True)
    im.pixels.foreach_set(px.ravel())
    im.filepath_raw = os.path.join(OUT, k + '.png')
    im.file_format = 'PNG'
    im.save()




def yuzeyler(me):
    """Köşe başına yüzeyin katı (COLOR_1 alfası): kat / 15."""
    f = np.empty(len(me.polygons), dtype=np.int32)
    me.attributes['malz'].data.foreach_get('value', f)
    t = np.empty(len(me.polygons), dtype=np.int32)
    me.polygons.foreach_get('loop_total', t)
    return np.repeat(f, t) / 15


# Köşe ışığı: aynı köşenin aynı yöne bakan yüzleri ortalanır (gürültü ve köşe sayısı azalır)
for key in ham.files:
    if not key.startswith('v_'): continue
    me = bpy.data.objects[key[2:]].data
    n = len(me.loops)
    vi = np.empty(n, dtype=np.int32)
    me.loops.foreach_get('vertex_index', vi)
    nr = np.empty(n * 3, dtype=np.float32)
    me.corner_normals.foreach_get('vector', nr)
    q = np.round(nr.reshape(-1, 3) * 24).astype(np.int64) + 32
    kk = vi.astype(np.int64) * 262144 + q[:, 0] * 4096 + q[:, 1] * 64 + q[:, 2]
    _, inv = np.unique(kk, return_inverse=True)
    cnt = np.bincount(inv)
    a = np.ones((n, 4), dtype=np.float32)
    for c in range(CH):
        m = (np.bincount(inv, weights=ham[key][c].astype(np.float64)) / cnt)[inv]
        a[:, c] = np.round(enc(m, c) * 63) / 63
    a[:, 3] = yuzeyler(me)
    if 'Pis' in me.color_attributes: me.color_attributes.remove(me.color_attributes['Pis'])
    me.color_attributes.new('Isik0', 'FLOAT_COLOR', 'CORNER').data.foreach_set('color', a.ravel())
me = bpy.data.objects['govde'].data
a = np.ones((len(me.loops), 4), dtype=np.float32)
a[:, 3] = yuzeyler(me)
me.color_attributes.new('Isik0', 'FLOAT_COLOR', 'CORNER').data.foreach_set('color', a.ravel())
AT = [o for o in bpy.data.objects if o.type == 'MESH']
for ob in AT:
    for n in ('sik', 'malz'): ob.data.attributes.remove(ob.data.attributes[n])
for ob in AT:
    ob.data.color_attributes.active_color = ob.data.color_attributes['Col']
    ob.data.color_attributes.render_color_index = list(ob.data.color_attributes.keys()).index('Col')
    ob.hide_render = False
    ob.data.materials.clear()
bpy.ops.object.select_all(action='DESELECT')
for ob in AT: ob.select_set(True)
path = os.path.join(OUT, 'vitrin.glb')
bpy.ops.export_scene.gltf(filepath=path, use_selection=True, export_format='GLB', export_attributes=False, export_vertex_color='ACTIVE', export_all_vertex_colors=True,
                          export_active_vertex_color_when_no_material=True, export_normals=True, export_apply=False, export_texcoords=True, export_materials='NONE', export_yup=True,
                          export_draco_mesh_compression_enable=True, export_draco_mesh_compression_level=7, export_draco_position_quantization=14,
                          export_draco_normal_quantization=7, export_draco_color_quantization=8, export_draco_texcoord_quantization=14)
json.dump({'olcek': S, 'r': info['r'], 'kume': info['kume']}, open(os.path.join(OUT, 'vitrin.json'), 'w'), separators=(',', ':'))
print('paket', os.path.getsize(path), info['ucgen'])
