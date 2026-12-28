"""TOKEN EFFORT, the arcade next to Funland: twelve cabinets with our own games running, a claw machine that works, air hockey, a lit dance floor,
hoops, pinball, Whack-a-Bix, token machine and prize counter, under neon tubes on a carpet that glows. `alive()` keys every moving part of a shot."""
import math, random
import bpy
from .props import *
from .food import *
from .places import bulbs, chase, along
from . import mall as ML
from .art6 import GAMES, COLS
from .kit import put as link, glow, plain, pbr

X0, X1, Y0, Y1, H = 0.32, 13.08, 0.32, 12.62, 3.85
VIEWS = {'street': ((3.6, -10.2, 1.9), (6.7, 0, 3.4), 19, 16 / 9), 'front': ((6.75, 2.0, 2.3), (5.6, 10.0, 1.35), 14, 16 / 9), 'cabs': ((3.1, 8.6, 1.75), (1.6, 3.0, 1.1), 15, 16 / 9), 'hockey': ((12.3, 8.6, 2.2), (8.0, 4.6, 0.85), 15, 16 / 9), 'dance': ((7.05, 9.35, 1.95), (10.75, 11.6, 0.95), 15, 16 / 9),
         'prizes': ((5.0, 7.9, 1.8), (6.2, 11.8, 1.15), 15, 16 / 9), 'claw': ((5.95, 3.0, 1.62), (2.7, 2.1, 1.15), 19, 16 / 9), 'hoops': ((3.9, 7.7, 1.85), (2.05, 11.8, 1.5), 15, 16 / 9), 'games': ((9.3, 1.9, 2.0), (12.9, 5.2, 1.0), 15, 16 / 9), 'duo': ((7.25, 4.1, 1.5), (7.2, 9.0, 1.45), 17, 9 / 16)}
DUO = [('brutus', 'Idle_Talking_Loop', 20, (6.55, 8.55, 0), 10, 'happy', (0, 0)), ('bix', 'Idle_Talking_Loop', 46, (8.0, 7.85, 0), -10, 'scheming', (-0.2, 0.2))]
FILL, EXP, GLOW, OUT = {'day': 1.0, 'night': 0.9}, {'day': 0.55, 'night': 0.35}, 0.7, {'day': 3.0}
SEQ = 3                                                                           # frames of film per frame of a game
NE = dict(npink=0xff3fa4, ncyan=0x35e8ff, nlime=0xb6ff3a, ngold=0xffc02e, nviolet=0x9a5cff, nred=0xff4030)
F2 = np.array([[0, 0, 1.0], [1.0, 0, 0], [0, 1.0, 0]])                              # side outline (y, z) pulled along x


def m_():
    d = ML.m_()
    if 'ncyan' not in d:
        d.setdefault('pinkx', plain('i_pinkx', 0xff8fc0, 0.5)); d.update({k: glow('arc_' + k, c, 7.5, 4.5) for k, c in NE.items()})
        d.update(awall=plain('arc_wall', 0x2c1f5c, 0.75, bump=0.2), awall2=plain('arc_wall2', 0x17143a, 0.6, bump=0.2), ablk=plain('arc_blk', 0x111119, 0.42, coat=0.25, bump=0.1), abez=plain('arc_bez', 0x08080c, 0.25, coat=0.5), ahock=plain('arc_hock', 0xf2f6ff, 0.12, coat=0.7), arail=plain('arc_rail', 0x2a55e0, 0.3, coat=0.5), felt=plain('arc_felt', 0x5a2a8a, 0.9, bump=0.5, bscale=190), ball=plain('arc_ball', 0xe8742a, 0.7, bump=0.8, bscale=120), acryl=pane('arc_acryl', (0.85, 0.92, 1.0), 0.06, 0.03) if 'pane' in globals() else d['glassc'],
                 hskin=plain('arc_skin', 0xd9a27c, 0.6), hhair=plain('arc_hair', 0x3b2417, 0.7, bump=0.4), hood=plain('arc_hood', 0xffa02a, 0.75, bump=0.4), tick=plain('arc_tick', 0xffd23a, 0.7), **{f'tile{k}': glow(f'arc_tile{k}', (0xff3fa4, 0x35e8ff, 0xb6ff3a, 0xffc02e)[k], 2.6, 2.0) for k in range(4)}, **{f'bump{k}': glow(f'arc_bump{k}', (0xff3fa4, 0x35e8ff, 0xffd23a)[k], 4.0, 2.6) for k in range(3)})
    return d


# ------------------------------------------------------------------ things that move
def gamemat(n):
    """Screen of game n: one of sixteen frames of its sheet; the mapping node is stepped by alive()."""
    k = f'arc_game{n}'
    if k in bpy.data.materials: return bpy.data.materials[k]
    m = imgmat(f'arc_g{n}', 1.45, 0.18).copy(); m.name = k; nt = m.node_tree; t = next(q for q in nt.nodes if q.type == 'TEX_IMAGE'); t.interpolation = 'Closest'; mp = nt.nodes.new('ShaderNodeMapping'); mp.name = 'SHEET'; uv = nt.nodes.new('ShaderNodeTexCoord')
    mp.inputs['Scale'].default_value = (0.25, 0.25, 1); nt.links.new(uv.outputs['UV'], mp.inputs[0]); nt.links.new(mp.outputs[0], t.inputs[0]); m['game'] = n; frame_of(m, n * 5); return m


def frame_of(m, i): i %= 16; m.node_tree.nodes['SHEET'].inputs['Location'].default_value = ((i % 4) * 0.25 + 0.0015, (3 - i // 4) * 0.25 + 0.0015, 0)


def dim(name, v):
    """Multiplier on a lamp material, for tiles and bumpers that take turns."""
    m = bpy.data.materials.get(name)
    if not m: return None
    nt = m.node_tree; q = nt.nodes.get('CHASE')
    if q is None: e = nt.nodes['Principled BSDF'].inputs['Emission Strength']; q = nt.nodes.new('ShaderNodeMath'); q.name = 'CHASE'; q.operation = 'MULTIPLY'; nt.links.new(e.links[0].from_socket, q.inputs[0]); nt.links.new(q.outputs[0], e)
    q.inputs[1].default_value = v; return q.inputs[1]


ez = lambda u: (lambda q: q * q * (3 - 2 * q))(min(1.0, max(0.0, u)))
mix = lambda a, b, u: a + (b - a) * u
HX, HY = 0.50, 1.10                                                                 # play field of the hockey table (half sizes for the puck's centre)


def rally(t, T=0.62):
    """Puck and mallets of the air hockey table at t seconds: (px, py), (mallet south x, y), (mallet north x, y)."""
    tri = lambda u: 2 * abs(((u + 0.5) % 1.0) - 0.5) * 2 - 1                        # -1 … 1 … -1, straight between the walls
    k = math.floor(t / T); u = t / T - k; X = lambda q: HX * tri(0.31 * q + 0.13); s = -1 if k % 2 == 0 else 1; px, py = X(t / T), mix(s * HY * 0.72, -s * HY * 0.72, u)
    def mal(side):                                                                 # it waits at the next hit of its side and jabs
        hits = [q for q in range(k - 2, k + 4) if (q % 2 == 0) == (side < 0)]; b = min(q for q in hits if q > t / T - 1e-6); a = b - 2; w = (t / T - a) / 2; x = mix(X(a), X(b), ez(w)); jab = max(0.0, 1 - abs(w - round(w)) * 9); return x, side * (HY * 0.72 + 0.098 + 0.16 * (1 - jab))
    return (px, py), mal(-1), mal(1)


GRAB = (0.0, 1.1, 2.1, 2.5, 3.5, 4.7, 5.0, 5.35)                                     # claw: travel, down, close, up, to the chute, open, dropped


def grab(t, slip=False, goal=(0.12, 0.06), home=(-0.3, -0.27)):
    """Claw machine at t seconds: x, y, height of the hub, opening of the fingers, where the bear is (or None while it lies)."""
    T = GRAB; x = mix(home[0], goal[0], ez(t / T[1])); y = mix(home[1], goal[1], ez(t / T[1])); lo, hi = 1.17, 1.56; z = hi - (hi - lo) * ez((t - T[1]) / (T[2] - T[1])) + (hi - lo) * ez((t - T[3]) / (T[4] - T[3])); a = ez((t - T[4]) / (T[5] - T[4])); x, y = mix(x, home[0], a), mix(y, home[1], a)
    op = 1 - ez((t - T[2]) / (T[3] - T[2])) + ez((t - T[5]) / (T[6] - T[5])); bear = None
    if t >= T[3]:
        bear = (x, y, z - 0.33); off = T[4] + 0.45 if slip else T[5] + 0.12
        if t > off: q = t - off; xo = mix(goal[0], home[0], ez((off - T[4]) / (T[5] - T[4]))); yo = mix(goal[1], home[1], ez((off - T[4]) / (T[5] - T[4]))); bear = (xo, yo, max(0.86 if slip else 0.40, hi - 0.33 - 4.9 * q * q)); op = max(op, ez((t - off + 0.1) / 0.15)) if slip else op
    return x, y, z, op, bear


def claw_to(O, t, slip=False):
    x, y, z, op, bear = grab(t, slip); O['gantry'].location.y = y; O['trolley'].location = (x, y, 0); O['hub'].location = (x, y, z); O['cable'].location = (x, y, 1.70); O['cable'].scale.z = 1.70 - z - 0.02
    for i in range(4): O[f'finger{i}'].rotation_euler = (0, -0.12 + 0.50 * op, math.pi / 2 * i + math.pi / 4)
    if bear: O['bear'].location = bear
    else: O['bear'].location = (0.12, 0.06, 0.84)


def pops(i, t): u = (t * 0.9 + (i * 0.382) % 1.0 * 2.0) % 2.0; return ez(u / 0.14) - ez((u - 0.62) / 0.12)


def shot(i, t, T=2.2):
    """Basketball thrown on lane i: (y, z) along the lane; it goes up, drops through the ring and rolls back down the ramp."""
    u = ((t + 0.9 * i) % T) / T
    if u < 0.40: q = u / 0.40; return mix(0.30, 2.02, q), mix(1.15, 2.06, q) + 1.0 * 4 * q * (1 - q) * 0.55
    if u < 0.56: q = (u - 0.40) / 0.16; return 2.02, mix(2.06, 1.08, q * q)
    q = ez((u - 0.56) / 0.40); return mix(2.02, 0.32, q), ramp(mix(2.02, 0.32, q)) + 0.112


ramp = lambda y: 0.74 + 0.115 * y


def alive(f0, f1, claw=None, slip=False, fps=24):
    """Games, tiles, puck, balls, heads, flippers and running lights over a shot. claw = frame at which somebody presses the button."""
    O = {o['part']: o for o in bpy.data.objects if 'part' in o}; key = lambda o, p, f: o.keyframe_insert(p, frame=f); chase(f0, f1)
    for m in [m for m in bpy.data.materials if 'game' in m]:
        s = m.node_tree.nodes['SHEET'].inputs['Location']
        for f in range(f0, f1 + 1, SEQ): frame_of(m, m['game'] * 5 + (f - f0) // SEQ); s.keyframe_insert('default_value', frame=f)
    for f in range(f0, f1 + 1):
        t = (f - f0) / fps; p, s, n = rally(t + 0.2); O['puck'].location = (*p, 0.862); O['malS'].location = (*s, 0.852); O['malN'].location = (*n, 0.852); [key(O[k], 'location', f) for k in ('puck', 'malS', 'malN')]
        for i in range(5): O[f'mole{i}'].location.z = 0.60 + 0.30 * pops(i, t); key(O[f'mole{i}'], 'location', f)
        for i in range(2): y, z = shot(i, t); o = O[f'shot{i}']; o.location = (0, y, z); o.rotation_euler.x = -t * 7; key(o, 'location', f); key(o, 'rotation_euler', f)
        for i in range(4):
            k = (f - f0) // 10; v = dim(f'arc_tile{i}', 1.25 if (k + i) % 4 in (0, 1) else 0.16); v and v.keyframe_insert('default_value', frame=f)
            if i < 3: v = dim(f'arc_bump{i}', 1.6 if ((f - f0) // 5 + i) % 3 == 0 else 0.35); v and v.keyframe_insert('default_value', frame=f)
            O[f'dance{i}'].hide_render = O[f'dance{i}'].hide_viewport = (f - f0) // 12 % 4 != i; key(O[f'dance{i}'], 'hide_render', f)
        if claw is not None: claw_to(O, max(0.0, (f - claw) / fps), slip); [key(O[k], 'location', f) for k in ('gantry', 'trolley', 'hub', 'cable', 'bear')]; key(O['cable'], 'scale', f); [key(O[f'finger{i}'], 'rotation_euler', f) for i in range(4)]
    A = [i for m in bpy.data.materials if 'game' in m and m.node_tree.animation_data for i in curves(m.node_tree.animation_data.action)]
    for c in A:
        for k in c.keyframe_points: k.interpolation = 'CONSTANT'


def curves(a):
    try: return list(a.fcurves)
    except AttributeError: return [c for l in a.layers for s in l.strips for g in s.channelbags for c in g.fcurves]


def part(P, b, name, parent, loc=(0, 0, 0)):
    """Moving piece in the coordinates of its machine."""
    o = P.put(b); o.parent = parent; o.location = loc; o['part'] = name; o['nest'] = 1; return o


def root(P, name, loc, rz): o = bpy.data.objects.new(f'{P.n}_{name}', None); link(o, P.c); o.location = P.w(loc); o.rotation_euler = (0, 0, math.radians(rz)); o.empty_display_size = 0.1; return o


# ------------------------------------------------------------------ machines
def cabinet(P, n, loc, rz, broken=False):
    """Upright cabinet, 0.74 wide, front towards -y."""
    d = m_(); c = plain(f'arc_c{n}', COLS[n], 0.35, coat=0.4); b = P.B('cab'); b.at(loc, rz); w = 0.37
    side = [(-0.30, 0.0), (0.42, 0.0), (0.42, 1.90), (-0.36, 1.90), (-0.38, 1.62), (-0.18, 1.50), (-0.15, 1.44), (-0.27, 0.98), (-0.47, 0.86), (-0.47, 0.74), (-0.30, 0.66)]
    for s in (-1, 1): b.prism(side, s * w - 0.018, s * w + 0.018, d['ablk'], R=F2, core=(0.34, 1.26))
    for s in (-1, 1):
        for p, q in zip(side[2:], side[3:]): b.bar((s * w, p[0], p[1]), (s * w, q[0], q[1]), 0.021, c, 6)       # coloured edge band
        b.bar((s * w, -0.30, 0.02), (s * w, -0.30, 0.66), 0.021, c, 6)
    W = w - 0.018; Q = lambda p, q, m: b.quad([(-W, *p), (W, *p), (W, *q), (-W, *q)], m)
    Q((-0.27, 0.10), (-0.27, 0.68), d['ablk']); Q((-0.20, 0.0), (-0.20, 0.10), d['abez']); Q((-0.20, 0.10), (-0.27, 0.10), d['abez']); Q((-0.27, 0.68), (-0.45, 0.76), d['ablk']); Q((-0.45, 0.76), (-0.45, 0.855), c); Q((-0.45, 0.855), (-0.25, 0.965), d['ablk']); Q((-0.25, 0.965), (-0.13, 1.45), d['abez']); Q((-0.13, 1.45), (-0.17, 1.505), d['ablk']); Q((-0.17, 1.505), (-0.36, 1.625), d['ablk']); Q((-0.36, 1.625), (-0.345, 1.88), d['ablk']); Q((-0.345, 1.88), (0.41, 1.88), d['ablk']); Q((0.41, 0), (0.41, 1.88), d['ablk'])
    b.box((0, -0.276, 0.40), (0.36, 0.02, 0.46), d['steel'], 0.008); [(b.box((q * 0.085, -0.29, 0.50), (0.09, 0.012, 0.13), d['abez'], 0.004), b.box((q * 0.085, -0.298, 0.52), (0.012, 0.006, 0.045), d['chrome'], 0), b.box((q * 0.085, -0.298, 0.465), (0.05, 0.006, 0.02), d['nred'], 0)) for q in (-1, 1)]; b.box((0, -0.29, 0.29), (0.2, 0.012, 0.1), d['abez'], 0.004)
    T = lambda x, v, h=0.0: (x, -0.45 + 0.2 * v - 0.48 * h, 0.857 + 0.11 * v + 0.875 * h)      # a point on the sloping panel
    if n in (6, 7): b.push(T(0, 0.45, 0.075), R=rotx(-0.95)); b.torus((0, 0, 0), 0.105, 0.016, d['ablk'], 26, 8); b.box((0, 0, 0), (0.19, 0.035, 0.014), d['steel'], 0.004); b.cyl((0, 0, -0.05), 0.02, 0.09, d['ablk'], 10); b.pop(); [b.cyl(T(q * 0.25, 0.5, 0.008), 0.026, 0.02, d['bump%d' % (q > 0)], 14) for q in (-1, 1)]
    else:
        for q in ((-1, 1) if n in (4, 10) else (-1,)): p, t = T(q * 0.2, 0.45), T(q * 0.2 + 0.012, 0.45, 0.095); b.cyl(p, 0.035, 0.012, d['chrome'], 16); b.bar(p, t, 0.008, d['chrome'], 7); b.ball(t, 0.026, c if n != 4 else d['red'], 14, 9)
        for q in range(2 if n in (4, 10) else 6): u = 0.02 + 0.095 * (q % 3); b.cyl(T(u - (0.05 if n in (4, 10) else 0), 0.28 + 0.40 * (q // 3), 0.008), 0.026, 0.02, d[('red', 'yellow', 'blue', 'green', 'whiteP', 'pinkx')[q]], 14)
    [b.cyl((q * 0.12, -0.462, 0.81), 0.017, 0.016, d['bump2'], 12, 'y') for q in (-1, 1)]
    for i in range(9): b.box((-0.24 + 0.06 * i, -0.27, 1.572), (0.03, 0.008, 0.05), d['abez'], 0, R=rotx(0.55))
    P.put(b); L = tf(loc, rz); o = P.pic(f'arc_g{n}', L(0, -0.199, 1.208), 0.6, 0.45, rz, rx=76.0); o.data.materials[0] = gamemat(n); o.name = f'{P.n}_screen{n}'; P.pic(f'arc_m{n}', L(0, -0.358, 1.752), 0.69, 0.2, rz, glow_=1.7, rx=93.4)
    for s in (-1, 1): P.pic(f'arc_s{n}', L(s * (w + 0.0205), 0.1, 0.95), 0.60, 1.35, rz + 90 * s, rough=0.4)
    P.light('AREA', L(0, -0.42, 1.25), 5, COLS[n], 0.45, aim=L(0, -1.4, 0.9)); P.snap('stand', L(0, -0.98, 0), rz + 180, note='game ' + GAMES[n].lower()); P.snap('hand', L(-0.2, -0.40, 0.95), rz + 180, 0.95, note='stick ' + GAMES[n].lower())
    if broken: P.pic('arc_ooo', L(0.03, -0.262, 1.27), 0.36, 0.257, rz + 0, rx=76)


def claws(P, loc, rz, rnd):
    """Claw machine with everything that moves on its own: gantry, trolley, cable, hub, four fingers and the bear that is wanted."""
    d = m_(); R = root(P, 'clawroot', loc, rz); L = tf(loc, rz); b = P.B('claw'); b.at(loc, rz); w, pk = 1.06, plain('arc_clawp', 0xff3fa4, 0.32, coat=0.5); e = w / 2 - 0.03
    b.bz(-e, e, -e, e, 0.0, 0.08, d['ablk'], 0); b.box((0, 0, 0.44), (w, w, 0.72), pk, 0.025); b.box((0, 0, 1.93), (w, w, 0.34), pk, 0.025); [b.box((sx * (e - 0.0), sy * (e - 0.0), 1.29), (0.05, 0.05, 0.96), d['chrome'], 0.008) for sx in (-1, 1) for sy in (-1, 1)]; b.bz(-e, e, -e, e, 0.80, 0.83, d['felt'], 0)
    [b.quad([(*p, 0.83), (*q, 0.83), (*q, 1.77), (*p, 1.77)], d['acryl']) for p, q in (((-e, -e), (e, -e)), ((e, -e), (e, e)), ((-e, e), (-e, -e)), ((e, e), (-e, e)))]
    b.bz(-e, -0.10, -0.09, -0.08, 0.83, 1.02, d['acryl'], 0); b.bz(-0.11, -0.10, -e, -0.08, 0.83, 1.02, d['acryl'], 0); b.bz(-e + 0.02, -0.12, -e + 0.02, -0.1, 0.831, 0.834, d['abez'], 0)          # chute
    b.box((-0.28, -w / 2 - 0.004, 0.40), (0.38, 0.02, 0.34), d['ablk'], 0.012); b.box((-0.28, -w / 2 - 0.016, 0.40), (0.31, 0.012, 0.27), d['acryl'], 0); b.box((0.03, -w / 2 - 0.10, 0.74), (0.58, 0.22, 0.05), d['ablk'], 0.012, R=rotx(0.12)); [b.box((q, -w / 2 - 0.05, 0.67), (0.05, 0.12, 0.12), pk, 0.01) for q in (-0.08, 0.14)]
    b.bar((-0.12, -w / 2 - 0.11, 0.76), (-0.12, -w / 2 - 0.11, 0.88), 0.009, d['chrome'], 8); b.ball((-0.12, -w / 2 - 0.11, 0.90), 0.032, d['red'], 14, 9); b.cyl((0.18, -w / 2 - 0.11, 0.775), 0.045, 0.03, d['bump2'], 20); b.box((0.36, -w / 2 - 0.012, 0.50), (0.16, 0.02, 0.24), d['steel'], 0.008); b.box((0.36, -w / 2 - 0.024, 0.54), (0.012, 0.006, 0.05), d['abez'], 0)
    [b.bar((s * (e - 0.05), -e, 1.735), (s * (e - 0.05), e, 1.735), 0.012, d['chrome'], 8) for s in (-1, 1)]; pts = along((-e, -w / 2 - 0.004, 1.79), (e, -w / 2 - 0.004, 1.79), 0.085) + along((-e, -w / 2 - 0.004, 2.07), (e, -w / 2 - 0.004, 2.07), 0.085); bulbs(b, pts, glow('mq_bulb', 0xffd28a, 13, 2.2, body=(1, 0.95, 0.85)), 0.018)
    fur = [plain(f'arc_fur{i}', c, 0.95, bump=0.8, bscale=70) for i, c in enumerate((0xff70b0, 0x5ac8ff, 0xb6e84a, 0xffc72e, 0xb98cff, 0xff8a4a))]; k = 0
    for i in range(200):
        x, y = rnd.uniform(-0.36, 0.38), rnd.uniform(-0.36, 0.38)
        if (x < 0.02 and y < 0.04) or math.hypot(x - 0.12, y - 0.06) < 0.19 or any(math.hypot(x - q[0], y - q[1]) < 0.135 for q in P.__dict__.setdefault('_cl', [])): continue
        P._cl.append((x, y)); q = P.B('plush'); ML.teddy(q, 0, 0, 0, rnd.uniform(0, 360), rnd.uniform(0.40, 0.50), fur[k % 6]); part(P, q, f'plush{k}', R, (x, y, 0.80 - rnd.uniform(0, 0.04))); k += 1
    for o in (P.put(b), P.pic('arc_claw', L(0, -w / 2 - 0.004, 1.93), 0.8, 0.2285, rz, glow_=1.5), P.light('AREA', L(0, 0, 1.75), 16, 0xfff0ff, 0.6, aim=L(0, 0, 0.8))): o['rides'] = 'clawroot'          # what goes along when somebody lifts the machine
    O = {}
    q = P.B('gantry'); q.bar((-e + 0.05, 0, 1.735), (e - 0.05, 0, 1.735), 0.014, d['chrome'], 8); [q.box((s * (e - 0.05), 0, 1.735), (0.05, 0.09, 0.05), d['ablk'], 0.006) for s in (-1, 1)]; O['gantry'] = part(P, q, 'gantry', R); q = P.B('trolley'); q.box((0, 0, 1.725), (0.12, 0.11, 0.06), d['steel'], 0.01); O['trolley'] = part(P, q, 'trolley', R)
    q = P.B('cable'); q.cyl((0, 0, -0.5), 0.006, 1.0, d['ablk'], 7); O['cable'] = part(P, q, 'cable', R); q = P.B('hub'); q.cyl((0, 0, -0.02), 0.05, 0.07, d['chrome'], 18); q.cyl((0, 0, -0.07), 0.035, 0.05, d['red'], 16); O['hub'] = part(P, q, 'hub', R)
    for i in range(4): q = P.B('finger'); q.pipe([(0.03, 0, -0.05), (0.13, 0, -0.10), (0.155, 0, -0.20), (0.11, 0, -0.29), (0.07, 0, -0.31)], 0.009, d['chrome'], 7); q.ball((0.13, 0, -0.10), 0.015, d['chrome'], 8, 6); O[f'finger{i}'] = part(P, q, f'finger{i}', O['hub'])
    q = P.B('bear'); ML.teddy(q, 0, 0, 0, 0, 0.52, fur[3]); O['bear'] = part(P, q, 'bear', R); claw_to(O, 0.0); P.snap('stand', L(0.05, -1.25, 0), rz + 180, note='claw machine'); P.snap('hand', L(-0.12, -w / 2 - 0.11, 0.90), rz + 180, 0.90, note='claw stick')


def hockey(P, loc, rz):
    d = m_(); R = root(P, 'hockeyroot', loc, rz); L = tf(loc, rz); b = P.B('hockey'); b.at(loc, rz); w, l = 0.66, 1.30
    b.bz(-w + 0.12, w - 0.12, -l + 0.25, l - 0.25, 0.16, 0.62, d['ablk'], 0.03); [b.box((sx * 0.42, sy * 0.95, 0.08), (0.16, 0.16, 0.16), d['ablk'], 0.02) for sx in (-1, 1) for sy in (-1, 1)]; b.bz(-w - 0.03, w + 0.03, -l - 0.03, l + 0.03, 0.62, 0.80, d['arail'], 0.03); b.bz(-w + 0.05, w - 0.05, -l + 0.05, l - 0.05, 0.80, 0.84, d['ahock'], 0)
    [b.bz(*sorted((s * (w - 0.05), s * (w + 0.03))), -l - 0.03, l + 0.03, 0.80, 0.90, d['arail'], 0.016) for s in (-1, 1)]; [(b.bz(*sorted((q * 0.2, q * (w - 0.05))), *sorted((s * (l - 0.05), s * (l + 0.03))), 0.80, 0.90, d['arail'], 0.012), b.bz(-0.2, 0.2, *sorted((s * (l - 0.05), s * (l + 0.03))), 0.80, 0.842, d['abez'], 0)) for s in (-1, 1) for q in (-1, 1)]
    [b.bz(s * (w + 0.031) - 0.004, s * (w + 0.031) + 0.004, -l + 0.1, l - 0.1, 0.70, 0.725, d[('npink', 'ncyan')[s > 0]], 0) for s in (-1, 1)]; z = 0.8405; b.bz(-w + 0.06, w - 0.06, -0.012, 0.012, z, z + 0.0008, d['red'], 0); b.lathe((0, 0, z), [(0.215, 0), (0.215, 0.001), (0.19, 0.001), (0.19, 0)], d['blue'], 40, caps=False); [b.lathe((0, s * (l - 0.06), z), [(0.325, 0), (0.325, 0.001), (0.30, 0.001), (0.30, 0)], d['red'], 24, caps=False, a0=math.pi * (0 if s < 0 else 1), a1=math.pi * (1 if s < 0 else 2)) for s in (-1, 1)]
    for i in range(12):
        for j in range(26): b.cyl((-0.55 + 0.1 * i, -1.2 + 0.096 * j, z - 0.0003), 0.004, 0.001, d['greyp'], 6)
    [b.bar((s * (w + 0.0), 0, 0.88), (s * (w + 0.0), 0, 2.02), 0.026, d['chrome'], 12) for s in (-1, 1)]; b.box((0, 0, 2.02), (1.42, 0.16, 0.30), d['ablk'], 0.03); [b.bz(-0.69, 0.69, s * 0.083 - 0.003, s * 0.083 + 0.003, 2.145, 2.16, d['ncyan'], 0) for s in (-1, 1)]; P.put(b)
    [(P.text(t, L(x * s, -0.084 * s, 2.02), 0.2, d[m], rz + (0 if s > 0 else 180), extrude=0.003), ) for s in (1, -1) for t, x, m in (('6', -0.45, 'nred'), ('AIR-ISH', 0, 'whiteP'), ('5', 0.45, 'nlime'))]; P.light('AREA', L(0, 0, 1.84), 42, 0xf2f6ff, 1.2, aim=L(0, 0, 0.8))
    q = P.B('puck'); q.cyl((0, 0, 0), 0.05, 0.022, d['nred'], 26); part(P, q, 'puck', R)
    for k, m in (('malS', 'pinkx'), ('malN', 'yellow')): q = P.B('mallet'); q.smooth_lathe((0, 0, 0), [(0.0005, -0.01), (0.072, -0.01), (0.075, 0.012), (0.06, 0.028), (0.03, 0.03), (0.024, 0.06), (0.03, 0.085), (0.018, 0.098), (0.0005, 0.10)], d[m], 24); part(P, q, k, R)
    p, s_, n = rally(0.2); O = {o['part']: o for o in R.children}; O['puck'].location = (*p, 0.862); O['malS'].location = (*s_, 0.852); O['malN'].location = (*n, 0.852); [P.snap('stand', L(0, s * (l + 0.62), 0), rz + (180 if s < 0 else 0), note='air hockey end') for s in (-1, 1)]; [P.snap('hand', L(0, s * 1.05, 0.93), rz + (180 if s < 0 else 0), 0.93, note='mallet') for s in (-1, 1)]


def hoops(P, loc, i):
    d = m_(); R = root(P, f'hoop{i}', loc, 0); L = tf(loc, 0); b = P.B('hoop'); b.at(loc); w, l = 0.46, 2.45; c = d[('nred', 'ngold')[i]]
    for s in (-1, 1): b.prism([(0.0, 0.0), (l, 0.0), (l, 1.5), (1.9, 1.5), (0.5, 0.95), (0.0, 0.95)], s * w - 0.02, s * w + 0.02, d['ablk'], R=F2); [b.bar((s * w, p[0], p[1]), (s * w, q[0], q[1]), 0.022, d['ball'], 6) for p, q in (((0, 0.95), (0.5, 0.95)), ((0.5, 0.95), (1.9, 1.5)), ((1.9, 1.5), (l, 1.5)))]; [b.bar((s * w, y, z), (s * w, y, 2.85), 0.016, d['steel'], 8) for y, z in ((0.5, 0.95), (l - 0.04, 1.5))]; b.bar((s * w, 0.5, 2.85), (s * w, l - 0.04, 2.85), 0.016, d['steel'], 8)
    b.bz(-w, w, 0.0, 0.05, 0.0, 0.93, d['ablk'], 0.01); b.quad([(-w, 0.05, ramp(0.05)), (w, 0.05, ramp(0.05)), (w, l, ramp(l)), (-w, l, ramp(l))], d['felt']); b.box((0, -0.006, 0.55), (0.3, 0.02, 0.36), d['steel'], 0.008)
    for s in (-1, 1):                                                              # safety net on the sides
        for q in range(12): y = 0.62 + 0.16 * q; b.bar((s * w, y, 1.02 + 0.39 * (y - 0.6) if y < 1.9 else 1.5), (s * w, y, 2.84), 0.0035, d['whiteP'], 4)
        for q in range(8): z = 1.55 + 0.17 * q; b.bar((s * w, 0.5, z), (s * w, l - 0.04, z), 0.0035, d['whiteP'], 4)
    b.box((0, l - 0.12, 2.12), (0.84, 0.04, 0.62), d['whiteP'], 0.01); [b.box((0, l - 0.143, 2.06 + q), (0.34, 0.006, 0.02), d['red'], 0) for q in (-0.13, 0.13)]; [b.box((q, l - 0.143, 2.06), (0.02, 0.006, 0.28), d['red'], 0) for q in (-0.16, 0.16)]; b.push((0, 2.02, 1.93), R=np.eye(3)); b.torus((0, 0, 0), 0.19, 0.013, d['ball'], 30, 8); b.pop(); b.box((0, l - 0.19, 1.92), (0.12, 0.12, 0.05), d['ball'], 0.008)
    for q in range(12): a0, a1 = 2 * math.pi * q / 12, 2 * math.pi * (q + 0.5) / 12; P0 = [(0.19 - 0.075 * j / 4, a0 + (a1 - a0) * j, 1.93 - 0.075 * j) for j in range(5)]; [b.pipe([(r * math.cos(a * s + (0 if s > 0 else 2 * a0)), 2.02 + r * math.sin(a * s + (0 if s > 0 else 2 * a0)), z) for r, a, z in P0], 0.0045, d['whiteP'], 4) for s in (-1, 1)]
    b.box((0, l - 0.1, 2.72), (0.94, 0.12, 0.34), d['ablk'], 0.02); b.bz(-0.47, 0.47, 0.49, 0.51, 2.835, 2.865, c, 0)
    for x, y in ((-0.29, 0.17), (0.02, 0.17), (0.3, 0.18), (-0.14, 0.40)): b.ball((x, y, ramp(y) + 0.112), 0.108, d['ball'], 20, 12); [b.torus((x, y, ramp(y) + 0.112), 0.1085, 0.003, d['ablk'], 24, 4)]
    P.put(b); P.pic('arc_hoop', L(0, l - 0.163, 2.72), 0.9, 0.281, 0, glow_=1.5); P.text(('014', '108')[i], L(0, l - 0.146, 2.34), 0.15, c, 0, extrude=0.002); P.light('AREA', L(0, 1.2, 2.8), 14, 0xffe2c0, 0.8, aim=L(0, 1.6, 0.9))
    q = P.B('shotball'); q.ball((0, 0, 0), 0.108, d['ball'], 20, 12); q.torus((0, 0, 0), 0.1085, 0.003, d['ablk'], 24, 4); o = part(P, q, f'shot{i}', R); y, z = shot(i, 0.55); o.location = (0, y, z); P.snap('stand', L(0, -0.62, 0), 180, note='hoops'); P.snap('pick', L(0.02, 0.17, 0.95), 180, 0.95, note='basketball')


def pinball(P, loc, rz, i):
    d = m_(); b = P.B('pinball'); b.at(loc, rz); w, l = 0.36, 0.68; c = plain(f'arc_pin{i}', (0xd8322a, 0x1f7ad8)[i], 0.3, coat=0.5); [b.bar((sx * (w - 0.05), sy * (l - 0.1), 0.0), (sx * (w - 0.05), sy * (l - 0.1), 0.62), 0.024, d['chrome'], 10) for sx in (-1, 1) for sy in (-1, 1)]
    Z = lambda y: 0.86 + 0.13 * (y + l) / (2 * l)                                    # glass height at y
    for s in (-1, 1): b.prism([(-l, 0.58), (l, 0.62), (l, Z(l)), (-l, Z(-l))], s * w - 0.02, s * w + 0.02, c, R=F2)
    b.bz(-w, w, -l - 0.015, -l + 0.015, 0.58, 0.87, c, 0.01); b.bz(-w, w, l - 0.02, l + 0.02, 0.6, 1.0, c, 0.01); b.quad([(-w, -l, 0.60), (w, -l, 0.60), (w, l, 0.64), (-w, l, 0.64)][::-1], d['ablk']); [b.bar((s * w, -l, Z(-l) + 0.008), (s * w, l, Z(l) + 0.008), 0.014, d['chrome'], 8) for s in (-1, 1)]; b.bar((-w, -l, Z(-l) + 0.006), (w, -l, Z(-l) + 0.006), 0.02, d['chrome'], 10)
    b.quad([(-w, -l, Z(-l)), (w, -l, Z(-l)), (w, l, Z(l)), (-w, l, Z(l))], d['acryl']); F = lambda x, y, h=0: (x, y, Z(y) - 0.085 + h)
    for k, (x, y) in enumerate(((-0.12, 0.30), (0.12, 0.30), (0, 0.10))): b.cyl(F(x, y, 0.02), 0.05, 0.04, d['whiteP'], 20); b.cyl(F(x, y, 0.045), 0.06, 0.014, d[f'bump{k}'], 22)
    [b.box(F(s * 0.105, -0.50, 0.012), (0.13, 0.026, 0.024), d['yellow'], 0.008, rz=-s * -24) for s in (-1, 1)]; [b.box(F(s * 0.24, -0.40, 0.012), (0.2, 0.02, 0.024), d['red'], 0.006, rz=s * 38) for s in (-1, 1)]; b.ball(F(0.05, -0.18, 0.016), 0.016, d['chrome'], 12, 8); b.pipe([F(0.29, -0.3, 0.02), F(0.29, 0.45, 0.06), F(0.2, 0.58, 0.07), F(0, 0.62, 0.07), F(-0.24, 0.55, 0.06), F(-0.28, 0.2, 0.03)], 0.006, d['chrome'], 6); b.cyl((0.28, -l - 0.05, 0.76), 0.016, 0.07, d['chrome'], 12, 'y'); [b.cyl((s * (w + 0.024), -l + 0.09, 0.80), 0.016, 0.014, d['yellow'], 12, 'x') for s in (-1, 1)]
    b.box((0, l - 0.05, 1.33), (0.74, 0.16, 0.68), c, 0.02); P.put(b); L = tf(loc, rz); P.pic('arc_pin', L(0, l - 0.134, 1.33), 0.62, 0.62, rz, glow_=1.4); a, h = L(0, 0, (Z(-l) + Z(l)) / 2 - 0.086), 2 * l; P.pic('arc_field', a, 2 * w - 0.05, 2 * l - 0.04, rz, rx=math.degrees(math.atan2(0.13, 2 * l)), glow_=0.5); P.snap('stand', L(0, -l - 0.55, 0), rz + 180, note='pinball')


def moles(P, loc, rz):
    """Whack-a-Bix: five little Bixes that pop up, two soft hammers on cords."""
    d = m_(); R = root(P, 'moleroot', loc, rz); L = tf(loc, rz); b = P.B('moles'); b.at(loc, rz); w = 0.62; or_ = plain('arc_orange', 0xffa02a, 0.35, coat=0.4); H5 = ((-0.36, -0.18), (0, -0.18), (0.36, -0.18), (-0.18, 0.12), (0.18, 0.12))
    b.bz(-w, w, -0.42, 0.42, 0.0, 0.70, or_, 0.03); b.bz(-w - 0.02, w + 0.02, -0.44, 0.44, 0.70, 0.73, d['ablk'], 0.01); [b.lathe((x, y, 0.731), [(0.125, 0), (0.125, 0.016), (0.10, 0.016), (0.10, 0)], d['yellow'], 26, caps=False) for x, y in H5]; [b.cyl((x, y, 0.7312), 0.10, 0.0012, d['abez'], 24) for x, y in H5]; b.bz(-w, w, 0.34, 0.42, 0.73, 1.75, or_, 0.02); b.bz(-w - 0.02, w + 0.02, 0.10, 0.44, 1.72, 1.78, d['ablk'], 0.012); bulbs(b, along((-w + 0.05, 0.33, 1.68), (w - 0.05, 0.33, 1.68), 0.1), glow('mq_bulb', 0xffd28a, 13, 2.2, body=(1, 0.95, 0.85)), 0.022)
    for s in (-1, 1): X = s * 0.40; b.push((X, -0.50, 0.62), 0); b.box((0, 0, 0), (0.12, 0.06, 0.05), d['steel'], 0.008); b.pop(); b.bar((X, -0.52, 0.36), (X, -0.52, 0.72), 0.014, d['wood'], 8); b.cyl((X, -0.52, 0.75), 0.05, 0.15, d['red'], 18, 'x'); b.pipe([(X, -0.52, 0.36), (X + 0.03, -0.5, 0.22), (X, -0.46, 0.18), (X - 0.02, -0.425, 0.24)], 0.006, d['ablk'], 6)
    P.put(b); P.pic('arc_mole', L(0, 0.334, 1.38), 1.14, 0.38, rz, glow_=1.3); P.text('00', L(0.0, 0.336, 1.03), 0.18, d['nred'], rz, extrude=0.002)
    for i, (x, y) in enumerate(H5):
        q = P.B('mole'); q.box((0, 0, 0), (0.115, 0.105, 0.12), d['hskin'], 0.02); q.box((0, 0.01, 0.065), (0.13, 0.12, 0.05), d['hhair'], 0.014); q.box((0, 0.05, 0.02), (0.13, 0.03, 0.10), d['hhair'], 0.01); [(q.box((s * 0.028, -0.054, 0.012), (0.03, 0.004, 0.036), d['whiteP'], 0.001), q.box((s * 0.026, -0.0565, 0.008), (0.014, 0.004, 0.02), d['abez'], 0), q.box((s * 0.029, -0.055, 0.04), (0.036, 0.005, 0.008), d['hhair'], 0, R=roty(-s * 0.35))) for s in (-1, 1)]; q.box((0, -0.054, -0.028), (0.045, 0.004, 0.012), d['abez'], 0); q.box((0, 0, -0.10), (0.13, 0.12, 0.09), d['hood'], 0.02); o = part(P, q, f'mole{i}', R, (x, y, 0.60 + 0.30 * (i in (0, 4, 2))))
    P.snap('stand', L(0, -1.1, 0), rz + 180, note='whack-a-bix'); P.snap('pick', L(0.4, -0.52, 0.72), rz + 180, 0.72, note='soft hammer')


def dancefloor(P, x0, y0, nx=5, ny=4, s=0.56):
    d = m_(); b = P.B('dance'); x1, y1 = x0 + nx * s, y0 + ny * s; b.bz(x0 - 0.08, x1 + 0.08, y0 - 0.08, y1 + 0.02, 0.0, 0.10, d['ablk'], 0.012); b.bz(x0 - 0.086, x1 + 0.086, y0 - 0.086, y0 - 0.08, 0.04, 0.06, d['npink'], 0)
    for i in range(nx):
        for j in range(ny): b.box((x0 + s * (i + 0.5), y0 + s * (j + 0.5), 0.104), (s - 0.035, s - 0.035, 0.014), d['tile%d' % ((i + j) % 4)], 0.006)
    b.bar((x0 + 0.02, y1 - 0.06, 0.1), (x0 + 0.02, y1 - 0.06, 1.0), 0.02, d['chrome'], 10); b.bar((x1 - 0.02, y1 - 0.06, 0.1), (x1 - 0.02, y1 - 0.06, 1.0), 0.02, d['chrome'], 10); b.bar((x0 + 0.02, y1 - 0.06, 1.0), (x1 - 0.02, y1 - 0.06, 1.0), 0.02, d['chrome'], 10)
    cx = (x0 + x1) / 2; b.box((cx, Y1 - 0.10, 1.95), (2.1, 0.2, 1.22), d['ablk'], 0.03); [(b.box((cx + q * 1.30, Y1 - 0.2, 0.75), (0.42, 0.36, 1.5), d['ablk'], 0.02), [(b.cyl((cx + q * 1.30, Y1 - 0.385, z), 0.15, 0.012, d['abez'], 26, 'y'), b.lathe((0, 0, 0), [(0.0005, 0)], d['abez'], 3) if False else b.cyl((cx + q * 1.30, Y1 - 0.395, z), 0.06, 0.012, d['steel'], 20, 'y')) for z in (0.42, 1.02)]) for q in (-1, 1)]; [b.bz(cx + q * 1.52 - 0.01, cx + q * 1.52 + 0.01, Y1 - 0.39, Y1 - 0.37, 0.1, 1.45, d[('ncyan', 'npink')[q > 0]], 0) for q in (-1, 1)]; P.put(b)
    for k in range(4): o = P.pic(f'arc_dance{k}', (cx, Y1 - 0.204 - 0.0004 * k, 1.95), 1.96, 1.1, 0, glow_=1.5); o['part'] = f'dance{k}'; o.hide_render = o.hide_viewport = k > 0
    P.text('KNEES NOT INCLUDED', (cx, Y1 - 0.02, 2.72), 0.14, d['ncyan'], 0, extrude=0.004); P.snap('stand', (x0 + 1.5 * s, y0 + 1.5 * s, 0.111), 180, note='dance floor'); P.snap('stand', (x0 + 3.5 * s, y0 + 1.5 * s, 0.111), 180, note='dance floor')
    P.light('SPOT', (x0 - 0.2, y0 - 0.3, 3.5), 130, 0xff5ac0, 0.1, aim=(cx, y0 + 1.1, 0.2), spot=55); P.light('SPOT', (x1 + 0.1, y0 - 0.3, 3.5), 130, 0x4ad8ff, 0.1, aim=(cx, y0 + 1.1, 0.2), spot=55)
    b = P.B('mirrorball'); r = 0.22; [b.box((cx + r * math.cos(a) * math.cos(e), y0 + 1.1 + r * math.sin(a) * math.cos(e), 3.2 + r * math.sin(e)), (0.045, 0.045, 0.012), d['chrome'], 0, R=rotz(a) @ roty(math.pi / 2 - e)) for e in np.linspace(-1.4, 1.4, 14) for a in np.linspace(0, 2 * math.pi, max(4, int(29 * math.cos(e))), endpoint=False)]; b.ball((cx, y0 + 1.1, 3.2), r - 0.008, d['steel'], 20, 12); b.bar((cx, y0 + 1.1, 3.4), (cx, y0 + 1.1, H), 0.01, d['ablk'], 6); P.put(b)


def tokens(P, loc, rz):
    d = m_(); b = P.B('token'); b.at(loc, rz); g = plain('arc_tok', 0x1f55c8, 0.35, coat=0.4); b.box((0, 0, 0.9), (0.76, 0.56, 1.8), g, 0.03); b.box((0, -0.282, 1.02), (0.62, 0.02, 0.36), d['steel'], 0.01); b.box((-0.17, -0.296, 1.08), (0.16, 0.012, 0.05), d['abez'], 0.004); b.box((-0.17, -0.302, 1.045), (0.18, 0.012, 0.012), d['nlime'], 0); b.cyl((0.15, -0.30, 1.06), 0.04, 0.03, d['bump2'], 20, 'y'); b.box((0, -0.30, 0.60), (0.36, 0.06, 0.16), d['abez'], 0.012); b.box((0, -0.34, 0.545), (0.38, 0.14, 0.03), d['steel'], 0.008)
    r_ = random.Random(5); [b.cyl((r_.uniform(-0.14, 0.14), -0.35 + r_.uniform(-0.03, 0.03), 0.566 + 0.005 * i), 0.019, 0.005, d['gold2'], 12) for i in range(12)]; [b.cyl((r_.uniform(-0.3, 0.3), -0.5 - r_.uniform(0, 0.2), 0.004), 0.019, 0.005, d['gold2'], 12) for i in range(3)]; bulbs(b, along((-0.33, -0.284, 1.76), (0.33, -0.284, 1.76), 0.08), glow('mq_bulb', 0xffd28a, 13, 2.2, body=(1, 0.95, 0.85)), 0.018); P.put(b)
    L = tf(loc, rz); P.pic('arc_token', L(0, -0.283, 1.49), 0.62, 0.434, rz, glow_=1.3); P.snap('stand', L(0, -1.1, 0), rz + 180, note='token machine'); P.snap('pick', L(0, -0.35, 0.60), rz + 180, 0.6, note='tokens')


def counter(P, x0, x1, y, rnd):
    """Prize counter: glass case with the small prizes, shelves of bears behind, the bear nobody can afford."""
    d = m_(); b = P.B('prizecase'); b.bz(x0, x1, y, y + 0.62, 0.0, 0.10, d['abez'], 0); b.bz(x0, x1, y + 0.02, y + 0.60, 0.10, 0.34, plain('arc_pcase', 0x7a2fd0, 0.35, coat=0.4), 0.01); b.bz(x0, x1, y + 0.004, y + 0.016, 0.31, 0.335, d['npink'], 0); b.bz(x0 - 0.02, x1 + 0.02, y - 0.02, y + 0.64, 0.95, 0.99, d['abez'], 0.008); b.quad([(x0, y + 0.02, 0.34), (x1, y + 0.02, 0.34), (x1, y + 0.02, 0.95), (x0, y + 0.02, 0.95)], d['acryl'])
    [b.box((x, y + 0.03, 0.645), (0.03, 0.03, 0.62), d['chrome'], 0.004) for x in (x0 + 0.015, (x0 + x1) / 2, x1 - 0.015)]; b.bz(x0 + 0.03, x1 - 0.03, y + 0.04, y + 0.50, 0.64, 0.652, d['acryl'], 0); b.bz(x0, x1, y + 0.55, y + 0.58, 0.34, 0.95, d['awall2'], 0); C = ('red', 'yellow', 'blue', 'green', 'pinkx', 'whiteP', 'teal', 'mustard')
    n = int((x1 - x0 - 0.2) / 0.115)
    for i in range(n):
        for j in range(3):
            for z in (0.342, 0.654):
                x, yy, m, k = x0 + 0.12 + 0.115 * i, y + 0.12 + 0.14 * j, d[C[(i * 3 + j + int(z * 10)) % 8]], (i // 4 + (z > 0.5) * 3) % 6
                if k == 0: b.box((x, yy, z + 0.014), (0.07, 0.035, 0.028), m, 0.006); b.box((x + 0.022, yy, z + 0.0145), (0.026, 0.037, 0.03), d['whiteP'], 0.006)
                elif k == 1: b.ball((x, yy, z + 0.032), 0.032, m, 12, 8)
                elif k == 2: b.bar((x - 0.04, yy, z + 0.007), (x + 0.04, yy, z + 0.007), 0.007, m, 6)
                elif k == 3: b.ball((x, yy, z + 0.028), 0.028, d['yellow'], 10, 7); b.ball((x, yy - 0.012, z + 0.066), 0.02, d['yellow'], 10, 7); b.box((x, yy - 0.036, z + 0.062), (0.016, 0.014, 0.007), d['ball'], 0.002)
                elif k == 4: b.cyl((x, yy, z + 0.018), 0.036, 0.036, m, 16); b.cyl((x, yy, z + 0.037), 0.03, 0.003, d['whiteP'], 16)
                else: b.torus((x, yy, z + 0.008), 0.024, 0.007, m, 16, 6); b.ball((x, yy - 0.026, z + 0.012), 0.012, d['chrome'], 8, 6)
    P.put(b); register(P, (x1 - 0.62, y + 0.12, 0.99), 180); P.light('AREA', ((x0 + x1) / 2, y + 0.12, 0.93), 16, 0xfff0ff, 1.6, aim=((x0 + x1) / 2, y + 0.3, 0.3))
    b = P.B('ticketbits'); z = 0.99
    for i in range(16): b.box((x0 + 0.42 + 0.062 * i, y + 0.16 + 0.03 * math.sin(i * 0.9), z + 0.004 + 0.006 * abs(math.sin(i * 0.9))), (0.06, 0.05, 0.002), d['tick'], 0, rz=10 * math.cos(i * 0.9))
    b.box((x0 + 0.35, y + 0.40, z + 0.16), (0.34, 0.3, 0.32), d['red'], 0.02); b.box((x0 + 0.35, y + 0.245, z + 0.10), (0.2, 0.02, 0.04), d['abez'], 0.004); b.box((x0 + 0.35, y + 0.246, z + 0.23), (0.24, 0.012, 0.09), d['nlime'], 0.004); P.put(b); P.text('TICKET MUNCHER', (x0 + 0.35, y + 0.238, z + 0.225), 0.032, d['abez'], 0, extrude=0.001)
    b = P.B('prizeshelf'); fur = [plain(f'arc_fur{i}', 0, 1) for i in range(6)]; yb = Y1
    for k, z in enumerate((0.95, 1.52, 2.09)):
        b.bz(x0, x1 + 0.0, yb - 0.36, yb, z - 0.035, z, d['awall'], 0.006); b.bz(x0, x1, yb - 0.366, yb - 0.36, z - 0.03, z - 0.008, d[('ncyan', 'npink', 'nlime')[k]], 0)
        for i in range(9):
            x = x0 + 0.26 + (x1 - x0 - 0.5) / 8 * i
            if (i + k) % 4 == 3: b.ball((x, yb - 0.18, z + 0.15), 0.15, d[('red', 'yellow', 'blue')[(i + k) % 3]], 20, 12); b.torus((x, yb - 0.18, z + 0.15), 0.151, 0.008, d['whiteP'], 26, 5)
            elif (i + k) % 7 == 5: b.lathe((x, yb - 0.18, z), [(0.0005, 0), (0.07, 0), (0.045, 0.1), (0.055, 0.12), (0.06, 0.2), (0.03, 0.38), (0.036, 0.40), (0.0005, 0.42)], d[('npink', 'nlime')[k % 2]], 18, caps=False); b.lathe((x, yb - 0.18, z), [(0.075, 0), (0.05, 0.11)], d['steel'], 18, caps=False)
            else: ML.teddy(b, x, yb - 0.18, z, (i * 37) % 30 - 15, 0.62 + 0.06 * ((i * 5 + k) % 3), fur[(i * 2 + k) % 6])
    P.put(b); P.pic('arc_prizes', ((x0 + x1) / 2, Y1 - 0.02, 3.02), 1.95, 0.91, 0, glow_=1.2, frame=d['chrome'])
    b = P.B('hugebear'); ML.teddy(b, x1 + 0.62, Y1 - 0.75, 0.0, -18, 2.5, plain('arc_huge', 0xc98a4a, 0.95, bump=0.9, bscale=40)); b.box((x1 + 0.44, Y1 - 1.36, 0.47), (0.42, 0.012, 0.2), d['tick'], 0.004, rz=-18); P.put(b); P.text('9,999,999', (x1 + 0.438, Y1 - 1.368, 0.47), 0.075, d['abez'], -18, extrude=0.001)
    P.snap('stand', ((x0 + x1) / 2, y - 0.7, 0), 180, note='prize counter'); P.snap('stand', ((x0 + x1) / 2, y + 1.15, 0), 0, note='behind till'); P.snap('put', (x0 + 1.5, y + 0.15, 0.99), 180, 0.99, note='prize counter')


def neons(P):
    """Glass tubes on the walls and under the ceiling, each held by little clips."""
    d = m_(); b = P.B('neon'); W = X0 + 0.07; c = lambda pts, m, r=0.016: b.pipe(pts, r, d[m], 7)
    arc = lambda cy, cz, r, a0, a1, n=20: [(W, cy + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cz + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]
    c(arc(4.2, 2.78, 0.30, 0, 360), 'npink'); c([(W, 4.2 + 0.50 * math.cos(a) * 1.0, 2.78 + 0.13 * math.sin(a) + 0.12 * math.cos(a)) for a in np.linspace(-0.4, 3.55, 22)][::-1], 'ncyan'); c([(W, 4.2 + 0.50 * math.cos(a), 2.78 + 0.13 * math.sin(a) + 0.12 * math.cos(a)) for a in np.linspace(3.55, 5.88, 14)], 'ncyan')          # planet
    c([(W, 6.25, 2.35), (W, 6.95, 2.35), (W, 6.95, 2.55), (W, 6.25, 2.55), (W, 6.25, 2.35)], 'nlime'); c([(W, 6.6, 2.55), (W, 6.6, 2.95)], 'ngold'); c(arc(6.6, 3.06, 0.115, -90, 270), 'nred')          # joystick
    c([(W, 8.32, 3.2), (W, 8.02, 2.78), (W, 8.22, 2.78), (W, 7.98, 2.35), (W, 8.5, 2.92), (W, 8.28, 2.92), (W, 8.52, 3.2), (W, 8.32, 3.2)], 'ngold')          # bolt
    E = X1 - 0.07; c([(E, 7.7 + 0.42 * math.sin(q * math.pi / 5) * (1, 0.42)[q % 2], 2.85 + 0.42 * math.cos(q * math.pi / 5) * (1, 0.42)[q % 2]) for q in range(11)], 'nlime')          # star
    for y, m in ((1.9, 'npink'), (4.6, 'ncyan'), (7.2, 'nviolet')): z = H - 0.32; pts = [(X0 + 0.5 + 0.98 * i, y + 0.42 * (-1) ** i, z) for i in range(13)]; c(pts, m, 0.019); [b.bar((p[0], p[1], z), (p[0], p[1], H), 0.005, d['ablk'], 5) for p in pts[::2]]
    [(b.bz(X0 + 0.012, X0 + 0.03, 2.6, 9.6, z, z + 0.022, d[m], 0), b.bz(X1 - 0.03, X1 - 0.012, 2.35, 9.2, z, z + 0.022, d[m], 0)) for z, m in ((2.08, 'npink'), (2.16, 'ncyan'))]; P.put(b)


def blade(P):
    """Projecting sign on the front: ARCADE downwards, a joystick on top, bulbs round the edge."""
    d = m_(); b = P.B('blade'); x, y0, y1, z0, z1 = 0.62, -1.22, -0.18, 4.75, 8.55; pk = plain('arc_clawp', 0xff3fa4, 0.32, coat=0.5); cy = (y0 + y1) / 2; b.box((x, cy, (z0 + z1) / 2), (0.26, y1 - y0, z1 - z0), plain('arc_blade', 0x24124a, 0.35, coat=0.4), 0.03); [b.box((x, cy, z), (0.30, y1 - y0 + 0.04, 0.05), pk, 0.01) for z in (z0, z1)]
    [b.box((x, -0.10, z), (0.08, 0.24, 0.08), d['ablk'], 0.006) for z in (z0 + 0.4, z1 - 0.4)]; b.bar((x, cy, z1), (x, cy, z1 + 0.55), 0.045, d['chrome'], 12); b.ball((x, cy, z1 + 0.68), 0.2, d['nred'], 22, 14)
    m = glow('mq_bulb', 0xffd28a, 13, 2.2, body=(1, 0.95, 0.85)); [bulbs(b, along((x + s * 0.14, y0 + 0.07, z0 + 0.1), (x + s * 0.14, y0 + 0.07, z1 - 0.1), 0.17) + along((x + s * 0.14, y1 - 0.07, z0 + 0.1), (x + s * 0.14, y1 - 0.07, z1 - 0.1), 0.17), m, 0.03) for s in (-1, 1)]; P.put(b)
    for s in (-1, 1): [P.text(c, (x + s * 0.134, cy, z1 - 0.40 - 0.60 * i), 0.56, d[('npink', 'ncyan', 'nlime', 'ngold', 'nviolet', 'nred')[i]], 90 * s, extrude=0.012) for i, c in enumerate('ARCADE')]


def build(org):
    P = Place('arcade', org); d = m_(); rnd = random.Random(88); ML.m_(); R = P.room('arcade', X0, X1, Y0, Y1, H); k = dict(base=d['abez'], crown=d['ablk']); L = [(0, 1.0, d['awall2'], 0), (1.0, H - 0.75, d['awall'], 0), (H - 0.75, H, d['ablk'], 0)]
    [plain(f'arc_fur{i}', c, 0.95, bump=0.8, bscale=70) for i, c in enumerate((0xff70b0, 0x5ac8ff, 0xb6e84a, 0xffc72e, 0xb98cff, 0xff8a4a))]
    R.wall('W', L, sockets=(4.0, 7.0), **k); R.wall('E', L, sockets=(2.0, 6.0), **k); R.wall('N', L, t=0.1, sockets=(3.6,), **k); b = P.B('floor'); b.bz(X0, X1, Y0, Y1, -0.02, -0.002, d['ablk'], 0); P.put(b); u = 2.1; o = P.pic('arc_carpet', ((X0 + X1) / 2, (Y0 + Y1) / 2, 0.0), X1 - X0, Y1 - Y0, 0, rx=0, rough=0.95, glow_=0.55, uv=(X0 / u, Y0 / u, X1 / u, Y1 / u))
    b = P.B('mat'); b.bz(5.5, 7.9, 1.25, 2.35, 0.0, 0.012, d['ablk'], 0.004); P.put(b); P.text('WALK IN RICH', (6.7, 1.95, 0.0125), 0.2, d['tick'], 180, extrude=0.001).rotation_euler = (0, 0, math.pi); P.text('CRAWL OUT', (6.7, 1.62, 0.0125), 0.15, d['pinkx'], 180, extrude=0.001).rotation_euler = (0, 0, math.pi)
    c = P.B('ceil'); c.bz(X0 - 0.05, X1 + 0.05, Y0 - 0.1, Y1 + 0.05, H, H + 0.04, d['ablk'], 0); [c.cyl((6.7, y, H - 0.17), 0.13, X1 - X0 - 0.4, d['galv'] if 'galv' in d else d['steel'], 20, 'x') for y in (3.3, 8.9)]; [c.cyl((x, y, H - 0.17), 0.137, 0.03, d['steel'], 20, 'x') for y in (3.3, 8.9) for x in np.arange(1.2, 12.9, 1.3)]; ceiling_bits(c, [(3.0, 6.0), (10.0, 6.0)], H)
    for x, y, w_, col in ((2.6, 5.6, 95, 0xffc4f0), (7.2, 6.4, 100, 0xc8dcff), (10.6, 3.6, 95, 0xe4c8ff), (6.0, 9.4, 95, 0xffe2c8), (2.0, 9.6, 60, 0xffd8c0)): c.lathe((x, y, H - 0.30), [(0.16, 0), (0.15, 0.24), (0.0005, 0.25)], d['ablk'], 20, caps=False); c.cyl((x, y, H - 0.27), 0.13, 0.01, d['tube'], 20); P.light('AREA', (x, y, H - 0.34), w_, col, 1.3, aim=(x, y, 0))
    P.put(c, 'arcade:C'); leaf = entry(P, 6.7, d['ablk'], 'chrome', lim=104); [stick(P.text(t_, (6.7 + x, 1.09, 1.68), 0.1, d['tick'], 180, extrude=0.002), leaf[x > 0]) for t_, x in (('ONE MORE', 0.55), ('GAME?', -0.55))]
    for i in range(6): cabinet(P, (4, 0, 2, 11, 6, 1)[i], (X0 + 0.46, 3.05 + 0.93 * i, 0), 90)
    for i in range(3): cabinet(P, (7, 3, 9)[i], (4.70, 4.35 + 0.93 * i, 0), -90); cabinet(P, (5, 8, 10)[i], (5.56, 4.35 + 0.93 * i, 0), 90, broken=False)
    claws(P, (2.75, 1.35, 0), 180, rnd); hockey(P, (8.95, 6.1, 0), 0); hoops(P, (0.95, 10.1, 0), 0); hoops(P, (2.02, 10.1, 0), 1); [pinball(P, (12.32, 6.0 + 0.98 * i, 0), -90, i) for i in range(2)]; moles(P, (12.55, 4.35, 0), -90); tokens(P, (12.74, 2.75, 0), -90); dancefloor(P, 9.75, 9.35); counter(P, 3.3, 7.1, 10.35, rnd); neons(P); blade(P)
    P.pic('arc_high', (X1 - 0.02, 5.2, 2.85), 1.5, 0.96, -90, 'arcade:E', glow_=1.1, frame=d['chrome']); P.pic('arc_rules', (X1 - 0.02, 1.75, 2.0), 0.7, 1.0, -90, 'arcade:E', frame=d['ablk']); P.text('GAME ON', (1.48, Y1 - 0.02, 3.36), 0.40, d['npink'], 0, extrude=0.006); drinks_fridge(P, (11.75, 0.75, 0), 180, rnd=rnd, head='GLORP COLA', hc='red')
    b = P.B('bits'); bin_(b, 0.72, 1.55, m=d['ablk']); bin_(b, 8.05, 9.9, m=d['ablk'], seed=4)
    for x, y, a in ((7.3, 8.9, 20), (3.6, 9.4, 80), (6.6, 3.2, 130), (11.0, 8.4, 50)): [b.box((x + 0.06 * i * math.cos(math.radians(a)) + 0.012 * math.sin(i), y + 0.06 * i * math.sin(math.radians(a)) + 0.012 * math.cos(i * 1.7), 0.003), (0.058, 0.035, 0.0015), d['tick'], 0, rz=a + 8 * math.sin(i)) for i in range(5)]
    P.put(b); return P
