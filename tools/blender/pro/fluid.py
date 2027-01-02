"""The fluid layer: what makes a keyed block body move like something alive (docs/biblia_producao.md, Part V).

Every pose is baked on every frame, so the softness cannot come from key handles: it comes from here. An actor's spec and route say where things should be;
Flow decides how they get there. For each actor, frame after frame:
    trunk       soft spring, leans against its own starts and stops
    head        slower spring, arrives after the trunk, passes the mark and settles in 4 to 6 frames, never quite still
    hands       spring in chest space, dragged by the chest's acceleration; the wrist trails behind the forearm
    before      a target about to travel makes the hand and the head go a little the other way first (anticipation)
    always      breath, weight from one foot to the other, small head movements, also lying down
    scale       stretch in the air, squash on impact, the volume stays
Measures (gate): statue() longest time without visible movement, jerk() speed that starts or stops in one frame."""
import math, random
import bpy, numpy as np
from mathutils import Matrix, Quaternion, Vector

FPS = 24.0; DT = 1 / FPS; TAU = 2 * math.pi; FLOW = {}


class Spring:
    """Damped spring after a moving target, value = vector of any length. hz = natural frequency, z = damping (below 1 it passes the mark)."""
    def __init__(s, hz, z): s.w, s.z, s.x, s.v = TAU * hz, z, None, None

    def set(s, x): s.x = np.array(x, float); s.v = np.zeros_like(s.x); return s.x

    def go(s, t, push=0.0, sub=8):
        t = np.asarray(t, float)
        if s.x is None: return s.set(t)
        h = DT / sub
        for _ in range(sub): s.v = s.v + (s.w * s.w * (t - s.x) - 2 * s.z * s.w * s.v + push) * h; s.x = s.x + s.v * h
        return s.x


def cap(v, m): n = float(np.linalg.norm(v)); return v * (m / n) if n > m else v


class Flow:
    """look = how far ahead (frames) the anticipation sees. k = how much life (1 normal, 0 statue)."""
    AHEAD = 6

    def __init__(s, arm, n, spec, route, seed=0, k=1.0):
        r = random.Random(f'{arm.name}{seed}'); s.arm, s.n, s.spec, s.route, s.k = arm, n, spec, route, k; s.f = None; s.cache = None; s.hnd = {sd: Spring(3.7, .58) for sd in 'lr'}; s.q = {}; s.hd = Spring(2.9, .55); s.sp = Spring(3.4, .72); s.ln = Spring(2.1, .42); s.ch = []; s.ph = [r.uniform(0, TAU) for _ in range(12)]; s.rate = r.uniform(.25, .31); s.fr = [r.uniform(.8, 1.2) for _ in range(6)]; s.a = np.zeros(3); s.next = {}; s.Rc = None; s.root = {}

    # -- slow, never repeating, different for everybody
    def wob(s, f, i, hz): t = f / FPS; return .6 * math.sin(TAU * hz * s.fr[i % 6] * t + s.ph[i]) + .4 * math.sin(TAU * hz * 1.73 * s.fr[(i + 1) % 6] * t + s.ph[i + 1])

    def breath(s, f, pant=0.0): return math.sin(TAU * (s.rate * (1 + 2.2 * pant)) * f / FPS + s.ph[0])

    def shift(s, f):
        """Weight on one foot, then on the other: (metres to the actor's left, metres down)."""
        x = math.tanh(2.2 * s.wob(f, 3, .17)); return .020 * s.k * x, .004 * s.k * (1 - x * x)

    def rootacc(s, f):
        """Horizontal acceleration of the route in the actor's own axes (left, forward)."""
        def at(g):
            if g not in s.root: r = s.route(g); s.root[g] = (r['x'], r['y'], r.get('yaw', 0))
            return s.root[g]
        (x0, y0, _), (x1, y1, w), (x2, y2, _) = at(f - 2), at(f), at(f + 2); ax, ay = (x2 - 2 * x1 + x0) / (4 * DT * DT), (y2 - 2 * y1 + y0) / (4 * DT * DT); w = math.radians(w); return ax * math.cos(w) + ay * math.sin(w), ax * math.sin(w) - ay * math.cos(w)

    def __call__(s, b, f):
        """The spec of this frame with trunk and head on their springs. Arms are resolved later, in hand()."""
        if s.cache and s.f == f: return s.cache
        d = dict(s.spec(b, f) or {}); e = dict(s.spec(b, f + s.AHEAD) or {}); life = s.k * d.get('life', 1.0); br = s.breath(f, d.get('pant', 0.0)); amp = 1 + 2.5 * d.get('pant', 0.0)
        s.next = {sd: e.get(sd) for sd in 'lr'}; s.now = {sd: d.get(sd) for sd in 'lr'}
        h, h1 = (np.array(tuple(q.get('head', (0, 0, 0))), float) for q in (d, e)); pre = cap(-.16 * (h1 - h), 7.0)
        sp, sp1 = (np.array((tuple(q.get('spine', (0, 0))) + (0,))[:2], float) for q in (d, e)); lx, ly = s.rootacc(f); L = s.ln.go(np.clip(np.array((-ly, lx)) * 1.5, -16, 16))          # starting forward tips the trunk back, stopping throws it on
        S = s.sp.go(sp + cap(-.16 * (sp1 - sp), 5.0)) + np.array((L[0], 0.0)); S = S + np.array((.9 * amp * br, 1.1 * s.wob(f, 5, .21))) * life
        a = np.clip(s.a, -45, 45); H = s.hd.go(h + pre, push=np.array((-a[1] * 9.0, a[0] * 2.0, -a[0] * 8.0)) if s.a is not None else 0.0); H = H + np.array((1.1 * s.wob(f, 7, .33) - .5 * br, 2.0 * s.wob(f, 8, .27), 1.2 * s.wob(f, 9, .24))) * life
        d['head'] = tuple(float(x) for x in H); d['spine'] = (float(S[0]), float(S[1])); d['tilt'] = float(L[1]); d['emo'] = e3 if (e3 := (s.spec(b, f + 4) or {}).get('emo')) else d.get('emo'); s.f, s.cache = f, d; return d

    def hand(s, rig, sd, T, q):
        """Armature-space target of one hand -> where the hand is now."""
        F = rig.frame(s.arm, 'spine_02'); I = F.inverted(); x = np.array(I @ T)
        if q.get('stiff'): s.hnd[sd].set(x); return T
        e = s.next.get(sd); pre = np.zeros(3)
        if e and q is s.now.get(sd): pre = cap(-.15 * (np.array(I @ rig.target(s.arm, e)) - x), .075)
        y = s.hnd[sd].go(x + pre, push=-.62 * np.clip(s.a, -42, 42)); off = cap(y - x, .34); return F @ Vector(x + off)

    def wrist(s, rig, sd):
        """The hand trails behind the forearm that carries it."""
        pb = s.arm.pose.bones[f'hand_{sd}']; F = rig.frame(s.arm, 'spine_02').to_3x3().normalized(); t = (F.inverted() @ pb.matrix.to_3x3().normalized()).to_quaternion(); o = s.q.get(sd)
        if o is not None:
            if o.dot(t) < 0: t = -t
            t = o.slerp(t, .46); pb.matrix = Matrix.LocRotScale(pb.matrix.translation, (F @ t.to_matrix()).to_quaternion(), pb.matrix.to_scale()); rig.up()
        s.q[sd] = t

    def after(s, rig):
        """End of the frame: remember how the chest travelled."""
        M = s.arm.matrix_world @ rig.frame(s.arm, 'spine_02'); b = s.arm.data.bones['spine_02'].head_local; s.ch = (s.ch + [M @ b])[-3:]
        if len(s.ch) == 3: s.a = np.array(M.to_3x3().normalized().inverted() @ ((s.ch[2] - 2 * s.ch[1] + s.ch[0]) / (DT * DT)))


def scale(arm, n, air, raw, hits=(), stretch=1.0):
    """Squash and stretch over the whole body, keyed. air[f] = height of the lowest point, raw[f] = lowest point below the origin, hits = [(frame, strength 0..1)] for falls that no jump explains."""
    A = np.array([air[f] for f in range(n + 1)]); v = np.gradient(A) * FPS; x, w = 0.0, 0.0; S = []; H = {int(f): k for f, k in hits}
    for f in range(n + 1):
        if f and A[f] < .004 and A[f - 1] >= .004: H[f] = max(H.get(f, 0), min(1.0, abs(v[f - 1]) / 3.6))
    for f in range(n + 1):
        if f in H: w -= 3.1 * H[f] * stretch
        t = .050 * stretch * min(1.0, abs(v[f]) / 3.2) if A[f] > .02 else 0.0
        for _ in range(8): h = DT / 8; w += ((TAU * 3.4) ** 2 * (t - x) - 2 * .34 * TAU * 3.4 * w) * h; x += w * h
        S.append(1 + max(-.17, min(.10, x)))
    if max(abs(z - 1) for z in S) < .004: return
    sc = bpy.context.scene; s0 = arm.scale.copy()
    for f, z in enumerate(S):
        sc.frame_set(f); k = 1 / math.sqrt(z); arm.scale = (s0.x * k, s0.y * k, s0.z * z); arm.keyframe_insert('scale', frame=f); arm.location.z += raw[f] * (1 - z); arm.keyframe_insert('location', index=2, frame=f)


def breathe(arm, flow, n, t0=0):
    """The chest really fills: the trunk block grows and sinks with the breath, standing or lying."""
    o = [q for q in arm.children if q.type == 'MESH' and q.parent_bone == 'spine_02' and q.name.split('.')[0].startswith((arm.name + '_torso', arm.name + '_pec', arm.name + '_hood', arm.name + '_shirt'))]
    for q in o:
        s0 = q.scale.copy(); c = sum((Vector(v) for v in q.bound_box), Vector()) / 8; l0 = q.location.copy()
        for f in range(0, n + 1, 2): k = .5 + .5 * flow.breath(f + t0); z = Vector((1 + .012 * k, 1 + .030 * k, 1 + .012 * k)); q.scale = Vector(a * b for a, b in zip(s0, z)); q.location = l0 + q.matrix_basis.to_3x3().normalized() @ Vector(c[i] * s0[i] * (1 - z[i]) for i in range(3)); q.keyframe_insert('scale', frame=f); q.keyframe_insert('location', frame=f)


# ------------------------------------------------------------------ measures
POINTS = (('Head', (0, 0, .25)), ('hand_l', (0, 0, 0)), ('hand_r', (0, 0, 0)), ('pelvis', (0, 0, 0)))


def track(rig, arm, n):
    """World path of head, hands and hips: frames x points x 3."""
    sc = bpy.context.scene; P = []
    for f in range(n + 1): sc.frame_set(f); M = arm.matrix_world; P.append([tuple(M @ (rig.frame(arm, b) @ (arm.data.bones[b].head_local + Vector(o)))) for b, o in POINTS])
    return np.array(P)


def statue(P, off=None, win=24, mm=7.0):
    """Longest run of frames in which, over any one second, nothing moves more than mm. 0 is what we want."""
    bad = [0 if off and off(f) else int(max(np.ptp(P[max(0, f - win):f + 1], 0).max(1)) * 1000 < mm) if f >= win else 0 for f in range(len(P))]; best = run = at = 0
    for f, b in enumerate(bad):
        run = run + 1 if b else 0
        if run > best: best, at = run, f
    return (best + win if best else 0), at


def jerk(P, hits=(), off=None):
    """Hardest change of speed from one frame to the next of head and hips, m/s, outside the impacts: (value, frame, point)."""
    V = np.diff(P, axis=0) * FPS; D = np.linalg.norm(np.diff(V, axis=0), axis=2); best = (0, 0, '')
    for f in range(len(D)):
        if any(-2 <= f + 1 - h <= 5 for h in hits) or (off and (off(f) or off(f + 2))): continue
        for i in (0, 3):
            if D[f, i] > best[0]: best = (round(float(D[f, i]), 2), f + 1, POINTS[i][0])
    return best
