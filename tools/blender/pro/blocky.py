"""Premium blocky Bix & Brutus for Blender/Cycles.

Identity comes from the original Three.js characters (engine3d/world.js SPEC: proportions, colours, faces).
Every part is a bevelled block rigidly parented to a bone of the Quaternius CC0 skeleton, whose rest pose is
re-laid to the blocky proportions while keeping every bone's orientation, so the Universal Animation Library
mocap clips drive the blocks directly. Faces are code-drawn decals (faces.py) streamed as an image sequence
onto the head's front face, composited over the skin in the shader.

    arm = blocky.build('bix', x=0.0)
    blocky.play(arm, clips['Idle_Loop'])
    blocky.face_track(arm, {frame: dict(emo=, vis=, blink=, look=)}, out_dir, frames)
"""
import bpy, bmesh, math, os
from mathutils import Vector, Matrix
import chars, faces

K = 1.06   # world scale of the old proportions (Bix ~1.6 m, Brutus ~1.95 m)


def lin(h):
    """'#rrggbb' or 0xrrggbb -> linear RGB tuple for Blender."""
    if isinstance(h, str): h = int(h.lstrip('#'), 16)
    c = [((h >> s) & 255) / 255 for s in (16, 8, 0)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)


SPEC = {
    'bix': dict(legLen=0.42, torsoH=0.56, torsoW=0.78, torsoD=0.5, head=0.52, armLen=0.52, armW=0.2, legW=0.26,
                skin=0xf2c6a0, shirt=0xe0a232, shirt2=0xc98b22, pants=0x8f9298, shoes=0x8a6a4e, sole=0xf0ece4, hair=0x4a2c1c),
    'brutus': dict(legLen=0.62, torsoH=0.82, torsoW=1.18, torsoD=0.62, head=0.4, armLen=0.95, armW=0.34, legW=0.34,
                   skin=0xe8b48c, shirt=0xd8322f, shirt2=0xb52825, pants=0x1f1f24, shoes=0xf4f4f4, sole=0xd8322f, hair=0xe3c46a),
}
SCALE = {'bix': 0.78, 'brutus': 1.13}   # Brutus stands 1.8x Bix (1.27 m and 2.29 m); the numbers above stay the original design
for _w, _k in SCALE.items(): SPEC[_w].update({k: v * _k for k, v in SPEC[_w].items() if isinstance(v, float)})
SHOE_H = 0.1


def unit(who):
    """Metres per design unit for this character's details (hair, cuffs, hands)."""
    return K * SCALE.get(who.split('.')[0], 1.0)


# ------------------------------------------------------------------ materials
def fabric(name, hexcol, rough=0.85, scale=900, bump=0.35, sheen=0.35, rib=0.0):
    m = chars.mat(name, lin(hexcol), rough=rough, bump=bump, sheen=sheen)
    nt = m.node_tree
    for n in nt.nodes:
        if n.type == 'TEX_NOISE': n.inputs['Scale'].default_value = scale
    if rib:   # ribbed knit (cuffs, hems): vertical bands added to the bump height
        p = nt.nodes['Principled BSDF']; b = next(n for n in nt.nodes if n.type == 'BUMP')
        w = nt.nodes.new('ShaderNodeTexWave'); w.wave_type = 'BANDS'; w.bands_direction = 'X'; w.inputs['Scale'].default_value = rib
        tc = nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(tc.outputs['Object'], w.inputs['Vector'])
        add = nt.nodes.new('ShaderNodeMath'); add.operation = 'ADD'
        noise = next(n for n in nt.nodes if n.type == 'TEX_NOISE')
        nt.links.new(noise.outputs['Fac'], add.inputs[0]); nt.links.new(w.outputs['Fac'], add.inputs[1])
        nt.links.new(add.outputs[0], b.inputs['Height']); b.inputs['Strength'].default_value = 0.5
    return m


def skin_mat(who, hexcol):
    m = chars.mat(who + '_skin', lin(hexcol), rough=0.48, sss=0.18, bump=0.04)
    p = m.node_tree.nodes['Principled BSDF']; p.inputs['Subsurface Radius'].default_value = (0.9, 0.4, 0.25)
    p.inputs['Subsurface Scale'].default_value = 0.03
    return m


def face_mat(who, base, img, glow=0.0):
    """Skin material whose base colour is the face decal composited over the skin (alpha = decal)."""
    m = base.copy(); m.name = who + '_face'; nt = m.node_tree; p = nt.nodes['Principled BSDF']
    t = nt.nodes.new('ShaderNodeTexImage'); t.image = img; t.extension = 'CLIP'; t.interpolation = 'Cubic'; t.name = 'FACE'
    uv = nt.nodes.new('ShaderNodeUVMap'); nt.links.new(uv.outputs['UV'], t.inputs['Vector'])
    mix = nt.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'
    src = p.inputs['Base Color'].links[0].from_socket if p.inputs['Base Color'].is_linked else None      # patterned mask (web): the decal lies over the pattern
    mix.inputs[6].default_value = p.inputs['Base Color'].default_value
    if src: nt.links.new(src, mix.inputs[6])
    nt.links.new(t.outputs['Alpha'], mix.inputs['Factor']); nt.links.new(t.outputs['Color'], mix.inputs[7])
    nt.links.new(mix.outputs[2], p.inputs['Base Color'])
    # painted features are not skin: no subsurface under eyes/mouth
    inv = nt.nodes.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1.0
    nt.links.new(t.outputs['Alpha'], inv.inputs[1])
    mul = nt.nodes.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'; mul.inputs[1].default_value = 0.18
    nt.links.new(inv.outputs[0], mul.inputs[0])
    if p.inputs['Subsurface Weight'].default_value > 0: nt.links.new(mul.outputs[0], p.inputs['Subsurface Weight'])
    if p.inputs['Metallic'].default_value > 0: mul.inputs[1].default_value = p.inputs['Metallic'].default_value; nt.links.new(mul.outputs[0], p.inputs['Metallic'])
    if p.inputs['Metallic'].default_value == 0:                                      # painted eyes and mouth are matt: a lamp in the mirror angle must not wash the expression out
        sp = nt.nodes.new('ShaderNodeMix'); sp.inputs[2].default_value = p.inputs['Specular IOR Level'].default_value * .6; sp.inputs[3].default_value = 0.0; nt.links.new(t.outputs['Alpha'], sp.inputs['Factor']); nt.links.new(sp.outputs[0], p.inputs['Specular IOR Level'])
    if glow: e = nt.nodes.new('ShaderNodeMath'); e.operation = 'MULTIPLY'; e.inputs[1].default_value = glow; nt.links.new(t.outputs['Alpha'], e.inputs[0]); nt.links.new(e.outputs[0], p.inputs['Emission Strength']); nt.links.new(t.outputs['Color'], p.inputs['Emission Color'])
    return m


# ------------------------------------------------------------------ geometry
def block(arm, bone, name, size, center, mats, bevel=None, front_mat=None, seg=3):
    """Bevelled box `size` (x, y, z) centred at armature-space `center` in the rest pose, rigid on `bone`.
    `front_mat`: material index 1 on the -Y face with a 0..1 UV square (face decal)."""
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts: v.co = Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2]))
    uvl = bm.loops.layers.uv.new('UVMap')
    for f in bm.faces:
        n = f.normal
        for l in f.loops:
            co = l.vert.co
            if abs(n.y) > 0.5: u, w = co.x / size[0] + 0.5, co.z / size[2] + 0.5
            elif abs(n.x) > 0.5: u, w = co.y / size[1] + 0.5, co.z / size[2] + 0.5
            else: u, w = co.x / size[0] + 0.5, co.y / size[1] + 0.5
            l[uvl].uv = (u, w)
        if front_mat is not None and n.y < -0.5: f.material_index = 1
    bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
    for m in (mats if isinstance(mats, (list, tuple)) else [mats]): me.materials.append(m)
    if front_mat is not None: me.materials.append(front_mat)
    bw = bevel if bevel is not None else min(size) * 0.16
    md = ob.modifiers.new('bevel', 'BEVEL'); md.width = bw; md.segments = seg; md.limit_method = 'NONE'
    md.harden_normals = True; md.miter_outer = 'MITER_ARC'
    parent(ob, arm, bone, Matrix.Translation(Vector(center)))
    return ob


def parent(ob, arm, bone, mw):
    ob.parent = arm; ob.parent_type = 'BONE'; ob.parent_bone = bone
    bpy.context.view_layer.update(); ob.matrix_world = arm.matrix_world @ mw


def relayout(arm, s):
    """Move the skeleton's joints to the blocky proportions, keeping each bone's direction and roll."""
    L = s['legLen'] * K; TH = s['torsoH'] * K; TW = s['torsoW'] * K; AL = s['armLen'] * K; AW = s['armW'] * K
    LW = s['legW'] * K; HS = s['head'] * K; top = L + TH
    lx = TW / 2 - LW / 2 - 0.04 * K; ax = TW / 2 + AW / 2; az = top - AW / 2
    knee = SHOE_H + (L - SHOE_H) * 0.5
    want = {   # bone: (head, length)
        'pelvis': ((0, 0, L), 0.1), 'spine_01': ((0, 0, L + 0.04), TH * 0.3), 'spine_02': ((0, 0, L + TH * 0.35), TH * 0.27),
        'spine_03': ((0, 0, L + TH * 0.62), TH * 0.36), 'neck_01': ((0, 0, top), 0.04), 'Head': ((0, 0, top + 0.04), HS * 0.5),
    }
    for side, sg in (('l', 1), ('r', -1)):
        want[f'clavicle_{side}'] = ((sg * 0.04, 0, az), ax - 0.04)
        want[f'upperarm_{side}'] = ((sg * ax, 0, az), AL * 0.5)
        want[f'lowerarm_{side}'] = ((sg * (ax + AL * 0.5), 0, az), AL * 0.5)
        want[f'hand_{side}'] = ((sg * (ax + AL), 0, az), 0.1)
        want[f'thigh_{side}'] = ((sg * lx, 0, L), L - knee)
        want[f'calf_{side}'] = ((sg * lx, 0, knee), knee - SHOE_H)
        want[f'foot_{side}'] = ((sg * lx, 0.02, SHOE_H), 0.12)
        want[f'ball_{side}'] = ((sg * lx, -0.1, 0.02), 0.06)
    bpy.context.view_layer.objects.active = arm; bpy.ops.object.mode_set(mode='EDIT')
    eb = arm.data.edit_bones
    old = {b.name: (b.head.copy(), b.tail.copy()) for b in eb}
    new_head = {}
    def place(b):
        oh, ot = old[b.name]; d = (ot - oh); ln = d.length; d.normalize()
        if b.name in want:
            h, length = want[b.name]; h = Vector(h)
        else:   # fingers, leaves: keep the offset from the parent, scaled to the block hand
            ph = new_head.get(b.parent.name) if b.parent else Vector()
            po = old[b.parent.name][0] if b.parent else Vector()
            f = AW / 0.09 if 'hand' in (b.parent.name if b.parent else '') or any(k in b.name for k in ('thumb', 'index', 'middle', 'ring', 'pinky')) else 1.0
            h = ph + (oh - po) * min(f, 2.5); length = ln * min(f, 2.5)
        roll = b.roll
        b.use_connect = False; b.head = h; b.tail = h + d * max(length, 0.01); b.roll = roll
        new_head[b.name] = h
        for c in b.children: place(c)
    for b in [b for b in eb if b.parent is None]: place(b)
    bpy.ops.object.mode_set(mode='OBJECT')
    arm['dims'] = [L, knee, LW, s['torsoD'] * globals()['K'], lx, TH]              # what sit() needs
    return dict(L=L, TH=TH, TW=TW, AL=AL, AW=AW, LW=LW, HS=HS, top=top, lx=lx, ax=ax, az=az, knee=knee)


# ------------------------------------------------------------------ characters
def build(who, x=0.0, face_dir=None):
    s = SPEC[who]; K = unit(who)
    objs = chars.import_gltf(chars.BODY)
    arm = next(o for o in objs if o.type == 'ARMATURE')
    for o in objs:
        if o is not arm: bpy.data.objects.remove(o, do_unlink=True)
    arm.name = who; arm.rotation_mode = 'XYZ'
    arm.data.display_type = 'STICK'
    g = relayout(arm, s); arm['blocky'] = True
    L, TH, TW, AL, AW, LW, HS, top = (g[k] for k in ('L', 'TH', 'TW', 'AL', 'AW', 'LW', 'HS', 'top'))
    TD = s['torsoD'] * globals()['K']
    skin = skin_mat(who, s['skin'])
    img = bpy.data.images.new(who + '_face', 8, 8, alpha=True)   # replaced by face_track(); blank until then
    img.pixels[:] = [0.0] * (8 * 8 * 4)
    fm = face_mat(who, skin, img)
    B = lambda bone, name, size, c, m, **k: block(arm, bone, f'{who}_{name}', size, c, m, **k)

    if who == 'bix':
        hood = fabric('bix_hoodie', s['shirt'], scale=700, bump=0.45, sheen=0.4)
        hood2 = fabric('bix_hoodie_rib', s['shirt2'], scale=700, bump=0.4, sheen=0.3, rib=160)
        pants = fabric('bix_pants', s['pants'], rough=0.9, scale=800, bump=0.4, sheen=0.25)
        shoe = chars.mat('bix_shoe', lin(s['shoes']), rough=0.55, bump=0.15)
        sole = chars.mat('bix_sole', lin(s['sole']), rough=0.6)
        string = chars.mat('bix_string', lin(0xf6f2ea), rough=0.7)
        # torso: hoodie in two parts (chest on spine_03, belly on pelvis) + rib hem, pocket, hood, strings
        B('spine_02', 'torso', (TW, TD, TH - 0.05 * K), (0, 0, L + TH / 2 + 0.025 * K), hood)
        B('spine_02', 'hem', (TW * 1.015, TD * 1.015, 0.075 * K), (0, 0, L + 0.035 * K), hood2)
        B('spine_02', 'pocket', (TW * 0.58, 0.035, TH * 0.24), (0, -TD * 0.5, L + TH * 0.22), hood2, bevel=0.012)
        B('spine_02', 'hood', (TW * 0.78, TD * 0.5, 0.2 * K), (0, TD * 0.28, top + 0.03 * K), hood2, bevel=0.05)
        for sx in (-0.075, 0.075):
            B('spine_02', 'string', (0.028, 0.028, 0.2 * K), (sx * K, -TD * 0.5 - 0.012, top - 0.13 * K), string, bevel=0.01)
            B('spine_02', 'aglet', (0.034, 0.034, 0.04), (sx * K, -TD * 0.5 - 0.012, top - 0.245 * K), sole, bevel=0.012)
        legm, shoem = pants, shoe
    else:
        tank = fabric('brutus_tank', s['shirt'], rough=0.7, scale=1200, bump=0.25, sheen=0.25)
        shorts = fabric('brutus_shorts', s['pants'], rough=0.55, scale=1000, bump=0.2, sheen=0.5)
        white = fabric('brutus_terry', 0xf7f7f4, rough=0.95, scale=500, bump=0.7, sheen=0.6)
        shoe = chars.mat('brutus_shoe', lin(s['shoes']), rough=0.45, bump=0.1)
        sole = chars.mat('brutus_sole', lin(s['sole']), rough=0.5)
        # torso: tank (chest + belly) with a skin scoop neckline and arm-holes, shorts waistband
        B('spine_02', 'torso', (TW, TD, TH - 0.06 * K), (0, 0, L + TH / 2 + 0.03 * K), tank)
        B('pelvis', 'waist', (TW * 0.985, TD * 0.985, 0.13 * K), (0, 0, L + 0.025 * K), shorts)
        B('spine_02', 'neckline', (TW * 0.36, 0.03, TH * 0.22), (0, -TD * 0.5 - 0.004, top - TH * 0.1), skin, bevel=0.03)
        B('spine_02', 'pec', (TW * 0.42, 0.02, 0.025), (0, -TD * 0.5 - 0.006, L + TH * 0.6), chars.mat('brutus_tank2', lin(s['shirt2']), rough=0.7), bevel=0.008)
        for sg in (1, -1):   # skin arm-hole panels on the chest sides
            B('spine_02', 'armhole', (0.03, TD * 0.62, TH * 0.34), (sg * (TW * 0.5 + 0.004), 0, top - TH * 0.17), skin, bevel=0.03)
        legm, shoem = skin, shoe
    # neck + head + ears
    B('neck_01', 'neck', (HS * 0.42, HS * 0.42, 0.08 * K), (0, 0, top + 0.02), skin)
    head = B('Head', 'head', (HS, HS, HS), (0, 0, top + 0.04 + HS / 2), skin, front_mat=fm, bevel=HS * 0.09, seg=4)
    for sg in (1, -1):
        B('Head', 'ear', (0.06 * K, 0.1 * K, 0.12 * K), (sg * (HS / 2 + 0.02), 0.02, top + 0.04 + HS * 0.47), skin, bevel=0.02)
    hz = top + 0.04 + HS
    if who == 'bix':
        hair = fabric('bix_hair', s['hair'], rough=0.7, scale=300, bump=0.5, sheen=0.3)
        B('Head', 'hair_cap', (HS + 0.06, HS + 0.06, 0.14 * K), (0, 0.01, hz + 0.04), hair)
        for tx, th, tz in ((-0.18, 0.1, 0.2), (0.05, 0.14, 0.18), (0.2, 0.08, 0.15), (-0.05, 0.1, -0.1), (0.15, 0.12, -0.05), (-0.2, 0.12, -0.12)):
            B('Head', 'tuft', (0.17 * K, 0.17 * K, th * K), (tx * K, -tz * K, hz + 0.1 + th * K / 2), hair, bevel=0.03)
        B('Head', 'fringe', (HS + 0.06, 0.1 * K, 0.12 * K), (0, -HS / 2 - 0.01, hz - 0.02), hair)
        for sg in (1, -1):
            B('Head', 'side_hair', (0.08 * K, HS * 0.9, 0.3 * K), (sg * (HS / 2 + 0.02), 0.03, hz - 0.15 * K), hair)
        B('Head', 'back_hair', (HS + 0.05, 0.08 * K, HS * 0.6), (0, HS / 2 + 0.02, hz - HS * 0.25), hair)
    else:
        hair = fabric('brutus_hair', s['hair'], rough=0.7, scale=300, bump=0.5, sheen=0.3)
        B('Head', 'flattop', (HS + 0.03, HS + 0.03, 0.09 * K), (0, 0, hz + 0.03), hair, bevel=0.02)
        band = B('Head', 'headband', (HS + 0.06, HS + 0.06, 0.085 * K), (0, 0, hz - 0.06 * K), white, bevel=0.03)
        B('Head', 'headband_stripe', (HS + 0.064, HS + 0.064, 0.02 * K), (0, 0, hz - 0.06 * K), sole, bevel=0.008)
    # arms
    for side, sg in (('l', 1), ('r', -1)):
        ax, az = g['ax'], g['az']
        sleeve = (hood if who == 'bix' else skin)
        B(f'upperarm_{side}', 'upperarm', (AL * 0.5 + AW * 0.15, AW, AW), (sg * (ax + AL * 0.25), 0, az), sleeve)
        B(f'lowerarm_{side}', 'forearm', (AL * 0.5, AW * 0.95, AW * 0.95), (sg * (ax + AL * 0.75), 0, az), sleeve)
        if who == 'bix':
            B(f'lowerarm_{side}', 'cuff', (0.06 * K, AW * 1.0, AW * 1.0), (sg * (ax + AL - 0.03 * K), 0, az), hood2, bevel=0.02)
        else:
            B(f'upperarm_{side}', 'delt', (AW + 0.06, AW + 0.08, AW + 0.06), (sg * (ax + 0.02), 0, az + 0.01), skin)
            B(f'lowerarm_{side}', 'wristband', (0.08 * K, AW * 1.04, AW * 1.04), (sg * (ax + AL - 0.06 * K), 0, az), white, bevel=0.025)
        B(f'hand_{side}', 'hand', (0.15 * K, AW * 0.62, AW * 0.9), (sg * (ax + AL + 0.07 * K), 0, az), skin, bevel=0.03)
        B(f'hand_{side}', 'thumb', (0.07 * K, AW * 0.3, AW * 0.3), (sg * (ax + AL + 0.04 * K), -AW * 0.38, az + AW * 0.12), skin, bevel=0.018)
    # legs
    for side, sg in (('l', 1), ('r', -1)):
        lx, knee = g['lx'], g['knee']
        B(f'thigh_{side}', 'thigh', (LW, LW, L - knee + 0.03), (sg * lx, 0, (L + knee) / 2), legm)
        B(f'calf_{side}', 'calf', (LW * 0.94, LW * 0.94, knee - SHOE_H + 0.02), (sg * lx, 0, (knee + SHOE_H) / 2 + 0.01), legm)
        if who == 'brutus':
            B(f'thigh_{side}', 'shorts_leg', (LW + 0.05, LW + 0.05, (L - knee) * 0.75), (sg * lx, 0, L - (L - knee) * 0.33), shorts)
            B(f'thigh_{side}', 'shorts_stripe', (0.02, LW * 0.3, (L - knee) * 0.75), (sg * (lx + (LW + 0.05) / 2 + 0.006), 0, L - (L - knee) * 0.33), white, bevel=0.006)
            B(f'calf_{side}', 'sock', (LW * 0.98, LW * 0.98, 0.09 * K), (sg * lx, 0, SHOE_H + 0.05 * K), white, bevel=0.02)
        else:
            B(f'calf_{side}', 'pant_cuff', (LW * 1.0, LW * 1.0, 0.06 * K), (sg * lx, 0, SHOE_H + 0.035 * K), pants, bevel=0.02)
        B(f'foot_{side}', 'shoe', (LW + 0.03, LW + 0.12, SHOE_H * 0.75), (sg * lx, -0.05, SHOE_H * 0.62), shoem, bevel=0.03)
        so = B(f'foot_{side}', 'sole', (LW + 0.045, LW + 0.135, SHOE_H * 0.3), (sg * lx, -0.05, SHOE_H * 0.15), sole, bevel=0.02)
        so.name = f'sole_{side}_{who}'
    arm.location.x = x
    arm['face_node'] = fm.name
    return arm


# ------------------------------------------------------------------ animation
def prep(arm, act, offset=0, leg_scale=None, loop=True):
    """Copy a mocap clip for the blocky rig: pelvis translation scaled to the shorter legs, rest-proportion scale
    keys flattened, spine/clavicle rotations damped, optional looping."""
    a = act.copy(); a.name = f'{arm.name}_{act.name}'
    k = leg_scale if leg_scale is not None else SPEC[arm.name]['legLen'] * K / 0.95
    for fc in chars.fcurves(a):
        if fc.data_path.startswith('pose.bones["pelvis"].location') or fc.data_path.startswith('pose.bones["root"].location'):
            for p in fc.keyframe_points:
                p.co.y *= k; p.handle_left.y *= k; p.handle_right.y *= k
        if fc.data_path.endswith('.scale'):
            for p in fc.keyframe_points: p.co.y = 1.0; p.handle_left.y = 1.0; p.handle_right.y = 1.0
        if loop and not any(m.type == 'CYCLES' for m in fc.modifiers): fc.modifiers.new('CYCLES')
        if offset:
            for p in fc.keyframe_points: p.co.x += offset; p.handle_left.x += offset; p.handle_right.x += offset
    damp(a, DAMP); canon_hemi(a)
    if any(k in act.name for k in LOCO): ground_loop(arm, a, offset)
    return a


def canon_hemi(a):
    """q and -q are the same rotation, but the NLA blends quaternions channel by channel: a clip keyed in the
    negative hemisphere (Jog/Walk thigh_r: w -1..-0.74) blended against the idle (w > 0) passes near zero and the
    leg swings through the floor mid-blend. Flip each bone's whole curve set to w >= 0 on average (continuity kept)."""
    by = {}
    for fc in chars.fcurves(a):
        if fc.data_path.endswith('rotation_quaternion'): by.setdefault(fc.data_path, {})[fc.array_index] = fc
    for fcs in by.values():
        if len(fcs) != 4 or not len(fcs[0].keyframe_points): continue
        ws = [kp.co.y for kp in fcs[0].keyframe_points]
        if sum(ws) / len(ws) >= 0: continue
        for fc in fcs.values():
            for kp in fc.keyframe_points: kp.co.y = -kp.co.y; kp.handle_left.y = -kp.handle_left.y; kp.handle_right.y = -kp.handle_right.y


_PH = {}


def _pose_at(a, t):
    """{bone: (quat channels, loc channels)} of action `a` at time t (F-curve modifiers, i.e. cycles, included)."""
    P = {}
    for fc in chars.fcurves(a):
        if '"' not in fc.data_path: continue
        b = fc.data_path.split('"')[1]; k = 'q' if fc.data_path.endswith('rotation_quaternion') else 'l' if fc.data_path.endswith('location') else None
        if k: P.setdefault(b, {'q': [1.0, 0, 0, 0], 'l': [0.0, 0, 0]})[k][fc.array_index] = fc.evaluate(t)
    return P


def blend_dip(arm, a, base, ends):
    """Lowest block point (m, < 0 = through the floor) while strip action `a` cross-fades with `base`:
    ends = [(action time of a, weight of a), ...]. Same channel-wise mix the NLA does."""
    ad = arm.animation_data_create(); keep = ad.action; nla = ad.use_nla; ad.use_nla = False; ad.action = None
    B = _pose_at(base, base.frame_range[0]); worst = 9.0
    for t, w in ends:
        A = _pose_at(a, t)
        for b in set(A) | set(B):
            pb = arm.pose.bones.get(b)
            if pb is None: continue
            qa = A.get(b, {}).get('q', [1, 0, 0, 0]); qb = B.get(b, {}).get('q', [1, 0, 0, 0])
            la = A.get(b, {}).get('l', [0, 0, 0]); lb = B.get(b, {}).get('l', [0, 0, 0])
            pb.rotation_mode = 'QUATERNION'
            pb.rotation_quaternion = [x * w + y * (1 - w) for x, y in zip(qa, qb)]
            pb.location = [x * w + y * (1 - w) for x, y in zip(la, lb)]
        bpy.context.view_layer.update(); worst = min(worst, mixamo_lowest(arm))
    for pb in arm.pose.bones: pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0)
    ad.action = keep; ad.use_nla = nla
    return worst


def mixamo_lowest(arm):
    import mixamo
    return mixamo.lowest(arm)


def base_action(arm):
    ad = arm.animation_data
    t = ad and ad.nla_tracks.get('base')
    return t.strips[0].action if t and len(t.strips) else None


def safe_end(arm, s, base=None):
    """Shift a looping strip's phase so its blend-out into `base` keeps every block above the floor (FK cross-fades
    of a bent running leg into a straight standing one swing the toes down through the floor)."""
    base = base or base_action(arm)
    n = s.action_frame_end - s.action_frame_start; bo = max(1, int(round(s.blend_out)))
    if n <= 1 or s.blend_out <= 0 or base is None: return s
    key = (arm.name, s.action.name, base.name, bo)
    if key not in _PH:
        best = (-9.0, 0.0)
        for c in range(int(n)):   # c = action phase at the start of the blend-out
            ends = [(s.action_frame_start + (c + k) % n, 1 - k / bo) for k in range(bo + 1)]
            best = max(best, (round(blend_dip(arm, s.action, base, ends), 3), c))
        _PH[key] = best
    dip, c = _PH[key]
    r = ((s.frame_end - s.blend_out - s.frame_start) / s.scale) % n
    d = (c - r) % n
    if d > 0.01:
        fs, fe = s.frame_start, s.frame_end
        s.action_frame_end += d; s.action_frame_start += d
        s.frame_end = fe; s.frame_start = fs
    print('safe_end', s.name, 'phase', c, 'dip cm', round(dip * 100, 1))
    return s


LOCO = ('Walk', 'Jog', 'Sprint', 'Crouch_Fwd', 'Run', 'Idle')   # loops with a foot always on (or just off) the floor
_GL = {}


def ground_loop(arm, a, offset=0):
    """The mocap pelvis height doesn't match the block legs (the soles sank 5-14 cm into the floor every step):
    per key, raise/lower the pelvis so the lowest block of the character sits exactly on the floor.
    Cached per character + source clip (same correction for every copy)."""
    import mixamo
    from mathutils import Vector as V
    path = 'pose.bones["pelvis"].location'
    fcs = {fc.array_index: fc for fc in chars.fcurves(a) if fc.data_path == path}
    if len(fcs) != 3: return
    key = (arm.name, a.name.split('_', 1)[1] if '_' in a.name else a.name, round(fcs[2].keyframe_points[0].co.y, 5))
    P = arm.data.bones['pelvis']; root = P.parent
    base = (root.matrix_local.inverted() @ P.matrix_local) if root else P.matrix_local
    Pp = root.matrix_local if root else Matrix()
    toloc = (base.inverted() @ Pp.inverted()).to_3x3()
    xs = sorted({round(kp.co.x, 3) for kp in fcs[0].keyframe_points})
    if key not in _GL:
        ad = arm.animation_data_create(); keep = ad.action; nla = ad.use_nla; ad.use_nla = False
        ad.action = a
        if hasattr(ad, 'action_slot') and len(a.slots): ad.action_slot = a.slots[0]
        sc = bpy.context.scene; f0 = sc.frame_current; corr = {}
        for x in xs:
            sc.frame_set(int(x), subframe=x - int(x)); corr[round(x - offset, 3)] = -mixamo.lowest(arm)
        ad.action = keep; ad.use_nla = nla; sc.frame_set(f0)
        _GL[key] = corr
    corr = _GL[key]
    for i, fc in fcs.items():
        for kp in fc.keyframe_points:
            d = (toloc @ V((0, 0, corr.get(round(kp.co.x - offset, 3), 0.0))))[i]
            kp.co.y += d; kp.handle_left.y += d; kp.handle_right.y += d


def play(arm, act, offset=0, leg_scale=None):
    """Mocap clip on the blocky rig as its active action (looping)."""
    a = prep(arm, act, offset, leg_scale)
    arm.animation_data_create(); arm.animation_data.action = a
    if hasattr(arm.animation_data, 'action_slot') and len(a.slots): arm.animation_data.action_slot = a.slots[0]
    return a


# how much of each mocap bone rotation the blocks keep (a realistic spine curve snaps a box torso in half)
DAMP = {'spine_01': 0.35, 'spine_02': 0.35, 'spine_03': 0.25, 'neck_01': 0.6, 'clavicle_l': 0.3, 'clavicle_r': 0.3}


def damp(a, amount):
    from mathutils import Quaternion
    I = Quaternion()
    for bone, t in amount.items():
        path = f'pose.bones["{bone}"].rotation_quaternion'
        ch = {fc.array_index: fc for fc in chars.fcurves(a) if fc.data_path == path}
        if len(ch) != 4: continue
        n = min(len(ch[i].keyframe_points) for i in range(4))
        for k in range(n):
            q = Quaternion([ch[i].keyframe_points[k].co.y for i in range(4)])
            r = I.slerp(q, t)
            for i in range(4):
                kp = ch[i].keyframe_points[k]; d = r[i] - kp.co.y
                kp.co.y += d; kp.handle_left.y += d; kp.handle_right.y += d


def face_track(arm, states, out_dir, frames):
    """Write the face decal for every frame in `frames` (state: dict for faces.draw, latest key <= frame wins)
    and stream them onto the head as an image sequence numbered by scene frame."""
    os.makedirs(out_dir, exist_ok=True)
    keys = sorted(states); cache = {}
    first = None
    for f in frames:
        st = states[max([k for k in keys if k <= f] or keys[:1])]
        key = tuple(sorted((k, tuple(v) if isinstance(v, (list, tuple)) else v) for k, v in st.items()))
        path = os.path.join(out_dir, f'{arm.name}_face_{f:04d}.png')
        if os.path.lexists(path): os.remove(path)   # a leftover of an earlier run is a hard link: saving over it would repaint every frame it shares
        if key not in cache: faces.draw(arm.name, **st).save(path); cache[key] = path
        else: os.link(cache[key], path)
        first = first or path
    m = bpy.data.materials[arm['face_node']]
    t = m.node_tree.nodes['FACE']
    img = bpy.data.images.load(first); img.source = 'SEQUENCE'; img.alpha_mode = 'STRAIGHT'
    t.image = img; u = t.image_user
    u.frame_start = 1; u.frame_offset = 0; u.frame_duration = max(frames); u.use_auto_refresh = True; u.use_cyclic = False
    return img
