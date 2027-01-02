"""One actor of an episode alone on a grey floor, to look at the poses of a stretch before the room is built.
python3 bench.py ep05 <actor key> <first> <last> <out.jpg> [pictures] [camera angle, degrees]"""
import importlib, math, os, sys
import bpy
from mathutils import Matrix, Vector
import actclip, chars, epi, fluid, figure_rig as rig, play
from city import kit, rooms
from figure import surf
ep, key, a, z, out = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]; k = int(sys.argv[6]) if len(sys.argv) > 6 else 12; ang = float(sys.argv[7]) if len(sys.argv) > 7 else 60
E = importlib.import_module(ep); bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.fps = 24


class S: pass


s = S(); s.place = E.PLACE; s.sc = sc; s.o = Vector(rooms.PLACES[s.place][1]); s.fz = s.o.z; s.rz = rooms.yaw(s.place); s.at = lambda x, y, q=0.0: rooms.world(s.place, (x, y, q)); s.clips = chars.load_clips(); s.fd_ = os.path.join(os.environ.get('TMPDIR', '/tmp'), f'bench_{os.getpid()}'); s.who, s.loose, s.moving = [], [], []; s.t0, s.n = a, z - a
arm = E.ACT[key](s); P = fluid.track(rig, arm, s.n); q, at = fluid.statue(P); print('LIFE', key, f'still {q / 24:.1f} s ending {at + a}', 'jerk', fluid.jerk(P), flush=True)
for f in range(1, s.n + 1):                                                         # shoes that should hold
    pass
b = kit.Batch('floor'); b.box((0, 0, -.01), (40, 40, .02), surf(0x9aa3ad, .9), 0); o = b.done(); o.location = s.at(9, 2.5); o.location.z = s.fz - .0
L = bpy.data.lights.new('sun', 'SUN'); L.energy = 3; L.angle = .2; l = bpy.data.objects.new('sun', L); l.rotation_euler = (.7, .3, .4); sc.collection.objects.link(l); w = bpy.data.worlds.new('w'); w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.8, .85, .9, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .7; sc.world = w
c = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(c); sc.camera = c; c.data.lens = 50; sc.render.engine = 'CYCLES'; sc.cycles.samples = 3; sc.cycles.use_denoising = True; sc.render.resolution_x, sc.render.resolution_y = 300, 300; sc.cycles.max_bounces = 2
from PIL import Image, ImageDraw
I = []
for i in range(k):
    f = round(s.n * i / max(1, k - 1)); sc.frame_set(f); M = arm.matrix_world @ arm.pose.bones['pelvis'].matrix; t = Vector((M.translation.x, M.translation.y, s.fz + float(os.environ.get("TZ", .75)))); d = math.radians(ang + s.rz); R = float(os.environ["R"]) if "R" in os.environ else 7.6 if key == 'brutus' else 5.4; c.location = t + Vector((math.sin(d) * R, -math.cos(d) * R, .9)); c.rotation_euler = (t - c.location).to_track_quat('-Z', 'Y').to_euler(); p = f'{s.fd_}.png'; sc.render.filepath = p; bpy.ops.render.render(write_still=True); m = Image.open(p).convert('RGB'); ImageDraw.Draw(m).text((6, 4), str(f + a), fill=(200, 0, 0)); I.append(m)
n = 6; W = Image.new('RGB', (300 * n, 300 * math.ceil(k / n))); [W.paste(m, (i % n * 300, i // n * 300)) for i, m in enumerate(I)]; W.save(out, quality=88)
