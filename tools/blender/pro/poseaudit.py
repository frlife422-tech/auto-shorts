# Self-intersection audit of the whole pose library, both characters, no scene needed.
# Usage: python3 poseaudit.py -- [poses=all] [fit_json]   prints one line per pose/char/t with face-pair counts.
import bpy, sys, os, json
sys.path.insert(0, os.path.dirname(__file__))
import blocky, acting, props
GROUPS = dict(head=('Head',), torso=('spine_02', 'pelvis'), fa_l=('lowerarm_l', 'hand_l'), fa_r=('lowerarm_r', 'hand_r'),
              ua_l=('upperarm_l',), ua_r=('upperarm_r',), leg_l=('thigh_l', 'calf_l'), leg_r=('thigh_r', 'calf_r'))


def grp(a, bones):
    return [c for c in a.children if c.type == 'MESH' and not c.get('prop') and c.parent_type == 'BONE' and c.parent_bone in bones]


def audit(a):
    T = {k: props._bvh(grp(a, b))[0] for k, b in GROUPS.items()}
    n = lambda x, y: len(T[x].overlap(T[y])) if T[x] and T[y] else 0
    r = {}
    for s in ('l', 'r'):
        r['arm_head_' + s] = n('fa_' + s, 'head') + n('ua_' + s, 'head'); r['fa_torso_' + s] = n('fa_' + s, 'torso')
    r['fa_fa'] = n('fa_l', 'fa_r'); r['legs'] = n('leg_l', 'leg_r')
    return r


def lowest(a):
    return min((a.matrix_world @ (o.matrix_world @ __import__('mathutils').Vector(c))).z for o in a.children
               if o.type == 'MESH' and not o.get('prop') for c in o.bound_box)


if __name__ == '__main__':
    A = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    bpy.ops.wm.read_factory_settings(use_empty=True)
    NAMES = A[0].split(',') if A and A[0] != 'all' else list(acting.POSES)
    KW = json.loads(A[1]) if len(A) > 1 else {}
    arms = {w: blocky.build(w, x=0.0) for w in ('bix', 'brutus')}
    for w, a in arms.items():   # one at a time at the origin (the other hidden far away)
        for o in arms.values(): o.location.x = 0 if o is a else 50
        for nm in NAMES:
            fn = acting.POSES[nm]; cyc = nm in ('curl', 'double')
            def f2(arm, t, _f=fn, **kk):   # arms the pose leaves alone hang down, as the idle does
                d, tw = _f(arm, t, **{**KW.get(nm, {}), **kk})
                for s_, g in (('l', 1), ('r', -1)):
                    if 'upperarm_' + s_ not in d:
                        d.update({'upperarm_' + s_: acting.V(g * 0.22, 0.05, -1), 'lowerarm_' + s_: acting.V(g * 0.12, -0.12, -1), 'hand_' + s_: acting.V(g * 0.1, -0.1, -1)})
                return d, tw
            kw = dict(frames=37, period=36) if nm == 'double' else (dict(frames=24, period=24) if nm == 'curl' else {})
            if nm in ('point', 'double'): kw['target'] = (1.6, -1.0, 0) if w == 'brutus' else (-1.6, -1.0, 0)
            act = acting.pose_action(a, nm, f2, **kw); a.animation_data.action = act
            for f in ((1, 7, 13, 19) if nm == 'curl' else (1, 13, 22, 31) if nm == 'double' else (1,)):
                bpy.context.scene.frame_set(f)
                r = audit(a); bad = {k: v for k, v in r.items() if v > 4}
                print('AUDIT', w, nm, f, 'OK' if not bad else 'BAD', bad)
            a.animation_data.action = None
            for pb in a.pose.bones: pb.rotation_quaternion = (1, 0, 0, 0)
