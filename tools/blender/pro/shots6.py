"""Stage 6A: the four new places in use. Same commands as actclip.py: python3 shots6.py gate|strip|render <shot> <place.blend> …   python3 shots6.py jobs"""
import math, sys
import bpy
from mathutils import Matrix, Vector
import actclip, acts, figure_rig as rig
from city import inside
from actclip import shot


def swing(on, off, push, top, drag=.95, back=.10):
    """Angle of a leaf that is pushed from on to off by `push` and then runs on until its stop."""
    v = 2 * push / (off - on)
    def ang(f):
        u = f - on
        if u <= 0: return 0.0
        if f <= off: return push * (u / (off - on)) ** 2
        t, w = push, v
        for _ in range(int(f - off)):
            t += w; w = w * drag
            if t > top: t, w = 2 * top - t, -w * back
        return t
    return ang


@shot('police', 178)
def cell(s):
    """Brutus sits in for a crime he did not commit; Bix walks in, takes the gate by its post and slides it open: it was never locked."""
    s.fz = s.o.z; bpy.data.objects['police_ochair.001'].location = s.at(6.9, 9.25); [inside.set_joint(q, 0) for q in bpy.data.objects if 'ddrawer' in q.name]; o = bpy.data.objects['JOINT_police_cell']; arr, on = 50, 72; gx, gy = 3.72, 8.32; W0 = o.matrix_world.copy(); W0.translation = s.at(gx, gy); way = 1.28; BX, BY = 3.32, 9.40; m0 = (4.97, 7.81)
    b, bb, Mb = s.actor('brutus', (BX, BY), 0); a, bd, M = s.actor('bix', m0, -90); d = s.at(1, 0) - s.at(0, 0); A = s.at(*m0); st = acts.paces(a, lambda u: (A.x - d.x * way * u, A.y - d.y * way * u, 0), on, 5, 10, .05); off = st['end']; W = lambda f: Matrix.Translation(-d * way * st['u'](f)) @ W0; o.matrix_world = W0; rig.up(); print('   gate open at', off)
    plan = rig.entrance(a, s.clips, 0, s.n, s.at(7.0, 5.3).xy, A.xy, -90 + s.rz, arr); plan['floor'] = s.fz; p0 = plan['path']; ft = acts.paces(a, lambda u: (A.x - d.x * way * u, A.y - d.y * way * u, -90 + s.rz), on, 5, 10, .05)['feet']
    def path(f): x, y, r = p0(f); q = st['path'](f); return x + q[0] - A.x, y + q[1] - A.y, r
    plan['path'] = path; a.matrix_world = M; rig.up(); z = .86; L, G = acts.clasp(a, 'r', o, s.at(gx + .74, gy, z), (0, 0, 1), -d, 'post', .06)
    ready = dict(p=('spine_02', (-(bd.TW / 2 - .02), bd.f - .20, a.data.bones['upperarm_l'].head_local.z - .10)), hand=(-.1, -1, .1), thumb=(0, 0, 1), pole=(-1, .3, -.5))
    s.scene.actor(a, plan=plan, feet=ft, right=[(arr + 2, None), (arr + 12, ready), (on - 4, ('at', W, L)), (off + 2, ('at', W, L), dict(linear=1, arc=(0, 0, 0))), (off + 14, ready), (off + 24, None)], fingers_r=[(arr + 2, 'relax'), (arr + 12, 'open'), (on - 9, 'open'), (on - 4, G), (off + 1, G), (off + 6, 'open'), (off + 20, 'relax')],
        bend=[(arr + 2, 0, 0, 0), (on - 3, 16, 0, 16), (off + 3, 16, 0, 16), (off + 16, 0, 0, 0)], gaze=[(0, lambda f: s.at(BX, BY, 1.9)), (arr + 4, lambda f: s.at(gx + .74, gy, z)), (on + 14, lambda f: s.at(BX, BY, 1.9)), (off + 12, lambda f: s.at(2.7, 5.9, 1.4))], mood=[(0, 'suspicious'), (on, 'tired'), (off + 4, 'smug')], touch=[('r', o.name)])
    b.matrix_world = Mb; rig.up(); sz = b.data.bones['upperarm_l'].head_local.z
    joy = lambda q: dict(p=('spine_02', (q * (bb.TW / 2 + .02), bb.f - .40, sz + .02)), hand=(q * .25, -.55, .8), thumb=(-q, .2, .2), pole=(q * .08, .2, -1)); near = lambda q: dict(p=('spine_02', (q * bb.TW * .30, bb.f - .24, sz - .22)), hand=(0, -.7, .7), thumb=(-q, 0, .2), pole=(q * .02, .1, -1))
    fold = lambda q: dict(p=('spine_02', (q * .13, bb.f - .30, bb.L + bb.TH * .30)), hand=(-q * .75, -.5, -.2), thumb=(0, -.3, 1), pole=(q * .25, .2, -1))          # fingers together in front of the belly, like a boy at the headmaster's
    T = lambda q: [(0, fold(q)), (on - 2, fold(q)), (on + 12, near(q)), (off - 6, near(q)), (off + 12, joy(q)), (s.n, joy(q))]
    s.scene.actor(b, base='Idle_Loop', path=lambda f: (*s.at(BX, BY).xy, s.rz), left=T(1), right=T(-1), fingers_l=[(0, 'relax'), (on, 'relax'), (on + 10, 'open')], fingers_r=[(0, 'relax'), (on, 'relax'), (on + 10, 'open')], bend=[(0, 9, 0, 0), (28, 9, 0, 0), (40, 4, 0, 0), (on, 4, 0, 0), (on + 12, -5, 0, 0), (off + 2, -2, 0, 0), (off + 14, -5, 0, 0)],
        gaze=[(0, lambda f: s.at(2.9, 5.4, 1.2)), (34, lambda f: s.at(5.3, 7.9, 1.0)), (off + 14, lambda f: s.at(2.8, 5.4, 1.6))], mood=[(0, 'sad'), (on + 4, 'shocked'), (off + 2, 'happy')])
    s.scene.prop(o, (0, W)); s.scene.bake(); s.moving = [o.name]; s.camera([(0, (2.85, 5.75, 1.72), (3.95, 8.6, 1.36)), (arr, (3.05, 5.95, 1.66), (3.90, 8.6, 1.36)), (s.n, (3.12, 5.95, 1.62), (3.62, 8.6, 1.36))], 20, lambda f: s.at(3.6, 8.8, 1.3), 5.0); s.key((2.4, 6.3, 2.9), (3.8, 8.8, 1.3), 150)


@shot('bank', 190)
def vault(s):
    """The open vault door starts to move by itself: behind it comes Brutus, both hands on the wheel, whole body into it. Bix is still inside."""
    s.fz = s.o.z; o = bpy.data.objects['JOINT_bank_vault']; from city.bank import VR, VX, VY, VZ
    hx = VR + .24; hinge = Vector((VX + hx, VY - .06)); top = math.radians(22); D = 1.40; mark = (VX - .04, hinge.y - .36 - D + .28); a, bd, M = s.actor('brutus', mark, 180); loc_ = Vector(mark) - hinge; turn_ = lambda v, t: Vector((v.x * math.cos(t) - v.y * math.sin(t), v.x * math.sin(t) + v.y * math.cos(t))); O = s.at(*hinge); go = 24
    st = acts.paces(a, lambda u: (*(O.xy + turn_(loc_, top * (1 - u))), 180 + math.degrees(top) * (1 - u)), go, 3, 22, .05, 'l'); arr = st['end']; W = lambda f: Matrix.Translation(O) @ Matrix.Rotation(top * (1 - st['u'](f)), 4, 'Z'); o.matrix_world = Matrix.Translation(O); a.matrix_world = M; rig.up(); L = {}; print('   shut at', arr); on2 = arr + 14; q0 = st['path'](arr + 4)
    sw = acts.paces(a, lambda u: (q0[0] + .34 * u, q0[1] - .34 * u, 180 + 70 * u), on2, 3, 13, .06, 'r'); end = sw['end']; walk = lambda f: (st if f < on2 - 3 else sw)['path'](f); feet = lambda f: (st if f < on2 - 3 else sw)['feet'](f)          # job done: he steps back and turns round to us
    for sd, q in (('l', -1), ('r', 1)): L[sd] = acts.clasp(a, sd, o, s.at(VX + q * .40, hinge.y - .36, VZ), (0, 0, 1), (-q * .75, .66, 0), 'post', .22)
    hip = lambda q: dict(p=('spine_02', (q * (bd.TW / 2 + .06), bd.f - .06, bd.L + .20)), hand=(-q, -.2, -.3), thumb=(0, 0, 1), pole=(q, .3, .1)); low = lambda q: dict(p=('spine_02', (q * (bd.TW / 2 + .10), bd.f - .30, bd.L + .42)), hand=(-q * .2, -.9, .1), thumb=(-q * .3, 0, 1), pole=(q, .3, -.4)); T = lambda sd, q: [(0, ('at', W, L[sd][0])), (arr + 6, ('at', W, L[sd][0]), dict(linear=1, arc=(0, 0, 0))), (arr + 18, low(q)), (end - 12, low(q)), (end + 2, hip(q)), (s.n, hip(q))]
    s.scene.actor(a, base='Idle_Loop', path=walk, feet=feet, left=T('l', 1), right=T('r', -1), fingers_l=[(0, L['l'][1]), (arr + 6, L['l'][1]), (arr + 11, 'open'), (end - 10, 'open'), (end, 'fist')], fingers_r=[(0, L['r'][1]), (arr + 6, L['r'][1]), (arr + 11, 'open'), (end - 10, 'open'), (end, 'fist')], crouch=[(0, .03), (go, .10), (arr - 6, .08), (arr + 10, 0)], bend=[(0, 4, 0, 0), (go - 12, 4, 0, 0), (go + 4, 15, 0, 0), (arr - 8, 13, 0, 0), (arr + 6, 9, 0, 0), (arr + 20, 0, 0, 0), (end - 8, 0, 0, 0), (end + 6, -6, 0, 10)],
        gaze=[(0, lambda f: s.at(VX - .3, 11.5, 1.2)), (go - 8, None), (arr + 12, lambda f: s.at(8.6, 7.5, 1.7))], mood=[(0, 'neutral'), (go - 6, 'suspicious'), (arr + 8, 'neutral'), (end - 14, 'smug'), (end + 2, 'happy')], touch=[('l', o.name), ('r', o.name)])
    b, bb, Mb = s.actor('bix', (12.05, 11.35), 24); s.scene.actor(b, base='Idle_Loop', path=lambda f: (*s.at(12.05, 11.35).xy, 24), tic='clap', gaze=[(0, lambda f: s.at(11.2, 10.2, .9)), (go + 8, lambda f: s.at(11.0, 9.0, 1.7))], mood=[(0, 'happy'), (go + 16, 'shocked'), (go + 36, 'panic')])
    s.scene.prop(o, (0, W)); s.scene.bake(); s.moving = [o.name]; s.off = {b.name: lambda f: f > go + 24, a.name: lambda f: f < go + 40}; s.camera([(0, (8.55, 7.35, 1.62), (11.75, 9.5, 1.32)), (arr, (8.55, 7.55, 1.55), (11.6, 9.3, 1.42)), (on2 + 6, (8.55, 7.45, 1.52), (11.55, 9.0, 1.42)), (end, (8.45, 7.45, 1.52), (11.6, 8.6, 1.40)), (s.n, (8.60, 7.50, 1.52), (11.65, 8.5, 1.44))], 24, lambda f: s.at(11.7, 9.0, 1.4), 5.0); s.key((9.0, 6.0, 3.2), (12.0, 9.2, 1.3), 170)


@shot('laundry', 194)
def wash(s):
    """Bix shoves the round door shut, pokes START; the washer starts to dance and so does he."""
    N1 = 168; s.fz = s.o.z; c_ = min((q for q in s.static if q.name.startswith('laundry_cart')), key=lambda q: (q.matrix_world.translation - s.at(8.95, 3.75)).length); c_.location = s.at(9.75, 1.3); k = 2; y0 = 3.17; F = .32 + 5.93 + .02 + .76; j = bpy.data.objects[f'JOINT_laundry_washer_{k}']; m = min((q for q in s.static if q.name.startswith('laundry_washer')), key=lambda q: abs(sum((q.matrix_world @ Vector(c)).y for c in q.bound_box) / 8 - s.o.y - y0)); pic = [q for q in s.static if 'lau_panel' in q.name and abs(q.matrix_world.translation.y - s.o.y - y0) < .4]; print('   wash parts', m.name, [q.name for q in pic], 'front', F)
    arr, on, off, tap = 48, 66, 74, 114; mark = (F + .62, 2.22); end = (F + .58, 2.95); YW = -128; a, bd, M = s.actor('bix', mark, YW); plan = rig.entrance(a, s.clips, 0, s.n, s.at(9.75, 3.6).xy, s.at(*mark).xy, YW, arr); plan['floor'] = s.fz; p0 = plan['path']; m_, e_ = s.at(*mark), s.at(*end); side = acts.paces(a, lambda u: (m_.x + (e_.x - m_.x) * u + .17 * math.sin(math.pi * u), m_.y + (e_.y - m_.y) * u, YW), off + 2, 2, 12, .05); print('   steps end', side['end'])
    def path(f): x, y, r = p0(f); q = side['path'](f); return x + q[0] - s.at(*mark).x, y + q[1] - s.at(*mark).y, r
    plan['path'] = path
    J0 = j.matrix_world.copy(); hinge = J0.translation.copy(); r1 = math.radians(j['rest']); r0 = r1 + math.radians(j['open']); lim = abs(math.radians(j['open'])); A = swing(on, off, math.radians(24), lim, .93, .06); sg = -1 if j['open'] < 0 else 1; Wj = lambda f: Matrix.Translation(hinge) @ Matrix.Rotation(r1 + sg * (lim - min(lim, A(f))), 4, 'Z')
    shake = lambda f: 0.0 if f < tap + 8 else acts.ease((f - tap - 8) / 14); C = s.at(F - .38, y0, 0); K = lambda f: Matrix.Translation(C) @ Matrix.Rotation(math.radians(1.5) * shake(f) * math.sin(f * 1.9), 4, 'X') @ Matrix.Rotation(math.radians(1.0) * shake(f) * math.sin(f * 1.33 + 1), 4, 'Z') @ Matrix.Translation(Vector((0, 0, .012 * shake(f) * abs(math.sin(f * 1.9)))) - C)
    parts = [(q, q.matrix_world.copy()) for q in [m] + pic + [c for c in s.static if c.name.startswith('laundry_') and 'text' in c.name.lower() and abs(c.matrix_world.translation.y - s.o.y - y0) < .4 and c.matrix_world.translation.x < s.o.x + F + .05]]; a.matrix_world = M; j.matrix_world = Wj(on); rig.up(); face = j.ray_cast(Vector((.36, -.5, 0)), Vector((0, 1, 0))); print('   leaf', face[0], [round(v, 3) for v in face[1]])
    n_ = (Wj(on).to_3x3() @ Vector((0, -1, 0))).normalized(); L = acts.knuckles(a, 'r', j, Wj(on) @ face[1], -n_ + Vector((-.6, 0, 0))); P = acts.poke(a, 'l', m, m.matrix_world.inverted() @ s.at(F + .012, y0 - .08, 1.02), m.matrix_world.to_3x3().inverted() @ Vector((-1, 0, 0)), (0, 0, -1))
    up_ = lambda b_: ('at', lambda f: m.matrix_world if False else K(f) @ parts[0][1], P, b_); ready = lambda q: dict(p=('spine_02', (q * (bd.TW / 2 - .02), bd.f - .16, a.data.bones['upperarm_l'].head_local.z - .12)), hand=(-q * .1, -1, .2), thumb=(0, 0, 1), pole=(q, .3, -.5)); fear = lambda q: dict(p=('spine_02', (q * bd.TW * .30, bd.f - .15, a.data.bones['upperarm_l'].head_local.z + .02)), hand=(q * .2, -.35, 1), thumb=(-q, 0, 0), pole=(q, .2, -.6))
    s.scene.actor(a, plan=plan, feet=side['feet'], right=[(arr + 2, None), (on - 6, ready(-1)), (on, ('at', Wj, L), dict(arc=(0, 0, 0))), (off, ('at', Wj, L), dict(linear=1, arc=(0, 0, 0))), (off + 10, ready(-1)), (off + 22, None), (tap + 14, None), (tap + 26, fear(-1)), (N1, fear(-1)), (s.n, fear(-1))], left=[(off + 14, None), (tap - 10, up_(.5)), (tap, up_(0)), (tap + 3, up_(0)), (tap + 12, up_(.7)), (tap + 26, fear(1)), (N1, fear(1)), (s.n, fear(1))],
        fingers_r=[(arr + 2, 'relax'), (on - 5, 'fist'), (off + 4, 'fist'), (off + 14, 'relax'), (tap + 14, 'relax'), (tap + 24, 'open')], fingers_l=[(off + 14, 'relax'), (tap - 10, 'point'), (tap + 10, 'point'), (tap + 24, 'open')], bend=[(arr, 0, 0, 0), (on - 6, 0, 0, -6), (on, 13, 0, 14), (off, 17, 0, 22), (off + 14, 0, 0, 0), (tap - 2, 13, 0, -12), (tap + 8, 4, 0, -4), (tap + 20, -9, 0, 0), (N1, -7, 0, 0), (N1 + 5, -4, 0, 7), (N1 + 10, -9, 0, -7), (N1 + 15, -4, 0, 7), (N1 + 20, -9, 0, -6), (s.n, -6, 0, 3)],
        gaze=[(0, lambda f: s.at(F, y0, .7)), (off + 8, lambda f: s.at(F, y0 - .08, 1.02)), (tap + 14, lambda f: s.at(F - .2, y0, .8)), (tap + 40, lambda f: s.at(F + .85, 5.2, 1.35))], mood=[(0, 'tired'), (off, 'happy'), (tap + 2, 'smug'), (tap + 14, 'shocked'), (tap + 36, 'panic')], touch=[('r', j.name), ('l', m.name)])
    s.scene.prop(j, (0, lambda f: K(f) @ Wj(f)))
    for q, W0 in parts: s.scene.prop(q, (0, lambda f, W0=W0: K(f) @ W0))
    s.off = {a.name: lambda f: f < 10}; s.scene.bake(); [q.__setitem__('load', 1) for q in [j] + [q for q, _ in parts]]; s.moving = [j.name, 'laundry_wash_W'] + [q.name for q, _ in parts]; s.camera([(0, (8.15, 5.75, 1.42), (7.95, 2.6, .80)), (arr, (8.05, 5.55, 1.36), (7.65, 2.6, .82)), (N1, (7.95, 5.25, 1.30), (7.50, 2.7, .86)), (s.n, (7.93, 5.12, 1.30), (7.50, 2.7, .88))], 26, lambda f: s.at(7.6, 2.7, 1.0), 4.0); s.key((8.9, 5.0, 2.6), (7.6, 2.6, .8), 60)


@shot('barber', 150)
def spin(s):
    """The barber walks up to the chair, takes the back of it and swings the customer round to us."""
    s.fz = s.o.z; o = bpy.data.objects['JOINT_barber_chair_3']; cx, cy = 2.15, 7.3; P0 = s.at(cx, cy); arr, on, off = 50, 68, 80; top = math.radians(126); r0 = o.matrix_world.copy(); A = swing(on, off, math.radians(30), top, .958, .0); W = lambda f: Matrix.Translation(P0) @ Matrix.Rotation(A(f), 4, 'Z') @ Matrix.Translation(-P0) @ r0
    c, bc, Mc = s.actor('bix', (cx - .5, cy), -90); B = acts.seat(c, s.clips, s.at(cx + .215, cy).xy, -90, seat=s.fz + .47, depth=.56, floor=s.fz + .14, left='lap', right='lap', high=.5)
    s.scene.actor(c, base='Idle_Loop', path=lambda f: (*B['mark'], -90), sit=(-60, -30, B), mood=[(0, 'neutral'), (on + 2, 'shocked'), (off + 26, 'happy')], gaze=[(0, lambda f: s.at(.4, cy, 1.5)), (off + 30, None)])
    YB = -62; mark = (cx + 1.17, cy + .30); a, bd, M = s.actor('barbeiro', mark, -90); plan = rig.entrance(a, s.clips, 0, s.n, s.at(5.6, 8.9).xy, s.at(*mark).xy, YB, arr); plan['floor'] = s.fz; a.matrix_world = Matrix.Translation(M.translation) @ Matrix.Rotation(math.radians(YB), 4, 'Z'); rig.up(); hit = o.ray_cast(o.matrix_world.inverted() @ s.at(cx + 2, cy - .10, 1.10), o.matrix_world.to_3x3().inverted() @ Vector((-1, 0, 0))); q = o.matrix_world @ hit[1]; print('   spin: back of the chair at', [round(v, 3) for v in q - s.o])
    L, G = acts.clasp(a, 'l', o, s.at(cx + .444, cy - .17, 1.33), (0, 0, 1), (0, 1, 0), 'plate', .14); ready = dict(p=('spine_02', (bd.TW / 2, bd.f - .25, 1.15)), hand=(0, -1, 0), thumb=(0, 0, 1), pole=(1, .3, -.6)); back = dict(p=('spine_02', (bd.TW / 2 + .10, bd.f - .16, 1.46)), hand=(.2, -.7, .7), thumb=(0, .5, 1), pole=(1, .5, .2)); show = dict(p=('spine_02', (bd.TW / 2 + .22, bd.f - .28, 1.02)), hand=(.45, -.8, .05), thumb=(0, .2, 1), pole=(1, .3, -.8))
    s.scene.actor(a, plan=plan, left=[(arr + 2, None), (on - 8, ready), (on - 1, ('at', W, L)), (off, ('at', W, L), dict(linear=1, arc=(0, 0, 0))), (off + 5, back), (off + 20, show), (s.n, show)], fingers_l=[(arr + 2, 'relax'), (on - 8, 'open'), (on - 2, G), (off, G), (off + 5, 'open')], bend=[(arr, 0, 0, 0), (on - 2, 14, 0, 4), (off, 4, 0, -10), (off + 14, -3, 0, 16), (off + 24, -3, 0, 24)], gaze=[(0, lambda f: s.at(cx, cy, 1.2)), (off + 12, lambda f: s.at(4.3, 4.95, 1.45))], mood=[(0, 'neutral'), (on, 'smug'), (off + 6, 'happy')], touch=[('l', o.name)])
    s.scene.prop(o, (0, W)); s.scene.bake(); e = bpy.data.objects.new('turntable', None); s.sc.collection.objects.link(e); e.location = P0; rig.up(); inv = e.matrix_world.inverted(); c.parent = e; c.matrix_parent_inverse = inv
    for f in range(s.n + 1): e.rotation_euler = (0, 0, A(f)); e.keyframe_insert('rotation_euler', frame=f)
    s.moving = [o.name] + [q.name for q in s.static if 'cbase' in q.name]; s.off = {c.name: lambda f: f < off + 24, a.name: lambda f: f < 12}; s.camera([(0, (4.75, 4.75, 1.62), (2.5, 7.6, 1.12)), (arr, (4.65, 4.75, 1.55), (2.5, 7.5, 1.12)), (s.n, (4.3, 4.95, 1.45), (2.45, 7.4, 1.10))], 26, lambda f: s.at(2.4, 7.3, 1.2), 4.0); s.key((4.2, 5.4, 2.8), (2.3, 7.3, 1.0), 90)


if __name__ == '__main__':
    KEEP = ('cell', 'vault', 'wash', 'spin'); [actclip.X.pop(k) for k in list(actclip.X) if k not in KEEP]; actclip.main()
