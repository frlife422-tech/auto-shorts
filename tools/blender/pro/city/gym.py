"""Iron Block Gym: reception, cardio by the window, free weights with mirrors, turf lane, boxing corner, lockers."""
from .props import *

VIEWS = {'front': ((5.0, 1.9, 1.85), (4.6, 12.0, 1.45), 15, 16 / 9), 'weights': ((8.9, 12.3, 1.8), (1.2, 5.6, 1.1), 16, 16 / 9), 'desk': ((3.4, 6.3, 1.85), (7.9, 1.2, 1.2), 16, 16 / 9), 'duo': ((5.6, 3.2, 1.45), (5.05, 9.0, 1.5), 20, 9 / 16)}
DUO = [('brutus', 'Idle_Talking_Loop', 20, (4.55, 8.4, 0), 14, 'happy', (0, 0)), ('bix', 'Idle_Talking_Loop', 46, (6.1, 8.1, 0), -6, 'smug', (-0.3, 0.2))]
X0, X1, Y0, Y1, H = 0.32, 9.68, 0.32, 17.62, 3.8
PC = ('red', 'blue', 'yellow', 'green', 'greyp', 'blackrub')


def dumbbell(b, x, y, z, r, L, m, axis='y', rz=0.0):
    """Hex-head dumbbell, handle along `axis`."""
    d = mats(); b.push((x, y, z), rz + (0 if axis == 'y' else 90)); b.cyl((0, 0, r), 0.016, L, d['chrome'], 10, 'y')
    for s in (-1, 1): b.cyl((0, s * (L / 2 - r * 0.45), r), r, r * 0.95, d['blackrub'], 6, 'y'); b.cyl((0, s * (L / 2 + 0.002 - r * 0.45 + r * 0.475), r), r * 0.62, 0.006, d[m], 18, 'y')
    b.pop()


def plate_(b, x, y, z, r, m, t=0.05, axis='x'):
    d = mats(); b.cyl((x, y, z), r, t, d[m] if m != 'blackrub' else d['blackrub'], 28, axis); e = np.array([1.0, 0, 0] if axis == 'x' else [0, 1.0, 0])
    for s in (-1, 1): p = np.array([x, y, z]) + e * s * (t / 2 + 0.001); b.cyl(tuple(p), r * 0.72, 0.004, d['dark'], 24, axis); b.cyl(tuple(p + e * s * 0.004), r * 0.24, 0.008, d['chrome'], 16, axis)


def barbell(b, x, y, z, plates, L=2.1, axis='x'):
    """Olympic bar centred at (x, y, z) lying along x, plates = [(radius, colour)] from the inside out."""
    d = mats(); b.push((x, y, z), 0 if axis == 'x' else 90); b.cyl((0, 0, 0), 0.015, L, d['chrome'], 12, 'x')
    for s in (-1, 1):
        b.cyl((s * (L / 2 - 0.2), 0, 0), 0.025, 0.4, d['chrome'], 14, 'x'); q = L / 2 - 0.4
        for r, m in plates: q += 0.03; plate_(b, s * q, 0, 0, r, m); q += 0.03
        b.cyl((s * (q + 0.02), 0, 0), 0.04, 0.03, d['dark'], 14, 'x')
    b.pop()


def bench(P, loc, rz, incl=0, m='leather'):
    d = mats(); b = P.B('bench'); b.at(loc, rz); f = d['iron']; b.box((0, 0.0, 0.05), (0.09, 1.2, 0.07), f, 0.01); [b.box((0, y, 0.03), (0.55, 0.08, 0.06), f, 0.012) for y in (-0.55, 0.55)]; [b.box((0, y, 0.22), (0.08, 0.08, 0.34), f, 0.01) for y in (-0.35, 0.35)]
    b.box((0, -0.42, 0.44), (0.32, 0.42, 0.09), d[m], 0.03); b.push((0, -0.19, 0.44), R=rotx(math.radians(incl))); b.box((0, 0.45, 0), (0.32, 0.88, 0.09), d[m], 0.03); b.box((0, 0.45, -0.055), (0.2, 0.7, 0.03), f, 0.005); b.pop()
    if incl: b.bar((0, 0.35, 0.06), (0, 0.32, 0.6), 0.02, f, 8)
    P.put(b); P.snap('sit', tf(loc, rz)(0, -0.35, 0.485), rz, 0.485, note='bench')


def treadmill(P, loc, rz, on=True):
    d = mats(); b = P.B('tread'); b.at(loc, rz); w = 0.86; b.bz(-w / 2, w / 2, -0.95, 0.95, 0.06, 0.2, d['dark'], 0.02); b.bz(-0.28, 0.28, -0.93, 0.6, 0.2, 0.212, d['blackrub'], 0); [b.bz(s * 0.36 - 0.07, s * 0.36 + 0.07, -0.9, 0.7, 0.2, 0.225, d['greyp'], 0.006) for s in (-1, 1)]; b.box((0, 0.8, 0.27), (w, 0.34, 0.2), d['dark'], 0.05); b.cyl((0, -0.94, 0.14), 0.06, 0.6, d['steel'], 14, 'x')
    for i in range(12): b.box((0, -0.85 + 0.12 * i, 0.2125), (0.55, 0.004, 0.002), d['dark'], 0)
    for s in (-1, 1): b.bar((s * 0.4, 0.75, 0.3), (s * 0.4, 0.62, 1.3), 0.035, d['steel'], 12); b.pipe([(s * 0.4, 0.64, 1.12), (s * 0.4, 0.2, 1.02), (s * 0.4, 0.12, 0.98)], 0.024, d['blackrub'], 10); b.box((s * 0.36, 0.55, 1.22), (0.12, 0.14, 0.03), d['dark'], 0.01)
    b.push((0, 0.64, 1.42), R=rotx(math.radians(-22))); b.box((0, 0, 0), (0.78, 0.06, 0.44), d['dark'], 0.03); b.box((0, -0.034, -0.17), (0.1, 0.01, 0.04), d['red'], 0.004); [b.box((x, -0.034, -0.17), (0.05, 0.008, 0.03), d['yellow'], 0.003) for x in (-0.2, -0.13, 0.13, 0.2)]; b.pop(); b.bar((-0.2, 0.58, 1.18), (0.2, 0.58, 1.18), 0.02, d['chrome'], 10); bottle(b, 0.35, 0.55, 1.235, d['water'], 0.2, 0.032, d['blue'], d['blue']); P.put(b)
    t = math.radians(22); p = tf(loc, rz)(0, 0.64 - 0.034 * math.cos(t) + 0.035 * math.sin(t), 1.42 + 0.034 * math.sin(t) + 0.035 * math.cos(t)); P.pic('scr_tread', p, 0.56, 0.31, rz, None, 1.8 if on else 0, rough=0.2, rx=68); P.snap('stand', tf(loc, rz)(0, -0.1, 0.212), rz + 180, 0.212, note='treadmill')


def rack(P, loc, rz, load):
    """Power rack with a loaded bar on its hooks."""
    d = mats(); b = P.B('prack'); b.at(loc, rz); f = d['iron']; w, dp, h = 1.25, 1.2, 2.5
    for x in (-w / 2, w / 2):
        for y in (-dp / 2, dp / 2): b.box((x, y, h / 2), (0.075, 0.075, h), f, 0.006); [b.cyl((x, y - 0.0385, 0.3 + 0.1 * k), 0.012, 0.003, d['chrome'], 8, 'y') for k in range(21)]; b.box((x, y, 0.01), (0.16, 0.16, 0.02), f, 0)
        for z in (0.06, h - 0.04): b.box((x, 0, z), (0.075, dp, 0.075), f, 0.006)
        b.box((x, 0, 0.75), (0.05, dp - 0.06, 0.05), d['yellow'], 0.006); [b.cyl((x + math.copysign(0.13, x), dp / 2, z), 0.022, 0.2, d['chrome'], 12, 'x') for z in (0.5, 1.0, 1.5)]
        for z, r, m in ((0.5, 0.22, 'blackrub'), (1.0, 0.2, 'blue'), (1.5, 0.16, 'yellow')): plate_(b, x + math.copysign(0.1, x), dp / 2, z, r, m); plate_(b, x + math.copysign(0.16, x), dp / 2, z, r, m)
        b.box((x, -dp / 2 - 0.075, 1.42), (0.06, 0.09, 0.05), d['yellow'], 0.006); b.box((x, -dp / 2 - 0.12, 1.47), (0.06, 0.015, 0.12), d['yellow'], 0.004)
    for y in (-dp / 2, dp / 2): b.box((0, y, h - 0.04), (w, 0.075, 0.075), f, 0.006)
    b.box((0, dp / 2, 0.06), (w, 0.075, 0.075), f, 0.006); b.cyl((0, -dp / 2, h - 0.12), 0.018, w, d['chrome'], 12, 'x'); b.box((0, 0, 0.012), (2.3, 1.7, 0.024), d['rubber'], 0.006); P.put(b); q = P.B('rackbar'); barbell(q, 0, 0, 0, load); P.put(q, None, tf(loc, rz)(0, -dp / 2 - 0.075, 1.46), rz)['movable'] = 1; P.snap('stand', tf(loc, rz)(0, -dp / 2 - 0.55, 0), rz + 180, note='rack'); P.snap('grab', tf(loc, rz)(0, -dp / 2 - 0.075, 1.46), rz, 1.46, note='bar')


def shellroom(P):
    d = mats(); R = P.room('gym', X0, X1, Y0, Y1, H); g = plain('i_graph', 0x4d535e, 0.75, bump=0.25, bscale=30); g2 = plain('i_graph2', 0x79828f, 0.75, bump=0.25, bscale=30); yl = d['yellow']; dk = pbr('i_dbrick', 'painted_brick', 0.6, tint=0x56657c, grey=True, nrm=1.2, dirt=0.1)
    L = [(0, 1.2, g, 0), (1.2, 1.32, yl, 0.008), (1.32, H, g2, 0)]; R.wall('W', L, base=d['blackrub'], sockets=(1.6, 13.9)); R.wall('E', [(0, 1.2, g, 0), (1.2, 1.32, yl, 0.008), (1.32, H, dk, 0)], base=d['blackrub'], sockets=(2.2, 9.0)); R.wall('N', L, holes=[(7.65, 8.75, 0, 2.6)], base=d['blackrub'], t=0.08, case=d['iron'], switches=(7.35,)); b = P.B('ribs'); b.bz(X0, X1, 0.3, 0.33, 3.26, H, g2, 0); P.put(b)
    f = P.B('floor'); f.bz(X0, X1, Y0, 5.0, -0.05, 0, pbr('i_gymoak', 'laminate_floor_02', 0.45, tint=0xbfb09a, grey=True, dirt=0.12, dirt_h=0, rough=0.9), 0); f.bz(X0, X1, 5.0, Y1 + 0.1, -0.05, 0, d['rubber'], 0); f.bz(X0, X1, 4.97, 5.03, -0.05, 0.004, yl, 0); tf_ = plain('i_turf', 0x1f74c4, 0.95, bump=1.0, bscale=260, vary=0.12); f.bz(6.0, 7.5, 5.6, 15.4, 0, 0.012, tf_, 0); [f.bz(x - 0.025, x + 0.025, 5.6, 15.4, 0.012, 0.0135, d['whiteP'], 0) for x in (6.06, 7.44)]
    for i in range(10): f.bz(6.1, 6.3 if i % 5 else 6.6, 5.75 + i, 5.79 + i, 0.012, 0.0135, d['whiteP'], 0)
    P.put(f); [P.text(str(5 * i), (6.8, 5.95 + 5 * i * 0.4 * 1.0 + 0.25, 0.0145), 0.34, d['whiteP'], 180, rx=0, extrude=0.0005) for i in (0, 1, 2, 3, 4)]
    c = P.B('ceil'); ck = plain('i_ceilk', 0x3a3e46, 0.9, bump=0.2); c.bz(0.3, 9.7, 0.3, 17.7, H, H + 0.04, ck, 0); [c.bz(X0, X1, y - 0.06, y + 0.06, H - 0.2, H, d['iron'], 0.006) for y in np.arange(2.5, 17.4, 2.5)]
    c.cyl((8.6, 9.0, 3.32), 0.24, 16.6, d['steel'], 26, 'y'); [c.lathe((8.6, y, 3.32), [(0.25, -0.02), (0.25, 0.02)], d['chrome'], 26, R=rotx(math.pi / 2)) for y in np.arange(1.4, 17, 1.3)]; [c.box((8.33, y, 3.28), (0.04, 0.5, 0.18), d['chrome'], 0.004) for y in (3.2, 7.2, 11.2, 15.2)]; [c.bar((8.6, y, 3.5), (8.6, y, H), 0.01, d['chrome'], 6) for y in np.arange(2, 17, 2.6)]
    [c.pipe([(x, 0.4, 3.66), (x, 17.5, 3.66)], r, d[m], 10) for x, r, m in ((0.7, 0.035, 'red'), (0.85, 0.02, 'steel'), (0.95, 0.02, 'steel'))]; ceiling_bits(c, [(2.5, 4.0), (6.5, 4.0), (2.5, 9), (6.5, 9), (2.5, 14), (6.5, 14)], H)
    s3 = math.sqrt(3) / 2; a = 1.05                                             # hexagon light grid
    seg = set()
    for i in range(-1, 6):
        for j in range(0, 9):
            cx, cy = 0.9 + 1.5 * a * i, 4.9 + 2 * s3 * a * (j + 0.5 * (i % 2))
            if not (1.0 < cx < 7.4 and 5.6 < cy < 16.0): continue
            V = [(round(cx + a * math.cos(k * math.pi / 3), 2), round(cy + a * math.sin(k * math.pi / 3), 2)) for k in range(6)]; seg |= {tuple(sorted((V[k], V[(k + 1) % 6]))) for k in range(6)}
    for u, v in seg: c.bar((*u, 3.45), (*v, 3.45), 0.022, d['tube'], 6); c.bar((*u, 3.475), (*v, 3.475), 0.03, d['iron'], 6)
    for x, y in ((1.4, 7), (6.8, 7), (1.4, 12), (6.8, 12), (4, 15)): c.bar((x, y, 3.48), (x, y, H), 0.004, d['chrome'], 5)
    for y in (2.0, 3.9): c.box((4.6, y, 3.4), (6.6, 0.08, 0.06), d['iron'], 0.006); c.box((4.6, y, 3.368), (6.5, 0.05, 0.01), d['tube'], 0)
    P.put(c, 'gym:C'); [P.light('AREA', (x, y, 3.42), w, col, 1.8, aim=(x, y, 0)) for x, y, w, col in ((2.4, 7.0, 290, 0xf4f9ff), (5.6, 7.6, 290, 0xf4f9ff), (2.4, 11.5, 290, 0xf4f9ff), (5.6, 11.8, 290, 0xf4f9ff), (3.6, 15.2, 280, 0xf4f9ff), (2.6, 3.0, 200, 0xffffff), (7.2, 3.0, 200, 0xffffff))]
    l = P.B('led'); l.bz(0.33, 0.35, 5.2, 17.5, 3.02, 3.05, d['led_y'], 0); l.bz(9.65, 9.67, 5.2, 17.5, 3.02, 3.05, d['led_b'], 0); l.bz(0.5, 9.5, 17.58, 17.6, 3.02, 3.05, d['led_b'], 0); P.put(l); [P.light('AREA', p, 22, c_, 1.5, aim=q) for p, c_, q in (((9.4, 9.0, 3.0), 0x4aa8ff, (7.5, 9, 0)), ((9.4, 14.0, 3.0), 0x4aa8ff, (7.5, 14, 0)), ((0.6, 9.0, 3.0), 0xffc21a, (3, 9, 0)), ((0.6, 14.0, 3.0), 0xffc21a, (3, 14, 0)))]
    e = P.B('entry'); w = 1.25; k = d['iron']; [e.bz(a_, c_, -0.03, 0.03, u, v, k, 0.006) for a_, c_, u, v in ((0, 0.12, 0.02, 2.36), (w - 0.12, w, 0.02, 2.36), (0.12, w - 0.12, 0.02, 0.3), (0.12, w - 0.12, 2.24, 2.36))]; e.quad([(0.12, 0, 0.3), (w - 0.12, 0, 0.3), (w - 0.12, 0, 2.24), (0.12, 0, 2.24)], d['glassc']); [e.bar((w - 0.2, s * 0.07, 0.9), (w - 0.2, s * 0.07, 1.5), 0.016, d['chrome'], 10) for s in (-1, 1)]; P.joint(e, (4.375, 1.05, 0), 0, 'rot', 92, 0, name='entry'); P.text('PUSH (HARD)', (5.0, 1.09, 1.6), 0.1, d['yellow'], 180, extrude=0.002); P.snap('door', (5.0, 2.0, 0), 0, note='entry inside'); P.snap('door', (5.0, -0.5, 0), 180, note='entry outside')
    door(P, R, 'N', 8.2, 1.1, 2.6, 'steel', d['yellow'], name='back'); P.text('EXIT', (8.2, 17.56, 2.82), 0.16, d['led_g'], 0, 'gym:N', extrude=0.01)
    return R


def build(org):
    P = Place('gym', org); d = mats(); R = shellroom(P); rnd = random.Random(7)
    [treadmill(P, (x, 2.3, 0), 180, i != 2) for i, x in enumerate((0.95, 2.05, 3.15))]
    # reception
    b = P.B('desk'); b.bz(6.2, 9.0, 2.5, 3.2, 0.08, 1.02, d['iron'], 0.012); b.bz(6.24, 8.96, 2.56, 3.14, 0, 0.08, d['dark'], 0); b.bz(6.12, 9.08, 2.42, 3.28, 1.02, 1.08, d['woodl'], 0.012); b.bz(6.19, 9.01, 3.2, 3.215, 0.12, 0.16, d['led_y'], 0); [b.box((6.5 + 0.35 * i, 3.21, 0.6), (0.31, 0.025, 0.7), d['plank'], 0.006) for i in range(7)]; z = 1.08; screen(P, b, (6.75, 2.86, z), 180, 'scr_signin', 0.44, 0.275); screen(P, b, (7.9, 2.95, z), 0, 'scr_music', 0.48, 0.27)
    b.box((7.9, 2.68, z + 0.01), (0.42, 0.14, 0.018), d['dark'], 0.004); [b.box((7.72 + 0.03 * i, 2.64 + 0.03 * j, z + 0.021), (0.024, 0.024, 0.008), d['greyp'], 0) for i in range(13) for j in range(4)]; b.box((7.3, 2.95, z + 0.05), (0.22, 0.16, 0.1), d['card'], 0.004); papers(b, 7.3, 2.65, z, 8, rnd); mug(b, 7.55, 3.05, z, d['yellow'], a=1); b.lathe((8.75, 3.0, z), [(0.09, 0), (0.11, 0.02), (0.11, 0.2), (0.08, 0.23)], d['glassc'], 20, caps=False); [b.box((8.75 + 0.05 * math.cos(k * 2.2), 3.0 + 0.05 * math.sin(k * 2.2), z + 0.02 + 0.013 * k), (0.1, 0.035, 0.018), d[('red', 'yellow', 'blue')[k % 3]], 0.004, rz=k * 63) for k in range(13)]
    for i in range(9): b.push((8.3 + 0.0 * i, 3.02 - 0.05 * 0, z + 0.03 + 0.032 * (i // 3)), 0); b.cyl(((i % 3) * 0.085 - 0.085, 0, 0.012), 0.035, 0.3, d[('whiteP', 'blue', 'yellow')[i % 3]], 12, 'y'); b.pop()
    P.put(b); P.text('IRON BLOCK', (7.6, 3.232, 0.62), 0.3, d['yellow'], 180, extrude=0.012); stool(P, (7.7, 2.0, 0), 0.72); P.snap('stand', (6.9, 1.9, 0), 180, note='behind desk'); P.snap('stand', (6.75, 4.0, 0), 0, note='sign in'); P.snap('put', (7.3, 3.1, z), 180, z); drinks_fridge(P, (9.64, 4.3, 0), -90, 0.8, 2.0, fams=(5, 7), rnd=random.Random(5), head='FUEL', hc='yellow', wall='gym:E')
    s = P.B('merch'); s.at((9.64, 2.2, 0), -90)                                # shelves behind reception: protein tubs, shirts
    for zz in (1.35, 1.8, 2.25): s.bz(-1.0, 1.0, -0.32, 0, zz - 0.03, zz, d['woodl'], 0.006); [s.box((x, -0.15, zz - 0.07), (0.03, 0.26, 0.08), d['iron'], 0) for x in (-0.8, 0.8)]
    for zz in (1.35, 1.8):
        for i in range(7):
            x = -0.84 + 0.28 * i; m = PC[(i + int(zz * 10)) % 4]
            s.lathe((x, -0.16, zz), [(0.095, 0), (0.1, 0.012), (0.1, 0.22), (0.085, 0.25)], d['dark'], 20); s.lathe((x, -0.16, zz), [(0.1015, 0.05), (0.1015, 0.17)], d[m], 20, caps=False); s.cyl((x, -0.16, zz + 0.275), 0.095, 0.05, d[m], 20)
    [s.box((-0.7 + 0.36 * (i % 5), -0.16, 2.25 + 0.022 + 0.04 * (i // 5)), (0.3, 0.26, 0.036), d[PC[i % 4]], 0.01) for i in range(15)]; P.put(s, 'gym:E')
    # weights along the mirrors
    b = P.B('dbrack'); y0, y1 = 6.4, 11.6; [b.box((0.62, y, 0.55), (0.6, 0.07, 0.07), d['iron'], 0.008) or b.box((0.5, y, 0.5), (0.07, 0.07, 1.0), d['iron'], 0.008) for y in (y0, (y0 + y1) / 2, y1)]; k = 0
    for lv, (zz, xx) in enumerate(((0.32, 0.86), (0.66, 0.7), (0.98, 0.56))):
        b.push((xx, (y0 + y1) / 2, zz), R=roty(0.22)); [b.box((q, 0, 0), (0.05, y1 - y0, 0.03), d['iron'], 0.006) for q in (-0.12, 0.12)]; b.pop(); y = y0 + 0.16; r = 0.085 - 0.018 * lv
        while y < y1 - 0.12: dumbbell(b, xx, y, zz + 0.015, r, 0.36 - 0.05 * lv, PC[k % 4], 'x'); y += 2 * r + 0.045; k += 1
    P.put(b, 'gym:W'); P.snap('grab', (1.25, 8.0, 0.75), 90, 0.75, note='dumbbell'); P.snap('grab', (1.25, 10.0, 0.75), 90, 0.75, note='dumbbell')
    m_ = P.B('mirrors'); [(m_.box((0.335, y, 2.0), (0.03, 1.27, 1.6), d['chrome'], 0.004), m_.box((0.352, y, 2.0), (0.006, 1.23, 1.56), d['mirror'], 0)) for y in np.arange(6.5, 11.8, 1.3)]; P.put(m_, 'gym:W')
    bench(P, (2.35, 7.2, 0), 90, 0); bench(P, (2.35, 9.0, 0), 90, 32); bench(P, (2.35, 10.8, 0), 90, 0, 'leather2')
    b = P.B('loose'); dumbbell(b, 1.75, 7.75, 0, 0.09, 0.36, 'red', rz=20); dumbbell(b, 3.05, 7.7, 0, 0.09, 0.36, 'red', rz=-35); dumbbell(b, 3.1, 10.25, 0, 0.075, 0.32, 'blue', rz=60); P.put(b)
    # E side: racks, cable station, plate tree
    rack(P, (8.55, 6.35, 0), -90, [(0.225, 'red'), (0.225, 'blue'), (0.2, 'yellow')]); rack(P, (8.55, 8.95, 0), -90, [(0.225, 'blackrub'), (0.225, 'blackrub')])
    b = P.B('cable'); x = 9.2; f = d['iron']                                    # cable crossover on the wall
    for y in (10.9, 13.1):
        [b.box((x + s_ * 0.17, y, 1.25), (0.06, 0.3, 2.5), f, 0.006) for s_ in (-1, 1)]; b.box((x, y, 2.47), (0.46, 0.34, 0.08), f, 0.01); b.box((x, y, 0.03), (0.6, 0.6, 0.06), f, 0.01); [b.bar((x + s_ * 0.07, y, 0.06), (x + s_ * 0.07, y, 2.44), 0.012, d['chrome'], 8) for s_ in (-1, 1)]
        for i in range(15): b.box((x, y, 0.13 + 0.06 * i), (0.25, 0.2, 0.052), d['blackrub'], 0.004); b.box((x - 0.127, y, 0.13 + 0.06 * i), (0.003, 0.06, 0.02), d['whiteP'], 0)
        b.cyl((x - 0.16, y, 0.43), 0.012, 0.1, d['red'], 8, 'x'); b.bar((x, y, 1.0), (x, y, 2.4), 0.004, d['dark'], 5); b.cyl((x, y, 2.36), 0.06, 0.03, d['yellow'], 18, 'y'); b.cyl((x - 0.24, y, 1.7), 0.05, 0.03, d['yellow'], 18, 'y'); b.pipe([(x - 0.24, y, 1.66), (x - 0.27, y, 1.42)], 0.004, d['dark'], 5); b.tri([(x - 0.27, y - 0.09, 1.28), (x - 0.27, y + 0.09, 1.28), (x - 0.27, y, 1.42)], d['iron']); b.bar((x - 0.27, y - 0.09, 1.28), (x - 0.27, y + 0.09, 1.28), 0.016, d['blackrub'], 10)
    b.box((x, 12.0, 2.47), (0.1, 2.2, 0.08), f, 0.01); b.bar((x - 0.2, 11.2, 2.4), (x - 0.2, 12.8, 2.4), 0.018, d['chrome'], 10); P.put(b, 'gym:E'); P.snap('stand', (8.4, 12.0, 0), 90, note='cables')
    t = P.B('tree'); tx, ty = 5.3, 12.6; t.box((tx, ty, 0.03), (0.6, 0.5, 0.06), d['iron'], 0.012); t.push((tx, ty, 0), 0); [t.bar((s_ * 0.22, 0, 0.05), (0, 0, 1.25), 0.03, d['iron'], 8) for s_ in (-1, 1)]
    for z_, xs, r, m in ((0.32, 0.24, 0.225, 'blackrub'), (0.72, 0.17, 0.19, 'blue'), (1.08, 0.1, 0.14, 'yellow')):
        for s_ in (-1, 1): t.cyl((s_ * (xs + 0.0), 0, z_), 0.022, 0.3, d['chrome'], 12, 'y'); [plate_(t, s_ * xs, e * (0.07 + 0.055 * k), z_, r * (1 - 0.0 * k), m, 0.05, 'y') for e in (-1, 1) for k in range(1 if r < 0.15 else 2)] if False else [plate_(t, s_ * (xs + (0.02 if r > 0.2 else 0)), e * 0.09, z_, r * 0.98, m, 0.05, 'y') for e in (-1, 1)]
    t.pop(); P.put(t)
    # turf: sled, tyre, kettlebells, ropes, boxes
    b = P.B('sled'); b.at((6.75, 9.6, 0.0135)); [b.box((s_ * 0.3, 0, 0.04), (0.08, 1.1, 0.06), d['iron'], 0.012) for s_ in (-1, 1)]; [b.box((0, y, 0.09), (0.68, 0.09, 0.05), d['yellow'], 0.008) for y in (-0.35, 0, 0.35)]; [b.bar((s_ * 0.3, 0.42, 0.06), (s_ * 0.3, 0.52, 1.05), 0.026, d['iron'], 10) for s_ in (-1, 1)]; b.bar((0, 0, 0.1), (0, 0, 0.62), 0.024, d['chrome'], 12); [plate_(b, 0, 0, 0, 0.001, 'red') if False else b.cyl((0, 0, 0.145 + 0.055 * k), 0.225 - 0.0 * k, 0.05, d[('red', 'blue', 'blackrub', 'yellow')[k]], 28) for k in range(4)]; P.put(b)['movable'] = 1; P.snap('stand', (6.75, 10.75, 0), 0, note='sled push')
    P.mdl('old_tyre', (6.75, 13.9, 0.0135), 0, 1.6)
    for i in range(6):
        b = P.B('kettle'); r = 0.085 + 0.012 * i; b.smooth_lathe((0, 0, 0), [(r * 0.6, 0), (r * 0.95, r * 0.35), (r, r * 0.9), (r * 0.75, r * 1.55), (r * 0.3, r * 1.85)], d[PC[i % 4]], 18); b.pipe([(-r * 0.55, 0, r * 1.55), (-r * 0.62, 0, r * 2.35), (-r * 0.3, 0, r * 2.75), (r * 0.3, 0, r * 2.75), (r * 0.62, 0, r * 2.35), (r * 0.55, 0, r * 1.55)], 0.017, d['iron'], 10); P.put(b, None, (0.75, 12.4 + 0.34 * i, 0))['movable'] = 1
    b = P.B('plyo')
    for x, y, w, h, a in ((5.05, 14.3, 0.75, 0.6, 8), (4.2, 14.55, 0.6, 0.45, -12), (5.03, 14.32, 0.5, 0.0, 8)):
        if h: b.push((x, y, 0), a); b.bz(-w / 2, w / 2, -w / 2, w / 2, 0, h, d['woodl'], 0.012); [b.cyl((s_ * w * 0.18, -w / 2 - 0.002, h * 0.7), 0.035, 0.008, d['dark'], 14, 'y') for s_ in (-1, 1)]; b.pop()
    P.put(b); P.text('24"', (5.0, 13.92, 0.26), 0.17, d['dark'], 8, extrude=0.001); P.snap('sit', (4.2, 14.5, 0.45), 0, 0.45, note='box')
    b = P.B('ropes'); [b.pipe([(9.3 - 0.05 * k, 14.6 + s_ * 0.12 + 0.12 * math.sin(k * 0.9 + s_), 0.03) for k in range(0, 34)], 0.022, d['blackrub'], 7) for s_ in (-1, 1)]; [b.cyl((7.62, 14.6 + s_ * 0.12 + 0.12 * math.sin(33 * 0.9 + s_), 0.03), 0.028, 0.16, d['red'], 10, 'x') for s_ in (-1, 1)]; b.box((9.4, 14.6, 0.06), (0.2, 0.4, 0.12), d['iron'], 0.01); P.put(b)
    # boxing corner: bag, speed ball, gloves
    b = P.B('bag'); b.bar((0, 0, 1.55), (0, 0, 2.45), 0.008, d['chrome'], 6); b.smooth_lathe((0, 0, 0), [(0.001, 0), (0.15, 0.02), (0.19, 0.1), (0.19, 1.3), (0.17, 1.38), (0.001, 1.4)], d['leather'], 24); [b.lathe((0, 0, z_), [(0.193, 0), (0.193, 0.06)], d['dark'], 24, caps=False) for z_ in (0.2, 1.15)]; [b.bar((0.16 * math.cos(a), 0.16 * math.sin(a), 1.37), (0, 0, 1.62), 0.006, d['chrome'], 6) for a in (0, 1.57, 3.14, 4.71)]; o = P.joint(b, (1.9, 15.4, 0.75), 0, 'rot', 20, 0, None, 'x', 'bag'); b = P.B('bagmount'); b.bar((1.9, 15.4, 3.2), (1.9, 15.4, H), 0.012, d['chrome'], 8); P.put(b); P.snap('stand', (1.9, 14.7, 0), 180, note='bag'); P.text('TONY OWES BRUTUS', (0.35, 15.4, 2.55), 0.16, d['yellow'], 90, 'gym:W', extrude=0.004) if False else None
    # lockers and bench at the back
    b = P.B('lockers'); n = 9; x0 = 0.42; w = 0.42; b.bz(x0, x0 + n * w, 17.12, 17.6, 0, 0.1, d['dark'], 0); b.bz(x0, x0 + n * w, 17.55, 17.6, 0.1, 2.0, d['dark'], 0); [b.bz(x0 + i * w - 0.01, x0 + i * w + 0.01, 17.12, 17.6, 0.1, 2.0, d['blue'], 0) for i in range(n + 1)]; b.bz(x0 - 0.01, x0 + n * w + 0.01, 17.1, 17.6, 2.0, 2.04, d['blue'], 0.006); [b.box((x0 + 0.5 + i * 0.95, 17.33, 2.04 + h_ / 2), (0.55, 0.34, h_), d[m], 0.03) for i, (h_, m) in enumerate(((0.26, 'red'), (0.2, 'card'), (0.3, 'dark')))]; P.put(b, 'gym:N')
    for i in range(n):
        q = P.B('ldoor'); q.bz(0.006, w - 0.006, -0.02, 0, 0.11, 1.99, d['blue'] if i % 3 else d['yellow'], 0.004); [q.box((w / 2, -0.022, 1.72 + 0.04 * k), (0.2, 0.006, 0.012), d['dark'], 0) for k in range(4)]; q.box((w - 0.06, -0.03, 1.1), (0.03, 0.02, 0.1), d['chrome'], 0.004); i % 2 and q.box((w - 0.06, -0.045, 1.02), (0.035, 0.018, 0.045), d['brass'], 0.004); q.box((w * 0.4, -0.022, 1.5), (0.09, 0.004, 0.05), d['whiteP'], 0); P.joint(q, (x0 + i * w, 17.12, 0), 0, 'rot', -100, -62 if i == 4 else 0, 'gym:N', name=f'locker_{i}')
    b = P.B('lbench'); b.box((2.3, 16.2, 0.46), (2.6, 0.36, 0.06), d['woodl'], 0.012); [b.box((x, 16.2, 0.22), (0.07, 0.3, 0.44), d['iron'], 0.008) for x in (1.3, 3.3)]; b.push((1.5, 16.2, 0.49), 14); b.box((0, 0, 0.13), (0.55, 0.26, 0.26), d['red'], 0.07); b.pipe([(-0.15, 0, 0.24), (-0.1, 0, 0.36), (0.1, 0, 0.36), (0.15, 0, 0.24)], 0.014, d['dark'], 8); b.pop(); b.box((2.3, 16.2, 0.51), (0.4, 0.3, 0.035), d['whiteP'], 0.012, rz=20); [b.box((2.95 + 0.14 * s_, 16.0, 0.06), (0.11, 0.3, 0.11), d['whiteP'], 0.03, rz=8 * s_) for s_ in (-1, 1)]; P.put(b); [P.snap('sit', (x, 16.12, 0.49), 0, 0.49, note='locker bench') for x in (2.75, 1.05)]
    # walls: posters, board, screens, timer, clock
    for img, side, c, z_, w_, h_, fr in (('gym_lift', 'E', 9.95, 2.2, 0.75, 1.06, 'yellow'), ('gym_member', 'E', 15.6, 2.0, 0.75, 1.06, 'yellow'), ('gym_rules', 'W', 13.1, 2.15, 0.78, 1.1, 'yellow'), ('gym_week', 'N', 5.9, 2.15, 1.6, 1.12, 'iron'), ('photo_record', 'W', 5.35, 2.1, 0.8, 0.6, 'yellow'), ('gym_lift', 'W', 4.35, 2.2, 0.7, 0.99, 'iron'), ('promo2', 'E', 16.6, 2.05, 0.7, 0.98, 'iron')): P.on(img, R, side, c, z_, w_, h_, frame=d[fr])
    [(P.on(m, R, 'W', y, 2.6, 0.96, 0.54, 0.1, glow_=1.6, rough=0.2, frame=d['dark'])) for m, y in (('tv_match', 1.4), ('tv_weather', 2.7))]; P.text('LIFT HEAVY. BE NICE.', (9.655, 7.65, 2.55), 0.36, d['yellow'], -90, 'gym:E', extrude=0.02); P.text('NO PAIN, NO PIZZA', (2.3, 17.58, 2.7), 0.3, d['led_y'], 0, 'gym:N', extrude=0.02)
    b = P.B('timer'); R.on(b, 'N', 5.9, 3.18); b.box((0, -0.04, 0), (0.95, 0.08, 0.3), d['dark'], 0.01); P.put(b, 'gym:N'); P.text('07:42', (5.9, 17.53, 3.18), 0.25, d['led_r'], 0, 'gym:N', extrude=0.004)
    # everyday clutter
    b = P.B('bits'); bin_(b, 9.35, 3.5, 0, 0.18, 0.6, d['iron'], seed=5); b.box((9.4, 15.9, 0.6), (0.36, 0.36, 1.2), d['whiteP'], 0.03); b.lathe((9.4, 15.9, 1.2), [(0.12, 0), (0.15, 0.04), (0.15, 0.32), (0.13, 0.36)], d['water'], 20); [b.box((9.2, 15.82 + 0.14 * k, 0.95), (0.04, 0.04, 0.05), d[m], 0.006) for k, m in enumerate(('blue', 'red'))]
    b.box((3.75, 12.9, 0.05), (0.5, 0.5, 0.1), d['iron'], 0.02); b.bar((3.75, 13.1, 0.1), (3.75, 13.1, 1.35), 0.03, d['iron'], 10); b.box((3.75, 13.08, 1.4), (0.5, 0.06, 0.12), d['whiteP'], 0.01); b.box((3.8, 13.04, 1.4), (0.03, 0.02, 0.15), d['red'], 0.004); b.lathe((3.6, 5.9, 0), [(0.2, 0), (0.2, 0.02), (0.05, 0.05), (0.05, 0.75), (0.2, 0.8), (0.22, 0.9)], d['iron'], 20); b.lathe((3.6, 5.9, 0), [(0.19, 0.86), (0.0001, 0.88)], d['flour'], 18, caps=False)
    [b.cyl((5.1 + 0.15 * i, 16.9, 0.32), 0.07, 0.62, d[PC[i]], 14) for i in range(4)]; b.ball((6.1, 16.9, 0.33), 0.33, d['blue'], 26, 16); b.ball((6.72, 17.05, 0.27), 0.27, d['red'], 24, 14); pot(b, 0.75, 3.9, 0, 1.4, 'snake', 3, d['yellow']); pot(b, 9.25, 0.75, 0, 1.4, 'palm', 5, d['yellow']); [b.box((x, y, 0.505 if x < 3 else 0.02), (0.55, 0.28, 0.02), d[m], 0.006, rz=a) for x, y, m, a in ((3.4, 9.6, 'whiteP', 30),)]; bottle(b, 3.25, 6.6, 0, d['water'], 0.24, 0.035, d['red'], d['red']); bottle(b, 2.9, 9.75, 0, d['water'], 0.24, 0.035, d['green'], d['green'])
    for _ in range(40): x, y = rnd.gauss(3.6, 0.35), rnd.gauss(6.2, 0.35); b.box((x, y, 0.002), (rnd.uniform(0.01, 0.05), rnd.uniform(0.01, 0.04), 0.003), d['flour'], 0, rz=rnd.uniform(0, 180))
    P.put(b); x = P.B('ext'); R.on(x, 'E', 0.0 + 5.15, 0.35); extinguisher(x); P.put(x, 'gym:E'); return P
