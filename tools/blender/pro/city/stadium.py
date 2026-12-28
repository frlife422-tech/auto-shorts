"""Brickville Arena: striped pitch, two goals with nets that swing, four stands with a crowd that jumps, floodlights, scoreboard, dugouts, players' tunnel, locker room with showers, press room, snack stand, turnstiles.
Local coordinates: centre of the pitch, x across, y along it (north = +y, main building and North Road). 'day' = afternoon match, 'night' = floodlit match."""
import bpy
from mathutils import Matrix, Vector
from .props import *
from .civkit import drape
from .inside import RZ
from .places import bulbs, along
from . import cinema as CI, mall as ML

PX, PY = 13.0, 24.5                                                              # half width and half length of the pitch
SX, SYS, SYN = 16.6, 28.6, 28.6                                                  # fronts of the side, south and north stands
OX, OS, ON = 23.4, 35.4, 38.5                                                    # outer walls
GW, GH, GD = 5.6, 2.5, 1.7                                                       # goal: width, height, depth of the net
ROWS, PITCH, RISE = 6, 0.92, 0.42
VIEWS = {'front': ((9.5, 53.5, 2.4), (3.2, 38.5, 4.6), 15, 16 / 9), 'pitch': ((0.0, 25.6, 6.3), (0, -12.0, 0.6), 15, 16 / 9), 'main': ((7.5, -23.0, 1.7), (-1.5, 26.0, 4.2), 17, 16 / 9), 'goal': ((5.2, 18.4, 1.35), (-1.6, 25.4, 1.5), 16, 16 / 9), 'stand': ((3.0, 2.0, 1.7), (17.6, 9.0, 3.0), 18, 16 / 9), 'dugout': ((-10.8, 2.4, 1.5), (-15.6, 6.8, 1.0), 17, 16 / 9),
         'tunnel': ((7.7, 37.4, 1.75), (7.9, 24.0, 1.5), 17, 16 / 9), 'locker': ((5.5, 31.6, 2.1), (-2.4, 36.6, 0.95), 16, 16 / 9), 'showers': ((-7.1, 31.0, 1.9), (-11.6, 36.4, 1.1), 15, 16 / 9), 'press': ((15.8, 30.6, 2.0), (11.6, 36.6, 1.2), 15, 16 / 9), 'snack': ((-17.6, 29.8, 1.8), (-20.8, 36.2, 1.5), 16, 16 / 9), 'duo': ((0.1, 11.3, 1.55), (0.25, 24.0, 1.75), 17, 9 / 16)}
DUO = [('brutus', 'Idle_Talking_Loop', 20, (-0.9, 17.4, 0), 14, 'happy', (0, 0)), ('bix', 'Idle_Talking_Loop', 46, (0.75, 16.5, 0), -14, 'scheming', (-0.2, 0.2))]
FILL, EXP, GLOW, OUT = {'day': 1.0, 'night': 1.0}, {'day': 0.0, 'night': 0.1}, 0.7, {'day': 1.0}
T0, T1 = 6.2, 9.4                                                                # tunnel
LR = (-6.5, 6.0, 30.0, 38.1); SH = (-12.5, -6.7, 30.6, 38.1); PR = (9.6, 16.4, 30.0, 38.1); H = 3.2          # locker room, showers, press room, ceiling
TEAM = (0xc8322a, 0x18284f, 0xfff1d6)
SKINS = (0xf0c39c, 0xd99a6c, 0x9a6238, 0x6a4024, 0xf6d6b8); HAIRS = (0x2b1a10, 0x5a3018, 0xd9a441, 0x8a8a90, 0x15161a); TOPS = (0xc8322a, 0xc8322a, 0xc8322a, 0x18284f, 0xfff1d6, 0xffc72e, 0x2f7fb8, 0x3f8f5a, 0xe0702a, 0x7a4fa8)


def m_():
    d = ML.m_()
    if 'turf1' not in d:
        d.setdefault('pinkx', plain('i_pinkx', 0xff8fc0, 0.5)); d.update(turf1=pbr('st_turf1', 'leafy_grass', 0.55, tint=0x4f8a3c, grey=True, nrm=1.3, dirt=0.12, ground=True), turf2=pbr('st_turf2', 'leafy_grass', 0.55, tint=0x76ad52, grey=True, nrm=1.3, dirt=0.12, ground=True), turf3=pbr('st_turf3', 'leafy_grass', 0.55, tint=0x3f7434, grey=True, nrm=1.3, dirt=0.12, ground=True), chalkl=plain('st_line', 0xf8f8f2, 0.85, bump=0.4, bscale=90), track=pbr('st_track', 'concrete_pavement', 0.45, tint=0xb8705a, grey=True, dirt=0.2, ground=True, wet=True),
                 conc=pbr('st_conc', 'concrete_wall_006', 0.4, tint=0xcfccc4, grey=True, dirt=0.2), wallb=pbr('st_brick', 'red_brick_03', 0.6, tint=0xc0553f, grey=True, nrm=1.2, dirt=0.2), sred=plain('st_red', 0xc8322a, 0.38, coat=0.3), snavy=plain('st_navy', 0x18284f, 0.4, coat=0.3), scream=plain('st_cream', 0xfff1d6, 0.45, coat=0.2), sgold=plain('st_gold', 0xffc72e, 0.35, coat=0.3), post=plain('st_post', 0xfafafa, 0.25, coat=0.5), netm=plain('st_net', 0xf4f4f4, 0.8), roofm=plain('st_roof', 0xe9ecee, 0.4, metal=0.2),
                 beam=plain('st_beam', 0x2a3a66, 0.4, metal=0.4), flood=glow('st_flood', 0xfff6e0, 26, 0.6, body=(0.95, 0.95, 0.92)), polyc=pane('st_polyc', (0.75, 0.9, 1.0), 0.05), foil=plain('st_foil', 0xdfe3e6, 0.3, metal=0.9), skinned=plain('st_ballw', 0xf7f7f4, 0.4, coat=0.4), ballk=plain('st_ballk', 0x17181c, 0.4, coat=0.4), floorl=pbr('st_floor', 'rubber_tiles', 0.7, tint=0x33456f, grey=True, dirt=0.1, rough=0.8), bluet=pbr('st_tile', 'long_white_tiles', 0.9, tint=0x9fd3e8, grey=True, dirt=0.05, rough=0.5))
    return d


# ------------------------------------------------------------------ things that move
def keyed(P, name, base, faces, mats_, mi, keys, loc=(0, 0, 0), rz=0.0):
    """Mesh object with shape keys: keys = {name: vertices}."""
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in base], [], faces); [me.materials.append(m) for m in mats_]; me.polygons.foreach_set('material_index', mi); me.update(); o = bpy.data.objects.new(f'{P.n}_{name}', me); put(o, P.c); o.location = P.w(loc); o.rotation_euler = (0, 0, math.radians(rz)); o.shape_key_add(name='Basis')
    for k, V in keys.items(): q = o.shape_key_add(name=k); q.data.foreach_set('co', np.asarray(V, np.float32).ravel()); q.value = 0
    return o


def net_points(sag=0.0, bulge=0.0, side=0.0, step=0.16):
    """The net as rows of threads: back sheet, roof, two sides, all hanging from the frame. bulge = how far a ball pushes the back out."""
    w, h, dt, db = GW / 2, GH, 0.75, GD; L = []
    ny = lambda z: dt + (db - dt) * (1 - z / h)                                   # depth of the net at height z (leaning back)
    def P(u, z, back=True):
        e = math.exp(-((u / 0.95) ** 2 + ((z - 1.35) / 0.75) ** 2)); s = math.sin(math.pi * min(1, max(0, z / h))) * math.cos(math.pi * u / (2 * w)); return (u + side * s, ny(z) + bulge * e + sag * s, z)
    nu, nz = round(2 * w / step), round(h / step)
    U, Z_ = np.linspace(-w, w, nu + 1), np.linspace(0.03, h, nz + 1)
    L += [[P(u, z) for z in Z_] for u in U] + [[P(u, z) for u in U] for z in Z_]
    nd = 5; D = np.linspace(0, dt, nd + 1); r = lambda u, y: (u, y, h - 0.10 * math.sin(math.pi * y / dt) * math.cos(math.pi * u / (2 * w)) * (1 + 3 * sag))
    L += [[r(u, y) for y in D] for u in U] + [[r(u, y) for u in U] for y in D[1:-1]]
    for s in (-1, 1): L += [[(s * w + s * (0.05 + side * s * 0.4) * math.sin(math.pi * q / 8) * math.sin(math.pi * z / h), ny(z) * q / 8, z) for q in range(9)] for z in Z_] + [[(s * w + s * (0.05 + side * s * 0.4) * math.sin(math.pi * q / 8) * math.sin(math.pi * z / h), ny(z) * q / 8, z) for z in Z_] for q in range(1, 8)]
    return L


def threads(L, r=0.0065):
    """Square threads along the given lines."""
    V, F = [], []
    for ln in L:
        A = np.array(ln); T = np.gradient(A, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; ref = np.array((0.31, 0.27, 0.91)) if abs(T[0][2]) < 0.8 else np.array((0.8, 0.6, 0.1)); a = np.cross(T, ref); a /= np.linalg.norm(a, axis=1)[:, None]; b = np.cross(T, a); n0 = len(V)
        for i in range(len(A)): V += [A[i] + r * a[i], A[i] + r * b[i], A[i] - r * a[i], A[i] - r * b[i]]
        for i in range(len(A) - 1):
            for k in range(4): F.append((n0 + 4 * i + k, n0 + 4 * i + (k + 1) % 4, n0 + 4 * i + 4 + (k + 1) % 4, n0 + 4 * i + 4 + k))
    return V, F


def goal(P, s):
    """Goal on the line y = s * PY, net behind it. Shape keys of the net: hit (a ball in the middle), left/right (swing), sag."""
    d = m_(); b = P.B('goal'); w = GW / 2; r = 0.062; [b.cyl((q * (w + r), 0, GH / 2 + r), r, GH + 2 * r, d['post'], 20) for q in (-1, 1)]; b.cyl((0, 0, GH + r), r, GW + 4 * r, d['post'], 20, 'x')
    for q in (-1, 1): b.pipe([(q * (w + r), 0.02, GH + r), (q * w, 0.75, GH), (q * w, GD, 0.04)], 0.026, d['post'], 10); b.bar((q * w, GD, 0.03), (q * w, 0.05, 0.03), 0.026, d['post'], 10)
    b.bar((-w, GD, 0.03), (w, GD, 0.03), 0.026, d['post'], 10); b.bar((-w, 0.75, GH), (w, 0.75, GH), 0.02, d['post'], 10); P.put(b, None, (0, s * PY, 0), 0 if s > 0 else 180)
    V, F = threads(net_points()); K = {k: threads(net_points(**q))[0] for k, q in dict(hit=dict(bulge=0.62, sag=0.05), left=dict(side=-0.12, sag=0.10), right=dict(side=0.12, sag=-0.06)).items()}; o = keyed(P, 'net_' + ('N' if s > 0 else 'S'), V, F, [d['netm']], [0] * len(F), K, (0, s * PY, 0), 0 if s > 0 else 180); o['net'] = s; return o


def net(o, t, hit=None):
    """Swing of a net at t seconds: a breath of wind, and the kick of a ball that lands at `hit`."""
    k = o.data.shape_keys.key_blocks; k['left'].value = max(0, 0.3 * math.sin(1.7 * t)); k['right'].value = max(0, 0.3 * math.sin(1.7 * t + math.pi)); q = 0 if hit is None or t < hit else t - hit; e = 0 if hit is None or t < hit else min(1, q / 0.1) * math.exp(-2.6 * max(0, q - 0.1)) * (math.cos(9 * max(0, q - 0.1)) * 0.75 + 0.25); k['hit'].slider_min = -1; k['hit'].value = e


def flag(P, name, loc, rz, w, h, m, pole=None, n=10):
    """Cloth on a pole (pole along z, cloth to local +x); keys a and b are two halves of one running wave."""
    X = np.linspace(0, w, n + 1); Z_ = np.linspace(0, h, 4); amp = lambda x: 0.16 * w * (x / w) ** 0.8; G = lambda ph: [(x * (0.95 if ph is not None else 1), 0 if ph is None else amp(x) * math.sin(2 * math.pi * x / (0.9 * w) - ph), z - 0.10 * h * (x / w) ** 2) for z in Z_ for x in X]; F = [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(3) for i in range(n)]
    two = isinstance(m, tuple); o = keyed(P, 'flag_' + name, G(None), F, list(m) if two else [m], [(i // 2) % 2 if two else 0 for j in range(3) for i in range(n)], dict(a=G(0), b=G(math.pi / 2)), loc, rz); o.data.shade_smooth(); o['flag'] = 1
    for k in o.data.shape_keys.key_blocks: k.slider_min = -1
    return o


def wave(o, t, v=6.5): k = o.data.shape_keys.key_blocks; k['a'].value = 0.8 * math.cos(v * t); k['b'].value = 0.8 * math.sin(v * t)


BX = [(-1, -1, -1), (1, -1, -1), (1, 1, -1), (-1, 1, -1), (-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1)]; BF = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]


def fan(rnd, scale):
    """One spectator standing at the origin, looking at local -y: list of (vertices, vertices with arms half up, vertices with arms up, material)."""
    top, sk, hr = rnd.choice(TOPS), rnd.choice(SKINS), rnd.choice(HAIRS); lg = rnd.choice((0x2a3a5c, 0x3a3a40, 0x6a5238, 0x4a6a8a)); s = scale; R = []; hw = rnd.uniform(0.18, 0.225)
    def box(c, e, m, R0=None): V = np.array([(c[0] + e[0] / 2 * p[0], c[1] + e[1] / 2 * p[1], c[2] + e[2] / 2 * p[2]) for p in BX]) * s; R.append((V, V, V, m))
    for q in (-1, 1): box((q * hw * 0.52, 0, 0.27), (hw * 0.86, 0.2, 0.54), lg); box((q * hw * 0.52, -0.04, 0.04), (hw * 0.9, 0.29, 0.08), 0xf0efe8)
    box((0, 0, 0.77), (2 * hw, 0.25, 0.48), top); box((0, -0.005, 1.17), (0.3, 0.28, 0.29), sk); box((0, 0.012, 1.32), (0.32, 0.3, 0.09), hr); box((0, 0.13, 1.2), (0.32, 0.06, 0.24), hr)
    [box((q * 0.07, -0.147, 1.2), (0.045, 0.012, 0.062), 0x17181c) for q in (-1, 1)]; box((0, -0.147, 1.095), (0.13, 0.012, 0.055), 0x7a1f1f); box((0, -0.15, 1.15), (0.04, 0.03, 0.04), sk); k = rnd.random()
    if k < 0.3: box((0, -0.01, 1.0), (0.34, 0.3, 0.075), TEAM[0]); box((0.09, -0.142, 0.86), (0.085, 0.035, 0.26), TEAM[2])
    elif k < 0.5: c = rnd.choice(TEAM[:2] + (0xffc72e,)); box((0, 0.0, 1.355), (0.335, 0.32, 0.1), c); box((0, -0.2, 1.33), (0.27, 0.14, 0.03), c)
    foam = rnd.random() < 0.08; W = {}
    for q in (-1, 1):
        A = []
        for deg in (12 + 10 * rnd.random(), 92, 166 - 14 * rnd.random()):
            a = math.radians(deg); u = np.array((q * math.sin(a), -0.1 if deg > 60 else -0.05, -math.cos(a))); u /= np.linalg.norm(u); v = np.array((math.cos(a) * q, 0, math.sin(a))); v -= u * (u @ v); v /= np.linalg.norm(v); w = np.cross(u, v); o = np.array((q * (hw + 0.045), 0, 0.95)); A.append((o, u, v, w))
        big = foam and q > 0; seg = ((0.0, 0.2, 0.105, top), (0.2, 0.43, 0.085, sk)) + (((0.4, 0.86, 0.2, 0xffc72e),) if big else ())
        for a0, a1, t, m in seg: V = [np.array([o + u * (a0 if p[2] < 0 else a1) + v * p[0] * t / 2 + w * p[1] * t / 2 * (0.5 if m == 0xffc72e and big and a0 > 0.3 else 1) for p in BX]) * s for o, u, v, w in A]; R.append((*V, m))
    return R


def crowd(P, seats, rnd, fill=0.8):
    """Fans in 20 sectors round the pitch, each split in two groups: one mesh per group with keys mid/up for the arms; the group hops as one object."""
    G = {}
    for i, (x, y, z, rz) in enumerate(seats):
        if rnd.random() > fill: continue
        a = math.degrees(math.atan2(y, x)) % 360; G.setdefault((int(a // 18), rnd.randrange(2)), []).append((x + rnd.uniform(-0.03, 0.03), y, z, rz + rnd.uniform(-12, 12), rnd.uniform(0.86, 1.12)))
    n = 0
    for (sec, half), L in sorted(G.items()):
        V, M, U, F, mi, cols = [], [], [], [], [], []
        for x, y, z, rz, sc in L:
            c, s = math.cos(math.radians(rz)), math.sin(math.radians(rz)); R = np.array(((c, s, 0), (-s, c, 0), (0, 0, 1))); T = np.array((x, y, z)); n += 1
            for v, m, u, col in fan(rnd, sc):
                k = len(V) * 8; [Q.append(q @ R + T) for Q, q in ((V, v), (M, m), (U, u))]; F += [tuple(k + i for i in f) for f in BF]; cols.index(col) if col in cols else cols.append(col); mi += [cols.index(col)] * 6
        fl = [np.concatenate(Q) for Q in (V, M, U)]; o = keyed(P, f'fans_{sec:02d}{"ab"[half]}', fl[0], F, [plain(f'st_fan_{c:06x}', c, 0.75, bump=0.2) for c in cols], mi, dict(mid=fl[1], up=fl[2])); o['fans'] = (sec, half); o['z0'] = o.location.z
    return n


def cheer(t, mood='calm', start=0.0, speed=1.0):
    """Crowd at t seconds. calm: some bob and clap; goal: everybody jumps with arms up from `start` on; ola: the wave runs round the ground."""
    for o in [q for q in bpy.data.objects if 'fans' in q]:
        sec, half = o['fans']; ph = 1.7 * sec + 2.4 * half; r = 0.05 * abs(math.sin(2.1 * t + ph)); arms = 0.12 + 0.1 * math.sin(1.3 * t + ph) + (0.5 if (sec + 3 * half) % 7 == int(t / 1.6) % 7 else 0) * abs(math.sin(math.pi * t / 1.6))
        if mood == 'goal' and t > start: e = min(1, (t - start - 0.05 * ((sec * 7 + half) % 5)) / 0.22); e = max(0, e); f = 5.6 + 0.5 * math.sin(ph); r = (1 - e) * r + e * 0.3 * abs(math.sin(f * (t - start) + ph)); arms = (1 - e) * arms + e * (0.9 + 0.1 * math.sin(9 * t + ph))
        if mood == 'ola': q = ((sec * 18 - 150 * speed * (t - start)) % 360) / 18; e = math.exp(-(min(q, 20 - q) / 1.25) ** 2); r = r * (1 - e) + 0.22 * e; arms = max(arms * (1 - e), e)
        o.location.z = o['z0'] + r; k = o.data.shape_keys.key_blocks; a = min(1, max(0, arms)); k['mid'].value = 1 - abs(2 * a - 1); k['up'].value = max(0, 2 * a - 1)


def alive(f0, f1, mood='calm', start=0.0, hit=None, fps=24, step=2):
    """Key crowd, nets and flags over a shot."""
    O = [o for o in bpy.data.objects if 'fans' in o or 'net' in o or 'flag' in o]
    for f in range(f0, f1 + step, step):
        t = (f - f0) / fps; cheer(t, mood, start); [net(o, t, hit if o['net'] > 0 else None) for o in O if 'net' in o]; [wave(o, t + 0.37 * i) for i, o in enumerate(O) if 'flag' in o]
        for o in O: 'fans' in o and o.keyframe_insert('location', index=2, frame=f); [k.keyframe_insert('value', frame=f) for k in o.data.shape_keys.key_blocks[1:]]


# ------------------------------------------------------------------ ground
def pitch(P):
    d = m_(); b = P.B('pitch'); n = 14; q = 2 * (PY + 1.2) / n
    for i in range(n): b.bz(-PX - 1.2, PX + 1.2, -PY - 1.2 + q * i, -PY - 1.2 + q * (i + 1), -0.12, 0.0, d[('turf1', 'turf2')[i % 2]], 0)
    b.bz(-OX + 0.02, OX - 0.02, -OS + 0.02, ON - 0.02, -0.14, -0.022, d['track'], 0); [b.box((s * (PX + 1.26), 0, -0.03), (0.12, 2 * PY + 2.64, 0.08), d['conc'], 0.01) for s in (-1, 1)]; [b.box((0, s * (PY + 1.26), -0.03), (2 * PX + 2.64, 0.12, 0.08), d['conc'], 0.01) for s in (-1, 1)]; P.put(b); b = P.B('lines'); w, z = d['chalkl'], 0.008; t = 0.055
    R = lambda x0, x1, y0, y1: b.bz(x0, x1, y0, y1, -0.01, z, w, 0)
    [R(s * PX - t, s * PX + t, -PY - t, PY + t) for s in (-1, 1)]; [R(-PX + t, PX - t, s * PY - t, s * PY + t) for s in (-1, 1)]; R(-PX + t, PX - t, -t, t)
    arc = lambda cx, cy, r, a0, a1, k=48: b.lathe((cx, cy, 0), [(r + t, -0.01), (r + t, z), (r - t, z), (r - t, -0.01)], w, k, caps=False, a0=math.radians(a0), a1=math.radians(a1))
    arc(0, 0, 3.6, 0, 180); arc(0, 0, 3.6, 180, 360); b.cyl((0, 0, 0.0), 0.13, 2 * z + 0.002, w, 20)
    for s in (-1, 1):
        for hw, dp in ((7.6, 6.4), (4.3, 2.4)): y = s * (PY - dp); R(-hw - t, hw + t, y - t, y + t); [R(q * hw - t, q * hw + t, *sorted((y + s * t, s * (PY - t)))) for q in (-1, 1)]
        b.cyl((0, s * (PY - 4.4), 0), 0.11, 2 * z + 0.002, w, 18); g = math.degrees(math.acos(2.0 / 3.0)); arc(0, s * (PY - 4.4), 3.0, -90 * s - g, -90 * s + g, 24)
        for q in (-1, 1): a = {(1, 1): 180, (-1, 1): 270, (-1, -1): 0, (1, -1): 90}[(q, s)]; arc(q * PX, s * PY, 0.7, a, a + 90, 12)
    P.put(b); rnd = random.Random(8); b = P.B('blades'); g3 = [d['turf1'], d['turf2'], d['turf3']]                                      # tufts of longer grass along the lines and round the goals
    spots = [(sx * PX, sy * PY, 0.16) for sx in (-1, 1) for sy in (-1, 1)] + [(sx * (GW / 2 + 0.06), sy * PY, 0.17) for sx in (-1, 1) for sy in (-1, 1)] + [(sx * GW / 2, sy * (PY + GD * q / 6), 0.1) for sx in (-1, 1) for sy in (-1, 1) for q in range(1, 7)] + [(-GW / 2 + GW * q / 22, sy * (PY + GD), 0.1) for sy in (-1, 1) for q in range(23)]
    for cx, cy, rr in spots:
        for _ in range(70 if rr > 0.15 else 34):
            x, y = cx + rnd.gauss(0, rr * 0.55), cy + rnd.gauss(0, rr * 0.55); a = rnd.uniform(0, 6.28); u = np.array((math.cos(a), math.sin(a), 0)) * 0.007; p = np.array((x, y, -0.004)); tip = (x + rnd.uniform(-0.03, 0.03), y + rnd.uniform(-0.03, 0.03), rnd.uniform(0.04, 0.10)); m = g3[rnd.randrange(3)]; b.tri([p - u, p + u, tip], m); b.tri([p + u, p - u, tip], m)
    P.put(b); [goal(P, s) for s in (-1, 1)]
    for x in (-1, 1):
        for y in (-1, 1): b = P.B('cornerpole'); b.cyl((0, 0, 0.75), 0.022, 1.5, d['sgold'], 12); b.ball((0, 0, 1.52), 0.035, d['sred'], 10, 7); P.put(b, None, (x * PX, y * PY, 0)); flag(P, f'c{x}{y}', (x * PX + 0.02, y * PY, 1.12), 35, 0.42, 0.34, (d['sred'], d['scream']))


def football(P, loc, name='ball', r=0.14):
    d = m_(); b = P.B(name); b.ball((0, 0, 0), r, d['skinned'], 28, 18); f = (1 + 5 ** 0.5) / 2
    for v in [q for s1 in (-1, 1) for s2 in (-1, 1) for q in ((0, s1, s2 * f), (s1, s2 * f, 0), (s2 * f, 0, s1))]:
        n = Vector(v).normalized(); a = n.orthogonal().normalized(); c = n.cross(a); C5 = [a * math.cos(i * 2 * math.pi / 5) + c * math.sin(i * 2 * math.pi / 5) for i in range(5)]; ring = [C5[i].lerp(C5[(i + 1) % 5], q / 4) for i in range(5) for q in range(4)]; at = lambda e, k: tuple((n + e * 0.40 * k).normalized() * (r * 1.008))
        for i in range(20):
            e, g = ring[i], ring[(i + 1) % 20]; b.tri([at(e, 0), at(e, 0.5), at(g, 0.5)], d['ballk']); b.quad([at(e, 0.5), at(e, 1), at(g, 1), at(g, 0.5)], d['ballk'])
    o = P.put(b, None, loc); o['movable'] = 1; return o


def adboards(P):
    """Knee-high boards round the grass, with gaps at the tunnel, the dugouts and the corners."""
    d = m_(); b = P.B('boards'); h = 0.72; k = 0; L = []; x = PX + 2.1; y = PY + 2.75
    for s in (-1, 1): L += [((s * x, -20.7 + 5.4 * i), -90 * s, 5.2) for i in range(9) if not (s < 0 and 2 <= i <= 6)]
    L += [((-10.4 + 5.2 * i, -y), 180, 5.0) for i in range(5)] + [((-10.4 + 5.2 * i, y), 0, 5.0) for i in range(3)]
    for (cx, cy), rz, w in L:
        b.push((cx, cy, 0), rz); b.box((0, 0.05, h / 2 + 0.03), (w, 0.06, h), d['dark'], 0.01); [b.box((q, 0.2, 0.18), (0.05, 0.32, 0.36), d['dark'], 0.01) for q in (-w * 0.35, w * 0.35)]; b.box((0, 0.05, h + 0.045), (w, 0.1, 0.04), d['chrome'], 0.008); b.pop(); c, s_ = math.cos(math.radians(rz)), math.sin(math.radians(rz)); P.pic(f'std_ad{k % 8}', (cx + 0.016 * s_, cy - 0.016 * c, h / 2 + 0.03), w - 0.03, w * 0.125 if w * 0.125 < h else h, rz, glow_=0.7); k += 1
    P.put(b)


# ------------------------------------------------------------------ stands
def stand(P, off, rz, L, z0, aisles, cols, name, roof=True, base=0.0, rail0=True):
    """Tier facing local -y; front at y = 0. z0 = height of the front walkway; base = underside (0: solid down to the ground). Returns seat positions."""
    d = m_(); b = P.B('stand_' + name); b.at((*off, 0), rz); seats = []; hw = L / 2; walk = 0.95; f = tf((*off, 0), rz); under = lambda z: -0.1 if base == 0 else base; ch = d['conc']
    b.bz(-hw, hw, 0, walk, under(0), z0, ch, 0); b.bz(-hw, hw, -0.03, 0.0, under(0) + 0.02, z0 - 0.02, d['snavy'], 0); b.bz(-hw, hw, -0.05, 0.12, z0 - 0.02, z0 + 0.02, d['scream'], 0.008)
    if rail0: [b.bar((-hw + L * i / round(L / 1.6), 0.05, z0), (-hw + L * i / round(L / 1.6), 0.05, z0 + 0.85), 0.018, d['steel'], 8) for i in range(round(L / 1.6) + 1)]; [b.bar((-hw, 0.05, z), (hw, 0.05, z), 0.018, d['steel'], 8) for z in (z0 + 0.45, z0 + 0.85)]
    X = [-hw] + sorted(aisles) + [hw]; aw = 1.1
    for i in range(ROWS):
        z = z0 + RISE * (i + 1); y0 = walk + PITCH * i; b.bz(-hw, hw, y0, y0 + PITCH, under(0) if base == 0 else max(base, z - 0.9), z, ch, 0)
        for a in aisles: b.bz(a - aw / 2, a + aw / 2, y0 - PITCH / 2, y0, z - RISE - 0.02, z - RISE / 2, ch, 0.004); b.bz(a - aw / 2, a + aw / 2, y0 - PITCH / 2, y0 - PITCH / 2 + 0.05, z - RISE / 2, z - RISE / 2 + 0.006, d['sgold'], 0); b.bz(a - aw / 2, a + aw / 2, y0, y0 + 0.05, z, z + 0.006, d['sgold'], 0)
        for j, (x0, x1) in enumerate(zip(X[:-1], X[1:])):
            x0 += aw / 2 if j else 0.25; x1 -= aw / 2 if j < len(X) - 2 else 0.25; n = int((x1 - x0) / 0.58); m = d[cols[j % len(cols)]]
            for k in range(n):
                x = (x0 + x1) / 2 + (k - (n - 1) / 2) * 0.58; yb = y0 + PITCH - 0.09
                b.box((x, yb - 0.05, z + 0.52), (0.45, 0.05, 0.5), m, 0.016, R=rotx(-0.1)); b.box((x, yb - 0.11, z + 0.46), (0.44, 0.07, 0.36), m, 0.02, R=rotx(-0.16)); b.box((x, yb - 0.1, z + 0.14), (0.06, 0.08, 0.28), d['dark'], 0)             # seats stand folded behind the fans
                seats.append((*f(x, y0 + 0.36, z), rz))
    yt = walk + PITCH * ROWS; zt = z0 + RISE * ROWS; b.bz(-hw, hw, yt, yt + 0.25, under(0) if base == 0 else base, zt + 1.1, d['wallb'], 0); b.bz(-hw - 0.04, hw + 0.04, yt - 0.05, yt + 0.3, zt + 1.1, zt + 1.2, d['scream'], 0.01)
    for a in aisles: [b.bar((a, walk + PITCH * i + 0.3, z0 + RISE * (i + 1)), (a, walk + PITCH * i + 0.3, z0 + RISE * (i + 1) + 0.9), 0.02, d['steel'], 8) for i in (1, 3, 5)]; b.bar((a, walk + PITCH + 0.3, z0 + 2 * RISE + 0.9), (a, walk + 5 * PITCH + 0.3, z0 + 6 * RISE + 0.9), 0.022, d['steel'], 8)
    if roof:
        n = round(L / 6.4); zr = zt + 3.6
        for i in range(n + 1):
            x = -hw + 0.12 + (L - 0.24) * i / n; b.box((x, yt - 0.02, (zt + zr) / 2), (0.2, 0.24, zr - zt), d['beam'], 0.012); b.prism([(yt + 0.2, zr - 0.35), (yt + 0.2, zr), (0.2, zr + 0.75), (0.2, zr + 0.62)], x - 0.06, x + 0.06, d['beam'], R=np.array(((0, 0, 1), (1, 0, 0), (0, 1, 0)), float)); b.bar((x, yt - 0.1, zr - 1.5), (x, yt - 2.6, zr + 0.18), 0.05, d['beam'], 8)
        k = int(L / 0.6)
        for i in range(k): x0, x1 = -hw - 0.1 + (L + 0.2) * i / k, -hw - 0.1 + (L + 0.2) * (i + 1) / k; b.prism([(yt + 0.45, zr - 0.03), (yt + 0.45, zr + 0.03), (0.0, zr + 0.85), (0.0, zr + 0.79)], x0, x1, (d['roofm'], d['sred'])[(i // 4) % 2], R=np.array(((0, 0, 1), (1, 0, 0), (0, 1, 0)), float))
        b.box((0, -0.03, zr + 0.78), (L + 0.24, 0.08, 0.34), d['snavy'], 0.012); [b.box((-hw + 1.6 + 3.2 * i, 0.5, zr + 0.62), (1.2, 0.16, 0.07), d['flood'], 0.01) for i in range(int(L / 3.2))]
    P.put(b, 'stand:' + name); return seats


def banner(P, k, x, y, z, rz, w=2.6): P.pic(f'std_ban{k}', (x, y, z), w, w * 0.22, rz, rough=0.9)


def tower(P, x, y, i, h=15.0):
    """Lattice mast with twelve lamps turned to the middle of the pitch."""
    d = m_(); b = P.B('tower'); a = math.degrees(math.atan2(0 - x, -(0 - y))); s = d['steel']; q = lambda z: 0.62 - 0.36 * z / h; b.box((0, 0, 0.2), (1.7, 1.7, 0.6), d['conc'], 0.03); C = ((1, 1), (-1, 1), (-1, -1), (1, -1))
    for c in C: b.bar((c[0] * q(0), c[1] * q(0), 0.4), (c[0] * q(h), c[1] * q(h), h), 0.06, s, 8)
    n = 11
    for j in range(n):
        z0, z1 = 0.5 + (h - 0.6) * j / n, 0.5 + (h - 0.6) * (j + 1) / n
        for c, e in zip(C, C[1:] + C[:1]): b.bar((c[0] * q(z1), c[1] * q(z1), z1), (e[0] * q(z1), e[1] * q(z1), z1), 0.028, s, 6); b.bar((c[0] * q(z0), c[1] * q(z0), z0), (e[0] * q(z1), e[1] * q(z1), z1), 0.024, s, 6)
    [b.bar((0.1 * e, -q(z) - 0.02, z), (0.1 * e, -q(z) - 0.02, z + 0.5), 0.012, d['sgold'], 5) for e in (-1.6, 1.6) for z in np.arange(0.8, h - 0.4, 0.5)]; [b.bar((-0.16, -q(z) - 0.02, z), (0.16, -q(z) - 0.02, z), 0.012, d['sgold'], 5) for z in np.arange(0.8, h - 0.1, 0.33)]
    b.box((0, -0.1, h + 0.05), (3.9, 1.0, 0.08), d['dark'], 0.01); [b.bar((e, -0.6, h + 0.1), (e, -0.6, h + 1.0), 0.02, s, 6) for e in (-1.9, 0, 1.9)]; b.push((0, -0.35, h + 1.4), R=rotx(math.radians(-24))); b.box((0, 0.12, 0.1), (3.9, 0.1, 2.5), d['dark'], 0.02)
    for r in range(3):
        for c in range(4): p = (-1.42 + 0.95 * c, 0, -0.72 + 0.82 * r); b.cyl((p[0], -0.02, p[2]), 0.39, 0.22, d['foil'], 22, 'y'); b.cyl((p[0], -0.135, p[2]), 0.34, 0.02, d['flood'], 22, 'y')
    b.pop(); P.put(b, None, (x, y, 0), a); P.light('SPOT', (x * 0.96, y * 0.96, h + 1.4), 5200, 0xfff4e2, 0.7, aim=(x * -0.12, y * -0.05, 0), spot=74, night_only=True)


def scoreboard(P):
    d = m_(); b = P.B('score'); y, z, w, h = -OS + 0.55, 8.6, 9.6, 4.8
    for s in (-1, 1): b.box((s * 3.4, -OS + 0.05, 4.4), (0.34, 0.34, 9.0), d['beam'], 0.02); [b.bar((s * 3.4, -OS + 0.05, q), (s * 3.4 - s * 1.4, -OS + 0.05, q + 1.2), 0.06, d['beam'], 8) for q in (4.6,)]
    b.box((0, y - 0.25, z), (w + 0.5, 0.42, h + 0.5), d['snavy'], 0.05); [b.box((0, y - 0.02, z + s * (h / 2 + 0.13)), (w + 0.5, 0.1, 0.24), d['sred'], 0.02) for s in (-1, 1)]; [b.box((s * (w / 2 + 0.13), y - 0.02, z), (0.24, 0.1, h + 0.5), d['sred'], 0.02) for s in (-1, 1)]; [b.ball((-w / 2 + w * i / 24, y + 0.05, z + s * (h / 2 + 0.13)), 0.05, d['warmb'], 8, 6) for i in range(25) for s in (-1, 1)]
    b.box((0, y - 0.05, z + h / 2 + 0.62), (4.2, 0.2, 0.62), d['sred'], 0.03); P.put(b); P.text('BRICKS FC', (0, y + 0.07, z + h / 2 + 0.44), 0.5, d['scream'], 180, extrude=0.03); o = P.pic('std_score0', (0, y - 0.03, z), w, h, 180, glow_=1.6); o['score'] = 0; o.name = 'stadium_score'
    from .inside import imgmat
    [o.data.materials.append(imgmat(f'std_score{k}', 1.6, 0.5)) for k in (1, 2, 3)]


def score(k): bpy.data.objects['stadium_score'].data.polygons[0].material_index = k


def dugout(P, x, y, name, m):
    """Covered bench: curved clear roof, six bucket seats, bottles, a bag of balls. Opens to local -y = the pitch (+x)."""
    d = m_(); b = P.B('dugout'); w = 5.0; pf = [(0.62, 0.0), (0.62, 0.9), (0.56, 1.5), (0.36, 1.95), (0.02, 2.24), (-0.4, 2.38), (-0.72, 2.4)]
    for (y0, z0), (y1, z1) in zip(pf[:-1], pf[1:]): b.quad([(w / 2, y0, z0), (-w / 2, y0, z0), (-w / 2, y1, z1), (w / 2, y1, z1)], d[m] if z0 < 0.8 else d['polyc'])
    for i in range(6): X = -w / 2 + w * i / 5; b.pipe([(X, a + 0.02, c) for a, c in pf], 0.028, d['post'], 8)
    for s in (-1, 1): b.prism([(a, c) for a, c in pf] + [(-0.3, 0.0)], *sorted((s * w / 2, s * (w / 2 + 0.012))), d['polyc'], R=np.array(((0, 0, 1), (1, 0, 0), (0, 1, 0)), float))
    b.box((0, 0.05, 0.03), (w, 1.35, 0.1), d['conc'], 0.01); b.box((0, -0.74, 2.36), (w + 0.1, 0.07, 0.22), d[m], 0.012); b.box((0, 0.3, 0.3), (w - 0.3, 0.1, 0.08), d['dark'], 0.01); [b.box((q, 0.3, 0.18), (0.08, 0.34, 0.22), d['dark'], 0.01) for q in (-1.9, 0, 1.9)]
    f = tf((x, y, 0), 90)
    for i in range(6): X = -2.05 + 0.82 * i; b.box((X, 0.14, 0.48), (0.62, 0.52, 0.09), d['sred' if m == 'snavy' else 'snavy'], 0.04); b.box((X, 0.42, 0.84), (0.62, 0.09, 0.7), d['sred' if m == 'snavy' else 'snavy'], 0.04, R=rotx(-0.12)); [b.box((X + s * 0.3, 0.2, 0.62), (0.05, 0.38, 0.24), d['sred' if m == 'snavy' else 'snavy'], 0.02) for s in (-1, 1)]; P.snap('sit', f(X, 0.1, 0.525), 90, 0.525, note='dugout seat')
    for i, X in enumerate((-2.42, -1.64, 0.02, 1.66)): bottle(b, X, -0.42 + 0.06 * (i % 2), 0.08, d['blue'] if i % 2 else d['whiteP'], 0.24, 0.035)
    P.put(b, None, (x, y, 0), 90); P.text(name, f(0, -0.785, 2.31), 0.13, d['scream'], 90, extrude=0.004)


# ------------------------------------------------------------------ rooms under the main stand
def jersey(P, loc, rz, num, m, name=None, s=1.0):
    """Shirt on a hanger, front to local -y."""
    d = m_(); b = P.B('jersey'); c = d[m] if isinstance(m, str) else m; w = d['scream'] if m != 'scream' else d['snavy']; b.box((0, 0, -0.42 * s), (0.5 * s, 0.09, 0.66 * s), c, 0.03); [b.box((q * 0.31 * s, 0, -0.24 * s), (0.2 * s, 0.085, 0.3 * s), c, 0.025, R=roty(q * -0.42)) for q in (-1, 1)]; [b.box((q * 0.375 * s, 0, -0.38 * s), (0.2 * s, 0.09, 0.035 * s), w, 0.006, R=roty(q * -0.42)) for q in (-1, 1)]; b.torus((0, 0, -0.09 * s), 0.085 * s, 0.014, w, 20, 6); b.pipe([(0.2 * s, 0, -0.1), (0, 0, -0.03), (-0.2 * s, 0, -0.1)], 0.008, d['chrome'], 6); b.pipe([(0, 0, -0.03), (0, 0, 0.02), (0.02, 0, 0.045), (0, 0, 0.06)], 0.006, d['chrome'], 6); P.put(b, None, loc, rz)
    f = tf(loc, rz); P.text(str(num), f(0, -0.05, -0.56 * s), 0.27 * s, w, rz, extrude=0.004); name and P.text(name, f(0, -0.05, -0.24 * s), 0.075 * s, w, rz, extrude=0.003)


def cubby(P, x, y, rz, w, team, i):
    """Open wooden stall: shelf, hooks, shirt, bench box, shoes; the joke hangs with the owner's things."""
    d = m_(); name, num, extra = team; b = P.B('cubby'); dp, h = 0.55, 2.25; o = d['woodl']; [b.bz(*sorted((s * w / 2, s * (w / 2 - 0.035))), -dp, 0, 0, h, o, 0.004) for s in (-1, 1)]; b.bz(-w / 2, w / 2, -0.02, 0, 0, h, d['snavy'], 0); b.bz(-w / 2 + 0.035, w / 2 - 0.035, -dp, -0.02, 1.84, 1.87, o, 0.004); b.bz(-w / 2, w / 2, -dp - 0.02, 0, h, h + 0.05, o, 0.006); b.bz(-w / 2 + 0.035, w / 2 - 0.035, -dp - 0.22, -0.02, 0.38, 0.46, o, 0.01); b.bz(-w / 2 + 0.05, w / 2 - 0.05, -dp - 0.12, -dp - 0.1, 0.02, 0.38, d['snavy'], 0); b.box((0, -dp + 0.02, 2.05), (w - 0.09, 0.03, 0.2), d['sred'], 0.006)
    [b.pipe([(q, -0.03, 1.7), (q, -0.1, 1.68), (q, -0.12, 1.73)], 0.009, d['brass'], 6) for q in (-w * 0.33, w * 0.33)]; b.box((-w * 0.3, -0.28, 1.95), (0.2, 0.3, 0.14), d['whiteP'], 0.03); b.box((-w * 0.3, -0.28, 2.05), (0.2, 0.3, 0.05), d[('blue', 'yellow', 'green')[i % 3]], 0.02); f = tf((x, y, 0), rz)
    sneaker(b, w * 0.2, -dp - 0.05, 0.463, d[('yellow', 'red', 'blue', 'whiteP')[i % 4]], 0.3, 90 + 8); sneaker(b, w * 0.02, -dp - 0.05, 0.463, d[('yellow', 'red', 'blue', 'whiteP')[i % 4]], 0.3, 86)
    if extra == 'mirror': b.box((w * 0.31, -0.3, 1.02), (0.22, 0.03, 0.9), d['sgold'], 0.01); b.box((w * 0.31, -0.32, 1.02), (0.18, 0.012, 0.84), d['mirror'], 0); [b.ball((w * 0.31 + q, -0.33, 1.49 - 0.0), 0.022, d['warmb'], 8, 6) for q in (-0.08, 0, 0.08)]
    if extra == 'pillow': b.ball((0.18 * w, -0.32, 1.98), 0.16, d['whiteP'], 16, 10, 0.55); b.box((w * 0.3, -0.3, 0.5), (0.3, 0.3, 0.08), d['teal'], 0.035)
    if extra == 'ice': b.box((w * 0.28, -0.32, 0.58), (0.26, 0.3, 0.24), d['blue'], 0.03); b.box((w * 0.28, -0.32, 0.72), (0.28, 0.32, 0.05), d['whiteP'], 0.015)
    if extra == 'yarn': [b.ball((w * 0.26 + 0.12 * q, -0.4, 0.54 + 0.1 * (q == 0)), 0.085, d[c], 14, 10) for q, c in ((-1, 'pinkx'), (0, 'yellow'), (1, 'teal'))]
    if extra == 'plate': [b.cyl((w * 0.3, -0.4 + 0.07 * q, 0.68), 0.21, 0.05, d['blackrub'], 26, 'y') for q in range(3)]
    if extra == 'price': b.box((w * 0.3, -0.45, 0.6), (0.3, 0.03, 0.26), d['yellow'], 0.01, R=rotx(-0.2))
    P.put(b, None, (x, y, 0), rz); jersey(P, f(-0.02, -0.16, 1.64), rz, num, 'sred', None, min(1.0, (w - 0.2) / 0.78)); P.text(name, f(0, -dp - 0.0, 2.015), min(0.11, 1.5 * (w - 0.14) / max(4, len(name)) ), d['scream'], rz, extrude=0.003)
    extra == 'price' and [P.text(t, f(w * 0.3, -0.468 + 0.0, z), 0.075, d['cblk'], rz, extrude=0.002) for t, z in (('RENT', 0.635), ('$5/MIN', 0.545))]
    P.snap('sit', f(0, -dp + 0.05, 0.46), rz, 0.46, note='locker bench'); return f


TEAMN = [('BRUTUS', 99, 'plate'), ('BIX', '1/2', 'price'), ('GRANDMA', 82, 'yarn'), ('CRIS', 7, 'mirror'), ('LEO', 10, 'pillow'), ('NEY', 10, 'ice'), ('TONY', 8, None), ('OOPS', 0, None), ('SPIDER KID', 8, None), ('KAKAREKO', 9, None), ('LEO (SPARE)', 10, 'pillow')]


def rooms(P, rnd):
    d = m_(); F = P.room('locker', *LR, H); T = P.room('tunnel', T0, T1, 28.85, 38.3, H); S = P.room('shower', *SH, H); R = P.room('press', *PR, H); k = dict(base=d['cblk'], crown=d['scream'])
    L1 = [(0, 1.1, d['snavy'], 0), (1.1, 1.16, d['sgold'], 0.012), (1.16, H, d['cream'], 0)]; dl, dp_, ds = 34.6, 32.4, 32.2
    F.wall('N', L1, t=0.1, sockets=(5.2,), **k); F.wall('S', L1, t=0.1, sockets=(3.0,), **k); F.wall('E', L1, holes=[(dl - 0.7, dl + 0.7, 0, 2.72)], t=0.1, case=d['sred'], switches=(dl - 1.1,), **k); F.wall('W', L1, holes=[(ds - 0.7, ds + 0.7, 0, 2.72)], t=0.1, case=d['sred'], **k)
    L2 = [(0, 0.9, d['sred'], 0), (0.9, 0.98, d['scream'], 0.012), (0.98, H, d['snavy'], 0)]; T.wall('W', L2, holes=[(dl - 0.7, dl + 0.7, 0, 2.72)], t=0.1, case=d['sred'], base=d['cblk']); T.wall('E', L2, holes=[(dp_ - 0.7, dp_ + 0.7, 0, 2.72)], t=0.1, case=d['sred'], base=d['cblk'])
    L3 = [(0, H, d['bluet'], 0)]; [S.wall(q, L3, t=0.1, base=d['cblk']) for q in 'NSW']; S.wall('E', L3, holes=[(ds - 0.7, ds + 0.7, 0, 2.72)], t=0.1, base=d['cblk'])
    L4 = [(0, H, d['cream'], 0)]; [R.wall(q, L4, t=0.1, sockets=(33.0,) if q == 'E' else (), **k) for q in 'NSE']; R.wall('W', L4, holes=[(dp_ - 0.7, dp_ + 0.7, 0, 2.72)], t=0.1, case=d['sred'], **k)
    b = P.B('floors'); b.bz(LR[0] - 0.12, LR[1] + 0.12, LR[2], LR[3], -0.03, 0.0, d['floorl'], 0); b.bz(T0 - 0.1, T1 + 0.1, 28.6, 38.5, -0.02, 0.004, d['turf1'], 0); b.bz(SH[0], SH[1] + 0.1, SH[2], SH[3], -0.03, 0.002, d['bluet'], 0); b.bz(PR[0] - 0.1, PR[1], PR[2], PR[3], -0.03, 0.002, d['carpet'], 0); P.put(b)
    c = P.B('ceil'); [c.bz(q[0] - 0.02, q[1] + 0.02, q[2] - 0.02, q[3] + 0.02, H, H + 0.02, d['ceil'], 0) for q in (LR, SH, PR, (T0, T1, 28.7, 38.4))]
    for x in (-4.4, -0.3, 3.8): tubes(P, c, x, 34.0, H, 2.4, 'x', 330)
    for y in (31.0, 34.0, 37.0): tubes(P, c, 7.8, y, H, 1.4, 'x', 120)
    tubes(P, c, -9.6, 34.4, H, 1.8, 'x', 300); [tubes(P, c, 13.0, y, H, 1.6, 'x', 230) for y in (32.0, 35.4)]; ceiling_bits(c, [(-2.2, 32), (2.0, 36), (12, 34)], H); P.put(c, 'rooms:C')
    door(P, F, 'E', dl, 1.4, 2.72, 'steel', d['snavy'], 0, 1, 'changing'); door(P, R, 'W', dp_, 1.4, 2.72, 'steel', d['snavy'], 0, -1, 'press')
    for t, x, y, rz, s in (('LOCKER ROOM', T0 + 0.02, dl, 90, 0.17), ('PRESS', T1 - 0.02, dp_, -90, 0.2)): P.text(t, (x, y, 2.93), s, d['sgold'], rz, extrude=0.008)
    P.text('SMILE. THEN RUN.', (T0 + 0.02, 31.2, 1.75), 0.34, d['scream'], 90, extrude=0.008); [P.pic(f'std_p{i + 1}', (T1 - 0.02, y, 1.7), 0.92, 1.3, -90, frame=d['sgold']) for i, y in enumerate((34.8, 36.2, 37.6))]
    # ---- locker room: eight stalls, a big table, tactics board, kit trunk, ball bag
    W = [1.72, 0.92, 1.1, 1.3, 1.2]; x = LR[0] + 0.55
    for i, w in enumerate(W): cubby(P, x + w / 2, LR[3], 0, w, TEAMN[i], i); x += w + 0.24
    for i, w in enumerate((1.15, 1.15, 1.15)): cubby(P, x + w / 2, LR[3], 0, w, TEAMN[5 + i], 5 + i); x += w + 0.24
    x = LR[0] + 2.0
    for i, w in enumerate((1.15, 1.15, 1.15)): cubby(P, x + w / 2, LR[2], 180, w, TEAMN[8 + i], 8 + i); x += w + 0.24
    P.text('THIS IS (PROBABLY)', (LR[1] - 0.02, 36.6, 2.35), 0.24, d['sred'], -90, extrude=0.01); P.text('OUR HOUSE', (LR[1] - 0.02, 36.6, 1.85), 0.42, d['sred'], -90, extrude=0.012)
    b = P.B('emblem'); b.cyl((0.6, 34.0, 0.002), 1.9, 0.004, d['scream'], 64); b.cyl((0.6, 34.0, 0.0035), 1.78, 0.005, d['sred'], 64); [b.box((0.6 + 0.86 * (i - 0.5 * (j % 2)), 34.0 - 0.9 + 0.62 * j, 0.0075), (0.8, 0.52, 0.003), d['scream'], 0) for j in range(4) for i in ((0, 1) if j % 2 else (-1, 0, 1))]; P.put(b)
    b = P.B('physio'); px, py = 4.1, 32.5; b.box((px, py, 0.74), (0.72, 1.9, 0.09), d['sgold'], 0.03); b.box((px, py + 0.72, 0.81), (0.5, 0.34, 0.09), d['whiteP'], 0.035); [b.bar((px + sx * 0.28, py + sy * 0.8, 0.7), (px + sx * 0.28, py + sy * 0.8, 0.02), 0.025, d['chrome'], 10) for sx in (-1, 1) for sy in (-1, 1)]; [b.bar((px + sx * 0.28, py - 0.8, 0.2), (px + sx * 0.28, py + 0.8, 0.2), 0.016, d['chrome'], 8) for sx in (-1, 1)]; b.box((px, py - 0.1, 0.27), (0.5, 0.7, 0.13), d['whiteP'], 0.02); b.box((px, py - 0.1, 0.34), (0.16, 0.05, 0.004), d['teal'], 0); b.box((px, py - 0.1, 0.34), (0.05, 0.16, 0.0045), d['teal'], 0); P.put(b)
    b = P.B('icebath'); qx, qy = -4.9, 33.1; b.lathe((qx, qy, 0), [(0.0005, 0.12), (0.5, 0.12), (0.56, 0.72), (0.62, 0.74), (0.62, 0.68), (0.57, 0.0), (0.0005, 0.0)], d['blue'], 36); b.cyl((qx, qy, 0.6), 0.535, 0.02, d['water'], 32); q_ = random.Random(3); [b.box((qx + q_.uniform(-0.34, 0.34), qy + q_.uniform(-0.34, 0.34), 0.62), (0.1, 0.1, 0.08), d['whiteP'], 0.02, rz=q_.uniform(0, 90)) for _ in range(16)]; P.put(b); P.text('ICE BATH', (qx, qy - 0.62, 0.42), 0.13, d['scream'], 0, extrude=0.003); P.text('(SOUP FRIDAY)', (qx, qy - 0.612, 0.3), 0.06, d['scream'], 0, extrude=0.003)
    b = P.B('table'); tx, ty = 0.6, 34.0; b.box((tx, ty, 0.8), (2.6, 1.0, 0.06), d['woodl'], 0.015); [b.box((tx + sx * 1.15, ty + sy * 0.38, 0.385), (0.08, 0.08, 0.77), d['snavy'], 0.008) for sx in (-1, 1) for sy in (-1, 1)]
    for i in range(12): bottle(b, tx - 0.95 + 0.14 * (i % 6), ty - 0.2 + 0.16 * (i // 6), 0.83, d[('blue', 'whiteP')[i % 2]], 0.24, 0.035)
    [b.box((tx + 0.35, ty + 0.1, 0.84 + 0.035 * i), (0.42, 0.28, 0.032), d[('whiteP', 'sred', 'scream')[i % 3]], 0.012) for i in range(6)]; [b.cyl((tx + 0.95 + 0.11 * i, ty - 0.25, 0.86), 0.045, 0.05, d['whiteP'], 16) for i in range(2)]; [b.ball((tx + 0.8 + 0.17 * (i % 3), ty + 0.2 + 0.05 * (i // 3), 0.885 + 0.09 * (i // 3)), 0.06, d[('orange', 'yellow')[i // 3]] if 'orange' in d else d['yellow'], 12, 8) for i in range(5)]; P.put(b)
    b = P.B('tactics'); bx, by = LR[0] + 0.05, 35.6; b.box((LR[0] + 0.03, by, 1.65), (0.05, 2.5, 1.62), d['steel'], 0.012); P.put(b); P.pic('std_tactics', (LR[0] + 0.062, by, 1.67), 2.34, 1.5, 90); b = P.B('pens'); b.box((LR[0] + 0.1, by, 0.87), (0.1, 1.2, 0.02), d['steel'], 0.004); [b.bar((LR[0] + 0.1, by - 0.4 + 0.2 * i, 0.892), (LR[0] + 0.1, by - 0.28 + 0.2 * i, 0.892), 0.011, d[c], 8) for i, c in enumerate(('red', 'blue', 'cblk', 'green'))]; P.put(b); P.pic('std_rules', (4.9, LR[2] + 0.02, 1.75), 0.8, 1.12, 180, frame=d['woodd']); P.snap('stand', (LR[0] + 0.9, by, 0), 90, note='tactics board')
    b = P.B('kit'); b.box((3.6, 30.62, 0.36), (1.1, 0.62, 0.66), d['snavy'], 0.02); [b.box((3.6 + q, 30.62, 0.36), (0.04, 0.64, 0.68), d['chrome'], 0.006) for q in (-0.5, 0, 0.5)]; b.box((3.6, 30.94, 0.5), (0.14, 0.03, 0.09), d['chrome'], 0.006); P.put(b); P.text('SPARE KNEES', (3.32, 30.945, 0.3), 0.085, d['scream'], 180, extrude=0.002)
    b = P.B('ballbag'); [b.torus((-5.55, 30.65, 0.1 + 0.2 * i), 0.36 - 0.02 * i, 0.012, d['netm'], 24, 6) for i in range(5)]; [b.bar((-5.55 + 0.37 * math.cos(a), 30.65 + 0.37 * math.sin(a), 0.05), (-5.55 + 0.28 * math.cos(a), 30.65 + 0.28 * math.sin(a), 0.92), 0.01, d['netm'], 5) for a in np.arange(0, 6.28, 0.45)]; P.put(b)
    for i, p in enumerate(((-5.7, 30.55), (-5.4, 30.55), (-5.55, 30.82), (-5.68, 30.72), (-5.42, 30.7))): o = football(P, (*p, 0.145 + (0.24 if i > 2 else 0)), 'bagball'); o['held'] = o['nest'] = 1
    clk = P.B('clock'); clk.at((LR[1] - 0.02, 32.4, 2.6), -90); clock_(clk, 0.0, 0.2, None, 3, 45); P.put(clk)
    # ---- showers
    for i, y in enumerate((31.9, 33.6, 35.3, 37.0)):
        b = P.B('shower'); b.at((SH[0], y, 0), 90); b.box((0, -0.03, 1.15), (0.24, 0.05, 0.2), d['chrome'], 0.012); [b.cyl((q, -0.08, 1.15), 0.035, 0.05, d[c], 14, 'y') for q, c in ((-0.07, 'red'), (0.07, 'blue'))]; b.pipe([(0, -0.03, 1.25), (0, -0.04, 2.66), (0, -0.12, 2.78), (0, -0.42, 2.78)], 0.016, d['chrome'], 10); b.lathe((0, -0.45, 2.70), [(0.12, 0), (0.12, 0.025), (0.02, 0.07)], d['chrome'], 24); b.cyl((0, -0.5, 0.004), 0.08, 0.008, d['steel'], 20); b.box((0.34, -0.06, 1.3), (0.24, 0.1, 0.02), d['chrome'], 0.004); bottle(b, 0.28, -0.06, 1.31, d[('green', 'pinkx', 'yellow', 'blue')[i]], 0.18, 0.03); b.box((0.4, -0.06, 1.325), (0.08, 0.05, 0.03), d[('pinkx', 'whiteP')[i % 2]], 0.01); P.put(b); P.snap('stand', (SH[0] + 0.8, y, 0), 90, note='shower')
        if i < 3: b = P.B('stall'); b.bz(SH[0], SH[0] + 1.5, y + 0.83, y + 0.87, 0.15, 2.0, d['snavy'], 0.006); b.bar((SH[0] + 1.48, y + 0.85, 0), (SH[0] + 1.48, y + 0.85, 2.1), 0.02, d['chrome'], 8); P.put(b)
    for i, y in enumerate((30.75, 33.0, 34.55, 36.4)): drape(P, y, y + (0.38, 0.36, 0.40, 0.36)[i], SH[0] + 1.62, 2.72, 0.18, d[('scream', 'sgold')[i % 2]], 'y', name='showercurtain')
    sb = P.B('sinks'); [(sink(sb, -8.6 + 1.0 * (i - 0.5), SH[3] - 0.3, 0.8, 0.5, 0.88, 1), sb.box((-8.6 + 1.0 * (i - 0.5), SH[3] - 0.012, 1.72), (0.78, 0.02, 0.9), d['chrome'], 0.006), sb.box((-8.6 + 1.0 * (i - 0.5), SH[3] - 0.026, 1.72), (0.72, 0.01, 0.84), d['mirror'], 0)) for i in range(2)]; [sb.bz(*q, 1.18, 1.3, d['sgold'], 0) for q in ((SH[0], SH[0] + 0.006, SH[2], SH[3]), (SH[0], -9.8, SH[3] - 0.006, SH[3]))]; P.put(sb)
    b = P.B('showerrail'); b.bar((SH[0] + 1.62, 30.62, 2.76), (SH[0] + 1.62, 38.08, 2.76), 0.014, d['chrome'], 8); P.put(b)
    b = P.B('towels'); [b.box((SH[1] - 0.05, 34.6 + 0.62 * i, 1.35), (0.05, 0.46, 0.8), d[('sred', 'scream', 'snavy', 'sgold')[i]], 0.016) for i in range(4)]; b.bar((SH[1] - 0.05, 34.2, 1.77), (SH[1] - 0.05, 36.9, 1.77), 0.014, d['chrome'], 8); b.box((-9.0, 33.4, 0.02), (0.09, 0.06, 0.03), d['pinkx'], 0.012); P.put(b); wet_sign(P, (-8.4, 34.3, 0), 60)
    # ---- press room: stage with three seats, a bush of microphones, chairs, camera
    b = P.B('stage'); b.box((13.0, 37.2, 0.1), (6.2, 1.75, 0.2), d['snavy'], 0.012); b.box((13.0, 36.62, 0.62), (3.6, 0.07, 0.82), d['sred'], 0.01); b.box((13.0, 36.86, 1.04), (3.8, 0.62, 0.05), d['woodl'], 0.012); [b.box((13 + s * 1.8, 36.9, 0.6), (0.06, 0.5, 0.82), d['sred'], 0.01) for s in (-1, 1)]
    for i, (dx, c) in enumerate(((-0.36, 'red'), (-0.24, 'blue'), (-0.12, 'yellow'), (0, 'green'), (0.12, 'teal'), (0.24, 'pinkx'), (0.36, 'whiteP'))): x = 13.0 + dx; b.cyl((x, 36.78, 1.075), 0.04, 0.02, d['cblk'], 14); b.bar((x, 36.78, 1.08), (x * 0.97 + 13 * 0.03, 36.92, 1.32), 0.007, d['cblk'], 6); b.ball((x * 0.97 + 13 * 0.03, 36.94, 1.35), 0.034, d['cblk'], 12, 8); b.box((x * 0.98 + 13 * 0.02, 36.885, 1.27), (0.06, 0.06, 0.05), d[c], 0.006)
    [glass_(b, 13 + q, 36.8, 1.065, d['water'], 0.13, 0.034) for q in (-1.2, 1.2)]; P.put(b); P.pic('std_press', (13.0, PR[3] - 0.03, 1.78), 4.5, 2.62, 0); P.text('QUESTIONS? NO.', (13.0, 36.575, 0.62), 0.24, d['scream'], 0, extrude=0.006)
    for x in (11.85, 13.0, 14.15): chair(P, (x, 37.42, 0.2), 0, 'woodd', 'leather', 0.5)
    b = P.B('presswall'); b.box((PR[1] - 0.04, 33.0, 1.75), (0.06, 1.7, 1.0), d['cblk'], 0.015); P.put(b); P.pic('std_score2', (PR[1] - 0.075, 33.0, 1.75), 1.6, 0.8, -90, glow_=0.9); b = P.B('plants'); pot(b, 10.1, 30.5, 0, 1.2, 'bush', 5); pot(b, 16.0, 30.45, 0, 1.0, 'bush', 9); [b.pipe([(15.75, 34.6, 0.012), (15.2, 34.2, 0.012), (14.6, 35.6, 0.012), (15.3, 36.2, 0.012)], 0.012, d['cblk'], 6)]; P.put(b); P.pic('std_p3', (PR[1] - 0.02, 31.2, 1.75), 0.8, 1.13, -90, frame=d['sgold'])
    for r in range(2):
        for i in range(4): chair(P, (11.1 + 1.2 * i, 33.6 - 1.15 * r, 0), 180, 'woodd', 'leather2', 0.46)
    b = P.B('camera'); cx, cy = 15.75, 34.6; [b.bar((cx, cy, 1.25), (cx + 0.36 * math.cos(a), cy + 0.36 * math.sin(a), 0.01), 0.016, d['cblk'], 8) for a in (0.4, 2.5, 4.6)]; b.push((cx, cy, 1.4), 35); b.box((0, 0, 0), (0.2, 0.42, 0.24), d['cblk'], 0.02); b.cyl((0, 0.3, 0.0), 0.085, 0.2, d['cblk'], 22, 'y'); b.cyl((0, 0.405, 0.0), 0.07, 0.01, d['water'], 22, 'y'); b.box((0.14, -0.08, 0.05), (0.03, 0.2, 0.14), d['greyp'], 0.006); b.ball((0.06, 0.18, 0.135), 0.014, d['led_r'], 8, 6); b.pop(); P.put(b)


def snackbar(P, rnd):
    """Kiosk in the north-west corner, open to the pitch side (-y)."""
    d = m_(); x0, x1, y0, y1 = -23.0, -17.4, 34.4, 38.1; b = P.B('kiosk'); h = 3.0; b.bz(x0, x1, y0, y1, -0.02, 0.012, d['tilew'], 0); b.bz(x0, x1, y1 - 0.08, y1, 0, h, d['tilew'], 0); [b.bz(*q, y0, y1, 0, h, d['sred'], 0) for q in ((x0, x0 + 0.08), (x1 - 0.08, x1))]; b.bz(x0, x1, y0, y0 + 0.08, 0, 0.98, d['sred'], 0); [b.box((x0 + 0.35 + 0.7 * i, y0 - 0.012, 0.52), (0.5, 0.03, 0.6), d['scream'], 0.01) for i in range(8)]; b.bz(x0 - 0.05, x1 + 0.05, y0 - 0.24, y0 + 0.42, 0.98, 1.04, d['steel'], 0.012)
    b.bz(x0 - 0.1, x1 + 0.1, y0 - 0.15, y1 + 0.1, h, h + 0.12, d['snavy'], 0.02); n = 14; w = (x1 - x0 + 0.3) / n
    for i in range(n): X = x0 - 0.15 + w * i; b.quad([(X, y0 - 0.95, 2.42), (X + w, y0 - 0.95, 2.42), (X + w, y0 - 0.02, 2.95), (X, y0 - 0.02, 2.95)], d[('sred', 'scream')[i % 2]]); b.quad([(X + w, y0 - 0.95, 2.41), (X, y0 - 0.95, 2.41), (X, y0 - 0.02, 2.94), (X + w, y0 - 0.02, 2.94)], d[('sred', 'scream')[i % 2]]); b.box((X + w / 2, y0 - 0.95, 2.34), (w - 0.004, 0.015, 0.18), d[('sred', 'scream')[i % 2]], 0.004)
    b.bz(x0 + 0.08, x1 - 0.08, y1 - 0.75, y1 - 0.08, 0, 0.92, d['steel'], 0.01); P.put(b, 'kiosk'); P.pic('std_snack', ((x0 + x1) / 2, y0 - 0.17, 3.55), 5.0, 0.92, 0, glow_=0.5); b = P.B('kiosksign'); b.box(((x0 + x1) / 2, y0 - 0.1, 3.55), (5.2, 0.12, 1.1), d['snavy'], 0.02); P.put(b); P.pic('std_menu', (-19.0, y1 - 0.1, 1.95), 2.6, 1.2, 0, glow_=0.5)
    CI.popmachine(P, -22.2, y0 + 0.62 - 0.3 + 0.1, 1.04, rnd); register(P, (-20.2, y0 + 0.12, 1.04), 180); b = P.B('grill'); b.push((-18.7, y0 + 0.12, 1.04)); b.box((0, 0, 0.09), (1.1, 0.5, 0.18), d['steel'], 0.012); [b.cyl((0, -0.18 + 0.052 * i, 0.195), 0.016, 1.0, d['chrome'], 12, 'x') for i in range(8)]
    for i in range(8): b.smooth_lathe((-0.38 + 0.25 * (i % 4), -0.154 + 0.208 * (i // 4), 0.224), [(0.0008, -0.09), (0.018, -0.08), (0.021, -0.04), (0.021, 0.04), (0.018, 0.08), (0.0008, 0.09)], d['sauce'], 12, R=roty(math.pi / 2))
    b.pop(); [CI.bucket(b, -21.35 + 0.2 * i, y0 + 0.02, 1.04, 1.0 + 0.15 * i, True, rnd, 26) for i in range(3)]; [CI.cup(b, -19.65 + 0.12 * i, y0 - 0.02, 1.04, 1.0, ('stripeR', 'cnavy2')[i % 2]) for i in range(3)]; P.put(b); P.light('AREA', (-20.2, 36.0, 2.9), 170, 0xffe9c8, 1.6, aim=(-20.2, 36.0, 0)); P.snap('stand', (-20.2, y0 - 1.3, 0), 0, note='snack queue'); P.snap('stand', (-20.2, y0 + 1.25, 0), 180, note='snack seller')


def shellwork(P, rnd):
    """Outer walls, facade to North Road, gates with turnstiles, main building above the rooms."""
    d = m_(); b = P.B('outer'); br, cr = d['wallb'], d['scream']; hw = 3.4
    for s in (-1, 1): [b.bz(*sorted((s * OX, s * (OX - 0.25))), y0, y1, -0.1, hw, br, 0) for y0, y1 in ((-OS, -SYS), (SYS, ON))]; [b.bz(*sorted((s * (OX + 0.05), s * (OX - 0.3))), y0, y1, hw, hw + 0.12, cr, 0.01) for y0, y1 in ((-OS, -SYS), (SYS, ON))]; b.bz(*sorted((s * SX, s * OX)), -OS, -OS + 0.25, -0.1, hw, br, 0); b.bz(*sorted((s * (SX - 0.05), s * (OX + 0.05))), -OS - 0.05, -OS + 0.3, hw, hw + 0.12, cr, 0.01)
    b.bz(-OX, -17.0, ON - 0.25, ON, -0.1, hw, br, 0); b.bz(-OX - 0.05, -17.0, ON - 0.3, ON + 0.05, hw, hw + 0.12, cr, 0.01)
    # main building: pitch wall, facade, gable ends, slab, box
    X0, X1 = -17.0, 17.0; zs = 3.5
    for a, c, z0 in ((X0, T0, 0), (T1, X1, 0), (T0, T1, 2.7)): b.bz(a, c, SYN, SYN + 0.22, z0 - 0.1 * (z0 == 0), zs, d['conc'], 0); b.bz(a, c, ON - 0.22, ON, z0 - 0.1 * (z0 == 0), 7.6, br, 0)
    [b.bz(*sorted((s * X1, s * (X1 - 0.22))), SYN, ON, -0.1, zs + 0.05, br, 0) for s in (-1, 1)]; [b.bz(*sorted((s * X1, s * (X1 - 0.22))), 35.1, ON, zs, 7.6, br, 0) for s in (-1, 1)]; b.bz(X0, X1, SYN + 0.2, ON - 0.2, H + 0.03, zs, d['conc'], 0); b.bz(X0, X1, 35.05, 35.3, zs, 7.1, d['snavy'], 0); b.bz(X0 - 0.3, X1 + 0.3, 34.6, ON + 0.35, 7.6, 7.82, d['scream'], 0.02); b.bz(X0, X1, SYN - 0.04, SYN, 2.72, zs, d['snavy'], 0)
    for i in range(9): x = -14.4 + 3.6 * i; b.box((x, 35.03, 7.12 - 0.0), (3.1, 0.06, 0.72), d['room_warm2'], 0.01); b.box((x, 35.0, 7.12), (3.2, 0.05, 0.05), d['scream'], 0.004)          # press boxes above the last row
    for a, c in ((X0 + 0.3, T0 - 0.35), (T1 + 0.35, X1 - 0.3)): b.bz(a, c, SYN - 0.03, SYN, 0.0, 0.7, d['snavy'], 0); b.bz(a, c, SYN - 0.03, SYN, 0.7, 2.5, d['sred'], 0); b.bz(a, c, SYN - 0.045, SYN, 0.68, 0.76, d['scream'], 0.006); b.bz(a, c, SYN - 0.045, SYN, 2.46, 2.54, d['scream'], 0.006)
    b.box(((T0 + T1) / 2, SYN - 0.06, 2.76), (T1 - T0 + 0.6, 0.16, 0.22), d['sgold'], 0.02); [b.box((x, SYN - 0.06, 1.35), (0.26, 0.16, 2.8), d['sgold'], 0.02) for x in (T0 - 0.13, T1 + 0.13)]
    # facade
    for x in (-16.54, -12.4, -8.2, -4.0, 4.0, 10.6, 16.54): b.box((x, ON + 0.12, 3.75), (0.62, 0.3, 7.7), cr, 0.02); b.box((x, ON + 0.16, 0.25), (0.8, 0.42, 0.6), d['conc'], 0.02); b.box((x, ON + 0.16, 7.45), (0.8, 0.42, 0.24), cr, 0.02)
    for i, x in enumerate((-14.5, -10.3, -6.1, -1.7, 1.7)): b.box((x, ON + 0.02, 5.3), (2.4, 0.1, 1.9), d['room_warm2' if i % 2 else 'cblk'], 0.01); b.quad([(x + 1.15, ON + 0.09, 4.4), (x - 1.15, ON + 0.09, 4.4), (x - 1.15, ON + 0.09, 6.2), (x + 1.15, ON + 0.09, 6.2)], d['glassc']); [b.box((x + q, ON + 0.11, 5.3), (0.07, 0.07, 1.9), d['scream'], 0.006) for q in (-1.18, 0, 1.18)]; [b.box((x, ON + 0.11, z), (2.44, 0.07, 0.08), d['scream'], 0.006) for z in (4.36, 5.3, 6.24)]; b.box((x, ON + 0.12, 4.26), (2.7, 0.3, 0.1), cr, 0.01)
    b.box((7.8, ON + 0.5, 2.95), (4.6, 1.2, 0.16), d['snavy'], 0.02); [b.bar((7.8 + s * 2.1, ON + 1.0, 2.98), (7.8 + s * 2.1, ON + 0.02, 4.2), 0.03, d['steel'], 8) for s in (-1, 1)]; b.box((0, ON + 0.32, 8.35), (15.4, 0.3, 1.3), d['snavy'], 0.03); [b.bar((q, ON - 0.6, 7.8), (q, ON + 0.2, 8.6), 0.05, d['beam'], 8) for q in (-7, -3.5, 0, 3.5, 7)]; bulbs(b, along((-7.6, ON + 0.5, 9.06), (7.6, ON + 0.5, 9.06), 0.3) + along((-7.6, ON + 0.5, 7.66), (7.6, ON + 0.5, 7.66), 0.3), d['warmb'], 0.05); P.put(b, 'shell')
    P.text('HOME OF THE BRICKS', (-5.4, SYN - 0.05, 1.72), 1.15, d['scream'], 0, extrude=0.03); P.text('GOOD LUCK, VISITORS', (13.2, SYN - 0.05, 1.95), 0.42, d['scream'], 0, extrude=0.02); P.text('YOU WILL NEED IT', (13.2, SYN - 0.05, 1.4), 0.3, d['sgold'], 0, extrude=0.02)
    f_ = P.B('forecourt'); f_.bz(-OX, OX, ON, ON + 3.1, -0.2, 0.0, d['track'], 0); P.put(f_); P.text('BRICKVILLE ARENA', (0, ON + 0.5, 8.36), 0.98, glow('st_sign', 0xffd24a, 6, 1.2), 180, extrude=0.06); P.text('PLAYERS (AND BRUTUS)', (7.8, ON + 1.13, 2.88), 0.24, d['scream'], 180, extrude=0.01)
    for i, x in enumerate((-14.5, -10.3, -6.1)): P.pic(f'std_p{i + 1}', (x, ON + 0.05, 1.95), 1.9, 2.7, 180, frame=d['sgold'], fw=0.07)
    # ticket windows
    b = P.B('tickets')
    for x in (12.3, 14.7): b.box((x, ON + 0.02, 1.75), (1.5, 0.1, 1.15), d['room_warm2'], 0.01); b.quad([(x + 0.7, ON + 0.09, 1.22), (x - 0.7, ON + 0.09, 1.22), (x - 0.7, ON + 0.09, 2.28), (x + 0.7, ON + 0.09, 2.28)], d['glassc']); [b.box((x + s * 0.76, ON + 0.1, 1.75), (0.09, 0.09, 1.2), d['brass'], 0.008) for s in (-1, 1)]; [b.box((x, ON + 0.1, z), (1.6, 0.09, 0.09), d['brass'], 0.008) for z in (1.18, 2.32)]; b.box((x, ON + 0.28, 1.1), (1.7, 0.4, 0.06), d['woodl'], 0.012); b.cyl((x, ON + 0.1, 1.36), 0.1, 0.03, d['chrome'], 20, 'y')
    P.put(b); P.pic('std_tick', (13.5, ON + 0.06, 3.15), 1.9, 1.14, 180, glow_=0.4, frame=d['sgold']); [P.snap('stand', (x, ON + 0.95, 0), 0, note='ticket window') for x in (12.3, 14.7)]
    # fans' gate in the north-east corner: three turnstiles under a portal
    b = P.B('gate'); g0, g1 = 17.0, OX; [b.box((x, ON - 0.12, 2.1), (0.5, 0.5, 4.3), cr, 0.02) for x in (g0 + 0.25, g1 - 0.25)]; b.box(((g0 + g1) / 2, ON - 0.12, 3.95), (g1 - g0, 0.5, 0.95), d['sred'], 0.03); b.box(((g0 + g1) / 2, ON - 0.12, 4.47), (g1 - g0 + 0.3, 0.62, 0.1), cr, 0.012); xs = (18.0, 19.62, 21.24, 22.86)
    for x in xs: b.box((x, 37.2, 0.52), (0.26, 1.5, 1.04), d['steel'], 0.03); b.box((x, 37.2, 1.06), (0.28, 1.52, 0.05), d['snavy'], 0.012); b.box((x, 37.8, 1.1), (0.12, 0.16, 0.06), d['led_g'], 0.01)
    P.put(b); P.text('FANS', ((g0 + g1) / 2, ON + 0.15, 3.72), 0.56, d['scream'], 180, extrude=0.03); P.text('(YES, THIS MEANS YOU)', ((g0 + g1) / 2, ON + 0.15, 3.56), 0.13, d['scream'], 180, extrude=0.01)
    for i, x in enumerate(xs[:-1]):
        q = P.B('arms'); q.bar((0, 0, 0), (1.16, 0, 0), 0.024, d['chrome'], 10); q.ball((0, 0, 0), 0.055, d['chrome'], 12, 8); P.joint(q, (x + 0.16, 37.2, 0.86), 0, 'rot', 88, 0, name=f'turnstile_{i}'); P.snap('door', (x + 0.81, 37.2 + 1.3, 0), 0, note='turnstile')
    # roller doors of the players' entrance, open
    b = P.B('roller'); b.box(((T0 + T1) / 2, ON - 0.3, 2.86), (T1 - T0, 0.3, 0.3), d['steel'], 0.05); P.put(b); P.snap('door', ((T0 + T1) / 2, 37.6, 0), 0, note='players entrance'); P.snap('door', ((T0 + T1) / 2, 29.6, 0), 0, note='tunnel mouth')


def build(org):
    P = Place('stadium', org); d = m_(); rnd = random.Random(90); pitch(P); adboards(P); C = ('sred', 'scream', 'snavy', 'sred', 'sgold', 'sred', 'snavy', 'scream', 'sred')
    seats = stand(P, (SX, 0), -90, 2 * SYS, 1.0, (-21.5, -10.7, 0, 10.7, 21.5), C, 'E') + stand(P, (-SX, 0), 90, 2 * SYS, 1.0, (-21.5, -10.7, 0, 10.7, 21.5), C[::-1], 'W') + stand(P, (0, -SYS), 180, 2 * SX, 1.0, (-11, 0, 11), C[1:], 'S', roof=False) + stand(P, (0, SYN), 0, 33.5, 3.9, (-11, 0, 11), C[2:], 'N', roof=False, base=3.45)
    print('stadium seats', len(seats), 'fans', crowd(P, seats, rnd, 0.66)); [tower(P, x, y, i) for i, (x, y) in enumerate(((21.3, -33.3), (-21.3, -33.3), (-21.8, 31.0), (21.8, 31.0)))]; scoreboard(P)
    dugout(P, -15.5, 6.0, 'HOME (COUCH MODE)', 'snavy'); dugout(P, -15.5, -6.0, 'AWAY (GO AWAY)', 'sred'); rooms(P, rnd); snackbar(P, rnd); shellwork(P, rnd)
    for k, x, y, z, rz in ((0, 16.54, 5.0, 0.55, -90), (1, 16.54, 14.0, 0.55, -90), (2, -5.5, -28.54, 0.55, 180), (3, -9.0, 28.54, 3.75, 0)): banner(P, k, x, y, z, rz)
    football(P, (0.25, 16.0, 0.148)); football(P, (0, PY - 4.4, 0.148)); football(P, (0, 0, 0.158)); [football(P, (-13.9, 9.4 + 0.42 * i, 0.144), 'trainball') for i in range(3)]
    b = P.B('fourth'); b.bar((-14.4, 0.0, -0.02), (-14.4, 0.0, 1.05), 0.03, d['steel'], 8); b.box((-14.4, 0.0, 1.4), (0.09, 0.62, 0.9), d['cblk'], 0.02); P.put(b); P.pic('std_board4', (-14.345, 0, 1.4), 0.5, 0.83, 90, glow_=0.8)
    [flag(P, f'f{i}', (x, ON - 0.1, 9.6), 180, 2.3, 1.35, q) for i, (x, q) in enumerate(((-15, (d['sred'], d['scream'])), (15, (d['snavy'], d['sgold']))))]; b = P.B('masts'); [b.bar((x, ON - 0.1, 7.8), (x, ON - 0.1, 10.95), 0.035, d['steel'], 8) for x in (-15, 15)]; P.put(b)
    for (x, y, r) in ((0, 12, 0), (0, 1.2, 0), (0, PY - 4.4, 0), (6, 20, 40), (-6, 20, -40)): P.snap('stand', (x, y, 0), r, note='pitch')
    cheer(0.8); [net(o, 0.4) for o in bpy.data.objects if 'net' in o]; [wave(o, 0.3 * i) for i, o in enumerate(q for q in bpy.data.objects if 'flag' in q)]
