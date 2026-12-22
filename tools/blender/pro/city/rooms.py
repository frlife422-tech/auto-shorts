"""Interiors runner. python3 -m city.rooms build <place> <file.blend> [street.blend] | still <file.blend> <place> <mood> <view,view> <outdir> [height] [samples] | check <file.blend>"""
import sys, os, math, time, importlib
import bpy
from mathutils import Vector
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, HERE)
from city import kit, light

F0 = 0.12        # shop floor above the pavement datum
PLACES = {       # name: (module, building args)
    'tony': ('tony', (-12, 10, F0)), 'gym': ('gym', (-41, 10, F0)), 'mart': ('mart', (11, 10, F0)), 'home': ('home', (-53, 10, F0))}


def place(n): return importlib.import_module('city.' + PLACES[n][0])


def cast(n):
    """Actors of the vertical still, posed before the set is built."""
    from city import people; import chars; from city.people import put_person
    m, o = place(n), PLACES[n][1]; clips = chars.load_clips(); kit.CURRENT[0] = 'people'
    for q in m.DUO:
        who, clip, fr, loc, rz, emo, lk = q[:7]; k = dict(q[7]) if len(q) > 7 else {}
        if 'seat' in k: k['seat'] += o[2]
        put_person(who, k.pop('look', None), clip, fr, tuple(a + b for a, b in zip(o, loc)), rz, emo, lk, clips=clips, **k)


def shell(n):
    """Only this place's own building, straight from the town plan."""
    from city import town, buildings as B; X = B.building; hit = {'home': 'home', 'gym': 'gym', 'tony': 'tony', 'mart': 'mart'}[n]
    class Stop(Exception): pass
    def one(name, *a, **k):
        if name == hit: X(name, *a, **k); raise Stop
    B.building = one; town.B.building = one
    try: town.shops()
    except Stop: pass
    B.building = town.B.building = X


def camera(n, v):
    m, o = place(n), PLACES[n][1]; sc = bpy.context.scene; c = bpy.data.objects.get('citycam') or bpy.data.objects.new('citycam', bpy.data.cameras.new('citycam')); c.name not in sc.collection.objects and sc.collection.objects.link(c)
    p, t, l, asp = m.VIEWS[v][:4]; p, t = [Vector([a + b for a, b in zip(o, q)]) for q in (p, t)]; c.data.sensor_fit = 'VERTICAL'; c.data.sensor_height = 24; c.data.lens = l; c.data.clip_start = 0.05; c.data.clip_end = 2000; c.location = p; c.rotation_euler = (t - p).to_track_quat('-Z', 'Y').to_euler(); sc.camera = c
    hide = m.VIEWS[v][4] if len(m.VIEWS[v]) > 4 else ()
    for q in bpy.data.objects:
        if q.users_collection and q.users_collection[0].name == 'people' and not q.get('person'): q.hide_render = 'duo' not in v
        if 'wall' in q: q.visible_camera = q['wall'] not in hide
    return asp


def main():
    A = sys.argv[1:]; t = time.time()
    if A[0] == 'build':
        bpy.ops.wm.read_factory_settings(use_empty=True); cast(A[1]); shell(A[1]); place(A[1]).build(PLACES[A[1]][1]); C = [o for o in bpy.data.objects if o.name in bpy.context.scene.objects and o.type == 'MESH']; print(A[1], 'objects', len(C), 'faces', sum(len(o.data.polygons) for o in C), 'joints', sum('joint' in o for o in C), 'snaps', sum('snap' in o for o in bpy.data.objects), round(time.time() - t), 's'); bpy.ops.wm.save_as_mainfile(filepath=A[2]); return
    bpy.ops.wm.open_mainfile(filepath=A[1]); sc = bpy.context.scene; kit.COL.update({c.name: c for c in bpy.data.collections}); n, mood, views, out = A[2], A[3], A[4].split(','), A[5]; H = int(A[6]) if len(A) > 6 else 480; spp = int(A[7]) if len(A) > 7 else 24; m = place(n)
    sc.render.engine = 'CYCLES'; c = sc.cycles; c.samples = spp; c.use_denoising = True; c.max_bounces = 8; c.diffuse_bounces = 4; c.glossy_bounces = 3; c.transparent_max_bounces = 16; c.caustics_reflective = c.caustics_refractive = False; c.sample_clamp_indirect = 5; c.use_adaptive_sampling = True; c.adaptive_threshold = 0.03
    if os.environ.get('THREADS'): sc.render.threads_mode = 'FIXED'; sc.render.threads = int(os.environ['THREADS'])
    for v in views:
        light.apply(mood, 0.6, 58); sc.view_settings.exposure += getattr(m, 'EXP', {}).get(mood, 0.0); asp = camera(n, v); sc.render.resolution_y = H if asp > 1 else int(H * 16 / 9); sc.render.resolution_x = int(sc.render.resolution_y * asp) // 2 * 2; t = time.time(); sc.render.filepath = os.path.join(out, f'{n}_{v}_{mood}.png'); bpy.ops.render.render(write_still=True); print('shot', n, v, mood, round(time.time() - t), 's', flush=True)


if __name__ == '__main__': main()
