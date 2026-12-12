# Test clip: Brutus lectures, Bix stands bored, in a small night apartment. Usage: python3 clip.py -- outdir start end [pct] [samples]
import bpy, sys, os, math
sys.path.insert(0, os.path.dirname(__file__))
A = sys.argv[sys.argv.index('--') + 1:]
OUT, F0, F1 = A[0], int(A[1]), int(A[2]); PCT = int(A[3]) if len(A) > 3 else 50; SPP = int(A[4]) if len(A) > 4 else 24
bpy.ops.wm.read_factory_settings(use_empty=True)
import chars
M = chars.mat
clips = chars.load_clips()
bix = chars.build('bix', x=0.5); bru = chars.build('brutus', x=-0.55)
chars.play(bix, clips['Idle_Loop']); chars.play(bru, clips['Idle_Talking_Loop'])
bix.rotation_euler.z = math.radians(-35); bru.rotation_euler.z = math.radians(30)
bix.location.y = 0.1
sc = bpy.context.scene; sc.render.fps = 24
# --- faces: Brutus talks (jaw syllables), both blink
import random
rnd = random.Random(7)
f = F0
while f < F1:                                  # syllables: open 2-4 frames, close 1-3, pauses between phrases
    n = rnd.randint(4, 9)
    for _ in range(n):
        chars.face(bru, f, jaw=0.0); chars.face(bru, f + 2, jaw=rnd.uniform(0.45, 1.0)); f += rnd.randint(3, 5)
    chars.face(bru, f, jaw=0.0); f += rnd.randint(6, 12)
for a, off, rest in ((bru, 11, 0.0), (bix, 30, 0.38)):       # Bix lives with heavy, sleepy lids
    chars.face(a, F0, blink=rest); f = F0 + off
    while f < F1:
        chars.face(a, f - 1, blink=rest); chars.face(a, f + 1, blink=1.0); chars.face(a, f + 4, blink=rest); f += rnd.randint(55, 90)
chars.face(bru, F0, brow_up=0.6, smile=0.3)
chars.face(bix, F0, brow_up=0.0, smile=0.0)
# --- set: back wall with window, side wall, wood floor, rug, couch, lamp
def box(name, loc, dim, m):
    bpy.ops.mesh.primitive_cube_add(location=loc); o = bpy.context.object; o.name = name; o.scale = (dim[0] / 2, dim[1] / 2, dim[2] / 2)
    bpy.ops.object.transform_apply(scale=True)
    bv = o.modifiers.new('bv', 'BEVEL'); bv.width = min(dim) * 0.15; bv.segments = 3
    o.data.materials.append(m); [setattr(p, 'use_smooth', True) for p in o.data.polygons]; return o
wall = M('wall', (0.16, 0.2, 0.32), rough=0.9, bump=0.05); wood = M('wood', (0.28, 0.15, 0.07), rough=0.45, bump=0.08)
box('floor', (0, 0, -0.05), (10, 10, 0.1), wood)
box('back', (0, 2.2, 1.6), (10, 0.1, 3.4), wall); box('side', (-3.2, 0, 1.6), (0.1, 10, 3.4), wall)
box('rug', (0.1, 0.4, 0.005), (2.6, 1.8, 0.012), M('rug', (0.45, 0.12, 0.1), rough=0.95, bump=0.6))
couch = M('couch', (0.18, 0.32, 0.3), rough=0.85, bump=0.3, sheen=0.5)
box('couch_base', (1.9, 1.75, 0.25), (2.0, 0.8, 0.45), couch); box('couch_back', (1.9, 2.05, 0.65), (2.0, 0.25, 0.7), couch)
box('couch_armL', (0.95, 1.75, 0.45), (0.22, 0.8, 0.55), couch); box('couch_armR', (2.85, 1.75, 0.45), (0.22, 0.8, 0.55), couch)
# window: emissive night city glow + frame
win = M('win', (0, 0, 0), rough=1); nt = win.node_tree; e = nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = (0.25, 0.45, 1.0, 1); e.inputs[1].default_value = 3.0
nt.links.new(e.outputs[0], nt.nodes['Material Output'].inputs[0])
box('window', (-1.2, 2.14, 1.75), (1.6, 0.02, 1.3), win); frame = M('frame', (0.9, 0.88, 0.85), rough=0.5)
for dx, dz, w, h in [(-0.8, 0, 0.08, 1.4), (0.8, 0, 0.08, 1.4), (0, 0.65, 1.68, 0.08), (0, -0.65, 1.68, 0.08), (0, 0, 0.05, 1.3), (0, 0, 1.6, 0.05)]:
    box('wf', (-1.2 + dx, 2.12, 1.75 + dz), (w, 0.06, h), frame)
# lamp
box('lamp_pole', (2.9, 1.6, 0.8), (0.04, 0.04, 1.6), M('metal', (0.1, 0.1, 0.1), rough=0.3))
shade = M('shade', (1.0, 0.8, 0.55), rough=0.8); s2 = shade.node_tree; em = s2.nodes.new('ShaderNodeEmission'); em.inputs[0].default_value = (1, 0.7, 0.4, 1); em.inputs[1].default_value = 6
mix = s2.nodes.new('ShaderNodeAddShader'); s2.links.new(s2.nodes['Principled BSDF'].outputs[0], mix.inputs[0]); s2.links.new(em.outputs[0], mix.inputs[1]); s2.links.new(mix.outputs[0], s2.nodes['Material Output'].inputs[0])
bpy.ops.mesh.primitive_cone_add(radius1=0.28, radius2=0.18, depth=0.3, location=(2.9, 1.6, 1.68)); bpy.context.object.data.materials.append(shade)
# --- lights
tgt = bpy.data.objects.new('tgt', None); sc.collection.objects.link(tgt); tgt.location = (0, 0.1, 1.15)
def light(kind, name, loc, energy, color, size=1.0):
    l = bpy.data.lights.new(name, kind); l.energy = energy; l.color = color
    if kind == 'AREA': l.size = size
    else: l.shadow_soft_size = size
    o = bpy.data.objects.new(name, l); sc.collection.objects.link(o); o.location = loc; o.constraints.new('TRACK_TO').target = tgt; return o
light('POINT', 'lampL', (2.9, 1.6, 1.62), 140, (1.0, 0.62, 0.32), 0.15)                     # warm practical
light('AREA', 'key', (2.0, -2.2, 2.6), 170, (1.0, 0.82, 0.66), 1.2)                         # warm key
light('AREA', 'moon', (-1.2, 2.6, 1.9), 420, (0.45, 0.6, 1.0), 1.4)                         # cool window rim
light('AREA', 'fill', (-2.0, -2.6, 1.4), 20, (0.7, 0.75, 1.0), 3.0)
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (0.02, 0.025, 0.05, 1)
# --- camera: slow push-in, shallow DOF
bpy.ops.object.camera_add(); cam = bpy.context.object; sc.camera = cam; cam.data.lens = 42
cam.constraints.new('TRACK_TO').target = tgt
cam.data.dof.use_dof = True; cam.data.dof.focus_object = tgt; cam.data.dof.aperture_fstop = 2.8
cam.location = (0.25, -4.6, 1.45); cam.keyframe_insert('location', frame=F0)
cam.location = (0.05, -3.4, 1.4); cam.keyframe_insert('location', frame=F1)
sc.render.engine = 'CYCLES'; sc.cycles.samples = SPP; sc.cycles.use_denoising = True
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1080, 1920, PCT
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Punchy'; sc.view_settings.exposure = -0.2
sc.render.film_transparent = False
sc.frame_start, sc.frame_end = F0, F1
sc.render.filepath = os.path.join(OUT, 'f_'); sc.render.image_settings.file_format = 'PNG'
if os.environ.get('STILL'):
    sc.frame_set(int(os.environ['STILL'])); sc.render.filepath = os.path.join(OUT, 'still.png'); bpy.ops.render.render(write_still=True)
else:
    bpy.ops.render.render(animation=True)
