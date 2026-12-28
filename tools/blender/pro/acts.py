"""Actors that really use things: walk up, reach, close the fingers, lift, carry, sip, push, put down. Sits on figure_rig.perform (walk, brake, face, cloth) and hands (solved grips).

A grip is (L, shape): L = matrix of the thing in the space of the hand bone, so one rule serves a mug, a door handle or a barbell: hand = thing * inverse(L).
    grip(arm, side, key)                          library object: makes it, solves the grip, leaves it free in the world  -> (o, L, shape)
    clasp(arm, side, o, at, thumb, palm, kind)    part of a thing that stands in the world (bar, handle, box face)        -> (L, shape)
Tracks: one per hand, keys in time order [(frame, target, options)]; between two keys the hand travels on an arc with a soft start and stop.
    None                                          the arm does what the body does (walk swing, idle, tic)
    ('at', W, L, back, off)                       on a thing whose world matrix is W (Matrix or function frame -> Matrix); back = palms short of it along the fingers, off = metres clear of the palm
    ('ob', L, q, (bone, point), up, k)            the thing is held so that its own point q (or ('rim', radius, height): the lip of a cup, on the side of the actor) meets a body point, its z axis is up and the fingers point along k (actor axes; None = the least bent wrist)
    dict(p=, hand=, thumb=, pole=)                a pose of figure_rig tics
Scene(clips).actor(...) collects actors, props and effects; bake() writes keys; gate() measures every frame."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, numpy as np
from mathutils import Matrix, Quaternion, Vector
import figure_rig as rig, hands
W, up = rig.W, rig.up
UP, FWD = Vector((0, 0, 1)), Vector((0, -1, 0))


# ------------------------------------------------------------------ grips
def _bone(arm, side): return arm.data.bones[f'hand_{side}'].matrix_local


def grip(arm, side, key, scale=None, o=None, table=False, **k):
    """table: the thing is taken from a table, so the hand holds it high enough for the little finger to clear the top."""
    import objects
    pp, arm.data.pose_position = arm.data.pose_position, 'REST'; up()              # props are fitted in the rest pose
    made = o is None; o = objects.give(arm, side, key, scale, o, **k)
    if table: drop = -max(0.0, .50 * arm['ha'] + min(v.co.z for v in o.data.vertices)); bpy.data.objects.remove(o) if made else None; o = objects.give(arm, side, key, scale, None if made else o, drop, **k)
    rig._RM.pop((arm.name, o.name), None); L = rig._rest(arm, o).copy(); S = hands.unpack(o['shape']); M = o.matrix_world.copy(); o.parent = None; o.matrix_parent_inverse = Matrix(); o.matrix_world = M; rig._RM.pop((arm.name, o.name), None)
    for n in ('held', 'mode'): n in o and o.__delitem__(n)
    arm.data.pose_position = pp; up(); o['loose'] = 1; return o, L, S


def clasp(arm, side, o, at, thumb, palm, kind='post', out=0.0):
    """The hand laid on a thing where it stands now; the arm itself is not moved. out = how much nearer the finger roots it is held (x hand size): room for a thick cuff."""
    H = arm['ha']; sg = 1 if side == 'l' else -1; t = Vector(thumb).normalized(); p = Vector(palm); p = (p - t * p.dot(t)).normalized(); f = t.cross(p) * sg; at = Vector(at); R = Matrix((f * sg, -t, -p)).transposed(); V, F = hands._near(o, at, H * 1.5); P = np.array([(v.x + sg * (hands.GX + out) * H, v.y, v.z) for v in (R.transposed() @ (v - at) for v in V)])
    near = hands._slab(P, F, sg, 0.0, H, 'post' if kind in ('post', 'handle', 'ball') else 'plate'); dz = hands.UNDER * H - .0006 - near; S = hands.solve(H, sg, hands.BVHTree.FromPolygons([(q[0], q[1], q[2] + dz) for q in P], F), kind); w = at - R @ Vector((sg * (hands.GX + out) * H, 0, dz)); Hw = Matrix.Translation(w) @ (R @ _bone(arm, side).to_3x3()).to_4x4(); return Hw.inverted() @ o.matrix_world, S


def knuckles(arm, side, o, at, d, thumb=(0, 0, 1)):
    """A fist set against a thing at the world point `at`, pushing along d: knuckles on the surface, wrist and forearm straight behind them. -> hand-to-thing matrix (fingers: 'fist')."""
    H = arm['ha']; sg = 1 if side == 'l' else -1; f = Vector(d).normalized(); t = Vector(thumb); t = (t - f * t.dot(f)).normalized(); p = f.cross(t) * sg; R = Matrix((f * sg, -t, -p)).transposed()
    ext = max(sg * q[0] for i, r_ in enumerate(hands.rots(sg, hands.SHAPES['fist'])) for B in hands._boxes(H, sg, i, r_) for q in B)
    return (Matrix.Translation(Vector(at) - f * (ext + .001)) @ (R @ _bone(arm, side).to_3x3()).to_4x4()).inverted() @ o.matrix_world


def poke(arm, side, o, at, d, palm, shape='point'):
    """The tip of the index finger on a point of a thing (its own space), the finger pointing along d, the palm looking along `palm`. -> hand-to-thing matrix."""
    H = arm['ha']; sg = 1 if side == 'l' else -1; f = Vector(d).normalized(); p = Vector(palm); p = (p - f * p.dot(f)).normalized(); t = p.cross(f) * sg; R = Matrix((f * sg, -t, -p)).transposed(); B = hands._boxes(H, sg, 0, hands.rots(sg, hands.SHAPES[shape])[0])[1]
    n = Vector(d).normalized(); far = max(B, key=lambda q: (R @ q).dot(n)); tip = sum((q for q in B if (R @ q).dot(n) > (R @ far).dot(n) - .004), Vector()) / max(1, sum((R @ q).dot(n) > (R @ far).dot(n) - .004 for q in B))
    return (Matrix.Translation(Vector(at) - R @ tip) @ (R @ _bone(arm, side).to_3x3()).to_4x4()).inverted()


def carry(arm, b, hw, dy, z):
    """How this body carries a box (half width hw, half depth dy, underside at height z of the actor) on two palms: the box may come in from behind (wrists back of the rear edge) or from the sides (wide shoulders),
    whichever leaves forearm, wrist and fingers in one line and the cuffs outside the box. -> (y of the middle of the box, wrist x, wrist y, turn of the fingers in degrees: 0 forward, 90 inward, pole of the left elbow)."""
    P = arm.data.bones; S = P['upperarm_l'].head_local; l1, l2 = P['upperarm_l'].length, P['lowerarm_l'].length; H = arm['ha']; r = arm['aw'] * .75; best = (9e9, b.f - .3 * b.AL - dy, hw, b.f - .2 * b.AL, 45, (1, 0, -1))
    for gap in np.arange(.02, .9 * b.AL, .02):
        yb = b.f - gap                                                             # rear face
        for ph in range(0, 91, 5):
            s, c = math.sin(math.radians(ph)), math.cos(math.radians(ph))
            for face in ('back', 'side'):
                m = .06 * H + r * (s if face == 'back' else c)
                if m > .7 * H: continue
                for u in ((.45, .7, .9) if face == 'back' else (.25, .5, .75)):
                    w = Vector((hw * u, yb + m, z - .10 * H)) if face == 'back' else Vector((hw + m, yb - 2 * dy * u, z - .10 * H)); e = w + Vector((s, c, -.12)).normalized() * l2; d = (e - S).length
                    if w.x < b.TW / 2 + r * .5 and w.y > b.f - r * .8: continue              # the wrist stays in front of the belly
                    if e.x < b.TW / 2 and e.y > b.f: continue
                    if e.x < b.TW / 2 + r * .3: d += .03
                    dz = max(0.0, l1 - d); err = max(0.0, d - l1 - arm['aw'] * .30) * 6 + dz * .5 + gap * .35 + .02 * m / H
                    if err < best[0]: best = (err, yb - dy, w.x, w.y, ph, tuple(e - (S + w) / 2))
    return best[1:]


# ------------------------------------------------------------------ hand frames: wrist, finger direction, thumb direction (actor space)
def _split(arm, side, M):
    sg = 1 if side == 'l' else -1; R = M.to_3x3().normalized() @ _bone(arm, side).to_3x3().inverted(); return M.translation.copy(), (R.col[0] * sg).normalized(), (-R.col[1]).normalized()


def _quat(K, t, sg): return rig.basis(K * sg, t).to_quaternion()


def resolve(arm, side, T, f):
    """Target of a key at frame f -> (wrist, fingers, thumb, pole) in actor space."""
    sg = 1 if side == 'l' else -1; H = arm['ha']
    if T is None: B = arm.pose.bones; return (*_split(arm, side, B[f'hand_{side}'].matrix), B[f'lowerarm_{side}'].matrix.translation - B[f'upperarm_{side}'].matrix.translation)
    if isinstance(T, tuple) and T[0] == 'off': p, K, t, pole = resolve(arm, side, None, f); return p + Vector(T[1]), K, t, pole          # the pose as it is, moved a little (a hand that must pass over a table)
    if isinstance(T, dict):
        F = lambda q: (rig.frame(arm, q[0]) if q[0] else Matrix()) @ Vector(q[1]); K = Vector(T['hand']).normalized(); t = Vector(T.get('thumb', UP)); return F(T['p']) - K * arm['fist'], K, t, T.get('pole')
    if T[0] == 'at':
        Wo = T[1](f) if callable(T[1]) else T[1]; p, K, t = _split(arm, side, arm.matrix_world.inverted() @ Wo @ T[2].inverted()); back = T[3] if len(T) > 3 else 0.0; off = T[4] if len(T) > 4 else 0.0; palm = K.cross(t) * -sg; lift = T[5] if len(T) > 5 else 0.0; return p - K * back * H - palm * off + UP * lift, K, t, T[6] if len(T) > 6 else None
    _, L, q, (bone, pt), u, k = T[:6]
    if k is None: k = relaxed(arm, side, lambda v: resolve(arm, side, T[:5] + (v,), f))
    Li = L.inverted(); K0, t0 = _split(arm, side, Li)[1:]; u = Vector(u).normalized(); z = Vector(T[7]).normalized() if len(T) > 7 else UP; a = K0 - z * K0.dot(z); k = Vector(k); b = k - u * k.dot(u)          # turn the thing: z to u, the fingers as near to k as that allows
    A = Matrix((a.normalized(), z.cross(a).normalized(), z)).transposed(); B = Matrix((b.normalized(), u.cross(b).normalized(), u)).transposed(); R = B @ A.transposed(); at = (rig.frame(arm, bone) if bone else Matrix()) @ Vector(pt); e = Vector((0, 1, 0)); e = (e - u * e.dot(u)).normalized(); O = Matrix.Translation(at - (u * q[2] + e * q[1] if q[0] == 'rim' else R @ Vector(q))) @ R.to_4x4(); return (*_split(arm, side, O @ Li), T[6] if len(T) > 6 else None)


def elbow(arm, side, w, pole):
    """Where the elbow goes for wrist w and a pole direction."""
    P = arm.pose.bones; S0 = P[f'upperarm_{side}'].matrix.translation; l1, l2 = P[f'upperarm_{side}'].length, P[f'lowerarm_{side}'].length; n = w - S0; d = max(1e-4, n.length); n /= d; q = Vector(pole); q -= n * q.dot(n)
    if q.length < 1e-5: q = Vector((0, 0, -1)) - n * -n.z
    d = min(d, l1 + l2 - 1e-4); c = (l1 * l1 - l2 * l2 + d * d) / (2 * d); return S0 + n * c + q.normalized() * math.sqrt(max(0, l1 * l1 - c * c))


def relaxed(arm, side, make, open_=6, n=14):
    """Heading of the fingers and place of the elbow for a thing that must stay upright but may face any way: forearm, wrist and fingers end up in one line. Solved for each frame, so it moves smoothly."""
    sg = 1 if side == 'l' else -1; y = 30.0
    for i in range(n):
        a = math.radians(y); k = Vector((-sg * math.sin(a), -math.cos(a), 0)); p, K, t = make(k)[:3]; F = p - elbow(arm, side, p, -K); y += .5 * (math.degrees(math.atan2(-sg * F.x, -F.y)) - open_ - y); y = max(-25, min(80, y))
    a = math.radians(y); return Vector((-sg * math.sin(a), -math.cos(a), 0))


def lay(arm, side, L, at):
    """World matrix of an upright thing standing at `at`, turned so that this hand takes it with the least bent wrist. The actor stands where he will reach from (arm.matrix_world)."""
    k0 = _split(arm, side, L.inverted())[1]; A = arm.matrix_world; inv = A.inverted(); T = Matrix.Translation(Vector(at)); W_ = lambda k: (lambda w: T @ Matrix.Rotation(math.atan2(w.y, w.x) - math.atan2(k0.y, k0.x), 4, 'Z'))(A.to_3x3() @ k)
    return W_(relaxed(arm, side, lambda k: _split(arm, side, inv @ W_(k) @ L.inverted()), 16))


def seat(arm, clips, back, rz, **k):
    """Solve the seated pose (figure_rig.sit_still) and the mark in front of it where the standing shoes cover the seated ones. -> dict for Actor(sit=(from, to, this)); mark = (x, y) of the standing actor."""
    ank = lambda: [(arm.matrix_world @ arm.pose.bones[f'foot_{s}'].matrix).translation.copy() for s in 'lr']; B = [p for p in arm.pose.bones if not p.name.startswith('x_')]; act = rig.blocky.play(arm, clips['Idle_Loop']); bpy.context.scene.frame_set(int(act.frame_range[0])); up(); keep = [(p, p.rotation_quaternion.copy(), p.location.copy()) for p in B]; arm.animation_data_clear(); rig.overlay(arm, rig.prepare(arm), None, rig.posture(arm.get('key', arm.name)), 0); arm.matrix_world = Matrix.Rotation(math.radians(rz), 4, 'Z'); up(); a0 = ank()
    rig.sit_still(arm, clips, back, rz, **k); up(); a1 = ank(); P = arm.pose.bones; out = dict(q={p.name: p.rotation_quaternion.copy() for p in B}, l={p.name: p.location.copy() for p in B}, z={p.name: p.scale.copy() for p in B if p.name.startswith('calf')}, pelvis=arm.matrix_world @ P['pelvis'].matrix, ankles=dict(zip('lr', a1)), rz=rz, x={p.name: (p.matrix_basis.copy()) for p in arm.pose.bones if p.name.startswith('x_')}); m = (a1[0] + a1[1] - a0[0] - a0[1]) / 2; out['mark'] = (m.x, m.y)
    for p, q, l in keep: p.rotation_quaternion, p.location, p.scale = q, l, (1, 1, 1)
    arm.pop('seated', None); up(); return out


def face_up(arm, side, L):
    """Axis of a held flat thing (its own space) that points out of the palm: turned upwards, the thing lies on the hand like a slice or a tray."""
    K, t = _split(arm, side, L.inverted())[1:]; return tuple((K.cross(t) * (1 if side == 'l' else -1)).normalized())


def ease(x): x = max(0.0, min(1.0, x)); return x * x * x * (x * (6 * x - 15) + 10)


def sidle(p0, p1, yaw, f0, step=.46, beat=18, lift=.075, lead=None):
    """Side steps from p0 to p1 without turning (doors narrower than the shoulders): the leading shoe reaches out, the other closes, the weight rides between them.
    Returns dict(path=, feet=, end=last frame) for an actor facing yaw: path for Actor(path=), feet for Actor(feet=)."""
    A, B = Vector(p0).to_2d(), Vector(p1).to_2d(); D = B - A; L = D.length; u = D.normalized(); n = max(1, round(L / step)); q = L / n; c, s_ = math.cos(math.radians(yaw)), math.sin(math.radians(yaw)); left = Vector((c, s_)); lead = lead or ('l' if u.dot(left) > 0 else 'r'); trail = 'r' if lead == 'l' else 'l'
    def go(f, off):                                                                 # metres travelled by a shoe, height
        t = (f - f0) / beat - off; k = math.floor(t); w = min(1.0, max(0.0, (t - k) / .44)) if 0 <= k < n else 0.0; d = q * (min(max(k, 0), n) if k < 0 or k >= n else k + ease(w)); return min(L, max(0.0, d)), lift * math.sin(math.pi * w) if 0 < w < 1 else 0.0
    mean = lambda f: (go(f, 0)[0] + go(f, .5)[0]) / 2; G = [math.exp(-(i / 3.2) ** 2 / 2) for i in range(-8, 9)]; T = sum(G); body = lambda f: sum(g * mean(f + i) for g, i in zip(G, range(-8, 9))) / T
    def path(f): p = A + u * body(f); return p.x, p.y, yaw
    def feet(f):
        b = body(f); out = {}
        for sd, off in ((lead, 0), (trail, .5)): d, h = go(f, off); v = u * (d - b); out[sd] = Vector((v.x * c + v.y * s_, -v.x * s_ + v.y * c, h))
        return out
    return dict(path=path, feet=feet, end=round(f0 + (n + .5) * beat))


def paces(arm, P, f0, n, beat=16, lift=.06, lead='l'):
    """Short planted steps along any curve, for somebody who pushes or pulls a thing: P(u) -> (x, y, yaw) for u in 0..1; n steps of each shoe, `beat` frames a pair. A shoe stays where it stands until its own step.
    -> dict(path=, feet=, u=share of the way of the body, end=last frame): what is pushed is placed by u, so the hands stay on it."""
    trail = 'r' if lead == 'l' else 'l'; r = {sd: arm.data.bones[f'foot_{sd}'].head_local.copy() for sd in 'lr'}; M = lambda u: (lambda q: Matrix.Translation((q[0], q[1], 0)) @ Matrix.Rotation(math.radians(q[2]), 4, 'Z'))(P(min(1.0, max(0.0, u))))
    def go(f, off):
        t = (f - f0) / beat - off; k = math.floor(t); w = min(1.0, max(0.0, (t - k) / .46)) if 0 <= k < n else 0.0; return (0.0 if k < 0 else 1.0 if k >= n else (k + ease(w)) / n), lift * math.sin(math.pi * w) if 0 < w < 1 else 0.0
    G = [math.exp(-(i / 4.0) ** 2 / 2) for i in range(-10, 11)]; T = sum(G); u = lambda f: sum(g * (go(f + i, 0)[0] + go(f + i, .5)[0]) / 2 for g, i in zip(G, range(-10, 11))) / T
    def feet(f):
        inv = M(u(f)).inverted(); out = {}
        for sd, off in ((lead, 0), (trail, .5)): d, h = go(f, off); q = Vector((r[sd].x, r[sd].y, 0)); v = inv @ M(d) @ q - q; out[sd] = Vector((v.x, v.y, h))
        return out
    return dict(path=lambda f: P(min(1.0, max(0.0, u(f)))), feet=feet, u=u, end=round(f0 + (n + .5) * beat))


ARMS = ('clavicle', 'upperarm', 'lowerarm', 'hand', 'neck', 'Head')


def sit_down(arm, f, g0, g1, B, arms=True):
    """Pose of frame f of someone who sits down between g0 and g1 on the seat solved in B = seat(...); the root stands on B['mark']. arms=False: arms and head stay as they are (starclip.free)."""
    P = arm.pose.bones
    w = max(0.0, min(1.0, (f - g0) / (g1 - g0))); e = ease(w); inv = arm.matrix_world.inverted(); T = inv @ B['pelvis']; m = P['pelvis'].matrix.copy(); ank = {sd: P[f'foot_{sd}'].matrix.translation.copy() for sd in 'lr'}; foot = {sd: P[f'foot_{sd}'].matrix.to_quaternion() for sd in 'lr'}
    for p in P:
        if p.name in B['q'] and p.name != 'pelvis' and (arms or not p.name.startswith(ARMS)): p.rotation_quaternion = p.rotation_quaternion.slerp(B['q'][p.name], e); p.location = p.location.lerp(B['l'][p.name], e)
        if p.name in B['z']: p.scale = Vector((1, 1, 1)).lerp(B['z'][p.name], e)          # the shin that stretches behind the knee: without it the knees drop and the hands hover over the lap
    up(); n = Matrix.Translation(m.translation.lerp(T.translation, ease(min(1, w * 1.12))) + Vector((0, 0, (m.translation.z - T.translation.z) * .16 * math.sin(math.pi * w)))) @ m.to_quaternion().slerp(T.to_quaternion(), e).to_matrix().to_4x4(); n.translation.z -= .018 * math.exp(-max(0, f - g1) / 3.0) * math.sin(max(0, f - g1) * 1.1) if f > g1 else 0; P['pelvis'].matrix = n; up()
    for sd in 'lr':
        want = inv @ B['ankles'][sd]; h = ease((f - g1 - (2 if sd == 'l' else 9)) / 7); p = ank[sd].lerp(want, h) + Vector((0, 0, .03 * math.sin(math.pi * h))); rig.lift(arm, sd, p - P[f'foot_{sd}'].matrix.translation); F_ = P[f'foot_{sd}']; t = F_.matrix.translation.copy(); F_.matrix = Matrix.Translation(t) @ foot[sd].slerp(F_.matrix.to_quaternion(), h).to_matrix().to_4x4(); up()
    rig.turn(arm, 'spine_02', 24 * math.sin(math.pi * w) ** 1.5, 0)


class Actor:
    def __init__(s, arm, **k):
        """k: plan (figure_rig.entrance or stroll), left / right (tracks), fingers_l / fingers_r [(frame, shape)], crouch [(frame, metres)], bend [(frame, degrees forward, sideways, twist: + brings the right shoulder forward)], gaze [(frame, world point | function | None)], mood [(frame, emotion)], extra(f, body) -> face dict, sit (from, to, seat(...)), base clip, tic"""
        s.arm = arm; s.k = k; s.miss = {}; s.shape = {}

    def curve(s, name, f, n=1):
        L = s.k.get(name)
        if not L: return 0.0 if n == 1 else (0.0,) * n
        if f <= L[0][0]: v = L[0][1:]
        elif f >= L[-1][0]: v = L[-1][1:]
        else: i = max(j for j in range(len(L)) if L[j][0] <= f); w = ease((f - L[i][0]) / max(1, L[i + 1][0] - L[i][0])); v = [a + (c - a) * w for a, c in zip(L[i][1:], L[i + 1][1:])]
        v = list(v) + [0.0] * (n - len(v)); return v[0] if n == 1 else tuple(v)

    def hook(s, f, b):
        arm = s.arm; P = arm.pose.bones; k = s.k; h = s.curve('crouch', f); bend, side_, twist = s.curve('bend', f, 3); out = {}
        if abs(h) > .0005:                                                          # hips down and a little back over planted shoes
            m = P['pelvis'].matrix.copy(); bk = h * k.get('back', .42); m.translation += Vector((0, bk, -h)); P['pelvis'].matrix = m; up(); [rig.lift(arm, sd, (0, -bk, h)) for sd in 'lr']
        if k.get('feet'): up(); [rig.lift(arm, sd, v) for sd, v in k['feet'](f).items()]          # shoes placed one by one (sidle)
        if k.get('sit') and f > k['sit'][0]:                                        # really sitting down: weight back and down over planted shoes, the trunk leans forward and comes up again
            sit_down(arm, f, *k['sit'])
        if abs(bend) + abs(side_) + abs(twist) > .05: rig.turn(arm, 'spine_02', bend, twist, side_); abs(twist) > .05 and rig.turn(arm, 'Head', 0, -twist * .8)
        G = k.get('gaze')
        if G:
            i = max([j for j in range(len(G)) if G[j][0] <= f], default=None)
            def ang(p):
                if p is None: return (0.0, 0.0)
                q = Vector(p(f) if callable(p) else p); e = P['Head'].matrix @ Vector((0, P['Head'].length * .45, 0)); d = arm.matrix_world.inverted() @ q - e; return max(-80, min(80, math.degrees(math.atan2(d.x, -d.y)))), max(-34, min(38, -math.degrees(math.atan2(d.z, math.hypot(d.x, d.y)))))
            if i is not None:
                y, pt = ang(G[i][1]); w = ease((f - G[i][0]) / 8)
                if w < 1: y0, p0 = ang(G[i - 1][1]) if i else (0.0, 0.0); y, pt = y0 + (y - y0) * w, p0 + (pt - p0) * w
                q = rig.frame(arm, 'Head').to_3x3() @ FWD; have = math.degrees(math.atan2(q.x, -q.y)) if s.k.get('steady', True) else 0; y1 = max(-62, min(62, y)); rig.turn(arm, 'spine_02', 0, y1 * .08); rig.turn(arm, 'Head', max(-20, min(17, pt * .7 - bend * .5)), max(-38, min(38, y1 * .74)) - have * .5); out['look'] = (max(-1, min(1, (y - y1 * .9) / 24)) if abs(y) > 8 else y / 40, max(-1, min(1, -pt / 40)))
        for sd in 'lr':
            T = k.get('left' if sd == 'l' else 'right')
            if T:
                if (f < T[0][0] and T[0][1] is None) or (f >= T[-1][0] and T[-1][1] is None): pass
                else:
                    i = max([j for j in range(len(T)) if T[j][0] <= f], default=0); sg = 1 if sd == 'l' else -1; p, K, t, pole = resolve(arm, sd, T[i][1], f); pole = -K if pole is None else Vector(pole).normalized(); o = T[i + 1][2] if i + 1 < len(T) and len(T[i + 1]) > 2 else {}
                    if i + 1 < len(T):
                        w = max(0.0, (f - T[i][0]) / (T[i + 1][0] - T[i][0])); w = w if o.get('linear') else ease(w); p1, K1, t1, pole1 = resolve(arm, sd, T[i + 1][1], f); pole = pole.lerp(-K1 if pole1 is None else Vector(pole1).normalized(), w); q = _quat(K, t, sg).slerp(_quat(K1, t1, sg), w).to_matrix(); K, t = q.col[0] * sg, -q.col[1]; p = p.lerp(p1, w) + Vector(o.get('arc', (0, -.03, .02))) * math.sin(math.pi * w)
                    aim = p + K * arm['fist']; rig.ik(arm, sd, aim, pole, t, K, 0); d = p - P[f'hand_{sd}'].matrix.translation
                    if d.length > .0008: ua = P[f'upperarm_{sd}']; m = ua.matrix.copy(); m.translation += d.normalized() * min(d.length + .001, arm['aw'] * .62); ua.matrix = m; up(); rig.ik(arm, sd, aim, pole, t, K, 0)          # the shoulder follows the hand, as a real one does
                    s.miss.setdefault(sd, {})[f] = (P[f'hand_{sd}'].matrix.translation - p).length; s.want = (p.copy(), P[f'upperarm_{sd}'].matrix.translation.copy(), P[f'hand_{sd}'].matrix.translation.copy()) if f == k.get('spy') else getattr(s, 'want', None)
            F = k.get('fingers_' + sd)
            if F and f >= F[0][0]:
                i = max(j for j in range(len(F)) if F[j][0] <= f); S0 = F[i][1]
                if i + 1 < len(F): hands.pose(arm, sd, S0, ease((f - F[i][0]) / (F[i + 1][0] - F[i][0])), F[i + 1][1])
                else: hands.pose(arm, sd, S0)
        for sd in 'lr':
            if f'shape_{sd}' in arm: s.shape[sd, f] = list(arm[f'shape_{sd}'])
        up(); M = k.get('mood')
        if M:
            m = [e for g, e in M if g <= f]
            if m: out['emo'] = m[-1]
        if k.get('extra'): out.update(k['extra'](f, b) or {})
        return out


_LAT = np.array([(x, y, z) for x in np.linspace(0, 1, 9) for y in np.linspace(0, 1, 7) for z in np.linspace(0, 1, 7)]); _HULL = {}
def hull(o):
    """A rigid rounded body block in its own space: sample points on and in it, face planes (normal, offset). Cached."""
    if o.name not in _HULL:
        e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); m = e.to_mesh(); V = np.array([q.co for q in m.vertices]); N = np.array([p.normal for p in m.polygons]); C = np.array([p.center for p in m.polygons]); e.to_mesh_clear(); k = np.einsum('ij,ij->i', N, C); L = V.min(0) + _LAT * (V.max(0) - V.min(0)); _HULL[o.name] = np.r_[V, L[(L @ N.T <= k + 1e-5).all(1)]], N, k
    return _HULL[o.name]


def own_body(arm, slack=(.030, .010)):
    """Forearms and hands inside the actor's own trunk, head, thighs or other arm: [(mm, part, into)]. slack: cloth and flesh that touch give a little (arm pieces, hand pieces)."""
    K = [o for o in arm.children if o.type == 'MESH' and not o.hide_render]; nm = lambda o: o.name.split('.')[0].split('_', 1)[-1]; out = []; side = lambda o: (o.parent_bone or o.name)[-1]
    big = [o for o in K if nm(o) in ('torso', 'head', 'hips', 'thigh', 'forearm', 'upperarm')]
    for o in [o for o in K if nm(o) in ('forearm', 'hand')]:
        V = hull(o)[0]; W = np.c_[V, np.ones(len(V))] @ np.array(o.matrix_world).T
        for q in big:
            if nm(q) in ('forearm', 'upperarm') and side(q) == side(o): continue
            _, N, k = hull(q); P = (W @ np.array(q.matrix_world.inverted()).T)[:, :3]; d = float((k - P @ N.T).min(1).max()) * 1000 * q.matrix_world.median_scale
            if d > 1000 * slack[nm(o) == 'hand']: out.append((round(d), f'{nm(o)} {side(o)}', f'own {nm(q)}'))
    return out


class Scene:
    def __init__(s, clips, f0, f1, face_dir=None): s.clips, s.f0, s.f1, s.fd = clips, f0, f1, face_dir; s.A = []; s.P = []; s.hold = {}

    def actor(s, arm, **k): a = Actor(arm, **k); s.A.append(a); return a

    def prop(s, o, *ev):
        """ev in time order: (frame, Matrix or function frame -> Matrix) = placed in the world; (frame, arm, side, L) = in that hand from this frame on."""
        s.P.append((o, sorted(ev, key=lambda e: e[0]))); return o

    def bake(s):
        for a in s.A:
            p = a.k.get('plan'); base = a.k.get('base', 'Idle_Loop'); rig.perform(a.arm, s.clips, s.f0, s.f1, base, a.k.get('tic'), face_dir=s.fd, plan=p, hook=a.hook, emo=a.k.get('emo'), path=a.k.get('path'), phase=a.k.get('phase', 0))
        sc = bpy.context.scene
        for o, _ in s.P: o.rotation_mode = 'QUATERNION'
        prev = {}
        for f in range(s.f0, s.f1 + 1):
            sc.frame_set(f)
            for o, E in s.P:
                e = [q for q in E if q[0] <= f][-1] if E[0][0] <= f else E[0]; M = (e[1](f) if callable(e[1]) else e[1]) if len(e) == 2 else e[1].matrix_world @ e[1].pose.bones[f'hand_{e[2]}'].matrix @ e[3]; l, q, z = M.decompose(); q = -q if o.name in prev and prev[o.name].dot(q) < 0 else q; prev[o.name] = q; o.location, o.rotation_quaternion = l, q; o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_quaternion', frame=f); s.hold.setdefault(o.name, {})[f] = M.copy()
        return s

    def track(s, o, point=(0, 0, 0)):
        """function frame -> world point of a baked prop (for steam, glints, cameras)."""
        return lambda f: s.hold[o.name][max(s.f0, min(s.f1, f))] @ Vector(point)

    # -------------------------------------------------------------- the gate
    def gate(s, step=1, solid=(), slack=.006, reach=.004, frames=None):
        """Every frame: digits against what they hold, the body against props, furniture and the other actors, hands that stop short, planted shoes that slide."""
        from city import folk
        sc = bpy.context.scene; bad = {}; feet = {a.arm.name: [] for a in s.A}; kids = lambda a: [o for o in a.children if o.type == 'MESH' and not o.hide_render]; move = [o for o, _ in s.P]
        def note(k, f, v): q = bad.setdefault(k, [0, f, f, v, f]); q[0] += 1; q[2] = f; q[4] = f if v > q[3] else q[4]; q[3] = max(q[3], v)
        for a in s.A:
            for sd, M in a.miss.items():
                for f, v in M.items(): v > reach and s.f0 <= f <= s.f1 and note((a.arm.name, 'reach ' + sd), f, round(v * 1000))
        for f in frames or range(s.f0, s.f1 + 1, step):
            sc.frame_set(f); [folk._T.pop(n, None) for n in list(folk._T) if n not in {o.name for o in solid}]
            for o, E in s.P:                                                       # digits and arm of the hand that holds it
                e = ([q for q in E if q[0] <= f] or E[:1])[-1]
                if len(e) != 4: continue
                a = next(x for x in s.A if x.arm == e[1]); a.arm[f'shape_{e[2]}'] = a.shape[e[2], f]; X, gap = hands.check(e[1], e[2], o); tol = 3 * e[1]['ha'] / .19
                if X: note((a.arm.name, 'digits', str(X), o.name), f, 9)
                if sum(g <= tol for g in gap[:4]) < 2: note((a.arm.name, 'loose grip', o.name), f, round(sorted(gap[:4])[1]))
            dg = bpy.context.evaluated_depsgraph_get()
            for o in move:                                                         # props against the set and against each other: resting contact is fine, passing through is not
                lo, hi = folk.boxof(o); V, F, t = folk.tree(o, dg)
                for q in list(solid) + [m for m in move if m.name > o.name and not (o.get('load') or m.get('load'))]:
                    a_, b_ = folk.boxof(q)
                    if t is None or (a_ > hi - .002).any() or (b_ < lo + .002).any(): continue
                    if q.name not in folk._T: folk._T[q.name] = folk.tree(q, dg)
                    u = folk._T[q.name][2]; h = t.overlap(u) if u else []
                    if h: P = np.array([V[i] for k, _ in h for i in F[k]]); d = float(min((np.minimum(P.max(0), b_) - np.maximum(P.min(0), a_)))) * 1000; d > 8 and note(('prop', o.name, 'through', q.name), f, round(d))
            for i, a in enumerate(s.A):
                for mm, part, into in own_body(a.arm): note((a.arm.name, part, 'inside', into), f, mm)
                hold = {(e[2], o.name) for o, E in s.P for e in [([q for q in E if q[0] <= f] or E[:1])[-1]] if len(e) == 4 and e[1] == a.arm} | {(sd, n) for sd, n in a.k.get('touch', ())}
                O = list(solid) + move + [o for b in s.A[i + 1:] for o in kids(b.arm)]
                for mm, part, thing, at in folk.crossings(a.arm, O, slack): any(thing == n and 'fingers_' + sd in part for sd, n in hold) or note((a.arm.name, part.split('_', 1)[-1], thing), f, mm)
        for f in range(s.f0, s.f1 + 1):
            sc.frame_set(f); up(); [feet[a.arm.name].append(rig.corners(a.arm)) for a in s.A]
        for a in s.A:
            fl = (a.k.get('plan') or {}).get('floor', 0.0); L = feet[a.arm.name]
            for j in range(1, len(L)):
                p, q = L[j - 1], L[j]; z = np.maximum(p[:, 2], q[:, 2]) - fl; on = z < .004
                if on.any(): v = float(np.hypot(*(q - p)[on, :2].T).max()) * 1000; v > 12 and note((a.arm.name, 'shoe slides'), s.f0 + j, round(v))
        for k, (n, a_, z_, v, w_) in sorted(bad.items(), key=lambda q: -q[1][3]): print('  ', *k, f'{v} mm, {n} frames {a_}-{z_}, worst {w_}')
        print('GATE', 'PASS' if not bad else f'FAIL {len(bad)}', f'{s.f0}-{s.f1}', flush=True); return bad
