"""Real size of every actor, measured on the built body: python3 sizes.py [keys] writes sizes.json (metres).
h, eye, elbow: standing (soles at 0). w, d: widest and deepest in the idle pose, arms hanging. sit: crown above the seat. leg: seat height that lets the soles rest flat."""
import sys, os, json
import bpy
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import chars, cast, blocky, figure_rig as rig


def measure(key, clips):
    old = key in ('bix', 'brutus') and key not in cast.CAST; a = blocky.build(key) if old else cast.build(key); sc = bpy.context.scene
    if old: blocky.play(a, clips['Idle_Loop']); sc.frame_set(10)
    else: rig.pose_still(a, clips, 'Idle_Loop', 10)
    bpy.context.view_layer.update(); B = [(o, [o.matrix_world @ Vector(c) for c in o.bound_box]) for o in a.children if o.type == 'MESH' and o.parent_type == 'BONE' and not o.get('held') and not o.get('bag')]; P = [v for _, L in B for v in L]; z0 = min(v.z for v in P)
    hd = [v.z for o, L in B if o.name.split('.')[0].endswith('_head') for v in L]; el = a.pose.bones['lowerarm_l'].matrix.translation.z; L, knee, LW, TD, lx, TH = a['dims']; top = max(v.z for v in P)
    r = dict(h=top - z0, crown=max(hd) - z0, eye=min(hd) + .56 * (max(hd) - min(hd)) - z0, elbow=el - z0, w=max(v.x for v in P) - min(v.x for v in P), d=max(v.y for v in P) - min(v.y for v in P), sit=top - z0 - L + LW / 2, leg=knee - LW / 2, td=TD, **{q: blocky.SPEC[key][w] * blocky.K for q, w in (('tw', 'torsoW'), ('arm', 'armW'), ('th', 'torsoH'), ('lw', 'legW'))}, L=L)
    for o in list(a.children) + [a]: bpy.data.objects.remove(o, do_unlink=True)
    return {k: round(float(v), 3) for k, v in r.items()}


if __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True); clips = chars.load_clips(); import fcntl; K = sys.argv[1].split(',') if len(sys.argv) > 1 else ['bix', 'brutus'] + [k for k in cast.CAST if k not in ('bix', 'brutus')]; f = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sizes.json'); D = json.load(open(f)) if os.path.exists(f) else {}
    N = {}
    for k in K: N[k] = measure(k, clips); print(k, N[k], flush=True)
    with open(f + '.lock', 'w') as q: fcntl.flock(q, fcntl.LOCK_EX); D = json.load(open(f)) if os.path.exists(f) else {}; D.update(N); json.dump(D, open(f, 'w'), indent=0)          # parts may run side by side
