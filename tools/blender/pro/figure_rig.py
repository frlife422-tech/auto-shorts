"""Motion for the cast (figure.py bodies): a mocap or idle base, the character's own tic on top, hand props kept level, and
secondary motion for every soft piece (aprons, coats, skirts, capes, hair, scarves), which is kept off the legs.

    perform(arm, clips, f0, f1, base='Idle_Loop', tic='wipe_hands', path=None, emo='happy', face_dir=...)
    settle(arm)            still pose: soft pieces hang right for the pose the actor is in (standing or seated)
"""
import math, os, sys
import bpy, numpy as np
from mathutils import Matrix, Quaternion, Vector
import blocky, chars, faces, fluid, hands
import stars
from wear import FIST

G = 9.81; FPS = 24.0
up = lambda: bpy.context.view_layer.update()


def chains(arm): return [dict(c) for c in arm.get('chains', [])]


# ------------------------------------------------------------------ arms by target (own IK: works on any posed torso)
def frame(arm, bone):
    """Rest space -> current pose of a bone, in armature space."""
    return arm.pose.bones[bone].matrix @ arm.data.bones[bone].matrix_local.inverted()


def basis(x, down):
    """Rotation whose X column is x and whose -Y column is as close as possible to `down` (the thumb side)."""
    x = x.normalized(); y = -(down - x * down.dot(x))
    if y.length < 1e-4: y = x.orthogonal()
    y.normalize(); z = x.cross(y); return Matrix((x, y, z)).transposed()


def ik(arm, side, target, pole=None, thumb=None, hand=None, off=None):
    """Put the middle of the fist (or of the object in it) on `target` (armature space). thumb: where the thumb side points; hand: finger direction."""
    gz = arm[f'gz_{side}'] if off is None and f'gz_{side}' in arm else 0.0
    if gz:                                                                       # a held thing lies under the palm: aim the wrist so that the thing, not the palm, meets the target
        T = Vector(target)
        for _ in range(1 if hand is not None else 2): ik(arm, side, T, pole, thumb, hand, 0); R = arm.pose.bones[f'hand_{side}'].matrix.to_3x3() @ arm.data.bones[f'hand_{side}'].matrix_local.to_3x3().inverted(); T = Vector(target) + R @ Vector((0, -arm[f'gy_{side}'], gz))
        return ik(arm, side, T, pole, thumb, hand, 0)
    P, R = arm.pose.bones, arm.data.bones; sg = 1 if side == 'l' else -1; S = P[f'upperarm_{side}'].matrix.translation.copy(); a = (R[f'lowerarm_{side}'].head_local - R[f'upperarm_{side}'].head_local).length; hl = arm['fist'] if 'fist' in arm else 0.07; b0 = (R[f'hand_{side}'].head_local - R[f'lowerarm_{side}'].head_local).length; T = Vector(target)
    if hand is not None: T = T - Vector(hand).normalized() * hl; b = b0
    else: b = b0 + hl
    d = T - S; ln = min(d.length, a + b - 1e-3); ln = max(ln, abs(a - b) + 0.02); dn = d.normalized(); pole = Vector(pole if pole is not None else (0.5 * sg, 0.45, -0.8)); x = (a * a - b * b + ln * ln) / (2 * ln); h = math.sqrt(max(0.0, a * a - x * x)); p = pole - dn * pole.dot(dn); p = p.normalized() if p.length > 1e-5 else Vector((0, 0, -1)); H = S + dn * ln; p = clear(arm, side, S, dn, x, h, p, H); E = S + dn * x + p * h; U = (E - S).normalized(); F = (H - E).normalized()
    t = Vector(thumb) if thumb is not None else Vector((0, 0, 1)) if abs(F.z) < 0.75 else Vector((0, -1, 0)); R_ = basis(F * sg, t)
    # the upper arm carries the roll of the forearm over the elbow: square arms never show the corners of one half beside the other
    set3(arm, f'upperarm_{side}', S, F.rotation_difference(U).to_matrix() @ R_); up(); set3(arm, f'lowerarm_{side}', E, R_); up(); K = Vector(hand).normalized() if hand is not None else F; set3(arm, f'hand_{side}', P[f'hand_{side}'].matrix.translation.copy(), basis(K * sg, t)); up()


def trunk(arm):
    """Trunk boxes in spine_02 rest space: [(lo, hi), ...] (chest with its taper taken at the widest, stomach)."""
    if arm.name not in _TR:
        out = []
        for o in arm.children:
            if o.type == 'MESH' and o.parent_type == 'BONE' and o.parent_bone == 'spine_02' and o.name.split('.')[0] in (arm.name + '_torso', arm.name + '_torso_belly'): M = arm.data.bones['spine_02'].matrix_local @ _rest(arm, o); P = np.array([M @ Vector(c) for c in o.bound_box]); out.append((P.min(0), P.max(0)))
        _TR[arm.name] = out
    return _TR[arm.name]


def depth(arm, P, rad):
    """How deep (m) spheres of radius rad at P (armature space, n x 3) sit in the trunk, summed; and the deepest one."""
    Mi = np.array(frame(arm, 'spine_02').inverted()); q = P @ Mi[:3, :3].T + Mi[:3, 3]; d = np.zeros(len(P))
    for lo, hi in trunk(arm): d = np.maximum(d, np.minimum(q - lo + rad, hi - q + rad).min(1))
    return float(d.sum()), float(d.max())


def clear(arm, side, S, dn, x, h, p, H):
    """Swing the elbow round the shoulder-hand line to the angle nearest the wished one that keeps the arm out of the trunk."""
    if h < 0.01 or not trunk(arm): return p
    rad = arm['aw'] * 0.40 if 'aw' in arm else 0.06; best = None; k = f'sw_{side}'; last = Vector(arm[k]) if k in arm else None
    for i in range(-12, 13):
        a = math.radians(11 * i); q = Quaternion(dn, a) @ p; E = S + dn * x + q * h; P = np.array([S.lerp(E, t) for t in (.55, .8, 1.0)] + [E.lerp(H, t) for t in (.3, .6, .85)]); c = depth(arm, P, rad)[0] * 14 + abs(a) * 0.35 + (0.25 * (q - last).length if last is not None else 0)
        if best is None or c < best[0]: best = (c, q)
    arm[k] = tuple(best[1]); return best[1]


_TR = {}


def set3(arm, bone, at, R3): arm.pose.bones[bone].matrix = Matrix.Translation(at) @ (R3 @ arm.data.bones[bone].matrix_local.to_3x3()).to_4x4()


def turn(arm, bone, pitch=0.0, yaw=0.0, roll=0.0):
    """Turn a bone on top of its pose, about the actor's axes: pitch + looks down, yaw + looks to the actor's left, roll + tips to the left."""
    pb = arm.pose.bones[bone]; h = pb.matrix.translation.copy(); R = Matrix.Rotation(math.radians(yaw), 4, 'Z') @ Matrix.Rotation(math.radians(pitch), 4, 'X') @ Matrix.Rotation(math.radians(roll), 4, 'Y'); pb.matrix = Matrix.Translation(h) @ R @ Matrix.Translation(-h) @ pb.matrix; up()


# ------------------------------------------------------------------ secondary motion
def _pts(arm):
    """Points of the leg blocks (rest space per bone) that soft pieces must clear."""
    out = {}
    for sd in 'lr':
        L = []
        for o in arm.children:
            if o.type == 'MESH' and o.parent_type == 'BONE' and o.parent_bone in (f'thigh_{sd}', f'calf_{sd}') and any(k in o.name for k in ('thigh', 'calf', 'kneecap', 'shorts', 'kneepad')): B = [Vector(c) for c in o.bound_box]; lo = Vector([min(v[i] for v in B) for i in range(3)]); hi = Vector([max(v[i] for v in B) for i in range(3)]); L.append((o, [Vector((lo.x + (hi.x - lo.x) * a, lo.y + (hi.y - lo.y) * b, lo.z + (hi.z - lo.z) * c)) for a in (0.1, 0.9) for b in (0.06, 0.94) for c in (0, .25, .5, .75, 1)]))
        out[sd] = L
    return out


def _limits(arm, ch, R, H, pts, fwd, side, upv, theta):
    """Smallest forward (front pieces) or largest forward (= smallest backward, back pieces) angle that clears the legs, per bone."""
    n = len(ch['bones']); sl = ch['len'] / n; sgn = 1 if ch['kind'] == 'front' else -1; out = []; h = H.copy(); off = ch['off'] - 0.020
    P = [q for sd in ch['legs'] for q in pts[sd]]; prev = 0.0
    for i in range(n):
        need = -9.0
        for q in P:
            d = q - h; dy, dz = sgn * d.dot(fwd), -d.dot(upv)
            if dz > sl * 1.35 or dz < -0.10 or (dz < 0.03 and dy < off + 0.02): continue
            need = max(need, math.atan2(dy - off, max(dz, 0.012)))
        a = max(need, 0.0 if i == 0 else -9.0); a = min(a, math.radians(100)); out.append(a); a = max(a, sgn * theta[i]); h = h + (fwd * sgn * math.sin(a) - upv * math.cos(a)) * sl
    return out


def _apply(arm, ch, th, ph):
    """Absolute swing (th forward, ph to the actor's left, per bone) -> local bone rotations."""
    a = b = 0.0
    for i, nm in enumerate(ch['bones']): pb = arm.pose.bones[nm]; pb.rotation_quaternion = Quaternion((1, 0, 0), -(th[i] - a)) @ Quaternion((0, 0, 1), -(ph[i] - b)); a, b = th[i], ph[i]


class Sway:
    """Damped pendulums, one per bone, driven by the hinge's own acceleration and the tilt of the body part it hangs from."""

    def __init__(s, arm): s.arm = arm; s.C = [dict(c, stiff=0.0) if c['name'] == arm.get('flat') else c for c in chains(arm)]; s.P = _pts(arm); s.st = {c['name']: dict(th=[0.0] * len(c['bones']), ph=[0.0] * len(c['bones']), vt=[0.0] * len(c['bones']), vp=[0.0] * len(c['bones']), H=None, V=None) for c in s.C}

    def step(s, dt=1 / FPS, still=False):
        arm = s.arm; Mw = arm.matrix_world; pts = {sd: [Mw @ frame(arm, o.parent_bone) @ (arm.matrix_world.inverted() @ Mw) @ (arm.data.bones[o.parent_bone].matrix_local @ _rest(arm, o)) @ v for o, L in s.P[sd] for v in L] for sd in 'lr'} if any(c['kind'] in ('front', 'back') for c in s.C) else None
        for c in s.C:
            D = Mw @ frame(arm, c['bone']); R = D.to_3x3(); H = D @ Vector(c['hinge']); fwd, side, u = (R @ Vector(v) for v in ((0, -1, 0), (1, 0, 0), (0, 0, 1))); fwd.normalize(); side.normalize(); u.normalize(); q = s.st[c['name']]; n = len(c['bones'])
            if q['H'] is None or still: A = Vector(); V = Vector()
            else: V = (H - q['H']) / dt; A = (V - q['V']) / dt if q['V'] is not None else Vector()
            if A.length > 60: A = A * (60 / A.length)
            q['H'], q['V'] = H.copy(), V.copy(); g = Vector((0, 0, -G)) - A * 0.85 - V * 0.9; k = c['stiff']; e_t = math.atan2(g.dot(fwd), max(0.5, -g.dot(u))) * k; e_p = math.atan2(g.dot(side), max(0.5, -g.dot(u))) * k; kind = c['kind']; lim = 1.25 if kind in ('rear',) else 0.75
            lo = [-lim] * n; hi = [lim] * n
            if kind in ('front', 'back'):
                L = _limits(arm, c, R, H, pts, fwd, side, u, q['th']); lo, hi = (L, [1.9] * n) if kind == 'front' else ([-1.2] * n, [-x for x in L])
            elif kind == 'chest': lo = [max(0.0, -e_t * 0)] * n
            elif kind == 'rear': hi = [0.0] * n
            for i in range(n):
                w = c['w0'] * 3.0 / (1 + 0.28 * i); z = 0.32; tt = max(lo[i], min(hi[i], e_t)); m = 6
                if still: q['th'][i] = tt; q['ph'][i] = max(-0.7, min(0.7, e_p)) if kind not in ('front', 'back') else 0.0; continue
                for _ in range(m): h = dt / m; q['vt'][i] += (w * w * (tt - q['th'][i]) - 2 * z * w * q['vt'][i]) * h; q['th'][i] += q['vt'][i] * h; q['vp'][i] += (w * w * ((e_p if kind not in ('front', 'back') else 0.25 * e_p) - q['ph'][i]) - 2 * z * w * q['vp'][i]) * h; q['ph'][i] += q['vp'][i] * h
                if q['th'][i] < lo[i]: q['th'][i] = lo[i]; q['vt'][i] = max(0.0, q['vt'][i])
                if q['th'][i] > hi[i]: q['th'][i] = hi[i]; q['vt'][i] = min(0.0, q['vt'][i])
                q['ph'][i] = max(-0.7, min(0.7, q['ph'][i]))
            _apply(arm, c, q['th'], q['ph'])


_RM = {}


def _rest(arm, o):
    """Object matrix in its bone's rest space (constant for bone-parented blocks)."""
    k = (arm.name, o.name)
    if k not in _RM: b = arm.data.bones[o.parent_bone]; _RM[k] = Matrix.Translation((0, b.length, 0)) @ o.matrix_parent_inverse @ o.matrix_basis
    return _RM[k]


# ------------------------------------------------------------------ hand props and glasses
def level(arm):
    """The wrist keeps cups, bags, canes and umbrellas upright, cases along the leg, and points what is aimed; the object itself never leaves the fingers."""
    out = []; Mw = arm.matrix_world
    for o in arm.children:
        md = o.get('mode')
        if md in (None, 'fist', 'flat') or o.hide_render: continue
        if md == 'hug': o.matrix_world = Matrix.Translation(Mw @ (frame(arm, 'spine_02') @ Vector(o['hug']))) @ Matrix.Rotation(Mw.to_euler().z, 4, 'Z'); out.append(o); continue
        sd = o['held']; pb = arm.pose.bones[f'hand_{sd}']; B = arm.data.bones[f'hand_{sd}'].matrix_local.to_3x3(); G = Matrix([o['G'][i * 3:i * 3 + 3] for i in range(3)]); R = pb.matrix.to_3x3().normalized() @ B.inverted()
        if md == 'aim' and 'aim' in o: a = o['aim']; N = Matrix.Rotation(math.radians(a[1]), 3, 'Z') @ Matrix.Rotation(math.radians(a[0]), 3, 'X') @ G.transposed()
        elif md == 'aim': continue
        else:
            u = R @ G @ Vector((0, 0, 1)); a = u.angle(Vector((0, 0, 1)), 0.0)
            if a < 1e-4: continue
            q = u.rotation_difference(Vector((0, 0, 1))); q = Quaternion(q.axis, min(q.angle, math.radians(85))); N = q.to_matrix() @ R
        pb.matrix = Matrix.Translation(pb.matrix.translation) @ (N @ B).to_4x4()
    up(); return out


def fingers(arm, spec=None, k=1.0, base='relax'):
    """Close each hand on what it holds, else take the shape the tic asks for (spec['l' | 'r']['shape']); k = share of the way there from the present shape."""
    for sd in 'lr':
        if f'x_f00_{sd}' not in arm.pose.bones: continue
        o = next((c for c in arm.children if c.get('held') == sd and not c.hide_render and 'shape' in c), None); s = (spec or {}).get(sd) or {}
        T = hands.unpack(o['shape']) if o is not None else hands.SHAPES[s.get('shape') or base]
        if o is None and k < 1 and f'shape_{sd}' in arm: T = [tuple(a + (b - a) * k for a, b in zip(p, q)) for p, q in zip(hands.unpack(arm[f'shape_{sd}']), T)]
        hands.pose(arm, sd, T)


def slide(arm, k):
    """Glasses down the nose: k = 0 normal, 1 = low enough to look over them (sunglasses show the eyes)."""
    for o in arm.children:
        if o.get('slide'):
            if 'b0' not in o: o['b0'] = [x for r in o.matrix_basis for x in r]
            b0 = Matrix([o['b0'][i * 4:i * 4 + 4] for i in range(4)]); hs = blocky.SPEC[arm.name]['head'] * blocky.K; o.matrix_basis = b0 @ Matrix.Translation((0, -0.03 * k, -0.27 * hs * k)); return o


# ------------------------------------------------------------------ tics: t in seconds -> dict(r=, l=, head=, spine=, emo=, ...)
def W(x, a, b): x = max(0.0, min(1.0, (x - a) / (b - a))); return x * x * (3 - 2 * x)                    # smooth step


def hold(t, *k):
    """Piecewise smooth value: k = (time, value), ..."""
    if t <= k[0][0]: return k[0][1]
    for (a, x), (b, y) in zip(k[:-1], k[1:]):
        if t <= b: return x + (y - x) * W(t, a, b)
    return k[-1][1]


class Body:
    """Landmarks in rest space, for targets that fit any proportions."""

    def __init__(s, arm):
        sp = blocky.SPEC[arm.name]; K = blocky.K; s.L, s.TH, s.TW, s.TD, s.HS, s.AL, s.AW = (sp[k] * K for k in ('legLen', 'torsoH', 'torsoW', 'torsoD', 'head', 'armLen', 'armW')); s.top = s.L + s.TH; s.az = s.top - s.AW / 2; s.chin = s.top + .04; f = [v for o in arm.children if o.type == 'MESH' and o.parent_type == 'BONE' and o.parent_bone in ('spine_02', 'pelvis') and any(k in o.name for k in ('torso', 'apron', 'hips', 'jacket', 'vest')) for v in [(arm.matrix_world.inverted() @ o.matrix_world @ Vector(c)).y for c in o.bound_box]]; s.f = min(f) if f else -s.TD / 2; s.arm = arm
        h = [arm.matrix_world.inverted() @ o.matrix_world @ Vector(c) for o in arm.children if o.name.split('.')[0].endswith('_head') for c in o.bound_box]; s.hx, s.fy, s.crown = max(v.x for v in h), min(v.y for v in h), max(v.z for v in h); s.HH = s.crown - s.chin

    def front(s, x, z, d=0.0): return ('spine_02', (x * s.TW / 2, s.f - s.AW * 0.36 - d, s.L + z * s.TH))

    def face(s, x, z, d=0.0): return ('Head', (x * s.hx, s.fy - s.AW * 0.36 - d, s.chin + z * s.HH))

    def side(s, sg, z, out=0.0, y=0.0): return ('spine_02', (sg * (s.TW / 2 + s.AW * 0.55 + out), y, s.L + z * s.TH))

    def air(s, x, y, z): return (None, (x * s.TW / 2, s.f - y, s.L + z * s.TH))


def mixp(a, b, k):
    if a[0] != b[0]: k = 0.0 if k < 0.5 else 1.0
    return a if k <= 0 else b if k >= 1 else (a[0], tuple(x + (y - x) * k for x, y in zip(a[1], b[1])))


def rest_arm(b, sg, z=-0.14, out=0.03, y=0.05): return ('spine_02', (sg * (b.TW / 2 + b.AW * 0.62 + out), -y, b.L + z * b.TH))


UP, FWD, DN, IN_L, IN_R = (0, 0, 1), (0, -1, 0), (0, 0, -1), (-1, 0, 0), (1, 0, 0)


def T_wipe_hands(b, t):                                                          # Tony: both hands down the apron, twice, then a proud look up
    p = t % 3.4; z = hold(p, (0, .52), (.35, .2), (.7, .5), (1.05, .2), (1.4, .5), (1.75, .34), (3.4, .52)); s_ = 0.04 * math.sin(p * 9) * (p < 1.6); return dict(r=dict(p=b.front(-.40 + s_, z, .02), pole=(-1, .1, -.4), thumb=UP, hand=(.75, -.15, -.6)), l=dict(p=b.front(.40 + s_, hold(p, (0, .3), (.35, .5), (.7, .22), (1.05, .5), (1.4, .22), (1.75, .34), (3.4, .3)), .02), pole=(1, .1, -.4), thumb=UP, hand=(-.75, -.15, -.6)), head=(hold(p, (0, 10), (1.5, 12), (2.0, -6), (3.0, -6), (3.4, 10)), hold(p, (1.7, 0), (2.2, 14), (3.0, 14), (3.4, 0)), 0), emo='happy')


def T_fix_glasses(b, t):                                                          # Vó: glasses creep down, she pushes them back and peers
    p = t % 3.6; k = hold(p, (0, .0), (1.2, .62), (1.55, .62), (1.85, 0), (3.6, 0)); a = hold(p, (.9, 0), (1.4, 1), (2.0, 1), (2.6, 0)); return dict(r=dict(pole=(-.8, 0, -.8), thumb=UP, mix=(b.front(-.12, .24, .02), b.face(-1.0, .50 - .25 * k, .03), a)), l=dict(p=b.front(.10, .20, .0), pole=(1, .2, -.5), thumb=UP), head=(hold(p, (0, 4), (1.2, 12), (2.0, -3), (2.8, 6), (3.6, 4)), 5 * math.sin(p * 1.7), 3), slide=k, emo='happy')


def T_tap_clipboard(b, t): p = t % 2.6; tap = 0.035 * abs(math.sin(p * 11)) * (p < 1.3); return dict(l=dict(p=b.front(.16, .55, .16), pole=(1, .2, -.6), thumb=(0, -.35, 1), hand=(-.75, -.6, .1)), r=dict(p=b.front(-.10, .74, .24 + tap), pole=(-1, .1, -.4), thumb=UP, hand=(.62, -.35, -.62)), head=(hold(p, (0, 12), (1.3, 12), (1.6, -2), (2.3, -2), (2.6, 12)), hold(p, (1.3, 0), (1.7, -10), (2.6, 0)), 0), emo='angry')


def T_sip_coffee(b, t): p = t % 4.0; a = hold(p, (.3, 0), (.9, 1), (1.7, 1), (2.3, 0)); return dict(r=dict(mix=(b.front(-.42, .66, .15), b.face(-.24, .06, .055), a), pole=(-.9, .15, -.8), thumb=UP), l=dict(p=b.side(1, .06, .02, -.06), pole=(1, .5, .2), thumb=FWD, hand=(-.7, -.5, -.4)) if b.arm.get('key') == 'policial' else None, head=(hold(p, (.4, 2), (1.0, -7), (1.7, -7), (2.3, 2)), hold(p, (2.3, 0), (2.8, 22), (3.3, 22), (4, 0)), 0), emo='suspicious' if p > 2.2 else 'neutral', blink=1.0 if .95 < p < 1.6 else 0.0)


def T_late(b, t): p = t % 2.4; j = 0.012 * math.sin(t * 34); return dict(r=dict(p=b.front(-.30, .92, .24 + j), pole=(-.9, .2, -.8), thumb=UP, hand=(.45, -.75, .4)), l=dict(p=b.front(.45, .82, .16 + j), pole=(1, .3, -.6), thumb=UP, hand=(-.95, -.25, .1)), head=(14, hold(p, (0, -14), (.9, -14), (1.15, 26), (1.7, 26), (2.0, -14)), 0), bob=0.012 * abs(math.sin(t * 17)), emo='panic')


def T_clap(b, t): p = t % 2.8; c = abs(math.sin(p * 9.5)) if p < 1.35 else 0; g = .10 + .20 * c; return dict(r=dict(p=b.front(-g - .06, .72, .16), pole=(-1, .1, -.5), thumb=UP, hand=(.55, -.75, .35)), l=dict(p=b.front(g + .30, .56, .15), pole=(1, .2, -.6), thumb=(0, -.35, 1), hand=(-.6, -.75, .1)), head=(-3, 9 * math.sin(p * 2.2), 7 * math.sin(p * 4.5)), bob=.014 * c, emo='happy')


def T_kiss_biceps(b, t): p = t % 4.0; a = hold(p, (0, 0), (.5, 1), (3.2, 1), (3.8, 0)); q = hold(p, (.7, 0), (1.1, 1), (1.5, 1), (1.9, 0)); return dict(r=dict(mix=(rest_arm(b, -1), ('spine_02', (-(b.TW / 2 + b.AL * .46), -.12, b.top + b.AL * (.38 + .03 * math.sin(p * 14)))), a), pole=(-1, .1, -.35), thumb=(1, 0, .3)), l=dict(p=b.front(.62, .28, .10), pole=(1, .3, -.3), thumb=UP), head=(2 * q, -48 * q, -12 * q), spine=(0, -7 * a), emo='smug', blink=q if q > .9 else 0)


def T_shush_broom(b, t): p = t % 1.5; k = hold(p, (0, 0), (.22, 1), (.42, 0), (.6, 0), (.82, 1), (1.02, 0), (1.5, 0)); return dict(r=dict(p=('spine_02', (-(b.TW * .42), b.f - .20, b.L + b.TH * (.72 + .42 * k))), pole=(-1, .2, -.6), thumb=UP), l=dict(p=b.side(1, .06, .03, -.05), pole=(1, .5, .2), thumb=FWD, hand=(-.7, -.5, -.4)), head=(-24, 0, 4), spine=(-3, 0), emo='rage' if p < 1.0 else 'angry')


def T_snip(b, t): p = t % 2.6; s_ = .02 * math.sin(p * 26) * (p < 1.6); return dict(r=dict(p=b.front(-.30, 1.02 + .06 * math.sin(p * 3), .30 + s_), pole=(-1, .2, -.5), thumb=(.3, 0, 1), hand=(.35, -.85, .35)), l=dict(p=b.front(.34, .94, .26), pole=(1, .2, -.5), thumb=(-.2, 0, 1), hand=(-.45, -.8, .3)), head=(4, 12 * math.sin(p * 2.4), 11 * math.sin(p * 2.4 + .6)), spine=(0, 5 * math.sin(p * 2.4)), emo='smug')


def T_gum(b, t):                                                                 # Pipoqueiro: slow wiping, a bubble that grows, pops, dead eyes
    p = t % 4.2; g = hold(p, (1.0, .0), (2.6, 1), (2.75, 1.08), (2.79, 0), (4.2, 0)); return dict(r=dict(p=b.front(-.48 + .26 * math.sin(t * 1.9), .06, .24), pole=(-1, .2, -.4), thumb=(0, -1, .2), hand=(.1, -.95, -.15)), l=dict(p=b.front(.42, -.02, .10), pole=(1, .5, -.2), thumb=(0, -1, .1)), head=(hold(p, (0, 14), (1.2, 10), (2.7, 2), (2.85, 12), (4.2, 14)), 6 * math.sin(t * .8), 12), spine=(12, 0), gum=g, emo='shocked' if 2.78 < p < 3.02 else 'tired', vis='M' if g > .02 else ('M', 'rest')[int(t * 4) % 2])


def T_barker(b, t): p = t % 3.0; a = hold(p, (0, 1), (1.7, 1), (2.0, 0), (2.6, 0), (3.0, 1)); return dict(r=dict(mix=(b.front(-.55, .5, .16), b.face(-.10, -.02, .09), a), pole=(-1, .3, -.4), thumb=UP), aim=(hold(p, (0, 9), (1.7, 9), (2.0, -30), (2.6, -30), (3, 9)), -4), l=dict(p=('spine_02', (b.TW / 2 + b.AL * (.62 + .05 * math.sin(p * 4)), -.20, b.L + b.TH * (.92 + .22 * math.sin(p * 2.1)))), pole=(.4, .3, -1), thumb=UP, hand=(.8, -.35, .45)), head=(-5, 13 * math.sin(p * 2.1), 0), spine=(-5, 6 * math.sin(p * 2.1)), talk=a > .6, emo='happy')


def T_inspect(b, t): p = t % 4.0; q = hold(p, (0, .0), (.8, 1), (2.8, 1), (3.4, 0)); return dict(r=dict(mix=(b.front(-.30, .72, .17), b.face(-.36, -.02, .11), q), pole=(-1, .2, -.5), thumb=UP), l=dict(p=b.front(.42 + .03 * math.sin(t * 2.1), .70, .30), pole=(1, .2, -.5), thumb=(-.35, 0, 1), hand=(-.55, -.7, .35)), head=(hold(p, (0, 4), (.8, 11), (2.8, 11), (3.4, 4)), 6, 0), spine=(4 * q, 0), emo='suspicious' if q > .4 else 'smug', pupil=.7)


def T_maestro(b, t): w = t * 2.3; s1, s2 = math.sin(w), math.sin(w * .5 + .4); return dict(r=dict(p=('spine_02', (-(b.TW / 2 + b.AL * (.52 + .28 * s2)), -.26 - .10 * s1, b.L + b.TH * (1.02 + .36 * s1))), pole=(-.5, .4, -1), thumb=UP, hand=(-.55, -.45, .6)), l=dict(p=('spine_02', (b.TW / 2 + b.AL * (.52 - .28 * s2), -.26 + .10 * s1, b.L + b.TH * (1.02 - .36 * s1))), pole=(.5, .4, -1), thumb=UP, hand=(.55, -.45, .6)), head=(-9 + 5 * s1, 20 * s2, 7 * s1), spine=(-4, 5 * s2), emo='shocked' if s1 > .1 else 'happy', talk=True)


def T_radio_check(b, t):                                                          # Segurança: a statue; only one hand moves, then the glasses drop a little
    p = t % 5.0; a = hold(p, (.8, 0), (1.3, 1), (2.6, 1), (3.1, 0)); k = hold(p, (3.3, 0), (3.6, 1), (4.5, 1), (4.75, 0)); return dict(l=dict(mix=(b.side(1, -.10, .05, -.05), b.front(.68, .90, .115), a), pole=(1, .25, -.6), thumb=UP), r=dict(p=b.side(-1, -.10, .05, -.05), pole=(-1, .5, 0), thumb=FWD), head=(hold(p, (3.3, 0), (3.6, 9), (4.5, 9), (4.8, 0)), hold(p, (.9, 0), (1.3, 17), (2.6, 17), (3.1, 0)), 0), slide=k, still=True, emo='suspicious' if k > .3 else 'neutral', talk=1.4 < p < 2.5)


def T_epic(b, t): p = t % 4.0; a = hold(p, (1.6, 0), (1.85, 1), (3.3, 1), (3.7, 0)); k = hold(p, (2.1, 0), (2.4, 1), (3.1, 1), (3.35, 0)); return dict(r=dict(mix=(b.side(-1, .04, .08, -.06), ('spine_02', (-b.TW * .36, b.f - b.AL * .92, b.L + b.TH * .92)), a), pole=(-1, .35, -.2), thumb=(1, 0, .4)), l=dict(p=b.side(1, .04, .08, -.06), pole=(1, .5, .15), thumb=FWD, hand=(-.7, -.5, -.4)), head=(hold(p, (0, -6), (1.6, -6), (1.9, 5), (3.4, 5), (4, -6)), hold(p, (0, 24), (1.55, 24), (1.8, 0), (3.5, 0), (4, 24)), 0), spine=(-6, hold(p, (0, 15), (1.55, 15), (1.8, -8), (3.5, -8), (4, 15))), slide=.9 * k, still=True, emo='smug' if k > .4 else 'angry')


def T_scare(b, t): p = t % 3.6; a = hold(p, (0, 0), (.45, 1), (1.7, 1), (2.1, 0), (3.6, 0)); s_ = .04 * math.sin(t * 19) * a; q = .5 * (1 - a); return dict(r=dict(mix=(b.side(-1, .55, .14, -.22), ('spine_02', (-(b.TW / 2 + b.AL * .52), -.30 + s_, b.top + b.HS * .30)), a), pole=(-1, .2, -.5), thumb=(1, 0, 0), hand=(0, -.7, .7 * a - .1)), l=dict(mix=(b.side(1, .62 + .16 * math.sin(t * 9) * (1 - a), .16, -.26), ('spine_02', (b.TW / 2 + b.AL * .52, -.30 - s_, b.top + b.HS * .30)), a), pole=(1, .2, -.5), thumb=(-1, 0, 0), hand=(0, -.7, .7 - .1)), head=(-7 * a + 3, 0, 9 * q * math.sin(t * 4)), spine=(-5 * a, 0), bob=.03 * abs(math.sin(t * 6)) * (1 - a), vis='A' if a > .5 else None, emo='rage' if a > .5 else 'happy')


def T_eureka(b, t): p = t % 3.4; a = hold(p, (0, 0), (1.5, 0), (1.75, 1), (2.9, 1), (3.3, 0)); j = .02 * math.sin(t * 40) * (1 - a) * (p > .7); return dict(r=dict(mix=(b.front(-.18, .86, .24 + j), ('spine_02', (-(b.TW / 2 + .06), b.f - .20, b.top + b.HS * .95)), a), pole=(-1, .2, -.5), thumb=UP), l=dict(mix=(b.front(.42, .62, .17), ('spine_02', (b.TW / 2 + b.AL * .22, b.f - .14, b.top + b.HS * .45)), a), pole=(1, .2, -.5), thumb=(-.3, 0, 1), hand=(0, -.35, 1)), head=(hold(p, (0, 12), (1.5, 14), (1.75, -9), (3, -9), (3.4, 12)), 8 * math.sin(t * 6) * (1 - a), 6 * math.sin(t * 3)), bob=.035 * a * abs(math.sin(t * 9)), emo='happy' if a > .4 else 'scheming', talk=a > .4)


def T_phone(b, t): p = t % 3.0; return dict(r=dict(p=b.front(-.22, .82, .24), pole=(-.9, .2, -.8), thumb=UP, hand=(.3, -.8, .5)), head=(17, -4, 0), emo='tired')


def T_lookaround(b, t): p = t % 3.6; y = hold(p, (0, -26), (1.1, -26), (1.6, 26), (2.8, 26), (3.4, -26)); return dict(l=dict(p=b.front(.38, .74, .30), pole=(1, .2, -.6), thumb=UP, hand=(-.2, -.9, .35)), r=dict(p=b.front(-.52, .70, .24), pole=(-1, .2, -.5), thumb=UP, hand=(.3, -.75, .6)), head=(hold(p, (0, 12), (1.1, 12), (1.5, -6), (2.8, -6), (3.4, 12)), y * .6, 0), emo='shocked' if 1.4 < p < 3 else 'neutral')


def T_rock_baby(b, t): s_ = math.sin(t * 3.0); return dict(r=dict(p=b.front(-.34, .32, .11), pole=(-1, .2, -.5), thumb=UP, hand=(.8, -.55, .1)), l=dict(p=b.front(.34, .46, .13), pole=(1, .2, -.5), thumb=UP, hand=(-.8, -.55, .1)), head=(16, 4 * s_, 6 * s_), spine=(0, 5 * s_), emo='happy')


# -- the ten stars: the standing version of each signature gesture (the full-body scenes are in starclip.py)
def T_siu(b, t):                                                                  # Cris: arms thrown up, then swept down and back, chest out, held as if the crowd were there
    p = t % 4.0; u = hold(p, (0, 0), (.45, 1), (.72, 1), (.98, 0)); d = hold(p, (.72, 0), (1.0, 1), (3.1, 1), (3.7, 0)); up_ = lambda sg: ('spine_02', (sg * (b.TW / 2 + b.AL * .16), -.10, b.top + b.AL * .74)); dn = lambda sg: ('spine_02', (sg * (b.TW / 2 + b.AL * .46), .06, b.L + b.TH * .10))
    A = lambda sg: dict(mix=(up_(sg), dn(sg), d), pole=(sg, .4, .1), thumb=(0, -1, .2) if d > .5 else (-sg, 0, .2), hand=(sg * .55, .1, -.85) if d > .5 else None, shape='flat') if u + d > .5 else dict(mix=(rest_arm(b, sg), up_(sg), u), pole=(sg, .3, -.2), thumb=(0, -1, .2)); return dict(r=A(-1), l=A(1), head=(-9 * d, 0, 0), spine=(-9 * d + 3 * u, 0), emo='shocked' if u > .5 and d < .3 else 'smug' if p > 2.0 else 'happy', vis=('I' if p < 1.35 else 'U') if 1.0 < p < 2.0 else None, bob=.0)


def T_dribble(b, t):                                                              # Léo: eyes half shut, tiny touches, the ball never leaves the boot
    w = t * 6.2; s1 = math.sin(w); return dict(r=dict(p=b.side(-1, .16 + .05 * s1, .10, -.06), pole=(-1, .5, -.1), thumb=FWD, hand=(-.45, -.35, -.75)), l=dict(p=b.side(1, .16 - .05 * s1, .10, -.06), pole=(1, .5, -.1), thumb=FWD, hand=(.45, -.35, -.75)), head=(14, 10 * math.sin(w * .5), 3 * s1), spine=(5, 6 * s1), emo='tired' if t % 4 < 2.6 else 'smug', fx=dict(ball=(.05 * math.sin(w * .5), -.035 * abs(s1), 0)))


def T_faint(b, t):                                                                # Ney: back of the hand on the forehead, the other hand on the wrong place, sways, peeks to see who is looking
    p = t % 4.2; s_ = math.sin(p * 2.6); k = hold(p, (2.5, 0), (2.8, 1), (3.5, 1), (3.8, 0)); return dict(r=dict(p=b.face(-.16, .88, .035), pole=(-1, .1, .2), thumb=UP, hand=(.92, -.25, .28)), l=dict(p=b.front(.30, .60, .04), pole=(1, .2, -.5), thumb=UP, hand=(-.85, -.5, .1), shape='flat'), head=(-15 + 13 * k, 7 * s_ + 16 * k, -9 * (1 - k)), spine=(-9 + 6 * k, 5 * s_), emo='suspicious' if k > .4 else 'sad', vis='O' if k < .3 and p % 1.4 < .5 else None)


def T_popjet(b, t):                                                               # Capitão Ferro: hero pose, palms to the floor, the door goes "plim" at the worst moment
    p = t % 4.4; a = hold(p, (0, 0), (.5, 1), (3.6, 1), (4.2, 0)); d = hold(p, (1.6, 0), (1.85, 1), (3.3, 1), (3.7, 0)); j = .012 * math.sin(t * 38) * a * (1 - d); A = lambda sg: dict(mix=(rest_arm(b, sg), ('spine_02', (sg * (b.TW / 2 + b.AL * .52), -.04 + j, b.L + b.TH * .20)), a), pole=(sg, .6, .2), thumb=(-sg * .2, -1, 0), hand=(sg * .92, -.1, .22 * a - .2 * (1 - a)), shape='flat'); return dict(r=A(-1), l=A(1), head=(hold(p, (0, -4), (1.6, -8), (1.95, 24), (3.3, 24), (3.7, -4)), 0, 0), spine=(-5 * (1 - d), 0), emo='shocked' if 1.7 < p < 2.6 else 'smug', fx=dict(door=d), bob=.006 * a * abs(math.sin(t * 19)) * (1 - d))


def T_gumswing(b, t):                                                             # Garoto Aranha: throws the gum up, pulls, it comes back and sticks to the other hand too
    p = t % 3.8; a = hold(p, (0, 0), (.35, 1), (1.7, 1), (2.1, 0)); q = hold(p, (.7, 0), (1.0, 1), (1.25, .2), (1.5, 1), (1.7, .4)); k = hold(p, (2.2, 0), (2.5, 1), (3.3, 1), (3.7, 0)); sh = .035 * math.sin(t * 24) * k; return dict(r=dict(mix=(b.front(-.34, .56 + sh, .22), ('spine_02', (-(b.TW / 2 + .03), b.f - .10, b.top + b.AL * (.74 - .30 * q))), a), pole=(-1, .3, -.2), thumb=UP), l=dict(mix=(rest_arm(b, 1), b.front(.30, .60 - sh, .22), k), pole=(1, .2, -.5), thumb=UP), head=(-16 * a + 16 * k, 0, 6 * math.sin(t * 5) * k), spine=(-4 * a + 4 * k, 8 * a), emo='happy' if p < 2.1 else 'panic' if k > .5 else 'shocked', bob=.02 * q * a)


def T_capetrip(b, t):                                                             # Morcego: the voice, the chin, the torch... and a look behind for monsters
    p = t % 4.6; a = hold(p, (0, 0), (.6, 1), (2.0, 1), (2.3, 0)); y = hold(p, (2.3, 0), (2.55, 38), (3.1, 38), (3.35, -34), (4.0, -34), (4.4, 0)); j = .012 * math.sin(t * 36) * (p > 2.4); return dict(r=dict(p=b.front(-.60 + .003 * y, .70 + j, .26), pole=(-1, .3, -.4), thumb=UP), aim=(-4, -y * .9), l=dict(mix=(rest_arm(b, 1), b.face(.18, -.18, .16), a), pole=(1, .25, -.15), thumb=(0, .1, 1), hand=(-.96, -.25, .1)), head=(8 * a, y, 0), spine=(3, .25 * y), emo='angry' if p < 2.2 else 'panic')


def T_softsmash(b, t):                                                            # Brutamontes: both fists up to smash... then two fingers, very gently, and a sorry
    p = t % 4.6; a = hold(p, (0, 0), (.6, 1), (1.2, 1), (1.55, 0)); g = hold(p, (1.35, 0), (1.6, 1), (3.9, 1), (4.4, 0)); s_ = .05 * abs(math.sin(p * 7)) * (1.7 < p < 3.0); A = lambda sg: dict(mix=(b.front(sg * (.40 + 2.6 * a * (1 - a)), .34 + s_, .20 + .07 * b.AL + b.AL * 2.6 * a * (1 - a)), ('spine_02', (sg * b.TW * .46, -b.TD * .32, b.top + b.AL * .52)), a), pole=(sg, .3, -.3), thumb=UP if a > .4 else (-sg * .3, -.6, .6), hand=None if a > .4 else (-sg * .25, -.85, -.35)); return dict(r=A(-1), l=A(1), head=(hold(p, (0, 0), (.6, -14), (1.2, -14), (1.5, 24), (3.0, 24), (3.4, 6)), 0, 7 * g * math.sin(p * 2)), spine=(-8 * a + 11 * g, 0), emo='rage' if .35 < p < 1.3 else 'sad' if p < 3.0 and g > .3 else 'happy', vis='A' if .6 < p < 1.25 else None, fx=dict(bird=.10 * hold(p, (1.2, 0), (1.38, 1), (1.6, 0))))


def T_spell(b, t):                                                                # Harry: spiral with the wand, a flick, and the face of somebody who meant that
    p = t % 4.0; w = hold(p, (0, 0), (.3, 1), (1.5, 1), (1.7, 0)); r_ = .16 * w * (1 - .5 * min(1, p / 1.6)); f_ = hold(p, (1.55, 0), (1.72, 1), (2.3, 1), (2.9, .35), (4, 0)); c, s_ = math.cos(p * 9), math.sin(p * 9); return dict(r=dict(p=('spine_02', (-b.TW * .48 + r_ * c, b.f - .26 - .14 * f_, b.L + b.TH * (.80 + .10 * f_) + r_ * s_)), pole=(-1, .3, -.5), thumb=(0, -.85 - .3 * f_, .55 - .35 * f_)), l=dict(mix=(b.side(1, .30, .10, -.10), b.front(.34, .34, .06), hold(p, (2.4, 0), (2.8, 1), (3.7, 1), (4, 0))), pole=(1, .3, -.3), thumb=UP), head=(4 - 6 * f_, 8 * c * w, 5 * s_ * w), spine=(2, 7 * c * w), emo='happy' if p < 1.6 else 'shocked' if p < 2.4 else 'smug')


def T_loading(b, t):                                                              # Lorde Sombrio: the bar climbs, stops at 99%, and so does he: nothing moves but the little wheel
    p = t % 5.0; s_ = hold(p, (0, 0), (1.3, .72), (1.7, .72), (2.0, .89), (3.9, .89), (4.0, 1), (5, 1)); a = hold(p, (.2, 0), (1.6, 1), (4.6, 1), (5, 0)); return dict(r=dict(p=('spine_02', (-b.TW * .60, b.f - .26, b.L + b.TH * .62)), pole=(-1, .3, -.4), thumb=(-.28, -.30, 1)), l=dict(mix=(rest_arm(b, 1), ('spine_02', (b.TW * .30, b.f - b.AL * .80, b.L + b.TH * .90)), a), pole=(1, .3, -.2), thumb=UP, hand=(-.05, -1, .12), shape='point'), head=(6 * a, -5 * a, 0), spine=(4 * a, -7 * a), still=True, emo='angry' if p < 2.1 else 'suspicious' if p < 3.9 else 'rage', blink=0.0, fx=dict(saber=s_))


def T_charge(b, t):                                                               # Kakareko: three mouthfuls, a roar, and the bowl still in his hand
    p = t % 4.2; e = hold(p, (0, 0), (.25, 1), (.5, 0), (.75, 1), (1.0, 0), (1.25, 1), (1.55, 0)); k = hold(p, (1.6, 0), (2.0, 1), (3.5, 1), (4.0, 0)); j = .010 * math.sin(t * 41) * k; return dict(l=dict(mix=(b.front(.30, .62, .16), b.front(.80, .52 + j, .20), k), pole=(1, .3, -.5), thumb=(1, -.25, 0), hand=(-.30, -.95, .05)), r=dict(mix=(b.front(-.02, .93, .22), b.face(-.02, .10, .15), e), pole=(-1, .3, -.3), thumb=(.45, .1, .9), hand=(.85, -.15, .5)) if k < .05 else dict(p=b.side(-1, .52 + j, .16, -.22), pole=(-1, .5, -.4), thumb=UP), head=(10 * (1 - k) - 14 * k, 0, 0), spine=(4 - 10 * k, 0), emo='rage' if k > .4 else 'happy', vis='A' if k > .5 else ('M', 'rest')[int(t * 8) % 2], bob=.010 * k * abs(math.sin(t * 30)), fx=dict(eat=min(1.0, p / 1.6) if p < 3.9 else 0))


TICS = {k[2:]: v for k, v in list(globals().items()) if k.startswith('T_') and callable(v)}
HOLD = {   # default arm for a carried object while walking or idling (no tic): prop kind -> pose of that arm
    'coffee': lambda b, sg: dict(p=b.front(sg * .46, .60, .16), pole=(sg, .2, -.6), thumb=UP), 'boba': lambda b, sg: dict(p=b.front(sg * .46, .62, .16), pole=(sg, .2, -.6), thumb=UP), 'phone': lambda b, sg: dict(p=b.front(sg * .30, .80, .22), pole=(sg, .2, -.8), thumb=UP, hand=(-sg * .3, -.8, .5)), 'clipboard': lambda b, sg: dict(p=b.front(sg * .30, .50, .10), pole=(sg, .2, -.6), thumb=(0, -.35, 1), hand=(-sg * .75, -.6, .1)), 'flask': lambda b, sg: dict(p=b.front(sg * .40, .80, .20), pole=(sg, .2, -.6), thumb=UP), 'magnifier': lambda b, sg: dict(p=b.front(sg * .35, .70, .18), pole=(sg, .2, -.6), thumb=UP), 'tweezers': lambda b, sg: dict(p=b.front(sg * .3, .85, .25), pole=(sg, .2, -.6), thumb=UP), 'megaphone': lambda b, sg: dict(p=b.front(sg * .50, .55, .16), pole=(sg, .2, -.6), thumb=UP), 'shaker': lambda b, sg: dict(p=b.front(sg * .55, .52, .14), pole=(sg, .2, -.5), thumb=UP), 'popcorn': lambda b, sg: dict(p=b.front(sg * .34, .55, .17), pole=(sg, .2, -.6), thumb=UP), 'umbrella': lambda b, sg: dict(p=b.front(sg * .46, .74, .14), pole=(sg, .2, -.8), thumb=UP), 'map': lambda b, sg: dict(p=b.front(sg * .38, .74, .30), pole=(sg, .2, -.6), thumb=UP, hand=(-sg * .2, -.9, .35)), 'balloon': lambda b, sg: dict(p=b.front(sg * .75, .80, .10), pole=(sg, .3, -.7), thumb=UP), 'broom': lambda b, sg: dict(p=('spine_02', (sg * (b.TW * .5 + .06), b.f - .14, b.L + b.TH * .62)), pole=(sg, .2, -.6), thumb=UP), 'grocery': lambda b, sg: dict(p=b.front(sg * .22, .36, .16), pole=(sg, .3, -.6), thumb=UP, hand=(-sg * .8, -.6, .0)),
    'noodles': lambda b, sg: dict(p=b.front(sg * .55, .46, .16), pole=(sg, .3, -.5), thumb=(sg, -.25, 0), hand=(-sg * .30, -.95, .05)), 'torch': lambda b, sg: dict(p=b.front(sg * .60, .52, .20), pole=(sg, .3, -.4), thumb=UP), 'spellwand': lambda b, sg: dict(p=b.front(sg * .60, .50, .16), pole=(sg, .3, -.5), thumb=(0, -.7, .7)), 'saber': lambda b, sg: dict(p=b.side(sg, .06, .10, -.12), pole=(sg, .5, -.3), thumb=(0, -.85, .5)),
    'ball': lambda b, sg: dict(p=b.side(sg, .10, .12, -.10), pole=(sg, .6, -.2), thumb=FWD, hand=(-sg * .25, -.35, -.9)), 'board': lambda b, sg: dict(p=b.side(sg, .02, .05, -.02), pole=(sg, .4, -.4), thumb=FWD, hand=(0, -.12, -1)), 'case': lambda b, sg: dict(p=b.side(sg, -.30, .085, -.02), pole=(sg, .4, 0), thumb=FWD, hand=(0, 0, -1)), 'bag': lambda b, sg: dict(p=b.side(sg, -.24, .15, -.03), pole=(sg, .4, 0), thumb=FWD, hand=(0, 0, -1)), 'can': lambda b, sg: dict(p=b.side(sg, -.16, .12, -.10), pole=(sg, .5, 0), thumb=FWD, hand=(0, -.1, -1)), 'cane': lambda b, sg: dict(p=b.side(sg, .02, .07, -.20), pole=(sg, .5, -.1), thumb=UP, hand=(0, -1, -.15)), 'scissors': lambda b, sg: dict(p=b.front(sg * .40, .80, .22), pole=(sg, .2, -.5), thumb=UP), 'comb': lambda b, sg: dict(p=b.front(sg * .40, .72, .20), pole=(sg, .2, -.5), thumb=UP), 'rag': lambda b, sg: dict(p=b.side(sg, -.05, .06, -.06), pole=(sg, .4, 0), thumb=FWD)}
SWING = {'case', 'bag', 'can', 'board'}                                           # carried low: the arm keeps a little of the walk's swing


def target(arm, s):
    """Where a spec wants the hand, in armature space."""
    pt = lambda q: pt(q[1]).lerp(pt(q[2]), q[3]) if q[0] == 'mix' else (frame(arm, q[0]) if q[0] else Matrix()) @ Vector(q[1])
    if 'mix' not in s: return pt(s['p'])
    a, b, k = s['mix']; T = pt(a).lerp(pt(b), k); T.y -= 0.05 * math.sin(math.pi * k); return T     # arcs forward, round the chest


def arm_to(arm, side, s):
    """Resolve one arm spec from a tic: p or mix=(p0, p1, k) are (bone or None, rest point)."""
    T = target(arm, s); flow = fluid.FLOW.get(arm.name)
    if flow: T = flow.hand(sys.modules[__name__], side, T, s)
    o = next((c for c in arm.children if c.get('held') == side and c.get('grip') and not c.hide_render), None)
    if o is not None and o['grip'] == 'plate' and o['mode'] == 'fist': sg = 1 if side == 'l' else -1; s = dict(s, hand=(-sg * .88, -.30, .16), thumb=(-sg * .16, -.12 if o['kind'] == 'clipboard' else -.30, 1))
    elif o is not None and o['mode'] == 'up' and o['grip'] == 'post' and s.get('hand') is None: ik(arm, side, T, s.get('pole'), s.get('thumb')); v = arm.pose.bones[f'hand_{side}'].head - arm.pose.bones[f'lowerarm_{side}'].head; v.z *= .15; s = dict(s, hand=tuple(v.normalized() if v.length > .02 else (0, -1, 0)), thumb=UP)
    up_ = arm.pose.bones[f'upperarm_{side}']; F = frame(arm, 'spine_02').to_3x3(); sg = 1 if side == 'l' else -1; S0 = up_.matrix.translation.copy(); push = 0.0; aw = arm['aw']
    for k in range(9):
        if push: up_.matrix = Matrix.Translation(F @ Vector((0, -push, 0))) @ _at(up_.matrix, S0); up()
        ik(arm, side, T, s.get('pole'), s.get('thumb'), s.get('hand')); P = arm.pose.bones; E, H = P[f'lowerarm_{side}'].head, P[f'hand_{side}'].head; q = np.array([E.lerp(H, t) for t in (0, .25, .5, .75, 1)]); d = depth(arm, q, aw * .40)[1]
        if d < 0.010: break
        if push < aw * .55: push = min(aw * .55, push + max(d * 1.2, aw * .12))                       # the shoulder comes forward first, as a real one does
        else: T = T + F @ Vector((sg * d * .8, -d * .9, 0))                                      # then the hand stops short of the centre line


def _at(M, p): M = M.copy(); M.translation = p; return M


def wide(arm, deg):
    """Swing hanging arms outwards so they clear wide clothes and bellies."""
    for sd, sg in (('l', 1), ('r', -1)):
        pb = arm.pose.bones[f'upperarm_{sd}']; h = pb.matrix.translation.copy(); pb.matrix = Matrix.Translation(h) @ Matrix.Rotation(math.radians(-sg * deg), 4, 'Y') @ Matrix.Translation(-h) @ pb.matrix; up()


def overlay(arm, b, spec, posture, t):
    """Apply posture, head, spine and arm targets for one instant. spec may be None (only carried things)."""
    sp = (spec or {}).get('spine', (0, 0)); pi = sp[0] + posture.get('hunch', 0) * .6 + posture.get('slouch', 0) * .5 - posture.get('chestout', 0)
    if abs(pi) + abs(sp[1]) > .01 or (spec or {}).get('tilt'): turn(arm, 'spine_02', pi, sp[1], (spec or {}).get('tilt', 0.0))
    if posture.get('hunch') or posture.get('slouch'): turn(arm, 'neck_01', posture.get('hunch', 0) * .3)
    if spec and 'head' in spec: h = spec['head']; turn(arm, 'Head', *h)
    held = {o['held']: o for o in arm.children if o.get('held') and not o.hide_render}
    for sd, sg in (('l', 1), ('r', -1)):
        s = (spec or {}).get(sd); o = held.get(sd)
        if s is None and o is not None and o['kind'].split('_')[-1].split('.')[0] in HOLD:
            k = o['kind'].split('_')[-1].split('.')[0]; s = HOLD[k](b, sg)
            if k in SWING: q = s['p']; y = (frame(arm, 'spine_02').inverted() @ arm.pose.bones[f'hand_{sd}'].matrix.translation).y; s['p'] = (q[0], (q[1][0], q[1][1] + .35 * y, q[1][2]))
        if s:
            arm_to(arm, sd, s)
            if arm.name in fluid.FLOW and not s.get('stiff'): fluid.FLOW[arm.name].wrist(sys.modules[__name__], sd)
    fingers(arm, spec, .3)
    if spec and spec.get('aim'):
        for o in arm.children:
            if o.get('mode') == 'aim': o['aim'] = [float(x) for x in spec['aim']]


def prepare(arm):
    b = Body(arm); arm['fist'] = hands.GX * arm['ha'] if 'ha' in arm else b.AW * 0.72 * 0.47; arm['aw'] = b.AW; [arm.pop(k) for k in ('sw_l', 'sw_r') if k in arm]; _TR.pop(arm.name, None); [_RM.pop(k) for k in list(_RM) if k[0] == arm.name]
    for o in arm.children:
        if o.get('mode') == 'hug': o['hug'] = [b.TW * .16, b.f - .105, b.L + b.TH * .56]
    return b


def settle(arm, seated=False):
    """Still pose: soft pieces rest on the legs, level props level. Seated actors tuck the back pieces under them."""
    up(); s = Sway(arm)
    for _ in range(3): s.step(still=True); up()
    if seated:
        for c in s.C:
            if c['kind'] == 'front': lap(arm, c)
            if c['kind'] in ('back',) or (c['kind'] == 'rear' and c['len'] > .5): [setattr(arm.pose.bones[n], 'scale', (1, .06, 1)) for n in c['bones']]
        up()
    level(arm); up(); return s


def lap(arm, c):
    """Front piece of a seated actor: lies on top of the thighs and folds down over the knees; its side folds hang beside them."""
    P = arm.pose.bones; top = -9; knee = 9
    for sd in c['legs']:
        for o in arm.children:
            if o.type == 'MESH' and o.parent_type == 'BONE' and o.parent_bone in (f'thigh_{sd}', f'calf_{sd}') and any(k in o.name for k in ('thigh', 'shorts', 'pant', 'knee', 'calf')): M = arm.matrix_world.inverted() @ o.matrix_world; Q = [M @ Vector(v) for v in o.bound_box]; top = max(top, max(v.z for v in Q)); knee = min(knee, min(v.y for v in Q))
    k = .42 if c['off'] > .05 else 1.0; sl = c['len'] / len(c['bones']); h = Vector((c['hinge'][0], c['hinge'][1], top + .012 - c['off'] * k)); y = h.y; a = 1.57
    for nm in c['bones']:
        if y - sl * .5 < knee - .012: a = .10; y = min(y, knee - .012); h.y = y
        R = Matrix.Rotation(a, 3, 'X').inverted() @ arm.data.bones[nm].matrix_local.to_3x3(); P[nm].matrix = Matrix.Translation(h) @ R.to_4x4() @ Matrix.Diagonal((1, 1, k, 1)); up(); h = h + Vector((0, -math.sin(a), -math.cos(a))) * sl; y = h.y


POSTURE = ('hunch', 'slouch', 'chestout')


def posture(key):
    import cast
    return {k: cast.CAST[key][k] for k in POSTURE if k in cast.CAST.get(key, {})}


def _blend(A, B, k):
    """Mix two recorded poses [(bone, quaternion, location)]."""
    out = []
    for (n, q, l), (_, q2, l2) in zip(A, B): q2 = -q2 if q.dot(q2) < 0 else q2; out.append((n, q.slerp(q2, k), l.lerp(l2, k)))
    return out


def _snap(arm, soft=False): return [(p.name, p.rotation_quaternion.copy(), p.location.copy()) for p in arm.pose.bones if soft or not p.name.startswith('x_')]


def _put(arm, S):
    for n, q, l in S: p = arm.pose.bones[n]; p.rotation_quaternion = q; p.location = l
    for n in ("calf_l", "calf_r"): arm.pose.bones[n].scale = (1, 1, 1)


def soles(arm): return [o for o in arm.children if o.parent_type == 'BONE' and o.parent_bone.startswith(('foot', 'ball'))]


def corners(arm, O=None): return np.array([o.matrix_world @ Vector(c) for o in (O or soles(arm)) for c in o.bound_box])


def footing(arm, clips, walk):
    """Metres this body travels at each instant of the loop so that the point of the shoe that carries the weight does not move.
    Returns (gone(phase in frames) -> metres since phase 0, any number of loops; loop length in frames; metres per loop)."""
    act = blocky.play(arm, clips[walk]); sc = bpy.context.scene; a0, a1 = (int(x) for x in act.frame_range); O = soles(arm); keep = arm.matrix_world.copy(); arm.matrix_world = Matrix(); L = []
    for f in range(a0, a1 + 1): sc.frame_set(f); up(); L.append(corners(arm, O))
    arm.matrix_world = keep; C = [0.0]
    for p, q in zip(L, L[1:]): z = np.maximum(p[:, 2] - p[:, 2].min(), q[:, 2] - q[:, 2].min()); w = np.exp(-(z - z.min()) / .002); C.append(C[-1] + max(0.0, float((w * (q[:, 1] - p[:, 1])).sum() / w.sum())))
    n = a1 - a0; C = np.array(C)
    return (lambda ph: math.floor(ph / n) * C[-1] + float(np.interp(ph % n, np.arange(n + 1), C))), n, float(C[-1])


def lift(arm, sd, v):
    """Move one foot by the vector v (actor axes, metres) by bending the leg; the shoe keeps its angle."""
    P = arm.pose.bones; T, C, F = P[f'thigh_{sd}'], P[f'calf_{sd}'], P[f'foot_{sd}']; H, K, A = (p.matrix.translation.copy() for p in (T, C, F)); R = F.matrix.to_3x3(); G = A + Vector(v); a, b = (K - H).length, (A - K).length; D = G - H; d = min(D.length, (a + b) * .9999); u = D.normalized()
    bend = K - H - u * (K - H).dot(u); bend = bend.normalized() if bend.length > .004 else (Vector((0, -1, 0)) - u * Vector((0, -1, 0)).dot(u)).normalized(); x = (a * a - b * b + d * d) / (2 * d); K2 = H + u * x + bend * math.sqrt(max(0.0, a * a - x * x))
    T.matrix = Matrix.Translation(H) @ ((K - H).rotation_difference(K2 - H).to_matrix() @ T.matrix.to_3x3()).to_4x4(); up(); A1 = F.matrix.translation.copy(); K1 = C.matrix.translation.copy(); C.matrix = Matrix.Translation(K1) @ ((A1 - K1).rotation_difference(G - K1).to_matrix() @ C.matrix.to_3x3()).to_4x4(); up(); F.matrix = Matrix.Translation(F.matrix.translation) @ R.to_4x4(); up()


def step(arm, S, y, h, run=.30):
    """The ground is h higher before the line y (world) than beyond it: a pavement in front of a shop floor. Each shoe stands on its own level; it comes down only once its heel has cleared the edge."""
    g = {}
    for sd in 'lr': e = min((o.matrix_world @ Vector(c)).y for o in S if o.parent_bone.endswith('_' + sd) for c in o.bound_box); t = max(0.0, min(1.0, (e - y) / run)); g[sd] = h * (1 - t * t * (3 - 2 * t))
    r = min(g.values()); arm.location.z += r; up()
    for sd in 'lr':
        if g[sd] - r > .0005: lift(arm, sd, (0, 0, (g[sd] - r) / arm.scale.z))


def plant(arm, K, yaw, still=None, end=None, start=None, gap=.014, soft=3.0):
    """Lock the feet: K = pose per frame, yaw = degrees per frame. The body is carried by the shoe that bears the weight (its contact point does not move, in curves too)
    and the travelling shoe is lifted clear of the floor. still = frame index from which the root rests. Anchored at end (x, y) of the last frame or start of the first.
    Returns (poses, [(x, y)])."""
    keep = arm.matrix_world.copy(); arm.matrix_world = Matrix(); S = {sd: [o for o in soles(arm) if o.parent_bone.endswith('_' + sd)] for sd in 'lr'}; N = len(K); still = N if still is None else still; C = []; toe0 = {sd: arm.data.bones[f'foot_{sd}'].matrix_local.to_3x3().inverted() @ Vector((0, -1, 0)) for sd in 'lr'}
    toe = {sd: [] for sd in 'lr'}
    for p in K:
        _put(arm, p); up(); C.append({sd: corners(arm, S[sd]) for sd in 'lr'})
        for sd in 'lr': v = arm.pose.bones[f'foot_{sd}'].matrix.to_3x3() @ toe0[sd]; toe[sd].append(math.degrees(math.atan2(v.x, -v.y)))
    rot = [np.array(((math.cos(math.radians(a)), -math.sin(math.radians(a))), (math.sin(math.radians(a)), math.cos(math.radians(a))))) for a in yaw]; OPT = [None]; stand = [None]; last = None; TW = {sd: np.zeros(N) for sd in 'lr'}


    def back(f):
        opt = {}
        for sd in 'lr':
            p, q = C[f - 1][sd], C[f][sd]; z = np.maximum(p[:, 2], q[:, 2]); w = np.exp(-(z - z.min()) / .002); w /= w.sum(); opt[sd] = ((rot[f - 1] @ (w @ p[:, :2])) - (rot[f] @ (w @ q[:, :2])), z.min(), w @ (q[:, 1] - p[:, 1]))          # root step that keeps this shoe where it is, its height, its way back
        return opt
    for f in range(1, N): opt = back(f); cand = [sd for sd in 'lr' if opt[sd][2] > -.003] or ['l', 'r']; sd = min(cand, key=lambda q: opt[q][1] - (.004 if q == last else 0)); last = sd; stand.append(sd); OPT.append(opt)
    for _ in range(3):                                                             # nobody shifts weight for one or two frames
        i = 1
        while i < N:
            j = i
            while j < N and stand[j] == stand[i]: j += 1
            if j - i < 4 and i > 1 and j < N: stand[i:j] = [stand[i - 1]] * (j - i)
            i = j
    bear = lambda sd, g: g >= still - 1 or stand[g] == sd or (g + 1 < N and stand[g + 1] == sd)          # this shoe carries weight before or after frame g: it stays on the floor
    K = [list(p) for p in K]; far = 0.0
    for sd in 'lr':                                                                # the body turns over a shoe that keeps its heading: the leg turns in the hip, and swings to the next heading in the air
        hd = np.degrees(np.unwrap(np.radians(np.array(yaw) + np.array(toe[sd])))); on = [bear(sd, g) for g in range(N)]; tw = np.full(N, np.nan); i = 0
        while i < N:
            if not on[i]: i += 1; continue
            j = i
            while j < N and on[j]: j += 1
            goal = hd[-1] if j == N and still < N else hd[i:j].mean() if i else hd[j - 1] * .5 + hd[0] * .5; tw[i:j] = goal - hd[i:j]; i = j
        ok = ~np.isnan(tw)
        if not ok.any(): continue
        t_ = np.arange(N); I = t_[ok]; far = max(far, np.abs(tw[ok]).max())
        for g in t_[~ok]: a_, c_ = I[I < g], I[I > g]; tw[g] = tw[a_[-1]] + (tw[c_[0]] - tw[a_[-1]]) * W(g, a_[-1], c_[0]) if len(a_) and len(c_) else tw[(a_ if len(a_) else c_)[-1 if len(a_) else 0]]
        TW[sd] = np.clip(tw, -48, 48)
    arm['twist'] = float(far)
    for f, p in enumerate(K):
        if max(abs(TW[sd][f]) for sd in 'lr') < .05: continue
        _put(arm, p); up()
        for sd in 'lr': T = arm.pose.bones[f'thigh_{sd}']; T.matrix = Matrix.Translation(T.matrix.translation) @ (Matrix.Rotation(math.radians(TW[sd][f]), 3, 'Z') @ T.matrix.to_3x3()).to_4x4(); up()
        K[f] = _snap(arm); C[f] = {sd: corners(arm, S[sd]) for sd in 'lr'}
    OPT = [None] + [back(f) for f in range(1, N)]
    step = [np.zeros(2)] + [OPT[f][stand[f]][0] if f < still else np.zeros(2) for f in range(1, N)]
    X = np.cumsum(np.array(step), 0); X = X - X[-1] + np.array(end) if end is not None else X + np.array(start); need = {sd: np.zeros(N) for sd in 'lr'}
    for f in range(1, N):
        for sd in 'lr':
            if sd == stand[f] or f >= still: continue
            p, q = C[f - 1][sd], C[f][sd]; z = np.maximum(p[:, 2], q[:, 2]); on = z < z.min() + .010; v = np.hypot(*((X[f] + q[on, :2] @ rot[f].T) - (X[f - 1] + p[on, :2] @ rot[f - 1].T)).T).max(); g = min(C[g_][stand[f]][:, 2].min() for g_ in (f - 1, f)); n = max(0.0, g + gap * min(1.0, v / .03) - min(p[:, 2].min(), q[:, 2].min())) if v > .004 else 0.0
            for g_ in (f - 1, f):
                if not bear(sd, g_): need[sd][g_] = max(need[sd][g_], n)
    m = 12; g = np.exp(-.5 * (np.arange(-m, m + 1) / soft) ** 2); g /= g.sum(); pad = np.vstack([X[0] + (X[0] - X[m]) / m * np.arange(m, 0, -1)[:, None], X, X[-1] + ((X[-1] - X[-1 - m]) / m * np.arange(1, m + 1)[:, None] if still >= N else np.zeros((m, 2)))])
    H = np.stack([np.convolve(pad[:, i], g, 'valid') for i in (0, 1)], 1); H = H + (np.array(end) - H[-1] if end is not None else 0); out = []                                      # the hips travel smoothly; the legs reach for the locked shoes
    D = [rot[f].T @ (X[f] - H[f]) for f in range(N)]; sink = np.zeros(N)
    for f, p in enumerate(K):                                                      # where a leg would have to stretch, the hips sink instead (knees bend), a little before and after too
        if np.hypot(*D[f]) < .0003 and max(need['l'][f], need['r'][f]) < .0005: continue
        _put(arm, p); up(); P = arm.pose.bones
        for sd in 'lr':
            a_, k_, c_ = (P[f'{b}_{sd}'].matrix.translation for b in ('thigh', 'calf', 'foot')); r = .992 * ((k_ - a_).length + (c_ - k_).length); v = c_ - a_ + Vector((D[f][0], D[f][1], need[sd][f])); flat = math.hypot(v.x, v.y)
            if v.length > r and flat < r: sink[f] = max(sink[f], -v.z - math.sqrt(r * r - flat * flat))
    if sink.max() > 0: e = np.pad(sink, 6, 'edge'); e = np.array([max(e[g + o] * math.exp(-.5 * ((o - 6) / 3.0) ** 2) for o in range(13)) for g in range(N)]); sink = np.maximum(sink, np.convolve(np.pad(e, 2, 'edge'), [.1, .2, .4, .2, .1], 'valid'))
    for f, p in enumerate(K):
        d = D[f]; h = float(sink[f])
        if max(need['l'][f], need['r'][f], h) < .0005 and np.hypot(*d) < .0003: out.append(p); continue
        _put(arm, p); up()
        if h: m_ = arm.pose.bones['pelvis'].matrix.copy(); m_.translation.z -= h; arm.pose.bones['pelvis'].matrix = m_; up()
        [lift(arm, sd, (float(d[0]), float(d[1]), float(need[sd][f]) + h)) for sd in 'lr']; out.append(_snap(arm))
    X = H
    arm.matrix_world = keep; return out, [tuple(x) for x in X]


def cadence(n, m, speed): return min(1.8, max(.9, speed * n / m))               # playback rate that gives this many metres per frame


def stroll(arm, clips, f0, f1, at, speed=.045, walk='Walk_Loop', phase=0):
    """plan= for perform: a steady walk. at(metres since f0) -> (x, y, yaw)."""
    go, n, m = footing(arm, clips, walk); r = cadence(n, m, speed); act = arm.animation_data.action; a0 = act.frame_range[0]; sc = bpy.context.scene; K = []
    for f in range(f0, f1 + 1): q = a0 + (phase + (f - f0) * r) % n; sc.frame_set(int(q), subframe=q % 1); K.append(_snap(arm))
    A = [at(go(phase + (f - f0) * r) - go(phase)) for f in range(f0, f1 + 1)]; K, X = plant(arm, K, [a[2] for a in A], start=A[0][:2]); vx = (X[0][0] - X[2][0], X[0][1] - X[2][1])
    return dict(keep=K, path=lambda f: (*X[f - f0], A[f - f0][2]) if f >= f0 else (X[0][0] + vx[0] / 2 * (f0 - f), X[0][1] + vx[1] / 2 * (f0 - f), A[0][2]), lean=lambda f: 0.0, cue=10 ** 6, speed=r * m / n)


def entrance(arm, clips, f0, f1, start, mark, yaw, arrive, walk='Walk_Loop', idle='Idle_Loop', speed=.05, brake=16, depart=None):
    """Walk in on a curve, brake (over `brake` frames) and settle on the mark facing yaw. The feet drive the body (footing), so the planted shoe stays put.
    depart = frame on which a standing actor sets off (before it they stand still).
    Returns dict(keep=[pose per frame], path=f -> (x, y, yaw), lean=f -> degrees) for perform(plan=)."""
    go, n, m = footing(arm, clips, walk); rate = cadence(n, m, speed); d3 = Vector((math.sin(math.radians(yaw)), -math.cos(math.radians(yaw)))); p0, p3 = Vector(start), Vector(mark); L = (p3 - p0).length * .45; p2 = p3 - d3 * L; p1 = p0.lerp(p2, .5)
    bz = lambda t: p0 * (1 - t) ** 3 + p1 * 3 * t * (1 - t) ** 2 + p2 * 3 * t * t * (1 - t) + p3 * t ** 3; pts = [bz(i / 200) for i in range(201)]; acc = [0.0]
    for a, c in zip(pts, pts[1:]): acc.append(acc[-1] + (c - a).length)
    S = acc[-1]; sc = bpy.context.scene; feet = lambda: [arm.pose.bones[f'foot_{s}'].matrix.translation.copy() for s in 'lr']; F = range(f0, f1 + 1); act = blocky.play(arm, clips[idle]); ni = act.frame_range[1] - act.frame_range[0]; I = []
    for f in F: q = act.frame_range[0] + (f - f0) % ni; sc.frame_set(int(q), subframe=q % 1); I.append(_snap(arm))
    sc.frame_set(int(act.frame_range[0])); fi = feet(); act = blocky.play(arm, clips[walk]); a0 = act.frame_range[0]; best = (9e9, 0)
    for i in range(int(n)): sc.frame_set(int(a0) + i); best = min(best, (sum((a - c).length for a, c in zip(feet(), fi)), i))                # stop on the step that is closest to standing

    if depart is not None: t_ = arrive - depart - 4 - brake / 2; rate = max(1, round(rate * t_ / (n / 2))) * (n / 2) / t_                        # whole half-steps: the walk also starts from the passing pose, feet together

    def left(f):
        r = arrive - f; u = 99 if depart is None else f - depart
        if u < 8: r = arrive - depart - 4 - max(0, u) ** 2 / 16                                                                                 # the first 8 frames pick up speed
        return 0.0 if r <= 0 else rate * (r * r / (2 * brake) if r < brake else r - brake / 2)                       # loop frames still to go

    def dist(f): return S - (go(best[1]) - go(best[1] - left(f)))

    def path(f):
        s = dist(f)
        if s <= 0: d = (pts[1] - pts[0]).normalized(); p = pts[0] + d * s
        else: i = min(199, int(np.searchsorted(acc, s) - 1)) if s < S else 199; i = max(0, i); k = (s - acc[i]) / max(1e-9, acc[i + 1] - acc[i]); p = pts[i].lerp(pts[i + 1], min(1, k)); d = (bz(min(1, (i + k + 1) / 200)) - bz(max(0, (i + k - 1) / 200))).normalized()
        return p.x, p.y, math.degrees(math.atan2(d.x, -d.y))
    K = []
    for f, idl in zip(F, I):
        q = a0 + (best[1] - left(f)) % n; w = W(f, arrive - 4, arrive + 5)
        if w < 1: sc.frame_set(int(q), subframe=q % 1); K.append(_blend(_snap(arm), idl, w) if w else _snap(arm))
        else: K.append(idl)
        if depart is not None and f < depart + 7: K[-1] = _blend(idl, K[-1], W(f, depart, depart + 7))
    Y = np.degrees(np.unwrap([math.radians(path(f + 5)[2]) for f in F])); g_ = np.exp(-.5 * (np.arange(-14, 15) / 5.0) ** 2); Y = np.convolve(np.pad(Y, 14, 'edge'), g_ / g_.sum(), 'valid'); Y = [float(v) for v in Y]          # no snap turns, and the body turns a little ahead of the path
    K, X = plant(arm, K, Y, still=arrive + 6 - f0, end=mark); vx = (X[0][0] - X[2][0], X[0][1] - X[2][1]); route = lambda f: (*X[f - f0], Y[f - f0]) if f >= f0 else (X[0][0] + vx[0] / 2 * (f0 - f), X[0][1] + vx[1] / 2 * (f0 - f), Y[0])
    return dict(keep=K, path=route, speed=rate * m / n, lean=lambda f: 5 * W(f, arrive - 8, arrive) * (1 - W(f, arrive, arrive + 7)) - 3 * W(f, arrive + 1, arrive + 6) * (1 - W(f, arrive + 6, arrive + 14)))


def perform(arm, clips, f0, f1, base='Idle_Loop', tic=None, path=None, phase=0, speed=1.0, face_dir=None, emo=None, blink_seed=None, plan=None, hook=None):
    """Bake the performance as plain keys. path(f) -> (x, y, yaw degrees) moves the actor (walk speed is the caller's business: see stride()).
    plan = entrance() plus cue (frame on which the tic starts; the face changes 5 frames, 0.2 s, earlier), gaze=(first frame, yaw, pitch) towards a partner, react=emotion on seeing them, floor=height of the ground.
    hook(f, body) = last word on the pose of every frame, feet already on the ground (acts.py: hands on things, crouching, looking); what it returns (emo, vis, look, pupil...) goes to the face."""
    import cast, random
    sc = bpy.context.scene; key = arm.get('key', arm.name); look = cast.CAST.get(key, {}); b = prepare(arm); post = posture(key); act = blocky.play(arm, clips[base]); n = act.frame_range[1] - act.frame_range[0]; B = [p for p in arm.pose.bones if not p.name.startswith('x_')]; keep = []; f_ = TICS.get(tic)
    for f in range(f0, f1 + 1): q = act.frame_range[0] + ((f - f0) * speed + phase) % n; sc.frame_set(int(q), subframe=q % 1); keep.append([(p.name, p.rotation_quaternion.copy(), p.location.copy()) for p in B])
    if plan: keep, path = plan['keep'], plan['path']
    cue = plan.get('cue', f0) if plan else f0; gz = (plan or {}).get('gaze')
    arm.animation_data_clear(); sway = Sway(arm); rec = {p.name: [] for p in arm.pose.bones}; loc = {n: [] for n in ('pelvis', 'upperarm_l', 'upperarm_r', 'thigh_l', 'thigh_r', 'calf_l', 'calf_r', 'foot_l', 'foot_r')}; siz = {n: [] for n in ('calf_l', 'calf_r')}; root = []; objs = {}; st = {}; r = random.Random(blink_seed if blink_seed is not None else key); nb = r.uniform(.6, 2.0); first = None; still0 = keep[-1] if plan else keep[0]
    O_ = soles(arm)
    seq = list(range(f0 - 14, f1 + 1))                                           # a short run-in so the cloth starts settled
    for f in seq:
        i = max(0, f - f0); t = (f - cue) / FPS; k = W(f, cue - 2, cue + 7) if plan else 1.0; spec = f_(b, max(0.0, t)) if f_ and k > 0 else None; pose = keep[i]
        if spec and spec.get('still'): pose = _blend(pose, still0, k) if k < 1 else still0
        _put(arm, pose)
        if path: x, y, yaw = path(f); arm.location = (x, y, arm.location.z); arm.rotation_euler = (0, 0, math.radians(yaw))
        up(); bob = (spec or {}).get('bob', 0.0)
        if look.get('gap', 0) >= .02 or look.get('belly'): wide(arm, 5)
        if plan:
            ln = plan['lean'](f); g = (W(f, gz[0], gz[0] + 7) * (1 - W(f, cue - 3, cue + 6))) if gz else 0
            if abs(ln) > .01: turn(arm, 'spine_02', ln)
            if g: turn(arm, 'spine_02', 0, gz[1] * .22 * g); turn(arm, 'Head', gz[2] * g, gz[1] * .78 * g)
        if 0 < k < 1: Q = _snap(arm); overlay(arm, b, None, post, t); up(); A_ = _snap(arm); _put(arm, Q); up(); overlay(arm, b, spec, post, t); up(); _put(arm, _blend(A_, _snap(arm), k))
        else: overlay(arm, b, spec, post, t)
        up()
        if plan: arm.location.z = 0.0; up(); low = min((o.matrix_world @ Vector(c)).z for o in O_ for c in o.bound_box); arm.location.z = plan.get('floor', 0.0) - low; bob *= k; up()
        if plan and 'step' in plan: step(arm, O_, *plan['step'])
        hk = hook(f, b) if hook else None
        sway.step(); up(); L = level(arm)
        if f < f0: continue
        for p in arm.pose.bones: rec[p.name].append(p.rotation_quaternion.copy()); 
        for nm in loc: loc[nm].append(arm.pose.bones[nm].location.copy())
        for nm in siz: siz[nm].append(arm.pose.bones[nm].scale.copy())
        root.append((arm.location.copy(), arm.rotation_euler.z, bob))
        if spec and 'slide' in spec: L = L + [o for o in [slide(arm, spec['slide'])] if o]
        stars.fx(arm, spec, t, f)
        for o in arm.children:
            if o.get('gum'): k = max(.001, (spec or {}).get('gum', 0.0)); o.scale = (k,) * 3; o.keyframe_insert('scale', frame=f)
        for o in L: objs.setdefault(o.name, []).append((f, o.matrix_basis.copy()))
        if plan: t = (f - f0) / FPS; spec = f_(b, max(0.0, (f - cue) / FPS)) if f_ and f >= cue - 5 else None                          # the face leads the body
        if gz and f == gz[0]: nb = t                                             # a blink opens every turn of the head
        if t >= nb + .17: nb = t + r.uniform(1.6, 3.6)
        s = dict(emo=(spec or {}).get('emo') or (plan.get('react') if plan and gz and f >= gz[0] + 3 else None) or emo or look.get('emo', 'neutral'), blink=max((spec or {}).get('blink', 0.0), (0.5, 1.0, 1.0, .5)[int((t - nb) * FPS)] if nb <= t < nb + 4 / FPS else 0.0))
        if gz and gz[0] - 3 <= f < cue - 5: s['look'] = (max(-1, min(1, gz[1] / 28)), 0.0)
        if (spec or {}).get('pupil'): s['pupil'] = spec['pupil']
        if (spec or {}).get('talk'): s['vis'] = ('A', 'E', 'O', 'M', 'I', 'U', 'A', 'L')[int(t * 7.3 + r.random() * .4) % 8]; s['talk'] = .5
        elif (spec or {}).get('vis'): s['vis'] = spec['vis']
        if hk: s.update(hk)
        if (spec or {}).get('look'): s['look'] = spec['look']
        st[f] = s
    E_ = int(arm.get('thin', 1))                                                 # crowd: one key for every E_ frames, the caller has squeezed the time
    ad = arm.animation_data_create(); ad.action = bpy.data.actions.new(arm.name + '_perf')
    for nm, Q in rec.items():
        p = arm.pose.bones[nm]; prev = None
        for i, q in enumerate(Q):
            if prev is not None and prev.dot(q) < 0: q = -q
            p.rotation_quaternion = q; p.keyframe_insert('rotation_quaternion', frame=f0 + i * E_); prev = q
    for nm, LL in loc.items():
        for i, l in enumerate(LL): p = arm.pose.bones[nm]; p.location = l; p.keyframe_insert('location', frame=f0 + i * E_)
    for nm, LL in siz.items():                                                     # shins that stretch while somebody sits
        if max((v - Vector((1, 1, 1))).length for v in LL) < 1e-4: arm.pose.bones[nm].scale = (1, 1, 1); continue
        for i, v in enumerate(LL): p = arm.pose.bones[nm]; p.scale = v; p.keyframe_insert('scale', frame=f0 + i * E_)
    z0 = arm.location.z
    for i, (l, z, bob) in enumerate(root): arm.location = (l.x, l.y, (l.z if plan else z0) + bob); arm.keyframe_insert('location', frame=f0 + i * E_); arm.rotation_euler.z = z; arm.keyframe_insert('rotation_euler', index=2, frame=f0 + i * E_)
    for nm, L in objs.items():
        o = bpy.data.objects[nm]; o.rotation_mode = 'QUATERNION'; prev = None
        for f, M in L:
            l, q, _ = M.decompose(); q = -q if prev is not None and prev.dot(q) < 0 else q; prev = q; o.location = l; o.rotation_quaternion = q; o.keyframe_insert('location', frame=f0 + (f - f0) * E_); o.keyframe_insert('rotation_quaternion', frame=f0 + (f - f0) * E_)
    if E_ > 1: st = {f0 + i * E_ + q: v for i, v in enumerate(st[f] for f in range(f0, f1 + 1)) for q in range(E_)}
    if face_dir: blocky.face_track(arm, st, os.path.join(face_dir, arm.name), range(f0, f0 + (f1 - f0) * E_ + 1))
    return st


def pose_still(arm, clips, clip='Idle_Loop', frame_=10, tic=None, t=0.0, emo=None, look=(0, 0), wide_=True):
    """One frozen instant for stills and checks (keeps no action)."""
    import cast
    key = arm.get('key', arm.name); L = cast.CAST.get(key, {}); act = blocky.play(arm, clips[clip]); sc = bpy.context.scene; n = act.frame_range[1]; sc.frame_set(int(1 + frame_ % max(1, n))); q = [(p.name, p.rotation_quaternion.copy(), p.location.copy()) for p in arm.pose.bones if not p.name.startswith('x_')]; arm.animation_data_clear(); bpy.data.actions.remove(act)
    for nm, r, l in q: p = arm.pose.bones[nm]; p.rotation_quaternion = r; p.location = l
    up(); b = prepare(arm); spec = TICS[tic](b, t) if tic else None
    if wide_ and (L.get('gap', 0) >= .02 or L.get('belly')): wide(arm, 5)
    overlay(arm, b, spec, posture(key), t); up(); settle(arm)
    if spec and 'slide' in spec: slide(arm, spec['slide'])
    stars.fx(arm, spec, t)
    for o in arm.children:
        if o.get('gum'): o.scale = (max(.001, (spec or {}).get('gum', 0.0)),) * 3
    face(arm, emo or (spec or {}).get('emo') or L.get('emo', 'neutral'), look, blink=(spec or {}).get('blink', 0), vis=(spec or {}).get('vis') or 'rest'); up(); return spec


def face(arm, emo, look=(0, 0), **k):
    im = faces.draw(arm.name, emo=emo, look=look, **k); p = os.path.join(bpy.app.tempdir, f'{arm.name}_{emo}.png'); im.save(p); img = bpy.data.images.load(p); img.pack(); img.alpha_mode = 'STRAIGHT'; bpy.data.materials[arm['face_node']].node_tree.nodes['FACE'].image = img


def on_lap(arm, side, table=None):
    """Seated: the palm lies on the thigh (or on the cloth over it), measured against the mesh, so it neither hovers nor sinks in. table = (height of a table top, y of the palm) in the actor's space: the palm lies there instead. Returns the gap in metres."""
    from mathutils.bvhtree import BVHTree
    dg = bpy.context.evaluated_depsgraph_get(); Mi = arm.matrix_world.inverted(); sg = 1 if side == 'l' else -1; V, T = [], []; hi = -9; HB = ('hand', 'lowerarm', 'upperarm', 'clavicle', 'x_f', 'x_t', 'Head', 'neck'); P = arm.pose.bones

    def geo(o): e = o.evaluated_get(dg); m = e.to_mesh(); M = Mi @ o.matrix_world; v = [M @ x.co for x in m.vertices]; t = [tuple(p.vertices) for p in m.polygons]; e.to_mesh_clear(); return v, t
    for o in arm.children:                                                         # only what can lie under the palm: this leg and the front pieces over it
        if o.type == 'MESH' and not o.hide_render and (o.get('flap') or (o.parent_type == 'BONE' and o.parent_bone in (f'thigh_{side}', f'calf_{side}'))): v, t = geo(o); n = len(V); V += v; T += [tuple(i + n for i in q) for q in t]; hi = max([hi] + ([] if o.get('flap') else [q.z for q in v]))
    tree = BVHTree.FromPolygons(V, T); kn = P[f'calf_{side}'].matrix.translation; b = prepare(arm); LW = arm['dims'][2]; ha = arm['ha']; down = Vector((0, 0, -1)); hi = max(hi + .02, kn.z + LW * .5 + .12)          # the rays start above everything on this leg, ragged knees included
    top = (lambda x, y: table[0]) if table is not None else lambda x, y: next((h[0].z for h in [tree.ray_cast(Vector((x, y, hi)), down)] if h[0]), kn.z + LW * .5)
    mine = [o for o in arm.children if (o.get('fingers') and o.name.split('.')[0].endswith('_' + side)) or (o.type == 'MESH' and o.parent_type == 'BONE' and o.parent_bone == f'hand_{side}' and not o.get('held'))]
    own = {o.name for o in mine if o.get('fingers')}; thumb = (-sg * .6, .8, 0); best = None
    y0 = table[1] if table is not None else min(kn.y + LW * .05, b.f - ha * .42) + (.0 if side == 'l' else -.02)
    # thick cuffs touch the leg before the palm does: then the wrist goes outside the thigh, or the hand comes down steeper, until it is the palm that rests
    ways = [(sg * b.TW * .30, y0, (-sg * .45, -.70, -.62))] if table is not None else [(kn.x + sg * LW * q, y0 + ha * fy, (-sg * hx, -hy, -hz)) for q, fy, (hx, hy, hz) in
            ((.10, 0, (.80, .60, .10)), (.55, 0, (.92, .38, .10)), (.75, 0, (.95, .30, .10)), (.75, .25, (.90, .35, .25)), (.45, .25, (.70, .50, .50)), (.60, .3, (.75, .35, .55)))]

    def lay_down(x, y, hand):
        z = top(x, y) + ha * .3; gap = soft_ = 9.0; hand = Vector(hand).normalized()
        for _ in range(6):
            ik(arm, side, (x, y, z), (sg, .5, -.15) if table is None else (sg, -.1, 1.2), thumb, hand); hands.pose(arm, side, hands.SHAPES['flat']); up(); Q = [(v, o.name in own) for o in mine for v in geo(o)[0]]
            if table is not None: gap = soft_ = min(v.z for v, _ in Q) - table[0]
            else:
                D = [(v.z - h[0].z, w) for v, w in Q for h in [tree.ray_cast(Vector((v.x, v.y, hi)), down)] if h[0] and h[1].z > .5]; gap = min((d for d, _ in D), default=0.0); soft_ = min((d for d, w in D if w), default=9.0)
            if abs(gap - .001) < .0015: break
            z -= gap - .001
        return gap, soft_
    dg = bpy.context.evaluated_depsgraph_get()
    for w in ways:
        g, s_ = lay_down(*w)
        if best is None or s_ < best[0] - .004: best = (s_, w)
        if s_ < .02: break
    if best[1] is not w: g, s_ = lay_down(*best[1])
    if s_ > .03: print('LAP', arm.name, side, f'palm {s_ * 1000:.0f} mm above the leg')
    return s_


def clear_back(arm, z0, z1):
    """Seated: how far the trunk (hump, broad back, sash bow) reaches behind the backrest plane between two world heights: metres to move forward."""
    dg = bpy.context.evaluated_depsgraph_get(); a = arm.rotation_euler[2]; n = Vector((-math.sin(a), math.cos(a), 0)); m = -1e9
    for o in arm.children:
        if o.type != 'MESH' or o.hide_render or o.parent_type != 'BONE' or not (o.parent_bone.startswith('spine') or o.parent_bone == 'pelvis'): continue
        e = o.evaluated_get(dg); q = e.to_mesh(); P = [o.matrix_world @ x.co for x in q.vertices]; e.to_mesh_clear(); m = max([m] + [p.dot(n) for p in P if z0 < p.z < z1])
    return m


def sit_still(arm, clips, back, rz=0.0, seat=0.45, depth=0.45, floor=0.0, frame_=10, clip='Sitting_Idle_Loop', emo=None, look=(0, 0), high=0.55, left='lap', right='lap', rest='stool', table=None, **k):
    """Seat an actor: table = (world height of the table top, distance from the backrest to its near edge) for hands given as 'table'. back = world (x, y) on the backrest, seat and floor = world heights. rest = footrest for legs that do not reach: stool | pouf | crate | None (cars, high stools). Bags come off, soft pieces go over the lap."""
    import sitting
    for o in [o for o in arm.children if o.get('bag')]: bpy.data.objects.remove(o, do_unlink=True)
    act = blocky.play(arm, clips[clip]); sc = bpy.context.scene; sc.frame_set(int(1 + frame_ % max(1, act.frame_range[1]))); q = [(p.name, p.rotation_quaternion.copy(), p.location.copy()) for p in arm.pose.bones if not p.name.startswith('x_')]; arm.animation_data_clear(); bpy.data.actions.remove(act)
    for nm, r, l in q: p = arm.pose.bones[nm]; p.rotation_quaternion = r; p.location = l
    up(); prepare(arm); e = sitting.perch(arm, seat, depth, floor) if rest else 0.0; B0 = back; ra = math.radians(rz); back = (back[0] + math.sin(ra) * e, back[1] - math.cos(ra) * e); depth -= e; h = sitting.rest_height(arm, seat, depth, floor) if rest else 0.0; h = 0.0 if h > .34 else h; sitting.sit(arm, back, rz, seat, depth, floor + h, high=high, left=left, right=right, **k); up(); settle(arm, seated=True); up(); g_ = clear_back(arm, seat + .08, seat + .62) - (-math.sin(ra) * back[0] + math.cos(ra) * back[1]) if rest else 0.0; k_ = max(0.0, g_ + .006)
    if k_: arm.location.x += math.sin(ra) * k_; arm.location.y -= math.cos(ra) * k_; up()
    [on_lap(arm, q, None if w_ == 'lap' else ((table[0] - arm.location.z) / arm.scale.z, (arm.matrix_world.inverted() @ Vector((B0[0] + math.sin(ra) * (table[1] + .13), B0[1] - math.cos(ra) * (table[1] + .13), arm.location.z))).y)) for q, w_ in (('l', left), ('r', right)) if w_ in ('lap', 'table') and not any(c.get('held') in (q, 'hug') for c in arm.children)]; o = sitting.footrest(arm, h, floor, rest) if h else None; R_ = [o] if o else []; e > .03 and R_.append(sitting.cushion(arm, B0, rz, e, seat, arm['dims'][3] and max(.30, arm['dims'][4] * 2.4))); arm['rest'] = ','.join(x.name for x in R_); arm['seated'] = 1; face(arm, emo or arm.get('emo') or 'neutral', look); up()


def stride(arm, clips, base='Walk_Loop'):
    """Metres per frame at which this body's feet do not slide on the given loop."""
    import locomotion
    act = blocky.prep(arm, clips[base]); v, n = locomotion.stride_speed(arm, act); bpy.data.actions.remove(act); return v
