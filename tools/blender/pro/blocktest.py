# Blocky character QA in a plain studio. Usage: python3 blocktest.py -- outdir [frames=20,45] [spp=24] [pct=50] [rest]
# Renders front two-shot, a 3/4 view, a back view and face close-ups for each frame; 'rest' shows the rest pose (no mocap).
import bpy, sys, os, math, random
sys.path.insert(0, os.path.dirname(__file__))
A = sys.argv[sys.argv.index('--') + 1:]
OUT = A[0]; FRS = [int(x) for x in (A[1] if len(A) > 1 else '20,45').split(',')]
SPP = int(A[2]) if len(A) > 2 else 24; PCT = int(A[3]) if len(A) > 3 else 50; REST = 'rest' in A
os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
import chars, blocky
from mathutils import Vector
clips = chars.load_clips()
bix = blocky.build('bix', x=0.55); bru = blocky.build('brutus', x=-0.6)
bix.rotation_euler.z = math.radians(-20); bru.rotation_euler.z = math.radians(18)
if not REST:
    blocky.play(bix, clips['Idle_Loop']); blocky.play(bru, clips['Idle_Talking_Loop'])
sc = bpy.context.scene; sc.render.fps = 24
for a in (bix, bru): print('ground', a.name, round(chars.ground(a), 4))
# faces: Brutus talks (random visemes), Bix sleepy, both blink
rnd = random.Random(3); F1 = max(FRS) + 5
bst = {1: dict(emo='happy', vis='rest')}; f = 1
while f < F1:
    for _ in range(rnd.randint(3, 6)):
        bst[f] = dict(emo='happy', vis=rnd.choice('AEIOUFLM')); f += rnd.randint(2, 4)
    bst[f] = dict(emo='happy', vis='rest'); f += rnd.randint(4, 8)
xst = {1: dict(emo='tired', look=(-0.6, 0.0)), 30: dict(emo='tired', look=(-0.6, 0.0), blink=1.0), 32: dict(emo='tired', look=(-0.6, 0.0))}
blocky.face_track(bru, bst, os.path.join(OUT, 'faces'), range(1, F1 + 1))
blocky.face_track(bix, xst, os.path.join(OUT, 'faces'), range(1, F1 + 1))
M = chars.mat
bpy.ops.mesh.primitive_plane_add(size=30); bpy.context.object.data.materials.append(M('floor', (0.35, 0.33, 0.31), rough=0.6))
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (0.05, 0.055, 0.065, 1)


def light(name, loc, energy, color, size, aim):
    l = bpy.data.lights.new(name, 'AREA'); l.energy = energy; l.color = color; l.size = size
    o = bpy.data.objects.new(name, l); sc.collection.objects.link(o); o.location = loc
    t = bpy.data.objects.new(name + '_t', None); sc.collection.objects.link(t); t.location = aim
    o.constraints.new('TRACK_TO').target = t


light('key', (1.8, -2.6, 2.8), 300, (1.0, 0.88, 0.75), 1.4, (0, 0, 1.1))
light('fill', (-2.4, -2.2, 1.5), 70, (0.7, 0.8, 1.0), 2.5, (0, 0, 1.0))
light('rim', (0.0, 2.2, 2.8), 240, (0.7, 0.8, 1.0), 1.2, (0, 0, 1.4))
sc.render.engine = 'CYCLES'; sc.cycles.samples = SPP; sc.cycles.use_denoising = True
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Punchy'
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1080, 1920, PCT


def cam(name, loc, aim, lens):
    cd = bpy.data.cameras.new(name); cd.lens = lens
    c = bpy.data.objects.new(name, cd); sc.collection.objects.link(c); c.location = loc
    t = bpy.data.objects.new(name + '_t', None); sc.collection.objects.link(t); t.location = aim
    c.constraints.new('TRACK_TO').target = t; return c


def head(a):
    return a.matrix_world @ a.pose.bones['Head'].head


for fr in FRS:
    sc.frame_set(fr)
    hb, hx = head(bru), head(bix)
    views = [('two', (0, -5.2, 1.3), (0, 0, 0.95), 35), ('34', (3.6, -3.6, 1.6), (0, 0, 0.95), 35), ('back', (0.4, 4.8, 1.5), (0, 0, 0.95), 35), ('side', (5.0, 0.0, 1.0), (0, 0, 0.9), 35),
             ('cu_bru', (hb.x + 0.35, hb.y - 1.5, hb.z + 0.15), (hb.x, hb.y, hb.z + 0.2), 60),
             ('cu_bix', (hx.x - 0.3, hx.y - 1.5, hx.z + 0.2), (hx.x, hx.y, hx.z + 0.25), 60)]
    for n, loc, aim, lens in views:
        sc.camera = cam(f'{n}_{fr}', loc, aim, lens)
        sc.render.filepath = os.path.join(OUT, f'{n}_{fr}.png'); bpy.ops.render.render(write_still=True)
print('done')
