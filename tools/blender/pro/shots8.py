"""Stage 6C: cinema, theatre, mall, bakery and fair in use. Same commands as actclip.py: python3 shots8.py gate|strip|render <shot> <place.blend> …"""
import math, random, sys
import bpy, numpy as np
from mathutils import Matrix, Vector
import actclip, acts, cast, effects, figure_rig as rig
from city import cinema, fair, inside, kit, mall, places, rooms
from actclip import shot
from shots7 import hand_, rz_, turning

ez = acts.ease
joy = lambda q, b_: hand_(('Head', (q * (b_.hx + .06), b_.fy + .06, b_.chin + b_.HH * .5)), (-q * .2, .15, 1), (0, .7, -.2), (q, -.2, .1))          # hands clapped to the sides of the head
def lerp(K, f):
    """Eased value between keys [(frame, value)]."""
    if f <= K[0][0]: return K[0][1]
    for (a, u), (b, v) in zip(K, K[1:]):
        if f <= b: return u + (v - u) * ez((f - a) / (b - a))
    return K[-1][1]


def stage_hide(o, keys):
    for f, v in keys: o.hide_render = v; o.keyframe_insert('hide_render', frame=f)


def onbone(o, a, bone, pt):
    """A small thing that stays on a body part: pt in the space of rig.frame(bone)."""
    rig.up(); M = a.matrix_world @ rig.frame(a, bone) @ Matrix.Translation(pt) @ Matrix.Diagonal((*o.scale, 1)); o.parent = a; o.parent_type = 'BONE'; o.parent_bone = bone; o.matrix_world = M; rig.up()


@shot('cinema', 190, 'night')
def scare(s):
    """The last row but three: Brutus holds a bucket of popcorn, Bix keeps helping himself; the film screams; so does the popcorn."""
    z = .70; s.fz = s.o.z + z; hit = 94; a, bd, M = s.actor('brutus', (12.45, 19.8), 180, z); c, bc, Mc = s.actor('bix', (14.27, 19.8), 180, z)
    A = acts.seat(a, s.clips, s.at(12.45, 19.13).xy, 180 + s.rz, seat=s.fz + .45, depth=.54, floor=s.fz, left='lap', right='lap'); B = acts.seat(c, s.clips, s.at(14.27, 19.13).xy, 180 + s.rz, seat=s.fz + .45, depth=.54, floor=s.fz, left='lap', right='lap')
    a.matrix_world = Matrix.Translation((*A['mark'], s.fz)) @ rz_(180 + s.rz); c.matrix_world = Matrix.Translation((*B['mark'], s.fz)) @ rz_(180 + s.rz); rig.up(); sc_ = 2.1; k = kit.Batch('xlpop'); cinema.bucket(k, 0, 0, 0, sc_, False); k.cyl((0, 0, .008), .055 * sc_, .012, cinema.m_()['stripeW'], 16); o = k.done(coll='fx')
    k = kit.Batch('xlheap'); k.cyl((0, 0, .17 * sc_ * .86), .078 * sc_ * .93, .01, cinema.m_()['pop2'], 20); cinema.popcorn(k, 0, 0, .17 * sc_ * .88, 150, .13, .13, random.Random(3), .10, .017); heap = k.done(coll='fx'); base = s.at(12.45, 20.45, z + .92); R = rz_(s.rz)
    v3 = lambda *q: s.at(*q) - s.at(0, 0)
    def W(f): h = lerp([(0, 0), (hit, 0), (hit + 5, .26), (hit + 22, .12), (hit + 46, .0), (s.n, .0)], f); t = lerp([(0, 0), (hit, 0), (hit + 6, 24), (hit + 26, 8), (hit + 50, 0), (s.n, 0)], f); p = lerp([(0, 0), (hit, 0), (hit + 5, .10), (hit + 26, .13), (s.n, .13)], f); return Matrix.Translation(base + v3(0, p, h)) @ R @ Matrix.Rotation(math.radians(-t), 4, 'X')
    o.matrix_world = heap.matrix_world = W(0); rig.up(); L = {}
    for sd, q in (('l', -1), ('r', 1)): L[sd] = acts.clasp(a, sd, o, base + v3(q * .148, 0, .20), (0, 0, 1), v3(-q, 0, 0), 'post', .05)
    on = lambda sd: ('at', W, L[sd][0], 0, 0, 0, (1 if sd == 'l' else -1, -.55, .6)); s.scene.actor(a, base='Idle_Loop', path=lambda f: (*A['mark'], 180 + s.rz), sit=(-60, -30, A), left=[(0, on('l'))], right=[(0, on('r'))], fingers_l=[(0, L['l'][1])], fingers_r=[(0, L['r'][1])], touch=[('l', o.name), ('r', o.name)], bend=[(0, 4, 0, 0), (hit - 1, 6, 0, 0), (hit + 5, 3, 0, 1), (hit + 26, 3, 0, 0), (hit + 60, 3, 0, 0), (hit + 80, 3, 0, 2)],
        gaze=[(0, lambda f: s.at(13.2, 29, 3.6)), (hit + 34, lambda f: W(f).translation + Vector((0, 0, .3))), (hit + 72, lambda f: s.at(13.9, 19.5, 1.9))], mood=[(0, 'happy'), (hit, 'shocked'), (hit + 40, 'sad')])
    # Bix has the small one: right hand round it, left hand feeding, until the film screams
    hs = c.data.bones['upperarm_l'].head_local.z; inv = c.matrix_world.inverted(); s2 = 1.15; k = kit.Batch('smpop'); cinema.bucket(k, 0, 0, 0, s2, False); k.cyl((0, 0, .008), .055 * s2, .012, cinema.m_()['stripeW'], 16); o2 = k.done(coll='fx'); k = kit.Batch('smheap'); k.cyl((0, 0, .17 * s2 * .86), .078 * s2 * .93, .01, cinema.m_()['pop2'], 20); cinema.popcorn(k, 0, 0, .17 * s2 * .88, 60, .07, .07, random.Random(4), .05, .015); h2 = k.done(coll='fx'); b2 = s.at(14.27, 20.00, z + .78)
    def W2(f): h = lerp([(0, 0), (hit + 1, 0), (hit + 7, .01), (hit + 22, .02), (hit + 44, .02), (s.n, .02)], f); q = lerp([(0, 0), (hit + 1, 0), (hit + 7, -10), (hit + 24, -4), (hit + 50, 0)], f); return Matrix.Translation(b2 + Vector((0, 0, h))) @ R @ Matrix.Rotation(math.radians(q), 4, 'Y')
    o2.matrix_world = h2.matrix_world = W2(0); rig.up(); LR, GR = acts.clasp(c, 'r', o2, b2 + v3(.080, 0, .11), (0, 0, 1), v3(-1, 0, 0), 'post', .05); act = lambda p, h, t_, pole: dict(p=(None, inv @ s.at(*p)), hand=h, thumb=t_, pole=pole); top = z + .78 + .17 * s2; over = act((14.05, 19.79, top + .13), (-.60, -.60, -.30), (-.3, -.8, .5), (.8, .1, .5)); dip = act((14.09, 19.84, top + .10), (-.60, -.58, -.52), (-.3, -.9, .3), (.8, .1, .5)); mouth = hand_(('Head', (.10, bc.fy - .115, bc.chin + bc.HH * .10)), (-.78, .12, .60), (0, -.75, .65), (1, -.35, -.5))
    fly = hand_(('spine_02', (bc.TW / 2 + .17, bc.f - .16, hs + .40)), (.3, -.25, 1), (-1, 0, .1), (1, .3, -.2)); one = lambda g: [(g, over), (g + 7, dip), (g + 11, dip), (g + 17, over), (g + 27, mouth), (g + 33, mouth)]
    s.scene.actor(c, base='Idle_Loop', path=lambda f: (*B['mark'], 180 + s.rz), sit=(-60, -30, B), left=one(-4) + one(42) + [(hit - 6, over), (hit + 5, fly), (hit + 16, fly), (hit + 28, joy(1, bc)), (s.n, joy(1, bc))], right=[(0, ('at', W2, LR, 0, 0, 0, (-1, -.45, .3)))], fingers_l=[(0, 'relax'), (hit - 2, 'relax'), (hit + 5, 'open')], fingers_r=[(0, GR)], touch=[('r', o2.name)],
        bend=[(-4, 3, 0, 0), (hit - 1, 3, 0, 0), (hit + 6, -2, 0, 0), (hit + 30, 0, 0, 0), (s.n, 0, 0, 0)], gaze=[(0, lambda f: s.at(13.6, 29, 3.4)), (hit + 62, lambda f: s.at(12.6, 19.9, 2.2)), (hit + 78, lambda f: s.at(13.7, 24.0, 2.2))], mood=[(0, 'happy'), (30, 'smug'), (hit + 1, 'shocked'), (hit + 24, 'panic'), (hit + 66, 'suspicious'), (hit + 80, 'sad')])
    s.scene.prop(o2, (0, W2)); s.scene.prop(h2, (0, W2)); h2['load'] = 1; stage_hide(h2, [(0, False), (hit + 4, True)])
    s.scene.prop(o, (0, W)); s.scene.prop(heap, (0, W)); heap['load'] = 1; s.scene.bake(); stage_hide(heap, [(0, False), (hit + 3, True)]); d = s.at(0, 1) - s.at(0, 0); at = W(hit + 3) @ Vector((0, 0, .40)); cols = (0xfff4c8, 0xffe9a0, 0xfffbe8)
    [effects.scatter(W2(hit + 4) @ Vector((0, 0, .22)), hit + 4, s.n, 'chunk', cols, n, .020, speed=v, up=u, floor=s.fz - .35, seed=q, direction=(d.x, d.y), spread=1.4) for n, v, u, q in ((50, 1.4, 4.2, 15), (30, 2.2, 3.2, 16))]
    [effects.scatter(at, hit + 3, s.n, 'chunk', cols, n, sz, speed=v, up=u, floor=s.fz - .35, seed=q, direction=(d.x, d.y), spread=sp) for n, sz, v, u, q, sp in ((120, .026, 1.9, 4.6, 5, 1.2), (70, .021, 1.2, 5.6, 6, 1.5), (50, .028, 3.0, 3.4, 8, .9))]
    r = random.Random(5)
    for i in range(9): q = effects.spawn('chunk', effects.surf(cols[i % 3], .8), 'crumbs'); q.scale = [.022] * 3; s.sc.frame_set(hit + 24); w = a if i < 3 else c; b_ = bd if i < 3 else bc; onbone(q, w, 'Head', (r.uniform(-.7, .7) * b_.hx, r.uniform(-.10, .12), b_.chin + b_.HH * (1.0 if i < 3 else 1.17))); stage_hide(q, [(0, True), (hit + 22 + 2 * i, False)])
    l = bpy.data.lights.new('screenlight', 'AREA'); l.size = 5; ol = bpy.data.objects.new('screenlight', l); s.sc.collection.objects.link(ol); ol.location = s.at(13.5, 27.5, 4.2); ol.rotation_euler = (s.at(13.4, 19.6, 1.6) - ol.location).to_track_quat('-Z', 'Y').to_euler(); ol.visible_camera = False; r = random.Random(2)
    for f in range(0, s.n + 1, 3): q = 1 + .30 * r.uniform(-1, 1); w_ = f in range(hit - 1, hit + 20); l.energy = (520 if w_ else 190) * q; l.color = (1, .30, .22) if w_ else ((.62, .78, 1) if (f // 24) % 2 else (1, .86, .66)); l.keyframe_insert('energy', frame=f); l.keyframe_insert('color', frame=f)
    s.moving = []; s.camera([(0, (13.35, 23.5, 2.30), (13.25, 19.8, 1.70)), (hit - 4, (13.35, 22.9, 2.50), (13.25, 19.8, 1.64)), (hit + 5, (13.35, 22.75, 2.48), (13.25, 19.8, 1.84)), (s.n, (13.40, 22.5, 2.42), (13.30, 19.8, 1.66))], 24, lambda f: s.at(13.2, 20.0, 1.8), 4.0)


@shot('theatre', 226, 'night')
def bow(s):
    """Curtain up. Bix takes the applause standing on the trapdoor, which goes down while he is bowing."""
    s.fz = s.o.z + .25; tx, ty = 10.2, 22.6; arr = 60; dn, dz = (96, 164), -.70; t = bpy.data.objects['JOINT_theatre_trap']; W0 = t.matrix_world.copy(); drop = lambda f: dz * ez((f - dn[0]) / (dn[1] - dn[0]))
    for o in [bpy.data.objects[f'JOINT_theatre_curtain_{q}'] for q in 'LR']:
        for f in range(0, 61, 2): inside.set_joint(o, .84 * ez((f - 2) / 54)); o.keyframe_insert('scale', frame=f)
    for o in bpy.data.objects:
        if o.name.startswith('theatre_beam') or (o.type == 'LIGHT' and o.data.type == 'SPOT' and (o.location - s.at(17.4, 9.85, 4.35)).length < .5): o.hide_render = True
    a, bd, M = s.actor('bix', (tx, ty), 0, .25); plan = rig.entrance(a, s.clips, 0, s.n, s.at(13.9, 23.5).xy, s.at(tx, ty).xy, s.rz, arr); plan['floor'] = s.fz; hs = a.data.bones['upperarm_l'].head_local.z
    side = lambda q: hand_(('spine_02', (q * (bd.TW / 2 + .28), bd.f + .02, hs + .02)), (q, -.25, .12), (0, -.2, 1), (q, .4, -.6)); chest = hand_(('spine_02', (-.20, bd.f - .19, hs + .02)), (.90, -.10, .35), (0, -.3, 1), (-1, -.7, -.2)); back = hand_(('spine_02', (bd.TW / 2 + .20, .14, hs + .05)), (1, .35, .2), (0, -.2, 1), (1, .3, -.6)); high = lambda q, w=0: hand_(('spine_02', (q * (bd.TW / 2 + .07 + .05 * w), bd.f + .06, hs + .47)), (q * (.12 + .24 * w), -.12, 1), (-q, 0, .1), (q, .4, 0)); edge = lambda q: hand_(('spine_02', (q * (bd.TW / 2 + .02), bd.f - .30, hs + .16)), (-q * .1, -.8, .55), (-q, 0, .4), (q, .2, -.4))
    wv = lambda q: [(122 + 9 * i, high(q, i % 2)) for i in range(6)]
    s.scene.actor(a, plan=plan, left=[(arr - 14, None), (arr + 4, side(1)), (arr + 14, side(1)), (arr + 24, back), (108, back)] + wv(1) + [(186, edge(1)), (s.n, edge(1))], right=[(arr - 14, None), (arr + 4, side(-1)), (arr + 14, side(-1)), (arr + 26, chest), (108, chest)] + wv(-1) + [(186, edge(-1)), (s.n, edge(-1))], fingers_l=[(arr - 14, 'relax'), (arr + 4, 'open')], fingers_r=[(arr - 14, 'relax'), (arr + 4, 'open'), (arr + 24, 'flat'), (108, 'flat'), (118, 'open')],
        bend=[(arr - 2, 0, 0, 0), (arr + 8, -7, 0, 0), (arr + 16, -5, 0, 0), (arr + 32, 42, 0, 0), (102, 42, 0, 0), (120, -6, 0, 0), (168, -4, 0, 0), (180, 2, 0, 0)], crouch=[(arr + 16, 0), (arr + 32, .04), (102, .04), (118, 0)], gaze=[(0, lambda f: s.at(11.6, 14, 1.2)), (arr + 20, None), (112, lambda f: s.at(10.6, 14, 1.6)), (172, lambda f: s.at(11.2, 21.0, .28 + drop(f) * 0)), (194, lambda f: s.at(12.6, 22.5, 1.9))], mood=[(0, 'smug'), (arr, 'happy'), (arr + 22, 'smug'), (116, 'happy'), (172, 'shocked'), (194, 'sad')])
    YB = -88; mk = (12.75, 21.90); c, bc, Mc = s.actor('brutus', mk, YB, .25); pc = rig.entrance(c, s.clips, 0, s.n, s.at(18.1, 22.05).xy, s.at(*mk).xy, YB + s.rz, 168, depart=66); pc['floor'] = s.fz; hip = lambda q: hand_(('spine_02', (q * (bc.TW / 2 + .10), bc.f + .02, bc.L + .18)), (-q, -.2, -.3), (0, 0, 1), (q, .3, .1))
    s.scene.actor(c, plan=pc, left=[(168, None), (188, hip(1))], right=[(168, None), (190, hip(-1))], fingers_l=[(168, 'relax'), (186, 'fist')], fingers_r=[(168, 'relax'), (186, 'fist')], bend=[(164, 0, 0, 0), (184, 19, 0, 0), (s.n, 19, 0, 0)], gaze=[(0, lambda f: s.at(tx, 21.5, 1.2)), (150, lambda f: s.at(tx, ty, .7))], mood=[(0, 'happy'), (176, 'suspicious'), (204, 'happy')])
    T = lambda f: Matrix.Translation((0, 0, drop(f))) @ W0; s.scene.prop(t, (0, T)); s.scene.bake(); turning(s, a, 'lift', lambda f: Matrix.Translation(s.at(tx, ty, .25) + Vector((0, 0, drop(f))))); s.moving = [t.name]; s.off = {a.name: lambda f: f < 46, c.name: lambda f: f < 166}
    effects.spotlight(s.at(17.4, 9.85, 4.35), s.at(tx, ty, .26), 1.15, 900, (1, .94, .82), 0, s.n); s.camera([(0, (10.9, 15.3, 1.55), (10.7, 22.6, 1.35)), (arr, (10.8, 17.2, 1.42), (10.45, 22.6, 1.02)), (120, (10.8, 17.6, 1.30), (10.45, 22.6, .92)), (172, (10.95, 17.5, 1.22), (11.35, 22.7, 1.16)), (s.n, (11.05, 17.5, 1.20), (11.45, 22.7, 1.16))], 30, lambda f: s.at(tx, ty, .9), 4.0); s.key((8.4, 18.5, 3.6), (10.6, 22.6, 1.0), 60)


@shot('funland', 226, 'night')
def striker(s):
    """High striker: Bix gives everything with his fist and gets his own name; Brutus uses one finger."""
    s.fz = s.o.z + .195; X0, Y0 = 94.6, 55.0; pad = Vector((94.95, Y0, .175 + .34)); hit1, hit2 = 50, 158; p = bpy.data.objects['puck']; P0 = p.matrix_world.copy(); Y = -90; mk = (95.42, Y0 - .30); a, bd, M = s.actor('bix', mk, Y, .195); plan = rig.entrance(a, s.clips, 0, s.n, s.at(98.9, 53.6).xy, s.at(*mk).xy, Y, 32); plan['floor'] = s.fz; t_ = bpy.data.objects['tester']; Wt = t_.matrix_world.copy(); hs = a.data.bones['upperarm_l'].head_local.z
    for o in bpy.data.objects:
        if o.name.startswith('fair_mallet'): o.location += Vector((0, .10, 0))
    def up_(f):                                                                    # what the puck does: a shy hop for Bix, straight to the bell for Brutus
        if f < hit1: return 0.0
        if f < hit1 + 30: q = (f - hit1) / 30; return .64 * 4 * q * (1 - q)
        if f < hit2: return 0.0
        return 5.2 * (1 - (1 - min(1, (f - hit2) / 9)) ** 1.6) if f < hit2 + 9 else 5.2 - .05 * abs(math.sin((f - hit2 - 9) * .9)) * math.exp(-(f - hit2 - 9) / 8)
    K1 = acts.knuckles(a, 'r', t_, pad, (-.10, 0, -1), (-1, 0, 0)); F1 = lambda b_: ('at', Wt, K1, b_, 0, 0, (-1, .5, -.2)); cock = hand_(('spine_02', (-(bd.TW / 2 + .06), bd.f + .02, hs + .42)), (0, .05, 1), (.6, .5, 0), (-1, .5, .2)); ow = hand_(('spine_02', (-.23, bd.f - .14, hs - .06)), (.8, -.1, .5), (0, -.3, 1), (-1, 0, -.6)); hold_ = hand_(('spine_02', (.24, bd.f - .19, hs - .16)), (-.6, -.4, .5), (0, -.5, 1), (1, -.1, -.6)); joy = lambda q: hand_(('Head', (q * (bd.hx + .06), bd.fy + .06, bd.chin + bd.HH * .5)), (-q * .2, .15, 1), (0, .7, -.2), (q, -.2, .1))
    lb = hand_(('spine_02', (bd.TW / 2 + .20, .10, hs - .34)), (.25, .1, -1), (-.3, -1, 0), (1, .5, .2))
    st = acts.paces(a, lambda u: (mk[0] + 1.05 * u, mk[1] - 1.95 * u, Y + 58 * u), hit1 + 22, 6, 9, .05, 'r'); p0 = plan['path']
    def path(f): x, y, r = p0(f); q = st['path'](f); return x + q[0] - mk[0], y + q[1] - mk[1], r + q[2] - Y
    plan['path'] = path; en = st['end']
    s.scene.actor(a, plan=plan, feet=st['feet'], right=[(34, None), (hit1 - 6, cock), (hit1, F1(0), dict(arc=(0, 0, 0))), (hit1 + 4, F1(0), dict(linear=1, arc=(0, 0, 0))), (hit1 + 9, F1(.10), dict(arc=(0, 0, 0))), (hit1 + 20, ow), (en - 8, ow), (en + 8, None), (hit2 + 2, None), (hit2 + 12, joy(-1))], fingers_r=[(30, 'relax'), (hit1 - 8, 'fist'), (hit1 + 6, 'fist'), (hit1 + 16, 'open')], left=[(34, None), (hit1 - 7, lb), (hit1 + 8, lb), (hit1 + 20, hold_), (en - 8, hold_), (en + 8, None), (hit2 + 2, None), (hit2 + 12, joy(1))], fingers_l=[(34, 'relax'), (hit2 + 10, 'open')], crouch=[(36, 0), (hit1, .10), (hit1 + 10, .10), (hit1 + 22, 0)],
        bend=[(34, 0, 0, 0), (hit1 - 6, -10, 0, -8), (hit1, 32, 0, 12), (hit1 + 10, 30, 0, 12), (hit1 + 23, 5, 0, 0), (en, 0, 0, 0), (hit2 + 1, 0, 0, 0), (hit2 + 9, -9, 0, 0)], gaze=[(0, lambda f: pad), (hit1 + 3, lambda f: Vector((94.7, Y0, .8 + up_(f)))), (hit1 + 26, lambda f: Vector((95.3, 55, .6))), (en - 6, lambda f: Vector((95.9, 55.1, 1.9))), (hit2 + 1, lambda f: Vector((94.7, Y0, .8 + up_(f))))], mood=[(0, 'smug'), (hit1 - 8, 'rage'), (hit1 + 4, 'shocked'), (hit1 + 14, 'sad'), (en, 'suspicious'), (hit2 + 2, 'shocked')], touch=[('r', 'tester')])
    mb = (95.98, Y0 + .10); c, bc, Mc = s.actor('brutus', mb, Y, .195); pc = rig.entrance(c, s.clips, 0, s.n, (100.4, 55.75), mb, Y, 138, depart=48); pc['floor'] = s.fz; zs = c.data.bones['upperarm_l'].head_local.z; K2 = acts.poke(c, 'r', t_, Wt.inverted() @ (pad + Vector((.10, 0, 0))), Wt.to_3x3().inverted() @ Vector((-.42, 0, -1)), (0, 0, -1) if False else (-1, 0, .4)); F2 = lambda b_, z=0: ('at', Wt, K2, b_, 0, z, (-1, 0, .3)); show = hand_(('spine_02', (-(bc.TW / 2 + .06), bc.f - .46, zs - .05)), (.05, -.35, 1), (.5, .6, 0), (-1, 0, .3)); flex = lambda q: hand_(('spine_02', (q * (bc.TW / 2 + .10), bc.f + .02, bc.L + .20)), (-q, -.2, -.3), (0, 0, 1), (q, .3, .1))
    s.scene.actor(c, plan=pc, right=[(130, None), (hit2 - 14, show), (hit2 - 8, show), (hit2 - 3, F2(.0, .10), dict(arc=(-.34, -.16, .12))), (hit2, F2(0), dict(arc=(0, 0, 0))), (hit2 + 5, F2(0), dict(linear=1, arc=(0, 0, 0))), (hit2 + 16, show), (hit2 + 30, flex(-1))], fingers_r=[(128, 'relax'), (hit2 - 16, 'point'), (hit2 + 18, 'point'), (hit2 + 28, 'fist')], left=[(hit2 + 12, None), (hit2 + 30, flex(1))], fingers_l=[(hit2 + 12, 'relax'), (hit2 + 26, 'fist')], crouch=[(134, 0), (hit2 - 2, .20), (hit2 + 5, .20), (hit2 + 18, 0)],
        bend=[(130, 0, 0, 0), (hit2 - 10, 2, 0, 0), (hit2, 34, 0, 14), (hit2 + 5, 34, 0, 14), (hit2 + 20, -3, 0, 0)], gaze=[(0, lambda f: Vector((95, 55, .8))), (hit2 - 18, lambda f: Vector((96.4, 53.0, 1.1))), (hit2 - 8, lambda f: pad), (hit2 + 6, lambda f: Vector((94.7, Y0, 5.6))), (hit2 + 34, lambda f: Vector((93.4, 51.6, 1.5)))], mood=[(0, 'neutral'), (124, 'happy'), (hit2 + 10, 'shocked'), (hit2 + 28, 'happy')], touch=[('r', 'tester')])
    s.scene.prop(p, (0, lambda f: Matrix.Translation((0, 0, up_(f))) @ P0)); s.scene.bake(); s.moving = ['puck']; s.off = {a.name: lambda f: f < 14 or hit2 < f < hit2 + 34, c.name: lambda f: f < 122 or hit2 < f < hit2 + 34}; b = Vector((94.75, Y0, 6.3)); view = (1, -.4, -.3)
    effects.dust((95.1, Y0, .54), hit1, .35); effects.dust((95.1, Y0, .54), hit2, .7); effects.sparks(b, hit2 + 9, 2.2, 22, view=view); effects.glint(b + Vector((.3, 0, .3)), hit2 + 9, .5, view=view, beats=2); effects.confetti((95.3, Y0, 6.5), hit2 + 10, s.n, 120, .05, s.fz, up=3.0, speed=2.2); rides(s)
    A = [(0, (91.9, 51.2, 1.50), (96.3, 54.7, 1.10)), (hit1 - 3, (92.9, 52.0, 1.30), (95.75, 54.7, .92)), (hit1 - 2, (99.2, 52.5, 1.15), (95.2, 54.9, 1.25)), (hit1 + 24, (99.0, 52.6, 1.10), (95.1, 54.9, 1.35)), (hit1 + 25, (92.9, 51.9, 1.30), (95.9, 54.5, .95)), (hit2 - 3, (91.9, 50.9, 1.45), (96.0, 54.5, 1.30))]          # neighbouring frames = a cut
    s.camera(A + [(hit2 - 2, (101.2, 53.1, 1.10), (95.2, 54.95, 1.55)), (hit2 + 1, (101.2, 53.1, 1.10), (95.2, 54.95, 1.70)), (hit2 + 10, (101.2, 53.1, 1.10), (95.1, 54.95, 4.75)), (hit2 + 25, (101.1, 53.1, 1.10), (95.1, 54.95, 4.85)), (hit2 + 26, (92.2, 51.0, 1.35), (96.0, 54.4, 1.32)), (s.n, (92.5, 51.3, 1.35), (96.0, 54.4, 1.32))], 28, lambda f: Vector((95.7, 54.6, 1.4)), 5.6); s.key((92.6, 50.2, 3.6), (95.8, 54.6, 1.0), 170); s.key((99.5, 52.2, 3.4), (95.6, 54.8, 1.2), 90)


def rides(s, rate=1.6):
    """The fair is running: wheel, horses, ducks, candy floss and the lamps that chase each other."""
    for n, v in (('ferris', rate), ('carousel', 14.0)):
        o = bpy.data.objects.get(n)
        if o:
            for f in range(0, s.n + 1, 2): places.turn(o, v * f / 24); [q.keyframe_insert('rotation_euler', frame=f) for q in [o] + [k for k in o.children if k.get('hang')]]; [k.keyframe_insert('location', frame=f) for k in o.children if 'bob' in k]
    for f in range(0, s.n + 1): fair.ducks(f / 24); [(q.keyframe_insert('location', frame=f), q.keyframe_insert('rotation_euler', frame=f)) for q in bpy.data.objects if 'duck' in q]
    for q in bpy.data.objects:
        if 'spin' in q: [(setattr(q, 'rotation_euler', (0, 0, f * .55)), q.keyframe_insert('rotation_euler', frame=f)) for f in range(0, s.n + 1, 2)]
    places.chase(0, s.n)


@shot('funland', 168)
def wheel(s):
    """Up in the wheel: Brutus enjoys the view, Bix finds out how high it is."""
    s.fz = s.o.z + .62; O = Vector((117.5, 62.5, .155 + 13.95)); w = bpy.data.objects['ferris']; cb = bpy.data.objects['cabin_06']; A0, A1 = 164.0, 190.0; ang = lambda f: A0 + (A1 - A0) * f / s.n; places.turn(w, 0); rig.up(); C0 = cb.matrix_world.translation.copy(); rz = -38
    Q = lambda x, y, z=0.0: Vector((O.x + math.cos(math.radians(rz)) * x - math.sin(math.radians(rz)) * y, O.y + math.sin(math.radians(rz)) * x + math.cos(math.radians(rz)) * y, z))
    a, bd, M = s.actor('brutus', (117.5, 62.5), 0, .62); A = acts.seat(a, s.clips, Q(1.33, 0).xy, rz - 90, seat=s.fz + .46 - .012, depth=.46, floor=s.fz, left='lap', right='lap'); c, bc, Mc = s.actor('bix', (117.5, 62.5), 0, .62); B = acts.seat(c, s.clips, Q(-1.33, 0).xy, rz + 90, seat=s.fz + .46 - .012, depth=.46, floor=s.fz, left='lap', right='lap'); hs = c.data.bones['upperarm_l'].head_local.z; zs = a.data.bones['upperarm_l'].head_local.z
    air = lambda q, k=0: hand_(('spine_02', (q * (bd.TW / 2 - .10), bd.f - .10 - .05 * k, zs + .74)), (q * (.05 + .1 * k), -.1, 1), (-q, 0, .1), (q, .4, 0)); grab = lambda q: hand_(('spine_02', (q * (bc.TW / 2 - .10), bc.f - .27, hs - .13)), (-q * .85, -.35, .3), (0, -.3, 1), (q, .1, -.7)); look_ = lambda f: Vector((60, 40, -8))
    glee = lambda q: hand_(('spine_02', (q * (bd.TW / 2 - .14), bd.f - .40, zs - .24)), (-q * .35, -.55, .75), (-q * .8, .1, .5), (q, .1, -.4))
    rest = lambda q: hand_(('spine_02', (q * (bd.TW / 2 - .04), bd.f - .47, zs - .50)), (-q * .25, -.80, -.45), (-q * .9, .1, .35), (q, .3, -.2))
    # both open towards the view, which is where the camera hangs: the near arms stay low, only the far ones go up
    s.scene.actor(a, base='Idle_Loop', path=lambda f: (*A['mark'], rz - 90), sit=(-60, -30, A), left=[(0, rest(1))], right=[(0, rest(-1)), (24, rest(-1)), (36, glee(-1))] + [(46 + 11 * i, air(-1, i % 2)) for i in range(5)] + [(108, glee(-1)), (124, rest(-1))], fingers_r=[(24, 'relax'), (36, 'fist'), (46, 'open'), (104, 'fist'), (120, 'relax')], bend=[(0, 0, 0, 8), (24, 0, 0, 12), (46, -6, 0, 16), (92, -6, 0, 16), (112, 1, 0, 12)], gaze=[(0, lambda f: Q(-3, -9, 3)), (106, lambda f: Q(-1.0, -1.3, 1.5)), (134, lambda f: Q(-2, -9, 3.4))], mood=[(0, 'happy'), (112, 'suspicious'), (136, 'happy')])
    s.scene.actor(c, base='Idle_Loop', path=lambda f: (*B['mark'], rz + 90), sit=(-60, -30, B), left=[(38, None), (48, grab(1)), (66, grab(1)), (78, joy(1, bc))], right=[(38, None), (50, grab(-1))], fingers_l=[(38, 'relax'), (46, 'fist'), (66, 'fist'), (76, 'open')], fingers_r=[(38, 'relax'), (46, 'fist')], bend=[(0, 0, 0, -10), (20, 2, -3, -12), (36, 2, -3, -12), (44, -8, 0, -14), (86, -6, 0, -18), (104, 0, 0, -18)], gaze=[(0, lambda f: Q(4, -8, 2)), (18, lambda f: Q(.4, -4.0, -3)), (42, lambda f: Q(1.2, -1.5, 2.2)), (64, lambda f: Q(1.0, -7, 1.4)), (112, lambda f: Q(1.2, -1.2, 1.9)), (138, lambda f: Q(.8, -7, 1.2))], mood=[(0, 'smug'), (22, 'shocked'), (46, 'panic'), (114, 'suspicious'), (140, 'panic')])
    s.scene.bake(); sway = lambda f: 2.2 * math.sin(f * .16)
    def Wc(f): r = math.radians(ang(f)); q = 11 * .955; p = Vector((q * math.sin(math.pi + r), 0, q * math.cos(math.pi + r))); return Matrix.Translation(O) @ rz_(rz) @ Matrix.Translation(p) @ Matrix.Rotation(math.radians(sway(f)), 4, 'Y')
    for f in range(s.n + 1): places.turn(w, ang(f)); cb.rotation_euler[1] += math.radians(sway(f)); [q.keyframe_insert('rotation_euler', frame=f) for q in [w] + [k for k in w.children if k.get('hang')]]
    s.sc.frame_set(0); base = Matrix.Translation(C0) @ rz_(rz); s.cabin = (cb, Wc, base)
    for x, key in ((a, 'rideA'), (c, 'rideC')):
        e = bpy.data.objects.new(key, None); s.sc.collection.objects.link(e); e.rotation_mode = 'QUATERNION'; e.matrix_world = base; rig.up(); inv = base.inverted(); x.parent = e; x.matrix_parent_inverse = inv
        for r in [q for q in bpy.data.objects if q.name in (x.get('rest') or '').split(',')]: m_ = r.matrix_world.copy(); r.parent = e; r.matrix_parent_inverse = inv; r.matrix_world = m_
        for f in range(s.n + 1): l, q, _ = Wc(f).decompose(); e.location, e.rotation_quaternion = l, q; e.keyframe_insert('location', frame=f); e.keyframe_insert('rotation_quaternion', frame=f)
    l = bpy.data.lights.new('cabinfill', 'AREA'); l.size, l.energy, l.color = 1.6, 55, (1, .93, .84); ol = bpy.data.objects.new('cabinfill', l); s.sc.collection.objects.link(ol); ol.visible_camera = False; e = bpy.data.objects['rideA']; s.sc.frame_set(0); q0 = Wc(0) @ Vector((.1, -2.9, -.55)); q1 = Wc(0) @ Vector((0, 0, -1.45)); ol.parent = e; ol.matrix_parent_inverse = e.matrix_world.inverted(); ol.location = q0; ol.rotation_euler = (q1 - q0).to_track_quat('-Z', 'Y').to_euler()          # the shade of the roof would swallow the faces
    import bmesh                                                                  # wild wall: the rim between the camera and the cabin leaves for this shot
    m_ = w.data.copy(); w.data = m_; b_ = bmesh.new(); b_.from_mesh(m_); bmesh.ops.delete(b_, geom=[q for q in b_.faces if q.calc_center_median().y < -1.55], context='FACES'); b_.to_mesh(m_); b_.free()
    s.moving = [o.name for o in w.children] + ['ferris']; V = lambda f, x, y, z: Wc(f) @ Vector((x, y, z)); loc_ = lambda v: tuple(v - s.o); s.near = lambda *k, **q: []
    s.camera([(0, lambda f: loc_(V(f, .9, -4.6, -.95)), lambda f: loc_(V(f, 0, .1, -1.55))), (60, lambda f: loc_(V(f, .55, -3.7, -.98)), lambda f: loc_(V(f, -.02, .1, -1.50))), (s.n, lambda f: loc_(V(f, .1, -3.3, -1.00)), lambda f: loc_(V(f, -.05, .1, -1.50)))], 26, lambda f: V(f, 0, -.4, -1.6), 5.6); places.chase(0, s.n)


@shot('mall', 232)
def climb(s):
    """Bix runs up the escalator that comes down; the escalator has more patience."""
    s.fz = s.o.z; G_ = lambda f, x, y, z: s.at(x, y, z - bod(f)[1]); cx = mall.CX + 1.12; v = .5 / 24; TR = mall.TR; mall.run(0, s.n); st = [o for o in bpy.data.objects if 'escstep' in o and o['dir'] < 0]; tired = 138; y0 = mall.EY0 + 3.2; bx_ = mall.CX - 1.12; up_ = lambda f: mall.EY0 + TR * 1.5 + v * f
    # treads of this flight, by number: middle at frame f (they travel towards the bottom)
    ty = lambda k, f: mall.EY0 + TR * (k + .5) - v * f; tz = lambda k, f: mall.ramp(ty(k, f)); T = TR / v; a, bd, M = s.actor('bix', (cx, y0), 180); base = {sd: a.data.bones[f'foot_{sd}'].head_local.copy() for sd in 'lr'}; k0 = round((y0 - mall.EY0) / TR - .5)
    def tread(sd, f):
        """(tread before, tread after, share of the swing) of one shoe: one tread per beat, left first."""
        n_ = tired // T; u = f / T - (0 if sd == 'l' else .5); j = math.floor(u); w = min(1.0, (u - j) / .5); lim = n_ - (0 if sd == 'l' else 0); return (k0 + j, k0 + j + 1, w) if j < lim else (k0 + lim, k0 + lim, 0)
    toe = TR / 2 - .012 - .206                                                      # the toe stops short of the next riser, the heel hangs over the edge
    def foot(sd, f): i, j, w = tread(sd, f); e = ez(w); y = ty(i, f) * (1 - e) + ty(j, f) * e + toe; z = tz(i, f) * (1 - ez(min(1, w * 1.7))) + tz(j, f) * ez(min(1, w * 1.7)) + .055 * math.sin(math.pi * w); return y, z
    raw = [((foot('l', f)[0] + foot('r', f)[0]) / 2, min(foot('l', f)[1], foot('r', f)[1]) + .30 * abs(foot('l', f)[1] - foot('r', f)[1])) for f in range(-14, s.n + 15)]; g = np.exp(-.5 * (np.arange(-14, 15) / 4.5) ** 2); g /= g.sum(); by, bz = [np.convolve([r[i] for r in raw], g, 'valid') for i in (0, 1)]; bod = lambda f: (float(by[max(0, min(s.n, f))]), float(bz[max(0, min(s.n, f))]))
    path = lambda f: (*s.at(cx, bod(f)[0]).xy, 180 + s.rz); feet = lambda f: {sd: Vector((0, -(foot(sd, f)[0] - bod(f)[0]), foot(sd, f)[1] - bod(f)[1])) for sd in 'lr'}; hs = a.data.bones['upperarm_l'].head_local.z
    pump = lambda q, k: hand_(('spine_02', (q * (bd.TW / 2 + .12), bd.f - (.22 if k else -.10), hs - (.08 if k else .30))), (-q * .15, -.75 if k else -.2, .7 if k else -.7), (-q * .3, .4, .6), (q, .7, -.5)); knee = lambda q: hand_(('spine_02', (q * (bd.TW / 2 + .13), bd.f - .17, hs - .46)), (0, -.35, -.95), (-q * .3, -.9, .3), (q, .5, .1)); fan = joy(-1, bd); H = T / 2; hs_ = lambda q: [(H * i, pump(q, (i + (q > 0)) % 2)) for i in range(int(tired / H) + 1)]
    s.scene.actor(a, base='Idle_Loop', path=path, feet=feet, left=hs_(1) + [(tired + 16, knee(1)), (s.n - 40, knee(1)), (s.n - 24, None)], right=hs_(-1) + [(tired + 16, knee(-1)), (tired + 34, knee(-1)), (tired + 46, fan), (tired + 58, fan), (tired + 72, None)], fingers_l=[(0, 'fist'), (tired + 4, 'fist'), (tired + 14, 'open')], fingers_r=[(0, 'fist'), (tired + 4, 'fist'), (tired + 14, 'open')], bend=[(0, 13, 0, 0), (60, 15, 0, 0), (tired - 10, 19, 0, 0), (tired + 14, 27, 0, 0), (tired + 34, 24, 0, 0), (tired + 50, 4, 0, 0)], crouch=[(0, .03), (tired, .03), (tired + 14, .05), (tired + 40, .01)],
        gaze=[(0, lambda f: G_(f, cx, 18.5, 5.4)), (58, lambda f: G_(f, bx_, up_(f), mall.ramp(up_(f)) + 2.0)), (112, lambda f: G_(f, cx, 18.5, 5.2)), (tired + 6, lambda f: G_(f, cx, bod(f)[0] + .9, bod(f)[1] + .2)), (tired + 46, lambda f: G_(f, bx_, up_(f), mall.ramp(up_(f)) + 2.0))], mood=[(0, 'smug'), (30, 'happy'), (62, 'suspicious'), (112, 'angry'), (tired, 'tired'), (tired + 52, 'sad')])
    # Brutus takes the other one: stands, holds the rails, goes up
    c = cast.build('brutus'); bc = rig.prepare(c); rig.up(); s.who.append(c); bx = mall.CX - 1.12; k1 = 1; up_y = lambda f: mall.EY0 + TR * (k1 + .5) + v * f; lift_ = lambda f: mall.ramp(up_y(f)); Yb = lambda f: up_y(f) + TR / 2 - .012 - .302; zs = c.data.bones['upperarm_l'].head_local.z; G2 = lambda f, x, y, z: s.at(x, y, z - lift_(f))
    def rail(sd):                                                                  # the rubber moves with the treads, so the hand keeps its place on it
        q = 1 if sd == 'l' else -1; dy = .42; sl = lambda f: mall.ramp(Yb(f) + dy) - lift_(f); return lambda f: dict(p=(None, Vector((q * .94, -dy, 1.04 + .19 + sl(f)))), hand=(0, -.86, -.45 + .5 * min(1, max(0, (mall.ramp(Yb(f) + .5) - mall.ramp(Yb(f) - .1)) / .4))), thumb=(-q, -.1, .1), pole=(q, .0, .15))
    wave = lambda k: hand_(('spine_02', (-(bc.TW / 2 + .10 + .12 * k), bc.f - .16, zs + .52)), (-.10 - .25 * k, -.15, 1), (1, 0, .1), (-1, .3, -.3)); RL = [(f, rail('l')(f), dict(linear=1, arc=(0, 0, 0))) for f in range(0, s.n + 1, 4)]; RR = [(f, rail('r')(f), dict(linear=1, arc=(0, 0, 0))) for f in range(0, s.n + 1, 4)]; w0 = 84
    s.scene.actor(c, base='Idle_Loop', path=lambda f: (*s.at(bx, Yb(f)).xy, 180 + s.rz), left=RL, right=[q for q in RR if q[0] <= w0] + [(w0 + 14 + 8 * i, wave(i % 2)) for i in range(6)] + [q for q in RR if q[0] >= w0 + 72], fingers_l=[(0, 'open')], fingers_r=[(0, 'open')], bend=[(0, 2, 0, 0), (w0, 2, 0, 0), (w0 + 14, 0, 0, -6), (w0 + 60, 0, 0, -6), (w0 + 76, 2, 0, 0)],
        gaze=[(0, lambda f: G2(f, bx, 20, 6.0)), (44, lambda f: G2(f, cx, bod(f)[0], bod(f)[1] + 1.0)), (w0 + 66, lambda f: G2(f, bx, 20, 6.0)), (w0 + 96, lambda f: G2(f, cx, bod(f)[0], bod(f)[1] + 1.0))], mood=[(0, 'happy'), (46, 'suspicious'), (w0, 'happy')])
    s.scene.bake(); turning(s, a, 'ride', lambda f: Matrix.Translation(Vector((0, 0, bod(f)[1])))); a.matrix_parent_inverse = Matrix(); turning(s, c, 'ride2', lambda f: Matrix.Translation(Vector((0, 0, lift_(f))))); c.matrix_parent_inverse = Matrix(); s.moving = [o.name for o in bpy.data.objects if 'escstep' in o] + ['mall_escal']; s.off = {a.name: lambda f: True, c.name: lambda f: True}
    for f in range(20, tired + 60, 26): effects.sweat(lambda t, a=a: a.matrix_world @ rig.frame(a, 'Head') @ Vector((0, 0, bd.chin + bd.HH * .8)), f, -1, 3, .022, view=tuple(s.at(-1, -.6) - s.at(0, 0))) if f > 60 else None
    s.camera([(0, (mall.CX + .55, 15.6, 5.35), (mall.CX + .45, 11.9, 2.75)), (70, (mall.CX + .30, 16.2, 5.75), (mall.CX + .15, 12.1, 2.85)), (tired, (mall.CX + .10, 17.4, 6.45), (mall.CX - .02, 12.6, 3.00)), (s.n, (mall.CX + .02, 18.6, 6.95), (mall.CX - .05, 12.8, 3.05))], 25, lambda f: s.at(cx, bod(f)[0], bod(f)[1] + 1.0), 5.0)


@shot('bakery', 220)
def icing(s):
    """The confectioner looks away; one finger, one lick; the magnifying glass finds the hole and then the thief."""
    s.fz = s.o.z; tx, ty = 6.2, 9.08; Y = 180; mk = (6.52, 8.19); arr = 62; dab, out, lick = 92, 102, 122; see = 146; a, bd, M = s.actor('bix', mk, Y); plan = rig.entrance(a, s.clips, 0, s.n, s.at(8.7, 7.62).xy, s.at(*mk).xy, Y + s.rz, arr); plan['floor'] = s.fz; hs = a.data.bones['upperarm_l'].head_local.z; cake = bpy.data.objects['JOINT_bakery_turntable']; side = s.at(6.24, ty - .213 - .20, 1.15)
    inv = cake.matrix_world.inverted(); K = acts.poke(a, 'l', cake, inv @ side, cake.matrix_world.to_3x3().inverted() @ (s.at(-.12, 1, -.12) - s.at(0, 0) - Vector((0, 0, s.o.z)) * 0).normalized(), (0, 0, -1)); Wc = cake.matrix_world.copy(); at = lambda b_: ('at', Wc, K, b_, 0, 0, (1, .3, -.5)); chest = lambda q: hand_(('spine_02', (q * (bd.TW / 2 - .05), bd.f - .145, hs - .20)), (-q * .45, -.75, -.45), (-q * .1, -.45, .9), (q, .3, -.3)); up1 = hand_(('spine_02', (bd.TW / 2 + .13, bd.f + .11, hs + .46)), (-.05, -.25, 1), (-.8, .5, 0), (1, .2, -.4)); mouth = hand_(('Head', (.16, bd.fy - .085, bd.chin + bd.HH * .02)), (-.52, .35, .80), (.2, -.8, .5), (.8, -.3, -1))
    sb = acts.paces(a, lambda u: (0, -.24 * u, 0), out + 2, 2, 11, .045, 'r'); p0 = plan['path']; dy = (s.at(0, 1) - s.at(0, 0)).xy; plan['path'] = lambda f: (lambda q, u: (q[0] - dy.x * .24 * u, q[1] - dy.y * .24 * u, q[2]))(p0(f), sb['u'](f))
    BK = acts.paces(a, lambda u: (0, .24 * u, 0), out + 2, 2, 11, .045, 'r')          # actor space: backwards is +y
    s.scene.actor(a, plan=plan, feet=BK['feet'], left=[(0, chest(1)), (arr - 40, chest(1)), (arr - 20, up1), (dab - 14, up1), (dab - 6, at(.12), dict(arc=(0, .05, .10))), (dab, at(0), dict(arc=(0, 0, 0))), (dab + 4, at(-.08), dict(linear=1, arc=(0, 0, 0))), (out + 4, at(.14), dict(arc=(0, 0, 0))), (out + 14, up1), (lick - 7, up1), (lick, hand_(('spine_02', (bd.TW / 2 + .06, bd.f - .15, hs + .25)), (-.20, -.35, 1), (-.8, .4, .2), (1, .1, -.6))), (lick + 7, mouth, dict(arc=(.06, -.10, .06))), (see + 32, mouth), (see + 46, chest(1))], fingers_l=[(0, 'relax'), (arr - 24, 'point'), (see + 34, 'point'), (see + 44, 'relax')], right=[(0, chest(-1)), (arr - 40, chest(-1)), (arr - 20, None), (see + 34, None), (see + 46, chest(-1))], crouch=[(0, .04), (arr - 6, .04), (arr + 8, 0)],
        bend=[(0, 13, 0, 0), (arr - 4, 9, 0, 0), (dab - 6, 12, 0, -8), (dab + 4, 13, 0, -10), (out + 12, 0, 0, 0), (see + 10, -3, 0, 0)], gaze=[(0, lambda f: s.at(6.2, 10.3, 1.5)), (34, lambda f: s.at(6.2, 9, 1.1)), (arr - 6, lambda f: s.at(6.2, 10.3, 1.6)), (dab - 12, lambda f: Vector(side)), (out + 10, lambda f: a.matrix_world @ a.pose.bones['hand_l'].matrix.translation + Vector((0, 0, .15))), (lick - 8, lambda f: s.at(4.3, 9.4, 1.5)), (see + 12, lambda f: s.at(6.2, 10.2, 1.5)), (see + 40, lambda f: s.at(4.6, 9.4, 2.3))], mood=[(0, 'suspicious'), (dab - 14, 'scheming'), (out + 8, 'happy'), (lick + 4, 'smug'), (see + 13, 'shocked'), (see + 42, 'neutral')], touch=[('l', cake.name)])
    # confectioner: back turned at the oven side, then round to the table with his magnifier
    YC = 0; mc = (6.10, 10.26); c = cast.build('confeiteiro'); bc = rig.prepare(c); c.matrix_world = Matrix.Translation(s.at(*mc)) @ rz_(YC + s.rz); rig.up(); s.who.append(c); st = acts.paces(c, lambda u: (*s.at(mc[0], mc[1] + .22 * (1 - u)).xy, s.rz + 158 * (1 - u)), 104, 4, 11, .05, 'l'); zs = c.data.bones['upperarm_l'].head_local.z; lens = [o for o in c.children if o.get('held')]; print('   tools', [(o.name, o.get('held')) for o in lens], 'round at', st['end'])
    far_ = hand_(('spine_02', (-.26, bc.f - .30, zs - .12)), (.10, -.55, .85), (.6, .5, .3), (-1, .1, -.6)); near_ = hand_(('spine_02', (-.13, bc.f - .43, zs + .10)), (.12, -.55, .85), (.6, .5, .3), (-1, -.1, -.5)); ho = hand_(('spine_02', (bc.TW / 2 + .06, bc.f - .10, zs + .30)), (.15, -.35, 1), (-1, 0, .1), (1, .3, -.4)); rest_ = hand_(('spine_02', (bc.TW / 2 - .02, bc.f - .24, zs - .22)), (-.3, -.85, .3), (0, 0, 1), (1, .3, -.5))
    s.scene.actor(c, base='Idle_Loop', path=st['path'], feet=st['feet'], right=[(0, far_), (st['end'], far_), (see - 2, near_), (see + 24, near_), (see + 40, far_)], left=[(0, rest_), (see + 2, rest_), (see + 11, ho), (see + 34, ho), (see + 50, rest_)], fingers_l=[(0, 'relax'), (see + 4, 'open')], bend=[(0, 5, 0, 0), (st['end'], 2, 0, 0), (see - 2, 17, 0, 0), (see + 8, 17, 0, 0), (see + 14, -8, 0, 0), (see + 40, 7, 0, 0)], gaze=[(0, lambda f: s.at(6.4, 11.6, 1.2)), (st['end'] - 16, lambda f: s.at(6.2, 9.0, 1.2)), (see + 20, lambda f: s.at(6.38, 8.2, 1.15))], mood=[(0, 'happy'), (see - 8, 'suspicious'), (see + 8, 'shocked'), (see + 34, 'angry')])
    s.scene.bake()
    # the dent and what sticks to the finger
    f_ = effects.surf(0xf49ac1, .55); b = kit.Batch('dent'); b.ball((0, 0, 0), .024, kit.plain('i_sponge2', 0xe8b978, .9, bump=.6, bscale=60), 16, 10, .8); o = b.done(coll='fx'); o['fx'] = 'dent'; o.matrix_world = Matrix.Translation(side + (s.at(0, 1) - s.at(0, 0)) * .012); stage_hide(o, [(0, True), (dab + 3, False)]); b = kit.Batch('blob'); [b.ball(p, r, f_, 12, 8) for p, r in (((0, 0, 0), .019), ((.012, .004, .010), .012), ((-.010, 0, .012), .011))]; q = b.done(coll='fx'); q['fx'] = 'blob'; s.sc.frame_set(dab + 3); rig.up(); tip = side + (s.at(0, 1) - s.at(0, 0)) * -.004; H = a.matrix_world @ a.pose.bones['hand_l'].matrix; q.parent = a; q.parent_type = 'BONE'; q.parent_bone = 'hand_l'; q.matrix_world = Matrix.Translation(tip); stage_hide(q, [(0, True), (dab + 4, False), (lick + 8, True)])
    s.moving = []; s.off = {a.name: lambda f: f < 14, c.name: lambda f: f < 130}; s.camera([(0, (3.75, 9.60, 1.76), (6.75, 8.75, 1.10)), (arr, (4.10, 9.15, 1.62), (6.35, 8.70, 1.10)), (dab - 4, (4.20, 9.05, 1.48), (6.25, 8.70, 1.10)), (out + 2, (4.20, 9.10, 1.52), (6.25, 8.66, 1.08)), (see - 1, (3.90, 9.35, 1.72), (6.30, 8.85, 1.12)), (see, (8.15, 7.05, 1.62), (6.20, 9.40, 1.24)), (see + 26, (8.02, 7.15, 1.60), (6.18, 9.50, 1.28)), (see + 27, (3.92, 9.45, 1.74), (6.25, 8.95, 1.14)), (s.n, (3.95, 9.50, 1.74), (6.25, 8.97, 1.14))], 24, lambda f: s.at(6.3, 8.7, 1.1), 4.0); s.key((4.0, 8.0, 2.6), (6.3, 8.9, 1.1), 45)


if __name__ == '__main__':
    KEEP = ('scare', 'bow', 'striker', 'wheel', 'climb', 'icing'); [actclip.X.pop(k) for k in list(actclip.X) if k not in KEEP]; actclip.main()
