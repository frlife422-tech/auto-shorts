"""The film inside episode 1: Lorde Sombrio against Max Knuckle on the bridge of a flying fortress. One reel of 260 frames, 24 fps, format of the cinema screen.
python3 film01.py strip <out.jpg> [n] | render <out_dir> [a z]      -> assets/film/ep01/f_0000.jpg
   0- 43 the threat   44- 60 a crunch: he stops and looks at the audience   61-100 he walks out of the picture   101-134 Max looks for him   135-184 Max fights nobody   185-259 Max gives up, calls him back"""
import math, os, random, sys, time
import bpy
from mathutils import Matrix, Vector
import cast, castshow, chars, effects as fx, epi, figure_rig as rig, starclip
from city import kit
from epi import lerp
from figure import surf

W, UP, FWD = rig.W, (0, 0, 1), (0, -1, 0)
N = 259; CRUNCH = 44; OUT = 101; H = 408; ASP = 14.0 / 5.96


def fortress():
    b = kit.Batch('fort'); dk, mid, red, hot, steel = surf(0x14161d, .28, .6), surf(0x262a36, .45, .4), surf(0xff2a1c, .4, emit=5.0), surf(0xffb14a, .4, emit=6.0), surf(0x4a5162, .3, .8)
    b.box((0, 4, -.05), (22, 22, .1), dk, .01); [b.box((x, 4, .004), (.05, 22, .012), red, .002) for x in (-4.4, -2.2, 0, 2.2, 4.4)]; [b.box((0, y, .003), (22, .03, .010), mid, .002) for y in range(-5, 12, 1)]
    for sg in (-1, 1):
        for i in range(5):
            y = -1.0 + 2.1 * i; x = sg * (4.7 + .1 * i); b.box((x, y, 2.6), (.6, .6, 5.2), mid, .05); b.box((x - sg * .31, y, 2.6), (.03, .14, 4.6), red, .01); b.box((x, y, .2), (.9, .9, .4), steel, .04); b.box((x - sg * .6, y, 4.9), (1.8, .34, .34), mid, .04, R=kit.roty(sg * .5))
        b.box((sg * 3.55, 3.6, .55), (1.1, 1.9, 1.1), mid, .06); b.box((sg * 3.5, 3.55, 1.13), (.95, 1.7, .06), steel, .02); r = random.Random(3 + sg)
        for i in range(26): b.box((sg * 3.5 + r.uniform(-.4, .4), 3.55 + r.uniform(-.75, .75), 1.17), (.07, .07, .03), r.choice((red, hot, surf(0x5ad1ff, .4, emit=5.0), steel)), .008)
    # the round window and its frame
    b.torus((0, 9.2, 3.0), 3.7, .30, steel, 64, 16, axis='y') if 'axis' in b.torus.__code__.co_varnames else [b.box((3.9 * math.cos(a), 9.2, 3.0 + 3.9 * math.sin(a)), (.62, .5, .62), steel, .06, R=kit.roty(-a)) for a in [2 * math.pi * i / 40 for i in range(40)]]
    for i in range(8): a = math.pi / 8 + math.pi * i / 4; b.bar((1.2 * math.cos(a), 9.15, 3.0 + 1.2 * math.sin(a)), (3.8 * math.cos(a), 9.15, 3.0 + 3.8 * math.sin(a)), .07, steel, 8)
    for x, w in ((-9.0, 10.2), (9.0, 10.2)): b.box((x, 9.4, 3.0), (w, .3, 9), dk, .02)
    b.box((0, 9.4, 8.6), (9, .3, 3.4), dk, .02); b.done(coll='set')
    s = kit.Batch('sky'); s.box((0, 34, 6), (70, .1, 40), surf(0x070a1e, 1, emit=.25), 0); r = random.Random(9); st = surf(0xffffff, .5, emit=9.0); [s.ball((r.uniform(-24, 24), 33.5, r.uniform(-6, 22)), r.choice((.03, .05, .09)), st, 6, 4) for _ in range(420)]; s.done(coll='set')
    m = bpy.data.materials.new('planet'); m.use_nodes = True; nt = m.node_tree; p = nt.nodes['Principled BSDF']; tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (.12, .12, .9); mp.inputs['Rotation'].default_value = (0, .4, 0); no = nt.nodes.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = 1.4; no.inputs['Detail'].default_value = 6; cr = nt.nodes.new('ShaderNodeValToRGB'); e = cr.color_ramp.elements; e[0].position, e[0].color = .35, (.55, .10, .05, 1); e[1].position, e[1].color = .65, (1, .62, .22, 1)
    nt.links.new(tc.outputs['Object'], mp.inputs[0]); nt.links.new(mp.outputs[0], no.inputs[0]); nt.links.new(no.outputs[0], cr.inputs[0]); nt.links.new(cr.outputs[0], p.inputs['Base Color']); nt.links.new(cr.outputs[0], p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value = .7; p.inputs['Roughness'].default_value = 1
    q = kit.Batch('planet'); q.ball((0, 0, 0), 4.2, m, 64, 40); o = q.done(coll='set'); o.location = (2.6, 26, 6.2)
    def lamp(kind, loc, to, e, col, size): l = bpy.data.lights.new('l', kind); l.energy = e; l.color = col; o = bpy.data.objects.new('l', l); bpy.context.scene.collection.objects.link(o); o.location = loc; o.rotation_euler = (Vector(to) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); setattr(l, 'size' if kind == 'AREA' else 'shadow_soft_size', size); return o
    lamp('AREA', (-2.4, -5.2, 3.6), (.3, 0, 1.2), 420, (1, .90, .78), 2.2); lamp('AREA', (4.0, 3.4, 3.8), (.5, 0, 1.4), 420, (1, .28, .16), 1.6); lamp('AREA', (-4.0, 3.6, 3.8), (-1, 0, 1.4), 300, (.40, .62, 1), 1.6); lamp('POINT', (0, 7.5, 3.0), (0, 0, 0), 260, (1, .55, .25), 1.0)


def lorde(a, clips, fd):
    T0, T1 = 66, OUT; v = rig.stride(a, clips, 'Walk_Loop')
    def route(f): k = min(1, max(0, (f - T0) / (T1 - T0))); w = epi.W(f, CRUNCH + 8, T0 - 2); return dict(x=1.32 * (1 - .92 * k), y=-4.25 * k ** 1.15, yaw=-58 * (1 - w))
    def spec(b, f):
        sh = .035 * math.sin(f * .9); g = epi.W(f, CRUNCH, CRUNCH + 7); up_ = ('spine_02', (-b.TW * .30, b.f - b.AL * .66 + sh, b.top + .06 + sh)); hip = ('spine_02', (-b.TW * .5 - .10, b.f - .02, b.L + .10)); k = epi.W(f, CRUNCH + 12, CRUNCH + 20) * (1 - epi.W(f, T0 - 2, T0 + 6))
        r = dict(mix=(up_, rig.rest_arm(b, -1), g), pole=(-1, .3, -.3), thumb=UP, hand=(.1, -1, .35) if g < .4 else None, shape='claw' if g < .5 else 'fist'); l = dict(mix=(('spine_02', (b.TW * .5 + .10, b.f - .22, b.L + b.TH * .70)), rig.rest_arm(b, 1), g), pole=(1, .4, -.3), thumb=UP, shape='fist')
        return dict(r=r, l=l, emo='rage' if f < CRUNCH else 'suspicious' if f < CRUNCH + 16 else 'angry', vis=('A', 'E', 'O', 'M')[int(f) // 4 % 4] if f < CRUNCH else None, head=(4 if f < T0 else 8, 40 * epi.W(f, CRUNCH + 1, CRUNCH + 6) * (1 - epi.W(f, CRUNCH + 8, T0 - 2)), 0), spine=(3, 0), fx=dict(saber=0.0), blink=0.0)
    starclip.free(a, clips, N, [(0, 'Idle_Loop', .8, 0, 0), (T0 - 4, 'Walk_Loop', 1.05, 0, 6)], route, spec, [(1, CRUNCH + 6)], fd)
    for f, h in ((0, False), (OUT, True)): [setattr(o, 'hide_render', h) or o.keyframe_insert('hide_render', frame=f) for o in a.children_recursive if o.type == 'MESH']


def knuckle(a, clips, fd):
    P0, P1 = 138, 186
    def route(f): k = epi.W(f, 110, 124) * (1 - epi.W(f, 128, 137)); q = epi.W(f, P0 - 4, P0 + 4) * (1 - epi.W(f, P1, P1 + 8)); e = epi.W(f, OUT + 2, P0 - 6); return dict(x=-1.45 + 1.35 * e, y=-.05 - .6 * e, yaw=62 * (1 - epi.W(f, OUT, OUT + 14)) - 34 * k + 48 * q, stance=.10 * q, sink=.07 * q + .02 * abs(math.sin(f * .6)) * q)
    def spec(b, f):
        g = {sd: ('spine_02', (sg * b.TW * .30, b.f - .30, b.top - .02)) for sd, sg in (('l', 1), ('r', -1))}; far = {sd: ('spine_02', (sg * b.TW * .12, b.f - b.AL * .88, b.top + .02)) for sd, sg in (('l', 1), ('r', -1))}; q = (f - P0) / 7.0; on = P0 <= f <= P1; n = int(q); w = math.sin(math.pi * min(1, (q - n) * 1.25)) ** .8 if on else 0
        guard = epi.W(f, P0 - 6, P0) * (1 - epi.W(f, P1, P1 + 8)) + (1 - epi.W(f, CRUNCH + 4, CRUNCH + 16)) * (f < 100); sh = epi.W(f, P1 + 8, P1 + 14) * (1 - epi.W(f, P1 + 28, P1 + 36)); cal = epi.W(f, P1 + 38, P1 + 46); D = {}
        for sd, sg in (('l', 1), ('r', -1)):
            mine = on and (n % 2 == (sd == 'r')); p = ('mix', rig.rest_arm(b, sg), ('mix', g[sd], far[sd], w if mine else 0), guard) if guard > 0 else rig.rest_arm(b, sg); p = ('mix', p, ('spine_02', (sg * (b.TW * .5 + .34), b.f - .24, b.L + b.TH * .62)), sh); D[sd] = dict(p=p, pole=(sg, .4, -.4), thumb=UP, shape='fist' if guard > .4 else 'open', hand=(sg * .5, -.4, .5) if sh > .5 else None)
        if cal > 0: j = .10 * math.sin(f * .55); D['r'] = dict(mix=(D['r']['p'], ('spine_02', (-b.TW * .40, b.f - b.AL * .60 + j, b.top + .10 - j * .5)), cal), pole=(-1, .3, -.4), thumb=(1, 0, .2), hand=(.1, -.3, 1) if cal > .5 else None, shape='open')
        look = epi.W(f, OUT + 4, OUT + 10); y = 0 if f < CRUNCH else 26 * look * math.sin((f - OUT) * .21) if f < P0 - 6 else 0
        return dict(**D, head=(0, y, 7 * sh), emo='angry' if f < CRUNCH + 6 else 'shocked' if f < P0 - 6 else 'rage' if on or f < P1 else 'sad' if f < P1 + 36 else 'panic', vis=('A' if on and w > .5 else 'O' if OUT < f < OUT + 20 else 'AO'[int(f) // 5 % 2] if cal > .5 else None))
    starclip.free(a, clips, N, [(0, 'Idle_Loop', 1.0, 0, 0)], route, spec, [(1, OUT - 2), (P0 + 6, P1 - 2), (P1 + 10, N)], fd)


def make(fd):
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.fps = 24; clips = chars.load_clips(); kit.COL.clear() if hasattr(kit, 'COL') else None; fortress()
    a = cast.build('sombrio'); lorde(a, clips, fd); b = cast.build('max'); knuckle(b, clips, fd); w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.05, .06, .10, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .5
    c = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(c); sc.camera = c; c.data.sensor_fit = 'VERTICAL'; c.data.sensor_height = 24; c.rotation_mode = 'QUATERNION'; c.data.lens = 40; c.data.dof.use_dof = True; c.data.dof.aperture_fstop = 1.8
    for f in range(0, N + 1):
        cut = f >= OUT; p = Vector((0, -5.6, 1.0)) if not cut else Vector((lerp([(OUT, -.5), (N, .3)], f), -5.4, .95)); t = Vector((lerp([(0, 0), (CRUNCH, .1), (OUT, .15)], f), 0, 1.36)) if not cut else Vector((lerp([(OUT, -.2), (N, 0)], f), 0, 1.30)); sh = .012 * math.sin(f * 2.3) * (f < CRUNCH); c.location = p + Vector((sh, 0, sh * .6)); c.rotation_quaternion = (t - p).to_track_quat('-Z', 'Y'); c.data.dof.focus_distance = 5.2 if f < 66 or cut else max(1.2, 5.6 - 4.2 * (f - 66) / 35); [c.keyframe_insert(k, frame=f) for k in ('location', 'rotation_quaternion')]; c.data.dof.keyframe_insert('focus_distance', frame=f)
    sc.render.engine = 'CYCLES'; y = sc.cycles; y.samples = 20; y.use_denoising = True; y.max_bounces = 5; y.use_adaptive_sampling = True; y.sample_clamp_indirect = 4; sc.render.resolution_y = H; sc.render.resolution_x = int(H * ASP) // 2 * 2; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Punchy'; sc.view_settings.exposure = .95; sc.render.image_settings.file_format = 'PNG'
    if os.environ.get('THREADS'): sc.render.threads_mode = 'FIXED'; sc.render.threads = int(os.environ['THREADS'])
    return sc


if __name__ == '__main__':
    A = sys.argv[1:]; t0 = time.time(); fd = os.path.join(os.environ.get('TMPDIR', '/tmp'), f'faces_film_{os.getpid()}'); sc = make(fd); print('built', round(time.time() - t0), 's', flush=True)
    if A[0] == 'strip':
        from PIL import Image, ImageDraw
        n = int(A[2]) if len(A) > 2 else 12; I = []
        for i in range(n):
            f = round(N * i / (n - 1)); sc.frame_set(f); sc.render.resolution_percentage = 50; sc.render.filepath = f'{A[1]}.{i}.png'; bpy.ops.render.render(write_still=True); m = Image.open(sc.render.filepath).convert('RGB'); ImageDraw.Draw(m).text((5, 3), str(f), fill=(255, 255, 0)); I.append(m)
        w, h = I[0].size; S = Image.new('RGB', (w * 3, h * math.ceil(n / 3))); [S.paste(m, (i % 3 * w, i // 3 * h)) for i, m in enumerate(I)]; S.save(A[1], quality=90); print('strip', round(time.time() - t0), 's')
    else:
        os.makedirs(A[1], exist_ok=True); a, z = (int(A[2]), int(A[3])) if len(A) > 3 else (0, N)
        for f in range(a, z + 1):
            p = os.path.join(A[1], f'f_{f:04d}.png')
            if not os.path.exists(p): sc.frame_set(f); sc.render.filepath = p; bpy.ops.render.render(write_still=True)
        print('done', round(time.time() - t0), 's')
