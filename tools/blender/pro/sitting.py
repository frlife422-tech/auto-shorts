"""Seated pose made for the blocky bodies, whose thighs are far too short for a human sitting clip.
sit() keeps the clip's arms, head and spine and lays the legs itself: bottom on the seat, back on the backrest, the
knee just past the front edge, soles on the floor when they can reach; small actors get straight legs or let them swing."""
import math
import bpy
from mathutils import Matrix, Quaternion, Vector

SHOE = 0.1              # blocky.SHOE_H
STRETCH = 1.62          # longest cartoon stretch of a shin that is hidden behind the knee


# upper arm and forearm directions (x: outwards, y: -1 = forwards, z: up) that keep block elbows close to the body
ARMS = {'lap': ((0.10, -0.42, -0.90), (-0.30, -0.80, 0.52)), 'table': ((0.16, -0.62, -0.60), (-0.35, -0.90, 0.20)), 'talk': ((0.16, -0.62, -0.77), (-0.10, -0.62, 0.78)), 'point': ((0.12, -0.85, -0.50), (-0.25, -0.95, 0.20)), 'wide': ((0.45, -0.35, -0.82), (0.45, -0.55, 0.70))}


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
    def legs(sw):
        for sd, sg in (('l', 1), ('r', -1)):
            h0 = Vector((sg * q['lx'], 0, L)); h = Vector((sg * q['lx'], -q['slide'], hz)); S = Matrix.Rotation(math.radians(sg * splay), 4, 'Z')
            F = S @ Matrix.Rotation(math.radians(-90), 4, 'X'); P[f'thigh_{sd}'].matrix = Matrix.Translation(h) @ F @ Matrix.Translation(-h0) @ R[f'thigh_{sd}'].matrix_local; up()
            kn = h + F.to_3x3() @ Vector((0, 0, -q['th'])); k0 = Vector((sg * q['lx'], 0, q['knee'])); fz = R[f'foot_{sd}'].head_local.z
            C = S @ Matrix.Rotation(math.radians(sw if q['bent'] else -90), 4, 'X'); Z = Matrix.Diagonal((1, 1, (q['knee'] * q['k'] - fz) / (q['knee'] - fz), 1))
            P[f'calf_{sd}'].matrix = Matrix.Translation(kn) @ C @ Z @ Matrix.Translation(-k0) @ R[f'calf_{sd}'].matrix_local; up()
            an = kn + C.to_3x3() @ Vector((0, 0, -(q['knee'] * q['k'] - fz))); P[f'foot_{sd}'].matrix = Matrix.Translation(an) @ (S @ Matrix.Rotation(math.radians(sw * .55), 4, 'X') if q['bent'] else C) @ Matrix.Translation(-Vector((sg * q['lx'], 0, fz))) @ R[f'foot_{sd}'].matrix_local; up()
            if f'ball_{sd}' in P: P[f'ball_{sd}'].matrix_basis = Matrix()
    legs(swing)
    if q['bent'] and q['w2'] + seat - floor < q['knee'] - .004 and not swing:                 # a low seat (cars): the shins go forward until the heels stand on the floor
        O = [o for o in arm.children if o.parent_type == 'BONE' and o.parent_bone.startswith(('foot', 'ball'))]; lo, hi = -86.0, 0.0
        for _ in range(9):
            m = (lo + hi) / 2; legs(m); z = min((o.matrix_world @ Vector(c)).z for o in O for c in o.bound_box)
            if z < floor + .001: hi = m
            else: lo = m
        legs(lo); q['swing'] = lo
    arms(arm, left, right); return q


NICE = 1.16             # with a footrest the shin keeps (almost) its own length


def perch(arm, seat, depth, floor=0.0):
    """How far a very small body must sit away from the backrest so that its knees pass the front edge (a cushion fills the gap): metres, 0 for everybody else."""
    e = 0.0
    while e < depth - .12 and not plan(arm, seat - floor, depth - e, arm['dims'][3] / 2)['bent']: e += .01
    return e and e + .01


def cushion(arm, back, rz, e, seat, w):
    """Back cushion of thickness e between the backrest and a perched actor."""
    from city import kit
    from figure import cloth
    b = kit.Batch('cushion'); h = min(.36, w * .8); m, p = cloth((0xc4553b, 'knit')), cloth(0x8f3a27); b.box((0, -e / 2, seat + h / 2 + .004), (w, e - .006, h), m, min(.045, e * .42)); q = .035
    b.pipe([(x, -e / 2, seat + .004 + z) for x, z in ((-w / 2, q), (-w / 2 + q, 0), (w / 2 - q, 0), (w / 2, q), (w / 2, h - q), (w / 2 - q, h), (-w / 2 + q, h), (-w / 2, h - q), (-w / 2, q))], .006, p, 6); b.cyl((0, -e + .001, seat + h * .5), .014, .008, p, 12, 'y')
    o = b.done(); o.location = (back[0], back[1], 0); o.rotation_euler = (0, 0, math.radians(rz)); o['movable'] = 1; o['footrest'] = arm.name; return o


def rest_height(arm, seat, depth, floor=0.0):
    """Height of the low stool this body needs under its shoes on a given seat: 0 when the soles reach the floor without a visible stretch."""
    q = plan(arm, seat - floor, depth, arm['dims'][3] / 2); drop = seat - floor + q['w2']; need = drop - NICE * q['knee']
    if not q['hang'] and q['bent']: return 0.0
    if not q['bent']: return 0.0                                                   # legs lie straight on the seat
    return max(0.08, round(need / .02) * .02)


def footrest(arm, h, floor=0.0, kind='stool', front=None):
    """Low stool built under the soles of a seated actor. kind: stool (two planks on splayed legs), pouf (knitted, piped seams), crate (slatted). Returns the object."""
    from city import kit, inside
    from figure import cloth, surf
    wood = inside.mats()['woodd']; S = [o for o in arm.children if o.parent_type == 'BONE' and o.parent_bone.startswith(('foot', 'ball'))]; Mi = arm.matrix_world.inverted(); P = [Mi @ o.matrix_world @ Vector(c) for o in S for c in o.bound_box]
    x0, x1, y0, y1 = min(p.x for p in P) - .035, max(p.x for p in P) + .035, min(p.y for p in P) - .03, max(p.y for p in P) + .015; b = kit.Batch('footrest'); w, d = max(.30, x1 - x0), max(.20, y1 - y0); cx, cy = (x0 + x1) / 2, (y0 + y1) / 2 if front is None else front - d / 2
    if kind == 'pouf' and h >= .12:
        m, p = cloth((0xd9a441, 'knit')), cloth(0xb27c28); b.box((0, 0, h / 2), (w, d, h - .004), m, min(.05, h * .3))
        for z in (h - .035, .035): b.pipe([(-w / 2, -d / 2 + .05, z), (-w / 2 + .05, -d / 2, z), (w / 2 - .05, -d / 2, z), (w / 2, -d / 2 + .05, z), (w / 2, d / 2 - .05, z), (w / 2 - .05, d / 2, z), (-w / 2 + .05, d / 2, z), (-w / 2, d / 2 - .05, z), (-w / 2, -d / 2 + .05, z)], .006, p, 6)
    elif kind == 'crate' and h >= .12:
        m, n = wood, surf(0x9a9aa0, .35, 1.0); k = max(2, int(h / .07)); g = h / k
        for sx in (-1, 1): [b.box((sx * (w / 2 - .02), sy * (d / 2 - .02), h / 2 - .008), (.035, .035, h - .016), m, .004) for sy in (-1, 1)]
        for i in range(k):
            for sy in (-1, 1): b.box((0, sy * (d / 2 - .001), g * (i + .5) - .006), (w, .012, g - .016), m, .003); [b.cyl((sx * (w / 2 - .02), sy * (d / 2 + .006), g * (i + .5) - .006), .004, .003, n, 8, 'y') for sx in (-1, 1)]
            for sx in (-1, 1): b.box((sx * (w / 2 - .001), 0, g * (i + .5) - .006), (.012, d - .02, g - .016), m, .003)
        n_ = max(3, int(w / .09)); [b.box((-w / 2 + w * (i + .5) / n_, 0, h - .008), (w / n_ - .008, d, .016), m, .003) for i in range(n_)]
    else:
        m, r = wood, surf(0x17171a, .8); t = min(.028, h * .3)
        for sy in (-1, 1): b.box((0, sy * d * .255, h - t / 2), (w, d * .47, t), m, .007)
        for sx in (-1, 1):
            b.box((sx * (w / 2 - .06), 0, h - t - .012), (.028, d - .03, .024), m, .004)
            for sy in (-1, 1): a_, e_ = (sx * (w / 2 - .06), sy * (d / 2 - .035), h - t - .012), (sx * (w / 2 - .028), sy * (d / 2 - .018), .008); b.bar(a_, e_, .013, m, 10, .010); b.cyl((e_[0], e_[1], .005), .014, .010, r, 10)
        if h > .15: b.bar((-w / 2 + .045, 0, h * .42), (w / 2 - .045, 0, h * .42), .008, m, 8)
    o = b.done(); z = floor; M = arm.matrix_world @ Vector((cx, cy, 0)); o.location = (M.x, M.y, z); o.rotation_euler = (0, 0, arm.rotation_euler.z); o['movable'] = 1; o['footrest'] = arm.name; return o


def drop_leg_curves(action):
    import chars
    for fc in [f for f in chars.fcurves(action) if any(k in f.data_path for k in ('thigh', 'calf', 'foot', 'ball', 'pelvis', '"root"'))]: fc.mute = True
