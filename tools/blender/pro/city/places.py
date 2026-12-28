"""The five new places seen from outside: cinema, mall, theatre, bakery and Funland. Their interiors come in stage 6C."""
import bpy, math, random
from .kit import *
from . import kit, buildings as B, furniture as F, nature as NA, inside as IN, streets as ST

Z = 0.155
# world rectangles kept free of trees (x0, x1, y0, y1)
SITES = {'cinema': (-99, -72, -40, -10), 'mall': (73, 114, -48, -10), 'theatre': (-44, -17, -92, -62), 'funland': (88, 137, 23, 102), 'stadium': (-138, -89, 25, 104)}
RX = rotx(math.pi / 2)


def m_(): d = IN.mats(); return d


def bulbs(b, pts, m, r=0.045):
    ms = [m] if m.name != 'mq_bulb' else [m, *(glow(f'mq_bulb{k}', 0xffd28a, 13, 2.2, body=(1, 0.95, 0.85)) for k in (1, 2))]      # three circuits, so the lights can run
    for i, p in enumerate(pts): b.ball(p, r, ms[i % len(ms)], 7, 5)


def chase(f0, f1, hold=4, low=0.25):
    """Running lights: the three marquee circuits take turns, `hold` frames each."""
    for k, n in enumerate(('mq_bulb', 'mq_bulb1', 'mq_bulb2')):
        m = bpy.data.materials.get(n)
        if not m: continue
        nt = m.node_tree; e = nt.nodes['Principled BSDF'].inputs['Emission Strength']; q = nt.nodes.get('CHASE')
        if q is None: q = nt.nodes.new('ShaderNodeMath'); q.name = 'CHASE'; q.operation = 'MULTIPLY'; src = e.links[0].from_socket; nt.links.new(src, q.inputs[0]); nt.links.new(q.outputs[0], e)
        v = q.inputs[1]
        for f in range(f0, f1 + 1): v.default_value = 1.35 if (f // hold) % 3 == k else low; v.keyframe_insert('default_value', frame=f)


def along(p, q, step): p, q = np.array(p, float), np.array(q, float); n = max(1, int(np.linalg.norm(q - p) / step)); return [tuple(p + (q - p) * (i + 0.5) / n) for i in range(n)]


def sector(b, c, prof, ms, seg=24, sub=2):
    """Lathe in coloured slices (tents, umbrellas, carousel roof)."""
    for i in range(seg): b.lathe(c, prof, ms[i % len(ms)], sub, caps=False, a0=2 * math.pi * i / seg, a1=2 * math.pi * (i + 1) / seg)


def glazed(b, x0, x1, z0, z1, y, gl, fr, nx, nz, t=0.07):
    b.quad([(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], gl); [b.box((x0 + (x1 - x0) * i / nx, y, (z0 + z1) / 2), (t, t * 1.6, z1 - z0), fr, 0.008) for i in range(nx + 1)]; [b.box(((x0 + x1) / 2, y, z0 + (z1 - z0) * i / nz), (x1 - x0, t * 1.4, t), fr, 0.008) for i in range(nz + 1)]


def doors2(b, cx, y, w, h, fr, gl, d):
    """Glazed double door with pull bars."""
    for s in (-1, 1):
        x = cx + s * w / 4; L = w / 2 - 0.03; [b.box((x + q * (L / 2 - 0.05), y, h / 2), (0.1, 0.06, h), fr, 0.008) for q in (-1, 1)]; [b.box((x, y, z), (L, 0.06, a), fr, 0.008) for z, a in ((0.14, 0.26), (h - 0.06, 0.12))]; b.quad([(x - L / 2 + 0.1, y, 0.26), (x + L / 2 - 0.1, y, 0.26), (x + L / 2 - 0.1, y, h - 0.12), (x - L / 2 + 0.1, y, h - 0.12)], gl); b.bar((cx + s * 0.13, y - 0.09, 0.85), (cx + s * 0.13, y - 0.09, 1.45), 0.017, d['brass'], 8); [b.bar((cx + s * 0.13, y - 0.09, z), (cx + s * 0.13, y - 0.02, z), 0.01, d['brass'], 6) for z in (0.9, 1.4)]


def poster(b, W, img, x, z, w, h, d, fr='brass', lit=0.9, y=0.0):
    """Lit poster case on the wall; W maps local to world."""
    m = d[fr]; b.box((x, y - 0.04, z), (w + 0.2, 0.08, h + 0.2), d['dark'], 0.01); [b.box((x + s * (w / 2 + 0.06), y - 0.09, z), (0.07, 0.05, h + 0.2), m, 0.008) for s in (-1, 1)]; [b.box((x, y - 0.09, z + s * (h / 2 + 0.06)), (w + 0.2, 0.05, 0.07), m, 0.008) for s in (-1, 1)]; loc, rz = W((x, y - 0.085, z)); ST.pic(img, loc, w, h, rz, lit=lit, c='places')


def ropes(x0, x1, y, n, rz=0):
    """Brass posts with velvet rope."""
    d = m_(); v = plain('velvet', 0xa01424, 0.85, bump=0.4, bscale=200); b = Batch('ropes'); X = [x0 + (x1 - x0) * i / n for i in range(n + 1)]
    for x in X: b.lathe((x, y, 0), [(0.16, 0), (0.15, 0.03), (0.025, 0.06), (0.022, 0.92), (0.04, 0.94), (0.02, 1.0)], d['brass'], 16); b.ball((x, y, 1.02), 0.035, d['brass'], 10, 6)
    for a, c in zip(X[:-1], X[1:]): ST.span(b, (a, y, 0.9), (c, y, 0.9), 0.2, 0.02, v, 10)
    return b


# ------------------------------------------------------------------ cinema
def cinema(loc=(-72, -10, 0), rz=180):
    """Art-deco house: stepped tower with a lit fin, bulb marquee, recessed lobby with box office, brick hall behind."""
    d = m_(); rnd = random.Random(1); w, dep = 27.0, 30.0; cx = w / 2; b = Batch('cinema'); W = lambda p: (B.world(loc, rz, p), rz); cr = pbr('cin_wall', 'white_stucco', 0.5, tint=0xf3dfc0, grey=True, dirt=0.2); tl = pbr('cin_teal', 'white_stucco', 0.5, tint=0x1f7f86, grey=True, dirt=0.2); dk = plain('cin_dark', 0x7a1424, 0.35, coat=0.4); br = d['brass']; bk = pbr('cin_brick', 'red_brick_03', 0.55, tint=0x9a4a38, grey=True, nrm=1.2)
    bl = glow('mq_bulb', 0xffd28a, 13, 2.2, body=(1, 0.95, 0.85)); face = glow('mq_face', 0xfff3dc, 1.35, 0.55); pk = glow('neon_ff4fa0', 0xff4fa0, 9, 1.1); cy = glow('neon_4fd0ff', 0x4fd0ff, 9, 1.1)
    # hall behind, with piers, coping, fire doors and roof plant
    [b.bz(*q, 0, 10.7, bk, 0) for q in ((0, 0.3, 7, dep), (w - 0.3, w, 7, dep), (0.3, w - 0.3, dep - 0.3, dep), (0.3, 7, 7, 7.3), (20, w - 0.3, 7, 7.3))]; b.bz(0, w, 7, dep, 10.7, 11.0, bk, 0); b.bz(-0.1, w + 0.1, 6.9, dep + 0.1, 11.0, 11.3, d['trim'], 0.02); [b.box((s * w, 7.5 + 3.2 * i, 5.4), (0.5, 0.6, 10.8), bk, 0.01) for s in (0, 1) for i in range(8)]; [b.bz(*q, 0, 0.7, d['trimd'], 0.02) for q in ((-0.08, 0.28, 6.95, dep + 0.08), (w - 0.28, w + 0.08, 6.95, dep + 0.08), (0.28, w - 0.28, dep - 0.28, dep + 0.08), (0.28, 7, 6.95, 7.28), (20, w - 0.28, 6.95, 7.28))]
    for i in range(4): x = 4 + 6 * i; b.box((x, 17 + 2 * (i % 2), 11.95), (2.4, 1.8, 1.3), d['galv'], 0.03); [b.cyl((x + s * 0.55, 17 + 2 * (i % 2), 12.62), 0.42, 0.06, d['metal'], 18) for s in (-1, 1)]; b.pipe([(x + 1.2, 17, 11.8), (x + 2.2, 17, 11.8), (x + 2.2, 24, 11.8)], 0.16, d['galv'], 10)
    # wings
    for x0, x1 in ((0, 7), (20, 27)):
        xm = (x0 + x1) / 2; b.bz(x0, x1, 0, 7.2, 0, 8.6, cr, 0); b.bz(x0 - 0.05, x1 + 0.05, -0.1, 7.2, 0, 1.0, tl, 0.02); b.bz(x0 - 0.02, x1 + 0.02, -0.07, 0, 1.0, 1.08, br, 0.005)
        for i, z in enumerate((5.2, 5.6, 6.0)): b.box((xm, -0.05, z), (7.04, 0.14, 0.12), tl, 0.02)
        for i in range(3): b.box((x0 + 1.6 + 1.9 * i, -0.1, 7.0), (0.9, 0.2, 1.5), tl, 0.03); b.box((x0 + 1.6 + 1.9 * i, -0.21, 7.0), (0.62, 0.03, 1.2), d['room_warm'], 0.01)
        b.box((xm, 0.1, 8.75), (7.3, 0.6, 0.3), tl, 0.03); b.pipe([(x0 + 0.1, -0.16, 8.42), (x1 - 0.1, -0.16, 8.42)], 0.03, cy, 8)
        for q in (-1, 1): b.box((xm + q * 3.3, -0.12, 4.0), (0.34, 0.26, 8.0), cr, 0.04)
    for i, (x, f) in enumerate(((1.95, 'film1'), (5.05, 'film2'), (21.95, 'film3'), (25.05, 'film4'))): poster(b, W, f, x, 2.75, 1.7, 2.55, d); b.box((x, -0.35, 4.35), (1.5, 0.12, 0.1), br, 0.02); [b.bar((x + s * 0.5, 0, 4.4), (x + s * 0.5, -0.35, 4.38), 0.014, br, 6) for s in (-1, 1)]
    # tower: steps back twice, fluted, fan at the top
    b.bz(7, 20, 0, 0.5, 5.4, 10.4, cr, 0); b.bz(7, 20, 0.5, 7.2, 4.0, 10.4, cr, 0); b.bz(8.6, 18.4, -0.35, 6.0, 5.4, 12.6, cr, 0.03); b.bz(10.6, 16.4, -0.7, 5.0, 5.4, 14.6, tl, 0.03)
    for x0, x1, y, z in ((7, 20, -0.02, 10.4), (8.6, 18.4, -0.37, 12.6), (10.6, 16.4, -0.72, 14.6)): b.box(((x0 + x1) / 2, y + 0.4, z + 0.1), (x1 - x0 + 0.3, 1.1, 0.22), br, 0.03); b.pipe([(x0 + 0.05, y - 0.05, z - 0.2), (x1 - 0.05, y - 0.05, z - 0.2)], 0.03, pk, 8)
    for i in range(9):
        for s in (-1, 1): x = cx + s * (3.2 + 0.2 * i); i < 8 and b.box((x, -0.38, 9.0), (0.09, 0.1, 6.6), d['trim'], 0.02)
    for i in range(9): a = math.radians(20 + 17.5 * i); b.box((cx + 1.5 * math.cos(a), -0.74, 14.75 + 1.5 * math.sin(a)), (2.2, 0.12, 0.2), (br, cr)[i % 2], 0.03, R=roty(-a))
    # vertical fin with the letters
    fx0, fz0, fz1 = cx, 6.4, 15.6; b.bz(cx - 0.28, cx + 0.28, -2.5, -0.6, fz0, fz1, dk, 0.05); b.bz(cx - 0.34, cx + 0.34, -2.56, -0.6, fz1, fz1 + 0.2, br, 0.03); b.bz(cx - 0.34, cx + 0.34, -2.56, -0.6, fz0 - 0.2, fz0, br, 0.03); bulbs(b, along((cx, -2.55, fz0 + 0.1), (cx, -2.55, fz1 - 0.1), 0.26), bl, 0.06)
    for s in (-1, 1): b.pipe([(cx + s * 0.31, -2.36, fz0 + 0.2), (cx + s * 0.31, -2.36, fz1 - 0.2), (cx + s * 0.31, -0.8, fz1 - 0.2), (cx + s * 0.31, -0.8, fz0 + 0.2), (cx + s * 0.31, -2.36, fz0 + 0.2)], 0.025, cy, 7)
    st = [(0.95 * (1 if k % 2 == 0 else 0.42) * math.cos(math.pi / 2 + math.pi * k / 5), 0.95 * (1 if k % 2 == 0 else 0.42) * math.sin(math.pi / 2 + math.pi * k / 5)) for k in range(10)]; b.prism(st, -0.14, 0.14, glow('star', 0xffd23f, 6, 0.9), R=RX, off=(cx, -1.6, fz1 + 1.15)); [b.bar((cx, -1.6, fz1 + 0.2), (cx, -1.6, fz1 + 0.6), 0.06, br, 8)]
    lm = glow('mq_let', 0xfff0c8, 7, 1.3)
    for s in (1, -1):
        for i, c in enumerate('CINEMA'): p = B.world(loc, rz, (cx + s * 0.29, -1.58, fz1 - 1.05 - 1.42 * i)); text(c, p, 1.35, lm, rz + 90 * s, 0.05, c='places')
    # marquee over the pavement
    P = [(6.6, 0), (7.6, -2.5), (19.4, -2.5), (20.4, 0)]; z0, z1 = 4.0, 5.5; b.prism(P, z0, z0 + 0.12, dk); b.prism(P, z1 - 0.12, z1, dk); b.prism([(cx + (x - cx) * 0.965, y * 0.965) for x, y in P], z0 + 0.1, z1 - 0.1, face)
    for p, q in zip(P[:-1], P[1:]):
        for z in (z0 + 0.06, z1 - 0.06): n = np.array([q[1] - p[1], -(q[0] - p[0]), 0.0]); n /= np.linalg.norm(n); bulbs(b, [tuple(np.array(k) + n * 0.03) for k in along((*p, z), (*q, z), 0.2)], bl, 0.05)
        for t in (0.0, 1.0): b.bar((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t, z0), (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t, z1), 0.06, br, 10)
    for i in range(9):
        for j in range(3): bulbs(b, [(8.1 + 1.35 * i, -0.45 - 0.75 * j, z0 - 0.02)], bl, 0.055)
    lt = plain('mq_black', 0x15161a, 0.5); rd = plain('mq_red', 0xb3141f, 0.5)
    for t, z, h, m in (('MAX KNUCKLE: LUNCH BREAK', 5.02, 0.42, rd), ('GLORP 3-D    POPCORN 4-EVER', 4.42, 0.38, lt)): text(t, B.world(loc, rz, (cx, -2.44, z)), h, m, rz, 0.012, c='places')
    for s in (-1, 1):
        a = math.degrees(math.atan2(2.5, 1.0)); mx, my = (7.1, -1.25) if s < 0 else (19.9, -1.25)
        for t, z, h in (('TONIGHT', 5.0, 0.36), ('9:15-ISH', 4.45, 0.36)): text(t, B.world(loc, rz, (mx - s * -0.09 * 1, my - 0.02, z)), h, lt, rz + s * a, 0.012, c='places')
    # lobby front, set back 3 m, box office in the middle
    lb = plain('cin_lobby', 0xb8683a, 0.6, bump=0.2); b.bz(7, 20, 3.0, 3.2, 3.0, 4.1, cr, 0); [b.bz(x, x + 0.35, 0, 3.2, 0, 4.0, tl, 0.02) for x in (6.95, 19.7)]; b.bz(7.2, 19.8, 0, 3.1, 3.92, 4.02, br, 0); [doors2(b, 8.9 + 3.07 * i, 3.05, 1.9, 2.75, br, d['shopglass'], d) for i in (1, 2)]; [b.bz(x0, x1, 2.98, 3.14, 0, 3.0, dk, 0.02) for x0, x1 in ((7.3, 7.64), (10.16, 11.02), (12.92, 14.09), (15.99, 16.84), (19.36, 19.7))]; b.bz(7.3, 19.7, 2.98, 3.14, 2.75, 3.0, br, 0.01)
    b.prism([(cx + 1.0 * math.cos(math.radians(22.5 + 45 * k)), 1.35 + 1.0 * math.sin(math.radians(22.5 + 45 * k))) for k in range(8)], Z, 1.05, dk); b.prism([(cx + 1.12 * math.cos(math.radians(22.5 + 45 * k)), 1.35 + 1.12 * math.sin(math.radians(22.5 + 45 * k))) for k in range(8)], 1.05, 1.12, br); b.prism([(cx + 1.12 * math.cos(math.radians(22.5 + 45 * k)), 1.35 + 1.12 * math.sin(math.radians(22.5 + 45 * k))) for k in range(8)], 2.6, 2.95, br)
    K = [(cx + 0.96 * math.cos(math.radians(22.5 + 45 * k)), 1.35 + 0.96 * math.sin(math.radians(22.5 + 45 * k))) for k in range(8)]; [(b.quad([(*K[k], 1.12), (*K[(k + 1) % 8], 1.12), (*K[(k + 1) % 8], 2.6), (*K[k], 2.6)], d['shopglass']), b.bar((*K[k], 1.1), (*K[k], 2.6), 0.03, br, 8)) for k in range(8)]; text('TICKETS', B.world(loc, rz, (cx, 0.28, 2.77)), 0.24, lm, rz, 0.01, c='places')
    b.bz(7, 20, -0.1, 3.0, 0.1, Z + 0.004, pbr('cin_floor', 'interior_tiles', 0.7, tint=0xe8d8c0, grey=True, dirt=0.15), 0); o = b.done(loc, rz, coll='places')
    [lamp('AREA', 'marquee', B.world(loc, rz, (cx + 4 * s, -1.0, 3.9)), 160, 0xffd9a0, 2.4, aim=B.world(loc, rz, (cx + 4 * s, -1.0, 0))) for s in (-1, 1)]; [lamp('SPOT', 'cin_up', B.world(loc, rz, (x, -1.2, 5.7)), 260, 0xff9ac0, 0.2, 100, aim=B.world(loc, rz, (x, 0, 12))) for x in (9.2, 17.8)]
    for s, x0 in ((-1, 10.5), (1, 14.1)): r = ropes(x0, x0 + 2.4, -1.7, 2); r.done((*B.world(loc, rz, (0, 0, 0))[:2], Z), rz, coll='street')
    s = Batch('stars'); gm = plain('star_g', 0xe0a83a, 0.3, metal=0.8); pm = plain('star_p', 0x8a3a4a, 0.4)
    for i in range(5): x = cx - 4.8 + 2.4 * i; s.bz(x - 0.5, x + 0.5, -3.6, -2.6, 0.12, Z + 0.006, d['dark'], 0); s.prism([(0.44 * a, 0.44 * c) for a, c in st], Z, Z + 0.01, pm, off=(x, -3.1, 0)); s.box((x, -3.1, Z + 0.01), (0.3, 0.05, 0.006), gm, 0)
    s.done(loc, rz, coll='ground'); return o


# ------------------------------------------------------------------ mall
def mall(loc=(114, -10, 0), rz=180):
    """Two storeys around a glass nave with a barrel skylight; escalators, palms and banners show through the front."""
    d = m_(); rnd = random.Random(2); w, dep = 41.0, 38.0; cx = w / 2; b = Batch('mall'); W = lambda p: (B.world(loc, rz, p), rz); wh = plain('mall_w', 0xf3eee4, 0.55, coat=0.1, bump=0.12, bscale=30); gy = plain('mall_g', 0x5a6470, 0.45, metal=0.3); gl = pane('mallglass', (0.88, 0.96, 1.0), 0.06); fr = d['frame_w']; tq = plain('mall_t', 0x18a7a0, 0.35, coat=0.3); og = plain('mall_o', 0xff7a2f, 0.35, coat=0.3); G, H = 4.0, 9.8; N0, N1 = 13.5, 27.5
    for x0, x1, kinds in ((0, N0, ('record|KICKS & CO|e63946|ffffff', 'toys|PLUGGED IN|1a5fb4|ffffff')), (N1, w, ('flowers|GLOW UP|6a4c93|ffe600', 'books|SOCKS ONLY|ff7f51|ffffff'))):
        s = (x1 - x0) / 2
        for i, k in enumerate(kinds): B.shopfront(b, d, k, x0 + i * s, x0 + (i + 1) * s, wh, rnd)
        b.bz(x0, x1, 0, 0.3, G, H, wh, 0); xo, xi = (x0, x1) if x0 == 0 else (x1, x0); q_ = 1 if x0 == 0 else -1; so = lambda a, c, *t: b.bz(*sorted((a, c)), *t, wh, 0); so(xo, xo + q_ * 6.2, 5.0, dep, 0, H); so(xo + q_ * 6.2, xi, 5.0, 5.3, 0, H); so(xo + q_ * 6.2, xi, 33.4, dep, 0, H); so(xo + q_ * 6.2, xi - q_ * 1.3, 5.3, 33.4, 4.32, H); b.bz(x0, x1, 0.3, 5.0, G - 0.05, G + 0.1, wh, 0); [b.bz(a, a + 0.3, 0.3, 5.0, 0, H, wh, 0) for a in (x0, x1 - 0.3)]; b.bz(x0, x1, 0.3, 5.0, H - 0.2, H, wh, 0)
        [b.box((x0 + (x1 - x0) * j / 6, -0.012, (G + H) / 2 + 0.1), (0.03, 0.03, H - G - 0.4), gy, 0) for j in range(1, 6)]; [b.box(((x0 + x1) / 2, -0.012, z), (x1 - x0, 0.03, 0.03), gy, 0) for z in (6.0, 7.9)]
        b.box(((x0 + x1) / 2, -0.25, H + 0.2), (x1 - x0 + 0.4, 0.9, 0.5), tq, 0.04); b.box(((x0 + x1) / 2, -0.12, G + 0.12), (x1 - x0, 0.3, 0.2), gy, 0.02)
        for j in range(7): x = (x0 + 0.5 if x0 == 0 else x1 - 0.5) + (1 if x0 == 0 else -1) * 0.42 * j; b.box((x, -0.22, 7.0), (0.13, 0.4, 5.4 - 0.45 * j), (tq, og, d['yellow'])[j % 3], 0.02)
    for x, i in ((6.2, 'mall1'), (9.4, 'mall2'), (34.0, 'mall3')): b.box((x, -0.1, 7.05), (1.98, 0.1, 4.75), gy, 0.02); loc_, r_ = W((x, -0.158, 7.05)); ST.pic(i, loc_, 1.84, 4.6, r_, lit=0.9, c='places')
    [b.bz(a, c, y0, y1, 0, 0.7, d['trimd'], 0.01) for a, c, y0, y1 in ((-0.04, 0.0, 0.3, dep), (w, w + 0.04, 0.3, dep), (0, w, dep, dep + 0.04))]; b.bz(N0, N1, 37.6, dep, 0, H + 2, wh, 0); b.bz(N0, N1, 34, 37.6, 4.3, H + 2, wh, 0)
    for s in (0, 1):                                                          # long sides: panel joints, loading doors, ducts
        x = s * w; [b.box((x, 0.3 + 3.14 * j, H / 2), (0.05, 0.04, H), gy, 0) for j in range(1, 12)]; [b.box((x, dep / 2, z), (0.05, dep, 0.04), gy, 0) for z in (4.0, 7.0)]; [b.box((x, 22 + 5 * j, 1.8), (0.14, 3.4, 3.4), d['steel'], 0.02) for j in range(2)]; b.box((x, 24.5, 3.9), (1.6 if s else 1.6, 9.5, 0.16), gy, 0.02)
    # glass nave
    R = (N1 - N0) / 2; zc = H - 0.6; glazed(b, N0 + 0.3, N1 - 0.3, 3.4, zc, 0.4, gl, fr, 9, 4, 0.09); A = [math.pi * k / 16 for k in range(17)]; k_ = 0.72
    arc = lambda r, a: (cx + r * math.cos(a), zc + r * k_ * math.sin(a))
    for j in range(12):
        y = 0.4 + 3.0 * j; [b.bar((arc(R, a)[0], y, arc(R, a)[1]), (arc(R, c)[0], y, arc(R, c)[1]), 0.1 if j in (0, 11) else 0.06, fr, 8) for a, c in zip(A[:-1], A[1:])]
        if j < 11: [b.quad([(arc(R, a)[0], y, arc(R, a)[1]), (arc(R, a)[0], y + 3, arc(R, a)[1]), (arc(R, c)[0], y + 3, arc(R, c)[1]), (arc(R, c)[0], y, arc(R, c)[1])], gl) for a, c in zip(A[:-1], A[1:])]; [b.bar((arc(R, a)[0], y, arc(R, a)[1]), (arc(R, a)[0], y + 3, arc(R, a)[1]), 0.035, fr, 6) for a in A[::2]]
    [b.tri([(cx, 0.4, zc), (arc(R, a)[0], 0.4, arc(R, a)[1]), (arc(R, c)[0], 0.4, arc(R, c)[1])], gl) for a, c in zip(A[:-1], A[1:])]; [b.bar((cx, 0.4, zc), (arc(R, a)[0], 0.4, arc(R, a)[1]), 0.045, fr, 6) for a in A[2:-1:2]]; b.box((cx, 0.35, zc), (2 * R, 0.3, 0.34), fr, 0.03); [b.box((x, 0.2, zc / 2), (0.6, 0.6, zc + 0.6), wh, 0.03) for x in (N0, N1)]
    # doors: a revolving drum between two pairs
    [doors2(b, cx + s * 4.1, 0.4, 2.2, 2.8, fr, gl, d) for s in (-1, 1)]; b.lathe((cx, 0.6, 0), [(1.35, 2.7), (1.35, 3.1)], fr, 32); [b.lathe((cx, 0.6, 0), [(1.3, 0.15), (1.3, 2.7)], gl, 10, caps=False, a0=q, a1=q + 1.5) for q in (-0.75, math.pi - 0.75)]; [b.bar((cx + 1.3 * math.cos(a), 0.6 + 1.3 * math.sin(a), 0.1), (cx + 1.3 * math.cos(a), 0.6 + 1.3 * math.sin(a), 2.8), 0.04, fr, 8) for a in (-0.75, 0.75, math.pi - 0.75, math.pi + 0.75)]
    for k in range(4): a = 0.5 + math.pi / 2 * k; c_, s_ = math.cos(a), math.sin(a); b.quad([(cx, 0.6, 0.2), (cx + 1.2 * c_, 0.6 + 1.2 * s_, 0.2), (cx + 1.2 * c_, 0.6 + 1.2 * s_, 2.68), (cx, 0.6, 2.68)], gl); b.bar((cx + 1.2 * c_, 0.6 + 1.2 * s_, 0.18), (cx + 1.2 * c_, 0.6 + 1.2 * s_, 2.68), 0.022, fr, 6)
    [glazed(b, x0, x1, 0.15, 3.4, 0.4, gl, fr, n, 2) for x0, x1, n in ((N0 + 0.3, cx - 5.25, 1), (cx - 2.95, cx - 1.38, 1), (cx + 1.38, cx + 2.95, 1), (cx + 5.25, N1 - 0.3, 1))]; [b.box((cx + s * 4.1, 0.4, 3.12), (2.3, 0.1, 0.56), fr, 0.01) for s in (-1, 1)]
    b.bz(cx - 6.4, cx + 6.4, -2.6, 0.5, 3.4, 3.62, tq, 0.03); [b.bar((cx + s * 5.9, -2.4, 0.1), (cx + s * 5.9, -2.4, 3.4), 0.09, d['steel'], 14) for s in (-1, 1)]; b.box((cx, -2.55, 3.95), (11.6, 0.16, 0.08), gy, 0.01); [b.bar((cx - 5.6 + 1.6 * i, -2.55, 3.6), (cx - 5.6 + 1.6 * i, -2.55, 3.95), 0.02, gy, 6) for i in range(8)]
    C = (0xe63946, 0xff7a2f, 0xffc21a, 0x3fb54a, 0x18a7a0, 0x2b6fc4, 0x7a4fc0, 0xe63980); t = 'BRICKVILLE'
    for i, c in enumerate(t): text(c, B.world(loc, rz, (cx - 5.0 + 1.11 * i, -2.55, 4.55)), 1.15, glow('mall_l%d' % (i % 8), C[i % 8], 5, 0.5), rz, 0.09, c='places')
    b.box((cx, -2.42, 4.55), (12.2, 0.14, 1.62), plain('mall_navy', 0x14304f, 0.35, coat=0.4), 0.05); [b.box((cx, -2.5, 4.55 + s * 0.79), (12.3, 0.06, 0.07), d['brass'], 0.01) for s in (-1, 1)]; b.box((cx, 0.22, zc + 2.05), (7.4, 0.14, 1.9), plain('mall_navy', 0x14304f, 0.35, coat=0.4), 0.05); b.box((cx, 0.26, zc + 2.05), (7.6, 0.1, 2.1), d['brass'], 0.04)
    text('M A L L', B.world(loc, rz, (cx, 0.12, zc + 2.05)), 1.5, glow('mall_big', 0xffffff, 6, 1.0), rz, 0.12, c='places')
    # roof
    b.bz(0, N0, 0.2, dep, H, H + 0.1, d['roof'], 0); b.bz(N1, w, 0.2, dep, H, H + 0.1, d['roof'], 0)
    for x in (3.5, 9.5, 31.5, 37.5):
        for y in (12, 24): b.box((x, y, H + 0.95), (3.2, 2.2, 1.6), d['galv'], 0.04); [b.cyl((x + s * 0.8, y, H + 1.78), 0.6, 0.08, d['metal'], 20) for s in (-1, 1)]
    o = b.done(loc, rz, coll='places')
    [lamp('AREA', 'mall_door', B.world(loc, rz, (cx + 3.5 * s, -1.2, 3.35)), 90, 0xfff0d8, 1.5, aim=B.world(loc, rz, (cx + 3.5 * s, -1.2, 0))) for s in (-1, 1)]
    for lx in (N0 / 4, N0 * 3 / 4, N1 + N0 / 4, N1 + N0 * 3 / 4): lamp('AREA', 'shop_in', B.world(loc, rz, (lx, 1.6, 2.7)), 130, 0xffe2b8, 2.2, aim=B.world(loc, rz, (lx, 1.6, 0)), night_only=False)
    for txt, p, size, m in getattr(b, 'signs', []): text(txt, B.world(loc, rz, p), size, m, rz, extrude=0.035, bevel=0.006, c='places')
    for s in (-1, 1): F.bench(B.world(loc, rz, (cx + s * 9.3, -1.15, Z)), rz); F.planter(B.world(loc, rz, (cx + s * 7.3, -1.15, Z)), 0, ('yellow', 'purple')[s > 0], 1.0)
    for i in range(6): x = cx - 4.0 + 1.6 * i; F.bollard(B.world(loc, rz, (x, -3.55, Z)))
    return o


def palm(b, x, y, d, h=4.0):
    """Indoor palm in a round tub."""
    tr = plain('palmtrunk', 0x8a6a45, 0.9, bump=0.9, bscale=14); g = NA.leaf_mat('lf_palm', 0x2f8f3a, 0x7fc65a); b.lathe((x, y, 0), [(0.42, 0.1), (0.5, 0.65), (0.44, 0.65), (0.42, 0.55)], d['frame_w'], 20, caps=False); b.cyl((x, y, 0.57), 0.43, 0.03, d['soil'], 18); b.pipe([(x, y, 0.5), (x + 0.05, y, h * 0.5), (x - 0.04, y, h)], 0.085, tr, 9)
    for i in range(11):
        a = 2.4 * i; e = 0.55 - 0.05 * i; P = [(x - 0.04 + r * math.cos(a), y + r * math.sin(a), h + r * e - 0.42 * r * r) for r in np.linspace(0, 1.75, 8)]; n = np.array([-math.sin(a), math.cos(a), 0])
        for j in range(7): w0, w1 = 0.24 * math.sin(math.pi * (j + 0.4) / 8), 0.24 * math.sin(math.pi * (j + 1.4) / 8); p, q = np.array(P[j]), np.array(P[j + 1]); [b.quad(k, g) for s in (-1, 1) for k in ([p, q, q + s * n * w1 - [0, 0, 0.35 * w1], p + s * n * w0 - [0, 0, 0.35 * w0]][::s],)]


# ------------------------------------------------------------------ theatre
def arch(b, cx, y, z0, w, h, t, m, dep=0.3, n=14, fill=None):
    """Round-headed surround: jambs, voussoirs and key; fill = lit glass set back."""
    r = w / 2; zs = z0 + h - r; [b.box((cx + s * (r + t / 2), y, (z0 + zs) / 2), (t, dep, zs - z0), m, 0.015) for s in (-1, 1)]
    for i in range(n): a = math.pi * (i + 0.5) / n; b.box((cx + (r + t / 2) * math.cos(a), y, zs + (r + t / 2) * math.sin(a)), (t, dep, math.pi * (r + t) / n * 0.98), m, 0.012, R=roty(-a))
    b.box((cx, y - 0.05, zs + r + t * 0.55), (t * 0.9, dep + 0.06, t * 1.35), m, 0.02)
    if fill: b.prism([(cx - r, z0), (cx + r, z0)] + [(cx + r * math.cos(a), zs + r * math.sin(a)) for a in [math.pi * k / 16 for k in range(17)]], -0.02, 0.02, fill, R=RX, off=(0, y + 0.02, 0)); [b.box((cx + q * r * 0.5, y - 0.03, (z0 + zs) / 2 + 0.12), (0.05, 0.05, zs - z0 + r * 0.8), IN.mats()['frame_w'], 0) for q in (-1, 0, 1)]; [b.box((cx, y - 0.03, z), (w, 0.05, 0.05), IN.mats()['frame_w'], 0) for z in (z0 + (zs - z0) / 2, zs)]


def mask(b, cx, y, z, s, m, dk, sad=False):
    """Comedy or tragedy."""
    P = [(-0.5, 0.5), (-0.46, -0.1), (-0.3, -0.45), (0, -0.62), (0.3, -0.45), (0.46, -0.1), (0.5, 0.5), (0, 0.6)]; b.prism([(p[0] * s, p[1] * s) for p in P], 0, 0.14 * s, m, R=RX, off=(cx, y, z)); f = y - 0.145 * s
    for q in (-1, 1): b.box((cx + q * 0.2 * s, f, z + 0.18 * s), (0.2 * s, 0.03, 0.11 * s), dk, 0.01, R=roty(q * (0.35 if sad else -0.35)))
    A = [math.pi * k / 8 for k in range(9)]; b.pipe([(cx + 0.24 * s * math.cos(a), f, z + (-0.36 + 0.14 * math.sin(a) if sad else -0.14 - 0.2 * math.sin(a)) * s) for a in A], 0.05 * s, dk, 7); b.box((cx, f - 0.02, z + 0.02 * s), (0.08 * s, 0.07 * s, 0.24 * s), m, 0.01)


def theatre(loc=(-17, -62, 0), rz=180):
    """Little opera house: steps, five arches, paired columns above, copper mansard, two domes and the fly tower."""
    d = m_(); rnd = random.Random(3); w, dep = 27.0, 30.0; cx = w / 2; b = Batch('theatre'); W = lambda p: (B.world(loc, rz, p), rz); st = pbr('th_stone', 'white_sandstone_bricks', 0.45, tint=0xf2e2c4, grey=True); tr = pbr('th_trim', 'brushed_concrete', 0.6, tint=0xfbf0da, grey=True, nrm=0.5, dirt=0.15); rd = plain('th_red', 0x8a1424, 0.4, coat=0.35); gd = plain('th_gold', 0xd9a441, 0.3, metal=0.85); cu = d['copper']; dk = d['dark']; z0 = 0.95; H1, H2 = z0 + 4.9, z0 + 10.2; win = glow('th_win', 0xffcf8a, 2.2, 0.25, body=(0.75, 0.6, 0.4))
    [b.bz(4.0 - 0.32 * i, w - 4.0 + 0.32 * i, -0.3 - 0.32 * i, 0.4, 0, z0 - 0.16 * i, tr, 0.012) for i in range(6)]
    # shell: front wall in pieces around the five arches, sides, back
    ax = [cx + (i - 2) * 3.5 for i in range(5)]; hw = [1.05, 1.05, 1.28, 1.05, 1.05]; b.bz(0, w, -0.1, 0.5, 0, z0, tr, 0.02)
    for Hq, z_0, z_1 in ((hw, z0, H1), ([1.05] * 5, H1, H2)):
        edges = [0.0]; [edges.extend((a - q, a + q)) for a, q in zip(ax, Hq)]; edges.append(w); [b.bz(a, c, 0, 0.5, z_0, z_1, st, 0) for a, c in zip(edges[0::2], edges[1::2])]
    for x, R0 in zip(ax, hw):
        for r, y0, zt, z1 in ((R0, z0, z0 + 3.7, H1), (1.05, H1 + 0.8, H1 + 4.1, H2)):       # spandrels above the round heads
            zs = zt - r
            for i in range(12): a0, a1 = math.pi * i / 12, math.pi * (i + 1) / 12; p, q = (x + r * math.cos(a0), zs + r * math.sin(a0)), (x + r * math.cos(a1), zs + r * math.sin(a1)); b.quad([(q[0], 0, q[1]), (p[0], 0, p[1]), (p[0], 0, z1), (q[0], 0, z1)], st); b.quad([(p[0], 0, p[1]), (q[0], 0, q[1]), (q[0], 0.5, q[1]), (p[0], 0.5, p[1])], tr)
        arch(b, x, -0.04, z0, 2 * R0, 3.7, 0.24, tr, 0.2); arch(b, x, 0.36, H1 + 0.8, 2.06, 3.28, 0.02, tr, 0.05, fill=win); arch(b, x, -0.04, H1 + 0.8, 2.1, 3.3, 0.2, tr, 0.18); b.bz(x - 1.05, x + 1.05, 0, 0.5, H1, H1 + 0.8, st, 0)
        for s in (-1, 1) if R0 < 1.2 else (): b.box((x + s * 0.51, 0.42, z0 + 1.35), (0.96, 0.08, 2.66), rd, 0.015); [b.box((x + s * 0.51, 0.375, z0 + z), (0.66, 0.03, h), gd, 0.008) for z, h in ((0.55, 0.62), (2.25, 0.5))]; [b.box((x + s * 0.51, 0.355, z0 + z), (0.56, 0.03, h), rd, 0.006) for z, h in ((0.55, 0.52), (2.25, 0.4))]; b.box((x + s * 0.51, 0.365, z0 + 1.42), (0.6, 0.03, 0.86), win, 0.006); b.bar((x + s * 0.12, 0.3, z0 + 1.0), (x + s * 0.12, 0.3, z0 + 1.5), 0.018, gd, 8)
        b.prism([(x + (R0 - 0.02) * math.cos(a), z0 + 3.7 - R0 + (R0 - 0.02) * math.sin(a)) for a in [math.pi * k / 16 for k in range(17)]], -0.02, 0.02, win, R=RX, off=(0, 0.42, 0)); [b.bar((x, 0.38, z0 + 3.73 - R0), (x + (R0 - 0.05) * math.cos(a), 0.38, z0 + 3.73 - R0 + (R0 - 0.05) * math.sin(a)), 0.025, gd, 6) for a in [math.pi * k / 6 for k in range(1, 6)]]; b.box((x, 0.4, z0 + 3.73 - R0 + (0.27 if R0 > 1.2 else 0)), (2 * R0 - 0.02, 0.1, 0.1 if R0 < 1.2 else 0.6), gd, 0.01)
        b.bz(x - 1.2, x + 1.2, -0.62, 0, H1 + 0.66, H1 + 0.8, tr, 0.02); [b.box((x + s * 1.0, -0.3, H1 + 0.48), (0.18, 0.5, 0.36), tr, 0.03) for s in (-1, 1)]; [b.lathe((x - 1.08 + 0.18 * i, -0.52, H1 + 0.8), [(0.05, 0), (0.03, 0.08), (0.06, 0.25), (0.03, 0.42), (0.05, 0.5)], tr, 8) for i in range(13)]; b.box((x, -0.52, H1 + 1.34), (2.4, 0.16, 0.1), tr, 0.02)
    b.bz(0.3, w - 0.3, 0.5, 0.62, H1, H2, dk, 0)
    # paired columns between the arches of the upper floor
    for x in [cx + (i - 2.5) * 3.5 for i in range(6)]:
        for s in (-1, 1): q = x + s * 0.27; b.box((q, -0.26, H1 + 0.34), (0.44, 0.44, 0.68), tr, 0.02); b.lathe((q, -0.26, H1 + 0.68), [(0.2, 0), (0.2, 0.08), (0.155, 0.16), (0.15, 1.6), (0.13, 3.5), (0.16, 3.56), (0.23, 3.85), (0.24, 3.95)], tr, 18); b.box((q, -0.26, H1 + 4.68), (0.48, 0.48, 0.1), tr, 0.02); [b.ball((q + 0.17 * math.cos(a), -0.26 + 0.17 * math.sin(a), H1 + 4.4), 0.055, gd, 7, 5) for a in [math.pi * k / 4 for k in range(8)]]
    b.box((cx, -0.2, H1 + 0.05), (w + 0.3, 0.7, 0.3), tr, 0.03); b.box((cx, -0.12, H1 - 0.25), (w + 0.1, 0.4, 0.2), tr, 0.02); b.bz(0, w, -0.5, 0.2, H1 + 4.75, H1 + 5.35, tr, 0.03); [b.box((0.3 + 0.44 * i, -0.52, H1 + 5.28), (0.2, 0.3, 0.16), tr, 0.015) for i in range(61)]; b.box((cx, -0.32, H1 + 5.45), (w + 0.7, 1.3, 0.18), tr, 0.03)
    for f in (-1, 1): [b.box((cx + f * (w / 2 - 0.35), -0.05, z0 + 0.3 + 0.62 * i), (0.7 if i % 2 else 0.5, 0.16, 0.5), tr, 0.02) for i in range(15)]
    for off, a, ln in (((w, 0.5, 0), 90, dep - 0.5), ((w, dep, 0), 180, w), ((0, dep, 0), -90, dep - 0.5)):
        b.at(off, a); b.bz(0, ln, 0, 0.3, 0, H2, st, 0); b.bz(0, ln, -0.05, 0.3, 0, z0, tr, 0.01); b.box((ln / 2, -0.1, H1 + 0.05), (ln, 0.3, 0.3), tr, 0.02); b.box((ln / 2, -0.15, H2 + 0.1), (ln, 0.5, 0.4), tr, 0.02)
        for i in range(int(ln / 3.6)): x = 2.0 + 3.6 * i; b.box((x + 1.8, -0.1, (z0 + H2) / 2), (0.5, 0.22, H2 - z0), tr, 0.03); arch(b, x, -0.03, H1 + 1.2, 1.3, 2.6, 0.16, tr, 0.12, fill=win) if a != 180 else None; a != 180 and b.box((x, -0.03, z0 + 2.2), (1.5, 0.12, 2.2), tr, 0.03); a != 180 and b.box((x, -0.1, z0 + 2.2), (1.2, 0.04, 1.9), st, 0.01)
        b.at()
    b.bz(0.2, w - 0.2, 0.3, dep - 0.2, H2 - 0.1, H2 + 0.1, d['roof'], 0)
    # balustrade, name, pediment with the two masks
    for x0, x1 in ((3.6, 9.3), (17.7, 23.4)): b.box(((x0 + x1) / 2, -0.35, H2 + 0.45), (x1 - x0, 0.3, 0.16), tr, 0.02); b.box(((x0 + x1) / 2, -0.35, H2 + 1.1), (x1 - x0, 0.34, 0.14), tr, 0.02); [b.lathe((x0 + 0.12 + 0.26 * i, -0.35, H2 + 0.53), [(0.07, 0), (0.04, 0.08), (0.085, 0.24), (0.04, 0.42), (0.07, 0.5)], tr, 9) for i in range(int((x1 - x0) / 0.26))]
    b.bz(9.3, 17.7, -0.6, 0.6, H2 + 0.3, H2 + 1.9, tr, 0.04); b.prism([(9.0, 0), (18.0, 0), (cx, 2.3)], 0, 1.1, st, R=RX, off=(0, 0.5, H2 + 1.9)); a = math.atan2(2.3, 4.5); [b.box((cx + s * 2.3, -0.05, H2 + 3.16), (5.3, 1.35, 0.2), tr, 0.03, R=roty(s * a)) for s in (-1, 1)]; b.box((cx, -0.05, H2 + 1.95), (9.4, 1.35, 0.2), tr, 0.03); mask(b, cx - 0.55, -0.6, H2 + 2.75, 0.95, gd, rd); mask(b, cx + 0.55, -0.6, H2 + 2.68, 0.85, plain('th_silver', 0xd8d4c8, 0.35, metal=0.6), rd, True)
    # mansard with bull's-eyes, ridge crest, domes, fly tower
    sl = plain('th_slate', 0x3f6f6b, 0.55, bump=0.5, bscale=5, vary=0.15); zr, zt, e = H2 + 0.3, H2 + 3.3, 1.7; P0 = [(1.0, 0.9), (w - 1.0, 0.9), (w - 1.0, 15), (1.0, 15)]; P1 = [(1.0 + e, 0.9 + e), (w - 1.0 - e, 0.9 + e), (w - 1.0 - e, 15 - e), (1.0 + e, 15 - e)]
    for i in range(4): j = (i + 1) % 4; b.quad([(*P0[i], zr), (*P0[j], zr), (*P1[j], zt), (*P1[i], zt)], sl); b.bar((*P1[i], zt), (*P1[j], zt), 0.13, cu, 8); b.bar((*P0[i], zr), (*P1[i], zt), 0.09, cu, 8)
    b.quad([(*p, zt) for p in P1], d['roof']); [(b.cyl((x, 1.45, zr + 1.5), 0.72, 1.3, tr, 26, 'y'), b.cyl((x, 0.78, zr + 1.5), 0.52, 0.05, win, 24, 'y'), [b.box((x, 0.74, zr + 1.5), q, gd, 0) for q in ((1.04, 0.04, 0.05), (0.05, 0.04, 1.04))]) for x in (6.3, 20.7)]
    for i in range(int((w - 6) / 0.5)): x = 3.0 + 0.5 * i; b.lathe((x, 0.9 + e, zt + 0.1), [(0.05, 0), (0.02, 0.2), (0.06, 0.3), (0.002, 0.5)], gd, 6)
    for x in (1.9, w - 1.9): b.box((x, 1.6, H2 + 1.2), (3.2, 3.2, 2.0), tr, 0.04); b.box((x, 1.6, H2 + 2.3), (3.5, 3.5, 0.24), tr, 0.03); arch(b, x, -0.03, H2 + 0.45, 1.0, 1.55, 0.14, tr, 0.12, fill=win); b.lathe((x, 1.6, H2 + 2.4), [(1.45, 0), (1.45, 0.5)], tr, 24); [b.box((x + 1.46 * math.cos(q), 1.6 + 1.46 * math.sin(q), H2 + 2.65), (0.06, 0.3, 0.3), win, 0.01, rz=math.degrees(q)) for q in [math.pi * k / 5 for k in range(10)]]; b.smooth_lathe((x, 1.6, H2 + 2.9), [(1.5, 0), (1.46, 0.5), (1.2, 1.15), (0.7, 1.65), (0.28, 1.85), (0.24, 2.2), (0.12, 2.35), (0.04, 3.1), (0.002, 3.3)], cu, 32); b.ball((x, 1.6, H2 + 5.35), 0.15, gd, 14, 8)
    b.bz(4.5, w - 4.5, 16, 26, H2, H2 + 8.5, st, 0); b.box((cx, 21, H2 + 8.6), (w - 8.6, 10.4, 0.4), tr, 0.03); [b.box((4.5 + 3.6 * i, 15.95, H2 + 4.2), (0.5, 0.2, 8.4), tr, 0.02) for i in range(6)]; [b.box((cx + s * 4, 21, H2 + 9.3), (2.4, 2.0, 1.2), d['galv'], 0.04) for s in (-1, 1)]
    # canopy, lanterns, cases, banners, carpet
    b.bz(cx - 5.4, cx + 5.4, -2.0, 0, z0 + 4.12, z0 + 4.24, dk, 0.02); b.box((cx, -2.02, z0 + 4.2), (10.9, 0.08, 0.34), gd, 0.02); [b.box((cx + s * 5.42, -1.0, z0 + 4.2), (0.08, 2.0, 0.34), gd, 0.02) for s in (-1, 1)]; [b.bar((cx + q, -1.9, z0 + 4.25), (cx + q, -0.02, H1 + 0.25), 0.02, gd, 6) for q in (-5, -1.75, 1.75, 5)]; bulbs(b, along((cx - 5.4, -2.08, z0 + 4.06), (cx + 5.4, -2.08, z0 + 4.06), 0.3), glow('mq_bulb', 0xffd28a, 13, 2.2, body=(1, 0.95, 0.85)), 0.04)
    for x in (4.75, 22.25): b.pipe([(x, 0, z0 + 2.6), (x, -0.35, z0 + 2.75)], 0.025, gd, 7); b.prism([(-0.15, -0.15), (0.15, -0.15), (0.15, 0.15), (-0.15, 0.15)], 0, 0.5, win, off=(x, -0.4, z0 + 2.25)); b.lathe((x, -0.4, z0 + 2.75), [(0.24, 0), (0.03, 0.24)], gd, 4); b.box((x, -0.4, z0 + 2.22), (0.36, 0.36, 0.05), gd, 0.01)
    for x, i in ((2.4, 'bill1'), (24.6, 'bill2')): poster(b, W, i, x, z0 + 1.75, 1.35, 2.43, d)
    for x, c in ((2.4, rd), (24.6, rd)): G = [[(x + 0.62 * (q / 4 - 0.5) * 2, -0.36 - 0.05 * math.sin(q * 1.4 + r * 0.5), H1 + 4.2 - 3.2 * r / 10) for q in range(5)] for r in range(11)]; b.grid(G, c); b.grid([[(p[0], p[1] + 0.012, p[2]) for p in row[::-1]] for row in G], c); b.bar((x - 0.75, -0.36, H1 + 4.22), (x + 0.75, -0.36, H1 + 4.22), 0.025, gd, 8); [b.bar((x + s * 0.7, 0, H1 + 4.22), (x + s * 0.7, -0.36, H1 + 4.22), 0.018, gd, 6) for s in (-1, 1)]; mask(b, x, -0.44, H1 + 2.8, 0.62, gd, rd, c is rd and x > 9)
    b.bz(3.7, w - 3.7, -0.3, 0.5, z0 - 0.02, z0 + 0.004, tr, 0); cp = plain('th_carpet', 0xa01424, 0.95, bump=0.6, bscale=120); [b.box((cx, -0.14 - 0.32 * i, z0 - 0.16 * i + 0.012), (2.6, 0.33, 0.02), cp, 0) for i in range(6)]; [b.box((cx, -0.3 - 0.32 * i, z0 - 0.08 - 0.16 * i), (2.6, 0.02, 0.17), cp, 0) for i in range(5)]
    b.box((cx, -0.60, H2 + 1.1), (7.3, 0.034, 0.94), plain('th_band', 0x3a1020, 0.6), 0.006)          # a dark band: gold letters vanish on pale stone
    o = b.done(loc, rz, coll='places'); text('GRAND THEATRE', B.world(loc, rz, (cx, -0.62, H2 + 1.1)), 0.78, glow('th_letters', 0xffc870, 4.5, 0.35, body=(0.75, 0.42, 0.08)), rz, 0.05, c='places')
    for x in (4.75, 22.25): lamp('POINT', 'th_lantern', B.world(loc, rz, (x, -0.75, z0 + 2.4)), 40, 0xffc27c, 0.15)
    for x in ax: lamp('SPOT', 'th_up', B.world(loc, rz, (x, -1.0, H1 + 0.95)), 150, 0xffc890, 0.15, 95, aim=B.world(loc, rz, (x, 0.2, H2)))
    lamp('AREA', 'th_canopy', B.world(loc, rz, (cx, -1.0, z0 + 4.05)), 160, 0xffd9a0, 3, aim=B.world(loc, rz, (cx, -1.0, 0))); [lamp('SPOT', 'th_dome', B.world(loc, rz, (x, -0.8, H2 + 1.6)), 120, 0x9fd8ff, 0.2, 90, aim=B.world(loc, rz, (x, 1.6, H2 + 5))) for x in (1.9, w - 1.9)]
    [ropes(cx + s * 3.3 - 1.4, cx + s * 3.3 + 1.4, -2.75, 2).done((*B.world(loc, rz, (0, 0, 0))[:2], Z), rz, coll='street') for s in (-1, 1)]; F.planter(B.world(loc, rz, (1.6, -1.0, Z)), 0, 'red', 1.0); F.planter(B.world(loc, rz, (w - 1.6, -1.0, Z)), 0, 'white', 1.0); return o


# ------------------------------------------------------------------ bakery
def bakery(loc=(2, 10, 0), rz=0):
    """Sweet Crumbs gets its landmark: a giant cupcake over the parapet, a rolling-pin sign and iced trim."""
    d = m_(); H = B.G + 2 * B.FH; b = Batch('bakery_deco'); x, y, z = 4.5, 1.5, H + 1.9; pap = [plain('cup_a', 0xe9527f, 0.6, bump=0.2), plain('cup_b', 0xfff0d8, 0.6, bump=0.2)]; ic = plain('icing', 0xffc4dc, 0.35, coat=0.5, bump=0.15, bscale=12)
    b.box((x, y, z - 0.95), (2.3, 1.9, 1.9), pap[1], 0.05); [b.box((x, y, z - q), (2.42, 2.02, 0.16), pap[0], 0.04) for q in (0.08, 1.0)]
    for k in range(40): a0, a1 = 2 * math.pi * k / 40, 2 * math.pi * (k + 1) / 40; r = lambda q, h: ((0.86 + 0.3 * h) * (1.0 if q % 2 else 0.94)); P = [(x + r(k, 0) * math.cos(a0), y + r(k, 0) * math.sin(a0), z), (x + r(k + 1, 0) * math.cos(a1), y + r(k + 1, 0) * math.sin(a1), z), (x + r(k + 1, 1) * math.cos(a1), y + r(k + 1, 1) * math.sin(a1), z + 1.1), (x + r(k, 1) * math.cos(a0), y + r(k, 1) * math.sin(a0), z + 1.1)]; b.quad(P, pap[(k // 2) % 2])
    for i in range(5):                                                         # piped icing: rope coils
        R, rr, zz = 1.08 - 0.23 * i, 0.27 - 0.025 * i, z + 1.2 + 0.32 * i; n = 40; [b.ball((x + R * math.cos(2 * math.pi * k / n), y + R * math.sin(2 * math.pi * k / n), zz + 0.05 * math.sin(k * 0.9)), rr, ic, 10, 6) for k in range(0, n, 1 + i // 2)]
    b.ball((x, y, z + 2.62), 0.24, ic, 14, 8); b.ball((x, y, z + 2.95), 0.27, plain('cherry', 0xc8102e, 0.12, coat=1.0), 20, 12); b.pipe([(x, y, z + 3.2), (x + 0.06, y, z + 3.42), (x + 0.2, y, z + 3.56)], 0.02, d['frame_g'], 6); rng = random.Random(5)
    for i in range(70): a, k = rng.uniform(0, 6.28), rng.uniform(0, 1); R = 1.3 - 1.0 * k; b.box((x + R * math.cos(a), y + R * math.sin(a), z + 1.3 + 1.3 * k), (0.05, 0.15, 0.05), plain('spr%d' % (i % 5), (0xffd23f, 0x3a86c8, 0x8ac926, 0xe63946, 0xffffff)[i % 5], 0.4), 0.02, R=rotz(a) @ rotx(0.7) @ rotz(rng.uniform(0, 3)))
    ln = glow('neon_ff4fa0', 0xff4fa0, 9, 1.1); b.pipe([(x + 1.42 * math.cos(q), y - 0.0 + 1.42 * math.sin(q), z + 0.03) for q in [2 * math.pi * k / 40 for k in range(41)]], 0.03, ln, 7)
    for i in range(18): xx = 0.25 + 0.5 * i; b.lathe((xx, -0.36, H + 0.44), [(0.02, -0.34 - 0.12 * (i % 3)), (0.1, -0.24 - 0.08 * (i % 3)), (0.12, 0.05)], ic, 10); b.box((xx, -0.3, H + 0.5), (0.5, 0.22, 0.14), ic, 0.06)
    b.bar((8.6, -0.1, 5.35), (8.6, -1.75, 5.35), 0.02, d['iron'], 7); [b.bar((8.6, -0.55 - 0.8 * i, 5.35), (8.6, -0.55 - 0.8 * i, 5.0), 0.008, d['iron'], 5) for i in range(2)]; b.cyl((8.6, -0.95, 4.86), 0.17, 1.0, d['woodl'], 20, 'y'); [b.cyl((8.6, -0.95 + s * 0.66, 4.86), 0.06, 0.34, d['red'], 14, 'y') for s in (-1, 1)]; o = b.done(loc, rz, coll='places'); [lamp('SPOT', 'cupcake', B.world(loc, rz, (x + s * 2.0, -0.2, H + 1.6)), 120, 0xffd0e4, 0.12, 80, aim=B.world(loc, rz, (x, y, z + 1.6))) for s in (-1, 1)]; return o


# ------------------------------------------------------------------ Funland
def turn(o, a):
    """Turn a ride by a degrees; hanging cabins stay upright. o['ride'] = axis letter."""
    ax = 'xyz'.index(o['ride']); o.rotation_euler[ax] = math.radians(a)
    for k in o.children:
        if k.get('hang'): k.rotation_euler[ax] = -math.radians(a)
        if 'bob' in k: k.location.z = k['z0'] + 0.2 * math.sin(math.radians(a * 3.2) + k['bob'])


def ferris(x, y, rz, R=11.0, hc=13.95, n=12):
    """Big wheel, twelve gondolas of 3.3 x 3 m: a bench at each end, a gate on the boarding side, clear of every spoke all the way round."""
    d = m_(); wt = plain('ride_w', 0xf6f2ea, 0.4, coat=0.3); mg = plain('ride_m', 0xe6297a, 0.35, coat=0.4); cy = plain('ride_c', 0x12a5c8, 0.35, coat=0.4); yl = plain('ride_y', 0xffc21a, 0.35, coat=0.4); bl = glow('mq_bulb', 0xffd28a, 13, 2.2, body=(1, 0.95, 0.85)); nc, nm = glow('neon_cy', 0x35e0ff, 8, 1.0), glow('neon_mg', 0xff3fa8, 8, 1.0); c5 = [glow('rb%d' % i, c, 10, 1.6) for i, c in enumerate((0xff4fa0, 0x4fd0ff, 0xffe04a, 0x7dff6a))]; b = Batch('wheel'); P = lambda r, a, yy: (r * math.sin(a), yy, r * math.cos(a)); A = [2 * math.pi * k / 48 for k in range(49)]; W = 1.77
    for yy in (-W, W):
        s = 1 if yy > 0 else -1
        for r, t, m in ((R, 0.1, mg), (R * 0.84, 0.05, wt), (R * 0.34, 0.06, yl)): b.pipe([P(r, a, yy) for a in A], t, m, 8)
        b.pipe([P(R * 0.84, a, yy + s * 0.07) for a in A], 0.028, nc, 6); b.pipe([P(R * 0.34, a, yy + s * 0.08) for a in A], 0.028, nm, 6)
        for k in range(n): a = 2 * math.pi * k / n; b.bar(P(0.5, a, yy), P(R, a, yy), 0.06, wt, 8); h = a + math.pi / n; b.bar(P(R * 0.84, a, yy), P(R, h, yy), 0.032, wt, 6); b.bar(P(R * 0.84, a + 2 * math.pi / n, yy), P(R, h, yy), 0.032, wt, 6); b.bar(P(R * 0.34, a, yy), P(R * 0.84, h, yy), 0.03, cy, 6); b.bar(P(R * 0.34, a + 2 * math.pi / n, yy), P(R * 0.84, h, yy), 0.03, cy, 6); [b.ball(P(R * q / 14, a, yy + s * 0.09), 0.055, c5[(k + q) % 4], 6, 4) for q in range(2, 14)]
        bulbs(b, [P(R, 2 * math.pi * k / 96, yy + s * 0.13) for k in range(96)], bl, 0.068); b.cyl((0, yy, 0), 0.8, 0.18, mg, 28, 'y'); b.cyl((0, yy * 1.08, 0), 0.46, 0.16, yl, 22, 'y')
    for k in range(n): a = 2 * math.pi * k / n; b.bar(P(R * 0.955, a, -W), P(R * 0.955, a, W), 0.05, d['steel'], 10); b.bar(P(R * 0.34, a, -W), P(R * 0.34, a, W), 0.035, wt, 6); b.bar(P(R * 0.34, a, -W), P(R * 0.34, a + 2 * math.pi / n, W), 0.02, wt, 5)
    b.cyl((0, 0, 0), 0.24, 4.85, d['steel'], 18, 'y'); wh = b.done((x, y, Z + hc), rz, coll='places'); wh['ride'] = 'y'; wh.name = 'ferris'; C = (0xe6297a, 0xffc21a, 0x12a5c8, 0x7a4fc0, 0xff7a2f, 0x3fb54a); F0 = -3.0
    db = Batch('cabin_gate'); db.bz(0.02, 1.58, -0.03, 0.03, 0.07, 0.93, wt, 0.02); [db.bz(0.12 + 0.73 * q, 0.75 + 0.73 * q, -0.036, 0.036, 0.17, 0.8, yl, 0.012) for q in (0, 1)]; db.bar((0.02, 0, 0.96), (1.58, 0, 0.96), 0.032, d['chrome'], 10); db.box((1.5, -0.05, 0.86), (0.13, 0.05, 0.05), d['steel'], 0.01); ds = db.done(link=False)
    for i in range(6):                                                         # six colours, each used twice
        m = plain('cab%d' % i, C[i], 0.35, coat=0.5); b = Batch('cabin%d' % i); X, Y = 1.65, 1.50; z = F0
        b.box((0, 0, z - 0.05), (2 * X, 2 * Y, 0.1), d['steel'], 0.03); b.bz(-X + 0.06, X - 0.06, -Y + 0.06, Y - 0.06, z, z + 0.012, plain('cab_mat', 0x2a2d34, 0.9, bump=0.8, bscale=70), 0); b.box((0, 0, z - 0.13), (2 * X - 0.7, 2 * Y - 0.6, 0.08), m, 0.03)
        b.bz(-X, X, Y - 0.06, Y, z, z + 0.95, m, 0.02); [b.bz(s * X - (0.06 if s > 0 else 0), s * X + (0 if s > 0 else 0.06), -Y, Y, z, z + 0.95, m, 0.02) for s in (-1, 1)]; [b.bz(*sorted((s * X, s * 0.8)), -Y, -Y + 0.06, z, z + 0.95, m, 0.02) for s in (-1, 1)]; [b.box(c, w, wt, 0.0) for c, w in (((0, Y + 0.004, z + 0.62), (2 * X - 0.1, 0.012, 0.16)), ((X + 0.004, 0, z + 0.62), (0.012, 2 * Y - 0.1, 0.16)), ((-X - 0.004, 0, z + 0.62), (0.012, 2 * Y - 0.1, 0.16)))]
        [b.bar(p, q, 0.036, d['chrome'], 10) for p, q in (((-X + 0.03, Y - 0.03, z + 0.97), (X - 0.03, Y - 0.03, z + 0.97)), ((-X + 0.03, -Y + 0.03, z + 0.97), (-X + 0.03, Y - 0.03, z + 0.97)), ((X - 0.03, -Y + 0.03, z + 0.97), (X - 0.03, Y - 0.03, z + 0.97)), ((-X + 0.03, -Y + 0.03, z + 0.97), (-0.82, -Y + 0.03, z + 0.97)), ((0.82, -Y + 0.03, z + 0.97), (X - 0.03, -Y + 0.03, z + 0.97)))]; [b.bar((sx * (X - 0.05), sy * (Y - 0.05), z + 0.9), (sx * (X - 0.05), sy * (Y - 0.05), -0.52), 0.038, wt, 10) for sx in (-1, 1) for sy in (-1, 1)]
        for s in (-1, 1): b.bz(*sorted((s * (X - 0.07), s * (X - 0.62))), -Y + 0.07, Y - 0.07, z + 0.33, z + 0.41, plain('cab_seat', 0x23262e, 0.5, coat=0.2), 0.03); b.bz(*sorted((s * (X - 0.07), s * (X - 0.54))), -Y + 0.07, Y - 0.07, z + 0.01, z + 0.33, wt, 0.01); b.bz(*sorted((s * (X - 0.066), s * (X - 0.14))), -Y + 0.1, Y - 0.1, z + 0.45, z + 0.92, plain('cab_seat', 0x23262e, 0.5, coat=0.2), 0.03)
        T = [(-X - 0.14, -Y - 0.1), (X + 0.14, -Y - 0.1), (X + 0.14, Y + 0.1), (-X - 0.14, Y + 0.1)]; b.box((0, 0, -0.53), (2 * X + 0.24, 2 * Y + 0.16, 0.1), m, 0.03); b.cyl((0, 0, -0.585), 0.16, 0.02, glow('cab_lamp', 0xffe0a8, 7, 0.6), 18)
        for k in range(4):
            p, q = np.array(T[k]), np.array(T[(k + 1) % 4]); N = 8 if k % 2 == 0 else 6
            for j in range(N): u, v = p + (q - p) * j / N, p + (q - p) * (j + 1) / N; mm = (m, wt)[j % 2]; b.quad([(*u, -0.5), (*v, -0.5), (*(v * 0.34), -0.2), (*(u * 0.34), -0.2)], mm); b.quad([(*u, -0.68), (*v, -0.68), (*v, -0.5), (*u, -0.5)], mm); b.quad([(*(v * 0.998), -0.68), (*(u * 0.998), -0.68), (*(u * 0.998), -0.5), (*(v * 0.998), -0.5)], mm)
        b.quad([(*(np.array(p) * 0.34), -0.2) for p in T], m); [b.pipe([(0, s * 0.42, -0.21), (0, s * 0.42, -0.02)], 0.05, d['steel'], 10) for s in (-1, 1)]; [b.bar((q * 0.4, s * 0.42, -0.2), (0, s * 0.42, 0.0), 0.028, d['steel'], 8) for s in (-1, 1) for q in (-1, 1)]; [b.cyl((0, s * 0.42, 0), 0.1, 0.08, yl, 16, 'y') for s in (-1, 1)]; [b.ball(((-1.5 + 0.5 * k), s * (Y + 0.12), -0.7), 0.04, bl, 7, 5) for k in range(7) for s in (-1, 1)]; src = b.done(link=False)
        for k in (i, i + 6): a = 2 * math.pi * k / n; o = inst(src, P(R * 0.955, a, 0), 0, 1, 'places'); o.parent = wh; o['hang'] = 1; o.name = 'cabin_%02d' % k; g = inst(ds, (-0.8, -Y + 0.03, F0), 0, 1, 'places'); g.parent = o; g.name = 'cabgate_%02d' % k; g['lim'] = -100
    b = Batch('wheel_base'); mg2 = mg
    for s in (-1, 1): L = lambda t: 3.02 - 0.60 * t; [b.bar((q * 4.6, s * 3.02, 0), (0, s * 2.42, hc), 0.22, wt, 12, r2=0.15) for q in (-1, 1)]; [b.bar((-4.6 * (1 - t), s * L(t), hc * t), (4.6 * (1 - t), s * L(t), hc * t), 0.09, mg2, 8) for t in (0.3, 0.5, 0.7)]; [b.bar((-q * 4.6 * (1 - t0), s * L(t0), hc * t0), (q * 4.6 * (1 - t1), s * L(t1), hc * t1), 0.05, wt, 6) for q in (-1, 1) for t0, t1 in ((0.3, 0.5), (0.5, 0.7))]; b.cyl((0, s * 2.27, hc), 0.6, 0.38, yl, 26, 'y'); [b.pipe([(q * 4.6 * (1 - t), s * (L(t) + 0.23), hc * t) for t in np.linspace(0.04, 0.95, 14)], 0.026, (nc, nm)[q > 0], 6) for q in (-1, 1)]
    dk = plain('ride_deck', 0x2b6fc4, 0.5, coat=0.2, bump=0.2); sx_, sy_ = 3.10, 1.58; [b.bz(*q, 0, 0.36, dk, 0.03) for q in ((-5.4, 5.4, -3.6, -sy_), (-5.4, 5.4, sy_, 3.5), (-5.4, -sx_, -sy_ - .02, sy_ + .02), (sx_, 5.4, -sy_ - .02, sy_ + .02))]; b.bz(-sx_ - .02, sx_ + .02, -sy_ - .02, sy_ + .02, 0, 0.05, plain('cab_mat', 0x2a2d34, 0.9, bump=0.8, bscale=70), 0); [b.box((0, q * (sy_ + .04), 0.362), (2 * sx_ + .16, 0.08, 0.02), yl, 0.004) for q in (-1, 1)]; [b.box((q * (sx_ + .04), 0, 0.362), (0.08, 2 * sy_, 0.02), yl, 0.004) for q in (-1, 1)]          # a slot in the deck: the cabins sweep through it at the lowest point
    [b.box((q * 5.38, -0.1, 0.37), (0.14, 7.0, 0.06), yl, 0.01) for q in (-1, 1)]; b.bz(-1.1, 1.1, -3.6, -1.6, 0.36, 0.39, plain('cab_mat', 0x2a2d34, 0.9, bump=0.8, bscale=70), 0.004)
    for sx in (-1, 1): [b.bar((sx * (1.6 + 0.6 * i), -3.5, 0.35), (sx * (1.6 + 0.6 * i), -3.5, 1.35), 0.022, d['steel'], 6) for i in range(7)]; [b.bar((sx * 1.6, -3.5, h), (sx * 5.2, -3.5, h), 0.03, mm, 8) for h, mm in ((1.35, mg), (0.85, d['steel']))]
    [b.bz(-1.4, 1.4, -3.6 - 0.32 * (i + 1), -3.6 - 0.32 * i + 0.02, 0, 0.36 - 0.12 * (i + 1), d['steel'], 0.01) for i in range(2)]; X0 = 2.55; b.bz(X0 - 0.7, X0 + 0.7, -2.3, -2.0, 0.36, 1.35, mg, 0.02); b.bz(X0 - 0.74, X0 + 0.74, -2.42, -1.98, 1.35, 1.4, d['steel'], 0.01); b.bar((X0 - 0.3, -2.2, 1.4), (X0 - 0.38, -2.2, 1.72), 0.018, d['chrome'], 8); b.ball((X0 - 0.38, -2.2, 1.74), 0.045, d['red'], 12, 8); [b.cyl((X0 + 0.02 + 0.17 * k, -2.24, 1.41), 0.05, 0.03, (d['green'], yl, d['red'])[k], 16) for k in range(3)]
    b.done((x, y, Z + 0.02), rz, coll='places'); turn(wh, 0); return wh


def carousel(x, y, rz=0, R=5.2):
    d = m_(); cm = plain('car_c', 0xfff2dc, 0.4, coat=0.3); rd = plain('ride_r', 0xe0322f, 0.35, coat=0.4); tq = plain('car_t', 0x1fa39a, 0.35, coat=0.4); gd = plain('th_gold', 0xd9a441, 0.3, metal=0.85); bl = glow('mq_bulb', 0xffd28a, 13, 2.2, body=(1, 0.95, 0.85)); b = Batch('carousel_base'); b.lathe((0, 0, 0), [(R + 0.5, 0), (R + 0.5, 0.18), (R + 0.2, 0.18), (R + 0.2, 0.36)], tq, 48); b.done((x, y, Z + 0.02), rz, coll='places')
    b = Batch('carousel'); b.cyl((0, 0, 0.43), R, 0.12, d['woodl'], 48); b.lathe((0, 0, 0.36), [(R + 0.03, 0), (R + 0.03, 0.16)], gd, 48, caps=False); b.lathe((0, 0, 0.45), [(1.25, 0), (1.25, 3.7)], cm, 12); [(b.box((1.22 * math.cos(a), 1.22 * math.sin(a), 2.2), (0.06, 0.5, 2.4), d['mirror'], 0.01, rz=math.degrees(a)), b.box((1.25 * math.cos(a + math.pi / 12), 1.25 * math.sin(a + math.pi / 12), 2.2), (0.1, 0.1, 3.4), gd, 0.02, rz=math.degrees(a) + 15)) for a in [math.pi / 12 + math.pi * k / 6 for k in range(12)]]
    sector(b, (0, 0, 4.25), [(R + 0.35, 0), (R * 0.5, 1.15), (0.35, 1.75)], [rd, cm], 24); b.lathe((0, 0, 4.15), [(0.3, 0), (R + 0.3, 0.05)], cm, 48, caps=False); sector(b, (0, 0, 3.62), [(R + 0.37, 0), (R + 0.37, 0.66)], [tq, cm], 24)
    for k in range(24): a = 2 * math.pi * (k + 0.5) / 24; q = (R + 0.4); b.box((q * math.cos(a), q * math.sin(a), 3.95), (0.05, 0.75, 0.42), gd if k % 2 else d['mirror'], 0.1, rz=math.degrees(a)); b.lathe((q * math.cos(a), q * math.sin(a), 3.62), [(0.36, -0.025), (0.36, 0.025)], (tq, cm)[k % 2], 16, R=rotz(a) @ roty(math.pi / 2))
    for k in range(72): a = 2 * math.pi * k / 72; 0
    [bulbs(b, [((R + 0.42) * math.cos(2 * math.pi * k / 72), (R + 0.42) * math.sin(2 * math.pi * k / 72), z) for k in range(72)], bl, 0.05) for z in (3.55, 4.32)]
    b.lathe((0, 0, 5.95), [(0.35, 0), (0.1, 0.3), (0.3, 0.55), (0.05, 0.8), (0.02, 1.6)], gd, 16); b.quad([(0, 0, 7.1), (0.8, 0.1, 7.2), (0.8, 0.1, 7.5), (0, 0, 7.55)], rd); b.quad([(0, 0.003, 7.55), (0.8, 0.103, 7.5), (0.8, 0.103, 7.2), (0, 0.003, 7.1)], rd)
    HC = (0xffffff, 0x8a5a3a, 0xf4c04a, 0x9fd0ff, 0xf7a6c1, 0x2b2b30, 0xc7e08a); SC = (0xe63946, 0x3a86c8, 0x6a4c93, 0x1f8a4a, 0xff7f51)
    HO = []; b_ = b
    for ring, n, ph in ((R - 0.85, 12, 0), (R - 2.25, 8, 0.2)):
        for k in range(n):
            a = 2 * math.pi * k / n + ph; h = 1.52; hb = Batch('horse'); hm = plain('horse%d' % ((k + n) % 7), HC[(k + n) % 7], 0.45, coat=0.3); sm = plain('saddle%d' % (k % 5), SC[k % 5], 0.4, coat=0.3); mn = plain('mane%d' % (k % 3), (0x3b2417, 0xf6ecd8, 0xffb703)[k % 3], 0.7); c = (ring * math.cos(a), ring * math.sin(a)); b.bar((*c, 0.45), (*c, 4.15), 0.028, gd, 8); HO.append((hb, (*c, h), math.degrees(a) + 90, k * 2.1 + ring)); bb, b = b, hb
            b.box((0, 0, 0), (0.95, 0.34, 0.42), hm, 0.08); b.box((0.52, 0, 0.36), (0.26, 0.24, 0.66), hm, 0.07, R=roty(0.5)); b.box((0.8, 0, 0.66), (0.44, 0.22, 0.24), hm, 0.06, R=roty(0.35)); [b.box((0.68, s * 0.07, 0.84), (0.06, 0.05, 0.13), hm, 0.015) for s in (-1, 1)]; b.box((0.45, 0, 0.5), (0.1, 0.09, 0.66), mn, 0.03, R=roty(0.5)); b.box((-0.56, 0, -0.02), (0.14, 0.12, 0.5), mn, 0.04, R=roty(0.5)); [b.box((px, s * 0.11, -0.42), (0.13, 0.12, 0.56), hm, 0.03, R=roty(t)) for px, t, s in ((0.42, -0.7, -1), (0.32, -0.3, 1), (-0.38, 0.6, -1), (-0.32, 0.25, 1))]
            b.box((-0.02, 0, 0.23), (0.46, 0.37, 0.07), sm, 0.03); b.box((-0.22, 0, 0.3), (0.07, 0.32, 0.14), sm, 0.03); b.box((-0.02, 0, 0.0), (0.12, 0.36, 0.45), sm, 0.01); [b.ball((0.84, s * 0.112, 0.7), 0.026, d['dark'], 7, 5) for s in (-1, 1)]; b.box((0.36, 0, 0.05), (0.1, 0.36, 0.3), gd, 0.02); [b.pipe([(0.98, s * 0.1, 0.6), (0.62, s * 0.17, 0.4), (0.22, s * 0.1, 0.34)], 0.012, d['dark'], 5) for s in (-1, 1)]; b = bb
    o = b.done((x, y, Z + 0.02), rz, coll='places'); o['ride'] = 'z'; o.name = 'carousel'
    for i, (hb, p, r_, ph) in enumerate(HO): h_ = hb.done((0, 0, 0), 0, coll='places'); h_.parent = o; h_.location = p; h_.rotation_euler = (0, 0, math.radians(r_)); h_['bob'], h_['z0'] = ph, p[2]; h_.name = 'horse_%02d' % i
    turn(o, 0); lamp('POINT', 'carousel', (x + 2.2, y - 2.2, 3.7), 160, 0xffd9a0, 0.5); lamp('POINT', 'carousel', (x - 2.4, y + 2.0, 3.7), 160, 0xffd9a0, 0.5); return o


NEO = {'rings': 1, 'corn': 1, 'darts': 1}


def booth(img, x, y, rz, c1, c2, kind):
    """Game stall: striped hipped roof, counter, lit sign, prizes and its own game."""
    d = m_(); m1, m2 = B.awning_mats(c1, c2); pm = plain('bo_%06x' % c1, c1, 0.45, coat=0.25); wt = d['whiteP']; bl = glow('mq_bulb', 0xffd28a, 13, 2.2, body=(1, 0.95, 0.85)); b = Batch('booth_' + kind); w, D = 4.4, 3.0; [b.box((sx * (w / 2 - 0.06), sy * D / 2 + D / 2, 1.35), (0.13, 0.13, 2.7), wt, 0.015) for sx in (-1, 1) for sy in (-1, 1)]; [b.bz(-w / 2 + w * i / 10, -w / 2 + w * (i + 1) / 10, D - 0.03, D + 0.03, 0, 2.7, (m1, m2)[i % 2], 0) for i in range(10)]; [b.bz(s * w / 2 - 0.03, s * w / 2 + 0.03, 0.05 + 0.4214 * i, 0.05 + 0.4214 * (i + 1), 0, 2.7, (m1, m2)[i % 2], 0) for s in (-1, 1) for i in range(7)]; n = 10
    [b.bz(-w / 2 + w * i / n, -w / 2 + w * (i + 1) / n, -0.05, 0.05, 0, 0.95, (pm, wt)[i % 2], 0) for i in range(n)]; b.bz(-w / 2 - 0.05, w / 2 + 0.05, -0.2, 0.35, 0.95, 1.02, d['woodl'], 0.01); b.bz(-w / 2, w / 2, 0, D, 0.0, 0.06, d['plank'], 0)
    ap = (0, D / 2, 4.0); E = [(-w / 2 - 0.35, -0.45, 2.75), (w / 2 + 0.35, -0.45, 2.75), (w / 2 + 0.35, D + 0.3, 2.75), (-w / 2 - 0.35, D + 0.3, 2.75)]
    for k in range(4):
        p, q = np.array(E[k]), np.array(E[(k + 1) % 4])
        for i in range(8): u, v = p + (q - p) * i / 8, p + (q - p) * (i + 1) / 8; b.tri([u, v, ap], (m1, m2)[i % 2]); b.tri([v - [0, 0, 0.012], u - [0, 0, 0.012], np.array(ap) - [0, 0, 0.012]], m2); b.quad([u - [0, 0, 0.3], v - [0, 0, 0.3], v, u], (m1, m2)[i % 2]); mid_ = np.array([0, D / 2, 0]); k_ = lambda t: t + (mid_ * [1, 1, 0] - t * [1, 1, 0]) * 0.008; b.quad([k_(v) - [0, 0, 0.3], k_(u) - [0, 0, 0.3], k_(u), k_(v)], (m1, m2)[i % 2])
    b.pipe([(p[0] * 1.012, p[1] - 0.02 if p[1] < 0 else p[1] + 0.02, 2.43) for p in (*E, E[0])], 0.026, glow('neon_cy', 0x35e0ff, 8, 1.0) if NEO.get(kind) else glow('neon_mg', 0xff3fa8, 8, 1.0), 7); b.bar(ap, (0, D / 2, 4.7), 0.03, d['steel'], 7); b.tri([(0, D / 2, 4.7), (0.6, D / 2 + 0.05, 4.55), (0, D / 2, 4.4)], pm); b.tri([(0, D / 2 + 0.003, 4.4), (0.6, D / 2 + 0.053, 4.55), (0, D / 2 + 0.003, 4.7)], pm); b.box((0, -0.56, 3.15), (3.9, 0.12, 1.24), d['dark'], 0.02); bulbs(b, along((-1.95, -0.62, 3.8), (1.95, -0.62, 3.8), 0.2) + along((-1.95, -0.62, 2.5), (1.95, -0.62, 2.5), 0.2) + along((-1.98, -0.62, 2.55), (-1.98, -0.62, 3.75), 0.2) + along((1.98, -0.62, 2.55), (1.98, -0.62, 3.75), 0.2), bl, 0.045)
    rnd = random.Random(kind); C = (0xe63946, 0xffb703, 0x3a86c8, 0x8ac926, 0xf7a6c1, 0x9b5de5, 0x8a5a3a)
    def plush(px, py, pz, i, s=1.0): m = plain('plush%d' % (i % 7), C[i % 7], 0.95, bump=0.8, bscale=90); b.ball((px, py, pz), 0.13 * s, m, 10, 7); b.ball((px, py - 0.02, pz + 0.18 * s), 0.1 * s, m, 10, 7); [b.ball((px + q * 0.08 * s, py, pz + 0.27 * s), 0.036 * s, m, 7, 5) for q in (-1, 1)]; [b.ball((px + q * 0.035 * s, py - 0.115 * s, pz + 0.2 * s), 0.014 * s, d['dark'], 6, 4) for q in (-1, 1)]; [b.ball((px + q * 0.1 * s, py - 0.06 * s, pz - 0.09 * s), 0.05 * s, m, 7, 5) for q in (-1, 1)]
    for r in range(2): b.bz(-w / 2 + 0.1, w / 2 - 0.1, D - 0.4, D - 0.06, 1.55 + 0.6 * r, 1.58 + 0.6 * r, wt, 0); [plush(-1.85 + 0.46 * i, D - 0.24, 1.72 + 0.6 * r, i + 3 * r) for i in range(9)]
    if kind == 'rings':
        b.bz(-1.7, 1.7, 1.08, 2.22, 0.55, 0.62, d['wood'], 0.01); [IN.bottle(b, -1.5 + 0.3 * i, 1.17 + 0.23 * j, 0.62, (d['wine'], d['frame_g'], d['cola'])[(i + j) % 3], 0.3) for i in range(11) for j in range(5)]
    elif kind == 'shoot':
        for r in range(2):
            y_ = 1.5 + 0.55 * r; zz = 0.75 + 0.35 * r; b.bz(-1.9, 1.9, y_ - 0.02, y_ + 0.02, zz - 0.1, zz + 0.1, d['blue'], 0); [b.cyl((-1.8 + 0.4 * i + 0.2 * r, y_ - 0.03, zz + 0.1), 0.2, 0.02, d['blue'], 14, 'y') for i in range(9)]
    elif kind == 'corn':
        b.box((0.9, 0.9, 1.05), (1.1, 0.8, 0.5), d['red'], 0.03); glazed(b, 0.38, 1.42, 1.3, 2.15, 0.52, d['glassc'], d['brass'], 1, 1, 0.04); b.box((0.9, 0.9, 2.22), (1.1, 0.8, 0.14), d['red'], 0.03); pc = plain('popcorn', 0xfff0b8, 0.9, bump=0.8, bscale=60); [b.ball((0.45 + 0.9 * rnd.random(), 0.6 + 0.6 * rnd.random(), 1.32 + 0.26 * rnd.random() ** 2), 0.045, pc, 6, 4) for _ in range(150)]
        for i in range(7): px = -1.9 + 0.3 * i; b.lathe((px, 0.08, 1.02), [(0.07, 0), (0.1, 0.24)], (d['red'], wt)[i % 2], 12); [b.ball((px + 0.055 * math.cos(k), 0.08 + 0.055 * math.sin(k), 1.28 + 0.02 * (k % 3)), 0.04, pc, 6, 4) for k in range(7)]
    elif kind == 'candy':
        cc = [plain('ccandy%d' % i, c, 0.95, bump=1.0, bscale=40) for i, c in enumerate((0xffb3d9, 0xb3e0ff, 0xfff0a8))]; b.lathe((0.9, 1.0, 1.02), [(0.5, -0.1), (0.52, 0.2), (0.5, 0.22), (0.44, 0.04), (0.1, 0.02), (0.0005, 0.02)], d['chrome'], 32, caps=False); b.box((0.9, 1.0, 0.5), (1.0, 0.86, 0.86), pm, 0.04)
        for i in range(7): px = -1.95 + 0.36 * i; b.bar((px, 0.08, 1.02), (px, 0.08, 1.35), 0.012, wt, 6); [b.ball((px + 0.06 * math.cos(2.1 * k), 0.08 + 0.05 * math.sin(2.1 * k), 1.38 + 0.05 * k), 0.12 - 0.012 * k, cc[i % 3], 10, 7) for k in range(5)]
    elif kind == 'darts':
        b.bz(-1.9, 1.9, 2.3, 2.36, 0.7, 1.5, d['wood'], 0.01); [b.smooth_lathe((-1.7 + 0.31 * i, 2.22, 0.9 + 0.3 * j), [(0.001, -0.12), (0.06, -0.08), (0.105, 0.02), (0.08, 0.1), (0.001, 0.13)], plain('ball%d' % ((i + 2 * j) % 6), (0xe63946, 0xffb703, 0x3a86c8, 0x8ac926, 0xff7fc0, 0x9b5de5)[(i + 2 * j) % 6], 0.2, coat=0.8), 12) for i in range(12) for j in range(2) if (i * 7 + j * 3) % 11]; [b.bar((-1.5 + 0.12 * i, 0.0, 1.03), (-1.46 + 0.12 * i, 0.2, 1.03), 0.008, (d['red'], d['blue'])[i % 2], 5, r2=0.002) for i in range(8)]
    elif kind == 'guess':
        b.cyl((-1.1, 1.2, 0.12), 0.45, 0.12, d['red'], 26); b.box((-1.1, 1.62, 0.9), (0.14, 0.14, 1.6), d['red'], 0.02); b.cyl((-1.1, 1.5, 1.75), 0.34, 0.12, d['brass'], 28, 'y'); b.cyl((-1.1, 1.43, 1.75), 0.29, 0.02, wt, 28, 'y'); [b.box((-1.1 + 0.24 * math.sin(q), 1.415, 1.75 + 0.24 * math.cos(q)), (0.015, 0.01, 0.05), d['dark'], 0, R=roty(q)) for q in [math.pi * k / 6 for k in range(12)]]; b.box((-1.02, 1.41, 1.8), (0.2, 0.01, 0.02), d['red'], 0, R=roty(-0.6)); [b.box((0.6 + 0.5 * i, 0.08, 1.12 + 0.03 * i), (0.3, 0.2, 0.2 + 0.06 * i), (d['blue'], d['yellow'], d['green'])[i], 0.02) for i in range(3)]
    b.done((x, y, Z + 0.02), rz, coll='places'); p = ST.off(x, y, rz, 0, -0.625); ST.pic(img, (*p, Z + 0.02 + 3.15), 3.75, 1.12, rz, lit=1.4, c='places'); q = ST.off(x, y, rz, 0, 1.2); lamp('AREA', 'booth', (*q, Z + 2.68), 110, 0xffe0b0, 1.6, aim=(*q, 0), night_only=False)


def tester(x, y, rz):
    """High striker with a puck that climbs: o['joint'] = 'puck', travel 4.6 m."""
    d = m_(); pp = plain('st_p', 0x6a3fa0, 0.4, coat=0.3); yl = d['yellow']; b = Batch('tester'); b.box((0, 0.15, 0.1), (1.7, 1.3, 0.2), pp, 0.03); b.box((0, 0.3, 3.1), (0.72, 0.22, 5.9), pp, 0.03); [b.box((s * 0.4, 0.28, 3.1), (0.09, 0.28, 5.9), yl, 0.02) for s in (-1, 1)]; [b.box((s * 0.06, 0.17, 3.1), (0.025, 0.04, 5.3), d['steel'], 0) for s in (-1, 1)]; C = (0x3a86c8, 0x2ec4b6, 0x8ac926, 0xffd23f, 0xff7f51, 0xe63946)
    [b.box((s * 0.22, 0.18, 0.95 + 0.76 * i), (0.22, 0.03, 0.68), plain('stc%d' % i, C[i], 0.5), 0.01) for i in range(6) for s in (-1, 1)]; b.smooth_lathe((0, 0.05, 6.15), [(0.3, 0), (0.28, 0.08), (0.2, 0.25), (0.06, 0.34), (0.001, 0.36)], d['brass'], 20); b.lathe((0, -0.35, 0.2), [(0.3, 0), (0.3, 0.1), (0.26, 0.14)], d['red'], 24); st = [(0.62 * (1 if k % 2 == 0 else 0.45) * math.cos(math.pi / 2 + math.pi * k / 5), 0.62 * (1 if k % 2 == 0 else 0.45) * math.sin(math.pi / 2 + math.pi * k / 5)) for k in range(10)]; b.prism(st, 0, 0.1, glow('star', 0xffd23f, 6, 0.9), R=RX, off=(0, 0.35, 7.0)); bulbs(b, [(s * 0.4, 0.12, 0.6 + 0.3 * i) for s in (-1, 1) for i in range(19)], glow('mq_bulb', 0xffd28a, 13, 2.2, body=(1, 0.95, 0.85)), 0.045)
    b.done((x, y, Z + 0.02), rz, coll='places'); b = Batch('puck'); b.box((0, 0, 0), (0.24, 0.08, 0.14), d['red'], 0.02); o = b.done((*ST.off(x, y, rz, 0, 0.1), Z + 0.62), rz, coll='places'); o['joint'] = 'puck'; o['lim'] = 5.3
    for t, z, s in (('SPONGE', 5.05, 0.13), ('BRUTUS', 4.29, 0.13), ('OK', 3.53, 0.17), ('MEH', 2.77, 0.16), ('OH NO', 2.01, 0.14), ('BIX', 1.25, 0.17)): text(t, (*ST.off(x, y, rz, 0, 0.158), Z + z), s, d['whiteP'], rz, 0.004, c='places')


def swings(x, y):
    """Wave swinger: chairs hang on chains around a crown."""
    d = m_(); rd = plain('ride_m', 0xe6297a, 0.35, coat=0.4); cm = plain('car_c', 0xfff2dc, 0.4, coat=0.3); tq = plain('car_t', 0x1fa39a, 0.35, coat=0.4); gd = plain('th_gold', 0xd9a441, 0.3, metal=0.85); bl = glow('mq_bulb', 0xffd28a, 13, 2.2, body=(1, 0.95, 0.85)); b = Batch('swing_base'); b.lathe((0, 0, 0), [(6.2, 0), (6.2, 0.12), (1.5, 0.12), (1.3, 0.7), (0.75, 0.9), (0.6, 7.4)], cm, 40); [b.lathe((0, 0, 1.2 + 1.5 * i), [(0.76 - 0.03 * i, 0), (0.76 - 0.03 * i, 0.5)], (rd, tq)[i % 2], 28, caps=False) for i in range(4)]; b.done((x, y, Z + 0.02), 0, coll='places')
    b = Batch('swing_crown'); sector(b, (0, 0, 7.3), [(4.4, 0), (4.4, 0.9), (0.4, 1.9)], [rd, cm, tq, cm], 24); b.lathe((0, 0, 7.28), [(0.3, 0.02), (4.4, 0)], cm, 40, caps=False); b.lathe((0, 0, 9.2), [(0.4, 0), (0.15, 0.4), (0.3, 0.7), (0.02, 1.4)], gd, 16)
    for k in range(48): a = 2 * math.pi * k / 48; [b.ball((4.44 * math.cos(a), 4.44 * math.sin(a), z), 0.06, bl, 6, 4) for z in (7.35, 8.15)]
    for k in range(16):
        a = 2 * math.pi * k / 16; r0 = 4.1 if k % 2 else 3.2; b.push((r0 * math.cos(a), r0 * math.sin(a), 0), math.degrees(a) + 90); [b.bar((px, py, 1.72 if py < 0 else 1.4), (px * 0.6, 0, 7.3), 0.009, d['steel'], 4) for px in (-0.24, 0.24) for py in (-0.16, 0.16)]; m = plain('saddle%d' % (k % 5), (0xe63946, 0x3a86c8, 0x6a4c93, 0x1f8a4a, 0xff7f51)[k % 5], 0.4, coat=0.3); b.box((0, 0, 1.18), (0.5, 0.42, 0.05), m, 0.015); b.box((0, 0.2, 1.45), (0.5, 0.05, 0.5), m, 0.015); [b.box((s * 0.25, 0, 1.38), (0.03, 0.4, 0.04), d['steel'], 0.005) for s in (-1, 1)]; b.bar((-0.25, -0.2, 1.4), (0.25, -0.2, 1.4), 0.014, d['steel'], 6); [b.bar((s * 0.25, 0.18, 1.2), (s * 0.25, 0.18, 1.42), 0.012, d['steel'], 5) for s in (-1, 1)]; b.pop()
    o = b.done((x, y, Z + 0.02), 0, coll='places'); o['ride'] = 'z'; lamp('POINT', 'swinger', (x + 2.5, y - 2.5, 6.7), 200, 0xffd0a0, 0.4); return o


def bigtop(x, y, R=6.8):
    d = m_(); m1, m2 = B.awning_mats(0xd22c2c, 0xfff4e3); b = Batch('bigtop'); sector(b, (0, 0, 0), [(R, 0), (R, 3.1)], [m1, m2], 28); sector(b, (0, 0, 3.1), [(R + 0.35, -0.05), (R * 0.45, 2.5), (0.3, 5.2)], [m1, m2], 28); sector(b, (0, 0, 2.65), [(R + 0.36, 0), (R + 0.36, 0.42)], [m2, m1], 28)
    a = -math.pi / 2; b.box((0, -R - 0.02, 1.35), (2.3, 0.2, 2.7), d['dark'], 0.02); [b.grid([[(s * (0.35 + 0.9 * q / 4) * (0.75 + 0.25 * abs(t / 6 - 0.35)), -R - 0.16 - 0.05 * math.sin(q * 2.2), 2.75 - 2.7 * t / 6) for q in range(5)][::s] for t in range(7)], m1) for s in (-1, 1)]; b.box((0, -R - 0.3, 3.0), (3.0, 0.14, 0.6), d['yellow'], 0.03); [b.bar(((R + 0.2) * math.cos(q), (R + 0.2) * math.sin(q), 3.0), ((R + 1.6) * math.cos(q), (R + 1.6) * math.sin(q), 0.05), 0.014, d['whiteP'], 5) for q in [2 * math.pi * k / 14 + 0.22 for k in range(14)]]; b.bar((0, 0, 8.2), (0, 0, 9.8), 0.05, d['steel'], 8)
    for s in (0, 1): P = [(0, 0.003 * s, 9.75), (0, 0.003 * s, 9.15), (1.4, 0.15 + 0.003 * s, 9.4)]; b.tri(P[::-1] if s else P, d['yellow'])
    b.done((x, y, Z + 0.02), 0, coll='places'); text('THE BIG FLOP', (x, y - R - 0.375, Z + 3.02), 0.36, d['red'], 0, 0.01, c='places'); lamp('POINT', 'bigtop', (x, y - R - 1.2, 2.6), 90, 0xffd9a0, 0.3)


def funland():
    """Gate on the avenue, midway with stalls on the west, rides on the east, wheel turned to face the town."""
    d = m_(); rnd = random.Random(6); z = Z + 0.02; b = Batch('fair_floor'); mid = pbr('midway', 'herringbone_pavement', 0.45, tint=0xe0b08a, grey=True, nrm=0.9, dirt=0.3, wet=True, ground=True); ed = pbr('plazaedge', 'granite_tile', 0.7, tint=0xf0e6d4, grey=True, dirt=0.2, wet=True); grd = pbr('fairgrit', 'brushed_concrete', 0.3, tint=0xd8c4a0, grey=True, nrm=0.8, dirt=0.35, wet=True, ground=True)
    b.bz(97.2, 104.2, 9.9, 97, 0.1, z + 0.02, mid, 0); [b.bz(x - 0.12, x + 0.12, 9.9, 97, 0.1, z + 0.035, ed, 0.01) for x in (97.1, 104.3)]; b.bz(88.6, 97.0, 27, 97, 0.1, z + 0.012, grd, 0); b.bz(104.4, 131, 27, 97, 0.1, z + 0.012, grd, 0); pr = [plain('fairp%d' % i, c, 0.75, bump=0.3) for i, c in enumerate((0xe8665a, 0xf4c04a, 0x5aa9d6))]
    for cx_, cy_, r in ((112.6, 38.4, 6.3), (113.5, 86.5, 6.8)): [b.lathe((cx_, cy_, z + 0.012), [(r + 0.5 * i, 0.0), (r + 0.5 * i, 0.004), (r + 0.5 * i + 0.3, 0.004), (r + 0.5 * i + 0.3, 0)], pr[i], 64, caps=False) for i in range(3)]
    b.done(coll='ground')
    # gate between the two buildings
    rd = plain('ride_m', 0xe6297a, 0.35, coat=0.4); wt = plain('ride_w', 0xf6f2ea, 0.4, coat=0.3); bu = plain('ride_c', 0x12a5c8, 0.35, coat=0.4); yl = plain('ride_y', 0xffc21a, 0.35, coat=0.4); bl = glow('mq_bulb', 0xffd28a, 13, 2.2, body=(1, 0.95, 0.85)); b = Batch('fair_gate'); gx, gy = 100.7, 12.2
    for s in (-1, 1):
        x = s * 4.6; b.box((x, 0, 2.6), (1.9, 1.9, 5.2), wt, 0.04); [b.box((x, 0, 0.5 + 0.86 * i), (1.94, 1.94, 0.42), (rd, bu)[s > 0], 0.03) for i in range(6)]; b.box((x, 0, 5.35), (2.3, 2.3, 0.3), yl, 0.04); sector(b, (x, 0, 5.5), [(1.45, 0), (0.5, 1.5), (0.04, 2.5)], [rd, wt] if s < 0 else [bu, wt], 16); b.bar((x, 0, 7.9), (x, 0, 9.0), 0.03, d['steel'], 7); [b.tri([(x, q, 9.0), (x, q, 8.45), (x + 0.9, 0.1 + q, 8.7)][::r], yl) for q, r in ((0, -1), (0.004, 1))]
        b.box((x, -0.98, 1.6), (1.1, 0.06, 0.95), d['room_warm2'], 0.01); b.box((x, -1.12, 1.08), (1.4, 0.36, 0.07), d['woodl'], 0.01); bulbs(b, along((x - 1.1, -1.16, 5.35), (x + 1.1, -1.16, 5.35), 0.22), bl, 0.055)
        lamp('SPOT', 'gate', (gx + x, gy - 1.5, 3.4), 60, 0xffd9a0, 0.1, 120)
    A = [math.pi * k / 20 for k in range(21)]; top = lambda a, r: (r * math.cos(a), 5.2 + (r - 3.6) * 1.0 + 1.35 * math.sin(a)); P = [top(a, 3.7) for a in A]; Q = [(3.7 * math.cos(a), 6.9 + 1.7 * math.sin(a)) for a in A]
    for i in range(20): (x0, z0), (x1, z1), (x2, z2), (x3, z3) = P[i], P[i + 1], Q[i + 1], Q[i]; [b.quad(k, m) for k, m in (([(x1, -0.16, z1), (x0, -0.16, z0), (x3, -0.16, z3), (x2, -0.16, z2)], rd), ([(x0, 0.16, z0), (x1, 0.16, z1), (x2, 0.16, z2), (x3, 0.16, z3)], rd), ([(x3, -0.16, z3), (x3, 0.16, z3), (x2, 0.16, z2), (x2, -0.16, z2)], yl), ([(x0, 0.16, z0), (x0, -0.16, z0), (x1, -0.16, z1), (x1, 0.16, z1)], yl))]; bulbs(b, [((x3 + x2) / 2, -0.2, (z3 + z2) / 2 - 0.1), ((x0 + x1) / 2, -0.2, (z0 + z1) / 2 + 0.1)], bl, 0.07)
    for i in range(5): x = -2.9 + 1.45 * i; b.box((x, 0, 0.55), (0.24, 0.9, 1.1), d['steel'], 0.03); [b.bar((x + 0.12, 0.0, 0.85), (x + 0.12 + 0.44 * math.cos(q), 0.44 * math.sin(q) * 0.5, 0.85 - 0.12 * abs(math.sin(q))), 0.018, d['chrome'], 6) for q in (0.0, 0.9, -0.9)] if i < 4 else None
    b.done((gx, gy, Z), 0, coll='places'); C = (0xffe600, 0xffffff)
    for i, c in enumerate('FUNLAND'): a = math.radians(90 + (3 - i) * 17.5); text(c, (gx + 3.35 * math.cos(a), gy - 0.2, Z + 6.0 + 1.52 * math.sin(a) - 0.12), 1.15, glow('fun%d' % (i % 2), C[i % 2], 5, 1.0), (0), 0.07, c='places')
    for s in (-1, 1): ST.pic('fair_prices', (gx + s * 4.6, gy - 1.012, Z + 3.1), 1.2, 0.9, 0, lit=0.8, c='places')
    # stalls face the midway
    for img, y, c1, k in (('fair_rings', 34.0, 0xe6297a, 'rings'), ('fair_shoot', 41.0, 0x12a5c8, 'shoot'), ('fair_corn', 48.0, 0xffb81c, 'corn')): booth(img, 95.0, y, 90, c1, 0xfff4e3, k)
    for img, y, c1, k in (('fair_candy', 49.0, 0xe9629f, 'candy'), ('fair_darts', 73.5, 0x12a5c8, 'darts'), ('fair_guess', 92.0, 0x7a4fc0, 'guess')): booth(img, 106.6, y, -90, c1, 0xfff4e3, k)
    queue(112.6, 31.4, 4, 2); queue(108.6, 57.6, 3, 2, 52); facehole(100.9, 95.6); bales([(105.9, 54.3, 10), (107.25, 54.0, 84), (92.2, 62.2, 80), (107.0, 81.0, 20), (90.6, 85.6, 0), (90.7, 85.6, 4, 0.5), (90.4, 87.0, 12)]); popper(91.4, 90.6)
    tester(94.6, 55.0, 90); ST.pic('fair_strong', (93.6, 58.9, Z + 1.7), 3.0, 0.9, 90, lit=0.8, c='places'); q = Batch('strongboard'); q.box((93.54, 58.9, Z + 1.7), (0.08, 3.15, 1.05), d['dark'], 0.02); [q.box((93.5, 58.9 + s * 1.2, Z + 0.9), (0.1, 0.1, 1.8), d['wood'], 0.01) for s in (-1, 1)]; q.done(coll='places')
    carousel(112.6, 38.4); ferris(117.5, 62.5, -38); swings(113.5, 86.5); bigtop(127.0, 86.0, 4.6)
    b = Batch('festoon_fair'); C5 = (0xe63946, 0xffb703, 0x3a86c8, 0x8ac926, 0xff7f51)
    for y in range(30, 97, 11):
        for x in (97.7, 103.7): F.lamp_plaza((x, y, z + 0.02), 0)
    for i, y in enumerate(range(24, 92, 11)):                                  # poles with crossed festoons and pennants
        for x in (96.9, 104.5): F.pole((x, y, z), 5.2)
        F.strings([(96.9, y, z + 5.15), (104.5, y + 11 if i < 6 else y, z + 5.15)], 0.6); p, q = np.array((104.5, y, z + 5.0)), np.array((96.9, y + 11 if i < 6 else y - 11, z + 5.0)); L = np.linalg.norm(q - p); n = int(L / 0.5); K = [p + (q - p) * t - np.array([0, 0, 2.0 * t * (1 - t)]) for t in np.linspace(0, 1, n + 1)]; b.pipe(K, 0.008, d['whiteP'], 4)
        for j in range(n): a, c = K[j], K[j + 1]; m = plain('pen%d' % (j % 5), C5[j % 5], 0.8); u = [a * 0.9 + c * 0.1, a * 0.1 + c * 0.9, (a + c) / 2 - [0, 0, 0.36]]; b.tri(u, m); b.tri(u[::-1], m)
    b.done(coll='walls')
    for x, y, r in ((98.0, 60.5, 90), (98.0, 68, 90), (103.4, 47, -90), (103.4, 55, -90), (103.4, 76, -90)): F.bench((x, y, z + 0.02), r); F.bin_((x, y + 1.5, z + 0.02), r, 'blue')
    for x, y, c in ((91.0, 66.0, 0), (93.8, 69.0, 1), (90.6, 71.4, 0), (94.0, 74.4, 1)): F.cafe((x, y, z), 25 * c + 10, ((0xe63946, 0xfff4e3), (0x3a86c8, 0xfff4e3))[c])
    F.foodcart((93.0, 81.5, z), 90); balloons(103.0, 31.2)
    ST.fencing((88.4, 27), (88.4, 101), green=0.55, seed=12); ST.fencing((88.4, 101), (134, 101), green=0.2, seed=13); T = [(x, 99.0) for x in range(91, 134, 6)] + [(134.4, y) for y in range(28, 100, 6)] + [(107.5 + 6 * i, 28.6) for i in range(5)]
    for x, y in T: NA.tree(rnd.choice(('round', 'maple', 'gold', 'pink', 'pine')), (x + rnd.uniform(-0.5, 0.5), y + rnd.uniform(-0.4, 0.4), z), rnd.uniform(0.75, 0.95), rnd)
    for x, y in ((126.5, 40), (128, 46), (105.9, 44.6), (127, 74), (106.4, 78.5), (125.5, 96), (106, 95.6), (124, 34)): NA.flowerbed((x, y, z + 0.015), 0.9, 0.9, rnd.choice(('red', 'yellow', 'pink', 'purple', 'white')), rnd); NA.bush((x + 1.3, y + 0.6, z), 0.9, 'green', rnd)
    F.litter([(rnd.uniform(98.5, 103), rnd.uniform(30, 95), 8) for _ in range(14)], rnd, z + 0.022)


def queue(x, y, n, rows, rz=0):
    """Zigzag of steel rails in front of a ride."""
    d = m_(); b = Batch('queue'); w = 1.5 * n
    for r in range(rows + 1):
        X = np.linspace(-w / 2, w / 2, n + 1); X = X[:-1] if r % 2 else X[1:]; [(b.bar((q, r * 1.1, 0), (q, r * 1.1, 1.0), 0.026, d['steel'], 8), b.lathe((q, r * 1.1, 0), [(0.09, 0), (0.08, 0.02)], d['steel'], 10)) for q in X]; [b.bar((X[0], r * 1.1, z), (X[-1], r * 1.1, z), 0.022, (d['red'], d['steel'])[z < 0.9], 8) for z in (0.5, 1.0)]
    return b.done((x, y - rows * 0.55, Z + 0.035), rz, coll='street')


def facehole(x, y):
    """Seaside photo board: a muscle man and a tiny fellow with holes for the faces."""
    d = m_(); b = Batch('facehole'); sk = plain('fh_skin', 0xf0b98f, 0.6); b.box((0, 0, 1.25), (3.2, 0.08, 2.3), plain('fh_sky', 0x6cc8f0, 0.6), 0.02); b.box((0, -0.045, 0.42), (3.16, 0.02, 0.62), plain('fh_sand', 0xf4d58a, 0.7), 0); [b.box((s * 1.63, 0, 1.25), (0.1, 0.14, 2.42), d['red'], 0.02) for s in (-1, 1)]; [b.box((0, 0, z), (3.36, 0.14, 0.1), d['red'], 0.02) for z in (0.06, 2.44)]; b.cyl((1.2, -0.05, 2.05), 0.22, 0.02, d['yellow'], 24, 'y')
    b.box((-0.7, -0.06, 1.12), (0.95, 0.03, 0.72), sk, 0.01); [b.box((-0.7 + s * 0.62, -0.062, 1.3), (0.32, 0.03, 0.34), sk, 0.01) for s in (-1, 1)]; [b.box((-0.7 + s * 0.72, -0.062, 1.62), (0.2, 0.03, 0.5), sk, 0.01) for s in (-1, 1)]; b.box((-0.7, -0.066, 0.66), (0.7, 0.03, 0.24), d['red'], 0.01); [b.box((-0.7 + s * 0.2, -0.06, 0.4), (0.24, 0.03, 0.34), sk, 0.01) for s in (-1, 1)]; [b.cyl((-0.7 + s * 0.22, -0.08, 1.28), 0.03, 0.01, d['wood'], 10, 'y') for s in (-1, 1)]
    b.box((0.72, -0.06, 0.92), (0.36, 0.03, 0.44), d['green'], 0.01); [b.box((0.72 + s * 0.24, -0.062, 0.95), (0.09, 0.03, 0.4), sk, 0.01) for s in (-1, 1)]; [b.box((0.72 + s * 0.09, -0.06, 0.55), (0.11, 0.03, 0.34), sk, 0.01) for s in (-1, 1)]; b.lathe((0.72, -0.075, 0.76), [(0.34, -0.05), (0.38, 0), (0.34, 0.05)], d['yellow'], 26, caps=False, R=rotx(math.pi / 2))
    for cx, cz, r in ((-0.7, 1.74, 0.25), (0.72, 1.36, 0.2)): b.cyl((cx, -0.058, cz), r + 0.035, 0.02, sk, 28, 'y'); b.cyl((cx, -0.07, cz), r, 0.02, d['dark'], 28, 'y')
    [b.bar((s * 1.3, 0.05, 1.8), (s * 1.3, 0.95, 0.02), 0.035, d['wood'], 7) for s in (-1, 1)]; b.done((x, y, Z + 0.035), 0, coll='street'); text('WISH YOU WERE STRONG', (x + 0.1, y - 0.05, Z + 2.2), 0.17, d['whiteP'], 0, 0.004, c='street')


def bales(P):
    def f(b):
        m = plain('hay', 0xe0b94e, 0.95, bump=1.2, bscale=60, vary=0.2); b.box((0, 0, 0.23), (1.05, 0.5, 0.46), m, 0.05); [b.box((s * 0.25, 0, 0.23), (0.02, 0.515, 0.475), m_()['red'], 0.004) for s in (-1, 1)]; rng = random.Random(4)
        for _ in range(60): x, y, a = rng.uniform(-0.6, 0.6), rng.uniform(-0.34, 0.34), rng.uniform(0, 3); b.bar((x, y, 0.005), (x + 0.12 * math.cos(a), y + 0.12 * math.sin(a), 0.012), 0.004, m, 4)
    for x, y, a, *z in P: inst(F.once('bale', f), (x, y, Z + 0.035 + (0.47 if z else 0)), a, 1, 'street')


def popper(x, y):
    """Coin telescope and a pair of recycling barrels: the quiet corner by the fence."""
    d = m_(); b = Batch('telescope'); b.lathe((0, 0, 0), [(0.28, 0), (0.26, 0.08), (0.07, 0.14), (0.06, 1.15)], d['frame_g'], 18); b.box((0, 0, 1.24), (0.2, 0.2, 0.2), d['frame_g'], 0.04); b.cyl((0, 0, 1.45), 0.13, 0.62, d['steel'], 20, 'y'); [b.cyl((0, s * 0.32, 1.45), 0.15, 0.05, d['brass'], 20, 'y') for s in (-1, 1)]; b.box((0.0, -0.105, 1.24), (0.03, 0.01, 0.08), d['dark'], 0); b.done((x, y, Z + 0.035), 60, coll='street')


def balloons(x, y):
    d = m_(); b = Batch('balloons'); C = (0xe63946, 0xffb703, 0x3a86c8, 0x8ac926, 0xff7fc0, 0x9b5de5); rnd = random.Random(3); b.lathe((0, 0, 0), [(0.3, 0), (0.3, 0.5), (0.27, 0.52)], d['blue'], 18); b.bar((0, 0, 0.5), (0, 0, 1.4), 0.02, d['steel'], 7)
    for i in range(17): a, r = 2.4 * i, 0.16 + 0.17 * math.sqrt(i); c = (r * math.cos(a), r * math.sin(a), 2.95 - 0.2 * r * r * 4 + rnd.uniform(-0.1, 0.1)); m = plain('ball%d' % (i % 6), C[i % 6], 0.2, coat=0.8); b.smooth_lathe(c, [(0.001, -0.26), (0.03, -0.24), (0.12, -0.14), (0.185, 0.02), (0.16, 0.13), (0.09, 0.2), (0.001, 0.22)], m, 14); b.bar((c[0], c[1], c[2] - 0.25), (0, 0, 1.35), 0.003, d['whiteP'], 3)
    return b.done((x, y, Z + 0.04), 0, coll='street')


def arena_front():
    """Pavement in front of Brickville Arena on North Road: benches, lamps, planters, queue posts at the ticket windows, bikes."""
    y = 102.75
    for x in (-131.5, -121.6, -112.6): F.bench((x, y, Z), 180); F.bin_((x + 1.4, y, Z), 180, 'blue')
    for x in (-134.0, -124.6, -115.2, -109.6, -101.6, -92.0): F.lamp_plaza((x, y + 0.2, Z), 0)
    for x in (-129.0, -118.4, -116.72): F.planter((x, y, Z), 180, 'pink')
    ropes(-103.0, -96.6, y - 0.55, 4).done((0, 0, Z), 0, coll='places'); F.rack((-90.8, y, Z), 90); F.bike((-90.8, y + 0.4, Z), 0, 0xffb703, 7); F.newsbox((-104.2, y, Z), 180, 'red')


def build():
    kit.coll('places'); cinema(); mall(); theatre(); bakery(); funland(); arena_front()
