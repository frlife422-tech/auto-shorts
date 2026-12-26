"""Pieces shared by the hospital, the school, the office and Grandma's house: two-faced dividers, curtain tracks, lockers, small desk things."""
from .props import *
from .police import ochair, blinds


def divider(P, wall, p, rz, L, H, A, B_, holes=(), glass=(), t=0.12, case=None, base=None, cap=None):
    """Free-standing wall along local x from p. A = layers (z0, z1, material) of the -y side, B_ of the +y side. holes (a, b, z0, z1) are open, glass ones are glazed; both get casings."""
    d = mats(); b = P.B('divider'); b.at(p, rz); case = case or d['white']; O = [*holes, *glass]; xs = sorted({0.0, L, *[q for h in O for q in h[:2]]})
    for S, y0, y1 in ((A, -t / 2, 0.0), (B_, 0.0, t / 2)):
        for a, c in zip(xs, xs[1:]):
            if c - a < 1e-4: continue
            for z0, z1, m in S:
                cuts = [(z0, z1)]
                for h in O:
                    if h[0] < (a + c) / 2 < h[1]: cuts = [r for u, v in cuts for r in ((u, min(v, h[2])), (max(u, h[3]), v)) if r[1] - r[0] > 1e-4]
                for u, v in cuts: b.bz(a, c, y0, y1, u, v, m, 0)
    for s in (-1, 1):
        y = s * t / 2; seg = sorted([(h[0], h[1]) for h in O if h[2] < 0.05]); x = 0.0
        for a, c in [*seg, (L, L)]:
            if a - x > 0.02: b.bz(x, a, *sorted((y, y + s * 0.014)), 0, 0.12, base or d['black'], 0.004)
            x = c
        if cap: b.bz(0, L, *sorted((y, y + s * 0.02)), H - 0.1, H, cap, 0.004)
    for a, c, z0, z1 in O:
        for x0, x1, u, v in ((a - 0.07, a + 0.012, max(0, z0 - 0.07), z1 + 0.07), (c - 0.012, c + 0.07, max(0, z0 - 0.07), z1 + 0.07), (a + 0.012, c - 0.012, z1 - 0.012, z1 + 0.07)) + (((a + 0.012, c - 0.012, z0 - 0.07, z0 + 0.012),) if z0 > 0.05 else ()): b.bz(x0, x1, -t / 2 - 0.02, t / 2 + 0.02, u, v, case, 0.004)
    for a, c, z0, z1 in glass:
        b.quad([(a, 0, z0), (c, 0, z0), (c, 0, z1), (a, 0, z1)], d['shopglass']); n = max(1, int(round((c - a) / 1.3))); [b.bz(a + (c - a) * i / n - 0.025, a + (c - a) * i / n + 0.025, -0.035, 0.035, z0, z1, case, 0.004) for i in range(1, n)]
    o = P.put(b, wall); return o


def leaf(P, p, rz, w, h, m, style='panel', hinge=-1, open_=0, lim=88, name='d', wall=None):
    """Door leaf standing in a divider; p = floor point at the hinge, rz = turn of the divider. Opens towards -y."""
    d = mats(); b = P.B('leaf'); X = lambda a, c: tuple(sorted((-hinge * a, -hinge * c))); W = w - 0.034; o0 = 0.017
    if style == 'panel': b.bz(*X(o0, W), -0.022, 0.022, 0.01, h - 0.02, m, 0.004); [b.box((-hinge * W / 2, s * 0.024, zz), (W - 0.28, 0.014, hh), m, 0.006) for s in (-1, 1) for zz, hh in ((h * 0.27, h * 0.36), (h * 0.72, h * 0.4))]
    elif style == 'window':
        for a, c, u, v in ((o0, W, 0.01, 1.05), (o0, 0.16, 1.05, h - 0.02), (W - 0.14, W, 1.05, h - 0.02), (0.16, W - 0.14, h - 0.2, h - 0.02)): b.bz(*X(a, c), -0.022, 0.022, u, v, m, 0.003)
        x0, x1 = X(0.16, W - 0.14); b.quad([(x0, 0, 1.05), (x1, 0, 1.05), (x1, 0, h - 0.2), (x0, 0, h - 0.2)], d['shopglass']); [b.bz(*X(0.04, W - 0.04), *sorted((s * 0.022, s * 0.026)), 0.06, 0.34, d['steel'], 0) for s in (-1, 1)]
    elif style == 'glass':
        for a, c, u, v in ((o0, 0.07, 0.01, h - 0.02), (W - 0.05, W, 0.01, h - 0.02), (0.07, W - 0.05, 0.01, 0.12), (0.07, W - 0.05, h - 0.1, h - 0.02)): b.bz(*X(a, c), -0.02, 0.02, u, v, m, 0.003)
        x0, x1 = X(0.07, W - 0.05); b.quad([(x0, 0, 0.12), (x1, 0, 0.12), (x1, 0, h - 0.1), (x0, 0, h - 0.1)], d['shopglass'])
    x = -hinge * (W - 0.09)
    for s in (-1, 1): b.cyl((x, s * 0.03, 1.0), 0.026, 0.018, d['steel'], 14, 'y'); b.bar((x, s * 0.035, 1.0), (x, s * 0.07, 1.0), 0.009, d['steel'], 8); b.bar((x, s * 0.07, 1.0), (x + hinge * 0.11, s * 0.07, 1.0), 0.011, d['steel'], 8)
    q = tf(p, rz); o = P.joint(b, q(0, -0.055), rz, 'rot', lim * hinge, open_ * hinge, wall, 'z', name); P.snap('grab', q(-hinge * W * 0.8, -0.35, 1.0), rz, 1.0, note='door ' + name); return o


def drape(P, x0, x1, y, zt, zb, m, along='x', wall=None, amp=0.045, name='drape', n=None):
    """Gathered curtain hanging from hooks, one soft wave per 13 cm of cloth."""
    d = mats(); b = P.B(name); L = x1 - x0; k = n or max(6, int(abs(L) / 0.075)); pt = lambda i, z: (x0 + L * i / (k * 4) + 0.01 * math.sin(i * 1.3), y + amp * math.sin(i * math.pi / 4) * (0.65 + 0.35 * (zt - z) / (zt - zb)) + 0.006 * math.sin(i * 0.9 + z * 2)); pt2 = pt if along == 'x' else (lambda i, z: pt(i, z)[::-1]); Z_ = np.linspace(zt, zb, 7)
    for o in (0.0, 0.004): G = [[(*(q := pt2(i, z))[:2], z) if not o else ((q := pt2(i, z))[0] + (0 if along == 'x' else o), q[1] + (o if along == 'x' else 0), z) for i in range(k * 4 + 1)] for z in Z_]; flip = (o > 0) ^ (along != 'x'); b.grid([r[::-1] for r in G] if flip else G, m)
    [b.box((*pt2(i, zt), zt + 0.02), (0.008, 0.008, 0.05), d['chrome'], 0) for i in range(0, k * 4 + 1, 8)]; return P.put(b, wall)


def locker(P, b, x, y, rz, i, m, h=1.9, w=0.42, dep=0.42, open_=0, stuff=None, wall=None, num=None):
    """School or staff locker: steel box, hinged door with vents, a shelf."""
    d = mats(); b.push((x, y, 0), rz); g = d['greyp']; [b.bz(*sorted((s * w / 2, s * (w / 2 - 0.008))), -dep, 0, 0.1, h, m, 0) for s in (-1, 1)]; b.bz(-w / 2, w / 2, -0.01, 0, 0.1, h, g, 0); [b.bz(-w / 2, w / 2, -dep, 0, z, z + 0.012, m, 0) for z in (0.1, h * 0.8, h - 0.012)]; b.bz(-w / 2, w / 2, -dep + 0.02, 0, 0, 0.1, d['black'], 0); stuff and stuff(b); b.pop()
    q = P.B('lkdoor'); q.bz(0.004, w - 0.02, -0.016, 0, 0.115, h - 0.006, m, 0.004); [q.box((w / 2, -0.018, zz + 0.04 * j), (w * 0.45, 0.006, 0.012), d['black'], 0) for zz in (0.3, h - 0.32) for j in range(4)]; q.box((w - 0.07, -0.026, h * 0.55), (0.026, 0.02, 0.1), d['chrome'], 0.004); q.cyl((w - 0.07, -0.03, h * 0.55 - 0.1), 0.026, 0.018, d['black'], 16, 'y'); q.cyl((w - 0.07, -0.04, h * 0.55 - 0.1), 0.012, 0.006, d['chrome'], 12, 'y'); q.box((w / 2 - 0.02, -0.018, h - 0.12), (0.1, 0.004, 0.04), d['whiteP'], 0)
    return P.joint(q, tf((x, y, 0), rz)(-w / 2 + 0.008, -dep, 0), rz, 'rot', -95, open_, wall, name=f'locker_{i}')


def pc(P, loc, rz, img, rnd, kb=True, things=True, w=0.52):
    """Screen, keyboard and mouse for somebody sitting at local -y of loc and looking to +y."""
    d = mats(); b = P.B('pcbits'); b.at(loc, rz)
    if kb:
        b.box((0, -0.3, 0.012), (0.42, 0.15, 0.022), d['black'], 0.006); [b.box((-0.18 + 0.03 * i, -0.345 + 0.032 * j, 0.026), (0.024, 0.024, 0.008), d['greyp'], 0.002) for i in range(13) for j in range(4)]; b.box((0.3, -0.29, 0.016), (0.055, 0.095, 0.03), d['black'], 0.014)
    P.put(b); q = P.B('scr'); screen(P, q, loc, rz, img, w, w * 0.625, 0.0, True, 1.2); P.put(q)


def hang(P, img, x, y, z, w, h, rz, wall, frame=None): return P.pic(img, (x, y, z), w, h, rz, wall, frame=frame)


def dispenser(b, x, z, m, d):
    """Hand gel on a wall frame."""
    b.box((x, -0.055, z), (0.13, 0.1, 0.24), d['whiteP'], 0.02); b.box((x, -0.107, z + 0.04), (0.09, 0.006, 0.1), m, 0.004); b.box((x, -0.07, z - 0.14), (0.05, 0.05, 0.04), d['greyp'], 0.008)


def ballpen(b, x, y, z, m, a=0): b.bar((x, y, z + 0.005), (x + 0.13 * math.cos(a), y + 0.13 * math.sin(a), z + 0.005), 0.0045, m, 6)


def picframe(P, img, loc, rz, w=0.13, h=0.17, m='brass'):
    """Small standing photograph."""
    d = mats(); b = P.B('pframe'); b.at(loc, rz); b.push((0, 0, 0.004), R=rotx(-0.2)); [b.box(c, s, d[m], 0.003) for c, s in (((0, 0, 0.008), (w + 0.03, 0.014, 0.016)), ((0, 0, h + 0.022), (w + 0.03, 0.014, 0.016)), ((-w / 2 - 0.008, 0, h / 2 + 0.015), (0.016, 0.014, h)), ((w / 2 + 0.008, 0, h / 2 + 0.015), (0.016, 0.014, h)))]; b.box((0, 0.004, h / 2 + 0.015), (w, 0.004, h), d['card'], 0); b.pop(); b.bar((0, 0.02, h * 0.7), (0, 0.085, 0.004), 0.004, d[m], 5); P.put(b)
    z = h / 2 + 0.015; t = 0.2; p = tf(loc, rz)(0, z * math.sin(t) - 0.003, 0.004 + z * math.cos(t)); return P.pic(img, p, w, h, rz, rx=90 - math.degrees(t))
