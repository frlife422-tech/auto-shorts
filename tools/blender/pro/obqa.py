"""Grip gate of the hand objects: every object in the hand of three bodies (small, average, huge), left and right.
python3 obqa.py [object ...]   a finger inside the object, the object inside palm, wrist or sleeve, or a loose hold (fewer than two fingers + thumb touching), fails.
NEED = digits that must touch (fingers within 2.5 mm, thumb within 5.5 mm, x hand scale) per kind of grip."""
import sys, os, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, cast, hands, objects, figure_rig as rig
BODIES = ('bix', 'r04', 'brutus'); NEED = {'post': (2, 1), 'plate': (2, 1), 'handle': (2, 0), 'ball': (2, 1), 'pinch': (1, 1), 'tray': (0, 0), 'under': (0, 0)}


def arm_hits(a, sd, o, slack=.004):
    """Parts of the holding arm (palm, wrist, cuff, forearm) that the object goes through: [(part, mm)]."""
    from city import folk
    return [(p.split('_', 2)[-1], mm) for mm, p, *_ in folk.crossings(a, [o], slack) if 'fingers' not in p and p.endswith(('hand', 'wrist', 'cuff', 'forearm', 'lowerarm', 'sleeve', 'watch', 'band'))]


def run(N, bodies=BODIES, sides='rl'):
    fail = {}
    for k in bodies:
        a = cast.build(k, 'q_' + k); rig.up(); tol = 2.5 * a['ha'] / .19
        for n in N:
            if objects.OB[n]['grip'] is None: continue
            for sd in sides:
                o = objects.give(a, sd, n); rig.up(); hands.pose(a, sd, hands.unpack(o['shape'])); bad, gap = hands.check(a, sd, o); f, t = NEED[objects.OB[n]['grip']]; loose = sum(g <= tol for g in gap[:4]) < f or t and gap[4] > 2.2 * tol
                from city import folk; folk._T.clear(); hit = arm_hits(a, sd, o); bad = bad + hit
                if bad or loose: fail.setdefault(n, []).append((k, sd, bad, gap))
                bpy.data.objects.remove(o)
    return fail


def two(N, bodies=BODIES):
    """Objects for two hands, held in front of the chest: palms on the sides of a box, fists round a bar. The gate of acts.py measures arms, body and digits; both hands must touch."""
    import acts, chars, math
    from mathutils import Matrix, Vector
    clips = chars.load_clips(); fail = {}
    for k in bodies:
        a = cast.build(k, 'q_' + k); [bpy.data.objects.remove(c) for c in list(a.children) if c.get('held')]; b = rig.prepare(a); rig.up(); H = a['ha']; s = max(1.0, H / .19); sh = a.data.bones['upperarm_l'].head_local
        for n in N:
            if n == 'barbell' and k != 'brutus': continue                            # the bar is his; the others only fail to lift it
            q = objects.OB[n]; bar = q.get('bar'); z_ = s * (1.6 if bar and n != 'barbell' and H > .24 else 1.0); o = objects.make(n, None, z_); o['loose'] = 1; sc = q['big'] * z_; V = [v.co for v in o.data.vertices]; dy = max(v.y for v in V); bot = min(v.z for v in V); hw, z = [t * sc for t in q['two']]
            if bar: at = Vector((0, b.f - dy - max(1.05 * H, (.6 if H > .24 else .42) * b.AL), sh.z - b.AL * .30)); x = min(bar[0] * sc * .72, max(sh.x * .60, .66 * H)) if n != 'barbell' else min(bar[0] * sc * .8, sh.x * 1.05)
            else: zb = sh.z - b.AL * .42; yc, wx, wy, ph, el = acts.carry(a, b, hw, dy, zb); at = Vector((0, yc, zb - bot)); print('   carry', round(yc, 2), round(wx, 2), round(wy, 2), ph, [round(v, 2) for v in el], 'belly', round(b.f, 2), round(b.TW / 2, 2), 'arm', round(b.AL, 2), 'box', round(hw, 2), round(dy, 2))
            W = Matrix.Translation(at); a.matrix_world = Matrix(); o.matrix_world = W; rig.up(); L = {}; pole = {}
            for sd, sg in (('l', 1), ('r', -1)):
                if bar: L[sd] = acts.clasp(a, sd, o, W @ Vector((sg * x, 0, 0)), (-sg, .15, 0), (0, 0, -1), 'post', .10); pole[sd] = (.9 * sg, .5, 1)
                else: f = Vector((-math.sin(math.radians(ph)) * sg, -math.cos(math.radians(ph)), 0)); p = Vector((sg * wx, wy, zb)) + f * hands.GX * H; L[sd] = acts.clasp(a, sd, o, p, Vector((0, 0, 1)).cross(f) * sg, (0, 0, 1), 'plate'); pole[sd] = (el[0] * sg, el[1], el[2])
            still = W; W = lambda f: a.matrix_world @ (lambda F: Matrix.Translation(F.translation) @ Matrix.Rotation(F.to_euler().z, 4, 'Z'))(rig.frame(a, 'spine_02') @ Matrix.Translation(still.translation))          # it turns with the trunk
            S = acts.Scene(clips, 0, 2); S.actor(a, base='Idle_Loop', path=lambda f: (0, 0, 0), left=[(0, ('at', W, L['l'][0], 0, 0, 0, pole['l']))], right=[(0, ('at', W, L['r'][0], 0, 0, 0, pole['r']))], fingers_l=[(0, L['l'][1])], fingers_r=[(0, L['r'][1])], touch=[('l', o.name), ('r', o.name)]); S.prop(o, (0, W)); S.bake(); print('==', n, k); bad = S.gate(1)
            for sd in 'lr':
                hit, gap = hands.check(a, sd, o, hands.unpack(S.A[0].shape[sd, 1])); touch = sum(g <= 3 * H / .19 for g in gap[:4]); bad = {**bad, **({(sd, 'digits', str(hit)): 9} if hit else {}), **({(sd, 'loose', str(gap)): 9} if touch < 2 else {})}
            if bad: fail.setdefault(n, []).append((k, list(bad)))
            bpy.data.objects.remove(o)
    return fail


if __name__ == '__main__':
    if sys.argv[1:2] == ['two']:
        bpy.ops.wm.read_factory_settings(use_empty=True); N = sys.argv[2:] or [k for k, q in objects.OB.items() if q['grip'] is None]; F = two(N)
        for n, L in F.items(): print(n); [print('   ', *q) for q in L]
        print(f'TWO {"PASS" if not F else "FAIL"}: {len(N) - len(F)}/{len(N)}'); sys.exit()
    bpy.ops.wm.read_factory_settings(use_empty=True); t = time.time(); N = sys.argv[1:] or list(objects.OB); F = run(N)
    for n, L in F.items(): print(f'{n} ({objects.OB[n]["grip"]})'); [print('   ', *q) for q in L]
    print(f'OBQA {"PASS" if not F else "FAIL"}: {len(N) - len(F)}/{len(N)} objects held firmly by {", ".join(BODIES)} in both hands ({time.time() - t:.0f} s)')
