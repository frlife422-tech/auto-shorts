# Test clip: Brutus lectures, Bix stands bored. Usage: [SET=apartment|gym|street|pizzeria|supermarket] python3 clip.py -- outdir start end [pct] [samples]
import bpy, sys, os, math
sys.path.insert(0, os.path.dirname(__file__))
A = sys.argv[sys.argv.index('--') + 1:]
OUT, F0, F1 = A[0], int(A[1]), int(A[2]); PCT = int(A[3]) if len(A) > 3 else 50; SPP = int(A[4]) if len(A) > 4 else 24
bpy.ops.wm.read_factory_settings(use_empty=True)
import chars
M = chars.mat
clips = chars.load_clips()
SET = os.environ.get('SET', 'apartment')
SPOT = {'apartment': (0.3, 0.15), 'gym': (1.2, 1.2), 'street': (-2.0, 4.25), 'pizzeria': (-1.2, 0.75), 'supermarket': (0.0, 0.3)}[SET]     # where the pair stands; camera looks +Y
bix = chars.build('bix', x=SPOT[0] + 0.45); bru = chars.build('brutus', x=SPOT[0] - 0.45)
for a in (bix, bru): a.location.y = SPOT[1]
chars.play(bix, clips['Idle_Loop']); chars.play(bru, clips['Idle_Talking_Loop'])
bix.rotation_euler.z = math.radians(-35); bru.rotation_euler.z = math.radians(30)
bix.location.y = SPOT[1] + 0.1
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
# --- set + lights
import sets
getattr(sets, SET)()
for _a in (bix, bru): print('ground', _a.name, round(chars.ground(_a), 4))   # after the set: plant on the real floor
def light(kind, name, loc, energy, color, size=1.0, aim=(0, 0.2, 1.3)):
    l = bpy.data.lights.new(name, kind); l.energy = energy; l.color = color
    if kind == 'AREA': l.size = size
    else: l.shadow_soft_size = size
    o = bpy.data.objects.new(name, l); sc.collection.objects.link(o); o.location = loc
    t = bpy.data.objects.new(name + '_aim', None); sc.collection.objects.link(t); t.location = aim
    o.constraints.new('TRACK_TO').target = t; return o
sx, sy = SPOT; K = {'apartment': 1.0, 'gym': 1.3, 'street': 0.8, 'pizzeria': 0.9, 'supermarket': 0.55}[SET]                 # character light rig, follows the spot
FZ = chars.floor_height(sx, sy, set(bix.children) | set(bru.children) | {bix, bru})   # raised floors (sidewalk): rig and cameras follow
light('AREA', 'key', (sx + 1.8, sy - 2.0, FZ + 2.5), 150 * K, (1.0, 0.84, 0.7), 1.0, aim=(sx, sy, FZ + 1.3))
light('AREA', 'rim', (sx + 0.4, sy + 1.5, FZ + 2.6), 110 * K, (0.6, 0.72, 1.0), 0.8, aim=(sx, sy + 0.1, FZ + 1.6))
light('AREA', 'fill', (sx - 2.0, sy - 2.6, FZ + 1.4), 18 * K, (0.7, 0.75, 1.0), 3.0, aim=(sx, sy, FZ + 1.2))
# --- cameras: 3 shots cut with markers (two-shot push-in, Brutus close-up, Bix reaction)
def head_at(arm, frame):
    sc.frame_set(frame); return arm.matrix_world @ arm.pose.bones['Head'].head
def shot(name, start, loc0, loc1, aim, lens, fstop, end):
    cd = bpy.data.cameras.new(name); cd.lens = lens; cd.dof.use_dof = True; cd.dof.aperture_fstop = fstop
    c = bpy.data.objects.new(name, cd); sc.collection.objects.link(c)
    t = bpy.data.objects.new(name + '_aim', None); sc.collection.objects.link(t); t.location = aim
    c.constraints.new('TRACK_TO').target = t; cd.dof.focus_object = t
    c.location = loc0; c.keyframe_insert('location', frame=start); c.location = loc1; c.keyframe_insert('location', frame=end)
    m = sc.timeline_markers.new(name, frame=start); m.camera = c
    return c
L = F1 - F0 + 1; s1, s2 = F0 + int(L * 0.42), F0 + int(L * 0.72)
hb = head_at(bru, (s1 + s2) // 2); hx = head_at(bix, (s2 + F1) // 2)
mid = (hb + hx) / 2
shot('two', F0, (sx + 0.15, sy - 3.0, FZ + 1.5), (sx + 0.05, sy - 2.5, FZ + 1.45), (mid.x, sy + 0.1, FZ + 1.3), 35, 2.8, s1 - 1)
shot('cu_bru', s1, (hb.x + 0.55, hb.y - 1.35, hb.z - 0.02), (hb.x + 0.5, hb.y - 1.2, hb.z - 0.02), (hb.x, hb.y, hb.z - 0.06), 58, 2.0, s2 - 1)
shot('cu_bix', s2, (hx.x - 0.5, hx.y - 1.3, hx.z - 0.04), (hx.x - 0.47, hx.y - 1.22, hx.z - 0.04), (hx.x, hx.y, hx.z - 0.06), 58, 2.0, F1)
sc.camera = bpy.data.objects['two']
if os.environ.get('QA'):                        # QA=1 checks the scene before rendering, QA=only checks and stops
    import qa_scene; os.makedirs(OUT, exist_ok=True)
    qa_scene.run([bix, bru], range(F0, F1 + 1, max(1, (F1 - F0) // 10)), os.path.join(OUT, 'qa.json'))
    if os.environ['QA'] == 'only': sys.exit(0)
sc.render.engine = 'CYCLES'; sc.cycles.samples = SPP; sc.cycles.use_denoising = True
import render_cfg; render_cfg.apply(sc)
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1080, 1920, PCT
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Punchy'; sc.view_settings.exposure = -0.1
sc.render.film_transparent = False
sc.frame_start, sc.frame_end = F0, F1
if os.environ.get('RANGE'):                     # RANGE=25,48 renders only that sub-range (animation still timed on F0..F1)
    sc.frame_start, sc.frame_end = map(int, os.environ['RANGE'].split(','))
sc.render.filepath = os.path.join(OUT, 'f_'); sc.render.image_settings.file_format = 'PNG'
if os.environ.get('STILL'):                     # STILL=20,55,85 renders those frames as still_<f>.png
    for f in map(int, os.environ['STILL'].split(',')):
        sc.frame_set(f); sc.camera = [m.camera for m in sorted(sc.timeline_markers, key=lambda m: m.frame) if m.frame <= f][-1]
        sc.render.filepath = os.path.join(OUT, f'still_{f}.png'); bpy.ops.render.render(write_still=True)
else:
    bpy.ops.render.render(animation=True)
