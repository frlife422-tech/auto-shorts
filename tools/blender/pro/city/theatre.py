"""The Grand Theatre inside: marble foyer with stairs, coat check and bar; raked stalls with boxes and a painted dome; a real stage (curtain that gathers, trapdoor lift, scenery, fly ropes, props) and the dressing room. 'day' = rehearsal, 'night' = the show with a follow spot."""
from .props import *
from .civkit import drape
from .places import ropes, bulbs, mask
from .kit import put as link
from . import cinema as CI

VIEWS = {'street': ((13.5, -11.0, 1.8), (13.5, 0, 5.2), 15, 16 / 9), 'front': ((21.6, 1.3, 2.5), (9.0, 6.6, 1.55), 15, 16 / 9), 'hall': ((17.6, 10.7, 2.5), (11.9, 20.0, 1.9), 14, 16 / 9), 'house': ((14.6, 22.6, 2.2), (13.2, 9.0, 2.5), 15, 16 / 9), 'wings': ((5.7, 25.6, 2.1), (1.6, 20.2, 1.5), 16, 16 / 9), 'dress': ((17.3, 27.1, 2.0), (23.6, 29.4, 1.05), 16, 16 / 9), 'duo': ((13.3, 15.2, 1.55), (13.4, 21.4, 1.62), 16, 9 / 16)}
DUO = [('brutus', 'Idle_Talking_Loop', 20, (12.55, 20.6, 0.25), 14, 'happy', (0, 0)), ('bix', 'Idle_Talking_Loop', 46, (14.45, 20.1, 0.25), -12, 'scheming', (-0.2, 0.2))]
FILL, EXP, GLOW, OUT = {'day': 1.0, 'night': 0.8}, {'day': 0.25, 'night': 0.1}, 0.6, {'day': 4.2}
AX = [13.5 + (i - 2) * 3.5 for i in range(5)]
A0, A1, B0, B1, HA = 2.4, 24.6, 7.25, 18.9, 9.7                                  # stalls
ROWS, PITCH, DROP, YB = 7, 1.15, 0.11, 8.55                                       # the floor falls towards the stage: row k starts at YB + PITCH * k, height -DROP * k
SZ, SF, SB = 0.25, 17.9, 26.3                                                     # stage: floor height, front edge, back wall
OX0, OX1, OZ = 7.2, 19.8, 6.7                                                     # opening of the proscenium
fl = lambda y: 0.0 if y < YB + PITCH else -DROP * min(ROWS - 1, int((y - YB) / PITCH))


def m_():
    d = CI.m_()
    if 'tgold' not in d: d.update(tgold=plain('i_tgold', 0xd9a441, 0.32, metal=0.85), tcream=plain('i_tcream', 0xf0ebe2, 0.6, bump=0.12), tcream2=plain('i_tcream2', 0xdccfb8, 0.6, bump=0.12), tred=plain('i_tred', 0x7e1626, 0.75, bump=0.35, bscale=90), tplum=plain('i_tplum', 0x3a1634, 0.95, bump=0.6, bscale=120), tcarpet=plain('i_tcarp', 0x9a1626, 0.95, bump=0.6, bscale=120), tplank=pbr('i_tplank', 'laminate_floor_02', 0.5, tint=0x9c6a40, grey=True, dirt=0.2, dirt_h=0), tbrick=pbr('i_tbrick', 'red_brick_03', 0.5, tint=0x54464a, grey=True, dirt=0.2, dirt_h=0), tblack=plain('i_tblk', 0x16161c, 0.9, bump=0.5, bscale=160), rope=plain('i_rope', 0xc9a878, 0.95, bump=0.7, bscale=120), iron2=plain('i_iron2', 0x3a3d44, 0.45, metal=0.6), stoneP=plain('i_stoneP', 0x9a94a6, 0.75, bump=0.3, bscale=25), stoneD=plain('i_stoneD', 0x736c84, 0.75, bump=0.3, bscale=25), ivy=plain('i_ivy', 0x3f8a4a, 0.6), sprucep=plain('i_spruce', 0xd8b070, 0.75, bump=0.2), moon=glow('i_moonp', 0xfff0b8, 1.6, 2.2), mir=plain('i_mirr', 0xdfe6ea, 0.03, metal=1.0), feather=plain('i_feath', 0xff6ab0, 0.95, bump=0.9, bscale=60), bmarb=pbr('i_bmarb', 'marble_01', 0.8, tint=0x3a3038, grey=True, rough=0.2) if 'marble' not in d else plain('i_bmarb', 0x3c2a34, 0.18, coat=0.5, vary=0.25), cmarb=plain('i_cmarb', 0xf0e6d6, 0.18, coat=0.5, vary=0.12), parlit=glow('i_parlit', 0xffdca8, 7, 9))
    return d


def seat(P, name='seat'):
    """Opera seat, front -y: gilded shell with a scroll, buttoned red plush, curved arms."""
    d = m_(); b = P.B(name); v, g = d['cvel'], d['tgold']; w = 0.82
    for s in (-1, 1): b.pipe([(s * 0.39, -0.2, 0), (s * 0.39, -0.18, 0.4), (s * 0.39, -0.2, 0.6), (s * 0.39, -0.05, 0.64), (s * 0.39, 0.24, 0.66)], 0.02, g, 8); b.bar((s * 0.38, 0.26, 0), (s * 0.38, 0.26, 0.5), 0.02, g, 8); b.box((s * 0.39, 0.02, 0.665), (0.06, 0.34, 0.04), v, 0.018)
    b.box((0, 0.02, 0.39), (0.74, 0.48, 0.12), v, 0.05); b.box((0, 0.02, 0.32), (0.72, 0.44, 0.03), g, 0.01)
    b.push((0, 0.25, 0.44), R=rotx(math.radians(-9))); a = [math.pi * i / 10 for i in range(11)]; top = [(-0.37, 0.0), (0.37, 0.0), (0.37, 0.42)] + [(0.37 * math.cos(t), 0.42 + 0.12 * math.sin(t)) for t in a[1:-1]] + [(-0.37, 0.42)]; F = np.array([[1.0, 0, 0], [0, 0, -1.0], [0, 1.0, 0]]); b.prism([(p[0] * 1.09, p[1] * 1.05 - 0.01) for p in top], -0.05, -0.015, g, R=F, off=(0, 0, 0)); b.prism(top, -0.02, 0.05, v, R=F, off=(0, 0, 0)); [b.ball((x, -0.052, z), 0.012, d['cveld'], 6, 4) for x, z in ((-0.18, 0.18), (0, 0.18), (0.18, 0.18), (-0.09, 0.3), (0.09, 0.3), (-0.18, 0.42), (0.18, 0.42), (0, 0.42))]; b.ball((0, 0.0, 0.58), 0.035, g, 10, 7); b.pop(); return P.put(b)


def balus(b, x0, x1, y, z, m, h=0.8, n=None):
    """Balustrade along x: turned posts between two rails."""
    k = n or max(2, int((x1 - x0) / 0.2)); b.bz(x0, x1, y - 0.07, y + 0.07, z, z + 0.08, m, 0.01); b.bz(x0 - 0.02, x1 + 0.02, y - 0.08, y + 0.08, z + h - 0.08, z + h, m, 0.02); [b.lathe((x0 + (x1 - x0) * (i + 0.5) / k, y, z + 0.08), [(0.045, 0), (0.025, 0.06), (0.055, 0.22), (0.022, 0.45), (0.045, h - 0.16)], m, 10) for i in range(k)]


def foyer(P, rnd):
    d = m_(); H = 4.5; x0, x1, y0, y1 = 0.5, 26.5, 0.66, 7.0; R = P.room('foyer', x0, x1, y0, y1, H); g = d['tgold']; hw = [1.05, 1.05, 1.28, 1.05, 1.05]
    L = [(0, 0.95, d['bmarb'], 0.026), (0.95, 1.02, g, 0.05), (1.02, 3.6, d['tcream'], 0), (3.6, 3.68, g, 0.03), (3.68, H, d['tcream2'], 0)]; k = dict(base=d['cblk'], crown=g); D_ = (3.55, 13.5, 23.45)
    R.wall('S', L, holes=[(x - q - 0.02, x + q + 0.02, 0, 2.7) for x, q in zip(AX, hw)], t=0.157, case=g, **k); R.wall('W', L, t=0.1, **k); R.wall('E', L, t=0.1, **k); R.wall('N', L, holes=[(x - 0.95, x + 0.95, 0, 2.62) for x in D_], t=0.12, case=g, **k)
    checker(P, 'floor', x0, x1, 0.3, y1 + 0.13, 0.7, d['cmarb'], d['bmarb'], d['cblk']); b = P.B('carpet'); b.bz(12.35, 14.65, 0.75, y1 + 0.1, 0, 0.014, d['tcarpet'], 0); [b.bz(13.5 + s * 1.15 - 0.05, 13.5 + s * 1.15 + 0.05, 0.75, y1 + 0.1, 0, 0.018, g, 0) for s in (-1, 1)]; P.put(b)
    entry(P, 13.5, d['tred'], 'brass', 2.52, 2.64, y=0.42, lim=88)
    for x in D_: CI.pdoor(P, x, 7.17, 1.84, 2.6, d['tred'], f'hall{int(x)}', g); P.snap('door', (x, y1 - 1.0, 0), 180, note='stalls door')
    for x, t in zip(D_, ('LEFT-ISH', 'STALLS', 'RIGHT-ISH')): P.text(t, (x, y1 - 0.02, 2.98), 0.2, g, 0, 'foyer:N', extrude=0.012)
    c = P.B('ceil'); c.bz(x0 - 0.1, x1 + 0.1, y0 - 0.1, y1 + 0.05, H, H + 0.04, d['tcream'], 0)
    for x in (5.0, 9.25, 17.75, 22.0): [c.bz(*q, H - 0.09, H, d['tcream2'], 0.01) for q in ((x - 1.5, x + 1.5, 1.7, 1.82), (x - 1.5, x + 1.5, 5.9, 6.02), (x - 1.5, x - 1.38, 1.82, 5.9), (x + 1.38, x + 1.5, 1.82, 5.9))]; c.lathe((x, 3.86, H), [(0.5, 0), (0.42, -0.05), (0.2, -0.07), (0.0005, -0.075)][::-1], g, 28, caps=False)
    P.put(c, 'foyer:C')
    for x, r in ((5.0, 0.42), (9.25, 0.42), (13.5, 0.72), (17.75, 0.42), (22.0, 0.42)): chandelier(P, (x, 3.86, H), 1.0 if r < 0.6 else 1.5, r)
    # marble stairs to the boxes along the west wall
    b = P.B('stairs'); n = 14; m = d['cmarb']; xs0, xs1 = 0.5, 2.25
    for i in range(n): b.bz(xs0, xs1, 1.5 + 0.3 * i, 5.7, 0.17 * i, 0.17 * (i + 1), m, 0.0); b.bz(xs0, xs1 + 0.04, 1.47 + 0.3 * i, 1.8 + 0.3 * i, 0.17 * (i + 1) - 0.03, 0.17 * (i + 1) + 0.002, m, 0.006); b.bz(xs0 + 0.3, xs1 - 0.3, 1.462 + 0.3 * i, 1.8 + 0.3 * i, 0.17 * (i + 1), 0.17 * (i + 1) + 0.014, d['tcarpet'], 0); b.bz(xs0 + 0.3, xs1 - 0.3, 1.455 + 0.3 * i, 1.47 + 0.3 * i, 0.17 * i + 0.01, 0.17 * (i + 1) + 0.014, d['tcarpet'], 0); b.bar((xs0 + 0.28, 1.45 + 0.3 * i, 0.17 * i + 0.02), (xs1 - 0.28, 1.45 + 0.3 * i, 0.17 * i + 0.02), 0.008, g, 6); b.lathe((xs1 - 0.08, 1.65 + 0.3 * i, 0.17 * (i + 1)), [(0.045, 0), (0.025, 0.08), (0.055, 0.28), (0.022, 0.6), (0.045, 0.82)], g, 10)
    b.bz(xs0, xs1, 5.7, y1, 0, 0.17 * n, m, 0); b.pipe([(xs1 - 0.08, 1.35, 0.95), (xs1 - 0.08, 1.65, 1.02), (xs1 - 0.08, 5.55, 3.23), (xs1 - 0.08, 6.95, 3.23)], 0.045, d['woodd'], 10); [b.lathe((xs1 - 0.08, 5.85 + 0.3 * i, 0.17 * n), [(0.045, 0), (0.025, 0.08), (0.055, 0.28), (0.022, 0.6), (0.045, 0.82)], g, 10) for i in range(4)]; b.lathe((xs1 - 0.08, 1.32, 0), [(0.14, 0), (0.14, 0.12), (0.09, 0.18), (0.09, 0.86), (0.14, 0.94), (0.14, 1.0)], m, 20); b.ball((xs1 - 0.08, 1.32, 1.14), 0.14, g, 18, 12)
    b.box((1.35, y1 - 0.03, 0.17 * n + 1.0), (1.0, 0.05, 2.0), d['tred'], 0.012); [b.box((1.35, y1 - 0.065, 0.17 * n + z), (0.7, 0.02, h), g, 0.006) for z, h in ((0.5, 0.7), (1.45, 0.8))]; b.ball((1.72, y1 - 0.09, 0.17 * n + 0.98), 0.035, g, 10, 7); P.put(b); P.text('BOXES (FANCY)', (1.35, y1 - 0.02, 0.17 * n + 2.07), 0.13, d['cwine'], 0, 'foyer:N', extrude=0.006); r = ropes(xs0 + 0.18, xs1 - 0.2, 1.22, 1); r.done(P.w((0, 0, 0)), 0, coll=P.c)
    # coat check
    b = P.B('coats'); u0, u1 = 5.7, 10.9; b.bz(u0, u1, 5.35, 5.85, 0, 1.0, d['tred'], 0.012); b.bz(u0 - 0.05, u1 + 0.05, 5.29, 5.91, 1.0, 1.05, d['bmarb'], 0.012); [b.box((u0 + 0.43 + 0.87 * i, 5.34, 0.52), (0.72, 0.03, 0.72), d['tcream'], 0.012) for i in range(6)]; [b.box((u0 + 0.43 + 0.87 * i, 5.322, 0.52), (0.56, 0.02, 0.56), d['tred'], 0.01) for i in range(6)]
    b.bar((u0 + 0.1, 6.6, 1.95), (u1 - 0.1, 6.6, 1.95), 0.022, g, 10); [b.bar((x, 6.6, 1.95), (x, 6.98, 1.95), 0.016, g, 8) for x in (u0 + 0.12, 8.3, u1 - 0.12)]; C = [d[q] for q in ('blue', 'red', 'mustard', 'teal', 'woodd', 'dark', 'greyp', 'green')]
    for i in range(17): x = u0 + 0.35 + 0.28 * i; c = rnd.choice(C); h = rnd.uniform(0.75, 1.2); b.pipe([(x, 6.6, 1.975), (x, 6.6, 1.93), (x, 6.6, 1.9)], 0.005, d['chrome'], 5); b.push((x, 6.6, 1.88), rnd.uniform(78, 102)); b.prism([(-0.22, -0.06), (0, 0.0), (0.22, -0.06), (0.25, -h), (-0.25, -h)], -0.055, 0.055, c, R=np.array([[1.0, 0, 0], [0, 0, -1.0], [0, 1.0, 0]])); [b.box((q * 0.265, 0, -0.38), (0.1, 0.1, 0.62), c, 0.03, R=roty(-q * 0.1)) for q in (-1, 1)]; [b.ball((0, -0.06, -0.2 - 0.18 * j), 0.014, d['cream'], 6, 4) for j in range(4)]; b.pop()
    b.lathe((8.0, 5.55, 1.05), [(0.05, 0), (0.05, 0.01), (0.04, 0.03), (0.012, 0.05), (0.012, 0.06), (0.0005, 0.062)], g, 18); [b.box((6.2 + 0.1 * i, 5.6, 1.056 + 0.004 * i), (0.07, 0.11, 0.004), d['tcream'], 0) for i in range(6)]; b.box((10.2, 5.6, 1.14), (0.36, 0.3, 0.18), d['card'], 0.006); P.put(b); P.pic('th_coats', (8.3, 6.965, 2.95), 2.4, 0.55, 0, 'foyer:N', frame=g); P.snap('stand', (8.3, 4.6, 0), 180, note='coat check')
    # interval bar
    b = P.B('bar'); u0, u1 = 16.1, 21.3; b.bz(u0, u1, 5.35, 5.85, 0, 1.0, d['tred'], 0.012); b.bz(u0 - 0.05, u1 + 0.05, 5.29, 5.91, 1.0, 1.05, d['bmarb'], 0.012); [b.box((u0 + 0.43 + 0.87 * i, 5.34, 0.52), (0.72, 0.03, 0.72), d['tcream'], 0.012) for i in range(6)]; [b.box((u0 + 0.43 + 0.87 * i, 5.322, 0.52), (0.56, 0.02, 0.56), d['tred'], 0.01) for i in range(6)]; b.pipe([(u0, 5.2, 0.16), (u1, 5.2, 0.16)], 0.022, g, 10)
    b.bz(u0 + 0.1, u1 - 0.1, 6.94, 6.975, 0.95, 2.55, d['mir'], 0); [b.bz(u0 + 0.1, u1 - 0.1, 6.68, 6.94, z, z + 0.03, d['woodd'], 0.006) for z in (0.92, 1.42, 1.92)]; [b.bz(x - 0.03, x + 0.03, 6.68, 6.94, 0, 2.55, d['woodd'], 0.006) for x in (u0 + 0.1, 18.7, u1 - 0.1)]; Q = [d[q] for q in ('green', 'sauce', 'mustard', 'blue', 'cola', 'pinkx' if 'pinkx' in d else 'red')]
    for z in (0.95, 1.45, 1.95):
        x = u0 + 0.28
        while x < u1 - 0.25:
            if abs(x - 18.7) > 0.09: bottle(b, x, 6.81 + rnd.uniform(-0.04, 0.04), z, rnd.choice(Q), rnd.uniform(0.26, 0.36), rnd.uniform(0.034, 0.045), d['tcream'], g)
            x += rnd.uniform(0.11, 0.2)
    [glass_(b, 17.2 + 0.1 * (i % 5), 5.52 + 0.1 * (i // 5), 1.05, d['sauce'] if i % 4 else d['yellow'], 0.17, 0.03) for i in range(15)]; b.cyl((19.6, 5.6, 1.17), 0.16, 0.24, g, 24); [b.box((19.6 + rnd.uniform(-0.08, 0.08), 5.6 + rnd.uniform(-0.08, 0.08), 1.29), (0.05, 0.05, 0.05), d['glassc'], 0.008, rz=rnd.uniform(0, 90)) for _ in range(9)]; bottle(b, 19.63, 5.62, 1.12, d['green'], 0.36, 0.044, d['tcream'], g); P.put(b); P.pic('th_bar', (18.7, 6.965, 2.95), 2.4, 0.55, 0, 'foyer:N', frame=g); register(P, (20.7, 5.6, 1.05), 180); P.snap('stand', (18.4, 4.6, 0), 180, note='interval bar'); P.light('AREA', (18.7, 6.5, 2.6), 14, 0xffd9a0, 1.6, aim=(18.7, 6.9, 1.4))
    # posters between the doors, bust, mirror, benches, plants
    for x, i in ((11.75, 'th_bill1'), (15.25, 'th_bill2')): P.pic(i, (x - 0.12 * (1 if x < 13 else -1), y0 + 0.012, 1.75), 0.72, 1.02, 180, 'foyer:S', frame=g)
    for x, i in ((3.6, 'bill1'), (23.4, 'bill2')): P.pic(i, (x, y0 + 0.012, 1.9), 0.95, 1.7, 180, 'foyer:S', frame=g)
    b = P.B('mirror'); R.on(b, 'E', 3.9, 2.2); b.box((0, -0.03, 0), (2.5, 0.06, 2.5), g, 0.03); b.box((0, -0.065, 0), (2.2, 0.01, 2.2), d['mir'], 0); [b.ball((s * 1.2, -0.07, q * 1.2), 0.1, g, 14, 9) for s in (-1, 1) for q in (-1, 1)]; P.put(b, 'foyer:E'); b = P.B('console'); b.bz(26.0, 26.46, 2.9, 4.9, 0.84, 0.9, d['bmarb'], 0.012); [b.lathe((26.1, y, 0), [(0.06, 0), (0.04, 0.1), (0.07, 0.4), (0.05, 0.84)], g, 14) for y in (3.0, 4.8)]; b.smooth_lathe((26.22, 3.9, 0.9), [(0.001, 0), (0.09, 0.002), (0.13, 0.12), (0.06, 0.26), (0.08, 0.32), (0.07, 0.32)], d['cmarb'], 22); [b.ball((26.22 + 0.13 * math.cos(q * 2.4) * (0.4 + 0.1 * (q % 5)), 3.9 + 0.26 * math.sin(q * 2.4) * (0.4 + 0.1 * (q % 5)), 1.32 + 0.05 * (q % 4)), 0.055, d[('red', 'red', 'green', 'pop1')[q % 4]], 9, 6) for q in range(22)]; P.put(b)
    b = P.B('bust'); X, Y = 24.9, 1.35; b.at((X, Y, 0), 200); b.box((0, 0, 0.5), (0.5, 0.5, 1.0), d['bmarb'], 0.02); b.box((0, 0, 1.03), (0.6, 0.6, 0.07), g, 0.01); w_ = d['cmarb']; b.box((0, 0, 1.17), (0.42, 0.24, 0.2), w_, 0.05); b.box((0, 0, 1.44), (0.3, 0.28, 0.32), w_, 0.05); b.box((0, 0.02, 1.62), (0.33, 0.3, 0.08), w_, 0.03); [b.box((s * 0.08, -0.15, 1.38), (0.12, 0.03, 0.035), w_, 0.014, R=roty(s * 0.4)) for s in (-1, 1)]; [b.box((s * 0.07, -0.142, 1.52), (0.07, 0.012, 0.025), w_, 0.005, R=roty(s * 0.3)) for s in (-1, 1)]; b.box((0, -0.15, 1.45), (0.05, 0.05, 0.08), w_, 0.015); b.at(); P.put(b); P.text('ME', tf((X, Y, 0), 200)(0, -0.252, 0.72), 0.13, g, 200, extrude=0.004); P.text('- THE DIRECTOR', tf((X, Y, 0), 200)(0, -0.252, 0.58), 0.05, g, 200, extrude=0.003)
    b = P.B('plants'); [pot(b, x, 6.55, 0, 1.6, 'snake', i, g) for i, x in enumerate((12.1, 14.9))]; [bin_(b, x, 1.0, 0, 0.18, 0.7, g, seed=3) for x in (12.0,)]; P.put(b); b = P.B('ext'); R.on(b, 'E', 6.4, 0.35); extinguisher(b); P.put(b, 'foyer:E')


def chandelier(P, top, drop, r):
    """Gilt ring lamp with candle bulbs and glass drops; top = point on the ceiling."""
    d = m_(); g = d['tgold']; b = P.B('chand'); b.at((top[0], top[1], top[2] - drop)); b.bar((0, 0, 0), (0, 0, drop), 0.012, g, 8); b.smooth_lathe((0, 0, -0.1), [(0.001, 0), (0.07, 0.03), (0.09, 0.12), (0.03, 0.22), (0.05, 0.34), (0.02, 0.44)], g, 18); n = int(r * 14 / 2) * 2
    for q, (rr, zz) in enumerate(((r, 0.0), (r * 0.55, 0.24))):
        if q and r < 0.6: continue
        b.torus((0, 0, zz), rr, 0.016, g, 40, 8)
        for i in range(n):
            a = 2 * math.pi * i / n + q * 0.2; c, s = math.cos(a), math.sin(a); b.cyl((rr * c, rr * s, zz + 0.05), 0.014, 0.09, d['tcream'], 8); b.smooth_lathe((rr * c, rr * s, zz + 0.095), [(0.0005, 0), (0.016, 0.012), (0.018, 0.03), (0.0005, 0.075)], d['warmb'], 10); b.ball((rr * math.cos(a + 0.2), rr * math.sin(a + 0.2), zz - 0.07), 0.018, d['glassc'], 8, 6); b.bar((rr * math.cos(a + 0.2), rr * math.sin(a + 0.2), zz - 0.055), (rr * math.cos(a + 0.2), rr * math.sin(a + 0.2), zz), 0.003, g, 4); i % 2 == 0 and b.pipe([(0.03 * c, 0.03 * s, zz + 0.12), (rr * 0.5 * c, rr * 0.5 * s, zz - 0.04), (rr * c, rr * s, zz)], 0.009, g, 6)
    P.put(b); return P.light('AREA', (top[0], top[1], top[2] - drop - 0.16), 330 * r, 0xfff0e0, r * 1.8, aim=(top[0], top[1], 0))


def stalls(P, rnd):
    d = m_(); g = d['tgold']; A = P.room('hall', A0, A1, B0, B1, HA); L = [(-0.8, 0.9, d['tred'], 0), (0.9, 0.98, g, 0.02), (0.98, 7.6, d['tcream'], 0), (7.6, 7.72, g, 0.04), (7.72, HA, d['tcream2'], 0)]; D_ = (3.55, 13.5, 23.45)
    A.wall('W', L, t=0.14); A.wall('E', L, t=0.14); A.wall('S', L, holes=[(x - 0.97, x + 0.97, 0, 2.64) for x in D_], t=0.11); A.wall('N', L, holes=[(OX0, OX1, SZ - 0.06, OZ)], t=0.47)
    b = P.B('floor')
    for k in range(ROWS): y0, y1 = (B0 - 0.13 if k == 0 else YB + PITCH * k), (YB + PITCH * (k + 1) if k < ROWS - 1 else SF); z = -DROP * k; b.bz(A0, A1, y0, y1, -0.82 if k == ROWS - 1 else z - 0.2, z, d['tplum'], 0); k and b.bz(A0, A1, YB + PITCH * k - 0.03, YB + PITCH * k, z + 0.02, z + DROP + 0.002, g, 0)
    for k in range(1, ROWS): [b.box((x, YB + PITCH * k + 0.002, -DROP * k + 0.05), (0.34, 0.012, 0.022), d['step'], 0.002) for x in (12.7, 14.3, 3.0, 24.0)]
    P.put(b); src = None; n = 0; X = [4.94 + 0.88 * i for i in range(9)] + [15.02 + 0.88 * i for i in range(9)]
    for k in range(ROWS):
        y = YB + PITCH * k + 0.46; z = -DROP * k
        for i, x in enumerate(X):
            if k == 0 and y < 9.6 and False: continue
            if src is None: src = seat(P); src.location = P.w((x, y, z)); src.rotation_euler = (0, 0, math.pi)
            else: P.copy(src, (x, y, z), 180)
            if i in (2, 7, 10, 15): P.snap('sit', (x, y, z + 0.45), 180, 0.45, 'bix', note=f'row {k + 1} seat {i + 1}')
    # director's corner in the pit: canvas chair, table, megaphone, script
    # boxes on both sides, two tiers
    bx = P.B('box'); w = 2.35; pr = [(-w / 2, 0.02), (-w / 2, -0.75)] + [(-w / 2 * math.cos(t), -0.75 - 0.42 * math.sin(t)) for t in [math.pi * i / 12 for i in range(1, 12)]] + [(w / 2, -0.75), (w / 2, 0.02)]; bx.prism(pr, -0.24, 0, d['tcream']); bx.prism([(x * 1.03, y * 1.04) for x, y in pr], -0.05, 0.02, g); bx.prism([(x * 0.8, y * 0.72) for x, y in pr], -0.42, -0.24, d['tcream2']); bx.prism([(x * 0.45, y * 0.45) for x, y in pr], -0.56, -0.42, g)
    F = pr[1:-1]
    for p, q in zip(F[:-1], F[1:]): bx.quad([(*p, 0.02), (*q, 0.02), (*q, 0.72), (*p, 0.72)], d['tcream']); bx.quad([(q[0] * 0.96, q[1] * 0.96, 0.02), (p[0] * 0.96, p[1] * 0.96, 0.02), (p[0] * 0.96, p[1] * 0.96, 0.72), (q[0] * 0.96, q[1] * 0.96, 0.72)], d['cvel']); m_x, m_y = (p[0] + q[0]) / 2 * 1.012, (p[1] + q[1]) / 2 * 1.012; bx.ball((m_x, m_y, 0.37), 0.06, g, 10, 7, 1.7)
    for s in (-1, 1): bx.quad([(s * w / 2, -0.75, 0.02), (s * w / 2, 0.02, 0.02), (s * w / 2, 0.02, 0.72), (s * w / 2, -0.75, 0.72)][::(1 if s > 0 else -1)], d['tcream'])
    bx.pipe([(x, y, 0.74) for x, y in [(-w / 2, 0.0), *F, (w / 2, 0.0)]], 0.045, d['cvel'], 10); bx.box((0, 0.0, 1.35), (w - 0.1, 0.03, 2.3), d['cveld'], 0); [bx.box((s * (w / 2 - 0.02), -0.05, 1.3), (0.2, 0.14, 2.56), g, 0.03) for s in (-1, 1)]; a = [math.pi * i / 14 for i in range(15)]; bx.prism([(1.28 * math.cos(t), 0.5 * math.sin(t)) for t in a], 0, 0.14, g, R=np.array([[1.0, 0, 0], [0, 0, -1.0], [0, 1.0, 0]]), off=(0, 0.02, 2.5))
    for s in (-1, 1): bx.grid([[(s * (1.05 - 0.6 * (r / 8) ** 0.6 * (1 - r / 8) * 1.6 - 0.05 * q - (0.55 * (1 - r / 8))), -0.1 - 0.035 * math.sin(q * 1.9), 2.45 - 2.3 * r / 8) for q in range(9)][::s] for r in range(9)], d['cvel'])
    bx.ball((0, -0.16, 2.62), 0.12, g, 14, 9); [(bx.box((s * 0.45, -0.45, 0.46), (0.42, 0.42, 0.08), d['cvel'], 0.03), bx.box((s * 0.45, -0.25, 0.75), (0.42, 0.06, 0.5), d['cvel'], 0.025), [bx.bar((s * 0.45 + u * 0.18, -0.45 + v * 0.18, 0), (s * 0.45 + u * 0.18, -0.45 + v * 0.18, 0.44), 0.014, g, 6) for u in (-1, 1) for v in (-1, 1)]) for s in (-1, 1)]
    src = None
    for z in (2.75, 5.5):
        for y in (11.4, 14.1, 16.8):
            for x, r in ((A0, 90), (A1, -90)):
                if src is None: src = P.put(bx); src.location = P.w((x, y, z)); src.rotation_euler = (0, 0, math.radians(r))
                else: P.copy(src, (x, y, z), r)
                s = 1 if r > 0 else -1; o = P.light('POINT', (x + s * 0.55, y, z + 1.95), 16, 0xffdcb4, 0.1); o['house'] = 0.12
    b = P.B('pilasters')
    for y in (10.05, 12.75, 15.45, 18.15):
        for s, x in ((1, A0), (-1, A1)): b.box((x + s * 0.064, y, 4.0), (0.128, 0.3, 7.2), d['tcream2'], 0.02); b.box((x + s * 0.09, y, 7.35), (0.18, 0.44, 0.3), g, 0.03); [b.box((x + s * 0.125, y - 0.08 + 0.08 * i, 4.2), (0.012, 0.03, 5.6), g, 0.004) for i in range(3)]; b.lathe((x + s * 0.2, y, 2.05), [(0.02, -0.2), (0.05, -0.05), (0.03, 0.0)], g, 12); b.smooth_lathe((x + s * 0.2, y, 2.06), [(0.0005, 0), (0.05, 0.02), (0.06, 0.09), (0.0005, 0.2)], d['housel'], 12)
    P.put(b)
    # balcony over the entrance with the follow spot
    b = P.B('gallery'); y1 = 9.9; z = 3.25; b.bz(A0, A1, B0, y1, z - 0.22, z, d['tcream'], 0.02); b.bz(A0, A1, y1 - 0.02, y1 + 0.1, z - 0.3, z + 0.12, g, 0.03); balus(b, A0 + 0.05, A1 - 0.05, y1 + 0.02, z + 0.1, d['tcream'], 0.85, 92); [b.ball((A0 + 0.9 + 1.02 * i, y1 + 0.12, z - 0.09), 0.09, g, 12, 8) for i in range(21)]
    b.push((17.6, 9.3, z)); [b.bar((0, 0, 0.95), (0.4 * math.cos(q), 0.4 * math.sin(q), 0), 0.02, d['iron2'], 8) for q in (0.5, 2.6, 4.7)]; b.push((0, 0, 1.12), R=rotz(math.atan2(4.1, 11.4)) @ rotx(math.radians(-14))); b.cyl((0, 0.05, 0), 0.2, 0.95, d['cblk'], 26, 'y'); b.cyl((0, 0.55, 0), 0.24, 0.1, d['iron2'], 26, 'y'); b.cyl((0, 0.605, 0), 0.2, 0.012, d['parlit'], 26, 'y'); [b.cyl((0, -0.1 - 0.1 * i, 0), 0.215, 0.03, d['iron2'], 26, 'y') for i in range(4)]; b.bar((0.14, -0.42, -0.05), (0.14, -0.72, -0.1), 0.014, d['iron2'], 8); b.pop(); b.pop(); P.put(b); P.snap('stand', (18.4, 8.4, z), 180, note='follow spot')
    # proscenium
    b = P.B('prosc'); Y = B1
    for s in (-1, 1): X_ = OX0 if s < 0 else OX1; [b.bz(*sorted((X_ + s * a_, X_ + s * c_)), Y - t_, Y + 0.05, SZ, OZ + 0.1, m, 0.03) for a_, c_, t_, m in ((0, 0.16, 0.2, g), (0.16, 0.72, 0.12, d['tcream']), (0.72, 0.9, 0.24, g))]; [b.ball((X_ + s * 0.44, Y - 0.12, SZ + 0.55 + 0.72 * i), 0.13, g, 14, 9, 1.35) for i in range(9)]; [b.box((X_ + s * 0.44, Y - 0.13, SZ + 0.9 + 0.72 * i), (0.36, 0.03, 0.04), g, 0.01) for i in range(8)]
    b.bz(OX0 - 0.9, OX1 + 0.9, Y - 0.206, Y + 0.056, OZ, OZ + 0.16, g, 0.03); b.bz(OX0 - 0.9, OX1 + 0.9, Y - 0.12, Y + 0.05, OZ + 0.16, OZ + 0.62, d['tcream'], 0.02); b.bz(OX0 - 1.0, OX1 + 1.0, Y - 0.26, Y + 0.05, OZ + 0.62, OZ + 0.8, g, 0.03); [b.ball((OX0 - 0.4 + 0.67 * i, Y - 0.13, OZ + 0.39), 0.1, g, 12, 8) for i in range(21) if abs(OX0 - 0.4 + 0.67 * i - 13.5) > 1.5]
    b.prism([(1.7 * math.cos(math.pi * i / 16), 1.15 * math.sin(math.pi * i / 16)) for i in range(17)], 0, 0.22, g, R=np.array([[1.0, 0, 0], [0, 0, -1.0], [0, 1.0, 0]]), off=(13.5, Y - 0.02, OZ + 0.72)); b.prism([(1.5 * math.cos(math.pi * i / 16), 0.98 * math.sin(math.pi * i / 16)) for i in range(17)], 0, 0.04, d['tred'], R=np.array([[1.0, 0, 0], [0, 0, -1.0], [0, 1.0, 0]]), off=(13.5, Y - 0.24, OZ + 0.76)); mask(b, 13.05, Y - 0.29, OZ + 1.18, 0.7, g, d['tred']); mask(b, 13.95, Y - 0.29, OZ + 1.12, 0.62, d['chrome'], d['tred'], True); P.put(b)
    # painted dome, chandelier
    c = P.B('ceil'); c.bz(A0 - 0.1, A1 + 0.1, B0 - 0.1, B1 + 0.05, HA, HA + 0.05, d['tcream2'], 0); c.torus((13.5, 13.1, HA - 0.04), 4.15, 0.14, g, 72, 10); c.torus((13.5, 13.1, HA - 0.02), 4.6, 0.07, g, 72, 8); [c.ball((13.5 + 4.38 * math.cos(2 * math.pi * i / 40), 13.1 + 4.38 * math.sin(2 * math.pi * i / 40), HA - 0.03), 0.06, d['warmb'], 8, 5) for i in range(40)]; P.put(c, 'hall:C')
    im = imgmat('th_dome', 0.12, 0.7); q = P.B('dome'); n = 64; me = None; q.done if 0 else None; import bpy; V = [(4.1 * math.cos(2 * math.pi * i / n), 4.1 * math.sin(2 * math.pi * i / n), 0) for i in range(n)]; me = bpy.data.meshes.new('theatre_pic_dome'); me.from_pydata(V, [], [tuple(range(n))[::-1]]); uv = me.uv_layers.new(); [setattr(uv.data[li], 'uv', (0.5 + V[me.loops[li].vertex_index][0] / 8.55, 0.5 + V[me.loops[li].vertex_index][1] / 8.55)) for li in range(n)]; me.materials.append(im); o = link(bpy.data.objects.new('theatre_pic_dome', me), P.c); o.location = P.w((13.5, 13.1, HA - 0.006)); o['wall'] = 'hall:C'
    o = chandelier(P, (13.5, 13.1, HA), 2.0, 1.35); o.data.energy = 900; o['house'] = 0.04
    for y in (9.0, 13.1, 17.0): o = P.light('AREA', (13.5, y, HA - 0.4), 560, 0xfff2e4, 5.0, aim=(13.5, y, 0)); o['house'] = 0.03; o.visible_camera = False


def stage(P, rnd):
    d = m_(); g = d['tgold']; X0, X1, Y0 = 0.5, 26.5, 19.4; H = 9.7; R = P.room('stage', X0, X1, Y0, SB, H); L = [(-0.8, H, d['tbrick'], 0)]
    R.wall('W', L, t=0.1); R.wall('E', L, t=0.1); R.wall('S', [(-0.8, H, d['tblack'], 0)], holes=[(OX0, OX1, SZ - 0.06, OZ)], t=0.0005); R.wall('N', L, holes=[(21.3, 22.7, SZ, SZ + 2.4), (4.4, 7.2, SZ, SZ + 2.9)], t=0.14)
    tx, ty, tw = 10.2, 22.6, 1.7; b = P.B('deck'); m = d['tplank']
    for x0, x1, y0, y1 in ((A0, A1, SF, B1), (OX0, OX1, B1, Y0), (X0, X1, Y0, ty - tw / 2), (X0, tx - tw / 2, ty - tw / 2, ty + tw / 2), (tx + tw / 2, X1, ty - tw / 2, ty + tw / 2), (X0, X1, ty + tw / 2, SB + 0.15)): b.bz(x0, x1, y0, y1, SZ - 0.06, SZ, m, 0)
    b.bz(A0, A1, SF + 0.04, SF + 0.1, -0.8, SZ - 0.06, d['tred'], 0); b.bz(A0, A1, SF - 0.06, SF + 0.02, SZ - 0.1, SZ + 0.014, g, 0.01); [b.box((A0 + 0.55 + 1.055 * i, SF + 0.03, -0.32), (0.9, 0.05, 0.62), d['tcream'], 0.014) for i in range(21) if abs(A0 + 0.55 + 1.055 * i - 5.4) > 1.2]; [b.box((A0 + 0.55 + 1.055 * i, SF + 0.002, -0.32), (0.7, 0.03, 0.44), d['tred'], 0.01) for i in range(21) if abs(A0 + 0.55 + 1.055 * i - 5.4) > 1.2]
    [b.bz(4.5, 6.3, SF - 0.3 * (5 - i), SF - 0.06, -0.66, -0.66 + (SZ + 0.66) * (i + 1) / 6, m, 0.006) for i in range(5)]
    for i in range(13): x = 7.8 + 0.95 * i; b.lathe((x, SF + 0.24, SZ), [(0.13, 0), (0.15, 0.1), (0.12, 0.16), (0.0005, 0.2)], g, 16, a0=math.pi, a1=2 * math.pi, caps=False); b.ball((x, SF + 0.3, SZ + 0.06), 0.045, d['warmb'], 10, 7)
    for s in (-1, 1): b.bz(tx - tw / 2 - 0.05, tx + tw / 2 + 0.05, *sorted((ty + s * tw / 2, ty + s * (tw / 2 + 0.05))), SZ, SZ + 0.006, g, 0); b.bz(*sorted((tx + s * tw / 2, tx + s * (tw / 2 + 0.05))), ty - tw / 2, ty + tw / 2, SZ, SZ + 0.006, g, 0); b.bz(tx - tw / 2 - 0.04, tx + tw / 2 + 0.04, *sorted((ty + s * (tw / 2 + 0.005), ty + s * (tw / 2 + 0.04))), -0.8, SZ - 0.06, d['tblack'], 0); b.bz(*sorted((tx + s * (tw / 2 + 0.005), tx + s * (tw / 2 + 0.04))), ty - tw / 2, ty + tw / 2, -0.8, SZ - 0.06, d['tblack'], 0)
    b.bz(tx - tw / 2, tx + tw / 2, ty - tw / 2, ty + tw / 2, -0.8, -0.78, d['tblack'], 0); P.put(b); t = P.B('trap'); t.bz(-tw / 2 + 0.012, tw / 2 - 0.012, -tw / 2 + 0.012, tw / 2 - 0.012, -0.06, 0, m, 0.0); t.box((0.6, 0, 0.002), (0.16, 0.05, 0.004), d['iron2'], 0); P.joint(t, (tx, ty, SZ), 0, 'slidez', -0.7, 0, name='trap'); P.snap('stand', (tx, ty, SZ), 0, note='trapdoor')
    # curtain that gathers, valance, black legs and borders
    for s in (-1, 1):
        W = OX1 - 13.5 + 0.35; o = drape(P, 0, -s * (W + 0.03), 0, OZ + 0.25, SZ + 0.02, d['cvel'], amp=0.085, name='curtain', n=30); Xo = 13.5 + s * W; o.location = P.w((Xo, 19.78, 0)); o['joint'], o['axis'], o['lim'], o['rest'], o['open'], o['base'] = 'bunch', 'x', 0.84, 0.0, 0.0, list(P.w((Xo, 19.78, 0))); o.name = f'JOINT_theatre_curtain_{"LR"[s > 0]}'; set_joint(o, 0.84)
    drape(P, OX0 - 0.2, OX1 + 0.2, 19.62, OZ + 0.3, OZ - 0.75, d['cveld'], amp=0.06, name='valance', n=60); b = P.B('fringe'); [b.cyl((OX0 + 0.05 + 0.1 * i, 19.62, OZ - 0.8), 0.014, 0.12, g, 6) for i in range(126)]; P.put(b)
    for y in (21.35, 23.9): [drape(P, *q, y, 7.6, SZ + 0.02, d['tblack'], amp=0.06, name='leg', n=10) for q in ((6.1, 7.7), (19.3, 20.9))]; drape(P, 6.1, 20.9, y, 7.9, 6.3, d['tblack'], amp=0.06, name='border', n=70)
    c = P.B('ceil'); c.bz(X0 - 0.1, X1 + 0.1, Y0 - 0.0, SB + 0.1, H, H + 0.05, d['tblack'], 0); P.put(c, 'stage:C'); b = P.B('rig')
    for y in (20.5, 22.9, 25.0):
        z = 7.15; b.bar((5.4, y, z), (21.6, y, z), 0.03, d['iron2'], 10); [b.bar((x, y, z), (x, y, H), 0.008, d['iron2'], 5) for x in (6.0, 11.0, 16.0, 21.0)]
        if y < 25:
            for i in range(8): x = 7.6 + 1.7 * i; b.push((x, y, z - 0.16), R=rotx(math.radians(28 if y < 22 else -18))); b.box((0, 0, 0.12), (0.03, 0.03, 0.1), d['iron2'], 0); b.lathe((0, 0, -0.24), [(0.13, 0), (0.13, 0.22), (0.09, 0.3), (0.0005, 0.31)], d['cblk'], 18, caps=False); b.cyl((0, 0, -0.2), 0.12, 0.008, plain(f'i_gel{i % 4}', (0xffb060, 0xff7ab0, 0x80b8ff, 0xffe0a0)[i % 4], 0.3) if False else d['parlit'], 18); [b.box((q * 0.15, 0, -0.27), (0.004, 0.2, 0.12), d['cblk'], 0, R=roty(-q * 0.4)) for q in (-1, 1)]; b.pop()
    # counterweights and pin rail, stage right
    b2 = P.B('ropes'); b2.bz(0.5, 0.62, 20.1, 25.6, SZ, H, d['woodd'], 0); [b2.bz(0.95, 1.05, 20.1, 25.6, SZ + z, SZ + z + 0.1, d['woodd'], 0.01) for z in (0.62, 1.05)]; [b2.bz(0.62, 1.05, y - 0.05, y + 0.05, SZ, SZ + 1.15, d['woodd'], 0.01) for y in (20.15, 22.85, 25.55)]
    for i in range(18):
        y = 20.42 + 0.29 * i
        if abs(y - 22.85) < 0.1: continue
        zc = 2.0 + 3.8 * ((i * 0.6180339) % 1); b2.bar((0.8, y, SZ + 1.0), (0.8, y, H), 0.012, d['rope'], 7); b2.bar((0.7, y, SZ), (0.7, y, H), 0.009, d['iron2'], 6); [b2.box((0.74, y, zc + 0.075 * q), (0.2, 0.2, 0.065), d['iron2'], 0.006) for q in range(4 + i % 5)]; b2.bar((1.0, y, SZ + 0.98), (1.0, y, SZ + 1.32), 0.016, d['wood'], 8)
        if i % 2: b2.pipe([(1.0 + 0.09, y + 0.07 * math.cos(q), SZ + 0.75 + 0.28 * math.sin(q) - 0.004 * q) for q in [0.5 * j for j in range(26)]], 0.012, d['rope'], 6)
        else: b2.lathe((1.35 + 0.1 * (i % 3), y, SZ), [(0.001, 0), (0.12, 0.01), (0.15, 0.12), (0.1, 0.26), (0.03, 0.31), (0.05, 0.36)], d['cream'], 14) if i % 4 == 0 else None
    P.put(b); P.put(b2); P.snap('grab', (1.0, 22.4, SZ + 1.2), 90, 1.2, note='fly ropes'); P.on('th_rules', R, 'W', 19.75, 1.75, 0.5, 0.68, frame=None) if False else P.pic('th_rules', (OX0 - 2.2, Y0 + 0.012, 1.95), 0.66, 0.89, 180, 'stage:S', frame=d['cblk'])
    # the set: painted cloth, castle tower with a balcony, moon on a string, hedge, tree
    P.pic('th_back', (13.5, 25.55, 3.35), 12.4, 6.2, 0, rough=0.9); b = P.B('cloth'); b.bar((7.1, 25.57, 6.5), (19.9, 25.57, 6.5), 0.05, d['wood'], 10); b.bar((7.1, 25.57, 0.29), (19.9, 25.57, 0.29), 0.035, d['wood'], 10); b.bz(7.3, 19.7, 25.56, 25.57, 0.3, 6.5, d['cream'], 0)
    q = (17.3, 24.3); s1, s2 = d['stoneP'], d['stoneD']; b.bz(16.1, 18.6, 24.3, 24.34, SZ, 4.6, s1, 0); [b.bz(16.1 + 0.55 * i, 16.4 + 0.55 * i, 24.302, 24.338, 4.6, 4.95, s1, 0) for i in range(5)]; rn = random.Random(8); [b.box((16.2 + 0.36 * i + 0.18 * (j % 2), 24.294, SZ + 0.2 + 0.24 * j), (0.31, 0.014, 0.19), (s1, s2)[rn.random() < 0.3], 0.004) for i in range(7) for j in range(18) if not (abs(16.2 + 0.36 * i + 0.18 * (j % 2) - 17.35) < 0.6 and 1.55 < SZ + 0.2 + 0.24 * j < 3.6)]
    b.box((17.35, 24.292, 2.65), (0.84, 0.02, 1.7), d['cblk'], 0); b.cyl((17.35, 24.292, 3.5), 0.42, 0.02, d['cblk'], 24, 'y'); b.bz(16.45, 18.25, 23.55, 24.3, 1.66, 1.8, d['sprucep'], 0.006); balus(b, 16.5, 18.2, 23.62, 1.8, s2, 0.8, 8); [b.bz(x, x + 0.06, 23.6, 24.3, 1.8, 2.6, s2, 0.006) for x in (16.46, 18.18)]; [b.bar((x, 23.7, SZ), (x, 23.7, 1.66), 0.05, d['sprucep'], 6) for x in (16.6, 18.1)]; [b.bar((x, 24.36, 3.9), (x, 25.2, SZ + 0.02), 0.03, d['sprucep'], 6) for x in (16.4, 18.4)]; [b.ball((16.2 + 0.16 * math.sin(i * 2.1) + 0.25 * (i % 2), 24.26, 0.5 + 0.13 * i), 0.09, d['ivy'], 7, 5, 0.7) for i in range(30)]
    b.cyl((9.4, 24.9, 5.4), 0.62, 0.05, d['moon'], 40, 'y'); b.bar((9.4, 24.9, 6.0), (9.4, 24.9, 7.9), 0.006, d['rope'], 5); [b.bz(7.9 + 0.0, 9.5, 24.55, 24.58, SZ, 1.0, d['ivy'], 0), [b.cyl((8.05 + 0.26 * i, 24.56 - 0.006 * (i % 2), 1.0), 0.16, 0.03 + 0.008 * (i % 2), d['ivy'], 16, 'y') for i in range(6)]]; [b.ball((8.0 + rn.uniform(0, 1.4), 24.54, 0.4 + rn.uniform(0, 0.65)), 0.035, d[('feather', 'yellow', 'whiteP')[i % 3]], 7, 5) for i in range(20)]; [b.bar((x, 24.6, 0.85), (x, 25.1, SZ + 0.02), 0.02, d['sprucep'], 6) for x in (8.1, 9.3)]
    b.bz(12.7, 12.95, 24.9, 24.94, SZ, 2.4, d['woodd'], 0); [b.cyl((12.82 + dx, 24.88 - 0.02 * rr - 0.006 * dx, 2.9 + dz), rr, 0.04 * rr + 0.02, d['ivy'], 28, 'y') for dx, dz, rr in ((0, 0.3, 0.75), (-0.6, -0.1, 0.5), (0.62, -0.05, 0.52))]; [b.ball((12.82 + rn.uniform(-0.9, 0.9), 24.84, 2.9 + rn.uniform(-0.3, 0.7)), 0.06, d['red'], 9, 6) for _ in range(9)]; b.bar((12.82, 24.96, 1.9), (12.82, 25.45, SZ + 0.02), 0.025, d['sprucep'], 6); P.put(b); P.text('THIS SIDE UP', (17.35, 24.345, 2.6), 0.16, d['cblk'], 180, extrude=0.001)
    # vintage microphone, front and centre
    b = P.B('mic'); b.lathe((0, 0, 0), [(0.17, 0), (0.165, 0.02), (0.03, 0.045), (0.014, 0.06), (0.014, 1.28), (0.02, 1.29)], d['chrome'], 26); b.box((0, 0, 1.42), (0.11, 0.075, 0.2), d['chrome'], 0.035); [b.box((0, -0.001, 1.355 + 0.026 * i), (0.118, 0.084, 0.009), d['cblk'], 0.004) for i in range(6)]; b.box((0, -0.0, 1.42), (0.016, 0.09, 0.2), d['chrome'], 0.004); P.put(b, None, (13.5, 18.62, SZ))['movable'] = 1; P.snap('stand', (13.5, 19.05, SZ), 0, note='microphone')
    # props, stage left
    b = P.B('proptable'); b.bz(22.6, 24.6, 23.2, 24.0, SZ + 0.78, SZ + 0.83, d['wood'], 0.01); [b.bz(x, x + 0.07, y, y + 0.07, SZ, SZ + 0.78, d['wood'], 0.004) for x in (22.66, 24.47) for y in (23.26, 23.87)]; z = SZ + 0.83; w_ = d['cmarb']; b.ball((22.95, 23.6, z + 0.1), 0.1, w_, 18, 12); b.box((22.95, 23.55, z + 0.03), (0.1, 0.12, 0.06), w_, 0.015); [b.ball((22.95 + s * 0.036, 23.512, z + 0.105), 0.026, d['cblk'], 9, 6) for s in (-1, 1)]
    b.lathe((23.4, 23.6, z), [(0.11, 0), (0.115, 0.07)], g, 20, caps=False); [b.prism([(-0.03, 0), (0.03, 0), (0, 0.09)], -0.006, 0.006, g, R=rotz(q + math.pi / 2) @ np.array([[1.0, 0, 0], [0, 0, -1.0], [0, 1.0, 0]]), off=(23.4 + 0.115 * math.cos(q), 23.6 + 0.115 * math.sin(q), z + 0.065)) for q in [math.pi / 4 * i for i in range(8)]]; [(b.box((23.85 + 0.12 * i, 23.62, z + 0.012), (0.045, 0.62, 0.014), d['chrome'], 0.004), b.box((23.85 + 0.12 * i, 23.36, z + 0.016), (0.1, 0.03, 0.022), g, 0.004)) for i in range(2)]; b.smooth_lathe((24.3, 23.55, z), [(0.001, 0), (0.05, 0.002), (0.012, 0.03), (0.012, 0.1), (0.055, 0.16), (0.05, 0.24)], g, 16); [b.box((22.75 + 0.46 * i, 23.24, z + 0.001), (0.3, 0.02, 0.002), d['whiteP'], 0) for i in range(4)]; P.put(b)
    rack(P, (24.9, 21.6, SZ), 90, rnd); b = P.B('ladder'); b.at((20.35, 25.75, SZ), 0); [b.bar((s * 0.24, -0.2, 0), (s * 0.2, 0.32, 3.4), 0.026, d['wood'], 8) for s in (-1, 1)]; [b.bar((-0.24, -0.2 + 0.0475 * i, 0.31 * i), (0.24, -0.2 + 0.0475 * i, 0.31 * i), 0.02, d['wood'], 8) for i in range(1, 11)]; P.put(b)
    b = P.B('crates'); crate(b, 25.6, 25.6, SZ, 0.7, 0.6, 0.5); crate(b, 25.6, 24.8, SZ, 0.6, 0.6, 0.4); b.box((25.6, 25.6, SZ + 0.62), (0.5, 0.4, 0.24), d['tred'], 0.01); b.lathe((24.3, 25.8, SZ), [(0.16, 0), (0.16, 0.03), (0.012, 0.05), (0.012, 1.5)], d['iron2'], 16); b.ball((24.3, 25.8, SZ + 1.6), 0.08, d['warmb'], 14, 9); P.put(b); P.light('POINT', (24.3, 25.65, SZ + 1.75), 12, 0xffd9a0, 0.1); P.text('GHOST LIGHT', (24.3, 25.76, SZ + 1.2), 0.05, d['whiteP'], 0, extrude=0.001) if 0 else None
    # rehearsal corner in the pit: canvas chair, table, megaphone, script
    b = P.B('dirchair'); w = d['wood']; b.at((9.0, 16.75, -0.66), 200); [b.bar((s * 0.28, -0.24, 0), (s * 0.28, 0.24, 0.62), 0.02, w, 8) for s in (-1, 1)]; [b.bar((s * 0.28, 0.24, 0), (s * 0.28, -0.24, 0.62), 0.02, w, 8) for s in (-1, 1)]; [b.box((s * 0.3, 0, 0.84), (0.07, 0.56, 0.03), w, 0.008) for s in (-1, 1)]; [b.bar((s * 0.3, q * 0.24, 0.6), (s * 0.3, q * 0.24, 0.83 if q < 0 else 1.18), 0.016, w, 8) for s in (-1, 1) for q in (-1, 1)]; b.box((0, 0, 0.6), (0.56, 0.46, 0.02), d['tred'], 0.006); b.box((0, 0.24, 1.05), (0.62, 0.02, 0.26), d['tred'], 0.006); P.put(b); P.text('GENIUS', tf((9.0, 16.75, -0.66), 200)(0, 0.254, 1.05), 0.12, d['tcream'], 20, extrude=0.001)
    b = P.B('dirtable'); rtable(P, b, 8.1, 16.7, -0.66, 0.36, 0.72, cloth=False); b.lathe((8.0, 16.6, 0.06), [(0.03, 0), (0.035, 0.1), (0.11, 0.3)], d['tcream'], 20, caps=False); b.lathe((8.0, 16.6, 0.36), [(0.112, -0.012), (0.112, 0.0)], d['red'], 20, caps=False); mug(b, 8.3, 16.8, 0.06); P.put(b); P.pic('th_script', (8.12, 16.86, 0.064), 0.2, 0.28, 20, rx=0)
    # light: warm wash on the set always, follow spot with its beam in the show
    for x in (9.0, 13.5, 18.0): P.light('AREA', (x, 20.7, 6.7), 240, 0xffeedd, 1.2, aim=(x, 23.2, 1.0))
    P.light('AREA', (13.5, 24.2, 6.4), 170, 0xa9b8ff, 4.0, aim=(13.5, 25.5, 2.5)); P.light('AREA', (3.4, 22.5, 6.0), 90, 0xffc890, 1.4, aim=(2.0, 22.5, 0)); P.light('AREA', (23.4, 22.5, 6.0), 90, 0xffc890, 1.4, aim=(24.0, 23.0, 0)); P.light('AREA', (13.5, 18.2, 0.55), 36, 0xffe2c4, 6.0, aim=(13.5, 21.0, 2.0))
    import effects; src, dst = P.w((17.4, 9.85, 4.35)), P.w((13.5, 20.4, SZ + 0.01)); O = effects.beam(src, dst, .1, 1.25, (1, .94, .82), 0.55, motes=0, tag='theatre')
    for o in O:
        for q in list(o.users_collection): q.objects.unlink(o)
        link(o, P.c); o['show'] = 1; o.name = 'theatre_beam'; o.visible_diffuse = o.visible_glossy = False
    o = P.light('SPOT', (17.4, 9.85, 4.35), 2600, 0xfff0d8, 0.05, aim=(13.5, 20.4, SZ + 0.6), spot=13); o['show'] = 0.0


def rack(P, loc, rz, rnd):
    """Costume rail on wheels."""
    d = m_(); b = P.B('costumes'); b.at(loc, rz); [(b.bar((s * 0.95, 0, 0.1), (s * 0.95, 0, 1.75), 0.018, d['chrome'], 8), b.bar((s * 0.95, -0.28, 0.1), (s * 0.95, 0.28, 0.1), 0.018, d['chrome'], 8), [b.cyl((s * 0.95, q * 0.26, 0.04), 0.04, 0.03, d['cblk'], 12, 'x') for q in (-1, 1)]) for s in (-1, 1)]; b.bar((-0.95, 0, 1.75), (0.95, 0, 1.75), 0.018, d['chrome'], 8); C = ('cvel', 'cnavy2', 'tgold', 'feather', 'green', 'whiteP', 'blue', 'mustard'); F = np.array([[1.0, 0, 0], [0, 0, -1.0], [0, 1.0, 0]])
    for i in range(12):
        x = -0.8 + 0.145 * i; m = d[C[i % 8]]; h = rnd.uniform(0.8, 1.35); b.bar((x, 0, 1.75), (x, 0, 1.66), 0.004, d['chrome'], 5); b.push((x, 0, 1.65), R=rotz(math.radians(90 + rnd.uniform(-10, 10)))); b.prism([(-0.2, -0.05), (0, 0), (0.2, -0.05), (0.17, -0.45), (0.3, -h), (-0.3, -h), (-0.17, -0.45)], -0.045, 0.045, m, R=F); [b.ball((q * 0.21, 0, -0.1), 0.075, m, 10, 7) for q in (-1, 1)]; i % 3 == 0 and b.box((0, 0, -0.46), (0.37, 0.1, 0.05), d['tgold'], 0.01); b.pop()
    b.at(); return P.put(b)


def backstage(P, rnd):
    d = m_(); g = d['tgold']; H = 3.05; D = P.room('dress', 14.5, 26.5, SB + 0.28, 29.6, H, SZ); N = P.room('store', 0.5, 14.36, SB + 0.28, 29.6, H, SZ); wl = [(0, 1.0, d['tred'], 0), (1.0, 1.06, d['tcream'], 0.016), (1.06, H, plain('i_tpink', 0xe9b9b0, 0.8, bump=0.15), 0)]; sl = [(0, H, d['tbrick'], 0)]
    D.wall('S', wl, holes=[(21.3, 22.7, 0, 2.4)], t=0.13, base=d['cblk']); [D.wall(s, wl, t=0.07, base=d['cblk']) for s in 'NEW']; N.wall('S', sl, holes=[(4.4, 7.2, 0, 2.9)], t=0.13); [N.wall(s, sl, t=0.07) for s in 'NEW']
    b = P.B('bfloor'); b.bz(14.4, 26.5, SB + 0.14, 29.6, SZ - 0.06, SZ, d['tcarpet'], 0); b.bz(0.5, 14.4, SB + 0.14, 29.6, SZ - 0.06, SZ, d['tplank'], 0); P.put(b); c = P.B('ceil'); c.bz(14.4, 26.55, SB + 0.15, 29.65, SZ + H, SZ + H + 0.04, d['tcream'], 0); c.bz(0.45, 14.4, SB + 0.15, 29.65, SZ + H, SZ + H + 0.04, d['tblack'], 0); P.put(c, 'dress:C')
    b = P.B('ddoor'); W = 1.362; b.bz(0, W, -0.022, 0.022, 0.012, 2.388, d['tred'], 0.006); [b.box((W / 2, q * 0.026, z), (W - 0.3, 0.014, h), g, 0.006) for q in (-1, 1) for z, h in ((0.55, 0.7),)]; [b.ball((W - 0.08, q * 0.06, 1.05), 0.032, g, 12, 8) for q in (-1, 1)]; j = P.joint(b, (21.326, SB + 0.262, SZ), 0, 'rot', 70, 0, name='dressing'); stick(P.pic('th_star', (22.0, SB + 0.234, SZ + 1.62), 0.62, 0.62, 0), j); P.snap('door', (22.0, SB - 0.95, SZ), 180, note='star door')
    # three lit mirrors over one counter
    b = P.B('vanity'); y = 29.6; z0 = SZ; b.bz(19.6, 26.3, y - 0.56, y, z0 + 0.72, z0 + 0.77, d['tcream'], 0.014); [b.bz(x, x + 0.4, y - 0.52, y - 0.02, z0, z0 + 0.72, d['tcream'], 0.01) for x in (19.62, 21.72, 23.82, 25.88)]; [b.box((x + 0.2, y - 0.53, z0 + q), (0.34, 0.016, 0.2), d['tcream2'], 0.006) for x in (19.62, 21.72, 23.82, 25.88) for q in (0.12, 0.36, 0.6)]; [b.ball((x + 0.2, y - 0.55, z0 + q), 0.014, g, 8, 5) for x in (19.62, 21.72, 23.82, 25.88) for q in (0.12, 0.36, 0.6)]
    for i, x in enumerate((20.9, 23.0, 25.1)):
        b.box((x, y - 0.03, z0 + 1.5), (1.45, 0.06, 1.3), d['tcream'], 0.02); b.box((x, y - 0.064, z0 + 1.5), (1.15, 0.01, 1.0), d['mir'], 0); [b.ball((x + u, y - 0.085, z0 + 1.5 + v), 0.042, d['warmb'], 14, 9) for u, v in [(s * 0.65, -0.5 + 0.25 * q) for s in (-1, 1) for q in range(5)] + [(-0.4 + 0.2 * q, 0.575) for q in range(5)]]; P.light('AREA', (x, y - 0.2, z0 + 1.55), 30, 0xfff0e2, 1.1, aim=(x, y - 2.5, z0 + 1.0)); T = z0 + 0.77
        [b.cyl((x - 0.5 + 0.09 * q, y - 0.2 - 0.05 * (q % 3), T + 0.035), 0.03, 0.07, d[('feather', 'red', 'mustard', 'blue', 'green')[(q + i) % 5]], 14) for q in range(5)]; b.box((x + 0.25, y - 0.3, T + 0.012), (0.26, 0.17, 0.024), d['cblk'], 0.004); [b.cyl((x + 0.165 + 0.055 * (q % 4), y - 0.335 + 0.06 * (q // 4), T + 0.026), 0.021, 0.006, d[('red', 'feather', 'yellow', 'blue', 'green', 'whiteP', 'mustard', 'sauce')[q]], 12) for q in range(8)]; [b.bar((x + 0.45 + 0.02 * q, y - 0.15, T + 0.02), (x + 0.44 + 0.03 * q, y - 0.12, T + 0.2), 0.006, d['wood'], 6) for q in range(4)]; b.cyl((x + 0.47, y - 0.14, T + 0.05), 0.04, 0.1, d['glassc'], 14); [b.ball((x - 0.35 + 0.03 * q, y - 0.42, T + 0.02 + 0.006 * (q % 2)), 0.022, d['whiteP'], 8, 6) for q in range(4)] if i != 1 else None
        chair(P, (x + 0.05, y - 1.05, SZ), 180 + rnd.uniform(-14, 14), 'woodd', 'leather')
    for i, x in enumerate((21.95, 24.05)): b.cyl((x, y - 0.26, T + 0.02), 0.07, 0.03, d['wood'], 16); b.cyl((x, y - 0.26, T + 0.1), 0.014, 0.16, d['wood'], 8); b.box((x, y - 0.26, T + 0.27), (0.16, 0.16, 0.2), d['tcream'], 0.05); m = d[('yellow', 'red')[i]]; [b.ball((x + 0.1 * math.cos(q * 0.8), y - 0.25 + 0.09 * math.sin(q * 0.8), T + 0.36 - 0.045 * (q // 8)), 0.05, m, 9, 6) for q in range(24) if not (math.sin(q * 0.8) < -0.5 and q > 7)]; b.ball((x, y - 0.25, T + 0.39), 0.09, m, 12, 8)
    P.put(b); rack(P, (15.75, 29.0, SZ), 0, rnd); b = P.B('trunk'); b.box((16.0, 27.6, SZ + 0.25), (0.62, 1.0, 0.46), d['woodd'], 0.02); [b.box((16.0, 27.6 + q, SZ + 0.25), (0.64, 0.05, 0.48), g, 0.008) for q in (-0.35, 0.35)]; b.smooth_lathe((16.0, 27.45, SZ + 0.48), [(0.17, 0), (0.17, 0.01), (0.1, 0.02), (0.1, 0.18), (0.0005, 0.19)], d['cblk'], 24); [b.ball((16.0 + 0.1 * math.sin(q * 0.5), 27.9 + 0.03 * q - 0.12, SZ + 0.5 + 0.02 * math.sin(q)), 0.055, d['feather'], 9, 6) for q in range(9)]; P.put(b); P.pic('th_bill2', (17.7, SB + 0.292, SZ + 1.75), 0.7, 0.99, 180, 'dress:S', frame=g); P.pic('th_bill1', (19.3, SB + 0.292, SZ + 1.75), 0.7, 0.99, 180, 'dress:S', frame=g); b = P.B('roses'); [b.ball((24.6 + rnd.uniform(-0.14, 0.14), SB + 0.62 + rnd.uniform(-0.14, 0.14), SZ + 0.62 + rnd.uniform(0, 0.12)), 0.05, d['red'], 9, 6) for _ in range(16)]; b.lathe((24.6, SB + 0.62, SZ), [(0.12, 0), (0.17, 0.5)], d['chrome'], 18); P.put(b); P.snap('sit', (23.05, 28.55, SZ + 0.46), 180, 0.46, 'bix', note='make-up mirror'); P.light('AREA', (20.5, 28.0, SZ + H - 0.05), 70, 0xfff2e8, 1.4, aim=(20.5, 28.0, SZ))
    # scenery store: flats, cannon, wooden horse head, barrels
    b = P.B('store'); [b.box((1.2 + 0.22 * i, 28.4, SZ + 1.35), (0.05, 2.0, 2.6), d[('sprucep', 'stoneP', 'ivy', 'tcream', 'cnavy2')[i % 5]], 0.004, R=roty(0.05)) for i in range(7)]; b.cyl((9.0, 28.6, SZ + 0.55), 0.26, 1.3, d['iron2'], 26, 'x', 0.2); [b.torus((9.1, 28.6 + s * 0.42, SZ + 0.4), 0.36, 0.05, d['wood'], 28, 8) if False else b.cyl((9.2, 28.6 + s * 0.42, SZ + 0.38), 0.38, 0.07, d['wood'], 28, 'y') for s in (-1, 1)]; [b.lathe((11.4 + 0.75 * i, 28.9, SZ), [(0.24, 0), (0.31, 0.4), (0.24, 0.82)], d['wood'], 22) for i in range(3)]; [b.torus((11.4 + 0.75 * i, 28.9, SZ + z), 0.275 + (0.03 if z == 0.4 else 0), 0.014, d['iron2'], 26, 6) for i in range(3) for z in (0.16, 0.66)]; [b.ball((8.0 + 0.22 * i, 27.7, SZ + 0.1), 0.1, d['iron2'], 14, 9) for i in range(3)]; P.put(b); P.text('FOAM. PROBABLY.', (9.0, 28.33, SZ + 0.56), 0.1, d['whiteP'], 0, extrude=0.001); P.light('AREA', (7.0, 28.0, SZ + H - 0.1), 60, 0xffd0a0, 1.2, aim=(7.0, 28.0, 0))


def build(org):
    P = Place('theatre', org); rnd = random.Random(77); m_(); foyer(P, rnd); stalls(P, rnd); stage(P, rnd); backstage(P, rnd); return P
