"""Camera presets for every set: the camera is worked out from the actors and the room, not typed in by hand.

    C = Cams(actors)                 # {name: armature}, already standing where the shot starts
    C.low('brutus')                  # near the floor, looking up: he fills the frame
    C.eye('bix')                     # lens at his own eye height, never looking down on him
    C.two('bix', 'brutus')           # both, heads inside, nobody cut
    C.ots('bix', over='brutus')      # over the shoulder of the listener, soft foreground
    C.close('bix')  C.wide('bix', 'brutus')  C.insert(point, size, front)
    whip(shot_a, shot_b, f)          # keys of a whip pan: 5 frames, eased, same tripod point
Every preset tries a fan of positions round its ideal one and keeps the best that passes: lens not inside or against anything, face not hidden, head whole in the frame.
A shot is dict(eye, aim, lens, stop, focus, score). Sensor is 24 mm high, so height seen at distance D is 24 / lens * D, for 9:16 and 16:9 alike.

    python3 -m city.cams <file.blend> <place> <mood> <out.jpg> [H] [spp] [asp]      contact sheet of the presets in a place with its duo"""
import math, sys, os
import bpy
from mathutils import Vector
LENS = dict(low=24, eye=40, two=32, ots=45, close=70, wide=20, insert=85); STOP = dict(low=4.0, eye=2.8, two=4.0, ots=2.0, close=2.0, wide=8.0, insert=2.8)


class Cams:
    def __init__(s, actors, asp=9 / 16):
        import figure_rig as rig
        s.asp = asp; s.A = actors; s.dg = bpy.context.evaluated_depsgraph_get(); s.sc = bpy.context.scene; s.own = {}; s.I = {}
        for n, a in actors.items():
            hd = a.matrix_world @ rig.frame(a, 'Head'); b = dict(HH=.5); P = [hd.inverted() @ (o.evaluated_get(s.dg).matrix_world @ v.co) for o in a.children if o.type == 'MESH' and o.name.endswith(('_face', '_head')) for v in o.evaluated_get(s.dg).data.vertices]
            z0, z1 = min(p.z for p in P), max(p.z for p in P); x = max(abs(p.x) for p in P); f = (a.matrix_world.to_3x3() @ rig.frame(a, 'Head').to_3x3() @ Vector((0, -1, 0))); f.z = 0; f.normalize(); foot = a.matrix_world.translation.z
            top = max((o.evaluated_get(s.dg).matrix_world @ Vector(c)).z for o in a.children if o.type == 'MESH' and not o.get('held') for c in o.evaluated_get(s.dg).bound_box); s.own[n] = {o.name for o in a.children}
            s.I[n] = dict(face=hd @ Vector((0, min(p.y for p in P) + .02, (z0 + z1) / 2)), chin=hd @ Vector((0, 0, z0)), crown=hd @ Vector((0, 0, z1)), c=hd @ Vector((0, 0, (z0 + z1) / 2)), hw=x, HH=z1 - z0, front=f, foot=foot, top=top, H=top - foot, at=a.matrix_world.translation.copy(), half=float(a.data.bones['upperarm_l'].head_local.x) + .5 * float(a.get('ha', .2)) + .1)

    # -------------------------------------------------------------- tests
    def ray(s, p, q, skip=()):
        """First thing between p and q that is not in skip."""
        d = (q - p); L = d.length; d.normalize(); o_ = p + d * .03; left = L - .05
        while left > 0:
            h, at, _, _, o, _ = s.sc.ray_cast(s.dg, o_, d, distance=left)
            if not h: return None
            if o.name not in skip and not o.get('fx') and not s.glass(o, at): return o.name
            left -= (at - o_).length + .01; o_ = at + d * .01
        return None

    def glass(s, o, at): return False

    def uv(s, sh, p):
        q = (sh['aim'] - sh['eye']).to_track_quat('-Z', 'Y'); v = q.inverted() @ (p - sh['eye']); h = 24 / sh['lens'] * -v.z
        return (v.x / (h * s.asp) + .5, v.y / h + .5) if v.z < -.05 else (9, 9)

    def judge(s, sh, who, over=None):
        """0 = unusable; otherwise 1 minus what is lost."""
        e = sh['eye']; q = (sh['aim'] - e).to_track_quat('-Z', 'Y')
        for i in range(12):                                                         # room round the lens
            d = Vector((math.cos(i * math.pi / 6), math.sin(i * math.pi / 6), 0)); h, *_ = s.sc.ray_cast(s.dg, e, d, distance=.16)
            if h: return 0
        if s.sc.ray_cast(s.dg, e, Vector((0, 0, -1)), distance=.10)[0] or not s.sc.ray_cast(s.dg, e, Vector((0, 0, 1)), distance=9)[0]: return 0          # in the floor, or out of the room
        near = 0; own = s.own.get(over, set())
        for dx in (-.4, -.2, 0, .2, .4):
            for dy in (-.4, -.2, 0, .2, .4):
                k = 24 / sh['lens']; d = q @ Vector((dx * k * s.asp, dy * k, -1)); dist = (sh['focus'] - e).length * .72; h, _, _, _, o, _ = s.sc.ray_cast(s.dg, e, d.normalized(), distance=dist); near += bool(h and o.name not in own)
        if near > 9: return 0
        v = 1 - near * .035; X = []
        for n in who:
            I = s.I[n]; r = Vector((-I['front'].y, I['front'].x, 0)); P = [I['face'] + r * (x * I['hw'] * .6) + Vector((0, 0, z * I['HH'] * .3)) for x in (-1, 0, 1) for z in (-1, 0, 1)]; bad = sum(bool(s.ray(e, p, s.own[n])) for p in P)
            if bad > (0 if over else 2): return 0          # past a shoulder: nothing of the other one in front of the face
            v -= bad * .1
            for p in (I['crown'] + Vector((0, 0, .04)), I['chin'], I['c'] + r * I['hw'], I['c'] - r * I['hw']):
                x, y = s.uv(sh, p)
                X.append(x); m = sh.get('margin', .08) if len(who) > 1 else .03
                if not (m < x < 1 - m and .04 < y < .96): return 0
            cosang = I['front'].dot((e - I['face']).normalized())
            if cosang < (.5 if sh['kind'] == 'ots' else .25): return 0                                                # never the back or the pure profile of the one who speaks
            v -= max(0, .75 - cosang) * .5
        return v - (abs((min(X) + max(X)) / 2 - .5) * 1.2 if len(who) > 1 else 0)

    def best(s, kind, base, aim, dist, who, el=0.0, fan=(0, 15, -15, 30, -30, 45, -45, 60, -60), grow=(1, .88, 1.14), focus=None, over=None, z=None, lens=None, wider=(1,), margin=.08):
        """base: horizontal unit vector from the subject to the ideal camera."""
        out = None; lens0 = lens or LENS[kind]; Z = z if isinstance(z, tuple) else (z,); dist0 = dist
        for wl, g, a, zi in ((w_, g_, a_, i_) for w_ in wider for g_ in grow for a_ in fan for i_ in range(len(Z))):          # wider: shorter lens from closer by, for small rooms
                lens, dist, z = lens0 * wl, dist0 * wl, Z[zi]; c, s_ = math.cos(math.radians(a)), math.sin(math.radians(a)); d = Vector((base.x * c - base.y * s_, base.x * s_ + base.y * c, 0)); e = aim + d * dist * g; e.z = z if z is not None else aim.z + dist * math.tan(math.radians(el)); sh = dict(kind=kind, margin=margin, eye=e, aim=aim.copy(), lens=round(lens, 1), stop=STOP[kind], focus=(focus or aim).copy(), who=who); v = s.judge(sh, who, over) - abs(a) * .0025 - abs(g - 1) * .3 - (1 - wl) * .5 - zi * .06
                if v > .1 and (out is None or v > out['score']): sh['score'] = v; out = sh
        return out

    # -------------------------------------------------------------- presets
    def _d(s, kind, h, w, lens=None): return max(h, w / s.asp) * (lens or LENS[kind]) / 24

    def low(s, n):
        I = s.I[n]; aim = I['at'].copy(); aim.z = I['foot'] + I['H'] * .56; d = s._d('low', I['H'] * 1.16, I['half'] * 2.3); return s.best('low', I['front'], aim, d, [n], z=(I['foot'] + .38, I['foot'] + .60), focus=I['face'], fan=tuple(sorted(range(-80, 81, 8), key=abs)), grow=(1, .9, .8, .7, 1.12), wider=(1, .85, .7))

    def eye(s, n):
        I = s.I[n]; aim = I['c'].copy(); aim.z = I['c'].z - I['HH'] * .42; d = s._d('eye', max(I['HH'] * 2.6, .8), I['hw'] * 3.4); return s.best('eye', I['front'], aim, d, [n], z=I['c'].z, focus=I['face'], fan=(18, -18, 30, -30, 0, 45, -45), grow=(1, .85, 1.15, 1.3))

    def close(s, n):
        I = s.I[n]; aim = I['c'].copy(); aim.z -= I['HH'] * .10; d = s._d('close', I['HH'] * 1.75, I['hw'] * 2.5); return s.best('close', I['front'], aim, d, [n], z=I['c'].z + .02, focus=I['face'], fan=(12, -12, 25, -25, 0, 40, -40), grow=(1, 1.2, .85))

    def two(s, a, b, kind='two', margin=.08):
        A, B = s.I[a], s.I[b]; ax = (B['at'] - A['at']); ax.z = 0; n = Vector((-ax.y, ax.x, 0)).normalized(); f = A['front'] + B['front']; n = n if n.dot(f) > 0 else -n; hi, lo = max(A['top'], B['top']), min(A['foot'], B['foot']); aim = (A['at'] + B['at']) / 2; big = kind == 'wide'
        shift = (B['half'] - A['half']) / 2 * ax.normalized(); aim += shift; w = ax.length + A['half'] + B['half']; aim.z = lo + (hi - lo) * (.52 if big else .58); d = s._d(kind, (hi - lo) * (1.5 if big else 1.04), w * (1.35 if big else .92)); return s.best(kind, n, aim, d, [a, b], z=(lo + (1.75 if big else 1.25), lo + (2.15 if big else 1.6), lo + .9), focus=(A['face'] + B['face']) / 2, fan=tuple(sorted(range(-80, 81, 8), key=abs)), grow=(1, .9, .8, .7, .6, .5, 1.15), wider=(1, .85, .7, .6), margin=margin)

    def pair(s, a, b, kind='two'): return s.two(a, b, kind) or s.two(a, b, kind, .035)

    def wide(s, a, b): return s.pair(a, b, 'wide')

    def facing(s, n, other):
        """Over the shoulder only works when n looks towards the other one (sofa side by side: use two or close)."""
        d = s.I[other]['at'] - s.I[n]['at']; d.z = 0; return s.I[n]['front'].dot(d.normalized()) > .5

    def ots(s, n, over):
        """Face of n, seen past the shoulder of the other one."""
        I, O = s.I[n], s.I[over]; ax = O['at'] - I['at']; ax.z = 0; L = ax.length; ax.normalize(); side = Vector((-ax.y, ax.x, 0)); out = None
        for sg in (1, -1):
            for back in (.55, .8, .35, 1.1, .1):
                for off in (1.05, 1.25, .9, 1.5, .75, 1.8):
                    for lens in (45, 35, 28, 24):
                        e = O['at'] + ax * back + side * sg * O['half'] * off; e.z = min(max(I['c'].z + .10, O['chin'].z - .05), O['chin'].z + .25) if O['H'] < 1.8 else max(I['c'].z + .15, O['foot'] + O['H'] * .62); aim = I['c'] - Vector((0, 0, I['HH'] * .35)) + side * sg * -.10; sh = dict(kind='ots', eye=e, aim=aim, lens=lens, stop=2.0, focus=I['face'].copy(), who=[n]); v = s.judge(sh, [n], over); x, y = s.uv(sh, O['chin'] + side * sg * O['half'] * .5)
                        d = e - I['at']; seen = any(-.05 < q[0] < 1.05 and -.1 < q[1] < 1 for q in (s.uv(sh, O['chin'] + side * t * O['half'] * .8 - Vector((0, 0, .1))) for t in (-1, 0, 1))); v = v - (.45 if not seen else 0) - (45 - lens) * .004
                        r = Vector((-I['front'].y, I['front'].x, 0)); X = [s.uv(sh, I['c'] + r * I['hw'] * k + I['front'] * I['hw'] * j)[0] for k in (-1, 1) for j in (-1, 1)]          # the whole head, side to side
                        if min(X) < .04 or max(X) > .96: continue
                        if v > .1 and (out is None or v > out['score']): sh['score'] = v; out = sh
        return out

    def insert(s, p, size, front, el=28):
        p = Vector(p); f = Vector(front); f.z = 0; f.normalize(); return s.best('insert', f, p, max(size * 1.7, size * 1.2 / s.asp) * 85 / 24, [], el=el, grow=(1, .85, 1.2))

    def all(s, big='brutus', small='bix'):
        return dict(wide=s.wide(small, big), low=s.low(big), eye=s.eye(small), two=s.pair(small, big), over_big=s.ots(small, big), over_small=s.ots(big, small), close=s.close(small), close_big=s.close(big))


def whip(a, b, f, n=5):
    """Keys (frame, eye, aim) for a whip pan from shot a to what shot b looks at. The tripod stays at a: only the head turns, eased, with one frame of overshoot."""
    e = a['eye']; r = (a['aim'] - e).length; d0, d1 = (a['aim'] - e).normalized(), (b['focus'] - e).normalized(); ax = d0.cross(d1); w = d0.angle(d1); ax = ax.normalized() if ax.length > 1e-5 else Vector((0, 0, 1)); from mathutils import Quaternion
    k = [0, .10, .42, .82, 1.035, 1.0][:n + 1]; return [(f + i, e, e + Quaternion(ax, w * t) @ d0 * r) for i, t in enumerate(k)]


def use(sh, asp):
    sc = bpy.context.scene; c = bpy.data.objects.get('preset') or bpy.data.objects.new('preset', bpy.data.cameras.new('preset')); c.name not in sc.collection.objects and sc.collection.objects.link(c); sc.camera = c; D = c.data; D.sensor_fit = 'VERTICAL'; D.sensor_height = 24; D.lens = sh['lens']; D.clip_start = .03; D.clip_end = 2000; c.location = sh['eye']; c.rotation_mode = 'QUATERNION'; q = (sh['aim'] - sh['eye']).to_track_quat('-Z', 'Y'); c.rotation_quaternion = q; D.dof.use_dof = True; D.dof.aperture_fstop = sh['stop']; D.dof.focus_distance = max(.15, (sh['focus'] - sh['eye']).dot(q @ Vector((0, 0, -1)))); return c


LABEL = dict(wide='GERAL', low='BAIXA NO BRUTUS', eye='NA ALTURA DO BIX', two='OS DOIS', over_big='POR CIMA DO BRUTUS', over_small='POR CIMA DO BIX', close='CLOSE BIX', close_big='CLOSE BRUTUS')


def main():
    from city import rooms, light, kit
    f, place, mood, out = sys.argv[1:5]; H = int(sys.argv[5]) if len(sys.argv) > 5 else 480; spp = int(sys.argv[6]) if len(sys.argv) > 6 else 24; asp = eval(sys.argv[7]) if len(sys.argv) > 7 else 9 / 16
    bpy.ops.wm.open_mainfile(filepath=f); sc = bpy.context.scene; kit.COL.update({c.name: c for c in bpy.data.collections}); bpy.context.view_layer.update(); A = {o.name.replace('ch_', ''): o for o in bpy.data.objects if o.type == 'ARMATURE' and o.name in ('ch_bix', 'ch_brutus')}; C = Cams(A, asp); R = C.all(); na = [k for k, v in R.items() if not v and k.startswith('over') and not C.facing(*(('bix', 'brutus') if k == 'over_big' else ('brutus', 'bix')))]; bad = [k for k, v in R.items() if not v and k not in na]
    for k, v in R.items(): print('CAM', place, k, ('not facing each other here' if k in na else 'NONE') if not v else f"score {v['score']:.2f} lens {v['lens']} eye {[round(x, 2) for x in v['eye'] - Vector(rooms.PLACES[place][1])]}")
    print('CAMS', place, 'PASS' if not bad else 'FAIL ' + ' '.join(bad), flush=True)
    if out == '-': return
    from PIL import Image, ImageDraw, ImageFont
    m = rooms.place(place); c = sc.cycles; sc.render.engine = 'CYCLES'; c.samples = spp; c.use_denoising = True; c.max_bounces = 6; c.transparent_max_bounces = 24; c.sample_clamp_indirect = 5; c.caustics_reflective = c.caustics_refractive = False; sc.render.use_persistent_data = True
    if os.environ.get('THREADS'): sc.render.threads_mode = 'FIXED'; sc.render.threads = int(os.environ['THREADS'])
    light.apply(mood, 0.6, 58, getattr(m, 'GLOW', 0.3)); sc.view_settings.exposure += getattr(m, 'EXP', {}).get(mood, 0.0); rooms.dim(place, getattr(m, 'FILL', {}).get(mood, 1.0)); sc.render.resolution_y = H; sc.render.resolution_x = W = int(H * asp) // 2 * 2; sc.render.image_settings.file_format = 'PNG'; I = Image.new('RGB', (W * 4, H * 2)); d = ImageDraw.Draw(I)
    try: ft = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', max(11, H // 28))
    except OSError: ft = ImageFont.load_default()
    for i, (k, v) in enumerate((k, v) for k, v in R.items() if v):
        use(v, asp); sc.render.filepath = p = f'{out}.{k}.png'; bpy.ops.render.render(write_still=True); x, y = i % 4 * W, i // 4 * H; I.paste(Image.open(p).convert('RGB'), (x, y)); os.remove(p); t = LABEL[k]; b = d.textbbox((0, 0), t, font=ft); d.rectangle((x + 6, y + H - b[3] - 18, x + b[2] + 20, y + H - 6), fill=(16, 18, 26)); d.text((x + 13, y + H - b[3] - 13), t, font=ft, fill=(255, 255, 255))
    I.save(out, quality=92)


if __name__ == '__main__': main()
