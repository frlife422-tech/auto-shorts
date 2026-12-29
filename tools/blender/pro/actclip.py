"""Characters that use things, in the real sets (24 fps).
python3 actclip.py gate <shot> <place.blend> [step]                          measures every frame: grip, crossings, reach, shoe slide
python3 actclip.py strip <shot> <place.blend> <out.jpg> [n] [height] [spp]   contact sheet
python3 actclip.py render <shot> <place.blend> <out_dir> [a z step height spp]
python3 actclip.py jobs"""
import math, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, numpy as np
from mathutils import Matrix, Vector
import acts, cast, chars, effects, figure_rig as rig, hands
from city import kit, light, rooms, inside, town
from figure import surf
FPS = 24; X = {}


def shot(place, n, mood='day'):
    def d(f): X[f.__name__] = (f, place, n, mood); return f
    return d


class Set:
    """A place opened for acting: its own waxworks removed, coordinates of the place, camera, lights."""
    def __init__(s, place, blend, n, mood, fd):
        bpy.ops.wm.open_mainfile(filepath=blend); s.sc = sc = bpy.context.scene; s.place, s.n = place, n; kit.COL.update({c.name: c for c in bpy.data.collections}); s.o = Vector(rooms.PLACES[place][1]); s.rz = rooms.yaw(place); s.clips = chars.load_clips(); sc.render.fps = FPS
        s.town = 'vehicles' in bpy.data.collections                              # the whole city around the room: passers-by stay, except those close to this place's door
        def boss(o):
            while o.parent: o = o.parent
            return o
        P = list(bpy.data.collections['people'].objects); D = next((o.matrix_world.translation.copy() for o in bpy.data.objects if o.get('note') == 'entry outside' and o.name.startswith(f'SNAP_{place}_')), s.o) if s.town else s.o; gone = [o for o in P if not s.town or (boss(o).matrix_world.translation - D).length < 5.5 or min(boss(o).matrix_world.translation.y, 99) > 10.2 and s.o.x < boss(o).matrix_world.translation.x < s.o.x + 14]
        for o in gone: bpy.data.objects.remove(o)
        if s.town:
            crowd = bpy.data.collections.new('passers'); sc.collection.children.link(crowd)
            for o in list(bpy.data.collections['people'].objects): crowd.objects.link(o); bpy.data.collections['people'].objects.unlink(o)
        s.far = [l for l in bpy.context.view_layer.layer_collection.children if s.town and l.name in ('vehicles', 'trees', 'grass', 'passers', 'park', 'horizon', 'plaza', 'lights', 'places', 'walls') + tuple('in_' + q for q in rooms.PLACES if q != place)]; bpy.context.view_layer.update()
        for l in s.far: l.exclude = True                                         # out of the way while the acting is computed; look() brings them back
        s.static = [o for o in bpy.data.objects if o.type == 'MESH' and not o.hide_render and o.name in bpy.context.view_layer.objects and not (s.town and o.name.startswith(('litter', 'drains', 'treepit')))]; s.scene = acts.Scene(s.clips, 0, n, fd); s.floor = s.o.z; s.mood = mood; s.who = []; s.dims = {}; s.insert = []; s.off = {}          # actor -> function(frame): True while the shot is not about them

    def at(s, x, y, z=0.0): return rooms.world(s.place, (x, y, z))

    def actor(s, key, mark, yaw, z=0.0):
        a = cast.build(key); [bpy.data.objects.remove(o) for o in list(a.children) if o.get('held')]; b = rig.prepare(a); p = s.at(*mark, z); a.matrix_world = M = Matrix.Translation(p) @ Matrix.Rotation(math.radians(yaw + s.rz), 4, 'Z'); rig.up(); s.who.append(a); return a, b, M

    def near(s, *skip, r=2.6):
        """Furniture close enough to be touched by the actors, without the big floors and walls they stand on."""
        out = []; P = []
        for f in range(0, s.n + 1, 12): s.sc.frame_set(f); P += [a.matrix_world.translation.copy() for a in s.who]
        for o in s.static:
            if o.name in skip or o.hide_render: continue
            q = np.array([o.matrix_world @ Vector(c) for c in o.bound_box]); a, b = q.min(0), q.max(0)
            if b[2] < s.fz + .03 or a[2] > s.fz + 3: continue
            if any(max(a[0] - p.x, p.x - b[0], 0) ** 2 + max(a[1] - p.y, p.y - b[1], 0) ** 2 < r * r for p in P): out.append(o)
        return out

    def camera(s, K, lens=35, focus=None, stop=2.8, asp=16 / 9):
        """K = [(frame, position, target)] in place coordinates; eased. focus(f) -> world point."""
        sc = s.sc; c = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(c); sc.camera = c; c.data.sensor_fit = 'VERTICAL'; c.data.sensor_height = 24; c.data.lens = lens; c.data.clip_start = .05; c.data.clip_end = 2000; c.rotation_mode = 'QUATERNION'; c.data.dof.use_dof = focus is not None; c.data.dof.aperture_fstop = stop; s.asp = asp; s.cam = c; pq = None
        for f in range(0, s.n + 1):
            i = max(j for j in range(len(K)) if K[j][0] <= f); k = K[i]; w = 0.0
            if i + 1 < len(K): w = acts.ease((f - k[0]) / (K[i + 1][0] - k[0]))
            g = lambda j: s.at(*(k[j](f) if callable(k[j]) else k[j])).lerp(s.at(*(K[i + 1][j](f) if callable(K[i + 1][j]) else K[i + 1][j])) if i + 1 < len(K) else Vector(), w) if i + 1 < len(K) else s.at(*(k[j](f) if callable(k[j]) else k[j]))
            p, t = g(1), g(2); q = (t - p).to_track_quat('-Z', 'Y'); q = -q if pq and pq.dot(q) < 0 else q; pq = q; c.location, c.rotation_quaternion = p, q; c.keyframe_insert('location', frame=f); c.keyframe_insert('rotation_quaternion', frame=f)
            if focus: c.data.dof.focus_distance = max(.2, (focus(f) - p).dot(q @ Vector((0, 0, -1)))); c.data.dof.keyframe_insert('focus_distance', frame=f)

    def sight(s, step=6, want=.7, margin=.02):
        """The camera sees what matters: rays to head, chest and working hands of each actor, all of the head inside the frame, nothing right in front of the lens. Prints what is in the way."""
        from bpy_extras.object_utils import world_to_camera_view as wcv
        sc = s.sc; bad = {}; seen = {}; own = {a: {o.name for o in a.children} for a in s.who}; props = {o.name for o, _ in s.scene.P}
        for f in range(0, s.n + 1, step):
            sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); c = s.cam.matrix_world.translation; fw = s.cam.matrix_world.to_3x3() @ Vector((0, 0, -1))
            for dx in (-.10, 0, .10):
                for dz in (-.08, 0, .08):
                    d = (fw + s.cam.matrix_world.to_3x3() @ Vector((dx * 3, dz * 3, 0))).normalized(); h, p, _, _, o, _ = sc.ray_cast(dg, c + d * .05, d, distance=.7)
                    if h and not any(a_ <= f < z_ and (o.name in N or o.parent == w) for a_, z_, N, w in s.insert): bad.setdefault(('in front of the lens', o.name), []).append(f)
            for a in s.who:
                if a.name in s.off and s.off[a.name](f): continue
                b = rig.prepare(a) if a.name not in seen else None; seen.setdefault(a.name, [0, 0]); P = a.pose.bones; hd = a.matrix_world @ rig.frame(a, 'Head'); bd = s.dims.setdefault(a.name, b) or b; pts = [hd @ Vector((x * bd.hx * .7, bd.fy * z, bd.chin + bd.HH * y)) for x in (-1, 0, 1) for y, z in ((.25, .9), (.75, .9))]
                for p in pts:
                    v = wcv(sc, s.cam, p); n = p - c; h, _, _, _, o, _ = sc.ray_cast(dg, c + n.normalized() * .05, n.normalized(), distance=n.length - .06); ok = bool(not h or o.name in own[a] or o.get('fx')); seen[a.name][0] += ok; seen[a.name][1] += 1
                    if not ok: bad.setdefault((a.name, 'face hidden by', o.name), []).append(f)
                for y in (0, 1.08):
                    v = wcv(sc, s.cam, hd @ Vector((0, 0, bd.chin + bd.HH * y)))
                    if not (margin < v.x < 1 - margin and margin < v.y < 1 - margin): bad.setdefault((a.name, 'head out of frame', 'top' if y else 'chin'), []).append(f)
        for k, F in sorted(bad.items(), key=lambda t: -len(t[1])): print('   SIGHT', *k, f'{len(F)}x frames {F[0]}-{F[-1]}')
        low = [n for n, (g, t) in seen.items() if g / t < want]; print('SIGHT', 'FAIL ' + ' '.join(low) if low or any(k[0] == 'in front of the lens' or 'out of' in k[1] for k in bad) else 'PASS', {n: f'{g / t:.0%}' for n, (g, t) in seen.items()}, flush=True)

    def close(s, a, f0, f1, *names):
        """Insert from f0 to f1 - 1: the camera sits where the actor's eyes are, so the head is not drawn; names = what the insert is about."""
        s.insert.append((f0, f1, set(names), a))
        for o in a.children:
            if o.parent_bone == 'Head' or o.name.endswith(('_head', '_hair', '_face')):
                for p in ('hide_render', 'hide_viewport'):
                    for f, v in ((0, False), (f0, True), (f1, False)): setattr(o, p, v); o.keyframe_insert(p, frame=f)

    def key(s, at, to, watts=120, size=1.2, col=(1, .93, .84)):
        """Soft light that shapes the actors; the set keeps its own lamps."""
        l = bpy.data.lights.new('key', 'AREA'); l.energy = watts; l.size = size; l.color = col; o = bpy.data.objects.new('key', l); s.sc.collection.objects.link(o); o.location = s.at(*at); o.rotation_euler = (s.at(*to) - o.location).to_track_quat('-Z', 'Y').to_euler(); o.visible_camera = False; return o

    def look(s, H=480, spp=24):
        for l in s.far: l.exclude = False
        sc = s.sc; m = rooms.place(s.place); sc.render.engine = 'CYCLES'; c = sc.cycles; c.samples = spp; c.use_denoising = True; c.max_bounces = 6; c.diffuse_bounces = 3; c.glossy_bounces = 3; c.transparent_max_bounces = 24; c.caustics_reflective = c.caustics_refractive = False; c.sample_clamp_indirect = 5; c.use_adaptive_sampling = True; c.adaptive_threshold = .03; sc.render.use_persistent_data = True
        if os.environ.get('THREADS'): sc.render.threads_mode = 'FIXED'; sc.render.threads = int(os.environ['THREADS'])
        rooms.lit(s.place, s.mood); s.town or rooms.outdoors(s.place); sc.render.resolution_y = H; sc.render.resolution_x = int(H * s.asp) // 2 * 2; sc.render.image_settings.file_format = 'PNG'


def loc(M, p): return M @ Vector(p)


# ------------------------------------------------------------------ the shots
@shot('home', 168)
def mug(s):
    """Bix walks in from the kitchen, brakes at the coffee table, stoops for a steaming mug, straightens up, sips, smiles."""
    s.fz = s.o.z + 7.3; T = s.fz + .45; a, bd, M = s.actor('bix', (2.35, 4.47), 0, 7.3); H = a['ha']; arr = 46; g = 72
    o, L, G = acts.grip(a, 'r', 'mug', table=True); V = o.data.vertices; lo, hi = min(v.co.z for v in V), max(v.co.z for v in V); R0 = max(math.hypot(v.co.x, v.co.y) for v in V); sx = a.data.bones['upperarm_r'].head_local.x
    spot = Vector((s.o.x + 2.35 + sx * .5 + .10, s.o.y + 4.18 - .03 - R0, T - lo + .0006)); h = .20; drop = Matrix.Translation((0, h * .42, -h)); a.matrix_world = M @ drop; rig.up(); W0 = acts.lay(a, 'r', L, spot); a.matrix_world = M; rig.up()
    plan = rig.entrance(a, s.clips, 0, s.n, (s.o.x + 1.75, s.o.y + 6.7), M.translation[:2], 0, arr); plan['floor'] = s.fz
    mouth = ('Head', (0, bd.fy - .012, bd.chin + bd.HH * .20 - .028)); tip = lambda t: ('ob', L, ('rim', R0 * .80, hi), mouth, (0, math.sin(math.radians(t)), math.cos(math.radians(t))), None); hold = lambda z: ('ob', L, (0, 0, 0), ('spine_02', (sx * .55, bd.f - R0 - H, z)), (0, 0, 1), None); S = bd.chin; ready = dict(p=('spine_02', (sx - .05, bd.f - .10, S - .16)), hand=(.15, -1, -.1), thumb=(0, 0, 1), pole=(-1, .4, -.4))
    RT = [(arr + 2, None), (arr + 14, ready), (g - 6, ('at', W0, L, .75, .07 * H)), (g, ('at', W0, L), dict(arc=(0, 0, 0))), (g + 5, ('at', W0, L)), (g + 24, hold(S - .10)), (g + 37, tip(8), dict(arc=(0, -.6 * H, 0))), (g + 45, tip(26)), (g + 58, tip(26)), (g + 76, hold(S - .16))]
    s.scene.actor(a, plan=plan, right=RT, fingers_r=[(arr + 2, 'relax'), (arr + 14, 'open'), (g, 'open'), (g + 6, G)], crouch=[(arr + 2, 0), (g - 3, h), (g + 6, h), (g + 24, 0)], bend=[(arr + 2, 0, 0, 0), (g - 3, 14, 0, 14), (g + 6, 14, 0, 14), (g + 24, 0, 0, 8), (g + 37, 11, 0, 14), (g + 58, 11, 0, 14), (g + 72, 0, 0, 0)], gaze=[(arr - 10, tuple(spot)), (g + 33, None)], mood=[(0, 'neutral'), (arr - 4, 'happy'), (g + 40, 'smug'), (g + 62, 'happy')])
    s.scene.prop(o, (0, W0), (g + 6, a, 'r', L)); s.scene.bake(); lip = s.scene.track(o, (0, 0, hi - .01)); effects.steam(lambda f: lip(f) if f < arr - 40 or f >= g + 78 else Vector((s.o.x, s.o.y, s.o.z - 9)), 0, s.n, .026, drift=(-.16, -.05))          # the last puff is gone before his face comes over the mug, and the plume leans away from him
    e = lambda f: a.matrix_world @ a.pose.bones['Head'].matrix.translation
    s.camera([(0, (1.40, 1.9, 8.30), (2.35, 4.9, 8.02)), (arr + 10, (1.45, 2.0, 8.22), (2.35, 4.5, 8.0)), (s.n, (1.60, 2.2, 8.26), (2.35, 4.45, 8.16))], 33, lambda f: Vector((s.o.x + 2.35, s.o.y + 4.4, s.fz + .9)), 2.8); s.key((.9, 2.9, 9.3), (2.4, 4.5, 8.0), 60)


@shot('gym', 178)
def deadlift(s):
    """Brutus grabs a giant bar with both hands, pulls it to the hips, shows off, drops it: dust, sparks, Bix gets a fright."""
    s.fz = s.o.z; a, bd, M = s.actor('brutus', (5.3, 7.55), 0); c, bc, Mc = s.actor('bix', (7.0, 8.5), -30); H = a['ha']; sh = a.data.bones['upperarm_r'].head_local; hx = abs(sh.x) * .98; r = .036; Rp = .34; half = hx + H * 1.0 + .22
    m = {k: v for k, v in inside.mats().items() if k in ('chrome', 'dark', 'red', 'blue', 'yellow', 'steel', 'whiteP')}; b = kit.Batch('bigbar'); b.cyl((0, 0, 0), r, 2 * half + .1, m['steel'], 24, 'x')
    for sg in (-1, 1):
        b.cyl((sg * (half + .30), 0, 0), .050, .62, m['chrome'], 24, 'x'); b.cyl((sg * (half + .02), 0, 0), .075, .04, m['chrome'], 24, 'x'); q = half + .09
        for R, w, k in ((Rp, .085, 'red'), (Rp, .085, 'red'), (Rp * .86, .07, 'blue'), (Rp * .66, .06, 'yellow')):
            pr = [(.052, -w / 2), (R * .30, -w / 2), (R * .36, -w * .28), (R * .78, -w * .28), (R * .84, -w / 2), (R - .012, -w / 2), (R, -w / 2 + .012), (R, w / 2 - .012), (R - .012, w / 2), (R * .84, w / 2), (R * .78, w * .28), (R * .36, w * .28), (R * .30, w / 2), (.052, w / 2)]; b.push((sg * q, 0, 0), R=np.array(Matrix.Rotation(math.radians(90), 3, 'Y'))); b.lathe((0, 0, 0), pr, m[k], 44, caps=False); b.pop(); q += w + .008
        b.cyl((sg * (q + .0), 0, 0), .068, .05, m['dark'], 24, 'x')
    o = b.done(coll='fx'); y0 = bd.f - .17; bar = lambda z, y=y0: M @ Matrix.Translation((0, y, z)); o.matrix_world = bar(Rp); rig.up(); LG = {}
    for sd, sg in (('r', -1), ('l', 1)): LG[sd] = acts.clasp(a, sd, o, M @ Vector((sg * hx, y0, Rp)), (-sg, 0, 0), (0, 1, 0), 'post')
    g = 34; top = sh.z - bd.AL * .97; d = 106; grav = 9.81 / FPS / FPS
    def Z(f):
        if f <= g + 8: return Rp
        if f < g + 38: return Rp + (top - Rp) * acts.ease((f - g - 8) / 30)
        if f <= d: return top + .012 * math.sin((f - g - 38) * .5) * min(1, (f - g - 38) / 10) * (f < d - 6)
        z, v = top, 0.0
        for _ in range(int(f - d)):
            v -= grav; z += v
            if z < Rp: z = Rp + (Rp - z) * .3; v = -v * .30 if abs(v) > .02 else 0.0; z = Rp if v == 0 else z
        return z
    W = lambda f: bar(Z(f)); h0 = max(.0, sh.z - Rp - bd.AL * .97); back = lambda sd: dict(p=('spine_02', ((1 if sd == 'l' else -1) * (hx + .16), .16, sh.z - bd.AL * .86)), hand=(0, -.12, -1), thumb=(0, -1, -.1), pole=((1 if sd == 'l' else -1), .5, 0)); tr = lambda sd: [(8, back(sd)), (g - 8, ('at', W, LG[sd][0], .55, .10 * H)), (g, ('at', W, LG[sd][0]), dict(arc=(0, 0, 0))), (d, ('at', W, LG[sd][0]), dict(linear=1, arc=(0, 0, 0))), (d + 3, ('at', bar(top), LG[sd][0], .3, -.15 * H), dict(linear=1, arc=(0, 0, 0))), (d + 9, dict(p=('spine_02', ((1 if sd == 'l' else -1) * (hx + .10), bd.f - .16, sh.z - bd.AL * .80)), hand=(0, -.35, -1), thumb=(0, -1, .3)), dict(arc=(0, 0, 0))), (d + 26, back(sd))]
    s.scene.actor(a, base='Idle_Loop', path=lambda f: (M.translation.x, M.translation.y, 0), right=tr('r'), left=tr('l'), fingers_r=[(8, 'relax'), (g - 9, 'open'), (g - 1, 'open'), (g + 5, LG['r'][1]), (d - 4, LG['r'][1]), (d, 'open'), (d + 24, 'relax')], fingers_l=[(8, 'relax'), (g - 9, 'open'), (g - 1, 'open'), (g + 5, LG['l'][1]), (d - 4, LG['l'][1]), (d, 'open'), (d + 24, 'relax')],
                  crouch=[(6, 0), (g - 4, .30), (g + 8, .30), (g + 38, 0)], bend=[(6, 0, 0, 0), (g - 4, 34, 0, 0), (g + 8, 34, 0, 0), (g + 38, -4, 0, 0), (d, -4, 0, 0), (d + 12, 0, 0, 0)], gaze=[(0, lambda f: M @ Vector((0, y0, Rp))), (g + 26, None), (d + 26, lambda f: Mc @ Vector((0, 0, 1.0)))], mood=[(0, 'suspicious'), (g + 2, 'angry'), (g + 36, 'smug'), (d + 28, 'happy')], touch=[('l', o.name), ('r', o.name)])
    up_ = lambda sd: [(d, None), (d + 7, dict(p=('Head', ((1 if sd == 'l' else -1) * (bc.hx + .10), bc.fy - .10, bc.chin + .05)), hand=((-1 if sd == 'l' else 1) * .15, -.35, 1), thumb=((-1 if sd == 'l' else 1), 0, .1), pole=((1 if sd == 'l' else -1), .1, -.8))), (d + 30, dict(p=('Head', ((1 if sd == 'l' else -1) * (bc.hx + .10), bc.fy - .10, bc.chin + .03)), hand=((-1 if sd == 'l' else 1) * .15, -.35, 1), thumb=((-1 if sd == 'l' else 1), 0, .1), pole=((1 if sd == 'l' else -1), .1, -.8))), (d + 48, None)]
    s.scene.actor(c, base='Idle_Loop', phase=20, path=lambda f: (Mc.translation.x, Mc.translation.y, -30), right=up_('r'), left=up_('l'), fingers_r=[(d, 'relax'), (d + 6, 'open'), (d + 44, 'relax')], fingers_l=[(d, 'relax'), (d + 6, 'open'), (d + 44, 'relax')], crouch=[(d + 2, 0), (d + 7, .07), (d + 14, .02), (d + 40, 0)], bend=[(d + 1, 0, 0, 0), (d + 7, -12, 0, 0), (d + 34, -8, 0, 0), (d + 50, 0, 0, 0)], gaze=[(0, lambda f: M @ Vector((0, y0, max(.5, Z(f))))), (g + 30, lambda f: M @ Vector((0, bd.fy, bd.chin + .2))), (d + 3, lambda f: M @ Vector((.9, y0 - .3, .3))), (d + 34, lambda f: M @ Vector((.85, bd.fy, bd.chin))), (d + 52, lambda f: s.at(7.10, 7.29, 1.08))], mood=[(0, 'smug'), (g + 30, 'suspicious'), (d + 2, 'shocked'), (d + 34, 'suspicious'), (d + 54, 'tired')])
    s.scene.prop(o, (0, W)); s.scene.bake(); hit = next(f for f in range(d, s.n) if Z(f) < Rp + .03)
    for sg in (-1, 1): p = M @ Vector((sg * (half + .30), y0 - .12, 0)); effects.dust(p, hit, .8); effects.sparks(p + Vector((0, -.12, .10)), hit, 1.1, seed=9 + sg)
    s.hit = hit; sk = lambda f: (.05 * math.exp(-(f - hit) / 4) * math.sin((f - hit) * 2.4) if f >= hit else 0.0)
    s.camera([(0, lambda f: (4.75, 3.95, .62 + sk(f)), lambda f: (5.4, 7.2, .95 + sk(f))), (d - 10, lambda f: (4.90, 4.55, .52 + sk(f)), lambda f: (5.45, 7.2, 1.12 + sk(f))), (hit + 3, lambda f: (4.90, 4.55, .52 + sk(f)), lambda f: (5.45, 7.2, 1.12 + sk(f))), (hit + 4, lambda f: (7.10, 7.20, 1.12 + sk(f)), (6.99, 8.5, .94)), (s.n, (7.10, 7.29, 1.11), (6.99, 8.5, .97))], 23, lambda f: M @ Vector((0, bd.f, 1.2)) if f <= hit + 3 else Mc @ Vector((0, bc.fy, 1.0)), 4.0); s.off = {c.name: lambda f: f <= hit + 3, a.name: lambda f: f > hit + 3}; s.key((3.8, 4.4, 3.2), (5.4, 7.1, 1.2), 160)


@shot('mart', 120)
def cart(s):
    """Bix pushes the compact trolley (.80 of the big one: its bar stays under his chin): both hands on the bar, castors rolling, the shopping riding along."""
    s.fz = s.o.z; a, bd, M = s.actor('bix', (9.5, 5.2), -90); H = a['ha']; src = bpy.data.objects['cart.007']; load = min((o for o in bpy.data.objects if o.name.startswith('mart_cartload')), key=lambda o: (o.matrix_world.translation - src.matrix_world.translation).length)
    KS = .80; D0 = src.matrix_world.inverted() @ load.matrix_world
    for o in (src, load): o.data = o.data.copy()
    src.data.transform(Matrix.Scale(KS, 4)); load.data.transform(Matrix.Scale(KS, 4)); D0.translation *= KS
    speed = .034; st = rig.stroll(a, s.clips, 0, s.n + 3, lambda q: (M.translation.x - q, M.translation.y, -90), speed, 'Walk_Loop'); st['floor'] = s.fz; gap = -bd.f + .18; D = D0; body = lambda f: Matrix.Translation((*st['path'](f)[:2], s.fz)) @ Matrix.Rotation(math.radians(st['path'](f)[2]), 4, 'Z')
    W = lambda f: body(f) @ Matrix.Translation((0, -gap - .5 * KS, 0)); src.parent = load.parent = None; src.matrix_world = W(0); load.matrix_world = W(0) @ D; rig.up(); LG = {}; hx = .115
    for sd, sg in (('r', -1), ('l', 1)): LG[sd] = acts.clasp(a, sd, src, W(0) @ Vector((sg * hx, .5 * KS, 1.02 * KS)), W(0).to_3x3() @ Vector((-sg, 0.15, 0)), W(0).to_3x3() @ Vector((0, 0, -1)), 'post', .10)
    tr = lambda sd: [(0, ('at', W, LG[sd][0], 0, 0, 0, (.9 if sd == 'l' else -.9, .5, 1)))]
    s.scene.actor(a, plan=st, right=tr('r'), left=tr('l'), fingers_r=[(0, LG['r'][1])], fingers_l=[(0, LG['l'][1])], bend=[(0, 8, 0, 0)], gaze=[(0, lambda f: W(f) @ Vector((0, -3, 1.0))), (60, lambda f: W(f) @ Vector((1.6, -.6, 1.5))), (100, lambda f: W(f) @ Vector((0, -3, 1.0)))], mood=[(0, 'tired'), (56, 'happy'), (104, 'smug')], touch=[('l', src.name), ('r', src.name)])
    s.scene.prop(src, (0, W)); s.scene.prop(load, (0, lambda f: W(f) @ D)); s.scene.bake(); load['load'] = 1; s.moving = [src.name, load.name]; cx = lambda f: st['path'](f)[0] - s.o.x
    s.camera([(0, lambda f: (cx(f) - 1.9, 3.90, 1.50), lambda f: (cx(f) - .30, 5.2, .84)), (s.n, lambda f: (cx(f) - 1.7, 3.90, 1.54), lambda f: (cx(f) - .26, 5.2, .88))], 26, lambda f: s.at(cx(f) - .2, 5.2, 1.0), 4.0); s.key((5.5, 2.6, 3.2), (7.5, 5.3, 1), 140)


def bitten(o, tip, k, n, ln, inner=None):
    """Copy of a slice with the point bitten off: three tooth arcs. tip, k (towards the point), n (out of the topping), ln = length, all in the slice's space."""
    side = n.cross(k).normalized(); c = o.copy(); c.data = o.data.copy(); o.users_collection[0].objects.link(c); c.name = o.name + '_bitten'; r = ln * .17
    b = kit.Batch('teeth'); m = inner or next(iter(inside.mats().values()))
    for q, d in ((-.20, .10), (0, .17), (.20, .10)): p = tip - k * ln * d + side * ln * q; b.ball(tuple(p), r, m)
    t = b.done(coll='fx'); md = c.modifiers.new('bite', 'BOOLEAN'); md.operation = 'DIFFERENCE'; md.solver = 'EXACT'; md.object = t; md.use_hole_tolerant = True; md.material_mode = 'TRANSFER' if inner else 'INDEX'; bpy.context.view_layer.update()
    keep = o.matrix_world.copy(); c.matrix_world = t.matrix_world = Matrix(); rig.up(); e = c.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = bpy.data.meshes.new_from_object(e); c.modifiers.clear()
    import bmesh                                                                 # shreds beyond the tooth marks went down with the bite
    bm = bmesh.new(); bm.from_mesh(me); todo = set(bm.verts); gone = []
    while todo:
        q = [todo.pop()]; isle = list(q)
        while q:
            for e_ in q.pop().link_edges:
                for w in e_.verts:
                    if w in todo: todo.discard(w); q.append(w); isle.append(w)
        if min((w.co - tip).dot(k) for w in isle) > -ln * .34: gone += isle
    print('shreds', len(gone)); bmesh.ops.delete(bm, geom=gone, context='VERTS'); bm.to_mesh(me); bm.free()
    print('bite', len(o.data.vertices), '->', len(me.vertices)); c.data = me; bpy.data.objects.remove(t); c.matrix_world = keep; return c


@shot('home', 184)
def sofa(s):
    """Brutus drops onto the sofa (planted shoes, the cushion gives), then a close shot: he bites a steaming slice, crumbs fall."""
    from city.home import SB, SEAT
    s.fz = s.o.z + 7.3; a, bd, M = s.actor('brutus', (3.7, 3.55), -90, 7.3); H = a['ha']; g = 20; e = 46; cut = 84
    B = acts.seat(a, s.clips, (s.o.x + SB, s.o.y + 3.62), -90, seat=s.o.z + SEAT['z'], depth=SEAT['depth'], floor=s.fz, left='lap', right='lap'); a.matrix_world = Matrix.Translation((*B['mark'], s.fz)) @ Matrix.Rotation(math.radians(-90), 4, 'Z'); rig.up()
    o, L, G = acts.grip(a, 'r', 'pizza_slice', H / .19 * 1.35); V = [v.co for v in o.data.vertices]; mouth = ('Head', (0, bd.fy - .02, bd.chin + bd.HH * .24)); far = Matrix.Translation((s.o.x + 3, s.o.y + 3, s.o.z - 5))
    K0, t0 = acts._split(a, 'r', L.inverted())[1:]; tipv = max(V, key=lambda v: v.dot(K0)); N = acts.face_up(a, 'r', L); flat = lambda at, k, u=(0, -.30, 1): ('ob', L, tuple(tipv), at, u, k, (-1, -.25, -.45), N); mz = bd.chin + bd.HH * .22
    rest = flat(('spine_02', (-.22, bd.f - .52, bd.L + bd.TH * .86)), (.60, -.60, 0)); bite = lambda d: flat(('Head', (-.03 - d * .8, bd.fy - .115 - d, mz - d * .5)), (.90, .30, 0), (0, -.80, 1)); chew = flat(('Head', (-.21, bd.fy - .10, mz - .085)), (.95, 0, 0)); nip = cut + 40; ln = max(abs((v - tipv).dot(K0)) for v in V); o2 = bitten(o, tipv, K0, Vector(N), ln)
    belly = dict(p=('spine_02', (.24, bd.f - H * .30, bd.L + bd.TH * .34)), hand=(-.95, .10, -.16), thumb=(-.15, 0, 1), pole=(.8, -.5, -.6))          # the free hand rests on his belly: the elbow stays in front of the sofa, off its back and seat
    s.scene.actor(a, base='Idle_Loop', path=lambda f: (*B['mark'], -90), sit=(g, e, B), left=[(g + 2, None), (g + 13, ('off', (0, -.02, .12))), (e + 4, belly), (s.n, belly)], right=[(0, None), (cut - 1, None), (cut, rest), (cut + 14, rest), (cut + 30, bite(.10)), (cut + 36, bite(0)), (cut + 42, bite(0)), (cut + 50, chew), (cut + 90, chew)], fingers_r=[(0, 'relax'), (cut - 1, 'relax'), (cut, G)], fingers_l=[(0, 'relax'), (e - 8, 'relax'), (e + 4, 'flat')], gaze=[(0, lambda f: s.at(1.0, 3.55, 8.7))], mood=[(0, 'tired'), (g + 18, 'happy'), (cut, 'happy'), (cut + 34, 'smug'), (cut + 66, 'happy')], extra=lambda f, b: dict(vis='A' if f < cut + 39 else ('M', 'E')[(f // 4) % 2]) if cut + 26 <= f < cut + 66 else {})
    s.scene.prop(o, (0, far), (cut, a, 'r', L), (nip, far)); s.scene.prop(o2, (0, far @ Matrix.Translation((0, 0, -2))), (nip, a, 'r', L)); s.scene.bake(); s.moving = ['home_sofa']; tip = s.scene.track(o, tipv); mid = tipv - K0 * ln * .62; h1, h2 = s.scene.track(o, mid), s.scene.track(o2, mid); effects.hot(lambda f: h1(f) if f < nip else h2(f), cut, s.n, .030); effects.crumbs(tip(nip - 1), nip, s.n, n=14, size=.012, floor=s.fz + .5)
    s.camera([(0, (.80, 2.35, 8.35), (4.0, 3.5, 8.50)), (e, (.80, 2.35, 8.35), (4.0, 3.5, 8.38)), (cut - 1, (1.0, 2.5, 8.35), (4.1, 3.5, 8.22)), (cut, (2.10, 3.00, 9.22), (4.0, 3.60, 8.72)), (s.n, (2.32, 3.10, 9.20), (4.0, 3.60, 8.76))], 24, lambda f: s.at(3.9, 3.55, 8.6), 4.0); s.key((1.4, 1.6, 9.5), (4, 3.5, 8.2), 70)


@shot('home', 130)
def door(s):
    """Bix comes home: one shove with the fist (arm, shoulder and trunk behind it), the red door flies open and shows him, he walks in, brakes, looks around."""
    s.fz = s.o.z + 7.3; cx = 2.212; a, bd, M = s.actor('bix', (cx, 7.8), 0, 7.3); H = a['ha']; leaf = bpy.data.objects['JOINT_home_3B']; sh = a.data.bones['upperarm_l'].head_local; sg = -1 if leaf['lim'] < 0 else 1; on, off, go, arr = 16, 21, 33, 88; R = .84; top = math.radians(95)
    plan = rig.entrance(a, s.clips, 0, s.n, (s.o.x + cx, s.o.y + 9.0), (s.o.x + cx + .05, s.o.y + 5.83), 0, arr, depart=go); plan['floor'] = s.fz; by = lambda f: plan['path'](f)[1]; hinge = leaf.matrix_world.translation.copy(); r0 = math.radians(leaf['rest']); hz = sh.z + .10; face = leaf.ray_cast(Vector((R, 1, hz)), Vector((0, -1, 0)))[1].y; a.location.y = by(0)
    push = math.radians(14); v = 2 * push / (off - on); print('   door: start', round(by(0) - hinge.y - face, 3), 'm from the leaf, walk', round(plan['speed'], 3))
    def ang(f):
        u = f - on
        if u <= 0: return 0.0
        if f <= off: return push * (u / (off - on)) ** 2
        t, w = push, v
        for _ in range(int(f - off)):
            t += w; w = w * .95 if w > 0 else w + math.radians(.25)
            if t > top: t, w = 2 * top - t, -w * .10                                 # the stop on the wall sends it back a little
        return t
    W = lambda f: Matrix.Translation(hinge) @ Matrix.Rotation(r0 + sg * ang(f), 4, 'Z'); leaf.matrix_world = W(0); rig.up(); L = acts.knuckles(a, 'l', leaf, hinge + Vector((R, face, hz)), (0, -1, 0))
    out = next(f for f in range(s.n) if by(f) < hinge.y - 1.25); tuck = lambda q: dict(p=('spine_02', (q * bd.TW * .34, bd.f - .045, sh.z - .22)), hand=(-q, -.10, .12), thumb=(0, 0, 1), pole=(q * .05, .35, -1))
    s.scene.actor(a, plan=plan, left=[(0, tuck(1)), (on - 12, tuck(1)), (on - 4, ('at', W, L, .06)), (on, ('at', W, L), dict(arc=(0, 0, 0))), (off, ('at', W, L), dict(linear=1, arc=(0, 0, 0))), (off + 9, tuck(1)), (out, tuck(1)), (out + 14, None)], right=[(0, tuck(-1)), (out, tuck(-1)), (out + 14, None)], fingers_l=[(0, 'relax'), (on - 12, 'relax'), (on - 5, 'fist'), (off + 2, 'fist'), (off + 10, 'relax')],
        bend=[(on - 10, 0, 0, 0), (on - 6, -3, 0, 8), (on, 5, 0, -8), (off, 20, 0, -26), (off + 2, 18, 0, -26), (go, 4, 0, -36), (out - 6, 4, 0, -36), (out + 6, 0, 0, 0)], gaze=[(0, lambda f: s.at(2.3, 6.0, 8.4)), (off + 22, lambda f: s.at(3.6, 3.0, 8.0)), (arr + 6, lambda f: s.at(.9, 3.2, 8.1))], mood=[(0, 'tired'), (off, 'happy'), (arr + 8, 'smug')], touch=[('l', leaf.name)])
    s.scene.prop(leaf, (0, W)); s.scene.bake(); s.moving = [leaf.name, 'home_shoes'] + [c.name for c in leaf.children]
    s.off = {a.name: lambda f: f < off + 10}; s.camera([(0, (3.05, 3.5, 8.45), (2.25, 7.1, 8.35)), (s.n, (3.0, 2.7, 8.35), (2.3, 5.9, 8.15))], 27, lambda f: Vector((s.o.x + 2.3, max(s.o.y + 5.3, by(f)), s.fz + .9)), 2.8); s.key((1.2, 3.4, 9.3), (2.3, 5.4, 8.1), 60)


@shot('tony', 136)
def enter(s):
    """Brutus arrives at Tony's: both fists on the glass doors, one shove, the leaves fly open, he walks through under the lintel (2.29 m in a door of 2.50 m), brakes, opens his arms."""
    s.fz = s.o.z; cx = 5.18; a, bd, M = s.actor('brutus', (cx, .0), 180); sh = a.data.bones['upperarm_l'].head_local; arr = 78; top = math.radians(103)
    J = {q: bpy.data.objects[f'JOINT_tony_entry_{"LR"[q > 0]}'] for q in (-1, 1)}; hinge = {q: o.matrix_world.translation.copy() for q, o in J.items()}; hz = sh.z - .12; R = abs(hinge[1].x - s.o.x - cx) - .52
    plan = rig.entrance(a, s.clips, 0, s.n, (s.o.x + cx + .09, s.o.y - 1.0), (s.o.x + cx + .09, s.o.y + MARK), 180, arr, speed=.046); plan['floor'] = s.fz; plan.update({'step': (town.HOLES[2][2], .035)} if s.town else {}); by = lambda f: plan['path'](f)[1]; on = next(f for f in range(s.n) if by(f) > hinge[1].y - REACH); off = on + 4; a.location.y = by(on); a.location.x = plan['path'](on)[0]; rig.up(); print('   enter: push', on, 'starts', round(by(0) - s.o.y, 3), 'leaf', round(hinge[1].y - s.o.y, 3), 'walk', round(plan['speed'], 3), 'sway', round(max(abs(plan['path'](f)[0] - s.o.x - cx) for f in range(s.n)), 3))
    push = math.radians(18); v = 2 * push / (off - on)

    def ang(f):
        u = f - on
        if u <= 0: return 0.0
        if f <= off: return push * (u / (off - on)) ** 2
        t, w = push, v
        for _ in range(int(f - off)):
            t += w; w = w * .97 if w > 0 else w + math.radians(.25)
            if t > top: t, w = 2 * top - t, -w * .10
        return t
    W = {q: (lambda f, q=q: Matrix.Translation(hinge[q]) @ Matrix.Rotation(-q * ang(f), 4, 'Z')) for q in J}; L = {}
    for q, sd in ((1, 'r'), (-1, 'l')): J[q].matrix_world = W[q](0)
    rig.up()
    for q, sd in ((1, 'l'), (-1, 'r')):                                            # he faces +y: his left hand is on the leaf at -x
        o = J[-q]; g = o.ray_cast(Vector((q * R, -1, hz)), Vector((0, 1, 0)))[1].y; L[q] = acts.knuckles(a, sd, o, hinge[-q] + Vector((q * R, g, hz)), (0, 1, 0)); s.scene.prop(o, (0, W[-q]))
    out = next(f for f in range(s.n) if by(f) > hinge[1].y + 1.35); tuck = lambda q: dict(p=('spine_02', (q * bd.TW * .22, bd.f - .30, sh.z - .30)), hand=(-q * .6, -.6, .3), thumb=(0, 0, 1), pole=(q * .15, .1, -1)); ahead = lambda q: dict(p=('spine_02', (q * bd.TW * .26, bd.f - .62, sh.z - .16)), hand=(0, -1, .1), thumb=(0, 0, 1), pole=(q * .1, .1, -1)); wide = lambda q: dict(p=('spine_02', (q * (bd.TW / 2 + .40), bd.f - .30, sh.z - .05)), hand=(q * .7, -.5, .5), thumb=(0, .3, 1), pole=(q * .6, .3, -1))
    arms = lambda q: [(0, tuck(q)), (on - 10, tuck(q)), (on - NN, ('at', W[-q], L[q], .06)), (on, ('at', W[-q], L[q]), dict(arc=(0, 0, 0))), (off, ('at', W[-q], L[q]), dict(linear=1, arc=(0, 0, 0))), (off + EE[0], dict(p=('spine_02', (q * EE[1], bd.f - EE[2], sh.z - .14)), hand=(0, -1, 0), thumb=(0, 0, 1), pole=(q * EE[3], .2, -1)), dict(arc=(0, 0, 0))), (off + 10, ahead(q)), (off + 14, ahead(q)), (off + 24, tuck(q)), (max(out, arr - 6), tuck(q)), (max(out, arr - 6) + 14, wide(q)), (s.n - 6, wide(q))]
    fg = [(0, 'relax'), (max(1, on - 11), 'relax'), (on - 5, 'fist'), (off + 2, 'fist'), (off + 10, 'relax'), (arr - 2, 'relax'), (arr + 8, 'open')]
    s.scene.actor(a, plan=plan, left=arms(1), right=arms(-1), fingers_l=fg, fingers_r=fg, bend=[(on - 10, 0, 0, 0), (on - 6, -4, 0, 0), (on, 4, 0, 0), (off, 16, 0, 0), (off + 8, 3, 0, 0), (arr, 0, 0, 0), (arr + 12, -5, 0, 0)], gaze=[(0, lambda f: s.at(cx, 3.0, 1.9)), (off + 20, lambda f: s.at(7.8, 7.3, 1.6))], mood=[(0, 'neutral'), (off, 'happy')], touch=[('l', J[-1].name), ('r', J[1].name)])
    s.scene.bake(); s.moving = [o.name for o in J.values()] + [c.name for o in J.values() for c in o.children]; s.off = {a.name: lambda f: f < off + 12}
    s.camera([(0, (6.9, 4.9, .95), (5.18, .9, 1.35)), (s.n, (6.6, 5.9, .85), (5.18, 2.4, 1.40))], 24, lambda f: Vector((s.o.x + cx, by(f) + .5, s.fz + 1.7)), 4.0); s.key((3.6, 4.6, 2.9), (5.18, 2.2, 1.5), 90)


MARK, REACH = 2.75, 1.28; NN = 2; EE = (5, .55, .6, .1)


@shot('tony', 156)
def phone(s):
    """Bix taps on his phone at Tony's; insert of the real screen, one tap opens the bank; back to his face."""
    s.fz = s.o.z; a, bd, M = s.actor('bix', (5.95, 3.1), 0); H = a['ha']; sh = a.data.bones['upperarm_l'].head_local; c1, c2 = 58, 110; t3 = 86
    o, L, G = acts.grip(a, 'l', 'phone'); b, Lb, _ = acts.grip(a, 'l', 'phone_bank'); K0 = acts._split(a, 'l', L.inverted())[1]; Z = [v.co.z for v in o.data.vertices]; Y = max(v.co.y for v in o.data.vertices); zm = (min(Z) + max(Z)) / 2; hz = max(Z) - min(Z); far = Matrix.Translation(s.at(3, 3, -5))
    hold = ('ob', L, (0, 0, zm), ('spine_02', (.0, bd.f - .215, sh.z + .005)), (0, -.62, .80), (-.6, -.6, .4), (1, .1, -.9)); Wp = lambda f: a.matrix_world @ a.pose.bones['hand_l'].matrix @ L
    spot = lambda x, z: acts.poke(a, 'r', o, (x * hz, Y + .0008, zm + z * hz), (.45, -.80, .30), (0, -.5, -1)); P1, P2, P3 = spot(.08, .02), spot(-.05, .16), spot(.05, -.12); up_ = lambda q: ('at', Wp, q, .20, 0, 0, (-1, .1, -.8)); dn = lambda q: ('at', Wp, q, 0, 0, 0, (-1, .1, -.8)); R = [(0, up_(P1))]
    for t, q in ((20, P1), (34, P2), (46, P1), (t3, P3)): R += [(t - 7, up_(q)), (t, dn(q)), (t + 2, dn(q)), (t + 8, up_(q))]
    R += [(c2 + 4, up_(P3)), (c2 + 16, dict(p=('Head', (-bd.hx - .03, bd.fy * .45, bd.chin + bd.HH * .30)), hand=(.1, -.12, 1), thumb=(.3, .9, 0), pole=(-1, .1, -.5)))]
    s.scene.actor(a, base='Idle_Loop', path=lambda f: (*s.at(5.95, 3.1).xy, 0), left=[(0, hold)], right=[(k[0], k[1], dict(arc=(0, 0, 0))) for k in R], fingers_l=[(0, G)], fingers_r=[(0, 'point'), (c2 + 4, 'point'), (c2 + 14, 'open')], gaze=[(0, lambda f: Wp(f) @ Vector((0, 0, zm))), (c2 + 22, lambda f: s.at(6.3, 1.0, 1.3))], touch=[('r', o.name), ('r', b.name)], mood=[(0, 'smug'), (c1, 'happy'), (c2, 'shocked'), (c2 + 26, 'panic')], bend=[(0, 2, 0, 0), (c2, 2, 0, 0), (c2 + 6, -7, 0, 0), (c2 + 14, -3, 0, 0)])
    s.scene.prop(o, (0, a, 'l', L), (t3 + 1, far)); s.scene.prop(b, (0, far), (t3 + 1, a, 'l', Lb)); s.scene.bake(); W = lambda f: s.scene.hold[(o if f <= t3 else b).name][f]; rel = lambda f, v: tuple(W(f) @ Vector(v) - s.o); s.moving = []; s.off = {a.name: lambda f: c1 <= f < c2}; s.close(a, c1, c2, o.name, b.name)
    s.camera([(0, (6.66, 1.62, 1.06), (5.95, 3.0, .93)), (c1 - 1, (6.52, 1.68, 1.06), (5.96, 3.0, .93)), (c1, lambda f: rel(f, (0, .34, zm + .03)), lambda f: rel(f, (0, 0, zm))), (c2 - 1, lambda f: rel(f, (0, .30, zm + .02)), lambda f: rel(f, (0, 0, zm))), (c2, (6.62, 1.72, 1.12), (5.95, 3.0, .99)), (s.n, (6.52, 1.90, 1.12), (5.95, 3.0, 1.02))], 32, lambda f: Vector(rel(f, (0, Y, zm))) + s.o if c1 <= f < c2 else s.at(5.95, 2.85, 1.0), 3.2); s.key((7.3, 1.3, 1.9), (5.95, 3.0, 1.0), 130, 1.4, (1, .97, .94))


# ------------------------------------------------------------------ runner
def make(name, blend, fd):
    f, place, n, mood = X[name]; s = Set(place, blend, n, mood, fd); f(s); return s


@shot('home', 150)
def squeeze(s):
    """Brutus is wider than the door of flat 3B: he goes in sideways, belly in, holding his breath, and is proud of it."""
    s.fz = s.o.z + 7.3; X = 2.245; a, bd, M = s.actor('brutus', (X, 7.60), 90, 7.3); j = next(o for o in bpy.data.objects if o.name.startswith('JOINT_home_3B')); inside.set_joint(j, -88); [setattr(o, 'location', o.location + Vector((1.05, 0, 0))) for o in bpy.data.objects if o.name.startswith('home_shoes')]
    W = acts.sidle((s.o.x + X, s.o.y + 7.60), (s.o.x + X + .10, s.o.y + 5.42), 90, 10); e = W['end']; sh = a.data.bones['upperarm_l'].head_local; aw = a['aw']
    tuck = lambda q: dict(p=('spine_02', (q * (bd.TW / 2 + aw * .56), .02, sh.z - bd.AL * .86)), hand=(0, -.15, -1), thumb=(0, -1, 0), pole=(q, 0, -.1)); proud = lambda q: dict(p=('spine_02', (q * (bd.TW / 2 + .06), bd.f - .06, bd.L + .20)), hand=(-q, -.2, -.3), thumb=(0, 0, 1), pole=(q, .3, .1))
    T = lambda q: [(0, tuck(q)), (e, tuck(q)), (e + 16, proud(q))]
    s.scene.actor(a, base='A_TPose', path=W['path'], feet=W['feet'], left=T(1), right=T(-1), fingers_l=[(0, 'flat'), (e, 'flat'), (e + 14, 'fist')], fingers_r=[(0, 'flat'), (e, 'flat'), (e + 14, 'fist')], crouch=[(0, .06), (e, .06), (e + 14, .012), (e + 24, .02), (e + 36, .012)], bend=[(0, 0, 0, 0), (12, 0, -3, 0), (e - 4, 0, -3, 0), (e + 8, -5, 0, 0), (e + 22, -3, 0, 0), (e + 36, -5, 0, 0)], gaze=[(0, (s.o.x + 2.6, s.o.y + 3.0, s.fz + 1.7)), (e - 6, (s.o.x + 4.6, s.o.y + 3.9, s.fz + 1.7))], mood=[(0, 'suspicious'), (30, 'panic'), (e - 4, 'neutral'), (e + 6, 'happy')])
    s.scene.bake(); s.camera([(0, (4.35, 4.6, 8.75), (2.2, 7.0, 8.65)), (e - 10, (4.6, 3.7, 8.55), (2.3, 5.9, 8.6)), (s.n, (4.75, 3.4, 8.5), (2.3, 5.2, 8.6))], 22, lambda f: a.matrix_world.translation + Vector((0, 0, 1.9)), 4); s.key((4.2, 3.4, 9.7), (2.4, 5.6, 8.4), 70)


def extra(s, step):
    """Pairs the actor gate cannot see. s.planes = [(point, normal, room, names)]: nothing of those objects behind a sheet; s.apart = [(names, names, room)]: two groups of props keep a distance."""
    def pts(o): e = o.evaluated_get(dg); v = np.empty(len(e.data.vertices) * 3); e.data.vertices.foreach_get('co', v); M = np.array(e.matrix_world); return v.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]
    from mathutils.kdtree import KDTree
    low, near = {}, {}
    for f in range(0, s.n + 1, step):
        s.sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
        for i, (p, n, room, objs) in enumerate(getattr(s, 'planes', ())):
            for o in objs: d = float(((pts(o) - np.array(p)) @ np.array(n)).min()); low[i, o.name] = min(low.get((i, o.name), (9, 0)), (d, f))
        for i, (A, B, room) in enumerate(getattr(s, 'apart', ())):
            q = np.concatenate([pts(o) for o in B]); k = KDTree(len(q)); [k.insert(v, j) for j, v in enumerate(q)]; k.balance(); near[i] = min(near.get(i, (9, 0)), (min(k.find(v)[2] for o in A for v in pts(o)), f))
    for (i, n), (d, f) in low.items(): r = s.planes[i][2]; d < .05 and print('SHEET', n, f'{d * 1000:.1f} mm at', f, 'ok' if d >= r else 'FAULT')
    for i, (d, f) in near.items(): print('APART', s.apart[i][1][0].name, f'{d * 1000:.0f} mm at', f, 'ok' if d >= s.apart[i][2] else 'FAULT')


def main():
    A = sys.argv[1:]; t0 = time.time()
    if A[0] == 'jobs':
        L = []                                                                      # 20 runners: every shot in pieces of about the same length
        for k, (f, pl, n, _) in X.items():
            c = max(1, round((n + 1) / 48)); e = [round((n + 1) * i / c) for i in range(c + 1)]; L += [f'{k}{i} python3 -m city.rooms build {pl} /tmp/{pl}.blend && python3 actclip.py render {k} /tmp/{pl}.blend $OUT {e[i]} {e[i + 1] - 1} 1 720 40' for i in range(c)]
        print('\n'.join(L)); return
    name, blend = A[1], A[2]; fd = os.path.join(os.environ.get('TMPDIR', '/tmp'), f'faces_{name}_{os.getpid()}'); s = make(name, blend, fd if A[0] != 'gate' else None); print('built', round(time.time() - t0), 's', flush=True)
    if A[0] == 'gate':
        mv = getattr(s, 'moving', []); s.scene.gate(int(A[3]) if len(A) > 3 else 2, s.near(*mv)); s.sight(); extra(s, int(A[3]) if len(A) > 3 else 2); print('gate', round(time.time() - t0), 's'); return
    if A[0] == 'strip':
        from PIL import Image
        n = int(A[4]) if len(A) > 4 else 9; s.look(int(A[5]) if len(A) > 5 else 240, int(A[6]) if len(A) > 6 else 6); I = []
        for i in range(n): f = round(s.n * (i + .5) / n); s.sc.frame_set(f); p = f'{A[3]}.{i}.png'; s.sc.render.filepath = p; bpy.ops.render.render(write_still=True); I.append(Image.open(p).convert('RGB')); os.remove(p)
        c = 3 if n < 12 else 4; w, h = I[0].size; W_ = Image.new('RGB', (w * c, h * math.ceil(n / c))); [W_.paste(m, (i % c * w, i // c * h)) for i, m in enumerate(I)]; W_.save(A[3], quality=92); print('strip', round(time.time() - t0), 's'); return
    a, z, st, H, spp = [int(v) for v in A[4:9]] + [0, s.n, 1, 720, 48][len(A[4:9]):]; s.look(H, spp); os.makedirs(A[3], exist_ok=True)
    for f in range(a, min(z, s.n) + 1, st):
        p = os.path.join(A[3], f'f_{f:04d}.png')
        if os.path.exists(p): continue
        s.sc.frame_set(f); s.sc.render.filepath = p; t = time.time(); bpy.ops.render.render(write_still=True); f % 10 or print('frame', name, f, round(time.time() - t, 1), flush=True)


if __name__ == '__main__': main()
