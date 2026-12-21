"""Acting for the blocky rig: authored poses (by bone direction / two-bone IK) and mocap clips, laid out as NLA
strips over the base idle, so each line of a script can carry an action ('phone', 'flex', 'jump', 'flop', ...).

Rig space (armature local): the character faces -Y, its left is +X, up is +Z; arms rest along +-X (T-pose).
Pose strips key only the bones they move (arms, head...), so the idle keeps breathing underneath; mocap strips
(jump, flop, sit...) replace the whole body. Every strip blends in and out.
"""
import math, bpy, os, json
import chars
from mathutils import Vector, Quaternion, Matrix

ORDER = ['pelvis', 'spine_01', 'spine_02', 'spine_03', 'neck_01', 'Head',
         'clavicle_l', 'upperarm_l', 'lowerarm_l', 'hand_l', 'clavicle_r', 'upperarm_r', 'lowerarm_r', 'hand_r',
         'thigh_l', 'calf_l', 'foot_l', 'thigh_r', 'calf_r', 'foot_r']
V = lambda *a: Vector(a).normalized()


def solve(arm, dirs, twist=None, base=None):
    """{bone: armature-space direction of the bone's Y axis} -> {bone: local rotation quaternion}. Bones not given
    keep their rest LOCAL rotation but follow their posed parent (a leaning spine carries the neck and clavicles), so
    every given direction is a true armature-space direction. Solved parent first."""
    twist = twist or {}; M, out = dict(base or {}), {}
    for name in ORDER:
        bone = arm.data.bones[name]; par = bone.parent
        Mp = M.get(par.name, par.matrix_local)
        C = Mp @ par.matrix_local.inverted() @ bone.matrix_local
        if name not in dirs:
            if par.name in M: M[name] = C
            continue
        v = C.to_3x3().inverted() @ Vector(dirs[name]).normalized()
        q = Vector((0, 1, 0)).rotation_difference(v)
        if name in twist: q = q @ Quaternion((0, 1, 0), math.radians(twist[name]))
        out[name] = q; M[name] = C @ q.to_matrix().to_4x4()
    return out


_POSE = [None]   # name of the pose being baked (pose_action sets it): reach() applies that pose's measured fix
_FIX_PATH = os.path.join(os.path.dirname(__file__), 'posefix.json')
FIX = json.load(open(_FIX_PATH)) if os.path.exists(_FIX_PATH) else {}


def pose_sig(nm):
    """Fingerprint of a pose function's code. posefix.py stores it next to the fix it measured; a fix measured on
    other code (the target moved) bends the arm the wrong way, so pose_action refuses it until posefix is re-run."""
    import hashlib, inspect
    fn = POSES.get(nm)
    return hashlib.sha1(inspect.getsource(fn).encode()).hexdigest()[:12] if fn else None


def check_fix(who, nm):
    if nm in POSES and nm in FIX.get(who, {}) and FIX.get('_sig', {}).get(who, {}).get(nm) != pose_sig(nm):
        raise RuntimeError(f"posefix.json is stale for pose '{nm}' (its code changed after the fix was measured): "
                           f"run  python3 posefix.py -- {nm} {who}  and commit posefix.json")


def reach(arm, side, target, pole=None, hand_extra=0.06, cf=0.0):
    """Two-bone IK in rig space: directions for upperarm/lowerarm/hand so the hand centre lands on `target`.
    side 'l'/'r'. The elbow bends toward `pole` (default: down, back and out). cf > 0 swings the clavicle forward
    (shoulder forward) so a far reach bends the elbow instead of locking it straight through the chest.
    posefix.json (measured by posefix.py) may shift the target / pole / clavicle of this pose so no arm part goes
    into the head or the torso."""
    fx = FIX.get(arm.name, {}).get(_POSE[0] or '', {}).get(side)
    if fx:
        target = Vector(target) + Vector(fx.get('d', (0, 0, 0)))
        if fx.get('pole') is not None: pole = fx['pole']
        cf = fx.get('cf', cf)
    B = arm.data.bones; sg = 1 if side == 'l' else -1
    S = B['upperarm_' + side].head_local; E0 = B['lowerarm_' + side].head_local; H0 = B['hand_' + side].head_local
    out = {}
    if cf:   # swing the clavicle forward about the vertical axis by cf * 20 degrees (rest axis kept otherwise)
        cb = B['clavicle_' + side]; C = cb.head_local
        R = Quaternion((0, 0, 1), -sg * math.radians(20.0 * cf))
        S = C + R @ (S - C); out['clavicle_' + side] = R @ (cb.tail_local - cb.head_local)
    a = (E0 - B['upperarm_' + side].head_local).length; b = (H0 - E0).length + hand_extra
    d = Vector(target) - S; L = min(d.length, a + b - 1e-3); dn = d.normalized()
    pole = Vector(pole) if pole is not None else Vector((0.45 * sg, 0.45, -0.75))
    x = (a * a - b * b + L * L) / (2 * L); h = math.sqrt(max(0.0, a * a - x * x))
    p = (pole - dn * pole.dot(dn)); p = p.normalized() if p.length > 1e-6 else Vector((0, 0, -1))
    E = S + dn * x + p * h; H = S + dn * L
    out.update({'upperarm_' + side: E - S, 'lowerarm_' + side: H - E, 'hand_' + side: H - E})
    return out


def chest(arm):
    """Useful rig-space landmarks for this character (built proportions differ a lot)."""
    B = arm.data.bones
    head = B['Head'].head_local; sh = B['upperarm_l'].head_local
    hs = (B['Head'].tail_local - B['Head'].head_local).length
    return dict(head=head, hs=hs, sh_z=sh.z, sh_x=abs(sh.x), face=Vector((0, -hs * 0.62, head.z + hs * 0.45)))


# ---- the pose library: each returns ({bone: dir}, twist) for one character; t in 0..1 for cycles
def P_phone(arm, t=0.0):        # phone in front of the chest, looking down at it
    c = chest(arm); b = body(arm)
    d = reach(arm, 'r', (-b['hw'] * 0.3, b['front'] - b['aw'] * 0.6 - 0.1, c['sh_z'] - 0.06), pole=(-0.6, 0.35, -0.7))
    d['Head'] = V(0, -0.22, 1); return d, {'hand_r': -70}


def P_phone_show(arm, t=0.0):   # hold the phone out toward the other character / camera
    c = chest(arm); d = reach(arm, 'r', (-c['sh_x'] * 0.6, -0.75 - c['sh_x'] * 0.3, c['sh_z'] + 0.05), pole=(-0.5, 0.3, -0.8))
    return d, {'hand_r': 20}


def P_flex(arm, t=0.0):
    d = {}
    for s, g in (('l', 1), ('r', -1)):
        d['upperarm_' + s] = V(g, 0.05, 0.12); d['lowerarm_' + s] = V(g * 0.12, 0.1, 1); d['hand_' + s] = V(g * 0.3, 0.2, 1)
    d['spine_03'] = V(0, 0.08, 1)
    return d, {}


def P_shrug(arm, t=0.0):
    d = {}
    for s, g in (('l', 1), ('r', -1)):
        d['clavicle_' + s] = V(g * 0.9, 0.18, 0.38)
        d['upperarm_' + s] = V(g * 0.45, 0.05, -0.9); d['lowerarm_' + s] = V(g * 0.6, -0.78, 0.15); d['hand_' + s] = V(g * 0.75, -0.6, 0.25)
    d['Head'] = V(0.18, -0.05, 1)
    return d, {'lowerarm_l': -60, 'lowerarm_r': 60}


_BODY = {}


def body(arm):
    """Rest-pose surface landmarks in rig space (cached per build): torso front / half width / top / bottom, face
    front, chin, head centre x, forearm thickness. Contact poses aim the hand at these, so a fist lands ON the chest,
    chin or mouth instead of an estimate that ends inside the block."""
    import blocky
    key = (arm.name, round(arm.data.bones['hand_r'].head_local.x, 4))
    if key not in _BODY:
        m = _posed(arm, {}); tl, th, hl, hh = m['tor_lo'], m['tor_hi'], m['head_lo'], m['head_hi']
        _BODY[key] = dict(front=tl.y, back=th.y, hw=th.x, top=th.z, bot=tl.z, face=hl.y, chin=hl.z, crown=hh.z, hx=(hl.x + hh.x) / 2,
                          aw=blocky.SPEC[arm.name.split('.')[0]]['armW'] * blocky.K)
    return _BODY[key]


def _posed(arm, dirs, tw=None):
    """Apply a partial pose right now (other bones at rest), evaluate, return rig-space landmarks, restore."""
    rot = solve(arm, dirs, tw or {}); keep = {pb.name: pb.rotation_quaternion.copy() for pb in arm.pose.bones}
    ad = arm.animation_data; act = ad.action if ad else None; nla = ad.use_nla if ad else False
    keepl = {pb.name: pb.location.copy() for pb in arm.pose.bones}
    if ad: ad.action = None; ad.use_nla = False   # the idle / talk tracks underneath must not move the measured rig
    for pb in arm.pose.bones: pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = rot.get(pb.name, Quaternion()); pb.location = (0, 0, 0)
    bpy.context.view_layer.update(); Mi = arm.matrix_world.inverted()
    head = [Mi @ (o.matrix_world @ Vector(c)) for o in arm.children if o.type == 'MESH' and not o.get('prop')
            and o.parent_type == 'BONE' and o.parent_bone == 'Head' for c in o.bound_box]
    tor = [Mi @ (o.matrix_world @ Vector(c)) for o in arm.children if o.type == 'MESH' and not o.get('prop')
           and o.parent_type == 'BONE' and o.parent_bone == 'spine_02' for c in o.bound_box]
    out = dict(head_lo=Vector([min(v[i] for v in head) for i in range(3)]), head_hi=Vector([max(v[i] for v in head) for i in range(3)]),
               tor_lo=Vector([min(v[i] for v in tor) for i in range(3)]), tor_hi=Vector([max(v[i] for v in tor) for i in range(3)]),
               sh_r=arm.pose.bones['upperarm_r'].head.copy(), sh_l=arm.pose.bones['upperarm_l'].head.copy())
    for pb in arm.pose.bones: pb.rotation_quaternion = keep[pb.name]; pb.location = keepl[pb.name]
    if ad: ad.action = act; ad.use_nla = nla
    bpy.context.view_layer.update()
    return out


def P_facepalm(arm, t=0.0):
    """Palm flat over the face, head bowed into it. The face is measured with the head already bowed."""
    b = body(arm); pre = {'Head': V(0, -0.3, 1), 'spine_03': V(0, -0.1, 1)}
    m = _posed(arm, pre); lo, hi = m['head_lo'], m['head_hi']
    tgt = Vector(((lo.x + hi.x) / 2 - 0.03, lo.y - b['aw'] * 0.5 - 0.01, (lo.z + hi.z) / 2 + 0.02))
    d = reach(arm, 'r', tgt, pole=(-0.4, -1, -0.6)); d.update(pre)
    return d, {'hand_r': -100}


def P_point(arm, t=0.0, target=None):
    """Point at a rig-space target with the arm on its side (the right arm pointing to the left crosses the chest)."""
    tgt = Vector(target) if target is not None else Vector((1.0, -1.0, 0.0))
    sd = 'l' if tgt.x > 0 else 'r'; g = 1 if sd == 'l' else -1
    dv = Vector((tgt.x, tgt.y, 0.08)).normalized()
    if dv.x * g < 0.35:   # nearly straight ahead: keep the arm out from the chest (a block forearm is wide)
        dv = Vector((0.35 * g, dv.y, 0.08)).normalized()
    d = {'upperarm_' + sd: dv, 'lowerarm_' + sd: dv, 'hand_' + sd: dv, 'Head': V(tgt.x * 0.2, -1, 4)}
    return d, {}


def P_curl(arm, t=0.0):
    up = 0.5 - 0.5 * math.cos(2 * math.pi * t)                 # 0 down .. 1 up
    # measured fit (zero dumbbell-body contact over the whole rep, both characters): hand out from the hip at the
    # bottom, curls up and forward (not into the shoulder), wrist turned -40 deg so the inner plate clears the chest
    lo = Vector((-0.22, -0.3, -0.93)).lerp(Vector((-0.35, -0.8, 0.45)), up).normalized()
    return {'upperarm_r': V(-0.22, 0.05, -1), 'lowerarm_r': lo, 'hand_r': lo}, {'lowerarm_r': -40}


def P_hands_up(arm, t=0.0):    # shocked
    d = {}
    for s, g in (('l', 1), ('r', -1)):
        d['upperarm_' + s] = V(g * 0.75, -0.25, 0.55); d['lowerarm_' + s] = V(g * 0.2, -0.35, 1); d['hand_' + s] = V(g * 0.2, -0.3, 1)
    d['spine_03'] = V(0, 0.15, 1); d['Head'] = V(0, 0.12, 1)
    return d, {}


def P_hold(arm, t=0.0, half=None):   # both hands in front holding a box; half = half the prop's width (palms on its sides)
    c = chest(arm); b = body(arm); hb = half if half is not None else 0.18
    y = b['front'] - hb - 0.05; z = c['sh_z'] - 0.28
    import blocky
    hx = c['sh_x'] * 0.55 if half is None else half + blocky.SPEC[arm.name.split('.')[0]]['armW'] * blocky.K * 0.31
    # a narrow prop (a flour sack) pulls the hands well inside the shoulders: hold it further out in front, or the
    # forearms converge diagonally through the chest block (measured with poseaudit on both bodies)
    y -= max(0.0, c['sh_x'] * 0.55 - hx) * 1.6
    d = reach(arm, 'l', (hx, y, z), pole=(0.8, 0.3, -0.5))
    d.update(reach(arm, 'r', (-hx, y, z), pole=(-0.8, 0.3, -0.5)))
    d['Head'] = V(0, -0.25, 1)
    return d, {'hand_l': 90, 'hand_r': -90}


def P_angry(arm, t=0.0):       # fists on the hips, elbows out, leaning in
    c = chest(arm); hz = arm.data.bones['pelvis'].head_local.z + 0.1
    d = {}
    for s_, g in (('l', 1), ('r', -1)):
        d.update(reach(arm, s_, (g * c['sh_x'] * 0.92, -0.04, hz), pole=(g * 1.0, 0.45, 0.1)))
    d['spine_03'] = V(0, -0.2, 1)
    return d, {}


def P_cross(arm, t=0.0):       # arms folded in front of the chest: left forearm inner and low, right forearm outside it
    b = body(arm); aw = b['aw']; zc = b['top'] - (b['top'] - b['bot']) * 0.38
    d = reach(arm, 'l', (-b['hw'] * 0.5, b['front'] - aw * 0.6 - 0.05, zc - aw * 0.45), pole=(0.9, -0.5, -0.3))
    d.update(reach(arm, 'r', (b['hw'] * 0.5, b['front'] - aw * 1.75 - 0.08, zc + aw * 0.2), pole=(-0.9, -0.5, -0.3)))
    d['Head'] = V(0, 0.1, 1); d['spine_03'] = V(0, 0.06, 1)
    return d, {'hand_l': 90, 'hand_r': -90}

def P_think(arm, t=0.0):       # fist under the chin, other arm across the belly holding that elbow
    if arm.name.startswith('brutus'):
        # Brutus' blocky forearm is longer than his chin is far from his chest: every fist-to-chin target put the arm
        # across his mouth or flat across his chest (P001 'So... a plate', gate run 50457269129), and his folded arms
        # put the right fist at chin height toward the lens. He thinks with his fists on his hips (the clip-free
        # 'angry' arms with their measured fix), standing tall, head tilted and eyes up at the ceiling: nothing near the face.
        keep = _POSE[0]; _POSE[0] = 'angry'
        try: d, tw = P_angry(arm, t)
        finally: _POSE[0] = keep
        d['spine_03'] = V(0, 0.05, 1); d['Head'] = V(-0.16, 0.14, 1); tw = dict(tw, Head=12)
        return d, tw
    b = body(arm); aw = b['aw']
    d = reach(arm, 'r', (b['hx'] - 0.04, b['face'] - aw * 0.5 - 0.03, b['chin'] - aw * 0.3), pole=(-0.5, -0.6, -0.7))
    d.update(reach(arm, 'l', (-b['hw'] * 0.3, b['front'] - aw * 0.55 - 0.02, b['bot'] + (b['top'] - b['bot']) * 0.3), pole=(0.9, -0.3, -0.4)))
    d['Head'] = V(-0.12, -0.04, 1)
    return d, {'hand_r': -90, 'hand_l': 90, 'Head': 10}


def P_slam(arm, t=0.0):        # both fists hammered down in front (table slam)
    b = body(arm); y = b['front'] - b['aw'] * 0.6 - 0.12; z = b['bot'] + 0.02
    d = reach(arm, 'l', (b['hw'] * 0.45, y, z), pole=(0.7, 0.4, 0.3))
    d.update(reach(arm, 'r', (-b['hw'] * 0.45, y, z), pole=(-0.7, 0.4, 0.3)))
    d['spine_03'] = V(0, -0.3, 1); d['Head'] = V(0, -0.15, 1)
    return d, {}


def P_drive(arm, t=0.0):       # both hands on the wheel at ten-and-two (car scenes; the wheel is placed on the hands)
    b = body(arm); c = chest(arm); r = 0.2 + b['hw'] * 0.15; y = b['front'] - 0.36; z = c['sh_z'] - 0.3
    d = reach(arm, 'l', (r * 0.87, y, z + r * 0.5), pole=(0.8, 0.3, -0.6))
    d.update(reach(arm, 'r', (-r * 0.87, y, z + r * 0.5), pole=(-0.8, 0.3, -0.6)))
    return d, {}


def P_sign(arm, t=0.0):        # right hand up in front holding a placard stick
    c = chest(arm); d = reach(arm, 'r', (-c['sh_x'] * 0.45, -0.38 - c['sh_x'] * 0.2, c['sh_z'] + 0.12), pole=(-0.8, 0.2, -0.5))
    d['Head'] = V(0, -0.05, 1); return d, {'hand_r': -90}


def P_sip(arm, t=0.0):         # cup at the mouth (the cup sits above the fist, rim at the lips)
    b = body(arm)
    d = reach(arm, 'r', (b['hx'] - 0.06, b['face'] - b['aw'] * 0.5 - 0.05, b['chin'] - 0.02), pole=(-0.7, -0.3, -0.6))
    d['Head'] = V(0, 0.12, 1); return d, {'hand_r': -90}


def head_yaw(target, lim=60.0):
    """Degrees to turn the head (twist about the up axis) toward a rig-space direction, clamped to +-lim."""
    tg = Vector(target); return max(-lim, min(lim, math.degrees(math.atan2(tg.x, -tg.y))))


def P_double(arm, t=0.0, target=(1.0, -1.0, 0)):   # double take: glance, back to front, then whip round wide-eyed
    yaw = head_yaw(target, 32.0)   # the camera faces the speaker: a full turn to the other shows the back of the head
    if t < 0.22: k = t / 0.22 * 0.8
    elif t < 0.42: k = 0.8 * (1 - (t - 0.22) / 0.2)
    elif t < 0.52: k = (t - 0.42) / 0.1 * 1.1
    else: k = 1.0
    d = {'Head': V(0, 0.1 if t > 0.45 else -0.05, 1), 'spine_03': V(0, 0.12 if t > 0.45 else 0, 1)}
    if t > 0.45: d.update(P_hands_up(arm)[0]); d['Head'] = V(0, 0.1, 1)
    else:   # arms keyed relaxed during the glance (an unkeyed bone would hold the first key: hands already up)
        for s_, g in (('l', 1), ('r', -1)):
            d.update({'upperarm_' + s_: V(g * 0.22, 0.05, -1), 'lowerarm_' + s_: V(g * 0.12, -0.12, -1), 'hand_' + s_: V(g * 0.1, -0.1, -1)})
    return d, {'Head': yaw * k, 'spine_03': yaw * k * 0.25}


def _two_bone(H, A, a, b, pole):
    """Knee/elbow position for a chain of lengths a, b from H to A, bending toward `pole`."""
    d = A - H; L = min(d.length, a + b - 1e-4); dn = d.normalized()
    x = (a * a - b * b + L * L) / (2 * L); h = math.sqrt(max(0.0, a * a - x * x))
    p = pole - dn * pole.dot(dn); p = p.normalized() if p.length > 1e-6 else Vector((0, -1, 0))
    return H + dn * x + p * h


def _ease(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)


def squat_action(arm, name, period=40, depth=1.0):
    """One air-squat rep (loopable): hips back and down, knees forward over the planted feet (leg IK), chest leans
    forward, arms rise straight out front for balance; pause at the bottom, drive up. Depth scales with leg length."""
    B = arm.data.bones; P = B['pelvis']
    act = bpy.data.actions.new(f'{arm.name}_{name}')
    ad = arm.animation_data_create(); keep = ad.action; nla = ad.use_nla; ad.use_nla = False; ad.action = act   # bake on the bare rig; _POSE[0] = 'squat'
    lg = {s: ((B['calf_' + s].head_local - B['thigh_' + s].head_local).length, (B['foot_' + s].head_local - B['calf_' + s].head_local).length) for s in 'lr'}
    Lg = sum(lg['l']); prev = {}
    for f in range(0, period + 1, 2):
        t = f / period
        u = _ease(t / 0.42) if t < 0.42 else (1.0 if t < 0.54 else 1.0 - _ease((t - 0.54) / 0.46))
        u *= depth
        off = Vector((0, 0.24 * Lg * u, -0.4 * Lg * u))
        base = {'pelvis': Matrix.Translation(off) @ P.matrix_local}
        dirs = {}
        for s_, g in (('l', 1), ('r', -1)):
            H = B['thigh_' + s_].head_local + off; A = B['foot_' + s_].head_local
            K = _two_bone(H, A, lg[s_][0], lg[s_][1], Vector((g * 0.12, -1, 0)))
            dirs['thigh_' + s_] = K - H; dirs['calf_' + s_] = A - K
            dirs['foot_' + s_] = B['foot_' + s_].tail_local - B['foot_' + s_].head_local
            ua = Vector((g * 0.22, 0.05, -1)).normalized().lerp(Vector((g * 0.2, -1, 0.08)).normalized(), _ease(u * 1.15)).normalized()
            dirs['upperarm_' + s_] = ua; dirs['lowerarm_' + s_] = ua; dirs['hand_' + s_] = ua
        lean = math.radians(32) * u
        dirs['spine_01'] = Vector((0, -math.sin(lean * 0.5), math.cos(lean * 0.5)))
        dirs['spine_03'] = Vector((0, -math.sin(lean), math.cos(lean)))
        dirs['Head'] = Vector((0, -0.05, 1))
        rot = solve(arm, dirs, {}, base=base)
        for lb in ('spine_02', 'neck_01', 'clavicle_l', 'clavicle_r'): rot.setdefault(lb, Quaternion())   # idle can't bend these
        pb = arm.pose.bones['pelvis']; pb.location = P.matrix_local.to_3x3().inverted() @ off
        pb.keyframe_insert('location', frame=f + 1)
        for b, q in rot.items():
            if (b in prev and prev[b].dot(q) < 0) or (b not in prev and q.w < 0): q = -q
            prev[b] = q.copy()
            pq = arm.pose.bones[b]; pq.rotation_mode = 'QUATERNION'; pq.rotation_quaternion = q
            pq.keyframe_insert('rotation_quaternion', frame=f + 1)
    ad.action = keep
    for pb in arm.pose.bones: pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0)
    return act


POSES = dict(phone=P_phone, phone_show=P_phone_show, flex=P_flex, shrug=P_shrug, facepalm=P_facepalm, point=P_point,
             curl=P_curl, shocked=P_hands_up, hold=P_hold, angry=P_angry, cross=P_cross, think=P_think,
             slam=P_slam, double=P_double, sign=P_sign, sip=P_sip, drive=P_drive)


LOCK = {'hold', 'chips', 'spill', 'open', 'cross'}   # two-hand poses: clavicles keyed at rest so the idle can't pull the hands apart
# contact poses (a hand on/near the face or chest): the whole torso chain is keyed as solved, so the idle and the talk
# gestures underneath can't move the shoulder or bend the spine and push the arm into the head or the body
TORSO = ('spine_01', 'spine_02', 'spine_03', 'neck_01', 'clavicle_l', 'clavicle_r')
CONTACT = {'facepalm', 'think', 'sip', 'cross', 'phone', 'read', 'angry', 'slam', 'hold', 'open', 'chips', 'spill'}


def pose_action(arm, name, fn, frames=1, period=24, lock=(), **kw):
    """Bake a pose (or a cycle when frames > 1, t = frame/period) into a new Action keyed on the posed bones only."""
    act = bpy.data.actions.new(f'{arm.name}_{name}')
    ad = arm.animation_data_create(); keep = ad.action; nla = ad.use_nla; ad.use_nla = False; ad.action = act   # bake on the bare rig
    _POSE[0] = getattr(fn, '_pose', None) or {v: k for k, v in POSES.items()}.get(fn) or name.rstrip('0123456789')
    check_fix(arm.name, _POSE[0])
    prev = {}
    for f in range(0, max(1, frames), 1 if frames > 1 else 1):
        if frames > 1 and f % 3: continue
        dirs, tw = fn(arm, (f / period) if frames > 1 else 0.0, **kw)
        rot = solve(arm, dirs, tw)
        for lb in lock: rot.setdefault(lb, Quaternion())
        for b, q in rot.items():
            # keep keys in one hemisphere: q and -q are the same rotation, but the curves interpolate per component
            # and a sign flip between two keys spins the bone through a wild path (back of the head to camera)
            if (b in prev and prev[b].dot(q) < 0) or (b not in prev and q.w < 0): q = -q
            prev[b] = q.copy()
            pb = arm.pose.bones[b]; pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = q
            pb.keyframe_insert('rotation_quaternion', frame=f + 1)
    ad.action = keep; ad.use_nla = nla
    for pb in arm.pose.bones: pb.rotation_quaternion = (1, 0, 0, 0)
    return act


LIE_ARM = [0.6, 0.3]   # arms on the floor: sideways spread, backward tilt (per unit down, standing frame)
LIE_BELLY = [0.05, 0.6, 0.3, -0.2]   # hand x, forward (arm widths), height (torso fraction), elbow pole y


def P_lie(arm, t=0.0, hands='floor', legs=0.0):
    """Lying on the back, authored STANDING (lie_action adds the pelvis rotation that lays it down): chin tucked so
    the face looks down the body toward the feet / camera, hands laced behind the head (lazy) or on the belly."""
    b = body(arm); pre = {'neck_01': V(0, -0.25, 1), 'Head': V(0, -0.55, 1)}
    m = _posed(arm, pre); lo, hi = m['head_lo'], m['head_hi']; d = dict(pre)
    for s_, g in (('l', 1), ('r', -1)):
        if hands == 'head':
            # palms under the back of the head, level with the shoulder blades (they rest on the floor with the back)
            d.update(reach(arm, s_, (g * (hi.x - lo.x) * 0.22, m['tor_hi'].y - b['aw'] * 0.5, lo.z + (hi.z - lo.z) * 0.4), pole=(g * 1.0, -0.1, 0.3)))
        elif hands == 'floor':   # arms spread out on the floor beside the body: nothing crosses the trunk
            v = V(g * LIE_ARM[0], LIE_ARM[1], -1)
            d.update({'upperarm_' + s_: v, 'lowerarm_' + s_: V(g * LIE_ARM[0] * 1.2, LIE_ARM[1], -1), 'hand_' + s_: V(g * LIE_ARM[0] * 1.2, LIE_ARM[1], -1)})
        else:
            d.update(reach(arm, s_, (g * LIE_BELLY[0], b['front'] - b['aw'] * LIE_BELLY[1], b['bot'] + (b['top'] - b['bot']) * LIE_BELLY[2]),
                           pole=(g * 1.0, LIE_BELLY[3], -0.4)))
    for s_, g in (('l', 1), ('r', -1)):   # legs straight, a little apart, toes relaxed outward
        d['thigh_' + s_] = V(g * 0.08, legs, -1); d['calf_' + s_] = V(g * 0.08, legs, -1)
    return d, {}


def _lows(arm):
    """Lowest point (rig space z) of each body part mesh, keyed by its bone, evaluated now."""
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); Mi = arm.matrix_world.inverted(); out = {}
    for o in arm.children_recursive:
        if o.type != 'MESH' or o.get('prop') or o.hide_render: continue
        oe = o.evaluated_get(dg); me = oe.to_mesh(); M = Mi @ o.matrix_world
        z = min(((M @ v.co).z for v in me.vertices), default=None); oe.to_mesh_clear()
        if z is None: continue
        bn = o.parent_bone if o.parent_type == 'BONE' else o.name
        out[bn] = min(out.get(bn, 9.0), z)
    return out


TRUNK = ('pelvis', 'spine_01', 'spine_02', 'spine_03')


def _lie_lows(arm, act):
    """Part lows of the lie pose with the -90 degree pelvis pitch, pelvis at its rest place (rig space)."""
    pb = arm.pose.bones['pelvis']; Bm = arm.data.bones['pelvis'].matrix_local.to_3x3()
    ad = arm.animation_data_create(); keep = ad.action; nla = ad.use_nla; ad.use_nla = False
    for p_ in arm.pose.bones: p_.rotation_mode = 'QUATERNION'; p_.rotation_quaternion = (1, 0, 0, 0); p_.location = (0, 0, 0)
    ad.action = act; bpy.context.scene.frame_set(1)
    pb.rotation_quaternion = (Bm.inverted() @ Matrix.Rotation(-math.pi / 2, 3, 'X') @ Bm).to_quaternion(); pb.location = (0, 0, 0)
    out = _lows(arm); ad.action = keep; ad.use_nla = nla
    return out


def lie_action(arm, name, base=None, hands='floor'):
    """Flat on the back, head toward +Y (away from the camera), feet toward it: P_lie plus a -90 degree pelvis pitch,
    the pelvis lowered so the trunk rests ON the floor (no part through it: the lowest part touches), and kept at the
    end position of `base` (the fall it follows) so the body doesn't slide."""
    # every bone keyed (rest where P_lie gives nothing): the fall clip underneath must not bleed its spine / feet in
    pose_action_kw = dict(lock=[b.name for b in arm.pose.bones if b.name != 'pelvis'])
    best = None
    import itertools
    arms_ = (0.1, 0.2, 0.3, 0.4, 0.5) if hands == 'floor' else (LIE_ARM[1],)
    for k, ab in itertools.product((0.0, 0.08, 0.16, 0.24, 0.32, 0.4), arms_):   # heels and hands rest on the floor with the trunk
        LIE_ARM[1] = ab
        act = pose_action(arm, name, P_lie, hands=hands, legs=k, **pose_action_kw)
        lw = _lie_lows(arm, act); tr = min(lw.get(b_, 9.0) for b_ in TRUNK)
        gap = min(lw.get(b_, 9.0) for b_ in ('calf_l', 'calf_r', 'foot_l', 'foot_r')) - tr
        hg = min(lw.get(b_, 9.0) for b_ in ('hand_l', 'hand_r', 'lowerarm_l', 'lowerarm_r')) - tr if hands == 'floor' else 0.0
        cost = abs(gap) + abs(hg) + (0.2 if min(gap, hg) < -0.01 else 0.0)   # nothing lower than the back (it would float)
        if best is None or cost < best[1]:
            if best: bpy.data.actions.remove(best[2])
            best = (k, cost, act, ab, gap, hg)
        else: bpy.data.actions.remove(act)
    k, _c, act, ab, gap, hg = best; act['legs'] = k; act['arms_back'] = ab; act.name = f'{arm.name}_{name}'
    pb = arm.pose.bones['pelvis']; Bm = arm.data.bones['pelvis'].matrix_local.to_3x3()
    q = (Bm.inverted() @ Matrix.Rotation(-math.pi / 2, 3, 'X') @ Bm).to_quaternion()
    ad = arm.animation_data_create(); keep = ad.action; nla = ad.use_nla; ad.use_nla = False
    end = Vector()
    if base is not None:   # the pelvis offset where the fall ends (rig space)
        ad.action = base; bpy.context.scene.frame_set(int(base.frame_range[1])); bpy.context.view_layer.update()
        end = arm.pose.bones['pelvis'].head - arm.data.bones['pelvis'].head_local
    lows = _lie_lows(arm, act); lo_all = min(lows.values()); lo_tr = min(lows.get(k, 9.0) for k in TRUNK)
    dz = -lo_all + 0.004
    act['trunk_gap'] = lo_tr - lo_all; act['lowest'] = min(lows, key=lows.get)
    ad.action = act; pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = q
    pb.location = Bm.inverted() @ Vector((end.x, end.y, dz))
    pb.keyframe_insert('rotation_quaternion', frame=1); pb.keyframe_insert('location', frame=1)
    ad.action = keep; ad.use_nla = nla
    for p_ in arm.pose.bones: p_.rotation_quaternion = (1, 0, 0, 0); p_.location = (0, 0, 0)
    print('lie', arm.name, hands, 'legs', k, 'arms back', ab, 'hand gap %.3f' % hg, 'heel gap %.3f' % gap, 'lowest', act['lowest'], 'trunk gap %.3f' % act['trunk_gap'], flush=True)
    return act


# ---- where a held prop sits in a pose (armature space, evaluated in that pose)
def place(arm, act, kind, ob, toward=None, lift=0.0):
    """Attach prop `ob` for pose action `act`. kind: 'look' (screen toward own face), 'show' (screen toward
    `toward`, a rig-space direction, default forward), 'hold' (between both hands), 'grip' (rest-pose grip, cycles)."""
    import props
    ad = arm.animation_data_create(); keep = ad.action; ad.action = act
    bpy.context.scene.frame_set(1); bpy.context.view_layer.update()
    hr = props.hand_center(arm, 'r'); hl = props.hand_center(arm, 'l'); c = chest(arm)
    ad.action = keep
    if kind == 'look':
        face = Vector((0, -c['hs'] * 0.5, c['head'].z + c['hs'] * 0.45))
        loc = hr + (face - hr).normalized() * 0.07
        return props.attach_posed(ob, arm, 'hand_r', act, loc, face - loc, up=(0, 0, 1))
    if kind == 'show':
        n = Vector(toward) if toward is not None else Vector((0, -1, 0.1))
        loc = hr + n.normalized() * 0.07 + Vector((0, 0, 0.06 + lift))   # lift: small props sit above the fist
        return props.attach_posed(ob, arm, 'hand_r', act, loc, n, up=(0, 0, 1))
    if kind == 'edge':   # thin sheet pinched by its side edge: the edge sits inside the fist (thumb in front, fingers behind)
        n = (Vector(toward) if toward is not None else Vector((0, -1, 0.1))).normalized()
        u = Vector((0, 0, 1)); u = (u - n * u.dot(n)).normalized(); yv = (-n).cross(u)   # sheet's local +Y (across)
        def fit():
            hp = [o for o in props.hand_parts(arm, 'hand_r') if 'thumb' not in o.name] or props.hand_parts(arm, 'hand_r')
            Mi = arm.matrix_world.inverted()
            vs = [Mi @ o.matrix_world @ Vector(c) for o in hp for c in o.bound_box]
            return (max((v - hr).dot(-yv) for v in vs), max((v - hr).dot(yv) for v in vs),
                    max((v - hr).dot(n) for v in vs), min((v - hr).dot(n) for v in vs))
        side, inner, fr_, bk_ = _with_pose(arm, act, fit)
        W = ob.dimensions.y; H = ob.dimensions.x
        # the paper's plane runs through the middle of the fist; 3.5 cm of its edge is inside the fist (never past its far side)
        e = max(inner - 0.035, -(side - 0.012))
        loc = hr + n * ((fr_ + bk_) / 2) + yv * (W / 2 + e) + u * (H * 0.12)
        props.attach_posed(ob, arm, 'hand_r', act, loc, n, up=(0, 0, 1), grip=False); ob['grip'] = 'through'
        return ob
    if kind == 'hold':
        loc = (hr + hl) / 2 + Vector((0, -0.02, 0.1))
        props.attach_posed(ob, arm, 'hand_r', act, loc, (0, 0, -1), up=(1, 0, 0), grip=False)
        _with_pose(arm, act, lambda: props.seat2(ob, arm)); return ob
    if kind == 'upright':   # cup / bag standing up in the right hand (or between both for 'upright2')
        loc = hr + Vector((0, -0.03, 0.06))
        return props.attach_posed(ob, arm, 'hand_r', act, loc, (0, 0, -1), up=(1, 0, 0))
    if kind == 'upright2':   # bag held low in both hands: its top stays under the chin
        loc = (hr + hl) / 2 + Vector((0, -0.05, 0.0))
        props.attach_posed(ob, arm, 'hand_r', act, loc, (0, 0, -1), up=(1, 0, 0), grip=False)
        _with_pose(arm, act, lambda: props.seat2(ob, arm)); return ob
    if kind == 'sign':      # the hand grips the stick; the board sits above, print facing forward
        k = blocky_K()
        loc = hr + Vector((0, 0.0, 0.42 * k / 2 + 0.3 * k))   # stick through the middle of the fist
        return props.attach_posed(ob, arm, 'hand_r', act, loc, Vector((0, -1, 0.05)), up=(0, 0, 1), grip=False)
    props.on_hand(ob, arm, 'r'); return ob


def headroom(arm, f):
    """Rig-space height of the first thing above the character at frame f (ceiling, fan, shelf), or None."""
    sc = bpy.context.scene; sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
    mine = {arm} | set(arm.children_recursive)
    o = arm.matrix_world.translation.copy(); hits = []
    for dx, dy in ((0, 0), (0.25, 0), (-0.25, 0), (0, 0.25), (0, -0.25)):   # the body is wide: look up from 5 spots
        p = o + Vector((dx, dy, 0.3))
        for _ in range(8):
            hit, loc, nrm, idx, ob, mw = sc.ray_cast(dg, p, Vector((0, 0, 1)), distance=6.0)
            if not hit: break
            if ob in mine or ob.get('prop'): p = loc + Vector((0, 0, 1e-3)); continue
            hits.append(loc.z); break
    # rays slip between fan blades and miss what sits over the raised arms: also take the bottom of every set object
    # whose box hangs over a 0.75 m radius around the character and starts above its standing head
    top = max((o_.matrix_world @ Vector(c)).z for o_ in arm.children if o_.type == 'MESH' and not o_.get('prop') for c in o_.bound_box)
    for ob in sc.objects:
        if ob.type != 'MESH' or ob in mine or ob.get('prop') or ob.hide_render or (ob.parent and ob.parent.get('prop')): continue
        cs = [ob.matrix_world @ Vector(c) for c in ob.bound_box]
        lo = min(c.z for c in cs)
        if lo < top + 0.02: continue
        if min(c.x for c in cs) > o.x + 0.75 or max(c.x for c in cs) < o.x - 0.75: continue
        if min(c.y for c in cs) > o.y + 0.75 or max(c.y for c in cs) < o.y - 0.75: continue
        hits.append(lo)
    return (min(hits) - o.z) if hits else None


def gift_rise(g, sh, f0):
    """The plan comes out of the open gift: folded in half (fits inside the box with 1.5 cm to spare on every side),
    upright with the print toward the front (-Y of the box), it rises until its bottom clears the rim, then unfolds
    to full height. Sizes are measured from the meshes, so a bigger sheet or box still fits."""
    import math as _m
    gd = g.dimensions; inner_h = gd.z - 0.03; inner_w = min(gd.x, gd.y) - 0.03
    H, W = sh.dimensions.x, sh.dimensions.y
    fold = min(0.55, (inner_h - 0.01) / H); sw = min(1.0, inner_w / W)
    sh.parent = g; sh.matrix_parent_inverse.identity()
    # local X (top of the print) -> +Z, printed -Z face -> -Y (front), tilted 12 degrees back toward the camera
    x = Vector((0, 0.21, 0.98)).normalized(); z = Vector((0, 1, -0.21)).normalized(); y = z.cross(x)
    sh.rotation_mode = 'XYZ'; sh.rotation_euler = Matrix((x, y, z)).transposed().to_euler()
    sh.scale = (fold, sw, 1.0)
    z_in = -gd.z / 2 + 0.015 + H * fold / 2          # resting on the bottom, inside
    z_clear = gd.z / 2 + H * fold / 2 + 0.01          # bottom just above the rim
    z_out = gd.z / 2 + H / 2 + 0.02                   # unfolded, bottom 2 cm above the rim
    for f, zz, sx in ((f0, z_in, fold), (f0 + 9, z_clear, fold), (f0 + 13, z_out, 1.0)):
        sh.location = (0, 0, zz); sh.scale = (sx, sw if sx < 1 else 1.0, 1.0)
        sh.keyframe_insert('location', frame=f); sh.keyframe_insert('scale', frame=f)
    return sh


def _with_pose(arm, act, fn):
    ad = arm.animation_data_create(); keep = ad.action; ad.action = act
    bpy.context.scene.frame_set(1); bpy.context.view_layer.update()
    try: return fn()
    finally: ad.action = keep; bpy.context.scene.frame_set(1)


def blocky_K():
    import blocky; return blocky.K


# ---- laying out a performance
FULL_BODY = {'jump', 'flop', 'squat', 'hit', 'dance', 'punch', 'fright'}          # mocap, whole body
# Mixamo clips (mixamo.py, files kept outside the repo): act -> (clip key, hold the last frame, loop over the line)
MX_ACTS = {'trip': ('trip', True, False), 'faceplant': ('faceplant', True, False), 'stumble': ('stumble_back', True, False), 'throw': ('throw', False, False),
           'pickup': ('pickup', False, False), 'scared': ('terrified', False, True), 'victory': ('victory', False, False),
           'cheer': ('cheer', False, True), 'defeated': ('defeated', False, True), 'laugh': ('laugh', False, True),
           'no': ('head_no', False, True), 'jacks': ('jacks', False, True), 'pushup': ('pushup', False, True),
           'burpee': ('burpee', False, True), 'sad': ('sad', False, True)}
FULL_BODY |= set(MX_ACTS)
POSE_ACTS = set(POSES) | {'open', 'read', 'give'}
WIDE = {'jump', 'flop', 'squat', 'flex', 'curl', 'angry', 'shocked', 'point', 'hold', 'open', 'hit', 'dance', 'punch', 'give', 'fright', 'slam', 'cross', 'double', 'think', 'facepalm'}
PROP_OF = {'phone': 'phone', 'phone_show': 'phone', 'curl': 'dumbbell', 'hold': 'gift', 'open': 'gift'}
SHOW_ACTS = {'card': 'card', 'cash': 'cash', 'wallet': 'wallet'}   # held out toward the camera with P_phone_show
POSE_ACTS |= set(SHOW_ACTS) | {'rain', 'chips', 'spill'}
WIDE |= {'rain', 'spill', 'sign'} | set(MX_ACTS) - {'no', 'sad', 'laugh'}


MX_FALLBACK = {'scared': 'fright', 'faceplant': 'flop'}   # if declip can't clear the clip for this body
_MXC = {}


def _mx_clean(arm, key):
    """Bake the clip once for this character: False if an arm still goes through the body or head somewhere."""
    if (arm.name, key) not in _MXC:
        import mixamo
        a = mixamo.action(arm, key); _MXC[(arm.name, key)] = not a.get('unresolved', 0); bpy.data.actions.remove(a)
    return _MXC[(arm.name, key)]


def _mx_ok(key):
    try:
        import mixamo; return mixamo.available(key)
    except Exception as e:
        print('mixamo unavailable', key, e); return False


def to_rig(arm, world_vec):
    return arm.matrix_world.to_3x3().inverted() @ Vector(world_vec)


def _strip(track, name, start, act, length, blend=5, repeat=None, hold=False):
    s = track.strips.new(name, int(start), act)
    n = max(1.0, s.action_frame_end - s.action_frame_start)
    s.repeat = repeat if repeat is not None else max(0.2, length / n)
    s.blend_in = min(blend, (s.frame_end - s.frame_start) / 2 - 0.01); s.blend_out = 0 if hold else s.blend_in
    s.extrapolation = 'HOLD_FORWARD' if hold else 'NOTHING'
    return s


def squash(arm, keys):
    """Squash & stretch on the whole character (pivot at the soles): keys = [(frame, z_scale)], volume kept
    (x = y = 1/sqrt(z)). Big for impacts and jumps, never on a held pose."""
    s0 = arm.scale.copy()
    for f, z in keys:
        xy = z ** -0.35; arm.scale = (s0.x * xy, s0.y * xy, s0.z * z)   # mostly-kept volume, less widening (no bumping)
        arm.keyframe_insert('scale', frame=int(f))
    arm.scale = s0


SQUASH = {   # (offset from the span start, z scale)
    'jump': [(0, 1.0), (10, 0.86), (15, 1.14), (22, 1.0), (30, 1.0), (32, 0.82), (36, 1.05), (41, 1.0)],
    'shocked': [(0, 1.0), (3, 1.12), (7, 0.95), (11, 1.0)],
    'hit': [(0, 1.0), (4, 0.88), (8, 1.04), (12, 1.0)],
    'flop': [(0, 1.0), (30, 1.0), (34, 0.86), (38, 1.03), (42, 1.0)],
    'angry': [(0, 1.0), (4, 1.07), (9, 0.97), (13, 1.0)],
    'slam': [(0, 1.0), (5, 0.96), (9, 1.01), (13, 1.0)],   # mild: the fists land ON the slam table, not through it
    'double': [(0, 1.0), (16, 1.0), (18, 1.13), (23, 0.95), (27, 1.0)],
    'fright': [(0, 1.0), (2, 0.85), (5, 1.16), (11, 0.86), (15, 1.04), (19, 1.0)],
}


def _loc_at(arm, f):
    """Object location at frame f from its keys (scene-time), or the static location."""
    out = arm.location.copy(); ad = arm.animation_data
    if ad and ad.action:
        for fc in chars.fcurves(ad.action):
            if fc.data_path == 'location': out[fc.array_index] = fc.evaluate(f)
    return out


def perform(arm, clips, spans, other, prep, F1, kit):
    """spans: [(a, b, act)] for this character (frames). other: the other armature (point / show target).
    prep: blocky.prep. kit: dict with 'screen' -> png path per span index, 'plan' png, returns list of events:
    (kind, a, b, obj) for props / inserts the scene may use (camera inserts on 'show' phones, gift opening)."""
    import props
    ad = arm.animation_data
    ev = []
    for k, (a, b, act) in enumerate(spans):
        if act in (None, 'talk', 'idle'): continue
        L = b - a; t_ = ad.nla_tracks.new(); t_.name = f'act{a}'   # one track per span: strips never collide
        if act in MX_FALLBACK and _mx_ok(MX_ACTS[act][0]) and not _mx_clean(arm, MX_ACTS[act][0]):
            print('mocap', act, 'still clips this body: using', MX_FALLBACK[act]); act = MX_FALLBACK[act]
        mx = (act in ('jump', 'flop', 'squat') or act in MX_ACTS) and _mx_ok({'jump': 'jump', 'flop': 'flop', 'squat': 'squat'}.get(act) or MX_ACTS[act][0])
        if act in SQUASH and not mx: squash(arm, [(a + o, z) for o, z in SQUASH[act]])
        if act == 'jump' and _mx_ok('jump'):   # Mixamo launch + ballistic hang + landing (mixamo.jump)
            import mixamo
            pa = mixamo.jump(arm, f'jump{a}', apex=0.5, hang=0.42, ceiling=headroom(arm, a))
            n = int(pa.frame_range[1]); to, ld = pa['takeoff'], pa['land']
            _strip(t_, f'jmx{a}', a, pa, n, blend=4, repeat=1.0)
            squash(arm, [(a, 1.0), (a + to - 5, 0.9), (a + to, 1.12), (a + to + 6, 1.0), (a + ld - 1, 1.0),
                         (a + ld + 2, 0.84), (a + ld + 7, 1.04), (a + ld + 11, 1.0)])
            continue
        if act == 'jump':   # anticipation, airborne arc on the object, landing
            s1 = _strip(t_, f'js{a}', a, prep(arm, clips['Jump_Start'], loop=False), 18, blend=4, repeat=18 / 32)
            s2 = _strip(t_, f'jl{a}', a + 18, prep(arm, clips['Jump_Loop']), 12, blend=2)
            s3 = _strip(t_, f'jd{a}', a + 30, prep(arm, clips['Jump_Land'], loop=False), 22, blend=3, repeat=22 / 30.4)
            z0 = arm.location.z
            for f, dz in ((a + 14, 0.0), (a + 21, 0.42), (a + 25, 0.46), (a + 32, 0.0)):
                arm.location.z = z0 + dz; arm.keyframe_insert('location', index=2, frame=f)
            arm.location.z = z0
            continue
        if act == 'fright':   # startled hop backwards, away from the other character, hands up
            pa = pose_action(arm, f'fright{a}', P_hands_up)
            _strip(t_, f'fright{a}', a - 2, pa, L + 4, blend=3, repeat=L + 4)
            p0 = _loc_at(arm, a); away = (p0 - other.matrix_world.translation); away.z = 0
            away = away.normalized() * 0.38 if away.length > 1e-3 else Vector((0, 0.38, 0))
            for f, k, dz in ((a, 0.0, 0.0), (a + 5, 0.55, 0.16), (a + 11, 1.0, 0.0)):
                arm.location = p0 + away * k + Vector((0, 0, dz))
                arm.keyframe_insert('location', frame=f)
            arm.location = p0
            continue
        if act == 'double':   # glance, back, whip round: a 36-frame head/torso cycle, played once
            tgt = to_rig(arm, other.matrix_world.translation - arm.matrix_world.translation)
            pa = pose_action(arm, f'double{a}', P_double, frames=37, period=36, target=tgt)
            st_ = _strip(t_, f'double{a}', a, pa, 36, blend=3, repeat=1.0)
            if L > 40:   # hold the shocked end pose for the rest of the line
                ph = pose_action(arm, f'double_end{a}', lambda arm_, t, **k: P_double(arm_, 0.9, target=tgt))
                _strip(t_, f'double_h{a}', a + 37, ph, L - 37, blend=2, repeat=L - 37)
            continue
        if act == 'flop' and mx:   # Mixamo fall flat on the face, small forward travel, stays down
            import mixamo
            pa = mixamo.action(arm, 'flop', travel=0.25); pa.name = f'{arm.name}_flop{a}'
            _strip(t_, f'flop{a}', a, pa, int(pa.frame_range[1]), blend=4, repeat=1.0, hold=True)
            ld = pa.get('impact', 14)
            squash(arm, [(a, 1.0), (a + ld - 1, 1.0), (a + ld + 2, 0.88), (a + ld + 6, 1.02), (a + ld + 9, 1.0)])
            # the clip ends SITTING: lie back flat right after the bump (the joke is "I'm lying down"), held after
            la = lie_action(arm, f'lie{a}', base=pa); t2 = ad.nla_tracks.new(); t2.name = f'lie{a}'
            _strip(t2, f'lie{a}', a + ld + 4, la, 30, blend=14, hold=True)
            ev.append(('lie', a + ld + 4 + 14, b, None))
            continue
        if act == 'stumble' and mx:   # woozy stagger: the upright part of "Stumble Backwards" (it ends SITTING, and in
            import mixamo             # these shorts sitting is a plot point), played back then forward again, so he stays up
            pa = mixamo.action(arm, 'stumble_back', t1=0.85, travel=0.6); pa.name = f'{arm.name}_stumble{a}'
            n = int(pa.frame_range[1]); t2 = ad.nla_tracks.new(); t2.name = f'act{a}b'
            _strip(t_, f'stb{a}', a - 2, pa, n, blend=5, repeat=1.0)
            s2 = _strip(t2, f'stf{a}', a - 2 + n - 4, pa, n, blend=4, repeat=1.0); s2.use_reverse = True
            continue
        if act in MX_ACTS and mx:
            import mixamo
            key, hold, loop = MX_ACTS[act]
            pa = mixamo.action(arm, key); pa.name = f'{arm.name}_{act}{a}'; n = max(1, int(pa.frame_range[1]) - 1)
            if loop: _strip(t_, f'{act}{a}', a - 2, pa, L + 4, blend=6, repeat=(L + 4) / n)   # a clip longer than the line stops with it
            else: _strip(t_, f'{act}{a}', a - 2, pa, n, blend=5, repeat=1.0, hold=hold)
            continue
        if act == 'flop':
            _strip(t_, f'flop{a}', a, prep(arm, clips['Death01'], loop=False), 58, blend=4, repeat=1.0, hold=True); continue
        if act == 'squat':   # real air squats, whole reps over the line (Mixamo if present, else leg-IK squat)
            if mx:
                import mixamo
                pa = mixamo.action(arm, 'squat'); pa.name = f'{arm.name}_squat{a}'; per = int(pa.frame_range[1]) - 1
            else:
                per = 40; pa = squat_action(arm, f'squat{a}', period=per)
            n = max(1, round((L - 4) / per))
            _strip(t_, f'sq{a}', a, pa, n * per, blend=5, repeat=float(n))
            continue
        if act in ('hit', 'punch', 'dance'):
            nm = {'hit': 'Hit_Chest', 'punch': 'Punch_Jab', 'dance': 'Dance_Loop'}[act]
            _strip(t_, f'{act}{a}', a, prep(arm, clips[nm], loop=act == 'dance'), L if act == 'dance' else None, blend=3,
                   repeat=None if act == 'dance' else 1.0); continue
        if act in SHOW_ACTS:   # card / cash / empty wallet held out toward the camera, with an insert
            pa = pose_action(arm, f'{act}{a}', P_phone_show)
            _strip(t_, f'{act}{a}', a - 4, pa, L + 8, blend=6, repeat=L + 8)
            if act == 'card': ob = props.card(f'{arm.name}{a}', kit['card'](k), scale=1.3)
            elif act == 'cash': ob = props.cash(f'{arm.name}{a}', kit['dir'], scale=1.2)
            else: ob = props.wallet(f'{arm.name}{a}', scale=1.25)
            n = (Vector((0, -1, 0)) * 1.6 + Vector((0, 0, 0.35))).normalized()
            place(arm, pa, 'show', ob, toward=n, lift=max(ob.dimensions) * 0.42); props.show(ob, [(a + 2, b - 2)]); ev.append(('screen', a, b, ob))
            if act == 'wallet':   # the moth crawls out toward the camera, flutters in the insert, then flies off
                bpy.context.scene.frame_set(a + 8); Mw = ob.matrix_world; c0 = Mw.translation.copy()
                nv = -(Mw.to_3x3() @ Vector((0, 0, 1))).normalized(); up = Vector((0, 0, 1)); sd = nv.cross(up).normalized()
                path = [nv * 0.01, nv * 0.06 + up * 0.03, nv * 0.1 + up * 0.07 + sd * 0.04, nv * 0.13 + up * 0.1 - sd * 0.03,
                        nv * 0.16 + up * 0.16 + sd * 0.03, nv * 0.3 + up * 0.6 + sd * 0.4]
                props.moth(f'{arm.name}{a}', c0, a + 8, path=[tuple(p_) for p_ in path], life=44, scale=2.2)
            continue
        if act == 'rain':      # make it rain: hands up, bills burst from above the hands twice
            pa = pose_action(arm, f'rain{a}', P_hands_up)
            _strip(t_, f'rain{a}', a - 3, pa, L + 6, blend=4, repeat=L + 6)
            top = arm.matrix_world @ (arm.data.bones['Head'].tail_local + Vector((0, -0.1, 0.25)))
            for j, f0 in enumerate((a + 4, a + max(14, L // 2))):
                props.burst(f'{arm.name}{a}_{j}', top, f0, kit['dir'], 'bills', n=18, up=1.2, spread=1.1, seed=a + j)
            continue
        if act in ('chips', 'spill'):   # bag held in both hands; 'spill' bursts it at the start
            lab = (kit.get('label') or (lambda k_: None))(k)   # the line's "label": a FLOUR / FARINHA sack instead of chips
            fl = act == 'spill' and bool(lab) and lab.upper() in ('FLOUR', 'FARINHA', 'TRIGO')
            bag = props.flour(f'{arm.name}{a}', kit['dir'], scale=0.95, label=lab.upper()) if fl else props.chips(f'{arm.name}{a}', kit['dir'], scale=0.9)
            pa = pose_action(arm, f'{act}{a}', P_hold, lock=TORSO, half=bag.dimensions.x / 2)
            _strip(t_, f'{act}{a}', a - 4, pa, L + 8, blend=6, repeat=L + 8)
            place(arm, pa, 'upright2', bag); props.show(bag, [(a + 2, b - 2)])
            if act == 'spill':
                bpy.context.scene.frame_set(a + 8)
                c_ = bag.matrix_world.translation + Vector((0, 0, 0.15))
                if fl:   # find the ceiling over the sack (a ray straight up) so the cloud stops there and leaves a splat
                    sc_ = bpy.context.scene; dg_ = bpy.context.evaluated_depsgraph_get(); o_ = c_.copy(); ceil_ = None
                    for _i in range(12):
                        hit, loc, nrm, _, ob_, _ = sc_.ray_cast(dg_, o_, Vector((0, 0, 1)), distance=6.0)
                        if not hit: break
                        if nrm.z < -0.5 and not ob_.get('prop') and ob_.parent is None and ob_.type == 'MESH' and loc.z > c_.z + 1.0:
                            ceil_ = loc.z; break
                        o_ = loc + Vector((0, 0, 0.01))
                    print('flour burst at', a + 8, 'ceiling', ceil_ and round(ceil_, 2))
                    props.flour_burst(f'{arm.name}{a}_flour', c_, a + 8, seed=a, ceiling=ceil_)
                else:
                    props.burst(f'{arm.name}{a}_chips', c_, a + 8, kind='chips', n=26, up=1.8, spread=1.2, seed=a)
            continue
        # authored poses (+ props)
        if act == 'point':
            tgt = to_rig(arm, other.matrix_world.translation - arm.matrix_world.translation)
            pa = pose_action(arm, f'point{a}', P_point, target=tgt)
        elif act == 'curl':
            pa = pose_action(arm, f'curl{a}', P_curl, frames=24, period=24)
        elif act in ('open', 'hold'):
            import blocky
            pa = pose_action(arm, f'hold{a}', P_hold, lock=TORSO, half=0.36 * blocky.K / 2)
        elif act in ('read', 'give'):
            pa = pose_action(arm, f'{act}{a}', P_phone if act == 'read' else P_phone_show, lock=TORSO if act == 'read' else ())
        elif act in POSES:
            pa = pose_action(arm, f'{act}{a}', POSES[act], lock=TORSO if act in CONTACT else (('clavicle_l', 'clavicle_r') if act in LOCK else ()))
        else:
            continue
        st = _strip(t_, f'{act}{a}', a - 4, pa, L + 8, blend=6, repeat=None if act == 'curl' else (L + 8) / 1.0)
        if act == 'curl': st.repeat = max(1.0, (L + 8) / 24.0)
        pk = PROP_OF.get(act)
        if pk == 'phone':
            png = kit['screen'](k)
            ob = props.phone(f'{arm.name}{a}', png, scale=1.25)
            if act == 'phone': place(arm, pa, 'look', ob)
            else:
                tgt = to_rig(arm, other.matrix_world.translation - arm.matrix_world.translation); tgt.z = 0
                fwd = Vector((0, -1, 0)); n = (fwd * 1.4 + tgt.normalized()).normalized(); n.z = 0.12
                place(arm, pa, 'show', ob, toward=n); ev.append(('screen', a, b, ob))
            props.show(ob, [(a + 2, b - 2)])
        elif act in ('read', 'give'):
            ob = props.sheet(f'{arm.name}{a}', kit['plan'])
            if act == 'read':   # printed side half toward the camera, half toward his eyes, so the viewer reads it
                place(arm, pa, 'edge', ob, toward=Vector((0.15, -1.0, 0.45))); ev.append(('screen', a, b, ob))
            else:
                tgt = to_rig(arm, other.matrix_world.translation - arm.matrix_world.translation); tgt.z = 0
                place(arm, pa, 'edge', ob, toward=(tgt.normalized() + Vector((0, -0.6, 0))).normalized())
            props.show(ob, [(a + 2, b - 2)])
        elif act == 'sign':
            ob = props.sign(f'{arm.name}{a}', kit['sign'](k)); place(arm, pa, 'sign', ob); props.show(ob, [(a + 2, b - 2)])
            ev.append(('screen', a, b, ob))
        elif act == 'sip':
            ob = props.soda(f'{arm.name}{a}', scale=1.2); place(arm, pa, 'upright', ob); props.show(ob, [(a + 2, b - 2)])
        elif pk == 'dumbbell':
            ob = props.dumbbell(arm); props.show(ob, [(a + 2, b - 2)])
        elif pk == 'gift':
            g, lid = props.gift(); place(arm, pa, 'hold', g)
            if act == 'open':
                props.open_lid(lid, a + 8)
                sh = props.sheet(f'{arm.name}{a}', kit['plan'], scale=0.9)
                gift_rise(g, sh, a + 9)
                props.show(sh, [(a + 8, b - 2)]); ev.append(('gift_open', a, b, g))
            props.show(g, [(a + 2, b - 2)])
    return ev
