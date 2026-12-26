"""Free width map of an interior: horizontal distance from every floor point to the nearest solid thing between shin and head height.
python3 -m city.clearance <place.blend> <place> <out.png> [floor z in the place] [x0,x1,y0,y1] [head height]
Colours: red blocked, orange only a child, yellow normal people, light green Brutus sideways, green Brutus front on.
Floor, rugs and thresholds (below LOW) and whatever hangs above the head are ignored; doors count as they stand in the file."""
import sys, os
import bpy, numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from city.rooms import PLACES
TURN = [0]; STEP = 0.05;          # TURN: how far the place is turned with its building, degrees


def RZ_(a): a = np.radians(a); return np.array([[np.cos(a), -np.sin(a), 0], [np.sin(a), np.cos(a), 0], [0, 0, 1]])          # V @ RZ_ turns town coordinates back into the place

LOW = 0.16; R = (.22, .36, .48, .95)


def points(O, box, z0, head):
    """Surface samples (closer than STEP) of everything solid in the height band, in place coordinates."""
    out = []; lo = np.array([box[0] - 1, box[2] - 1, z0 + LOW]); hi = np.array([box[1] + 1, box[3] + 1, z0 + head]); dg = bpy.context.evaluated_depsgraph_get()
    for o in bpy.data.objects:
        if o.type != 'MESH' or o.hide_render or not o.data.polygons or o.get('person') or (o.parent and (o.parent.get('person') or o.parent.type == 'ARMATURE')): continue
        c = o.users_collection[0].name if o.users_collection else ''
        if c == 'people' or (o.get('movable') and max(o.dimensions) < .35): continue
        ev = o.evaluated_get(dg); me = ev.to_mesh(); n = len(me.vertices); V = np.empty(n * 3); me.vertices.foreach_get('co', V); V = V.reshape(-1, 3); M = np.array(o.matrix_world); V = (V @ M[:3, :3].T + M[:3, 3] - np.array(O)) @ RZ_(TURN[0]); me.calc_loop_triangles(); T = np.empty(len(me.loop_triangles) * 3, np.int64); me.loop_triangles.foreach_get('vertices', T); P = V[T.reshape(-1, 3)]; ev.to_mesh_clear()
        P = P[((P.max(1) >= lo) & (P.min(1) <= hi)).all(1)]
        if not len(P): continue
        k = np.ceil(np.maximum(np.linalg.norm(P[:, 1] - P[:, 0], axis=1), np.linalg.norm(P[:, 2] - P[:, 0], axis=1)) / (STEP * .7)).astype(int).clip(1, 400)
        for q in np.unique(k):
            a, b = np.meshgrid(np.arange(q + 1) / q, np.arange(q + 1) / q); m = a + b <= 1 + 1e-9; a, b = a[m], b[m]; T3 = P[k == q]
            for s in range(0, len(T3), 4000): t = T3[s:s + 4000]; X = (t[:, None, 0] + a[None, :, None] * (t[:, None, 1] - t[:, None, 0]) + b[None, :, None] * (t[:, None, 2] - t[:, None, 0])).reshape(-1, 3); out.append(X[((X >= lo) & (X <= hi)).all(1)][:, :2])
    return np.concatenate(out)


def field(O, box, z0=0.0, head=2.32):
    from scipy.ndimage import distance_transform_edt; TURN[0] = next((v[2] if len(v) > 2 else 0 for v in PLACES.values() if tuple(v[1]) == tuple(O)), 0)
    x = np.arange(box[0] - 1, box[1] + 1, STEP); y = np.arange(box[2] - 1, box[3] + 1, STEP); G = np.ones((len(y), len(x)), bool); P = points(O, box, z0, head); i = ((P[:, 0] - x[0]) / STEP).round().astype(int); j = ((P[:, 1] - y[0]) / STEP).round().astype(int); m = (i >= 0) & (i < len(x)) & (j >= 0) & (j < len(y)); G[j[m], i[m]] = False
    D = distance_transform_edt(G) * STEP; c = int(round(1 / STEP)); return x[c:-c], y[c:-c], D[c:-c, c:-c]


if __name__ == '__main__':
    f, n, out = sys.argv[1:4]; z0 = float(sys.argv[4]) if len(sys.argv) > 4 else 0.0; box = [float(v) for v in sys.argv[5].split(',')] if len(sys.argv) > 5 else [0, 15, -1.5, 18]; head = float(sys.argv[6]) if len(sys.argv) > 6 else 2.32
    bpy.ops.wm.open_mainfile(filepath=f); x, y, D = field(PLACES[n][1], box, z0, head); np.save(out[:-4] + '.npy', D)
    from PIL import Image
    C = np.array([(170, 40, 40), (235, 130, 40), (240, 215, 80), (150, 215, 120), (30, 140, 70)], np.uint8); Image.fromarray(C[np.digitize(D, R)][::-1]).resize((len(x) * 3, len(y) * 3), 0).save(out); print(n, z0, D.shape, 'max', round(D.max(), 2), 'front', round((D > R[3]).mean(), 2), 'sideways', round((D > R[2]).mean(), 2), 'people', round((D > R[1]).mean(), 2))
