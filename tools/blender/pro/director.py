"""Beat-based scene director for v2 episodes (Passo 2). One process builds one SET SEGMENT of an episode
(a run of story frames on one set), validates it (qa_validator) and renders it.

    EP=P001 SEG=0 LANG=pt OUT=/tmp/x MODE=playblast python3 director.py          # build + QA + render the segment
    ... QA=only                                                                 # build + QA, no render
    ... STILL=120,300                                                           # build + QA + single frames
    ... SEGS=1                                                                  # print the segment table and exit

Organic animation rules implemented here (see docs/biblia_producao.md):
  * every character sits under <who>_Root (an Empty): all (x, y) travel and turns are keys on the Root, BEZIER with
    AUTO_CLAMPED handles (cuts / teleports are CONSTANT keys, never LINEAR);
  * body animation is NLA only: base idle (HOLD), talk, locomotion (stride matched), act layers (blend in 6 frames),
    and an additive (COMBINE) flail layer for carried characters;
  * [IMP]: squash & stretch on the rig's Z (0.92 anticipation -> 1.08 impact -> 1.0 in 4 frames), camera shake spike,
    face changes 3 frames before the body; hit-stops are frame holds in the edit (playblast.py);
  * props: Child Of per holder with keyed influence (0 <-> 1) and a visual-transform key at every release;
    destruction = mesh swap on the exact impact frame (intact hidden + scale 0, pieces + matte-sphere dust on);
  * carried characters: Child Of on their pelvis (Hips) to the carrier's bone, flail layer + bob on the carrier's steps.
"""
import json, math, os, random, sys, zlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector, Matrix, Euler
import beatline, blocky, chars, acting, faces, sets, lipsync, locomotion, props, props_v2, poses_v2, extras, camrig, mixamo

EP = os.environ.get('EP', 'P001'); LANG = os.environ.get('LANG_EP', os.environ.get('LANGV', 'pt'))
SEG = int(os.environ.get('SEG', '0')); OUT = os.environ.get('OUT', '/tmp/director'); MODE = os.environ.get('MODE', 'playblast')
os.makedirs(OUT, exist_ok=True)
FPS = 24
ep = beatline.load(EP, LANG)
BEATS = ep['beats']
LOG = []
import qa_validator
qa_validator.run_static(ep, os.path.join(OUT, 'qa_log.txt'), abort=os.environ.get('QA') != 'warn')


def log(*a):
    s = ' '.join(str(x) for x in a); LOG.append(s); print(s)


# ------------------------------------------------------------------ segments (set runs)
def runs():
    out = []
    for b in BEATS:
        for k, (st, ref) in enumerate(b.get('sets') or [[b['set'], 'B']]):
            f = beatline.resolve_in(b, ref)
            if out and out[-1][0] == st: continue
            if out: out[-1][2] = f
            out.append([st, f, None])
    out[-1][2] = ep['frames'] + 1
    return out


SEGS = runs()
if os.environ.get('SEGS'):
    for i, (s, a, b) in enumerate(SEGS): print(i, s, a, b, f'{(b - a) / FPS:.1f}s')
    sys.exit(0)
SET, FA, FB = SEGS[SEG]          # story frames [FA, FB)
log(f'== {EP} segment {SEG}: set={SET} frames {FA}-{FB - 1}')


def set_at(f):
    cur = SEGS[0][0]
    for s, a, b in SEGS:
        if a <= f < b: return s
    return cur


def R(b, ref): return beatline.resolve_in(b, ref)


def in_seg(f): return FA <= f < FB


def beat_of(f):
    for b in BEATS:
        if b['start'] <= f < b['end']: return b
    return BEATS[-1]


# ------------------------------------------------------------------ the set
for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
sc = bpy.context.scene; sc.render.fps = FPS
SPOTS = getattr(sets, SET.split(':')[0])()
MARKS = dict(SPOTS); MARKS.update(ep.get('marks', {}).get(SET.split(':')[0], {}))
BOUNDS = SPOTS.get('bounds')
for hs in ep.get('hide_set', {}).get(SET.split(':')[0], []):   # set dressing that the episode replaces with its own prop
    c_ = Vector((hs['near'][0], hs['near'][1], 0)); kill = []
    for o in list(bpy.data.objects):
        if o.name.startswith(hs['prefix']) and o.parent is None and (Vector((o.location.x, o.location.y, 0)) - c_).length < hs.get('r', 0.5):
            kill += [o] + list(o.children_recursive)
    for o in kill: bpy.data.objects.remove(o, do_unlink=True)
    log(f'hide_set {hs["prefix"]} near {hs["near"]}: {len(kill)} objects')
SET_OBJS = {o.name for o in bpy.data.objects}


def P(v, f=None):
    """Point: [x, y(, z)], 'mark', 'mark+dx,dy', or a character name (its Root position at frame f)."""
    if isinstance(v, (list, tuple)): return Vector((v[0], v[1], v[2] if len(v) > 2 else 0.0))
    off = Vector()
    if '+' in v:
        v, o = v.split('+', 1); xy = [float(x) for x in o.split(',')]; off = Vector((xy[0], xy[1], xy[2] if len(xy) > 2 else 0))
    if v in MARKS: m = MARKS[v]; return Vector((m[0], m[1], m[2] if len(m) > 2 else 0.0)) + off
    if v in ROOT: return pos_at(v, f) + off
    raise KeyError(f'unknown mark / subject {v!r} on set {SET}')


# ------------------------------------------------------------------ cast
CAST = set()
for b in BEATS:
    for e in b.get('cast', []) + b.get('moves', []) + b.get('acts', []) + b.get('carry', []):
        CAST.add(e['who'])
        if e.get('by'): CAST.add(e['by'])
    for ln in b['lines']: CAST.add(ln['who'])
clips = chars.load_clips()
ARM, ROOT = {}, {}


def present(who):
    """Characters placed in this segment (cast entries in this set) or speaking in it."""
    for b in BEATS:
        for e in b.get('cast', []):
            if e['who'] == who and set_at(R(b, e.get('t', 'B'))) == SET and b['end'] > FA and R(b, e.get('t', 'B')) < FB: return True
    return False


for who in sorted(CAST):
    if not present(who): continue
    with mixamo.workshop(): arm = blocky.build(who) if who in ('bix', 'brutus') else extras.build(who, ep['extras'][who])
    root = bpy.data.objects.new(f'{who}_Root', None); sc.collection.objects.link(root); root.empty_display_size = 0.4
    arm.parent = root; arm.location = (0, 0, 0); root.rotation_mode = 'XYZ'
    ARM[who] = arm; ROOT[who] = root
log('cast:', ', '.join(sorted(ARM)))

# python-side root tracks: who -> [(frame, Vector pos, yaw, cut)]
TR = {w: [] for w in ARM}
AWAY = Vector((0, 0, -60))


def yaw_to(d): return math.atan2(d.x, -d.y)


CUR = [0]   # index of the beat being planned: a cut placement drops keys that earlier beats left after it


def key_root(who, f, pos, yaw=None, cut=False):
    if yaw is None: yaw = yaw_at(who, f)
    if cut:
        late = [k for k in TR[who] if k[0] >= f and k[4] < CUR[0]]
        if late and not late[0][3] and any(k[0] < f - 1 for k in TR[who]):   # still walking when the cut lands: freeze-frame the path there, not at the last key
            TR[who].append((int(f) - 1, pos_at(who, f - 1), yaw_at(who, f - 1), False, CUR[0]))
        TR[who][:] = [k for k in TR[who] if not (k[0] >= f and k[4] < CUR[0])]
    TR[who].append((int(f), Vector(pos), yaw, cut, CUR[0])); TR[who].sort(key=lambda k: k[0])


def _interp(who, f, i):
    ks = TR[who]
    if not ks: return AWAY.copy() if i == 0 else 0.0
    prev = [k for k in ks if k[0] <= f]; nxt = [k for k in ks if k[0] > f]
    if not prev: return (AWAY.copy() if i == 0 else 0.0)
    a = prev[-1]
    if not nxt or nxt[0][3]: return a[1].copy() if i == 0 else a[2]
    b = nxt[0]; t = (f - a[0]) / max(1, b[0] - a[0]); t = t * t * (3 - 2 * t)
    return a[1].lerp(b[1], t) if i == 0 else a[2] + (b[2] - a[2]) * t


def pos_at(who, f): return _interp(who, f, 0)
def yaw_at(who, f): return _interp(who, f, 1)


def face_yaw(who, spec, f, pos=None):
    pos = pos if pos is not None else pos_at(who, f)
    if spec is None: return yaw_at(who, f)
    if isinstance(spec, (int, float)): return math.radians(spec)
    d = P(spec, f) - pos; d.z = 0
    return yaw_to(d) if d.length > 1e-3 else yaw_at(who, f)


# ------------------------------------------------------------------ strips (NLA plan)
STR = {w: [] for w in ARM}     # dict(layer, f0, f1, act, blend_in, blend_out, extrap, mode, scale)
LAYERS = ['base', 'talk', 'loco', 'act', 'act2', 'idlevar', 'flail']
_cache = {}


def strip(who, layer, f0, f1, act, blend_in=6, blend_out=6, extrap='NOTHING', mode='REPLACE', scale=1.0):
    STR[who].append(dict(layer=layer, f0=int(f0), f1=int(f1), act=act, bi=blend_in, bo=blend_out, ex=extrap, mode=mode, scale=scale))


def clip_act(who, name, loop=True):
    k = (who, 'q', name, loop)
    if k not in _cache:
        with mixamo.solo(ARM[who]): _cache[k] = blocky.prep(ARM[who], clips[name], loop=loop)
    return _cache[k]


POSE_SRC = dict(acting.POSES); POSE_SRC.update(poses_v2.P)


def act_action(who, name):
    if (who, name) in _cache: return _cache[(who, name)]
    with mixamo.solo(ARM[who]): return _act_action(who, name)


def _act_action(who, name):
    """'mx:<key>' Mixamo, 'q:<clip>' Quaternius, 'squat', or a pose name (poses_v2 / acting)."""
    k = (who, name)
    if k in _cache: return _cache[k]
    arm = ARM[who]
    if name.startswith('mx:'):
        if not mixamo.available(name[3:]): raise FileNotFoundError(f'Mixamo clip for {name} (run mixamo_bundle.py unpack)')
        a = mixamo.action(arm, name[3:])
    elif name.startswith('q:'):
        a = blocky.prep(arm, clips[name[2:]], loop=False)
    elif name == 'squat':
        a = acting.squat_action(arm, f'{who}_squat')
    else:
        if name not in POSE_SRC: raise KeyError(f'unknown act {name!r}')
        per = poses_v2.CYCLES.get(name)
        a = acting.pose_action(arm, f'{who}_{name}', POSE_SRC[name], frames=per * 2 if per else 1, period=per or 24)
    _cache[k] = a
    return a


# ------------------------------------------------------------------ face plan
FACE = {w: {} for w in ARM}     # frame -> dict overrides (emo, vis, pupil)
SPEAK = {w: [] for w in ARM}    # (f0, f1)


def emo(who, f, e):
    if who in FACE: FACE[who].setdefault(int(f), {})['emo'] = e


# ------------------------------------------------------------------ build the plan beat by beat
SQ = {w: [] for w in ARM}       # squash keys (frame, z)
IMPSQ = {}
SFX, CARDS, SILENCE, TEMPS, IMPACTS = [], [], [], [], []
WALKS = []                      # (who, start, arrival, path length): QA_05 checks that every walk really travels
PROPS = {}                      # id -> dict(root, pieces, spec, beat)
CARRY = []
SHOTS = []
EXTRA_IDLE = []
ANTIC = []
rnd = random.Random(zlib.crc32(EP.encode()) % 1000)

for b in BEATS:   # props of every beat: a prop spawned in an earlier segment of the same set lives on here
    for e in b.get('props', []): PROPS[e['id']] = dict(spec=e, beat=b)
for b in BEATS:
    CUR[0] = b['index']; t_b = b['start']
    if b['end'] <= FA or b['start'] >= FB: continue   # beats of other segments (even on the same set) are not staged here
    if set_at(t_b) != SET and set_at(b['end'] - 1) != SET and not any(set_at(R(b, r)) == SET for _, r in (b.get('sets') or [])):
        continue
    # placements (teleports are cuts)
    for e in b.get('cast', []):
        f = R(b, e.get('t', 'B'))
        if set_at(f) != SET or e['who'] not in ARM: continue
        p = P(e['at'], f); key_root(e['who'], f, p, face_yaw(e['who'], e.get('face'), f, p), cut=True)
        if e.get('until'): key_root(e['who'], R(b, e['until']), AWAY, 0.0, cut=True)
    # faces from the beat
    for e in b.get('face', []):
        if e['who'] in ARM: emo(e['who'], R(b, e.get('t', 'B')) - 3, e['emo'])
    # lines: talk strips, lip sync, speaker emotion (3 frames early)
    for ln in b['lines']:
        who = ln['who']
        if who not in ARM or not in_seg(ln['start']): continue
        SPEAK[who].append((ln['start'], ln['end'], ln))
        emo(who, ln['start'] - 3, ln.get('emo', 'neutral'))
        if ln.get('talk', True): strip(who, 'talk', ln['start'] - 2, ln['end'] + 4, clip_act(who, 'Idle_Talking_Loop'))
    for e in b.get('cards', []): CARDS.append(dict(text=e['text'], f=R(b, e['t']), dur=e.get('dur', 30)))
    for e in b.get('sfx', []): SFX.append(dict(name=e['name'], f=R(b, e['t']), gain=e.get('gain', 0)))
    if b.get('silence'): SILENCE.append([R(b, b['silence'][0]), R(b, b['silence'][1])])
    if b.get('temp'): TEMPS.append((b['start'], b['temp']))
    for e in b.get('shots', []): SHOTS.append((b, e))
    for e in b.get('carry', []): CARRY.append((b, e))
    for e in b.get('idle', []): EXTRA_IDLE.append((b, e))
    # moves (after the placements of this beat)
    for e in sorted(b.get('moves', []), key=lambda q: R(b, q['t'])):
        who = e['who']; f0 = R(b, e['t'])
        if who not in ARM or set_at(f0) != SET: continue
        style = e.get('style', 'walk')   # 'none': root travel only (stumble / slide / dragged), the body comes from an act
        clip, play, lean, scan, sqs = locomotion.STYLE['walk' if style == 'none' else style]
        if style in locomotion.PER.get(who.split('.')[0], {}): play, lean, sqs = locomotion.PER[who][style]
        if style == 'none': sqs = 0
        act = clip_act(who, clip)
        spd, n = locomotion.stride_speed(ARM[who], act); spd /= play
        spd *= e.get('speed', 1.0)
        if e.get('from') is not None:   # ellipsis on a cut: whatever was still walking stops there, the body restarts from a new mark
            p_, y_ = pos_at(who, f0 - 1), yaw_at(who, f0 - 1); nc = min([k[0] for k in TR[who] if k[3] and k[0] > f0], default=10 ** 9)
            TR[who][:] = [k for k in TR[who] if k[0] < f0 - 1 or k[0] >= nc]
            key_root(who, f0 - 1, p_, y_); q_ = P(e['from'], f0); n_ = P(e['to'][0], f0) - q_
            key_root(who, f0, q_, yaw_to(n_) if n_.to_2d().length > 0.05 else y_, cut=True)
        p = pos0 = pos_at(who, f0); yaw = yaw_at(who, f0); f = float(f0)
        if isinstance(e.get('frames'), str): e['frames'] = max(1, R(b, e['frames']) - f0)
        if e.get('frames'):   # fixed duration over the whole path
            pts_ = [p] + [P(q, f0) for q in e['to']]
            spd = max(1e-4, sum((pts_[i + 1] - pts_[i]).to_2d().length for i in range(len(pts_) - 1)) / e['frames'])
        nc = min([k[0] for k in TR[who] if k[3] and k[0] > f0], default=10 ** 9)
        TR[who][:] = [k for k in TR[who] if not (f0 <= k[0] < nc and not (k[3] and k[0] == f0))]   # a new move cancels what was left of the one before
        later = [k for k in TR[who] if k[0] >= nc]; TR[who][:] = [k for k in TR[who] if k[0] < nc]   # placements after the next cut are not this move's to change
        key_root(who, f0, p, yaw)
        for q in e['to']:
            p1 = P(q, int(f)); d = p1 - p; d.z = 0; L = d.length
            if L < 1e-3: continue
            ny = yaw if e.get('keep_yaw') else yaw_to(-d if e.get('back') else d); ny = yaw + ((ny - yaw + math.pi) % math.tau - math.pi)
            key_root(who, f + min(5, L / spd * 0.3), p + d * min(0.25, 5 * spd / L), ny)
            f += L / spd; p = p1; yaw = ny; key_root(who, f, p, yaw)
        f1 = int(round(f))
        if e.get('face') is not None:
            ey = face_yaw(who, e['face'], f1, p); ey = yaw + ((ey - yaw + math.pi) % math.tau - math.pi); key_root(who, f1 + 8, p, ey)
        if any(k[0] >= nc for k in TR[who]):   # still moving when the cut lands: the path ends there
            p_, y_ = pos_at(who, nc - 1), yaw_at(who, nc - 1); TR[who][:] = [k for k in TR[who] if k[0] < nc - 1]; key_root(who, nc - 1, p_, y_)
        TR[who] += later; TR[who].sort(key=lambda k: k[0])
        if e.get('at_least') and f1 > R(b, e['at_least']): log(f'WARN move {who} arrives {f1} after {e["at_least"]}')
        if style != 'none': strip(who, 'loco', f0 - 3, f1 + 3, act, 4, 4, scale=play)
        e['_arrive'] = f1; WALKS.append((who, f0, f1, sum((P(b_, f0) - a_).to_2d().length for a_, b_ in zip([pos0] + [P(q, f0) for q in e['to'][:-1]], e['to']))))
        if sqs:
            t = f0 + n * play / 4
            while t < f1: SQ[who] += [(int(t), 1.0), (int(t + 2), 1 - sqs), (int(t + 5), 1.0)]; t += n * play / 2
    # turns in place
    for e in sorted(b.get('turns', []), key=lambda q: R(b, q['t'])):
        who = e['who']; f0 = R(b, e['t'])
        if who not in ARM or set_at(f0) != SET: continue
        y0 = yaw_at(who, f0); y1 = face_yaw(who, e['face'], f0); y1 = y0 + ((y1 - y0 + math.pi) % math.tau - math.pi)
        p0 = pos_at(who, f0); nc = min([k[0] for k in TR[who] if k[3] and k[0] > f0], default=10 ** 9)
        if all((k[1] - p0).length < 0.02 for k in TR[who] if f0 < k[0] < nc):   # standing: the turn replaces any older turn still pending
            TR[who][:] = [k for k in TR[who] if not f0 < k[0] < nc]
        key_root(who, f0, p0, y0); key_root(who, f0 + e.get('dur', 8), p0, y1)
    # acts
    for e in b.get('acts', []):
        who = e['who']; f0 = R(b, e['t'])
        if who not in ARM or set_at(f0) != SET: continue
        a = act_action(who, e['act'])
        f1 = R(b, e['end']) if e.get('end') else f0 + e.get('dur', 30)
        hold = e.get('hold', False)
        strip(who, e.get('layer', 'act'), f0, f1, a, e.get('blend', 6), 0 if hold else 6, 'HOLD_FORWARD' if hold else 'NOTHING')
        fa = R(b, e['antic']) if e.get('antic') else None
        fi = R(b, e['impact']) if e.get('impact') else None
        if e.get('emo'): emo(who, (fa or f0) - 3, e['emo'])          # the face leads the body by 3 frames
        if e.get('emo_after') and fi: emo(who, fi + 6, e['emo_after'])
        if fi is not None:
            IMPSQ.setdefault(who, []).extend(([(fa - 3, 1.0), (fa, 0.92)] if fa is not None else []) + [(fi, 1.08), (fi + 4, 1.0)])
            IMPACTS.append(dict(who=who, act=e['act'], antic=fa, impact=fi, hitstop=e.get('hitstop', 0), beat=b['id'], line=e.get('line'), shake=e.get('shake', 1.4)))
        if e.get('sfx'): SFX.append(dict(name=e['sfx'], f=fi or f0, gain=e.get('sfx_gain', 0)))
        ANTIC.append((who, e['act'], b['id']))

# a walk ended by a cut (or by the next move) stops its leg cycle there too: no walking on the spot after it
for who_, f0_, f1_, L_ in WALKS:
    stop = min([k[0] for k in TR[who_] if k[3] and k[0] > f0_] + [w[1] for w in WALKS if w[0] == who_ and w[1] > f0_], default=10 ** 9)
    if stop < f1_:
        for st in STR[who_]:
            if st['layer'] == 'loco' and st['f0'] == f0_ - 3: st['f1'] = min(st['f1'], int(stop)); st['bo'] = min(st['bo'], 1)
WALKS = [(w, a, min([b] + [k[0] - 1 for k in TR[w] if k[3] and k[0] > a] + [q[1] for q in WALKS if q[0] == w and q[1] > a]), L, b) for w, a, b, L in WALKS]

# ------------------------------------------------------------------ write root keys
for who, root in ROOT.items():
    ks = TR[who]
    if not ks or ks[0][0] > FA: ks.insert(0, (FA - 1, AWAY.copy(), 0.0, True, -1))
    dd = {}
    for k in ks:   # one key per frame (the later plan wins; a cut stays a cut)
        if k[0] in dd: k = (k[0], k[1], k[2], k[3] or dd[k[0]][3], k[4])
        dd[k[0]] = k
    ks = [dd[f] for f in sorted(dd)]
    prev_yaw = None
    for i, (f, p, yaw, cut, _) in enumerate(ks):
        if prev_yaw is not None: yaw = prev_yaw + ((yaw - prev_yaw + math.pi) % math.tau - math.pi)
        prev_yaw = yaw
        root.location = p; root.rotation_euler = (0, 0, yaw)
        root.keyframe_insert('location', frame=f); root.keyframe_insert('rotation_euler', index=2, frame=f)
    for fc in chars.fcurves(root.animation_data.action):
        kp = fc.keyframe_points
        for i, k in enumerate(kp):
            k.interpolation = 'BEZIER'; k.handle_left_type = k.handle_right_type = 'AUTO_CLAMPED'
            if i + 1 < len(ks) and ks[i + 1][3]: k.interpolation = 'CONSTANT'   # the next key is a cut
        fc.update()

# squash & stretch keys on the rig (pivot at the soles); impact keys win over footstep keys on the same frame
for who, keys in IMPSQ.items(): SQ[who] += keys
for who, keys in SQ.items():
    arm = ARM[who]
    for f, z in sorted(dict(keys).items()):
        xy = z ** -0.35; arm.scale = (xy, xy, z); arm.keyframe_insert('scale', frame=f)
    arm.scale = (1, 1, 1)

# ------------------------------------------------------------------ NLA
for who, arm in ARM.items():
    ad = arm.animation_data_create()   # the active action keeps only the squash & stretch scale keys
    base = clip_act(who, ep.get('idle', {}).get(who, 'Idle_Loop'))
    phase = rnd.randint(0, 40)
    strip(who, 'base', FA - 60 - phase, FB + 60, base, 0, 0, 'HOLD')
    if arm.get('extra'):   # crowd variety: speed +-12 %
        STR[who][-1]['scale'] = rnd.uniform(0.88, 1.12)
    tracks = {}; last = {}
    for s in sorted(STR[who], key=lambda s: (LAYERS.index(s['layer'].rstrip('0123456789')) if s['layer'].rstrip('0123456789') in LAYERS else 9, s['f0'])):
        lay = s['layer']; k = 0
        while True:
            key = (lay, k); tr = tracks.get(key)
            if tr is None:
                tr = ad.nla_tracks.new(); tr.name = f'{lay}{k}'; tracks[key] = tr; last[key] = -1e9
            if s['f0'] > last[key]: break
            k += 1
        st = tr.strips.new(f"{lay}_{s['f0']}", s['f0'], s['act'])
        if st.action_frame_end - st.action_frame_start < 1: st.action_frame_end = st.action_frame_start + 1
        st.scale = s['scale']
        n = (st.action_frame_end - st.action_frame_start) * st.scale
        st.repeat = max(0.05, (s['f1'] - s['f0']) / n)
        st.blend_in = min(s['bi'], (st.frame_end - st.frame_start) / 2 - 0.01); st.blend_out = min(s['bo'], (st.frame_end - st.frame_start) / 2 - 0.01)
        st.extrapolation = s['ex'] if (s['ex'] != 'HOLD' or len(tr.strips) == 1) else 'HOLD_FORWARD'
        st.blend_type = s['mode']
        last[key] = st.frame_end + 1

# ------------------------------------------------------------------ evaluation helpers
def bone_world(who, bone, f, tail=0.0):
    sc.frame_set(int(f)); arm = ARM[who]; pb = arm.pose.bones[bone]
    return arm.matrix_world @ (pb.head.lerp(pb.tail, tail)), arm.matrix_world @ pb.matrix


def head_pos(who, f): return bone_world(who, 'Head', f, 1.0)[0]


# ------------------------------------------------------------------ props
KIT = os.path.join(OUT, 'kit'); os.makedirs(KIT, exist_ok=True)


def build_prop(pid, spec, f_sp):
    k = spec['kind']; a = spec.get('args', {}); pieces = []
    if k == 'ribbon': root = props_v2.ribbon(pid, [Vector(p) for p in a['pts']], f_sp, f_sp + a.get('frames', 60))
    elif k == 'flour_sack': root, pieces = props_v2.flour_sack(pid, KIT)
    elif k == 'apron': root, pieces = props_v2.apron(pid)
    elif k == 'apron_halves':   # the two torn halves as one held prop (P001 beat 11): parented to an empty root
        apr, pieces = props_v2.apron(pid + '_src'); root = bpy.data.objects.new(pid, None); sc.collection.objects.link(root)
        for o in [apr] + list(apr.children_recursive): o.hide_render = o.hide_viewport = True; o.location.z -= 50
        for i, h in enumerate(pieces):
            h.hide_render = h.hide_viewport = False; h.parent = root; h.location = ((-1) ** (i + 1) * 0.14, 0, 0); h['prop'] = pid
        root['prop'] = pid; pieces = []
    elif k == 'ticket': root = props_v2.ticket(pid, props_v2.ticket_png(os.path.join(KIT, f'{pid}.png'), a.get('number', '#900'), LANG))
    elif k == 'receipt': root = props_v2.receipt(pid, props_v2.receipt_png(os.path.join(KIT, f'{pid}.png'), a['lines'][LANG]))
    elif k == 'chair_stack': root = props_v2.chair_stack(pid, a.get('n', 5), props_v2.sign_png(os.path.join(KIT, f'{pid}.png'), a['text'][LANG], a.get('sub', {}).get(LANG, '')))
    elif k == 'crt': root = props_v2.crt(pid, os.path.join(beatline.ROOT, a['clip']))
    elif k == 'cash': root = props.cash(pid, KIT)
    elif k == 'wallet': root = props.wallet(pid)
    elif k == 'card': root = props.card(pid, props.card_png(os.path.join(KIT, f'{pid}.png'), 'approved', LANG))
    elif k in props_v2.BUILDERS: root = props_v2.BUILDERS[k](pid, **a)
    else: raise KeyError(f'unknown prop kind {k!r}')
    return root, pieces


def key_vis(ob, f, on):
    for o in [ob] + list(ob.children_recursive):
        o.hide_render = o.hide_viewport = not on
        o.keyframe_insert('hide_render', frame=f); o.keyframe_insert('hide_viewport', frame=f)


def holder_matrix(who, bone, f, rel, rot):
    """World matrix for a prop held by `who` at `bone`: offset `rel` in the character's frame (x left, -y front)."""
    pos, Mb = bone_world(who, bone, f)
    A = ARM[who].matrix_world.to_3x3()
    R3 = (A @ Euler([math.radians(v) for v in rot]).to_matrix())
    M = R3.to_4x4(); M.translation = pos + A @ Vector(rel)
    return M, Mb


def release(ob, O, f_off):
    """End of a hold. The prop's own channels stay frozen at O (their value when the hold began) until the last held
    frame: without that key they interpolate toward the release point during the hold and the prop drifts off the hand.
    From f_off on the prop stays where the hand left it (Visual LocRotScale)."""
    sc.frame_set(f_off - 1); bpy.context.view_layer.update(); vis = ob.matrix_world.copy()
    ob.matrix_basis = O; ob.keyframe_insert('location', frame=f_off - 1); ob.keyframe_insert('rotation_euler', frame=f_off - 1)
    ob.matrix_basis = vis; ob.keyframe_insert('location', frame=f_off); ob.keyframe_insert('rotation_euler', frame=f_off)
    for fc in chars.fcurves(ob.animation_data.action):
        if fc.data_path in ('location', 'rotation_euler'):
            for k in fc.keyframe_points:
                if k.co.x == f_off - 1: k.interpolation = 'CONSTANT'


def child_of(ob, who, bone, f_on, f_off, rel, rot):
    """Child Of with keyed influence 0 -> 1 at f_on, 1 -> 0 at f_off (visual transform keyed on release)."""
    D, Mb = holder_matrix(who, bone, f_on, rel, rot)
    c = ob.constraints.new('CHILD_OF'); c.name = f'hold_{who}_{bone}_{f_on}'; c.target = ARM[who]; c.subtarget = bone
    sc.frame_set(f_on); O = ob.matrix_basis.copy()
    c.inverse_matrix = Mb.inverted() @ D @ O.inverted()
    c.influence = 0.0; c.keyframe_insert('influence', frame=f_on - 1)
    c.influence = 1.0; c.keyframe_insert('influence', frame=f_on)
    if f_off is not None:
        ob.keyframe_insert('location', frame=f_on); ob.keyframe_insert('rotation_euler', frame=f_on); release(ob, O, f_off)
        c.influence = 1.0; c.keyframe_insert('influence', frame=f_off - 1)
        c.influence = 0.0; c.keyframe_insert('influence', frame=f_off)
    for fc in chars.fcurves(ob.animation_data.action):
        if 'influence' in fc.data_path:
            for k in fc.keyframe_points: k.interpolation = 'CONSTANT'
    return c


def child_of_upright(ob, who, bone, f_on, f_off, rel, at_hand=None):
    """Big props never inherit the hand's rotation. bone 'body': rides the character's root on the floor and turns with it
    (cart, trolley); a hand bone: centred on the body at the hand's height + rel z, follows the hand's position only."""
    if at_hand is not None:   # paper held up: stands at the hand with its text at a fixed euler (degrees), whatever it did before
        ob.rotation_mode = 'XYZ'; ob.keyframe_insert('rotation_euler', frame=f_on - 1); ob.rotation_euler = [math.radians(a) for a in at_hand]; ob.keyframe_insert('rotation_euler', frame=f_on)
        for fc in chars.fcurves(ob.animation_data.action):
            if fc.data_path == 'rotation_euler':
                for k in fc.keyframe_points:
                    if k.co.x == f_on - 1: k.interpolation = 'CONSTANT'
    pos, _ = bone_world(who, 'hand_r' if bone == 'body' else bone, f_on)
    Ma = ARM[who].matrix_world.copy(); A = Ma.to_quaternion().to_matrix(); O = ob.matrix_basis.copy()
    c = ob.constraints.new('CHILD_OF'); c.name = f'hold_{who}_{bone}_{f_on}'; c.target = ARM[who]; c.owner_space = c.target_space = 'WORLD'
    if bone == 'body':
        D = A.to_4x4(); D.translation = Vector((Ma.translation.x, Ma.translation.y, 0)) + A @ Vector(rel)
        c.inverse_matrix = Ma.inverted() @ D @ O.inverted()
    else:
        c.subtarget = bone; c.use_rotation_x = c.use_rotation_y = c.use_rotation_z = False; c.use_scale_x = c.use_scale_y = c.use_scale_z = False
        off = A @ Vector(rel); want = pos + off if at_hand is not None else Vector((Ma.translation.x + off.x, Ma.translation.y + off.y, pos.z + rel[2]))
        c.inverse_matrix = Matrix.Translation(want - pos - O.translation)
    for v, f in ((0.0, f_on - 1), (1.0, f_on)) + (((1.0, f_off - 1), (0.0, f_off)) if f_off is not None else ()):
        c.influence = v; c.keyframe_insert('influence', frame=f)
    for fc in chars.fcurves(ob.animation_data.action):
        if 'influence' in fc.data_path:
            for k in fc.keyframe_points: k.interpolation = 'CONSTANT'
    sc.frame_set(f_on); bpy.context.view_layer.update(); z = ob.matrix_world.to_3x3() @ Vector((0, 0, 1))
    if at_hand is None and z.normalized().z < 0.99: raise RuntimeError(f'{ob.name}: upright hold is tilted ({z.normalized().z:.2f})')
    log(f'upright hold {ob.name} by {who}/{bone} at {tuple(round(x, 2) for x in ob.matrix_world.translation)}')


def throw(ob, f, vel, frames=24, floor=0.0, land=None):
    p = ob.matrix_world.translation.copy(); v = Vector(vel); g = 9.8 / FPS / FPS
    while frames < 96 and p.z + v.z / FPS * frames - 0.3 * g * frames * frames > floor + 0.02: frames += 3   # it flies until it lands, never stops in mid-air
    for i in range(0, frames + 1, 3):
        q = p + v / FPS * i; q.z = max(floor + 0.02, p.z + v.z / FPS * i - 0.5 * g * i * i * 0.6)
        ob.location = q; ob.keyframe_insert('location', frame=f + i)
        ob.rotation_euler.x += 0.5; ob.rotation_euler.y += 0.3; ob.keyframe_insert('rotation_euler', frame=f + i)
    if land is not None:   # comes to rest lying readable: euler in degrees
        ob.rotation_euler = [r_ + ((math.radians(a) - r_ + math.pi) % math.tau - math.pi) for a, r_ in zip(land, ob.rotation_euler)]; ob.keyframe_insert('rotation_euler', frame=f + i)


PROP_OBJ = {}
for pid, pd in PROPS.items():
    s = pd['spec']; b = pd['beat']
    f_sp = R(b, s.get('spawn', 'B')); f_de = R(b, s['despawn']) if s.get('despawn') else FB + 100
    if f_de <= FA or f_sp >= FB or SET not in (s.get('sets') or [set_at(f_sp)]): continue
    root, pieces = build_prop(pid, s, f_sp)
    at = P(s['at'], f_sp) if s.get('at') else (Vector() if s['kind'] == 'ribbon' else Vector((0, 0, -40)))
    root.location = at; root.rotation_euler = (0, 0, math.radians(s.get('rz', 0)))
    root.keyframe_insert('location', frame=FA - 1); root.keyframe_insert('rotation_euler', frame=FA - 1)
    key_vis(root, FA - 1, f_sp < FA)            # spawned in an earlier segment: already there when this one starts
    if f_sp >= FA: key_vis(root, f_sp, True)
    if f_de < FB:
        key_vis(root, f_de, False); root.scale = (1, 1, 1); root.keyframe_insert('scale', frame=f_de - 1)
        root.scale = (0, 0, 0); root.keyframe_insert('scale', frame=f_de); root.scale = (1, 1, 1)
    for h in s.get('hold', []) + ([s['worn']] if s.get('worn') else []):
        if h['who'] not in ARM: continue
        if h.get('upright'): child_of_upright(root, h['who'], h.get('bone', 'body'), R(b, h['t']), R(b, h['off']) if h.get('off') else None, h.get('rel', (0, 0, 0)), h.get('euler')); continue
        child_of(root, h['who'], h.get('bone', 'hand_r'), R(b, h['t']), R(b, h['off']) if h.get('off') else None, h.get('rel', (0, 0, 0)), h.get('rot', (0, 0, 0)))
    if s.get('throw'):
        th = s['throw']; throw(root, R(b, th['t']), th['vel'], th.get('frames', 24), land=th.get('land'))
    if s.get('swap'):
        sw = s['swap']; f = R(b, sw['t'])
        sc.frame_set(f); M0 = root.matrix_world.copy(); c = M0.translation.copy()
        root.scale = (1, 1, 1); root.keyframe_insert('scale', frame=f - 1); root.scale = (0, 0, 0); root.keyframe_insert('scale', frame=f); root.scale = (1, 1, 1)
        key_vis(root, f, False)
        for i, pc in enumerate(pieces):
            pc.matrix_world = M0 @ pc.matrix_basis
            key_vis(pc, FA - 1, False); key_vis(pc, f, True)
            hold = sw.get('pieces_hold', [None, None])[i] if sw.get('pieces_hold') else None
            if hold and hold['who'] in ARM:
                child_of(pc, hold['who'], hold['bone'], f, R(b, hold['off']) if hold.get('off') else None, hold.get('rel', (0, 0, 0)), hold.get('rot', (0, 0, 0)))
            else:
                sg = -1 if i == 0 else 1
                throw(pc, f, (sg * 1.2, -0.4, 2.0), 30)
            if sw.get('pieces_until'): key_vis(pc, R(b, sw['pieces_until']), False)
        if sw.get('dust'):
            d = sw['dust']; props_v2.dust(f'{pid}_dust', c, f, n=d.get('n', 40), radius=d.get('radius', 1.4), up=d.get('up', 1.6),
                                          life=d.get('life', 60), size=tuple(d.get('size', (0.08, 0.22))))
    for kk in s.get('keys', []):   # keyed parts: {"t": ref, "part": "lid", "rx": deg, "ry":, "rz":, "loc": [..]}
        ob = bpy.data.objects[f'{pid}_{kk["part"]}'] if kk.get('part') else root; f = R(b, kk['t'])
        for ax, i_ in (('rx', 0), ('ry', 1), ('rz', 2)):
            if ax in kk: ob.rotation_euler[i_] = math.radians(kk[ax]); ob.keyframe_insert('rotation_euler', index=i_, frame=f)
        if 'loc' in kk: ob.location = kk['loc']; ob.keyframe_insert('location', frame=f)
    PROP_OBJ[pid] = (root, pieces, f_sp, f_de)
log('props:', ', '.join(PROP_OBJ) or '-')

for b in BEATS:
    for i, e in enumerate(b.get('dust', [])):
        f = R(b, e['t'])
        if not in_seg(f): continue
        if e.get('who'):
            if e['who'] not in ARM: continue
            c = head_pos(e['who'], f) + Vector(e.get('off', (0, 0, 0)))
        else: c = P(e['at'], f)
        props_v2.dust(f'dust_{b["id"]}_{i}', c, f, n=e.get('n', 12), radius=e.get('radius', 0.35), up=e.get('up', 0.4),
                      life=e.get('life', 30), size=tuple(e.get('size', (0.03, 0.08))), color=tuple(e.get('color', (0.97, 0.96, 0.93))))

# set dressing that the story moves (a couch lifted one-handed): keys on the set object found by name prefix
for b in BEATS:
    for e in b.get('set_keys', []):
        f = R(b, e['t'])
        if set_at(f) != SET: continue
        obs = [o for o in bpy.data.objects if o.name.startswith(e['obj']) and o.parent is None]
        if not obs: raise KeyError(f'set_keys: no set object {e["obj"]!r} on {SET}')
        ob = obs[0]
        if 'home' not in ob: ob['home'] = list(ob.location); ob['home_r'] = list(ob.rotation_euler)
        ob.location = Vector(ob['home']) + Vector(e.get('dloc', (0, 0, 0)))
        ob.rotation_euler = Euler([ob['home_r'][i] + math.radians(v) for i, v in enumerate(e.get('drot', (0, 0, 0)))])
        ob.keyframe_insert('location', frame=f); ob.keyframe_insert('rotation_euler', frame=f)
        if e.get('hide') is not None:
            if f > FA and not ob.get('vis_keyed'): key_vis(ob, FA, True)   # visible until its first key says otherwise
            ob['vis_keyed'] = True; key_vis(ob, f, not e['hide'])

# a character tips over like a plank and stays lying on the back, face up ('falls': who, t, impact): no clip of the library
# ends lying down. The root pitches around the soles; the lift rests the lowest block on the floor.
for b in BEATS:
    for e in b.get('falls', []):
        who = e['who']; f0, fi = R(b, e['t']), R(b, e['impact'])
        if who not in ARM or set_at(fi) != SET or not in_seg(fi): continue
        root = ROOT[who]; act = root.animation_data.action
        slide = (pos_at(who, fi) - pos_at(who, f0)).to_2d().length + max((L for w, a, z, L, _ in WALKS if w == who and a < fi and z > f0 + 6), default=0)
        if slide > 0.1: raise ValueError(f'beat {b["id"]}: {who} is still walking when the fall starts at {f0}')
        up = min([k[0] for k in TR[who] if k[3] and k[0] > fi], default=None)            # stands again at the next cut
        for fc in chars.fcurves(act):
            if fc.data_path == 'location' and fc.array_index == 2:
                for k in reversed([k for k in fc.keyframe_points if k.co.x > f0 and (up is None or k.co.x < up)]): fc.keyframe_points.remove(k)
        def tip(f, deg, z):
            root.rotation_euler.x = math.radians(deg); root.keyframe_insert('rotation_euler', index=0, frame=f)
            root.location.z = z; root.keyframe_insert('location', index=2, frame=f)
        tip(f0, 0, 0); tip(fi + 6, -90, 0); sc.frame_set(fi + 6)   # measured lying at floor level; this key is rewritten below
        dg = bpy.context.evaluated_depsgraph_get()
        low = min((o.evaluated_get(dg).matrix_world @ Vector(c)).z for o in ARM[who].children if o.type == 'MESH' and not o.hide_render for c in o.bound_box)
        lift = min(0.6, max(0.0, -low)); log(f'{who} lies down @{fi}: lift {lift:.2f} m')
        ant = max(f0 + 3, fi - 9)
        tip(f0, 0, 0); tip(ant, 7, 0.0); tip(fi - 4, -28, lift * 0.35); tip(fi, -90, lift); tip(fi + 3, -83, lift * 1.12); tip(fi + 6, -90, lift); tip(fi + 7, -90, lift)
        if up: tip(up - 1, -90, lift); tip(up, 0, 0)
        for fc in chars.fcurves(act):
            if (fc.data_path, fc.array_index) not in (('rotation_euler', 0), ('location', 2)): continue
            for k in fc.keyframe_points:
                k.interpolation = 'CONSTANT' if up and int(round(k.co.x)) == up - 1 else k.interpolation if k.interpolation == 'CONSTANT' else 'BEZIER'
                k.handle_left_type = k.handle_right_type = 'AUTO_CLAMPED'
            fc.update()

FLOURED = {}
for b in BEATS:   # flour coating: every material of the character mixed toward white from frame t
    for e in b.get('flour', []):
        f = R(b, e['t']); who = e['who']
        if who not in ARM or f >= FB: continue
        amt = e.get('amount', 0.8)
        mats = {m for o in ARM[who].children for m in (o.data.materials if o.type == 'MESH' else []) if m}
        for m in mats:
            p_ = m.node_tree.nodes.get('Principled BSDF') if m.use_nodes else None
            if p_ is None or p_.inputs['Base Color'].is_linked: continue
            base = FLOURED.setdefault(m.name, tuple(p_.inputs['Base Color'].default_value))
            col = tuple(base[i] * (1 - amt) + 0.92 * amt for i in range(3)) + (1,)
            for ff, cc in ((max(FA - 1, f - 1), None), (f, col)):
                c_ = cc or tuple(p_.inputs['Base Color'].default_value)
                p_.inputs['Base Color'].default_value = c_; p_.inputs['Base Color'].keyframe_insert('default_value', frame=ff)
                m.diffuse_color = c_; m.keyframe_insert('diffuse_color', frame=ff)

# ------------------------------------------------------------------ carried characters (Hips Child Of the carrier)
for b, e in CARRY:
    who, by = e['who'], e['by']; f0, f1 = R(b, e['t0']), R(b, e['t1'])
    if who not in ARM or by not in ARM or not (in_seg(f0) or in_seg(f1 - 1) or (f0 < FA and f1 > FA)): continue
    f0c = max(f0, FA); bone = e.get('bone', 'lowerarm_r')
    # additive flail + bob synced to the carrier's steps (COMBINE layer)
    fl = act_action(who, 'flail')
    tr = ARM[who].animation_data.nla_tracks.new(); tr.name = f'flail_{f0c}'
    st = tr.strips.new(tr.name, f0c, fl); st.repeat = max(0.1, (f1 - f0c) / max(1, st.action_frame_end - st.action_frame_start))
    st.blend_type = 'COMBINE'; st.blend_in = st.blend_out = 4
    bob = bpy.data.actions.new(f'{who}_bob_{f0c}'); arm = ARM[who]
    step = e.get('step', 12)
    pb = arm.pose.bones['pelvis']; ad = arm.animation_data; keep = ad.action; ad.action = bob
    for i, f in enumerate(range(0, f1 - f0c + 1, step // 2)):
        pb.location = (0, 0.03 if i % 2 else -0.02, 0); pb.keyframe_insert('location', index=1, frame=f + 1)
    pb.location = (0, 0, 0); ad.action = keep
    tr2 = ad.nla_tracks.new(); tr2.name = f'bob_{f0c}'; s2 = tr2.strips.new(tr2.name, f0c, bob); s2.blend_type = 'COMBINE'
    # the carried rig's Root must not travel while the Child Of holds it (it would drag the body off the carrier)
    sc.frame_set(f0c); r0 = ROOT[who].location.copy(); rz0 = ROOT[who].rotation_euler.z
    if r0.z < -10:   # carried in from off-screen: the root waits under the carrier, not in the AWAY park
        r0 = ROOT[by].location.copy(); r0.z = 0.0; rz0 = ROOT[by].rotation_euler.z
    for ff in (f0c, min(f1, FB) - 1):
        ROOT[who].location = r0; ROOT[who].keyframe_insert('location', frame=ff)
        ROOT[who].rotation_euler.z = rz0; ROOT[who].keyframe_insert('rotation_euler', index=2, frame=ff)
    ad_r = ROOT[who].animation_data
    for fc in (chars.fcurves(ad_r.action) if ad_r and ad_r.action else []):
        if fc.data_path in ('location', 'rotation_euler'):
            for kp in [k for k in fc.keyframe_points if f0c < k.co.x < min(f1, FB) - 1][::-1]: fc.keyframe_points.remove(kp)
            fc.update()
    # the Child Of itself: pelvis (Hips) to the carrier's bone; rel/rot in the carrier's frame
    D, Mb = holder_matrix(by, bone, f0c, e.get('rel', (0, -0.45, -0.1)), e.get('rot', (0, 0, 0)))
    sc.frame_set(f0c); A = arm.matrix_world; O = A @ pb.matrix   # pelvis world before the constraint
    Prel = (A.inverted() @ O).to_3x3()                          # pelvis orientation in its own rig (standing)
    D = Matrix.Translation(D.translation) @ (D.to_3x3() @ Prel).to_4x4()
    c = pb.constraints.new('CHILD_OF'); c.name = f'carry_{by}_{f0c}'; c.target = ARM[by]; c.subtarget = bone
    c.set_inverse_pending = False
    c.owner_space = c.target_space = 'WORLD'   # Blender 5 creates bone constraints in POSE space: the solve below is world-space
    # pose-bone Child Of works in world space: final = T @ inv @ O  ->  inv = T^-1 @ D @ O^-1
    inv = Mb.inverted() @ D @ O.inverted(); c.inverse_matrix = inv
    # measured correction: evaluate the rig with the constraint off (O_) and on (F_), then solve inv so that the
    # evaluated pelvis lands exactly on D (T @ inv' @ O_ = F_ @ F_^-1 @ D); repeated until within 1 cm
    def ev_pelvis():
        dg = bpy.context.evaluated_depsgraph_get(); e_ = arm.evaluated_get(dg)
        return e_.matrix_world @ e_.pose.bones['pelvis'].matrix
    err = None
    for _ in range(4):
        c.influence = 0.0; sc.frame_set(f0c); O_ = ev_pelvis()
        c.influence = 1.0; sc.frame_set(f0c); F_ = ev_pelvis()
        err = (F_.translation - D.translation).length
        if err < 0.01: break
        inv = inv @ O_ @ F_.inverted() @ D @ O_.inverted(); c.inverse_matrix = inv
    if err is not None and err > 0.05:
        raise RuntimeError(f'carry {who} by {by}.{bone} @{f0c}: pelvis misses its hold point by {err:.2f} m')
    c.influence = 0.0; c.keyframe_insert('influence', frame=f0c - 1); c.influence = 1.0; c.keyframe_insert('influence', frame=f0c)
    if f1 < FB:
        c.keyframe_insert('influence', frame=f1 - 1); c.influence = 0.0; c.keyframe_insert('influence', frame=f1)
        drop = P(e['drop'], f1) if e.get('drop') else None
        if drop is not None:   # visual handoff: the root lands where the body was put down
            ROOT[who].location = drop; ROOT[who].keyframe_insert('location', frame=f1)
            ROOT[who].rotation_euler.z = face_yaw(who, e.get('drop_face'), f1, drop); ROOT[who].keyframe_insert('rotation_euler', index=2, frame=f1)
    log(f'carry {who} by {by}.{bone} {f0c}-{f1} (hold error {err:.3f} m)')
    e['_ok'] = True; e['_f0'], e['_f1'], e['_bone'] = f0c, f1, bone

# extra idle variations (watch / cross / crane), phase-offset so a crowd never moves in sync
VAR = dict(watch=lambda arm, t=0.0: (dict(acting.reach(arm, 'l', (0.05, acting.body(arm)['front'] - 0.3, acting.chest(arm)['sh_z'] - 0.05)),
                                         Head=acting.V(0.1, -0.45, 1)), {}),
           cross=acting.POSES['cross'], think=acting.POSES['think'],
           crane=lambda arm, t=0.0: ({'neck_01': acting.V(0, -0.35, 1), 'Head': acting.V(0.15 * math.sin(t * math.tau), -0.3, 1)}, {}),
           shift=lambda arm, t=0.0: ({'spine_01': acting.V(0.12 * math.sin(t * math.tau), 0, 1)}, {}))
for b, e in EXTRA_IDLE:
    who = e['who']
    if who not in ARM: continue
    f0 = R(b, e.get('t', 'B')); f1 = R(b, e['until']) if e.get('until') else FB
    fn = VAR[e['kind']]; a = acting.pose_action(ARM[who], f'{who}_{e["kind"]}', fn, frames=48 if e['kind'] in ('crane', 'shift') else 1, period=48)
    ph = rnd.randint(0, 30)
    tr = ARM[who].animation_data.nla_tracks.new(); tr.name = f'idlevar_{f0}'
    st = tr.strips.new(tr.name, max(FA - 30, f0 + ph), a)
    if st.action_frame_end - st.action_frame_start < 1: st.action_frame_end = st.action_frame_start + 1
    st.repeat = max(0.1, (f1 - f0) / (st.action_frame_end - st.action_frame_start)); st.blend_in = st.blend_out = 6

# ------------------------------------------------------------------ faces
def face_states(who):
    arm = ARM[who]; st = {}; cur = dict(emo='neutral', vis='rest', blink=0.0, look=(0.0, 0.0))
    marks = sorted(set(FACE[who]) | {FA})
    vis = {}
    for f0, f1, ln in SPEAK[who]:
        vis.update(lipsync.visemes(ln['words'], ln['wav'], LANG, FPS, 0.0, frame0=f0))
    frames = list(range(FA, FB))
    r = random.Random(zlib.crc32(who.encode())); nb = FA + r.randint(10, 50)
    blinks = set()
    while nb < FB:
        blinks.update({nb: 0.5, nb + 1: 1.0, nb + 2: 1.0, nb + 3: 0.5}.keys()); nb += r.randint(50, 100)
    out = {}
    for f in frames:
        if f in FACE[who]: cur.update(FACE[who][f])
        s = dict(cur); s['vis'] = vis.get(f, 'rest')
        s['blink'] = (1.0 if f in blinks and (f - 1) in blinks and (f - 2) not in blinks else 0.5) if f in blinks else 0.0
        out[f] = s
    return out


if MODE == 'playblast':   # Workbench shows the face texture as is: composite the decal over the skin
    _draw = faces.draw
    from PIL import Image as _Im
    def _opaque(who, **k):
        im = _draw(who, **k); c = blocky.SPEC[who]['skin']
        bg = _Im.new('RGBA', im.size, ((c >> 16) & 255, (c >> 8) & 255, c & 255, 255)); bg.alpha_composite(im); return bg
    faces.draw = _opaque
for who, arm in ARM.items():
    blocky.face_track(arm, face_states(who), os.path.join(OUT, 'faces'), list(range(FA, FB)))
    m = bpy.data.materials[arm['face_node']]; m.node_tree.nodes.active = m.node_tree.nodes['FACE']

# ------------------------------------------------------------------ camera
def face_point(nm, f):
    if nm in ARM:
        h = head_pos(nm, f); y = yaw_at(nm, f); return h + Vector((math.sin(y), -math.cos(y), 0)) * 0.2
    sc.frame_set(f); return SUBJ[nm].matrix_world.translation.copy()


def fset(f):
    if sc.frame_current != int(f): sc.frame_set(int(f))


def probe_points(nm, f):
    if nm in ARM:
        fset(f); a = ARM[nm]; M = a.matrix_world; y = yaw_at(nm, f); fw = Vector((math.sin(y), -math.cos(y), 0))
        return [M @ a.pose.bones['Head'].tail + fw * 0.2, M @ a.pose.bones['Head'].tail + Vector((0, 0, 0.22)),
                M @ a.pose.bones['spine_03'].head + fw * 0.25, M @ a.pose.bones['pelvis'].head + fw * 0.2]
    if nm.startswith('prop:') and PROPS.get(nm[5:], {}).get('spec', {}).get('kind') in FRONT_PROPS: fset(f); return camrig.front_corners(PROP_OBJ[nm[5:]][0])
    fset(f); return [camrig.prop_center(SUBJ[nm]) if nm.startswith('prop:') else SUBJ[nm].matrix_world.translation.copy()]


def inside(p, m=0.3):
    if not BOUNDS: return True
    x0, x1, y0, y1, zt = BOUNDS
    return x0 + m < p.x < x1 - m and y0 + m < p.y < y1 - m and 0.2 < p.z < zt - 0.15


FRONT_PROPS = {'crt', 'chair_stack'}   # props whose readable front is the root's local -Y


def best_view(cands, subj, f0, f1, follow=None, want_az=None, n_max=24, n_pref=0, aimf=None, kind='med', lens0=None, min_front=0.3):
    """Score candidate cameras on sampled frames of the shot:
    - rays to face (main) and crown / chest / hips of every subject, each subject may be hidden by the others;
    - frontality per subject from the posed head (the audience must see faces, not napes);
    - clearance: no character body within 0.85 m of the lens, and no wall / prop / body much nearer than the
      subject filling the frame (5 x 7 ray grid; floors and table tops don't count).
    Candidates outside the set are pulled toward the subject until inside. Two stages: a cheap pass on a few
    frames ranks every candidate, the best 28 get the full test. The first candidate wins ties.
    Returns (position, lens, frames where the chosen view still fails, share of frames where the FOCUS face is hidden
    or turned away, score)."""
    IG = {nm: ({o.name for o in ARM[nm].children_recursive} | {ARM[nm].name}) if nm in ARM else {nm} for nm in subj}
    n_ = max(1, min(n_max, (f1 - f0) // 3)); frames = sorted({int(f0 + (f1 - 1 - f0) * i / max(1, n_ - 1)) for i in range(n_)}) if f1 - f0 > 2 else [f0]
    base = {ff: pos_at(follow, ff) for ff in frames} if follow else {}
    def ok_all(c, off): return all(inside(base[ff] + off if follow else c) for ff in frames)
    def new(i, c, lens, off): return dict(i=i, c=c, lens=lens, off=off)
    pad = 0.2 if subj[0] in ARM else 0.0; size = camrig.FRAME_H[kind]
    if subj[0] not in ARM:   # objects set their own size
        fset((f0 + f1) // 2); size = max(size, max(camrig.prop_size(PROP_OBJ[subj[0][5:]][0])) * 1.3) if subj[0].startswith('prop:') else size
    live = []
    tgt = sum((probe_points(nm, frames[0])[0] for nm in subj), Vector()) / len(subj)
    for i, (c, lens) in enumerate(cands):
        off = c - base[frames[0]] if follow else None
        if ok_all(c, off): live.append(new(i, c, lens, off)); continue
        for t in (0.9, 0.8, 0.7, 0.6, 0.5, 0.42, 0.35, 0.28):   # small rooms: pull it toward the subject until it is inside the walls
            c2 = tgt + (c - tgt) * t; c2.z = c.z; off = c2 - base[frames[0]] if follow else None
            if ok_all(c2, off): live.append(new(i, c2, lens, off)); break
    if not live and BOUNDS:   # last resort: clamp into the room
        x0, x1, y0, y1, zt = BOUNDS
        for i, (c, lens) in enumerate(cands):
            c2 = Vector((min(max(c.x, x0 + 0.4), x1 - 0.4), min(max(c.y, y0 + 0.4), y1 - 0.4), min(max(c.z, 0.35), zt - 0.25)))
            live.append(new(i, c2, lens, c2 - base[frames[0]] if follow else None))
        log(f'WARN shot @{f0}: {len(live)} candidates clamped into the set')
    if not live: raise RuntimeError(f'shot @{f0} on {subj}: no camera position inside the set')

    def evaluate(Ls, frs, grid):
        for L in Ls: L.update(face=0, nface=0, body=0, nbody=0, fr={}, near=0, fg=0.0, bad=set(), foc=set(), nf=len(frs), frm=0, tight=0.0)
        for ff in frs:
            pts = [(k, pt, IG[nm]) for nm in subj for k, pt in enumerate(probe_points(nm, ff))]; n0 = len(probe_points(subj[0], ff))
            fronts = []
            for nm in subj:
                if nm in ARM:
                    fset(ff); a_ = ARM[nm]; fd = camrig.face_dir(a_)
                    if fd is not None: fronts.append((nm, a_.matrix_world @ a_.pose.bones['Head'].tail, fd))
            fset(ff)
            flats = []
            for nm in subj:   # screens and signs must face the lens; paper must not be seen edge-on
                if nm.startswith('prop:'):
                    r_ = PROP_OBJ[nm[5:]][0]; pf_ = camrig.prop_face(r_, PROPS.get(nm[5:], {}).get('spec', {}).get('kind') in FRONT_PROPS)
                    if pf_: flats.append((nm, camrig.prop_center(r_), pf_[0], pf_[1]))
            pts = [(0 if nm_p else k, pt, ig) for (k, pt, ig), nm_p in zip(pts, [nm.startswith('prop:') for nm in subj for _ in probe_points(nm, ff)])]   # every corner of a screen counts as its face
            faces = [pt for k, pt, ig in pts if k == 0]; aim = sum(faces, Vector()) / len(faces) if faces else None
            look = aimf(ff) if aimf else aim                       # where the rig will actually point
            keep = [pt for k, pt, ig in pts if k == 0 or (k == 1 and kind not in ('close', 'insert'))]   # face (+ crown) of each subject in frame
            keep0 = [pt for j_, (k, pt, ig) in enumerate(pts) if j_ < n0 and (k == 0 or (k == 1 and kind != 'insert'))]   # the focus subject alone
            bodies = [ARM[w].matrix_world @ ARM[w].pose.bones[bn].head for w in ARM for bn in ('pelvis', 'spine_03', 'Head', 'lowerarm_l', 'lowerarm_r', 'hand_l', 'hand_r') if bn in ARM[w].pose.bones]
            for L in Ls:
                cp = base[ff] + L['off'] if follow else L['c']
                for nm, hc, fw in fronts:
                    v = (cp - hc); v.z = 0
                    if v.length > 1e-3:
                        dt = v.normalized().dot(fw); L['fr'].setdefault(nm, []).append(dt)
                        if dt < (min_front if nm == subj[0] else -0.15):
                            L['bad'].add(ff)
                            if nm == subj[0]: L['foc'].add(ff)
                for nm, pc_, n_v, one in flats:
                    v = (cp - pc_).normalized().dot(n_v); v = v if one else abs(v); L['fr'].setdefault(nm, []).append(v)
                    if v < 0.7:
                        L['bad'].add(ff)
                        if nm == subj[0]: L['foc'].add(ff)
                if look is not None:   # faces and crowns inside the frame the rig will really show
                    if camrig.in_frame(cp, look, L['lens'], keep, pad=pad): L['frm'] += 1
                    else: L['bad'].add(ff)
                    if not camrig.in_frame(cp, look, L['lens'], keep0, pad=pad): L['foc'].add(ff)
                    H_ = (look - cp).length * 24.0 / L['lens'] / size; L['tight'] += max(0.0, 1.0 - H_) + 0.25 * max(0.0, H_ - 1.6)   # planned shot size
                for j, (k, pt, ig) in enumerate(pts):
                    if k == 0:
                        ok_ = (grid or ff not in L['foc']) and camrig.los(sc, cp, pt, ig)[0]; L['nface'] += 1; L['face'] += ok_
                        if not ok_:
                            L['bad'].add(ff)
                            if j < n0: L['foc'].add(ff)
                        elif grid and j < n0 and subj[0] in ARM and not camrig.eyes_clear(sc, cp, pt, ig): L['bad'].add(ff); L['face'] -= 0.6
                    elif grid: L['nbody'] += 1; L['body'] += camrig.los(sc, cp, pt, ig)[0]
                if bodies and min((cp - q).length for q in bodies) < 0.8: L['near'] += 1; L['bad'].add(ff)
                if grid and aim is not None:
                    d = (aim - cp); dist = d.length
                    if dist > 1e-3:
                        d.normalize(); rt = d.cross(Vector((0, 0, 1))); rt = rt.normalized() if rt.length > 1e-3 else Vector((1, 0, 0)); up = rt.cross(d)
                        ty = 12.0 / L['lens']; tx = 0.5625 * ty   # vertical 24 mm sensor, 9:16 frame
                        hits = 0
                        for gx in (-0.8, -0.4, 0.0, 0.4, 0.8):
                            for gy in (-0.85, -0.55, -0.25, 0.05, 0.35, 0.65, 0.9):
                                r = (d + rt * (gx * tx) + up * (gy * ty)).normalized()
                                hit, loc, nrm, ob = fastray.world(sc).ray_cast(cp, r, max(0.3, 0.55 * dist))
                                if hit and ob is not None and not ob.get('debris') and abs(nrm.z) < 0.8: hits += 1   # floors / table tops don't block
                        if hits >= 7: L['fg'] += min(1.0, hits / 20.0)
                        if hits >= 12: L['bad'].add(ff)

    def front(L): return min((sum(v) / len(v) for v in L['fr'].values()), default=1.0)   # worst subject: 1 frontal, 0 profile, <0 nape
    def score(L):
        nf = max(1, L['nf'])
        return (0.85 * L['face'] / max(1, L['nface']) + 0.15 * (L['body'] / L['nbody'] if L['nbody'] else 1.0) + 0.6 * min(front(L), 0.8)
                + 0.9 * L['frm'] / nf - 0.6 * L['tight'] / nf - (0.06 if lens0 and L['lens'] != lens0 else 0.0)
                - (2.0 if front(L) < -0.1 else 0.0) - 1.5 * L['near'] / nf - 1.2 * L['fg'] / nf - 0.6 * len(L['bad']) / nf - 2.0 * len(L['foc']) / nf - L['i'] * 0.0005 + (0.35 if L['i'] < n_pref and not L['bad'] else 0.0))
    if len(live) > 28 and len(frames) > 6:
        evaluate(live, frames[::max(1, len(frames) // 6)], False)
        live = sorted(live, key=score, reverse=True)[:28]
    evaluate(live, frames, True)
    L = max(live, key=score)
    if L['face'] < L['nface']: log(f'WARN shot @{f0} on {subj}: best view faces clear {L["face"]}/{L["nface"]}')
    if front(L) < 0.2: log(f'WARN shot @{f0} on {subj}: faces seen from the side/back (front {front(L):.2f})')
    if L['near'] or L['fg']: log(f'WARN shot @{f0} on {subj}: lens crowded near {L["near"]} fg {L["fg"]:.1f} of {len(frames)} frames')
    return L['c'], L['lens'], sorted(L['bad']), len(L['foc']) / max(1, L['nf']), score(L), sorted(L['foc']), L['frm'] / max(1, L['nf'])

SUBJ = {w: (ARM[w], 'Head', 1.0) for w in ARM}
for pid, (root, pieces, a, b_) in PROP_OBJ.items():   # aim / focus at the prop's visual centre, not its root origin
    sc.frame_set(max(a, FA)); c_ = camrig.prop_center(root)
    e_ = bpy.data.objects.new(f'aimpt_{pid}', None); sc.collection.objects.link(e_); e_.parent = root
    e_.matrix_parent_inverse = root.matrix_world.inverted(); e_.location = c_; e_['prop'] = pid; SUBJ['prop:' + pid] = e_
for b, s_ in SHOTS:
    if not in_seg(R(b, s_['t'])): continue
    for nm in (s_['subj'] if isinstance(s_['subj'], list) else [s_['subj']]) + [s_.get('focus', '')]:
        if nm.startswith('mark:') and nm not in SUBJ:
            e_ = bpy.data.objects.new(nm, None); sc.collection.objects.link(e_); e_.location = P(nm[5:]); SUBJ[nm] = e_
rig = camrig.Rig(SUBJ)
import fastray, time
_t0 = time.time(); log('camera solver starts')
fastray.world(sc, rebuild=True)   # every object of the segment exists now
prev = None
Q = sorted([(R(b, s['t']), b, s) for b, s in SHOTS if in_seg(R(b, s['t']))], key=lambda t: t[0])
qi = -1
while qi + 1 < len(Q):   # coverage: when the chosen angle fails mid-shot (face blocked, nape, lens crowded) cut to a new angle there
    qi += 1; f, b, s = Q[qi]; f_next = Q[qi + 1][0] if qi + 1 < len(Q) else FB
    subj = s['subj'] if isinstance(s['subj'], list) else [s['subj']]
    f_end = f_next
    if len(subj) == 1 and subj[0] in ARM:   # a prop the line mentions joins a single-character shot (everything said is seen)
        for ln in b['lines']:
            if ln['start'] < f_end and ln['end'] > f:
                miss = [x for x in ln.get('show', []) if x in PROP_OBJ and 'prop:' + x not in subj and PROP_OBJ[x][2] <= f and PROP_OBJ[x][3] > f_end]
                fm_ = min((f + f_end) // 2, FB - 1); hp_ = head_pos(subj[0], fm_)
                miss = [x for x in miss if (camrig.prop_center(PROP_OBJ[x][0]) - hp_).length < 1.1]   # farther away it needs its own shot
                if miss: subj = subj + ['prop:' + miss[0]]; s = dict(s, subj=subj); break
    focus = s.get('focus', subj[0])

    def solve(subj, f0, f1, n_max=24, s=s):
        """Best view of `subj` over frames f0..f1: candidates around the subject as it stands early and midway in the window."""
        focus = s.get('focus', subj[0]); kind = s.get('kind', 'med'); lens0 = s.get('lens') or camrig.LENS[kind]
        two_ = len([x for x in subj if x in ARM]) > 1
        lens_opts = [lens0] if s.get('lens') else {'med': [50, 35, 28, 24], 'close': [85, 50, 35], 'insert': [85, 50, 35] + ([28] if subj[0].startswith('prop:') else []),
                                                   'wide': [24, 28], 'low': [24], 'ots': [50, 35]}.get(kind, [lens0])
        adz = s.get('aim_dz', -0.05 if kind in ('med', 'wide') else 0.0)
        def aim_pt(ff):   # the rig's aim: first subject, or midpoint with the second (chain order)
            def tgt(nm): return ARM[nm].matrix_world @ ARM[nm].pose.bones['Head'].tail if nm in ARM else SUBJ[nm].matrix_world.translation.copy()
            p_ = tgt(subj[0])
            if len(subj) > 1: p_ = (p_ + tgt(subj[1])) / 2
            return p_ + Vector((0, 0, adz))
        cands = []; n_pref = 0
        if s.get('pos'):   # a fixed set-up is preferred; the solver's own angles stand by in case it fails
            p0 = P(s['pos'], f0)
            cands = [(p0 + Vector((dx, dy, dz)), lens0) for dz in (0, 0.3, 0.6) for dx in (0, 0.5, -0.5) for dy in (0, 0.5)]; n_pref = len(cands)
            if s.get('pin'): cands = cands[:1]      # a pinned set-up is final (the scene QA still judges it)
        s0 = s; seen = []
        for f in () if s.get('pin') else dict.fromkeys((min(f0 + 2, f1 - 1), (f0 + f1) // 2)):   # props are in the hand from frame +1 on
            s = s0
            if focus.startswith('prop:') or focus.startswith('mark:'):
                fset(f)
                if focus.startswith('prop:') and len(subj) == 1 and not s.get('dist'):   # the whole object fits the 9:16 frame
                    w_, h_ = camrig.prop_size(PROP_OBJ[focus[5:]][0]); s = dict(s, dist=max((camrig.FRAME_H[kind] / 2) * lens0 / 12.0, w_ * 1.25 * lens0 / 13.5, h_ * 1.3 * lens0 / 24.0))
                hp = SUBJ[focus].matrix_world.translation.copy(); fwd = Vector([math.sin(math.radians(s.get('face', 0))), -math.cos(math.radians(s.get('face', 0))), 0])
            else:
                hp = head_pos(focus, f); yv = yaw_at(focus, f); fwd = Vector((math.sin(yv), -math.cos(yv), 0))
                fset(f); fd_ = camrig.face_dir(ARM[focus]) if focus in ARM else None
                if fd_ is not None: fwd = fd_   # where the face really points (push-ups, falls, carried, sitting)
            if len(subj) > 1:   # two-shot: frame the midpoint, look across the pair axis from the side both faces favour
                hp1 = hp.copy(); hp2 = head_pos(subj[1], f) if subj[1] in ARM else camrig.prop_center(SUBJ[subj[1]])
                hp = (hp1 + hp2) / 2; ax = Vector((hp2.x - hp1.x, hp2.y - hp1.y, 0))
                if ax.length > 0.05:
                    nrm = Vector((-ax.y, ax.x, 0)).normalized(); sumf = fwd.copy()
                    if subj[1] in ARM:
                        fset(f); f2_ = camrig.face_dir(ARM[subj[1]]); y2 = yaw_at(subj[1], f)
                        sumf += f2_ if f2_ is not None else Vector((math.sin(y2), -math.cos(y2), 0))
                    fwd = nrm if nrm.dot(sumf) >= 0 else -nrm
                if not s.get('pos') and not s.get('dist'):   # both must fit: 24 mm tall sensor, 9:16 frame (13.5 mm wide)
                    k_ = s.get('kind', 'med'); L_ = s.get('lens') or camrig.LENS[k_]
                    s = dict(s, dist=max((camrig.FRAME_H[k_] / 2) * L_ / 12.0, (ax.length * 1.25 + 0.7) * L_ / 13.5, (abs(hp2.z - hp1.z) * 1.3 + 0.55) * L_ / 24.0))
            if focus.startswith('prop:') and len(subj) == 1:   # a readable face (screen, sign, paper) sets the camera axis
                pf_ = camrig.prop_face(PROP_OBJ[focus[5:]][0], PROPS.get(focus[5:], {}).get('spec', {}).get('kind') in FRONT_PROPS)
                if pf_ and Vector((pf_[0].x, pf_[0].y, 0)).length > 0.4: fwd = Vector((pf_[0].x, pf_[0].y, 0)).normalized()
            if any((hp - h_).length < 0.35 and fwd.dot(w_) > 0.94 for h_, w_ in seen): continue
            seen.append((hp.copy(), fwd.copy()))
            fwds = [fwd]
            if len(subj) > 1 and subj[0] in ARM:   # also from the front of the focus face, not only across the pair axis
                fd_ = camrig.face_dir(ARM[subj[0]])
                if fd_ is not None and fd_.dot(fwd) < 0.9 and (not two_ or fd_.dot(fwd) > -0.2): fwds.append(fd_)
            for fwd in fwds:
                for L1 in lens_opts:
                    for dz in ((0.0, 0.35, 0.7, 1.05) if len(subj) > 1 else (0.0, 0.35, 0.7)):   # two-shots may look over the big one's shoulder
                        # 180-degree rule: two-character shots stay on their side of the line
                        for da in (0, 10, -10, 20, -20, 35, -35, 50, -50, 70, -70) + (() if two_ else (95, -95, 125, -125, 155, -155, 180)):
                            for kd in (1.0, 0.85, 1.2, 0.65, 1.45):   # 24/28 wides, 35/50 mids, 50/85 closes; distance scales with the lens
                                d_ = (s.get('dist') or (camrig.FRAME_H[kind] / 2) * lens0 / 12.0) * L1 / lens0 * kd
                                pp, _ = camrig.place(kind, hp, fwd, s.get('az', 20) + da, d_, L1, s.get('h'), None)
                                cands.append((pp + Vector((0, 0, dz)), L1))
        r = best_view(cands, list(subj), f0, f1, s0.get('follow') and subj[0], n_max=n_max, n_pref=n_pref, aimf=aim_pt, kind=kind, lens0=lens0, min_front=-0.1 if s0.get('follow') else 0.3)
        return dict(pos=r[0], lens=r[1], bad=r[2], foc=r[3], score=r[4], trouble=r[5] or (r[2] if len(r[2]) > 0.4 * max(1, min(n_max, (f1 - f0) // 3)) else []), subj=list(subj), adz=adz, frm=r[6])

    def solve_best(f0, f1, n_max=24):
        """The authored subjects first; when the focus face is still hidden or turned away, the focus subject alone."""
        v = solve(subj, f0, f1, n_max)
        if len(subj) > 1 and not s.get('pin') and (v['foc'] > 0.08 or v['frm'] < 0.6):
            w = solve(subj[:1], f0, f1, n_max, s={k: x for k, x in s.items() if k not in ('dist',)})
            if w['foc'] < v['foc'] + 0.5 * (1 - v['frm']) - 0.05:
                log(f'shot @{f0}: {subj} does not fit (focus lost {v["foc"]:.0%}, both framed {v["frm"]:.0%}), single on {subj[0]} ({w["foc"]:.0%})'); return w
        return v

    V = solve_best(f, f_next); bad = V['trouble']   # frames that force a new angle: the focus face lost, or the framing failing most of the time
    piece = s.get('_piece', 0); cut = None
    if bad and not s.get('pin') and piece < 5 and f_next - f >= 30:
        if bad[0] - f >= 18: c_ = bad[0] - 2                        # keep the clean start, cut before the trouble
        else: c_ = f + 24                                           # trouble right away: best angle for the next second only
        if f_next - c_ >= 14: cut = c_
        if cut and c_ == f + 24: V = solve_best(f, cut, 8)
    if cut:
        log(f'coverage cut @{cut} in shot @{f} on {subj} (trouble at {bad[:4]})')
        Q.insert(qi + 1, (cut, b, {k: v for k, v in s.items() if k not in ('whip', 'dolly', 'dolly_end')} | {'_piece': piece + 1}))
    pos, lens, adz, shown = V['pos'], V['lens'], V['adz'], V['subj']
    pair = sorted(shown[:2], key=rig.order.index); weights = {pair[0]: 1.0}   # the later target in the chain blends half way: midpoint
    if len(pair) > 1: weights[pair[1]] = 0.5
    end = None; fe = None
    if s.get('dolly') and not cut: fe = R(b, s.get('dolly_end', 'B.end')); end = pos + Vector(s['dolly'])
    rig.shot(f, pos, weights, focus, lens, adz, end, fe)
    if s.get('follow'):   # lateral tracking: keep the start offset to the subject every 6 frames
        fe = R(b, s.get('follow_end', 'B.end')); off = pos - pos_at(subj[0], f)
        for ff in range(f + 6, min(fe, FB, cut or f_next), 6):
            rig.root.location = pos_at(subj[0], ff) + off; rig.root.keyframe_insert('location', frame=ff)
    if s.get('whip') and prev is not None:
        rig.whip(f, s['whip'], prev, weights)
    prev = weights
for im in IMPACTS:
    if in_seg(im['impact']): rig.spike(im['impact'], im['shake'])
rig.finish(); log(f'camera solver: {len(rig.shots)} shots in {time.time() - _t0:.0f} s')

# ------------------------------------------------------------------ colour management, lights, cleanup
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Punchy'
temp = next((t for f, t in reversed(TEMPS) if f <= FA), None) or ep.get('temp', {}).get(SET, 4000)
for L in bpy.data.lights:
    L.use_temperature = True; L.temperature = temp
for a in bpy.data.actions:
    for fc in chars.fcurves(a):
        for k in fc.keyframe_points:
            if k.interpolation == 'LINEAR':
                k.interpolation = 'BEZIER'; k.handle_left_type = k.handle_right_type = 'AUTO_CLAMPED'
        fc.update()
for m in bpy.data.materials:   # Workbench (playblast) colour = the shader's base colour
    if m.use_nodes and 'Principled BSDF' in m.node_tree.nodes and not any(n.type == 'TEX_IMAGE' for n in m.node_tree.nodes):
        m.diffuse_color = m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value

MAN = dict(ep=EP, seg=SEG, set=SET, fa=FA, fb=FB, whips=rig.whips, impacts=IMPACTS, sfx=SFX, cards=CARDS, silence=SILENCE,
           temp=temp, shots=rig.shots, cast=sorted(ARM), props=sorted(PROP_OBJ))
json.dump(MAN, open(os.path.join(OUT, 'manifest.json'), 'w'), indent=1, default=str)

# ------------------------------------------------------------------ QA gate
import qa_validator
if os.environ.get('SAVE_QA'): bpy.ops.wm.save_as_mainfile(filepath=os.environ['SAVE_QA']); log('saved', os.environ['SAVE_QA'])
ok = qa_validator.run_scene(ep, dict(set=SET, fa=FA, fb=FB, arm=ARM, root=ROOT, props=PROP_OBJ, rig=rig, impacts=IMPACTS,
                                     carry=CARRY, beats=BEATS, set_objs=SET_OBJS, walks=WALKS), os.path.join(OUT, 'qa_log.txt'),
                            abort=os.environ.get('QA') != 'warn')
if os.environ.get('QA') == 'only': sys.exit(0)

# ------------------------------------------------------------------ render
sc.frame_start, sc.frame_end = FA, FB - 1
if os.environ.get('RANGE'): sc.frame_start, sc.frame_end = map(int, os.environ['RANGE'].split(','))
if MODE == 'playblast':
    sc.render.engine = 'BLENDER_WORKBENCH'; sh = sc.display.shading
    sh.light = 'STUDIO'; sh.color_type = 'TEXTURE'; sh.show_shadows = True; sh.show_cavity = True; sh.use_dof = True
    sh.cavity_type = 'BOTH'; sc.display.shadow_focus = 0.2
    sc.render.resolution_x, sc.render.resolution_y = map(int, os.environ.get('RES', '540x960').split('x'))
    sh.shadow_intensity = 0.35; sc.view_settings.exposure = 1.5   # Workbench studio light reads dark through AgX
else:
    sc.render.engine = 'CYCLES'; sc.cycles.samples = int(os.environ.get('SPP', '96')); sc.cycles.use_denoising = True
    import render_cfg; render_cfg.apply(sc); sc.render.use_motion_blur = True
    sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
sc.render.image_settings.file_format = 'PNG'
if os.environ.get('SAVE'): bpy.ops.wm.save_as_mainfile(filepath=os.environ['SAVE']); log('saved', os.environ['SAVE'])
if MODE == 'playblast':   # Workbench shadows crash a process after ~7 renders: save the scene, render 6-frame chunks
    import subprocess
    from concurrent.futures import ThreadPoolExecutor
    blend = os.path.join(OUT, 'scene.blend'); bpy.ops.wm.save_as_mainfile(filepath=blend)
    if os.environ.get('STILL'): jobs = [(f, f, os.path.join(OUT, 'still_')) for f in map(int, os.environ['STILL'].split(','))]
    else: jobs = [(a, min(a + 5, sc.frame_end), os.path.join(OUT, 'f_')) for a in range(sc.frame_start, sc.frame_end + 1, 6)]
    me = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'render_chunk.py')

    def run_chunk(j):
        for attempt in range(3):
            r = subprocess.run([sys.executable, me, blend, str(j[0]), str(j[1]), j[2]], capture_output=True, text=True)
            if all(os.path.exists(f'{j[2]}{f:04d}.png') for f in range(j[0], j[1] + 1)): return
        raise RuntimeError(f'render chunk {j[0]}-{j[1]} failed: {r.stderr[-400:]}')
    with ThreadPoolExecutor(int(os.environ.get('WORKERS', '2'))) as ex: list(ex.map(run_chunk, jobs))
    os.remove(blend)
elif os.environ.get('STILL'):
    for f in map(int, os.environ['STILL'].split(',')):
        sc.frame_set(f); sc.render.filepath = os.path.join(OUT, f'still_{f:04d}.png'); bpy.ops.render.render(write_still=True)
else:
    sc.render.filepath = os.path.join(OUT, 'f_'); bpy.ops.render.render(animation=True)
log('done')
