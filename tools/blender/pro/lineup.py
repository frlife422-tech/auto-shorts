# Lineup still: Bix and Brutus side by side, each on a mocap clip frame. Usage: python3 lineup.py -- out.png clipBix clipBrutus frame [pct]
import bpy, sys, os, math
sys.path.insert(0, os.path.dirname(__file__))
A = sys.argv[sys.argv.index('--') + 1:]
OUT, CB, CR, FR = A[0], A[1], A[2], int(A[3]); PCT = int(A[4]) if len(A) > 4 else 40
bpy.ops.wm.read_factory_settings(use_empty=True)
import chars
clips = chars.load_clips()
bix = chars.build('bix', x=0.55); bru = chars.build('brutus', x=-0.6)
chars.play(bix, clips[CB]); chars.play(bru, clips[CR])
bix.rotation_euler.z = math.radians(-18); bru.rotation_euler.z = math.radians(16)
sc = bpy.context.scene; sc.frame_set(FR)
tgt = bpy.data.objects.new('tgt', None); sc.collection.objects.link(tgt); tgt.location = (0, 0, 1.0)
bpy.ops.object.camera_add(location=(0.4, -5.2, 1.35)); cam = bpy.context.object; sc.camera = cam; cam.data.lens = 40
cam.constraints.new('TRACK_TO').target = tgt
def area(name, loc, energy, color, size):
    l = bpy.data.lights.new(name, 'AREA'); l.energy = energy; l.color = color; l.size = size
    o = bpy.data.objects.new(name, l); sc.collection.objects.link(o); o.location = loc; o.constraints.new('TRACK_TO').target = tgt
area('key', (3, -3, 3.5), 900, (1.0, 0.85, 0.7), 1.5); area('rim', (-2.5, 2.5, 3), 700, (0.55, 0.7, 1.0), 1.0); area('fill', (-3.5, -3, 1.5), 160, (0.8, 0.85, 1.0), 3)
bpy.ops.mesh.primitive_plane_add(size=30); fl = bpy.context.object; fl.data.materials.append(chars.mat('floor', (0.12, 0.1, 0.13), rough=0.5))
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (0.04, 0.04, 0.07, 1)
sc.render.engine = 'CYCLES'; sc.cycles.samples = 40; sc.cycles.use_denoising = True
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1080, 1920, PCT
sc.view_settings.view_transform = 'Khronos PBR Neutral'
sc.render.filepath = OUT; bpy.ops.render.render(write_still=True)
