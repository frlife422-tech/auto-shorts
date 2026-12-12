# Quick character QA in a plain studio (no set): full body, torso close-ups, feet. Usage: python3 charcheck.py -- outdir [frame] [spp]
import bpy, sys, os, math
sys.path.insert(0, os.path.dirname(__file__))
A = sys.argv[sys.argv.index('--') + 1:]
OUT = A[0]; FR = int(A[1]) if len(A) > 1 else 30; SPP = int(A[2]) if len(A) > 2 else 24
os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
import chars
from mathutils import Vector
clips = chars.load_clips()
bix = chars.build('bix', x=0.42); bru = chars.build('brutus', x=-0.42)
chars.play(bix, clips['Idle_Loop']); chars.play(bru, clips['Idle_Talking_Loop'])
for _a in (bix, bru): print('ground', _a.name, round(chars.ground(_a), 4))
sc = bpy.context.scene; sc.frame_set(FR)
M = chars.mat
bpy.ops.mesh.primitive_plane_add(size=30); bpy.context.object.data.materials.append(M('floor', (0.35, 0.33, 0.31), rough=0.6))
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (0.05, 0.055, 0.065, 1)


def light(name, loc, energy, color, size, aim):
    l = bpy.data.lights.new(name, 'AREA'); l.energy = energy; l.color = color; l.size = size
    o = bpy.data.objects.new(name, l); sc.collection.objects.link(o); o.location = loc
    t = bpy.data.objects.new(name + '_t', None); sc.collection.objects.link(t); t.location = aim
    o.constraints.new('TRACK_TO').target = t


light('key', (1.8, -2.4, 2.6), 260, (1.0, 0.88, 0.75), 1.4, (0, 0, 1.2))
light('fill', (-2.4, -2.0, 1.5), 60, (0.7, 0.8, 1.0), 2.5, (0, 0, 1.0))
light('rim', (0.0, 2.0, 2.6), 200, (0.7, 0.8, 1.0), 1.2, (0, 0, 1.4))
sc.render.engine = 'CYCLES'; sc.cycles.samples = SPP; sc.cycles.use_denoising = True
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Punchy'


def bone_w(arm, b):
    return arm.matrix_world @ arm.pose.bones[b].head


def shot(name, loc, aim, lens, rx=1080, ry=1920, pct=50):
    cd = bpy.data.cameras.new(name); cd.lens = lens
    c = bpy.data.objects.new(name, cd); sc.collection.objects.link(c); c.location = loc
    t = bpy.data.objects.new(name + '_t', None); sc.collection.objects.link(t); t.location = aim
    c.constraints.new('TRACK_TO').target = t; sc.camera = c
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = rx, ry, pct
    sc.render.filepath = os.path.join(OUT, name + '.png'); bpy.ops.render.render(write_still=True)


shot('full', (0.0, -4.2, 1.1), (0.0, 0.0, 0.95), 35)
n = bone_w(bru, 'spine_03'); shot('bru_torso', (n.x + 0.25, n.y - 1.1, n.z + 0.1), (n.x, n.y, n.z), 50, 1080, 1080)
n = bone_w(bix, 'neck_01'); shot('bix_collar', (n.x - 0.2, n.y - 0.85, n.z), (n.x, n.y, n.z - 0.12), 50, 1080, 1080)
shot('feet', (0.15, -1.6, 0.35), (0.0, 0.0, 0.07), 45, 1920, 1080)
