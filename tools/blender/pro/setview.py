# Set QA: 6 wide views (N, E, S, W from the centre, a high corner, the ceiling). Usage: python3 setview.py -- <set> <out_prefix> [spp]
import bpy, sys, os, math
sys.path.insert(0, os.path.dirname(__file__))
A = sys.argv[sys.argv.index('--') + 1:]
NAME, OUT = A[0], A[1]; SPP = int(A[2]) if len(A) > 2 else 16
bpy.ops.wm.read_factory_settings(use_empty=True)
import sets
info = getattr(sets, NAME)()
X0, X1, Y0, Y1, H = info['bounds']
cx, cy = info['center']
sc = bpy.context.scene
sc.render.engine = 'CYCLES'; sc.cycles.samples = SPP; sc.cycles.use_denoising = True
sc.render.resolution_x, sc.render.resolution_y = 960, 540
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Punchy'
cd = bpy.data.cameras.new('c'); cam = bpy.data.objects.new('c', cd); sc.collection.objects.link(cam); sc.camera = cam
eye = min(1.55, H - 0.3)
views = [('N', (cx, cy - 0.5, eye), (90, 0, 0), 18), ('E', (cx - 0.5, cy, eye), (90, 0, -90), 18), ('S', (cx, cy + 0.5, eye), (90, 0, 180), 18),
         ('W', (cx + 0.5, cy, eye), (90, 0, 90), 18), ('corner', (X1 - 0.3, Y0 + 0.3, H - 0.25), (62, 0, 40), 14), ('up', (cx, cy, 1.0), (180 - 25, 0, 0), 14)]
for n, loc, rot, lens in views:
    cam.location = loc; cam.rotation_euler = tuple(math.radians(r) for r in rot); cd.lens = lens
    sc.render.filepath = f'{OUT}_{n}.png'; bpy.ops.render.render(write_still=True)
