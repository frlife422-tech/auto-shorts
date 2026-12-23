"""Seated pose made for the blocky bodies, whose thighs are far too short for a human sitting clip.
sit() keeps the clip's arms, head and spine and lays the legs itself: bottom on the seat, back on the backrest, the
knee just past the front edge, soles on the floor when they can reach; small actors get straight legs or let them swing."""
import math
import bpy
from mathutils import Matrix, Quaternion, Vector

SHOE = 0.1              # blocky.SHOE_H
STRETCH = 1.62          # longest cartoon stretch of a shin that is hidden behind the knee


# upper arm and forearm directions (x: outwards, y: -1 = forwards, z: up) that keep block elbows close to the body
ARMS = {'lap': ((0.10, -0.42, -0.90), (-0.30, -0.80, 0.52)), 'talk': ((0.16, -0.62, -0.77), (-0.10, -0.62, 0.78)), 'point': ((0.12, -0.85, -0.50), (-0.25, -0.95, 0.20)), 'wide': ((0.45, -0.35, -0.82), (0.45, -0.55, 0.70))}


def arms(arm, left='lap', right='lap'):
    P, R, up = arm.pose.bones, arm.data.bones, bpy.context.view_layer.update
    for sd, sg, n in (('l', 1, left), ('r', -1, right)):
        if not n: continue
        U, F = (Vector((sg * d[0], d[1], d[2])).normalized() for d in ARMS[n]); q = Vector((sg, 0, 0)).rotation_difference(U)
        for b, r in ((f'clavicle_{sd}', None), (f'upperarm_{sd}', q), (f'lowerarm_{sd}', U.rotation_difference(F) @ q), (f'hand_{sd}', None)):
            if r is None: P[b].matrix_basis = Matrix()
            else: h = P[b].matrix.translation.copy(); P[b].matrix = Matrix.Translation(h) @ (r.to_matrix() @ R[b].matrix_local.to_3x3()).to_4x4()
            up()


def plan(arm, seat, depth, back):
    """seat = height of the seat top above the floor; depth = usable depth, backrest to front edge; back = how far the
    posed back sticks out behind the actor's origin. All metres."""
    L, knee, LW, TD, lx, TH = arm['dims']; big = 'shorts' in ' '.join(o.name for o in arm.children); th = L - knee; w2 = LW / 2 + (0.032 if arm.get('cast') and big else 0.026 if big else 0.012 if arm.get('cast') else 0.004)
    need = depth + 0.03 + LW * 0.06 - (back + th - LW * 0.49)                     # how far the thighs must slide out of the body for the shins to clear the edge
    bent = need <= TD * 0.5 + 0.03; slide = max(0.0, need) if bent else min(TD * 0.45, max(0.0, depth + 0.03 + SHOE - (back + L)))
    if not bent and back + slide + L - SHOE < depth: w2 = LW / 2 + 0.024              # the heels rest on the seat too
    drop = seat + w2; k = min(STRETCH, max(1.0, drop / knee)) if bent else 1.0
    if bent and drop / knee > STRETCH: k = 1.12                                  # out of reach: they hang
    return dict(L=L, knee=knee, LW=LW, TD=TD, lx=lx, th=th, w2=w2, bent=bent, slide=slide, k=k, hang=bent and drop - k * knee > 0.03)


def reach(arm, a, h0, h1):
    """Furthest point of the trunk behind the actor's origin between the heights h0 and h1, and its lowest point."""
    dx, dy = -math.sin(a), math.cos(a); o = arm.matrix_world.translation; m = 0.0; low = 9e9
    for c in arm.children:
        if c.get('flap') or c.get('held') or c.hide_render: continue
        if c.type == 'MESH' and (c.parent_type == 'BONE' and c.parent_bone in ('spine_02', 'pelvis') if arm.get('cast') else any(k in c.name for k in ('torso', 'waist', 'hem', 'belt', 'jacket', 'coat', 'apron'))):
            for v in c.data.vertices:
                w = c.matrix_world @ v.co; low = min(low, w.z)
                if h0 < w.z < h1: m = max(m, (w.x - o.x) * dx + (w.y - o.y) * dy)
    return m, low


def sit(arm, back, rz, seat, depth, floor=0.0, splay=7.0, swing=0.0, lean=0.0, high=0.55, left='lap', right='lap'):
    """back = world point (x, y) on the backrest face, in the middle of the actor; rz = facing (0 looks to -y).
    seat, floor = world heights; high = height of the backrest above the seat; lean = share of the clip's spine kept."""
    a = math.radians(rz); P = arm.pose.bones; R = arm.data.bones; up = bpy.context.view_layer.update; L = arm['dims'][0]
    for n in [b.name for b in R if b.name.startswith(('foot', 'ball'))]: R[n].inherit_scale = 'NONE'          # the shin stretches, the shoe does not
    arm.rotation_euler = (0, 0, a); arm.location = (back[0], back[1], seat - L); I = Quaternion()
    for n in ('root', 'pelvis'):
        if n in P: P[n].matrix_basis = Matrix()
    for n in ('spine_01', 'spine_02', 'spine_03'):
        if n in P: P[n].rotation_quaternion = I.slerp(P[n].rotation_quaternion, lean); P[n].location = (0, 0, 0)
    up(); be, low = reach(arm, a, seat - 0.1, seat + high + 0.1); q = plan(arm, seat - floor, depth, be); q['base'] = seat - low + 0.002; off = be - 0.008; arm.location = (back[0] + math.sin(a) * off, back[1] - math.cos(a) * off, seat + q['base'] - L)
    up(); hz = L - q['base'] + q['w2']                            # thigh axis height in armature space
    for sd, sg in (('l', 1), ('r', -1)):
        h0 = Vector((sg * q['lx'], 0, L)); h = Vector((sg * q['lx'], -q['slide'], hz)); S = Matrix.Rotation(math.radians(sg * splay), 4, 'Z')
        F = S @ Matrix.Rotation(math.radians(-90), 4, 'X'); P[f'thigh_{sd}'].matrix = Matrix.Translation(h) @ F @ Matrix.Translation(-h0) @ R[f'thigh_{sd}'].matrix_local; up()
        kn = h + F.to_3x3() @ Vector((0, 0, -q['th'])); k0 = Vector((sg * q['lx'], 0, q['knee'])); fz = R[f'foot_{sd}'].head_local.z
        C = S @ Matrix.Rotation(math.radians(swing if q['bent'] else -90), 4, 'X'); Z = Matrix.Diagonal((1, 1, (q['knee'] * q['k'] - fz) / (q['knee'] - fz), 1))
        P[f'calf_{sd}'].matrix = Matrix.Translation(kn) @ C @ Z @ Matrix.Translation(-k0) @ R[f'calf_{sd}'].matrix_local; up()
        an = kn + C.to_3x3() @ Vector((0, 0, -(q['knee'] * q['k'] - fz))); P[f'foot_{sd}'].matrix = Matrix.Translation(an) @ C @ Matrix.Translation(-Vector((sg * q['lx'], 0, fz))) @ R[f'foot_{sd}'].matrix_local; up()
        if f'ball_{sd}' in P: P[f'ball_{sd}'].matrix_basis = Matrix()
    arms(arm, left, right); return q


def drop_leg_curves(action):
    import chars
    for fc in [f for f in chars.fcurves(action) if any(k in f.data_path for k in ('thigh', 'calf', 'foot', 'ball', 'pelvis', '"root"'))]: fc.mute = True
