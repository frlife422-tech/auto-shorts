"""Episodes: bodies that run, spin, roll and faint (starclip.free) inside the real places (actclip.Set), vertical 9:16, 24 fps.
An episode module defines its scenes with @shot(place, frames, mood) in story order and calls epi.main(). Commands:
python3 ep02.py gate <scene> <place.blend> [step]        planted shoes, floor, own body, furniture, other actors, what the camera sees
python3 ep02.py strip <scene> <place.blend> <out.jpg> [n] [height] [spp] [a z]
python3 ep02.py render <scene> <place.blend> <out_dir> [a z step height spp]
python3 ep02.py jobs [frames per runner] [height] [spp]  -> jobs/<episode>.txt"""
import json, math, os, sys, time
import bpy, numpy as np
from mathutils import Matrix, Vector
import actclip, acts, cast, figure_rig as rig, starclip
from actclip import shot
from city import kit

V, W, rad = 9 / 16, rig.W, math.radians


def lerp(K, f):
    """Eased value between keys [(frame, value)]."""
    if f <= K[0][0]: return K[0][1]
    for (a, u), (b, v) in zip(K, K[1:]):
        if f <= b: return u + (v - u) * acts.ease((f - a) / (b - a))
    return K[-1][1]


def lin(K, f): return float(np.interp(f, [k[0] for k in K], [k[1] for k in K]))


def hide(o, *keys):
    """keys = (frame, hidden?)"""
    for f, v in keys: o.hide_render = o.hide_viewport = v; o.keyframe_insert('hide_render', frame=f); o.keyframe_insert('hide_viewport', frame=f)


def variant(name, base, **k):
    """The same person in other clothes."""
    import faces
    cast.CAST[name] = dict(cast.CAST[base], **k)
    if base in faces.LOOK: faces.LOOK[name] = dict(faces.LOOK[base])
    return name


def put(o, a, bone, M):
    """A thing fixed to a body part: M in the space of rig.frame(bone)."""
    rig.up(); o.parent = a; o.parent_type = 'BONE'; o.parent_bone = bone; o.matrix_world = a.matrix_world @ rig.frame(a, bone) @ M; rig.up(); o['prop'] = 1; return o


def move(o, n, at, f0=0, s=None):
    """at(f) -> world matrix (None: hidden), keyed on every frame."""
    starclip.keyed(o, n, at, f0); return o


def body(s, key, seq, route, spec, lock=(), walk=None, flight=None, mark=(0, 0), hold=(), hook=None, thin=1, hits=(), t0=0, fluent=True):
    """An actor who may leave the floor, spin or lie down. route(f) in place coordinates (starclip.free); hold: names of hand props that stay.
    t0: the scene is a window of a longer performance that starts at frame t0 of it; route, spec, seq, lock and hits then count in the frames of the whole episode, so a pose goes through a cut untouched."""
    if t0: route, spec = (lambda q: lambda f: q(t0 + f))(route), (lambda q: lambda b_, f: q(b_, t0 + f))(spec); lock = [(x - t0, y - t0) for x, y in lock if y > t0 and x < t0 + s.n]; hits = [(x - t0, y) for x, y in hits if 0 <= x - t0 <= s.n]
    a = cast.build(key); [bpy.data.objects.remove(o) for o in list(a.children_recursive) if o.get('held') and not any(h in o['kind'] for h in hold) and o.name in bpy.data.objects]; hook and hook(a); b = rig.prepare(a); s.who.append(a)
    def R(f):
        r = dict(route(f)); p = s.at(r['x'], r['y']); r.update(x=p.x, y=p.y, yaw=r.get('yaw', 0) + s.rz, lift=r.get('air', 0), air=r.get('air', 0) + r.get('z', 0) + s.fz)
        if r.get('hands'): h = r['hands']; r['hands'] = lambda q, z: h(q, z + s.fz / a.scale.z)
        r['ground'] = s.fz
        return r
    if thin > 1: a['thin'] = thin; starclip.free(a, s.clips, -(-s.n // thin), [(int(q[0] / thin), q[1], q[2] * thin if not callable(q[2]) else q[2], *q[3:]) for q in seq], lambda f: R(f * thin), lambda b_, f: spec(b_, f * thin), (), s.fd_, fluent=False)          # people in the background: a key every `thin` frames
    else: starclip.free(a, s.clips, s.n, seq, R, spec, lock, s.fd_, walk, flight, hits, t0, fluent)
    s.loose.append((a, [(int(x), int(y)) for x, y in lock])); return a, b


def park(s, *actors):
    """Everything that is finished leaves the calculation (the room, actors already animated): each pose update then costs a fraction. make() brings it all back."""
    L = bpy.context.view_layer.layer_collection.children; s.parked = getattr(s, 'parked', set())
    if not actors:
        for l in L:
            if l.name not in ('cast', 'fx') and not l.exclude: l.exclude = True; s.parked.add(l.name)
        return
    c = bpy.data.collections.get('parked') or bpy.data.collections.new('parked')
    if c.name not in s.sc.collection.children: s.sc.collection.children.link(c)
    for a in actors:
        for o in [a, *a.children_recursive]:
            for q in list(o.users_collection): q.objects.unlink(o)
            c.objects.link(o)
    next(l for l in L if l.name == 'parked').exclude = True; s.parked.add('parked')


def unpark(s):
    for l in bpy.context.view_layer.layer_collection.children:
        if l.name in getattr(s, 'parked', ()): l.exclude = False
    rig.up()


def boneat(a, bone, f, p=(0, 0, 0)): bpy.context.scene.frame_set(f); return a.matrix_world @ rig.frame(a, bone) @ Vector(p)


def shake(s, *hits):
    """Camera shake after the fact: (frame, metres, frames). Call after s.camera."""
    c = s.cam; r = np.random.default_rng(4); sc = s.sc; P = {}
    for f in range(0, s.n + 1): sc.frame_set(f); P[f] = c.location.copy()
    for f in range(0, s.n + 1):
        d = sum(m * math.exp(-(f - h) / (L / 3)) * (h <= f < h + 2 * L) for h, m, L in hits)
        if d > .0004: c.location = P[f] + Vector((d * math.sin(f * 2.9), d * .3 * math.sin(f * 3.7 + 1), d * math.sin(f * 4.3 + 2))); c.keyframe_insert('location', frame=f)


def cuts(s, L, lens=26, stop=5.0):
    """L = [(first frame, pos, target, pos at the end, target at the end, focus point | None, lens)]: one camera per cut, eased move inside each."""
    K = []; F = []; Z = []
    for i, q in enumerate(L):
        f, p, t = q[:3]; e = (L[i + 1][0] if i + 1 < len(L) else s.n + 1) - 1; p1, t1 = (q[3] or p, q[4] or t) if len(q) > 4 else (p, t); K += [(f, p, t), (e, p1, t1)]; F.append((f, q[5] if len(q) > 5 and q[5] else None, t)); Z.append((f, e, q[6] if len(q) > 6 and q[6] else lens))
    def fo(f): q = [x for x in F if x[0] <= f][-1]; p = q[1] or q[2]; p = p(f) if callable(p) else p; return p if isinstance(p, Vector) else s.at(*p)
    s.camera(K, lens, fo, stop, V)
    for f, e, l in Z: [setattr(s.cam.data, 'lens', l) or s.cam.data.keyframe_insert('lens', frame=q) for q in (f, e)]
    s.cutf = [q[0] for q in L]


def frame_of(s, a, f):
    """Share of the frame (0..1) taken by the box of an object or actor, and where its middle is."""
    from bpy_extras.object_utils import world_to_camera_view as wcv
    s.sc.frame_set(f); O = [a] if a.type == 'MESH' else [o for o in a.children if o.type == 'MESH']; P = [wcv(s.sc, s.cam, o.matrix_world @ Vector(c)) for o in O for c in o.bound_box]; x, y = [p.x for p in P], [p.y for p in P]; return min(x), max(x), min(y), max(y), min(p.z for p in P)


def loosegate(s, step=2, solid=()):
    """The same questions acts.Scene.gate asks, for the bodies that fly and roll."""
    from city import folk
    sc = s.sc; bad = {}; kids = lambda a: [o for o in a.children if o.type == 'MESH' and not o.hide_render]
    def note(k, f, v): q = bad.setdefault(k, [0, f, f, v, f]); q[0] += 1; q[2] = f; q[4] = f if v > q[3] else q[4]; q[3] = max(q[3], v)
    lows = [(a, starclip.Low(a), lock) for a, lock in s.loose]; old = {}; swing = getattr(s, 'swing', []); solid = [o for o in solid if o not in swing]          # doors that move are measured where they are at each frame
    for f in range(0, s.n + 1, step):
        sc.frame_set(f); [folk._T.pop(n, None) for n in list(folk._T) if n not in {o.name for o in solid}]
        for a, low, lock in lows:
            if s.off.get(a.name) and s.off[a.name](f): continue
            z = low() - s.fz; z < -.012 and note((a.name, 'under the floor'), f, round(-z * 1000))
            for mm, part, into in acts.own_body(a): mm > 30 and note((a.name, part, 'inside', into), f, mm)
            O = list(solid) + swing + [o for b in s.who if b is not a and (b, ) and not (b.name < a.name and any(b is x for x, _, _ in lows)) for o in kids(b)]; skip = s.touch.get(a.name, ())
            for mm, part, thing, at in folk.crossings(a, O, .012): any(thing.startswith(t) for t in skip) or note((a.name, part.split('_', 1)[-1], thing), f, mm)
    for f in range(0, s.n + 1):
        sc.frame_set(f); rig.up()
        for a, _, lock in lows:
            c = rig.corners(a); p = old.get(a.name)
            if p is not None and any(x < f <= y for x, y in lock) and not (s.off.get(a.name) and s.off[a.name](f)):
                on = np.maximum(p[:, 2], c[:, 2]) - s.fz < .004
                if on.any(): v = float(np.hypot(*(c - p)[on, :2].T).max()) * 1000; v > 12 and note((a.name, 'shoe slides'), f, round(v))
            old[a.name] = c
    for k, (n, a_, z_, v, w_) in sorted(bad.items(), key=lambda q: -q[1][3])[:30]: print('  ', *k, f'{v} mm, {n} frames {a_}-{z_}, worst {w_}')
    print('LOOSE', 'PASS' if not bad else f'FAIL {len(bad)}', flush=True)


def make(name, blend, fd):
    f, place, n, mood = actclip.X[name]; s = actclip.Set(place, blend, n, mood, fd); s.fd_ = fd; s.loose = []; s.touch = {}; s.fz = s.o.z; s.asp = V; s.moving = []; f(s); unpark(s); return s


def reopen(name, path, mod):
    """A saved film: the acting is already in it, only the cameras are set again (from the shot list as it is now)."""
    s = actclip.Set.__new__(actclip.Set); bpy.ops.wm.open_mainfile(filepath=path); s.sc = bpy.context.scene; d = json.loads(s.sc['film']); s.place = actclip.X[name][1]; s.t0, s.n, s.fz, s.asp = d['t0'], d['n'], d['fz'], d['asp']; s.film = True
    if d['tip']: s.tip = Vector(d['tip'])
    mod.cameras(s); return s


def size(s, H, spp):
    """Picture size and samples; a saved film has its light set already."""
    if not getattr(s, 'film', False): return s.look(H, spp)
    s.sc.cycles.samples = spp; s.sc.render.resolution_y = H; s.sc.render.resolution_x = int(H * s.asp) // 2 * 2
    if os.environ.get('THREADS'): s.sc.render.threads_mode = 'FIXED'; s.sc.render.threads = int(os.environ['THREADS'])


def main(ep):
    A = sys.argv[1:]; t0 = time.time(); names = [k for k, v in actclip.X.items() if v[0].__module__ in ('__main__', ep)]
    if A[0] == 'jobs':
        q, H, spp = (int(v) for v in (A[1:] + ['40', '960', '20'][len(A) - 1:])); L = []
        for k in names:
            _, pl, n, _ = actclip.X[k]; c = max(1, round(n / q)); e = [round(n * i / c) for i in range(c + 1)]; L += [f'{k}{i:02d} python3 -m city.rooms build {pl} /tmp/{pl}.blend && python3 {ep}.py render {k} /tmp/{pl}.blend $OUT {e[i]} {e[i + 1] - 1} 1 {H} {spp}' for i in range(c)]
        open(f'jobs/{ep}.txt', 'w').write('\n'.join(L) + '\n'); print(len(L), 'jobs,', sum(actclip.X[k][2] for k in names), 'frames'); return
    if A[0] == 'parts':                                                            # one performance, rendered in pieces that begin and end on a cut
        most, H, spp = (int(v) for v in (A[1:] + ['95', '960', '16'][len(A) - 1:])); m = sys.modules['__main__']; name = names[0]; _, pl, n, _ = actclip.X[name]; C = [q[0] for q in m.SHOTS] + [n]; P = [[0, 0]]
        for a, z in zip(C, C[1:]): P[-1][1] - P[-1][0] and z - P[-1][0] > most and P.append([a, a]); P[-1][1] = z
        open(f'jobs/{ep}.txt', 'w').write(''.join(f'{name}{i:02d} python3 -m city.rooms build {pl} /tmp/{pl}.blend && python3 {ep}.py part {name} /tmp/{pl}.blend $OUT {a} {z - 1} {H} {spp}\n' for i, (a, z) in enumerate(P))); print(len(P), 'parts', P); return
    if A[0] == 'part':                                                             # frames A..Z of the whole; the springs get two seconds to settle before the first one
        a, z, H, spp = (int(v) for v in A[4:8]); t = max(0, a - 48); os.environ['WIN'] = f'{t}:{z + 1}'; s = make(A[1], A[2], os.path.join(os.environ.get('TMPDIR', '/tmp'), f'faces_{os.getpid()}')); s.film = False; size(s, H, spp); os.makedirs(A[3], exist_ok=True); st = int(A[8]) if len(A) > 8 else 1; print('built', round(time.time() - t0), 's', flush=True)
        for f in range(a, z + 1, st): s.sc.frame_set(f - t); s.sc.render.filepath = os.path.join(A[3], f'f_{f:04d}.png'); bpy.ops.render.render(write_still=True)
        print('part', a, z, round(time.time() - t0), 's'); return
    if A[0] in ('strip', 'render') and A[2].endswith('.film.blend'): s = reopen(A[1], A[2], sys.modules['__main__']); n = s.n
    else:
        name, blend = A[1], A[2]; fd = os.path.join(os.environ.get('TMPDIR', '/tmp'), f'faces_{name}_{os.getpid()}'); s = make(name, blend, fd if A[0] != 'gate' else None); print('built', name, round(time.time() - t0), 's', flush=True); n = s.n; s.film = False
    name = A[1]
    if A[0] == 'save':                                                             # the performance once, to be filmed as often as needed
        s.look(960, 16); s.sc['film'] = json.dumps(dict(t0=getattr(s, 't0', 0), n=s.n, fz=s.fz, asp=s.asp, tip=list(getattr(s, 'tip', ()))))
        bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(A[3]), compress=False); print('saved', A[3], round(time.time() - t0), 's'); return
    if A[0] == 'gate':
        st = int(A[3]) if len(A) > 3 else 3; near = s.near(*s.moving); s.scene.A and s.scene.gate(st, near); s.loose and loosegate(s, st, near); s.sight(); actclip.extra(s, st); [print('CHECK', *c(s)) for c in getattr(s, 'checks', [])]; print('gate', round(time.time() - t0), 's'); return
    if A[0] == 'strip':
        from PIL import Image, ImageDraw
        k, H, spp = (int(v) for v in (A[4:7] + ['10', '480', '6'][len(A[4:7]):])); a, z = (int(A[7]), int(A[8])) if len(A) > 8 else (0, n - 1); size(s, H, spp); I = []
        for i in range(k):
            f = round(a + (z - a) * i / max(1, k - 1)); s.sc.frame_set(f); p = f'{A[3]}.{i}.png'; s.sc.render.filepath = p; bpy.ops.render.render(write_still=True); m = Image.open(p).convert('RGB'); ImageDraw.Draw(m).text((5, 3), str(f), fill=(255, 255, 0)); I.append(m)
        c = min(k, 6 if k > 5 else k); w, h = I[0].size; S = Image.new('RGB', (w * c, h * math.ceil(k / c))); [S.paste(m, (i % c * w, i // c * h)) for i, m in enumerate(I)]; S.save(A[3], quality=90); print('strip', round(time.time() - t0), 's'); return
    a, z, st, H, spp = [int(v) for v in A[4:9]] + [0, n - 1, 1, 960, 20][len(A[4:9]):]; size(s, H, spp); os.makedirs(A[3], exist_ok=True)
    for f in range(a, min(z, n) + 1, st):
        p = os.path.join(A[3], f'f_{f:04d}.png')
        if os.path.exists(p): continue
        s.sc.frame_set(f); s.sc.render.filepath = p; t = time.time(); bpy.ops.render.render(write_still=True); f % 10 or print('frame', name, f, round(time.time() - t, 1), flush=True)
