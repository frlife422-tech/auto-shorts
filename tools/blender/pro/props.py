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


def img_mat(name, path, emit=0.0, rough=0.5):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; p = nt.nodes['Principled BSDF']
    t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(path, check_existing=True)
    nt.links.new(t.outputs['Color'], p.inputs['Base Color']); p.inputs['Roughness'].default_value = rough
    if emit:
        nt.links.new(t.outputs['Color'], p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value = emit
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


def on_hand(ob, arm, side='r', offset=(0, 0, 0)):
    """Rigidly attach `ob` (modelled around the origin) to the hand, at `offset` from the hand block centre
    (rest pose, armature space)."""
    sg = 1 if side == 'l' else -1
    c = arm.data.bones['hand_' + side].head_local + Vector((sg * 0.07 * blocky.K, 0, 0)) + Vector(offset)
    ad = arm.animation_data_create(); keep = ad.action; ad.action = None   # parent against the rest pose
    for pb in arm.pose.bones: pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0)
    blocky.parent(ob, arm, 'hand_' + side, Matrix.Translation(c))
    ad.action = keep; bpy.context.scene.frame_set(bpy.context.scene.frame_current)
    return ob


def hand_center(arm, side):
    """Armature-space centre of the posed hand block (call with the pose applied)."""
    pb = arm.pose.bones['hand_' + side]
    return (pb.matrix @ Vector((0, 0.07 * blocky.K, 0, 1))).to_3d()


def attach_posed(ob, arm, bone, act, loc, normal, up=(0, 0, 1)):
    """Parent `ob` to `bone` while the armature shows `act` (frame 1), so that in that pose the object sits at
    armature-space `loc` with its local -Z (screen / printed face) pointing along `normal` and +X along `up`."""
    ad = arm.animation_data_create(); keep = ad.action; ad.action = act
    bpy.context.scene.frame_set(1); bpy.context.view_layer.update()
    n = Vector(normal).normalized(); u = Vector(up); u = (u - n * u.dot(n)).normalized()
    z = -n; x = u; y = z.cross(x)
    R = Matrix((x, y, z)).transposed().to_4x4()
    blocky.parent(ob, arm, bone, Matrix.Translation(Vector(loc)) @ R)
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
    d.text((120, 80), title, font=_font(44), fill=(20, 20, 20), anchor='lm')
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
    body = box(f'{name}_phone', (L, Wd, T), (0, 0, 0), M('phone_body', (0.03, 0.03, 0.035), rough=0.25), bevel=0.014)
    plane(f'{name}_screen', Wd * 0.86, L * 0.9, (0, 0, -T / 2 - 0.0015), (math.pi, 0, math.pi / 2),
          img_mat('screen_' + os.path.basename(screen_png), screen_png, emit=1.4, rough=0.15), parent=body)
    return body


def dumbbell(arm, side='r', mat_plate=None):
    k = blocky.K; aw = blocky.SPEC[arm.name]['armW'] * k
    bar = box(f'{arm.name}_db', (0.06 * k, aw * 2.3, 0.06 * k), (0, 0, 0), M('db_bar', (0.6, 0.6, 0.62), rough=0.3), bevel=0.012)
    pm = mat_plate or M('db_plate', (0.08, 0.08, 0.09), rough=0.5)
    for s in (-1, 1):
        box(f'{arm.name}_db_plate', (0.22 * k, 0.09 * k, 0.22 * k), (0, s * aw * 0.95, 0), pm, bevel=0.025, parent=bar)
    return on_hand(bar, arm, side, (0, 0, 0))


def sheet(name, png, scale=1.0):
    """Free sheet of paper: long axis X (top of the print toward +X), printed on the -Z face."""
    k = blocky.K * scale
    p = box(f'{name}_sheet', (0.4 * k, 0.3 * k, 0.008), (0, 0, 0), M('paper', (0.95, 0.94, 0.9), rough=0.8), bevel=0.003)
    plane(f'{name}_sheet_print', 0.29 * k, 0.39 * k, (0, 0, -0.0055), (math.pi, 0, math.pi / 2), img_mat('plan_' + os.path.basename(png), png, emit=0.15), parent=p)
    return p


def gift(size=0.36, loc=(0, 0, 0), color=(0.75, 0.06, 0.08), ribbon=(0.95, 0.8, 0.2)):
    """Gift box with ribbon and bow; returns (box, lid). Held in both hands (attached to `side` hand) or standing at loc."""
    k = blocky.K; s = size * k; rm = M('ribbon', ribbon, rough=0.35); cm = M('giftpaper', color, rough=0.45)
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
    lid.location.z = z0 + up; lid.rotation_euler.x = 0.9; lid.location.y = 0.12
    lid.keyframe_insert('location', frame=frame + 6); lid.keyframe_insert('rotation_euler', frame=frame + 6)


def pizza_slice(arm, side='r'):
    k = blocky.K; sg = 1 if side == 'l' else -1; aw = blocky.SPEC[arm.name]['armW'] * k
    base = box(f'{arm.name}_slice', (0.24 * k, 0.16 * k, 0.025 * k), (0, 0, 0), M('cheese', (0.98, 0.72, 0.2), rough=0.5), bevel=0.01)
    box('crust', (0.05 * k, 0.17 * k, 0.04 * k), (sg * 0.11 * k, 0, 0.005), M('crust', (0.75, 0.45, 0.18), rough=0.7), bevel=0.012, parent=base)
    for i, (x, y) in enumerate(((-0.04, 0.03), (0.03, -0.04), (-0.07, -0.02))):
        box('pep', (0.04 * k, 0.04 * k, 0.01), (sg * x * k, y * k, 0.016), M('pepperoni', (0.7, 0.1, 0.07), rough=0.5), bevel=0.008, parent=base)
    return on_hand(base, arm, side, (sg * 0.12, 0, -aw * 0.42))


def socks(arm, side='r'):
    k = blocky.K; sg = 1 if side == 'l' else -1; aw = blocky.SPEC[arm.name]['armW'] * k
    s = box(f'{arm.name}_sock', (0.06 * k, 0.07 * k, 0.26 * k), (0, 0, 0), M('sock', (0.9, 0.15, 0.15), rough=0.9), bevel=0.02)
    box('sock_foot', (0.06 * k, 0.15 * k, 0.07 * k), (0, -0.05 * k, -0.11 * k), M('sock', (0.9, 0.15, 0.15)), bevel=0.02, parent=s)
    box('sock_band', (0.065 * k, 0.075 * k, 0.05 * k), (0, 0, 0.1 * k), M('sockw', (0.95, 0.95, 0.95), rough=0.9), bevel=0.01, parent=s)
    return on_hand(s, arm, side, (sg * 0.03, 0, -aw * 0.4 - 0.13 * k))
