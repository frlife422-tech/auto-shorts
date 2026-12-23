"""Motion for the cast (figure.py bodies): a mocap or idle base, the character's own tic on top, hand props kept level, and
secondary motion for every soft piece (aprons, coats, skirts, capes, hair, scarves), which is kept off the legs.

    perform(arm, clips, f0, f1, base='Idle_Loop', tic='wipe_hands', path=None, emo='happy', face_dir=...)
    settle(arm)            still pose: soft pieces hang right for the pose the actor is in (standing or seated)
"""
import math, os
import bpy, numpy as np
from mathutils import Matrix, Quaternion, Vector
import blocky, chars, faces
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


def ik(arm, side, target, pole=None, thumb=None, hand=None):
    """Put the middle of the fist on `target` (armature space). thumb: where the thumb side points; hand: finger direction."""
    P, R = arm.pose.bones, arm.data.bones; sg = 1 if side == 'l' else -1; S = P[f'upperarm_{side}'].matrix.translation.copy(); a = (R[f'lowerarm_{side}'].head_local - R[f'upperarm_{side}'].head_local).length; hl = arm['fist'] if 'fist' in arm else 0.07; b0 = (R[f'hand_{side}'].head_local - R[f'lowerarm_{side}'].head_local).length; T = Vector(target)
    if hand is not None: T = T - Vector(hand).normalized() * hl; b = b0
    else: b = b0 + hl
    d = T - S; ln = min(d.length, a + b - 1e-3); ln = max(ln, abs(a - b) + 0.02); dn = d.normalized(); pole = Vector(pole if pole is not None else (0.5 * sg, 0.45, -0.8)); x = (a * a - b * b + ln * ln) / (2 * ln); h = math.sqrt(max(0.0, a * a - x * x)); p = pole - dn * pole.dot(dn); p = p.normalized() if p.length > 1e-5 else Vector((0, 0, -1)); H = S + dn * ln; p = clear(arm, side, S, dn, x, h, p, H); E = S + dn * x + p * h; U = (E - S).normalized(); F = (H - E).normalized()
    set3(arm, f'upperarm_{side}', S, basis(U * sg, F - U * F.dot(U) if F.cross(U).length > 0.1 else Vector((0, -1, 0)))); up(); t = Vector(thumb) if thumb is not None else Vector((0, 0, 1)) if abs(F.z) < 0.75 else Vector((0, -1, 0)); set3(arm, f'lowerarm_{side}', E, basis(F * sg, t)); up(); K = Vector(hand).normalized() if hand is not None else F; set3(arm, f'hand_{side}', P[f'hand_{side}'].matrix.translation.copy(), basis(K * sg, t)); up()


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

    def __init__(s, arm): s.arm = arm; s.C = chains(arm); s.P = _pts(arm); s.st = {c['name']: dict(th=[0.0] * len(c['bones']), ph=[0.0] * len(c['bones']), vt=[0.0] * len(c['bones']), vp=[0.0] * len(c['bones']), H=None, V=None) for c in s.C}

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
    """Props that must stay upright (cups, bags, canes, umbrellas), hang along the leg (cases) or lie flat."""
    out = []; Mw = arm.matrix_world; yaw = Matrix.Rotation(arm.matrix_world.to_euler().z, 3, 'Z')
    for o in arm.children:
        md = o.get('mode')
        if md in (None, 'fist') or o.hide_render: continue
        sd = o['held']; sg = 1 if sd == 'l' else -1; H = Mw @ frame(arm, f'hand_{sd}'); d = (H.to_3x3() @ Vector((sg, 0, 0))).normalized(); fist = Mw @ arm.pose.bones[f'hand_{sd}'].head + d * arm['fist']; at = fist + d * o['out']; R = yaw
        if md == 'side': R = yaw @ Matrix.Rotation(math.radians(90), 3, 'Z')
        if md == 'aim' and 'aim' in o: a = o['aim']; R = yaw @ Matrix.Rotation(math.radians(a[1]), 3, 'Z') @ Matrix.Rotation(math.radians(a[0]), 3, 'X')
        elif md == 'aim': R = H.to_3x3().normalized() @ FIST[sd]
        if md == 'hug': at = Mw @ (frame(arm, 'spine_02') @ Vector(o['hug']))
        o.matrix_world = Matrix.Translation(at) @ R.to_4x4(); out.append(o)
    return out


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
        sp = blocky.SPEC[arm.name]; K = blocky.K; s.L, s.TH, s.TW, s.TD, s.HS, s.AL, s.AW = (sp[k] * K for k in ('legLen', 'torsoH', 'torsoW', 'torsoD', 'head', 'armLen', 'armW')); s.top = s.L + s.TH; s.chin = s.top + .04; f = [v for o in arm.children if o.type == 'MESH' and o.parent_type == 'BONE' and o.parent_bone in ('spine_02', 'pelvis') and any(k in o.name for k in ('torso', 'apron', 'hips', 'jacket', 'vest')) for v in [(arm.matrix_world.inverted() @ o.matrix_world @ Vector(c)).y for c in o.bound_box]]; s.f = min(f) if f else -s.TD / 2; s.arm = arm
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


TICS = {k[2:]: v for k, v in list(globals().items()) if k.startswith('T_') and callable(v)}
HOLD = {   # default arm for a carried object while walking or idling (no tic): prop kind -> pose of that arm
    'coffee': lambda b, sg: dict(p=b.front(sg * .46, .60, .16), pole=(sg, .2, -.6), thumb=UP), 'boba': lambda b, sg: dict(p=b.front(sg * .46, .62, .16), pole=(sg, .2, -.6), thumb=UP), 'phone': lambda b, sg: dict(p=b.front(sg * .30, .80, .22), pole=(sg, .2, -.8), thumb=UP, hand=(-sg * .3, -.8, .5)), 'clipboard': lambda b, sg: dict(p=b.front(sg * .30, .50, .10), pole=(sg, .2, -.6), thumb=(0, -.35, 1), hand=(-sg * .75, -.6, .1)), 'flask': lambda b, sg: dict(p=b.front(sg * .40, .80, .20), pole=(sg, .2, -.6), thumb=UP), 'magnifier': lambda b, sg: dict(p=b.front(sg * .35, .70, .18), pole=(sg, .2, -.6), thumb=UP), 'tweezers': lambda b, sg: dict(p=b.front(sg * .3, .85, .25), pole=(sg, .2, -.6), thumb=UP), 'megaphone': lambda b, sg: dict(p=b.front(sg * .50, .55, .16), pole=(sg, .2, -.6), thumb=UP), 'shaker': lambda b, sg: dict(p=b.front(sg * .55, .52, .14), pole=(sg, .2, -.5), thumb=UP), 'popcorn': lambda b, sg: dict(p=b.front(sg * .34, .55, .17), pole=(sg, .2, -.6), thumb=UP), 'umbrella': lambda b, sg: dict(p=b.front(sg * .46, .74, .14), pole=(sg, .2, -.8), thumb=UP), 'map': lambda b, sg: dict(p=b.front(sg * .38, .74, .30), pole=(sg, .2, -.6), thumb=UP, hand=(-sg * .2, -.9, .35)), 'balloon': lambda b, sg: dict(p=b.front(sg * .75, .80, .10), pole=(sg, .3, -.7), thumb=UP), 'broom': lambda b, sg: dict(p=('spine_02', (sg * (b.TW * .5 + .06), b.f - .14, b.L + b.TH * .62)), pole=(sg, .2, -.6), thumb=UP), 'grocery': lambda b, sg: dict(p=b.front(sg * .22, .36, .16), pole=(sg, .3, -.6), thumb=UP, hand=(-sg * .8, -.6, .0)),
    'ball': lambda b, sg: dict(p=b.side(sg, .10, .12, -.10), pole=(sg, .6, -.2), thumb=FWD, hand=(-sg * .25, -.35, -.9)), 'board': lambda b, sg: dict(p=b.side(sg, .02, .05, -.02), pole=(sg, .4, -.4), thumb=FWD, hand=(0, -.12, -1)), 'case': lambda b, sg: dict(p=b.side(sg, -.30, .085, -.02), pole=(sg, .4, 0), thumb=FWD, hand=(0, 0, -1)), 'bag': lambda b, sg: dict(p=b.side(sg, -.24, .15, -.03), pole=(sg, .4, 0), thumb=FWD, hand=(0, 0, -1)), 'can': lambda b, sg: dict(p=b.side(sg, -.16, .12, -.10), pole=(sg, .5, 0), thumb=FWD, hand=(0, -.1, -1)), 'cane': lambda b, sg: dict(p=b.side(sg, .02, .07, -.20), pole=(sg, .5, -.1), thumb=UP, hand=(0, -1, -.15)), 'scissors': lambda b, sg: dict(p=b.front(sg * .40, .80, .22), pole=(sg, .2, -.5), thumb=UP), 'comb': lambda b, sg: dict(p=b.front(sg * .40, .72, .20), pole=(sg, .2, -.5), thumb=UP), 'rag': lambda b, sg: dict(p=b.side(sg, -.05, .06, -.06), pole=(sg, .4, 0), thumb=FWD)}
SWING = {'case', 'bag', 'can', 'board'}                                           # carried low: the arm keeps a little of the walk's swing


def arm_to(arm, side, s):
    """Resolve one arm spec from a tic: p or mix=(p0, p1, k) are (bone or None, rest point)."""
    pt = lambda q: (frame(arm, q[0]) if q[0] else Matrix()) @ Vector(q[1])
    if 'mix' in s: a, b, k = s['mix']; T = pt(a).lerp(pt(b), k); T.y -= 0.05 * math.sin(math.pi * k)     # arcs forward, round the chest
    else: T = pt(s['p'])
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
    if abs(pi) + abs(sp[1]) > .01: turn(arm, 'spine_02', pi, sp[1]); 
    if posture.get('hunch') or posture.get('slouch'): turn(arm, 'neck_01', posture.get('hunch', 0) * .3)
    if spec and 'head' in spec: h = spec['head']; turn(arm, 'Head', *h)
    held = {o['held']: o for o in arm.children if o.get('held') and not o.hide_render}
    for sd, sg in (('l', 1), ('r', -1)):
        s = (spec or {}).get(sd); o = held.get(sd)
        if s is None and o is not None and o['kind'].split('_')[-1].split('.')[0] in HOLD:
            k = o['kind'].split('_')[-1].split('.')[0]; s = HOLD[k](b, sg)
            if k in SWING: q = s['p']; y = (frame(arm, 'spine_02').inverted() @ arm.pose.bones[f'hand_{sd}'].matrix.translation).y; s['p'] = (q[0], (q[1][0], q[1][1] + .35 * y, q[1][2]))
        if s: arm_to(arm, sd, s)
    if spec and spec.get('aim'):
        for o in arm.children:
            if o.get('mode') == 'aim': o['aim'] = [float(x) for x in spec['aim']]


def prepare(arm):
    b = Body(arm); arm['fist'] = b.AW * 0.72 * 0.47; arm['aw'] = b.AW; [arm.pop(k) for k in ('sw_l', 'sw_r') if k in arm]; _TR.pop(arm.name, None); [_RM.pop(k) for k in list(_RM) if k[0] == arm.name]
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


def perform(arm, clips, f0, f1, base='Idle_Loop', tic=None, path=None, phase=0, speed=1.0, face_dir=None, emo=None, blink_seed=None):
    """Bake the performance as plain keys. path(f) -> (x, y, yaw degrees) moves the actor (walk speed is the caller's business: see stride())."""
    import cast, random
    sc = bpy.context.scene; key = arm.get('key', arm.name); look = cast.CAST.get(key, {}); b = prepare(arm); post = posture(key); act = blocky.play(arm, clips[base]); n = act.frame_range[1] - act.frame_range[0]; B = [p for p in arm.pose.bones if not p.name.startswith('x_')]; keep = []; f_ = TICS.get(tic)
    for f in range(f0, f1 + 1): q = act.frame_range[0] + ((f - f0) * speed + phase) % n; sc.frame_set(int(q), subframe=q % 1); keep.append([(p.name, p.rotation_quaternion.copy(), p.location.copy()) for p in B])
    arm.animation_data_clear(); sway = Sway(arm); rec = {p.name: [] for p in arm.pose.bones}; loc = {n: [] for n in ('pelvis', 'upperarm_l', 'upperarm_r')}; root = []; objs = {}; st = {}; r = random.Random(blink_seed if blink_seed is not None else key); nb = r.uniform(.6, 2.0); first = None; still0 = keep[0]
    seq = list(range(f0 - 14, f1 + 1))                                           # a short run-in so the cloth starts settled
    for f in seq:
        i = max(0, f - f0); t = (f - f0) / FPS; spec = f_(b, t % 1e6 if t >= 0 else 0.0) if f_ else None; pose = still0 if spec and spec.get('still') else keep[i]
        for nm, q, l in pose: p = arm.pose.bones[nm]; p.rotation_quaternion = q; p.location = l
        if path: x, y, yaw = path(f); arm.location = (x, y, arm.location.z); arm.rotation_euler = (0, 0, math.radians(yaw))
        up(); bob = (spec or {}).get('bob', 0.0)
        if look.get('gap', 0) >= .02 or look.get('belly'): wide(arm, 5)
        overlay(arm, b, spec, post, t); up(); sway.step(); up(); L = level(arm)
        if f < f0: continue
        for p in arm.pose.bones: rec[p.name].append(p.rotation_quaternion.copy()); 
        for nm in loc: loc[nm].append(arm.pose.bones[nm].location.copy())
        root.append((arm.location.copy(), arm.rotation_euler.z, bob))
        if spec and 'slide' in spec: L = L + [o for o in [slide(arm, spec['slide'])] if o]
        for o in arm.children:
            if o.get('gum'): k = max(.001, (spec or {}).get('gum', 0.0)); o.scale = (k,) * 3; o.keyframe_insert('scale', frame=f)
        for o in L: objs.setdefault(o.name, []).append((f, o.matrix_basis.copy()))
        if t >= nb + .17: nb = t + r.uniform(1.6, 3.6)
        s = dict(emo=(spec or {}).get('emo') or emo or look.get('emo', 'neutral'), blink=max((spec or {}).get('blink', 0.0), (0.5, 1.0, 1.0, .5)[int((t - nb) * FPS)] if nb <= t < nb + 4 / FPS else 0.0))
        if (spec or {}).get('pupil'): s['pupil'] = spec['pupil']
        if (spec or {}).get('talk'): s['vis'] = ('A', 'E', 'O', 'M', 'I', 'U', 'A', 'L')[int(t * 7.3 + r.random() * .4) % 8]; s['talk'] = .5
        elif (spec or {}).get('vis'): s['vis'] = spec['vis']
        st[f] = s
    ad = arm.animation_data_create(); ad.action = bpy.data.actions.new(arm.name + '_perf')
    for nm, Q in rec.items():
        p = arm.pose.bones[nm]; prev = None
        for i, q in enumerate(Q):
            if prev is not None and prev.dot(q) < 0: q = -q
            p.rotation_quaternion = q; p.keyframe_insert('rotation_quaternion', frame=f0 + i); prev = q
    for nm, LL in loc.items():
        for i, l in enumerate(LL): p = arm.pose.bones[nm]; p.location = l; p.keyframe_insert('location', frame=f0 + i)
    z0 = arm.location.z
    for i, (l, z, bob) in enumerate(root): arm.location = (l.x, l.y, z0 + bob); arm.keyframe_insert('location', frame=f0 + i); arm.rotation_euler.z = z; arm.keyframe_insert('rotation_euler', index=2, frame=f0 + i)
    for nm, L in objs.items():
        o = bpy.data.objects[nm]; o.rotation_mode = 'QUATERNION'; prev = None
        for f, M in L:
            l, q, _ = M.decompose(); q = -q if prev is not None and prev.dot(q) < 0 else q; prev = q; o.location = l; o.rotation_quaternion = q; o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_quaternion', frame=f)
    if face_dir: blocky.face_track(arm, st, os.path.join(face_dir, arm.name), range(f0, f1 + 1))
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
    for o in arm.children:
        if o.get('gum'): o.scale = (max(.001, (spec or {}).get('gum', 0.0)),) * 3
    face(arm, emo or (spec or {}).get('emo') or L.get('emo', 'neutral'), look, blink=(spec or {}).get('blink', 0), vis=(spec or {}).get('vis') or 'rest'); up(); return spec


def face(arm, emo, look=(0, 0), **k):
    im = faces.draw(arm.name, emo=emo, look=look, **k); p = os.path.join(bpy.app.tempdir, f'{arm.name}_{emo}.png'); im.save(p); img = bpy.data.images.load(p); img.pack(); img.alpha_mode = 'STRAIGHT'; bpy.data.materials[arm['face_node']].node_tree.nodes['FACE'].image = img


def sit_still(arm, clips, back, rz=0.0, seat=0.45, depth=0.45, floor=0.0, frame_=10, clip='Sitting_Idle_Loop', emo=None, look=(0, 0), high=0.55, left='lap', right='lap', **k):
    """Seat an actor: back = world (x, y) on the backrest, seat and floor = world heights. Bags come off, soft pieces go over the lap."""
    import sitting
    for o in [o for o in arm.children if o.get('bag')]: bpy.data.objects.remove(o, do_unlink=True)
    act = blocky.play(arm, clips[clip]); sc = bpy.context.scene; sc.frame_set(int(1 + frame_ % max(1, act.frame_range[1]))); q = [(p.name, p.rotation_quaternion.copy(), p.location.copy()) for p in arm.pose.bones if not p.name.startswith('x_')]; arm.animation_data_clear(); bpy.data.actions.remove(act)
    for nm, r, l in q: p = arm.pose.bones[nm]; p.rotation_quaternion = r; p.location = l
    up(); prepare(arm); sitting.sit(arm, back, rz, seat, depth, floor, high=high, left=left, right=right, **k); up(); settle(arm, seated=True); arm['seated'] = 1; face(arm, emo or arm.get('emo') or 'neutral', look); up()


def stride(arm, clips, base='Walk_Loop'):
    """Metres per frame at which this body's feet do not slide on the given loop."""
    import locomotion
    act = blocky.prep(arm, clips[base]); v, n = locomotion.stride_speed(arm, act); bpy.data.actions.remove(act); return v
