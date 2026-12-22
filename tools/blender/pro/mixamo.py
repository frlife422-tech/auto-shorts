"""Mixamo clips -> the blocky Bix/Brutus rig (UE-style bone names).

The Mixamo FBX files themselves are NOT in this repo (the Mixamo licence allows using them in our videos but not
redistributing the files). They live outside the checkout: $MIXAMO_DIR (default ~/.mixamo), or on the render farm
decrypted from an encrypted bundle (see tools/blender/pro/README.md).

Retarget method: world-space delta rotations. Both skeletons rest in a T-pose facing -Y, so for every mapped bone
    target_pose_rot = (source_pose_rot * source_rest_rot^-1) * target_rest_rot     (armature/world space)
which is independent of bone roll and of the differing bone directions (our clavicle points backwards, Mixamo's
does not). The hips translation is scaled by the ratio of pelvis heights. Pose-bone local values are solved
parent-first from the rest matrices, so no depsgraph update is needed per bone.

extract(path) -> clip dict (cached as JSON next to the FBX), bake(arm, clip, name, ...) -> bpy Action.
"""
import contextlib
import os, json, math, bpy
from mathutils import Matrix, Quaternion, Vector

VERSION = 2
# joints that can carry the body on the floor: source name -> (our bone, clearance kind)
JOINTS = {'LeftFoot': 'foot_l', 'RightFoot': 'foot_r', 'LeftToeBase': 'ball_l', 'RightToeBase': 'ball_r',
          'LeftHand': 'hand_l', 'RightHand': 'hand_r'}
MIXAMO_DIR = os.environ.get('MIXAMO_DIR', os.path.expanduser('~/.mixamo'))

MAP = {   # mixamo -> ours
    'Hips': 'pelvis', 'Spine': 'spine_01', 'Spine1': 'spine_02', 'Spine2': 'spine_03', 'Neck': 'neck_01', 'Head': 'Head',
    'LeftShoulder': 'clavicle_l', 'LeftArm': 'upperarm_l', 'LeftForeArm': 'lowerarm_l', 'LeftHand': 'hand_l',
    'RightShoulder': 'clavicle_r', 'RightArm': 'upperarm_r', 'RightForeArm': 'lowerarm_r', 'RightHand': 'hand_r',
    'LeftUpLeg': 'thigh_l', 'LeftLeg': 'calf_l', 'LeftFoot': 'foot_l', 'LeftToeBase': 'ball_l',
    'RightUpLeg': 'thigh_r', 'RightLeg': 'calf_r', 'RightFoot': 'foot_r', 'RightToeBase': 'ball_r',
}


def path_of(name):
    return os.path.join(MIXAMO_DIR, name if name.endswith('.fbx') else name + '.fbx')


def extract(name):
    """Sample a Mixamo FBX: per frame, the world delta rotation of each mapped bone and the hips offset (metres).
    Cached as <name>.clip.json beside the FBX. Imports into a temporary scene and removes everything it added."""
    src = path_of(name); cache = src[:-4] + '.clip.json'
    if os.path.exists(cache) and not os.path.exists(src):   # render farm: only the decrypted extracted clips
        return json.load(open(cache))
    if os.path.exists(cache) and os.path.getmtime(cache) >= os.path.getmtime(src):
        c = json.load(open(cache))
        if c.get('v') == VERSION: return c
    before = set(bpy.data.objects); acts0 = set(bpy.data.actions)
    sc0 = bpy.context.window.scene if bpy.context.window else bpy.context.scene
    tmp = bpy.data.scenes.new('mixamo_tmp')
    if bpy.context.window: bpy.context.window.scene = tmp
    bpy.ops.import_scene.fbx(filepath=src, automatic_bone_orientation=False)
    new = [o for o in bpy.data.objects if o not in before]
    arm = next(o for o in new if o.type == 'ARMATURE')
    act = arm.animation_data.action
    f0, f1 = (int(round(x)) for x in act.frame_range)
    pre = 'mixamorig:' if any(b.name.startswith('mixamorig:') for b in arm.data.bones) else ''
    W = arm.matrix_world
    rest = {}
    for m in MAP:
        b = arm.data.bones.get(pre + m)
        if b is None: continue
        R = (W @ b.matrix_local)
        rest[m] = (R.to_quaternion(), R.translation.copy())
    hips_h = rest['Hips'][1].z
    jrest = {j: [round(x, 5) for x in rest[j][1]] for j in JOINTS if j in rest}
    frames = []
    for f in range(f0, f1 + 1):
        tmp.frame_set(f)
        fr = {}
        for m, (rq, rt) in rest.items():
            P = W @ arm.pose.bones[pre + m].matrix
            d = P.to_quaternion() @ rq.inverted()
            fr[m] = [round(x, 6) for x in d]
            if m == 'Hips': fr['_hips'] = [round(x, 5) for x in (P.translation - rt)]
            if m in JOINTS: fr['_j' + m] = [round(x, 5) for x in P.translation]
        frames.append(fr)
    clip = dict(v=VERSION, name=os.path.basename(src)[:-4], fps=tmp.render.fps, hips_h=hips_h, jrest=jrest, frames=frames)
    for o in [o for o in bpy.data.objects if o not in before]:
        d = o.data; bpy.data.objects.remove(o, do_unlink=True)
        if d is not None and d.users == 0:
            for coll in (bpy.data.armatures, bpy.data.meshes):
                if d.name in coll and coll[d.name] is d: coll.remove(d); break
    for a in [a for a in bpy.data.actions if a not in acts0]: bpy.data.actions.remove(a)
    if bpy.context.window: bpy.context.window.scene = sc0
    bpy.data.scenes.remove(tmp)
    try: json.dump(clip, open(cache, 'w'))
    except OSError: pass
    return clip


def _sample(clip, t):
    """Clip state at source time t (seconds), slerp/lerp between frames; clamps at the ends."""
    fr = clip['frames']; x = max(0.0, min(t * clip['fps'], len(fr) - 1)); i = int(x); u = x - i
    a = fr[i]; b = fr[min(i + 1, len(fr) - 1)]
    out = {}
    for k in a:
        if k.startswith('_'): out[k] = Vector(a[k]).lerp(Vector(b[k]), u)
        else:
            qa = Quaternion(a[k]); qb = Quaternion(b[k])
            if qa.dot(qb) < 0: qb = -qb
            out[k] = qa.slerp(qb, u)
    return out


def duration(clip):
    return (len(clip['frames']) - 1) / clip['fps']


# blocky torsos are single boxes: a realistic spine curve folds them; keep part of each spine/neck rotation
DAMP = {'spine_01': 0.55, 'spine_02': 0.45, 'spine_03': 0.45, 'neck_01': 0.7}


def bake(arm, clip, name, fps=24, t0=0.0, t1=None, speed=1.0, in_place=False, travel=1.0, damp=None, ground=True):
    """Bake clip[t0:t1] onto `arm` as a new Action (frame 1 = t0), one key per frame at scene `fps`.
    in_place: drop the horizontal hips travel (keep the vertical); travel scales it otherwise."""
    t1 = duration(clip) if t1 is None else min(t1, duration(clip))
    n = max(1, int(round((t1 - t0) / speed * fps)))
    states = [_sample(clip, t0 + f / fps * speed) for f in range(n + 1)]
    return bake_states(arm, clip, name, states, in_place=in_place, travel=travel, damp=damp, ground=ground)


def _solve(arm, order, s, hips, damp):
    """Armature-space pose matrices P and local (rotation, pelvis location) for one sampled state."""
    inv = {v: m for m, v in MAP.items()}; P = {}; out = {}
    for b in order:
        m = inv[b.name]; d = s.get(m, Quaternion())
        if b.name in damp: d = Quaternion().slerp(d, damp[b.name])
        R = b.matrix_local
        Pp = P.get(b.parent.name, b.parent.matrix_local) if b.parent is not None else Matrix()
        base = (b.parent.matrix_local.inverted() @ R) if b.parent is not None else R
        C = Pp @ base
        want = (d @ R.to_quaternion()).to_matrix().to_4x4()
        want.translation = C.translation + (hips if b.name == 'pelvis' else Vector())
        P[b.name] = want
        out[b.name] = base.inverted() @ Pp.inverted() @ want
    return P, out


def bake_states(arm, clip, name, states, in_place=False, travel=1.0, damp=None, ground=True, lift=None, air=1.0):
    """Key a list of sampled states (one per frame). ground: the supporting joint (the one nearest the floor in the
    source: a foot, a toe or a hand) keeps the source's height above the floor, scaled to our legs, so a crouch
    doesn't sink the blocky shoes into the floor and an airborne frame stays airborne. lift: optional per-frame
    extra pelvis height (metres, ours) for cartoon hang time."""
    damp = DAMP if damp is None else damp
    B = arm.data.bones
    k = B['pelvis'].head_local.z / clip['hips_h']   # leg-length ratio (pelvis heights)
    order = [b for b in _order(arm) if b.name in MAP.values()]
    jr = clip.get('jrest', {})
    src_clear = {j: (0.05 if 'Hand' in j else jr[j][2]) for j in jr}
    aw = (B['hand_l'].head_local - B['lowerarm_l'].head_local).length * 0.0 + 0.06
    tgt_clear = {j: (aw if 'hand' in bn else B[bn].head_local.z) for j, bn in JOINTS.items() if bn in B}
    act = bpy.data.actions.new(f'{arm.name}_{name}')
    ad = arm.animation_data_create(); keep = ad.action; ad.action = act
    prev = {}; h0 = states[0]['_hips'].copy(); want_low = []
    for f, s in enumerate(states):
        hips = s['_hips'] - Vector((h0.x, h0.y, 0)) if not in_place else Vector((0, 0, s['_hips'].z))
        hips = Vector((hips.x * k * travel, hips.y * k * travel, hips.z * k))
        P, loc = _solve(arm, order, s, hips, damp)
        if ground and jr:
            gaps = {j: s['_j' + j].z - src_clear[j] for j in jr if '_j' + j in s}
            j = min(gaps, key=gaps.get)
            corr = max(gaps[j], 0.0) * k * air + tgt_clear[j] - P[JOINTS[j]].translation.z
            hips.z += corr
            want_low.append(0.0 if gaps[j] < 0.04 else gaps[j] * k * air)
        else:
            want_low.append(None)
        if lift: hips.z += lift[f]
        if (ground and jr) or lift: P, loc = _solve(arm, order, s, hips, damp)
        for b in order:
            q = loc[b.name].to_quaternion()
            if (b.name in prev and prev[b.name].dot(q) < 0) or (b.name not in prev and q.w < 0): q = -q
            prev[b.name] = q.copy()
            pb = arm.pose.bones[b.name]; pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = q
            pb.keyframe_insert('rotation_quaternion', frame=f + 1)
            if b.name == 'pelvis':
                pb.location = loc[b.name].translation; pb.keyframe_insert('location', frame=f + 1)
    if ground and jr: ground_fit(arm, act, want_low, lift)
    declip(arm, act, len(states))
    air = [f for f, w in enumerate(want_low) if w] + [f for f, v in enumerate(lift or []) if v > 0.01]
    if air: act['takeoff'] = min(air) + 1; act['land'] = max(air) + 2
    z = [st['_hips'].z for st in states]; zm = min(z)
    act['impact'] = next(f for f, v in enumerate(z) if v < zm + 0.06) + 1
    ad.action = keep
    for pb in arm.pose.bones: pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0)
    return act


def _arm_hits(arm, side):
    """Face pairs: this side's forearm + hand into the torso, and the whole arm into the head (evaluated pose)."""
    import props
    def grp(bones): return [o for o in arm.children if o.type == 'MESH' and not o.get('prop') and not o.hide_render
                           and o.parent_type == 'BONE' and o.parent_bone in bones]
    fa = props._bvh(grp(('lowerarm_' + side, 'hand_' + side)))[0]; ua = props._bvh(grp(('upperarm_' + side,)))[0]
    to = props._bvh(grp(('spine_02', 'pelvis')))[0]; he = props._bvh(grp(('Head',)))[0]
    n = lambda x, y: len(x.overlap(y)) if x and y else 0
    return n(fa, to) + n(fa, he) + n(ua, he)


def declip(arm, act, nframes, step=4, top=60):
    """Mocap made for slimmer bodies puts a blocky forearm through the belly or a hand through the head (a fall,
    a stumble, hands on the head). Per side, try swinging the upper arm about the shoulder out+forward, forward or
    back+up; per frame take the smallest angle that clears it, keep the axis that clears the most with the least
    total swing, spread it over neighbouring frames (eases in/out) and re-key the upper arm."""
    from mathutils import Matrix, Vector as V
    sc = bpy.context.scene; ad = arm.animation_data; nla = ad.use_nla; ad.use_nla = False
    for side, sg in (('l', 1), ('r', -1)):
        pb = arm.pose.bones['upperarm_' + side]
        def swing(th, axis):
            S = pb.head.copy()
            pb.matrix = Matrix.Translation(S) @ Matrix.Rotation(math.radians(th), 4, axis) @ Matrix.Translation(-S) @ pb.matrix
            bpy.context.view_layer.update()
        bad = []
        for f in range(1, nframes + 1):
            sc.frame_set(f)
            if _arm_hits(arm, side) > 4: bad.append(f)
        if not bad: continue
        best = None
        for axis in ((V((0, -sg, 0)) + V((-0.6, 0, 0))).normalized(), V((-1, 0, 0)), V((1, 0, 0))):
            need = [0.0] * (nframes + 2); miss = 0
            for f in bad:
                th = step
                while th <= top:
                    sc.frame_set(f); swing(th, axis)
                    if _arm_hits(arm, side) <= 4: break
                    th += step
                if th > top: miss += 1
                need[f] = min(th, top)
            cost = (miss, sum(need))
            if best is None or cost < best[0]: best = (cost, axis, need)
            if miss == 0 and max(need) <= 12: break
        (miss, tot), axis, need = best
        act['unresolved'] = act.get('unresolved', 0) + miss
        ease = [max(need[g] * max(0.0, 1 - abs(f - g) / 5) for g in range(len(need))) for f in range(len(need))]
        prev = None
        for f in range(1, nframes + 1):
            if ease[f] <= 0: prev = None; continue
            sc.frame_set(f); swing(ease[f], axis); q = pb.rotation_quaternion.copy()
            if prev is not None and prev.dot(q) < 0: q = -q
            pb.rotation_quaternion = q; pb.keyframe_insert('rotation_quaternion', frame=f); prev = q
        print('declip', act.name, side, 'axis', tuple(round(x, 2) for x in axis), 'max', max(need), 'deg on', len(bad), 'frames, unresolved', miss)
    ad.use_nla = nla


def lowest(arm):
    """Lowest point (armature space z) of the character's own block meshes in the evaluated pose."""
    from mathutils import Vector as V
    Mi = arm.matrix_world.inverted(); lo = 1e9
    for o in arm.children_recursive if hasattr(arm, 'children_recursive') else arm.children:
        if o.type != 'MESH' or o.get('prop') or o.hide_render: continue
        M = Mi @ o.matrix_world
        for c in o.bound_box: lo = min(lo, (M @ V(c)).z)
    return lo


def highest(arm, act):
    """Highest point (armature space z) of the character's blocks over the whole action."""
    sc = bpy.context.scene; ad = arm.animation_data_create(); keep = ad.action; ad.action = act
    if hasattr(ad, 'action_slot') and len(act.slots): ad.action_slot = act.slots[0]
    Mi = arm.matrix_world.inverted(); hi = -1e9; f0 = sc.frame_current
    for f in range(1, int(act.frame_range[1]) + 1, 2):
        sc.frame_set(f); Mi = arm.matrix_world.inverted()
        for o in arm.children:
            if o.type != 'MESH' or o.get('prop'): continue
            M = Mi @ o.matrix_world
            for c in o.bound_box: hi = max(hi, (M @ Vector(c)).z)
    ad.action = keep; sc.frame_set(f0)
    return hi


def ground_fit(arm, act, want_low, lift=None):
    """Shift the pelvis per frame so the lowest block sits exactly on the floor while the source is supported
    (no sinking, no floating) and never goes below the scaled source clearance while airborne."""
    sc = bpy.context.scene; ad = arm.animation_data; ad.action = act
    if hasattr(ad, 'action_slot') and len(act.slots): ad.action_slot = act.slots[0]
    P = arm.data.bones['pelvis']; root = P.parent
    base = (root.matrix_local.inverted() @ P.matrix_local) if root else P.matrix_local
    Pp = root.matrix_local if root else Matrix()
    toloc = (base.inverted() @ Pp.inverted()).to_3x3()
    fcs = {fc.array_index: fc for fc in _fcurves(act) if fc.data_path == 'pose.bones["pelvis"].location'}
    f_old = sc.frame_current
    for f, w in enumerate(want_low):
        if w is None: continue
        w = w + (lift[f] if lift else 0.0)
        sc.frame_set(f + 1); dz = w - lowest(arm)
        if abs(dz) < 1e-4: continue
        d = toloc @ Vector((0, 0, dz))
        for i, fc in fcs.items():
            for kp in fc.keyframe_points:
                if abs(kp.co.x - (f + 1)) < 1e-3:
                    kp.co.y += d[i]; kp.handle_left.y += d[i]; kp.handle_right.y += d[i]
    sc.frame_set(f_old)


def _fcurves(act):
    try:
        import chars
        return list(chars.fcurves(act))
    except Exception:
        return list(act.fcurves)


def jump(arm, name='jump', fps=24, apex=0.45, hang=0.42, land_speed=1.35, ceiling=None):
    """A full cartoon jump from 'Jumping Up' (anticipation crouch + launch, which ends airborne): the launch is
    followed by a ballistic arc with `hang` seconds of air time and `apex` extra metres (scaled to the body), then
    the launch played backwards and faster as the landing (legs reach, touch down, absorb into a crouch, stand).
    ceiling: rig-space height of the lowest thing above (ceiling, fan); the jump keeps 12 cm clear of it by giving
    up, in order: hang height, launch height (down to a 25 % hop), arms overhead (they swing out instead)."""
    B = arm.data.bones; sz = B['pelvis'].head_local.z / 0.66   # Brutus = 1
    plan = [(apex, 1.0, 1.0)]
    if ceiling is not None:
        plan += [(apex * f, 1.0, 1.0) for f in (0.6, 0.3)] + [(0.0, a_, 1.0) for a_ in (0.75, 0.5, 0.25)] \
            + [(0.0, 0.25, r) for r in (0.6, 0.35, 0.15)]
    act = None
    for ap, air, arms in plan:
        if act is not None: bpy.data.actions.remove(act)
        act = _jump_once(arm, name, fps, ap, hang if ap > 0 else hang * 0.5, land_speed, air, arms, sz)
        if ceiling is None: return act
        top = highest(arm, act)
        if top <= ceiling - 0.12: break
    else:
        print('jump: no clearance under', round(ceiling, 2), 'top', round(top, 2), arm.name)
    act['top'] = top
    return act


def _jump_once(arm, name, fps, apex, hang, land_speed, air, arms, sz):
    clip = extract('Jumping Up'); T = duration(clip)
    up = [_sample(clip, f / fps) for f in range(int(T * fps) + 1)]
    top = up[-1]; na = max(2, int(hang * fps))
    hang_states = [top] * na
    down = [_sample(clip, T - f / fps * land_speed) for f in range(int(T / land_speed * fps) + 1)]
    settle = [down[-1]] * int(0.25 * fps)
    states = up + hang_states + down + settle
    lift = [0.0] * len(up) + [4 * apex * sz * (i + 1) / (na + 1) * (1 - (i + 1) / (na + 1)) for i in range(na)] \
        + [0.0] * (len(down) + len(settle))
    damp = dict(DAMP); damp.update({'neck_01': 0.35, 'Head': 0.45})   # don't throw the big block head back
    if arms < 1.0:   # arms stay nearer their start pose (down by the sides), never toward the rig's T-pose rest
        s0 = up[0]; AB = ('Shoulder', 'Arm', 'ForeArm', 'Hand')
        states = [{k: (s0[k].slerp(v, arms) if not k.startswith('_') and any(x in k for x in AB) and k in s0 else v)
                   for k, v in st.items()} for st in states]
    return bake_states(arm, clip, name, states, in_place=True, lift=lift, damp=damp, air=air)


def _order(arm):
    out = []
    def walk(b):
        out.append(b)
        for c in b.children: walk(c)
    for b in arm.data.bones:
        if b.parent is None: walk(b)
    return out


# clip library: our action name -> (file, t0, t1, options)  (times in seconds of the source clip)
LIB = {
    'squat': ('Air Squat', None, None, dict(in_place=True)),
    'jump': ('Jumping Up', None, None, dict(in_place=True)),
    'flop': ('Stumble Backwards', None, None, dict(travel=0.25)),   # stumbles, drops on the backside and gets up again (to lie down use the beat's 'falls')
    'faceplant': ('Fall Flat', None, None, dict(travel=0.35)),
    'trip': ('Tripping', None, None, dict(travel=0.6)),
    'stumble_back': ('Stumble Backwards', None, None, dict(travel=0.6)),
    'throw': ('Throw Object', None, None, dict(in_place=True)),
    'pickup': ('Picking Up Object', None, None, dict(in_place=True)),
    'terrified': ('Terrified', None, None, dict(in_place=True)),
    'curl_mx': ('Bicep Curl', None, None, dict(in_place=True)),
    'thinking': ('Thinking', None, None, dict(in_place=True)),
    'angry_mx': ('Angry Gesture', None, None, dict(in_place=True)),
    'pushup': ('Push Up', None, None, dict(in_place=True)),
    'burpee': ('Burpee', None, None, dict(in_place=True)),
    'sneak': ('Sneak Walk', None, None, dict(in_place=True)),
    'victory': ('Victory', None, None, dict(in_place=True)),
    'cheer': ('Cheering', None, None, dict(in_place=True)),
    'defeated': ('Defeated', None, None, dict(in_place=True, damp={'spine_01': 0.45, 'spine_02': 0.35, 'spine_03': 0.35, 'neck_01': 0.3, 'Head': 0.3})),   # same hung head as 'sad'
    'laugh': ('Laughing', None, None, dict(in_place=True)),
    'talk_mx': ('Talking', None, None, dict(in_place=True)),
    'jacks': ('Jumping Jacks', None, None, dict(in_place=True)),
    'head_no': ('Shaking Head No', None, None, dict(in_place=True)),
    'texting': ('Texting While Standing', None, None, dict(in_place=True)),
    # the clip hangs the head ~45 deg: on the big block head a close-up then shows only the hair top
    'sad': ('Sad Idle', None, None, dict(in_place=True, damp={'spine_01': 0.45, 'spine_02': 0.35, 'spine_03': 0.35, 'neck_01': 0.3, 'Head': 0.3})),
}


def available(key):
    if os.environ.get('NO_MIXAMO'): return False
    f = LIB.get('jump' if key == 'jump' else key)
    if not f: return False
    p = path_of(f[0])
    return os.path.exists(p) or os.path.exists(p[:-4] + '.clip.json')


@contextlib.contextmanager
def workshop():
    """Build new objects in an empty scene, then hand them to the main one (a pose update no longer touches the set)."""
    win = bpy.context.window
    if win is None or os.environ.get('MX_NOSOLO'): yield; return
    main = win.scene; tmp = bpy.data.scenes.new('workshop'); tmp.render.fps = main.render.fps; tmp.frame_set(main.frame_current)
    try:
        win.scene = tmp; yield
    finally:
        made = list(tmp.collection.all_objects); win.scene = main
        for o in made:
            if o.name not in main.objects: main.collection.objects.link(o)
        bpy.data.scenes.remove(tmp); bpy.context.view_layer.update()


@contextlib.contextmanager
def solo(arm):
    """Bake inside a scene that holds only this character: every pose update then re-evaluates one rig, not the whole
    street (thousands of meshes and a crowd). Same rig, same numbers."""
    win = bpy.context.window
    if win is None or os.environ.get('MX_NOSOLO'): yield; return
    main = win.scene; tmp = bpy.data.scenes.new('mx_bake'); tmp.render.fps = main.render.fps; f = main.frame_current
    todo = [arm] + list(arm.children_recursive); p = arm.parent
    while p is not None: todo.append(p); p = p.parent
    for o in todo: tmp.collection.objects.link(o)
    try:
        win.scene = tmp; bpy.context.view_layer.update(); yield
    finally:
        win.scene = main; bpy.data.scenes.remove(tmp); main.frame_set(f)


def action(arm, key, fps=24, **kw):
    with solo(arm): return _action(arm, key, fps=fps, **kw)


def _action(arm, key, fps=24, **kw):
    if key == 'jump': return jump(arm, fps=fps, **kw)
    f, t0, t1, opt = LIB[key]
    clip = extract(f)
    t0 = kw.pop('t0', t0); t1 = kw.pop('t1', t1)
    o = dict(opt); o.update(kw)
    if key in os.environ.get('MX_NODAMP', '').split(','): o.pop('damp', None)   # testing: the clip as it was
    return bake(arm, clip, key, fps=fps, t0=t0 or 0.0, t1=t1, **o)
