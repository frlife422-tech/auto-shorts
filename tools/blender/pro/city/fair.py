"""Funland's working parts and small things: ducks that swim, cork rifles, hoops, the mallet, prizes to win and carry, the candy-floss machine, churros, ticket booth, cables. Local coordinates are the town's own. 'day' = sunny afternoon, 'night' = party."""
import bpy
from mathutils import Matrix, Vector
from .props import *
from .places import bulbs, along, Z
from . import mall as ML, cinema as CI

G = Z + 0.04                                                                      # top of the midway paving
VIEWS = {'front': ((100.7, 27.5, 2.6), (103.6, 60, 6.6), 17, 16 / 9), 'wheel': ((108.0, 53.5, 1.7), (116.6, 62.0, 8.8), 13, 16 / 9), 'horses': ((106.0, 33.9, 2.0), (113.4, 39.0, 2.3), 14, 16 / 9), 'stalls': ((102.6, 45.6, 1.9), (94.4, 37.2, 1.7), 17, 16 / 9), 'strong': ((98.8, 52.2, 1.8), (94.9, 58.0, 3.0), 15, 16 / 9), 'candy': ((102.2, 50.3, 1.9), (107.0, 49.4, 1.65), 18, 16 / 9), 'duo': ((99.0, 43.6, 1.35), (107.2, 57.0, 4.2), 17, 9 / 16)}
DUO = [('brutus', 'Idle_Talking_Loop', 20, (101.3, 49.4, G), -18, 'happy', (0, 0)), ('bix', 'Idle_Talking_Loop', 46, (102.9, 48.2, G), -44, 'scheming', (-0.2, 0.2))]
FILL, EXP, GLOW, OUT = {'day': 0.0, 'night': 0.35}, {'day': 0.0, 'night': 0.05}, 0.8, {'day': 1.0}
ST_ = dict(rings=((95.0, 34.0, G - 0.02), 90), shoot=((95.0, 41.0, G - 0.02), 90), corn=((95.0, 48.0, G - 0.02), 90), candy=((106.6, 49.0, G - 0.02), -90), darts=((106.6, 73.5, G - 0.02), -90), guess=((106.6, 92.0, G - 0.02), -90))
TEST, WHEEL, CAROUSEL = ((94.6, 55.0, G - 0.02), 90), ((117.5, 62.5, G - 0.02), -38), (112.6, 38.4)


def m_():
    d = ML.m_()
    if 'churro' not in d: d.update(churro=plain('i_churro', 0xc07a32, 0.75, bump=0.8, bscale=40), sugar=plain('i_sugar', 0xf8efe0, 0.95, bump=0.8, bscale=120), floss=plain('i_floss', 0xffb3d9, 0.95, bump=1.0, bscale=60), floss2=plain('i_floss2', 0xb3e0ff, 0.95, bump=1.0, bscale=60), mgt=plain('ride_m', 0xe6297a, 0.35, coat=0.4), cyt=plain('ride_c', 0x12a5c8, 0.35, coat=0.4), ylt=plain('ride_y', 0xffc21a, 0.35, coat=0.4), oil=plain('i_oil', 0xd9962a, 0.08, coat=1.0), duck=plain('i_duck', 0xffd23f, 0.35, coat=0.4), beak=plain('coneo', 0xff6a1a, 0.5), ncy=glow('neon_cy', 0x35e0ff, 8, 1.0), nmg=glow('neon_mg', 0xff3fa8, 8, 1.0), bulb=glow('mq_bulb', 0xffd28a, 13, 2.2, body=(1, 0.95, 0.85)))
    return d


# ------------------------------------------------------------------ moving parts
def ducks(t, v=0.55, down=()):
    """Place every duck at time t (s): each row swims its own way and dives behind the waves at the ends; `down` = (row, i) pairs knocked flat."""
    for o in [q for q in bpy.data.objects if 'duck' in q]:
        r, i = o['duck']; q = (0.62 * i + (v * t if r == 0 else 3.72 - (v * 0.8 * t) % 3.72)) % 3.72; x = q - 1.86; e = max(0.0, (abs(x) - 1.42) / 0.4); e = min(1, e); y, z = 1.58 + 0.55 * r, 0.85 + 0.35 * r - 0.52 * e * e * (3 - 2 * e) + 0.012 * math.sin(9 * q); o.location = tf(*ST_['shoot'])(x, y, z); o.rotation_euler = (math.radians(-88) if (r, i) in down else 0, 0, math.radians(90))
        o.scale = (1 if r == 0 else -1, 1, 1)


def spin(o, a): o.rotation_euler[2] = math.radians(a)


def duck(P, r, i):
    d = m_(); b = P.B('duck'); m = d['duck']; b.ball((0, 0, 0.2), 0.14, m, 18, 11, 0.78); b.ball((-0.12, 0, 0.24), 0.06, m, 10, 7); b.ball((0.1, 0, 0.36), 0.088, m, 14, 9); b.box((0.2, 0, 0.345), (0.09, 0.07, 0.03), d['beak'], 0.012); [b.ball((0.13, s * 0.073, 0.385), 0.016, d['cblk'], 7, 5) for s in (-1, 1)]; [b.ball((-0.02, s * 0.12, 0.215), 0.075, d['ylt'], 10, 6, 0.55) for s in (-1, 1)]; b.cyl((0, -0.115, 0.2), 0.045, 0.05, d['whiteP'], 16, 'y'); b.cyl((0, -0.142, 0.2), 0.024, 0.006, d['red'], 14, 'y'); b.bar((0, 0, 0.0), (0, 0, 0.12), 0.014, d['steel'], 6); o = P.put(b); o['duck'] = (r, i); return o


def rifle(P, loc, rz):
    """Cork rifle, muzzle towards local +y; origin at the grip."""
    d = m_(); b = P.B('rifle'); w = d['wood']; b.box((0, -0.24, -0.03), (0.045, 0.3, 0.12), w, 0.016, R=rotx(0.14)); b.box((0, 0.03, 0.01), (0.045, 0.32, 0.075), w, 0.014); b.box((0, 0.3, 0.012), (0.045, 0.3, 0.045), w, 0.014); b.cyl((0, 0.36, 0.055), 0.017, 0.78, d['iron2'] if 'iron2' in d else d['steel'], 14, 'y'); b.cyl((0, 0.77, 0.055), 0.022, 0.06, d['sprucep'] if 'sprucep' in d else w, 12, 'y'); b.torus((0, -0.03, -0.05), 0.032, 0.006, d['steel'], 16, 6, ) ; b.box((0, 0.05, 0.075), (0.02, 0.14, 0.03), d['steel'], 0.006); b.box((0, 0.72, 0.082), (0.006, 0.012, 0.022), d['red'], 0); o = P.put(b, None, loc, rz); o['movable'] = 1; o.name = 'fair_rifle'; return o


def hoop(P, loc, m, rz=0):
    d = m_(); b = P.B('hoop'); b.torus((0, 0, 0.011), 0.085, 0.011, d[m], 32, 8); o = P.put(b, None, loc, rz); o['movable'] = 1; o.name = 'fair_hoop'; return o


def mallet(P, loc, rz=0, R=None):
    """High-striker mallet, 1.2 m; origin at the lower grip, head at the top."""
    d = m_(); b = P.B('mallet'); b.bar((0, 0, -0.16), (0, 0, 1.0), 0.026, d['wood'], 12); b.cyl((0, 0, 1.02), 0.13, 0.34, d['blackrub'], 24, 'x'); [b.cyl((s * 0.15, 0, 1.02), 0.137, 0.03, d['ylt'], 24, 'x') for s in (-1, 1)]; [b.cyl((0, 0, -0.12 + 0.03 * i), 0.029, 0.022, d['red'], 12) for i in range(9)]; o = P.put(b, None, loc, rz); o['movable'] = 1; o.name = 'fair_mallet'; return o


def bigteddy(P, loc, rz, s, m, bow, rope=0.0):
    d = m_(); b = P.B('prize'); ML.teddy(b, 0, 0, 0, 0, s, d[m] if isinstance(m, str) else m, bow); o = P.put(b, None, loc, rz); o['movable'] = 1; o.name = 'fair_prize'
    if rope: o['held'] = 1
    if rope: b = P.B('prizerope'); b.bar((loc[0], loc[1], loc[2] + 0.575 * s), (loc[0], loc[1], loc[2] + 0.575 * s + rope), 0.006, d['rope'] if 'rope' in d else d['cream'], 5); P.put(b)
    return o


def flosscone(P, loc, m, name='floss'):
    d = m_(); b = P.B('floss'); rnd = random.Random(int(loc[0] * 100)); b.lathe((0, 0, 0), [(0.004, 0), (0.02, 0.3)], d['whiteP'], 12); [b.ball((0.055 * math.cos(2.4 * k) * (1 - k / 22), 0.055 * math.sin(2.4 * k) * (1 - k / 22), 0.24 + 0.014 * k), 0.095 * (0.65 + 0.35 * math.sin(math.pi * (k + 3) / 19)), d[m], 11, 8) for k in range(16)]; o = P.put(b, None, loc); o['movable'] = 1; o.name = 'fair_' + name; return o


def churro(b, p, q, d):
    p, q = np.array(p, float), np.array(q, float); u = (q - p) / np.linalg.norm(q - p); e1 = np.cross(u, [0, 0, 1.0]); e1 = e1 / (np.linalg.norm(e1) or 1) if np.linalg.norm(e1) > 1e-6 else np.array([1.0, 0, 0]); e2 = np.cross(u, e1); [b.bar(p + 0.011 * (math.cos(a) * e1 + math.sin(a) * e2), q + 0.011 * (math.cos(a + 0.5) * e1 + math.sin(a + 0.5) * e2), 0.0085, d['churro'], 6) for a in [2 * math.pi * k / 6 for k in range(6)]]


def stalls(P, rnd):
    d = m_()
    for r in range(2): [duck(P, r, i) for i in range(6)]
    ducks(0.0); W = tf(*ST_['shoot']); [rifle(P, W(-1.3 + 1.3 * i, 0.02, 1.02 + 0.115), 90 + (-8, 5, -3)[i]) for i in range(3)]; b = P.B('riflerest'); b.at(*ST_['shoot']); [b.box((-1.3 + 1.3 * i, 0.12, 1.061), (0.09, 0.04, 0.082), d['wood'], 0.004) for i in range(3)]; [(b.lathe((-0.65 + 1.3 * i, 0.08, 1.02), [(0.06, 0), (0.075, 0.07)], d['steel'], 18), [b.cyl((-0.65 + 1.3 * i + rnd.uniform(-0.035, 0.035), 0.08 + rnd.uniform(-0.035, 0.035), 1.075 + 0.008 * k), 0.012, 0.026, d['wood'], 8) for k in range(7)]) for i in range(2)]; b.at(); P.put(b); P.snap('stand', W(0, -0.85, 0), 90 + 180, note='duck shoot')
    W = tf(*ST_['rings']); [hoop(P, W(-1.55 + 0.21 * (i % 3), 0.0 + 0.1 * (i % 3 % 2), 1.021 + 0.0225 * (i // 3)), ('red', 'yellow', 'blue')[i % 3]).__setitem__('held', 1) for i in range(9)]; [hoop(P, W(x, y, 0.62 + z), m).__setitem__('held', 1) for x, y, z, m in ((-0.3, 1.40, 0.27, 'red'), (0.9, 1.63, 0.27, 'blue'))]; [bigteddy(P, W(x, -0.26, 1.42), 90, 1.05, m, bw, 0.5) for x, m, bw in ((-1.78, 'fur', 'red'), (1.78, ML.col(0xf6bcd4), 'blue'))]; P.snap('stand', W(0, -0.85, 0), 270, note='ring toss'); P.snap('stand', W(-1.35, 0.715, 0.06), 90, note='behind the rings counter', who='bix')
    W = tf(*ST_['shoot']); [bigteddy(P, W(x, -0.26, 1.42), 90, 1.05, m, bw, 0.5) for x, m, bw in ((-1.78, ML.col(0x9ac0e8), 'red'), (1.78, 'fur', 'green'))]; W = tf(*ST_['darts']); bigteddy(P, W(-1.78, -0.26, 1.42), -90, 1.05, ML.col(0x8a6a50), 'red', 0.5)
    # candy floss: the head turns, sugar threads in the bowl
    L, rz = ST_['candy']; W = tf(L, rz); b = P.B('flosshead'); b.lathe((0, 0, 0), [(0.05, -0.05), (0.05, 0.03), (0.11, 0.05), (0.125, 0.13), (0.09, 0.15), (0.0005, 0.155)], d['chrome'], 26); [b.box((0.122 * math.cos(q), 0.122 * math.sin(q), 0.09), (0.012, 0.014, 0.05), d['cblk'], 0, rz=math.degrees(q)) for q in [2 * math.pi * k / 14 for k in range(14)]]; h = P.put(b, None, W(0.9, 1.0, 1.07)); h['spin'] = 1; h.name = 'fair_flosshead'
    b = P.B('threads')
    for k in range(5): r = 0.27 + 0.03 * k; b.pipe([((r + 0.02 * math.sin(5 * a + k)) * math.cos(a), (r + 0.02 * math.sin(5 * a + k)) * math.sin(a), 0.03 + 0.03 * (k % 3) + 0.02 * math.sin(3 * a + k * 2)) for a in np.linspace(0, 2 * math.pi, 40)], 0.012, d[('floss', 'floss2')[k == 2]], 6)
    h = P.put(b, None, W(0.9, 1.0, 1.09)); h['spin'] = 1; h.name = 'fair_threads'; b = P.B('flossbits'); b.at(L, rz); b.lathe((0.9, 1.0, 1.24), [(0.515, 0), (0.52, 0.3)], d['shopglass'], 32, caps=False); b.torus((0.9, 1.0, 1.55), 0.52, 0.014, d['ylt'], 36, 6); [b.cyl((0.45 + 0.16 * i, 0.535, 0.62), 0.028, 0.03, d[('red', 'green', 'ylt')[i % 3]], 14, 'y') for i in range(3)]; b.cyl((1.2, 0.545, 0.66), 0.07, 0.02, d['whiteP'], 20, 'y'); b.box((1.2, 0.53, 0.68), (0.01, 0.008, 0.055), d['red'], 0); [(b.lathe((-0.4 + 0.24 * i, 0.9, 0.07), [(0.09, 0), (0.1, 0.26)], d['whiteP'], 16), b.cyl((-0.4 + 0.24 * i, 0.9, 0.3), 0.09, 0.02, d[('floss', 'floss2')[i % 2]], 16)) for i in range(3)]; b.bz(-1.95, 0.1, 0.55, 1.1, 0.86, 0.9, d['steel'], 0.006); b.bz(-1.9, 0.05, 0.6, 1.05, 0.06, 0.86, d['cyt'], 0.01) if False else [b.bar((x, y, 0.06), (x, y, 0.86), 0.02, d['steel'], 8) for x in (-1.9, 0.05) for y in (0.6, 1.05)]; b.at(); P.put(b); [flosscone(P, W(-1.7 + 0.32 * i, 0.82, 0.9), ('floss', 'floss2')[i % 2]) for i in range(5)]; P.snap('stand', W(0.2, -0.85, 0), -90 + 180, note='candy floss'); P.snap('stand', W(0.0, 1.75, 0.06), -90, note='behind the candy counter', who='bix')
    W = tf(*ST_['corn']); P.snap('stand', W(0, -0.85, 0), 270, note='popcorn'); W = tf(*ST_['darts']); P.snap('stand', W(0, -0.85, 0), 90, note='darts')


def churros(P, rnd):
    """Cart: fryer with a press, glass case, sugar tray, three dips, striped canopy."""
    d = m_(); loc, rz = (95.4, 63.7, G), 90; W = tf(loc, rz); b = P.B('churros'); b.at(loc, rz); b.box((0, 0, 0.62), (2.5, 0.95, 0.72), d['mgt'], 0.03); b.box((0, -0.482, 0.62), (2.3, 0.02, 0.5), d['ylt'], 0.01); b.box((0, 0, 1.0), (2.6, 1.05, 0.05), d['steel'], 0.01); [(b.cyl((s * 0.95, -0.52, 0.3), 0.3, 0.07, d['ylt'], 28, 'y'), b.cyl((s * 0.95, -0.56, 0.3), 0.07, 0.03, d['mgt'], 14, 'y'), b.torus((s * 0.95, -0.52, 0.3), 0.29, 0.03, d['blackrub'], 28, 7) if False else 0, [b.bar((s * 0.95, -0.558, 0.3), (s * 0.95 + 0.27 * math.cos(q), -0.558, 0.3 + 0.27 * math.sin(q)), 0.012, d['whiteP'], 5) for q in [math.pi / 4 * k for k in range(8)]]) for s in (-1, 1)]; b.box((0, 0.1, 0.13), (2.2, 0.6, 0.26), d['cblk'], 0.02)
    [b.bar((sx * 1.2, sy * 0.45, 1.02), (sx * 1.2, sy * 0.45, 2.45), 0.025, d['whiteP'], 10) for sx in (-1, 1) for sy in (-1, 1)]
    for i in range(12): x0, x1 = -1.5 + 0.25 * i, -1.25 + 0.25 * i; m = d[('mgt', 'whiteP')[i % 2]]; [b.quad(q, m) for q in ([(x0, -0.8, 2.42), (x1, -0.8, 2.42), (x1, 0, 2.85), (x0, 0, 2.85)], [(x0, 0, 2.85), (x1, 0, 2.85), (x1, 0.8, 2.42), (x0, 0.8, 2.42)], [(x0, -0.8, 2.24), (x1, -0.8, 2.24), (x1, -0.8, 2.42), (x0, -0.8, 2.42)], [(x1, 0.8, 2.24), (x0, 0.8, 2.24), (x0, 0.8, 2.42), (x1, 0.8, 2.42)], [(x1, -0.795, 2.41), (x0, -0.795, 2.41), (x0, 0, 2.84), (x1, 0, 2.84)], [(x1, 0, 2.84), (x0, 0, 2.84), (x0, 0.795, 2.41), (x1, 0.795, 2.41)])]
    [b.tri([(s * 1.5, -0.8, 2.42), (s * 1.5, 0.8, 2.42), (s * 1.5, 0, 2.85)][::s], d['whiteP']) for s in (-1, 1)]; bulbs(b, along((-1.5, -0.83, 2.22), (1.5, -0.83, 2.22), 0.2), d['bulb'], 0.035); b.box((0, -0.86, 2.62), (2.7, 0.06, 0.84), d['cblk'], 0.02)
    # fryer: oil with churros in it, the press on its arm
    b.box((0.75, 0.05, 1.08), (0.72, 0.62, 0.13), d['steel'], 0.02); b.box((0.75, 0.05, 1.146), (0.62, 0.52, 0.006), d['oil'], 0); [churro(b, (0.52 + 0.09 * i, -0.12 + 0.02 * (i % 2), 1.155), (0.52 + 0.09 * i, 0.22, 1.155), d) for i in range(5)]; b.bar((1.0, 0.4, 1.03), (1.0, 0.4, 1.95), 0.024, d['steel'], 10); b.bar((1.0, 0.4, 1.9), (0.75, 0.08, 1.9), 0.02, d['steel'], 8); b.cyl((0.75, 0.08, 1.72), 0.07, 0.34, d['chrome'], 20); b.lathe((0.75, 0.08, 1.5), [(0.02, 0), (0.07, 0.06)], d['chrome'], 18, caps=False); b.bar((0.75, 0.08, 1.88), (0.75, 0.08, 2.02), 0.014, d['steel'], 8); b.bar((0.6, 0.08, 2.02), (0.9, 0.08, 2.02), 0.016, d['red'], 8)
    # warm case with stacked churros, sugar tray, dips
    b.box((-0.35, 0.12, 1.05), (1.1, 0.55, 0.05), d['steel'], 0.006); X0, X1, Y0, Y1 = -0.9, 0.2, -0.155, 0.395; [b.quad([(*p, 1.07), (*q, 1.07), (*q, 1.52), (*p, 1.52)], d['shopglass']) for p, q in (((X0, Y0), (X1, Y0)), ((X1, Y0), (X1, Y1)), ((X0, Y1), (X0, Y0)))]; b.box((-0.35, 0.12, 1.535), (1.14, 0.59, 0.03), d['ylt'], 0.01); [b.bar((x, y, 1.07), (x, y, 1.52), 0.01, d['chrome'], 6) for x in (X0, X1) for y in (Y0, Y1)]; [churro(b, (-0.78 + 0.075 * i + 0.037 * (j % 2), -0.08, 1.1 + 0.04 * j), (-0.78 + 0.075 * i + 0.037 * (j % 2), 0.3, 1.1 + 0.04 * j), d) for j in range(5) for i in range(12 - j)]
    b.box((-1.07, 0.1, 1.05), (0.26, 0.6, 0.05), d['steel'], 0.008) if False else None; b.box((0.2, -0.36, 1.045), (0.5, 0.24, 0.04), d['steel'], 0.008); b.box((0.2, -0.36, 1.066), (0.46, 0.2, 0.012), d['sugar'], 0); [churro(b, (0.03, -0.41 + 0.06 * i, 1.085), (0.37, -0.42 + 0.065 * i, 1.085), d) for i in range(3)]
    for i, m in enumerate(('cola', 'churro', 'red')): b.lathe((-1.02 + 0.2 * i, -0.38, 1.025), [(0.06, 0), (0.08, 0.09)], d['steel'], 20); b.cyl((-1.02 + 0.2 * i, -0.38, 1.098), 0.076, 0.008, d[m], 20); b.bar((-1.0 + 0.2 * i, -0.38, 1.09), (-0.96 + 0.2 * i, -0.33, 1.24), 0.006, d['chrome'], 6)
    [(b.lathe((-0.35 + 0.13 * i, -0.4, 1.025), [(0.03, 0), (0.045, 0.15)], d[('stripeR', 'stripeW')[i % 2]], 14, caps=False), i < 2 and [churro(b, (-0.35 + 0.13 * i + 0.012 * (k - 1), -0.4 + 0.008 * k, 1.04), (-0.35 + 0.13 * i + 0.04 * (k - 1), -0.4 + 0.02 * (k - 1), 1.36), d) for k in range(3)]) for i in range(3)]; b.at(); P.put(b); P.pic('fair_churros', W(0, -0.892, 2.62), 2.6, 0.75, rz, glow_=0.8, wall=None); P.light('AREA', W(0, 0, 2.38), 45, 0xffe0b0, 1.4, aim=W(0, 0, 1.0), night_only=True); P.snap('stand', W(-0.4, -1.45, 0), rz + 180, note='churros'); P.snap('stand', W(0.3, 1.3, 0), rz, note='behind the churros cart', who='bix')


def tickets(P, rnd):
    d = m_(); loc, rz = (94.6, 28.9, G), 90; W = tf(loc, rz); b = P.B('tickets'); b.at(loc, rz); w, D = 2.1, 1.9; [b.box((q[0], q[1], 0.6), (*q[2], 1.2), d['cyt'], 0.02) for q in ((0, 0.04, (w, 0.08)), (0, D - 0.04, (w, 0.08)), (-w / 2 + 0.04, D / 2, (0.08, D - 0.17)), (w / 2 - 0.04, D / 2, (0.08, D - 0.17)))]; [b.box((x, -0.012, 0.62), (0.32, 0.03, 0.86), d[('ylt', 'mgt')[i % 2]], 0.02) for i, x in enumerate((-0.76, -0.38, 0.0, 0.38, 0.76))]; b.bz(-w / 2 - 0.08, w / 2 + 0.08, -0.3, 0.16, 1.2, 1.26, d['oakl'], 0.012); [b.box((sx * (w / 2 - 0.05), sy, 1.83), (0.1, 0.1, 1.22), d['whiteP'], 0.01) for sx in (-1, 1) for sy in (0.05, D - 0.05)]
    b.quad([(-w / 2 + 0.1, 0.05, 1.42), (w / 2 - 0.1, 0.05, 1.42), (w / 2 - 0.1, 0.05, 2.38), (-w / 2 + 0.1, 0.05, 2.38)], d['shopglass']); [b.box((0, 0.05, z), (w - 0.18, 0.04, 0.05), d['whiteP'], 0) for z in (1.42, 2.36)]; [b.bz(*q, 1.2, 2.4, d['cream'], 0) for q in ((-w / 2 + 0.1, w / 2 - 0.1, D - 0.07, D - 0.03),)]; b.box((0, D / 2, 2.49), (w + 0.4, D + 0.5, 0.12), d['mgt'], 0.03); b.box((0, D / 2, 0.02), (w - 0.1, D - 0.1, 0.04), d['oakl'], 0)
    for i in range(16): a0, a1 = 2 * math.pi * i / 16, 2 * math.pi * (i + 1) / 16; b.tri([(1.15 * math.cos(a0), D / 2 + 1.05 * math.sin(a0), 2.5), (1.15 * math.cos(a1), D / 2 + 1.05 * math.sin(a1), 2.5), (0, D / 2, 3.7)], d[('mgt', 'whiteP')[i % 2]])
    b.ball((0, D / 2, 3.74), 0.09, d['ylt'], 14, 9); b.box((0, -0.27, 2.78), (2.36, 0.08, 0.66), d['cblk'], 0.02); bulbs(b, along((-1.18, -0.32, 3.1), (1.18, -0.32, 3.1), 0.16) + along((-1.18, -0.32, 2.46), (1.18, -0.32, 2.46), 0.16), d['bulb'], 0.03); [b.cyl((-0.7 + 0.12 * i, -0.08, 1.3), 0.055, 0.06, d[('red', 'ylt', 'cyt')[i]], 20) for i in range(3)]; b.pipe([(-0.7, -0.13, 1.28), (-0.68, -0.27, 1.264), (-0.66, -0.31, 1.2), (-0.66, -0.32, 1.02)], 0.012, d['red'], 4); b.lathe((0.6, -0.08, 1.26), [(0.05, 0), (0.05, 0.01), (0.04, 0.03), (0.012, 0.05), (0.0005, 0.06)], d['cgold'], 18); b.box((0.1, 0.0, 1.265), (0.3, 0.2, 0.01), d['steel'], 0.004); b.at(); P.put(b); P.pic('fair_tickets', W(0, -0.314, 2.78), 2.2, 0.58, rz, glow_=0.9); P.light('AREA', W(0, 0.9, 2.36), 28, 0xffe4b8, 0.9, aim=W(0, 0.9, 1)); P.snap('stand', W(0, -1.0, 0), rz + 180, note='ticket booth'); P.snap('stand', W(0.15, 1.1, 0.05), rz, note='inside the ticket booth', who='bix')


def bits(P, rnd):
    d = m_(); W = tf(*TEST); o = mallet(P, W(1.1, 0.28, 0.2), 0); q = math.radians(31.5); u = Vector((-math.sin(q), 0, math.cos(q))); lean = Matrix(((0, 1, 0), tuple((-u).cross(Vector((0, 1, 0)))), tuple(-u))).transposed(); o.matrix_world = Matrix.Translation(TEST[0]) @ Matrix.Rotation(math.radians(TEST[1]), 4, 'Z') @ Matrix.Translation(Vector((1.1, 0.28, 0.159)) + u * 1.02) @ lean.to_4x4(); o['held'] = 1; P.snap('stand', W(0, -1.1, 0), 270, note='high striker')
    # boards: height, map
    b = P.B('height'); b.at((108.7, 33.4, G), -30); b.box((0, 0.05, 1.15), (0.9, 0.08, 2.2), d['cblk'], 0.02); b.box((0, 0.05, 0.03), (1.0, 0.5, 0.06), d['steel'], 0.01); b.at(); P.put(b); P.pic('fair_height', tf((108.7, 33.4, G), -30)(0, 0.004, 1.2), 0.84, 1.89, -30); b = P.B('map'); b.at((103.3, 25.9, G), 0); [b.bar((s * 0.75, 0.05, 0), (s * 0.75, 0.05, 2.35), 0.045, d['mgt'], 12) for s in (-1, 1)]; b.box((0, 0.05, 1.5), (1.42, 0.08, 1.72), d['cblk'], 0.02); [b.ball((s * 0.75, 0.05, 2.4), 0.075, d['ylt'], 14, 9) for s in (-1, 1)]; b.at(); P.put(b); P.pic('fair_map', (103.3, 25.944, G + 1.5), 1.26, 1.62, 0, glow_=0.5)
    # floor cables under yellow-black ramps, from the rides to the generators
    b = P.B('cables')
    for y in (44.9, 57.6, 79.0):
        for i in range(15): x = 97.35 + 0.47 * i; m = d[('stepy', 'cblk')[i % 2]]; b.prism([(-0.19, 0), (0.19, 0), (0.12, 0.05), (-0.12, 0.05)], x, x + 0.46, m, R=np.array([[0, 0, 1.0], [1.0, 0, 0], [0, 1.0, 0]]), off=(0, y, G + 0.004))
        for q in range(3): b.pipe([(97.3 - 0.3 * k, y - 0.08 + 0.08 * q + 0.03 * math.sin(k * 0.9 + q), G + 0.016) for k in range(12)], 0.014, d['blackrub'], 6); b.pipe([(104.4 + 0.3 * k, y - 0.08 + 0.08 * q + 0.03 * math.sin(k * 0.8 + q), G + 0.016) for k in range(14)], 0.014, d['blackrub'], 6)
    for y in (44.9, 79.0): b.box((92.9, y, G + 0.5), (1.5, 0.8, 0.9), d['ylt'], 0.04); b.box((92.9, y, G + 0.98), (1.2, 0.6, 0.06), d['cblk'], 0.02); [b.box((92.6 + 0.12 * i, y - 0.405, G + 0.6), (0.05, 0.012, 0.4), d['cblk'], 0) for i in range(6)]; b.cyl((93.4, y, G + 1.1), 0.04, 0.24, d['steel'], 10)
    P.put(b)
    # what a busy day leaves behind
    b = P.B('drops'); [b.box((rnd.uniform(97.8, 103.6), rnd.uniform(28, 95), G + 0.003), (0.07, 0.035, 0.002), d[('red', 'ylt', 'cyt')[i % 3]], 0, rz=rnd.uniform(0, 180)) for i in range(60)]
    for x, y in ((98.9, 46.8), (102.7, 51.5), (100.2, 71.0)): [b.ball((x + rnd.gauss(0, 0.16), y + rnd.gauss(0, 0.16), G + 0.014), 0.018, d['pop2'] if i % 3 else d['cream'], 6, 4) for i in range(34)]
    P.put(b); o = flosscone(P, (100.9, 37.4, G + 0.1), 'floss', 'dropped'); o.rotation_euler = (math.pi / 2 - 0.02, 0, 1.1); bpy.context.view_layer.update(); o.location.z += G + 0.002 - min((o.matrix_world @ v.co).z for v in o.data.vertices); o['held'] = 1
    # colour on the canvas at night
    for x, y, c, tx, ty in ((97.6, 34, 0xff3fa8, 95, 34), (97.6, 41, 0x35d0ff, 95, 41), (97.6, 48, 0xffd23f, 95, 48), (104.0, 49, 0xff3fa8, 106.6, 49), (104.0, 73.5, 0x35d0ff, 106.6, 73.5), (104.0, 92, 0xb06aff, 106.6, 92)): P.light('SPOT', (x, y, G + 0.25), 170, c, 0.15, aim=(tx, ty, 4.3), spot=100, night_only=True)
    [P.light('SPOT', (117.5 + dx, 62.5 + dy, G + 0.6), 1500, c, 0.3, aim=(117.5, 62.5, 15), spot=85, night_only=True) for dx, dy, c in ((-6.5, -4.0, 0xff3fa8), (3.0, -8.0, 0x35d0ff))]
    W = tf(*WHEEL); P.snap('stand', W(0, -2.8, 0.39), -38 + 180, note='wheel platform'); P.snap('stand', W(0, -5.2, 0), -38 + 180, note='wheel queue'); [P.snap('sit', W(sx * 1.3, sy, 0.855), -38 - 90 * sx, note='wheel cabin at the platform') for sx, sy in ((1, 0), (-1, 0.5), (-1, -0.5))]; P.snap('stand', W(2.5, -2.98, 0.36), -38 + 180, note='wheel controls', who='bix')
    b = P.B('bins2'); [bin_(b, x, y, G, 0.24, 0.9, d[m], seed=i) for i, (x, y, m) in enumerate(((97.8, 38.2, 'cyt'), (103.6, 44.0, 'mgt'), (97.8, 52.0, 'mgt'), (103.7, 60.2, 'cyt'), (97.7, 64.9, 'cyt'), (103.7, 88.0, 'mgt')))]; P.put(b)


def build(org):
    P = Place('funland', org); rnd = random.Random(61); m_(); stalls(P, rnd); churros(P, rnd); tickets(P, rnd); bits(P, rnd); return P
