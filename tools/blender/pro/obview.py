"""Can the viewer see what the actor holds? Rays from three cameras (front, 40 degrees to each side) at the object in the hand, carried as in figure_rig.HOLD.
python3 obview.py [object ...]            visible area in palms (palm = square of the hand's length) and visible share, best camera, on the smallest and the biggest body
python3 obview.py tune [object ...]       smallest enlargement that makes it readable (area >= .36 palm, share >= .34) with the grip gate still passing"""
import sys, os, math, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, cast, chars, hands, objects, obqa, figure_rig as rig
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
AREA, SHARE = .36, .34; CAMS = [Vector((math.sin(math.radians(a)), -math.cos(math.radians(a)), .18)).normalized() for a in (0, -40, 40)]


def tree(O):
    dg = bpy.context.evaluated_depsgraph_get(); V, F = [], []
    for o in O: e = o.evaluated_get(dg); m = e.to_mesh(); n = len(V); V += [o.matrix_world @ v.co for v in m.vertices]; F += [tuple(i + n for i in p.vertices) for p in m.polygons]; e.to_mesh_clear()
    return BVHTree.FromPolygons(V, F), V


def seen(a, o, n=34):
    """(visible area in palms, visible share) for the best camera."""
    T, V = tree([o]); B, _ = tree([c for c in a.children if c.type == 'MESH' and c is not o and not c.hide_render]); best = (0, 0); P = np.array(V); H2 = a['ha'] ** 2
    for d in CAMS:
        x = Vector((0, 0, 1)).cross(d).normalized(); y = d.cross(x); u, v = P @ np.array(x), P @ np.array(y); c = Vector(P.mean(0)); s = max(np.ptp(u), np.ptp(v)) / n; al = vi = 0
        for i in np.arange(u.min() + s / 2, u.max(), s):
            for j in np.arange(v.min() + s / 2, v.max(), s):
                q = x * float(i) + y * float(j) + d * (c.dot(d) + 4); h = T.ray_cast(q, -d)
                if h[0] is None: continue
                al += 1; g = B.ray_cast(q, -d); vi += g[0] is None or g[3] > h[3]
        best = max(best, (vi * s * s / H2, vi / max(1, al)))
    return best


def hold(a, clips, k, scale):
    o = objects.give(a, 'r', k, max(1.0, a['ha'] / .19) ** objects.OB[k].get('grow', 1.0) * scale); rig.pose_still(a, clips); hands.pose(a, 'r', hands.unpack(o['shape'])); rig.up(); return o


if __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True); A = sys.argv[1:]; tune = A[:1] == ['tune']; A = A[tune:]; clips = chars.load_clips(); act = {}
    for k in ('bix', 'brutus'): act[k] = cast.build(k, 'v_' + k); [bpy.data.objects.remove(o) for o in list(act[k].children) if o.get('held')]
    for k in A or list(objects.OB):
        if objects.OB[k]['grip'] is None: continue
        b0 = objects.OB[k]['big']; best = None
        for s in ((1, 1.12, 1.25, 1.38, 1.5, 1.65, 1.8, 2.0) if tune else (1,)):
            objects.OB[k]['big'] = b0 * s; R = []
            for a in act.values(): o = hold(a, clips, k, 1); R.append(seen(a, o)); bpy.data.objects.remove(o)
            ok = all(r[0] >= AREA and r[1] >= SHARE for r in R); F = tune and obqa.run([k]); [bpy.data.objects.remove(x) for x in list(bpy.data.objects) if x.name.startswith('q_')]
            if not F: best = (s, ok, R)
            if ok and not F: break
        s, ok, R = best or (1, False, R); print('SEEN' if ok else 'HIDDEN', k, objects.OB[k]['grip'], f'{b0} {b0 * s:.2f}', ' '.join(f'{r[0]:.2f}/{r[1]:.0%}' for r in R), '' if best else 'GRIP FAIL', flush=True)
