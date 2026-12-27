"""Do the people fit the places? python3 -m city.scale <place.blend> <place>
Walks every actor (sizes.json) from the pavement to every standing SNAP on the clearance map with the doors open, under everything
that hangs lower than the hair, first front on (arms down), then turned sideways. Then seats, tables and counters against every body."""
import sys, os, json
import bpy, numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from city.rooms import PLACES, local
from city import clearance as C
from city.inside import set_joint
MARGIN = 0.08                                       # free air above the hair (a walk bounces 4 cm)
BOX = {'tony': [(0.0, (0, 14, -1, 13))], 'gym': [(0.0, (0, 10, -1, 18))], 'mart': [(0.0, (0, 15, -1, 20))], 'home': [(0.0, (0, 6, -2.0, 13)), (7.30, (0, 12, 0, 13))],
       'barber': [(0.0, (0, 9, -1, 13))], 'bank': [(0.0, (0, 14, -2, 13))], 'laundry': [(0.0, (6, 12, -1, 13))], 'police': [(0.0, (0, 12, -1, 13))],
       'hospital': [(0.0, (0, 18, -1, 13))], 'school': [(0.0, (7, 20, -1, 14))], 'office': [(0.0, (0, 13.4, -1, 14))], 'granny': [(0.0, (0, 11, -1.2, 11))], 'stadium': [(0.0, (-17, 17, 27, 42.5))], 'arcade': [(0.0, (0, 13.4, -1.2, 13))]}
STAFF = {'teller': ('brutus', 'r15'), 'behind till': ('brutus', 'r15'), 'cashier': ('brutus',), 'teacher desk': ('brutus',)}      # spots behind a counter these wide bodies have no business in
SHUT = ('drawer', 'till', 'locker', 'ldoor', 'fridge', 'oven', 'mailbox', 'ward', 'rollup')      # only doors people walk through stand open


def sizes():
    D = json.load(open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'sizes.json')))
    import cast; D = {k: v for k, v in D.items() if os.environ.get('STARS') or k not in cast.STARS}          # guests are checked apart: STARS=1
    for v in D.values(): v['front'] = (v['tw'] + 2 * v['arm']) / 2 + .02; v['side'] = v['td'] / 2 + .05; k = v['leg'] + v['lw'] / 2; v['reach'] = 1.62 * k - v['lw'] / 2 - .012
    return D


def walk(n, D):
    """{actor: (reached front on, reached sideways, unreachable)} and the head room; seeds: the pavement, or the stairs door upstairs."""
    from scipy.ndimage import label
    O = PLACES[n][1]; out = {k: [set(), set(), set()] for k in D}; S = [o for o in bpy.data.collections['in_' + n].objects if o.name.startswith('SNAP') and o['snap'] in ('stand', 'door') and 'treadmill' not in o['note']]
    for z0, box in BOX[n]:
        pts = [(o, q.x, q.y) for o in S for q in [local(n, o.location)] if abs(q.z - z0) < .3 and box[0] < q.x < box[1] and box[2] < q.y < box[3]]
        for h in sorted({round(v['h'] + MARGIN + .049, 1) for v in D.values()}):
            x, y, F = C.field(O, box, z0, h); at = lambda a, b: (int(round((b - y[0]) / C.STEP)), int(round((a - x[0]) / C.STEP)))
            seed = [p for p in pts if ('entry outside' if z0 == 0 else 'stairs') in p[0]['note']] or pts[:1]
            for k, v in D.items():
                if round(v['h'] + MARGIN + .049, 1) != h: continue
                res = []
                for r in (v['front'], v['side']):
                    L, _ = label(F > r); near = lambda p: {int(L[j, i]) for j0, i0 in [at(p[1], p[2])] for j in range(max(0, j0 - 8), min(L.shape[0], j0 + 9)) for i in range(max(0, i0 - 8), min(L.shape[1], i0 + 9)) if L[j, i]}      # a body may stand up to 40 cm beside its mark
                    s0 = set().union(*[near(p) for p in seed]); res.append({p[0].name + ' ' + p[0]['note'] for p in pts if near(p) & s0})
                every = {p[0].name + ' ' + p[0]['note'] for p in pts}; out[k][0] |= res[0]; out[k][1] |= res[1] - res[0]; out[k][2] |= {q for q in every - res[0] - res[1] if not any(t in q and k in w for t, w in STAFF.items())}
    return out


def furniture(n, D):
    """Seat heights against legs (needs a foot rest?) and against the head above the seat."""
    r = []
    for o in bpy.data.collections['in_' + n].objects:
        if o.name.startswith('SNAP') and o['snap'] == 'sit': h = o.location.z - PLACES[n][1][2]; h -= 7.30 if h > 5 else 0; r.append((o['note'], round(h, 2), [k for k, v in D.items() if v['reach'] < h - .03]))
    return r


if __name__ == '__main__':
    f, n = sys.argv[1:3]; bpy.ops.wm.open_mainfile(filepath=f); D = sizes(); J = [o for o in bpy.data.collections['in_' + n].objects if 'joint' in o]
    for o in J:
        if o['joint'] == 'rot' and o['axis'] == 'z' and (o.dimensions.z > 1.9 or 'staff' in o.name) and not any(s in o.name.lower() for s in SHUT): o.hide_render = True; [setattr(c, 'hide_render', True) for c in o.children]
        if o['joint'] == 'slide' and o.name.endswith('_cell'): o.hide_render = True          # gate slid open
    W = walk(n, D); bad = 0
    miss = {}
    for k, (a, b, c) in W.items(): bad += len(c); [miss.setdefault(q, []).append(k) for q in c]
    a, b, c = W['brutus']; print('brutus front on %d, turned sideways %d, cannot reach %d' % (len(a), len(b), len(c))); [print('  UNREACHABLE', q, 'for', ', '.join(v)) for q, v in sorted(miss.items())]
    seen = {}
    for t, h, who in furniture(n, D): seen[(t, h)] = who
    for (t, h), who in seen.items(): print('  seat %-14s %.2f m, foot rest needed by %d of %d' % (t, h, len(who), len(D)), ','.join(who) if len(who) < 20 else '')
    print('scale', n, 'faults', bad)
