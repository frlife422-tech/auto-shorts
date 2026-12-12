# Set QA: render a contact sheet of a set from 4 views (no characters). Usage: python3 setview.py -- <set> <out.png> [pct] [spp]
import bpy, sys, os, math
sys.path.insert(0, os.path.dirname(__file__))
A = sys.argv[sys.argv.index('--') + 1:]
SET, OUT = A[0], A[1]; PCT = int(A[2]) if len(A) > 2 else 25; SPP = int(A[3]) if len(A) > 3 else 16
bpy.ops.wm.read_factory_settings(use_empty=True)
import sets
from PIL import Image
sp = getattr(sets, SET)(); X0, X1, Y0, Y1, H = sp['bounds']; cx, cy = sp['center']
sc = bpy.context.scene
sc.render.engine = 'CYCLES'; sc.cycles.samples = SPP; sc.cycles.use_denoising = True
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1080, 1920, PCT
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Punchy'
views = [((cx, Y0 + 0.4, 1.5), (cx, Y1, 1.3), 18), ((cx, Y1 - 0.5, 1.6), (cx, Y0, 1.2), 18),
         ((X0 + 0.5, Y0 + 0.5, H - 0.4), (cx, cy + 1, 0.8), 16), ((cx + 0.2, cy - 2.6, 1.45), (cx, cy + 0.5, 1.2), 32)]
for k, (spot, ) in enumerate([(v,) for v in sp if v not in ('bounds', 'center')]):
    if len(views) >= 6: break
    x, y = sp[spot]; views.append(((x + 0.3, y - 2.4, 1.5), (x, y + 0.5, 1.2), 28))
tiles = []
for k, (loc, aim, lens) in enumerate(views):
    cd = bpy.data.cameras.new('c%d' % k); cd.lens = lens; c = bpy.data.objects.new('c%d' % k, cd); sc.collection.objects.link(c)
    t = bpy.data.objects.new('t%d' % k, None); sc.collection.objects.link(t); t.location = aim; c.location = loc
    c.constraints.new('TRACK_TO').target = t; sc.camera = c
    f = OUT + '.%d.png' % k; sc.render.filepath = f; bpy.ops.render.render(write_still=True); tiles.append(f)
ims = [Image.open(f) for f in tiles]; w, h = ims[0].size
sheet = Image.new('RGB', (w * len(ims), h))
for k, im in enumerate(ims): sheet.paste(im, (k * w, 0))
sheet.save(OUT); [os.remove(f) for f in tiles]
print('sheet', OUT, len(ims))
