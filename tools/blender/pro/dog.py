"""Caramelo, the stray dog (15th regular): caramel coat, one bent ear, red bandana. Blocks on a small hierarchy of empties.

    d = dog.build(); dog.act(d, 'trot', f0, f1, path=lambda f: (x, y, yaw)); dog.pose(d, 'sit', t)
acts: trot, stand, sit, scratch, beg. Faces -Y like the people. Paws always meet the floor: the legs are solved to it."""
import math
import bpy
from mathutils import Matrix, Vector
from city import kit
from figure import cloth, surf, shade

COAT, CREAM, DARK = 0xc9843c, 0xf3dcb4, 0x8a5222
UP, LO, HIP, HALF, W = 0.17, 0.165, 0.33, 0.21, 0.105                              # upper leg, lower leg (to the floor), hip height, half body length, half stance width


def _e(n, par=None, loc=(0, 0, 0)):
    o = bpy.data.objects.new(n, None); kit.put(o, 'cast'); o.empty_display_size = .03; o.location = loc; o.parent = par; return o


def _p(b, par): o = b.done(coll='cast'); o.parent = par; return o


def build(name='dog'):
    m, c, k = cloth((COAT, 'hair'), rough=.75), cloth((CREAM, 'hair'), rough=.75), cloth((DARK, 'hair'), rough=.75); nose = surf(0x17120f, .18, coat=.8); d = {'root': _e(name)}; B = lambda n: kit.Batch(f'{name}_{n}')
    d['body'] = _e(name + '_body', d['root'], (0, 0, HIP)); b = B('trunk'); b.box((0, .0, .045), (.25, .52, .215), m, .045); b.box((0, -.02, -.045), (.19, .42, .07), c, .025); b.box((0, -.235, .05), (.21, .10, .20), c, .035); b.box((0, .13, .152), (.17, .22, .018), k, .007)
    for i in range(3): b.box((.02 * (i - 1), -.12 + .06 * i, .158), (.035, .05, .02), m, .006, R=kit.rotx(-.4))                     # tuft
    _p(b, d['body']); d['neck'] = _e(name + '_neck', d['body'], (0, -.22, .12)); b = B('neck'); b.box((0, -.03, .055), (.15, .14, .17), m, .03, R=kit.rotx(.35)); _p(b, d['neck'])
    b = B('bandana'); r = cloth((0xd62828, 'dots', 0xffffff, None, .035)); b.box((0, -.025, .035), (.185, .18, .045), r, .012, R=kit.rotx(.3)); b.prism([(-.085, 0), (0, -.13), (.085, 0)], 0, .012, r, R=kit.rotx(math.pi / 2 - .12), off=(0, -.118, .022)); b.box((.0, .075, .05), (.05, .03, .05), r, .008); _p(b, d['neck'])
    d['head'] = _e(name + '_head', d['neck'], (0, -.055, .15)); b = B('skull'); b.box((0, -.02, .085), (.235, .215, .20), m, .042); b.box((0, -.165, .045), (.135, .12, .085), c, .026); b.box((0, -.226, .078), (.062, .03, .042), nose, .012); b.box((0, -.128, .135), (.05, .012, .10), c, .004)
    w, ir, bk = surf(0xffffff, .12, coat=1.0), surf(0x5a3216, .15, coat=1.0), surf(0x0a0807, .1, coat=1.0)
    for sg in (-1, 1): b.cyl((sg * .060, -.1285, .118), .034, .010, w, 20, 'y'); b.cyl((sg * .056, -.1345, .115), .0235, .006, bk, 18, 'y'); b.box((sg * .062, -.131, .166), (.05, .012, .014), k, .004, R=kit.roty(sg * .22)); b.ball((sg * .056 + .008, -.1385, .125), .006, w, 8, 6)
    _p(b, d['head']); d['jaw'] = _e(name + '_jaw', d['head'], (0, -.10, .01)); b = B('jaw'); b.box((0, -.058, -.004), (.115, .105, .026), c, .009); b.box((0, -.062, .012), (.062, .11, .010), surf(0xef7d8e, .35, coat=.4), .004); _p(b, d['jaw'])
    for sg, n in ((-1, 'r'), (1, 'l')):
        d['ear_' + n] = _e(f'{name}_ear_{n}', d['head'], (sg * .092, .0, .175)); b = B('ear')
        if sg < 0: b.box((0, 0, .05), (.075, .035, .115), k, .014); b.box((0, -.018, .045), (.042, .006, .07), surf(0xe7a58f, .6), .002)
        else: b.box((0, 0, .025), (.075, .035, .06), k, .013); b.box((.012, -.030, .045), (.072, .075, .03), k, .012, R=kit.rotx(.45))
        _p(b, d['ear_' + n])
    par = d['body']; at = (0, .255, .115)
    for i in range(4): t = d[f'tail{i}'] = _e(f'{name}_tail{i}', par, at); b = B('tail'); s = .058 - .007 * i; b.box((0, 0, .04), (s, s, .092), m if i < 3 else c, s * .28); _p(b, t); par, at = t, (0, 0, .072)
    for fr, y in (('f', -HALF + .015), ('h', HALF - .015)):
        for sg, n in ((-1, 'r'), (1, 'l')):
            u = d[f'up_{fr}{n}'] = _e(f'{name}_up_{fr}{n}', d['body'], (sg * W, y, -.02)); b = B('thigh'); q = .092 if fr == 'h' else .078; b.box((0, 0, -UP / 2 + .02), (q * .86, q * 1.15, UP + .05), m, .022); _p(b, u); l = d[f'lo_{fr}{n}'] = _e(f'{name}_lo_{fr}{n}', u, (0, 0, -UP)); b = B('shin'); b.box((0, 0, -LO / 2 + .015), (.062, .066, LO), m if fr == 'h' else c, .016); _p(b, l)
            p = d[f'paw_{fr}{n}'] = _e(f'{name}_paw_{fr}{n}', l, (0, 0, -LO + .03)); b = B('paw'); b.bz(-.038, .038, -.062, .036, -.03, .018, c, .012); [b.bz(x - .003, x + .003, -.0645, -.05, -.026, .004, k, .001) for x in (-.013, .013)]; _p(b, p)
    for o in d.values(): o.rotation_mode = 'XYZ'
    return d


def _leg(d, L, foot, body, knee):
    """Two-bone solve in the dog's side plane: foot = (y, z) of the sole on the actor's floor; body = (y, z, pitch) of the trunk."""
    y0, z0 = d['up_' + L].location.y, d['up_' + L].location.z; by, bz, bp = body; hy, hz = by + y0 * math.cos(bp) - z0 * math.sin(bp), bz + y0 * math.sin(bp) + z0 * math.cos(bp); ln = LO - .03; ty, tz = foot[0], foot[1] + .03; dy, dz = ty - hy, tz - hz; D = max(abs(UP - ln) + .01, min(UP + ln - .002, math.hypot(dy, dz))); base = math.atan2(dy, -dz); A = math.acos((UP * UP + D * D - ln * ln) / (2 * UP * D)); a = base + knee * A; ky, kz = hy + UP * math.sin(a), hz - UP * math.cos(a); e = math.atan2(ty - ky, -(tz - kz)); d['up_' + L].rotation_euler.x = a - bp; d['lo_' + L].rotation_euler.x = e - a; d['paw_' + L].rotation_euler.x = foot[2] - e if len(foot) > 2 else -e


def pose(d, act, t, amp=1.0):
    """Pose at t seconds. trot covers 0.9 m/s (0.0375 m per frame at 24 fps)."""
    S = math.sin; b = d['body']; R = lambda k, *e: setattr(d[k], 'rotation_euler', e); wag = S(t * 17) * .55; feet = {}; knee = {'f': -1, 'h': 1}
    y, z, p = 0.0, HIP, 0.0; head = (-.05 + .03 * S(t * 2.2), 0, .12 * S(t * 1.1)); neck = (0, 0, 0); jaw = .22 + .08 * S(t * 15); ears = .06 * S(t * 3)
    if act == 'trot':
        T = .46; st = .9 * T / 2; z += -.012 + .010 * S(4 * math.pi * t / T)
        for L, o in (('fl', 0), ('hr', 0), ('fr', .5), ('hl', .5)):
            q = (t / T + o) % 1; y0 = (-HALF + .015) if L[0] == 'f' else HALF - .015
            feet[L] = (y0 - st / 2 + 2 * st * q, 0.0, 0.0) if q < .5 else (y0 + st / 2 - st * (1 - math.cos(math.pi * (q - .5) * 2)) / 2, .055 * S(math.pi * (q - .5) * 2), .5 * S(math.pi * (q - .5) * 2))
        head = (-.06 + .05 * S(4 * math.pi * t / T + .8), 0, .06 * S(t * 2)); ears = .22 * S(4 * math.pi * t / T); wag *= .6
    elif act in ('sit', 'scratch', 'beg'):
        p = -.50; y, z = .075, .232
        if act == 'beg': p = -.95; y, z = .13, .265
        for sg in 'lr': feet['f' + sg] = (-.175, 0.0, 0.0); feet['h' + sg] = (.075, 0.0, 0.0)
        neck = (.52 if act != 'beg' else .7, 0, 0)
        if act == 'scratch': k = abs(S(t * 26)); feet['hr'] = (-.055 + .035 * k, .285 + .03 * k, .5); head = (.12, -.42, .28); wag *= .15; jaw = .05; b_ = -.10
        if act == 'beg': [feet.__setitem__('f' + s, (-.27, .33 + .02 * S(t * 9 + (s == 'l') * 2), .9)) for s in 'lr']
    else:
        for L in ('fl', 'fr', 'hl', 'hr'): feet[L] = ((-HALF + .015) if L[0] == 'f' else HALF - .015, 0.0, 0.0)
        z += .004 * S(t * 5)
    b.location = (0, y, z); b.rotation_euler = (p, 0, 0)
    for L, f in feet.items(): _leg(d, L, f, (y, z, p), knee[L[0]])
    R('neck', *neck); R('head', *head); R('jaw', jaw, 0, 0); R('ear_r', ears, -.10, 0); R('ear_l', ears * .7, .16, 0); R('tail0', -.75 - (p * .8), wag * .5 * amp, 0); [R(f'tail{i}', .26, wag * .4 * amp, 0) for i in (1, 2, 3)]


def act(d, name, f0, f1, path=None, fps=24.0):
    for f in range(f0, f1 + 1):
        pose(d, name, (f - f0) / fps)
        if path: x, y, yaw = path(f); d['root'].location = (x, y, d['root'].location.z); d['root'].rotation_euler = (0, 0, math.radians(yaw))
        for k, o in d.items(): o.keyframe_insert('rotation_euler', frame=f); (k in ('root', 'body')) and o.keyframe_insert('location', frame=f)


def lowest(d): bpy.context.view_layer.update(); return {k: min((c.matrix_world @ Vector(v)).z for c in d[k].children for v in c.bound_box) for k in d if k.startswith('paw')}
