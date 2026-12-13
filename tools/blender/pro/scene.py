# Blocky dialogue scene in a set, driven by real episode lines (recorded voices + word timings).
# Usage: SET=pizzeria python3 scene.py -- OUT EP LANG idx,idx,... [pct=100] [spp=16]
#   RANGE=a,b renders a sub-range (timing stays on the whole scene); STILL=f,f renders stills; QA=1|only runs qa_scene.
#   Writes OUT/timeline.json (line start times, audio files) for scene_audio.py.
import bpy, sys, os, math, json, random
sys.path.insert(0, os.path.dirname(__file__))
A = sys.argv[sys.argv.index('--') + 1:]
OUT, EP, LANG, IDX = A[0], A[1], A[2], [int(x) for x in A[3].split(',')]
PCT = int(A[4]) if len(A) > 4 else 100; SPP = int(A[5]) if len(A) > 5 else 16
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
FPS = 24; LEAD, GAP, TAIL = 0.4, 0.22, 0.9
bpy.ops.wm.read_factory_settings(use_empty=True)
import chars, blocky, lipsync, sets
os.makedirs(OUT, exist_ok=True)
ep = json.load(open(os.path.join(ROOT, 'episodes', f'{EP}.json')))
SET = os.environ.get('SET', ep.get('set', 'apartment'))

# ---- timeline from the recorded lines
lines, t = [], LEAD
for i in IDX:
    L = ep['lines'][i]; vd = os.path.join(ROOT, 'voices', EP, LANG); meta = json.load(open(os.path.join(vd, f'{i:03d}.json')))
    wav = os.path.join(vd, f'{i:03d}.wav')
    if not os.path.exists(wav): wav = os.path.join(vd, f'{i:03d}.mp3')
    lines.append(dict(i=i, who=L['who'], emo=L.get('emo', 'neutral'), react=L.get('react', 'neutral'), text=L[LANG],
                      t0=t, t1=t + meta['duration'], words=meta['words'], wav=wav))
    t += meta['duration'] + GAP
T = t - GAP + TAIL; F0, F1 = 1, int(math.ceil(T * FPS))
fr = lambda sec: int(round(sec * FPS)) + 1
json.dump(dict(fps=FPS, frames=F1, duration=T, lines=[dict(who=l['who'], t0=l['t0'], wav=l['wav'], text=l['text']) for l in lines]),
          open(os.path.join(OUT, 'timeline.json'), 'w'), indent=1)

# ---- characters
SPOT = {'apartment': (0.3, 0.15), 'gym': (1.2, 1.2), 'street': (-2.0, 4.25), 'pizzeria': (-0.6, 0.75), 'supermarket': (0.45, 0.3)}[SET]
sx, sy = SPOT
clips = chars.load_clips()
bix = blocky.build('bix', x=sx + 0.95); bru = blocky.build('brutus', x=sx - 1.05)   # blocks are wide: 2 m apart
for a in (bix, bru): a.location.y = sy
bix.rotation_euler.z = math.radians(-32); bru.rotation_euler.z = math.radians(28)
ARM = {'bix': bix, 'brutus': bru}


def nla(arm, base, talk, spans, blend=6):
    """Idle base track + talking strips (with blend in/out) over the frames this character speaks."""
    arm.animation_data_create(); arm.animation_data.action = None
    b = blocky.prep(arm, clips[base]); tb = arm.animation_data.nla_tracks.new(); tb.name = 'base'
    st = tb.strips.new('base', F0 - 30, b); n0 = st.action_frame_end - st.action_frame_start
    st.repeat = max(1.0, (F1 + 60) / max(1.0, n0)); st.extrapolation = 'HOLD'
    if not spans: return
    k = blocky.prep(arm, clips[talk]); tt = arm.animation_data.nla_tracks.new(); tt.name = 'talk'
    for a0, a1 in spans:
        s = tt.strips.new(f'talk{a0}', a0 - blend, k); n = s.action_frame_end - s.action_frame_start
        s.repeat = max(0.2, (a1 - a0 + 2 * blend) / max(1.0, n)); s.blend_in = blend; s.blend_out = blend; s.extrapolation = 'NOTHING'


for who, arm in ARM.items():
    spans = [(fr(l['t0']), fr(l['t1'])) for l in lines if l['who'] == who]
    nla(arm, 'Idle_Loop', 'Idle_Talking_Loop', spans)

# ---- faces: lip sync while speaking, emotion of the line / reaction while listening, blinks, look at the other
rnd = random.Random(11)
for who, arm in ARM.items():
    look = (-0.55, 0.0) if who == 'bix' else (0.55, 0.0)
    rest = 'tired' if who == 'bix' else 'neutral'
    st = {F0: dict(emo=rest, vis='rest', look=look)}
    cur = rest
    for l in lines:
        a = fr(l['t0'])
        if l['who'] == who:
            cur = l['emo']
            vis = lipsync.visemes(l['words'], l['wav'], LANG, FPS, 0.0, frame0=a)
            for f, v in vis.items(): st[f] = dict(emo=cur, vis=v, look=look, talk=0.0 if v in ('rest', 'M') else 1.0)
        else:
            cur = l.get('react', rest) if l.get('react') != 'neutral' else rest
            st[a + 6] = dict(emo=cur, vis='rest', look=look)
        st[fr(l['t1']) + 2] = dict(emo=cur, vis='rest', look=look)
    f = F0 + rnd.randint(20, 50)
    while f < F1:   # blinks: 1 frame half, 2 closed, 1 half
        base = st[max(k for k in st if k <= f)]
        for d, b in ((0, 0.5), (1, 1.0), (2, 1.0), (3, 0.5)):
            st[f + d] = dict(base, blink=b)
        st[f + 4] = dict(base, blink=0.0)
        f += rnd.randint(48, 96)
    rng = os.environ.get('RANGE'); fr_list = range(*(lambda a, b: (a, b + 1))(*map(int, rng.split(',')))) if rng else range(F0, F1 + 1)
    if os.environ.get('STILL'): fr_list = [int(x) for x in os.environ['STILL'].split(',')]
    blocky.face_track(arm, st, os.path.join(OUT, 'faces'), list(fr_list))

# ---- set, grounding, light rig
getattr(sets, SET)()
# clear loose furniture between the cameras and the actors (a chair in front of Bix in the two-shot); walls, floor,
# counters, hanging lamps stay: only meshes that are small, low and inside the staging corridor go
from mathutils import Vector
STRUCT = ('wall', 'room', 'floor', 'ceil', 'beam', 'wains', 'cap_', 'counter')
gone = 0
for o in list(bpy.data.objects):
    if o.type != 'MESH' or o in (bix, bru) or o.parent in (bix, bru) or o.name.lower().startswith(STRUCT): continue
    bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
    lo = Vector([min(v[i] for v in bb) for i in range(3)]); hi = Vector([max(v[i] for v in bb) for i in range(3)])
    if max(hi - lo) > 2.5 or lo.z > 0.05 or hi.z > 1.6: continue   # floor-standing furniture only (keeps shelf stock)
    if hi.x > sx - 2.4 and lo.x < sx + 2.0 and hi.y > sy - 3.9 and lo.y < sy + 0.45:
        bpy.data.objects.remove(o); gone += 1
print('cleared', gone)
for a in (bix, bru): print('ground', a.name, round(chars.ground(a), 4))
sc = bpy.context.scene; sc.render.fps = FPS
K = {'apartment': 1.0, 'gym': 1.3, 'street': 0.8, 'pizzeria': 0.9, 'supermarket': 0.55}[SET]
FZ = chars.floor_height(sx, sy, set(bix.children) | set(bru.children) | {bix, bru})


def light(name, loc, energy, color, size, aim):
    l = bpy.data.lights.new(name, 'AREA'); l.energy = energy; l.color = color; l.size = size
    o = bpy.data.objects.new(name, l); sc.collection.objects.link(o); o.location = loc
    t_ = bpy.data.objects.new(name + '_aim', None); sc.collection.objects.link(t_); t_.location = aim
    o.constraints.new('TRACK_TO').target = t_


light('key', (sx + 1.8, sy - 2.2, FZ + 2.6), 170 * K, (1.0, 0.84, 0.7), 1.2, (sx, sy, FZ + 1.1))
light('rim', (sx + 0.4, sy + 1.6, FZ + 2.7), 120 * K, (0.6, 0.72, 1.0), 0.8, (sx, sy + 0.1, FZ + 1.4))
light('fill', (sx - 2.0, sy - 2.6, FZ + 1.4), 26 * K, (0.7, 0.75, 1.0), 3.0, (sx, sy, FZ + 1.0))


# ---- cameras: two-shot on the first line, speaker close-ups after, listener reaction at the end
def head_at(arm, f):
    sc.frame_set(f); return arm.matrix_world @ arm.pose.bones['Head'].head


def shot(name, start, end, loc0, loc1, aim, lens, fstop):
    cd = bpy.data.cameras.new(name); cd.lens = lens; cd.dof.use_dof = True; cd.dof.aperture_fstop = fstop
    c = bpy.data.objects.new(name, cd); sc.collection.objects.link(c)
    t_ = bpy.data.objects.new(name + '_aim', None); sc.collection.objects.link(t_); t_.location = aim
    c.constraints.new('TRACK_TO').target = t_; cd.dof.focus_object = t_
    c.location = loc0; c.keyframe_insert('location', frame=start); c.location = loc1; c.keyframe_insert('location', frame=end)
    sc.timeline_markers.new(name, frame=start).camera = c


def close(who, a, b, name):
    arm = ARM[who]; h = head_at(arm, (a + b) // 2); hs = blocky.SPEC[who]['head'] * blocky.K
    sgn = 1 if who == 'brutus' else -1           # camera on the side the character turns to
    c = (h.x + sgn * 0.7, h.y - 2.25, h.z + hs * 0.25)   # chest-up, head in the upper third, slight push-in
    shot(name, a, b, c, (c[0] - sgn * 0.05, c[1] + 0.2, c[2]), (h.x, h.y, h.z + hs * 0.12), 40, 2.4)


mid = (head_at(bix, F0) + head_at(bru, F0)) / 2
for n, l in enumerate(lines):
    a = F0 if n == 0 else fr(l['t0']) - 3; b = (fr(lines[n + 1]['t0']) - 4) if n + 1 < len(lines) else F1
    if n == 0:
        cx = sx - 0.35   # visual centre: Brutus is much wider than Bix
        # back off up to 4 m, but stay 0.35 m in front of whatever is behind the camera (small rooms), and keep the
        # framed width (4.26 m at the actors) by widening the lens; 14 mm is the widest we allow
        dg = bpy.context.evaluated_depsgraph_get(); mine = set(bix.children) | set(bru.children) | {bix, bru}
        o_ = Vector((cx, sy, FZ + 1.25)); dist = 4.0
        while True:
            hit, loc, _, _, ob, _ = sc.ray_cast(dg, o_, Vector((0, -1, 0)), distance=dist + 0.4)
            if not hit or ob not in mine: break
            o_ = loc + Vector((0, -0.01, 0))
        if hit: dist = min(dist, (sy - loc.y) - 0.35)
        lens = max(14.0, dist * 20.25 / 4.26); push = min(0.25, dist * 0.06)
        print('two-shot', round(dist, 2), 'm', round(lens, 1), 'mm')
        shot('two', a, b, (cx, sy - dist, FZ + 1.25), (cx, sy - dist + push, FZ + 1.2), (cx, sy + 0.1, FZ + 0.95), lens, 4.0)
    else:
        close(l['who'], a, b, f'cu_{n}_{l["who"]}')
last = lines[-1]; other = 'bix' if last['who'] == 'brutus' else 'brutus'
close(other, fr(last['t1']) + 2, F1, 'react')
sc.camera = sorted(sc.timeline_markers, key=lambda m: m.frame)[0].camera

if os.environ.get('QA'):
    import qa_scene
    qa_scene.run([bix, bru], range(F0, F1 + 1, max(1, (F1 - F0) // 12)), os.path.join(OUT, 'qa.json'))
    if os.environ['QA'] == 'only': sys.exit(0)

sc.render.engine = 'CYCLES'; sc.cycles.samples = SPP; sc.cycles.use_denoising = True
import render_cfg; render_cfg.apply(sc)
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1080, 1920, PCT
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Punchy'; sc.view_settings.exposure = -0.1
sc.frame_start, sc.frame_end = F0, F1
if os.environ.get('RANGE'): sc.frame_start, sc.frame_end = map(int, os.environ['RANGE'].split(','))
sc.render.filepath = os.path.join(OUT, 'f_'); sc.render.image_settings.file_format = 'PNG'
if os.environ.get('STILL'):
    for f in map(int, os.environ['STILL'].split(',')):
        sc.frame_set(f); sc.camera = [m.camera for m in sorted(sc.timeline_markers, key=lambda m: m.frame) if m.frame <= f][-1]
        sc.render.filepath = os.path.join(OUT, f'still_{f}.png'); bpy.ops.render.render(write_still=True)
else:
    bpy.ops.render.render(animation=True)
print('frames', F1)
