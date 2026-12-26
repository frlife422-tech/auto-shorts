"""The side streets, the back lot and the alley, at the avenue's level of detail: overhead lines, traffic signs, worn and
patched asphalt, driveways and gardens, back doors, fire escapes, murals, neon, dumpsters, weeds and leaves."""
import math, random
from .kit import *
from .kit import _math, _noise, _smooth, _val
from . import kit, buildings as B, furniture as F, nature as NA, vehicles as V, inside as IN, props as PR

Z = 0.155
UNIT = [(-0.5, -0.5), (0.5, -0.5), (0.5, 0.5), (-0.5, 0.5)]
OCT = [(0.495 / math.cos(math.radians(22.5)) * math.cos(math.radians(22.5 + 45 * i)), 0.495 / math.cos(math.radians(22.5)) * math.sin(math.radians(22.5 + 45 * i))) for i in range(8)]
DIA = [(0, -0.49), (0.49, 0), (0, 0.49), (-0.49, 0)]
DRIVE = {'me': (-56, -41.5, (48.2, 64.2, 80.2, 96.2)), 'mw': (-64, -78.5, (48.2, 64.0, 78.7, 97.4)), 'ee': (64, 78.5, (44.2, 58.3, 76.2, 92.2))}      # driveways: kerb x, end x, centres


# ------------------------------------------------------------------ pictures and plates
def litmat(img, night=1.6, day=0.25, rough=0.4):
    """Printed picture lit from behind: brighter with the NIGHT switch."""
    n = f'lit_{img}_{night:g}'
    if n in bpy.data.materials: return bpy.data.materials[n]
    m = IN.imgmat(img, 0.0, rough).copy(); m.name = n; nt = m.node_tree; p = nt.nodes['Principled BSDF']; t = next(k for k in nt.nodes if k.type == 'TEX_IMAGE')
    nt.links.new(t.outputs[0], p.inputs['Emission Color']); nt.links.new(_math(nt, 'MULTIPLY_ADD', _val(nt, 'NIGHT'), night - day, day), p.inputs['Emission Strength']); return m


def pic(img, loc, w, h, rz=0.0, shape=UNIT, lit=0.0, c='walls', rx=90.0, rough=0.6):
    """Flat picture facing -y before rz, cut to `shape`."""
    me = bpy.data.meshes.new('pic_' + img); me.from_pydata([(x * w, y * h, 0) for x, y in shape], [], [tuple(range(len(shape)))]); u = me.uv_layers.new()
    for i, (x, y) in enumerate(shape): u.data[i].uv = (x + 0.5, y + 0.5)
    me.materials.append(litmat(img, lit) if lit else IN.imgmat(img, 0.0, rough)); o = put(bpy.data.objects.new('pic_' + img, me), c); o.location = loc; o.rotation_euler = (math.radians(rx), 0, math.radians(rz)); return o


def off(x, y, rz, dx, dy): a = math.radians(rz); return x + dx * math.cos(a) - dy * math.sin(a), y + dx * math.sin(a) + dy * math.cos(a)


PL = {'st_stop': (0.76, 0.76, OCT), 'st_speed': (0.6, 0.76, UNIT), 'st_nopark': (0.38, 0.48, UNIT), 'st_oneway': (0.9, 0.3, UNIT), 'st_ped': (0.86, 0.86, DIA), 'st_school': (0.86, 0.86, DIA), 'st_bump': (0.86, 0.86, DIA), 'st_bike': (0.55, 0.55, UNIT), 'st_fair': (1.5, 0.75, UNIT), 'fly_sale': (0.75, 0.5, UNIT)}


def sign(x, y, rz, *imgs, top=2.75, z=Z):
    """Steel post with plates, first one on top, facing -y before rz."""
    d = IN.mats(); k = 'signpost'
    if k not in F.SRC:
        b = Batch(k); b.box((0, 0, 1.5), (0.055, 0.055, 3.0), d['steel'], 0.006); [b.box((0, -0.029, 0.4 + 0.1 * i), (0.016, 0.004, 0.016), d['dark'], 0) for i in range(26)]; b.lathe((0, 0, 0), [(0.09, 0), (0.05, 0.05)], d['iron'], 12); F.SRC[k] = b.done(link=False)
    inst(F.SRC[k], (x, y, z), rz, (1, 1, (top + 0.12) / 3.0), 'street'); t = z + top
    for n in imgs:
        w, h, sh = PL[n]; q = off(x, y, rz, 0, -0.045); b = Batch('signplate'); b.prism([(px * w * 1.012, py * h * 1.012) for px, py in sh], 0, 0.006, d['steel'], R=rotx(math.pi / 2), off=(0, 0.007, 0)); [b.cyl((0, -0.003, s * h * 0.3), 0.009, 0.006, d['steel'], 8, 'y') for s in (-1, 1)]; b.done((*q, t - h / 2), rz, coll='street'); pic(n, (*off(x, y, rz, 0, -0.047), t - h / 2), w, h, rz, sh, c='street', rough=0.35); t -= h + 0.04


def corner(x, y, rz, a, c, z=Z):
    """Street-name post for the corners without signals: one plate each way."""
    d = IN.mats(); g = plain('f_street', 0x12704a, 0.4); b = Batch('cornerpost'); b.bar((0, 0, 0), (0, 0, 3.1), 0.03, d['steel'], 10); b.box((0, 0, 3.0), (1.15, 0.022, 0.24), g, 0.006); b.box((0, 0, 3.27), (0.022, 1.15, 0.24), g, 0.006); b.ball((0, 0, 3.43), 0.045, d['steel'], 10, 6); b.done((x, y, z), rz, coll='street')
    for t, zz, r in ((a, 3.0, 0), (c, 3.27, 90)):
        for f in (0, 180): text(t, (*off(x, y, rz + r + f, 0, -0.0125), z + zz), 0.15, d['whiteP'], rz + r + f, 0.0015, c='street')


# ------------------------------------------------------------------ overhead lines
def pole(x, y, rz=0, can=False, z=Z, fly=()):
    d = IN.mats(); k = 'upole_t' if can else 'upole'
    if k not in F.SRC:
        w = pbr('polewood', 'kitchen_wood', 0.5, tint=0x7a6148, grey=True, dirt=0.3, nrm=1.5); g = plain('insul', 0x6d8f8a, 0.15, coat=0.6); b = Batch(k)
        b.lathe((0, 0, 0), [(0.165, 0), (0.12, 8.9), (0.02, 8.95)], w, 14); b.box((0, -0.14, 8.35), (2.1, 0.1, 0.12), w, 0.01); [b.bar((s * 0.62, -0.14, 8.3), (0, -0.12, 7.75), 0.012, d['iron'], 6) for s in (-1, 1)]
        for px in (-0.92, -0.34, 0.92): b.cyl((px, -0.14, 8.45), 0.02, 0.1, d['iron'], 8); b.lathe((px, -0.14, 8.48), [(0.045, 0), (0.05, 0.05), (0.03, 0.07), (0.042, 0.09), (0.02, 0.13)], g, 12)
        b.box((0, -0.14, 6.62), (0.1, 0.1, 0.16), d['iron'], 0.01); b.bar((0.125, -0.08, 0.1), (0.1, -0.06, 8.2), 0.018, d['steel'], 6)
        for i in range(12): s = -1 if i % 2 else 1; b.bar((s * 0.12, 0, 2.6 + 0.42 * i), (s * 0.27, 0, 2.62 + 0.42 * i), 0.009, d['iron'], 5)
        b.box((0, -0.17, 1.85), (0.09, 0.006, 0.16), d['steel'], 0)
        if can: b.cyl((0, 0.36, 7.3), 0.23, 0.72, plain('trafo', 0x9aa39f, 0.45, metal=0.3), 18); b.box((0, 0.16, 7.3), (0.12, 0.16, 0.5), d['iron'], 0.01); [b.lathe((s * 0.1, 0.36, 7.66), [(0.03, 0), (0.035, 0.06), (0.02, 0.16)], g, 10) for s in (-1, 1)]; [b.box((0.23 * math.cos(a), 0.36 + 0.23 * math.sin(a), 7.3), (0.014, 0.05, 0.5), d['dark'], 0, rz=math.degrees(a)) for a in [math.pi * q / 6 for q in range(12)] if abs(math.sin(a) + 1) > 0.4]
        F.SRC[k] = b.done(link=False)
    inst(F.SRC[k], (x, y, z), rz, 1, 'street')
    for i, n in enumerate(fly): h = 0.42; pic(n, (*off(x, y, rz, 0, -0.166), z + 1.52 - 0.5 * i), h * (400 / 540 if n != 'fly_sale' else 1.5), h, rz + (3, -4)[i % 2], c='street')


def span(b, p, q, sag, r, m, n=12):
    """Cable hanging between two points."""
    p, q = np.array(p, float), np.array(q, float); b.pipe([p + (q - p) * t - np.array([0, 0, 4 * sag * t * (1 - t)]) for t in np.linspace(0, 1, n + 1)], r, m, 5)


def line(pts, rz, name, z=Z, cans=(), fly={}):
    """Poles through pts (cross arms along local x of rz) with three wires and one thick cable."""
    m = IN.mats()['blackrub']; b = Batch('wires_' + name); W = lambda p, dx, dy, h: (*off(*p, rz, dx, dy), z + h)
    for i, p in enumerate(pts): pole(*p, rz, i in cans, z, fly.get(i, ()))
    for p, q in zip(pts[:-1], pts[1:]):
        L = math.dist(p, q); [span(b, W(p, dx, -0.14, 8.6), W(q, dx, -0.14, 8.6), 0.018 * L, 0.011, m) for dx in (-0.92, -0.34, 0.92)]; span(b, W(p, 0, -0.2, 6.62), W(q, 0, -0.2, 6.62), 0.022 * L, 0.024, m); span(b, W(p, 0, -0.2, 6.5), W(q, 0, -0.2, 6.5), 0.03 * L, 0.013, m)
    return b


# ------------------------------------------------------------------ road surface
def wear(m, amt=0.5):
    """Old road paint: rubbed away in flakes, more under the wheels."""
    nt = m.node_tree
    if 'worn' in nt.nodes: return m
    N, L = nt.nodes, nt.links; out = N['Material Output']; s = out.inputs[0].links[0].from_socket; pos = N.new('ShaderNodeNewGeometry').outputs['Position']; k = _math(nt, 'ADD', _math(nt, 'MULTIPLY', _noise(nt, 14, 5, 0.7, pos), 0.62), _math(nt, 'MULTIPLY', _noise(nt, 0.9, 3, 0.6, pos), 0.5))
    mx = N.new('ShaderNodeMixShader'); mx.name = 'worn'; L.new(_smooth(nt, k, 0.62 - 0.12 * amt, 0.67 - 0.12 * amt), mx.inputs[0]); L.new(s, mx.inputs[1]); L.new(N.new('ShaderNodeBsdfTransparent').outputs[0], mx.inputs[2]); L.new(mx.outputs[0], out.inputs[0]); return m


def asphalt(b, x0, x1, y0, y1, rnd, dens=1.0):
    """Tar-sealed cracks, square repairs, oil stains and valve covers on a stretch of road."""
    tar = plain('tar', 0x1d1e21, 0.35, coat=0.2, bump=0.3, bscale=40); pa = pbr('patch', 'asphalt_02', 0.45, tint=0x4c4e54, grey=True, dirt=0.2, wet=True, ground=True); pb_ = pbr('patch2', 'asphalt_02', 0.38, tint=0x8b8c90, grey=True, dirt=0.3, wet=True, ground=True); oil = plain('oilstain', 0x2b2b2e, 0.3, coat=0.2); ir = plain('c_metal', 0x2a2d31, 0.4, metal=0.6); A = (x1 - x0) * (y1 - y0)
    for _ in range(int(A / 34 * dens)):
        x, y = rnd.uniform(x0 + 0.5, x1 - 0.5), rnd.uniform(y0 + 0.5, y1 - 0.5); a = rnd.choice((0, 90, 180, 270)) * math.pi / 180 + rnd.gauss(0, 0.35); w = rnd.uniform(0.014, 0.032); z = rnd.uniform(0.0022, 0.0034)
        for _ in range(rnd.randint(5, 13)):
            L = rnd.uniform(0.25, 0.7); u, v = x + L * math.cos(a), y + L * math.sin(a)
            if not (x0 + 0.1 < u < x1 - 0.1 and y0 + 0.1 < v < y1 - 0.1): break
            nx, ny = -math.sin(a) * w, math.cos(a) * w; b.quad([(x - nx, y - ny, z), (u - nx, v - ny, z), (u + nx, v + ny, z), (x + nx, y + ny, z)], tar); x, y = u, v; a += rnd.gauss(0, 0.5)
    for i in range(int(A / 95 * dens)):
        w, h = rnd.uniform(0.7, 2.4), rnd.uniform(0.6, 1.8); x, y = rnd.uniform(x0 + 0.2, max(x0 + 0.3, x1 - w - 0.2)), rnd.uniform(y0 + 0.2, max(y0 + 0.3, y1 - h - 0.2)); z = 0.0036 + 0.0002 * (i % 7); w = min(w, x1 - x - 0.1); h = min(h, y1 - y - 0.1); b.quad([(x, y, z), (x + w, y, z), (x + w, y + h, z), (x, y + h, z)], (pa, pb_)[i % 2])
        for p, q in (((x, y), (x + w, y)), ((x + w, y), (x + w, y + h)), ((x + w, y + h), (x, y + h)), ((x, y + h), (x, y))): L = math.dist(p, q); ux, uy = (q[0] - p[0]) / L * 0.025, (q[1] - p[1]) / L * 0.025; b.quad([(p[0] + uy, p[1] - ux, z + 0.0008), (q[0] + uy, q[1] - ux, z + 0.0008), (q[0] - uy, q[1] + ux, z + 0.0008), (p[0] - uy, p[1] + ux, z + 0.0008)], tar)
    for i in range(int(A / 120 * dens)): x, y, r = rnd.uniform(x0 + 0.5, x1 - 0.5), rnd.uniform(y0 + 0.5, y1 - 0.5), rnd.uniform(0.08, 0.3); z = 0.0056 + 0.0002 * (i % 6); P = [(x + r * rnd.uniform(0.75, 1.2) * math.cos(t), y + r * rnd.uniform(0.75, 1.2) * math.sin(t), z) for t in [k * math.pi / 5 for k in range(10)]]; [b.tri([(x, y, z), P[k], P[(k + 1) % 10]], oil) for k in range(10)]
    for i in range(int(A / 210 * dens)): x, y = rnd.uniform(x0 + 0.6, x1 - 0.6), rnd.uniform(y0 + 0.6, y1 - 0.6); b.cyl((x, y, 0.002), 0.11, 0.02, ir, 16); b.box((x, y, 0.013), (0.1, 0.02, 0.004), tar, 0)


def drain(b, x, y, rz):
    dk = plain('c_metal', 0x2a2d31, 0.4, metal=0.6); b.at((x, y, 0), rz); b.box((0, 0, 0.004), (0.8, 0.36, 0.012), dk, 0); [b.box((-0.32 + 0.09 * k, 0, 0.012), (0.035, 0.3, 0.012), plain('v_alloy', 0xc9ced4, 0.25, metal=0.9), 0) for k in range(8)]; b.box((0, 0.2, 0.085), (0.9, 0.05, 0.1), plain('c_black', 0x141414, 0.5), 0); b.at()


def bump_(x, y, w, along='x'):
    m, k = [plain('bump_y', 0xf2b01e, 0.7, bump=0.4), plain('bump_k', 0x24262a, 0.8, bump=0.5)]; b = Batch('speedbump'); n = int(w / 0.5)
    for i in range(n):
        c = -w / 2 + (i + 0.5) * w / n; G = [[(c - w / n / 2, -0.35 + 0.1 * j, 0.004 + 0.075 * math.sin(math.pi * j / 7)) for j in range(8)], [(c + w / n / 2, -0.35 + 0.1 * j, 0.004 + 0.075 * math.sin(math.pi * j / 7)) for j in range(8)]]; b.grid([list(r) for r in zip(*G)], (m, k)[i % 2])
    return b.done((x, y, 0), 0 if along == 'x' else 90, coll='ground')


def indoors(x, y, m=0.32):
    """True where a real interior stands: nothing may be scattered there."""
    from .town import HOLES
    return any(a - m < x < b + m and c - m < y < d + m for a, b, c, d in HOLES)


def leaves(b, x, y, n, rnd, sx=1.0, sy=1.0, z=Z, cols=None):
    """Fallen leaves, a few of them curled."""
    lf = [plain('ltr%d' % i, c, 0.8) for i, c in enumerate((0xd9822b, 0xc7431f, 0xe3b93a, 0x8a9a3a, 0xb06a2c))]
    for _ in range(n):
        px, py, a, s = x + rnd.gauss(0, sx), y + rnd.gauss(0, sy), rnd.uniform(0, 6.28), rnd.uniform(0.045, 0.09)
        if indoors(px, py): continue
        c, d = math.cos(a) * s, math.sin(a) * s; q = z + rnd.uniform(0.004, 0.02); b.quad([(px - c, py - d, q), (px + d * 0.5, py - c * 0.5, q + 0.008), (px + c, py + d, q + 0.002), (px - d * 0.5, py + c * 0.5, q + 0.012)], lf[rnd.choice(cols)] if cols else rnd.choice(lf))


def weed(x, y, rnd, s=1.0, z=Z):
    """Small plant pushing through a crack, two of three shapes with a yellow flower."""
    if indoors(x, y): return
    k = 'weed%d' % rnd.randint(0, 2)
    if k not in F.SRC:
        rng = np.random.default_rng(len(F.SRC) + 5); b = Batch(k); g = NA.leaf_mat('lf_grass', 0x3f8f35, 0x9bd151)
        for _ in range(26): a, h, l = rng.uniform(0, 6.28), rng.uniform(0.07, 0.2), rng.uniform(0.04, 0.14); w = 0.009; c, s_ = math.cos(a), math.sin(a); b.tri([(-s_ * w, c * w, 0), (s_ * w, -c * w, 0), (c * l, s_ * l, h)], g); b.tri([(s_ * w, -c * w, 0), (-s_ * w, c * w, 0), (c * l, s_ * l, h)], g)
        if k != 'weed0': [(b.bar((0, 0, 0), (px, py, 0.17), 0.003, g, 4), b.ball((px, py, 0.18), 0.018, plain('c_flw_yellow', 0xffd23f, 0.55), 7, 4, 0.6)) for px, py in ((0.03, 0.02), (-0.04, 0.03))]
        F.SRC[k] = b.done(link=False)
    return inst(F.SRC[k], (x, y, z), rnd.uniform(0, 360), s * rnd.uniform(0.7, 1.4), 'grass')


# ------------------------------------------------------------------ walls (local frame: along +x, out = -y)
def ivy(b, x, w, h, rnd, seed=1):
    """Climbing plant spreading from the foot of a wall."""
    rng = np.random.default_rng(seed); g = NA.leaf_mat('lf_round', 0x2f7d32, 0x8bc34a); n = int(w * h * 150); u = rng.uniform(-0.5, 0.5, n); v = rng.random(n) ** 1.35; keep = np.abs(u) < (0.5 - 0.34 * v ** 0.8) * (0.7 + 0.5 * np.abs(np.sin(u * 23) * np.cos(u * 9 + 2 * v)))
    u, v = u[keep] * w + x, v[keep] * h; n = len(u); p = np.column_stack([u, -rng.uniform(0.015, 0.09, n), v + 0.05]); nr = np.column_stack([rng.normal(0, 0.35, n), -np.ones(n), rng.normal(0.25, 0.3, n)]); nr /= np.linalg.norm(nr, axis=1)[:, None]; t = np.cross(nr, rng.normal(size=(n, 3))); t /= np.linalg.norm(t, axis=1)[:, None]; s = np.cross(nr, t); l = rng.uniform(0.04, 0.075, n)[:, None]
    b._add(np.stack([p - t * l, p - s * l * 0.7, p + t * l, p + s * l * 0.7], 1).reshape(-1, 3), np.repeat(nr, 4, 0), np.arange(4 * n).reshape(-1, 4), [], g)


def fire_escape(b, floors, w=3.0, G=B.G, FH=B.FH, x=0.0, first=0):
    """Iron stairs over the windows; the lowest ladder hangs above head height."""
    m = plain('fe_iron', 0x2b2f33, 0.5, metal=0.5, bump=0.2); D = 1.08
    for f in range(first, floors):
        z = G + f * FH + 0.62; [b.box((x, -0.08 - 0.09 * i, z), (w, 0.035, 0.035), m, 0) for i in range(12)]; b.box((x, -D, z), (w, 0.04, 0.12), m, 0); [b.box((x + s * w / 2, -D / 2 - 0.02, z), (0.04, D, 0.12), m, 0) for s in (-1, 1)]
        for h in (0.5, 0.95): b.box((x, -D, z + h), (w, 0.03, 0.03), m, 0); [b.box((x + s * w / 2, -D / 2, z + h), (0.03, D, 0.03), m, 0) for s in (-1, 1)]
        for i in range(int(w / 0.16) + 1): b.box((x - w / 2 + i * w / int(w / 0.16), -D, z + 0.48), (0.014, 0.014, 0.94), m, 0)
        for s in (-1, 1): [b.box((x + s * w / 2, -0.12 - 0.16 * i, z + 0.48), (0.014, 0.014, 0.94), m, 0) for i in range(6)]; b.bar((x + s * (w / 2 - 0.12), -D + 0.05, z - 0.04), (x + s * (w / 2 - 0.12), 0, z - 0.75), 0.02, m, 6)
        if f < floors - 1:                                                      # stairs to the next one
            s = 1 if f % 2 else -1; p0, p1 = (x - s * (w / 2 - 0.35), z + 0.02), (x + s * (w / 2 - 0.55), z + FH); [b.bar((p0[0], y, p0[1]), (p1[0], y, p1[1]), 0.022, m, 6) for y in (-0.45, -0.95)]; [b.bar((p0[0], y, p0[1] + 0.75), (p1[0], y, p1[1] + 0.75), 0.014, m, 5) for y in (-0.95,)]
            for i in range(1, 13): t = i / 13; b.box((p0[0] + (p1[0] - p0[0]) * t, -0.7, p0[1] + (p1[1] - p0[1]) * t), (0.2, 0.5, 0.025), m, 0)
    z = G + first * FH + 0.62; s = w / 2 - 0.3; [b.bar((x + s, y, z), (x + s, y, 2.55), 0.018, m, 6) for y in (-0.62, -0.98)]; [b.bar((x + s, -0.62, 2.65 + 0.28 * i), (x + s, -0.98, 2.65 + 0.28 * i), 0.012, m, 5) for i in range(int((z - 2.65) / 0.28))]


def ducts(b, x, H, m):
    """Kitchen exhaust climbing to the roof."""
    b.box((x, -0.32, 2.75), (0.62, 0.5, 0.6), m, 0.02); b.box((x, -0.24, (H + 3.4) / 2 + 0.6), (0.44, 0.34, H - 1.9), m, 0.01); [b.box((x, -0.24, z), (0.5, 0.4, 0.05), m, 0) for z in np.arange(3.6, H + 1.2, 1.2)]; b.box((x, -0.24, H + 2.0), (0.7, 0.6, 0.35), m, 0.03)


def meters(b, x, n=3):
    d = IN.mats(); g = plain('meterbox', 0x9aa1a3, 0.45, metal=0.3)
    for i in range(n): q = x + 0.34 * i; b.box((q, -0.09, 1.45), (0.28, 0.16, 0.44), g, 0.015); b.cyl((q, -0.19, 1.52), 0.09, 0.05, d['glassc'], 16, 'y'); b.cyl((q, -0.172, 1.52), 0.08, 0.02, d['whiteP'], 16, 'y'); b.bar((q, -0.06, 1.67), (q, -0.06, 2.3 + 0.12 * i), 0.018, d['steel'], 6)
    b.box((x + 0.17 * (n - 1), -0.05, 2.45), (0.34 * n + 0.2, 0.08, 0.1), g, 0.01); b.bar((x, -0.05, 2.5), (x, -0.05, 7.0), 0.022, d['steel'], 6)


def condenser(b, x, y, z, s=1.0):
    d = IN.mats(); g = plain('acbox', 0xcfd2cc, 0.45, bump=0.1); b.box((x, y, z + 0.36 * s), (0.9 * s, 0.38 * s, 0.68 * s), g, 0.02); b.cyl((x - 0.12 * s, y - 0.195 * s, z + 0.37 * s), 0.27 * s, 0.02, d['dark'], 22, 'y'); [b.lathe((x - 0.12 * s, y - 0.21 * s, z + 0.37 * s), [(r * s, -0.004), (r * s + 0.008, -0.004), (r * s + 0.008, 0.004), (r * s, 0.004)], d['whiteP'], 22, caps=False, R=rotx(math.pi / 2)) for r in (0.07, 0.14, 0.21, 0.27)]; [b.box((x + 0.31 * s, y - 0.195 * s, z + 0.12 * s + 0.06 * s * i), (0.2 * s, 0.012, 0.018), d['dark'], 0) for i in range(8)]; [b.box((x + q * 0.32 * s, y, z + 0.01), (0.08, 0.4 * s, 0.03), d['dark'], 0) for q in (-1, 1)]


def back_door(x, y, rz, n, m='frame_g', lampc=0xffcf92, z=0.0):
    """Steel service door with a hood lamp, buzzer, step and number; the wall is behind it."""
    d = IN.mats(); b = Batch('backdoor'); b.box((0, -0.03, 1.24), (1.24, 0.1, 2.36), d['greyp'], 0.01); b.box((0, -0.075, 1.2), (1.02, 0.05, 2.18), d[m], 0.012); b.box((0, -0.105, 0.33), (0.92, 0.012, 0.34), d['steel'], 0); b.box((0, -0.105, 1.78), (0.34, 0.012, 0.42), d['iron'], 0.004); [b.box((-0.1 + 0.1 * i, -0.115, 1.78), (0.014, 0.012, 0.42), d['steel'], 0) for i in range(3)]
    b.bar((0.38, -0.16, 0.95), (0.38, -0.16, 1.3), 0.014, d['chrome'], 8); [b.bar((0.38, -0.1, q), (0.38, -0.16, q), 0.01, d['chrome'], 6) for q in (0.97, 1.28)]; b.box((0, -0.42, 0.14), (1.4, 0.7, 0.13), d['trimd'], 0.02); b.box((0.82, -0.03, 1.35), (0.1, 0.05, 0.18), d['dark'], 0.01); b.ball((0.82, -0.06, 1.38), 0.016, d['red'], 8, 5); b.box((0.82, -0.02, 1.85), (0.2, 0.02, 0.2), d['whiteP'], 0.004)
    b.pipe([(0, 0, 2.72), (0, -0.2, 2.86), (0, -0.42, 2.78)], 0.018, d['iron'], 7); b.lathe((0, -0.42, 2.58), [(0.17, 0), (0.05, 0.13), (0.03, 0.2)], d['frame_g'], 16); b.ball((0, -0.42, 2.61), 0.055, glow('c_bulb', 0xffd9a0, 25, 0.0, body=(1, 0.95, 0.85)), 8, 5); b.done((x, y, z), rz, coll='walls')
    text(str(n), (*off(x, y, rz, 0.82, -0.032), z + 1.85), 0.12, d['dark'], rz, 0.002, c='walls'); lamp('SPOT', 'backlamp', (*off(x, y, rz, 0, -0.42), z + 2.52), 60, lampc, 0.08, 130)


def blade(x, y, rz, t, col, lc, z=3.75, w=1.15, h=0.62, night=3.0):
    """Double-sided shop sign sticking out from the front (front faces -y before rz)."""
    d = IN.mats(); b = Batch('blade'); D = w / 2 + 0.22; b.box((0, -D, 0), (0.1, w, h), plain('bl_%06x' % col, col, 0.4, coat=0.3), 0.03); [b.box((0, -D, s * h / 2), (0.13, w + 0.04, 0.035), d['iron'], 0.005) for s in (-1, 1)]; b.bar((0, 0, h / 2 + 0.12), (0, -w - 0.3, h / 2 + 0.12), 0.018, d['iron'], 7); [b.bar((0, -D + s * w * 0.35, h / 2), (0, -D + s * w * 0.35, h / 2 + 0.12), 0.008, d['iron'], 5) for s in (-1, 1)]; b.bar((0, 0, h / 2 - 0.25), (0, -0.5, h / 2 + 0.12), 0.012, d['iron'], 6); b.box((0, -0.01, h / 2), (0.12, 0.03, 0.4), d['iron'], 0.005); b.done((x, y, z), rz, coll='walls')
    m = glow('bl_t_%06x' % lc, lc, night, 0.2); L = t.split('\n')
    for s in (90, -90): [text(q, (*off(*off(x, y, rz, 0, -D), rz + s, 0, -0.052), z + (len(L) / 2 - 0.5 - i) * h / len(L) * 0.9), min(h / len(L) * 0.72, (w - 0.12) / (0.7 * len(q))), m, rz + s, 0.004, c='walls') for i, q in enumerate(L)]


def neon(t, x, y, z, rz, size, col, night=9.0, border=True, day=1.1):
    """Glass-tube lettering on a clear board."""
    m = glow('neon_%06x' % col, col, night, day); o = text(t, (x, y, z), size, m, rz, 0.004, c='walls')
    if border: w, h = 0.72 * size * len(t) + 0.18, size * 1.55; b = Batch('neonframe'); b.pipe([(w / 2 * math.cos(a) * (1.0 if abs(math.cos(a)) < 0.8 else 1.04), -0.004, h / 2 * math.sin(a)) for a in [math.pi * k / 14 for k in range(29)]], 0.011, m, 6); b.done((x, y, z), rz, coll='walls')
    return o


# ------------------------------------------------------------------ things that stand around
def dumpster(x, y, rz, col=0x2f6b45, open_=False):
    d = IN.mats(); k = 'dumpster_%06x%d' % (col, open_)
    if k not in F.SRC:
        m = plain('dump_%06x' % col, col, 0.5, bump=0.35, bscale=9, vary=0.18); b = Batch(k); R = rotx(math.pi / 2); b.prism([(-0.62, 0.2), (0.5, 0.2), (0.62, 1.2), (-0.62, 1.38)], -0.95, 0.95, m, R=np.array([[0, 0, 1.0], [1, 0, 0], [0, 1, 0]]))
        [b.box((s * 0.965, 0, 0.72), (0.04, 0.9, 0.12), m, 0.01) for s in (-1, 1)]; [b.box((-0.63 + 0.42 * i, -0.6, 0.72), (0.07, 0.06, 0.96), m, 0.01) for i in range(4)]; b.box((0, 0.62, 1.2), (1.96, 0.07, 0.07), m, 0.01); b.box((0, -0.62, 1.36), (1.96, 0.07, 0.07), m, 0.01); [b.cyl((sx * 0.8, sy * 0.42, 0.09), 0.09, 0.06, d['blackrub'], 14, 'x') for sx in (-1, 1) for sy in (-1, 1)]
        for s in (-1, 1): a = -0.145 if not (open_ and s > 0) else 1.75; b.push((s * 0.48, -0.62, 1.41), R=rotx(a)); b.box((0, 0.63, 0), (0.93, 1.26, 0.035), d['dark'], 0.01); [b.box((-0.3 + 0.3 * i, 0.63, 0.022), (0.05, 1.1, 0.02), d['dark'], 0.005) for i in range(3)]; b.pop()
        if open_: [b.ball((0.15 + 0.22 * i, -0.1 + 0.12 * (i % 2), 1.22), 0.24, d['blackrub'], 10, 6, 0.8) for i in range(4)]
        F.SRC[k] = b.done(link=False)
    return inst(F.SRC[k], (x, y, Z + 0.02), rz + 180, 1, 'street')


def pallets(x, y, rz, n=5, z=Z + 0.02):
    k = 'pallet'
    if k not in F.SRC:
        w = pbr('c_wood', 'wooden_planks', 0.8, tint=(1.05, 0.85, 0.65), dirt=0.15); b = Batch(k); [b.box((0, -0.5 + 0.166 * i, 0.128), (1.2, 0.1, 0.02), w, 0) for i in range(7)]; [b.box((0, s * 0.45, 0.012), (1.2, 0.1, 0.02), w, 0) for s in (-1, 0, 1)]; [b.box((sx * 0.55, sy * 0.45, 0.07), (0.1, 0.1, 0.095), w, 0) for sx in (-1, 0, 1) for sy in (-1, 0, 1)]; F.SRC[k] = b.done(link=False)
    r = random.Random(int(x * 7 + y)); [inst(F.SRC[k], (x + r.uniform(-0.03, 0.03), y + r.uniform(-0.03, 0.03), z + 0.142 * i), rz + r.uniform(-4, 4), 1, 'street') for i in range(n)]


def cone(x, y, rz=0, z=0.0):
    d = IN.mats(); return inst(F.once('cone', lambda b: (b.box((0, 0, 0.018), (0.36, 0.36, 0.034), d['blackrub'], 0.01), b.lathe((0, 0, 0.034), [(0.14, 0), (0.03, 0.62), (0.02, 0.63)], plain('coneo', 0xff6a1a, 0.5), 18), b.lathe((0, 0, 0.034), [(0.098, 0.25), (0.077, 0.37)], d['whiteP'], 18, caps=False))), (x, y, z), rz, 1, 'street')


def fencing(p, q, h=1.55, gate=(), green=0, seed=1):
    """Chain-link fence in 2.5 m bays between two points, with creeper on some."""
    d = IN.mats(); L = math.dist(p, q); n = max(1, round(L / 2.5)); s = L / n; a = math.degrees(math.atan2(q[1] - p[1], q[0] - p[0])); k = 'chain%.2f_%.2f' % (s, h); rnd = random.Random(seed)
    if k not in F.SRC:
        g = d['steel']; b = Batch(k); b.bar((0, 0, 0), (0, 0, h + 0.08), 0.03, g, 8); b.ball((0, 0, h + 0.09), 0.036, g, 8, 5); [b.bar((0, 0, z), (s, 0, z), 0.016, g, 6) for z in (0.06, h)]; c = 0.115; m = int((s + h) / c)
        for i in range(m):
            x = i * c; u0, u1 = max(0.0, x - s), min(x, h - 0.06)
            if u1 > u0: b.bar((x - u0, 0, 0.06 + u0), (x - u1, 0, 0.06 + u1), 0.0035, g, 3); b.bar((s - x + u0, 0.006, 0.06 + u0), (s - x + u1, 0.006, 0.06 + u1), 0.0035, g, 3)
        F.SRC[k] = b.done(link=False)
    for i in range(n):
        t = (i + 0.5) * s
        if any(g0 < t < g1 for g0, g1 in gate): continue
        x, y = p[0] + (q[0] - p[0]) * i / n, p[1] + (q[1] - p[1]) * i / n; inst(F.SRC[k], (x, y, Z + 0.02), a, 1, 'street')
        if rnd.random() < green: b = Batch('ivyfence'); ivy(b, s / 2, s * 0.95, h * 1.05, rnd, i + seed); b.done((x, y, Z), a, coll='grass')


def hoop(x, y, rz):
    d = IN.mats()

    def f(b): b.box((0, 0, 0.09), (0.7, 0.95, 0.18), d['dark'], 0.05); b.bar((0, 0.15, 0.15), (0, 0.15, 2.9), 0.045, d['iron'], 10); b.bar((0, 0.15, 2.75), (0, -0.42, 2.98), 0.035, d['iron'], 8); b.box((0, -0.45, 3.05), (1.15, 0.035, 0.75), d['whiteP'], 0.01); [b.box((0, -0.47, z), (0.5, 0.008, 0.035), d['red'], 0) for z in (2.88, 3.2)]; [b.box((s * 0.235, -0.47, 3.04), (0.035, 0.008, 0.3), d['red'], 0) for s in (-1, 1)]; b.lathe((0, -0.72, 2.82), [(0.22, -0.01), (0.235, 0), (0.22, 0.01)], plain('coneo', 0xff6a1a, 0.5), 20, caps=False); [b.bar((0.225 * math.cos(a), -0.72 + 0.225 * math.sin(a), 2.81), (0.13 * math.cos(a + 0.5), -0.72 + 0.13 * math.sin(a + 0.5), 2.42), 0.005, d['whiteP'], 4) for a in [math.pi * k / 6 for k in range(12)]]
    return inst(F.once('hoop', f), (x, y, Z + 0.03), rz, 1, 'street')


def garden(kind, x, y, rz, z=Z + 0.02):
    """One front-yard feature per house, never the same twice."""
    d = IN.mats(); pk = plain('flam', 0xff6fa8, 0.45); wl = d['whiteP']; b = Batch('yard_' + kind)
    if kind == 'flamingos':
        for px, py, s in ((-0.5, 0, 1), (0.15, 0.35, 0.9), (0.5, -0.3, 1.05)): b.at((px, py, 0), 40 * px); [b.bar((q * 0.04, 0, 0), (q * 0.03, 0, 0.5 * s), 0.007, d['iron'], 5) for q in (-1, 1)]; b.ball((0, 0, 0.6 * s), 0.17, pk, 14, 8, 0.75); b.pipe([(0.12, 0, 0.64 * s), (0.24, 0, 0.8 * s), (0.17, 0, 0.94 * s), (0.22, 0, 1.03 * s)], 0.026, pk, 8); b.ball((0.23, 0, 1.03 * s), 0.05, pk, 10, 6); b.bar((0.26, 0, 1.02 * s), (0.34, 0, 0.97 * s), 0.016, d['dark'], 6, r2=0.005); b.at()
    elif kind == 'gnomes':
        for px, c in ((-0.45, 0xd22c2c), (0.0, 0x2b6fc4), (0.45, 0x1f8a4a)): b.lathe((px, 0, 0), [(0.1, 0), (0.13, 0.05), (0.1, 0.24)], plain('gn%06x' % c, c, 0.6), 14); b.ball((px, 0, 0.3), 0.08, plain('gnskin', 0xf0c2a0, 0.7), 10, 7); b.lathe((px, 0, 0.33), [(0.1, 0), (0.05, 0.14), (0.003, 0.3)], plain('gnh%06x' % c, c, 0.6), 14); b.lathe((px, -0.045, 0.14), [(0.01, 0), (0.07, 0.12), (0.05, 0.15)], wl, 10); b.ball((px, -0.085, 0.3), 0.018, pk, 7, 5)
        b.cyl((0.0, -0.4, 0.1), 0.16, 0.2, d['wood'], 14); b.box((0, -0.4, 0.215), (0.2, 0.14, 0.012), d['paper'], 0)
    elif kind == 'birdbath': b.lathe((0, 0, 0), [(0.24, 0), (0.2, 0.06), (0.09, 0.16), (0.08, 0.62), (0.16, 0.7), (0.42, 0.82), (0.45, 0.86), (0.4, 0.85), (0.1, 0.78)], d['trimd'], 24, caps=False); b.cyl((0, 0, 0.825), 0.36, 0.012, d['water'], 24); b.ball((0.38, 0.1, 0.93), 0.06, d['blue'], 10, 6); b.ball((0.42, 0.13, 1.0), 0.038, d['blue'], 9, 6); b.bar((0.45, 0.15, 1.0), (0.5, 0.18, 0.99), 0.008, d['yellow'], 5, r2=0.002)
    elif kind == 'bbq': b.ball((0, 0, 0.78), 0.3, d['red'], 20, 10, 0.8); b.lathe((0, 0, 0.76), [(0.305, 0), (0.305, 0.04)], d['dark'], 20, caps=False); [b.bar((0.18 * math.cos(a), 0.18 * math.sin(a), 0.62), (0.32 * math.cos(a), 0.32 * math.sin(a), 0), 0.015, d['steel'], 6) for a in (0.5, 2.6, 4.7)]; b.bar((-0.1, -0.22, 1.0), (0.1, -0.22, 1.0), 0.018, d['wood'], 7); b.box((0.62, 0, 0.62), (0.5, 0.42, 0.03), d['wood'], 0.008); [b.box((0.62 + sx * 0.21, sy * 0.17, 0.3), (0.035, 0.035, 0.6), d['wood'], 0) for sx in (-1, 1) for sy in (-1, 1)]; b.box((0.6, 0, 0.66), (0.26, 0.2, 0.05), d['paper'], 0.01)
    elif kind == 'doghouse':
        m = plain('dogh', 0xc2502f, 0.6, bump=0.3); R = rotx(math.pi / 2); b.box((0, 0, 0.36), (0.8, 0.95, 0.72), d['wood'], 0.01); b.prism([(-0.4, 0), (0.4, 0), (0, 0.36)], 0, 0.95, d['wood'], R=R, off=(0, 0.475, 0.72)); [b.box((s * 0.24, 0, 0.92), (0.62, 1.12, 0.04), m, 0.005, R=roty(s * 0.733)) for s in (-1, 1)]; b.box((0, -0.478, 0.27), (0.38, 0.02, 0.44), d['dark'], 0); b.cyl((0, -0.478, 0.49), 0.19, 0.02, d['dark'], 18, 'y'); b.box((0, -0.49, 0.8), (0.4, 0.02, 0.12), wl, 0.004); b.lathe((0.68, -0.5, 0), [(0.13, 0), (0.1, 0.07), (0.08, 0.02)], d['blue'], 18, caps=False)
    elif kind == 'pool': b.lathe((0, 0, 0), [(0.78, 0), (0.86, 0.05), (0.84, 0.24), (0.78, 0.26), (0.74, 0.2), (0.74, 0.02)], d['blue'], 30, caps=False); b.cyl((0, 0, 0.13), 0.74, 0.02, d['water'], 30); b.ball((0.2, 0.15, 0.2), 0.085, d['yellow'], 10, 6); b.ball((0.27, 0.17, 0.29), 0.055, d['yellow'], 10, 6); b.bar((0.31, 0.18, 0.285), (0.37, 0.2, 0.275), 0.014, plain('coneo', 0xff6a1a, 0.5), 6, r2=0.006); b.ball((-0.35, -0.2, 0.26), 0.17, d['red'], 14, 8)
    elif kind == 'veggies':
        b.box((0, 0, 0.14), (1.7, 0.95, 0.26), d['wood'], 0.01); b.box((0, 0, 0.275), (1.58, 0.83, 0.02), d['soil'], 0); rng = np.random.default_rng(3); g = NA.leaf_mat('lf_round', 0x2f7d32, 0x8bc34a)
        for i in range(5):
            for j in (-1, 1): p = (-0.62 + 0.31 * i, j * 0.2, 0.36); NA.leaves(b, [(p, 0.1, 0.8)], 60, 0.08, g, rng); i % 2 and b.ball((p[0] + 0.05, p[1] - 0.06, 0.33), 0.05, d['red'], 9, 6)
        b.bar((0.7, 0.3, 0.27), (0.7, 0.3, 1.0), 0.012, d['wood'], 5); b.box((0.7, 0.285, 0.85), (0.3, 0.01, 0.16), wl, 0.002)
    elif kind == 'sprinkler': b.pipe([(-0.9 + 0.16 * i, 0.22 * math.sin(i * 0.9), 0.02) for i in range(9)] + [(0.5, 0, 0.04)], 0.016, d['green'], 6); b.box((0.5, 0, 0.04), (0.3, 0.1, 0.04), d['yellow'], 0.01); b.bar((0.5, -0.12, 0.09), (0.5, 0.12, 0.09), 0.014, d['chrome'], 7); [b.lathe((-0.9, 0.0, 0.04 + 0.035 * i), [(0.2 - 0.01 * i, -0.016), (0.215 - 0.01 * i, 0), (0.2 - 0.01 * i, 0.016)], d['green'], 20, caps=False) for i in range(3)]
    elif kind == 'swing':
        m = d['red']; [b.bar((s * 1.0, q * 0.7, 0), (s * 1.0, 0, 2.0), 0.03, m, 8) for s in (-1, 1) for q in (-1, 1)]; b.bar((-1.0, 0, 2.0), (1.0, 0, 2.0), 0.03, m, 8)
        for sx in (-0.42, 0.42): [b.bar((sx + q * 0.19, 0, 1.98), (sx + q * 0.19, 0.08 * (1 if sx > 0 else -1), 0.48), 0.007, d['steel'], 5) for q in (-1, 1)]; b.box((sx, 0.08 * (1 if sx > 0 else -1), 0.47), (0.44, 0.17, 0.03), d['yellow'], 0.008)
    elif kind == 'washing':
        [b.bar((s * 1.6, 0, 0), (s * 1.6, 0, 1.95), 0.035, d['steel'], 8) for s in (-1, 1)]; [b.box((s * 1.6, 0, 1.92), (0.05, 0.7, 0.05), d['steel'], 0.005) for s in (-1, 1)]; [span(b, (-1.6, q, 1.93), (1.6, q, 1.93), 0.06, 0.005, wl, 8) for q in (-0.3, 0.3)]; clothes(b, (-1.6, -0.3, 1.93), (1.6, -0.3, 1.93), 0.06, 5, random.Random(4)); clothes(b, (-1.6, 0.3, 1.93), (1.6, 0.3, 1.93), 0.06, 4, random.Random(9))
    return b.done((x, y, z), rz, coll='street')


def clothes(b, p, q, sag, n, rnd):
    """Shirts, socks, towels and one pair of enormous shorts on a line."""
    p, q = np.array(p, float), np.array(q, float); u = (q - p) / np.linalg.norm(q - p); C = (0xe63946, 0x3a86c8, 0xf4f1ea, 0xffb703, 0x2ec4b6, 0xf28482, 0x6a4c93, 0x8ac926); nrm = np.array([-u[1], u[0], 0])
    for i in range(n):
        t = (i + 0.5) / n; c = p + (q - p) * t - np.array([0, 0, 4 * sag * t * (1 - t)]); m = plain('cloth%d' % (i % 8), C[(i * 3 + n) % 8], 0.9, bump=0.3, bscale=120); k = rnd.choice(('shirt', 'towel', 'shorts', 'socks')) if i else 'shorts'; fl = rnd.uniform(-0.05, 0.05)
        P = lambda x, z, w=0.0: tuple(c + u * x + np.array([0, 0, z - 0.012]) + nrm * (fl * -z * 2 + 0.018 * math.sin(x * 17 + z * 5) + w))
        S = {'towel': [(-0.24, 0.24, 0, -0.62)], 'shirt': [(-0.2, 0.2, 0, -0.55), (-0.36, -0.2, 0, -0.2), (0.2, 0.36, 0, -0.2)], 'shorts': [(-0.3, 0.3, 0, -0.2), (-0.32, -0.02, -0.2, -0.52), (0.02, 0.32, -0.2, -0.52)], 'socks': [(-0.18, -0.08, 0, -0.3), (-0.18, 0.0, -0.3, -0.38), (0.08, 0.18, 0, -0.3), (0.08, 0.26, -0.3, -0.38)]}[k]
        for x0, x1, z0, z1 in S:
            for w in (0.0, 0.006): G = [[P(x0 + (x1 - x0) * a / 6, z0 + (z1 - z0) * e / 5, w) for a in range(7)] for e in range(6)]; b.grid(G if not w else G[::-1], m)
        [b.box(tuple(c + u * s * 0.16 + np.array([0, 0, 0.005])), (0.018, 0.018, 0.07), IN.mats()['wood'], 0) for s in (-1, 1)]


def crates(x, y, rz, z=Z + 0.02):
    kit.model('plastic_crate_01', (x, y, z), rz); kit.model('plastic_crate_01', (x, y, z + 0.3), rz + 9)


# ------------------------------------------------------------------ the streets
def wall_items(x, y, rz, L, H, seed, doors=(), duct=False, fe=0, ivy_=0, avoid=(), ac=2):
    """Back or side wall dressing. Local x runs 0..L along the wall seen from outside."""
    d = IN.mats(); rnd = random.Random(seed); b = Batch('wallkit%d' % seed)
    if fe: fire_escape(b, fe, x=L * 0.5)
    if duct: ducts(b, L - 1.3, H, d['galv'])
    meters(b, 0.75, rnd.randint(2, 4))
    for i in range(ac): q = L * (0.22 + 0.5 * i / max(1, ac)) + 0.9; not any(abs(q - a) < 1.3 for a in [*doors, *avoid]) and condenser(b, q, -0.35, 0.18 if i % 2 else 2.85, 0.95); (i % 2 == 0) and not any(abs(q - a) < 1.3 for a in [*doors, *avoid]) and [b.bar((q + s * 0.3, -0.5, 2.85), (q + s * 0.3, 0, 2.5), 0.014, d['iron'], 5) for s in (-1, 1)]
    for i in range(3): zz = 2.55 + 0.18 * i; b.bar((0.3, -0.035, zz + 0.4), (L - 0.4, -0.035, zz + 0.4), 0.016, d['steel'], 6)
    for q in [L * f for f in (0.33, 0.62, 0.9)]: b.box((q, -0.04, 3.35), (0.4, 0.05, 0.26), d['dark'], 0.004); [b.box((q, -0.068, 3.26 + 0.045 * k), (0.36, 0.01, 0.014), d['steel'], 0) for k in range(5)]
    ivy_ and ivy(b, L * 0.86, 2.6, ivy_, rnd, seed); b.done((x, y, 0.0), rz, coll='walls')
    for i, q in enumerate(doors): back_door(*off(x, y, rz, q, 0), rz, 10 + seed % 7 * 2 + i, ('frame_g', 'frame_r', 'frame_b', 'frame_k')[(seed + i) % 4], z=Z)


def back_lot():
    """Behind the avenue: service doors, dumpsters, staff parking, laundry between fire escapes, the mart's loading yard."""
    d = IN.mats(); rnd = random.Random(71); lot = bpy.data.materials['lot']; b = Batch('lotmarks'); w = bpy.data.materials['paint_w']; zz = Z + 0.024
    b2 = Batch('loadyard'); b2.bz(13, 34, 30.2, 37.5, 0.0, Z + 0.021, lot, 0); b2.done(coll='ground')
    for i in range(12): x = -29.6 + 2.75 * i; b.bz(x - 0.05, x + 0.05, 26.6, 30.9, zz - 0.01, zz, w, 0)
    for i in range(6): x = 36.5 + 2.75 * i; b.bz(x - 0.05, x + 0.05, 26.6, 30.9, zz - 0.01, zz, w, 0)
    for i in range(9): b.bz(21.0 + 0.36 * i, 21.18 + 0.36 * i, 31.0, 34.6, zz - 0.01, zz, bpy.data.materials['paint_y'], 0)
    b.done(coll='ground'); [text(t, (x, y, zz + 0.001), 0.5, w, rz, 0.0005, rx=0, c='ground') for t, x, y, rz in (('STAFF ONLY', -26.9, 26.1, 0), ('NOT YOU BIX', -10.4, 26.1, 0), ('LOADING', 22.7, 35.2, 180), ('BANK STAFF', 41.4, 26.1, 0))]
    c = Batch('lotcracks'); c.at((0, 0, Z + 0.02)); [asphalt(c, *q, rnd, 0.8) for q in ((-52, -41.6, 23.4, 31), (-30.4, 10, 23.4, 31), (31, 52, 23.4, 31), (14, 33, 31, 37))]; c.done(coll='ground')
    for i, (x, w_, H, dr, du, fe, iv, av) in enumerate(((-41, 12, 20.5, (6.2,), False, 5, 0, ()), (-22, 9, 13.9, (4.6,), False, 3, 0, ()), (-12, 10, 13.9, (5.2,), False, 0, 5.5, ()), (2, 14, 17.2, (), True, 4, 0, (3.5,)), (11, 9, 10.6, (3.4,), True, 0, 4.0, ()), (39, 9, 13.9, (4.4,), False, 3, 0, ()), (53, 14, 13.9, (9.4,), False, 0, 0, ()))):
        wall_items(x, 23.0, 180, w_, H, 300 + i, dr, du, fe, iv, av, 0 if i == 6 else 2)
    wall_items(-31, 28.0, 180, 10, 10.6, 310, (), False, 0, 0, (1.8, 3.0), 2)
    # washing across the back of home and Tony's
    q = Batch('laundrylines')
    for p, r, n in (((-45.4, 21.95, 9.3), (-28.0, 21.95, 9.9), 0), ((-26.5, 24.2, 6.1), (-5.0, 24.2, 6.0), 11), ((-6.5, 24.0, 9.2), (-26.0, 24.0, 9.0), 9)):
        if n: span(q, p, r, 0.55, 0.008, d['whiteP'], 16); clothes(q, p, r, 0.55, n, random.Random(n))
    q.done(coll='walls')
    for x, y, rz, c_, o in ((-49.5, 24.0, 180, 0x2f6b45, False), (-19.0, 24.0, 180, 0x2b5f9e, True), (4.4, 24.05, 180, 0x7a3b2a, False), (32.4, 24.0, 180, 0x2f6b45, True), (28.0, 30.9, 0, 0x2b5f9e, False)): dumpster(x, y, rz, c_, o)
    pallets(-51.0, 28.6, 5, 6); pallets(17.2, 31.4, 0, 7); pallets(18.9, 31.5, 90, 4); pallets(9.6, 25.0, 88, 3)
    for x, y, a in ((-46.8, 24.1, 30), (-46.2, 23.8, 80), (-15.7, 23.9, 12), (6.2, 24.0, -30), (5.8, 24.7, 40), (34.2, 24.1, 5)): kit.model('trashbag', (x, y, Z + 0.02), a, 1.0)
    for x, y, a, z in ((-44.6, 24.0, 5, 0), (-44.7, 24.0, 20, 0.42), (15.2, 31.3, -8, 0), (15.3, 31.3, 12, 0.42), (15.9, 31.35, 3, 0), (35.6, 24.0, 10, 0)): kit.model('cardboard_box_01', (x, y, Z + 0.02 + z), a)
    crates(-9.0, 23.75, 8); crates(-9.7, 23.7, -4); crates(20.3, 31.0, 0); kit.model('hand_truck', (20.0, 32.4, Z + 0.02), 190); [cone(x, y, 0, Z + 0.02) for x, y in ((20.6, 35.6), (24.9, 35.6), (13.9, 33.2))]
    kit.model('old_tyre', (-30.6, 29.9, Z + 0.02), 0); kit.model('old_tyre', (-30.5, 29.05, Z + 0.02), 40)
    for i, k, c_, a in ((0, 'hatch', 0x8ac926, 90), (1, 'sedan', 0x343a40, 90), (3, 'pickup', 0xe63946, -90), (4, 'hatch', 0x3a86c8, 90), (6, 'suv', 0x22577a, 90), (8, 'hatch', 0xf28482, -90), (10, 'sedan', 0xf4f1ea, 90)): V.car(k, c_, (-28.22 + 2.75 * i, 28.75, Z + 0.02), a, seed=100 + i, lights=False)
    for i, k, c_, a in ((0, 'sedan', 0x23272b, 90), (1, 'suv', 0x6a4c93, 90), (3, 'sedan', 0xffb703, -90)): V.car(k, c_, (37.87 + 2.75 * i, 28.75, Z + 0.02), a, seed=120 + i, lights=False)
    V.car('van', 0xf4f1ea, (22.75, 33.95, Z + 0.02), 90, seed=130, lights=False, label=('BRICK MART', 0x1b8a4b))
    b = Batch('sofa'); m = plain('sofa', 0x9a5b3c, 0.9, bump=0.6, bscale=160); b.box((0, 0, 0.27), (1.9, 0.8, 0.3), m, 0.05); b.box((0, 0.34, 0.6), (1.9, 0.22, 0.6), m, 0.06); [b.box((s * 0.88, 0, 0.45), (0.2, 0.8, 0.42), m, 0.05) for s in (-1, 1)]; [b.box((s * 0.4, -0.06, 0.47), (0.74, 0.62, 0.14), m, 0.05) for s in (-1, 1)]; b.done((-37.6, 30.6, Z + 0.02), 176, coll='street'); pic('fly_sale', (-37.6, 30.1, Z + 0.62), 0.42, 0.28, 0, c='street')
    fencing((-53, 31.6), (8.2, 31.6), gate=((50.5, 53.2),), green=0.3, seed=2); fencing((12, 31.6), (13, 37.7), h=1.55, green=0.4, seed=3); fencing((13, 37.7), (34, 37.7), green=0.35, seed=4); fencing((34, 37.7), (35.2, 31.6), green=0.4, seed=5); fencing((35.2, 31.6), (53, 31.6), green=0.3, seed=6)
    b = line([(-50, 32.6), (-33.5, 32.6), (-15.5, 32.6), (3, 32.6)], 90, 'lot', cans=(1,)); b.done(coll='walls'); b = line([(36.6, 32.6), (52, 32.6)], 90, 'lot2', cans=(0,)); [span(b, (*off(3, 32.6, 90, dx, -0.14), Z + 8.6), (*off(36.6, 32.6, 90, dx, -0.14), Z + 8.6), 0.7, 0.011, d['blackrub'], 16) for dx in (-0.92, -0.34, 0.92)]
    for x, h in ((-47, 11), (-26.5, 9.5), (-17, 9.6), (-5, 10.5), (6, 8.2), (43, 9.5)): span(b, (x, 32.4, 6.75), (x + 0.5, 23.02, h * 0.62), 0.35, 0.012, d['blackrub'], 10)
    b.done(coll='walls'); L = Batch('lotleaves')
    for x in range(-52, 53, 4):
        if 10 < x < 36: continue
        leaves(L, x, 31.2, 26, rnd, 1.4, 0.25, Z + 0.02); leaves(L, x + 1, 23.35, 12, rnd, 1.2, 0.18, Z + 0.02)
    L.done(coll='ground'); [weed(rnd.uniform(-52, 9), rnd.choice((23.15, 31.5)), rnd, z=Z + 0.02) for _ in range(46)]; [weed(rnd.uniform(31, 52), rnd.choice((23.15, 31.5)), rnd, z=Z + 0.02) for _ in range(20)]
    for x, y in ((-7, 27.0), (-33.5, 30.6)): F.litter([(x, 31.0, 16)], rnd, Z + 0.02)


def alley():
    """The narrow one beside the mart: fire escape, pipes, cat mural, neon, bulbs overhead, washing and a puddle."""
    d = IN.mats(); rnd = random.Random(72); lot = bpy.data.materials['lot']; b = Batch('alleyfloor'); b.bz(26.08, 29.92, 10.35, 30.0, 0.1, Z + 0.004, lot, 0); b.box((28.0, 20.2, Z + 0.004), (0.3, 19.0, 0.012), d['trimd'], 0); [b.box((28.0, 11.4 + 0.5 * i, Z + 0.011), (0.22, 0.04, 0.006), d['iron'], 0) for i in range(36)]; b.done(coll='ground')
    c = Batch('alleycracks'); c.at((0, 0, Z + 0.004)); asphalt(c, 26.3, 27.8, 10.6, 29.6, rnd, 1.6); asphalt(c, 28.2, 29.8, 10.6, 29.6, rnd, 1.6); pd = plain('puddle', 0x3a4148, 0.03, coat=1.0)
    for px, py, r in ((28.75, 15.6, 0.62), (27.2, 23.4, 0.5)): P = [(px + r * (1 + 0.25 * math.sin(3 * a + py)) * math.cos(a), py + 1.4 * r * (1 + 0.2 * math.cos(2 * a)) * math.sin(a), 0.0075) for a in [2 * math.pi * k / 28 for k in range(28)]]; [c.tri([(px, py, 0.0075), P[k], P[(k + 1) % 28]], pd) for k in range(28)]
    c.done(coll='ground'); wall_items(30.0, 23.0, -90, 13, 13.9, 320, (11.6,), False, 0, 0, (6.5,), 1); b = Batch('alley_fe'); fire_escape(b, 3, 3.2); b.done((30.0, 16.6, 0), -90, coll='walls')
    b = Batch('alley_mart'); ducts(b, 11.2, 10.6, d['galv']); meters(b, 17.6, 3); condenser(b, 14.0, -0.32, 2.7, 0.95); condenser(b, 15.3, -0.32, 2.7, 0.95); [b.bar((q + s * 0.3, -0.5, 2.7), (q + s * 0.3, 0, 2.35), 0.014, d['iron'], 5) for q in (14.0, 15.3) for s in (-1, 1)]; [b.bar((2.6, -0.04, z), (13.0, -0.04, z), 0.02, d['steel'], 6) for z in (3.5, 3.62)]; ivy(b, 1.4, 2.2, 6.0, rnd, 5); b.done((26.0, 10.4, 0), 90, coll='walls')
    pic('mural_cat', (26.03, 25.9, 2.05), 4.1, 2.82, 90); neon('LATE NITE TOYS', 29.94, 11.75, 3.35, -90, 0.2, 0xff4fa0, border=False); [pic(n, (29.965, y, 1.95 + dz), 0.42, 0.567, -90) for n, y, dz in (('fly_band', 12.95, 0), ('fly_gym', 13.45, 0.05), ('fly_band', 13.95, -0.04), ('fly_cat', 14.45, 0.03))]
    dumpster(29.2, 28.3, -90, 0x7a3b2a, True); q = Batch('alleywash'); span(q, (26.02, 13.4, 6.9), (29.0, 13.9, 6.8), 0.18, 0.008, d['whiteP'], 8); clothes(q, (26.02, 13.4, 6.9), (29.0, 13.9, 6.8), 0.18, 5, random.Random(3)); span(q, (26.02, 19.6, 7.6), (29.98, 20.2, 7.8), 0.2, 0.008, d['whiteP'], 8); clothes(q, (26.02, 19.6, 7.6), (29.98, 20.2, 7.8), 0.2, 5, random.Random(8)); q.done(coll='walls')
    F.strings([(26.05 if i % 2 else 29.95, 11.2 + 2.9 * i, 4.7) for i in range(6)], 0.35); [weed(x, y, rnd) for x, y in ((26.25, 11.1), (29.8, 18.9), (26.2, 18.6), (29.75, 21.6), (26.3, 22.9), (29.8, 26.8), (27.9, 29.7))]; L = Batch('alleyleaves'); leaves(L, 29.6, 21.5, 60, rnd, 0.14, 1.2); leaves(L, 26.35, 18.0, 40, rnd, 0.12, 0.9); leaves(L, 28.6, 27.5, 40, rnd, 0.6, 1.0); L.done(coll='ground')


def driveways():
    d = IN.mats(); conc = pbr('drive', 'brushed_concrete', 0.45, tint=0xcfc8ba, grey=True, dirt=0.35, wet=True, ground=True); b = Batch('driveways')
    for k, (x0, x1, Y) in DRIVE.items():
        s = 1 if x1 > x0 else -1
        for i, y in enumerate(Y):
            n = 5; [b.bz(*sorted((x0 + s * (0.1 + 2.9 * j), x0 + s * (2.96 + 2.9 * j))), y - 1.42, y + 1.42, 0.12, Z + 0.024, conc, 0.01) for j in range(n)]
            e = x0 - s * 0.55; P = [(e, y - 1.75, 0.004), (e, y + 1.75, 0.004), (x0 + s * 0.12, y + 1.5, Z + 0.026), (x0 + s * 0.12, y - 1.5, Z + 0.026)]; b.quad(P if s < 0 else P[::-1], conc); [b.tri(t if s * q < 0 else t[::-1], conc) for q, t in ((-1, [(e, y - 1.75, 0.004), (x0 + s * 0.12, y - 1.5, Z + 0.026), (x0 + s * 0.12, y - 1.75, 0.004)]), (1, [(e, y + 1.75, 0.004), (x0 + s * 0.12, y + 1.75, 0.004), (x0 + s * 0.12, y + 1.5, Z + 0.026)]))]
    b.done(coll='ground')


def maple_elm():
    d = IN.mats(); rnd = random.Random(73); r = Batch('road_res'); L = Batch('leaves_res'); dr = Batch('drains_res')
    asphalt(r, -63.8, -56.2, 9, 103, rnd); asphalt(r, 56.2, 63.8, 9, 103, rnd)
    for y in (20, 44, 70, 90): [drain(dr, x, y, a) for x, a in ((-56.22, -90), (-63.78, 90), (56.22, 90), (63.78, -90))]
    r.done(coll='ground'); dr.done(coll='ground'); driveways(); bump_(-60, 57.4, 7.4); bump_(60, 69.0, 7.4)
    for x in (-56.25, -63.75, 56.25, 63.75):
        for y in range(12, 103, 3): leaves(L, x, y + rnd.uniform(-1, 1), rnd.randint(4, 16), rnd, 0.1, 0.9, 0.0)
    for y in range(18, 104, 14): leaves(L, -65.1, y + 7, 90, rnd, 1.3, 1.3); leaves(L, 54.9, y + 7, 90, rnd, 1.3, 1.3)
    for x, y in ((-53.25, 23.4), (-53.2, 10.6), (53.2, 23.4), (53.25, 11), (-66.7, 24.2), (66.7, 24.4)): leaves(L, x, y, 110, rnd, 0.22, 0.4)
    L.done(coll='ground')
    b = line([(-53.35, y) for y in (24.6, 39, 50.6, 72, 88, 101.6)], 0, 'maple', cans=(1, 4), fly={0: ('fly_cat', 'fly_sale'), 2: ('fly_band',), 3: ('fly_cat',)})
    for y, h in ((40.5, 5.6), (56.5, 5.6), (72.5, 5.6), (88.5, 5.6)): span(b, (-53.2, y - 0.5, 6.7), (-47.05, y - 1.6, 6.0), 0.22, 0.012, d['blackrub'], 8)
    b.done(coll='walls'); b = line([(66.8, y) for y in (25.5, 39, 52, 67, 83, 99.5)], 0, 'elm', cans=(2,), fly={1: ('fly_sale',), 3: ('fly_gym', 'fly_cat')})
    for y in (39, 52, 67, 83): span(b, (66.95, y, 6.7), (72.95, y - 1.4 if y != 52 else 50.6, 6.0), 0.22, 0.012, d['blackrub'], 8)
    b.done(coll='walls')
    sign(-55.45, 21.2, 0, 'st_speed'); sign(-64.45, 101.0, 180, 'st_speed'); sign(55.4, 100.4, 180, 'st_speed'); sign(64.5, 21.6, 0, 'st_speed'); sign(-55.45, 51.8, 0, 'st_bump'); sign(-64.45, 62.0, 180, 'st_bump'); sign(64.5, 64.0, 0, 'st_bump'); sign(-55.45, 34.6, 0, 'st_school'); sign(-55.2, 103.1, 0, 'st_stop'); sign(64.8, 103.1, 0, 'st_stop'); sign(-64.45, 32.0, 180, 'st_nopark', top=2.2); sign(64.5, 35.6, 0, 'st_nopark', top=2.2); sign(-64.45, 90.6, 180, 'st_school'); corner(-54.2, 102.6, 0, 'NORTH RD', 'MAPLE ST'); corner(65.7, 102.6, 0, 'NORTH RD', 'ELM ST')
    w = bpy.data.materials['paint_w']; text('SLOW', (-58.0, 47.5, 0.003), 1.5, w, 0, 0.0005, rx=0, c='ground'); text('SLOW', (-62.0, 68.0, 0.003), 1.5, w, 180, 0.0005, rx=0, c='ground'); text('SLOW', (62.0, 56.0, 0.003), 1.5, w, 0, 0.0005, rx=0, c='ground')
    # parked along the kerb, never across a driveway
    pal = (0x2ec4b6, 0xe63946, 0xf4f1ea, 0xffb703, 0x343a40, 0x8ac926, 0x6a4c93, 0x3a86c8); ks = ('hatch', 'sedan', 'suv', 'pickup'); k = 0
    for x, a, Y, D in ((-63.0, -90, (21.5, 28.0, 37.8, 43.7, 55.2, 72.2, 87.5), DRIVE['mw'][2]), (63.0, 90, (23.5, 32.0, 38.4, 50.4, 65.2, 82.6, 87.8), DRIVE['ee'][2])):
        for y in Y:
            if all(abs(y - q) > 4.2 for q in D): V.car(ks[k % 4], pal[(k * 3 + 1) % 8], (x, y, 0), a, seed=140 + k, lights=False)
            k += 1
    for i, (k_, c, x, y, a) in enumerate((('suv', 0x8a4a2a, -46.4, 48.2, 180), ('hatch', 0x3fc1c9, -47.0, 80.2, 0), ('sedan', 0xf2d27c, -72.6, 48.2, 0), ('pickup', 0x22577a, -73.0, 78.7, 180), ('sedan', 0xc65a3f, 73.0, 58.3, 180), ('hatch', 0xf39ab0, 73.4, 92.2, 0))): V.car(k_, c, (x, y, Z + 0.024), a, seed=160 + i, lights=False)
    hoop(-43.6, 64.2, 270); kit.model('football', (-47.2, 63.8, Z + 0.024), 0); hoop(-76.6, 64.0, 90); hoop(76.6, 44.2, 270); F.bike((-50.6, 65.3, Z + 0.02), 200, 0xffb703, 9); F.bike((70.4, 45.2, Z + 0.02), 20, 0x8ac926, 8); F.bike((-71.0, 97.0, Z + 0.024), 100, 0xe63946, 8)
    kinds = ('flamingos', 'gnomes', 'birdbath', 'doghouse', 'pool', 'bbq', 'sprinkler', 'veggies'); i = 0
    for yy in (36, 52, 68, 84):
        garden(kinds[i % 8], -50.3, yy + 1.5, -90); i += 1; garden(kinds[i % 8], -69.7, yy + 6.9, 90); i += 1
    for yy, kd in ((32, 'gnomes'), (48, 'birdbath'), (64, 'swing'), (80, 'washing')): garden(kd, *((69.7, yy + 1.4) if kd in ('gnomes', 'birdbath') else (84.6, yy + 4)), -90)
    garden('swing', -84.0, 41, 90); garden('washing', -84.5, 73, 90)
    for x, s, Y in ((-53.6, 1, (45.4, 61.4, 77.6, 93.6)), (-66.4, -1, (45.6, 61.6, 76.4, 94.6)), (66.4, 1, (41.8, 56.0, 73.8, 90.0))):       # rubbish day: two bins and a recycling crate by each drive
        for j, y in enumerate(Y): F.bin_((x, y, Z), 90 * s, ('green', 'blue')[j % 2]); j % 2 and kit.model('plastic_crate_01', (x, y - 0.75, Z), 12)
    for p in ((-55.4, 44.0), (-64.6, 74.4), (64.6, 73.0), (64.6, 27.6)): kit.model('fire_hydrant', (*p, Z), 90, 0.62)
    community_garden(rnd)
    rects = [(min(a, b_) - 0.4, max(a, b_) + 0.4, y - 1.9, y + 1.9) for a, b_, Y in DRIVE.values() for y in Y]; houses = [(-52.9, -38, yy + (2.6 if yy == 52 else 4.0), yy + (6.4 if yy == 52 else 7.4)) for yy in (36, 52, 68, 84)] + [(-81.5, -67.1, yy + 1.2, yy + 4.6) for yy in (36, 52, 68, 84)] + [(67.1, 81.5, yy + 4.0, yy + 7.4) for yy in (32, 48, 64, 80)]
    porch = [(-49.5, -38, yy - 0.6, yy + 9) for yy in (36, 52, 68, 84)] + [(-81.5, -70.5, yy - 0.6, yy + 9) for yy in (36, 52, 68, 84)] + [(70.5, 81.5, yy - 0.6, yy + 9) for yy in (32, 48, 64, 80)]; bad = rects + houses + porch; cells = []
    for x0, x1, y0, y1 in ((-52.4, -44, 33, 101), (-75, -67.6, 33, 101), (67.6, 75, 31, 101)):
        x = x0
        while x < x1:
            y = y0
            while y < y1:
                if not any(a < x < b_ and c < y < e for a, b_, c, e in bad): cells.append((x, y))
                y += 1
            x += 1
    NA.grass(cells, Z + 0.02, rnd)
    for _ in range(90): x = rnd.choice((-53.05, -55.85, -64.15, -66.95, 53.05, 55.85, 64.15, 66.95)); y = rnd.uniform(11, 101); not any(a < x < b_ and c < y < e for a, b_, c, e in rects) and weed(x + rnd.uniform(-0.05, 0.05), y, rnd)
    pic('mural_tony', (-53.03, 16.3, 2.33), 8.2, 3.05, -90); pic('mural_shapes', (53.03, 16.3, 2.33), 8.2, 3.05, 90)


def community_garden(rnd):
    """Corner plot on Maple Street: beds, shed, scarecrow and hand-painted board; on Elm the empty lot with the lonely billboard."""
    d = IN.mats(); g = NA.leaf_mat('lf_round', 0x2f7d32, 0x8bc34a); rng = np.random.default_rng(8); z = Z + 0.02; b = Batch('cgarden')
    for i in range(3):
        for j in range(2):
            x, y = -70.4 - 3.0 * i, 27.2 + 2.4 * j; b.box((x, y, z + 0.14), (2.2, 1.1, 0.28), d['wood'], 0.01); b.box((x, y, z + 0.285), (2.08, 0.98, 0.02), d['soil'], 0); fr = (d['red'], plain('coneo', 0xff6a1a, 0.5), d['yellow'])[(i + j) % 3]
            for k in range(6): p = (x - 0.85 + 0.34 * k, y + 0.22 * (-1) ** k, z + 0.42); NA.leaves(b, [(p, 0.13, 0.9 + 0.5 * (i % 2))], 90, 0.09, g, rng); b.ball((p[0] + 0.08, p[1] - 0.1, z + 0.35), 0.055, fr, 9, 6)
    b.box((-79.4, 28.4, z + 1.05), (2.0, 2.4, 2.1), d['wood'], 0.01); [b.box((-79.4, 28.4 + s * 0.68, z + 2.36), (2.4, 1.56, 0.06), d['tiles'], 0.01, R=rotx(-s * 0.42)) for s in (-1, 1)]; b.box((-78.38, 28.4, z + 0.95), (0.05, 0.95, 1.8), d['frame_g'], 0.01)
    b.bar((-74.9, 30.9, z), (-74.9, 30.9, z + 1.75), 0.03, d['wood'], 7); b.bar((-74.9, 30.2, z + 1.35), (-74.9, 31.6, z + 1.35), 0.025, d['wood'], 7); b.box((-74.9, 30.9, z + 1.15), (0.26, 0.5, 0.62), plain('flannel', 0xb03a2e, 0.9, bump=0.4), 0.05); [b.box((-74.9, 30.9 + s * 0.42, z + 1.35), (0.17, 0.42, 0.17), plain('flannel', 0xb03a2e, 0.9), 0.04) for s in (-1, 1)]; b.ball((-74.9, 30.9, z + 1.68), 0.17, plain('sack', 0xd8b878, 0.95, bump=0.7), 14, 9); b.lathe((-74.9, 30.9, z + 1.78), [(0.34, 0), (0.18, 0.03), (0.13, 0.22), (0.02, 0.25)], plain('straw', 0xd9b24a, 0.9, bump=0.7), 18); [b.ball((-74.74, 30.9 + s * 0.06, z + 1.71), 0.022, d['dark'], 7, 5) for s in (-1, 1)]
    b.box((-67.7, 26.0, z + 0.9), (0.06, 1.7, 0.62), d['wood'], 0.01); [b.bar((-67.72, 26.0 + s * 0.75, z), (-67.72, 26.0 + s * 0.75, z + 1.3), 0.035, d['wood'], 7) for s in (-1, 1)]; b.done(coll='street'); text('GROW YOUR\nOWN PIZZA', (-67.66, 26.0, z + 0.9), 0.24, d['whiteP'], 90, 0.003, c='street')
    b = Batch('billboard'); [b.bar((x, 29.6, z), (x, 29.6, z + 6.9), 0.13, d['iron'], 10) for x in (70.4, 76.6)]; b.box((73.5, 29.45, z + 5.35), (9.2, 0.16, 3.3), d['dark'], 0.02); [b.box((73.5, 29.35, z + 5.35 + s * 1.63), (9.3, 0.12, 0.1), d['steel'], 0.01) for s in (-1, 1)]; b.box((73.5, 29.0, z + 3.45), (9.2, 0.7, 0.05), d['iron'], 0); [b.pipe([(x, 29.3, z + 3.5), (x, 28.4, z + 3.6), (x, 28.3, z + 3.75)], 0.02, d['iron'], 6) for x in (70.5, 73.5, 76.5)]; [b.box((x, 28.32, z + 3.8), (0.4, 0.16, 0.1), d['dark'], 0.01) for x in (70.5, 73.5, 76.5)]; b.done(coll='street'); pic('bill_empty', (73.5, 29.36, z + 5.35), 9.0, 3.09, 0, c='street'); [lamp('SPOT', 'billlamp', (x, 28.32, z + 3.9), 260, 0xfff0d0, 0.1, 120, aim=(x, 29.4, z + 6.0)) for x in (71.5, 75.5)]


def side_streets():
    """West Side, East Side (beside the plaza) and Hall Street."""
    d = IN.mats(); rnd = random.Random(74); r = Batch('road_side'); [asphalt(r, *q, rnd) for q in ((-31.8, -24.2, -49, -9), (24.2, 31.8, -49, -9), (-130, 130, -57.8, -50.2))]; r.done(coll='ground'); dr = Batch('drains_side')
    for y in (-15, -31, -46): [drain(dr, x, y, a) for x, a in ((-24.22, -90), (-31.78, 90), (24.22, 90), (31.78, -90))]
    for x in range(-118, 119, 22): abs(abs(x) - 28) > 6 and [drain(dr, x, y, a) for y, a in ((-50.22, 0), (-57.78, 180))]
    dr.done(coll='ground'); L = Batch('leaves_side')
    for x in (-24.25, -31.75, 24.25, 31.75): [leaves(L, x, y, rnd.randint(4, 15), rnd, 0.1, 0.9, 0.0) for y in range(-47, -10, 3)]
    for y in (-50.25, -57.75): [leaves(L, x, y, rnd.randint(3, 13), rnd, 1.0, 0.1, 0.0) for x in range(-126, 127, 3) if abs(abs(x) - 28) > 5]
    for y in (-11, -25, -39): [leaves(L, s * 33.4, y, 80, rnd, 0.7, 1.3) for s in (-1, 1)]
    for x, y in ((-34.7, -23.3), (34.7, -22.7), (-34.75, -11), (34.75, -11.2)): leaves(L, x, y, 100, rnd, 0.14, 0.6)
    L.done(coll='ground')
    pic('mural_greet', (-34.97, -16.6, 2.33), 9.6, 3.12, 90); pic('mural_pigeon', (34.97, -16.6, 2.33), 8.4, 3.12, -90)
    for x, y, rz, t, c, lc in ((-35, -40.6, 90, 'USED\nBOOKS', 0x24544a, 0xf7dfa0), (-35, -34.6, 90, 'HOT\nBREAD', 0x8a3a5a, 0xffe6f0), (35, -29.4, -90, 'FRESH\nFLOWERS', 0x5c3d78, 0xffe0f0), (35, -46.6, -90, 'TOY\nFIXER', 0xc8202a, 0xffe600), (17.2, -62, 180, 'EAT', 0x3b2a20, 0xffb03a)): blade(x, y, rz, t, c, lc)
    for t, x, y, z, rz, s, c in (('OPEN', -34.92, -36.2, 2.3, 90, 0.26, 0xff3b5a), ('PIE', -34.92, -30.2, 2.3, 90, 0.3, 0x4fd0ff), ('OPEN', 34.92, -24.4, 2.3, -90, 0.24, 0x7dff6a), ('PLAY', 34.92, -45.8, 2.3, -90, 0.26, 0xffb03a)): neon(t, x, y, z, rz, s, c)
    F.cafe((-33.75, -31.6, Z), 20, (0xf7a6c1, 0xfff6ee), False); F.cafe((-33.6, -28.6, Z), -10, (0xf7a6c1, 0xfff6ee), False); F.rack((-32.9, -36.4, Z), 0); F.bike((-33.3, -36.4, Z), 90, 0x3fc1c9, -7); F.bike((-32.5, -36.45, Z), 90, 0xff7f51, 7); kit.model('standing_chalkboard_01', (-33.0, -33.8, Z), 100, 1.0); F.mailbox((-32.6, -20.2, Z), -90); F.newsbox((-32.65, -22.0, Z), -90, 'yellow'); F.newsbox((-32.65, -22.6, Z), -90, 'red'); F.bin_((-32.7, -42.2, Z), 90, 'blue'); F.planter((-34.1, -41.6, Z), 0, 'red', 0.8); F.planter((-34.1, -45.9, Z), 0, 'white', 0.8)
    kit.model('fire_hydrant', (-32.6, -45.0, Z), 90, 0.62); kit.model('fire_hydrant', (32.6, -19.6, Z), -90, 0.62); F.bin_((32.7, -21.4, Z), -90, 'green'); [F.planter((34.05, y, Z), 0, c, 0.85) for y, c in ((-24.3, 'pink'), (-25.9, 'yellow'), (-27.3, 'purple'), (-42.0, 'white'))]; F.newsbox((32.65, -33.4, Z), 90, 'blue'); F.rack((32.9, -31.0, Z), 0); F.bike((33.2, -31.0, Z), 90, 0x6a4c93, -7); kit.model('standing_chalkboard_01', (33.0, -44.6, Z), -80, 1.0); F.mailbox((32.6, -35.2, Z), 90); F.bench((34.0, -37.6, Z), -90)
    for i in range(3): kit.model('wooden_crate_01', (34.2, -28.4 - 0.62 * i, Z), 90 + 3 * i, 0.7)
    for x, y, rz, im in ((-32.5, -47.4, 180, ('st_stop',)), (23.5, -47.4, 180, ('st_stop',)), (-32.5, -13.6, 180, ('st_speed',)), (32.5, -46.6, 0, ('st_speed',)), (-32.5, -26.9, 180, ('st_nopark',)), (32.5, -37.0, 0, ('st_nopark',)), (-3.3, -58.35, -90, ('st_ped',)), (3.3, -49.65, 90, ('st_ped',)), (-62.0, -58.35, -90, ('st_speed',)), (66.0, -49.65, 90, ('st_speed',)), (98.0, -49.65, 90, ('st_school',)), (-24.6, -58.35, -90, ('st_nopark',)), (36.0, -58.35, -90, ('st_nopark',))): sign(x, y, rz, *im)
    corner(-32.9, -48.6, 0, 'HALL ST', 'WEST SIDE'); corner(33.3, -48.4, 0, 'HALL ST', 'EAST SIDE')
    k = 0; pal = (0xffb703, 0x2ec4b6, 0xf4f1ea, 0x6a4c93, 0xe63946, 0x343a40, 0x8ac926, 0x3a86c8, 0xff7f51); ks = ('sedan', 'hatch', 'pickup', 'suv', 'hatch')
    for x, a, Y in ((-30.72, -90, (-17.4, -23.6, -34.4)), (31.0, 90, (-15.6, -25.4, -36.8, -42.6))):
        for y in Y: V.car(ks[k % 5], pal[k % 9], (x, y, 0), a, seed=180 + k, lights=False); k += 1
    for x in list(range(-112, -50, 6)) + [34.5, 40.6, 46.8] + list(range(56, 122, 6)):
        if rnd.random() < 0.62 and abs(x + 60) > 2.8 and abs(x - 66) > 0 and not -88 < x < -70 and not -63 < x < -43: V.car(ks[k % 5], pal[(k * 2 + 1) % 9], (x + rnd.uniform(-0.2, 0.2), -57.0, 0), 0, seed=180 + k, lights=False)
        k += 1
    # Hall Street: overhead line on the wooded sides, benches, bins, posters, planters
    b = line([(x, -49.5) for x in range(-128, -40, 17)], 90, 'hallw', cans=(2,), fly={5: ('fly_band', 'fly_cat')}); b.done(coll='walls'); b = line([(x, -49.5) for x in range(40, 130, 17)], 90, 'halle', cans=(3,), fly={0: ('fly_gym',)}); b.done(coll='walls')
    for x, t in ((-51.0, 0), (-66.0, 0), (39.0, 0), (62.4, 0), (76, 0)): F.bench((x, -61.2, Z), 180); F.bin_((x + 1.5, -61.3, Z), 180, 'green' if x > 0 else 'blue')
    F.busstop((83.0, -59.45, Z), 180); F.mailbox((36.9, -58.6, Z), 0); [F.newsbox((x, -58.55, Z), 0, c) for x, c in ((-51.6, 'red'), (-51.0, 'yellow'), (68.5, 'blue'))]; F.cafe((20.6, -60.6, Z), 15, (0x35524a, 0xf3e7c9), False); F.cafe((23.6, -60.6, Z), -20, (0x35524a, 0xf3e7c9), False); kit.model('fire_hydrant', (-55.4, -58.5, Z), 0, 0.62); kit.model('fire_hydrant', (56.6, -58.5, Z), 0, 0.62); [F.planter((x, -61.55, Z), 0, c, 0.85) for x, c in ((17.9, 'red'), (29.4, 'yellow'), (45.0, 'pink'), (57.4, 'white'), (-46.2, 'purple'), (-58.8, 'red'), (-72.6, 'yellow'))]
    for _ in range(80): x, y = rnd.choice(((rnd.choice((-34.9, -32.12, 32.12, 34.9)), rnd.uniform(-46, -9)), (rnd.uniform(-120, 120), rnd.choice((-58.12, -49.88))))); (abs(abs(x) - 28) > 4.5) and weed(x, y, rnd)
    F.litter([(x, y, 9) for x in (-33.6, 33.6) for y in (-14, -20, -32, -43)] + [(rnd.uniform(-90, 90), -60.0, 9) for _ in range(20)], rnd); band = Batch('kerbpaint'); [band.box((x, y, 0.075), (0.02, 6.0, 0.13), plain('kerb_y', 0xe8b01e, 0.7, bump=0.3), 0) for x, y in ((-32.0 + 0.004, -45.5), (32.0 - 0.004, -12.5))]; band.done(coll='ground')


def north_road():
    """Quiet edge of town: park gate, rail fence, bike lane, benches, billboard and bus stop."""
    d = IN.mats(); rnd = random.Random(75); r = Batch('road_north'); asphalt(r, -136, 136, 104.2, 111.8, rnd); r.done(coll='ground'); dr = Batch('drains_north'); [drain(dr, x, y, a) for x in range(-120, 121, 24) for y, a in ((104.22, 180), (111.78, 0))]; dr.done(coll='ground'); b = Batch('north_marks'); w, y_ = bpy.data.materials['paint_w'], bpy.data.materials['paint_y']; x = -136
    while x < 134: b.bz(x, x + 2.2, 107.94, 108.06, 0, 0.006, y_, 0); x += 5
    b.bz(-52, 52, 105.95, 106.05, 0, 0.006, w, 0); b.done(coll='ground')
    for x in (-34, -4, 28): pic('st_bike', (x, 105.0, 0.007), 1.0, 1.0, -90, rx=0, c='ground')
    L = Batch('leaves_north'); [leaves(L, x, y, rnd.randint(5, 18), rnd, 1.2, 0.1, 0.0) for x in range(-130, 131, 3) for y in (104.25, 111.75)]; [leaves(L, rnd.uniform(-50, 50), 103.0, 30, rnd, 1.2, 0.5) for _ in range(26)]; L.done(coll='ground')
    b = line([(x, 113.0) for x in range(-128, 130, 18)], 90, 'north', cans=(3, 9), fly={5: ('fly_sale',), 8: ('fly_cat',)}); b.done(coll='walls')
    def rail(b): w = pbr('c_wood', 'wooden_planks', 0.8, tint=(1.05, 0.85, 0.65), dirt=0.15); b.box((0, 0, 0.55), (0.14, 0.14, 1.1), w, 0.02); [b.box((1.25, 0, z), (2.5, 0.05, 0.13), w, 0.01) for z in (0.45, 0.85)]
    for i in range(41): x = -52 + 2.5 * i; (8.0 < x + 1.25 < 13.6) or (-48 < x + 1.25 < -42) or inst(F.once('railfence', rail), (x, 101.6, Z + 0.02), 0, 1, 'street')
    b = Batch('parkgate')
    for s in (-1, 1): b.box((s * 2.6, 0, 1.25), (0.7, 0.7, 2.5), d['trimd'], 0.03); b.box((s * 2.6, 0, 2.56), (0.86, 0.86, 0.14), d['trim'], 0.02); b.ball((s * 2.6, 0, 2.86), 0.25, d['trim'], 18, 10)
    A = [math.pi * k / 18 for k in range(19)]; [b.pipe([(R * math.cos(a), 0, 2.4 + R * 0.62 * math.sin(a)) for a in A], 0.03, d['iron'], 7) for R in (2.45, 2.0)]; [b.bar((2.0 * math.cos(a), 0, 2.4 + 1.24 * math.sin(a)), (2.45 * math.cos(a), 0, 2.4 + 1.519 * math.sin(a)), 0.014, d['iron'], 5) for a in A[1:-1]]; b.done((10.5, 101.6, Z), 0, coll='street'); path = bpy.data.materials.get('parkpath')
    b = Batch('northpath'); b.bz(9.0, 12.0, 92, 103.2, 0.1, Z + 0.034, path or d['trimd'], 0); b.done(coll='ground'); text('PARK', (10.5, 101.52, Z + 3.05), 0.5, d['brass'], 0, 0.03, c='street'); text('PARK', (10.5, 101.68, Z + 3.05), 0.5, d['brass'], 180, 0.03, c='street')
    b = Batch('parkboard'); [b.box((s * 1.25, 0.05, 0.85), (0.14, 0.14, 1.7), d['wood'], 0.02) for s in (-1, 1)]; b.box((0, 0, 1.15), (2.5, 0.1, 1.25), d['wood'], 0.02); b.done((4.6, 102.6, Z), 180, coll='street'); pic('st_park', (4.6, 102.66, Z + 1.15), 2.3, 1.15, 180, c='street')
    for x in (-40, -24, -8, 22, 38): F.bench((x, 102.55, Z), 0); F.lamp_plaza((x + 3, 102.4, Z), 0); F.bin_((x - 1.5, 102.5, Z), 0, 'green')
    F.busstop((44.5, 102.5, Z), 0); sign(-20, 103.55, -90, 'st_bike'); sign(34, 103.55, -90, 'st_bike'); sign(16.2, 112.5, 90, 'st_ped'); sign(-80, 103.55, -90, 'st_speed'); sign(84, 112.5, 90, 'st_speed'); F.rack((15.4, 102.5, Z), 90); F.bike((15.4, 102.9, Z), 0, 0xff4d4d, 7); F.bike((15.45, 102.1, Z), 0, 0x3fc1c9, -7)
    k = 0
    for x, kd, c in ((-128, 'pickup', 0xc65a3f), (-101, 'suv', 0x8ac926), (-12, 'hatch', 0xffb703), (-2.6, 'sedan', 0x2ec4b6), (25, 'suv', 0xe63946), (71, 'pickup', 0x22577a), (104, 'hatch', 0xf4f1ea)): V.car(kd, c, (x, 110.75, 0), 180, seed=230 + k, lights=False); k += 1
    b = Batch('billboard2'); [b.bar((x, 0.25, 0), (x, 0.25, 6.6), 0.13, d['iron'], 10) for x in (-3, 3)]; b.box((0, 0.1, 5.1), (9.2, 0.16, 3.3), d['dark'], 0.02); [b.box((0, 0.0, 5.1 + s * 1.63), (9.3, 0.12, 0.1), d['steel'], 0.01) for s in (-1, 1)]; b.done((-52, 115.4, Z), 0, coll='street'); pic('bill_bricks', (-52, 115.41, Z + 5.1), 9.0, 3.09, 0, c='street')
    NA.grass([(x + 0.5, y) for x in range(-52, 52) for y in (100.9, 99.9) if not 7.5 < x < 13], Z + 0.03, rnd); [weed(rnd.uniform(-130, 130), rnd.choice((103.9, 112.1, 113.4)), rnd) for _ in range(70)]
    for x in range(-125, 126, 9): rnd.random() < 0.6 and NA.bush((x + rnd.uniform(-2, 2), 114.6, Z), 1.0, rnd.choice(('green', 'dark', 'yellow', 'white')), rnd) if abs(x + 52) > 7 else None


def main_marks():
    """The avenue gets the same worn asphalt, plus arrows at the lights."""
    rnd = random.Random(76); r = Batch('road_main'); [asphalt(r, a, c, -5.6, 5.6, rnd, 0.6) for a, c in ((-134, -68), (-52, -36), (-20, 20), (36, 52), (68, 134))]; r.done(coll='ground'); sign(84.5, -6.55, -90, 'st_fair', top=3.1)


def build():
    for m in ('paint_w', 'paint_y'): wear(bpy.data.materials[m], 0.6)
    kit.CURRENT[0] = 'street'; main_marks(); maple_elm(); side_streets(); north_road(); back_lot(); alley()
