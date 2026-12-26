"""The four civic buildings of the third wave: Brickville General, the school, Synergy & Sons and Grandma's house.
Outer shells only; the rooms are hospital.py, school.py, office.py and granny.py, standing in the holes left here."""
import math, random
from mathutils import Vector
from .kit import *
from . import kit, buildings as B, furniture as F, nature as NA, inside as IN, vehicles as V

Z = 0.155
HOS, SCH, OFF, GRA = (-98, 10, 0), (-47, -67, 0), (67, 10, 0), (-47, 61.7, Z)          # corners of the four plots
T = B.T


def skin(b, L, z0, z1, holes, m, y=0.0, t=T):
    """Wall along +x with real rectangular openings (x0, x1, z0, z1)."""
    xs = sorted({0.0, L, *[min(L, max(0.0, q)) for h in holes for q in h[:2]]})
    for a, c in zip(xs, xs[1:]):
        if c - a < 1e-4: continue
        cuts = [(z0, z1)]; q = (a + c) / 2
        for h in holes:
            if h[0] < q < h[1]: cuts = [r for u, v in cuts for r in ((u, min(v, h[2])), (max(u, h[3]), v)) if r[1] - r[0] > 1e-4]
        for u, v in cuts: b.bz(a, c, y, y + t, u, v, m, 0)


def back_room(b, d, x0, x1, z0, z1, m, y0=0.12, y1=2.0):
    """The lit room behind a strip of glass."""
    b.quad([(x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)], m); b.quad([(x0, y0, z1), (x0, y1, z1), (x1, y1, z1), (x1, y0, z1)], d['white']); b.quad([(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)], d['floorw'])
    for x, s in ((x0, 1), (x1, -1)): q = [(x, y0, z0), (x, y0, z1), (x, y1, z1), (x, y1, z0)]; b.quad(q if s > 0 else q[::-1], m)


def lit_(d, rnd, k=0.5):
    r = rnd.random(); return d['room_cool'] if r < k * .45 else d['room_warm2'] if r < k * .85 else d['room_tv'] if r < k else d['room_off']


def ribbon(b, d, L, floors, wall, rnd, frame, accent, z0=B.G, step=1.32, det=True, litp=0.6):
    """Upper floors in long horizontal strips of glass between smooth panels, with a coloured line under every strip."""
    n = max(2, int(round((L - 1.0) / step))); s = (L - 1.0) / n
    for f in range(floors):
        zb = z0 + f * B.FH; za, zc = zb + 0.95, zb + 2.72; b.bz(0, L, 0, T, zb, za, wall, 0); b.bz(0, L, 0, T, zc, zb + B.FH, wall, 0); b.bz(0, 0.5, 0, T, za, zc, wall, 0); b.bz(L - 0.5, L, 0, T, za, zc, wall, 0)
        b.quad([(0.5, 0.12, za), (L - 0.5, 0.12, za), (L - 0.5, 0.12, zc), (0.5, 0.12, zc)], d['glass']); i = 0
        while i < n:
            k = min(n - i, rnd.choice((1, 2, 2, 3))); m = lit_(d, rnd, litp); a, c = 0.5 + s * i, 0.5 + s * (i + k); back_room(b, d, a + 0.01, c - 0.01, za - 0.3, zc + 0.25, m)
            if det:
                q = rnd.randint(0, 3); x = (a + c) / 2 + rnd.uniform(-.2, .2)
                if q == 0: b.box((x, 0.32, zc - 0.55), (s * 0.94, 0.02, 1.1), d['cur'][rnd.choice((0, 2, 4))], 0)
                elif q == 1: b.cyl((x, 0.8, za), 0.14, 0.3, d['pot'], 10); b.ball((x, 0.8, za + 0.42), 0.3, plain('c_leafy', 0x3f8f45, 0.7), 8, 5)
                elif q == 2: [b.box((x + .16 * j - .3, 1.86, za + .5), (.1, .2, .3 + .12 * (j % 3)), rnd.choice(d['cur']), 0) for j in range(5)]
                else: b.box((x, 1.2, zc + 0.2), (0.9, 0.3, 0.05), glow('c_shoplamp', 0xfff0d2, 9, 2.0, body=(1, 1, 1)), 0)
            i += k
        for i in range(n + 1): b.box((0.5 + s * i, 0.06, (za + zc) / 2), (0.06, 0.14, zc - za), frame, 0.008)
        for z in (za + 0.03, zc - 0.03, za + 0.62): b.box((L / 2, 0.06, z), (L - 1.0, 0.13, 0.05), frame, 0.006)
        if det: b.bz(0.0, L, -0.05, 0.02, za - 0.3, za - 0.12, accent, 0.008); b.bz(0.3, L - 0.3, -0.16, 0.05, za - 0.05, za, d['white'], 0.008)


def curtainwall(b, d, L, floors, wall, rnd, frame, accent, z0=B.G, step=1.55, det=True, litp=0.62):
    """Glass tower skin: panes from slab to slab, dark spandrels, thin upright fins."""
    n = max(2, int(round((L - 0.6) / step))); s = (L - 0.6) / n; sp = plain('civ_span', 0x34414c, 0.12, metal=0.4, coat=0.6)
    b.bz(0, 0.3, 0, T, z0, z0 + floors * B.FH, wall, 0); b.bz(L - 0.3, L, 0, T, z0, z0 + floors * B.FH, wall, 0); lamp_ = glow('civ_tube', 0xeaf6ff, 6, 1.5, body=(1, 1, 1))
    for f in range(floors):
        zb = z0 + f * B.FH; b.bz(0.3, L - 0.3, 0.03, 0.16, zb, zb + 0.72, sp, 0); b.quad([(0.3, 0.1, zb + 0.72), (L - 0.3, 0.1, zb + 0.72), (L - 0.3, 0.1, zb + B.FH), (0.3, 0.1, zb + B.FH)], d['glass']); i = 0
        while i < n:
            k = min(n - i, rnd.choice((1, 2, 3))); a, c = 0.3 + s * i, 0.3 + s * (i + k); back_room(b, d, a + 0.01, c - 0.01, zb + 0.4, zb + B.FH - 0.14, lit_(d, rnd, litp), 0.17); i += k
            if det: b.box(((a + c) / 2, 1.0, zb + B.FH - 0.2), ((c - a) * 0.7, 0.22, 0.05), lamp_, 0); x = rnd.uniform(a + 0.5, c - 0.4); b.box((x, 1.1, zb + 0.95), (1.1, 0.6, 0.06), d['white'], 0); b.box((x, 1.2, zb + 1.2), (0.5, 0.05, 0.34), d['black'], 0); b.box((x + .1, 1.75, zb + 1.1), (0.5, 0.1, 0.62), d['cur'][rnd.randrange(5)], 0.03)
        for i in range(n + 1): b.box((0.3 + s * i, 0.01, zb + B.FH / 2), (0.055, 0.2 if i % 2 else 0.3, B.FH), frame if i % 2 else accent, 0)
        for z in (zb + 0.72, zb + 2.62): b.box((L / 2, 0.06, z), (L - 0.6, 0.12, 0.05), frame, 0)


def modern_top(b, d, L, H, wall, frame):
    b.bz(0, L, 0, T, H, H + 0.75, wall, 0); b.bz(-0.12, L + 0.12, -0.14, T, H + 0.55, H + 0.8, frame, 0.02)


# ------------------------------------------------------------------ hospital
def plus(b, x, y, z, s, m, t=0.12, a=0.3): b.bz(x - s, x + s, y - t, y, z - s * a, z + s * a, m, 0.02); b.bz(x - s * a, x + s * a, y - t - 0.004, y + 0.001, z - s, z + s, m, 0.02)


def hospital():
    d = B.MATS or B.MATS.update(B.M()) or B.MATS; w, dep = 18.0, 13.0; teal = plain('civ_teal', 0x1597a5, 0.35, coat=0.3); wh = plain('civ_white', 0xf2f7f9, 0.5, coat=0.15, bump=0.05); gt = glow('civ_plus', 0x18b4c4, 7, 0.35)
    B.SHOPS['hospital'] = (' ', 0xf4f9fb, 0x0f7f8d, 'frame_w', None)
    up = lambda b, d, L, fl, W, rnd, st, det: ribbon(b, d, L, fl, wh, rnd, d['frame_w'], teal, det=det)
    def extra(b, d):
        b.bz(w / 2 - 2.6, w / 2 + 2.6, -2.5, 0.0, 3.12, 3.32, wh, 0.03); b.bz(w / 2 - 2.64, w / 2 + 2.64, -2.54, -2.44, 3.05, 3.36, teal, 0.02); [b.cyl((w / 2 + s * 2.35, -2.2, 1.6), 0.07, 3.05, d['galv'], 16) for s in (-1, 1)]; [b.cyl((w / 2 + s * 1.2, -1.2, 3.11), 0.13, 0.03, glow('c_shoplamp', 0xfff0d2, 9, 2.0, body=(1, 1, 1)), 18) for s in (-1, 1)]          # canopy at the door
        x, z = w - 2.6, B.G + 3 * B.FH + 1.1; b.bz(x - 1.55, x + 1.55, -0.1, 0.35, z - 1.35, z + 1.75, wh, 0.03); b.bz(x - 1.62, x + 1.62, -0.14, 0.4, z + 1.7, z + 1.84, teal, 0.02); plus(b, x, -0.1, z + 0.18, 0.98, gt)
        b.bz(0.0, 0.5, -0.12, 0.02, 0.1, B.G + 3 * B.FH + 0.7, teal, 0.02)
        for i in range(9): b.bz(w * .1 + 1.2 * i, w * .1 + 1.2 * i + 0.9, 3.0, 4.4, B.G + 3 * B.FH + 0.05, B.G + 3 * B.FH + 0.6, d['galv'], 0.02) if i < 5 else None
    o = B.building('hospital', HOS, 0, w, 3, ['hospital'], 'stucco', 0xf4f8fa, 'frame_w', 0, dep=dep, seed=61, hollow=dict(shops=[0], door=(15.2, 16.8, 2.75)), up=up, extra=extra)
    text('BRICKVILLE GENERAL', (HOS[0] + w / 2, HOS[1] - 2.44, 3.64), 0.5, glow('civ_name', 0x0f8f9d, 6, 0.3), 0, 0.05, c='buildings', bevel=0.006)
    # ambulance bay beside it: canopy on four posts, ramp, lit letters
    b = Batch('ambulance_bay'); x0, x1 = w + 0.15, w + 8.6; b.bz(x0, x1, 0.6, 9.4, 3.55, 3.85, wh, 0.03); b.bz(x0 - 0.02, x1 + 0.05, 0.55, 0.68, 3.45, 4.35, teal, 0.02); b.bz(x1 - 0.08, x1 + 0.05, 0.6, 9.4, 3.45, 4.35, teal, 0.02)
    for x in (x1 - 0.5,):
        for y in (1.0, 5.0, 9.0): b.cyl((x, y, 1.78), 0.13, 3.56, wh, 18); b.cyl((x, y, 0.5), 0.17, 1.0, plain('kerb_y', 0xe8b01e, 0.7, bump=0.3), 18); b.cyl((x, y, 0.5), 0.172, 0.25, d['black'], 18)
    conc = pbr('drive', 'brushed_concrete', 0.45, tint=0xcfc8ba, grey=True, dirt=0.35, wet=True, ground=True); red = plain('civ_red', 0xd8402f, 0.5); b.bz(x0 + 0.3, x1 - 0.2, -4.0, 9.6, 0.0, Z + 0.012, conc, 0); [b.bz(a, a + 0.12, -3.6, 9.0, Z, Z + 0.018, red, 0) for a in (x0 + 1.2, x1 - 1.5)]
    [b.bz(x0 + 1.0 + 2.9 * i, x0 + 2.8 + 2.9 * i, 3.0, 6.6, 3.5, 3.56, glow('civ_tube', 0xeaf6ff, 6, 1.5, body=(1, 1, 1)), 0) for i in range(3)]
    b.bz(w + 0.0, w + 0.06, 3.6, 6.2, 0.0, 2.75, d['galv'], 0.01); [b.bz(w + 0.06, w + 0.09, 3.7 + 1.22 * i, 4.86 + 1.22 * i, 0.16, 2.6, teal, 0.01) for i in range(2)]; [b.bz(w + 0.09, w + 0.1, 4.0 + 1.22 * i, 4.56 + 1.22 * i, 1.3, 2.2, d['room_cool'], 0) for i in range(2)]; b.done(HOS, 0, coll='buildings')
    text('EMERGENCY', (HOS[0] + (x0 + x1) / 2, HOS[1] + 0.5, 3.9), 0.66, glow('civ_em', 0xff4a3a, 7, 1.2), 0, 0.04, c='buildings', bevel=0.006)
    for i in range(2): lamp('SPOT', 'em', (HOS[0] + x0 + 2.4 + 3.6 * i, HOS[1] + 4.8, 3.4), 90, 0xe6f4ff, 0.2, 130)
    B.FOOT.append((HOS[0] + x0, HOS[0] + x1, HOS[1] - 3, HOS[1] + 9.6)); return o


def ambulance():
    """The town's ambulance, parked under its canopy with the nose to the avenue."""
    v = V.car('van', 0xf6f8f8, (HOS[0] + 22.4, HOS[1] + 4.7, Z + 0.0195), -90, seed=81, lights=False, label=('AMBULANCE', 0xd8402f)); bpy.context.view_layer.update()
    P = [q.matrix_world @ Vector(c) for q in [v, *v.children_recursive] if q.type == 'MESH' for c in q.bound_box]; lo, hi = [min(p[i] for p in P) for i in range(3)], [max(p[i] for p in P) for i in range(3)]; cx = (lo[0] + hi[0]) / 2; b = Batch('ambulance_bar'); y = lo[1] + 0.36 * (hi[1] - lo[1]); z = hi[2] + 0.004
    b.box((cx, y, z + 0.03), (1.36, 0.3, 0.06), B.MATS['black'], 0.01); [b.box((cx + s * 0.45, y, z + 0.13), (0.42, 0.26, 0.15), glow('civ_sir' + 'rb'[s > 0], 0xff3020 if s < 0 else 0x3a7aff, 7, 1.6), 0.03) for s in (-1, 1)]; b.box((cx, y, z + 0.12), (0.4, 0.24, 0.12), B.MATS['white'], 0.02)
    o = b.done(coll='vehicles'); return v


# ------------------------------------------------------------------ office tower
def office():
    d = B.MATS or B.MATS.update(B.M()) or B.MATS; w, dep, fl = 13.4, 14.0, 7; lime = plain('civ_lime', 0xa6d62e, 0.35, coat=0.3); st = plain('civ_alu', 0xaeb6bc, 0.3, metal=0.7, bump=0.06); B.SHOPS['office'] = (' ', 0x23292f, 0xa6d62e, 'frame_k', None)
    up = lambda b, d, L, n, W, rnd, sty, det: curtainwall(b, d, L, n, st, rnd, st, lime, det=det)
    def extra(b, d): b.bz(w / 2 - 2.2, w / 2 + 2.2, -2.0, 0.0, 3.1, 3.24, st, 0.02); [b.bar((w / 2 + s * 1.9, -1.85, 3.24), (w / 2 + s * 1.9, -0.05, 4.4), 0.02, st, 8) for s in (-1, 1)]; b.bz(w / 2 - 2.24, w / 2 + 2.24, -2.05, -1.98, 3.05, 3.3, lime, 0.01)
    o = B.building('office', OFF, 0, w, fl, ['office'], 'stone', 0xc4ccd2, 'frame_k', 0, dep=dep, seed=62, hollow=dict(shops=[0], door=(10.9, 12.1, 2.75)), up=up, extra=extra)
    H = B.G + fl * B.FH; lg = glow('civ_syn', 0xa6d62e, 6, 0.4); text('SYNERGY', (OFF[0] + w / 2, OFF[1] + 0.12, H + 1.55), 1.35, lg, 0, 0.08, c='buildings', bevel=0.01); text('SYNERGY & SONS', (OFF[0] + w / 2, OFF[1] - 1.96, 3.5), 0.42, lg, 0, 0.05, c='buildings', bevel=0.005)
    q = Batch('synergy_rack'); [q.bar((OFF[0] + 1.6 + 1.27 * i, OFF[1] + 0.32, H + 0.1), (OFF[0] + 1.6 + 1.27 * i, OFF[1] + 0.32, H + 2.0), 0.035, d['metal'], 8) for i in range(9)]; [q.bar((OFF[0] + 1.5, OFF[1] + 0.3, H + z), (OFF[0] + w - 1.5, OFF[1] + 0.3, H + z), 0.03, d['metal'], 8) for z in (1.2, 1.9)]; q.done(coll='buildings'); return o


# ------------------------------------------------------------------ school
SW, SD = 20.0, 14.0
SWIN = [(12.95, 14.85), (15.05, 16.95), (17.15, 19.05)]; SSIDE = [(1.6, 3.5), (4.0, 5.9), (6.4, 8.3), (10.7, 12.6)]          # windows of the classroom: front (x) and side (y)


def big_window(b, d, x0, x1, z0, z1, rnd, frame, real, litp=0.6):
    """Schoolhouse window: many small panes, lower row opens."""
    w, h = x1 - x0, z1 - z0; k = Batch('scrap') if real else b; back_room(k, d, x0 - 0.25, x1 + 0.25, z0 - 0.4, z1 + 0.3, lit_(d, rnd, litp), T - 0.06)
    if not real: b.box(((x0 + x1) / 2, 1.9, z0 + 0.7), (w * 0.7, 0.05, 0.7), rnd.choice(d['cur']), 0); [b.box((x0 + 0.3 + 0.3 * i, 0.5, z0 + 0.1), (0.16, 0.12, 0.2 + 0.08 * (i % 3)), rnd.choice(d['cur']), 0) for i in range(int(w / 0.34))]
    b.quad([(x0, T - 0.06, z0), (x1, T - 0.06, z0), (x1, T - 0.06, z1), (x0, T - 0.06, z1)], d['shopglass' if real else 'glass']); y = T - 0.09
    for x in (x0 + 0.04, x1 - 0.04): b.box((x, y, (z0 + z1) / 2), (0.08, 0.1, h), frame, 0.008)
    for z in (z0 + 0.04, z1 - 0.04): b.box(((x0 + x1) / 2, y, z), (w, 0.1, 0.08), frame, 0.008)
    n = max(2, int(round(w / 0.62))); [b.box((x0 + w * i / n, y, (z0 + z1) / 2), (0.045, 0.07, h - 0.1), frame, 0) for i in range(1, n)]; [b.box(((x0 + x1) / 2, y, z0 + h * q), (w - 0.1, 0.065, 0.04), frame, 0) for q in (0.34, 0.68)]
    b.box(((x0 + x1) / 2, -0.05, z0 - 0.06), (w + 0.26, 0.4, 0.12), d['trim'], 0.01); b.box(((x0 + x1) / 2, -0.03, z1 + 0.14), (w + 0.3, 0.12, 0.28), d['trim'], 0.01); b.box(((x0 + x1) / 2, -0.06, z1 + 0.16), (0.26, 0.16, 0.36), d['trim'], 0.01)


def school():
    d = B.MATS or B.MATS.update(B.M()) or B.MATS; rnd = random.Random(63); b = Batch('school'); W = d['brick']; tr = d['trim']; fr = plain('civ_blue', 0x2b6fc4, 0.35, coat=0.3); G, FH = 4.0, 3.5; H = G + FH; w, dep = SW, SD; cx = w / 2; loc, rz = SCH, 180
    sill, head_ = 0.95, 3.15; left = [(w - q, w - p) for p, q in SWIN]; front = [(a, c, sill, head_) for a, c in SWIN + left]; DW = 3.2; por = (cx - DW / 2, cx + DW / 2, 0.0, 3.35)
    skin(b, w, 0, G, front + [por], W); [big_window(b, d, a, c, z0, z1, rnd, fr, a > cx) for a, c, z0, z1 in front]
    ups = [(x - 0.8, x + 0.8, G + 0.85, G + 2.85) for x in [1.6 + 2.0 * i for i in range(3)] + [w - 1.6 - 2.0 * i for i in range(3)] + [cx - 1.2, cx + 1.2]]; skin(b, w, G, H + 0.9, ups, W); [big_window(b, d, a, c, z0, z1, rnd, fr, False) for a, c, z0, z1 in ups]
    for off, a, L, side in (((w, T, 0), 90, dep - 2 * T, 'E'), ((w, dep, 0), 180, w, 'N'), ((0, dep - T, 0), -90, dep - 2 * T, 'W')):
        b.at(off, a)
        low = [(p - T, q - T, sill, head_) for p, q in SSIDE] if side == 'E' else [(w - 11.1, w - 8.9, 0, 2.75)] if side == 'N' else [(1.4 + 2.6 * i, 3.3 + 2.6 * i, sill, head_) for i in range(4)]
        hi = [(1.2 + 2.5 * i, 2.9 + 2.5 * i, G + 0.85, G + 2.85) for i in range(int((L - 1.5) / 2.5))]; skin(b, L, 0, G, low, W); skin(b, L, G, H + 0.9, hi, W); [big_window(b, d, p, q, u, v, rnd, fr, side == 'E') for p, q, u, v in low if u > 0]; [big_window(b, d, p, q, u, v, rnd, fr, False) for p, q, u, v in hi]
        b.box((L / 2, -0.06, G), (L, 0.22, 0.24), tr); b.box((L / 2, -0.12, H + 0.72), (L, 0.4, 0.2), tr); b.box((L / 2, -0.05, 0.3), (L, 0.12, 0.6), d['trimd'], 0.01) if side != 'N' else None; b.at()
    b.box((cx, -0.08, G), (w + 0.1, 0.3, 0.26), tr); b.box((cx, -0.14, H + 0.72), (w + 0.4, 0.46, 0.22), tr); b.box((cx, -0.06, H + 0.46), (w + 0.16, 0.2, 0.16), tr); [b.bz(p, q, -0.1, 0.0, 0, 0.6, d['trimd'], 0.01) for p, q in ((0, cx - 2.35), (cx + 2.35, w))]
    for x in (0.2, w - 0.2, 7.55, 12.45): [b.box((x, -0.03, 0.75 + 0.62 * i), (0.4 if i % 2 else 0.52, 0.09, 0.3), tr, 0.012) for i in range(int((H - 0.6) / 0.62))]
    # portico: two brick piers, stone lintel with the name, steps are flush so that wheels and wide feet get in
    for s in (-1, 1): b.bz(*sorted((cx + s * 1.62, cx + s * 2.3)), -1.7, 0.0, 0, 3.5, W, 0.01); b.box((cx + s * 1.96, -0.85, 0.25), (0.8, 1.84, 0.5), tr, 0.02); b.box((cx + s * 1.96, -0.85, 3.42), (0.82, 1.86, 0.2), tr, 0.02); b.box((cx + s * 1.96, -1.78, 2.35), (0.16, 0.16, 0.34), d['frame_k'], 0.02); b.ball((cx + s * 1.96, -1.8, 2.14), 0.09, glow('c_bulb', 0xffd9a0, 25, 0.0, body=(1, 0.95, 0.85)), 12, 8)
    b.bz(cx - 2.5, cx + 2.5, -1.85, 0.0, 3.5, 4.5, tr, 0.03); b.bz(cx - 2.65, cx + 2.65, -2.0, 0.05, 4.5, 4.66, tr, 0.03); b.prism([(cx - 2.6, 4.66), (cx + 2.6, 4.66), (cx, 5.75)], 0.0, 1.7, tr, R=rotx(math.pi / 2), off=(0, 0.0, 0)); b.cyl((cx, -1.74, 5.05), 0.3, 0.1, fr, 28, 'y')
    # recessed doors: frame and side lights round the double leaf of the interior
    yd = 1.05; gl = d['shopglass']; dw = B.ENTRY_W
    for s in (-1, 1):
        xs = cx + s * DW / 2; b.bz(*sorted((xs, xs + s * 0.12)), 0.0, yd + 0.05, 0, 3.35, fr, 0.01); xd = cx + s * (dw / 2 + 0.06); b.box((xd, yd, 1.7), (0.12, 0.12, 3.3), fr, 0.01); b.quad([(min(xd, xs), yd, 0.1), (max(xd, xs), yd, 0.1), (max(xd, xs), yd, 3.3), (min(xd, xs), yd, 3.3)], gl)
    b.box((cx, yd, 2.72), (DW, 0.12, 0.1), fr); b.quad([(cx - dw / 2, yd, 2.77), (cx + dw / 2, yd, 2.77), (cx + dw / 2, yd, 3.3), (cx - dw / 2, yd, 3.3)], gl); b.bz(cx - DW / 2, cx + DW / 2, 0.0, yd + 0.1, 3.3, 3.42, fr, 0); b.box((cx, yd / 2 - 0.1, 0.106), (DW - 0.02, yd + 0.2, 0.028), d['trimd'], 0)
    b.bz(0.0, cx - DW / 2, -0.12, T, 0, 0.1, d['trimd'], 0.02); b.bz(cx + DW / 2, w, -0.12, T, 0, 0.1, d['trimd'], 0.02)
    # inside of the shell: slab, dark core behind the closed half and the upper floor, party wall
    b.bz(T, w - T, T, dep - T, 3.76, 3.96, d['trimd'], 0); b.bz(2.3, 7.3, 2.4, dep - 2.4, 0.05, 3.7, d['black'], 0); b.bz(2.3, w - 2.3, 2.4, dep - 2.4, G, H, d['black'], 0); b.bz(0.05, w - 0.05, 0.05, dep - 0.05, H - 0.1, H + 0.04, d['roof'], 0); b.bz(T, 7.4, T, 2.4, 0.02, 0.06, d['floorw'], 0); [b.bz(p, q, -0.02, T + 0.02, H + 0.88, H + 1.0, tr, 0.01) for p, q in ((-0.05, w + 0.05),)]
    # clock and bell tower
    t = 1.75; cy = 2.2; zt = H + 0.04; b.bz(cx - t, cx + t, cy - t, cy + t, zt, zt + 3.3, W, 0); [b.box((cx + sx * t, cy + sy * t, zt + 1.65), (0.42, 0.42, 3.3), tr, 0.02) for sx in (-1, 1) for sy in (-1, 1)]; b.box((cx, cy, zt + 3.36), (2 * t + 0.8, 2 * t + 0.8, 0.26), tr)
    for a in range(4):
        b.at((cx, cy, zt + 1.95), R=rotz(a * math.pi / 2)); y = -t - 0.03; b.cyl((0, y, 0), 0.98, 0.1, tr, 40, 'y'); b.cyl((0, y - 0.06, 0), 0.84, 0.04, glow('clockface', 0xfff2d8, 1.6, 0.1), 40, 'y'); [b.box((0.7 * math.sin(k * math.pi / 6), y - 0.085, 0.7 * math.cos(k * math.pi / 6)), (0.05, 0.02, 0.12 if k % 3 else 0.2), d['black'], 0, R=roty(k * math.pi / 6)) for k in range(12)]
        b.box((-0.17, y - 0.1, 0.12), (0.06, 0.02, 0.46), d['black'], 0, R=roty(-0.95)); b.box((0.0, y - 0.115, 0.3), (0.045, 0.02, 0.66), d['black'], 0); b.cyl((0, y - 0.12, 0), 0.06, 0.04, d['copper'], 14, 'y'); b.at()
    zb = zt + 3.5; [b.box((cx + sx * 1.25, cy + sy * 1.25, zb + 0.95), (0.3, 0.3, 1.9), d['white'], 0.02) for sx in (-1, 1) for sy in (-1, 1)]; [b.box((cx, cy + s * 1.25, zb + 0.55), (2.3, 0.08, 0.1), d['white'], 0.01) for s in (-1, 1)]; [b.box((cx + s * 1.25, cy, zb + 0.55), (0.08, 2.3, 0.1), d['white'], 0.01) for s in (-1, 1)]; b.smooth_lathe((cx, cy, zb + 0.5), [(0.62, 0), (0.6, 0.1), (0.45, 0.5), (0.36, 0.85), (0.15, 1.05), (0.001, 1.1)], plain('bell', 0xc79a3a, 0.3, metal=0.9), 26); b.bar((cx - 1.2, cy, zb + 1.66), (cx + 1.2, cy, zb + 1.66), 0.05, d['metal'], 8)
    b.box((cx, cy, zb + 1.98), (3.3, 3.3, 0.18), d['white'], 0.02); p = [(cx + sx * 1.6, cy + sy * 1.6, zb + 2.07) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; [b.tri([p[i], p[(i + 1) % 4], (cx, cy, zb + 4.1)], d['copper']) for i in range(4)]; b.bar((cx, cy, zb + 4.0), (cx, cy, zb + 5.1), 0.035, d['metal'], 8); b.prism([(0, 0), (0.75, 0.16), (0, 0.32)], -0.012, 0.012, plain('f_yellow', 0xf5b81c, 0.4), R=rotx(math.pi / 2), off=(cx + 0.03, cy, zb + 4.6))
    for x, y in ((3.5, 7), (15.5, 8.5)): b.box((x, y, H + 0.6), (1.6, 1.3, 1.1), d['galv'], 0.03); b.cyl((x, y, H + 1.17), 0.5, 0.05, d['metal'], 18)
    o = b.done(loc, rz, 0xb0523a, coll='buildings'); text('BRICKVILLE SCHOOL', B.world(loc, rz, (cx, -1.88, 4.0)), 0.42, plain('civ_let', 0x1f3a5f, 0.4), rz, 0.03, c='buildings', bevel=0.004)
    P = [B.world(loc, rz, q) for q in ((0, 0, 0), (w, dep, 0))]; B.FOOT.append((P[1][0], P[0][0], P[1][1], P[0][1])); B.FOOT.append((-72.4, -45.2, -67, -62))
    for s in (-1, 1): lamp('POINT', 'school_por', B.world(loc, rz, (cx + s * 1.5, -2.2, 2.2)), 40, 0xffcf92, 0.1)
    lamp('SPOT', 'school_clock', B.world(loc, rz, (cx, -5.0, 1.0)), 420, 0xffd9a8, 0.2, 40, aim=B.world(loc, rz, (cx, 0, H + 2)))
    for s in (-1, 1): lamp('SPOT', 'school_up', B.world(loc, rz, (cx + s * 6.2, -3.2, 0.4)), 200, 0xffcf96, 0.15, 95, aim=B.world(loc, rz, (cx + s * 6.2, 0, 6)))
    return o


def schoolyard():
    """Front lawn with low fence, flagpole and sign; side playground with slide, swings and hopscotch; the yellow bus at the kerb."""
    d = B.MATS; IN.mats(); rnd = random.Random(64); lawn = bpy.data.materials['lawn']; w = SW; Wd = lambda x, y, z=0.0: B.world(SCH, 180, (x, y, z)); b = Batch('schoolyard'); wh = d['white']; M = [0xe63946, 0xffb703, 0x2ec4b6, 0x3a86c8, 0x8ac926]; C = [plain('civ_play%d' % i, c, 0.35, coat=0.35) for i, c in enumerate(M)]
    for x0, x1 in ((0.2, 7.4), (12.6, 19.8)): b.bz(x0, x1, -4.35, -0.75, 0.1, Z + 0.035, lawn, 0); [b.bz(*q, 0.1, Z + 0.06, d['trimd'], 0.01) for q in ((x0 - 0.1, x1 + 0.1, -4.45, -4.35), (x0 - 0.1, x1 + 0.1, -0.75, -0.65), (x0 - 0.1, x0, -4.35, -0.75), (x1, x1 + 0.1, -4.35, -0.75))]
    for x0, x1 in ((-0.6, 7.4), (12.6, 26.0)):                                    # low white railings along the pavement
        [b.bz(x0, x1, -4.62, -4.58, z, z + 0.05, wh, 0.004) for z in (Z + 0.25, Z + 0.72)]; n = int((x1 - x0) / 0.16); [b.box((x0 + (x1 - x0) * i / n, -4.6, Z + 0.45), (0.035, 0.035, 0.8), wh, 0) for i in range(n + 1)]; [b.box((x, -4.6, Z + 0.52), (0.12, 0.12, 1.04), wh, 0.01) for x in (x0, x1)]
    x = 16.4; b.lathe((x, -3.4, Z), [(0.24, 0), (0.24, 0.22), (0.06, 0.4), (0.04, 7.2)], d['galv'], 14); b.ball((x, -3.4, Z + 7.26), 0.1, plain('f_yellow', 0xf5b81c, 0.4), 12, 8); fm = plain('civ_flag', 0x2b6fc4, 0.8, bump=0.2); fm2 = plain('civ_flag2', 0xffd23f, 0.8, bump=0.2)
    FP = lambda u, v: (x - 0.05 - 1.9 * u, -3.4 + 0.12 * math.sin(6.5 * u + v) * (0.3 + u), Z + 7.05 - 1.2 * v - 0.18 * u * u)
    for v0, v1, m in ((0, .34, fm), (.34, .66, fm2), (.66, 1, fm)): Gd = [[FP(u, v) for u in np.linspace(0, 1, 15)] for v in np.linspace(v0, v1, 5)]; b.grid(Gd, m); b.grid([r[::-1] for r in Gd], m)
    # marquee with changing letters
    for s in (-1, 1): b.box((3.6 + s * 1.3, -3.3, Z + 0.7), (0.34, 0.42, 1.4), d['brick2'], 0.01)
    b.bz(2.1, 5.1, -3.46, -3.14, Z + 0.95, Z + 2.5, plain('civ_blue', 0x2b6fc4, 0.35, coat=0.3), 0.03); b.bz(2.0, 5.2, -3.5, -3.1, Z + 2.5, Z + 2.62, wh, 0.02)
    # playground at the side of the classroom (local x 20.6 .. 25.8): rubber floor, slide, swings, hopscotch
    b.bz(20.5, 25.9, -4.2, 12.0, 0.1, Z + 0.03, pbr('i_rubber', 'rubber_tiles', 0.6, tint=0x3a3d43, grey=True, dirt=0.15, rough=0.9) if 'i_rubber' in bpy.data.materials else d['roof'], 0); mat_ = plain('civ_mat', 0x4f9fc0, 0.85, bump=0.4); b.bz(20.7, 25.7, -4.0, 11.8, Z + 0.03, Z + 0.045, mat_, 0)
    q = (23.6, 4.4); [b.bar((q[0] + sx * 0.55, q[1] + sy * 0.55, Z), (q[0] + sx * 0.55, q[1] + sy * 0.55, Z + 2.7), 0.05, C[1], 12) for sx in (-1, 1) for sy in (-1, 1)]; b.box((*q, Z + 1.55), (1.2, 1.2, 0.08), C[3], 0.01); b.prism([(-0.8, 0), (0.8, 0), (0, 0.7)], -0.75, 0.75, C[0], R=rotx(math.pi / 2), off=(q[0], q[1], Z + 2.7)); [b.box((q[0] + s * 0.58, q[1], Z + 1.95), (0.05, 1.1, 0.65), C[2], 0.02) for s in (-1, 1)]
    [b.bar((q[0] - 0.4, q[1] + 0.62 + 0.11 * (5 - i), Z + 0.28 * i + 0.1), (q[0] + 0.4, q[1] + 0.62 + 0.11 * (5 - i), Z + 0.28 * i + 0.1), 0.025, C[1], 8) for i in range(6)]; [b.bar((q[0] + s * 0.42, q[1] + 1.25, Z), (q[0] + s * 0.42, q[1] + 0.62, Z + 1.75), 0.035, C[1], 8) for s in (-1, 1)]
    S = [(q[1] - 0.6 - 2.9 * t, Z + 1.6 - 1.42 * (t ** 0.85 if t < 0.85 else 0.87 + (t - 0.85) * 0.35)) for t in np.linspace(0, 1, 15)]; b.grid([[(q[0] - 0.36, y, z) for y, z in S], [(q[0] + 0.36, y, z) for y, z in S]], C[0]); b.grid([[(q[0] + 0.36, y, z - 0.03) for y, z in S], [(q[0] - 0.36, y, z - 0.03) for y, z in S]], C[0])
    for s in (-1, 1): [b.bar((q[0] + s * 0.38, a[0], a[1] + 0.08), (q[0] + s * 0.38, c[0], c[1] + 0.08), 0.05, C[0], 8) for a, c in zip(S, S[1:])]
    [b.bar((x_, 8.6 + s * 0.9, Z), (x_, 8.6, Z + 2.5), 0.05, C[2], 12) for x_ in (21.2, 25.2) for s in (-1, 1)]; b.bar((21.1, 8.6, Z + 2.5), (25.3, 8.6, Z + 2.5), 0.055, C[2], 12)
    for i, x_ in enumerate((22.4, 24.0)): [b.bar((x_ + s * 0.22, 8.6, Z + 2.46), (x_ + s * 0.22, 8.6 + 0.12 * i, Z + 0.55), 0.012, d['galv'], 6) for s in (-1, 1)]; b.box((x_, 8.6 + 0.12 * i, Z + 0.53), (0.52, 0.24, 0.05), C[3 * i], 0.015)
    pw = bpy.data.materials['paint_w'] if 'paint_w' in bpy.data.materials else wh
    for i, (hx, n) in enumerate(((0, 1), (0, 2), (0, 3), (-.27, 4), (.27, 5), (0, 6), (-.27, 7), (.27, 8))):
        row = (0, 1, 2, 3, 3, 4, 5, 5)[i]; u, v = 23.2 + hx, -3.3 + 0.55 * row; [b.box(c, s_, pw, 0) for c, s_ in (((u, v - 0.25, Z + 0.047), (0.53, 0.03, 0.004)), ((u, v + 0.25, Z + 0.047), (0.53, 0.03, 0.004)), ((u - 0.25, v, Z + 0.047), (0.03, 0.5, 0.004)), ((u + 0.25, v, Z + 0.047), (0.03, 0.5, 0.004)))]
    b.done(SCH, 180, coll='street'); [text(str(n), Wd(23.2 + hx, -3.3 + 0.55 * row, Z + 0.05), 0.3, pw, 180, 0.001, rx=0, c='street') for hx, n, row in ((0, 1, 0), (0, 2, 1), (0, 3, 2), (-.27, 4, 3), (.27, 5, 3), (0, 6, 4), (-.27, 7, 5), (.27, 8, 5))]
    from .streets import pic as spic
    spic('sch_marquee', Wd(3.6, -3.47, Z + 1.73), 2.8, 1.31, 180); lamp('SPOT', 'marquee', Wd(3.6, -4.4, 0.4), 60, 0xfff0d8, 0.1, 90, aim=Wd(3.6, -3.4, 1.9))
    cells = [Wd(x0 + i + 0.5, -3.9 + j) [:2] for x0 in (0.4, 12.8) for i in range(7) for j in range(4) if not (x0 < 5 and 1 <= i <= 4 and j < 2)]; NA.grass(cells, Z + 0.035, rnd)
    for x_, y_ in ((1.2, -1.85), (6.5, -1.85), (13.5, -1.85), (18.8, -1.85)): NA.bush(Wd(x_, y_, Z + 0.10), 0.8, ('white', 'yellow', 'red', 'yellow')[int(x_) % 4], rnd)
    F.rack(Wd(6.4, -3.6, Z + 0.036), 0); F.bike(Wd(6.1, -3.6, Z + 0.036), 90, 0xff4d4d, 6); F.bike(Wd(6.7, -3.6, Z + 0.036), 90, 0x3fc1c9, -6)
    V.car('bus', 0xf5b400, (-79.0, -56.35, 0), 0, seed=82, lights=False, label=None)


# ------------------------------------------------------------------ Grandma's house
GW, GD, GH, GF = 11.0, 11.0, 3.1, 0.30          # width, depth, height of the rooms, floor above the pavement
GDOOR = (4.55, 5.95)                             # front door
GWIN = dict(S=[(1.25, 3.25), (7.55, 9.35)], W=[(1.0, 2.3), (7.7, 9.3)], E=[(2.3, 3.7), (6.6, 8.2)], N=[(2.2, 3.6)])          # x or y of the openings


def cottage_window(b, d, a, c, z0, z1, frame, box=None, rnd=random, shut=None):
    """Double sash with glazing bars, shutters and a flower box; a real room is behind it."""
    w, h = c - a, z1 - z0; x = (a + c) / 2; y = T - 0.1; b.quad([(a, y + 0.02, z0), (c, y + 0.02, z0), (c, y + 0.02, z1), (a, y + 0.02, z1)], d['shopglass']); n = 2 if w > 1.5 else 1
    for u in (a + 0.04, c - 0.04, *([x] if n > 1 else [])): b.box((u, y, (z0 + z1) / 2), (0.08, 0.1, h), frame, 0.008)
    for z in (z0 + 0.04, z1 - 0.04, z0 + h * 0.5): b.box((x, y, z), (w, 0.09, 0.07), frame, 0.008)
    for i in range(n): u = a + w * (i + 0.5) / n; b.box((u, y, z0 + h * 0.75), (0.028, 0.05, h * 0.5), frame, 0)
    for u, v, p, q in ((a - 0.11, a, z0 - 0.02, z1 + 0.13), (c, c + 0.11, z0 - 0.02, z1 + 0.13), (a - 0.17, c + 0.17, z1, z1 + 0.14), (a - 0.2, c + 0.2, z0 - 0.1, z0)): b.bz(u, v, -0.05 if p > z0 - 0.05 else -0.14, 0.02, p, q, frame, 0.01)
    if shut:
        for s, u in ((-1, a - 0.13), (1, c + 0.13)): v = u + s * 0.46; lo, hi = sorted((u, v)); b.bz(lo, hi, -0.07, -0.01, z0, z1 + 0.08, shut, 0.012); [b.box(((lo + hi) / 2, -0.078, z0 + 0.12 + 0.085 * i), (0.34, 0.012, 0.05), shut, 0, R=rotx(0.35)) for i in range(int((h - 0.12) / 0.085))]
        None
    if box: B.flowerbox(b, dict(d, frame_g=box), x, z0 - 0.14, w, rnd)


def granny():
    d = B.MATS or B.MATS.update(B.M()) or B.MATS; rnd = random.Random(65); b = Batch('granny'); w, dep, H = GW, GD, GF + GH + 0.25; loc, rz = GRA, -90; wh = d['white']; wl = d['siding']; gr = plain('civ_sage', 0x6f9a72, 0.45, coat=0.15); pk = plain('civ_rose', 0xc9607c, 0.45, coat=0.15); lace = plain('civ_lace', 0xfdf8ec, 0.6)
    b.bz(-0.1, w + 0.1, -0.1, dep + 0.1, 0, GF - 0.06, d['stone'], 0.02); zs, zt = GF + 0.85, GF + 2.45
    for side, off, a, L in (('S', (0, 0, 0), 0, w), ('E', (w, T, 0), 90, dep - 2 * T), ('N', (w, dep, 0), 180, w), ('W', (0, dep - T, 0), -90, dep - 2 * T)):
        f = {'S': lambda p, q: (p, q), 'E': lambda p, q: (p - T, q - T), 'N': lambda p, q: (w - q, w - p), 'W': lambda p, q: (dep - T - q, dep - T - p)}[side]; b.at(off, a); hs = [(*f(p, q), zs, zt) for p, q in GWIN[side]]
        skin(b, L, GF - 0.06, H, hs + ([(*GDOOR, GF - 0.06, GF + 2.55)] if side == 'S' else []), wl); [cottage_window(b, d, *h, wh, pk if side == 'S' else None, rnd, gr if side in 'SW' else None) for h in hs]; b.at()
    [b.box((sx * w, sy * dep, H / 2 + 0.1), (0.24, 0.24, H), wh, 0.02) for sx in (0, 1) for sy in (0, 1)]; b.bz(T, w - T, T, dep - T, GF + GH + 0.03, GF + GH + 0.2, d['trimd'], 0)
    # steep gable with scalloped bargeboards, a round attic window
    rh = 3.5; ov = 0.55; a = math.atan2(rh, w / 2); L = math.hypot(w / 2, rh) + ov; [b.prism([(0, 0), (w, 0), (w / 2, rh)], 0, 0.3, wl, R=rotx(math.pi / 2), off=(0, y + 0.15, H)) for y in (0.15, dep - 0.15)]; o2 = Batch('granny_roof')
    for s in (-1, 1):
        cx = w / 2 + s * (w / 4 + ov * math.cos(a) / 2); cz = H + 0.12 + rh / 2 - ov * math.sin(a) / 2; o2.box((cx, dep / 2, cz), (L, dep + 1.2, 0.16), d['tiles'], 0.03, R=roty(s * a))
        for y in (-0.6, dep + 0.6):
            b.box((cx, y, cz - 0.04), (L + 0.05, 0.09, 0.26), lace, 0.01, R=roty(s * a))
            for i in range(15): t = (i + 0.5) / 15; b.cyl((w / 2 + s * t * (L - 0.05) * math.cos(a), y, H + 0.0 + rh - t * (L - 0.05) * math.sin(a) - 0.10), 0.16, 0.05, lace, 18, 'y')
    o2.box((w / 2, dep / 2, H + 0.22 + rh), (0.32, dep + 1.2, 0.14), d['tiles'], 0.04); o2.done(loc, rz, 0x9c5a4a, coll='buildings')
    b.cyl((w / 2, -0.02, H + 1.65), 0.6, 0.12, lace, 32, 'y'); b.cyl((w / 2, -0.07, H + 1.65), 0.48, 0.06, d['room_warm2'], 28, 'y'); b.box((w / 2, -0.11, H + 1.65), (0.05, 0.03, 0.96), lace, 0); b.box((w / 2, -0.11, H + 1.65), (0.96, 0.03, 0.05), lace, 0)
    b.box((-0.12, 4.35, (H + 3.2) / 2), (0.7, 1.4, H + 3.2), d['brick2'], 0); b.box((-0.12, 4.35, H + 3.25), (0.86, 1.56, 0.18), d['trimd'], 0.02); [b.cyl((-0.12, 4.35 + q, H + 3.5), 0.13, 0.42, d['pot'], 14) for q in (-0.35, 0.35)]          # chimney of the fireplace
    # porch along the front with turned posts and lace brackets
    x0, x1 = 0.3, w - 0.3; b.bz(x0, x1, -2.2, 0.0, 0, GF - 0.02, d['wood'], 0.02); [b.bz(x0 + 0.02, x1 - 0.02, -2.18 + 0.2 * i, -1.99 + 0.2 * i, GF - 0.03, GF - 0.004, d['wood'], 0.003) for i in range(11)]; b.bz(x0 - 0.15, x1 + 0.15, -2.4, 0.05, GF + 2.72, GF + 2.86, lace, 0.02)
    posts = [x0 + 0.12, 3.75, 6.75, x1 - 0.12]
    for x in posts: b.smooth_lathe((x, -2.05, GF - 0.02), [(0.1, 0), (0.1, 0.3), (0.06, 0.38), (0.085, 0.7), (0.055, 0.95), (0.05, 2.1), (0.08, 2.2), (0.08, 2.72)], lace, 16)
    for p, q in zip(posts, posts[1:]):
        for x, s in ((p, 1), (q, -1)): [b.cyl((x + s * (0.12 + 0.13 * i), -2.05, GF + 2.6 - 0.1 * (2 - i)), 0.075, 0.03, lace, 16, 'y') for i in range(3)]
        if not (p < 5 < q): b.bz(p + 0.06, q - 0.06, -2.08, -2.02, GF + 0.78, GF + 0.85, lace, 0.01); b.bz(p + 0.06, q - 0.06, -2.07, -2.03, GF + 0.1, GF + 0.15, lace, 0); n = int((q - p) / 0.15); [b.bar((p + (q - p) * i / n, -2.05, GF + 0.12), (p + (q - p) * i / n, -2.05, GF + 0.8), 0.018, lace, 8) for i in range(1, n)]
    o3 = Batch('granny_porch'); o3.box((w / 2, -1.2, GF + 3.14), (x1 - x0 + 0.6, 2.9, 0.12), d['tiles'], 0.03, R=rotx(0.17)); o3.done(loc, rz, 0x9c5a4a, coll='buildings')
    dc = sum(GDOOR) / 2; b.bz(dc - 1.0, dc + 1.0, -2.55, -2.2, 0, 0.15, d['trimd'], 0.02); [b.bz(*sorted((dc + s * 0.7, dc + s * 0.84)), -0.06, T, GF - 0.06, GF + 2.55, lace, 0.01) for s in (-1, 1)]; b.bz(dc - 0.9, dc + 0.9, -0.08, T, GF + 2.55, GF + 2.7, lace, 0.01); b.lathe((dc, -0.16, GF + 2.76), [(0.001, -0.16), (0.06, -0.14), (0.08, -0.05), (0.03, 0.02)], glow('c_bulb', 0xffd9a0, 25, 0.0, body=(1, 0.95, 0.85)), 14)
    b.box((dc, -0.75, GF + 0.004), (1.3, 0.75, 0.016), pk, 0.004)
    # porch swing and rocking chair, watering can, milk bottles
    sx = 2.05; [b.bar((sx + s * 0.72, -1.05, GF + 2.7), (sx + s * 0.72, -1.05, GF + 0.62), 0.008, d['metal'], 6) for s in (-1, 1)]; b.box((sx, -1.05, GF + 0.46), (1.6, 0.5, 0.05), lace, 0.012); [b.box((sx - 0.7 + 0.2 * i, -0.82, GF + 0.74), (0.1, 0.03, 0.5), lace, 0.006) for i in range(8)]; b.box((sx, -0.82, GF + 1.0), (1.6, 0.05, 0.08), lace, 0.012); [b.box((sx + s * 0.4, -0.93, GF + 0.68), (0.4, 0.13, 0.38), m, 0.05, R=rotx(-0.25)) for s, m in ((-1, pk), (1, gr))]
    for i in range(3): b.lathe((9.9 + 0.16 * i, -0.35, GF), [(0.05, 0), (0.05, 0.16), (0.025, 0.22), (0.028, 0.27)], wh, 14)
    o = b.done(loc, rz, 0xf0b9c4, coll='buildings'); P = [B.world(loc, rz, q) for q in ((0, 0, 0), (w, dep, 0))]; B.FOOT.append((P[0][0], P[1][0], P[1][1], P[0][1])); lamp('POINT', 'porch', B.world(loc, rz, (dc, -0.9, GF + 2.35)), 40, 0xffc98a, 0.12); [lamp('POINT', 'porch', B.world(loc, rz, (x, -1.0, GF + 2.45)), 14, 0xffc98a, 0.1) for x in (2.0, 9.0)]
    # path, picket fence, letter box, roses
    f = Batch('granny_yard'); [f.box((dc + 0.05 * (-1) ** i, -2.95 - 0.6 * i, 0.03), (1.4, 0.52, 0.06), d['trimd'], 0.02, rz=3 * (-1) ** i) for i in range(5)]
    for u, v in ((-0.1, dc - 1.35), (dc + 1.35, w + 0.1)):
        [f.box(((u + v) / 2, -5.4, z), (v - u, 0.05, 0.08), lace, 0.01) for z in (0.3, 0.65)]
        for k in range(int((v - u) / 0.18) + 1): f.box((u + 0.18 * k, -5.44, 0.45), (0.09, 0.03, 0.85), lace, 0.01); f.prism([(-0.045, 0), (0.045, 0), (0, 0.07)], 0, 0.03, lace, R=rotx(math.pi / 2), off=(u + 0.18 * k, -5.425, 0.875))
    [f.bar((dc + s * 1.35, -5.42, 0), (dc + s * 1.35, -5.42, 2.3), 0.04, lace, 10) for s in (-1, 1)]; A = [(dc + 1.35 * math.cos(q), -5.42, 2.3 + 0.75 * math.sin(q)) for q in np.linspace(0, math.pi, 17)]; [f.pipe([(x, y + dy, z) for x, y, z in A], 0.035, lace, 8) for dy in (-0.12, 0.12)]; lf = plain('c_leafy', 0x3f8f45, 0.7)
    for i, (x, y, z) in enumerate(A): f.ball((x, y, z), 0.13, lf, 8, 6); [f.ball((x + rnd.uniform(-.13, .13), y + rnd.uniform(-.16, .16), z + rnd.uniform(-.08, .15)), 0.055, pk, 8, 5) for _ in range(4)]
    for s in (-1, 1): [(f.ball((dc + s * 1.35 + rnd.uniform(-.05, .05), -5.42, 0.3 + 0.2 * i), 0.1, lf, 8, 5), i % 2 and f.ball((dc + s * 1.35 + rnd.uniform(-.1, .1), -5.53, 0.3 + 0.2 * i), 0.05, pk, 8, 5)) for i in range(10)]
    f.box((dc + 1.9, -5.65, 0.55), (0.08, 0.08, 1.1), lace, 0.01); f.box((dc + 1.9, -5.7, 1.2), (0.26, 0.46, 0.22), pk, 0.03); f.box((dc + 1.9, -5.7, 1.33), (0.3, 0.5, 0.05), gr, 0.02); f.done(loc, rz, coll='buildings'); text('GRANDMA', B.world(loc, rz, (dc + 1.9, -5.94, 1.2)), 0.05, wh, rz, 0.003, c='buildings')
    for i in range(12): NA.bush(B.world(loc, rz, (0.6 + 0.9 * i, -2.75, 0)), 0.55, ('pink', 'red', 'white')[i % 3], rnd) if abs(0.6 + 0.9 * i - dc) > 1.75 else None
    return o


ALL = dict(hospital=hospital, school=school, office=office, granny=granny)


def build():
    hospital(); office(); school(); schoolyard(); granny(); ambulance()
