# Bix & Brutus from Quaternius Universal Base Characters (CC0) + Universal Animation Library mocap (CC0).
# Garments are grown from the body's own skinned surface (same vertex groups), so they deform with every mocap clip.
import bpy, bmesh, math, os
from mathutils import Vector

ASSETS = os.environ.get('QUAT', '')
UBC = os.path.join(ASSETS, 'universal-base-characters/Universal Base Characters[Standard]')
BODY = os.path.join(UBC, 'Base Characters/Godot - UE/Superhero_Male_FullBody.gltf')
TEX = os.path.join(UBC, 'Base Characters/Textures')
HAIR = os.path.join(UBC, 'Hairstyles/Rigged to Head Bone/glTF (Godot -Unreal)')
UAL = os.path.join(ASSETS, 'universal-animation-library/Universal Animation Library[Standard]/Unreal-Godot/UAL1_Standard.glb')


def mat(name, color, rough=0.6, sss=0.0, bump=0.0, sheen=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; p = nt.nodes['Principled BSDF']
    p.inputs['Base Color'].default_value = (*color, 1); p.inputs['Roughness'].default_value = rough
    if sss: p.inputs['Subsurface Weight'].default_value = sss
    if sheen: p.inputs['Sheen Weight'].default_value = sheen
    if bump:   # fabric: fine noise bump
        n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 900; n.inputs['Detail'].default_value = 4
        b = nt.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value = bump
        nt.links.new(n.outputs['Fac'], b.inputs['Height']); nt.links.new(b.outputs['Normal'], p.inputs['Normal'])
    return m


def import_gltf(path):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    return list(set(bpy.data.objects) - before)


def dominant(obj):
    names = {g.index: g.name for g in obj.vertex_groups}
    out = []
    for v in obj.data.vertices:
        best = max(v.groups, key=lambda g: g.weight, default=None)
        out.append(names[best.group] if best else '')
    return out


def grow(body, name, keep, offset, material, solid=0.0, smooth=0):
    """Duplicate the body, keep vertices where keep(v, bone) is true, push them out along the normal."""
    dom = dominant(body)
    ob = body.copy(); ob.data = body.data.copy(); ob.name = name
    body.users_collection[0].objects.link(ob)
    bm = bmesh.new(); bm.from_mesh(ob.data); bm.verts.ensure_lookup_table()
    kill = [v for v in bm.verts if not keep(v.co, dom[v.index])]
    bmesh.ops.delete(bm, geom=kill, context='VERTS')
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)   # glTF splits verts at UV seams; offsetting would open them
    # straighten the cut edge (vertex-level cuts zigzag along the triangles)
    for _ in range(10):
        bnd = [v for v in bm.verts if v.is_boundary]
        new = {}
        for v in bnd:
            nb = [e.other_vert(v) for e in v.link_edges if e.is_boundary]
            if len(nb) == 2: new[v] = v.co * 0.5 + (nb[0].co + nb[1].co) * 0.25
        for v, c in new.items(): v.co = c
    for _ in range(smooth):
        bmesh.ops.smooth_vert(bm, verts=[v for v in bm.verts if not v.is_boundary], factor=0.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    bm.normal_update()
    for v in bm.verts:
        v.co += v.normal * (offset(v.co) if callable(offset) else offset)
    bm.to_mesh(ob.data); bm.free()
    ob.data.materials.clear(); ob.data.materials.append(material)
    for p in ob.data.polygons: p.use_smooth = True
    if solid:
        s = ob.modifiers.new('solid', 'SOLIDIFY'); s.thickness = solid; s.offset = 1
    return ob


def outfit(body, name, regions, solid=0.006, smooth=3, off_smooth=6, cuts=(), split=None):
    """One continuous garment shell grown from the body. regions = [(keep(co, bone), offset(co) or float, material)].
    Garment pieces share vertices where they meet, so there is never a gap between e.g. shirt and trousers."""
    dom = dominant(body)
    ob = body.copy(); ob.data = body.data.copy(); ob.name = name
    body.users_collection[0].objects.link(ob)
    bm = bmesh.new(); bm.from_mesh(ob.data); bm.verts.ensure_lookup_table()
    reg = {}
    for v in bm.verts:
        for i, (keep, _, _) in enumerate(regions):
            if keep(v.co, dom[v.index]): reg[v] = i; break
    kill = [v for v in bm.verts if v not in reg]
    bmesh.ops.delete(bm, geom=kill, context='VERTS')
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)   # close UV-seam splits so the shell has no slits
    for _ in range(12):   # straighten vertex-level cut edges (necklines, cuffs zigzag along the triangles)
        new = {}
        for v in bm.verts:
            if not v.is_boundary: continue
            nb = [e.other_vert(v) for e in v.link_edges if e.is_boundary]
            if len(nb) == 2: new[v] = v.co * 0.5 + (nb[0].co + nb[1].co) * 0.25
        for v, c in new.items(): v.co = c
    # clean straight edges: bisect along planes and drop the far side (new verts inherit a neighbour's region)
    def bisect(co, no):
        geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
        bmesh.ops.bisect_plane(bm, geom=geom, plane_co=co, plane_no=no)
        for v in bm.verts:
            if v not in reg:
                nb = [e.other_vert(v) for e in v.link_edges if e.other_vert(v) in reg]
                reg[v] = reg[nb[0]] if nb else 0
    for co, no in cuts:
        bisect(co, no)
        far = [v for v in bm.verts if (v.co - Vector(co)).dot(Vector(no)) > 1e-5]
        bmesh.ops.delete(bm, geom=far, context='VERTS')
    if split: bisect((0, 0, split[0]), (0, 0, 1))
    bm.verts.ensure_lookup_table()
    off = {v: (regions[reg[v]][1](v.co) if callable(regions[reg[v]][1]) else regions[reg[v]][1]) for v in bm.verts}
    for _ in range(off_smooth):   # blend offsets across region borders so the shell never tears
        off = {v: 0.5 * off[v] + 0.5 * sum(off[e.other_vert(v)] for e in v.link_edges) / max(1, len(v.link_edges)) for v in bm.verts}
    for f in bm.faces:
        rs = [reg[v] for v in f.verts]; f.material_index = max(set(rs), key=rs.count); f.smooth = True
        if split and abs(f.calc_center_median().x) < split[3]:
            f.material_index = split[1] if f.calc_center_median().z > split[0] else split[2]
    for _ in range(smooth):
        bmesh.ops.smooth_vert(bm, verts=[v for v in bm.verts if not v.is_boundary], factor=0.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    bm.normal_update()
    for v in bm.verts: v.co += v.normal * off[v]
    ob.data.materials.clear()
    for _, _, m in regions: ob.data.materials.append(m)
    bm.to_mesh(ob.data); bm.free()
    if solid:
        sm = ob.modifiers.new('solid', 'SOLIDIFY'); sm.thickness = solid; sm.offset = 1; sm.use_rim = True
    return ob


def boundary_loops(ob):
    """Boundary loops of a mesh as ordered vertex-index lists."""
    me = ob.data; nb = {}
    ec = {}
    for pg in me.polygons:
        for k in pg.edge_keys: ec[k] = ec.get(k, 0) + 1
    for (a, b), c in ec.items():
        if c == 1: nb.setdefault(a, []).append(b); nb.setdefault(b, []).append(a)
    seen, loops = set(), []
    for s0 in nb:
        if s0 in seen or len(nb[s0]) != 2: continue
        loop = [s0]; seen.add(s0); prev, cur = None, s0
        while True:
            nxt = [n for n in nb[cur] if n != prev and len(nb.get(n, [])) == 2]
            if not nxt or nxt[0] == s0: break
            prev, cur = cur, nxt[0]
            if cur in seen: break
            loop.append(cur); seen.add(cur)
        if len(loop) > 8: loops.append(loop)
    return loops


def edge_tube(ob, arm, loop, radius, material, push=0.003, name='tube', smooth=6, squash=1.0):
    """A soft rolled edge (rib collar / cuff) following a boundary loop of a garment shell, skinned like the shell."""
    me = ob.data; P = [me.vertices[i].co.copy() for i in loop]; Nn = [me.vertices[i].normal.copy() for i in loop]
    n = len(P)
    for _ in range(smooth):   # take the zigzag out of the loop
        P = [P[k] * 0.5 + (P[k - 1] + P[(k + 1) % n]) * 0.25 for k in range(n)]
    gnames = {g.index: g.name for g in ob.vertex_groups}
    M = 10; verts, faces, wts = [], [], []
    for k in range(n):
        t = (P[(k + 1) % n] - P[k - 1]).normalized(); nr = (Nn[k] - t * Nn[k].dot(t)).normalized(); bn = t.cross(nr)
        c = P[k] + nr * push
        for j in range(M):
            a = 2 * math.pi * j / M
            verts.append(tuple(c + (nr * math.cos(a) * squash + bn * math.sin(a)) * radius))
            wts.append([(gnames[g.group], g.weight) for g in me.vertices[loop[k]].groups])
    for k in range(n):
        for j in range(M):
            a0 = k * M + j; a1 = k * M + (j + 1) % M; b0 = ((k + 1) % n) * M + j; b1 = ((k + 1) % n) * M + (j + 1) % M
            faces.append((a0, a1, b1, b0))
    tm = bpy.data.meshes.new(name); tm.from_pydata(verts, [], faces); tm.validate()
    for pg in tm.polygons: pg.use_smooth = True
    to = bpy.data.objects.new(name, tm); ob.users_collection[0].objects.link(to); tm.materials.append(material)
    groups = {}
    for vi, wl in enumerate(wts):
        for g, w in wl:
            if g not in groups: groups[g] = to.vertex_groups.new(name=g)
            groups[g].add([vi], w, 'REPLACE')
    mw = ob.matrix_world.copy(); to.parent = arm; to.matrix_world = mw
    to.modifiers.new('arm', 'ARMATURE').object = arm
    return to, P


def cord(arm, start, length, radius, material, bone, tip_mat=None, name='cord', sway=0.0, surface=None, lift=0.006):
    """A hanging drawstring: thin tube from start straight down (slight forward curve), rigid on one bone, with an aglet."""
    pts = [Vector(start) + Vector((sway * (k / 8) ** 2, -0.012 * math.sin(math.pi * k / 8), -length * k / 8)) for k in range(9)]
    if surface:   # lie on the garment: snap each point to the closest surface point, a little outside it
        from mathutils.bvhtree import BVHTree
        sm = surface.data   # base shell (no solidify): its normals point outward; the solidify adds its thickness outside
        tree = BVHTree.FromPolygons([v.co for v in sm.vertices], [tuple(pg.vertices) for pg in sm.polygons])
        thick = next((m.thickness for m in surface.modifiers if m.type == 'SOLIDIFY'), 0.0)
        out = []
        for pnt in pts:
            hit, nrm, _, _ = tree.find_nearest(pnt)
            out.append(hit + nrm * (thick + lift + radius) if hit is not None else pnt)
        pts = out
    M = 8; verts, faces = [], []
    for k, c in enumerate(pts):
        for j in range(M):
            a = 2 * math.pi * j / M; verts.append((c.x + radius * math.cos(a), c.y + radius * math.sin(a), c.z))
    for k in range(len(pts) - 1):
        for j in range(M):
            faces.append((k * M + j, k * M + (j + 1) % M, (k + 1) * M + (j + 1) % M, (k + 1) * M + j))
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.validate()
    for pg in me.polygons: pg.use_smooth = True
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); me.materials.append(material)
    if surface:   # skin like the garment underneath (nearest garment vertex), so it moves with the cloth
        from mathutils.kdtree import KDTree
        sm = surface.data; kd = KDTree(len(sm.vertices))
        for v in sm.vertices: kd.insert(v.co, v.index)
        kd.balance(); gn = {g.index: g.name for g in surface.vertex_groups}; groups = {}
        for vi, v in enumerate(me.vertices):
            _, idx, _ = kd.find(v.co)
            for g in sm.vertices[idx].groups:
                nm = gn[g.group]
                if nm not in groups: groups[nm] = o.vertex_groups.new(name=nm)
                groups[nm].add([vi], g.weight, 'REPLACE')
    else:
        g = o.vertex_groups.new(name=bone); g.add(list(range(len(verts))), 1.0, 'REPLACE')
    o.parent = arm; o.modifiers.new('arm', 'ARMATURE').object = arm
    if tip_mat:
        e = pts[-1]
        bpy.ops.mesh.primitive_cylinder_add(radius=radius * 1.3, depth=0.018, location=(e.x, e.y, e.z - 0.009), vertices=10)
        t = bpy.context.object; t.data.materials.append(tip_mat)
        gt = t.vertex_groups.new(name=bone); gt.add(list(range(len(t.data.vertices))), 1.0, 'REPLACE')
        mw = t.matrix_world.copy(); t.parent = arm; t.matrix_world = mw; t.modifiers.new('arm', 'ARMATURE').object = arm
    return o


class NodeMath:
    """Tiny expression builder over shader math nodes: values are floats or sockets."""
    def __init__(self, nt): self.nt = nt
    def op(self, kind, a, b=None, c=None):
        n = self.nt.nodes.new('ShaderNodeMath'); n.operation = kind
        for k, v in enumerate((a, b, c)):
            if v is None: continue
            if isinstance(v, (int, float)): n.inputs[k].default_value = v
            else: self.nt.links.new(v, n.inputs[k])
        return n.outputs[0]
    def add(self, a, b): return self.op('ADD', a, b)
    def sub(self, a, b): return self.op('SUBTRACT', a, b)
    def mul(self, a, b): return self.op('MULTIPLY', a, b)
    def div(self, a, b): return self.op('DIVIDE', a, b)
    def mn(self, a, b): return self.op('MINIMUM', a, b)
    def mx(self, a, b): return self.op('MAXIMUM', a, b)
    def abs(self, a): return self.op('ABSOLUTE', a)
    def sqrt(self, a): return self.op('SQRT', a)
    def sign(self, a): return self.op('SIGN', a)
    def smoothstep(self, lo, hi, v):
        r = self.nt.nodes.new('ShaderNodeMapRange'); r.interpolation_type = 'SMOOTHSTEP'
        r.inputs['From Min'].default_value = lo; r.inputs['From Max'].default_value = hi; self.nt.links.new(v, r.inputs['Value'])
        return r.outputs['Result']


def tank_sdf_nodes(E, x, y, z):
    """tank_sdf, evaluated per shading point on the rest-pose position (clean curved edges at any mesh density).
    Armholes are elliptic cylinders along Y around the shoulder joint, so their edge crosses the torso side transversally."""
    ax = E.abs(x)
    d_waist = E.sub(z, 0.95)
    ex = E.div(E.sub(ax, 0.205), 0.1); ez = E.div(E.sub(z, 1.40), 0.24)
    d_arm = E.mul(E.sub(E.sqrt(E.add(E.mul(ex, ex), E.mul(ez, ez))), 1.0), 0.1)
    d_side = E.sub(0.212, ax)
    nz = E.add(E.add(1.465, E.mul(E.sign(y), 0.025)), E.mul(E.mul(ax, ax), 4.0))
    d_neck = E.mx(E.sub(nz, z), E.sub(ax, 0.066))
    d_top = E.sub(1.6, z)
    return E.mn(E.mn(E.mn(d_waist, d_arm), E.mn(d_side, d_neck)), d_top)


def paint_garment(body, name, sdf, color, rough=0.75, hem=0.009, hem_dark=0.72, edge=0.0025, smooth=12, sheen=0.12, sdf_nodes=None):
    """Skin-tight garment painted on the body: sdf(co) > 0 inside (metres, rest pose). Stored per vertex as an attribute,
    so it deforms with the mesh; the shader thresholds it into a clean edge with a darker hem and a raised-edge bump."""
    me = body.data
    at = me.attributes.new(name, 'FLOAT', 'POINT')
    val = [sdf(v.co) for v in me.vertices]
    # smooth the field over the surface (the sculpt's bumps make raw iso-lines wobble); UV-seam duplicates stay in sync
    nb = [[] for _ in me.vertices]
    for e in me.edges:
        i, j = e.vertices; nb[i].append(j); nb[j].append(i)
    twins = {}
    for v in me.vertices: twins.setdefault(tuple(round(c, 5) for c in v.co), []).append(v.index)
    groups = [g for g in twins.values() if len(g) > 1]
    for _ in range(smooth):
        val = [0.5 * val[i] + 0.5 * sum(val[j] for j in nb[i]) / len(nb[i]) if nb[i] else val[i] for i in range(len(val))]
        for g in groups:
            m_ = sum(val[i] for i in g) / len(g)
            for i in g: val[i] = m_
    for i, x in enumerate(val): at.data[i].value = x
    if sdf_nodes and 'rest_co' not in me.attributes:
        rc = me.attributes.new('rest_co', 'FLOAT_VECTOR', 'POINT')
        for i, v in enumerate(me.vertices): rc.data[i].vector = v.co
    for m in me.materials:
        nt = m.node_tree; N = nt.nodes; L = nt.links; p = N.get('Principled BSDF')
        if not p: continue
        if sdf_nodes:
            ra = N.new('ShaderNodeAttribute'); ra.attribute_name = 'rest_co'; sp = N.new('ShaderNodeSeparateXYZ')
            L.new(ra.outputs['Vector'], sp.inputs[0]); field = sdf_nodes(NodeMath(nt), sp.outputs['X'], sp.outputs['Y'], sp.outputs['Z'])
        else:
            a = N.new('ShaderNodeAttribute'); a.attribute_name = name; field = a.outputs['Fac']
        def ramp(lo, hi):
            r = N.new('ShaderNodeMapRange'); r.inputs['From Min'].default_value = lo; r.inputs['From Max'].default_value = hi
            r.interpolation_type = 'SMOOTHSTEP'; L.new(field, r.inputs['Value']); return r
        mask = ramp(-edge * 0.4, edge * 0.4); inner = ramp(hem, hem + 0.003)
        def mixnode(dtype):
            mx = N.new('ShaderNodeMix'); mx.data_type = dtype; t = 'VALUE' if dtype == 'FLOAT' else 'RGBA'
            pick = lambda socks, nm: next(k for k in socks if k.name == nm and k.type == t)
            return mx, pick(mx.inputs, 'A'), pick(mx.inputs, 'B'), pick(mx.outputs, 'Result')
        hemcol, hA, hB, hR = mixnode('RGBA')
        hA.default_value = (*(c * hem_dark for c in color), 1); hB.default_value = (*color, 1)
        L.new(inner.outputs['Result'], hemcol.inputs['Factor'])
        def mixin(sock, val_sock=None, val=None, dtype='FLOAT'):
            src = sock.links[0].from_socket if sock.is_linked else None
            mx, A, B, R = mixnode(dtype)
            if src: L.new(src, A)
            else: A.default_value = sock.default_value
            if val_sock: L.new(val_sock, B)
            else: B.default_value = val
            L.new(mask.outputs['Result'], mx.inputs['Factor']); L.new(R, sock)
        mixin(p.inputs['Base Color'], val_sock=hR, dtype='RGBA')
        mixin(p.inputs['Roughness'], val=rough)
        mixin(p.inputs['Subsurface Weight'], val=0.0)
        mixin(p.inputs['Sheen Weight'], val=sheen)
        # raised edge + fine knit, as bump on top of the skin normal map
        bump = N.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = 0.35; bump.inputs['Distance'].default_value = 0.004
        knit = N.new('ShaderNodeTexNoise'); knit.inputs['Scale'].default_value = 900; knit.inputs['Detail'].default_value = 3
        h = N.new('ShaderNodeMath'); h.operation = 'MULTIPLY_ADD'
        L.new(knit.outputs['Fac'], h.inputs[0]); h.inputs[1].default_value = 0.15; L.new(mask.outputs['Result'], h.inputs[2])
        L.new(h.outputs[0], bump.inputs['Height'])
        if p.inputs['Normal'].is_linked:   # under the fabric the skin normal map (navel, nipples, pores) fades to the plain surface normal
            geo = N.new('ShaderNodeNewGeometry'); mf = N.new('ShaderNodeMath'); mf.operation = 'MULTIPLY'
            L.new(mask.outputs['Result'], mf.inputs[0]); mf.inputs[1].default_value = 1.0
            mn = N.new('ShaderNodeMix'); mn.data_type = 'VECTOR'
            L.new(mf.outputs[0], mn.inputs['Factor']); L.new(p.inputs['Normal'].links[0].from_socket, mn.inputs[4]); L.new(geo.outputs['Normal'], mn.inputs[5])
            L.new(mn.outputs[1], bump.inputs['Normal'])
        L.new(bump.outputs['Normal'], p.inputs['Normal'])


def smoothstep(a, b, x):
    t = min(1.0, max(0.0, (x - a) / (b - a))); return t * t * (3 - 2 * t)


def tank_sdf(co):
    """Athletic tank top on the rest-pose body: waist hem, armholes that narrow into straps, scoop neck front and back."""
    x, y, z = abs(co.x), co.y, co.z
    d_waist = z - 0.95
    aw = 0.2 - 0.055 * smoothstep(1.2, 1.44, z)                 # armhole: torso width narrowing to the strap
    d_arm = aw - x
    nz = (1.44 if y < 0 else 1.49) + 4.0 * x * x                 # scoop neckline (a bit deeper in front)
    d_neck = max(nz - z, x - 0.066)
    d_top = 1.58 - z
    return min(d_waist, d_arm, d_neck, d_top)


def face_keys(body, eyes, extras=()):
    """Procedural face shape keys on the sculpted head: 'jaw' (mouth open, for lip sync), 'blink', 'smile', 'brow_up'.
    Measured on this mesh: mouth line z=1.624, chin z=1.58, nose tip z=1.655 (rest pose, metres)."""
    MOUTH, HINGE = 1.624, Vector((0, 0.012, 1.648))
    ev = [eyes.matrix_world @ v.co for v in eyes.data.vertices]
    L = [v for v in ev if v.x > 0]; R = [v for v in ev if v.x < 0]
    centers = [sum(L, Vector()) / len(L), sum(R, Vector()) / len(R)]
    er = max((v - centers[0]).length for v in L)

    # Which side of the mouth each vertex belongs to: geodesic (Dijkstra) distance from a chin seed vs a nose seed,
    # inside the mouth region. The sculpt has separate upper/lower lip edges, so this splits the lips cleanly.
    import heapq
    me = body.data
    reg = [i for i, v in enumerate(me.vertices) if abs(v.co.x) < 0.065 and 1.565 < v.co.z < 1.67 and v.co.y < 0.0]
    rs = set(reg); adj = {i: [] for i in reg}
    for e in me.edges:
        a_, b_ = e.vertices
        if a_ in rs and b_ in rs:
            l = (me.vertices[a_].co - me.vertices[b_].co).length; adj[a_].append((b_, l)); adj[b_].append((a_, l))
    def dij(seed):
        s0 = min(reg, key=lambda i: (me.vertices[i].co - Vector(seed)).length)
        dist = {s0: 0.0}; h = [(0.0, s0)]
        while h:
            d, u = heapq.heappop(h)
            if d > dist.get(u, 9): continue
            for w_, l in adj[u]:
                nd = d + l
                if nd < dist.get(w_, 9): dist[w_] = nd; heapq.heappush(h, (nd, w_))
        return dist
    dc, dn = dij((0, -0.085, 1.595)), dij((0, -0.1, 1.645))
    lower = {i for i in reg if dc.get(i, 9) < dn.get(i, 9)}

    def jaw(co, amt=1.0, idx=None):
        if co.y > 0.03 or co.z < 1.5 or co.z > 1.66: return None
        if idx is not None and idx in rs:
            if idx not in lower: return None
        elif co.z > 1.618: return None
        w = min(1.0, max(0.0, (co.z - 1.5) / 0.05)) * min(1.0, max(0.0, (0.03 - co.y) / 0.04))
        ang = math.radians(14) * w * amt
        d = co - HINGE
        return HINGE + Vector((d.x, d.y * math.cos(ang) - d.z * math.sin(ang), d.y * math.sin(ang) + d.z * math.cos(ang)))

    def blink(co):
        # upper-lid vertices sit in front of the eyeball, ~0.7-1.0 er from its centre: swing each down to the lash line
        for c in centers:
            d = co - c
            if d.length < er * 1.25 and d.z > -er * 0.05 and -d.y > er * 0.2:
                w = 1.0 if d.length < er * 1.05 else max(0.0, 1 - (d.length - er * 1.05) / (er * 0.2))
                th = math.atan2(d.z, -d.y); r = math.hypot(d.z, d.y)
                th2 = th - (th - (-0.12)) * w
                return c + Vector((d.x, -r * math.cos(th2), r * math.sin(th2)))
        return None

    def smile(co):
        if not (1.6 < co.z < 1.66 and co.y < -0.04): return None
        for sx in (1, -1):
            c = Vector((0.026 * sx, -0.08, 1.624)); d = (co - c).length
            if d < 0.03:
                w = (1 - d / 0.03) ** 2
                return co + Vector((0.009 * sx, 0.004, 0.011)) * w
        return None

    def brow(co):
        for c in centers:
            d = co - (c + Vector((0, -0.005, er * 1.8)))
            if d.length < er * 2.2 and co.y < c.y + 0.01:
                return co + Vector((0, 0, 0.007)) * (1 - d.length / (er * 2.2)) ** 1.5
        return None

    mouth = mat('mouth', (0.05, 0.008, 0.01), rough=0.6)
    body.data.materials.append(mouth); mi = len(body.data.materials) - 1
    for f in body.data.polygons:   # the mouth cavity behind the lips
        c = f.center
        if -0.0735 < c.y < 0.0 and abs(c.x) < 0.032 and 1.598 < c.z < 1.64 and f.normal.y > -0.5:
            f.material_index = mi
    teeth = bpy.data.meshes.new('teeth'); vs, fs = [], []
    for i in range(13):
        t = (i / 12 - 0.5) * 2; x = t * 0.02; y = -0.0785 + 0.012 * t * t
        vs += [(x, y, 1.6172), (x, y, 1.6236)]
        if i: fs.append((2 * i - 2, 2 * i, 2 * i + 1, 2 * i - 1))
    teeth.from_pydata(vs, [], fs); to = bpy.data.objects.new('teeth', teeth); body.users_collection[0].objects.link(to)
    to.data.materials.append(mat('teeth', (0.9, 0.88, 0.82), rough=0.35))
    vg = to.vertex_groups.new(name='Head'); vg.add(list(range(len(vs))), 1.0, 'REPLACE')
    to.parent = body.parent; to.modifiers.new('arm', 'ARMATURE').object = body.parent
    for ob in (body,) + tuple(extras):
        if not ob.data.shape_keys: ob.shape_key_add(name='Basis')
        mw = ob.matrix_world; inv = mw.inverted()
        for name, fn in (('jaw', jaw), ('blink', blink), ('smile', smile), ('brow_up', brow)):
            k = ob.shape_key_add(name=name, from_mix=False)
            k.value = 0.0          # new keys default to 1.0 here; start neutral
            for i, v in enumerate(ob.data.vertices):
                r = fn(mw @ v.co, idx=i) if (fn is jaw and ob is body) else fn(mw @ v.co)
                if r is not None: k.data[i].co = inv @ r
    return centers


def fill_dimple(body, near, radius, iters=12):
    """Smooth away a dimple (e.g. the navel) around the deepest front vertex near `near`."""
    me = body.data; c = Vector(near)
    cand = [v for v in me.vertices if (v.co - c).length < radius * 3 and abs(v.co.x) < 0.025 and v.co.y < 0]
    if not cand: return
    deep = max(cand, key=lambda v: v.co.y)          # the navel is the most inward (+Y) point of the belly front
    ring_ = [v.co.y for v in me.vertices if radius < (v.co - deep.co).length < radius * 1.5 and v.co.y < 0]
    if not ring_: return
    flat = sum(ring_) / len(ring_)
    for v in me.vertices:
        d = (v.co - deep.co).length
        if d < radius and v.co.y > flat:      # inside the pit: lift it to the surrounding surface
            v.co.y = flat + (v.co.y - flat) * (d / radius) ** 2
    # the imported custom normals still point into the old pit, and the centre seam is split: there, give every corner the
    # area-weighted normal of all faces meeting at its position (seam copies included), blended out over 2x radius
    if me.has_custom_normals:
        from collections import defaultdict
        key = lambda co: (round(co.x, 4), round(co.y, 4), round(co.z, 4))
        acc = defaultdict(lambda: Vector((0, 0, 0)))
        for pg in me.polygons:
            if (pg.center - deep.co).length < radius * 2.5:
                for vi in pg.vertices: acc[key(me.vertices[vi].co)] += pg.normal * pg.area
        ln = [Vector(c.vector) for c in me.corner_normals]
        for lp in me.loops:
            co = me.vertices[lp.vertex_index].co; d = (co - deep.co).length
            if d < radius * 2.0 and acc[key(co)].length > 0:
                w = smoothstep(radius * 2.0, radius * 1.2, d); ln[lp.index] = ln[lp.index].lerp(acc[key(co)].normalized(), w).normalized()
        me.normals_split_custom_set(ln)


def bulge(body, center, radius, amount, axis=(0, -1, 0), front_only=True):
    c = Vector(center); ax = Vector(axis)
    for v in body.data.vertices:
        d = (v.co - c); d.y *= 0.6
        w = math.exp(-(d.length ** 2) / (radius ** 2))
        if front_only and v.co.y > c.y + 0.12: w = 0
        v.co += ax * amount * w


def attach(objs, arm, material=None):
    """Re-target an imported rigged accessory (hair, brows) to our armature."""
    junk = [o for o in objs if o.name.startswith('Icosphere')]          # the asset files carry a 2 m placeholder sphere
    meshes = [o for o in objs if o.type == 'MESH' and o not in junk]
    for o in objs:
        if o.type == 'ARMATURE' or o in junk: bpy.data.objects.remove(o, do_unlink=True)
    for m in meshes:
        mw = m.matrix_world.copy(); m.parent = arm; m.matrix_world = mw
        md = next((x for x in m.modifiers if x.type == 'ARMATURE'), None) or m.modifiers.new('arm', 'ARMATURE')
        md.object = arm
        if material:
            m.data.materials.clear(); m.data.materials.append(material)
    return meshes


def bone_prop(obj, part, bone):
    return bone


def build(who, x=0.0):
    objs = import_gltf(BODY)
    junk = [o for o in objs if o.name.startswith('Icosphere')]
    objs = [o for o in objs if o not in junk]
    for o in junk: bpy.data.objects.remove(o, do_unlink=True)
    arm = next(o for o in objs if o.type == 'ARMATURE'); arm.name = who
    arm.rotation_mode = 'XYZ'   # glTF import leaves QUATERNION, which makes rotation_euler (turns, facing) a silent no-op
    body = next(o for o in objs if o.type == 'MESH' and o.name.startswith('SuperHero'))
    brows = next(o for o in objs if o.name.startswith('Eyebrows'))
    eyes = next(o for o in objs if o.name.startswith('Eyes'))
    body.name = who + '_body'
    # weld the UV-seam duplicates (same position, same weights): left open, the render subdivision pulls them apart into cracks
    import bmesh
    bm = bmesh.new(); bm.from_mesh(body.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bm.to_mesh(body.data); bm.free()
    skin = body.data.materials[0]
    # skin: lighter texture for Bix, subsurface for both
    p = skin.node_tree.nodes.get('Principled BSDF')
    if p:
        p.inputs['Subsurface Weight'].default_value = 0.12
        p.inputs['Subsurface Radius'].default_value = (0.9, 0.35, 0.2)
        if who == 'bix':
            for n in skin.node_tree.nodes:
                if n.type == 'TEX_IMAGE' and 'Dark' in (n.image.name if n.image else ''):
                    n.image = bpy.data.images.load(os.path.join(TEX, 'T_Superhero_Male_Ligh.png'))
    hair_col = (0.05, 0.025, 0.015) if who == 'brutus' else (0.09, 0.045, 0.02)
    hm = mat(who + '_hair', hair_col, rough=0.72)
    brows.data.materials.clear(); brows.data.materials.append(hm)

    if who == 'brutus':
        # wider jaw
        for v in body.data.vertices:
            if 1.52 < v.co.z < 1.65 and v.co.y < 0.02 and abs(v.co.x) < 0.09:
                v.co.x *= 1.0 + 0.16 * (1 - (v.co.z - 1.52) / 0.13)
        fill_dimple(body, (0.0, -0.1, 1.03), 0.03)
        red = mat('tank', (0.62, 0.03, 0.04), rough=0.75, bump=0.15, sheen=0.4)
        grey = mat('shorts', (0.06, 0.07, 0.09), rough=0.7, bump=0.1, sheen=0.3)
        white = mat('band', (0.92, 0.92, 0.9), rough=0.8, bump=0.2)
        shoe = mat('shoe', (0.05, 0.05, 0.06), rough=0.45)
        torso = lambda co, b: b in ('spine_01', 'spine_02', 'spine_03') or (b == 'pelvis' and co.z > 0.97)
        tank = lambda co, b: (torso(co, b) and abs(co.x) < 0.19 and co.z < 1.5 and not (co.z > 1.39 and abs(co.x) < 0.075 and co.y < 0.0)) \
            or (b in ('spine_03', 'clavicle_l', 'clavicle_r', 'neck_01') and 0.05 < abs(co.x) < 0.12 and co.z < 1.6)
        shorts = lambda co, b: (b in ('pelvis', 'spine_01') and co.z < 1.03) or (b.startswith('thigh') and co.z > 0.5)
        shorts_ob = outfit(body, 'brutus_shorts', [(shorts, lambda co: 0.012 + max(0, 0.78 - co.z) * 0.14 + 0.012 * smoothstep(0.91, 1.01, co.z), grey)], solid=0.004, smooth=2,
               cuts=[((0, 0, 0.6), (0, 0, -1))])
        paint_garment(body, 'tank', tank_sdf, (0.62, 0.03, 0.04), smooth=0, hem=0.007, hem_dark=0.6, edge=0.0015, sdf_nodes=tank_sdf_nodes)
        sl = boundary_loops(shorts_ob)
        edge_tube(shorts_ob, arm, max(sl, key=lambda l: sum(shorts_ob.data.vertices[i].co.z for i in l)), 0.016, grey, name='waistband', squash=0.6, push=0.009)
        for sd_ in 'lr':
            make_sneaker(arm, body, sd_, shoe, white, red, white, margin=0.016)
        # headband + wristbands as rigid rings on bones
        band(arm, body, 1.745, 'Head', 0.011, white, pad=0.006, xmax=0.2, sq=1.6)
        terry = mat('terry', (0.92, 0.92, 0.9), rough=0.95, bump=0.8, sheen=0.7)
        for s in 'lr':
            sweatband(arm, body, s, terry)
        attach(import_gltf(os.path.join(HAIR, 'Hair_Buzzed.gltf')), arm, hm)
        attach(import_gltf(os.path.join(HAIR, 'Hair_Beard.gltf')), arm, hm)
    else:
        # soft belly + softer chest, then hoodie/jeans grown from it
        bulge(body, (0, -0.10, 1.04), 0.19, 0.12)
        bulge(body, (0, -0.08, 1.24), 0.14, 0.03)
        yel = mat('hoodie', (0.95, 0.55, 0.05), rough=0.85, bump=0.25, sheen=0.6)
        jean = mat('jeans', (0.12, 0.2, 0.45), rough=0.8, bump=0.35)
        shoe = mat('sneaker', (0.1, 0.3, 0.85), rough=0.5)
        hood = lambda co, b: ((b in ('spine_01', 'spine_02', 'spine_03', 'neck_01') and co.z < 1.53) or b.startswith(('clavicle', 'upperarm', 'lowerarm'))
                              or (b in ('pelvis', 'thigh_l', 'thigh_r') and co.z > 0.93)) and not b.startswith('hand')
        jeans = lambda co, b: b in ('pelvis', 'spine_01') or b.startswith('thigh') or (b.startswith('calf') and co.z > 0.06)
        clothes = outfit(body, 'bix_clothes', [(hood, lambda co: 0.026 + 0.03 * min(1.0, max(0.0, (1.12 - co.z) / 0.2)) ** 2, yel), (jeans, lambda co: 0.014 + max(0.0, 0.5 - co.z) * 0.04, jean)], solid=0.006, smooth=6,
               cuts=[((0, 0, 0.1), (0, 0, -1)), ((0.665, 0, 0), (1, 0, 0)), ((-0.665, 0, 0), (-1, 0, 0))], split=(0.93, 0, 1, 0.3))
        band(arm, body, 0.935, 'pelvis', 0.011, mat('rib', (0.85, 0.45, 0.03), rough=0.9, bump=0.4), pad=0.04, sq=2.0)
        sole_ = mat('sole', (0.92, 0.9, 0.84), rough=0.6)
        for sd_ in 'lr':
            make_sneaker(arm, body, sd_, mat('canvas', (0.85, 0.83, 0.78), rough=0.85, bump=0.3), sole_, shoe, mat('lace', (0.95, 0.95, 0.95), rough=0.8), margin=0.014, collar=0.13)
        ring(arm, 'neck_01', (0, 0.035, -0.02), 0.085, 0.034, yel, scale=(1.35, 1.1, 0.8), keep=lambda co: co.y > -0.005, tilt=0.35)   # hood lying on the back   # hood roll
        # rib collar along the neckline and rib cuffs at the sleeve ends (tubes that follow the shell's cut edges)
        rib = mat('rib_hood', (0.88, 0.48, 0.03), rough=0.9, bump=0.5)
        loops = boundary_loops(clothes); vz = lambda l: sum(clothes.data.vertices[i].co.z for i in l) / len(l)
        vx = lambda l: sum(clothes.data.vertices[i].co.x for i in l) / len(l)
        neck = max(loops, key=vz); _, cp = edge_tube(clothes, arm, neck, 0.011, rib, name='collar')
        for l in loops:
            if abs(vx(l)) > 0.6: edge_tube(clothes, arm, l, 0.012, rib, name='cuff')
        front = sorted(cp, key=lambda c: c.y)[:12]
        for sx in (1, -1):   # drawstrings hang from the two front corners of the collar
            c = min(front, key=lambda c: abs(c.x - 0.035 * sx))
            cord(arm, (c.x, c.y - 0.008, c.z - 0.004), 0.2, 0.0035, mat('string', (0.95, 0.93, 0.88), rough=0.8), 'spine_03',
                 tip_mat=mat('aglet', (0.75, 0.75, 0.78), rough=0.3), name='drawstring', sway=0.01 * sx, surface=clothes, lift=0.003)
        attach(import_gltf(os.path.join(HAIR, 'Hair_SimpleParted.gltf')), arm, hm)
    beard = [o for o in arm.children if o.type == 'MESH' and o.data.materials and o.data.materials[0] == hm and o != brows and 'Beard' in ''.join(m.name for m in [o.data] ) or (o.type == 'MESH' and 'Beard' in o.name)]
    face_keys(body, eyes, extras=tuple(beard))
    arm['face'] = [body.name] + [b.name for b in beard] + [brows.name]
    for o in arm.children:
        if o.type == 'MESH' and o.name.startswith(('Hair', 'Eyebrows')) and o != brows:
            o.data.materials.clear(); o.data.materials.append(hm)
    sd = body.modifiers.new('subd', 'SUBSURF'); sd.levels = 0; sd.render_levels = 1
    arm.location.x = x; arm.scale = (SIZE[who],) * 3
    return arm


def make_sneaker(arm, body, side, upper, sole, accent, lace, margin=0.014, collar=0.115, toe_up=0.012):
    """A real sneaker lofted around the body's foot (rest pose), skinned to foot_<side> / ball_<side>.
    Sections follow the measured foot outline (heel -> toe); rounded-box cross-sections; a thicker white sole,
    a side accent stripe and lace bars on top. The body's toes stay hidden inside."""
    dom = dominant(body); fb, bb = 'foot_' + side, 'ball_' + side
    pts = [v.co.copy() for v, d in zip(body.data.vertices, dom) if d in (fb, bb) or (d == 'calf_' + side and v.co.z < collar)]
    ys = [p.y for p in pts]; y_heel, y_toe = max(ys) + margin, min(ys) - margin
    S, N = 26, 28; secs = []
    for k in range(S + 1):
        t = k / S; y = y_heel + (y_toe - y_heel) * t; win = [p for p in pts if abs(p.y - y) < 0.025] or pts
        cx = sum(p.x for p in win) / len(win); a = max(abs(p.x - cx) for p in win) + margin
        h = min(collar, max(p.z for p in win) + margin * 0.8)
        end = min(t, 1 - t) / 0.12                       # round heel and toe
        r = math.sqrt(max(0.0, min(1.0, end))) if end < 1 else 1.0
        secs.append((y, cx, max(0.012, a * (0.35 + 0.65 * r)), max(0.03, h * (0.55 + 0.45 * r)), t))
    # smooth the measured outline a little
    for _ in range(3):
        secs = [secs[0]] + [tuple((secs[j - 1][q] + 2 * secs[j][q] + secs[j + 1][q]) / 4 if q in (1, 2, 3) else secs[j][q] for q in range(5))
                            for j in range(1, len(secs) - 1)] + [secs[-1]]

    def loft(name, z0, zscale, ascale, n_exp, mats):
        verts, faces = [], []
        for (y, cx, a, h, t) in secs:
            hh = (h - z0) * zscale; zc = z0 + hh / 2
            lift = toe_up * max(0.0, (t - 0.8) / 0.2) ** 2
            for j in range(N):
                th = 2 * math.pi * j / N; c, sn = math.cos(th), math.sin(th)
                x = cx + a * ascale * math.copysign(abs(c) ** (2 / n_exp), c)
                z = zc + hh / 2 * math.copysign(abs(sn) ** (2 / n_exp), sn)
                verts.append((x, y, max(0.0, z) + (lift if z > zc - hh * 0.4 else lift * 0.5)))
        for k in range(len(secs) - 1):
            for j in range(N):
                a0 = k * N + j; a1 = k * N + (j + 1) % N
                faces.append((a0, a1, a1 + N, a0 + N))
        c0 = len(verts); verts.append((secs[0][1], secs[0][0] + 0.004, z0 + (secs[0][3] - z0) * zscale / 2))
        c1 = len(verts); verts.append((secs[-1][1], secs[-1][0] - 0.004, z0 + (secs[-1][3] - z0) * zscale / 2))
        faces += [(c0, (j + 1) % N, j) for j in range(N)] + [(c1, (S) * N + j, (S) * N + (j + 1) % N) for j in range(N)]
        me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.validate()
        for pg in me.polygons: pg.use_smooth = True
        o = bpy.data.objects.new(name, me); body.users_collection[0].objects.link(o)
        for m in mats: me.materials.append(m)
        return o
    up = loft('sneaker_' + side, 0.018, 1.0, 1.0, 3.2, [upper, accent])
    so = loft('sole_' + side, 0.0, 1.0, 1.05, 7.0, [sole])
    for v in so.data.vertices: v.co.z = min(v.co.z, 0.034)          # flat slab: clamp the sole loft to 3.4 cm
    # accent: heel counter and a toe-cap band in the accent colour (they follow the section rings, so the lines are clean)
    me = up.data
    for pg in me.polygons:
        c = pg.center; k = min(range(len(secs)), key=lambda q: abs(secs[q][0] - c.y)); y, cx, a, h, t = secs[k]
        if t < 0.2 or (t > 0.84 and c.z < 0.045): pg.material_index = 1
    # laces: bars across the instep
    ob_l = []
    for q, t in enumerate((0.42, 0.5, 0.58, 0.66)):
        k = int(t * S); y, cx, a, h, _ = secs[k]
        bpy.ops.mesh.primitive_cube_add(size=1, location=(cx, y, h + 0.002)); l = bpy.context.object
        l.scale = (a * 1.0, 0.007, 0.004); l.rotation_euler = (0.0, 0.0, 0.12 * (-1) ** q)
        bpy.ops.object.transform_apply(location=False, rotation=True, scale=True); l.data.materials.append(lace); ob_l.append(l)
    # skin: everything rigid to the foot except the toe box which follows the ball bone
    yb = (arm.data.bones[bb].head_local).y
    for o in [up, so] + ob_l:
        gf = o.vertex_groups.new(name=fb); gb = o.vertex_groups.new(name=bb)
        for v in o.data.vertices:
            w = min(1.0, max(0.0, (yb - v.co.y) / 0.04 + 0.5))      # 0 behind the ball joint, 1 in front
            gf.add([v.index], 1 - w, 'REPLACE'); gb.add([v.index], w, 'REPLACE')
        md = o.modifiers.new('arm', 'ARMATURE'); md.object = arm
        mw = o.matrix_world.copy(); o.parent = arm; o.matrix_world = mw
    sd = up.modifiers.new('subd', 'SUBSURF'); sd.levels = 0; sd.render_levels = 1
    return up


def sweatband(arm, body, side, material, length=0.065, back=0.03, pad=0.012, name='wristband'):
    """Terry wristband fitted to the forearm just above the wrist: lofted around the measured arm cross-sections
    (rest pose), puffy rounded profile (thickest mid-band, tucked into the skin at both edges), rigid to lowerarm_<side>."""
    bn = 'lowerarm_' + side; b = arm.data.bones[bn]
    T = b.tail_local.copy(); ax = (b.tail_local - b.head_local).normalized()
    u = ax.cross(Vector((0, 0, 1))); u = u.normalized() if u.length > 1e-4 else ax.cross(Vector((0, 1, 0))).normalized()
    w = ax.cross(u).normalized()
    dom = dominant(body)
    pts = [v.co - T for v, d in zip(body.data.vertices, dom) if d in (bn, 'hand_' + side)]
    pts = [(p.dot(ax), p.dot(u), p.dot(w)) for p in pts]
    pts = [q for q in pts if -back - length - 0.02 < q[0] < -back + 0.02 and math.hypot(q[1], q[2]) < 0.09]
    S, N = 10, 36; secs = []
    for k in range(S + 1):
        t = -back - length + length * k / S; win = [q for q in pts if abs(q[0] - t) < 0.01] or pts
        cu = sum(q[1] for q in win) / len(win); cw = sum(q[2] for q in win) / len(win)
        rad = []
        for j in range(N):
            th = 2 * math.pi * j / N; dx, dy = math.cos(th), math.sin(th)
            near = [math.hypot(q[1] - cu, q[2] - cw) for q in win if math.cos(math.atan2(q[2] - cw, q[1] - cu) - th) > 0.82]
            rad.append(max(near) if near else None)
        good = [r for r in rad if r] or [0.03]; mean = sum(good) / len(good)
        rad = [r if r else mean for r in rad]
        for _ in range(2): rad = [max(rad[j], (rad[j - 1] + 2 * rad[j] + rad[(j + 1) % N]) / 4) for j in range(N)]   # smooth, never inward
        secs.append((t, cu, cw, rad))
    for _ in range(2):   # smooth along the arm too
        secs = [secs[0]] + [(secs[k][0], (secs[k - 1][1] + 2 * secs[k][1] + secs[k + 1][1]) / 4, (secs[k - 1][2] + 2 * secs[k][2] + secs[k + 1][2]) / 4,
                             [(secs[k - 1][3][j] + 2 * secs[k][3][j] + secs[k + 1][3][j]) / 4 for j in range(N)]) for k in range(1, S)] + [secs[-1]]
    verts, faces = [], []
    for k, (t, cu, cw, rad) in enumerate(secs):
        sk = k / S; off = pad * math.sin(math.pi * sk) ** 0.35 - 0.003 * (1 - math.sin(math.pi * sk) ** 0.35)   # puffy, edges tucked in
        for j in range(N):
            th = 2 * math.pi * j / N; r = rad[j] + off
            verts.append(tuple(T + ax * t + u * (cu + r * math.cos(th)) + w * (cw + r * math.sin(th))))
    for k in range(S):
        for j in range(N):
            a0 = k * N + j; a1 = k * N + (j + 1) % N; faces.append((a0, a1, a1 + N, a0 + N))
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.validate()
    for pg in me.polygons: pg.use_smooth = True
    o = bpy.data.objects.new(name + '_' + side, me); body.users_collection[0].objects.link(o); me.materials.append(material)
    g = o.vertex_groups.new(name=bn); g.add(list(range(len(verts))), 1.0, 'REPLACE')
    o.modifiers.new('arm', 'ARMATURE').object = arm
    mw = o.matrix_world.copy(); o.parent = arm; o.matrix_world = mw
    sd = o.modifiers.new('subd', 'SUBSURF'); sd.levels = 0; sd.render_levels = 1
    return o


def sneaker(ob, sole_mat):
    """Flatten the bottom into a sole and give it its own material."""
    ob.data.materials.append(sole_mat)
    for v in ob.data.vertices:
        if v.co.z < 0.035: v.co.z = 0.0
    for p in ob.data.polygons:
        if p.center.z < 0.03: p.material_index = 1
    s = ob.modifiers.new('solid', 'SOLIDIFY'); s.thickness = 0.006; s.offset = 1
    return ob


def ring(arm, bone, offset, radius, minor, material, rot=(0, 0, 0), scale=(1, 1, 1), at='head', keep=None, tilt=0.0):
    """A rigid torus skinned 100% to one bone, placed in rest pose at the bone's head/tail + offset (world axes)."""
    b = arm.data.bones[bone]
    base = arm.matrix_world @ (b.head_local if at == 'head' else b.tail_local)
    bpy.ops.mesh.primitive_torus_add(major_radius=radius, minor_radius=minor, major_segments=48, minor_segments=12,
                                     location=base + Vector(offset), rotation=rot)
    t = bpy.context.object; t.scale = scale
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    if keep or tilt:   # partial ring (e.g. a hood: back half only, tilted down behind the neck); local coords centred on the ring
        bm = bmesh.new(); bm.from_mesh(t.data)
        for v in bm.verts:   # tilt: back of the ring drops, like fabric resting on the shoulders
            v.co.z -= tilt * max(0.0, v.co.y)
        if keep:
            bmesh.ops.delete(bm, geom=[v for v in bm.verts if not keep(v.co)], context='VERTS')
        bm.to_mesh(t.data); bm.free()
        t.modifiers.new('s', 'SOLIDIFY').thickness = 0.004
    t.data.materials.append(material)
    for p in t.data.polygons: p.use_smooth = True
    vg = t.vertex_groups.new(name=bone); vg.add(list(range(len(t.data.vertices))), 1.0, 'REPLACE')
    mw = t.matrix_world.copy(); t.parent = arm; t.matrix_world = mw
    t.modifiers.new('arm', 'ARMATURE').object = arm
    return t


def band(arm, body, z, bone, minor, material, pad=0.02, xmax=0.3, sq=1.0):
    """Elastic band (hem, waistband) fitted to the body's cross-section at height z, skinned to one bone."""
    pts = [v.co for v in body.data.vertices if abs(v.co.z - z) < 0.012 and abs(v.co.x) < xmax]
    xs = [p.x for p in pts]; ys = [p.y for p in pts]
    cx, cy = (max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2
    rx, ry = (max(xs) - min(xs)) / 2 + pad, (max(ys) - min(ys)) / 2 + pad
    bpy.ops.mesh.primitive_torus_add(major_radius=1.0, minor_radius=minor / rx, major_segments=64, minor_segments=12, location=(cx, cy, z))
    t = bpy.context.object; t.scale = (rx, ry, rx * sq)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    t.data.materials.append(material)
    for p in t.data.polygons: p.use_smooth = True
    vg = t.vertex_groups.new(name=bone); vg.add(list(range(len(t.data.vertices))), 1.0, 'REPLACE')
    mw = t.matrix_world.copy(); t.parent = arm; t.matrix_world = mw
    t.modifiers.new('arm', 'ARMATURE').object = arm
    return t


PROPORTIONS = {
    'brutus': {'spine_03': 1.14, 'neck_01': 0.95, 'Head': 0.8, 'thigh_l': 1.06, 'thigh_r': 1.06, 'lowerarm_l': 1.06, 'lowerarm_r': 1.06},
    'bix': {'Head': 1.18, 'spine_03': 0.96, 'thigh_l': 0.92, 'thigh_r': 0.92},
}
SIZE = {'brutus': 1.08, 'bix': 0.95}   # whole-body scale: Brutus ~1.97 m and broad, Bix ~1.70 m


def load_clips():
    objs = import_gltf(UAL)
    for o in objs: bpy.data.objects.remove(o, do_unlink=True)
    return {a.name: a for a in bpy.data.actions}


def fcurves(act):
    if hasattr(act, 'fcurves') and len(getattr(act, 'fcurves', [])): return act.fcurves
    out = []
    for L in getattr(act, 'layers', []):
        for s in L.strips:
            for cb in s.channelbags: out += list(cb.fcurves)
    return out


def clip_for(who, act):
    """Copy a mocap action and bake this character's proportions into its scale curves."""
    a = act.copy(); a.name = f'{who}_{act.name}'
    P = PROPORTIONS[who]; seen = set()
    for fc in fcurves(a):
        for bone, s in P.items():
            if fc.data_path == f'pose.bones["{bone}"].scale':
                seen.add(bone)
                for k in fc.keyframe_points:
                    k.co.y *= s; k.handle_left.y *= s; k.handle_right.y *= s
    return a, set(P) - seen


def play(arm, act, offset=0):
    a, unkeyed = clip_for(arm.name, act)
    for fc in fcurves(a):          # loop the clip for shots longer than it
        if not any(m.type == 'CYCLES' for m in fc.modifiers): fc.modifiers.new('CYCLES')
    arm.animation_data_create(); arm.animation_data.action = a
    if hasattr(arm.animation_data, 'action_slot') and len(a.slots): arm.animation_data.action_slot = a.slots[0]
    for bone in unkeyed:
        arm.pose.bones[bone].scale = (PROPORTIONS[arm.name][bone],) * 3
    return a


def floor_height(x, y, ignore=(), top=0.6):
    """Height of whatever walkable surface is under (x, y): ray straight down from `top`, skipping `ignore` objects."""
    sc = bpy.context.scene; dg = bpy.context.evaluated_depsgraph_get(); o = Vector((x, y, top))
    for _ in range(8):
        hit, loc, nrm, idx, ob, _m = sc.ray_cast(dg, o, Vector((0, 0, -1)), distance=top + 1.0)
        if not hit: return 0.0
        if ob not in ignore and nrm.z > 0.5: return loc.z
        o = loc - Vector((0, 0, 0.001))
    return 0.0


def ground(arm, frames=(1, 12, 24, 36, 48)):
    """Plant the character: shift the armature so the lowest sole point over a few frames (median) sits on the floor
    under the feet (a raised sidewalk, a stage...). Call it after the set is built; with no set the floor is z=0."""
    sc = bpy.context.scene; cur = sc.frame_current; lows = []
    soles = [o for o in arm.children if o.name.startswith(('sole_', 'sneaker_'))]
    if not soles: return 0.0
    mine = set(arm.children) | {arm}
    for f in frames:
        sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); m = 9.0
        for o in soles:
            e = o.evaluated_get(dg); me = e.to_mesh(); mw = e.matrix_world; ws = [mw @ v.co for v in me.vertices]; e.to_mesh_clear()
            c = sum(ws, Vector()) / len(ws); fl = floor_height(c.x, c.y, mine)
            m = min(m, min(w.z for w in ws) - fl)
        lows.append(m)
    sc.frame_set(cur); lows.sort(); dz = -lows[len(lows) // 2]   # the planted foot, median over the sampled frames
    arm.location.z += dz
    return dz


def face(arm, frame, **vals):
    """Keyframe face shape keys (jaw, blink, smile, brow_up) on the body and beard at a frame."""
    for n in arm['face']:
        ob = bpy.data.objects[n]
        if not ob.data.shape_keys: continue
        for k, v in vals.items():
            kb = ob.data.shape_keys.key_blocks.get(k)
            if kb: kb.value = v; kb.keyframe_insert('value', frame=frame)
