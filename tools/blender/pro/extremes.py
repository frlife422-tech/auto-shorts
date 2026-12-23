"""Extreme-pose sheet: do shoulders, elbows, knees and hands hold together? python3 extremes.py <out.png> <key> [px per cell] [poses,comma | all]"""
import sys, os, math, time
import bpy
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import castshow, chars, cast, figure_rig as rig
UP, FWD = (0, 0, 1), (0, -1, 0)


def poses(b):
    """name -> dict(l=, r= arm specs; legs = {side: (x, y, z) move of the foot, hip = drop}, spine=, head=, emo=)"""
    S = lambda x, y, z: ('spine_02', (x, y, z)); a, w, t = b.AL, b.TW / 2, b.top; L = b.L
    return {
        'bracos_cima': dict(l=dict(p=S(w + .05, -.05, t + a * 1.15), pole=(1, .1, 0), hand=(0, 0, 1), thumb=(0, 1, 0), shape='open'), r=dict(p=S(-w - .05, -.05, t + a * 1.15), pole=(-1, .1, 0), hand=(0, 0, 1), thumb=(0, 1, 0), shape='open'), emo='happy', head=(-12, 0, 0)),
        'biceps': dict(l=dict(p=S(w + a * .52, -.06, t + a * .42), pole=(1, 0, -.6), thumb=(-1, 0, 0), shape='fist'), r=dict(p=S(-w - a * .52, -.06, t + a * .42), pole=(-1, 0, -.6), thumb=(1, 0, 0), shape='fist'), emo='smug'),
        'frente': dict(l=dict(p=S(w * .8, b.f - a * 1.1, b.az), pole=(1, 0, -.4), hand=FWD, thumb=UP, shape='open'), r=dict(p=S(-w * .8, b.f - a * 1.1, b.az), pole=(-1, 0, -.4), hand=FWD, thumb=UP, shape='point'), emo='shock_x'),
        'nuca': dict(l=dict(p=S(w * .75, .06, t + a * .22), pole=(1, -.2, .3), thumb=(0, 0, -1), shape='flat'), r=dict(p=S(-w * .75, .06, t + a * .22), pole=(-1, -.2, .3), thumb=(0, 0, -1), shape='flat'), emo='tired'),
        'cintura': dict(l=dict(p=b.side(1, .06, .02, -.05), pole=(1, .5, .2), thumb=FWD, hand=(-.7, -.5, -.4)), r=dict(p=b.side(-1, .06, .02, -.05), pole=(-1, .5, .2), thumb=FWD, hand=(.7, -.5, -.4)), emo='angry'),
        'agachado': dict(l=dict(p=b.front(.7, .75, a * .55), pole=(1, 0, -.6), thumb=UP, hand=FWD, shape='flat'), r=dict(p=b.front(-.7, .75, a * .55), pole=(-1, 0, -.6), thumb=UP, hand=FWD, shape='flat'), hip=(L - .1) * .55, spine=(16, 0), emo='panic'),
        'joelho_alto': dict(l=dict(p=b.front(.7, .85, .22), pole=(1, .4, -.4), thumb=UP, shape='fist'), r=dict(p=b.side(-1, .1, .16, .22), pole=(-1, .6, -.3), thumb=FWD, shape='fist'), legs=dict(l=(0, -L * .42, L * .46)), emo='happy'),
        'chute': dict(l=dict(p=b.side(1, .7, .3, .1), pole=(1, .3, -.4), thumb=UP, shape='open'), r=dict(p=b.side(-1, .7, .3, -.1), pole=(-1, .3, -.4), thumb=UP, shape='open'), legs=dict(l=(0, -L * .72, L * .55)), spine=(-10, 0), emo='rage'),
        'torcido': dict(l=dict(p=b.front(-.3, .8, .2), pole=(1, 0, -.5), thumb=UP, shape='point'), r=dict(p=b.side(-1, .3, .16, .16), pole=(-1, .6, -.3), thumb=FWD, shape='fist'), spine=(6, 38), head=(0, 34, 0), emo='suspicious'),
        'cruzados': dict(l=dict(p=b.front(-.42, .62, .16), pole=(1, 0, -.6), thumb=UP, hand=(-1, .1, .1), shape='flat'), r=dict(p=b.front(.42, .50, .05), pole=(-1, 0, -.6), thumb=UP, hand=(1, .1, .1), shape='flat'), emo='neutral'),
        'corrida': dict(l=dict(p=b.front(.6, .75, .3), pole=(1, .4, -.4), thumb=UP, shape='fist'), r=dict(p=b.side(-1, .25, .12, .3), pole=(-1, .6, -.1), thumb=FWD, shape='fist'), legs=dict(l=(0, -L * .5, L * .25), r=(0, L * .5, L * .4)), spine=(14, 0), emo='panic'),
        'cabeca': dict(l=dict(p=b.face(.95, .55, -.12), pole=(1, .1, -.2), thumb=UP, hand=(-.3, .2, 1), shape='open'), r=dict(p=b.face(-.95, .55, -.12), pole=(-1, .1, -.2), thumb=UP, hand=(.3, .2, 1), shape='open'), emo='panic'),
    }


def strike(arm, s):
    """Put an actor (idle, prepared) into one spec of poses()."""
    if s.get('hip') or s.get('legs'):
        P = arm.pose.bones; feet = {q: P[f'foot_{q}'].matrix.translation.copy() for q in 'lr'}; d = s.get('hip', 0.0); m = P['pelvis'].matrix.copy(); m.translation.z -= d; P['pelvis'].matrix = m; rig.up()
        for q in 'lr': v = feet[q] + Vector(s.get('legs', {}).get(q, (0, 0, 0))) - P[f'foot_{q}'].matrix.translation; rig.lift(arm, q, v)
    sp = s.get('spine', (0, 0)); rig.turn(arm, 'spine_02', sp[0], sp[1]); h = s.get('head'); h and rig.turn(arm, 'Head', *h)
    for q in 'lr': s.get(q) and rig.arm_to(arm, q, s[q])
    rig.fingers(arm, s); rig.settle(arm)
    if s.get('emo'): rig.face(arm, s['emo'])


if __name__ == '__main__':
    out, key = sys.argv[1:3]; px = int(sys.argv[3]) if len(sys.argv) > 3 else 420; bpy.ops.wm.read_factory_settings(use_empty=True); clips = chars.load_clips(); castshow.studio(6); sc = bpy.context.scene; a = cast.build(key); t0 = time.time(); R = []
    b0 = rig.prepare(a); names = list(poses(b0)) if len(sys.argv) < 5 or sys.argv[4] == 'all' else sys.argv[4].split(','); top = max((a.matrix_world.inverted() @ o.matrix_world @ Vector(c)).z for o in a.children for c in o.bound_box); w = a['aw'] * 2 + rig.Body(a).TW
    castshow.cam((-2.0, -7.5, top * .72), (0, 0, top * .56), 50 * 7.8 / max(top * 1.45, w * 1.3) / 1.3); castshow.setup(px, 1.0, 14); sc.render.resolution_x = px; sc.render.resolution_y = int(px * .75); sc.render.use_persistent_data = True
    for n in names:
        rig.pose_still(a, clips, 'Idle_Loop', 10); strike(a, poses(rig.prepare(a))[n]); sc.render.filepath = p = f'{out[:-4]}_{n}.png'; bpy.ops.render.render(write_still=True); R.append(f'{p}={n}')
    open(out[:-4] + '.txt', 'w').write('\n'.join(R)); print('done', round(time.time() - t0, 1))
