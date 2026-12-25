# Delikleri kırmızıyla gösterir: blender -b --python tools/blender/delik_resmi.py -- <glb> <klasör> <düzey> <az:el[:x:y:z:r]> ...   (x y z oyun ekseni, r yarıçap)
import bpy, sys, os, math
import numpy as np
from mathutils import Vector
a = sys.argv[sys.argv.index('--') + 1:]
GLB, O, LV = a[0], a[1], a[2].split(',')
os.makedirs(O, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
bpy.ops.import_scene.gltf(filepath=GLB)
me = [o for o in sc.objects if o.type == 'MESH']
sc.render.engine = 'BLENDER_WORKBENCH'
sh = sc.display.shading
sh.light = 'STUDIO'; sh.color_type = 'SINGLE'; sh.single_color = (0.55, 0.53, 0.40); sh.show_cavity = False
sc.display.render_aa = 'OFF'
sc.render.film_transparent = True
W, H = 1500, 960
sc.render.resolution_x, sc.render.resolution_y = W, H
sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
cam.data.type = 'ORTHO'; cam.data.clip_end = 100


def ciz(cull):
    sh.show_backface_culling = cull
    f = os.path.join(O, '_t.png'); sc.render.filepath = f
    bpy.ops.render.render(write_still=True)
    im = bpy.data.images.load(f, check_existing=False)
    A = np.empty(W * H * 4, np.float32); im.pixels.foreach_get(A); bpy.data.images.remove(im)
    return A.reshape(H, W, 4)


for lv in LV:
    sfx = {'yakin': '', 'orta': '-orta', 'lod': '-lod'}[lv]
    pts = []
    for o in me:
        nm = o.name.split('.')[0]
        ok = nm.endswith(sfx) if sfx else not (nm.endswith('-orta') or nm.endswith('-lod'))
        o.hide_render = not ok
        if ok: pts += [o.matrix_world @ Vector(c) for c in o.bound_box]
    lo = Vector([min(p[i] for p in pts) for i in range(3)]); hi = Vector([max(p[i] for p in pts) for i in range(3)])
    for n, v in enumerate(a[3:]):
        t = [float(q) for q in v.split(':')]
        az, e = math.radians(t[0]), math.radians(t[1])
        d = Vector((math.cos(az) * math.cos(e), math.sin(az) * math.cos(e), math.sin(e)))
        if len(t) > 5:
            c, size = Vector((t[2], -t[4], t[3])), 2 * t[5]
        else:
            c, size = (lo + hi) / 2, (hi - lo).length * 0.86
        cam.data.ortho_scale = size
        cam.location = c + d * 20; cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
        A, Bx = ciz(True), ciz(False)
        D = (Bx[..., 3] > 0.5) & ~(A[..., 3] > 0.5)
        A[D] = (1, 0, 0, 1)
        A[A[..., 3] < 0.5] = (0.72, 0.78, 0.82, 1)
        im = bpy.data.images.new('s', W, H); im.pixels.foreach_set(A.reshape(-1).astype(np.float32))
        im.filepath_raw = os.path.join(O, f'd_{lv}_{n}.png'); im.file_format = 'PNG'; im.save(); bpy.data.images.remove(im)
        print('DELIK', lv, n, v, int(D.sum()))
print('BITTI')
