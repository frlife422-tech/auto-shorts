"""Blocky props the characters hold and use: phone (with a drawn screen), gift box (lid pops open), dumbbell,
workout plan sheet, pizza slice, pizza box, socks, cash. Same look as the characters (bevelled blocks).

Hand-held props are rigid on a hand bone, modelled around the rest-pose (T-pose) hand: arm along +-X, palm down,
thumb forward (-Y). Each maker returns the root object; show(ob, spans) keys its visibility (children follow).
"""
import os, math, bpy, bmesh
from mathutils import Vector, Matrix
import chars, blocky
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
FONT = os.path.join(ROOT, 'assets', 'fonts', 'InterDisplay-Black.otf')
M = chars.mat


def box(name, size, loc, mats, bevel=None, parent=None):
    me = bpy.data.meshes.new(name); bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts: v.co = Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2]))
    bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
    for m in (mats if isinstance(mats, (list, tuple)) else [mats]): me.materials.append(m)
    md = ob.modifiers.new('bevel', 'BEVEL'); md.width = bevel if bevel is not None else min(size) * 0.18; md.segments = 3
    md.limit_method = 'NONE'; md.harden_normals = True
    ob.location = loc; ob['prop'] = 1
    if parent is not None: ob.parent = parent
    return ob


def pmat(name, color, kind='plastic'):
    """Prop materials with close-up detail: bump relief + roughness variation per surface type.
    kinds: plastic, metal_scratched, metal_brushed, greasy (pizza), cheese, crust, cardboard, paper, wrap (gift paper),
    leather, foil (snack bag), rubber, wood."""
    P = {   # base roughness, metallic, bump strength, bump scale, rough variation (lo, hi), noise scale for it, sss
        'plastic': (0.35, 0.0, 0.05, 400, (0.3, 0.42), 30, 0), 'metal_scratched': (0.32, 1.0, 0.06, 0, (0.18, 0.55), 0, 0),
        'metal_brushed': (0.28, 1.0, 0.04, 0, (0.22, 0.34), 0, 0), 'greasy': (0.45, 0.0, 0.25, 160, (0.08, 0.6), 14, 0.15),
        'cheese': (0.4, 0.0, 0.35, 90, (0.12, 0.5), 10, 0.3), 'crust': (0.75, 0.0, 0.5, 120, (0.6, 0.85), 20, 0.05),
        'cardboard': (0.85, 0.0, 0.35, 260, (0.78, 0.92), 40, 0), 'paper': (0.8, 0.0, 0.12, 700, (0.72, 0.88), 50, 0),
        'wrap': (0.38, 0.0, 0.12, 500, (0.25, 0.45), 25, 0), 'leather': (0.55, 0.0, 0.3, 420, (0.4, 0.7), 18, 0),
        'foil': (0.22, 0.65, 0.55, 35, (0.12, 0.38), 12, 0), 'rubber': (0.8, 0.0, 0.25, 600, (0.7, 0.9), 30, 0),
        'wood': (0.6, 0.0, 0.2, 0, (0.5, 0.72), 0, 0), 'leaf': (0.45, 0.0, 0.15, 220, (0.35, 0.6), 20, 0.35),
        'ceramic': (0.3, 0.0, 0.06, 300, (0.22, 0.4), 15, 0), 'soil': (0.95, 0.0, 0.8, 140, (0.9, 1.0), 30, 0),
    }[kind]
    rough, metal, bs, bsc, (rlo, rhi), rsc, sss = P
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; pr = nt.nodes['Principled BSDF']
    pr.inputs['Base Color'].default_value = (*color, 1); pr.inputs['Metallic'].default_value = metal
    pr.inputs['Roughness'].default_value = rough
    if sss: pr.inputs['Subsurface Weight'].default_value = sss; pr.inputs['Subsurface Radius'].default_value = (0.3, 0.15, 0.05)
    tc = nt.nodes.new('ShaderNodeTexCoord'); L = nt.links.new
    if kind.startswith('metal'):   # scratches: stretched noise along one axis (brushed) + sparse deep scratches
        mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (900, 6, 900) if kind == 'metal_brushed' else (420, 4, 420)
        L(tc.outputs['Object'], mp.inputs['Vector'])
        nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Detail'].default_value = 8; L(mp.outputs['Vector'], nz.inputs['Vector'])
        rr = nt.nodes.new('ShaderNodeMapRange'); rr.inputs['To Min'].default_value = rlo; rr.inputs['To Max'].default_value = rhi
        L(nz.outputs['Fac'], rr.inputs['Value']); L(rr.outputs['Result'], pr.inputs['Roughness'])
        bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bs; bp.inputs['Distance'].default_value = 0.001
        L(nz.outputs['Fac'], bp.inputs['Height']); L(bp.outputs['Normal'], pr.inputs['Normal'])
        return m
    if kind == 'wood':
        wv = nt.nodes.new('ShaderNodeTexWave'); wv.inputs['Scale'].default_value = 6; wv.inputs['Distortion'].default_value = 6
        L(tc.outputs['Object'], wv.inputs['Vector'])
        bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bs; L(wv.outputs['Fac'], bp.inputs['Height'])
        L(bp.outputs['Normal'], pr.inputs['Normal']); return m
    nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = bsc; nz.inputs['Detail'].default_value = 6
    L(tc.outputs['Object'], nz.inputs['Vector'])
    bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bs; bp.inputs['Distance'].default_value = 0.002
    L(nz.outputs['Fac'], bp.inputs['Height']); L(bp.outputs['Normal'], pr.inputs['Normal'])
    nr = nt.nodes.new('ShaderNodeTexNoise'); nr.inputs['Scale'].default_value = rsc; nr.inputs['Detail'].default_value = 3
    L(tc.outputs['Object'], nr.inputs['Vector'])
    rr = nt.nodes.new('ShaderNodeMapRange'); rr.inputs['To Min'].default_value = rlo; rr.inputs['To Max'].default_value = rhi
    L(nr.outputs['Fac'], rr.inputs['Value']); L(rr.outputs['Result'], pr.inputs['Roughness'])
    return m


def img_mat(name, path, emit=0.0, rough=0.5, glass=False):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; p = nt.nodes['Principled BSDF']
    t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(path, check_existing=True)
    nt.links.new(t.outputs['Color'], p.inputs['Base Color']); p.inputs['Roughness'].default_value = rough
    if emit:
        nt.links.new(t.outputs['Color'], p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value = emit
    if glass:   # phone glass: a clear, sharp coat that catches reflections over the lit screen
        p.inputs['Coat Weight'].default_value = 1.0; p.inputs['Coat Roughness'].default_value = 0.02; p.inputs['Coat IOR'].default_value = 1.52
    return m


def plane(name, w, h, loc, rot, mat, parent=None):
    """Flat quad w x h (UV 0..1) in its local XY plane, normal +Z."""
    me = bpy.data.meshes.new(name)
    me.from_pydata([(-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0)], [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new(name='UVMap')
    for i, c in enumerate([(0, 0), (1, 0), (1, 1), (0, 1)]): uv.data[i].uv = c
    me.materials.append(mat); ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
    ob.location = loc; ob.rotation_euler = rot; ob['prop'] = 1
    if parent is not None: ob.parent = parent
    return ob


def on_hand(ob, arm, side='r', offset=(0, 0, 0), grip=True):
    """Rigidly attach `ob` (modelled around the origin) to the hand, at `offset` from the hand block centre
    (rest pose, armature space)."""
    sg = 1 if side == 'l' else -1
    c = arm.data.bones['hand_' + side].head_local + Vector((sg * 0.07 * blocky.unit(arm.name), 0, 0)) + Vector(offset)
    ad = arm.animation_data_create(); keep = ad.action; ad.action = None   # parent against the rest pose
    muted = [t.mute for t in ad.nla_tracks]
    for t in ad.nla_tracks: t.mute = True   # the NLA would pose the hand: the offset must be taken in the rest pose
    for pb in arm.pose.bones: pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0)
    blocky.parent(ob, arm, 'hand_' + side, Matrix.Translation(c))
    for t, m in zip(ad.nla_tracks, muted): t.mute = m
    ad.action = keep; bpy.context.scene.frame_set(bpy.context.scene.frame_current)
    if grip: seat(ob, arm, 'hand_' + side)
    else: ob['held_by'] = arm.name; ob['hand'] = 'hand_' + side; ob['grip'] = 'through'   # bar / stick runs through the fist
    return ob


def _bvh(objs):
    """World-space BVH (+ vertices) of evaluated meshes."""
    from mathutils.bvhtree import BVHTree
    dg = bpy.context.evaluated_depsgraph_get(); V, F = [], []
    for o in objs:
        if o.type != 'MESH': continue
        e = o.evaluated_get(dg); me = e.to_mesh(); mw = o.matrix_world; off = len(V)
        V += [mw @ v.co for v in me.vertices]; F += [[off + i for i in p.vertices] for p in me.polygons]
        e.to_mesh_clear()
    return (BVHTree.FromPolygons(V, F) if F else None), V


def tree_of(ob):
    return [ob] + list(ob.children_recursive)


def hand_parts(arm, bone):
    return [c for c in arm.children if c.parent_type == 'BONE' and c.parent_bone == bone and c.type == 'MESH' and not c.get('prop')]


def _inside(tree, v):
    """Ray parity: is point v inside the closed mesh of `tree`?"""
    d = Vector((0.5773, 0.5774, 0.5773)); p = v.copy(); n = 0
    for _ in range(40):
        hit = tree.ray_cast(p, d)
        if hit[0] is None: break
        n += 1; p = hit[0] + d * 1e-5
    return n % 2 == 1


def gap_between(tp, vp, th, vh):
    """Signed gap between two meshes: > 0 the clearance between them, < 0 how deep one is inside the other."""
    depth = 0.0
    for verts, tree in ((vp, th), (vh, tp)):
        for v in verts:
            q, n, _, d = tree.find_nearest(v)
            if q is not None and _inside(tree, v): depth = max(depth, d)
    if depth > 0 or tp.overlap(th): return -depth
    best = 1.0
    for verts, tree in ((vp, th), (vh, tp)):
        for v in verts:
            q, n, _, d = tree.find_nearest(v)
            if q is not None: best = min(best, d)
    return best


def signed_gap(prop_objs, hand_objs):
    """Smallest signed distance between the prop and the hand (< 0: pressed in, by that much)."""
    tp, vp = _bvh(prop_objs); th, vh = _bvh(hand_objs)
    if not tp or not th: return 1.0
    return gap_between(tp, vp, th, vh)


def seat(ob, arm, bone, press=0.004):
    """Firm grip: slide the held prop toward (or away from) the hand until it touches it, pressed `press` m into
    the palm (a blocky mitten closes on it). Run while the holding pose is applied; the parent link keeps it."""
    hp = hand_parts(arm, bone)
    if not hp: return 0.0
    bpy.context.view_layer.update()
    hc = sum((o.matrix_world.translation for o in hp), Vector()) / len(hp)
    d = ob.matrix_world.translation - hc
    if d.length < 1e-4: return 0.0
    d.normalize(); base = ob.matrix_world.copy()
    def g(t):
        ob.matrix_world = Matrix.Translation(d * t) @ base; bpy.context.view_layer.update()
        return signed_gap(tree_of(ob), hp)
    lo, hi = -0.25, 0.25   # g grows with t (moving away from the hand)
    if g(hi) < -press or g(lo) > -press: g(0.0); return 0.0
    for _ in range(18):
        mid = (lo + hi) / 2
        if g(mid) < -press: lo = mid
        else: hi = mid
    g(hi); ob['held_by'] = arm.name; ob['hand'] = bone
    return hi


def seat2(ob, arm, press=0.004):
    """Two-hand hold (gift, bag): find the spot between the palms (slide along the hand axis, forward/back, up/down)
    and the width (stretch along the hand axis) where both palms press `press` in and nothing sinks deeper."""
    hl, hr = hand_parts(arm, 'hand_l'), hand_parts(arm, 'hand_r')
    if not hl or not hr: return
    bpy.context.view_layer.update()
    cl = sum((o.matrix_world.translation for o in hl), Vector()) / len(hl)
    cr = sum((o.matrix_world.translation for o in hr), Vector()) / len(hr)
    ax = (cl - cr).normalized(); up = Vector((0, 0, 1)); fw = ax.cross(up).normalized()
    base = ob.matrix_world.copy(); objs = tree_of(ob); loc0 = base.translation.copy()
    body = [c for c in arm.children if c.type == 'MESH' and not c.get('prop') and not c.hide_render
            and not (c.parent_type == 'BONE' and c.parent_bone.startswith(('hand_', 'lowerarm_')))]
    def body_hit():
        tp, _ = _bvh(objs); tb, _ = _bvh(body)
        return len(tp.overlap(tb)) if tp and tb else 0
    def put(off, sc_):
        ob.matrix_world = Matrix.Translation(off) @ Matrix.Translation(loc0) @ Matrix.Scale(sc_, 4, ax) @ Matrix.Translation(-loc0) @ base
        bpy.context.view_layer.update()
    def fit(o2):   # balance along the axis, then stretch to close both gaps; returns (cost, offset, scale)
        lo, hi = -0.15, 0.15; sc_ = 1.0
        for _ in range(10):
            m = (lo + hi) / 2; put(o2 + ax * m, sc_)
            if signed_gap(objs, hl) > signed_gap(objs, hr): lo = m
            else: hi = m
        off = o2 + ax * (lo + hi) / 2; lo2, hi2 = 0.6, 1.6
        for _ in range(10):
            m = (lo2 + hi2) / 2; put(off, m)
            if max(signed_gap(objs, hl), signed_gap(objs, hr)) > -press: lo2 = m
            else: hi2 = m
        put(off, hi2); gl, gr = signed_gap(objs, hl), signed_gap(objs, hr)
        return abs(gl + press) + abs(gr + press) + 0.05 * min(body_hit(), 20), off, hi2   # never into the belly
    best = None
    for f in (0.0, 0.05, 0.1, 0.15, 0.2, -0.05):
        for z in (0.0, 0.06, -0.06):
            r = fit(fw * f + up * z)
            if best is None or r[0] < best[0]: best = r
            if best[0] < 0.004: break
        if best[0] < 0.004: break
    put(best[1], best[2])
    print('seat2', ob.name, 'cost', round(best[0] * 1000, 1), 'scale', round(best[2], 2), 'body', body_hit())
    ob['held_by'] = arm.name; ob['hand'] = 'hand_r'; ob['grip'] = 'both'


def hand_center(arm, side):
    """Armature-space centre of the posed hand block (call with the pose applied)."""
    pb = arm.pose.bones['hand_' + side]
    return (pb.matrix @ Vector((0, 0.07 * blocky.unit(arm.name), 0, 1))).to_3d()


def attach_posed(ob, arm, bone, act, loc, normal, up=(0, 0, 1), grip=True):
    """Parent `ob` to `bone` while the armature shows `act` (frame 1), so that in that pose the object sits at
    armature-space `loc` with its local -Z (screen / printed face) pointing along `normal` and +X along `up`."""
    ad = arm.animation_data_create(); keep = ad.action; ad.action = act
    bpy.context.scene.frame_set(1); bpy.context.view_layer.update()
    n = Vector(normal).normalized(); u = Vector(up); u = (u - n * u.dot(n)).normalized()
    z = -n; x = u; y = z.cross(x)
    R = Matrix((x, y, z)).transposed().to_4x4()
    blocky.parent(ob, arm, bone, Matrix.Translation(Vector(loc)) @ R)
    if grip: seat(ob, arm, bone)
    else: ob['held_by'] = arm.name; ob['hand'] = bone; ob['grip'] = 'through'
    ad.action = keep; bpy.context.scene.frame_set(1)
    return ob


def show(ob, spans, objs=None):
    """Visible only inside [(f0, f1), ...] (inclusive); keys hide_render/hide_viewport on the object and children."""
    objs = objs or [ob] + list(ob.children_recursive)
    for o in objs:
        o.hide_render = o.hide_viewport = True; o.keyframe_insert('hide_render', frame=0); o.keyframe_insert('hide_viewport', frame=0)
        for a, b in spans:
            o.hide_render = o.hide_viewport = False; o.keyframe_insert('hide_render', frame=a); o.keyframe_insert('hide_viewport', frame=a)
            o.hide_render = o.hide_viewport = True; o.keyframe_insert('hide_render', frame=b + 1); o.keyframe_insert('hide_viewport', frame=b + 1)


# ---------------------------------------------------------------- textures drawn with PIL
def _font(sz): return ImageFont.truetype(FONT, sz)


def phone_screen(path, title='Grandma', msgs=('opened the gift early!!',), kind='chat', accent=(52, 199, 89)):
    """A 540x1080 phone screen: chat bubbles, or a 'video' card with a play button and caption."""
    W, H = 540, 1080; im = Image.new('RGB', (W, H), (245, 245, 247)); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, 150), fill=(250, 250, 252)); d.line((0, 150, W, 150), fill=(210, 210, 215), width=3)
    d.ellipse((30, 45, 100, 115), fill=(255, 196, 120)); d.text((65, 80), title[0], font=_font(40), fill=(120, 60, 0), anchor='mm')
    # the title must fit the header (a long poll question was cut off at the edge): shrink, then wrap to 2 lines
    sz = 44
    while sz > 30 and _font(sz).getbbox(title)[2] > W - 150: sz -= 2
    tl = [title]
    if _font(sz).getbbox(title)[2] > W - 150:
        ws = title.split(); tl = [ws[0]]
        for w in ws[1:]:
            if len(tl) == 1 and _font(sz).getbbox(tl[0] + ' ' + w)[2] <= W - 150: tl[0] += ' ' + w
            elif len(tl) == 1: tl.append(w)
            else: tl[1] += ' ' + w
    for i, l in enumerate(tl):
        d.text((120, 80 + (i - (len(tl) - 1) / 2) * (sz + 6)), l, font=_font(sz), fill=(20, 20, 20), anchor='lm')
    y = 200
    if kind == 'video':
        d.rounded_rectangle((30, y, W - 30, y + 560), 30, fill=(40, 44, 52))
        d.polygon([(W / 2 - 50, y + 210), (W / 2 - 50, y + 350), (W / 2 + 70, y + 280)], fill=(255, 255, 255))
        y += 590
    for m in msgs:
        f = _font(38); words, lines, cur = m.split(), [], ''
        for w in words:
            tr = (cur + ' ' + w).strip()
            if f.getbbox(tr)[2] > W - 150 and cur: lines.append(cur); cur = w
            else: cur = tr
        lines.append(cur); h = 52 * len(lines) + 40
        d.rounded_rectangle((30, y, W - 60, y + h), 34, fill=(255, 255, 255), outline=(225, 225, 230), width=2)
        for i, l in enumerate(lines): d.text((60, y + 22 + i * 52), l, font=f, fill=(20, 20, 20))
        y += h + 26
    d.rounded_rectangle((30, H - 110, W - 30, H - 40), 35, fill=(255, 255, 255), outline=(215, 215, 220), width=3)
    d.ellipse((W - 100, H - 105, W - 40, H - 45), fill=accent)
    im.save(path); return path


def plan_sheet(path, title='BRUTUS 365', sub='WORKOUT PLAN', rows=('LEG DAY x2', 'LEG DAY x3', 'MORE LEGS', 'NO REST')):
    W, H = 600, 800; im = Image.new('RGB', (W, H), (250, 247, 238)); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, 170), fill=(216, 50, 47)); d.text((W / 2, 70), title, font=_font(72), fill=(255, 255, 255), anchor='mm')
    d.text((W / 2, 135), sub, font=_font(36), fill=(255, 230, 230), anchor='mm')
    for i, r in enumerate(rows):
        y = 230 + i * 130; d.rectangle((50, y, 100, y + 50), outline=(40, 40, 40), width=6)
        d.text((130, y + 25), r, font=_font(46), fill=(30, 30, 30), anchor='lm')
    im.save(path); return path


# ---------------------------------------------------------------- props
def phone(name, screen_png, scale=1.0):
    """Free phone: long axis X, screen on the -Z face (portrait: top of the screen toward +X)."""
    k = blocky.K * scale; L, Wd, T = 0.26 * k, 0.135 * k, 0.026 * k
    body = box(f'{name}_phone', (L, Wd, T), (0, 0, 0), pmat('phone_body', (0.03, 0.03, 0.035), 'metal_brushed'), bevel=0.014)
    plane(f'{name}_screen', Wd * 0.86, L * 0.9, (0, 0, -T / 2 - 0.0015), (math.pi, 0, math.pi / 2),
          img_mat('screen_' + os.path.basename(screen_png), screen_png, emit=1.4, rough=0.15, glass=True), parent=body)
    return body


def dumbbell(arm, side='r', mat_plate=None):
    k = blocky.K; aw = blocky.SPEC[arm.name]['armW'] * k
    bar = box(f'{arm.name}_db', (0.06 * k, aw * 2.3, 0.06 * k), (0, 0, 0), pmat('db_bar', (0.6, 0.6, 0.62), 'metal_scratched'), bevel=0.012)
    pm = mat_plate or pmat('db_plate', (0.08, 0.08, 0.09), 'metal_scratched')
    for s in (-1, 1):
        box(f'{arm.name}_db_plate', (0.22 * k, 0.09 * k, 0.22 * k), (0, s * aw * 0.95, 0), pm, bevel=0.025, parent=bar)
    return on_hand(bar, arm, side, (0, 0, 0), grip=False)


def sheet(name, png, scale=1.0):
    """Free sheet of paper: long axis X (top of the print toward +X), printed on the -Z face."""
    k = blocky.K * scale
    p = box(f'{name}_sheet', (0.4 * k, 0.3 * k, 0.008), (0, 0, 0), pmat('paper', (0.95, 0.94, 0.9), 'paper'), bevel=0.003)
    plane(f'{name}_sheet_print', 0.29 * k, 0.39 * k, (0, 0, -0.0055), (math.pi, 0, math.pi / 2), img_mat('plan_' + os.path.basename(png), png, emit=0.15), parent=p)
    return p


def gift(size=0.36, loc=(0, 0, 0), color=(0.75, 0.06, 0.08), ribbon=(0.95, 0.8, 0.2)):
    """Gift box with ribbon and bow; returns (box, lid). Held in both hands (attached to `side` hand) or standing at loc."""
    k = blocky.K; s = size * k; rm = pmat('ribbon', ribbon, 'wrap'); cm = pmat('giftpaper', color, 'wrap')
    b = box('gift', (s, s, s * 0.8), loc, cm, bevel=0.015)
    box('gift_rib_x', (s * 1.01, s * 0.14, s * 0.81), (0, 0, 0), rm, bevel=0.004, parent=b)
    box('gift_rib_y', (s * 0.14, s * 1.01, s * 0.81), (0, 0, 0), rm, bevel=0.004, parent=b)
    lid = box('gift_lid', (s * 1.08, s * 1.08, s * 0.18), (0, 0, s * 0.42), cm, bevel=0.015, parent=b)
    box('gift_lid_rx', (s * 1.09, s * 0.14, s * 0.19), (0, 0, 0), rm, bevel=0.004, parent=lid)
    box('gift_lid_ry', (s * 0.14, s * 1.09, s * 0.19), (0, 0, 0), rm, bevel=0.004, parent=lid)
    for r in (-1, 1):
        bw = box('gift_bow', (s * 0.3, s * 0.12, s * 0.16), (r * s * 0.13, 0, s * 0.15), rm, bevel=0.02, parent=lid)
        bw.rotation_euler.y = r * 0.45
    return b, lid


def open_lid(lid, frame, up=0.35):
    """Lid pops off: up and tilted over 6 frames, then stays."""
    z0 = lid.location.z; lid.keyframe_insert('location', frame=frame); lid.keyframe_insert('rotation_euler', frame=frame)
    lid.location.z = z0 + up * 0.7; lid.rotation_euler.x = -0.9; lid.location.y = -0.16   # pops up and AWAY from the holder
    lid.keyframe_insert('location', frame=frame + 6); lid.keyframe_insert('rotation_euler', frame=frame + 6)


def pizza_slice(arm, side='r'):
    k = blocky.K; sg = 1 if side == 'l' else -1; aw = blocky.SPEC[arm.name]['armW'] * k
    base = box(f'{arm.name}_slice', (0.24 * k, 0.16 * k, 0.025 * k), (0, 0, 0), pmat('cheese', (0.98, 0.72, 0.2), 'cheese'), bevel=0.01)
    box('crust', (0.05 * k, 0.17 * k, 0.04 * k), (sg * 0.11 * k, 0, 0.005), pmat('crust', (0.75, 0.45, 0.18), 'crust'), bevel=0.012, parent=base)
    for i, (x, y) in enumerate(((-0.04, 0.03), (0.03, -0.04), (-0.07, -0.02))):
        box('pep', (0.04 * k, 0.04 * k, 0.01), (sg * x * k, y * k, 0.016), pmat('pepperoni', (0.7, 0.1, 0.07), 'greasy'), bevel=0.008, parent=base)
    return on_hand(base, arm, side, (sg * 0.12, 0, -aw * 0.42))


def socks(arm, side='r'):
    k = blocky.K; sg = 1 if side == 'l' else -1; aw = blocky.SPEC[arm.name]['armW'] * k
    s = box(f'{arm.name}_sock', (0.06 * k, 0.07 * k, 0.26 * k), (0, 0, 0), pmat('sock', (0.9, 0.15, 0.15), 'rubber'), bevel=0.02)
    box('sock_foot', (0.06 * k, 0.15 * k, 0.07 * k), (0, -0.05 * k, -0.11 * k), pmat('sock_f', (0.9, 0.15, 0.15), 'rubber'), bevel=0.02, parent=s)
    box('sock_band', (0.065 * k, 0.075 * k, 0.05 * k), (0, 0, 0.1 * k), pmat('sockw', (0.95, 0.95, 0.95), 'rubber'), bevel=0.01, parent=s)
    return on_hand(s, arm, side, (sg * 0.03, 0, -aw * 0.4 - 0.13 * k))


# ---- money, card, wallet, sign, snacks (all original designs, no real brands)
def card_png(path, status='declined', lang='en', holder='BIX'):
    """Credit card face 640x400 with a big stamp: status 'approved' / 'declined' (EN) or APROVADO / RECUSADO (PT)."""
    W, H = 640, 400; im = Image.new('RGB', (W, H)); d = ImageDraw.Draw(im)
    for y in range(H):   # deep blue to purple gradient
        t = y / H; d.line([(0, y), (W, y)], fill=(int(40 + 70 * t), int(50 + 10 * t), int(140 + 40 * t)))
    d.rounded_rectangle((60, 130, 150, 200), 12, fill=(222, 186, 92)); d.line([(60, 165), (150, 165)], fill=(170, 135, 60), width=3)
    d.text((60, 40), 'BLOCK BANK', font=_font(44), fill=(255, 255, 255))
    d.text((60, 230), '4242  0000  0000  0420', font=_font(38), fill=(235, 235, 245))
    d.text((60, 310), holder, font=_font(34), fill=(235, 235, 245))
    ok = status == 'approved'
    word = {('en', True): 'APPROVED', ('en', False): 'DECLINED', ('pt', True): 'APROVADO', ('pt', False): 'RECUSADO'}[(lang, ok)]
    col = (40, 200, 90) if ok else (230, 40, 40)
    st = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ds = ImageDraw.Draw(st)
    f = _font(92); w = ds.textlength(word, font=f)
    ds.rounded_rectangle(((W - w) / 2 - 24, 120, (W + w) / 2 + 24, 250), 18, outline=col + (255,), width=12)
    ds.text(((W - w) / 2, 130), word, font=f, fill=col + (255,))
    im.paste(st.rotate(-12, resample=Image.BICUBIC), (0, 0), st.rotate(-12, resample=Image.BICUBIC))
    im.save(path); return path


def card(name, png, scale=1.0):
    """Free card: long axis X (top of the print toward +X), printed on the -Z face. Oversized for the blocky world."""
    k = blocky.K * scale; L, Wd = 0.2 * k, 0.125 * k
    c = box(f'{name}_card', (L, Wd, 0.008), (0, 0, 0), pmat('card_edge', (0.2, 0.22, 0.5), 'plastic'), bevel=0.003)
    plane(f'{name}_card_print', Wd * 0.98, L * 0.98, (0, 0, -0.0045), (math.pi, 0, math.pi / 2),
          img_mat('card_' + os.path.basename(png), png, emit=0.35, rough=0.25), parent=c)
    return c


def bill_png(path):
    W, H = 512, 230; im = Image.new('RGB', (W, H), (120, 180, 110)); d = ImageDraw.Draw(im)
    d.rectangle((10, 10, W - 10, H - 10), outline=(40, 100, 50), width=8)
    d.ellipse((W / 2 - 70, H / 2 - 80, W / 2 + 70, H / 2 + 80), fill=(150, 205, 140), outline=(40, 100, 50), width=6)
    d.rectangle((W / 2 - 30, H / 2 - 40, W / 2 + 30, H / 2 + 30), fill=(60, 120, 70))   # a blocky head portrait
    for x, y in ((30, 25), (W - 120, 25), (30, H - 80), (W - 120, H - 80)): d.text((x, y), '100', font=_font(48), fill=(30, 85, 40))
    im.save(path); return path


def _bill_mat(kit_dir):
    p = os.path.join(kit_dir, 'bill.png')
    if not os.path.exists(p): bill_png(p)
    return img_mat('bill', p, rough=0.7)


def cash(name, kit_dir, scale=1.0):
    """Stack of bills with a paper band: long axis X, top bill printed on -Z."""
    k = blocky.K * scale; L, Wd, T = 0.26 * k, 0.12 * k, 0.07 * k
    st = box(f'{name}_cash', (L, Wd, T), (0, 0, 0), pmat('cash_side', (0.55, 0.72, 0.5), 'paper'), bevel=0.006)
    box(f'{name}_cash_band', (0.05 * k, Wd * 1.02, T * 1.04), (0, 0, 0), pmat('cash_band', (0.95, 0.9, 0.7), 'paper'), bevel=0.003, parent=st)
    plane(f'{name}_cash_top', L * 0.98, Wd * 0.98, (0, 0, -T / 2 - 0.002), (math.pi, 0, 0), _bill_mat(kit_dir), parent=st)
    return st


def burst(name, center, frame, kit_dir=None, kind='bills', n=22, up=1.6, spread=1.4, life=46, floor=0.0, seed=3):
    """Things flying out of `center` (world) at `frame`: bills fluttering (money rain), chips, sparks of paper.
    Each piece follows a keyed arc, tumbles, and rests on the floor; hidden before `frame`."""
    import random
    r = random.Random(seed); k = blocky.K; out = []
    if kind == 'bills': mat = _bill_mat(kit_dir); size = (0.16 * k, 0.07 * k)
    else: mat = pmat('chip', (0.98, 0.78, 0.25), 'crust'); size = (0.05 * k, 0.04 * k)
    for i in range(n):
        if kind == 'bills': ob = plane(f'{name}_b{i}', size[0], size[1], center, (0, 0, 0), mat)
        else: ob = box(f'{name}_c{i}', (size[0], size[1], 0.008), center, mat, bevel=0.004)
        ob['prop'] = 1; ob['debris'] = 1   # loose pieces: QA ignores them for body interpenetration
        ang = r.uniform(0, 2 * math.pi); sp = r.uniform(0.3, 1.0) * spread; v_up = r.uniform(0.6, 1.0) * up
        rot0 = Vector((r.uniform(-3, 3), r.uniform(-3, 3), r.uniform(-3, 3)))
        g = 9.8 * (0.18 if kind == 'bills' else 0.6)   # bills float down (air drag), chips drop
        steps = 8
        for s_ in range(steps + 1):
            t = s_ / steps * life / 24.0
            x = center[0] + math.cos(ang) * sp * t * 0.9; y = center[1] + math.sin(ang) * sp * t * 0.9
            z = max(floor + 0.005, center[2] + v_up * t - 0.5 * g * t * t)
            ob.location = (x, y, z); ob.rotation_euler = rot0 * (t * (2.5 if kind == 'bills' else 4)) if z > floor + 0.01 else (0, 0, ang)
            ob.keyframe_insert('location', frame=frame + int(s_ / steps * life)); ob.keyframe_insert('rotation_euler', frame=frame + int(s_ / steps * life))
        show(ob, [(frame, frame + 100000)]); out.append(ob)
    return out


def wallet(name, scale=1.0):
    """Open, EMPTY wallet: flat leather block, the dark inside printed with stitching on -Z (long axis X)."""
    k = blocky.K * scale; L, Wd = 0.24 * k, 0.12 * k
    w = box(f'{name}_wallet', (L, Wd, 0.022 * k), (0, 0, 0), pmat('leather', (0.33, 0.18, 0.09), 'leather'), bevel=0.008)
    box(f'{name}_wallet_in', (L * 0.92, Wd * 0.85, 0.004), (0, 0, -0.011 * k), pmat('leather_in', (0.12, 0.07, 0.04), 'leather'), bevel=0.002, parent=w)
    box(f'{name}_wallet_fold', (0.012 * k, Wd * 0.9, 0.006), (0, 0, -0.0135 * k), M('stitch', (0.75, 0.6, 0.35), rough=0.7), bevel=0.002, parent=w)
    for side in (-1, 1):   # empty card slots on both halves
        for j in range(3):
            box(f'{name}_wallet_slot', (L * 0.36, 0.006, 0.003), (side * L * 0.24, Wd * (0.3 - j * 0.22), -0.0145 * k),
                M('slot', (0.22, 0.13, 0.07), rough=0.7), bevel=0.001, parent=w)
    return w


def moth(name, start, frame, path=((0.0, 0.0, 0.0), (0.15, -0.2, 0.35), (-0.1, -0.4, 0.7), (0.3, -0.6, 1.1)), life=40, scale=1.0):
    """A little moth flutters out of an empty wallet (world start), flapping its wings, then flies off."""
    k = blocky.K * scale; gm = M('moth', (0.55, 0.52, 0.48), rough=0.9)
    body = box(f'{name}_moth', (0.05 * k, 0.018 * k, 0.018 * k), start, gm, bevel=0.006)
    wings = []
    for s in (-1, 1):
        box(f'{name}_eye', (0.008 * k, 0.008 * k, 0.008 * k), (0.026 * k, s * 0.006 * k, 0.004 * k), M('moth_eye', (0.02, 0.02, 0.02), rough=0.3), bevel=0.002, parent=body)
        wg = box(f'{name}_wing', (0.035 * k, 0.05 * k, 0.003), (0, s * 0.03 * k, 0), gm, bevel=0.002, parent=body); wings.append((wg, s))
    for i, p in enumerate(path):
        f = frame + int(i / (len(path) - 1) * life)
        body.location = Vector(start) + Vector(p); body.keyframe_insert('location', frame=f)
    for f in range(frame, frame + life + 1, 2):   # flapping
        for wg, s in wings:
            wg.rotation_euler.x = s * (0.9 if (f // 2) % 2 else -0.4); wg.keyframe_insert('rotation_euler', index=0, frame=f)
    show(body, [(frame, frame + life)])
    return body


def sign_png(path, text='$0.00', sub='', bg=(255, 214, 10), fg=(20, 20, 20)):
    W, H = 900, 600; im = Image.new('RGB', (W, H), bg); d = ImageDraw.Draw(im)
    d.rectangle((14, 14, W - 14, H - 14), outline=fg, width=14)
    size = 220
    while size > 40 and d.textlength(text, font=_font(size)) > W - 90: size -= 8
    f = _font(size); w = d.textlength(text, font=f)
    d.text(((W - w) / 2, (H - size) / 2 - (50 if sub else 0)), text, font=f, fill=fg)
    if sub:
        fs = _font(70); ws = d.textlength(sub, font=fs); d.text(((W - ws) / 2, H - 150), sub, font=fs, fill=fg)
    im.save(path); return path


def sign(name, png, scale=1.0):
    """Placard on a stick: board printed on -Z (top toward +X), the stick runs from the board's bottom edge along -X."""
    k = blocky.K * scale; L, Wd = 0.42 * k, 0.6 * k
    b = box(f'{name}_sign', (L, Wd, 0.02), (0, 0, 0), pmat('sign_board', (0.78, 0.62, 0.42), 'cardboard'), bevel=0.006)
    plane(f'{name}_sign_print', Wd * 0.97, L * 0.97, (0, 0, -0.0115), (math.pi, 0, math.pi / 2), img_mat('sign_' + os.path.basename(png), png, emit=0.2), parent=b)
    box(f'{name}_sign_stick', (0.55 * k, 0.035 * k, 0.035 * k), (-L / 2 - 0.2 * k, 0, 0.02), pmat('stick', (0.6, 0.42, 0.25), 'wood'), bevel=0.006, parent=b)
    return b


def soda(name, scale=1.0):
    """Upright cup with lid and straw (+Z up), a stripe band on the front."""
    k = blocky.K * scale
    c = box(f'{name}_cup', (0.1 * k, 0.1 * k, 0.17 * k), (0, 0, 0), pmat('cup', (0.95, 0.95, 0.95), 'paper'), bevel=0.012)
    box(f'{name}_cup_band', (0.103 * k, 0.103 * k, 0.05 * k), (0, 0, 0.0), pmat('cup_band', (0.9, 0.15, 0.2), 'paper'), bevel=0.01, parent=c)
    box(f'{name}_cup_lid', (0.11 * k, 0.11 * k, 0.02 * k), (0, 0, 0.09 * k), pmat('cup_lid', (0.85, 0.85, 0.88), 'plastic'), bevel=0.006, parent=c)
    s = box(f'{name}_straw', (0.016 * k, 0.016 * k, 0.16 * k), (0.015 * k, 0, 0.16 * k), pmat('straw', (0.95, 0.85, 0.1), 'plastic'), bevel=0.004, parent=c)
    s.rotation_euler.y = 0.25
    return c


def chips(name, kit_dir, scale=1.0, label='CRUNCHO'):
    """Upright chips bag (+Z up) with crimped seals; the print faces -Y (front)."""
    k = blocky.K * scale; W, D, H = 0.22 * k, 0.08 * k, 0.3 * k
    p = os.path.join(kit_dir, f'chips_{label}.png')
    if not os.path.exists(p):
        im = Image.new('RGB', (440, 600), (230, 60, 40)); d = ImageDraw.Draw(im)
        d.ellipse((60, 230, 380, 520), fill=(255, 200, 60)); d.text((40, 70), label, font=_font(84), fill=(255, 255, 255))
        d.text((120, 340), 'XL', font=_font(110), fill=(200, 40, 30)); im.save(p)
    bag = box(f'{name}_chips', (W, D, H), (0, 0, 0), pmat('chips_bag', (0.9, 0.24, 0.16), 'foil'), bevel=0.02)
    for z in (H / 2, -H / 2):
        box(f'{name}_chips_seal', (W * 1.04, D * 0.4, 0.035 * k), (0, 0, z), pmat('chips_seal', (0.85, 0.85, 0.88), 'foil'), bevel=0.004, parent=bag)
    plane(f'{name}_chips_print', W * 0.9, H * 0.8, (0, -D / 2 - 0.004, 0), (math.pi / 2, 0, 0), img_mat('chips_' + label, p, emit=0.1, rough=0.35), parent=bag)
    return bag




def flour(name, kit_dir, scale=1.0, label='FLOUR'):
    """Upright kraft-paper flour sack (+Z up), folded top, the print (name + a wheat ear) faces -Y like chips()."""
    k = blocky.K * scale; W, D, H = 0.24 * k, 0.12 * k, 0.32 * k
    p = os.path.join(kit_dir, f'flour_{label}.png')
    if not os.path.exists(p):
        im = Image.new('RGB', (440, 600), (226, 208, 170)); d = ImageDraw.Draw(im)
        d.rectangle((24, 24, 416, 576), outline=(150, 40, 30), width=10)
        f = _font(96 if len(label) <= 5 else 78); tw = d.textlength(label, font=f)
        d.text(((440 - tw) / 2, 60), label, font=f, fill=(150, 40, 30))
        cx = 220   # wheat ear: stalk + grains in pairs
        d.line((cx, 520, cx, 250), fill=(176, 120, 40), width=10)
        for j in range(6):
            y = 280 + j * 38
            for sgn in (-1, 1): d.ellipse((cx + sgn * 26 - 22, y - 16, cx + sgn * 26 + 22, y + 16), fill=(200, 150, 50))
        d.ellipse((cx - 18, 236, cx + 18, 276), fill=(200, 150, 50)); d.text((150, 535), '5 kg', font=_font(40), fill=(120, 90, 60))
        im.save(p)
    paper = pmat('kraft', (0.82, 0.72, 0.55), 'paper')
    bag = box(f'{name}_flour', (W, D, H), (0, 0, 0), paper, bevel=0.012)
    box(f'{name}_flour_fold', (W * 0.98, D * 0.55, 0.05 * k), (0, 0, H / 2 + 0.02 * k), paper, bevel=0.006, parent=bag)
    plane(f'{name}_flour_print', W * 0.88, H * 0.82, (0, -D / 2 - 0.003, -0.01 * k), (math.pi / 2, 0, 0), img_mat('flour_' + label, p, emit=0.05, rough=0.8), parent=bag)
    return bag


def flour_burst(name, center, frame, n=34, seed=5, ceiling=None):
    """A sack bursting: a big cloud of white powder blocks (voxel dust) that swells around the holder and hangs in the
    air before thinning out, a jet shooting up to the ceiling, a few clumps dropping to the floor, and (when `ceiling`
    z is given) a white splat that stays on the ceiling."""
    import random
    r = random.Random(seed); k = blocky.K; out = []
    whites = [pmat(f'flour_dust{j}', c, 'paper') for j, c in enumerate(((0.97, 0.96, 0.93), (0.93, 0.92, 0.88), (0.99, 0.98, 0.96)))]
    top = (lambda sz: ceiling - sz) if ceiling else (lambda sz: center[2] + 2.0)
    def keyed(ob, pts):   # pts: [(frame, (x, y, z), scale)]
        for f_, xyz, sc_ in pts:
            ob.location = xyz; ob.scale = (max(sc_, 0.001),) * 3; ob.keyframe_insert('location', frame=f_); ob.keyframe_insert('scale', frame=f_)
    # 1) the cloud: big soft blocks bloom out in ~5 frames, drift up slowly, hang ~1.5 s, then thin away
    for i in range(26):
        sz = r.uniform(0.16, 0.32) * k; ob = box(f'{name}_cloud{i}', (sz, sz, sz), center, whites[i % 3], bevel=0.05)
        ob['prop'] = 1; ob['debris'] = 1; ob.rotation_euler = (r.uniform(0, 1), r.uniform(0, 1), r.uniform(0, 3))
        ang = r.uniform(0, 2 * math.pi); rad = r.uniform(0.15, 0.75); up = r.uniform(-0.25, 1.1)
        end = Vector((center[0] + math.cos(ang) * rad, center[1] + math.sin(ang) * rad * 0.7, min(top(sz), center[2] + up)))
        mid = Vector(center).lerp(end, 0.85); hang = r.randint(30, 44); drift = Vector((r.uniform(-0.1, 0.1), r.uniform(-0.1, 0.1), r.uniform(0.15, 0.35)))
        keyed(ob, [(frame, tuple(center), 0.15), (frame + 5, tuple(mid), 1.0), (frame + 12, tuple(end), 1.1),
                   (frame + hang, tuple(end + drift), 1.0), (frame + hang + 14, tuple(end + drift * 1.4), 0.0)])
        show(ob, [(frame, frame + hang + 14)]); out.append(ob)
    # 2) the jet: smaller blocks shooting straight up into the ceiling, sticking there a moment
    for i in range(16):
        sz = r.uniform(0.05, 0.11) * k; ob = box(f'{name}_jet{i}', (sz, sz, sz), center, whites[i % 3], bevel=0.2); ob['prop'] = 1; ob['debris'] = 1
        x_ = center[0] + r.uniform(-0.3, 0.3); y_ = center[1] + r.uniform(-0.3, 0.3); zt = top(sz); t_hit = r.randint(5, 9)
        keyed(ob, [(frame, tuple(center), 0.5), (frame + t_hit, (x_, y_, zt), 1.0), (frame + t_hit + 20, (x_, y_, zt), 1.0), (frame + t_hit + 30, (x_, y_, zt), 0.0)])
        show(ob, [(frame, frame + t_hit + 30)]); out.append(ob)
    # 3) clumps: fall and stay on the floor
    for i in range(10):
        sz = r.uniform(0.03, 0.05) * k; ob = box(f'{name}_clump{i}', (sz, sz, sz * 0.6), center, whites[i % 3], bevel=0.2); ob['prop'] = 1; ob['debris'] = 1
        ang = r.uniform(0, 2 * math.pi); sp = r.uniform(0.3, 0.9); pts = []
        for s_ in range(7):
            t = s_ / 6 * 0.7; z = max(0.012, center[2] + 1.2 * t - 4.9 * t * t)
            pts.append((frame + int(t * 24), (center[0] + math.cos(ang) * sp * t, center[1] + math.sin(ang) * sp * t, z), 1.0))
        keyed(ob, pts); show(ob, [(frame, frame + 100000)]); out.append(ob)
    if ceiling:   # the splat: a big blot + blobs around it, each a hair lower than the last (no coplanar overlap)
        parts = [box(f'{name}_splat', (0.85 * k, 0.65 * k, 0.006), (center[0], center[1], ceiling - 0.008), whites[0], bevel=0)]
        for j in range(12):
            a_ = r.uniform(0, 2 * math.pi); d_ = r.uniform(0.3, 0.7) * k; s2 = r.uniform(0.08, 0.24) * k
            parts.append(box(f'{name}_splat{j}', (s2, s2 * r.uniform(0.6, 1.0), 0.004), (center[0] + math.cos(a_) * d_, center[1] + math.sin(a_) * d_ * 0.8,
                             ceiling - 0.014 - j * 0.0025), whites[j % 3], bevel=0))
        for o_ in parts: o_['prop'] = 1; o_['debris'] = 1; show(o_, [(frame + 7, frame + 100000)])
        out += parts
    return out

# ---- plant, megaphone, lapel mic, pizza slice with a dangling cheese string
def plant(name, scale=1.6):
    """Potted plant (+Z up): glazed pot, soil, blocky leaves with subsurface (light glows through them)."""
    import random
    k = blocky.K * scale; r = random.Random(7)
    pot = box(f'{name}_pot', (0.2 * k, 0.2 * k, 0.2 * k), (0, 0, 0), pmat('pot', (0.72, 0.36, 0.2), 'ceramic'), bevel=0.015)
    box(f'{name}_pot_rim', (0.23 * k, 0.23 * k, 0.04 * k), (0, 0, 0.1 * k), pmat('pot_rim', (0.66, 0.32, 0.18), 'ceramic'), bevel=0.01, parent=pot)
    box(f'{name}_soil', (0.19 * k, 0.19 * k, 0.02 * k), (0, 0, 0.1 * k), pmat('soil', (0.12, 0.08, 0.05), 'soil'), bevel=0.004, parent=pot)
    lm = pmat('leaf', (0.12, 0.42, 0.12), 'leaf'); lm2 = pmat('leaf2', (0.2, 0.55, 0.15), 'leaf')
    for i in range(9):
        a = i / 9 * 2 * math.pi + r.uniform(-0.2, 0.2); h = r.uniform(0.18, 0.34) * k
        lf = box(f'{name}_leaf', (0.05 * k, 0.012 * k, h), (math.cos(a) * 0.035 * k, math.sin(a) * 0.035 * k, 0.11 * k + h / 2),
                 lm if i % 2 else lm2, bevel=0.006, parent=pot)
        tilt = r.uniform(0.35, 0.75); lf.rotation_euler = (-math.sin(a) * tilt, math.cos(a) * tilt, a + math.pi / 2)
        lf.location.x += math.cos(a) * h * tilt * 0.45; lf.location.y += math.sin(a) * h * tilt * 0.45
    return pot


def megaphone(name, scale=1.0):
    """Megaphone: the cone opens along +X (point +X away from the mouth), handle with a trigger below."""
    k = blocky.K * scale
    me = bpy.data.meshes.new(name); bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:   # taper: small square at -X (mouthpiece), wide at +X (bell)
        w = 0.06 if v.co.x < 0 else 0.17
        v.co = Vector((v.co.x * 0.3 * k, v.co.y * w * k * 2, v.co.z * w * k * 2))
    bm.to_mesh(me); bm.free()
    cone = bpy.data.objects.new(f'{name}_mega', me); bpy.context.scene.collection.objects.link(cone)
    me.materials.append(pmat('mega_body', (0.95, 0.85, 0.15), 'plastic'))
    md = cone.modifiers.new('bevel', 'BEVEL'); md.width = 0.012; md.segments = 3; md.limit_method = 'NONE'; md.harden_normals = True
    cone['prop'] = 1
    box(f'{name}_mega_bell', (0.02 * k, 0.33 * k, 0.33 * k), (0.15 * k, 0, 0), pmat('mega_rim', (0.15, 0.15, 0.16), 'rubber'), bevel=0.01, parent=cone)
    box(f'{name}_mega_mouth', (0.04 * k, 0.1 * k, 0.1 * k), (-0.16 * k, 0, 0), pmat('mega_rim', (0.15, 0.15, 0.16), 'rubber'), bevel=0.01, parent=cone)
    box(f'{name}_mega_handle', (0.05 * k, 0.05 * k, 0.14 * k), (-0.05 * k, 0, -0.1 * k), pmat('mega_handle', (0.15, 0.15, 0.16), 'rubber'), bevel=0.012, parent=cone)
    box(f'{name}_mega_trigger', (0.02 * k, 0.03 * k, 0.04 * k), (-0.02 * k, 0, -0.06 * k), pmat('mega_trig', (0.8, 0.1, 0.1), 'plastic'), bevel=0.005, parent=cone)
    return cone


def lapel_mic(arm, name=None):
    """Clip-on lapel mic on the chest (left side of the shirt), with its cable running down."""
    k = blocky.K; sp = blocky.SPEC[arm.name]; TD = sp.get('torsoD', 0.4) * k
    B = arm.data.bones['spine_03']; top = B.head_local
    pos = Vector((0.12 * k, -TD / 2 - 0.012, top.z + 0.05 * k))
    mic = box(f'{name or arm.name}_lav', (0.04 * k, 0.035 * k, 0.06 * k), (0, 0, 0), pmat('lav', (0.04, 0.04, 0.045), 'rubber'), bevel=0.006)
    box(f'{name or arm.name}_lav_clip', (0.022 * k, 0.012, 0.03 * k), (0, 0.012, -0.012 * k), pmat('lav_clip', (0.5, 0.5, 0.52), 'metal_brushed'), bevel=0.003, parent=mic)
    blocky.parent(mic, arm, 'spine_03', Matrix.Translation(pos))
    mic['held_by'] = arm.name; mic['hand'] = 'spine_03'; mic['grip'] = 'worn'
    return mic


def cheese_string(slice_ob, name, frame0, frame1, length=0.16):
    """A melted cheese string hanging from the slice tip, swinging (keyed pendulum with decay)."""
    k = blocky.K
    st = box(f'{name}_cheese_str', (0.018 * k, 0.012 * k, length * k), (0, 0, 0), pmat('cheese_str', (0.98, 0.76, 0.25), 'cheese'), bevel=0.005)
    st.parent = slice_ob; st.matrix_parent_inverse.identity()
    w = slice_ob.dimensions.x
    st.location = (-w * 0.45, 0, -length * k / 2)
    for f in range(frame0, frame1 + 1, 2):   # pendulum: about 0.9 s period, slowly damped
        t = (f - frame0) / 24.0; ang = 0.35 * math.exp(-t * 0.6) * math.sin(t * 7.0)
        st.rotation_euler = (ang, ang * 0.4, 0); st.keyframe_insert('rotation_euler', frame=f)
    return st
