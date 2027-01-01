"""Episode 5, Who Hurts More? (hospital: Ney Desmaio, Bix, the nurse, Brutus with a dumbbell on his foot). Commands: see epi.py."""
import math
import bpy, numpy as np
from mathutils import Matrix, Vector
import cast, effects as fx, epi, figure_rig as rig, objects, starclip
from city import kit
from epi import body, cuts, hide, lerp, lin, move, shake, shot
from figure import surf

W, UP, FWD, rad = rig.W, (0, 0, 1), (0, -1, 0), math.radians
BX, BY, BYAW = 11.45, 2.62, -88                                                   # Brutus: he does not move an inch until the last beat
QX, QY = 9.0, 2.86                                                                # Bix, first in line
TOE, TDIR, DUMB = (11.485, 3.369), (-.76, .65), 164                                 # tip of the right shoe, its direction, and where the dumbbell points from there
HR, HL, HT = .29, 1.08, .27                                                        # dumbbell: hex radius, length, head thickness


# ------------------------------------------------------------------ shared pieces
def rooms_local(s, o):
    from city import rooms
    return rooms.local(s.place, o.matrix_world.translation)


def clear(s):
    """The wet-floor sign stands where the camera needs to be: it waits by the far wall today."""
    for o in list(s.static) + [o for o in bpy.data.objects if o.name.startswith('sign_BIX')]:          # the name painted on the stool goes with the stool
        if o.name.startswith(('hospital_wet', 'hospital_stepstool', 'hospital_step', 'sign_BIX')) and rooms_local(s, o).y < 5: o.matrix_world = Matrix.Translation(s.at(2.2, 7.2) - s.at(6.42, 3.62)) @ o.matrix_world


def heavy(s):
    """The dumbbell: one head on the toes of his right shoe, the other on the floor."""
    b = kit.Batch('heavy'); iron, rim, chrome, red = surf(0x1d2026, .55), surf(0x3a3f49, .45), surf(0xc9ced6, .2, 1.0), surf(0xd62828, .4)
    b.cyl((0, 0, 0), .040, HL - HT, chrome, 28, 'y'); [b.cyl((0, y, 0), .0415, .004, rim, 24, 'y') for y in np.linspace(-.20, .20, 21)]
    for q in (-1, 1):
        y = q * (HL / 2 - HT / 2); b.cyl((0, y, 0), HR, HT, iron, 6, 'y'); b.cyl((0, y + q * (HT / 2 + .003), 0), HR * .80, .010, rim, 6, 'y'); b.cyl((0, y + q * (HT / 2 + .007), 0), HR * .66, .008, red, 40, 'y'); b.cyl((0, y - q * (HT / 2 + .012), 0), .075, .030, chrome, 28, 'y')
    o = b.done(coll='cast'); P = [o]
    for q in (-1, 1):
        for body_, z, sz in (('200', .035, .165), ('KG', -.095, .085)):
            t = kit.text(body_, (0, q * (HL / 2 + .012), z), sz, surf(0xfff6e6, .4), 180 if q > 0 else 0, .003, c='cast'); t.parent = o; P.append(t)
    # measured on the planted right shoe: TOE is its tip, TDIR where it points. The head of the dumbbell sits on the squashed front of that shoe.
    M = Matrix.Rotation(rad(s.rz), 4, 'Z'); M.translation = s.at(0, 0); M.translation.z = s.fz; fi = rad(DUMB + 90); u = Vector((math.cos(rad(DUMB)), math.sin(rad(DUMB)), 0))
    tilt = math.asin(.101 / (HL - HT)); h = HR * math.cos(rad(30)); c0 = Vector((*TOE, 0)) + Vector((*TDIR, 0)) * .16 + u * (HL / 2 - HT / 2)
    R = Matrix.Rotation(fi, 4, 'Z') @ Matrix.Rotation(tilt, 4, 'X') @ Matrix.Rotation(rad(30), 4, 'Y'); o.matrix_world = M @ Matrix.Translation(c0 + Vector((0, 0, h + .0505 + .012))) @ R; rig.up()
    V = [o.matrix_world @ v.co for v in o.data.vertices]; o.location.z -= min(v.z for v in V) - s.fz - .002; rig.up(); o['prop'] = 1; [t.__setitem__('prop', 1) for t in P[1:]]; s.moving.append(o.name); s.heavy = o; return o


W0 = (5.90, 4.75, 65); N0 = (5.33, 5.22, 62)                                        # the only wheelchair, and the nurse beside it


def chair(s, at=None):
    """There is one wheelchair in this hospital. at(f) -> (x, y, yaw): it rolls, the big wheels turn."""
    D = bpy.data.objects; C = [o for o in D if o.name.startswith('hospital_wheelchair')]; C.sort(key=lambda o: (o.matrix_world.translation - s.at(12.72, 1.5)).length); q = C[0]; near = [o for o in D if o.name.startswith('hospital_wcwheel') and (o.matrix_world.translation - q.matrix_world.translation).length < .8]
    for o in D:
        if o.name.startswith(('hospital_wheelchair', 'hospital_wcwheel')) and o is not q and o not in near: o.hide_render = o.hide_viewport = True
    I = q.matrix_world.inverted(); L = {o: I @ o.matrix_world for o in near}; T = lambda x, y, w: Matrix.Translation(s.at(x, y)) @ Matrix.Rotation(rad(w + s.rz), 4, 'Z')
    for o in [q, *near]: o.parent = None; s.moving.append(o.name)
    if at is None:
        M = T(*W0); q.matrix_world = M
        for o in near: o.matrix_world = M @ L[o]
        rig.up(); return q
    way = [0.0]
    for f in range(1, s.n + 1): a, b = at(f - 1), at(f); way.append(way[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    move(q, s.n, lambda f: T(*at(f)))
    for o in near: move(o, s.n, lambda f, o=o: T(*at(f)) @ L[o] @ Matrix.Rotation(way[f] / .285, 4, 'X'))
    return q


def up(f, F0, F1, p0, p1, w0, w1, H=.34):
    """From flat on the back to both feet in one spring: route of the body."""
    u = min(1, max(0, (f - F0) / (F1 - F0))); k = u * u * (3 - 2 * u); return dict(x=p0[0] + (p1[0] - p0[0]) * k, y=p0[1] + (p1[1] - p0[1]) * k, yaw=w0 + (w1 - w0) * k, pitch=-90 * (1 - W(f, F0, F0 + (F1 - F0) * .72)), air=H * 4 * u * (1 - u), sink=.09 * W(f, F1 - 1, F1 + 3) * (1 - W(f, F1 + 4, F1 + 12)))


def doors(s, k):
    """The street doors, open (1), shut (0) or pushed open to the street (-1, when somebody lies behind them): one value, or a function of the frame."""
    from city import inside
    s.swing = [bpy.data.objects[f'JOINT_hospital_entry_{q}'] for q in 'LR']
    for o in s.swing:
        if not callable(k): inside.set_joint(o, k * o['lim'] * .87); continue
        for f in range(0, s.n + 1): inside.set_joint(o, k(f) * o['lim'] * .87); o.keyframe_insert('rotation_euler', frame=f)


def pale(a, *keys):
    """The colour leaves him: skin and face go chalk white. keys = (frame, 0..1)."""
    M = {m.material for o in a.children_recursive if o.type == 'MESH' for m in o.material_slots if m.material and m.material.name.split('_')[-1].split('.')[0] in ('skin', 'face')}
    for m in M:
        nt = m.node_tree; i = nt.nodes['Principled BSDF'].inputs['Base Color']; x = nt.nodes.new('ShaderNodeHueSaturation')
        if i.links: nt.links.new(i.links[0].from_socket, x.inputs['Color'])
        else: x.inputs['Color'].default_value = i.default_value
        nt.links.new(x.outputs[0], i)
        for f, v in keys:
            for nm, w in (('Saturation', 1 - .82 * v), ('Value', 1 - .02 * v)): x.inputs[nm].default_value = w; x.inputs[nm].keyframe_insert('default_value', frame=f)


def bagged(a): objects.give(a, 'l', 'chips')


def flatshoe(s, a, pop=None):
    """The front of his right shoe, flat as a pancake under 200 kg: it shows on both sides of the iron. pop = frame where it springs back."""
    sole = next(o for o in a.children_recursive if o.name.startswith('brutus_sole_r')); s.sc.frame_set(1); rig.up(); b = kit.Batch('flatshoe'); L = .31
    b.box((0, L / 2 - .02, .022), (.47, L, .044), surf(0xd62828, .5), .014); b.box((0, L / 2 - .025, .070), (.45, L - .02, .052), surf(0xf4f1ea, .6), .018); [b.box((x, L / 2 + .02, .0965), (.018, L * .55, .005), surf(0xd62828, .5), .002) for x in (-.195, .195)]
    o = b.done(coll='cast'); w = Matrix.Rotation(rad(s.rz) + math.atan2(-TDIR[0], TDIR[1]), 4, 'Z'); w.translation = s.at(*TOE); w.translation.z = s.fz + .001; o.parent = sole; o.matrix_parent_inverse = sole.matrix_world.inverted(); o.matrix_world = w; rig.up()
    if pop is not None:
        for f, k in ((pop, 1), (pop + 2, 1.15), (pop + 4, .02)): o.scale = (1, k, 1); o.keyframe_insert('scale', frame=f)
        for f, h in ((0, False), (pop + 4, True)): o.hide_render = o.hide_viewport = h; o.keyframe_insert('hide_render', frame=f); o.keyframe_insert('hide_viewport', frame=f)
    s.flat = o; return o


def eater(s, spec=None, route=None, lock=None, clip=('Idle_Loop', .55)):
    """Brutus with his snack: a crisp out of the bag, into the mouth, chew. Nothing in the world is wrong."""
    per = 44
    def eat(b, f, ph=0):
        t = (f + ph) % per; k = lerp([(0, 0), (8, 0), (17, 1), (21, 1), (30, 0), (per, 0)], t); dig = .03 * math.sin(t * 1.2) * (t < 8 or t > 34)
        return dict(l=dict(p=b.front(.42, .30, .20), pole=(.35, .5, -1)), r=dict(mix=(b.front(.34 + .16 * math.sin(math.pi * k), .62 + dig + .22 * math.sin(math.pi * k), .24 + .22 * math.sin(math.pi * k)), b.face(-.02, .02, .02), k), pole=(-1, -.25, -.55), thumb=(.4, -.3, .7), hand=(.55, -.35, -.25 + .9 * k), shape='relax'), head=(6 * (1 - k) - 2 * k, 0, 0), vis=('E' if k > .75 else ('M', 'A', 'M', 'E')[int(t) // 3 % 4] if t > 21 else None), emo='happy', blink=1.0 if 100 < f < 103 else 0.0)
    def sp(b, f): d = eat(b, f); return spec(b, f, d) if spec else d
    a, b = body(s, 'brutus', [(0, *clip, 0, 0)], route or (lambda f: dict(x=BX, y=BY, yaw=BYAW)), sp, [lock or (1, s.n)], hold=('chips_no',), hook=bagged); flatshoe(s, a); return a, b


def lie(f, k): return 90 * k                                                      # on his back


def nurse(s, seq, route, spec, **k): return body(s, 'r09', seq, route, spec, hold=('coffee',), **k)


def out(s, a, o, step=8):
    """Share of frames of a cut in which the dumbbell is in the picture (0..1 box, in front of the lens)."""
    F = [f for f in range(0, s.n, step)]; ok = []
    for f in F: x0, x1, y0, y1, z = epi.frame_of(s, o, f); vis = max(0, min(x1, 1) - max(x0, 0)) * max(0, min(y1, 1) - max(y0, 0)) / max(1e-6, (x1 - x0) * (y1 - y0)); ok.append((f, round(vis, 2), round(100 * (min(x1, 1) - max(x0, 0)) * (min(y1, 1) - max(y0, 0)), 1) if vis > 0 else 0, round((x0 + x1) / 2, 2), round((y0 + y1) / 2, 2)))
    return ok


def begin(s, at=None): clear(s); chair(s, at); o = heavy(s); s.off = {}; s.checks = [lambda q: ('dumbbell (frame, share in picture, % of picture, x, y):', out(q, None, o, 10))]; return o


FRONT = (4.75, 2.78, 1.50)                                                         # the two of them, and Brutus with the dumbbell between them


# ------------------------------------------------------------------ 1
@shot('hospital', 112)
def rolando(s):
    """Ney rolls in from the street, under Bix, and stops first in line. Brutus eats. The dumbbell is already there."""
    n = s.n; begin(s); doors(s, 1); T0, T1 = 11, 36; stop = 52; yb = lambda f: .70 + (3.68 - .70) * (lambda u: 1 - (1 - u) ** 1.85)(min(1, f / stop)); per = 1.35; XN = 9.02
    def route(f):
        u = yb(f); up_ = W(f, 72, 84); return dict(x=XN, y=u, yaw=90, pitch=-90, spin=360 * (u - 3.68) / per, air=.03 * abs(math.sin(f * .5)) * (f < stop - 6))
    def spec(b, f):
        F = lambda sg: ('spine_02', (sg * b.TW * .20, b.f - .06, b.L + b.TH * .80)); e = W(f, stop + 2, stop + 12); sh = .05 * math.sin(f * .9) * (f > stop + 12)
        return dict(r=dict(mix=(F(-1), ('Head', (-b.hx * .62, b.fy - .17, b.chin + b.HH * .84)), e), pole=(-1, -.35, -.25), thumb=(0, 0, 1) if e < .5 else (0, .2, 1), hand=None if e < .5 else (.9, -.2, .1), shape='flat'), l=dict(mix=(F(1), ('spine_02', (b.TW * .5 + b.AL * .30, b.f - .50 + sh, b.top + .05 + sh)), e), pole=(1, .5, -.2), thumb=UP, hand=None if e < .5 else (.3, -1, .2), shape='open'), head=(-8 * e, 12 * e * math.sin(f * .35), 0), emo='panic' if f < stop else 'sad', vis='A' if f % 16 < 10 else 'O')
    a, b = body(s, 'ney', [(0, 'Idle_Loop', .5, 0, 0)], route, spec); [fx.dust(s.at(9.0 + (.5, -.5)[i % 2], yb(9 + 9 * i), .01), 6 + 9 * i, .28, col=0xdfe8ee, seed=5 + i) for i in range(5)]; fx.dust(s.at(9.0, 3.8, .01), stop, .4, col=0xdfe8ee)
    H = 9.81 * ((T1 - T0) / 24) ** 2 / 8 * .92
    def jump(f): u = min(1, max(0, (f - T0) / (T1 - T0))); return dict(x=QX, y=QY - .04 - .60 * u, yaw=222 + 100 * W(f, 0, 8) * (1 - W(f, T1 + 4, T1 + 18)), air=H * 4 * u * (1 - u), sink=.08 * W(f, 6, T0 - 1) * (1 - W(f, T0 - 1, T0 + 1)) + .08 * W(f, T1 - 1, T1 + 3) * (1 - W(f, T1 + 4, T1 + 12)))
    def sj(b, f):
        u = W(f, T0 - 2, T0 + 5) * (1 - W(f, T1, T1 + 9)); hi = lambda sg: ('spine_02', (sg * (b.TW / 2 + .16), -.06, b.top + .30)); q = W(f, 70, 82); hurt = ('spine_02', (.02, b.f - .20, b.L + b.TH * .78)); A = lambda sg: dict(mix=(rig.rest_arm(b, sg), hi(sg), u), pole=(sg, .2, .1), thumb=(-sg, 0, .2), hand=(sg * .2, 0, 1) if u > .4 else None, shape='open')
        r = A(-1) if f < 62 else dict(mix=(rig.rest_arm(b, -1), hurt, q), pole=(-1, .1, -.5), thumb=(.3, .1, 1), hand=(.6, -.5, .55) if q > .4 else None, shape='point'); l = A(1) if f < 62 else dict(mix=(rig.rest_arm(b, 1), ('spine_02', (.18, b.f - .17, b.L + b.TH * .50)), q), pole=(1, .1, -.6), thumb=UP, hand=(-.9, -.35, .15) if q > .4 else None); return dict(r=r, l=l, emo='shocked' if f < 58 else 'angry', vis='O' if 4 < f < 44 else None, head=(26 * W(f, 0, 5) * (1 - W(f, T1, T1 + 12)) + 24 * W(f, T1 + 14, T1 + 22), 0, 0))
    c, bc = body(s, 'bix', [(0, 'Idle_Loop', 1, 0, 0), (T0, 'Jump_Loop', 1, 0, 4), (T1 - 3, 'Idle_Loop', .8, 0, 6)], jump, sj, [(T1 + 3, T1 + 5), (T1 + 19, n)])
    eater(s, lambda b, f, d: dict(d, look=(.35, .2)) if f < 60 else d)
    cuts(s, [(0, (4.75, 4.12, 1.62), (8.85, 2.32, .74), (5.05, 4.10, 2.35), (9.05, 2.90, .50), (QX, QY, .8), 19)], 19, 8.0); shake(s, (T1, .015, 8))


# ------------------------------------------------------------------ poses shared by the two champions
def lying(b, f, e=1.0, hurt=1.0):
    """Arms of a body on its back: one hand on the brow, the other in the air."""
    sh = .05 * math.sin(f * .9) * hurt
    return dict(r=dict(p=('Head', (-b.hx * .62, b.fy - .17, b.chin + b.HH * .84)), pole=(-1, -.35, -.25), thumb=(0, .2, 1), hand=(.9, -.2, .1), shape='flat'), l=dict(p=('spine_02', (b.TW * .5 + b.AL * .30, b.f - .46 + sh, b.top + .05 + sh)), pole=(1, .5, -.2), thumb=UP, hand=(.3, -1, .2), shape='open'))


def show(bb): return dict(r=dict(p=('spine_02', (-.10, bb.f - .34, bb.top + .08)), pole=(-1, .1, -.6), thumb=(.2, .4, 1), hand=(-.1, -.35, 1), shape='point'), l=dict(p=('spine_02', (.12, bb.f - .30, bb.top - .16)), pole=(1, .1, -.6), thumb=UP, hand=(-.8, -.2, .5)))


def limp(b, sg): return dict(p=('spine_02', (sg * (b.TW / 2 + b.AL * .55), .10, b.top - .10 - b.AL * .30)), pole=(sg, .3, -.1), thumb=(0, -1, .1), shape='open')


def chest(b): return dict(r=dict(p=('spine_02', (-b.TW * .16, b.f - .07, b.L + b.TH * .74)), pole=(-1, .2, -.3), thumb=UP, hand=(.9, -.1, .2), shape='flat'), l=dict(p=('spine_02', (b.TW * .16, b.f - .07, b.L + b.TH * .50)), pole=(1, .2, -.3), thumb=UP, hand=(-.9, -.1, .2), shape='flat'))


def blend(A, B, k):
    """Two sets of arm targets, k = share of the second."""
    if k <= 0: return A
    if k >= 1: return B
    o = {}; at = lambda d: ('mix', *d['mix']) if 'mix' in d else d['p']
    for sd in 'lr': a, b = A[sd], B[sd]; o[sd] = dict(b if k > .5 else a, mix=(at(a), at(b), k)); o[sd].pop('p', None)
    return o


def rest(b, y=.05): return {sd: dict(p=rig.rest_arm(b, sg, y=y), pole=(sg, .4, -.2), thumb=FWD) for sd, sg in (('l', 1), ('r', -1))}


XB, YB_, XN, YN = 9.02, 2.20, 9.02, 3.42                                           # where Bix and Ney stand for the championship


# ------------------------------------------------------------------ 2
@shot('hospital', 152)
def vaga(s):
    """One wheelchair, one finger. Ney is on his feet at once. Bix shows the tragedy in his own finger; Ney's shin has never been so ill."""
    n = s.n; begin(s); c1, c2, c3 = 44, 84, 108; J0, J1 = c1 + 6, c1 + 20
    def sn(b, f):
        tap = W(f, 4, 10) * (1 - W(f, 26, 32)); hit = .05 * abs(math.sin((f - 10) * .62)) * tap; u = W(f, 20, 28); return dict(r=dict(mix=(rig.rest_arm(b, -1), ('spine_02', (-.02, b.f - .36, b.L + b.TH * .34 + hit)), tap), pole=(-1, .3, -.3), thumb=(.4, 0, .9), hand=(.1, -.85, -.45) if tap > .4 else None, shape='flat'), l=dict(mix=(rig.rest_arm(b, 1), ('spine_02', (b.TW / 2 + .10, b.f - .26, b.top + .16)), u), pole=(1, .3, -.6), thumb=(-1, 0, .2), hand=(0, -.10, 1) if u > .4 else None, shape='point'), head=(20 * tap * (1 - u), 0, 6 * u), emo='tired' if f < 18 else 'suspicious', vis='AEOM'[int(f) // 4 % 4] if 20 < f < 38 else None)
    a, b = nurse(s, [(0, 'Idle_Loop', .7, 0, 0)], lambda f: dict(x=N0[0], y=N0[1], yaw=N0[2]), sn, lock=[(1, n)]); doors(s, lambda f: 1 - W(f, 4, 34))
    def sb(b_, f): j = .012 * math.sin(f * 1.7); k = W(f, c2 - 16, c2 - 8); A = blend(rest(b_), show(b_), k); return dict(**A, emo='shocked' if f < c1 + 26 else 'sad' if f < c3 + 24 else 'panic', head=(4 * k - 16 * W(f, c3 + 18, c3 + 26), 20 * (1 - k), 7 * math.sin(f * .4) * W(f, c3, c3 + 8)), vis='O' if c1 + 8 < f < c1 + 24 else (('A' if f % 14 < 9 else 'O') if f > c2 - 8 else None))
    c, bc = body(s, 'bix', [(0, 'Idle_Loop', 1.2, 0, 0)], lambda f: dict(x=XB, y=YB_, yaw=278), sb, [(1, n)])
    sp = kit.Batch('splinter'); sp.bar((0, 0, 0), (.010, -.012, .052), .0055, surf(0x8a5a2b, .7), 6); sp = sp.done(coll='fx'); g = c2 + 8; T = c.matrix_world @ rig.frame(c, 'x_f01_r'); s.tip = epi.boneat(c, 'x_f01_r', g, tuple(c.data.bones['x_f01_r'].tail_local)); T = c.matrix_world @ rig.frame(c, 'x_f01_r'); d = (T.to_3x3() @ (c.data.bones['x_f01_r'].tail_local - c.data.bones['x_f01_r'].head_local)).normalized(); cam = s.at(6.9, 2.9, 1.25); v = (cam - s.tip).normalized(); epi.put(sp, c, 'x_f01_r', T.inverted() @ Matrix.Translation(s.tip + v * .022 - d * .02))
    def ny(b_, f):
        q = W(f, J0 - 2, J1); k = W(f, c3 + 6, c3 + 16); j = .02 * math.sin(f * .8) * k; A = blend(lying(b_, f), rest(b_), q); A = blend(A, dict(l=dict(p=('Head', (b_.hx * .62, b_.fy - .17, b_.chin + b_.HH * .84 + j)), pole=(1, -.35, -.25), thumb=(0, .2, 1), hand=(-.9, -.2, .1), shape='flat'), r=dict(p=('spine_02', (-.02, b_.f - .13, b_.L + b_.TH * .52)), pole=(-.25, .1, -1), thumb=UP, hand=(.9, -.1, .2), shape='flat')), k); return dict(**A, head=(-8 * (1 - q) - 18 * k, -26 * q * (1 - W(f, c3 + 2, c3 + 8)), 10 * k * math.sin(f * .35)), spine=(-10 * k, 0), emo='sad' if f < J0 - 3 else 'happy' if f < c1 + 30 else 'suspicious' if f < c3 + 4 else 'sad', vis='A' if (f > c3 + 12 and f % 16 < 10) or (f < J0 and f % 16 < 10) else None)
    d_, bd = body(s, 'ney', [(0, 'Idle_Loop', .6, 0, 0), (J0, 'Jump_Loop', 1, 0, 4), (J1 - 3, 'Idle_Loop', 1, 0, 6)], lambda f: up(f, J0, J1, (9.02, 3.68), (XN, YN), 90, 262), ny, [(J1 + 14, n)]); eater(s); fx.dust(s.at(XN, YN, .01), J1, .35, col=0xdfe8ee)
    import city.rooms as rooms
    q = rooms.local(s.place, s.tip); cuts(s, [(0, (7.95, 2.95, 1.42), (5.62, 4.98, 1.06), (7.70, 3.20, 1.42), (5.60, 5.02, 1.14), (5.5, 5.1, 1.3), 22), (c1, FRONT, (8.95, 2.76, .84), (5.00, 2.78, 1.46), (8.95, 2.76, .86), (XB, 2.7, 1), 18), (c2, (q.x - .62, q.y + .30, q.z + .10), (q.x, q.y, q.z - .03), (q.x - .48, q.y + .24, q.z + .08), (q.x, q.y, q.z - .02), tuple(q), 35), (c3, (5.05, 2.80, 1.46), (8.95, 2.76, .88), (5.45, 2.80, 1.40), (8.95, 2.76, .92), (XB, 2.7, 1), 18)], 19, 8.0); wide = lambda f: f < c1 or c2 <= f < c3; s.off = {a.name: lambda f: f >= c1, c.name: wide, d_.name: wide, 'brutus': wide}


# ------------------------------------------------------------------ 3
@shot('hospital', 134)
def desmaio(s):
    """Bix faints. Ney looks, and faints better: two turns on one foot, the back of the hand to the brow, and down."""
    n = s.n; begin(s); T0, T1 = 14, 28; P0, P1, F1 = 52, 78, 94
    def rb(f): k = min(1, max(0, (f - T0) / (T1 - T0))) ** 2; bo = .07 * math.sin(math.pi * min(1, max(0, (f - T1) / 8))); return dict(x=XB + .10 * k, y=YB_, yaw=278 - 188 * W(f, 4, T0 + 6), pitch=-90 * k, air=bo)
    def sb(b, f): k = W(f, T0 + 4, T1 + 2); A = blend(show(b), dict(r=limp(b, -1), l=limp(b, 1)), k); pk = W(f, 100, 106); return dict(**A, head=(-14 * (1 - k), -58 * pk * 1, 0), emo='panic' if f < T1 else ('tired' if f < 102 else 'suspicious'), blink=1.0 if T1 < f < 102 else 0.0, vis='O' if f < T1 else None)
    a, b = body(s, 'bix', [(0, 'Idle_Loop', 1, 0, 0)], rb, sb, [(1, 4)])
    def rn(f): u = W(f, P0, P1); k = min(1, max(0, (f - P1) / (F1 - P1))) ** 1.8; bo = .06 * math.sin(math.pi * min(1, max(0, (f - F1) / 9))); return dict(x=XN + .06 * k, y=YN, yaw=262 + 548 * u, pitch=-90 * k, air=bo + .10 * math.sin(math.pi * min(1, max(0, (f - P1 + 2) / 10))))
    def ns(b_, f):
        look = W(f, T0, T0 + 10) * (1 - W(f, 44, 50)); u = W(f, 44, 54); k = W(f, F1 - 8, F1 + 2); A = blend(blend(rest(b_), dict(r=dict(p=('Head', (-b_.hx * .62, b_.fy - .17, b_.chin + b_.HH * .84)), pole=(-1, -.35, -.1), thumb=(0, .2, 1), hand=(.9, -.2, .1), shape='flat'), l=dict(p=('spine_02', (b_.TW / 2 + b_.AL * .55, -.10, b_.top + b_.AL * .40)), pole=(1, .4, -.2), thumb=UP, hand=(.7, -.2, .6), shape='open')), u), dict(r=limp(b_, -1), l=limp(b_, 1)), k); return dict(**A, head=(18 * look - 16 * u * (1 - k), -40 * look, 0), spine=(-12 * u * (1 - k), 0), emo='suspicious' if f < 34 else 'smug' if f < 48 else 'sad' if f < F1 else 'tired', blink=1.0 if f > F1 else 0.0, vis='O' if 54 < f < F1 else None)
    c, bc = body(s, 'ney', [(0, 'Idle_Loop', 1, 0, 0)], rn, ns, [(1, P0 - 2)]); eater(s, lambda b_, f, d: dict(d, look=(.4, .4)) if 26 < f < 60 or f > 96 else d)
    fx.dust(s.at(XB + .1, YB_, .01), T1, .45, col=0xdfe8ee); fx.dust(s.at(XN + .1, YN, .01), F1, .6, col=0xdfe8ee, seed=8); s.off = {a.name: lambda f: f > 6, c.name: lambda f: f > 44}
    cuts(s, [(0, FRONT, (8.80, 2.76, .84), (4.95, 2.78, 1.62), (8.75, 2.76, .62), (XB, 2.6, .9), 18), (46, (XN - 2.05, YN - .25, 1.22), (XN, YN + .06, 1.16), (XN - 1.85, YN - .21, 1.20), (XN, YN + .07, 1.20), (XN, YN, 1.3), 22), (82, (4.99, 2.78, 1.62), (8.76, 2.76, .70), (4.95, 2.78, 1.62), (8.75, 2.76, .62), (XB, 2.6, .9), 18)], 18, 8.0); shake(s, (T1, .012, 8), (F1, .022, 10))


# ------------------------------------------------------------------ 4
@shot('hospital', 126)
def rolam(s):
    """One rolls, the other rolls farther. Then each opens an eye to see who is winning."""
    n = s.n; begin(s); c1 = 82                                         # apart and back again, in one picture
    yb = lambda f: YB_ - lerp([(0, 0), (4, 0), (20, .56), (25, .56), (44, 0), (n, 0)], f)
    yn = lambda f: YN + lerp([(0, 0), (16, 0), (38, .41), (44, .41), (70, 0), (n, 0)], f)
    F = lambda b, sg: dict(p=('spine_02', (sg * b.TW * .20, b.f - .06, b.L + b.TH * .80)), pole=(sg, .5, -.2), thumb=(0, 0, 1))
    def sb(b, f): q = W(f, 88, 95); roll_ = 2 < f < 46; return dict(r=F(b, -1), l=F(b, 1), head=(0, 62 * q, 0), emo='panic' if roll_ else 'suspicious' if f > 92 else 'tired', blink=1.0 if 50 < f < 92 else 0.0, vis='A' if roll_ and f % 10 < 7 else None)
    a, b = body(s, 'bix', [(0, 'Idle_Loop', .4, 0, 0)], lambda f: dict(x=XB + .10, y=yb(f), yaw=90, pitch=-90, spin=360 * (yb(f) - yb(n)) / .56), sb)
    def sn(b, f): q = W(f, 96, 103); roll_ = 16 < f < 70; return dict(r=F(b, -1), l=F(b, 1), head=(0, -62 * q, 0), emo='panic' if roll_ else 'suspicious' if f > 100 else 'tired', blink=1.0 if f < 15 or 72 < f < 100 else 0.0, vis='A' if roll_ and f % 12 < 8 else None)
    c, bc = body(s, 'ney', [(0, 'Idle_Loop', .4, 0, 0)], lambda f: dict(x=XN + .06, y=yn(f), yaw=90, pitch=-90, spin=360 * (yn(f) - yn(n)) / .82), sn); eater(s, lambda b_, f, d: dict(d, look=(.3, .5)))
    [fx.dust(s.at(XN + .06, yn(f), .01), f, .25, col=0xdfe8ee, seed=f) for f in (22, 34, 50, 62)]; s.off = {'brutus': lambda f: f >= c1}
    cuts(s, [(0, (5.10, 2.78, 2.10), (8.65, 2.74, .42), (5.25, 2.78, 2.0), (8.65, 2.74, .42), (8.5, 2.7, .4), 15), (c1, (9.45, 2.98, 2.95), (8.44, 2.98, .45), (9.35, 2.98, 2.80), (8.44, 2.98, .45), (8.3, 2.7, .5), 17)], 17, 8.0)


# ------------------------------------------------------------------ 5
@shot('hospital', 114)
def olha(s):
    """Brutus only came along. The nurse's eyes travel: the two on the floor, up, down... and stop."""
    n = s.n; begin(s); c1, c2 = 42, 92; eater(s, lambda b, f, d: d)
    def sn(b, f): a = W(f, 60, 66); z = W(f, 72, 77); return dict(r=dict(p=b.front(-.42, .66, .15), pole=(-.9, .15, -.8), thumb=UP), l=dict(mix=(rig.rest_arm(b, 1), ('Head', (b.hx * .30, b.fy - .13, b.chin + b.HH * .12)), z), pole=(1, .2, -.6), thumb=(-.3, 0, 1), hand=(-.6, 0, .8) if z > .4 else None, shape='open'), head=(17 - 5 * a, -16 + 26 * a, 0), spine=(8 * z, 0), emo='tired' if f < 70 else 'shocked', vis='O' if f > 74 else None, look=(.5 * a, .5) if f < 70 else (.4, .7))
    a, b = nurse(s, [(0, 'Idle_Loop', .7, 0, 0)], lambda f: dict(x=N0[0], y=N0[1], yaw=N0[2]), sn, lock=[(1, n)])
    cuts(s, [(0, (7.95, 3.62, 1.02), (11.30, 2.78, 1.12), (8.20, 3.55, 1.02), (11.30, 2.78, 1.12), (BX, BY, 1.4), 24), (c1, (7.55, 3.75, 1.40), (5.45, 5.10, 1.34), (7.05, 4.05, 1.44), (5.42, 5.12, 1.40), (N0[0], N0[1], 1.5), 25), (c2, (10.22, 2.20, .64), (11.30, 3.35, .22), (10.40, 2.38, .54), (11.30, 3.35, .20), (11.35, 3.4, .12), 22)], 24, 7.0); s.off = {a.name: lambda f: not c1 <= f < c2, 'brutus': lambda f: f >= c1}


# ------------------------------------------------------------------ 6
YL, YR = 1.74, 3.68                                                                # the two on their feet again, a lane between them


@shot('hospital', 96)
def passa(s):
    """'Emergency!' Both jump to their feet, cured, thumbs up: here I am! She runs straight between them."""
    n = s.n; begin(s); J0, J1 = 10, 25; arr = 70; hit = 58
    def champ(d_, q):
        def sp(b, f):
            k = W(f, J0 - 1 + d_, J1 + d_); t = W(f, J1 + 1 + d_, J1 + 9 + d_); g = W(f, hit - 2, hit + 10); sg = -q; th = ('spine_02', (sg * (b.TW / 2 + .06), b.f - b.AL * .62, b.top - .02 + .015 * math.sin(f * .7))); F = {sd: dict(p=('spine_02', (s_ * b.TW * .20, b.f - .06, b.L + b.TH * .80)), pole=(s_, .5, -.2), thumb=(0, 0, 1)) for sd, s_ in (('l', 1), ('r', -1))}; R = rest(b); sd = 'l' if sg > 0 else 'r'; T_ = dict(R); T_[sd] = dict(p=th, pole=(sg, .3, -.5), thumb=UP, hand=(0, -1, .05), shape='thumb')
            A = blend(blend(blend(F, R, k), T_, t), {z: dict(p=('spine_02', (w * (b.TW / 2 + .14), b.f - .16, b.L + b.TH * .22)), pole=(w, .4, -.3), thumb=UP, hand=(w * .7, -.6, .1), shape='open') for z, w in (('l', 1), ('r', -1))}, g); return dict(**A, head=(-4 * k, 0, 0), emo='shocked' if f < J0 + 2 else 'happy' if f < hit + 2 else 'shocked' if f < hit + 22 else 'angry', vis='O' if J0 - 4 < f < J1 or hit + 4 < f < hit + 20 else 'E' if J1 < f < hit else None)
        return sp
    def way(p0, y1, w1, q):                                                         # her wind turns them round
        def rt(f): r_ = up(f, J0, J1, p0, (9.0, y1), 90, 270, .42); r_['yaw'] += q * 180 * W(f, hit + 3, hit + 18); r_['roll'] = -q * 13 * W(f, hit - 10, hit - 2) * (1 - W(f, hit + 8, hit + 18)); return r_
        return rt
    a, b = body(s, 'bix', [(0, 'Idle_Loop', .4, 0, 0), (J0, 'Jump_Loop', 1, 0, 4), (J1 - 3, 'Idle_Loop', 1, 0, 6)], way((XB + .10, YB_), YL, 0, -1), champ(0, 1), [(J1 + 14, hit - 3)]); c, bc = body(s, 'ney', [(0, 'Idle_Loop', .4, 0, 0), (J0, 'Jump_Loop', 1, 0, 4), (J1 - 3, 'Idle_Loop', 1, 0, 6)], way((XN + .06, YN), YR, 0, 1), champ(1, -1), [(J1 + 15, hit - 3)]); eater(s, lambda b_, f, d: dict(d, look=(0, .3)) if f > hit else d)
    def sn(b_, f): k = W(f, arr - 8, arr + 2); return dict(r=dict(p=('spine_02', (-b_.TW * .33, b_.f - .36 - .05 * math.sin(f * .9), b_.L + b_.TH * .62)), pole=(-.4, .6, -1), thumb=UP), l=dict(mix=(('spine_02', (b_.TW * .33, b_.f - .34 + .08 * math.sin(f * .9), b_.L + b_.TH * .55)), ('spine_02', (.22, b_.f - .42, b_.L + b_.TH * .30)), k), pole=(.4, .6, -1), thumb=UP, shape='open'), head=(20 * k, 0, 0), emo='panic', vis='O' if f < arr else 'A')
    d, bd = nurse(s, [(0, 'Jog_Fwd_Loop', 1.15, 0, 0), (arr - 6, 'Idle_Loop', 1, 0, 10)], lambda f: dict(x=9.78, y=2.712, yaw=90 + 12 * W(f, arr - 4, arr + 6)), sn, walk=arr + 6)
    [fx.dust(s.at(9.0, y, .01), J1, .3, col=0xdfe8ee, seed=int(y * 9)) for y in (YL, YR)]; cuts(s, [(0, (4.85, 2.20, 1.72), (8.95, 2.80, .70), (5.20, 2.20, 1.55), (9.15, 2.76, .92), (9.0, 2.7, .9), 17)], 17, 8.0); s.off = {d.name: lambda f: True}


# ------------------------------------------------------------------ 7
@shot('hospital', 118)
def descobre(s):
    """She points. He looks down. He looks up. Oh."""
    n = s.n; begin(s); dn, up_, wob = 30, 62, 80
    def sn(b, f): j = .03 * math.sin(f * .9) * (f < 40); return dict(r=dict(p=('spine_02', (-b.TW * .5 - .10, b.f - .20, b.L + b.TH * .62)), pole=(-1, .4, -.4), thumb=UP), l=dict(p=('spine_02', (.42, b.f - .40 + j, b.L + b.TH * .42)), pole=(1, .2, -.4), thumb=(-.3, 0, 1), hand=(.35, -.8, -.55), shape='point'), head=(-14 + 30 * W(f, 6, 12) * (1 - W(f, 40, 48)), 0, 0), emo='shocked', vis='AEO'[int(f) // 4 % 3] if f < 34 else None)
    a, b = nurse(s, [(0, 'Idle_Loop', 1, 0, 0)], lambda f: dict(x=9.72, y=2.02, yaw=120), sn, lock=[(1, n)])
    def sb(b_, f, d):
        k = W(f, 18, 26); D = W(f, dn, dn + 8) * (1 - W(f, up_, up_ + 9)); S_ = W(f, wob, wob + 10); A = blend(dict(r=d['r'], l=d['l']), dict(r=dict(p=b_.front(-.60, .20, .16), pole=(-.6, .4, -1), thumb=UP, shape='open'), l=dict(p=b_.front(.42, .30, .20), pole=(.35, .5, -1))), k); return dict(**A, head=(40 * D - 12 * S_, -16 * D + 10 * S_ * math.sin(f * .3), 8 * S_ * math.sin(f * .3 + 1)), spine=(12 * D - 6 * S_, 0), emo='happy' if f < 28 else 'neutral' if f < dn + 14 else 'shocked' if f < wob else 'sad', blink=0.0, vis=d['vis'] if f < 20 else 'O' if f > dn + 14 else 'M', look=(-.3, .8) if D > .5 else None)
    c, bc = eater(s, sb, route=lambda f: dict(x=BX, y=BY, yaw=BYAW, roll=2.2 * W(f, wob, n) * math.sin((f - wob) * .28))); pale(c, (0, 0), (up_ + 2, 0), (wob + 6, 1))
    # the colour leaves his face: a cold light grows on it
    L = bpy.data.lights.new('pale', 'SPOT'); L.color = (.72, .86, 1.0); L.spot_size = .55; L.spot_blend = .8; L.shadow_soft_size = .3; o = bpy.data.objects.new('pale', L); s.sc.collection.objects.link(o); o.location = s.at(9.4, 3.0, 2.3); o.rotation_euler = (s.at(BX - .3, BY, 2.0) - o.location).to_track_quat('-Z', 'Y').to_euler()
    for f, e in ((0, 0), (up_ - 4, 0), (wob, 160), (n, 200)): L.energy = e; L.keyframe_insert('energy', frame=f)
    cuts(s, [(0, (7.85, 3.72, 1.12), (11.05, 2.46, 1.10), (8.15, 3.62, 1.10), (11.10, 2.50, 1.10), (BX - .3, BY, 1.6), 22), (dn + 6, (10.22, 2.20, .64), (11.30, 3.35, .22), (10.40, 2.38, .54), (11.30, 3.35, .20), (11.35, 3.4, .12), 22), (up_, (9.05, 3.05, 1.72), (11.35, 2.62, 1.80), (9.45, 2.98, 1.74), (11.35, 2.62, 1.84), (BX - .3, BY, 1.95), 26)], 22, 7.0); s.off = {a.name: lambda f: f >= dn, 'brutus': lambda f: dn + 6 <= f < up_}


# ------------------------------------------------------------------ 8
FALL = -88; PB, PN = (8.85, 1.66), (8.80, 3.70)                                     # the way he falls; where the shoes of the two end


def flat(f, T0, T1, PT=90.0): u = min(1, max(0, (f - T0) / (T1 - T0))); return PT * u ** 2.3 - 3.5 * math.sin(math.pi * min(1, max(0, (f - T1) / 8)))


def slab(s, ph, spec):
    """Brutus as a falling wardrobe: the shoes stay, he comes down flat between the two, the arms on top of them."""
    BL = cast.CAST['brutus']['dims'][0]
    a, b = body(s, 'brutus', [(0, 'Idle_Loop', .2, 0, 0)], lambda f: dict(x=BX + BL * math.sin(rad(ph(f))) * math.sin(rad(FALL)), y=BY - BL * math.sin(rad(ph(f))) * math.cos(rad(FALL)), yaw=BYAW + (FALL - BYAW) * W(f, 14, 26), pitch=ph(f), prone=W(ph(f), 70, 88), roll=2.2 * math.sin(f * .28) * (1 - W(f, 16, 24)) if ph(f) < 89 else 0), spec, hook=bagged); return a, b


def dropped(s, a, T0, spot=(8.56, 2.66)):
    """The bag of crisps leaves his hand and lands on the floor in front of his nose (T0 None: it lies there)."""
    o = next(q for q in a.children_recursive if 'chips' in q.name); s.sc.frame_set(T0 or 0); rig.up(); M = {f: None for f in range(0, (T0 or 0) + 1)}
    for f in M: s.sc.frame_set(f); rig.up(); M[f] = o.matrix_world.copy()
    q0 = M[T0 or 0].to_quaternion(); sc_ = M[T0 or 0].to_scale(); q1 = (Matrix.Rotation(rad(28), 4, 'Z') @ Matrix.Rotation(rad(90), 4, 'X')).to_quaternion(); V = [Vector([v.co[i] * sc_[i] for i in range(3)]) for v in o.data.vertices]; low = min((q1 @ v).z for v in V); p1 = s.at(*spot, 0); p1.z = s.fz + .003 - low; p0 = M[T0 or 0].translation.copy(); K = 19; w = o.matrix_world.copy(); o.parent = None; o.matrix_world = w
    def at(f):
        if T0 is not None and f <= T0: return M[f]
        k = 1.0 if T0 is None else min(1, (f - T0) / K); p = p0.lerp(p1, k); p.z += .55 * 4 * k * (1 - k); return Matrix.Translation(p) @ q0.slerp(q1, k).to_matrix().to_4x4() @ Matrix.Diagonal((*sc_, 1))
    s.moving.append(o.name); return move(o, s.n, at)


def over(b, k):
    """Arms forward and out, as they come down over two backs."""
    return {sd: dict(p=('spine_02', (sg * (b.TW / 2 + (.38 - .09 * (1 - k) if sg > 0 else .50)), .45 - .26 * k, b.top + b.AL * .60)), pole=(sg * .5, 1, .1), thumb=(-sg, 0, .3), hand=(sg * .25, 0, 1), shape='open') for sd, sg in (('l', 1), ('r', -1))}


def victim(s, key, p, sg, T1, flee=True):
    """Looks up, turns, dives... not far enough."""
    def rt(f):
        if not flee: return dict(x=p[0], y=p[1], yaw=270, pitch=90, prone=1.0)
        w = W(f, 17, 27); k = min(1, max(0, (f - 27) / (T1 - 29))) ** 1.4; L_ = cast.CAST[key]['dims'][0]; return dict(x=p[0] + .10 - .30 * W(f, 24, T1 - 2) - (L_ - .20) * k + .20, y=p[1] - sg * .17 * math.sin(math.pi * min(1, max(0, (f - 12) / (T1 - 12)))), yaw=90 + sg * 180 * w, pitch=90 * k, prone=W(k, .8, 1), air=.10 * math.sin(math.pi * min(1, max(0, (f - 17) / 10))) + .16 * math.sin(math.pi * min(1, max(0, (f - 27) / (T1 - 29)))))
    def sp(b_, f):
        if not flee: f = 200
        lk = W(f, 4, 12) * (1 - W(f, 18, 24)); d = W(f, 30, T1 - 3); w = .05 * math.sin(f * .8) * (f > T1 + 6); q = {sd: dict(p=('spine_02', (z * (b_.TW / 2 + .02), b_.f - .10, b_.L + b_.TH * .20)), pole=(z, .4, -.3), thumb=UP, shape='open') for sd, z in (('l', 1), ('r', -1))}; h = {sd: dict(p=('spine_02', (z * (b_.TW / 2 + b_.AL * .06), .04 - .06, b_.top + b_.AL * .80)), pole=(z, .3, .1), thumb=(-z, 0, .1), hand=(z * .1, -.15, 1), shape='open') for sd, z in (('l', 1), ('r', -1))}
        return dict(**blend(q, h, d), head=(-30 * lk - 40 * W(f, T1 - 2, T1 + 6), 0, 0), spine=(-6 * lk - 10 * W(f, T1 - 2, T1 + 6), 0), emo='angry' if f < 6 else 'panic' if f < T1 + 16 else 'sad', vis='O' if 6 < f < T1 + 8 else ('A' if f % 14 < 9 else 'O') if f < T1 + 40 else None)
    return body(s, key, [(0, 'Idle_Loop', .6, 0, 0)] + ([(18, 'Jump_Loop', 1, 0, 4), (T1 - 4, 'Idle_Loop', .3, 0, 6)] if flee else []), rt, sp)


def tipped(s, T0):
    """The dumbbell tips over onto both heads when the foot leaves it (T0 None: long ago)."""
    o = s.heavy; M0 = o.matrix_world.copy(); ax = M0.to_3x3() @ Vector((1, 0, 0))
    def at(f): k = 1.0 if T0 is None else min(1, max(0, (f - T0) / 7)) ** 2; M = Matrix.Translation(M0.translation) @ Matrix.Rotation(-math.asin(.101 / (HL - HT)) * k, 4, ax) @ Matrix.Translation(-M0.translation) @ M0; lo = min((M @ v.co).z for v in o.data.vertices); return Matrix.Translation((0, 0, s.fz + .002 - lo)) @ M
    move(o, s.n, at)


@shot('hospital', 104)
def tomba(s):
    """Now one of them really faints, and it is the biggest one. The shadow grows. They run. Not far enough. One picture, no cut."""
    n = s.n; begin(s); T0, T1 = 16, 42; ph = lambda f: flat(f, T0, T1)
    def sb(b, f): k = W(f, T0 + 2, T1 - 6); q = W(f, T1, T1 + 6); return dict(**blend(dict(r=dict(p=b.front(-.60, .20, .16), pole=(-.6, .4, -1), thumb=UP, shape='open'), l=dict(p=b.front(.42, .30, .20), pole=(.35, .5, -1))), over(b, q), k), head=(-34 * q, 0, 0), emo='sad' if f < T0 + 6 else 'tired', blink=1.0 if f > T0 + 6 else 0.0, vis='O')
    a, b = slab(s, ph, sb); pale(a, (0, 1)); flatshoe(s, a, T0); dropped(s, a, T0 + 5); c, bd = victim(s, 'bix', PB, -1, T1); d, be = victim(s, 'ney', PN, 1, T1); tipped(s, T0 + 6)
    fx.dust(s.at(9.6, 2.4, .02), T1, 1.3, col=0xdfe8ee); fx.scatter(s.at(9.3, 3.0, .7), T1 - 2, n, 'chip', (0xf2c14e, 0xe9a93a, 0xffd97a), 34, .045, speed=1.5, up=2.6, floor=s.fz, seed=9)
    cuts(s, [(0, (4.70, 2.70, 1.36), (9.6, 2.68, 1.02), (4.95, 2.70, 1.62), (9.0, 2.68, .40), (9.0, 2.6, .8), 14)], 14, 8.0); shake(s, (T1, .06, 22)); s.off = {}; s.checks += [lambda s: epi_gap(s, c, a, T1 + 2, n), lambda s: epi_gap(s, d, a, T1 + 2, n)]


def epi_gap(s, a, b, f0, f1, bones=('thigh', 'calf', 'foot')):
    """Free air between the body of one and the legs of the other, in mm."""
    from mathutils.bvhtree import BVHTree
    best = (9, 0, '', '')
    for f in range(f0, f1 + 1, 6):
        s.sc.frame_set(f); rig.up(); dg = bpy.context.evaluated_depsgraph_get(); G = lambda q, ok: [(o, [o.matrix_world @ v.co for v in o.data.vertices]) for o in q.children if o.type == 'MESH' and not o.hide_render and ok(o)]; A, B = G(a, lambda o: True), [(o, BVHTree.FromPolygons(V, [list(p.vertices) for p in o.data.polygons])) for o, V in G(b, lambda o: o.parent_bone.startswith(bones)) if len(o.data.polygons)]
        for oa, V in A:
            for v in V[::max(1, len(V) // 50)]:
                for ob, T in B:
                    h = T.find_nearest(v, best[0])
                    if h[0] is not None and h[3] < best[0]: best = (h[3], f, oa.name, ob.name)
    return ('air', a.name, 'to the legs of', b.name, round(best[0] * 1000), 'mm at', *best[1:])


# ------------------------------------------------------------------ 9
@shot('hospital', 118)
def cadeira(s):
    """She brings the only wheelchair, parks it at his nose: the place is his. And the street doors open again."""
    n = s.n; ar, c1 = 44, 94; PK = (7.62, 2.52, 90); D = .84
    a, b, M = s.actor('r09', (PK[0] - D, PK[1]), 90); plan = rig.entrance(a, s.clips, 0, n, s.at(5.35, 3.45).xy, s.at(PK[0] - D, PK[1]).xy, 90 + s.rz, ar, speed=.062); plan['floor'] = s.fz
    import city.rooms as rooms
    P = {f: plan['path'](f) for f in range(0, n + 1)}
    def wc(f): x, y, w = P[f]; w -= s.rz; q = rooms.local(s.place, Vector((x, y, 0))); return q.x + D * math.sin(rad(w)), q.y - D * math.cos(rad(w)), w
    begin(s, wc); tipped(s, None); hd = lambda sg: dict(p=(None, (sg * .37, -(D - .37) - .02, 1.0 + .02)), pole=(sg, .3, -.5), thumb=(-sg, -.2, .1), hand=(0, -.95, -.15)); L0 = ar + 8
    one = dict(p=('spine_02', (b.TW / 2 + .10, b.f - .26, b.top + .16)), pole=(1, .3, -.6), thumb=(-1, 0, .2), hand=(0, -.10, 1))
    s.scene.actor(a, plan=plan, right=[(0, hd(-1)), (n, hd(-1))], left=[(0, hd(1)), (L0, hd(1)), (L0 + 10, one)], fingers_r=[(0, 'fist')], fingers_l=[(0, 'fist'), (L0 + 2, 'fist'), (L0 + 7, 'point')], bend=[(0, 10, 0, 0), (ar, 10, 0, 0), (L0 + 8, 2, 0, 0)], gaze=[(0, lambda f: s.at(9.3, 2.5, .3)), (L0 + 8, lambda f: s.at(6.0, .6, 1.4))], mood=[(0, 'neutral'), (L0 + 6, 'happy')], extra=lambda f, b_: dict(vis='AEOM'[f // 4 % 4]) if L0 + 8 < f < c1 - 6 else None); s.scene.bake()
    def sb(b_, f): return dict(**over(b_, 1), head=(-34, 0, 0), emo='tired', blink=1.0 if f < 70 else 0.0, vis='O' if f < 70 else 'E')
    e, be = slab(s, lambda f: 90.0, sb); pale(e, (0, 1)); dropped(s, e, None); victim(s, 'bix', PB, -1, 42, False); victim(s, 'ney', PN, 1, 42, False); doors(s, lambda f: -W(f, c1 + 2, c1 + 14))
    cuts(s, [(0, (12.45, 1.10, 2.05), (7.9, 2.62, .78), (12.15, 1.20, 1.95), (7.7, 2.60, .84), (7.0, 2.5, 1.2), 19), (c1, (9.75, 3.75, 2.35), (9.0, .25, .98), (9.65, 3.55, 2.25), (9.0, .25, .94), (9.0, .4, 1), 20)], 19, 8.0); s.off = {q.name: (lambda f: f >= c1) for q in s.who}


if __name__ == '__main__': epi.main('ep05')
