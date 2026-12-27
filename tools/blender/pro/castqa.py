"""Motion check of the cast: python3 castqa.py <keys|all> [tic|walk|both] [frames]. Prints one line per actor and act, FAIL when
the soles leave or enter the floor (> 12 mm; tics may hop 40 mm but must land), a forearm or hand goes into the trunk (> 20 mm) or soft cloth goes into a leg (> 20 mm)."""
import sys, os
import bpy, numpy as np
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import chars, cast, figure_rig as rig, blocky


def inside(P, o, M):
    """Depth (m) of the deepest point of P (world) inside o's box; 0 if none."""
    B = np.array(o.bound_box); lo, hi = B.min(0), B.max(0); Mi = np.array(M.inverted()); q = P @ Mi[:3, :3].T + Mi[:3, 3]; return max(0.0, float(np.minimum(q - lo, hi - q).min(1).max()))


def grid(o, n=5):
    B = np.array(o.bound_box); lo, hi = B.min(0), B.max(0); g = np.linspace(.12, .88, n); G = np.stack(np.meshgrid(g, g, g), -1).reshape(-1, 3); G = G[((G - .5) ** 2).sum(1) < .25] if 'elbow' in o.name else G; return G * (hi - lo) + lo          # the elbow is a ball, not a cube


def check(key, act, n, clips, step=3):
    a = cast.build(key); L = cast.CAST[key]; tic = L.get('tic') if act == 'tic' else None; base = L.get('clip', 'Walk_Loop') if act == 'walk' else 'Idle_Loop'; rig.perform(a, clips, 1, n, base=base, tic=tic); sc = bpy.context.scene
    bl = [o for o in a.children if o.type == 'MESH' and o.parent_type == 'BONE' and not o.get('prop') and not o.get('held')]; by = lambda *b: [o for o in bl if o.parent_bone in b]; arms = [o for o in by('lowerarm_l', 'lowerarm_r', 'hand_l', 'hand_r')]; trunk = [o for o in by('spine_02') if o.name.split('.')[0] in (f'{key}_torso', f'{key}_torso_belly')]; legs = [o for o in by('thigh_l', 'thigh_r', 'calf_l', 'calf_r') if any(k in o.name for k in ('thigh', 'calf'))]; soles = by('foot_l', 'foot_r', 'ball_l', 'ball_r'); flaps = [o for o in a.children if o.get('flap') and any(c['obj'] == o.name and c['kind'] in ('front', 'back') for c in a['chains'])]; G = {o.name: grid(o) for o in arms}; r = dict(lo=9, hi=-9, arm=(0, ''), cloth=(0, ''))
    for f in range(1, n + 1, step):
        sc.frame_set(f); M = {o.name: o.matrix_world for o in bl}; z = min((M[o.name] @ Vector(c)).z for o in soles for c in o.bound_box); r['lo'] = min(r['lo'], z); r['hi'] = max(r['hi'], z)
        for o in arms:
            m = np.array(M[o.name]); P = G[o.name] @ m[:3, :3].T + m[:3, 3]
            for t in trunk: d = inside(P, t, M[t.name]); r['arm'] = max(r['arm'], (round(d, 3), f'{o.name}@{f}'))
        dg = bpy.context.evaluated_depsgraph_get()
        for o in flaps:
            e = o.evaluated_get(dg); me = e.to_mesh(); P = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', P); m = np.array(o.matrix_world); P = P.reshape(-1, 3) @ m[:3, :3].T + m[:3, 3]; e.to_mesh_clear()
            for t in legs: d = inside(P, t, M[t.name]); r['cloth'] = max(r['cloth'], (round(d, 3), f'{o.name}/{t.name}@{f}'))
    run = act == 'walk' and 'Jog' in base; bad = [w for w, c in (('floor', r['lo'] < (-.020 if run else -.012) or r['lo'] > .004 or (r['hi'] > (.04 if act == 'tic' else .012) and not run)), ('arm', r['arm'][0] > .02), ('cloth', r['cloth'][0] > .02)) if c]
    print(f"{key:11s}{act:5s} sole {r['lo']*1000:+.0f}..{r['hi']*1000:+.0f} mm  arm {r['arm'][0]*1000:.0f} mm {r['arm'][1] if 'arm' in bad else ''}  cloth {r['cloth'][0]*1000:.0f} mm {r['cloth'][1] if 'cloth' in bad else ''}  {'FAIL ' + ','.join(bad) if bad else 'ok'}", flush=True)
    for o in list(a.children) + [a]: bpy.data.objects.remove(o, do_unlink=True)
    return bad


def seat_check(key, clips, seat=0.45, depth=0.45):
    """Seated on a 45 cm chair: back touches the backrest, bottom touches the seat, soles never below the floor, cloth not through the seat."""
    a = cast.build(key); hand = tuple(x if isinstance(x, str) else x[0] for x in cast.CAST[key].get('acc', [])); rig.sit_still(a, clips, (0, 0), 0, seat, depth); W = lambda o: [o.matrix_world @ Vector(c) for c in o.bound_box]; name = lambda o: o.name.split('.')[0]; body = [o for o in a.children if o.type == 'MESH' and not o.get('held') and not o.get('flap') and o.parent_type == 'BONE']
    # a V-shaped back meets the top rail with the shoulder blades, a little higher
    back = max(p.y for o in body if o.parent_bone in ('spine_02', 'pelvis') for v in o.data.vertices for p in (o.matrix_world @ v.co,) if p.z < seat + (.70 if 'verde' in key else .55)); low = min(p.z for o in body if o.parent_bone in ('spine_02', 'pelvis') for p in W(o)); thigh = min(p.z for o in body if o.parent_bone.startswith('thigh') for p in W(o)); sole = min(p.z for o in body if o.parent_bone.startswith(('foot', 'ball')) for p in W(o)); bad = []
    if not (-.012 < min(low, thigh) - seat < .02 and abs(low - thigh) < .05): bad.append('seat')
    if sole < -.012: bad.append('floor')
    R_ = [bpy.data.objects[n] for n in a.get('rest', '').split(',') if n]; st = next((o for o in R_ if 'footrest' in o.name), None); cu = next((o for o in R_ if 'cushion' in o.name), None); e = cu.dimensions.y if cu else 0.0; back += e; h = max((st.matrix_world @ v.co).z for v in st.data.vertices) if st else 0.0
    if not -.025 < back < .016: bad.append('back')
    if abs(sole - h) > .012: bad.append('feet')
    if st:                                                                         # the stool stands in front of the chair and on the floor, all of it
        V = [st.matrix_world @ v.co for v in st.data.vertices]
        if max(p.y for p in V) > -depth + .06 or min(p.z for p in V) < -.002: bad.append('stool')
    print(f"{key:11s}sit   back {back*1000:+.0f}  seat {(min(low, thigh)-seat)*1000:+.0f}  soles {sole*1000:+.0f} mm {f'on a {h*100:.0f} cm stool' if st else ''}{f', {e*100:.0f} cm cushion' if cu else ''} {'FAIL ' + ','.join(bad) if bad else 'ok'}", flush=True)
    for o in list(a.children) + [a] + R_: bpy.data.objects.remove(o, do_unlink=True)
    return bad


if __name__ == '__main__':
    K = list(cast.CAST) if sys.argv[1] == 'all' else sys.argv[1].split(','); A = sys.argv[2] if len(sys.argv) > 2 else 'both'; n = int(sys.argv[3]) if len(sys.argv) > 3 else 60; bpy.ops.wm.read_factory_settings(use_empty=True); clips = chars.load_clips(); bad = 0
    for k in K:
        if A == 'sit': bad += bool(seat_check(k, clips)); continue
        for a in (('tic', 'walk') if A == 'both' else (A,)): bad += bool(check(k, a, n, clips))
    print('FAILED' if bad else 'PASS', bad)
