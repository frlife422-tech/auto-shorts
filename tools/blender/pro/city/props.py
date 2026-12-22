"""Working furniture for the interiors: fridges, stoves, registers, sinks, shelves, screens. Everything is drawn facing -y with its
back edge on the local origin (x centred), then turned by rz. Doors, drawers and lids are joints."""
from .kit import *
from .inside import *
from . import inside as IN


def tf(loc, rz):
    a = math.radians(rz); c, s = math.cos(a), math.sin(a)
    return lambda x, y, z=0.0: (loc[0] + x * c - y * s, loc[1] + x * s + y * c, loc[2] + z)


def screen(P, b, loc, rz, img, w=0.42, h=0.27, z=0.0, stand=True, glow_=1.6, tilt=8, wall=None):
    """Monitor / tablet standing on a surface."""
    d = mats(); b.push(loc, rz)
    if stand: b.box((0, -0.02, z + 0.012), (w * 0.45, 0.16, 0.024), d['dark'], 0.008); b.box((0, 0.03, z + 0.12), (0.05, 0.03, 0.22), d['dark'], 0.006)
    b.push((0, 0, z + 0.16 + h / 2), R=rotx(math.radians(-tilt))); b.box((0, 0, 0), (w + 0.03, 0.028, h + 0.03), d['dark'], 0.008); b.pop(); b.pop()
    t = math.radians(tilt); p = tf(loc, rz)(0, -0.0165 * math.cos(t), z + 0.16 + h / 2 + 0.0165 * math.sin(t)); return P.pic(img, p, w, h, rz, wall, glow_, rough=0.2, rx=90 - tilt)


def register(P, loc, rz):
    """Till: drawer that slides, customer screen, card reader on a coiled cord, receipt printer with a hanging receipt."""
    d = mats(); b = P.B('till'); b.at(loc, rz); b.box((0, -0.22, 0.055), (0.44, 0.42, 0.11), d['dark'], 0.01); b.box((0, -0.2, 0.125), (0.3, 0.26, 0.03), d['greyp'], 0.008)
    for i in range(4):
        for j in range(3): b.box((-0.09 + 0.06 * i, -0.28 + 0.05 * j, 0.145), (0.045, 0.036, 0.014), d['whiteP'] if (i, j) != (3, 0) else d['green'], 0.004)
    b.box((0.33, -0.2, 0.07), (0.15, 0.2, 0.14), d['dark'], 0.012); b.box((0.33, -0.27, 0.19), (0.075, 0.003, 0.12), d['paper'], 0, R=rotx(0.35)); b.box((-0.34, -0.3, 0.045), (0.09, 0.16, 0.05), d['dark'], 0.012, R=rotx(0.25)); b.box((-0.34, -0.27, 0.085), (0.07, 0.05, 0.004), d['led_b'], 0, R=rotx(0.25))
    for i in range(3):
        for j in range(3): b.box((-0.362 + 0.022 * i, -0.355 + 0.02 * j, 0.062 + 0.005 * j), (0.015, 0.013, 0.008), d['greyp'], 0)
    b.pipe([(-0.34 + 0.012 * math.cos(t * 2.2), -0.2 + 0.012 * t * 0.9, 0.05 + 0.012 * math.sin(t * 2.2)) for t in range(12)], 0.004, d['dark'], 5); screen(P, b, tf(loc, rz)(0, -0.06, 0.12), 0, 'register') if rz == 0 else None; P.put(b)
    if rz: b = P.B('tillscr'); screen(P, b, tf(loc, rz)(0, -0.06, 0.12), rz, 'register', 0.4, 0.267); P.put(b)
    q = P.B('drawer'); q.box((0, 0.2, 0.05), (0.42, 0.4, 0.075), d['dark'], 0.004); q.box((0, -0.004, 0.05), (0.43, 0.012, 0.09), d['steel'], 0.004); q.cyl((0, -0.014, 0.05), 0.012, 0.012, d['chrome'], 12, 'y')
    for i in range(4): q.box((-0.15 + 0.1 * i, 0.1, 0.092), (0.075, 0.15, 0.01), (d['green'], d['leaf2'], d['basil'], d['teal'])[i], 0)
    P.joint(q, tf(loc, rz)(0, -0.44, 0.002), rz, 'slide', 0.3, 0, name=f'till_{len(P.k)}_{int(loc[0] * 10)}')


def drinks_fridge(P, loc, rz, w=0.8, h=2.05, dep=0.68, fams=(5,), rnd=None, doors=1, head='COLD', hc='red', wall=None, shelves=4, open_=0, temp=True):
    """Glass-door fridge with lit shelves of labelled goods; every door is hinged."""
    d = mats(); rnd = rnd or random.Random(3); b = P.B('fridge'); b.at(loc, rz); W = d[hc]; t = 0.05
    b.bz(-w / 2, w / 2, -dep, 0, 0, 0.16, d['dark'], 0.01); [b.box((0, -dep - 0.003, 0.05 + 0.03 * i), (w - 0.1, 0.008, 0.012), d['greyp'], 0) for i in range(3)]
    for s in (-1, 1): b.bz(*sorted((s * w / 2, s * (w / 2 - t))), -dep, 0, 0.16, h, W, 0.01)
    b.bz(-w / 2, w / 2, -0.04, 0, 0.16, h, d['whiteP'], 0); b.bz(-w / 2, w / 2, -dep, 0, h - 0.28, h, W, 0.015); b.bz(-w / 2 + t, w / 2 - t, -dep + 0.05, -0.04, 0.16, 0.18, d['whiteP'], 0); b.bz(-w / 2 + 0.06, w / 2 - 0.06, -dep + 0.07, -dep + 0.1, h - 0.31, h - 0.285, d['tube'], 0)
    if temp: b.box((w / 2 - 0.13, -dep - 0.004, h - 0.24), (0.1, 0.006, 0.04), d['dark'], 0); b.box((w / 2 - 0.13, -dep - 0.008, h - 0.24), (0.06, 0.003, 0.022), d['led_g'], 0)
    g = Goods(P, 'stock'); z0 = 0.18; dz = (h - 0.31 - z0) / shelves; p = tf(loc, rz)
    for i in range(shelves):
        z = z0 + i * dz
        if i: b.bz(-w / 2 + t, w / 2 - t, -dep + 0.09, -0.04, z - 0.012, z, d['chrome'], 0); b.bz(-w / 2 + t, w / 2 - t, -dep + 0.082, -dep + 0.09, z - 0.03, z + 0.012, d['whiteP'], 0)
        g.row(p(-w / 2 + t, -dep + 0.1, z + 0.001), rz, w - 2 * t, fams if not isinstance(fams[0], (tuple, list)) else fams[i % len(fams)], rnd, hmax=dz - 0.05, gap=0.02, deep=3)
    g.done(wall); P.put(b, wall); head and P.text(head, p(0, -dep - 0.008, h - 0.13), min(0.15, (w - 0.1) / (0.72 * len(head))), d['whiteP'], rz, wall, extrude=0.004); lw = (w - 0.02) / doors
    for i in range(doors):
        hinge = -1 if i % 2 == 0 else 1; x = -w / 2 + 0.01 + lw * (i + (0 if hinge < 0 else 1)); q = P.B('fdoor'); k = -hinge; X = lambda a, e: tuple(sorted((k * a, k * e))); H0, H1 = 0.18, h - 0.29
        for a, e, u, v in ((0.004, 0.055, H0, H1), (lw - 0.055, lw - 0.004, H0, H1), (0.055, lw - 0.055, H0, H0 + 0.06), (0.055, lw - 0.055, H1 - 0.05, H1)): q.bz(*X(a, e), -0.045, -0.004, u, v, d['dark'], 0.004)
        q.quad([(X(0.055, lw - 0.055)[0], -0.025, H0 + 0.06), (X(0.055, lw - 0.055)[1], -0.025, H0 + 0.06), (X(0.055, lw - 0.055)[1], -0.025, H1 - 0.05), (X(0.055, lw - 0.055)[0], -0.025, H1 - 0.05)], d['glassc']); q.bar((k * (lw - 0.03), -0.075, 0.85), (k * (lw - 0.03), -0.075, 1.3), 0.011, d['chrome'], 8); [q.bar((k * (lw - 0.03), -0.045, zz), (k * (lw - 0.03), -0.075, zz), 0.008, d['chrome'], 6) for zz in (0.87, 1.28)]
        P.joint(q, p(x, -dep, 0), rz, 'rot', 95 * hinge, (open_ if i == 0 else 0) * hinge, wall, name=f'fridge_{P.k["f"]}_{i}'); P.snap('grab', p(x + k * lw * 0.9, -dep - 0.45, 1.05), rz, 1.05, note='fridge')
    P.k['f'] += 1; P.light('AREA', p(0, -dep + 0.12, h - 0.34), 5 * w, 0xeaf6ff, w * 0.7, aim=p(0, -dep / 2, 0))


def wire_rack(b, x, y, w, dep, h, n, m=None, z=0.0):
    """Chrome wire shelving, back at y (towards +y); returns the shelf heights."""
    d = mats(); m = m or d['chrome']; Z = [z + 0.18 + (h - 0.24) * i / (n - 1) for i in range(n)]
    for sx in (-1, 1):
        for yy in (y, y - dep): b.cyl((x + sx * w / 2, yy, z + h / 2), 0.014, h, m, 8); b.ball((x + sx * w / 2, yy, z + 0.03), 0.028, d['dark'], 8, 6)
    for zz in Z:
        for yy in (y, y - dep): b.bar((x - w / 2, yy, zz), (x + w / 2, yy, zz), 0.008, m, 6)
        for sx in (-1, 1): b.bar((x + sx * w / 2, y, zz), (x + sx * w / 2, y - dep, zz), 0.008, m, 6)
        k = int(w / 0.05); [b.box((x - w / 2 + w * i / k, y - dep / 2, zz), (0.005, dep, 0.006), m, 0) for i in range(1, k)]
    return Z


def steel_table(b, x, y, w, dep, h=0.92, shelf=True, z=0.0, back=False):
    d = mats(); m = d['steel']; b.box((x, y, z + h - 0.02), (w, dep, 0.04), m, 0.008); b.box((x, y, z + h - 0.07), (w - 0.06, dep - 0.06, 0.06), m, 0)
    for sx in (-1, 1):
        for sy in (-1, 1): b.cyl((x + sx * (w / 2 - 0.06), y + sy * (dep / 2 - 0.06), z + h / 2 - 0.02), 0.02, h - 0.06, m, 10); b.cyl((x + sx * (w / 2 - 0.06), y + sy * (dep / 2 - 0.06), z + 0.02), 0.028, 0.04, d['dark'], 10)
    if shelf: b.box((x, y, z + 0.22), (w - 0.1, dep - 0.1, 0.025), m, 0.005)
    if back: b.box((x, y + dep / 2 - 0.01, z + h + 0.05), (w, 0.02, 0.1), m, 0.004)


def pan(b, x, y, z, r=0.15, h=0.12, m=None, liq=None, lid=False, ladle=False, handle=False):
    d = mats(); m = m or d['steel']; b.lathe((x, y, z), [(r * 0.96, 0), (r, 0.01), (r, h), (r * 1.03, h + 0.004), (r * 0.96, h), (r * 0.95, h * 0.75)], m, 24, caps=False); b.lathe((x, y, z), [(r * 0.96, 0.002), (0.0001, 0.002)], m, 24, caps=False)
    if liq: b.lathe((x, y, z), [(r * 0.955, h * 0.78), (0.0001, h * 0.79)], liq, 24, caps=False)
    if lid: b.smooth_lathe((x, y, z + h), [(r, 0), (r * 0.9, 0.02), (r * 0.4, 0.04), (0.001, 0.045)], m, 24); b.ball((x, y, z + h + 0.06), 0.018, d['dark'], 10, 6)
    if handle: b.bar((x + r, y, z + h * 0.8), (x + r + 0.2, y, z + h * 0.95), 0.012, d['dark'], 8)
    else: [b.pipe([(x + s * r, y - 0.05, z + h * 0.8), (x + s * (r + 0.035), y - 0.03, z + h * 0.8), (x + s * (r + 0.035), y + 0.03, z + h * 0.8), (x + s * r, y + 0.05, z + h * 0.8)], 0.007, d['chrome'], 6) for s in (-1, 1)]
    if ladle: b.bar((x, y, z + h * 0.6), (x + r * 1.1, y + r * 0.3, z + h + 0.16), 0.007, d['chrome'], 6)


def range_(P, loc, rz, w=1.5, dep=0.8, wall=None, lit=(1, 3), home=False):
    """Gas range: burners with cast-iron grates and blue flames, knobs, hinged oven door with a window, backsplash shelf."""
    d = mats(); b = P.B('range'); b.at(loc, rz); st = d['steel'] if not home else d['whiteP']; h = 0.92; b.bz(-w / 2, w / 2, -dep + 0.03, 0, 0.12, h - 0.04, st, 0.01); b.bz(-w / 2 + 0.04, w / 2 - 0.04, -dep + 0.08, -0.05, 0, 0.12, d['dark'], 0); b.bz(-w / 2, w / 2, -dep, 0, h - 0.04, h, d['iron'] if not home else st, 0.008); b.bz(-w / 2, w / 2, -dep - 0.02, -dep + 0.05, h - 0.16, h - 0.04, st, 0.01); b.bz(-w / 2, w / 2, -0.04, 0, h, h + (0.45 if not home else 0.16), st, 0.008)
    n = max(2, int(w / 0.48)); s = w / n; k = 0
    for i in range(n):
        for j in range(2):
            x, y = -w / 2 + s * (i + 0.5), -dep * (0.72 if j == 0 else 0.3); b.cyl((x, y, h + 0.012), 0.055, 0.024, d['iron'], 16); b.cyl((x, y, h + 0.028), 0.036, 0.012, d['brass'], 14)
            for a in range(4): c_, s_ = math.cos(a * math.pi / 2 + 0.785), math.sin(a * math.pi / 2 + 0.785); b.bar((x + 0.03 * c_, y + 0.03 * s_, h + 0.045), (x + s * 0.55 * c_, y + 0.17 * s_, h + 0.045), 0.008, d['iron'], 6)
            for yy in (-1, 1): b.bar((x - s * 0.42, y + yy * 0.14, h + 0.04), (x + s * 0.42, y + yy * 0.14, h + 0.04), 0.008, d['iron'], 6)
            if k in lit: [b.lathe((x + 0.045 * math.cos(q), y + 0.045 * math.sin(q), h + 0.02), [(0.007, 0), (0.0008, 0.035)], d['led_b'], 6, caps=False) for q in np.linspace(0, 2 * math.pi, 12, endpoint=False)]
            kx = -w / 2 + w * (k + 0.5) / (2 * n); b.cyl((kx, -dep - 0.035, h - 0.1), 0.024, 0.03, d['dark'], 16, 'y'); b.box((kx, -dep - 0.053, h - 0.09), (0.005, 0.004, 0.022), d['red'], 0); k += 1
    P.put(b, wall); q = P.B('oven'); W = w - 0.08; H = h - 0.32; q.bz(-W / 2, W / 2, -0.035, 0, 0, H, st, 0.008); q.bz(-W * 0.32, W * 0.32, -0.04, -0.03, H * 0.25, H * 0.7, d['dark'], 0.004); q.bar((-W * 0.4, -0.08, H - 0.07), (W * 0.4, -0.08, H - 0.07), 0.013, d['chrome'], 10); [q.bar((e * W * 0.38, -0.03, H - 0.07), (e * W * 0.38, -0.08, H - 0.07), 0.01, d['chrome'], 6) for e in (-1, 1)]
    P.joint(q, tf(loc, rz)(0, -dep + 0.03, 0.14), rz, 'rot', 88, 0, wall, 'x', f'oven_{int(loc[0] * 10)}'); P.snap('stand', tf(loc, rz)(0, -dep - 0.62, 0), rz + 180, note='stove'); return h + 0.053


def hood(P, loc, rz, w=1.8, z=2.05, zc=3.8, dep=0.95, wall=None, m='steel'):
    d = mats(); b = P.B('hood'); b.at(loc, rz); M_ = d[m]; b.bz(-w / 2, w / 2, -dep, 0, z, z + 0.22, M_, 0.01); x = 0.32
    P8 = [(-w / 2, -dep, z + 0.22), (w / 2, -dep, z + 0.22), (w / 2, 0, z + 0.22), (-w / 2, 0, z + 0.22)]; T8 = [(-x, -0.45, z + 0.75), (x, -0.45, z + 0.75), (x, 0, z + 0.75), (-x, 0, z + 0.75)]
    for i in range(4): j = (i + 1) % 4; b.quad([P8[i], P8[j], T8[j], T8[i]], M_)
    b.bz(-x, x, -0.45, 0, z + 0.75, zc, M_, 0); b.bz(-w / 2 + 0.05, w / 2 - 0.05, -dep + 0.05, -0.05, z - 0.004, z + 0.002, d['dark'], 0); [b.box((-w / 2 + 0.1 + 0.05 * i, -dep / 2, z - 0.008), (0.012, dep - 0.2, 0.01), d['chrome'], 0) for i in range(int((w - 0.2) / 0.05) + 1)]
    b.bar((-w / 2 + 0.05, -dep - 0.05, z + 0.02), (w / 2 - 0.05, -dep - 0.05, z + 0.02), 0.01, d['chrome'], 8); [b.bar((e * (w / 2 - 0.08), -dep, z + 0.02), (e * (w / 2 - 0.08), -dep - 0.05, z + 0.02), 0.008, d['chrome'], 6) for e in (-1, 1)]; n = int(w / 0.22)
    for i in range(n):
        xx = -w / 2 + w * (i + 0.5) / n; b.bar((xx, -dep - 0.05, z + 0.01), (xx, -dep - 0.05, z - 0.04), 0.003, d['chrome'], 5); L = (0.26, 0.32, 0.22)[i % 3]; b.box((xx, -dep - 0.05, z - 0.04 - L / 2), (0.018, 0.005, L), d['chrome'], 0)
        if i % 3 == 0: b.smooth_lathe((xx, -dep - 0.05, z - 0.09 - L), [(0.001, 0), (0.035, 0.015), (0.045, 0.045)], d['chrome'], 14)
        elif i % 3 == 1: b.box((xx, -dep - 0.05, z - 0.06 - L), (0.08, 0.005, 0.09), d['chrome'], 0)
        else: [b.box((xx + 0.012 * q, -dep - 0.05, z - 0.06 - L), (0.005, 0.005, 0.08), d['chrome'], 0) for q in (-1, 0, 1)]
    P.put(b, wall); P.light('AREA', tf(loc, rz)(0, -dep / 2, z - 0.03), 14, 0xfff6e8, w * 0.5, aim=tf(loc, rz)(0, -dep / 2, 0))


def sink(b, x, y, w, dep, h=0.92, n=1, z=0.0, m='steel', tap=0.3, legs=True, dishes=0):
    """Basin(s) set in a top, back at y; swan-neck tap."""
    d = mats(); M_ = d[m]; q = w / n; r = 0.045
    b.bz(x - w / 2, x + w / 2, y - 0.1, y, z + h - 0.04, z + h, M_, 0.006); b.bz(x - w / 2, x + w / 2, y - dep, y - dep + r, z + h - 0.04, z + h, M_, 0.006)
    for i in range(n + 1): b.bz(max(x - w / 2, x - w / 2 + q * i - r), min(x + w / 2, x - w / 2 + q * i + r), y - dep, y, z + h - 0.04, z + h, M_, 0.006)
    for i in range(n):
        a, c = x - w / 2 + q * i + (r if i else 0.04), x - w / 2 + q * (i + 1) - (r if i < n - 1 else 0.04); b.bz(a, c, y - dep + r, y - 0.1, z + h - 0.3, z + h - 0.28, M_, 0)
        for u, v, s, t in ((a - 0.01, a, y - dep + r, y - 0.1), (c, c + 0.01, y - dep + r, y - 0.1), (a, c, y - dep + r - 0.01, y - dep + r), (a, c, y - 0.1, y - 0.09)): b.bz(u, v, s, t, z + h - 0.3, z + h - 0.02, M_, 0)
        cx = (a + c) / 2; b.cyl((cx, y - dep / 2, z + h - 0.277), 0.035, 0.006, d['dark'], 14)
        if i == 0 and dishes: [plate(b, cx - 0.02 + 0.008 * j, y - dep / 2, z + h - 0.27 + 0.022 * j, 0.12) for j in range(dishes)]; pan(b, cx + 0.05, y - dep / 2 + 0.02, z + h - 0.27 + 0.022 * dishes, 0.1, 0.07, handle=True)
        elif i == n - 1 and n > 1: [b.ball((cx + 0.07 * math.cos(k * 2.4) * (k % 4) / 2, y - dep / 2 + 0.05 * math.sin(k * 2.4) * (k % 3), z + h - 0.12), 0.05 + 0.012 * (k % 3), d['whiteP'], 10, 6) for k in range(12)]
    for i in range(max(1, n - 1)):
        tx = x if n == 1 else x - w / 2 + q * (i + 1); b.cyl((tx, y - 0.05, z + h + 0.015), 0.026, 0.03, d['chrome'], 14); b.pipe([(tx, y - 0.05, z + h + 0.02), (tx, y - 0.05, z + h + tap), (tx, y - 0.07, z + h + tap + 0.05), (tx, y - 0.13, z + h + tap + 0.07), (tx, y - 0.19, z + h + tap + 0.04), (tx, y - 0.2, z + h + tap - 0.03)], 0.012, d['chrome'], 10); [b.bar((tx + s * 0.07, y - 0.05, z + h), (tx + s * 0.07, y - 0.05, z + h + 0.05), 0.01, d['chrome'], 8) for s in (-1, 1)]; [b.box((tx + s * 0.07, y - 0.065, z + h + 0.055), (0.018, 0.06, 0.012), d['blue'] if s > 0 else d['red'], 0.003) for s in (-1, 1)]
    if legs: [b.cyl((x + s * (w / 2 - 0.06), y - v, z + (h - 0.04) / 2), 0.018, h - 0.04, M_, 8) for s in (-1, 1) for v in (0.07, dep - 0.06)]; b.pipe([(x, y - dep / 2, z + h - 0.3), (x, y - dep / 2, z + 0.4), (x, y - 0.06, z + 0.36)], 0.022, d['plastic'], 10)


def toilet(P, loc, rz, wall=None):
    d = mats(); b = P.B('toilet'); b.at(loc, rz); w = d['whiteP']; b.smooth_lathe((0, -0.4, 0), [(0.13, 0), (0.12, 0.08), (0.11, 0.2), (0.17, 0.34), (0.2, 0.4)], w, 22); b.bz(-0.1, 0.1, -0.35, -0.1, 0, 0.36, w, 0.03); b.lathe((0, -0.4, 0.4), [(0.2, 0), (0.205, 0.012), (0.2, 0.025), (0.13, 0.025), (0.12, 0)], w, 24, caps=False); b.lathe((0, -0.4, 0.33), [(0.14, 0), (0.0001, -0.01)], d['water'], 20, caps=False); b.box((0, -0.1, 0.62), (0.42, 0.18, 0.4), w, 0.03); b.box((0, -0.1, 0.835), (0.45, 0.2, 0.035), w, 0.012); b.box((-0.14, -0.2, 0.75), (0.06, 0.02, 0.016), d['chrome'], 0.004); b.cyl((0.4, -0.3, 0.12), 0.055, 0.2, w, 14); b.bar((0.4, -0.3, 0.2), (0.4, -0.3, 0.5), 0.008, w, 8); P.put(b, wall)
    q = P.B('lid'); q.box((0, -0.03, 0.19), (0.38, 0.022, 0.4), w, 0.01); P.joint(q, tf(loc, rz)(0, -0.2, 0.468), rz, 'rot', 88, 0, wall, 'x', f'lid_{int(loc[0] * 10)}'); P.snap('sit', tf(loc, rz)(0, -0.4, 0.43), rz, 0.43, note='toilet')


def bin_(b, x, y, z=0.0, r=0.17, h=0.55, m=None, full=True, seed=1):
    d = mats(); rnd = random.Random(seed); b.lathe((x, y, z), [(r * 0.85, 0), (r, h), (r * 1.05, h), (r * 1.05, h + 0.02), (r * 0.95, h)], m or d['greyp'], 22, caps=False); b.lathe((x, y, z), [(r * 0.96, h * 0.9), (r * 1.07, h + 0.025), (r * 1.08, h - 0.07)], d['dark'], 22, caps=False); b.lathe((x, y, z), [(r * 0.95, h * 0.8), (0.0001, h * 0.82)], d['dark'], 18, caps=False)
    if full:
        for i in range(7): a, q = rnd.uniform(0, 6.28), r * rnd.uniform(0, 0.6); b.box((x + q * math.cos(a), y + q * math.sin(a), z + h * rnd.uniform(0.84, 0.99)), (rnd.uniform(0.06, 0.12), rnd.uniform(0.05, 0.09), 0.02), rnd.choice([d['paper'], d['card'], d['red'], d['yellow'], d['whiteP']]), 0.004, R=rotx(rnd.uniform(-0.8, 0.8)) @ rotz(rnd.uniform(0, 3)))


def mop(P, loc, rz=0.0):
    d = mats(); b = P.B('mop'); b.at(loc, rz); b.box((0, 0, 0.24), (0.42, 0.3, 0.3), d['yellow'], 0.03); b.box((0, 0, 0.385), (0.36, 0.24, 0.02), d['water'], 0); b.box((0.12, 0, 0.46), (0.14, 0.26, 0.14), d['yellow'], 0.02); [b.cyl((x, y, 0.045), 0.04, 0.03, d['dark'], 12, 'y') for x in (-0.17, 0.17) for y in (-0.12, 0.12)]; b.bar((-0.06, 0, 0.36), (-0.12, 0.05, 1.55), 0.014, d['woodl'], 8); [b.pipe([(-0.06 + 0.02 * math.cos(a), 0.02 * math.sin(a), 0.46), (-0.06 + 0.07 * math.cos(a), 0.07 * math.sin(a), 0.4), (-0.06 + 0.08 * math.cos(a), 0.08 * math.sin(a), 0.3)], 0.012, d['cream'], 5) for a in np.linspace(0, 6.28, 14)]; P.put(b)['movable'] = 1


def wet_sign(P, loc, rz=0.0):
    d = mats(); b = P.B('wet'); b.at(loc, rz)
    for s in (-1, 1): b.push((0, s * 0.13, 0.277), R=rotx(s * 0.42)); b.box((0, 0, 0), (0.3, 0.014, 0.6), d['yellow'], 0.006); b.box((0, s * 0.009, 0.02), (0.03, 0.004, 0.2), d['dark'], 0); b.box((0, s * 0.009, -0.13), (0.03, 0.004, 0.035), d['dark'], 0); b.pop()
    P.put(b)['movable'] = 1


def checker(P, key, x0, x1, y0, y1, s, m1, m2, grout, skip=()):
    """Tiled floor of real, very slightly raised tiles."""
    b = P.B(key); b.bz(x0, x1, y0, y1, -0.05, -0.004, grout, 0); nx, ny = math.ceil((x1 - x0) / s), math.ceil((y1 - y0) / s)
    for i in range(nx):
        for j in range(ny):
            a, c, u, v = x0 + i * s, min(x1, x0 + (i + 1) * s), y0 + j * s, min(y1, y0 + (j + 1) * s)
            if any(q0 < (a + c) / 2 < q1 and r0 < (u + v) / 2 < r1 for q0, q1, r0, r1 in skip): continue
            b.bz(a + 0.003, c - 0.003, u + 0.003, v - 0.003, -0.03, 0, m1 if (i + j) % 2 else m2, 0.0025)
    return P.put(b)


def outlet_strip(b, x, y, z=0.0): d = mats(); b.box((x, y, z + 0.02), (0.3, 0.06, 0.035), d['whiteP'], 0.006); [b.box((x - 0.1 + 0.06 * i, y, z + 0.045), (0.035, 0.035, 0.02), d['dark'], 0.004) for i in range(3)]; b.box((x + 0.12, y, z + 0.04), (0.02, 0.03, 0.01), d['led_r'], 0)
