"""Interiors runner. python3 -m city.rooms build <place> <file.blend> [street.blend] | still <file.blend> <place> <mood> <view,view> <outdir> [height] [samples] | check <file.blend>"""
import sys, os, math, time, importlib, collections
import bpy
from mathutils import Matrix, Vector
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, HERE)
from city import kit, light

DAYOUT = float(os.environ.get('DAYOUT', 5.0))      # sun and sky for a day seen from inside
F0 = 0.12        # shop floor above the pavement datum
PLACES = {       # name: (module, corner of the building at the shop floor[, turn of the building in degrees])
    'tony': ('tony', (-12, 10, F0)), 'gym': ('gym', (-41, 10, F0)), 'mart': ('mart', (11, 10, F0)), 'home': ('home', (-53, 10, F0)),
    'barber': ('barber', (-31, 10, F0)), 'bank': ('bank', (39, 10, F0)), 'laundry': ('laundry', (-53, 10, F0)), 'police': ('police', (47, -10, F0), 180),
    'hospital': ('hospital', (-98, 10, F0)), 'school': ('school', (-47, -67, F0), 180), 'office': ('office', (67, 10, F0)), 'granny': ('granny', (-47, 61.7, 0.455), -90), 'bakery': ('bakery', (2, 10, F0)), 'arcade': ('arcade', (80.5, 10, F0)), 'cinema': ('cinema', (-72, -10, 0.16), 180), 'theatre': ('theatre', (-17, -62, 0.955), 180), 'mall': ('mall', (114, -10, 0.16), 180), 'funland': ('fair', (0, 0, 0)), 'stadium': ('stadium', (-113.5, 62.4, 0.215))}
HIT = {'laundry': 'home'}                                                          # places inside a building of another name


def place(n): return importlib.import_module('city.' + PLACES[n][0])


def yaw(n): return PLACES[n][2] if len(PLACES[n]) > 2 else 0


def frame(n):
    """Matrix from the coordinates of the place to the town."""
    return Matrix.Translation(Vector(PLACES[n][1])) @ Matrix.Rotation(math.radians(yaw(n)), 4, 'Z')


def world(n, p): return frame(n) @ Vector(p)


def local(n, p): return frame(n).inverted() @ Vector(p)


def raise_(n):
    """Builds the place in its own coordinates and turns it with its building."""
    col = 'in_' + n; place(n).build(PLACES[n][1])
    if not yaw(n): return
    M = frame(n) @ Matrix.Translation(-Vector(PLACES[n][1])); bpy.context.view_layer.update()
    for o in bpy.data.collections[col].objects:
        if o.parent: continue
        if 'joint' in o: o['rest'] = float(o['rest'] + yaw(n)); o['base'] = list(M @ Vector(o['base']))
        o.matrix_world = M @ o.matrix_world
    bpy.context.view_layer.update()


def cast(n):
    """Actors of the vertical still, posed before the set is built."""
    from city import people; import chars; from city.people import put_person
    m, o = place(n), PLACES[n][1]; clips = chars.load_clips(); kit.CURRENT[0] = 'people'
    for q in m.DUO:
        who, clip, fr, loc, rz, emo, lk = q[:7]; k = dict(q[7]) if len(q) > 7 else {}
        if 'seat' in k: k['seat'] = dict(k['seat'], z=k['seat']['z'] + o[2], floor=k['seat']['floor'] + o[2])
        put_person(who, k.pop('look', None), clip, fr, tuple(world(n, loc)), rz + yaw(n), emo, lk, clips=clips, **k)


def shell(n):
    """Only this place's own building, straight from the town plan."""
    from city import town, civic, buildings as B; X = B.building; hit = HIT.get(n, n)
    if hit in civic.ALL: civic.ALL[hit](); return
    if hit == 'stadium': return                                                  # open air: everything stands in its own module
    if hit in ('cinema', 'theatre', 'mall', 'funland'): from city import places; getattr(places, hit)(); return
    class Stop(Exception): pass
    def one(name, *a, **k):
        if name == hit: X(name, *a, **k); raise Stop
    B.building = one; town.B.building = one
    try: town.shops()
    except Stop: pass
    B.building = town.B.building = X


def camera(n, v):
    m, o = place(n), PLACES[n][1]; sc = bpy.context.scene; c = bpy.data.objects.get('citycam') or bpy.data.objects.new('citycam', bpy.data.cameras.new('citycam')); c.name not in sc.collection.objects and sc.collection.objects.link(c)
    p, t, l, asp = m.VIEWS[v][:4]; p, t = [world(n, q) for q in (p, t)]; c.data.sensor_fit = 'VERTICAL'; c.data.sensor_height = 24; c.data.lens = l; c.data.clip_start = 0.05; c.data.clip_end = 2000; c.location = p; c.rotation_euler = (t - p).to_track_quat('-Z', 'Y').to_euler(); sc.camera = c
    hide = m.VIEWS[v][4] if len(m.VIEWS[v]) > 4 else ()
    for q in bpy.data.objects:
        if q.users_collection and q.users_collection[0].name == 'people' and not q.get('person'): q.hide_render = 'duo' not in v
        if 'wall' in q: q.visible_camera = q['wall'] not in hide
    return asp


def lit(n, mood, street=False):
    """Light of a place for one mood: town, exposure and fill lamps together, the same for stills, shots and clips."""
    m = place(n); night = mood == 'night'
    if street: light.apply(mood, 0.6, 58, getattr(m, 'GLOW', 0.3)); return dim(n, 1.0)          # the front seen from the pavement: ordinary street light
    light.apply(mood, 0.6, 58, getattr(m, 'GLOW', 0.3), getattr(m, 'OUT', {}).get(mood, DAYOUT if mood == 'day' else 1.0))
    bpy.context.scene.view_settings.exposure += getattr(m, 'EXP', {}).get(mood, -1.45 if night else 0.0); dim(n, getattr(m, 'FILL', {}).get(mood, 0.75 if night else 1.0)); house(n, night)


def outdoors(n, k=2.8):
    """Only the room is loaded, yet the street is there: what the camera sees through doors and windows is the panorama of city.plate. The light in the room stays as it was."""
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'plates', f'{n}.exr')
    if not os.path.exists(p): return
    nt = bpy.context.scene.world.node_tree; N, L = nt.nodes, nt.links; out = next(x for x in N if x.type == 'OUTPUT_WORLD'); old = out.inputs[0].links[0].from_socket
    e = N.new('ShaderNodeTexEnvironment'); e.image = bpy.data.images.load(p, check_existing=True); b = N.new('ShaderNodeBackground'); L.new(e.outputs[0], b.inputs[0]); b.inputs[1].default_value = k; lp = N.new('ShaderNodeLightPath')
    s = N.new('ShaderNodeMath'); s.operation = 'MAXIMUM'; L.new(lp.outputs['Is Camera Ray'], s.inputs[0]); L.new(lp.outputs['Is Transmission Ray'], s.inputs[1]); m = N.new('ShaderNodeMixShader'); L.new(s.outputs[0], m.inputs[0]); L.new(old, m.inputs[1]); L.new(b.outputs[0], m.inputs[2]); L.new(m.outputs[0], out.inputs[0])


def dim(n, k):
    """Soft fill lights of a place at share k: at night the visible lamps, the TV and the windows do the work."""
    for o in bpy.data.collections['in_' + n].objects:
        if o.type == 'LIGHT' and o.data.type == 'AREA': o.data['full'] = o.data.get('full', o.data.energy); o.data.energy = o.data['full'] * k


def house(n, night):
    """Cinema and theatre: by 'night' the show runs - house lamps go down and whatever belongs to the show (beams) appears."""
    for o in bpy.data.collections['in_' + n].objects:
        if 'house' in o and o.type == 'LIGHT': o.data['full0'] = o.data.get('full0', o.data.get('full', o.data.energy)); o.data.energy = o.data['full0'] * (o['house'] if night else 1.0)
        if 'show' in o: o.hide_render = not night if o.type != 'LIGHT' else o.hide_render; o.type == 'LIGHT' and setattr(o.data, 'energy', o.data.get('full', o.data.energy) * (1.0 if night else o['show']))


def in_town():
    """In the full city: nothing from outside may cover the floor of an interior or stick into its rooms."""
    from . import town
    dg = bpy.context.evaluated_depsgraph_get(); cast_ = bpy.context.scene.ray_cast; bad = collections.Counter(); own = {o.name for n in PLACES for o in bpy.data.collections['in_' + n].objects}; vol = []
    for n, h in zip(town.HOLED, town.HOLES):
        O = Vector(PLACES[n][1])
        for i in range(40):
            for j in range(40):
                p = Vector((h[0] + 0.05 + (h[1] - h[0] - 0.1) * i / 39, h[2] + 0.05 + (h[3] - h[2] - 0.1) * j / 39, O.z + 0.3)); hit, l, _, _, o, _ = cast_(dg, p, Vector((0, 0, -1)), distance=1.6)          # the ground under walls, tiers and shop backs lies 16 cm lower: only what comes up to the floor covers it
                if (not hit or o.name not in own and o.name != HIT.get(n, n) and l.z > O.z - 0.05) and not (n == 'tony' and p.x > O.x + 11.8 and p.y > O.y + 10.3): bad[(n, 'FLOOR', o.name if hit else 'nothing')] += 1
        vol.append((n, Vector((h[0] + 0.1, h[2] + 0.1, O.z + 0.05)), Vector((h[1] - 0.1, h[3] - 0.1, O.z + 3.6))))
    for s in [o for o in bpy.data.objects if o.name.startswith('SNAP_') and '_door_' in o.name and o.get('note') == 'entry outside']:      # a wide actor walks straight up to every shop door
        Q = s.matrix_world.inverted(); av = abs(s.matrix_world.translation.y) < 30          # box in front of the door: 1.35 m to each side, 2.6 m deep (the marker looks inwards)
        for o in bpy.data.objects:
            if o.type != 'MESH' or o.name in own or not o.users_collection or o.users_collection[0].name not in ('street', 'plaza', 'trees', 'vehicles'): continue
            q = [o.matrix_world @ Vector(k) for k in o.bound_box]; hi, lo = [max(v[i] for v in q) for i in range(3)], [min(v[i] for v in q) for i in range(3)]
            if max(hi[0] - lo[0], hi[1] - lo[1]) >= 9 or (av and not (hi[1] > 6.9 or lo[1] < -6.9)): continue
            u = [Q @ v for v in q]; a, c = [min(v[i] for v in u) for i in range(3)], [max(v[i] for v in u) for i in range(3)]
            if a[0] < 1.35 and c[0] > -1.35 and a[1] < 2.6 and c[1] > -0.3 and a[2] < 2.3 and c[2] > 0.1: bad[(s.name, 'DOOR BLOCKED', o.name)] += 1
    O = Vector(PLACES['home'][1]); vol.append(('flat', O + Vector((0.4, 0.4, 7.35)), O + Vector((11.6, 9.1, 10.3))))
    for o in bpy.context.scene.objects:
        if o.type != 'MESH' or o.name in own or not len(o.data.vertices): continue
        import numpy as np
        B_ = np.array([o.matrix_world @ Vector(c) for c in o.bound_box]); lo, hi = B_.min(0), B_.max(0)
        for n, a, c in vol:
            if o.name != ('home' if n == 'flat' else HIT.get(n, n)) and (lo < np.array(c)).all() and (hi > np.array(a)).all():
                V = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get('co', V); M = np.array(o.matrix_world); V = V.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]; q = ((V > np.array(a)) & (V < np.array(c))).all(1)
                if q.any(): bad[(n, 'INTRUDER', o.name, tuple(np.round(V[q].mean(0) - np.array(PLACES['home' if n == 'flat' else n][1]), 1).tolist()))] = int(q.sum())
    return bad


def coplanar(n, tol=0.00002, least=0.0006):
    """Faces that lie in one plane, look the same way and overlap: they fight each other and render as black patches."""
    import numpy as np
    from collections import defaultdict
    G = defaultdict(list); O = np.array(PLACES[n][1])
    for o in bpy.data.collections['in_' + n].objects:
        if o.type != 'MESH' or o.name.startswith(n + '_pic'): continue
        M = np.array(o.matrix_world); V = np.array([v.co[:] for v in o.data.vertices]).reshape(-1, 3) @ M[:3, :3].T + M[:3, 3] - O
        for p in o.data.polygons:
            if p.area < least: continue
            w = V[list(p.vertices)]; k = M[:3, :3] @ np.array(p.normal); k /= max(1e-9, np.linalg.norm(k)); d = float(k @ w.mean(0)); q = tuple(np.round(k, 3) + 0.0)
            G[(q, round(d / 0.004))].append((d, w, o.name, p.index, k)); G[(q, round(d / 0.004) + 1)].append((d, w, o.name, -1 - p.index, k))
    out = defaultdict(lambda: [0.0, None])

    def clip(A, B):
        for i in range(len(B)):
            a, b = B[i - 1], B[i]; e = b - a; s_ = lambda p: e[0] * (p[1] - a[1]) - e[1] * (p[0] - a[0]); R = []
            for j in range(len(A)):
                p, q = A[j - 1], A[j]; u, v = s_(p), s_(q)
                if (u >= 0) != (v >= 0): R.append(p + (q - p) * (u / (u - v)))
                if v >= 0: R.append(q)
            A = R
            if len(A) < 3: return 0.0, None
        A = np.array(A); x, y = A[:, 0], A[:, 1]; return 0.5 * abs(float(np.dot(x, np.roll(y, 1)) - np.dot(y, np.roll(x, 1)))), A.mean(0)
    dg = bpy.context.evaluated_depsgraph_get(); cast_ = bpy.context.scene.ray_cast

    def open_(c, k, t, u):                                                      # can anything look at this spot? true when some direction is free for 35 cm
        p = Vector(c + O + k * 0.003); return any(not cast_(dg, p, Vector(k + a * t + b * u).normalized(), distance=0.35)[0] for a, b in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1), (2.5, 0), (-2.5, 0), (0, 2.5), (0, -2.5)))
    seen = set()
    for L in G.values():
        if len(L) < 2: continue
        k = L[0][4]; t = np.cross(k, (0, 0, 1) if abs(k[2]) < 0.9 else (1, 0, 0)); t /= np.linalg.norm(t); u = np.cross(k, t); P = [np.c_[w @ t, w @ u] for _, w, *_ in L]; lo = np.array([p.min(0) for p in P]); hi = np.array([p.max(0) for p in P]); D = np.array([q[0] for q in L]); order = np.argsort(lo[:, 0])
        for ii, i in enumerate(order):
            for j in order[ii + 1:]:
                if lo[j, 0] > hi[i, 0] - 0.003: break
                if abs(D[i] - D[j]) > tol or lo[j, 1] > hi[i, 1] - 0.003 or lo[i, 1] > hi[j, 1] - 0.003: continue
                key = tuple(sorted(((L[i][2], L[i][3] if L[i][3] >= 0 else -1 - L[i][3]), (L[j][2], L[j][3] if L[j][3] >= 0 else -1 - L[j][3]))))
                if key in seen: continue
                seen.add(key); A, B = P[i], P[j]; ar = lambda Q: np.dot(Q[:, 0], np.roll(Q[:, 1], -1)) - np.dot(Q[:, 1], np.roll(Q[:, 0], -1)); A = A if ar(A) > 0 else A[::-1]; B = B if ar(B) > 0 else B[::-1]; s_, m = clip(list(A), B)
                if s_ > least and open_(c := k * D[i] + t * m[0] + u * m[1], k, t, u): c = tuple(np.round(c, 2).tolist()); e = out[(L[i][2], L[j][2], tuple(np.round(k, 1).tolist()), round(float(D[i]), 2))]; e[0] += s_; e[1] = c
    return sorted(((round(a * 1e4), n1, n2, k, d, c) for (n1, n2, k, d), (a, c) in out.items()), reverse=True)


def check(n, verbose=True):
    """Every joint swung through its range, movable things against the rest, resting height, room for an actor at every SNAP. Returns the list of faults."""
    import numpy as np
    from mathutils.bvhtree import BVHTree
    from city.inside import set_joint
    bpy.context.view_layer.update(); C = [o for o in bpy.data.collections['in_' + n].objects if o.type == 'MESH' and o.data.polygons and 'show' not in o]; J = [o for o in C if 'joint' in o]; bad = []; T = {}
    if n == 'funland': C += [o for c in ('places', 'ground') for o in bpy.data.collections[c].objects if o.type == 'MESH' and o.data.polygons and not o.name.startswith(('cabgate', 'horse', 'puck'))]          # open-air place: its stalls and rides belong to the town

    def tree(o, k=1.0, skip=None):
        ev = o.evaluated_get(bpy.context.evaluated_depsgraph_get()) if any(q.type == 'ARMATURE' for q in o.modifiers) else o; me = ev.data; V = np.empty(len(me.vertices) * 3)          # posed fingers and cloth, not their rest shape
        me.vertices.foreach_get('co', V); V = V.reshape(-1, 3); c = (V.min(0) + V.max(0)) / 2; e = (V.max(0) - V.min(0)) / 2; q = c + (V - c) * np.maximum(0.2, 1 - (1 - k) / np.maximum(e, 1e-3)) if k < 1 else V; M = np.array(o.matrix_world); W = q @ M[:3, :3].T + M[:3, 3]
        F = [tuple(p.vertices) for p in me.polygons]
        if skip is not None: F = [f for f in F if not skip(V[list(f)].mean(0))]
        return (BVHTree.FromPolygons([tuple(v) for v in W], F) if F else None), W.min(0), W.max(0)
    for o in C: T[o.name] = tree(o)
    near = lambda a, b: all(a[1][i] < b[2][i] and b[1][i] < a[2][i] for i in range(3)); kids = lambda o: {o.name} | {c.name for c in o.children}
    SK = 0.988                                                                  # moving parts are taken 12 mm smaller on every side
    for o in J:
        ax, op, lim = o['axis'], o['open'], o['lim']; far = (lambda c: math.hypot(c[0], c[1]) < 0.09) if o['joint'] == 'rot' and ax == 'z' else (lambda c: math.hypot(c[1], c[2]) < 0.09) if o['joint'] == 'rot' else None; hits = {}
        for f in (0.0, 0.12, 0.3, 0.5, 0.75, 1.0):
            if f < o.get('from', 0): continue                                  # jammed by design (an overflowing mailbox)
            set_joint(o, lim * f); bpy.context.view_layer.update(); t = tree(o, SK, far)
            if not t[0]: continue
            for q in C:
                if q.name in kids(o) or q is o or '_foam' in q.name or not near(t, T[q.name]) or (o['joint'] == 'slide' and '_till' in q.name): continue        # a drawer lives inside its till
                h = t[0].overlap(T[q.name][0])
                if len(h) > 0: hits.setdefault(q.name, []).append((f, len(h)))
        set_joint(o, op); bpy.context.view_layer.update(); hits and bad.append(('JOINT', o.name, hits))
    mv = [o for o in C if o.get('movable') and o.name in bpy.data.collections['in_' + n].objects]
    for o in mv:
        t = tree(o, 0.99)
        for q in C:
            if q is o or q.parent is o or not near(t, T[q.name]) or T[q.name][2][2] - T[q.name][1][2] < 0.03: continue            # rugs give way
            if (o.get('nest') and q.get('nest')) or (o.get('held') and q.name.startswith('cart')) or q.name.startswith(n + '_cush'): continue
            h = t[0].overlap(T[q.name][0])
            if h and not (q.get('movable') and q.name < o.name): bad.append(('OVERLAP', o.name, q.name, len(h), tuple(round(v - w, 2) for v, w in zip((T[o.name][1] + T[o.name][2]) / 2, PLACES[n][1]))))
        z = T[o.name][1][2]; c = (T[o.name][1] + T[o.name][2]) / 2; g = min([abs(r[0].z - z) for q in C if q is not o for x, y in ((c[0], c[1]), *[(c[0] + sx * (T[o.name][2][0] - c[0]) * 0.85, c[1] + sy * (T[o.name][2][1] - c[1]) * 0.85) for sx in (-1, 1) for sy in (-1, 1)]) for r in [T[q.name][0].ray_cast(Vector((x, y, z + 0.03)), Vector((0, 0, -1)), 0.4)] if r[0]] or [9])
        if g > 0.015 and 'rackbar' not in o.name and not o.get('held'): bad.append(('FLOAT', o.name, round(g, 3)))
    for s in [o for o in bpy.data.collections['in_' + n].objects if o.name.startswith('SNAP')]:
        p = s.matrix_world.translation; k = s['snap']; loc = tuple(round(a, 2) for a in local(n, p))
        if k in ('stand', 'door'):
            m = 9; w = ''
            for q in C:
                if any(p[i] + 0.6 < T[q.name][1][i] or p[i] - 0.6 > T[q.name][2][i] for i in (0, 1)): continue
                for z in (0.5, 0.75, 1.1, 1.5, 2.0):
                    r = T[q.name][0].find_nearest(Vector((p.x, p.y, p.z + z)), 0.6)
                    if r[0] and r[3] < m: m, w = r[3], q.name
            if m < 0.36 and 'stepstool' not in s['note']: bad.append(('TIGHT', s.name, s['note'], loc, round(m, 2), w))
        elif k == 'sit':
            r = [h[0].z for q in C if (q.get('joint') is None or '_chair_' in q.name) for dx, dy in ((0, 0), (0.16, 0), (-0.16, 0), (0, 0.16), (0, -0.16)) for h in [T[q.name][0].ray_cast(Vector((p.x + dx, p.y + dy, p.z + 0.12)), Vector((0, 0, -1)), 1.5)] if h[0]]
            if not r or abs(max(r) - p.z) > 0.05: bad.append(('SEAT', s.name, s['note'], loc, round(max(r) - p.z, 3) if r else 'nothing below'))
    A = {}                                                                      # actors against furniture and each other; seated thighs and backs may press 4 cm into the cushion
    for o in bpy.data.objects:
        if o.type == 'MESH' and o.parent and o.parent.get('person') and o.data.polygons: A.setdefault(o.parent.name, []).append((o, tree(o, 0.96)))
    for a, L in A.items():
        hits = {}; low = min(t[1][2] for _, t in L)
        for o, t in L:
            for q in C:
                if near(t, T[q.name]) and T[q.name][2][2] - T[q.name][1][2] > 0.03 and (h := t[0].overlap(T[q.name][0])): hits[q.name] = hits.get(q.name, 0) + len(h)
            for b, M in A.items():
                if b > a: [hits.__setitem__(b, hits.get(b, 0) + len(h)) for p, u in M if near(t, u) and (h := t[0].overlap(u[0]))]
        hits and bad.append(('ACTOR', a, hits)); print('  actor', a, 'lowest point', round(low - PLACES[n][1][2], 3))
    for v, q in place(n).VIEWS.items():                                         # preset cameras: nothing within 25 cm, and most of the frame looks further than 90 cm
        p, t = [world(n, q[i]) for i in (0, 1)]; R = (t - p).to_track_quat('-Z', 'Y'); hh = 12 / q[2]; D = []; hide = q[4] if len(q) > 4 else ()
        dg = bpy.context.evaluated_depsgraph_get()
        for i in range(-4, 5):
            for j in range(-4, 5):
                d = R @ Vector((i / 4 * hh * q[3], j / 4 * hh, -1)); r = bpy.context.scene.ray_cast(dg, p, d.normalized(), distance=30); D.append((r[1] - p).length if r[0] and r[4].get('wall') not in hide and (v == 'duo' or not (r[4].parent and r[4].parent.get('person'))) else 30)   # the pair on its marks is only in the picture of the pair
        if min(D) < 0.25 or sum(x < 0.9 for x in D) > 16: bad.append(('CAMERA', v, 'nearest', round(min(D), 2), 'share under 0.9 m', round(sum(x < 0.9 for x in D) / 81, 2)))
    if verbose:
        for b in bad: print('  FAULT', *b)
    print('check', n, 'joints', len(J), 'movable', len(mv), 'faults', len(bad)); return bad


def quality(sc, spp):
    sc.render.engine = 'CYCLES'; c = sc.cycles; c.samples = spp; c.use_denoising = True; c.max_bounces = 8; c.diffuse_bounces = 4; c.glossy_bounces = 3; c.transparent_max_bounces = 16; c.caustics_reflective = c.caustics_refractive = False; c.sample_clamp_indirect = 5; c.use_adaptive_sampling = True; c.adaptive_threshold = 0.03
    if os.environ.get('THREADS'): sc.render.threads_mode = 'FIXED'; sc.render.threads = int(os.environ['THREADS'])


def main():
    A = sys.argv[1:]; t = time.time()
    if A[0] == 'town':
        bpy.ops.wm.open_mainfile(filepath=A[1]); R = in_town(); [print('  FAULT', *k, v) for k, v in R.items()]; print('town faults', len(R)); return
    if A[0] == 'planes':
        bpy.ops.wm.open_mainfile(filepath=A[1]); R = coplanar(A[2]); print('planes', A[2], len(R)); [print('  cm2', *r) for r in R[:int(A[3]) if len(A) > 3 else 60]]; print('%.0f s' % (time.time() - t)); return
    if A[0] == 'check': bpy.ops.wm.open_mainfile(filepath=A[1]); check(A[2]); print('%.0f s' % (time.time() - t)); return
    if A[0] == 'build':
        bpy.ops.wm.read_factory_settings(use_empty=True); cast(A[1]); shell(A[1]); raise_(A[1]); C = [o for o in bpy.data.objects if o.name in bpy.context.scene.objects and o.type == 'MESH']; print(A[1], 'objects', len(C), 'faces', sum(len(o.data.polygons) for o in C), 'joints', sum('joint' in o for o in C), 'snaps', sum('snap' in o for o in bpy.data.objects), round(time.time() - t), 's'); bpy.ops.wm.save_as_mainfile(filepath=A[2]); return
    bpy.ops.wm.open_mainfile(filepath=A[1]); sc = bpy.context.scene; kit.COL.update({c.name: c for c in bpy.data.collections}); n, mood, views, out = A[2], A[3], A[4].split(','), A[5]; H = int(A[6]) if len(A) > 6 else 480; spp = int(A[7]) if len(A) > 7 else 24; m = place(n)
    quality(sc, spp)
    for v in views:
        lit(n, mood);  # shops are lit all day and city lamps double at night, so night is pulled down here
        asp = camera(n, v); sc.render.resolution_y = H if asp > 1 else int(H * 16 / 9); sc.render.resolution_x = int(sc.render.resolution_y * asp) // 2 * 2; t = time.time(); sc.render.filepath = os.path.join(out, f'{n}_{v}_{mood}.png'); bpy.ops.render.render(write_still=True); print('shot', n, v, mood, round(time.time() - t), 's', flush=True)


if __name__ == '__main__': main()
