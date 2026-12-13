# Dollhouse cut-away of a set (ceiling and the two near walls hidden from the camera), orthographic, 9:16.
# Usage: python3 dollhouse.py -- <set> <out.png> [pct]
import bpy, sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
A = sys.argv[sys.argv.index('--') + 1:]; SET, OUT = A[0], A[1]; PCT = int(A[2]) if len(A) > 2 else 40
bpy.ops.wm.read_factory_settings(use_empty=True)
import sets, chars, blocky
from mathutils import Vector
sp = getattr(sets, SET)(); sets.settle(); X0, X1, Y0, Y1, H = sp['bounds']; cx, cy = sp['center']
sc = bpy.context.scene
clips = chars.load_clips()
for w, dx, clip in (('bix', 0.9, 'Idle_Talking_Loop'), ('brutus', -1.0, 'Idle_Loop')):
    a = blocky.build(w, x=cx + dx); a.location.y = cy; a.rotation_euler.z = math.radians(-30 if w == 'bix' else 30)
    blocky.face_track(a, {1: dict(emo='happy', vis='E')}, os.path.join(os.path.dirname(OUT), 'faces'), [1]); blocky.play(a, clips[clip])
# cut-away: no ceiling, the two walls toward the camera and anything hanging go invisible to the camera only
for o in sc.objects:
    n = o.name.lower()
    if n.startswith(('ceiling', 'cr_', 'wall_s', 'wall_e', 'bb_s', 'bb_e')) or (o.type == 'MESH' and min((o.matrix_world @ Vector(c)).z for c in o.bound_box) > H - 0.9):
        o.visible_camera = False
cd = bpy.data.cameras.new('c'); cd.type = 'ORTHO'; cd.ortho_scale = max(X1 - X0, Y1 - Y0) * 1.25
cam = bpy.data.objects.new('c', cd); sc.collection.objects.link(cam); sc.camera = cam
d = Vector((1.0, -1.0, 1.15)).normalized(); cam.location = Vector(((X0 + X1) / 2, (Y0 + Y1) / 2, 0)) + d * 30
cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
sc.render.engine = 'CYCLES'; sc.cycles.samples = 24; sc.cycles.use_denoising = True
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Punchy'
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1080, 1920, PCT
# warm sun so the cut-away room reads like a miniature
s = bpy.data.lights.new('sun', 'SUN'); s.energy = 2.5; s.angle = 0.2; so = bpy.data.objects.new('sun', s); sc.collection.objects.link(so); so.rotation_euler = (0.9, 0.3, 0.8)
sc.frame_set(10); sc.render.filepath = OUT; bpy.ops.render.render(write_still=True); print('saved', OUT)
