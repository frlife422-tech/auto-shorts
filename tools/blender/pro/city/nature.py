"""Stylised trees, hedges, flowers and grass: real leaf geometry on a few shared meshes, instanced over the city."""
import math, random
import numpy as np
from .kit import *
from .kit import _math, _mix, _noise


def leaf_mat(name, c1, c2):
    """Leaf: two-tone per leaf cluster and per tree, light shines through."""
    if name in bpy.data.materials: return bpy.data.materials[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; p = nt.nodes['Principled BSDF']
    pos = nt.nodes.new('ShaderNodeNewGeometry').outputs['Position']; oi = nt.nodes.new('ShaderNodeObjectInfo').outputs['Random']
    f = _math(nt, 'ADD', _math(nt, 'MULTIPLY', _noise(nt, 1.6, 3, 0.7, pos), 1.5), _math(nt, 'MULTIPLY_ADD', oi, 0.5, -0.55), clamp=True)
    c = _mix(nt, f, lin(c1), lin(c2)); nt.links.new(c, p.inputs['Base Color']); p.inputs['Roughness'].default_value = 0.5; p.inputs['Specular IOR Level'].default_value = 0.25
    tr = nt.nodes.new('ShaderNodeBsdfTranslucent'); nt.links.new(_mix(nt, 1.0, c, (1.15, 1.2, 0.5), 'MULTIPLY'), tr.inputs[0])
    mx = nt.nodes.new('ShaderNodeMixShader'); mx.inputs[0].default_value = 0.35; nt.links.new(p.outputs[0], mx.inputs[1]); nt.links.new(tr.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], nt.nodes['Material Output'].inputs[0]); m.diffuse_color = (*lin(c2), 1); return m


def leaves(b, blobs, n, size, m, rng, fill=0.42):
    """n folded leaves scattered over the shells of the blobs [(centre, radius, squash)], normals follow the crown."""
    w = np.array([r * r for _, r, _ in blobs]); idx = rng.choice(len(blobs), n, p=w / w.sum())
    C = np.array([c for c, _, _ in blobs])[idx]; R = np.array([r for _, r, _ in blobs])[idx]; S = np.array([s for _, _, s in blobs])[idx]
    d = rng.normal(size=(n, 3)); d /= np.linalg.norm(d, axis=1)[:, None]
    rad = R * (1 - fill * rng.random(n) ** 2.2); p = C + d * np.stack([rad, rad, rad * S], 1)
    t = np.cross(d, rng.normal(size=(n, 3))); t /= np.linalg.norm(t, axis=1)[:, None]; t = t + d * rng.uniform(-0.3, 0.7, n)[:, None]; t /= np.linalg.norm(t, axis=1)[:, None]
    s = np.cross(t, d); s /= np.linalg.norm(s, axis=1)[:, None]; up = np.cross(s, t)
    L = size * rng.uniform(0.7, 1.3, n)[:, None]; W = L * 0.36
    v = np.stack([p - t * L * 0.5, p + s * W + up * L * 0.1, p + t * L * 0.5, p - s * W + up * L * 0.1], 1).reshape(-1, 3)
    nn = np.repeat(d * 0.75 + up * 0.25, 4, 0); nn /= np.linalg.norm(nn, axis=1)[:, None]
    q = np.arange(4 * n).reshape(-1, 4); b._add(v, nn, q, [], m)


def tree_src(kind, seed):
    rnd = random.Random(seed); rng = np.random.default_rng(seed); b = Batch(f'tree_{kind}_{seed}'); bark = pbr('c_bark', 'bark_brown_02', 0.9, tint=0x8a6a50, grey=True, nrm=1.4, dirt=0.2)
    if kind == 'round': H, blobs, lm, ls, n = 2.5, [], leaf_mat('lf_round', 0x2f7d32, 0x8bc34a), 0.27, 5200
    elif kind == 'maple': H, blobs, lm, ls, n = 2.7, [], leaf_mat('lf_maple', 0xc7431f, 0xffb02e), 0.29, 5000
    elif kind == 'pink': H, blobs, lm, ls, n = 2.0, [], leaf_mat('lf_pink', 0xe85f98, 0xffc4dd), 0.19, 6800
    elif kind == 'gold': H, blobs, lm, ls, n = 2.8, [], leaf_mat('lf_gold', 0xb9c22e, 0xf9e04c), 0.23, 5200
    elif kind == 'cypress':
        lm = leaf_mat('lf_cyp', 0x1f5a3a, 0x4f9a55); b.lathe((0, 0, 0), [(0.13, 0), (0.09, 0.9)], bark, 9)
        leaves(b, [((0, 0, 0.9 + 0.42 * i), 0.62 * math.sin(math.pi * min(1, (i + 1.6) / 11.5)) + 0.08, 1.0) for i in range(10)], 5200, 0.17, lm, rng); return b.done(link=False)
    elif kind == 'pine':
        lm = leaf_mat('lf_pine', 0x1c5140, 0x3f8f63); b.lathe((0, 0, 0), [(0.17, 0), (0.05, 5.6)], bark, 9)
        for i in range(12):
            z = 0.95 + 0.42 * i; r = 1.6 * (1 - i / 12.8)
            leaves(b, [((math.cos(a) * r * 0.55, math.sin(a) * r * 0.55, z - 0.1 * r), r * 0.5, 0.62) for a in np.arange(6) * math.pi / 3 + i * 0.5], int(260 + 620 * r / 1.55), 0.19, lm, rng)
        leaves(b, [((0, 0, 5.8), 0.25, 1.8)], 120, 0.16, lm, rng); return b.done(link=False)
    # trunk with a slight lean, main branches, crown of overlapping balls around the branch tips
    lean = np.array([rnd.uniform(-0.12, 0.12), rnd.uniform(-0.12, 0.12)]); P = [np.array([0, 0, 0.0])]
    for i in range(1, 6): P.append(np.array([lean[0] * i + rnd.uniform(-0.04, 0.04), lean[1] * i + rnd.uniform(-0.04, 0.04), H * i / 5]))
    for i in range(5): b.bar(P[i], P[i + 1], 0.2 * (1 - 0.1 * i) * (1.3 if i == 0 else 1), bark, 9, r2=0.2 * (1 - 0.1 * (i + 1)))
    top = P[-1]; nb = 6
    for k in range(nb):
        a = 2 * math.pi * k / nb + rnd.uniform(-0.3, 0.3); r = rnd.uniform(0.85, 1.3); tip = top + np.array([math.cos(a) * r, math.sin(a) * r, rnd.uniform(0.5, 1.3)]); mid = (top + tip) / 2 + np.array([0, 0, 0.12])
        b.bar(top - [0, 0, 0.15], mid, 0.1, bark, 7, r2=0.07); b.bar(mid, tip, 0.07, bark, 6, r2=0.03); blobs.append((tuple(tip + [0, 0, 0.25]), rnd.uniform(0.75, 1.0), 0.8))
    blobs += [(tuple(top + [0, 0, 1.5]), 1.25, 0.85), (tuple(top + [rnd.uniform(-0.3, 0.3), rnd.uniform(-0.3, 0.3), 2.2]), 0.85, 0.85)]
    leaves(b, blobs, n, ls, lm, rng); return b.done(link=False)


SRC = {}


def tree(kind, loc, s=1.0, rnd=random):
    k = (kind, rnd.randint(0, 2))
    if k not in SRC: SRC[k] = tree_src(kind, 11 * k[1] + 3)
    return inst(SRC[k], loc, rnd.uniform(0, 360), s * rnd.uniform(0.9, 1.12), 'trees')


def bush(loc, s=1.0, kind='green', rnd=random):
    k = ('bush' + kind, rnd.randint(0, 2))
    if k not in SRC:
        rng = np.random.default_rng(k[1] + 40); b = Batch('bush_%s%d' % (kind, k[1])); bl = [((rng.uniform(-0.3, 0.3), rng.uniform(-0.3, 0.3), 0.32), rng.uniform(0.3, 0.42), 0.9) for _ in range(5)]
        leaves(b, bl, 1300, 0.12, leaf_mat('lf_round', 0x2f7d32, 0x8bc34a) if kind != 'dark' else leaf_mat('lf_cyp', 0x1f5a3a, 0x4f9a55), rng)
        if kind in FLOWERS:
            for i in range(60):
                c, r, _ = bl[i % 5]; d = rng.normal(size=3); d /= np.linalg.norm(d); d[2] = abs(d[2]); b.ball(np.array(c) + d * r, 0.045, plain('c_flw_' + kind, FLOWERS[kind], 0.55), 6, 4)
        SRC[k] = b.done(link=False)
    return inst(SRC[k], loc, rnd.uniform(0, 360), s * rnd.uniform(0.85, 1.15), 'trees')


FLOWERS = dict(red=0xff3d5a, yellow=0xffd23f, pink=0xff8fd0, white=0xffffff, purple=0x9b5de5)


def flowerbed(loc, rx, ry, col, rnd=random):
    """Dense patch of flowers (one mesh per colour, instanced)."""
    k = 'fl_' + col
    if k not in SRC:
        rng = np.random.default_rng(7); b = Batch(k); g = leaf_mat('lf_round', 0x2f7d32, 0x8bc34a); fm = plain('c_flw_' + col, FLOWERS[col], 0.55); ym = plain('c_flw_core', 0xffc21a, 0.6)
        for i in range(26):
            x, y = rng.uniform(-0.5, 0.5, 2); h = rng.uniform(0.2, 0.34); b.bar((x, y, 0), (x + rng.uniform(-0.03, 0.03), y, h), 0.008, g, 4)
            for a in range(5): b.ball((x + 0.045 * math.cos(a * 1.257), y + 0.045 * math.sin(a * 1.257), h), 0.032, fm, 6, 4, 0.5)
            b.ball((x, y, h + 0.012), 0.022, ym, 6, 4)
        leaves(b, [((rng.uniform(-0.45, 0.45), rng.uniform(-0.45, 0.45), 0.05), 0.16, 0.7) for _ in range(12)], 420, 0.1, g, rng); SRC[k] = b.done(link=False)
    n = max(1, int(rx * ry * math.pi / 0.75))
    for _ in range(n):
        a = rnd.uniform(0, 6.28); r = math.sqrt(rnd.random()); inst(SRC[k], (loc[0] + rx * 0.85 * r * math.cos(a), loc[1] + ry * 0.85 * r * math.sin(a), loc[2]), rnd.uniform(0, 360), rnd.uniform(0.8, 1.1), 'trees')


def grass(cells, z, rnd=random):
    """Lawn tufts: 1 m tiles of blades placed on the given cell centres."""
    if 'grass0' not in SRC:
        for k in range(3):
            rng = np.random.default_rng(k + 90); n = 620; p = np.column_stack([rng.uniform(-0.55, 0.55, (n, 2)), np.zeros(n)]); a = rng.uniform(0, 6.28, n); h = rng.uniform(0.05, 0.12, n); w = 0.009
            s = np.column_stack([np.cos(a), np.sin(a), np.zeros(n)]) * w; bend = np.column_stack([-np.sin(a), np.cos(a), np.zeros(n)]) * (h * rng.uniform(-0.5, 0.5, n))[:, None]
            v = np.stack([p - s, p + s, p + bend + np.column_stack([np.zeros((n, 2)), h])], 1).reshape(-1, 3); b = Batch('grass%d' % k)
            b._add(v, np.tile([0, 0, 1.0], (3 * n, 1)), [], np.arange(3 * n).reshape(-1, 3), leaf_mat('lf_grass', 0x3f8f35, 0x9bd151)); SRC['grass%d' % k] = b.done(link=False)
    for x, y in cells: inst(SRC['grass%d' % rnd.randint(0, 2)], (x, y, z), rnd.choice((0, 90, 180, 270)), (1, 1, rnd.uniform(0.8, 1.3)), 'grass')


def hedge(b, x0, y0, x1, y1, h=0.8, w=0.6, z=0.0, seed=1):
    """Clipped hedge between two points (added to a batch): dark core with a skin of leaves."""
    rng = np.random.default_rng(seed); L = math.hypot(x1 - x0, y1 - y0); a = math.atan2(y1 - y0, x1 - x0); g = leaf_mat('lf_cyp', 0x1f5a3a, 0x4f9a55); cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    b.box((cx, cy, z + h / 2), (L - 0.06, w - 0.08, h - 0.04), plain('c_hedgecore', 0x1c4a2c, 0.9), 0.05, rz=math.degrees(a)); n = int(L * (2 * h + w) * 260)
    u = rng.uniform(-L / 2, L / 2, n); f = rng.random(n) * (2 * h + w); side = f < 2 * h; y = np.where(side, np.where(f < h, -w / 2, w / 2), f - 2 * h - w / 2); zz = np.where(side, f % h, h)
    nr = np.column_stack([np.zeros(n), np.where(side, np.sign(y), 0), np.where(side, 0, 1.0)]) + rng.normal(size=(n, 3)) * 0.45; nr /= np.linalg.norm(nr, axis=1)[:, None]
    p = np.column_stack([u, y, zz]) + rng.normal(size=(n, 3)) * 0.02; t = np.cross(nr, rng.normal(size=(n, 3))); t /= np.linalg.norm(t, axis=1)[:, None]; s = np.cross(nr, t); l = 0.055
    v = np.stack([p - t * l, p + s * l * 0.6, p + t * l, p - s * l * 0.6], 1).reshape(-1, 3); R = rotz(a); b._add(v @ R.T + [cx, cy, z], np.repeat(nr, 4, 0) @ R.T, np.arange(4 * n).reshape(-1, 4), [], g)
