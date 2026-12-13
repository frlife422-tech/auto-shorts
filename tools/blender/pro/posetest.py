# Studio check of the acting poses. Usage: python3 posetest.py -- outdir [poses=all] [pct=30] [spp=8] [view=front|34|side]
import bpy, sys, os, math
sys.path.insert(0, os.path.dirname(__file__))
A = sys.argv[sys.argv.index('--') + 1:]
OUT = A[0]; os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
import chars, blocky, acting
NAMES = (A[1].split(',') if len(A) > 1 and A[1] != 'all' else list(acting.POSES))
PCT = int(A[2]) if len(A) > 2 else 30; SPP = int(A[3]) if len(A) > 3 else 8; VIEW = A[4] if len(A) > 4 else '34'
bix = blocky.build('bix', x=1.0); bru = blocky.build('brutus', x=-1.15)
for a, who in ((bix, 'bix'), (bru, 'brutus')):
    blocky.face_track(a, {1: dict(emo='happy', vis='E')}, os.path.join(OUT, 'faces'), [1])
sc = bpy.context.scene; M = chars.mat
bpy.ops.mesh.primitive_plane_add(size=30); bpy.context.object.data.materials.append(M('floor', (0.35, 0.33, 0.31), rough=0.6))
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (0.25, 0.27, 0.3, 1)
for nm, loc, e in (('key', (2, -3, 3.5), 500), ('fill', (-3, -2, 2), 150), ('rim', (0, 3, 3), 300)):
    l = bpy.data.lights.new(nm, 'AREA'); l.energy = e; l.size = 2; o = bpy.data.objects.new(nm, l); sc.collection.objects.link(o)
    o.location = loc; o.constraints.new('TRACK_TO').target = bpy.data.objects.new(nm + 't', None)
    sc.collection.objects.link(o.constraints[0].target); o.constraints[0].target.location = (0, 0, 1)
cd = bpy.data.cameras.new('c'); cd.lens = 30; cam = bpy.data.objects.new('c', cd); sc.collection.objects.link(cam); sc.camera = cam
cam.location = {'front': (0, -5.2, 1.3), '34': (2.6, -4.4, 1.5), 'side': (5.2, -0.3, 1.3)}[VIEW]
t = bpy.data.objects.new('ct', None); sc.collection.objects.link(t); t.location = (0, 0, 0.95); cam.constraints.new('TRACK_TO').target = t
sc.render.engine = 'CYCLES'; sc.cycles.samples = SPP; sc.cycles.use_denoising = True
sc.view_settings.view_transform = 'AgX'; sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1080, 1920, PCT
sc.render.resolution_x = 1920; sc.render.resolution_y = 1500
import props
PROPS = os.environ.get('PROPS')
for n in NAMES:
    n, _, tt = n.partition('@'); tt = float(tt or 0)
    if PROPS:   # props of the previous pose go
        for o in [o for o in bpy.data.objects if o.get('prop')]: bpy.data.objects.remove(o)
    for a in (bix, bru):
        kw = dict(target=(-1.6, 0, 0)) if (n in ('point', 'double') and a is bix) else (dict(target=(1.6, 0, 0)) if n in ('point', 'double') else {})
        def fn(arm, t, _f=acting.POSES[n], **k):   # arms the pose leaves alone hang down (the idle does this in scenes)
            d, tw = _f(arm, t or tt, **k)
            for s_, g in (('l', 1), ('r', -1)):
                if 'upperarm_' + s_ not in d:
                    d.update({'upperarm_' + s_: acting.V(g * 0.22, 0.05, -1), 'lowerarm_' + s_: acting.V(g * 0.12, -0.12, -1), 'hand_' + s_: acting.V(g * 0.1, -0.1, -1)})
            return d, tw
        act = acting.pose_action(a, n, fn, **kw); a.animation_data.action = act
        if PROPS:
            scr = props.phone_screen(os.path.join(OUT, 'screen.png'), 'Grandma', ['opened the gift early!!', 'doing your leg day rn'], kind='video')
            pl = props.plan_sheet(os.path.join(OUT, 'plan.png'))
            if n == 'phone': acting.place(a, act, 'look', props.phone(a.name, scr))
            if n == 'phone_show': acting.place(a, act, 'show', props.sheet(a.name, pl) if a is bru else props.phone(a.name, scr))
            if n == 'hold': acting.place(a, act, 'hold', props.gift()[0])
            if n == 'curl': props.dumbbell(a)
            a.animation_data.action = act
    sc.frame_set(1); sc.render.filepath = os.path.join(OUT, f'{n}{tt or ""}.png'); bpy.ops.render.render(write_still=True)
    print('pose', n)
