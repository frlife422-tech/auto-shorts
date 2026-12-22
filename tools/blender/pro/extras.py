"""Procedural blocky figurants (Tony, Grandma, customers, pedestrians, delivery guy) on the same Quaternius skeleton
as Bix & Brutus, so every clip, pose and face decal works on them.

    arm = extras.build('cust_c', dict(base='mid', shirt=0x3a7bd5, acc='cap', seed=4))

look keys: base ('small' | 'mid' | 'big' | 'old'), scale (overall height factor), skin, shirt, shirt2, pants, shoes,
hair, acc ('cap' | 'glasses' | 'hair_long' | 'bald' | 'bun' | 'chef' | 'mustache' list allowed), apron (hex), seed.
Every extra is registered in blocky.SPEC and faces.LOOK under its own name (face_track / acting read those).
"""
import zlib
import random
import bpy
from mathutils import Vector
import blocky, chars, faces

BASES = {   # proportions (blocky.SPEC units) between Bix (small) and Brutus (big)
    'small': dict(legLen=0.44, torsoH=0.58, torsoW=0.74, torsoD=0.46, head=0.46, armLen=0.55, armW=0.19, legW=0.24),
    'mid': dict(legLen=0.52, torsoH=0.64, torsoW=0.82, torsoD=0.5, head=0.44, armLen=0.66, armW=0.21, legW=0.27),
    'big': dict(legLen=0.56, torsoH=0.74, torsoW=1.0, torsoD=0.62, head=0.44, armLen=0.74, armW=0.26, legW=0.31),
    'old': dict(legLen=0.4, torsoH=0.56, torsoW=0.74, torsoD=0.5, head=0.46, armLen=0.55, armW=0.19, legW=0.24),
}
SKINS = [0xf2c6a0, 0xe0a882, 0xc68863, 0x9a6544, 0x6e4630, 0xf5d2b8]
SHIRTS = [0x3a7bd5, 0x2f9e6e, 0x8e44ad, 0xe67e22, 0x16a085, 0xc0392b, 0x7f8c8d, 0x2c3e50, 0xd4ac0d, 0xff6f91]
PANTS = [0x2c3e50, 0x34495e, 0x5d4037, 0x1f1f24, 0x546e7a, 0x37474f]
HAIRS = [0x2b1a10, 0x4a2c1c, 0x111111, 0x8d6e63, 0xd7b56d, 0x9e9e9e]
EYES = [(52, 32, 20), (40, 64, 96), (30, 90, 60), (60, 40, 30)]


def spec_for(name, look):
    rnd = random.Random(look.get('seed', zlib.crc32(name.encode()) % 9973))
    s = dict(BASES[look.get('base', 'mid')])
    k = look.get('scale', 1.0)
    for key in ('legLen', 'torsoH', 'armLen'): s[key] *= k
    for key in ('torsoW', 'torsoD'): s[key] *= look.get('girth', 1.0)
    s.update(skin=look.get('skin', rnd.choice(SKINS)), shirt=look.get('shirt', rnd.choice(SHIRTS)),
             pants=look.get('pants', rnd.choice(PANTS)), shoes=look.get('shoes', rnd.choice([0x3e2723, 0x212121, 0xeeeeee, 0x795548])),
             sole=0xe8e4dc, hair=look.get('hair', rnd.choice(HAIRS)))
    s['shirt2'] = look.get('shirt2', _shade(s['shirt'], 0.8))
    return s, rnd


def _shade(h, f):
    r, g, b = (h >> 16) & 255, (h >> 8) & 255, h & 255
    return (int(r * f) << 16) | (int(g * f) << 8) | int(b * f)


def build(name, look):
    s, rnd = spec_for(name, look)
    blocky.SPEC[name] = s
    base_face = dict(faces.LOOK['bix' if look.get('base') in ('small', 'old') else 'brutus'])
    base_face.update(pupil=rnd.choice(EYES), blush=0.35 if look.get('base') == 'old' else 0.0,
                     brow=tuple(max(0, c - 30) for c in _rgb(s['hair'])), lid_col=tuple(max(0, c - 28) for c in _rgb(s['skin'])),
                     lid_rest=0.3 if look.get('base') == 'old' else 0.18, eye_r=0.095 + rnd.random() * 0.02)
    faces.LOOK[name] = base_face
    K = blocky.K
    objs = chars.import_gltf(chars.BODY)
    arm = next(o for o in objs if o.type == 'ARMATURE')
    for o in objs:
        if o is not arm: bpy.data.objects.remove(o, do_unlink=True)
    arm.name = name; arm.rotation_mode = 'XYZ'; arm.data.display_type = 'STICK'
    g = blocky.relayout(arm, s); arm['blocky'] = True; arm['extra'] = True
    L, TH, TW, AL, AW, LW, HS, top = (g[k] for k in ('L', 'TH', 'TW', 'AL', 'AW', 'LW', 'HS', 'top'))
    TD = s['torsoD'] * K
    skin = blocky.skin_mat(name, s['skin'])
    img = bpy.data.images.new(name + '_face', 8, 8, alpha=True); img.pixels[:] = [0.0] * 256
    fm = blocky.face_mat(name, skin, img)
    B = lambda bone, nm, size, c, m, **k: blocky.block(arm, bone, f'{name}_{nm}', size, c, m, **k)
    shirt = blocky.fabric(f'{name}_shirt', s['shirt'], scale=800, bump=0.35, sheen=0.3)
    shirt2 = blocky.fabric(f'{name}_shirt2', s['shirt2'], scale=800, bump=0.35, sheen=0.25, rib=120)
    pants = blocky.fabric(f'{name}_pants', s['pants'], rough=0.88, scale=800, bump=0.4, sheen=0.2)
    shoe = chars.mat(f'{name}_shoe', blocky.lin(s['shoes']), rough=0.55, bump=0.12)
    hair = blocky.fabric(f'{name}_hair', s['hair'], rough=0.7, scale=300, bump=0.5, sheen=0.3)
    acc = look.get('acc', [])
    acc = [acc] if isinstance(acc, str) else list(acc)
    # torso
    B('spine_02', 'torso', (TW, TD, TH - 0.05 * K), (0, 0, L + TH / 2 + 0.025 * K), shirt)
    B('pelvis', 'belt', (TW * 1.01, TD * 1.01, 0.08 * K), (0, 0, L + 0.03 * K), shirt2)
    B('spine_02', 'collar', (TW * 0.5, TD * 0.6, 0.06 * K), (0, 0, top - 0.02), shirt2, bevel=0.02)
    if look.get('apron') is not None:   # Tony's own apron (separate from the tearable episode apron)
        ap = chars.mat(f'{name}_apron', blocky.lin(look['apron']), rough=0.85)
        B('spine_02', 'apron', (TW * 0.8, 0.03, TH * 0.85), (0, -TD * 0.5 - 0.016, L + TH * 0.42), ap, bevel=0.01)
    if look.get('base') == 'old':   # cardigan buttons
        btn = chars.mat(f'{name}_btn', blocky.lin(0xf0e6d2), rough=0.4)
        for i in range(3): B('spine_02', f'button{i}', (0.04, 0.02, 0.04), (0, -TD * 0.5 - 0.01, L + TH * (0.3 + 0.2 * i)), btn, bevel=0.01)
    # head
    B('neck_01', 'neck', (HS * 0.42, HS * 0.42, 0.08 * K), (0, 0, top + 0.02), skin)
    B('Head', 'head', (HS, HS, HS), (0, 0, top + 0.04 + HS / 2), skin, front_mat=fm, bevel=HS * 0.09, seg=4)
    for sg in (1, -1):
        B('Head', 'ear', (0.06 * K, 0.1 * K, 0.12 * K), (sg * (HS / 2 + 0.02), 0.02, top + 0.04 + HS * 0.47), skin, bevel=0.02)
    hz = top + 0.04 + HS
    if 'bald' not in acc:
        B('Head', 'hair_cap', (HS + 0.04, HS + 0.04, 0.1 * K), (0, 0.01, hz + 0.02), hair, bevel=0.03)
        B('Head', 'back_hair', (HS + 0.04, 0.07 * K, HS * 0.55), (0, HS / 2 + 0.015, hz - HS * 0.25), hair)
    if 'hair_long' in acc:
        for sg in (1, -1): B('Head', 'long_side', (0.08 * K, HS * 0.8, HS * 0.9), (sg * (HS / 2 + 0.03), 0.04, hz - HS * 0.45), hair)
        B('Head', 'long_back', (HS + 0.06, 0.09 * K, HS * 1.1), (0, HS / 2 + 0.04, hz - HS * 0.5), hair)
    if 'bun' in acc:
        B('Head', 'bun', (HS * 0.42, HS * 0.42, HS * 0.3), (0, HS * 0.25, hz + 0.12), hair, bevel=0.06)
    if 'cap' in acc:
        cm = chars.mat(f'{name}_cap', blocky.lin(look.get('cap_col', rnd.choice(SHIRTS))), rough=0.6)
        B('Head', 'cap', (HS + 0.05, HS + 0.05, 0.12 * K), (0, 0, hz + 0.05), cm, bevel=0.03)
        B('Head', 'brim', (HS * 0.8, HS * 0.45, 0.025), (0, -HS * 0.62, hz + 0.0), cm, bevel=0.01)
    if 'chef' in acc:
        wm = chars.mat(f'{name}_chef', blocky.lin(0xf7f7f2), rough=0.8)
        B('Head', 'chef_band', (HS + 0.04, HS + 0.04, 0.1 * K), (0, 0, hz + 0.05), wm, bevel=0.02)
        B('Head', 'chef_puff', (HS * 1.15, HS * 1.15, HS * 0.5), (0, 0, hz + 0.1 + HS * 0.25), wm, bevel=0.1)
    if 'glasses' in acc:
        gm = chars.mat(f'{name}_glasses', blocky.lin(0x1a1a1a), rough=0.3)
        for sg in (1, -1):
            B('Head', 'lens', (HS * 0.3, 0.02, HS * 0.2), (sg * HS * 0.2, -HS / 2 - 0.012, top + 0.04 + HS * 0.56), gm, bevel=0.012)
        B('Head', 'bridge', (HS * 0.12, 0.02, 0.02), (0, -HS / 2 - 0.012, top + 0.04 + HS * 0.58), gm, bevel=0.005)
    if 'mustache' in acc:
        B('Head', 'mustache', (HS * 0.46, 0.03, HS * 0.09), (0, -HS / 2 - 0.012, top + 0.04 + HS * 0.33), hair, bevel=0.02)
    # arms, legs
    for side, sg in (('l', 1), ('r', -1)):
        ax, az, lx, knee = g['ax'], g['az'], g['lx'], g['knee']
        B(f'upperarm_{side}', 'upperarm', (AL * 0.5 + AW * 0.15, AW, AW), (sg * (ax + AL * 0.25), 0, az), shirt)
        B(f'lowerarm_{side}', 'forearm', (AL * 0.5, AW * 0.95, AW * 0.95), (sg * (ax + AL * 0.75), 0, az), skin if look.get('short_sleeve') else shirt)
        B(f'hand_{side}', 'hand', (0.15 * K, AW * 0.62, AW * 0.9), (sg * (ax + AL + 0.07 * K), 0, az), skin, bevel=0.03)
        B(f'thigh_{side}', 'thigh', (LW, LW, L - knee + 0.02), (sg * lx, 0, (L + knee) / 2), pants)
        B(f'calf_{side}', 'calf', (LW * 0.96, LW * 0.96, knee - blocky.SHOE_H + 0.02), (sg * lx, 0, (knee + blocky.SHOE_H) / 2), pants)
        B(f'foot_{side}', 'shoe', (LW + 0.03, LW + 0.12, blocky.SHOE_H * 0.8), (sg * lx, -0.05, blocky.SHOE_H * 0.45), shoe, bevel=0.03)
    arm['face_node'] = fm.name
    return arm


def _rgb(h): return ((h >> 16) & 255, (h >> 8) & 255, h & 255)


# idle cycles that keep a crowd alive (no synced clones): the director layers one of these over Idle_Loop with a
# per-extra phase offset and speed
IDLES = ('watch', 'cross', 'crane', 'shift', 'phone_down')
