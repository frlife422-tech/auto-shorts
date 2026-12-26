"""BUBBLES: coin laundry under the boys' flat. Washers on the west wall, stacked dryers on the east wall, folding table between, neon and lost socks at the back."""
from .props import *

VIEWS = {'front': ((8.55, 1.25, 1.95), (8.75, 11.5, 1.1), 15, 16 / 9), 'back': ((9.15, 11.95, 2.25), (8.75, 2.0, 0.75), 15, 16 / 9), 'wash': ((9.55, 2.35, 1.7), (6.6, 7.2, 0.7), 17, 16 / 9), 'duo': ((9.1, 4.75, 2.2), (9.1, 9.9, 1.1), 15, 9 / 16)}
DUO = [('brutus', 'Idle_Talking_Loop', 20, (8.2, 9.6, 0), 12, 'happy', (0.2, 0)), ('bix', 'Idle_Talking_Loop', 46, (10.1, 9.4, 0), -14, 'shocked', (-0.3, 0.2))]
FILL, EXP, GLOW = {'night': 0.5}, {'night': -0.6}, 0.6
X0, X1, Y0, Y1, H = 6.25, 11.68, 0.32, 12.62, 3.7
CLOTH = ('red', 'blue', 'mustard', 'teal', 'pinkm', 'whiteP', 'green', 'dark')


def m_():
    d = mats()
    if 'turq' not in d: d.update(turq=plain('i_turq', 0x22bdb8, 0.32, coat=0.4), pinkm=plain('i_pink', 0xff6aa8, 0.32, coat=0.4), aqua=plain('i_aqua', 0xd8f4f2, 0.55, bump=0.12, bscale=40), enam=plain('i_enam', 0xf7f8f6, 0.22, coat=0.6), foam=plain('i_foam', 0xfbfdff, 0.35, coat=0.5, bump=0.35, bscale=60), neonp=glow('i_neonp', 0xff4f9e, 9, 7), neont=glow('i_neont', 0x36f0e4, 8, 6), heat=glow('i_heat', 0xff8a3a, 2.4, 2.0), drum=plain('i_drum', 0x9aa3a9, 0.35, metal=0.85, bump=0.5, bscale=60))
    return d


def holed(b, x0, x1, z0, z1, y, cx, cz, r, m):
    """Flat plate facing -y with a round hole."""
    A = sorted([2 * math.pi * i / 40 for i in range(40)] + [math.atan2(v - cz, u - cx) % (2 * math.pi) for u in (x0, x1) for v in (z0, z1)])
    def e(a):
        c, s = math.cos(a), math.sin(a); t = min([((x1 if c > 0 else x0) - cx) / c if abs(c) > 1e-9 else 9e9, ((z1 if s > 0 else z0) - cz) / s if abs(s) > 1e-9 else 9e9]); return cx + t * c, y, cz + t * s
    for a, c in zip(A, A[1:] + [A[0] + 2 * math.pi]):
        if c - a > 1e-6: b.quad([(cx + r * math.cos(a), y, cz + r * math.sin(a)), e(a), e(c % (2 * math.pi)), (cx + r * math.cos(c), y, cz + r * math.sin(c))], m)


def rag(b, x, y, z, s, m, rnd, h=0.5):
    """Crumpled piece of clothing: a folded sheet thrown on a heap."""
    a = [rnd.uniform(0, 6.28) for _ in range(6)]; n = 9; g = []
    for i in range(n):
        row = []
        for j in range(n):
            u, v = 2 * i / (n - 1) - 1, 2 * j / (n - 1) - 1; q = max(abs(u), abs(v)); t = math.atan2(v, u); R = s * q * (1 + 0.22 * math.sin(3 * t + a[0]) + 0.12 * math.sin(5 * t + a[1])); row.append((x + R * math.cos(t), y + R * math.sin(t), z + s * h * (1 - q * q) + s * 0.17 * math.sin(4.2 * u + a[2]) * math.cos(3.7 * v + a[3]) + s * 0.09 * math.sin(9 * u * v + a[4])))
        g.append(row)
    b.grid(g, m); b.grid([[(p[0], p[1], p[2] - 0.012) for p in q] for q in g[::-1]], m)


def port(P, b, loc, rz, w, dep, z0, z1, r, zc, body, trim, nm, state, rnd, open_=0, lim=112, wall=None):
    """One machine: enamel body, round door on a hinge, steel drum with washing in it."""
    d = m_(); y = -dep; FR = rotx(math.pi / 2); b.bz(-w / 2, -w / 2 + 0.018, y, 0, z0, z1, body, 0); b.bz(w / 2 - 0.018, w / 2, y, 0, z0, z1, body, 0); b.bz(-w / 2, w / 2, y, 0, z1 - 0.018, z1, body, 0); b.bz(-w / 2, w / 2, y, 0, z0, z0 + 0.018, body, 0); b.bz(-w / 2, w / 2, -0.03, 0, z0, z1, body, 0); holed(b, -w / 2, w / 2, z0, z1, y, 0, zc, r, body)
    b.lathe((0, y, zc), [(r, -0.02), (r + 0.035, 0.0), (r + 0.035, 0.012), (r, 0.018), (r - 0.012, 0.0)], d['chrome'], 40, caps=False, R=FR); b.lathe((0, y, zc), [(0.0001, -0.46), (r - 0.012, -0.44), (r - 0.012, 0.0)], d['drum'], 36, caps=False, R=FR); [b.box((0.92 * r * math.cos(a), y + 0.22, zc + 0.92 * r * math.sin(a)), (0.03, 0.4, 0.05), d['drum'], 0.008, R=roty(-a)) for a in (0.5, 2.6, 4.7)]
    if state != 'empty':
        hot = state == 'hot'; hot and b.lathe((0, y, zc), [(0.0001, -0.435), (r * 0.8, -0.435)], d['heat'], 24, caps=False, R=FR)
        for i in range(15):
            a = rnd.uniform(3.5, 5.9) if not hot else rnd.uniform(0, 6.28); q = rnd.uniform(0.15, 0.66) * r; R_ = rnd.uniform(0.3, 0.42) * r; b.push((q * math.cos(a), y + 0.03 + R_ + rnd.uniform(0.0, 0.2), zc + q * math.sin(a)), R=rotx(rnd.uniform(0.6, 1.5)) @ rotz(rnd.uniform(0, 6))); rag(b, 0, 0, -0.2 * R_, R_, d[rnd.choice(CLOTH)], rnd, 0.6); b.pop()
        if state == 'suds': [b.ball((q * math.cos(a), y + 0.02 + 0.09 * r / 0.25 + rnd.uniform(0.0, 0.05), zc + q * math.sin(a)), rnd.uniform(0.03, 0.075) * (r / 0.25), d['foam'], 10, 7) for _ in range(42) for a, q in [(rnd.uniform(2.9, 6.5), rnd.uniform(0.3, 0.85) * r)]]
    q = P.B('port'); c = r + 0.045; q.lathe((c, 0, 0), [(r * 0.76, 0.012), (r * 1.09, 0.012), (r * 1.12, 0.03), (r * 1.06, 0.05), (r * 0.8, 0.055), (r * 0.76, 0.04), (r * 0.76, 0.012)], trim, 40, caps=False, R=FR); q.lathe((c, 0, 0), [(r * 0.79, 0.04), (r * 0.62, 0.066), (r * 0.35, 0.082), (0.0001, 0.088)], d['glassc'], 36, caps=False, R=FR); q.box((c + r * 1.0, -0.06, 0), (0.05, 0.035, 0.15), d['chrome'], 0.01); q.cyl((0, -0.028, 0), 0.012, 0.16, d['chrome'], 10); q.box((0.02, -0.03, 0), (0.05, 0.014, 0.1), d['chrome'], 0.003)
    P.joint(q, tf(loc, rz)(-c, y, zc - loc[2]), rz, 'rot', -lim, -open_, wall, name=nm)


def washer(P, x, y, rz, i, big=False, state='suds', open_=0, rnd=None):
    d = m_(); w, dep, h, r, zc = (1.16, 0.92, 1.62, 0.4, 0.82) if big else (0.78, 0.76, 1.12, 0.235, 0.56); b = P.B('washer'); b.at((x, y, 0), rz); col = d['pinkm'] if big else d['turq']; b.bz(-w / 2 + 0.03, w / 2 - 0.03, -dep + 0.05, -0.02, 0, 0.09, d['dark'], 0)
    port(P, b, (x, y, 0), rz, w, dep, 0.09, h - 0.2, r, zc, d['enam'], col, f'washer_{i}', state, rnd, open_); b.bz(-w / 2, w / 2, -dep, 0, h - 0.2, h, col, 0.012); b.box((-w / 2 + 0.13, -dep - 0.006, h - 0.28), (0.2, 0.014, 0.1), d['aqua'], 0.004); b.box((-w / 2 + 0.13, -dep - 0.018, h - 0.31), (0.09, 0.014, 0.014), d['chrome'], 0.003)
    b.box((w / 2 - 0.12, -dep + 0.05, h + 0.075), (0.18, 0.16, 0.15), d['steel'], 0.01); [b.box((w / 2 - 0.165 + 0.03 * k, -dep - 0.032, h + 0.09), (0.005, 0.006, 0.06), d['dark'], 0) for k in range(4)]; b.box((w / 2 - 0.12, -dep - 0.05, h + 0.03), (0.13, 0.05, 0.014), d['chrome'], 0.003); [b.box((s * (w / 2 - 0.05), -dep - 0.003, 0.15), (0.02, 0.006, 0.02), d['greyp'], 0) for s in (-1, 1)]
    b.pipe([(0.1, -0.06, h), (0.1, -0.06, h + 0.25), (0.1, -0.02, h + 0.3)], 0.014, d['red'], 8); b.pipe([(-0.1, -0.06, h), (-0.1, -0.06, h + 0.25), (-0.1, -0.02, h + 0.3)], 0.014, d['blue'], 8); P.put(b); p = tf((x, y, 0), rz); P.pic('lau_panel', p(-0.02, -dep - 0.006, h - 0.1), 0.62 if not big else 0.8, 0.124 if not big else 0.16, rz, glow_=0.8); P.text(str(i), p(w / 2 - 0.1, -dep - 0.004, h - 0.285), 0.11, col, rz, extrude=0.002); P.snap('grab', p(0, -dep - 0.55, zc), rz, zc, note='washer'); return h


def cart(P, loc, rz, rnd, full=8, m='turq'):
    """Wire basket on castors with a clothes bar."""
    d = m_(); b = P.B('cart'); w, l, z0, z1 = 0.56, 0.78, 0.42, 0.78
    for z in (z0, (z0 + z1) / 2, z1): b.pipe([(-l / 2, -w / 2, z), (l / 2, -w / 2, z), (l / 2, w / 2, z), (-l / 2, w / 2, z), (-l / 2, -w / 2, z)], 0.008 if z < z1 else 0.013, d['chrome'], 8)
    for i in range(9): x = -l / 2 + l * i / 8; [b.bar((x, s * w / 2, z0), (x, s * w / 2, z1), 0.004, d['chrome'], 5) for s in (-1, 1)]; b.bar((x, -w / 2, z0), (x, w / 2, z0), 0.004, d['chrome'], 5)
    for i in range(1, 7): y = -w / 2 + w * i / 7; [b.bar((s * l / 2, y, z0), (s * l / 2, y, z1), 0.004, d['chrome'], 5) for s in (-1, 1)]
    for x in (-1, 1): [b.bar((x * l / 2, y * w / 2, z0), (x * l / 2 * 0.86, y * w / 2 * 0.86, 0.09), 0.012, d['chrome'], 8) for y in (-1, 1)]; [b.cyl((x * l / 2 * 0.86, y * w / 2 * 0.86, 0.045), 0.045, 0.028, d[m], 16, 'x') for y in (-1, 1)]; b.bar((x * l / 2, 0, z0), (x * l / 2, 0, 1.75), 0.012, d['chrome'], 8)
    b.bar((-l / 2 - 0.06, 0, 1.75), (l / 2 + 0.06, 0, 1.75), 0.013, d['chrome'], 10)
    for i in range(full * 2): rag(b, rnd.uniform(-0.17, 0.17), rnd.uniform(-0.1, 0.1), z0 + 0.05 + 0.32 * i / (full * 2), rnd.uniform(0.13, 0.17), d[CLOTH[(i * 3 + full) % 8]], rnd, 0.45)
    P.put(b, None, loc, rz)['movable'] = 1


def shirt(b, x, z, s, m, y=0.0, hang=True):
    """Flat T-shirt hanging in the xz plane from a hanger hook at (x, z)."""
    d = m_(); Z = z - 0.12; g = [[(x + s * (u - 0.5) * 0.52, y + 0.012 * math.sin(u * 9 + v * 5), Z - s * 0.68 * v) for u in np.linspace(0, 1, 9)] for v in np.linspace(0, 1, 5)]; b.grid(g, m)
    for k in (-1, 1): b.grid([[(x + k * s * (0.24 + 0.2 * u), y + 0.01 * math.sin(6 * v), Z - s * (0.16 * u + 0.23 * v + 0.02)) for u in (0, 0.5, 1)] for v in (0, 0.5, 1)], m)
    if hang: b.pipe([(x, y, z), (x, y, z - 0.06), (x - s * 0.24, y, Z - 0.01)], 0.004, d['chrome'], 6); b.bar((x, y, z - 0.06), (x + s * 0.24, y, Z - 0.01), 0.004, d['chrome'], 6); b.torus((x, y, z), 0.016, 0.004, d['chrome'], 12, 6)


def sock(b, x, y, z, m, m2, k=1, s=1.0):
    """Sock pegged by its cuff, foot to one side; lies in the xz plane."""
    P_ = [(-0.045, 0), (0.045, 0), (0.045, -0.17), (0.12, -0.215), (0.125, -0.26), (0.09, -0.28), (-0.02, -0.265), (-0.05, -0.21)]; P_ = [(k * a * s, c * s) for a, c in P_][::k]
    b.prism([(x + a, z + c) for a, c in P_][::-1], -0.012, 0.012, m, R=rotx(math.pi / 2), off=(0, y, 0)) if 0 else [b.quad([(x + a[0], y - 0.012, z + a[1]) for a in q], m) for q in ()]; b.box((x, y, z - 0.09 * s), (0.092 * s, 0.026, 0.18 * s), m, 0.01); b.box((x + k * 0.03 * s, y, z - 0.215 * s), (0.155 * s, 0.028, 0.085 * s), m, 0.02); b.box((x, y, z - 0.02 * s), (0.098 * s, 0.031, 0.045 * s), m2, 0.008); b.box((x + k * 0.092 * s, y, z - 0.222 * s), (0.045 * s, 0.031, 0.08 * s), m2, 0.018); b.box((x - k * 0.03 * s, y, z - 0.225 * s), (0.045 * s, 0.031, 0.07 * s), m2, 0.016)


def tee(b, x, y, z, m, m2, k): b.box((x, y - 0.012, z + 0.012), (0.018, 0.02, 0.07), m_()['woodl'], 0.003); sock(b, x, y, z, m, m2, k)


def build(org):
    P = Place('laundry', org); d = m_(); rnd = random.Random(21); R = P.room('wash', X0, X1, Y0, Y1, H); tl = pbr('i_ttile', 'long_white_tiles', 0.9, tint=0x5fd6d0, grey=True, dirt=0.06, rough=0.5); L = [(0, 1.5, tl, 0), (1.5, 1.6, d['pinkm'], 0.012), (1.6, H, d['aqua'], 0)]; k = dict(base=d['whiteP'], crown=d['whiteP'])
    R.wall('W', L, t=0.08, sockets=(9.2,), **k); R.wall('E', L, t=0.1, sockets=(3.3, 10.4), switches=(2.75,), **k); R.wall('N', L, t=0.06, sockets=(9.3,), **k); b = P.B('ribs'); b.bz(X0, X1, 0.3, 0.33, 3.26, H, d['aqua'], 0); P.put(b)
    checker(P, 'floor', X0, X1, Y0, Y1, 0.46, plain('i_washt1', 0xf3f6f4, 0.2, coat=0.45, vary=0.06), plain('i_washt2', 0x7fdcd6, 0.2, coat=0.45, vary=0.08), d['greyp']); c = P.B('ceil'); c.bz(X0 - 0.05, X1 + 0.02, 0.3, Y1 + 0.05, H, H + 0.04, d['ceil'], 0)
    for i in range(10): c.bz(X0, X1, 0.6 + 1.23 * i, 0.612 + 1.23 * i, H - 0.006, H, d['greyp'], 0)
    for i in range(1, 5): c.bz(X0 + 1.09 * i, X0 + 1.09 * i + 0.012, Y0, Y1, H - 0.006, H, d['greyp'], 0)
    for y in (2.6, 5.6, 8.6, 11.3): tubes(P, c, 8.0, y, H, 1.5, 'y', 34, 0xf0fbff); y < 11 and tubes(P, c, 9.75, y + 0.0, H, 1.5, 'y', 34, 0xf0fbff)
    ceiling_bits(c, [(8.9, 4.1), (8.9, 10.0)], H); ceiling_bits(c, [(8.9, 7.1)], H, 'smoke'); c.cyl((11.2, 7.0, 3.3), 0.17, 6.2, d['galv'], 24, 'y'); [c.lathe((11.2, y, 3.3), [(0.18, -0.03), (0.18, 0.03)], d['steel'], 24, caps=False, R=rotx(math.pi / 2)) for y in (4.2, 5.3, 6.4, 7.5, 8.6, 9.7)]; [c.cyl((11.2, y, 2.72), 0.09, 0.9, d['galv'], 18) for y in (4.85, 6.6, 8.35)]; [c.box((11.4, y, 3.3), (0.5, 0.04, 0.03), d['steel'], 0) for y in (4.5, 7.0, 9.5)]; P.put(c, 'wash:C')
    leaf = entry(P, 10.44, d['pinkm'], 'chrome', lim=60); leaf[0]['lim'] = 104.0; [stick(P.text(t_, (10.44 + x, 1.09, 1.68), 0.1, d['turq'], 180, extrude=0.002), leaf[x > 0]) for t_, x in (('BYE, SOCK', 0.55), ('OPEN 25 HRS', -0.55))]
    # washers: five small, two big
    ys = (2.35, 3.17, 3.99, 4.81, 5.63); st = ('suds', 'empty', 'suds', 'wash', 'suds')
    for i, (y, s) in enumerate(zip(ys, st)): washer(P, X0 + 0.02, y, 90, i + 1, False, s, (0, 96, 0, 0, 62)[i], rnd)
    for i, y in enumerate((6.68, 7.88)): washer(P, X0 + 0.02, y, 90, i + 6, True, ('wash', 'suds')[i], (0, 0)[i], rnd)
    b = P.B('pipes'); [b.bar((X0 + 0.04, 1.9, z), (X0 + 0.04, 8.5, z), 0.018, d[m], 10) for z, m in ((1.98, 'red'), (2.06, 'blue'))]; [b.box((X0 + 0.02, 2.0 + 1.6 * i, 2.02), (0.04, 0.03, 0.16), d['steel'], 0) for i in range(5)]; P.put(b, 'wash:W')
    P.text('BITES', (X0 + 0.02 + 0.93, 6.68, 0.24), 0.13, d['red'], 90, extrude=0.003)
    b = P.B('foam')                                                               # washer 5 had two cups too many
    for _ in range(330):
        a = rnd.uniform(-1.57, 1.57); q = abs(rnd.gauss(0, 0.42)); x, y = 7.12 + q * math.cos(a) * 0.95, 5.63 + q * math.sin(a) * 1.15; h = max(0, 0.36 - 0.42 * q); r = rnd.uniform(0.03, 0.075) * (1 if h > 0.1 else 0.7)
        if x < 7.05 + r: x = 7.06 + r
        b.ball((x, y, r * 0.6 + rnd.uniform(0, h)), r, d['foam'], 9, 6)
    [b.ball((7.08 + rnd.uniform(0, 0.1), 5.63 + rnd.uniform(-0.14, 0.14), rnd.uniform(0.3, 0.56)), rnd.uniform(0.04, 0.08), d['foam'], 9, 6) for _ in range(60)]; b.lathe((7.6, 5.63, 0), [(0.62, 0.0015), (0.6, 0.003), (0.0001, 0.003)], d['water'], 40, caps=False); P.put(b); wet_sign(P, (8.12, 6.02, 0), 80)
    # stacked dryers
    for i in range(6):
        y = 4.1 + 0.88 * i; b = P.B('dryer'); loc = (X1 - 0.02, y, 0); b.at(loc, -90); b.bz(-0.42, 0.42, -0.74, -0.02, 0, 0.1, d['dark'], 0)
        for j in range(2):
            z0 = 0.1 + 0.98 * j; port(P, b, loc, -90, 0.86, 0.78, z0, z0 + 0.8, 0.29, z0 + 0.42, d['enam'], d['turq'] if (i + j) % 2 else d['pinkm'], f'dryer_{i}{j}', ('hot', 'empty', 'wash')[(i * 2 + j) % 3], rnd, {(1, 0): 24, (5, 0): 75, (4, 1): 40}.get((i, j), 0)); b.bz(-0.43, 0.43, -0.78, 0, z0 + 0.8, z0 + 0.98, d['steel'], 0.006); b.box((-0.2, -0.785, z0 + 0.89), (0.2, 0.012, 0.09), d['dark'], 0.004); b.box((-0.2, -0.793, z0 + 0.89), (0.15, 0.004, 0.05), d['led_g'] if (i + j) % 3 else d['led_r'], 0); b.cyl((0.08, -0.795, z0 + 0.89), 0.036, 0.03, d['chrome'], 20, 'y'); b.box((0.27, -0.79, z0 + 0.89), (0.09, 0.02, 0.1), d['chrome'], 0.004); b.box((0.27, -0.802, z0 + 0.9), (0.006, 0.004, 0.05), d['dark'], 0)
        P.put(b); P.snap('grab', (10.35, y, 0.6), -90, 0.6, note='dryer')
    b = P.B('dhead'); b.bz(X1 - 0.8, X1, 3.67, 8.94, 2.06, 2.4, d['pinkm'], 0.015); P.put(b); P.text('DRYERS: NO PETS, NO FRIENDS', (X1 - 0.803, 6.3, 2.23), 0.2, d['whiteP'], -90, extrude=0.008)
    # folding table
    b = P.B('table'); b.bz(8.5, 9.46, 4.45, 7.25, 0.88, 0.93, d['enam'], 0.012); b.bz(8.49, 9.47, 4.44, 7.26, 0.885, 0.905, d['pinkm'], 0.004); b.bz(8.6, 9.36, 4.6, 7.1, 0.2, 0.23, d['turq'], 0.006); [b.box((x, y, 0.44), (0.06, 0.06, 0.88), d['steel'], 0.006) for x in (8.6, 9.36) for y in (4.6, 5.85, 7.1)]; z = 0.93
    for x, y, n, w in ((8.75, 4.75, 6, 0.32), (9.2, 4.85, 4, 0.3), (8.78, 5.35, 3, 0.34), (9.2, 6.85, 7, 0.3), (8.75, 6.9, 4, 0.32)): [b.box((x + rnd.uniform(-0.01, 0.01), y, z + 0.022 + 0.043 * i), (w, 0.25, 0.04), d[rnd.choice(CLOTH)], 0.014) for i in range(n)]
    b.box((8.98, 6.1, z + 0.02), (0.72, 0.74, 0.038), d['red'], 0.014); b.box((8.98, 6.1, z + 0.045), (0.16, 0.76, 0.014), d['whiteP'], 0.003); b.box((8.83, 5.68 - 0.02, z + 0.016), (0.16, 0.14, 0.03), d['mustard'], 0.01)
    for i in range(3): b.box((9.3, 5.35 + 0.17 * i, z + 0.11), (0.14, 0.1, 0.22), d[('turq', 'pinkm', 'yellow')[i]], 0.012)
    [b.cyl((8.72 + 0.09 * i, 7.0, 0.23 + 0.1), 0.04, 0.2, d[('blue', 'pinkm', 'green', 'yellow', 'whiteP')[i]], 14) for i in range(5)]; P.put(b); [P.pic('soap%d' % (i + 1), (9.2285, 5.35 + 0.17 * i, z + 0.115), 0.098, 0.19, -90) for i in range(3)]; P.text('BRUTUS (S)', (8.98, 6.1, z + 0.0535), 0.09, d['red'], -90, rx=0, extrude=0.001)
    P.snap('put', (8.7, 5.9, z), 90, z, note='folding table'); P.snap('stand', (7.95, 4.6, 0), 90, note='washers'); P.snap('stand', (10.0, 6.0, 0), 90, note='table')
    cart(P, (8.95, 3.75, 0), 6, rnd, 7); cart(P, (8.95, 7.72, 0), 4, rnd, 5, 'pinkm')
    # window side: moulded chairs
    for i in range(3):
        x = 6.75 + 0.62 * i; m = d[('pinkm', 'turq', 'pinkm')[i]]; b = P.B('mchair'); b.at((x, 0.85, 0), 180); b.box((0, 0, 0.44), (0.5, 0.46, 0.04), m, 0.018); b.push((0, 0.22, 0.44), R=rotx(math.radians(-12))); b.box((0, 0.0, 0.23), (0.48, 0.035, 0.42), m, 0.016); b.pop(); [b.bar((s * 0.2, q * 0.18, 0.42), (s * 0.22, q * 0.2, 0), 0.014, d['chrome'], 8) for s in (-1, 1) for q in (-1, 1)]; P.put(b); P.snap('sit', (x, 0.88, 0.46), 180, 0.46, note='chair')
    bigchair(P, (6.95, 10.35, 0), 90); P.snap('sit', (6.97, 10.35, 0.41), 90, 0.41, 'brutus', 'big chair'); b = P.B('mags'); b.box((8.55, 0.72, 0.2), (0.42, 0.42, 0.4), d['turq'], 0.03); papers(b, 8.55, 0.72, 0.4, 5, rnd, m=d['red']); P.put(b); P.pic('magazines', (8.55, 0.72, 0.4225), 0.2, 0.28, 24, rx=0); b = P.B('plant'); pot(b, 6.52, 1.5, 0, 1.3, 'snake', 4, d['pinkm']); P.put(b)
    # back wall: soap and change machines, sink, neon
    b = P.B('vend'); b.at((6.85, Y1, 0)); b.box((0, -0.32, 0.95), (0.92, 0.62, 1.86), d['turq'], 0.02); b.box((-0.09, -0.632, 1.2), (0.66, 0.012, 1.14), d['dark'], 0.006); b.box((0.35, -0.636, 1.25), (0.14, 0.012, 0.6), d['steel'], 0.006); [b.box((0.35 + 0.035 * (i % 3 - 1), -0.645, 1.32 - 0.045 * (i // 3)), (0.024, 0.01, 0.03), d['whiteP'], 0.002) for i in range(12)]; b.box((0.35, -0.645, 1.47), (0.1, 0.01, 0.05), d['led_g'], 0); b.box((-0.09, -0.64, 0.4), (0.6, 0.014, 0.24), d['black'], 0.01); b.box((0, -0.3, 0.02), (0.9, 0.56, 0.04), d['dark'], 0)
    for j in range(4):
        z = 0.7 + 0.27 * j; b.box((-0.09, -0.652, z - 0.012), (0.64, 0.05, 0.012), d['chrome'], 0)
        for i in range(4): b.box((-0.33 + 0.16 * i, -0.662, z + 0.1), (0.13, 0.05, 0.19), d[('mustard', 'blue', 'green', 'pinkm')[(i + j) % 4]], 0.006)
    P.put(b, 'wash:N'); [P.pic('soap%d' % ((i + j) % 4 + 1), (6.85 - 0.33 + 0.16 * i, Y1 - 0.689, 0.8 + 0.27 * j), 0.124, 0.18, 0, 'wash:N', glow_=0.35) for i in range(4) for j in range(4)]; P.text('SOAP', (6.85, Y1 - 0.632, 1.83), 0.14, d['pinkm'], 0, 'wash:N', extrude=0.006); P.snap('stand', (6.95, 11.4, 0), 0, note='soap machine')
    b = P.B('change'); b.at((7.85, Y1, 0)); b.box((0, -0.24, 0.84), (0.72, 0.46, 1.64), d['pinkm'], 0.02); b.box((0, -0.24, 0.02), (0.7, 0.42, 0.04), d['dark'], 0); b.box((0.0, -0.475, 0.42), (0.3, 0.02, 0.16), d['chrome'], 0.01); b.box((0, -0.487, 0.42), (0.24, 0.006, 0.1), d['black'], 0.004); b.box((0.0, -0.476, 0.62), (0.18, 0.014, 0.07), d['steel'], 0.004); b.box((0.0, -0.485, 0.62), (0.12, 0.004, 0.012), d['black'], 0); [b.cyl((-0.05 + 0.05 * i, -0.5, 0.375), 0.018, 0.005, d['brass'], 14) for i in range(3)]; P.put(b, 'wash:N'); P.pic('lau_change', (7.85, Y1 - 0.4775, 1.16), 0.56, 0.784, 0, 'wash:N', glow_=0.5); P.snap('stand', (7.95, 11.5, 0), 0, note='change machine')
    b = P.B('sinkw'); b.at((0, Y1, 0)); sink(b, 10.95, 0, 0.95, 0.6, 0.9, 1); P.put(b, 'wash:N')
    b = P.B('neon'); b.bz(7.0, 11.2, Y1 - 0.05, Y1, 2.42, 3.55, d['dark'], 0.02)
    for x, z, r in ((7.35, 2.78, 0.16), (7.62, 3.2, 0.1), (7.3, 3.25, 0.07), (10.75, 3.18, 0.17), (10.98, 2.8, 0.1), (10.6, 2.72, 0.06)): b.lathe((x, Y1 - 0.09, z), [(r - 0.014, 0), (r, 0.014), (r + 0.014, 0), (r, -0.014), (r - 0.014, 0)], d['neont'], 32, caps=False, R=rotx(math.pi / 2))
    [b.bar((7.9 + 0.0, Y1 - 0.09, 2.62), (10.4, Y1 - 0.09, 2.62), 0.014, d['neont'], 10)]; P.put(b, 'wash:N'); P.text('BUBBLES', (9.15, Y1 - 0.07, 3.0), 0.56, d['neonp'], 0, 'wash:N', extrude=0.02); P.light('AREA', (9.1, Y1 - 0.5, 2.95), 16, 0xff5fa8, 1.6, aim=(9.0, 8.5, 0.8)); P.light('POINT', (10.8, Y1 - 0.4, 3.0), 5, 0x36f0e4, 0.2)
    P.on('lau_price', R, 'W', 9.45, 2.4, 1.3, 0.81, frame=d['pinkm']); P.on('lau_rules', R, 'N', 9.1, 1.62, 0.62, 0.88, frame=d['turq']); P.on('lau_poster', R, 'N', 10.0, 1.62, 0.62, 0.88, frame=d['pinkm'])
    b = P.B('dots')                                                               # painted bubbles over the washers
    for _ in range(46):
        r = rnd.choice((0.05, 0.08, 0.12, 0.17, 0.22)); y, z = rnd.uniform(1.4, 8.4), rnd.uniform(2.35, 3.4); b.cyl((X0 + 0.002, y, z), r, 0.006 + 0.002 * rnd.random(), d[rnd.choice(('turq', 'pinkm', 'enam', 'turq'))], 28, 'x')
    P.put(b, 'wash:W'); b = P.B('tvarm'); b.box((X0 + 0.12, 10.9, 2.62), (0.24, 0.08, 0.08), d['dark'], 0.01); b.box((X0 + 0.27, 10.9, 2.62), (0.07, 1.06, 0.62), d['dark'], 0.015); P.put(b, 'wash:W'); P.pic('tv_weather', (X0 + 0.309, 10.9, 2.62), 0.98, 0.55, 90, 'wash:W', glow_=1.3)
    # lost socks on the E wall
    b = P.B('socks'); b.bz(X1 - 0.02, X1, 9.6, 12.4, 1.02, 2.42, d['woodl'], 0.006); b.at((X1 - 0.03, 11.0, 0), -90); SK = [('red', 'whiteP'), ('blue', 'yellow'), ('green', 'red'), ('pinkm', 'turq'), ('mustard', 'dark'), ('whiteP', 'red'), ('teal', 'mustard'), ('dark', 'whiteP')]
    for j in range(3):
        z = 2.3 - 0.42 * j; b.pipe([(-1.35 + 0.27 * i, -0.02, z - 0.03 * math.sin(math.pi * i / 10)) for i in range(11)], 0.005, d['whiteP'], 6)
        for i in range(10):
            if (i, j) in ((3, 1), (7, 2), (8, 0)): continue
            m, m2 = SK[(i * 3 + j * 5) % 8]; tee(b, -1.2 + 0.265 * i, -0.03, z - 0.035, d[m], d[m2], 1 if (i + j) % 2 else -1)
    P.put(b, 'wash:E'); P.pic('lau_lost', (X1 - 0.024, 11.0, 2.72), 1.6, 0.462, -90, 'wash:E', frame=d['pinkm']); P.on('corkboard', R, 'E', 3.05, 2.1, 0.9, 0.6, frame=d['woodl'])
    # ironing corner and clothes rail
    b = P.B('iron'); b.push((0, 0, 0.86)); b.box((0.08, 0, 0), (1.0, 0.34, 0.035), d['aqua'], 0.015); b.cyl((-0.42, 0, 0), 0.17, 0.035, d['aqua'], 24); b.pop(); [b.bar((sx * 0.42, s * 0.16, 0), (-sx * 0.32, s * 0.05, 0.84), 0.012, d['chrome'], 8) for sx in (-1, 1) for s in (-1, 1)]; b.box((0.33, 0, 0.93), (0.1, 0.22, 0.05), d['steel'], 0.015); b.box((0.33, 0, 0.985), (0.09, 0.2, 0.07), d['pinkm'], 0.025); b.pipe([(0.33, -0.07, 1.01), (0.33, -0.05, 1.08), (0.33, 0.06, 1.08), (0.33, 0.08, 1.01)], 0.014, d['dark'], 8); b.box((-0.12, 0, 0.885), (0.42, 0.32, 0.016), d['whiteP'], 0.005); b.box((-0.1, 0, 0.8945), (0.1, 0.2, 0.004), d['woodd'], 0.001); P.put(b, None, (8.9, 10.75, 0), 24)['movable'] = 1; P.snap('stand', (8.65, 11.5, 0), 180, note='ironing')
    b = P.B('rail'); [(b.bar((s * 0.62, 0, 0.06), (s * 0.62, 0, 1.72), 0.016, d['chrome'], 10), b.bar((s * 0.62, -0.24, 0.05), (s * 0.62, 0.24, 0.05), 0.016, d['chrome'], 10), [b.cyl((s * 0.62, q, 0.022), 0.022, 0.02, d['dark'], 12, 'x') for q in (-0.22, 0.22)]) for s in (-1, 1)]; b.bar((-0.66, 0, 1.72), (0.66, 0, 1.72), 0.014, d['chrome'], 10)
    for i, (m, s) in enumerate((('red', 1.35), ('mustard', 0.72), ('blue', 1.0), ('whiteP', 0.95), ('teal', 1.0), ('pinkm', 0.85), ('green', 1.3))): b.push((-0.48 + 0.16 * i, 0, 0), 68 + 6 * (i % 3)); shirt(b, 0, 1.735, s, d[m]); b.pop()
    P.put(b, None, (10.35, 10.75, 0), 90)['movable'] = 1; b = P.B('bits'); bin_(b, 11.4, 9.35, 0, 0.17, 0.6, d['pinkm'], seed=6); P.put(b); mop(P, (8.62, 12.4, 0)); b = P.B('mat'); b.bz(9.3, 11.55, 1.25, 2.1, 0, 0.012, d['turq'], 0.004); P.put(b); P.text('WIPE YOUR PAWS', (10.44, 1.67, 0.014), 0.17, d['whiteP'], 180, rx=0, extrude=0.001); return P
