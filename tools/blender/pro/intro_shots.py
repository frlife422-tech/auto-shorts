# Shots for the "old look -> new look" intro. Usage: python3 intro_shots.py -- <shot> <outdir> <f0> <f1> [pct] [spp]
#   turn_brutus / turn_bix : studio turntable of one character (camera orbits 300 deg over 96 frames)
#   fly_apartment / fly_gym / fly_street / fly_pizzeria / fly_supermarket : camera move through an empty set (72 frames)
# Frames are written as <outdir>/f_####.png (frame numbers kept, so chunks of one shot can be rendered on different machines).
import bpy, sys, os, math
sys.path.insert(0, os.path.dirname(__file__))
A = sys.argv[sys.argv.index('--') + 1:]
SHOT, OUT, F0, F1 = A[0], A[1], int(A[2]), int(A[3]); PCT = int(A[4]) if len(A) > 4 else 100; SPP = int(A[5]) if len(A) > 5 else 32
bpy.ops.wm.read_factory_settings(use_empty=True)
import chars, sets
from mathutils import Vector
sc = bpy.context.scene; sc.render.fps = 24
M = chars.mat


def empty(name, loc):
    e = bpy.data.objects.new(name, None); sc.collection.objects.link(e); e.location = loc; return e


def light(kind, name, loc, energy, color, size, aim):
    l = bpy.data.lights.new(name, kind); l.energy = energy; l.color = color
    if kind == 'AREA': l.size = size
    else: l.shadow_soft_size = size
    o = bpy.data.objects.new(name, l); sc.collection.objects.link(o); o.location = loc
    o.constraints.new('TRACK_TO').target = empty(name + '_t', aim); return o


def camera(lens, fstop=None, focus=None):
    cd = bpy.data.cameras.new('cam'); cd.lens = lens
    c = bpy.data.objects.new('cam', cd); sc.collection.objects.link(c); sc.camera = c
    if fstop:
        cd.dof.use_dof = True; cd.dof.aperture_fstop = fstop
        if focus: cd.dof.focus_object = focus
    return c


def key_path(cam, aim, path, f0, f1):
    """path: list of (t, cam_loc, aim_loc) with t in 0..1; keys with Bezier ease (smooth starts and stops)."""
    for t, cl, al in path:
        f = f0 + t * (f1 - f0)
        cam.location = cl; cam.keyframe_insert('location', frame=f)
        aim.location = al; aim.keyframe_insert('location', frame=f)


if SHOT.startswith('turn_'):
    who = SHOT[5:]
    clips = chars.load_clips()
    arm = chars.build(who, x=0.0)
    chars.play(arm, clips['Idle_Loop' if who == 'bix' else 'Idle_Talking_Loop']); print('ground', chars.ground(arm))
    # cyclorama: floor curving up into a back wall, dark warm grey, with a soft gradient light behind
    import bmesh
    me = bpy.data.meshes.new('cyc'); bm = bmesh.new()
    prof = [(y, 0.0) for y in (-8, -2, 0, 1.5)] + [(1.5 + 1.2 * math.sin(a / 8 * math.pi / 2), 1.2 * (1 - math.cos(a / 8 * math.pi / 2))) for a in range(1, 9)] + [(2.7, 6.0)]
    rows = []
    for x in (-10.0, 10.0):
        rows.append([bm.verts.new((x, y, z)) for y, z in prof])
    for k in range(len(prof) - 1):
        bm.faces.new((rows[0][k], rows[1][k], rows[1][k + 1], rows[0][k + 1]))
    bm.to_mesh(me); bm.free(); cyc = bpy.data.objects.new('cyc', me); sc.collection.objects.link(cyc)
    for pg in me.polygons: pg.use_smooth = True
    me.materials.append(M('cyc', (0.11, 0.1, 0.1), rough=0.7))
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (0.02, 0.02, 0.025, 1)
    light('AREA', 'key', (2.0, -2.6, 2.8), 320, (1.0, 0.86, 0.72), 1.6, (0, 0, 1.1))
    light('AREA', 'fill', (-2.6, -2.0, 1.4), 70, (0.65, 0.75, 1.0), 2.6, (0, 0, 1.0))
    light('AREA', 'rimL', (-1.6, 1.8, 2.4), 260, (0.55, 0.7, 1.0), 1.0, (0, 0, 1.4))
    light('AREA', 'rimR', (1.8, 1.6, 2.2), 220, (1.0, 0.6, 0.35), 1.0, (0, 0, 1.3))
    light('AREA', 'bg', (0.0, 1.0, 0.25), 120, (0.9, 0.55, 0.3), 4.0, (0, 3.0, 1.5))   # warm glow on the wall behind
    aim = empty('aim', (0, 0, 0.98)); cam = camera(50, 4.0, aim); cam.constraints.new('TRACK_TO').target = aim
    cam.location = (0.35, -3.7, 1.15)   # fixed camera; the character turns on a turntable (one full turn), with a slow push-in
    cam.keyframe_insert('location', frame=1); cam.location = (0.2, -3.3, 1.12); cam.keyframe_insert('location', frame=96)
    arm.rotation_euler.z = math.radians(-25); arm.keyframe_insert('rotation_euler', index=2, frame=1)
    arm.rotation_euler.z = math.radians(-25 + 360); arm.keyframe_insert('rotation_euler', index=2, frame=96)
    for fc in chars.fcurves(arm.animation_data.action):
        if fc.data_path == 'rotation_euler':
            for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
elif SHOT.startswith('fly_'):
    which = SHOT[4:]
    getattr(sets, which)()
    aim = empty('aim', (0, 0, 1)); cam = camera({'apartment': 20, 'gym': 22, 'street': 24, 'pizzeria': 20, 'supermarket': 22}[which]); cam.constraints.new('TRACK_TO').target = aim
    if which == 'apartment':   # from the front door corner, gliding towards the window, panning across the room
        path = [(0.0, (2.9, -2.6, 1.6), (0.0, 1.0, 1.3)), (0.5, (1.6, -1.6, 1.45), (-1.2, 2.0, 1.25)), (1.0, (0.4, -0.7, 1.35), (-2.6, 1.6, 1.1))]
    elif which == 'gym':       # low dolly along the platforms towards the racks and the neon
        path = [(0.0, (-5.5, -3.8, 0.9), (0.0, 2.0, 1.8)), (0.6, (-2.0, -2.0, 1.2), (2.6, 3.0, 1.6)), (1.0, (0.2, -0.8, 1.5), (3.5, 4.0, 2.2))]
    elif which == 'pizzeria':  # in through the front, over the tables, ending on the glowing oven
        path = [(0.0, (-3.6, -2.9, 1.75), (0.0, 2.2, 1.3)), (0.5, (-1.6, -1.3, 1.55), (1.4, 2.8, 1.3)), (1.0, (0.5, -0.1, 1.4), (2.5, 2.6, 1.1))]
    elif which == 'supermarket':   # dolly down the centre aisle to the pizza freezer
        path = [(0.0, (0.0, -4.2, 1.95), (0.0, 4.0, 1.3)), (0.5, (0.1, -1.2, 1.65), (0.0, 5.0, 1.0)), (1.0, (0.15, 2.4, 1.35), (0.0, 5.2, 0.7))]
    else:                      # crane down from the rooftops to Tony's Pizza
        path = [(0.0, (9.0, -1.0, 9.0), (-2.0, 5.0, 2.0)), (0.55, (4.0, 0.2, 4.5), (-2.0, 5.5, 2.4)), (1.0, (0.6, 1.2, 1.7), (-2.0, 5.8, 2.4))]
    key_path(cam, aim, path, 1, 72)
else:
    raise SystemExit('unknown shot ' + SHOT)

sc.render.engine = 'CYCLES'; sc.cycles.samples = SPP; sc.cycles.use_denoising = True
import render_cfg; render_cfg.apply(sc)
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1080, 1920, PCT
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Punchy'; sc.view_settings.exposure = -0.1
sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = 0.4
sc.frame_start, sc.frame_end = F0, F1
if os.environ.get('RANGE'):                     # RANGE=25,48 renders only that sub-range (animation still timed on F0..F1)
    sc.frame_start, sc.frame_end = map(int, os.environ['RANGE'].split(','))
os.makedirs(OUT, exist_ok=True)
sc.render.filepath = os.path.join(OUT, 'f_'); sc.render.image_settings.file_format = 'PNG'
if os.environ.get('STILL'):
    for f in map(int, os.environ['STILL'].split(',')):
        sc.frame_set(f); sc.render.filepath = os.path.join(OUT, f'still_{f}.png'); bpy.ops.render.render(write_still=True)
else:
    bpy.ops.render.render(animation=True)
