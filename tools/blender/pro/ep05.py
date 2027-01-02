"""Episode 5, Who Hurts More? One performance of 1512 frames (63 s): the routes and gestures below count in frames of the whole episode, the cameras only cut inside it (play.py).
 (hospital: Ney Desmaio, Bix, the nurse, Brutus with a dumbbell on his foot). Commands: see epi.py."""
import math, os
import bpy, numpy as np
from mathutils import Matrix, Vector
import cast, effects as fx, epi, figure_rig as rig, objects, play, starclip
from city import kit
from epi import body, cuts, hide, move, shake, shot
from play import arms, hop, key, keys, pick, ring, smooth, talk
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


def shove(name, box, d):
    """Move the pieces of one object that stand inside box (x0, x1, y0, y1, place coordinates) by d."""
    from city import rooms
    o = bpy.data.objects[name]; o.data = o.data.copy(); M = o.matrix_world; I = M.inverted()
    for v in o.data.vertices:
        q = rooms.local('hospital', M @ v.co)
        if box[0] < q.x < box[1] and box[2] < q.y < box[3]: v.co = I @ rooms.world('hospital', (q.x + d[0], q.y + d[1], q.z))


def pavement(s):
    """The street behind the door is a picture: this is the real pavement in front of it, so that whoever runs out has ground under the feet."""
    b = kit.Batch('pavement'); tile = [surf(c, .85) for c in (0xd8cebf, 0xd1c7b7, 0xddd4c6)]; i = 0
    b.box((9, -1.9, -.075), (13, 3.3, .11), surf(0xa89f92, .9), 0)
    for ix in range(21):
        for iy in range(5): i += 1; b.box((2.8 + .62 * ix, -.58 - .62 * iy, -.022), (.60, .60, .044), tile[(i * 7 + iy) % 3], .006)
    b.box((9, -3.62, -.05), (13, .18, .10), surf(0xb9b4ab, .8), .015); o = b.done(coll='set' if 'set' in bpy.data.collections else 'cast'); o.matrix_world = Matrix.Translation(s.at(0, 0)) @ Matrix.Rotation(rad(s.rz), 4, 'Z'); o.location.z = s.fz + .002; return o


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
    way = [0.0]; t0 = s.t0; at = (lambda q: lambda f: q(f + t0))(at)
    for f in range(1, s.n + 1): a, b = at(f - 1), at(f); way.append(way[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    move(q, s.n, lambda f: T(*at(f)))
    for o in near: move(o, s.n, lambda f, o=o: T(*at(f)) @ L[o] @ Matrix.Rotation(way[f] / .285, 4, 'X'))
    return q


def doors(s, k):
    """The street doors, open (1), shut (0) or pushed open to the street (-1, when somebody lies behind them): one value, or a function of the frame."""
    from city import inside
    s.swing = [bpy.data.objects[f'JOINT_hospital_entry_{q}'] for q in 'LR']
    for o in s.swing:
        if not callable(k): inside.set_joint(o, k * o['lim'] * .87); continue
        for f in range(0, s.n + 1): inside.set_joint(o, k(f + s.t0) * o['lim'] * .87); o.keyframe_insert('rotation_euler', frame=f)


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
        pop -= s.t0
        for f, k in ((pop, 1), (pop + 2, 1.15), (pop + 4, .02)): o.scale = (1, k, 1); o.keyframe_insert('scale', frame=f)
        for f, h in ((min(0, pop), False), (pop + 4, True)): o.hide_render = o.hide_viewport = h; o.keyframe_insert('hide_render', frame=f); o.keyframe_insert('hide_viewport', frame=f)
    s.flat = o; return o


def out(s, a, o, step=8):
    """Share of frames of a cut in which the dumbbell is in the picture (0..1 box, in front of the lens)."""
    F = [f for f in range(0, s.n, step)]; ok = []
    for f in F: x0, x1, y0, y1, z = epi.frame_of(s, o, f); vis = max(0, min(x1, 1) - max(x0, 0)) * max(0, min(y1, 1) - max(y0, 0)) / max(1e-6, (x1 - x0) * (y1 - y0)); ok.append((f, round(vis, 2), round(100 * (min(x1, 1) - max(x0, 0)) * (min(y1, 1) - max(y0, 0)), 1) if vis > 0 else 0, round((x0 + x1) / 2, 2), round((y0 + y1) / 2, 2)))
    return ok


# ------------------------------------------------------------------ gestures (pose(b, f) -> both arms)
def g_rest(b, f, y=.05, out=.03): return {sd: dict(p=rig.rest_arm(b, sg, y=y, out=out), pole=(sg, .4, -.2), thumb=FWD) for sd, sg in (('l', 1), ('r', -1))}


def g_hips(b, f): return {sd: dict(p=('spine_02', (sg * (b.TW / 2 + .07), b.f * .35, b.L + b.TH * .10)), pole=(sg, .5, -.1), thumb=(0, .5, .6), hand=(-sg * .8, -.4, -.3), shape='relax') for sd, sg in (('l', 1), ('r', -1))}


def g_out(b, f): w = .03 * math.sin(f * .5); return {sd: dict(p=('spine_02', (sg * (b.TW / 2 + b.AL * .62), -.10, b.L + b.TH * .55 + sg * w)), pole=(sg, .3, -.3), thumb=(0, -.4, 1), hand=(sg, -.15, .25), shape='open') for sd, sg in (('l', 1), ('r', -1))}          # balance


def g_up(b, f): w = .05 * math.sin(f * .9); return {sd: dict(p=('spine_02', (sg * (b.TW / 2 + b.AL * .22), -.10, b.top + b.AL * .62 + sg * w)), pole=(sg, .3, .1), thumb=(-sg, 0, .2), hand=(sg * .25, 0, 1), shape='open') for sd, sg in (('l', 1), ('r', -1))}


def g_high(b, f): w = .05 * math.sin(f * .9); return {sd: dict(p=('spine_02', (sg * (b.TW / 2 + b.AL * .02), -.12, b.top + b.AL * .66 + sg * w)), pole=(sg, .2, .1), thumb=(-sg, 0, .1), hand=(sg * .15, -.1, 1), shape='open') for sd, sg in (('l', 1), ('r', -1))}


def g_mill(rate=.62, ph=0.0):
    """Arms like a windmill: looking for the balance that is no longer there."""
    def g(b, f):
        o = {}
        for sd, sg in (('l', 1), ('r', -1)): a = f * rate + ph + (0 if sg > 0 else 2.2); o[sd] = dict(p=('spine_02', (sg * (b.TW / 2 + b.AL * .36), -.06 - b.AL * .52 * math.cos(a), b.top - .10 + b.AL * .62 * math.sin(a))), pole=(sg, .4, -.2), thumb=(0, -.3, 1), shape='open')
        return o
    return g


def g_point(b, f):                                                                  # his left arm, straight out to the side: the end of the line is over there
    r = g_hips(b, f)['r']; j = .03 * math.sin(f * .8); return dict(r=r, l=dict(p=('spine_02', (b.TW / 2 + b.AL * .92, b.f * .5, b.top - .06 + j)), pole=(.3, .6, -.6), thumb=UP, hand=(1, -.12, .05), shape='point'))


def g_windup(b, f): r = g_hips(b, f)['r']; return dict(r=r, l=dict(p=('spine_02', (-.02, b.f - .20, b.top - .02)), pole=(1, .1, -.3), thumb=UP, hand=(-.9, -.3, .2), shape='point'))


def g_finger(b, f): j = .008 * math.sin(f * 1.9); return dict(r=dict(p=('spine_02', (-.10 + j, b.f - .34, b.top + .08)), pole=(-1, .1, -.6), thumb=(.2, .4, 1), hand=(-.1, -.35, 1), shape='point'), l=dict(p=('spine_02', (.12 + j, b.f - .30, b.top - .16)), pole=(1, .1, -.6), thumb=UP, hand=(-.8, -.2, .5)))


def g_brow(b, f): return dict(r=dict(p=('Head', (-b.hx * .62, b.fy - .17, b.chin + b.HH * .84)), pole=(-1, -.35, -.1), thumb=(0, .2, 1), hand=(.9, -.2, .1), shape='flat'), l=dict(p=('spine_02', (b.TW / 2 + b.AL * .55, -.10, b.top + b.AL * .30 + .03 * math.sin(f * .5))), pole=(1, .4, -.2), thumb=UP, hand=(.7, -.2, .6), shape='open'))


def g_thumbs(b, f): q = .02 * math.sin(f * .7); return {sd: dict(p=('spine_02', (sg * (b.TW / 2 + .08), b.f - b.AL * .60, b.top - .04 + q)), pole=(sg, .3, -.5), thumb=UP, hand=(0, -1, .05), shape='thumb') for sd, sg in (('l', 1), ('r', -1))}


def g_run(b, f): a = f * .55; return {sd: dict(p=('spine_02', (sg * b.TW * .46, b.f - .22 - .16 * math.sin(a) * sg, b.L + b.TH * .58 + .10 * math.sin(a) * sg)), pole=(sg * .6, .8, -.6), thumb=UP, shape='fist') for sd, sg in (('l', 1), ('r', -1))}


def g_dive(b, f): return {sd: dict(p=('spine_02', (sg * (b.TW / 2 + b.AL * .10), .02, b.top + b.AL * .78)), pole=(sg, .3, .1), thumb=(-sg, 0, .1), hand=(sg * .1, -.15, 1), shape='open') for sd, sg in (('l', 1), ('r', -1))}


def g_fold(b, f): return {sd: dict(p=('spine_02', (sg * b.TW * .20, b.f - .07, b.L + b.TH * .80)), pole=(sg, .2, -.5), thumb=(0, 0, 1), shape='fist') for sd, sg in (('l', 1), ('r', -1))}


def g_push(b, f): return {sd: dict(p=('spine_02', (sg * b.TW * .30, b.f - b.AL * .50, b.L + b.TH * .62)), pole=(sg, .4, -.5), thumb=UP, hand=(0, -.5, .9), shape='open') for sd, sg in (('l', 1), ('r', -1))}


def g_dust(b, f): q = math.sin(f * .95); return {sd: dict(p=('spine_02', (sg * b.TW * (.30 + .06 * q * sg), b.f - .09, b.L + b.TH * (.50 + .20 * q * sg))), pole=(sg, .2, -.5), thumb=UP, hand=(-sg * .9, -.1, -.3), shape='flat') for sd, sg in (('l', 1), ('r', -1))}


def g_shrug(b, f): return {sd: dict(p=('spine_02', (sg * (b.TW / 2 + b.AL * .42), b.f - .18, b.L + b.TH * .70)), pole=(sg, .4, -.8), thumb=(sg * .6, -.2, .4), hand=(sg * .7, -.6, .25), shape='open') for sd, sg in (('l', 1), ('r', -1))}


def floor_hand(x, y, hand=(0, -1, -.2), shape='flat', up=.05):
    """A palm on the floor at (x, y) of the actor's own space: for route['grab']."""
    return lambda b, z: dict(p=(None, (x, y, z + up)), pole=(1 if x > 0 else -1, .4, .6), thumb=(-1 if x > 0 else 1, 0, 0), hand=hand, shape=shape)


def on_shin(sd, sg, up=.55):
    """One hand on the front of the shin sd."""
    def g(b, z): return dict(p=(f'calf_{sd}', ((1 if sd == 'l' else -1) * b.TW * .25 + sg * .10, -.13, b.L * (.50 * up + .12))), pole=(sg, .3, -.3), thumb=(0, 0, 1), hand=(-sg, -.1, .1), shape='relax')
    return g


# ------------------------------------------------------------------ the clock of the episode (frames)
ROLL, LAND = 46, 34                                                                # Ney stops rolling; Bix lands
RISE, DUEL, FING, SHIN, LIGHT, TWO = 139, 197, 240, 281, 336, 430
BFALL, NFALL, KICK, PEEK, TOP, CRUMB = 414, 524, 530, 581, 624, 665
LOOK, FACE, IRON, WAKE, GO, TELL = 713, 770, 816, 852, 876, 950
HUNT, PALE, SWAY, DOOM, KNEE, CRASH = 1001, 1039, 1085, 1128, 1178, 1206
DAZED, WHEEL, SNACK, IDEA, OUT, END = 1241, 1291, 1349, 1397, 1446, 1512
BL = {k: cast.CAST[k]['dims'][0] for k in ('bix', 'ney', 'brutus')}
NX, NY, XB, YB = 8.95, 3.42, 9.0, 2.22                                             # where the two stand for the championship
BU, NU = (8.60, 1.72), (8.28, 3.72)                                                # on their feet again, a lane between them
BN, NN = (9.20, 1.72), (9.20, 3.72)                                                # closer: what is wrong with him?
BP, NP = (6.95, 1.62), (6.85, 3.80)                                                # where the shock wave drops them


def tuck(k, kn=None): return dict(l=(88 * k, (kn or 108) * k), r=(88 * k, (kn or 108) * k))


# ------------------------------------------------------------------ Ney Desmaio
RUN1 = play.Path([(KNEE + 2, *NN), (CRASH + 2, 7.32, 3.80)], 270, 270)
RUN2 = play.Path([(1418, 6.55, 3.66), (1428, 5.66, 2.28), (1448, 8.14, 1.40), (1457, 8.46, 1.10), (1467, 8.84, .05)], 250, None, 6, ease=False)
ny_roll = lambda f: 3.50 - 2.80 * (1 - min(1, f / ROLL)) ** 1.85                    # from the street to the line
ny_spin = lambda f: -360 * (ny_roll(f) - 3.50) / 1.35


def up_(f):
    """On the floor they are only dead while someone looks: 0 flat, 1 the head up to complain or to check on the other one."""
    return max(smooth((f - 531) / 7) * (1 - smooth((f - 564) / 8)), smooth((f - PEEK + 8) / 9) * (1 - smooth((f - TOP - 12) / 8)))


def ney_route(f):
    if f >= END - 20: g = f - END; y = ny_roll(g); return dict(x=8.84 + .51 * smooth(g / ROLL), y=y, yaw=270, pitch=-90, spin=ny_spin(g), air=.03 * abs(math.sin(g * .5)), moving=1)          # the same roll as frame 0: the loop
    if f < ROLL + 4: return dict(x=8.84 + .51 * smooth(f / ROLL), y=ny_roll(f), yaw=270, pitch=-90, spin=ny_spin(f) + ring(f, ROLL - 4, 16, 1.3, 9), air=.03 * abs(math.sin(f * .5)) * (f < ROLL - 8), legs=tuck(.18 + .10 * math.sin(f * .8)))
    if f < RISE + 62:                                                              # on his back, the shin in both hands; then: sits up, feet under him, up on his feet
        a = RISE; rock = 12 * math.sin((f - ROLL) * .30) * (1 - smooth((f - a + 6) / 8)); hurt = smooth((f - ROLL) / 9) * (1 - smooth((f - a - 2) / 9)); pit = key(f, [(a + 5, -90), (a + 8, -94), (a + 21, -16), (a + 25, -12), (a + 35, 24), (a + 45, -5), (a + 52, 0)]); up_ = smooth((f - a - 31) / 14); hip = key(f, [(a + 4, 0), (a + 20, 78), (a + 28, 96), (a + 33, 96), (a + 46, 0)]); kn = key(f, [(a + 4, 0), (a + 18, 74), (a + 29, 126), (a + 33, 126), (a + 46, 0)])
        L = dict(r=(hip + 74 * hurt, kn + 92 * hurt), l=(hip + (34 + 16 * math.sin(f * .62)) * hurt, kn + (62 + 26 * math.sin(f * .62)) * hurt)); h = smooth((f - a - 12) / 6) * (1 - smooth((f - a - 33) / 6))
        return dict(x=key(f, [(a + 8, 9.35), (a + 24, 9.32), (a + 40, NX)]), y=key(f, [(a + 20, 3.50), (a + 42, NY)]), yaw=270, pitch=pit, spin=rock + ring(f, ROLL - 4, 16, 1.3, 9), legs=L, sink=.10 * up_ * (1 - smooth((f - a - 40) / 8)) + .05 * hop(f, a + 49, a + 60, .25) * 4, air=hop(f, a + 43, a + 50, .05), moving=1,
                    grab=dict(r=(on_shin('r', -1, .9), hurt), l=(on_shin('r', 1, .45), hurt)) if hurt > 0 else dict(l=(floor_hand(.52, .30, (.5, .7, -.2)), h), r=(floor_hand(-.52, .30, (-.5, .7, -.2)), h)))
    if f < SHIN + 2:                                                               # hip against hip
        d = DUEL; return dict(x=NX, y=key(f, [(d + 5, NY), (d + 11, 3.10, 'i'), (d + 25, 3.06), (d + 33, 3.46, 'o'), (d + 42, NY)]), yaw=270, roll=key(f, [(d + 1, 0), (d + 6, -7), (d + 11, 13, 'i'), (d + 18, 2), (d + 25, 0), (d + 29, -15, 'o'), (d + 38, 3), (d + 44, 0)]), air=hop(f, d + 5, d + 11, .05) + hop(f, d + 25, d + 33, .08), sink=key(f, [(d, 0), (d + 5, .07), (d + 8, 0), (d + 12, .05), (d + 18, 0), (d + 33, 0), (d + 36, .07), (d + 43, 0)]), moving=1 if d + 4 < f < d + 34 else 0)
    if f < LIGHT + 4:                                                              # on one leg, the shin in his hands
        a = SHIN; k = smooth((f - a - 3) / 8) * (1 - smooth((f - a - 46) / 8)); H = [(a + 12, a + 20, .09), (a + 23, a + 31, .10), (a + 34, a + 41, .07)]; return dict(x=NX, y=key(f, [(a + 12, NY), (a + 20, NY + .09), (a + 23, NY + .09), (a + 31, NY - .08), (a + 34, NY - .08), (a + 41, NY), (a + 50, NY)]), yaw=270, legs=dict(r=(82 * k, 98 * k)), roll=key(f, [(a, 0), (a + 10, 5), (a + 20, -6), (a + 31, 8), (a + 41, -15), (a + 47, 7), (a + 54, 0)]), pitch=10 * k, air=sum(hop(f, *h) for h in H), sink=.07 * k * max(0, math.sin((f - a - 12) * .571 + 2.2)) + key(f, [(a, 0), (a + 4, .06), (a + 9, 0)]), moving=1, grab=dict(r=(on_shin('r', -1, .9), k), l=(on_shin('r', 1, .45), k)))
    if f < 474: return dict(x=NX, y=NY, yaw=270 + key(f, [(TWO, 0), (TWO + 9, 0)]), sink=.03 * hop(f, TWO + 6, TWO + 20, .25) * 4)
    if f < WAKE:                                                                   # two turns on his toes, the brow, and down on his side
        sp = key(f, [(474, 0), (482, -24), (506, 820), (512, 810)]); th = key(f, [(506, 0), (512, 7), (NFALL, -90, 'i'), (NFALL + 5, -85, 'o'), (NFALL + 10, -90, 'i')]); S_ = math.sin(rad(-th)) if th < 0 else 0; fl = smooth((f - 547) / 3) * (1 - smooth((f - 573) / 6)); k = .5 + .5 * math.sin(f * 1.5)
        return dict(x=NX - BL['ney'] * S_, y=NY + .05 * S_, yaw=270 + sp, roll=th, pitch=0, air=key(f, [(480, 0), (485, .035), (503, .035), (507, 0)]) + .05 * fl * k, sink=key(f, [(474, 0), (481, .09), (486, 0), (506, 0), (510, .05), (518, .02)]) * (1 if th > -40 else 0), legs=dict(l=(14 + 26 * fl * (1 - k) * 1.0 + 20 * S_, 20 * S_ + 40 * fl * k), r=(-6 * S_ + 30 * fl * k, 10 * S_ + 46 * fl * (1 - k))) if S_ > .02 else {}, moving=1, noarm=S_ > .5, grab=dict(r=(floor_hand(-1.02, -.20, (-1, -.25, .05)), smooth((S_ - .6) * 2.5))) if S_ > .6 else {})
    if f < GO + 60:                                                                # the hand on the floor, the knees under him, up: cured
        a = WAKE; th = key(f, [(a + 4, -90), (a + 8, -94), (a + 20, -24), (a + 30, 5), (a + 36, 0)]); k = smooth((f - a - 3) / 8) * (1 - smooth((f - a - 18) / 12)); S_ = math.sin(rad(max(0, -th))); w = GO + 29
        yw = 1080 - 90 * smooth((f - a - 14) / 14) + key(f, [(w - 2, 0), (w + 1, 14), (w + 24, -550), (w + 31, -540)])
        return dict(x=key(f, [(a + 6, NX - BL['ney']), (a + 28, NU[0])]), y=key(f, [(a + 6, NY + .05), (a + 30, NU[1])]), yaw=yw, roll=th + key(f, [(w - 6, 0), (w, -12), (w + 10, 7), (w + 20, -6), (w + 30, 0)]), legs=dict(l=(20 * S_ + 84 * k, 30 * S_ + 110 * k), r=(84 * k, 10 * S_ + 110 * k)) if f < a + 32 else {}, sink=key(f, [(a + 20, .10), (a + 29, 0), (a + 36, .07), (a + 42, 0), (w - 3, 0), (w + 2, .05), (w + 8, 0), (w + 26, 0), (w + 30, .07), (w + 37, 0)]) * (f > a + 18), air=hop(f, a + 27, a + 34, .07) + .03 * smooth((f - w - 1) / 4) * (1 - smooth((f - w - 21) / 4)), moving=1, noarm=th < -30, grab=dict(r=(floor_hand(-1.02 + .60 * smooth((f - a - 2) / 9), -.20 - .14 * smooth((f - a - 2) / 9), (-1, -.25, .05)), 1 - smooth((f - a - 18) / 10))) if f < a + 28 else {})
    if f < KNEE + 2:                                                               # two small steps nearer; at the knee they jump
        a = TELL + 8; q = (f - a) / 9; i = max(0, min(4, int(q))); xs = [NU[0] + (NN[0] - NU[0]) * (i + smooth(q - i)) / 4 if f > a else NU[0], NN[0]][f >= a + 36]; return dict(x=xs, y=key(f, [(a, NU[1]), (a + 36, NN[1])]), yaw=450 + key(f, [(KNEE - 9, 0), (KNEE, -180)]), air=sum(hop(f, a + 9 * j, a + 9 * j + 9, .035) for j in range(4)) + hop(f, DOOM + 14, DOOM + 21, .05) + hop(f, KNEE - 9, KNEE, .16), sink=key(f, [(DOOM + 8, 0), (DOOM + 13, .05), (DOOM + 16, 0), (DOOM + 22, .06), (DOOM + 30, 0), (KNEE - 15, 0), (KNEE - 10, .08), (KNEE - 7, 0), (KNEE, .05)]), moving=1 if a < f < a + 37 or DOOM + 12 < f < DOOM + 23 or f > KNEE - 11 else 0)
    if f < CRASH + 3: return dict(RUN1.at(f), lean=1, pitch=10 * smooth((f - KNEE - 2) / 8))
    if f < IDEA + 8:                                                               # the floor throws him; face down, and it hurts for real this time
        u = (f - CRASH - 3) / 13; k = min(1, max(0, u)); fl = (1 - smooth((f - CRASH - 30) / 30)) * (f > CRASH + 16); return dict(x=7.32 + (NP[0] + .12 - 7.32) * k - .12 * smooth((f - CRASH - 16) / 10), y=3.80 + (NP[1] - 3.80) * k, yaw=270, pitch=10 + 80 * smooth(k * 1.05), prone=smooth((k - .75) * 4), air=hop(f, CRASH + 3, CRASH + 16, .34) + hop(f, CRASH + 16, CRASH + 23, .05), legs=dict(l=(0, 46 * fl * (.5 + .5 * math.sin(f * .7)) + 30 * smooth((k - .1) * 3) * (1 - k)), r=(0, 46 * fl * (.5 - .5 * math.sin(f * .7)) + 30 * smooth((k - .1) * 3) * (1 - k))), moving=1)
    if f < 1418:                                                                   # an idea
        a = IDEA + 8; u = smooth((f - a) / 13); return dict(x=NP[0] + (6.55 - NP[0]) * u, y=NP[1] - .04 * u, yaw=270 - 20 * u, pitch=90 - 74 * u, prone=1 - smooth(u * 2), legs=tuck(.8 * math.sin(math.pi * u)), moving=1, grab=dict(l=(floor_hand(.40, -.72), smooth((f - a + 6) / 5) * (1 - smooth((f - a - 6) / 5))), r=(floor_hand(-.40, -.72), smooth((f - a + 6) / 5) * (1 - smooth((f - a - 6) / 5)))))
    if f < 1468: return dict(RUN2.at(f), pitch=16, air=hop(f, 1428, 1448, .84), moving=1)          # over Bix: the jump of the first second, returned
    a = 1468; z = END - 20; y1 = ny_roll(-20); e = RUN2.at(1467)['yaw']                  # outside: brakes, turns, sinks into the knees, and throws himself back in
    return dict(x=8.84, y=key(f, [(a, .0), (a + 6, -.14, 'o'), (z, y1)]), yaw=key(f, [(a - 1, e), (z - 4, 270 + 360 * round((e - 270) / 360))]), pitch=key(f, [(a - 1, 16), (a + 7, 20), (z, -90)]), spin=key(f, [(a + 8, 0), (z, ny_spin(-20) + 360 * round(-ny_spin(-20) / 360))]), sink=key(f, [(a, 0), (a + 6, .14), (a + 11, 0)]), air=hop(f, a + 8, z, .30), moving=1)


def ney_spec(b, f):
    A = arms(b, f, [(-99, 0, g_fold), (ROLL - 2, 8, g_out), (RISE + 2, 10, g_out), (RISE + 34, 9, g_rest), (RISE + 48, 7, g_dust), (RISE + 60, 6, g_hips), (DUEL + 10, 5, g_out), (DUEL + 24, 4, g_up), (DUEL + 34, 9, g_hips), (SHIN + 2, 8, g_out), (LIGHT, 9, g_hips), (396, 8, g_rest), (TWO + 6, 9, g_shrug), (TWO + 24, 8, g_brow), (NFALL - 8, 9, g_side), (WAKE + 2, 8, g_fold), (WAKE + 18, 8, g_rest), (GO + 4, 8, g_thumbs), (GO + 18, 7, g_up), (GO + 54, 10, g_rest), (TELL + 50, 10, g_fold), (DOOM + 12, 6, g_out), (DOOM + 34, 9, g_wipe), (KNEE - 10, 4, g_up), (KNEE + 3, 6, g_run), (CRASH + 3, 6, g_dive), (IDEA + 10, 8, g_fold), (1418, 7, g_run), (1428, 5, g_up), (1448, 5, g_run), (1466, 6, g_rest), (1475, 7, g_up), (1484, 7, g_fold)])
    w = lambda a, z, r=6: smooth((f - a) / r) * (1 - smooth((f - z) / r)); hd = (-8 * w(ROLL, RISE - 4) + 26 * w(RISE - 2, RISE + 14, 9) - 10 * w(RISE + 36, RISE + 50) + 20 * w(SHIN + 4, SHIN + 44) + 22 * w(TWO, TWO + 17) - 16 * w(TWO + 24, NFALL - 6) - 8 * w(PEEK, WAKE) - 40 * up_(f) + 6 * w(GO, GO + 24) + 10 * w(TELL + 40, SWAY - 10) - 8 * w(SWAY, KNEE - 8) - 26 * w(CRASH + 8, CRASH + 30) - 44 * w(DAZED - 4, IDEA + 22) - 10 * w(1438, 1464),
        12 * math.sin(f * .3) * w(ROLL, RISE - 8) - 20 * w(RISE + 54, DUEL + 26) + 34 * w(TWO, TWO + 17) + 14 * w(DUEL + 44, SHIN) + 20 * w(LIGHT, TWO - 8) - 42 * w(SWAY + 8, SWAY + 24) + 24 * w(WHEEL + 4, SNACK + 40, 10) + 30 * w(IDEA + 2, IDEA + 14), 6 * math.sin(f * .4) * w(ROLL, RISE - 8) + 9 * w(LIGHT + 6, TWO - 6))
    emo = pick(f, [(-99, 'panic'), (ROLL, 'sad'), (RISE, 'shocked'), (RISE + 9, 'happy'), (DUEL - 6, 'smug'), (DUEL + 24, 'shocked'), (DUEL + 36, 'angry'), (SHIN + 1, 'sad'), (LIGHT, 'suspicious'), (TWO, 'shocked'), (TWO + 12, 'smug'), (474, 'sad'), (NFALL, 'tired'), (546, 'panic'), (574, 'tired'), (PEEK + 24, 'suspicious'), (TOP, 'tired'), (WAKE - 2, 'shocked'), (WAKE + 20, 'happy'), (GO + 30, 'shocked'), (GO + 62, 'angry'), (TELL + 40, 'suspicious'), (SWAY, 'shocked'), (DOOM + 32, 'happy'), (KNEE - 12, 'panic'), (CRASH + 16, 'tired'), (DAZED + 2, 'sad'), (WHEEL + 6, 'angry'), (IDEA + 2, 'scheming'), (1418, 'happy'), (1476, 'panic'), (END, 'panic')])
    shut = NFALL - 2 <= f < 546 or 574 <= f < PEEK + 20 or TOP <= f < WAKE - 2 and not (680 < f < 700 or 742 < f < 764) or CRASH + 16 <= f < DAZED
    vis = talk(f, 0, 41) or talk(f, ROLL + 2, RISE, 8) or talk(f, SHIN + 12, SHIN + 46) or talk(f, TWO + 8, TWO + 40) or talk(f, DAZED + 5, 1282) or talk(f, 1432, 1466) or (pick(f, [(-99, None), (486, 'O'), (NFALL, None), (546, 'A'), (574, None), (WAKE, 'O'), (WAKE + 14, None), (GO + 2, 'E'), (GO + 30, 'O'), (GO + 50, None), (KNEE - 12, 'A'), (CRASH + 16, None), (1480, 'A')]))
    return dict(**A, head=hd, spine=(-14 * up_(f) - 10 * w(TWO + 24, NFALL - 8) - 14 * w(DAZED - 4, IDEA + 14) + 8 * w(SHIN + 4, SHIN + 44), 0), emo=emo, vis=vis, blink=1.0 if shut else 0.0, pant=.8 if CRASH < f < SNACK or 1380 < f else .3 if f < DUEL else 0.0)


def g_side(b, f): return dict(r=dict(p=('spine_02', (-b.TW * .30, b.f - .16, b.top + b.AL * .55)), pole=(-.5, .2, .6), thumb=(0, -1, 0), hand=(.1, -.1, 1), shape='open'), l=dict(p=('spine_02', (b.TW * .10, b.f - .24, b.L + b.TH * .55)), pole=(1, .2, .3), thumb=(0, 0, 1), hand=(-.8, -.4, -.1), shape='relax'))


def g_wipe(b, f): q = math.sin((f - DOOM - 34) * .28); return dict(r=dict(p=('Head', (-b.hx * (.30 + .45 * q), b.fy - .16, b.chin + b.HH * .86)), pole=(-1, -.2, -.3), thumb=(0, .2, 1), hand=(.9, -.2, .2), shape='flat'), l=g_hips(b, f)['l'])


NEY_LOCK = [(RISE + 62, DUEL + 3), (DUEL + 45, SHIN + 1), (LIGHT + 5, 473), (GO + 68, TELL + 7), (TELL + 46, DOOM + 12), (DOOM + 24, KNEE - 12)]


# ------------------------------------------------------------------ Bix
BRUN = play.Path([(KNEE, *BN), (CRASH + 2, 7.34, 1.62)], 270, 270)


def bix_route(f):
    if f < DUEL:
        u = min(1, max(0, (f - 11) / (LAND - 11))); y = 2.82 - .60 * u; return dict(x=XB, y=y, yaw=key(f, [(-20, 350), (0, 340), (10, 325), (LAND + 4, 318), (LAND + 18, 244), (92, 252), (104, 232), (RISE - 2, 232), (RISE + 10, 262), (DUEL - 4, 268)]), air=hop(f, 11, LAND, .98) + hop(f, RISE + 42, RISE + 50, .05), sink=key(f, [(-6, .02), (10, .15), (13, 0), (LAND - 1, 0), (LAND + 3, .14), (LAND + 13, 0), (RISE + 36, 0), (RISE + 41, .06), (RISE + 44, 0), (RISE + 51, .06), (RISE + 58, 0)]), legs=tuck(.62 * math.sin(math.pi * u), 96), moving=1 if 9 < f < LAND + 2 or RISE + 41 < f < RISE + 51 else 0)
    if f < 388:
        d = DUEL; w = .5 * smooth((f - LIGHT - 8) / 12); return dict(x=XB, y=key(f, [(d + 10, YB), (d + 18, 1.90, 'o'), (d + 24, 1.92), (d + 27, 2.22, 'i'), (d + 36, YB)]), yaw=key(f, [(d, 268), (d + 20, 272), (SHIN + 2, 270), (SHIN + 14, 246), (LIGHT - 4, 246), (LIGHT + 6, 272)]), roll=key(f, [(d + 9, 0), (d + 13, 17, 'o'), (d + 20, 5), (d + 24, 8), (d + 27, -12, 'i'), (d + 36, 2), (d + 42, 0)]) + 13 * w * math.sin((f - LIGHT - 8) * .24), pitch=4 * w * math.sin((f - LIGHT) * .17), air=hop(f, d + 10, d + 18, .07) + hop(f, d + 22, d + 28, .05), sink=key(f, [(d + 18, 0), (d + 22, .06), (d + 25, 0), (d + 28, .05), (d + 35, 0), (380, 0), (388, .10)]), moving=1 if d + 9 < f < d + 29 else 0)
    if f < WAKE:                                                                   # the knees give, half a turn, face down
        th = key(f, [(394, 0), (400, -6), (BFALL, 90, 'i'), (BFALL + 5, 84, 'o'), (BFALL + 9, 90, 'i')]); S_ = max(0, math.sin(rad(th))); q = smooth((f - 531) / 4) * (1 - smooth((f - 560) / 6)); k = .5 + .5 * math.sin((f - 531) * .62); tw = hop(f, 690, 700, .25) * 4; return dict(x=XB - BL['bix'] * S_, y=YB, yaw=270 + key(f, [(386, 0), (391, 14), (406, -360)]), pitch=th, prone=smooth((th - 70) / 18), sink=key(f, [(388, .10), (394, .15), (402, .06), (410, 0)]), air=.02 * hop(f, 690, 698, .25) * 4, legs=dict(r=(0, 84 * q * k + 30 * tw), l=(0, 16 * tw + 14 * math.sin(math.pi * min(1, max(0, (f - 394) / 20))))), moving=1)
    if f < GO + 62:
        a = WAKE; th = key(f, [(a + 7, 90), (a + 18, 42), (a + 24, 22), (a + 33, -4), (a + 39, 0)]); k = smooth((f - a - 7) / 10) * (1 - smooth((f - a - 20) / 11)); w = GO + 27; h = smooth((f - a - 2) / 5) * (1 - smooth((f - a - 20) / 6)); return dict(x=key(f, [(a + 7, XB - BL['bix']), (a + 30, BU[0])]), y=key(f, [(a + 8, YB), (a + 32, BU[1])]), yaw=-90 + key(f, [(w - 2, 0), (w + 1, -14), (w + 23, 552), (w + 30, 540)]), pitch=th, prone=1 - smooth((f - a - 7) / 7), roll=key(f, [(w - 6, 0), (w, 13), (w + 9, -8), (w + 18, 7), (w + 28, 0)]), legs=tuck(k, 112), sink=key(f, [(a + 20, .08), (a + 30, 0), (a + 38, .06), (a + 44, 0), (w - 3, 0), (w + 2, .05), (w + 8, 0), (w + 25, 0), (w + 29, .07), (w + 36, 0)]) * (f > a + 20), air=hop(f, a + 29, a + 36, .08) + .03 * smooth((f - w - 1) / 4) * (1 - smooth((f - w - 20) / 4)), moving=1, grab={sd: (floor_hand(sg * .36, -.40), h) for sd, sg in (('l', 1), ('r', -1))})
    if f < KNEE:
        a = TELL + 12; q = (f - a) / 8; i = max(0, min(3, int(q))); xs = BU[0] if f <= a else BN[0] if f >= a + 32 else BU[0] + (BN[0] - BU[0]) * (i + smooth(q - i)) / 4; return dict(x=xs, y=BN[1], yaw=450 + key(f, [(KNEE - 11, 0), (KNEE - 2, 180)]), air=sum(hop(f, a + 8 * j, a + 8 * j + 8, .035) for j in range(4)) + hop(f, DOOM + 11, DOOM + 18, .05) + hop(f, KNEE - 11, KNEE - 2, .17), sink=key(f, [(DOOM + 5, 0), (DOOM + 10, .05), (DOOM + 13, 0), (DOOM + 19, .05), (DOOM + 27, 0), (KNEE - 17, 0), (KNEE - 12, .07), (KNEE - 9, 0), (KNEE - 1, .05)]), moving=1 if a < f < a + 33 or DOOM + 9 < f < DOOM + 20 or f > KNEE - 13 else 0)
    if f < CRASH + 4: return dict(BRUN.at(f), pitch=12 * smooth((f - KNEE) / 8))
    k = min(1, max(0, (f - CRASH - 4) / 14)); fl = (1 - smooth((f - CRASH - 34) / 26)) * (f > CRASH + 18); return dict(x=7.34 + (BP[0] + .14 - 7.34) * k - .14 * smooth((f - CRASH - 18) / 10), y=1.61 + (BP[1] - 1.61) * k, yaw=630, pitch=12 + 78 * smooth(k * 1.05), prone=smooth((k - .75) * 4), roll=0, air=hop(f, CRASH + 4, CRASH + 18, .42) + hop(f, CRASH + 18, CRASH + 25, .05), legs=dict(l=(0, 60 * fl * (.5 + .5 * math.sin(f * .8))), r=(0, 60 * fl * (.5 - .5 * math.sin(f * .8)))), moving=1)


def g_crisp(b, f): return g_dive(b, f)


def bix_spec(b, f):
    A = arms(b, f, [(-99, 0, g_rest), (4, 6, g_up), (LAND - 2, 9, g_out), (LAND + 14, 8, g_windup), (LAND + 24, 7, g_point), (94, 10, g_hips), (RISE + 24, 9, g_out), (RISE + 52, 9, g_rest), (DUEL + 9, 5, g_mill(.9)), (DUEL + 21, 4, g_push), (DUEL + 32, 8, g_hips), (FING - 9, 8, g_finger), (SHIN + 8, 10, g_hips), (LIGHT + 2, 10, g_brow), (392, 7, g_high), (412, 8, g_sprawl), (WAKE + 3, 8, g_sprawl), (WAKE + 22, 9, g_rest), (GO + 2, 8, g_thumbs), (GO + 16, 7, g_fold), (GO + 52, 10, g_rest), (TELL + 46, 10, g_fold), (DOOM + 8, 6, g_up), (DOOM + 32, 9, g_fold), (KNEE - 12, 4, g_up), (KNEE + 1, 6, g_run), (CRASH + 4, 6, g_dive), (DAZED - 6, 12, g_sprawl)])
    w = lambda a, z, r=6: smooth((f - a) / r) * (1 - smooth((f - z) / r)); hd = (26 * w(-9, LAND + 8) + 20 * w(LAND + 10, LAND + 26) - 8 * w(RISE + 18, RISE + 60) + 6 * w(FING - 4, SHIN) + 16 * w(SHIN + 10, SHIN + 40) - 16 * w(LIGHT + 4, 392) - 46 * up_(f) - 16 * w(WAKE - 2, WAKE + 16) + 8 * w(TELL + 40, SWAY - 8) - 12 * w(SWAY, KNEE - 10) - 26 * w(CRASH + 8, CRASH + 30) - 46 * w(DAZED, IDEA, 9) - 24 * w(1430, OUT + 20, 5),
        -30 * w(LAND + 10, LAND + 24) + 26 * w(LAND + 30, LAND + 40) - 24 * w(RISE + 4, DUEL + 4) - 14 * w(SHIN + 8, LIGHT - 8) - 66 * w(BFALL + 12, WAKE + 2, 12) + 32 * up_(f) + 40 * w(SWAY + 6, SWAY + 22) - 24 * w(WHEEL + 4, SNACK + 30, 10) - 58 * w(IDEA + 2, 1428, 8), 7 * math.sin(f * .24) * w(LIGHT + 8, 390))
    emo = pick(f, [(-99, 'shocked'), (LAND + 10, 'angry'), (92, 'suspicious'), (RISE + 14, 'shocked'), (DUEL - 12, 'angry'), (DUEL + 10, 'shocked'), (DUEL + 20, 'angry'), (FING - 4, 'sad'), (SHIN + 4, 'suspicious'), (LIGHT + 2, 'sad'), (386, 'panic'), (BFALL, 'tired'), (528, 'panic'), (562, 'tired'), (PEEK - 4, 'suspicious'), (TOP, 'tired'), (WAKE - 2, 'shocked'), (WAKE + 22, 'happy'), (GO + 27, 'shocked'), (GO + 60, 'angry'), (TELL + 36, 'suspicious'), (SWAY - 2, 'shocked'), (DOOM + 30, 'happy'), (KNEE - 14, 'panic'), (CRASH + 18, 'tired'), (DAZED + 6, 'sad'), (WHEEL + 10, 'shocked'), (SNACK, 'sad'), (IDEA, 'tired'), (1428, 'shocked')])
    shut = BFALL - 2 <= f < 528 or 564 <= f < PEEK - 4 or TOP <= f < WAKE - 2 and not (692 < f < 712 or 748 < f < 766) or CRASH + 18 <= f < DAZED + 6 or IDEA + 6 < f < 1426
    vis = pick(f, [(-99, 'O'), (LAND + 4, None)]) or talk(f, LAND + 22, 90) or talk(f, FING + 2, FING + 36) or talk(f, LIGHT + 8, LIGHT + 44) or talk(f, PEEK + 5, PEEK + 27) or talk(f, GO + 2, GO + 26) or pick(f, [(-99, None), (RISE + 16, 'O'), (RISE + 40, None), (DUEL + 10, 'O'), (DUEL + 20, None), (388, 'O'), (BFALL, None), (530, 'A'), (560, None), (WAKE, 'O'), (WAKE + 16, None), (GO + 27, 'O'), (GO + 46, None), (KNEE - 14, 'A'), (CRASH + 18, None), (1428, 'O'), (1462, None)])
    return dict(**A, head=hd, spine=(-16 * up_(f) - 8 * w(LIGHT + 8, 390) - 16 * w(DAZED, IDEA - 2) + 6 * w(LAND + 12, LAND + 24), 0), emo=emo, vis=vis, blink=1.0 if shut else 0.0, pant=.8 if CRASH < f < SNACK else .25 if f < 90 else 0.0)


def g_sprawl(b, f): return dict(l=dict(p=('spine_02', (b.TW / 2 + b.AL * .66, -.02, b.top + b.AL * .10)), pole=(.5, .5, .6), thumb=(0, 0, 1), hand=(1, -.1, .3), shape='open'), r=dict(p=('spine_02', (-(b.TW / 2 + b.AL * .30), -.02, b.top + b.AL * .62)), pole=(-.6, .5, .5), thumb=(1, 0, .1), hand=(-.15, -.1, 1), shape='open'))


BIX_LOCK = [(-20, 9), (LAND + 20, RISE - 1), (RISE + 12, RISE + 40), (RISE + 54, DUEL + 8), (DUEL + 37, SHIN + 1), (SHIN + 16, LIGHT - 5), (LIGHT + 8, 386), (GO + 66, TELL + 11), (TELL + 46, DOOM + 9), (DOOM + 22, KNEE - 14)]


# ------------------------------------------------------------------ Brutus
def eat(b, f):
    """A crisp out of the bag, into the mouth, chew. Nothing in the world is wrong."""
    t = f % 44; k = key(t, [(0, 0), (8, 0), (17, 1), (21, 1), (30, 0), (44, 0)]); dig = .03 * math.sin(t * 1.2) * (t < 8 or t > 34); z = math.sin(math.pi * k)
    return dict(l=dict(p=b.front(.42, .30, .20), pole=(.35, .5, -1)), r=dict(mix=(b.front(.34 + .16 * z, .62 + dig + .22 * z, .30 + .18 * z), b.face(-.02, .02, .02), k), pole=(-1, -.25, -.55), thumb=(.4, -.3, .7), hand=(.55, -.35, -.25 + .9 * k), shape='relax')), k, t


def g_eat(b, f): return eat(b, f)[0]


def g_belly(b, f): return dict(l=dict(p=b.front(.42, .30, .20), pole=(.35, .5, -1)), r=dict(p=b.front(-.60, .20, .16), pole=(-.6, .4, -1), thumb=UP, shape='open'))


def g_over(b, f): return {sd: dict(p=('spine_02', (sg * (b.TW / 2 + .36), .17, b.top + b.AL * .36)), pole=(sg * .5, 1, .1), thumb=(-sg, 0, .3), hand=(sg * .25, 0, 1), shape='open') for sd, sg in (('l', 1), ('r', -1))}


def g_nibble(b, f):                                                                # lying down: one crisp off the floor, into the mouth
    k = key(f, [(SNACK + 8, 0), (SNACK + 16, 0), (SNACK + 26, 1), (SNACK + 32, 1), (SNACK + 44, 0)]); o = g_over(b, f); o['r'] = dict(mix=(('spine_02', (-(b.TW * .30), .05 - .06, b.top + b.AL * .62)), ('Head', (-.06, b.fy - .09, b.chin + b.HH * .12)), k), pole=(-1, .6, .3), thumb=(1, 0, .2), hand=(.35, -.2, 1), shape='relax'); return o


def brutus_route(f):
    r = dict(x=BX, y=BY, yaw=BYAW)
    if f < HUNT: return r
    if f < DOOM: return dict(r, pitch=key(f, [(HUNT + 4, 0), (HUNT + 9, -2), (HUNT + 20, 6), (PALE - 2, 6), (PALE + 10, 0)]) + 2.0 * smooth((f - SWAY + 8) / 14) * math.sin((f - SWAY) * .19), roll=3.0 * smooth((f - SWAY + 8) / 14) * math.sin((f - SWAY) * .26))
    a = DOOM; back = 2.0 * math.sin((a - SWAY) * .19); side = 3.0 * math.sin((a - SWAY) * .26); kn = key(f, [(KNEE - 9, 0), (KNEE, 1, 'i')]); gr = smooth((f - CRASH + 3) / 7); gr_ = gr * (1 - smooth((f - SNACK - 16) / 5) * (1 - smooth((f - SNACK - 44) / 8))); th = key(f, [(a, back), (a + 9, 5), (a + 17, -11), (a + 26, 9), (a + 33, -3), (a + 39, 0), (KNEE - 10, 2), (KNEE, 4), (KNEE + 6, -5), (KNEE + 12, 2), (CRASH, 90, 'i'), (CRASH + 5, 86.5, 'o'), (CRASH + 10, 90, 'i'), (CRASH + 14, 89, 'o'), (CRASH + 18, 90)])
    return dict(r, pitch=th, roll=key(f, [(a, side), (a + 8, 8), (a + 18, -8), (a + 28, 5), (a + 38, 0), (KNEE - 6, 0), (KNEE + 5, -5), (KNEE + 13, 3), (CRASH - 6, 0)]), legs=dict(l=(key(f, [(a, 0), (a + 8, 30), (a + 15, 4), (a + 24, 20), (a + 32, 0)]), key(f, [(a, 0), (a + 8, 54), (a + 15, 6), (a + 24, 34), (a + 32, 0)]))) if f < a + 33 else {}, sink=key(f, [(a + 32, 0), (a + 37, .05), (a + 42, 0), (KNEE - 14, 0), (KNEE - 9, .07), (KNEE - 2, 0)]), kneel=kn, toes=1 if f >= a else 0, prone=smooth((th - 70) / 18), moving=1, grab=dict(l=(floor_hand(.88, -1.42, up=.165), gr), r=(floor_hand(-.86, -1.50, up=.165), gr_)) if gr > 0 else {})


def brutus_spec(b, f):
    E, k, t = eat(b, f); w = lambda a, z, r=6: smooth((f - a) / r) * (1 - smooth((f - z) / r))
    A = E if f < HUNT - 12 else arms(b, f, [(-99, 0, g_eat), (HUNT - 12, 10, g_belly), (DOOM + 3, 6, g_mill(.55)), (DOOM + 38, 9, g_shrug), (KNEE - 12, 6, g_mill(.8)), (KNEE + 8, 8, g_high), (CRASH - 4, 8, g_over), (SNACK, 10, g_nibble), (SNACK + 46, 8, g_over)])
    calm = f < HUNT - 12; hd = (6 * (1 - k) - 2 * k, 0, 0) if calm else (38 * w(HUNT + 6, PALE - 2, 9) - 8 * w(PALE + 4, DOOM + 30, 10) + 14 * w(DOOM + 34, KNEE - 16) - 24 * w(KNEE - 10, CRASH - 6) - 34 * smooth((f - CRASH + 2) / 8), -18 * w(HUNT + 8, PALE - 2, 9) + 10 * w(SWAY, DOOM, 8) * math.sin(f * .3), 8 * w(SWAY, DOOM, 8) * math.sin(f * .3 + 1))
    chew = ('E' if k > .75 else ('M', 'A', 'M', 'E')[int(t) // 3 % 4] if t > 21 else None); emo = pick(f, [(-99, 'happy'), (HUNT, 'neutral'), (HUNT + 24, 'shocked'), (SWAY - 4, 'sad'), (DOOM + 4, 'panic'), (DOOM + 33, 'happy'), (KNEE - 12, 'panic'), (KNEE + 6, 'sad'), (CRASH - 2, 'tired'), (SNACK + 4, 'suspicious'), (SNACK + 30, 'happy')])
    vis = chew if f < HUNT - 12 else talk(f, PALE + 14, PALE + 36, 5) or (talk(f, SNACK + 32, IDEA - 2, 3) if f > SNACK else None) or pick(f, [(-99, None), (DOOM + 4, 'O'), (DOOM + 33, None), (KNEE - 12, 'O'), (CRASH + 8, None)])
    return dict(**A, head=hd, spine=(10 * w(HUNT + 6, PALE - 2, 9) - 4 * w(SWAY, DOOM), 0), emo=emo, vis=vis, blink=1.0 if CRASH - 2 <= f < SNACK + 4 else 0.0, look=(-.3, .8) if HUNT + 12 < f < PALE else (.35, .3) if 20 < f < 60 or 395 < f < 440 else None)


# ------------------------------------------------------------------ the nurse
NW, NE, NB = (6.30, 2.76), (9.80, 2.72), (5.14, 5.10)                                # before the two; before Brutus; at the handles of the chair
WALK1 = play.Path([(694, *N0[:2]), (712, 4.95, 4.30), (738, 5.40, 3.10), (762, *NW)], N0[2], 90)
DASH = play.Path([(GO - 2, *NW), (GO + 26, 8.45, 2.71), (GO + 46, *NE)], 90, 90)
BACK = play.Path([(PALE + 14, *NE), (PALE + 40, 7.9, 2.72), (PALE + 66, 5.5, 3.2), (PALE + 90, 4.75, 4.55), (PALE + 104, *NB)], 90, 65)
PUSH = play.Path([(1270, *NB), (1291, 4.98, 4.05), (1312, 5.16, 2.98), (1341, 7.62 - .84, 2.72)], 65, 90)
D_ = .84


def nurse_route(f):
    if f < 694: return dict(x=N0[0], y=N0[1], yaw=N0[2], sink=key(f, [(118, 0), (122, .03), (128, 0)]))
    if f <= 762: return WALK1.at(f)
    if f < GO - 2: return dict(x=NW[0], y=NW[1], yaw=90, air=hop(f, WAKE - 2, WAKE + 6, .07), sink=key(f, [(WAKE - 10, 0), (WAKE - 4, .07), (WAKE - 1, 0), (WAKE + 8, .06), (WAKE + 14, 0), (GO - 8, 0), (GO - 3, .06)]), moving=1 if WAKE - 3 < f < WAKE + 7 else 0)
    if f <= GO + 46: return dict(DASH.at(f), pitch=9 * smooth((f - GO) / 8) * (1 - smooth((f - GO - 34) / 10)))
    if f < PALE + 14: return dict(x=NE[0], y=NE[1], yaw=90 + 14 * smooth((f - GO - 48) / 8) * (1 - smooth((f - PALE) / 10)), sink=key(f, [(GO + 46, .05), (GO + 54, 0)]))
    if f <= PALE + 104: return dict(BACK.at(f), pitch=8 * smooth((f - PALE - 16) / 8) * (1 - smooth((f - PALE - 90) / 10)))
    if f < 1270: return dict(x=NB[0], y=NB[1], yaw=65, sink=hop(f, CRASH, CRASH + 10, .05), air=hop(f, CRASH + 1, CRASH + 7, .05))
    if f <= 1341: return dict(PUSH.at(f), pitch=5)
    return dict(x=7.62 - D_, y=2.72, yaw=90, pitch=5 * (1 - smooth((f - 1341) / 9)))


def chair_at(f):
    if f < 1268: return W0
    r = nurse_route(f); w = rad(r['yaw']); return r['x'] + D_ * math.sin(w), r['y'] - D_ * math.cos(w), r['yaw']


def grip(b, f): return {sd: dict(p=(None, (sg * .37, -(D_ - .37) - .02, 1.02)), pole=(sg, .3, -.5), thumb=(-sg, -.2, .1), hand=(0, -.95, -.15), shape='fist', stiff=True) for sd, sg in (('l', 1), ('r', -1))}


def n_one(b, f): hit = .05 * abs(math.sin((f - 96) * .62)) * (96 < f < 114); return dict(r=dict(p=('spine_02', (-.02, b.f - .36, b.L + b.TH * .34 + hit)), pole=(-1, .3, -.3), thumb=(.4, 0, .9), hand=(.1, -.85, -.45), shape='flat'), l=rig_one(b) if f > 106 else g_rest(b, f)['l'])


def rig_one(b): return dict(p=('spine_02', (b.TW / 2 + .10, b.f - .26, b.top + .16)), pole=(1, .3, -.6), thumb=(-1, 0, .2), hand=(0, -.10, 1), shape='point')


def n_finger(b, f): return dict(r=dict(p=('spine_02', (-.02, b.f - .36, b.L + b.TH * .34)), pole=(-1, .3, -.3), thumb=(.4, 0, .9), hand=(.1, -.85, -.45), shape='flat'), l=rig_one(b))


def n_gasp(b, f): return dict(r=dict(p=('spine_02', (-b.TW * .30, b.f - .14, b.L + b.TH * .62)), pole=(-1, .2, -.6), thumb=UP, hand=(.8, -.2, .3), shape='open'), l=dict(p=('Head', (b.hx * .30, b.fy - .13, b.chin + b.HH * .10)), pole=(1, .2, -.6), thumb=(-.3, 0, 1), hand=(-.6, 0, .8), shape='open'))


def n_down(b, f): j = .04 * math.sin(f * .9) * (TELL < f < TELL + 46); return dict(r=dict(p=('spine_02', (-b.TW * .5 - .10, b.f - .20, b.L + b.TH * .62)), pole=(-1, .4, -.4), thumb=UP), l=dict(p=('spine_02', (.42, b.f - .40 + j, b.L + b.TH * .42)), pole=(1, .2, -.4), thumb=(-.3, 0, 1), hand=(.35, -.8, -.55), shape='point'))


def n_show(b, f): return dict(r=dict(grip(b, f)['r']), l=dict(p=('spine_02', (.10, b.f - .46, b.L + b.TH * .48)), pole=(1, .3, -.4), thumb=(-.3, 0, 1), hand=(.1, -.9, -.3), shape='point'))


def nurse_spec(b, f):
    A = arms(b, f, [(-99, 0, g_rest), (88, 8, n_one), (106, 8, n_finger), (RISE, 12, g_hips), (692, 9, g_rest), (764, 10, g_hips), (FACE + 24, 8, n_gasp), (WAKE - 6, 5, g_up), (GO - 2, 7, g_run), (GO + 44, 9, n_down), (PALE + 2, 8, n_gasp), (PALE + 15, 7, g_run), (PALE + 98, 9, grip), (1342, 9, n_show), (SNACK + 14, 10, grip)])
    w = lambda a, z, r=6: smooth((f - a) / r) * (1 - smooth((f - z) / r)); hd = (18 * w(92, 108) + 15 * w(744, FACE + 8, 9) + 8 * w(FACE + 10, FACE + 22) + 24 * w(TELL - 6, TELL + 24) - 12 * w(TELL + 30, PALE) + 8 * w(1336, IDEA), -14 * w(752, FACE - 10) + 16 * w(FACE - 2, FACE + 12) + 10 * w(FACE + 16, WAKE - 8) + 24 * w(108, 130), 6 * w(106, 130))
    emo = pick(f, [(-99, 'tired'), (106, 'suspicious'), (RISE, 'tired'), (FACE + 22, 'shocked'), (WAKE - 4, 'panic'), (TELL, 'shocked'), (PALE + 4, 'panic'), (1300, 'neutral'), (1338, 'happy')]); vis = talk(f, 104, 128) or talk(f, WAKE, WAKE + 22) or talk(f, TELL + 4, TELL + 44) or talk(f, 1321, 1346) or pick(f, [(-99, None), (FACE + 24, 'O'), (WAKE - 8, None), (GO, 'O'), (GO + 46, None), (PALE + 4, 'O'), (PALE + 90, None)])
    return dict(**A, head=hd, spine=(8 * w(FACE + 22, WAKE - 8) + 8 * w(TELL - 4, TELL + 30), 0), emo=emo, vis=vis, look=(.4, .7) if FACE + 24 < f < WAKE - 4 else None)


NURSE_LOCK = [(-20, 692), (774, WAKE - 4), (WAKE + 8, GO - 4), (GO + 48, PALE + 12), (PALE + 106, CRASH), (CRASH + 9, 1268), (1345, END)]


# ------------------------------------------------------------------ things that move
def bag(s, a, T0, spot=(8.72, 2.30)):
    """The bag of crisps leaves his hand, turns in the air and lands on the floor."""
    o = next(q for q in a.children_recursive if 'chips' in q.name); T0 -= s.t0
    if T0 > s.n: return
    M = {}
    for f in range(max(0, T0 - 1), max(0, T0) + 1): s.sc.frame_set(f); rig.up(); M[f] = o.matrix_world.copy()
    m0 = M[max(0, T0)]; q0, sc_ = m0.to_quaternion(), m0.to_scale(); q1 = (Matrix.Rotation(rad(28), 4, 'Z') @ Matrix.Rotation(rad(90), 4, 'X')).to_quaternion(); low = min((q1 @ Vector([v.co[i] * sc_[i] for i in range(3)])).z for v in o.data.vertices); p1 = s.at(*spot, 0); p1.z = s.fz + .003 - low; p0 = m0.translation.copy(); K = 17; c = o.copy(); c.data = o.data; s.sc.collection.objects.link(c); c.parent = None; c['prop'] = 1
    hide(o, *(((0, False), (T0, True)) if T0 > 0 else ((0, True), )))
    def at(f):
        if f < T0: return None
        k = min(1, (f - T0) / K); p = p0.lerp(p1, k); p.z = p0.z + (p1.z - p0.z) * k + .50 * 4 * k * (1 - k) * .5; return Matrix.Translation(p) @ q0.slerp(q1, smooth(k)).to_matrix().to_4x4() @ Matrix.Diagonal((*sc_, 1))
    s.moving.append(c.name); move(c, s.n, at)


def tipped(s, T0):
    """The dumbbell tips over onto both heads when the foot leaves it."""
    o = s.heavy; M0 = o.matrix_world.copy(); ax = M0.to_3x3() @ Vector((1, 0, 0)); T0 -= s.t0
    def at(f): k = min(1, max(0, (f - T0) / 7)) ** 2; M = Matrix.Translation(M0.translation) @ Matrix.Rotation(-math.asin(.101 / (HL - HT)) * k, 4, ax) @ Matrix.Translation(-M0.translation) @ M0; lo = min((M @ v.co).z for v in o.data.vertices); return Matrix.Translation((0, 0, s.fz + .002 - lo)) @ M
    move(o, s.n, at)


def crisp(name):
    b = kit.Batch(name); m = surf(0xf2c14e, .6); [b.box((.014 * (i - 2), 0, .010 - .0045 * (i - 2) ** 2), (.0145, .052 - .006 * abs(i - 2), .005), m, .002) for i in range(5)]; o = b.done(coll='fx'); o['prop'] = 1; return o


def flick(s, br, bx):
    """A crisp misses his mouth, flies, lands on Bix's back and stays there."""
    o = crisp('crisp_a'); a, z = 676, 692; g = lambda f: f - s.t0
    if g(z) < 0 or g(a) > s.n: hide(o, (0, True)); return
    p0 = epi.boneat(br, 'Head', max(0, g(a)), (0, -.42, br.data.bones['Head'].head_local.z + .10)); back = lambda f: epi.boneat(bx, 'spine_02', f, (.05, .245, bx.data.bones['spine_02'].head_local.z + .16)); p1 = back(min(s.n, g(z)))
    def at(f):
        q = f + s.t0
        if q < a or q >= WAKE + 16: return None
        k = min(1, (q - a) / (z - a)); p = p0.lerp(p1, k) + Vector((0, 0, .75 * 4 * k * (1 - k))) if q < z else back(f) + Vector((0, 0, .06 * hop(q, z, z + 6, .25) * 4)); return Matrix.Translation(p) @ Matrix.Rotation(.9 * min(q, z + 5), 4, 'X') @ Matrix.Rotation(.5 * min(q, z + 5), 4, 'Y')
    s.sc.frame_set(0); M = {f: at(f) for f in range(0, s.n + 1)}; move(o, s.n, lambda f: M[f])


def nibble(s, br):
    """The crisp he finds on the floor in front of his nose."""
    o = crisp('crisp_b'); t = SNACK + 16 - s.t0; L = None
    def tip(f): return starclip.hand(br, 'r', f)
    if t < 0 or t > s.n: hide(o, (0, True)); return
    p = tip(t); p.z = s.fz + .012; M = {}
    for f in range(0, s.n + 1): q = f + s.t0; M[f] = None if q < CRASH + 20 or q > SNACK + 28 else Matrix.Translation(p if q < SNACK + 17 else tip(f) + Vector((-.05, 0, .03)))
    move(o, s.n, lambda f: M[f])


# ------------------------------------------------------------------ cameras: (first frame, from, to, from at the end, to at the end, focus, lens)
FRONT = (4.75, 2.78, 1.50)
SHOTS = [(0, (4.95, 4.25, 1.60), (9.0, 2.20, .70), (5.45, 4.15, 1.30), (9.05, 2.98, .62), (9.0, 2.8, .6), 19),
         (50, (6.05, 4.12, .60), (9.10, 2.84, .70), (6.30, 4.02, .66), (9.10, 2.72, .82), (9.1, 2.8, .6), 19),
         (91, (7.95, 2.95, 1.42), (5.62, 4.98, 1.06), (7.70, 3.20, 1.42), (5.60, 5.02, 1.14), (5.5, 5.1, 1.3), 22),
         (139, (5.95, 3.05, .62), (9.15, 3.02, .55), (5.75, 2.95, 1.35), (9.0, 2.96, 1.00), (9.1, 3.4, .8), 21),
         (197, FRONT, (8.95, 2.70, .86), (5.30, 2.75, 1.38), (8.95, 2.72, .92), (9, 2.8, 1), 20),
         (240, None, None, None, None, None, 35),
         (281, (6.00, 4.05, 1.05), (8.95, 3.08, .96), (6.15, 3.85, 1.10), (8.95, 3.04, .98), (NX, NY, 1), 21),
         (336, (6.75, 2.30, .95), (9.0, 2.26, .92), (7.05, 2.28, 1.00), (9.0, 2.24, .98), (XB, YB, 1), 25),
         (384, FRONT, (8.80, 2.76, .84), (5.05, 2.78, 1.62), (8.60, 2.72, .46), (8.8, 2.5, .8), 18),
         (430, (6.70, 2.95, .72), (8.95, 3.36, 1.10), (6.80, 3.02, .85), (8.95, 3.38, 1.16), (NX, NY, 1.3), 24),
         (473, (4.85, 2.92, 1.35), (8.85, 2.92, .88), (4.75, 2.85, 1.70), (8.30, 2.84, .42), (8.6, 3.2, .8), 19),
         (530, (4.78, 2.72, .66), (8.0, 2.90, .46), (4.95, 2.78, .58), (8.0, 2.92, .44), (7.3, 2.8, .3), 16),
         (581, (4.95, 2.72, .40), (7.5, 2.92, .34), (5.08, 2.78, .36), (7.5, 2.92, .34), (7.2, 2.8, .3), 17),
         (624, (9.15, 2.92, 3.02), (8.28, 2.88, .2), (9.30, 2.92, 2.92), (8.50, 2.88, .2), (8.2, 2.8, .3), 16),
         (665, (6.55, 2.95, .74), (10.95, 2.58, 1.02), (6.70, 2.92, .66), (10.4, 2.50, .80), (10.8, 2.6, 1.3), 21),
         (713, (8.55, 3.10, 1.95), (5.45, 3.70, .78), (8.75, 3.00, 2.05), (6.10, 2.92, .74), (5.9, 3.1, 1.2), 19),
         (770, (8.10, 2.95, 1.16), (6.30, 2.76, 1.36), (7.72, 2.90, 1.28), (6.30, 2.76, 1.42), (6.35, 2.76, 1.45), 30),
         (816, (9.12, 3.66, .70), (11.05, 3.24, .30), (9.34, 3.62, .58), (11.05, 3.24, .28), (11.0, 3.35, .25), 23),
         (852, (5.55, 4.12, 1.62), (8.25, 2.72, .55), (5.75, 4.05, 1.66), (8.35, 2.72, .76), (8.3, 2.7, .7), 18),
         (880, (4.60, 2.74, 1.95), (8.9, 2.75, .80), (5.20, 2.74, 1.72), (9.1, 2.74, .90), (8.5, 2.7, 1), 19),
         (950, (10.66, 4.06, 1.52), (9.50, 2.62, 1.02), (10.50, 4.06, 1.46), (9.45, 2.62, 1.00), (9.7, 2.75, 1.3), 17),
         (1001, (9.98, 1.48, 1.30), (11.15, 2.78, 1.16), (10.05, 1.52, 1.30), (11.2, 2.84, 1.06), (11.2, 2.65, 1.5), 16),
         (1039, (9.70, 3.42, 1.80), (11.25, 2.66, 1.80), (9.95, 3.10, 1.84), (11.28, 2.63, 1.86), (11.15, 2.62, 1.95), 26),
         (1101, (6.15, 2.72, 1.42), (10.9, 2.72, 1.06), (6.40, 2.72, 1.34), (10.9, 2.72, 1.08), (9.2, 2.7, 1.1), 19),
         (1128, (6.10, 2.66, 1.18), (11.0, 2.70, 1.06), (3.62, 2.72, 2.10), (8.3, 2.72, .30), (10.0, 2.7, .9), 15.5),
         (1241, (4.66, 3.22, .46), (6.7, 3.66, .44), (4.76, 3.26, .42), (6.7, 3.62, .46), (5.5, 3.7, .4), 17),
         (1284, (12.45, 1.10, 2.05), (7.4, 2.85, .72), (12.10, 1.22, 1.92), (7.5, 2.70, .80), (7.0, 2.6, 1.0), 20),
         (1318, (9.05, 3.42, 1.62), (6.75, 2.66, 1.02), (8.70, 3.32, 1.52), (6.75, 2.66, 1.14), (6.8, 2.7, 1.4), 22),
         (1349, (7.72, 1.74, .27), (9.45, 2.36, .40), (7.84, 1.84, .25), (9.42, 2.40, .36), (9.3, 2.6, .35), 24),
         (1397, (4.70, 4.15, .98), (7.0, 3.34, .62), (4.55, 4.00, 1.16), (6.7, 2.30, 1.02), (6.6, 2.9, .5), 16.5),
         (1446, (9.75, 3.75, 2.15), (8.85, .85, .78), (9.35, 3.10, 1.70), (8.95, .35, .55), (8.9, .6, .7), 19)]


PLACE = 'hospital'; STRIDE = {}


def stride(s, key_, clip):
    if (key_, clip) not in STRIDE: a = cast.build(key_); STRIDE[key_, clip] = rig.stride(a, s.clips, clip); [bpy.data.objects.remove(q) for q in list(a.children_recursive) + [a]]
    return STRIDE[key_, clip]


def act_(s, key_, seq, *q, **k):
    """seq entries (frame, clip, Path): the clip runs as far as the path goes."""
    return body(s, key_, [(p[0], p[1], p[2].rate(stride(s, key_, p[1])), 0, 6) if len(p) == 3 else p for p in seq], *q, t0=s.t0, **k)[0]


ACT = dict(brutus=lambda s: act_(s, 'brutus', [(-99, 'Idle_Loop', .55, 0, 0)], brutus_route, brutus_spec, [(-40, DOOM - 1)], hold=('chips_no', ), hook=lambda a: objects.give(a, 'l', 'chips'), hits=[(KNEE, .55), (CRASH, 1.0)]),
           bix=lambda s: act_(s, 'bix', [(-99, 'Idle_Loop', 1, 0, 0), (BRUN.a, 'Jog_Fwd_Loop', BRUN), (CRASH + 4, 'Idle_Loop', .5, 0, 7)], bix_route, bix_spec, BIX_LOCK, hits=[(BFALL, .7), (CRASH + 18, .6)]),
           ney=lambda s: act_(s, 'ney', [(-99, 'Idle_Loop', .8, 0, 0), (RUN1.a, 'Jog_Fwd_Loop', RUN1), (CRASH + 3, 'Idle_Loop', .5, 0, 7), (RUN2.a, 'Sprint_Loop', RUN2), (1468, 'Idle_Loop', .5, 0, 6)], ney_route, ney_spec, NEY_LOCK, hits=[(NFALL, .7), (CRASH + 16, .6)]),
           r09=lambda s: act_(s, 'r09', [(-99, 'Idle_Loop', .7, 0, 0), (WALK1.a, 'Walk_Loop', WALK1), (760, 'Idle_Loop', .7, 0, 8), (DASH.a, 'Jog_Fwd_Loop', DASH), (GO + 44, 'Idle_Loop', .8, 0, 8), (BACK.a, 'Jog_Fwd_Loop', BACK), (PALE + 102, 'Idle_Loop', .8, 0, 8), (PUSH.a, 'Walk_Loop', PUSH), (1339, 'Idle_Loop', .8, 0, 8)], nurse_route, nurse_spec, NURSE_LOCK, hold=('coffee', )))


def cameras(s):
    """The thirty cameras over the one performance; also run alone on a saved film."""
    t0, n = s.t0, s.n
    C = []
    for i, q in enumerate(SHOTS):
        z = SHOTS[i + 1][0] if i + 1 < len(SHOTS) else END + 1
        if z <= t0 or q[0] > t0 + n: continue
        if q[1] is None:
            import city.rooms as rooms
            p = rooms.local(s.place, s.tip) if getattr(s, 'tip', None) else Vector((8.6, 2.2, 1)); q = (q[0], (p.x - .78, p.y + .34, p.z + .10), (p.x, p.y - .07, p.z - .01), (p.x - .62, p.y + .28, p.z + .08), (p.x, p.y - .06, p.z), tuple(p), q[6])
        u0, u1 = max(0, (t0 - q[0]) / (z - 1 - q[0])), min(1, (t0 + n - q[0]) / (z - 1 - q[0])); m = lambda a, b, u: tuple(x + (y - x) * actease(u) for x, y in zip(a, b)); C.append((max(0, q[0] - t0), m(q[1], q[3], u0), m(q[2], q[4], u0), m(q[1], q[3], u1), m(q[2], q[4], u1), q[5], q[6]))
    cuts(s, C, 19, 8.0); H = [(f - t0, k, L) for f, k, L in ((LAND, .012, 8), (BFALL, .012, 8), (NFALL, .022, 10), (KNEE, .030, 10), (CRASH, .070, 24)) if -30 < f - t0 < n]; H and shake(s, *H)


@shot(PLACE, END)
def filme(s):
    """The whole episode. WIN=a:z builds only those frames."""
    s.t0, s.n = play.win(END); t0, n = s.t0, s.n; s.scene.f1 = n; clear(s); shove('hospital_kids', (4, 7, 0, 3), (-1.25, -.14)); shove('hospital_plants', (10, 13, 0, 2), (1.05, 0)); pavement(s); chair(s, chair_at); o = heavy(s); s.off = {}
    only = os.environ.get('ONLY', 'brutus,bix,ney,r09').split(','); br, bx, nz, nu = (ACT[k](s) if k in only else None for k in ('brutus', 'bix', 'ney', 'r09'))
    if br: pale(br, *[(f - t0, v) for f, v in ((0, 0), (PALE + 2, 0), (SWAY - 4, 1), (END, 1))]); flatshoe(s, br, KNEE - 8); tipped(s, KNEE - 6); bag(s, br, KNEE - 12)
    doors(s, lambda f: key(f, [(0, 1), (96, 1), (132, 0), (1424, 0), (1436, -1)]))
    if br and bx: flick(s, br, bx); nibble(s, br); splinter(s, bx)
    near = lambda f, a=40: -a < f - t0 < n + a; D = lambda p, f, k, **q: near(f) and fx.dust(s.at(*p, .01), f - t0, k, col=0xdfe8ee, **q)
    for i in range(6): D((8.95 + (.5, -.5)[i % 2], ny_roll(8 * i)), 2 + 8 * i, .28, seed=5 + i); D((8.95 + (.5, -.5)[i % 2], ny_roll(-18 + 4 * i)), END - 18 + 4 * i, .22, seed=15 + i)
    D((XB, YB), LAND, .35); D((XB - .6, YB), BFALL, .5); D((NX - .8, NY), NFALL, .6, seed=8); D((9.1, 3.1), DUEL + 11, .2, seed=2); D((11.0, 2.62), KNEE, .8, seed=4); D((9.9, 2.6), CRASH, 1.5); D((9.3, 2.0), CRASH + 2, .9, seed=12); D((9.3, 3.3), CRASH + 2, .9, seed=13); D((7.0, 3.7), CRASH + 16, .5, seed=14); D((7.1, 1.75), CRASH + 18, .5, seed=16); D((9.1, 1.9), KNEE + 3, .3, seed=17); D((9.1, 3.6), KNEE + 5, .3, seed=18)
    if near(KNEE - 6, 400): fx.scatter(s.at(9.6, 2.5, .7), CRASH - 2 - t0, n, 'chip', (0xf2c14e, 0xe9a93a, 0xffd97a), 34, .045, speed=1.5, up=2.6, floor=s.fz, seed=9)
    cameras(s); s.checks = [life]


def actease(x): import acts; return acts.ease(x)


def splinter(s, a):
    """The tragedy: two centimetres of wood in the tip of his finger."""
    g = FING + 18 - s.t0
    if not 0 <= g <= s.n: return
    sp = kit.Batch('splinter'); sp.bar((0, 0, 0), (.010, -.012, .052), .0055, surf(0x8a5a2b, .7), 6); sp = sp.done(coll='fx'); b = a.data.bones['x_f01_r']; s.tip = epi.boneat(a, 'x_f01_r', g, tuple(b.tail_local)); T = a.matrix_world @ rig.frame(a, 'x_f01_r'); d = (T.to_3x3() @ (b.tail_local - b.head_local)).normalized(); v = (s.at(6.9, 2.9, 1.25) - s.tip).normalized(); epi.put(sp, a, 'x_f01_r', T.inverted() @ Matrix.Translation(s.tip + v * .022 - d * .02)); hide(sp, (0, True), (max(0, FING - 2 - s.t0), False), (SHIN + 20 - s.t0, True))


def life(s):
    """Nobody is a statue, nothing starts or stops in one frame."""
    import fluid
    out_ = []
    for a in s.who: P = fluid.track(rig, a, s.n); q, at = fluid.statue(P); out_.append((a.name, f'longest time without movement {q / 24:.1f} s (ends {at + s.t0})', 'hardest change of speed', *fluid.jerk(P)))
    return out_


if __name__ == '__main__': epi.main('ep05')
