"""Baked goods, sweets and fair food as set dressing (nothing here is held: held things live in objects.py). Every function draws on a Batch at (x, y, z) = the point it stands on."""
from .inside import *
_F = {}


def fm():
    """Food materials, made once."""
    if _F: return _F
    P = plain
    _F.update(ga=P('f_gold', 0xd98f3a, 0.5, coat=0.25, bump=0.45, bscale=60), gb=P('f_goldd', 0xb8692a, 0.52, coat=0.25, bump=0.45, bscale=60), gl=P('f_goldl', 0xf0c47c, 0.7, bump=0.35, bscale=70), rye=P('f_rye', 0x6b3f22, 0.75, bump=0.5, bscale=55), crumb=P('f_crumb', 0xf4dcae, 0.9, bump=0.7, bscale=90), sponge=P('f_sponge', 0xf2cf86, 0.92, bump=0.8, bscale=80), velvet=P('f_velvet', 0xa81f2c, 0.92, bump=0.8, bscale=80), cocoa=P('f_cocoa', 0x4a2716, 0.9, bump=0.8, bscale=80), carrot=P('f_carrot', 0xc8803a, 0.92, bump=0.9, bscale=70),
              cream=P('f_cream', 0xfff6e6, 0.45, coat=0.2, bump=0.12, bscale=30), pink=P('f_pink', 0xf58fb4, 0.32, coat=0.45, bump=0.08), choc=P('f_choc', 0x3d1c0e, 0.2, coat=0.7, bump=0.06), mint=P('f_mint', 0x9fe0c4, 0.35, coat=0.4, bump=0.08), blue=P('f_blue', 0x8fcbea, 0.35, coat=0.4, bump=0.08), lemon=P('f_lemon', 0xffdc4a, 0.3, coat=0.5, bump=0.1), berry=P('f_berry', 0xd8193c, 0.14, coat=0.9), blueb=P('f_blueb', 0x33408c, 0.35, coat=0.3), glaze=P('f_glaze', 0xe05a2a, 0.08, coat=0.9), leaf=P('f_leaf', 0x4f9a3a, 0.55), sugar=P('f_sugar', 0xffffff, 0.9, bump=0.4, bscale=120), lila=P('f_lila', 0xb99ae0, 0.4, coat=0.3), paperc=P('f_case', 0xfff0dc, 0.85, bump=0.2), board=P('f_board', 0xe9c25a, 0.3, metal=0.6), sp1=P('f_sp1', 0xffd23f, 0.4), sp2=P('f_sp2', 0x3a86c8, 0.4), sp3=P('f_sp3', 0xe63946, 0.4), sp4=P('f_sp4', 0x8ac926, 0.4)); return _F


def croissant(b, x, y, z, s=1.0, rz=0.0):
    f = fm(); b.push((x, y, z), rz)
    for t in range(-4, 5): a = 0.33 * t; r = (0.036, 0.034, 0.029, 0.022, 0.013)[abs(t)] * s; b.ball((0.075 * s * math.sin(a), 0.075 * s * (1 - math.cos(a)) - 0.02 * s, r * 0.84), r, f['ga' if t % 2 else 'gb'], 12, 7, 0.86)
    b.pop()


def loaf(b, x, y, z, L=0.30, r=0.07, m='ga', rz=0.0, cuts=3, flat=0.72):
    """Long bread along x; baguette = L .55, r .034."""
    f = fm(); n = 9; prof = [(max(0.0008, r * math.sin(math.pi * k / n) ** 0.55), L * k / n) for k in range(n + 1)]; b.push((x, y, z + r * flat), rz); b.smooth_lathe((-L / 2, 0, 0), prof, f[m], 18, R=roty(math.pi / 2))
    for i in range(cuts): b.box((L * 0.62 * ((i + 0.5) / cuts - 0.5) * 1.15, 0, r * 0.955), (min(0.07, L * 0.42 / cuts), r * 0.26, r * 0.12), f['gl' if m != 'rye' else 'crumb'], r * 0.05, rz=52)
    b.pop()


def boule(b, x, y, z, r=0.095, m='ga', rz=0.0):
    f = fm(); b.ball((x, y, z + r * 0.62), r, f[m], 22, 12, 0.72); b.push((x, y, z + r * 1.325), rz); [b.box((q * r * 0.0, 0, 0), (r * (1.0 if q else 0.2), r * 0.13, r * 0.05), f['gl' if m != 'rye' else 'crumb'], r * 0.02, rz=45 * q) for q in (-1, 1)]; b.pop()


def bun(b, x, y, z, r=0.045, m='ga', seeds=True, rnd=random):
    f = fm(); b.ball((x, y, z + r * 0.6), r, f[m], 14, 8, 0.72)
    if seeds: [b.ball((x + r * 0.55 * math.cos(a), y + r * 0.55 * math.sin(a), z + r * 1.19), r * 0.07, f['crumb'], 6, 4) for a in (0.3, 1.5, 2.8, 4.0, 5.2)]


def tinloaf(b, x, y, z, m='ga', rz=0.0, s=1.0):
    f = fm(); b.push((x, y, z), rz); b.box((0, 0, 0.05 * s), (0.26 * s, 0.12 * s, 0.1 * s), f[m], 0.018 * s); [b.ball((0.066 * s * i, 0, 0.1 * s), 0.066 * s, f[m], 16, 8, 0.72) for i in (-1.25, 0, 1.25)]; b.pop()


def rosette(b, x, y, z, r, m): b.lathe((x, y, z), [(r, 0), (r * 1.06, r * 0.22), (r * 0.74, r * 0.46), (r * 0.8, r * 0.62), (r * 0.48, r * 0.9), (r * 0.5, r * 1.02), (0.0005, r * 1.5)], m, 12, caps=False)


def berry(b, x, y, z, r=0.014, kind='berry'):
    f = fm()
    if kind == 'straw': b.lathe((x, y, z), [(0.0005, r * 2.3), (r * 0.62, r * 1.7), (r * 1.02, r * 0.7), (r * 0.9, r * 0.15), (0.0005, 0)][::-1], f['berry'], 12, caps=False); [b.box((x + r * 0.5 * math.cos(a), y + r * 0.5 * math.sin(a), z + r * 0.12), (r, r * 0.45, r * 0.1), f['leaf'], 0, rz=math.degrees(a)) for a in (0, 1.57, 3.14, 4.71)]
    else: b.ball((x, y, z + r * 0.9), r, f[kind], 12, 7)


def sprinkle(b, x, y, z, r, n, rnd, L=0.012):
    f = fm()
    for _ in range(n): a, q = rnd.uniform(0, 6.28), r * math.sqrt(rnd.random()); b.box((x + q * math.cos(a), y + q * math.sin(a), z), (L, L * 0.3, L * 0.3), f[rnd.choice(('sp1', 'sp2', 'sp3', 'sp4', 'cream'))], 0, rz=rnd.uniform(0, 180))


def cake(b, x, y, z, r=0.13, h=0.13, body='sponge', ice='pink', fill='cream', layers=3, top='berry', cut=0.0, rz=0.0, drip=None, seed=1, ros=8, stand=None, coat=True):
    """Round cake. cut = missing angle in degrees (faces towards -y before rz); drip = material of a glaze that runs down; top = 'berry' | 'straw' | 'blueb' | 'sprinkle' | 'choc' | 'lemon' | ''."""
    f = fm(); rnd = random.Random(seed); d = mats()
    if stand: b.lathe((x, y, z), [(r * 0.62, 0), (r * 0.6, 0.012), (0.022, 0.03), (0.018, stand - 0.03), (r * 0.5, stand - 0.014), (r * 1.22, stand - 0.01), (r * 1.24, stand + 0.004), (r * 1.16, stand)], d['whiteP'], 32, caps=False); b.cyl((x, y, z + stand - 0.003), r * 1.17, 0.005, d['whiteP'], 32); z += stand
    else: b.cyl((x, y, z + 0.003), r * 1.14, 0.006, f['board'], 32); z += 0.006
    b.push((x, y, z), rz); a0 = -math.pi / 2 + math.radians(cut) / 2; a1 = a0 + 2 * math.pi - math.radians(cut); e = min(0.02, h * 0.15); side = f[ice] if coat else f[body]
    b.lathe((0, 0, 0), [(r, 0), (r, h - e), (r - e * 0.3, h - e * 0.3), (r - e, h), (0.0004, h)], side, 40, caps=False, a0=a0, a1=a1)
    if not coat: b.lathe((0, 0, 0), [(r * 1.004, h * 0.86), (r * 1.012, h * 0.97), (r * 0.95, h * 1.03), (0.0004, h * 1.03)], f[ice], 40, caps=False, a0=a0, a1=a1); [b.lathe((0, 0, 0), [(r * 1.006, h * (k + 0.86) / layers), (r * 1.015, h * (k + 1) / layers), (r * 1.006, h * (k + 1.14) / layers)], f[fill], 40, caps=False, a0=a0, a1=a1) for k in range(layers - 1)]
    if cut:
        for a, s in ((a0, 1), (a1, -1)):
            c_, s_ = math.cos(a), math.sin(a); q = lambda u, v: (u * c_, u * s_, v); t = h / layers; rr = r - (0.008 if coat else 0)
            for k in range(layers):
                for u, v, m in ((k * t, (k + 0.78) * t, body), ((k + 0.78) * t, (k + 1) * t, fill if k < layers - 1 else ice)): V = [q(0, u), q(rr, u), q(rr, v), q(0, v)]; b.quad(V if s > 0 else V[::-1], f[m])
            if coat: V = [q(rr, 0), q(r, 0), q(r, h - e), q(rr, h)]; b.quad(V if s > 0 else V[::-1], f[ice])
    ang = lambda n: [a0 + (a1 - a0) * (i + 0.5) / n for i in range(n)]
    if drip:
        b.lathe((0, 0, 0), [(r * 1.002, h - e * 1.2), (r * 1.02, h - e * 0.6), (r * 0.99, h + 0.003), (r * 0.9, h + 0.005), (0.0004, h + 0.004)], f[drip], 40, caps=False, a0=a0, a1=a1)
        for a in ang(int(r * 130)): L = h * rnd.uniform(0.18, 0.62); w = 0.0085; X, Y = (r + 0.002) * math.cos(a), (r + 0.002) * math.sin(a); b.cyl((X, Y, h - e - L / 2), w, L, f[drip], 8); b.ball((X, Y, h - e - L), w * 1.2, f[drip], 8, 6)
    zt = h + (0.004 if drip else 0 if coat else h * 0.03)
    for i, a in enumerate(ang(ros)) if ros else ():
        X, Y = r * 0.76 * math.cos(a), r * 0.76 * math.sin(a); rosette(b, X, Y, zt, r * 0.16, f[fill if drip or fill != ice else 'cream'])
        if top in ('berry', 'blueb', 'straw') and i % (1 if top != 'straw' else 2) == 0: berry(b, X, Y, zt + r * 0.2, r * 0.095, top)
        if top == 'lemon': b.cyl((X, Y, zt + r * 0.27), r * 0.13, 0.006, f['lemon'], 14, 'x')
        if top == 'choc': b.box((X, Y, zt + r * 0.3), (r * 0.05, r * 0.2, r * 0.3), f['choc'], 0.002, rz=math.degrees(a))
    if top == 'sprinkle': sprinkle(b, 0, 0, zt + 0.003, r * 0.55, 46, rnd)
    if ros: [b.ball(((r + 0.002) * math.cos(a), (r + 0.002) * math.sin(a), 0.009), 0.0125, f['cream' if ice != 'cream' else 'pink'], 8, 5) for a in ang(int(r * 190))]
    b.pop(); return z + h


def cakeslice(b, x, y, z, r=0.13, h=0.11, body='velvet', ice='cream', fill='cream', rz=0.0, top='berry', deg=42):
    b.push((x, y, z), rz); f = fm(); a0, a1 = -math.radians(deg / 2) - math.pi / 2, math.radians(deg / 2) - math.pi / 2; b.lathe((0, r * 0.5, 0), [(r, 0), (r, h), (0.0004, h)], f[ice], 8, caps=False, a0=a0, a1=a1)
    for a, s in ((a0, -1), (a1, 1)):
        c_, s_ = math.cos(a), math.sin(a); q = lambda u, v: (u * c_, u * s_ + r * 0.5, v)
        for k in range(3):
            for u, v, m in ((k / 3 * h, (k + 0.76) / 3 * h, body), ((k + 0.76) / 3 * h, (k + 1) / 3 * h, fill)): V = [q(0, u), q(r * 0.985, u), q(r * 0.985, v), q(0, v)]; b.quad(V[::-1] if s > 0 else V, f[m])
    rosette(b, 0, -r * 0.24, h, r * 0.15, f[fill]); top and berry(b, 0, -r * 0.24, h + r * 0.17, r * 0.1, top); b.pop()


def cupcake(b, x, y, z, ice='pink', case='paperc', top='berry', s=1.0, seed=1):
    f = fm(); n = 18; [b.quad([(x + s * r0 * math.cos(a), y + s * r0 * math.sin(a), z), (x + s * r1 * math.cos(c), y + s * r1 * math.sin(c), z), (x + s * r3 * math.cos(c), y + s * r3 * math.sin(c), z + 0.042 * s), (x + s * r2 * math.cos(a), y + s * r2 * math.sin(a), z + 0.042 * s)], f[case]) for i in range(2 * n) for a, c in ((math.pi * i / n, math.pi * (i + 1) / n),) for r0, r1, r2, r3 in (((0.026, 0.0235, 0.037, 0.034) if i % 2 else (0.0235, 0.026, 0.034, 0.037)),)]
    b.lathe((x, y, z), [(0.035 * s, 0.038 * s), (0.041 * s, 0.047 * s), (0.041 * s, 0.056 * s), (0.030 * s, 0.063 * s), (0.032 * s, 0.071 * s), (0.02 * s, 0.079 * s), (0.021 * s, 0.085 * s), (0.0005, 0.103 * s)], f[ice], 16, caps=False)
    if top == 'sprinkle': rnd = random.Random(seed); [b.box((x + s * 0.034 * math.cos(a), y + s * 0.034 * math.sin(a), z + s * rnd.uniform(0.056, 0.066)), (0.009 * s, 0.003 * s, 0.003 * s), f[rnd.choice(('sp1', 'sp2', 'sp3', 'sp4'))], 0, rz=rnd.uniform(0, 180)) for a in [rnd.uniform(0, 6.28) for _ in range(12)]]
    elif top: berry(b, x, y, z + 0.092 * s, 0.011 * s, top)


def tart(b, x, y, z, r=0.05, fruit='berry', fill='cream', seed=1):
    f = fm(); n = 16; b.lathe((x, y, z), [(r * 0.82, 0), (r, r * 0.42), (r * 0.93, r * 0.46), (r * 0.86, r * 0.34), (0.0005, r * 0.34)], f['ga'], 28, caps=False); [b.ball((x + r * 0.95 * math.cos(2 * math.pi * k / n), y + r * 0.95 * math.sin(2 * math.pi * k / n), z + r * 0.42), r * 0.1, f['gb'], 7, 5) for k in range(n)]; b.cyl((x, y, z + r * 0.36), r * 0.86, r * 0.1, f[fill], 24)
    if fruit == 'lemon': b.cyl((x, y, z + r * 0.42), r * 0.8, r * 0.06, f['lemon'], 24); rosette(b, x, y, z + r * 0.45, r * 0.3, f['cream'])
    else: [berry(b, x + r * q * math.cos(a), y + r * q * math.sin(a), z + r * 0.38, r * 0.2, fruit if (i % 3 or fruit != 'berry') else 'blueb') for i, (q, a) in enumerate([(0, 0)] + [(0.42, k * 1.047) for k in range(6)] + ([(0.7, k * 0.698 + 0.2) for k in range(9)] if r > 0.06 else []))]


def macaron(b, x, y, z, m='pink', s=1.0): f = fm(); r = 0.024 * s; b.lathe((x, y, z), [(r * 0.8, 0), (r, r * 0.25), (r * 1.03, r * 0.42), (r * 0.9, r * 0.46)], f[m], 16); b.cyl((x, y, z + r * 0.57), r * 0.9, r * 0.24, f['cream'], 16); b.lathe((x, y, z), [(r * 0.9, r * 0.68), (r * 1.03, r * 0.72), (r, r * 0.9), (r * 0.7, r * 1.14), (0.0005, r * 1.2)], f[m], 16, caps=False)


def donut(b, x, y, z, ice='pink', s=1.0, seed=1, spr=True):
    f = fm(); r = 0.021 * s; R = 0.034 * s; b.torus((x, y, z + r), R, r, f['ga'], 22, 10); b.torus((x, y, z + r * 1.28), R, r * 0.94, f[ice], 22, 10)
    if spr: rnd = random.Random(seed); [b.box((x + (R + q) * math.cos(a), y + (R + q) * math.sin(a), z + r * 2.2 - abs(q) * 0.25), (0.009 * s, 0.003 * s, 0.003 * s), f[rnd.choice(('sp1', 'sp2', 'sp3', 'sp4', 'cream'))], 0, rz=rnd.uniform(0, 180)) for a, q in [(rnd.uniform(0, 6.28), rnd.uniform(-0.009, 0.009) * s) for _ in range(16)]]


def eclair(b, x, y, z, ice='choc', rz=0.0): f = fm(); b.push((x, y, z), rz); n = 8; b.smooth_lathe((-0.065, 0, 0.02), [(max(0.0008, 0.024 * math.sin(math.pi * k / n) ** 0.4), 0.13 * k / n) for k in range(n + 1)], f['ga'], 14, R=roty(math.pi / 2)); b.box((0, 0, 0.0385), (0.108, 0.034, 0.014), f[ice], 0.006); [b.box((-0.036 + 0.024 * i, 0, 0.0465), (0.005, 0.034, 0.003), f['cream'], 0.001, rz=20) for i in range(4)]; b.pop()


def cookie_(b, x, y, z, r=0.034, seed=1): f = fm(); rnd = random.Random(seed); b.lathe((x, y, z), [(r * 0.94, 0), (r, r * 0.12), (r * 0.9, r * 0.28), (0.0005, r * 0.36)], f['ga'], 18, caps=False); [b.ball((x + r * q * math.cos(a), y + r * q * math.sin(a), z + r * (0.34 - 0.1 * q)), r * 0.13, f['choc'], 7, 5) for a, q in [(rnd.uniform(0, 6.28), rnd.uniform(0.1, 0.8)) for _ in range(8)]]


def tray(b, x, y, z, w, l, m=None, rz=0.0): b.push((x, y, z), rz); m = m or mats()['steel']; b.box((0, 0, 0.004), (w, l, 0.006), m, 0.002); [b.box((s * w / 2, 0, 0.011), (0.008, l, 0.02), m, 0.003) for s in (-1, 1)]; [b.box((0, s * l / 2, 0.011), (w, 0.008, 0.02), m, 0.003) for s in (-1, 1)]; b.pop()


def paperbag(b, x, y, z, w=0.2, h=0.3, dep=0.12, rz=0.0, open_=False, m=None):
    """Paper bag standing up; returns where its label goes (point, yaw)."""
    d = mats(); m = m or d['card']; b.push((x, y, z), rz); t = 0.012 if not open_ else dep; V = lambda q, k: [(-w / 2 * k, -q / 2), (w / 2 * k, -q / 2), (w / 2 * k, q / 2), (-w / 2 * k, q / 2)]
    A, B_ = [(*p, 0) for p in V(dep, 1)], [(*p, h * 0.82) for p in V(dep * 0.9 if not open_ else dep, 1)]; C = [(*p, h) for p in V(t, 1)]
    for P0, P1 in ((A, B_), (B_, C)): [b.quad([P0[i], P0[(i + 1) % 4], P1[(i + 1) % 4], P1[i]], m) for i in range(4)]
    b.quad(A[::-1], m); not open_ and b.box((0, 0, h - 0.012), (w * 1.01, 0.016, 0.03), m, 0.003); b.pop()
