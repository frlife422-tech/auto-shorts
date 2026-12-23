"""Interiors runner. python3 -m city.rooms build <place> <file.blend> [street.blend] | still <file.blend> <place> <mood> <view,view> <outdir> [height] [samples] | check <file.blend>"""
import sys, os, math, time, importlib
import bpy
from mathutils import Vector
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, HERE)
from city import kit, light

F0 = 0.12        # shop floor above the pavement datum
PLACES = {       # name: (module, building args)
    'tony': ('tony', (-12, 10, F0)), 'gym': ('gym', (-41, 10, F0)), 'mart': ('mart', (11, 10, F0)), 'home': ('home', (-53, 10, F0))}


def place(n): return importlib.import_module('city.' + PLACES[n][0])


def cast(n):
    """Actors of the vertical still, posed before the set is built."""
    from city import people; import chars; from city.people import put_person
    m, o = place(n), PLACES[n][1]; clips = chars.load_clips(); kit.CURRENT[0] = 'people'
    for q in m.DUO:
        who, clip, fr, loc, rz, emo, lk = q[:7]; k = dict(q[7]) if len(q) > 7 else {}
        if 'seat' in k: k['seat'] = dict(k['seat'], z=k['seat']['z'] + o[2], floor=k['seat']['floor'] + o[2])
        put_person(who, k.pop('look', None), clip, fr, tuple(a + b for a, b in zip(o, loc)), rz, emo, lk, clips=clips, **k)


def shell(n):
    """Only this place's own building, straight from the town plan."""
    from city import town, buildings as B; X = B.building; hit = {'home': 'home', 'gym': 'gym', 'tony': 'tony', 'mart': 'mart'}[n]
    class Stop(Exception): pass
    def one(name, *a, **k):
        if name == hit: X(name, *a, **k); raise Stop
    B.building = one; town.B.building = one
    try: town.shops()
    except Stop: pass
    B.building = town.B.building = X


def camera(n, v):
    m, o = place(n), PLACES[n][1]; sc = bpy.context.scene; c = bpy.data.objects.get('citycam') or bpy.data.objects.new('citycam', bpy.data.cameras.new('citycam')); c.name not in sc.collection.objects and sc.collection.objects.link(c)
    p, t, l, asp = m.VIEWS[v][:4]; p, t = [Vector([a + b for a, b in zip(o, q)]) for q in (p, t)]; c.data.sensor_fit = 'VERTICAL'; c.data.sensor_height = 24; c.data.lens = l; c.data.clip_start = 0.05; c.data.clip_end = 2000; c.location = p; c.rotation_euler = (t - p).to_track_quat('-Z', 'Y').to_euler(); sc.camera = c
    hide = m.VIEWS[v][4] if len(m.VIEWS[v]) > 4 else ()
    for q in bpy.data.objects:
        if q.users_collection and q.users_collection[0].name == 'people' and not q.get('person'): q.hide_render = 'duo' not in v
        if 'wall' in q: q.visible_camera = q['wall'] not in hide
    return asp


def dim(n, k):
    """Soft fill lights of a place at share k: at night the visible lamps, the TV and the windows do the work."""
    for o in bpy.data.collections['in_' + n].objects:
        if o.type == 'LIGHT' and o.data.type == 'AREA': o.data['full'] = o.data.get('full', o.data.energy); o.data.energy = o.data['full'] * k


def check(n, verbose=True):
    """Every joint swung through its range, movable things against the rest, resting height, room for an actor at every SNAP. Returns the list of faults."""
    import numpy as np
    from mathutils.bvhtree import BVHTree
    from city.inside import set_joint
    bpy.context.view_layer.update(); C = [o for o in bpy.data.collections['in_' + n].objects if o.type == 'MESH' and o.data.polygons]; bad = []; T = {}

    def tree(o, k=1.0, skip=None):
        me = o.data; V = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', V); V = V.reshape(-1, 3); c = (V.min(0) + V.max(0)) / 2; e = (V.max(0) - V.min(0)) / 2; q = c + (V - c) * np.maximum(0.2, 1 - (1 - k) / np.maximum(e, 1e-3)) if k < 1 else V; M = np.array(o.matrix_world); W = q @ M[:3, :3].T + M[:3, 3]
        F = [tuple(p.vertices) for p in me.polygons]
        if skip is not None: F = [f for f in F if not skip(V[list(f)].mean(0))]
        return (BVHTree.FromPolygons([tuple(v) for v in W], F) if F else None), W.min(0), W.max(0)
    for o in C: T[o.name] = tree(o)
    near = lambda a, b: all(a[1][i] < b[2][i] and b[1][i] < a[2][i] for i in range(3)); J = [o for o in C if 'joint' in o]; kids = lambda o: {o.name} | {c.name for c in o.children}
    SK = 0.988                                                                  # moving parts are taken 12 mm smaller on every side
    for o in J:
        ax, op, lim = o['axis'], o['open'], o['lim']; far = (lambda c: math.hypot(c[0], c[1]) < 0.09) if o['joint'] == 'rot' and ax == 'z' else (lambda c: math.hypot(c[1], c[2]) < 0.09) if o['joint'] == 'rot' else None; hits = {}
        for f in (0.0, 0.12, 0.3, 0.5, 0.75, 1.0):
            if f < o.get('from', 0): continue                                  # jammed by design (an overflowing mailbox)
            set_joint(o, lim * f); bpy.context.view_layer.update(); t = tree(o, SK, far)
            if not t[0]: continue
            for q in C:
                if q.name in kids(o) or q is o or not near(t, T[q.name]) or (o['joint'] == 'slide' and '_till' in q.name): continue        # a drawer lives inside its till
                h = t[0].overlap(T[q.name][0])
                if len(h) > 0: hits.setdefault(q.name, []).append((f, len(h)))
        set_joint(o, op); bpy.context.view_layer.update(); hits and bad.append(('JOINT', o.name, hits))
    mv = [o for o in C if o.get('movable')]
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
        p = s.matrix_world.translation; k = s['snap']; loc = tuple(round(a - b, 2) for a, b in zip(p, PLACES[n][1]))
        if k in ('stand', 'door'):
            m = 9; w = ''
            for q in C:
                if any(p[i] + 0.6 < T[q.name][1][i] or p[i] - 0.6 > T[q.name][2][i] for i in (0, 1)): continue
                for z in (0.5, 0.75, 1.1, 1.5, 2.0):
                    r = T[q.name][0].find_nearest(Vector((p.x, p.y, p.z + z)), 0.6)
                    if r[0] and r[3] < m: m, w = r[3], q.name
            if m < 0.36: bad.append(('TIGHT', s.name, s['note'], loc, round(m, 2), w))
        elif k == 'sit':
            r = [h[0].z for q in C if q.get('joint') is None for dx, dy in ((0, 0), (0.16, 0), (-0.16, 0), (0, 0.16), (0, -0.16)) for h in [T[q.name][0].ray_cast(Vector((p.x + dx, p.y + dy, p.z + 0.12)), Vector((0, 0, -1)), 1.5)] if h[0]]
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
        p, t = [Vector([a + b for a, b in zip(PLACES[n][1], q[i])]) for i in (0, 1)]; R = (t - p).to_track_quat('-Z', 'Y'); hh = 12 / q[2]; D = []; hide = q[4] if len(q) > 4 else ()
        dg = bpy.context.evaluated_depsgraph_get()
        for i in range(-4, 5):
            for j in range(-4, 5):
                d = R @ Vector((i / 4 * hh * q[3], j / 4 * hh, -1)); r = bpy.context.scene.ray_cast(dg, p, d.normalized(), distance=30); D.append((r[1] - p).length if r[0] and r[4].get('wall') not in hide else 30)
        if min(D) < 0.25 or sum(x < 0.9 for x in D) > 16: bad.append(('CAMERA', v, 'nearest', round(min(D), 2), 'share under 0.9 m', round(sum(x < 0.9 for x in D) / 81, 2)))
    if verbose:
        for b in bad: print('  FAULT', *b)
    print('check', n, 'joints', len(J), 'movable', len(mv), 'faults', len(bad)); return bad


def main():
    A = sys.argv[1:]; t = time.time()
    if A[0] == 'check': bpy.ops.wm.open_mainfile(filepath=A[1]); check(A[2]); print('%.0f s' % (time.time() - t)); return
    if A[0] == 'build':
        bpy.ops.wm.read_factory_settings(use_empty=True); cast(A[1]); shell(A[1]); place(A[1]).build(PLACES[A[1]][1]); C = [o for o in bpy.data.objects if o.name in bpy.context.scene.objects and o.type == 'MESH']; print(A[1], 'objects', len(C), 'faces', sum(len(o.data.polygons) for o in C), 'joints', sum('joint' in o for o in C), 'snaps', sum('snap' in o for o in bpy.data.objects), round(time.time() - t), 's'); bpy.ops.wm.save_as_mainfile(filepath=A[2]); return
    bpy.ops.wm.open_mainfile(filepath=A[1]); sc = bpy.context.scene; kit.COL.update({c.name: c for c in bpy.data.collections}); n, mood, views, out = A[2], A[3], A[4].split(','), A[5]; H = int(A[6]) if len(A) > 6 else 480; spp = int(A[7]) if len(A) > 7 else 24; m = place(n)
    sc.render.engine = 'CYCLES'; c = sc.cycles; c.samples = spp; c.use_denoising = True; c.max_bounces = 8; c.diffuse_bounces = 4; c.glossy_bounces = 3; c.transparent_max_bounces = 16; c.caustics_reflective = c.caustics_refractive = False; c.sample_clamp_indirect = 5; c.use_adaptive_sampling = True; c.adaptive_threshold = 0.03
    if os.environ.get('THREADS'): sc.render.threads_mode = 'FIXED'; sc.render.threads = int(os.environ['THREADS'])
    for v in views:
        light.apply(mood, 0.6, 58); sc.view_settings.exposure += getattr(m, 'EXP', {}).get(mood, -0.55 if mood == 'night' else 0.0); dim(n, getattr(m, 'FILL', {}).get(mood, 1.0)); asp = camera(n, v); sc.render.resolution_y = H if asp > 1 else int(H * 16 / 9); sc.render.resolution_x = int(sc.render.resolution_y * asp) // 2 * 2; t = time.time(); sc.render.filepath = os.path.join(out, f'{n}_{v}_{mood}.png'); bpy.ops.render.render(write_still=True); print('shot', n, v, mood, round(time.time() - t), 's', flush=True)


if __name__ == '__main__': main()
