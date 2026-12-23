"""Tony's Pizza: dining room with the brick oven, kitchen, washroom."""
from .props import *

VIEWS = {'door': ((5.6, 1.75, 1.8), (3.7, 8.2, 1.5), 16, 16 / 9), 'booth': ((3.9, 5.3, 1.75), (13.7, 4.9, 1.2), 17, 16 / 9), 'kitchen': ((9.35, 11.7, 1.95), (2.6, 9.3, 0.85), 16, 16 / 9), 'duo': ((9.2, 2.15, 1.5), (6.1, 6.3, 1.45), 16.5, 9 / 16)}
DUO = [('brutus', 'Idle_Talking_Loop', 20, (6.0, 4.95, 0), 42, 'happy', (0, 0)), ('bix', 'Idle_Talking_Loop', 46, (7.85, 4.95, 0), 40, 'smug', (-0.3, 0.2))]


def oven(P):
    d = mats(); b = P.B('brickoven'); B_ = d['brickr']; x0, x1, y0, y1 = 0.36, 3.24, 6.35, 8.16; cx = 1.8; r = 0.56; zc = 1.32
    for a, c in ((x0, 1.05), (2.55, x1)): b.bz(a, c, y0, y1, 0, 1.0, B_, 0)
    b.bz(1.05, 2.55, y0, y1, 0.82, 1.0, B_, 0); b.bz(1.05, 2.55, y1 - 0.1, y1, 0, 0.82, d['dark'], 0); b.box((cx, y0 - 0.1, 1.05), (x1 - x0 + 0.12, 0.42, 0.1), d['marble'], 0.02); b.bz(x0, x1, y0, y1, 1.0, 1.1, d['concrete'], 0)
    rnd = random.Random(4)
    for k in range(5):                                                        # split logs under the oven
        for i in range(8 - k % 2):
            q = rnd.uniform(0.07, 0.09); xx, zz = 1.14 + 0.18 * i + 0.09 * (k % 2), 0.09 + 0.155 * k; b.cyl((xx, y0 + 0.5, zz), q, 0.75 + rnd.uniform(-0.08, 0.05), d['woodd'], 9, 'y'); b.cyl((xx, y0 + 0.12 + rnd.uniform(-0.02, 0.02), zz), q * 0.88, 0.012, d['woodl'], 9, 'y')
    n = 28; w = 2 * r / n                                                     # front wall with a round-headed mouth
    b.bz(x0, cx - r, y0, y0 + 0.3, 1.1, 2.6, B_, 0); b.bz(cx + r, x1, y0, y0 + 0.3, 1.1, 2.6, B_, 0)
    for i in range(n): xm = cx - r + w * (i + 0.5); b.bz(xm - w / 2, xm + w / 2, y0, y0 + 0.3, zc + math.sqrt(max(0, r * r - (xm - cx) ** 2)) - 0.004, 2.6, B_, 0)
    for i in range(13): t = math.pi * (i + 0.5) / 13; b.box((cx - (r + 0.09) * math.cos(t), y0 - 0.02, zc + (r + 0.09) * math.sin(t)), (0.2, 0.1, 0.125), B_, 0.012, R=roty(t))
    for s in (-1, 1): [b.box((cx + s * (r + 0.09), y0 - 0.02, 1.15 + 0.11 * k), (0.2, 0.1, 0.1), B_, 0.012) for k in range(2)]
    b.bz(x0, x1, y1 - 0.05, y1, 1.1, 2.6, B_, 0); [b.bz(a, c, y0 + 0.3, y1, 1.1, 2.6, B_, 0) for a, c in ((x0, x0 + 0.2), (x1 - 0.2, x1))]
    b.quad([(x0 + 0.2, y0 + 0.3, 2.1), (x1 - 0.2, y0 + 0.3, 2.1), (x1 - 0.2, y1, 2.0), (x0 + 0.2, y1, 2.0)][::-1], d['iron'])
    for i in range(5): b.bar((2.3 + 0.07 * i, 7.2 + 0.05 * (i % 2), 1.15 + 0.05 * (i // 2)), (2.62 + 0.03 * i, 7.8, 1.2 + 0.05 * (i // 2)), 0.05, d['iron'] if i % 2 else d['woodd'], 9)
    for i in range(16): x, y = 2.45 + rnd.uniform(-0.25, 0.25), 7.5 + rnd.uniform(-0.25, 0.25); h = rnd.uniform(0.18, 0.5); b.smooth_lathe((x, y, 1.2), [(0.03, 0), (0.06, h * 0.25), (0.035, h * 0.6), (0.001, h)], d['fire'], 8)
    for i in range(26): b.ball((2.45 + rnd.uniform(-0.35, 0.35), 7.45 + rnd.uniform(-0.35, 0.35), 1.12), rnd.uniform(0.02, 0.04), d['fire'] if i % 2 else d['iron'], 6, 4)
    pizza3(b, 1.5, 6.95, 1.105, 0.24, seed=3); pizza3(b, 1.72, 7.55, 1.105, 0.22, seed=5)
    b.bz(x0 - 0.02, x1 + 0.06, y0 - 0.1, y1, 2.6, 2.74, d['woodd'], 0.02); P8 = [(x0, y0, 2.74), (x1, y0, 2.74), (x1, y1, 2.74), (x0, y1, 2.74)]; T8 = [(1.25, 7.0, 3.35), (2.35, 7.0, 3.35), (2.35, y1, 3.35), (1.25, y1, 3.35)]; [b.quad([P8[i], P8[(i + 1) % 4], T8[(i + 1) % 4], T8[i]], d['brass']) for i in range(4)]; b.bz(1.25, 2.35, 7.0, y1, 3.35, 3.8, d['brass'], 0.01)
    for i, (x, m) in enumerate(((0.5, 'wine'), (0.62, 'oil'), (0.75, 'wine'), (2.85, 'oil'), (2.98, 'wine'), (3.1, 'wine'))): bottle(b, x, y0 - 0.02, 2.74, d[m], 0.3, label=d['cream'] if i % 2 else d['red'])
    pan(b, 0.72, 6.28, 1.1, 0.12, 0.1, d['steel'], d['sauce'], ladle=True); b.lathe((2.9, 6.26, 1.1), [(0.1, 0), (0.13, 0.08)], d['terra'], 18); [b.box((2.9 + 0.05 * math.cos(k), 6.26 + 0.05 * math.sin(k), 1.2), (0.05, 0.03, 0.01), d['basil'], 0, rz=k * 50) for k in range(9)]
    P.put(b, 'din:W'); P.text('FORNO 1987', (1.8, y0 - 0.115, 2.67), 0.12, d['brass'], 0, 'din:W', extrude=0.01); P.light('POINT', (2.3, 7.2, 1.5), 42, 0xff8a3c, 0.15); P.light('SPOT', (1.8, 6.6, 1.45), 14, 0xff9a50, 0.2, aim=(1.8, 5.2, 0.6), spot=130)
    for i, (x, L) in enumerate(((3.42, 1.7), (3.58, 1.5))):                   # peels leaning on the oven
        q = P.B('peel'); q.bar((0, 0, 0), (0, 0, L - 0.4), 0.015, d['woodl'], 8); q.cyl((0, 0, L - 0.18), 0.17, 0.016, d['woodl'] if i else d['steel'], 24, 'y'); o = P.put(q, None, (x + 0.12, 6.45 + 0.12 * i, 0.01)); o.rotation_euler = (math.radians(-5), math.radians(-3), 0); o['movable'] = 1; P.snap('grab', (x, 6.4, 1.0), 180, 1.0, note='peel')
    P.snap('stand', (1.8, 5.6, 0), 180, note='oven')


def counter(P):
    d = mats(); b = P.B('counter'); x0, x1, y0, y1 = 4.1, 9.0, 6.2, 6.85; b.bz(x0, x1, y0, y1, 0.1, 1.0, d['tilew'], 0); b.bz(x0 + 0.03, x1 - 0.03, y0 + 0.05, y1 - 0.02, 0, 0.1, d['dark'], 0); b.bz(x0 - 0.05, x1 + 0.05, y0 - 0.1, y1 + 0.03, 1.0, 1.06, d['marble'], 0.015)
    for z, m in ((0.86, 'red'), (0.8, 'green')): b.bz(x0 - 0.006, x1 + 0.006, y0 - 0.008, y0 + 0.02, z - 0.025, z + 0.025, d[m], 0)
    b.bar((x0 + 0.1, y0 - 0.14, 0.2), (x1 - 0.1, y0 - 0.14, 0.2), 0.02, d['brass'], 12); [b.bar((x, y0, 0.2), (x, y0 - 0.14, 0.2), 0.012, d['brass'], 8) for x in np.linspace(x0 + 0.3, x1 - 0.3, 6)]
    z = 1.06; X0, X1, Y0, Y1 = 4.2, 6.1, 6.2, 6.72                             # heated case with the day's pizzas
    b.bz(X0, X1, Y0, Y1, z, z + 0.05, d['steel'], 0.006); b.bz(X0, X1, Y0 + 0.05, Y1, z + 0.5, z + 0.54, d['steel'], 0.006); b.quad([(X0, Y0 + 0.01, z + 0.05), (X1, Y0 + 0.01, z + 0.05), (X1, Y0 + 0.09, z + 0.5), (X0, Y0 + 0.09, z + 0.5)], d['glassc']); [b.quad([(x, Y0 + 0.01, z + 0.05), (x, Y1, z + 0.05), (x, Y1, z + 0.5), (x, Y0 + 0.09, z + 0.5)], d['glassc']) for x in (X0, X1)]; b.bz(X0 + 0.05, X1 - 0.05, Y0 + 0.13, Y1 - 0.05, z + 0.29, z + 0.3, d['glassc'], 0); [b.cyl((x, Y1 - 0.02, z + 0.28), 0.012, 0.45, d['chrome'], 8) for x in (X0 + 0.02, X1 - 0.02)]; b.bz(X0 + 0.1, X1 - 0.1, Y1 - 0.12, Y1 - 0.08, z + 0.485, z + 0.498, d['warm'], 0)
    for i, (x, r, c) in enumerate(((4.5, 0.2, 2), (5.0, 0.2, 0), (5.5, 0.2, 3), (5.9, 0.13, 0))): b.cyl((x, 6.46, z + 0.056), r * 1.06, 0.01, d['steel'], 24); pizza3(b, x, 6.46, z + 0.062, r, c, i)
    for i in range(8): x = 4.36 + 0.21 * i; b.box((x, 6.5, z + 0.32), (0.13, 0.16, 0.035), d['crust'] if i % 2 else d['cheese'], 0.012); i % 2 or b.cyl((x, 6.5, z + 0.34), 0.03, 0.008, d['pep'], 10)
    P.light('AREA', (5.15, 6.5, z + 0.47), 7, 0xffe2b8, 0.9, aim=(5.15, 6.45, 0))
    b.lathe((6.4, 6.36, z), [(0.07, 0), (0.085, 0.02), (0.085, 0.16), (0.07, 0.18)], d['glassc'], 20, caps=False); [b.cyl((6.4 + 0.03 * math.cos(k * 2), 6.36 + 0.03 * math.sin(k * 2), z + 0.012 + 0.006 * k), 0.02, 0.005, d['brass'] if k % 3 else d['chrome'], 12) for k in range(12)]; b.box((6.4, 6.36, z + 0.1), (0.07, 0.03, 0.002), d['green'], 0, R=rotx(0.9))
    napkins(b, 6.65, 6.4, z); [shaker(b, 6.8 + 0.055 * i, 6.36, z, d[m]) for i, m in enumerate(('red', 'green', 'whiteP'))]; b.cyl((7.08, 6.32, z + 0.008), 0.05, 0.016, d['dark'], 18); b.smooth_lathe((7.08, 6.32, z + 0.014), [(0.045, 0), (0.04, 0.03), (0.015, 0.045), (0.001, 0.046)], d['brass'], 18); b.cyl((7.08, 6.32, z + 0.064), 0.008, 0.012, d['chrome'], 10); papers(b, 7.3, 6.42, z, 9, w=0.16, h=0.24, m=d['cream'])
    for i in range(7): b.box((8.62 + 0.004 * (i % 3), 6.5, z + 0.024 + 0.046 * i), (0.42, 0.42, 0.042), d['paper'] if i % 2 else d['whiteP'], 0.004, rz=(i * 37) % 7 - 3)
    P.put(b); P.pic('boxlid', (8.62, 6.5, z + 0.343), 0.4, 0.4, 3, rx=0); register(P, (7.85, 6.8, z), 0); P.pic('ticket', (6.62, 6.195, 0.62), 0.14, 0.18, 0); P.pic('banned', (8.4, 6.19, 0.56), 0.36, 0.48, 0, frame=d['woodd'])
    [stool(P, (x, 5.72, 0)) for x in (4.55, 5.5, 6.9, 7.85)]; P.snap('stand', (7.4, 5.3, 0), 180, note='order here'); P.snap('stand', (7.8, 7.3, 0), 0, note='behind till'); P.snap('put', (7.25, 6.3, z), 0, z); P.snap('lean', (8.9, 5.75, 0), 180, z, note='counter')
    q = P.B('backbar'); X0, X1 = 4.1, 9.1; q.bz(X0, X1, 7.78, 8.2, 0, 0.94, d['frame_g'], 0.01); q.bz(X0 - 0.02, X1 + 0.02, 7.74, 8.2, 0.94, 0.98, d['wood'], 0.01); z = 0.98
    [q.box((X0 + 0.36 + 0.71 * i, 7.775, 0.5), (0.6, 0.02, 0.7), d['frame_g'], 0.012) for i in range(7)]; [q.ball((X0 + 0.6 + 0.71 * i, 7.755, 0.72), 0.016, d['brass'], 8, 6) for i in range(7)]
    q.box((8.55, 8.0, z + 0.2), (0.62, 0.36, 0.36), d['red'], 0.03); q.box((8.55, 7.86, z + 0.05), (0.56, 0.2, 0.03), d['chrome'], 0.005); [(q.cyl((8.55 + s * 0.14, 7.79, z + 0.2), 0.035, 0.05, d['chrome'], 14), q.bar((8.55 + s * 0.14, 7.76, z + 0.19), (8.55 + s * 0.14, 7.62, z + 0.18), 0.014, d['dark'], 8)) for s in (-1, 1)]; [mug(q, 8.32 + 0.085 * i, 8.0, z + 0.38, d['whiteP'], r=0.032, h=0.06) for i in range(6)]
    for k, (x, n) in enumerate(((4.35, 14), (4.68, 11), (5.0, 8))): [plate(q, x, 7.98, z + 0.011 * i, 0.14) for i in range(n)]
    for i in range(6): glass_(q, 5.35 + 0.085 * (i % 3), 7.92 + 0.09 * (i // 3), z)
    P.put(q)


def dining(P):
    d = mats(); R = P.room('din', 0.32, 13.68, 2.1, 8.2, 3.8); V = P.room('bay', 0.32, 6.88, 0.32, 2.1, 3.8); wn = d['frame_g']; cr = d['cream']; red = plain('i_tonyred', 0xb8292a, 0.6, bump=0.15)
    lay = lambda top: [(0, 1.05, wn, 0.02), (1.05, 3.8, top, 0)]
    R.wall('W', lay(cr), base=wn, rail=(1.07, d['wood'], 0.05), crown=d['wood'], sockets=(3.2, 5.6)); R.wall('E', lay(d['brickr']), base=wn, rail=(1.07, d['wood'], 0.05), crown=d['wood'], sockets=(7.9,))
    R.wall('S', lay(cr), holes=[(0.32, 6.88, 0, 3.8)], t=0.06, base=wn, rail=(1.07, d['wood'], 0.05), crown=d['wood'], switches=(7.15,)); R.wall('N', [(0, 1.05, wn, 0.0), (1.05, 3.8, d['tilew'], 0)], holes=[(5.0, 8.4, 1.15, 2.25), (9.55, 10.85, 0, 2.65), (12.3, 13.2, 0, 2.55)], t=0.07, crown=d['wood'], case=d['woodd'], switches=(11.0,))
    for s in 'WE': V.wall(s, lay(cr), t=0.05 if s == 'W' else 0.1, base=wn, rail=(1.07, d['wood'], 0.05), crown=d['wood'])
    b = P.B('ribs'); [b.box((0.32 + 0.3 + 0.45 * i, 2.1, 0), (0.01, 0.01, 0.01), wn, 0) for i in range(1)]
    for y in np.arange(2.4, 8.1, 0.42): b.box((13.65, y, 0.55), (0.02, 0.3, 0.7), wn, 0.01); y < 6.2 and b.box((0.35, y, 0.55), (0.02, 0.3, 0.7), wn, 0.01)
    for x in np.arange(7.2, 13.5, 0.42): b.box((x, 2.13, 0.55), (0.3, 0.02, 0.7), wn, 0.01)
    b.bz(0.32, 6.88, 0.3, 0.33, 3.26, 3.8, cr, 0); b.bz(6.82, 7.0, 2.02, 2.16, 0, 3.8, d['woodd'], 0.012); b.bz(6.84, 6.98, 0.3, 0.44, 0, 3.8, d['woodd'], 0.012); P.put(b)
    checker(P, 'floor', 0.32, 13.68, 0.32, 8.28, 0.42, plain('i_tileA', 0xf3e9d2, 0.28, coat=0.4, vary=0.1), plain('i_tileB', 0x2d6a55, 0.3, coat=0.4, vary=0.12), d['greyp'], [(6.94, 14, 0, 2.05), (4.45, 5.9, 0, 1.08)])
    c = P.B('ceil'); c.bz(0.3, 13.7, 0.3, 8.35, 3.8, 3.84, d['ceil'], 0); [c.bz(0.32, 13.68, y - 0.09, y + 0.09, 3.6, 3.8, d['woodd'], 0.015) for y in (2.2, 4.1, 6.0)]
    for x in (4.2, 9.8):                                                        # ceiling fans
        c.cyl((x, 5.05, 3.66), 0.03, 0.28, d['brass'], 10); c.cyl((x, 5.05, 3.5), 0.12, 0.12, d['brass'], 20); [c.box((x + 0.45 * math.cos(a), 5.05 + 0.45 * math.sin(a), 3.5), (0.62, 0.15, 0.015), d['woodd'], 0.004, rz=math.degrees(a)) for a in np.linspace(0.3, 6.58, 6)[:-1]]
    ceiling_bits(c, [(2.6, 3.2), (7, 3.2), (11.5, 3.2)], 3.8); ceiling_bits(c, [(7.4, 5.2)], 3.8, 'smoke'); ceiling_bits(c, [(2.6, 5.1), (12, 5.1)], 3.8, 'vent')
    P.put(c, 'din:C'); l = P.B('lamps')
    for x, y, dr in ((1.6, 3.9, 1.35), (4.0, 3.9, 1.35), (8.1, 3.7, 1.35), (10.5, 4.6, 1.35), (13.0, 3.25, 1.45), (13.0, 5.45, 1.45), (1.35, 1.25, 1.35), (3.2, 1.25, 1.35)): pendant(P, l, x, y, 3.8, dr, d['green'] if (x > 12) else d['red'], 0.21, 24, 0xfff7ee)
    for x in (4.9, 6.2, 7.5, 8.7): pendant(P, l, x, 6.5, 3.8, 1.25, d['brass'], 0.13, 14, 0xfff7ee)
    P.put(l); [P.light('AREA', p, 190, 0xf7fbff, 2.4, aim=(p[0], p[1], 0)) for p in ((3.4, 4.9, 3.55), (7.6, 5.0, 3.55), (11.6, 5.0, 3.55))]
    # doors
    e = P.B('entry'); w = 1.25; f = d['frame_g']; [e.bz(a, c, -0.03, 0.03, u, v, f, 0.006) for a, c, u, v in ((0, 0.12, 0.02, 2.36), (w - 0.12, w, 0.02, 2.36), (0.12, w - 0.12, 0.02, 0.3), (0.12, w - 0.12, 2.24, 2.36))]; e.quad([(0.12, 0, 0.3), (w - 0.12, 0, 0.3), (w - 0.12, 0, 2.24), (0.12, 0, 2.24)], d['glassc']); [e.bar((w - 0.2, s * 0.07, 0.9), (w - 0.2, s * 0.07, 1.5), 0.016, d['brass'], 10) for s in (-1, 1)]; e.box((w / 2, 0.02, 1.85), (0.36, 0.012, 0.2), d['whiteP'], 0.004); e.box((w / 2, -0.02, 1.85), (0.36, 0.012, 0.2), d['red'], 0.004)
    P.joint(e, (4.555, 1.05, 0), 0, 'rot', 92, 0, name='entry'); P.text('OPEN', (5.18, 1.022, 1.85), 0.1, d['whiteP'], 0, extrude=0.002); P.text('CLOSED', (5.18, 1.082, 1.85), 0.066, d['red'], 180, extrude=0.002); P.snap('door', (5.18, 2.0, 0), 0, note='entry inside'); P.snap('door', (5.18, -0.5, 0), 180, note='entry outside')
    t = P.B('bell'); t.pipe([(4.62, 1.1, 2.46), (4.75, 1.18, 2.52), (4.85, 1.2, 2.47)], 0.006, d['brass'], 6); t.lathe((4.85, 1.2, 2.39), [(0.04, 0), (0.028, 0.03), (0.01, 0.06)], d['brass'], 14); t.box((5.18, 1.75, 0.008), (1.3, 0.8, 0.014), d['dark'], 0.004); P.put(t); P.text('CIAO!', (5.18, 1.7, 0.017), 0.24, d['yellow'], 180, rx=0, extrude=0.001)
    door(P, R, 'N', 10.2, 1.3, 2.65, 'swing', name='kitchen_a'); door(P, R, 'N', 12.75, 0.9, 2.55, 'panel', d['woodd'], hinge=1, name='wc', lim=74); P.text('RESTROOM', (12.75, 8.16, 2.72), 0.11, d['brass'], 0, 'din:N', extrude=0.008); P.pic('photo_open', (12.75, 8.17, 3.2), 0.6, 0.45, 0, 'din:N', frame=d['brass'])
    # tables
    b = P.B('tables')
    for i, (x, y, kind) in enumerate(((1.6, 3.9, 0), (4.0, 3.9, 1), (8.1, 3.7, 2), (10.5, 4.6, 3), (1.46, 1.25, 4), (3.35, 1.42, 5))):
        rtable(P, b, x, y, 0, 0.44); z = 0.765; a = 0 if i not in (3, 5) else 90
        for s in (-1, 1): dx, dy = (s * 0.76, 0) if a == 0 else (0, s * 0.76); chair(P, (x + dx, y + dy, 0), (-90 * s if a == 0 else (0 if s > 0 else 180)) + (7 * s if i % 2 else -5), 'woodd', 'leather')
        P.snap('put', (x, y, z), 0, z)
        if kind in (0, 3): b.cyl((x, y, z + 0.004), 0.2, 0.008, d['steel'], 26); pizza3(b, x, y, z + 0.01, 0.185, 3 if kind else 1, i); [plate(b, x + s * (0.3 if a == 0 else 0), y + (0 if a == 0 else s * 0.3), z, 0.085) for s in (-1, 1)]; glass_(b, x + 0.24, y + 0.24, z, d['cola'], straw=d['red']); glass_(b, x - 0.24, y - 0.2, z, d['oil'], straw=d['whiteP'])
        else:
            bottle(b, x, y + 0.02, z, d['wine'], 0.24, 0.035, d['cream'], d['cream']); b.lathe((x, y + 0.02, z + 0.24), [(0.011, 0), (0.01, 0.13)], d['cream'], 10); b.smooth_lathe((x, y + 0.02, z + 0.375), [(0.003, 0), (0.008, 0.012), (0.001, 0.035)], d['fire'], 8); [shaker(b, x + 0.09 + 0.05 * k, y + 0.1, z, d[m]) for k, m in enumerate(('red', 'green'))]; napkins(b, x - 0.13, y + 0.1, z)
            if kind in (1, 5): plate(b, x - 0.05, y - 0.24, z, 0.1); b.box((x - 0.05, y - 0.24, z + 0.02), (0.1, 0.05, 0.02), d['crust'], 0.006, rz=30); mug(b, x + 0.2, y - 0.2, z, d['whiteP'], a=0.5)
            if kind in (2, 4): b.box((x + 0.05, y - 0.22, z + 0.009), (0.17, 0.24, 0.012), d['red'], 0.003, rz=12)
    for y0, y1 in ((2.16, 4.26), (4.36, 6.46)):
        booth(P, 13.0, y0, 1.3, face=1); booth(P, 13.0, y1, 1.3, face=-1); ym = (y0 + y1) / 2; table4(b, 13.02, ym, 0, 1.26, 0.74); z = 0.755; P.snap('put', (13.0, ym, z), 0, z); napkins(b, 13.5, ym, z); [shaker(b, 13.5, ym - 0.13 + 0.06 * k, z, d[m]) for k, m in enumerate(('red', 'green', 'whiteP'))]
        if y0 < 3: P.pic('menu1', (12.75, ym - 0.12, z + 0.003), 0.36, 0.24, 25, rx=0); glass_(b, 12.85, ym + 0.2, z, d['cola'], straw=d['red']); plate(b, 13.15, ym + 0.14, z, 0.11); [b.box((13.15 + 0.03 * math.cos(k * 1.7), ym + 0.14 + 0.03 * math.sin(k * 1.7), z + 0.022 + 0.004 * k), (0.07, 0.014, 0.014), d['cheese'], 0.002, rz=k * 47) for k in range(9)]
        else: b.cyl((12.95, ym, z + 0.004), 0.23, 0.008, d['steel'], 26); pizza3(b, 12.95, ym, z + 0.01, 0.215, 5, 9); [b.box((12.6 + 0.05 * k, ym + 0.24 - 0.03 * k, z + 0.012), (0.09, 0.03, 0.02), d['crust'], 0.006, rz=40 * k) for k in range(3)]; glass_(b, 13.25, ym - 0.22, z, d['oil'], straw=d['green'])
    P.put(b)
    # walls: photos, menus, tv, shelf with bottles
    for img, side, c, z, w, h, fr in (('photo_prize', 'W', 5.4, 2.0, 0.72, 0.54, 'brass'), ('photo_record', 'W', 4.4, 2.35, 0.66, 0.5, 'dark'), ('photo_open', 'W', 4.45, 1.68, 0.54, 0.4, 'woodd'), ('grade', 'W', 3.55, 1.95, 0.36, 0.47, 'dark'), ('newspaper', 'W', 2.85, 2.1, 0.42, 0.56, 'woodd'), ('photo_record', 'S', 8.3, 2.05, 0.84, 0.63, 'brass'), ('movie', 'S', 9.55, 2.1, 0.6, 0.85, 'dark'), ('photo_prize', 'S', 10.7, 2.3, 0.6, 0.45, 'woodd'), ('photo_open', 'S', 10.7, 1.7, 0.6, 0.45, 'dark'), ('art2', 'S', 12.9, 2.2, 0.98, 0.7, 'brass'), ('photo_prize', 'E', 3.2, 2.15, 0.76, 0.57, 'brass'), ('art1', 'E', 5.4, 2.15, 0.84, 0.6, 'dark')): P.on(img, R, side, c, z, w, h, frame=d[fr])
    [P.pic(m, (5.15 + 1.32 * i + 0.27, 8.15, 2.86), 1.26, 0.84, 0, 'din:N', 0.55, d['woodd']) for i, m in enumerate(('menu1', 'menu2', 'menu3'))]
    b = P.B('wallbits'); p, r = R.at('E', 7.15, 2.72, 0.07); b.at(p, r); b.box((0, 0, 0), (1.2, 0.07, 0.7), d['dark'], 0.01); b.bar((0, 0.03, 0.3), (0, 0.05, 0.6), 0.02, d['dark']); P.put(b, 'din:E'); P.on('tv_match', R, 'E', 7.15, 2.72, 1.14, 0.64, 0.112, glow_=1.5, rough=0.2)
    b = P.B('clock'); R.on(b, 'N', 9.1, 2.95); clock_(b, 0, 0.2, d['red'], 7, 42); P.put(b, 'din:N'); b = P.B('shelfW'); b.bz(0.34, 0.58, 2.3, 5.9, 2.86, 2.9, d['wood'], 0.006); [b.box((0.42, y, 2.8), (0.16, 0.03, 0.1), d['iron'], 0.004) for y in (2.6, 4.1, 5.6)]; rnd = random.Random(8); y = 2.4
    while y < 5.8:
        k = rnd.randint(0, 5)
        if k < 3: bottle(b, 0.47, y, 2.9, d[('wine', 'oil', 'wine')[k]], rnd.uniform(0.26, 0.33), label=d[('cream', 'red', 'whiteP')[k]])
        elif k == 3: b.lathe((0.47, y, 2.9), [(0.06, 0), (0.065, 0.02), (0.065, 0.16), (0.05, 0.18)], d['sauce'], 16); b.cyl((0.47, y, 3.09), 0.055, 0.025, d['brass'], 16); y += 0.05
        elif k == 4: pot(b, 0.47, y + 0.03, 2.9, 0.62, 'trail', int(y * 10)); y += 0.14
        else: b.cyl((0.47, y, 2.97), 0.055, 0.14, d['red'], 16); b.cyl((0.47, y, 2.97), 0.0555, 0.06, d['cream'], 16); y += 0.03
        y += 0.115
    P.put(b, 'din:W')
    g = P.B('garlic')                                                            # garlic and chilli strings by the kitchen
    for i, x in enumerate((9.32, 11.05)):
        g.bar((x, 8.14, 2.6), (x, 8.14, 1.65), 0.006, d['cream'], 5)
        for k in range(12): a = k * 2.4; (g.ball((x + 0.035 * math.cos(a), 8.11 + 0.025 * math.sin(a), 2.5 - 0.075 * k), 0.036, d['paper'], 10, 7, 0.9) if i == 0 else g.bar((x, 8.12, 2.5 - 0.07 * k), (x + 0.06 * math.cos(a), 8.1 + 0.04 * math.sin(a), 2.4 - 0.07 * k), 0.012, d['red'], 7, 0.002))
    P.put(g, 'din:N')
    drinks_fridge(P, (11.55, 8.17, 0), 0, 0.82, 2.1, fams=(5,), rnd=random.Random(2), head='SODA', hc='red', wall='din:N')
    # jukebox
    j = P.B('juke'); p, r = R.at('E', 7.15, 0, 0.02); j.at(p, r); j.bz(-0.45, 0.45, -0.55, 0, 0.06, 1.05, d['red'], 0.03); j.bz(-0.42, 0.42, -0.5, -0.04, 0, 0.06, d['dark'], 0)
    for q, m in ((0.45, 'red'), (0.38, 'led_y'), (0.345, 'chrome'), (0.31, 'dark')): j.push((0, -0.275 - 0.012 * (0.45 - q) * 10, 1.05), R=rotx(math.pi / 2)); j.lathe((0, 0, 0), [(q, -0.275), (q, 0.275)], d[m], 32, a0=0, a1=math.pi); j.pop()
    [j.bz(s * 0.4 - 0.03, s * 0.4 + 0.03, -0.575, -0.55, 0.15, 1.05, d['led_y' if s > 0 else 'led_r'], 0.01) for s in (-1, 1)]; j.bz(-0.3, 0.3, -0.565, -0.55, 0.15, 0.6, d['chrome'], 0.01); [j.box((0, -0.572, 0.2 + 0.05 * i), (0.52, 0.01, 0.02), d['dark'], 0) for i in range(8)]; [j.cyl((-0.25 + 0.1 * i, -0.56, 0.68), 0.02, 0.03, d[('red', 'yellow', 'green', 'blue', 'red', 'yellow')[i]], 12, 'y') for i in range(6)]; P.put(j); P.on('jukebox', R, 'E', 7.15, 0.95, 0.6, 0.4, 0.59, glow_=1.4, wall=None); P.light('POINT', (12.9, 7.15, 1.1), 7, 0xffb347, 0.1); P.snap('stand', (12.4, 7.15, 0), 90, note='jukebox')
    # by the wall: gumball machine, coat rack, plants, high chair, umbrella stand, wet-floor sign
    k = P.B('gum'); k.lathe((11.45, 2.5, 0), [(0.17, 0), (0.15, 0.03), (0.035, 0.07), (0.035, 0.6), (0.13, 0.66), (0.15, 0.92), (0.1, 0.96)], d['red'], 24); k.lathe((11.45, 2.5, 0.96), [(0.1, 0), (0.16, 0.08), (0.17, 0.17), (0.13, 0.28), (0.06, 0.33)], d['glassc'], 20, caps=False); k.lathe((11.45, 2.5, 1.28), [(0.08, 0), (0.06, 0.05), (0.01, 0.07)], d['red'], 20); k.cyl((11.45, 2.65, 0.78), 0.035, 0.03, d['chrome'], 14, 'y'); rnd = random.Random(1); C = [d[m] for m in ('red', 'yellow', 'blue', 'green', 'whiteP', 'mustard')]
    for i in range(110): a, u = rnd.uniform(0, 6.28), rnd.uniform(0, 1) ** 0.5; zz = rnd.uniform(0.02, 0.2); k.ball((11.45 + u * (0.08 + 0.32 * zz) * math.cos(a), 2.5 + u * (0.08 + 0.32 * zz) * math.sin(a), 0.98 + zz), 0.019, rnd.choice(C), 7, 5)
    k.lathe((7.3, 2.45, 0), [(0.2, 0), (0.18, 0.03), (0.03, 0.06)], d['woodd'], 20); k.bar((7.3, 2.45, 0.05), (7.3, 2.45, 1.85), 0.022, d['woodd'], 10); k.ball((7.3, 2.45, 1.87), 0.035, d['brass'], 10, 7)
    for i in range(6): a = i * math.pi / 3; k.pipe([(7.3, 2.45, 1.68), (7.3 + 0.1 * math.cos(a), 2.45 + 0.1 * math.sin(a), 1.66), (7.3 + 0.16 * math.cos(a), 2.45 + 0.16 * math.sin(a), 1.74)], 0.01, d['brass'], 6)
    k.smooth_lathe((7.42, 2.55, 0.85), [(0.17, 0), (0.15, 0.4), (0.09, 0.72), (0.02, 0.84)], d['teal'], 14); k.smooth_lathe((7.2, 2.6, 1.05), [(0.13, 0), (0.12, 0.35), (0.07, 0.58), (0.02, 0.66)], d['mustard'], 14); k.lathe((6.72, 1.85, 0), [(0.11, 0), (0.13, 0.45)], d['brass'], 18); [k.bar((6.72 + 0.03 * q, 1.85, 0.05), (6.72 + 0.07 * q, 1.85 - 0.03, 0.85), 0.018, d[m], 8, 0.03) for q, m in ((-1, 'red'), (1, 'blue'))]
    pot(k, 0.72, 2.6, 0, 1.5, 'palm', 3, d['terra']); pot(k, 0.75, 0.62, 0, 1.2, 'snake', 6, d['green']); pot(k, 6.5, 0.7, 0, 1.3, 'bush', 7, d['green']); P.put(k); wet_sign(P, (9.3, 6.2, 0), 40)
    f = P.B('floorbits'); rnd = random.Random(5)
    for _ in range(26): x, y = rnd.uniform(0.6, 12), rnd.uniform(2.3, 5.6); f.box((x, y, 0.004), (rnd.uniform(0.015, 0.04), rnd.uniform(0.01, 0.03), 0.006), rnd.choice([d['crust'], d['cheese'], d['basil'], d['paper']]), 0, rz=rnd.uniform(0, 180))
    f.box((8.75, 4.45, 0.004), (0.13, 0.13, 0.004), d['paper'], 0, rz=25); f.box((3.0, 4.75, 0.012), (0.1, 0.05, 0.02), d['crust'], 0.004, rz=60); P.put(f)
    # paper flags across the room
    s = P.B('flags'); m3 = [d['green'], d['whiteP'], d['red']]
    for y in (3.15, 5.9 - 0.35):  # every flag swings to its own side, so the row never turns into a line when seen end-on
        for a, c in ((0.4, 4.8), (4.8, 9.2), (9.2, 13.6)):
            q = [(a + (c - a) * t, y, 3.55 - 0.9 * 0.28 * 4 * t * (1 - t)) for t in np.linspace(0, 1, 15)]; s.pipe(q, 0.004, d['paper'], 4); [s.tri([(q[i][0] + 0.03, y, q[i][2]), (q[i + 1][0] - 0.03, y, q[i + 1][2]), ((q[i][0] + q[i + 1][0]) / 2, y + (-1) ** i * (0.09 + 0.07 * ((i * 0.618) % 1)), min(q[i][2], q[i + 1][2]) - 0.19)], m3[i % 3]) for i in range(14)]
    P.put(s)


def kitchen(P):
    d = mats(); R = P.room('kit', 0.32, 11.8, 8.36, 12.6, 3.4); W = P.room('wc', 11.94, 13.68, 8.36, 10.3, 3.0); tl = d['tilew']; st = [(0, 1.9, tl, 0.012), (1.9, 3.4, d['whiteP'], 0)]
    R.wall('S', st, holes=[(5.0, 8.4, 1.15, 2.25), (9.55, 10.85, 0, 2.65)], t=0.075, case=d['steel']); R.wall('N', st, holes=[(9.95, 11.05, 0, 2.6)], t=0.09, case=d['steel'], switches=(9.6,)); R.wall('W', st, holes=[(9.4, 10.6, 0, 2.5)], t=0.02, case=d['steel']); R.wall('E', st, t=0.05, sockets=(9.2,))
    checker(P, 'kfloor', 0.32, 11.8, 8.28, 12.75, 0.3, plain('i_ktileA', 0xb9bfc2, 0.4, coat=0.2, vary=0.12), plain('i_ktileB', 0xa9b0b4, 0.4, coat=0.2, vary=0.12), d['greyp']); c = P.B('kceil'); c.bz(0.3, 11.94, 8.3, 12.7, 3.4, 3.44, d['whiteP'], 0); [c.bz(x - 0.01, x + 0.01, 8.36, 12.6, 3.392, 3.4, d['greyp'], 0) for x in np.arange(0.9, 11.8, 0.6)]; [c.bz(0.32, 11.8, y - 0.01, y + 0.01, 3.392, 3.4, d['greyp'], 0) for y in np.arange(8.96, 12.6, 0.6)]
    for x in (2.4, 6.0, 9.6): tubes(P, c, x, 10.5, 3.4, 1.5, 'x', 120, 0xf4f9ff, 0.4)
    ceiling_bits(c, [(4.2, 11.5)], 3.4, 'vent'); ceiling_bits(c, [(4.2, 9.5), (8, 9.5)], 3.4); c.pipe([(0.5, 12.4, 3.25), (11.6, 12.4, 3.25)], 0.05, d['steel'], 12); P.put(c, 'kit:C')
    # pass-through shelf, heat lamps, tickets
    b = P.B('pass'); b.bz(4.95, 8.45, 8.0, 8.75, 1.1, 1.15, d['steel'], 0.01); b.bz(5.0, 8.4, 8.5, 8.53, 2.02, 2.07, d['chrome'], 0.004); [(b.bar((x, 8.45, 2.25), (x, 8.45, 1.98), 0.006, d['dark'], 6), b.lathe((x, 8.45, 1.84), [(0.12, 0), (0.05, 0.12), (0.02, 0.15)], d['red'], 18, caps=False), b.ball((x, 8.45, 1.88), 0.04, d['warm'], 10, 6), P.light('POINT', (x, 8.45, 1.82), 6, 0xffd9a8, 0.05)) for x in (5.7, 6.7, 7.7)]
    for i, x in enumerate((5.6, 6.3, 7.1)): plate(b, x, 8.4, 1.15, 0.15); (pizza3(b, x, 8.4, 1.165, 0.125, 0, i + 11) if i != 1 else [b.ball((x + 0.05 * math.cos(k * 1.3), 8.4 + 0.05 * math.sin(k * 1.3), 1.185), 0.035, d['sauce'] if k % 2 else d['crust'], 9, 6) for k in range(5)])
    b.cyl((8.15, 8.42, 1.16), 0.04, 0.015, d['dark'], 16); b.smooth_lathe((8.15, 8.42, 1.165), [(0.036, 0), (0.03, 0.025), (0.001, 0.038)], d['chrome'], 16); P.put(b); [P.pic('ticket', (5.35 + 0.31 * i, 8.545, 1.94), 0.13, 0.17, 180 + (i * 7) % 5 - 2) for i in range(10)]; P.snap('put', (6.7, 8.4, 1.15), 0, 1.15, note='pass')
    b = P.B('underpass'); b.bz(5.0, 8.4, 8.37, 8.72, 0.1, 0.8, d['steel'], 0.006); b.bz(4.97, 8.43, 8.37, 8.78, 0.8, 0.84, d['steel'], 0.006); b.bz(5.05, 8.35, 8.4, 8.68, 0, 0.1, d['dark'], 0); [b.bz(5.03 + 0.42 * i, 5.41 + 0.42 * i, 8.72, 8.735, 0.14, 0.76, d['steel'], 0.006) for i in range(8)]; [b.bar((5.1 + 0.42 * i, 8.765, 0.7), (5.34 + 0.42 * i, 8.765, 0.7), 0.009, d['chrome'], 8) for i in range(8)]; [b.cyl((5.2 + 0.13 * i, 8.6, 0.9), 0.05, 0.12, d[('red', 'whiteP', 'green')[i % 3]], 14) for i in range(9)]; [b.box((6.75 + 0.3 * i, 8.6, 0.88), (0.24, 0.26, 0.08), d['paper'], 0.006) for i in range(5)]; P.put(b, 'kit:S')
    # cooking line on the back wall
    zt = range_(P, (2.3, 12.56, 0), 0, 1.6, wall='kit:N'); hood(P, (2.3, 12.57, 0), 0, 2.0, 2.05, 3.4, wall='kit:N'); b = P.B('cook'); y = 12.56; pan(b, 1.77, y - 0.24, zt, 0.17, 0.26, liq=d['sauce'], ladle=True); pan(b, 2.3, y - 0.57, zt, 0.15, 0.06, d['iron'], d['cheese'], handle=True); pan(b, 2.83, y - 0.24, zt, 0.19, 0.3, lid=True); pan(b, 2.83, y - 0.58, zt, 0.12, 0.1, liq=d['water']); P.put(b, 'kit:N')
    b = P.B('line'); steel_table(b, 4.0, 12.24, 1.5, 0.68, back=True); sink(b, 6.2, 12.57, 2.2, 0.68, n=3, dishes=6); steel_table(b, 8.3, 12.24, 1.7, 0.68, back=True); z = 0.92
    for i in range(4): crate(b, 3.55 + 0.0 * i, 12.2, 0.235 + 0.24 * i if i < 2 else 9, 0.5, 0.4, 0.22, d['plastic'], (d['red'], d['basil']) if i == 0 else (d['cheese'], None)) if i < 2 else None
    b.box((3.6, 12.3, z + 0.16), (0.36, 0.4, 0.32), d['steel'], 0.02); b.cyl((3.6, 12.12, z + 0.4), 0.09, 0.16, d['steel'], 16); b.cyl((3.6, 12.08, z + 0.2), 0.12, 0.02, d['chrome'], 20, 'y'); [b.box((4.05 + 0.02 * k, 12.35, z + 0.14 + 0.012 * k), (0.3, 0.02, 0.24), d['woodl'], 0.004, R=rotx(-0.25)) for k in range(3)]; b.box((4.42, 12.2, z + 0.015), (0.42, 0.3, 0.03), d['woodl'], 0.006); [b.ball((4.32 + 0.09 * (k % 3), 12.14 + 0.09 * (k // 3), z + 0.068), 0.04, d['red'], 12, 8, 0.85) for k in range(5)]; b.box((4.52, 12.08, z + 0.034), (0.2, 0.03, 0.003), d['chrome'], 0, rz=15); b.box((4.66, 12.12, z + 0.04), (0.1, 0.024, 0.02), d['dark'], 0.004, rz=15)
    for i in range(3): [plate(b, 7.75 + 0.3 * i, 12.3, z + 0.011 * k, 0.13) for k in range(5 + 4 * i)]
    [b.lathe((8.85, 12.25, z + 0.05 * k), [(0.1, 0), (0.15, 0.06), (0.145, 0.06), (0.09, 0.006)], d['steel'], 20, caps=False) for k in range(4)]; [pan(b, 7.8 + 0.5 * i, 12.24, 0.235, 0.18, 0.2, lid=i % 2 == 0) for i in range(3)]
    b.bz(3.3, 4.75, 12.3, 12.57, 1.75, 1.78, d['steel'], 0.004); b.bz(7.5, 9.1, 12.3, 12.57, 1.75, 1.78, d['steel'], 0.004); b.bz(5.2, 7.2, 12.53, 12.56, 1.55, 1.6, d['dark'], 0.004)
    for i, (L, w) in enumerate(((0.3, 0.05), (0.26, 0.04), (0.22, 0.07), (0.32, 0.03), (0.2, 0.035))): x = 5.4 + 0.16 * i; b.box((x, 12.515, 1.5 - L / 2 + 0.05), (w, 0.004, L), d['chrome'], 0); b.box((x, 12.51, 1.62), (0.025, 0.02, 0.12), d['dark'], 0.004)
    P.put(b, 'kit:N'); g = Goods(P, 'cans'); g.row((3.35, 12.33, 1.781), 0, 1.35, (2, 5), random.Random(4), 1.15, 0.36, 0.05, 1); g.row((7.55, 12.33, 1.781), 0, 1.5, (2, 7), random.Random(6), 1.15, 0.36, 0.05, 1); g.done('kit:N')
    P.text('WASH YOUR HANDS. YES, YOU.', (6.2, 12.57, 2.02), 0.105, d['red'], 0, 'kit:N', extrude=0.004); door(P, R, 'N', 10.5, 1.1, 2.6, 'steel', d['green'], name='alley'); P.text('ALLEY', (10.5, 12.5, 2.85), 0.14, d['led_r'], 0, 'kit:N', extrude=0.01); P.snap('door', (10.5, 11.6, 0), 180, note='alley door')
    # dough island
    b = P.B('island'); steel_table(b, 5.8, 10.45, 3.0, 1.05); z = 0.92; b.box((5.35, 10.35, z + 0.02), (1.3, 0.8, 0.04), d['woodl'], 0.01); z2 = z + 0.04; rnd = random.Random(3)
    b.smooth_lathe((5.2, 10.3, z2), [(0.21, 0), (0.215, 0.012), (0.18, 0.02), (0.001, 0.014)], d['dough'], 28); b.lathe((5.2, 10.3, z2), [(0.17, 0.021), (0.12, 0.026), (0.0001, 0.026)], d['sauce'], 24, caps=False); [b.ball((5.68 + 0.13 * (k % 2), 10.15 + 0.14 * (k // 2), z2 + 0.045), 0.058, d['dough'], 14, 9, 0.8) for k in range(6)]; b.push((5.28, 10.62, z2 + 0.035), 12); b.cyl((0, 0, 0), 0.034, 0.36, d['woodl'], 16, 'x'); [b.cyl((s * 0.23, 0, 0), 0.014, 0.1, d['red'], 10, 'x') for s in (-1, 1)]; b.pop()
    for _ in range(70): a, q = rnd.uniform(0, 6.28), rnd.gauss(0.3, 0.12); b.box((5.25 + q * 1.3 * math.cos(a), 10.38 + q * 0.8 * math.sin(a), z2 + 0.002), (rnd.uniform(0.01, 0.05), rnd.uniform(0.01, 0.04), 0.003), d['flour'], 0, rz=rnd.uniform(0, 180)) if abs(q * 1.3 * math.cos(a) - 0.1) < 0.5 and abs(q * 0.8 * math.sin(a)) < 0.36 else None
    for i, (m, st_) in enumerate((('sauce', 0), ('cheese', 1), ('pep', 2), ('basil', 3), ('mustard', 4), ('red', 5))):   # topping tubs
        x, y = 6.35 + 0.26 * (i % 3), 10.62 - 0.32 * (i // 3); b.bz(x - 0.115, x + 0.115, y - 0.14, y + 0.14, z, z + 0.1, d['steel'], 0.01); b.bz(x - 0.1, x + 0.1, y - 0.125, y + 0.125, z + 0.095, z + 0.103, d[m], 0)
        for k in range(22 if i else 0): b.box((x + rnd.uniform(-0.085, 0.085), y + rnd.uniform(-0.11, 0.11), z + 0.108 + rnd.uniform(0, 0.02)), ((0.03, 0.01, 0.01), (0.012, 0.012, 0.012))[0] if i in (1, 3) else (0.026, 0.026, 0.008), d[m], 0, rz=rnd.uniform(0, 180))
    b.lathe((7.1, 10.55, z), [(0.09, 0), (0.12, 0.02), (0.14, 0.17)], d['paper'], 16); b.smooth_lathe((7.1, 10.55, z + 0.15), [(0.13, 0), (0.08, 0.05), (0.001, 0.07)], d['flour'], 16); b.box((4.52, 10.45, z + 0.13), (0.24, 0.26, 0.26), d['whiteP'], 0.02); b.cyl((4.52, 10.42, z + 0.27), 0.12, 0.012, d['steel'], 20); b.box((4.52, 10.315, z + 0.1), (0.12, 0.006, 0.05), d['led_g'], 0)
    for i in range(6): b.box((4.75 + 0.02 * (i % 2), 10.45, 0.245 + 0.075 * i), (0.6, 0.62, 0.065), d['plastic'], 0.01)
    for i in range(2): [b.box((6.0 + 0.55 * i, 10.45, 0.24 + 0.05 * k), (0.42, 0.42, 0.046), d['card'], 0.004, rz=(k * 31) % 5) for k in range(8)]
    P.put(b); P.snap('stand', (5.3, 9.55, 0), 180, note='dough'); P.snap('stand', (6.6, 11.35, 0), 0, note='island back'); P.snap('put', (5.35, 10.0, z2), 0, z2)
    b = P.B('mixer'); x, y = 3.2, 8.95                                          # floor dough mixer, work top and shelves by the pass
    b.bz(x - 0.34, x + 0.34, y - 0.35, y + 0.45, 0, 0.08, d['iron'], 0.02); b.bz(x - 0.16, x + 0.16, y - 0.35, y - 0.08, 0.08, 1.2, d['whiteP'], 0.05); b.bz(x - 0.19, x + 0.19, y - 0.38, y + 0.36, 1.12, 1.46, d['whiteP'], 0.07); b.cyl((x, y + 0.14, 1.07), 0.07, 0.12, d['steel'], 18); b.lathe((x, y + 0.14, 0.42), [(0.14, 0), (0.25, 0.08), (0.28, 0.42), (0.295, 0.43), (0.27, 0.42)], d['steel'], 28, caps=False); b.smooth_lathe((x, y + 0.14, 0.7), [(0.26, 0), (0.18, 0.07), (0.001, 0.09)], d['dough'], 22); b.pipe([(x, y + 0.14, 1.02), (x + 0.1, y + 0.14, 0.9), (x + 0.08, y + 0.14, 0.76), (x, y + 0.14, 0.72)], 0.016, d['steel'], 8); b.box((x - 0.197, y - 0.05, 1.3), (0.012, 0.16, 0.1), d['red'], 0.004); [b.cyl((x + 0.197, y - 0.12 + 0.1 * i, 1.32), 0.022, 0.014, d[m], 12, 'x') for i, m in enumerate(('green', 'red'))]; [b.bz(*sorted((x + q * 0.16, x + q * 0.31)), y + 0.08, y + 0.2, 0.6, 0.66, d['whiteP'], 0.01) for q in (-1, 1)]
    b.at((4.33, 8.75, 0), 180); steel_table(b, 0, 0, 1.0, 0.6); [b.box((-0.2 + 0.4 * i, 0, 0.92 + 0.045 * k + 0.02), (0.36, 0.4, 0.042), d['paper'] if k % 2 else d['whiteP'], 0.004, rz=(k * 29) % 6 - 3) for i in range(2) for k in range(7 - 2 * i)]; b.at(); b.bz(2.3, 4.9, 8.37, 8.65, 2.42, 2.45, d['steel'], 0.004); [b.box((xx, 8.5, 2.36), (0.02, 0.26, 0.12), d['steel'], 0) for xx in (2.5, 3.6, 4.7)]; [pan(b, 2.55 + 0.42 * i, 8.51, 2.45, 0.13, (0.1, 0.2, 0.14, 0.24, 0.1, 0.18)[i], d['steel'], lid=i % 2 == 1) for i in range(6)]; P.put(b); P.snap('stand', (3.2, 9.9, 0), 0, note='mixer')
    b = P.B('potrack'); zc = 2.45; [b.bar((4.5, y, zc), (7.1, y, zc), 0.014, d['chrome'], 8) for y in (10.15, 10.75)]; [b.bar((x, 10.15, zc), (x, 10.75, zc), 0.014, d['chrome'], 8) for x in (4.5, 5.8, 7.1)]; [b.bar((x, y, zc), (x, y, 3.4), 0.006, d['chrome'], 6) for x in (4.5, 7.1) for y in (10.15, 10.75)]
    for i in range(9): x, y = 4.65 + 0.29 * i, 10.15 if i % 2 else 10.75; b.bar((x, y, zc), (x, y, zc - 0.1), 0.004, d['chrome'], 5); m = d[('steel', 'brass', 'iron')[i % 3]]; b.box((x, y, zc - 0.22), (0.022, 0.012, 0.24), m, 0.003); r = (0.12, 0.09, 0.14)[i % 3]; b.push((x, y + 0.03, zc - 0.33 - r), R=rotx(math.pi / 2)); b.lathe((0, 0, 0), [(r * 0.8, 0), (r, 0.05), (r * 0.97, 0.05), (r * 0.78, 0.006), (0.0001, 0.005)], m, 22, caps=False); b.lathe((0, 0, 0), [(r * 0.8, 0), (0.0001, 0.0)], m, 22, caps=False); b.pop()
    P.put(b)
    # walk-in cold room door, sacks of flour, shelves, mop, notices
    door(P, R, 'W', 10.0, 1.2, 2.5, 'steel', d['steel'], name='coldroom', lim=80, out=0.034, back=False); b = P.B('cold'); b.bz(0.285, 0.3, 9.4, 10.6, 0, 2.5, plain('i_coldwall', 0x9fd4e8, 0.4), 0); P.put(b); P.text('COLD ROOM', (0.36, 10.0, 2.72), 0.14, d['blue'], 90, 'kit:W', extrude=0.006)
    b = P.B('sacks'); rnd = random.Random(9)
    for x, y, z, r in ((0.78, 11.25, 0, 80), (0.8, 11.9, 0, 96), (0.8, 11.55, 0.19, 88), (0.78, 11.55, 0.38, 84)): b.push((x, y, z + 0.1), r); b.smooth_lathe((0, 0, -0.1), [(0.2, 0), (0.3, 0.04), (0.33, 0.1), (0.3, 0.16), (0.18, 0.2)], d['paper'], 4 if False else 18); b.pop()
    Zs = wire_rack(b, 1.25, 8.95, 1.6, 0.45, 1.9, 4); P.put(b); g = Goods(P, 'dry'); [g.row((0.52, 8.55, zz + 0.006), 0, 1.5, f, rnd, 1.2, 0.42, 0.04, 2) if False else g.row((2.0, 8.92, zz + 0.006), 180, 1.5, f, rnd, 1.15, 0.42, 0.04, 2) for zz, f in zip(Zs, ((2, 6), (0, 4), (2, 5), (7, 0)))]; g.done()
    b = P.B('rackE'); b.at((11.76, 11.3, 0), -90); Zs = wire_rack(b, 0, 0, 1.5, 0.45, 2.0, 5); b.at(); mop_ = (9.2, 8.7, 0); P.put(b, 'kit:E'); g = Goods(P, 'dryE'); [g.row((11.34, 12.02, zz + 0.006), -90, 1.42, f, rnd, 1.15, 0.36, 0.04, 2) for zz, f in zip(Zs, ((2,), (2, 5), (0, 7), (4, 2), (2, 7)))]; g.done('kit:E')
    P.on('corkboard', R, 'E', 9.55, 1.75, 0.8, 0.56, frame=d['woodl']); P.on('calendar', R, 'E', 8.85, 1.75, 0.32, 0.42); P.on('grade', R, 'S', 4.3, 1.75, 0.34, 0.44, frame=d['dark']); P.on('banned', R, 'S', 3.4, 1.8, 0.42, 0.56); P.on('houserules', R, 'S', 9.0, 1.8, 0.4, 0.56); mop(P, (11.3, 8.9, 0), 20); b = P.B('kbins'); bin_(b, 9.35, 12.25, 0, 0.21, 0.68, d['greyp'], seed=2); bin_(b, 8.95, 8.75, 0, 0.2, 0.62, d['green'], seed=3); R.on(b, 'E', 10.35, 0.7); extinguisher(b) if False else None; b.at(); b.box((7.6, 11.35, 0.004), (0.3, 0.3, 0.008), d['steel'], 0); [b.box((7.6, 11.25 + 0.04 * i, 0.009), (0.26, 0.012, 0.004), d['dark'], 0) for i in range(6)]
    rnd = random.Random(12)
    for _ in range(60): b.box((rnd.uniform(4.2, 7.6), rnd.uniform(9.4, 11.4), 0.003), (rnd.uniform(0.01, 0.06), rnd.uniform(0.01, 0.05), 0.004), rnd.choice([d['flour']] * 5 + [d['basil'], d['sauce']]), 0, rz=rnd.uniform(0, 180))
    crate(b, 9.0, 9.7, 0, 0.56, 0.42, 0.28, d['wood'], (d['red'], d['basil'])); crate(b, 9.02, 9.7, 0.29, 0.56, 0.42, 0.28, d['wood'], (d['leaf2'], d['leaf'])); P.put(b); x = P.B('ext'); R.on(x, 'S', 9.25, 0.35); extinguisher(x); P.put(x, 'kit:S')
    # washroom
    pk = plain('i_wcwall', 0xf2b8b0, 0.6); W.wall('N', [(0, 1.3, tl, 0.012), (1.3, 3.0, pk, 0)], t=0.08); W.wall('W', [(0, 1.3, tl, 0.012), (1.3, 3.0, pk, 0)], t=0.06); W.wall('E', [(0, 1.3, tl, 0.012), (1.3, 3.0, pk, 0)], t=0.01); W.wall('S', [(0, 1.3, tl, 0.012), (1.3, 3.0, pk, 0)], holes=[(12.3, 13.2, 0, 2.55)], t=0.075, case=d['woodd'], switches=(12.12,))
    checker(P, 'wfloor', 11.94, 13.68, 8.28, 10.34, 0.15, d['whiteP'], d['dark'], d['greyp']); b = P.B('wceil'); b.bz(11.9, 13.7, 8.3, 10.4, 3.0, 3.04, d['whiteP'], 0); b.cyl((12.8, 9.35, 2.96), 0.16, 0.07, d['warm'], 24); P.put(b, 'wc:C'); P.light('POINT', (12.8, 9.35, 2.8), 40, 0xfff3e4, 0.12); toilet(P, (12.55, 10.27, 0), 0, 'wc:N')
    b = P.B('basin'); b.at((13.66, 9.2, 0), -90); b.box((0, -0.2, 0.84), (0.5, 0.4, 0.05), d['whiteP'], 0.015); b.lathe((0, -0.22, 0.72), [(0.05, 0), (0.15, 0.06), (0.17, 0.15)], d['whiteP'], 20, caps=False); b.lathe((0, -0.22, 0.868), [(0.165, 0), (0.0001, -0.004)], d['water'], 20, caps=False); b.cyl((0, -0.2, 0.38), 0.07, 0.76, d['whiteP'], 16); b.pipe([(0, -0.05, 0.86), (0, -0.05, 1.0), (0, -0.14, 1.03), (0, -0.16, 0.98)], 0.012, d['chrome'], 8); b.box((0, -0.012, 1.6), (0.5, 0.02, 0.7), d['woodd'], 0.006); b.box((0, -0.024, 1.6), (0.44, 0.006, 0.64), d['mirror'], 0); b.lathe((0.18, -0.1, 0.866), [(0.025, 0), (0.028, 0.08), (0.01, 0.1)], d['green'], 12); b.at((13.0, 10.24, 0.75), 0); b.cyl((0, -0.06, 0), 0.055, 0.1, d['paper'], 16, 'x'); b.box((0, -0.115, -0.07), (0.1, 0.003, 0.12), d['paper'], 0); b.at(); bin_(b, 13.4, 9.95, 0, 0.12, 0.3, seed=4); P.put(b); P.snap('stand', (12.82, 9.2, 0), 90, note='wc basin')


def build(org):
    P = Place('tony', org); dining(P); oven(P); counter(P); kitchen(P); return P
