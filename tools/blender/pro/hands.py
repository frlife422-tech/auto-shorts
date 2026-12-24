"""Hands with fingers for every body: a palm, four fingers of two phalanges, a thumb and nails, on their own bones (x_f<finger><joint>_<side>,
x_t<joint>_<side>), so mocap never touches them. The grip is solved, not posed: the object is laid against the palm and each finger closes
until its block meets the object (BVH contact), so it wraps round without going through.

Hand space (rest pose of a bone hand_<side>, origin at the wrist): f = towards the fingertips, t = towards the thumb, p = out of the palm.
    size(W)                     hand size H for an arm of width W
    build(fig, side, mat)       blocks + bones to add
    pose(arm, side, shape)      shape = a name of SHAPES, or the list solved by grip()
    grip(arm, side, o, kind)    parent object o to the hand and return the closed shape (also stored as o['shape'])"""
import math
import bpy, numpy as np
from mathutils import Matrix, Quaternion, Vector
from mathutils.bvhtree import BVHTree

rad = math.radians
PL, PW, PT, PZ = .52, .90, .34, .10          # palm: length, width, thickness, height of its middle over the arm's axis (shares of H)
FL = (.33, .29); FT = .215                   # finger phalanges and thickness
TB = (.17, -.565, .05); TL = (.30, .26); TT = .235   # thumb: root (f, y, z), phalanges, thickness
GX = .42                                     # where a held thing sits along the palm
UNDER = PZ - PT / 2                          # underside of the palm
LANE = [(-.3375 + .225 * i) for i in range(4)]        # y of the fingers, index first
# (first joint, second joint) per finger, index first, then thumb (closing angle, splay outwards, second joint)
SHAPES = {
    'relax': [(16, 22), (22, 28), (28, 34), (34, 40), (28, 30, 22)], 'open': [(-4, 4), (-5, 4), (-5, 4), (-3, 5), (6, 52, 0)], 'flat': [(2, 2), (2, 2), (2, 2), (2, 2), (4, 26, 4)],
    'fist': [(88, 96), (88, 96), (88, 96), (88, 96), (62, 0, -58)], 'point': [(0, 2), (88, 96), (88, 96), (88, 96), (62, 0, -58)], 'thumb': [(88, 96), (88, 96), (88, 96), (88, 96), (-6, 88, -8)],
    'peace': [(-4, 2), (0, 2), (88, 96), (88, 96), (62, 0, -58)], 'claw': [(24, 52), (24, 52), (26, 52), (28, 52), (44, 26, 30)], 'phone_tap': [(34, 30), (70, 86), (78, 90), (84, 92), (40, 12, 20)], 'cup': [(38, 40), (40, 42), (42, 44), (44, 46), (56, 8, -30)],
}


def size(W): return .155 + .5 * (W - .13)


def names(side): return [[f'x_f{i}{j}_{side}' for j in range(2)] for i in range(4)] + [[f'x_t{j}_{side}' for j in range(2)]]


def build(s, d, m, nail=None):
    """Blocks of one hand, rigid on their bones; s = figure.Fig. Bones are created by Fig.finish()."""
    from city import kit
    sg = 1 if d == 'l' else -1; H = s.HA; o = Vector((sg * (s.ax + s.AL), 0, s.az)); at = lambda x, y, z: (o.x + sg * x * H, y * H, o.z + z * H); W = s.AW
    s.B(f'hand_{d}', 'hand', (H * (PL + .05), H * PW, H * PT), at(PL / 2 - .025, 0, PZ), m, bevel=H * .085, seg=4)
    s.B(f'hand_{d}', 'wrist', (H * .22, min(W * .8, H * .74), min(W * .7, H * .40)), at(-.02, 0, .05), m, bevel=H * .07)
    b = s.new('fingers'); own = []                                                    # one mesh, every phalanx weighted to one bone
    def part(bone, fn): n0 = sum(len(v) for v in b.v); fn(); own.append((bone, n0, sum(len(v) for v in b.v)))
    bones = []; nail = nail or m
    for i, y in enumerate(LANE):
        k = (.94, 1.05, 1.0, .82)[i]; x = PL - .015; z = PZ - .015
        for j in range(2):
            ln = FL[j] * k; nm = f'x_f{i}{j}_{d}'; th = FT * (1 - .05 * j); bones.append((nm, at(x, y, z), at(x + ln, y, z), f'x_f{i}0_{d}' if j else f'hand_{d}'))
            part(nm, lambda: (b.box(at(x + ln / 2 - (.03 if j == 0 else .012), y, z), ((ln + (.06 if j == 0 else .024)) * H, th * H, th * H * 1.06), m, H * .052), j and nail is not m and b.box(at(x + ln - .068, y, z + th * .53), (H * .105, H * th * .62, H * .014), nail, H * .006))); x += ln
    x, y, z = TB
    for j in range(2):
        nm = f'x_t{j}_{d}'; ln = TL[j]; th = TT * (1 - .06 * j); bones.append((nm, at(x, y, z), at(x + ln, y, z), f'x_t0_{d}' if j else f'hand_{d}'))
        part(nm, lambda: (b.box(at(x + ln / 2 - (.045 if j == 0 else .012), y, z), ((ln + (.09 if j == 0 else .024)) * H, th * H, th * H), m, H * .056), j and nail is not m and b.box(at(x + ln - .07, y - th * .505, z), (H * .11, H * .014, H * th * .62), nail, H * .006))); x += ln
    ob = b.done(coll='cast'); ob.parent = s.arm; ob['fingers'] = d; ob.name = f'{s.name}_fingers_{d}'
    for nm, a, c in own: ob.vertex_groups.new(name=nm).add(list(range(a, c)), 1.0, 'REPLACE')
    md = ob.modifiers.new('arm', 'ARMATURE'); md.object = s.arm; s.fbones += bones; return ob


def bones(s):
    """Edit mode: add the finger bones."""
    eb = s.arm.data.edit_bones
    for nm, h, t, par in s.fbones: e = eb.new(nm); e.head = h; e.tail = t; e.align_roll(Vector((0, 0, 1))); e.parent = eb[par]; e.use_connect = False


def turnf(sg, a): return Matrix.Rotation(rad(sg * a), 3, 'Y')                         # closing: f turns towards the palm side


def turnt(sg, a, splay): return Matrix.Rotation(rad(-sg * splay), 3, 'Z') @ Matrix.Rotation(rad(sg * a), 3, 'Y')


def rots(sg, shape): return [[turnf(sg, a), turnf(sg, c)] for a, c in shape[:4]] + [[turnt(sg, shape[4][0], shape[4][1]), turnf(sg, shape[4][2])]]


def pose(arm, side, shape, k=None, other=None):
    """Lay the fingers; with other and k the two shapes are mixed (k = 0 shape, 1 other)."""
    S = SHAPES[shape] if isinstance(shape, str) else shape; sg = 1 if side == 'l' else -1
    if k: O = SHAPES[other] if isinstance(other, str) else other; S = [tuple(x + (y - x) * k for x, y in zip(a, b)) for a, b in zip(S, O)]
    for N, R in zip(names(side), rots(sg, S)):
        for n, r in zip(N, R): B = arm.data.bones[n].matrix_local.to_3x3(); arm.pose.bones[n].rotation_quaternion = (B.inverted() @ r @ B).to_quaternion()
    arm[f'shape_{side}'] = [x for f in S for x in f]; return S


def unpack(L): L = list(L); return [tuple(L[i * 2:i * 2 + 2]) for i in range(4)] + [tuple(L[8:11])]


# ------------------------------------------------------------------ grips: object axes (x, y = towards the actor, z = up) -> hand
def axes(kind, sg):
    f, t, p = Vector((sg, 0, 0)), Vector((0, -1, 0)), Vector((0, 0, -1)); z, y = {'post': (t, -f), 'plate': (t, p), 'handle': (-f, None), 'tray': (p, None), 'ball': (t, -f), 'pinch': (t, -f), 'under': (t, -f)}[kind]
    if kind == 'handle': x = t; y = z.cross(x)
    elif kind == 'tray': x = t * -sg; y = z.cross(x)
    else: x = y.cross(z)
    return Matrix((x, y, z)).transposed()


def _boxes(H, sg, i, R, base=None):
    """Corner points (hand space, wrist at the origin) of the two phalanges of digit i (4 = thumb) for the joint turns R."""
    if i < 4: k = (.94, 1.05, 1.0, .82)[i]; r = Vector((sg * (PL - .015), LANE[i], PZ - .015)) * H; L = [FL[0] * k * H, FL[1] * k * H]; T = [FT * H, FT * .95 * H]; hz = 1.06
    else: r = Vector((sg * TB[0], TB[1], TB[2])) * H; L = [x * H for x in TL]; T = [TT * H, TT * .94 * H]; hz = 1.0
    out = []; Q = Matrix.Identity(3)
    for j in range(2):
        Q = Q @ R[j]; a = .0 if j else -.02 * H
        out.append([r + Q @ Vector((sg * x, y * T[j] / 2, z * T[j] * hz / 2)) for x in (a, L[j]) for y in (-1, 1) for z in (-1, 1)]); r = r + Q @ Vector((sg * L[j], 0, 0))
    return out


QUADS = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]


def _hit(P, trees):
    t = BVHTree.FromPolygons(P, QUADS); return any(t.overlap(q) for q in trees)


def _close(H, sg, i, trees, start, stop, fix, step=3.0):
    """Turn one joint from start towards stop until the digit touches; fix(angle) -> joint turns, which phalanges to test."""
    s = 1 if stop > start else -1; a = start
    test = lambda q: (lambda R, js: any(_hit(_boxes(H, sg, i, R)[j], trees) for j in js))(*fix(q))
    if test(a): return a, True
    while (stop - a) * s > 0:
        c = a + s * min(step, abs(stop - a))
        if test(c):
            for _ in range(5):
                m = (a + c) / 2
                if test(m): c = m
                else: a = m
            return (a - s * .4 if (a - start) * s > .4 else a), True
        a = c
    return a, False


def _fit(H, sg, i, tree, A, C, turns):
    """Fallback for a digit that starts inside the object (under the arch of a handle): the free pose whose pads are nearest to it."""
    best = (9e9, None); T = [tree]
    for a in A:
        for c in C:
            B = _boxes(H, sg, i, turns(a, c))
            if _hit(B[0], T) or _hit(B[1], T): continue
            d = 0.0
            for P in B: q = (P[0] + P[2] + P[4] + P[6]) / 4; r = tree.find_nearest(q); d += r[3] if r[3] is not None else 9
            if d < best[0]: best = (d, (a, c))
    if best[1] is None: return None
    a, c = best[1]; e, hit = _close(H, sg, i, T, c, c + (8 if i < 4 else -8), lambda q: (turns(a, q), (0, 1)), 2.0); return a, e


def _thumb(H, sg, tree, a, sp, c):
    """How far the pad of the thumb is from the object (tip counts most); far too much if it goes through."""
    B = _boxes(H, sg, 4, [turnt(sg, a, sp), turnf(sg, c)])
    if _hit(B[0], [tree]) or _hit(B[1], [tree]): return 9e9
    d = []
    for P in B:
        g = 9.0
        for q in QUADS:
            for u in (0, .5, 1):
                for w in (0, .5, 1): p = (P[q[0]] * (1 - u) + P[q[1]] * u) * (1 - w) + (P[q[3]] * (1 - u) + P[q[2]] * u) * w; r = tree.find_nearest(p); g = min(g, r[3] if r[3] is not None else 9)
        d.append(g)
    return d[1] + .15 * d[0]


PINCH = (.42, -.43, -.40)                                                       # where thumb and index meet


def solve(H, sg, tree, kind='post', width=1.0):
    """Shape of the hand closed on a BVH given in hand space."""
    T = [tree]; S = []; flat = kind in ('tray', 'under'); both = lambda *R: (R, (0, 1))
    for i in range(4):
        if kind == 'pinch':                                                            # both joints together: the index to the object, the others loosely behind it
            q, _ = _close(H, sg, i, T, 10, 74 if i == 0 else 58 + 9 * i, lambda q: both(turnf(sg, q), turnf(sg, q * .85))); S.append((q, q * .85)); continue
        lim0, lim1 = (90, 104) if not flat else (24, 20)
        a, _ = _close(H, sg, i, T, -8 if flat or kind in ('ball', 'plate') else 0, lim0, lambda q: ([turnf(sg, q), turnf(sg, 0)], (0, 1) if kind in ('plate', 'tray') else (0,)))
        c, hit = _close(H, sg, i, T, -14, lim1, lambda q: ([turnf(sg, a), turnf(sg, q)], (1,)))
        if c == -14 and hit:                                                           # the tip already touches: open the first joint until it can bend
            for a2 in range(int(a), -20, -3):
                c, hit = _close(H, sg, i, T, -8, lim1, lambda q: ([turnf(sg, a2), turnf(sg, q)], (0, 1)))
                if c > 0 or not hit: a = a2; break
        if _hit((B := _boxes(H, sg, i, [turnf(sg, a), turnf(sg, c)]))[0], T) or _hit(B[1], T): a, c = _fit(H, sg, i, tree, range(-10, 101, 5), range(-14, 111, 6), lambda u, v: [turnf(sg, u), turnf(sg, v)]) or (a, c)
        S.append((a, c))
    if flat:
        if any(_hit(B, T) for B in _boxes(H, sg, 4, [turnt(sg, 4, 50), turnf(sg, 4)])):              # what lies on the hand reaches the thumb: lay the thumb beside or under it
            L = []
            for sp in (50, 65, 80, 95, 110): q = _fit(H, sg, 4, tree, range(-10, 71, 8), range(-60, 31, 10), lambda u, w: [turnt(sg, u, sp), turnf(sg, w)]); q and L.append((_thumb(H, sg, tree, q[0], sp, q[1]), (q[0], sp, q[1])))
            if L: S.append(min(L)[1]); return S
        S.append((4, 50, 4)); return S
    if kind == 'pinch': q, _ = _close(H, sg, 4, T, 105, 45, lambda q: both(turnt(sg, q, -14), turnf(sg, -8))); S.append((q, -14, -8)); return S
    best = (9e9, None)                                                              # the thumb: of every splay the closed pose that lies nearest to the object
    for sp in ((0, 16, 32, 48, 64) if kind != 'ball' else (20, 40, 60, 0)):
        for a0, a1 in ((118, 20), (90, 20)):
            a, h0 = _close(H, sg, 4, T, a0, a1, lambda q: ([turnt(sg, q, sp), turnf(sg, 0)], (0,)))
            if a == a0 and h0: continue
            c, h1 = _close(H, sg, 4, T, 45, -112, lambda q: ([turnt(sg, a, sp), turnf(sg, q)], (1,)))
            if c == 45 and h1: continue
            d = _thumb(H, sg, tree, a, sp, c)
            if d < best[0]: best = (d, (a, sp, c))
            break
    if best[0] > .05 * H:                                                            # still in the air: look through all its poses
        for sp in (-14, 0, 14, 28, 42, 56, 70, 85):
            q = _fit(H, sg, 4, tree, range(-10, 141, 9), range(-112, 46, 9), lambda u, v: [turnt(sg, u, sp), turnf(sg, v)]); d = _thumb(H, sg, tree, q[0], sp, q[1]) if q else 9e9
            if d < best[0]: best = (d, (q[0], sp, q[1]))
    if best[1] and best[0] > .008 * H:                                               # last millimetres: walk downhill from the best pose
        d, P = best; st = 8.0
        while st > .8 and d > .006 * H:
            L = [(_thumb(H, sg, tree, *Q), Q) for Q in [tuple(x + (st * k if i == j else 0) for j, x in enumerate(P)) for i in range(3) for k in (-1, 1)] if -20 <= Q[0] <= 135 and -20 <= Q[1] <= 90 and -112 <= Q[2] <= 45]; m = min(L)
            if m[0] < d - 1e-5: d, P = m
            else: st /= 2
        best = (d, P)
    best = best[1]
    S.append(best or (-6, 70, 0)); return S


def grip(arm, side, o, kind='post', out=0.0, drop=0.0, turn=None, edge=None):
    """Lay object o (its own axes, see axes()) in the hand and close the fingers on it. Returns the shape. Works in rest space: any pose."""
    H = arm['ha']; sg = 1 if side == 'l' else -1; G = axes(kind, sg)
    if turn is not None: G = G @ turn
    me = o.data; V = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', V); V = V.reshape(-1, 3) + np.array((0, 0, drop)); P = V @ np.array(G).T; u = UNDER * H; x = sg * P[:, 0]; faces = [tuple(p.vertices) for p in me.polygons]
    if kind == 'plate': dx = (edge if edge is not None else .325) * H - x.min()          # the near edge sits in the fork of the thumb
    elif kind == 'handle': dx = GX * H
    elif kind == 'tray': dx = .60 * H
    elif kind == 'pinch': dx = PINCH[0] * H
    else:
        dx = GX * H
        if kind == 'post' and not out: m = abs(P[:, 1]) < .46 * H; back = float(x[m].min()) if m.any() else 0.0; dx = min(.66 * H, max(dx, .12 * H - back))          # a fat cup sits further out, clear of the sleeve when the wrist bends
    dx += out; near = _slab(P, faces, sg, -dx, H, kind); dz = (u - .0006) - near if kind != 'pinch' else PINCH[2] * H; dy = PINCH[1] * H if kind == 'pinch' else 0.0
    M = Matrix.Translation(Vector((sg * dx, dy, dz))) @ G.to_4x4() @ Matrix.Translation((0, 0, drop)); Q = P + np.array((sg * dx, dy, dz)); tree = BVHTree.FromPolygons([tuple(v) for v in Q], faces); S = solve(H, sg, tree, kind)
    w = arm.data.bones[f'hand_{side}'].head_local; import blocky
    blocky.parent(o, arm, f'hand_{side}', Matrix.Translation(w) @ M); o['held'] = side; o['prop'] = 1; o['grip'] = kind; o['shape'] = [x for f in S for x in f]; o['G'] = [x for r in G for x in r]; arm[f'gx_{side}'] = float(dx if kind != 'plate' else GX * H); arm[f'gz_{side}'] = float(-dz); arm[f'gy_{side}'] = float(dy); return S


def _slab(P, faces, sg, x0, H, kind):
    """Highest point of the object over the palm (hand space z), looking only at what lies between the wrist and the finger roots."""
    lo, hi, w = x0 + .10 * H, x0 + (PL + .02) * H, .45 * H; top = -9.0; x = sg * P[:, 0]
    if kind == 'handle' or kind == 'post': lo, hi = x0 + (GX - .28) * H, x0 + (GX + .28) * H
    for f in faces:                                                                 # clip each face to the window
        Q = [(x[i], P[i, 1], P[i, 2]) for i in f]
        for ax, c, s in ((0, lo, 1), (0, hi, -1), (1, -w, 1), (1, w, -1)):
            R = []
            for a, b in zip(Q, Q[1:] + Q[:1]):
                da, db = (a[ax] - c) * s, (b[ax] - c) * s
                if da >= 0: R.append(a)
                if da * db < 0: k = da / (da - db); R.append(tuple(u + (v - u) * k for u, v in zip(a, b)))
            Q = R
            if len(Q) < 3: break
        if len(Q) >= 3: top = max(top, max(q[2] for q in Q))
    return top if top > -8 else float(P[:, 2].max())


def check(arm, side, o, shape=None):
    """(fingers that cross the object, gap in mm of every digit and the palm) in the pose the actor is in now."""
    dg = bpy.context.evaluated_depsgraph_get(); H = arm['ha']; sg = 1 if side == 'l' else -1; S = shape or unpack(arm[f'shape_{side}']); W = arm.data.bones[f'hand_{side}']; Mh = arm.matrix_world @ arm.pose.bones[f'hand_{side}'].matrix @ W.matrix_local.inverted() @ Matrix.Translation(W.head_local); inv = Mh.inverted() @ o.matrix_world
    V = [inv @ v.co for v in o.data.vertices]; tr = BVHTree.FromPolygons(V, [tuple(p.vertices) for p in o.data.polygons]); bad = []; gap = []
    for i, R in enumerate(rots(sg, S)):
        B = _boxes(H, sg, i, R); bad += [(i, j) for j in range(2) if _hit(B[j], [tr])]; g = 9.0
        for P in B:
            for q in QUADS:
                for a in (0, .25, .5, .75, 1):
                    for c in (0, .5, 1): p = (P[q[0]] * (1 - a) + P[q[1]] * a) * (1 - c) + (P[q[3]] * (1 - a) + P[q[2]] * a) * c; r = tr.find_nearest(p); g = min(g, r[3] if r[3] is not None else 9)
        gap.append(round(g * 1000, 1))
    return bad, gap


# ------------------------------------------------------------------ holding what is fixed to the world: steering wheel, door handle, trolley bar, barbell, box
def _near(o, at, r):
    """World-space triangles of o within r of a point (the evaluated mesh)."""
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = e.to_mesh(); M = o.matrix_world; V = [M @ v.co for v in me.vertices]; F = []
    for p in me.polygons:
        P = [V[i] for i in p.vertices]; lo = [min(q[k] for q in P) for k in range(3)]; hi = [max(q[k] for q in P) for k in range(3)]
        if all(lo[k] - r < at[k] < hi[k] + r for k in range(3)): F.append(tuple(p.vertices))
    e.to_mesh_clear(); used = sorted({i for f in F for i in f}); ix = {v: k for k, v in enumerate(used)}; return [V[i] for i in used], [tuple(ix[i] for i in f) for f in F]


def seize(arm, side, o, at, thumb, palm, kind='post', pole=None, shape=None):
    """Hand of a posed actor on a thing that is fixed in the world. at = world point in the middle of the bar (or of the face for kind 'plate' | 'tray'), thumb = world direction
    of the thumb side (along the bar), palm = world direction out of the palm. shape: a grip solved before (moving things, frame by frame). Returns (shape, miss): miss = metres the hand stays short."""
    import figure_rig as rig
    H = arm['ha']; sg = 1 if side == 'l' else -1; t = Vector(thumb).normalized(); p = Vector(palm); p = (p - t * p.dot(t)).normalized(); f = t.cross(p) * sg; at = Vector(at)
    R = Matrix((f * sg, -t, -p)).transposed(); V, F = _near(o, at, H * 1.5); L = [R.transposed() @ (v - at) for v in V]; P = np.array([(v.x + sg * GX * H, v.y, v.z) for v in L])
    near = _slab(P, F, sg, 0.0, H, 'post' if kind in ('post', 'handle', 'ball') else 'plate'); dz = UNDER * H - .0006 - near; tree = BVHTree.FromPolygons([(q[0], q[1], q[2] + dz) for q in P], F); S = shape or solve(H, sg, tree, kind)
    w = at - R @ Vector((sg * GX * H, 0, dz)); A = arm.matrix_world.inverted(); r = A.to_3x3(); hand = r @ f; T = A @ w + hand * arm['fist']
    rig.ik(arm, side, T, pole or (.7 * sg, .4, -.7), r @ t, hand, 0); pose(arm, side, S); rig.up(); return S, (arm.pose.bones[f'hand_{side}'].matrix.translation - A @ w).length
