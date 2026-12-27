"""Mesh batches and materials for the city.

A Batch collects thousands of parts into one mesh object (one draw, one BVH), each part with its own material and
rounded (chamfered, soft-shaded) edges, so a whole building costs one object instead of two thousand.

Materials carry Value nodes labelled NIGHT and WET: `switch('NIGHT', 1.0)` turns lamps, windows and signs on in the
whole city, `switch('WET', 1.0)` wets every road and pavement. Nothing is rebuilt between day, night and rain.
"""
import bpy, math, os, sys, random, zlib
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import sets

GEN = sets.GENDIR
COL = {}


def lin(h):
    c = [((h >> s) & 255) / 255 for s in (16, 8, 0)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)


def rotz(a):
    c, s = math.cos(a), math.sin(a); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.0]])


def rotx(a):
    c, s = math.cos(a), math.sin(a); return np.array([[1.0, 0, 0], [0, c, -s], [0, s, c]])


def roty(a):
    c, s = math.cos(a), math.sin(a); return np.array([[c, 0, s], [0, 1.0, 0], [-s, 0, c]])


# ---- chamfered box template: 24 vertices (4 per side, each owned by one side so it takes that side's normal)
def _template():
    ids = {}; V = []; N = []
    for a in range(3):
        u, v = (a + 1) % 3, (a + 2) % 3
        for s in (-1, 1):
            for su, sv in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                sg = [0, 0, 0]; sg[a], sg[u], sg[v] = s, su, sv
                ids[(a, tuple(sg))] = len(V); V.append((a, sg)); n = [0, 0, 0]; n[a] = s; N.append(n)
    F = []
    for a in range(3):
        u, v = (a + 1) % 3, (a + 2) % 3
        for s in (-1, 1):
            q = []
            for su, sv in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                sg = [0, 0, 0]; sg[a], sg[u], sg[v] = s, su, sv; q.append(ids[(a, tuple(sg))])
            F.append(q if s > 0 else q[::-1])
    for a in range(3):                       # edges: between sides a and b, running along c
        b, c = (a + 1) % 3, (a + 2) % 3
        for sa in (-1, 1):
            for sb in (-1, 1):
                p = []
                for sc in (-1, 1):
                    sg = [0, 0, 0]; sg[a], sg[b], sg[c] = sa, sb, sc; p.append((ids[(a, tuple(sg))], ids[(b, tuple(sg))]))
                q = [p[0][0], p[0][1], p[1][1], p[1][0]]
                F.append(q if sa * sb > 0 else q[::-1])
    for sx in (-1, 1):
        for sy in (-1, 1):
            for sz in (-1, 1):
                q = [ids[(a, (sx, sy, sz))] for a in range(3)]
                F.append(q if sx * sy * sz > 0 else q[::-1])
    return np.array([a for a, _ in V]), np.array([s for _, s in V], float), np.array(N, float), F


TA, TS, TN, TF = _template()
_own = np.zeros((24, 3)); _own[np.arange(24), TA] = 1.0
TQ = np.array([f for f in TF if len(f) == 4]); TT = np.array([f for f in TF if len(f) == 3])
BQ = TQ[:6]                                   # the 6 plain sides (used without chamfer)


class Batch:
    """b = Batch('name'); b.box((x, y, z), (dx, dy, dz), mat); ...; ob = b.done(loc, rz, tint=0x...)"""

    def __init__(self, name):
        self.name = name; self.v = []; self.n = []; self.q = []; self.t = []; self.qm = []; self.tm = []; self.ng = []; self.count = 0
        self.nb = 0; self.h0 = (zlib.crc32(name.encode()) % 997) / 997; self.mats = []; self.M = None         # optional local transform (3x3, offset) applied to new parts

    def at(self, off=(0, 0, 0), rz=0.0, R=None):
        """Following parts are placed in this local frame. Call at() with nothing to reset."""
        R = rotz(math.radians(rz)) if R is None else R
        self.M = (R, np.array(off, float)); return self

    def push(self, off=(0, 0, 0), rz=0.0, R=None):
        """Nested local frame on top of the current one; pop() goes back."""
        self.st = getattr(self, 'st', []); self.st.append(self.M); R = rotz(math.radians(rz)) if R is None else R; o = np.array(off, float)
        self.M = (R, o) if self.M is None else (self.M[0] @ R, self.M[0] @ o + self.M[1]); return self

    def pop(self): self.M = self.st.pop(); return self

    def _mi(self, m):
        if m not in self.mats: self.mats.append(m)
        return self.mats.index(m)

    def _add(self, v, n, quads, tris, m):
        if self.M: v = v @ self.M[0].T + self.M[1]; n = n @ self.M[0].T
        k = self._mi(m)
        self.v.append(v); self.n.append(n)
        if len(quads): self.q.append(np.asarray(quads) + self.count); self.qm.append(np.full(len(quads), k))
        if len(tris): self.t.append(np.asarray(tris) + self.count); self.tm.append(np.full(len(tris), k))
        self.count += len(v)

    def box(self, c, d, m, ch=None, R=None, rz=0.0):
        """Box of size d centred at c; ch = chamfer (default: small and proportional, 0 = sharp)."""
        h = np.array(d, float) / 2 + min(0.0007, 0.1 * float(min(d))) * ((self.nb * 0.6180339 + self.h0) % 1); self.nb += 1          # up to 0.7 mm larger, each its own: no two faces share a plane
        ch = min(0.03, 0.18 * float(min(d))) if ch is None else min(ch, 0.44 * float(min(d)))          # a chamfer over half the thickness turns the box inside out
        v = TS * (h - ch * (1 - _own))
        n = TN
        if rz: R = rotz(math.radians(rz))
        if R is not None: v = v @ R.T; n = n @ R.T
        v = v + np.array(c, float)
        self._add(v, n, TQ if ch > 0 else BQ, TT if ch > 0 else [], m)

    def bz(self, x0, x1, y0, y1, z0, z1, m, ch=None):
        """Box by its limits."""
        self.box(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), (x1 - x0, y1 - y0, z1 - z0), m, ch)

    def quad(self, p, m):
        p = np.array(p, float); n = np.cross(p[1] - p[0], p[2] - p[0]); n /= max(1e-9, np.linalg.norm(n))
        self._add(p, np.repeat(n[None], 4, 0), [[0, 1, 2, 3]], [], m)

    def grid(self, G, m):
        """Soft sheet through a grid of points G[row][column], smooth shaded (cloth)."""
        V = np.array(G, float); nr, nc = V.shape[:2]; N = np.cross(np.gradient(V, axis=1), np.gradient(V, axis=0)); N /= np.maximum(1e-9, np.linalg.norm(N, axis=2, keepdims=True)); I = np.arange(nr * nc).reshape(nr, nc)
        self._add(V.reshape(-1, 3), N.reshape(-1, 3), np.stack([I[:-1, :-1], I[:-1, 1:], I[1:, 1:], I[1:, :-1]], -1).reshape(-1, 4), [], m)

    def tri(self, p, m):
        p = np.array(p, float); n = np.cross(p[1] - p[0], p[2] - p[0]); n /= max(1e-9, np.linalg.norm(n))
        self._add(p, np.repeat(n[None], 3, 0), [], [[0, 1, 2]], m)

    def lathe(self, c, prof, m, seg=20, caps=True, R=None, a0=0.0, a1=2 * math.pi):
        """Turned solid around the vertical through c. prof = [(radius, z), ...] from bottom to top."""
        full = abs(a1 - a0 - 2 * math.pi) < 1e-6; ns = seg if full else seg + 1
        a = a0 + (a1 - a0) * np.arange(ns) / seg; ca, sa = np.cos(a), np.sin(a)
        V = []; N = []; Q = []; k = 0
        for (r0, z0), (r1, z1) in zip(prof[:-1], prof[1:]):
            dr, dz = r1 - r0, z1 - z0; ln = math.hypot(dr, dz) or 1; nr, nz = dz / ln, -dr / ln
            for r, z in ((r0, z0), (r1, z1)):
                V.append(np.stack([r * ca, r * sa, np.full(ns, z)], 1)); N.append(np.stack([nr * ca, nr * sa, np.full(ns, nz)], 1))
            for i in range(seg):
                j = (i + 1) % ns; Q.append([k + i, k + j, k + ns + j, k + ns + i])
            k += 2 * ns
        T = []
        if caps:
            for (r, z), up in ((prof[0], -1), (prof[-1], 1)):
                if r <= 1e-5: continue
                V.append(np.concatenate([np.stack([r * ca, r * sa, np.full(ns, z)], 1), [[0, 0, z]]])); N.append(np.tile([0, 0, float(up)], (ns + 1, 1)))
                for i in range(seg):
                    j = (i + 1) % ns; T.append([k + ns, k + i, k + j] if up > 0 else [k + ns, k + j, k + i])
                k += ns + 1
        V = np.concatenate(V); N = np.concatenate(N)
        if R is not None: V = V @ R.T; N = N @ R.T
        self._add(V + np.array(c, float), N, Q, T, m)

    def cyl(self, c, r, h, m, seg=16, axis='z', r2=None):
        """Cylinder centred at c with softened rims."""
        r2 = r if r2 is None else r2; e = min(0.015, 0.2 * min(r, r2, h))
        R = {'z': None, 'x': roty(math.pi / 2), 'y': rotx(-math.pi / 2)}[axis]
        self.lathe(c, [(r - e, -h / 2), (r, -h / 2 + e), (r2, h / 2 - e), (r2 - e, h / 2)], m, seg, R=R)

    def bar(self, p, q, r, m, seg=8, r2=None):
        """Round bar from p to q."""
        p, q = np.array(p, float), np.array(q, float); d = q - p; L = np.linalg.norm(d)
        if L < 1e-6: return
        z = d / L; x = np.cross([0, 0, 1.0] if abs(z[2]) < 0.9 else [1.0, 0, 0], z); x /= np.linalg.norm(x)
        R = np.stack([x, np.cross(z, x), z], 1)
        self.lathe((p + q) / 2, [(r, -L / 2), (r if r2 is None else r2, L / 2)], m, seg, R=R)

    def torus(self, c, R_, r, m, seg=32, sub=10):
        """Ring lying in the xy plane."""
        G = [[(c[0] + (R_ + r * math.cos(b)) * math.cos(a), c[1] + (R_ + r * math.cos(b)) * math.sin(a), c[2] + r * math.sin(b)) for a in [2 * math.pi * i / seg for i in range(seg + 1)]] for b in [2 * math.pi * j / sub for j in range(sub + 1)]]; return self.grid(G, m)

    def pipe(self, pts, r, m, seg=8):
        for a, b in zip(pts[:-1], pts[1:]): self.bar(a, b, r, m, seg)

    def prism(self, poly, z0, z1, m, R=None, off=(0, 0, 0), core=None):
        """Vertical extrusion of a counter-clockwise polygon [(x, y), ...] (convex or star-shaped around its mean, or around `core`)."""
        p = np.array(poly, float); p = p if np.sum(p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1]) >= 0 else p[::-1]          # always wound outwards
        k = len(p); c = p.mean(0) if core is None else core; V = []; N = []; Q = []; T = []; b = 0
        for z, up in ((z0, -1), (z1, 1)):
            V.append(np.concatenate([np.column_stack([p, np.full(k, z)]), [[c[0], c[1], z]]])); N.append(np.tile([0, 0, float(up)], (k + 1, 1)))
            for i in range(k):
                j = (i + 1) % k; T.append([b + k, b + i, b + j] if up > 0 else [b + k, b + j, b + i])
            b += k + 1
        for i in range(k):
            j = (i + 1) % k; d = p[j] - p[i]; n = np.array([d[1], -d[0], 0.0]); n /= max(1e-9, np.linalg.norm(n))
            V.append(np.array([[*p[i], z0], [*p[j], z0], [*p[j], z1], [*p[i], z1]])); N.append(np.repeat(n[None], 4, 0)); Q.append([b, b + 1, b + 2, b + 3]); b += 4
        V = np.concatenate(V); N = np.concatenate(N)
        if R is not None: V = V @ R.T; N = N @ R.T
        self._add(V + np.array(off, float), N, Q, T, m)

    def ball(self, c, r, m, seg=16, rings=9, squash=1.0):
        pr = [(max(1e-6, r * math.sin(math.pi * i / rings)), -r * squash * math.cos(math.pi * i / rings)) for i in range(rings + 1)]
        self.smooth_lathe(c, pr, m, seg)

    def smooth_lathe(self, c, prof, m, seg=20, R=None):
        """Lathe with a continuous (rounded) profile."""
        a = 2 * math.pi * np.arange(seg) / seg; ca, sa = np.cos(a), np.sin(a); P = np.array(prof, float); d = np.gradient(P, axis=0)
        nr, nz = d[:, 1], -d[:, 0]; ln = np.hypot(nr, nz); ln[ln == 0] = 1; nr, nz = nr / ln, nz / ln
        V = np.concatenate([np.stack([r * ca, r * sa, np.full(seg, z)], 1) for r, z in P])
        N = np.concatenate([np.stack([r * ca, r * sa, np.full(seg, z)], 1) for r, z in zip(nr, nz)])
        Q = [[k * seg + i, k * seg + (i + 1) % seg, (k + 1) * seg + (i + 1) % seg, (k + 1) * seg + i] for k in range(len(P) - 1) for i in range(seg)]
        if R is not None: M = np.array(R, float)[:3, :3]; V, N = V @ M.T, N @ M.T
        self._add(V + np.array(c, float), N, Q, [], m)

    def done(self, loc=(0, 0, 0), rz=0.0, tint=None, coll=None, link=True, scale=1.0):
        V = np.concatenate(self.v); N = np.concatenate(self.n)
        Q = np.concatenate(self.q) if self.q else np.zeros((0, 4), int); T = np.concatenate(self.t) if self.t else np.zeros((0, 3), int)
        me = bpy.data.meshes.new(self.name)
        nl = Q.size + T.size; np_ = len(Q) + len(T)
        me.vertices.add(len(V)); me.vertices.foreach_set('co', V.astype(np.float32).ravel())
        me.loops.add(nl); me.loops.foreach_set('vertex_index', np.concatenate([Q.ravel(), T.ravel()]).astype(np.int32))
        me.polygons.add(np_)
        me.polygons.foreach_set('loop_start', np.concatenate([np.arange(len(Q)) * 4, Q.size + np.arange(len(T)) * 3]).astype(np.int32))
        for m in self.mats: me.materials.append(m)
        me.polygons.foreach_set('material_index', np.concatenate(self.qm + self.tm).astype(np.int32))
        me.update(calc_edges=True); me.shade_smooth(); me.normals_split_custom_set_from_vertices(N.astype(np.float32))
        o = bpy.data.objects.new(self.name, me)
        if link: put(o, coll)
        o.location = loc; o.rotation_euler = (0, 0, math.radians(rz)); o.scale = (scale,) * 3
        if tint is not None: o.color = (*(lin(tint) if isinstance(tint, int) else tint), 1)
        return o


def coll(name):
    if name not in COL or COL[name].name not in bpy.data.collections:
        c = bpy.data.collections.new(name); bpy.context.scene.collection.children.link(c); COL[name] = c
    return COL[name]


CURRENT = ['city']


def put(o, c=None):
    coll(c or CURRENT[0]).objects.link(o); return o


def inst(src, loc, rz=0.0, s=1.0, c=None, tint=None):
    """Copy sharing the mesh (memory-free instance)."""
    o = src.copy(); put(o, c); o.location = loc; o.rotation_euler = (0, 0, math.radians(rz)); o.scale = (s,) * 3 if not isinstance(s, tuple) else s
    if tint is not None: o.color = (*(lin(tint) if isinstance(tint, int) else tint), 1)
    return o


def model(name, loc, rz=0.0, s=1.0, c=None):
    """Poly Haven model instance."""
    return inst(sets._load(name), loc, rz, s, c)


# ------------------------------------------------------------------ materials
def _val(nt, label, v=0.0):
    n = nt.nodes.get(label)
    if n is None: n = nt.nodes.new('ShaderNodeValue'); n.name = n.label = label; n.outputs[0].default_value = v
    return n.outputs[0]


def switch(label, v):
    """Set every NIGHT / WET node in the file."""
    k = 0
    for m in bpy.data.materials:
        if m.node_tree and label in m.node_tree.nodes: m.node_tree.nodes[label].outputs[0].default_value = v; k += 1
    return k


def _math(nt, op, a, b=None, c=None, clamp=False):
    n = nt.nodes.new('ShaderNodeMath'); n.operation = op; n.use_clamp = clamp
    for i, x in enumerate((a, b, c)):
        if x is None: continue
        if isinstance(x, (int, float)): n.inputs[i].default_value = x
        else: nt.links.new(x, n.inputs[i])
    return n.outputs[0]


def _mix(nt, fac, a, b, mode='MIX'):
    n = nt.nodes.new('ShaderNodeMix'); n.data_type = 'RGBA'; n.blend_type = mode
    for sock, x in ((n.inputs[0], fac), (n.inputs[6], a), (n.inputs[7], b)):
        if isinstance(x, (int, float)): sock.default_value = x
        elif isinstance(x, tuple): sock.default_value = (*x[:3], 1)
        else: nt.links.new(x, sock)
    return n.outputs[2]


def _noise(nt, scale, detail=4.0, rough=0.5, vec=None, dim='3D'):
    n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = detail; n.inputs['Roughness'].default_value = rough
    if vec is not None: nt.links.new(vec, n.inputs['Vector'])
    return n.outputs[0]


def _smooth(nt, x, a, b):
    n = nt.nodes.new('ShaderNodeMapRange'); n.interpolation_type = 'SMOOTHSTEP'; nt.links.new(x, n.inputs[0])
    n.inputs[1].default_value, n.inputs[2].default_value = a, b; return n.outputs[0]


def plain(name, color, rough=0.5, metal=0.0, coat=0.0, bump=0.0, bscale=60.0, vary=0.06, objcol=False, spec=0.5):
    """Painted / plastic / metal surface with a slight value variation and optional grain."""
    if name in bpy.data.materials: return bpy.data.materials[name]
    color = lin(color) if isinstance(color, int) else color
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; p = nt.nodes['Principled BSDF']
    p.inputs['Roughness'].default_value = rough; p.inputs['Metallic'].default_value = metal; p.inputs['Coat Weight'].default_value = coat
    p.inputs['Coat Roughness'].default_value = 0.05; p.inputs['Specular IOR Level'].default_value = spec
    geo = nt.nodes.new('ShaderNodeNewGeometry').outputs['Position']
    base = color
    if objcol: base = nt.nodes.new('ShaderNodeObjectInfo').outputs['Color']
    k = _math(nt, 'MULTIPLY_ADD', _noise(nt, 1.3, 5, 0.6, geo), 2 * vary, 1 - vary)
    cb = nt.nodes.new('ShaderNodeCombineColor'); [nt.links.new(k, cb.inputs[i]) for i in range(3)]
    nt.links.new(_mix(nt, 1.0, base, cb.outputs[0], 'MULTIPLY'), p.inputs['Base Color'])
    if bump:
        b = nt.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value = bump; b.inputs['Distance'].default_value = 0.01
        nt.links.new(_noise(nt, bscale, 3, 0.6, geo), b.inputs['Height']); nt.links.new(b.outputs[0], p.inputs['Normal'])
    m.diffuse_color = (*color, 1); return m


def pbr(name, stem, scale=0.5, tint=None, objcol=False, grey=False, rough=1.0, nrm=1.0, dirt=0.35, dirt_h=0.8, wet=False, gain=1.0, ground=False):
    """Poly Haven set (colour, relief, roughness), box-mapped in object metres.
    grey: keep only the texture's light and dark and take the hue from tint / object colour (one brick set, many paints).
    dirt: broad stains plus splash dirt on the lowest dirt_h metres. wet: road/pavement that darkens, shines and gets
    puddles when WET is on (ground = flat ground, eligible for puddles)."""
    if name in bpy.data.materials: return bpy.data.materials[name]
    tint = lin(tint) if isinstance(tint, int) else tint
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; L = nt.links; p = N['Principled BSDF']
    tc = N.new('ShaderNodeTexCoord').outputs['Object']; mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (scale,) * 3; L.new(tc, mp.inputs[0])
    pos = N.new('ShaderNodeNewGeometry').outputs['Position']

    def img(kind, color=True):
        t = N.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(os.path.join(sets.TEXDIR, f'{stem}_{kind}_1k.jpg'), check_existing=True)
        t.projection = 'BOX'; t.projection_blend = 0.2
        if not color: t.image.colorspace_settings.name = 'Non-Color'
        L.new(mp.outputs[0], t.inputs[0]); return t.outputs['Color']
    c = img('diff')
    if grey:
        # texture value relative to its mean, so tint is really the colour seen
        im = bpy.data.images.load(os.path.join(sets.TEXDIR, f'{stem}_diff_1k.jpg'), check_existing=True); im2 = im.copy(); im2.scale(32, 32)
        a = np.array(im2.pixels[:]).reshape(-1, 4)[:, :3]; bpy.data.images.remove(im2)
        a = np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4); mean = float((a @ [0.2126, 0.7152, 0.0722]).mean())
        bw = N.new('ShaderNodeRGBToBW'); L.new(c, bw.inputs[0]); g = _math(nt, 'MULTIPLY', bw.outputs[0], 1.0 / mean)
        cb = N.new('ShaderNodeCombineColor'); [L.new(g, cb.inputs[i]) for i in range(3)]; c = cb.outputs[0]
    if objcol: c = _mix(nt, 1.0, c, N.new('ShaderNodeObjectInfo').outputs['Color'], 'MULTIPLY')
    if tint: c = _mix(nt, 1.0, c, tuple(tint), 'MULTIPLY')
    if gain != 1.0: c = _mix(nt, 1.0, c, (gain,) * 3, 'MULTIPLY')
    if dirt:
        st = _smooth(nt, _noise(nt, 0.45, 6, 0.65, pos), 0.42, 0.72); d = _math(nt, 'MULTIPLY', st, dirt * 0.6)
        if dirt_h and not ground:
            z = N.new('ShaderNodeSeparateXYZ'); L.new(pos, z.inputs[0])
            lo = _math(nt, 'SUBTRACT', 1.0, _smooth(nt, _math(nt, 'ADD', z.outputs[2], _math(nt, 'MULTIPLY', _noise(nt, 2.0, 4, 0.6, pos), -0.5)), 0.0, dirt_h))
            d = _math(nt, 'MAXIMUM', d, _math(nt, 'MULTIPLY', lo, dirt))
        c = _mix(nt, d, c, _mix(nt, 1.0, c, (0.42, 0.38, 0.34), 'MULTIPLY'))
    r = _math(nt, 'MULTIPLY', img('rough', False), rough)
    nm = N.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value = nrm; L.new(img('nor_gl', False), nm.inputs['Color'])
    if wet:
        W = _val(nt, 'WET')
        pud = _smooth(nt, _noise(nt, 0.22, 3, 0.55, pos), 0.50, 0.56) if ground else None
        c = _mix(nt, _math(nt, 'MULTIPLY', W, 0.75), c, _mix(nt, 1.0, c, (0.42, 0.43, 0.46), 'MULTIPLY'))
        wr = _math(nt, 'MULTIPLY', r, 0.36)
        if pud is not None:
            pw = _math(nt, 'MULTIPLY', pud, W); wr = _math(nt, 'MULTIPLY', wr, _math(nt, 'MULTIPLY_ADD', pud, -0.9, 1.0))
            L.new(_math(nt, 'MULTIPLY', _math(nt, 'SUBTRACT', 1.0, _math(nt, 'MULTIPLY', W, _math(nt, 'MULTIPLY_ADD', pud, 0.65, 0.33))), nrm), nm.inputs['Strength'])
        r = _math(nt, 'ADD', _math(nt, 'MULTIPLY', r, _math(nt, 'SUBTRACT', 1.0, W)), _math(nt, 'MULTIPLY', wr, W))
    L.new(c, p.inputs['Base Color']); L.new(r, p.inputs['Roughness']); L.new(nm.outputs[0], p.inputs['Normal'])
    m.diffuse_color = (*(tint or (0.5, 0.5, 0.5)), 1); return m


def glow(name, color, night, day=0.0, body=None, objcol=False):
    """Lamp glass, lit sign, screen: emission goes from `day` to `night` with the NIGHT switch."""
    if name in bpy.data.materials: return bpy.data.materials[name]
    color = lin(color) if isinstance(color, int) else color
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; p = nt.nodes['Principled BSDF']
    p.inputs['Base Color'].default_value = (*(body or color), 1); p.inputs['Roughness'].default_value = 0.3
    p.inputs['Emission Color'].default_value = (*color, 1)
    if objcol: oc = nt.nodes.new('ShaderNodeObjectInfo').outputs['Color']; nt.links.new(oc, p.inputs['Emission Color']); nt.links.new(oc, p.inputs['Base Color'])
    nt.links.new(_math(nt, 'MULTIPLY_ADD', _val(nt, 'NIGHT'), night - day, day), p.inputs['Emission Strength'])
    m.diffuse_color = (*color, 1); return m


def dim_at_night(m, k):
    """Scale a plain surface's colour from 1 by day to `k` with the NIGHT switch."""
    if m.get('dim'): return
    nt = m.node_tree; i = nt.nodes['Principled BSDF'].inputs['Base Color']; f = _math(nt, 'MULTIPLY_ADD', _val(nt, 'NIGHT'), k - 1, 1); cb = nt.nodes.new('ShaderNodeCombineColor'); [nt.links.new(f, cb.inputs[j]) for j in range(3)]
    nt.links.new(_mix(nt, 1.0, i.links[0].from_socket, cb.outputs[0], 'MULTIPLY'), i); m['dim'] = 1


def pane(name='glass', tint=(0.9, 0.96, 1.0), dark=0.12, cap=1.0):
    """Window glass that light passes straight through (no caustics): reflection by angle over a faint tint, never more than cap (railings seen edge-on would turn into mirrors)."""
    if name in bpy.data.materials: return bpy.data.materials[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; L = nt.links
    tr = N.new('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value = tuple(t * (1 - dark) for t in tint) + (1,)
    gl = N.new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value = 0.03; gl.inputs[0].default_value = (0.95, 0.98, 1, 1)
    lw = N.new('ShaderNodeFresnel'); lw.inputs['IOR'].default_value = 1.45
    mx = N.new('ShaderNodeMixShader'); L.new(_math(nt, 'MINIMUM', _math(nt, 'MULTIPLY_ADD', lw.outputs[0], 0.9, 0.02, clamp=True), cap), mx.inputs[0]); L.new(tr.outputs[0], mx.inputs[1]); L.new(gl.outputs[0], mx.inputs[2])
    L.new(mx.outputs[0], N['Material Output'].inputs[0]); m.diffuse_color = (0.4, 0.6, 0.7, 1); return m


def text(body, loc, size, m, rz=0.0, extrude=0.02, align='CENTER', rx=90.0, c=None, bevel=0.0):
    cu = bpy.data.curves.new('sign_' + body[:12], 'FONT'); cu.body = body; cu.size = size; cu.extrude = extrude; cu.align_x = align; cu.align_y = 'CENTER'
    f = os.path.join(os.path.dirname(sets.TEXDIR), '..', 'fonts', 'InterDisplay-Black.otf'); cu.font = bpy.data.fonts.load(os.path.abspath(f), check_existing=True)
    cu.bevel_depth = bevel; cu.resolution_u = 4; cu.space_character = 1.09
    o = bpy.data.objects.new(cu.name, cu); put(o, c); o.location = loc; o.rotation_euler = (math.radians(rx), 0, math.radians(rz)); cu.materials.append(m); return o


def lamp(kind, name, loc, watts, color, size=0.2, spot=None, aim=None, night_only=True, c=None):
    """Light that belongs to the city. night_only lights are listed so light.py can turn them off by day."""
    l = bpy.data.lights.new(name, kind); l.energy = watts; l.color = lin(color) if isinstance(color, int) else color
    if kind == 'AREA': l.size = size
    else: l.shadow_soft_size = size
    if spot: l.spot_size = math.radians(spot); l.spot_blend = 0.7
    o = bpy.data.objects.new(name, l); put(o, c or 'lights'); o.location = loc
    if aim is not None:
        from mathutils import Vector
        o.rotation_euler = (Vector(aim) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    o['night'] = 1 if night_only else 0; o['w'] = watts
    return o
