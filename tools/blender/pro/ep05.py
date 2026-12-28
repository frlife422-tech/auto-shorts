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
HR, HL, HT = .29, 1.08, .27                                                        # dumbbell: hex radius, length, head thickness


# ------------------------------------------------------------------ shared pieces
def rooms_local(s, o):
    from city import rooms
    return rooms.local(s.place, o.matrix_world.translation)


def clear(s):
    """The wet-floor sign stands where the camera needs to be: it waits by the far wall today."""
    for o in list(s.static):
        if o.name.startswith(('hospital_wet', 'hospital_stepstool', 'hospital_step')) and rooms_local(s, o).y < 5: o.matrix_world = Matrix.Translation(s.at(2.2, 7.2) - s.at(6.42, 3.62)) @ o.matrix_world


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
    foot = Vector((-.47, -.302, 0)); M = Matrix.Translation(s.at(BX, BY)) @ Matrix.Rotation(rad(BYAW + s.rz), 4, 'Z'); fi = rad(-32)                    # out and forward from the right shoe
    tilt = math.asin(.101 / (HL - HT)); h = HR * math.cos(rad(30)); up = Vector((0, 0, 1)); d = Vector((math.sin(fi), -math.cos(fi), 0)); c0 = foot + d * (HL / 2 - .115 + .02) + Vector((-.02, 0, 0))
    R = Matrix.Rotation(fi, 4, 'Z') @ Matrix.Rotation(tilt, 4, 'X') @ Matrix.Rotation(rad(30), 4, 'Y'); o.matrix_world = M @ Matrix.Translation(c0 + Vector((0, 0, h + .0505 + .012))) @ R; rig.up()
    V = [o.matrix_world @ v.co for v in o.data.vertices]; o.location.z -= min(v.z for v in V) - s.fz - .002; rig.up(); o['prop'] = 1; [t.__setitem__('prop', 1) for t in P[1:]]; s.moving.append(o.name); s.heavy = o; return o


def throb(s, a, b, f0, f1):
    """The toes glow, on the beat."""
    m = surf(0xff3b30, .5, emit=3.0, alpha=.55); o = kit.Batch('throb'); o.torus((0, 0, 0), .26, .012, m, 40, 8); o = o.done(coll='fx'); p = s.at(BX, BY) + (Matrix.Rotation(rad(BYAW + s.rz), 3, 'Z') @ Vector((-.47, -.16, .012)))
    def at(f):
        if not f0 <= f <= f1: return None
        k = ((f - f0) % 14) / 14; return Matrix.Translation(p) @ Matrix.Diagonal((.7 + .9 * k, .7 + .9 * k, 1 - .9 * k, 1))
    move(o, s.n, at)


def doors(s, k):
    """The street doors, open (1) or shut (0): one value, or a function of the frame."""
    from city import inside
    for q in 'LR':
        o = bpy.data.objects[f'JOINT_hospital_entry_{q}']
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


def eater(s, spec=None, route=None, lock=None, clip=('Idle_Loop', .55)):
    """Brutus with his snack: a crisp out of the bag, into the mouth, chew. Nothing in the world is wrong."""
    per = 44
    def eat(b, f, ph=0):
        t = (f + ph) % per; k = lerp([(0, 0), (8, 0), (17, 1), (21, 1), (30, 0), (per, 0)], t); dig = .03 * math.sin(t * 1.2) * (t < 8 or t > 34)
        return dict(l=dict(p=b.front(.42, .30, .20), pole=(.35, .5, -1)), r=dict(mix=(b.front(.30, .62 + dig, .24 + .22 * math.sin(math.pi * k)), b.face(-.02, .02, .02), k), pole=(-.9, .1, -.7), thumb=(.4, -.3, .7), hand=(.55, -.35, -.25 + .9 * k), shape='relax'), head=(6 * (1 - k) - 2 * k, 0, 0), vis=('E' if k > .75 else ('M', 'A', 'M', 'E')[int(t) // 3 % 4] if t > 21 else None), emo='happy', blink=1.0 if 100 < f < 103 else 0.0)
    def sp(b, f): d = eat(b, f); return spec(b, f, d) if spec else d
    a, b = body(s, 'brutus', [(0, *clip, 0, 0)], route or (lambda f: dict(x=BX, y=BY, yaw=BYAW)), sp, [lock or (1, s.n)], hold=('chips_no',), hook=bagged); return a, b


def lie(f, k): return 90 * k                                                      # on his back


def nurse(s, seq, route, spec, **k): return body(s, 'r09', seq, route, spec, hold=('coffee',), **k)


def out(s, a, o, step=8):
    """Share of frames of a cut in which the dumbbell is in the picture (0..1 box, in front of the lens)."""
    F = [f for f in range(0, s.n, step)]; ok = []
    for f in F: x0, x1, y0, y1, z = epi.frame_of(s, o, f); vis = max(0, min(x1, 1) - max(x0, 0)) * max(0, min(y1, 1) - max(y0, 0)) / max(1e-6, (x1 - x0) * (y1 - y0)); ok.append((f, round(vis, 2), round(100 * (min(x1, 1) - max(x0, 0)) * (min(y1, 1) - max(y0, 0)), 1) if vis > 0 else 0, round((x0 + x1) / 2, 2), round((y0 + y1) / 2, 2)))
    return ok


def begin(s): clear(s); o = heavy(s); s.off = {}; s.checks = [lambda q: ('dumbbell (frame, share in picture, % of picture, x, y):', out(q, None, o, 10))]; return o


CAM = ((4.75, 4.12, 1.62), (9.0, 2.62, .72))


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


XB, YB_, XN, YN = 9.02, 2.98, 8.98, 1.98                                           # where Bix and Ney stand for the championship


# ------------------------------------------------------------------ 2
@shot('hospital', 138)
def vaga(s):
    """One finger: there is room for one. Bix shows the tragedy in his own finger; Ney has never been so ill."""
    n = s.n; begin(s); c1, c2 = 46, 74; stadium = None
    def sn(b, f):
        u = W(f, 16, 24); return dict(l=dict(mix=(rig.rest_arm(b, 1), ('spine_02', (b.TW / 2 + .10, b.f - .26, b.top + .16)), u), pole=(1, .3, -.6), thumb=(-1, 0, .2), hand=(0, -.10, 1) if u > .4 else None, shape='point'), r=dict(p=b.front(-.42, .66, .15), pole=(-.9, .15, -.8), thumb=UP), head=(12 * (1 - W(f, 12, 18)), 0, 6 * u), emo='tired' if f < 14 else 'suspicious', vis='AEOM'[int(f) // 4 % 4] if 18 < f < 34 else None)
    a, b = nurse(s, [(0, 'Idle_Loop', .7, 0, 0)], lambda f: dict(x=9.45, y=5.78, yaw=4), sn, lock=[(1, n)]); doors(s, 1)
    def sb(b_, f): j = .012 * math.sin(f * 1.7); A = show(b_); A['r']['p'] = ('spine_02', (-.10 + j, b_.f - .34, b_.top + .08)); return dict(**A, emo='sad' if f < c2 + 20 else 'panic', head=(4 - 16 * W(f, c2 + 16, c2 + 26), 0, 7 * math.sin(f * .4) * W(f, c2, c2 + 10)), vis=('A' if f % 14 < 9 else 'O') if f > c1 + 6 else None)
    c, bc = body(s, 'bix', [(0, 'Idle_Loop', 1.2, 0, 0)], lambda f: dict(x=XB, y=YB_, yaw=238), sb, [(1, n)])
    sp = kit.Batch('splinter'); sp.bar((0, 0, 0), (.010, -.012, .052), .0055, surf(0x8a5a2b, .7), 6); sp = sp.done(coll='fx'); tip = epi.boneat(c, 'x_f01_r', 60); T = c.matrix_world @ rig.frame(c, 'x_f01_r'); d = (T.to_3x3() @ (c.data.bones['x_f01_r'].tail_local - c.data.bones['x_f01_r'].head_local)).normalized(); s.tip = epi.boneat(c, 'x_f01_r', 60, tuple(c.data.bones['x_f01_r'].tail_local)); cam = s.at(6.9, 4.0, 1.25); v = (cam - s.tip).normalized(); epi.put(sp, c, 'x_f01_r', (c.matrix_world @ rig.frame(c, 'x_f01_r')).inverted() @ Matrix.Translation(s.tip + v * .022 - d * .02))
    def ny(b_, f):
        k = W(f, c2 + 18, c2 + 28); j = .02 * math.sin(f * .8) * k; A = blend(rest(b_, .16), dict(l=dict(p=('Head', (b_.hx * .62, b_.fy - .17, b_.chin + b_.HH * .84 + j)), pole=(1, -.35, -.25), thumb=(0, .2, 1), hand=(-.9, -.2, .1), shape='flat'), r=dict(p=('spine_02', (-.02, b_.f - .13, b_.L + b_.TH * .52)), pole=(-.25, .1, -1), thumb=UP, hand=(.9, -.1, .2), shape='flat')), k); return dict(**A, head=(10 * (1 - k) - 18 * k, 30 * (1 - W(f, c2 + 12, c2 + 18)) * 1, 10 * k * math.sin(f * .35)), spine=(-10 * k, 0), emo='suspicious' if f < c2 + 14 else 'sad', vis='A' if f > c2 + 24 and f % 16 < 10 else None)
    d_, bd = body(s, 'ney', [(0, 'Idle_Loop', 1, 0, 0)], lambda f: dict(x=XN, y=YN, yaw=262), ny, [(1, n)]); eater(s); t = s.tip
    import city.rooms as rooms
    q = rooms.local(s.place, t); cuts(s, [(0, (9.95, 2.85, 1.42), (9.50, 5.3, 1.34), (9.80, 3.25, 1.42), (9.52, 5.3, 1.37), (9.45, 5.5, 1.4), 24), (c1, (q.x - .62, q.y + .30, q.z + .10), (q.x, q.y, q.z - .03), (q.x - .48, q.y + .24, q.z + .08), (q.x, q.y, q.z - .02), tuple(q), 35), (c2, (4.95, 4.2, 1.60), (8.75, 2.50, .80), (5.35, 4.02, 1.52), (8.75, 2.50, .82), (XB, 2.5, 1), 19)], 19, 8.0); s.off = {a.name: lambda f: f >= c1, c.name: lambda f: f < c2, d_.name: lambda f: f < c2, 'brutus': lambda f: f < c2}


# ------------------------------------------------------------------ 3
@shot('hospital', 134)
def desmaio(s):
    """Bix faints. Ney looks, and faints better: two turns on one foot, the back of the hand to the brow, and down."""
    n = s.n; begin(s); doors(s, 1); T0, T1 = 14, 28; P0, P1, F1 = 52, 78, 94
    def rb(f): k = min(1, max(0, (f - T0) / (T1 - T0))) ** 2; bo = .07 * math.sin(math.pi * min(1, max(0, (f - T1) / 8))); return dict(x=XB + .10 * k, y=YB_, yaw=238 + (90 - 238 + 360 - 360) * 0 - 148 * W(f, 4, T0 + 6), pitch=-90 * k, air=bo)
    def sb(b, f): k = W(f, T0 + 4, T1 + 2); A = blend(show(b), dict(r=limp(b, -1), l=limp(b, 1)), k); pk = W(f, 100, 106); return dict(**A, head=(-14 * (1 - k), -58 * pk * 1, 0), emo='panic' if f < T1 else ('tired' if f < 102 else 'suspicious'), blink=1.0 if T1 < f < 102 else 0.0, vis='O' if f < T1 else None)
    a, b = body(s, 'bix', [(0, 'Idle_Loop', 1, 0, 0)], rb, sb, [(1, 4)])
    def rn(f): u = W(f, P0, P1); k = min(1, max(0, (f - P1) / (F1 - P1))) ** 1.8; bo = .06 * math.sin(math.pi * min(1, max(0, (f - F1) / 9))); return dict(x=XN + .06 * k, y=YN, yaw=262 + 548 * u, pitch=-90 * k, air=bo + .10 * math.sin(math.pi * min(1, max(0, (f - P1 + 2) / 10))))
    def ns(b_, f):
        look = W(f, T0, T0 + 10) * (1 - W(f, 44, 50)); u = W(f, 44, 54); k = W(f, F1 - 8, F1 + 2); A = blend(blend(rest(b_), dict(r=dict(p=('Head', (-b_.hx * .62, b_.fy - .17, b_.chin + b_.HH * .84)), pole=(-1, -.35, -.1), thumb=(0, .2, 1), hand=(.9, -.2, .1), shape='flat'), l=dict(p=('spine_02', (b_.TW / 2 + b_.AL * .55, -.10, b_.top + b_.AL * .40)), pole=(1, .4, -.2), thumb=UP, hand=(.7, -.2, .6), shape='open')), u), dict(r=limp(b_, -1), l=limp(b_, 1)), k); return dict(**A, head=(18 * look - 16 * u * (1 - k), 52 * look, 0), spine=(-12 * u * (1 - k), 0), emo='suspicious' if f < 34 else 'smug' if f < 48 else 'sad' if f < F1 else 'tired', blink=1.0 if f > F1 else 0.0, vis='O' if 54 < f < F1 else None)
    c, bc = body(s, 'ney', [(0, 'Idle_Loop', 1, 0, 0)], rn, ns, [(1, P0 - 2)]); eater(s, lambda b_, f, d: dict(d, look=(.4, .4)) if 26 < f < 60 or f > 96 else d)
    fx.dust(s.at(XB + .1, YB_, .01), T1, .45, col=0xdfe8ee); fx.dust(s.at(XN + .1, YN, .01), F1, .6, col=0xdfe8ee, seed=8); s.off = {a.name: lambda f: f > 6, c.name: lambda f: f > 44}
    cuts(s, [(0, (4.75, 4.22, 1.70), (8.70, 2.46, .80), (5.05, 4.12, 1.66), (8.72, 2.40, .74), (XB, 2.5, .9), 19)], 19, 8.0); shake(s, (T1, .012, 8), (F1, .022, 10))


# ------------------------------------------------------------------ 4
@shot('hospital', 140)
def rolam(s):
    """One rolls, the other rolls farther. Then each opens an eye to see who is winning."""
    n = s.n; begin(s); doors(s, 1); c1 = 92
    yb = lambda f: YB_ + lerp([(0, 0), (4, 0), (20, .62), (25, .62), (44, 0), (n, 0)], f)
    yn = lambda f: YN + lerp([(0, 0), (30, 0), (54, -1.35), (59, -1.35), (86, 0), (n, 0)], f)
    F = lambda b, sg: dict(p=('spine_02', (sg * b.TW * .20, b.f - .06, b.L + b.TH * .80)), pole=(sg, .5, -.2), thumb=(0, 0, 1))
    def sb(b, f): q = W(f, 100, 107); roll_ = 2 < f < 46; return dict(r=F(b, -1), l=F(b, 1), head=(0, -62 * q, 0), emo='panic' if roll_ else 'suspicious' if (48 < f < 58 or f > 104) else 'tired', blink=1.0 if 60 < f < 104 else 0.0, vis='A' if roll_ and f % 10 < 7 else None)
    a, b = body(s, 'bix', [(0, 'Idle_Loop', .4, 0, 0)], lambda f: dict(x=XB + .10, y=yb(f), yaw=90, pitch=-90, spin=360 * (yb(f) - yb(n)) / .62), sb)
    def sn(b, f): q = W(f, 108, 115); roll_ = 30 < f < 84; return dict(r=F(b, -1), l=F(b, 1), head=(0, 62 * q, 0), emo='panic' if roll_ else 'suspicious' if f > 112 else 'tired', blink=1.0 if f < 28 or 86 < f < 112 else 0.0, vis='A' if roll_ and f % 12 < 8 else None)
    c, bc = body(s, 'ney', [(0, 'Idle_Loop', .4, 0, 0)], lambda f: dict(x=XN + .06, y=yn(f), yaw=90, pitch=-90, spin=360 * (yn(f) - yn(n)) / 1.35), sn); eater(s, lambda b_, f, d: dict(d, look=(.3, .5)))
    [fx.dust(s.at(XN + .06, yn(f), .01), f, .25, col=0xdfe8ee, seed=f) for f in (38, 50, 66, 78)]; s.off = {'brutus': lambda f: f >= c1}
    cuts(s, [(0, (4.75, 4.25, 2.05), (8.45, 2.35, .42), (4.95, 4.2, 1.95), (8.45, 2.30, .40), (8.5, 2.5, .4), 18), (c1, (9.38, 2.49, 2.60), (8.42, 2.49, .45), (9.28, 2.49, 2.45), (8.42, 2.49, .45), (8.3, 2.5, .5), 18)], 18, 8.0)


# ------------------------------------------------------------------ 5
@shot('hospital', 128)
def olha(s):
    """Brutus only came along. The nurse's eyes travel: the two on the floor, up, down... and stop."""
    n = s.n; begin(s); c1, c2 = 42, 92; eater(s, lambda b, f, d: d)
    def sn(b, f): a = W(f, 60, 66); z = W(f, 72, 77); return dict(r=dict(p=b.front(-.42, .66, .15), pole=(-.9, .15, -.8), thumb=UP), l=dict(mix=(rig.rest_arm(b, 1), ('Head', (b.hx * .30, b.fy - .13, b.chin + b.HH * .12)), z), pole=(1, .2, -.6), thumb=(-.3, 0, 1), hand=(-.6, 0, .8) if z > .4 else None, shape='open'), head=(16 - 4 * a, -20 + 48 * a, 0), spine=(8 * z, 0), emo='tired' if f < 70 else 'shocked', vis='O' if f > 74 else None, look=(.5 * a, .5) if f < 70 else (.4, .7))
    a, b = nurse(s, [(0, 'Idle_Loop', .7, 0, 0)], lambda f: dict(x=9.45, y=5.78, yaw=4), sn, lock=[(1, n)])
    cuts(s, [(0, (7.95, 3.62, 1.02), (11.30, 2.78, 1.12), (8.20, 3.55, 1.02), (11.30, 2.78, 1.12), (BX, BY, 1.4), 24), (c1, (10.0, 3.15, 1.42), (9.48, 5.4, 1.36), (9.88, 3.70, 1.44), (9.48, 5.4, 1.40), (9.45, 5.5, 1.5), 26), (c2, (10.22, 2.22, .66), (11.16, 3.02, .20), (10.36, 2.34, .56), (11.16, 3.02, .19), (11.2, 3.0, .12), 18)], 24, 7.0); throb(s, None, None, c2, n); s.off = {a.name: lambda f: not c1 <= f < c2, 'brutus': lambda f: f >= c1}


# ------------------------------------------------------------------ 6
@shot('hospital', 86)
def passa(s):
    """Here she comes, running, for both of them... and straight past both of them."""
    n = s.n; begin(s); arr = 58; hit = 30
    reach = lambda b, f: {sd: dict(p=('spine_02', (sg * b.TW * .42, b.f - b.AL * .74, b.top + .10 + .03 * math.sin(f * .8 + sg))), pole=(sg, .3, -.3), thumb=UP, hand=(0, -1, .35), shape='open') for sd, sg in (('l', 1), ('r', -1))}
    def champ(d_, tn):
        def sp(b, f): g = W(f, hit - 6 + d_, hit + 6 + d_); k = W(f, hit + 12 + d_, hit + 22 + d_); A = blend(reach(b, f), {sd: dict(p=('spine_02', (q * (b.TW / 2 + .12), b.f - .20, b.L + b.TH * .20)), pole=(q, .4, -.3), thumb=UP, hand=(q * .7, -.6, .1), shape='open') for sd, q in (('l', 1), ('r', -1))}, k); return dict(**A, head=(-6, (38 - 92 * g) * tn, 0), spine=(0, (8 - 22 * g) * tn), emo='happy' if f < hit + d_ else 'shocked' if f < hit + 26 + d_ else 'angry', vis='A' if f < hit - 6 else 'O' if hit + 2 < f < hit + 20 else None)
        return sp
    a, b = body(s, 'bix', [(0, 'Idle_Loop', .6, 0, 0)], lambda f: dict(x=9.22, y=1.80, yaw=186, kneel=1.0), champ(4, 1)); c, bc = body(s, 'ney', [(0, 'Idle_Loop', .6, 0, 0)], lambda f: dict(x=8.36, y=1.78, yaw=186, kneel=1.0), champ(0, 1)); eater(s, lambda b_, f, d: dict(d, look=(0, .3)) if f > hit else d)
    def sn(b_, f): k = W(f, arr - 10, arr); return dict(r=dict(p=('spine_02', (-b_.TW * .5 - .12, b_.f - .34 - .05 * math.sin(f * .9), b_.L + b_.TH * .62)), pole=(-1, .4, -.4), thumb=UP), l=dict(mix=(('spine_02', (b_.TW * .5 + .10, b_.f - .30 + .10 * math.sin(f * .9), b_.L + b_.TH * .55)), ('spine_02', (.22, b_.f - .42, b_.L + b_.TH * .30)), k), pole=(1, .4, -.4), thumb=UP, shape='open'), head=(20 * k, 0, 0), emo='panic', vis='O' if f < arr else 'A')
    d, bd = nurse(s, [(0, 'Jog_Fwd_Loop', 1.15, 0, 0), (arr - 6, 'Idle_Loop', 1, 0, 10)], lambda f: dict(x=9.62, y=3.02, yaw=90), sn, walk=arr + 6)
    K = [(0, (8.55, 5.05, 1.82), (8.72, 1.6, .74)), (arr - 20, (8.55, 5.05, 1.82), (8.80, 1.6, .74)), (arr + 6, (8.50, 5.0, 1.82), (9.92, 2.4, .70)), (n, (8.52, 4.96, 1.80), (9.98, 2.4, .70))]; s.camera(K, 18, lambda f: s.at(9.0, 2.0, .8), 8.0, epi.V); s.cutf = [0]; s.off = {a.name: lambda f: hit - 14 < f, c.name: lambda f: hit - 14 < f, d.name: lambda f: True}


# ------------------------------------------------------------------ 7
@shot('hospital', 118)
def descobre(s):
    """She points. He looks down. He looks up. Oh."""
    n = s.n; begin(s); dn, up_, wob = 30, 62, 80
    def sn(b, f): j = .03 * math.sin(f * .9) * (f < 40); return dict(r=dict(p=('spine_02', (-b.TW * .5 - .10, b.f - .20, b.L + b.TH * .62)), pole=(-1, .4, -.4), thumb=UP), l=dict(p=('spine_02', (.42, b.f - .40 + j, b.L + b.TH * .42)), pole=(1, .2, -.4), thumb=(-.3, 0, 1), hand=(.35, -.8, -.55), shape='point'), head=(-14 + 30 * W(f, 6, 12) * (1 - W(f, 40, 48)), 0, 0), emo='shocked', vis='AEO'[int(f) // 4 % 3] if f < 34 else None)
    a, b = nurse(s, [(0, 'Idle_Loop', 1, 0, 0)], lambda f: dict(x=9.62, y=1.62, yaw=112), sn, lock=[(1, n)])
    def sb(b_, f, d):
        k = W(f, 18, 26); D = W(f, dn, dn + 8) * (1 - W(f, up_, up_ + 9)); S_ = W(f, wob, wob + 10); A = blend(dict(r=d['r'], l=d['l']), dict(r=dict(p=b_.front(-.60, .20, .16), pole=(-.6, .4, -1), thumb=UP, shape='open'), l=dict(p=b_.front(.42, .30, .20), pole=(.35, .5, -1))), k); return dict(**A, head=(40 * D - 12 * S_, -16 * D + 10 * S_ * math.sin(f * .3), 8 * S_ * math.sin(f * .3 + 1)), spine=(12 * D - 6 * S_, 0), emo='happy' if f < 28 else 'neutral' if f < dn + 14 else 'shocked' if f < wob else 'sad', blink=0.0, vis=d['vis'] if f < 20 else 'O' if f > dn + 14 else 'M', look=(-.3, .8) if D > .5 else None)
    c, bc = eater(s, sb, route=lambda f: dict(x=BX, y=BY, yaw=BYAW, roll=2.2 * W(f, wob, n) * math.sin((f - wob) * .28))); pale(c, (0, 0), (up_ + 2, 0), (wob + 6, 1)); throb(s, None, None, dn + 4, n)
    # the colour leaves his face: a cold light grows on it
    L = bpy.data.lights.new('pale', 'SPOT'); L.color = (.72, .86, 1.0); L.spot_size = .55; L.spot_blend = .8; L.shadow_soft_size = .3; o = bpy.data.objects.new('pale', L); s.sc.collection.objects.link(o); o.location = s.at(9.4, 3.0, 2.3); o.rotation_euler = (s.at(BX - .3, BY, 2.0) - o.location).to_track_quat('-Z', 'Y').to_euler()
    for f, e in ((0, 0), (up_ - 4, 0), (wob, 160), (n, 200)): L.energy = e; L.keyframe_insert('energy', frame=f)
    cuts(s, [(0, (7.85, 3.72, 1.12), (11.05, 2.46, 1.10), (8.15, 3.62, 1.10), (11.10, 2.50, 1.10), (BX - .3, BY, 1.6), 22), (dn + 6, (10.22, 2.22, .66), (11.16, 3.02, .20), (10.36, 2.34, .56), (11.16, 3.02, .19), (11.2, 3.0, .12), 18), (up_, (9.05, 3.05, 1.72), (11.35, 2.62, 1.80), (9.45, 2.98, 1.74), (11.35, 2.62, 1.84), (BX - .3, BY, 1.95), 26)], 22, 7.0); s.off = {a.name: lambda f: f >= dn, 'brutus': lambda f: dn + 6 <= f < up_}


# ------------------------------------------------------------------ 8
@shot('hospital', 178)
def tomba(s):
    """Now one of them really faints. It is the biggest one, and there are two people underneath."""
    n = s.n; begin(s); T0, T1 = 16, 40; c1, c2 = 74, 126; PT = 67.0
    ph = lambda f: PT * min(1, max(0, (f - T0) / (T1 - T0))) ** 2.1 - 3.0 * math.sin(math.pi * min(1, max(0, (f - T1) / 9)))
    def sb(b, f):
        k = W(f, T0 + 2, T1 - 6); q = W(f, T1, T1 + 6); wide = {sd: dict(p=('spine_02', (sg * (b.TW / 2 + b.AL * .16), -.64, b.top + .30)), pole=(sg, .3, .3), thumb=(0, -1, .1), hand=(sg, 0, .15), shape='open') for sd, sg in (('l', 1), ('r', -1))}; A = blend(dict(r=dict(p=b.front(-.60, .20, .16), pole=(-.6, .4, -1), thumb=UP, shape='open'), l=dict(p=b.front(.42, .30, .20), pole=(.35, .5, -1))), wide, k); return dict(**A, head=(-26 * q, 0, 0), emo='sad' if f < T0 + 6 else 'tired', blink=1.0 if f > T0 + 6 else 0.0, vis='O')
    a, b = body(s, 'brutus', [(0, 'Idle_Loop', .2, 0, 0)], lambda f: dict(x=BX - .74 * math.sin(rad(ph(f))), y=BY, yaw=BYAW, pitch=ph(f), roll=2.2 * math.sin(f * .28) * (1 - W(f, T0, T0 + 8))), sb, hook=bagged); pale(a, (0, 1))
    def under(x, y, sg, h):
        def rt(f): k = min(1, max(0, (f - T1 + 9) / 9)) ** 1.5; return dict(x=x + .10 * k, y=y, yaw=90, pitch=-90 * k, kneel=1 - k)
        def sp(b_, f):
            k = W(f, T1 - 10, T1); lk = W(f, 8, 18); g = W(f, c1 + 14, c1 + 20) * (1 - W(f, c1 + 36, c1 + 42)); w = .05 * math.sin(f * .8) * (f > T1 + 10); up1 = {sd: dict(p=('Head', (q * (b_.hx + .20), b_.fy - .10, b_.chin + b_.HH * .75)), pole=(q, .3, -.2), thumb=(-q, 0, .2), hand=(q * .1, -.4, 1), shape='open') for sd, q in (('l', 1), ('r', -1))}; dn_ = {sd: dict(p=('spine_02', (q * (b_.TW / 2 + b_.AL * .62), .02 + w * 0, b_.top + b_.AL * .30 + w)), pole=(q, .3, .1), thumb=(0, -1, .1), hand=(q * .6, -.1, .8), shape='open') for sd, q in (('l', 1), ('r', -1))}; return dict(**blend(blend({sd: dict(p=('spine_02', (q * (b_.TW / 2 + .12), b_.f - .20, b_.L + b_.TH * .20)), pole=(q, .4, -.3), thumb=UP, shape='open') for sd, q in (('l', 1), ('r', -1))}, up1, lk), dn_, k), head=(-26 * lk * (1 - k), sg * 40 * g, 0), emo='angry' if f < 10 else 'panic' if f < T1 + 20 else 'sad', vis='O' if 10 < f < T1 else ('A' if f % 14 < 9 else 'O') if f >= T1 and not g > .5 else None)
        return rt, sp
    r1, s1 = under(9.02, 3.26, -1, 0); r2, s2 = under(9.00, 1.94, 1, 0); c, bc = body(s, 'bix', [(0, 'Idle_Loop', .6, 0, 0)], r1, s1); d, bd = body(s, 'ney', [(0, 'Idle_Loop', .6, 0, 0)], r2, s2)
    def sn(b_, f): z = W(f, T1 - 4, T1 + 4); u = W(f, c2 + 18, c2 + 26); return dict(r=dict(p=b_.front(-.42, .66, .15), pole=(-.9, .15, -.8), thumb=UP), l=dict(mix=(rig.rest_arm(b_, 1), ('spine_02', (b_.TW / 2 + .10, b_.f - .26, b_.top + .16)), u), pole=(1, .3, -.6), thumb=(-1, 0, .2), hand=(0, -.10, 1) if u > .4 else None, shape='point'), head=(-14 * (1 - z) + 18 * z * (1 - u), 0, 0), emo='shocked' if f < c2 + 8 else 'tired', vis='O' if T1 - 6 < f < T1 + 16 else 'AEOM'[int(f) // 4 % 4] if u > .5 else None)
    e, be = nurse(s, [(0, 'Idle_Loop', .8, 0, 0)], lambda f: dict(x=12.15, y=3.80, yaw=-86), sn, lock=[(1, n)])
    o = s.heavy; M0 = o.matrix_world.copy(); fl = min((M0 @ v.co).z for v in o.data.vertices)
    def fall(f):
        k = min(1, max(0, (f - T0 - 6) / 7)) ** 2; M = Matrix.Translation(M0.translation) @ (M0.to_quaternion().slerp((Matrix.Rotation(M0.to_euler().z, 4, 'Z') @ Matrix.Rotation(0, 4, 'X')).to_quaternion(), 0)).to_matrix().to_4x4(); ax = M0.to_3x3() @ Vector((1, 0, 0)); tl = math.asin(.101 / (HL - HT)) * k; M = Matrix.Translation(M0.translation) @ Matrix.Rotation(-tl, 4, ax) @ Matrix.Translation(-M0.translation) @ M0; lo = min((M @ v.co).z for v in o.data.vertices); return Matrix.Translation((0, 0, s.fz + .002 - lo)) @ M
    move(o, n, fall); fx.dust(s.at(9.7, 2.6, .02), T1, 1.3, col=0xdfe8ee); fx.scatter(s.at(10.1, 3.6, .9), T1 - 2, n, 'chip', (0xf2c14e, 0xe9a93a, 0xffd97a), 34, .045, speed=1.5, up=2.6, floor=s.fz, seed=9)
    cuts(s, [(0, (5.65, 4.15, 1.02), (10.05, 2.52, 1.02), (5.9, 4.05, .95), (9.85, 2.52, .74), (9.7, 2.6, .8), 20), (c1, (6.35, 2.85, 1.12), (9.2, 2.60, .78), (6.60, 2.82, 1.05), (9.2, 2.58, .78), (8.9, 2.6, .5), 18), (c2, (10.28, 3.98, 1.46), (12.15, 3.58, 1.22), (10.42, 3.96, 1.46), (12.15, 3.58, 1.27), (12.0, 3.8, 1.4), 20)], 20, 8.0); shake(s, (T1, .06, 22)); s.off = {}


if __name__ == '__main__': epi.main('ep05')
