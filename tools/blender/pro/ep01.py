"""Episode 1, The Loudest Popcorn (cinema, the film runs: Brutus, Bix, Lorde Sombrio out of the screen, Max Knuckle left alone in the film, nine people in the seats). Commands: see epi.py. The film itself: film01.py -> assets/film/ep01."""
import math, os, random
import bpy, numpy as np
from mathutils import Matrix, Vector
import acts, cast, effects as fx, epi, figure_rig as rig, starclip
from city import cinema, kit, rooms
from epi import body, cuts, hide, lerp, lin, move, shake, shot
from figure import surf

W, UP, FWD, rad = rig.W, (0, 0, 1), (0, -1, 0), math.radians
REEL = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'assets', 'film', 'ep01')
XB, XL, XX = 12.575, 14.425, 15.8125                                             # front row: Brutus on a love seat, an empty love seat, Bix
SY, STAGE = cinema.SY, cinema.SZ
TUB = (XB, 22.72, .90)                                                            # Brutus's popcorn, in front of his belly
CORN = (13.90, 21.86, .455)                                                        # the bucket of kernels, on the empty seat
POP = (0xfff4c8, 0xffe9a0, 0xfffbe8)
sd_ = (('l', 1), ('r', -1))


# ------------------------------------------------------------------ the place
def begin(s, reel, seat2=True):
    """Front row with two love seats in the middle, the film on the screen (reel(f) -> film frame), light of the film on the people."""
    D = bpy.data.objects; new = []
    for i in (4, 5, 6, 7): o = D[f'cinema_seat.{i:03d}']; s.static.remove(o); D.remove(o)
    for i in (5, 7): o = D[f'cinema_arm.{i:03d}']; s.static.remove(o); D.remove(o)
    dy = s.at(0, -.08) - s.at(0, 0)
    for i in (4, 6, 8): D[f'cinema_arm.{i:03d}'].location += dy
    for nm in ('cinema_loveseat', 'cinema_loveseat.001'): o = D[nm].copy(); D[nm].users_collection[0].objects.link(o); o.location += s.at(0, 2 * cinema.PITCH, -.70) - s.at(0, 0); s.static.append(o)
    rig.up(); s.fz = s.o.z; s.off = {}; s.reel = reel; film(s, D['SCREEN_cinema'].data.materials[0], reel); r = random.Random(2)
    l = bpy.data.lights.new('screenlight', 'AREA'); l.size = 5; o = D.new('screenlight', l); s.sc.collection.objects.link(o); o.location = s.at(13.5, 27.9, 4.4); o.rotation_euler = (s.at(13.7, 21.0, 1.0) - o.location).to_track_quat('-Z', 'Y').to_euler(); o.visible_camera = False
    for f in range(0, s.n + 1, 3): q = reel(f); red = q < 100; l.energy = 330 * (1 + .22 * r.uniform(-1, 1)); l.color = (1, .62, .50) if red and (f // 18) % 2 else (.80, .86, 1) if (f // 24) % 2 else (1, .84, .66); l.keyframe_insert('energy', frame=f); l.keyframe_insert('color', frame=f)
    s.touch = {}; s.static = [o for o in s.static if 'beam' not in o.name]; epi.park(s)


def film(s, m, reel, node=None):
    t = node or next(n for n in m.node_tree.nodes if n.type == 'TEX_IMAGE'); im = bpy.data.images.load(os.path.abspath(os.path.join(REEL, 'f_0000.jpg')), check_existing=False); im.source = 'SEQUENCE'; t.image = im; u = t.image_user; u.frame_duration = 1000; u.frame_start = 1; u.use_auto_refresh = True; u.use_cyclic = False
    for f in range(0, s.n + 1): u.frame_offset = int(round(max(0, min(259, reel(f))))) - f; u.keyframe_insert('frame_offset', frame=f)


GAIN = 2.2                                                                         # contrast of the rings


def crest(nt, amp, glow):
    """The picture is brighter on top of a wave and darker in the trough, so the rings read without sound."""
    N, K = nt.nodes, nt.links; c = N.new('ShaderNodeTexCoord'); x = N.new('ShaderNodeSeparateXYZ'); m = N.new('ShaderNodeMath'); m.operation = 'MULTIPLY_ADD'; m.inputs[1].default_value = GAIN * glow / amp; m.inputs[2].default_value = glow; q = N.new('ShaderNodeMath'); q.operation = 'MAXIMUM'; q.inputs[1].default_value = .25 * glow
    K.new(c.outputs['Object'], x.inputs[0]); K.new(x.outputs['Z'], m.inputs[0]); K.new(m.outputs[0], q.inputs[0]); K.new(q.outputs[0], N['Principled BSDF'].inputs['Emission Strength'])


def wave(s, f0, f1, f, hit=(.4, -1.7), **k):
    """The picture ripples like water from f on (between f0 and f1 a rippling copy stands in for the screen). hit: from the middle of the screen, in metres."""
    scr = bpy.data.objects['SCREEN_cinema']; hide(scr, (0, f0 == 0), *([(f0, True)] if f0 else []), (f1, False)); im = bpy.data.images.load(os.path.abspath(os.path.join(REEL, 'f_0000.jpg')), check_existing=False); k = dict(dict(amp=.075, speed=1.5, glow=1.9), **k)      # the copy stands clear of the wall by the height of its waves: no dark rings
    R = fx.ripple(im, s.at(13.5, SY - .012 - 1.1 * k['amp'], STAGE + cinema.SH / 2), cinema.SW, cinema.SH, f, f1 - 2, hit=hit, normal=s.at(0, -1) - s.at(0, 0), **k); hide(R[0], (0, f0 > 0), *([(f0, False)] if f0 else []), (f1, True)); q = R[0].data.materials[0].node_tree.nodes['Principled BSDF'].inputs; q['Roughness'].default_value = .12; q['Coat Weight'].default_value = .8; crest(R[0].data.materials[0].node_tree, k['amp'], k['glow']); film(s, R[0].data.materials[0], s.reel)      # water, not a mirror of the lamps and the hall


def lamp(s, at, to, watts, size=1.0, col=(1, .90, .78), mirror=True): s.key(at, to, watts, size, col).visible_glossy = mirror      # mirror=False: no white flash on the polished helmet


def kernels(s, n=130):
    """A big striped bucket full of raw kernels: (bucket, heap of kernels, heap of popcorn that replaces it)."""
    q = 1.75; k = kit.Batch('cornb'); cinema.bucket(k, 0, 0, 0, q, False); k.cyl((0, 0, .008), .055 * q, .012, cinema.m_()['stripeW'], 16); o = k.done(coll='fx'); r = random.Random(6)
    k = kit.Batch('corn'); g = [surf(c, .35, coat=.5) for c in (0xf2b01e, 0xe89a12, 0xffc94a)]; k.cyl((0, 0, .17 * q * .84), .078 * q * .93, .01, g[1], 20)
    for _ in range(n * 2): a, u = r.uniform(0, 6.28), math.sqrt(r.random()); k.ball((.122 * u * math.cos(a), .122 * u * math.sin(a), .17 * q * .86 + .034 * (1 - u * u) + r.uniform(0, .006)), r.uniform(.0085, .0115), g[r.randrange(3)], 7, 5, .8)
    c = k.done(coll='fx'); k = kit.Batch('cornp'); k.cyl((0, 0, .17 * q * .86), .078 * q * .93, .01, cinema.m_()['pop2'], 20); cinema.popcorn(k, 0, 0, .17 * q * .88, 150, .125, .125, r, .10, .018); p = k.done(coll='fx')
    for x in (o, c, p): x['prop'] = 1; s.moving.append(x.name)
    return o, c, p


def tub(s):
    """Brutus's own popcorn, the size of a bin."""
    s.moving.append('cinema_beam'); q = 2.1; k = kit.Batch('xlpop'); cinema.bucket(k, 0, 0, 0, q, False); k.cyl((0, 0, .008), .055 * q, .012, cinema.m_()['stripeW'], 16); k.cyl((0, 0, .17 * q * .86), .078 * q * .93, .01, cinema.m_()['pop2'], 20); cinema.popcorn(k, 0, 0, .17 * q * .88, 150, .13, .13, random.Random(3), .10, .017); o = k.done(coll='fx'); o.matrix_world = Matrix.Translation(s.at(*TUB)) @ Matrix.Rotation(rad(s.rz), 4, 'Z'); rig.up(); o['prop'] = 1; s.moving.append(o.name); return o


# ------------------------------------------------------------------ people in seats
def sitter(s, key, x, back, spec, z=0.0, depth=.45, seq=None, hands=None, when=None, hold=(), route=None, flat=None, **k):
    """An actor in a chair that faces the screen. back = y of the backrest; when(f) -> frame of the sitting down (0..30 sits, 60 = seated)."""
    B = {}
    def hook(a):
        a.matrix_world = Matrix.Translation(s.at(x, back + .6, z)) @ Matrix.Rotation(rad(180 + s.rz), 4, 'Z'); rig.up(); B.update(acts.seat(a, s.clips, s.at(x, back).xy, 180 + s.rz, seat=s.fz + z + .45, depth=depth, floor=s.fz + z, left='lap', right='lap', rest='pouf')); p = rooms.local(s.place, Vector((*B['mark'], s.fz))); B['at'] = (p.x, p.y); a.matrix_world = Matrix.Translation((*B['mark'], s.fz + z)) @ Matrix.Rotation(rad(180 + s.rz), 4, 'Z'); rig.up()
        if flat: a['flat'] = flat
    def rt(f):
        d = dict(x=B['at'][0], y=B['at'][1], yaw=180); d.update(route(f, B) if route else {}); d['seat'] = (when(f) if when else 60, 0, 30, B)
        if hands: d['hands'] = lambda b, g: hands(b, f)
        return d
    a, b = body(s, key, seq or [(0, 'Idle_Loop', .8, 0, sum(map(ord, key)) % 40)], rt, spec, hold=hold, hook=hook, **k); s.loose = [q for q in s.loose if q[0] is not a] if not route else s.loose; s.sat = getattr(s, 'sat', []) + [a]; return a, b


def cape(a, f0, f1):
    """On a chair the cape is tucked away under him (figure_rig.settle); between f0 and f1, while he stands up, it comes out again."""
    P = [p for p in a.pose.bones if p.name.startswith('x_cape')]; assert P, [p.name for p in a.pose.bones if p.name.startswith('x_')]
    for p in P:
        for f in range(f0 - 1, f1 + 2): p.scale = (1, .06 + .94 * W(f, f0, f1), 1); p.keyframe_insert('scale', frame=f)


def lap(b, w=0.0): return {sd: dict(p=('spine_02', (sg * b.TW * .30, b.f - .26, b.L + .13 + w)), pole=(sg, .5, -.3), thumb=(-sg, 0, .3), hand=(-sg * .15, -1, -.15), shape='relax') for sd, sg in sd_}


def blend(A, B, k):
    if k <= 0: return A
    if k >= 1: return B
    o = {}; at = lambda d: ('mix', *d['mix']) if 'mix' in d else d['p']
    for sd in 'lr': a, b = A[sd], B[sd]; o[sd] = dict(b if k > .5 else a, mix=(at(a), at(b), k)); o[sd].pop('p', None)
    return o


def boo(b, f, ph): return {sd: dict(p=('spine_02', (sg * (b.TW / 2 + .10), b.f - .24, b.top + .24 + .10 * math.sin(f * .75 + ph + (sg > 0) * 2))), pole=(sg, .2, -.3), thumb=(-sg, 0, .2), hand=(sg * .1, -.2, 1), shape='fist') for sd, sg in sd_}


def ears(b): return {sd: dict(p=('Head', (sg * (b.hx + .055), b.fy + .10, b.chin + b.HH * .48)), pole=(sg, .2, -.2), thumb=(0, .5, .8), hand=(-sg * .15, .25, 1), shape='flat') for sd, sg in sd_}


def finger(b, f=0): return dict(p=('Head', (-.055, b.fy - .105, b.chin - .055)), pole=(-1, .2, -.5), thumb=(.4, .3, .5), hand=(.16, .10, 1), shape='point')


ROWS = (('r19', 11.1875, 1), ('r17', 13.0375, 1), ('r04', 13.9625, 1), ('r05', 15.8125, 1), ('r20', 16.7375, 1), ('r02', 11.1875, 2), ('r24', 12.575, 2), ('r16', 14.425, 2), ('r03', 16.7375, 2))


def public(s, act, only=None):
    """Nine people in the two rows behind. act(i, b, f, ph) -> spec."""
    P = []
    for i, (key, x, row) in enumerate(ROWS):
        if (only and key not in only) or os.environ.get('CROWD') == '0': continue
        big = row == 2 and 12 < x < 15; y = cinema.YF - cinema.PITCH * row - .66 - .08 * (row == 2); P.append(sitter(s, key, x, y - (.33 if big else .25), lambda b, f, i=i: act(i, b, f, i * 1.7), z=.35 * row, depth=.54 if big else .46, thin=3)[0]); epi.park(s, P[-1])
    s.crowd = P; [s.off.__setitem__(a.name, lambda f: True) for a in P]; return P


def there(s, a, p):
    """Place point -> arm target in the space of the actor."""
    return (None, a.matrix_world.inverted() @ (p if isinstance(p, Vector) else s.at(*p)))


CR = 22                                                                           # frames between two crunches


def brutus(s, spec=None, busy=None, t0=0, corn=None, mouth=None):
    """He eats: right hand from the tub to the mouth, crunch on every CR-th frame. busy(f) 0..1: the right hand does something else (corn(b, f) -> arm)."""
    ref = {}
    def feed(f): t = (f + t0) % CR; return lerp([(0, 1), (3, 1), (9, 0), (13, 0), (19, 1), (CR, 1)], t), t
    def sp(b, f):
        k, t = feed(f); q = busy(f) if busy else 0; d = dict(r=dict(p=b.front(-.2, .7, .2), pole=(-1, .1, -.4), thumb=UP, shape='relax'), l=dict(p=b.front(.5, .3, .3), pole=(1, .3, -.4), thumb=UP, shape='flat'), head=(6 * (1 - k) * (1 - q) - 3, 0, 0), emo='happy', vis=(('E' if k > .8 and t > 15 else 'M' if t % 4 < 2 else 'A') if q < .5 else 'E'), blink=0.0); return dict(d, **(spec(b, f) or {})) if spec else d
    def hands(b, f):
        a = ref['a']; k, t = feed(f); q = busy(f) if busy else 0; T = TUB; z = T[2] + .36; dip = there(s, a, (T[0] + .05, T[1] - .03, z + .07 + .10 * math.sin(math.pi * k))); mo = ('Head', (-.03, b.fy - .06, b.chin + b.HH * .05)); r = dict(mix=(dip, mo, k), pole=(-1, .1, -.35), thumb=(.3, -.5, .6), hand=(.55, -.35, -.75 + 1.3 * k))
        if q > 0: c = corn(b, f); r = dict(c, mix=(('mix', *r['mix']), ('mix', *c['mix']) if 'mix' in c else c['p'], q)) if q < 1 else c; r.pop('p', None) if 'mix' in r else None
        return dict(l=dict(p=there(s, a, (T[0] - .20, T[1] - .10, T[2] + .17)), pole=(1, .3, -.35), thumb=UP, hand=(-.45, -1, .10)), r=r)
    b0 = {}
    def hook_hands(b, f): return hands(b, f)
    def sp2(b, f): ref['a'] = bpy.data.objects['brutus']; return sp(b, f)
    a, b = sitter(s, 'brutus', XB, 21.43, sp2, depth=.54, hands=hook_hands); tub(s); s.touch[a.name] = ('xlpop', 'cornb', 'corn', 'cinema_love', 'cinema_arm'); return a, b


def crunch(s, a, frames, power=1.0, view=None):
    """Crumbs out of the mouth on the beat."""
    b = rig.prepare(a)
    for i, f in enumerate(frames):
        p = epi.boneat(a, 'Head', f, (0, b.fy - .05, b.chin + b.HH * .18)); d = (a.matrix_world.to_3x3() @ Vector((0, -1, 0))); fx.scatter(p, f, min(s.n, f + 34), 'chunk', POP, int(16 * power), .016, speed=1.5 * power, up=1.5 + .6 * power, floor=s.fz, seed=11 + i, direction=(d.x, d.y), spread=1.0, tag='crumb')


def bix(s, spec, **k):
    a, b = sitter(s, 'bix', XX + .05, 21.59, spec, depth=.46, **k); s.touch[a.name] = ('cinema_', ); return a, b


# ------------------------------------------------------------------ Lorde Sombrio's own things
def bar(f, K): return lin(K, f)


def wheel(s, a, f0, f1, side=(.42, -.10), up=.10):
    """The little wheel everybody hates, over his head."""
    B = rig.prepare(a); C = {}
    for f in range(f0, f1): s.sc.frame_set(f); C[f] = a.matrix_world @ rig.frame(a, 'Head') @ Vector((0, 0, B.crown + .30))
    for i in range(8):
        g = kit.Batch(f'wheel{i}'); g.ball((0, 0, 0), .024, surf(0xffffff, .3, emit=5.0), 14, 8); o = g.done(coll='fx')
        def dot(f, i=i):
            if not f0 <= f < f1: return None
            q = (i - f / 3.0) % 8 / 8; t = math.pi / 4 * i; z = (.35 + .95 * q) * W(f, f0 - 1, f0 + 4); R = (s.cam.matrix_world.to_3x3() if s.cam else Matrix()).col; s.sc.frame_set(f); M = s.cam.matrix_world.to_3x3(); return Matrix.Translation(C[f] + M @ Vector((.13 * math.sin(t), .13 * math.cos(t), 0))) @ Matrix.Diagonal((z, z, z, 1))
        move(o, s.n, dot)


def percent(s, a, L):
    """The saber has a little battery display on a swivel ring over the guard, like a cheap charger: a real thing, it always turns to the camera. L = [(first frame, last frame, text)]"""
    h = next(o for o in a.children_recursive if o.type == 'MESH' and o.name.split('.')[0].endswith('saber')); w, z = .345, .170; b = kit.Batch('readout'); k = surf(0x14151c, .35, .3); b.box((0, 0, 0), (w, z, .034), k, .010); b.box((0, 0, .0175), (w - .036, z - .036, .003), surf(0x1c0606, .25, coat=.6), .002); b.box((0, -z / 2 - .012, -.020), (.070, .050, .030), surf(0x9aa0b4, .22, .9), .006); [b.box((x, z / 2 + .006, 0), (.050, .014, .020), k, .003) for x in (-.09, 0, .09)]; o = b.done(coll='fx'); s.moving.append(o.name); C = {}; F = max(q[1] for q in L)
    for f in range(0, s.n + 1):
        s.sc.frame_set(f); M = h.matrix_world; up_ = M.col[2].to_3d().normalized(); p = M @ Vector((0, 0, .215)); v = s.cam.matrix_world.translation - p; v = (v - up_ * v.dot(up_)).normalized(); C[f] = Matrix.Translation(p + v * .048) @ Matrix((up_.cross(v), up_, v)).transposed().to_4x4()
    move(o, s.n, lambda f: C[f] if f <= F else None)
    for f0, f1, t in L:
        g = kit.text(t, (0, 0, 0), .118, surf(0xffffff, .4, emit=4.5) if t != '100%' else surf(0xff4a3a, .4, emit=7.0), 0, .004, c='fx'); g['fx'] = 'text'
        def put(f, f0=f0, f1=f1): k = 1 + .22 * math.exp(-(f - f0) / 2.5) * (f0 > 0); return C[f] @ Matrix.Translation((0, 0, .021)) @ Matrix.Diagonal((k, k, k, 1)) if f0 <= f <= f1 else None
        move(g, s.n, put)


def glow(s, a, K):
    """Red light of the blade. K = [(frame, watts)]"""
    l = bpy.data.lights.new('blade', 'POINT'); l.color = (1, .10, .06); l.shadow_soft_size = .15; o = bpy.data.objects.new('blade', l); s.sc.collection.objects.link(o); c = next(x for x in a.children_recursive if x.get('fx') == 'cell' and x.get('i') == 4)
    for f in range(0, s.n + 1, 2): s.sc.frame_set(f); o.location = c.matrix_world.translation; o.keyframe_insert('location', frame=f); l.energy = lin(K, f); l.keyframe_insert('energy', frame=f)


def tip(s, a, f): s.sc.frame_set(f); return next(x for x in a.children_recursive if x.get('fx') == 'cell' and x.get('i') == 6).matrix_world.translation


def lorde(s, seq, route, spec, armed=True, **k): return body(s, 'sombrio', seq, route, spec, hold=('saber',) if armed else (), **k)


# ------------------------------------------------------------------ 1
@shot('cinema', 112, 'night')
def mastiga(s):
    """CRUNCH. Nobody hears the film any more. CRUNCH. Not even the people in the film."""
    n = s.n; c1 = 46; begin(s, lambda f: f - c1 + 20); kernels_at(s)
    a, b = brutus(s, t0=CR - 2); C = [2, 24, 46, 68, 90]
    def act(i, b_, f, ph): t = (f - 2) % CR; k = math.exp(-t / 5); return dict(**(ears(b_) if i in (1, 3, 6) else lap(b_)), head=(-4 - 9 * k, (14 if ROWS[i][1] > XB else -14), 5 * math.sin(ph)), emo='shocked' if i % 3 == 0 else 'angry', vis='E' if k > .4 else None)
    public(s, act)
    def sx(b_, f): t = (f - 2) % CR; k = math.exp(-t / 5) * (f > 1); return dict(**ears(b_), head=(6 - 12 * k, 30, 0), spine=(4 - 8 * k, 0), emo='angry', vis='E')
    x, bx = bix(s, sx); crunch(s, a, C, 1.3)
    cuts(s, [(0, (12.95, 26.05, 1.62), (12.78, 21.9, 1.22), (12.85, 25.55, 1.62), (12.70, 21.9, 1.30), (XB, 22.0, 1.6), 23), (c1, (13.35, 16.75, 3.95), (13.5, 29, 2.85), (13.35, 17.5, 3.75), (13.6, 29, 2.95), (13.5, 28, 2), 17)], 24, 5.0); shake(s, *[(f, .016, 7) for f in C]); s.off.update({x.name: lambda f: True, 'brutus': lambda f: f >= c1})


def kernels_at(s, at=CORN):
    o, c, p = kernels(s); [setattr(q, 'matrix_world', Matrix.Translation(s.at(*at))) for q in (o, c, p)]; hide(p, (0, True)); rig.up(); return o, c, p


# ------------------------------------------------------------------ 2
def portal(s, f1, C, hits, push, D=2.7):
    """Until frame f1 the screen is an opening: the wall behind it is cut out, the film hangs D metres further back (seen from C it covers exactly the same part of the picture)
    and where the screen was there is a skin of light. An actor who comes from behind walks inside the film, presses the skin out, and it shines along his outline while he passes."""
    import bmesh
    x0, x1, z0, z1 = 13.5 - cinema.SW / 2, 13.5 + cinema.SW / 2, STAGE + .001, STAGE + cinema.SH; far = s.at(0, 1) - s.at(0, 0); side = s.at(1, 0) - s.at(0, 0)
    for nm in ('cinema_stage', 'cinema_hall_N', 'cinema'):
        o = bpy.data.objects[nm]; o.data = o.data.copy(); M = o.matrix_world.inverted(); R = M.to_3x3(); m = bmesh.new(); m.from_mesh(o.data); lo, hi = SY + .004, SY + 1.2; inside = lambda c, e=.0: (lambda p: x0 - e < p.x < x1 + e and lo < p.y < hi and z0 - e < p.z < z1 + e)(rooms.local(s.place, o.matrix_world @ c))
        for p, q in ((s.at(x0, 0, 0), side), (s.at(x1, 0, 0), side), (s.at(0, 0, z0), Vector((0, 0, 1))), (s.at(0, 0, z1), Vector((0, 0, 1)))):
            F = [f for f in m.faces if any(lo < rooms.local(s.place, o.matrix_world @ v.co).y < hi for v in f.verts)]; bmesh.ops.bisect_plane(m, geom=F + list({e for f in F for e in f.edges}) + list({v for f in F for v in f.verts}), plane_co=M @ p, plane_no=(R @ q).normalized())
        bmesh.ops.delete(m, geom=[f for f in m.faces if inside(f.calc_center_median())], context='FACES'); m.to_mesh(o.data); m.free()
    [hide(o, (0, True), (f1, False)) for o in bpy.data.objects if o.name.startswith('cinema_beam')]; scr = bpy.data.objects['SCREEN_cinema']; hide(scr, (0, True), (f1, False)); mid = s.at(13.5, SY - .012, STAGE + cinema.SH / 2); nor = s.at(0, -1) - s.at(0, 0); im = bpy.data.images.load(os.path.abspath(os.path.join(REEL, 'f_0000.jpg')), check_existing=False); h0 = hits[0]; f0 = push[0][0]
    R = fx.ripple(im, mid, cinema.SW, cinema.SH, f0, f1 - 2, normal=nor, amp=0, speed=1.5, glow=1.9, more=[(*q[:3], q[3] * .8) for q in hits])[0]; c = s.at(*C); k = ((mid - c).dot(far) + D) / (mid - c).dot(far); R.matrix_world = Matrix.Translation(c) @ Matrix.Scale(k, 4) @ Matrix.Translation(-c) @ R.matrix_world; crest(R.data.materials[0].node_tree, h0[3], 1.9); film(s, R.data.materials[0], s.reel)
    G = fx.ripple(0xffffff, mid, cinema.SW, cinema.SH, f0, f1 - 2, normal=nor, amp=0, speed=1.5, more=hits, push=push)[0]; G.name = 'fx_ripple_skin'; [hide(o, (0, False), (f1, True)) for o in (R, G)]
    m = bpy.data.materials.new('skin'); m.use_nodes = True; nt = m.node_tree; N, K = nt.nodes, nt.links; N.remove(N['Principled BSDF']); out = N['Material Output']; new = lambda kind, **k: (lambda n: [setattr(n, a, v) for a, v in k.items()] and n or n)(N.new(kind))
    def mth(op, a, b=None, c_=None):
        n = new('ShaderNodeMath', operation=op)
        for i, v in enumerate((a, b, c_)):
            if v is not None: K.new(v, n.inputs[i]) if hasattr(v, 'links') else setattr(n.inputs[i], 'default_value', v)
        return n.outputs[0]
    ao = new('ShaderNodeAmbientOcclusion', samples=8); ao.inputs['Distance'].default_value = .12; ao2 = new('ShaderNodeAmbientOcclusion', samples=8, inside=True); ao2.inputs['Distance'].default_value = .12; tc = new('ShaderNodeTexCoord'); xy = new('ShaderNodeSeparateXYZ'); K.new(tc.outputs['Object'], xy.inputs[0])
    rim = mth('POWER', mth('MULTIPLY', mth('MAXIMUM', mth('SUBTRACT', 1.0, ao.outputs['AO']), mth('SUBTRACT', 1.0, ao2.outputs['AO'])), 1.9), 2.0); rim = mth('MULTIPLY', rim, mth('MINIMUM', 1.0, mth('MAXIMUM', 0.0, mth('MULTIPLY', mth('ADD', xy.outputs['Y'], cinema.SH / 2 - .10), 6.0)))); ring = mth('MULTIPLY', mth('MAXIMUM', xy.outputs['Z'], 0.0), 1 / h0[3]); a = mth('MINIMUM', mth('ADD', mth('ADD', mth('MULTIPLY', rim, 1.0), mth('MULTIPLY', ring, .36)), .02), .96)
    tr, em, gl, mx, ad = N.new('ShaderNodeBsdfTransparent'), N.new('ShaderNodeEmission'), N.new('ShaderNodeBsdfGlossy'), N.new('ShaderNodeMixShader'), N.new('ShaderNodeMixShader'); em.inputs[0].default_value = (.45, .82, 1, 1); K.new(mth('ADD', mth('MULTIPLY', rim, 4.0), 1.8), em.inputs[1]); gl.inputs['Roughness'].default_value = .16; ad.inputs[0].default_value = 0.0          # no mirror: the lit window of the booth drew thin lines on it
    K.new(tr.outputs[0], ad.inputs[1]); K.new(gl.outputs[0], ad.inputs[2]); K.new(a, mx.inputs[0]); K.new(ad.outputs[0], mx.inputs[1]); K.new(em.outputs[0], mx.inputs[2]); K.new(mx.outputs[0], out.inputs['Surface']); G.data.materials.clear(); G.data.materials.append(m); G.visible_shadow = False; return R, G


@shot('cinema', 158, 'night')
def sai(s):
    """He walks towards us inside the film, puts his hand against the picture, it swells, and he comes through it, piece by piece. Off the stage, and he lands in front of the man with the popcorn."""
    n = s.n; A1, c1 = 86, 92; J0, J1 = c1 + 4, c1 + 20; XS = 13.9; begin(s, lambda f: OUT_ + min(max(0, (f - 14) * .7), 34) if f < c1 else 136); kernels_at(s); LX, LY = 12.95, 24.05; TH, TB = 15, 31          # frames: the hand, the chest at the screen
    H = lambda u: .95 * (1 - u) + 4 * .75 * u * (1 - u)
    def route(f):
        if f < c1: return dict(x=XS, y=27.55, yaw=0, z=STAGE)
        u = min(1, max(0, (f - J0) / (J1 - J0))); return dict(x=13.2 + (LX - 13.2) * u, y=26.75 + (LY - 26.75) * u, yaw=0, z=0, air=H(u) if f < J1 else 0, sink=.10 * W(f, c1, J0 - 1) * (1 - W(f, J0 - 1, J0 + 1)) + .085 * W(f, J1 - 1, J1 + 3) * (1 - W(f, J1 + 5, J1 + 14)))
    def spec(b, f):
        u = W(f, J0 - 1, J0 + 5) * (1 - W(f, J1 - 1, J1 + 6)); p = W(f, c1 + 34, c1 + 42); wide = {sd: dict(p=('spine_02', (sg * (b.TW / 2 + .34), .10, b.top + .06)), pole=(sg, .4, .1), thumb=(0, -1, .1), hand=(sg, 0, .2), shape='fist') for sd, sg in sd_}
        A = blend(blend({sd: dict(p=rig.rest_arm(b, sg), pole=(sg, .4, -.3), thumb=FWD, shape='fist') for sd, sg in sd_}, wide, u), dict(r=dict(p=('spine_02', (-.18, b.f - b.AL * .66 + .03 * math.sin(f * 1.1), b.top - .06)), pole=(-1, .3, -.3), thumb=UP, hand=(.05, -1, -.12), shape='point'), l=dict(p=('spine_02', (b.TW * .5 + .12, b.f - .03, b.L + .12)), pole=(1, .5, 0), thumb=(0, .3, 1), hand=(-.6, -.6, -.2), shape='fist')), p)
        h = W(f, 6, 15) * (1 - W(f, 36, 48))
        if h > 0: A = blend(A, dict(r=dict(p=('spine_02', (-b.TW * .34, b.f - b.AL * .86, b.top - .02)), pole=(-1, .3, -.4), thumb=(.3, 0, 1), hand=(0, -.25, 1), shape='open'), l=A['l']), h)
        return dict(**A, head=(12 * W(f, J1, J1 + 6) + 6 * h, 0, 0), spine=(9 * p + 7 * h, 0), emo='angry' if f < c1 + 40 else 'rage', fx=dict(saber=0.0), vis=('A', 'E', 'O')[int(f) // 4 % 3] if f > c1 + 40 or 44 < f < 84 else None)
    L, bl = lorde(s, [(0, 'Walk_Loop', 1, 0, 0), (A1 - 5, 'Idle_Loop', 1, 0, 6)], route, spec, walk=A1, lock=[(J1 + 1, J1 + 3), (J1 + 16, n)], armed=False)
    a, b = brutus(s, lambda b_, f: dict(emo='happy', look=(0, .4 * W(f, J1, J1 + 6))) if f < J1 else dict(emo='neutral', look=(0, .6)), t0=8); crunch(s, a, [f for f in range(c1, n) if (f + 8) % CR == 0], 1.2)
    def sx(b_, f): k = W(f, J1 - 4, J1 + 2); return dict(**blend(lap(b_), {sd: dict(p=('Head', (sg * b_.hx * .9, b_.fy - .06, b_.chin + .03)), pole=(sg, .3, -.4), thumb=(-sg, .2, .4), hand=(-sg * .5, .1, 1), shape='open') for sd, sg in sd_}, k), head=(-6 * k, 34, 0), emo='shocked', vis='O' if f > J1 - 6 else None)
    x, bx = bix(s, sx); at = lambda f, bone, p: (lambda q: (q.x - 13.5, q.z - STAGE - cinema.SH / 2, q.y - SY))(rooms.local(s.place, epi.boneat(L, bone, f, p))); T = [(f, *(lambda q: (rooms.local(s.place, q).x - 13.5, rooms.local(s.place, q).z - STAGE - cinema.SH / 2, rooms.local(s.place, q).y - SY))(starclip.hand(L, 'r', f))) for f in range(0, c1)]; TH = next(f for f, _, _, y in T if y < .10); hx, hz = T[TH][1:3]; body_ = [(f, *at(f, 'spine_02', (0, bl.f, bl.L + bl.TH * .5))) for f in range(0, c1)]; TB = next(f for f, _, _, y in body_ if y < 0); TE = next(f for f, _, _, y in body_ if y < -.75); cx, cz = body_[TB][1:3]; print('CROSS hand', TH, 'chest', TB, 'free', TE)
    portal(s, c1, (11.0, 24.6, 1.8), [(TH + 1, hx, hz, .060), (TB, cx, cz, .085), (TB + 7, cx, cz - .2, .06), (TE, cx, cz, .075)], [(TH - 7, TH + 1, hx, hz, .24, .20), (TB - 6, TB, cx, cz, .16, .42)])
    l = bpy.data.lights.new('gate', 'POINT'); l.color = (.45, .82, 1); l.shadow_soft_size = .35; o = bpy.data.objects.new('gate', l); s.sc.collection.objects.link(o); o.location = s.at(XS - .75, SY - .45, 2.3)
    for f, v in ((0, 0), (TH, 0), (TH + 2, 26), (TB - 3, 14), (TB + 1, 60), (TE, 34), (TE + 14, 0)): l.energy = v; l.keyframe_insert('energy', frame=f)
    fx.dust(s.at(LX, LY - .1, .01), J1, .9, col=0x8a7f92); lamp(s, (11.6, 24.6, 3.4), (13.8, 27.5, 2.0), 130, 1.2, mirror=False); lamp(s, (10.2, 24.9, 3.2), (12.9, 23.4, 1.4), 110, 1.0, (.80, .88, 1), mirror=False); lamp(s, (15.6, 31.2, 3.6), (13.9, 30.0, 1.9), 90, 1.0, (1, .30, .16), mirror=False)
    cuts(s, [(0, (10.75, 24.35, 1.80), (13.75, 29.2, 2.18), (11.15, 24.75, 1.80), (13.85, 28.5, 2.10), lambda f: body_at(s, L, f), 20), (c1, (8.35, 23.35, 1.70), (13.0, 24.9, 1.60), (8.75, 23.40, 1.66), (12.85, 23.10, 1.36), (12.9, 23.6, 1.4), 18)], 18, 6.0); shake(s, (TB, .012, 8), (J1, .035, 12)); s.off.update({x.name: lambda f: True, 'brutus': lambda f: f < c1, L.name: lambda f: f < c1}); s.touch[L.name] = ('fx_ripple', 'SCREEN')


def body_at(s, a, f): return epi.boneat(a, 'spine_02', f, (0, 0, .3))


OUT_ = 101


# ------------------------------------------------------------------ 3
@shot('cinema', 136, 'night')
def sabre(s):
    """The saber! It comes on... like an old computer. Cell by cell. And the last cell does not come."""
    n = s.n; c1 = 42; LX, LY = 12.95, 24.05; begin(s, lambda f: 104 + f % 30); kernels_at(s); K = [(0, 0), (24, 0), (32, .12), (40, .12), (46, .30), (58, .34), (66, .50), (72, .55), (84, .80), (90, .82), (98, .90), (106, .97), (112, .985), (n, .99)]
    def spec(b, f):
        u = W(f, 8, 20); j = .010 * math.sin(f * 1.9) * (f > 24); up_ = ('spine_02', (-b.TW * .30, b.f - .42, b.top - .10 + j)); q = W(f, 118, 124); t = max(0, math.sin((f - 118) * .8)) * q; A = dict(r=dict(mix=(('spine_02', (-b.TW * .5 - .14, b.f - .04, b.L + .16)), up_, u), pole=(-1, .3, -.4), thumb=(-.15, -.25, 1), shape='fist'), l=dict(mix=(('mix', ('spine_02', (.10, b.f - b.AL * .64, b.top - .04)), ('spine_02', (b.TW * .5 + .12, b.f - .03, b.L + .12)), W(f, 4, 14)), ('spine_02', (-b.TW * .02 - .06 * t, b.f - .40, b.top - .04)), q), pole=(1, .4, -.3), thumb=UP, hand=(0, -1, -.1) if f < 8 else (-1, -.2, .1) if q > .5 else None, shape='point' if f < 8 or q > .5 else 'fist'))
        return dict(**A, head=(4 + 6 * W(f, 60, 70), -24 * W(f, 62, 72), 6 * W(f, 106, 112)), emo='rage' if f < 50 else 'angry' if f < 84 else 'neutral' if f < 112 else 'suspicious', fx=dict(saber=lin(K, f)), vis='A' if f < 16 and f % 8 < 5 else None, blink=1.0 if 108 < f < 111 or 128 < f < 131 else 0.0)
    L, bl = lorde(s, [(0, 'Idle_Loop', .6, 0, 0)], lambda f: dict(x=LX, y=LY, yaw=0, stance=.03), spec, lock=[(1, n)])
    a, b = brutus(s, lambda b_, f: dict(emo='shocked' if 12 < f < 44 else 'neutral', look=(-.2, .7), vis='O' if 14 < f < 60 else 'M') if f > 12 else None, busy=lambda f: W(f, 12, 18), corn=lambda b_, f: lap(b_)['r'])
    def act(i, b_, f, ph): k = W(f, 26 + i, 40 + i); return dict(**lap(b_), head=(-4 + 6 * k, (18 if ROWS[i][1] < XB else -10) * -1, 4 * math.sin(ph)), spine=(10 * k, 0), emo='shocked' if f < 60 else 'neutral', vis='O' if k > .5 and f < 60 else None)
    public(s, act); x, bx = bix(s, lambda b_, f: dict(**lap(b_), head=(-4, 40, 0), spine=(8 * W(f, 30, 44), 0), emo='panic' if f < 40 else 'suspicious', vis='O' if f < 40 else None))
    lamp(s, (10.4, 25.0, 3.2), (12.9, 23.6, 1.5), 120, 1.0); lamp(s, (14.7, 21.2, 3.0), (12.9, 24.0, 1.2), 75, 1.4, mirror=False); glow(s, L, [(0, 0), (24, 0), (40, 6), (66, 22), (112, 42), (n, 42)])
    cuts(s, [(0, (8.35, 22.75, 1.78), (12.9, 23.24, 1.42), (8.70, 22.80, 1.76), (12.9, 23.28, 1.50), (12.9, 23.9, 1.6), 19), (c1, (13.35, 21.35, 1.72), (12.78, 24.05, 2.02), (13.25, 21.60, 1.76), (12.74, 24.05, 2.06), (12.9, 23.9, 1.9), 18)], 19, 5.0)
    percent(s, L, [(24, c1 - 1, '1%'), (c1, 48, '12%'), (49, 63, '34%'), (64, 83, '62%'), (84, 97, '80%'), (98, 105, '97%'), (106, 111, '98%'), (112, n, '99%')]); wheel(s, L, 112, n + 1); s.off.update({x.name: lambda f: True, 'brutus': lambda f: f >= c1}); [hide(o_, (0, False), (c1, True)) for o_ in a.children_recursive if o_.type == 'MESH' and not o_.get('fx')]      # the lens is where his head was


# ------------------------------------------------------------------ 4
@shot('cinema', 142, 'night')
def senta(s):
    """Ninety-nine per cent. He can hardly stand there. Is this seat taken? Brutus makes room, and gives him something to hold."""
    n = s.n; arr, T0, S0, c1 = 24, 26, 44, 104; begin(s, lambda f: 138 + f * .8); o, c, p = kernels_at(s); hide(p, (0, True)); G0, G1, P0, P1 = 8, 24, 70, 86; LAP = (XL - .04, 22.60, .80)
    way = lambda f: Vector(CORN).lerp(Vector((13.20, 22.86, 1.22)), W(f, G0, G1)).lerp(Vector(LAP), W(f, P0, P1)) + Vector((0, .08, .04)) * math.sin(math.pi * W(f, P0, P1)); M = lambda f: Matrix.Translation(s.at(*way(f))); [move(q, n, M) for q in (o, c)]
    def hold_(b, f): a = bpy.data.objects['brutus']; w = way(f); return dict(p=there(s, a, (w.x - .15, w.y + .09, w.z + .24)), pole=(-.2, -1, .15), thumb=UP, hand=(-.35, -1, .05), shape='open')
    a, b = brutus(s, lambda b_, f: dict(head=(4, (-34 if G0 - 6 < f < 34 or P0 - 6 < f < P1 + 14 else -10 if f < 100 else 0), 0), spine=(4 + 14 * W(f, P0 - 8, P0 + 4) * (1 - W(f, P1 + 6, P1 + 18)), -4 * (W(f, 0, G0) * (1 - W(f, G1, G1 + 8)) + W(f, P0, P1) * (1 - W(f, P1 + 6, P1 + 18)))), emo='happy', vis=None if f < 104 else ('M', 'A')[int(f) // 3 % 2]), busy=lambda f: 1 - W(f, P1 + 6, P1 + 18), corn=hold_)
    def rl(f, B):
        t = W(f, T0, T0 + 14); y0 = B['at'][1]; return dict(x=B['at'][0] + .06 * (1 - t), y=y0 + .72 * (1 - t), yaw=180 * t if f < S0 else 180, air=.07 * math.sin(math.pi * min(1, max(0, (f - T0) / 14))))
    UPP = lambda f: math.sin(math.pi * W(f, P1 + 12, P1 + 24))                 # the left hand goes over his thigh, not through it
    def spec(b_, f):
        st = W(f, S0, S0 + 14); kn = W(f, S0 + 4, S0 + 16); got = W(f, P1 - 6, P1 + 2); up1 = W(f, S0 - 6, S0 + 8); r = dict(mix=(('spine_02', (-b_.TW * .5 - .02, b_.f - .30, b_.L + b_.TH * .45)), ('spine_02', (-b_.TW * .5 - .02, b_.f - .36, b_.L + b_.TH * .34)), kn), pole=(-.08, .62, -.78), thumb=(-.10, -.12, 1), shape='fist')
        l = dict(mix=(('mix', rig.rest_arm(b_, 1), ('spine_02', (b_.TW * .5 + .05, b_.f + .10, b_.L + .16 + .20 * UPP(f))), kn), ('spine_02', (b_.TW * .34, b_.f - .40, b_.L + .30 + .12 * UPP(f))), W(f, P1 + 14, P1 + 22)), pole=(.16, .56, -.78), thumb=UP, shape='flat' if got < .5 else 'open'); h = 30 * W(f, P1 - 10, P1 - 4) * (1 - W(f, P1 + 8, P1 + 14)); return dict(r=r, l=l, head=(6 * st + .4 * h, h - 20 * W(f, 124, 130), 0), emo='neutral' if f < P1 - 8 else 'suspicious' if f < 118 else 'tired', fx=dict(saber=.99), look=(-.3 if 60 < f < 70 else 0, 0), blink=1.0 if f % 37 in (4, 5, 6) else 0.0)
    L, bl = sitter(s, 'sombrio', XL + .07, 21.43, spec, depth=.54, route=rl, when=lambda f: f - S0, seq=[(0, 'Idle_Loop', .8, 0, 0)], hold=('saber',)); s.touch[L.name] = ('cinema_', 'cornb', 'corn')
    def act(i, b_, f, ph): return dict(**lap(b_), head=(-2, max(-34, min(34, -26 * (XL - ROWS[i][1]))) , 4 * math.sin(ph)), spine=(6, 0), emo=('neutral', 'suspicious', 'shocked')[i % 3], blink=1.0 if (f + 9 * i) % 41 < 3 else 0.0)
    public(s, act); x, bx = bix(s, lambda b_, f: dict(**lap(b_), head=(-6 * W(f, 30, 40), 44 * W(f, 6, 12), 0), spine=(-4, -8 * W(f, S0, S0 + 12)), emo='shocked' if f < 90 else 'suspicious', vis='O' if 30 < f < 60 else None))
    lamp(s, (12.0, 26.4, 3.6), (14.0, 22.0, 1.2), 150, 1.4); glow(s, L, [(0, 26), (n, 26)])
    cuts(s, [(0, (13.75, 28.35, 2.35), (13.98, 21.9, 1.42), (13.85, 27.8, 2.25), (14.05, 21.9, 1.40), (XL, 22.2, 1.4), 19), (c1, (14.95, 25.35, 1.62), (14.52, 22.1, 1.30), (14.88, 25.15, 1.60), (14.52, 22.1, 1.30), (XL, 22.2, 1.5), 21)], 19, 7.0)
    percent(s, L, [(0, n, '99%')]); wheel(s, L, 0, n + 1); s.off.update({x.name: lambda f: True})


# ------------------------------------------------------------------ 5
@shot('cinema', 168, 'night')
def sozinho(s):
    """In the film the hero hits the air. Boo! Everybody can see where the villain is: in the front row, with a bucket. Bix heaves him out of the seat, bucket and all, and shoves him back to the screen. The screen says no."""
    n = s.n; c1, S0, S1, c2 = 42, 50, 72, 104; F0 = c2 + 28; begin(s, lambda f: 146 + f if f < c1 else 214 + abs((f - c2 + 45) % 90 - 45)); o, c, p = kernels(s); hide(p, (0, True)); LAP = (XL - .04, 22.60, .80); PX = 13.55; YS = 28.02; MK = {}
    # a: front row from behind, he sits there; b: out of the seat; c: against the screen
    U = lambda f: W(f, S1 - 2, c2 + 6); V_ = lambda f: lerp([(S1 - 2, 0), (c2 + 6, 1)], f)
    def lo(f):                                                                     # he is pushed out of the row, towards the middle of the stage
        d = max(0.0, f - (S1 - 2)) / 24 * .92; return (MK['x'] - .34 * d * W(f, S1 + 8, S1 + 22), MK['y'] + .88 * d, 180 + 18 * W(f, S1 + 4, S1 + 20))
    def rl(f, B):
        MK.update(x=B['at'][0], y=B['at'][1])
        if f < c2: x, y, w = lo(f); return dict(x=x, y=y, yaw=w, pitch=-6 * W(f, S1 - 4, S1 + 4))
        return dict(x=PX, y=YS + lerp([(c2, .34), (F0 - 12, .46), (F0 - 6, .40), (F0, .45), (n, .45)], f), yaw=180, z=STAGE, pitch=-7 * (1 - W(f, F0, F0 + 10)) - 2 * math.sin(f * .7) * (f < F0), stance=.05)
    def sl(b_, f):
        up_ = W(f, S0 - 2, S0 + 14); q = W(f, F0 + 4, F0 + 14) if f >= c2 else 0; r0 = ('spine_02', (-b_.TW * .5 - .02, b_.f - .36, b_.L + b_.TH * .34)); r1 = ('spine_02', (-b_.TW * .5 - .20, b_.f - .30, b_.L + b_.TH * .66)); l0 = ('spine_02', (b_.TW * .34, b_.f - .40, b_.L + .30)); l1 = ('spine_02', (b_.TW * .5 + .02, b_.f - .30, b_.L + b_.TH * .26))
        if f >= c2: r1 = ('spine_02', (-b_.TW * .5 - .24, b_.f - .16, b_.top + .06)); l1 = ('spine_02', (b_.TW * .5 + .30, b_.f - .16, b_.L + b_.TH * .66))
        return dict(r=dict(mix=(r0, r1, up_), pole=(-.35 - .65 * up_, .5 - .2 * up_, -.8 + .5 * up_), thumb=(-.10 - .22 * up_, -.12, 1), shape='fist'), l=dict(mix=(l0, l1, up_), pole=(.3 + .7 * up_, .5, -.8 + .4 * up_), thumb=UP if f < c2 else (1, 0, 0), hand=(-.55 * up_, -.9, .15) if f < c2 else (0, -1, .05), shape='open' if f < c2 else 'flat'), head=(6 * (1 - up_) + 8 * q, (24 * W(f, c1 - 2, c1 + 6) * (1 - W(f, S1, S1 + 10)) * -1 if f < c2 else -30 * (1 - q) + 58 * q), 0), emo='tired' if f < c1 else 'shocked' if f < S1 + 14 else 'tired' if f < F0 else 'suspicious', vis='O' if S0 - 4 < f < S0 + 12 else None, fx=dict(saber=.99), blink=1.0 if f % 41 in (3, 4) else 0.0)
    wh = lambda f: 60 if f < S0 else 30 * (1 - (f - S0) / (S1 - S0)) if f < S1 else 0
    L, bl = sitter(s, 'sombrio', XL + .07, 21.43, sl, depth=.54, route=rl, when=wh, seq=[(0, 'Idle_Loop', .8, 0, 0), (S1 - 2, 'Walk_Loop', 1, 0, 6), (c2, 'Idle_Loop', .5, 0, 0)], hold=('saber',), flat='cape'); s.touch[L.name] = ('cinema_', 'cornb', 'corn', 'SCREEN', 'bix_', 'fx_'); cape(L, S0 + 6, S1 + 2)
    back = {}
    for f in range(0, n + 1): s.sc.frame_set(f); back[f] = L.matrix_world @ rig.frame(L, 'spine_02')
    crook = lambda f: back[f] @ Vector((bl.TW * .5 + .07, bl.f - .19, bl.L + bl.TH * .04))
    TRAY = {f: starclip.hand(L, 'l', f) + Vector((0, 0, .055)) for f in range(c2, n + 1)}
    def corn(f): u = W(f, S0 + 2, S1 - 2); return Matrix.Translation(s.at(*LAP).lerp(crook(f), u)) if f < c2 else Matrix.Translation(TRAY[f])
    [move(q, n, corn) for q in (o, c)]                                              # from his lap to the crook of his arm, then high on his palm: he never lets go of it
    # Bix: at his side (heave), behind him (shove), on the stage, on the floor
    def behind(f): return W(f, S1 - 6, S1 + 12)
    def rx(f, B=None):
        if f < c1: return {}
        if f < c2:
            x, y, w = lo(f); u = behind(f); w2 = 292 + (w - 292) * u; d = 1.40 + (1.16 - 1.40) * u; e = rad(w); P1 = Vector((x - math.sin(e) * d, y + math.cos(e) * d)); P0 = Vector((MK['x'] + 1.22, MK['y'] - .16)); q = P0.lerp(P1, u); j = .03 * math.sin((f - c1) * .9) * (f < S1); return dict(x=q.x + j, y=q.y, yaw=w2, pitch=16 + 6 * W(f, S0 - 4, S0 + 4), hands=lambda b_, z: push(b_, f), square=1)
        d = W(f, F0, F0 + 9); y0 = YS - .64 + lerp([(c2, -.09), (F0 - 12, .02), (F0 - 6, -.03), (F0, .02)], min(f, F0)); k = W(f, F0 - 1, F0 + 9)
        return dict(x=PX - .10 - .78 * k, y=y0 + (27.36 - y0) * k, yaw=180 + 90 * k, z=STAGE, pitch=(19 + 2 * math.sin(f * 1.3)) * (1 - d) + 90 * d ** 1.6, prone=W(f, F0 + 5, F0 + 10), square=1 - d, **(dict(hands=lambda b_, z: push(b_, f)) if f < F0 + 7 else {}), air=.10 * math.sin(math.pi * min(1, max(0, (f - F0) / 9))) + .05 * math.sin(math.pi * min(1, max(0, (f - F0 - 9) / 6))), stance=.09)
    def palm(f, sg):                                                                # on his arm while he sits, on the cape afterwards
        a = back[f] @ Vector((-bl.TW * .5 - .26, .02 + sg * -.13, bl.L + bl.TH * .50)); q = back[f] @ Vector((sg * .30 - .08, .322 + .128, .82)); return a.lerp(q, behind(f)) if f < c2 else q
    def push(b_, f):
        if f < c2: return {sd: dict(mix=(there(s, bpy.data.objects['bix'], palm(f, sg)), ('spine_02', (sg * (b_.TW * .5 + .10), b_.f - .30, b_.L + b_.TH * .80)), W(f, S1 - 16, S1 - 10) * (1 - W(f, S1 + 5, S1 + 13))), pole=(sg, .4, -.3), thumb=UP, hand=(0, -.35, 1), shape='open') for sd, sg in sd_}
        d = W(f, F0 - 1, F0 + 6); return {sd: dict(mix=(there(s, bpy.data.objects['bix'], palm(min(f, F0 + 2), sg)), ('spine_02', (sg * (b_.TW * .5 + .05), b_.f - .02, b_.top + .36)), d), pole=(sg, .4, -.3), thumb=UP, hand=(0, -.35, 1), shape='open') for sd, sg in sd_}
    def sx(b_, f):
        if f < c1: return dict(**ears(b_), head=(4, 40, 0), emo='angry', vis='E')
        d = W(f, F0 - 1, F0 + 6); return dict(**push(b_, f), head=(-14 - 14 * d, 0, 0), emo='rage' if f < F0 else 'tired', vis=('A', 'E', 'O')[int(f) // 4 % 3] if c1 + 4 < f < c1 + 48 else 'E' if f < F0 else 'O')
    X, bx = sitter(s, 'bix', XX + .05, 21.59, sx, depth=.46, route=rx, when=lambda f: 60 if f < c1 else 0, seq=[(0, 'Idle_Loop', .8, 0, 0), (S1 - 8, 'Jog_Fwd_Loop', 1.0, 0, 6), (F0, 'Idle_Loop', .3, 0, 6)]); s.touch[X.name] = ('sombrio', 'cinema_')
    a, b = brutus(s, lambda b_, f: dict(emo='happy', look=(.5 * W(f, S0, S0 + 8), .2)) if f < S1 + 10 else dict(emo='neutral', look=(0, .5)), t0=4)
    def act(i, b_, f, ph): k = W(f, 4 + i, 14 + i); return dict(**blend(lap(b_), boo(b_, f, ph), k), head=(-6, 0, 5 * math.sin(f * .4 + ph)), emo='angry', vis='O' if k > .5 and (f + 3 * i) % 20 < 15 else None)
    public(s, act); [fx.scatter(s.at(x, y, z), f, c1, 'chunk', POP, 12, .034, speed=3.4, up=5.2, floor=s.fz, seed=20 + i, direction=tuple((s.at(0, 1) - s.at(0, 0)).xy), spread=.30, tag='thrown') for i, (x, y, z, f) in enumerate(((13.0, 21.1, 1.9, 10), (15.8, 21.1, 1.9, 17), (11.2, 19.9, 2.3, 22), (14.4, 19.9, 2.4, 27), (16.7, 21.1, 1.9, 32)))]
    fx.dust(s.at(PX - 1.2, 27.36, STAGE + .01), F0 + 9, .6, col=0x8a7f92); lamp(s, (11.2, 25.4, 3.6), (14.0, 22.6, 1.2), 130, 1.4, mirror=False); lamp(s, (10.2, 24.6, 3.6), (13.5, 28.0, 1.7), 90, 1.6, mirror=False); wave(s, c2, n + 1, c2 + 16, (.05, -1.6), amp=.05); glow(s, L, [(0, 26), (n, 26)])
    l = max((q for q in bpy.data.lights if q.type == 'AREA'), key=lambda q: q.size)
    for f, k in ((0, 1), (c2 - 1, 1), (c2, .30)): l.energy = 900 * k; l.keyframe_insert('energy', frame=f)          # the light in front of the screen stands right at his face there
    cuts(s, [(0, (13.75, 16.55, 3.95), (13.7, 29, 2.45), (13.75, 17.3, 3.75), (13.8, 29, 2.50), (13.8, 26, 2), 14), (c1, (16.45, 26.25, 1.65), (15.30, 22.3, 1.05), (16.60, 26.45, 1.65), (14.72, 22.95, 1.10), lambda f: epi.boneat(L, 'spine_02', f, (0, 0, .4)), 19), (c2, (12.55, 23.55, 3.10), (13.25, 28.0, 2.00), (12.60, 23.75, 3.10), (13.15, 27.9, 1.72), (13.2, 28.0, 1.8), 17)], 17, 6.0); g_ = s.key((13.7, 16.2, 4.7), (13.7, 21.5, .9), 260, 4.0, (.62, .72, 1)); g_.visible_glossy = False; [(setattr(g_.data, 'energy', v), g_.data.keyframe_insert('energy', frame=f)) for f, v in ((0, 260), (c1 - 1, 260), (c1, 0))]
    percent(s, L, [(0, n, '99%')]); wheel(s, L, 0, c2); s.off.update({'brutus': lambda f: True, X.name: lambda f: f < c1}); s.checks = [lambda s: gap(s, X, L, F0 + 9, n), lambda s: gap(s, X, L, F0 + 9, n, 'saber'), lambda s: gap(s, X, L, F0 + 9, n, 'cape'), lambda s: gap(s, X, L, F0 + 9, n, 'foot')]


def gap(s, a, b, f0, f1, part=None):
    """Smallest distance in mm between the bodies of two actors (vertices of a to the faces of b and back). part: only his saber, his cape or his shoes."""
    from mathutils.bvhtree import BVHTree
    best = (9, 0, '', '')
    for f in range(f0, f1 + 1, 3):
        s.sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); T = []
        for q in (a, b):
            for o in q.children_recursive:
                if o.type != 'MESH' or o.hide_render: continue
                if part and q is b and not (('saber' in o.name or o.get('fx') == 'cell') if part == 'saber' else 'cape' in o.name + o.parent_bone if part == 'cape' else o.parent_bone.startswith(('foot', 'ball'))): continue
                e = o.evaluated_get(dg); m = e.to_mesh(); V = [o.matrix_world @ v.co for v in m.vertices]; T.append((q, o.name, V, BVHTree.FromPolygons(V, [list(p.vertices) for p in m.polygons]) if len(m.polygons) else None)); e.to_mesh_clear()
        for qa, na, V, _ in T:
            for qb, nb, _, B in T:
                if qa is qb or B is None: continue
                for v in V[::max(1, len(V) // 60)]:
                    h = B.find_nearest(v, best[0])
                    if h[0] is not None and h[3] < best[0]: best = (h[3], f, na, nb)
    return ('gap', a.name, part or b.name, round(best[0] * 1000), 'mm at', *best[1:])


# ------------------------------------------------------------------ 6
def held_corn(s, L, bl, o, c, p, T, first=0):
    """The bucket in the crook of his left arm; at frame T the kernels are gone and the popcorn is there. first = first frame it is on screen."""
    def at(f):
        s.sc.frame_set(f); F = L.matrix_world @ rig.frame(L, 'spine_02'); j = .012 * math.sin(f * 3.1) * W(f, T - 14, T - 2) * (f < T + 26); return Matrix.Translation(F @ Vector((bl.TW * .5 + .02, bl.f - .20, bl.L + bl.TH * .10)) + Vector((j, j * .6, abs(j))))
    G = {f: at(f) for f in range(0, s.n + 1)}; [move(q, s.n, lambda f: G[f] if f >= first else None) for q in (o, c, p)]
    if first: c.animation_data_clear(); c.hide_render = c.hide_viewport = True; return G
    hide(c, (0, False), (T, True)); hide(p, (0, True), (T, False)); return G


@shot('cinema', 132, 'night')
def cem(s):
    """A hundred per cent! And red hot. Next to a bucket of kernels."""
    n = s.n; T, c1, TP = 20, 44, 74; LX, LY = 13.55, 27.75; begin(s, lambda f: 214 + abs((f + 45) % 90 - 45)); o, c, p = kernels(s)
    def sl(b_, f):
        u = W(f, T, T + 8); w = W(f, c1 + 8, c1 + 18); hot = W(f, TP - 4, TP + 2); hi = ('spine_02', (-b_.TW * .5 - .16, b_.f - .30, b_.top + .16)); lo = ('spine_02', (-b_.TW * .5 - .10, b_.f - .36, b_.L + b_.TH * .72)); side = ('spine_02', (-b_.TW * .34, b_.f - .54, b_.L + b_.TH * .52)); return dict(r=dict(mix=(('mix', lo, hi, u), side, w), pole=(-1, .3, -.3), thumb=(-.10, -.12, 1) if w < .5 else (.92, -.30, .26), shape='fist'), l=dict(p=('spine_02', (b_.TW * .5 + .05, b_.f - .30, b_.L + b_.TH * .34)), pole=(1, .5, -.4), thumb=UP, hand=(-.55, -.9, .15), shape='open'), head=(-10 * u * (1 - w) + 14 * w * (1 - hot) - 14 * hot, -14 * (1 - u) + 34 * w * (1 - hot), 0), spine=(-5 * u * (1 - w) - 6 * hot, 0), emo='neutral' if f < T else 'rage' if f < TP - 8 else 'shocked', fx=dict(saber=.99 if f < T else 1.0), vis='A' if T < f < T + 26 else 'O' if f > TP - 6 else None, blink=0.0)
    L, bl = lorde(s, [(0, 'Idle_Loop', .6, 0, 0)], lambda f: dict(x=LX, y=LY, yaw=0, z=STAGE, stance=.04), sl, lock=[(1, n)]); heap(s, lambda f: (.45 + .55 * W(f, TP + 5, TP + 24), W(f, TP + 6, TP + 30))); s.touch[L.name] = ('cornb', 'corn', 'cornp', 'fx_', 'heap'); G = held_corn(s, L, bl, o, c, p, TP)
    def sx(b_, f): k = W(f, TP, TP + 8); return dict(**blend(lap(b_), {sd: dict(p=('Head', (sg * (b_.hx + .24), b_.fy + .02, b_.chin + b_.HH * 1.05 + .04 * math.sin(f * .6 + sg))), pole=(sg, .2, -.1), thumb=(-sg, 0, .2), hand=(sg * .2, 0, 1), shape='open') for sd, sg in sd_}, k), head=(-26, -30, 0), emo='shocked' if f < TP + 12 else 'happy', vis='O' if f < TP + 12 else 'A')
    X, bx = body(s, 'bix', [(0, 'Idle_Loop', .8, 0, 0)], lambda f: dict(x=HX, y=HY, yaw=26, z=STAGE, kneel=1.0), sx); s.touch[X.name] = ('heap', 'fx_', 'pop'); at = lambda f: G[f] @ Vector((0, 0, .33)); d = s.at(0, -1) - s.at(0, 0)
    for i in range(9):
        f = TP + 3 * i; pw = (1.5, 1.25, 1.2, 1.1, 1.0, .9, .7, .6, .5)[i]; fx.scatter(at(f), f, n, 'pop', POP, int(46 * pw), .040, speed=1.9 * pw, up=5.4 * pw, floor=s.fz + STAGE, seed=30 + i, direction=(d.x, d.y), spread=2.6, tag='pop')
    fx.sparks(at(TP), TP, 1.2, 16, view=tuple(d)); fx.steam(lambda f: at(min(n, max(0, int(f)))), TP - 14, TP + 30, .07)
    lamp(s, (12.2, 24.4, 4.2), (13.4, 27.8, 2.2), 190, 1.3, mirror=False); glow(s, L, [(0, 26), (T - 1, 26), (T, 150), (T + 10, 90), (n, 90)])
    cuts(s, [(0, (13.35, 25.05, 2.62), (13.56, 27.75, 2.72), (13.38, 25.25, 2.62), (13.54, 27.75, 2.86), (13.5, 27.5, 2.6), 21), (c1, (12.75, 23.15, 1.75), (13.15, 27.8, 2.38), (12.85, 23.45, 1.72), (13.15, 27.8, 2.58), (13.4, 27.6, 2.3), 17)], 18, 6.0); shake(s, (T, .02, 8), (TP, .04, 16))
    percent(s, L, [(0, T - 1, '99%'), (T, n, '100%')]); s.off.update({X.name: lambda f: f < c1})


# ------------------------------------------------------------------ 7
E_ = [54, 70, 82, 93, 103, 112]


@shot('cinema', 120, 'night')
def prova(s):
    """One. Only to see. Mmm. CRUNCH."""
    n = s.n; LX, LY = 13.55, 27.75; begin(s, lambda f: 214 + abs((f + 45) % 90 - 45)); o, c, p = kernels(s); A0 = 10
    def k(f): return lerp([(0, 0), (A0, 0), (24, .55), (40, .55), (50, 1), (56, 1), (62, 0), (68, 1), (71, 1), (76, 0), (80, 1), (83, 1), (87, 0), (91, 1), (94, 1), (98, 0), (101, 1), (104, 1), (107, 0), (110, 1), (n, 1)], f)
    def sl(b_, f):
        q = k(f); dip = ('spine_02', (b_.TW * .34, b_.f - .30, b_.L + b_.TH * .62)); mo = ('Head', (-.02, b_.fy - .075, b_.chin + b_.HH * .10)); see = ('Head', (-.24, b_.fy - .36, b_.chin + b_.HH * .36)); one = f < 62; return dict(r=dict(mix=(dip, see, min(1, q / .55)) if one and q <= .55 else (see if one else dip, mo, (q - .55) / .45 if one else q), pole=(-1, .2, -.4), thumb=(.5, -.2, .6), hand=(.6, -.3, -.6 + 1.4 * q), shape='relax'), l=dict(p=('spine_02', (b_.TW * .5 + .05, b_.f - .30, b_.L + b_.TH * .34)), pole=(1, .5, -.4), thumb=UP, hand=(-.55, -.9, .15), shape='open'), head=(12 * (1 - W(f, 14, 24)) + (4 if f < 62 else 8 * (1 - q)), 16 * (1 - W(f, 14, 24)), 0), emo='suspicious' if f < 54 else 'shocked' if f < 60 else 'happy', look=(-.2, .1) if 22 < f < 42 else None, vis='A' if 48 < f < 53 else ('M' if f % 4 < 2 else 'A') if f > 56 else None, blink=1.0 if 31 < f < 34 else 0.0)
    L, bl = lorde(s, [(0, 'Idle_Loop', .7, 0, 0)], lambda f: dict(x=LX, y=LY, yaw=-6, z=STAGE, stance=.04), sl, lock=[(1, n)], armed=False); s.touch[L.name] = ('cornb', 'corn', 'cornp', 'fx_'); held_corn(s, L, bl, o, c, p, 0); litter(s, 260); heap(s, lambda f: (1, 1))
    b1 = rig.prepare(L); one = kit.Batch('onepop'); cinema.popcorn(one, 0, 0, 0, 5, .008, .008, random.Random(1), .012, .017); one = one.done(coll='fx'); one['prop'] = 1
    def tk(f):
        if not 14 <= f < 50: return None
        s.sc.frame_set(f); return Matrix.Translation(starclip.hand(L, 'r', f) + (s.at(0, -1) - s.at(0, 0)) * .07 + Vector((0, 0, .05)))
    move(one, n, tk); crunch(s, L, E_, 1.5); lamp(s, (12.0, 24.8, 3.9), (13.5, 27.8, 2.2), 190, 1.3)
    hd = (13.55, 27.45, 2.5); cuts(s, [(0, (12.60, 24.45, 2.15), (13.18, 27.75, 2.05), (13.05, 25.15, 2.25), (13.52, 27.75, 2.20), hd, 20), (65, (13.62, 26.15, 2.42), (13.55, 27.75, 2.46), (13.60, 26.25, 2.44), (13.55, 27.75, 2.48), hd, 24), (77, (11.35, 25.75, 1.30), (13.35, 27.75, 2.22), (11.45, 25.80, 1.30), (13.35, 27.75, 2.24), hd, 20),
             (88, (15.15, 26.25, 2.85), (13.45, 27.65, 2.30), (15.05, 26.30, 2.85), (13.45, 27.65, 2.32), hd, 24), (98, (13.45, 22.95, 2.05), (13.35, 27.8, 2.10), (13.45, 23.15, 2.05), (13.35, 27.8, 2.12), hd, 17), (108, (13.20, 26.45, 2.36), (13.54, 27.6, 2.44), (13.22, 26.52, 2.36), (13.54, 27.6, 2.44), hd, 30)], 21, 5.0)      # every bite from somewhere else, nearer and nearer; shake(s, *[(f, .018 + .004 * i, 8) for i, f in enumerate(E_)])


HX, HY = 12.30, 27.35                                                              # where Bix is buried


def heap(s, k):
    """The mountain of popcorn over Bix. k(f) -> (width, height) of the finished one."""
    R, H = .84, 1.16; r = random.Random(5); b = kit.Batch('heap'); d = cinema.m_(); z_ = lambda q: H * (1 - q ** 1.7) ** .85; P = [(R * i / 12 * .97, z_(i / 12) - .03) for i in range(12, -1, -1)]; b.lathe((0, 0, 0), [(max(.002, x), max(.0, z)) for x, z in P], d['pop2'], 28)
    for _ in range(620): a, q = r.uniform(0, 6.28), r.random() ** .62; cinema.popcorn(b, R * q * math.cos(a), R * q * math.sin(a), max(.02, z_(q) - .01), 1, .004, .004, r, 0, .042)
    o = b.done(coll='fx'); o['prop'] = 1; s.moving.append(o.name)
    def at(f): w, h = k(f); return Matrix.Translation(s.at(HX, HY, STAGE)) @ Matrix.Diagonal((w, w, h, 1)) if h > .01 else None
    move(o, s.n, at); return o


def litter(s, n):
    """Popcorn that has come to rest all over the stage and the floor in front of it."""
    k = kit.Batch('litter'); r = random.Random(12)
    for i in range(n): x, y = r.gauss(13.5, 1.5), r.uniform(25.0, 28.9); q = s.at(x, y, (STAGE if y > 26.52 else 0) + .016); cinema.popcorn(k, q.x, q.y, q.z, 3, .012, .012, r, .01, .017)
    k.done(coll='fx')


# ------------------------------------------------------------------ 8
@shot('cinema', 126, 'night')
def shhh(s):
    """The whole cinema, at once: SHHH! (one seat is empty). He stops, his mouth full. And out of the mountain of popcorn comes one more head: shhh! ... crunch."""
    n = s.n; c1, T = 56, 12; LX, LY = 13.55, 27.75; begin(s, lambda f: 214 + abs((f + 45) % 90 - 45)); o, c, p = kernels(s); k_ = lambda f, i=0: W(f, T - 6 + i, T + i)
    def quiet(b_, f, i=0): q = k_(f, i); return dict(**blend(lap(b_), dict(r=finger(b_), l=lap(b_)['l']), q), spine=(12 * q, 0), head=(-6 * q, 0, 0), emo='angry', vis='U' if q > .6 and f < c1 - 6 else None)
    a, b = brutus(s, lambda b_, f: dict(emo='angry', vis='U' if k_(f) > .6 else None, spine=(6 * k_(f), 0), head=(-4, 0, 0)), busy=lambda f: k_(f), corn=lambda b_, f: finger(b_)); public(s, lambda i, b_, f, ph: quiet(b_, f, i % 3)); PU = c1 + 18; CH = [n - 14]; heap(s, lambda f: (1 + .10 * W(f, PU, PU + 6), 1 - .42 * W(f, PU, PU + 6) + .05 * math.sin((f - PU + 8) * 2.2) * (PU - 8 < f < PU)))
    x, bx = body(s, 'bix', [(0, 'Idle_Loop', .8, 0, 0)], lambda f: dict(x=HX, y=HY, yaw=24, z=STAGE + .13 * W(f, PU, PU + 7), kneel=1 - W(f, PU, PU + 7), air=.05 * math.sin(math.pi * min(1, max(0, (f - PU) / 8)))), lambda b_, f: dict(r=finger(b_), l=lap(b_)['l'], head=(-4, 34 * W(f, PU + 5, PU + 11), 0), emo='angry', vis='U' if PU + 6 < f < PU + 30 else None, blink=0.0), [(PU + 8, n)]); s.touch[x.name] = ('heap', 'fx_'); fx.scatter(s.at(HX, HY, STAGE + .95), PU, n, 'pop', POP, 40, .040, speed=1.4, up=2.8, floor=s.fz + STAGE, seed=77, tag='pop')
    def sl(b_, f):
        z = f > T + 6; mo = ('Head', (-.02, b_.fy - .075, b_.chin + b_.HH * .10)); dn = W(f, PU + 8, PU + 16) * (1 - W(f, CH[0] - 10, CH[0] - 2)); return dict(r=dict(mix=(mo, ('spine_02', (-.02, b_.f - .34, b_.L + b_.TH * .80)), dn), pole=(-1, .2, -.4), thumb=(.5, -.2, .6), hand=(.6, -.3, .5), shape='relax'), l=dict(p=('spine_02', (b_.TW * .5 + .05, b_.f - .30, b_.L + b_.TH * .34)), pole=(1, .5, -.4), thumb=UP, hand=(-.55, -.9, .15), shape='open'), head=(4 + 6 * W(f, PU + 3, PU + 9) * (1 - W(f, PU + 24, PU + 30)), 20 * W(f, c1 + 6, c1 + 10) * (1 - W(f, PU, PU + 5)) - 44 * W(f, PU + 1, PU + 7) * (1 - W(f, PU + 24, PU + 30)), 0), emo='shocked' if f < PU + 22 else 'suspicious' if f < CH[0] - 2 else 'happy', vis='M' if f < CH[0] - 1 else 'E', blink=1.0 if c1 + 5 < f < c1 + 8 else 0.0)
    L, bl = lorde(s, [(0, 'Idle_Loop', .3, 0, 0)], lambda f: dict(x=LX, y=LY, yaw=-2, z=STAGE, stance=.04), sl, lock=[(1, n)], armed=False); s.touch[L.name] = ('cornb', 'corn', 'cornp', 'fx_'); held_corn(s, L, bl, o, c, p, 0, c1); litter(s, 260); crunch(s, L, CH, 1.4)
    lamp(s, (12.6, 26.2, 3.6), (14.0, 21.5, 1.5), 170, 1.6); lamp(s, (12.0, 24.8, 3.9), (13.5, 27.8, 2.2), 150, 1.3)
    cuts(s, [(0, (14.05, 27.25, 2.20), (13.78, 21.6, 1.36), (14.02, 26.65, 2.10), (13.76, 21.6, 1.30), (13.9, 21.8, 1.5), 17), (c1, (12.50, 24.00, 2.25), (12.86, 27.7, 1.98), (12.60, 24.45, 2.28), (12.86, 27.7, 2.02), (13.0, 27.4, 2.2), 19)], 17, 6.0); shake(s, (T, .02, 10), (CH[0], .022, 8)); s.off.update({L.name: lambda f: f < c1, 'brutus': lambda f: f >= c1, x.name: lambda f: f < PU + 4}); [hide(q, (0, True), (c1, False)) for q in [q for q in x.children_recursive if q.type == 'MESH' and not q.get('fx')]]; [hide(q, (0, True), (c1, False)) for q in [bpy.data.objects['litter']] + [q for q in L.children_recursive if q.type == 'MESH' and not q.get('fx')]]


if __name__ == '__main__': epi.main('ep01')
