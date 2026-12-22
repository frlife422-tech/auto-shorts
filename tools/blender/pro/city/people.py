"""Life in the streets for stage 1: Bix, Brutus and passers-by, each posed on a mocap frame. The full unique cast is stage 3."""
import math, random
import bpy
from mathutils import Vector
import blocky, chars, extras, faces
from . import kit

Z = 0.155


def put_person(who, look, clip, frame, loc, rz, emo='neutral', lk=(0, 0), seat=None, clips=None):
    a = blocky.build(who) if look is None else extras.build(who, look); act = blocky.play(a, clips[clip]); sc = bpy.context.scene
    im = faces.draw(who, emo=emo, look=lk); p = bpy.app.tempdir + who + '.png'; im.save(p); img = bpy.data.images.load(p); img.pack(); img.alpha_mode = 'STRAIGHT'; bpy.data.materials[a['face_node']].node_tree.nodes['FACE'].image = img
    sc.frame_set(frame); q = {b.name: (b.rotation_quaternion.copy(), b.location.copy()) for b in a.pose.bones}; a.animation_data_clear(); bpy.data.actions.remove(act)
    for b in a.pose.bones: b.rotation_mode = 'QUATERNION'; b.rotation_quaternion, b.location = q[b.name]
    a.location = (loc[0], loc[1], 0); a.rotation_euler = (0, 0, math.radians(rz)); bpy.context.view_layer.update(); parts = [o for o in a.children if o.type == 'MESH']
    low = lambda O: min((o.matrix_world @ v.co).z for o in O for v in o.data.vertices)
    if isinstance(seat, dict):                                                   # dict(z=seat top, depth=usable depth, floor=): loc is on the backrest
        import sitting; a['seated'] = 1; sitting.sit(a, loc, rz, seat['z'], seat['depth'], seat.get('floor', loc[2]), **seat.get('k', {}))
    elif seat is None: a.location.z = loc[2] - low(parts)
    else: a.location.z = seat - low([o for o in parts if any(k in o.name for k in ('thigh', 'torso', 'belt'))])
    for o in [a] + list(a.children):
        for c in list(o.users_collection): c.objects.unlink(o)
        kit.coll('people').objects.link(o)
    a.hide_render = True; a['person'] = 1; bpy.context.view_layer.update(); return a


def seat_at(loc, rz, dx, dy=0.0): a = math.radians(rz); return (loc[0] + dx * math.cos(a) - dy * math.sin(a), loc[1] + dx * math.sin(a) + dy * math.cos(a), loc[2])


def crowd():
    kit.CURRENT[0] = 'people'; clips = chars.load_clips(); n = [0]; cx, cy = 0.0, -28.0

    def P(look, clip, frame, loc, rz, **k): n[0] += 1; return put_person('res%02d' % n[0], dict(look, seed=n[0] * 7), clip, frame, loc, rz, clips=clips, **k)
    put_person('brutus', None, 'Idle_Talking_Loop', 20, (-0.62, -18.1, Z), 172, 'happy', clips=clips); put_person('bix', None, 'Idle_Talking_Loop', 46, (1.0, -17.5, Z), 190, 'smug' if 'smug' in str(getattr(faces, 'EMOS', '')) else 'happy', (-0.3, 0.3), clips=clips)
    W = 'Walk_Loop'; F = 'Walk_Formal_Loop'
    # avenue, north pavement
    P(dict(base='mid', shirt=0x2a9d8f, pants=0x2b2d42, hair=0x2b1a10, skin=0x9a6544, acc=['hair_long'], shoes=0xffffff), W, 8, (-16.2, 8.2, Z), 95, emo='happy')
    P(dict(base='big', shirt=0x3d5a80, pants=0x22223b, hair=0x9e9e9e, skin=0xf2c6a0, acc=['glasses', 'mustache']), F, 14, (-13.2, 8.1, Z), -88)
    P(dict(base='mid', shirt=0xffb4a2, pants=0x355070, hair=0xd7b56d, skin=0xf5d2b8, acc=['bun'], scale=0.96), W, 20, (0.2, 8.3, Z), 92, emo='happy')
    P(dict(base='small', shirt=0xffd166, pants=0x1d3557, hair=0x111111, skin=0xc68863, acc=['cap'], cap_col=0xe63946, scale=0.72), W, 4, (0.9, 7.8, Z), 90, emo='excited' if False else 'happy')
    P(dict(base='mid', shirt=0xf4f1ea, pants=0x3a3a3a, hair=0x2b1a10, skin=0xe0a882, acc=['chef', 'mustache'], apron=0xb3201f, girth=1.15), 'Idle_Loop', 10, (-5.6, 9.3, Z), 0, emo='happy')
    P(dict(base='mid', shirt=0x6a4c93, pants=0x212529, hair=0x111111, skin=0x6e4630), W, 26, (15.5, 8.4, Z), -90)
    P(dict(base='old', shirt=0xa7c957, pants=0x6b705c, hair=0xe5e5e5, skin=0xf2c6a0, acc=['bun', 'glasses']), W, 12, (21.5, 8.2, Z), 90, emo='happy')
    # crosswalk at x=-22
    P(dict(base='mid', shirt=0xe76f51, pants=0x264653, hair=0x4a2c1c, skin=0xf5d2b8, scale=1.04), W, 10, (-22.3, -1.3, 0.0), 178); P(dict(base='mid', shirt=0x457b9d, pants=0x1d3557, hair=0x8d6e63, skin=0xf2c6a0, acc=['hair_long'], scale=0.95), W, 24, (-21.5, 2.2, 0.0), 2, emo='happy')
    # plaza pavement and paths
    P(dict(base='mid', shirt=0xf28482, pants=0xf7ede2, hair=0x2b1a10, skin=0x9a6544, acc=['bun']), W, 6, (-10.2, -7.6, Z), 88, emo='happy'); P(dict(base='big', shirt=0xf6bd60, pants=0x3d405b, hair=0x111111, skin=0x6e4630, acc=['cap'], cap_col=0x1d3557, girth=1.1), 'Idle_Talking_Loop', 30, (-7.3, -9.65, Z), 180, emo='happy')
    P(dict(base='mid', shirt=0x118ab2, pants=0x343a40, hair=0xd7b56d, skin=0xf2c6a0), 'Idle_Loop', 12, (3.7, -8.7, Z), 60, emo='happy')
    P(dict(base='mid', shirt=0x8ac926, pants=0x212529, hair=0x4a2c1c, skin=0xe0a882, acc=['cap'], cap_col=0xffffff), 'Jog_Fwd_Loop', 6, (-7.3, -25.0, Z), 160); P(dict(base='mid', shirt=0xff70a6, pants=0x1f1f24, hair=0x111111, skin=0xc68863, acc=['hair_long']), 'Jog_Fwd_Loop', 14, (-7.0, -22.7, Z), 160, emo='happy')
    P(dict(base='small', shirt=0x00bbf9, pants=0xf15bb5, hair=0xd7b56d, skin=0xf5d2b8, scale=0.66), 'Jump_Loop', 3, (4.4, -21.0, Z + 0.22), 140, emo='happy'); P(dict(base='mid', shirt=0xe9c46a, pants=0x6d597a, hair=0x9e9e9e, skin=0xf2c6a0, acc=['glasses']), W, 16, (1.4, -39.5, Z), 0)
    # on the benches, facing the fountain (bench i at 45*i + 22.5 degrees)
    for i, dx, look, clip, fr in ((1, 0.0, dict(base='old', shirt=0x5e548e, pants=0x4a4e69, hair=0xe5e5e5, skin=0xe0a882, acc=['glasses', 'mustache', 'bald']), 'Sitting_Idle_Loop', 10), (5, 0.0, dict(base='mid', shirt=0xd62828, pants=0x003049, hair=0x2b1a10, skin=0xf2c6a0), 'Sitting_Talking_Loop', 12), (3, 0.0, dict(base='mid', shirt=0xfcbf49, pants=0x283618, hair=0x4a2c1c, skin=0xc68863, acc=['hair_long']), 'Sitting_Idle_Loop', 24), (7, 0.1, dict(base='small', shirt=0x06d6a0, pants=0x26547c, hair=0x111111, skin=0x9a6544, acc=['cap'], cap_col=0xffd166), 'Sitting_Idle_Loop', 4)):
        a = 45 * i + 22.5; r = math.radians(a); b = (cx + 10.6 * math.sin(r), cy + 10.6 * math.cos(r), Z); P(look, clip, fr, seat_at(b, -a, dx, 0.21), -a, emo='happy', seat=dict(z=Z + 0.4, depth=0.48, floor=Z, k=dict(high=0.12, left=('lap', 'talk')[i == 5], right='lap')))
    a = math.radians(25); c = (cx + 16.0, cy + 19.9, Z); P(dict(base='mid', shirt=0xffffff, pants=0x7f5539, hair=0xb5651d, skin=0xf5d2b8, acc=['hair_long']), 'Sitting_Talking_Loop', 20, (c[0] - 0.52 * math.cos(a), c[1] - 0.52 * math.sin(a), Z), 90 + 25, emo="happy", seat=Z + 0.425)
