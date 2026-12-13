# Locomotion on the blocky rig: walk, sneak (tiptoe, looking around), desperate run, along a path in the set.
# Foot locking: the mocap loops walk in place, so the body must travel at exactly the speed the planted foot slides
# backwards in the loop. stride_speed() measures that speed on this character's rig (short legs = short strides) and
# travel() moves the armature at that speed, so the planted foot stays still on the floor (qa_scene checks it).
import bpy, math
from mathutils import Vector, Quaternion
import chars, blocky

STYLE = {   # clip, playback (1 = mocap speed; >1 slower), extra lean (deg, forward), head scan (deg), squash on footfalls
    'walk': ('Walk_Loop', 0.78, 0, 0, 0.0),        # short block legs: quicker cadence than the mocap reads better
    'sneak': ('Crouch_Fwd_Loop', 0.75, 0, 34, 0.0),
    'run': ('Sprint_Loop', 1.0, 14, 0, 0.0),
    'jog': ('Jog_Fwd_Loop', 1.0, 6, 0, 0.0),
}
PER = {'brutus': {'run': (1.2, 8, 0.05), 'walk': (0.9, 0, 0.03)},   # heavy: slower cadence, less lean, weight on each step
       'bix': {'run': (0.85, 22, 0.0)}}       # light: quick cadence, big lean


def _mute(arm, on):
    ad = arm.animation_data; old = []
    if ad:
        for t in ad.nla_tracks: old.append(t.mute); t.mute = on
    return old


def stride_speed(arm, act, n=None):
    """Speed (m per frame, world) at which the planted foot slides backwards in this looping clip on this rig."""
    ad = arm.animation_data; keep = ad.action; muted = [t.mute for t in ad.nla_tracks]
    for t in ad.nla_tracks: t.mute = True
    ad.action = act
    if hasattr(ad, 'action_slot') and len(act.slots): ad.action_slot = act.slots[0]
    f0, f1 = int(act.frame_range[0]), int(act.frame_range[1]); sc = bpy.context.scene; fk = sc.frame_current
    P = []
    for f in range(f0, f1 + 1):
        sc.frame_set(f)
        P.append({s: arm.pose.bones[f'foot_{s}'].head.copy() for s in ('l', 'r')})   # armature space
    # speed = the v that minimises the planted foot's slide: weighted median of the foot's backward step per frame,
    # each frame weighted by how close the foot is to the floor (soft contact, 8 mm falloff)
    v = []
    for s in ('l', 'r'):
        zmin = min(p[s].z for p in P)
        for i in range(1, len(P)):
            h = max(P[i][s].z, P[i - 1][s].z) - zmin
            v.append((P[i][s].y - P[i - 1][s].y, math.exp(-h / 0.008)))
    v.sort(); tot = sum(w for _, w in v); acc = 0.0; spd = 0.0
    for dy, w in v:
        acc += w
        if acc >= tot / 2: spd = dy; break
    ad.action = keep
    for t, m in zip(ad.nla_tracks, muted): t.mute = m
    sc.frame_set(fk)
    return max(0.004, spd * arm.scale.y), (f1 - f0)


def _face(d):
    return math.atan2(d.x, -d.y)   # yaw that turns the rig's -Y toward d


def _lin(ob, path):
    ad = ob.animation_data
    for fc in chars.fcurves(ad.action):
        if fc.data_path in ('location', 'rotation_euler'):
            for p in fc.keyframe_points:
                if p.co.x in path: p.interpolation = 'LINEAR'


def travel(arm, clips, points, f0, style='walk', end_yaw=None, name=None, max_frames=None):
    """Move `arm` through world points (x, y) starting at frame f0 with the style's loop, feet locked. Keys location
    (constant speed, linear) and yaw (quick turn into each leg, settle to end_yaw at the end), adds the loop strip,
    lean and head scan. Returns the arrival frame."""
    who = arm.name; clip, play, lean, scan, sq = STYLE[style]
    if style in PER.get(who, {}): play, lean, sq = PER[who][style]
    act = blocky.prep(arm, clips[clip])
    spd, n = stride_speed(arm, act)
    spd /= play                                     # slower playback = slower feet = slower travel
    z = arm.location.z; pts = [arm.location.copy()] + [Vector((x, y, z)) for x, y in points]
    if max_frames:   # no time to get all the way: stop where the time runs out
        left = spd * max_frames; cut = [pts[0]]
        for i in range(1, len(pts)):
            L = (pts[i] - pts[i - 1]).length
            if L <= left: cut.append(pts[i]); left -= L
            else:
                if left > 0.2: cut.append(pts[i - 1] + (pts[i] - pts[i - 1]) * (left / L))
                break
        pts = cut
    f = float(f0); keys = []
    arm.keyframe_insert('location', frame=f0); arm.keyframe_insert('rotation_euler', index=2, frame=f0)
    yaw = arm.rotation_euler.z
    for i in range(1, len(pts)):
        d = pts[i] - pts[i - 1]; L = d.length
        if L < 1e-3: continue
        ny = _face(d); ny = yaw + ((ny - yaw + math.pi) % (2 * math.pi) - math.pi)   # shortest turn
        arm.rotation_euler.z = ny; arm.keyframe_insert('rotation_euler', index=2, frame=f + 5); yaw = ny
        f += L / spd; arm.location = pts[i]; arm.keyframe_insert('location', frame=f); keys.append(f)
        arm.keyframe_insert('rotation_euler', index=2, frame=f)
    f1 = int(round(f))
    if end_yaw is not None:
        ey = yaw + ((end_yaw - yaw + math.pi) % (2 * math.pi) - math.pi)
        arm.rotation_euler.z = ey; arm.keyframe_insert('rotation_euler', index=2, frame=f1 + 8)
    _lin(arm, set([float(f0)] + keys))
    tr = arm.animation_data.nla_tracks.new(); tr.name = name or f'move{f0}'
    s = tr.strips.new(tr.name, int(f0) - 3, act); s.scale = play
    cyc = (s.action_frame_end - s.action_frame_start) * play
    s.repeat = max(0.3, (f1 - f0 + 6) / cyc); s.blend_in = s.blend_out = 4; s.extrapolation = 'NOTHING'
    blocky.safe_end(arm, s)
    _extras(arm, tr.name, f0, f1, lean, scan)
    if sq:   # heavy steps: a small squash on every footfall (twice per cycle)
        s0 = arm.scale.copy(); step = cyc / 2; t = f0 + step * 0.5
        while t < f1:
            for dt, zz in ((0, 1.0), (2, 1 - sq), (5, 1.0)):
                arm.scale = (s0.x, s0.y, s0.z * zz); arm.keyframe_insert('scale', frame=int(t + dt))
            t += step
        arm.scale = s0
    return f1


def _extras(arm, name, f0, f1, lean, scan):
    """Lean (spine pitch) and head scan (yaw left/right) layered over the loop (COMBINE strip)."""
    if not lean and not scan: return
    act = bpy.data.actions.new(f'{arm.name}_{name}_x')
    def key(bone, f, q):
        pb = arm.pose.bones[bone]; pb.rotation_mode = 'QUATERNION'; keep = pb.rotation_quaternion.copy()
        pb.rotation_quaternion = q; pb.keyframe_insert('rotation_quaternion', frame=f, group=bone); pb.rotation_quaternion = keep
    ad = arm.animation_data; kept = ad.action; ad.action = act
    I = Quaternion()
    if lean:   # bend forward around the bone's local X (rest pose bones point up: X is the side axis)
        q = Quaternion((1, 0, 0), math.radians(lean))
        for f, qq in ((f0 - 3, I), (f0 + 4, q), (f1 - 2, q), (f1 + 4, I)): key('spine_01', f, qq)
    if scan:   # look around: left, right, left... (around the head's local Y = its up axis)
        T = 22; t = f0 + 4; k = 0
        key('Head', f0 - 2, I)
        while t < f1 - 4:
            key('Head', t, Quaternion((0, 1, 0), math.radians(scan * (1 if k % 2 == 0 else -1)))); t += T; k += 1
        key('Head', f1 + 2, I)
    ad.action = kept
    tr = ad.nla_tracks.new(); tr.name = name + '_x'
    s = tr.strips.new(tr.name, int(f0) - 3, act); s.blend_type = 'COMBINE'; s.extrapolation = 'NOTHING'
