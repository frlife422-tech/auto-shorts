"""Studio pictures of the cast: python3 castshow.py <out.png> <keys,comma> [cols] [height px] [spp] [mode: tic|idle|tpose|back|faces|walk|sit] [t]   (SIL=1: black silhouettes)"""
import sys, os, math, time
import bpy
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import chars, blocky, faces, cast, figure_rig as rig
from city import kit


def studio(w=10, bg=(0.62, 0.70, 0.80)):
    sc = bpy.context.scene; wd = bpy.data.worlds.new('w'); sc.world = wd; wd.use_nodes = True; wd.node_tree.nodes['Background'].inputs[0].default_value = (*bg, 1); wd.node_tree.nodes['Background'].inputs[1].default_value = 0.55
    me = bpy.data.meshes.new('floor'); me.from_pydata([(-60, -60, 0), (60, -60, 0), (60, 60, 0), (-60, 60, 0)], [], [(0, 1, 2, 3)]); o = bpy.data.objects.new('floor', me); sc.collection.objects.link(o); me.materials.append(chars.mat('floor', (0.42, 0.46, 0.52), rough=0.7))
    for nm, loc, rot, e, c, s in (('key', (4, -6, 6), None, 900, (1, .93, .84), 3), ('fill', (-6, -6, 3.5), None, 320, (.8, .9, 1), 5), ('rim', (0, 6, 5), None, 700, (.85, .93, 1), 4)): l = bpy.data.lights.new(nm, 'AREA'); l.energy = e * max(1, w / 5) ** 1.2; l.color = c; l.size = s * max(1, w / 5); ob = bpy.data.objects.new(nm, l); sc.collection.objects.link(ob); ob.location = Vector(loc) * max(1, w / 7); ob.rotation_euler = (Vector((0, 0, 1)) - ob.location).to_track_quat('-Z', 'Y').to_euler()


def setup(H, asp, spp):
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; c = sc.cycles; c.samples = spp; c.use_denoising = True; c.max_bounces = 5; c.diffuse_bounces = 2; c.caustics_reflective = c.caustics_refractive = False; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Punchy'; sc.view_settings.exposure = 0.35; sc.render.resolution_y = H; sc.render.resolution_x = int(H * asp) // 2 * 2; sc.render.resolution_percentage = 100
    if os.environ.get('THREADS'): sc.render.threads_mode = 'FIXED'; sc.render.threads = int(os.environ['THREADS'])


def cam(loc, tgt, lens):
    sc = bpy.context.scene; c = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(c); c.location = loc; c.data.lens = lens; c.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); sc.camera = c; return c


if __name__ == '__main__':
    A = sys.argv[1:]; out, keys = A[0], A[1].split(','); cols = int(A[2]) if len(A) > 2 else 6; H = int(A[3]) if len(A) > 3 else 700; spp = int(A[4]) if len(A) > 4 else 16; mode = A[5] if len(A) > 5 else 'tic'; t = float(A[6]) if len(A) > 6 else 1.1
    bpy.ops.wm.read_factory_settings(use_empty=True); clips = chars.load_clips(); dx = 1.75; rows = math.ceil(len(keys) / cols); studio(cols * dx); t0 = time.time()
    for i, k in enumerate(keys):
        if k.startswith('dog'):
            import dog
            d = dog.build(f'dog{i}'); dog.pose(d, k[4:] or 'stand', t); c, r = i % cols, i // cols; d['root'].location = ((c - (min(cols, len(keys)) - 1) / 2 + (r % 2) * .5 - (rows > 1) * .25) * dx, r * 2.0, 0); d['root'].rotation_euler = (0, 0, math.radians(180 if mode == 'back' else -38)); print(k, {q: round(z, 4) for q, z in dog.lowest(d).items()}); continue
        if k in ('bix', 'brutus'): a = blocky.build(k)
        else: a = cast.build(k)
        c, r = i % cols, i // cols; a.location = ((c - (min(cols, len(keys)) - 1) / 2 + (r % 2) * .5 - (rows > 1) * .25) * dx, r * 2.0, 0); a.rotation_euler = (0, 0, math.radians(180 if mode == 'back' else -14 if mode != 'faces' else 0)); L = cast.CAST.get(k, {})
        if mode == 'tpose': rig.prepare(a); rig.settle(a); rig.face(a, 'neutral')
        elif k in ('bix', 'brutus'): blocky.play(a, clips['Idle_Loop']); rig.face(a, 'happy')
        elif mode == 'sit':
            from city import kit as K; b = K.Batch('stool'); wd = chars.mat('wood', (0.35, 0.2, 0.1), rough=.6); x, y = a.location.x, a.location.y; b.bz(x - .5, x + .5, y - .45, y, .39, .45, wd, .01); b.bz(x - .5, x + .5, y, y + .05, .0, .95, wd, .01); b.done(); rig.sit_still(a, clips, (x, y), 0, frame_=8 + 5 * i, emo=L.get('emo'))
        else: rig.pose_still(a, clips, L.get('clip', 'Idle_Loop') if mode == 'walk' else 'Idle_Loop', 8 + 5 * i, L.get('tic') if mode in ('tic',) else None, t)
        print('built', k, round(time.time() - t0, 1), flush=True)
    w = min(cols, len(keys)) * dx; z = 1.05 + (rows - 1) * .25; d = max(w / 2 / math.tan(math.atan(18 / 60)) * 1.0, 4.6); d += (rows > 1) * 1.6; cam((0, -d - 1.0, 1.5 + (rows - 1) * 2.1), (0, (rows - 1) * .9, z - (rows > 1) * .1), 60); setup(H, w / (2.45 + (rows - 1) * 1.15), spp); SIL = os.environ.get('SIL')
    if SIL: bpy.data.objects['floor'].hide_render = True; bpy.context.scene.render.film_transparent = True; bpy.context.scene.cycles.use_denoising = False
    elif rows > 1:
        import castclip; castclip.cove(0, rows * 2.3 + 1.5)
    bpy.context.scene.render.filepath = out; bpy.ops.render.render(write_still=True); print('done', round(time.time() - t0, 1))
    if SIL: from PIL import Image; im = Image.open(out).convert('RGBA'); a = im.getchannel('A').point(lambda v: 0 if v > 90 else 255); a.save(out)          # shadow test: is everybody still recognisable?
