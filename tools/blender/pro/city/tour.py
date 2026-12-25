"""Stage 5: a ride through the whole town, 11 shots from morning to night, no voices. Nobody stands frozen: every person in view walks, arrives or
acts, the cars have drivers, the fountain and the rain fall, the rides turn.
python3 -m city.tour base <base.blend>                         the empty town (about a minute)
python3 -m city.tour strip <shot> <base.blend> <out.jpg> [n] [height] [spp]
python3 -m city.tour gate <shot> <base.blend> [step]           nobody and no car goes through anything, the lens is never inside something
python3 -m city.tour render <shot> <base.blend> <outdir> [first last step] [height] [spp]
python3 -m city.tour jobs > jobs/tour.txt"""
import sys, os, math, time, random
import bpy
import numpy as np
from mathutils import Vector, Matrix
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, HERE)
import chars, cast, dog, figure_rig as rig
from city import kit, light, places as PL, vehicles as V
from city.kit import plain
Z = 0.155; FPS = 24; W, F, I, J = 'Walk_Loop', 'Walk_Formal_Loop', 'Idle_Loop', 'Jog_Fwd_Loop'; N, S, E, O = 180, 0, 90, -90          # headings (yaw): north, south, east, west
SHOTS = {}


def shot(n, mood, az=58, haze=1.0, glow=1.0):
    def d(f): SHOTS[f.__name__] = (f, n, mood, az, haze, glow); return f
    return d


def spline(K, t):
    """Catmull-Rom through K = [(t, values)], values = flat list of numbers: the camera never stops at a key."""
    T = [k[0] for k in K]; P = [np.array(k[1], float) for k in K]; i = max(0, min(len(K) - 2, int(np.searchsorted(T, t, 'right')) - 1)); a, b = T[i], T[i + 1]; u = (t - a) / (b - a)
    m = lambda j: (P[min(j + 1, len(P) - 1)] - P[max(j - 1, 0)]) / (T[min(j + 1, len(T) - 1)] - T[max(j - 1, 0)]) * (b - a)
    return P[i] * (2 * u ** 3 - 3 * u * u + 1) + m(i) * (u ** 3 - 2 * u * u + u) + P[i + 1] * (3 * u * u - 2 * u ** 3) + m(i + 1) * (u ** 3 - u * u)


class Tour:
    def __init__(s, blend, name, fd=None):
        s.name = name; s.f_, s.n, s.mood, s.az, s.haze, s.glow = SHOTS[name]; bpy.ops.wm.open_mainfile(filepath=blend); s.sc = bpy.context.scene; s.sc.render.fps = FPS; kit.COL.update({c.name: c for c in bpy.data.collections}); s.fd = fd; s.live = []; s.who = []; s.cars = []; s.lines = []
        s.far = list(bpy.context.view_layer.layer_collection.children); s.keep = {l.name: l.exclude for l in s.far}
        for r in [o for o in bpy.data.objects if o.get('moving')]: [bpy.data.objects.remove(o) for o in list(r.children_recursive) + [r]]
        for l in s.far: l.exclude = True                                          # the town is out of the way while the acting is computed
        s.clips = chars.load_clips(); s.f_(s); s.set_camera()
        for l in s.far: l.exclude = s.keep[l.name]
        s.frame(0)

    def frame(s, f):
        s.sc.frame_set(f)
        for g in s.live: g(f)
        bpy.context.view_layer.update()

    # ---- people
    def add(s, key, extra=(), without=()):
        a = cast.build(key, extra=extra, without=without); bpy.context.view_layer.update(); s.who.append(a); return a

    def looks(s, L):
        """L = [(first frame, last frame, yaw, pitch, emotion or None)]: the head turns towards something, the eyes go first."""
        def hook(f, b, arm):
            y = p = ex = 0.0; r = {}
            for a, z, yaw, pitch, emo in L:
                k = rig.W(f, a, a + 9) * (1 - rig.W(f, z - 9, z)); e = rig.W(f, a - 3, a + 2) * (1 - rig.W(f, z - 11, z - 6)); y += yaw * k; p += pitch * k; ex += e * max(-1, min(1, yaw / 30))
                if emo and a + 2 <= f < z: r['emo'] = emo
            if abs(y) + abs(p) > .05: rig.turn(arm, 'spine_02', 0, y * .2); rig.turn(arm, 'Head', p, y * .8); rig.up()
            if abs(ex) > .02: r['look'] = (ex, 0.0)
            return r
        return hook

    def walk(s, key, start, yaw=None, at=None, speed=.045, clip=None, phase=0, z=Z, tic=None, look=None, emo=None, extra=(), without=()):
        """Steady walk from start (frame 0). yaw = heading of a straight line, or at(metres) -> (x, y, yaw) relative to nothing."""
        a = s.add(key, extra, without); c = clip or cast.CAST[key].get('clip') or W; c = W if 'Idle' in c else c; r = math.radians(yaw or 0)
        at = at or (lambda m: (start[0] + math.sin(r) * m, start[1] - math.cos(r) * m, yaw)); pl = rig.stroll(a, s.clips, 0, s.n, at, speed, c, phase); pl['floor'] = z
        if tic: pl['cue'] = -30
        h = s.looks(look) if look else None; rig.perform(a, s.clips, 0, s.n, c, tic, face_dir=s.fd, emo=emo, plan=pl, hook=(lambda f, b: h(f, b, a)) if h else None); p, q = pl['path'](0), pl['path'](s.n); s.lines.append((key, p[:2], q[:2])); print('  walk', key, [round(float(v), 2) for v in (*p[:2], *q[:2])], f"{pl['speed'] * FPS:.2f} m/s", flush=True); return a

    def come(s, key, start, mark, yaw, arrive, tic=None, cue=10, look=None, emo=None, gaze=None, z=Z, speed=.045, clip=None, extra=(), without=()):
        """Walks in, brakes on the mark, looks and then acts."""
        a = s.add(key, extra, without); c = clip or cast.CAST[key].get('clip') or W; c = W if 'Idle' in c else c; pl = rig.entrance(a, s.clips, 0, s.n, start, mark, yaw, arrive, c, speed=speed); pl.update(floor=z, cue=arrive + cue)
        if gaze: pl['gaze'] = (arrive - 12, *gaze)
        h = s.looks(look) if look else None; rig.perform(a, s.clips, 0, s.n, I, tic, face_dir=s.fd, emo=emo, plan=pl, hook=(lambda f, b: h(f, b, a)) if h else None); s.lines.append((key, pl['path'](0)[:2], pl['path'](s.n)[:2])); return a

    def ring(s, key, c, r, a0, sg=1, **k):
        """Walk around a centre: a0 = start angle (degrees), sg = 1 counter-clockwise."""
        def at(m): q = math.radians(a0) + sg * m / r; return c[0] + r * math.cos(q), c[1] + r * math.sin(q), math.degrees(q) + (180 if sg > 0 else 0)
        return s.walk(key, None, at=at, **k)

    def pet(s, start, yaw, speed=.05, z=Z):
        d = dog.build('dog'); d['root'].location.z = z; r = math.radians(yaw); dog.act(d, 'trot', 0, s.n, lambda f: (start[0] + math.sin(r) * speed * f, start[1] - math.cos(r) * speed * f, yaw)); s.who.append(d['root']); return d

    # ---- traffic
    def car(s, kind, color, start, rz, v, who=None, seed=200, stop=None, **k):
        """Drives at v m/s along its heading. who sits at the wheel. stop = (frame it stands, metres of braking)."""
        r = V.car(kind, color, (0, 0, 0), 0, seed=seed, who=who, **k); a = math.radians(rz); s.cars.append(r)
        if who:
            D = V.driver_seat(r, kind, who=who); p = s.add(who, without=[q if isinstance(q, str) else q[0] for q in cast.CAST[who].get('acc', []) if (q if isinstance(q, str) else q[0]) in ('phone', 'coffee', 'tablet', 'clipboard', 'broom', 'scissors', 'comb', 'magnifier', 'tweezers', 'backpack', 'back', 'shopbag', 'satchel', 'briefcase', 'cane', 'ball', 'portfolio', 'guitar', 'grocery', 'lunchbox', 'megaphone', 'scripts', 'rag', 'boba', 'shaker', 'towel', 'flask', 'skateboard', 'dumbbells', 'wateringcan', 'map')]); s.who.remove(p)
            rig.sit_still(p, s.clips, D['back'], D['rz'], D['seat'], D['depth'], D['floor'], 10, 'Sitting_Idle_Loop', rest=D['rest'], left=None, right=None)
            V.hold_wheel(p, r); bpy.context.view_layer.update(); p.parent = r; p.matrix_parent_inverse = r.matrix_world.inverted()

        def go(f):
            d = v * f / FPS
            if stop: f1, L = stop; t1 = f1 / FPS; tb = 2 * L / v; t = f / FPS; full = v * (t1 - tb); d = v * t if t < t1 - tb else full + L * (1 - max(0, (t1 - t) / tb) ** 2) if t < t1 else full + L
            r.location = (start[0] + math.cos(a) * d, start[1] + math.sin(a) * d, 0); r.rotation_euler[2] = a; V.drive(r, d)
            if s.mood == 'rain': V.wipers(r, (f / 26 + seed * .37) % 1)
        s.live.append(go); return r

    # ---- things that never stop
    def rides(s, wheel=.35, carousel=1.6, swing=2.2):
        def go(f):
            for o in s.R: ax = o['ride']; PL.turn(o, {'y': 7 + wheel * f}.get(ax, (carousel if o.name.startswith('carousel') else swing) * f))
        s.R = [o for o in bpy.data.objects if o.get('ride')]; s.live.append(go)

    def mesh(s, name, mat):
        """An object whose mesh is written anew on every frame."""
        o = bpy.data.objects.new(name, bpy.data.meshes.new(name)); kit.coll('fx').objects.link(o); o['fx'] = 1
        def put(V_, Q):
            m = bpy.data.meshes.new(name); m.from_pydata(V_.tolist(), [], Q.tolist()); m.materials.append(mat); old = o.data; o.data = m; bpy.data.meshes.remove(old)
        return put

    def fountain(s, c=(0.0, -28.0, Z), n=900):
        rng = np.random.default_rng(4); ph = rng.random(n); kind = rng.choice(3, n, p=(.45, .33, .22)); a = np.where(kind == 0, 2 * np.pi * rng.integers(0, 12, n) / 12, rng.random(n) * 2 * np.pi); rate = np.where(kind == 0, 1.15, np.where(kind == 1, 1.7, 1.9)) * rng.uniform(.92, 1.08, n); size = rng.uniform(.016, .036, n); jit = rng.normal(0, .025, (n, 3)); put = s.mesh('fountain_drops', bpy.data.materials['spray'])
        O_ = np.array([(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1.5), (0, 0, -1.5)], float); T_ = np.array([(0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5)])
        def go(f):
            t = (ph + rate * f / FPS) % 1.0; r = np.where(kind == 0, 3.7 - 1.75 * t, np.where(kind == 1, 1.95 + .42 * t, 1.02 + .26 * t)); z = np.where(kind == 0, .6 + 4.4 * t * (1 - t), np.where(kind == 1, 1.97 - 1.45 * t * t, 3.07 - 1.2 * t * t)); P = np.stack([r * np.cos(a), r * np.sin(a), z], 1) + jit + np.array(c)
            put((P[:, None] + O_ * size[:, None, None]).reshape(-1, 3), (T_[None] + 6 * np.arange(n)[:, None, None]).reshape(-1, 3))
        s.live.append(go)

    def rain(s, box, n=5200):
        """Streaks that fall 8.5 m/s and rings that open where they land. box = x0, x1, y0, y1 around what the camera sees."""
        rng = np.random.default_rng(5); x0, x1, y0, y1 = box; H = 11.0; P0 = np.stack([rng.uniform(x0, x1, n), rng.uniform(y0, y1, n), rng.uniform(0, H, n)], 1); sl = np.array([.07, .02, -1.0]); L = rng.uniform(.20, .42, n)[:, None]
        m = plain('raindrop', (0.75, 0.86, 1.0), 0.1, vary=0); p = m.node_tree.nodes['Principled BSDF']; p.inputs['Alpha'].default_value = .22; p.inputs['Emission Color'].default_value = (.65, .8, 1, 1); p.inputs['Emission Strength'].default_value = .35; put = s.mesh('rain_fall', m)
        q = plain('splash', (0.8, 0.9, 1), 0.1, vary=0); q.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value = .32; put2 = s.mesh('rain_rings', q); life = 7; k = int((x1 - x0) * (y1 - y0) * 5 * (s.n + life) / FPS); B = rng.integers(-life, s.n + 1, k); X = rng.uniform(x0, x1, k); Y = rng.uniform(y0, y1, k); R = rng.uniform(.05, .11, k); A = np.linspace(0, 2 * np.pi, 13)[:-1]

        def go(f):
            C = np.array(s.cam.matrix_world.translation); D = P0 + sl * 8.5 * f / FPS; D[:, 2] %= H; d = np.linalg.norm(D - C, axis=1); D = D[d > 1.1]; l = L[d > 1.1]; d = d[d > 1.1]; w = np.cross(np.broadcast_to(sl, D.shape), D - C); w *= ((.0010 + .00022 * d) / np.linalg.norm(w, axis=1))[:, None]; V_ = np.stack([D - w, D + w, D + w + sl * l, D - w + sl * l], 1); V_ = V_[V_[:, 2, 2] > .05]; put(V_.reshape(-1, 3), np.arange(len(V_) * 4).reshape(-1, 4))
            on = (B <= f) & (f < B + life); u = (f - B[on]) / life; r = R[on] * (.25 + .75 * np.sqrt(u)); t = .014 * (1 - u) + .002; z = np.where(np.abs(Y[on]) < 5.95, .014, Z + .02); c = np.stack([np.cos(A), np.sin(A)], 1); a_ = np.stack([X[on], Y[on]], 1)[:, None]; i_ = a_ + c * r[:, None, None]; o_ = a_ + c * (r + t)[:, None, None]; zz = np.broadcast_to(z[:, None, None], (len(r), 12, 1)); G = np.concatenate([np.concatenate([i_, zz], 2), np.concatenate([o_, zz], 2)], 1).reshape(-1, 3); j = np.arange(12); q_ = np.stack([j, j + 12, (j + 1) % 12 + 12, (j + 1) % 12], 1)
            put2(G, (q_[None] + 24 * np.arange(len(r))[:, None, None]).reshape(-1, 4))
        s.live.append(go)

    # ---- camera
    def camera(s, K, dof=None):
        """K = [(frame, position, target, lens)]. dof = (function(f) -> point in focus, f-stop)."""
        s.K = [(k[0], (*k[1], *k[2], k[3])) for k in K]; s.dof = dof

    def set_camera(s):
        c = s.cam = bpy.data.objects.new('tourcam', bpy.data.cameras.new('tourcam')); s.sc.collection.objects.link(c); s.sc.camera = c; c.data.sensor_fit = 'VERTICAL'; c.data.sensor_height = 24; c.data.clip_start = .05; c.data.clip_end = 2000; c.data.dof.use_dof = s.dof is not None
        if s.dof: c.data.dof.aperture_fstop = s.dof[1]

        def go(f):
            v = spline(s.K, f); p, t = Vector(v[:3]), Vector(v[3:6]); c.location = p; c.rotation_euler = (t - p).to_track_quat('-Z', 'Y').to_euler(); c.data.lens = v[6]; bpy.context.view_layer.update()
            if s.dof: c.data.dof.focus_distance = max(.3, (s.dof[0](f) - p).length)
        s.live.insert(0, go)

    # ---- picture
    def look(s, H=480, spp=24):
        sc = s.sc; sc.render.engine = 'CYCLES'; c = sc.cycles; c.samples = spp; c.use_denoising = True; c.max_bounces = 7; c.diffuse_bounces = 2; c.glossy_bounces = 3; c.transparent_max_bounces = 16; c.caustics_reflective = c.caustics_refractive = False; c.sample_clamp_indirect = 5; c.use_adaptive_sampling = True; c.adaptive_threshold = .03; c.use_light_tree = True; sc.render.use_persistent_data = True
        if os.environ.get('THREADS'): sc.render.threads_mode = 'FIXED'; sc.render.threads = int(os.environ['THREADS'])
        light.apply(s.mood, s.haze, s.az, s.glow); sc.render.resolution_y = H; sc.render.resolution_x = int(H * 16 / 9) // 2 * 2; sc.render.image_settings.file_format = 'PNG'

    def picture(s, f, path): s.frame(f); s.sc.render.filepath = path; bpy.ops.render.render(write_still=True)

    def gate(s, step=2):
        """Exact mesh overlap of everybody and every moving car against the town and each other, and a ball of 25 cm around the lens."""
        from mathutils.bvhtree import BVHTree
        SKIP = ('roads', 'blocks', 'lots', 'markings', 'drains', 'plaza_floor', 'hills', 'skyline', 'litter', 'grass', 'treepit', 'fair_floor', 'water_manhole', 'SRC_water_manhole', 'weed', 'road_'); t0 = time.time(); root = lambda o: root(o.parent) if o.parent else o; ex = {o for r in s.who + s.cars for o in [r, *r.children_recursive]}; st = []
        for o in s.sc.objects:
            if o.type == 'MESH' and not o.hide_render and o not in ex and not o.get('fx') and not o.name.startswith(SKIP) and o.visible_get(): q = np.array([o.matrix_world @ Vector(c) for c in o.bound_box]); st.append((o, q.min(0), q.max(0)))
        LO, HI = np.array([a for _, a, _ in st]), np.array([b for _, _, b in st]); T = {}; bad = {}; lens = {}

        def tree(o):                                                              # only the part of a big mesh between the ground and 4 m
            if o.name not in T: M = np.array(o.matrix_world); n = len(o.data.vertices); v = np.empty(n * 3, 'f'); o.data.vertices.foreach_get('co', v); v = v.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]; T[o.name] = BVHTree.FromPolygons(v.tolist(), [tuple(p.vertices) for p in o.data.polygons])
            return T[o.name]
        mv = [(r, [o for o in r.children_recursive if o.type == 'MESH' and not o.hide_render]) for r in s.who + s.cars]
        for f in range(0, s.n, step):
            s.frame(f); dg = bpy.context.evaluated_depsgraph_get(); G = []; c = np.array(s.cam.matrix_world.translation)
            for k in np.where(((LO < c + .3) & (HI > c - .3)).all(1))[0]:
                h = tree(st[k][0]).find_nearest(Vector(c), .25)
                if h[0]: lens.setdefault(st[k][0].name, []).append(f)
            for r, O_ in mv:
                B = []
                for o in O_: e = o.evaluated_get(dg); q = np.array([e.matrix_world @ Vector(x) for x in e.bound_box]); B.append((o, e, q.min(0), q.max(0)))
                G.append((r, B, np.min([b[2] for b in B], 0), np.max([b[3] for b in B], 0)))
            made = {}

            def mt(o, e):
                if o.name not in made: m = e.to_mesh(); M = e.matrix_world; made[o.name] = BVHTree.FromPolygons([M @ v.co for v in m.vertices], [tuple(p.vertices) for p in m.polygons]); e.to_mesh_clear()
                return made[o.name]
            for i, (r, B, lo, hi) in enumerate(G):
                if (c > lo - .3).all() and (c < hi + .3).all(): lens.setdefault(r.name, []).append(f)
                lo_ = lo + np.array((0, 0, .03)); near = np.where(((LO < hi) & (HI > lo_)).all(1))[0]
                for o, e, a, b in B:
                    for k in near:
                        if (LO[k] < b).all() and (HI[k] > a).all() and (n := len(mt(o, e).overlap(tree(st[k][0])))): bad.setdefault((r.name, st[k][0].name), []).append((f, o.name, n, [round(float(v), 1) for v in (a + b) / 2]))
                for r2, B2, lo2, hi2 in G[i + 1:]:
                    if not ((lo < hi2) & (hi > lo2)).all(): continue
                    for o, e, a, b in B:
                        for o2, e2, a2, b2 in B2:
                            if ((a < b2) & (b > a2)).all() and mt(o, e).overlap(mt(o2, e2)): bad.setdefault((r.name, r2.name), []).append((f, o.name, o2.name, [round(float(v), 1) for v in (a + b) / 2]))
        for k, L in sorted(bad.items(), key=lambda t: -len(t[1])): print('CROSS', *k, f'{len(L)}x frames {L[0][0]}-{L[-1][0]}', L[0][1:], flush=True)
        for k, L in lens.items(): print('LENS', k, f'frames {L[0]}-{L[-1]}')
        print('TOUR', s.name, 'GATE', 'PASS' if not bad and not lens else f'FAIL {len(bad)} crossings, {len(lens)} at the lens', f'{len(mv)} movers, {len(st)} things, {time.time() - t0:.0f} s', flush=True)


# ------------------------------------------------------------------ the shots
@shot(110, 'day', None, .5)
def aerial(s):
    """Morning from above: over the town hall, down to the plaza and the avenue."""
    s.camera([(0, (56, -84, 46), (2, -12, 0), 25), (55, (40, -68, 33), (-1, -18, 0), 25), (110, (22, -53, 20), (-5, -22, 1), 25)])
    c = (0, -28); s.fountain(); s.ring('r09', c, 7.2, 200, 1); s.ring('r02', c, 6.4, 20, -1); s.ring('r21', c, 7.6, 100, 1); s.ring('r07', c, 6.6, 300, 1, speed=.04)
    s.walk('r13', (1.2, -46.5), N); s.walk('r15', (-1.0, -41.0), S); s.walk('r24', (14.5, -28.6), O); s.walk('r10', (-15.0, -27.4), E); s.walk('r01', (-12.0, -48.9), E, speed=.09); s.walk('brutus', (-1.6, -13.0), S, z=Z + .006, speed=.05); s.walk('bix', (.95, -13.6), S, speed=.054, clip=J)
    s.car('sedan', 0xffc21a, (-34, -1.9), 0, 7.5, taxi=True, seed=201); s.car('hatch', 0xe63946, (34, 1.9), 180, 7, seed=202); s.car('bus', 0xe4572e, (-2, -2.0), 0, 6, seed=203); s.car('suv', 0x2a9d8f, (4, 1.8), 180, 6.5, seed=204); s.car('hatch', 0xffb703, (20, -52), 180, 6, seed=205); s.car('sedan', 0x6a4c93, (-22, -56), 0, 6, seed=206); s.car('pickup', 0x3a86c8, (28.0, -44), 90, 5.5, seed=207)


@shot(104, 'day')
def duo(s):
    """The two of them walk past the gym, the camera backs up in front of them."""
    s.camera([(0, (-33.6, 7.7, 1.45), (-39.4, 8.05, 1.42), 25), (104, (-27.4, 8.2, 1.6), (-33.4, 8.1, 1.42), 25)])
    s.walk('brutus', (-39.9, 8.5), E, speed=.045, look=[(18, 58, -34, 16, 'happy'), (72, 104, 26, -4, 'smug')]); s.walk('bix', (-37.8, 7.52), E, speed=.054, clip=J, phase=9, look=[(30, 78, 38, -20, 'suspicious')], emo='happy')
    s.walk('r05', (-44.2, 8.95), O, phase=5); s.come('rival', (-41.4, 8.9 - .0), (-43.2, 8.8), 60, 40, 'kiss_biceps') if False else None
    s.car('sedan', 0xffc21a, (-62, -1.9), 0, 7.5, who='r08', taxi=True, seed=201); s.car('hatch', 0xe63946, (-24, 1.9), 180, 7, who='r19', seed=202)


@shot(76, 'day')
def bakery(s):
    """The bakery between Tony's and the market, a taxi passes in front of the lens."""
    s.camera([(0, (3.6, -.6, 1.6), (6.0, 10, 3.0), 22), (76, (5.6, .3, 1.8), (6.6, 10, 2.6), 22)])
    s.come('confeiteiro', (9.6, 8.6), (7.4, 8.5), 6, 26, 'inspect'); s.walk('r12', (3.2, 7.45), E, tic='rock_baby', phase=4); s.walk('r06', (5.0, 7.35), E, phase=11, look=[(12, 46, 38, 12, 'happy')]); s.walk('r17', (13.0, 8.7), O, tic='sip_coffee'); s.walk('r04', (15.4, 7.9 + .6), O, speed=.036)
    s.car('sedan', 0xffc21a, (24.5, 2.1), 180, 9.0, who='r08', taxi=True, seed=201); s.car('suv', 0x2a9d8f, (40, 1.95), 180, 6.5, who='r19', seed=204)


@shot(80, 'day')
def maple(s):
    """Maple Street: houses, a jogger, the dog out for its walk."""
    s.camera([(0, (-54.2, 24.8, 1.8), (-62.0, 60, 2.6), 21), (80, (-56.3, 28.6, 2.1), (-61.0, 62, 2.6), 21)])
    s.walk('r01', (-53.7, 37.2), S, speed=.085); s.walk('r22', (-53.9, 44.2), S, phase=5); s.pet((-54.8, 42.5), S, .045); s.walk('r07', (-62.4, 34.2), 100, z=0.0, speed=.045); s.walk('vo', (-60.6, 34.9), 100, z=0.0, speed=.04, phase=6); s.walk('r23', (-53.8, 54.6), S, phase=3); s.walk('sindico', (-65.7, 28.4 + 6), N, tic='tap_clipboard')
    s.car('hatch', 0x2ec4b6, (-59.8, 54), -90, 6.0, who='r16', seed=205, stop=(78, 12))


@shot(78, 'day')
def mall(s):
    """The mall, camera rising."""
    s.camera([(0, (85.6, 2.4, 1.6), (93.2, -10, 3.9), 19), (78, (90.4, 3.2, 4.0), (94.2, -10, 4.6), 19)])
    s.come('seguranca', (92.6, -9.0), (90.4, -8.95), 176, 24, 'radio_check'); s.walk('r15', (96.0, -8.5), O, phase=4); s.walk('r11', (98.7, -7.8), O); s.walk('r02', (88.0, -7.75), E, tic='phone', phase=8); s.walk('r20', (104.5, -7.7), O, speed=.05)
    s.car('hatch', 0xffb703, (76, -1.9), 0, 7.5, who='r05', seed=206); s.car('pickup', 0x3a86c8, (58, -1.9), 0, 7.2, who='r08', seed=207)


@shot(92, 'dusk', None, .8)
def plaza(s):
    """End of the afternoon: in through the plaza, the fountain, the town hall behind."""
    s.camera([(0, (2.6, -8.2, 1.75), (-.2, -30, 4.2), 21), (92, (-1.6, -15.6, 2.5), (.2, -32, 4.4), 21)]); c = (0, -28); s.fountain()
    s.ring('r09', c, 7.4, 104, 1, tic='sip_coffee'); s.ring('r24', c, 6.4, 60, -1); s.ring('r02', c, 7.6, 175, 1); s.ring('r21', c, 6.5, 330, 1, phase=6); s.come('r11', (.2, -22.3), (.9, -19.6), -150, 40, 'lookaround'); s.walk('r07', (-2.4, -13.2), 178, speed=.05, phase=3); s.walk('r13', (1.8, -41.2), N)


@shot(76, 'dusk')
def theatre(s):
    """The theatre opens for the evening."""
    s.camera([(0, (-22.4, -48.4, 5.0), (-31.0, -62, 5.4), 19), (76, (-26.6, -49.4, 2.5), (-31.2, -62, 4.4), 19)])
    s.come('diretor', (-29.0, -59.6), (-31.0, -58.7), 170, 26, 'maestro'); s.walk('r16', (-38.8, -58.5), E, phase=3); s.walk('r19', (-25.3, -58.5), O, phase=9); s.walk('r05', (-37.2, -48.9), E, phase=12)
    s.car('sedan', 0x6a4c93, (-52, -56), 0, 6.5, who='r14', seed=206); s.car('hatch', 0xffb703, (-29, -52), 180, 6.5, who='r15', seed=205)


@shot(80, 'rain')
def rain(s):
    """Rain on the avenue at night: umbrellas, headlights, wipers."""
    s.camera([(0, (-12.6, 6.9, 1.5), (0, 4.9, 2.5), 20), (80, (-11.8, 6.6, 1.95), (1, 4.6, 2.5), 20)])
    s.rain((-15, 14, -8, 10)); U = lambda a, b=0xffffff: [('umbrella', dict(c=(a, b)))]
    s.walk('r19', (-4.8, 7.7), O, extra=U(0xd62828), without=('tablet',), phase=4, look=[(24, 60, 24, 0, 'happy')]); s.walk('r10', (-1.9, 5.0), O, z=0.0, clip=J, speed=.075, emo='panic'); s.walk('r05', (.2, -.6), N, z=0.0, extra=U(0xffc21a), phase=8, speed=.05); s.walk('r16', (3.8, 7.45), E, extra=U(0x2a9d8f), without=('satchel',), phase=3)
    s.car('sedan', 0xffc21a, (15.0, 1.9), 180, 7.5, who='r08', taxi=True, seed=201, stop=(60, 8)); s.car('suv', 0x2a9d8f, (22.0, 1.95), 180, 7.5, who='r15', seed=204, stop=(60, 8)); s.car('hatch', 0xe63946, (-14.0, -1.9), 0, 6.5, who='r23', seed=202)


@shot(78, 'night')
def cinema(s):
    """The cinema at night."""
    s.camera([(0, (-94.6, 2.4, 1.6), (-86.4, -10, 8.4), 18), (34, (-92.8, 2.6, 1.9), (-86.0, -10, 6.4), 18), (78, (-90.8, 2.8, 2.4), (-85.8, -10, 5.4), 18)])
    s.come('pipoqueiro', (-85.2, -9.3), (-85.7, -7.6), 178, 28, 'gum'); s.walk('r03', (-94.6, -7.2), E, phase=4); s.walk('r24', (-96.4, -8.6), E, phase=10); s.walk('r21', (-76.2, -6.75), O, phase=6); s.walk('r17', (-78.0, -7.55), O, tic='sip_coffee')
    s.car('hatch', 0xe63946, (-103, -1.9), 0, 7.5, who='r19', seed=202); s.car('suv', 0xf4f1ea, (-123, -1.9), 0, 7.3, who='r15', seed=204)


@shot(160, 'night')
def fair(s):
    """Funland at night: the two among the lights, then up and away over the whole park."""
    s.camera([(0, (100.4, 27.6, 1.5), (102.0, 36, 2.5), 21), (48, (100.2, 25.0, 1.9), (102.6, 36, 3.2), 21), (98, (98.8, 17.5, 10.5), (107.0, 48, 6.0), 21), (160, (94.5, 3.0, 26.0), (109.5, 57, 4.0), 22)])
    s.rides(); z = Z + .042; s.walk('brutus', (99.4, 34.0), S, speed=.045, z=z, emo='happy', look=[(8, 40, 34, -8, 'shocked'), (48, 76, 30, 14, 'happy')]); s.walk('bix', (101.6, 32.6), S, speed=.054, clip=J, z=z, phase=9, emo='happy', look=[(20, 60, -36, -20, 'happy')])
    s.come('feirante', (100.2, 49.6), (98.6, 47.2), 20, 34, 'barker', z=z); s.walk('r07', (102.6, 40.5), N, z=z, phase=4); s.walk('r24', (99.1, 60.0), S, z=z); s.walk('r15', (102.4, 66.0), S, z=z, phase=7); s.walk('r04', (100.7, 52.0), N, z=z, speed=.036); s.walk('r10', (100.6, 74.0), S, z=z, phase=5); s.walk('r05', (111.0, 46.4), 80, z=Z + .032)


def main():
    A = sys.argv[1:]; t0 = time.time()
    if A[0] == 'base':
        bpy.ops.wm.read_factory_settings(use_empty=True); from city import town; town.build(('ground', 'shops', 'interiors', 'houses', 'plaza', 'avenue', 'build', 'park', 'horizon', 'traffic', 'fit_crowns')); kit.coll('people'); bpy.ops.wm.save_as_mainfile(filepath=A[1], compress=False); print('base', round(time.time() - t0), 's'); return
    if A[0] == 'jobs':
        for k, (_, n, *_) in SHOTS.items():
            c = max(1, round(n / 48)); e = [round(n * i / c) for i in range(c + 1)]; [print(f'{k}{i} python3 -m city.tour base /tmp/base.blend && python3 -m city.tour render {k} /tmp/base.blend $OUT {e[i]} {e[i + 1] - 1} 1 720 40') for i in range(c)]
        return
    fd = os.path.join(os.environ.get('TMPDIR', '/tmp'), f'faces_{A[1]}_{os.getpid()}'); s = Tour(A[2], A[1], None if A[0] == 'gate' else fd); print('built', A[1], round(time.time() - t0), 's', flush=True)
    if A[0] == 'gate': s.gate(int(A[3]) if len(A) > 3 else 2); return
    if A[0] == 'strip':
        from PIL import Image
        n = int(A[4]) if len(A) > 4 else 4; s.look(int(A[5]) if len(A) > 5 else 270, int(A[6]) if len(A) > 6 else 8); P = []
        for i in range(n): p = f'{A[3]}.{i}.png'; s.picture(round((s.n - 1) * (i / max(1, n - 1) if n > 1 else .5)), p); P.append(Image.open(p).convert('RGB')); os.remove(p); print('still', i, round(time.time() - t0), 's', flush=True)
        c = 2 if n < 5 else 3; w, h = P[0].size; m = Image.new('RGB', (w * c, h * math.ceil(n / c))); [m.paste(q, (i % c * w, i // c * h)) for i, q in enumerate(P)]; m.save(A[3], quality=92); return
    a, z, st, H, spp = [int(v) for v in A[4:9]] + [0, s.n - 1, 1, 720, 40][len(A[4:9]):]; s.look(H, spp); os.makedirs(A[3], exist_ok=True)
    for f in range(a, min(z, s.n - 1) + 1, st):
        p = os.path.join(A[3], f'f_{f:04d}.png')
        if os.path.exists(p): continue
        t = time.time(); s.picture(f, p); (f % 8 and f > a + 1) or print('Saved frame', A[1], f, round(time.time() - t, 1), flush=True)


if __name__ == '__main__': import resource; main(); sys.argv[1] == 'jobs' or print('peak memory', round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e6, 1), 'GB', flush=True)
