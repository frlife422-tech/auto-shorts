"""Real acting from the episode scenes for the sound stage of Brickville Studio 3D: bone rotations at 12 per second, plus the props that move.
    QUAT=... python3 studio_acting.py <module> <scene> <place.blend> <take name> <flip 0|1> <origin x> <origin y> <floor z> <first> <last> actor[=cast key],... [prop,...]
Rotations are relative to the hanging pose of studio_export.py, so a take also fits another body of the cast."""
import importlib, json, os, sys
import bpy
from mathutils import Matrix, Vector
import actclip, epi, studio_export as X

OUT = os.path.join(os.path.dirname(X.OUT), 'atuacao')


def main():
    mod, scene, blend, name, flip, ox, oy, oz, a, z, who = sys.argv[1:12]; props = sys.argv[12].split(',') if len(sys.argv) > 12 else []; importlib.import_module(mod); a, z = int(a), int(z)
    if mod.startswith('ep'): s = epi.make(scene, blend, None)
    else: f, place, n, mood = actclip.X[scene]; s = actclip.Set(place, blend, n, mood, None); f(s)
    o = s.at(0, 0, 0); P = Matrix(((s.at(1, 0, 0) - o), (s.at(0, 1, 0) - o), Vector((0, 0, 1)))).transposed().to_4x4(); P.translation = Vector((o.x, o.y, 0)); G = float(oz) + (s.o.z if hasattr(s, 'o') else 0)
    B = Matrix(((1, 0, 0, 0), (0, 0, 1, 0), (0, -1, 0, 0), (0, 0, 0, 1)))                  # Blender axes -> three.js axes
    F = (Matrix.Rotation(3.14159265, 4, 'Z') if flip == '1' else Matrix.Identity(4)) @ Matrix.Translation((-float(ox), -float(oy), -G)) @ P.inverted(); T = []; Q = []
    for w in who.split(','):
        n, _, k = w.partition('='); j = json.load(open(f'{X.OUT}/{k or n}.json')); from mathutils import Quaternion as Qt
        T.append((bpy.data.objects[n], {b['name']: Qt(b['hang']) for b in json.load(open(f'{X.OUT}/{"brutus" if n in ("brutus", "juiz") else n}.json'))['bones']}, dict(key=k or n, base=[], rot=[])))
    s.sc.frame_set((a + z) // 2); X.rig.up(); near = lambda x: ((F @ x.matrix_world).translation - (F @ T[0][0].matrix_world).translation).length
    for p in props: q = min((x for x in bpy.data.objects if x.name.startswith(p) and x.type == 'MESH' and not x.hide_render), key=near); Q.append((q, dict(name=p, dims=[round(v, 4) for v in q.dimensions], pos=[], rot=[])))
    for f in range(a, z + 1, 2):
        s.sc.frame_set(f); X.rig.up()
        for ob, H, d in T:
            R = {}; row = []
            for b, par in X.BONES:
                M = F @ ob.matrix_world @ ob.pose.bones[b].matrix; r = (B @ (M.to_quaternion() @ H[b].inverted()).to_matrix().to_4x4() @ B.inverted()).to_quaternion(); R[b] = r; l = (R[par].inverted() @ r) if par else r; row += [round(l.x, 4), round(l.y, 4), round(l.z, 4), round(l.w, 4)]
                if b == 'pelvis': d['base'] += [round(v, 4) for v in B @ M.translation]
            d['rot'] += row
        for ob, d in Q:
            q = next(x for x in bpy.data.objects if x.name == ob.name); M = F @ q.matrix_world; c = M @ (sum((Vector(k) for k in q.bound_box), Vector()) / 8); r = (B @ M.to_quaternion().to_matrix().to_4x4() @ B.inverted()).to_quaternion(); d['pos'] += [round(v, 4) for v in B @ c] if not q.hide_render else [0, -9, 0]; d['rot'] += [round(r.x, 4), round(r.y, 4), round(r.z, 4), round(r.w, 4)]
    os.makedirs(OUT, exist_ok=True); json.dump(dict(cena=scene, fps=12, quadros=(z - a) // 2 + 1, atores=[d for *_, d in T], props=[d for _, d in Q]), open(f'{OUT}/{name}.json', 'w'), separators=(',', ':')); print('TAKE', name, (z - a) // 2 + 1, 'frames', os.path.getsize(f'{OUT}/{name}.json') // 1024, 'kB', [d['base'][:3] + d['base'][-3:] for *_, d in T], [d['pos'][:3] + d['pos'][-3:] for _, d in Q])


main()
