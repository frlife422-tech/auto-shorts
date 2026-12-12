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


def box(name, loc, dim, m, bevel=0.15, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(location=loc, rotation=rot); o = bpy.context.object; o.name = name
    o.scale = (dim[0] / 2, dim[1] / 2, dim[2] / 2); bpy.ops.object.transform_apply(scale=True)
    if bevel:
        bv = o.modifiers.new('bv', 'BEVEL'); bv.width = min(dim) * bevel; bv.segments = 3
    o.data.materials.append(m)
    for p in o.data.polygons: p.use_smooth = True
    return o


def cyl(name, loc, r, h, m, rot=(0, 0, 0), verts=32):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=h, location=loc, rotation=rot, vertices=verts)
    o = bpy.context.object; o.name = name; o.data.materials.append(m)
    for p in o.data.polygons: p.use_smooth = True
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


def prop(name, loc, rz=0.0, s=1.0, rx=0.0, ry=0.0):
    """Place a Poly Haven model (front faces -Y). rz in degrees turns it; s scales it."""
    src = _load(name)
    o = src.copy(); o.name = name; bpy.context.scene.collection.objects.link(o)
    o.location = loc; o.rotation_euler = (math.radians(rx), math.radians(ry), math.radians(rz)); o.scale = (s,) * 3
    return o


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
    cyl('logo', (loc[0], loc[1], loc[2] + 0.0405), 0.09, 0.002, red)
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
    pizza_box((0.15, 1.3, 0.39), 12); pizza_box((0.5, 1.15, 0.39), -20); pizza_box((0.5, 1.15, 0.43), -5)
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
    prop('ceiling_fan', (0.3, 0.6, H), 0, 0.9)
    light('POINT', 'fanlight', (0.3, 0.6, H - 0.55), 60, (1.0, 0.78, 0.55), 0.15)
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
