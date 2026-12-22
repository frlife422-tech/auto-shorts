"""One-off buildings: town hall with clock tower, bank portico, family houses."""
import math, random
from .kit import *
from . import buildings as B, nature as NA


def columns(b, xs, y, z0, h, r, m):
    for x in xs:
        b.box((x, y, z0 + 0.1), (r * 2.8, r * 2.8, 0.2), m, 0.02); b.lathe((x, y, z0 + 0.2), [(r * 1.25, 0), (r * 1.25, 0.08), (r, 0.18), (r * 0.98, h * 0.4), (r * 0.84, h - 0.5), (r * 1.1, h - 0.42), (r * 1.2, h - 0.36)], m, 20); b.box((x, y, z0 + h - 0.07), (r * 2.9, r * 2.9, 0.18), m, 0.02)
        for k in range(12): a = 2 * math.pi * k / 12; b.bar((x + r * math.cos(a), y + r * math.sin(a), z0 + 0.4), (x + r * 0.87 * math.cos(a), y + r * 0.87 * math.sin(a), z0 + h - 0.4), 0.025, m, 5)


def pediment(b, cx, y0, y1, z, w, h, m, m2):
    R = rotx(math.pi / 2); b.prism([(-w / 2, 0), (w / 2, 0), (0, h)], 0, y1 - y0, m, R=R, off=(cx, y1, z)); b.box((cx, (y0 + y1) / 2 - 0.1, z), (w + 0.5, y1 - y0 + 0.4, 0.2), m2); a = math.atan2(h, w / 2); L = math.hypot(w / 2, h) + 0.3
    for s in (-1, 1): b.box((cx + s * w / 4, (y0 + y1) / 2 - 0.1, z + h / 2 + 0.12), (L, y1 - y0 + 0.4, 0.2), m2, R=roty(s * a))


def townhall(loc, rz):
    d = B.MATS or B.MATS.update(B.M()) or B.MATS; b = Batch('townhall'); rnd = random.Random(8); st = d['stone']; tr = d['trim']; w, dep, z0 = 28.0, 14.0, 1.2; H = z0 + 2 * 4.1; sty = dict(win='grid', lintel='key', band=True, frame=d['frame_w'])
    b.bz(-0.3, w + 0.3, -0.3, dep, 0, z0, d['trimd'], 0.03)
    for i in range(7): b.bz(w / 2 - 5.6 - 0.1 * (6 - i), w / 2 + 5.6 + 0.1 * (6 - i), -4.9 + 0.36 * i, -2.2, 0.17 * i, 0.17 * (i + 1), tr, 0.012)
    b.bz(w / 2 - 5.4, w / 2 + 5.4, -2.75, 0.1, 0, z0 + 0.01, d['trimd'], 0.02)
    for a, c in ((0, w / 2 - 5.2), (w / 2 + 5.2, w)):                       # wings
        b.at((a, 0, 0)); L = c - a
        for f in range(2): B.facade(b, d, L, 1, st, rnd, sty, z0=z0 + 4.1 * f, litp=0.75, step=2.6); b.bz(0, L, 0, B.T, z0 + 4.1 * f + B.FH, z0 + 4.1 * (f + 1), st, 0); b.box((L / 2, -0.06, z0 + 4.1 * f + 3.9), (L, 0.2, 0.16), tr)
        b.at()
    b.bz(w / 2 - 5.2, w / 2 + 5.2, 0, B.T, z0 + 3.6, H, st, 0)            # centre behind the portico
    for i in range(3):
        x = w / 2 + (i - 1) * 3.1; b.bz(x - 0.75, x + 0.75, 0.05, 0.2, z0, z0 + 3.0, d['frame_o'], 0); b.box((x, 0.0, z0 + 3.1), (1.9, 0.3, 0.2), tr); [b.box((x + s * 0.36, 0.03, z0 + 1.6), (0.5, 0.05, 2.0), d['room_warm2'], 0.02) for s in (-1, 1)]; b.box((x, 0.0, z0 + 1.55), (0.06, 0.1, 3.0), d['frame_o']); b.quad([(x - 0.7, 0.02, z0 + 3.2), (x + 0.7, 0.02, z0 + 3.2), (x + 0.7, 0.02, z0 + 3.6), (x - 0.7, 0.02, z0 + 3.6)], d['room_warm'])
        for s in (-1, 1): b.box((x + s * 0.88, -0.02, z0 + 1.6), (0.24, 0.3, 3.2), tr)
    for a, c in ((-5.2, -3.98), (-2.22, -0.88), (0.88, 2.22), (3.98, 5.2)): b.bz(w / 2 + a, w / 2 + c, 0, B.T, z0, z0 + 3.6, st, 0)
    columns(b, [w / 2 + x for x in (-4.8, -2.9, -1.05, 1.05, 2.9, 4.8)], -2.2, z0, 6.9, 0.36, tr)
    b.bz(w / 2 - 5.5, w / 2 + 5.5, -2.75, 0.2, z0 + 6.9, z0 + 7.8, tr, 0.03); pediment(b, w / 2, -2.75, 0.3, z0 + 7.95, 11.2, 2.2, st, tr); b.cyl((w / 2, -2.85, z0 + 8.8), 0.55, 0.16, d['copper'], 24, 'y')
    B.cornice(b, w, H + 0.3, tr, deep=0.5); b.bz(0, w, 0, B.T, H - 0.05, H + 0.9, st, 0)
    for off, a, ln in (((w, B.T, 0), 90, dep - B.T), ((0, dep, 0), -90, dep - B.T), ((w, dep, 0), 180, w)):
        b.at(off, a)
        for f in range(2): B.facade(b, d, ln, 1, st, rnd, sty, z0=z0 + 4.1 * f, litp=0.6, step=3.2, detail=a != 180); b.bz(0, ln, 0, B.T, z0 + 4.1 * f + B.FH, z0 + 4.1 * (f + 1), st, 0)
        b.bz(0, ln, 0, B.T, H - 0.05, H + 0.9, st, 0); b.box((ln / 2, -0.12, H + 0.3), (ln, 0.4, 0.22), tr); b.at()
    b.bz(0.1, w - 0.1, 0.1, dep - 0.1, H + 0.1, H + 0.25, d['roof'], 0); b.bz(2.4, w - 2.4, 2.4, dep - 2.4, 0, H + 0.1, d['black'], 0); b.bz(0, w, -0.05, dep, H + 0.88, H + 1.0, tr, 0.02)
    sl = plain('c_slate', 0x4f7f7c, 0.6, bump=0.4, bscale=5, vary=0.12); e, zr = 1.0, H + 0.5; P = [(e, e, zr), (w - e, e, zr), (w - e, dep - e, zr), (e, dep - e, zr)]; r0, r1 = (dep / 2, dep / 2, zr + 2.4), (w - dep / 2, dep / 2, zr + 2.4)     # hipped roof
    b.quad([P[0], P[1], r1, r0], sl); b.quad([P[2], P[3], r0, r1], sl); b.tri([P[1], P[2], r1], sl); b.tri([P[3], P[0], r0], sl); b.bar(r0, r1, 0.12, tr, 8); [b.bar(p, r0 if p[0] < w / 2 else r1, 0.09, tr, 6) for p in P]
    # clock tower
    cx, cy = w / 2, 4.6; t = 2.3; zt = H + 0.2; b.bz(cx - t, cx + t, cy - t, cy + t, zt, zt + 5.0, st, 0); [b.box((cx + sx * t, cy + sy * t, zt + 2.5), (0.5, 0.5, 5.0), tr, 0.03) for sx in (-1, 1) for sy in (-1, 1)]; b.box((cx, cy, zt + 5.05), (2 * t + 0.9, 2 * t + 0.9, 0.3), tr); b.box((cx, cy, zt + 0.2), (2 * t + 0.6, 2 * t + 0.6, 0.4), tr)
    for a in range(4):
        R = rotz(a * math.pi / 2); b.at((cx, cy, zt + 3.0), R=R); y = -t - 0.06; b.cyl((0, y, 0), 1.45, 0.16, tr, 40, 'y'); b.cyl((0, y - 0.09, 0), 1.25, 0.04, glow('clockface', 0xfff2d8, 1.6, 0.1), 40, 'y')
        for k in range(12): q = k * math.pi / 6; b.box((1.05 * math.sin(q), y - 0.12, 1.05 * math.cos(q)), (0.06, 0.03, 0.22 if k % 3 else 0.32), d['black'], 0, R=roty(q))
        b.box((0.22, y - 0.15, 0.32), (0.09, 0.03, 0.85), d['black'], 0, R=roty(0.6)); b.box((-0.44, y - 0.17, 0.16), (0.06, 0.03, 1.05), d['black'], 0, R=roty(-1.22)); b.cyl((0, y - 0.18, 0), 0.09, 0.05, d['copper'], 14, 'y'); b.at()
    zb = zt + 5.2; columns(b, [cx - 1.7, cx + 1.7], cy - 1.7, zb, 2.6, 0.2, tr); columns(b, [cx - 1.7, cx + 1.7], cy + 1.7, zb, 2.6, 0.2, tr); b.smooth_lathe((cx, cy, zb + 0.9), [(0.62, 0), (0.6, 0.1), (0.45, 0.5), (0.36, 0.9), (0.15, 1.1), (0.001, 1.15)], plain('bell', 0xc79a3a, 0.3, metal=0.9), 24); b.box((cx, cy, zb + 2.7), (4.5, 4.5, 0.3), tr)
    b.smooth_lathe((cx, cy, zb + 2.85), [(2.1, 0), (2.05, 0.5), (1.75, 1.15), (1.2, 1.7), (0.55, 2.05), (0.3, 2.2), (0.26, 2.7), (0.12, 2.9), (0.05, 3.9), (0.001, 4.2)], d['copper'], 36)
    [b.bar((cx + s * 9.5, -1.2, H + 0.9), (cx + s * 9.5, -1.2, H + 0.9), 0.05, tr) for s in (-1, 1)]
    for s, c in ((-1, 0x2457a6), (1, 0xd62f3a)):                              # flags on poles by the steps
        px = cx + s * 7.2; b.lathe((px, -4.2, 0), [(0.2, 0), (0.2, 0.2), (0.05, 0.4), (0.035, 7.6)], d['galv'], 12); b.ball((px, -4.2, 7.66), 0.1, plain('f_yellow', 0xf5b81c, 0.4), 10, 6); fm = plain('flag_%d' % s, c, 0.8, bump=0.2)
        n = 12; F = [(px + 0.05 + 0.16 * k, -4.2 + 0.09 * math.sin(k * 0.9)) for k in range(n)]
        for (ax, ay), (qx, qy) in zip(F[:-1], F[1:]): k = [(ax, ay, 6.2), (qx, qy, 6.2), (qx, qy, 7.45), (ax, ay, 7.45)]; b.quad(k, fm); b.quad([(x, y + 0.004, z) for x, y, z in k[::-1]], fm)
    o = b.done(loc, rz, 0xf3e6cb, coll='buildings'); text('TOWN HALL', B.world(loc, rz, (cx, -2.8, z0 + 7.35)), 0.62, plain('c_sign_gold', 0x7a5a1e, 0.35, metal=0.4), rz, 0.03, c='buildings')
    for x in (-8.5, -3.8, 0, 3.8, 8.5): lamp('SPOT', 'hall_up', B.world(loc, rz, (cx + x, -3.2 if abs(x) < 5 else -1.6, 0.4 if abs(x) > 5 else z0 + 0.2)), 200, 0xffcf96, 0.15, 95, aim=B.world(loc, rz, (cx + x, 0.0, 8.0)))
    for a in range(4): q = a * math.pi / 2; lamp('SPOT', 'tower_up', B.world(loc, rz, (cx + 3.4 * math.sin(q), cy - 3.4 * math.cos(q), H + 1.1)), 160, 0x9fc8ff, 0.2, 80, aim=B.world(loc, rz, (cx, cy, H + 9)))
    return o


def house(loc, rz, seed, tint, roof, trimc='frame_w'):
    """Two-storey family house with gable roof, porch, chimney, path, fence, garden and mailbox. Front width 9, facing -y."""
    d = B.MATS or B.MATS.update(B.M()) or B.MATS; rnd = random.Random(seed); b = Batch('house%d' % seed); w, dep, H = 8.4, 8.0, 5.9; wl = d['siding']; tr = d[trimc]; sty = dict(win=rnd.choice(('sash', 'grid', 'casement')), lintel='flat', frame=tr); m2 = plain('c_white', 0xf4f1ea, 0.6)
    b.bz(-0.1, w + 0.1, -0.1, dep + 0.1, 0, 0.45, d['trimd'], 0.02)
    for off, a, ln in (((0, 0, 0), 0, w), ((w, B.T, 0), 90, dep - 2 * B.T), ((w, dep, 0), 180, w), ((0, dep - B.T, 0), -90, dep - 2 * B.T)):
        b.at(off, a); B.facade(b, d, ln, 1, wl, rnd, sty, z0=0.0 if a else 0.0, litp=0.7, step=2.6, bays=3 if a == 0 else 2); B.facade(b, d, ln, 1, wl, rnd, sty, z0=2.75, litp=0.6, step=2.6); b.at()
    [b.box((sx * w, sy * dep, H / 2 + 0.1), (0.22, 0.22, H), m2, 0.02) for sx in (0, 1) for sy in (0, 1)]; b.bz(2.2, w - 2.2, 2.2, dep - 2.2, 0, H, d['black'], 0)
    rh = 2.9; ov = 0.5; a = math.atan2(rh, w / 2); L = math.hypot(w / 2, rh) + ov; R = rotx(math.pi / 2)
    for y in (0.15, dep - 0.15): b.prism([(0, 0), (w, 0), (w / 2, rh)], 0, 0.3, wl, R=R, off=(0, y + 0.15, H + 0.12))
    o2 = Batch('house_roof%d' % seed)
    for s in (-1, 1): cx = w / 2 + s * (w / 4 + ov * math.cos(a) / 2); cz = H + 0.24 + rh / 2 - ov * math.sin(a) / 2; o2.box((cx, dep / 2, cz), (L, dep + 1.1, 0.16), d['tiles'], 0.03, R=roty(s * a)); [b.box((cx, y, cz - 0.03), (L + 0.05, 0.1, 0.26), m2, 0.01, R=roty(s * a)) for y in (-0.55, dep + 0.55)]
    o2.box((w / 2, dep / 2, H + 0.32 + rh), (0.3, dep + 1.1, 0.12), d['tiles'], 0.04); o2.done(loc, rz, roof, coll='buildings')
    b.cyl((w / 2, -0.16, H + 1.35), 0.42, 0.1, m2, 24, 'y'); b.cyl((w / 2, -0.2, H + 1.35), 0.32, 0.06, d['room_warm2'], 20, 'y'); b.box((w * 0.8, dep * 0.6, H + 2.2), (0.8, 0.8, 3.2), d['brick2']); b.box((w * 0.8, dep * 0.6, H + 3.85), (0.95, 0.95, 0.16), d['trimd'])
    # porch
    px0, px1 = 0.2, w * 0.68; b.bz(px0, px1, -2.1, 0, 0, 0.42, d['wood'], 0.02); [b.box((x, -1.95, 1.75), (0.16, 0.16, 2.6), m2, 0.02) for x in (px0 + 0.15, (px0 + px1) / 2 - 0.9, (px0 + px1) / 2 + 0.7, px1 - 0.15)]; b.box(((px0 + px1) / 2, -1.05, 3.12), (px1 - px0 + 0.5, 2.5, 0.16), m2, 0.02)
    o3 = Batch('porch%d' % seed); o3.box(((px0 + px1) / 2, -1.1, 3.38), (px1 - px0 + 0.7, 2.75, 0.12), d['tiles'], 0.03, R=rotx(0.14)); o3.done(loc, rz, roof, coll='buildings')
    dx = (px0 + px1) / 2 - 0.1; dm = rnd.choice(('frame_r', 'frame_b', 'frame_g')); b.box((dx, -0.08, 1.55), (1.35, 0.16, 2.5), m2, 0.02); b.box((dx, -0.17, 1.5), (1.05, 0.08, 2.2), d[dm], 0.02); b.box((dx, -0.22, 2.2), (0.6, 0.03, 0.5), d['room_warm2'], 0.02); b.ball((dx + 0.4, -0.25, 1.45), 0.045, d['galv'], 8, 5)
    for i in range(2): b.box((dx, -2.3 - 0.3 * i, 0.3 - 0.15 * i), (1.6, 0.35, 0.16), d['trimd'], 0.02)
    for x0, x1 in ((px0 + 0.2, dx - 0.9), (dx + 0.9, px1 - 0.2)): b.box(((x0 + x1) / 2, -1.95, 1.25), (x1 - x0, 0.08, 0.07), m2, 0.01); [b.box((x0 + 0.06 + k * 0.17, -1.95, 0.83), (0.05, 0.05, 0.8), m2, 0) for k in range(int((x1 - x0) / 0.17))]
    # path, picket fence, mailbox
    [b.box((dx + 0.05 * (-1) ** i, -3.1 - 0.62 * i, 0.03), (1.2, 0.54, 0.06), d['trimd'], 0.02, rz=3 * (-1) ** i) for i in range(4)]
    for x0, x1 in ((-0.8, dx - 0.7), (dx + 0.7, w + 0.8)):
        [b.box(((x0 + x1) / 2, -5.4, z), (x1 - x0, 0.05, 0.08), m2, 0.01) for z in (0.3, 0.65)]
        for k in range(int((x1 - x0) / 0.18) + 1): b.box((x0 + 0.18 * k, -5.44, 0.45), (0.09, 0.03, 0.85), m2, 0.01); b.prism([(-0.045, 0), (0.045, 0), (0, 0.07)], 0, 0.03, m2, R=rotx(math.pi / 2), off=(x0 + 0.18 * k, -5.425, 0.875))
    b.box((dx + 1.1, -5.6, 0.6), (0.08, 0.08, 1.2), d['wood']); b.box((dx + 1.1, -5.6, 1.25), (0.22, 0.45, 0.24), d[dm], 0.04); o = b.done(loc, rz, tint, coll='buildings')
    for i in range(6): p = B.world(loc, rz, (rnd.choice((0.2, 0.9, 1.6, w - 1.8, w - 1.1, w - 0.4)), -2.7 if rnd.random() < 0.6 else -4.9, 0)); NA.bush(p, 0.9, rnd.choice(('green', 'red', 'pink', 'yellow', 'white', 'purple')), rnd)
    lamp('POINT', 'porch', B.world(loc, rz, (dx, -1.0, 2.8)), 40, 0xffc98a, 0.12); return o
