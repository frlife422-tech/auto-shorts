"""Stage 6C: cinema, theatre, mall, bakery and fair in use. Same commands as actclip.py: python3 shots8.py gate|strip|render <shot> <place.blend> …"""
import math, random, sys
import bpy, numpy as np
from mathutils import Matrix, Vector
import actclip, acts, cast, effects, figure_rig as rig
from city import cinema, fair, inside, kit, mall, places, rooms
from actclip import shot
from shots7 import hand_, rz_, turning

ez = acts.ease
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
    rig.up(); M = a.matrix_world @ rig.frame(a, bone) @ Matrix.Translation(pt); o.parent = a; o.parent_type = 'BONE'; o.parent_bone = bone; o.matrix_world = M; rig.up()


@shot('cinema', 190, 'night')
def scare(s):
    """The last row but three: Brutus holds a bucket of popcorn, Bix keeps helping himself; the film screams; so does the popcorn."""
    z = .70; s.fz = s.o.z + z; hit = 94; a, bd, M = s.actor('brutus', (12.575, 19.8), 180, z); c, bc, Mc = s.actor('bix', (13.90, 19.8), 180, z)
    A = acts.seat(a, s.clips, s.at(12.575, 19.13).xy, 180 + s.rz, seat=s.fz + .45, depth=.54, floor=s.fz, left='lap', right='lap'); B = acts.seat(c, s.clips, s.at(13.90, 19.13).xy, 180 + s.rz, seat=s.fz + .45, depth=.54, floor=s.fz, left='lap', right='lap')
    a.matrix_world = Matrix.Translation((*A['mark'], s.fz)) @ rz_(180 + s.rz); c.matrix_world = Matrix.Translation((*B['mark'], s.fz)) @ rz_(180 + s.rz); rig.up(); sc_ = 2.1; k = kit.Batch('xlpop'); cinema.bucket(k, 0, 0, 0, sc_, False); k.cyl((0, 0, .008), .055 * sc_, .012, cinema.m_()['stripeW'], 16); o = k.done(coll='fx')
    k = kit.Batch('xlheap'); k.cyl((0, 0, .17 * sc_ * .86), .078 * sc_ * .93, .01, cinema.m_()['pop2'], 20); cinema.popcorn(k, 0, 0, .17 * sc_ * .88, 150, .13, .13, random.Random(3), .10, .017); heap = k.done(coll='fx'); base = s.at(12.98, 20.16, z + .74); R = rz_(s.rz)
    def W(f): h = lerp([(0, 0), (hit, 0), (hit + 5, .46), (hit + 22, .20), (hit + 46, .10), (s.n, .10)], f); t = lerp([(0, 0), (hit, 0), (hit + 6, 34), (hit + 26, 10), (hit + 50, -24), (s.n, -24)], f); return Matrix.Translation(base + Vector((0, 0, h))) @ R @ Matrix.Rotation(math.radians(-t), 4, 'X')
    o.matrix_world = heap.matrix_world = W(0); rig.up(); v3 = lambda *q: s.at(*q) - s.at(0, 0); L = {}
    for sd, q in (('l', -1), ('r', 1)): L[sd] = acts.clasp(a, sd, o, base + v3(q * .148, 0, .20), (0, 0, 1), v3(-q, 0, 0), 'post', .05)
    on = lambda sd: ('at', W, L[sd][0]); s.scene.actor(a, base='Idle_Loop', path=lambda f: (*A['mark'], 180 + s.rz), sit=(-60, -30, A), left=[(0, on('l'))], right=[(0, on('r'))], fingers_l=[(0, L['l'][1])], fingers_r=[(0, L['r'][1])], touch=[('l', o.name), ('r', o.name)], bend=[(0, 4, 0, 0), (hit - 1, 6, 0, 0), (hit + 5, -13, 0, 0), (hit + 26, -4, 0, 0), (hit + 50, 9, 0, 0)],
        gaze=[(0, lambda f: s.at(13.2, 29, 3.6)), (hit + 34, lambda f: W(f).translation + Vector((0, 0, .3))), (hit + 72, lambda f: s.at(13.9, 19.5, 1.9))], mood=[(0, 'happy'), (hit, 'shocked'), (hit + 40, 'sad')])
    inv = c.matrix_world.inverted(); hs = c.data.bones['upperarm_l'].head_local.z; act = lambda p, h, t, pole: dict(p=(None, inv @ s.at(*p)), hand=h, thumb=t, pole=pole); top = z + .74 + .17 * sc_; over = act((13.18, 19.92, top + .20), (.72, -.55, -.10), (0, 0, 1), (.6, .3, .6)); dip = act((13.08, 20.06, top + .055), (.55, -.62, -.55), (-.2, -.5, .8), (.6, .3, .6)); mouth = hand_(('Head', (.045, bc.fy - .055, bc.chin + bc.HH * .16)), (-.72, .30, .45), (0, -.9, .3), (.9, -.2, -.5))
    fly = lambda q: hand_(('spine_02', (q * (bc.TW / 2 + .17), bc.f - .16, hs + .40)), (q * .3, -.25, 1), (-q, 0, .1), (q, .3, -.2)); peek = lambda q: hand_(('Head', (q * .13, bc.fy - .075, bc.chin + bc.HH * (.34 if q > 0 else .66))), (-q * .52, .10, .85), (-q * .6, .6, .3), (q, -.35, -.6)); one = lambda g: [(g, over), (g + 8, dip), (g + 12, dip), (g + 18, over), (g + 28, mouth), (g + 34, mouth)]
    s.scene.actor(c, base='Idle_Loop', path=lambda f: (*B['mark'], 180 + s.rz), sit=(-60, -30, B), left=one(-4) + one(44) + [(hit - 2, over), (hit + 6, fly(1)), (hit + 16, fly(1)), (hit + 30, peek(1)), (s.n, peek(1))], right=[(hit - 2, None), (hit + 6, fly(-1)), (hit + 18, fly(-1)), (hit + 32, peek(-1)), (hit + 66, peek(-1)), (hit + 78, None)], fingers_l=[(0, 'relax'), (hit - 2, 'relax'), (hit + 5, 'open'), (hit + 24, 'flat')], fingers_r=[(hit - 2, 'relax'), (hit + 5, 'open'), (hit + 26, 'flat')],
        bend=[(-4, 10, 0, 0), (4, 15, -4, -14), (22, 2, 0, 0), (44, 6, 0, -8), (52, 15, -4, -14), (70, 2, 0, 0), (hit - 1, 4, 0, 0), (hit + 5, -14, 0, 0), (hit + 30, 7, 0, 0), (s.n, 5, 0, 0)], gaze=[(0, lambda f: s.at(13.05, 20.1, top)), (24, lambda f: s.at(13.6, 29, 3.4)), (44, lambda f: s.at(13.05, 20.1, top)), (72, lambda f: s.at(13.6, 29, 3.4)), (hit + 62, lambda f: s.at(12.7, 19.8, 2.2))], mood=[(0, 'scheming'), (24, 'happy'), (46, 'scheming'), (70, 'smug'), (hit, 'shocked'), (hit + 26, 'panic'), (hit + 70, 'suspicious')])
    s.scene.prop(o, (0, W)); s.scene.prop(heap, (0, W)); heap['load'] = 1; s.scene.bake(); stage_hide(heap, [(0, False), (hit + 3, True)]); d = s.at(0, 1) - s.at(0, 0); at = W(hit + 3) @ Vector((0, 0, .40)); cols = (0xfff4c8, 0xffe9a0, 0xfffbe8)
    [effects.scatter(at, hit + 3, s.n, 'chunk', cols, n, sz, speed=v, up=u, floor=s.fz - .35, seed=q, direction=(d.x, d.y), spread=sp) for n, sz, v, u, q, sp in ((120, .026, 1.9, 4.6, 5, 1.2), (70, .021, 1.2, 5.6, 6, 1.5), (50, .028, 3.0, 3.4, 8, .9))]
    r = random.Random(5)
    for i in range(9): q = effects.spawn('chunk', effects.surf(cols[i % 3], .8), 'crumbs'); q.scale = [.022] * 3; s.sc.frame_set(hit + 24); w = a if i < 3 else c; b_ = bd if i < 3 else bc; onbone(q, w, 'Head', (r.uniform(-.7, .7) * b_.hx, r.uniform(-.10, .12), b_.chin + b_.HH * (1.0 if i < 3 else 1.17))); stage_hide(q, [(0, True), (hit + 22 + 2 * i, False)])
    l = bpy.data.lights.new('screenlight', 'AREA'); l.size = 5; ol = bpy.data.objects.new('screenlight', l); s.sc.collection.objects.link(ol); ol.location = s.at(13.5, 27.5, 4.2); ol.rotation_euler = (s.at(13.4, 19.6, 1.6) - ol.location).to_track_quat('-Z', 'Y').to_euler(); ol.visible_camera = False; r = random.Random(2)
    for f in range(0, s.n + 1, 3): q = 1 + .30 * r.uniform(-1, 1); w_ = f in range(hit - 1, hit + 20); l.energy = (520 if w_ else 190) * q; l.color = (1, .30, .22) if w_ else ((.62, .78, 1) if (f // 24) % 2 else (1, .86, .66)); l.keyframe_insert('energy', frame=f); l.keyframe_insert('color', frame=f)
    s.moving = []; s.camera([(0, (14.35, 24.4, 2.05), (13.20, 19.7, 1.86)), (hit - 4, (13.95, 23.7, 2.00), (13.22, 19.7, 1.84)), (hit + 5, (13.90, 23.4, 2.00), (13.22, 19.7, 1.98)), (s.n, (13.75, 23.1, 2.00), (13.24, 19.7, 1.90))], 30, lambda f: s.at(13.2, 20.0, 1.8), 4.0)


@shot('theatre', 226, 'night')
def bow(s):
    """Curtain up. Bix takes the applause standing on the trapdoor, which goes down while he is bowing."""
    s.fz = s.o.z + .25; tx, ty = 10.2, 22.6; arr = 60; dn, dz = (96, 164), -.70; t = bpy.data.objects['JOINT_theatre_trap']; W0 = t.matrix_world.copy(); drop = lambda f: dz * ez((f - dn[0]) / (dn[1] - dn[0]))
    for o in [bpy.data.objects[f'JOINT_theatre_curtain_{q}'] for q in 'LR']:
        for f in range(0, 61, 2): inside.set_joint(o, .84 * ez((f - 2) / 54)); o.keyframe_insert('scale', frame=f)
    for o in bpy.data.objects:
        if o.name.startswith('theatre_beam') or (o.type == 'LIGHT' and o.data.type == 'SPOT' and (o.location - s.at(17.4, 9.85, 4.35)).length < .5): o.hide_render = True
    a, bd, M = s.actor('bix', (tx, ty), 0, .25); plan = rig.entrance(a, s.clips, 0, s.n, s.at(13.9, 23.5).xy, s.at(tx, ty).xy, s.rz, arr); plan['floor'] = s.fz; hs = a.data.bones['upperarm_l'].head_local.z
    side = lambda q: hand_(('spine_02', (q * (bd.TW / 2 + .28), bd.f + .02, hs + .02)), (q, -.25, .12), (0, -.2, 1), (q, .4, -.6)); chest = hand_(('spine_02', (-.04, bd.f - .075, hs - .16)), (.92, -.10, .1), (0, -.2, 1), (-1, -.2, -.5)); back = hand_(('spine_02', (bd.TW / 2 + .20, .14, hs + .05)), (1, .35, .2), (0, -.2, 1), (1, .3, -.6)); high = lambda q, w=0: hand_(('spine_02', (q * (bd.TW / 2 + .07 + .05 * w), bd.f + .06, hs + .47)), (q * (.12 + .24 * w), -.12, 1), (-q, 0, .1), (q, .4, 0)); edge = lambda q: hand_(('spine_02', (q * (bd.TW / 2 + .02), bd.f - .30, hs + .16)), (-q * .1, -.8, .55), (-q, 0, .4), (q, .2, -.4))
    wv = lambda q: [(122 + 9 * i, high(q, i % 2)) for i in range(6)]
    s.scene.actor(a, plan=plan, left=[(arr - 14, None), (arr + 4, side(1)), (arr + 14, side(1)), (arr + 24, back), (108, back)] + wv(1) + [(186, edge(1)), (s.n, edge(1))], right=[(arr - 14, None), (arr + 4, side(-1)), (arr + 14, side(-1)), (arr + 26, chest), (108, chest)] + wv(-1) + [(186, edge(-1)), (s.n, edge(-1))], fingers_l=[(arr - 14, 'relax'), (arr + 4, 'open')], fingers_r=[(arr - 14, 'relax'), (arr + 4, 'open'), (arr + 24, 'flat'), (108, 'flat'), (118, 'open')],
        bend=[(arr - 2, 0, 0, 0), (arr + 8, -7, 0, 0), (arr + 16, -5, 0, 0), (arr + 32, 42, 0, 0), (102, 42, 0, 0), (120, -6, 0, 0), (168, -4, 0, 0), (180, 2, 0, 0)], crouch=[(arr + 16, 0), (arr + 32, .04), (102, .04), (118, 0)], gaze=[(0, lambda f: s.at(11.6, 14, 1.2)), (arr + 20, None), (112, lambda f: s.at(10.6, 14, 1.6)), (172, lambda f: s.at(11.2, 21.0, .28 + drop(f) * 0)), (194, lambda f: s.at(12.6, 22.5, 1.9))], mood=[(0, 'smug'), (arr, 'happy'), (arr + 22, 'smug'), (116, 'happy'), (172, 'shocked'), (194, 'sad')])
    YB = -52; mk = (12.95, 23.05); c, bc, Mc = s.actor('brutus', mk, YB, .25); pc = rig.entrance(c, s.clips, 0, s.n, s.at(18.0, 24.0).xy, s.at(*mk).xy, YB + s.rz, 168); pc['floor'] = s.fz; hip = lambda q: hand_(('spine_02', (q * (bc.TW / 2 + .10), bc.f + .02, bc.L + .18)), (-q, -.2, -.3), (0, 0, 1), (q, .3, .1))
    s.scene.actor(c, plan=pc, left=[(168, None), (188, hip(1))], right=[(168, None), (190, hip(-1))], fingers_l=[(168, 'relax'), (186, 'fist')], fingers_r=[(168, 'relax'), (186, 'fist')], bend=[(164, 0, 0, 0), (184, 19, 0, 0), (s.n, 19, 0, 0)], gaze=[(0, lambda f: s.at(tx, 21.5, 1.2)), (150, lambda f: s.at(tx, ty, .7))], mood=[(0, 'happy'), (176, 'suspicious'), (204, 'happy')])
    T = lambda f: Matrix.Translation((0, 0, drop(f))) @ W0; s.scene.prop(t, (0, T)); s.scene.bake(); turning(s, a, 'lift', lambda f: Matrix.Translation(s.at(tx, ty, .25) + Vector((0, 0, drop(f))))); s.moving = [t.name]; s.off = {a.name: lambda f: f < 46, c.name: lambda f: f < 166}
    effects.spotlight(s.at(17.4, 9.85, 4.35), s.at(tx, ty, .26), 1.15, 900, (1, .94, .82), 0, s.n); s.camera([(0, (10.9, 15.3, 1.55), (10.7, 22.6, 1.35)), (arr, (10.8, 17.2, 1.42), (10.45, 22.6, 1.02)), (120, (10.8, 17.6, 1.30), (10.45, 22.6, .92)), (s.n, (10.7, 18.0, 1.15), (11.05, 22.7, 1.14))], 30, lambda f: s.at(tx, ty, .9), 4.0); s.key((8.4, 18.5, 3.6), (10.6, 22.6, 1.0), 60)


@shot('funland', 226, 'night')
def striker(s):
    """High striker: Bix gives everything with his fist and gets his own name; Brutus uses one finger."""
    s.fz = s.o.z + .195; X0, Y0 = 94.6, 55.0; pad = Vector((94.95, Y0, .175 + .34)); hit1, hit2 = 50, 158; p = bpy.data.objects['puck']; P0 = p.matrix_world.copy(); Y = -90; mk = (95.56, Y0); a, bd, M = s.actor('bix', mk, Y, .195); plan = rig.entrance(a, s.clips, 0, s.n, s.at(98.9, 53.6).xy, s.at(*mk).xy, Y, 32); plan['floor'] = s.fz; t_ = bpy.data.objects['tester']; Wt = t_.matrix_world.copy(); hs = a.data.bones['upperarm_l'].head_local.z
    for o in bpy.data.objects:
        if o.name.startswith('fair_mallet'): o.location += Vector((0, .10, 0))
    def up_(f):                                                                    # what the puck does: a shy hop for Bix, straight to the bell for Brutus
        if f < hit1: return 0.0
        if f < hit1 + 30: q = (f - hit1) / 30; return .64 * 4 * q * (1 - q)
        if f < hit2: return 0.0
        return 5.2 * (1 - (1 - min(1, (f - hit2) / 9)) ** 1.6) if f < hit2 + 9 else 5.2 - .05 * abs(math.sin((f - hit2 - 9) * .9)) * math.exp(-(f - hit2 - 9) / 8)
    K1 = acts.knuckles(a, 'r', t_, pad, (-.10, 0, -1), (-1, 0, 0)); F1 = lambda b_: ('at', Wt, K1, b_, 0, 0, (-.8, .5, .3)); cock = hand_(('spine_02', (-(bd.TW / 2 + .06), bd.f + .02, hs + .42)), (0, .05, 1), (.6, .5, 0), (-1, .5, .2)); ow = hand_(('spine_02', (-.05, bd.f - .15, hs - .08)), (.8, -.1, .5), (0, -.3, 1), (-1, 0, -.6)); hold_ = hand_(('spine_02', (.24, bd.f - .19, hs - .16)), (-.6, -.4, .5), (0, -.5, 1), (1, -.1, -.6)); joy = lambda q: hand_(('Head', (q * (bd.hx + .06), bd.fy + .06, bd.chin + bd.HH * .5)), (-q * .2, .15, 1), (0, .7, -.2), (q, -.2, .1))
    st = acts.paces(a, lambda u: (95.56 + .95 * u, Y0 - 1.75 * u, Y + 58 * u), hit1 + 30, 5, 13, .05, 'r'); p0 = plan['path']
    def path(f): x, y, r = p0(f); q = st['path'](f); return x + q[0] - mk[0], y + q[1] - mk[1], r + q[2] - Y
    plan['path'] = path; en = st['end']
    s.scene.actor(a, plan=plan, feet=st['feet'], right=[(34, None), (hit1 - 6, cock), (hit1, F1(0), dict(arc=(0, 0, 0))), (hit1 + 4, F1(0), dict(linear=1, arc=(0, 0, 0))), (hit1 + 14, ow), (en - 8, ow), (en + 8, None), (hit2 + 2, None), (hit2 + 12, joy(-1))], fingers_r=[(30, 'relax'), (hit1 - 8, 'fist'), (hit1 + 6, 'fist'), (hit1 + 16, 'open')], left=[(hit1 + 6, None), (hit1 + 18, hold_), (en - 8, hold_), (en + 8, None), (hit2 + 2, None), (hit2 + 12, joy(1))], fingers_l=[(hit1 + 6, 'relax'), (hit2 + 10, 'open')], crouch=[(36, 0), (hit1, .13), (hit1 + 6, .13), (hit1 + 18, 0)],
        bend=[(34, 0, 0, 0), (hit1 - 6, -12, 0, -8), (hit1, 36, 0, 10), (hit1 + 6, 34, 0, 10), (hit1 + 20, 6, 0, 0), (en, 0, 0, 0), (hit2 + 1, 0, 0, 0), (hit2 + 9, -9, 0, 0)], gaze=[(0, lambda f: pad), (hit1 + 3, lambda f: Vector((94.7, Y0, .8 + up_(f)))), (hit1 + 26, lambda f: Vector((95.3, 55, .6))), (en - 6, lambda f: Vector((95.9, 55.1, 1.9))), (hit2 + 1, lambda f: Vector((94.7, Y0, .8 + up_(f))))], mood=[(0, 'smug'), (hit1 - 8, 'rage'), (hit1 + 4, 'shocked'), (hit1 + 14, 'sad'), (en, 'suspicious'), (hit2 + 2, 'shocked')], touch=[('r', 'tester')])
    mb = (95.98, Y0 + .10); c, bc, Mc = s.actor('brutus', mb, Y, .195); pc = rig.entrance(c, s.clips, 0, s.n, (100.2, 57.4), mb, Y, 134); pc['floor'] = s.fz; zs = c.data.bones['upperarm_l'].head_local.z; K2 = acts.poke(c, 'r', t_, Wt.inverted() @ (pad + Vector((.10, 0, 0))), Wt.to_3x3().inverted() @ Vector((-.42, 0, -1)), (0, 0, -1) if False else (-1, 0, .4)); F2 = lambda b_, z=0: ('at', Wt, K2, b_, 0, z, (-1, .4, .2)); show = hand_(('spine_02', (-(bc.TW / 2 - .16), bc.f - .44, zs - .05)), (.05, -.35, 1), (.5, .6, 0), (-1, .1, -.5)); flex = lambda q: hand_(('spine_02', (q * (bc.TW / 2 + .10), bc.f + .02, bc.L + .20)), (-q, -.2, -.3), (0, 0, 1), (q, .3, .1))
    s.scene.actor(c, plan=pc, right=[(130, None), (hit2 - 14, show), (hit2 - 8, show), (hit2 - 3, F2(.0, .10)), (hit2, F2(0), dict(arc=(0, 0, 0))), (hit2 + 5, F2(0), dict(linear=1, arc=(0, 0, 0))), (hit2 + 16, show), (hit2 + 30, flex(-1))], fingers_r=[(128, 'relax'), (hit2 - 16, 'point'), (hit2 + 18, 'point'), (hit2 + 28, 'fist')], left=[(hit2 + 12, None), (hit2 + 30, flex(1))], fingers_l=[(hit2 + 12, 'relax'), (hit2 + 26, 'fist')], crouch=[(134, 0), (hit2 - 2, .15), (hit2 + 5, .15), (hit2 + 18, 0)],
        bend=[(130, 0, 0, 0), (hit2 - 10, 2, 0, 0), (hit2, 24, 0, 14), (hit2 + 5, 24, 0, 14), (hit2 + 20, -3, 0, 0)], gaze=[(0, lambda f: Vector((95, 55, .8))), (hit2 - 18, lambda f: Vector((96.4, 53.0, 1.1))), (hit2 - 8, lambda f: pad), (hit2 + 6, lambda f: Vector((94.7, Y0, 5.6))), (hit2 + 34, lambda f: Vector((98.5, 52.2, 1.7)))], mood=[(0, 'neutral'), (124, 'happy'), (hit2 + 10, 'shocked'), (hit2 + 28, 'happy')], touch=[('r', 'tester')])
    s.scene.prop(p, (0, lambda f: Matrix.Translation((0, 0, up_(f))) @ P0)); s.scene.bake(); s.moving = ['puck']; s.off = {a.name: lambda f: f < 14 or hit2 < f < hit2 + 34, c.name: lambda f: f < 122 or hit2 < f < hit2 + 34}; b = Vector((94.75, Y0, 6.3)); view = (1, -.4, -.3)
    effects.dust((95.1, Y0, .54), hit1, .35); effects.dust((95.1, Y0, .54), hit2, .7); effects.sparks(b, hit2 + 9, 2.2, 22, view=view); effects.glint(b + Vector((.3, 0, .3)), hit2 + 9, .5, view=view, beats=2); effects.confetti((95.3, Y0, 6.5), hit2 + 10, s.n, 120, .05, s.fz, up=3.0, speed=2.2); rides(s)
    s.camera([(0, (99.9, 52.5, 1.45), (95.6, 54.9, 1.12)), (hit1 - 8, (98.6, 52.45, 1.32), (95.3, 54.9, .98)), (hit1 + 28, (98.6, 52.40, 1.32), (95.3, 54.8, 1.0)), (hit2 - 12, (100.6, 51.9, 1.50), (95.7, 54.8, 1.42)), (hit2 + 1, (100.6, 51.9, 1.46), (95.7, 54.8, 1.42)), (hit2 + 10, (100.9, 51.7, 1.30), (95.5, 54.8, 4.0)), (hit2 + 26, (100.9, 51.7, 1.30), (95.5, 54.8, 4.0)), (hit2 + 44, (100.7, 51.8, 1.40), (95.7, 54.7, 1.45)), (s.n, (100.6, 51.8, 1.40), (95.7, 54.7, 1.45))], 30, lambda f: Vector((95.6, 54.8, 1.4)), 5.6); s.key((99.0, 51.6, 3.4), (95.6, 54.6, 1.0), 170)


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
    s.fz = s.o.z + .62; O = Vector((117.5, 62.5, .155 + 13.95)); w = bpy.data.objects['ferris']; cb = bpy.data.objects['cabin_06']; A0, A1 = 96.0, 128.0; ang = lambda f: A0 + (A1 - A0) * f / s.n; places.turn(w, 0); rig.up(); C0 = cb.matrix_world.translation.copy(); rz = -38
    Q = lambda x, y, z=0.0: Vector((O.x + math.cos(math.radians(rz)) * x - math.sin(math.radians(rz)) * y, O.y + math.sin(math.radians(rz)) * x + math.cos(math.radians(rz)) * y, z))
    a, bd, M = s.actor('brutus', (117.5, 62.5), 0, .62); A = acts.seat(a, s.clips, Q(1.33, 0).xy, rz - 90, seat=s.fz + .46 - .012, depth=.46, floor=s.fz, left='lap', right='lap'); c, bc, Mc = s.actor('bix', (117.5, 62.5), 0, .62); B = acts.seat(c, s.clips, Q(-1.33, 0).xy, rz + 90, seat=s.fz + .46 - .012, depth=.46, floor=s.fz, left='lap', right='lap'); hs = c.data.bones['upperarm_l'].head_local.z; zs = a.data.bones['upperarm_l'].head_local.z
    air = lambda q, k=0: hand_(('spine_02', (q * (bd.TW / 2 - .10), bd.f - .10 - .05 * k, zs + .74)), (q * (.05 + .1 * k), -.1, 1), (-q, 0, .1), (q, .4, 0)); grab = lambda q: hand_(('spine_02', (q * (bc.TW / 2 - .10), bc.f - .20, hs - .16)), (-q * .85, -.35, .3), (0, -.3, 1), (q, .1, -.7)); eyes = lambda q: hand_(('Head', (q * .13, bc.fy - .075, bc.chin + bc.HH * (.36 if q > 0 else .64))), (-q * .52, .10, .85), (-q * .6, .6, .3), (q, -.35, -.6)); look_ = lambda f: Vector((60, 40, -8))
    s.scene.actor(a, base='Idle_Loop', path=lambda f: (*A['mark'], rz - 90), sit=(-60, -30, A), left=[(26, None)] + [(44 + 11 * i, air(1, i % 2)) for i in range(5)] + [(110, None)], right=[(26, None)] + [(44 + 11 * i, air(-1, i % 2)) for i in range(5)] + [(110, None)], fingers_l=[(26, 'relax'), (42, 'open'), (108, 'relax')], fingers_r=[(26, 'relax'), (42, 'open'), (108, 'relax')], bend=[(24, 0, 0, 0), (44, -7, 0, 0), (92, -7, 0, 0), (112, 6, 0, 0)], gaze=[(0, lambda f: Q(-4, -9, 4)), (108, lambda f: Q(-1.0, 0, 1.6))], mood=[(0, 'happy'), (118, 'suspicious'), (146, 'happy')])
    s.scene.actor(c, base='Idle_Loop', path=lambda f: (*B['mark'], rz + 90), sit=(-60, -30, B), left=[(38, None), (48, grab(1)), (86, grab(1)), (100, eyes(1))], right=[(38, None), (50, grab(-1)), (88, grab(-1)), (102, eyes(-1))], fingers_l=[(38, 'relax'), (46, 'fist'), (86, 'fist'), (98, 'flat')], fingers_r=[(38, 'relax'), (46, 'fist'), (88, 'fist'), (100, 'flat')], bend=[(0, 0, 0, 0), (20, 7, 0, 10), (36, 7, 0, 10), (44, -9, 0, 0), (86, -7, 0, 0), (104, 9, 0, 0)], gaze=[(0, lambda f: Q(4, -8, 2)), (20, lambda f: Q(-.4, -2.4, -4)), (42, lambda f: Q(1.2, 0, 2.2)), (120, lambda f: Q(1.2, 0, 1.9))], mood=[(0, 'smug'), (24, 'shocked'), (46, 'panic'), (128, 'suspicious'), (146, 'panic')])
    s.scene.bake(); sway = lambda f: 2.2 * math.sin(f * .16)
    def Wc(f): r = math.radians(ang(f)); q = 11 * .955; p = Vector((q * math.sin(math.pi + r), 0, q * math.cos(math.pi + r))); return Matrix.Translation(O) @ rz_(rz) @ Matrix.Translation(p) @ Matrix.Rotation(math.radians(sway(f)), 4, 'Y')
    for f in range(s.n + 1): places.turn(w, ang(f)); cb.rotation_euler[1] += math.radians(sway(f)); [q.keyframe_insert('rotation_euler', frame=f) for q in [w] + [k for k in w.children if k.get('hang')]]
    s.sc.frame_set(0); base = Matrix.Translation(C0) @ rz_(rz); s.cabin = (cb, Wc, base)
    for x, key in ((a, 'rideA'), (c, 'rideC')):
        e = bpy.data.objects.new(key, None); s.sc.collection.objects.link(e); e.rotation_mode = 'QUATERNION'; e.matrix_world = base; rig.up(); inv = base.inverted(); x.parent = e; x.matrix_parent_inverse = inv
        for r in [q for q in bpy.data.objects if q.name in (x.get('rest') or '').split(',')]: m_ = r.matrix_world.copy(); r.parent = e; r.matrix_parent_inverse = inv; r.matrix_world = m_
        for f in range(s.n + 1): l, q, _ = Wc(f).decompose(); e.location, e.rotation_quaternion = l, q; e.keyframe_insert('location', frame=f); e.keyframe_insert('rotation_quaternion', frame=f)
    s.moving = [o.name for o in w.children] + ['ferris']; V = lambda f, x, y, z: Wc(f) @ Vector((x, y, z)); loc_ = lambda v: tuple(v - s.o); s.near = lambda *k, **q: []
    s.camera([(0, lambda f: loc_(V(f, -.9, -5.6, -1.2)), lambda f: loc_(V(f, 0, .2, -1.65))), (60, lambda f: loc_(V(f, -.3, -4.9, -1.25)), lambda f: loc_(V(f, 0, .2, -1.70))), (s.n, lambda f: loc_(V(f, .7, -4.5, -1.30)), lambda f: loc_(V(f, -.05, .2, -1.72)))], 28, lambda f: V(f, 0, -.4, -1.7), 5.6); places.chase(0, s.n)


@shot('mall', 232)
def climb(s):
    """Bix runs up the escalator that comes down; the escalator has more patience."""
    s.fz = s.o.z; cx = mall.CX + 1.12; v = .5 / 24; TR = mall.TR; mall.run(0, s.n); st = [o for o in bpy.data.objects if 'escstep' in o and o['dir'] < 0]; tired = 138; y0 = mall.EY0 + 3.2
    # treads of this flight, by number: middle at frame f (they travel towards the bottom)
    ty = lambda k, f: mall.EY0 + TR * (k + .5) - v * f; tz = lambda k, f: mall.ramp(ty(k, f)); T = TR / v; a, bd, M = s.actor('bix', (cx, y0), 180); base = {sd: a.data.bones[f'foot_{sd}'].head_local.copy() for sd in 'lr'}; k0 = round((y0 - mall.EY0) / TR - .5)
    def tread(sd, f):
        """(tread before, tread after, share of the swing) of one shoe: one tread per beat, left first."""
        n_ = tired // T; u = f / T - (0 if sd == 'l' else .5); j = math.floor(u); w = min(1.0, (u - j) / .5); lim = n_ - (0 if sd == 'l' else 0); return (k0 + j, k0 + j + 1, w) if j < lim else (k0 + lim, k0 + lim, 0)
    def foot(sd, f): i, j, w = tread(sd, f); e = ez(w); y = ty(i, f) * (1 - e) + ty(j, f) * e; z = tz(i, f) * (1 - ez(min(1, w * 1.7))) + tz(j, f) * ez(min(1, w * 1.7)) + .055 * math.sin(math.pi * w); return y, z
    raw = [((foot('l', f)[0] + foot('r', f)[0]) / 2, min(foot('l', f)[1], foot('r', f)[1]) + .30 * abs(foot('l', f)[1] - foot('r', f)[1])) for f in range(-14, s.n + 15)]; g = np.exp(-.5 * (np.arange(-14, 15) / 4.5) ** 2); g /= g.sum(); by, bz = [np.convolve([r[i] for r in raw], g, 'valid') for i in (0, 1)]; bod = lambda f: (float(by[max(0, min(s.n, f))]), float(bz[max(0, min(s.n, f))]))
    path = lambda f: (*s.at(cx, bod(f)[0] - .02).xy, 180 + s.rz); feet = lambda f: {sd: Vector((0, -(foot(sd, f)[0] - bod(f)[0]), foot(sd, f)[1] - bod(f)[1])) for sd in 'lr'}; hs = a.data.bones['upperarm_l'].head_local.z
    pump = lambda q, k: hand_(('spine_02', (q * (bd.TW / 2 + .05), bd.f - (.20 if k else -.10), hs - (.08 if k else .30))), (-q * .15, -.75 if k else -.2, .7 if k else -.7), (-q * .3, .4, .6), (q, .7, -.5)); knee = lambda q: hand_(('spine_02', (q * .24, bd.f - .10, hs - .43)), (-q * .2, -.5, -.8), (-q * .8, -.3, .2), (q, .3, .1)); fan = hand_(('Head', (-(bd.hx + .03), bd.fy - .05, bd.chin + bd.HH * .86)), (.8, .1, .4), (0, .4, .8), (-1, -.1, -.4)); H = T / 2; hs_ = lambda q: [(H * i, pump(q, (i + (q > 0)) % 2)) for i in range(int(tired / H) + 1)]
    s.scene.actor(a, base='Idle_Loop', path=path, feet=feet, left=hs_(1) + [(tired + 16, knee(1)), (s.n - 40, knee(1)), (s.n - 24, None)], right=hs_(-1) + [(tired + 16, knee(-1)), (tired + 34, knee(-1)), (tired + 46, fan), (tired + 58, fan), (tired + 72, None)], fingers_l=[(0, 'fist'), (tired + 4, 'fist'), (tired + 14, 'open')], fingers_r=[(0, 'fist'), (tired + 4, 'fist'), (tired + 14, 'open')], bend=[(0, 13, 0, 0), (60, 15, 0, 0), (tired - 10, 19, 0, 0), (tired + 14, 27, 0, 0), (tired + 34, 24, 0, 0), (tired + 50, 4, 0, 0)], crouch=[(0, .03), (tired, .03), (tired + 14, .05), (tired + 40, .01)],
        gaze=[(0, lambda f: s.at(cx, 18.5, 5.0)), (58, lambda f: s.at(cx - 3.2, 8.4, 1.6)), (84, lambda f: s.at(cx, 18.5, 5.0)), (tired + 6, lambda f: s.at(cx, bod(f)[0] + .8, bod(f)[1])), (tired + 46, lambda f: s.at(cx - 1.6, 7.6, 1.9))], mood=[(0, 'smug'), (30, 'happy'), (62, 'suspicious'), (92, 'angry'), (tired, 'tired'), (tired + 52, 'sad')])
    # Brutus waits at the foot of it, bag in hand
    mb = (cx - 1.55, 7.55); YB = 152; c, bc, Mc = s.actor('brutus', mb, YB); pc = rig.entrance(c, s.clips, 0, s.n, s.at(17.4, 5.3).xy, s.at(*mb).xy, YB + s.rz, 66); pc['floor'] = s.fz; hip = lambda q: hand_(('spine_02', (q * (bc.TW / 2 + .10), bc.f + .02, bc.L + .18)), (-q, -.2, -.3), (0, 0, 1), (q, .3, .1)); chin = hand_(('Head', (.02, bc.fy - .07, bc.chin - .05)), (-.5, .2, .8), (0, .8, .4), (1, -.3, -.8))
    s.scene.actor(c, plan=pc, left=[(80, None), (100, chin), (150, chin), (168, hip(1))], right=[(70, None), (86, hip(-1))], fingers_l=[(80, 'relax'), (98, 'fist')], fingers_r=[(70, 'relax'), (84, 'fist')], bend=[(66, 0, 0, 0), (84, -3, 0, 0)], gaze=[(0, lambda f: s.at(cx, bod(f)[0], bod(f)[1] + 1.0))], mood=[(0, 'neutral'), (70, 'suspicious'), (150, 'happy')])
    s.scene.bake(); s.moving = [o.name for o in bpy.data.objects if 'escstep' in o]; s.treads = (a, foot, st); s.off = {c.name: lambda f: f < 52}
    for f in range(20, tired + 60, 26): effects.sweat(lambda t, a=a: a.matrix_world @ rig.frame(a, 'Head') @ Vector((0, 0, bd.chin + bd.HH * .8)), f, -1, 3, .022, view=tuple(s.at(-1, -.6) - s.at(0, 0))) if f > 60 else None
    s.camera([(0, (cx - 3.6, 8.3, 2.95), (cx - .1, 12.7, 2.35)), (60, (cx - 3.9, 6.9, 2.75), (cx - .3, 11.6, 2.05)), (tired, (cx - 4.2, 5.2, 2.55), (cx - .6, 10.9, 1.90)), (s.n, (cx - 4.2, 4.7, 2.10), (cx - .7, 9.6, 1.45))], 30, lambda f: s.at(cx, bod(f)[0], bod(f)[1] + 1.0), 5.0)


@shot('bakery', 220)
def icing(s):
    """The confectioner looks away; one finger, one lick; the magnifying glass finds the hole and then the thief."""
    s.fz = s.o.z; tx, ty = 6.2, 9.08; Y = 180; mk = (6.38, 8.18); arr = 62; dab, out, lick = 92, 102, 122; see = 146; a, bd, M = s.actor('bix', mk, Y); plan = rig.entrance(a, s.clips, 0, s.n, s.at(8.7, 7.62).xy, s.at(*mk).xy, Y + s.rz, arr); plan['floor'] = s.fz; hs = a.data.bones['upperarm_l'].head_local.z; cake = bpy.data.objects['JOINT_bakery_turntable']; side = s.at(6.24, ty - .213, 1.135)
    inv = cake.matrix_world.inverted(); K = acts.poke(a, 'l', cake, inv @ side, cake.matrix_world.to_3x3().inverted() @ (s.at(-.12, 1, -.12) - s.at(0, 0) - Vector((0, 0, s.o.z)) * 0).normalized(), (0, 0, -1)); Wc = cake.matrix_world.copy(); at = lambda b_: ('at', Wc, K, b_, 0, 0, (1, .3, -.5)); chest = lambda q: hand_(('spine_02', (q * (bd.TW / 2 - .05), bd.f - .145, hs - .20)), (-q * .45, -.75, -.45), (-q * .1, -.45, .9), (q, .3, -.3)); up1 = hand_(('spine_02', (.20, bd.f - .20, hs + .10)), (.02, -.35, 1), (-.8, .5, 0), (1, .1, -.6)); mouth = hand_(('Head', (.03, bd.fy - .028, bd.chin + bd.HH * .17)), (-.55, .72, .35), (0, -.4, .9), (1, -.3, -.4)); hide = lambda q: hand_(('spine_02', (q * (bd.TW / 2 + .06), .15, bd.L + .03)), (-q * .35, .55, -.75), (q * .3, -.6, .5), (q, .6, .1))
    s.scene.actor(a, plan=plan, left=[(0, chest(1)), (arr + 6, chest(1)), (dab - 9, at(.45)), (dab, at(0), dict(arc=(0, 0, 0))), (dab + 4, at(-.08), dict(linear=1, arc=(0, 0, 0))), (out + 4, at(.5), dict(arc=(0, 0, 0))), (out + 14, up1), (lick - 6, up1), (lick + 2, mouth), (see + 32, mouth), (see + 46, hide(1))], fingers_l=[(0, 'relax'), (dab - 14, 'point'), (see + 34, 'point'), (see + 44, 'relax')], right=[(0, chest(-1)), (arr + 8, chest(-1)), (arr + 22, None), (see + 34, None), (see + 46, hide(-1))], crouch=[(0, .04), (arr - 6, .04), (arr + 8, 0)],
        bend=[(0, 13, 0, 0), (arr - 4, 9, 0, 0), (dab - 6, 12, 0, -8), (dab + 4, 13, 0, -10), (out + 12, 0, 0, 0), (see + 10, -3, 0, 0)], gaze=[(0, lambda f: s.at(6.2, 10.3, 1.5)), (34, lambda f: s.at(6.2, 9, 1.1)), (arr - 6, lambda f: s.at(6.2, 10.3, 1.6)), (dab - 12, lambda f: Vector(side)), (out + 10, lambda f: a.matrix_world @ a.pose.bones['hand_l'].matrix.translation + Vector((0, 0, .15))), (lick + 4, lambda f: s.at(8.2, 8.9, 1.5)), (see + 12, lambda f: s.at(6.2, 10.2, 1.5)), (see + 40, lambda f: s.at(4.6, 9.4, 2.3))], mood=[(0, 'suspicious'), (dab - 14, 'scheming'), (out + 8, 'happy'), (lick + 4, 'smug'), (see + 13, 'shocked'), (see + 42, 'neutral')], touch=[('l', cake.name)])
    # confectioner: back turned at the oven side, then round to the table with his magnifier
    YC = 0; mc = (6.10, 10.26); c = cast.build('confeiteiro'); bc = rig.prepare(c); c.matrix_world = Matrix.Translation(s.at(*mc)) @ rz_(YC + s.rz); rig.up(); s.who.append(c); st = acts.paces(c, lambda u: (*s.at(mc[0], mc[1] + .22 * (1 - u)).xy, s.rz + 158 * (1 - u)), 104, 4, 11, .05, 'l'); zs = c.data.bones['upperarm_l'].head_local.z; lens = [o for o in c.children if o.get('held')]; print('   tools', [(o.name, o.get('held')) for o in lens], 'round at', st['end'])
    far_ = hand_(('spine_02', (-.26, bc.f - .30, zs - .12)), (.10, -.55, .85), (.6, .5, .3), (-1, .1, -.6)); near_ = hand_(('spine_02', (-.13, bc.f - .43, zs + .10)), (.12, -.55, .85), (.6, .5, .3), (-1, -.1, -.5)); ho = hand_(('spine_02', (bc.TW / 2 + .06, bc.f - .10, zs + .30)), (.15, -.35, 1), (-1, 0, .1), (1, .3, -.4)); rest_ = hand_(('spine_02', (bc.TW / 2 - .02, bc.f - .24, zs - .22)), (-.3, -.85, .3), (0, 0, 1), (1, .3, -.5))
    s.scene.actor(c, base='Idle_Loop', path=st['path'], feet=st['feet'], right=[(0, far_), (st['end'], far_), (see - 2, near_), (see + 24, near_), (see + 40, far_)], left=[(0, rest_), (see + 2, rest_), (see + 11, ho), (see + 34, ho), (see + 50, rest_)], fingers_l=[(0, 'relax'), (see + 4, 'open')], bend=[(0, 5, 0, 0), (st['end'], 2, 0, 0), (see - 2, 17, 0, 0), (see + 8, 17, 0, 0), (see + 14, -8, 0, 0), (see + 40, 7, 0, 0)], gaze=[(0, lambda f: s.at(6.4, 11.6, 1.2)), (st['end'] - 16, lambda f: s.at(6.2, 9.0, 1.2)), (see + 20, lambda f: s.at(6.38, 8.2, 1.15))], mood=[(0, 'happy'), (see - 8, 'suspicious'), (see + 8, 'shocked'), (see + 34, 'angry')])
    s.scene.bake()
    # the dent and what sticks to the finger
    f_ = effects.surf(0xf49ac1, .55); b = kit.Batch('dent'); b.ball((0, 0, 0), .024, kit.plain('i_sponge2', 0xe8b978, .9, bump=.6, bscale=60), 16, 10, .8); o = b.done(coll='fx'); o['fx'] = 'dent'; o.matrix_world = Matrix.Translation(side + (s.at(0, 1) - s.at(0, 0)) * .012); stage_hide(o, [(0, True), (dab + 3, False)]); b = kit.Batch('blob'); [b.ball(p, r, f_, 12, 8) for p, r in (((0, 0, 0), .019), ((.012, .004, .010), .012), ((-.010, 0, .012), .011))]; q = b.done(coll='fx'); q['fx'] = 'blob'; s.sc.frame_set(dab + 3); rig.up(); tip = side + (s.at(0, 1) - s.at(0, 0)) * -.004; H = a.matrix_world @ a.pose.bones['hand_l'].matrix; q.parent = a; q.parent_type = 'BONE'; q.parent_bone = 'hand_l'; q.matrix_world = Matrix.Translation(tip); stage_hide(q, [(0, True), (dab + 4, False), (lick + 3, True)])
    s.moving = []; s.off = {a.name: lambda f: f < 14, c.name: lambda f: f < 130}; s.camera([(0, (8.35, 7.02, 1.62), (6.55, 8.95, 1.08)), (arr, (8.10, 7.85, 1.42), (6.35, 9.05, 1.10)), (dab, (7.62, 8.02, 1.36), (6.28, 9.0, 1.10)), (lick, (7.90, 8.40, 1.40), (6.20, 9.12, 1.14)), (see + 4, (8.35, 8.75, 1.45), (6.18, 9.22, 1.22)), (s.n, (8.30, 8.80, 1.45), (6.18, 9.20, 1.22))], 24, lambda f: s.at(6.3, 8.9, 1.1), 4.0); s.key((8.6, 8.6, 2.6), (6.3, 9.1, 1.1), 45)


if __name__ == '__main__':
    KEEP = ('scare', 'bow', 'striker', 'wheel', 'climb', 'icing'); [actclip.X.pop(k) for k in list(actclip.X) if k not in KEEP]; actclip.main()
