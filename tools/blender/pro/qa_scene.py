# Scene pre-flight (inside Blender, before rendering): catches problems that would otherwise only show up in the video.
#   feet      : soles float above / sink into the floor
#   bodies    : the two characters pass through each other
#   set       : a character stands inside furniture / walls
#   camera    : the camera sits inside or right against geometry
#   framing   : a head is out of frame, cut at the top, or hidden behind something
# Usage from a shot script:  import qa_scene; rep = qa_scene.run([bix, bru], frames, out_json)   (errors -> rep['errors'])
import bpy, json, math
import chars
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view

FLOORISH = ('floor', 'rug', 'puddle', 'damp', 'cyc', 'Plane', 'tube_glow', 'road', 'sidewalk', 'curb', 'zebra', 'dash', 'platform_mat')


def _parts(arm):
    return [o for o in arm.children if o.type == 'MESH' and not o.hide_render]


def _bvh(objs, dg):
    verts, polys = [], []
    for o in objs:
        e = o.evaluated_get(dg); me = e.to_mesh(); mw = e.matrix_world; b = len(verts)
        verts += [mw @ v.co for v in me.vertices]; polys += [[b + i for i in p.vertices] for p in me.polygons]
        e.to_mesh_clear()
    return BVHTree.FromPolygons(verts, polys) if polys else None, verts


def _bbox(verts, pad=0.0):
    mn = Vector([min(v[i] for v in verts) - pad for i in range(3)]); mx = Vector([max(v[i] for v in verts) + pad for i in range(3)])
    return mn, mx


def _obj_bbox(o):
    cs = [o.matrix_world @ Vector(c) for c in o.bound_box]; return _bbox(cs)


def _hit(a, b):
    return all(a[0][i] <= b[1][i] and b[0][i] <= a[1][i] for i in range(3))


def run(arms, frames, out_json=None, cameras=None):
    sc = bpy.context.scene; cur = sc.frame_current; err, warn = [], []
    char_objs = {o for a in arms for o in [a] + list(a.children)}
    set_objs = [o for o in sc.objects if o.type == 'MESH' and o not in char_objs and not o.hide_render and not o.name.startswith(FLOORISH) and not o.get('debris')]
    frames = list(frames)
    # --- feet
    for a in arms:
        soles = [o for o in a.children if o.name.startswith(('sole_', 'sneaker_'))]
        if not soles: continue
        lows = []
        for f in frames:
            sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); _, vs = _bvh(soles, dg)
            c = sum(vs, Vector()) / len(vs); lows.append(min(v.z for v in vs) - chars.floor_height(c.x, c.y, char_objs))
        med = sorted(lows)[len(lows) // 2]
        if med > 0.03: err.append(f'{a.name}: feet float {med * 100:.1f} cm above the floor')
        elif med < -0.02: err.append(f'{a.name}: feet sink {-med * 100:.1f} cm into the floor')
    # --- bodies and set
    for f in frames:
        sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
        trees = {a.name: _bvh(_parts(a), dg) for a in arms}
        names = list(trees)
        for i in range(len(names)):
            for j in range(i + 1, len(names)):
                ta, tb = trees[names[i]][0], trees[names[j]][0]
                n = len(ta.overlap(tb)) if ta and tb else 0
                if n > 150: err.append(f'frame {f}: {names[i]} and {names[j]} pass through each other ({n} face pairs)')
                elif n > 0: warn.append(f'frame {f}: {names[i]} touches {names[j]} ({n} face pairs)')
        for nm, (tree, vs) in trees.items():
            if not tree: continue
            bb = _bbox(vs)
            for o in set_objs:
                if not _hit(bb, _obj_bbox(o)): continue
                t2, _ = _bvh([o], dg)
                n = len(tree.overlap(t2)) if t2 else 0
                if n > 25: err.append(f'frame {f}: {nm} is inside "{o.name}" ({n} face pairs)')
                elif n > 3: warn.append(f'frame {f}: {nm} grazes "{o.name}" ({n} face pairs)')
    # --- cameras and framing
    marks = sorted(sc.timeline_markers, key=lambda m: m.frame)
    for f in frames:
        sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
        cam = ([m.camera for m in marks if m.frame <= f and m.camera] or [sc.camera])[-1]
        if cam is None: continue
        cp = cam.matrix_world.translation
        for d in (Vector((1, 0, 0)), Vector((-1, 0, 0)), Vector((0, 1, 0)), Vector((0, -1, 0)), Vector((0, 0, 1)), Vector((0, 0, -1))):
            hit, loc, nrm, idx, ob, _ = sc.ray_cast(dg, cp, d, distance=0.12)
            if hit and ob not in char_objs: err.append(f'frame {f}: camera "{cam.name}" is against/inside "{ob.name}"'); break
        seen = 0
        for a in arms:
            hb = a.pose.bones.get('Head')
            if not hb: continue
            head = a.matrix_world @ ((hb.head + hb.tail) / 2); top = a.matrix_world @ hb.tail + Vector((0, 0, 0.06))
            p = world_to_camera_view(sc, cam, head); pt = world_to_camera_view(sc, cam, top)
            if p.z <= 0 or not (0 < p.x < 1 and 0 < p.y < 1): continue
            seen += 1
            if pt.y > 1.0: warn.append(f'frame {f}: {a.name} head cut at the top ({cam.name})')
            if p.x < 0.08 or p.x > 0.92: warn.append(f'frame {f}: {a.name} face at the frame edge ({cam.name})')
            v = head - cp; hit, loc, nrm, idx, ob, _ = sc.ray_cast(dg, cp, v.normalized(), distance=v.length - 0.15)
            if hit and ob not in char_objs: warn.append(f'frame {f}: {a.name} face hidden behind "{ob.name}" ({cam.name})')
        if seen == 0 and not cam.name.startswith(('ins_', 'gift_')): err.append(f'frame {f}: no face in frame ({cam.name})')   # inserts show props
    sc.frame_set(cur)
    # collapse repeats ("frame 12: X" ... "frame 40: X" -> one line with the frames)
    def collapse(lines):
        out = {}
        for l in lines:
            if l.startswith('frame '):
                fr, msg = l[6:].split(': ', 1); out.setdefault(msg, []).append(fr)
            else: out.setdefault(l, [])
        return [m + (f"  [frames {','.join(fs)}]" if fs else '') for m, fs in out.items()]
    rep = {'errors': collapse(err), 'warnings': collapse(warn), 'frames': frames}
    print('QA scene:', 'OK' if not rep['errors'] else 'PROBLEMS')
    for e in rep['errors']: print('  ERROR  ', e)
    for w in rep['warnings']: print('  warning', w)
    if out_json: json.dump(rep, open(out_json, 'w'), indent=1)
    return rep
