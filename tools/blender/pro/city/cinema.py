"""Picture house: carpeted lobby with popcorn bar, posters, claw machine; one big stepped auditorium with a lit screen, a stage in front of it and the projection booth. 'day' = before the show, 'night' = the film runs."""
from .props import *
from .food import *
from .civkit import drape
from .places import ropes, bulbs
from .kit import put as link

VIEWS = {'street': ((24.5, -12.0, 2.6), (12.2, 0, 5.2), 16, 16 / 9), 'front': ((18.6, 4.3, 2.3), (10.6, 11.0, 1.35), 16, 16 / 9), 'bar': ((9.2, 8.35, 1.75), (15.0, 11.0, 1.25), 17, 16 / 9), 'side': ((16.8, 8.9, 2.1), (4.2, 9.6, 1.1), 17, 16 / 9), 'hall': ((19.0, 13.6, 4.5), (11.6, 28.0, 2.2), 15, 16 / 9), 'seats': ((16.2, 26.0, 2.3), (12.4, 15.0, 2.2), 17, 16 / 9), 'duo': ((12.45, 3.7, 1.5), (12.45, 10.5, 1.42), 17, 9 / 16)}
DUO = [('brutus', 'Idle_Talking_Loop', 20, (11.9, 8.6, 0), 14, 'happy', (0, 0)), ('bix', 'Idle_Talking_Loop', 46, (13.55, 8.0, 0), -12, 'scheming', (-0.2, 0.2))]
FILL, EXP, GLOW = {'day': 1.0, 'night': 0.8}, {'day': 0.2, 'night': 0.1}, 0.6
OUT = {'day': 4.2}
X0, X1, Y0, YM, Y1, H = 7.32, 19.68, 3.22, 7.45, 12.0, 3.88                       # front part of the lobby; it widens at YM
G0, G1 = 3.5, 23.5
A0, A1, B0, B1, HA = 4.5, 22.5, 12.25, 29.6, 9.6                                  # auditorium
ROWS, PITCH, RISE, YF = 8, 1.15, 0.35, 22.5                                       # rows climb from the front edge YF towards the booth
SW, SH, SY, SZ = 14.0, 5.96, 29.15, 0.95                                          # screen: width, height, y, lower edge (= stage floor)


def m_():
    d = mats()
    if 'cwine' not in d: d.update(cwine=plain('i_cwine', 0x7a1424, 0.42, coat=0.3), cwinew=plain('i_cwinew', 0x6e1a2c, 0.85, bump=0.25, bscale=60), cvel=plain('i_cvel', 0xb3182c, 0.82, bump=0.5, bscale=190), cveld=plain('i_cveld', 0x7a0f1e, 0.85, bump=0.5, bscale=190), cgold=plain('i_cgold', 0xe0b050, 0.28, metal=0.9), cnavy=plain('i_cnavy', 0x161c40, 0.8, bump=0.2, bscale=60), cnavy2=plain('i_cnavy2', 0x232c5e, 0.85, bump=0.6, bscale=150), cblk=plain('i_cblk', 0x14141a, 0.5, bump=0.1), pop1=plain('i_pop1', 0xfff2c8, 0.8, bump=0.6, bscale=80), pop2=plain('i_pop2', 0xffdf8a, 0.75, bump=0.6, bscale=80), stripeR=plain('i_strR', 0xd42a2a, 0.4, coat=0.2), stripeW=plain('i_strW', 0xfff8ec, 0.45, coat=0.2), housel=glow('i_house', 0xffd9a0, 0.35, 9, body=(1, 0.95, 0.85)), starl=glow('i_starl', 0xcfe0ff, 5, 1.6), step=glow('i_step', 0xffb84a, 5, 2.2), exitg=glow('i_exit', 0x3dff7a, 3.2, 3.2), warmb=glow('i_cbulb', 0xffe6c4, 8, 8, body=(1, 0.95, 0.85)), sausage=plain('i_saus', 0xb5472e, 0.3, coat=0.5, bump=0.1), nacho=plain('i_nacho', 0xf0b23a, 0.6, bump=0.4), lens=plain('i_lens', 0x1a2a6a, 0.03, coat=1.0), cplank=pbr('i_cplank', 'laminate_floor_02', 0.5, tint=0x8a5230, grey=True, dirt=0.12, dirt_h=0))
    return d


def popcorn(b, x, y, z, n, rx, ry, rnd, h=0.0, r=0.013):
    """Loose popcorn: n kernels over an ellipse, heaped to h in the middle."""
    d = m_()
    for _ in range(n):
        a, q = rnd.uniform(0, 6.28), math.sqrt(rnd.random()); X, Y = x + rx * q * math.cos(a), y + ry * q * math.sin(a); Z = z + r * 0.8 + h * (1 - q * q) * rnd.uniform(0.82, 1.0); m = d[('pop1', 'pop1', 'pop2')[rnd.randrange(3)]]; t = rnd.uniform(0, 6.28); b.ball((X, Y, Z), r, m, 7, 5); b.ball((X + r * 0.9 * math.cos(t), Y + r * 0.9 * math.sin(t), Z + r * 0.25), r * 0.75, m, 6, 4); b.ball((X - r * 0.6 * math.cos(t), Y + r * 0.8 * math.sin(t), Z + r * 0.4), r * 0.7, m, 6, 4)


def bucket(b, x, y, z, s=1.0, full=True, rnd=random, n=26):
    d = m_(); k = 16; r0, r1, h = 0.055 * s, 0.078 * s, 0.17 * s
    for i in range(k): a, c = 2 * math.pi * i / k, 2 * math.pi * (i + 1) / k; b.quad([(x + r0 * math.cos(a), y + r0 * math.sin(a), z), (x + r0 * math.cos(c), y + r0 * math.sin(c), z), (x + r1 * math.cos(c), y + r1 * math.sin(c), z + h), (x + r1 * math.cos(a), y + r1 * math.sin(a), z + h)], d[('stripeR', 'stripeW')[i % 2]])
    b.torus((x, y, z + h), r1, 0.0035 * s, d['stripeW'], 24, 6)
    if full: b.cyl((x, y, z + h * 0.88), r1 * 0.95, 0.004, d['pop2'], 16); popcorn(b, x, y, z + h * 0.9, n, r1 * 0.85, r1 * 0.85, rnd, 0.05 * s, 0.013 * min(1.4, s))


def cup(b, x, y, z, s=1.0, m='stripeR', straw=True):
    d = m_(); b.lathe((x, y, z), [(0.032 * s, 0), (0.045 * s, 0.15 * s)], d[m], 18); b.lathe((x, y, z + 0.15 * s), [(0.047 * s, 0), (0.047 * s, 0.01 * s), (0.036 * s, 0.018 * s)], d['stripeW'], 18); straw and b.bar((x, y, z + 0.15 * s), (x + 0.02 * s, y, z + 0.25 * s), 0.0045 * s, d['red'], 6)


def armrest(P):
    """Arm between two neighbours, with its cup ring."""
    d = m_(); b = P.B('arm'); k = d['cblk']
    X = 0; b.box((X, 0.06, 0.2), (0.05, 0.4, 0.4), k, 0.012); b.box((X, 0.02, 0.62), (0.075, 0.5, 0.045), k, 0.016); b.box((X, 0.1, 0.5), (0.045, 0.34, 0.24), k, 0.01); b.torus((X, -0.24, 0.625), 0.047, 0.012, k, 18, 8); b.cyl((X, -0.24, 0.565), 0.04, 0.008, k, 14); [b.bar((X + 0.045 * math.cos(a), -0.24 + 0.045 * math.sin(a), 0.565), (X + 0.047 * math.cos(a), -0.24 + 0.047 * math.sin(a), 0.62), 0.004, k, 5) for a in (0.5, 2.1, 3.7, 5.3)]
    return P.put(b)


def seat(P, w, name):
    """Velvet chair facing -y: folding cushion, ribbed back, arm rests with cup rings. Origin on the floor under the front third."""
    d = m_(); b = P.B(name); v, k = d['cvel'], d['cblk']; big = w > 1; zs = 0.45; dp = 0.56 if big else 0.47; y0 = -0.22
    n = 1 if not big else 3; cw = (w - 0.09) / n; [b.box(((i - (n - 1) / 2) * cw, y0 + dp / 2, zs - 0.075), (cw - 0.008, dp, 0.15), v, 0.05) for i in range(n)]; b.box((0, y0 + dp / 2 + 0.01, zs - 0.16), (w - 0.1, dp - 0.06, 0.04), k, 0.012)
    b.push((0, y0 + dp + 0.0, zs - 0.06), R=rotx(math.radians(-11))); m = 3 if not big else 9; [b.box(((i - (m - 1) / 2) * (w - 0.08) / m, 0.055, 0.34), ((w - 0.08) / m - 0.004, 0.11, 0.62), v, 0.036) for i in range(m)]; b.box((0, 0.05, 0.685), (w - 0.07, 0.125, 0.12), d['cveld'], 0.045); b.box((0, 0.12, 0.36), (w - 0.09, 0.03, 0.66), k, 0.012); b.box((0, 0.138, 0.66), (0.09, 0.006, 0.05), d['cgold'], 0.002); b.pop()
    o = P.put(b); return o


def popmachine(P, x, y, z, rnd):
    """Red kettle popper on the counter: heap behind glass, kettle pouring, doors towards the staff (+y)."""
    d = m_(); b = P.B('popper'); b.at((x, y, z)); w, dp, h = 1.0, 0.62, 1.05; r = d['stripeR']; g = d['cgold']; b.box((0, 0, 0.06), (w, dp, 0.12), r, 0.012); b.box((0, 0, h), (w + 0.04, dp + 0.04, 0.16), r, 0.02); b.box((0, 0, h + 0.12), (w * 0.8, dp * 0.7, 0.1), r, 0.03); b.box((0, -dp / 2 - 0.004, 0.06), (w - 0.1, 0.012, 0.05), g, 0.002); [b.box((sx * (w / 2 - 0.02), sy * (dp / 2 - 0.02), 0.55), (0.035, 0.035, 0.9), g, 0.005) for sx in (-1, 1) for sy in (-1, 1)]
    b.quad([(-w / 2 + 0.03, -dp / 2 + 0.01, 0.12), (w / 2 - 0.03, -dp / 2 + 0.01, 0.12), (w / 2 - 0.03, -dp / 2 + 0.01, 0.98), (-w / 2 + 0.03, -dp / 2 + 0.01, 0.98)], d['glassc']); [b.quad([(sx * (w / 2 - 0.01), -dp / 2 + 0.03, 0.12), (sx * (w / 2 - 0.01), dp / 2 - 0.03, 0.12), (sx * (w / 2 - 0.01), dp / 2 - 0.03, 0.98), (sx * (w / 2 - 0.01), -dp / 2 + 0.03, 0.98)], d['glassc']) for sx in (-1, 1)]
    b.box((0, 0.0, 0.15), (w - 0.1, dp - 0.1, 0.1), d['pop2'], 0.03); popcorn(b, 0, 0.0, 0.17, 620, w / 2 - 0.08, dp / 2 - 0.07, rnd, 0.24, 0.0145)
    b.bar((-0.3, 0, 0.97), (-0.3, 0, 0.8), 0.012, d['chrome'], 8); b.bar((0.3, 0, 0.97), (0.3, 0, 0.8), 0.012, d['chrome'], 8); b.bar((-0.3, 0, 0.8), (0.3, 0, 0.8), 0.012, d['chrome'], 8); b.push((0.05, 0, 0.72), R=roty(0.5)); b.lathe((0, 0, 0), [(0.1, -0.1), (0.15, -0.08), (0.16, 0.06), (0.165, 0.06), (0.165, 0.075), (0.15, 0.07)], d['chrome'], 26, caps=True); b.lathe((0, 0, 0.075), [(0.165, 0), (0.05, 0.03), (0.0005, 0.032)], d['chrome'], 26, caps=False); b.pop(); popcorn(b, 0.17, 0, 0.52, 34, 0.05, 0.05, rnd, 0.22, 0.013)
    [b.ball((-0.42 + 0.12 * i, -dp / 2 - 0.03, h + 0.02), 0.02, d['warmb'], 10, 6) for i in range(8)]; b.at(); P.put(b); P.text('FRESH-ISH POPCORN', (x, y - dp / 2 - 0.024, z + h - 0.035), 0.066, d['whiteP'], 0, extrude=0.003); P.light('AREA', (x, y - 0.05, z + 0.94), 14, 0xffd08a, 0.6, aim=(x, y, z)); P.light('POINT', (x, y - 0.6, z + 0.9), 3, 0xffc070, 0.1)
    for s in (-1, 1): q = P.B('popdoor'); W = w / 2 - 0.03; X = lambda a, c: tuple(sorted((s * a, s * c))); q.quad([(X(0.02, W)[0], 0, 0.0), (X(0.02, W)[1], 0, 0.0), (X(0.02, W)[1], 0, 0.84), (X(0.02, W)[0], 0, 0.84)], d['glassc']); [q.bz(*X(a, c), -0.008, 0.008, u, v, g, 0.002) for a, c, u, v in ((0, 0.02, 0, 0.84), (W - 0.02, W - 0.004, 0, 0.84), (0.02, W - 0.02, 0, 0.02), (0.02, W - 0.02, 0.82, 0.84))]; q.ball((s * (W - 0.05), 0.025, 0.4), 0.014, d['dark'], 10, 6); P.joint(q, (x - s * (w / 2 - 0.02), y + dp / 2 + 0.012, z + 0.125), 0, 'rot', 100 * s, 0, name=f'popper_{"LR"[s > 0]}')
    P.snap('grab', (x, y + dp / 2 + 0.3, z + 0.3), 0, z + 0.3, note='popcorn machine')


def pdoor(P, cx, y, w, h, m, name, ring):
    """Pair of padded swing doors with round windows in an E-W wall; they swing into the hall (+y)."""
    d = m_()
    for s in (-1, 1):
        q = P.B('pdoor'); W = w / 2 - 0.012; X = lambda a, c: tuple(sorted((-s * a, -s * c))); q.bz(*X(0, W), -0.028, 0.028, 0.012, h - 0.012, m, 0.006)
        for sy in (-1, 1): [q.ball((-s * (0.13 + (W - 0.26) * i / 3), sy * 0.03, 0.42 + 0.3 * j), 0.012, d['cgold'], 8, 5) for i in range(4) for j in range(3)]; q.cyl((-s * W / 2, sy * 0.028, h * 0.69), 0.2, 0.02, ring, 28, 'y'); q.cyl((-s * W / 2, sy * 0.036, h * 0.69), 0.165, 0.012, d['water'], 28, 'y'); q.box((-s * (W - 0.1), sy * 0.034, 1.08), (0.1, 0.012, 0.36), ring, 0.004); q.bz(*X(0.04, W - 0.04), *sorted((sy * 0.026, sy * 0.032)), 0.05, 0.28, ring, 0)
        P.joint(q, (cx + s * w / 2, y, 0), 0, 'rot', -88 * s, 0, name=f'{name}_{"LR"[s > 0]}')


def claw(P, x, y, rz, rnd):
    d = m_(); b = P.B('claw'); b.at((x, y, 0), rz); w = 0.95; pk = plain('i_clawp', 0xff4fa0, 0.35, coat=0.4); b.box((0, 0, 0.42), (w, w, 0.84), pk, 0.02); b.box((0, 0, 1.95), (w, w, 0.3), pk, 0.02); [b.box((sx * (w / 2 - 0.025), sy * (w / 2 - 0.025), 1.32), (0.045, 0.045, 1.0), d['chrome'], 0.006) for sx in (-1, 1) for sy in (-1, 1)]; G_ = lambda p, q: b.quad([(*p, 0.85), (*q, 0.85), (*q, 1.8), (*p, 1.8)], d['glassc']); e = w / 2 - 0.02; [G_(*t) for t in (((-e, -e), (e, -e)), ((e, -e), (e, e)), ((-e, e), (-e, -e)))]; b.bz(-e, e, e - 0.01, e, 0.84, 1.8, d['cnavy2'], 0)
    for i in range(34):
        X, Y = rnd.uniform(-0.33, 0.33), rnd.uniform(-0.3, 0.33); z = 0.92 + rnd.uniform(0, 0.16); c = d[('yellow', 'blue', 'green', 'pinkx', 'red', 'whiteP')[i % 6] if i % 6 != 3 else 'mustard']; b.ball((X, Y, z), 0.085, c, 12, 8, 0.95); b.ball((X, Y - 0.05, z + 0.09), 0.062, c, 12, 8); [b.ball((X + s * 0.045, Y - 0.05, z + 0.145), 0.024, c, 8, 6) for s in (-1, 1)]; [b.ball((X + s * 0.022, Y - 0.107, z + 0.1), 0.009, d['dark'], 6, 4) for s in (-1, 1)]
    b.bar((-e, 0.05, 1.76), (e, 0.05, 1.76), 0.014, d['chrome'], 8); b.box((0.1, 0.05, 1.74), (0.12, 0.12, 0.07), d['chrome'], 0.01); b.bar((0.1, 0.05, 1.7), (0.1, 0.05, 1.48), 0.006, d['chrome'], 6); b.cyl((0.1, 0.05, 1.46), 0.035, 0.05, d['chrome'], 14); [b.pipe([(0.1, 0.05, 1.45), (0.1 + 0.07 * math.cos(a), 0.05 + 0.07 * math.sin(a), 1.41), (0.1 + 0.075 * math.cos(a), 0.05 + 0.075 * math.sin(a), 1.33), (0.1 + 0.03 * math.cos(a), 0.05 + 0.03 * math.sin(a), 1.28)], 0.008, d['chrome'], 7) for a in (0.5, 2.6, 4.7)]
    b.box((0, -e - 0.12, 0.86), (0.7, 0.24, 0.05), d['cblk'], 0.01); b.bar((-0.18, -e - 0.12, 0.88), (-0.18, -e - 0.12, 1.0), 0.009, d['chrome'], 8); b.ball((-0.18, -e - 0.12, 1.02), 0.03, d['red'], 14, 9); b.cyl((0.15, -e - 0.12, 0.895), 0.035, 0.03, d['led_y'], 18); b.box((0.0, -e - 0.018, 0.42), (0.34, 0.03, 0.3), d['cblk'], 0.01); b.box((0.33, -e - 0.018, 0.55), (0.12, 0.025, 0.2), d['steel'], 0.006); b.box((0.33, -e - 0.034, 0.58), (0.01, 0.006, 0.05), d['cblk'], 0); b.at(); P.put(b); P.pic('cin_claw', tf((x, y, 0), rz)(0, -w / 2 - 0.004, 1.95), 0.9, 0.257, rz, glow_=1.2); P.light('AREA', tf((x, y, 0), rz)(0, 0, 1.78), 9, 0xfff0ff, 0.6, aim=(x, y, 0.9)); P.snap('stand', tf((x, y, 0), rz)(0, -1.15, 0), rz + 180, note='claw machine')


def lobby(P, rnd):
    d = m_(); F = P.room('foyer', X0, X1, Y0, YM, H); G = P.room('lobby', G0, G1, YM, Y1, H); L = [(0, 1.0, d['cwine'], 0), (1.0, 1.07, d['cgold'], 0.02), (1.07, 3.3, d['cream'], 0), (3.3, 3.36, d['cgold'], 0.014), (3.36, H, d['cwinew'], 0)]; k = dict(base=d['cblk'], crown=d['cgold'])
    F.wall('W', L, t=0.1, **k); F.wall('E', L, t=0.1, **k); G.wall('W', L, t=0.12, sockets=(8.2,), **k); G.wall('E', L, t=0.12, sockets=(8.2,), **k); dh = 2.62
    G.wall('N', L, holes=[(4.62, 6.52, 0, dh), (20.48, 22.38, 0, dh)], t=0.12, case=d['cgold'], **k); G.wall('S', L, holes=[(X0, X1, 0, H), (4.85, 5.95, 0, 2.3), (21.05, 22.15, 0, 2.3)], t=0.14, **k)
    # carpet with a brass strip; terrazzo by the doors
    b = P.B('floor'); b.bz(X0, X1, 2.95, 4.35, -0.02, 0.0, d['marble'], 0); b.bz(X0, X1, 4.35, 4.4, -0.02, 0.003, d['cgold'], 0); b.bz(X0, X1, 4.4, YM, -0.02, -0.003, d['cblk'], 0); b.bz(G0, G1, YM, Y1 + 0.13, -0.02, -0.003, d['cblk'], 0); P.put(b); u = 2.4
    for (a0, a1, c0, c1) in ((X0, X1, 4.4, YM), (G0, G1, YM, Y1 + 0.12)): P.pic('cin_carpet', ((a0 + a1) / 2, (c0 + c1) / 2, 0.0), a1 - a0, c1 - c0, 0, rx=0, rough=0.95, uv=(a0 / u, c0 / u, a1 / u, c1 / u))
    c = P.B('ceil'); c.bz(X0 - 0.05, X1 + 0.05, Y0 - 0.1, YM, H, H + 0.03, d['cream'], 0); c.bz(G0 - 0.05, G1 + 0.05, YM, Y1 + 0.05, H, H + 0.03, d['cream'], 0)
    for cx, cy, r in ((13.5, 5.6, 1.7), (13.5, 9.0, 1.7), (7.0, 9.7, 1.4), (20.0, 9.7, 1.4)):                    # stepped deco discs with bulbs
        for i in range(3): c.lathe((cx, cy, H), [(r - 0.38 * i, -0.05 * i), (r - 0.38 * i, -0.05 * (i + 1)), (0.0005, -0.05 * (i + 1))][::-1], d[('cgold', 'cream', 'cwine')[i]], 48, caps=False)
        n = int(r * 14); [c.ball((cx + (r - 0.19) * math.cos(2 * math.pi * i / n), cy + (r - 0.19) * math.sin(2 * math.pi * i / n), H - 0.065), 0.034, d['warmb'], 10, 6) for i in range(n)]; c.lathe((cx, cy, H - 0.15), [(0.12, 0), (0.16, -0.05), (0.42, -0.16), (0.44, -0.22), (0.34, -0.3), (0.0005, -0.36)][::-1], d['warmb'], 32, caps=False); c.torus((cx, cy, H - 0.35), 0.44, 0.02, d['cgold'], 36, 8)
        P.light('AREA', (cx, cy, H - 0.6), 92 * r / 1.7, 0xfff0e0, 1.3, aim=(cx, cy, 0))
    ceiling_bits(c, [(10.2, 9.8), (16.8, 9.8)], H); ceiling_bits(c, [(10.2, 5.6)], H, 'smoke'); P.put(c, 'lobby:C')
    for x, t in ((8.9, ('BYE, FANS', 'NO REFUNDS')), (18.1, ('MIND THE SUN', 'WAKE UP'))): leaf = entry(P, x, d['brass'], 'brass', 2.52, 2.75, y=3.05, lim=88); [stick(P.text(t_, (x + dx, 3.09, 1.68), 0.1, d['cwine'], 180, extrude=0.002), leaf[dx > 0]) for t_, dx in zip(t, (0.55, -0.55))]
    # ---- the bar
    bx0, bx1, by, bz_ = 8.9, 18.1, 9.85, 1.04; b = P.B('bar'); b.bz(bx0, bx1, by + 0.08, by + 0.7, 0, 0.1, d['cblk'], 0); b.bz(bx0, 12.6, by, by + 0.05, 0.1, 0.42, d['cwine'], 0.01); b.bz(12.6, bx1, by, by + 0.05, 0.1, bz_ - 0.05, d['cwine'], 0.01); [b.bz(x - 0.02, x + 0.02, by + 0.05, by + 0.72, 0.1, bz_ - 0.05, d['cwine'], 0.004) for x in (bx0 + 0.02, 12.6, bx1 - 0.02)]; b.bz(bx0 - 0.04, bx1 + 0.04, by - 0.06, by + 0.76, bz_ - 0.05, bz_, d['marble'], 0.014); b.bz(bx0, bx1, by + 0.05, by + 0.72, 0.1, 0.13, d['cblk'], 0)
    for i in range(12): x = 12.85 + 0.46 * i; b.box((x, by - 0.012, 0.55), (0.4, 0.03, 0.72), d['cwine'], 0.012); b.cyl((x, by - 0.03, 0.55), 0.09, 0.016, d['cgold'], 20, 'y'); [b.box((x + 0.15 * math.cos(a), by - 0.03, 0.55 + 0.15 * math.sin(a)), (0.09, 0.012, 0.018), d['cgold'], 0.003, R=roty(-a)) for a in [math.pi * q / 4 for q in range(8)]]
    b.quad([(bx0 + 0.02, by + 0.01, 0.42), (12.6, by + 0.01, 0.42), (12.6, by + 0.01, bz_ - 0.05), (bx0 + 0.02, by + 0.01, bz_ - 0.05)], d['glassc']); [b.bz(x - 0.012, x + 0.012, by - 0.004, by + 0.024, 0.42, bz_ - 0.05, d['cgold'], 0.002) for x in (bx0 + 0.02, 10.13, 11.37, 12.59)]; [b.bz(bx0 + 0.03, 12.58, by + 0.06, by + 0.6, z - 0.015, z, d['glassc'] if z > 0.5 else d['cwine'], 0) for z in (0.44, 0.72)]; b.bar((bx0 + 0.05, by + 0.07, bz_ - 0.07), (12.58, by + 0.07, bz_ - 0.07), 0.009, d['strip'] if 'strip' in d else d['tube'], 6); b.bar((bx0 + 0.05, by + 0.07, 0.70), (12.58, by + 0.07, 0.70), 0.007, d['strip'] if 'strip' in d else d['tube'], 6); P.put(b)
    g = Goods(P, 'candy'); [g.row((bx0 + 0.06, by + 0.09, 0), 0, 3.6, (4, 1, 4), rnd, 0.86, 0.24, 0.03, 2, z) for z in (0.445, 0.725)]; g.done(); P.light('AREA', (10.7, by + 0.12, 0.96), 12, 0xffe8c8, 1.4, aim=(10.7, by + 0.3, 0.4))
    popmachine(P, 9.75, by + 0.36, bz_, rnd); register(P, (12.05, by + 0.12, bz_), 180); register(P, (15.0, by + 0.12, bz_), 180)
    b = P.B('ontop'); z = bz_
    for i, (x, s) in enumerate(((10.55, 1.0), (10.78, 1.25), (11.06, 1.6))): bucket(b, x, by + 0.3, z, s, True, rnd, 30 + 14 * i)
    [bucket(b, 11.35 + 0.0, by + 0.34, z + 0.032 * i, 1.0, False) for i in range(9)]; napkins(b, 12.75, by + 0.22, z); [cup(b, 13.05 + 0.13 * i, by + 0.25, z, (0.9, 1.1, 1.35)[i], ('stripeR', 'cnavy2', 'stripeR')[i]) for i in range(3)]
    b.push((13.95, by + 0.36, z)); b.box((0, 0, 0.09), (0.78, 0.5, 0.18), d['steel'], 0.012); [b.cyl((0, -0.18 + 0.052 * i, 0.195), 0.016, 0.72, d['chrome'], 12, 'x') for i in range(8)]; [b.smooth_lathe((-0.3 + 0.2 * (i % 3) + 0.0, -0.154 + 0.104 * (i // 3), 0.224), [(0.0008, 0), (0.014, 0.006), (0.017, 0.03), (0.017, 0.15), (0.014, 0.174), (0.0008, 0.18)], d['sausage'], 12, R=roty(math.pi / 2)) for i in range(12) if i != 7]; [b.box((s * 0.4, 0, 0.32), (0.012, 0.5, 0.3), d['glassc'], 0) for s in (-1, 1)]; b.box((0, -0.05, 0.475), (0.82, 0.46, 0.012), d['glassc'], 0); b.pop()
    b.push((16.6, by + 0.38, z)); b.box((0, 0.08, 0.34), (1.3, 0.4, 0.68), d['steel'], 0.02); b.box((0, -0.12, 0.6), (1.3, 0.12, 0.2), d['stripeR'], 0.02); b.box((0, -0.13, 0.03), (1.2, 0.26, 0.05), d['cblk'], 0.006); [b.box((-0.5 + 0.2 * i, -0.19, 0.6), (0.15, 0.012, 0.13), d[('stripeR', 'mustard', 'green', 'blue', 'whiteP', 'cwine')[i]], 0.006) for i in range(6)]; [(b.cyl((-0.5 + 0.2 * i, -0.14, 0.47), 0.018, 0.07, d['cblk'], 12), b.box((-0.5 + 0.2 * i, -0.13, 0.42), (0.03, 0.09, 0.012), d['chrome'], 0.003)) for i in range(6)]; cup(b, -0.1, -0.14, 0.056, 1.3, 'stripeR', False); b.pop()
    for i in range(4):
        for j in range(6): b.lathe((17.45 + 0.13 * i, by + 0.5, z + 0.02 * j), [(0.034, 0), (0.05, 0.16)], d[('stripeR', 'stripeW')[i % 2]], 16, caps=False)
    P.put(b); P.text('FIZZ', (16.6, by + 0.17, z + 0.74) if 0 else (16.6, by + 0.178, z + 0.6 - 0.0), 0.001, d['whiteP'], 0) if 0 else None; P.snap('put', (13.4, by + 0.1, bz_), 0, bz_, note='popcorn bar'); P.snap('stand', (12.0, by - 0.95, 0), 180, note='popcorn bar, customer'); P.snap('stand', (12.0, by + 1.15, 0), 0, note='behind the popcorn bar', who='bix')
    # back bar with boards
    b = P.B('backbar'); b.at((0, Y1, 0)); b.bz(9.0, 18.0, -0.5, 0, 0, 0.9, d['cwine'], 0.012); b.bz(8.98, 18.02, -0.53, 0, 0.9, 0.94, d['marble'], 0.01); [b.box((9.45 + 0.9 * i, -0.51, 0.47), (0.82, 0.02, 0.74), d['cwinew'], 0.008) for i in range(10)]; [b.bar((9.25 + 0.9 * i, -0.545, 0.76), (9.65 + 0.9 * i, -0.545, 0.76), 0.009, d['cgold'], 8) for i in range(10)]
    for i, x in enumerate((9.6, 12.7, 15.8)): b.box((x + 0.9 - 0.0, -0.06, 2.55), (2.62, 0.1, 1.72), d['cgold'], 0.02)
    b.bz(8.9, 18.3, -0.5, 0, 3.44, 3.5, d['cgold'], 0.01); [bucket(b, 9.3 + 0.3 * i, -0.24, 0.94, 1.5, i % 3 != 1, rnd, 24) for i in range(8)]; [b.box((12.3 + 0.42 * i, -0.25, 0.94 + 0.11 + 0.0), (0.36, 0.34, 0.22), d['card'], 0.006) for i in range(3)]; [cup(b, 13.9 + 0.12 * i, -0.2, 0.94 , 1.2, ('stripeR', 'cnavy2')[i % 2], False) for i in range(9)]
    b.push((15.9, -0.27, 0.94)); b.box((0, 0, 0.25), (0.62, 0.42, 0.5), d['steel'], 0.014); b.box((0, -0.213, 0.27), (0.5, 0.012, 0.3), d['glassc'], 0); rn = random.Random(3); [b.prism([(0, 0.05), (0.045, -0.03), (-0.045, -0.03)], 0, 0.006, d['nacho'], R=rotz(rn.uniform(0, 6)) @ rotx(rn.uniform(-0.8, 0.8)), off=(rn.uniform(-0.22, 0.22), rn.uniform(-0.12, 0.12) - 0.0, 0.5 + rn.uniform(0.02, 0.1))) for _ in range(46)]; b.pop(); b.cyl((16.6, -0.26, 0.94 + 0.17), 0.13, 0.34, d['mustard'], 22); b.cyl((16.6, -0.26, 1.29), 0.135, 0.03, d['steel'], 22); [b.cyl((17.0 + 0.2 * i, -0.24, 0.94 + 0.13), 0.075, 0.26, d[('sauce', 'yellow', 'green')[i]], 18) for i in range(3)]; P.put(b, 'lobby:N')
    for i, x in enumerate((10.5, 13.6, 16.7)): P.pic('cin_menu%d' % (i + 1), (x, Y1 - 0.118, 2.55), 2.44, 1.586, 0, 'lobby:N', glow_=0.9); P.light('AREA', (x, Y1 - 1.0, 3.3), 14, 0xfff0e0, 1.2, aim=(x, Y1, 2.2))
    b = P.B('valance'); [(b.box((9.0 + 0.3 * i, by + 0.05, 3.5), (0.29, 0.08, 0.36), d[('stripeR', 'stripeW')[i % 2]], 0.004), b.cyl((9.0 + 0.3 * i, by + 0.05, 3.32), 0.145, 0.078, d[('stripeR', 'stripeW')[i % 2]], 20, 'y')) for i in range(31)]; bulbs(b, [(9.0 + 0.3 * i, by - 0.02, 3.62) for i in range(31)], d['warmb'], 0.035); P.put(b, 'lobby:C')
    # ---- doors to the hall and their boards
    for x, t in ((5.57, 'SCREEN 1'), (21.43, 'ALSO SCREEN 1')): pdoor(P, x, 12.17, 1.84, 2.6, d['cwine'], f'hall{int(x)}', d['cgold']); b = P.B('board'); b.box((x, Y1 - 0.05, 3.05), (2.5, 0.1, 0.62), d['cblk'], 0.02); bulbs(b, [(x - 1.2 + 0.2 * i, Y1 - 0.105, 3.05 + s * 0.27) for i in range(13) for s in (-1, 1)], d['warmb'], 0.024); P.put(b, 'lobby:N'); P.text(t, (x, Y1 - 0.105, 3.05), 0.27 if len(t) < 10 else 0.22, d['led_y'], 0, 'lobby:N', extrude=0.01); P.snap('door', (x, Y1 - 1.2, 0), 180, note='hall door')
    b = P.B('podium'); b.at((7.15, 11.05, 0), 90); b.box((0, 0, 0.5), (0.5, 0.4, 1.0), d['cwine'], 0.02); b.box((0, -0.02, 1.02), (0.6, 0.5, 0.05), d['cgold'], 0.01); b.box((0, -0.21, 0.55), (0.34, 0.012, 0.5), d['cgold'], 0.004); b.box((-0.12, 0, 1.075), (0.2, 0.14, 0.06), d['cblk'], 0.01); b.cyl((0.16, 0.02, 1.06), 0.07, 0.03, d['stripeR'], 18); P.put(b); P.text('TICKETS', tf((7.15, 11.05, 0), 90)(0, -0.219, 0.62), 0.08, d['cwine'], 90, extrude=0.002); P.text('OR EXCUSES', tf((7.15, 11.05, 0), 90)(0, -0.219, 0.5), 0.05, d['cwine'], 90, extrude=0.002)
    for c_, nm, t in ((5.4, 'wc', 'RESTROOMS'), (21.6, 'staff', 'STAFF CRYING ROOM')): door(P, G, 'S', c_, 1.1, 2.3, 'panel', d['cwine'], name=nm, hinge=-1 if c_ < 9 else 1, lim=80); P.text(t, (c_, YM + 0.02, 2.62), 0.14 if len(t) < 12 else 0.12, d['cwine'], 180, 'lobby:S', extrude=0.004)
    # ---- posters, standee, giant bucket, benches, ropes
    for R, side, c_, img in ((F, 'W', 5.9, 'film1'), (F, 'E', 5.9, 'film2'), (G, 'W', 9.0, 'film3'), (G, 'W', 10.7, 'movie'), (G, 'E', 10.75, 'film4')):
        b = P.B('case'); R.on(b, side, c_, 2.1); b.box((0, -0.03, 0), (1.32, 0.06, 1.86), d['cgold'], 0.014); bulbs(b, [(-0.6 + 0.2 * i, -0.07, s * 0.87) for i in range(7) for s in (-1, 1)] + [(s * 0.6, -0.07, -0.67 + 0.19 * i) for i in range(8) for s in (-1, 1)], d['warmb'], 0.022); P.put(b, f'{R.key}:{side}'); P.on(img, R, side, c_, 2.1, 1.08, 1.62, 0.068, glow_=0.7)
    P.on('cin_rules', G, 'E', 9.25, 1.95, 0.72, 1.02, frame=d['cgold']); P.on('cin_times', F, 'W', 4.0, 2.4, 1.1, 0.27, glow_=1.6, frame=d['cblk'])
    b = P.B('giant'); cx, cy = 20.4, 8.3; r0, r1, h = 0.52, 0.72, 1.55
    for i in range(20): a, c_ = 2 * math.pi * i / 20, 2 * math.pi * (i + 1) / 20; Q = lambda r, t, zz: (cx + r * math.cos(t), cy + r * math.sin(t), zz); b.quad([Q(r0, a, 0.06), Q(r0, c_, 0.06), Q(r1, c_, h), Q(r1, a, h)], d[('stripeR', 'stripeW')[i % 2]])
    b.torus((cx, cy, h), r1, 0.03, d['stripeW'], 40, 8); b.cyl((cx, cy, 0.04), 0.62, 0.08, d['cblk'], 32); rn = random.Random(5)
    for i in range(46): a, q = rn.uniform(0, 6.28), math.sqrt(rn.random()) * 0.62; X, Y, Z_ = cx + q * math.cos(a), cy + q * math.sin(a), h + 0.02 + 0.42 * (1 - (q / 0.62) ** 2) * rn.uniform(0.7, 1); m = d[('pop1', 'pop2', 'pop1')[i % 3]]; [b.ball((X + dx, Y + dy, Z_ + dz), rr, m, 10, 7) for dx, dy, dz, rr in ((0, 0, 0, 0.1), (0.085, 0.02, 0.03, 0.07), (-0.06, 0.06, 0.04, 0.07), (0, -0.075, 0.03, 0.068))]
    P.put(b); P.text('PLEASE DO NOT SIT', (cx - 0.0, cy - 0.665, 0.86), 0.09, d['cwine'], 0, extrude=0.004); P.snap('stand', (19.0, 9.0, 0), 115, note='giant popcorn')
    b = P.B('standee'); b.at((8.35, 6.75, 0), 38); b.box((0, 0.03, 0.62), (0.72, 0.014, 1.2), d['card'], 0.004); b.box((0, 0.02, 1.52), (0.62, 0.014, 0.64), d['card'], 0.004); b.box((0, 0.14, 0.02), (0.76, 0.4, 0.03), d['card'], 0.004); b.bar((0, 0.32, 0.03), (0, 0.04, 1.0), 0.012, d['card'], 6)
    col = dict(f=plain('i_stf', 0xd9a070, 0.6), g=plain('i_stg', 0x3a4a32, 0.6)); b.box((0, 0.012, 0.92), (0.66, 0.012, 0.56), col['g'], 0.004); b.box((0, 0.012, 0.36), (0.5, 0.012, 0.6), d['cnavy2'], 0.004); b.box((0, 0.004, 1.5), (0.42, 0.014, 0.44), col['f'], 0.01); b.box((0, -0.002, 1.68), (0.46, 0.014, 0.12), d['cblk'], 0.01); b.box((0, -0.01, 1.62), (0.46, 0.012, 0.05), d['red'], 0.002); [b.cyl((s * 0.09, -0.004, 1.51), 0.04, 0.01, d['whiteP'], 16, 'y') for s in (-1, 1)]; [b.cyl((s * 0.09, -0.012, 1.51), 0.018, 0.008, d['dark'], 12, 'y') for s in (-1, 1)]; b.box((0, -0.004, 1.37), (0.14, 0.01, 0.018), d['dark'], 0.002); [b.box((s * 0.4, 0.0, 1.1), (0.16, 0.014, 0.42), col['f'], 0.01, R=roty(s * 0.5)) for s in (-1, 1)]; [b.box((s * 0.52, -0.01, 1.34), (0.18, 0.02, 0.18), col['f'], 0.012) for s in (-1, 1)]; P.put(b)['movable'] = 1; P.text('MAX KNUCKLE', tf((8.35, 6.75, 0), 38)(0, 0.003, 0.95), 0.085, d['led_y'], 38, extrude=0.002); P.text('TAKE A PHOTO $5', tf((8.35, 6.75, 0), 38)(0, 0.003, 0.5), 0.06, d['whiteP'], 38, extrude=0.002)
    claw(P, 4.15, 11.2, 0, rnd) if 0 else claw(P, G0 + 0.55, 8.15, 90, rnd); r = ropes(14.6, 18.2, 8.1, 3); r.name = 'cinema_ropes'; o = r.done(P.w((0, 0, 0)), 0, coll=P.c); r = ropes(16.4, 18.2, 6.6, 1); o = r.done(P.w((0, 0, 0)), 0, coll=P.c)
    b = P.B('bench'); [b.box((18.95, 6.0, 0.24), (0.5, 1.7, 0.4), d['cwine'], 0.03), b.box((18.95, 6.0, 0.47), (0.56, 1.76, 0.12), d['cvel'], 0.045)]; b = b; P.put(b) if 0 else None
    b = P.B('bits'); popcorn(b, 10.4, 9.3, 0.002, 26, 0.7, 0.35, rnd); popcorn(b, 13.2, 8.8, 0.002, 12, 0.8, 0.3, rnd); popcorn(b, 19.6, 9.1, 0.002, 14, 0.4, 0.4, rnd); popcorn(b, 5.6, 11.3, 0.002, 14, 0.6, 0.4, rnd); bin_(b, 8.4, 10.1, 0, 0.2, 0.75, d['cgold'], seed=3); bin_(b, 18.75, 10.1, 0, 0.2, 0.75, d['cgold'], seed=8); bin_(b, 19.3, 4.9, 0, 0.18, 0.7, d['cgold'], seed=5); P.put(b)
    for i in range(16): x, y = rnd.uniform(4.2, 7.6), rnd.uniform(9.9, 11.7); P.pic('cin_stub', (x, y, 0.004 + 0.0004 * i), 0.09, 0.042, rnd.uniform(0, 360), rx=0, rough=0.9)
    b = P.B('ext'); G.on(b, 'E', 7.85, 0.35); extinguisher(b); P.put(b, 'lobby:E'); b = P.B('plants'); [pot(b, x, y, 0, 1.5, 'snake', i, d['cgold']) for i, (x, y) in enumerate(((7.72, 4.75), (19.25, 7.05)))]; P.put(b)
    # box office
    b = P.B('office'); b.box((13.5, 1.75, 0.97), (1.2, 0.5, 0.05), d['wood'], 0.01); b.box((13.5, 1.62, 1.03), (0.16, 0.1, 0.02), d['cblk'], 0.004); b.pipe([(13.5, 1.62, 1.04), (13.5, 1.6, 1.2), (13.5, 1.5, 1.28)], 0.007, d['cblk'], 8); b.ball((13.5, 1.49, 1.29), 0.022, d['cblk'], 10, 7); b.cyl((13.5, 1.35, 2.42), 0.3, 0.04, d['warmb'], 28); P.put(b); screen(P, b := P.B('officepc'), (13.85, 1.72, 0.995), 200, 'cin_times', 0.34, 0.24); P.put(b); P.light('AREA', (13.5, 1.35, 2.38), 14, 0xffdcae, 0.6, aim=(13.5, 1.35, 1.0)); P.pic('cin_rules', (13.05, 1.62, 1.2), 0.24, 0.34, 0)


def hall(P, rnd):
    d = m_(); A = P.room('hall', A0, A1, B0, B1, HA); L = [(0, 0.9, d['cblk'], 0), (0.9, 0.96, d['cgold'], 0.02), (0.96, HA, d['cnavy'], 0)]
    A.wall('W', L, t=0.14, base=d['cblk']); A.wall('E', L, t=0.14, base=d['cblk']); A.wall('N', L, t=0.14); A.wall('S', L, holes=[(4.6, 6.54, 0, 2.64), (20.46, 22.4, 0, 2.64)], t=0.11)
    top = lambda k: RISE * k; b = P.B('steps'); xa, xb = 6.6, 20.4
    for k in range(1, ROWS):
        y1, y0 = YF - PITCH * k, (YF - PITCH * (k + 1)) if k < ROWS - 1 else B0; b.bz(xa, xb, y0, y1, 0 if k == 1 else top(k - 1) - 0.02, top(k), d['cblk'], 0); b.bz(xa + 0.02, xb - 0.02, y0, y1 - 0.02, top(k) - 0.002, top(k) + 0.004, d['cnavy2'], 0); b.bz(xa, xb, y1 - 0.04, y1 + 0.008, top(k) - 0.03, top(k) + 0.008, d['cgold'], 0.002)
        for x0, x1 in ((xa, 7.72), (19.28, xb)): b.bz(x0, x1, y1, y1 + 0.34, 0 if k == 1 else top(k - 1), top(k) - RISE / 2, d['cnavy2'], 0); b.bz(x0, x1, y1 + 0.30, y1 + 0.348, top(k) - RISE / 2 - 0.03, top(k) - RISE / 2 + 0.006, d['cgold'], 0.002); b.box(((x0 + x1) / 2, y1 + 0.346, top(k) - RISE / 2 - 0.06), (0.5, 0.012, 0.025), d['step'], 0.002); b.box(((x0 + x1) / 2, y1 + 0.006, top(k) - 0.06), (0.5, 0.012, 0.025), d['step'], 0.002)
        y0f = y0
        for x, s in ((xa, -1), (xb, 1)): b.bz(*sorted((x, x + s * 0.03)), y0, y1, 0, top(k) + 0.02, d['cwinew'], 0)
    for x in (xa - 0.02, xb + 0.02):                                             # brass rail along the climbing block
        P0 = [(x, YF - PITCH * k - 0.1, top(k) + 0.95) for k in range(1, ROWS)]; b.pipe([*P0, (x, B0 + 0.05, top(ROWS - 1) + 0.95)], 0.022, d['cgold'], 10); [b.bar((x, y, z - 0.95), (x, y, z), 0.016, d['cgold'], 8) for _, y, z in P0]
    b.bz(A0, A1, YF - PITCH, B1, -0.02, 0.0, d['cnavy2'], 0); b.bz(A0, xa - 0.03, B0 - 0.14, YF - PITCH, -0.02, 0.0, d['cnavy2'], 0); b.bz(xb + 0.03, A1, B0 - 0.14, YF - PITCH, -0.02, 0.0, d['cnavy2'], 0); [b.bz(*sorted((x, x + s * 0.02)), B0 + 0.1, 25.8, 0.0, 0.012, d['step'], 0) for x, s in ((A0 + 0.12, 1), (xa - 0.14, 1), (A1 - 0.14, 1), (xb + 0.12, 1))]; P.put(b)
    # seats: one mesh each, shared by the whole hall
    src = {'arm': armrest(P)}; src['arm'].location = P.w((13.5 - 5.55, YF - 0.66, 0)); src['arm'].rotation_euler = (0, 0, math.pi); names = P.B('plates')
    for k in range(ROWS):
        xl = k in (2, 5); y = YF - PITCH * k - 0.66 - 0.08 * xl; z = top(k); W = [0.925] * 4 + [1.85] * 2 + [0.925] * 4 if xl else [0.925] * 12; x = 13.5 - sum(W) / 2
        for q in np.cumsum([0, *W]): (k or q) and P.copy(src['arm'], (x + float(q), y, z), 180)
        for i, w in enumerate(W):
            c = x + w / 2; x += w
            if w not in src: src[w] = seat(P, w, 'seat' if w < 1 else 'loveseat'); o = src[w]; o.location = P.w((c, y, z)); o.rotation_euler = (0, 0, math.pi)
            else: o = P.copy(src[w], (c, y, z), 180)
            if w > 1 or (i in (3, 6, 8) and not xl): P.snap('sit', (c, y, z + 0.45), 180, 0.45, 'brutus' if w > 1 else 'both', note=f'row {k + 1} seat {i + 1}')
        names.box((7.76, y + 0.12, z + 0.012), (0.2, 0.2, 0.006), d['cgold'], 0.002); P.text('ABCDEFGH'[k], (7.76, y + 0.12, z + 0.016), 0.13, d['cblk'], 180, rx=0, extrude=0.001)
    rn = random.Random(17)
    for (k, i, kind) in ((1, 3, 'b'), (3, 9, 'c'), (4, 12, 'b'), (6, 5, 'c'), (0, 8, 'c')):                       # leftovers in the arm rests and under the seats
        y = YF - PITCH * k - 0.66; X = 13.5 - 5.55 + 0.925 * i; cup(names, X, y + 0.24, top(k) + 0.572, 1.0, 'stripeR'); popcorn(names, X + 0.3, y + 0.5, top(k) + 0.005, 16, 0.4, 0.14, rn)
        if kind == 'b': names.push((X + 0.5, y + 0.42, top(k) + 0.08), R=rotz(0.6) @ rotx(1.45)); bucket(names, 0, 0, -0.08, 1.0, False); names.pop()
    P.put(names)
    # stage, frame, curtain, screen
    b = P.B('stage'); b.bz(A0, A1, 26.6, B1, 0, SZ - 0.04, d['cblk'], 0); b.bz(A0, A1, 26.52, B1, SZ - 0.04, SZ, d['cplank'], 0.01); b.bz(A0, A1, 26.56, 26.6, 0.06, SZ - 0.06, d['cwinew'], 0.0); [b.box((A0 + 0.45 + 0.9 * i, 26.55, 0.46), (0.78, 0.03, 0.62), d['cwine'], 0.012) for i in range(20)]; b.bz(A0, A1, 26.5, 26.56, SZ - 0.1, SZ + 0.012, d['cgold'], 0.008); [(b.lathe((A0 + 1.2 + 1.1 * i, 26.85, SZ), [(0.1, 0), (0.11, 0.05), (0.09, 0.09)], d['cgold'], 18), b.ball((A0 + 1.2 + 1.1 * i, 26.87, SZ + 0.09), 0.055, d['warmb'], 12, 7)) for i in range(15)]
    for x in (6.0, 21.0): [b.bz(x - 0.8, x + 0.8, 26.5 - 0.3 * (4 - i), 26.52, SZ * i / 5, SZ * (i + 1) / 5, d['cplank'], 0.008) for i in range(4)]
    fx = SW / 2 + 0.28; [b.box((13.5 + s * fx, SY - 0.12, SZ + SH / 2 + 0.1), (0.42, 0.5, SH + 0.4), d['cgold'], 0.05) for s in (-1, 1)]; [b.box((13.5 + s * fx, SY - 0.38, SZ + 0.4 + 0.62 * i), (0.3, 0.05, 0.42), d['cwine'], 0.014) for s in (-1, 1) for i in range(10)]; b.box((13.5, SY - 0.12, SZ + SH + 0.3), (SW + 1.4, 0.512, 0.5), d['cgold'], 0.05); [b.box((13.5 - 6.6 + 1.1 * i, SY - 0.39, SZ + SH + 0.3), (0.86, 0.05, 0.26), d['cwine'], 0.014) for i in range(13)]; b.bz(13.5 - SW / 2 - 0.1, 13.5 + SW / 2 + 0.1, SY + 0.01, SY + 0.08, SZ - 0.02, SZ + SH + 0.1, d['cblk'], 0)
    a = [math.pi * q / 8 for q in range(9)]; b.prism([(1.15 * math.cos(t), 0.85 * math.sin(t)) for t in a], 0, 0.3, d['cgold'], R=np.array([[1.0, 0, 0], [0, 0, -1.0], [0, 1.0, 0]]), off=(13.5, SY - 0.1, SZ + SH + 0.5)); [b.bar((13.5, SY - 0.42, SZ + SH + 0.55), (13.5 + 1.0 * math.cos(t), SY - 0.42, SZ + SH + 0.55 + 0.72 * math.sin(t)), 0.03, d['cwine'], 6) for t in a]; [b.box((13.5 + s * 8.45, 27.95, 2.6), (0.7, 0.55, 1.9), d['cblk'], 0.04) for s in (-1, 1)]; [b.cyl((13.5 + s * 8.45, 27.67, 2.2 + 0.7 * q), 0.24 - 0.06 * q, 0.03, d['dark'], 24, 'y') for s in (-1, 1) for q in (0, 1)]; P.put(b)
    P.on('cin_screen', A, 'N', 13.5, SZ + SH / 2, SW, SH, B1 - SY, wall=None, glow_=1.9, rough=0.9).name = 'SCREEN_cinema'
    L_ = P.light('AREA', (13.5, SY - 0.35, SZ + SH / 2), 900, 0xd8a090, 6.0, aim=(13.5, 14, 1.5)); L_.data.shape = 'RECTANGLE'; L_.data.size, L_.data.size_y = SW * 0.9, SH * 0.8; L_['show'] = 0.3; L_.visible_camera = False
    for s in (-1, 1):                                                            # curtain, drawn aside; slides towards the middle
        x0, x1 = sorted((13.5 + s * 9.0, 13.5 + s * 7.45)); o = drape(P, x0 - 13.5 - s * 8.2, x1 - 13.5 - s * 8.2, 0, 8.15, SZ + 0.03, d['cvel'], amp=0.13, name='curtain', n=9); o.location = P.w((13.5 + s * 8.2, 28.5, 0)); o['joint'], o['axis'], o['lim'], o['rest'], o['open'] = 'slidex', 'z', -s * 5.0, 0.0, 0.0; o['base'] = list(o.location); o.name = f'JOINT_cinema_curtain_{"LR"[s > 0]}'
    b = P.B('valance'); n = 20; [b.lathe((A0 + 0.45 + 0.9 * i, 28.1, 8.75), [(0.5, 0), (0.44, -0.25), (0.28, -0.46), (0.0005, -0.55)][::-1], d['cvel' if i % 2 else 'cveld'], 14, caps=False, a0=math.pi, a1=2 * math.pi) for i in range(n)]; b.bz(A0, A1, 28.02, 28.5, 8.7, HA, d['cveld'], 0.02); b.bz(A0, A1, 27.56, 28.05, 8.72, 8.84, d['cgold'], 0.012); P.put(b, 'hall:C')
    P.snap('screen', (13.5, SY - 0.02, SZ), 0, SZ, note='lower edge of the screen: screen characters step out here'); P.snap('stand', (13.5, 27.7, SZ), 0, note='stage'); P.snap('stand', (11.0, 24.6, 0), 180, note='in front of the stage')
    # side walls: padded panels, pleats, sconces; stars overhead
    b = P.B('panels')
    for s, x in ((1, A0), (-1, A1)):
        for i in range(7):
            y = 13.35 + 2.1 * i; zt = 8.9; b.box((x + s * 0.05, y, 5.0), (0.1, 1.45, 7.4), d['cwinew'], 0.03); [b.box((x + s * 0.105, y - 0.54 + 0.27 * q, 5.0), (0.05, 0.235, 7.1), d['cvel'], 0.022) for q in range(5)]
            if i < 6: Y = y + 1.05; b.box((x + s * 0.05, Y, 4.6), (0.1, 0.36, 5.6), d['cgold'], 0.02); [b.lathe((x + s * 0.12, Y, 3.6 + 0.0), [(0.05, -0.34), (0.16, -0.1), (0.17, 0.0), (0.17, 0.02)], d['cgold'], 18, a0=-math.pi / 2 if s > 0 else math.pi / 2, a1=math.pi / 2 if s > 0 else 1.5 * math.pi), b.ball((x + s * 0.17, Y, 3.66), 0.085, d['housel'], 14, 8)]; o = P.light('POINT', (x + s * 0.42, Y, 3.95), 70, 0xffd6a8, 0.12); o['house'] = 0.07
    P.put(b); c = P.B('ceil'); c.bz(A0 - 0.1, A1 + 0.1, B0 - 0.1, B1 + 0.1, HA, HA + 0.05, d['cnavy'], 0); rs = random.Random(4)
    for _ in range(300): c.ball((rs.uniform(A0 + 0.3, A1 - 0.3), rs.uniform(B0 + 2.3, 27.4), HA - 0.004), rs.choice((0.012, 0.016, 0.024)), d['starl'], 6, 4)
    [c.bz(A0, A1, y - 0.12, y + 0.12, HA - 0.32, HA, d['cblk'], 0.02) for y in (16.6, 20.8, 25.0)]; P.put(c, 'hall:C')
    for y in (16.0, 21.0): o = P.light('AREA', (13.5, y, HA - 0.5), 900, 0xffe6cc, 5.0, aim=(13.5, y, 0)); o['house'] = 0.05
    for s, x, r in ((1, A0, 90), (-1, A1, -90)): b = P.B('exit'); A.on(b, 'W' if s > 0 else 'E', 24.4, 0); b.box((0, -0.097, 1.15), (1.5, 0.194, 2.3), d['cblk'], 0.012); b.box((0, -0.2, 1.02), (1.2, 0.04, 0.08), d['chrome'], 0.008); b.box((0, -0.12, 2.6), (0.72, 0.24, 0.3), d['cblk'], 0.012); P.put(b); P.text('EXIT', (x + s * 0.246, 24.4, 2.6), 0.2, d['exitg'], r, extrude=0.006); P.light('POINT', (x + s * 0.5, 24.4, 2.6), 3, 0x3dff7a, 0.1)
    # projection booth over the last rows
    x0, x1, y1, z0, z1 = 10.4, 16.6, 14.3, 4.95, 7.7; b = P.B('booth'); w = d['cnavy']; wx0, wx1, wz0, wz1 = 11.9, 15.1, 5.75, 6.75; b.bz(x0, x1, B0, y1, z0 - 0.15, z0, w, 0.02); b.bz(x0, x1, B0, y1, z1, z1 + 0.15, w, 0.02); b.bz(x0, x0 + 0.1, B0, y1, z0, z1, w, 0); b.bz(x1 - 0.1, x1, B0, y1, z0, z1, w, 0); [b.bz(a_, c_, y1 - 0.1, y1, u, v, w, 0) for a_, c_, u, v in ((x0 + 0.1, wx0, z0, z1), (wx1, x1 - 0.1, z0, z1), (wx0, wx1, z0, wz0), (wx0, wx1, wz1, z1))]; [b.bz(a_, c_, y1 - 0.12, y1 + 0.03, u, v, d['cgold'], 0.008) for a_, c_, u, v in ((wx0 - 0.06, wx0, wz0 - 0.06, wz1 + 0.06), (wx1, wx1 + 0.06, wz0 - 0.06, wz1 + 0.06), (wx0, wx1, wz0 - 0.06, wz0), (wx0, wx1, wz1, wz1 + 0.06))]; b.quad([(wx1, y1 - 0.05, wz0), (wx0, y1 - 0.05, wz0), (wx0, y1 - 0.05, wz1), (wx1, y1 - 0.05, wz1)], d['glassc']); b.bz(x0, x1, y1, y1 + 0.05, z0 - 0.15, z0 - 0.05, d['cgold'], 0.01)
    b.push((13.1, 13.35, 6.18)); st = plain('i_proj', 0x3f8f86, 0.4, coat=0.3); b.box((0, 0, 0), (0.42, 0.8, 0.42), st, 0.03); b.cyl((0, 0.48, 0.04), 0.1, 0.22, d['cblk'], 24, 'y'); b.cyl((0, 0.6, 0.04), 0.085, 0.03, d['lens'], 24, 'y'); b.torus((0, 0.61, 0.04), 0.095, 0.012, d['chrome'], 24, 8) if 0 else None; [b.box((0, 0, -0.45), (0.1, 0.1, 0.5), d['steel'], 0.01), b.box((0, 0, -1.0), (0.5, 0.6, 0.6), d['steel'], 0.02)]
    for dy, r in ((-0.22, 0.27), (0.28, 0.2)): b.cyl((0.0, dy, 0.24 + r), r, 0.03, d['cblk'], 32, 'x'); [b.cyl((s * 0.028, dy, 0.24 + r), r, 0.008, d['chrome'], 32, 'x') for s in (-1, 1)]; [b.cyl((s * 0.034, dy + r * 0.55 * math.cos(q), 0.24 + r + r * 0.55 * math.sin(q)), r * 0.22, 0.008, d['cblk'], 14, 'x') for s in (-1, 1) for q in (0.3, 1.87, 3.44, 5.01)]
    b.pop(); [b.cyl((14.4, 12.75, 5.0 + 0.045 * i), 0.24, 0.035, d[('steel', 'brass')[i % 2]], 26) for i in range(9)]; b.box((11.2, 12.7, 5.6), (0.8, 0.5, 0.06), d['wood'], 0.01); b.lathe((11.2, 12.7, 5.63), [(0.07, 0), (0.02, 0.03), (0.02, 0.2), (0.13, 0.22), (0.05, 0.36)], d['cgold'], 18); P.put(b); P.light('AREA', (13.5, 13.2, 7.6), 26, 0xffc070, 0.8, aim=(13.5, 13.2, 5.0)); P.text('THE MAGIC HAPPENS HERE', (13.5, y1 + 0.055, z0 - 0.35 + 0.0), 0.001, d['cgold'], 180) if 0 else None
    import effects; O = effects.beam(P.w((13.1, 14.35, 6.22)), P.w((13.5, SY - 0.05, SZ + SH / 2)), .07, 3.3, (1, .9, .78), 0.42, motes=0, tag='cinema')
    for o in O:
        for q in list(o.users_collection): q.objects.unlink(o)
        link(o, P.c); o['show'] = 1; o.name = 'cinema_beam'; o.visible_diffuse = o.visible_glossy = False


def build(org):
    P = Place('cinema', org); rnd = random.Random(41); m_(); lobby(P, rnd); hall(P, rnd); return P
