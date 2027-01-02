"""The signature of each star as a whole-body scene (studio, 24 fps, no sound).
python3 starclip.py render <star> <out_dir> [first last step] [height] [spp]     frames already on disk are skipped
python3 starclip.py strip <star> <out.jpg> [step] [height]                       contact sheet of the shot
python3 starclip.py gate <star,...|all> [step]                                   planted feet, floor, arms and head against the body
python3 starclip.py jobs                                                         writes jobs/stars.txt"""
import sys, os, math, time, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, numpy as np
from mathutils import Matrix, Vector, Quaternion
import chars, cast, castshow as cs, castclip, blocky, effects as fx, figure_rig as rig, fluid, mixamo, stars
from city import kit
from figure import surf
W, hold, UP, FWD = rig.W, rig.hold, Vector((0, 0, 1)), Vector((0, -1, 0)); FPS = 24; S_ = {}
rad = math.radians


def scene(n, tint, lens=50):
    def d(f): S_[f.__name__] = (f, n, tint, lens); return f
    return d


# ------------------------------------------------------------------ a body that may leave the floor, spin, lie down
def poses(arm, clips, n, seq, t0=0):
    """seq = [(frame, clip or 'mx:key', rate, phase, cross-fade frames)] -> one pose per frame. Each clip runs on while the next one fades in."""
    sc = bpy.context.scene; tr = []
    for i, (f0, c, rate, ph, fade) in enumerate(seq):
        act = mixamo.action(arm, c[3:]) if c.startswith('mx:') else blocky.play(arm, clips[c]); arm.animation_data_create(); arm.animation_data.action = act; a, z = act.frame_range; end = seq[i + 1][0] + seq[i + 1][4] if i + 1 < len(seq) else t0 + n; loop = 'Loop' in c; P = {}
        for f in range(max(f0, t0), min(end, t0 + n) + 1):
            q = ph + (rate(f - f0) if callable(rate) else rate * (f - f0)); q = a + (q % (z - a) if loop else min(max(q, 0), z - a)); sc.frame_set(int(q), subframe=q % 1); P[f] = rig._snap(arm)
        tr.append(P)
    out = []
    for f in range(t0, t0 + n + 1):
        i = max(j for j in range(len(seq)) if seq[j][0] <= f); p = tr[i][f]
        if i and f < seq[i][0] + seq[i][4]: p = rig._blend(tr[i - 1][f], p, W(f, seq[i][0], seq[i][0] + seq[i][4]))
        out.append(p)
    arm.animation_data_clear(); return out


class Low:
    """Lowest point of the body, exact (vertices), for feet, hands, knees, hair."""
    def __init__(s, arm):
        s.o = [o for o in arm.children if o.type == 'MESH' and o.parent_type == 'BONE' and not o.get('held') and not o.get('flap') and not o.get('fx') and not o.hide_render and 'stretcher' not in o.name]; s.v = []          # what hangs on the back does not carry the body
        s.rig = arm; s.shin = [o.parent_bone if o.parent_bone.startswith('calf') else None for o in s.o]
        s.arm = [o.parent_bone.startswith(('hand', 'lowerarm', 'upperarm', 'x_f', 'x_t')) for o in s.o]
        for o in s.o: V = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get('co', V); s.v.append(V.reshape(-1, 3))

    def __call__(s, arms=True):
        z = 9.0; up = {b: abs((s.rig.matrix_world @ s.rig.pose.bones[b].matrix).to_3x3().col[1].normalized().z) > .5 for b in set(s.shin) - {None}}
        for o, V, a, c in zip(s.o, s.v, s.arm, s.shin):
            if a and not arms: continue
            if c and up[c]: continue                                               # a shin that stands is inside its shoe: the sole carries the weight, not the shin's lower corner
            m = o.matrix_world; z = min(z, float((V @ np.array(m)[2, :3]).min()) + m.translation.z)
        return z


def free(arm, clips, n, seq, route, spec, lock=(), fd=None, walk=None, flight=None, hits=(), t0=0, fluent=True):
    """route(f) -> dict(x, y, yaw, spin, pitch, roll, air, stance, sink): spin turns the body about its own long axis, pitch tips it forward (- backward), roll to its left, all about the hips; it always rests on its lowest point, `air` metres up.
    lock = [(first, last)] frames during which both shoes stay where they landed; walk = frame up to which the shoes carry the body (figure_rig.plant), arriving where route says;
    flight = (first, last) frames of a run: between two strides both shoes leave the floor."""
    K = poses(arm, clips, n, seq, t0); low = Low(arm); st = {}; raw = {}; G = lambda f: route(f if t0 else max(0, f)); X = None; airs = {}; flow = fluid.FLOW[arm.name] = fluid.Flow(arm, n, spec, G, t0) if fluent else None
    if not fluent: del fluid.FLOW[arm.name]
    if walk: e = G(walk); K2, X = rig.plant(arm, K[:walk + 1], [G(f)['yaw'] for f in range(walk + 1)], still=walk, end=(e['x'], e['y'])); K = list(K2) + K[walk + 1:]
    def P(f): g = G(f); return (*X[max(0, f)], g['yaw']) if X and f <= walk else (g['x'], g['y'], g['yaw'])
    rig.TICS['_free'] = lambda b, t: (flow or spec)(b, round(t * FPS - 30))
    def hook(f, b):
        r = G(f); T = lambda **k: rig.turn(arm, 'pelvis', **k)
        for sd, (hip, knee, *out_) in (r.get('legs') or {}).items():                # one leg on its own, before the body turns: hip forward, knee back, thigh outwards (degrees)
            rig.turn(arm, f'thigh_{sd}', pitch=-hip, roll=-(out_[0] if out_ else 0) * (1 if sd == 'l' else -1)); rig.turn(arm, f'calf_{sd}', pitch=knee)
        if r.get('spin'): T(yaw=r['spin'])
        if r.get('pitch'): T(pitch=r['pitch'])
        if r.get('roll'): T(roll=r['roll'])
        dx = dz = 0.0
        if flow:                                                                   # weight from one foot to the other, as long as both stand
            on = not (r.get('pitch') or r.get('kneel') or r.get('prone') or r.get('seat') or r.get('lift', 0) > .003 or r.get('moving') or (walk and f < walk + 8)); t = flow.shift(f + t0) if on else (0.0, 0.0); o = st.get('wt', t); st['wt'] = dx, dz = tuple(a + .22 * (b_ - a) for a, b_ in zip(o, t))
        if r.get('sink') or dx or dz:                                                          # knees bend, the shoes keep their place
            p = arm.pose.bones['pelvis']; A = {sd: arm.pose.bones[f'foot_{sd}'].matrix.translation.copy() for sd in 'lr'}; p.matrix = Matrix.Translation((dx, 0, -r.get('sink', 0) - dz)) @ p.matrix; rig.up()
            for sd in 'lr': rig.lift(arm, sd, A[sd] - arm.pose.bones[f'foot_{sd}'].matrix.translation)
        if r.get('stance'): [rig.lift(arm, sd, (sg * r['stance'], 0, 0)) for sd, sg in (('l', 1), ('r', -1))]
        if r.get('square'):                                                        # chest square to the front (both hands on something): the run no longer twists the shoulders
            rig.up(); x = rig.frame(arm, 'spine_02').col[0]; rig.turn(arm, 'spine_01', roll=math.degrees(math.asin(max(-1, min(1, x.z)))) * r['square'], yaw=-math.degrees(math.atan2(x.y, x.x)) * r['square']); rig.up()
        def toes(w):                                                               # the toes stay, the knees go forward
            rig.up(); t = sum((o.matrix_world @ c for o, L in st['tv'] for c in L), Vector()) / 24; st['toe'] = st['toe'] or t.copy(); arm.location.x += (st['toe'].x - t.x) * w; arm.location.y += (st['toe'].y - t.y) * w; rig.up()
        if 'toes' in r and not r['toes']: st['toe'] = None
        if r.get('toeat') and st.get('toe') is None: st['toe'] = Vector((*r['toeat'], 0))
        if 'kneel' in r and 'toe' not in st:
            rig.up(); st['tv'] = [(o, [v.co.copy() for v in sorted(o.data.vertices, key=lambda v: (o.matrix_world @ v.co).dot(Vector((math.sin(rad(r['yaw'])), -math.cos(rad(r['yaw']))  , 0))))[-12:]]) for o in rig.soles(arm)]; st['toe'] = None
        if r.get('kneel'):                                                         # down on both knees, square to the front: thighs upright, shins and insteps flat on the floor behind
            k = r['kneel']; q = 30 * math.sin(math.pi * k); P = arm.pose.bones
            def to(n_, deg, w):
                pb = P[n_]; R0 = (Matrix.Rotation(rad(deg), 4, 'X') @ arm.data.bones[n_].matrix_local).to_quaternion(); pb.matrix = Matrix.LocRotScale(pb.matrix.translation, pb.matrix.to_quaternion().slerp(R0, w), pb.matrix.to_scale()); rig.up()
            tp = max(0.0, r.get('pitch', 0) - 8) * 90 / 82; to('pelvis', r.get('pitch', 0), k)                     # tipping over from the knees: the shins stay on the floor, thighs and trunk come down in one line
            for sd in 'lr': to(f'thigh_{sd}', tp - q, k); to(f'calf_{sd}', 88 * k, k); u = W(k, .45, 1); to(f'foot_{sd}', 150 * u, max(u, min(1, k * 4)))
            x = rig.frame(arm, 'spine_02').col[0]; rig.turn(arm, 'spine_01', roll=math.degrees(math.asin(max(-1, min(1, x.z)))) * k, yaw=-math.degrees(math.atan2(x.y, x.x)) * k); rig.up()
            'toes' in r or toes(1.0)
        if r.get('toes'): toes(r['toes'])
        g_ = r.get('gait', 0.0)                                                     # a run along a path: the shoe that carries the weight holds its spot, then lets go
        if flow and (g_ or st.get('grip')):
            rig.up(); M3 = arm.matrix_world.to_3x3().inverted(); Z = {sd: arm.matrix_world @ arm.pose.bones[f'foot_{sd}'].matrix.translation for sd in 'lr'}; G_ = st.setdefault('grip', {}); m = min(q.z for q in Z.values())
            for sd in 'lr':
                e = G_.setdefault(sd, [None, Vector((0, 0, 0))]); q = Z[sd]
                if g_ and q.z < m + .012 and not r.get('lift'):
                    e[0] = e[0] or q + e[1]; d = e[0] - q; d.z = 0
                    if d.length > .11: e[0], d = None, e[1] * .6
                else: e[0], d = None, e[1] * .6
                e[1] = d.copy()
                if d.length > 1e-4: v = M3 @ d; rig.lift(arm, sd, (v.x, v.y, 0))
        for a, z in lock:
            if a <= f <= z:
                for sd in 'lr':
                    q = arm.matrix_world @ arm.pose.bones[f'foot_{sd}'].matrix.translation
                    d = arm.matrix_world.to_3x3().inverted() @ (st.setdefault((a, sd), q.copy()) - q); d.length > 1e-5 and rig.lift(arm, sd, (d.x, d.y, 0))
        if r.get('prone'):                                                         # face down: level across the shoulders, insteps flat
            e = r['prone']; x = rig.frame(arm, 'spine_02').col[0]; T(roll=math.degrees(math.asin(max(-1, min(1, x.z)))) * e); [rig.turn(arm, f'foot_{sd}', pitch=58 * e * (1 - r.get('kneel', 0))) for sd in 'lr']
        if r.get('seat') and r['seat'][0] > r['seat'][1]:                          # seat = (frame of the sitting down, first, last, acts.seat(...)): run the frame backwards to stand up again
            import acts
            zs = low(False); w = min(1.0, (r['seat'][0] - r['seat'][1]) / 6); arm.location.z += (r.get('air', 0.0) - zs) * (1 - w) + (r['ground'] - arm.location.z) * w; rig.up(); acts.sit_down(arm, *r['seat'], arms=False); rig.up(); raw[f] = 0.0
            for sd, q in (r['hands'](b, r['ground']) if r.get('hands') else {}).items(): q and rig.arm_to(arm, sd, q)
            rig.up(); return None
        own = bool(r.get('hands')); rig.up(); z_ = low(not own and not r.get('noarm')); raw[f] = z_ - arm.location.z; arm.location.z += r.get('air', 0.0) - z_; rig.up()
        if own:                                                                    # hands(b, floor height in the actor's space) -> arms, aimed after the body has come to rest
            for sd, q in r['hands'](b, -arm.location.z / arm.scale.z).items(): q and rig.arm_to(arm, sd, q)
            rig.up()
        for sd, (q, w) in (r.get('grab') or {}).items():                           # grab = {side: (arm spec, share 0..1)}: from wherever the hand is to a place that only exists now (own shin, the floor)
            if w <= 0: continue
            if callable(q): q = q(b, (r['ground'] - arm.location.z) / arm.scale.z)
            pb = arm.pose.bones[f'hand_{sd}']; q0 = pb.matrix.to_quaternion(); F = rig.frame(arm, f'hand_{sd}'); h0 = F @ (arm.data.bones[f'hand_{sd}'].head_local + Vector(((1 if sd == 'l' else -1) * arm['fist'], 0, 0))); t = rig.target(arm, q); rig.arm_to(arm, sd, dict({k: v for k, v in q.items() if k not in ('p', 'mix')}, p=(None, tuple(h0.lerp(t, w))), stiff=True)); q1 = pb.matrix.to_quaternion(); q1 = -q1 if q0.dot(q1) < 0 else q1; pb.matrix = Matrix.LocRotScale(pb.matrix.translation, q0.slerp(q1, w), pb.matrix.to_scale()); rig.up(); flow and flow.q.pop(sd, None)
        return None
    def hook_(f, b):
        x = hook(f, b); airs[f] = G(f).get('lift', G(f).get('air', 0.0)); rig.up(); flow and flow.after(rig); return x
    lean = lambda f: 0.0; rig.perform(arm, clips, 0, n, 'Idle_Loop', '_free', face_dir=fd, plan=dict(keep=K, path=P, lean=lean, cue=-30), hook=hook_)
    if flight:
        a, z = flight; m = min(raw[f] for f in range(a, z + 1)); fc = next(c_ for c_ in arm.animation_data.action.fcurves if c_.data_path == 'location' and c_.array_index == 2) if hasattr(arm.animation_data.action, 'fcurves') else None
        for f in range(a, z + 1): bpy.context.scene.frame_set(f); arm.location.z += (raw[f] - m) * W(z + 1 - f, 0, 4); arm.keyframe_insert('location', index=2, frame=f)
    if flow: fluid.FLOW.pop(arm.name, None); fluid.scale(arm, n, airs, raw, hits); fluid.breathe(arm, flow, n, t0)


def walked(arm, clips, a, z, start, mark, clip='Walk_Loop'):
    """Straight line at the speed of the feet: -> (function frame -> (x, y), yaw). It ends on `mark` at frame z."""
    v = rig.stride(arm, clips, clip); d = Vector((mark[0] - start[0], mark[1] - start[1])).normalized(); return (lambda f: (mark[0] - d.x * v * (z - min(max(f, a - 40), z)), mark[1] - d.y * v * (z - min(max(f, a - 40), z)))), math.degrees(math.atan2(d.x, -d.y))


def hand(arm, sd, f): bpy.context.scene.frame_set(f); return arm.matrix_world @ arm.pose.bones[f'hand_{sd}'].matrix @ arm.data.bones[f'hand_{sd}'].matrix_local.inverted() @ (arm.data.bones[f'hand_{sd}'].head_local + Vector(((1 if sd == 'l' else -1) * arm['fist'], 0, 0)))


def crown(arm, f): bpy.context.scene.frame_set(f); M = arm.matrix_world @ rig.frame(arm, 'Head'); return M


def keyed(o, n, at, f0=0):
    """at(f) -> matrix; hidden while it returns None."""
    o.rotation_mode = 'QUATERNION'; q0 = None
    for f in range(f0, n + 1):
        M = at(f); o.hide_render = M is None; o.keyframe_insert('hide_render', frame=f)
        if M is None: continue
        l, q, s = M.decompose(); q = -q if q0 is not None and q0.dot(q) < 0 else q; q0 = q; o.location, o.rotation_quaternion, o.scale = l, q, s; [o.keyframe_insert(k, frame=f) for k in ('location', 'rotation_quaternion', 'scale')]


def rod(p, q, r):
    """Matrix that stretches a unit cylinder (z 0..1, radius 1) from p to q."""
    d = q - p; return Matrix.Translation(p) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4() @ Matrix.Diagonal((r, r, max(.001, d.length), 1))


def vase(at):
    b = kit.Batch('vase'); w = surf(0xf2efe8, .6); b.box((at[0], at[1], .36), (.40, .40, .72), w, .02); b.box((at[0], at[1], .74), (.48, .48, .05), w, .012); b.box((at[0], at[1], .03), (.48, .48, .06), w, .012); b.done()
    b = kit.Batch('vase_pot'); g = surf(0x2a7de1, .15, coat=1.0); b.smooth_lathe((0, 0, 0), [(0, 0), (.075, 0), (.135, .10), (.14, .17), (.08, .27), (.055, .31), (.085, .355), (.075, .35), (.045, .31), (0, .30)], g, 36); b.lathe((0, 0, 0), [(.1405, .125), (.1445, .155)], surf(0xffd23e, .2, coat=.8), 36, caps=False); o = b.done((at[0], at[1], .766)); return o


def palms(b, z, fist=()):
    """Lying face down: both palms flat on the floor beside the head, elbows up and out."""
    return {sd: dict(p=(None, (sg * (b.TW * .5 + b.AL * .42), -(b.top - b.L) - b.AL * .30, z + (.05 if sd not in fist else .10))), pole=(sg, .4, 1.6), thumb=(-sg, 0, 0), hand=(sg * -.12, -1, -.22), shape='flat' if sd not in fist else 'fist') for sd, sg in (('l', 1), ('r', -1))}


# ------------------------------------------------------------------ the ten
@scene(120, (.93, .55, .45))
def cris(c):
    """Runs in, jumps with a full turn, lands wide, arms down: 'Siiiiu!'. The vase cannot take it."""
    a = c.a; go, yw = walked(a, c.clips, 0, 40, (3.2, 2.2), (.55, .35), 'Sprint_Loop'); T0, T1 = 42, 62
    def route(f):
        x, y = go(min(f, T0)); u = min(1, max(0, (f - T0) / (T1 - T0))); x += (-.10 - x) * u if f > T0 else 0; y += (0 - y) * u if f > T0 else 0; k = u * u * (3 - 2 * u); return dict(x=x, y=y, yaw=yw + (6 - 360 - yw) * k, air=.78 * 4 * u * (1 - u), stance=.115 * W(f, 52, 61), sink=.10 * W(f, 61, 65) * (1 - .55 * W(f, 66, 76)))
    def spec(b, f):
        if f < 40: return dict(emo='happy', head=(4, 0, 0))
        u, d, k = W(f, 41, 48), W(f, 58, 64), W(f, 92, 98); up_ = lambda sg: ('spine_02', (sg * (b.TW / 2 + b.AL * .10), -.10, b.top + b.AL * .80)); dn = lambda sg: ('spine_02', (sg * (b.TW / 2 + b.AL * .50), .10, b.L + b.TH * .10)); m = .5 * W(f, 100, 106)
        A = lambda sg: dict(mix=(rig.rest_arm(b, sg), up_(sg), u), pole=(sg, .3, -.2), thumb=(0, -1, .2)) if d < .03 else dict(mix=(up_(sg), dn(sg), d), pole=(sg, .4, .1), thumb=(0, -1, .2) if d > .5 else (-sg, 0, .2), hand=(sg * .55, .1, -.85) if d > .5 else None, shape='flat')
        yaw = 42 * k * (1 - W(f, 106, 112)) - 20 * W(f, 108, 114); return dict(r=A(-1), l=A(1), head=(-10 * d * (1 - k), yaw, 0), spine=(-9 * d * (1 - .6 * k), .2 * yaw), emo='shocked' if f < 58 else 'smug' if f < 90 else 'panic' if f < 108 else 'suspicious', vis='I' if 62 <= f < 74 else 'U' if 74 <= f < 86 else 'O' if f > 110 else None)
    free(a, c.clips, c.n, [(0, 'Sprint_Loop', 1, 0, 0), (40, 'Jump_Loop', 1, 0, 5), (59, 'Idle_Loop', .6, 0, 5)], route, spec, [(62, c.n)], c.fd, flight=(0, 41))
    v = vase((1.72, -.45)); c.fit += [(v, 40, 85)]; keyed(v, c.n, lambda f: None if f >= 86 else Matrix.Translation((1.72 + .008 * math.sin(f * 2.6) * (f > 64), -.45, .766)) @ Matrix.Rotation(rad(2.4 * math.sin(f * 2.2)) * (f > 64), 4, 'Y'))
    fx.dust((-.1, 0, 0), 62, .55); [fx.scatter((1.72, -.45, .95), 86, c.n, k, (0x2a7de1, 0x2a7de1, 0xffd23e, 0x1b5fb0), n, z, 2.1, 2.3, seed=q, direction=(.3, -1), spread=1.5) for k, n, z, q in (('chunk', 20, .040, 21), ('chip', 16, .058, 22))]
    c.cam([(0, (.4, -7.4, 1.25), (.5, 0, 1.0)), (40, (.3, -7.0, 1.0), (.35, 0, 1.15)), (64, (.35, -6.2, .95), (.35, 0, .98)), (84, (.5, -5.9, 1.05), (.55, 0, 1.0)), (120, (.5, -5.7, 1.1), (.6, 0, .98))])


@scene(116, (.55, .74, .92))
def leo(c):
    """Eyes half shut, he strolls past the marker, who spins twice and sits down on the grass."""
    a = c.a; pl = rig.entrance(a, c.clips, 0, c.n, (3.4, .1), (-1.45, -.60), 14, 84, 'Walk_Loop', speed=.062); pl['cue'] = -30; o = next(q for q in stars.parts(a) if q['fx'] == 'ball')
    def spec(b, f): k = W(f, 84, 92); y = W(f, 94, 99) * (1 - W(f, 110, 115)); return dict(emo='tired' if f < 104 else 'smug', head=(12 * (1 - k) - 6 * y, 26 * k * (1 - .4 * y), 0), vis='O' if 96 < f < 108 else None, spine=(3, 4 * math.sin(f * .39) * (1 - k)), fx=dict(ball=(.10 + .10 * math.sin(f * .39) * (1 - k) - .04 * k, -.16 - .05 * abs(math.sin(f * .39)) * (1 - k), 0)))
    rig.TICS['_free'] = lambda b, t: spec(b, t * FPS - 30); rig.perform(a, c.clips, 0, c.n, 'Idle_Loop', '_free', face_dir=c.fd, plan=pl)
    m = c.extra('rival'); q = pl['path'](33); d_ = Vector((math.sin(rad(q[2])), -math.cos(rad(q[2])))); M0 = (q[0] + .30, q[1] + 1.02); F0 = math.degrees(math.atan2(pl['path'](6)[0] - M0[0], -(pl['path'](6)[1] - M0[1])))
    def route(f): u = min(1, max(0, (f - 32) / 36)); u = u * u * (3 - 2 * u); t = min(1, max(0, (f - 68) / 11)) ** 2; k = 40 - F0; k = k + 720 if k < 0 else k + 360; return dict(x=M0[0], y=M0[1] + .30 * t, yaw=F0 + k * u, roll=7 * math.sin(f * .55) * u * (1 - t), pitch=-8 * u * (1 - t) - 88 * t, air=.07 * math.sin(math.pi * min(1, max(0, (f - 79) / 6))), sink=.16 * (1 - W(f, 30, 36)))
    def sp2(b, f):
        k = W(f, 31, 38); A = lambda sg: dict(mix=(b.side(sg, .40, b.AL * .42, -.20), b.side(sg, .92, b.AL * .70, -.05 + .10 * W(f, 72, 80)), k), pole=(sg, .4, -.3), thumb=UP if k < .5 else FWD); return dict(r=A(-1), l=A(1), emo='angry' if f < 34 else 'shocked' if f < 78 else 'tired', head=(14 * W(f, 90, 98), 12 * math.sin(f * .3) * W(f, 88, 94), 0), blink=1.0 if 80 <= f < 86 else 0)
    free(m, c.clips, c.n, [(0, 'Idle_Loop', 1.2, 0, 0)], route, sp2, [(1, 31)], c.fd); fx.dust((M0[0], M0[1] + .6, 0), 79, .6)
    c.cam([(0, (.6, -6.6, 1.2), (.9, 0, .75)), (40, (.4, -6.2, 1.15), (.4, 0, .75)), (84, (-.1, -5.6, 1.05), (-.25, 0, .72)), (116, (-.2, -5.2, 1.0), (-.35, 0, .72))])


@scene(132, (.95, .82, .38))
def ney(c):
    """A leaf lands on his shoulder. He goes down, rolls and rolls, then lifts his head to see who is watching."""
    a = c.a; go, yw = walked(a, c.clips, 0, 32, (-2.6, .9), (-1.35, .15)); per = 1.55; X0 = -1.35
    def route(f):
        x, y = go(min(f, 32)); d = W(f, 44, 54); s = min(1, max(0, (f - 52) / 40)); s = s * (2 - s) if s < 1 else 1.0; return dict(x=x + per * 2 * s, y=y - .30 * d, yaw=yw * (1 - W(f, 30, 40)), pitch=90 * d, prone=d * W(f, 84, 92), hands=(lambda b, z: palms(b, z)) if f >= 94 else None, spin=-720 * s, air=.24 * math.sin(math.pi * min(1, max(0, (f - 44) / 11))))
    def spec(b, f):
        l = W(f, 38, 43); d = W(f, 46, 54); pk = W(f, 104, 110) * (1 - W(f, 122, 126)); F = lambda sg: ('spine_02', (sg * b.TW * .20, b.f - .06, b.L + b.TH * .80))
        if d < .02: return dict(emo='happy' if f < 38 else 'shocked', head=(0, 30 * l, -8 * l), r=dict(mix=(rig.rest_arm(b, -1), b.front(.30, .72, .06), l), pole=(-1, .2, -.5), thumb=UP), l=dict(mix=(rig.rest_arm(b, 1), b.side(1, .9, .30, -.1), l), pole=(1, .3, -.3), thumb=UP), vis='O' if f > 40 else None)
        e = W(f, 96, 103); A = lambda sg: dict(mix=(F(sg), ('spine_02', (sg * b.TW * .80, b.f - .02, b.top + b.AL * .02)), e), pole=(sg, .5, -.2), thumb=(0, 0, 1) if e < .5 else (-sg, 0, 0), hand=None if e < .5 else (-sg * .35, 0, .94), shape='flat'); r_, l_ = A(-1), A(1); return dict(r=r_, l=l_, head=(-46 * e, 16 * pk, 8 * pk), spine=(-20 * e, 0), emo='sad' if pk < .5 else 'suspicious', vis='A' if f < 100 and f % 14 < 8 else None, look=(.7, 0) if pk > .5 else None)
    free(a, c.clips, c.n, [(0, 'Walk_Loop', 1, 0, 0), (30, 'Idle_Loop', 1, 0, 8)], route, spec, (), c.fd, walk=43)
    b = kit.Batch('leaf'); g = surf(0x6fae3a, .6); b.prism([(0, -.06), (.026, -.02), (.022, .03), (0, .062), (-.022, .03), (-.026, -.02)], -.002, .002, g); b.bar((0, -.06, 0), (0, -.09, 0), .0025, g, 6); o = b.done(coll='fx'); B = rig.prepare(a)
    def leaf(f):
        s = (crown_at(a, min(f, 40))) @ Vector((B.TW * .40, -.02, B.top + .02)); u = min(1, f / 40)
        if f <= 40: p = Vector((s.x + .25 * math.sin(f * .22) * (1 - u), s.y - .1, s.z + 1.5 * (1 - u))); return Matrix.Translation(p) @ Matrix.Rotation(.7 * math.sin(f * .22) * (1 - u), 4, 'Y') @ Matrix.Rotation(f * .05, 4, 'Z')
        t = (f - 40) / 24; z = max(.006, s.z - .55 * t); return Matrix.Translation((s.x - .22 * math.sin(t * 3) - .2 * min(t, 2), s.y - .35 * min(t, 2), z)) @ Matrix.Rotation(.6 * math.sin(t * 3.4) * (z > .01), 4, 'Y')
    keyed(o, c.n, leaf); fx.dust((X0, -.4, 0), 55, .4); [fx.dust((X0 + .5 + .75 * i, -.3, 0), 60 + 9 * i, .25, seed=5 + i) for i in range(3)]
    c.cam([(0, (-1.2, -6.4, 1.5), (-1.3, 0, .9)), (44, (-1.0, -6.0, 1.7), (-1.0, 0, .8)), (92, (1.5, -5.4, 1.75), (1.5, -.3, .45)), (106, (1.6, -4.5, 1.15), (1.65, -.6, .45)), (132, (1.65, -4.2, 1.05), (1.7, -.6, .45))])


def crown_at(arm, f): bpy.context.scene.frame_set(f); return arm.matrix_world @ rig.frame(arm, 'spine_02')


@scene(126, (.62, .66, .74))
def ferro(c):
    """Hero pose... 'plim': the door opens, a jet of popcorn lifts him, runs out in the air, and he lands as if that had been the landing."""
    a = c.a; T0, T1, T2 = 40, 88, 97; H = .95
    def z(f): return 0 if f < T0 else H * W(f, T0, T0 + 20) + .05 * math.sin((f - T0) * .5) * W(f, T0 + 12, T0 + 20) if f < T1 else max(0.0, H * (1 - ((f - T1) / (T2 - T1)) ** 2)) if f < T2 else 0.0
    def route(f): r = W(f, T0, T0 + 8) * (1 - W(f, T1, T1 + 6)); return dict(x=.10 * math.sin((f - T0) * .21) * r, y=0, yaw=12, air=z(f), pitch=5 * math.sin((f - T0) * .33) * r - 5 * r, roll=8 * math.sin((f - T0) * .27) * r, stance=.05, sink=.05 * W(f, 30, 36) * (1 - W(f, 40, 44)) + .20 * W(f, T2, T2 + 3) * (1 - W(f, T2 + 8, T2 + 20)))
    def spec(b, f):
        p = W(f, 4, 12); j = W(f, T0 - 2, T0 + 4) * (1 - W(f, T1, T1 + 4)); q = W(f, T1 - 2, T1 + 3) * (1 - W(f, T2 + 10, T2 + 18)); w = .06 * math.sin(f * .8) * j; e = W(f, T2 + 12, T2 + 20)
        def A(sg):
            jet = ('spine_02', (sg * (b.TW / 2 + b.AL * (.56 + .1 * j)), -.04 + w * sg, b.L + b.TH * (.18 + .15 * j))); fl = ('spine_02', (sg * (b.TW / 2 + b.AL * .62), -.10, b.top + b.AL * (.25 + .15 * math.sin(f * 1.5 + sg)))); hip = b.side(sg, .10, .13, -.06)
            m = lambda k: jet if k < .5 else fl
            return dict(mix=(rig.rest_arm(b, sg), jet, p) if q < .01 and e < .01 else (jet, fl, q) if e < .01 else (fl if q > .5 else rig.rest_arm(b, sg), hip, e), pole=(sg, .6, .1), thumb=(-sg * .2, -1, 0) if q < .5 and e < .5 else (-sg, 0, 0) if e < .5 else FWD, hand=(sg * .92, -.1, .22) if q < .5 and e < .5 else (sg * .3, 0, 1) if e < .5 else None, shape='open' if q > .5 else 'fist' if e > .4 else 'flat')
        return dict(r=A(-1), l=A(1), head=(-5 + 26 * W(f, 22, 27) * (1 - W(f, 34, 40)) + 18 * W(f, T1, T1 + 4) * (1 - W(f, T2, T2 + 8)), 0, 0), spine=(-4 + 14 * W(f, T2, T2 + 3) * (1 - W(f, T2 + 8, T2 + 18)), 0), emo='smug' if f < 22 else 'suspicious' if f < 34 else 'shocked' if f < 48 else 'happy' if f < T1 - 2 else 'panic' if f < T2 + 5 else 'neutral' if f < T2 + 14 else 'smug', fx=dict(door=W(f, 20, 25)))
    free(a, c.clips, c.n, [(0, 'Idle_Loop', .5, 0, 0), (40, 'Jump_Loop', .7, 0, 8), (94, 'Idle_Loop', .5, 0, 5)], route, spec, [(1, 40), (T2, c.n)], c.fd)
    r = random.Random(3); O = [x for x in ([(f, 'l') for f in range(T0 - 3, T1 - 3, 2)] + [(f, 'r') for f in range(T0 - 2, T1 - 5, 2)] + [(f, 'd') for f in range(24, T1 - 6, 2)])]; cols = (0xfff6da, 0xffeeb8, 0xffe089); sc = bpy.context.scene
    pts = {}
    for f in range(20, T1 + 1): pts[f] = (hand(a, 'l', f), hand(a, 'r', f), a.matrix_world @ rig.frame(a, 'spine_02') @ Vector((-.10, rig.prepare(a).f - .16, rig.prepare(a).L + rig.prepare(a).TH * .70)))
    for i, (f, w) in enumerate(O):
        p = pts[max(20, f)]['lrd'.index(w)]
        if w == 'd': fx.scatter(p, f, c.n, 'pop', cols, 3 if f > T0 else 2, .034, 2.1, 1.0, seed=100 + i, direction=(-.15, -1), spread=.5)
        else: fx.scatter(p - Vector((0, 0, .08)), f, c.n, 'pop', cols, 4, .036, .75, -3.4, seed=300 + i, bounce=.42)
    fx.dust((0, 0, 0), T0, .8); fx.dust((0, 0, 0), T2, .7, seed=9)
    c.cam([(0, (-.5, -5.6, 1.15), (0, 0, 1.15)), (18, (-.5, -5.2, 1.2), (0, 0, 1.2)), (40, (-.4, -6.6, 1.0), (0, 0, 1.15)), (62, (-.2, -7.4, .9), (0, 0, 1.55)), (88, (0, -7.2, .9), (0, 0, 1.5)), (100, (.1, -6.6, .95), (0, 0, 1.05)), (126, (.1, -5.8, 1.05), (0, 0, 1.12))])


@scene(124, (.88, .52, .58))
def aranha(c):
    """The gum sticks to the ceiling, he swings, it stretches... and stretches... until he is standing. Then it comes back."""
    a = c.a; A = Vector((0, .05, 4.1)); T0, T1 = 26, 84
    def sw(f): u = max(0, f - T0) / FPS; k = W(f, T0, T0 + 6) * (1 - W(f, T1 - 12, T1)); return .95 * math.sin(u * 4.4) * k
    def route(f): k = min(1, max(0, (f - T0) / (T1 - T0))); s = sw(f); air = (.62 * W(f, T0 - 4, T0 + 5) + .17 * abs(s)) * (1 - k ** 1.5); return dict(x=s, y=0, yaw=-10 + 14 * s, roll=16 * s * (1 - .5 * k), air=max(0, air) if f < T1 else 0, sink=.05 * W(f, 18, 22) * (1 - W(f, 22, 25)) + .06 * W(f, T1 - 2, T1 + 3) * (1 - W(f, T1 + 6, T1 + 14)))
    def spec(b, f):
        up_ = W(f, 6, 13); dn = W(f, 98, 103); y = W(f, 88, 94); top = ('spine_02', (-(b.TW / 2 - .03), b.f * .3 - .06, b.top + b.AL * .80)); r = dict(mix=(b.front(-.40, .50, .22), top, up_ * (1 - dn)), pole=(-1, .3, -.1), thumb=(0, -1, .2)); l = dict(mix=(rig.rest_arm(b, 1), b.side(1, .95, b.AL * .55, -.08), W(f, T0, T0 + 6) * (1 - W(f, T1 - 6, T1 + 4))), pole=(1, .3, -.3), thumb=UP)
        if f > 101: j = .012 * math.sin(f * 1.9); l = dict(mix=(rig.rest_arm(b, 1), b.face(.60, .30, .06), W(f, 102, 108)), pole=(1, .2, -.3), thumb=UP, hand=(-.8, -.3, .4), shape='claw')
        return dict(r=r, l=l, head=(-22 * W(f, 4, 12) * (1 - W(f, 20, 26)) - 26 * y * (1 - dn) + 6 * dn, 7 * math.sin(f * 1.3) * W(f, 108, 112), 0), spine=(0, 0), emo='happy' if f < 58 else 'suspicious' if f < T1 else 'neutral' if f < 90 else 'shocked' if f < 100 else 'panic' if f < 114 else 'tired')
    free(a, c.clips, c.n, [(0, 'Idle_Loop', 1, 0, 0), (T0 - 3, 'Jump_Loop', 1, 0, 6), (T1 - 4, 'Idle_Loop', 1, 0, 6)], route, spec, [(1, T0 - 5), (T1 + 1, c.n)], c.fd)
    for o in list(a.children):
        if o.get('kind') and 'gumhand' in o['kind']: o.hide_render = True
    pk = surf(stars.PINK, .16, coat=.8); soft_ = surf(0xf2689a, .55, coat=.15); NS = 8; C = []; Hd = {f: hand(a, 'r', f) for f in range(c.n + 1)}; B = rig.prepare(a); Cr = {f: crown(a, f) for f in range(c.n + 1)}
    for i in range(NS): b = kit.Batch(f'gumcord{i}'); b.cyl((0, 0, .5), 1, 1, pk, 16); b.ball((0, 0, 0), 1.0, pk, 14, 8, .02); C.append(b.done(coll='fx'))
    def ends(f):
        h = Hd[f]; u = min(1, max(0, (f - 13) / 6)); tip = h.lerp(A, u)
        if f >= 92: v = (f - 92) / 24; q = Cr[f] @ Vector((0, 0, B.crown)); w = W(f, 92, 102); tip = Vector((h.x + (q.x - h.x) * w, h.y + (q.y - h.y) * w, max(q.z, A.z - 9.8 * v * v * .5 - 2.0 * v)))
        return h, tip
    def seg(f, i):
        if f < 13: return None
        h, t = ends(f); d = (t - h).length
        if d < .06: return None
        r = .034 * min(1.0, math.sqrt(1.9 / max(d, .5))); k = W(f, 92, 101); sl = max(0.0, 1.5 - d) * .5 * k; m = h.lerp(t, .5) + Vector((-.42 * k * min(1, d), -.12 * k, .10 * k - sl)); g = lambda u: h * (1 - u) ** 2 + m * 2 * u * (1 - u) + t * u * u; return rod(g(i / NS), g((i + 1.02) / NS), r)
    for i, o in enumerate(C): keyed(o, c.n, lambda f, i=i: seg(f, i))
    def blob(nm, at): b = kit.Batch(nm); b.ball((0, 0, 0), 1, soft_ if nm[3:6] in ('hat', 'dri') else pk, 24, 16); o = b.done(coll='fx'); keyed(o, c.n, at); return o
    land = next(f for f in range(93, c.n) if ends(f)[1].z <= (Cr[f] @ Vector((0, 0, B.crown))).z + .1)
    blob('gumfist', lambda f: Matrix.Translation(Hd[f]) @ Matrix.Diagonal((.058, .058, .050, 1))); blob('gumtop', lambda f: Matrix.Translation(ends(f)[1]) @ Matrix.Diagonal((.13, .13, .030, 1) if 18 < f < 92 else (.05, .05, .05, 1)) if 13 <= f < land else None)
    blob('gumhat', lambda f: None if f < land else Cr[f] @ Matrix.Translation((0, -.01, B.crown - .012)) @ Matrix.Diagonal((B.hx * (.72 + .30 * W(f, land, land + 5)), B.hx * (.72 + .30 * W(f, land, land + 5)), .13 - .045 * W(f, land, land + 5), 1)))
    for i, (x, L) in enumerate(((-.62, .5), (-.2, .78), (.25, .42), (.66, .62))): blob(f'gumdrip{i}', lambda f, x=x, L=L: None if f < land + 2 else Cr[f] @ Matrix.Translation((x * B.hx, B.fy - .008, B.crown - .10 * L * 1.6 * W(f, land, land + 14))) @ Matrix.Diagonal((.026, .014, .10 * L * 1.6 * W(f, land, land + 14) + .01, 1)))
    c.cam([(0, (.2, -5.0, 1.0), (0, 0, .95)), (18, (.2, -6.2, 1.1), (0, 0, 1.35)), (60, (.1, -6.4, 1.1), (0, 0, 1.30)), (88, (0, -5.4, 1.05), (0, 0, 1.10)), (124, (0, -4.3, 1.05), (0, 0, .98))], tight=(4,))


@scene(132, (.40, .44, .58))
def morcego(c):
    """The entrance, the cape, the voice, one step... on the cape. He says that was the plan."""
    a = c.a; go, yw = walked(a, c.clips, 0, 34, (1.6, 2.6), (.15, .7)); v = rig.stride(a, c.clips, 'Walk_Loop')
    def route(f): x, y = go(min(f, 34)); d = W(f, 70, 84); d = d * d; k = W(f, 34, 44); return dict(x=x, y=y - .62 * W(f, 64, 82), yaw=yw * (1 - k) + 4 * k, pitch=90 * d, prone=W(f, 76, 84), hands=(lambda b, z: palms(b, z, 'r')) if f >= 83 else None, air=.10 * math.sin(math.pi * min(1, max(0, (f - 74) / 10))))
    def spec(b, f):
        q = W(f, 40, 47) * (1 - W(f, 60, 64)); fl = W(f, 66, 74); lie = W(f, 82, 86); rs = W(f, 100, 108); ar = b.AL
        l = dict(mix=(rig.rest_arm(b, 1), b.face(.18, -.30, .24), q), pole=(1, .1, .1), thumb=(0, .1, 1), hand=(-.96, -.25, .1)) if f < 64 else dict(mix=(rig.rest_arm(b, 1), ('spine_02', (b.TW * .86, b.f - ar * .42 * (1 - lie) , b.top + ar * (.42 - .34 * lie))), fl), pole=(1, .5, -.1), thumb=(-1, 0, 0), shape='flat')
        r = dict(mix=(b.front(-.62, .62, .26), ('spine_02', (-b.TW * .88, b.f - ar * .30 * (1 - lie) - .02 * lie, b.top + ar * (.50 - .42 * lie))), fl), pole=(-1, .5, -.2), thumb=UP if fl < .5 else (.3, 0, 1))
        return dict(r=r, l=l, head=(9 * q - 48 * rs, 0, 0), spine=(2 - 16 * rs, 14 * W(f, 40, 46) * (1 - W(f, 56, 62)) if f < 64 else 0), emo='angry' if f < 66 else 'shocked' if f < 88 else 'neutral' if f < 100 else 'smug', vis='A' if 50 < f < 58 and f % 6 < 3 else 'O' if 68 < f < 82 else ('M', 'E', 'A', 'rest')[int(f / 3) % 4] if 112 < f < 126 else None, blink=1.0 if 90 < f < 100 else 0)
    free(a, c.clips, c.n, [(0, 'Walk_Loop', 1, 0, 0), (32, 'Idle_Loop', .5, 0, 8), (62, 'mx:trip', 1, 4, 5), (80, 'Idle_Loop', .3, 0, 10)], route, spec, (), c.fd, walk=73); fx.dust((.1, -.9, 0), 85, .9)
    c.cam([(0, (.2, -5.6, .85), (.35, 0, 1.15)), (40, (.1, -4.9, .8), (.1, 0, 1.15)), (62, (.0, -4.7, .9), (.05, 0, 1.12)), (84, (.1, -5.4, 1.1), (.1, -.6, .55)), (104, (.1, -4.9, .9), (.1, -.9, .42)), (132, (.1, -4.5, .8), (.1, -.9, .42))])


@scene(126, (.62, .82, .50))
def verde(c):
    """All that rage, both fists up... and two gentle pats, because the floor has done nothing wrong."""
    a = c.a
    def low(f): return W(f, 32, 46) * (1 - W(f, 104, 116))
    def route(f): return dict(x=0, y=0, yaw=-8, kneel=low(f), sink=.06 * W(f, 6, 12) * (1 - W(f, 14, 20)), stance=.05, hands=(lambda b, z0: H(b, z0, f)) if low(f) > .02 else None)
    def H(b, z0, f):
        g = low(f)
        pat = .07 * abs(math.sin((f - 50) * .36)) * W(f, 49, 52) * (1 - W(f, 72, 76)); st = .07 * math.sin((f - 78) * .30) * W(f, 78, 82) * (1 - W(f, 98, 102)); z = z0 + .075 + pat; out = {}
        for sd, sg in (('l', 1), ('r', -1)):
            low_ = Vector((sg * .70 + (st if sg > 0 else 0), b.f - .42, z)); hi = rig.frame(a, 'spine_02') @ Vector((sg * b.TW * .46, -b.TD * .32, b.top + b.AL * .52)); p = hi.lerp(low_, g); p.y -= 1.0 * g * (1 - g) * 2.2
            if f > 100: re = rig.frame(a, 'spine_02') @ Vector(b.front(sg * .55, .30, .25)[1]); p = re.lerp(low_, g); p.y -= .5 * g * (1 - g)
            out[sd] = dict(p=(None, tuple(p)), pole=(sg, .3, .1), thumb=(-sg, 0, .1) if g > .5 else UP, hand=(0, -.8, -.45) if g > .6 else None, shape='flat' if g > .5 else 'fist')
        return out
    def spec(b, f):
        u = W(f, 6, 16); A = lambda sg: dict(mix=(rig.rest_arm(b, sg), ('spine_02', (sg * b.TW * .46, -b.TD * .32, b.top + b.AL * .52)), u), pole=(sg, .3, -.3), thumb=UP, shape='fist' if low(f) < .5 else 'flat') if f < 60 else dict(mix=(rig.rest_arm(b, sg), b.front(sg * .55, .30, .25), 1 - W(f, 114, 124)), pole=(sg, .3, -.3), thumb=(-sg * .3, -.6, .6), shape='flat' if low(f) > .3 else 'relax'); g = low(f)
        return dict(r=A(-1), l=A(1), head=(-12 * u * (1 - g) - 42 * g, 26 * W(f, 104, 110), 5 * math.sin(f * .2) * g), spine=(-9 * u * (1 - g) + 58 * g, 0), emo='rage' if 4 < f < 34 else 'neutral' if f <= 4 else 'shocked' if f < 46 else 'sad' if f < 88 else 'happy', vis='A' if 12 < f < 32 else ('O', 'M', 'E', 'rest')[int(f / 3) % 4] if 80 < f < 98 else None, fx=dict(bird=.16 * W(f, 30, 33) * (1 - W(f, 35, 40)) + .05 * abs(math.sin(f * .5)) * (f > 106)))
    free(a, c.clips, c.n, [(0, 'Idle_Loop', .6, 0, 0)], route, spec, [(1, 30), (118, c.n)], c.fd); [fx.dust((q.x, q.y - .10, 0), f, .16, n=8, seed=f) for f, sd in ((59, 'r'), (59, 'l'), (68, 'r'), (68, 'l')) for q in [hand(a, sd, f)]]
    c.shake = lambda f: .012 * math.sin(f * 2.9) * W(f, 10, 14) * (1 - W(f, 28, 33))
    c.cam([(0, (.5, -7.6, 1.2), (0, 0, 1.30)), (28, (.5, -7.0, 1.0), (0, 0, 1.45)), (50, (.6, -6.4, 1.2), (0, -.2, 1.00)), (96, (.6, -5.8, 1.2), (0, -.2, .95)), (126, (.5, -6.4, 1.2), (0, 0, 1.18))])


@scene(124, (.62, .52, .78))
def bruxo(c):
    """A very long flourish, a spiral of sparks, and a rubber duck on his head. Exactly what he wanted."""
    import objects
    a = c.a
    def route(f): return dict(x=0, y=0, yaw=-10, sink=.05 * W(f, 40, 45) * (1 - W(f, 48, 54)) + .02 * W(f, 52, 55) * (1 - W(f, 56, 62)), stance=.02)
    def spec(b, f):
        w = W(f, 4, 10) * (1 - W(f, 38, 42)); g = f * .42; R_ = .26 * w * (1 - .55 * min(1, f / 42)); k = W(f, 42, 47) * (1 - W(f, 62, 74)); p = ('spine_02', (-b.TW * .55 + R_ * math.cos(g), b.f - .24 - .24 * k, b.L + b.TH * (.92 + .10 * k) + R_ * math.sin(g))); ad = W(f, 92, 98) * (1 - W(f, 112, 118))
        return dict(r=dict(p=p, pole=(-1, .3, -.4), thumb=(.3 * math.cos(g) * w - .45 * k, -.7 - .4 * k, .6 - .5 * k + .3 * math.sin(g) * w)), l=dict(mix=(b.side(1, .55, .26, -.12) if f < 60 else rig.rest_arm(b, 1), b.face(.42, .62, .03), ad) if f > 60 else (b.side(1, .55, .26, -.12), rig.rest_arm(b, 1), W(f, 50, 60)), pole=(1, .2, -.4), thumb=UP, hand=(-.4, -.45, .8) if ad > .4 else None, shape='point' if ad > .4 else 'relax'), head=(2 - 24 * W(f, 66, 71) * (1 - W(f, 80, 86)), 12 * math.cos(g) * w + 10 * W(f, 92, 98), 6 * math.sin(g) * w), spine=(3 * k, 9 * math.cos(g) * w), emo='happy' if f < 42 else 'angry' if f < 50 else 'suspicious' if f < 64 else 'shocked' if f < 84 else 'smug', vis='A' if 43 < f < 49 else None, look=(0, 1) if 66 < f < 82 else None)
    free(a, c.clips, c.n, [(0, 'Idle_Loop', .8, 0, 0)], route, spec, [(1, c.n)], c.fd); B = rig.prepare(a); r = random.Random(8); cols = (0xffd23f, 0xfff3c4, 0xb388eb)
    w_ = next(o for o in a.children if o.get('kind') and 'spellwand' in o['kind']); sc = bpy.context.scene; tip = {}
    for f in range(4, 56): sc.frame_set(f); tip[f] = w_.matrix_world @ Vector((0, 0, .335))
    for f in range(5, 47):
        for j in range(2):
            p = tip[f].lerp(tip[f - 1], j / 2); d = Vector((r.gauss(0, .03), r.gauss(0, .03), r.gauss(0, .03))); s = r.uniform(.010, .021); L = r.randint(14, 24); fx.bake(fx.spawn('glint' if j else 'ball', fx.lit(cols[(f + j) % 3], 7.0), 'spark'), f, c.n, lambda t, p=p, d=d, s=s, L=L: (p + d * t * 3 - Vector((0, 0, .10 * t * t)), s * 1.4 * max(.01, 1 - t * FPS / L), Vector((0, 0, 1)).rotation_difference(Vector((0, -1, .1))), 1), (f, f + L))
    Cr = {f: crown(a, f) for f in range(c.n + 1)}; top = Cr[52] @ Vector((0, 0, B.crown + .10)); fx.dust(top, 51, .30, 0xe9defa, n=18, seed=4, tag='puff'); fx.dust(top + Vector((0, 0, .06)), 52, .20, 0xffffff, n=12, seed=6, tag='puff'); fx.sparks(tuple(top), 51, .8)
    q = objects.OB['duck']; d = objects.make('duck', 'starduck', 2.1); d.name = 'starduck'; zz = min(v.co.z for v in d.data.vertices); sc.frame_set(52); hz = max((Cr[52].inverted() @ o.matrix_world @ Vector(v)).z for o in a.children if 'hair' in o.name for v in o.bound_box)
    def dk(f):
        if f < 52: return None
        pop = W(f, 52, 56); sq = .22 * math.exp(-(f - 56) / 5) * math.cos((f - 56) * .9) if f >= 56 else 0; qk = .18 * W(f, 60, 62) * (1 - W(f, 63, 66)) + .18 * W(f, 88, 90) * (1 - W(f, 91, 94)); return Cr[f] @ Matrix.Translation((0, 0, hz - .030)) @ Matrix.Rotation(rad(-8), 4, 'Z') @ Matrix.Diagonal((max(.01, pop * (1 + sq * .5 + qk * .6)), max(.01, pop * (1 + sq * .5 + qk * .6)), max(.01, pop * (1 - sq - qk)), 1)) @ Matrix.Translation((0, 0, -zz))
    keyed(d, c.n, dk); c.fit += [(d, 54, c.n)]
    c.cam([(0, (.3, -5.0, 1.05), (-.05, 0, 1.02)), (44, (.1, -4.4, 1.05), (-.05, 0, 1.10)), (70, (.1, -4.1, 1.1), (0, 0, 1.12)), (124, (.0, -3.6, 1.1), (0, 0, 1.12))], tight=(2, 3))


@scene(132, (.46, .46, .54))
def sombrio(c):
    """He walks at you, the saber lights up cell by cell, 89 %... and he freezes in mid-step until it is done."""
    a = c.a; v = rig.stride(a, c.clips, 'Walk_Loop'); Z0, Z1 = 62, 104
    def prog(f): return f if f < Z0 else Z0 if f < Z1 else Z0 + min(f - Z1, 14)
    def route(f): p = prog(f); s = v * (p - (p > 40) * 0); return dict(x=.55 - s * .20, y=1.9 - s * .98, yaw=-11.5)
    def spec(b, f):
        k = W(f, 14, 26); d = W(f, 112, 122); w = min(f, Z0) if f < Z1 else f; sb = rig.hold(f, (0, 0), (22, 0), (44, .72), (52, .72), (58, .89), (Z1 - 3, .89), (Z1, 1), (140, 1)); up_ = ('spine_02', (-b.TW * .66, b.f - .20, b.top + .02)); lo = b.side(-1, .10, .12, -.10)
        return dict(r=dict(mix=(lo, up_, k * (1 - d)), pole=(-1, .3, -.3), thumb=(-.25, -.25 - .5 * (1 - k * (1 - d)), 1)), l=dict(mix=(rig.rest_arm(b, 1), ('spine_02', (b.TW * .42, b.f - b.AL * .78, b.L + b.TH * .74)), W(f, 30, 40) * (1 - d)), pole=(1, .3, -.2), thumb=UP, hand=(-.05, -1, .12) if .2 < W(f, 30, 40) * (1 - d) else None, shape='point'), head=(5 + 10 * d, 24 * W(f, 114, 120), 0), spine=(4, 0), emo='angry' if f < Z0 else 'neutral' if f < Z1 else 'rage' if f < 112 else 'tired', blink=0.0, fx=dict(saber=sb))
    free(a, c.clips, c.n, [(0, 'Walk_Loop', lambda u: prog(u), 0, 0), (Z1 + 12, 'Idle_Loop', .6, 0, 6)], route, spec, (), c.fd, walk=c.n); B = rig.prepare(a); Cr = {f: crown(a, f) for f in range(c.n + 1)}
    for i in range(8):                                                             # the little wheel everybody hates
        g = kit.Batch(f'wheel{i}'); g.ball((0, 0, 0), .028, surf(0xffffff, .3, emit=5.0), 16, 10); o = g.done(coll='fx')
        def dot(f, i=i):
            if not Z0 + 3 <= f < Z1: return None
            q = (i - f / 3.0) % 8 / 8; t = math.pi / 4 * i; s = (.35 + .95 * q) * W(f, Z0 + 2, Z0 + 6); return Matrix.Translation(Cr[Z0 + 2] @ Vector((.15 * math.sin(t), -.02, B.crown + .34 + .15 * math.cos(t)))) @ Matrix.Diagonal((s, s, s, 1))
        keyed(o, c.n, dot); c.fit += [(o, Z0 + 4, Z1 - 1)]
    c.cam([(0, (-.3, -5.4, .75), (.3, 0, 1.15)), (58, (-.3, -5.2, .75), (.15, 0, 1.25)), (100, (-.25, -4.7, .85), (.12, 0, 1.30)), (132, (-.2, -4.7, .95), (.1, 0, 1.12))], tight=(3,))


@scene(132, (.95, .66, .36))
def kaka(c):
    """Three mouthfuls, then the aura, the floor shakes, stones float... and everything stops, because the bowl is empty."""
    a = c.a; T0, T1 = 42, 94
    def on(f): return W(f, T0, T0 + 8) * (1 - W(f, T1, T1 + 5))
    def route(f): k = on(f); return dict(x=.004 * math.sin(f * 2.7) * k, y=0, yaw=-10, sink=.14 * k + .02 * W(f, T1 + 6, T1 + 14), stance=.10 * W(f, T0 - 6, T0))
    def spec(b, f):
        e = rig.hold(f, (0, 0), (5, 1), (10, 0), (16, 1), (21, 0), (27, 1), (33, 0)); k = on(f); j = .012 * math.sin(f * 2.3) * k; q = W(f, 102, 110)
        l = dict(mix=(b.front(.30, .62, .16), b.front(.80, .52 + j, .20), k) if f < T1 + 5 else (b.front(.30, .62, .16), b.front(.10, .80, .20), q), pole=(1, .3, -.5), thumb=(1, -.25, 0), hand=(-.30, -.95, .05))
        r = dict(mix=(b.front(-.02, .93, .22), b.face(-.02, .10, .15), e), pole=(-1, .3, -.3), thumb=(.45, .1, .9), hand=(.85, -.15, .5)) if f < 34 else dict(mix=(b.front(-.12, .90, .24), b.side(-1, .50 + j, .16, -.22), W(f, 34, T0)) if f < T1 else (b.side(-1, .50, .16, -.22), b.side(-1, .02, .08, -.06), W(f, T1, T1 + 12)), pole=(-1, .5, -.4), thumb=UP if f < T1 + 6 else FWD)
        return dict(r=r, l=l, head=(8 * (1 - k) - 16 * k + 11 * q, -8 * q, 0), spine=(3 - 9 * k + 4 * q, 0), emo='happy' if f < T0 - 3 else 'rage' if f < T1 else 'shocked' if f < T1 + 12 else 'sad', vis=('M', 'rest', 'O')[int(f / 3) % 3] if f < 34 else 'A' if T0 < f < T1 else 'O' if T1 + 2 < f < T1 + 8 else None, fx=dict(eat=W(f, 4, 33)))
    free(a, c.clips, c.n, [(0, 'Idle_Loop', .8, 0, 0)], route, spec, [(1, c.n)], c.fd); r = random.Random(5); m = fx.soft('aura', (1.0, .34, .01), 1.25, 1.5, 1.6, 1.1); core = fx.lit(0xffd75a, 5.0); Bd = rig.prepare(a)
    for i in range(110):                                                            # flames that climb behind him: arms and face stay clear
        f = T0 + 2 + int(i * (T1 - T0 - 6) / 110); g = r.uniform(0, math.pi); R_ = Bd.TW * r.uniform(.80, 1.12); L = r.uniform(.45, .8); h = r.uniform(1.0, 2.1); s = r.uniform(.12, .24)
        fx.bake(fx.spawn('drop', m, 'aura'), f, c.n, lambda t, g=g, R_=R_, L=L, h=h, s=s: (Vector((math.cos(g) * R_ * (1 - .45 * t / L), .46 + math.sin(g) * R_ * .6 * (1 - .45 * t / L), .10 + h * t / L)), (s * (1 - .6 * t / L), s * (1 - .6 * t / L), s * (1.5 + 1.2 * t / L)), None, math.sin(math.pi * min(1, t / L)) * .55), (f, f + int(L * FPS)))
    for i in range(46): f = T0 + 2 + i; g = r.uniform(0, math.pi); R_ = Bd.TW * r.uniform(.7, 1.25); L = r.uniform(.3, .55); h = r.uniform(1.6, 2.6); fx.bake(fx.spawn('streak', core, 'aura'), f, c.n, lambda t, g=g, R_=R_, L=L, h=h: (Vector((math.cos(g) * R_, .40 + math.sin(g) * R_, .15 + h * t / L)), (.16, .16, .20 * math.sin(math.pi * min(1, t / L)) + .01), None, 1), (f, f + int(L * FPS)))
    st = surf(0x8a8078, .9)
    for i in range(16):
        g = i * 2.399; R_ = r.uniform(.75, 1.5); s = r.uniform(.025, .06); h = r.uniform(.35, 1.3); sp = r.uniform(1, 3); p0 = Vector((math.cos(g) * R_, math.sin(g) * R_ * .8, s * .45)); p0.y = abs(p0.y) if abs(p0.x) < .62 else p0.y; f1 = T1 + 2 + r.randint(0, 3); ax = Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1))).normalized(); fa = T0 + r.randint(2, 14)
        def at(f, p0=p0, h=h, f1=f1, fa=fa, ax=ax, sp=sp, s=s): u = h * W(f, fa, fa + 26); u = u if f < f1 else max(0.0, u - .5 * 9.8 * ((f - f1) / FPS) ** 2); return Matrix.Translation(p0 + Vector((0, 0, u))) @ Matrix.Rotation(sp * (min(f, f1 + 8) - fa) / 20 * (f > fa), 4, ax) @ Matrix.Diagonal((s, s, s, 1))
        keyed(fx.spawn('chunk', st, 'stone'), c.n, at)
    fx.dust((0, 0, 0), T0 + 1, 1.1); fx.dust((0, 0, 0), T1 + 9, .5, seed=8); l = bpy.data.lights.new('aura', 'POINT'); l.color = (1, .70, .22); l.shadow_soft_size = .6; o = bpy.data.objects.new('aura', l); bpy.context.scene.collection.objects.link(o); o.location = (0, -.9, .5)
    for f in range(0, c.n + 1, 2): l.energy = 190 * on(f) * (1 + .25 * math.sin(f * 1.7)); l.keyframe_insert('energy', frame=f)
    c.shake = lambda f: .020 * math.sin(f * 2.9) * on(f)
    c.cam([(0, (.3, -4.7, 1.1), (0, 0, 1.08)), (34, (.3, -4.7, 1.0), (0, 0, 1.10)), (56, (.3, -6.6, .7), (0, 0, 1.30)), (92, (.3, -6.2, .7), (0, 0, 1.30)), (106, (.2, -4.9, 1.05), (0, 0, 1.08)), (132, (.2, -4.2, 1.1), (0, 0, 1.08))], tight=(0, 5))


# ------------------------------------------------------------------ stage
class Shot:
    def __init__(s, key, fd=None):
        bpy.ops.wm.read_factory_settings(use_empty=True); s.key = key; fn, s.n, t, s.lens = S_[key]; s.clips = chars.load_clips(); s.sc = sc = bpy.context.scene; sc.render.fps = FPS; s.fd = fd; s.shake = None; s.fit = []; s.who = []
        cs.studio(5.5, tuple(.35 + .5 * x for x in t)); bpy.data.materials['floor'].node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (*[x * .55 for x in t], 1); castclip.cove(0, 5.5); s.a = cast.build(key); s.who.append(s.a); fn(s)

    def extra(s, key): a = cast.build(key); s.who.append(a); return a

    def extent(s, step=3):
        """World boxes per frame of everything the shot is about: actors with what they hold, and s.fit = [(object, first, last)]."""
        O = [(o, 0, s.n) for a in s.who[:1] + [w for w in s.who[1:]] for o in a.children if o.type == 'MESH' and not o.get('flap') and not o.name.startswith('cone')] + list(s.fit); C = {o.name: np.array(o.bound_box) for o, _, _ in O}; out = {}
        for f in range(0, s.n + 1, step):
            s.sc.frame_set(f); lo, hi = np.full(3, 9.), np.full(3, -9.)
            for o, a, z in O:
                if a <= f <= z and not o.hide_render: m = np.array(o.matrix_world); P = C[o.name] @ m[:3, :3].T + m[:3, 3]; lo = np.minimum(lo, P.min(0)); hi = np.maximum(hi, P.max(0))
            out[f] = (lo, hi)
        return out

    def cam(s, K, margin=.075, tight=()):
        """K = [(frame, position, target)]: where the camera would like to be. Each key is then moved back and re-aimed until nothing of the actors leaves the picture around it (keys listed in `tight` may cut the feet)."""
        E = s.extent(); T = [k[0] for k in K]; tv = 12 / s.lens * 1.0 * (36 / 24) * (9 / 16); th = 18 / s.lens; K2 = []
        for i, (f, p, t) in enumerate(K):
            a = T[max(0, i - 1)]; z = T[min(len(K) - 1, i + 1)]; near_ = [e for q, e in E.items() if (a + f) / 2 - 2 <= q <= (f + z) / 2 + 2]; lo = np.min([e[0] for e in near_], 0); hi = np.max([e[1] for e in near_], 0)
            if i in tight: lo[2] = max(lo[2], hi[2] - 1.15 * (hi[2] - lo[2]) / 1.7)
            p, t = Vector(p), Vector(t); d = (p - t).normalized(); c = Vector(((lo[0] + hi[0]) / 2 * .6 + t.x * .4, t.y, (lo[2] + hi[2]) / 2 + .02)); h = (hi[2] - lo[2]) / 2 / (1 - 2 * margin); w = max(hi[0] - c.x, c.x - lo[0]) / (1 - 2 * margin); far = max(h / tv, w / th) + max(0.0, c.y - lo[1]) * .8; K2.append((f, c + d * far, c))
        K = s.K = K2; c = cs.cam(K[0][1], K[0][2], s.lens); c.rotation_mode = 'QUATERNION'
        for f in range(s.n + 1):
            i = max(j for j in range(len(T)) if T[j] <= f); j = min(i + 1, len(K) - 1); w = W(f, T[i], T[j]) if j > i else 0; p, t = (K[i][q].lerp(K[j][q], w) for q in (1, 2)); d = s.shake(f) if s.shake else 0; p = p + Vector((d, 0, .7 * d)); c.location = p; c.rotation_quaternion = (t - p).to_track_quat('-Z', 'Y'); c.keyframe_insert('location', frame=f); c.keyframe_insert('rotation_quaternion', frame=f)


def frames(key, out, F, H, spp):
    os.makedirs(out, exist_ok=True); t0 = time.time(); s = Shot(key, os.path.join(out, f'faces_{key}_{F[0]}')); cs.setup(H, 16 / 9, spp); sc = s.sc; sc.cycles.transparent_max_bounces = 40; sc.render.use_persistent_data = True; sc.render.image_settings.file_format = 'PNG'; print('built', key, round(time.time() - t0, 1), flush=True); P = []
    for f in F:
        o = os.path.join(out, f'f_{f:04d}.png'); P.append(o)
        if os.path.exists(o): continue
        sc.frame_set(f); sc.render.filepath = os.path.join(out, f'tmp{key}_{f}.png'); bpy.ops.render.render(write_still=True); os.replace(sc.render.filepath, o)
    print('done', key, round(time.time() - t0, 1), flush=True); return P


def gate(key, step=2):
    """Numbers for the eye to confirm: how far a planted shoe drifts, what goes under the floor, hands and forearms inside trunk or head, head inside the frame."""
    from castqa import inside, grid
    from bpy_extras.object_utils import world_to_camera_view as wcv
    s = Shot(key); r = dict(floor=(0, ''), arm=(0, ''), slide=(0, ''), frame=(0, '')); sc = s.sc
    for a in s.who:
        P = [o for o in a.children if o.type == 'MESH' and o.parent_type == 'BONE' and not o.get('prop') and not o.get('held')]; by = lambda *b: [o for o in P if o.parent_bone in b]; arms = by('lowerarm_l', 'lowerarm_r', 'hand_l', 'hand_r'); core = [o for o in P if o.parent_bone in ('spine_02', 'Head') and o.name.split('.')[0] in (f'{a.name}_torso', f'{a.name}_torso_belly', f'{a.name}_head')]; G = {o.name: grid(o) for o in arms}; low = Low(a); old = None; b = rig.prepare(a); bodies = [('l', by('foot_l', 'ball_l')), ('r', by('foot_r', 'ball_r'))]
        for f in range(0, s.n + 1, step):
            sc.frame_set(f); z = low()
            if z < -.012: r['floor'] = max(r['floor'], (round(-z, 3), f'{a.name}@{f}'))
            for o in arms:
                m = np.array(o.matrix_world); Q = G[o.name] @ m[:3, :3].T + m[:3, 3]
                for t in core: d = inside(Q, t, t.matrix_world); r['arm'] = max(r['arm'], (round(d, 3), f'{o.name} in {t.name}@{f}'))
            now = {}
            for sd, O in bodies: C = [o.matrix_world @ Vector(c) for o in O for c in o.bound_box]; zz = min(c.z for c in C); now[sd] = (zz, sum(C, Vector()) / len(C))
            if old:
                for sd in 'lr':
                    if now[sd][0] < .004 and old[sd][0] < .004: d = (now[sd][1] - old[sd][1]).to_2d().length / step; r['slide'] = max(r['slide'], (round(d, 3), f'{a.name}_{sd}@{f}'))
            old = now
            if a is s.a:
                h = a.matrix_world @ rig.frame(a, 'Head')
                for c in ((0, 0, b.chin), (0, 0, b.crown)): v = wcv(sc, sc.camera, h @ Vector(c)); e = max(.03 - v.x, v.x - .97, .03 - v.y, v.y - .97, 0); r['frame'] = max(r['frame'], (round(e, 3), f'@{f}'))
    print(f"{key:9s}", {k: f'{v[0]*1000:.0f} {v[1]}' for k, v in r.items()}, 'FAIL' if r['floor'][0] or r['arm'][0] > .03 or r['frame'][0] else 'ok', flush=True)


if __name__ == '__main__':
    A = sys.argv[1:]
    if A[0] == 'render': n = S_[A[1]][1]; frames(A[1], A[2], range(int(A[3]) if len(A) > 3 else 0, min(n - 1, int(A[4]) if len(A) > 4 else n) + 1, int(A[5]) if len(A) > 5 else 1), int(A[6]) if len(A) > 6 else 540, int(A[7]) if len(A) > 7 else 12)
    elif A[0] == 'strip':
        import tempfile
        from PIL import Image, ImageDraw
        st, H = int(A[3]) if len(A) > 3 else 8, int(A[4]) if len(A) > 4 else 240; F = list(range(0, S_[A[1]][1], st)); P = frames(A[1], tempfile.mkdtemp(), F, H, 6); I = [Image.open(p).convert('RGB') for p in P]; w, h = I[0].size; n = 5; sh = Image.new('RGB', (w * n, h * math.ceil(len(I) / n)))
        for i, m in enumerate(I): ImageDraw.Draw(m).text((6, 4), str(F[i]), fill=(255, 255, 0)); sh.paste(m, (i % n * w, i // n * h))
        sh.save(A[2], quality=88)
    elif A[0] == 'gate':
        import subprocess
        K = list(S_) if A[1] == 'all' else A[1].split(',')
        if len(K) == 1: gate(K[0], int(A[2]) if len(A) > 2 else 2)
        else: [subprocess.run([sys.executable, __file__, 'gate', k] + A[2:]) for k in K]
    elif A[0] == 'jobs':                                                          # jobs/stars.txt: every scene in pieces of `n` frames
        q = int(A[1]) if len(A) > 1 else 33; L = [f'{k}{i:02d} python3 starclip.py render {k} $OUT {a} {min(a + q - 1, v[1] - 1)} 1 1080 24' for k, v in S_.items() for i, a in enumerate(range(0, v[1], q))]; open('jobs/stars.txt', 'w').write('\n'.join(L) + '\n'); print(len(L), 'jobs')
