"""Do planted shoes slide? python3 footqa.py <keys|all> : every actor walks in on a curve, brakes and turns to the mark. Prints mm per frame of any sole point
that touches the floor in two neighbouring frames (median, 90 %, worst and its frame) and the deepest sole; FAIL over 6 mm."""
import sys, os
import bpy, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import chars, cast, figure_rig as rig


def slide(a, f0, f1):
    sc = bpy.context.scene; V = []; S = {}; O = {sd: [o for o in rig.soles(a) if o.parent_bone.endswith('_' + sd)] for sd in 'lr'}
    for f in range(f0, f1 + 1): sc.frame_set(f); S[f] = {sd: rig.corners(a, O[sd]) for sd in 'lr'}
    lo = min(S[f][sd][:, 2].min() for f in S for sd in 'lr')
    for f in range(f0 + 1, f1 + 1):
        for sd in 'lr':
            p, q = S[f - 1][sd], S[f][sd]; on = np.maximum(p[:, 2], q[:, 2]) < .004
            if on.any(): V.append((float(np.hypot(*(q[on, :2] - p[on, :2]).T).max() * 1000), f, sd))
    return V, lo


if __name__ == '__main__':
    K = list(cast.CAST) if sys.argv[1] == 'all' else sys.argv[1].split(','); bpy.ops.wm.read_factory_settings(use_empty=True); clips = chars.load_clips(); bad = 0
    for k in K:
        a = cast.build(k); rig.prepare(a); L = cast.CAST[k]; w = L.get('clip', 'Walk_Loop'); w = w if 'Walk' in w else 'Walk_Loop'; plan = rig.entrance(a, clips, 1, 62, (-2.1, .9), (0, 0), 25, 40, walk=w, speed=.045); plan['cue'] = 50; rig.perform(a, clips, 1, 62, tic=L.get('tic'), plan=plan); V, lo = slide(a, 1, 62); v = np.array([x[0] for x in V]); m = max(V); bad += m[0] > 6
        print(f'{k:11s} median {np.median(v):.1f}  90% {np.percentile(v, 90):.1f}  worst {m[0]:.1f} mm at {m[1]}{m[2]}  lowest {lo * 1000:+.1f} mm  hip twist {a.get('twist', 0):.0f}  {"FAIL" if m[0] > 6 else "ok"}', flush=True)
        for o in list(a.children) + [a]: bpy.data.objects.remove(o, do_unlink=True)
    print('FAILED' if bad else 'PASS', bad)
