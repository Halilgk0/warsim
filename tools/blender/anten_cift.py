# Orta ve uzak görünüşte seyreltmenin tek yüzlü üçgene indirdiği ince direkleri (anten, telsiz çubuğu) bulur ve tersini ekler: oyun arka
# yüzleri çizmediği için böyle bir anten yarı yönlerden kaybolur. Çıktısı orta_aktar.mjs ile asıl dosyaya geçer; sonra orta_normal.py.
#   blender -t 4 --background --factory-startup --python tools/blender/anten_cift.py -- <giriş.glb> [çıkış.glb]     (çıkış yoksa yalnız sayar)
import os, sys
import bpy, bmesh
from mathutils import Vector
a = sys.argv[sys.argv.index('--') + 1:]
SRC, DST = os.path.abspath(a[0]), (os.path.abspath(a[1]) if len(a) > 1 else None)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=SRC)
for o in [o for o in bpy.context.scene.objects if o.type == 'MESH' and o.name.endswith(('-orta', '-lod'))]:
    bm = bmesh.new()
    bm.from_mesh(o.data)
    uv = bm.loops.layers.uv.active
    W = o.matrix_world
    ince = []
    for f in bm.faces:
        P = [W @ v.co for v in f.verts]
        boy = max((p - q).length for p in P for q in P)
        en = 2 * f.calc_area() / max(boy, 1e-9)
        if boy > 0.6 and en < 0.02 and abs(max(P, key=lambda p: p.z).z - min(P, key=lambda p: p.z).z) > 0.7 * boy:      # uzun, ince, dikçe
            ince.append((f, P))
    # Yakındaki ince yüzlerin yön toplamı alanlarına yakınsa direk tek yüzlüdür
    ekle = []
    for f, P in ince:
        c = sum(P, Vector()) / 3
        grup = [(g, Q) for g, Q in ince if (sum(Q, Vector()) / 3 - c).length < 0.35 and min((p - q).length for p in P for q in Q) < 0.05]
        top = sum((g.normal * g.calc_area() for g, _ in grup), Vector())
        ar = sum(g.calc_area() for g, _ in grup)
        if ar and top.length / ar > 0.45:
            ekle.append(f)
    print('ANTEN', o.name, 'ince yuz', len(ince), 'tek yuzlu', len(ekle), [tuple(round(x, 2) for x in max((W @ v.co for v in f.verts), key=lambda p: p.z)) for f in ekle][:6])
    if DST and ekle:
        for f in ekle:
            vs = [bm.verts.new(v.co) for v in f.verts]
            yeni = bm.faces.new(list(reversed(vs)))
            yeni.smooth, yeni.material_index = f.smooth, f.material_index
            if uv:
                ters = [l[uv].uv.copy() for l in f.loops][::-1]
                for l, u in zip(yeni.loops, ters):
                    l[uv].uv = u
        bm.to_mesh(o.data)
        o.data.update()
    bm.free()
if DST:
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.export_scene.gltf(
        filepath=DST, export_format='GLB', use_selection=True, export_yup=True, export_apply=True, export_materials='NONE',
        export_texcoords=True, export_normals=True, export_vertex_color='NONE',
        export_draco_mesh_compression_enable=True, export_draco_mesh_compression_level=6,
        export_draco_position_quantization=14, export_draco_normal_quantization=10, export_draco_texcoord_quantization=12,
    )
    print('YAZILDI', DST, os.path.getsize(DST))
