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


if __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True); t = time.time(); N = sys.argv[1:] or list(objects.OB); F = run(N)
    for n, L in F.items(): print(f'{n} ({objects.OB[n]["grip"]})'); [print('   ', *q) for q in L]
    print(f'OBQA {"PASS" if not F else "FAIL"}: {len(N) - len(F)}/{len(N)} objects held firmly by {", ".join(BODIES)} in both hands ({time.time() - t:.0f} s)')
