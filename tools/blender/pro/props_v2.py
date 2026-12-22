"""Props for the v2 pilots. Every builder returns its root object; parts are parented to it. Every object built here
gets ob['prop'] = <root name>. Destruction props return (intact, pieces) for the director's mesh swap.

No silent fallbacks: a missing image / clip raises FileNotFoundError.
"""
import math, os, random
import bpy
from mathutils import Vector
from PIL import Image, ImageDraw, ImageFont
import props, blocky

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
FONT = os.path.join(ROOT, 'assets', 'fonts', 'InterDisplay-Black.otf')
ALIAS = {'fabric': 'rubber', 'metal': 'metal_brushed'}


def M(name, color, kind='plastic'):
    if name in bpy.data.materials: return bpy.data.materials[name]
    if kind == 'emit':
        m = bpy.data.materials.new(name); m.use_nodes = True; p = m.node_tree.nodes['Principled BSDF']
        p.inputs['Emission Color'].default_value = (*color, 1); p.inputs['Emission Strength'].default_value = 4.0
        m.diffuse_color = (*color, 1); return m
    m = props.pmat(name, color, ALIAS.get(kind, kind)); m.diffuse_color = (*color, 1)
    return m


def _font(sz):
    if not os.path.exists(FONT): raise FileNotFoundError(FONT)
    return ImageFont.truetype(FONT, sz)


def _tag(root):
    for o in [root] + list(root.children_recursive): o['prop'] = root.name
    return root


def _box(name, size, loc, m, parent=None, bevel=None):
    return props.box(name, size, loc, m, bevel=bevel, parent=parent)


def _img(path):
    if not os.path.exists(path): raise FileNotFoundError(path)
    return path


# ---------------------------------------------------------------- flour sack: intact + torn halves + dust emitter
def flour_sack(name, kit_dir):
    bag = props.flour(name, kit_dir, scale=1.25, label='FARINHA')
    W, D, H = (v * 1.25 * blocky.K for v in (0.24, 0.12, 0.32))
    kraft = M('kraft', (0.82, 0.72, 0.55), 'paper')
    halves = []
    for i, sg in enumerate((-1, 1)):   # two torn halves, hidden until the swap frame
        h = _box(f'{name}_half{i}', (W * 0.5, D * 0.9, H * 0.8), (sg * W * 0.25, 0, -H * 0.1), kraft, bevel=0.01)
        for j in range(3):   # ragged torn edge
            _box(f'{name}_rag{i}{j}', (0.03, D * 0.8, 0.06), (-sg * W * 0.25, 0, H * (0.3 - j * 0.12)), kraft, parent=h, bevel=0.004).rotation_euler.y = 0.5 * sg
        h.hide_render = h.hide_viewport = True; halves.append(h)
    return _tag(bag), halves


def dust(name, center, frame, n=40, seed=7, radius=1.4, up=1.6, life=60, size=(0.08, 0.22), floor=0.0, color=(0.97, 0.96, 0.93)):
    """Matte-sphere particle burst: each sphere scales 0 -> max -> 0 along a drifting path (no physics bake needed)."""
    r = random.Random(seed); mat = M(f'{name}_dust', color, 'paper'); out = []
    me = bpy.data.meshes.new(f'{name}_sph')
    import bmesh; bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=10, v_segments=6, radius=0.5); bm.to_mesh(me); bm.free()
    me.materials.append(mat)
    for p in me.polygons: p.use_smooth = True
    for i in range(n):
        ob = bpy.data.objects.new(f'{name}_p{i}', me); bpy.context.scene.collection.objects.link(ob)
        ob['prop'] = name; ob['debris'] = 1
        s = r.uniform(*size); a = r.uniform(0, math.tau); d = r.uniform(0.2, 1.0) * radius
        end = Vector((center[0] + math.cos(a) * d, center[1] + math.sin(a) * d * 0.8, max(floor + s, center[2] + r.uniform(-0.3, 1.0) * up)))
        t1 = frame + r.randint(4, 8); t2 = frame + int(life * r.uniform(0.5, 1.0))
        for f, loc, sc in ((frame - 1, center, 0.0), (frame, center, 0.3 * s), (t1, Vector(center).lerp(end, 0.8), s * 1.1),
                           (t2, end + Vector((0, 0, 0.15)), s), (t2 + 10, end + Vector((0, 0, 0.2)), 0.0)):
            ob.location = loc; ob.scale = (sc,) * 3
            ob.keyframe_insert('location', frame=f); ob.keyframe_insert('scale', frame=f)
        out.append(ob)
    return out


# ---------------------------------------------------------------- apron (worn by Bix; torn in two by Tony)
def apron(name, color=(0.12, 0.42, 0.22)):
    cloth = M(f'{name}_cloth', color, 'fabric'); strap = M(f'{name}_strap', (0.95, 0.95, 0.92), 'fabric')
    root = _box(f'{name}', (0.44, 0.03, 0.5), (0, 0, 0), cloth, bevel=0.01)
    _box(f'{name}_pocket', (0.3, 0.02, 0.12), (0, -0.022, -0.1), M(f'{name}_pocket', tuple(c * 0.8 for c in color), 'fabric'), parent=root, bevel=0.006)
    _box(f'{name}_bib', (0.26, 0.025, 0.18), (0, 0, 0.32), cloth, parent=root, bevel=0.008)
    _box(f'{name}_tie', (0.56, 0.02, 0.03), (0, 0.02, 0.2), strap, parent=root, bevel=0.004)
    halves = []
    for i, sg in enumerate((-1, 1)):
        h = _box(f'{name}_half{i}', (0.22, 0.03, 0.5), (sg * 0.11, 0, 0), cloth, bevel=0.008)
        for j in range(4):
            _box(f'{name}_fray{i}{j}', (0.02, 0.025, 0.05), (-sg * 0.11, 0, 0.2 - j * 0.13), strap, parent=h, bevel=0.003)
        h.hide_render = h.hide_viewport = True; halves.append(h)
    return _tag(root), halves


# ---------------------------------------------------------------- order printer + paper ribbon + ticket
def printer(name):
    body_m = M(f'{name}_body', (0.16, 0.16, 0.17), 'plastic')
    root = _box(name, (0.26, 0.3, 0.16), (0, 0, 0.08), body_m, bevel=0.02)
    _box(f'{name}_slot', (0.18, 0.02, 0.01), (0, -0.1, 0.165), M(f'{name}_slot', (0.02, 0.02, 0.02), 'plastic'), parent=root, bevel=0.002)
    _box(f'{name}_led', (0.02, 0.01, 0.01), (0.09, -0.151, 0.12), M(f'{name}_led', (0.1, 1.0, 0.2), 'emit'), parent=root, bevel=0.002)
    return _tag(root)


def ribbon(name, pts, frame0, frame1, width=0.08):
    """Paper ribbon along pts (world) that grows from the printer from frame0 to frame1 (curve bevel_factor_end)."""
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; sp = cu.splines.new('BEZIER')
    sp.bezier_points.add(len(pts) - 1)
    for bp, p in zip(sp.bezier_points, pts):
        bp.co = p; bp.handle_left_type = bp.handle_right_type = 'AUTO'
    cu.extrude = width / 2; cu.twist_mode = 'Z_UP'; cu.use_fill_caps = False
    ob = bpy.data.objects.new(name, cu); bpy.context.scene.collection.objects.link(ob)
    cu.materials.append(M(f'{name}_paper', (0.97, 0.96, 0.92), 'paper'))
    cu.bevel_factor_mapping_end = 'SPLINE'
    cu.bevel_factor_end = 0.0; cu.keyframe_insert('bevel_factor_end', frame=frame0)
    cu.bevel_factor_end = 1.0; cu.keyframe_insert('bevel_factor_end', frame=frame1)
    ob['prop'] = name
    return ob


def _fit(d, t, sz, w):
    """Largest font up to `sz` that keeps the whole text inside `w` pixels."""
    while d.textlength(t, font=_font(sz)) > w: sz -= 1
    return _font(sz)


def ticket_png(path, number='#900', lang='pt'):
    im = Image.new('RGB', (360, 560), (250, 249, 244)); d = ImageDraw.Draw(im); what = 'PEDIDO' if lang == 'pt' else 'ORDER'
    d.text((28, 24), "TONY'S PIZZA", font=_fit(d, "TONY'S PIZZA", 54, 304), fill=(30, 30, 30))
    d.line((28, 92, 332, 92), fill=(60, 60, 60), width=4)
    d.text((28, 110), what, font=_fit(d, what, 56, 304), fill=(40, 40, 40))
    d.text((28, 178), number, font=_fit(d, number, 170, 304), fill=(200, 30, 30))
    for k in range(5): d.line((28, 350 + k * 30, 332 - (k % 2) * 80, 350 + k * 30), fill=(120, 120, 120), width=6)
    im.save(path); return path


def _paper(name, w, h, mat):
    """Sheet printed on both sides: the text is never mirrored, whichever side the camera is on."""
    root = props.plane(name, w, h, (0, 0, 0), (math.pi / 2, 0, 0), mat)
    props.plane(f'{name}_back', w, h, (0, 0, -0.002), (0, math.pi, 0), mat, parent=root)
    return _tag(root)


def ticket(name, png): return _paper(name, 0.16, 0.25, props.img_mat(name, _img(png), emit=0.04, rough=0.8))


def bell(name):
    base = _box(name, (0.12, 0.12, 0.02), (0, 0, 0.01), M(f'{name}_base', (0.08, 0.08, 0.08), 'plastic'), bevel=0.008)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.055, location=(0, 0, 0.02), segments=16, ring_count=8)
    dome = bpy.context.object; dome.name = f'{name}_dome'; dome.scale.z = 0.8; dome.parent = base
    dome.data.materials.append(M(f'{name}_chrome', (0.85, 0.85, 0.88), 'metal'))
    return _tag(base)


# ---------------------------------------------------------------- CRT monitor playing a real clip
def crt(name, clip_path):
    _img(clip_path)
    case = M(f'{name}_case', (0.78, 0.74, 0.64), 'plastic')
    root = _box(name, (0.46, 0.42, 0.4), (0, 0, 0.2), case, bevel=0.03)
    _box(f'{name}_bezel', (0.42, 0.03, 0.34), (0, -0.21, 0.21), M(f'{name}_bezel', (0.2, 0.2, 0.2), 'plastic'), parent=root, bevel=0.01)
    _box(f'{name}_neck', (0.3, 0.2, 0.28), (0, 0.25, 0.18), case, parent=root, bevel=0.03)
    for i in range(2): _box(f'{name}_knob{i}', (0.03, 0.02, 0.03), (0.17, -0.225, 0.06 + i * 0.05), M(f'{name}_knob', (0.1, 0.1, 0.1), 'plastic'), parent=root, bevel=0.005)
    m = bpy.data.materials.new(f'{name}_screen'); m.use_nodes = True; nt = m.node_tree; N = nt.nodes
    for n in list(N): N.remove(n)
    out = N.new('ShaderNodeOutputMaterial'); em = N.new('ShaderNodeEmission'); em.inputs['Strength'].default_value = 2.2
    tex = N.new('ShaderNodeTexImage'); img = bpy.data.images.load(clip_path); img.source = 'MOVIE'; tex.image = img; tex.name = 'CLIP'
    tex.image_user.frame_duration = 72; tex.image_user.use_cyclic = True; tex.image_user.use_auto_refresh = True
    tc = N.new('ShaderNodeTexCoord'); wave = N.new('ShaderNodeTexWave'); wave.wave_type = 'BANDS'; wave.bands_direction = 'Y'
    wave.inputs['Scale'].default_value = 60.0; wave.inputs['Distortion'].default_value = 0.0
    ramp = N.new('ShaderNodeMapRange'); ramp.inputs['To Min'].default_value = 0.72; ramp.inputs['To Max'].default_value = 1.0
    mul = N.new('ShaderNodeMix'); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'; mul.inputs['Factor'].default_value = 1.0
    L = nt.links.new
    L(tc.outputs['UV'], tex.inputs['Vector']); L(tc.outputs['UV'], wave.inputs['Vector']); L(wave.outputs['Fac'], ramp.inputs['Value'])
    L(tex.outputs['Color'], mul.inputs[6]); L(ramp.outputs['Result'], mul.inputs[7]); L(mul.outputs[2], em.inputs['Color']); L(em.outputs[0], out.inputs[0])
    N.active = tex
    scr = props.plane(f'{name}_glass', 0.36, 0.27, (0, -0.226, 0.21), (math.pi / 2, 0, 0), m, parent=root)
    return _tag(root)


# ---------------------------------------------------------------- supermarket cart, chairs, sign
def cart(name):
    wire = M(f'{name}_wire', (0.75, 0.76, 0.78), 'metal'); red = M(f'{name}_red', (0.75, 0.08, 0.06), 'plastic')
    root = _box(name, (0.55, 0.014, 0.014), (0, 0, 0.42), wire, bevel=0.003); n = [0]                # wire basket: thin rods, see-through
    def rod(size, loc): _box(f'{name}_rod{n[0]}', size, loc, wire, parent=root, bevel=0.003); n[0] += 1
    t = 0.012
    for k in range(-4, 5): rod((0.55, t, t), (0, k * 0.105, 0.42))
    for k in range(-2, 3): rod((t, 0.85, t), (k * 0.13, 0, 0.42))
    for z in (0.56, 0.70):                                                                             # side rails
        for sx in (-1, 1): rod((t, 0.85, t), (sx * 0.275, 0, z))
        for sy in (-1, 1): rod((0.55, t, t), (0, sy * 0.425, z))
    for sx in (-1, 1): rod((0.024, 0.87, 0.024), (sx * 0.275, 0, 0.84))                                # top rim
    for sy in (-1, 1): rod((0.55, 0.024, 0.024), (0, sy * 0.425, 0.84))
    for sx in (-1, 1):
        for k in range(-4, 5): rod((t, t, 0.42), (sx * 0.275, k * 0.105, 0.63))
    for sy in (-1, 1):
        for k in range(-2, 3): rod((t, t, 0.42), (k * 0.13, sy * 0.425, 0.63))
    _box(f'{name}_handle', (0.6, 0.04, 0.04), (0, 0.5, 0.92), red, parent=root, bevel=0.01)
    for sx in (-1, 1):
        _box(f'{name}_post{sx}', (0.02, 0.1, 0.5), (sx * 0.27, 0.46, 0.68), wire, parent=root, bevel=0.004)
        for sy in (-1, 1):
            _box(f'{name}_leg{sx}{sy}', (0.025, 0.025, 0.36), (sx * 0.24, sy * 0.36, 0.22), wire, parent=root, bevel=0.004)
            w = _box(f'{name}_wheel{sx}{sy}', (0.03, 0.09, 0.09), (sx * 0.24, sy * 0.36, 0.045), M(f'{name}_rubber', (0.05, 0.05, 0.05), 'plastic'), parent=root, bevel=0.03)
    return _tag(root)


def chair(name, color=(0.85, 0.32, 0.1)):
    m = M(f'{name}_m', color, 'plastic'); legm = M('chair_leg', (0.6, 0.6, 0.62), 'metal')
    root = _box(name, (0.44, 0.42, 0.04), (0, 0, 0.45), m, bevel=0.012)
    _box(f'{name}_back', (0.44, 0.04, 0.42), (0, 0.2, 0.68), m, parent=root, bevel=0.012)
    for sx in (-1, 1):
        for sy in (-1, 1): _box(f'{name}_leg{sx}{sy}', (0.03, 0.03, 0.45), (sx * 0.19, sy * 0.18, 0.225), legm, parent=root, bevel=0.006)
    return _tag(root)


def sign_png(path, text, sub='', bg=(196, 160, 112), fg=(170, 20, 20)):
    im = Image.new('RGB', (640, 420), bg); d = ImageDraw.Draw(im)
    for k in range(40): d.line((0, k * 11, 640, k * 11 + 3), fill=tuple(c - 8 for c in bg), width=1)   # corrugation
    f = _font(170); w = d.textlength(text, font=f); d.text(((640 - w) / 2, 40), text, font=f, fill=fg)
    if sub: f2 = _font(70); w2 = d.textlength(sub, font=f2); d.text(((640 - w2) / 2, 270), sub, font=f2, fill=(40, 30, 20))
    im.save(path); return path


def chair_stack(name, n, sign_png_path):
    cols = [(0.85, 0.32, 0.1), (0.1, 0.45, 0.8), (0.2, 0.65, 0.3), (0.9, 0.75, 0.1), (0.8, 0.2, 0.5)]
    root = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(root)
    for i in range(n):
        c = chair(f'{name}_c{i}', cols[i % len(cols)]); c.parent = root; c.location = (0, 0.012 * i, 0.05 * i)
    s = props.plane(f'{name}_sign', 0.5, 0.33, (0, -0.26, 0.6 + 0.05 * n), (math.pi / 2, 0, 0), props.img_mat(f'{name}_sign', _img(sign_png_path), rough=0.9), parent=root)
    return _tag(root)


# ---------------------------------------------------------------- interrogation kit (P002)
def desk_lamp(name, temp=7500):
    m = M(f'{name}_m', (0.1, 0.12, 0.14), 'metal')
    root = _box(name, (0.16, 0.16, 0.03), (0, 0, 0.015), m, bevel=0.01)
    a = _box(f'{name}_arm', (0.025, 0.025, 0.42), (0, 0.02, 0.22), m, parent=root, bevel=0.005); a.rotation_euler.x = -0.35
    h = _box(f'{name}_head', (0.14, 0.18, 0.1), (0, -0.1, 0.42), m, parent=root, bevel=0.03); h.rotation_euler.x = 0.7
    L = bpy.data.lights.new(f'{name}_spot', 'SPOT'); L.energy = 120; L.spot_size = 0.9; L.spot_blend = 0.3
    L.use_temperature = True; L.temperature = temp
    lo = bpy.data.objects.new(f'{name}_spot', L); bpy.context.scene.collection.objects.link(lo); lo.parent = root
    lo.location = (0, -0.14, 0.38); lo.rotation_euler = (math.radians(-60), 0, 0)
    return _tag(root)


def tweezers(name):
    m = M(f'{name}_m', (0.8, 0.8, 0.82), 'metal')
    root = _box(name, (0.012, 0.16, 0.008), (0.008, 0, 0), m, bevel=0.002)
    _box(f'{name}_b', (0.012, 0.16, 0.008), (-0.016, 0, 0), m, parent=root, bevel=0.002)
    return _tag(root)


def crust(name):
    m = M(f'{name}_m', (0.72, 0.45, 0.2), 'paper')
    root = _box(name, (0.14, 0.04, 0.03), (0, 0, 0), m, bevel=0.012)
    for i, x in enumerate((-0.03, 0.02)):   # bite marks: two notches
        _box(f'{name}_bite{i}', (0.035, 0.045, 0.02), (x, -0.012, 0.012), M('bite', (0.95, 0.85, 0.6), 'paper'), parent=root, bevel=0.01)
    return _tag(root)


def receipt_png(path, lines):
    im = Image.new('RGB', (300, 520), (250, 249, 244)); d = ImageDraw.Draw(im); y = 24
    for i, t in enumerate(lines):
        sz = 52 if i == 0 else 40
        while d.textlength(t, font=_font(sz)) > 256: sz -= 1   # the whole line fits the paper
        d.text((24, y), t, font=_font(sz), fill=(30, 30, 30) if i else (190, 30, 30)); y += sz + 14
    im.save(path); return path


def receipt(name, png):
    return _paper(name, 0.2, 0.35, props.img_mat(name, _img(png), emit=0.04, rough=0.85))


def blanket(name, size=(1.1, 0.9), color=(0.35, 0.3, 0.62)):
    m = M(f'{name}_m', color, 'fabric')
    root = _box(name, (size[0], size[1], 0.05), (0, 0, 0), m, bevel=0.02)
    for i in range(3): _box(f'{name}_fold{i}', (size[0] * 0.95, 0.12, 0.06), (0, -size[1] * 0.3 + i * 0.3, 0.03), m, parent=root, bevel=0.03)
    return _tag(root)


def pizza_box7(name):
    """Open pizza box, 7 slices and the gap of the 8th (P002 beat 1)."""
    cardboard = M(f'{name}_card', (0.78, 0.62, 0.4), 'paper'); dough = M(f'{name}_dough', (0.86, 0.62, 0.3), 'paper')
    sauce = M(f'{name}_top', (0.92, 0.72, 0.25), 'paper'); pep = M(f'{name}_pep', (0.7, 0.12, 0.08), 'paper')
    root = _box(name, (0.46, 0.46, 0.04), (0, 0, 0.02), cardboard, bevel=0.006)
    lid = _box(f'{name}_lid', (0.46, 0.46, 0.02), (0, 0.23, 0.25), cardboard, parent=root, bevel=0.006); lid.rotation_euler.x = math.radians(80)
    lid.name = f'{name}_lid'
    for i in range(7):   # wedges as stepped blocks around the centre, slot 7 left empty
        a = (i + 0.5) / 8 * math.tau
        for j, (rr, sz) in enumerate(((0.07, 0.07), (0.13, 0.09), (0.18, 0.08))):
            p = _box(f'{name}_s{i}_{j}', (sz, sz * 0.8, 0.02), (math.cos(a) * rr, math.sin(a) * rr, 0.05), sauce if j < 2 else dough, parent=root, bevel=0.006)
            p.rotation_euler.z = a
        _box(f'{name}_pep{i}', (0.03, 0.03, 0.006), (math.cos(a) * 0.12, math.sin(a) * 0.12, 0.062), pep, parent=root, bevel=0.008)
    return _tag(root)


def pizza_box_closed(name, crumbs=True):
    """P002 'Prova B': an empty delivery box (lid shut, grease spot, crumbs around it)."""
    cardboard = M(f'{name}_card', (0.74, 0.58, 0.38), 'paper'); red = M(f'{name}_logo', (0.7, 0.08, 0.05), 'paper')
    root = _box(name, (0.46, 0.46, 0.05), (0, 0, 0.025), cardboard, bevel=0.006)
    _box(f'{name}_logo', (0.16, 0.16, 0.002), (0, 0, 0.051), red, parent=root, bevel=0.3)
    _box(f'{name}_grease', (0.09, 0.07, 0.002), (0.12, -0.1, 0.051), M(f'{name}_grease', (0.55, 0.4, 0.22), 'paper'), parent=root, bevel=0.4)
    if crumbs:
        r = random.Random(5); dough = M(f'{name}_crumb', (0.82, 0.58, 0.28), 'paper')
        for i in range(9):
            a = r.random() * math.tau; d = 0.27 + r.random() * 0.12
            _box(f'{name}_crumb{i}', (0.025, 0.02, 0.012), (math.cos(a) * d, math.sin(a) * d, -0.02), dough, parent=root, bevel=0.3)
    return _tag(root)


def dust_outline(name, x0, x1, y0, y1):
    """P003 ending: the couch's dusty outline on the floor (four thin grey strips around a clean rectangle)."""
    m = M(f'{name}_m', (0.55, 0.52, 0.48), 'paper'); w = 0.06
    root = _box(name, (x1 - x0 + w, w, 0.004), ((x0 + x1) / 2, y0, 0.003), m, bevel=0)
    _box(f'{name}_n', (x1 - x0 + w, w, 0.004), (0, y1 - y0, 0), m, parent=root, bevel=0)
    for sx, x in ((0, x0), (1, x1)): _box(f'{name}_side{sx}', (w, y1 - y0, 0.004), (x - (x0 + x1) / 2, (y1 - y0) / 2, 0), m, parent=root, bevel=0)
    return _tag(root)


BUILDERS = dict(printer=printer, bell=bell, ticket=ticket, cart=cart, chair=chair, chair_stack=chair_stack, crt=crt,
                desk_lamp=desk_lamp, tweezers=tweezers, crust=crust, receipt=receipt, blanket=blanket, pizza_box7=pizza_box7,
                pizza_box_closed=pizza_box_closed, dust_outline=dust_outline)
