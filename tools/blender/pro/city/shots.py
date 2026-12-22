"""Stills of the city. python3 -m city.shots build <file.blend> | python3 -m city.shots <file.blend> <mood> <view,view> <outdir> [height] [samples]"""
import sys, os, math, time
import bpy
from mathutils import Vector
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, HERE)
from city import kit, light

VIEWS = {   # name: (camera, target, lens on a 24 mm tall sensor, aspect w/h)
    'avenue': ((-24.5, -4.6, 2.6), (6, 5.0, 4.2), 19, 9 / 16), 'avenue_w': ((-24.5, -3.2, 3.0), (10, 2.6, 4.0), 17, 16 / 9), 'plaza': ((0.0, -8.6, 6.4), (0, -36, 3.8), 19, 9 / 16), 'plaza_w': ((23.5, -7.0, 9.5), (-3.5, -33, 1.0), 19, 16 / 9),
    'hall': ((0.4, -9.5, 1.9), (0, -62, 11.5), 21, 9 / 16), 'duo': ((0.35, -11.3, 1.4), (-0.12, -18, 1.75), 22, 9 / 16), 'cross': ((-33.0, -1.6, 1.75), (-10, 2.2, 3.9), 20, 9 / 16), 'tony': ((-3.9, -3.4, 1.75), (-7.6, 10, 4.1), 20, 9 / 16), 'map': ((0.0, -128, 104), (0, 6, 0), 27, 16 / 9), 'aerial': ((62, -78, 44), (-6, -4, 0), 24, 16 / 9), 'aerial_v': ((34, -62, 38), (-4, -8, 0), 20, 9 / 16), 'top': ((0, 0.0, 330), (0, 0.01, 0), 34, 16 / 9),
}


# Sun: the plaza faces north and the shops face south, so each is filmed at the hour that lights its fronts.
def camera(name):
    sc = bpy.context.scene; c = bpy.data.objects.get('citycam')
    if c is None: c = bpy.data.objects.new('citycam', bpy.data.cameras.new('citycam')); sc.collection.objects.link(c)
    p, t, l, asp = VIEWS[name]; c.data.sensor_fit = 'VERTICAL'; c.data.sensor_height = 24; c.data.lens = l; c.data.clip_end = 2000; c.location = p; c.rotation_euler = (Vector(t) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); sc.camera = c; return asp


def main():
    A = sys.argv[1:]
    if A[0] == 'build':
        bpy.ops.wm.read_factory_settings(use_empty=True); from city import town; t = time.time(); town.build(); print('objects', len(bpy.data.objects), 'faces', sum(len(m.polygons) for m in bpy.data.meshes), 'build', round(time.time() - t)); bpy.ops.wm.save_as_mainfile(filepath=A[1], compress=False); return
    bpy.ops.wm.open_mainfile(filepath=A[0]); kit.COL.update({c.name: c for c in bpy.data.collections}); sc = bpy.context.scene; mood, views, out = A[1], A[2].split(','), A[3]; H = int(A[4]) if len(A) > 4 else 640; spp = int(A[5]) if len(A) > 5 else 24
    sc.render.engine = 'CYCLES'; c = sc.cycles; c.samples = spp; c.use_denoising = True; c.max_bounces = 7; c.diffuse_bounces = 2; c.glossy_bounces = 3; c.transparent_max_bounces = 12; c.caustics_reflective = c.caustics_refractive = False; c.sample_clamp_indirect = 6; c.use_adaptive_sampling = True; c.adaptive_threshold = 0.03; c.use_light_tree = True; sc.render.use_persistent_data = True
    if os.environ.get('THREADS'): sc.render.threads_mode = 'FIXED'; sc.render.threads = int(os.environ['THREADS'])
    
    for v in views:
        light.apply(mood, 0.3 if v in ('map', 'top', 'aerial', 'aerial_v') else 1.0, None if v in ('plaza', 'plaza_w', 'hall', 'duo') else 58); asp = camera(v); sc.render.resolution_y = H; sc.render.resolution_x = int(H * asp) // 2 * 2; bpy.context.view_layer.update()
        if mood == 'rain': light.rain(sc.camera)
        t = time.time(); sc.render.filepath = os.path.join(out, f'{v}_{mood}.png'); bpy.ops.render.render(write_still=True); print('shot', v, mood, round(time.time() - t), 's', flush=True)


if __name__ == '__main__': main()
