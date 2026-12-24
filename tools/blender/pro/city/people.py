"""Life in the streets for stage 1: Bix, Brutus and passers-by, each posed on a mocap frame. The full unique cast is stage 3."""
import math, random
import bpy
from mathutils import Vector
import blocky, chars, extras, faces
from . import kit

Z = 0.155


def put_person(who, look, clip, frame, loc, rz, emo='neutral', lk=(0, 0), seat=None, clips=None):
    if look is None: return put_cast(who, clip, frame, loc, rz, emo=emo, lk=lk, seat=seat, clips=clips)
    a = extras.build(who, look); act = blocky.play(a, clips[clip]); sc = bpy.context.scene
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


def put_cast(key, clip, frame, loc, rz, tic=None, t=1.0, emo=None, lk=(0, 0), seat=None, clips=None, without=(), extra=()):
    """One member of the real cast (cast.py): standing or walking at loc, or seat=dict(z=, depth=, floor=, k=) with loc on the backrest."""
    import cast, figure_rig as rig
    a = cast.build(key, 'ch_' + key, without=without, extra=extra); bpy.context.view_layer.update()
    if seat: rig.sit_still(a, clips, (loc[0], loc[1]), rz, seat['z'], seat['depth'], seat['floor'], frame, clip, emo=emo or cast.CAST[key].get('emo'), look=lk, rest=seat.get('rest', 'stool'), **{**({'splay': 2.0} if seat.get('rest', 1) is None else {}), **seat.get('k', {})})
    else: rig.pose_still(a, clips, clip, frame, tic, t, emo, lk); low = min((o.matrix_world @ Vector(c)).z for o in a.children if o.parent_type == 'BONE' and o.parent_bone.startswith(('foot', 'ball')) for c in o.bound_box); a.location = (loc[0], loc[1], loc[2] - low); a.rotation_euler = (0, 0, math.radians(rz))
    for o in [a] + list(a.children) + [bpy.data.objects[n] for n in a.get('rest', '').split(',') if n]:
        for c in list(o.users_collection): c.objects.unlink(o)
        kit.coll('people').objects.link(o)
    a.hide_render = True; a['person'] = 1; return a


def put_dog(act, t, loc, rz, name='dog'):
    import dog
    d = dog.build(name); dog.pose(d, act, t); d['root'].location = loc; d['root'].rotation_euler = (0, 0, math.radians(rz)); d['root']['person'] = 1
    for e in d.values():
        for o in [e] + list(e.children):
            for c in list(o.users_collection): c.objects.unlink(o)
            kit.coll('people').objects.link(o)
    bpy.context.view_layer.update(); return d


def side_streets():
    """Another moment of the same day, for the secondary streets: the residents and the regulars are out on Maple, Elm, West, East, Hall, the north road, the alley and the back lot."""
    import figure_rig as rig, cast
    col = kit.coll('people'); home = [s.collection for s in bpy.data.scenes if col.name in s.collection.children]; [h.children.unlink(col) for h in home]
    kit.CURRENT[0] = 'people'; clips = chars.load_clips(); W, F, I, J = 'Walk_Loop', 'Walk_Formal_Loop', 'Idle_Loop', 'Jog_Fwd_Loop'; P = lambda *a, **k: put_cast(*a, clips=clips, **k)
    # Maple Street: a jogger and a neighbour crossing paths, the landlord after the rent, granny on the far side
    P('r01', J, 8, (-54.7, 34.6, Z), 8); P('r07', W, 5, (-54.5, 37.6, Z), 2); P('sindico', I, 5, (-55.0, 40.6, Z), -28, tic='tap_clipboard', t=.6); P('vo', W, 24, (-60.6, 36.9, 0.0), 62); P('r21', W, 16, (-64.9, 34.9, Z), 12)
    # Elm Street: the dog walker ahead, a mother with the baby, two kids by the lawn
    P('r22', W, 15, (54.7, 35.2, Z), -8); put_dog('trot', .3, (53.9, 34.2, Z), -8); P('r12', W, 20, (53.1, 38.6, Z), 6, tic='rock_baby', t=.5); P('r05', W, 9, (52.9, 41.2, .175), 40); P('entregador', I, 3, (57.4, 39.9, 0.0), -30, tic='late', t=1.4); P('r24', W, 9, (54.0, 44.0, Z), 4)
    # west side of the plaza: the police officer with her coffee, an executive on the phone, the pastry chef and the nurse
    P('policial', I, 4, (-22.5, -19.9, Z), 158, tic='sip_coffee', t=3.0); P('r02', F, 14, (-22.9, -23.6, Z), 182, tic='phone'); P('r09', W, 6, (-21.7, -25.8, Z), 6); P('r14', W, 7, (-28.0, -24.2, 0.0), 92); P('r20', F, 6, (-22.4, -29.6, Z), 178)
    # east side: the gym rival, the barber, a tourist
    P('rival', I, 20, (22.6, -19.6, Z), 200, tic='kiss_biceps', t=2.6); P('barbeiro', W, 14, (22.0, -23.2, Z), 172); P('r11', I, 12, (21.4, -25.9, Z), 196, tic='lookaround', t=2.0); P('r17', W, 13, (28.0, -24.0, 0.0), -88); P('r08', W, 11, (22.6, -29.4, Z), 182)
    # Hall Street: theatre evening
    P('diretor', I, 5, (-31.6, -58.6, Z), 172, tic='maestro', t=1.0); P('r18', W, 10, (-34.3, -48.5, Z), 88); P('gerente', W, 9, (-30.2, -48.9, 0.008), -70); P('r15', W, 26, (-29.8, -59.2, Z), -84); P('confeiteiro', I, 6, (-35.3, -57.9, Z), 150, tic='inspect', t=1.6)
    # north road, alley and back lot
    P('r06', W, 4, (-36.4, 103.0, Z), 86); P('r13', W, 9, (-33.6, 102.5, Z), -84); P('r23', W, 6, (-35.2, 112.8, Z), -84); P('r04', W, 12, (-32.6, 113.2, Z), 84)
    P('tony', I, 10, (26.9, 13.6, .16), 16, tic='wipe_hands', t=2.4); P('r16', I, 10, (28.4, 15.6, .166), -8, tic='phone'); P('r10', W, 12, (27.6, 19.4, .16), 0)
    P('vizinha', I, 8, (3.4, 30.6, .175), 62, tic='shush_broom', t=.2); P('r19', I, 24, (1.6, 27.7, .175), 118, tic='phone'); P('r03', W, 18, (0.2, 33.6, .175), 60)
    P('pipoqueiro', I, 6, (-88.4, -7.4, Z), 176, tic='gum', t=2.5); P('feirante', I, 11, (101.9, 50.6, Z + 0.02), 14, tic='barker', t=.8); P('seguranca', I, 3, (90.6, -8.9, Z), 180, tic='radio_check', t=4.0)
    put_person('brutus', None, 'Idle_Talking_Loop', 20, (-0.62, -18.1, Z), 172, 'happy', clips=clips); put_person('bix', None, 'Idle_Talking_Loop', 46, (1.0, -17.5, Z), 190, 'happy', clips=clips)
    [h.children.link(col) for h in home]; bpy.context.view_layer.update()


def crowd():
    """The whole town out on the street: 14 regulars, the dog and the 24 residents, each one once."""
    col = kit.coll('people'); home = [s.collection for s in bpy.data.scenes if col.name in s.collection.children]; [h.children.unlink(col) for h in home]       # each one is posed alone: the others would be re-evaluated every time
    kit.CURRENT[0] = 'people'; clips = chars.load_clips(); cx, cy = 0.0, -28.0; W, F, I, J = 'Walk_Loop', 'Walk_Formal_Loop', 'Idle_Loop', 'Jog_Fwd_Loop'
    P = lambda *a, **k: put_cast(*a, clips=clips, **k)
    put_person('brutus', None, 'Idle_Talking_Loop', 20, (-0.62, -18.1, Z), 172, 'happy', clips=clips); put_person('bix', None, 'Idle_Talking_Loop', 46, (1.0, -17.5, Z), 190, 'happy', clips=clips)
    # avenue, north pavement: Tony at his door, the pastry chef at his, the barber, the rival by the gym
    P('tony', I, 10, (-5.35, 7.9, Z), 0, tic='wipe_hands', t=2.4); P('confeiteiro', I, 6, (7.6, 8.3, Z), 4, tic='inspect', t=1.6); P('barbeiro', I, 14, (-27.4, 8.9, Z), 0, tic='snip', t=.7); P('rival', I, 20, (-33.7, 8.7, Z), -20, tic='kiss_biceps', t=2.6)
    P('r02', F, 14, (-13.4, 8.0, Z), -88, tic='phone'); P('r12', W, 20, (0.9, 7.9, Z), 92, tic='rock_baby', t=.5); P('r06', W, 4, (2.1, 7.2, Z), 90); P('r15', W, 26, (15.4, 8.2, Z), -90); P('r04', W, 12, (21.5, 8.0, Z), 90); P('r01', J, 8, (-20.6, 7.7, Z), 95); P('entregador', I, 3, (-9.4, 7.2, Z), -20, tic='late', t=1.4)
    P('gerente', I, 9, (18.6, 8.9, Z), 0, tic='clap', t=.4); P('sindico', I, 5, (-49.6, 8.4, Z), 20, tic='tap_clipboard', t=.6); P('vizinha', I, 8, (-48.0, 8.95, Z), -10, tic='shush_broom', t=.2)
    # crossing at x = -22
    P('r18', W, 10, (-22.3, -1.3, 0.0), 178); P('vo', W, 24, (-21.5, 2.2, 0.0), 2)
    # plaza pavement and paths
    P('policial', I, 4, (-10.4, -8.0, Z), 175, tic='sip_coffee', t=3.0); P('r09', W, 6, (-16.6, -7.4, Z), 88, tic='sip_coffee', t=.4); P('r11', I, 12, (3.7, -8.7, Z), 160, tic='lookaround', t=2.0); P('r20', F, 6, (-7.3, -25.0, Z), 160); P('r07', W, 5, (4.4, -21.4, Z), 140); P('r21', W, 16, (1.4, -39.5, Z), 0); P('r13', W, 9, (8.2, -14.4, Z), -60); P('r03', W, 18, (10.8, -7.7, Z), 92)
    # on the benches, facing the fountain (bench i at 45*i + 22.5 degrees)
    for i, dx, key, fr, L in ((1, 0.0, 'r16', 10, 'lap'), (5, 0.0, 'r10', 12, 'talk'), (3, 0.0, 'r19', 24, 'lap'), (7, 0.0, 'r05', 4, 'lap')):
        a = 45 * i + 22.5; r = math.radians(a); b = (cx + 10.6 * math.sin(r), cy + 10.6 * math.cos(r), Z); P(key, 'Sitting_Idle_Loop', fr, seat_at(b, -a, dx, 0.21), -a, seat=dict(z=Z + 0.4, depth=0.48, floor=Z, k=dict(high=0.12, left=L, right='lap')))
    # west and east side, Maple, Elm, Hall Street, back lane
    P('r14', W, 7, (-24.0, -31.0, Z), 180); P('r17', W, 13, (23.6, -24.0, Z), 0); P('r08', W, 11, (33.2, -34.0, Z), 180); P('r23', W, 6, (-65.7, 47.0, Z), 180); P('r22', W, 15, (54.6, 41.0, Z), 0); put_dog('trot', .3, (54.9, 39.6, Z), 0); P('r24', W, 9, (54.4, 58.0, Z), 180)
    # at work: cinema, Funland, theatre, mall
    P('pipoqueiro', I, 6, (-88.4, -7.4, Z), 176, tic='gum', t=2.5); P('feirante', I, 11, (101.9, 50.6, Z + 0.02), 14, tic='barker', t=.8); P('diretor', I, 5, (-31.5, -58.7, Z), 172, tic='maestro', t=1.0); P('seguranca', I, 3, (90.6, -8.9, Z), 180, tic='radio_check', t=4.0)
    [h.children.link(col) for h in home]; bpy.context.view_layer.update()
