"""Nothing goes through anything: exact mesh overlap of every person and vehicle against everything near it.
python3 -m city.qa_static <file.blend>"""
import sys, os
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import numpy as np
SKIP = ('roads', 'blocks', 'lots', 'markings', 'drains', 'plaza_floor', 'park', 'hills', 'skyline', 'litter', 'grass', 'treepit', 'rain', 'water_manhole', 'weed')


def main(path):
    bpy.ops.wm.open_mainfile(filepath=path); dg = bpy.context.evaluated_depsgraph_get(); items = []; root = lambda o: root(o.parent) if o.parent else o; soft = {}
    for o in bpy.data.objects:                                                   # skinned cloth: check it as worn, not as sewn
        if o.type == 'MESH' and any(m.type == 'ARMATURE' for m in o.modifiers): e = o.evaluated_get(dg); me = e.to_mesh(); soft[o.name] = ([o.matrix_world @ v.co for v in me.vertices], [p.vertices[:] for p in me.polygons]); e.to_mesh_clear()
    for o in bpy.data.objects:
        if o.type != 'MESH' or o.name.startswith(SKIP) or not o.users_collection or o.users_collection[0].name == 'ground': continue      # paint, cracks, leaves and slabs lie under wheels by design
        B = soft[o.name][0] if o.name in soft else [o.matrix_world @ Vector(c) for c in o.bound_box]; items.append((o, np.min(B, 0), np.max(B, 0), root(o)))
    act = [i for i in items if i[3].get('person') or 'r' in i[3].keys()]; lo = np.array([i[1] for i in items]); hi = np.array([i[2] for i in items]); T = {}; bad = {}

    def tree(o):
        if o.name not in T and o.name in soft: T[o.name] = BVHTree.FromPolygons(*soft[o.name])
        if o.name not in T: T[o.name] = BVHTree.FromPolygons([o.matrix_world @ v.co for v in o.data.vertices], [p.vertices[:] for p in o.data.polygons]) if len(o.data.polygons) else None
        return T[o.name]
    for o, a, b, r in act:
        for k in np.where(((lo < b) & (hi > a)).all(1))[0]:
            q = items[k]
            if q[3] == r: continue
            t, u = tree(o), tree(q[0])
            if t and u and (n := len(t.overlap(u))): key = tuple(sorted((r.name, q[3].name))); bad.setdefault(key, []).append((o.name, q[0].name, n))
    st = [i for i in items if i[0].users_collection[0].name in ('street', 'plaza', 'trees') and not i[0].name.startswith(('grass', 'weed', 'festoon', 'fl_', 'hedges')) and i[0] not in {q[0] for q in act}]; tr = lambda o: o.users_collection[0].name == 'trees'
    A = np.array([i[1] for i in st]); Z = np.array([i[2] for i in st])
    for n, (o, a, b, r) in enumerate(st):                                          # furniture against furniture (plants may touch plants)
        for k in np.where(((A < b - 0.01) & (Z > a + 0.01)).all(1))[0]:
            q = st[k]
            if k <= n or (tr(o) and tr(q[0])) or {o.name.split('_')[0].split('.')[0], q[0].name.split('_')[0].split('.')[0]} == {'bike', 'rack'}: continue
            if o.name.startswith(('chain', 'railfence')) and q[0].name.startswith(('chain', 'railfence')): continue      # neighbours share a post
            if (n2 := len(tree(o).overlap(tree(q[0])))): bad.setdefault((o.name, q[0].name), []).append(tuple(round(x, 1) for x in o.matrix_world.translation) + (n2,))
    wl = [i for i in items if i[0].users_collection[0].name in ('buildings', 'places', 'walls') and not i[0].name.startswith(('pic_', 'fair_gate', 'festoon'))]; WA, WZ = np.array([i[1] for i in wl]), np.array([i[2] for i in wl]); hang = ('festoon', 'strings', 'upole', 'billboard', 'grass', 'fl_')
    for o, a, b, r in st:                                                          # furniture and trees against walls, wires and rides
        if o.name.startswith(hang): continue
        for k in np.where(((WA < b - 0.01) & (WZ > a + 0.01)).all(1))[0]:
            q = wl[k][0]
            if (n2 := len(tree(o).overlap(tree(q)))): bad.setdefault((o.name, q.name), []).append(tuple(round(x, 1) for x in o.matrix_world.translation) + (n2,))
    print('walls, wires and rides', len(wl)); print('furniture pieces cross-checked', len(st)); print('checked', len({i[3].name for i in act}), 'people and vehicles against', len(items), 'objects')
    for k, v in sorted(bad.items()): print('CROSS', k, len(v), v[:2])
    print('PASS' if not bad else f'FAIL {len(bad)}'); return bad


if __name__ == '__main__': sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); main(sys.argv[1])
