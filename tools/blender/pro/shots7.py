"""Stage 6B: hospital, school, office and Grandma's house in use. Same commands as actclip.py: python3 shots7.py gate|strip|render <shot> <place.blend> …   python3 shots7.py jobs"""
import math, random, sys
import bpy, numpy as np
from mathutils import Matrix, Vector
import actclip, acts, effects, figure_rig as rig, objects
from city import inside, kit, rooms
from actclip import shot


def rz_(deg): return Matrix.Rotation(math.radians(deg), 4, 'Z')
def hand_(p, k, t, pole): return dict(p=p, hand=k, thumb=t, pole=pole)


def turning(s, a, key, W):
    """A seated actor rides on something that moves: everything the actor does was solved where W(0) stands."""
    e = bpy.data.objects.new(key, None); s.sc.collection.objects.link(e); e.rotation_mode = 'QUATERNION'; e.matrix_world = W(0); rig.up(); inv = W(0).inverted(); a.parent = e; a.matrix_parent_inverse = inv
    for f in range(s.n + 1): l, q, _ = W(f).decompose(); e.location, e.rotation_quaternion = l, q; e.keyframe_insert('location', frame=f); e.keyframe_insert('rotation_quaternion', frame=f)
    return e


@shot('hospital', 184)
def ride(s):
    """Emergency lane: Brutus pushes, Bix rides with his hands in the air; the brake folds him forward; he points: again."""
    s.fz = s.o.z; Y = -90; yy = 2.74; arr = 106; mark = (8.85, yy); a, bd, M = s.actor('brutus', mark, Y); o = min((q for q in s.static if q.name.startswith('hospital_wheelchair')), key=lambda q: q.matrix_world.translation.x)
    wh = sorted((q for q in s.static if 'wcwheel' in q.name), key=lambda q: (q.matrix_world.translation - o.matrix_world.translation).length)[:2]; D = {q.name: o.matrix_world.inverted() @ q.matrix_world for q in wh}; gap = 1.30; w = .37
    plan = rig.entrance(a, s.clips, 0, s.n, s.at(14.05, yy).xy, s.at(*mark).xy, Y + s.rz, arr, speed=.052); plan['floor'] = s.fz; P = [plan['path'](max(0, f) if f >= 0 else f) for f in [min(s.n, q) for q in range(-10, s.n + 11)]]; g = np.exp(-.5 * (np.arange(-9, 10) / 3.6) ** 2); g /= g.sum(); xs = np.convolve(np.pad([p[0] for p in P], 9, 'edge'), g, 'valid'); X = lambda f: float(xs[min(s.n, max(0, f)) + 10])
    dirv = s.at(-1, 0) - s.at(0, 0); y0 = s.at(0, yy).y; W = lambda f: Matrix.Translation(Vector((X(f), y0, s.fz)) + dirv * gap) @ rz_(Y + s.rz); a.matrix_world = Matrix.Translation((X(0), y0, s.fz)) @ rz_(Y + s.rz); o.matrix_world = W(0); rig.up(); L = {}
    for sd, q in (('l', 1), ('r', -1)): R3 = W(0).to_3x3(); L[sd] = acts.clasp(a, sd, o, W(0) @ Vector((q * w, .375, 1.0)), R3 @ Vector((0, -1, 0)), R3 @ Vector((-q * .75, 0, .66)), 'post', .08)
    on = lambda sd: ('at', W, L[sd][0]); q = -1; brow = hand_(('Head', (-bd.hx * .62, bd.fy - .13, bd.chin + bd.HH * .84)), (.95, -.1, .28), (0, .2, 1), (-1, -.1, -.6)); by = hand_(('spine_02', (-(bd.TW / 2 + .12), bd.f - .34, bd.L + .30)), (.1, -.9, .1), (.2, 0, 1), (-1, .3, -.4)); back = arr + 66
    s.scene.actor(a, plan=plan, left=[(0, on('l'))], fingers_l=[(0, L['l'][1])], right=[(0, on('r')), (arr + 8, on('r'), dict(linear=1, arc=(0, 0, 0))), (arr + 18, by), (arr + 32, brow), (arr + 44, brow), (arr + 56, by), (back, on('r')), (s.n, on('r'))], fingers_r=[(0, L['r'][1]), (arr + 8, L['r'][1]), (arr + 13, 'open'), (arr + 32, 'flat'), (arr + 44, 'flat'), (back - 7, 'open'), (back, L['r'][1])],
        bend=[(0, 15, 0, 0), (arr - 12, 15, 0, 0), (arr + 2, 7, 0, 0), (arr + 20, 3, 0, 0), (arr + 44, 3, 0, 0), (back, 12, 0, 0)], gaze=[(0, lambda f: W(f) @ Vector((0, -4, 1.3))), (arr + 10, lambda f: W(f) @ Vector((0, -.1, 1.25))), (arr + 58, lambda f: W(f) @ Vector((0, -3, 1.3)))], mood=[(0, 'happy'), (arr - 6, 'shocked'), (arr + 24, 'tired'), (arr + 58, 'happy')], touch=[('l', o.name), ('r', o.name)])
    c, bc, Mc = s.actor('bix', (5, 5), Y); bk = W(0) @ Vector((0, .150, 0)); B = acts.seat(c, s.clips, bk.xy, Y + s.rz, seat=s.fz + .478, depth=.42, floor=s.fz + .11, left='lap', right='lap', high=.5, rest=''); sz = c.data.bones['upperarm_l'].head_local.z
    hoot = lambda q: hand_(('spine_02', (q * (bc.TW / 2 + .10), bc.f + .10, sz + .47)), (q * .22, -.12, 1), (-q, 0, .1), (q, .4, 0)); fly = lambda q: hand_(('spine_02', (q * (bc.TW / 2 - .06), bc.f - .34, sz + .02)), (0, -1, .25), (-q, 0, .3), (q, .2, -.6)); lap_ = lambda q: hand_(('spine_02', (q * .27, bc.f - .28, bc.L + .225)), (-q * .2, -1, -.12), (-q, 0, .3), (q, .3, .1)); go = hand_(('spine_02', (-.50, bc.f - .22, sz + .14)), (-.50, -.80, .28), (.8, -.3, .4), (-1, .3, -.4)); wv = lambda q, f0: [(f0 + 13 * i, hand_(('spine_02', (q * (bc.TW / 2 + (.06, .17)[i % 2]), bc.f + (.06, .13)[i % 2], sz + (.48, .44)[i % 2])), (q * (.1, .34)[i % 2], -.12, 1), (-q, 0, .1), (q, .4, 0))) for i in range(7)]
    s.scene.actor(c, base='Idle_Loop', path=lambda f: (*B['mark'], Y + s.rz), sit=(-60, -30, B), left=wv(1, 0) + [(arr - 10, hoot(1)), (arr + 1, fly(1)), (arr + 16, lap_(1)), (s.n, lap_(1))], right=wv(-1, 0) + [(arr - 10, hoot(-1)), (arr + 1, fly(-1)), (arr + 16, lap_(-1)), (arr + 40, lap_(-1)), (arr + 52, go), (s.n, go)], fingers_l=[(0, 'open'), (arr + 8, 'open'), (arr + 16, 'relax')], fingers_r=[(0, 'open'), (arr + 8, 'open'), (arr + 16, 'relax'), (arr + 42, 'relax'), (arr + 50, 'point')],
        bend=[(0, -5, 0, 0), (arr - 14, -7, 0, 0), (arr - 1, 21, 0, 0), (arr + 12, -4, 0, 0), (arr + 22, 0, 0, 0), (arr + 44, 0, 0, 0), (arr + 54, 6, 0, 0)], gaze=[(0, lambda f: W(0) @ Vector((.6, -4, 1.3))), (arr - 2, lambda f: W(0) @ Vector((0, -1.2, .4))), (arr + 16, lambda f: W(0) @ Vector((1.6, -.9, 1.7))), (arr + 44, lambda f: W(0) @ Vector((.2, -4, 1.1)))], mood=[(0, 'happy'), (arr - 9, 'shocked'), (arr + 16, 'happy'), (arr + 40, 'smug'), (arr + 54, 'happy')])
    s.scene.prop(o, (0, W)); roll = lambda f: (X(0) - X(f)) * (1 if dirv.x < 0 else -1) / .30
    for q in wh: s.scene.prop(q, (0, lambda f, q=q: W(f) @ D[q.name] @ Matrix.Rotation(roll(f), 4, 'X'))); q['load'] = 1
    s.scene.bake(); turning(s, c, 'chairride', W); s.moving = [o.name] + [q.name for q in wh]; s.apart = [([o] + wh, [min((q for q in s.static if q.name.startswith('hospital_wet')), key=lambda q: (rooms.local(s.place, q.matrix_world.translation) - Vector((6.4, 3.6, 0))).length)], .10)]; cx = lambda f: rooms.local(s.place, (X(f), y0, s.fz)).x - gap
    s.camera([(0, lambda f: (cx(f) - 2.55, 1.62, 1.30), lambda f: (cx(f) + .62, 2.62, 1.12)), (arr - 20, lambda f: (cx(f) - 2.45, 1.62, 1.26), lambda f: (cx(f) + .60, 2.62, 1.12)), (arr + 40, lambda f: (cx(f) - 2.40, 1.56, 1.30), lambda f: (cx(f) + .62, 2.66, 1.24)), (s.n, lambda f: (cx(f) - 2.26, 1.58, 1.30), lambda f: (cx(f) + .60, 2.66, 1.25))], 21, lambda f: s.at(cx(f) + .1, 2.6, 1.0), 4.0)


@shot('school', 244)
def grade(s):
    """Bix's test is on the board with an F. He sneaks up, turns the F into a B, adds a plus, and is caught."""
    s.fz = s.o.z; PC = (14.24, 9.6425, 1.065); Pw, Ph = .52, .38; PX = lambda u, v, d=0.0: s.at(PC[0] - Pw / 2 + u / 2000, PC[1] - d, PC[2] + Ph / 2 - v / 2000); fm = rooms.frame(s.place)
    PL = inside.Place(s.place, s.o); t0 = PL.pic('sch_test', (0, 0, 0), Pw, Ph); t0.matrix_world = fm @ Matrix.Translation(PC) @ Matrix.Rotation(math.radians(90), 4, 'X'); b = kit.Batch('tape'); [b.box((PC[0] + u * (Pw / 2 - .02), PC[1] - .0008, PC[2] + Ph / 2 - .004), (.07, .0006, .026), kit.plain('i_tape', 0xe9dfae, .4), 0, R=inside.roty(u * .5) if hasattr(inside, 'roty') else None) for u in (-1, 1)]; tp = b.done(coll='fx'); tp.matrix_world = fm
    YA = 180; mark = (14.80, 9.185); a, bd, M = s.actor('bix', mark, YA); arr = 58; plan = rig.entrance(a, s.clips, 0, s.n, s.at(16.75, 7.62).xy, s.at(*mark).xy, YA + s.rz, arr); plan['floor'] = s.fz; p0 = plan['path']
    # one red line: round the upper bowl, round the lower bowl, home along the foot; then the plus
    def bowl(x, y0, y1, r): c = (y0 + y1) / 2; h = (y1 - y0) / 2; return [(x + r * math.cos(q), c + h * math.sin(q)) for q in np.linspace(-math.pi / 2, math.pi / 2, 15)]
    S1 = [(842, 330)] + bowl(836, 330, 500, 62) + [(812, 500)] + bowl(836, 500, 690, 84) + [(760, 690), (664, 690)]; S2 = [(944, 470), (1024, 470)]; S3 = [(984, 430), (984, 510)]; d1, d2, d3, d4, d5, d6 = arr + 22, arr + 64, arr + 70, arr + 75, arr + 80, arr + 85
    ink = kit.plain('i_ink', 0xd4202a, .55); C = []
    def along(Q, k):
        D_ = [0.0]; [D_.append(D_[-1] + math.dist(p, q)) for p, q in zip(Q, Q[1:])]; t = max(0, min(1, k)) * D_[-1]; i = max(0, min(len(Q) - 2, int(np.searchsorted(D_, t) - 1))); w = (t - D_[i]) / max(1e-6, D_[i + 1] - D_[i]); return Q[i][0] + (Q[i + 1][0] - Q[i][0]) * w, Q[i][1] + (Q[i + 1][1] - Q[i][1]) * w
    even = lambda f, f0, f1: (lambda x: x * x * (3 - 2 * x))(max(0.0, min(1.0, (f - f0) / (f1 - f0))))
    for Q, f0, f1 in ((S1, d1, d2), (S2, d3, d4), (S3, d5, d6)):
        cu = bpy.data.curves.new('ink', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = .0110; cu.bevel_resolution = 3; cu.use_fill_caps = True; cu.bevel_factor_mapping_end = 'SPLINE'; n = 60; sp = cu.splines.new('POLY'); sp.points.add(n - 1)
        for i in range(n): u, v = along(Q, i / (n - 1)); sp.points[i].co = (u / 2000 - Pw / 2, Ph / 2 - v / 2000, 0, 1)
        o = bpy.data.objects.new('ink', cu); cu.materials.append(ink); s.sc.collection.objects.link(o); o.matrix_world = fm @ Matrix.Translation((PC[0], PC[1] - .0006, PC[2])) @ Matrix.Rotation(math.radians(90), 4, 'X') @ Matrix.Diagonal((1, 1, .09, 1)); C.append((o, f0, f1)); o['fx'] = 1
        for f in range(f0, f1 + 1): cu.bevel_factor_end = max(.0001, even(f, f0, f1)); cu.keyframe_insert('bevel_factor_end', frame=f)
        for f, h in ((0, True), (f0, False)): o.hide_render = h; o.keyframe_insert('hide_render', frame=f)
    up_ = .032; GAP = .009; T_ = [(d1 - 7, *S1[0], up_), (d1, *S1[0], 0), (d2, None, None, 0), (d2 + 3, 800, 520, up_), (d3, *S2[0], 0), (d4, None, None, 0), (d4 + 3, 1000, 450, up_ * .7), (d5, *S3[0], 0), (d6, None, None, 0), (d6 + 7, 940, 430, up_ * 1.7)]
    def tip(f):
        for Q, f0, f1 in ((S1, d1, d2), (S2, d3, d4), (S3, d5, d6)):
            if f0 <= f <= f1: return PX(*along(Q, even(f, f0, f1)), GAP)
        E = {d2: S1[-1], d4: S2[-1], d6: S3[-1]}; K = [(k, *(E[k] if u is None else (u, v)), h) for k, u, v, h in T_]; f = max(K[0][0], min(K[-1][0], f)); i = min(len(K) - 2, max(j for j in range(len(K)) if K[j][0] <= f)); w = acts.ease((f - K[i][0]) / (K[i + 1][0] - K[i][0])); u, v, h = [K[i][j] + (K[i + 1][j] - K[i][j]) * w for j in (1, 2, 3)]; return PX(u, v, h + GAP)
    a.matrix_world = M; rig.up(); o, L, G = acts.grip(a, 'l', 'marker'); nib = Vector((0, 0, min(v.co.z for v in o.data.vertices))); K0, th = acts._split(a, 'l', L.inverted())[1:]; A3 = M.to_3x3()
    zt = A3 @ Vector((.15, .72, .60)).normalized(); K = A3 @ Vector((-.50, -.60, .55)); K = (K - zt * K.dot(zt)).normalized(); k0 = Vector((K0.x, K0.y, 0)).normalized(); k0 = (K0 - Vector((0, 0, 1)) * K0.z).normalized(); F0 = Matrix((k0, Vector((0, 0, 1)).cross(k0), Vector((0, 0, 1)))).transposed(); F1 = Matrix((K, zt.cross(K), zt)).transposed(); R = F1 @ F0.transposed(); W = lambda f: Matrix.Translation(tip(f) - R @ nib) @ R.to_4x4()
    pen = ('at', W, L, 0, 0, 0, (.9, .3, -.25)); chest = lambda q: hand_(('spine_02', (q * (bd.TW / 2 - .05), bd.f - .145, a.data.bones['upperarm_l'].head_local.z - .20)), (-q * .45, -.75, -.45), (-q * .1, -.45, .9), (q, .3, -.3)); high = hand_(('spine_02', (bd.TW / 2 + .16, bd.f + .00, a.data.bones['upperarm_l'].head_local.z + .20)), (-.2, -.25, 1), (.3, .9, .2), (1, .2, -1)); out = hand_(('spine_02', (bd.TW / 2 + .30, -.02, bd.L + .14)), (.35, -.35, -.8), (.2, -.8, .5), (1, .5, .2)); hide = hand_(('spine_02', (bd.TW / 2 + .07, .16, bd.L + .02)), (-.35, .55, -.75), (.3, -.6, .5), (1, .6, .1)); hush = lambda k: hand_(('spine_02', (-(bd.TW / 2 + .02 + .05 * k), bd.f - .16, a.data.bones['upperarm_l'].head_local.z + .06)), (-.15 - .35 * k, -.35, 1), (.8, 0, .2), (-1, .2, -.6)); tn = d6 + 10
    st = acts.paces(a, lambda u: (*s.at(mark[0] - .02 * u, mark[1] - .34 * u).xy, YA + s.rz + 88 * u), tn, 4, 12, .05, 'l'); print('   turned at', st['end'])
    def path(f): x, y, r = p0(f); q = st['path'](f); m_ = s.at(*mark); return x + q[0] - m_.x, y + q[1] - m_.y, r + q[2] - (YA + s.rz)
    plan['path'] = path; end = st['end']; wave = [(end + 8 + 6 * i, hush(i % 2)) for i in range(5)]
    s.scene.actor(a, plan=plan, feet=st['feet'], left=[(0, chest(1)), (arr - 44, chest(1)), (arr - 30, high), (arr + 6, high), (d1 - 6, pen, dict(arc=(0, 0, 0))), (d6 + 6, pen, dict(linear=1, arc=(0, 0, 0))), (d6 + 14, high), (end - 18, high), (end - 6, out), (end + 7, hide), (s.n, hide)], fingers_l=[(0, G)], right=[(0, chest(-1)), (arr + 4, chest(-1)), (arr + 18, None), (end - 4, None)] + wave, fingers_r=[(0, 'relax'), (end - 4, 'relax'), (end + 4, 'open')],
        crouch=[(0, .03), (arr - 8, .03), (arr + 8, 0)], bend=[(0, 13, 0, 0), (arr - 16, 11, 0, 0), (arr - 2, 2, 0, 0), (d1 - 6, 2, 0, -8), (d2 - 14, 4, 4, -10), (d2, 3, 0, -8), (d6, 2, 0, -8), (tn + 2, 0, 0, 0), (end - 4, 0, 0, 0), (end + 4, -9, 0, 0), (end + 18, -2, 0, 0), (s.n, 0, 0, 0)],
        gaze=[(0, lambda f: s.at(13.0, 5.0, 1.3)), (20, lambda f: s.at(17.5, 5.0, 1.4)), (arr - 14, lambda f: s.at(*PC)), (d1, lambda f: tip(f)), (d6 + 6, lambda f: s.at(PC[0] + .15, PC[1], PC[2] + .05)), (end - 8, lambda f: s.at(12.95, 8.1, 1.25))], mood=[(0, 'suspicious'), (arr - 6, 'sad'), (d1 - 8, 'scheming'), (d6 + 4, 'smug'), (end - 1, 'shocked'), (end + 18, 'happy')])
    s.dbg = (W, nib, L); s.scene.prop(o, (0, a, 'l', L)); s.scene.bake(); s.planes = [(PX(1000, 700), s.at(0, -1) - s.at(0, 0), .004, [o] + [q for q in a.children_recursive if q.type == 'MESH'])]; s.moving = ['pic_sch_test', 'tape', 'ink', 'pic_sch_board']; s.off = {a.name: lambda f: arr + 10 < f < end}
    s.camera([(0, (12.72, 7.70, 1.46), (15.6, 8.45, .92)), (arr - 4, (12.78, 7.95, 1.36), (14.5, 9.3, .96)), (d1, (13.50, 9.06, 1.50), (14.46, 9.62, 1.02)), (d6 + 4, (13.53, 9.08, 1.48), (14.48, 9.62, 1.02)), (end, (12.86, 8.42, 1.26), (14.52, 9.40, .97)), (s.n, (12.90, 8.46, 1.26), (14.52, 9.40, .97))], 23, lambda f: s.at(14.5, 9.2, 1.0), 4.5); s.key((13.0, 7.4, 2.7), (14.4, 9.5, 1.1), 45)


@shot('office', 212)
def copier(s):
    """Brutus shuts the copier with his fist, presses OK, and the machine answers with everything it has; the last page lands on the lens."""
    s.fz = s.o.z; lid = bpy.data.objects['JOINT_office_copier_lid']; m = bpy.data.objects['office_copier']; pic = next(q for q in s.static if 'scr_copier' in q.name); hinge = s.at(6.12, 13.53, 1.048); ya = s.rz; arr, on, off, tap = 54, 74, 80, 102; tn = tap + 12; J = tn + 34
    YC = 178; mark = (6.86, 11.82); a, bd, M = s.actor('brutus', mark, YC); inside.set_joint(bpy.data.objects['JOINT_office_boss'], 0); bpy.data.objects['office_cooler'].location += s.at(2.0, 0) - s.at(0, 0); plan = rig.entrance(a, s.clips, 0, s.n, s.at(6.90, 9.3).xy, s.at(*mark).xy, YC + s.rz, arr); plan['floor'] = s.fz; p0 = plan['path']
    def ang(f):                                                                    # lid: open, shut by the fist, then thrown up by the paper and rattling
        if f <= on: return -28.0
        if f <= off: return -28 * (1 - ((f - on) / (off - on)) ** 2)
        if f < J: return 0.0
        k = acts.ease((f - J) / 5); return -(34 * k + 9 * k * math.sin(f * 1.7) * (1 if f < J + 44 else math.exp(-(f - J - 44) / 6)))
    sh = lambda f: 0.0 if f < tap + 5 else acts.ease((f - tap - 5) / 9) * (1 if f < J + 44 else math.exp(-(f - J - 44) / 7)); jit = lambda f: Matrix.Translation(((.007 * math.sin(f * 2.1)) * sh(f), (.004 * math.sin(f * 1.3 + 1)) * sh(f), .008 * sh(f) * abs(math.sin(f * 1.9)))); Wl = lambda f: jit(f) @ Matrix.Translation(hinge) @ rz_(ya) @ Matrix.Rotation(math.radians(ang(f)), 4, 'X'); lid.matrix_world = Wl(on); a.matrix_world = M; rig.up()
    top = Vector((-.26, -.50, .07)); n_ = Wl(on).to_3x3() @ Vector((0, 0, 1)); v3 = lambda *q: s.at(*q) - s.at(0, 0); L = acts.knuckles(a, 'l', lid, Wl(on) @ top, -n_ * 1.5 + v3(.10, .55, 0), v3(.8, .1, 0))
    sc_ = pic.matrix_world @ Vector((-.055, -.028, 0)); nrm = (pic.matrix_world.to_3x3() @ Vector((0, 0, 1))).normalized(); P = acts.poke(a, 'l', m, m.matrix_world.inverted() @ (sc_ + nrm * .004), m.matrix_world.to_3x3().inverted() @ -nrm, (0, 0, -1)); M0 = m.matrix_world.copy(); up_ = lambda b_: ('at', lambda f: jit(f) @ M0, P, b_, 0, 0, (.7, .3, .9))
    sz = a.data.bones['upperarm_l'].head_local.z; ready = lambda q: hand_(('spine_02', (q * (bd.TW / 2 - .10), bd.f - .42, sz - .16)), (-q * .1, -1, .15), (0, 0, 1), (q, .4, -.3)); high = lambda q: hand_(('spine_02', (q * (bd.TW / 2 - .02), bd.f - .30, sz + .05)), (-q * .1, -.8, .5), (0, .3, 1), (q, .3, .1)); cock = hand_(('spine_02', (bd.TW / 2 - .16, bd.f - .42, sz + .12)), (-.1, -.9, -.1), (-.6, 0, .8), (.4, .8, -.2)); fear = lambda q: hand_(('spine_02', (q * (bd.TW / 2 + .02), bd.f - .36, sz + .10)), (q * .15, -.45, 1), (-q, 0, .1), (q, .25, -.5)); joy = lambda q: hand_(('spine_02', (q * (bd.TW / 2 + .26), bd.f - .30, sz + .52)), (q * .2, -.3, 1), (-q, 0, .1), (q, .3, -.2))
    st = acts.paces(a, lambda u: (*s.at(mark[0] + .20 * u, mark[1] - .70 * u).xy, YC + s.rz - 58 * u), tn, 4, 12, .06, 'l'); end = st['end']; print('   back at', end)
    def path(f): x, y, r = p0(f); q = st['path'](f); m_ = s.at(*mark); return x + q[0] - m_.x, y + q[1] - m_.y, r + q[2] - (YC + s.rz)
    plan['path'] = path
    s.scene.actor(a, plan=plan, feet=st['feet'], left=[(arr - 2, None), (on - 7, cock), (on - 3, ('at', Wl, L, 0, 0, .13, (.5, .5, .8))), (on, ('at', Wl, L, 0, 0, 0, (.5, .5, .8)), dict(arc=(0, 0, 0))), (off + 3, ('at', Wl, L, 0, 0, 0, (.5, .5, .8)), dict(linear=1, arc=(0, 0, 0))), (off + 8, ('at', Wl, L, 0, 0, .18, (.8, .3, .5)), dict(arc=(0, 0, 0))), (tap - 5, up_(.35), dict(arc=(0, -.05, .06))), (tap, up_(0), dict(arc=(0, 0, 0))), (tap + 2, up_(.07), dict(arc=(0, 0, 0))), (tap + 5, up_(.05), dict(arc=(0, 0, 0))), (tap + 9, ('at', lambda f: jit(f) @ M0, P, .16, 0, .14, (.7, .3, .9))), (tap + 20, ready(1)), (tap + 34, None), (J - 1, None), (J + 7, fear(1)), (J + 22, fear(1)), (J + 36, joy(1)), (s.n, joy(1))], right=[(J - 1, None), (J + 7, fear(-1)), (J + 22, fear(-1)), (J + 36, joy(-1)), (s.n, joy(-1))],
        fingers_l=[(arr - 2, 'relax'), (on - 7, 'fist'), (off + 5, 'fist'), (tap - 9, 'point'), (tap + 8, 'point'), (tap + 20, 'relax'), (J, 'relax'), (J + 7, 'open')], fingers_r=[(J, 'relax'), (J + 7, 'open')], bend=[(arr - 4, 0, 0, 0), (on - 7, -2, 0, 10), (on, 9, 0, -12), (off + 2, 11, 0, -14), (off + 12, 4, 0, -6), (tap - 2, 11, 0, -10), (tap + 6, 7, 0, -6), (tn + 8, 2, 0, 0), (J - 4, 6, 0, 0), (J + 5, -9, 0, 0), (J + 22, -6, 0, 0), (J + 36, -3, 0, 0)],
        gaze=[(0, lambda f: s.at(6.1, 13.1, 1.2)), (26, lambda f: s.at(9.0, 13.2, 1.9)), (on - 14, lambda f: s.at(6.1, 13.1, 1.2)), (off + 6, lambda f: Vector(sc_)), (tap + 9, lambda f: s.at(9.0, 13.2, 1.9)), (J - 1, lambda f: s.at(6.2, 12.9, 2.1)), (J + 30, lambda f: s.at(8.4, 12.4, 2.1))], mood=[(0, 'neutral'), (24, 'suspicious'), (on - 14, 'angry'), (off + 2, 'smug'), (J + 1, 'shocked'), (J + 30, 'happy')], touch=[('l', lid.name), ('l', m.name)])
    s.scene.prop(lid, (0, Wl))
    for q in [m, pic] + [c for c in s.static if 'text' in c.name.lower() and (c.matrix_world.translation - s.at(6.1, 12.8, .84)).length < .25]: W0 = q.matrix_world.copy(); s.scene.prop(q, (0, lambda f, W0=W0: jit(f) @ W0)); q['load'] = 1; s.moving = getattr(s, 'moving', []) + [q.name]
    lid['load'] = 1; s.moving += [lid.name]; cam = [(0, (9.10, 13.24, 1.72), (6.78, 11.05, 1.30)), (arr, (8.98, 13.28, 1.78), (6.62, 12.2, 1.24)), (tn, (8.98, 13.28, 1.76), (6.62, 12.2, 1.24)), (J, (9.02, 13.26, 1.80), (6.72, 12.0, 1.34)), (s.n, (9.06, 13.26, 1.76), (6.72, 12.0, 1.40))]
    pages(s, a, path, J, cam); s.scene.bake(); s.off = {a.name: lambda f: f > s.n - 24}; s.camera(cam, 20, lambda f: s.at(6.4, 12.4, 1.4) if f < s.n - 20 else s.at(6.4, 12.4, 1.4).lerp(s.page(f), acts.ease((f - s.n + 20) / 9)), 4.0); s.key((8.4, 11.2, 2.9), (6.4, 12.5, 1.3), 110)


def pages(s, a, path, J, cam, n=26):
    """Paper blown out from under a lid: a burst that air stops within a metre, then each sheet sways down and lies still. Sheets that would meet Brutus are thrown another way. The last one sails to the lens."""
    PL = inside.Place(s.place, s.o); w, h = .21, .28; proto = PL.pic('off_flyer', (0, 0, 0), w, h, rx=0); me = proto.data; back = bpy.data.meshes.new('flyer'); q = [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]; back.from_pydata([(x, y, 0) for x, y in q] + [(x, y, -.0004) for x, y in q], [], [(0, 1, 2, 3), (7, 6, 5, 4)]); uv = back.uv_layers.new(); [setattr(uv.data[i], 'uv', me.uv_layers[0].data[i].uv) for i in range(4)]; back.materials.append(me.materials[0]); back.materials.append(kit.plain('i_copyback', 0xf4f3ee, .85)); back.polygons[1].material_index = 1; bpy.data.objects.remove(proto); rnd = random.Random(19); far = Matrix.Translation(s.at(6.2, 13.2, .7)); down = 0
    def fall(p, v, sp, f0):
        P, E, z0 = [], [], s.fz + .004 + .0016 * down; e = Vector((rnd.uniform(-.5, .3), rnd.uniform(-.5, .5), rnd.uniform(0, 6.28))); w_ = Vector((rnd.uniform(-.25, .25), rnd.uniform(-.25, .25), rnd.uniform(-.10, .10))); ph = rnd.uniform(0, 6.28); lie = None
        for f in range(f0, s.n + 1):
            P.append(p.copy()); E.append(e.copy())
            if p.z <= z0 + 1e-4 and v.z <= 0: e = Vector((e.x * .45, e.y * .45, e.z)); continue
            v = v * .885 + Vector((0, 0, -.0042)); k = f - f0; sw = Vector((math.sin(k * .23 + ph), math.cos(k * .19 + ph), 0)) * .011 * min(1, k / 12); p = p + v + sw; e = e + w_ * max(.16, .9 ** k); near = max(0.0, min(1.0, (p.z - z0) / .30)); e = Vector((e.x * (.80 + .20 * near), e.y * (.80 + .20 * near), e.z))
            if p.z < z0: p.z = z0
        return P, E
    def clear_(P, f0):
        for i, p in enumerate(P):
            x, y, r = path(f0 + i); d = rz_(-r) @ (p - Vector((x, y, s.fz)))
            if abs(d.x) < .95 and -.62 < d.y < .50 and d.z < 2.50 or i > 5 and abs(d.x) < 1.66 and -1.12 < d.y < .60 and .80 < d.z < 2.50: return False
            l = rooms.local(s.place, p)
            if abs(l.x - 6.92) < .24 and l.y > 12.70 and l.z > 1.66 or 6.8 < l.x < 7.35 and l.y > 13.15 or l.y > 12.72 and l.z < 1.25 and i > 5 or l.y > 13.35 or l.x < 5.35 or l.z > 3.55: return False
            for g in ((7.55, 13.4, 1.6), (5.8, 10.5, 2.7)):
                if math.hypot(l.x - g[0], l.y - g[1]) < .42 and l.z < g[2]: return False
        return True
    s.floaters = []
    for i in range(n):
        f0 = J + 1 + int(i * 1.75); o = bpy.data.objects.new(f'flyer_{i}', back); s.sc.collection.objects.link(o)
        for t in range(400):
            x = rnd.uniform(5.75, 6.5); p = s.at(x, 12.98, 1.16); q = rnd.uniform(-1.9, .2) if t < 200 else rnd.uniform(-3.1, .4); up = rnd.uniform(.10, .30); v = (s.at(math.cos(q) * rnd.uniform(.03, .16), math.sin(q) * rnd.uniform(.03, .16), up) - s.at(0, 0, 0)); P, E = fall(p, v, 0, f0)
            if clear_(P, f0): break
        else: print('   no way for sheet', i); bpy.data.objects.remove(o); continue
        down += 1; s.scene.prop(o, (0, far), (f0, lambda f, P=P, E=E, f0=f0: Matrix.Translation(P[f - f0]) @ rz_(math.degrees(E[f - f0].z)) @ Matrix.Rotation(E[f - f0].x, 4, 'X') @ Matrix.Rotation(E[f - f0].y, 4, 'Y'))); o['load'] = 1; s.floaters.append(o)
    o = bpy.data.objects.new('flyer_last', back); s.sc.collection.objects.link(o); o['load'] = 1; o['fx'] = 1; f0, f1 = s.n - 34, s.n - 8; c, t = s.at(*cam[-1][1]), s.at(*cam[-1][2]); fw = (t - c).normalized(); Rc = fw.to_track_quat('-Z', 'Y').to_matrix().to_4x4(); goal = c + fw * .262; p0 = s.at(6.0, 12.75, 2.75); mid = s.at(7.7, 12.6, 2.45)
    def last(f):
        k = max(0.0, min(1.0, (f - f0) / (f1 - f0))); e = k * k * (3 - 2 * k); p = p0 * (1 - e) ** 2 + mid * 2 * e * (1 - e) + goal * e * e; j = max(0, f - f1); return Matrix.Translation(p) @ Rc @ Matrix.Rotation(3.6 * (1 - e) + .05 * math.exp(-j / 4) * math.sin(j * 1.4) + .05, 4, 'Z') @ Matrix.Rotation(-1.5 * (1 - e) - .10 * math.exp(-j / 3) * math.sin(j * 1.8), 4, 'X') @ Matrix.Rotation(2.2 * (1 - e) ** 1.5, 4, 'Y')
    s.scene.prop(o, (0, far), (f0, last)); s.page = lambda f: last(max(f, f0)).translation; s.insert.append((f0, s.n + 1, {'flyer_last'}, a))


@shot('granny', 196)
def treat(s):
    """Grandma walks in with a mountain of cookies; Bix takes one, bites, melts; the plate comes closer: one is not enough."""
    s.fz = s.o.z; ro = next(q for q in s.static if 'rocker' in q.name); ro.location += s.at(-.35, -.10) - s.at(0, 0); kn = next(q for q in s.static if 'knit' in q.name); kn.location += s.at(-.35, -.72) - s.at(0, 0); c, bc, Mc = s.actor('bix', (3.2, 4.0), -90); B = acts.seat(c, s.clips, s.at(4.06, 4.00).xy, -90 + s.rz, seat=s.fz + .45, depth=.62, floor=s.fz + .013, left='lap', right='lap')
    arr = 60; YV = 212; mark = (3.80, 2.60); a, bd, M = s.actor('vo', mark, YV); plan = rig.entrance(a, s.clips, 0, s.n, s.at(6.45, 3.6).xy, s.at(*mark).xy, YV + s.rz, arr); plan['floor'] = s.fz; m = inside.mats()
    b = kit.Batch('treatplate'); china, blue = kit.plain('i_china', 0xf4f6f8, .2, coat=.5), kit.plain('i_chinab', 0x4a78b5, .3, coat=.4); b.smooth_lathe((0, 0, 0), [(0, 0), (.105, 0), (.165, .022), (.172, .026), (.165, .029), (.105, .008), (0, .007)], china, 44); b.torus((0, 0, .0268), .166, .0028, blue, 44, 6); pl = b.done(coll='fx'); hw, dy = .165, .165; sz = a.data.bones['upperarm_l'].head_local.z; zb = sz - bd.AL * .06
    yc, wx, wy, ph, el = acts.carry(a, bd, hw, dy, zb); yc -= .04; wy -= .04; still = Matrix.Translation((0, yc, zb)); a.matrix_world = M; W0 = M @ still; pl.matrix_world = W0; rig.up(); L, pole = {}, {}
    for sd, q in (('l', 1), ('r', -1)): R3 = M.to_3x3(); k = Vector((-math.sin(math.radians(ph)) * q, -math.cos(math.radians(ph)), 0)); p = Vector((q * wx, wy, zb)) + k * acts.hands.GX * a['ha']; L[sd] = acts.clasp(a, sd, pl, M @ p, R3 @ (Vector((0, 0, 1)).cross(k) * q), (0, 0, 1), 'plate'); pole[sd] = (el[0] * q, el[1], el[2])
    g = arr + 26; offer = lambda f: acts.ease((f - arr - 2) / 14) * .4 - acts.ease((f - g - 12) / 18) * .4 + acts.ease((f - g - 62) / 16) * .3
    def W(f): F = rig.frame(a, 'spine_02') @ still; A = a.matrix_world @ (Matrix.Translation(F.translation + Vector((0, -.07 * offer(f), .02 * offer(f)))) @ Matrix.Rotation(F.to_euler().z * .5, 4, 'Z')); return A
    # the pile rides on the plate; one cookie hangs over the rim for him
    rnd = random.Random(4); pile = []
    for lay_, (r, k, z) in enumerate(((.088, 7, .009), (.082, 6, .030), (.050, 4, .051), (.0, 1, .072))):
        for i in range(k):
            t = 2 * math.pi * i / k + lay_ * .5
            if lay_ == 1 and abs((t + 1.35 + math.pi) % (2 * math.pi) - math.pi) < .55: continue          # the side he takes from
            q = objects.make('cookie', f'ck{lay_}{i}', 1.0); pile.append((q, Matrix.Translation((r * math.cos(t), r * math.sin(t), z + .009)) @ Matrix.Rotation(rnd.uniform(0, 6), 4, 'Z') @ Matrix.Rotation(math.radians(90 + rnd.uniform(-5, 5)), 4, 'X')))
    a.matrix_world = M; c.matrix_world = Matrix.Translation((*B['mark'], s.fz)) @ rz_(-90 + s.rz); rig.up(); o, L1, G1 = acts.grip(c, 'l', 'cookie'); K0, t0 = acts._split(c, 'l', L1.inverted())[1:]; V = [v.co for v in o.data.vertices]; tipv = max(V, key=lambda v: v.dot(K0)).copy(); N = acts.face_up(c, 'l', L1); ln = max(abs((v - tipv).dot(K0)) for v in V); o2 = actclip.bitten(o, tipv, K0, Vector(N), ln * 1.3, kit.plain('i_cookiein', 0xf3cf86, .9))
    s.takeat = None; hs = c.data.bones['upperarm_l'].head_local.z; mouth = ('Head', (0, bc.fy - .010, bc.chin + bc.HH * .20)); flat = lambda at, k, u=(0, -.30, 1): ('ob', L1, tuple(tipv), at, u, k, (.7, -.25, -.8), N)
    # where the cookie waits: on the rim nearest to him, flat, its free edge towards his hand
    s.scene.actor(a, plan=plan, left=[(0, ('at', W, L['l'][0], 0, 0, 0, pole['l']))], right=[(0, ('at', W, L['r'][0], 0, 0, 0, pole['r']))], fingers_l=[(0, L['l'][1])], fingers_r=[(0, L['r'][1])], bend=[(0, 0, 0, 0), (arr - 2, 0, 0, 0), (arr + 14, 2, 0, 0), (g + 10, 2, 0, 0), (g + 26, 1, 0, 0), (g + 58, 1, 0, 0), (g + 76, 9, 0, 0)],
        gaze=[(0, lambda f: s.at(3.6, 4.0, 1.0)), (g + 6, lambda f: s.at(3.62, 4.0, 1.12)), (g + 64, lambda f: s.at(1.95, 2.75, 1.22)), (g + 92, lambda f: s.at(3.62, 4.0, 1.12))], mood=[(0, 'happy'), (g + 14, 'suspicious'), (g + 44, 'happy')], touch=[('l', pl.name), ('r', pl.name)])
    s.scene.prop(pl, (0, W)); [(s.scene.prop(q, (0, lambda f, D=D: W(f) @ D)), q.__setitem__('load', 1)) for q, D in pile]
    # solve Grandma first: Bix reaches for a plate that is already there
    s.scene.bake(); H = {f: s.scene.hold[pl.name][f] for f in range(s.n + 1)}; vo_, s.scene.A, P_, s.scene.P = s.scene.A, [], s.scene.P, []
    rim = lambda f: H[max(0, min(s.n, f))]; to = (s.at(3.70, 3.62, .9) - rim(g).translation); to.z = 0; to.normalize(); kd = -to; shw = c.matrix_world @ c.pose.bones['upperarm_l'].matrix.translation; kd = rim(g).translation + to * .2 - shw; kd.z = 0; kd.normalize(); k0 = Vector(K0); nn = Vector(N).normalized(); k0 = (k0 - nn * k0.dot(nn)).normalized(); F0 = Matrix((k0, nn.cross(k0), nn)).transposed(); zz = Vector((0, 0, -1)); F1 = Matrix((kd, zz.cross(kd), zz)).transposed(); Rg = F1 @ F0.transposed(); rr = max(v.dot(nn) for v in V); lowz = max(v.dot(nn) for v in V)
    Dl = rim(g).inverted() @ Matrix.Translation(rim(g).translation + to * .158 + Vector((0, 0, .0665 + lowz))) @ Rg.to_4x4(); Dg = lambda f: rim(f) @ Dl; c.matrix_world = Matrix.Translation((*B['mark'], s.fz)) @ rz_(-90 + s.rz)
    ready = hand_(('spine_02', (bc.TW / 2 + .02, bc.f - .16, hs - .06)), (.45, -.8, .1), (-.2, .1, 1), (1, .2, -.6)); held = flat(('spine_02', (.10, bc.f - .22, hs - .03)), (-.75, -.45, .25)); bite = lambda d: flat(('Head', (.02 + d * .8, bc.fy - .035 - d, bc.chin + bc.HH * .20 - d * .4)), (-.90, .30, 0), (0, -.55, 1)); chew = flat(('Head', (.07, bc.fy - .17, bc.chin - .05)), (-.9, -.1, .2)); show = flat(('spine_02', (bc.TW / 2 - .02, bc.f - .30, hs + .10)), (-.10, -.34, 1), (.42, -1, .12)); nip = g + 50; mid = flat(('spine_02', (.56, bc.f - .42, hs - .02)), (.45, -.90, .0), (-.15, 0, -1)); turn = flat(('spine_02', (.34, bc.f - .46, hs + .02)), (-.15, -.95, .15), (-1, 0, -.1)); joy = hand_(('spine_02', (-(bc.TW / 2 - .06), bc.f - .21, bc.L + .33)), (.5, -.6, .5), (0, .2, 1), (-1, .2, -.1)); far = Matrix.Translation(s.at(4, 4, -4))
    s.scene.actor(c, base='Idle_Loop', path=lambda f: (*B['mark'], -90 + s.rz), sit=(-60, -30, B), left=[(arr - 8, None), (arr + 10, ready), (g - 6, ('at', Dg, L1, .8, 0, .05)), (g, ('at', Dg, L1), dict(arc=(0, 0, 0))), (g + 6, ('at', Dg, L1), dict(linear=1, arc=(0, 0, 0))), (g + 11, ('at', Dg, L1, 0, 0, .09), dict(arc=(0, 0, 0))), (g + 20, mid, dict(arc=(0, 0, 0))), (g + 29, turn, dict(arc=(0, 0, 0))), (g + 39, held), (nip - 8, bite(.08)), (nip, bite(.0)), (nip + 3, bite(.0)), (nip + 13, show), (s.n, show)], fingers_l=[(arr - 8, 'relax'), (arr + 10, 'open'), (g, 'open'), (g + 5, G1)], right=[(arr - 8, None), (arr + 4, joy), (g - 4, joy), (g + 14, None, dict(arc=(0, -.05, .07)))], fingers_r=[(arr - 8, 'relax'), (arr + 2, 'open'), (g + 10, 'relax')],
        bend=[(arr - 6, 0, 0, 0), (arr + 6, 4, 0, 0), (g - 2, 9, 0, -16), (g + 6, 9, 0, -16), (g + 22, 0, 0, 0), (nip, 1, 0, 0), (nip + 14, -4, 0, 0), (nip + 30, -5, 0, 0)], gaze=[(0, lambda f: s.at(.8, 3.2, .9)), (arr - 26, lambda f: vo_[0].arm.matrix_world.translation + Vector((0, 0, 1.1))), (arr + 6, lambda f: rim(f).translation), (nip + 16, lambda f: s.at(1.9, 3.2, 1.2)), (nip + 40, lambda f: rim(f).translation)],
        mood=[(0, 'tired'), (arr - 22, 'happy'), (g + 22, 'smug'), (nip - 6, 'happy'), (nip + 16, 'smug'), (nip + 36, 'shocked'), (nip + 52, 'happy')], extra=lambda f, b_: dict(vis='A' if f < nip else ('M', 'E')[(f // 4) % 2]) if nip - 10 <= f < nip + 34 else {})
    s.scene.prop(o, (0, Dg), (g + 5, c, 'l', L1), (nip, far)); s.scene.prop(o2, (0, far @ Matrix.Translation((0, 0, -2))), (nip, c, 'l', L1)); s.scene.bake(); s.scene.A = vo_ + s.scene.A; s.scene.P = P_ + s.scene.P; [q.__setitem__('load', 1) for q in (o, o2)]; h1 = s.scene.track(o, tipv); effects.crumbs(h1(nip - 1), nip, s.n, n=10, size=.009, floor=s.fz + .47)
    s.moving = ['granny_gsofa']; s.camera([(0, (1.72, 2.62, 1.34), (4.6, 3.25, .92)), (arr, (1.78, 2.86, 1.26), (3.75, 3.34, .88)), (nip + 6, (1.98, 3.02, 1.20), (3.70, 3.50, .92)), (s.n, (2.02, 3.04, 1.20), (3.68, 3.42, .92))], 22, lambda f: s.at(3.65, 3.4, 1.0), 4.0); s.off = {a.name: lambda f: f < 16}; s.key((1.6, 2.4, 2.5), (3.7, 3.5, .9), 40)


if __name__ == '__main__':
    KEEP = ('ride', 'grade', 'copier', 'treat'); [actclip.X.pop(k) for k in list(actclip.X) if k not in KEEP]; actclip.main() if sys.argv[1:2] != ['jobs'] else [print(l) for l in jobs()]
