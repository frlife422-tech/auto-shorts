"""The regulars in their own places. python3 -m city.folk <place> <in.blend> <out.blend> : seats and stands everybody of FOLK, then measures every body part against the set.
Each line: key, how ('stand' | 'chair' | 'bench' | 'stool'), (x, y, floor z) in the place, yaw, dict(tic, t, emo, look, seat height, hands). Yaw 0 looks at the street (-y)."""
import sys, os, math
import bpy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, HERE)
from city import kit

UP3 = 7.3                                                                          # floor of the third storey (flat 3B)
FOLK = {
    'tony': [('tony', 'stand', (7.8, 7.33, 0), 6, dict(emo='happy')), ('entregador', 'stand', (6.35, 2.55, 0), 176, dict(tic='late', t=.5)), ('policial', 'bench', (13.0, 2.345, 0), 180, dict(z=.465, depth=.46, emo='suspicious', look=(.5, 0), off=('coffee',), k=dict(left='table', right='table', splay=8, table=(.875, .56)))),
             ('vo', 'chair', (3.24, 3.9, 0), 83, dict(z=.46, pull=.14, emo='happy')), ('r11', 'chair', (4.76, 3.9, 0), -83, dict(z=.46, pull=.28, emo='smug', off=('camera', 'map'), k=dict(left='table', right='lap', table=(.885, .80)))), ('brutus', 'bench', (10.5, 6.045, 0), 0, dict(z=.41, depth=.49, emo='happy')), ('bix', 'stand', (6.12, 5.81, .30), 180, dict(emo='smug'))],
    'mart': [('gerente', 'stand', (7.75, 4.1, 0), 20, dict(tic='clap', t=.4)), ('r05', 'stand', (11.0, 2.75, 0), 90, dict(emo='tired')), ('r13', 'stand', (2.55, 2.15, 0), 180, dict(emo='neutral')), ('r17', 'stand', (9.15, 3.1, 0), -90, dict(emo='tired')),
             ('brutus', 'stand', (5.55, 12.95, 0), 20, dict(emo='happy')), ('bix', 'stand', (7.75, 13.1, 0), -15, dict(emo='scheming'))],
    'gym': [('rival', 'stand', (5.3, 10.3, 0), 25, dict(tic='kiss_biceps', t=1.3)), ('r20', 'bench', (2.98, 10.8, 0), 90, dict(z=.49, depth=.36, high=.02, emo='tired')), ('r02', 'stand', (6.9, 1.9, 0), 180, dict(emo='happy')), ('brutus', 'stand', (4.55, 8.4, 0), 14, dict(emo='happy')), ('bix', 'stand', (5.3, 6.6, 0), -30, dict(emo='smug'))],
    'home': [('sindico', 'stand', (3.4, 3.0, 0), 60, dict(tic='tap_clipboard', t=.6)), ('vo', 'stand', (1.75, 5.4, 0), -60, dict(tic='fix_glasses', t=1.0)), ('vizinha', 'stand', (3.7, 8.27, UP3), -80, dict(tic='shush_broom', t=.3)), ('brutus', 'bench', (4.505, 3.72, UP3), -90, dict(z=.42, depth=.555, emo='happy')), ('bix', 'bench', (4.505, 2.12, UP3), -90, dict(z=.42, depth=.535, emo='smug'))],
}


def tree(o, dg, M=None):
    e = o.evaluated_get(dg); m = e.to_mesh(); M = M or o.matrix_world; V = [M @ q.co for q in m.vertices]; F = [tuple(p.vertices) for p in m.polygons]; e.to_mesh_clear(); return V, F, (BVHTree.FromPolygons(V, F) if F else None)


def boxof(o): P = np.array([o.matrix_world @ Vector(c) for c in o.bound_box]); return P.min(0), P.max(0)


_T = {}
ORG = np.zeros(3)


def crossings(arm, others, slack=.006, soft=('hips', 'seat')):
    """Body parts and props of an actor that go through other meshes: [(mm, part, thing, (x, y, z))], deepest first. mm = thinnest side of the crossed region."""
    dg = bpy.context.evaluated_depsgraph_get(); out = []; O = [(o, *boxof(o)) for o in others]
    for o in arm.children:
        if o.type != 'MESH' or o.hide_render or o.get('flap'): continue
        nm = o.name.split('.')[0]
        lo, hi = boxof(o); t = None
        for q, a, b in O:
            if (a > hi).any() or (b < lo).any(): continue
            if t is None: V, F, t = tree(o, dg)
            if t is None: break
            if q.name not in _T: _T[q.name] = tree(q, dg)
            W, G, u = _T[q.name]
            if u is None: continue
            H = t.overlap(u)
            if not H: continue
            P = np.array([V[i] for k, _ in H for i in F[k]]); C = []
            for _, k in H:                                                         # big triangles of the set are cut down to the part near the body piece
                C += [np.clip(np.array(W[i]), lo, hi) for i in G[k]]
            Q = np.array(C); l, h = np.maximum(P.min(0), Q.min(0)), np.minimum(P.max(0), Q.max(0)); d = float((h - l).min())
            if d > (.015 if 'sole' in nm and any(w in q.name for w in ('floor', 'rug', 'mat')) else slack) and not nm.endswith(soft): out.append((round(d * 1000), nm, q.name, tuple(round(float(x), 2) for x in (l + h) / 2 - ORG)))
    return sorted(out, reverse=True)


def place(n, O, clips, only=None):
    from city import people; kit.CURRENT[0] = 'people'; A = []
    for key, how, (x, y, z), rz, k in FOLK[n]:
        if only and key not in only: continue
        p = (O[0] + x, O[1] + y, O[2] + z); k = dict(k)
        if how == 'stand':                                                         # on the mat, rug or rubber floor that lies there
            ok, q, *_ = bpy.context.scene.ray_cast(bpy.context.evaluated_depsgraph_get(), Vector((p[0], p[1], p[2] + .06)), Vector((0, 0, -1)), distance=.08); p = (p[0], p[1], q.z) if ok else p
            a = people.put_cast(key, 'Idle_Loop', 10 + 7 * len(A), p, rz, tic=k.get('tic'), t=k.get('t', 1.0), emo=k.get('emo'), lk=k.get('look', (0, 0)), clips=clips)
        else:
            if k.get('pull'):                                                      # a broad belly: the chair stands further from the table
                q = people.seat_at(p, rz, 0, k['pull']); c = min((o for o in bpy.data.objects if o.name.startswith('chair_')), key=lambda o: (o.location.xy - Vector(p).xy).length); c.location.x += q[0] - p[0]; c.location.y += q[1] - p[1]; p = (q[0], q[1], p[2]); bpy.context.view_layer.update()
            b = people.seat_at(p, rz, 0, .15) if how == 'chair' else p; ok, q, *_ = bpy.context.scene.ray_cast(bpy.context.evaluated_depsgraph_get(), Vector((*people.seat_at(p, rz, 0, -.62)[:2], p[2] + .05)), Vector((0, 0, -1)), distance=.08); p = (p[0], p[1], q.z) if ok else p; s = dict(z=O[2] + z + k['z'], depth=k.get('depth', .43), floor=p[2], k=dict(high=k.get('high', .5), **{q: (v[0] + O[2] + z, v[1]) if q == 'table' else v for q, v in k.get('k', {}).items()}))
            a = people.put_cast(key, 'Sitting_Idle_Loop', 10 + 7 * len(A), b, rz, emo=k.get('emo'), lk=k.get('look', (0, 0)), seat=s, clips=clips, without=k.get('off', ()))
        A.append((key, a))
    bpy.context.view_layer.update(); return A


if __name__ == '__main__':
    from city.rooms import PLACES
    import chars
    n, src, dst = sys.argv[1:4]; only = sys.argv[4].split(',') if len(sys.argv) > 4 else None; bpy.ops.wm.open_mainfile(filepath=src); c = bpy.data.collections.get('people')
    for o in list(c.objects) if c else []: bpy.data.objects.remove(o, do_unlink=True)
    ORG = np.array(PLACES[n][1]); clips = chars.load_clips(); A = place(n, PLACES[n][1], clips, only); kids = {o.name for _, a in A for o in [a] + list(a.children)}
    S = [o for o in bpy.context.scene.objects if o.type == 'MESH' and not o.hide_render and o.name not in kids and 'footrest' not in o.name and 'cushion' not in o.name]; bad = 0; assert all((a.location - Vector(PLACES[n][1]) - Vector(q[2])).length < .8 for (_, a), q in zip(A, [q for q in FOLK[n] if not only or q[0] in only])), 'somebody is not at the seat'
    for i, (k, a) in enumerate(A):
        R = crossings(a, S + [o for _, b in A[i + 1:] for o in b.children if o.type == 'MESH' and not o.hide_render]); bad += bool(R); print(f'FOLK {n} {k:11s}', 'ok' if not R else R[:5], flush=True)
    bpy.ops.wm.save_as_mainfile(filepath=dst, compress=True); print('FOLK', n, 'FAILED' if bad else 'PASS', bad)
