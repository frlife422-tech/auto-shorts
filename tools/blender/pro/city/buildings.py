"""Buildings with real depth: recessed windows with a small room behind each one, shops you can look into, cornices,
awnings, signs, and roofs with their equipment. A building is made in local metres with its front on y = 0 facing -y
(x from 0 to width, y inwards), then placed with (loc, rz)."""
import math, random
from .kit import *
from .kit import _math, _noise

G = 4.0          # ground floor height (shop), tall enough for a 2.3 m Brutus and a sign
FH = 3.3         # upper floor height
T = 0.3          # wall thickness (= window reveal depth)


def M():
    """Shared city building materials (made once)."""
    d = {}
    d['brick'] = pbr('c_brick', 'red_brick_03', 0.55, objcol=True, grey=True, rough=0.95, nrm=1.2)
    d['brick2'] = pbr('c_brick2', 'painted_brick', 0.5, objcol=True, grey=True, rough=0.9, nrm=1.2)
    d['stucco'] = pbr('c_stucco', 'white_stucco', 0.5, objcol=True, grey=True, rough=0.95, nrm=0.9)
    d['stone'] = pbr('c_stone', 'white_sandstone_bricks', 0.45, objcol=True, grey=True, nrm=1.0)
    d['siding'] = pbr('c_siding', 'weathered_plank_siding', 0.6, objcol=True, grey=True, nrm=0.9, dirt=0.2)
    d['trim'] = pbr('c_trim', 'brushed_concrete', 0.6, tint=0xf3e9d6, grey=True, rough=0.9, nrm=0.6, dirt=0.2)
    d['trimd'] = pbr('c_trimd', 'brushed_concrete', 0.6, tint=0xb9ab95, grey=True, rough=0.9, nrm=0.6, dirt=0.3)
    d['frame_w'] = plain('c_frame_w', 0xf2efe6, 0.45); d['frame_g'] = plain('c_frame_g', 0x1f4d42, 0.35, coat=0.3); d['frame_k'] = plain('c_frame_k', 0x23262b, 0.35, coat=0.3)
    d['frame_r'] = plain('c_frame_r', 0x8d2323, 0.35, coat=0.3); d['frame_b'] = plain('c_frame_b', 0x1f3f73, 0.35, coat=0.3); d['frame_o'] = pbr('c_frame_o', 'kitchen_wood', 1.0, tint=(1.1, 0.8, 0.55), dirt=0.1)
    d['metal'] = plain('c_metal', 0x2a2d31, 0.4, metal=0.6, bump=0.1); d['galv'] = plain('c_galv', 0xa9b0b5, 0.4, metal=0.8, bump=0.15, bscale=25)
    d['roof'] = pbr('c_roof', 'asphalt_02', 0.4, tint=0x6d6a66, grey=True, nrm=0.8); d['tiles'] = pbr('c_tiles', 'clay_roof_tiles_02', 0.45, objcol=True, grey=True, nrm=1.4, dirt_h=0)
    d['copper'] = plain('c_copper', 0x5aa08c, 0.55, metal=0.2, bump=0.2, bscale=8, vary=0.2)
    d['glass'] = pane(); d['shopglass'] = pane('shopglass', (0.96, 0.99, 1.0), 0.03)
    d['wood'] = pbr('c_wood', 'wooden_planks', 0.8, tint=(1.05, 0.85, 0.65), dirt=0.15)
    d['tile_w'] = pbr('c_tile_w', 'long_white_tiles', 0.8, dirt=0.1); d['floor'] = pbr('c_shopfloor', 'interior_tiles', 0.6, dirt=0.05); d['floorw'] = pbr('c_shopfloorw', 'laminate_floor_02', 0.6, dirt=0.05)
    d['white'] = plain('c_white', 0xf4f1ea, 0.6); d['black'] = plain('c_black', 0x141414, 0.5)
    for k, (c, n) in dict(warm=(0xffb055, 0.95), warm2=(0xffc97e, 0.8), cool=(0x9fd0ff, 0.6), tv=(0x5b95ff, 0.8), pink=(0xff86b4, 0.7)).items():
        d['room_' + k] = room_mat('room_' + k, c, n)
    d['room_off'] = room_mat('room_off', 0x5a6270, 0.02)
    d['cur'] = [plain('c_cur%d' % i, c, 0.9, bump=0.2) for i, c in enumerate((0xf5e6cf, 0xe8896b, 0x7fb3a8, 0xf2c14e, 0x8fa9d6))]
    d['pot'] = plain('c_pot', 0xc4643a, 0.8, bump=0.2)
    return d


def room_mat(name, color, night):
    """Inside wall seen through a window: painted wall by day, lit at night, brighter towards the ceiling lamp."""
    if name in bpy.data.materials: return bpy.data.materials[name]
    m = glow(name, color, night, 0.05, body=tuple(0.55 * c + 0.12 for c in lin(color))); nt = m.node_tree; p = nt.nodes['Principled BSDF']
    old = p.inputs['Emission Strength'].links[0].from_socket; pos = nt.nodes.new('ShaderNodeNewGeometry').outputs['Position']
    nt.links.new(_math(nt, 'MULTIPLY', old, _math(nt, 'MULTIPLY_ADD', _noise(nt, 0.9, 2, 0.5, pos), 1.7, 0.1)), p.inputs['Emission Strength'])   # pools of light, not a flat card
    return m


def cornice(b, w, z, m, side=0, deep=0.4, brackets=True):
    """Crown running along the front, with small brackets."""
    b.box((w / 2, -deep / 2 + 0.1, z), (w + 0.2 + deep, deep + 0.2, 0.22), m)
    b.box((w / 2, -deep * 0.3 + 0.1, z - 0.2), (w + deep * 0.6, deep * 0.6 + 0.2, 0.18), m)
    b.box((w / 2, -0.03, z - 0.42), (w + 0.12, 0.16, 0.1), m)
    if brackets:
        n = max(3, int(w / 0.85))
        for i in range(n): b.box((w * (i + 0.5) / n, -deep * 0.32, z - 0.33), (0.13, deep * 0.62, 0.22), m)


def window(b, d, x, z, w, h, rnd, style, frame, litp, sill=True, detail=True, real=False):
    """One window centred at x with its bottom at z, set back in the wall, with the little room behind it.
    real: a furnished interior is behind it, so the little room and the curtains are left out (drawn into a scrap batch,
    which keeps the random sequence and so the look of every other window)."""
    keep = b; b = Batch('scrap') if real else b
    r = rnd.random()
    room = d['room_warm'] if r < litp * 0.5 else d['room_warm2'] if r < litp * 0.75 else d['room_cool'] if r < litp * 0.86 else d['room_tv'] if r < litp * 0.95 else d['room_pink'] if r < litp else d['room_off']
    y0, y1 = T - 0.06, 2.0; x0, x1, z0, z1 = x - w / 2, x + w / 2, z, z + h; e = 0.35
    b.quad([(x1 + e, y1, z0 - 0.4), (x0 - e, y1, z0 - 0.4), (x0 - e, y1, z1 + e), (x1 + e, y1, z1 + e)][::-1], room)
    for xs, fl in ((x0 - e, 1), (x1 + e, -1)):
        q = [(xs, y0, z0 - 0.4), (xs, y1, z0 - 0.4), (xs, y1, z1 + e), (xs, y0, z1 + e)]; b.quad(q if fl < 0 else q[::-1], room)
    b.quad([(x0 - e, y0, z1 + e), (x1 + e, y0, z1 + e), (x1 + e, y1, z1 + e), (x0 - e, y1, z1 + e)][::-1], d['white'])
    b.quad([(x0 - e, y0, z0 - 0.4), (x1 + e, y0, z0 - 0.4), (x1 + e, y1, z0 - 0.4), (x0 - e, y1, z0 - 0.4)], d['wood'])
    if detail:   # something in the room: shelf with books, plant, picture, lamp
        k = rnd.randint(0, 4); px = x + rnd.uniform(-0.3, 0.3) * w
        if k == 0:
            b.box((px, 1.8, z0 + 0.5), (0.9, 0.3, 1.7), d['wood'], 0)
            for i in range(6): b.box((px - 0.32 + 0.13 * i, 1.63, z0 + 0.75), (0.09, 0.06, rnd.uniform(0.25, 0.4)), rnd.choice(d['cur']), 0)
        elif k == 1: b.cyl((px, 1.0, z0 + 0.02), 0.15, 0.3, d['pot'], 10); b.ball((px, 1.0, z0 + 0.42), 0.32, plain('c_leafy', 0x3f8f45, 0.7), 8, 5)
        elif k == 2: b.box((px, 1.96, z0 + h * 0.55), (0.7, 0.05, 0.55), d['frame_k'], 0); b.box((px, 1.93, z0 + h * 0.55), (0.6, 0.02, 0.45), rnd.choice(d['cur']), 0)
        elif k == 3: b.bar((px, 1.2, z1 + e), (px, 1.2, z1 - 0.25), 0.012, d['metal'], 5); b.lathe((px, 1.2, z1 - 0.45), [(0.25, 0), (0.1, 0.22)], glow('c_shade', 0xffd08a, 6, 0.3), 10)
    c = rnd.random(); cm = rnd.choice(d['cur'])
    if c < 0.35:                                       # curtains drawn aside: soft folds
        for s in (-1, 1):
            cw = w * rnd.uniform(0.2, 0.33)
            for i in range(4): b.cyl((x + s * (w / 2 - cw * (i + 0.5) / 4), y0 + 0.13 + 0.02 * (i % 2), z + h / 2), cw / 7, h, cm, 6)
    elif c < 0.6:                                      # roller blind part way down
        bh = h * rnd.uniform(0.2, 0.6); b.box((x, y0 + 0.1, z1 - bh / 2), (w, 0.02, bh), cm, 0); b.box((x, y0 + 0.1, z1 - bh), (w, 0.035, 0.035), d['white'], 0)
    b = keep; b.quad([(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)], d['shopglass' if real else 'glass'])
    f = 0.07; yb = y0 - 0.03
    for bx, bz, bw, bh in ((x0 + f / 2, z + h / 2, f, h), (x1 - f / 2, z + h / 2, f, h), (x, z0 + f / 2, w, f), (x, z1 - f / 2, w, f)): b.box((bx, yb, bz), (bw, 0.09, bh), frame, 0.008)
    if style == 'sash': b.box((x, yb, z + h * 0.52), (w - 2 * f, 0.08, 0.05), frame, 0); b.box((x, yb, z + h * 0.76), (0.03, 0.06, h * 0.45), frame, 0)
    elif style == 'grid':
        b.box((x, yb, z + h / 2), (0.05, 0.08, h - 2 * f), frame, 0)
        for t in (0.35, 0.68): b.box((x, yb, z + h * t), (w - 2 * f, 0.06, 0.03), frame, 0)
    elif style == 'casement': b.box((x, yb, z + h / 2), (0.08, 0.09, h - 2 * f), frame, 0); b.box((x, yb, z + h * 0.74), (w - 2 * f, 0.07, 0.04), frame, 0)
    if sill: b.box((x, -0.06, z0 - 0.05), (w + 0.3, 0.42, 0.1), d['trim'])


def lintel(b, d, x, z, w, kind):
    if kind == 'flat': b.box((x, -0.035, z + 0.13), (w + 0.34, 0.12, 0.24), d['trim'])
    elif kind == 'key': b.box((x, -0.035, z + 0.13), (w + 0.3, 0.12, 0.22), d['trim']); b.box((x, -0.07, z + 0.16), (0.22, 0.16, 0.34), d['trim'])
    elif kind == 'hood':
        b.box((x, -0.09, z + 0.2), (w + 0.45, 0.28, 0.1), d['trim']); b.box((x, -0.04, z + 0.09), (w + 0.25, 0.14, 0.14), d['trim'])
        for s in (-1, 1): b.box((x + s * (w / 2 + 0.1), -0.07, z + 0.03), (0.1, 0.2, 0.26), d['trim'])
    elif kind == 'gable':
        b.box((x, -0.06, z + 0.1), (w + 0.4, 0.2, 0.1), d['trim'])
        b.prism([(-(w + 0.4) / 2, 0), ((w + 0.4) / 2, 0), (0, 0.36)], 0, 0.16, d['trim'], R=rotx(math.pi / 2), off=(x, 0.02, z + 0.15))


def facade(b, d, w, floors, wall, rnd, style, z0=G, litp=0.5, detail=True, bays=None, balcony=False, step=None, real=()):
    """Upper floors of one side: wall pieces around every opening (so the windows are real holes)."""
    n = bays or max(1, int(round((w - 0.8) / (step or 2.3)))); st = (w - 0.6) / n; ww = min(1.25, st * 0.56); wh = 1.75
    for f in range(floors):
        zb = z0 + f * FH; zs = zb + 0.95
        b.bz(0, w, 0, T, zb, zs, wall, 0); b.bz(0, w, 0, T, zs + wh, zb + FH, wall, 0)
        edges = [0.0]
        for i in range(n):
            x = 0.3 + st * (i + 0.5); edges += [x - ww / 2, x + ww / 2]
            window(b, d, x, zs, ww, wh, rnd, style['win'], style['frame'], litp, detail=detail, real=f in real)
            if detail: lintel(b, d, x, zs + wh, ww, style['lintel'] if f < floors - 1 or style['lintel'] != 'gable' else 'key')
            if balcony and detail and f % 2 == 0 and i % 2 == 0: balcony_(b, d, x, zb + 0.55, st * 0.9, rnd)
            elif detail and rnd.random() < 0.16: flowerbox(b, d, x, zs - 0.02, ww, rnd)
            elif detail and rnd.random() < 0.07: ac_box(b, d, x, zs, ww)
        edges.append(w)
        for a, c in zip(edges[0::2], edges[1::2]): b.bz(a, c, 0, T, zs, zs + wh, wall, 0)
        if detail and f and style.get('band'): b.box((w / 2, -0.03, zb), (w, 0.12, 0.14), d['trim'])


def ac_box(b, d, x, z, w):
    b.box((x, -0.2, z + 0.25), (0.75, 0.6, 0.45), d['white'], 0.03)
    for i in range(6): b.box((x, -0.51, z + 0.1 + 0.06 * i), (0.62, 0.02, 0.018), d['metal'], 0)


def flowerbox(b, d, x, z, w, rnd):
    b.box((x, -0.28, z + 0.02), (w + 0.1, 0.26, 0.24), d['frame_g'])
    lf = plain('c_leafy', 0x3f8f45, 0.7); fl = [plain('c_fl%d' % i, c, 0.6) for i, c in enumerate((0xff4f6d, 0xffd23f, 0xff8fd0, 0xffffff, 0x9b5de5))]
    fm = rnd.choice(fl)
    for i in range(int(w / 0.14)):
        px = x - w / 2 + 0.07 + i * 0.14; b.ball((px, -0.28 + rnd.uniform(-0.05, 0.05), z + 0.18), rnd.uniform(0.08, 0.13), lf, 7, 4)
        for _ in range(2): b.ball((px + rnd.uniform(-0.07, 0.07), -0.34 + rnd.uniform(-0.07, 0.07), z + 0.26 + rnd.uniform(-0.03, 0.06)), 0.045, fm, 6, 4)


def balcony_(b, d, x, z, w, rnd):
    b.box((x, -0.5, z), (w, 1.1, 0.14), d['trim'])
    for s in (-1, 1): b.box((x + s * (w / 2 - 0.2), -0.35, z - 0.18), (0.12, 0.7, 0.22), d['trim'])
    m = d['metal']
    b.box((x, -1.0, z + 0.95), (w, 0.05, 0.05), m); [b.box((x + s * (w / 2 - 0.02), -0.5, z + 0.95), (0.05, 1.0, 0.05), m) for s in (-1, 1)]
    for i in range(int(w / 0.13) + 1): b.box((x - w / 2 + 0.02 + i * (w - 0.04) / int(w / 0.13), -1.0, z + 0.5), (0.02, 0.02, 0.86), m, 0)
    for s in (-1, 1):
        for i in range(1, 7): b.box((x + s * (w / 2 - 0.02), -1.0 + i * 0.145, z + 0.5), (0.02, 0.02, 0.86), m, 0)
    b.cyl((x + w * 0.3, -0.75, z + 0.22), 0.16, 0.3, d['pot'], 10); b.ball((x + w * 0.3, -0.75, z + 0.6), 0.3, plain('c_leafy', 0x3f8f45, 0.7), 9, 6)


def awning(b, x, z, w, depth, m1, m2, drop=0.36, n=None):
    """Striped fabric awning with a scalloped valance. Its lowest point is z - drop - 0.12 - a quarter stripe: keep that above 2.55 m, Brutus wears a cap at 2.34."""
    n = n or max(4, int(w / 0.42)); s = w / n
    for i in range(n):
        m = m1 if i % 2 == 0 else m2; xa, xb = x - w / 2 + i * s, x - w / 2 + (i + 1) * s
        b.quad([(xa, -depth, z - drop), (xb, -depth, z - drop), (xb, 0, z), (xa, 0, z)], m); b.quad([(xb, -depth, z - drop - 0.012), (xa, -depth, z - drop - 0.012), (xa, 0, z - 0.012), (xb, 0, z - 0.012)], m)
        b.box(((xa + xb) / 2, -depth, z - drop - 0.06), (s, 0.022, 0.12), m, 0)
        c, zs, R = (xa + xb) / 2, z - drop - 0.12, s / 2 * 0.985; P = [(c + R * math.cos(math.pi * (1 + k / 10)), zs + R * 0.55 * math.sin(math.pi * (1 + k / 10))) for k in range(11)]
        for (xp, zp), (xq, zq) in zip(P, P[1:]): b.tri([(c, -depth - 0.006, zs + 0.001), (xp, -depth - 0.006, zp), (xq, -depth - 0.006, zq)], m); b.tri([(c, -depth + 0.006, zs + 0.001), (xq, -depth + 0.006, zq), (xp, -depth + 0.006, zp)], m)
    for e in (-1, 1): b.tri([(x + e * w / 2, 0, z), (x + e * w / 2, 0, z - drop), (x + e * w / 2, -depth, z - drop)][::e], m1)


def signboard(b, d, x, z, w, h, m, frame):
    b.box((x, -0.12, z), (w, 0.24, h), m, 0.03)
    for bx, bz, bw, bh in ((x, z + h / 2, w + 0.12, 0.09), (x, z - h / 2, w + 0.12, 0.09), (x - w / 2, z, 0.09, h), (x + w / 2, z, 0.09, h)): b.box((bx, -0.15, bz), (bw, 0.3, bh), frame)


def goosenecks(b, d, x, z, w, n):
    g = glow('c_bulb', 0xffd9a0, 25, 0.0, body=(1, 0.95, 0.85)); out = []
    for i in range(n):
        px = x - w / 2 + w * (i + 0.5) / n
        b.pipe([(px, -0.05, z), (px, -0.35, z + 0.16), (px, -0.62, z + 0.1), (px, -0.68, z - 0.02)], 0.018, d['metal'], 6)
        b.lathe((px, -0.68, z - 0.16), [(0.17, 0), (0.05, 0.13), (0.03, 0.17)], d['frame_k'], 14); b.ball((px, -0.68, z - 0.13), 0.055, g, 8, 5); out.append((px, -0.68, z - 0.2))
    return out


# ------------------------------------------------------------------ what is inside a shop
def interior(b, d, kind, x0, x1, rnd, depth=4.2):
    """Shop interior seen from the street: floor, walls, ceiling lamps, counter, shelves, goods."""
    w = x1 - x0; cx = (x0 + x1) / 2; H = 3.3; y0 = T; y1 = y0 + depth
    wallc = dict(pizza=0xc9523c, market=0xf4f1e2, bakery=0xf6cfc4, barber=0xe9eef0, books=0x3c6e63, gym=0x3a3f47, laundry=0xbfe3ea, toys=0xf7c948, cafe=0xd9b48f, police=0xdfe6ee, bank=0xe9dfc8, flowers=0xdcefd6, pet=0xa8dcd1, record=0x5b3a6e).get(kind, 0xe8dcc8)
    wm = plain('in_wall_' + kind, wallc, 0.8, bump=0.1); fl = d['floor'] if kind in ('market', 'laundry', 'barber', 'pizza', 'police', 'bank') else d['floorw']
    b.quad([(x0, y1, 0.1), (x0, y1, H), (x1, y1, H), (x1, y1, 0.1)][::-1], wm)
    b.quad([(x0, y0, 0.1), (x0, y1, 0.1), (x0, y1, H), (x0, y0, H)][::-1], wm); b.quad([(x1, y0, 0.1), (x1, y1, 0.1), (x1, y1, H), (x1, y0, H)], wm)
    b.quad([(x0, y0, 0.12), (x1, y0, 0.12), (x1, y1, 0.12), (x0, y1, 0.12)], fl); b.quad([(x0, y0, H), (x1, y0, H), (x1, y1, H), (x0, y1, H)][::-1], d['white'])
    b.box((cx, y1 - 0.03, 0.2), (w, 0.06, 0.16), d['white'])                        # skirting
    lampm = glow('c_shoplamp', 0xfff0d2, 9, 2.0, body=(1, 1, 1))
    for i in range(max(2, int(w / 2.4))):
        lx = x0 + w * (i + 0.5) / max(2, int(w / 2.4))
        if kind in ('market', 'laundry', 'gym', 'police', 'pet'): b.box((lx, y0 + depth * 0.5, H - 0.05), (0.3, 2.4, 0.08), lampm)
        else: b.bar((lx, y0 + 1.6, H), (lx, y0 + 1.6, H - 0.7), 0.012, d['metal'], 5); b.lathe((lx, y0 + 1.6, H - 0.95), [(0.24, 0), (0.09, 0.2), (0.04, 0.28)], d['frame_k'], 14); b.ball((lx, y0 + 1.6, H - 0.92), 0.09, lampm, 10, 6)
    cols = [plain('good%d' % i, c, 0.45) for i, c in enumerate((0xe63946, 0xf4a261, 0x2a9d8f, 0x457b9d, 0xe9c46a, 0x8ac926, 0xff70a6, 0xffffff, 0x6a4c93, 0x1982c4))]

    def shelves(sx, sy, sw, levels, goods, h0=0.45, dh=0.5, dep=0.4, face=-1, book=False):
        b.box((sx, sy + 0.02 * -face, h0 + dh * levels / 2 - 0.1), (sw, 0.04, dh * levels + 0.3), d['wood'], 0)
        for k in range(levels):
            z = h0 + k * dh; b.box((sx, sy + face * dep / 2, z), (sw, dep, 0.04), d['wood'], 0); x = sx - sw / 2 + 0.06
            while x < sx + sw / 2 - 0.1:
                g = rnd.uniform(0.03, 0.055) if book else rnd.uniform(0.09, 0.2); hh = rnd.uniform(0.2, 0.36) if book else rnd.uniform(0.14, 0.34); gm = rnd.choice(goods)
                if rnd.random() < 0.94:
                    if not book and rnd.random() < 0.35: b.cyl((x + g / 2, sy + face * dep * 0.62, z + 0.02 + hh / 2), g * 0.45, hh, gm, 8)
                    else: b.box((x + g / 2, sy + face * dep * 0.6, z + 0.02 + hh / 2), (g * 0.94, dep * 0.5, hh), gm, 0)
                x += g

    def counter(sx, sy, sw, m, top):
        b.box((sx, sy, 0.6), (sw, 0.6, 0.96), m); b.box((sx, sy, 1.1), (sw + 0.12, 0.72, 0.07), top)
    if kind == 'pizza':
        counter(cx + w * 0.12, y0 + 2.6, w * 0.55, d['tile_w'], d['wood']); b.box((cx + w * 0.2, y1 - 0.55, 1.4), (2.2, 1.0, 2.6), d['brick2']); b.cyl((cx + w * 0.2, y1 - 1.06, 1.35), 0.45, 0.06, d['black'], 18, 'y')
        b.box((cx + w * 0.2, y1 - 1.1, 1.18), (0.7, 0.04, 0.2), glow('c_oven', 0xff7a1a, 14, 6))
        ck = plain('checkcloth', 0xd8333a, 0.8)
        for tx in (x0 + 0.9, x0 + 2.5):
            b.cyl((tx, y0 + 0.95, 0.86), 0.48, 0.05, ck, 20); b.cyl((tx, y0 + 0.95, 0.48), 0.05, 0.74, d['metal'], 8); b.cyl((tx, y0 + 0.95, 0.91), 0.22, 0.03, d['white'], 18); b.cyl((tx, y0 + 0.95, 0.935), 0.19, 0.025, cols[1], 18); b.bar((tx + 0.3, y0 + 0.8, 0.88), (tx + 0.3, y0 + 0.8, 1.12), 0.035, cols[2], 8)
        b.box((x0 + 1.6, y1 - 0.05, 1.9), (2.2, 0.06, 1.1), d['black']); [b.box((x0 + 1.5, y1 - 0.09, 2.25 - 0.16 * i), (rnd.uniform(1.0, 1.7), 0.01, 0.04), d['white'], 0) for i in range(5)]
    elif kind == 'market':
        for r_ in range(max(2, int(w / 2.6))):
            shelves(x0 + 1.2 + r_ * 2.6, y0 + 2.6, 1.9, 4, cols, dh=0.45)
        shelves(cx, y1 - 0.1, w - 0.6, 5, cols, dh=0.5)
        for i in range(max(3, int(w / 1.5))):     # fruit crates by the glass
            fx = x0 + 0.8 + i * 1.4
            if fx > x1 - 0.6: break
            b.box((fx, y0 + 0.65, 0.6), (1.1, 0.7, 0.5), d['wood']); fm = plain('fruit%d' % (i % 4), (0xe63946, 0xff9f1c, 0x7cb518, 0xffd60a)[i % 4], 0.35, coat=0.3)
            for a in range(6):
                for c in range(4): b.ball((fx - 0.42 + a * 0.17, y0 + 0.4 + c * 0.17, 0.9 + rnd.uniform(0, 0.04)), 0.085, fm, 8, 5)
    elif kind in ('bakery', 'cafe'):
        counter(cx, y0 + 2.4, w * 0.62, plain('c_ctr_' + kind, 0xe07a8b if kind == 'bakery' else 0x35524a, 0.5), d['trim']); shelves(cx, y1 - 0.1, w * 0.8, 3, cols if kind == 'cafe' else [plain('bread%d' % i, c, 0.7) for i, c in enumerate((0xc98a4b, 0xe0b070, 0xa9672f))], h0=1.2, dh=0.6)
        for lv, z in enumerate((0.55, 0.95)):     # window display
            b.box((cx, y0 + 0.55 + 0.15 * lv, z), (w * 0.8, 0.4, 0.04), d['white'])
            for i in range(int(w * 0.8 / 0.5)):
                px = cx - w * 0.4 + 0.25 + i * 0.5; b.cyl((px, y0 + 0.55 + 0.15 * lv, z + 0.04), 0.17, 0.03, d['white'], 14); b.cyl((px, y0 + 0.55 + 0.15 * lv, z + 0.12), 0.12, 0.13, cols[(i * 3 + lv) % 10], 14); b.ball((px, y0 + 0.55 + 0.15 * lv, z + 0.22), 0.04, cols[0], 8, 5)
    elif kind == 'barber':
        for i in range(max(2, int(w / 2.2))):
            px = x0 + 1.2 + i * 2.1
            if px > x1 - 0.7: break
            b.box((px, y1 - 0.04, 1.75), (1.2, 0.06, 1.4), d['frame_o']); b.box((px, y1 - 0.08, 1.75), (1.05, 0.02, 1.25), plain('mirror', 0xdfe8ee, 0.04, metal=1.0)); b.box((px, y1 - 0.25, 1.0), (1.3, 0.4, 0.06), d['trim'])
            cm = plain('chair_red', 0xb3202c, 0.35, coat=0.4); yy = y0 + 2.3; b.cyl((px, yy, 0.3), 0.28, 0.08, d['galv'], 16); b.cyl((px, yy, 0.45), 0.07, 0.3, d['galv'], 10); b.box((px, yy, 0.7), (0.62, 0.62, 0.18), cm, 0.05); b.box((px, yy - 0.32, 1.12), (0.6, 0.14, 0.75), cm, 0.05)
            for s in (-1, 1): b.box((px + s * 0.34, yy, 0.92), (0.08, 0.5, 0.07), d['galv'])
    elif kind == 'books':
        shelves(cx, y1 - 0.1, w - 0.4, 6, cols, h0=0.35, dh=0.46, book=True); [shelves(xs, y0 + 2.5, 1.6, 4, cols, h0=0.3, dh=0.42, book=True) for xs in (x0 + 1.2, x1 - 1.2)]
        b.box((cx, y0 + 0.7, 0.5), (w * 0.6, 0.7, 0.7), d['wood'])
        for i in range(int(w * 0.6 / 0.32)): b.box((cx - w * 0.3 + 0.2 + i * 0.32, y0 + 0.65, 1.02), (0.22, 0.05, 0.32), cols[i % 10], 0, R=rotx(math.radians(-14)))
    elif kind == 'gym':
        for i in range(max(2, int(w / 2.6))):     # treadmills facing the street + rack with coloured plates behind
            px = x0 + 1.3 + i * 2.4
            if px > x1 - 0.8: break
            b.box((px, y0 + 1.3, 0.26), (0.8, 1.7, 0.2), d['black']); [b.box((px + s * 0.36, y0 + 0.6, 0.85), (0.06, 0.08, 1.2), d['galv']) for s in (-1, 1)]; b.box((px, y0 + 0.55, 1.5), (0.8, 0.12, 0.36), d['black']); b.box((px, y0 + 0.62, 1.53), (0.5, 0.02, 0.22), glow('c_tread', 0x38b6ff, 5, 2.5))
        b.box((cx, y1 - 0.4, 1.0), (w * 0.7, 0.1, 0.08), d['galv']); b.box((cx, y1 - 0.4, 1.7), (w * 0.7, 0.1, 0.08), d['galv'])
        for z in (1.0, 1.7):
            for i in range(int(w * 0.7 / 0.5)): b.cyl((cx - w * 0.35 + 0.3 + i * 0.5, y1 - 0.5, z + 0.2), 0.2, 0.1, cols[(i + int(z)) % 6], 16, 'x')
        b.box((cx, y1 - 0.02, 2.65), (w * 0.8, 0.02, 0.35), plain('gymstripe', 0xe63329, 0.5), 0)
    elif kind == 'laundry':
        for row in (0, 1):
            for i in range(int((w - 0.4) / 0.95)):
                px = x0 + 0.7 + i * 0.95; z = 0.62 + row * 1.0; b.box((px, y1 - 0.45, z), (0.88, 0.8, 0.94), d['white'], 0.04); b.cyl((px, y1 - 0.87, z - 0.03), 0.3, 0.06, d['galv'], 20, 'y'); b.cyl((px, y1 - 0.9, z - 0.03), 0.23, 0.04, cols[(i + row) % 5], 20, 'y'); b.box((px, y1 - 0.87, z + 0.36), (0.7, 0.02, 0.12), d['frame_b'], 0)
        b.box((cx, y0 + 1.3, 0.5), (w * 0.6, 0.45, 0.08), cols[1]); [b.box((cx + s * w * 0.25, y0 + 1.3, 0.3), (0.06, 0.4, 0.36), d['metal']) for s in (-1, 1)]
    elif kind == 'toys':
        shelves(cx, y1 - 0.1, w - 0.4, 5, cols, dh=0.5); b.box((cx, y0 + 0.75, 0.35), (w * 0.85, 0.9, 0.4), cols[3])
        for i in range(int(w / 1.1)):           # teddy bears, balls and towers in the window
            px = x0 + 0.8 + i * 1.05
            if px > x1 - 0.5: break
            fm = plain('teddy%d' % (i % 3), (0xb5764a, 0xf2d6b3, 0xff8fab)[i % 3], 0.95, bump=0.4)
            if i % 3 == 0:
                b.ball((px, y0 + 0.7, 0.82), 0.27, fm, 12, 8); b.ball((px, y0 + 0.66, 1.2), 0.2, fm, 12, 8); [b.ball((px + s * 0.15, y0 + 0.66, 1.37), 0.07, fm, 8, 5) for s in (-1, 1)]; [b.ball((px + s * 0.07, y0 + 0.47, 1.24), 0.022, d['black'], 6, 4) for s in (-1, 1)]; b.ball((px, y0 + 0.48, 1.14), 0.06, d['white'], 8, 5)
            elif i % 3 == 1: b.ball((px, y0 + 0.7, 0.8), 0.25, cols[i % 6], 16, 10)
            else: [b.cyl((px, y0 + 0.7, 0.62 + 0.15 * k), 0.27 - 0.05 * k, 0.13, cols[k], 16) for k in range(5)]
    elif kind == 'flowers':
        for i in range(int(w / 0.6)):
            for r_ in range(2):
                px = x0 + 0.5 + i * 0.6; b.cyl((px, y0 + 0.5 + r_ * 0.7, 0.35 + 0.3 * r_), 0.17, 0.42, d['galv'], 12)
                for k in range(9): b.ball((px + rnd.uniform(-0.18, 0.18), y0 + 0.5 + r_ * 0.7 + rnd.uniform(-0.15, 0.15), 0.72 + 0.3 * r_ + rnd.uniform(-0.05, 0.12)), 0.08, cols[(i * 2 + r_) % 10] if k % 3 else plain('c_leafy', 0x3f8f45, 0.7), 7, 4)
        counter(cx, y0 + 2.8, w * 0.5, d['wood'], d['trim'])
    elif kind == 'record':
        for i in range(int(w / 1.5)):
            px = x0 + 0.9 + i * 1.4; b.box((px, y0 + 1.6, 0.7), (1.2, 0.8, 0.3), d['wood']); [b.box((px - 0.5 + 0.08 * k, y0 + 1.6, 0.95), (0.03, 0.6, 0.34), cols[(k + i) % 10], 0) for k in range(13)]; b.box((px, y0 + 1.6, 0.35), (0.9, 0.5, 0.45), d['metal'])
        for i in range(int(w / 0.7)): b.cyl((x0 + 0.5 + i * 0.7, y1 - 0.05, 2.2 + 0.35 * (i % 2)), 0.26, 0.03, d['black'], 20, 'y'); b.cyl((x0 + 0.5 + i * 0.7, y1 - 0.08, 2.2 + 0.35 * (i % 2)), 0.09, 0.03, cols[i % 10], 14, 'y')
    else:                                          # office-like: police, bank
        counter(cx, y0 + 2.6, w * 0.7, plain('c_ctr_off', 0x2f4a6b if kind == 'police' else 0x6b4a2b, 0.45), d['trim']); b.box((cx, y1 - 0.04, 2.1), (w * 0.4, 0.05, 1.0), d['frame_b' if kind == 'police' else 'frame_g'])
        for i in range(3): b.box((x0 + 0.8 + i * 0.7, y0 + 1.0, 0.5), (0.55, 0.5, 0.08), cols[3]); b.box((x0 + 0.8 + i * 0.7, y0 + 1.25, 0.8), (0.55, 0.06, 0.55), cols[3])


SHOPS = {   # kind: (sign text, sign colour, letter colour, frame, awning colours)
    'pizza': ("TONY'S PIZZA", 0xb3201f, 0xffe9b8, 'frame_g', (0xd8262c, 0xfff4e3)), 'market': ('BRICK MART', 0x1b8a4b, 0xffffff, 'frame_w', (0x1f9d55, 0xffffff)),
    'bakery': ('SWEET CRUMBS', 0xf48fb1, 0xffffff, 'frame_w', (0xf7a6c1, 0xfff6ee)), 'barber': ('SHARP CUTS', 0x173a63, 0xffffff, 'frame_r', None),
    'books': ('PAGE ONE BOOKS', 0x24544a, 0xf7dfa0, 'frame_g', (0x2f6f61, 0xf3e7c9)), 'gym': ('IRON BLOCK GYM', 0x17181b, 0xff3b2f, 'frame_k', None),
    'laundry': ('BUBBLES LAUNDRY', 0x2aa9d2, 0xffffff, 'frame_w', (0x34b3dc, 0xffffff)), 'toys': ('TOY CORNER', 0xf6b21b, 0xd7263d, 'frame_r', (0xf6b21b, 0xe63946)),
    'cafe': ('CORNER CAFE', 0x3b2a20, 0xffe2b0, 'frame_k', (0x35524a, 0xf3e7c9)), 'flowers': ('BLOOM', 0x5c3d78, 0xffe0f0, 'frame_g', (0x8a5fb0, 0xffffff)),
    'record': ('SPIN RECORDS', 0x2b1b3d, 0xff70d0, 'frame_k', None), 'pet': ('WAGS PET SHOP', 0x139a8a, 0xffffff, 'frame_w', (0x18b3a0, 0xfff6e0)),
    'arcade': ('TOKEN EFFORT', 0x24124a, 0xff5ad0, 'frame_k', None),
    'police': ('POLICE', 0x1c3f7a, 0xffffff, 'frame_b', None), 'bank': ('BRICKVILLE BANK', 0xe8dcc0, 0x3a2b1a, 'frame_k', None),
}


ENTRY_W = 2.52       # clear width of the double doors of the real places (Brutus measures 2.23 with his arms down)


def shopfront(b, d, kind, x0, x1, wall, rnd, G=G, real=False):
    """Ground floor of a shop on the front: bulkhead, big panes, recessed door, transom, sign, lamps, awning.
    Returns the positions of its light points (local)."""
    base, *own = kind.split('|'); txt, sc, lc, fr, aw = SHOPS[base]      # 'cafe|MOON BEANS|1a2b3c|ffffff' = a cafe with its own name and colours
    if own: txt, sc, lc = own[0], int(own[1], 16), int(own[2], 16); aw = aw and (sc, 0xfff4e3)
    f = d[fr]; w = x1 - x0; cx = (x0 + x1) / 2; top = 3.05
    pan = plain('c_bulk_' + kind, sc if base not in ('bank', 'gym') else 0x2a2d31, 0.4, coat=0.2)
    dw = ENTRY_W if real else 1.25; zb = 0.12 if real else 0.0; dx = x0 + w * (0.5 if w > 9 else 0.74); gl = d['shopglass']      # a real place has a double door that Brutus walks through front on
    for a, c in ((x0, x0 + 0.35), (x1 - 0.35, x1)): b.bz(a, c, -0.08, T, 0, G, f, 0.02); b.bz(a - 0.02, c + 0.02, -0.12, T, 0.1, 0.55, f, 0.02)
    b.bz(x0, x1, 0, T, top + 0.35, G, wall, 0)
    for a, c in ((x0 + 0.35, dx - dw / 2 - 0.1), (dx + dw / 2 + 0.1, x1 - 0.35)):
        if c - a < 0.4: b.bz(a, c, 0, T, 0.1, top + 0.35, f, 0); continue
        b.bz(a, c, -0.02, T, 0.1, 0.62, pan, 0.02); n = max(1, round((c - a) / 1.9)); s = (c - a) / n
        for i in range(n): b.box((a + s * (i + 0.5), -0.035, 0.36), (s - 0.3, 0.03, 0.3), f, 0.01)
        b.bz(a, c, -0.06, T, 0.6, 0.7, f, 0.02)
        b.quad([(a, 0.1, 0.7), (c, 0.1, 0.7), (c, 0.1, top), (a, 0.1, top)], gl); b.quad([(a, 0.1, top + 0.06), (c, 0.1, top + 0.06), (c, 0.1, top + 0.35), (a, 0.1, top + 0.35)], gl)
        for i in range(n + 1): b.box((a + s * i, 0.09, (0.7 + top + 0.35) / 2), (0.075, 0.13, top + 0.35 - 0.7), f, 0.012)
        b.bz(a, c, 0.02, 0.16, top - 0.03, top + 0.08, f, 0.012)
    yd = 1.05                                      # recessed entrance
    b.quad([(dx - dw / 2 - 0.1, yd, 2.62 + zb), (dx + dw / 2 + 0.1, yd, 2.62 + zb), (dx + dw / 2 + 0.1, yd, top + 0.3), (dx - dw / 2 - 0.1, yd, top + 0.3)], gl)
    for s in (-1, 1):
        xs = dx + s * (dw / 2 + 0.1); b.bz(min(xs, xs + s * 0.05), max(xs, xs + s * 0.05), 0.1, yd, 0.1, 0.62, pan, 0); b.quad([(xs, 0.1, 0.62), (xs, yd, 0.62), (xs, yd, top + 0.3), (xs, 0.1, top + 0.3)], gl); b.box((xs, 0.09, 1.7), (0.1, 0.14, 3.3), f, 0.012); b.box((xs, yd, 1.7), (0.1, 0.1, 3.3), f, 0.012)
    b.box((dx, yd, 2.6 + zb), (dw + 0.2, 0.12, 0.1), f); b.box((dx, yd * 0.5, 0.107), (dw + 0.1, yd + 0.2, 0.03), d['trimd'], 0)
    keep = b; b = Batch('scrap') if real else b        # real: the place behind brings its own door, ceiling and furniture
    for bx, bz, bw, bh in ((dx - dw / 2 + 0.06, 1.35, 0.12, 2.42), (dx + dw / 2 - 0.06, 1.35, 0.12, 2.42), (dx, 0.3, dw, 0.34), (dx, 2.5, dw, 0.12)): b.box((bx, yd, bz), (bw, 0.07, bh), f)
    b.quad([(dx - dw / 2, yd, 0.4), (dx + dw / 2, yd, 0.4), (dx + dw / 2, yd, 2.5), (dx - dw / 2, yd, 2.5)], gl); b.bar((dx + dw * 0.32, yd - 0.09, 1.0), (dx + dw * 0.32, yd - 0.09, 1.6), 0.02, d['galv'], 8)
    b.box((dx, yd - 0.03, 1.95), (0.34, 0.02, 0.2), d['white'], 0.005); b.box((dx, yd - 0.045, 1.95), (0.24, 0.01, 0.07), plain('opensign', 0xd7263d, 0.5), 0)
    b.quad([(x0, 0.3, top + 0.35), (x1, 0.3, top + 0.35), (x1, 4.6, top + 0.35), (x0, 4.6, top + 0.35)], d['white'])
    interior(b, d, base, x0 + 0.1, x1 - 0.1, rnd)
    b = keep
    # sign
    sm = plain('c_sign_' + kind, sc, 0.4, coat=0.3); sw = w - 0.7; sz = G - 0.42
    signboard(b, d, cx, sz, sw, 0.72, sm, f); lights = [] if real else [(cx, 1.6, 2.7, 'in')]
    lum = sum(c * k for c, k in zip(lin(lc), (0.21, 0.72, 0.07)))
    lt = glow('c_let_' + kind, lc, 3.2 if lum > 0.3 else 5.0 if lum > 0.1 else 0.1, 0.25 if lum > 0.1 else 0.0)
    size = min(0.56, (sw - 0.5) / (0.66 * len(txt)))
    b.signs = getattr(b, 'signs', []) + [(txt, (cx, -0.26, sz), size, lt)]
    if base not in ('gym', 'record', 'police', 'hospital', 'office'): lights += [(*p, 'neck') for p in goosenecks(b, d, cx, G + 0.02, sw, max(2, int(sw / 2.6)))]
    if aw:
        m1, m2 = plain('c_aw1_' + kind, aw[0], 0.85, bump=0.3, bscale=300), plain('c_aw2_' + kind, aw[1], 0.85, bump=0.3, bscale=300)
        awning(b, cx, 3.24, w - 0.8, 1.35, m1, m2)
    return lights


def lobby(b, d, x0, x1, wall, rnd, frame, real=False):
    """Residential ground floor: framed entrance with steps and canopy lamp, two windows beside it."""
    w = x1 - x0; cx = (x0 + x1) / 2; dw = ENTRY_W if real else 1.5; [b.bz(a, c, -0.05, T, 0, 0.9, d['trimd'], 0.02) for a, c in (((x0, cx - dw / 2 - 0.15), (cx + dw / 2 + 0.15, x1)) if real else ((x0, x1),))]      # a real doorway has no plinth across it
    seg = [(x0, cx - dw / 2 - 0.15), (cx + dw / 2 + 0.15, x1)]
    for a, c in seg:
        xm = (a + c) / 2; ww = min(1.6, (c - a) * 0.6)
        b.bz(a, xm - ww / 2, 0, T, 0.9, G, wall, 0); b.bz(xm + ww / 2, c, 0, T, 0.9, G, wall, 0); b.bz(xm - ww / 2, xm + ww / 2, 0, T, 2.95, G, wall, 0); b.bz(xm - ww / 2, xm + ww / 2, 0, T, 0.9, 1.15, wall, 0)
        window(b, d, xm, 1.15, ww, 1.8, rnd, 'grid', frame, 0.6, real=real); lintel(b, d, xm, 2.95, ww, 'key')
    b.bz(cx - dw / 2 - 0.15, cx + dw / 2 + 0.15, 0, T, 3.2, G, wall, 0)
    for s in (-1, 1): b.box((cx + s * (dw / 2 + 0.1), -0.12, 1.65), (0.3, 0.42, 3.1), d['trim'])
    b.box((cx, -0.2, 3.3), (dw + 0.8, 0.7, 0.2), d['trim']); b.box((cx, -0.15, 3.48), (dw + 0.5, 0.5, 0.16), d['trim'])
    keep = b; b = Batch('scrap') if real else b
    b.box((cx, 0.22, 1.5), (dw, 0.08, 2.75), frame); [b.box((cx + s * dw * 0.24, 0.17, 1.95), (dw * 0.36, 0.03, 1.5), d['room_warm2'], 0.01) for s in (-1, 1)]; [b.box((cx + s * dw * 0.24, 0.17, 0.7), (dw * 0.36, 0.05, 0.7), frame) for s in (-1, 1)]
    b.box((cx, 0.15, 1.5), (0.03, 0.03, 2.7), d['black'], 0); b.ball((cx + 0.1, 0.13, 1.3), 0.04, d['galv'], 8, 5); b.box((cx, 0.17, 3.02), (dw - 0.2, 0.03, 0.3), d['room_warm'], 0)
    b = keep; real and b.quad([(cx - dw / 2, 0.2, 2.86), (cx + dw / 2, 0.2, 2.86), (cx + dw / 2, 0.2, 3.2), (cx - dw / 2, 0.2, 3.2)], d['shopglass'])
    for i, (dy, z) in enumerate(((-0.75, 0.05), (-0.45, 0.15))): b.box((cx, dy + 0.25, z), (dw + 1.0 - 0.3 * i, 0.9 - 0.3 * i, 0.12), d['trimd'])
    lamp_ = glow('c_bulb', 0xffd9a0, 25, 0.0, body=(1, 0.95, 0.85)); b.box((cx + dw / 2 + 0.55, -0.1, 2.35), (0.16, 0.2, 0.3), d['frame_k']); b.ball((cx + dw / 2 + 0.55, -0.12, 2.2), 0.08, lamp_, 10, 6)
    b.box((cx - dw / 2 - 0.5, -0.03, 1.6), (0.24, 0.04, 0.42), d['galv']); [b.box((cx - dw / 2 - 0.5, -0.055, 1.74 - 0.055 * i), (0.05, 0.02, 0.025), d['black'], 0) for i in range(6)]
    return [(cx + dw / 2 + 0.55, -0.35, 2.2, 'neck')]


def roof(b, d, w, dep, H, rnd, tank=False, garden=False):
    """Flat roof: parapet with coping, stair hut, water tank, AC units, vents, chimney, antenna, pipes."""
    b.bz(0.05, w - 0.05, 0.05, dep - 0.05, H - 0.1, H + 0.02, d['roof'], 0)
    for bx, by, bw, bd in ((w / 2, T / 2, w, T), (w / 2, dep - T / 2, w, T), (T / 2, dep / 2, T, dep), (w - T / 2, dep / 2, T, dep)): b.box((bx, by, H + 0.35), (bw, bd, 0.72), d['trimd'], 0); b.box((bx, by, H + 0.75), (bw + 0.1, bd + 0.1, 0.1), d['trim'])
    b.box((w * 0.72, dep * 0.68, H + 1.25), (2.2, 2.8, 2.5), d['brick2']); b.box((w * 0.72, dep * 0.68, H + 2.55), (2.5, 3.1, 0.14), d['trimd']); b.box((w * 0.72, dep * 0.68 - 1.42, H + 1.05), (0.9, 0.06, 2.0), d['frame_g'])
    for i in range(rnd.randint(1, 3)):
        x, y = w * 0.25 + i * 1.7, dep * rnd.uniform(0.3, 0.5)
        if x > w - 1.5: break
        b.box((x, y, H + 0.55), (1.2, 1.0, 0.95), d['galv'], 0.03); b.cyl((x, y, H + 1.04), 0.38, 0.05, d['metal'], 16); [b.box((x, y - 0.51, H + 0.3 + 0.1 * k), (1.0, 0.02, 0.03), d['metal'], 0) for k in range(6)]
    for i in range(3): x, y = rnd.uniform(1, w - 1), rnd.uniform(dep * 0.75, dep - 0.8); b.cyl((x, y, H + 0.4), 0.09, 0.8, d['galv'], 10); b.lathe((x, y, H + 0.85), [(0.19, 0), (0.03, 0.12)], d['galv'], 12)
    b.box((w * 0.12 + 0.3, dep * 0.8, H + 1.0), (0.8, 0.6, 2.0), d['brick']); b.box((w * 0.12 + 0.3, dep * 0.8, H + 2.05), (0.95, 0.75, 0.14), d['trimd']); [b.cyl((w * 0.12 + 0.3 + s * 0.2, dep * 0.8, H + 2.3), 0.11, 0.4, d['pot'], 10) for s in (-1, 1)]
    ax = w * 0.45; ay = dep * 0.62; b.bar((ax, ay, H), (ax, ay, H + 2.8), 0.025, d['metal'], 6); [b.bar((ax - 0.5 + 0.1 * k, ay, H + 2.7 - 0.22 * k), (ax + 0.5 - 0.1 * k, ay, H + 2.7 - 0.22 * k), 0.012, d['metal'], 5) for k in range(4)]
    if tank:
        tx, ty = w * 0.35, dep * 0.7
        for sx in (-1, 1):
            for sy in (-1, 1): b.bar((tx + sx * 0.9, ty + sy * 0.9, H), (tx + sx * 0.75, ty + sy * 0.75, H + 2.2), 0.07, d['metal'], 6)
        b.box((tx, ty, H + 2.25), (2.2, 2.2, 0.12), d['metal']); b.lathe((tx, ty, H + 2.3), [(1.1, 0), (1.05, 2.0)], d['wood'], 22); [b.lathe((tx, ty, H + 2.45 + 0.55 * k), [(1.115 - 0.013 * k, 0), (1.113 - 0.013 * k, 0.06)], d['metal'], 22, caps=False) for k in range(4)]; b.lathe((tx, ty, H + 4.3), [(1.25, 0), (0.06, 0.85)], d['metal'], 22)
    if garden:
        for i in range(5): b.box((1.2 + i * (w - 2.4) / 4, 0.85, H + 0.3), (1.1, 0.5, 0.5), d['wood']); [b.ball((1.2 + i * (w - 2.4) / 4 + s * 0.3, 0.85, H + 0.72), 0.32, plain('c_leafy', 0x3f8f45, 0.7), 8, 6) for s in (-1, 0, 1)]


STYLES = [dict(win='sash', lintel='flat', band=False), dict(win='grid', lintel='key', band=True), dict(win='casement', lintel='hood', band=False), dict(win='sash', lintel='gable', band=True)]


def building(name, loc, rz, w, floors, shops, wall='brick', tint=0xb5523b, frame='frame_w', style=0, dep=13.0, seed=0, litp=0.5, sides=(True, True), balcony=False, tank=False, garden=False, back=True, hollow=None, up=None, extra=None):
    """A full building. shops = list of shop kinds side by side ('lobby' = residential entrance).
    hollow = dict(shops=[indexes with a real interior], floors=[upper floors with a real home], door=(x0, x1, height) in the back wall)."""
    d = MATS or MATS.update(M()) or MATS; rnd = random.Random(seed or hash(name) % 1000); b = Batch(name); W = d[wall]; H = G + floors * FH; st = dict(STYLES[style], frame=d[frame])
    s = w / len(shops); L = []; hw = hollow or {}; hs, hf = hw.get('shops', ()), hw.get('floors', ())
    for i, k in enumerate(shops):
        L += lobby(b, d, i * s, (i + 1) * s, W, rnd, d['frame_g'], real=i in hs) if k == 'lobby' else shopfront(b, d, k, i * s, (i + 1) * s, W, rnd, real=i in hs)
    b.bz(0, w, -0.12, T, 0, 0.1, d['trimd'], 0.02)
    b.box((w / 2, -0.08, G), (w + 0.1, 0.3, 0.2), d['trim'])
    up(b, d, w, floors, W, rnd, st, True) if up else facade(b, d, w, floors, W, rnd, st, litp=litp, balcony=balcony, real=hf)
    cornice(b, w, H + 0.55, d['trim'], brackets=not up) if not up else b.bz(-0.12, w + 0.12, -0.14, T, H + 0.55, H + 0.8, d[frame], 0.02)
    b.bz(0, w, 0, T, H, H + 0.7, W, 0)
    for s_ in (0, 1) if not up else ():               # corner quoins
        for k in range(int((H - G) / 0.8)):
            q = 0.32 if k % 2 else 0.44; z = G + 0.35 + k * 0.8
            if z < H - 0.2: b.box((q / 2 if s_ == 0 else w - q / 2, -0.025, z), (q, 0.08, 0.36), d['trim'], 0.015)
    # other sides
    for k, (off, a, ln, on) in enumerate((((w, T, 0), 90, dep - 2 * T, sides[1]), ((w, dep, 0), 180, w, back), ((0, dep - T, 0), -90, dep - 2 * T, sides[0]))):
        b.at(off, a)
        if on:
            det = k != 1; dr = hw.get('door') if k == 1 else None
            for a, c, z0 in ([(0, w - dr[1], 0), (w - dr[0], w, 0), (w - dr[1], w - dr[0], dr[2])] if dr else [(0, ln, 0)]): b.bz(a, c, 0, T, z0, G, W, 0); z0 or b.bz(a, c, -0.04, T, 0, 0.7, d['trimd'], 0.02)
            up(b, d, ln, floors, W, rnd, st, det) if up else facade(b, d, ln, floors, W, rnd, st, litp=litp, detail=det, step=3.0, real=hf); b.bz(0, ln, 0, T, H, H + 0.7, W, 0)
            if det: b.box((ln / 2, -0.1, H + 0.55), (ln, 0.35, 0.22), d['trim']); b.box((ln / 2, -0.05, H + 0.3), (ln, 0.2, 0.12), d['trim'])
            b.box((ln - 0.35, -0.09, H / 2), (0.12, 0.12, H), d['galv'], 0.02)
        else: b.bz(0, ln, 0, T, 0, H + 0.7, W, 0)
        b.at()
    if not hs: b.bz(T, w - T, T + 4.4, dep - T, 0, 0.05, d['roof'], 0)
    for f in range(1 if hw.get('high') else 0, floors + 1): b.bz(T, w - T, T + 2.05, dep - T - 2.05, G - 0.02 + f * FH - (0.02 if f else 0), G + 0.1 + f * FH, d['trimd'], 0)     # slabs: no light leaks between floors
    z = (G + 0.1 + FH if hw.get('high') else G + 0.1) if hs else 0.05          # high: a hall two storeys tall, lit by the windows above the shop front
    for f in [*sorted(hf), None]:                     # dark core: nothing is seen through the fake rooms; left out where a home is
        z1 = H - 0.1 if f is None else G - 0.02 + f * FH
        if z1 - z > 0.2: b.bz(2.3, w - 2.3, T + 4.6, dep - 2.4, z, z1, d['black'], 0)
        z = G + 0.1 + ((f or 0) + 1) * FH
    roof(b, d, w, dep, H, rnd, tank, garden); extra and extra(b, d)
    o = b.done(loc, rz, tint); c = [world(loc, rz, p) for p in ((0, 0, 0), (w, dep, 0))]; FOOT.append((min(c[0][0], c[1][0]), max(c[0][0], c[1][0]), min(c[0][1], c[1][1]), max(c[0][1], c[1][1])))
    return finish(b, o, loc, rz, L, shops)


MATS = {}
FOOT = []        # ground rectangles of everything built, so that no tree grows through a wall


def world(loc, rz, p):
    a = math.radians(rz); return (loc[0] + p[0] * math.cos(a) - p[1] * math.sin(a), loc[1] + p[0] * math.sin(a) + p[1] * math.cos(a), loc[2] + p[2])


def finish(b, o, loc, rz, L, shops):
    for txt, p, size, m in getattr(b, 'signs', []): text(txt, world(loc, rz, p), size, m, rz, extrude=0.035, bevel=0.006)
    for q in L:
        p = world(loc, rz, q[:3])
        if q[3] == 'in': lamp('AREA', 'shop_in', (p[0], p[1], p[2]), 130, 0xffe2b8, 2.2, aim=(p[0], p[1], 0), night_only=False)
        else: lamp('SPOT', 'neck', p, 45, 0xffcf92, 0.06, 115)
    return o


def awning_mats(a, b_): return plain('aw_%06x' % a, a, 0.85, bump=0.3, bscale=300), plain('aw_%06x' % b_, b_, 0.85, bump=0.3, bscale=300)
