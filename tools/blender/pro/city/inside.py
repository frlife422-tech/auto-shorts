"""Interiors: rooms with real walls, doors that open, SNAP points for the actors, labelled goods and everyday clutter.

A Place is drawn in the local metres of its building (x along the street, y inwards, z from the shop floor), so a room is
always exactly behind its own shop front. Every wall is its own object tagged `wall` = 'room:N' etc.; a camera placed
outside can hide that wall from view only (light still bounces off it).

Joints: objects with o['joint'] ('rot' about their own z or x, 'slide' along local y), o['lim'] (greatest opening) and
o['open'] now. SNAP points are empties SNAP_<place>_<kind>_<n>: sit, stand, put (surface), grab (handle)."""
import collections
from .kit import *
from .kit import _math, _mix, _noise, _smooth
from . import kit, buildings as BL

ART = os.path.join(sets.GENDIR, 'city')
RZ = {'N': 0, 'E': -90, 'S': 180, 'W': 90}


def imgmat(img, glow_=0.0, rough=0.5, coat=0.0, back=False):
    n = f'pic_{img}_{glow_:g}_{rough:g}'
    if n in bpy.data.materials: return bpy.data.materials[n]
    m = bpy.data.materials.new(n); m.use_nodes = True; nt = m.node_tree; p = nt.nodes['Principled BSDF']; t = nt.nodes.new('ShaderNodeTexImage')
    im = bpy.data.images.load(os.path.join(ART, img + '.png'), check_existing=True); im.pack() if not im.packed_file else None; t.image = im; t.interpolation = 'Cubic'
    nt.links.new(t.outputs[0], p.inputs['Base Color']); p.inputs['Roughness'].default_value = rough; p.inputs['Coat Weight'].default_value = coat
    if glow_: nt.links.new(t.outputs[0], p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value = glow_
    return m


def mats():
    """Interior materials, made once."""
    d = BL.MATS or BL.MATS.update(BL.M()) or BL.MATS
    if 'i_done' in d: return d
    P = plain
    d.update(steel=P('i_steel', 0xc3c9ce, 0.28, metal=0.95, bump=0.06, bscale=180), chrome=P('i_chrome', 0xe6eaee, 0.08, metal=1.0, vary=0.02), brass=P('i_brass', 0xd8a84a, 0.25, metal=0.95), iron=P('i_iron', 0x24262a, 0.45, metal=0.7, bump=0.15),
             leather=P('i_leather', 0xb0242a, 0.38, coat=0.25, bump=0.5, bscale=130), leather2=P('i_leather2', 0x1f6b57, 0.4, coat=0.2, bump=0.5, bscale=130), blackrub=P('i_rub', 0x17181b, 0.75, bump=0.5, bscale=90), whiteP=P('i_white', 0xf6f4ee, 0.55, bump=0.12), cream=P('i_cream', 0xf6ead2, 0.7, bump=0.25, bscale=40), ceil=P('i_ceil', 0xf7f3ea, 0.9, bump=0.2),
             wood=pbr('i_wood', 'kitchen_wood', 0.8, tint=(1.15, 0.85, 0.62), dirt=0.08, dirt_h=0), woodd=pbr('i_woodd', 'kitchen_wood', 0.8, tint=0x5a3320, grey=True, dirt=0.1, dirt_h=0, rough=0.8), woodl=pbr('i_woodl', 'wood_floor_deck', 0.6, tint=0xd8a878, grey=True, dirt=0.1, dirt_h=0), plank=pbr('i_plank', 'laminate_floor_02', 0.45, tint=0xc99a6a, grey=True, dirt=0.15, dirt_h=0, rough=0.9),
             tilew=pbr('i_tilew', 'long_white_tiles', 0.9, tint=0xf4f6f4, grey=True, dirt=0.08, rough=0.6), marble=pbr('i_marble', 'marble_01', 0.5, dirt=0, rough=0.5), concrete=pbr('i_concrete', 'concrete_wall_006', 0.4, tint=0xb8b6b2, grey=True, dirt=0.25), brickr=pbr('i_brick', 'red_brick_03', 0.6, tint=0xb8604a, grey=True, nrm=1.3, dirt=0.15), rubber=pbr('i_rubber', 'rubber_tiles', 0.6, tint=0x3a3d43, grey=True, dirt=0.15, rough=0.9), carpet=pbr('i_carpet', 'dirty_carpet', 0.8, tint=0x3f6f73, grey=True, dirt=0.15),
             card=P('i_card', 0xb89b78, 0.85, bump=0.25, bscale=70), paper=P('i_paper', 0xfbfaf4, 0.9), red=P('i_red', 0xd42a2a, 0.35, coat=0.3), green=P('i_green', 0x1f8a4a, 0.4, coat=0.2), yellow=P('i_yellow', 0xffc21a, 0.4, coat=0.2), blue=P('i_blue', 0x2b6fc4, 0.4, coat=0.2), teal=P('i_teal', 0x1f7f86, 0.45), mustard=P('i_mustard', 0xe0a02f, 0.6, bump=0.3, bscale=200), dark=P('i_dark', 0x202227, 0.5), greyp=P('i_grey', 0x8b9097, 0.5), plastic=P('i_plastic', 0xe4e2da, 0.4),
             flour=P('i_flour', 0xfaf6ea, 0.95), dough=P('i_dough', 0xf0dcb4, 0.75), sauce=P('i_sauce', 0xc02a18, 0.25, coat=0.5), cheese=P('i_cheese', 0xf6c44e, 0.4, coat=0.3, bump=0.5, bscale=35), crust=P('i_crust', 0xc98338, 0.75, bump=0.6, bscale=45), pep=P('i_pep', 0xb3301f, 0.4, coat=0.4), basil=P('i_basil', 0x3d8b37, 0.55), leaf=P('i_leaf', 0x3f8f45, 0.6), leaf2=P('i_leaf2', 0x66aa3f, 0.6), soil=P('i_soil', 0x3a2618, 0.95), terra=P('i_terra', 0xc4643c, 0.8, bump=0.2),
             oil=P('i_oil', 0xc7a21c, 0.1, coat=0.6), wine=P('i_wine', 0x1d3a22, 0.08, coat=0.8), cola=P('i_cola', 0x2c0f0a, 0.08, coat=0.6), water=P('i_water', 0xbfe6f5, 0.05, coat=0.5), mirror=P('i_mirror', 0xeef3f6, 0.015, metal=1.0, vary=0.0), glassc=pane('i_glassc', dark=0.03), fire=glow('i_fire', 0xff7a1a, 16, 16), tube=glow('i_tube', 0xffffff, 7, 7), warm=glow('i_warm', 0xffe3b8, 12, 12, body=(1, 0.96, 0.88)), led_y=glow('i_ledy', 0xffc21a, 9, 9), led_b=glow('i_ledb', 0x4aa8ff, 9, 9), led_g=glow('i_ledg', 0x3dff7a, 5, 5), led_r=glow('i_ledr', 0xff3020, 6, 6), atlas=imgmat('products', 0, 0.35, 0.15))
    d['i_done'] = 1; return d


# ------------------------------------------------------------------ rooms
class Room:
    def __init__(s, P, key, x0, x1, y0, y1, h, z=0.0): s.P, s.key, s.x0, s.x1, s.y0, s.y1, s.h, s.z = P, key, x0, x1, y0, y1, h, z

    def at(s, side, c, z=0.0, out=0.0):
        """Point on a wall face at coordinate c (x for N/S, y for E/W), `out` metres into the room, and its rz: there, -y looks into the room."""
        return {'N': (c, s.y1 - out, s.z + z), 'S': (c, s.y0 + out, s.z + z), 'E': (s.x1 - out, c, s.z + z), 'W': (s.x0 + out, c, s.z + z)}[side], RZ[side]

    def on(s, b, side, c, z=0.0, out=0.0): p, r = s.at(side, c, z, out); return b.at(p, r)

    def wall(s, side, layers, holes=(), t=0.12, base=None, rail=None, crown=None, case=None, sockets=(), switches=()):
        """layers = [(z0, z1, material, proud)], holes = [(a, b, z0, z1)] in room coordinates."""
        d = mats(); b = s.P.B(s.key + '_' + side); L = (s.x1 - s.x0) if side in 'NS' else (s.y1 - s.y0); f = {'N': lambda c: c - s.x0, 'S': lambda c: s.x1 - c, 'E': lambda c: s.y1 - c, 'W': lambda c: c - s.y0}[side]
        o = {'N': (s.x0, s.y1), 'S': (s.x1, s.y0), 'E': (s.x1, s.y1), 'W': (s.x0, s.y0)}[side]; b.at((*o, s.z), RZ[side]); H = [(*sorted((f(a), f(c))), z0, z1) for a, c, z0, z1 in holes]
        xs = sorted({0.0, L, *[q for h in H for q in h[:2] if 0 < q < L]}); runs = {'base': [], 'rail': [], 'crown': []}
        for a, c in zip(xs[:-1], xs[1:]):
            m = (a + c) / 2; cov = [(h[2], h[3]) for h in H if h[0] < m < h[1]]
            for z0, z1, mt, pr in layers:
                cuts = [(z0, z1)]
                for q0, q1 in cov: cuts = [r for u, v in cuts for r in ((u, min(v, q0)), (max(u, q1), v)) if r[1] - r[0] > 1e-4]
                for u, v in cuts: b.bz(a, c, -pr, t, u, v, mt, 0)
            open_ = lambda z: any(q0 < z < q1 for q0, q1 in cov)
            for k, on_, z in (('base', base, 0.05), ('rail', rail, rail and rail[0]), ('crown', crown, s.h - 0.05)):           # mouldings run in one piece from opening to opening
                if on_ and not open_(z):
                    q = runs[k]
                    if q and abs(q[-1][1] - a) < 1e-6: q[-1][1] = c
                    else: q.append([a, c])
        for a, c in runs['base']: b.bz(a, c, -0.03, 0, 0, 0.14, base, 0.006); b.bz(a, c, -0.04, 0, 0, 0.03, base, 0)
        for a, c in runs['rail']: b.bz(a, c, -rail[2], 0, rail[0] - 0.03, rail[0] + 0.03, rail[1], 0.008)
        for a, c in runs['crown']: b.bz(a, c, -0.09, 0, s.h - 0.06, s.h, crown, 0.01); b.bz(a, c, -0.05, 0, s.h - 0.13, s.h - 0.06, crown, 0.01)
        if case:
            for a, c, z0, z1 in H:
                for u in (a - 0.043, c + 0.043): b.bz(u - 0.045, u + 0.045, -0.035, t + 0.002, max(0, z0 - 0.09 * (z0 > 0.02)), z1 + 0.09, case, 0.01)
                b.bz(a + 0.002, c - 0.002, -0.035, t + 0.002, z1 - 0.002, z1 + 0.09, case, 0.01); z0 > 0.02 and b.bz(a - 0.12, c + 0.12, -0.08, t, z0 - 0.05, z0, case, 0.01)
        for c in sockets: b.box((f(c), -0.008, 0.34), (0.09, 0.016, 0.13), d['plastic'], 0.004); [(b.box((f(c) + q, -0.017, 0.34 + r), (0.008, 0.004, 0.02), d['dark'], 0)) for q in (-0.015, 0.015) for r in (-0.03, 0.03)]
        for c in switches: b.box((f(c), -0.008, 1.12), (0.09, 0.016, 0.13), d['plastic'], 0.004); b.box((f(c), -0.02, 1.12), (0.03, 0.02, 0.05), d['whiteP'], 0.004)
        return s.P.put(b, f'{s.key}:{side}')


class Place:
    def __init__(s, name, org): s.n, s.o, s.c = name, org, 'in_' + name; s.k = collections.Counter(); kit.coll(s.c); mats()

    def B(s, nm): return Batch(f'{s.n}_{nm}')

    def w(s, p): return (s.o[0] + p[0], s.o[1] + p[1], s.o[2] + p[2])

    def put(s, b, wall=None, loc=(0, 0, 0), rz=0.0, tint=None):
        o = b.done(s.w(loc), rz, tint, s.c)
        if wall: o['wall'] = wall
        return o

    def room(s, key, *a, **k): return Room(s, key, *a, **k)

    def mdl(s, name, loc, rz=0.0, sc=1.0, wall=None):
        o = kit.model(name, s.w(loc), rz, sc, s.c)
        if wall: o['wall'] = wall
        return o

    def copy(s, src, loc, rz=0.0, sc=1.0, wall=None, tint=None):
        o = inst(src, s.w(loc), rz, sc, s.c, tint)
        if wall: o['wall'] = wall
        return o

    def pic(s, img, loc, w, h, rz=0.0, wall=None, glow_=0.0, frame=None, rough=0.5, rx=90.0, uv=(0, 0, 1, 1), fw=0.03, mount=0.0):
        """Printed or lit picture facing -y before rz (rx=0 lies flat, face up)."""
        me = bpy.data.meshes.new('pic_' + img); me.from_pydata([(-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0)], [], [(0, 1, 2, 3)]); u = me.uv_layers.new()
        for i, q in enumerate(((uv[0], uv[1]), (uv[2], uv[1]), (uv[2], uv[3]), (uv[0], uv[3]))): u.data[i].uv = q
        me.materials.append(imgmat(img, glow_, rough)); o = put(bpy.data.objects.new('pic_' + img, me), s.c); o.location = s.w(loc); o.rotation_euler = (math.radians(rx), 0, math.radians(rz))
        if wall: o['wall'] = wall
        if frame:
            b = s.B('frame'); R = rotz(math.radians(rz)) @ rotx(math.radians(rx)); b.at(loc, R=R); t = 0.02
            b.box((0, 0, -0.014), (w + 0.01, h + 0.01, 0.02), frame, 0)
            for x, y, a, c in ((0, h / 2 + fw / 2, w + 2 * fw, fw), (0, -h / 2 - fw / 2, w + 2 * fw, fw), (-w / 2 - fw / 2, 0, fw, h), (w / 2 + fw / 2, 0, fw, h)): b.box((x, y, 0), (a, c, 0.035), frame, 0.006)
            s.put(b, wall)
        return o

    def on(s, img, R, side, c, z, w, h, out=0.02, **k): p, r = R.at(side, c, z, out); return s.pic(img, p, w, h, r, k.pop('wall', f'{R.key}:{side}'), **k)

    def text(s, t, loc, size, m, rz=0.0, wall=None, **k):
        o = text(t, s.w(loc), size, m, rz, c=s.c, **k)
        if wall: o['wall'] = wall
        return o

    def light(s, kind, loc, watts, color, size=0.3, aim=None, spot=None, night_only=False):
        o = lamp(kind, 'in_' + s.n, s.w(loc), watts, color, size, spot, None if aim is None else s.w(aim), night_only, s.c); o['inside'] = 1; return o

    def snap(s, kind, loc, rz=0.0, h=0.0, who='both', note=''):
        s.k[kind] += 1; o = bpy.data.objects.new(f'SNAP_{s.n}_{kind}_{s.k[kind]:02d}', None); put(o, s.c); o.empty_display_type = 'ARROWS'; o.empty_display_size = 0.25; o.location = s.w(loc); o.rotation_euler = (0, 0, math.radians(rz)); o['snap'] = kind; o['h'] = float(h); o['who'] = who; o['note'] = note; return o

    def joint(s, b, loc, rz=0.0, kind='rot', lim=95, open_=0, wall=None, axis='z', name=None):
        """A moving part drawn with its hinge (or closed position) at the origin."""
        o = s.put(b, wall, loc, rz); o['joint'], o['axis'], o['lim'], o['rest'] = kind, axis, float(lim), float(rz); o['base'] = list(o.location)
        if name: o.name = f'JOINT_{s.n}_{name}'
        set_joint(o, open_); return o


def set_joint(o, v):
    """v in degrees (rot) or metres (slide)."""
    o['open'] = float(v); r = math.radians(o['rest'])
    if o['joint'] == 'slide': b = o['base']; o.location = (b[0] + math.sin(r) * v, b[1] - math.cos(r) * v, b[2])          # towards local -y
    elif o['joint'] == 'slidex': b = o['base']; o.location = (b[0] + math.cos(r) * v, b[1] + math.sin(r) * v, b[2])         # towards local +x
    elif o['joint'] == 'slidez': b = o['base']; o.location = (b[0], b[1], b[2] + v)
    elif o['joint'] == 'bunch': o.scale = (1 - v, 1 + 0.5 * v, 1)                      # stage curtain gathers towards its outer edge; v = share that is gone
    elif o['joint'] == 'roll': b = o['base']; H = o['height']; s = max(0.06, 1 - v / H); o.scale = (1, 1, s); o.location = (b[0], b[1], b[2] + H * (1 - s))          # rolls up under its box
    elif o['axis'] == 'z': o.rotation_euler = (0, 0, r + math.radians(v))
    else: o.rotation_euler = (math.radians(v), 0, r)


def door(P, R, side, c, w=1.0, h=2.3, style='panel', m=None, open_=0, hinge=-1, name=None, sign=None, lim=88, z=0.0, out=0.0, back=True):
    """Door leaf in the hole (c - w/2 .. c + w/2) of a wall. hinge -1 = left as seen from the room; opens into the room."""
    d = mats(); m = m or d['frame_g']; b = P.B('door'); HO = 0.04; b.at((0, HO, 0)); SY = (-1, 1) if back else (-1,); g = 0.012; q = -hinge; W = w - 2 * g; X = lambda a, e: tuple(sorted((q * a, q * e)))
    if style == 'panel':
        b.bz(*X(0, W), -0.022, 0.022, 0.012, h - g, m, 0.004); [b.box((q * W / 2, sy * 0.024, zz), (W - 0.26, 0.014, hh), m, 0.006) for sy in (-1, 1) for zz, hh in ((h * 0.27, h * 0.36), (h * 0.72, h * 0.4))]
    elif style in ('swing', 'steel'):
        s_ = d['steel'] if style == 'swing' else m; b.bz(*X(0, W), -0.02, 0.02, 0.012, h - g, s_, 0.004); [b.bz(*X(0.03, W - 0.03), sy * 0.022 - 0.002, sy * 0.022 + 0.002, 0.05, 0.42, d['chrome'], 0) for sy in (-1, 1)]
        if style == 'swing': [b.cyl((q * W / 2, sy * 0.022, h * 0.69), 0.19, 0.012, d['chrome'], 24, 'y') for sy in (-1, 1)]; [b.cyl((q * W / 2, sy * 0.029, h * 0.69), 0.155, 0.004, d['water'], 24, 'y') for sy in (-1, 1)]
        else: b.box((q * W / 2, -0.05, 1.02), (W - 0.16, 0.05, 0.06), d['red'], 0.01)
    elif style == 'glass':
        for a, e, z0, z1 in ((0, 0.08, 0.012, h - g), (W - 0.08, W, 0.012, h - g), (0.08, W - 0.08, 0.012, 0.25), (0.08, W - 0.08, h - 0.12, h - g)): b.bz(*X(a, e), -0.025, 0.025, z0, z1, m, 0.004)
        b.quad([(X(0.08, W - 0.08)[0], 0, 0.25), (X(0.08, W - 0.08)[1], 0, 0.25), (X(0.08, W - 0.08)[1], 0, h - 0.12), (X(0.08, W - 0.08)[0], 0, h - 0.12)], d['glassc'])
    if style in ('panel',): [(b.cyl((q * (W - 0.09), sy * 0.032, 1.0), 0.028, 0.02, d['brass'], 14, 'y'), b.ball((q * (W - 0.09), sy * 0.07, 1.0), 0.032, d['brass'], 12, 7)) for sy in SY]; b.box((q * (W - 0.09), -0.024, 1.13), (0.035, 0.006, 0.05), d['brass'], 0.002)
    if style in ('steel', 'glass'): [b.bar((q * (W - 0.1), sy * 0.06, 0.95), (q * (W - 0.1), sy * 0.06, 1.3), 0.014, d['chrome'], 8) for sy in SY]
    b.at(); [b.cyl((0, 0, zz), 0.011, 0.1, d['steel'], 8) for zz in (0.25, h / 2, h - 0.25)]
    p, r = R.at(side, c, z, HO + out); a = math.radians(r); k = hinge * W / 2; loc = (p[0] + k * math.cos(a) + 0.0, p[1] + k * math.sin(a), p[2])
    o = P.joint(b, loc, r, 'rot', lim * hinge, open_ * hinge, f'{R.key}:{side}', 'z', name or f'door_{R.key}_{side}')
    P.snap('grab', (p[0] - k * 0.85 * math.cos(a) + 0.35 * math.sin(a), p[1] - k * 0.85 * math.sin(a) - 0.35 * math.cos(a), p[2] + 1.0), r, 1.0, note='door ' + (name or R.key)); return o


def entry(P, cx, m, bar='brass', w=2.52, h=2.5, plate=None, y=1.05, lim=104):
    """Street entrance: two glass leaves that swing in, 2.52 m wide and 2.5 m high, so that Brutus passes front on under a free head."""
    d = mats(); g = 0.008; W = w / 2 - 0.02 - g
    leaf = []
    for s in (-1, 1):
        X = lambda a, c: tuple(sorted((-s * a, -s * c))); e = P.B('entry'); [e.bz(*X(a, c), -0.03, 0.03, u, v, m, 0.006) for a, c, u, v in ((0, 0.11, 0.02, h), (W - 0.11, W, 0.02, h), (0.11, W - 0.11, 0.02, 0.3), (0.11, W - 0.11, h - 0.12, h))]; x0, x1 = X(0.11, W - 0.11)
        e.quad([(x0, 0, 0.3), (x1, 0, 0.3), (x1, 0, h - 0.12), (x0, 0, h - 0.12)], d['glassc'])
        for k in (-1, 1): e.bar((-s * (W - 0.17), k * 0.085, 0.8), (-s * (W - 0.17), k * 0.085, 1.5), 0.016, d[bar], 12); [e.bar((-s * (W - 0.17), k * 0.085, z), (-s * (W - 0.055), k * 0.028, z), 0.009, d[bar], 8) for z in (0.86, 1.44)]
        [e.cyl((-s * 0.03, 0.0, z), 0.012, 0.09, d['steel'], 8) for z in (0.3, h - 0.3)]; plate and plate(e, s, W)
        leaf.append(P.joint(e, (cx + s * (w / 2 - 0.02), y, 0), 0, 'rot', -lim * s, 0, name=f'entry_{"LR"[s > 0]}'))
    P.snap('grab', (cx + 0.2, y - 0.4, 1.15), 0, 1.15, note='entry handle'); P.snap('door', (cx, 2.0, 0), 0, note='entry inside'); P.snap('door', (cx, -0.5, 0), 180, note='entry outside'); return leaf


def stick(o, leaf):
    """Lettering that swings with its door."""
    bpy.context.view_layer.update(); o.parent = leaf; o.matrix_parent_inverse = leaf.matrix_world.inverted(); return o


# ------------------------------------------------------------------ labelled goods
class Goods:
    """Shelf stock as one mesh: every pack wears a label of the product sheet (family f, design k)."""

    def __init__(s, P, name): s.P, s.name = P, name; s.V, s.F, s.U, s.Mi, s.Nn = [], [], [], [], []; s.T = None

    def at(s, p, rz=0.0): s.T = (rotz(math.radians(rz)), np.array(p, float)); return s

    def _uv(s, f, k): return k / 8 + 0.002, 1 - (f + 1) / 8 + 0.002, (k + 1) / 8 - 0.002, 1 - f / 8 - 0.002

    def add(s, v, faces, uvs, mi, nn):
        v = np.array(v, float) @ s.T[0].T + s.T[1]; n = len(s.V); s.V += v.tolist(); s.F += [tuple(n + i for i in q) for q in faces]; s.U += uvs; s.Mi += mi; s.Nn += (np.array(nn, float) @ s.T[0].T).tolist()

    def box(s, x, y, z, w, d, h, f, k, turn=0.0):
        j_ = 0.0012 * ((len(s.V) * 0.6180339) % 1); w += j_; h += j_                      # packs are never exactly the same height
        u0, v0, u1, v1 = s._uv(f, k); e = 0.006; c, sn = math.cos(turn), math.sin(turn); R = lambda a, b_: (x + a * c - b_ * sn, y + a * sn + b_ * c)
        for (a0, b0), (a1, b1), n, uv in (((-w / 2, 0), (w / 2, 0), (0, -1, 0), (u0, v0, u1, v1)), ((w / 2, 0), (w / 2, d), (1, 0, 0), (u0 + 0.01, v0, u0 + 0.045, v1)), ((-w / 2, d), (-w / 2, 0), (-1, 0, 0), (u1 - 0.045, v0, u1 - 0.01, v1)), ((w / 2, d), (-w / 2, d), (0, 1, 0), (u0, v0, u1, v1))):
            p, q = R(a0, b0), R(a1, b1); s.add([(*p, z), (*q, z), (*q, z + h), (*p, z + h)], [(0, 1, 2, 3)], [[(uv[0], uv[1]), (uv[2], uv[1]), (uv[2], uv[3]), (uv[0], uv[3])]], [0], [(n[0] * c - n[1] * sn, n[0] * sn + n[1] * c, 0)] * 4)
        P4 = [R(-w / 2, 0), R(w / 2, 0), R(w / 2, d), R(-w / 2, d)]; s.add([(*p, z + h) for p in P4], [(0, 1, 2, 3)], [[(u0 + 0.02, v1 - 0.004)] * 4], [0], [(0, 0, 1)] * 4)

    def round(s, x, y, z, prof, f, k, lab, seg=14, body=0, lid=1, twist=0.0):
        """prof = [(r, z)...]; the label wraps between profile points lab=(i, j) (front centred on -y); other bands use material `body`."""
        u0, v0, u1, v1 = s._uv(f, k); um = (u0 + u1) / 2
        for i, ((r0, z0), (r1, z1)) in enumerate(zip(prof[:-1], prof[1:])):
            isl = lab[0] <= i < lab[1]; V = []; N = []; F = []; U = []; dz, dr = z1 - z0, r1 - r0; ln = math.hypot(dz, dr) or 1
            for j in range(seg + 1): a = -math.pi / 2 + twist + 2 * math.pi * j / seg - math.pi; ca, sa = math.cos(a), math.sin(a); V += [(x + r0 * ca, y + r0 * sa, z + z0), (x + r1 * ca, y + r1 * sa, z + z1)]; N += [(ca * dz / ln, sa * dz / ln, -dr / ln)] * 2
            for j in range(seg):
                F.append((2 * j, 2 * j + 2, 2 * j + 3, 2 * j + 1)); fr = lambda t: u0 + (u1 - u0) * (0.5 + (abs(((t * 2 + 0.5) % 1.0)) - 0.5))
                ta, tb = j / seg, (j + 1) / seg; q0 = ((ta * 2 + 0.5) % 1.0); q1 = q0 + 2 / seg; a_, b_ = u0 + (u1 - u0) * min(1, q0), u0 + (u1 - u0) * min(1, q1)
                U.append([(a_, v0), (b_, v0), (b_, v1), (a_, v1)] if isl else [(u0 + 0.004, v1 - 0.003)] * 4)
            s.add(V, F, U, [0 if isl else body if i < len(prof) - 2 else lid] * seg, N)
        r, zt = prof[-1]
        if r > 0.004: s.add([(x + r * math.cos(2 * math.pi * j / seg), y + r * math.sin(2 * math.pi * j / seg), z + zt) for j in range(seg)], [tuple(range(seg))], [[(u0 + 0.004, v1 - 0.003)] * seg], [lid], [(0, 0, 1)] * seg)

    def bag(s, x, y, z, w, d, h, f, k, turn=0.0):
        """Pillow bag: bulging front with crimped ends."""
        u0, v0, u1, v1 = s._uv(f, k); nx, nz = 6, 6; c, sn = math.cos(turn), math.sin(turn); V = []; N = []; UV = []
        for j in range(nz + 1):
            for i in range(nx + 1):
                a, b_ = i / nx, j / nz; q = (math.sin(math.pi * min(1, max(0, a))) ** 0.5) * (math.sin(math.pi * b_) ** 0.6); px, py = (a - 0.5) * w * (1 - 0.06 * math.sin(math.pi * b_)), -d / 2 * q + d / 2; V.append((x + px * c - py * sn, y + px * sn + py * c, z + b_ * h)); n = np.array([(a - 0.5) * 1.5, -1, (b_ - 0.5) * 1.1]); n /= np.linalg.norm(n); N.append((n[0] * c - n[1] * sn, n[0] * sn + n[1] * c, n[2])); UV.append((u0 + (u1 - u0) * a, v0 + (v1 - v0) * b_))
        F = [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(nz) for i in range(nx)]; s.add(V, F, [[UV[i] for i in q] for q in F], [0] * len(F), N)

    def pack(s, f, k, x, y, z, sc=1.0, turn=0.0):
        """One pack in its natural shape; returns its width."""
        S = SIZE[f]; w, d, h = [q * sc for q in S]
        if f == 1: s.bag(x, y, z, w, d, h, f, k, turn)
        elif f == 2: r = w / 2; s.round(x, y + r, z, [(r * 0.96, 0), (r, 0.004), (r, h - 0.004), (r * 0.94, h)], f, k, (1, 2), 14, 1, 1, turn)
        elif f == 5 and k == 3: r = w * 0.36; s.round(x, y + r, z, [(r * 0.8, 0), (r, 0.012), (r, h * 0.72), (r * 0.8, h * 0.78)], f, k, (1, 2), 14, 1, 1, turn)
        elif f == 5 and k != 4: r = w * 0.42; s.round(x, y + r, z, [(r * 0.85, 0), (r, 0.012), (r, h * 0.2), (r, h * 0.62), (r * 0.8, h * 0.76), (r * 0.36, h * 0.9), (r * 0.36, h * 0.92), (r * 0.4, h * 0.93), (r * 0.4, h)], f, k, (2, 3), 14, 0, 0, turn)
        elif f == 6 and k in (0, 1, 3, 5): r = w * 0.44; s.round(x, y + r, z, [(r, 0), (r, h * 0.12), (r, h * 0.66), (r * 0.35, h * 0.8), (r * 0.35, h * 0.86), (r * 0.6, h * 0.87), (r * 0.6, h)], f, k, (1, 2), 12, 0, 2, turn)
        elif f == 7 and k in (2,): s.box(x, y, z, w * 1.5, d * 1.4, h, f, k, turn); return w * 1.5
        elif f == 7 and k in (0, 1, 4): r = w * 0.42; s.round(x, y + r, z, [(r * 0.96, 0), (r, 0.004), (r, h * 0.86), (r * 1.03, h * 0.87), (r * 1.03, h)], f, k, (1, 2), 14, 1, 3, turn)
        else: s.box(x, y, z, w, d, h, f, k, turn)
        return w

    def row(s, p, rz, L, fams, rnd, sc=1.0, hmax=0.34, gap=0.05, deep=2, z=0.0):
        """Fill a shelf L metres long; its front edge starts at p and runs along +x turned by rz; packs look towards -y."""
        s.at(p, rz); x = 0.02
        while x < L - 0.05:
            f = rnd.choice(fams); k = rnd.randrange(8); w, d, h = [q * sc for q in SIZE[f]]
            if f == 7 and k == 2: w *= 1.5
            t = min(1.0, hmax / h); n = rnd.choice((2, 3, 3, 4, 5)) if w < 0.15 else rnd.choice((1, 2, 2, 3))
            if rnd.random() < gap: x += w * 1.2; continue
            for _ in range(n):
                if x + w * t > L - 0.01: x = L; break
                st = 2 if f == 2 and 2 * h * t < hmax else 1
                for q in range(deep):
                    for j in range(st):
                        if q == 0 and rnd.random() < 0.05: continue
                        s.pack(f, k, x + w * t / 2, 0.015 + rnd.uniform(0, 0.02) + q * (d * t + 0.012), z + j * h * t, sc * t, rnd.uniform(-0.06, 0.06))
                x += w * t + 0.006
            x += 0.012

    def done(s, wall=None):
        d = mats(); me = bpy.data.meshes.new(s.name); me.from_pydata(s.V, [], s.F); u = me.uv_layers.new(); u.data.foreach_set('uv', np.array([c for q in s.U for c in q], np.float32).ravel())
        for m in (d['atlas'], d['chrome'], d['red'], d['dark']): me.materials.append(m)
        me.polygons.foreach_set('material_index', np.array(s.Mi, np.int32)); me.shade_smooth(); me.normals_split_custom_set_from_vertices(np.array(s.Nn, np.float32)); o = put(bpy.data.objects.new(f'{s.P.n}_{s.name}', me), s.P.c); o.location = s.P.o
        if wall: o['wall'] = wall
        return o


SIZE = [(0.21, 0.075, 0.31), (0.2, 0.1, 0.27), (0.1, 0.1, 0.135), (0.13, 0.07, 0.22), (0.17, 0.07, 0.2), (0.105, 0.105, 0.3), (0.12, 0.11, 0.29), (0.15, 0.11, 0.17)]


# ------------------------------------------------------------------ furniture and clutter (drawn at the batch's local origin)
def pizza3(b, x, y, z, r, cut=0, seed=1):
    """A real pizza: raised crust, sauce edge, cheese, pepperoni, basil. cut = slices already gone."""
    d = mats(); rnd = random.Random(seed); a0 = 0; a1 = 2 * math.pi * (8 - cut) / 8; sg = max(6, int(28 * (8 - cut) / 8)); kw = dict(a0=a0, a1=a1) if cut else {}
    b.lathe((x, y, z), [(r * 0.9, 0), (r * 0.99, r * 0.03), (r, r * 0.08), (r * 0.95, r * 0.13), (r * 0.88, r * 0.1), (r * 0.86, r * 0.06)], d['crust'], sg, caps=False, **kw); b.lathe((x, y, z), [(r * 0.88, r * 0.055), (r * 0.84, r * 0.075)], d['sauce'], sg, caps=False, **kw); b.lathe((x, y, z), [(r * 0.85, r * 0.06), (r * 0.83, r * 0.085), (0.0001, r * 0.085)], d['cheese'], sg, caps=False, **kw)
    for q, n, o in ((0.28, 3, 0.4), (0.62, 8, 0.2)):
        for i in range(n):
            t = o + 2 * math.pi * i / n
            if t % (2 * math.pi) < a1 - 0.1: b.cyl((x + r * q * math.cos(t), y + r * q * math.sin(t), z + r * 0.09), r * 0.12, r * 0.02, d['pep'], 12)
    for i in range(7):
        t, q = rnd.uniform(0.1, a1 - 0.1), rnd.uniform(0.2, 0.75); b.box((x + r * q * math.cos(t), y + r * q * math.sin(t), z + r * 0.1), (r * 0.13, r * 0.06, r * 0.015), d['basil'], 0, rz=rnd.uniform(0, 180))


def plate(b, x, y, z, r=0.13, m=None): b.lathe((x, y, z), [(r * 0.55, 0), (r * 0.62, 0.004), (r, 0.018), (r * 0.98, 0.022), (r * 0.6, 0.01), (0.0001, 0.009)], m or mats()['whiteP'], 24, caps=False)


def mug(b, x, y, z, m=None, liq=None, r=0.042, h=0.095, a=0.0):
    m = m or mats()['whiteP']; b.lathe((x, y, z), [(r * 0.85, 0), (r, 0.012), (r, h), (r * 0.88, h), (r * 0.88, h * 0.82)], m, 16, caps=False); b.lathe((x, y, z), [(r * 0.88, h * 0.82), (0.0001, h * 0.82)], liq or mats()['cola'], 16, caps=False); c, s = math.cos(a), math.sin(a); P = [(x + c * (r + 0.004 + 0.03 * math.sin(t)), y + s * (r + 0.004 + 0.03 * math.sin(t)), z + h * 0.5 + 0.03 * math.cos(t)) for t in np.linspace(0, math.pi, 6)]; b.pipe(P, 0.006, m, 6)


def glass_(b, x, y, z, liq=None, h=0.13, r=0.034, straw=None):
    d = mats(); b.lathe((x, y, z), [(r * 0.78, 0), (r, h)], d['glassc'], 16, caps=False); liq is not None and b.lathe((x, y, z + 0.006), [(r * 0.76, 0), (r * 0.92, h * 0.72), (0.0001, h * 0.72)], liq, 16, caps=False); straw and b.bar((x - r * 0.3, y, z + 0.01), (x + r * 0.9, y, z + h * 1.5), 0.004, straw, 6)


def shaker(b, x, y, z, m): d = mats(); b.lathe((x, y, z), [(0.018, 0), (0.02, 0.05), (0.015, 0.062)], m, 12); b.lathe((x, y, z + 0.06), [(0.018, 0), (0.016, 0.016), (0.008, 0.022)], d['chrome'], 12)


def sneaker(b, x, y, z, m, L=0.32, rz=0.0, stripe=None):
    """Trainer on the floor, toe to -y: sole, rounded toe, upper with a dark opening, tongue, laces, side stripe."""
    d = mats(); w = 0.4 * L; wh = d['whiteP']; b.push((x, y, z), rz)
    b.box((0, 0, 0.055 * L), (w, L, 0.11 * L), wh, 0.045 * L); b.box((0, 0.01 * L, 0.025 * L), (w * 1.015, L * 0.98, 0.03 * L), d['dark'], 0.01 * L)
    b.ball((0, -0.3 * L, 0.1 * L), w * 0.47, m, 16, 10, 0.72); b.box((0, -0.06 * L, 0.19 * L), (w * 0.88, 0.5 * L, 0.2 * L), m, 0.07 * L, R=rotx(-0.2)); b.box((0, 0.27 * L, 0.24 * L), (w * 0.9, 0.42 * L, 0.32 * L), m, 0.08 * L)
    b.box((0, 0.25 * L, 0.397 * L), (w * 0.58, 0.28 * L, 0.016 * L), d['dark'], 0.004); b.box((0, 0.07 * L, 0.38 * L), (w * 0.5, 0.05 * L, 0.2 * L), m, 0.018 * L, R=rotx(0.35))
    for i in range(4): t = i / 3; b.box((0, (-0.2 + 0.2 * t) * L, (0.268 + 0.043 * t) * L), (w * 0.52, 0.022 * L, 0.022 * L), wh, 0.006 * L)
    for sx in (-1, 1): b.box((sx * w * 0.448, 0.06 * L, 0.2 * L), (0.012 * L, 0.05 * L, 0.2 * L), stripe or wh, 0.003, R=rotx(0.5))
    b.pop()


def bottle(b, x, y, z, m, h=0.3, r=0.037, label=None, cap=None):
    b.smooth_lathe((x, y, z), [(0.001, 0), (r * 0.9, 0.002), (r, 0.015), (r, h * 0.55), (r * 0.9, h * 0.63), (r * 0.38, h * 0.76), (r * 0.34, h * 0.96), (r * 0.36, h)], m, 14); label and b.lathe((x, y, z), [(r * 1.015, h * 0.16), (r * 1.015, h * 0.46)], label, 14, caps=False); b.cyl((x, y, z + h), r * 0.4, 0.02, cap or mats()['red'], 10)


def napkins(b, x, y, z): d = mats(); b.box((x, y, z + 0.06), (0.12, 0.09, 0.12), d['chrome'], 0.01); b.box((x, y - 0.046, z + 0.06), (0.08, 0.006, 0.07), d['paper'], 0); b.box((x, y - 0.055, z + 0.055), (0.05, 0.02, 0.05), d['paper'], 0, R=rotx(-0.4))


def papers(b, x, y, z, n=8, rnd=None, w=0.21, h=0.29, m=None):
    rnd = rnd or random.Random(int(x * 91 + y * 37) & 255)
    for i in range(n): b.box((x + rnd.uniform(-0.008, 0.008), y + rnd.uniform(-0.008, 0.008), z + 0.0025 + 0.004 * i), (w, h, 0.0035), m or mats()['paper'], 0, rz=rnd.uniform(-6, 6))


def books(b, x, y, z, n, rnd, h=0.24, dep=0.17, lean=True):
    d = mats(); C = [d[k] for k in ('red', 'teal', 'mustard', 'blue', 'cream', 'woodd', 'green', 'dark')]
    for i in range(n): w = rnd.uniform(0.022, 0.05); hh = h * rnd.uniform(0.72, 1.0); b.box((x + w / 2, y, z + hh / 2), (w * 0.94, dep * rnd.uniform(0.8, 1), hh), rnd.choice(C), 0.002); b.box((x + w / 2, y - dep * 0.44, z + hh * 0.78), (w * 0.95, 0.03, 0.012), d['cream'], 0); x += w
    return x


def pot(b, x, y, z, s=1.0, kind='bush', seed=1, m=None):
    """Plant in a pot, leaves as real leaf blades."""
    d = mats(); rnd = random.Random(seed); m = m or d['terra']; b.lathe((x, y, z), [(0.09 * s, 0), (0.13 * s, 0.2 * s), (0.145 * s, 0.2 * s), (0.145 * s, 0.245 * s), (0.12 * s, 0.245 * s), (0.12 * s, 0.215 * s), (0.0001, 0.215 * s)], m, 18, caps=False); n = {'bush': 34, 'snake': 11, 'palm': 11, 'trail': 30}[kind]
    for i in range(n):
        a = i * 2.4 + rnd.uniform(-0.3, 0.3); c, sn = math.cos(a), math.sin(a); lf = d['leaf'] if i % 3 else d['leaf2']
        if kind == 'snake': L, w, t, r0 = rnd.uniform(0.35, 0.62) * s, 0.045 * s, 0.12, 0.05 * s
        elif kind == 'palm': L, w, t, r0 = rnd.uniform(0.6, 0.85) * s, 0.11 * s, rnd.uniform(0.35, 0.8), 0.02 * s
        elif kind == 'trail': L, w, t, r0 = rnd.uniform(0.18, 0.34) * s, 0.07 * s, rnd.uniform(0.8, 1.6), 0.07 * s
        else: L, w, t, r0 = rnd.uniform(0.22, 0.42) * s, 0.09 * s, rnd.uniform(0.15, 1.0), 0.04 * s
        P = []; px, pz, th = r0, z + 0.21 * s, t * 0.35
        for k in range(5): P.append((px, pz)); px += L / 4 * math.sin(th); pz += L / 4 * math.cos(th); th += t * 0.42
        W = (0.35, 0.95, 1.0, 0.65, 0.04)
        for k in range(4): (r0_, z0), (r1_, z1) = P[k], P[k + 1]; q = [(x + c * r0_ - sn * w * W[k] / 2, y + sn * r0_ + c * w * W[k] / 2, z0), (x + c * r0_ + sn * w * W[k] / 2, y + sn * r0_ - c * w * W[k] / 2, z0), (x + c * r1_ + sn * w * W[k + 1] / 2, y + sn * r1_ - c * w * W[k + 1] / 2, z1), (x + c * r1_ - sn * w * W[k + 1] / 2, y + sn * r1_ + c * w * W[k + 1] / 2, z1)]; b.quad(q, lf)


def clock_(b, z=0.0, r=0.17, rim=None, h=10, m=9):
    """Wall clock at the local origin, facing -y."""
    d = mats(); b.cyl((0, -0.02, z), r, 0.04, rim or d['dark'], 32, 'y'); b.cyl((0, -0.042, z), r * 0.9, 0.006, d['paper'], 32, 'y')
    for i in range(12): a = math.pi / 6 * i; b.box((r * 0.75 * math.sin(a), -0.047, z + r * 0.75 * math.cos(a)), (0.008, 0.004, r * (0.16 if i % 3 == 0 else 0.09)), d['dark'], 0, R=roty(a))
    for a, L, w in ((2 * math.pi * (h + m / 60) / 12, 0.45, 0.014), (2 * math.pi * m / 60, 0.7, 0.009)): b.box((r * L / 2 * math.sin(a), -0.052, z + r * L / 2 * math.cos(a)), (w, 0.004, r * L), d['dark'], 0, R=roty(a))
    b.cyl((0, -0.055, z), 0.012, 0.006, d['red'], 10, 'y')


def pendant(P, b, x, y, zc, drop, m, r=0.2, watts=26, color=0xffe9cf, wire=None):
    d = mats(); z = zc - drop; b.cyl((x, y, zc - 0.015), 0.05, 0.03, wire or d['dark'], 14); b.bar((x, y, zc), (x, y, z + r * 0.9), 0.006, wire or d['dark'], 6); b.lathe((x, y, z), [(r, 0), (r * 0.94, r * 0.3), (r * 0.62, r * 0.68), (r * 0.2, r * 0.88), (r * 0.16, r * 1.0)], m, 24, caps=False); b.lathe((x, y, z), [(r * 0.15, r * 0.97), (r * 0.58, r * 0.66), (r * 0.9, r * 0.29), (r * 0.97, 0.0)], d['whiteP'], 24, caps=False); b.ball((x, y, z + r * 0.32), r * 0.24, d['warm'], 14, 8); P.light('POINT', (x, y, z - 0.03), watts, color, 0.07)


def tubes(P, b, x, y, z, L=1.2, along='x', watts=45, color=0xf6fbff, w=0.3):
    """Ceiling light panel with two tubes behind ribs."""
    d = mats(); sx, sy = (L, w) if along == 'x' else (w, L); b.box((x, y, z - 0.03), (sx, sy, 0.06), d['whiteP'], 0.01); b.box((x, y, z - 0.064), (sx - 0.05, sy - 0.05, 0.012), d['tube'], 0); n = int(L / 0.12)
    for i in range(1, n): q = -L / 2 + L * i / n; b.box((x + (q if along == 'x' else 0), y + (0 if along == 'x' else q), z - 0.075), (0.008, sy - 0.05, 0.012) if along == 'x' else (sx - 0.05, 0.008, 0.012), d['whiteP'], 0)
    P.light('AREA', (x, y, z - 0.1), watts, color, max(0.5, L * 0.7), aim=(x, y, 0))


def ceiling_bits(b, pts, z, kind='sprinkler'):
    d = mats()
    for x, y in pts:
        if kind == 'sprinkler': b.cyl((x, y, z - 0.008), 0.04, 0.016, d['chrome'], 14); b.cyl((x, y, z - 0.035), 0.012, 0.05, d['brass'], 8); b.cyl((x, y, z - 0.062), 0.03, 0.005, d['brass'], 12)
        elif kind == 'smoke': b.cyl((x, y, z - 0.02), 0.075, 0.04, d['plastic'], 20); b.ball((x + 0.04, y, z - 0.041), 0.006, d['led_r'], 6, 4)
        else: b.box((x, y, z - 0.012), (0.5, 0.5, 0.024), d['whiteP'], 0.006); [b.box((x, y - 0.18 + 0.06 * i, z - 0.028), (0.42, 0.03, 0.01), d['greyp'], 0, R=rotx(0.5)) for i in range(7)]


def chair(P, loc, rz, frame='woodd', seat='leather', h=0.46, sc=1.0, snap=True, key=None):
    """Café chair with a curved back, 4 legs and stretchers; its front is -y. Seat height h."""
    d = mats(); k = f'chair_{frame}_{seat}_{h:g}'
    if k not in SRC:
        b = Batch(k); f, s = d[frame], d[seat]; b.box((0, 0, h - 0.045), (0.44, 0.43, 0.035), f, 0.01); b.box((0, 0, h - 0.012), (0.41, 0.4, 0.045), s, 0.02)
        for x in (-1, 1): b.bar((x * 0.185, -0.18, h - 0.05), (x * 0.2, -0.2, 0), 0.02, f, 8, 0.015); b.bar((x * 0.185, 0.18, h - 0.05), (x * 0.2, 0.22, 0), 0.02, f, 8, 0.015); b.pipe([(x * 0.185, 0.18, h - 0.04), (x * 0.19, 0.205, h + 0.25), (x * 0.18, 0.25, h + 0.5)], 0.018, f, 8); b.bar((x * 0.195, -0.19, 0.17), (x * 0.195, 0.2, 0.17), 0.01, f, 6)
        for zz, hh in ((h + 0.44, 0.13), (h + 0.24, 0.05)): [b.box((q * 0.09, 0.215 + 0.1 * (zz - h - 0.24) - 0.02 * abs(q) + 0.02, zz), (0.1, 0.022, hh), f, 0.008) for q in (-1.5, -0.5, 0.5, 1.5)]
        b.bar((-0.195, 0, 0.17), (0.195, 0, 0.17), 0.01, f, 6); SRC[k] = b.done(link=False)
    o = P.copy(SRC[k], loc, rz, sc); o['movable'] = 1; snap and P.snap('sit', (loc[0], loc[1], loc[2] + h * sc), rz, h * sc, note='chair'); return o


def bigchair(P, loc, rz, h=0.41, name='BRUTUS'):
    """The reinforced chair of the big one: square steel legs with welded gussets, bolted oak planks, his name on a brass plate. Front is -y; seat 1.20 x 0.62."""
    d = mats(); b = P.B('bigchair'); b.push((loc[0], loc[1], loc[2]), rz); w, l = 1.20, 0.62; f, o = d['dark'], d['wood']
    for x in (-1, 1):
        for y in (-1, 1): b.box((x * (w / 2 - 0.05), y * (l / 2 - 0.05), (h - 0.06) / 2), (0.075, 0.075, h - 0.06), f, 0.008); b.box((x * (w / 2 - 0.05), y * (l / 2 - 0.05), 0.008), (0.12, 0.12, 0.016), d['steel'], 0.003)
        b.box((x * (w / 2 - 0.05), 0, h - 0.085), (0.06, l - 0.1, 0.05), f, 0.006); b.box((x * (w / 2 - 0.05), 0, 0.14), (0.045, l - 0.16, 0.045), f, 0.005); b.box((x * (w / 2 - 0.07), l / 2 - 0.045, h + 0.36), (0.075, 0.06, 0.78), f, 0.008)
        for y in (-1, 1): b.prism([(x * (w / 2 - 0.09), h - 0.11), (x * (w / 2 - 0.25), h - 0.11), (x * (w / 2 - 0.09), h - 0.25)][::-x], -0.008, 0.008, f, R=rotx(math.pi / 2), off=(0, y * (l / 2 - 0.05), 0))
    [b.box((0, y * (l / 2 - 0.05), h - 0.085), (w - 0.1, 0.05, 0.05), f, 0.006) for y in (-1, 0, 1)]
    for i in range(4): y = -l / 2 + 0.075 + i * 0.152; b.box((0, y, h - 0.028), (w, 0.142, 0.056), o, 0.012); [(b.cyl((x * (w / 2 - 0.05), y, h + 0.002), 0.016, 0.008, d['steel'], 6)) for x in (-1, 1)]
    for zz in (0.25, 0.44, 0.63): b.box((0, l / 2 - 0.095, h + zz), (w - 0.02, 0.045, 0.165), o, 0.012); [b.cyl((x * (w / 2 - 0.07), l / 2 - 0.121, h + zz), 0.015, 0.008, d['steel'], 6, 'y') for x in (-1, 1)]
    b.box((0, l / 2 - 0.1205, h + 0.63), (0.62, 0.008, 0.125), d['brass'], 0.003); b.box((0, l / 2 - 0.012, h + 0.44), (0.74, 0.008, 0.20), d['brass'], 0.003); [b.box((x, l / 2 - 0.040, h + 0.44), (0.05, 0.05, 0.05), f, 0.004) for x in (-0.3, 0.3)]; b.pop(); P.put(b)
    c, s = math.cos(math.radians(rz)), math.sin(math.radians(rz)); at = lambda x, y, z: (loc[0] + x * c - y * s, loc[1] + x * s + y * c, loc[2] + z)
    P.text(name, at(0, l / 2 - 0.126, h + 0.63), 0.085, d['dark'], rz, extrude=0.002); P.text('RESERVED', at(0, l / 2 - 0.007, h + 0.485), 0.055, d['dark'], rz + 180, extrude=0.002); P.text(name, at(0, l / 2 - 0.007, h + 0.405), 0.085, d['dark'], rz + 180, extrude=0.002)
    P.snap('sit', (loc[0], loc[1], loc[2] + h), rz, h, 'brutus', note='bigchair')


def stepstool(P, loc, rz, h=0.30, name='BIX'):
    """Two-step stool: the small one reaches counters (his eyes are at 1.08 m, a counter is 1.06-1.10). Front is -y, he climbs towards +y."""
    d = mats(); b = P.B('stepstool'); b.push((loc[0], loc[1], loc[2]), rz); w = 0.70
    for s in (-1, 1): X = s * (w / 2 - 0.03); b.box((X, -0.19, h / 4 - 0.01), (0.024, 0.24, h / 2 - 0.02), d['wood'], 0.006); b.box((X, 0.12, h / 2 - 0.01), (0.024, 0.36, h - 0.02), d['wood'], 0.006)
    for y, z, q in ((-0.19, h / 2 - 0.008, 0.26), (0.12, h - 0.008, 0.40)): b.box((0, y, z), (w, q, 0.024), d['wood'], 0.007); [b.box((0, y - q / 2 + 0.03 + 0.03 * i, z + 0.0135), (w - 0.06, 0.010, 0.003), d['dark'], 0.001) for i in range(3)]
    b.box((0, -0.066, h * 0.72), (w - 0.07, 0.014, h * 0.38), d['yellow'], 0.003); b.pop(); P.put(b); c, s = math.cos(math.radians(rz)), math.sin(math.radians(rz)); P.text(name, (loc[0] + 0.0735 * s, loc[1] - 0.0735 * c, loc[2] + h * 0.72), 0.085, d['dark'], rz, extrude=0.002)
    P.snap('stand', (loc[0] - 0.10 * s, loc[1] + 0.10 * c, loc[2] + h + 0.004), rz + 180, h, 'bix', note='stepstool')


SRC = {}


def booth(P, x, y, w=1.25, ln=0.62, face=1, m='leather', hb=1.15, z=0.0):
    """Bench of a diner booth, seat looking to +y (face=1) or -y; x centre, y = back of the bench."""
    d = mats(); b = P.B('booth'); f = face; b.box((x, y + f * ln / 2, z + 0.16), (w - 0.06, ln - 0.08, 0.3), d['woodd'], 0.01); b.box((x, y + f * (ln / 2 + 0.03), z + 0.4), (w, ln - 0.06, 0.13), d[m], 0.045); b.box((x, y + f * 0.05, z + hb / 2 + 0.02), (w, 0.08, hb), d['woodd'], 0.015); n = max(3, int(w / 0.24))
    for i in range(n): b.box((x - w / 2 + w * (i + 0.5) / n, y + f * 0.12, z + 0.46 + (hb - 0.5) / 2), (w / n * 0.98, 0.1, hb - 0.54), d[m], 0.035)
    b.box((x, y + f * 0.07, z + hb + 0.03), (w + 0.04, 0.15, 0.05), d['wood'], 0.015); P.put(b); P.snap('sit', (x, y + f * (ln * 0.55 + 0.03), z + 0.465), 0 if f < 0 else 180, 0.465, note='booth')


TABLE = 0.87                                                                        # table top: the thick thighs of the cast (knees up to .81 on a .46 chair) go under it


def table4(b, x, y, z, w, l, h=TABLE, top=None, leg=None, cloth=False, base=0.2):
    d = mats(); b.box((x, y, z + h - 0.02), (w, l, 0.045), top or d['wood'], 0.012); b.box((x, y, z + h - 0.02), (w + 0.012, l + 0.012, 0.025), d['chrome'], 0.006); b.cyl((x, y, z + h / 2), 0.045, h - 0.05, leg or d['iron'], 14); b.lathe((x, y, z), [(base, 0), (base - 0.01, 0.02), (0.06, 0.04)], leg or d['iron'], 20)


def rtable(P, b, x, y, z, r=0.42, h=TABLE, cloth=True):
    d = mats(); b.cyl((x, y, z + h - 0.02), r, 0.04, d['wood'], 36); b.cyl((x, y, z + h / 2), 0.045, h - 0.05, d['iron'], 14); b.lathe((x, y, z), [(0.3, 0), (0.28, 0.025), (0.06, 0.055)], d['iron'], 22)
    if cloth:
        o = P.pic('gingham', (x, y, z + h + 0.012), 2 * r * 0.98, 2 * r * 0.98, 45, rx=0, rough=0.9); me = o.data; me.clear_geometry(); n = 48; V = [(0, 0, 0)]; R = r * 1.02
        for q, zz in ((1.0, 0.0), (1.03, -0.012), (1.0, -0.055)): V += [(R * q * (1 + (0.03 * math.sin(9 * 2 * math.pi * i / n) if zz < -0.03 else 0)) * math.cos(2 * math.pi * i / n), R * q * (1 + (0.03 * math.sin(9 * 2 * math.pi * i / n) if zz < -0.03 else 0)) * math.sin(2 * math.pi * i / n), zz) for i in range(n)]
        F = [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)] + [(1 + k * n + i, 1 + (k + 1) * n + i, 1 + (k + 1) * n + (i + 1) % n, 1 + k * n + (i + 1) % n) for k in range(2) for i in range(n)]; me.from_pydata(V, [], F); u = me.uv_layers.new(); t = 1 / 0.5
        for p in me.polygons:
            for li in p.loop_indices: v = V[me.loops[li].vertex_index]; k = 1 + (0.05 if v[2] < -0.03 else 0) / R; u.data[li].uv = (v[0] * k * t, v[1] * k * t)
        me.materials.append(imgmat('gingham', 0, 0.9)); me.shade_smooth()


def stool(P, loc, h=0.72, m='leather', sc=1.0):
    d = mats(); k = f'stool_{m}_{h:g}'
    if k not in SRC: b = Batch(k); b.lathe((0, 0, 0), [(0.21, 0), (0.2, 0.02), (0.05, 0.045)], d['chrome'], 24); b.cyl((0, 0, h / 2), 0.03, h - 0.08, d['chrome'], 14); b.lathe((0, 0, 0.26), [(0.16, 0), (0.17, 0.01), (0.16, 0.02), (0.15, 0.01), (0.16, 0)], d['chrome'], 20, caps=False); [b.bar((0, 0, 0.27), (0.16 * math.cos(a), 0.16 * math.sin(a), 0.27), 0.008, d['chrome'], 6) for a in (0, 2.09, 4.19)]; b.lathe((0, 0, h - 0.1), [(0.17, 0), (0.185, 0.02), (0.185, 0.045)], d['chrome'], 24, caps=False); b.smooth_lathe((0, 0, h - 0.055), [(0.001, 0), (0.16, 0), (0.18, 0.015), (0.18, 0.04), (0.15, 0.055), (0.001, 0.06)], d[m], 24); SRC[k] = b.done(link=False)
    P.copy(SRC[k], loc, 0, sc)['movable'] = 1; P.snap('sit', (loc[0], loc[1], loc[2] + h), 0, h, note='stool')


def crate(b, x, y, z, w=0.5, l=0.36, h=0.24, m=None, fill=None, rnd=None, r=0.05):
    d = mats(); m = m or d['wood']; [b.box((x, y + s * l / 2, z + h * (0.2 + 0.33 * i)), (w, 0.015, h * 0.24), m, 0.002) for s in (-1, 1) for i in range(3)]; [b.box((x + s * w / 2, y, z + h * (0.2 + 0.33 * i)), (0.015, l, h * 0.24), m, 0.002) for s in (-1, 1) for i in range(3)]; b.box((x, y, z + 0.01), (w, l, 0.015), m, 0); [b.box((x + s * (w / 2 - 0.02), y + t * (l / 2 - 0.02), z + h / 2), (0.03, 0.03, h), m, 0) for s in (-1, 1) for t in (-1, 1)]
    if fill:
        rnd = rnd or random.Random(int(x * 97 + y * 13)); nx, ny = int((w - 0.04) / (2 * r)), int((l - 0.04) / (2 * r))
        for i in range(nx):
            for j in range(ny): m_, st = fill; px, py, pz = x - w / 2 + 0.03 + r + i * (w - 0.06 - 2 * r) / max(1, nx - 1), y - l / 2 + 0.03 + r + j * (l - 0.06 - 2 * r) / max(1, ny - 1), z + h - r * rnd.uniform(0.2, 0.5); b.ball((px, py, pz), r * rnd.uniform(0.92, 1.05), m_, 12, 8, rnd.uniform(0.85, 1.0)); st and b.box((px, py, pz + r * 0.95), (r * 0.5, r * 0.12, r * 0.12), st, 0, rz=rnd.uniform(0, 180))


def extinguisher(b): d = mats(); b.cyl((0, -0.1, 0.5), 0.075, 0.42, d['red'], 18); b.ball((0, -0.1, 0.71), 0.074, d['red'], 16, 8, 0.6); b.cyl((0, -0.1, 0.77), 0.022, 0.06, d['chrome'], 10); b.box((0, -0.13, 0.81), (0.03, 0.12, 0.02), d['dark']); b.pipe([(0.02, -0.1, 0.78), (0.1, -0.1, 0.74), (0.11, -0.12, 0.5)], 0.01, d['dark'], 6); b.box((0, -0.177, 0.52), (0.09, 0.004, 0.14), d['paper'], 0); b.box((0, -0.01, 0.55), (0.05, 0.02, 0.3), d['dark'], 0)


def cable(b, P, m=None): b.pipe(P, 0.006, m or mats()['dark'], 5)
