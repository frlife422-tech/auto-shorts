"""Episode 2, Celebrated Too Soon (stadium: Cris R7, Bix in goal, Brutus as the referee). Commands: see epi.py."""
import math
import bpy, numpy as np
from mathutils import Matrix, Vector
import acts, cast, effects as fx, epi, figure_rig as rig
from city import kit, stadium
from epi import body, cuts, hide, lerp, lin, move, shake, shot
from figure import surf
from shots7 import hand_

W, UP, FWD = rig.W, (0, 0, 1), (0, -1, 0); PY = stadium.PY; SPOT = PY - 4.4; R = .14; CX = -.42; CY = SPOT - 1.25; HERO = ((1.55, 24.3, .46), (.20, 18.9, 1.34)); YH = 162
epi.variant('juiz', 'brutus', who='Brutus, o juiz', top=dict(k='tank', m=0xf4d21f, sleeve='none', trim=0x17181c, crease=0xd9b814), legs=dict(k='shorts', m=0x17181c, side=0xf4d21f, sock=0x17181c, sockh=.12, len=.75, cuff=0x26272d))


# ------------------------------------------------------------------ shared pieces
def theball(s):
    b = min((o for o in bpy.data.objects if o.name.startswith('stadium_ball')), key=lambda o: (o.matrix_world.translation - s.at(0, SPOT)).length)
    for o in bpy.data.objects:
        if o.name.startswith('stadium_ball') and o != b and (o.matrix_world.translation - s.at(0, SPOT)).length < 7: o.hide_render = o.hide_viewport = True
    b.parent = None; s.moving += [b.name, 'stadium_net_N']; return b


def balls(s, b, at):
    """at(f) -> (x, y, z, turn about x)"""
    def M(f): x, y, z, q = at(f); return Matrix.Translation(s.at(x, y, z)) @ Matrix.Rotation(q, 4, 'X')
    return move(b, s.n, M)


def arms(b, u, d):
    """The celebration: u = arms thrown up, d = swept down and back."""
    up_ = lambda sg: ('spine_02', (sg * (b.TW / 2 + b.AL * .10), -.10, b.top + b.AL * .80)); dn = lambda sg: ('spine_02', (sg * (b.TW / 2 + b.AL * .50), .10, b.L + b.TH * .10))
    A = lambda sg: dict(mix=(rig.rest_arm(b, sg), up_(sg), u), pole=(sg, .3, -.2), thumb=(0, -1, .2)) if d < .03 else dict(mix=(up_(sg), dn(sg), d), pole=(sg, .4, .1), thumb=(0, -1, .2) if d > .5 else (-sg, 0, .2), hand=(sg * .55, .1, -.85) if d > .5 else None, shape='flat'); return dict(r=A(-1), l=A(1))


def leap(f, T0, T1, p0, p1, y0, y1, turns=1, H=None):
    """Jump with full turns to the right: the height follows from the time in the air."""
    u = min(1, max(0, (f - T0) / (T1 - T0))); H = H or 9.81 * ((T1 - T0) / 24) ** 2 / 8; k = u * u * (3 - 2 * u); return dict(x=p0[0] + (p1[0] - p0[0]) * u, y=p0[1] + (p1[1] - p0[1]) * u, yaw=y0 + (y1 - 360 * turns - y0) * k, air=H * 4 * u * (1 - u), stance=.115 * W(f, T1 - 10, T1 - 1), sink=.12 * W(f, T0 - 9, T0 - 3) * (1 - W(f, T0 - 3, T0)) + .11 * W(f, T1 - 1, T1 + 3) * (1 - .55 * W(f, T1 + 4, T1 + 14)))


def siu(f, T0, T1):
    """u, d of arms() and the face for a leap."""
    return W(f, T0 - 1, T0 + 6), W(f, T1 - 4, T1 + 2), 'I' if T1 <= f < T1 + 12 else 'U' if T1 + 12 <= f < T1 + 26 else 'O' if T0 <= f < T1 else None


def land(s, x, y, f, p=.6):
    fx.dust(s.at(x, y, .01), f, p, col=0xb9c48a); fx.scatter(s.at(x, y, .03), f, s.n, 'chip', (0x4f8f36, 0x6fae3a, 0x3f7a2c), 26, .035, speed=1.7, up=2.0, floor=s.fz, seed=int(7 + f))


def tremor(s, y, f): return y


def whistle(a, b):
    """The referee's whistle on a cord, on the chest."""
    import objects
    c = kit.Batch('cord'); m = surf(0x17181c, .6); n = 18; r = b.TW * .20; z0 = b.top - .015; dz = b.TH * .30; P = []
    for i in range(n + 1): t = i / n * 2 - 1; P.append((r * t, b.f - .016 - .05 * (1 - abs(t)) * 0, z0 - dz * (1 - t * t) ** .8))
    c.pipe(P, .006, m, 8); g = surf(0xffb703, .25, .6); z = z0 - dz - .035; c.push((0, b.f - .035, z)); c.cyl((-.012, 0, 0), .032, .036, g, 28, 'y'); c.box((.034, 0, .018), (.062, .034, .026), g, .004); c.box((.022, 0, .0315), (.018, .026, .003), surf(0x1a1206, .8), 0); c.torus((-.050, 0, .010), .010, .003, surf(0xc6ccd2, .3, .9), 16, 6); c.pop(); o = c.done(coll='cast'); return epi.put(o, a, 'spine_02', Matrix())


HZ = .14; HUG = .76                                                                         # metres between the two spines
def hug(a, b, z, f0=None, x=0.0):
    """Arm targets for the bear hug, in the space of the one who hugs: forearms along the ribs, a big hand clamped on each side, fingers round to the front."""
    return {sd: hand_((None, (x + sg * (cast.CAST['cris']['dims'][2] / 2 + .150), -(HUG - .02), z)), (-sg * .10, -1, .02), (0, .05, 1), (sg, .1, -.42)) for sd, sg in (('l', 1), ('r', -1))}


# ------------------------------------------------------------------ 1
def cracked(s, crack=None):
    """The broken scoreboard. crack = frame on which it breaks (None: it is broken from the start). Returns y of its face and height of its middle."""
    c = kit.Batch; k0, w0 = surf(0x07080c, .9), surf(0xdfe8f5, .3); y = -stadium.OS + .55; Z = 8.6; r = np.random.default_rng(3); parts = [[] for _ in range(4)]
    for i, q in enumerate(np.linspace(0, 2 * math.pi, 9)[:-1]):
        p = np.array([-.9, .35]); q = q + r.uniform(-.25, .25)
        for j in range(9):
            q2 = q + r.uniform(-.75, .75); e = p + r.uniform(.35, .68) * np.array([math.cos(q2), math.sin(q2)]); e = np.clip(e, [-4.72, -2.32], [4.72, 2.32]); parts[min(3, j // 2)].append((p, e, .058 * (1 - j * .085)))
            if j in (2, 4, 5): q3 = q2 + r.choice([-1, 1]) * .9; g = np.clip(p + r.uniform(.4, .8) * np.array([math.cos(q3), math.sin(q3)]), [-4.72, -2.32], [4.72, 2.32]); parts[min(3, j // 2)].append((p, g, .030))
            p = e
    for i, L in enumerate(parts):
        b_ = c(f'crack{i}')
        for p, e, w in L: b_.bar((p[0], y, Z + p[1]), (e[0], y, Z + e[1]), w, k0, 6); b_.bar((p[0] + .03, y + .035, Z + p[1] + .05), (e[0] + .03, y + .035, Z + e[1] + .05), w * .22, w0, 5)
        o = b_.done(coll='fx'); o.location += s.o; hide(o, (0, True), (crack + 2 * i, False)) if crack is not None else None
    return y, Z


@shot('stadium', 104)
def vibra(s):
    """Already in the air, already celebrating. The arena shakes, the scoreboard cracks. The ball has not moved."""
    n = s.n; T1 = 14; stadium.alive(0, n, 'goal', .4); ball = theball(s); balls(s, ball, lambda f: (0, SPOT, R + .035 * abs(math.sin((f - T1) * .55)) * math.exp(-max(0, f - T1) / 6) * (f > T1), 0))
    def spec(b, f): u, d, v = siu(f, -10, T1); return dict(**arms(b, u, d), head=(13 * (1 - d) - 10 * d, 0, 0), spine=(-9 * d, 0), emo='happy' if f < T1 else 'smug', vis=v)
    a, b = body(s, 'cris', [(0, 'Jump_Loop', 1, 0, 0), (T1 - 7, 'Idle_Loop', .6, 0, 6)], lambda f: leap(f, -10, T1, (CX, CY), (CX, CY), YH, YH, 1), spec, [(T1, n)])
    land(s, CX, CY, T1, .8); board = 52; crack = 60; fx.confetti(s.at(CX, CY, 3.6), T1 + 2, n, 120, .05, s.fz, seed=5, up=1.2, speed=2.0)
    # the crack: it runs from the middle of the board to the edges, then plates come off
    y, Z = cracked(s, crack)
    for i, (x, z, sd) in enumerate(((-.9, .4, 3), (1.6, -.8, 4), (-2.8, -1.0, 6), (2.6, 1.2, 8))): fx.scatter(s.at(x, y + .2, Z + z), crack + 2 * i, n, 'chunk', (0x10131c, 0x22304f, 0xdfe8f5), 22, .16, speed=1.6, up=.8, floor=s.fz, seed=sd, direction=(0, 1), spread=1.8)
    fx.sparks(s.at(-.9, y + .3, Z + .4), crack, 6.0, 26, view=(0, 1, 0)); fx.sparks(s.at(2.4, y + .3, Z - 1.4), crack + 14, 5.0, 20, view=(0, 1, 0), seed=12)
    cuts(s, [(0, *HERO, (1.62, 23.9, .38), (.32, 18.9, 1.22), (0, CY, 1.2)), (board, (3.4, -13.6, 3.2), (0, -35, 7.7), (3.0, -15.0, 3.6), (0, -35, 7.9), (0, -35, 8), 26)], 26, 6.0); shake(s, (T1, .055, 26), (crack, .16, 24)); s.off = {a.name: lambda f: f >= board}


# ------------------------------------------------------------------ 2
@shot('stadium', 126)
def aponta(s):
    """Bix points: the ball. Cris looks down. Ah."""
    cracked(s)
    n = s.n; c0 = 58; stadium.alive(0, n, 'calm', 1.0); ball = theball(s); balls(s, ball, lambda f: (0, SPOT, R, 0)); k, bk, Mk = s.actor('bix', (.12, PY - .40), -4); zs = k.data.bones['upperarm_l'].head_local.z; s.off = {}
    P = lambda e=0.0, u=0.0: hand_(('spine_02', (-(bk.TW / 2 - .02), bk.f - .30 - e, zs - .05 + u)), (.10, -1, -.20 + u), (0, .1, 1), (-1, .2, -.6)); hip = hand_(('spine_02', (bk.TW / 2 + .06, bk.f + .03, zs - .30)), (-.7, .1, -.55), (0, .8, .4), (1, .5, .1))
    s.scene.actor(k, base='Idle_Loop', path=lambda f: (*s.at(.12, PY - .40).xy, -4), right=[(0, None), (8, None), (18, P(0, .10)), (24, P(.05)), (30, P(-.05)), (36, P(.05)), (42, P(-.04)), (48, P(.05))], left=[(6, None), (20, hip)], fingers_r=[(6, 'relax'), (14, 'point')], fingers_l=[(8, 'relax'), (18, 'fist')], bend=[(6, 0, 0, 0), (18, 8, 0, 8), (24, 11, 0, 12), (30, 6, 0, 8), (36, 11, 0, 12), (n, 6, 0, 6)], gaze=[(0, lambda f: s.at(CX, CY, 1.6)), (10, lambda f: s.at(0, SPOT, .1)), (34, lambda f: s.at(CX, CY, 1.6)), (46, lambda f: s.at(0, SPOT, .1))], mood=[(0, 'suspicious'), (30, 'smug')], extra=lambda f, b: dict(vis='AEOM'[f // 4 % 4] if 18 <= f < 50 else None) if 18 <= f < 50 else None)
    a, b, M = s.actor('cris', (CX, CY), 176); hs = a.data.bones['upperarm_l'].head_local.z; dn = lambda q: hand_(('spine_02', (q * (b.TW / 2 + b.AL * .50), .10, b.L + b.TH * .10)), (q * .55, .1, -.85), (0, -1, .2), (q, .4, .1)); hd = lambda q: hand_(('Head', (q * (b.hx + .055), -.02, b.chin + b.HH * .62)), (-q * .12, .25, 1), (0, 1, -.2), (q, -.2, .1)); mv = acts.paces(a, lambda u: (*s.at(CX - .35 * u, CY - 2.3 * u).xy, 176), c0 + 40, 4, 13, .07, 'r')
    s.scene.actor(a, base='Idle_Loop', path=mv['path'], feet=mv['feet'], right=[(0, dn(-1)), (c0 + 16, dn(-1)), (c0 + 25, hd(-1)), (c0 + 36, hd(-1)), (c0 + 48, None)], left=[(0, dn(1)), (c0 + 16, dn(1)), (c0 + 25, hd(1)), (c0 + 36, hd(1)), (c0 + 48, None)], fingers_r=[(0, 'open')], fingers_l=[(0, 'open')], bend=[(0, -9, 0, 0), (c0 + 10, -9, 0, 0), (c0 + 18, 9, 0, 0), (c0 + 36, 6, 0, 0), (c0 + 48, 0, 0, 0)], gaze=[(0, lambda f: s.at(.1, PY, 1.2)), (c0 + 9, lambda f: s.at(0, SPOT, .1)), (c0 + 38, lambda f: s.at(.1, PY, 1.2))], mood=[(0, 'smug'), (c0 + 12, 'shocked'), (c0 + 40, 'smug')], extra=lambda f, b: dict(vis='O') if c0 + 16 <= f < c0 + 34 else None)
    s.scene.bake(); s.off = {k.name: lambda f: f >= c0, a.name: lambda f: f < c0}
    cuts(s, [(0, (1.75, 14.9, 3.3), (-.02, 22.3, .75), (1.65, 15.5, 3.1), (-.02, 22.4, .75), (0, SPOT, .5), 26), (c0 - 28, (2.55, 21.35, .80), (.02, 24.05, .72), (2.40, 21.5, .80), (.0, 24.05, .72), (.12, 24, .9), 26), (c0, (1.35, 22.6, .95), (.10, 18.9, .92), (1.25, 22.3, .95), (.05, 18.6, .92), (CX, CY, 1.4), 26)], 26, 5.0)


# ------------------------------------------------------------------ 3
@shot('stadium', 132)
def bandeira(s):
    """Full run-up... past the ball. He celebrates at the corner, and the flag goes down with him."""
    import starclip
    cracked(s)
    n = s.n; c0 = 42; T0, T1 = 62, 82; hit = 77; stadium.alive(0, n, 'goal', 1.0); ball = theball(s); balls(s, ball, lambda f: (0, SPOT, R, 0)); E = (12.30, 23.62); V = .222; YE = 153
    def route(f):
        if f < c0: y = 11.9 + V * f; return dict(x=-.62 - .02 * f * 0, y=y, yaw=180)
        if f <= T0: p = Vector((10.7, 22.5)); d = Vector((.82, .57)).normalized(); q = p - d * V * (T0 - f); return dict(x=q.x, y=q.y, yaw=math.degrees(math.atan2(d.x, -d.y)), sink=.10 * W(f, T0 - 5, T0 - 1))
        return leap(f, T0, T1, (10.7, 22.5), E, math.degrees(math.atan2(.82, -.57)), YE, 1)
    def spec(b, f):
        if f < c0: k = W(f, 24, 34); return dict(emo='happy', head=(4, -22 * k, 0), vis='A' if f > 26 else None)
        if f < T0 - 2: return dict(emo='happy', vis='A')
        u, d, v = siu(f, T0, T1); q = W(f, 104, 110); return dict(**arms(b, u, d), head=(-10 * d * (1 - q) + 16 * q, 38 * q, 0), spine=(-9 * d * (1 - .7 * q), 8 * q), emo='happy' if f < T1 else 'smug' if f < 104 else 'panic', vis=v if f < 104 else 'O' if f < 116 else None)
    a, b = body(s, 'cris', [(0, 'Sprint_Loop', 1, 0, 0), (T0, 'Jump_Loop', 1, 0, 5), (T1 - 7, 'Idle_Loop', .6, 0, 6)], route, spec, [(T1, n)], flight=(0, T0 - 1)); land(s, *E, T1, .7)
    # the corner flag: struck by the sweeping arm, over it goes, one bounce
    F = [o for o in bpy.data.objects if o.name.startswith(('stadium_cornerpole', 'stadium_flag')) and (o.matrix_world.translation.xy - s.at(13, PY).xy).length < .3]; B = s.at(13, PY, 0); M0 = {o: o.matrix_world.copy() for o in F}; ax = Vector((.6, .8, 0)); T = lambda f: 0 if f < hit else 86 * min(1, ((f - hit) / 13) ** 1.8) - (9 * math.sin(math.pi * min(1, (f - hit - 13) / 7)) if f > hit + 13 else 0)
    for o in F: o.parent = None; move(o, n, lambda f, o=o: Matrix.Translation(B) @ Matrix.Rotation(math.radians(T(f)), 4, ax) @ Matrix.Translation(-B) @ M0[o]); s.moving.append(o.name)
    fx.dust(s.at(13.9, 23.8, .01), hit + 13, .35, col=0xb9c48a); cuts(s, [(0, (1.55, 23.0, .62), (-.12, 18.4, 1.0), (1.45, 23.3, .62), (-.35, 18.9, 1.05), lambda f: s.at(-.6, min(21, route(f)['y']), 1.1), 26), (c0, (14.15, 28.0, 1.32), (11.9, 23.2, 1.15), (14.25, 27.9, 1.30), (12.72, 23.7, .90), (E[0], E[1], 1.2), 28)], 26, 5.0); shake(s, (T1, .03, 14)); s.off = {a.name: lambda f: 36 <= f < c0 + 6}


# ------------------------------------------------------------------ 4
@shot('stadium', 160)
def abraco(s):
    """The referee's solution: a hug from behind. Cris runs on the spot, in the air, and shakes."""
    n = s.n; c1, c2 = 66, 114; g = 48; stadium.alive(0, n, 'calm', 2.0); ball = theball(s); balls(s, ball, lambda f: (0, SPOT, R + .004 * abs(math.sin(f * 1.9)) * (f > 70), 0)); UPZ = .10
    lift = lambda f: UPZ * W(f, g + 5, g + 14); shiv = lambda f: W(f, g + 12, g + 40) * (1 + .5 * W(f, 110, n))
    def route(f): k = shiv(f); return dict(x=CX + .004 * k * math.sin(f * 2.3), y=CY, yaw=180 + 1.0 * k * math.sin(f * 1.9), roll=.8 * k * math.sin(f * 2.7 + 1), air=lift(f), sink=.02 * W(f, 26, 32) * (1 - W(f, 34, 40)))
    def spec(b, f):
        k = shiv(f); u = W(f, 24, 36); q = lambda sg: ('spine_02', (sg * (b.TW / 2 + b.AW * .60), -.04, b.L - b.TH * .02)); A = lambda sg: dict(mix=(q(sg), ('spine_02', (sg * (b.TW / 2 + b.AL * .16) + .012 * k * math.sin(f * 2.4 + sg), -.10, b.top + b.AL * .74 + .015 * k * math.sin(f * 2.9 + sg))), u), pole=(sg, .3, -.2), thumb=(0, -1, .2))
        return dict(r=A(-1), l=A(1), head=(3 * W(f, g, g + 10) + 1.2 * k * math.sin(f * 2.2), 2 * k * math.sin(f * 1.7), 0), spine=(0, 9 * W(f, g - 10, g)), emo='happy' if f < g else 'shocked' if f < g + 14 else 'panic' if f < 120 else 'rage', vis='O' if g <= f < g + 14 else 'M' if f < 120 else 'I')
    a, b = body(s, 'cris', [(0, 'Idle_Loop', 1.6, 0, 0), (g + 6, 'Idle_Loop', 2.6, 0, 10)], route, spec, [(1, 25)]); c, bc, Mc = s.actor('juiz', (CX, CY - HUG), 180); whistle(c, bc); plan = rig.entrance(c, s.clips, 0, n, s.at(2.9, CY - 6.6).xy, s.at(CX, CY - HUG).xy, 180, g - 4); plan['floor'] = s.fz; Z = cast.CAST['cris']['dims']; z = lambda f: Z[0] + Z[1] * HZ + lift(f)
    zs = c.data.bones['upperarm_l'].head_local.z; opn = lambda q: hand_((None, (q * 1.12, -(HUG + .10), 1.10)), (-q * .15, -1, .05), (0, 0, 1), (q, .2, -.3)); T = lambda sd: lambda f: hug(c, bc, z(f))[sd]
    H = {sd: hug(c, bc, Z[0] + Z[1] * HZ + UPZ)[sd] for sd in 'lr'}; H0 = {sd: hug(c, bc, Z[0] + Z[1] * HZ)[sd] for sd in 'lr'}
    s.scene.actor(c, plan=plan, right=[(g - 18, None), (g - 7, opn(-1)), (g + 3, H0['r']), (g + 5, H0['r']), (g + 14, H['r'])], left=[(g - 18, None), (g - 7, opn(1)), (g + 3, H0['l']), (g + 5, H0['l']), (g + 14, H['l'])], fingers_r=[(g - 14, 'relax'), (g - 8, 'open'), (g + 6, 'relax')], fingers_l=[(g - 14, 'relax'), (g - 8, 'open'), (g + 6, 'relax')], bend=[(g - 8, 0, 0, 0), (g + 3, 0, 2, 15), (g + 14, -2, 2, 15), (n, -2, 3, 15)], crouch=[(g - 8, 0), (g + 3, .10), (g + 14, .02)], gaze=[(0, lambda f: s.at(CX, CY, 1.6)), (g + 16, lambda f: s.at(1.0, PY, 1.7))], mood=[(0, 'suspicious'), (g, 'happy'), (c1, 'smug'), (c2 + 8, 'suspicious'), (c2 + 26, 'shocked')], touch=[(sd, o.name) for sd in 'lr' for o in a.children])
    s.scene.bake(); s.touch = {}; head = lambda f: a.matrix_world @ rig.frame(a, 'Head') @ Vector((0, 0, b.chin + b.HH * .8)); fx.sweat(head, c1 + 6, 1, 3, .036, view=(.3, 1, .1)); fx.sweat(head, c2 + 12, -1, 3, .036, view=(.3, 1, .1))
    cuts(s, [(0, (2.9, 21.9, 1.05), (-.52, 19.15, 1.16), (2.75, 21.75, 1.05), (-.50, 19.15, 1.20), (CX, CY, 1.4), 24), (c1, (1.75, 20.75, 1.60), (-.46, 18.66, 1.68), (1.62, 20.62, 1.60), (-.46, 18.66, 1.72), (CX, CY + .2, 1.7), 30), (c2, (-3.1, 21.9, .45), (-.36, 18.66, 1.18), (-2.95, 21.75, .45), (-.36, 18.66, 1.20), (CX, CY, 1.4), 26)], 26, 5.0)


# ------------------------------------------------------------------ 5
@shot('stadium', 112)
def explode(s):
    """He cannot hold it. The landing shakes the pitch, and the ball sets off by itself."""
    cracked(s)
    n = s.n; T0, T1 = 12, 46; c1 = 56; stadium.alive(0, n, 'goal', .6); ball = theball(s); hop = T1 + 1; roll = T1 + 24; V = .020
    def Yb(f): t = max(0, f - roll); return SPOT + V * (t * t / 24 if t < 12 else t - 6)
    def zb(f):
        t = f - hop
        for T_, h in ((11, .30), (8, .13), (5, .04)):
            if 0 <= t < T_: return R + h * 4 * (t / T_) * (1 - t / T_)
            t -= T_
        return R
    balls(s, ball, lambda f: (0, Yb(f), zb(f), -(Yb(f) - SPOT) / R))
    def route(f):
        if f < T0: return dict(x=CX + .006 * math.sin(f * 2.3), y=CY, yaw=180 + 1.6 * math.sin(f * 1.9), roll=1.2 * math.sin(f * 2.7 + 1), air=.10)
        r = leap(f, T0, T1, (CX, CY), (CX, CY), 180, YH, 3); r['air'] += .10 * (1 - W(f, T0, T1)); return r
    def spec(b, f):
        if f < T0: q = lambda sg: dict(p=('spine_02', (sg * (b.TW / 2 + b.AL * .16), -.10, b.top + b.AL * .74 + .015 * math.sin(f * 2.9 + sg))), pole=(sg, .3, -.2), thumb=(0, -1, .2)); return dict(r=q(-1), l=q(1), emo='rage', vis='I', head=(3, 3 * math.sin(f * 1.7), 0))
        u, d, v = siu(f, T0, T1); return dict(**arms(b, u, d), head=(-10 * d, 0, 0), spine=(-9 * d, 0), emo='happy' if f < T1 else 'smug', vis=v)
    Z = cast.CAST['cris']['dims']; HUGZ = Z[0] + Z[1] * HZ + .10
    a, b = body(s, 'cris', [(0, 'Idle_Loop', 2.6, 0, 0), (T0, 'Jump_Loop', 1, 0, 4), (T1 - 7, 'Idle_Loop', .6, 0, 6)], route, spec, [(T1, n)])
    # the referee is thrown off, reels back and sits down on the grass
    def spc(b_, f):
        k = W(f, T0 - 5, T0 + 2); q = 1 - W(f, T1 + 6, T1 + 18); fl = lambda sg: dict(mix=(hug(None, b_, HUGZ)['l' if sg > 0 else 'r']['p'], (None, (sg * (b_.TW / 2 + b_.AL * .62), b_.f - .30, b_.top + .10)), k), pole=(sg, .1 + .15 * k, -.6 + .3 * k), thumb=UP, hand=(-sg * .1 * (1 - k) + sg * .5 * k, -1 + .6 * k, .3 * k)); return dict(r=fl(-1), l=fl(1), emo='shocked', vis='O' if f > T0 else None) if f < T0 + 9 else dict(emo='shocked', vis='O' if f < T1 + 30 else None)
    c, bc = body(s, 'juiz', [(0, 'Idle_Loop', .5, 0, 0), (T0 + 1, 'mx:flop', 1.25, 0, 5)], lambda f: dict(x=CX - .30 * W(f, T0, T0 + 12), y=CY - HUG - .75 * W(f, T0, T0 + 16), yaw=180, air=.05 * abs(math.sin((f - T1) * .5)) * math.exp(-max(0, f - T1) / 5) * (f > T1)), spc); whistle(c, bc); fx.dust(s.at(CX, CY, .01), T0, .7, col=0xb9c48a)
    land(s, CX, CY, T1, .8); cuts(s, [(0, (2.1, 23.6, .55), (.05, 18.4, 1.30), (2.0, 23.9, .50), (.05, 18.4, 1.75), (CX, CY, 1.4), 22), (c1, (.62, 21.75, .26), (-.10, 19.6, .52), (.72, 22.95, .27), (-.10, 20.3, .40), lambda f: s.at(0, Yb(f), .2), 26)], 26, 6.0); shake(s, (T0, .02, 8), (T1, .10, 30)); s.off = {c.name: lambda f: f >= c1 or f >= T0 + 1, a.name: lambda f: f >= c1 or T0 + 6 < f < T1 - 4}


# ------------------------------------------------------------------ 6
def rolling(y0, v): return lambda f: (0, y0 + v * f, R, -(y0 + v * f - SPOT) / R)


@shot('stadium', 126)
def rola(s):
    """The slowest penalty in history. All Bix has to do is bend down. But his hands begin to shake."""
    n = s.n; c1 = 46; stadium.alive(0, n, 'calm', 3.0); ball = theball(s); at = rolling(SPOT + .55, .0205); balls(s, ball, at); k, b, M = s.actor('bix', (.10, PY - .42), 0); zs = k.data.bones['upperarm_l'].head_local.z; Yb = lambda f: at(f)[1]
    wait = lambda q, z=0: hand_(('spine_02', (q * (b.TW * .42), b.f - .31, zs - .30 + z)), (-q * .15, -.75, -.55), (q * .9, -.1, .3), (q, .2, -.4)); hip = lambda q: hand_(('spine_02', (q * (b.TW / 2 + .06), b.f + .03, zs - .30)), (-q * .7, .1, -.55), (0, .8, .4), (q, .5, .1)); see = lambda q: hand_(('spine_02', (q * .17, b.f - .24, zs + .02)), (-q * .1, -.35, .9), (q, .1, .1), (q, .1, -.5)); high = lambda q, z: hand_(('spine_02', (q * (b.TW / 2 + .13), -.06, zs + .30 + z)), (q * .12, 0, 1), (-q * .2, .2, 0), (q, .2, .2)); I = c1 + 34
    shk = lambda q: [(I + 3 * i, (lambda i=i: hand_(('spine_02', (q * .17 + .012 * (-1) ** i, b.f - .24, zs + .02 + .016 * (-1) ** (i // 2))), (-q * .1, -.35, .9), (q, .1, .1), (q, .1, -.5)))()) for i in range(7)]
    tr = lambda q: [(0, hip(q)), (c1 + 2, hip(q)), (c1 + 14, wait(q)), (I - 9, wait(q)), (I - 1, see(q))] + shk(q) + [(I + 28, high(q, .02)), (I + 32, high(q, -.10)), (I + 36, high(q, .10)), (I + 44, high(q, .16))]
    s.scene.actor(k, base='Idle_Loop', path=lambda f: (*s.at(.10, PY - .42).xy, 0), right=tr(-1), left=tr(1), fingers_r=[(0, 'fist'), (c1 + 8, 'open')], fingers_l=[(0, 'fist'), (c1 + 8, 'open')], crouch=[(0, 0), (c1 + 2, 0), (c1 + 14, .11), (I - 9, .11), (I, .02), (I + 24, 0), (I + 28, .05), (I + 32, 0), (I + 36, .06), (I + 42, 0)], bend=[(0, -3, 0, 0), (c1 + 2, -3, 0, 0), (c1 + 14, 17, 0, 0), (I - 9, 17, 0, 0), (I, 3, 0, 0), (I + 26, 0, 0, 0), (I + 36, -5, 0, 0)], gaze=[(0, lambda f: s.at(0, Yb(f), .1)), (I - 8, lambda f: s.at(.1, PY - .85, .80)), (I + 26, lambda f: s.at(.8, 20.5, 1.3))], mood=[(0, 'smug'), (c1 + 10, 'scheming'), (I - 2, 'suspicious'), (I + 8, 'shocked'), (I + 26, 'panic')], extra=lambda f, b_: dict(vis='O') if f > I + 26 else None)
    s.scene.bake(); s.off = {}; cuts(s, [(0, lambda f: (.42, Yb(f) - 1.55, .34), lambda f: (.02, Yb(f) + 1.4, .56), lambda f: (.40, Yb(f) - 1.45, .32), lambda f: (.02, Yb(f) + 1.4, .56), lambda f: s.at(0, Yb(f), R), 26), (c1, (.95, 21.35, .62), (.04, 24.0, .70), (.80, 21.75, .66), (.06, 24.0, .76), (.1, 24, .9), 26)], 26, 5.0)


# ------------------------------------------------------------------ 7
@shot('stadium', 128)
def mania(s):
    """It is catching. Bix leaps, turns, lands: 'Siiiiu!'. The ball goes by underneath, in no hurry at all."""
    cracked(s)
    n = s.n; T0, T1 = 14, 38; c1 = 62; X, Y = .10, PY - .50; stadium.alive(0, n, 'goal', .3 if False else 1.6); ball = theball(s); yb = lambda f: 23.05 + .0129 * f; balls(s, ball, lambda f: (0, yb(f), R, -(yb(f) - SPOT) / R))
    def spec(b, f): u, d, v = siu(f, T0, T1); q = W(f, 80, 87); m = arms(b, u, d); return dict(**m, head=(-10 * d * (1 - q) + 6 * q, 40 * q, 0), spine=(-9 * d * (1 - .6 * q), 20 * q), emo='panic' if f < T0 else 'happy' if f < T1 else 'smug' if f < 82 else 'shocked', vis=('O' if f < T0 else v) if f < 82 else 'O')
    a, b = body(s, 'bix', [(0, 'Idle_Loop', 1, 0, 0), (T0, 'Jump_Loop', 1, 0, 5), (T1 - 7, 'Idle_Loop', .6, 0, 6)], lambda f: dict(leap(f, T0, T1, (X, Y), (X, Y), 0, 0, 2), stance=.15 * W(f, T1 - 10, T1 - 1)), spec, [(1, T0 - 10), (T1, n)]); land(s, X, Y, T1, .45)
    # far behind him the two who should have won
    def sp2(b_, f): u, d, v = siu(f, 92, 122); return dict(**arms(b_, u, d), emo='shocked' if f < 86 else 'happy', vis='O')
    c, bc = body(s, 'cris', [(0, 'Idle_Loop', 1, 0, 0), (92, 'Jump_Loop', 1, 0, 5)], lambda f: leap(f, 92, 122, (CX, CY), (CX, CY), 176, 176, 1), sp2)
    cuts(s, [(0, (1.25, 20.25, .46), (.04, 24.0, 1.30), (1.18, 20.35, .46), (.04, 24.0, 1.22), (X, Y, .9), 26), (c1, (-.46, 26.04, .34), (-.12, 24.0, .56), (-.42, 26.0, .32), (-.10, 24.0, .52), lambda f: s.at(0, yb(f), .3), 18)], 26, 6.0); shake(s, (T1, .02, 10)); s.off = {a.name: lambda f: f >= c1 and f < 80, c.name: lambda f: f < c1 or f >= c1}


# ------------------------------------------------------------------ 8
@shot('stadium', 92)
def volta(s):
    """Nobody kicked: the referee wants it again. Cris is already in the air: frame 1."""
    n = s.n; c1 = 56; T0, T1 = n - 10, n + 14; stadium.alive(0, n, 'calm', 4.0); ball = theball(s); balls(s, ball, lambda f: (0, SPOT, R, 0)); mk = (-1.16, SPOT + .10); a, b, M = s.actor('juiz', mk, 150); whistle(a, b); zs = a.data.bones['upperarm_l'].head_local.z; A = M.inverted()
    q = A @ s.at(0, SPOT, .1); sh = Vector((-b.TW / 2, 0, zs)); d = (q - sh).normalized(); down = hand_((None, tuple(sh + d * b.AL * .98)), tuple(d), (0, -.6, .8), (-1, .3, -.2)); wag = lambda k: hand_(('spine_02', (b.TW / 2 + .16 - .13 * k, b.f - .46, zs + .16)), (-.18 * k, -.12, 1), (-.9, .3, 0), (1, .1, -.5)); hip = hand_(('spine_02', (b.TW / 2 + .17, b.f + .02, zs - .70)), (-.7, .1, -.55), (0, .8, .4), (1, .5, .2))
    s.scene.actor(a, base='Idle_Loop', path=lambda f: (*s.at(*mk).xy, 150), left=[(0, wag(-1)), (6, wag(1)), (12, wag(-1)), (18, wag(1)), (24, wag(-1)), (36, hip)], right=[(16, None), (30, down), (36, down)], fingers_l=[(0, 'point'), (26, 'point'), (34, 'fist')], fingers_r=[(18, 'relax'), (26, 'point')], bend=[(0, 0, 0, 0), (18, 0, 0, 0), (30, 10, 0, 0)], gaze=[(0, lambda f: s.at(.1, PY, 1.0)), (24, lambda f: s.at(0, SPOT, .1)), (44, lambda f: s.at(.1, PY, 1.0))], mood=[(0, 'suspicious'), (30, 'happy')], extra=lambda f, b_: dict(vis='AEOM'[f // 4 % 4]) if f < 22 or 28 < f < 40 else None); s.scene.bake()
    def spec(b_, f): u, dn, v = siu(f, T0, T1); return dict(**arms(b_, u, dn), emo='happy', vis=v, head=(13 * u * (1 - dn), 0, 0))
    c, bc = body(s, 'cris', [(0, 'Idle_Loop', 1.6, 0, 0), (T0, 'Jump_Loop', 1, 0, 5)], lambda f: leap(f, T0, T1, (CX, CY), (CX, CY), YH, YH, 1), spec, [(1, T0 - 10)])
    for o in a.children_recursive: o.type == 'MESH' and hide(o, (0, bool(o.hide_render)), (c1, True))
    cuts(s, [(0, (1.35, 25.0, 1.10), (-.98, 19.8, 1.14), (1.25, 24.75, 1.05), (-.96, 19.8, 1.10), (mk[0], mk[1], 1.6), 26), (c1, *HERO, *HERO, (0, CY, 1.2), 26)], 26, 6.0); s.off = {a.name: lambda f: f >= c1, c.name: lambda f: f < c1}


if __name__ == '__main__': epi.main('ep02')
