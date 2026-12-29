"""Reusable effects, all driven by plain keys on the frame range they are given, always the same for the same seed.
steam, hot (food smoke), dust (falls, landings, braking), crumbs, splinters, sparks, glint, stars (dizzy), splash, rain_ground, sweat, confetti, ripple (screen), beam (projector), spotlight, flour.
Every function takes world metres and frames and returns the objects it made; they live in the collection 'fx' and carry o['fx'].
python3 effects.py sheet <out.jpg>      one row per effect, five moments each"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
from mathutils import Matrix, Vector
from city import kit
import figure
from figure import surf
FPS = 24; G = 9.81; HEX = lambda h: tuple((((h >> s) & 255) / 255) ** 2.2 for s in (16, 8, 0))


# ------------------------------------------------------------------ materials
def soft(name, col, dens=.5, glow=.25, grain=2.2, edge=1.6):
    """A puff without volumetrics: a ball that fades to nothing towards its outline, broken up by noise; its own fade is the alpha of the object colour."""
    n = f'fx_{name}'
    if n in bpy.data.materials: return bpy.data.materials[n]
    m = bpy.data.materials.new(n); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; N.clear(); out = N.new('ShaderNodeOutputMaterial'); lw = N.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value = .5; oi = N.new('ShaderNodeObjectInfo'); tc = N.new('ShaderNodeTexCoord')
    shift = N.new('ShaderNodeVectorMath'); shift.operation = 'ADD'; L.new(tc.outputs['Object'], shift.inputs[0]); sc = N.new('ShaderNodeVectorMath'); sc.operation = 'SCALE'; sc.inputs[0].default_value = (17, 31, 47); L.new(oi.outputs['Random'], sc.inputs['Scale']); L.new(sc.outputs[0], shift.inputs[1])
    core = kit._math(nt, 'POWER', kit._math(nt, 'SUBTRACT', 1.0, lw.outputs['Facing']), edge); no = kit._smooth(nt, kit._noise(nt, grain, 4, .55, shift.outputs[0]), .30, .68); a = kit._math(nt, 'MULTIPLY', kit._math(nt, 'MULTIPLY', kit._math(nt, 'MULTIPLY', core, no), dens), oi.outputs['Alpha'], clamp=True)
    d = N.new('ShaderNodeBsdfDiffuse'); d.inputs[0].default_value = (*col, 1); t = N.new('ShaderNodeBsdfTranslucent'); t.inputs[0].default_value = (*col, 1); e = N.new('ShaderNodeEmission'); e.inputs[0].default_value = (*col, 1); e.inputs[1].default_value = glow
    s1 = N.new('ShaderNodeMixShader'); L.new(d.outputs[0], s1.inputs[1]); L.new(t.outputs[0], s1.inputs[2]); s2 = N.new('ShaderNodeAddShader'); L.new(s1.outputs[0], s2.inputs[0]); L.new(e.outputs[0], s2.inputs[1]); tr = N.new('ShaderNodeBsdfTransparent'); mx = N.new('ShaderNodeMixShader'); L.new(a, mx.inputs[0]); L.new(tr.outputs[0], mx.inputs[1]); L.new(s2.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], out.inputs[0]); return m


def lit(col, k=6.0): return surf(col, .4, emit=k)


# ------------------------------------------------------------------ meshes (one copy each) and keys
def mesh(kind, m):
    n = f'fxm_{kind}_{m.name}'
    if n in bpy.data.meshes: return bpy.data.meshes[n]
    b = kit.Batch('fxtmp'); rng = random.Random(4)
    if kind == 'ball': b.ball((0, 0, 0), 1.0, m, 20, 14)
    elif kind == 'drop': b.lathe((0, 0, 0), [(.0, -1), (.62, -.72), (.86, -.2), (.70, .35), (.30, 1.0), (.0, 1.55)], m, 12)
    elif kind == 'chunk': b.prism([(math.cos(a) * rng.uniform(.6, 1.1), math.sin(a) * rng.uniform(.6, 1.1)) for a in np.linspace(0, 2 * math.pi, 7)[:-1]], -.45, .45, m)
    elif kind == 'chip': b.prism([(-1, -.16), (-.2, -.24), (1.1, -.04), (.3, .20), (-.8, .16)], -.07, .07, m)
    elif kind == 'pop': [b.ball((.55 * math.cos(q), .55 * math.sin(q), .25 * math.sin(2 * q)), .62, m, 10, 7) for q in (0, 1.6, 3.1, 4.7)]; b.ball((0, 0, .45), .60, m, 10, 7)
    elif kind == 'ring': b.torus((0, 0, 0), 1.0, .022, m, 40, 6)
    elif kind == 'paper': b.box((0, 0, 0), (1.5, 1, .02), m, 0)
    elif kind == 'glint': b.prism([(math.cos(i * math.pi / 4) * (1 if i % 2 == 0 else .13), math.sin(i * math.pi / 4) * (1 if i % 2 == 0 else .13)) for i in range(8)], -.02, .02, m)
    elif kind == 'star': b.prism([(math.cos(math.pi / 2 + i * math.pi / 5) * (1 if i % 2 == 0 else .46), math.sin(math.pi / 2 + i * math.pi / 5) * (1 if i % 2 == 0 else .46)) for i in range(10)], -.14, .14, m)
    elif kind == 'streak': b.lathe((0, 0, 0), [(0, -1), (.05, 0), (0, 1)], m, 6)
    o = b.done(coll='fx'); me = o.data; me.name = n; me.use_fake_user = True
    if kind in ('ball', 'drop', 'ring', 'pop'): me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    bpy.data.objects.remove(o); return me


def spawn(kind, m, tag): o = bpy.data.objects.new('fx_' + tag, mesh(kind, m)); kit.coll('fx').objects.link(o); o['fx'] = tag; o.rotation_mode = 'QUATERNION'; return o


def bake(o, f0, f1, at, life):
    """at(t seconds since birth) -> (location, scale (number or 3), rotation quaternion or None, alpha). Hidden outside its life."""
    b, e = life; o.hide_render = True; q0 = None
    for f in (b - 1, b, e + 1): o.hide_render = f != b; o.keyframe_insert('hide_render', frame=f)
    for f in range(max(f0, b), min(f1, e) + 1):
        p, s, q, a = at((f - b) / FPS); o.location = p; o.scale = (s,) * 3 if isinstance(s, (int, float)) else s; o.color = (1, 1, 1, a); o.keyframe_insert('location', frame=f); o.keyframe_insert('scale', frame=f); o.keyframe_insert('color', index=3, frame=f)
        if q is not None: q = -q if q0 is not None and q0.dot(q) < 0 else q; q0 = q; o.rotation_quaternion = q; o.keyframe_insert('rotation_quaternion', frame=f)
    return o


up_ease = lambda x: 1 - (1 - min(1, max(0, x))) ** 3


def _q(r): return Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1))).normalized().rotation_difference(Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1))).normalized())


def _spin(q, ax, w, t): from mathutils import Quaternion; return Quaternion(ax, w * t) @ q


# ------------------------------------------------------------------ warm and wet things
def steam(at, f0, f1, size=.05, col=(1, 1, 1), dens=.62, rate=8.0, rise=.20, life=1.7, seed=1, tag='steam', name='steam', glow=.30, drift=(0, 0)):
    """Curling steam. at = (x, y, z) or a function frame -> point (a cup in a moving hand: each puff is born where the cup is, then hangs in the air). size = radius of the mouth. drift = m/s sideways: keeps the plume off a face that bends over it."""
    r = random.Random(seed); pos = at if callable(at) else (lambda f, p=Vector(at): p); m = soft(name, col, dens, glow, 1.9, 2.3); O = []; L = int(life * FPS); t = f0 - L
    while t < f1:
        b = int(t); p0 = Vector(pos(max(f0, b))); a0 = r.uniform(0, 6.28); d = size * .55 * math.sqrt(r.random()); k = r.uniform(.85, 1.2); ph = r.uniform(0, 6.28); big = r.uniform(.8, 1.15)
        def go(s, p0=p0, a0=a0, d=d, k=k, ph=ph, big=big): u = s / life; w = size * (.25 + 1.1 * u); return p0 + Vector((math.cos(a0) * d + w * math.sin(ph + 4.2 * u) + drift[0] * s * min(1, 3 * u), math.sin(a0) * d + w * .7 * math.cos(ph * 1.7 + 3.6 * u) + drift[1] * s * min(1, 3 * u), rise * k * s * (1 + .25 * u))), (size * big * (.45 + 1.15 * u), size * big * (.45 + 1.15 * u), size * big * (.70 + 1.8 * u)), None, min(1, u / .14) * (1 - u) ** 1.3
        O.append(bake(spawn('ball', m, tag), f0, f1, go, (b, b + L))); t += FPS / rate * r.uniform(.8, 1.2)
    return O


def hot(at, f0, f1, size=.09, seed=2, **k): return steam(at, f0, f1, size, (1, .97, .92), .62, 10.0, .26, 1.9, seed, 'hot', 'hot', .34, **k)


def dust(at, f, power=1.0, col=0xcdbb9f, n=None, seed=3, direction=None, tag='dust'):
    """Ring of puffs that rolls out from a landing (power 1 = Brutus lands, .25 = a braking shoe). direction = (x, y): blown that way only."""
    r = random.Random(seed); P = Vector(at); n = n or int(12 + 18 * power); O = []; m = soft(f'dust{col:x}', HEX(col), 1.25, .06, 2.0, 1.7)
    for i in range(n):
        a = 2 * math.pi * (i + r.uniform(-.35, .35)) / n if direction is None else math.atan2(direction[1], direction[0]) + r.uniform(-.8, .8); far = power * r.uniform(.35, .85); h = power * r.uniform(.05, .26); s0 = r.uniform(.09, .17) * (.45 + .55 * power); L = r.uniform(.9, 1.5) * (.7 + .3 * power); c, s_ = math.cos(a), math.sin(a)
        def go(s, c=c, s_=s_, far=far, h=h, s0=s0, L=L): u = s / L; e = up_ease(u * 1.15); z = s0 * (.55 + .8 * e) + h * e; return P + Vector((c * far * (.18 + .82 * e), s_ * far * (.18 + .82 * e), z)), (s0 * (.7 + 1.7 * e), s0 * (.7 + 1.7 * e), s0 * (.55 + 1.35 * e)), None, min(1, .55 + u / .10) * (1 - u) ** 1.1
        O.append(bake(spawn('ball', m, tag), f, f + 60, go, (f, f + int(L * FPS))))
    return O


def flour(at, f, power=.7, seed=4): return dust(at, f, power, 0xfffaf0, seed=seed, tag='flour') + dust(Vector(at) + Vector((0, 0, .12 * power)), f + 1, power * .7, 0xfffaf0, seed=seed + 1, tag='flour')


# ------------------------------------------------------------------ solid bits: thrown, they bounce, tumble and come to rest on the floor
def scatter(at, f, f1, kind, cols, n, size, speed=1.6, up=1.6, floor=0.0, seed=5, direction=None, spread=3.15, bounce=.32, tag='bits', stay=True, drag=.6):
    r = random.Random(seed); O = []; dt = 1 / (FPS * 4)
    for i in range(n):
        m = surf(cols[i % len(cols)], .7); s = size * r.uniform(.55, 1.25); a = (math.atan2(direction[1], direction[0]) if direction else 0) + r.uniform(-spread, spread); v = Vector((math.cos(a), math.sin(a), 0)) * speed * r.uniform(.25, 1.0); v.z = up * r.uniform(.45, 1.15); p = Vector(at) + Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, .6))) * size * .8; q = _q(r); ax = Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1))).normalized(); w = r.uniform(8, 22); path = []; low = floor + s * .42; ang = 0.0; still = False
        for k in range((f1 - f + 1) * 4):
            if k % 4 == 0: path.append((p.copy(), _spin(q, ax, 1, ang)))
            if still: continue
            v.z -= G * dt; v *= 1 - drag * dt; p += v * dt; ang += w * dt
            if p.z < low:
                p.z = low
                if abs(v.z) < .35: still = Vector((v.x, v.y)).length < .15; v = Vector((v.x * .72, v.y * .72, 0)); w *= .6
                else: v = Vector((v.x * .62, v.y * .62, -v.z * bounce)); w *= .7
        end = (f1 - f) / FPS
        def go(t, path=path, s=s): k = min(len(path) - 1, int(round(t * FPS))); return path[k][0], s if stay else s * max(.001, min(1, (end - t) * 4)), path[k][1], 1.0
        O.append(bake(spawn(kind, m, tag), f, f1, go, (f, f1)))
    return O


def crumbs(at, f, f1, cols=(0xc98a45, 0xe3b26b, 0x9a5a26), n=16, size=.010, floor=0.0, seed=6, **k): return scatter(at, f, f1, 'chunk', cols, n, size, k.pop('speed', .55), k.pop('up', .7), floor, seed, tag='crumbs', **k)


def splinters(at, f, f1, cols=(0xb07a43, 0xd9a86a, 0x7d4f27), n=22, size=.055, floor=0.0, seed=7, **k): return scatter(at, f, f1, 'chip', cols, n, size, k.pop('speed', 2.4), k.pop('up', 2.6), floor, seed, tag='splinters', **k) + dust(at, f, .35, 0xcbb089, 8, seed)


def confetti(at, f, f1, n=90, size=.034, floor=0.0, seed=8, cols=(0xff4d6d, 0xffc300, 0x3a86ff, 0x2ec4b6, 0xb388eb), up=4.2, speed=1.6):
    r = random.Random(seed); O = []
    for i in range(n):
        m = surf(cols[i % len(cols)], .5); a = r.uniform(0, 6.28); v = speed * r.uniform(.2, 1); vz = up * r.uniform(.6, 1.1); q = _q(r); ax = Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1))).normalized(); w = r.uniform(5, 13); ph = r.uniform(0, 6.28); P = Vector(at); vt = r.uniform(.55, .95); t0 = vz / 6.0; top = vz * t0 * .5; low = floor + .004
        def go(t, a=a, v=v, vz=vz, q=q, ax=ax, w=w, ph=ph, vt=vt, t0=t0, top=top):
            z = P.z + (vz * t - 3.0 * t * t if t < t0 else top - vt * (t - t0) + vt * .25 * (1 - math.exp(-4 * (t - t0)))); T = t if z > low else t0 + (P.z + top - low) / vt; d = v * (1 - math.exp(-2.2 * T)) / 2.2 * 1.6; s = .05 * math.sin(ph + 5 * T); return Vector((P.x + math.cos(a) * d + s, P.y + math.sin(a) * d + s, max(low, z))), size, _spin(q, ax, w, T), 1.0
        O.append(bake(spawn('paper', m, 'confetti'), f, f1, go, (f, f1)))
    return O


# ------------------------------------------------------------------ comic light
def facing(n):
    """Quaternion that lays the XY plane of a flat sign square to the direction n (towards the camera)."""
    return Vector((0, 0, 1)).rotation_difference(Vector(n).normalized())


def sparks(at, f, power=1.0, n=14, cols=(0xffd23f, 0xff8c1a, 0xfff3c4), view=(0, -1, .1), seed=9):
    """Impact flash: streaks shoot out along a fan square to the camera, plus a white star that lives three frames."""
    from mathutils import Quaternion
    r = random.Random(seed); O = []; P = Vector(at); Q = facing(view); L = .30 + .12 * power
    for i in range(n):
        a = 2 * math.pi * (i + r.uniform(-.3, .3)) / n; d = Q @ Vector((math.cos(a), math.sin(a), r.uniform(-.25, .25))); far = power * r.uniform(.22, .52); ln = power * r.uniform(.05, .11); q = Vector((0, 0, 1)).rotation_difference(d); L_ = L * r.uniform(.7, 1)
        def go(t, d=d, far=far, ln=ln, q=q, L_=L_): u = t / L_; e = up_ease(u); s = ln * (1 - u) ** .7 + .001; return P + d * (.05 * power + far * e) - Vector((0, 0, .5 * G * t * t * .25)), (s * .9, s * .9, s), q, 1.0
        O.append(bake(spawn('streak', lit(cols[i % len(cols)], 2.6), 'sparks'), f, f + 20, go, (f, f + int(L_ * FPS))))
    O.append(bake(spawn('glint', lit(0xfff0b0, 5), 'sparks'), f, f + 5, lambda t: (P, power * .26 * (.5, 1.0, .8, .45, .15, .01)[min(5, int(round(t * FPS)))], Quaternion(Vector(view).normalized(), t * 4) @ Q, 1.0), (f, f + 4))); return O


def glint(at, f, size=.10, view=(0, -1, .1), col=0xffffff, beats=1, gap=16):
    """Four-pointed twinkle on something shiny; at may be a function frame -> point."""
    from mathutils import Quaternion
    pos = at if callable(at) else (lambda g, p=Vector(at): p); Q = facing(view); n = Vector(view).normalized(); O = []; K = (.12, .55, 1.0, .92, .70, .46, .26, .12, .02)
    for b in range(beats): fb = f + b * gap; O.append(bake(spawn('glint', lit(col, 10), 'glint'), fb, fb + 9, lambda t, fb=fb: (Vector(pos(fb + int(round(t * FPS)))) + n * .012, size * K[min(8, int(round(t * FPS)))], Quaternion(n, t * 2.4) @ Q, 1.0), (fb, fb + 8)))
    return O


def stars(head, f0, f1, r=.30, n=4, size=.055, view=(0, -1, .1)):
    """Dizzy stars that circle a head. head = function frame -> point over the head."""
    from mathutils import Quaternion
    pos = head if callable(head) else (lambda g, p=Vector(head): p); O = []; Q = Matrix(((1, 0, 0), (0, 0, -1), (0, 1, 0))).to_quaternion()
    for i in range(n):
        def go(t, i=i): a = 2 * math.pi * i / n + t * 5.2; g = f0 + int(round(t * FPS)); k = min(1, t * 6, (f1 - g) / FPS * 6 + .01); return Vector(pos(g)) + Vector((math.cos(a) * r, math.sin(a) * r * .8, .02 * math.sin(3 * a))), size * k, Quaternion((0, 0, 1), a * .5) @ Q, 1.0
        O.append(bake(spawn('star', lit(0xffc21a, .9), 'stars'), f0, f1, go, (f0, f1)))
    return O


# ------------------------------------------------------------------ water
def water(): return surf(0xd8efff, .04, coat=1.0, alpha=.55, emit=.12)


def splash(at, f, power=.12, n=7, seed=10, tag='splash'):
    """One drop hits the ground: a flat ring that widens and a small crown of droplets. power = reach in metres (.1 rain, .5 a foot in a puddle)."""
    r = random.Random(seed); P = Vector(at); m = water(); L = .20 + .5 * power; O = [bake(spawn('ring', m, tag), f, f + 30, lambda t: (P + Vector((0, 0, .004)), (power * (.25 + .85 * up_ease(t / (L * 1.4))),) * 2 + (power * .5 * max(.02, 1 - t / (L * 1.4)),), None, 1.0), (f, f + int(L * 1.4 * FPS)))]
    for i in range(n):
        a = 2 * math.pi * (i + r.uniform(-.3, .3)) / n; T = L * r.uniform(.8, 1.15); vz = G * T / 2; d = power * r.uniform(.5, 1.0); s = power * r.uniform(.05, .11) * (1 if power < .2 else .6); c, s_ = math.cos(a), math.sin(a)
        def go(t, c=c, s_=s_, d=d, T=T, vz=vz, s=s): v = Vector((c * d / T, s_ * d / T, vz - G * t)); return P + Vector((c * d * t / T, s_ * d * t / T, max(.003, vz * t - G * t * t / 2))), (s, s, s * 1.25), Vector((0, 0, -1)).rotation_difference(v), 1.0
        O.append(bake(spawn('drop', m, tag), f, f + 40, go, (f, f + max(1, int(T * FPS)))))
    return O


def rain_ground(area, f0, f1, density=2.2, power=.085, seed=11, height=lambda x, y: 0.0, crowns=.35):
    """Rain hitting the ground: density = hits per square metre and second. area = (x0, y0, x1, y1). Rings everywhere, crowns on a share of them (keep the area to what the camera sees near)."""
    r = random.Random(seed); x0, y0, x1, y1 = area; N = int(density * (x1 - x0) * (y1 - y0) * (f1 - f0) / FPS); O = []
    for i in range(N): x, y = r.uniform(x0, x1), r.uniform(y0, y1); O += splash((x, y, height(x, y)), r.randrange(f0 - 5, f1), power * r.uniform(.7, 1.25), 5 if r.random() < crowns else 0, seed * 1000 + i, 'rain')
    return O


def sweat(head, f, side=1, n=3, size=.026, view=(0, -1, .1)):
    """Comic drops that jump off a forehead. head = point or function frame -> point."""
    pos = head if callable(head) else (lambda g, p=Vector(head): p); O = []; m = surf(0x8fd3ff, .05, coat=1.0, emit=.25)
    for i in range(n):
        P = Vector(pos(f + 2 * i)); a = math.radians(38 + 24 * i); v = Vector((side * math.cos(a), -.12, math.sin(a))) * (1.0 + .12 * i)
        def go(t, P=P, v=v): w = v - Vector((0, 0, 3.2 * t)); u = t / .55; return P + v * t - Vector((0, 0, 1.6 * t * t)), size * min(1, t * 14 + .2) * (1 if u < .75 else max(.01, (1 - u) * 4)), Vector((0, 0, -1)).rotation_difference(w), 1.0
        O.append(bake(spawn('drop', m, 'sweat'), f + 2 * i, f + 2 * i + 14, go, (f + 2 * i, f + 2 * i + 12)))
    return O


# ------------------------------------------------------------------ show light
def beam(src, dst, r0=.05, r1=.8, col=(1, .95, .82), k=1.6, flicker=None, motes=26, f0=1, f1=48, seed=12, tag='beam'):
    """Projector or spotlight beam: a light cone of its own (cheap, no fog in the room), brighter near the lamp, with dust that drifts through it."""
    A, B = Vector(src), Vector(dst); d = B - A; Ln = d.length; n = f'fx_beam_{tag}'; m = bpy.data.materials.new(n); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; N.clear(); out = N.new('ShaderNodeOutputMaterial'); z = N.new('ShaderNodeSeparateXYZ'); tc = N.new('ShaderNodeTexCoord'); L.new(tc.outputs['Object'], z.inputs[0])
    lw = N.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value = .5; u = kit._math(nt, 'DIVIDE', z.outputs[2], Ln); fall = kit._math(nt, 'POWER', kit._math(nt, 'SUBTRACT', 1.0, kit._math(nt, 'MULTIPLY', u, .92)), 1.5); core = kit._math(nt, 'POWER', kit._math(nt, 'SUBTRACT', 1.0, lw.outputs['Facing']), 1.8); st = kit._noise(nt, 7.0, 2, .5, tc.outputs['Normal'])
    a = kit._math(nt, 'MULTIPLY', kit._math(nt, 'MULTIPLY', kit._math(nt, 'MULTIPLY', fall, core), .20), kit._math(nt, 'ADD', st, .5), clamp=True); e = N.new('ShaderNodeEmission'); e.inputs[0].default_value = (*col, 1); e.inputs[1].default_value = k; tr = N.new('ShaderNodeBsdfTransparent'); mx = N.new('ShaderNodeMixShader'); L.new(a, mx.inputs[0]); L.new(tr.outputs[0], mx.inputs[1]); L.new(e.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], out.inputs[0])
    if flicker:
        r = random.Random(seed)
        for f in range(f0, f1 + 1, 2): e.inputs[1].default_value = k * (1 + flicker * r.uniform(-1, 1)); e.inputs[1].keyframe_insert('default_value', frame=f)
    b = kit.Batch('beam'); b.lathe((0, 0, 0), [(r0, 0), (r1, Ln)], m, 48); o = b.done(coll='fx'); o['fx'] = tag; o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons)); R = Vector((0, 0, 1)).rotation_difference(d); o.matrix_world = Matrix.Translation(A) @ R.to_matrix().to_4x4(); o.visible_shadow = False; O = [o]; r = random.Random(seed); mm = lit(0xfff2d0, 1.6)
    for i in range(motes):
        u0 = r.uniform(.08, .95); a0 = r.uniform(0, 6.28); q = .8 * math.sqrt(r.random()) * (r0 + (r1 - r0) * u0); s = r.uniform(.0014, .0034); vx, vz, ph = r.uniform(-.03, .03), r.uniform(-.02, .035), r.uniform(0, 6.28)
        O.append(bake(spawn('ball', mm, tag), f0, f1, lambda t, u0=u0, a0=a0, q=q, s=s, vx=vx, vz=vz, ph=ph: (A + R @ Vector((math.cos(a0) * q, math.sin(a0) * q, u0 * Ln)) + Vector((vx * t + .02 * math.sin(ph + t), .015 * math.cos(ph + t * 1.3), vz * t)), s, None, 1.0), (f0, f1)))
    return O


def spotlight(src, dst, r=.9, watts=700, col=(1, .93, .80), f0=1, f1=48, follow=None):
    """Theatre spot: real light with a crisp pool plus its visible beam. follow = function frame -> point on the floor (keys every second frame)."""
    A, B = Vector(src), Vector(dst); L_ = bpy.data.lights.new('fx_spot', 'SPOT'); L_.energy = watts; L_.color = col; L_.spot_size = 2 * math.atan2(r, (B - A).length); L_.spot_blend = .12; L_.shadow_soft_size = .04; o = bpy.data.objects.new('fx_spot', L_); kit.coll('fx').objects.link(o); o['fx'] = 'spot'; o.rotation_mode = 'QUATERNION'; o.location = A; O = [o] + beam(A, B, .07, r * .98, col, 1.1, None, 18, f0, f1, tag='spot'); cone = O[1]; cone.rotation_mode = 'QUATERNION'; Ln = (B - A).length
    for f in (range(f0, f1 + 1, 2) if follow else (f0,)):
        d = Vector(follow(f)) - A if follow else B - A; o.rotation_quaternion = Vector((0, 0, -1)).rotation_difference(d); cone.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d); cone.location = A; cone.scale = (1, 1, d.length / Ln)
        if follow: o.keyframe_insert('rotation_quaternion', frame=f); cone.keyframe_insert('rotation_quaternion', frame=f); cone.keyframe_insert('scale', frame=f)
    return O


def ripple(image, centre, width, height, f, f1, hit=(0, 0), normal=(0, -1, 0), amp=.035, speed=.9, glow=1.6, more=(), push=()):
    """Screen that behaves like water: waves run out from the point that is touched (hit, metres from the middle of the screen) and calm down. image = bpy image, or a colour. more = further touches (frame, x, y, amp); push = (first, last, x, y, height, width): the skin swells out where something presses from behind, and lets go at `last`."""
    nx, ny = 160, max(24, int(160 * height / width)); V = [(width * (i / nx - .5), height * (j / ny - .5), 0) for j in range(ny + 1) for i in range(nx + 1)]; F = [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(ny) for i in range(nx)]; me = bpy.data.meshes.new('fx_ripple'); me.from_pydata(V, [], F); me.polygons.foreach_set('use_smooth', [True] * len(F)); uv = me.uv_layers.new(name='uv'); vi = np.empty(len(me.loops), int); me.loops.foreach_get('vertex_index', vi); uv.data.foreach_set('uv', np.array([(v[0] / width + .5, v[1] / height + .5) for v in V])[vi].ravel())
    m = bpy.data.materials.new('fx_ripple'); m.use_nodes = True; nt = m.node_tree; p = nt.nodes['Principled BSDF']; p.inputs['Roughness'].default_value = .07; p.inputs['Coat Weight'].default_value = 1; p.inputs['Emission Strength'].default_value = glow; p.inputs['Base Color'].default_value = (.02, .02, .03, 1)
    if isinstance(image, (int, tuple)): p.inputs['Emission Color'].default_value = (*(HEX(image) if isinstance(image, int) else image), 1)
    else: t = nt.nodes.new('ShaderNodeTexImage'); t.image = image; nt.links.new(t.outputs[0], p.inputs['Emission Color'])
    me.materials.append(m); o = bpy.data.objects.new('fx_ripple', me); kit.coll('fx').objects.link(o); o['fx'] = 'ripple'; n = Vector(normal).normalized(); x = Vector((0, 0, 1)).cross(n).normalized(); o.matrix_world = Matrix.Translation(Vector(centre)) @ Matrix((x, n.cross(x), n)).transposed().to_4x4(); P = np.array(V); D = np.hypot(P[:, 0] - hit[0], P[:, 1] - hit[1]); edge = np.clip(np.minimum(width / 2 - abs(P[:, 0]), height / 2 - abs(P[:, 1])) / (.12 * min(width, height)), 0, 1); lam = max(.12, height * .14); o.shape_key_add(name='flat')
    for g in range(f, f1 + 1):                                                     # exact wave per frame, one shape key each: the picture bends and the highlights run
        t = (g - f) / FPS; fr = speed * t; z = amp * math.exp(-1.6 * t) * np.sin(2 * math.pi * (D - fr) / lam) * np.exp(-((D - fr) / (lam * 1.6)) ** 2) * edge + amp * .8 * math.exp(-2.4 * t) * math.cos(11 * t) * np.exp(-(D / (lam * .9)) ** 2) * edge
        for f2, x2, y2, a2 in more:
            if g > f2: t2 = (g - f2) / FPS; D2 = np.hypot(P[:, 0] - x2, P[:, 1] - y2); z = z + a2 * math.exp(-1.6 * t2) * np.sin(2 * math.pi * (D2 - speed * t2) / lam) * np.exp(-((D2 - speed * t2) / (lam * 1.6)) ** 2) * edge
        for f2, f3, x2, y2, h2, w2 in push:
            u = min(1, max(0, (g - f2) / (f3 - f2))); u = u * u if g <= f3 else math.exp(-(g - f3) / 1.6) * math.cos(1.9 * (g - f3)); z = z + (h2 * u * np.exp(-(((P[:, 0] - x2) ** 2 + (P[:, 1] - y2) ** 2) / w2 ** 2)) * edge if g > f2 else 0)
        k = o.shape_key_add(name=f'f{g}'); Q = P.copy(); Q[:, 2] = z; k.data.foreach_set('co', Q.ravel())
        for q, v in ((g - 1, 0.0), (g, 1.0), (g + 1, 0.0)): k.value = v; k.keyframe_insert('value', frame=q)
    return [o]


# ------------------------------------------------------------------ proof sheet
def _sheet(out, only=()):
    from PIL import Image, ImageDraw, ImageFont
    import objects
    F0 = 30; W, H = 300, 300; box = lambda b, c, d, m, ch=.01: b.box(c, d, m, ch)
    def base(col=0x8d97a6):
        bpy.ops.wm.read_factory_settings(use_empty=True); [d.clear() for q in (figure, kit, objects) for n_ in ("MAT", "COL", "_MAT", "TX", "_C") for d in [getattr(q, n_, None)] if isinstance(d, dict)]; sc = bpy.context.scene; sc.render.fps = FPS; b = kit.Batch('floor'); b.box((0, 0, -.05), (30, 30, .1), surf(col, .85), 0); b.done(coll='fx'); w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.20, .27, .40, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .7
        for n, p, e, s in (('key', (-2.2, -2.4, 3.2), 260, 1.0), ('rim', (2.0, 2.6, 2.4), 300, .7)): l = bpy.data.lights.new(n, 'AREA'); l.energy = e; l.size = s; q = bpy.data.objects.new(n, l); sc.collection.objects.link(q); q.location = p; q.rotation_euler = (Vector((0, 0, .2)) - Vector(p)).to_track_quat('-Z', 'Y').to_euler()
        c = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(c); sc.camera = c; c.data.clip_start = .02; return sc, c
    def thing(key, z=0.0): o = objects.make(key, key); lo = min(v.co.z for v in o.data.vertices); o.location.z = z - lo; bpy.context.view_layer.update(); return o, z - lo + max(v.co.z for v in o.data.vertices)
    def slab(z=.0): b = kit.Batch('slab'); b.box((0, 0, z / 2), (.5, .4, z), surf(0x7a4a2a, .5), .01); b.done(coll='fx')
    R = {'steam': ('VAPOR DE CAFÉ', lambda: (lambda o, z: steam((0, 0, z - .01), 1, 90, .036))(*thing('mug')), (0, -.95, .30), (0, 0, .15), (40, 55, 70)),
         'hot': ('COMIDA QUENTE', lambda: (thing('burger'), hot((0, 0, .10), 1, 90, .07)), (0, -1.15, .45), (0, 0, .19), (40, 55, 70)),
         'dust': ('POEIRA DE QUEDA', lambda: dust((0, 0, 0), F0, 1.0), (0, -4.2, 1.2), (0, 0, .25), (31, 34, 39, 46, 54)),
         'flour': ('FARINHA', lambda: flour((0, 0, .05), F0, .6), (0, -2.8, .9), (0, 0, .25), (31, 34, 39, 46, 54)),
         'crumbs': ('FARELOS', lambda: crumbs((0, 0, .35), F0, 90, floor=0.0, n=26), (0, -1.0, .35), (0, 0, .13), (31, 33, 36, 40, 60)),
         'splinters': ('LASCAS DE MADEIRA', lambda: splinters((0, 0, .3), F0, 90), (0, -3.0, .9), (0, 0, .35), (31, 34, 39, 46, 70)),
         'sparks': ('IMPACTO', lambda: sparks((0, 0, .5), F0, 1.0), (0, -2.2, .6), (0, 0, .5), (30, 31, 32, 34, 37)),
         'glint': ('BRILHO', lambda: (lambda o, z: glint((.05, -.03, z - .04), F0, .11))(*thing('trophy')), (0, -1.3, .32), (0, 0, .15), (30, 31, 32, 34, 36)),
         'stars': ('ESTRELAS DE TONTURA', lambda: stars((0, 0, .5), F0, 90), (0, -1.7, .75), (0, 0, .48), (33, 38, 43, 48, 53)),
         'splash': ('PISÃO NA POÇA', lambda: splash((0, 0, 0), F0, .45, 16), (0, -2.0, .7), (0, 0, .12), (31, 33, 36, 39, 42)),
         'rain': ('CHUVA NO CHÃO', lambda: rain_ground((-1.1, -.9, 1.1, 1.6), 20, 80, 9), (0, -2.2, .75), (0, .1, .03), (31, 34, 37, 40, 43)),
         'sweat': ('SUOR CÔMICO', lambda: (sweat((.05, 0, .4), F0, 1), sweat((-.05, 0, .4), F0, -1)), (0, -1.5, .5), (0, 0, .5), (31, 34, 37, 40, 44)),
         'confetti': ('CONFETE', lambda: confetti((0, 0, .1), F0, 130), (0, -4.0, 1.2), (0, 0, .8), (33, 38, 48, 65, 100)),
         'ripple': ('TELÃO QUE ONDULA', lambda: ripple(bpy.data.images.load(__import__('obart').path('phone_map', False) if False else _poster()), (0, .3, .8), 2.4, 1.35, F0, 90), (.5, -2.6, .95), (0, .3, .8), (30, 33, 37, 43, 52)),
         'beam': ('FEIXE DO PROJETOR', lambda: beam((-1.5, .3, 1.5), (1.4, .3, .7), .04, .5, k=1.7, flicker=.12, f1=90), (0, -3.2, 1.0), (0, .3, .9), (30, 36, 42, 48, 54)),
         'spot': ('HOLOFOTE QUE SEGUE', lambda: spotlight((-1.6, 1.0, 3.0), (0, 0, 0), .55, 900, f0=30, f1=80, follow=lambda f: (-.9 + 1.8 * (f - 30) / 50, 0, 0)), (0, -4.6, 1.7), (0, 0, .9), (30, 42, 54, 66, 78))}
    I = []; k_ = [k for k in R if not only or k in only]
    for k in k_:
        t, make, cam, tgt, FR = R[k]; sc, c = base(0x3c4250 if k in ('beam', 'spot', 'ripple', 'sparks', 'glint', 'stars') else 0x59636f if k in ('splash', 'rain') else 0x8d97a6); make(); c.location = cam; c.rotation_euler = (Vector(tgt) - Vector(cam)).to_track_quat('-Z', 'Y').to_euler(); c.data.lens = 50
        if k in ('beam', 'spot'): bpy.data.lights['key'].energy = 25; bpy.data.lights['rim'].energy = 40; sc.world.node_tree.nodes['Background'].inputs[1].default_value = .12
        sc.render.engine = 'CYCLES'; sc.cycles.samples = 20; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 4; sc.cycles.transparent_max_bounces = 40; sc.view_settings.view_transform = 'AgX'; sc.render.resolution_x, sc.render.resolution_y = W, H; sc.render.threads_mode = 'FIXED'; sc.render.threads = int(os.environ.get('THREADS', '4')); L = []
        for f in FR: sc.frame_set(f); sc.render.filepath = out + '.png'; bpy.ops.render.render(write_still=True); L.append(Image.open(out + '.png').convert('RGB'))
        I.append((t, L)); print('row', k, flush=True)
    S = Image.new('RGB', (W * 5, H * len(I))); D = ImageDraw.Draw(S); T = ImageFont.truetype(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'assets', 'fonts', 'InterDisplay-Black.otf'), 22)
    for j, (t, L) in enumerate(I): [S.paste(q, (i * W, j * H)) for i, q in enumerate(L)]; D.text((10, j * H + 8), t, font=T, fill='white', stroke_width=2, stroke_fill='black')
    S.save(out, quality=90); os.remove(out + '.png')


def _poster():
    from PIL import Image, ImageDraw
    p = os.path.join(bpy.app.tempdir, 'fx_poster.png'); im = Image.new('RGB', (1024, 576)); d = ImageDraw.Draw(im); [d.line((0, y, 1024, y), fill=(int(255 - y * .22), int(120 + y * .10), int(60 + y * .28))) for y in range(576)]; d.ellipse((420, 150, 604, 334), fill=(255, 236, 170)); d.polygon([(0, 576), (0, 380), (240, 250), (460, 430), (640, 300), (1024, 470), (1024, 576)], fill=(52, 28, 84)); im.save(p); return p


if __name__ == '__main__':
    if sys.argv[1] == 'sheet': _sheet(sys.argv[2], sys.argv[3:])
