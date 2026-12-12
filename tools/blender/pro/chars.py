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


def paint_garment(body, name, sdf, color, rough=0.75, hem=0.009, hem_dark=0.72, edge=0.0025, smooth=12, sheen=0.12):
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
    for m in me.materials:
        nt = m.node_tree; N = nt.nodes; L = nt.links; p = N.get('Principled BSDF')
        if not p: continue
        a = N.new('ShaderNodeAttribute'); a.attribute_name = name
        def ramp(lo, hi):
            r = N.new('ShaderNodeMapRange'); r.inputs['From Min'].default_value = lo; r.inputs['From Max'].default_value = hi
            r.interpolation_type = 'SMOOTHSTEP'; L.new(a.outputs['Fac'], r.inputs['Value']); return r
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
        if p.inputs['Normal'].is_linked: L.new(p.inputs['Normal'].links[0].from_socket, bump.inputs['Normal'])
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


def bulge(body, center, radius, amount, axis=(0, -1, 0), front_only=True):
    c = Vector(center); ax = Vector(axis)
    for v in body.data.vertices:
        d = (v.co - c); d.y *= 0.6
        w = math.exp(-(d.length ** 2) / (radius ** 2))
        if front_only and v.co.y > c.y + 0.12: w = 0
        v.co += ax * amount * w


def attach(objs, arm, material=None):
    """Re-target an imported rigged accessory (hair, brows) to our armature."""
    meshes = [o for o in objs if o.type == 'MESH']
    for o in objs:
        if o.type == 'ARMATURE': bpy.data.objects.remove(o, do_unlink=True)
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
    body = next(o for o in objs if o.type == 'MESH' and o.name.startswith('SuperHero'))
    brows = next(o for o in objs if o.name.startswith('Eyebrows'))
    eyes = next(o for o in objs if o.name.startswith('Eyes'))
    body.name = who + '_body'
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
        red = mat('tank', (0.62, 0.03, 0.04), rough=0.75, bump=0.15, sheen=0.4)
        grey = mat('shorts', (0.06, 0.07, 0.09), rough=0.7, bump=0.1, sheen=0.3)
        white = mat('band', (0.92, 0.92, 0.9), rough=0.8, bump=0.2)
        shoe = mat('shoe', (0.05, 0.05, 0.06), rough=0.45)
        torso = lambda co, b: b in ('spine_01', 'spine_02', 'spine_03') or (b == 'pelvis' and co.z > 0.97)
        tank = lambda co, b: (torso(co, b) and abs(co.x) < 0.19 and co.z < 1.5 and not (co.z > 1.39 and abs(co.x) < 0.075 and co.y < 0.0)) \
            or (b in ('spine_03', 'clavicle_l', 'clavicle_r', 'neck_01') and 0.05 < abs(co.x) < 0.12 and co.z < 1.6)
        shorts = lambda co, b: (b in ('pelvis', 'spine_01') and co.z < 1.0) or (b.startswith('thigh') and co.z > 0.5)
        outfit(body, 'brutus_shorts', [(shorts, lambda co: 0.012 + max(0, 0.78 - co.z) * 0.14, grey)], solid=0.004, smooth=2,
               cuts=[((0, 0, 0.6), (0, 0, -1))])
        paint_garment(body, 'tank', tank_sdf, (0.62, 0.03, 0.04), smooth=6)
        band(arm, body, 0.975, 'pelvis', 0.016, grey, pad=0.03)
        foot_keep = lambda co, b: b.startswith(('foot', 'ball')) or (b.startswith('calf') and co.z < 0.13)
        sneaker(grow(body, 'brutus_shoes', foot_keep, 0.026, shoe, smooth=2), white)
        # headband + wristbands as rigid rings on bones
        band(arm, body, 1.745, 'Head', 0.011, white, pad=0.006, xmax=0.2, sq=1.6)
        for s in 'lr':
            ring(arm, 'lowerarm_' + s, ((0.035 if s == 'l' else -0.035), 0, 0), 0.033, 0.011, white, rot=(0, math.pi / 2, 0), at='tail')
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
        outfit(body, 'bix_clothes', [(hood, lambda co: 0.026 + 0.03 * min(1.0, max(0.0, (1.12 - co.z) / 0.2)) ** 2, yel), (jeans, lambda co: 0.014 + max(0.0, 0.5 - co.z) * 0.04, jean)], solid=0.006, smooth=6,
               cuts=[((0, 0, 0.1), (0, 0, -1)), ((0.665, 0, 0), (1, 0, 0)), ((-0.665, 0, 0), (-1, 0, 0))], split=(0.93, 0, 1, 0.3))
        band(arm, body, 0.935, 'pelvis', 0.011, mat('rib', (0.85, 0.45, 0.03), rough=0.9, bump=0.4), pad=0.04, sq=2.0)
        foot_keep = lambda co, b: b.startswith(('foot', 'ball')) or (b.startswith('calf') and co.z < 0.12)
        sneaker(grow(body, 'bix_shoes', foot_keep, 0.03, shoe, smooth=2), mat('sole', (0.95, 0.95, 0.92), rough=0.6))
        ring(arm, 'neck_01', (0, 0.035, -0.02), 0.085, 0.034, yel, scale=(1.35, 1.1, 0.8), keep=lambda co: co.y > -0.005, tilt=0.35)   # hood lying on the back   # hood roll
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
    arm.animation_data_create(); arm.animation_data.action = a
    if hasattr(arm.animation_data, 'action_slot') and len(a.slots): arm.animation_data.action_slot = a.slots[0]
    for bone in unkeyed:
        arm.pose.bones[bone].scale = (PROPORTIONS[arm.name][bone],) * 3
    return a


def face(arm, frame, **vals):
    """Keyframe face shape keys (jaw, blink, smile, brow_up) on the body and beard at a frame."""
    for n in arm['face']:
        ob = bpy.data.objects[n]
        if not ob.data.shape_keys: continue
        for k, v in vals.items():
            kb = ob.data.shape_keys.key_blocks.get(k)
            if kb: kb.value = v; kb.keyframe_insert('value', frame=frame)
