# Sets for the 3D pro pipeline. Textures: Poly Haven (CC0), see assets/polyhaven/README.md.
import bpy, math, os, random
from mathutils import Vector, Matrix
import chars

TEXDIR = os.path.join(os.path.dirname(__file__), '..', '..', '..', 'assets', 'polyhaven', 'tex')


def texmat(name, stem, scale=1.0, tint=None, rough_mul=1.0, nrm=1.0):
    """PBR material from a Poly Haven set (diff/nor_gl/rough), box-projected in object space (meters)."""
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; N = nt.nodes; L = nt.links; p = N['Principled BSDF']
    tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (scale,) * 3
    L.new(tc.outputs['Object'], mp.inputs['Vector'])

    def img(kind, color=True):
        t = N.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(os.path.join(TEXDIR, f'{stem}_{kind}_1k.jpg'), check_existing=True)
        t.projection = 'BOX'; t.projection_blend = 0.25
        if not color: t.image.colorspace_settings.name = 'Non-Color'
        L.new(mp.outputs['Vector'], t.inputs['Vector']); return t
    d = img('diff')
    if tint:
        mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 1.0
        L.new(d.outputs['Color'], mx.inputs['A']); mx.inputs['B'].default_value = (*tint, 1)
        L.new(mx.outputs['Result'], p.inputs['Base Color'])
    else:
        L.new(d.outputs['Color'], p.inputs['Base Color'])
    r = img('rough', False)
    if rough_mul != 1.0:
        mm = N.new('ShaderNodeMath'); mm.operation = 'MULTIPLY'; mm.inputs[1].default_value = rough_mul
        L.new(r.outputs['Color'], mm.inputs[0]); L.new(mm.outputs[0], p.inputs['Roughness'])
    else:
        L.new(r.outputs['Color'], p.inputs['Roughness'])
    n = img('nor_gl', False); nm = N.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value = nrm
    L.new(n.outputs['Color'], nm.inputs['Color']); L.new(nm.outputs['Normal'], p.inputs['Normal'])
    return m


def emis(name, color, strength):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    e = nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = (*color, 1); e.inputs[1].default_value = strength
    nt.links.new(e.outputs[0], nt.nodes['Material Output'].inputs[0]); return m


def _obj(name, verts, faces, loc, rot, m, smooth=True):
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.validate()
    if smooth:
        me.shade_smooth() if hasattr(me, 'shade_smooth') else [setattr(p, 'use_smooth', True) for p in me.polygons]
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    o.location = loc; o.rotation_euler = rot; me.materials.append(m)
    return o


def box(name, loc, dim, m, bevel=0.15, rot=(0, 0, 0)):
    """Axis box of size dim centred at loc (built directly, no operators: fast with thousands of objects)."""
    x, y, z = dim[0] / 2, dim[1] / 2, dim[2] / 2
    v = [(-x, -y, -z), (x, -y, -z), (x, y, -z), (-x, y, -z), (-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z)]
    f = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    o = _obj(name, v, f, loc, rot, m, smooth=bool(bevel))
    if bevel:
        bv = o.modifiers.new('bv', 'BEVEL'); bv.width = min(dim) * bevel; bv.segments = 3; bv.harden_normals = False
        if hasattr(bv, 'limit_method'): bv.limit_method = 'NONE'
    return o


def cyl(name, loc, r, h, m, rot=(0, 0, 0), verts=32):
    n = verts; v = []
    for zz in (-h / 2, h / 2):
        for k in range(n):
            a = 2 * math.pi * k / n; v.append((r * math.cos(a), r * math.sin(a), zz))
    f = [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))] + [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)]
    o = _obj(name, v, f, loc, rot, m)
    o.modifiers.new('bv', 'BEVEL').width = min(r, h) * 0.12
    return o


def city(y0=3.0, seed=3, x0=-6.0, x1=4.0):
    """Night skyline behind the window: towers with a brick-pattern of lit windows (parallax as the camera moves)."""
    rnd = random.Random(seed)
    m = bpy.data.materials.new('towers'); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; L = nt.links
    p = N['Principled BSDF']; p.inputs['Base Color'].default_value = (0.012, 0.014, 0.025, 1); p.inputs['Roughness'].default_value = 0.8
    tc = N.new('ShaderNodeTexCoord'); br = N.new('ShaderNodeTexBrick')
    br.inputs['Scale'].default_value = 1.6; br.inputs['Mortar Size'].default_value = 0.06; br.offset = 0.0
    br.inputs['Brick Width'].default_value = 0.5; br.inputs['Row Height'].default_value = 0.4
    br.inputs['Color1'].default_value = (1.0, 0.72, 0.38, 1); br.inputs['Color2'].default_value = (0.02, 0.025, 0.05, 1)
    br.inputs['Mortar'].default_value = (0, 0, 0, 1); br.inputs['Bias'].default_value = 0.55
    mp = N.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value = (-math.pi / 2, 0, 0)   # brick is 2D (xy): face it along xz
    L.new(tc.outputs['Object'], mp.inputs['Vector']); L.new(mp.outputs['Vector'], br.inputs['Vector'])
    em = N.new('ShaderNodeEmission'); em.inputs['Strength'].default_value = 2.5; L.new(br.outputs['Color'], em.inputs['Color'])
    add = N.new('ShaderNodeAddShader'); L.new(p.outputs[0], add.inputs[0]); L.new(em.outputs[0], add.inputs[1])
    L.new(add.outputs[0], N['Material Output'].inputs[0])
    x = x0
    while x < x1:
        w = rnd.uniform(0.8, 1.6); h = rnd.uniform(3.0, 9.0); d = rnd.uniform(4, 9)
        box('tower', (x + w / 2, y0 + d + rnd.uniform(0, 3), h / 2 - 2.0), (w, 1.2, h), m, bevel=0)
        x += w + rnd.uniform(0.05, 0.4)


def curtain(name, x, z_top, width, height, m, y, folds=7):
    """Hanging fabric: a plane with sine folds, slightly flared at the bottom."""
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=48, y_subdivisions=16, size=1, location=(0, 0, 0))
    o = bpy.context.object; o.name = name
    for v in o.data.vertices:
        u, t = v.co.x + 0.5, v.co.y + 0.5            # u across, t from bottom (0) to top (1)
        v.co = Vector((x + (u - 0.5) * width * (1 + 0.15 * (1 - t)), y + 0.035 * math.sin(u * folds * 2 * math.pi) * (1.2 - 0.5 * t),
                       z_top - height * (1 - t)))
    o.data.materials.append(m); [setattr(p, 'use_smooth', True) for p in o.data.polygons]
    o.modifiers.new('s', 'SOLIDIFY').thickness = 0.01
    return o


MODELDIR = os.path.join(os.path.dirname(__file__), '..', '..', '..', 'assets', 'polyhaven', 'models')
_CACHE = {}


def _load(name):
    """Import a Poly Haven glTF once, bake it into one mesh object kept out of the scene; copies share its data."""
    if name in _CACHE: return _CACHE[name]
    import glob
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=glob.glob(os.path.join(MODELDIR, name, '*.gltf'))[0])
    new = [o for o in bpy.data.objects if o not in before]
    names = [o.name for o in new]
    meshes = [o for o in new if o.type == 'MESH']
    for o in meshes:
        mw = o.matrix_world.copy()
        if o.data.users > 1: o.data = o.data.copy()
        o.parent = None; o.data.transform(mw); o.matrix_world = Matrix()
    with bpy.context.temp_override(active_object=meshes[0], selected_editable_objects=meshes, object=meshes[0]):
        bpy.ops.object.join()
    src = meshes[0]; keep = src.name
    for nm in names:
        o = bpy.data.objects.get(nm)
        if o is not None and nm != keep: bpy.data.objects.remove(o, do_unlink=True)
    src.name = 'SRC_' + name
    for c in list(src.users_collection): c.objects.unlink(src)
    _CACHE[name] = src
    return src


def prop(name, loc, rz=0.0, s=1.0, rx=0.0, ry=0.0, loose=None):
    """Place a Poly Haven model (front faces -Y). rz in degrees turns it; s scales it. Upright loose items are
    settled onto the surface under them by settle() (gravity); tilted ones (leaning on something) stay put."""
    src = _load(name)
    o = src.copy(); o.name = name; bpy.context.scene.collection.objects.link(o)
    o.location = loc; o.rotation_euler = (math.radians(rx), math.radians(ry), math.radians(rz)); o.scale = (s,) * 3
    if loose is None:   # fruit heaps overlap on purpose; clamp lamps grip the desk edge
        loose = rx == 0 and ry == 0 and not name.startswith(('food_', 'desk_lamp_arm', 'wicker_basket'))   # nested baskets too
    if loose: o['loose'] = 1
    return o


def group(main, parts):
    """Parent parts to main keeping their place, so settle() moves the whole item."""
    bpy.context.view_layer.update()
    for p in parts:
        mw = p.matrix_world.copy(); p.parent = main; p.matrix_world = mw
    return main


def support_gap(o, reach_down=0.3, reach_up=0.06):
    """(gap, support name) between the lowest point of `o` and the highest upward surface under its footprint
    (5 rays starting inside the object, skipping its own faces); None when nothing is in reach (hung)."""
    sc = bpy.context.scene; dg = bpy.context.evaluated_depsgraph_get()
    cs = [o.matrix_world @ Vector(c) for c in o.bound_box]
    for ch in o.children_recursive:
        if ch.type == 'MESH': cs += [ch.matrix_world @ Vector(c) for c in ch.bound_box]
    mn = Vector([min(c[i] for c in cs) for i in range(3)]); mx = Vector([max(c[i] for c in cs) for i in range(3)])
    own = {o} | set(o.children_recursive); tops = []
    for fx, fy in ((0.5, 0.5), (0.25, 0.25), (0.75, 0.75), (0.25, 0.75), (0.75, 0.25)):
        p0 = Vector((mn.x + (mx.x - mn.x) * fx, mn.y + (mx.y - mn.y) * fy, mn.z + min(reach_up, (mx.z - mn.z) * 0.5)))
        hit = False
        for _ in range(10):
            hit, loc, nrm, idx, ob, _ = sc.ray_cast(dg, p0, Vector((0, 0, -1)), distance=reach_down + reach_up)
            if not hit or ob not in own: break
            p0 = loc - Vector((0, 0, 0.0002))
        if hit and ob not in own and nrm.z > 0.5: tops.append((loc.z, ob.name))
    if not tops: return None
    top, name = max(tops)
    return mn.z - top, name


def settle(reach_down=0.3, reach_up=0.06):
    """Gravity for set dressing: every object tagged 'loose' drops (or rises) so its lowest point touches the
    highest surface under its footprint (3 rays, starting inside the object, skipping its own faces). Lower items
    first, so stacks (pizza boxes) settle in order. Items with nothing under them in reach (hung) stay."""
    sc = bpy.context.scene; moved = 0
    loose = [o for o in sc.objects if o.get('loose') and o.type == 'MESH']
    bpy.context.view_layer.update()
    low = lambda o: min((o.matrix_world @ Vector(c)).z for c in o.bound_box)
    for o in sorted(loose, key=low):
        r = support_gap(o, reach_down, reach_up)
        if r is not None: o['on'] = r[1]   # what it rests on (if that goes, this goes too: nothing floats)
        if r is None or abs(r[0]) < 0.0005: continue
        o.location.z -= r[0]; bpy.context.view_layer.update(); moved += 1
    print('settled', moved, 'of', len(loose))
    return moved


def text(body, loc, size, m, rz=0.0, extrude=0.01, align='CENTER', rx=90.0, font_bold=False):
    cu = bpy.data.curves.new('txt', 'FONT'); cu.body = body; cu.size = size; cu.extrude = extrude; cu.align_x = align; cu.align_y = 'CENTER'
    o = bpy.data.objects.new('txt', cu); bpy.context.scene.collection.objects.link(o)
    o.location = loc; o.rotation_euler = (math.radians(rx), 0, math.radians(rz)); o.data.materials.append(m)
    return o


def room(x0, x1, y0, y1, h, wall_m, floor_m, ceil_m, trim_m, holes=(), t=0.15, base=0.1):
    """Closed room: floor, ceiling, 4 thick walls (with boolean openings), baseboards. holes = [(center, size)]."""
    cx, cy, w, d = (x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0
    box('floor', (cx, cy, -0.05), (w + 2 * t, d + 2 * t, 0.1), floor_m, bevel=0)
    box('ceiling', (cx, cy, h + 0.05), (w + 2 * t, d + 2 * t, 0.1), ceil_m, bevel=0)
    walls = [box('wall_n', (cx, y1 + t / 2, h / 2), (w + 2 * t, t, h), wall_m, bevel=0),
             box('wall_s', (cx, y0 - t / 2, h / 2), (w + 2 * t, t, h), wall_m, bevel=0),
             box('wall_w', (x0 - t / 2, cy, h / 2), (t, d, h), wall_m, bevel=0),
             box('wall_e', (x1 + t / 2, cy, h / 2), (t, d, h), wall_m, bevel=0)]
    for c, sz in holes:
        cut = box('cut', c, sz, wall_m, bevel=0); cut.hide_render = True; cut.hide_viewport = True
        for wl in walls:
            b = wl.modifiers.new('hole', 'BOOLEAN'); b.object = cut; b.operation = 'DIFFERENCE'
    for nm, loc, dim in [('bb_n', (cx, y1 - 0.01, base / 2), (w, 0.02, base)), ('bb_s', (cx, y0 + 0.01, base / 2), (w, 0.02, base)),
                         ('bb_w', (x0 + 0.01, cy, base / 2), (0.02, d, base)), ('bb_e', (x1 - 0.01, cy, base / 2), (0.02, d, base))]:
        box(nm, loc, dim, trim_m, bevel=0.2)
    for nm, loc, dim in [('cr_n', (cx, y1 - 0.02, h - 0.03), (w, 0.04, 0.06)), ('cr_s', (cx, y0 + 0.02, h - 0.03), (w, 0.04, 0.06)),
                         ('cr_w', (x0 + 0.02, cy, h - 0.03), (0.04, d, 0.06)), ('cr_e', (x1 - 0.02, cy, h - 0.03), (0.04, d, 0.06))]:
        box(nm, loc, dim, trim_m, bevel=0.3)
    return walls


def light(kind, name, loc, energy, color, size=0.5, aim=None, spot=None):
    l = bpy.data.lights.new(name, kind); l.energy = energy; l.color = color
    if kind == 'AREA': l.size = size
    else: l.shadow_soft_size = size
    if spot: l.spot_size = math.radians(spot); l.spot_blend = 0.6
    o = bpy.data.objects.new(name, l); bpy.context.scene.collection.objects.link(o); o.location = loc
    if aim:
        t = bpy.data.objects.new(name + '_aim', None); bpy.context.scene.collection.objects.link(t); t.location = aim
        o.constraints.new('TRACK_TO').target = t
    return o


def window(cx, wall_y, z0, z1, width, trim, facing=-1):
    """Window frame + mullions + sill for an opening in a wall at y=wall_y (room side towards facing*y)."""
    zc = (z0 + z1) / 2; h = z1 - z0; y = wall_y
    for dx, dz, w, hh in [(-width / 2, 0, 0.07, h + 0.07), (width / 2, 0, 0.07, h + 0.07), (0, h / 2, width + 0.07, 0.07), (0, -h / 2, width + 0.07, 0.07),
                          (0, 0, 0.045, h), (0, h * 0.18, width, 0.04)]:
        box('wf', (cx + dx, y, zc + dz), (w, 0.14, hh), trim, bevel=0.2)
    box('sill', (cx, y + facing * 0.1, z0 - 0.03), (width + 0.25, 0.22, 0.05), trim, bevel=0.2)


def cabinet_run(x, y0, y1, depth, m_body, m_top, m_handle, height=0.92, facing=1, upper=False, z0=0.0):
    """Kitchen cabinets along a wall at x (front faces +x if facing=1): carcass, doors with gaps, handles, worktop."""
    n = max(1, round((y1 - y0) / 0.6)); wd = (y1 - y0) / n; fx = x + facing * depth
    zc = z0 + height / 2
    box('carcass', (x + facing * depth / 2, (y0 + y1) / 2, zc), (depth, y1 - y0, height), m_body, bevel=0.02)
    for i in range(n):
        yc = y0 + wd * (i + 0.5)
        box('door', (fx + facing * 0.01, yc, zc + (0 if upper else 0.02)), (0.02, wd - 0.012, height - (0.03 if upper else 0.1)), m_body, bevel=0.1)
        hz = z0 + (0.08 if upper else height - 0.12)
        box('handle', (fx + facing * 0.03, yc + wd * 0.3 * (1 if i % 2 else -1), hz), (0.02, 0.012, 0.14) if not upper else (0.02, 0.012, 0.12), m_handle, bevel=0.3)
    if not upper:
        box('worktop', (x + facing * (depth / 2 + 0.015), (y0 + y1) / 2, height + 0.02), (depth + 0.03, y1 - y0 + 0.02, 0.04), m_top, bevel=0.15)
        box('plinth', (x + facing * (depth - 0.06), (y0 + y1) / 2, 0.05), (0.02, y1 - y0, 0.1), m_handle, bevel=0)


def pizza_box(loc, rz=0.0, open_=False):
    M = chars.mat
    if 'pizzabox' not in bpy.data.materials:
        m = M('pizzabox', (0.72, 0.55, 0.36), rough=0.85, bump=0.4)
    m = bpy.data.materials['pizzabox']
    o = box('pizza', (loc[0], loc[1], loc[2] + 0.02), (0.4, 0.4, 0.04), m, bevel=0.08, rot=(0, 0, math.radians(rz)))
    red = bpy.data.materials.get('pizzalogo') or M('pizzalogo', (0.7, 0.06, 0.04), rough=0.6)
    lg = cyl('logo', (loc[0], loc[1], loc[2] + 0.0405), 0.09, 0.002, red)
    group(o, [lg]); o['loose'] = 1
    return o


GENDIR = os.path.join(os.path.dirname(__file__), '..', '..', '..', 'assets', 'generated')


def poster(img, loc, h, rz=0.0, frame=True, m_frame=None, aspect=None):
    """Framed print of one of our generated images, hung flat on a wall (front faces -Y before rz)."""
    im = bpy.data.images.load(os.path.join(GENDIR, img + '.png'), check_existing=True)
    w = h * (aspect or im.size[0] / im.size[1])
    m = bpy.data.materials.get('img_' + img)
    if not m:
        m = bpy.data.materials.new('img_' + img); m.use_nodes = True; nt = m.node_tree
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = im; p = nt.nodes['Principled BSDF']
        nt.links.new(t.outputs['Color'], p.inputs['Base Color']); p.inputs['Roughness'].default_value = 0.35
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, 0)); o = bpy.context.object; o.name = 'poster'
    o.scale = (w, h, 1); o.rotation_euler = (math.radians(90), 0, 0); bpy.ops.object.transform_apply(rotation=True, scale=True)
    o.data.materials.append(m)
    o.location = loc; o.rotation_euler.z = math.radians(rz)
    if frame:
        fm = m_frame or bpy.data.materials.get('blackmetal') or chars.mat('blackmetal', (0.04, 0.04, 0.045), rough=0.35)
        c, s_ = math.cos(math.radians(rz)), math.sin(math.radians(rz))
        for dx, dz, fw, fh in ((-w / 2, 0, 0.025, h + 0.05), (w / 2, 0, 0.025, h + 0.05), (0, h / 2, w + 0.05, 0.025), (0, -h / 2, w + 0.05, 0.025)):
            f = box('frame', (loc[0] + dx * c, loc[1] + dx * s_, loc[2] + dz), (fw, 0.03, fh), fm, bevel=0.2, rot=(0, 0, math.radians(rz)))
    return o


def apartment():
    """Bix's apartment, complete on every side so any camera angle works.
    7 x 6 m, 2.8 m ceiling. N wall (y=+3): big window over the sofa. W wall: kitchenette. E wall: TV + bookshelf. S wall: front door + desk."""
    M = chars.mat; sc = bpy.context.scene
    X0, X1, Y0, Y1, H = -3.5, 3.5, -3.0, 3.0, 2.8
    wall = texmat('plaster', 'painted_plaster_wall', scale=0.6, tint=(0.46, 0.55, 0.66), nrm=0.5)
    accent = texmat('accent', 'painted_plaster_wall', scale=0.6, tint=(0.75, 0.42, 0.28), nrm=0.5)
    floor = texmat('floor', 'laminate_floor_02', scale=0.5, tint=(0.95, 0.85, 0.75), rough_mul=0.85)
    ceil = texmat('ceil', 'white_plaster_02', scale=0.5, tint=(0.85, 0.85, 0.82))
    trim = M('trim', (0.86, 0.84, 0.8), rough=0.4)
    walls = room(X0, X1, Y0, Y1, H, wall, floor, ceil, trim,
                 holes=[((0.3, Y1 + 0.075, 1.75), (2.4, 0.5, 1.3)), ((2.4, Y0 - 0.075, 1.05), (0.95, 0.5, 2.12))])
    walls[3].data.materials[0] = accent        # east (TV) wall in a warm accent colour
    # --- north: big window over the sofa, skyline outside, curtains, floor lamp
    window(0.3, Y1 + 0.02, 1.1, 2.4, 2.4, trim, facing=-1)
    city(y0=Y1 + 3, x0=-14, x1=14)
    fab = M('curtain', (0.5, 0.11, 0.09), rough=0.9, bump=0.3, sheen=0.6)
    curtain('curtL', -1.35, 2.72, 0.75, 2.65, fab, Y1 - 0.12); curtain('curtR', 1.95, 2.72, 0.75, 2.65, fab, Y1 - 0.12)
    metal = M('blackmetal', (0.04, 0.04, 0.045), rough=0.35)
    cyl('rod', (0.3, Y1 - 0.12, 2.75), 0.012, 4.0, metal, rot=(0, math.pi / 2, 0))
    prop('sofa_03', (0.3, Y1 - 0.55, 0), 0)
    rug = texmat('rug', 'dirty_carpet', scale=0.8, tint=(0.75, 0.5, 0.45))
    box('rug', (0.3, 1.0, 0.006), (3.2, 2.2, 0.012), rug, bevel=0.3)
    prop('modern_coffee_table_01', (0.3, 1.25, 0), 90)
    pizza_box((0.3, 0.98, 0.39), 12); pizza_box((0.3, 1.5, 0.39), -20); pizza_box((0.3, 1.5, 0.43), -5)   # along the long table
    prop('ArmChair_01', (2.35, 1.2, 0), -110)
    prop('side_table_01', (-1.65, Y1 - 0.45, 0), 0)
    prop('alarm_clock_01', (-1.6, Y1 - 0.45, 0.55), 20)
    # floor lamp (warm practical) next to the sofa
    cyl('lamp_pole', (-1.6, Y1 - 0.9, 0.8), 0.015, 1.6, metal); cyl('lamp_base', (-1.6, Y1 - 0.9, 0.015), 0.16, 0.03, metal)
    shade = M('shade', (1.0, 0.85, 0.65), rough=0.8); s2 = shade.node_tree
    em = s2.nodes.new('ShaderNodeEmission'); em.inputs[0].default_value = (1, 0.7, 0.4, 1); em.inputs[1].default_value = 4
    ad = s2.nodes.new('ShaderNodeAddShader'); s2.links.new(s2.nodes['Principled BSDF'].outputs[0], ad.inputs[0]); s2.links.new(em.outputs[0], ad.inputs[1])
    s2.links.new(ad.outputs[0], s2.nodes['Material Output'].inputs[0])
    bpy.ops.mesh.primitive_cone_add(radius1=0.25, radius2=0.16, depth=0.3, location=(-1.6, Y1 - 0.9, 1.66), end_fill_type='NOTHING')
    o = bpy.context.object; o.data.materials.append(shade); o.modifiers.new('s', 'SOLIDIFY').thickness = 0.008
    light('POINT', 'floorlamp', (-1.6, Y1 - 0.9, 1.6), 70, (1.0, 0.62, 0.32), 0.12)
    # --- west: kitchenette (base + upper cabinets, worktop, stove, fridge, tiles, pendant)
    wood = texmat('cab', 'kitchen_wood', scale=1.2, tint=(0.95, 0.92, 0.88))
    top = texmat('worktop', 'marble_01', scale=1.0)
    steel = M('steel', (0.62, 0.62, 0.63), rough=0.25); steel.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value = 1.0
    tiles = texmat('tiles', 'long_white_tiles', scale=1.6, tint=(0.8, 0.88, 0.9))
    box('backsplash', (X0 + 0.01, 0.0, 1.22), (0.02, 3.4, 0.6), tiles, bevel=0)
    cabinet_run(X0, -1.7, -0.3, 0.62, wood, top, steel)
    cabinet_run(X0, 0.3, 1.7, 0.62, wood, top, steel)
    prop('electric_stove', (X0 + 0.34, 0.0, 0), -90 + 180)
    box('hood', (X0 + 0.25, 0.0, 2.1), (0.5, 0.7, 0.18), steel, bevel=0.1)
    cabinet_run(X0, -1.7, -0.4, 0.35, wood, top, steel, height=0.7, upper=True, z0=1.6)
    cabinet_run(X0, 0.4, 1.7, 0.35, wood, top, steel, height=0.7, upper=True, z0=1.6)
    fridge = M('fridge', (0.85, 0.86, 0.86), rough=0.3)
    box('fridge', (X0 + 0.37, 2.15, 0.93), (0.72, 0.74, 1.86), fridge, bevel=0.04)
    box('fridge_gap', (X0 + 0.735, 2.15, 1.25), (0.01, 0.72, 0.01), metal, bevel=0)
    for z, hh in ((1.55, 0.4), (0.8, 0.5)):
        box('fridge_handle', (X0 + 0.76, 1.88, z), (0.03, 0.03, hh), steel, bevel=0.3)
    prop('vintage_microwave', (X0 + 0.3, 1.15, 0.94), -90 + 180, 0.5)
    prop('vintage_electric_kettle', (X0 + 0.3, -0.75, 0.94), 70)
    prop('bananas', (X0 + 0.3, 0.6, 0.94), 80, 0.7)
    prop('hamburger_buns', (X0 + 0.32, -1.3, 0.94), 95)
    prop('plastic_bottle_gallon', (X0 + 0.25, -1.55, 0.94), 0)
    prop('hanging_industrial_lamp', (X0 + 1.4, 0.0, H), 0, 0.85)
    light('POINT', 'pendant', (X0 + 1.4, 0.0, H - 1.2), 45, (1.0, 0.7, 0.42), 0.1)
    prop('bar_chair_round_01', (X0 + 1.0, -0.8, 0), 90); prop('bar_chair_round_01', (X0 + 1.0, 0.8, 0), 70)
    # --- east: TV wall (low cabinet, wall TV with a game on screen, console), bookshelf, plant
    tvcab = texmat('tvcab', 'kitchen_wood', scale=1.0, tint=(0.35, 0.25, 0.18))
    box('tv_unit', (X1 - 0.23, 0.0, 0.25), (0.45, 1.9, 0.5), tvcab, bevel=0.03)
    for yy in (-0.47, 0.47):
        box('tv_unit_door', (X1 - 0.455, yy, 0.25), (0.01, 0.9, 0.42), tvcab, bevel=0.1)
    box('tv', (X1 - 0.04, 0.0, 1.35), (0.05, 1.5, 0.86), M('tvbody', (0.02, 0.02, 0.022), rough=0.3), bevel=0.05)
    scr = bpy.data.materials.new('screen'); scr.use_nodes = True; sn = scr.node_tree.nodes; sl = scr.node_tree.links
    g = sn.new('ShaderNodeTexWave'); g.inputs['Scale'].default_value = 3; g.inputs['Distortion'].default_value = 6
    cr = sn.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].color = (0.05, 0.2, 0.8, 1); cr.color_ramp.elements[1].color = (0.9, 0.3, 0.9, 1)
    sl.new(g.outputs['Fac'], cr.inputs['Fac']); e = sn.new('ShaderNodeEmission'); e.inputs['Strength'].default_value = 2.5
    sl.new(cr.outputs['Color'], e.inputs['Color']); sl.new(e.outputs[0], sn['Material Output'].inputs[0])
    box('tv_screen', (X1 - 0.068, 0.0, 1.35), (0.004, 1.44, 0.8), scr, bevel=0)
    light('AREA', 'tvglow', (X1 - 0.2, 0.0, 1.35), 25, (0.45, 0.4, 1.0), 1.2, aim=(0, 0, 1.2))
    prop('gaming_console', (X1 - 0.25, -0.5, 0.5), -90)
    prop('boombox', (X1 - 0.22, 0.55, 0.5), -90, 0.6)
    prop('wooden_bookshelf_worn', (X1 - 0.3, 2.1, 0), 0)
    prop('book_encyclopedia_set_01', (X1 - 0.35, 1.85, 1.02), -90)
    prop('rubber_duck_toy', (X1 - 0.3, 2.3, 1.45), -120, 0.6)
    prop('potted_plant_01', (X1 - 0.4, -2.45, 0), 30)
    # --- south: front door, coat hooks, desk with laptop + lamp, pictures, clock
    door_m = M('door', (0.82, 0.8, 0.76), rough=0.45)
    box('door_leaf', (2.4, Y0 + 0.02, 1.05), (0.9, 0.045, 2.08), door_m, bevel=0.05)
    for dz in (0.5, 1.55):
        box('door_panel', (2.4, Y0 + 0.045, dz), (0.65, 0.01, 0.75 if dz < 1 else 0.85), door_m, bevel=0.15)
    cyl('knob', (2.08, Y0 + 0.08, 1.0), 0.03, 0.06, steel, rot=(math.pi / 2, 0, 0))
    for dx, w, hh, dz in ((-0.5, 0.08, 2.2, 1.1), (0.5, 0.08, 2.2, 1.1), (0, 1.08, 0.08, 2.16)):
        box('door_frame', (2.4 + dx, Y0 + 0.03, dz), (w, 0.06, hh), trim, bevel=0.2)
    for i in range(3):
        cyl('hook', (1.3 + 0.18 * i, Y0 + 0.04, 1.7), 0.012, 0.08, steel, rot=(math.pi / 2, 0, 0))
    desk = texmat('desk', 'kitchen_wood', scale=1.0, tint=(0.55, 0.4, 0.3))
    box('desk_top', (-1.2, Y0 + 0.35, 0.74), (1.3, 0.65, 0.04), desk, bevel=0.1)
    for dx in (-0.6, 0.6):
        for dy in (0.06, 0.62):
            box('desk_leg', (-1.2 + dx, Y0 + dy, 0.36), (0.04, 0.04, 0.72), metal, bevel=0.2)
    prop('classic_laptop', (-1.3, Y0 + 0.38, 0.76), 180, 0.75)
    prop('desk_lamp_arm_01', (-0.75, Y0 + 0.3, 0.76), 200)
    prop('modern_arm_chair_01', (-1.2, Y0 + 1.0, 0), 180 + 15)
    poster('poster_game', (-0.25, Y0 + 0.02, 1.7), 0.8, 180)
    poster('poster_pizza', (-2.4, Y0 + 0.02, 1.65), 0.7, 180)
    poster('poster_gym2', (X0 + 0.02, -2.4, 1.6), 0.6, 90)   # a gift from Brutus, hung by the kitchen
    prop('wall_clock', (0.6, Y0 + 0.03, 2.1), 180)
    prop('cardboard_box_01', (-2.95, Y0 + 0.4, 0), 10); prop('cardboard_box_01', (-2.9, Y0 + 0.45, 0.34), -15, 0.85)
    for i, (px, py, r) in enumerate(((1.0, -1.9, 20), (1.05, -1.88, 35), (-2.6, 2.4, -10))):
        pizza_box((px, py, 0.0 + 0.04 * (i == 1)), r)
    # light switch + outlets (small realism details)
    for x_, y_, z_, rz in ((1.8, Y0 + 0.01, 1.1, 0), (X1 - 0.01, 1.2, 0.3, 90), (-2.0, Y1 - 0.01, 0.3, 0), (X0 + 0.01, -1.0, 1.1, 90)):
        box('plate', (x_, y_, z_), (0.08, 0.012, 0.12) if rz == 0 else (0.012, 0.08, 0.12), trim, bevel=0.2)
    # --- ceiling: fan with light in the middle, recessed spots
    prop('ceiling_fan', (0.3, 1.8, H), 0, 0.9)   # behind the actors' marks: room for a jump with arms overhead
    light('POINT', 'fanlight', (0.3, 1.8, H - 0.55), 60, (1.0, 0.78, 0.55), 0.15)
    spot_m = emis('spot', (1.0, 0.85, 0.65), 6.0)
    for x_, y_ in ((-2.2, -1.8), (2.2, -1.8), (-2.2, 1.6)):
        cyl('spot', (x_, y_, H - 0.003), 0.05, 0.006, spot_m)
        light('SPOT', 'downlight', (x_, y_, H - 0.05), 60, (1.0, 0.8, 0.6), 0.05, aim=(x_, y_, 0), spot=70)
    # moonlight through the window + world
    light('AREA', 'moon', (0.3, Y1 + 2.5, 2.6), 500, (0.42, 0.58, 1.0), 2.0, aim=(0.3, 0.5, 0.8))
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (0.012, 0.018, 0.045, 1)
    return {'center': (0.3, 0.2), 'sofa': (0.3, Y1 - 0.7), 'kitchen': (X0 + 1.1, 0.0), 'door': (2.4, Y0 + 0.6), 'tv': (X1 - 1.2, 0.0),
            'bounds': (X0, X1, Y0, Y1, H)}


def gym():
    """Brutus's gym, IRON TEMPLE: 14 x 10 m, 4.5 m ceiling. N wall: power racks + neon sign. W wall: mirrors + dumbbell rack.
    S wall: treadmills + entrance. E wall: lockers, punching bag corner."""
    M = chars.mat; sc = bpy.context.scene
    X0, X1, Y0, Y1, H = -7.0, 7.0, -5.0, 5.0, 4.5
    brick = texmat('gymbrick', 'painted_brick', scale=0.7, tint=(0.5, 0.5, 0.52), nrm=0.8)
    conc = texmat('gymconc', 'concrete_wall_006', scale=0.4, tint=(0.55, 0.55, 0.58))
    rub = texmat('rubber', 'rubber_tiles', scale=0.6, tint=(0.8, 0.8, 0.82), rough_mul=1.0)
    ceilm = texmat('gymceil', 'brushed_concrete', scale=0.3, tint=(0.25, 0.25, 0.27))
    trim = M('gymtrim', (0.06, 0.06, 0.065), rough=0.5)
    walls = room(X0, X1, Y0, Y1, H, brick, rub, ceilm, trim, holes=[((4.5, Y0 - 0.075, 1.2), (1.8, 0.5, 2.4))])
    walls[3].data.materials[0] = conc
    steel = M('gymsteel', (0.55, 0.56, 0.58), rough=0.3); steel.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value = 1.0
    black = M('gymblack', (0.025, 0.025, 0.028), rough=0.45)
    red = M('gymred', (0.6, 0.04, 0.03), rough=0.5)
    rubber_b = M('bumper', (0.03, 0.03, 0.033), rough=0.7, bump=0.2)
    leather = texmat('leather', 'fabric_leather_02', scale=2.0, tint=(0.75, 0.18, 0.15))
    wood = texmat('platform', 'kitchen_wood', scale=0.6, tint=(0.45, 0.32, 0.22))
    # lifting platforms
    for px in (-2.6, 2.6):
        box('platform', (px, Y1 - 1.6, 0.02), (2.6, 2.6, 0.04), wood, bevel=0.1)
        for sx in (-1, 1):
            box('platform_mat', (px + sx * 1.0, Y1 - 1.6, 0.045), (0.6, 2.6, 0.012), rubber_b, bevel=0.1)

    def plate(loc, r, axis_rz=0.0, w=0.055, rim=None):
        o = cyl('plate', loc, r, w, rubber_b, rot=(0, math.pi / 2, math.radians(axis_rz)), verts=48)
        if rim: cyl('rim', loc, r * 0.45, w + 0.004, rim, rot=(0, math.pi / 2, math.radians(axis_rz)), verts=32)
        return o

    def barbell(cx, cy, z, rz=0.0, plates=((0.225, 2),), rim=None):
        c, s_ = math.cos(math.radians(rz)), math.sin(math.radians(rz))
        cyl('bar', (cx, cy, z), 0.014, 2.2, steel, rot=(0, math.pi / 2, math.radians(rz)), verts=16)
        for sd in (-1, 1):
            cyl('sleeve', (cx + sd * 0.86 * c, cy + sd * 0.86 * s_, z), 0.025, 0.42, steel, rot=(0, math.pi / 2, math.radians(rz)), verts=24)
            off = 0.72
            for r, n in plates:
                for _ in range(n):
                    plate((cx + sd * off * c, cy + sd * off * s_, z), r, rz, rim=rim); off += 0.06
    # power racks on the platforms, loaded bars on the J-hooks
    rims = (M('rimred', (0.7, 0.05, 0.04), rough=0.5), M('rimblue', (0.05, 0.2, 0.7), rough=0.5))
    for i, px in enumerate((-2.6, 2.6)):
        for dx in (-0.6, 0.6):
            for dy in (-0.55, 0.55):
                box('upright', (px + dx, Y1 - 1.9 + dy, 1.2), (0.075, 0.075, 2.4), black, bevel=0.1)
                for hz in [0.4 + 0.08 * k for k in range(22)]:
                    box('hole', (px + dx, Y1 - 1.9 + dy - 0.038, hz), (0.02, 0.003, 0.02), steel, bevel=0)
            box('top_x', (px + dx, Y1 - 1.9, 2.4), (0.075, 1.18, 0.075), black, bevel=0.1)
        for dy in (-0.55, 0.55):
            box('top_y', (px, Y1 - 1.9 + dy, 2.4), (1.28, 0.075, 0.075), black, bevel=0.1)
            box('safety', (px, Y1 - 1.9 + dy, 0.75), (1.4, 0.05, 0.05), steel, bevel=0.1)
        for dx in (-0.6, 0.6):
            box('jhook', (px + dx, Y1 - 1.9 - 0.62, 1.42), (0.06, 0.12, 0.05), steel, bevel=0.2)
        barbell(px, Y1 - 2.45, 1.48, 0, plates=((0.225, 2), (0.17, 1)), rim=rims[i])
        box('pullup', (px, Y1 - 1.9 - 0.55, 2.38), (1.3, 0.035, 0.035), steel, bevel=0.2)
    # plate trees
    for px in (-5.2, 5.2):
        cyl('tree_post', (px, Y1 - 0.8, 0.6), 0.03, 1.2, black); box('tree_base', (px, Y1 - 0.8, 0.03), (0.7, 0.7, 0.06), black, bevel=0.1)
        for k, (r, z) in enumerate(((0.225, 0.3), (0.225, 0.3), (0.17, 0.7), (0.12, 1.0))):
            for sd in (-1, 1):
                plate((px + sd * (0.12 + 0.06 * (k % 2)), Y1 - 0.8, z + 0.25), r)
    # neon sign on the north wall
    neon = emis('neon', (1.0, 0.12, 0.08), 12.0)
    text('IRON TEMPLE', (0, Y1 - 0.03, 3.45), 0.62, neon, rz=0, extrude=0.015)
    light('AREA', 'neonglow', (0, Y1 - 0.4, 3.45), 120, (1.0, 0.15, 0.1), 3.5, aim=(0, 0, 2.5))
    poster('poster_gym', (-5.2, Y1 - 0.02, 2.0), 0.9, 180 + 180)
    poster('poster_gym2', (5.2, Y1 - 0.02, 2.0), 0.9, 0)
    # west: mirror wall + dumbbell rack + benches
    mirror = M('mirror', (0.9, 0.9, 0.9), rough=0.02); mirror.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value = 1.0
    for k in range(5):
        yc = Y0 + 1.2 + k * 1.9
        box('mirror', (X0 + 0.02, yc, 1.45), (0.01, 1.85, 2.3), mirror, bevel=0)
        box('mirror_frame', (X0 + 0.015, yc + 0.94, 1.45), (0.02, 0.03, 2.32), black, bevel=0)
    box('rack_low', (X0 + 0.55, 0.0, 0.32), (0.55, 4.2, 0.04), black, bevel=0.1)
    box('rack_high', (X0 + 0.45, 0.0, 0.72), (0.4, 4.2, 0.04), black, bevel=0.1)
    for yy in (-2.05, 0, 2.05):
        box('rack_leg', (X0 + 0.5, yy, 0.38), (0.5, 0.06, 0.76), black, bevel=0.1)
    for tier, z, xo in ((0, 0.36, X0 + 0.55), (1, 0.76, X0 + 0.45)):
        for k in range(10):
            yc = -1.9 + k * 0.42; size = 0.07 + 0.012 * (k + tier * 10) * 0.5
            for sd in (-1, 1):   # hex dumbbell: two hex heads + handle, lying along x
                cyl('db_head', (xo + sd * 0.11, yc, z + size), size, 0.07, black, rot=(0, math.pi / 2, 0), verts=6)
            cyl('db_handle', (xo, yc, z + size), 0.016, 0.16, steel, rot=(0, math.pi / 2, 0), verts=12)
    for k, yy in enumerate((-3.2, 3.2)):
        bx = X0 + 2.0
        box('bench_pad', (bx, yy, 0.44), (1.2, 0.3, 0.07), leather, bevel=0.35)
        box('bench_frame', (bx, yy, 0.22), (1.1, 0.08, 0.06), black, bevel=0.2)
        for dx in (-0.5, 0.5):
            box('bench_foot', (bx + dx, yy, 0.03), (0.08, 0.45, 0.06), black, bevel=0.2); box('bench_post', (bx + dx * 0.9, yy, 0.22), (0.06, 0.06, 0.38), black, bevel=0.2)
    for k in range(6):   # kettlebells
        kx, ky = X0 + 1.2, -4.0 + k * 0.3; r = 0.09 + 0.012 * k
        bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=(kx, ky, r)); kb = bpy.context.object; kb.data.materials.append(black)
        [setattr(p, 'use_smooth', True) for p in kb.data.polygons]
        bpy.ops.mesh.primitive_torus_add(major_radius=r * 0.65, minor_radius=0.014, location=(kx, ky, 2 * r + r * 0.4), rotation=(0, math.pi / 2, 0))
        hb = bpy.context.object; hb.data.materials.append(black); [setattr(p, 'use_smooth', True) for p in hb.data.polygons]
    # south: treadmills facing the wall, entrance door, reception corner
    screen = emis('tmscreen', (0.2, 0.7, 1.0), 3.0)
    for k in range(4):
        tx = -5.0 + k * 1.6; ty = Y0 + 1.6
        box('tm_deck', (tx, ty, 0.12), (0.8, 1.9, 0.18), black, bevel=0.2)
        box('tm_belt', (tx, ty + 0.05, 0.215), (0.55, 1.6, 0.012), M('belt', (0.05, 0.05, 0.05), rough=0.9, bump=0.5), bevel=0)
        for sx in (-1, 1):
            box('tm_post', (tx + sx * 0.36, ty - 0.8, 0.75), (0.06, 0.08, 1.2), steel, bevel=0.2)
            box('tm_rail', (tx + sx * 0.36, ty - 0.55, 1.05), (0.04, 0.5, 0.04), steel, bevel=0.3)
        box('tm_console', (tx, ty - 0.82, 1.38), (0.78, 0.18, 0.3), black, bevel=0.2, rot=(math.radians(-25), 0, 0))
        box('tm_screen', (tx, ty - 0.74, 1.4), (0.36, 0.01, 0.18), screen, bevel=0, rot=(math.radians(-25), 0, 0))
    glass = M('doorglass', (0.6, 0.7, 0.75), rough=0.05); gp = glass.node_tree.nodes['Principled BSDF']
    gp.inputs['Transmission Weight'].default_value = 0.6; gp.inputs['Alpha'].default_value = 0.6
    for dx in (-0.45, 0.45):
        box('door_glass', (4.5 + dx, Y0 + 0.01, 1.2), (0.86, 0.02, 2.36), glass, bevel=0)
        box('door_bar', (4.5 + dx * 0.4, Y0 + 0.07, 1.05), (0.5, 0.03, 0.03), steel, bevel=0.3)
    for dx, w_, h_, z_ in ((-0.92, 0.06, 2.42, 1.21), (0.92, 0.06, 2.42, 1.21), (0, 1.9, 0.06, 2.42), (0, 0.04, 2.4, 1.2)):
        box('door_frame', (4.5 + dx, Y0 + 0.02, z_), (w_, 0.08, h_), black, bevel=0.2)
    desk = texmat('recdesk', 'kitchen_wood', scale=0.8, tint=(0.3, 0.22, 0.16))
    box('reception', (5.7, Y0 + 1.9, 0.55), (1.8, 0.6, 1.1), desk, bevel=0.03)
    box('reception_top', (5.7, Y0 + 1.9, 1.12), (1.9, 0.7, 0.04), black, bevel=0.2)
    prop('classic_laptop', (5.6, Y0 + 1.85, 1.14), 180, 0.7)
    prop('WetFloorSign_01', (3.2, Y0 + 1.0, 0), 30)
    prop('wall_clock', (0.0, Y0 + 0.03, 3.0), 180, 1.3)
    poster('poster_gym', (1.6, Y0 + 0.02, 2.2), 1.1, 180)
    # east: lockers, bench, water cooler, punching bag, towel rack, extinguisher
    lockm = M('locker', (0.12, 0.22, 0.35), rough=0.4); lockm.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value = 0.6
    for k in range(8):
        ly = -2.2 + k * 0.42
        box('locker', (X1 - 0.25, ly, 0.95), (0.48, 0.4, 1.9), lockm, bevel=0.03)
        for v in range(4):
            box('vent', (X1 - 0.49, ly, 1.6 + v * 0.04), (0.005, 0.22, 0.012), black, bevel=0)
        box('lock_handle', (X1 - 0.5, ly + 0.13, 1.1), (0.02, 0.03, 0.08), steel, bevel=0.3)
    box('locker_bench', (X1 - 1.0, -0.6, 0.44), (0.35, 2.4, 0.05), desk, bevel=0.2)
    for yy in (-1.6, 0.4):
        box('lb_leg', (X1 - 1.0, yy, 0.21), (0.3, 0.05, 0.42), black, bevel=0.2)
    box('cooler', (X1 - 0.3, 2.3, 0.55), (0.35, 0.35, 1.1), M('cooler', (0.85, 0.86, 0.88), rough=0.35), bevel=0.08)
    bottle = M('bottle', (0.3, 0.55, 0.9), rough=0.05); bp = bottle.node_tree.nodes['Principled BSDF']; bp.inputs['Transmission Weight'].default_value = 0.8
    cyl('cooler_bottle', (X1 - 0.3, 2.3, 1.32), 0.13, 0.42, bottle)
    cyl('bag_chain', (5.6, 3.6, H - 0.4), 0.008, 0.8, steel); cyl('bag', (5.6, 3.6, 2.6), 0.18, 1.1, red, verts=32)
    prop('worn_metal_rack', (X1 - 0.35, 3.6, 0), 90 + 180)
    towel = M('towel', (0.92, 0.92, 0.9), rough=0.95, bump=0.6, sheen=0.5)
    for k in range(4):
        box('towel', (X1 - 0.35, 3.6, 0.42 + 0.42 * (k % 2) + 0.03 * k), (0.4, 0.5, 0.08), towel, bevel=0.4)
    prop('korean_fire_extinguisher_01', (X1 - 0.2, -3.3, 0), -90)
    prop('fire_alarm', (X1 - 0.02, -3.3, 1.5), -90)
    prop('metal_trash_can', (X1 - 0.6, -4.4, 0), 90, 0.6)
    # ceiling: ducts, industrial pendants, fluorescent panels
    duct = M('duct', (0.62, 0.63, 0.64), rough=0.35); duct.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value = 1.0
    for dy in (0.9, -2.3):   # spiral ducts running the length of the room, with seams and hangers
        cyl('duct', (0.0, dy, H - 0.55), 0.3, X1 - X0, duct, rot=(0, math.pi / 2, 0), verts=40)
        for k in range(int(X1 - X0) + 1):
            xx = X0 + k * 1.0
            cyl('seam', (xx, dy, H - 0.55), 0.305, 0.03, duct, rot=(0, math.pi / 2, 0), verts=40)
            if k % 3 == 1:
                box('hanger', (xx, dy, H - 0.12), (0.02, 0.66, 0.02), black, bevel=0); box('rod', (xx, dy + 0.33, H - 0.4), (0.012, 0.012, 0.56), black, bevel=0)
                box('rod', (xx, dy - 0.33, H - 0.4), (0.012, 0.012, 0.56), black, bevel=0)
        for dx in (-4.0, 0.0, 4.0):
            box('diffuser', (dx, dy, H - 0.88), (0.35, 0.35, 0.08), duct, bevel=0.2)
    for x_ in (-4.5, -1.5, 1.5, 4.5):
        for y_ in (-1.0, 2.6):
            prop('hanging_industrial_lamp', (x_, y_, H), 0, 1.0)
            light('POINT', 'pend', (x_, y_, H - 1.3), 450, (1.0, 0.88, 0.72), 0.12)
    for x_ in (-4.5, 0, 4.5):
        prop('mounted_fluorescent_lights', (x_, -3.6, H - 0.02), 0, 1.4)
        light('AREA', 'fluo', (x_, -3.6, H - 0.06), 500, (0.85, 0.92, 1.0), 1.0, aim=(x_, -3.6, 0))
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (0.03, 0.03, 0.035, 1)
    light('AREA', 'skyfill', (0, 0, H - 0.3), 900, (0.9, 0.93, 1.0), 8.0, aim=(0, 0, 0))   # bounce from the ceiling
    return {'center': (0.0, 0.0), 'rack': (2.6, Y1 - 2.9), 'mirror': (X0 + 1.6, 0.0), 'treadmill': (-3.4, Y0 + 2.8), 'lockers': (X1 - 1.6, 0.0),
            'bounds': (X0, X1, Y0, Y1, H)}


def hdri_world(name, strength=0.3, rot=0.0):
    sc = bpy.context.scene; w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; nt = w.node_tree
    env = nt.nodes.new('ShaderNodeTexEnvironment')
    env.image = bpy.data.images.load(os.path.join(os.path.dirname(MODELDIR), 'hdri', f'{name}_2k.hdr'), check_existing=True)
    tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value[2] = math.radians(rot)
    nt.links.new(tc.outputs['Generated'], mp.inputs['Vector']); nt.links.new(mp.outputs['Vector'], env.inputs['Vector'])
    bg = nt.nodes['Background']; nt.links.new(env.outputs['Color'], bg.inputs['Color']); bg.inputs['Strength'].default_value = strength


def night_sky():
    sc = bpy.context.scene; w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; nt = w.node_tree; N = nt.nodes; L = nt.links
    tc = N.new('ShaderNodeTexCoord'); sep = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Generated'], sep.inputs[0])
    cr = N.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].color = (0.05, 0.035, 0.06, 1); cr.color_ramp.elements[1].color = (0.004, 0.008, 0.03, 1)
    cr.color_ramp.elements[0].position = 0.5; cr.color_ramp.elements[1].position = 0.75
    L.new(sep.outputs['Z'], cr.inputs['Fac'])
    st = N.new('ShaderNodeTexVoronoi'); st.inputs['Scale'].default_value = 400
    th = N.new('ShaderNodeMath'); th.operation = 'LESS_THAN'; th.inputs[1].default_value = 0.035; L.new(st.outputs['Distance'], th.inputs[0])
    mx = N.new('ShaderNodeMath'); mx.operation = 'MULTIPLY_ADD'; L.new(th.outputs[0], mx.inputs[0]); mx.inputs[1].default_value = 0.6
    add = N.new('ShaderNodeMix'); add.data_type = 'RGBA'; add.blend_type = 'ADD'
    A = next(k for k in add.inputs if k.name == 'A' and k.type == 'RGBA'); B = next(k for k in add.inputs if k.name == 'B' and k.type == 'RGBA')
    R = next(k for k in add.outputs if k.name == 'Result' and k.type == 'RGBA')
    L.new(cr.outputs['Color'], A); L.new(th.outputs[0], B); add.inputs['Factor'].default_value = 0.4
    L.new(R, N['Background'].inputs['Color']); N['Background'].inputs['Strength'].default_value = 1.0


def glassmat(name, img, strength, axis='x', flip=False, tint=(1, 1, 1)):
    """Window glass showing an interior image (assets/generated) as emission, with dark glossy reflections on top.
    The image is mapped by the object's Generated coordinates: axis 'x' for facades along X, 'y' for facades along Y,
    'top' for horizontal glass (u = X, v = Y)."""
    key = '%s_%s%s' % (name, axis, '_f' if flip else '')
    if key in bpy.data.materials: return bpy.data.materials[key]
    m = bpy.data.materials.new(key); m.use_nodes = True; nt = m.node_tree; bs = nt.nodes['Principled BSDF']
    bs.inputs['Base Color'].default_value = (0.005, 0.006, 0.008, 1); bs.inputs['Roughness'].default_value = 0.04
    tc = nt.nodes.new('ShaderNodeTexCoord'); sp = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Generated'], sp.inputs[0])
    cb = nt.nodes.new('ShaderNodeCombineXYZ'); u = sp.outputs['Y' if axis == 'y' else 'X']
    if flip:
        inv = nt.nodes.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1.0; nt.links.new(u, inv.inputs[1]); u = inv.outputs[0]
    nt.links.new(u, cb.inputs['X']); nt.links.new(sp.outputs['Y' if axis == 'top' else 'Z'], cb.inputs['Y'])
    t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(os.path.join(GENDIR, img + '.png'), check_existing=True)
    t.extension = 'EXTEND'; nt.links.new(cb.outputs[0], t.inputs[0])
    mul = nt.nodes.new('ShaderNodeMix'); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'; mul.inputs['Factor'].default_value = 1.0
    nt.links.new(t.outputs['Color'], mul.inputs[6]); mul.inputs[7].default_value = (*tint, 1)
    nt.links.new(mul.outputs[2], bs.inputs['Emission Color']); bs.inputs['Emission Strength'].default_value = strength
    return m


def building(x0, width, floors, side, wall_m, rnd, shop=True, end=0, depth=8.0, front=6.0):
    """One procedural street building. side=+1: north row (facade at y=front, facing -Y); -1: south row (facing +Y).
    end=+-1: a cross-row building at x=+-(42) facing back down the street (x0 then runs along Y)."""
    M = chars.mat
    FH = 3.1; G = 3.6; H = G + floors * FH + 0.5
    frame_m = bpy.data.materials.get('winframe') or M('winframe', (0.12, 0.1, 0.09), rough=0.5)
    stone = bpy.data.materials.get('stonetrim') or texmat('stonetrim', 'brushed_concrete', scale=0.6, tint=(0.5, 0.47, 0.43))
    dark = bpy.data.materials.get('wingl_dark') or M('wingl_dark', (0.01, 0.012, 0.018), rough=0.05)
    ax = 'x' if end == 0 else 'y'; fl = (side == -1) if end == 0 else (end == 1)
    lit = [[glassmat('win_warm%d' % v, 'win_warm%d' % v, 2.2, ax, fl) for v in range(3)],
           [glassmat('win_cool%d' % v, 'win_cool%d' % v, 1.4, ax, fl) for v in range(2)],
           [glassmat('win_tv%d' % v, 'win_tv%d' % v, 1.6, ax, fl) for v in range(3)]]
    dark = glassmat('win_dark', 'win_warm1', 0.04, ax, fl)
    metal = bpy.data.materials.get('blackmetal') or M('blackmetal', (0.04, 0.04, 0.045), rough=0.35)
    objs = []

    def B(name, u, v, z, du, dv, dz, m, bevel=0.0):
        # u: along the facade, v: outward from the facade (towards the street), in local terms -> world
        if end == 0:
            loc = (u, side * (front - v) if side == 1 else -(front - v), z); dim = (du, dv, dz)
        else:
            loc = (end * (42.0 - v), u, z); dim = (dv, du, dz)
        o = box(name, loc, dim, m, bevel=bevel); objs.append(o); return o
    cu = x0 + width / 2
    B('bld', cu, -depth / 2, H / 2, width - 0.02, depth, H, wall_m)
    B('pilaster', x0 + 0.15, 0.06, H / 2, 0.3, 0.12, H, stone)
    B('cornice', cu, 0.18, H - 0.25, width, 0.36, 0.3, stone, bevel=0.2)
    B('cornice2', cu, 0.1, H - 0.55, width, 0.2, 0.12, stone, bevel=0.2)
    B('groundband', cu, 0.08, G, width, 0.16, 0.22, stone, bevel=0.2)
    n = max(2, int((width - 0.6) / 1.75)); step = (width - 0.6) / n
    for f in range(floors):
        zc = G + 0.25 + f * FH + 1.45
        for k in range(n):
            u = x0 + 0.3 + step * (k + 0.5)
            r = rnd.random(); gm = rnd.choice(lit[0]) if r < 0.3 else rnd.choice(lit[1]) if r < 0.38 else rnd.choice(lit[2]) if r < 0.43 else dark
            B('glass', u, 0.005, zc, 0.95, 0.01, 1.55, gm)
            for du, dz, w_, h_ in ((-0.5, 0, 0.07, 1.65), (0.5, 0, 0.07, 1.65), (0, 0.8, 1.07, 0.07), (0, -0.8, 1.07, 0.07), (0, 0.2, 0.95, 0.05), (0, 0, 0.05, 1.55)):
                B('wframe', u + du, 0.03, zc + dz, w_, 0.06, h_, frame_m)
            B('sill', u, 0.08, zc - 0.88, 1.2, 0.16, 0.07, stone, bevel=0.2)
            B('lintel', u, 0.05, zc + 0.95, 1.2, 0.1, 0.16, stone, bevel=0.1)
            if gm in lit[0] and rnd.random() < 0.5:   # curtain behind a lit window
                B('curt', u - 0.3, -0.04, zc + 0.1, 0.35, 0.01, 1.3, bpy.data.materials.get('wincurt') or M('wincurt', (0.6, 0.25, 0.15), rough=0.9))
    if end == 0 and floors >= 4 and rnd.random() < 0.5:   # fire escape
        fx = x0 + width * 0.3
        for f in range(1, floors):
            z = G + 0.25 + f * FH
            B('fe_platform', fx, 0.55, z, 2.6, 1.0, 0.04, metal)
            B('fe_rail', fx, 1.03, z + 0.5, 2.6, 0.03, 0.03, metal); B('fe_rail', fx, 1.03, z + 0.95, 2.6, 0.03, 0.03, metal)
            for du in (-1.3, -0.65, 0, 0.65, 1.3):
                B('fe_post', fx + du, 1.03, z + 0.5, 0.025, 0.025, 1.0, metal)
            ld = B('fe_ladder', fx + 0.6, 0.55, z - FH / 2, 0.5, 0.06, FH * 1.05, metal)
            ld.rotation_euler = (0, math.radians(32), 0) if end == 0 else (math.radians(32), 0, 0)
    if end == 0:
        B('downpipe', x0 + width - 0.25, 0.08, H / 2, 0.1, 0.1, H, metal)
        if rnd.random() < 0.6:
            u = x0 + 1.0 + rnd.random() * (width - 2.0); z = G + 0.25 + rnd.randint(0, floors - 1) * FH + 0.4
            o = prop('exterior_aircon_unit', (u, side * (front - 0.25) if side == 1 else -(front - 0.25), z), 0 if side == 1 else 180, 0.45); objs.append(o)
    # ground floor: shopfront (warm window or roller shutter) + entrance door
    if shop:
        r = rnd.random(); u = cu - 0.6
        if r < 0.5:
            sk = rnd.choice(('market', 'laundry', 'barber', 'bar'))
            B('shopglass', u, 0.01, 1.9, min(4.0, width - 2.4), 0.02, 2.2, glassmat('shop_' + sk, 'shop_' + sk, 0.75, ax, fl))
            for dd in (-0.5, 0.5): B('shopmull', u + dd * (min(4.0, width - 2.4) + 0.05), 0.04, 1.9, 0.08, 0.08, 2.3, frame_m)
            B('shopframe', u, 0.04, 3.05, min(4.0, width - 2.4) + 0.1, 0.08, 0.1, frame_m)
        else:
            B('shutter_box', u, 0.15, 3.25, 3.2, 0.3, 0.35, metal)
            sh = bpy.data.materials.get('shutter') or texmat('shutter', 'painted_metal_shutter', scale=0.8)
            B('shutter', u, 0.04, 1.65, 3.1, 0.04, 3.0, sh)
    B('door', x0 + width - 1.0, 0.02, 1.25, 1.1, 0.04, 2.3, frame_m, bevel=0.05)
    B('door_lintel', x0 + width - 1.0, 0.08, 2.5, 1.4, 0.16, 0.18, stone, bevel=0.2)
    B('step', x0 + width - 1.0, 0.25, 0.2, 1.5, 0.5, 0.12, stone, bevel=0.2)
    return objs


def street():
    """Night downtown street: 6 m road along X, sidewalks, apartment facades on both sides (N faces -Y, S faces +Y),
    street lamps, a pizzeria with a neon sign, hydrant, bins, utility boxes, parked covered car, manholes, a rat."""
    M = chars.mat
    asphalt = texmat('asphalt', 'asphalt_02', scale=0.25, tint=(0.6, 0.6, 0.62), rough_mul=0.55)
    walk = texmat('sidewalk', 'concrete_pavement', scale=0.35, tint=(0.75, 0.74, 0.72))
    curb_m = texmat('curb', 'brushed_concrete', scale=0.5, tint=(0.7, 0.7, 0.7))
    L = 110.0
    box('road', (0, 0, -0.05), (L, 6.0, 0.1), asphalt, bevel=0)
    for sy in (1, -1):
        box('sidewalk', (0, sy * 4.6, 0.07), (L, 3.2, 0.14), walk, bevel=0)
        box('curb', (0, sy * 3.05, 0.075), (L, 0.18, 0.15), curb_m, bevel=0.2)
        box('gutter', (0, sy * 2.85, 0.002), (L, 0.25, 0.004), M('gutter', (0.03, 0.03, 0.03), rough=0.2), bevel=0)
    paint = M('roadpaint', (0.85, 0.8, 0.55), rough=0.6)
    for k in range(-25, 26):
        box('dash', (k * 4.0, 0, 0.002), (2.0, 0.12, 0.004), paint, bevel=0)
    zebra = M('zebra', (0.9, 0.9, 0.88), rough=0.6)
    for k in range(7):
        box('zebra', (9.0, -2.4 + k * 0.8, 0.003), (2.6, 0.45, 0.006), zebra, bevel=0)
    # buildings on both sides + cross rows closing both ends of the street
    rnd = random.Random(21)
    bricks = [texmat('brickA', 'red_brick_03', scale=0.5, tint=(0.85, 0.7, 0.62)), texmat('brickB', 'worn_brick_wall', scale=0.5, tint=(0.8, 0.75, 0.7)),
              texmat('brickC', 'painted_brick', scale=0.5, tint=(0.62, 0.68, 0.6)), texmat('brickD', 'red_brick_03', scale=0.5, tint=(0.5, 0.38, 0.32))]
    for side in (1, -1):
        x = -40.0
        while x < 40.0:
            w_ = rnd.choice((6.0, 7.5, 9.0, 10.5))
            if side == 1 and x < -2.0 < x + w_: w_ = max(w_, -2.0 - x + 4.0)    # keep the pizzeria inside one building
            building(x, w_, rnd.randint(3, 6), side, rnd.choice(bricks), rnd, shop=not (side == 1 and x < -2.0 < x + w_))
            x += w_
    for ex in (-1, 1):
        y = -26.0
        while y < 26.0:
            w_ = rnd.choice((7.5, 9.0, 10.5)); building(y, w_, rnd.randint(4, 7), 0, rnd.choice(bricks), rnd, end=ex); y += w_
    # pizzeria shopfront on the north side: neon sign, warm window, roller shutter next door
    sign = bpy.data.materials.new('pizzasign'); sign.use_nodes = True; nt = sign.node_tree
    t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(os.path.join(GENDIR, 'sign_pizzeria.png'), check_existing=True)
    e = nt.nodes.new('ShaderNodeEmission'); e.inputs['Strength'].default_value = 3.0
    nt.links.new(t.outputs['Color'], e.inputs['Color']); nt.links.new(e.outputs[0], nt.nodes['Material Output'].inputs[0])
    bpy.ops.mesh.primitive_plane_add(size=1); sg = bpy.context.object; sg.scale = (3.3, 0.83, 1); sg.rotation_euler = (math.radians(90), 0, 0)
    bpy.ops.object.transform_apply(rotation=True, scale=True); sg.location = (-2.0, 5.86, 3.25); sg.data.materials.append(sign)
    box('sign_box', (-2.0, 5.93, 3.25), (3.45, 0.12, 0.95), M('signbox', (0.05, 0.03, 0.03), rough=0.4), bevel=0.1)
    light('AREA', 'signglow', (-2.0, 5.4, 3.0), 160, (1.0, 0.7, 0.35), 3.0, aim=(-2.0, 3.0, 0.5))
    box('shop_window', (-2.0, 5.985, 1.45), (3.4, 0.03, 1.9), glassmat('shop_pizzeria', 'shop_pizzeria', 2.0, 'x'), bevel=0)
    for dx in (-1.75, 1.75, 0.0):
        box('shop_mullion', (-2.0 + dx, 5.96, 1.45), (0.08, 0.06, 1.95), M('shopframe', (0.08, 0.05, 0.03), rough=0.4), bevel=0.2)
    light('AREA', 'shoplight', (-2.0, 5.6, 1.6), 260, (1.0, 0.68, 0.38), 3.0, aim=(-2.0, 2.0, 0.2))
    awning = M('awning', (0.55, 0.06, 0.05), rough=0.8, bump=0.3, sheen=0.4)
    box('awning', (-2.0, 5.55, 2.65), (3.9, 1.1, 0.04), awning, bevel=0.1, rot=(math.radians(-18), 0, 0))

    # street furniture
    for k, lx in enumerate((-16.0, -6.0, 4.0, 14.0)):
        prop('street_lamp_01', (lx, 3.45, 0.14), 180)
        light('POINT', 'lamp', (lx, 3.3, 3.75), 300, (1.0, 0.6, 0.28), 0.15)
        prop('street_lamp_01', (lx + 5.0, -3.45, 0.14), 0)
        light('POINT', 'lamp', (lx + 5.0, -3.3, 3.75), 300, (1.0, 0.6, 0.28), 0.15)
    prop('fire_hydrant', (1.3, 3.55, 0.14), 180, 0.5)
    prop('metal_trash_can', (6.5, 5.6, 0.14), 0, 0.7)
    prop('utility_box_01', (-7.5, 5.7, 0.14), 0); prop('utility_box_02', (10.5, -5.7, 0.14), 180)
    prop('covered_car', (-11.0, 2.0, 0.0), 90)
    prop('concrete_road_barrier', (16.0, 2.2, 0.0), 0)
    prop('water_manhole_cover', (2.0, -0.8, 0.0), 0); prop('water_manhole_cover', (-14.0, 1.0, 0.0), 0)
    prop('Barrel_01', (7.4, 5.7, 0.14), 0)
    prop('cardboard_box_01', (7.0, 5.0, 0.14), 25); prop('cardboard_box_01', (7.3, 5.2, 0.48), -10, 0.8)
    prop('street_rat', (6.2, 5.0, 0.14), 60, 1.6)
    prop('modular_street_seating', (-14.0, -4.9, 0.14), 180, 0.7)
    prop('exterior_aircon_unit', (5.5, 5.8, 4.2), 0, 0.6)
    prop('security_camera_01', (2.5, 5.85, 3.0), 0)
    for k in range(3):
        pizza_box((7.8 + 0.02 * k, 5.6, 0.14 + 0.04 * k), 10 * k)
    # puddles: irregular wet patches (glossy core inside a damp, darker rim) instead of hard black discs
    wet = M('puddle', (0.045, 0.045, 0.05), rough=0.05); damp = M('damp', (0.06, 0.058, 0.06), rough=0.35)
    prnd = random.Random(7)
    for px, py, sx, sy in ((-1.5, 1.6, 2.0, 0.9), (4.0, -1.2, 1.3, 0.6), (-8.0, 0.6, 2.6, 1.1)):
        ph = [prnd.uniform(0, 6.28) for _ in range(3)]
        for k, (mm, sc_, zz) in enumerate(((damp, 1.18, 0.002), (wet, 1.0, 0.0035))):
            vs = [(px, py, zz)]
            for i in range(48):
                a = 2 * math.pi * i / 48
                r = sc_ * (1 + 0.22 * math.sin(3 * a + ph[0]) + 0.12 * math.sin(5 * a + ph[1]) + 0.06 * math.sin(9 * a + ph[2]))
                vs.append((px + sx * r * math.cos(a), py + sy * r * math.sin(a), zz))
            _obj('puddle%d' % k, vs, [(0, 1 + i, 1 + (i + 1) % 48) for i in range(48)], (0, 0, 0), (0, 0, 0), mm, False)
    night_sky()
    light('SUN', 'moon', (0, 0, 20), 0.15, (0.55, 0.65, 1.0), 0.02).rotation_euler = (math.radians(50), 0, math.radians(30))
    return {'center': (0.0, 2.0), 'pizzeria': (-2.0, 4.6), 'alley': (6.8, 4.5), 'crosswalk': (9.0, 0.0), 'bounds': (-10.0, 10.0, -6.0, 6.0, 7.0)}


def checker_floor(name, a, b, tile=0.3, rough=0.22):
    """Classic checkerboard tile floor (procedural, glossy) with faint grout and smudge variation."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; L = nt.links; p = N['Principled BSDF']
    tc = N.new('ShaderNodeTexCoord'); ck = N.new('ShaderNodeTexChecker'); ck.inputs['Scale'].default_value = 1.0 / tile
    ck.inputs['Color1'].default_value = (*a, 1); ck.inputs['Color2'].default_value = (*b, 1)
    L.new(tc.outputs['Object'], ck.inputs['Vector']); L.new(ck.outputs['Color'], p.inputs['Base Color'])
    ns = N.new('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value = 3.0; L.new(tc.outputs['Object'], ns.inputs['Vector'])
    mr = N.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value = rough * 0.6; mr.inputs['To Max'].default_value = rough * 1.8
    L.new(ns.outputs['Fac'], mr.inputs['Value']); L.new(mr.outputs['Result'], p.inputs['Roughness'])
    return m


def pizza_pie(loc, r=0.2, rz=0.0):
    """A whole pizza: crust ring, cheese, pepperoni."""
    M = chars.mat
    crust = bpy.data.materials.get('crust') or M('crust', (0.78, 0.5, 0.22), rough=0.75, bump=0.5)
    cheese = bpy.data.materials.get('cheese') or M('cheese', (0.98, 0.78, 0.32), rough=0.45, sss=0.2)
    pep = bpy.data.materials.get('pep') or M('pep', (0.62, 0.1, 0.06), rough=0.5)
    bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=0.018, location=(loc[0], loc[1], loc[2] + 0.014)); t = bpy.context.object
    t.scale = (1, 1, 0.8); t.data.materials.append(crust); [setattr(p, 'use_smooth', True) for p in t.data.polygons]
    ch = cyl('cheese', (loc[0], loc[1], loc[2] + 0.012), r - 0.004, 0.014, cheese, verts=40)
    rnd = random.Random(int(loc[0] * 100 + loc[1] * 10)); parts = [ch]
    for k in range(9):
        a = rnd.uniform(0, 6.28); d = rnd.uniform(0.0, r - 0.05)
        parts.append(cyl('pep', (loc[0] + d * math.cos(a), loc[1] + d * math.sin(a), loc[2] + 0.0195), 0.022, 0.004, pep, verts=16))
    group(t, parts); t['loose'] = 1
    return t


def pizzeria():
    """Tony's Pizza, inside. 9 x 7 m, 3.2 m ceiling. Camera usually looks north (+Y).
    N: counter (pizza on a stand, register, boxes), brick wood-fired oven glowing, chalk menus, wine shelf, pendants.
    E: two red booths with checkered tables. W: entrance door + street window. S: wine barrel, plant, posters, neon OPEN.
    Black/cream checker floor, brick wainscot, cream plaster, dark wood beams."""
    M = chars.mat; sc = bpy.context.scene
    X0, X1, Y0, Y1, H = -4.5, 4.5, -3.5, 3.5, 3.2
    plaster = texmat('pz_plaster', 'painted_plaster_wall', scale=0.6, tint=(0.86, 0.74, 0.56), nrm=0.5)
    floor = checker_floor('pz_floor', (0.86, 0.82, 0.72), (0.05, 0.05, 0.05))
    ceil = texmat('pz_ceil', 'white_plaster_02', scale=0.5, tint=(0.55, 0.45, 0.36))
    wood = texmat('pz_wood', 'kitchen_wood', scale=1.0, tint=(0.42, 0.26, 0.15))
    brick = texmat('pz_brick', 'red_brick_03', scale=0.7, tint=(0.95, 0.8, 0.75))
    room(X0, X1, Y0, Y1, H, plaster, floor, ceil, wood, holes=[((X0 - 0.075, -1.6, 1.1), (0.5, 1.0, 2.2)), ((X0 - 0.075, 1.0, 1.6), (0.5, 2.2, 1.5))])
    # brick wainscot (1.1 m) on every wall + wood cap
    for nm, loc, dim in (('wn', (0, Y1 - 0.03, 0.55), (X1 - X0, 0.06, 1.1)), ('ws', (0, Y0 + 0.03, 0.55), (X1 - X0, 0.06, 1.1)),
                         ('we', (X1 - 0.03, 0, 0.55), (0.06, Y1 - Y0, 1.1))):
        box('wains_' + nm, loc, dim, brick, bevel=0)
    for (y0_, y1_) in ((Y0, -2.15), (-1.05, -0.15), (2.15, Y1)):          # west wall: around the door and the window
        box('wains_w', (X0 + 0.03, (y0_ + y1_) / 2, 0.55), (0.06, y1_ - y0_, 1.1), brick, bevel=0)
    box('wains_w2', (X0 + 0.03, 1.0, 0.43), (0.06, 2.3, 0.86), brick, bevel=0)
    for nm, loc, dim in (('cn', (0, Y1 - 0.07, 1.12), (X1 - X0, 0.06, 0.05)), ('cs', (0, Y0 + 0.07, 1.12), (X1 - X0, 0.06, 0.05)),
                         ('ce', (X1 - 0.07, 0, 1.12), (0.06, Y1 - Y0, 0.05))):
        box('cap_' + nm, loc, dim, wood, bevel=0.2)
    # ceiling beams
    for x in (-3.0, -1.0, 1.0, 3.0):
        box('beam', (x, 0, H - 0.12), (0.18, Y1 - Y0, 0.24), wood, bevel=0.05)
    # --- north: wood-fired oven (brick dome, glowing mouth) at the east end, counter in front of the west half
    ox, oy = 2.5, Y1 - 0.85
    box('oven_base', (ox, oy, 0.5), (1.9, 1.5, 1.0), brick, bevel=0.02)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=0.85, location=(ox, oy + 0.05, 1.0)); dome = bpy.context.object
    dome.scale = (1.0, 0.85, 0.8); dome.data.materials.append(brick); [setattr(p, 'use_smooth', True) for p in dome.data.polygons]
    fire = M('pz_fire', (0.02, 0.01, 0.0), rough=0.9); fn = fire.node_tree
    em = fn.nodes.new('ShaderNodeEmission'); em.inputs[0].default_value = (1.0, 0.42, 0.1, 1); em.inputs[1].default_value = 9.0
    fn.links.new(em.outputs[0], fn.nodes['Material Output'].inputs[0])
    bpy.ops.mesh.primitive_circle_add(vertices=32, radius=0.32, fill_type='NGON', location=(ox, oy - 0.66, 1.13), rotation=(math.pi / 2, 0, 0))
    mouth = bpy.context.object; mouth.scale = (1.0, 0.75, 1.0); mouth.data.materials.append(fire)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.36, minor_radius=0.05, location=(ox, oy - 0.68, 1.13), rotation=(math.pi / 2, 0, 0))
    arch = bpy.context.object; arch.scale = (1.0, 0.78, 1.0); arch.data.materials.append(brick)
    light('POINT', 'ovenfire', (ox, oy - 0.85, 1.12), 90, (1.0, 0.45, 0.15), 0.25)
    copper = M('copper', (0.85, 0.45, 0.25), rough=0.3); copper.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value = 1.0
    box('flue', (ox, oy + 0.2, (1.65 + H) / 2), (0.4, 0.4, H - 1.65), copper, bevel=0.05)
    text("TONY'S", (ox, oy - 0.72, 0.55), 0.22, M('pz_gold', (0.9, 0.7, 0.3), rough=0.3), extrude=0.008)
    prop('brass_pan_01', (ox + 0.75, oy - 0.85, 0.0), 0, 1.0, rx=80)   # pizza peel stand-in leaning on the oven
    # counter
    cx0, cx1, cy = -3.7, 1.0, 1.95
    box('counter', ((cx0 + cx1) / 2, cy, 0.5), (cx1 - cx0, 0.7, 1.0), wood, bevel=0.02)
    for k in range(6):
        x = cx0 + (cx1 - cx0) * (k + 0.5) / 6
        box('counter_panel', (x, cy - 0.355, 0.5), ((cx1 - cx0) / 6 - 0.08, 0.02, 0.8), wood, bevel=0.15)
    marble = texmat('pz_marble', 'marble_01', scale=1.0)
    box('countertop', ((cx0 + cx1) / 2, cy, 1.02), (cx1 - cx0 + 0.06, 0.8, 0.04), marble, bevel=0.15)
    steel = M('pz_steel', (0.65, 0.65, 0.66), rough=0.25); steel.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value = 1.0
    cyl('stand', (-1.2, cy - 0.05, 1.1), 0.02, 0.16, steel); cyl('stand_plate', (-1.2, cy - 0.05, 1.18), 0.24, 0.006, steel, verts=40)
    pizza_pie((-1.2, cy - 0.05, 1.185), 0.21)
    pizza_pie((-0.3, cy + 0.1, 1.04), 0.17)
    box('register', (0.55, cy + 0.05, 1.17), (0.4, 0.35, 0.26), M('pz_reg', (0.1, 0.1, 0.11), rough=0.4), bevel=0.1, rot=(0, 0, math.radians(-15)))
    box('register_scr', (0.5, cy - 0.12, 1.33), (0.26, 0.02, 0.16), emis('pz_scr', (0.3, 0.9, 0.6), 1.5), bevel=0, rot=(math.radians(-20), 0, math.radians(-15)))
    for k in range(6): pizza_box((-3.2 + 0.01 * k, cy + 0.05, 1.04 + 0.04 * k), 5 * (k % 2))
    box('napkins', (-2.2, cy - 0.2, 1.1), (0.12, 0.1, 0.13), steel, bevel=0.2)
    for k, xx in enumerate((-2.5, -2.4, -2.3)):
        cyl('shaker', (xx, cy - 0.25, 1.08), 0.025, 0.1, M('glass_c', (0.9, 0.9, 0.85), rough=0.1) if k < 2 else M('chili', (0.7, 0.15, 0.05), rough=0.3))
    # back wall behind the counter: chalk menus, wine shelf, tiles
    tiles = texmat('pz_tiles', 'long_white_tiles', scale=1.4, tint=(0.95, 0.92, 0.85))
    box('backsplash', (-1.35, Y1 - 0.065, 1.65), (4.7, 0.02, 1.0), tiles, bevel=0)
    poster('menu_pizza', (-2.6, Y1 - 0.06, 2.45), 0.85, 0, frame=False)
    poster('menu_more', (-0.9, Y1 - 0.06, 2.45), 0.85, 0, frame=False)
    box('wineshelf', (0.6, Y1 - 0.15, 1.6), (0.9, 0.26, 0.03), wood, bevel=0.2); box('wineshelf2', (0.6, Y1 - 0.15, 1.95), (0.9, 0.26, 0.03), wood, bevel=0.2)
    prop('wine_bottles_01', (0.3, Y1 - 0.15, 1.615), 0); prop('wine_bottles_01', (0.35, Y1 - 0.15, 1.965), 0)
    for x in (-2.8, -1.4, 0.0):
        prop('hanging_industrial_lamp', (x, cy, H), 0, 0.75)
        light('POINT', 'pend', (x, cy, H - 1.05), 55, (1.0, 0.68, 0.38), 0.1)
    # --- east: three booths with checkered tables
    leather = texmat('pz_leather', 'fabric_leather_02', scale=2.0, tint=(0.62, 0.07, 0.05))
    cloth = bpy.data.materials.new('pz_cloth'); cloth.use_nodes = True; cn = cloth.node_tree
    ck = cn.nodes.new('ShaderNodeTexChecker'); ck.inputs['Scale'].default_value = 14
    ck.inputs['Color1'].default_value = (0.75, 0.05, 0.04, 1); ck.inputs['Color2'].default_value = (0.92, 0.9, 0.86, 1)
    tcn = cn.nodes.new('ShaderNodeTexCoord'); cn.links.new(tcn.outputs['Object'], ck.inputs['Vector'])
    cn.links.new(ck.outputs['Color'], cn.nodes['Principled BSDF'].inputs['Base Color']); cn.nodes['Principled BSDF'].inputs['Roughness'].default_value = 0.85
    for by in (-2.4, -0.6):
        tx = X1 - 0.7
        for side in (-1, 1):
            sy = by + side * 0.72
            box('booth_seat', (tx, sy, 0.24), (1.2, 0.5, 0.46), leather, bevel=0.12)
            box('booth_back', (tx, sy + side * 0.2, 0.78), (1.2, 0.14, 0.7), leather, bevel=0.2)
            box('booth_base', (tx, sy, 0.05), (1.2, 0.5, 0.1), wood, bevel=0)
        box('booth_table', (tx, by, 0.75), (1.0, 0.75, 0.04), cloth, bevel=0.1)
        cyl('booth_ped', (tx, by, 0.37), 0.05, 0.74, M('blackmetal', (0.04, 0.04, 0.045), rough=0.35))
        cyl('booth_foot', (tx, by, 0.015), 0.25, 0.03, M('blackmetal', (0.04, 0.04, 0.045), rough=0.35))
        light('POINT', 'booth_lamp', (tx, by, 1.85), 30, (1.0, 0.65, 0.35), 0.12)
        cyl('booth_shade', (tx, by, 1.95), 0.14, 0.12, M('pz_shade', (0.55, 0.08, 0.05), rough=0.5), verts=24)
        cyl('booth_cord', (tx, by, (1.95 + H) / 2), 0.005, H - 1.95, M('blackmetal', (0.04, 0.04, 0.045), rough=0.35))
    pizza_box((X1 - 0.7, -2.45, 0.77), 15, open_=True); pizza_pie((X1 - 0.75, -0.6, 0.78), 0.16)
    # --- centre: two round tables with chairs
    for (tx, ty) in ((-2.9, -1.1), (0.5, -2.2)):
        prop('round_wooden_table_01', (tx, ty, 0), 0, 0.74)
        for a in range(4):
            ang = math.pi / 4 + a * math.pi / 2
            prop('dining_chair_02', (tx + 0.72 * math.cos(ang), ty + 0.72 * math.sin(ang), 0), math.degrees(ang) + 90)
    # --- west: entrance door (glass) + window with the street outside, OPEN sign
    door_m = M('pz_door', (0.12, 0.07, 0.04), rough=0.4)
    for dy, w, hh, dz in ((-0.48, 0.07, 2.2, 1.1), (0.48, 0.07, 2.2, 1.1), (0, 1.0, 0.08, 2.18), (0, 1.0, 0.1, 0.05)):
        box('door_fr', (X0 + 0.03, -1.6 + dy, dz), (0.08, w, hh), door_m, bevel=0.2)
    box('door_glass', (X0 - 0.02, -1.6, 1.1), (0.02, 0.9, 2.1), glassmat('pz_out_door', 'shop_market', 0.5, 'y'), bevel=0)
    box('win_glass', (X0 - 0.03, 1.0, 1.6), (0.02, 2.2, 1.5), glassmat('pz_out_win', 'win_cool1', 0.35, 'y'), bevel=0)
    for dy, w, hh, dz in ((-1.1, 0.07, 1.55, 1.6), (1.1, 0.07, 1.55, 1.6), (0, 2.25, 0.07, 2.36), (0, 2.25, 0.09, 0.84), (0, 0.05, 1.5, 1.6)):
        box('win_fr', (X0 + 0.03, 1.0 + dy, dz), (0.08, w, hh), door_m, bevel=0.2)
    neon = emis('pz_neon', (1.0, 0.12, 0.08), 6.0)
    t = text('OPEN', (X0 + 0.1, 1.0, 1.9), 0.3, neon, rz=-90, extrude=0.01)
    light('POINT', 'neon_glow', (X0 + 0.4, 1.0, 1.9), 15, (1.0, 0.15, 0.1), 0.3)
    # --- south: wine barrel, plant, posters, clock, coat stand
    prop('wine_barrel_01', (X1 - 0.6, Y0 + 0.6, 0), 20)
    prop('potted_plant_02', (X0 + 0.6, Y0 + 0.6, 0), 0)
    prop('wooden_crate_02', (1.2, Y0 + 0.45, 0), 90, 0.9)
    poster('poster_pizza', (-1.0, Y0 + 0.02, 1.85), 0.8, 180)
    prop('wall_clock', (1.4, Y0 + 0.03, 2.3), 180)
    prop('trashbag', (X1 - 1.5, Y0 + 0.4, 0), 0, 0.8)
    # fill + world
    light('AREA', 'pz_fill', (0, -1.0, H - 0.25), 120, (1.0, 0.78, 0.55), 4.0, aim=(0, -1.0, 0))
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (0.01, 0.012, 0.02, 1)
    return {'center': (-1.0, 0.75), 'counter': (-1.2, 1.15), 'booth': (X1 - 1.6, -0.6), 'table': (-2.9, -0.2), 'door': (X0 + 0.9, -1.6),
            'bounds': (X0, X1, Y0, Y1, H)}


def atlas_mat(name, img, rough=0.45, emit=0.0):
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; p = nt.nodes['Principled BSDF']
    t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(os.path.join(GENDIR, img + '.png'), check_existing=True)
    t.interpolation = 'Linear'; nt.links.new(t.outputs['Color'], p.inputs['Base Color']); p.inputs['Roughness'].default_value = rough
    if emit:
        nt.links.new(t.outputs['Color'], p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value = emit
    return m


def products(name, x_face, y0, y1, z, depth, facing, rnd, hmax=0.3, fill=0.93):
    """One shelf row of packages facing +x (facing=1) or -x, as a single mesh with atlas UVs (front = a package design)."""
    verts, faces, uvs = [], [], []
    y = y0 + 0.01
    while y < y1 - 0.06:
        w = rnd.choice((0.07, 0.09, 0.11, 0.14, 0.18)); h = rnd.uniform(0.12, hmax); cell = rnd.randrange(64)
        if rnd.random() > fill: y += w + 0.02; continue           # a gap where something sold out
        n = rnd.choice((1, 1, 2, 3)); d = min(depth, 0.24)        # 1-3 identical facings side by side
        for _ in range(n):
            if y + w > y1 - 0.01: break
            xf = x_face - facing * rnd.uniform(0.0, 0.03); xb = xf - facing * d
            ci, cj = cell % 8, cell // 8; u0, u1 = ci / 8 + 0.004, (ci + 1) / 8 - 0.004; v1, v0 = 1 - cj / 8 - 0.004, 1 - (cj + 1) / 8 + 0.004
            b = len(verts)
            ya, yb = (y, y + w) if facing > 0 else (y + w, y)
            verts += [(xf, ya, z), (xf, yb, z), (xf, yb, z + h), (xf, ya, z + h), (xb, ya, z), (xb, yb, z), (xb, yb, z + h), (xb, ya, z + h)]
            quads = [((0, 1, 2, 3), [(u0, v0), (u1, v0), (u1, v1), (u0, v1)])]
            side = [(u0 + 0.01, v1 - 0.02)] * 4                   # sides/top: the package's top-band colour
            quads += [((1, 5, 6, 2), side), ((4, 0, 3, 7), side), ((3, 2, 6, 7), side), ((5, 4, 7, 6), side)]
            for q, uv in quads:
                faces.append(tuple(b + i for i in q)); uvs.append(uv)
            y += w + 0.004
        y += 0.012
    if not verts: return None
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); uvl = me.uv_layers.new(name='UVMap')
    for pg, uv in zip(me.polygons, uvs):
        for li, (u, v) in zip(pg.loop_indices, uv): uvl.data[li].uv = (u, v)
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); me.materials.append(atlas_mat('products', 'product_atlas'))
    return o


def gondola(x, y0, y1, rnd, h=2.15, depth=1.0, levels=(0.12, 0.52, 0.92, 1.32, 1.72), m_frame=None, m_shelf=None):
    """Double-sided supermarket shelving unit along y at x, stocked on both faces."""
    box('gond_base', (x, (y0 + y1) / 2, 0.06), (depth, y1 - y0, 0.12), m_frame, bevel=0.05)
    box('gond_back', (x, (y0 + y1) / 2, h / 2), (0.06, y1 - y0, h), m_frame, bevel=0)
    for yy in (y0, y1):
        box('gond_end', (x, yy, h / 2), (depth, 0.04, h), m_frame, bevel=0.1)
    for side in (-1, 1):
        for z in levels:
            box('shelf', (x + side * depth / 4, (y0 + y1) / 2, z), (depth / 2 - 0.04, y1 - y0 - 0.06, 0.025), m_shelf, bevel=0)
            box('shelf_lip', (x + side * (depth / 2 - 0.03), (y0 + y1) / 2, z + 0.015), (0.012, y1 - y0 - 0.06, 0.05), emis('pricestrip', (0.85, 0.85, 0.8), 0.6), bevel=0)
            products('prod', x + side * (depth / 2 - 0.04), y0 + 0.03, y1 - 0.03, z + 0.013, depth / 2 - 0.08, side, rnd,
                     hmax=min(0.33, (levels[1] - levels[0]) - 0.06) if z < levels[-1] else 0.33)


def supermarket():
    """FRESH MART: 16 x 13 m, 4.2 m ceiling. Camera usually looks north (+Y) down the centre aisle.
    Four double-sided gondolas (aisles with hanging signs), drinks coolers along the north wall, a pizza chest freezer
    at the end of the centre aisle, produce crates on the west, checkouts on the south, fluorescent ceiling grid."""
    M = chars.mat; sc = bpy.context.scene; rnd = random.Random(21)
    X0, X1, Y0, Y1, H = -8.0, 8.0, -6.5, 6.5, 4.2
    wall = texmat('sm_wall', 'painted_plaster_wall', scale=0.5, tint=(1.0, 1.0, 0.98), nrm=0.25)
    floor = texmat('sm_floor', 'terrazzo_tiles', scale=0.6, tint=(0.9, 0.93, 0.97), rough_mul=0.55)
    ceil = M('sm_ceil', (0.82, 0.83, 0.84), rough=0.8)
    trim = M('sm_trim', (0.1, 0.45, 0.25), rough=0.4)
    room(X0, X1, Y0, Y1, H, wall, floor, ceil, trim)
    box('band_n', (0, Y1 - 0.02, 3.3), (X1 - X0, 0.03, 0.5), trim, bevel=0)                  # green brand band + store name
    text('FRESH MART', (0, Y1 - 0.05, 3.3), 0.42, emis('sm_name', (1.0, 1.0, 0.95), 2.0), extrude=0.02)
    for x in (-5.5, 5.5):
        text('DRINKS' if x < 0 else 'FROZEN', (x, Y1 - 0.05, 2.75), 0.25, M('sm_lbl', (0.1, 0.45, 0.25), rough=0.4), extrude=0.01)
    # ceiling: fluorescent panels on a grid + soft area lights (the light the panels give)
    for x in (-6.0, -3.0, 0.0, 3.0, 6.0):
        for y in (-4.5, -1.5, 1.5, 4.5):
            prop('mounted_fluorescent_lights', (x, y, H), 0, 1.3)
            box('tube_glow', (x, y, H - 0.06), (1.05, 0.62, 0.012), emis('sm_tube', (0.95, 0.98, 1.0), 5.0), bevel=0)
    for x in (-4.5, 0.0, 4.5):
        for y in (-3.0, 1.5):
            light('AREA', 'sm_panel', (x, y, H - 0.1), 380, (0.95, 0.97, 1.0), 3.0)
    # gondolas at x = -5.25 | -2.85 | 2.85 | 5.25: a 4.7 m centre aisle, wide enough to stage both characters side by side
    # (Brutus's jumping jacks span 2.8 m: at 3.9 m his fists went into the shelves)
    frame_m = M('sm_frame', (0.86, 0.86, 0.84), rough=0.4); shelf_m = M('sm_shelf', (0.75, 0.75, 0.74), rough=0.3)
    gy0, gy1 = -2.6, 3.6
    names = ['SNACKS & CHIPS', 'CEREAL & BREAKFAST', 'PASTA & SAUCES', 'PROTEIN & SUPPLEMENTS']
    for k, gx in enumerate((-5.25, -2.85, 2.85, 5.25)):
        gondola(gx, gy0, gy1, rnd, m_frame=frame_m, m_shelf=shelf_m)
    sign_m = M('sm_sign', (0.1, 0.45, 0.25), rough=0.5); white = emis('sm_white', (1, 1, 1), 1.6)
    for k, ax in enumerate((-6.25, -4.05, 0.0, 4.05)):
        if k == 0: continue
        box('aisle_sign', (ax, 0.5, 2.95), (1.6, 0.05, 0.45), sign_m, bevel=0.1)
        cyl('sign_wire', (ax - 0.6, 0.5, (3.17 + H) / 2), 0.004, H - 3.17, frame_m); cyl('sign_wire', (ax + 0.6, 0.5, (3.17 + H) / 2), 0.004, H - 3.17, frame_m)
        text('AISLE %d' % k, (ax, 0.47, 3.05), 0.13, white, extrude=0.003); text(names[k - 1], (ax, 0.47, 2.87), 0.1, white, extrude=0.003)
        text('AISLE %d' % k, (ax, 0.53, 3.05), 0.13, white, extrude=0.003, rz=180); text(names[k - 1], (ax, 0.53, 2.87), 0.1, white, extrude=0.003, rz=180)
    # north: drinks coolers (glass doors, lit interiors) + pizza chest freezer at the end of the centre aisle
    cool = glassmat('sm_cooler', 'fridge_drinks', 1.1, 'x')
    for k in range(10):
        x = -7.2 + k * 1.0 if k < 5 else 2.2 + (k - 5) * 1.0
        box('cooler_glass', (x + 0.5, Y1 - 0.75, 1.15), (0.96, 0.02, 1.9), cool, bevel=0)
        box('cooler_frame', (x + 0.5, Y1 - 0.74, 2.15), (1.0, 0.08, 0.1), M('sm_cf', (0.15, 0.15, 0.16), rough=0.3), bevel=0.1)
        box('cooler_post', (x, Y1 - 0.74, 1.15), (0.05, 0.08, 2.0), M('sm_cf', (0.15, 0.15, 0.16), rough=0.3), bevel=0.1)
        box('cooler_handle', (x + 0.88, Y1 - 0.79, 1.15), (0.03, 0.03, 0.6), M('sm_steel', (0.7, 0.7, 0.7), rough=0.2), bevel=0.3)
    box('cooler_body', (-4.7, Y1 - 0.4, 1.15), (5.1, 0.7, 2.3), M('sm_cbody', (0.85, 0.86, 0.86), rough=0.4), bevel=0.02)
    box('cooler_body2', (4.7, Y1 - 0.4, 1.15), (5.1, 0.7, 2.3), M('sm_cbody', (0.85, 0.86, 0.86), rough=0.4), bevel=0.02)
    light('AREA', 'cooler_glow', (-4.7, Y1 - 1.3, 1.2), 90, (0.85, 0.92, 1.0), 4.0, aim=(-4.7, 0, 1.0))
    light('AREA', 'cooler_glow2', (4.7, Y1 - 1.3, 1.2), 90, (0.85, 0.92, 1.0), 4.0, aim=(4.7, 0, 1.0))
    fz = M('sm_freezer', (0.9, 0.9, 0.92), rough=0.35)
    poster('poster_pizza', (-1.1, Y1 - 0.02, 1.7), 1.2, 0)                 # promo posters on the back wall
    poster('poster_gym', (1.1, Y1 - 0.02, 1.7), 1.2, 0)
    box('promo_band', (0.0, Y1 - 0.03, 2.6), (3.6, 0.03, 0.42), M('sm_promo', (0.85, 0.1, 0.08), rough=0.5), bevel=0)
    text('PIZZA WEEK  2 FOR $9', (0.0, Y1 - 0.05, 2.6), 0.2, emis('sm_white', (1, 1, 1), 1.6), extrude=0.005)
    box('freezer', (0.0, 4.9, 0.42), (2.4, 1.0, 0.84), fz, bevel=0.05)
    box('freezer_glass', (0.0, 4.9, 0.86), (2.3, 0.9, 0.02), glassmat('sm_freeze', 'freezer_pizza', 0.9, 'top'), bevel=0)
    box('freezer_band', (0.0, 4.39, 0.6), (2.4, 0.02, 0.2), emis('sm_fzband', (0.2, 0.55, 1.0), 1.2), bevel=0)
    text('PIZZA', (0.0, 4.37, 0.6), 0.14, emis('sm_white', (1, 1, 1), 1.6), extrude=0.003)
    # west: produce (crates of fruit on low tables)
    wood = texmat('sm_wood', 'kitchen_wood', scale=1.0, tint=(0.6, 0.45, 0.3))
    fruits = ('food_apple_01', 'food_lime_01', 'food_avocado_01', 'food_pears_asian_01', 'food_kiwi_01')
    for k, py in enumerate((-2.0, -0.4, 1.2, 2.8)):
        box('produce_table', (X0 + 0.9, py, 0.35), (1.1, 1.4, 0.7), wood, bevel=0.03)
        for j, oy in enumerate((-0.35, 0.35)):
            prop('wooden_crate_01', (X0 + 0.9, py + oy, 0.7), 90, 0.85, rx=-12)
            fr = fruits[(k * 2 + j) % len(fruits)]
            for q in range(14):
                prop(fr, (X0 + 0.9 + rnd.uniform(-0.12, 0.12), py + oy + rnd.uniform(-0.28, 0.28), 0.82 + 0.04 * (q % 3)), rnd.uniform(0, 360))
    prop('bananas', (X0 + 0.9, 4.2, 0.72), 30)
    box('produce_table', (X0 + 0.9, 4.2, 0.35), (1.1, 1.0, 0.7), wood, bevel=0.03)
    text('FRESH PRODUCE', (X0 + 0.05, 0.4, 2.6), 0.3, M('sm_lbl', (0.1, 0.45, 0.25), rough=0.4), rz=90, extrude=0.01)
    # east: back-stock (crates, boxes), wet floor sign, baskets
    for k in range(5):
        prop('plastic_crate_01', (X1 - 0.5, -2.5 + k * 0.45, 0.0 + 0.26 * (k % 2)), 90)
    prop('cardboard_box_01', (X1 - 0.6, 1.2, 0)); prop('cardboard_box_01', (X1 - 0.55, 1.25, 0.34), 15, 0.9)
    prop('WetFloorSign_01', (0.6, -1.0, 0), 25)                  # in the centre aisle: a gag waiting to happen
    for k in range(4): prop('wicker_basket_01', (X0 + 0.6, Y0 + 1.5, 0.12 * k), 0)
    # south: two checkout lanes
    belt = M('sm_belt', (0.03, 0.03, 0.035), rough=0.6)
    for lx in (-3.0, 2.0):
        box('checkout', (lx, -4.7, 0.45), (2.2, 0.75, 0.9), M('sm_chk', (0.2, 0.22, 0.24), rough=0.4), bevel=0.03)
        box('belt', (lx - 0.2, -4.7, 0.91), (1.7, 0.55, 0.02), belt, bevel=0)
        box('register', (lx + 0.85, -4.95, 1.05), (0.35, 0.3, 0.25), M('pz_reg', (0.1, 0.1, 0.11), rough=0.4), bevel=0.1)
        box('reg_screen', (lx + 0.85, -4.79, 1.25), (0.28, 0.02, 0.18), emis('sm_scr', (0.4, 0.9, 1.0), 1.4), bevel=0)
        cyl('lane_pole', (lx + 1.05, -4.4, 1.2), 0.02, 2.4, frame_m)
        box('lane_light', (lx + 1.05, -4.4, 2.5), (0.3, 0.06, 0.3), emis('sm_lane', (0.2, 1.0, 0.4), 2.0), bevel=0.2)
        products('candy', lx - 1.15, -5.0, -4.4, 0.9, 0.2, -1, rnd, hmax=0.15)
    text('EXIT', (0.0, Y0 + 0.05, 2.6), 0.25, emis('sm_exit', (1.0, 0.15, 0.1), 3.0), rz=180, extrude=0.01)
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (0.05, 0.05, 0.05, 1)
    return {'center': (0.0, 0.3), 'aisle': (0.0, 0.3), 'freezer': (0.0, 3.6), 'checkout': (-3.0, -3.7), 'produce': (X0 + 2.2, 0.4),
            'bounds': (X0, X1, Y0, Y1, H)}


def studio():
    """Neutral infinite studio (cyclorama): seamless floor curving up into the back wall, nothing to dodge.
    For quick reaction / trend videos. Backdrop colour: env STUDIO_COLOR="r,g,b" (default slate blue)."""
    M = chars.mat; sc = bpy.context.scene
    col = tuple(float(v) for v in os.environ.get('STUDIO_COLOR', '0.3,0.36,0.48').split(','))
    X0, X1, Y0, Y1, H = -9.0, 9.0, -8.0, 5.0, 7.0
    R, yb = 2.2, 2.6   # curve radius, where the floor starts to bend up
    prof = [(y, 0.0) for y in (Y0, -4.0, 0.0, yb)]
    for k in range(1, 13):   # quarter circle up into the wall
        a = k / 12 * math.pi / 2; prof.append((yb + R * math.sin(a), R - R * math.cos(a)))
    prof += [(yb + R, 4.0), (yb + R, H)]
    xs = [X0 + (X1 - X0) * i / 8 for i in range(9)]
    verts = [(x, y, z) for x in xs for (y, z) in prof]; n = len(prof)
    faces = [(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(8) for j in range(n - 1)]
    m = M('cyc', col, rough=0.55)
    _obj('floor_cyc', verts, faces, (0, 0, 0), (0, 0, 0), m)
    # side flats + ceiling so wide shots and bounces stay clean (dark, out of focus)
    flat = M('flat', (0.05, 0.05, 0.06), rough=0.9)
    box('wall_w', (X0 - 0.1, (Y0 + Y1) / 2, H / 2), (0.2, Y1 - Y0, H), flat, bevel=0)
    box('wall_e', (X1 + 0.1, (Y0 + Y1) / 2, H / 2), (0.2, Y1 - Y0, H), flat, bevel=0)
    box('wall_s', (0, Y0 - 0.1, H / 2), (X1 - X0, 0.2, H), flat, bevel=0)
    box('ceiling', (0, (Y0 + Y1) / 2, H + 0.1), (X1 - X0, Y1 - Y0, 0.2), flat, bevel=0)
    # backdrop wash: soft gradient light on the curve behind the actors (separates them from the background)
    light('AREA', 'cyc_wash', (0, yb - 0.5, 3.8), 900, (1.0, 0.95, 0.9), 6.0, aim=(0, yb + R, 1.2))
    light('AREA', 'cyc_top', (0, 0, H - 0.3), 300, (0.95, 0.97, 1.0), 6.0, aim=(0, 0, 0))
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (0.02, 0.02, 0.025, 1)
    return {'center': (0.0, 0.0), 'left': (-2.5, 0.0), 'right': (2.5, 0.0), 'front': (0.0, -2.5), 'back': (0.0, 1.8),
            'bounds': (X0, X1, Y0, Y1, H)}


# ---- car interior --------------------------------------------------------------------------------------------------
# Cabin coordinates: the car drives toward -Y (the camera side), cabin floor at z = 0. The driver sits on the car's
# left (+X, US), the passenger at -X. Seats are not built here: scene.py fits one to each occupant (car_seat) once the
# characters are posed, and puts the wheel on the driver's hands (car_wheel). The road, lamps and buildings outside are
# parented to 'car_world', which scene.py slides along +Y so the car is moving.
CAR = dict(x=2.2, y0=-1.0, y1=1.75, roof=2.35, sill=1.0, dash_y=-0.98, dash_z=1.02, seat_x=0.98)


def glass(name, tint=(0.92, 0.96, 1.0), rough=0.02):
    m = bpy.data.materials.new(name); m.use_nodes = True; p = m.node_tree.nodes['Principled BSDF']
    p.inputs['Base Color'].default_value = (*tint, 1); p.inputs['Roughness'].default_value = rough
    p.inputs['Transmission Weight'].default_value = 1.0; p.inputs['IOR'].default_value = 1.45
    m.blend_method = 'BLEND' if hasattr(m, 'blend_method') else None
    return m


def quad(name, pts, m, solid=0.0):
    """Planar quad from 4 points (counter-clockwise seen from the normal side); solid > 0 adds thickness."""
    o = _obj(name, [tuple(p) for p in pts], [(0, 1, 2, 3)], (0, 0, 0), (0, 0, 0), m, smooth=False)
    if solid:
        s = o.modifiers.new('sol', 'SOLIDIFY'); s.thickness = solid
    return o


def car(night=None):
    """Cartoon sedan cabin built around the two blocky actors (360 deg: dashboard with gauges, vents, radio screen,
    glove box, wheel column, rear-view mirror, doors with handles and armrests, side and rear glass, roof liner and
    dome light, rear bench, seat belts), the hood seen through the windshield, and a moving night street outside."""
    M = chars.mat; sc = bpy.context.scene; C = CAR; X, Y0, Y1, R = C['x'], C['y0'], C['y1'], C['roof']
    night = (os.environ.get('CAR_TIME', 'night') == 'night') if night is None else night
    paint = M('car_paint', (0.62, 0.05, 0.04), rough=0.25); paint.node_tree.nodes['Principled BSDF'].inputs['Coat Weight'].default_value = 1.0
    trim = M('car_trim', (0.035, 0.035, 0.04), rough=0.55)
    dash_m = texmat('car_dash', 'fabric_leather_02', scale=1.2, tint=(0.22, 0.2, 0.2), rough_mul=0.9)
    plast = M('car_plastic', (0.09, 0.09, 0.1), rough=0.45, bump=0.15)
    liner = M('car_liner', (0.55, 0.52, 0.48), rough=0.9, bump=0.4)
    carpet = M('car_carpet', (0.08, 0.08, 0.09), rough=0.95, bump=0.8)
    chrome = M('car_chrome', (0.85, 0.85, 0.88), rough=0.12); chrome.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value = 1.0
    door_m = texmat('car_door', 'fabric_leather_02', scale=1.5, tint=(0.5, 0.2, 0.17), rough_mul=0.8)
    gl = glass('car_glass')
    # floor, firewall, roof liner
    box('car_floor', (0, (Y0 + Y1) / 2 - 0.4, -0.06), (2 * X, Y1 - Y0 + 0.8, 0.12), carpet, bevel=0)
    box('car_tunnel', (0, -0.2, 0.1), (0.42, 1.6, 0.2), carpet, bevel=0.2)
    box('car_roof', (0, (Y0 + Y1) / 2, R + 0.05), (2 * X + 0.2, Y1 - Y0 + 0.3, 0.1), liner, bevel=0.1)
    box('car_roof_out', (0, (Y0 + Y1) / 2, R + 0.13), (2 * X + 0.3, Y1 - Y0 + 0.4, 0.06), paint, bevel=0.3)
    dome = emis('car_dome', (1.0, 0.85, 0.6), 2.0 if night else 0.3)
    box('car_dome', (0, 0.35, R - 0.01), (0.35, 0.18, 0.03), dome, bevel=0.3)
    # dashboard: main block, top pad sloping to the windshield, binnacle over the driver's gauges
    dy, dz = C['dash_y'], C['dash_z']
    box('car_dash', (0, dy - 0.35, dz - 0.3), (2 * X, 0.7, 0.6), dash_m, bevel=0.12)
    box('car_dash_low', (0, dy - 0.15, 0.4), (2 * X, 0.35, 0.5), plast, bevel=0.1)
    quad('car_dash_top', [(-X, dy, dz), (X, dy, dz), (X, dy - 0.75, dz + 0.08), (-X, dy - 0.75, dz + 0.08)], dash_m, solid=0.03)
    sx_ = C['seat_x']
    box('car_binnacle', (sx_, dy - 0.12, dz + 0.1), (0.75, 0.32, 0.2), dash_m, bevel=0.3)
    face = M('car_gaugeface', (0.02, 0.02, 0.025), rough=0.3)
    ring = emis('car_gaugering', (1.0, 0.45, 0.1), 3.0 if night else 1.0)
    needle = emis('car_needle', (1.0, 0.15, 0.05), 6.0)
    for k, gx in enumerate((-0.17, 0.17)):
        cyl('car_gauge', (sx_ + gx, dy + 0.025, dz + 0.08), 0.12, 0.02, face, rot=(math.radians(90), 0, 0))
        cyl('car_gauge_ring', (sx_ + gx, dy + 0.03, dz + 0.08), 0.125, 0.012, ring, rot=(math.radians(90), 0, 0))
        n_ = box('car_needle', (sx_ + gx, dy + 0.045, dz + 0.1), (0.012, 0.01, 0.09), needle, bevel=0, rot=(0, math.radians(35 - 70 * k), 0))
    # centre stack: radio screen, vents, hazard button, gear lever
    scr = emis('car_screen', (0.15, 0.55, 1.0), 2.5 if night else 1.2)
    box('car_stack', (0, dy + 0.02, dz - 0.35), (0.6, 0.08, 0.6), plast, bevel=0.15)
    box('car_screen', (0, dy + 0.065, dz - 0.25), (0.42, 0.01, 0.24), scr, bevel=0)
    for vx in (-0.75 * X, -0.18, 0.18, 0.75 * X):
        box('car_vent', (vx, dy + 0.02, dz - 0.08), (0.26, 0.05, 0.12), trim, bevel=0.2)
        for k in range(4): box('car_vent_slat', (vx, dy + 0.05, dz - 0.12 + k * 0.027), (0.24, 0.012, 0.008), chrome, bevel=0)
    box('car_hazard', (0, dy + 0.07, dz - 0.5), (0.07, 0.02, 0.05), emis('car_hazard', (1, 0.1, 0.05), 1.5), bevel=0.3)
    box('car_glovebox', (-sx_, dy + 0.02, dz - 0.4), (0.8, 0.05, 0.28), dash_m, bevel=0.2)
    box('car_glove_handle', (-sx_, dy + 0.055, dz - 0.3), (0.16, 0.02, 0.03), chrome, bevel=0.3)
    cyl('car_gear', (0, -0.35, 0.45), 0.025, 0.3, chrome); sph = cyl('car_gear_knob', (0, -0.35, 0.62), 0.06, 0.08, trim)
    # windshield (raked), A-pillars, hood + front of the car seen through the glass
    wy0, wz0, wy1 = dy - 0.75, dz + 0.08, Y0 + 0.35
    ws = glass('car_windshield_glass'); ws.node_tree.nodes['Principled BSDF'].inputs['IOR'].default_value = 1.12   # faint reflection: faces stay readable
    quad('car_windshield', [(-X, wy0, wz0), (X, wy0, wz0), (X, wy1, R), (-X, wy1, R)], ws)
    for s in (-1, 1):
        quad('car_apillar', [(s * X, wy0, wz0), (s * (X - 0.16), wy0, wz0), (s * (X - 0.16), wy1, R), (s * X, wy1, R)], trim, solid=0.08)
    box('car_hood', (0, wy0 - 1.1, wz0 - 0.12), (2 * X + 0.2, 2.2, 0.16), paint, bevel=0.25)
    box('car_cowl', (0, wy0 - 0.05, wz0 - 0.02), (2 * X, 0.12, 0.06), trim, bevel=0.2)
    for s in (-1, 1):
        box('car_wiper', (s * 0.6, wy0 - 0.08, wz0 + 0.02), (0.9, 0.03, 0.02), trim, bevel=0.2, rot=(0, 0, math.radians(s * 8)))
        box('car_fender', (s * (X + 0.05), wy0 - 1.1, wz0 - 0.35), (0.25, 2.2, 0.6), paint, bevel=0.3)
    # rear-view mirror hanging from the windshield top (with an air freshener: a tiny pizza)
    my = wy1 + 0.12
    box('car_mirror_stem', (0, my, R - 0.12), (0.04, 0.04, 0.2), trim, bevel=0.2)
    box('car_mirror', (0, my - 0.02, R - 0.26), (0.5, 0.06, 0.15), trim, bevel=0.3)
    box('car_mirror_glass', (0, my - 0.052, R - 0.26), (0.45, 0.005, 0.11), chrome, bevel=0)
    cyl('car_fresh_cord', (0.12, my - 0.02, R - 0.42), 0.004, 0.2, trim)
    _obj('car_freshener', [(0.06, my - 0.02, R - 0.52), (0.18, my - 0.02, R - 0.52), (0.12, my - 0.02, R - 0.66)], [(0, 1, 2)], (0, 0, 0), (0, 0, 0),
         M('car_fresh', (0.95, 0.75, 0.2), rough=0.6), smooth=False)
    # doors: panel, armrest, handle, window sill, side glass, B-pillar
    sill = C['sill']
    for s in (-1, 1):
        box('car_door', (s * (X + 0.05), (Y0 + Y1) / 2, sill / 2), (0.1, Y1 - Y0, sill), door_m, bevel=0.1)
        box('car_door_out', (s * (X + 0.13), (Y0 + Y1) / 2, sill / 2 + 0.05), (0.06, Y1 - Y0 + 0.2, sill + 0.1), paint, bevel=0.3)
        box('car_armrest', (s * (X - 0.05), -0.1, sill * 0.62), (0.14, 0.9, 0.09), plast, bevel=0.3)
        box('car_handle', (s * (X - 0.02), -0.6, sill * 0.78), (0.03, 0.18, 0.05), chrome, bevel=0.3)
        box('car_sill', (s * (X - 0.01), (Y0 + Y1) / 2, sill), (0.14, Y1 - Y0, 0.06), trim, bevel=0.2)
        quad('car_sideglass', [(s * (X + 0.02), Y0, sill), (s * (X + 0.02), Y1, sill), (s * (X + 0.02), Y1, R), (s * (X + 0.02), Y0, R)], gl, solid=0.01)
        box('car_bpillar', (s * (X + 0.02), 0.75, (sill + R) / 2), (0.1, 0.16, R - sill), trim, bevel=0.2)
        box('car_belt', (s * (X - 0.12), 0.62, (sill + R) / 2 + 0.1), (0.02, 0.07, 0.9), M('car_belt', (0.12, 0.12, 0.13), rough=0.7, bump=0.6),
            bevel=0, rot=(0, math.radians(-s * 8), 0))
    # rear bench + rear window + parcel shelf
    rear = texmat('car_seatfab', 'fabric_leather_02', scale=2.0, tint=(0.32, 0.28, 0.26), rough_mul=0.9)
    box('car_rear_bench', (0, Y1 - 0.45, 0.25), (2 * X, 0.7, 0.5), rear, bevel=0.15)
    box('car_rear_back', (0, Y1 - 0.12, 0.95), (2 * X, 0.2, 0.9), rear, bevel=0.15, rot=(math.radians(-8), 0, 0))
    box('car_shelf', (0, Y1 + 0.1, 1.42), (2 * X, 0.3, 0.04), plast, bevel=0.2)
    quad('car_rearglass', [(X, Y1 + 0.25, 1.45), (-X, Y1 + 0.25, 1.45), (-X, Y1 - 0.05, R), (X, Y1 - 0.05, R)], gl, solid=0.01)
    box('car_trunk', (0, Y1 + 0.9, 0.9), (2 * X + 0.2, 1.3, 0.3), paint, bevel=0.25)
    # ---- outside: the street slides past (parented to car_world, animated by scene.py)
    W = bpy.data.objects.new('car_world', None); sc.collection.objects.link(W)
    kids = []
    asphalt = texmat('car_asphalt', 'asphalt_02', scale=0.25, tint=(0.55, 0.55, 0.58), rough_mul=0.5)
    Lr = 520.0
    kids.append(box('road', (0, -Lr / 2 + 60, -0.62), (14.0, Lr, 0.1), asphalt, bevel=0))
    lanes = M('car_lane', (0.9, 0.85, 0.6), rough=0.5)
    for k in range(int(Lr / 6)):
        kids.append(box('lane', (-3.4, 60 - k * 6.0, -0.565), (0.14, 3.0, 0.01), lanes, bevel=0))
    walk = texmat('car_walk', 'concrete_pavement', scale=0.35, tint=(0.7, 0.7, 0.68)) if os.path.exists(os.path.join(TEXDIR, 'concrete_pavement_diff_1k.jpg')) else M('car_walk', (0.4, 0.4, 0.4), rough=0.8)
    for s in (-1, 1): kids.append(box('walk', (s * 9.5, -Lr / 2 + 60, -0.5), (5.0, Lr, 0.3), walk, bevel=0))
    rnd = __import__('random').Random(5)
    pole_m = M('car_pole', (0.15, 0.15, 0.16), rough=0.4)
    lamp_e = emis('car_lamp', (1.0, 0.75, 0.4), 30.0)
    for k in range(int(Lr / 18)):
        yk = 40 - k * 18.0
        for s in (-1, 1):
            if (k + (s > 0)) % 2: continue   # staggered sides
            kids.append(cyl('pole', (s * 7.6, yk, 2.6), 0.08, 6.2, pole_m))
            kids.append(box('arm', (s * 6.6, yk, 5.6), (2.0, 0.12, 0.1), pole_m, bevel=0))
            kids.append(box('lamp', (s * 5.7, yk, 5.5), (0.6, 0.3, 0.1), lamp_e, bevel=0))
            if night:
                l = light('SPOT', 'streetlamp', (s * 5.7, yk, 5.35), 2600, (1.0, 0.72, 0.42), 0.25, spot=100); l.rotation_euler = (0, 0, 0)
                kids.append(l)
    win_on = emis('car_win', (1.0, 0.8, 0.5), 4.0 if night else 0.0); facade = M('car_facade', (0.3, 0.3, 0.33), rough=0.8)
    y = 60.0
    while y > 60 - Lr:
        w_ = rnd.uniform(6, 12); h_ = rnd.uniform(8, 26)
        for s in (-1, 1):
            xb = s * (16 + rnd.uniform(0, 3)); kids.append(box('bldg', (xb, y - w_ / 2, h_ / 2 - 0.6), (8.0, w_ - 0.6, h_), facade, bevel=0))
            for fz in range(2, int(h_ / 3)):
                for fy in range(int(w_ / 2.2)):
                    if rnd.random() < 0.45:
                        kids.append(box('bwin', (xb - s * 4.01, y - 1.0 - fy * 2.2, fz * 3.0 - 0.6), (0.02, 1.0, 1.3), win_on, bevel=0))
        y -= w_
    bpy.context.view_layer.update()
    for o in kids:
        mw = o.matrix_world.copy(); o.parent = W; o.matrix_world = mw
    if night:
        hdri_world('modern_buildings_night', 0.35)
        for l_ in (light('AREA', 'car_cabin_fill', (0, -0.4, R - 0.15), 60, (0.7, 0.8, 1.0), 2.0, aim=(0, 0, 0.8)),
                   light('AREA', 'car_dash_glow', (0, dy + 0.3, dz - 0.15), 25, (0.3, 0.6, 1.0), 1.2, aim=(0, 0.6, 1.4))):
            l_.visible_glossy = False; l_.visible_camera = False   # no white rectangles in the paint and glass
    else:
        hdri_world('shanghai_bund', 1.0)
        light('SUN', 'car_sun', (0, 0, 20), 3.0, (1.0, 0.95, 0.88), 0.02).rotation_euler = (math.radians(40), 0, math.radians(-30))
    return {'center': (0.0, 0.0), 'driver': (sx_, 0.0), 'passenger': (-sx_, 0.0), 'bounds': (-X, X, Y0, Y1, R), 'car': True}


def car_seat(name, x, y_back, z_top, width, m=None):
    """Bucket seat fitted to its occupant: cushion top at z_top, backrest front at y_back, headrest above."""
    m = m or bpy.data.materials.get('car_seatfab') or chars.mat('car_seatfab', (0.3, 0.27, 0.25), rough=0.85, bump=0.6)
    side = bpy.data.materials.get('car_plastic')
    cu = box(name, (x, y_back - 0.42, z_top - 0.14), (width, 0.95, 0.28), m, bevel=0.25)
    box(name + '_base', (x, y_back - 0.42, (z_top - 0.28) / 2), (width * 0.8, 0.8, max(0.05, z_top - 0.28)), side or m, bevel=0.1)
    bk = box(name + '_back', (x, y_back + 0.12, z_top + 0.55), (width, 0.24, 1.1), m, bevel=0.2, rot=(math.radians(-7), 0, 0))
    box(name + '_head', (x, y_back + 0.2, z_top + 1.3), (width * 0.55, 0.2, 0.3), m, bevel=0.35, rot=(math.radians(-7), 0, 0))
    for s in (-1, 1): box(name + '_bolster', (x + s * (width / 2 - 0.06), y_back - 0.42, z_top + 0.02), (0.14, 0.9, 0.12), m, bevel=0.4)
    return cu


def car_wheel(center, normal, r=0.3):
    """Steering wheel (rim, three spokes, hub with a horn logo) centred on the driver's hands, facing `normal`, and
    its column down into the dashboard."""
    M = chars.mat; rim = M('car_rim', (0.05, 0.05, 0.055), rough=0.5, bump=0.3); hub = M('car_hub', (0.09, 0.09, 0.1), rough=0.35)
    from mathutils import Vector
    n = Vector(normal).normalized(); rot = n.to_track_quat('Z', 'Y').to_euler()
    bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=0.035, major_segments=48, minor_segments=12, location=center, rotation=rot)
    w = bpy.context.active_object; w.name = 'car_wheel'; w.data.materials.append(rim)
    parts = [cyl('car_hub', tuple(Vector(center) + n * 0.02), 0.09, 0.06, hub, rot=tuple(rot))]
    for a in (90, 210, 330):
        sp = box('car_spoke', center, (r * 2 * 0.95 / 2, 0.05, 0.025), hub, bevel=0.2)
        sp.rotation_euler = rot; sp.rotation_euler.rotate_axis('Z', math.radians(a)); bpy.context.view_layer.update()
        sp.location = Vector(center) + (sp.matrix_world.to_3x3() @ Vector((r * 0.47, 0, 0)))
        parts.append(sp)
    col_end = Vector(center) + n * -0.55 + Vector((0, 0, -0.1))
    mid = (Vector(center) + col_end) / 2; d = (col_end - Vector(center))
    cc = cyl('car_column', tuple(mid), 0.06, d.length, hub); cc.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); parts.append(cc)
    group(w, parts); return w
