# Measured fixes for the IK poses: for each character / pose / arm, search a small shift of the hand target, the
# elbow pole and a forward clavicle swing so no arm part goes into the head or the torso and the forearms don't cross
# through each other; the smallest change that reaches zero wins (keeps the gesture). Writes posefix.json, which
# acting.reach() applies. Usage: python3 posefix.py -- [poses=all-ik] [chars=bix,brutus]
import bpy, sys, os, json, itertools
sys.path.insert(0, os.path.dirname(__file__))
A = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
bpy.ops.wm.read_factory_settings(use_empty=True)
import blocky, acting, poseaudit
from mathutils import Vector
IK = ['angry', 'facepalm', 'phone', 'phone_show', 'hold', 'cross', 'think', 'slam', 'sign', 'sip']
NAMES = A[0].split(',') if A and A[0] not in ('all', '') else IK
CHARS = A[1].split(',') if len(A) > 1 else ['bix', 'brutus']
OUT = os.path.join(os.path.dirname(__file__), 'posefix.json')
FIX = json.load(open(OUT)) if os.path.exists(OUT) else {}
acting.FIX = FIX
WIDE = os.environ.get('WIDE')
DY = (0.0, -0.06, -0.12, -0.2) + ((-0.28, 0.06, 0.12) if WIDE else ())
DZ = (0.0, 0.06, -0.06) + ((0.12, -0.12) if WIDE else ())
arms = {w: blocky.build(w, x=0.0) for w in ('bix', 'brutus')}


def bake(a, nm):
    fn = acting.POSES[nm]
    def f2(arm, t, _f=fn):
        d, tw = _f(arm, t)
        for s_, g in (('l', 1), ('r', -1)):
            if 'upperarm_' + s_ not in d:
                d.update({'upperarm_' + s_: acting.V(g * 0.22, 0.05, -1), 'lowerarm_' + s_: acting.V(g * 0.12, -0.12, -1), 'hand_' + s_: acting.V(g * 0.1, -0.1, -1)})
        return d, tw
    act = acting.pose_action(a, nm, f2, lock=acting.TORSO if nm in acting.CONTACT else (('clavicle_l', 'clavicle_r') if nm in acting.LOCK else ()))
    a.animation_data.action = act; bpy.context.scene.frame_set(1); bpy.context.view_layer.update()
    r = poseaudit.audit(a)
    a.animation_data.action = None; bpy.data.actions.remove(act)
    for pb in a.pose.bones: pb.rotation_quaternion = (1, 0, 0, 0)
    return r


def score(r, side=None):
    ks = [k for k in r if side is None or k.endswith('_' + side) or k == 'fa_fa']
    return sum(r[k] for k in ks if k != 'legs')


for w in CHARS:
    a = arms[w]
    for o in arms.values(): o.location.x = 0 if o is a else 50
    for nm in NAMES:
        FIX.setdefault(w, {}).pop(nm, None)
        FIX.setdefault('_sig', {}).setdefault(w, {})[nm] = acting.pose_sig(nm)   # acting.check_fix refuses a fix measured on other code
        r0 = bake(a, nm); print('BASE', w, nm, r0, flush=True)
        if score(r0) <= 2: continue
        for rnd in range(2):
            for side in ('r', 'l'):
                sg = 1 if side == 'l' else -1
                if score(bake(a, nm), side) <= 2: continue
                best = None
                CONTACT = nm in ('facepalm', 'think', 'sip') and side == 'r'
                for dy, dx, dz, pole, cf in itertools.product((0.0, -0.03, -0.06, -0.09) if CONTACT else DY, (0.0, 0.06 * sg, -0.06 * sg), DZ,
                                                             (None, (sg * 0.3, -1, -0.5), (sg * 1, -0.3, -0.5), (sg * 0.6, -0.8, 0.2)), (0.0, 0.5, 1.0)):
                    FIX[w].setdefault(nm, {})[side] = dict(d=(dx, dy, dz), pole=pole, cf=cf)
                    r = bake(a, nm); sc = score(r, side)
                    cost = (sc, abs(dx) + abs(dy) + abs(dz) + 0.08 * cf + (0.05 if pole else 0))
                    if best is None or cost < best[0]: best = (cost, dict(d=(dx, dy, dz), pole=pole, cf=cf), r)
                FIX[w][nm][side] = best[1]
                print('FIX', w, nm, side, best[0], best[1], best[2], flush=True)
        print('FINAL', w, nm, bake(a, nm), flush=True)
        json.dump(FIX, open(OUT, 'w'), indent=1)
