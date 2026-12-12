# Probe: import a Quaternius base character + the Universal Animation Library, play a mocap clip, render one still.
import bpy, sys, os, math
A = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
CHAR, UAL, OUT, CLIP, FRAME = A[0], A[1], A[2], A[3], int(A[4])
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
before = set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=CHAR)
char_objs = set(bpy.data.objects) - before
arm = next(o for o in char_objs if o.type == 'ARMATURE')
b2 = set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=UAL)
for o in set(bpy.data.objects) - b2: bpy.data.objects.remove(o, do_unlink=True)
print('actions:', len(bpy.data.actions))
act = bpy.data.actions.get(CLIP) or next(a for a in bpy.data.actions if CLIP in a.name)
arm.animation_data_create(); arm.animation_data.action = act
if hasattr(arm.animation_data, 'action_slot') and act.slots: arm.animation_data.action_slot = act.slots[0]
sc.frame_set(FRAME)
# camera: medium shot
bpy.ops.object.camera_add(location=(0.9, -2.6, 1.45)); cam = bpy.context.object; sc.camera = cam
cam.data.lens = 50
tgt = bpy.data.objects.new('tgt', None); sc.collection.objects.link(tgt); tgt.location = (0, 0, 1.3)
c = cam.constraints.new('TRACK_TO'); c.target = tgt
# lights: warm key, cool rim, soft fill, floor
def area(name, loc, energy, color, size):
    l = bpy.data.lights.new(name, 'AREA'); l.energy = energy; l.color = color; l.size = size
    o = bpy.data.objects.new(name, l); sc.collection.objects.link(o); o.location = loc
    t = o.constraints.new('TRACK_TO'); t.target = tgt
area('key', (2.2, -2.0, 2.6), 450, (1.0, 0.86, 0.72), 1.2)
area('rim', (-1.8, 1.6, 2.2), 380, (0.6, 0.75, 1.0), 0.8)
area('fill', (-2.4, -2.4, 1.2), 90, (0.85, 0.85, 1.0), 2.5)
bpy.ops.mesh.primitive_plane_add(size=20); fl = bpy.context.object
m = bpy.data.materials.new('floor'); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.08, 0.06, 0.1, 1); fl.data.materials.append(m)
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (0.05, 0.05, 0.08, 1)
sc.render.engine = 'CYCLES'; sc.cycles.samples = 48; sc.cycles.use_denoising = True; sc.cycles.device = 'CPU'
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1080, 1920, 50
sc.view_settings.view_transform = 'Khronos PBR Neutral'
sc.render.filepath = OUT; bpy.ops.render.render(write_still=True)
print('done', OUT)
