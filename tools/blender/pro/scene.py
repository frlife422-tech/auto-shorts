# Blocky dialogue scene in a set, driven by real episode lines (recorded voices + word timings).
# Usage: SET=pizzeria python3 scene.py -- OUT EP LANG idx,idx,... [pct=100] [spp=16]
#   RANGE=a,b renders a sub-range (timing stays on the whole scene); STILL=f,f renders stills; QA=1|only runs qa_scene.
#   Writes OUT/timeline.json (line start times, audio files) for scene_audio.py.
import zlib
import bpy, sys, os, math, json, random
sys.path.insert(0, os.path.dirname(__file__))
A = sys.argv[sys.argv.index('--') + 1:]
OUT, EP, LANG, IDX = A[0], A[1], A[2], [int(x) for x in A[3].split(',')]
PCT = int(A[4]) if len(A) > 4 else 100; SPP = int(A[5]) if len(A) > 5 else 16
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
FPS = 24; LEAD, GAP, TAIL = 0.4, 0.22, 0.9
bpy.ops.wm.read_factory_settings(use_empty=True)
import chars, blocky, lipsync, sets, faces
os.makedirs(OUT, exist_ok=True)
_epf = os.environ.get('EPFILE') or os.path.join(ROOT, 'episodes', f'{EP}.json')
if not os.path.exists(_epf): _epf = os.path.join(ROOT, 'episodes', 'pilots', f'{EP}.json')
ep = json.load(open(_epf))   # EPFILE: test variant of the script
# multi-scene episodes: "scenes": [{"set": ..., "lines": [i, ...], "card": {"en": ..., "pt": ...}}]; SCENE=k renders scene k
SCN = ep['scenes'][int(os.environ['SCENE'])] if os.environ.get('SCENE') and ep.get('scenes') else None
if SCN: IDX = list(SCN['lines'])
SET = os.environ.get('SET') or (SCN or {}).get('set') or ep.get('set', 'apartment')

# ---- timeline from the recorded lines
def _loc_screen(sc_):
    """Phone screens / signs / cards in the episode's language: "screen": {..., "pt": {"title": ..., "msgs": [...]}}."""
    if not sc_: return sc_
    base = {k: v for k, v in sc_.items() if k not in ('en', 'pt')}; base.update(sc_.get(LANG) or {}); return base
OPEN_ACTS = {'fright', 'jump', 'slam', 'shocked', 'double', 'spill', 'throw', 'trip', 'stumble', 'cheer', 'angry', 'punch',
             'hit', 'flop', 'scared', 'squat', 'faceplant', 'rain', 'victory'}
DROP = 0.45   # s of total silence (music cut too) before a "drop" punchline
_l0 = ep['lines'][IDX[0]]
lines, t = [], (0.12 if (_l0.get('act') in OPEN_ACTS or _l0.get('emo') in ('shock_x', 'rage', 'panic')) else LEAD)
for i in IDX:
    L = ep['lines'][i]
    if L.get('drop') and lines: t += DROP
    vd = os.path.join(ROOT, os.environ.get('VOICES', 'voices'), EP, LANG); meta = json.load(open(os.path.join(vd, f'{i:03d}.json')))
    wav = os.path.join(vd, f'{i:03d}.wav')
    if not os.path.exists(wav): wav = os.path.join(vd, f'{i:03d}.mp3')
    lines.append(dict(i=i, who=L['who'], emo=L.get('emo', 'neutral'), react=L.get('react', 'neutral'), text=L[LANG],
                      act=L.get('act'), then=L.get('then'), react_act=L.get('react_act'), screen=_loc_screen(L.get('screen')), enter=L.get('enter'), move=L.get('move'),
                      t0=t, t1=t + meta['duration'], words=meta['words'], wav=wav, drop=bool(L.get('drop')), thumb=bool(L.get('thumb')),
                      cut=L.get('cut')))
    t += meta['duration'] + GAP
T = t - GAP + TAIL; F0, F1 = 1, int(math.ceil(T * FPS))
fr = lambda sec: int(round(sec * FPS)) + 1
json.dump(dict(fps=FPS, frames=F1, duration=T, lines=[dict(i=l['i'], who=l['who'], t0=l['t0'], t1=l['t1'], wav=l['wav'], text=l['text'], drop=l['drop'], sfx=ep['lines'][l['i']].get('drop_sfx', 'hit') if l['drop'] else None) for l in lines]),
          open(os.path.join(OUT, 'timeline.json'), 'w'), indent=1)
if os.environ.get('TL') == 'only': sys.exit(0)   # episode.py: just the scene's length

# ---- characters
def acting_pose_acts():   # acts that are poses on the bones they move (they layer on a seated body)
    import acting as _a; return _a.POSE_ACTS
SPOT = {'car': (0.0, 0.0), 'apartment': (0.3, 0.15), 'gym': (1.2, 1.2), 'street': (-2.0, 4.25), 'pizzeria': (-0.6, 0.3), 'supermarket': (0.45, 0.3),
        'studio': (0.0, 0.0)}[SET]
sx, sy = SPOT
clips = chars.load_clips()
bix = blocky.build('bix', x=sx + 0.95); bru = blocky.build('brutus', x=sx - 1.05)   # blocks are wide: 2 m apart
for a in (bix, bru): a.location.y = sy
bix.rotation_euler.z = math.radians(-32); bru.rotation_euler.z = math.radians(28)
ARM = {'bix': bix, 'brutus': bru}
# a scene's "cast": one name = a solo scene (confessional, narration...): that character centred, facing the lens,
# the other parked far away and hidden
CAST = list((SCN or {}).get('cast', ['bix', 'brutus'])); SOLO = CAST[0] if len(CAST) == 1 else None
if SOLO:
    _gone = ARM['bix' if SOLO == 'brutus' else 'brutus']
    ARM[SOLO].location.x = sx; ARM[SOLO].rotation_euler.z = 0.0
    _gone.location.x += 80.0
    for o in [_gone] + list(_gone.children): o.hide_render = True
# car scenes: both seated facing the road (-Y); the driver (scene/episode "driver", default Brutus) on the car's left
CARSET = SET == 'car'
if CARSET:
    DRIVER = (SCN or {}).get('driver') or ep.get('driver') or 'brutus'; RIDER = 'bix' if DRIVER == 'brutus' else 'brutus'
    for w_, x_ in ((DRIVER, sets.CAR['seat_x']), (RIDER, -sets.CAR['seat_x'])):
        ARM[w_].location = (x_, 0.0, 0.0); ARM[w_].rotation_euler.z = 0.0
    CAR_MAP = {'jump': 'shocked', 'flop': 'facepalm', 'squat': 'flex', 'trip': 'double', 'stumble': 'double', 'fright': 'shocked', 'faceplant': 'facepalm',
               'scared': 'shocked', 'throw': 'point', 'pickup': 'think', 'pushup': 'flex', 'burpee': 'flex', 'jacks': 'shocked',
               'victory': 'flex', 'cheer': 'shocked', 'defeated': 'facepalm', 'dance': 'shocked', 'punch': 'angry', 'hit': 'angry'}
    for l in lines:   # seated: no walking, no full-body clips (poses layer on the seated body)
        l['move'] = None; l['enter'] = None
        for k_ in ('act', 'then', 'react_act'):
            v_ = l.get(k_)
            if v_ and v_ != 'talk' and v_ not in acting_pose_acts(): l[k_] = CAR_MAP.get(v_, 'shocked')


def nla(arm, base, talk, spans, blend=6):
    """Idle base track + talking strips (with blend in/out) over the frames this character speaks."""
    arm.animation_data_create(); arm.animation_data.action = None
    b = blocky.prep(arm, clips[base]); tb = arm.animation_data.nla_tracks.new(); tb.name = 'base'
    st = tb.strips.new('base', F0 - 30, b); n0 = st.action_frame_end - st.action_frame_start
    st.repeat = max(1.0, (F1 + 60) / max(1.0, n0)); st.extrapolation = 'HOLD'
    if not spans: return
    k = blocky.prep(arm, clips[talk]); tt = arm.animation_data.nla_tracks.new(); tt.name = 'talk'
    merged = []
    for a0, a1 in sorted(spans):   # back-to-back lines of the same speaker: one strip
        if merged and a0 - merged[-1][1] < 2 * blend + 2: merged[-1][1] = max(merged[-1][1], a1)
        else: merged.append([a0, a1])
    for a0, a1 in merged:
        s = tt.strips.new(f'talk{a0}', a0 - blend, k); n = s.action_frame_end - s.action_frame_start
        s.repeat = max(0.2, (a1 - a0 + 2 * blend) / max(1.0, n)); s.blend_in = blend; s.blend_out = blend; s.extrapolation = 'NOTHING'


for who, arm in ARM.items():
    spans = [(fr(l['t0']), fr(l['t1'])) for l in lines if l['who'] == who]
    nla(arm, *(('Sitting_Idle_Loop', 'Sitting_Talking_Loop') if CARSET else ('Idle_Loop', 'Idle_Talking_Loop')), spans)

# ---- faces: lip sync while speaking, emotion of the line / reaction while listening, blinks, look at the other
rnd = random.Random(11)
for who, arm in ARM.items():
    look = (0.0, 0.0) if SOLO else (-0.55, 0.0) if who == 'bix' else (0.55, 0.0)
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
    keys = sorted(st); shake = {}
    for f in fr_list:   # comic tremor: the face decal jitters on rage / panic frames
        base = st[max([k for k in keys if k <= f] or keys[:1])]; amp = faces.TREMBLE.get(base['emo'])
        if amp: shake[f] = dict(base, jit=(round(amp * math.sin(f * 2.7), 4), round(amp * math.cos(f * 3.9), 4)))
    st.update(shake)
    blocky.face_track(arm, st, os.path.join(OUT, 'faces'), list(fr_list))

# ---- set, grounding, light rig
SETSP = getattr(sets, SET)(); sets.settle()   # loose items drop onto the surfaces under them
# a scene's "hide": set pieces that are gone in this scene (the couch grandma took home). What is left is the mark it
# leaves: a cleaner, lighter patch of floor with four dents where the feet stood
from mathutils import Vector
for _h in (SCN or {}).get('hide', []):
    for o in [o for o in bpy.data.objects if o.type == 'MESH' and o.name.lower().startswith(_h.lower()) and o.parent is None]:
        dg_ = bpy.context.evaluated_depsgraph_get(); oe = o.evaluated_get(dg_); P_ = [oe.matrix_world @ Vector(c) for c in oe.bound_box]
        x0_, x1_ = min(p.x for p in P_), max(p.x for p in P_); y0_, y1_ = min(p.y for p in P_), max(p.y for p in P_); z0_ = min(p.z for p in P_)
        for ch in list(o.children_recursive) + [o]: bpy.data.objects.remove(ch, do_unlink=True)
        pm = chars.mat(f'gone_{_h}', (0.78, 0.7, 0.58), rough=0.6)
        pm.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value = 0.3
        sets.box(f'gone_{_h}_mark', ((x0_ + x1_) / 2, (y0_ + y1_) / 2, z0_ + 0.0015), (x1_ - x0_ - 0.06, y1_ - y0_ - 0.06, 0.002), pm, bevel=0)
        dm = chars.mat(f'gone_{_h}_dent', (0.12, 0.09, 0.07), rough=0.8)
        for gx in (x0_ + 0.12, x1_ - 0.12):
            for gy in (y0_ + 0.12, y1_ - 0.12): sets.box(f'gone_{_h}_dent', (gx, gy, z0_ + 0.002), (0.07, 0.07, 0.003), dm, bevel=0)
        print('hidden for this scene:', _h, 'footprint', round(x1_ - x0_, 2), 'x', round(y1_ - y0_, 2))
# clear loose furniture between the cameras and the actors (a chair in front of Bix in the two-shot); walls, floor,
# counters, hanging lamps stay: only meshes that are small, low and inside the staging corridor go
from mathutils import Vector
STRUCT = ('wall', 'room', 'floor', 'ceil', 'beam', 'wains', 'cap_', 'counter')
gone = 0
for o in ([] if CARSET else list(bpy.data.objects)):
    try: o.name
    except ReferenceError: continue   # removed with its parent above
    if o.parent is not None and o.parent.type == 'MESH' and o.parent not in (bix, bru): continue   # goes with its parent
    if o.type != 'MESH' or o in (bix, bru) or o.parent in (bix, bru) or o.name.lower().startswith(STRUCT): continue
    bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
    lo = Vector([min(v[i] for v in bb) for i in range(3)]); hi = Vector([max(v[i] for v in bb) for i in range(3)])
    if max(hi - lo) > 2.5: continue
    floor_item = lo.z < 0.05 and hi.z < 1.6            # chairs, tables, boxes (keeps shelf stock and big units)
    hanging = 1.4 < lo.z < 2.75 and hi.z - lo.z < 1.6   # pendant lamps the actors would hit when they jump / flex
    if not (floor_item or hanging): continue
    in_corridor = hi.x > sx - 2.4 and lo.x < sx + 2.0 and hi.y > sy - 3.9 and lo.y < sy + 0.45
    near = any(hi.x > a.location.x - 1.7 and lo.x < a.location.x + 1.7 and hi.y > a.location.y - 1.7 and lo.y < a.location.y + 1.7 for a in (bix, bru))
    if (floor_item and (in_corridor or near)) or (hanging and near):
        for c in list(o.children_recursive): bpy.data.objects.remove(c)   # grouped parts (box logo, pizza toppings) go too
        bpy.data.objects.remove(o); gone += 1
while True:   # whatever rested on a removed table / chair goes with it (pizza boxes would float in mid-air)
    names = set(o.name for o in bpy.data.objects)
    orphan = [o for o in bpy.data.objects if o.get('loose') and o.get('on') and o['on'] not in names]
    if not orphan: break
    for o in orphan:
        for c in list(o.children_recursive): bpy.data.objects.remove(c)
        bpy.data.objects.remove(o); gone += 1
print('cleared', gone)
for a in (bix, bru): print('ground', a.name, round(chars.ground(a), 4))
sc = bpy.context.scene; sc.render.fps = FPS
K = {'car': 0.8, 'apartment': 1.0, 'gym': 1.3, 'street': 0.8, 'pizzeria': 0.9, 'supermarket': 0.55, 'studio': 1.1}[SET]
FZ = 0.0 if CARSET else chars.floor_height(sx, sy, set(bix.children) | set(bru.children) | {bix, bru})


# ---- acting: every line carries an action (and a second beat), props appear when used, inserts on screens
import acting, props
if CARSET:
    # hands on the wheel for the whole scene (above the talk loop, under the line actions)
    _dr = ARM[DRIVER]; t_ = _dr.animation_data.nla_tracks.new(); t_.name = 'drive'
    acting._strip(t_, 'drive', F0 - 30, acting.pose_action(_dr, 'drive', acting.P_drive), F1 - F0 + 60, blend=0, hold=True)
    dg = bpy.context.evaluated_depsgraph_get()
    def _box(objs, f):
        sc.frame_set(f); dg_ = bpy.context.evaluated_depsgraph_get(); P_ = []
        for o in objs:
            oe = o.evaluated_get(dg_); P_ += [oe.matrix_world @ Vector(c) for c in oe.bound_box]
        return P_
    for w_, arm_ in ARM.items():   # a seat fitted to each occupant: cushion under the hips, backrest on the back
        hips = [o for o in arm_.children if o.type == 'MESH' and o.parent_bone in ('pelvis', 'thigh_l', 'thigh_r')]
        back = [o for o in arm_.children if o.type == 'MESH' and o.parent_bone in ('pelvis', 'spine_01', 'spine_02', 'spine_03')]
        zc = min(min(p.z for p in _box(hips, f)) for f in range(F0, min(F1, F0 + 96), 12))
        yb = max(max(p.y for p in _box(back, f)) for f in range(F0, min(F1, F0 + 96), 12))
        sets.car_seat(f'car_seat_{w_}', arm_.location.x, yb + 0.03, zc - 0.005, blocky.SPEC[w_]['torsoW'] * blocky.K + 0.3)
        print('car seat', w_, 'top', round(zc, 2), 'back', round(yb, 2))
    hc = lambda bn: (lambda P_: sum(P_, Vector()) / len(P_))(_box(props.hand_parts(_dr, bn), F0 + 6))
    hl_, hr_ = hc('hand_l'), hc('hand_r'); mid_ = (hl_ + hr_) / 2; r_ = max(0.22, (hl_ - hr_).length / 2 / 0.87)
    nw_ = Vector((0, 0.9, 0.42)).normalized(); up_ = (Vector((0, 0, 1)) - nw_ * nw_.z).normalized()
    WHEEL = sets.car_wheel(tuple(mid_ - up_ * r_ * 0.5), nw_, r_)
    for o in [WHEEL] + list(WHEEL.children): o['prop'] = 1
    print('car wheel r', round(r_, 2), 'at', tuple(round(v, 2) for v in mid_))
    W_ = bpy.data.objects['car_world']; spd = float(os.environ.get('CAR_SPEED', '9'))
    W_.location.y = 0.0; W_.keyframe_insert('location', index=1, frame=F0)
    W_.location.y = spd * (F1 - F0) / FPS; W_.keyframe_insert('location', index=1, frame=F1)
    W_.keyframe_insert('location', index=2, frame=F0)
    for fc in chars.fcurves(W_.animation_data.action):
        for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
        if fc.array_index == 2:   # road bumps: the street bobs a little (reads as the car riding on it)
            m_ = fc.modifiers.new('NOISE'); m_.scale = 7; m_.strength = 0.02
KIT_DIR = os.path.join(OUT, 'kit'); os.makedirs(KIT_DIR, exist_ok=True)
PLAN = props.plan_sheet(os.path.join(KIT_DIR, 'plan.png'))
SPANS = {'bix': [], 'brutus': []}; LINE_ACT = {}
for n, l in enumerate(lines):
    a, b = fr(l['t0']), fr(l['t1'])
    act, then = l['act'] or 'talk', l['then']
    if l['move'] and l['move'].get('who', l['who']) == l['who']: act, then = 'talk', None   # walking and talking
    if act == 'phone' and not then: then = 'phone_show'
    if then and b - a > 30:
        m = a + (b - a) * 11 // 20
        SPANS[l['who']] += [(a, m - 3, act, n), (m + 3, b, then, n)]
    else:
        SPANS[l['who']].append((a, b, act, n))
    LINE_ACT[n] = act
    other_who = 'bix' if l['who'] == 'brutus' else 'brutus'
    if l['react_act']: SPANS[other_who].append((a + 6, b, l['react_act'], n))
    elif not os.environ.get('NOIDLE') and not SOLO and not l['move'] and b - a > 60 and n % 2 == 1:
        # idle personality while listening (every other line, long lines only): Brutus imposing (arms crossed, a
        # casual flex), Bix restless (snacking, sipping, scratching his chin)
        pick = ('cross', 'flex', 'cross') if other_who == 'brutus' else ('chips', 'think', 'sip')
        idle = pick[(n // 2) % 3]
        # behind the low slam table the arms must not swing down through its top on the way out of a fold
        if idle == 'cross' and any(x[2] == 'slam' for x in SPANS[other_who]): idle = 'flex'
        SPANS[other_who].append((a + 12, b - 4, idle, n))


def screen_png(k, who):
    n = SPANS[who][k][3]; sc_ = lines[n]['screen'] or {}
    path = os.path.join(KIT_DIR, f'screen_{who}_{k}.png')
    return props.phone_screen(path, sc_.get('title', 'Grandma'), sc_.get('msgs', [lines[n]['text']]), kind=sc_.get('kind', 'chat'))


def card_png(k, who):
    n = SPANS[who][k][3]; sc_ = lines[n]['screen'] or {}
    return props.card_png(os.path.join(KIT_DIR, f'card_{who}_{k}.png'), sc_.get('kind', 'declined'), 'pt' if LANG == 'pt' else 'en',
                          holder=sc_.get('title', who.upper()))


def sign_png(k, who):
    n = SPANS[who][k][3]; sc_ = lines[n]['screen'] or {}
    return props.sign_png(os.path.join(KIT_DIR, f'sign_{who}_{k}.png'), sc_.get('title', '$0.00'), (sc_.get('msgs') or [''])[0])


def _loc_label(lb):   # "label": {"en": ..., "pt": ...} or a plain string
    return (lb.get(LANG) or lb.get('en')) if isinstance(lb, dict) else lb


EVENTS = []
for who, arm in ARM.items():
    sp = sorted(SPANS[who])
    SPANS[who] = sp
    ev = acting.perform(arm, clips, [(a, b, act) for a, b, act, _ in sp], ARM['bix' if who == 'brutus' else 'brutus'], blocky.prep, F1,
                        dict(screen=lambda k, w=who: screen_png(k, w), plan=PLAN, dir=KIT_DIR,
                             card=lambda k, w=who: card_png(k, w), sign=lambda k, w=who: sign_png(k, w),
                             label=lambda k, w=who: _loc_label(ep['lines'][lines[SPANS[w][k][3]]['i']].get('label'))))
    EVENTS += [(who,) + e for e in ev]
print('acting', {w: [(a, b, x) for a, b, x, _ in SPANS[w]] for w in SPANS}, 'events', [(e[0], e[1], e[2]) for e in EVENTS])

# a slam needs something to land on: a small side table (with the pizza box on it) right under the fists, built for
# the whole scene so it is already there in the establishing frames
import sets as _S
from mathutils import Matrix
for who, sp in ([] if CARSET else SPANS.items()):
    for a, b, act, n in sp:
        if act != 'slam': continue
        arm = ARM[who]; pts = []; lows = []
        for f_ in range(a, min(b, a + 18) + 1):   # the whole strike: blend-in, impact squash, settle
            sc.frame_set(f_); dg = bpy.context.evaluated_depsgraph_get(); q_ = []
            for hb in ('hand_l', 'hand_r'):
                for o in props.hand_parts(arm, hb):
                    oe = o.evaluated_get(dg); q_ += [oe.matrix_world @ Vector(c) for c in oe.bound_box]
            if q_: lows.append(min(p.z for p in q_))
            if f_ == a + min(10, (b - a) // 2): pts = q_
        if not pts: continue
        ztop = min(lows) - 0.005; cx = sum(p.x for p in pts) / len(pts); cy = sum(p.y for p in pts) / len(pts)
        # only as wide as the two fists (+ a little): the hands hanging at the sides must not graze its corners
        rz = arm.rotation_euler.z; fw = (max(p.x for p in pts) - min(p.x for p in pts)) + 0.2
        M = chars.mat; wood = bpy.data.materials.get('slamtable') or M('slamtable', (0.42, 0.26, 0.15), rough=0.7, bump=0.3)
        fwd_ = Matrix.Rotation(rz, 3, 'Z') @ Vector((0, -1, 0)); cx += fwd_.x * 0.15; cy += fwd_.y * 0.15   # deeper toward the lens
        # the table's back edge stays clear of the body (belly, thighs, feet) over the whole scene: the fists overhang it
        o_ = arm.matrix_world.translation; fist = min((p - o_).dot(fwd_) for p in pts); front = -9.0
        for f_ in range(F0, F1 + 1, 4):
            sc.frame_set(f_); dg = bpy.context.evaluated_depsgraph_get(); o_ = arm.matrix_world.translation
            for o in arm.children:
                if o.type != 'MESH' or o.get('prop') or o.hide_render or (o.parent_type == 'BONE' and o.parent_bone.startswith(('hand_', 'lowerarm_', 'upperarm_'))): continue
                oe = o.evaluated_get(dg); front = max(front, max((oe.matrix_world @ Vector(c) - o_).dot(fwd_) for c in oe.bound_box))
        sc.frame_set(a + min(10, (b - a) // 2)); o_ = arm.matrix_world.translation
        dep = 0.85; cf = (Vector((cx, cy, 0)) - Vector((o_.x, o_.y, 0))).dot(fwd_)
        back = front + 0.04
        if cf - dep / 2 < back:   # move it out; shallower if the fists would end up off the back edge
            dep = max(0.5, min(dep, 2 * (cf + 0.15 - back))); cf2 = back + dep / 2
            cx += fwd_.x * (cf2 - cf); cy += fwd_.y * (cf2 - cf)
            print('slam table moved', round(cf2 - cf, 2), 'm out, depth', round(dep, 2), 'fists', round(fist - back, 2), 'm over the back edge')
        top = _S.box('slam_table', (cx, cy, ztop - 0.03), (max(0.6, fw), dep, 0.06), wood, bevel=0.1, rot=(0, 0, rz))
        legs = []
        for dx in (-1, 1):
            for dy in (-1, 1):
                off = Matrix.Rotation(rz, 3, 'Z') @ Vector((dx * (max(0.6, fw) / 2 - 0.06), dy * (dep / 2 - 0.065), 0))
                h_ = ztop - 0.06 - FZ
                legs.append(_S.box('slam_leg', (cx + off.x, cy + off.y, FZ + h_ / 2), (0.06, 0.06, h_), wood, bevel=0.1, rot=(0, 0, rz)))
        _S.group(top, legs)
        off = Matrix.Rotation(rz, 3, 'Z') @ Vector((0.0, -0.2, 0))   # the box in front of the fists, facing the lens
        _S.pizza_box((cx + off.x, cy + off.y, ztop), math.degrees(rz) + 8)
        print('slam table', who, 'line', n, 'top z', round(ztop - FZ, 2))
        break

# entrances: a speaker with "enter" jogs in from the side that has room (ray cast), facing the path, then turns
for n, l in enumerate(lines):
    if not l['enter']: continue
    arm = ARM[l['who']]; a = fr(l['t0']); home = arm.location.copy(); rz = arm.rotation_euler.z
    dg = bpy.context.evaluated_depsgraph_get(); mine = set(bix.children) | set(bru.children) | {bix, bru}
    side = 1 if l['who'] == 'bix' else -1; free = 3.0
    for zz in (0.15, 0.5, 0.9, 1.4):
        o_ = Vector((home.x + side * 0.6, home.y, FZ + zz))
        hit, loc, *_ = sc.ray_cast(dg, o_, Vector((side, 0, 0)), distance=3.6)
        if hit: free = min(free, (loc - o_).length - 0.55 + 0.6 - 0.6)
    free = max(0.8, free)
    start = home + Vector((side * free, 0.0, 0)); dur = int(free / 2.4 * FPS) + 4
    arm.location = start; arm.rotation_euler.z = math.atan2(-(home - start).x, (home - start).y) + math.pi
    arm.keyframe_insert('location', frame=max(F0, a - dur)); arm.keyframe_insert('rotation_euler', index=2, frame=max(F0, a - dur))
    arm.location = home; arm.keyframe_insert('location', frame=a)
    arm.keyframe_insert('rotation_euler', index=2, frame=a)
    arm.rotation_euler.z = rz; arm.keyframe_insert('rotation_euler', index=2, frame=a + 8)
    t_ = arm.animation_data.nla_tracks.new(); t_.name = 'enter'
    blocky.safe_end(arm, acting._strip(t_, f'jog{a}', max(F0, a - dur) - 2, blocky.prep(arm, clips['Jog_Fwd_Loop']), dur + 4, blend=2))
    print('enter', l['who'], 'from', tuple(round(v, 2) for v in start), dur, 'frames')


# ---- moves: "move": {"to": spot | [dx, dy] | "other" | "away", "style": walk|sneak|run|jog, "who": speaker by default}
# the character travels with its feet locked to the floor (locomotion.py) around furniture, and arrives facing the other
import locomotion
MOVES = {}
def _blocked(p0, p1):
    dg = bpy.context.evaluated_depsgraph_get(); mine = set(bix.children) | set(bru.children) | {bix, bru}
    d = p1 - p0; L = d.length
    if L < 1e-3: return False
    for zz in (0.25, 0.7, 1.1):
        for off in (-0.35, 0.35):   # the body is ~0.7 m wide: both shoulders' lines
            side = Vector((-d.y, d.x, 0)).normalized() * off
            o_ = Vector((p0.x, p0.y, FZ + zz)) + side
            hit, loc, _, _, ob, _ = sc.ray_cast(dg, o_, d.normalized(), distance=L)
            if hit and ob not in mine and not ob.get('prop'): return True
    return False
def _reach(p0, p1, margin=0.6):
    """How far toward p1 the body can go before a wall / furniture (keeps `margin` m of air in front)."""
    dg = bpy.context.evaluated_depsgraph_get(); mine = set(bix.children) | set(bru.children) | {bix, bru}
    d = p1 - p0; L = d.length; best = L
    if L < 1e-3: return p1
    for zz in (0.25, 0.7, 1.1):
        for off in (-0.35, 0.0, 0.35):
            o_ = Vector((p0.x, p0.y, FZ + zz)) + Vector((-d.y, d.x, 0)).normalized() * off
            hit, loc, _, _, ob, _ = sc.ray_cast(dg, o_, d.normalized(), distance=L + margin)
            if hit and ob not in mine and not ob.get('prop'): best = min(best, (loc - o_).length - margin)
    return p0 + d.normalized() * max(0.0, best)
def _route(p0, p1):
    if not _blocked(p0, p1): return [p1]
    d = p1 - p0; n = Vector((-d.y, d.x, 0)).normalized()
    for k in (0.8, -0.8, 1.6, -1.6, 2.4, -2.4):   # one detour point beside the middle of the path
        m = (p0 + p1) / 2 + n * k
        if not _blocked(p0, m) and not _blocked(m, p1): return [m, p1]
    return [p1]
for n, l in enumerate(lines):
    mv = l['move']
    if not mv: continue
    who = mv.get('who', l['who']); arm = ARM[who]; other = ARM['bix' if who == 'brutus' else 'brutus']
    a = fr(l['t0']); b = fr(l['t1'])
    arm.location = acting._loc_at(arm, a)
    p0 = arm.location.copy(); po = acting._loc_at(other, a); to = mv.get('to', 'other')
    if to == 'other': t_ = po + (p0 - po).normalized() * 1.35   # right up in the other's face
    elif to == 'away': t_ = p0 + (p0 - po).normalized() * 2.6
    elif isinstance(to, (list, tuple)): t_ = p0 + Vector((to[0], to[1], 0))
    else: t_ = Vector((SETSP[to][0], SETSP[to][1], p0.z))
    t_.z = p0.z
    X0_, X1_, Y0_, Y1_ = SETSP['bounds'][:4]   # stay inside the room, clear of the walls
    t_.x = min(max(t_.x, X0_ + 0.7), X1_ - 0.7); t_.y = min(max(t_.y, Y0_ + 0.7), Y1_ - 0.7)
    # an escape run stops well short of the wall: the run's last stride, the turn and the chaser's push-apart
    # (separation pass) all carry the body further on, and a wall TV / shelf sticks out of it
    if to == 'away': t_ = _reach(p0, t_, margin=1.0)
    elif isinstance(to, (list, tuple)): t_ = _reach(p0, t_)
    pts = _route(p0, t_); face = po - t_
    f_end = locomotion.travel(arm, clips, [(p.x, p.y) for p in pts], a, mv.get('style', 'walk'),
                              end_yaw=locomotion._face(face) if to != 'away' else None, max_frames=(b - a) + 30)
    MOVES[n] = (who, a, f_end)
    print('move', who, mv.get('style', 'walk'), 'to', to, tuple(round(v, 2) for v in t_), 'frames', a, f_end, 'via', len(pts) - 1)


def light(name, loc, energy, color, size, aim):
    l = bpy.data.lights.new(name, 'AREA'); l.energy = energy; l.color = color; l.size = size
    o = bpy.data.objects.new(name, l); sc.collection.objects.link(o); o.location = loc
    t_ = bpy.data.objects.new(name + '_aim', None); sc.collection.objects.link(t_); t_.location = aim
    o.constraints.new('TRACK_TO').target = t_


light('key', (sx + 1.8, sy - 2.2, FZ + 2.6), 170 * K, (1.0, 0.84, 0.7), 1.2, (sx, sy, FZ + 1.1))
light('rim', (sx + 0.4, sy + 1.6, FZ + 2.7), 120 * K, (0.6, 0.72, 1.0), 0.8, (sx, sy + 0.1, FZ + 1.4))
light('fill', (sx - 2.0, sy - 2.6, FZ + 1.4), 26 * K, (0.7, 0.75, 1.0), 3.0, (sx, sy, FZ + 1.0))


# ---- zero interpenetration between the two characters: during each action, if the bodies cross (an arm swing in a
# jump, a reach), the one acting moves away from the other just enough (delta_location, eased in over the action's
# anticipation, kept until the end of the line, eased back over the next 12 frames)
import props as _P
def _overlap(f, names=False):
    sc.frame_set(f)
    oa = [o for o in bix.children if o.type == 'MESH' and not o.get('prop') and not o.hide_render]
    ob_ = [o for o in bru.children if o.type == 'MESH' and not o.get('prop') and not o.hide_render]
    ta, _ = _P._bvh(oa); tb, _ = _P._bvh(ob_)
    pairs = ta.overlap(tb) if ta and tb else []
    if names and pairs:
        def owner(objs, i):
            for o in objs:
                n = len(o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.polygons)
                if i < n: return o.name
                i -= n
        print('OVLPAIRS', f, sorted({(owner(oa, i), owner(ob_, j)) for i, j in pairs})[:12])
    return len(pairs)
if os.environ.get('SEPDBG'):
    for f in map(int, os.environ["SEPDBG"].split(",")): print("OVLN", f, _overlap(f, True))
    sys.exit(0)
# ---- global sweep: overlaps the per-line pass can't see (strip blend-in/out between lines, a reaction under the
# other's line). Every 2nd frame of the whole timeline; each run of overlapping frames pushes one character apart on
# top of whatever offset it already has, eased in/out over 6 frames, growing until the run is clean.
def _dl_eval(a, f):
    out = Vector((0, 0, 0)); ad = a.animation_data
    if ad and ad.action:
        for fc in chars.fcurves(ad.action):
            if fc.data_path == 'delta_location': out[fc.array_index] = fc.evaluate(f)
    return out
def _mover(f):
    """Who moves for an overlap at frame f: the one doing a whole-body action, else the one acting, else Bix."""
    for want in (lambda x: x in acting.FULL_BODY, lambda x: x not in (None, 'talk', 'idle')):
        for who in ('bix', 'brutus'):
            if any(a - 8 <= f <= b + 12 and want(act) for a, b, act, _ in SPANS[who]): return who
    return 'bix'
import qa_scene as _Q
from mathutils import Matrix as _Mx
_CH = set(bix.children) | set(bru.children) | {bix, bru}
_SETBB = {o: _Q._obj_bbox(o) for o in sc.objects if o.type == 'MESH' and o not in _CH and not o.hide_render
          and not o.name.startswith(_Q.FLOORISH) and not o.get('debris') and not _Q._is_prop(o)}
_SETT = {}
def _set_hits(arm, fs):
    """Face pairs between this character and the set (furniture, walls, the ceiling fan) summed over frames fs."""
    n = 0
    for f in fs:
        sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
        tree, vs = _Q._bvh(_Q._parts(arm), dg)
        if not tree: continue
        bb = _Q._bbox(vs)
        for o, obb in _SETBB.items():
            if not _Q._hit(bb, obb): continue
            if o not in _SETT: _SETT[o] = _Q._bvh([o], dg)[0]
            k = len(tree.overlap(_SETT[o])) if _SETT[o] else 0
            if k > 3: n += k
    return n
def _dl_keys(arm):
    ad = arm.animation_data
    return {round(kp.co.x) for fc in (chars.fcurves(ad.action) if ad and ad.action else []) if fc.data_path == 'delta_location' for kp in fc.keyframe_points}
def _set_dl(arm, keys, val, had):
    for f, k in keys:
        arm.delta_location = val(f, k); arm.keyframe_insert('delta_location', frame=f)
    arm.delta_location = (0, 0, 0)
def _push(who, fs, keys, label):
    """Clear an overlap of the two bodies over frames fs by offsetting one of them (delta_location keys
    [(frame, weight)] on top of the offset it already has): the actor first, else the other one; straight apart,
    then swung 50 / 90 degrees either way; never into the set (furniture, walls, the ceiling fan over a jump)."""
    ow = 'bix' if who == 'brutus' else 'brutus'
    sc.frame_set(fs[len(fs) // 2])
    away = ARM[who].matrix_world.translation - ARM[ow].matrix_world.translation; away.z = 0; away.normalize()
    rot = lambda v, g: _Mx.Rotation(math.radians(g), 3, 'Z') @ v
    cands = [(who, away), (ow, -away)] + [(w_, rot(v_, g)) for g in (50, -50, 90, -90) for w_, v_ in ((who, away), (ow, -away))]
    base = {w_: {f: _dl_eval(ARM[w_], f) for f, _ in keys} for w_ in (who, ow)}
    had = {w_: _dl_keys(ARM[w_]) for w_ in (who, ow)}
    sub = fs[::2] or fs; hits0 = {w_: _set_hits(ARM[w_], sub) for w_ in (who, ow)}
    def restore(w_):
        arm = ARM[w_]
        for f, _ in keys:
            if f in had[w_]: arm.delta_location = base[w_][f]; arm.keyframe_insert('delta_location', frame=f)
            else:
                try: arm.keyframe_delete('delta_location', frame=f)
                except RuntimeError: pass
        arm.delta_location = (0, 0, 0)
    best = None
    for w_, v_ in cands:
        arm = ARM[w_]
        for d in (0.06, 0.12, 0.2, 0.3, 0.42, 0.55):
            _set_dl(arm, keys, lambda f, k: base[w_][f] + v_ * d * k, had)
            if max(_overlap(f) for f in fs) <= 8:
                h = _set_hits(arm, sub) - hits0[w_]
                if best is None or h < best[0]: best = (h, w_, v_.copy(), d)
                break
        restore(w_)
        if best and best[0] <= 10: break
    if best is None:
        print(label, 'FAILED', who, fs[0], fs[-1]); return
    h, w_, v_, d = best
    _set_dl(ARM[w_], keys, lambda f, k: base[w_][f] + v_ * d * k, had[w_])
    print(label, w_, fs[0], fs[-1], 'by', d, 'dir', tuple(round(x, 2) for x in v_), 'set pairs +', h)


_all = sorted(((who,) + sp for who in ('bix', 'brutus') for sp in SPANS[who]), key=lambda x: (x[3] not in acting.FULL_BODY, x[1]))
for who, a, b, act, n in _all:   # big whole-body actions first: the one jumping makes room, not the one standing
    if act in (None, 'talk', 'idle', 'phone'): continue
    # only the frames where the offset is fully in (a+4..b) are judged here; a touch outside them belongs to the
    # neighbouring line and is caught by its own pass or by the global sweep
    fs = list(range(max(F0, a + 4), min(F1, b), 3))
    if not fs or max(_overlap(f) for f in fs) <= 8: continue
    _push(who, fs, ((max(F0, a - 6), 0.0), (a + 4, 1.0), (b, 1.0), (min(F1, b + 12), 0.0)), f'separate {act}')

# global sweep: every 2nd frame of the whole timeline; each run of overlapping frames is pushed apart
bad = [f for f in range(F0, F1 + 1, 2) if _overlap(f) > 8]
runs = []
for f in bad:
    if runs and f - runs[-1][1] <= 6: runs[-1][1] = f
    else: runs.append([f, f])
for r0, r1 in runs:
    kf = [max(F0, r0 - 6), r0, r1, min(F1, r1 + 6)]
    if kf[1] == kf[0]: kf[1] += 1
    if kf[3] == kf[2]: kf[2] -= 1
    _push(_mover((r0 + r1) // 2), list(range(r0, r1 + 1)), tuple(zip(kf, (0.0, 1.0, 1.0, 0.0))), 'sweep')

# ---- floor lock: no body part ever goes below the floor under the character (a flop that sinks the head into the
# floor, a jump crouch that pushes the soles down). Measured every frame; the character is raised exactly enough
# (delta_location z, separate from the separation offsets in x/y), eased over 2 frames each side.
def floor_lock(arms):
    ign = set(o for a in arms for o in [a] + list(a.children_recursive))
    ign |= set(o for o in sc.objects if o.get('prop'))
    parts = {a: [o for o in a.children if o.type == 'MESH' and not o.get('prop')] for a in arms}
    lift = {a: {} for a in arms}; why = {}
    for f in range(F0, F1 + 1):
        sc.frame_set(f)
        for a in arms:
            r = a.matrix_world.translation
            fl = chars.floor_height(r.x, r.y, ign, top=r.z + 0.3)
            pts = [((o.matrix_world @ Vector(c)).z, o.name) for o in parts[a] if not o.hide_render for c in o.bound_box]
            if not pts: continue   # character hidden in this scene (not in its cast)
            lo, lp = min(pts)
            d = fl - lo
            if d > 0.008: lift[a][f] = d; why.setdefault(a.name, []).append((round(d * 100, 1), f, lp, round(fl, 3)))
    for a in arms:
        L = lift[a]
        if not L: continue
        sm = {f: max(L.get(g, 0.0) for g in range(f - 2, f + 3)) for f in range(F0, F1 + 1)}
        need = sorted(f for f, v in sm.items() if v > 0)
        fc = next((c for c in chars.fcurves(a.animation_data.action) if c.data_path == 'delta_location' and c.array_index == 2), None) \
            if a.animation_data and a.animation_data.action else None
        if fc:   # zero z keys of the separation pass inside a lifted stretch would pull it back down
            for i in reversed([i for i, k in enumerate(fc.keyframe_points) if any(abs(k.co.x - f) <= 1 for f in need)]):
                fc.keyframe_points.remove(fc.keyframe_points[i])
        keys = set(need) | {f - 1 for f in need} | {f + 1 for f in need}
        for f in sorted(keys):
            a.delta_location[2] = sm.get(f, 0.0); a.keyframe_insert('delta_location', index=2, frame=f)
        a.delta_location[2] = 0.0
        print('floor lock', a.name, len(need), 'frames, max', round(max(sm.values()) * 100, 1), 'cm', 'worst', sorted(why.get(a.name, []))[-4:],
              'parts', sorted({w[2] for w in why.get(a.name, [])})[:8])


from mathutils import Vector
floor_lock([bix, bru])

# ---- pickup / throw (Mixamo clips) handle a real object: "obj" on the line (soda | wallet | pizza), default a pizza box to
# pick up and a soda cup to throw. Pickup: the object waits on the floor where the hand reaches lowest, then rides in
# the hand. Throw: in the hand until the hand is fastest (release), then a ballistic arc with spin; if the arc meets
# the other character it bonks off them and drops. All baked per frame, after every pose fix, so the hand is final.
def _mk_obj(kind, nm):
    if kind == 'wallet': return props.wallet(nm), 0.02
    if kind == 'pizza': return sets.pizza_box((0, 0, 0)), 0.03
    if kind == 'flour':
        o_ = props.flour(nm, KIT_DIR, scale=0.95, label=(_loc_label({'en': 'FLOUR', 'pt': 'FARINHA'}))); return o_, o_.dimensions.z / 2
    return props.soda(nm), 0.09 * blocky.K
def _hand(arm, f):
    sc.frame_set(f); return arm.matrix_world @ props.hand_center(arm, 'r')
def _bbox(arm, f):
    sc.frame_set(f); dg_ = bpy.context.evaluated_depsgraph_get(); P_ = []
    for o in arm.children:
        if o.type == 'MESH' and not o.hide_render and not o.get('prop'):
            oe = o.evaluated_get(dg_); P_ += [oe.matrix_world @ Vector(c) for c in oe.bound_box]
    return Vector([min(p[i] for p in P_) for i in range(3)]), Vector([max(p[i] for p in P_) for i in range(3)])
for who, sp in SPANS.items():
    arm = ARM[who]; oth = ARM['bix' if who == 'brutus' else 'brutus']
    for a, b, act, n in sp:
        if act not in ('pickup', 'throw'): continue
        kind = lines[n].get('obj') or ep['lines'][lines[n]['i']].get('obj') or ('pizza' if act == 'pickup' else 'soda')
        ob, hh = _mk_obj(kind, f'{act}{a}'); ob['prop'] = 1
        if act == 'throw': ob.scale = (1.5, 1.5, 1.5); hh *= 1.5   # a cartoon-size cup: it has to read in a wide shot
        H = {f: _hand(arm, f) for f in range(a, b + 1)}
        keys = {}
        if act == 'pickup':
            # skip the blend-in at the span start (the hand can dip there before the clip's own bend)
            fs = list(range(a + int((b - a) * 0.2), a + int((b - a) * 0.75) + 1)); fg = min(fs, key=lambda f: H[f].z)
            rest = H[fg] - Vector((0, 0, hh * 0.6))
            if rest.z - FZ > hh + 0.15:   # the bend doesn't reach the floor: the object waits on a stool at hand height
                top = rest.z - hh; m_ = bpy.data.materials.get('stoolwood') or chars.mat('stoolwood', (0.42, 0.26, 0.14), rough=0.7, bump=0.3)
                st = sets.box('stool', (rest.x, rest.y, (FZ + top) / 2), (0.42, 0.42, top - FZ), m_, bevel=0.03)
                print('pickup stool top', round(top - FZ, 2))
            else: rest = Vector((rest.x, rest.y, FZ + hh))
            for f in range(F0, b + 1): keys[f] = rest if f < fg else H[f] - Vector((0, 0, hh * 0.6))
            show_from = F0; print('pickup', who, kind, 'grab at', fg, 'hand z', [round(H[f].z - FZ, 2) for f in range(a, b + 1, 8)])
        else:
            fs = list(range(a + 4, b)); spd = {f: (H[f] - H[f - 1]).length for f in fs}; fr_ = max(fs, key=lambda f: spd[f])
            for f in range(a, fr_ + 1): keys[f] = H[f]
            p = H[fr_].copy(); v = (H[fr_] - H[fr_ - 1]) * FPS * 1.15 + Vector((0, 0, 1.2)); g = Vector((0, 0, -9.8)); f = fr_
            lo, hi = _bbox(oth, fr_); bonked = False
            if (ep['lines'][lines[n]['i']].get('at') or 'other') == 'other':   # aimed at the other one's chest (the comic beat)
                tgt = (lo + hi) / 2 + Vector((0, 0, (hi.z - lo.z) * 0.15)); dh = Vector((tgt.x - p.x, tgt.y - p.y, 0))
                T_ = max(0.25, dh.length / 6.0); v = dh / T_ + Vector((0, 0, (tgt.z - p.z) / T_ + 4.9 * T_))
            dg_ = bpy.context.evaluated_depsgraph_get(); mine_ = set(arm.children) | set(oth.children) | {arm, oth, ob} | set(ob.children_recursive)
            while f < b + 30:
                f += 1; v += g / FPS; q = p + v / FPS
                d_ = q - p; hit, loc, nrm, *_r = sc.ray_cast(dg_, p, d_.normalized(), distance=d_.length + hh) if d_.length > 1e-6 else (False,) * 6
                if hit and _r[1] not in mine_ and not _r[1].get('prop') and v.length > 0.6:   # wall / furniture: bounce off it
                    q = loc - d_.normalized() * hh; v = (v - 2 * v.dot(nrm) * nrm) * 0.35
                    if nrm.z < 0.7: print('throw hits', _r[1].name, 'frame', f)
                p = q
                if not bonked and all(lo[i] - 0.05 <= p[i] <= hi[i] + 0.05 for i in range(3)):
                    v = Vector((-v.x * 0.25, -v.y * 0.25, 1.0)); bonked = True; print('throw bonk', who, '->', oth.name, 'frame', f)
                if p.z <= FZ + hh: p.z = FZ + hh; v = Vector((v.x * 0.3, v.y * 0.3, -v.z * 0.25 if abs(v.z) > 1.0 else 0.0))
                keys[f] = p.copy()
            show_from = a; print('throw', who, kind, 'release', fr_)
        spin = 0.0
        for f in sorted(keys):
            ob.location = keys[f]; ob.keyframe_insert('location', frame=f)
            if act == 'throw' and f > fr_ and keys[f].z > FZ + hh + 0.01:
                spin += 0.45; ob.rotation_euler = (spin, spin * 0.6, 0); ob.keyframe_insert('rotation_euler', frame=f)
        props.show(ob, [(show_from, max(keys))])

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
    # handheld: slow noise on the aim point (~0.25 deg), so no shot is a dead tripod frame
    dist = (Vector(loc0) - Vector(aim)).length; t_.keyframe_insert('location', frame=start)
    for i, fc in enumerate(chars.fcurves(t_.animation_data.action)):
        m = fc.modifiers.new('NOISE'); m.scale = 38; m.strength = dist * (0.009 if i < 2 else 0.006); m.phase = (zlib.crc32(name.encode()) % 97) + i * 13
    return c


def fit(c, who, a, b, margin=0.05):
    """Widen the lens (and if that is not enough lift the aim) until the head, with room above it, and the hips stay
    inside the frame for the whole shot: a jump apex or a fall must not cut the head at the top."""
    from bpy_extras.object_utils import world_to_camera_view as w2c
    arm = ARM[who]; aim = c.constraints[0].target; fs = list(range(a, b + 1, 3)) or [a]
    def pts(f):
        sc.frame_set(f); M = arm.matrix_world; hb = arm.pose.bones['Head']
        return [M @ hb.tail + Vector((0, 0, 0.12)), M @ hb.head, M @ arm.pose.bones['pelvis'].head]
    P = {f: pts(f) for f in fs}
    def ok():
        for f in fs:
            sc.frame_set(f)
            for p in P[f]:
                v = w2c(sc, c, p)
                if v.z <= 0 or not (margin < v.x < 1 - margin and margin < v.y < 1 - margin): return False
        return True
    for _ in range(12):
        if ok(): return c
        if c.data.lens > 15.0: c.data.lens = max(14.0, c.data.lens * 0.9)
        else:   # the aim is keyed (handheld noise rides on its curves): move the key
            for fc in chars.fcurves(aim.animation_data.action):
                if fc.data_path == 'location' and fc.array_index == 2:
                    for kp in fc.keyframe_points: kp.co.y += 0.08; kp.handle_left.y += 0.08; kp.handle_right.y += 0.08
    print('fit: could not frame', c.name); return c


def mid_shot(who, a, b, name):
    """Full-body shot of a character doing something physical (the other partly in frame)."""
    arm = ARM[who]; h = head_at(arm, (a + b) // 2); sgn = 1 if who == 'brutus' else -1
    d = room_back(h.x + sgn * 0.8, h.y, FZ + 1.05, 3.1); lens = max(14.0, 24.0 * d / 3.1)
    c = (h.x + sgn * 0.8 * d / 3.1, h.y - d, FZ + 1.1)
    return fit(shot(name, a, b, c, (c[0] - sgn * 0.06, c[1] + min(0.3, d * 0.08), c[2]), (h.x, h.y, FZ + 0.9), lens, 3.2), who, a, b)


def side_shot(who, a, b, name):
    """Three-quarter side view for a body action that reads in profile (a squat: hips back, knees forward):
    from the side that has room, 55 degrees off the front, at hip height."""
    arm = ARM[who]; sc.frame_set(a); p = arm.matrix_world.translation.copy()
    # where he really faces (he turns to the other character through the bones, not the object): the object's -Y put
    # the camera behind him in the street scene
    fwd = face_dir(arm, a); sc.frame_set(a); side = Vector((-fwd.y, fwd.x, 0))
    oth = ARM['bix' if who == 'brutus' else 'brutus']; po = oth.matrix_world.translation.copy(); po.z = 0
    rad = 0.75 if oth is bru else 0.55   # the other body's half-width plus air: it must not stand in the sight line
    def clear(dv, L):
        q = Vector((p.x, p.y, 0)); e = q + dv * L; e.z = 0; u = e - q
        t = max(0.0, min(1.0, (po - q).dot(u) / u.length_squared)); return (q + u * t - po).length > rad
    best = None
    for ang in (55, 70, 40, 85):   # 3/4 front: the hips going back still read, and from eye height the face is above the arms
        for sg in (1, -1):
            d = (fwd * math.cos(math.radians(ang)) + side * sg * math.sin(math.radians(ang))).normalized()
            free = _reach(p, p + d * 3.0, margin=0.35); room = min(2.8, (free - p).length)
            if room < 1.6 or not clear(d, room): continue
            if best is None or room > best[0] + 0.05: best = (room, d)
        if best: break
    if best is None: return mid_shot(who, a, b, name)
    room, d = best; print('side_shot', who, a, b, 'room', round(room, 2), 'dir', tuple(round(x, 2) for x in d))
    # lens above the standing eye line, looking down at the hips: the squat's arms reach forward at chin height on
    # the way down, and from hip or eye height the sight line to the face ran behind them (P003 'Squats keep me
    # fresh!', gate run 50457269129); from above it passes over them
    hz = head_at(arm, a).z; sc.frame_set(a)
    dist = min(2.8, room); c = p + d * dist + Vector((0, 0, hz - p.z + float(os.environ.get("SQ_DZ", 0.35))))   # SQ_DZ: test knob
    aim = Vector((p.x, p.y, FZ + 0.55)); lens = max(16.0, 26.0 * dist / 2.8)
    return fit(shot(name, a, b, tuple(c), tuple(c + (aim - c).normalized() * 0.08), tuple(aim), lens, 3.2), who, a, b)


def flop_shot(who, a, b, name):
    """The character falls on its back: look down from the front at where the body lands."""
    arm = ARM[who]; sc.frame_set(a); land = arm.matrix_world @ Vector((0, 0.75, 0)); land.z = FZ + 0.22   # facing at the fall's start
    fwd = (arm.matrix_world.to_3x3() @ Vector((0, -1, 0))); fwd.z = 0; fwd.normalize()
    # far enough that the first stagger (toward the lens) stays sharp, but in front of any wall behind the camera
    p0 = Vector((land.x, land.y, FZ)); d = max(1.4, min(2.1, (_reach(p0, p0 + fwd * 2.1, margin=0.35) - p0).length))
    c = land + fwd * d + Vector((0, 0, 1.5))
    return fit(shot(name, a, b, tuple(c), tuple(land + fwd * (d - 0.2) + Vector((0, 0, 1.35))), tuple(land), 26, 3.0), who, a, b)


def _lying(who, f):
    """Still down from an earlier flop at frame f (held until the character's next real act)."""
    for w_, k_, ea, eb, _o in EVENTS:
        if w_ != who or k_ != 'lie' or f < ea: continue
        nx = [a2 for a2, b2, act2, _ in SPANS[who] if a2 >= eb and act2 not in (None, 'talk', 'idle')]
        if f < (min(nx) if nx else F1 + 1): return True
    return False


def lie_shot(who, a, b, name):
    """The character lies on its back (chin tucked, looking down its body): from above the belly, a little to the
    side, looking down at the face. A camera at standing height in front would see only the soles."""
    arm = ARM[who]; sc.frame_set(b); M = arm.matrix_world; hb = arm.pose.bones['Head']   # framed on the flat pose
    face = M @ ((hb.head + hb.tail) / 2); hip = M @ arm.pose.bones['pelvis'].head
    ax = face - hip; ax.z = 0; ax.normalize(); side = Vector((-ax.y, ax.x, 0))
    sg = 1 if (side.dot(Vector((0, -1, 0))) >= 0) else -1   # the side nearer the room's front (the open side)
    c0 = face - ax * 1.2 + side * sg * 0.55 + Vector((0, 0, 1.3)); c1 = c0 + (face - c0).normalized() * 0.08
    return fit(shot(name, a, b, tuple(c0), tuple(c1), tuple(face + Vector((0, 0, 0.04)) - ax * 0.05), 24, 2.8), who, a, b)


def room_back(x, y, z, want):
    """How far a camera can back off from (x, y) toward -Y before something is behind it (0.35 m margin)."""
    dg = bpy.context.evaluated_depsgraph_get(); mine = set(bix.children) | set(bru.children) | {bix, bru}
    o_ = Vector((x, y, z))
    while True:
        hit, loc, _, _, ob, _ = sc.ray_cast(dg, o_, Vector((0, -1, 0)), distance=want + 0.4)
        if not hit or (ob not in mine and not ob.get('prop')): break
        o_ = loc + Vector((0, -0.01, 0))
    return min(want, (y - loc.y) - 0.35) if hit else want


def insert_screen(ob, a, b, name):
    """Close insert on a phone / sheet held toward the camera: in front of its printed face."""
    sc.frame_set((a + b) // 2); Mw = ob.matrix_world; loc = Mw.translation.copy()
    nrm = -(Mw.to_3x3() @ Vector((0, 0, 1))).normalized()
    D = max(0.62, 1.3 * (max(ob.dimensions) / 2) / (20.25 / 2 / 40))   # whole board fits the (narrow) frame width
    c = loc + nrm * D + Vector((0, 0, 0.03))
    return shot(name, a, b, c, loc + nrm * D * 0.8 + Vector((0, 0, 0.03)), loc, 40, 2.8)


def insert_gift(who, a, b, name):
    arm = ARM[who]; sc.frame_set(a + 12); h = head_at(arm, a + 12)
    fwd = arm.matrix_world.to_3x3() @ Vector((0, -1, 0))
    tgt = Vector((h.x, h.y, h.z - 0.45)) + fwd * 0.35
    c = tgt + fwd * 1.3 + Vector((0, 0, 0.35))
    return shot(name, a, b, c, tgt + fwd * 1.1 + Vector((0, 0, 0.3)), tgt, 35, 2.8)


def track_shot(who, a, b, f_end, name):
    """Walk-and-talk: the camera travels beside the moving character, a little ahead of it, so the face reads."""
    arm = ARM[who]; P = []
    for f in sorted(set(range(a, b + 1, 4)) | {b}):   # the whole shot: the body keeps settling after the run
        sc.frame_set(f); P.append((f, arm.matrix_world.translation.copy()))
    d = P[-1][1] - P[0][1]; d.z = 0
    d = d.normalized() if d.length > 0.2 else Vector((1, 0, 0))
    side = Vector((-d.y, d.x, 0))
    if side.y > 0: side = -side   # the open side of the stage is toward -Y
    dg = bpy.context.evaluated_depsgraph_get(); mine = set(bix.children) | set(bru.children) | {bix, bru}
    def room(aim, want):   # fraction of `want` that is free of walls / furniture (0.3 m margin); the actors don't count
        o_ = aim.copy(); dn = want.normalized()
        for _ in range(12):
            hit, loc, nrm, _, ob, _ = sc.ray_cast(dg, o_, dn, distance=want.length + 0.9 - (o_ - aim).length)
            if not hit: return 1.0
            if ob in mine or ob.get('prop'): o_ = loc + dn * 0.01; continue
            back = 0.3 / max(0.25, abs(dn.dot(nrm)))   # 0.3 m of air measured square to the wall, not along a grazing ray
            if (loc - aim).length - back >= want.length: return 1.0
            return max(0.0, ((loc - aim).length - back) / want.length)
        return 1.0
    up = Vector((0, 0, 0.45)); best = None
    for w in (side * 2.7 + d * 1.1, side * 2.7, side * 2.7 - d * 1.1, side * 2.0 + d * 0.6, side * 2.0 - d * 0.8):
        k = min(room(p + Vector((0, 0, 0.85)) + d * 0.25, w + up) for f, p in P)   # one framing for the whole move
        if best is None or k > best[0] + 0.05: best = (k, w)
        if k >= 1.0: break
    k, w = best; want = (w + up) * min(1.0, max(0.4, k))
    print('track', name, 'room', round(k, 2), 'offset', tuple(round(v, 2) for v in w))
    c = None
    for f, p in P:
        aim = p + Vector((0, 0, 0.85)) + d * 0.25
        cl = aim + want * min(1.0, room(aim, want))   # never into a wall near the end of the run (0.3 m of air)
        if c is None:
            c = shot(name, a, b, tuple(cl), tuple(cl), tuple(aim), max(16.0, 26.0 * min(1.0, k)), 3.0); tg = c.constraints[0].target
        c.location = cl; c.keyframe_insert('location', frame=f)
        tg.location = aim; tg.keyframe_insert('location', frame=f)
    return c


def face_dir(arm, f):
    """Horizontal direction the face points at frame f (the rig faces -Y at rest)."""
    sc.frame_set(f); hb = arm.pose.bones['Head']
    d = (arm.matrix_world.to_3x3() @ hb.matrix.to_3x3()) @ (hb.bone.matrix_local.to_3x3().inverted() @ Vector((0, -1, 0)))
    d.z = 0; return d.normalized() if d.length > 1e-4 else Vector((0, -1, 0))


def room_dir(o_, d, want):
    """How far a camera can back off from o_ along d before a wall/set piece (0.35 m margin, characters ignored)."""
    dg = bpy.context.evaluated_depsgraph_get(); mine = set(bix.children) | set(bru.children) | {bix, bru}
    st = Vector(o_); p_ = st.copy()
    for _ in range(8):
        hit, loc, _, _, ob, _ = sc.ray_cast(dg, p_, d, distance=want + 0.4 - (p_ - st).length)
        if not hit: return want
        if ob not in mine and not ob.get('prop'): break
        p_ = loc + d * 0.01
    return max(0.6, min(want, (loc - st).length - 0.35))


def close(who, a, b, name):
    arm = ARM[who]; m = (a + b) // 2; h = head_at(arm, m); hs = blocky.SPEC[who]['head'] * blocky.K
    sgn = 1 if who == 'brutus' else -1           # camera on the side the character turns to
    fd = face_dir(arm, m)
    h0, h1 = head_at(arm, a), head_at(arm, b); tr = h1 - h0; tr.z = 0
    if tr.length > 0.6:   # on the move (running off / at someone): a wide from ahead of the run, so he comes toward the lens and stays whole
        d = tr.normalized(); far = room_dir(h1, d, 4.2)
        c = h1 + d * far + Vector((0, 0, hs * 0.1)); aim = (h0 + h1) / 2 + Vector((0, 0, -hs * 0.6))
        print('close_branch', name, 'moving'); shot(name, a, b, tuple(c), tuple(c + (aim - c).normalized() * -0.15), tuple(aim), 24, 4.0); return
    if fd.y > -0.35:   # turned away from the usual -Y lens (running off, facing the back wall): go round to the face
        side = Vector((-fd.y, fd.x, 0))
        # facing a wall leaves ~1 m: try angles round the face, keep the roomiest, and open the lens to the same
        # framing (40 mm at 2.35 m) so a short throw does not turn into a face filling the frame
        best = None
        for w in (0.7 * sgn, -0.7 * sgn, 1.4 * sgn, -1.4 * sgn, 0.0):
            d_ = (fd * 2.25 + side * w).normalized(); r_ = room_dir(h, d_, 2.35)
            if best is None or r_ > best[0] + 0.05: best = (r_, d_)
        dist, d_ = best; lens = max(18.0, 40.0 * dist / 2.35)
        c = h + d_ * dist + Vector((0, 0, hs * 0.25))
        c1 = c + (h - c).normalized() * min(0.2, dist * 0.08)
        print('close_branch', name, 'turned', round(dist, 2)); shot(name, a, b, tuple(c), tuple(c1), (h.x, h.y, h.z + hs * 0.12), lens, 2.4); return
    else:
        c = (h.x + sgn * 0.7, h.y - 2.25, h.z + hs * 0.25)   # chest-up, head in the upper third, slight push-in
        c1 = (c[0] - sgn * 0.05, c[1] + 0.2, c[2])
    shot(name, a, b, c, c1, (h.x, h.y, h.z + hs * 0.12), 40, 2.4)


mid = (head_at(bix, F0) + head_at(bru, F0)) / 2


def hook_shot(who, a, b, name):
    """Frame 1 is already moving: a crash zoom (fast push-in that brakes in ~9 frames) onto the speaker of line 0,
    ending chest-up (or full body for a physical act), then a slow drift in."""
    arm = ARM[who]; h = head_at(arm, min(b, a + 8)); sgn = 1 if who == 'brutus' else -1
    wide = LINE_ACT.get(0) in acting.WIDE
    far = Vector((sgn * 1.0, -3.6, -0.15)); near = Vector((sgn * 0.45, -(2.3 if wide else 1.55), -0.05 if not wide else -0.3))
    d = room_back(h.x + sgn * 0.6, h.y, h.z, 3.6) / 3.6; far *= max(0.55, d)
    c0 = h + far; c1 = h + near; aim = h + Vector((0, 0, -0.45 if wide else -0.05))
    c = shot(name, a, b, tuple(c0), tuple(c1 + (c1 - aim).normalized() * -0.12), tuple(aim), 28.0 if wide else 34.0, 2.6)
    fc = [f for f in chars.fcurves(c.animation_data.action) if f.data_path == 'location']
    for i, f in enumerate(fc):   # brake: most of the travel happens in the first 9 frames
        f.keyframe_points.insert(a + 9, c1[i]); 
        for kp in f.keyframe_points: kp.interpolation = 'SINE'; kp.easing = 'EASE_OUT'
    c = fit(c, who, a, b) if wide else c
    # the dolly alone barely reads in small rooms (no space behind the camera): the zoom does the crash. Lens opens at
    # ~half the final focal length on frame 1 and slams to it in 8 frames (wider is always safe for framing)
    L = c.data.lens; c.data.lens = max(12.0, L * 0.5); c.data.keyframe_insert('lens', frame=a)
    c.data.lens = L; c.data.keyframe_insert('lens', frame=a + 8)
    for f in chars.fcurves(c.data.animation_data.action):
        for kp in f.keyframe_points: kp.interpolation = 'EXPO'; kp.easing = 'EASE_OUT'
    return c


def car_two(a, b, name, crash=False):
    """Car: from outside, above the hood, through the windshield (glass reflections, the street sliding behind)."""
    # a 3/4 angle from the passenger's front corner: the two stagger in depth, so they fit a vertical frame (straight
    # on, side by side, they make a thin strip between the hood and the roof)
    hd, hr = head_at(ARM[DRIVER], a), head_at(ARM[RIDER], a); hz = (hd.z + hr.z) / 2; C = sets.CAR
    sg = 1 if hr.x > 0 else -1; mid = (hd + hr) / 2
    # tested (stills car4-car7): low or level angles from outside leave the hood on half the frame; high over the hood,
    # looking down through the windshield, the hood drops out: roof edge + street on top, both faces, dash below
    c0 = Vector((sg * 0.8, C['dash_y'] - 2.0, hz + 1.25)); c1 = c0 + (mid - c0).normalized() * 0.3
    c = shot(name, a, b, tuple(c0), tuple(c1), (mid.x, mid.y, hz - 0.15), 22.0, 8.0)
    if crash:
        L = c.data.lens; c.data.lens = L * 0.55; c.data.keyframe_insert('lens', frame=a); c.data.lens = L; c.data.keyframe_insert('lens', frame=a + 8)
        for f in chars.fcurves(c.data.animation_data.action):
            for kp in f.keyframe_points: kp.interpolation = 'EXPO'; kp.easing = 'EASE_OUT'
    return c


def car_single(who, a, b, name):
    """Car: inside, from the dashboard corner on the other occupant's side: 3/4 front of `who` as they turn to talk."""
    h = head_at(ARM[who], (a + b) // 2); sg = 1 if ARM[who].location.x > 0 else -1; C = sets.CAR
    if who == 'brutus':   # too big for a camera on the dash: through the windshield, on the side he turns to
        c0 = Vector((h.x - sg * 0.95, C['dash_y'] - 1.25, h.z + 0.05)); c1 = c0 + (h - c0).normalized() * 0.12
        return shot(name, a, b, tuple(c0), tuple(c1), (h.x - sg * 0.1, h.y, h.z - 0.25), 26.0, 5.6)
    c0 = Vector((-sg * 0.5, C['dash_y'] + 0.06, h.z - 0.02)); c1 = c0 + (h - c0).normalized() * 0.1
    return shot(name, a, b, tuple(c0), tuple(c1), (h.x, h.y, h.z - 0.18), 24.0, 2.8)


def solo_shot(who, a, b, name, wide=False):
    """Talking to the lens (confessional / narration): frontal, chest-up (or knees-up when wide), slow push-in."""
    arm = ARM[who]; h = head_at(arm, (a + b) // 2); hs = blocky.SPEC[who]['head'] * blocky.K
    d = room_back(h.x, h.y, h.z, 3.4 if wide else 2.4); lens = (24.0 if wide else 38.0) * d / (3.4 if wide else 2.4)
    c = (h.x, h.y - d, h.z + hs * (0.05 if wide else 0.2))
    return fit(shot(name, a, b, c, (c[0], c[1] + min(0.25, d * 0.08), c[2]), (h.x, h.y, h.z - (0.35 if wide else 0.0)), max(16.0, lens), 2.8), who, a, b)
for n, l in enumerate(lines):
    a = F0 if n == 0 else fr(l['t0']) - 3; b = (fr(lines[n + 1]['t0']) - 4) if n + 1 < len(lines) else F1
    if CARSET:   # two-shot through the windshield to open and on every 4th line / big gesture, singles from the dash
        cam = car_two(a, b, f'car2_{n}', crash=n == 0 and not os.environ.get('NOHOOK')) if (n % 4 == 0 or LINE_ACT[n] in ('slam', 'shocked', 'double')) \
            else car_single(l['who'], a, b, f'cu_{n}_{l["who"]}')
    elif SOLO:
        cam = solo_shot(SOLO, a, b, f'solo_{n}', wide=n == 0 or LINE_ACT[n] in acting.WIDE)
    elif n == 0 and not os.environ.get('NOHOOK'):
        cam = hook_shot(l['who'], a, b, 'hook')
    elif n == 0:
        cx = sx - 0.35   # visual centre: Brutus is much wider than Bix
        # back off up to 4 m, but stay 0.35 m in front of whatever is behind the camera (small rooms), and keep the
        # framed width (4.26 m at the actors) by widening the lens; 14 mm is the widest we allow
        # small rooms: try a few diagonals and take the direction with the most room behind the camera
        dg = bpy.context.evaluated_depsgraph_get(); mine = set(bix.children) | set(bru.children) | {bix, bru}
        best = None
        for yaw in (0, 20, -20, 35, -35):
            dv = Vector((math.sin(math.radians(yaw)), -math.cos(math.radians(yaw)), 0)); o_ = Vector((cx, sy, FZ + 1.25)); dist = 4.0
            while True:
                hit, loc, _, _, ob, _ = sc.ray_cast(dg, o_, dv, distance=4.4)
                if not hit or (ob not in mine and not ob.get('prop')): break
                o_ = loc + dv * 0.01
            if hit: dist = min(dist, (loc - Vector((cx, sy, FZ + 1.25))).length - 0.35)
            score = dist - 0.006 * abs(yaw)
            if best is None or score > best[0]: best = (score, yaw, dist, dv)
        _, yaw, dist, dv = best
        lens = max(16.0, dist * 20.25 / 4.26); push = min(0.3, dist * 0.07)
        print('two-shot', round(dist, 2), 'm', round(lens, 1), 'mm', 'yaw', yaw)
        c0 = Vector((cx, sy, FZ + 1.25)) + dv * dist; c1 = Vector((cx, sy, FZ + 1.2)) + dv * (dist - push)
        cam = shot('two', a, b, tuple(c0), tuple(c1), (cx, sy + 0.1, FZ + 0.95), lens, 4.0)
    else:
        if n in MOVES: cam = track_shot(MOVES[n][0], a, b, MOVES[n][2], f'mv_{n}_{MOVES[n][0]}')
        elif LINE_ACT[n] == 'flop':
            cam = flop_shot(l['who'], a, b, f'cu_{n}_{l["who"]}')
            down = [ea for w_, k_, ea, eb, _o in EVENTS if w_ == l['who'] and k_ == 'lie' and a <= ea < b - 20]
            if down: cam = lie_shot(l['who'], down[0], b, f'lie_{n}_{l["who"]}')   # cut in once flat on the back
        elif _lying(l['who'], a): cam = lie_shot(l['who'], a, b, f'cu_{n}_{l["who"]}')
        elif LINE_ACT[n] == 'squat': cam = side_shot(l['who'], a, b, f'cu_{n}_{l["who"]}')
        else: cam = (mid_shot if LINE_ACT[n] in acting.WIDE else close)(l['who'], a, b, f'cu_{n}_{l["who"]}')
    # inserts: a screen turned toward the camera, a gift being opened; then back to the line's camera
    for who, kind, ea, eb, ob in EVENTS:
        if not (a <= ea < b): continue
        if kind == 'screen':
            i0 = ea + 4; i1 = min(eb, i0 + 30)
            if i1 - i0 < 14: continue
            insert_screen(ob, i0, i1, f'ins_{n}')
        elif kind == 'gift_open':
            i0 = ea + 2; i1 = min(eb, ea + 30); insert_gift(who, i0, i1, f'gift_{n}')
        else: continue
        if i1 < b - 6: sc.timeline_markers.new(f'back_{n}', frame=i1).camera = cam
# ---- "insert": {"obj": "sofa", "word": "Sofia"}: a quick close on a set piece the moment a word is said (a name
# given to the couch), slow push-in, shallow focus, a warm pink kiss of light on it only during the insert
import re as _re
for n, l in enumerate(lines):
    ins = ep['lines'][l['i']].get('insert')
    if not ins: continue
    a = fr(l['t0']); b = fr(l['t1']); wd = ins.get('word', ''); wd = wd.get(LANG, '') if isinstance(wd, dict) else wd
    want = _re.sub(r'\W', '', wd).lower()
    w_ = next((w for w in l['words'] if _re.sub(r'\W', '', w['text']).lower() == want), None)
    obs = [o for o in bpy.data.objects if o.type == 'MESH' and ins['obj'].lower() in o.name.lower() and (o.parent is None or o.parent.type != 'MESH')]
    if not obs or not w_: print('insert: no', ins['obj'] if not obs else 'word ' + want, 'on line', n); continue
    o = obs[0]; dg_ = bpy.context.evaluated_depsgraph_get(); oe = o.evaluated_get(dg_); P_ = [oe.matrix_world @ Vector(c) for c in oe.bound_box]
    c_ = sum(P_, Vector()) / 8; half = max(max(p.x for p in P_) - min(p.x for p in P_), max(p.y for p in P_) - min(p.y for p in P_)) / 2
    fwd_ = o.matrix_world.to_3x3() @ Vector((0, -1, 0)); fwd_.z = 0; fwd_.normalize(); side_ = Vector((-fwd_.y, fwd_.x, 0))
    i0 = max(a + 1, fr(l['t0'] + w_['start']) - 1); i1 = i0 + int(ins.get('frames', 26))
    # a CLOSE: the middle of the piece (a seat cushion of the couch), ~1.3 m off its front, never the whole thing
    D = min(0.62 * half / (10.125 / 26) + 0.4, 1.3 + half * 0.3); aim_ = c_ + Vector((0, 0, 0.05))
    c0 = aim_ + fwd_ * D + side_ * D * 0.25 + Vector((0, 0, 0.35))
    # nothing between the lens and the piece on any frame of the insert (an actor's arm, a lamp): pull in until clear
    for f_ in range(i0, i0 + int(ins.get('frames', 26)) + 1, 3):
        sc.frame_set(f_); dg_ = bpy.context.evaluated_depsgraph_get(); d_ = c0 - aim_
        hit, loc, _n, _i, ob_, _m = sc.ray_cast(dg_, aim_ + d_.normalized() * (half * 0.6), d_.normalized(), distance=d_.length)
        if hit and ob_ is not o and ob_.parent is not o: c0 = loc - d_.normalized() * 0.2
    c1 = aim_ + (c0 - aim_) * 0.8
    if ins.get('view') == 'up':   # a thing on the ceiling: from head height, looking up at it, a bit to the front
        sc.frame_set(fr(l['t0'])); h_ = head_at(ARM[l['who']], fr(l['t0']))
        c0 = Vector((h_.x + 0.4, h_.y - 2.2, h_.z - 0.25)); c1 = c0 + (aim_ - c0) * 0.15   # the speaker's head low in frame
    cam_ = [m.camera for m in sorted(sc.timeline_markers, key=lambda m: m.frame) if m.frame <= i0][-1]
    shot(f'obj_{n}', i0, i1, tuple(c0), tuple(c1), tuple(aim_), 18.0 if ins.get('view') == 'up' else 26.0, 2.2 if ins.get('view') != 'up' else 5.6)
    if i1 < (fr(lines[n + 1]['t0']) if n + 1 < len(lines) else F1) - 4: sc.timeline_markers.new(f'objback_{n}', frame=i1).camera = cam_
    ld = bpy.data.lights.new(f'obj_{n}_glow', 'AREA'); ld.size = 1.2; ld.color = (1.0, 0.55, 0.7); lo = bpy.data.objects.new(f'obj_{n}_glow', ld)
    sc.collection.objects.link(lo); lo.location = c0 + Vector((0, 0, 0.6)); lo.rotation_euler = (aim_ - lo.location).to_track_quat('-Z', 'Y').to_euler()
    for f_, e_ in ((i0 - 1, 0.0), (i0 + 3, 160.0), (i1 - 3, 160.0), (i1 + 1, 0.0)): ld.energy = e_; ld.keyframe_insert('energy', frame=f_)
    print('insert', ins['obj'], 'on', repr(w_['text']), 'frames', i0, i1)

last = lines[-1]; other = 'bix' if last['who'] == 'brutus' else 'brutus'
if SOLO: solo_shot(SOLO, fr(last['t1']) + 2, F1, 'react')
elif CARSET: car_single(other, fr(last['t1']) + 2, F1, 'react')
elif _lying(last['who'], F1 - 1): lie_shot(last['who'], fr(last['t1']) + 2, F1, 'react')   # the button: flat on the floor
else: close(other, fr(last['t1']) + 2, F1, 'react')
sc.camera = sorted(sc.timeline_markers, key=lambda m: m.frame)[0].camera

# ---- whip pans: on chosen cuts the outgoing shot whips sideways in its last 4 frames and the incoming one lands from
# the other side in its first 4 (motion blur on), like a fast camera swing between the two. Chosen by "cut": "whip"
# on a line, and automatically on double takes / frights / shock reactions, at most one every 6 s.
def _aim_shift(cam, f0, f1, off):
    """Key the aim target so it is at its normal place at f0 and shifted by `off` at f1 (noise kept on top)."""
    tg = cam.constraints[0].target; fcs = [f for f in chars.fcurves(tg.animation_data.action) if f.data_path == 'location']
    base = {}
    for f in fcs:
        for m in f.modifiers: m.mute = True
        base[f.array_index] = (f.evaluate(f0), f.evaluate(f1))
        for m in f.modifiers: m.mute = False
    for f in fcs:
        b0, b1 = base[f.array_index]
        f.keyframe_points.insert(f0, b0); kp = f.keyframe_points.insert(f1, b1 + off[f.array_index])
        for k in f.keyframe_points:
            if k.co.x in (f0, f1): k.interpolation = 'SINE'; k.easing = 'EASE_IN' if k.co.x == f0 and off.length else 'EASE_OUT'
WHIPS = []
if not SOLO:
    mk = sorted([m for m in sc.timeline_markers if m.camera and not m.name.startswith(('ins_', 'gift_', 'back_'))], key=lambda m: m.frame)
    last = -999
    for prev_m, m in zip(mk, mk[1:]):
        n_ = next((k for k, l in enumerate(lines) if abs(fr(l['t0']) - 3 - m.frame) <= 1), None)
        if n_ is None: continue
        l_ = lines[n_]; auto = LINE_ACT.get(n_) in ('double', 'fright') or l_['react_act'] in ('double', 'fright')
        if not (l_['cut'] == 'whip' or auto) or m.frame - last < 6 * FPS or m.frame - prev_m.frame < 16: continue
        A, B = prev_m.camera, m.camera
        ra = A.matrix_world.to_3x3() @ Vector((1, 0, 0)); rb = B.matrix_world.to_3x3() @ Vector((1, 0, 0))
        d = (B.constraints[0].target.location - A.constraints[0].target.location); sgn = 1 if d.dot(ra) >= 0 else -1
        da = (A.constraints[0].target.location - A.location).length; db = (B.constraints[0].target.location - B.location).length
        _aim_shift(A, m.frame - 4, m.frame - 1, ra * sgn * da * 0.9)                     # swing out toward the next subject
        _aim_shift(B, m.frame + 4, m.frame, rb * -sgn * db * 0.9)                         # land from the other side
        WHIPS.append(m.frame); last = m.frame
    if WHIPS: sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = 0.35
print('whips', WHIPS)

# ---- thumbnail camera: extreme close-up of the speaker on the "thumb" line (never cut into the edit), at the peak of
# the line's action, framing the face and the hand that holds the line's object
THUMB = None
for n, l in enumerate(lines):
    if not l['thumb']: continue
    arm = ARM[l['who']]; a = fr(l['t0']); b = fr(l['t1']); fpk = min(b, a + 14)
    if LINE_ACT.get(n) == 'spill': fpk = min(b, a + 24)   # the burst (a+8) has bloomed around the face by then
    else:   # the face must read: the frame of the line where the head is most upright (a sad droop shows only hair)
        def _up(f):
            sc.frame_set(f); pb_ = arm.pose.bones['Head']; return (arm.matrix_world @ pb_.tail - arm.matrix_world @ pb_.head).normalized().z
        ups = [(f, _up(f)) for f in range(a + 4, max(a + 5, b - 2), 2)]
        good = [f for f, u in ups if u >= 0.93]
        fpk = (min(good, key=lambda f: abs(f - (a + 14))) if good else max(ups, key=lambda t: t[1])[0]) if ups else fpk
    h = head_at(arm, fpk); hand = arm.matrix_world @ arm.pose.bones['hand_r'].head
    aim = h * 0.75 + hand * 0.25 if (l['screen'] or LINE_ACT.get(n) in acting.PROP_OF or LINE_ACT.get(n) in ('spill', 'chips', 'sign', 'card', 'cash')) else h
    # the cover title covers the top ~40 % of the image: aim above the head so the face sits in the lower half, the
    # camera in front of the FACE (head yaw at that frame), focus on the face surface, not the head centre
    pb = arm.pose.bones['Head']; B_ = arm.data.bones['Head']
    fwd = ((arm.matrix_world @ pb.matrix @ B_.matrix_local.inverted()).to_3x3() @ Vector((0, -1, 0)))
    tilt = max(-0.55, min(0.25, fwd.z)); fwd.z = 0; fwd.normalize()   # a head still bowed: the lens comes lower, into the face
    hdir = (arm.matrix_world @ pb.tail - arm.matrix_world @ pb.head).normalized()
    if CARSET: fwd = Vector((-(1 if arm.location.x > 0 else -1) * 0.5, sets.CAR['dash_y'] + 0.06, 0)) - Vector((h.x, h.y, 0)); fwd.normalize()
    side = Vector((-fwd.y, fwd.x, 0)); hs = blocky.SPEC[l['who']]['head'] * blocky.K
    dist = 1.55 if aim is not h else 1.3
    if LINE_ACT.get(n) == 'spill': dist = 2.1   # wider: the burst around the face is the picture
    cpos = aim + fwd * dist + side * 0.22 + Vector((0, 0, 0.1 + tilt * dist * 0.8))
    cd = bpy.data.cameras.new('thumb'); cd.lens = 38; cd.dof.use_dof = True; cd.dof.aperture_fstop = 4.0
    THUMB = bpy.data.objects.new('thumb', cd); sc.collection.objects.link(THUMB); THUMB.location = cpos
    tg = bpy.data.objects.new('thumb_aim', None); sc.collection.objects.link(tg); tg.location = aim + (hdir if aim is h else Vector((0, 0, 1))) * hs * 0.55
    THUMB.constraints.new('TRACK_TO').target = tg; cd.dof.focus_distance = max(0.3, dist - hs * 0.5); THUMB['frame'] = fpk; THUMB['who'] = l['who']
    print('thumb', l['who'], 'frame', fpk, 'tilt', round(tilt, 2), 'head', tuple(round(v, 2) for v in h), 'fwd', tuple(round(v, 2) for v in fwd), 'cam', tuple(round(v, 2) for v in cpos)); break

if os.environ.get('HEADDBG'):   # debug: world direction each head faces + camera position, at the given frames
    for f in map(int, os.environ['HEADDBG'].split(',')):
        sc.frame_set(f)
        ta_, va_ = _P._bvh([o for o in bix.children if o.type == 'MESH' and not o.get('prop') and not o.hide_render])
        tb_, vb_ = _P._bvh([o for o in bru.children if o.type == 'MESH' and not o.get('prop') and not o.hide_render])
        pairs = ta_.overlap(tb_)
        print('OVL', f, len(pairs), 'bix x', round(min(v.x for v in va_), 2), round(max(v.x for v in va_), 2), 'bru x', round(min(v.x for v in vb_), 2), round(max(v.x for v in vb_), 2))
        names_a = [o.name for o in bix.children if o.type == 'MESH' and not o.get('prop') and not o.hide_render]
        print('   bix parts', len(names_a), [o.name for o in bix.children if o.type == 'MESH' and o.get('prop')][:5])
        sc.frame_set(f); cam_ = [m.camera for m in sorted(sc.timeline_markers, key=lambda m: m.frame) if m.frame <= f][-1]
        for a_ in (bix, bru):
            pb = a_.pose.bones['Head']; B_ = a_.data.bones['Head']
            fd = (a_.matrix_world @ pb.matrix @ B_.matrix_local.inverted()).to_3x3() @ Vector((0, -1, 0))
            tr = [(t.name, [(s_.name, round(s_.influence, 2)) for s_ in t.strips if s_.frame_start <= f <= s_.frame_end]) for t in a_.animation_data.nla_tracks]
            import props as P_
            for o_ in [o_ for o_ in bpy.data.objects if o_.get('held_by') == a_.name and not o_.hide_render]:
                print('GRIP', f, o_.name, [(h_, [(hp.name, round(P_.signed_gap(P_.tree_of(o_), [hp]) * 1000, 1)) for hp in P_.hand_parts(a_, h_)]) for h_ in ('hand_l', 'hand_r')])
                for c_ in P_.tree_of(o_): print('   part', c_.name, round(P_.signed_gap([c_], P_.hand_parts(a_, 'hand_l')) * 1000, 1))
            print('HEAD', f, a_.name, tuple(round(v, 2) for v in fd.normalized()), 'cam', tuple(round(v, 2) for v in cam_.matrix_world.translation), [x for x in tr if x[1]])
            for bn in ('pelvis', 'spine_01', 'spine_02', 'spine_03', 'neck_01', 'Head', 'clavicle_r', 'upperarm_r', 'lowerarm_r', 'hand_r', 'thigh_l', 'calf_l', 'foot_l'):
                pbn = a_.pose.bones[bn]; yv = pbn.matrix.to_3x3().normalized().col[1]
                print('   BONE', a_.name, bn, 'head', tuple(round(v, 3) for v in pbn.head), 'y', tuple(round(v, 2) for v in yv), 'q', tuple(round(v, 3) for v in pbn.rotation_quaternion), 'loc', tuple(round(v, 3) for v in pbn.location))
            print('   OBJ', a_.name, 'scale', tuple(round(v, 3) for v in a_.scale), 'dloc', tuple(round(v, 3) for v in a_.delta_location), 'loc', tuple(round(v, 3) for v in a_.location))
    sys.exit(0)

if os.environ.get('DBGPY'): exec(open(os.environ['DBGPY']).read())   # debugging hook: run a script on the built scene

if os.environ.get('QA'):
    import qa_scene
    # falls / lying down get every frame checked (the body is closest to the floor and the set there); "lying" = the
    # second half of a flop / faceplant / trip span, when the body rests on the ground
    _fall = [(ARM[w].name, a, b, act) for w in CAST for a, b, act, _ in SPANS[w] if act in ('flop', 'faceplant', 'trip', 'stumble')]
    _fr = sorted(set(range(F0, F1 + 1, int(os.environ.get('QASTEP', '3')))) | {f for _, a, b, _x in _fall for f in range(a, b + 1)})
    def _down_end(nm, b):   # a flop stays down (held) until that character's next real act, or the scene end
        w = 'bix' if nm == ARM['bix'].name else 'brutus'
        nx = [a2 for a2, b2, act2, _ in SPANS[w] if a2 >= b and act2 not in (None, 'talk', 'idle')]
        return min(nx) - 2 if nx else F1 - 2
    # a flop is still falling until ~frame 42 of the clip (impact ~36 + settle): a short line must not check it mid-air
    _lie = [(nm, (max(a + (b - a) // 2, a + 42) if act == 'flop' else a + (b - a) // 2), (_down_end(nm, b) if act == 'flop' else b - 6))
            for nm, a, b, act in _fall if act in ('flop', 'faceplant')]
    _lie = [t for t in _lie if t[1] < t[2]]
    # acts that take the pelvis low on purpose (and a flop stays down until the next real act)
    _LOW = {'flop', 'faceplant', 'trip', 'squat', 'jump', 'pushup', 'burpee', 'pickup', 'scared', 'fright', 'sit', 'defeated', 'sad'}
    _LOW.add('stumble')
    _low = [(ARM[w].name, a - 8, (_down_end(ARM[w].name, b) + 2 if act == 'flop' else b + 10)) for w in CAST for a, b, act, _ in SPANS[w] if act in _LOW]
    if CARSET: _low = [(ARM[w].name, F0, F1) for w in CAST]   # seated in the car on purpose
    print('QA frames', len(_fr), 'falls', _fall, 'lying', _lie)
    _qa = qa_scene.run([ARM[w] for w in CAST], _fr, os.path.join(OUT, 'qa.json'), lying=_lie, whips=WHIPS, low_ok=_low)
    _bad = json.load(open(os.path.join(OUT, 'qa.json')))['errors']
    if _bad and os.environ.get('QA_STRICT'): print('QA gate: FAILED,', len(_bad), 'errors'); sys.exit(3)   # CI: the run fails
    if os.environ['QA'] == 'only': sys.exit(0)

sc.render.engine = 'CYCLES'; sc.cycles.samples = SPP; sc.cycles.use_denoising = True
import render_cfg; render_cfg.apply(sc)
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1080, 1920, PCT
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Punchy'; sc.view_settings.exposure = -0.1
import moods; MOOD = moods.apply(sc, os.environ.get('MOOD') or (SCN or {}).get('light') or ep.get('light'), sx, sy, FZ, K,
                                    [tuple(ARM[w].matrix_world.translation)[:2] for w in CAST])
sc.frame_start, sc.frame_end = F0, F1
if os.environ.get('RANGE'): sc.frame_start, sc.frame_end = map(int, os.environ['RANGE'].split(','))
sc.render.filepath = os.path.join(OUT, 'f_'); sc.render.image_settings.file_format = 'PNG'
if os.environ.get('THUMB') == 'only':
    if THUMB is None: print('no thumb line'); sys.exit(0)
    # camera-bound timeline markers override sc.camera at render time: drop them for the cover still
    for m in list(sc.timeline_markers): sc.timeline_markers.remove(m)
    sc.render.use_motion_blur = False   # the cover is a crisp still
    sc.frame_set(THUMB['frame']); sc.camera = THUMB; sc.render.filepath = os.path.join(OUT, 'thumb.png')
    # the face must read on the cover: flying debris (flour, chips, bills) between the lens and the face is left out
    # of this one still (the episode keeps it). Face = the head box projected, padded; "between" = nearer than the face
    from bpy_extras.object_utils import world_to_camera_view as _w2c
    dg_ = bpy.context.evaluated_depsgraph_get(); _who = THUMB['who']; _arm = ARM[_who]
    _hd = head_at(_arm, THUMB['frame']); _hs = blocky.SPEC[_who]['head'] * blocky.K
    # the face core (eyes, brows, mouth): debris may frame the head, never sit on the features
    _fc = _hd + Vector((0, 0, _hs * 0.5))   # the Head bone starts at the neck: the face centre is half a head above
    _pts = [_w2c(sc, THUMB, _fc + Vector((dx, dy, dz)) * _hs * 0.5) for dx in (-1, 1) for dy in (-1, 1) for dz in (-0.9, 0.8)]
    _x0, _x1 = min(p.x for p in _pts) - 0.01, max(p.x for p in _pts) + 0.01; _y0, _y1 = min(p.y for p in _pts) - 0.01, max(p.y for p in _pts) + 0.01
    _keep = [(_x0, _x1, _y0, _y1, min(p.z for p in _pts))]
    # ... and the object in the hand (the flour sack, the phone): a held prop near the hand, visible on that frame
    _hand = _arm.matrix_world @ _arm.pose.bones['hand_r'].head
    for o in sc.objects:
        if o.type != 'MESH' or not o.get('prop') or o.get('debris') or o.hide_render or (o.parent and o.parent.type == 'MESH'): continue
        oe = o.evaluated_get(dg_); P_ = [oe.matrix_world @ Vector(c) for c in oe.bound_box]
        if ((sum(P_, Vector()) / 8) - _hand).length > 0.5: continue
        cs = [_w2c(sc, THUMB, p) for p in P_]
        _keep.append((min(c.x for c in cs), max(c.x for c in cs), min(c.y for c in cs), max(c.y for c in cs), min(c.z for c in cs)))
    _hid = 0
    for o in sc.objects:
        if not o.get('debris') or o.hide_render: continue
        oe = o.evaluated_get(dg_); cs = [_w2c(sc, THUMB, oe.matrix_world @ Vector(c)) for c in oe.bound_box]
        if any(min(c.x for c in cs) < x1 and max(c.x for c in cs) > x0 and min(c.y for c in cs) < y1 and max(c.y for c in cs) > y0 and min(c.z for c in cs) < d
               for x0, x1, y0, y1, d in _keep):
            if o.animation_data and o.animation_data.action:   # show() keys hide_render: mute it or the key wins at render
                for fc in chars.fcurves(o.animation_data.action):
                    if fc.data_path == 'hide_render': fc.mute = True
            o.hide_render = True; _hid += 1
    print('thumb: debris kept off the face', _hid)
    bpy.ops.render.render(write_still=True)
    import shutil; shutil.copy(os.path.join(OUT, 'thumb.png'), os.path.join(OUT, 'f_0001.png')); sys.exit(0)   # CI encodes f_*.png
DBGS = []
if os.environ.get('DBGCAM'):   # debug: fixed cameras "x,y,z,tx,ty,tz[,lens]" (offsets from the staging spot), ';' between several
    for k_, spec_ in enumerate(os.environ['DBGCAM'].split(';')):
        v_ = [float(x) for x in spec_.split(',')]
        cd_ = bpy.data.cameras.new(f'dbg{k_}'); cd_.lens = v_[6] if len(v_) > 6 else 18; DBG = bpy.data.objects.new(f'dbg{k_}', cd_); sc.collection.objects.link(DBG)
        DBG.location = (sx + v_[0], sy + v_[1], FZ + v_[2]); tg_ = bpy.data.objects.new(f'dbg_aim{k_}', None); sc.collection.objects.link(tg_)
        tg_.location = (sx + v_[3], sy + v_[4], FZ + v_[5]); DBG.constraints.new('TRACK_TO').target = tg_; DBGS.append(DBG)
    for m in list(sc.timeline_markers): sc.timeline_markers.remove(m)
if os.environ.get('STILL'):
    for f in map(int, os.environ['STILL'].split(',')):
        sc.frame_set(f)
        for k_, cam_ in enumerate(DBGS or [[m.camera for m in sorted(sc.timeline_markers, key=lambda m: m.frame) if m.frame <= f][-1]]):
            sc.camera = cam_; sc.render.filepath = os.path.join(OUT, f'still_{f}' + (f'_{k_}' if len(DBGS) > 1 else '') + '.png')
            bpy.ops.render.render(write_still=True)
else:
    bpy.ops.render.render(animation=True)
print('frames', F1)
