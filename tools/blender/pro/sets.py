# Sets for the 3D pro pipeline. Textures: Poly Haven (CC0), see assets/polyhaven/README.md.
import bpy, math, os, random
from mathutils import Vector
import chars

TEXDIR = os.path.join(os.path.dirname(__file__), '..', '..', '..', 'assets', 'polyhaven', 'tex')


def texmat(name, stem, scale=1.0, tint=None, rough_mul=1.0, nrm=1.0):
    """PBR material from a Poly Haven set (diff/nor_gl/rough), box-projected in object space (meters)."""
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; N = nt.nodes; L = nt.links; p = N['Principled BSDF']
    tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (scale,) * 3
    L.new(tc.outputs['Object'], mp.inputs['Vector'])

    def img(kind, color=True):
        t = N.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(os.path.join(TEXDIR, f'{stem}_{kind}_1k.jpg'))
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


def city(y0=3.0, seed=3):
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
    x = -6.0
    while x < 4.0:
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


def apartment():
    """Small night apartment: textured walls/floor, real window opening onto a skyline, curtains, shelf, poster, props."""
    M = chars.mat
    sc = bpy.context.scene
    wall = texmat('plaster', 'painted_plaster_wall', scale=0.6, tint=(0.42, 0.5, 0.62), nrm=0.6)
    floor = texmat('floor', 'wood_floor_deck', scale=0.45, tint=(0.75, 0.6, 0.5), rough_mul=0.8)
    box('floor', (0, 0, -0.05), (10, 10, 0.1), floor, bevel=0)
    back = box('back', (0, 2.2, 1.6), (10, 0.12, 3.4), wall, bevel=0)
    side = box('side', (-3.2, 0, 1.6), (0.12, 10, 3.4), wall, bevel=0)
    hole = box('hole', (-1.2, 2.2, 1.75), (1.5, 0.5, 1.25), M('x', (0, 0, 0)), bevel=0); hole.hide_render = True; hole.display_type = 'WIRE'
    bo = back.modifiers.new('win', 'BOOLEAN'); bo.object = hole; bo.operation = 'DIFFERENCE'
    trim = M('trim', (0.82, 0.8, 0.76), rough=0.45)
    box('baseboard', (0, 2.13, 0.06), (10, 0.03, 0.12), trim, bevel=0.2); box('baseboard_s', (-3.13, 0, 0.06), (0.03, 10, 0.12), trim, bevel=0.2)
    # window frame + mullions + sill
    for dx, dz, w, h in [(-0.78, 0, 0.07, 1.39), (0.78, 0, 0.07, 1.39), (0, 0.66, 1.63, 0.07), (0, -0.66, 1.63, 0.07), (0, 0, 0.04, 1.25), (0, 0.1, 1.5, 0.04)]:
        box('wf', (-1.2 + dx, 2.17, 1.75 + dz), (w, 0.14, h), trim, bevel=0.2)
    box('sill', (-1.2, 2.08, 1.08), (1.8, 0.2, 0.05), trim, bevel=0.2)
    city()
    fab = M('curtain', (0.55, 0.12, 0.09), rough=0.9, bump=0.3, sheen=0.6)
    curtain('curtL', -2.15, 2.75, 0.6, 2.7, fab, 2.05); curtain('curtR', -0.25, 2.75, 0.6, 2.7, fab, 2.05)
    cyl('rod', (-1.2, 2.05, 2.78), 0.012, 2.6, M('metal', (0.15, 0.15, 0.16), rough=0.3), rot=(0, math.pi / 2, 0))
    # rug, couch, floor lamp
    box('rug', (0.1, 0.35, 0.005), (2.8, 1.9, 0.012), M('rug', (0.32, 0.1, 0.09), rough=0.95, bump=0.6), bevel=0.3)
    couch = M('couch', (0.12, 0.24, 0.22), rough=0.85, bump=0.3, sheen=0.5)
    box('couch_base', (1.9, 1.75, 0.25), (2.0, 0.8, 0.45), couch); box('couch_back', (1.9, 2.05, 0.65), (2.0, 0.25, 0.7), couch)
    box('couch_armL', (0.95, 1.75, 0.45), (0.22, 0.8, 0.55), couch); box('couch_armR', (2.85, 1.75, 0.45), (0.22, 0.8, 0.55), couch)
    for i, cx in enumerate((1.45, 2.35)):
        box(f'cushion{i}', (cx, 1.7, 0.53), (0.86, 0.66, 0.14), couch, bevel=0.45)
    box('pillow', (1.2, 1.88, 0.72), (0.38, 0.14, 0.34), M('pillow', (0.85, 0.6, 0.2), rough=0.9, bump=0.3, sheen=0.5), bevel=0.45, rot=(0, 0.25, 0))
    metal = M('blackmetal', (0.04, 0.04, 0.045), rough=0.35)
    cyl('lamp_pole', (2.95, 1.75, 0.8), 0.015, 1.6, metal); cyl('lamp_base', (2.95, 1.75, 0.015), 0.16, 0.03, metal)
    shade = M('shade', (1.0, 0.85, 0.65), rough=0.8); s2 = shade.node_tree
    em = s2.nodes.new('ShaderNodeEmission'); em.inputs[0].default_value = (1, 0.7, 0.4, 1); em.inputs[1].default_value = 5
    ad = s2.nodes.new('ShaderNodeAddShader'); s2.links.new(s2.nodes['Principled BSDF'].outputs[0], ad.inputs[0]); s2.links.new(em.outputs[0], ad.inputs[1])
    s2.links.new(ad.outputs[0], s2.nodes['Material Output'].inputs[0])
    bpy.ops.mesh.primitive_cone_add(radius1=0.27, radius2=0.17, depth=0.32, location=(2.95, 1.75, 1.68), end_fill_type='NOTHING')
    o = bpy.context.object; o.data.materials.append(shade); o.modifiers.new('s', 'SOLIDIFY').thickness = 0.008
    # shelf with books on the side wall, poster on the back wall
    wood = M('shelfwood', (0.3, 0.17, 0.08), rough=0.5, bump=0.05)
    for z in (1.2, 1.6):
        box('shelf', (-3.0, 0.9, z), (0.28, 1.2, 0.035), wood, bevel=0.2)
    rnd = random.Random(11); yb = 0.36
    cols = [(0.5, 0.08, 0.06), (0.1, 0.22, 0.4), (0.75, 0.6, 0.2), (0.12, 0.3, 0.15), (0.85, 0.82, 0.75), (0.25, 0.12, 0.3)]
    for z in (1.2, 1.6):
        yb = 0.36
        while yb < 1.38:
            t = rnd.uniform(0.03, 0.06); h = rnd.uniform(0.18, 0.28)
            box('book', (-3.0, yb + t / 2, z + 0.0175 + h / 2), (0.2, t, h), M('book', rnd.choice(cols), rough=0.6), bevel=0.08)
            yb += t + 0.004
            if rnd.random() < 0.12: yb += 0.12
    box('poster_frame', (0.55, 2.13, 1.85), (0.62, 0.03, 0.86), metal, bevel=0.1)
    pm = bpy.data.materials.new('poster'); pm.use_nodes = True; pn = pm.node_tree.nodes; pl = pm.node_tree.links
    g = pn.new('ShaderNodeTexGradient'); g.gradient_type = 'SPHERICAL'; tc = pn.new('ShaderNodeTexCoord'); mpn = pn.new('ShaderNodeMapping')
    mpn.inputs['Location'].default_value = (-0.55, 0, -1.95); mpn.inputs['Scale'].default_value = (3.2, 3.2, 3.2)
    pl.new(tc.outputs['Object'], mpn.inputs['Vector']); pl.new(mpn.outputs['Vector'], g.inputs['Vector'])
    cr = pn.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].color = (0.9, 0.35, 0.1, 1); cr.color_ramp.elements[1].color = (0.98, 0.85, 0.4, 1)
    pl.new(g.outputs['Fac'], cr.inputs['Fac']); pl.new(cr.outputs['Color'], pn['Principled BSDF'].inputs['Base Color'])
    pn['Principled BSDF'].inputs['Roughness'].default_value = 0.35
    box('poster', (0.55, 2.11, 1.85), (0.54, 0.01, 0.78), pm, bevel=0)
    # gag props: Bix's pizza boxes, Brutus's dumbbell
    pz = M('pizzabox', (0.72, 0.55, 0.36), rough=0.85, bump=0.4)
    for i in range(3):
        box('pizza', (1.25 + 0.03 * i, 0.95 - 0.02 * i, 0.025 + 0.045 * i), (0.4, 0.4, 0.04), pz, bevel=0.1, rot=(0, 0, 0.15 * i - 0.1))
    iron = M('iron', (0.05, 0.05, 0.055), rough=0.3)
    cyl('db_bar', (-1.15, 0.75, 0.06), 0.014, 0.36, metal, rot=(0, math.pi / 2, 0.4))
    for s in (-1, 1):
        d = Vector((math.cos(0.4), math.sin(0.4), 0)) * 0.14 * s
        cyl('db_plate', (-1.15 + d.x, 0.75 + d.y, 0.06), 0.06, 0.05, iron, rot=(0, math.pi / 2, 0.4), verts=8)
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (0.012, 0.018, 0.045, 1)
