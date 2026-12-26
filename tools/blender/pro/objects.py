"""The hand objects of the series: modelled a third larger than life, bevelled, with printed labels and moving screens.
objects.make('soda') -> one mesh, origin where the hand holds it. objects.give(arm, 'r', 'soda') -> in the hand, fingers closed on it.
Axes of every object: x across, y front/back (+y is the face the palm looks at for cards and phones), z up. OB[key] = dict(fn, grip, group, pt, two...)."""
import sys, os, math, random
import bpy, numpy as np
from mathutils import Matrix, Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import obart
from city import kit
from city.kit import rotx, roty, rotz, lin
from figure import surf, cloth
OB = {}; TAU = 2 * math.pi; cs, sn = math.cos, math.sin


def ob(pt, group, grip='post', big=1.32, **k):
    """grip: a kind of hands.axes | None (two hands: two = (half width, z) of the faces the palms press)."""
    def deco(f): OB[f.__name__.rstrip('_')] = dict(fn=f, pt=pt, group=group, grip=grip, big=big, **k); return f
    return deco


# ------------------------------------------------------------------ surfaces: grain, wear and colour change live in object space, so nothing swims when it moves
KIND = {  # rough, metal, coat, colour change, noise scale, relief (m), stretch
    'plastic': (.32, 0, .25, .05, 30, .00006, None), 'metal': (.24, 1, 0, .10, 60, .00005, (1, 1, .04)), 'paint': (.28, 0, .6, .06, 25, .0001, None), 'wood': (.5, 0, .15, .42, 22, .00035, (1, 1, .07)), 'woodx': (.5, 0, .15, .42, 22, .00035, (.07, 1, 1)),
    'leather': (.42, 0, .15, .22, 150, .0006, None), 'card': (.88, 0, 0, .12, 55, .0002, (.2, 1, 1)), 'paper': (.9, 0, 0, .05, 90, .00008, None), 'bread': (.72, 0, .05, .42, 26, .0011, None), 'cake': (.85, 0, 0, .25, 90, .0012, None),
    'rubber': (.8, 0, 0, .10, 160, .0002, None), 'glaze': (.12, 0, .8, .06, 14, .0003, None), 'meat': (.55, 0, .3, .45, 60, .0014, None), 'fur': (.95, 0, 0, .25, 240, .002, None), 'cast': (.55, .75, 0, .25, 120, .0005, None), 'sugar': (.95, 0, 0, .18, 40, .006, None), 'fruit': (.35, 0, .3, .30, 12, .0002, None)}


def tx(col, kind='plastic', col2=None):
    n = f'ob_{kind}_{col:06x}_{col2 or 0:06x}'
    if n in bpy.data.materials: return bpy.data.materials[n]
    ro, me, co, va, sc, hi, st = KIND[kind]; m = bpy.data.materials.new(n); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; p = N['Principled BSDF']; I = p.inputs
    P = N.new('ShaderNodeTexCoord').outputs['Object']; Q = P
    if st: mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = st; L.new(P, mp.inputs[0]); Q = mp.outputs[0]
    a = kit._noise(nt, sc, 5, .55, Q); b = kit._noise(nt, 7, 2, .5, P); c1 = lin(col); c2 = lin(col2) if col2 is not None else tuple(x * .35 for x in c1); f = kit._smooth(nt, a, .32, .72)
    L.new(kit._mix(nt, kit._math(nt, 'MULTIPLY', f, 1.0 if col2 is not None else va), c1, c2), I['Base Color']); L.new(kit._math(nt, 'ADD', kit._math(nt, 'MULTIPLY', b, .22), ro - .11, clamp=True), I['Roughness'])
    I['Metallic'].default_value = me; I['Coat Weight'].default_value = co; I['Coat Roughness'].default_value = .06
    bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 1; bp.inputs['Distance'].default_value = 1; L.new(kit._math(nt, 'MULTIPLY', a, hi * 2), bp.inputs['Height']); L.new(bp.outputs[0], I['Normal'])
    if kind in ('cake', 'fruit', 'sugar', 'meat', 'bread'): I['Subsurface Weight'].default_value = .12; I['Subsurface Radius'].default_value = (.02, .01, .006)
    m.diffuse_color = (*c1, 1); return m


def glass(col=0xeaf6fa, a=.22): return surf(col, .03, 0, .6, 0, a)
def lit(col, e=2.5): return surf(col, .3, emit=e)
STEEL, CHROME, GOLD, DARK, WHITE = (lambda: tx(0xc6ccd2, 'metal')), (lambda: surf(0xe8ecf0, .07, 1.0)), (lambda: tx(0xe9b64f, 'metal')), (lambda: tx(0x1b1d22)), (lambda: tx(0xf6f4ee))


def pic(img, rough=.5, coat=0.0):
    n = 'obp_' + img
    if n in bpy.data.materials: return bpy.data.materials[n]
    m = bpy.data.materials.new(n); m.use_nodes = True; nt = m.node_tree; p = nt.nodes['Principled BSDF']; t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(obart.path(img)); t.image.pack(); t.interpolation = 'Cubic'
    nt.links.new(t.outputs[0], p.inputs['Base Color']); p.inputs['Roughness'].default_value = rough; p.inputs['Coat Weight'].default_value = coat; return m


def screen_mat(name, glow=1.3, start=1):
    """Moving picture: the atlas slides cell by cell with the frame number; start = frame its story begins at (it loops)."""
    n = f'scr_{name}_{start}'
    if n in bpy.data.materials: return bpy.data.materials[n]
    w, h, c, r, step, *_ = obart.SCREEN[name]; m = bpy.data.materials.new(n); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; p = N['Principled BSDF']; t = N.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(obart.path(name, True)); t.image.pack(); t.interpolation = 'Cubic'; t.extension = 'EXTEND'
    mp = N.new('ShaderNodeMapping'); L.new(N.new('ShaderNodeTexCoord').outputs['UV'], mp.inputs[0]); L.new(mp.outputs[0], t.inputs[0]); mp.inputs['Scale'].default_value = (1 / c, 1 / r, 1); k = f'fmod(floor(max(frame-{start},0)/{step}),{c * r})'
    for i, e in ((0, f'fmod({k},{c})/{c}'), (1, f'1-(floor({k}/{c})+1)/{r}')): d = mp.inputs['Location'].driver_add('default_value', i).driver; d.type = 'SCRIPTED'; d.expression = e
    p.inputs['Base Color'].default_value = (.01, .01, .012, 1); L.new(t.outputs[0], p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value = glow; p.inputs['Roughness'].default_value = .12; p.inputs['Coat Weight'].default_value = .5; return m


class K(kit.Batch):
    """Batch that also takes printed faces: they are welded into the same mesh, so a held object stays one piece."""
    def __init__(s, name): super().__init__(name); s.face = []

    def pic(s, img, w, h, c, face='+y', rot=0.0, mat=None):
        """Flat print, centre c, looking along `face` (or a 3x3 matrix whose columns are right, up, out)."""
        F = {'+y': ((-1, 0, 0), (0, 0, 1)), '-y': ((1, 0, 0), (0, 0, 1)), '+z': ((1, 0, 0), (0, 1, 0)), '-z': ((-1, 0, 0), (0, 1, 0)), '+x': ((0, 1, 0), (0, 0, 1)), '-x': ((0, -1, 0), (0, 0, 1))}
        r, u = [np.array(q, float) for q in (F[face] if isinstance(face, str) else face)]; a = math.radians(rot); r, u = r * cs(a) + u * sn(a), u * cs(a) - r * sn(a); c = np.array(c, float)
        P = [c + r * x * w / 2 + u * y * h / 2 for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; s._pf([P], [((0, 0), (1, 0), (1, 1), (0, 1))], mat or pic(img))

    def wrap(s, img, r0, r1, z0, z1, a0=-180, a1=180, n=32, mat=None, off=.0006):
        """Label round a cup, can or bottle (radius r0 below, r1 above)."""
        A = [math.radians(a0 + (a1 - a0) * i / n) for i in range(n + 1)]; P = lambda a, r, z: np.array(((r + off) * cs(a), (r + off) * sn(a), z))
        s._pf([[P(A[i], r0, z0), P(A[i + 1], r0, z0), P(A[i + 1], r1, z1), P(A[i], r1, z1)] for i in range(n)], [((i / n, 0), ((i + 1) / n, 0), ((i + 1) / n, 1), (i / n, 1)) for i in range(n)], mat or pic(img))

    def pipe(s, pts, r, m, seg=8, r2=None):
        """Bent round bar in one skin: corners rounded, no gaps at the joints, closed ends (r to r2)."""
        P = [np.array(p, float) for p in pts]
        for _ in range(3 if len(P) < 14 else 0):                                          # cut corners until it is round
            if len(P) < 3: break
            P = [P[0]] + [x for a, c in zip(P[:-1], P[1:]) for x in (a * .75 + c * .25, a * .25 + c * .75)] + [P[-1]]
        P = [p for i, p in enumerate(P) if i == 0 or np.linalg.norm(p - P[i - 1]) > 1e-6]; T = [P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)] for i in range(len(P))]; T = [t / np.linalg.norm(t) for t in T]
        u = np.cross(T[0], (0, 0, 1.0) if abs(T[0][2]) < .9 else (1.0, 0, 0)); u /= np.linalg.norm(u); G = []; n = len(P); r2 = r if r2 is None else r2
        ringp = lambda c, u, w, k: [tuple(c + (u * cs(a) + w * sn(a)) * k) for a in [TAU * i / seg for i in range(seg + 1)]]
        for i, (p, t) in enumerate(zip(P, T)):
            u = u - t * np.dot(u, t); u /= np.linalg.norm(u); w = np.cross(t, u); k = r + (r2 - r) * i / (n - 1)
            if i == 0: G += [ringp(p - t * r * .45, u, w, 1e-5), ringp(p - t * r * .35, u, w, k * .7)]
            G.append(ringp(p, u, w, k))
            if i == n - 1: G += [ringp(p + t * r * .35, u, w, k * .7), ringp(p + t * r * .45, u, w, 1e-5)]
        s.grid(G, m)

    def smooth_lathe(s, c, prof, m, seg=20):
        """Profile drawn as a flowing curve: four times the given points."""
        P = [np.array(p, float) for p in prof]; out = []; E = [2 * P[0] - P[1]] + P + [2 * P[-1] - P[-2]]
        for a, b, d, e in zip(E[:-3], E[1:-2], E[2:-1], E[3:]):
            for t in (0, .25, .5, .75): x = .5 * (2 * b + (d - a) * t + (2 * a - 5 * b + 4 * d - e) * t * t + (3 * b - a - 3 * d + e) * t ** 3); out.append((max(1e-6, x[0]), min(max(x[1], min(b[1], d[1])), max(b[1], d[1]))))
        out.append((max(1e-6, P[-1][0]), P[-1][1])); out = [p for i, p in enumerate(out) if i == 0 or math.dist(p, out[i - 1]) > 1e-6]; super().smooth_lathe(c, out, m, max(seg, 24) if seg > 12 else seg)

    def ball(s, c, r, m, seg=16, rings=9, squash=1.0):
        kit.Batch.smooth_lathe(s, c, [(max(1e-6, r * sn(math.pi * i / rings)), -r * squash * cs(math.pi * i / rings)) for i in range(rings + 1)], m, seg)

    def star(s, c, r, t, m, R=None, inner=.45):
        """Raised five-point star lying in xy (or turned by R), thickness t each way."""
        P = [((r if i % 2 == 0 else r * inner) * sn(TAU * i / 10), (r if i % 2 == 0 else r * inner) * cs(TAU * i / 10)) for i in range(10)]; s.push(c, R=R); s.prism(P, -t, t, m); s.pop()

    def _pf(s, Q, U, m):
        if s.M: Q = [[p @ s.M[0].T + s.M[1] for p in q] for q in Q]
        s.face += [(q, u, m) for q, u in zip(Q, U)]

    def done(s, big=1.0, coll='objects'):
        if not s.v: s.box((0, 0, 0), (1e-5, 1e-5, 1e-5), tx(0xf6f4ee, 'paper'), 0)  # printed faces only: the kit wants one solid to start the mesh
        o = super().done(coll=coll); me = o.data
        if s.face:
            import bmesh
            bm = bmesh.new(); bm.from_mesh(me); uv = bm.loops.layers.uv.new('UVMap')
            pool = {}
            for k, (q, u, m) in enumerate(s.face):                                          # neighbours of one print share their points: bent prints are smooth
                if m.name not in me.materials: me.materials.append(m)
                V = []
                for p in q:
                    key = (m.name, *np.round(p, 6)); v = pool.get(key)
                    if v is None or v in V: v = pool[key] = bm.verts.new(p)
                    V.append(v)
                try: f = bm.faces.new(V)
                except ValueError: f = bm.faces.new([bm.verts.new(p) for p in q])
                f.material_index = me.materials.find(m.name); f.smooth = True
                for lo, t in zip(f.loops, u): lo[uv].uv = t
            bm.to_mesh(me); bm.free()
        me.transform(Matrix.Scale(big, 4)); return o


def make(key, name=None, scale=1.0, **k):
    q = OB[key]; b = K('ob_' + (name or key)); q['fn'](b, **k); o = b.done(q['big'] * scale); o['prop'] = 1; o['kind'] = key; return o


def give(arm, side, key, scale=None, o=None, drop=0.0, spin=None, **k):
    """Object into the hand of an actor, sized to the hand like every prop of the cast."""
    import hands
    q = OB[key]; s = scale or max(1.0, arm['ha'] / .19) ** q.get('grow', 1.0); o = o or make(key, f'{key}_{arm.name}_{side}', s, **k); hands.grip(arm, side, o, q['grip'], out=q.get('out', 0) * arm['ha'], drop=drop + q.get('drop', 0) * arm['ha'], turn=Matrix.Rotation(math.radians((q.get('spin', 0) if spin is None else spin) * (1 if side == 'l' else -1)), 3, q.get('axis', 'Z')))
    o['mode'] = q.get('mode') or ('fist' if q['grip'] in ('plate', 'ball', 'pinch', 'under', 'tray') else 'up'); o['kind'] = q.get('hold') or CARRY[q['grip']]; o['ob'] = key; return o


CARRY = dict(handle='bag', post='coffee', plate='phone', ball='ball', tray='phone', under='phone', pinch='flask')          # how an object is carried when no gesture asks for more (figure_rig.HOLD)


def ring(b, r, z, t, m, seg=32, c=(0, 0)): b.torus((*c, z), r, t, m, seg, 8)
def rnd(seed): return random.Random(seed)
def disc_pts(n, r, seed=3): R = rnd(seed); return [(r * math.sqrt((i + .5) / n) * cs(i * 2.39996 + R.random() * .4), r * math.sqrt((i + .5) / n) * sn(i * 2.39996 + R.random() * .4)) for i in range(n)]


# ================================================================== food
def wedge(b, r=.17, a=24, z=0.0, tops=1):
    """Pizza slice, tip at +z when held: crust at the bottom."""
    c, d, e = tx(0xcf8a3c, 'bread', 0x8a4a18), tx(0xf7c948, 'glaze', 0xe9a63a), tx(0xc32f1c, 'glaze'); t = math.radians(a); P = [(0, r)] + [(r * sn(q) * 1.0, r - r * cs(q)) for q in np.linspace(-t, t, 9)]
    R = np.array(((1, 0, 0), (0, 0, -1), (0, 1, 0)), float); b.prism(P, -.002, .008, c, R=R); b.prism([(x * .93, y * .93 + .010) for x, y in P], -.0052, -.002, e, R=R); b.prism([(x * .88, y * .88 + .017) for x, y in P], -.009, -.0052, d, R=R)
    for q in np.linspace(-t, t, 9): b.ball((r * sn(q), -.001, r - r * cs(q) - .004), .0165, c, 12, 8, .95)
    m = tx(0xb3261e, 'meat', 0xd2483a)
    for x, y in ((-.030, .040), (.034, .052), (.0, .088), (.004, .030)): b.cyl((x, .0105, y), .0165, .004, m, 20, 'y')
    for k in range(9): q = rnd(k); x = q.uniform(-.045, .045); z = q.uniform(.03, .11); abs(x) < (r - z) * .33 and b.box((x, .011, z), (.012, .002, .006), tx(0x3c8c3a, 'fruit'), .0005, R=roty(q.random() * 3))
    for x, z, L in ((-.02, .105, .03), (.018, .12, .022)): b.bar((x, .006, z), (x * .8, .004, z + L * .4), .0035, d, 6)


@ob('fatia de pizza', 'comida', 'plate', 1.48, spin=-90, axis='Y')
def pizza_slice(b):
    wedge(b)


@ob('hambúrguer', 'comida', 'plate', 1.3)
def burger(b):
    n = tx(0xd9923f, 'bread', 0xb06a24); b.push((0, 0, .045), R=rotx(-math.pi / 2)); r = .056; b.smooth_lathe((0, 0, -.036), [(0, 0), (r * .9, .001), (r, .010), (r * .97, .020), (0, .021)], n, 32); b.smooth_lathe((0, 0, -.015), [(0, 0), (r * 1.04, .001), (r * 1.06, .008), (r * 1.02, .015), (0, .016)], tx(0x5a2e18, 'meat', 0x2f160a), 32)
    L = np.linspace(-.056, .056, 17); D = lambda x, y: (lambda R, t: (x * R, y * R, .0012 - max(0, t - r * 1.05) * .85))(min(1, (r * 1.09 + max(0, math.hypot(x, y) - r * 1.05) * .35) / max(1e-6, math.hypot(x, y))), math.hypot(x, y))
    for w in (-.0013, .0013): C = [[tuple(np.array(D(x, y)) + (0, 0, w)) for x in L] for y in L]; b.push((0, 0, .003), 20); b.grid(C if w > 0 else [g[::-1] for g in C], tx(0xffb52e, 'glaze')); b.pop()
    b.cyl((0, 0, .0065), r * .95, .006, tx(0xd6321f, 'glaze'), 28)
    n2 = 64; b.grid([[((r * (.55 + .52 * j)) * cs(TAU * i / n2) * (1 + .05 * j * sn(9 * TAU * i / n2)), (r * (.55 + .52 * j)) * sn(TAU * i / n2) * (1 + .05 * j * sn(9 * TAU * i / n2)), .0115 + .0045 * j * sn(13 * TAU * i / n2)) for i in range(n2 + 1)] for j in (0, .5, 1)], tx(0x6fbf3b, 'fruit', 0x9ad95c))
    b.smooth_lathe((0, 0, .013), [(0, 0), (r * .96, .001), (r * 1.02, .010), (r * .93, .024), (r * .66, .036), (r * .3, .0425), (0, .044)], n, 32); [b.ball((x, y, .0135 + .0435 * math.sqrt(max(0, 1 - (x * x + y * y) / (r * 1.04) ** 2)) ** .85), .0024, tx(0xf7ead0, 'cake'), 7, 5, .6) for x, y in disc_pts(34, r * .8)]; b.pop()


@ob('cachorro-quente', 'comida', 'plate', 1.25)
def hotdog(b):
    n = tx(0xdc9a48, 'bread', 0xb87330); b.push((0, 0, .03), R=roty(math.pi / 2)); [b.smooth_lathe((s * .017, 0, 0), [(0, -.078), (.015, -.074), (.0215, -.06), (.0225, 0), (.0215, .06), (.015, .074), (0, .078)], n, 20) for s in (-1, 1)]; b.box((0, -.008, 0), (.036, .02, .13), n, .008)
    b.smooth_lathe((0, .012, 0), [(0, -.094), (.009, -.092), (.0145, -.084), (.0155, 0), (.0145, .084), (.009, .092), (0, .094)], tx(0xb5432a, 'glaze', 0x8f2d1a), 20); b.pipe([(.008 * sn(i * .9), .0285, -.078 + .156 * i / 40) for i in range(41)], .0032, tx(0xffc31f, 'glaze'), 7); b.pop()


@ob('batata frita', 'comida', 'post', 1.25)
def fries(b):
    m = tx(0xd62828, 'card'); b.lathe((0, 0, 0), [(.030, -.045), (.043, .035)], m, 32, caps=False); b.cyl((0, 0, -.044), .030, .002, m, 32); b.cyl((0, 0, .012), .0385, .002, tx(0x7a1414, 'card'), 32); b.wrap('fries', .030, .043, -.045, .035); q = rnd(5); y = tx(0xffd166, 'bread', 0xe79a2c)
    for i, (x, w) in enumerate(disc_pts(26, .036)): h = q.uniform(.060, .100); b.box((x * .95, w * .95, .035 + h / 2 - .035), (.0085, .0085, h), y, .0015, R=rotx(q.uniform(-.16, .16)) @ roty(q.uniform(-.16, .16) + x * 3))


@ob('biscoito com gotas', 'comida', 'plate', 1.70)
def cookie(b):
    m = tx(0xc98a4b, 'bread', 0xa86a30); c = tx(0x3b1f12, 'glaze'); b.push(R=rotx(math.pi / 2)); b.smooth_lathe((0, 0, 0), [(0, -.0055), (.026, -.0055), (.0325, -.002), (.031, .003), (.022, .0062), (0, .0072)], m, 30); [b.ball((x, y, .0062 - .06 * (x * x + y * y) * 40 * .1), .0046, c, 9, 6, .8) for x, y in disc_pts(9, .025, 11)]; b.pop()


@ob('donut', 'comida', 'plate', 1.70)
def donut(b):
    b.push((0, 0, .035), R=rotx(-math.pi / 2)); b.torus((0, 0, 0), .034, .0185, tx(0xd99a4e, 'bread', 0xb97a32), 40, 16); n = 48
    b.grid([[((.034 + .0198 * cs(p) * (1 + .05 * sn(7 * a))) * cs(a), (.034 + .0198 * cs(p) * (1 + .05 * sn(7 * a))) * sn(a), .0198 * sn(p) + .0004) for a in [TAU * i / n for i in range(n + 1)]] for p in np.linspace(-.05, math.pi + .05, 14)][::-1], tx(0xff7eb6, 'glaze'))
    q = rnd(2); [b.push((.034 * cs(a) + .009 * cs(a) * u, .034 * sn(a) + .009 * sn(a) * u, .0198), q.random() * 360) and (b.box((0, 0, 0), (.0085, .0028, .0028), tx((0xffffff, 0xffd23f, 0x3a86c8, 0x57cc99, 0xe63946)[i % 5], 'glaze'), .001), b.pop()) for i in range(30) for a, u in [(TAU * i / 30 * 7.1, q.uniform(-1, 1))]]; b.pop()


@ob('casquinha de sorvete', 'comida', 'post', 1.46)
def icecream(b):
    w = tx(0xd9a05b, 'bread', 0xb87a38); b.lathe((0, 0, 0), [(.004, -.075), (.031, .040)], w, 24); [b.bar((.0045 * cs(a), .0045 * sn(a), -.074), (.0315 * cs(a + s * 1.7), .0315 * sn(a + s * 1.7), .039), .0013, w, 4) for a in [TAU * i / 9 for i in range(9)] for s in (-1, 1)]; ring(b, .031, .040, .004, w)
    b.ball((0, 0, .058), .036, tx(0xfff1d0, 'cake', 0xf4dca6), 28, 18); b.ball((.004, 0, .102), .031, tx(0xf48fb1, 'cake', 0xe0709a), 28, 18); [b.ball((.034 * cs(a), .034 * sn(a), .045 + .006 * sn(3 * a)), .0095, tx(0xfff1d0, 'cake', 0xf4dca6), 10, 7) for a in [TAU * i / 13 for i in range(13)]]; b.ball((.004, 0, .139), .011, tx(0xc1121f, 'glaze'), 16, 10); b.pipe([(.004, 0, .148), (.008, 0, .160), (.016, 0, .168)], .0014, tx(0x3c6e2a), 6)


@ob('balde de pipoca', 'comida', 'post', 1.25)
def popcorn(b):
    b.lathe((0, 0, 0), [(.038, -.075), (.052, .060)], tx(0xf6f4ee, 'card'), 32); b.wrap('popcorn', .038, .052, -.075, .060); ring(b, .052, .060, .0025, tx(0xf6f4ee, 'card')); q = rnd(4); a, c = tx(0xfff3c4, 'cake', 0xf7dc8a), tx(0xffe08a, 'cake', 0xe9b94a)
    for i, (x, y) in enumerate(disc_pts(44, .048)): z = .062 + .028 * (1 - (x * x + y * y) / .0025) + q.uniform(0, .006); [b.ball((x + q.uniform(-.006, .006), y + q.uniform(-.006, .006), z + q.uniform(-.004, .005)), q.uniform(.0055, .0082), a if k else c, 8, 6) for k in range(3)]


@ob('algodão-doce', 'comida', 'post', 1.3, big_top=1)
def cotton_candy(b):
    b.push((0, 0, 0.04))
    b.lathe((0, 0, 0), [(.004, -.09), (.017, .06)], tx(0xf6f4ee, 'paper'), 20); q = rnd(8); P, W = tx(0xff9ccf, 'sugar', 0xffc4e3), tx(0xffb6dc, 'sugar', 0xffd9ee); b.ball((0, 0, .135), .062, P, 28, 18, 1.15)
    for i in range(30): a = i * 2.4; h = -1 + 2 * (i + .5) / 30; r = math.sqrt(1 - h * h); b.ball((.050 * r * cs(a), .050 * r * sn(a), .135 + .062 * h), q.uniform(.018, .027), (P, W)[i % 2], 14, 10)
    b.pop()


@ob('churro', 'comida', 'post', 1.62)
def churro(b):
    n = 8; m = tx(0xc07a35, 'bread', 0x8f4f1c); Q = []
    for j in range(40): z = -.07 + .21 * j / 39; e = min(1, (.012 + min(j, 39 - j) * .004) / .02); Q.append([((.0135 * e * (1 + .22 * cs(n * a))) * cs(a + z * 9), (.0135 * e * (1 + .22 * cs(n * a))) * sn(a + z * 9) + .010 * sn((z + .07) / .21 * math.pi), z) for a in [TAU * i / 48 for i in range(49)]])
    b.grid(Q, m); q = rnd(9); [b.box((.0165 * cs(a), .0165 * sn(a) + .010 * sn((z + .07) / .21 * math.pi), z), (.0018, .0018, .0018), tx(0xfff7e6, 'cake'), 0, rz=a * 57) for a, z in [(q.random() * TAU, q.uniform(.02, .125)) for _ in range(90)]]; b.ball((0, .001, .142), .0175, tx(0x4a2412, 'glaze'), 18, 12, .75)
    b.lathe((0, 0, 0), [(.0172, -.045), (.0180, .012)], tx(0xfaf4e6, 'paper'), 24, caps=False)


@ob('lata de refrigerante', 'bebida', 'post', 1.75)
def soda(b):
    m = STEEL(); b.lathe((0, 0, 0), [(.024, -.061), (.0265, -.058), (.0318, -.050), (.0322, -.046), (.0322, .044), (.0315, .049), (.0265, .058), (.0262, .061)], m, 40, caps=False); b.wrap('soda', .0322, .0322, -.046, .044); b.cyl((0, 0, -.0595), .0245, .002, m, 32); b.cyl((0, 0, .0572), .0255, .002, m, 32); ring(b, .0255, .0610, .0016, m, 36)
    b.box((0, .006, .0592), (.013, .022, .0012), m, .0004); b.cyl((0, .001, .0597), .0045, .0018, m, 14); b.prism([(.008 * cs(a) * .9, -.013 + .010 * sn(a)) for a in [TAU * i / 18 for i in range(18)]], .0582, .0586, DARK())


@ob('copo de refrigerante', 'bebida', 'post', 1.6)
def soda_cup(b): b.lathe((0, 0, 0), [(.027, -.060), (.037, .055)], tx(0xf6f4ee, 'card'), 32); b.wrap('soda', .0273, .0366, -.055, .050); b.lathe((0, 0, .055), [(.0395, 0), (.0395, .005), (.036, .008), (.034, .012), (.010, .013)], surf(0xeef4f8, .15, alpha=.55), 32); b.bar((.004, 0, -.03), (.010, 0, .118), .0032, tx(0xffffff), 12); b.pipe([(.010, 0, .118), (.016, 0, .129), (.036, 0, .137)], .0032, tx(0xe63946), 12)


@ob('café para viagem', 'bebida', 'post', 1.6)
def coffee(b):
    b.lathe((0, 0, 0), [(.027, -.060), (.0365, .055)], tx(0xf6f4ee, 'card'), 36); b.lathe((0, 0, 0), [(.0300, -.032), (.0352, .030)], tx(0xb07b4c, 'card'), 36, caps=False); [ring(b, .0300 + .0052 * (z + .032) / .062, z, .0006, tx(0x8f6038, 'card'), 36) for z in np.linspace(-.028, .026, 14)]
    d = tx(0x2b211c); b.lathe((0, 0, .055), [(.0392, 0), (.0392, .008), (.0350, .012), (.0335, .020), (.0300, .021), (.0295, .017), (.0, .017)], d, 36); b.box((0, -.024, .0725), (.010, .005, .001), surf(0x050404, .5), 0); b.cyl((0, .012, .0725), .0015, .001, surf(0x050404, .5), 8); b.prism([(.0095 * cs(a) * (1 + .12 * cs(3 * a)), .0095 * sn(a)) for a in [TAU * i / 20 for i in range(20)]], .0358, .0364, tx(0xf6f4ee), R=np.array(((1, 0, 0), (0, 0, 1), (0, 1, 0)), float)) if 0 else None


@ob('caneca', 'bebida', 'post', 1.65, spin=160)
def mug(b):
    """Held round the body; the ear shows between the fingertips and the thumb."""
    m = tx(0xd42a22, 'glaze'); b.lathe((0, 0, 0), [(.033, -.045), (.036, -.042), (.0365, .043), (.0350, .046), (.0330, .046), (.0325, .040), (.0325, -.036), (0, -.036)], m, 40); b.cyl((0, 0, .030), .0322, .002, tx(0x3a1d0e, 'glaze'), 30); b.pipe([(0, .034 + .028 * sn(a), .026 * cs(a)) for a in np.linspace(0, math.pi, 15)], .0062, m, 12)


@ob('boba tea', 'bebida', 'post', 1.32)
def boba(b): b.lathe((0, 0, 0), [(.028, -.065), (.037, .055)], surf(0xe7b98a, .1, coat=.6), 32); q = rnd(6); [b.ball((.0262 * cs(a) * u, .0262 * sn(a) * u, z), .0062, tx(0x1a0d08, 'glaze'), 10, 7) for a, u, z in [(i * 2.4, 1.04, -.057 + .0052 * (i % 5)) for i in range(26)]]; b.lathe((0, 0, .055), [(.0385, 0), (.0385, .006), (.034, .012), (.022, .024), (.012, .028)], surf(0xeef4f8, .1, alpha=.4), 32); b.bar((.0, 0, -.04), (.012, 0, .135), .0056, tx(0xff4f9a), 14)


@ob('garrafa d\'água', 'bebida', 'post', 1.3)
def water(b): g = surf(0xc9ebfb, .05, coat=.7, alpha=.5); b.lathe((0, 0, 0), [(.024, -.085), (.030, -.080), (.0305, -.060), (.0285, -.054), (.0305, -.048), (.0305, .046), (.028, .062), (.014, .080), (.0125, .092)], g, 32); b.wrap('water', .0307, .0307, -.030, .030); [ring(b, .0300, z, .0012, g, 32) for z in (-.070, .038, .046)]; b.cyl((0, 0, .098), .0145, .015, tx(0x2a6fd0), 24); [b.box((.0146 * cs(a), .0146 * sn(a), .098), (.0014, .0014, .012), tx(0x2a6fd0), 0, rz=math.degrees(a)) for a in [TAU * i / 24 for i in range(24)]]


@ob('garrafa de ketchup', 'comida', 'post', 1.46)
def ketchup(b): m = tx(0xc8201c, 'plastic'); b.lathe((0, 0, 0), [(.026, -.070), (.030, -.064), (.030, .030), (.026, .048), (.016, .060)], m, 32); b.wrap('ketchup', .0303, .0303, -.048, .024); b.lathe((0, 0, .060), [(.0185, 0), (.0175, .016), (.0085, .020), (.0040, .045)], WHITE(), 24)


@ob('caixa de leite', 'comida', 'post', 1.2)
def milk(b):
    w = .031; b.box((0, 0, -.006), (2 * w, 2 * w, .132), tx(0xf6f0e2, 'card'), .002); [b.pic('milk', 2 * w - .003, .128, p, f) for p, f in (((0, w + .0012, -.006), '+y'), ((0, -w - .0012, -.006), '-y'), ((w + .0012, 0, -.006), '+x'), ((-w - .0012, 0, -.006), '-x'))]
    c = tx(0x3a86c8, 'card'); [b.quad([(-w, s * w, .060), (w, s * w, .060), (w, s * .001, .094), (-w, s * .001, .094)][::s], c) for s in (-1, 1)]; [b.tri([(s * w, -w, .060), (s * w, w, .060), (s * w * .92, 0, .094)][::s], c) for s in (-1, 1)]; b.box((0, 0, .101), (2 * w, .004, .016), c, .0008); b.push((0, .016, .078), R=rotx(-.83)); b.cyl((0, 0, .006), .0095, .011, tx(0xe63946), 20); b.pop()


@ob('caixa de cereal', 'comida', 'plate', 1.1)
def cereal(b): b.box((0, 0, .055), (.135, .040, .195), tx(0xffb703, 'card'), .0015); [b.pic('cereal', .132, .192, (0, s * .0214, .055), f) for s, f in ((1, '+y'), (-1, '-y'))]; b.box((0, 0, .1535), (.10, .016, .0016), tx(0xc98d4e, 'card'), 0)


@ob('salgadinho', 'comida', 'plate', 1.2)
def chips(b):
    n, m = 14, 16; f = lambda u, v, s: ((u - .5) * .125 * (1 - .10 * (1 - abs(2 * v - 1)) ** 2 * 0), s * (.0215 * (1 - abs(2 * v - 1) ** 2.6) * (1 - abs(2 * u - 1) ** 2.4) + .0006 + .0014 * sn(u * 23 + v * 9) * (1 - abs(2 * v - 1) ** 4)), -.045 + .165 * v); c = pic('chips', .30, .2)
    for s in (1, -1):
        G = [[np.array(f(i / n, j / m, s)) for i in range(n + 1)] for j in range(m + 1)]; b._pf([[G[j][i], G[j][i + 1], G[j + 1][i + 1], G[j + 1][i]][::-s] for j in range(m) for i in range(n)], [[((1 - u) if s > 0 else u, v) for u, v in ((i / n, j / m), ((i + 1) / n, j / m), ((i + 1) / n, (j + 1) / m), (i / n, (j + 1) / m))][::-s] for j in range(m) for i in range(n)], c)
    [b.box((0, 0, z), (.125, .0035, .008), tx(0x5a189a, 'metal'), .0005) for z in (-.047, .122)]


@ob('barra de chocolate', 'comida', 'plate', 1.8)
def chocolate(b): b.box((0, 0, .012), (.052, .013, .095), tx(0x5c2a12, 'paper'), .003); b.pic('choco', .090, .050, (0, .0072, .012), '+y', 90); b.box((0, 0, .062), (.050, .0085, .010), tx(0xe0c27a, 'metal'), .001); c = tx(0x4a2110, 'glaze', 0x3a180a); b.box((0, 0, .082), (.046, .009, .034), c, .002); [b.box((x, .0055, z), (.020, .0035, .0135), c, .0015) for x in (-.0115, .0115) for z in (.0745, .0905)]


@ob('maçã', 'comida', 'ball', 1.70)
def apple(b): b.smooth_lathe((0, 0, 0), [(0, -.026), (.008, -.031), (.020, -.030), (.031, -.018), (.0365, .002), (.034, .018), (.024, .029), (.011, .030), (.004, .024), (0, .021)], tx(0xb8141a, 'fruit', 0xe2452c), 36); b.pipe([(0, 0, .022), (.002, 0, .034), (.006, 0, .042)], .0016, tx(0x5a3a1c, 'wood'), 6); b.grid([[(.006 + .026 * u, (v - .5) * .015 * math.sin(math.pi * min(1, max(0, u))) , .036 + .010 * u - .006 * (2 * v - 1) ** 2) for u in np.linspace(0, 1, 8)] for v in (0, .5, 1)], tx(0x5aa83a, 'fruit'))


@ob('banana', 'comida', 'post', 1.80)
def banana(b):
    A = np.linspace(-.95, .95, 22); y = tx(0xffd23f, 'fruit', 0xf0b423); Q = []
    for i, a in enumerate(A): r = .0165 * (1 - abs(i / 10.5 - 1) ** 3.2 * .72); c = np.array((0, .085 - .085 * cs(a), .085 * sn(a))); u = np.array((0, cs(a), -sn(a))) * -1; Q.append([tuple(c + (np.array((1, 0, 0)) * cs(p) + u * sn(p)) * r * (1 + .07 * cs(5 * p))) for p in [TAU * k / 30 for k in range(31)]])
    b.grid([r[::-1] for r in Q], y); e = Q[-1][0]; b.bar((0, .0355, .069), (0, .052, .088), .0052, tx(0x8a7a2a, 'fruit'), 8, r2=.0062); b.ball((0, .0355, -.069), .0058, tx(0x3a2a14, 'fruit'), 10, 7)


@ob('taco', 'comida', 'plate', 1.70)
def taco(b):
    b.push((0, 0, -0.008))
    s = tx(0xe9b44c, 'bread', 0xc98a2a); n = 18; A = np.linspace(0, math.pi, n + 1); r = .058
    for k in (-1, 1): b.grid([[(r * cs(a) * u, k * (.005 + .016 * u * sn(a) + .0012), .02 + r * sn(a) * u * .95 - .012) for a in A] for u in np.linspace(.02, 1, 6)][::k], s); b.grid([[(r * cs(a) * u, k * (.005 + .016 * u * sn(a) - .0012), .02 + r * sn(a) * u * .95 - .012) for a in A] for u in np.linspace(.02, 1, 6)][::-k], s)
    b.box((0, 0, .010), (.105, .012, .010), s, .004); q = rnd(3)
    for i in range(46): a = q.uniform(.25, 2.9); z = .006 + .057 * sn(a) + q.uniform(-.012, .004); b.box((.050 * cs(a), q.uniform(-.010, .010), z), (.012, .0045, .006), tx((0x6fbf3b, 0xd6321f, 0xffb52e, 0x5a2e18, 0x6fbf3b)[i % 5], 'fruit'), .001, R=rotz(q.random() * 6) @ rotx(q.random() * 6))
    b.pop()


@ob('sanduíche', 'comida', 'plate', 1.72)
def sandwich(b):
    b.push((0, 0, -0.008))
    R = np.array(((1, 0, 0), (0, 0, -1), (0, 1, 0)), float); T = [(-.056, 0), (.056, 0), (0, .066)]; S = lambda k, y=0: [(x * k, z * k + y + .008) for x, z in T]
    for y0, y1, c, k in ((-.020, -.009, tx(0xf3dcb0, 'cake', 0xe6c48c), 1), (-.009, -.005, tx(0x7cc24a, 'fruit', 0xa8dc72), 1.07), (-.005, .000, tx(0xf2a6a0, 'meat', 0xe58a84), 1.0), (.000, .0035, tx(0xffb52e, 'glaze'), 1.05), (.0035, .0085, tx(0xd6321f, 'glaze'), .93), (.0085, .0195, tx(0xf3dcb0, 'cake', 0xe6c48c), 1)): b.prism(S(k), -y1, -y0, c, R=R)
    m = tx(0xb06a24, 'bread'); [b.bar((-.056, y, .008), (.056, y, .008), .0058, m, 8) for y in (-.0145, .014)]; b.bar((0, -.026, .034), (0, .034, .034), .0013, tx(0xd9b98a, 'wood'), 8); b.ball((0, .036, .034), .0065, tx(0x7a9a2a, 'fruit'), 14, 9)
    b.pop()


@ob('pirulito', 'comida', 'post', 1.90)
def lollipop(b):
    b.bar((0, 0, -.06), (0, 0, .060), .0032, WHITE(), 12); b.cyl((0, 0, .090), .033, .011, tx(0xff4f9a, 'glaze'), 40, 'y'); W = tx(0xffffff, 'glaze')
    for s in (-1, 1): b.pipe([((.003 + .0275 * t) * cs(t * 15), s * .0053, .090 + (.003 + .0275 * t) * sn(t * 15)) for t in np.linspace(0, 1, 80)], .0026, W, 6)


@ob('bolo (fatia no prato)', 'comida', 'tray', 1.50, out=.10)
def cake_slice(b):
    b.lathe((0, 0, 0), [(.040, .0), (.046, .003), (.072, .010), (.073, .012), (.046, .0065), (0, .006)], WHITE(), 40); P = lambda k: [(-.045 * k, 0), *[(-.045 + .098 * k * cs(a), .098 * k * sn(a)) for a in np.linspace(-.33, .33, 7)]]; c, f = tx(0xf6d79a, 'cake', 0xe9bd70), tx(0xff9ccf, 'glaze')
    for i in range(3): b.prism(P(.98), .0065 + .017 * i, .0205 + .017 * i, c); b.prism(P(1.0), .0205 + .017 * i, .0236 + .017 * i, (WHITE(), WHITE(), f)[i])
    b.push((0, 0, 0)); [b.box((-.045 + .0985 * cs(a), .0985 * sn(a), .032), (.004, .0095, .053), f, .002, rz=math.degrees(a)) for a in np.linspace(-.30, .30, 7)]; b.pop(); b.smooth_lathe((.028, 0, .0575), [(.010, 0), (.0115, .004), (.007, .010), (.0, .015)], WHITE(), 16); b.ball((.028, 0, .076), .0085, tx(0xd11f1f, 'glaze'), 16, 10)


@ob('caixa de bolo', 'comida', None, 1.0, two=(.15, .075))
def cake_box(b):
    m = tx(0xffd6e8, 'card'); b.box((0, 0, .07), (.30, .30, .14), m, .003); b.box((0, 0, .1445), (.306, .306, .010), tx(0xffe9f3, 'card'), .003); r = tx(0xe63980, 'glaze')
    for R in (0, 90): b.push((0, 0, 0), R); b.box((0, 0, .0745), (.022, .3075, .1515), r, .001); b.pop()
    [b.pipe([(s * (.006 + .045 * sn(a)), s * .012 * q, .152 + .030 * sn(a) * sn(a * .5) * 1.4) for a in np.linspace(0, math.pi, 14)], .0062, r, 8) for s in (-1, 1) for q in (0,)]; b.ball((0, 0, .156), .0125, r, 14, 9)


@ob('caixa de pizza', 'comida', None, 1.0, two=(.20, .022))
def pizza_box(b): m = tx(0xf6efe0, 'card'); b.box((0, 0, .021), (.40, .40, .042), m, .003); b.box((0, .001, .0435), (.406, .404, .006), m, .002); b.pic('pizzabox', .38, .38, (0, 0, .0471), '+z'); [b.box((x, -.2035, .022), (.05, .002, .018), tx(0xcdb48c, 'card'), 0) for x in (-.13, .13)]; [b.cyl((x, -.2025, .034), .006, .0035, surf(0x2a1d12, .9), 12, 'y') for x in (-.03, 0, .03)]


@ob('coqueteleira', 'academia', 'post', 1.32)
def shaker(b): b.lathe((0, 0, 0), [(.029, -.080), (.0335, -.074), (.037, .052)], surf(0x5a6470, .18, coat=.5, alpha=.92), 36); b.wrap('protein', .0338, .0364, -.060, .032); g = tx(0xd7ff2f); b.lathe((0, 0, .052), [(.0392, 0), (.0392, .022), (.034, .028), (.018, .030)], g, 36); b.cyl((.012, 0, .088), .0105, .016, g, 20); b.bar((-.032, 0, .082), (.020, 0, .101), .005, DARK(), 10); [b.box((.0394 * cs(a), .0394 * sn(a), .063), (.002, .003, .016), g, .0005, rz=math.degrees(a)) for a in [TAU * i / 28 for i in range(28)]]


@ob('pote de whey', 'academia', 'post', 0.85)
def whey(b): b.lathe((0, 0, 0), [(.056, -.085), (.062, -.080), (.062, .062), (.056, .070)], DARK(), 40); b.wrap('protein', .0622, .0622, -.066, .052); b.cyl((0, 0, .084), .0585, .030, tx(0xd7ff2f), 40); [b.box((.0585 * cs(a), .0585 * sn(a), .084), (.002, .004, .022), tx(0xd7ff2f), .0005, rz=math.degrees(a)) for a in [TAU * i / 40 for i in range(40)]]


# ================================================================== money, paper, keys
def bills(b, n, seed=1, w=.150, h=.066):
    q = rnd(seed)
    for i in range(n):
        y = .0011 * (i - n / 2); a = q.uniform(-2.5, 2.5) if n > 1 else 0; m = 12; f = lambda u: .0035 * sn(u * 3.1 + 1) * (1 if n < 4 else .25); R = roty(math.radians(a)); G = [[(R @ np.array(((.5 - u) * h, 0, (v - .42) * w)) + np.array((0, y + f(v), 0))) for u in (0, 1)] for v in np.linspace(0, 1, m + 1)]
        for s in (1, -1): b._pf([[p + np.array((0, s * .00028, 0)) for p in ((G[j][0], G[j][1], G[j + 1][1], G[j + 1][0])[::-s])] for j in range(m)], [((j / m, 1), (j / m, 0), ((j + 1) / m, 0), ((j + 1) / m, 1))[::-s] if s > 0 else ((j / m, 0), (j / m, 1), ((j + 1) / m, 1), ((j + 1) / m, 0)) for j in range(m)], pic('bill', .85))


@ob('nota de dinheiro', 'dinheiro', 'plate', 2.00)
def bill(b): bills(b, 1)


@ob('leque de notas', 'dinheiro', 'plate', 1.2)
def cash_fan(b):
    for i in range(7): a = math.radians(-36 + 12 * i); b.push((0, .0016 * i - .005, -.03), R=roty(a)); b.push((0, 0, .066)); bills(b, 1, i); b.pop(); b.pop()


@ob('maço de dinheiro', 'dinheiro', 'plate', 1.72)
def cash(b): b.box((0, 0, .012), (.066, .020, .150), tx(0xcfe3c4, 'paper', 0xb5cfa6), .0008); [b.pic('bill', .150, .066, (0, s * .0111, .012), f, 90) for s, f in ((1, '+y'), (-1, '-y'))]; b.box((0, 0, .014), (.0685, .0235, .026), tx(0xf4efe2, 'paper'), .0006)


@ob('moeda', 'dinheiro', 'pinch', 1.86)
def coin(b): g = GOLD(); b.push((0, 0, .012), R=rotz(math.pi / 2)); b.cyl((0, 0, 0), .020, .0032, g, 44, 'y'); b.pop(); b.push((0, 0, .012), R=roty(math.pi / 2)); [ring(b, .0185, z, .0011, g, 44) for z in (-.0017, .0017)]; b.star((0, 0, 0), .0130, .0026, tx(0xfff1a8, 'metal'), R=rotz(math.pi / 2)); b.pop()


@ob('cartão de crédito', 'dinheiro', 'plate', 2.00)
def credit_card(b): b.box((0, 0, .022), (.054, .0016, .086), tx(0x1d2b64), .0006); b.pic('credit', .0845, .0525, (0, .0010, .022), '+y', 90); b.box((.013, -.0010, .022), (.012, .0004, .086), DARK(), 0); b.box((-.006, -.0010, .018), (.009, .0004, .055), WHITE(), 0)


@ob('carteira', 'dinheiro', 'plate', 1.80)
def wallet(b): m = tx(0x6b4226, 'leather'); [b.box((0, y, .02), (.088, .0055, .100), m, .0024) for y in (-.0062, .0062)]; b.cyl((-.043, 0, .02), .0080, .098, m, 16); [b.box((.001 * i, .0002 + .0012 * i - .002, .024 + .003 * i), (.078, .0007, .100), tx(0xcfe3c4, 'paper'), 0) for i in range(3)]; t = tx(0xd9b98a); [b.box((x, .0092, .02 - .046 + .092 * k / 17), (.0008, .0006, .0034), t, 0) for x in (-.030, .0400) for k in range(18)]; b.cyl((.032, .0098, .02), .0045, .003, GOLD(), 16, 'y')


@ob('cofrinho', 'dinheiro', 'under', 1.00)
def piggy(b):
    m = tx(0xff9ebb, 'glaze'); b.push((0, 0, .055)); b.push(R=roty(math.pi / 2)); b.smooth_lathe((0, 0, 0), [(0, -.068), (.030, -.062), (.046, -.036), (.050, 0), (.046, .034), (.032, .056), (0, .066)], m, 36); b.pop(); b.cyl((.068, 0, .004), .0175, .020, m, 24, 'x'); [b.cyl((.0785, y, .005), .0038, .003, tx(0xc85a7c), 10, 'x') for y in (-.0065, .0065)]
    [b.cyl((x, y, -.043), .0125, .028, m, 18) for x in (-.030, .030) for y in (-.024, .024)]; [b.push((.036, s * .024, .038), R=rotx(-s * .5)) and (b.smooth_lathe((0, 0, 0), [(.013, 0), (.009, .012), (0, .024)], m, 12), b.pop()) for s in (-1, 1)]; [b.ball((.054, s * .020, .018), .0050, surf(0x111111, .1), 12, 8) for s in (-1, 1)]; b.box((0, 0, .0497), (.030, .004, .003), surf(0x3a1420, .6), .0005); b.pipe([(-.066 - .010 * t, .008 * sn(t * 9), .006 + .008 * cs(t * 9)) for t in np.linspace(0, 1, 22)], .0032, m, 8); b.pop()


@ob('saco de dinheiro', 'dinheiro', 'under', 1.15, out=.12)
def money_bag(b):
    m = tx(0xc9ab7a, 'card'); n = 44; Q = [[(r * (1 + w * sn(9 * a) + w * .6 * sn(14 * a + 1)) * cs(a), r * (1 + w * sn(9 * a) + w * .6 * sn(14 * a + 1)) * sn(a), z) for a in [TAU * i / n for i in range(n + 1)]] for z, r, w in ((.001, .001, 0), (.0, .044, 0), (.006, .060, 0), (.030, .072, .01), (.060, .066, .015), (.084, .046, .035), (.100, .027, .07), (.108, .021, .10), (.116, .024, .10), (.130, .038, .09), (.138, .043, .08), (.134, .036, .08), (.120, .010, .05))]; b.grid(Q, m)
    [ring(b, .0245, .106 + .0052 * k, .0032, tx(0x7a5230, 'card'), 28) for k in range(2)]; g = tx(0x2f7d4f); b.box((0, -.0735, .046), (.006, .004, .054), g, .001)
    [b.pipe([(.0150 * cs(a), -.0735, .046 + z + .0098 * sn(a)) for a in np.linspace(*r, 15)], .0040, g, 9) for z, r in ((.0098, (.5, 4.7)), (-.0098, (-2.6, 1.6)))]


@ob('barra de ouro', 'dinheiro', 'post', 1.52)
def gold_bar(b): g = GOLD(); P = [(-.024, -.018), (.024, -.018), (.018, .018), (-.018, .018)]; b.prism(P, -.07, .07, g); b.box((0, -.0184, 0), (.030, .0012, .10), g, .0004); [b.box((0, -.0194, -.035 + .012 * i), (.018 if i % 2 else .012, .0010, .0035), tx(0xb0812a, 'metal'), 0) for i in range(6)]


@ob('recibo comprido', 'papel', 'plate', 1.80)
def receipt(b):
    n = 26; f = lambda t: np.array((0, .0045 * sn(t * 7) + max(0, t - .80) ** 2 * .9, .075 - .200 * t)); G = [(f(j / n) + np.array((.031, 0, 0)), f(j / n) - np.array((.031, 0, 0))) for j in range(n + 1)]
    for s in (1, -1): b._pf([[p + np.array((0, s * .0002, 0)) for p in (G[j + 1][0], G[j + 1][1], G[j][1], G[j][0])[::s]] for j in range(n)], [((0, 1 - (j + 1) / n), (1, 1 - (j + 1) / n), (1, 1 - j / n), (0, 1 - j / n))[::s] for j in range(n)], pic('receipt', .85) if s > 0 else tx(0xfdfcf7, 'paper'))


def sheet(b, img, w, h, z, t=.0008, bend=.004, back=0xf6f4ee):
    n = 12; f = lambda u: bend * sn(math.pi * u); G = [[np.array(((.5 - u) * w, f(u), z + (v - .5) * h)) for u in np.linspace(0, 1, n + 1)] for v in (0, 1)]
    for s in (1, -1): b._pf([[p + np.array((0, s * t / 2, 0)) for p in (G[0][i], G[0][i + 1], G[1][i + 1], G[1][i])[::-s][::-1]] for i in range(n)], [((i / n, 0), ((i + 1) / n, 0), ((i + 1) / n, 1), (i / n, 1))[::-s][::-1] for i in range(n)], pic(img, .85) if s > 0 else tx(back, 'paper'))


@ob('contrato', 'papel', 'plate', 1.15)
def contract(b): [sheet(b, 'contract', .150, .208, .062 + .001 * i, .0006, .005 + .0007 * i) for i in range(3)]; b.box((.060, .0075, .160), (.004, .002, .018), STEEL(), .0005)


@ob('ingresso', 'papel', 'plate', 2.0)
def ticket(b): b.box((0, 0, .022), (.046, .0012, .100), tx(0xf4d58d, 'card'), .0003); [b.pic('ticket', .098, .0445, (0, s * .0009, .022), f, 90) for s, f in ((1, '+y'), (-1, '-y'))]


@ob('jornal', 'papel', 'plate', 1.05)
def newspaper(b): sheet(b, 'newspaper', .190, .255, .075, .006, .012); [b.box((-.0945, .001 * i - .003, .075), (.0015, .0008, .252), tx(0xe4dfd0, 'paper'), 0) for i in range(6)]


@ob('livro', 'papel', 'plate', 1.20)
def book(b): c = tx(0x1f6b57, 'leather'); [b.box((0, y, .05), (.108, .0035, .158), c, .0012) for y in (-.0142, .0142)]; b.cyl((.052, 0, .05), .0152, .158, c, 20); b.box((-.002, 0, .05), (.098, .024, .150), tx(0xf3ead2, 'paper'), .0005); b.pic('book', .104, .154, (-.001, .0163, .05), '+y'); [b.box((-.0515, -.0105 + .0024 * i, .05), (.0006, .0005, .150), tx(0xd9cba8, 'paper'), 0) for i in range(9)]; b.box((-.02, -.001, -.034), (.007, .001, .030), tx(0xc1121f), 0)


@ob('mapa do tesouro', 'papel', 'plate', 1.29)
def map_(b):
    n = 4; w = .046; G = [np.array(((n / 2 - i) * w, .010 * (i % 2), 0)) for i in range(n + 1)]
    for s in (1, -1): b._pf([[p + np.array((0, s * .0004, z)) for p, z in ((G[i], -.03), (G[i + 1], -.03), (G[i + 1], .205), (G[i], .205))[::s]] for i in range(n)], [((i / n, 0), ((i + 1) / n, 0), ((i + 1) / n, 1), (i / n, 1))[::s] for i in range(n)], pic('map_', .85) if s > 0 else tx(0xe9e2c8, 'paper'))


@ob('envelope', 'papel', 'plate', 1.80)
def envelope(b): b.box((0, 0, .04), (.108, .0024, .160), tx(0xf2e8d0, 'paper'), .0004); b.pic('envelope', .158, .106, (0, .0016, .04), '+y', 90); b.cyl((0, -.0022, .05), .012, .004, tx(0xb3141f, 'glaze'), 20, 'y')


@ob('chave', 'ferramenta', 'pinch', 2.20)
def key(b): g = GOLD(); b.push((0, 0, -.004), R=rotz(math.pi / 2)); b.push((0, 0, 0), R=rotx(math.pi / 2)); b.torus((0, 0, 0), .0125, .0036, g, 32, 10); b.pop(); b.bar((0, 0, .013), (0, 0, .060), .0034, g, 14); [b.box((.006, 0, z), (.010, .0030, h), g, .0006) for z, h in ((.056, .006), (.047, .005), (.039, .003))]; ring(b, .0035, .017, .0018, g, 18); b.pop()


@ob('molho de chaves', 'ferramenta', 'pinch', 2.00)
def keyring(b):
    g = STEEL(); b.push((0, 0, -.012), R=rotz(math.pi / 2)); b.push(R=rotx(math.pi / 2)); b.torus((0, 0, 0), .017, .0016, g, 40, 8); b.pop()
    for i, (a, c) in enumerate(((-.42, 0xe3b04b), (-.12, 0xc6ccd2), (.2, 0xd98a5a), (.5, 0xc6ccd2))): b.push((.012 * sn(a), (i - 1.5) * .0042, -.016), R=roty(-a) @ roty(math.pi)); m = tx(c, 'metal'); b.cyl((0, 0, .010), .0105, .0030, m, 24, 'y'); b.box((0, 0, .034), (.0070, .0026, .034), m, .0006); [b.box((.0045, 0, .026 + .006 * k), (.004, .0024, .0032), m, .0004) for k in range(4)]; b.pop()
    b.push((.017, 0, -.022), R=roty(.3)); b.box((0, .010, -.018), (.020, .009, .030), tx(0xe63946, 'leather'), .003); b.pop(); b.pop()


# ================================================================== tools and home
@ob('martelo', 'ferramenta', 'post', 1.40)
def hammer(b): b.bar((0, 0, -.095), (0, 0, .125), .0125, tx(0xb98048, 'wood', 0x8a5524), 18, r2=.0105); b.lathe((0, 0, 0), [(.0155, -.096), (.0165, -.090), (.0150, .040), (.0125, .046)], tx(0xc1121f, 'rubber'), 20); [ring(b, .0162, -.08 + .016 * i, .0010, tx(0x8f0d18, 'rubber'), 20) for i in range(7)]; s = STEEL(); b.box((0, 0, .138), (.026, .024, .032), s, .004); b.cyl((0, -.034, .138), .0125, .036, s, 24, 'y'); b.cyl((0, -.055, .138), .0165, .010, s, 28, 'y'); [b.pipe([(x, .012, .140), (x * 1.3, .034, .144), (x * 1.6, .052, .138), (x * 1.8, .064, .126)], .0060, s, 10) for x in (-.0065, .0065)]


@ob('chave inglesa', 'ferramenta', 'plate', 1.80)
def wrench(b): s = STEEL(); b.box((0, 0, 0), (.022, .0095, .170), s, .003); b.box((0, .0052, -.01), (.011, .001, .110), tx(0xaab2ba, 'metal'), .0003); [b.box((x, 0, .100), (.013, .013, .034), s, .003, R=roty(a)) for x, a in ((-.0175, -.18), (.0175, .18))]; b.box((0, 0, .084), (.044, .013, .018), s, .004); b.cyl((0, 0, .090), .0060, .016, tx(0x8f979f, 'metal'), 18, 'y'); b.push((0, 0, -.092), R=rotx(math.pi / 2)); b.torus((0, 0, 0), .014, .0055, s, 28, 10); b.pop()


@ob('chave de fenda', 'ferramenta', 'post', 1.80)
def screwdriver(b): h = tx(0xffb703); b.lathe((0, 0, 0), [(.010, -.058), (.0155, -.050), (.0165, -.020), (.0140, .018), (.0160, .030), (.0110, .040)], h, 24); [b.box((.0160 * cs(a), .0160 * sn(a), -.018), (.0045, .0050, .052), tx(0x222222, 'rubber'), .0015, rz=math.degrees(a)) for a in [TAU * i / 6 for i in range(6)]]; b.bar((0, 0, .038), (0, 0, .130), .0036, CHROME(), 16); b.box((0, 0, .137), (.0085, .0022, .018), CHROME(), .0006)


@ob('canetão', 'papel', 'post', 1.75)
def marker(b): r = tx(0xd4202a, 'glaze'); b.lathe((0, 0, 0), [(.0085, .062), (.0092, .058), (.0092, -.048), (.0066, -.060), (.0048, -.068), (.0048, -.072)], tx(0xf6f6f2, 'glaze'), 24); b.cyl((0, 0, .054), .0094, .020, r, 24); b.cyl((0, 0, -.040), .0094, .012, r, 24); b.cyl((0, 0, -.076), .0030, .010, surf(0xb0101a, .9), 14)


@ob('furadeira', 'ferramenta', 'post', 1.05)
def drill(b): y, k = tx(0xffb703), tx(0x22252b, 'rubber'); b.box((0, .004, 0), (.030, .036, .100), k, .010); b.box((0, -.020, .078), (.050, .150, .058), y, .014); b.box((0, -.02, .078), (.054, .070, .020), k, .006); b.cyl((0, -.108, .078), .0225, .030, k, 26, 'y'); b.cyl((0, -.134, .078), .0145, .024, STEEL(), 22, 'y', r2=.011); b.bar((0, -.142, .078), (0, -.200, .078), .0032, STEEL(), 10); b.box((0, .004, -.070), (.052, .078, .036), y, .008); b.box((0, .004, -.050), (.046, .068, .010), k, .003); b.box((0, -.019, .032), (.012, .012, .026), tx(0xc1121f), .004); [b.box((s * .0262, .034, .078 + .009 * i), (.001, .020, .003), k, 0) for s in (-1, 1) for i in (-1, 0, 1)]; [b.box((-.012 + .008 * i, .0435, -.070), (.004, .0010, .010), lit(0x37e08a, 3), 0) for i in range(4)]


@ob('serrote', 'ferramenta', 'post', 1.1)
def saw(b): w = tx(0xb98048, 'wood', 0x8a5524); b.box((0, 0, 0), (.020, .026, .175), w, .008); [b.box((0, y, z), (.020, d, h), w, .008) for y, z, d, h in ((-.022, .098, .070, .026), (-.022, -.098, .070, .026))]; s = STEEL(); P = [(-.040, .105), (-.400, .050), (-.400, .010), (-.040, -.100)]; b.prism(P, -.0012, .0012, s, R=np.array(((0, 0, 1), (1, 0, 0), (0, 1, 0)), float)); [b.tri([(q * .0012, y, z), (q * .0012, y - .008, z + .0011), (0, y - .004, z - .0070)][::q], s) for i in range(43) for y in [-.048 - .008 * i] for z in [-.0975 + .00244 * i] for q in (1, -1)]; [b.cyl((0, -.044, z), .0045, .024, GOLD(), 12, 'x') for z in (.090, -.090)]


@ob('trincha de pintura', 'ferramenta', 'plate', 1.80)
def paintbrush(b): b.box((0, 0, -.022), (.022, .012, .090), tx(0xb98048, 'wood', 0x8a5524), .005); b.box((0, 0, .030), (.052, .014, .024), tx(0xb98048, 'wood', 0x8a5524), .005); b.box((0, 0, .052), (.060, .0165, .026), STEEL(), .002); [b.box((-.026 + .0052 * i, -.0050 + .005 * j, .086), (.0056, .0056, .046 - .004 * abs(i - 5) / 5), tx(0xe8cf9a, 'wood'), .0006) for i in range(11) for j in range(3)]; b.box((0, 0, .1045), (.058, .0165, .022), tx(0xff7f51, 'glaze'), .005)


@ob('lata de tinta', 'ferramenta', 'handle', 1.0)
def paint_can(b): s = STEEL(); b.push((0, 0, -.165)); b.cyl((0, 0, 0), .070, .140, s, 40); b.wrap('paint', .0702, .0702, -.058, .054); [ring(b, .0702, z, .0028, s, 40) for z in (-.068, .068)]; b.cyl((0, 0, .071), .063, .004, tx(0xff7f51, 'glaze'), 36); [b.box((.0712 * cs(a), .0712 * sn(a), .050 - L / 2), (.003, .010, L), tx(0xff7f51, 'glaze'), .0014, rz=math.degrees(a)) for a, L in ((.4, .05), (.62, .03), (2.1, .042), (3.9, .06), (4.1, .026))]; b.pop(); b.pipe([(.071, 0, -.112), (.080, 0, -.085), (.108, 0, -.050), (.108, 0, -.012), (.090, 0, 0), (-.090, 0, 0), (-.108, 0, -.012), (-.108, 0, -.050), (-.080, 0, -.085), (-.071, 0, -.112)], .0024, s, 8); b.cyl((0, 0, 0), .0100, .180, tx(0xf4efe2, 'plastic'), 18, 'x')


@ob('vassoura', 'casa', 'post', 1.1)
def broom(b): b.cyl((0, 0, .10), .0125, 1.15, tx(0xc98d4e, 'wood', 0x9a6228), 18); b.lathe((0, 0, -.49), [(.045, 0), (.040, .030), (.018, .060), (.0135, .080)], tx(0xc1121f), 24); q = rnd(3); [b.bar((x, y * .6, -.485), (x * 1.75 + q.uniform(-.01, .01), y * 1.1, -.660 + q.uniform(-.012, .008)), .0022, tx((0xe2b552, 0xcf9f3a)[i % 2], 'wood'), 5) for i, (x, y) in enumerate(disc_pts(110, .040))]; [ring(b, .047, -.52 - .02 * i, .0016, tx(0xc1121f), 28) for i in range(0)]


@ob('desentupidor', 'casa', 'post', 1.15)
def plunger(b): b.cyl((0, 0, .02), .0105, .36, tx(0xc98d4e, 'wood', 0x9a6228), 18); b.lathe((0, 0, -.245), [(.058, 0), (.0600, .004), (.054, .030), (.036, .058), (.020, .066), (.018, .092), (.0125, .096)], tx(0xb3261e, 'rubber'), 36, caps=False); b.lathe((0, 0, -.245), [(.055, .001), (.048, .030), (.030, .052), (0, .058)][::-1], tx(0x7a1812, 'rubber'), 36, caps=False); [ring(b, .0585 - .003 * i, -.238 + .010 * i, .0020, tx(0xb3261e, 'rubber'), 36) for i in range(2)]


@ob('frigideira', 'casa', 'post', 1.1)
def frying_pan(b): k = tx(0x24262b, 'cast'); b.box((0, 0, -.005), (.022, .015, .115), tx(0x2a1d16, 'plastic'), .007); b.bar((0, 0, .050), (0, 0, .094), .0075, STEEL(), 12); b.push((0, -.003, .185), R=rotx(-math.pi / 2)); b.lathe((0, 0, 0), [(.085, -.014), (.092, -.010), (.106, .022), (.1085, .023), (.1045, .021), (.090, -.008), (0, -.009)], k, 48); b.pop(); b.push((0, .0, .185), R=rotx(-math.pi / 2)); b.smooth_lathe((.012, .008, -.0085), [(.046, 0), (.047, .002), (.036, .0038), (0, .004)], tx(0xfffaf0, 'glaze'), 28); b.ball((.016, .004, -.004), .0165, tx(0xffb30f, 'glaze'), 20, 12, .62); b.pop()


@ob('espátula', 'casa', 'post', 1.60)
def spatula(b): b.cyl((0, 0, -.02), .0095, .115, DARK(), 16); b.bar((0, 0, .036), (0, -.012, .135), .0042, STEEL(), 10); [b.box((x, -.014, .172), (.0085, .0030, .075), STEEL(), .001) for x in (-.028, -.0095, .0095, .028)]; [b.box((0, -.014, z), (.066, .0032, .012), STEEL(), .001) for z in (.138, .207)]


@ob('rolo de massa', 'casa', None, 1.1, two=(.0, .0), bar=(.165, .0115))
def rolling_pin(b): w = tx(0xd9a566, 'woodx', 0xb07b3c); b.cyl((0, 0, 0), .030, .24, w, 32, 'x'); [b.cyl((s * .165, 0, 0), .0115, .080, tx(0xb3201f, 'paint'), 18, 'x') for s in (-1, 1)]; [b.ball((s * .206, 0, 0), .0140, tx(0xb3201f, 'paint'), 16, 10) for s in (-1, 1)]


@ob('faca de cozinha', 'casa', 'post', 1.60)
def knife(b): b.box((0, 0, -.005), (.016, .026, .110), tx(0x2a1d16, 'wood'), .006); [b.cyl((0, 0, z), .0035, .0175, STEEL(), 12, 'x') for z in (-.040, -.005, .030)]; b.box((0, 0, .056), (.018, .032, .010), STEEL(), .002); P = [(-.018, .060), (.018, .060), (.018, .150), (.012, .200), (.0, .228), (-.013, .175), (-.018, .130)]; b.prism(P, -.0014, .0014, CHROME(), R=np.array(((0, 0, 1), (1, 0, 0), (0, 1, 0)), float))


@ob('garfo', 'casa', 'pinch', 2.0)
def fork(b): s = STEEL(); b.push(R=rotz(math.pi / 2)); b.box((0, 0, -.045), (.0125, .0030, .075), s, .0013); b.box((0, 0, .020), (.0075, .0030, .065), s, .0012); b.box((0, -.0008, .060), (.0220, .0028, .022), s, .0012); [b.box((x, -.0008 - .0010, .086), (.0030, .0024, .036), s, .0009) for x in (-.0093, -.0031, .0031, .0093)]; b.pop()


@ob('colher', 'casa', 'pinch', 2.0)
def spoon(b): s = CHROME(); b.push(R=rotz(math.pi / 2)); b.box((0, 0, -.045), (.0125, .0030, .075), s, .0013); b.box((0, 0, .020), (.0070, .0030, .070), s, .0012); b.push((0, 0, .076), R=rotx(math.pi / 2)); G = [[(.0155 * u * cs(a), .0235 * u * sn(a), -.0075 * (1 - u * u) + q) for a in [TAU * i / 28 for i in range(29)]] for u in (.02, .4, .7, .9, 1) for q in (0,)]; b.grid(G, s); b.grid([[(x, y, z - .0014) for x, y, z in r] for r in G][::-1], s); b.pop(); b.pop()


@ob('controle remoto', 'tela', 'plate', 1.90)
def remote(b): b.box((0, 0, .012), (.044, .016, .150), DARK(), .006); b.cyl((-.012, .0092, .074), .0048, .0024, tx(0xe63946), 16, 'y'); [b.cyl((-.012 + .012 * i, .0092, .054 - .012 * j), .0040, .0022, tx(0xd9dde2, 'rubber'), 14, 'y') for i in range(3) for j in range(3)]; b.push((0, .0088, .006), R=rotx(math.pi / 2)); b.torus((0, 0, 0), .0125, .0026, tx(0x9aa0ab, 'rubber'), 26, 8); b.pop(); b.cyl((0, .0092, .006), .0060, .0024, tx(0xd9dde2, 'rubber'), 18, 'y'); [b.box((x, .0090, -.026), (.0075, .0020, .024), tx(0x9aa0ab, 'rubber'), .0010) for x in (-.012, .012)]; [b.box((-.012 + .012 * i, .0090, -.050), (.0085, .0020, .0050), tx(c, 'rubber'), .0008) for i, c in enumerate((0xe63946, 0x37b24d, 0x3a86c8))]; b.box((0, 0, .0878), (.018, .010, .001), surf(0x3a0a10, .1), 0)


@ob('papel higiênico', 'casa', 'post', 1.05)
def toilet_paper(b): w = tx(0xfbfaf6, 'paper'); b.lathe((0, 0, 0), [(.021, -.050), (.054, -.050), (.055, -.048), (.055, .048), (.054, .050), (.021, .050), (.021, -.050)], w, 44, caps=False); b.lathe((0, 0, 0), [(.0208, .0502), (.0195, .0502), (.0195, -.0502), (.0208, -.0502)], tx(0xb89b78, 'card'), 28, caps=False); [ring(b, r, .0500, .0004, tx(0xe6e3da, 'paper'), 40) for r in (.028, .034, .040, .046)]; b.box((.030, .0545, -.035), (.050, .0008, .100), w, 0)


@ob('guarda-chuva fechado', 'casa', 'post', 1.15)
def umbrella(b): b.cyl((0, 0, .20), .0050, .62, STEEL(), 14); b.lathe((0, 0, 0), [(.011, -.090), (.0135, -.080), (.0135, .095), (.010, .105)], tx(0x3b2417, 'wood', 0x5a3a22), 20); b.pipe([(0, .026 - .026 * cs(a), -.086 - .028 * sn(a)) for a in np.linspace(0, math.pi, 13)], .0105, tx(0x3b2417, 'wood', 0x5a3a22), 14); b.ball((0, .052, -.086), .0110, GOLD(), 14, 9); n = 8; Q = [[(r * (1 + .20 * cs(n * a + z * 14)) * cs(a), r * (1 + .20 * cs(n * a + z * 14)) * sn(a), z) for a in [TAU * i / 56 for i in range(57)]] for z, r in ((.120, .016), (.145, .030), (.22, .030), (.35, .022), (.46, .011), (.485, .006))]; b.grid(Q, cloth(0xd62828)); ring(b, .031, .180, .0036, cloth(0x9d0b22), 26); b.lathe((0, 0, .50), [(.0050, 0), (.0016, .030)], STEEL(), 12)


@ob('vela', 'casa', 'post', 1.72)
def candle(b): w = tx(0xfff4dc, 'glaze'); b.cyl((0, 0, .01), .0165, .110, w, 28); [b.ball((.0165 * cs(a), .0165 * sn(a), z), r, w, 9, 6, 1.7) for a, z, r in ((.3, .050, .0050), (1.9, .038, .0045), (3.6, .054, .0050), (4.9, .044, .0040))]; b.bar((0, 0, .064), (.001, 0, .076), .0011, surf(0x1a1512, .9), 6); b.smooth_lathe((.001, 0, .074), [(0, 0), (.0062, .008), (.0052, .018), (.0016, .032), (0, .037)], lit(0xffb347, 9), 16); b.lathe((0, 0, -.050), [(.030, 0), (.033, .004), (.020, .008), (.018, .014)], GOLD(), 28)


@ob('despertador', 'tela', 'under', 1.29)
def alarm_clock(b): m = tx(0x7a1f2b, 'paint'); b.box((0, 0, .032), (.125, .060, .060), m, .012); b.pic('', .098, .040, (0, .0315, .033), '+y', mat=screen_mat('alarm_lcd', 2.2)); b.box((0, .0302, .033), (.106, .0012, .048), DARK(), .0005); b.box((0, 0, .0655), (.050, .024, .010), tx(0xd9dde2), .004); [b.cyl((x, .008, .064), .0065, .006, tx(0xd9dde2), 16) for x in (-.042, .042)]; [b.cyl((x, y, .001), .006, .004, tx(0x111111, 'rubber'), 12) for x in (-.048, .048) for y in (-.02, .02)]


@ob('borrifador', 'casa', 'post', 1.29)
def spray(b): w = tx(0x12a4d9); b.lathe((0, 0, -.065), [(.030, -.050), (.036, -.044), (.036, .020), (.028, .036), (.0140, .046), (.0140, .072)], w, 32); b.wrap('spray', .0362, .0362, -.106, -.048); b.cyl((0, 0, .014), .0172, .022, WHITE(), 24); b.box((0, -.008, .042), (.026, .068, .036), WHITE(), .009); b.cyl((0, -.046, .046), .0085, .012, tx(0xd62828), 16, 'y'); b.pipe([(0, -.026, .026), (0, -.034, .008), (0, -.031, -.012)], .0055, tx(0xd62828), 10)


@ob('escova de dente', 'casa', 'pinch', 2.00)
def toothbrush(b): m = tx(0x2ec4b6); b.push(R=rotz(math.pi / 2)); b.box((0, 0, -.030), (.0120, .0085, .095), m, .0038); b.box((0, 0, .044), (.0062, .0052, .060), m, .0022); b.box((0, 0, .086), (.0115, .0052, .032), m, .0024); [b.cyl((-.0034 + .0034 * i, .0072, .0745 + .0045 * j), .0015, .0110, tx((0xffffff, 0x9fd8ff)[(i + j) % 2], 'rubber'), 7, 'y') for i in range(3) for j in range(6)]; b.pipe([(0, .0140 + .0016 * sn(t * 9), .073 + .024 * t) for t in np.linspace(0, 1, 14)], .0042, tx(0xf6fbff, 'glaze'), 9); b.pop()


@ob('patinho de borracha', 'casa', 'under', 1.38)
def duck(b): y = tx(0xffd21f, 'glaze'); b.smooth_lathe((0, 0, .026), [(0, -.026), (.030, -.024), (.041, -.008), (.040, .006), (.028, .018), (0, .024)], y, 36); b.push((0, .036, .040), R=rotx(-.7)); b.smooth_lathe((0, 0, 0), [(.018, -.012), (.010, .010), (0, .026)], y, 16); b.pop(); b.ball((0, -.020, .066), .026, y, 28, 18); b.push((0, -.045, .062), R=rotx(math.pi / 2)); b.smooth_lathe((0, 0, 0), [(.0115, -.004), (.0100, .006), (.0, .013)], tx(0xff7b00, 'glaze'), 18); b.pop(); [b.ball((s * .0125, -.0415, .072), .0042, surf(0x101010, .1), 12, 8) for s in (-1, 1)]; [b.ball((s * .037, .006, .032), .0155, y, 16, 10, .8) for s in (-1, 1)]


# ================================================================== screens and gadgets
def phone_(b, scr): b.box((0, 0, .022), (.078, .0105, .158), tx(0x1a1c22, 'metal'), .0042); b.box((0, .0050, .022), (.0745, .0016, .1545), surf(0x050609, .06, coat=.8), .0006); b.pic('', .0700, .1400, (0, .0061, .022), '+y', mat=screen_mat(scr)); b.box((-.022, -.0066, .082), (.026, .0032, .026), tx(0x2b2e36, 'metal'), .0014); [b.cyl((-.022 + .0062 * i, -.0086, .082 + .0062 * j), .0046, .0018, surf(0x07080c, .05, coat=1.), 18, 'y') for i, j in ((-1, 1), (1, -1), (1, 1))]; b.box((.0396, 0, .050), (.0012, .0040, .020), STEEL(), .0004)


@ob('celular: conversa', 'tela', 'plate', 1.75)
def phone(b, scr='phone_chat'): phone_(b, scr)


@ob('celular: chamada da vó', 'tela', 'plate', 1.75)
def phone_call(b): phone_(b, 'phone_call')


@ob('celular: mapa', 'tela', 'plate', 1.75)
def phone_map(b): phone_(b, 'phone_map')


@ob('celular: banco', 'tela', 'plate', 1.75)
def phone_bank(b): phone_(b, 'phone_bank')


@ob('tablet', 'tela', 'plate', 1.05)
def tablet(b, scr='tablet_game'): b.box((0, 0, .075), (.262, .0095, .196), tx(0x9aa0ab, 'metal'), .0042); b.box((0, .0046, .075), (.258, .0014, .192), surf(0x050609, .06, coat=.8), .0005); b.pic('', .236, .177, (0, .0056, .075), '+y', mat=screen_mat(scr)); b.cyl((-.1245, .0056, .075), .0022, .0006, surf(0x101828, .1), 10, 'y')


@ob('notebook', 'tela', 'tray', .95, out=.12)
def laptop(b, scr='laptop_mail'):
    m = tx(0xaeb4bd, 'metal'); b.box((0, 0, .008), (.300, .205, .014), m, .004); [b.box((-.126 + .0194 * i, .056 - .0194 * j, .0158), (.0168, .0168, .0026), tx(0x1d2026, 'rubber'), .0012) for i in range(14) for j in range(4)]; b.box((0, -.0216 - .001, .0158), (.110, .0168, .0026), tx(0x1d2026, 'rubber'), .0012); b.box((0, -.066, .0153), (.090, .052, .0008), tx(0x9fa6b0, 'metal'), .0003)
    b.push((0, .104, .012), R=rotx(-.30)); b.box((0, 0, .102), (.300, .0070, .200), m, .003); b.box((0, -.0036, .104), (.292, .0012, .190), DARK(), .0004); b.pic('', .272, .1700, (0, -.0045, .106), '-y', mat=screen_mat(scr)); b.pop(); b.cyl((0, .104, .012), .0062, .250, tx(0x50565f, 'metal'), 16, 'x')


@ob('maquininha: aprovado', 'tela', 'post', 1.29)
def card_reader(b, scr='pos_ok'):
    b.box((0, 0, .000), (.072, .030, .150), tx(0x2b3340), .009); b.box((0, .0145, .048), (.062, .004, .046), DARK(), .0015); b.pic('', .052, .039, (0, .0170, .048), '+y', mat=screen_mat(scr, 1.6)); [b.box((-.019 + .019 * i, .0158, .008 - .0130 * j), (.0145, .0040, .0092), tx(0xe8ebef, 'rubber'), .0014) for i in range(3) for j in range(3)]; [b.box((-.019 + .019 * i, .0158, -.0315), (.0145, .0040, .0092), tx(c, 'rubber'), .0014) for i, c in enumerate((0xe63946, 0xffc21a, 0x37b24d))]
    b.box((0, .002, -.072), (.058, .006, .012), DARK(), .001); b.push((0, -.004, .076)); n = 8; b.grid([[(x, .004 + .010 * t * t, .034 * t) for x in np.linspace(.026, -.026, 5)] for t in np.linspace(0, 1, n)], tx(0xfdfcf7, 'paper')); b.grid([[(x, .0036 + .010 * t * t, .034 * t) for x in np.linspace(-.026, .026, 5)] for t in np.linspace(0, 1, n)], tx(0xfdfcf7, 'paper')); b.pop()


@ob('maquininha: recusado', 'tela', 'post', 1.29)
def card_reader_no(b): card_reader(b, 'pos_no')


@ob('videogame portátil', 'tela', 'plate', 1.50)
def handheld(b): b.box((0, 0, .030), (.096, .024, .158), tx(0x2fb5a8), .009); b.box((0, .0118, .068), (.084, .0030, .066), tx(0x17324a), .0012); b.pic('', .064, .048, (0, .0136, .068), '+y', mat=screen_mat('handheld', .9)); b.box((.022, .0135, .010), (.030, .0050, .0095), DARK(), .0016); b.box((.022, .0135, .010), (.0095, .0050, .030), DARK(), .0016); [b.cyl((x, .0145, z), .0074, .0056, tx(0xffc21a), 20, 'y') for x, z in ((-.018, .004), (-.036, .013))]; [b.box((x, .0132, -.028), (.014, .0034, .0044), tx(0x6b7080, 'rubber'), .0012, R=roty(.4)) for x in (-.009, .010)]; [b.box((-.030 + .0056 * i, .0126, -.034 - .0024 * i), (.0022, .0010, .014), tx(0x1f7f76), 0, R=roty(.4)) for i in range(4)]


@ob('microfone', 'tela', 'post', 1.72)
def microphone(b): b.lathe((0, 0, 0), [(.0095, -.090), (.0115, -.086), (.0165, .040), (.0175, .046)], DARK(), 26); ring(b, .0185, .050, .0038, CHROME(), 28); b.ball((0, 0, .072), .0255, tx(0x9aa0ab, 'metal'), 28, 18); [b.push((0, 0, .072), R=rotz(a)) and (b.push(R=rotx(math.pi / 2)), b.torus((0, 0, 0), .0257, .0008, STEEL(), 34, 5), b.pop(), b.pop()) for a in [math.pi * i / 9 for i in range(9)]]; [ring(b, .0257 * cs(t), .072 + .0257 * sn(t), .0008, STEEL(), 30) for t in np.linspace(-1.1, 1.1, 8)]; b.box((0, -.0165, .018), (.0080, .0040, .018), tx(0xe63946), .0015)


@ob('rádio comunicador', 'tela', 'post', 1.66)
def walkie(b): b.box((0, 0, .005), (.050, .030, .118), tx(0x2b2f26, 'rubber'), .007); b.cyl((-.016, 0, .110), .0062, .095, tx(0x16181b, 'rubber'), 16, r2=.0042); b.cyl((.012, 0, .071), .0085, .014, tx(0x16181b, 'rubber'), 20); b.pic('', .034, .0204, (0, .0162, .040), '+y', mat=screen_mat('radio_lcd', 1.6)); [b.box((0, .0156, .014 - .0060 * i), (.032, .0014, .0028), DARK(), .0004) for i in range(5)]; [b.box((-.011 + .011 * i, .0158, -.030 - .010 * j), (.0080, .0024, .0064), tx(0xd9dde2, 'rubber'), .0009) for i in range(3) for j in range(2)]; b.box((.0262, 0, .018), (.0030, .014, .034), tx(0xffb703, 'rubber'), .0012)


@ob('câmera', 'tela', 'post', 1.5)
def camera(b): k = tx(0x1b1d22, 'leather'); b.box((-.042, 0, 0), (.112, .042, .078), k, .008); b.box((0, -.004, 0), (.030, .052, .082), tx(0x141519, 'rubber'), .010); b.box((-.046, 0, .046), (.044, .036, .022), tx(0x2b2e36, 'metal'), .005); b.push((-.050, -.022, -.002), R=rotx(math.pi / 2)); b.lathe((0, 0, 0), [(.033, 0), (.033, .022), (.030, .024), (.030, .046), (.0325, .048), (.0325, .056), (.027, .056), (.024, .046)], tx(0x202329), 40); b.cyl((0, 0, .0475), .0245, .002, surf(0x1a2a5a, .02, coat=1.), 32); ring(b, .0315, .030, .0012, tx(0xc1121f), 40); [b.box((.0332 * cs(a), .0332 * sn(a), .011), (.0014, .0030, .016), DARK(), 0, rz=math.degrees(a)) for a in [TAU * i / 34 for i in range(34)]]; b.pop(); b.pic('', .066, .044, (-.050, .0222, -.004), '+y', mat=screen_mat('camera_lcd')); b.cyl((.002, -.012, .044), .0068, .006, STEEL(), 18); b.cyl((-.084, .0, .043), .011, .009, tx(0x2b2e36, 'metal'), 22)


@ob('fone de ouvido', 'tela', 'handle', 1.1)
def headphones(b): m = tx(0xe63946); X = [(.105 * np.sign(cs(a)) * abs(cs(a)) ** .55, 0, -.120 + .120 * abs(sn(a)) ** .55) for a in np.linspace(0, math.pi, 31)]; b.pipe(X, .0085, m, 14); b.cyl((0, 0, -.0010), .0125, .150, tx(0x1b1d22, 'leather'), 20, 'x'); [(b.cyl((s * .100, 0, -.150), .034, .026, m, 32, 'x'), b.cyl((s * .080, 0, -.150), .031, .018, tx(0x1b1d22, 'leather'), 32, 'x'), b.cyl((s * .1140, 0, -.150), .018, .003, STEEL(), 26, 'x')) for s in (-1, 1)]


@ob('calculadora', 'tela', 'plate', 1.88)
def calculator(b): b.box((0, 0, .022), (.082, .014, .134), tx(0x3b4250), .005); b.box((0, .0072, .068), (.070, .0020, .024), DARK(), .0008); b.pic('', .058, .0205, (0, .0085, .068), '+y', mat=screen_mat('calc_lcd', .8)); [b.box((.026 - .0174 * i, .0084, .042 - .0150 * j), (.0138, .0044, .0112), tx((0xe8ebef, 0xe8ebef, 0xe8ebef, 0xff9f1c)[i], 'rubber'), .0016) for i in range(4) for j in range(5)]


@ob('ferro de passar', 'casa', 'handle', 1.05)
def iron(b):
    b.push((0, 0, -.135)); P = [(-.060, .120), (.060, .120), (.060, -.020), (.040, -.090), (0, -.150), (-.040, -.090), (-.060, -.020)]; P = [(y, -x) for x, y in P]; b.prism(P, 0, .008, CHROME()); b.prism([(x * .95, y * .95) for x, y in P], .008, .044, tx(0x3a86c8)); b.prism([(x * .78, y * .72) for x, y in P], .044, .058, WHITE()); b.pop(); b.cyl((0, 0, 0), .0125, .200, tx(0x22252b, 'rubber'), 20, 'x'); [b.box((x, 0, -.040), (.020, .024, .086), tx(0x3a86c8), .006) for x in (-.106, .106)]; b.cyl((.0, 0, -.076), .014, .006, tx(0xffb703), 20)


# ================================================================== gym
@ob('halter', 'academia', 'post', 1.3)
def dumbbell(b): b.cyl((0, 0, 0), .0125, .200, tx(0xc6ccd2, 'cast'), 20); [ring(b, .0127, -.090 + .012 * i, .0008, tx(0x9aa0ab, 'cast'), 20) for i in range(16)]; [(b.cyl((0, 0, s * .127), .046, .052, tx(0x1b1d22, 'rubber'), 6), b.cyl((0, 0, s * .1535), .024, .002, tx(0xd62828), 24), ring(b, .030, s * .153, .0014, tx(0xf6f4ee), 28)) for s in (-1, 1)]


@ob('kettlebell', 'academia', 'handle', 1.1)
def kettlebell(b): m = tx(0x23262b, 'cast'); P = [(-.046, 0, -.116), (-.092, 0, -.060), (-.096, 0, -.022), (-.080, 0, 0), (.080, 0, 0), (.096, 0, -.022), (.092, 0, -.060), (.046, 0, -.116)]; b.ball((0, 0, -.165), .078, m, 40, 24, .96); b.cyl((0, 0, -.238), .048, .010, m, 32); b.pipe(P, .0145, m, 16); [b.cyl((0, s * .0760, -.162), .034, .006, tx(0xffb703, 'paint'), 32, 'y') for s in (-1, 1)]


@ob('corda de pular', 'academia', 'post', 1.50)
def jump_rope(b): [b.lathe((x, 0, 0), [(.012, -.085), (.0165, -.075), (.0150, 0), (.0165, .085), (.012, .095)], tx(0xe63946, 'rubber'), 20) for x in (0,)]; [ring(b, .0158, -.060 + .014 * i, .0012, tx(0x9d0b22, 'rubber'), 20) for i in range(10)]; b.pipe([(.020 * sn(t * 12) * t, -.012 * t, -.085 - .20 * t) for t in np.linspace(0, 1, 50)], .0032, DARK(), 8)


@ob('barra com anilhas', 'academia', None, 1.0, two=(0, 0), bar=(.42, .016))
def barbell(b):
    s = STEEL(); b.cyl((0, 0, 0), .016, 1.36, s, 22, 'x')
    for q in (-1, 1):
        b.cyl((q * .86, 0, 0), .026, .38, s, 26, 'x'); b.cyl((q * .672, 0, 0), .036, .018, s, 28, 'x')
        for x, r, w, c in ((.708, .225, .052, 0xc1121f), (.762, .200, .046, 0x1f5fd0), (.808, .150, .036, 0xffb703)): b.push((q * x, 0, 0), R=roty(math.pi / 2)); b.lathe((0, 0, 0), [(.030, -w * .3), (r * .42, -w * .3), (r * .46, -w * .22), (r * .74, -w * .22), (r * .78, -w * .5), (r * .985, -w * .5), (r, -w * .4), (r, w * .4), (r * .985, w * .5), (r * .78, w * .5), (r * .74, w * .22), (r * .46, w * .22), (r * .42, w * .3), (.030, w * .3)], tx(c, 'rubber'), 48, caps=False); b.pop()
        b.cyl((q * .840, 0, 0), .040, .020, DARK(), 24, 'x')


# ================================================================== signature things
@ob('anel (caixinha)', 'especial', 'under', 1.51, out=.12)
def ring_box(b): v = tx(0x7b1e3a, 'fur'); b.box((0, 0, .014), (.058, .058, .028), v, .006); b.box((0, 0, .0275), (.050, .050, .004), tx(0xfff4e3, 'fur'), .001); b.push((0, .0265, .0225), R=rotx(-1.25)); b.box((0, -.029, .012), (.058, .058, .024), v, .006); b.box((0, -.031, .001), (.048, .046, .004), tx(0xfff4e3, 'fur'), .001); b.cyl((0, .000, .003), .0032, .046, GOLD(), 14, 'x'); b.pop(); b.push((0, -.002, .040), R=rotx(math.pi / 2)); b.torus((0, 0, 0), .0110, .0017, GOLD(), 36, 10); b.pop(); b.lathe((0, -.002, .0505), [(.0, 0), (.0072, .0075), (.0050, .0110)], surf(0xdff6ff, .0, coat=1., alpha=.75), 8)


@ob('urso de pelúcia', 'especial', 'post', 1.15)
def plush(b):
    f, l = tx(0xb5793f, 'fur', 0xd09a5c), tx(0xe9cfa4, 'fur'); b.smooth_lathe((0, 0, 0), [(0, -.062), (.034, -.056), (.044, -.030), (.040, .010), (.026, .036), (0, .042)], f, 28); b.ball((0, 0, .078), .043, f, 28, 18, .94); [b.ball((s * .034, 0, .112), .0165, f, 16, 10) for s in (-1, 1)]; [b.ball((s * .034, -.009, .112), .0105, l, 12, 8) for s in (-1, 1)]; b.ball((0, -.034, .068), .0205, l, 20, 12, .8); b.ball((0, -.0530, .074), .0062, surf(0x1a1210, .2, coat=.6), 14, 9, .75); [b.ball((s * .0170, -.0385, .090), .0050, surf(0x101010, .06, coat=1.), 14, 9) for s in (-1, 1)]
    [b.push((s * .042, -.004, .014), R=roty(s * 2.2)) and (b.smooth_lathe((0, 0, 0), [(0, -.012), (.013, -.004), (.0170, .018), (.0160, .044), (0, .056)], f, 16), b.pop()) for s in (-1, 1)]; [b.push((s * .026, -.012, -.050), R=roty(s * .5) @ rotx(2.2)) and (b.smooth_lathe((0, 0, 0), [(0, -.014), (.017, -.004), (.0200, .024), (.0195, .046), (0, .060)], f, 18), b.pop()) for s in (-1, 1)]; [b.box((s * .011, -.034, .034), (.020, .008, .015), cloth(0xd62828), .003, R=roty(s * .35)) for s in (-1, 1)]; b.ball((0, -.037, .034), .0060, cloth(0xd62828), 10, 7)


@ob('troféu', 'especial', 'post', 1.1)
def trophy(b): g = GOLD(); b.lathe((0, 0, .0), [(.0, .035), (.020, .040), (.044, .070), (.052, .110), (.054, .140), (.0505, .140), (.048, .112), (.040, .075), (0, .050)], g, 40); b.lathe((0, 0, 0), [(.026, -.060), (.022, -.050), (.0105, -.036), (.0095, .020), (.016, .032), (.012, .040)], g, 28); [b.pipe([(s * (.050 + .030 * sn(a)), 0, .104 - .026 * cs(a) * 1.1) for a in np.linspace(0, math.pi, 13)], .0050, g, 10) for s in (-1, 1)]; b.box((0, 0, -.078), (.072, .072, .034), tx(0x3b2417, 'wood', 0x5a3a22), .005); b.box((0, -.0368, -.078), (.046, .0016, .018), GOLD(), .0005); b.star((0, -.0515, .100), .0200, .0036, tx(0xfff1a8, 'metal'), R=rotx(math.pi / 2))


@ob('presente', 'especial', None, 1.0, two=(.13, .11))
def gift(b): b.box((0, 0, .10), (.26, .26, .20), cloth((0x2a9d8f, 'dots', 0xffffff, None, .055), rough=.4), .004); b.box((0, 0, .215), (.274, .274, .040), tx(0x1f8377, 'card'), .005); r = tx(0xffc21a, 'glaze'); [b.push((0, 0, 0), a) and (b.box((0, 0, .118), (.034, .2760, .2370), r, .001), b.pop()) for a in (0, 90)]; [b.pipe([(s * (.010 + .070 * sn(a)) * cs(q), s * (.010 + .070 * sn(a)) * sn(q), .238 + .060 * abs(sn(a)) * sn(a * .5) * 1.2) for a in np.linspace(0, math.pi, 16)], .0095, r, 8) for s in (-1, 1) for q in (.5, 2.0)]; b.ball((0, 0, .248), .021, r, 16, 10)


@ob('lupa', 'especial', 'post', 1.40)
def magnifier(b): b.lathe((0, 0, 0), [(.010, -.075), (.0140, -.066), (.0115, -.010), (.0140, .030), (.0100, .040)], tx(0x3b2417, 'wood', 0x5a3a22), 22); ring(b, .0118, .044, .0030, GOLD(), 22); b.bar((0, 0, .044), (0, 0, .062), .0050, GOLD(), 14); b.push((0, 0, .114), R=rotx(math.pi / 2)); b.torus((0, 0, 0), .052, .0052, GOLD(), 52, 12); b.smooth_lathe((0, 0, 0), [(.0500, -.0006), (.030, .0042), (0, .0060)], surf(0xe9f7ff, .0, trans=1., alpha=.35), 40); b.smooth_lathe((0, 0, 0), [(0, -.0060), (.030, -.0042), (.0500, .0006)], surf(0xe9f7ff, .0, trans=1., alpha=.35), 40); b.pop()


@ob('megafone', 'especial', 'post', 1.1)
def megaphone(b): w, r = tx(0xf6f4ee, 'paint'), tx(0xd62828, 'paint'); b.box((0, 0, -.002), (.026, .034, .200), tx(0x22252b, 'rubber'), .009); b.box((0, 0, .104), (.024, .060, .018), r, .005); R = rotx(math.pi / 2); b.lathe((0, 0, .143), [(.026, -.090), (.031, .010), (.050, .080), (.092, .150), (.097, .152)], w, 44, caps=False, R=R); b.lathe((0, 0, .143), [(.095, .1515), (.089, .149), (.047, .079), (.028, .010), (0, .009)], tx(0x5a1010), 44, caps=False, R=R); b.push((0, -.152, .143), R=R); b.torus((0, 0, 0), .0955, .0050, r, 52, 10); b.pop(); b.cyl((0, .092, .143), .0300, .022, r, 34, 'y'); b.lathe((0, 0, .143), [(.012, .06), (.020, .10), (0, .118)], tx(0x9aa0ab, 'metal'), 24, R=R)


@ob('frasco de ciência', 'especial', 'post', 1.2)
def flask(b, c=0x49ff7a): g = surf(0xe6f7ff, .02, coat=1., alpha=.22); b.lathe((0, 0, .0), [(.034, -.215), (.054, -.206), (.053, -.194), (.0160, -.085), (.0150, .092), (.0190, .096), (.0190, .102)], g, 36, caps=False); b.lathe((0, 0, 0), [(.032, -.2125), (.0510, -.204), (.0500, -.195), (.0315, -.140), (0, -.140)], surf(c, .1, emit=.9, alpha=.85), 34); q = rnd(4); [b.ball((x * .7, y * .7, -.137 + q.uniform(0, .030)), q.uniform(.0025, .0050), surf(c, .1, emit=1.6, alpha=.7), 10, 7) for x, y in disc_pts(9, .016)]; [b.box((0, -.0465 + .0056 * i, -.176 + .0165 * i), (.012 - .003 * (i % 2), .0006, .0012), WHITE(), 0) for i in range(4)]


@ob('tubo de ensaio', 'especial', 'pinch', 2.00)
def test_tube(b, c=0xff4fd8): g = surf(0xe6f7ff, .02, coat=1., alpha=.22); b.smooth_lathe((0, 0, 0), [(0, -.062), (.0060, -.060), (.0088, -.052), (.0090, .030), (.0112, .034)], g, 24); b.smooth_lathe((0, 0, 0), [(0, -.0600), (.0050, -.0585), (.0075, -.051), (.0076, .004), (0, .004)], surf(c, .1, emit=1.2, alpha=.9), 22); b.cyl((0, 0, .038), .0090, .014, tx(0xb98048, 'card'), 20)


@ob('bola de cristal', 'especial', 'under', 1.00)
def crystal_ball(b): b.lathe((0, 0, 0), [(.046, 0), (.050, .006), (.036, .016), (.030, .024), (.038, .032)], GOLD(), 36); [b.ball((.044 * cs(a), .044 * sn(a), .008), .0062, tx(0x7b2cbf, 'glaze'), 12, 8) for a in [TAU * i / 8 for i in range(8)]]; b.ball((0, 0, .080), .056, surf(0xcdb4ff, .0, coat=1., alpha=.35), 44, 28); q = rnd(2); [b.ball((.026 * cs(a) * u, .026 * sn(a) * u, .080 + .022 * h), q.uniform(.006, .014), surf((0xb388ff, 0xff9cf0, 0x8ad4ff)[i % 3], .3, emit=1.4, alpha=.5), 14, 9) for i, (a, u, h) in enumerate([(i * 2.4, q.uniform(.2, 1), q.uniform(-1, 1)) for i in range(11)])]


@ob('varinha mágica', 'especial', 'post', 1.70)
def wand(b): b.cyl((0, 0, .025), .0072, .190, tx(0x17181d, 'paint'), 20); [b.cyl((0, 0, z), .0078, .026, WHITE(), 20) for z in (-.062, .112)]; b.star((0, 0, .148), .030, .0050, lit(0xffe066, 2.2), R=rotx(math.pi / 2))


@ob('algemas', 'especial', 'pinch', 1.90)
def handcuffs(b):
    s = STEEL(); up = roty(math.pi / 2); b.push((0, 0, 0))
    for z, a in ((-.034, 0), (-.152, .35)):
        b.push((0, 0, z), R=up); b.torus((0, 0, 0), .030, .0052, s, 40, 10); b.pop(); b.box((0, 0, z - .030 if z > -.1 else z + .030), (.0135, .034, .020), s, .003); b.cyl((0, .008, z - .030 if z > -.1 else z + .030), .0022, .0145, DARK(), 10, 'x'); [b.box((0, .0335 * cs(q), z + .0335 * sn(q)), (.0075, .004, .0025), s, 0, R=rotx(q)) for q in np.linspace(.3, 1.6, 9)]
    for i in range(4): b.push((0, 0, -.0790 - .0095 * i), R=rotz(math.pi / 2 * (i % 2)) @ rotx(math.pi / 2)); b.torus((0, 0, 0), .0072, .0020, s, 20, 7); b.pop()
    b.pop()


@ob('apito', 'especial', 'pinch', 1.68)
def whistle(b): m = tx(0xffb703, 'metal', 0xffd98a); b.push((0, 0, 0), R=rotz(-math.pi / 2)); b.cyl((.0, 0, .010), .0150, .0180, m, 30, 'y'); b.box((.0190, 0, .0190), (.032, .0170, .0120), m, .0022); b.box((.0135, 0, .0258), (.010, .0130, .0020), surf(0x1a1206, .8), 0); b.push((-.018, 0, .010), R=rotx(math.pi / 2)); b.torus((0, 0, 0), .0052, .0015, STEEL(), 20, 7); b.pop(); b.pop()


@ob('placa de pare', 'especial', 'post', 1.05)
def stop_paddle(b): b.cyl((0, 0, -.01), .0125, .190, tx(0xc98d4e, 'wood', 0x9a6228), 20); P = [(.092 * cs(math.pi / 8 + TAU * i / 8), .172 + .092 * sn(math.pi / 8 + TAU * i / 8)) for i in range(8)]; R = np.array(((1, 0, 0), (0, 0, -1), (0, 1, 0)), float); b.prism(P, -.004, .004, WHITE(), R=R); b.prism([(x * .94, .172 + (y - .172) * .94) for x, y in P], -.0047, .0047, tx(0xc1121f, 'paint'), R=R); [b._pf([[(x * .94, s * .0053, .172 + (y - .172) * .94) for x, y in P][::-s]], [[(.5 - s * x / .19, .5 + (y - .172) / .19) for x, y in P][::-s]], pic('stop', .35, .4)) for s in (1, -1)]


@ob('martelo de juiz', 'especial', 'post', 1.34)
def gavel(b): w = tx(0x6b3f22, 'wood', 0x8a5a34); b.lathe((0, 0, 0), [(.0085, -.090), (.0140, -.078), (.0095, -.050), (.0125, .0), (.0085, .090), (.0095, .140)], w, 24); b.push((0, 0, .160), R=rotx(math.pi / 2)); b.lathe((0, 0, 0), [(.026, -.056), (.031, -.050), (.031, -.036), (.0265, -.030), (.0265, .030), (.031, .036), (.031, .050), (.026, .056)], w, 36); [ring(b, .0275, z, .0024, GOLD(), 36) for z in (-.022, .022)]; b.pop()


@ob('prancheta', 'papel', 'plate', 1.05)
def clipboard(b): b.box((0, 0, .080), (.190, .0060, .270), tx(0x9a6a3c, 'card', 0xb98350), .0025); b.push((0, .0044, 0)); sheet(b, 'contract', .170, .232, .070, .0008, .0010); b.pop(); b.box((0, .0085, .196), (.082, .0120, .024), CHROME(), .004); b.cyl((0, .0150, .204), .0062, .070, CHROME(), 18, 'x')


@ob('balão', 'especial', 'pinch', 1.1)
def balloon(b, c=0xff3d7f): m = surf(c, .12, coat=1., alpha=.93); b.smooth_lathe((0, 0, .62), [(0, -.128), (.006, -.124), (.030, -.104), (.075, -.050), (.098, .015), (.090, .070), (.056, .106), (0, .120)], m, 40); b.lathe((0, 0, .492), [(.0100, -.010), (.0030, 0)], m, 14); b.pipe([(.004 * sn(t * 11), .004 * cs(t * 8), -.14 + .622 * t) for t in np.linspace(0, 1, 46)], .0016, WHITE(), 6)


@ob('bola de basquete', 'especial', 'ball', .92, out=.32)
def basketball(b): m, k = tx(0xe07020, 'leather', 0xc85a14), tx(0x1a1512, 'rubber'); r = .115; b.ball((0, 0, 0), r, m, 48, 30); [b.push(R=q) and (b.torus((0, 0, 0), r * .9925, .0024, k, 64, 6), b.pop()) for q in (rotx(0), rotx(math.pi / 2), roty(math.pi / 2))]; [b.push((s * r * .596, 0, 0), R=roty(math.pi / 2)) and (b.torus((0, 0, 0), r * .794, .0024, k, 56, 6), b.pop()) for s in (-1, 1)]


@ob('mala de viagem', 'transporte', 'handle', 1.0)
def suitcase(b):
    c = tx(0x2a6fd0, 'paint'); b.push((0, 0, -.305)); b.box((0, 0, 0), (.340, .180, .440), c, .024); [b.box((-.140 + .040 * i, s * .0905, 0), (.018, .008, .400), c, .0036) for i in range(8) for s in (-1, 1)]; b.box((0, 0, 0), (.345, .010, .446), tx(0x1b1d22, 'rubber'), .003); [b.box((sx * .160, sy * .080, sz * .210), (.036, .036, .036), tx(0x1d4f9a), .010) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]; [(b.cyl((sx * .130, sy * .060, -.245), .0210, .018, tx(0x1b1d22, 'rubber'), 24, 'x'), b.box((sx * .130, sy * .060, -.226), (.030, .030, .016), STEEL(), .003)) for sx in (-1, 1) for sy in (-1, 1)]; b.pop()
    b.cyl((0, 0, 0), .0125, .200, tx(0x22252b, 'rubber'), 20, 'x'); [b.box((s * .105, 0, -.038), (.016, .024, .094), tx(0x22252b), .005) for s in (-1, 1)]; b.box((.10, -.0960, -.17), (.060, .0012, .040), tx(0xffd23f, 'paper'), 0)


@ob('maleta', 'transporte', 'handle', 1.0)
def briefcase(b): m = tx(0x4a2a18, 'leather', 0x6b4226); b.push((0, 0, -.215)); b.box((0, 0, 0), (.380, .090, .260), m, .012); b.box((0, 0, 0), (.384, .008, .264), GOLD(), .002); [(b.box((x, -.0465, .096), (.040, .006, .026), GOLD(), .002), b.cyl((x, -.0500, .096), .0062, .004, STEEL(), 14, 'y')) for x in (-.125, .125)]; [b.box((sx * .178, sy * .036, sz * .118), (.030, .022, .030), GOLD(), .006) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]; b.pop(); b.cyl((0, 0, 0), .0125, .200, m, 20, 'x'); [b.box((s * .105, 0, -.038), (.016, .022, .092), GOLD(), .004) for s in (-1, 1)]


@ob('sacola de compras', 'transporte', 'handle', 1.0)
def shopping_bag(b, c=0xf28482):
    m = tx(c, 'card'); b.push((0, 0, -.225)); w, d, h = .120, .050, .130; [b.box((s * w, 0, 0), (.0024, 2 * d, 2 * h), m, .0006) for s in (-1, 1)]; [b.box((0, s * d, 0), (2 * w, .0024, 2 * h), m, .0006) for s in (-1, 1)]; b.box((0, 0, -h), (2 * w, 2 * d, .003), m, .0006); q = rnd(3); [b.smooth_lathe((x, y, .118), [(.0, -.03), (.038, -.02), (.030, .020), (.010, .042 + .012 * (i % 2)), (0, .046)], tx((0xffffff, 0xffe0ea)[i % 2], 'paper'), 9) for i, (x, y) in enumerate(((-.070, 0), (0, .008), (.070, -.006)))]; [b.box((0, s * (d + .0018), .01), (.100, .0010, .060), WHITE(), .0003) for s in (-1, 1)]; [b.star((0, s * .0530, .01), .024, .0008, tx(c, 'card'), R=rotx(math.pi / 2)) for s in (-1, 1)]; b.pop()
    [b.pipe([(.058, s * .050, -.105), (.048, s * .018, -.030), (.034, s * .003, -.002), (-.034, s * .003, -.002), (-.048, s * .018, -.030), (-.058, s * .050, -.105)], .0042, cloth(0xffffff), 9) for s in (-1, 1)]; b.cyl((0, 0, 0), .0075, .070, cloth(0xffffff), 14, 'x')


@ob('caixa de papelão', 'transporte', None, 1.0, two=(.20, .14))
def cardboard_box(b): m = tx(0xb8926a, 'card', 0xa57f58); b.box((0, 0, .14), (.40, .32, .28), m, .002); [b.pic('fragile', .26, .187, (0, s * .1616, .14), f) for s, f in ((1, '+y'), (-1, '-y'))]; [b.box((0, s * .081, .2815), (.402, .159, .003), m, .0008) for s in (-1, 1)]; t = surf(0xd9b277, .15, coat=.6); b.box((0, 0, .2835), (.404, .050, .0008), t, 0); [b.box((s * .2012, 0, .245), (.0008, .050, .076), t, 0) for s in (-1, 1)]


@ob('saco de lixo', 'casa', 'post', .95, drop=-.22)
def trash_bag(b):
    n = 40; Q = [[(r * (1 + .07 * sn(5 * a + z * 30) + .05 * sn(11 * a)) * cs(a), r * (1 + .07 * sn(5 * a + z * 30) + .05 * sn(9 * a + 1)) * sn(a), z) for a in [TAU * i / n for i in range(n + 1)]] for z, r in ((-.400, .02), (-.395, .09), (-.33, .135), (-.23, .150), (-.13, .115), (-.06, .050), (-.030, .020), (.030, .018), (.050, .030), (.075, .050))]; b.grid(Q, surf(0x17191d, .22, coat=.5)); ring(b, .022, -.034, .0050, tx(0xd62828), 22)


@ob('caixa de ferramentas', 'ferramenta', 'handle', 1.0)
def toolbox(b): r = tx(0xc1121f, 'paint'); b.push((0, 0, -.180)); b.box((0, 0, 0), (.340, .160, .130), r, .008); b.box((0, 0, .076), (.346, .166, .026), r, .008); [(b.box((x, -.0840, .060), (.036, .008, .044), STEEL(), .003)) for x in (-.100, .100)]; b.box((0, -.0812, -.010), (.150, .002, .044), WHITE(), .0006); [b.box((-.050 + .025 * i, -.0824, -.010), (.016, .0014, .024 - .004 * (i % 2)), DARK(), .0003) for i in range(5)]; b.pop(); b.cyl((0, 0, 0), .0125, .205, DARK(), 20, 'x'); [b.box((s * .108, 0, -.044), (.014, .024, .100), STEEL(), .003) for s in (-1, 1)]


@ob('lanterna', 'ferramenta', 'post', 1.60)
def flashlight(b): b.lathe((0, 0, 0), [(.0150, -.070), (.0165, -.066), (.0165, .040), (.0240, .062), (.0260, .066), (.0260, .084), (.0230, .085)], DARK(), 32, caps=True); [ring(b, .0168, -.052 + .0065 * i, .0011, DARK(), 26) for i in range(12)]; b.cyl((0, 0, .0856), .0218, .0016, lit(0xfff6d6, 7), 28); b.box((0, -.0170, .034), (.0085, .0050, .014), tx(0xffb703, 'rubber'), .0015)


@ob('buquê', 'especial', 'post', 1.15)
def bouquet(b):
    b.push((0, 0, .070)); P = [(.014, -.085), (.0165, .0), (.034, .055), (.066, .090)]; b.lathe((0, 0, 0), P, tx(0xe9f0e2, 'paper'), 26, caps=False); b.lathe((0, 0, 0), [(x - .0015, z) for x, z in P[::-1]], tx(0xcfe0c4, 'paper'), 26, caps=False); b.cyl((0, 0, -.083), .0135, .002, tx(0x3c8c3a), 20); ring(b, .0185, .004, .0040, tx(0xe63980, 'glaze'), 24); [b.pipe([(0, -.018, .004), (s * .020, -.026, .010), (s * .026, -.027, .002), (s * .012, -.024, -.006), (s * .020, -.026, -.040)], .0032, tx(0xe63980, 'glaze'), 8) for s in (-1, 1)]
    for i, (x, y) in enumerate(disc_pts(14, .062)):
        z = .100 + .034 * (1 - (x * x + y * y) / .0040); c, d = ((0xd11f3a, 0x8f0f24), (0xff7eb6, 0xd94f8c), (0xfff4e3, 0xf0d9b8))[i % 3]; b.pipe([(x * .12, y * .12, -.03), (x * .2, y * .2, 0), (x * .40, y * .40, .055), (x, y, z)], .0018, tx(0x3c8c3a), 6); m = tx(c, 'fruit', d)
        for k, (r, h, n) in enumerate(((.0165, .010, 6), (.0120, .015, 5), (.0070, .018, 4))):                    # three crowns of petals round a bud
            for j in range(n): a = TAU * j / n + k * .7; b.push((x, y, z), R=rotz(a)); b.grid([[(r * (.35 + .75 * u) * cs(v * 1.05), r * (.35 + .75 * u) * sn(v * 1.05), h * u ** .8 - .004 * u ** 4) for v in np.linspace(-1, 1, 5)] for u in np.linspace(0, 1, 5)][::-1], m); b.grid([[(r * (.35 + .75 * u) * cs(v * 1.05) + .0008, r * (.35 + .75 * u) * sn(v * 1.05), h * u ** .8 - .004 * u ** 4) for v in np.linspace(-1, 1, 5)] for u in np.linspace(0, 1, 5)], m); b.pop()
        b.ball((x, y, z + .009), .0050, m, 10, 7)
    for i in range(12): a = i * TAU / 12 + .2; G = [[((.056 + .036 * u) * cs(a + (v - .5) * .34 * sn(math.pi * u)), (.056 + .036 * u) * sn(a + (v - .5) * .34 * sn(math.pi * u)), .094 + .026 * u - .02 * u * u) for u in np.linspace(0, 1, 6)] for v in (0, .5, 1)]; b.grid(G, tx(0x4a9a3a, 'fruit')); b.grid([[(x, y, z - .0006) for x, y, z in g] for g in G][::-1], tx(0x4a9a3a, 'fruit'))
    b.pop()


@ob('regador', 'casa', 'handle', 1.05)
def watering_can(b): m = tx(0x5aa469, 'paint'); b.push((0, -.0, -.150)); b.lathe((0, 0, 0), [(.052, -.062), (.057, -.056), (.050, .054), (.046, .058)], m, 36); [ring(b, r, z, .0022, m, 36) for r, z in ((.0565, -.045), (.0505, .046))]; b.bar((.048, 0, -.030), (.150, 0, .070), .0110, m, 18, r2=.0075); b.push((.156, 0, .076), R=roty(.8)); b.lathe((0, 0, 0), [(.009, -.010), (.026, .012), (.026, .016)], m, 26); [b.cyl((x, y, .0168), .0016, .001, DARK(), 7) for x, y in disc_pts(17, .021)]; b.pop(); b.pop(); b.pipe([(-.046, 0, -.098), (-.094, 0, -.068), (-.100, 0, -.024), (-.084, 0, 0), (.084, 0, 0), (.100, 0, -.024), (.094, 0, -.068), (.046, 0, -.098)], .0088, m, 14)


@ob('sino de recepção', 'especial', 'under', 1.5)
def desk_bell(b): b.lathe((0, 0, 0), [(.042, 0), (.044, .004), (.040, .010)], DARK(), 36); b.smooth_lathe((0, 0, .010), [(.039, 0), (.038, .010), (.031, .024), (.017, .034), (.004, .037), (0, .0372)], GOLD(), 40); b.cyl((0, 0, .050), .0040, .010, STEEL(), 14); b.cyl((0, 0, .056), .0085, .006, STEEL(), 20)


@ob('extintor', 'casa', 'handle', .85)
def extinguisher(b): r = tx(0xd11a1a, 'paint'); b.push((0, 0, -.320)); b.lathe((0, 0, 0), [(.062, -.200), (.068, -.190), (.068, .120), (.054, .170), (.022, .196), (.020, .215)], r, 40); b.box((0, -.0685, .02), (.080, .0016, .110), WHITE(), .0005); [b.box((0, -.0700, .054 - .016 * i), (.060 - .012 * (i % 2), .0012, .006), tx(0xc1121f), 0) for i in range(6)]; ring(b, .068, -.150, .0030, DARK(), 40); b.pop(); b.cyl((0, 0, -.090), .0200, .034, STEEL(), 24); b.box((0, 0, -.072), (.236, .020, .010), DARK(), .003); b.cyl((0, 0, 0), .0100, .220, DARK(), 18, 'x'); [b.box((s * .113, 0, -.036), (.012, .018, .080), DARK(), .003) for s in (-1, 1)]; b.cyl((0, -.0240, -.090), .0135, .010, WHITE(), 22, 'y'); b.pipe([(.018, 0, -.092), (.070, 0, -.098), (.090, 0, -.150), (.082, -.010, -.320)], .0072, tx(0x17181b, 'rubber'), 12); b.lathe((.081, -.011, -.380), [(.016, 0), (.0085, .060)], DARK(), 18)


if __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True); N = sys.argv[1:] or list(OB); G = {}
    for k in N:
        o = make(k); d = o.dimensions; G.setdefault(OB[k]['group'], []).append(k); print(f"{k:16s} {OB[k]['grip'] or 'two':7s} {d.x*100:5.1f} x {d.y*100:5.1f} x {d.z*100:5.1f} cm  {len(o.data.vertices)} verts")
    print(len(N), 'objects', {g: len(v) for g, v in G.items()})
