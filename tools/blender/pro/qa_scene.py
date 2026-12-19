# Scene pre-flight (inside Blender, before rendering): catches problems that would otherwise only show up in the video.
#   feet      : soles float above / sink into the floor
#   bodies    : the two characters pass through each other
#   set       : a character stands inside furniture / walls
#   camera    : the camera sits inside or right against geometry
#   framing   : a head is out of frame, cut at the top, or hidden behind something
#   grip      : a held prop floats off its hand, or goes into the body (head, torso) of whoever holds it
#   resting   : set objects float above / sink into the surface under them
#   self      : a character's arm / hand goes into its own head or body, arms or legs through each other
#   floor     : any part of a body below the floor (a fall that sinks into the ground)
#   props     : two props through each other (a sheet through the box it comes out of); a hand through a thin prop
# Frames: every 3rd frame of the scene (a 13-frame sample missed most of these)
# Usage from a shot script:  import qa_scene; rep = qa_scene.run([bix, bru], frames, out_json)   (errors -> rep['errors'])
import bpy, math, json
import chars
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view

FLOORISH = ('floor', 'rug', 'puddle', 'damp', 'cyc', 'Plane', 'tube_glow', 'road', 'sidewalk', 'curb', 'zebra', 'dash', 'platform_mat')


def _parts(arm):
    return [o for o in arm.children if o.type == 'MESH' and not o.hide_render and not o.get('prop')]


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


def _is_prop(o):
    while o is not None:
        if o.get('prop'): return True
        o = o.parent if o.parent and o.parent.type == 'MESH' else None
    return False


def _gap(tp, vp, th, vh):
    import props
    return props.gap_between(tp, vp, th, vh)


def check_grips(arms, frames, err, warn):
    sc = bpy.context.scene
    held = [o for o in sc.objects if o.get('held_by')]
    byname = {a.name: a for a in arms}
    for f in frames:
        sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
        for o in held:
            a = byname.get(o['held_by'])
            if a is None or o.hide_render: continue
            objs = [o] + [c for c in o.children_recursive if c.type == 'MESH' and not c.hide_render]
            tp, vp = _bvh(objs, dg)
            if not tp: continue
            hands = ('hand_l', 'hand_r') if o.get('grip') == 'both' else (o['hand'],)
            for hb in hands:
                th, vh = _bvh([c for c in a.children if c.parent_type == 'BONE' and c.parent_bone == hb and c.type == 'MESH' and not c.get('prop')], dg)
                if not th: continue
                g = _gap(tp, vp, th, vh)
                if o.get('grip') == 'edge':
                    if g > 0.008: err.append(f'frame {f}: {o.name} drifted {g * 1000:.0f} mm off {a.name} {hb}')
                elif o.get('grip') == 'through' and g > 0: err.append(f'frame {f}: {o.name} slipped out of {a.name} {hb} ({g * 1000:.0f} mm)')
                elif o.get('grip') != 'through' and g > 0.006: err.append(f'frame {f}: {o.name} floats {g * 1000:.0f} mm off {a.name} {hb}')
                elif o.get('grip') != 'through' and g < -0.03: warn.append(f'frame {f}: {o.name} sunk {-g * 1000:.0f} mm into {a.name} {hb}')
            body = [c for c in a.children if c.type == 'MESH' and not c.hide_render and not c.get('prop') and not (c.parent_type == 'BONE' and c.parent_bone.startswith(('hand_', 'lowerarm_')))]
            tb, _ = _bvh(body, dg)
            n = len(tp.overlap(tb)) if tb else 0
            if n > 20: err.append(f'frame {f}: {o.name} goes into {a.name}\'s body ({n} face pairs)')
            elif n > 0: warn.append(f'frame {f}: {o.name} touches {a.name}\'s body ({n} face pairs)')


def _grp(a, bones):
    return [c for c in a.children if c.type == 'MESH' and not c.hide_render and not c.get('prop') and c.parent_type == 'BONE' and c.parent_bone in bones]


def check_self(arms, frames, err, warn):
    """Self-intersection: forearm/hand into the head (the arm through the face), any arm segment into the head,
    forearm/hand through the torso, the two forearms through each other, the thighs through each other."""
    sc = bpy.context.scene
    for f in frames:
        sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
        for a in arms:
            T = {k: _bvh(_grp(a, b), dg)[0] for k, b in (('head', ('Head',)), ('torso', ('spine_02', 'pelvis')),
                 ('fa_l', ('lowerarm_l', 'hand_l')), ('fa_r', ('lowerarm_r', 'hand_r')), ('ua_l', ('upperarm_l',)), ('ua_r', ('upperarm_r',)),
                 ('th_l', ('thigh_l', 'calf_l')), ('th_r', ('thigh_r', 'calf_r')))}
            def n(x, y): return len(T[x].overlap(T[y])) if T[x] and T[y] else 0
            for s_ in ('l', 'r'):
                k = n('fa_' + s_, 'head') + n('ua_' + s_, 'head')
                if k > 4: err.append(f"frame {f}: {a.name}'s {'left' if s_ == 'l' else 'right'} arm goes into his head ({k} face pairs)")
                k = n('fa_' + s_, 'torso')
                if k > 20: err.append(f"frame {f}: {a.name}'s {'left' if s_ == 'l' else 'right'} forearm goes through his body ({k} face pairs)")
                elif k > 4: warn.append(f"frame {f}: {a.name}'s {'left' if s_ == 'l' else 'right'} forearm presses into his body ({k} face pairs)")
            if n('fa_l', 'fa_r') > 10: err.append(f"frame {f}: {a.name}'s forearms pass through each other")
            if n('th_l', 'th_r') > 10: err.append(f"frame {f}: {a.name}'s legs pass through each other")


def check_floor(arms, frames, err, char_objs, lying=()):
    """No body part below the floor under IT (2 cm tolerance): measured under each part's lowest point, not under the
    character's root, because a body lying down spans 1+ m (a curb, a rug edge, a step under the head).
    lying = [(arm name, f0, f1)]: frames where the body rests on the ground: it must also touch it (no hovering)."""
    sc = bpy.context.scene
    # a held prop (a phone over the thumb) or loose debris is no floor: the ray from above a part skips them
    ign = set(char_objs) | {o for o in sc.objects if o.get('prop') or o.get('debris') or (o.parent and _is_prop(o.parent))}
    for f in frames:
        sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
        for a in arms:
            worst = (0.0, None); touch = 9.0
            for o in _parts(a):
                _, vs = _bvh([o], dg)
                if not vs: continue
                lo = min(vs, key=lambda v: v.z)
                fl = chars.floor_height(lo.x, lo.y, ign, top=lo.z + 0.25)   # the floor right under this part
                if lo.z - fl < worst[0]: worst = (lo.z - fl, o.name)
                touch = min(touch, lo.z - fl)
            if worst[0] < -0.02: err.append(f'frame {f}: {a.name} goes {-worst[0] * 100:.0f} cm through the floor ({worst[1]})')
            if any(n == a.name and f0 <= f <= f1 for n, f0, f1 in lying) and touch > 0.04:
                err.append(f'frame {f}: {a.name} lies {touch * 100:.0f} cm above the floor (floats)')


def check_props(frames, err, warn, arms):
    """Props through each other (each prop with its parts is one solid), and a hand through a thin prop."""
    sc = bpy.context.scene
    roots = [o for o in sc.objects if o.type == 'MESH' and o.get('prop') and not o.get('debris') and not (o.parent and o.parent.type == 'MESH' and _is_prop(o.parent))]
    byname = {a.name: a for a in arms}
    for f in frames:
        sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
        vis = [o for o in roots if not o.hide_render]
        trees = {}
        for o in vis:
            objs = [o] + [c for c in o.children_recursive if c.type == 'MESH' and not c.hide_render]
            t, vs = _bvh(objs, dg)
            if t: trees[o.name] = (t, _bbox(vs), o)
        ks = list(trees)
        for i in range(len(ks)):
            for j in range(i + 1, len(ks)):
                (ta, ba, oa), (tb, bb, ob) = trees[ks[i]], trees[ks[j]]
                if not _hit(ba, bb): continue
                m = len(ta.overlap(tb))
                if m > 4: err.append(f'frame {f}: {ks[i]} and {ks[j]} pass through each other ({m} face pairs)')
        for nm, (t, bb, o) in trees.items():   # thin things (paper, card, cash, sign): fingers may touch, never pass through
            dims = sorted(o.dimensions)
            if dims[0] > 0.03 or not o.get('held_by') or o['held_by'] not in byname: continue
            a = byname[o['held_by']]
            for hb in ('hand_l', 'hand_r'):
                if o.get('grip') == 'through' and hb == o.get('hand'): continue   # pinched in that fist on purpose
                th, _ = _bvh(_grp(a, (hb,)), dg)
                m = len(t.overlap(th)) if th else 0
                if m > 6: err.append(f'frame {f}: {a.name}\'s {hb} goes through {nm} ({m} face pairs)')


def check_resting(objs, err, warn, char_objs):
    """Loose set dressing must touch what it stands on: no hovering, no sinking (same rays as sets.settle)."""
    import sets
    out = []
    for o in objs:
        r = sets.support_gap(o)
        if r is None: continue
        gap, sup = r
        if gap > 0.004: out.append(f'{o.name} floats {gap * 1000:.0f} mm above "{sup}"')
        elif gap < -0.008: out.append(f'{o.name} sinks {-gap * 1000:.0f} mm into "{sup}"')
    warn += out
    return out


def run(arms, frames, out_json=None, cameras=None, lying=(), whips=(), low_ok=()):
    sc = bpy.context.scene; cur = sc.frame_current; err, warn = [], []
    char_objs = {o for a in arms for o in [a] + list(a.children)}
    set_objs = [o for o in sc.objects if o.type == 'MESH' and o not in char_objs and not o.hide_render and not o.name.startswith(FLOORISH) and not o.get('debris') and not _is_prop(o)]
    loose_objs = [o for o in sc.objects if o.type == 'MESH' and o.get('loose') and not o.hide_render]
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
    # --- posture: outside a fall / squat / jump (low_ok = [(arm name, f0, f1)]) a character stands: the pelvis stays
    # near its standing height above the feet (a held mocap end pose once left Bix sitting through a whole scene)
    for a in arms:
        pb = a.pose.bones.get('pelvis')
        if not pb: continue
        h0 = (a.matrix_world @ a.data.bones['pelvis'].head_local).z - a.matrix_world.translation.z
        low = []
        for f in frames:
            if any(n == a.name and f0 <= f <= f1 for n, f0, f1 in low_ok): continue
            sc.frame_set(f); h = (a.matrix_world @ pb.head).z - a.matrix_world.translation.z
            if h < 0.72 * h0: low.append(f)
        if low: err.append(f'{a.name} is sitting / crouched outside any fall or squat (pelvis below 72% of standing)  [frames {",".join(map(str, low[:60]))}]')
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
    # --- held props and resting objects
    check_grips(arms, frames, err, warn)
    check_self(arms, frames, err, warn); check_floor(arms, frames, err, char_objs, lying); check_props(frames, err, warn, arms)
    sc.frame_set(frames[0]); check_resting(loose_objs, err, warn, char_objs)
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
            if cam.name.startswith(('ins_', 'gift_', 'obj_')): continue   # inserts frame a prop, faces may be cut
            # his own shot (close-up, side or tracking shot named after him): the shot exists for this face, another
            # face in the background does not make up for it
            own = cam.name.startswith(('cu_', 'mv_')) and cam.name.endswith('_' + a.name)
            if pt.y > 1.0: warn.append(f'frame {f}: {a.name} head cut at the top ({cam.name})')
            if p.x < 0.08 or p.x > 0.92: warn.append(f'frame {f}: {a.name} face at the frame edge ({cam.name})')
            # up close the face must point at the lens: a bowed head (the sad clip hung it ~55 deg) shows only the hair top,
            # a turned head a profile. "Close" = head within 2.6 m at a 40 mm-equivalent lens.
            if (head - cp).length * 40 / max(1.0, cam.data.lens) < 2.6:
                fwd0 = hb.bone.matrix_local.to_3x3().inverted() @ Vector((0, -1, 0))   # rest: the rig faces -Y
                fwd = ((a.matrix_world.to_3x3() @ hb.matrix.to_3x3()) @ fwd0).normalized()
                to_cam = (cp - head).normalized(); c_ = fwd.dot(to_cam)
                bow = math.degrees(math.asin(max(-1, min(1, to_cam.z))) - math.asin(max(-1, min(1, fwd.z))))   # face pitched below the lens
                if c_ < 0.3 or bow > 40:
                    why = f'bowed {bow:.0f} deg below' if bow > 40 else f'turned {math.degrees(math.acos(max(-1, min(1, c_)))):.0f} deg from'
                    # his own close-up (cu_<line>_<name>): the shot exists for this face, so it is an error outright
                    (err if own else warn).append(f'frame {f}: {a.name} face {why} a close lens ({cam.name})')
                    seen -= 1; continue
            v = head - cp; hit, loc, nrm, idx, ob, _ = sc.ray_cast(dg, cp, v.normalized(), distance=v.length - 0.15)
            if hit and ob not in char_objs and ob.get('debris'):   # a gag's dust/flour cloud over the face is the joke, for a moment
                warn.append(f'frame {f}: {a.name} face behind flying debris "{ob.name}" ({cam.name})')
            elif hit and ob not in char_objs: warn.append(f'frame {f}: {a.name} face hidden behind "{ob.name}" ({cam.name})'); seen -= 1
            elif hit and ob is not a and ob.parent is not a:   # the other character stands between the lens and this face
                if own: err.append(f'frame {f}: {a.name} face behind the other character in his own shot ({cam.name})')
                seen -= 1
            elif hit and ob.parent is a and any(k in (ob.parent_bone or '').lower() for k in ('hand', 'lowerarm', 'upperarm')):
                (err if own else warn).append(f'frame {f}: {a.name}\'s own {ob.parent_bone} covers the face ({cam.name})'); seen -= 1   # a gesture clip's hand in front of the face
            else:
                # the centre ray is clear: the eyes and the mouth must be too. One ray at the head centre passed Brutus'
                # squat with both forearms across his mouth and chin (P003 street scene); 2 of the 3 blocked = covered
                import blocky
                L_ = blocky.SPEC.get(a.name.split('.')[0], {}).get('head', 0.3) * blocky.K
                up = (a.matrix_world.to_3x3() @ (hb.tail - hb.head)).normalized()
                fw = ((a.matrix_world.to_3x3() @ hb.matrix.to_3x3()) @ (hb.bone.matrix_local.to_3x3().inverted() @ Vector((0, -1, 0)))).normalized()
                rt = fw.cross(up).normalized(); blk = {}
                for k_, q in (('eye', head + up * 0.1 * L_ + rt * 0.22 * L_), ('eye2', head + up * 0.1 * L_ - rt * 0.22 * L_), ('mouth', head - up * 0.28 * L_)):
                    vq = q - cp; h2, _, _, _, o2, _ = sc.ray_cast(dg, cp, vq.normalized(), distance=max(0.01, vq.length - 0.1))
                    if h2 and not o2.get('debris') and (o2 not in char_objs or (o2 is not a and o2.parent is not a)
                            or (o2.parent is a and any(k in (o2.parent_bone or '').lower() for k in ('hand', 'lowerarm', 'upperarm')))):
                        blk[k_] = o2.parent_bone if o2.parent is a else o2.name
                # the mouth carries the line (lip sync): hidden in his own shot it is an error even with the eyes showing
                if ('eye' in blk and 'eye2' in blk) or ('mouth' in blk and (own or len(blk) >= 2)):
                    part = 'eyes' if 'mouth' not in blk else 'mouth' if len(blk) == 1 else 'eyes and mouth'
                    (err if own else warn).append(f'frame {f}: {a.name} face: {part} covered by {next(iter(blk.values()))} ({cam.name})'); seen -= 1
        # a body right in front of the lens: sample the frame, flag a shot where one character covers most of it up close
        if not cam.name.startswith(('ins_', 'gift_')):   # word-timed object inserts (obj_) too: a body must not cover them
            from bpy_extras.object_utils import world_to_camera_view as _w2c
            fr_ = cam.data.view_frame(scene=sc); M = cam.matrix_world; near = {}
            for i in range(5):
                for j in range(5):
                    u, w = (i + 0.5) / 5, (j + 0.5) / 5
                    p_ = fr_[2].lerp(fr_[1], u).lerp(fr_[3].lerp(fr_[0], u), w)   # corner order: TR, BR, BL, TL
                    dv = (M @ p_ - cp).normalized(); hit, loc, _, _, ob, _ = sc.ray_cast(dg, cp, dv, distance=1.2)
                    if hit and ob in char_objs:
                        who_ = ob if ob in arms else ob.parent; near[who_.name] = near.get(who_.name, 0) + 1
            for nm, k in near.items():
                if k >= 15: err.append(f'frame {f}: {nm} fills the frame from less than 1.2 m ({k}/25 samples, {cam.name})')
        in_whip = any(w - 4 <= f <= w + 3 for w in whips)   # mid whip pan the lens swings off the subject on purpose
        if seen == 0 and in_whip: warn.append(f'frame {f}: no face mid whip pan ({cam.name})')
        elif seen == 0 and not cam.name.startswith(('ins_', 'gift_', 'obj_')): err.append(f'frame {f}: no unobstructed face in frame ({cam.name})')   # inserts show props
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
